# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



This document provides an overview of the Claude How-To repository, a comprehensive collection of examples, documentation, and learning materials for Claude Code features and capabilities. This repository serves as a practical reference guide, containing ready-to-use implementations of slash commands, subagents, skills, MCP integrations, hooks, plugins, and advanced features.

For detailed information about specific features, see:
- Slash Commands: [#3.1](#3.1)
- Memory System: [#4.1](#4.1)
- Skills: [#5.1](#5.1)
- Subagents: [#5.2](#5.2)
- MCP Protocol: [#6.1](#6.1)
- Hooks: [#6.2](#6.2)
- Plugins: [#7.1](#7.1)
- Advanced Features: [#8](#8)
- CLI Reference: [#2.1](#2.1)

For learning progression guidance, see [Learning Roadmap](#1.2).

Sources: [README.md:1-50](), [LEARNING-ROADMAP.md:1-30]()

## What is Claude Code

Claude Code is an AI-powered development environment that extends Claude's capabilities with filesystem access, shell execution, and integration with external tools. It operates through a command-line interface and supports multiple modes of interaction including interactive REPL, print mode, and headless execution.

The Claude Code system provides:
- **Tool access**: Read, Write, Edit, Bash, Grep, Glob operations
- **Session management**: Multi-session workflows with resume capabilities
- **Model selection**: Sonnet, Opus, and Haiku variants
- **Permission control**: Unrestricted, confirm, and read-only modes
- **External integration**: MCP protocol for API and service access

Sources: [10-cli/README.md:1-25](), [README.md:463-496]()

## Repository Architecture

The repository follows a numbered directory structure designed for progressive learning. Each numbered directory (01-10) represents a distinct feature category, ordered by complexity and dependencies.

**Repository Structure Diagram**

```mermaid
graph TB
    subgraph "Feature Directories (01-10)"
        D01["01-slash-commands/<br/>User-invoked shortcuts"]
        D02["02-memory/<br/>Persistent context"]
        D03["03-skills/<br/>Auto-invoked capabilities"]
        D04["04-subagents/<br/>Specialized AI assistants"]
        D05["05-mcp/<br/>External tool integration"]
        D06["06-hooks/<br/>Event-driven automation"]
        D07["07-plugins/<br/>Bundled solutions"]
        D08["08-checkpoints/<br/>Session snapshots"]
        D09["09-advanced-features/<br/>Power user tools"]
        D10["10-cli/<br/>CLI reference"]
    end
    
    subgraph "Documentation Files"
        README["README.md<br/>Main guide"]
        ROADMAP["LEARNING-ROADMAP.md<br/>Structured learning path"]
        CONCEPTS["claude_concepts_guide.md<br/>Comprehensive reference"]
        QUICKREF["QUICK_REFERENCE.md<br/>Quick reference card"]
        INDEX["INDEX.md<br/>Complete file index"]
    end
    
    subgraph "Infrastructure"
        SCRIPTS["scripts/<br/>build_epub.py"]
        GITHUB[".github/workflows/<br/>ci.yml, release.yml"]
        PRECOMMIT[".pre-commit-config.yaml"]
    end
    
    README --> D01
    README --> D02
    README --> D03
    README --> D04
    README --> D05
    README --> D06
    README --> D07
    README --> D08
    README --> D09
    README --> D10
    
    ROADMAP --> README
    CONCEPTS --> README
    QUICKREF --> README
    INDEX --> README
```

Sources: [README.md:506-567](), [INDEX.md:1-50]()

## Feature Categories and File Locations

Each feature category maps to specific file locations in the Claude Code configuration system. The following table shows where each feature type is installed and how it's invoked.

| Feature | Repository Path | Install Location | Invocation | Example Files |
|---------|----------------|------------------|------------|---------------|
| Slash Commands | `01-slash-commands/` | `.claude/commands/` | `/command-name` | `optimize.md`, `pr.md`, `generate-api-docs.md` |
| Memory | `02-memory/` | `./CLAUDE.md` or `~/.claude/CLAUDE.md` | Auto-loaded | `project-CLAUDE.md`, `personal-CLAUDE.md` |
| Skills | `03-skills/` | `.claude/skills/` or `~/.claude/skills/` | Auto-invoked | `code-review/SKILL.md`, `brand-voice/SKILL.md` |
| Subagents | `04-subagents/` | `.claude/agents/` | Auto-delegated | `code-reviewer.md`, `test-engineer.md` |
| MCP | `05-mcp/` | `.claude/mcp.json` or `~/.claude/mcp.json` | `/mcp__server__action` | `github-mcp.json`, `database-mcp.json` |
| Hooks | `06-hooks/` | `~/.claude/hooks/` | Event-triggered | `format-code.sh`, `pre-commit.sh` |
| Plugins | `07-plugins/` | Via `/plugin install` | Bundled | `pr-review/`, `devops-automation/` |
| Checkpoints | `08-checkpoints/` | Built-in | `/checkpoint save` | `checkpoint-examples.md` |
| Advanced | `09-advanced-features/` | Configuration | Various commands | `config-examples.json`, `planning-mode-examples.md` |
| CLI | `10-cli/` | N/A | Terminal commands | CLI flags and options |

Sources: [README.md:506-607](), [INDEX.md:18-369](), [QUICK_REFERENCE.md:108-123]()

**Feature Installation Mapping**

```mermaid
graph LR
    subgraph "Repository Directories"
        R01["01-slash-commands/<br/>*.md files"]
        R02["02-memory/<br/>*-CLAUDE.md files"]
        R03["03-skills/<br/>*/SKILL.md + scripts"]
        R04["04-subagents/<br/>*.md files"]
        R05["05-mcp/<br/>*.json configs"]
        R06["06-hooks/<br/>*.sh scripts"]
        R07["07-plugins/<br/>*/plugin.yaml"]
    end
    
    subgraph "Claude Code Configuration"
        C01[".claude/commands/"]
        C02["./CLAUDE.md"]
        C03[".claude/skills/"]
        C04[".claude/agents/"]
        C05[".claude/mcp.json"]
        C06["~/.claude/hooks/"]
        C07["Plugin system"]
    end
    
    R01 -->|"cp *.md"| C01
    R02 -->|"cp *-CLAUDE.md"| C02
    R03 -->|"cp -r */"| C03
    R04 -->|"cp *.md"| C04
    R05 -->|"cp *.json"| C05
    R06 -->|"cp *.sh"| C06
    R07 -->|"/plugin install"| C07
```

Sources: [README.md:572-607](), [QUICK_REFERENCE.md:7-104]()

## Automation Hierarchy

Claude Code features operate at different automation levels, from fully manual to completely automatic. This hierarchy determines when and how features are invoked.

| Automation Level | Features | Trigger | User Action Required |
|-----------------|----------|---------|---------------------|
| **Manual** | Slash Commands, Checkpoints, CLI flags | Explicit command | User types `/command` or flag |
| **Semi-automatic** | Planning Mode, Permission Mode | User-initiated, then auto-continues | User enables mode |
| **Context-based** | Skills, Subagents | Detected by Claude | None - automatic delegation |
| **Event-driven** | Hooks | Specific events (PreToolUse, PostCommit, etc.) | None - triggers on events |
| **Always-loaded** | Memory (CLAUDE.md) | Session start | None - loaded automatically |

**Invocation Flow Diagram**

```mermaid
graph TD
    USER["User Request"]
    
    USER --> MANUAL["Manual Features"]
    USER --> CONTEXT["Context Analysis"]
    
    MANUAL --> SLASH["/optimize<br/>01-slash-commands/optimize.md"]
    MANUAL --> CHECKPOINT["/checkpoint save<br/>Built-in system"]
    MANUAL --> PLAN["/plan<br/>09-advanced-features/"]
    
    CONTEXT --> MEMORY["Load CLAUDE.md<br/>02-memory/*.md"]
    CONTEXT --> SKILL_MATCH["Match request to skills<br/>03-skills/*/SKILL.md"]
    CONTEXT --> SUBAGENT_MATCH["Match task to subagents<br/>04-subagents/*.md"]
    
    SKILL_MATCH --> SKILL_INVOKE["Invoke skill automatically"]
    SUBAGENT_MATCH --> SUBAGENT_INVOKE["Delegate to subagent"]
    
    SLASH --> TOOL_USE["Tool execution"]
    SKILL_INVOKE --> TOOL_USE
    SUBAGENT_INVOKE --> TOOL_USE
    
    TOOL_USE --> HOOK_PRE["PreToolUse hooks<br/>06-hooks/*.sh"]
    HOOK_PRE --> EXECUTE["Execute tool"]
    EXECUTE --> HOOK_POST["PostToolUse hooks<br/>06-hooks/*.sh"]
```

Sources: [README.md:58-70](), [LEARNING-ROADMAP.md:59-71]()

## Documentation Structure

The repository provides multiple documentation formats for different learning styles and use cases.

**Documentation Files and Purposes**

| File | Purpose | Target Audience | Format |
|------|---------|----------------|--------|
| `README.md` | Main entry point, quick reference, feature overview | All users | Guide with examples |
| `LEARNING-ROADMAP.md` | Structured 5-week learning path with exercises | New users | Progressive tutorial |
| `claude_concepts_guide.md` | Comprehensive technical reference | Technical readers | Deep dive with diagrams |
| `QUICK_REFERENCE.md` | Installation commands and quick lookups | Experienced users | Cheat sheet |
| `INDEX.md` | Complete file catalog with descriptions | All users | Reference catalog |
| `*.epub` (generated) | Offline reading format | Mobile/offline readers | E-book |

Sources: [README.md:1-50](), [LEARNING-ROADMAP.md:1-50](), [claude_concepts_guide.md:1-25](), [QUICK_REFERENCE.md:1-20](), [INDEX.md:1-20]()

**Documentation Generation System**

```mermaid
graph LR
    subgraph "Source Files"
        MD["README.md<br/>LEARNING-ROADMAP.md<br/>claude_concepts_guide.md<br/>01-10/README.md"]
        MERMAID["Mermaid diagrams<br/>in markdown"]
    end
    
    subgraph "Build System"
        SCRIPT["scripts/build_epub.py"]
        PLAYWRIGHT["@playwright/test<br/>Mermaid renderer"]
    end
    
    subgraph "CI/CD"
        WORKFLOW[".github/workflows/release.yml"]
    end
    
    subgraph "Output"
        EPUB["claude-howto-guide.epub"]
        RELEASE["GitHub Release"]
    end
    
    MD --> SCRIPT
    MERMAID --> PLAYWRIGHT
    PLAYWRIGHT --> SCRIPT
    SCRIPT --> EPUB
    WORKFLOW --> SCRIPT
    EPUB --> RELEASE
```

Sources: [README.md:732-743](), [.github/workflows/release.yml]()

## Learning Path Structure

The repository implements a dependency-based learning progression where foundational concepts must be understood before advanced features.

**Learning Dependencies**

```mermaid
graph TD
    START["New User"]
    
    START --> WEEK1["Week 1: Foundations<br/>01-slash-commands/<br/>02-memory/"]
    
    WEEK1 --> WEEK2["Week 2: Automation<br/>03-skills/<br/>06-hooks/"]
    
    WEEK2 --> WEEK3["Week 3-4: Integration<br/>04-subagents/<br/>05-mcp/<br/>07-plugins/"]
    
    WEEK3 --> WEEK5["Week 5+: Power User<br/>08-checkpoints/<br/>09-advanced-features/"]
    
    ANYTIME["Anytime Reference<br/>10-cli/"]
    
    START --> ANYTIME
```

**Complexity and Time Investment**

| Week | Topics | Complexity | Time | Dependencies |
|------|--------|-----------|------|--------------|
| 1 | Slash Commands + Memory | ⭐ Beginner | 1-2 hours | None |
| 2 | Skills + Hooks | ⭐⭐ Intermediate | 2-3 hours | Week 1 |
| 3-4 | Subagents + MCP + Plugins | ⭐⭐⭐ Advanced | 4-5 hours | Week 1-2 |
| 5+ | Checkpoints + Advanced Features | ⭐⭐⭐⭐⭐ Expert | 3-4 hours | All previous |
| Anytime | CLI Reference | ⭐⭐ Beginner+ | 1 hour | None |

Sources: [LEARNING-ROADMAP.md:22-73](), [README.md:33-50]()

## Development Infrastructure

The repository includes automated quality assurance and build systems to maintain code quality and generate distributable documentation.

**CI/CD Pipeline Architecture**

```mermaid
graph LR
    subgraph "Local Development"
        DEV["Developer commits"]
        PRECOMMIT[".pre-commit-config.yaml<br/>ruff, bandit"]
    end
    
    subgraph "GitHub Actions"
        CI[".github/workflows/ci.yml<br/>Lint, test, build"]
        RELEASE[".github/workflows/release.yml<br/>EPUB generation"]
    end
    
    subgraph "Quality Gates"
        RUFF["Ruff linter"]
        BANDIT["Bandit security"]
        PYTEST["Pytest tests"]
    end
    
    subgraph "Artifacts"
        EPUB["claude-howto-guide.epub"]
        TAG["GitHub Release v*"]
    end
    
    DEV --> PRECOMMIT
    PRECOMMIT --> CI
    CI --> RUFF
    CI --> BANDIT
    CI --> PYTEST
    
    TAG --> RELEASE
    RELEASE --> EPUB
```

**Build System Components**

| Component | File Path | Purpose |
|-----------|-----------|---------|
| EPUB Builder | `scripts/build_epub.py` | Compile markdown to EPUB with rendered diagrams |
| CI Workflow | `.github/workflows/ci.yml` | Lint, test, security scan on every push |
| Release Workflow | `.github/workflows/release.yml` | Generate EPUB on version tags |
| Pre-commit Hooks | `.pre-commit-config.yaml` | Local quality checks before commit |
| Git Ignore | `.gitignore` | Exclude build artifacts and EPUB files |

Sources: [scripts/build_epub.py](), [.github/workflows/ci.yml](), [.github/workflows/release.yml](), [.pre-commit-config.yaml](), [.gitignore]()

## Quick Start Workflow

The typical workflow for using this repository involves three phases: exploration, installation, and customization.

**Getting Started Flow**

```mermaid
graph TD
    START["Clone Repository"]
    
    START --> READ["Read README.md"]
    
    READ --> CHOOSE["Choose Feature"]
    
    CHOOSE --> SIMPLE["Simple: Slash Command<br/>cp 01-slash-commands/optimize.md<br/>.claude/commands/"]
    CHOOSE --> CONTEXT["Context: Memory<br/>cp 02-memory/project-CLAUDE.md<br/>./CLAUDE.md"]
    CHOOSE --> AUTO["Automation: Skill<br/>cp -r 03-skills/code-review<br/>~/.claude/skills/"]
    CHOOSE --> COMPLETE["Complete: Plugin<br/>/plugin install pr-review"]
    
    SIMPLE --> TEST["Test feature<br/>/optimize"]
    CONTEXT --> TEST
    AUTO --> TEST
    COMPLETE --> TEST
    
    TEST --> WORKS{"Works?"}
    WORKS -->|"Yes"| CUSTOM["Customize for your needs"]
    WORKS -->|"No"| TROUBLE["Check README troubleshooting"]
    
    CUSTOM --> SHARE["Share with team<br/>Git commit .claude/"]
```

Sources: [README.md:93-125](), [QUICK_REFERENCE.md:1-104]()

## File Organization Reference

Understanding where files are located in both the repository and the installed system is essential for effective usage.

**Repository to Installation Mapping**

| Repository Location | Purpose | Installs To | Git Tracked | Scope |
|-------------------|---------|-------------|-------------|-------|
| `01-slash-commands/*.md` | User commands | `.claude/commands/` | Yes (project) | Team |
| `02-memory/*-CLAUDE.md` | Context files | `./CLAUDE.md` | Yes (project) | Team |
| `02-memory/personal-CLAUDE.md` | Personal prefs | `~/.claude/CLAUDE.md` | No (personal) | Individual |
| `03-skills/*/` | Skill directories | `~/.claude/skills/` or `.claude/skills/` | Optional | Personal or Team |
| `04-subagents/*.md` | Agent definitions | `.claude/agents/` | Yes (project) | Team |
| `05-mcp/*.json` | MCP configs | `.claude/mcp.json` | No (secrets) | Personal/Team |
| `06-hooks/*.sh` | Hook scripts | `~/.claude/hooks/` | Optional | Personal or Team |
| `07-plugins/*/` | Plugin bundles | Via plugin system | No (managed) | Team |
| `08-checkpoints/*.md` | Documentation | N/A | Yes | Reference |
| `09-advanced-features/*.json` | Config examples | `.claude/settings.json` | Optional | Team |
| `10-cli/README.md` | Reference docs | N/A | Yes | Reference |

Sources: [README.md:506-607](), [QUICK_REFERENCE.md:236-260]()

## Repository Statistics

The repository contains a comprehensive collection of ready-to-use examples and documentation.

| Category | Count | Description |
|----------|-------|-------------|
| **Feature Directories** | 10 | Numbered 01-10 for learning progression |
| **Total Files** | 90+ | Including documentation, examples, and scripts |
| **Slash Commands** | 3 | Ready-to-use command examples |
| **Subagents** | 5 | Specialized AI assistant configurations |
| **Skills** | 3 | Complete skill packages with scripts |
| **MCP Configs** | 4 | GitHub, database, filesystem, multi-server |
| **Hooks** | 6 | Event-driven automation scripts |
| **Plugins** | 3 | Complete bundled solutions |
| **Documentation Files** | 11+ | READMEs, guides, references |
| **Example Scripts** | 10+ | Python and shell automation scripts |
| **Configuration Examples** | 10+ | Various use-case configurations |

Sources: [INDEX.md:7-15](), [README.md:13-29]()

## Use Case Categories

The repository organizes examples by common development scenarios to help users find relevant features quickly.

| Use Case | Recommended Features | Primary Directories |
|----------|---------------------|---------------------|
| Code Quality | Subagents + Skills + Memory + Hooks | `02-memory/`, `03-skills/`, `04-subagents/`, `06-hooks/` |
| Team Onboarding | Memory + Slash Commands + Plugins | `01-slash-commands/`, `02-memory/`, `07-plugins/` |
| Documentation | Skills + Subagents + Plugins | `03-skills/`, `04-subagents/`, `07-plugins/documentation/` |
| DevOps | Plugins + MCP + Hooks + Background Tasks | `05-mcp/`, `06-hooks/`, `07-plugins/devops-automation/`, `09-advanced-features/` |
| Security Review | Subagents + Skills + Hooks (read-only) | `04-subagents/secure-reviewer.md`, `06-hooks/security-scan.sh` |
| API Integration | MCP + Memory | `05-mcp/`, `02-memory/` |
| Quick Tasks | Slash Commands | `01-slash-commands/` |
| Complex Projects | All Features + Planning Mode | All directories |
| Refactoring | Checkpoints + Planning + Hooks | `08-checkpoints/`, `09-advanced-features/` |
| CI/CD Automation | CLI Reference + Hooks + Background Tasks | `10-cli/`, `06-hooks/`, `09-advanced-features/` |

Sources: [README.md:72-90](), [LEARNING-ROADMAP.md:473-483]()

---

# Page: Architecture & Core Concepts

# Architecture & Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



## Purpose & Scope

This document describes the architecture and core concepts of the Claude Code system as documented in this repository. It covers the layered architecture, feature classification, automation hierarchy, configuration system, and how different components interact during execution.

For specific feature implementation details, see their respective sections: [Slash Commands](#3.1), [Memory](#4.1), [Skills](#5.1), [Subagents](#5.2), [MCP](#6.1), [Hooks](#6.2), and [Plugins](#7.1). For learning progression, see [Learning Roadmap](#1.2). For CLI usage, see [CLI Interface](#2.1).

## Layered Architecture

Claude Code is organized into four conceptual layers that handle the flow from user input to execution output:

### Four-Layer Architecture Diagram

```mermaid
graph TB
    subgraph InputLayer["Input Layer"]
        CLI["claude CLI"]
        InteractiveREPL["Interactive REPL Mode"]
        PrintMode["Print Mode (--print)"]
        HeadlessMode["Headless Mode (--headless)"]
    end
    
    subgraph ContextLayer["Context Layer"]
        Memory["CLAUDE.md Files"]
        SkillDefs["SKILL.md Definitions"]
        AgentDefs["Agent .md Files"]
        HookConfig["Hook Configuration"]
        MCPConfig["mcp.json"]
    end
    
    subgraph ExecutionLayer["Execution Layer"]
        MainAgent["Main Agent Thread"]
        SlashCommands["Slash Command Processor"]
        SkillInvocation["Skill Auto-Invocation"]
        SubagentDelegation["Subagent Delegation"]
        MCPProtocol["MCP Protocol Interface"]
        HookExecution["Hook Execution"]
        Tools["Tools: Read, Write, Bash, Edit, etc"]
    end
    
    subgraph ManagementLayer["Management Layer"]
        Sessions["Session Management"]
        Checkpoints["Checkpoint System"]
        Permissions["Permission Modes"]
        BackgroundTasks["Background Tasks"]
        PlanningMode["Planning Mode"]
    end
    
    CLI --> ContextLayer
    ContextLayer --> MainAgent
    MainAgent --> SlashCommands
    MainAgent --> SkillInvocation
    MainAgent --> SubagentDelegation
    MainAgent --> MCPProtocol
    MainAgent --> HookExecution
    MainAgent --> Tools
    MainAgent --> ManagementLayer
    
    Memory -.->|"Auto-loaded"| MainAgent
    SkillDefs -.->|"Auto-invoked"| SkillInvocation
    AgentDefs -.->|"Auto-delegated"| SubagentDelegation
    HookConfig -.->|"Event-triggered"| HookExecution
    MCPConfig -.->|"External access"| MCPProtocol
```

**Sources:** [README.md:1-748](), [10-cli/README.md:9-22](), [LEARNING-ROADMAP.md:9-18]()

### Layer Responsibilities

| Layer | Responsibility | Primary Components | Configuration Files |
|-------|---------------|-------------------|---------------------|
| **Input Layer** | Accept user commands and queries | `claude`, Interactive REPL, Print Mode | CLI flags, `--model`, `--agents` |
| **Context Layer** | Load persistent context and definitions | Memory files, Skill definitions, Agent definitions | `CLAUDE.md`, `SKILL.md`, `mcp.json`, `settings.json` |
| **Execution Layer** | Process requests and execute actions | Main agent, Tool execution, Delegation | `.claude/commands/`, `.claude/agents/`, `.claude/skills/` |
| **Management Layer** | Control execution behavior and state | Checkpoints, Permissions, Sessions | `config.json`, Checkpoint storage |

**Sources:** [README.md:128-460](), [10-cli/README.md:78-196]()

## Core Feature Types

Claude Code features are organized into distinct categories based on invocation method and purpose:

### Feature Type Classification Diagram

```mermaid
graph LR
    subgraph UserInvoked["User-Invoked Features"]
        SlashCmd[".claude/commands/*.md<br/>Slash Commands"]
        CheckpointCmd["Checkpoint Commands<br/>/checkpoint save|rewind"]
    end
    
    subgraph PersistentContext["Persistent Context"]
        MemoryFiles["CLAUDE.md<br/>./CLAUDE.md<br/>~/.claude/CLAUDE.md"]
    end
    
    subgraph AutoInvoked["Auto-Invoked Capabilities"]
        Skills[".claude/skills/*/SKILL.md<br/>Agent Skills"]
        Subagents[".claude/agents/*.md<br/>Subagents"]
    end
    
    subgraph ExternalIntegration["External Integration"]
        MCP["mcp.json<br/>MCP Servers"]
        Hooks["~/.claude/hooks/*.sh<br/>Event Hooks"]
    end
    
    subgraph BundledSolutions["Bundled Solutions"]
        Plugins["plugin.yaml<br/>Plugin Bundles"]
    end
    
    Plugins -.->|"Packages"| SlashCmd
    Plugins -.->|"Packages"| Subagents
    Plugins -.->|"Packages"| MCP
    Plugins -.->|"Packages"| Hooks
```

**Sources:** [README.md:15-30](), [README.md:54-90](), [INDEX.md:17-263]()

### Feature Invocation Methods

| Feature | Location | Invocation | Persistence | Example |
|---------|----------|------------|-------------|---------|
| **Slash Commands** | `.claude/commands/*.md` | Manual: `/command-name` | Session only | `/optimize`, `/pr` |
| **Memory** | `CLAUDE.md` files | Auto-loaded at startup | Cross-session | Project standards, preferences |
| **Skills** | `.claude/skills/*/SKILL.md` | Auto-invoked by relevance | Filesystem-based | Code review skill triggers on "review code" |
| **Subagents** | `.claude/agents/*.md` | Auto-delegated by main agent | Isolated context | Task delegation to specialists |
| **MCP** | `mcp.json` | Auto-queried for data | Real-time access | GitHub PR data, database queries |
| **Hooks** | `~/.claude/hooks/*.sh` | Event-triggered | Configured behavior | Pre-commit tests, auto-formatting |
| **Plugins** | `plugin.yaml` | One-time install | Bundles all types | Complete PR review workflow |
| **Checkpoints** | Built-in | Manual: `/checkpoint` | Session snapshots | Save/rewind conversation state |

**Sources:** [README.md:58-71](), [QUICK_REFERENCE.md:108-123]()

## Automation Hierarchy

Claude Code features are organized by automation level, from fully manual to completely automatic:

### Automation Level Hierarchy

```mermaid
graph TD
    Manual["Manual Invocation<br/>Explicit user action required"]
    AutoContext["Context-Based Auto-Invocation<br/>Triggered by relevance"]
    EventTrigger["Event-Triggered<br/>Automatic on specific events"]
    
    Manual --> SlashCommands["Slash Commands<br/>/optimize, /pr"]
    Manual --> CheckpointOps["Checkpoint Operations<br/>/checkpoint save"]
    Manual --> CLIFlags["CLI Flags<br/>--model, --permission-mode"]
    Manual --> PlanCmd["Planning Mode<br/>/plan, /think"]
    
    AutoContext --> MemoryLoad["Memory Auto-Load<br/>CLAUDE.md loaded at startup"]
    AutoContext --> SkillMatch["Skill Auto-Invocation<br/>Matched to user request"]
    AutoContext --> SubagentDelegate["Subagent Delegation<br/>Task-specific specialists"]
    
    EventTrigger --> HookPreTool["PreToolUse Hooks<br/>Before tool execution"]
    EventTrigger --> HookPostTool["PostToolUse Hooks<br/>After tool execution"]
    EventTrigger --> HookGit["Git Hooks<br/>PreCommit, PostCommit, PrePush"]
    EventTrigger --> HookSession["Session Hooks<br/>SessionStart, SessionEnd"]
```

**Sources:** [README.md:58-71](), [claude_concepts_guide.md:42-197]()

### Invocation Comparison Table

| Automation Level | Features | User Action | Timing | Configuration |
|-----------------|----------|-------------|--------|---------------|
| **Manual** | Slash Commands, Checkpoints, CLI Flags | Explicit command | On demand | `.claude/commands/` |
| **Auto Context-Based** | Memory, Skills, Subagents | None - automatic | Relevant context detected | `CLAUDE.md`, `SKILL.md`, `.claude/agents/` |
| **Event-Triggered** | Hooks | None - automatic | Specific events | `settings.json` with hook paths |
| **Real-Time Query** | MCP | None - automatic | Data needed | `mcp.json` |

**Sources:** [README.md:260-295](), [06-hooks/README.md:1-600]()

## Configuration & Extension System

Claude Code uses a hierarchical configuration system that allows customization at multiple levels:

### Configuration Hierarchy

```mermaid
graph TB
    Global["Global Configuration<br/>~/.claude/"]
    Project["Project Configuration<br/>.claude/"]
    Local["Local Overrides<br/>.claude/*.local"]
    
    Global --> GlobalCommands["commands/"]
    Global --> GlobalAgents["agents/"]
    Global --> GlobalSkills["skills/"]
    Global --> GlobalHooks["hooks/"]
    Global --> GlobalMemory["CLAUDE.md"]
    Global --> GlobalSettings["settings.json"]
    Global --> GlobalMCP["mcp.json"]
    
    Project --> ProjectCommands["commands/"]
    Project --> ProjectAgents["agents/"]
    Project --> ProjectSkills["skills/"]
    Project --> ProjectMemory["../CLAUDE.md"]
    Project --> ProjectSettings["settings.json"]
    Project --> ProjectMCP["mcp.json"]
    
    Local -.->|"Overrides"| Project
    Project -->|"Higher priority"| Global
    
    ProjectMemory -->|"Can be at"| RootLevel["./CLAUDE.md"]
    ProjectMemory -->|"Or in"| DotClaude[".claude/CLAUDE.md"]
```

**Sources:** [README.md:506-608](), [claude_concepts_guide.md:544-599]()

### Configuration Precedence

| Priority | Location | Scope | Git Tracked | Use Case |
|----------|----------|-------|-------------|----------|
| **Highest** | `.claude/*.local` | Project-local overrides | ❌ No (gitignored) | Personal overrides of team settings |
| **High** | `.claude/` or `./CLAUDE.md` | Project | ✅ Yes | Team standards, shared configurations |
| **Low** | `~/.claude/` | User global | ❌ No | Personal preferences across all projects |

**Sources:** [README.md:572-608](), [02-memory/README.md:1-500]()

### Extension Points

| Extension Type | Location Pattern | File Format | Purpose |
|---------------|------------------|-------------|---------|
| **Slash Commands** | `.claude/commands/*.md` | Markdown with YAML frontmatter | Custom user shortcuts |
| **Subagents** | `.claude/agents/*.md` | Markdown with YAML frontmatter | Specialized AI assistants |
| **Skills** | `.claude/skills/*/SKILL.md` | Markdown with YAML frontmatter + scripts | Reusable capabilities with automation |
| **MCP Servers** | `.claude/mcp.json` or `~/.claude/mcp.json` | JSON configuration | External tool/API access |
| **Hooks** | `~/.claude/hooks/*.sh` | Shell scripts | Event-driven automation |
| **Plugins** | Via `/plugin install` command | `plugin.yaml` manifest | Bundled feature collections |

**Sources:** [README.md:128-608](), [INDEX.md:1-730]()

## Context Loading Pipeline

When Claude Code starts or processes a request, it follows a specific loading sequence:

### Context Loading Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI as "claude CLI"
    participant FS as "File System"
    participant Context as "Context Loader"
    participant Agent as "Main Agent"
    
    User->>CLI: "claude 'query'"
    
    CLI->>Context: Initialize session
    
    Context->>FS: Search for CLAUDE.md files
    Note over FS: ~/.claude/CLAUDE.md
    Note over FS: ./CLAUDE.md
    Note over FS: ./.claude/CLAUDE.md
    Note over FS: ./subdir/CLAUDE.md
    FS-->>Context: Return memory files
    
    Context->>FS: Load skill definitions
    Note over FS: ~/.claude/skills/*/SKILL.md
    Note over FS: .claude/skills/*/SKILL.md
    FS-->>Context: Return skill metadata
    
    Context->>FS: Load agent definitions
    Note over FS: .claude/agents/*.md
    FS-->>Context: Return agent configs
    
    Context->>FS: Load hook configuration
    Note over FS: settings.json hooks section
    FS-->>Context: Return hook mappings
    
    Context->>FS: Load MCP configuration
    Note over FS: mcp.json
    FS-->>Context: Return MCP server configs
    
    Context-->>Agent: Context ready
    Agent->>User: Ready to process query
```

**Sources:** [10-cli/README.md:9-22](), [README.md:176-179](), [claude_concepts_guide.md:584-599]()

### Memory File Loading Order

| Load Order | Location | Priority | Scope | Typical Content |
|-----------|----------|----------|-------|-----------------|
| 1 | `~/.claude/CLAUDE.md` | Lowest | User global | Personal preferences, coding style |
| 2 | Project root `CLAUDE.md` or `.claude/CLAUDE.md` | Highest | Project-wide | Team standards, architecture notes |
| 3 | Directory-specific `CLAUDE.md` | Override | Directory tree | Module-specific rules (e.g., `src/api/CLAUDE.md`) |

**Sources:** [02-memory/README.md:1-500](), [claude_concepts_guide.md:556-580]()

## Request Execution Flow

Once context is loaded, Claude Code processes requests through a multi-stage execution pipeline:

### Complete Request Processing Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Agent as "Main Agent"
    participant SlashProc as "Slash Command Processor"
    participant SkillMatcher as "Skill Matcher"
    participant SubagentMgr as "Subagent Manager"
    participant HookRunner as "Hook Runner"
    participant ToolExec as "Tool Executor"
    participant MCPClient as "MCP Client"
    
    User->>Agent: Submit request
    
    alt Request starts with /
        Agent->>SlashProc: Parse slash command
        SlashProc->>SlashProc: Load .claude/commands/*.md
        SlashProc-->>Agent: Return command content
    end
    
    Agent->>SkillMatcher: Check for relevant skills
    SkillMatcher->>SkillMatcher: Match SKILL.md descriptions
    alt Skill matches
        SkillMatcher-->>Agent: Invoke skill
        Note over Agent: Skill instructions added to context
    end
    
    Agent->>Agent: Determine if delegation needed
    alt Complex/specialized task
        Agent->>SubagentMgr: Delegate to subagent
        SubagentMgr->>SubagentMgr: Load .claude/agents/*.md
        SubagentMgr->>SubagentMgr: Create isolated context
        SubagentMgr-->>Agent: Return subagent result
    end
    
    alt External data needed
        Agent->>MCPClient: Query MCP server
        MCPClient->>MCPClient: Use mcp.json config
        MCPClient-->>Agent: Return external data
    end
    
    alt Tool execution required
        Agent->>HookRunner: Fire PreToolUse hook
        HookRunner->>HookRunner: Execute ~/.claude/hooks/*.sh
        HookRunner-->>Agent: Hook completed
        
        Agent->>ToolExec: Execute tool (Read/Write/Bash)
        ToolExec-->>Agent: Tool result
        
        Agent->>HookRunner: Fire PostToolUse hook
        HookRunner-->>Agent: Hook completed
    end
    
    Agent-->>User: Final response
```

**Sources:** [README.md:611-659](), [10-cli/README.md:48-77]()

### Tool Execution with Hooks

| Phase | Action | Hook Type | Configuration | Example |
|-------|--------|-----------|---------------|---------|
| **Pre-Tool** | Validation before tool runs | `PreToolUse:Write`, `PreToolUse:Bash` | `settings.json` hooks section | Validate file path, check permissions |
| **Tool Execution** | Actual tool operation | N/A | Tool permissions flags | Write file, run bash command |
| **Post-Tool** | Verification after tool runs | `PostToolUse:Write`, `PostToolUse:Bash` | `settings.json` hooks section | Security scan, format code, run tests |

**Sources:** [README.md:273-295](), [06-hooks/README.md:1-600]()

## Feature Integration Patterns

Features are designed to work together, creating powerful compound workflows:

### Multi-Feature Integration Example

```mermaid
graph TB
    UserRequest["User: 'Review this PR'"]
    
    UserRequest --> Memory["1. Memory Auto-Load<br/>./CLAUDE.md team standards"]
    
    Memory --> SlashCheck["2. Check for /review-pr command<br/>.claude/commands/review-pr.md"]
    
    SlashCheck --> SkillCheck["3. Match relevant skills<br/>.claude/skills/code-review/SKILL.md"]
    
    SkillCheck --> MCPFetch["4. MCP: Fetch PR data<br/>mcp.json github config<br/>/mcp__github__get_pr"]
    
    MCPFetch --> Delegate1["5. Delegate to code-reviewer<br/>.claude/agents/code-reviewer.md"]
    
    Delegate1 --> Delegate2["6. Delegate to test-engineer<br/>.claude/agents/test-engineer.md"]
    
    Delegate2 --> PreCommit["7. Fire PreCommit hook<br/>~/.claude/hooks/pre-commit.sh"]
    
    PreCommit --> Synthesize["8. Main agent synthesizes<br/>all results"]
    
    Synthesize --> Output["9. Return comprehensive review"]
```

**Sources:** [README.md:611-659](), [07-plugins/README.md:1-600]()

### Plugin Bundle Structure

Plugins combine multiple feature types into a cohesive unit:

```mermaid
graph TB
    Plugin["plugin.yaml<br/>Plugin Manifest"]
    
    Plugin --> Commands["commands/<br/>Custom slash commands"]
    Plugin --> Agents["agents/<br/>Specialized subagents"]
    Plugin --> MCPConfig["mcp/<br/>External integrations"]
    Plugin --> Hooks["hooks/<br/>Automation scripts"]
    Plugin --> Scripts["scripts/<br/>Helper scripts"]
    Plugin --> Templates["templates/<br/>Document templates"]
    
    Commands --> Cmd1["review-pr.md"]
    Commands --> Cmd2["check-security.md"]
    Commands --> Cmd3["check-tests.md"]
    
    Agents --> Agent1["security-reviewer.md"]
    Agents --> Agent2["test-checker.md"]
    Agents --> Agent3["performance-analyzer.md"]
    
    MCPConfig --> MCP1["github-config.json"]
    
    Hooks --> Hook1["pre-review.js"]
    Hooks --> Hook2["post-review.js"]
```

**Sources:** [07-plugins/README.md:1-600](), [INDEX.md:143-238]()

## Key Terminology

| Term | Definition | File Reference | Example |
|------|------------|----------------|---------|
| **Slash Command** | User-invoked markdown file with instructions | `.claude/commands/*.md` | `/optimize`, `/pr` |
| **Memory** | Persistent context in `CLAUDE.md` files | `CLAUDE.md` | Project standards, team preferences |
| **Skill** | Auto-invoked capability with `SKILL.md` definition | `.claude/skills/*/SKILL.md` | Code review skill with scripts |
| **Subagent** | Specialized AI with isolated context | `.claude/agents/*.md` | `code-reviewer.md`, `test-engineer.md` |
| **MCP Server** | External tool/API integration | `mcp.json` | GitHub, Database, Slack |
| **Hook** | Event-triggered shell script | `~/.claude/hooks/*.sh` | `pre-commit.sh`, `format-code.sh` |
| **Plugin** | Bundle of commands, agents, MCP, hooks | `plugin.yaml` | PR review plugin, DevOps plugin |
| **Checkpoint** | Conversation state snapshot | Built-in | `/checkpoint save "description"` |
| **Tool** | Built-in capability | N/A | `Read`, `Write`, `Bash`, `Edit`, `Grep`, `Glob` |
| **Context Window** | Token limit for conversation | N/A | Main agent vs subagent contexts |
| **Delegation** | Passing work to a subagent | Automatic | Main agent → code-reviewer subagent |
| **Auto-invocation** | Automatic triggering by relevance | Skills, Subagents | Skill matches user request keywords |
| **REPL Mode** | Interactive command loop | `claude` (no flags) | Conversational interface |
| **Print Mode** | Non-interactive single query | `claude -p` | Scriptable, pipe-able |
| **Headless Mode** | Non-interactive automation | `claude --headless` | CI/CD integration |

**Sources:** [README.md:1-748](), [claude_concepts_guide.md:1-3000](), [10-cli/README.md:1-603]()

## System Design Principles

The architecture follows these core principles:

| Principle | Description | Implementation |
|-----------|-------------|----------------|
| **Separation of Concerns** | Each feature type has distinct responsibility | Slash commands ≠ Skills ≠ Subagents |
| **Configuration Hierarchy** | Project settings override global settings | `.claude/` > `~/.claude/` |
| **Context Isolation** | Subagents get clean contexts | Prevents context pollution in main thread |
| **Event-Driven Automation** | Hooks trigger on specific events | `PreToolUse`, `PostCommit`, etc. |
| **Declarative Configuration** | YAML frontmatter defines behavior | `SKILL.md`, agent `.md` files |
| **Progressive Enhancement** | Start simple, add complexity as needed | Slash commands → Skills → Plugins |
| **Git-Friendly** | Project configs are version controlled | `.claude/` tracked, `~/.claude/` ignored |

**Sources:** [README.md:664-681](), [LEARNING-ROADMAP.md:9-18]()

---

# Page: Learning Roadmap

# Learning Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a structured learning path for mastering Claude Code features, organized by complexity and dependencies. The roadmap maps the 10 numbered feature directories in this repository to a progressive 5-week curriculum with exercises, milestones, and time estimates.

For architectural concepts and terminology, see [Architecture & Core Concepts](#1.1). For CLI command reference, see [CLI Interface](#2.1). For specific feature implementation details, see sections 3-8.

## Learning Philosophy

The repository's numbered directories ([README.md:33-50]()) reflect three organizing principles:

| Principle | Description | Impact on Ordering |
|-----------|-------------|-------------------|
| **Dependencies** | Foundational concepts before dependent features | Memory before Skills, Commands before Plugins |
| **Complexity** | Simple features before advanced capabilities | Slash Commands before Planning Mode |
| **Frequency** | Common usage patterns taught early | Daily tools (Commands, Memory) before specialized tools (Headless Mode) |

This ordering ensures immediate productivity while building toward advanced capabilities.

Sources: [LEARNING-ROADMAP.md:9-18](), [README.md:33-50]()

## Feature Learning Sequence

### Complete Learning Path Diagram

```mermaid
graph TD
    CLI["10. CLI Reference<br/>claude -p, --model, --tools<br/>Anytime Reference"]
    
    START["1. Slash Commands<br/>.claude/commands/*.md<br/>30 min - START HERE"]
    MEMORY["2. Memory<br/>CLAUDE.md files<br/>45 min"]
    SKILLS["3. Skills<br/>.claude/skills/*/SKILL.md<br/>1 hour"]
    SUBAGENTS["4. Subagents<br/>.claude/agents/*.md<br/>1.5 hours"]
    MCP["5. MCP Protocol<br/>.claude/mcp.json<br/>1 hour"]
    HOOKS["6. Hooks<br/>.claude/hooks/*.sh<br/>1 hour"]
    PLUGINS["7. Plugins<br/>plugin.yaml bundles<br/>2 hours"]
    CHECKPOINTS["8. Checkpoints<br/>/checkpoint save/rewind<br/>45 min"]
    ADVANCED["9. Advanced Features<br/>/plan, --headless, --permission-mode<br/>2-3 hours"]
    
    START --> MEMORY
    MEMORY --> SKILLS
    SKILLS --> SUBAGENTS
    SUBAGENTS --> MCP
    MCP --> HOOKS
    HOOKS --> PLUGINS
    PLUGINS --> CHECKPOINTS
    CHECKPOINTS --> ADVANCED
    
    MEMORY -.->|"Used by"| SKILLS
    MEMORY -.->|"Used by"| SUBAGENTS
    START -.->|"Bundled in"| PLUGINS
    SKILLS -.->|"Bundled in"| PLUGINS
    SUBAGENTS -.->|"Bundled in"| PLUGINS
    MCP -.->|"Bundled in"| PLUGINS
    HOOKS -.->|"Bundled in"| PLUGINS
```

Sources: [LEARNING-ROADMAP.md:22-55](), [README.md:35-50]()

### Feature Dependency Matrix

```mermaid
graph LR
    subgraph "Foundation Layer"
        SLASH["01-slash-commands/<br/>User shortcuts"]
        MEM["02-memory/<br/>CLAUDE.md context"]
        CLI_BASE["10-cli/<br/>Terminal commands"]
    end
    
    subgraph "Automation Layer"
        SKILL["03-skills/<br/>SKILL.md + scripts/"]
        HOOK["06-hooks/<br/>*.sh event scripts"]
    end
    
    subgraph "Integration Layer"
        SUB["04-subagents/<br/>*.md agents"]
        MCP_PROTO["05-mcp/<br/>mcp.json servers"]
    end
    
    subgraph "Composition Layer"
        PLUG["07-plugins/<br/>plugin.yaml"]
        CHECK["08-checkpoints/<br/>/checkpoint commands"]
        ADV["09-advanced-features/<br/>config-examples.json"]
    end
    
    MEM -->|"Auto-loaded by"| SKILL
    MEM -->|"Context for"| SUB
    SLASH -->|"Can invoke"| SKILL
    
    SKILL -->|"Bundled into"| PLUG
    SUB -->|"Bundled into"| PLUG
    MCP_PROTO -->|"Bundled into"| PLUG
    HOOK -->|"Bundled into"| PLUG
    SLASH -->|"Bundled into"| PLUG
    
    CLI_BASE -->|"Configures"| SUB
    CLI_BASE -->|"Configures"| ADV
```

Sources: [README.md:509-568](), [LEARNING-ROADMAP.md:57-72]()

## Five-Week Milestone Structure

### Milestone 1: Essential Productivity (Week 1)

**Directories**: `01-slash-commands/`, `02-memory/`  
**Time**: 1-2 hours  
**Complexity**: ⭐ Beginner

#### Configuration Targets

| Component | File Location | Purpose |
|-----------|---------------|---------|
| Slash Commands | `.claude/commands/optimize.md` | User-invoked shortcuts |
| Project Memory | `./CLAUDE.md` | Team standards |
| Personal Memory | `~/.claude/CLAUDE.md` | User preferences |
| Directory Memory | `./src/api/CLAUDE.md` | Context-specific rules |

#### Hands-on Exercises

```bash
# Exercise 1: Install first command
mkdir -p .claude/commands
cp 01-slash-commands/optimize.md .claude/commands/

# Exercise 2: Create project memory
cp 02-memory/project-CLAUDE.md ./CLAUDE.md

# Exercise 3: Test integration
# In Claude Code: /optimize
```

#### Success Criteria

- [ ] Successfully invoke `/optimize` command in Claude Code
- [ ] Claude loads context from `CLAUDE.md` automatically
- [ ] Understand when to use commands vs memory vs skills

Sources: [LEARNING-ROADMAP.md:76-114](), [README.md:128-179]()

### Milestone 2: Automation (Week 2)

**Directories**: `03-skills/`, `06-hooks/`  
**Time**: 2-3 hours  
**Complexity**: ⭐⭐ Intermediate

#### Configuration Targets

| Component | File Structure | Trigger Mechanism |
|-----------|----------------|-------------------|
| Skills | `~/.claude/skills/code-review/SKILL.md` + `scripts/` | Auto-invoked by context |
| Hooks | `~/.claude/hooks/pre-commit.sh` + `settings.json` | Event-triggered |

#### Skills Auto-Invocation Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Claude CLI"
    participant Context as "Context Loader"
    participant Skill as "skills/code-review/SKILL.md"
    participant Script as "scripts/review.sh"
    
    User->>CLI: "Review the auth module"
    CLI->>Context: Load skills from ~/.claude/skills/
    Context->>Context: Parse SKILL.md frontmatter
    Context->>Skill: Match context to skill trigger
    Skill->>Script: Execute scripts/review.sh
    Script-->>CLI: Review results
    CLI-->>User: Formatted output
```

#### Hooks Event Configuration

```bash
# Configure in ~/.claude/hooks-config.json
{
  "hooks": {
    "PreToolUse:Write": "~/.claude/hooks/format-code.sh ${file_path}",
    "PostToolUse:Write": "~/.claude/hooks/security-scan.sh ${file_path}",
    "PreCommit": "~/.claude/hooks/pre-commit.sh"
  }
}
```

Sources: [LEARNING-ROADMAP.md:117-160](), [README.md:183-295](), [README.md:273-285]()

### Milestone 3: Advanced Integration (Week 3-4)

**Directories**: `04-subagents/`, `05-mcp/`, `07-plugins/`  
**Time**: 4-5 hours  
**Complexity**: ⭐⭐⭐ Intermediate-Advanced

#### Integration Architecture

```mermaid
graph TB
    subgraph "Main Agent Context"
        MAIN["Claude Main Agent"]
        DELEG["Delegation Logic"]
    end
    
    subgraph "Subagent Pool"
        CODE_REV[".claude/agents/code-reviewer.md<br/>Isolated context"]
        TEST_ENG[".claude/agents/test-engineer.md<br/>Testing focus"]
        DOC_WRITE[".claude/agents/documentation-writer.md<br/>Doc generation"]
    end
    
    subgraph "External Systems"
        GH_MCP["github-mcp.json<br/>GitHub API"]
        DB_MCP["database-mcp.json<br/>PostgreSQL"]
        FS_MCP["filesystem-mcp.json<br/>File operations"]
    end
    
    subgraph "Plugin Bundle"
        PLUG_YAML["plugin.yaml"]
        PLUG_CMD["commands/"]
        PLUG_AGENT["agents/"]
        PLUG_MCP["mcp/"]
    end
    
    MAIN -->|"Task delegation"| DELEG
    DELEG -->|"Code review task"| CODE_REV
    DELEG -->|"Test generation"| TEST_ENG
    DELEG -->|"Doc writing"| DOC_WRITE
    
    MAIN -->|"/mcp__github__list_prs"| GH_MCP
    CODE_REV -->|"Query DB"| DB_MCP
    
    PLUG_YAML -->|"Bundles"| PLUG_CMD
    PLUG_YAML -->|"Bundles"| PLUG_AGENT
    PLUG_YAML -->|"Bundles"| PLUG_MCP
```

#### MCP Configuration Examples

```bash
# Exercise 1: Set up GitHub MCP
export GITHUB_TOKEN="ghp_xxxxx"
cp 05-mcp/github-mcp.json ~/.claude/mcp.json

# Exercise 2: Test MCP commands
# In Claude Code:
# /mcp__github__list_prs
# /mcp__github__get_pr 456

# Exercise 3: Install subagents
mkdir -p .claude/agents
cp 04-subagents/code-reviewer.md .claude/agents/
cp 04-subagents/test-engineer.md .claude/agents/

# Exercise 4: Install complete plugin
# In Claude Code: /plugin install pr-review
```

Sources: [LEARNING-ROADMAP.md:163-213](), [README.md:228-316](), [10-cli/README.md:263-298]()

### Milestone 4: Power User (Week 5+)

**Directories**: `08-checkpoints/`, `09-advanced-features/`  
**Time**: 3-4 hours  
**Complexity**: ⭐⭐⭐⭐⭐ Advanced

#### Advanced Feature Configuration Matrix

| Feature | CLI Flag | Config File | Use Case |
|---------|----------|-------------|----------|
| Planning Mode | `/plan` | `config-examples.json:planning` | Complex feature design |
| Extended Thinking | `/think` | `config-examples.json:extendedThinking` | Architectural decisions |
| Permission Modes | `--permission-mode plan` | `settings.json:permissions` | Safe code review |
| Background Tasks | Auto-detected | `config-examples.json:backgroundTasks` | Long operations |
| Headless Mode | `--headless --task` | CI/CD scripts | Automated reviews |
| Session Management | `/session new/switch/list` | Session state files | Multi-feature work |

#### Checkpoint Branching Workflow

```mermaid
graph LR
    A["Working State"] -->|"/checkpoint save working"| B["Checkpoint: working"]
    B -->|"Implement Approach A"| C["State A"]
    B -->|"/checkpoint rewind working"| D["Restored State"]
    D -->|"Implement Approach B"| E["State B"]
    C -->|"/checkpoint diff"| E
    E -->|"Select best approach"| F["Final State"]
```

#### Headless CI/CD Integration

```bash
# Exercise 3: Headless mode in CI/CD
# .github/workflows/ci.yml example:
claude-code --headless \
  --task "Run tests and generate report" \
  --output-format json \
  --max-turns 3
```

Sources: [LEARNING-ROADMAP.md:216-271](), [README.md:362-460](), [10-cli/README.md:305-343]()

### Milestone 5: CLI Mastery (Anytime)

**Directory**: `10-cli/`  
**Time**: 1 hour  
**Complexity**: ⭐⭐ Beginner+

#### CLI Mode Comparison

```mermaid
graph TD
    INPUT["User Input"] -->|"Default"| INTERACTIVE["Interactive REPL<br/>claude 'query'"]
    INPUT -->|"-p flag"| PRINT["Print Mode<br/>claude -p 'query'"]
    INPUT -->|"-c flag"| CONTINUE["Continue Session<br/>claude -c"]
    INPUT -->|"-r flag"| RESUME["Resume Named<br/>claude -r 'session-id'"]
    
    INTERACTIVE -->|"Features"| INT_FEAT["Multi-turn conversation<br/>Tab completion<br/>Command history<br/>Slash commands"]
    PRINT -->|"Features"| PRINT_FEAT["Single query<br/>Scriptable<br/>Pipeable<br/>--output-format json"]
    CONTINUE -->|"Loads"| RECENT["Most recent<br/>conversation state"]
    RESUME -->|"Loads"| NAMED["Specific session<br/>by ID or name"]
```

#### CLI Flag Categories

| Category | Flags | File References |
|----------|-------|-----------------|
| **Core Modes** | `-p`, `-c`, `-r`, `--continue`, `--resume` | [10-cli/README.md:26-36]() |
| **Model Config** | `--model`, `--fallback-model`, `--agent`, `--agents` | [10-cli/README.md:78-101]() |
| **System Prompt** | `--system-prompt`, `--system-prompt-file`, `--append-system-prompt` | [10-cli/README.md:103-122]() |
| **Permissions** | `--tools`, `--allowedTools`, `--disallowedTools`, `--permission-mode` | [10-cli/README.md:124-149]() |
| **Output Format** | `--output-format`, `--json-schema`, `--verbose` | [10-cli/README.md:151-176]() |
| **MCP** | `--mcp-config`, `--strict-mcp-config` | [10-cli/README.md:196-211]() |
| **Advanced** | `--max-turns`, `--headless`, `--debug`, `--betas` | [10-cli/README.md:236-259]() |

#### Script Integration Examples

```bash
# Piping for log analysis
tail -1000 error.log | claude -p "summarize errors"

# JSON output for programmatic use
claude -p --output-format json "list functions" | jq '.functions[]'

# CI/CD integration with schema validation
claude -p --json-schema '{"type":"object","properties":{"issues":{"type":"array"}}}' \
  "review changes for security issues"
```

Sources: [LEARNING-ROADMAP.md:274-326](), [10-cli/README.md:1-605]()

## Quick Start Paths

### 15-Minute Quick Win

**Goal**: First working slash command

```bash
# 1. Copy command file (5 min)
mkdir -p .claude/commands
cp 01-slash-commands/optimize.md .claude/commands/

# 2. Test in Claude Code (5 min)
# Type: /optimize

# 3. Read documentation (5 min)
cat 01-slash-commands/README.md
```

**File Locations**:
- Source: [01-slash-commands/optimize.md]()
- Target: `.claude/commands/optimize.md`
- Documentation: [01-slash-commands/README.md]()

Sources: [LEARNING-ROADMAP.md:329-339]()

### 1-Hour Essential Setup

**Goal**: Commands + Memory + Skills working together

```bash
# Slash commands (15 min)
cp 01-slash-commands/optimize.md .claude/commands/
cp 01-slash-commands/pr.md .claude/commands/

# Project memory (15 min)
cp 02-memory/project-CLAUDE.md ./CLAUDE.md
# Edit CLAUDE.md to match your project standards

# Install skill (15 min)
cp -r 03-skills/code-review ~/.claude/skills/

# Test integration (15 min)
# In Claude: /pr
# Observe: memory loaded + skill auto-invoked + command executed
```

Sources: [LEARNING-ROADMAP.md:342-350](), [README.md:104-117]()

### Weekend Power User Path

**Day 1 (6 hours)**:
- Morning: Milestones 1 & 2 (Commands, Memory, Skills, Hooks)
- Afternoon: Milestone 3 Part 1 (Subagents, MCP)

**Day 2 (4 hours)**:
- Morning: Milestone 3 Part 2 (Plugins)
- Afternoon: Milestone 4 (Checkpoints, Advanced Features)

**Deliverable**: Complete custom plugin for team workflow

```bash
# Day 1 Morning: Foundation
cp 01-slash-commands/*.md .claude/commands/
cp 02-memory/project-CLAUDE.md ./CLAUDE.md
cp -r 03-skills/code-review ~/.claude/skills/
cp 06-hooks/pre-commit.sh ~/.claude/hooks/
chmod +x ~/.claude/hooks/pre-commit.sh

# Day 1 Afternoon: Integration
export GITHUB_TOKEN="token"
cp 05-mcp/github-mcp.json ~/.claude/mcp.json
cp 04-subagents/*.md .claude/agents/

# Day 2: Advanced
# Create custom plugin bundle (see 07-plugins/)
# Test checkpoint workflow
# Configure headless mode for CI/CD
```

Sources: [LEARNING-ROADMAP.md:354-370]()

## Progress Tracking Checklist

### Week 1: Foundations

```bash
# Installation verification
ls -la .claude/commands/optimize.md
ls -la ./CLAUDE.md

# Feature test
# In Claude: /optimize
# Verify: Claude references standards from CLAUDE.md
```

**Checklist**:
- [ ] `01-slash-commands/README.md` read and understood
- [ ] `02-memory/README.md` read and understood
- [ ] Created custom slash command
- [ ] Set up project memory with team standards
- [ ] Milestone 1 hands-on exercises completed

### Week 2: Automation

```bash
# Skill installation verification
ls -la ~/.claude/skills/code-review/SKILL.md
ls -la ~/.claude/skills/code-review/scripts/

# Hook configuration verification
cat ~/.claude/hooks-config.json
ls -la ~/.claude/hooks/pre-commit.sh
```

**Checklist**:
- [ ] `03-skills/README.md` read and understood
- [ ] `06-hooks/README.md` read and understood
- [ ] Skill auto-invoked when relevant context detected
- [ ] Pre-commit hook runs before git commits
- [ ] Created custom skill or hook
- [ ] Milestone 2 hands-on exercises completed

### Week 3-4: Integration

```bash
# MCP verification
echo $GITHUB_TOKEN
cat ~/.claude/mcp.json

# Subagent verification
ls -la .claude/agents/*.md

# Plugin verification
# In Claude: /plugin list
```

**Checklist**:
- [ ] `04-subagents/README.md` read and understood
- [ ] `05-mcp/README.md` read and understood
- [ ] `07-plugins/README.md` read and understood
- [ ] Successfully queried GitHub via MCP
- [ ] Claude delegated task to subagent
- [ ] Installed and used plugin
- [ ] Milestone 3 hands-on exercises completed

### Week 5+: Mastery

```bash
# Checkpoint verification
# In Claude: /checkpoint save test
# In Claude: /checkpoint list

# Headless verification
claude-code --headless --task "Run tests" --output-format json

# CLI mastery verification
claude -p --output-format json "query" | jq '.'
```

**Checklist**:
- [ ] `08-checkpoints/README.md` read and understood
- [ ] `09-advanced-features/README.md` read and understood
- [ ] `10-cli/README.md` read and understood
- [ ] Created and reverted to checkpoint
- [ ] Used planning mode for complex feature
- [ ] Ran Claude Code in headless mode
- [ ] Used CLI for scripting and piping
- [ ] Milestones 4 & 5 hands-on exercises completed

Sources: [LEARNING-ROADMAP.md:428-463]()

## Common Learning Challenges

### Challenge: Feature Overlap Confusion

**Problem**: Slash commands, skills, and subagents seem redundant

**Solution**: Reference distinction table

| Feature | Invocation | Persistence | Isolation | Use When |
|---------|-----------|------------|-----------|----------|
| Slash Command | Manual `/cmd` | Session only | No | Quick shortcuts, explicit actions |
| Skill | Auto by context | Filesystem | No | Automated workflows, always-on expertise |
| Subagent | Auto delegation | Task-scoped | Yes | Complex tasks requiring focus |

**Example Scenario**:
- Use **Slash Command** for: `/pr` to start PR review workflow
- Use **Skill** for: Auto-invoked code quality checks during review
- Use **Subagent** for: Delegated security audit with isolated context

Sources: [LEARNING-ROADMAP.md:466-482](), [README.md:56-71]()

### Challenge: Configuration File Locations

**Problem**: Files not loading, uncertain where to place configurations

**Solution**: Configuration hierarchy diagram

```mermaid
graph TB
    subgraph "Personal Scope"
        GLOBAL["~/.claude/<br/>Global user config"]
        GLOBAL_CMD["~/.claude/commands/*.md"]
        GLOBAL_SKILL["~/.claude/skills/*/"]
        GLOBAL_AGENT["~/.claude/agents/*.md"]
        GLOBAL_HOOK["~/.claude/hooks/*.sh"]
        GLOBAL_MCP["~/.claude/mcp.json"]
    end
    
    subgraph "Project Scope"
        PROJECT[".claude/<br/>Project config"]
        PROJECT_CMD[".claude/commands/*.md"]
        PROJECT_SKILL[".claude/skills/*/"]
        PROJECT_AGENT[".claude/agents/*.md"]
        PROJECT_MCP[".claude/mcp.json"]
    end
    
    subgraph "Directory Scope"
        DIR_MEM["./src/api/CLAUDE.md<br/>Context-specific"]
    end
    
    subgraph "Root Memory"
        ROOT["./CLAUDE.md<br/>Project-wide context"]
    end
    
    GLOBAL --> GLOBAL_CMD
    GLOBAL --> GLOBAL_SKILL
    GLOBAL --> GLOBAL_AGENT
    GLOBAL --> GLOBAL_HOOK
    GLOBAL --> GLOBAL_MCP
    
    PROJECT --> PROJECT_CMD
    PROJECT --> PROJECT_SKILL
    PROJECT --> PROJECT_AGENT
    PROJECT --> PROJECT_MCP
    
    PROJECT_CMD -.->|"Overrides"| GLOBAL_CMD
    PROJECT_SKILL -.->|"Overrides"| GLOBAL_SKILL
    PROJECT_AGENT -.->|"Overrides"| GLOBAL_AGENT
    PROJECT_MCP -.->|"Overrides"| GLOBAL_MCP
    
    DIR_MEM -.->|"Most specific"| ROOT
```

**Precedence Rule**: Directory Memory > Project Config > Global Config

Sources: [README.md:509-568](), [LEARNING-ROADMAP.md:466-482]()

### Challenge: Understanding Auto-Invocation

**Problem**: Unclear when skills auto-trigger vs when to use commands

**Solution**: Invocation decision tree

```mermaid
graph TD
    TASK["Development Task"]
    
    TASK -->|"Do I need this<br/>every time?"| ALWAYS{"Always-on?"}
    ALWAYS -->|"Yes"| SKILL["Skill<br/>Auto-invoked by context"]
    ALWAYS -->|"No"| EXPLICIT{"Explicit control?"}
    
    EXPLICIT -->|"Yes"| COMMAND["Slash Command<br/>Manual invocation"]
    EXPLICIT -->|"No"| COMPLEX{"Complex task?"}
    
    COMPLEX -->|"Yes"| SUBAGENT["Subagent<br/>Auto-delegated"]
    COMPLEX -->|"No"| EVENT{"Event-driven?"}
    
    EVENT -->|"Yes"| HOOK["Hook<br/>Event-triggered"]
    EVENT -->|"No"| BUNDLE{"Multiple features?"}
    
    BUNDLE -->|"Yes"| PLUGIN["Plugin<br/>Bundled solution"]
    BUNDLE -->|"No"| COMMAND
```

**Examples**:
- Code review standards → **Skill** (always check on code changes)
- Start PR workflow → **Slash Command** (explicit action)
- Security audit → **Subagent** (complex, needs isolation)
- Pre-commit validation → **Hook** (event-triggered)

Sources: [README.md:56-71](), [LEARNING-ROADMAP.md:466-482]()

## Next Steps After Completion

Once all milestones are achieved:

1. **Team Documentation** ([11.2](#11.2))
   - Document custom configuration
   - Create team-specific slash commands
   - Define project memory standards

2. **Custom Plugin Development** ([7.1](#7.1))
   - Bundle team workflows into plugins
   - Create `plugin.yaml` with dependencies
   - Distribute via Git or plugin marketplace

3. **CI/CD Integration** ([9.2](#9.2))
   - Configure headless mode in `.github/workflows/`
   - Set up automated code review pipeline
   - Integrate with existing quality gates

4. **Advanced Workflows** ([10.4](#10.4))
   - Combine multiple features for complex scenarios
   - Create end-to-end automation pipelines
   - Optimize based on usage patterns

Sources: [LEARNING-ROADMAP.md:485-495]()

## Time Allocation Summary

| Phase | Duration | Cumulative | Features Covered |
|-------|----------|------------|------------------|
| Week 1: Foundations | 1-2 hours | 2 hours | Commands, Memory |
| Week 2: Automation | 2-3 hours | 5 hours | Skills, Hooks |
| Week 3-4: Integration | 4-5 hours | 10 hours | Subagents, MCP, Plugins |
| Week 5+: Mastery | 3-4 hours | 14 hours | Checkpoints, Advanced, CLI |
| **Total** | **11-13 hours** | **14 hours** | **All 10 features** |

Recommended pace: 2-3 hours per week over 5 weeks for sustainable learning with practice time between sessions.

Sources: [LEARNING-ROADMAP.md:57-72](), [README.md:50]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



This page provides installation instructions and guides you through your first interactions with Claude Code. It covers basic CLI usage and quick-start workflows to get productive within 15 minutes to 1 hour.

For comprehensive CLI reference including all flags, output formats, and advanced usage, see [CLI Interface](#2.1). For a structured multi-week learning path, see [Learning Roadmap](#1.2).

---

## Installation & Setup

### Installing Claude Code

Claude Code is distributed as an npm package:

```bash
# Install globally
npm install -g @anthropic-ai/claude-code

# Verify installation
claude --version
```

Sources: [10-cli/README.md:545-551]()

### API Key Configuration

Set your Anthropic API key as an environment variable:

```bash
# Set for current session
export ANTHROPIC_API_KEY=your-key-here

# Add to shell profile for persistence
echo 'export ANTHROPIC_API_KEY=your-key-here' >> ~/.zshrc
# or
echo 'export ANTHROPIC_API_KEY=your-key-here' >> ~/.bashrc
```

Sources: [10-cli/README.md:556-560]()

### Verification

Test your setup with a simple query:

```bash
# Interactive mode
claude

# Or print mode for non-interactive query
claude -p "what is 2+2?"
```

Sources: [10-cli/README.md:58-76]()

---

## Understanding Claude Code Modes

### Interactive Mode vs Print Mode

```mermaid
graph LR
    CLI["claude command"]
    Interactive["Interactive Mode"]
    Print["Print Mode -p"]
    
    CLI -->|"default"| Interactive
    CLI -->|"--print flag"| Print
    
    Interactive -->|"Features"| IntFeatures["Multi-turn conversation<br/>Tab completion<br/>Command history<br/>Slash commands"]
    Print -->|"Features"| PrintFeatures["Single query<br/>Scriptable<br/>Pipeable<br/>JSON output"]
    
    IntFeatures -->|"Use for"| IntUse["Development sessions<br/>Exploratory work<br/>Complex tasks"]
    PrintFeatures -->|"Use for"| PrintUse["CI/CD integration<br/>Scripts<br/>Automation"]
```

**Interactive Mode Diagram: Command Execution Flow**

Sources: [10-cli/README.md:47-76]()

### Interactive Mode (REPL)

Start an interactive session for multi-turn conversations:

```bash
# Start interactive session
claude

# Start with initial prompt
claude "explain this project"
```

Features available in interactive mode:
- Multi-turn conversation with context preservation
- Tab completion for commands
- Command history (↑/↓ arrow keys)
- Slash commands (`/optimize`, `/checkpoint`, etc.)
- Real-time tool execution

Sources: [10-cli/README.md:58-65]()

### Print Mode (Non-Interactive)

Use print mode for single queries, scripting, and CI/CD:

```bash
# Single query
claude -p "what does this function do?"

# Process file content via pipe
cat error.log | claude -p "explain this error"

# Chain with other tools
claude -p "list todos" | grep "URGENT"

# JSON output for programmatic processing
claude -p --output-format json "analyze main.py"
```

Sources: [10-cli/README.md:66-76](), [10-cli/README.md:163-176]()

---

## Directory Structure Setup

### Project Configuration Hierarchy

```mermaid
graph TB
    ProjectRoot["Project Root Directory"]
    ClaudeDir[".claude/"]
    Commands["commands/"]
    Agents["agents/"]
    Skills["skills/"]
    MCPConfig["mcp.json"]
    Settings["settings.json"]
    ProjectMem["CLAUDE.md"]
    
    ProjectRoot --> ClaudeDir
    ProjectRoot --> ProjectMem
    ClaudeDir --> Commands
    ClaudeDir --> Agents
    ClaudeDir --> Skills
    ClaudeDir --> MCPConfig
    ClaudeDir --> Settings
    
    Commands --> CommandFiles["*.md files<br/>slash commands"]
    Agents --> AgentFiles["*.md files<br/>subagent configs"]
    Skills --> SkillDirs["*/SKILL.md<br/>skill definitions"]
```

**Directory Structure: Project Configuration Layout**

Sources: [README.md:506-567](), [QUICK_REFERENCE.md:236-260]()

### Creating Configuration Directories

```bash
# Create project configuration directories
mkdir -p .claude/commands
mkdir -p .claude/agents
mkdir -p .claude/skills

# Create personal configuration directories
mkdir -p ~/.claude/commands
mkdir -p ~/.claude/agents
mkdir -p ~/.claude/skills
mkdir -p ~/.claude/hooks
```

The `.claude/` directory in your project root contains project-wide configurations tracked in git. The `~/.claude/` directory in your home directory contains personal preferences not tracked in git.

Sources: [README.md:506-567](), [INDEX.md:236-260]()

---

## Quick Start Paths

### 15-Minute First Win

Get your first productivity boost by installing and using a slash command:

```bash
# 1. Create commands directory
mkdir -p .claude/commands

# 2. Copy a slash command from the repository
cp 01-slash-commands/optimize.md .claude/commands/

# 3. Start Claude Code
claude

# 4. Try the command (in Claude prompt)
/optimize
```

**First Slash Command Installation Sequence**

```mermaid
sequenceDiagram
    participant User
    participant FileSystem as "File System"
    participant Claude as "Claude Code"
    
    User->>FileSystem: "mkdir -p .claude/commands"
    User->>FileSystem: "cp optimize.md .claude/commands/"
    User->>Claude: "Start: claude"
    Claude->>FileSystem: "Scan .claude/commands/"
    FileSystem-->>Claude: "Found: optimize.md"
    Claude->>Claude: "Register /optimize command"
    User->>Claude: "Type: /optimize"
    Claude->>FileSystem: "Load optimize.md content"
    FileSystem-->>Claude: "Return prompt template"
    Claude->>User: "Execute optimization analysis"
```

Sources: [README.md:96-102](), [LEARNING-ROADMAP.md:92-108]()

### 1-Hour Essential Setup

Build a foundation with commands, memory, and skills:

```bash
# 1. Install multiple slash commands (15 min)
mkdir -p .claude/commands
cp 01-slash-commands/*.md .claude/commands/

# 2. Create project memory (15 min)
cp 02-memory/project-CLAUDE.md ./CLAUDE.md
# Edit CLAUDE.md to match your project standards

# 3. Install a skill (15 min)
mkdir -p ~/.claude/skills
cp -r 03-skills/code-review ~/.claude/skills/

# 4. Try them together (15 min)
claude
# Use /optimize, check that CLAUDE.md context is loaded,
# say "review this code" to trigger the skill
```

Sources: [README.md:104-117](), [LEARNING-ROADMAP.md:78-114]()

### Weekend Full Setup

Achieve complete configuration with all features:

**Day 1 (6 hours):**
- Slash Commands (1 hour)
- Memory hierarchy (1 hour)
- Skills installation (2 hours)
- Hooks setup (2 hours)

**Day 2 (6 hours):**
- Subagents configuration (2 hours)
- MCP protocol setup (2 hours)
- Plugin installation (2 hours)

Sources: [README.md:119-124](), [LEARNING-ROADMAP.md:354-370]()

---

## First Example: Using a Slash Command

### Installation

The `optimize.md` slash command analyzes code for performance issues:

```bash
# Copy the command file
cp 01-slash-commands/optimize.md .claude/commands/

# Verify installation
ls -la .claude/commands/optimize.md
```

### Command Structure

Slash command files are Markdown documents with YAML frontmatter:

```markdown
---
name: Code Optimization
description: Analyze code for performance issues and suggest optimizations
tags: performance, analysis
---

# Code Optimization

Review the provided code for the following issues in order of priority:

1. **Performance bottlenecks** - identify O(n²) operations
2. **Memory leaks** - find unreleased resources
3. **Algorithm improvements** - suggest better data structures
4. **Caching opportunities** - identify repeated computations
5. **Concurrency issues** - find race conditions

Format your response with:
- Issue severity (Critical/High/Medium/Low)
- Location in code
- Explanation
- Recommended fix with code example
```

Sources: [claude_concepts_guide.md:75-99](), [01-slash-commands/optimize.md:1-25]() (example structure)

### Usage in Interactive Mode

```bash
# Start Claude Code
claude

# Type the command
/optimize

# Claude loads the prompt and waits for code input
# Paste or reference your code
# Claude executes the optimization analysis
```

**Slash Command Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Code"
    participant FS as "File System .claude/commands/"
    participant API as "Claude API"
    
    User->>Claude: "Type: /optimize"
    Claude->>FS: "Search for optimize.md"
    FS-->>Claude: "Return file contents"
    Claude->>Claude: "Parse YAML frontmatter"
    Claude->>Claude: "Load prompt template"
    Claude->>User: "Display prompt context"
    User->>Claude: "Provide code to analyze"
    Claude->>API: "Send prompt + code"
    API-->>Claude: "Return analysis"
    Claude->>User: "Display optimization suggestions"
```

Sources: [claude_concepts_guide.md:180-196](), [README.md:134-150]()

---

## Second Example: Creating Project Memory

### What is Memory?

Memory (`CLAUDE.md` files) provides persistent context that Claude automatically loads. It stores project standards, coding conventions, and team preferences.

Sources: [README.md:155-179](), [02-memory/README.md:1-50]() (general structure)

### Creating Your First CLAUDE.md

```bash
# Copy template to project root
cp 02-memory/project-CLAUDE.md ./CLAUDE.md

# Edit for your project
vim CLAUDE.md
```

### Example Project Memory Structure

```markdown
# Project Configuration

## Tech Stack
- Language: TypeScript
- Framework: React 18
- Database: PostgreSQL
- Testing: Jest

## Coding Standards
- Use functional components with hooks
- Maximum line length: 100 characters
- 2-space indentation
- camelCase for variables/functions
- PascalCase for components

## Git Workflow
- Branch naming: feature/description or fix/description
- Conventional commits required
- PR required before merge
- Minimum 1 approval
```

Sources: [claude_concepts_guide.md:605-697](), [02-memory/project-CLAUDE.md:1-100]() (example structure)

### Memory Loading Hierarchy

```mermaid
graph TB
    Session["Claude Session Start"]
    LoadMem["Load Memory Files"]
    Global["~/.claude/CLAUDE.md<br/>Personal preferences"]
    Project["./CLAUDE.md<br/>Project root"]
    Directory["./src/api/CLAUDE.md<br/>Directory-specific"]
    
    Session --> LoadMem
    LoadMem --> Global
    LoadMem --> Project
    LoadMem --> Directory
    
    Global -.->|"Lowest priority"| Priority["Priority Order"]
    Project -.->|"Medium priority"| Priority
    Directory -.->|"Highest priority"| Priority
    
    Priority --> Context["Combined Context<br/>Sent to API"]
```

**Memory Loading Priority Diagram**

Sources: [claude_concepts_guide.md:559-579](), [README.md:167-176]()

### Verification

Test that memory is loaded:

```bash
# Start Claude
claude

# Ask a question that relates to your project standards
# Example: "What testing framework should I use?"
# Claude should respond using context from CLAUDE.md
```

Sources: [README.md:178-179]()

---

## Third Example: CLI Automation

### Print Mode for Scripts

Use print mode (`-p` flag) for non-interactive automation:

```bash
# Analyze a specific file
claude -p "review this file for bugs" < src/auth.ts

# Process error logs
tail -100 error.log | claude -p "summarize these errors"

# Generate JSON output for scripting
claude -p --output-format json "list all functions in main.py" | jq '.functions[]'
```

Sources: [10-cli/README.md:66-76](), [10-cli/README.md:370-393]()

### Basic Shell Integration

```bash
# Create an alias for common queries
alias code-review='claude -p "review this code for issues"'

# Use in scripts
for file in src/*.py; do
  echo "Reviewing $file..."
  cat "$file" | code-review
done
```

Sources: [10-cli/README.md:446-464]()

### Session Continuation

Resume previous conversations:

```bash
# Continue most recent session
claude -c

# Continue in print mode
claude -c -p "check for type errors"

# Resume specific named session
claude -r "feature-auth" "continue implementation"
```

Sources: [10-cli/README.md:30-34](), [10-cli/README.md:222-234]()

---

## Common First-Time Workflows

### Workflow 1: Code Review

```mermaid
graph LR
    Start["Start Claude Code"]
    LoadMem["Load CLAUDE.md<br/>project standards"]
    UseCmd["Use /optimize<br/>slash command"]
    Review["Claude analyzes code<br/>against standards"]
    Suggest["Provide suggestions<br/>with examples"]
    
    Start --> LoadMem
    LoadMem --> UseCmd
    UseCmd --> Review
    Review --> Suggest
```

**Code Review Workflow**

Sources: [README.md:613-627]()

### Workflow 2: Quick Question (Print Mode)

```bash
# Ask a quick question without starting interactive session
claude -p "how do I implement JWT authentication in Express?"

# Process file and get answer
cat config.json | claude -p "explain this configuration"
```

Sources: [10-cli/README.md:66-76]()

### Workflow 3: Documentation Generation

```bash
# Install documentation command
cp 01-slash-commands/generate-api-docs.md .claude/commands/

# Use in interactive session
claude
/generate-api-docs

# Or use in print mode
claude -p "generate API documentation for src/api/" > docs/api.md
```

Sources: [README.md:635-642](), [claude_concepts_guide.md:154-176]()

---

## Verifying Your Setup

### Check Installed Features

```bash
# List installed slash commands
ls -la .claude/commands/

# Check project memory exists
cat CLAUDE.md | head -20

# Verify API key is set
echo $ANTHROPIC_API_KEY | wc -c  # Should be > 0
```

### Test Interactive Mode

```bash
# Start Claude
claude

# Verify memory loading
# Ask: "What are our coding standards?"
# Should reflect content from CLAUDE.md

# Test slash command
/optimize
# Should load the command prompt

# Exit
exit or Ctrl+D
```

### Test Print Mode

```bash
# Simple query
claude -p "what is 2+2?"

# Should output: "4" (or explanation)

# File processing
echo "function test() { console.log('hello'); }" | claude -p "explain this code"

# Should output: explanation of the JavaScript function
```

Sources: [10-cli/README.md:514-528]()

---

## File Reference Table

### Configuration Files You've Created

| File Path | Purpose | Scope | Git Tracked |
|-----------|---------|-------|-------------|
| `.claude/commands/*.md` | Slash commands | Project | Yes |
| `~/.claude/commands/*.md` | Personal commands | User | No |
| `./CLAUDE.md` | Project memory | Project | Yes |
| `~/.claude/CLAUDE.md` | Personal memory | User | No |
| `.claude/mcp.json` | MCP configuration | Project | Yes |
| `.claude/settings.json` | Project settings | Project | Yes |

Sources: [claude_concepts_guide.md:53-60](), [QUICK_REFERENCE.md:236-260]()

---

## Next Steps

### Immediate Next Steps (1 hour)

1. **Install more slash commands** from `01-slash-commands/`
2. **Customize CLAUDE.md** with your actual project standards
3. **Try different CLI modes** (interactive vs print)
4. **Experiment with session continuation** using `-c` flag

### Learning Path Forward (1-2 weeks)

1. **Week 1**: Complete Milestone 1 - Slash Commands + Memory
   - See [Learning Roadmap](#1.2) for structured path
   
2. **Week 2**: Add automation with Skills and Hooks
   - Install skills from `03-skills/`
   - Set up hooks from `06-hooks/`

3. **Week 3+**: Advanced features
   - Configure subagents (see page #5.2)
   - Set up MCP protocol (see page #6.1)
   - Install complete plugins (see page #7.1)

Sources: [LEARNING-ROADMAP.md:330-370](), [README.md:32-50]()

### Reference Materials

- **CLI comprehensive reference**: See [CLI Interface](#2.1)
- **All features overview**: See [Overview](#1)
- **Learning progression**: See [Learning Roadmap](#1.2)
- **Advanced features**: See [Advanced Features](#8)

---

## Troubleshooting

### Command Not Found

**Problem:** `claude: command not found`

**Solution:**
```bash
# Install or reinstall
npm install -g @anthropic-ai/claude-code

# Check npm global bin in PATH
npm config get prefix
# Add to PATH if needed
export PATH="$(npm config get prefix)/bin:$PATH"
```

Sources: [10-cli/README.md:545-552]()

### API Key Not Set

**Problem:** Authentication failed or API key error

**Solution:**
```bash
# Check if key is set
echo $ANTHROPIC_API_KEY

# Set key if empty
export ANTHROPIC_API_KEY=your-key-here

# Make permanent by adding to shell profile
echo 'export ANTHROPIC_API_KEY=your-key-here' >> ~/.zshrc
source ~/.zshrc
```

Sources: [10-cli/README.md:556-560]()

### Slash Command Not Found

**Problem:** `/command` not recognized

**Solution:**
```bash
# Verify file exists and location
ls -la .claude/commands/command-name.md

# Check file naming matches command
# File: optimize.md → Command: /optimize

# Restart Claude Code to reload commands
```

Sources: [claude_concepts_guide.md:180-196]()

### Memory Not Loading

**Problem:** CLAUDE.md context not appearing in responses

**Solution:**
```bash
# Check file exists in correct location
ls -la ./CLAUDE.md

# Verify file is valid Markdown
head -20 CLAUDE.md

# Test by asking: "What are our project standards?"
# Response should reflect CLAUDE.md content
```

Sources: [claude_concepts_guide.md:834-858]()

---

**Summary:** You now have Claude Code installed, understand the basic CLI modes, and have created your first slash command and project memory file. For comprehensive CLI usage including all flags and options, proceed to [CLI Interface](#2.1). For a structured learning path through all features, see [Learning Roadmap](#1.2).

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the `claude` command-line interface (CLI), which is the primary method for interacting with Claude Code from the terminal. It covers command syntax, execution modes, configuration flags, output formats, session management, and integration patterns for scripts and CI/CD pipelines.

For information about features invoked within an interactive Claude session (such as `/optimize` or `/checkpoint`), see [Slash Commands](#3.1). For background tasks and headless automation features, see [Headless Mode & Session Management](#8.3).

Sources: [10-cli/README.md:1-10](), [README.md:463-505]()

---

## Architecture Overview

The Claude CLI provides three primary interaction modes: interactive REPL, print mode (non-interactive), and session resume. Each mode serves different use cases, from exploratory development to automation.

### CLI Execution Flow

```mermaid
graph TB
    User["Terminal User"]
    CLI["claude CLI"]
    Interactive["Interactive REPL Mode"]
    Print["Print Mode<br/>(--print flag)"]
    Resume["Session Resume<br/>(--continue or --resume)"]
    API["Claude API"]
    SessionStore["Session Storage"]
    Output["Terminal Output"]
    
    User -->|"claude [query]"| CLI
    User -->|"claude -p [query]"| CLI
    User -->|"claude -c"| CLI
    User -->|"claude -r [session]"| CLI
    
    CLI -->|"default mode"| Interactive
    CLI -->|"--print"| Print
    CLI -->|"--continue"| Resume
    CLI -->|"--resume"| Resume
    
    Interactive -->|"multi-turn conversation"| API
    Print -->|"single query"| API
    Resume -->|"load context"| SessionStore
    Resume --> API
    
    API --> Output
    Interactive -->|"save state"| SessionStore
    
    Output -->|"text/json/stream-json"| User
```

**Key Components:**

- `claude` binary: The main CLI entry point installed via npm
- Interactive REPL: Multi-turn conversation mode with history and tab completion
- Print Mode: Single-query execution for scripting and piping
- Session Storage: Persistent conversation state for resuming work

Sources: [10-cli/README.md:9-22](), [10-cli/README.md:47-76]()

---

## Command Modes

The CLI operates in three distinct modes, each optimized for different workflows.

### Mode Comparison

```mermaid
graph LR
    subgraph "Interactive Mode"
        I1["claude"]
        I2["claude 'initial prompt'"]
        I1 --> REPL["Multi-turn REPL"]
        I2 --> REPL
        REPL --> IFeatures["Tab completion<br/>Command history<br/>Slash commands<br/>Session persistence"]
    end
    
    subgraph "Print Mode"
        P1["claude -p 'query'"]
        P2["cat file | claude -p"]
        P1 --> Single["Single Query"]
        P2 --> Single
        Single --> PFeatures["Exits after response<br/>Scriptable<br/>Pipeable<br/>JSON output"]
    end
    
    subgraph "Resume Mode"
        R1["claude -c"]
        R2["claude -r 'session-name'"]
        R1 --> Load["Load Previous Session"]
        R2 --> Load
        Load --> RFeatures["Continue conversation<br/>Restore context<br/>Fork sessions"]
    end
```

Sources: [10-cli/README.md:24-36](), [10-cli/README.md:47-76]()

### Mode Selection Matrix

| Mode | Flag | Exit Behavior | Use Case | Example |
|------|------|---------------|----------|---------|
| **Interactive** | (default) | Manual exit (Ctrl+D) | Development, exploration | `claude "explain this project"` |
| **Print** | `-p`, `--print` | After response | Scripting, piping, CI/CD | `claude -p "review code"` |
| **Continue** | `-c`, `--continue` | Loads most recent session | Resume last work | `claude -c` |
| **Resume** | `-r`, `--resume` | Loads named/ID session | Multi-session workflow | `claude -r "feature-auth" "continue"` |

Sources: [10-cli/README.md:24-36](), [10-cli/README.md:39-45]()

---

## Core Commands and Flags

### Primary Commands

| Command | Description | Interactive | Output |
|---------|-------------|-------------|--------|
| `claude` | Start interactive REPL | Yes | Stream to terminal |
| `claude "query"` | REPL with initial prompt | Yes | Stream to terminal |
| `claude -p "query"` | Execute single query | No | Print and exit |
| `cat file \| claude -p "query"` | Process piped input | No | Print and exit |
| `claude -c` | Continue most recent session | Yes | Stream to terminal |
| `claude -c -p "query"` | Continue in print mode | No | Print and exit |
| `claude -r "session-name" "query"` | Resume named session | Yes | Stream to terminal |
| `claude update` | Update to latest version | N/A | Version info |
| `claude mcp` | Configure MCP servers | N/A | Configuration UI |

Sources: [10-cli/README.md:24-36]()

### Essential Flags

| Flag | Short | Description | Example |
|------|-------|-------------|---------|
| `--print` | `-p` | Non-interactive mode | `claude -p "query"` |
| `--continue` | `-c` | Load most recent conversation | `claude -c` |
| `--resume` | `-r` | Resume session by ID or name | `claude -r auth-refactor` |
| `--version` | `-v` | Output version number | `claude -v` |
| `--verbose` | | Enable verbose logging | `claude --verbose` |

Sources: [10-cli/README.md:39-45]()

---

## Model Selection and Configuration

### Model Flags

```mermaid
graph LR
    ModelSelect["Model Selection"]
    
    ModelSelect --> ShortNames["Short Names:<br/>--model sonnet<br/>--model opus<br/>--model haiku"]
    ModelSelect --> FullNames["Full Names:<br/>--model claude-sonnet-4-5-20250929"]
    ModelSelect --> Fallback["--fallback-model<br/>(print mode only)"]
    
    ShortNames --> APICall["Claude API"]
    FullNames --> APICall
    Fallback -.->|"if overloaded"| APICall
```

Sources: [10-cli/README.md:78-101]()

### Model Configuration Table

| Flag | Description | Modes | Example |
|------|-------------|-------|---------|
| `--model` | Set primary model | All | `claude --model opus "complex task"` |
| `--fallback-model` | Fallback when overloaded | Print only | `claude -p --fallback-model sonnet "query"` |
| `--agent` | Specify agent for session | All | `claude --agent my-custom-agent` |
| `--agents` | Define custom subagents (JSON) | All | `claude --agents '{"reviewer": {...}}' "query"` |

**Available Models:**
- `sonnet` or `claude-sonnet-4-5-20250929` (default, balanced)
- `opus` or `claude-opus-4-1-20250929` (most capable)
- `haiku` or `claude-haiku-4-5-20250929` (fastest)

Sources: [10-cli/README.md:78-101](), [README.md:747-748]()

### Custom Subagents Configuration

The `--agents` flag accepts a JSON object defining specialized subagents:

```json
{
  "code-reviewer": {
    "description": "Expert code reviewer. Use proactively after code changes.",
    "prompt": "You are a senior code reviewer. Focus on quality, security, and best practices.",
    "tools": ["Read", "Grep", "Glob", "Bash"],
    "model": "sonnet"
  }
}
```

**Required Fields:**
- `description`: When to invoke the subagent (used by main agent for delegation)
- `prompt`: System prompt for the subagent context

**Optional Fields:**
- `tools`: Array of tool names (inherits all tools if omitted)
- `model`: `sonnet`, `opus`, or `haiku` (uses default if omitted)

Sources: [10-cli/README.md:261-298]()

---

## System Prompt Customization

### System Prompt Flags

| Flag | Description | Precedence | Example |
|------|-------------|------------|---------|
| `--system-prompt` | Replace entire default prompt | Overrides default | `claude --system-prompt "You are a Python expert"` |
| `--system-prompt-file` | Load from file (print mode) | Overrides default | `claude -p --system-prompt-file ./prompt.txt "query"` |
| `--append-system-prompt` | Append to default prompt | Extends default | `claude --append-system-prompt "Always use TypeScript"` |

```mermaid
graph LR
    DefaultPrompt["Default System Prompt"]
    CustomPrompt["--system-prompt"]
    FilePrompt["--system-prompt-file"]
    AppendPrompt["--append-system-prompt"]
    
    DefaultPrompt --> Check{"Custom prompt?"}
    Check -->|"--system-prompt"| CustomPrompt
    Check -->|"--system-prompt-file"| FilePrompt
    Check -->|"--append-system-prompt"| Append["Default + Appended"]
    Check -->|"none"| Use["Use Default"]
    
    CustomPrompt --> API["Claude API"]
    FilePrompt --> API
    Append --> API
    Use --> API
```

Sources: [10-cli/README.md:103-122]()

**Example Use Cases:**

```bash
# Security-focused review
claude --system-prompt "You are a senior security engineer. Focus on vulnerabilities."

# Team standards enforcement
claude --append-system-prompt "Always include unit tests with code examples"

# Complex prompt from file
claude -p --system-prompt-file ./prompts/code-reviewer.txt "review main.py"
```

Sources: [10-cli/README.md:111-122]()

---

## Tool and Permission Management

### Permission Control Flow

```mermaid
graph TB
    Request["User Request"]
    PermMode["Permission Mode"]
    ToolCheck["Tool Availability Check"]
    Execute["Tool Execution"]
    
    Request --> PermMode
    
    PermMode --> Unrestricted["--permission-mode unrestricted<br/>(default)"]
    PermMode --> Plan["--permission-mode plan<br/>(read-only analysis)"]
    PermMode --> Confirm["--permission-mode confirm<br/>(prompt before actions)"]
    
    Unrestricted --> ToolCheck
    Plan --> ToolCheck
    Confirm --> ToolCheck
    
    ToolCheck --> Tools["--tools<br/>(available tools)"]
    ToolCheck --> Allowed["--allowedTools<br/>(no prompt)"]
    ToolCheck --> Disallowed["--disallowedTools<br/>(blocked)"]
    
    Tools --> Execute
    Allowed --> Execute
    Disallowed -.->|"removes tools"| Execute
```

Sources: [10-cli/README.md:124-149]()

### Tool Management Flags

| Flag | Description | Pattern | Example |
|------|-------------|---------|---------|
| `--tools` | Specify available tools | Comma-separated | `--tools "Bash,Edit,Read"` |
| `--allowedTools` | Tools that execute without prompting | Glob patterns | `--allowedTools "Bash(git log:*)" "Read"` |
| `--disallowedTools` | Tools removed from context | Glob patterns | `--disallowedTools "Bash(rm:*)" "Edit"` |
| `--dangerously-skip-permissions` | Skip all permission prompts | Boolean | `--dangerously-skip-permissions` |
| `--permission-mode` | Initial permission mode | `unrestricted`/`plan`/`confirm` | `--permission-mode plan` |
| `--permission-prompt-tool` | MCP tool for permission UI | Tool name | `--permission-prompt-tool mcp_auth` |

**Tool Pattern Syntax:**
- `"Read"` - Allow all Read tool operations
- `"Bash(git log:*)"` - Allow only `git log` commands
- `"Bash(rm -rf:*)"` - Block `rm -rf` commands

Sources: [10-cli/README.md:124-149]()

**Security Examples:**

```bash
# Read-only code review
claude --permission-mode plan "review this codebase"

# Restrict to safe tools
claude --tools "Read,Grep,Glob" -p "find all TODO comments"

# Block dangerous operations
claude --disallowedTools "Bash(rm -rf:*)" "Bash(git push --force:*)"

# Allow specific git commands without prompts
claude --allowedTools "Bash(git status:*)" "Bash(git log:*)"
```

Sources: [10-cli/README.md:136-149]()

---

## Output Formats

### Format Types and Usage

```mermaid
graph LR
    Query["CLI Query"]
    
    Query --> TextFormat["--output-format text<br/>(default)"]
    Query --> JSONFormat["--output-format json"]
    Query --> StreamFormat["--output-format stream-json"]
    
    TextFormat --> TextOutput["Human-readable text<br/>Markdown formatting"]
    JSONFormat --> JSONOutput["Structured JSON object<br/>Scriptable"]
    StreamFormat --> StreamOutput["Streaming JSON events<br/>Real-time processing"]
    
    StreamFormat --> Partial["--include-partial-messages<br/>(streaming events)"]
    JSONFormat --> Schema["--json-schema<br/>(validate structure)"]
```

Sources: [10-cli/README.md:151-176]()

### Output Format Flags

| Flag | Description | Output Structure | Use Case |
|------|-------------|------------------|----------|
| `--output-format text` | Plain text (default) | Markdown-formatted text | Human reading |
| `--output-format json` | Structured JSON | `{"response": "...", ...}` | Script parsing |
| `--output-format stream-json` | Streaming JSON events | Line-delimited JSON | Real-time processing |
| `--input-format` | Input format (print mode) | `text`, `stream-json` | Piped input |
| `--include-partial-messages` | Include streaming events | Requires `stream-json` | Progress updates |
| `--json-schema` | Validate against schema | JSON Schema object | Structured extraction |

Sources: [10-cli/README.md:151-176]()

**Output Format Examples:**

```bash
# Plain text (default)
claude -p "explain this code"

# JSON for programmatic use
claude -p --output-format json "list all functions in main.py"

# Streaming JSON for real-time processing
claude -p --output-format stream-json "generate a long report"

# Structured output with schema validation
claude -p --json-schema '{"type":"object","properties":{"bugs":{"type":"array"}}}' \
  "find bugs and return as JSON"
```

Sources: [10-cli/README.md:161-176]()

---

## Session Management

### Session Commands and Lifecycle

```mermaid
graph TB
    NewSession["New Session<br/>(claude or claude 'query')"]
    Continue["Continue Most Recent<br/>(claude -c)"]
    Resume["Resume Named Session<br/>(claude -r 'name')"]
    Fork["Fork Session<br/>(--fork-session)"]
    
    NewSession --> SessionStore["Session Storage<br/>~/.claude/sessions/"]
    Continue --> SessionStore
    Resume --> SessionStore
    Fork --> SessionStore
    
    SessionStore --> SessionID["Session ID (UUID)"]
    SessionStore --> SessionName["Session Name (optional)"]
    SessionStore --> Context["Conversation Context"]
    SessionStore --> Timestamp["Last Activity"]
    
    Resume --> LoadContext["Load Full Context"]
    Fork --> NewID["Create New Session ID"]
    Fork --> CopyContext["Copy Context"]
```

Sources: [10-cli/README.md:213-234]()

### Session Management Flags

| Flag | Description | Behavior | Example |
|------|-------------|----------|---------|
| `--continue` / `-c` | Continue most recent session | Loads last active session | `claude -c` |
| `--resume` / `-r` | Resume by name or ID | Loads specific session | `claude -r "feature-auth"` |
| `--session-id` | Use specific UUID | Explicit session ID | `claude --session-id "550e8400-..."` |
| `--fork-session` | Create new session when resuming | Copies context to new session | `claude --resume abc --fork-session` |

**Session Workflow:**

```bash
# Start named session
claude -r "feature-auth" "implement user authentication"

# Continue later
claude -r "feature-auth" "add password reset"

# Fork to try alternative approach
claude --resume feature-auth --fork-session "try OAuth instead"

# Continue most recent (any session)
claude -c
```

Sources: [10-cli/README.md:213-234](), [README.md:429-436]()

---

## MCP Configuration

### MCP Integration Flags

| Flag | Description | Config Source | Example |
|------|-------------|---------------|---------|
| `--mcp-config` | Load MCP servers from JSON | File path | `claude --mcp-config ./mcp.json` |
| `--strict-mcp-config` | Only use specified servers | Disables defaults | `claude --strict-mcp-config --mcp-config ./mcp.json` |

```mermaid
graph LR
    CLI["claude CLI"]
    
    CLI --> DefaultMCP["Default MCP Servers<br/>(~/.claude/mcp.json)"]
    CLI --> CustomMCP["--mcp-config<br/>(custom file)"]
    CLI --> StrictMCP["--strict-mcp-config<br/>(explicit only)"]
    
    DefaultMCP --> LoadServers["Load All MCP Servers"]
    CustomMCP --> Merge["Merge with Defaults"]
    StrictMCP --> OnlyCustom["Load Only Specified"]
    
    Merge --> MCPServers["Available MCP Servers"]
    OnlyCustom --> MCPServers
    LoadServers --> MCPServers
    
    MCPServers --> Tools["MCP Tool Invocation<br/>/mcp__github__*"]
```

Sources: [10-cli/README.md:196-211](), [README.md:229-255]()

**MCP Configuration Examples:**

```bash
# Load GitHub MCP server
claude --mcp-config ./github-mcp.json "list open PRs"

# Strict mode - only specified servers
claude --strict-mcp-config --mcp-config ./production-mcp.json "deploy to staging"
```

For detailed MCP configuration, see [MCP Protocol](#6.1).

Sources: [10-cli/README.md:203-211]()

---

## Advanced Features

### Workspace and Directory Management

| Flag | Description | Example |
|------|-------------|---------|
| `--add-dir` | Add additional working directories | `claude --add-dir ../frontend ../backend` |
| `--setting-sources` | Load setting sources | `claude --setting-sources user,project` |
| `--settings` | Load settings from file or JSON | `claude --settings ./settings.json` |

Sources: [10-cli/README.md:177-194]()

### Execution Control

| Flag | Description | Use Case | Example |
|------|-------------|----------|---------|
| `--max-turns` | Limit agentic turns | CI/CD, batch processing | `claude -p --max-turns 3 "query"` |
| `--chrome` | Enable Chrome integration | Browser automation | `claude --chrome` |
| `--no-chrome` | Disable Chrome integration | Server environments | `claude --no-chrome` |
| `--ide` | Auto-connect to IDE | Development workflow | `claude --ide` |
| `--debug` | Enable debug mode | Troubleshooting | `claude --debug "api,mcp"` |
| `--enable-lsp-logging` | Verbose LSP logging | Language server debugging | `claude --enable-lsp-logging` |
| `--betas` | Beta features header | Experimental features | `claude --betas interleaved-thinking` |

Sources: [10-cli/README.md:236-259]()

**Advanced Examples:**

```bash
# Limit autonomous actions in CI/CD
claude -p --max-turns 5 "refactor this module"

# Debug API calls
claude --debug "api" "test query"

# Multi-directory workspace
claude --add-dir ../frontend ../backend ../shared "find all API endpoints"

# Custom settings
claude --settings '{"model":"opus","verbose":true}' "complex task"
```

Sources: [10-cli/README.md:248-259]()

---

## CI/CD Integration Patterns

### GitHub Actions Integration

```mermaid
graph TB
    PR["Pull Request Event"]
    Checkout["Checkout Code"]
    Install["Install Claude CLI"]
    Review["claude -p --output-format json<br/>--max-turns 1 'review PR'"]
    Parse["Parse JSON Output"]
    Comment["Post Review Comment"]
    
    PR --> Checkout
    Checkout --> Install
    Install --> Review
    Review --> Parse
    Parse --> Comment
```

Sources: [10-cli/README.md:303-363]()

**GitHub Actions Workflow:**

```yaml
name: AI Code Review
on: [pull_request]
jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Install Claude Code
        run: npm install -g @anthropic-ai/claude-code
      - name: Run Code Review
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: |
          claude -p --output-format json \
            --max-turns 1 \
            "Review changes for security, performance, quality" > review.json
```

Sources: [10-cli/README.md:308-343]()

### Script Piping Patterns

```bash
# Log analysis
tail -1000 /var/log/app/error.log | claude -p "summarize errors"

# Git history analysis
git log --oneline -50 | claude -p "summarize recent development"

# File processing
cat src/auth.ts | claude -p "review for security issues"

# Find and prioritize TODOs
grep -r "TODO" src/ | claude -p "prioritize by importance"
```

Sources: [10-cli/README.md:369-393]()

### Batch Processing

```bash
# Process multiple files
for file in src/*.ts; do
  echo "Processing $file..."
  claude -p --model haiku "summarize: $(cat $file)" >> summaries.md
done

# Batch code review
find src -name "*.py" -exec sh -c '
  echo "## $1" >> review.md
  cat "$1" | claude -p "brief review" >> review.md
' _ {} \;
```

Sources: [10-cli/README.md:443-464]()

---

## Troubleshooting

### Common Issues

| Problem | Symptoms | Solution |
|---------|----------|----------|
| **Command not found** | `claude: command not found` | Install: `npm install -g @anthropic-ai/claude-code`<br/>Check PATH includes npm global bin |
| **API key issues** | Authentication failed | Set: `export ANTHROPIC_API_KEY=your-key`<br/>Verify key is valid and has credits |
| **Session not found** | Cannot resume session | Use `-c` for most recent<br/>List sessions to find correct name/ID |
| **JSON malformed** | Parse errors in scripts | Use `--json-schema` to enforce structure<br/>Add explicit JSON instructions |
| **Permission denied** | Tool execution blocked | Check `--permission-mode`<br/>Review `--allowedTools` and `--disallowedTools` |

Sources: [10-cli/README.md:543-589]()

---

## Related Features

- **[Slash Commands](#3.1)** - Custom shortcuts within interactive sessions
- **[Memory](#4.1)** - Persistent context via CLAUDE.md files
- **[MCP Protocol](#6.1)** - External tool integrations
- **[Checkpoints](#3.2)** - Session snapshots for experimentation
- **[Headless Mode](#8.3)** - Non-interactive automation features
- **[Planning Mode](#8.1)** - Complex task decomposition

Sources: [10-cli/README.md:593-599]()

---

# Page: User-Invoked Features

# User-Invoked Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-slash-commands/README.md](01-slash-commands/README.md)
- [01-slash-commands/pr-slash-command.png](01-slash-commands/pr-slash-command.png)
- [01-slash-commands/push-all.md](01-slash-commands/push-all.md)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of **user-invoked features** in Claude Code—capabilities that require explicit user commands to activate, representing the **manual invocation level** in the automation hierarchy. These features give users direct control over specialized functionality through interactive commands.

User-invoked features include:
- **Slash Commands** - Custom shortcuts for frequently-used prompts and workflows
- **Checkpoints** - Session state management for experimentation and recovery

For detailed implementation guides, see:
- Slash Commands: [3.1](#3.1)
- Checkpoints & Rewind: [3.2](#3.2)

For automatically-invoked capabilities, see [Auto-Invoked Capabilities](#5).

For CLI-based invocation patterns, see [CLI Reference](#2.1).

Sources: [README.md:1-90](), [LEARNING-ROADMAP.md:1-73]()

---

## Invocation Hierarchy

User-invoked features occupy the **explicit invocation** tier in Claude Code's automation hierarchy, distinguished from features that activate automatically based on context or events.

### Invocation Spectrum

```mermaid
graph LR
    subgraph "Manual Control"
        A["User Input"]
        B["Slash Commands<br/>/optimize, /pr"]
        C["Checkpoints<br/>/checkpoint save"]
        D["CLI Flags<br/>--permission-mode"]
    end
    
    subgraph "Automatic Activation"
        E["Memory<br/>CLAUDE.md"]
        F["Skills<br/>Context-based"]
        G["Hooks<br/>Event-triggered"]
        H["Subagents<br/>Delegated"]
    end
    
    A -->|"Types /"| B
    A -->|"Types /checkpoint"| C
    A -->|"Launches with flags"| D
    
    A -.->|"Loaded automatically"| E
    A -.->|"Invoked by relevance"| F
    A -.->|"Triggered by events"| G
    A -.->|"Delegated by main agent"| H
    
    style A fill:#e1f5ff
    style B fill:#ffebee
    style C fill:#ffebee
    style D fill:#ffebee
    style E fill:#e8f5e9
    style F fill:#e8f5e9
    style G fill:#e8f5e9
    style H fill:#e8f5e9
```

**Solid lines** represent explicit user actions. **Dotted lines** represent automatic system behaviors.

Sources: [README.md:56-71](), Diagram 2 from provided diagrams

---

## Feature Categories

### Overview Table

| Feature | Invocation Pattern | Storage Location | Persistence | Primary Use Case |
|---------|-------------------|------------------|-------------|------------------|
| **Slash Commands** | `/command [args]` | `.claude/commands/*.md` | Session only | Quick shortcuts, standardized prompts |
| **Checkpoints** | `/checkpoint save/rewind` | Session history | Until rewind | Safe experimentation, state recovery |
| **CLI Flags** | `claude --flag` | Command line | Single execution | Headless automation, permission control |
| **Built-in Commands** | `/help`, `/model`, etc. | Claude Code binary | Always available | Core functionality access |

Sources: [README.md:56-71](), [01-slash-commands/README.md:1-80](), [08-checkpoints/README.md]() (referenced in README)

### Slash Commands

**Definition**: User-defined Markdown files containing prompts, instructions, or workflows that can be invoked with `/command-name` syntax.

**Key Characteristics**:
- Stored in `.claude/commands/` (project) or `~/.claude/commands/` (personal)
- Support YAML frontmatter for configuration
- Can execute bash commands with `!` prefix
- Can reference files with `@` prefix
- Support argument substitution with `$ARGUMENTS`, `$1`, `$2`, etc.

**Example Structure**:
```
.claude/commands/
├── optimize.md          → /optimize
├── pr.md               → /pr
└── deploy/
    └── production.md   → /production (deploy)
```

Sources: [01-slash-commands/README.md:68-92](), [README.md:128-152]()

### Checkpoints

**Definition**: Session state snapshots that allow rewinding conversation and code state to explore alternative approaches.

**Key Characteristics**:
- Created with `/checkpoint save "description"`
- Restored with `/checkpoint rewind "description"`
- Managed with `/checkpoint list`, `/checkpoint diff`
- Enable branch-point experimentation
- Support A/B testing of approaches

**Workflow Example**:
```
/checkpoint save "Working state"
→ Try experimental approach
→ If success: Continue
→ If failure: /checkpoint rewind "Working state"
```

Sources: [README.md:319-359]()

---

## Invocation Mechanisms

### Command Lifecycle

```mermaid
sequenceDiagram
    participant U as "User"
    participant CLI as "Claude CLI"
    participant Parser as "Command Parser"
    participant FS as "File System"
    participant Agent as "Main Agent"
    
    U->>CLI: "Types /optimize"
    CLI->>Parser: "Parse command"
    Parser->>FS: "Search .claude/commands/"
    FS-->>Parser: "Returns optimize.md"
    Parser->>Parser: "Load frontmatter"
    Parser->>Parser: "Substitute arguments"
    Parser->>Parser: "Execute ! bash commands"
    Parser->>Parser: "Load @ file references"
    Parser-->>Agent: "Formatted prompt"
    Agent->>Agent: "Process with context"
    Agent-->>U: "Response"
```

Sources: [01-slash-commands/README.md:267-285]()

### Command Discovery and Resolution

```mermaid
graph TD
    A["User types /command"] -->|"Search"| B["Project .claude/commands/"]
    B -->|"Found?"| C["Load command"]
    B -->|"Not found"| D["Personal ~/.claude/commands/"]
    D -->|"Found?"| C
    D -->|"Not found"| E["Plugin commands"]
    E -->|"Found?"| C
    E -->|"Not found"| F["Built-in commands"]
    F -->|"Found?"| C
    F -->|"Not found"| G["Command not found"]
    
    C --> H["Parse frontmatter"]
    H --> I["Check allowed-tools"]
    H --> J["Load model setting"]
    H --> K["Execute bash commands"]
    H --> L["Load file references"]
    
    I --> M["Send to Agent"]
    J --> M
    K --> M
    L --> M
    
    style B fill:#e8f5e9
    style D fill:#fff9c4
    style E fill:#f3e5f5
    style F fill:#e1f5ff
    style G fill:#ffebee
```

**Priority Order**:
1. Project commands (`.claude/commands/`)
2. Personal commands (`~/.claude/commands/`)
3. Plugin commands (`/plugin-name:command-name`)
4. Built-in commands (`/help`, `/model`, etc.)

Sources: [01-slash-commands/README.md:68-92](), [01-slash-commands/README.md:179-209]()

---

## Frontmatter Configuration

Slash commands support YAML frontmatter for advanced configuration:

### Frontmatter Fields Reference

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `allowed-tools` | String list | Restrict tool usage | `Bash(git add:*)` |
| `argument-hint` | String | Auto-completion hint | `[filename]` |
| `description` | String | Command description | `Create git commit` |
| `model` | String | Override model | `claude-3-5-haiku-20241022` |
| `disable-model-invocation` | Boolean | Prevent SlashCommand tool usage | `true` |

### Example Command File

```markdown
---
allowed-tools: Bash(git add:*), Bash(git status:*), Bash(git commit:*)
argument-hint: [message]
description: Create a git commit
model: claude-3-5-haiku-20241022
---

## Context

- Current git status: !`git status`
- Current git diff: !`git diff HEAD`
- Current branch: !`git branch --show-current`

## Your task

Based on the above changes, create a single git commit with message: $ARGUMENTS
```

**Command Execution Flow**:
1. `!` commands execute first, capturing output
2. `@` file references load content
3. `$ARGUMENTS` substituted with user input
4. Frontmatter `allowed-tools` enforced
5. Frontmatter `model` overrides default
6. Final prompt sent to agent

Sources: [01-slash-commands/README.md:154-176](), [01-slash-commands/commit.md]() (referenced), [01-slash-commands/README.md:115-135]()

---

## Built-in Commands Reference

Claude Code provides these built-in slash commands for core functionality:

### Session Management

| Command | Purpose |
|---------|---------|
| `/clear` | Clear conversation history |
| `/resume [session]` | Resume specific session by ID or name |
| `/rename <name>` | Rename current session |
| `/export [filename]` | Export conversation to file or clipboard |

### Configuration & Control

| Command | Purpose |
|---------|---------|
| `/config` | Open Settings interface (Config tab) |
| `/model` | Select or change AI model |
| `/permissions` | View or update permissions |
| `/agents` | Manage custom AI subagents |
| `/hooks` | Manage hook configurations |

### Development Tools

| Command | Purpose |
|---------|---------|
| `/init` | Initialize project with `CLAUDE.md` guide |
| `/memory` | Edit `CLAUDE.md` memory files |
| `/review` | Request code review |
| `/security-review` | Complete security review of pending changes |
| `/todos` | List current TODO items |

### Advanced Features

| Command | Purpose |
|---------|---------|
| `/checkpoint` | Manage session checkpoints |
| `/rewind` | Rewind conversation and/or code |
| `/plan` | Enter planning mode (see [Planning Mode](#8.1)) |
| `/think` | Enter extended thinking mode (see [Extended Thinking](#8.1)) |
| `/permission` | Set permission mode (see [Permission Modes](#8.2)) |

### Utility Commands

| Command | Purpose |
|---------|---------|
| `/help` | Get usage help |
| `/doctor` | Check installation health |
| `/version` | Output version number |
| `/context` | Visualize current context usage |
| `/cost` | Show token usage statistics |
| `/stats` | Visualize daily usage and session history |

Sources: [01-slash-commands/README.md:18-65](), [README.md:319-458]()

---

## Comparison: User-Invoked vs Auto-Invoked

### Decision Matrix

```mermaid
graph TD
    Start["Need functionality"] --> Q1{"Frequently used<br/>same prompt?"}
    Q1 -->|Yes| Q2{"Single file<br/>sufficient?"}
    Q1 -->|No| Q3{"Based on<br/>context/events?"}
    
    Q2 -->|Yes| SC["Slash Command"]
    Q2 -->|No| SK["Skill"]
    
    Q3 -->|Context| SK2["Skill"]
    Q3 -->|Events| HK["Hook"]
    Q3 -->|Delegation| SA["Subagent"]
    
    SC --> U1["User types /command"]
    SK --> A1["Claude auto-invokes"]
    SK2 --> A1
    HK --> A2["System triggers on event"]
    SA --> A3["Claude delegates"]
    
    style SC fill:#ffebee
    style U1 fill:#ffebee
    style SK fill:#e8f5e9
    style SK2 fill:#e8f5e9
    style HK fill:#e8f5e9
    style SA fill:#e8f5e9
    style A1 fill:#e8f5e9
    style A2 fill:#e8f5e9
    style A3 fill:#e8f5e9
```

### Feature Comparison Table

| Aspect | Slash Commands | Skills | Hooks | Subagents |
|--------|---------------|--------|-------|-----------|
| **Invocation** | Manual (`/cmd`) | Automatic (context) | Automatic (events) | Automatic (delegation) |
| **Best for** | Quick shortcuts | Comprehensive workflows | Validation/automation | Complex task distribution |
| **Files** | Single `.md` file | Directory with `SKILL.md` | Shell scripts | Agent config `.md` |
| **Complexity** | Simple prompts | Multi-step workflows | Event handling | Isolated reasoning |
| **User Control** | Explicit trigger | None (auto-detected) | Configuration only | None (auto-delegated) |

Sources: [01-slash-commands/README.md:243-255](), [README.md:56-71]()

### When to Use Each

**Use Slash Commands when**:
- You invoke the same prompt repeatedly
- The prompt fits in a single file
- You want explicit control over timing
- Standardizing team workflows
- Creating quick shortcuts

**Use Auto-Invoked Features when**:
- Functionality should activate based on context
- Complex multi-file workflows needed
- Event-driven automation required
- Task delegation improves quality

Sources: [01-slash-commands/README.md:243-255]()

---

## Integration Patterns

### Slash Commands with Other Features

User-invoked slash commands can reference and trigger auto-invoked features:

```mermaid
graph LR
    subgraph "User Action"
        U["User types /review-pr"]
    end
    
    subgraph "Slash Command Execution"
        SC["Load /review-pr.md"]
        SC --> M["Load Memory (CLAUDE.md)"]
        SC --> SK["Invoke code-review Skill"]
        SC --> SA["Delegate to code-reviewer Subagent"]
        SC --> MCP["Query GitHub via MCP"]
    end
    
    subgraph "Hooks Execute"
        H1["PreToolUse Hook"]
        H2["PostToolUse Hook"]
    end
    
    U --> SC
    SK --> H1
    SA --> H1
    H1 --> H2
    
    style U fill:#ffebee
    style SC fill:#ffebee
    style M fill:#e8f5e9
    style SK fill:#e8f5e9
    style SA fill:#e8f5e9
    style MCP fill:#e8f5e9
    style H1 fill:#e8f5e9
    style H2 fill:#e8f5e9
```

**Example Integration**: The `/review-pr` slash command might:
1. Load project memory for coding standards
2. Auto-invoke the code-review skill
3. Delegate to code-reviewer subagent
4. Fetch PR data via GitHub MCP
5. Trigger pre/post tool-use hooks for validation

Sources: [README.md:611-659](), [01-slash-commands/README.md:215-237]()

### Checkpoint Integration Patterns

Checkpoints enable safe experimentation with other features:

```mermaid
sequenceDiagram
    participant U as "User"
    participant CLI as "Claude"
    participant CP as "Checkpoint System"
    participant F as "Features"
    
    U->>CLI: "/checkpoint save 'Before experiment'"
    CLI->>CP: "Create snapshot"
    CP-->>U: "Checkpoint created"
    
    U->>CLI: "Try experimental approach"
    CLI->>F: "Use Skills/Subagents/etc"
    F-->>CLI: "Results"
    
    alt Experiment Successful
        U->>CLI: "Continue with changes"
    else Experiment Failed
        U->>CLI: "/checkpoint rewind 'Before experiment'"
        CLI->>CP: "Restore snapshot"
        CP-->>U: "State restored"
    end
```

**Use Cases**:
- Test different refactoring approaches
- Experiment with risky operations
- Compare alternative implementations
- Recover from mistakes
- A/B test design decisions

Sources: [README.md:319-359]()

---

## Command Discovery and Management

### File System Layout

```
~/.claude/                          # Personal (user-level)
├── commands/                       # Personal slash commands
│   ├── optimize.md                → /optimize (user)
│   └── personal-workflow.md       → /personal-workflow (user)
└── CLAUDE.md                       # Personal memory

/path/to/project/
├── .claude/                        # Project (team-level)
│   ├── commands/                   # Project slash commands
│   │   ├── pr.md                  → /pr (project)
│   │   ├── commit.md              → /commit (project)
│   │   └── deploy/
│   │       └── production.md      → /production (project:deploy)
│   └── agents/                     # Subagents (auto-invoked)
└── CLAUDE.md                       # Project memory
```

**Namespacing**: Subdirectories create namespaced commands visible in `/help` output.

Sources: [01-slash-commands/README.md:68-92]()

### Command Listing

To view available commands, use `/help`:

```
Built-in Commands:
  /help, /clear, /model, /permissions, ...

Custom Commands (project):
  /optimize          - Code optimization analysis
  /pr                - Pull request preparation
  /production        - Deploy to production (project:deploy)

Custom Commands (user):
  /personal-workflow - Personal development workflow

Plugin Commands:
  /frontend-design:frontend-design
  /commit-commands:commit
```

**Priority Resolution**: Project commands override personal commands with the same name.

Sources: [01-slash-commands/README.md:68-92](), [01-slash-commands/README.md:18-65]()

---

## Programmatic Invocation

### SlashCommand Tool

Claude can programmatically invoke custom slash commands using the `SlashCommand` tool when referenced in context.

**Enabling Programmatic Invocation**:
```markdown
# In CLAUDE.md or prompt:
> Run /write-unit-test when you are about to start writing tests.
```

**Disabling for Specific Commands**:
```yaml
---
disable-model-invocation: true
---
```

Or via permissions:
```
/permissions
# Add to deny rules: SlashCommand
```

**Character Budget**: Default limit of 15,000 characters. Override with `SLASH_COMMAND_TOOL_CHAR_BUDGET` environment variable.

Sources: [01-slash-commands/README.md:210-242]()

---

## CLI Integration

User-invoked features integrate with CLI flags for automation:

### CLI Command Patterns

| Pattern | Description | Example |
|---------|-------------|---------|
| Interactive mode | Start REPL with optional prompt | `claude "use /optimize"` |
| Print mode | Single query, non-interactive | `claude -p "run /pr and summarize"` |
| Continue mode | Resume recent conversation | `claude -c` |
| Resume mode | Resume named session | `claude -r "feature-auth"` |
| Permission control | Set permission mode | `claude --permission-mode plan` |

**Example: Automated PR Review**:
```bash
# In CI/CD pipeline
claude -p --permission-mode plan \
  "Use /review-pr to analyze the current PR" \
  --output-format json
```

Sources: [10-cli/README.md:24-36](), [10-cli/README.md:46-76]()

---

## Best Practices

### Command Design

| Do | Don't |
|-----|-------|
| Use clear, action-oriented names | Create commands for one-time tasks |
| Include `description` in frontmatter | Hardcode sensitive information |
| Keep commands focused on single task | Build complex logic in commands |
| Version control project commands | Create redundant commands |
| Organize in subdirectories for namespacing | Use abbreviated or cryptic names |
| Use `$ARGUMENTS` for dynamic input | Assume Claude knows current state |
| Use `!` prefix for dynamic context | Skip documentation |

### Checkpoint Usage

**Effective Checkpoint Strategies**:
1. **Before major changes**: Save before refactoring, experiments, or risky operations
2. **At decision points**: Create checkpoints when multiple approaches are viable
3. **Clear naming**: Use descriptive names like "Before database migration" not "checkpoint1"
4. **Regular cleanup**: Remove old checkpoints to avoid clutter
5. **Branch points**: Leverage checkpoints to explore multiple solutions in parallel

**Anti-patterns**:
- Don't checkpoint after every trivial change
- Don't use generic names ("test", "backup")
- Don't forget to rewind when experiments fail

Sources: [01-slash-commands/README.md:507-517](), [README.md:319-359]()

---

## Troubleshooting

### Slash Command Issues

**Problem**: Command not found

**Solutions**:
1. Check file location: `.claude/commands/command-name.md`
2. Verify filename matches command name exactly
3. Restart Claude Code session to reload commands
4. Check file has `.md` extension
5. Use `/help` to list available commands

**Problem**: Command executes but behaves incorrectly

**Solutions**:
1. Review command prompt clarity and specificity
2. Check `allowed-tools` frontmatter if using bash commands
3. Verify argument substitution (`$ARGUMENTS`, `$1`, `$2`)
4. Test bash commands with `!` prefix independently
5. Check file references with `@` prefix resolve correctly

Sources: [01-slash-commands/README.md:518-540]()

### Checkpoint Issues

**Problem**: Cannot restore checkpoint

**Solutions**:
1. List available checkpoints with `/checkpoint list`
2. Use exact checkpoint name/ID from list
3. Check checkpoint hasn't expired (session-based persistence)
4. Verify sufficient permissions to restore state

**Problem**: Checkpoint doesn't restore expected state

**Solutions**:
1. Checkpoints save conversation state, not external file system
2. Use `/checkpoint diff` to compare checkpoints
3. Create new checkpoint after restoring to preserve branch point

Sources: [README.md:319-359]()

---

## Related Concepts

- **Auto-Invoked Capabilities** ([#5](#5)): Skills, Subagents that activate automatically
- **Persistent Context System** ([#4](#4)): Memory system loaded automatically
- **External Integration** ([#6](#6)): MCP and Hooks for automation
- **CLI Reference** ([#2.1](#2.1)): Command-line invocation patterns
- **Advanced Features** ([#8](#8)): Planning mode, permissions, headless operation

---

# Page: Slash Commands

# Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-slash-commands/README.md](01-slash-commands/README.md)
- [01-slash-commands/pr-slash-command.png](01-slash-commands/pr-slash-command.png)
- [01-slash-commands/push-all.md](01-slash-commands/push-all.md)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document covers **slash commands** in Claude Code - user-invoked shortcuts that control Claude's behavior during interactive sessions. Slash commands are the first feature in the recommended learning path and provide immediate productivity benefits through standardized prompts and workflows.

For information about automatically-invoked capabilities, see [Skills](#5.1). For persistent context that commands can reference, see [Memory](#4.1). For bundled command collections, see [Plugins](#7.1).

---

## Overview

Slash commands are Markdown files stored in `.claude/commands/` directories that allow users to invoke pre-defined prompts with a simple `/command-name` syntax. They enable teams to standardize frequently-used workflows and reduce repetitive prompt writing.

**Key characteristics:**
- **Manual invocation**: User explicitly types `/command-name`
- **Session-scoped**: Active only during the conversation
- **Simple structure**: Single Markdown file per command
- **Configuration via frontmatter**: YAML metadata for behavior control

Sources: [01-slash-commands/README.md:1-50](), [README.md:128-152]()

---

## Command Types

Claude Code supports four types of slash commands, each serving different purposes:

```mermaid
graph TD
    Commands["Slash Commands"]
    Commands --> BuiltIn["Built-in Commands"]
    Commands --> Custom["Custom Commands"]
    Commands --> Plugin["Plugin Commands"]
    Commands --> MCP["MCP Commands"]
    
    BuiltIn --> BuiltInEx["Examples:<br/>/help /clear /model /agents"]
    Custom --> CustomEx["User-defined .md files<br/>/optimize /pr /commit"]
    Plugin --> PluginEx["From installed plugins<br/>/frontend-design:component"]
    MCP --> MCPEx["From MCP servers<br/>/mcp__github__list_prs"]
    
    Custom --> Project[".claude/commands/<br/>(project)"]
    Custom --> User["~/.claude/commands/<br/>(user)"]
```

**Sources:** [01-slash-commands/README.md:9-17](), [01-slash-commands/README.md:70-78]()

### Type Comparison

| Type | Definition Location | Naming Pattern | Example |
|------|-------------------|---------------|---------|
| **Built-in** | Claude Code binary | `/command` | `/help`, `/model`, `/permissions` |
| **Custom** | `.claude/commands/*.md` | `/filename` | `/optimize`, `/pr` |
| **Plugin** | Plugin packages | `/plugin:command` | `/frontend-design:component` |
| **MCP** | MCP server prompts | `/mcp__server__prompt` | `/mcp__github__list_prs` |

**Sources:** [01-slash-commands/README.md:18-65]()

---

## Built-in Commands Reference

Claude Code provides 40+ built-in commands for system management:

```mermaid
graph LR
    BuiltIn["Built-in Commands"]
    
    BuiltIn --> Session["Session Management"]
    BuiltIn --> Config["Configuration"]
    BuiltIn --> Tools["Tool Control"]
    BuiltIn --> Info["Information"]
    
    Session --> SessionEx["/resume<br/>/rename<br/>/rewind<br/>/exit"]
    Config --> ConfigEx["/config<br/>/model<br/>/permissions<br/>/agents"]
    Tools --> ToolsEx["/hooks<br/>/mcp<br/>/plugin<br/>/sandbox"]
    Info --> InfoEx["/help<br/>/cost<br/>/usage<br/>/stats"]
```

**Key built-in commands:**

| Command | Purpose |
|---------|---------|
| `/help` | List available commands |
| `/model` | Select AI model (sonnet/opus/haiku) |
| `/agents` | Manage subagents |
| `/permissions` | Control tool access |
| `/resume` | Resume previous session |
| `/rewind` | Rewind conversation/code |
| `/memory` | Edit CLAUDE.md files |
| `/mcp` | Manage MCP server connections |
| `/plugin` | Install/manage plugins |
| `/checkpoint` | Save conversation state |

**Sources:** [01-slash-commands/README.md:18-65](), [10-cli/README.md:1-100]()

---

## File Structure and Locations

### Directory Hierarchy

```mermaid
graph TD
    Root["Claude Code Configuration"]
    
    Root --> User["~/.claude/<br/>(User Level)"]
    Root --> Project[".claude/<br/>(Project Level)"]
    
    User --> UserCmds["commands/<br/>(Personal)"]
    Project --> ProjCmds["commands/<br/>(Team-shared)"]
    
    UserCmds --> UserFiles["optimize.md<br/>pr.md<br/>my-workflow.md"]
    ProjCmds --> ProjFiles["team-review.md<br/>deploy.md<br/>frontend/component.md"]
    
    ProjCmds --> Namespace["Subdirectories<br/>for namespacing"]
    Namespace --> NSEx["frontend/<br/>deploy/<br/>docs/"]
```

**Priority:** Project-level commands override personal commands with the same name.

**Sources:** [01-slash-commands/README.md:70-92]()

### File Naming and Namespacing

Commands can be organized using subdirectories:

```
.claude/commands/
├── optimize.md              → /optimize (project)
├── frontend/
│   ├── component.md         → /component (project:frontend)
│   └── style-guide.md       → /style-guide (project:frontend)
├── deploy/
│   ├── production.md        → /production (project:deploy)
│   └── staging.md           → /staging (project:deploy)
└── docs/
    └── generate.md          → /generate (project:docs)
```

**Sources:** [01-slash-commands/README.md:79-92]()

---

## Command Anatomy

### Basic Structure

A minimal custom slash command:

```markdown
---
description: Brief description of what this command does
---

# Command Title

Instructions for Claude:

1. First step
2. Second step
3. Third step

Output format:
- How to format the response
```

**Sources:** [01-slash-commands/README.md:456-480]()

### Frontmatter Configuration

```mermaid
graph TD
    Frontmatter["YAML Frontmatter"]
    
    Frontmatter --> AllowedTools["allowed-tools:<br/>Control tool access"]
    Frontmatter --> ArgHint["argument-hint:<br/>Expected arguments"]
    Frontmatter --> Desc["description:<br/>Command purpose"]
    Frontmatter --> Model["model:<br/>Specific AI model"]
    Frontmatter --> DisableInvoke["disable-model-invocation:<br/>Prevent auto-invocation"]
    
    AllowedTools --> ATEx["Bash(git add:*)<br/>Bash(npm test:*)<br/>Read, Edit, Glob"]
    ArgHint --> AHEx["[message]<br/>[file] [action]"]
    Model --> MEx["claude-3-5-haiku-20241022<br/>claude-sonnet-4-5"]
```

**Frontmatter Fields:**

| Field | Type | Purpose | Default |
|-------|------|---------|---------|
| `allowed-tools` | String list | Restrict which tools can be used | Inherits from conversation |
| `argument-hint` | String | Expected arguments for completion | None |
| `description` | String | Brief command description | First line of prompt |
| `model` | String | Specific model to use | Inherits from conversation |
| `disable-model-invocation` | Boolean | Prevent SlashCommand tool usage | `false` |

**Sources:** [01-slash-commands/README.md:156-177]()

### Complete Example with Frontmatter

[01-slash-commands/commit.md:1-24]() demonstrates a full command with git operations:

```markdown
---
allowed-tools: Bash(git add:*), Bash(git status:*), Bash(git commit:*)
argument-hint: [message]
description: Create a git commit
model: claude-3-5-haiku-20241022
---

# Git Commit with Context

Create a git commit with message: $ARGUMENTS

## Context
- Current branch: !`git branch --show-current`
- Git status: !`git status`
- Recent commits: !`git log --oneline -10`
```

**Sources:** [01-slash-commands/README.md:481-505]()

---

## Command Execution Flow

### Discovery and Loading

```mermaid
sequenceDiagram
    participant User
    participant REPL as "Claude REPL"
    participant Loader as "Command Loader"
    participant FS as "File System"
    participant Parser as "Markdown Parser"
    participant Claude as "Claude API"
    
    User->>REPL: Types "/optimize"
    REPL->>Loader: Find command "optimize"
    
    Loader->>FS: Search .claude/commands/
    FS-->>Loader: optimize.md (project)
    
    Loader->>FS: Search ~/.claude/commands/
    FS-->>Loader: optimize.md (user)
    
    Note over Loader: Project takes precedence
    
    Loader->>Parser: Parse optimize.md
    Parser->>Parser: Extract frontmatter
    Parser->>Parser: Process content
    Parser-->>Loader: Command object
    
    Loader->>REPL: Command ready
    REPL->>Claude: Send prompt with context
    Claude-->>User: Response
```

**Sources:** [01-slash-commands/README.md:257-286]()

### Execution Pipeline

```mermaid
graph TD
    Start["User: /command args"]
    
    Start --> Load["Load command.md"]
    Load --> ParseFM["Parse YAML frontmatter"]
    
    ParseFM --> CheckTools["Check allowed-tools"]
    ParseFM --> CheckModel["Check model override"]
    
    CheckTools --> SubArgs["Substitute arguments"]
    CheckModel --> SubArgs
    
    SubArgs --> ExecBash["Execute !`bash commands`"]
    ExecBash --> LoadFiles["Load @file references"]
    LoadFiles --> SendPrompt["Send to Claude API"]
    
    SendPrompt --> Response["Return response"]
```

**Sources:** [01-slash-commands/README.md:267-286]()

---

## Dynamic Features

### Argument Substitution

Commands support two argument patterns:

**All arguments with `$ARGUMENTS`:**

```markdown
# .claude/commands/fix-issue.md
Fix issue #$ARGUMENTS following our coding standards
```

Usage: `/fix-issue 123 high-priority`
→ `$ARGUMENTS` becomes `"123 high-priority"`

**Individual arguments with `$1`, `$2`, etc.:**

```markdown
# .claude/commands/review-pr.md
Review PR #$1 with priority $2 and assign to $3
```

Usage: `/review-pr 456 high alice`
→ `$1="456"`, `$2="high"`, `$3="alice"`

**Sources:** [01-slash-commands/README.md:93-114]()

### Bash Command Execution

Execute shell commands before the prompt using the `!` prefix:

```markdown
---
allowed-tools: Bash(git add:*), Bash(git status:*), Bash(git commit:*)
description: Create a git commit
---

## Context

- Current git status: !`git status`
- Current git diff: !`git diff HEAD`
- Current branch: !`git branch --show-current`
- Recent commits: !`git log --oneline -10`

## Your task

Based on the above changes, create a single git commit.
```

**Execution order:**
1. Claude Code runs all `!` commands in sequence
2. Output is substituted inline
3. Full prompt sent to Claude API

**Sources:** [01-slash-commands/README.md:115-135]()

### File References

Include file contents using the `@` prefix:

```markdown
# Review the implementation
Review the implementation in @src/utils/helpers.js

# Compare multiple files
Compare @src/old-version.js with @src/new-version.js

# Reference directory
Analyze all files in @src/api/
```

**Sources:** [01-slash-commands/README.md:137-148]()

---

## Programmatic Invocation

### SlashCommand Tool

Claude can programmatically invoke custom slash commands using the `SlashCommand` tool, enabling dynamic workflow composition.

**Enabling programmatic invocation:**

Reference the command in your prompt or CLAUDE.md:

```markdown
> Run /write-unit-test when you are about to start writing tests.
> Use /optimize after implementing performance-critical code.
```

**Disabling for specific commands:**

Use frontmatter:

```markdown
---
disable-model-invocation: true
description: Manual-only command
---
```

Or via permissions:
```
/permissions
# Add to deny rules: SlashCommand
```

**Character budget:**
- Default limit: 15,000 characters
- Custom limit: Set `SLASH_COMMAND_TOOL_CHAR_BUDGET` environment variable

**Sources:** [01-slash-commands/README.md:211-242]()

```mermaid
graph TD
    Prompt["User prompt or CLAUDE.md<br/>mentions /command"]
    
    Prompt --> Claude["Claude analyzes context"]
    Claude --> Decision{"Should invoke<br/>/command?"}
    
    Decision -->|Yes| CheckDisable{"disable-model-invocation<br/>= true?"}
    Decision -->|No| Continue["Continue normally"]
    
    CheckDisable -->|No| CheckBudget{"Within character<br/>budget?"}
    CheckDisable -->|Yes| Manual["Require manual invocation"]
    
    CheckBudget -->|Yes| Invoke["Use SlashCommand tool"]
    CheckBudget -->|No| TooLarge["Command too large<br/>skip invocation"]
    
    Invoke --> Execute["Execute command"]
    Execute --> Response["Incorporate response"]
```

**Sources:** [01-slash-commands/README.md:211-242]()

---

## Example Commands

### 1. Code Optimization Analysis

[01-slash-commands/optimize.md:1-50]() provides code analysis:

```markdown
---
description: Analyze code for performance issues and optimization opportunities
---

# Code Optimization Analysis

Analyze the provided code for:

1. **Performance Bottlenecks**
   - O(n²) or worse operations
   - Unnecessary loops
   - Inefficient algorithms

2. **Memory Issues**
   - Memory leaks
   - Excessive allocations
   - Unused variables

3. **Optimization Opportunities**
   - Caching possibilities
   - Database query optimization
   - Concurrency improvements
```

Usage: `/optimize` then paste code

**Sources:** [01-slash-commands/README.md:288-305]()

### 2. Pull Request Preparation

[01-slash-commands/pr.md:1-50]() guides PR creation:

```markdown
---
description: Pull request preparation checklist
allowed-tools: Bash(git:*), Bash(npm:*)
---

# Pull Request Preparation

## Checklist
1. Run linting: `npm run lint`
2. Run tests: `npm test`
3. Review git diff
4. Stage changes
5. Create conventional commit message
6. Generate PR summary
```

**Sources:** [01-slash-commands/README.md:306-323]()

### 3. Comprehensive Git Push

[01-slash-commands/push-all.md:1-153]() provides a complete push workflow with safety checks:

**Safety validation:**
- Detects secrets (`.env*`, `*.key`, `credentials.json`)
- Validates API keys are placeholders (not real credentials like `sk-proj-xxxxx`)
- Checks for large files (>10MB without Git LFS)
- Identifies build artifacts (`node_modules/`, `dist/`, `__pycache__/`)

**Workflow:**
1. Analyze changes (`git status`, `git diff --stat`)
2. Run safety checks
3. Request user confirmation
4. Stage all changes
5. Generate conventional commit message
6. Commit and push

**Sources:** [01-slash-commands/push-all.md:1-153](), [01-slash-commands/README.md:354-376]()

---

## Comparison: Slash Commands vs Skills

```mermaid
graph LR
    Question["Choose Implementation"]
    
    Question --> Simple{"Simple prompt<br/>invoked repeatedly?"}
    Question --> Complex{"Complex workflow<br/>with multiple files?"}
    
    Simple -->|Yes| Slash["Slash Command<br/>Single .md file"]
    Simple -->|No| Skill1["Consider Skill"]
    
    Complex -->|Yes| Skill2["Skill<br/>Directory + scripts"]
    Complex -->|No| Slash2["Slash Command"]
    
    Question --> Invoke{"How invoked?"}
    Invoke -->|Manual| Slash3["Slash Command"]
    Invoke -->|Automatic| Skill3["Skill"]
```

| Aspect | Slash Commands | Skills |
|--------|---------------|--------|
| **Best for** | Quick, frequently used prompts | Comprehensive capabilities with structure |
| **Files** | Single `.md` file | Directory with `SKILL.md` + scripts/templates |
| **Invocation** | Explicit (`/command`) | Automatic (context-based) |
| **Complexity** | Simple prompts | Complex workflows with multiple steps |
| **Structure** | Markdown + frontmatter | Directory structure with resources |
| **When to use** | Repeated prompt, fits in one file | Auto-discovery needed, multiple resources |

**Decision guidelines:**
- Use **slash commands** when you invoke the same prompt repeatedly and it fits in a single file
- Use **skills** when Claude should discover the capability automatically or multiple files/scripts are needed

**Sources:** [01-slash-commands/README.md:244-256]()

---

## Installation

### Project-wide (Team)

```bash
# Create commands directory
mkdir -p .claude/commands

# Copy command files
cp 01-slash-commands/*.md .claude/commands/

# Verify
ls -la .claude/commands/
```

**Use case:** Team standards, shared workflows, project conventions

### Personal (User)

```bash
# Create personal commands directory
mkdir -p ~/.claude/commands

# Copy command files
cp 01-slash-commands/*.md ~/.claude/commands/

# Verify
ls -la ~/.claude/commands/
```

**Use case:** Personal preferences, cross-project shortcuts, experimental commands

**Sources:** [01-slash-commands/README.md:431-455]()

---

## Creating Custom Commands

### Template Structure

```markdown
---
description: What this command does
argument-hint: [optional-args]
allowed-tools: Bash(command:*), Read, Edit
model: claude-3-5-haiku-20241022
---

# Command Title

Instructions for Claude:

1. First step
2. Second step
3. Third step

## Context (optional)
- Dynamic context: !`command`
- File reference: @path/to/file

## Output format
- How to format the response
- What to include
- What to exclude
```

**Sources:** [01-slash-commands/README.md:456-505]()

### Best Practices

| Do ✅ | Don't ❌ |
|------|---------|
| Use clear, action-oriented names | Create commands for one-time tasks |
| Include `description` in frontmatter | Build complex logic in commands |
| Keep commands focused on single task | Create redundant commands |
| Version control project commands | Hardcode sensitive information |
| Organize in subdirectories | Create long lists of commands |
| Use `$ARGUMENTS` or `$1`, `$2` for dynamic input | Use abbreviated or cryptic wording |
| Use `!` prefix for dynamic context | Assume Claude knows current state |

**Sources:** [01-slash-commands/README.md:507-517]()

---

## Troubleshooting

### Command Not Found

**Problem:** Claude doesn't recognize `/my-command`

**Solutions:**
1. Verify file is in `.claude/commands/` directory
2. Check filename matches command name (e.g., `my-command.md`)
3. Restart Claude Code session
4. Ensure file has `.md` extension
5. Check file permissions (should be readable)

### Command Not Executing Correctly

**Problem:** Command loads but doesn't work as expected

**Solutions:**
1. Review command prompt for clarity
2. Add more specific instructions
3. Include examples in command file
4. Test with simple inputs first
5. Check `allowed-tools` if using bash commands
6. Verify frontmatter YAML syntax

### Bash Commands Failing

**Problem:** `!`-prefixed commands not executing

**Solutions:**
1. Ensure commands are in `allowed-tools` frontmatter
2. Verify bash syntax is correct
3. Check command exists in PATH
4. Test command directly in terminal
5. Review tool permissions (`/permissions`)

### File References Not Loading

**Problem:** `@`-referenced files not included

**Solutions:**
1. Verify file path is relative to project root
2. Check file exists and is readable
3. Ensure file is not too large (character budget)
4. Test with simpler file path first

**Sources:** [01-slash-commands/README.md:519-555]()

---

## Related Concepts

- **[Memory (CLAUDE.md)](#4.1)** - Persistent context that commands can reference
- **[Skills](#5.1)** - Auto-invoked capabilities that complement explicit commands
- **[Subagents](#5.2)** - Task delegation for complex work vs. explicit commands
- **[Plugins](#7.1)** - Bundled collections including multiple commands
- **[CLI Reference](#2.1)** - Command-line interface for scripting slash commands
- **[Hooks](#6.2)** - Event-driven automation triggered by command execution

**Sources:** [01-slash-commands/README.md:556-561]()

---

## Summary

Slash commands provide immediate productivity benefits through:

1. **Standardization**: Team-wide prompt consistency
2. **Reusability**: Write once, invoke repeatedly
3. **Simplicity**: Single Markdown file per command
4. **Flexibility**: Arguments, bash execution, file references
5. **Configuration**: Fine-grained control via frontmatter
6. **Organization**: Namespacing via subdirectories
7. **Integration**: Works with memory, skills, and other features

**Learning progression:**
- Start with built-in commands (`/help`, `/model`, `/permissions`)
- Copy example commands to learn structure
- Create simple custom commands
- Add arguments and dynamic features
- Organize with subdirectories
- Integrate with other Claude Code features

**Sources:** [README.md:128-152](), [01-slash-commands/README.md:1-572](), [LEARNING-ROADMAP.md:61-114]()

---

# Page: Checkpoints & Rewind

# Checkpoints & Rewind

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08-checkpoints/README.md](08-checkpoints/README.md)
- [08-checkpoints/checkpoint-examples.md](08-checkpoints/checkpoint-examples.md)
- [09-advanced-features/README.md](09-advanced-features/README.md)
- [09-advanced-features/config-examples.json](09-advanced-features/config-examples.json)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the checkpoint system in Claude Code, which provides snapshot and rollback capabilities for conversation sessions. Checkpoints capture the complete state of a Claude Code session—including all messages, file modifications, tool usage history, and context—allowing you to save and restore conversation states at arbitrary points.

For command-line session management and resumption options, see [CLI Reference](#2.1). For broader session lifecycle and management features, see [Session Management](#8.3). For event-driven automation around checkpoints, see [Hooks System](#6.2).

Sources: [08-checkpoints/README.md:1-16]()

---

## Core Concepts

Checkpoints operate on the following key abstractions:

| Concept | Description | Scope |
|---------|-------------|-------|
| **Checkpoint** | Immutable snapshot of session state at a point in time | All conversation messages, file modifications, tool usage history, session context |
| **Rewind** | State restoration operation that discards all changes after the target checkpoint | Session-level operation |
| **Branch Point** | Checkpoint from which multiple alternative paths are explored | Enables A/B testing and approach comparison |
| **Auto-checkpoint** | System-generated checkpoint at predefined triggers | Created before major operations or at time intervals |
| **Manual checkpoint** | User-initiated checkpoint with explicit naming | Created via `/checkpoint save` command |

Checkpoints are **session-specific** and do not persist across separate Claude Code invocations. External filesystem changes made outside Claude Code are not tracked.

Sources: [08-checkpoints/README.md:17-23](), [README.md:319-358]()

---

## Command Interface

All checkpoint operations use the `/checkpoint` slash command with various subcommands:

| Command | Parameters | Function | Output |
|---------|-----------|----------|--------|
| `/checkpoint save` | `"name"` | Create named checkpoint | Checkpoint ID confirmation |
| `/checkpoint list` | None | List all checkpoints in session | Chronological checkpoint list with timestamps |
| `/checkpoint rewind` | `"name"` or `id` | Restore session to checkpoint state | Confirmation of rewind operation |
| `/checkpoint diff` | `id1 id2` | Compare two checkpoint states | File differences and message delta |
| `/checkpoint delete` | `id` | Remove checkpoint from session | Deletion confirmation |
| `/checkpoint clear` | None | Remove all checkpoints | Bulk deletion confirmation |
| `/checkpoint show` | `id` | Display checkpoint metadata | Files modified, message count, tools used |
| `/checkpoint export` | `"name" path` | Serialize checkpoint to JSON file | Export path confirmation |
| `/checkpoint import` | `path` | Load checkpoint from JSON file | Import confirmation |

**Example usage:**

```bash
/checkpoint save "Before refactoring auth module"
/checkpoint list
/checkpoint rewind "Before refactoring auth module"
/checkpoint diff checkpoint-1 checkpoint-2
```

Sources: [08-checkpoints/README.md:26-47](), [README.md:331-343]()

---

## Checkpoint Lifecycle

The following diagram shows the state transitions and operations in the checkpoint system:

**Checkpoint State Machine**

```mermaid
stateDiagram-v2
    [*] --> Active: "Start session"
    Active --> CheckpointCreated: "/checkpoint save"
    Active --> CheckpointCreated: "Auto-checkpoint trigger"
    CheckpointCreated --> Active: "Continue work"
    Active --> Rewinding: "/checkpoint rewind"
    Rewinding --> Active: "State restored"
    CheckpointCreated --> Exported: "/checkpoint export"
    Exported --> CheckpointCreated: "/checkpoint import"
    CheckpointCreated --> Deleted: "/checkpoint delete"
    Active --> [*]: "Session end"
    
    note right of CheckpointCreated
        Checkpoint contains:
        - Message history
        - File modifications
        - Tool usage log
        - Session context
    end note
    
    note right of Rewinding
        Discards all changes
        after target checkpoint
    end note
```

**Auto-checkpoint Triggers:**

```mermaid
graph TD
    Session["Active Session"] --> Trigger1["Major refactoring operation"]
    Session --> Trigger2["Potentially destructive command"]
    Session --> Trigger3["Interval timer"]
    Session --> Trigger4["Before test/build execution"]
    Session --> Trigger5["Before git commit"]
    
    Trigger1 --> AutoCheckpoint["Auto-checkpoint created"]
    Trigger2 --> AutoCheckpoint
    Trigger3 --> AutoCheckpoint
    Trigger4 --> AutoCheckpoint
    Trigger5 --> AutoCheckpoint
    
    AutoCheckpoint --> Session
```

Sources: [08-checkpoints/README.md:48-68](), [09-advanced-features/README.md:883-888]()

---

## Session State Capture

Checkpoints serialize the following state components:

**State Components Diagram**

```mermaid
graph TB
    Checkpoint["Checkpoint Snapshot"] --> Messages["Message History"]
    Checkpoint --> Files["File State"]
    Checkpoint --> Tools["Tool Usage Log"]
    Checkpoint --> Context["Session Context"]
    
    Messages --> UserMessages["User prompts"]
    Messages --> AssistantMessages["Assistant responses"]
    Messages --> SystemMessages["System prompts"]
    
    Files --> ModifiedFiles["Modified file paths"]
    Files --> FileContents["File content snapshots"]
    Files --> FileDiffs["Change deltas"]
    
    Tools --> ReadTools["Read operations"]
    Tools --> WriteTools["Write operations"]
    Tools --> BashTools["Bash commands"]
    Tools --> MCPTools["MCP tool invocations"]
    
    Context --> MemoryContext["CLAUDE.md context"]
    Context --> SkillsContext["Active skills"]
    Context --> AgentsContext["Subagent states"]
```

**Storage Implementation:**

Checkpoints are stored in-memory during the session and optionally persisted to JSON format via `/checkpoint export`. The structure mirrors the conversation API format with additional metadata.

Configuration controls checkpoint behavior:

```json
{
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 30,
    "maxCheckpoints": 20,
    "compressionEnabled": true,
    "includeFileContents": true
  }
}
```

Sources: [08-checkpoints/README.md:8-14](), [08-checkpoints/README.md:343-366]()

---

## Use Case Workflows

### Exploration Pattern

The checkpoint system enables branching exploration of multiple implementation approaches:

**Branch Exploration Pattern**

```mermaid
graph TD
    Start["Initial state"] --> Save1["/checkpoint save initial"]
    Save1 --> ApproachA["Implement Approach A"]
    ApproachA --> SaveA["/checkpoint save approach-a"]
    SaveA --> TestA["Run tests"]
    TestA --> ResultA{"Tests pass?"}
    
    ResultA -->|No| Rewind1["/checkpoint rewind initial"]
    ResultA -->|Yes| SaveApproachA["Keep Approach A"]
    
    Rewind1 --> ApproachB["Implement Approach B"]
    ApproachB --> SaveB["/checkpoint save approach-b"]
    SaveB --> TestB["Run tests"]
    TestB --> ResultB{"Tests pass?"}
    
    ResultB -->|No| Rewind2["/checkpoint rewind initial"]
    ResultB -->|Yes| SaveApproachB["Keep Approach B"]
    
    SaveApproachA --> Compare["/checkpoint diff approach-a approach-b"]
    SaveApproachB --> Compare
    Compare --> Decision["Select best approach"]
```

**Example workflow from codebase:**

```
/checkpoint save "Before database migration"
[Implement direct migration]
/checkpoint save "Direct migration complete"
[Tests fail]
/checkpoint rewind "Before database migration"
[Implement dual-write pattern]
/checkpoint save "Dual-write migration complete"
[Tests pass]
/checkpoint compare "Direct migration complete" "Dual-write migration complete"
```

Sources: [08-checkpoints/README.md:69-82](), [08-checkpoints/checkpoint-examples.md:1-60]()

### Recovery Pattern

Checkpoints provide rollback for failed operations:

**Recovery Workflow**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant Checkpoint as "Checkpoint System"
    participant Tests
    
    User->>Claude: "Refactor auth module"
    Claude->>Checkpoint: Auto-save checkpoint
    Checkpoint-->>Claude: checkpoint-id-123
    Claude->>Claude: Implement refactoring
    User->>Claude: "Run tests"
    Claude->>Tests: Execute test suite
    Tests-->>Claude: 15 tests failed
    User->>Claude: "/checkpoint rewind checkpoint-id-123"
    Claude->>Checkpoint: Restore state
    Checkpoint-->>Claude: State restored
    Claude-->>User: "Reverted to before refactoring"
```

Sources: [08-checkpoints/README.md:140-154]()

### Comparison Pattern

The `/checkpoint diff` command enables side-by-side evaluation:

```
User: /checkpoint diff "Redis caching" "In-memory caching"

Output:
Files modified:
  Both:
    - src/api/cache.ts (different implementations)
    - package.json (different dependencies)
  Redis only:
    - src/config/redis.ts
    - docker-compose.yml
  In-memory only:
    - src/cache/memory-store.ts

Performance test results:
  Redis: 280ms average (-38%)
  In-memory: 320ms average (-29%)

Dependencies added:
  Redis: redis, ioredis
  In-memory: node-cache
```

Sources: [08-checkpoints/README.md:170-190](), [08-checkpoints/checkpoint-examples.md:62-116]()

---

## Configuration Options

Checkpoint behavior is controlled via the `checkpoints` configuration block:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `autoCheckpoint` | boolean | `true` | Enable automatic checkpoint creation |
| `autoCheckpointInterval` | number | `30` | Minutes between auto-checkpoints |
| `maxCheckpoints` | number | `20` | Maximum checkpoints retained per session |
| `compressionEnabled` | boolean | `true` | Compress checkpoint data |
| `includeFileContents` | boolean | `true` | Include full file snapshots vs diffs only |

**Location precedence:**
1. Project config: `./.claude/config.json`
2. Global config: `~/.claude/config.json`
3. User config: `~/.config/claude-code/settings.json`

**Example configuration:**

```json
{
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 30,
    "maxCheckpoints": 20,
    "compressionEnabled": true,
    "includeFileContents": true
  }
}
```

For headless mode checkpoint configuration, see [Headless Mode](#8.3).

Sources: [08-checkpoints/README.md:343-366](), [09-advanced-features/config-examples.json:73-78](), [09-advanced-features/config-examples.json:98-101]()

---

## Integration with Hooks

Checkpoints can be automated via the hooks system:

**Hook-Triggered Checkpoint Creation**

```mermaid
graph LR
    Event["Tool Use Event"] --> Hook["PreToolUse:Edit hook"]
    Hook --> Script["create-checkpoint.sh"]
    Script --> CheckpointSave["/checkpoint save"]
    CheckpointSave --> Checkpoint["Checkpoint created"]
    Checkpoint --> ToolExecution["Tool executes"]
```

**Example hook configuration:**

```json
{
  "hooks": {
    "PreToolUse:Edit": "~/.claude/hooks/create-checkpoint.sh",
    "PreCommit": "~/.claude/hooks/checkpoint-before-commit.sh"
  }
}
```

**Hook script example:** [08-checkpoints/README.md:291-304]()

```bash
#!/bin/bash
# ~/.claude/hooks/create-checkpoint.sh

FILE=$1
TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")

# Create checkpoint before editing important files
if [[ "$FILE" =~ (config|database|auth|api) ]]; then
  echo "Creating checkpoint before editing $FILE"
  # Trigger checkpoint creation
fi
```

For comprehensive hook documentation, see [Hooks System](#6.2).

Sources: [08-checkpoints/README.md:277-304](), [09-advanced-features/README.md:890-895]()

---

## Git Integration

Checkpoints complement but do not replace version control:

| Dimension | Git Commits | Checkpoints |
|-----------|-------------|-------------|
| **Scope** | Filesystem only | Conversation + filesystem + context |
| **Persistence** | Permanent | Session-based |
| **Granularity** | Manual commit points | Any conversation point |
| **Speed** | Slower (disk I/O) | Instant (in-memory) |
| **Sharing** | Full team sharing | Session-local only |
| **History** | Complete provenance | Session lifetime |

**Recommended workflow:**

```
1. Use checkpoints for rapid experimentation within session
2. Use git commits for finalized, shareable changes
3. Create checkpoint before git operations for safety
4. Commit successful checkpoint states to git after validation
```

**Example combined workflow:**

```bash
# Experimentation phase with checkpoints
/checkpoint save "Before experiment"
[Try approach A]
[Tests fail]
/checkpoint rewind "Before experiment"
[Try approach B]
[Tests pass]

# Finalize with git
git add -A
git commit -m "Implement feature using approach B"
```

Sources: [08-checkpoints/README.md:409-425]()

---

## Best Practices

### Naming Conventions

**Effective checkpoint names:**

```
✓ "Before auth refactor"
✓ "Working state - all tests passing"  
✓ "Pre-deployment v1.2.0"
✓ "Schema A - normalized design"
✓ "After performance optimization (95ms)"
```

**Ineffective checkpoint names:**

```
✗ "checkpoint1"
✗ "temp"
✗ "test"
✗ "backup"
```

Sources: [08-checkpoints/README.md:323-335]()

### Checkpoint Hygiene

| Practice | Rationale | Implementation |
|----------|-----------|----------------|
| Limit active checkpoints | Reduce memory footprint | Keep 5-10 meaningful checkpoints per session |
| Delete obsolete checkpoints | Improve clarity | Use `/checkpoint clear` or `/checkpoint delete` |
| Descriptive naming | Enable quick identification | Include context: what/when/why |
| Document major checkpoints | Preserve knowledge | Add notes about accomplishments |

Sources: [08-checkpoints/README.md:336-342]()

### When to Create Checkpoints

**Create checkpoints before:**
- Major refactoring operations
- Experimental approaches
- Potentially breaking changes
- Successful feature completion
- Task context switches

**Avoid checkpoints for:**
- Every single change (too granular)
- Trivial changes (typo fixes, formatting)
- Without descriptive names

Sources: [08-checkpoints/README.md:307-321]()

---

## Common Workflows

### Safe Refactoring Workflow

```
1. /checkpoint save "Before refactoring"
2. Implement refactoring changes
3. Run test suite
4. If tests pass:
     git commit -m "Refactor complete"
5. If tests fail:
     /checkpoint rewind "Before refactoring"
     Analyze failure
     Try alternative approach
```

Sources: [08-checkpoints/README.md:428-436]()

### Feature Exploration Workflow

```
1. /checkpoint save "Main branch"
2. Implement approach A
3. /checkpoint save "Approach A"
4. /checkpoint rewind "Main branch"
5. Implement approach B  
6. /checkpoint save "Approach B"
7. /checkpoint compare "Approach A" "Approach B"
8. Select best approach
9. git commit -m "Implement feature with selected approach"
```

Sources: [08-checkpoints/README.md:438-450]()

### Emergency Recovery Workflow

```
1. Identify issue in current state
2. /checkpoint list
3. Locate last known good checkpoint
4. /checkpoint rewind <checkpoint-id>
5. Verify system stability
6. Proceed with corrective actions
```

Sources: [08-checkpoints/README.md:452-461]()

---

## Limitations

| Limitation | Impact | Mitigation |
|------------|--------|------------|
| Session-scoped only | Checkpoints lost on session termination | Export important checkpoints before ending session |
| External changes untracked | Filesystem modifications outside Claude Code not captured | Document external changes separately |
| Large file overhead | Checkpoint size grows with file changes | Enable compression, disable `includeFileContents` for large files |
| Tool state restoration | Some tool states may not fully restore | Re-execute tools after rewind if needed |

**Configuration for large files:**

```json
{
  "checkpoints": {
    "includeFileContents": false,
    "compressionEnabled": true
  }
}
```

Sources: [08-checkpoints/README.md:367-373](), [08-checkpoints/README.md:376-388]()

---

## Troubleshooting

### Checkpoint Creation Slow or Failing

**Symptom:** `/checkpoint save` takes excessive time or fails

**Diagnosis:**
- Large file changes increase checkpoint size
- Insufficient memory for in-memory storage
- Compression disabled with large file set

**Resolution:**
```json
{
  "checkpoints": {
    "includeFileContents": false,
    "compressionEnabled": true,
    "maxCheckpoints": 10
  }
}
```

Sources: [08-checkpoints/README.md:376-388]()

### Missing Expected Checkpoints

**Symptom:** Previously created checkpoint not in `/checkpoint list`

**Diagnosis:**
- Checkpoint retention limit exceeded
- Session was terminated and restarted
- Explicit deletion via `/checkpoint delete` or `/checkpoint clear`

**Resolution:**
- Check `maxCheckpoints` configuration
- Export critical checkpoints before session end
- Verify disk space availability

Sources: [08-checkpoints/README.md:390-398]()

### Rewind Operation Failed

**Symptom:** `/checkpoint rewind` command errors or incomplete restoration

**Diagnosis:**
- Uncommitted external changes conflict with checkpoint state
- Checkpoint data corrupted
- Filesystem permissions changed

**Resolution:**
- Stash or commit external changes before rewind
- Try rewinding to different checkpoint
- Verify filesystem write permissions
- Re-import checkpoint if exported backup exists

Sources: [08-checkpoints/README.md:400-407]()

---

## Related Features

For complementary capabilities:
- **[Planning Mode](#8.1)** - Create implementation plans before execution, with checkpoint integration
- **[Session Management](#8.3)** - Manage multiple named sessions with independent checkpoint histories
- **[Permission Modes](#8.2)** - Control tool access during checkpoint experimentation
- **[Hooks System](#6.2)** - Automate checkpoint creation on specific events
- **[Memory System](#4.1)** - Understand persistent context that checkpoints preserve

---

# Page: Persistent Context System

# Persistent Context System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



## Purpose and Scope

The Persistent Context System enables Claude to retain information, preferences, and project-specific knowledge across multiple conversation sessions. This system bridges the gap between ephemeral session context (which expires when a conversation ends) and long-term memory storage, allowing Claude to maintain continuity in understanding your codebase, team standards, and development preferences.

This document provides an overview of how persistent context works in Claude Code, the architecture of the memory system, and how it integrates with other features. For detailed information about CLAUDE.md file structure, hierarchy rules, and best practices, see [Memory (CLAUDE.md Files)](#4.1).

Related topics:
- For CLI context loading behavior, see [CLI Interface](#2.1)
- For how memory integrates with Skills, see [Skills System](#5.1)
- For how memory works with Subagents, see [Subagents](#5.2)

Sources: [README.md:155-179](), [claude_concepts_guide.md:536-541]()

---

## System Architecture

### Context Persistence Model

The Persistent Context System operates on a fundamentally different principle than session context. Session context exists only during an active conversation and includes the immediate message history, current working state, and temporary variables. Persistent context, by contrast, survives session termination and is automatically reloaded in subsequent sessions.

**Persistent Context vs Session Context**

```mermaid
graph TB
    Session["Session Context<br/>(Temporary)"]
    Persistent["Persistent Context<br/>(Survives Sessions)"]
    
    Session --> MessageHistory["Message History"]
    Session --> WorkingState["Working State"]
    Session --> TempVars["Temporary Variables"]
    
    Persistent --> ProjectMemory["CLAUDE.md"]
    Persistent --> DirMemory["Directory CLAUDE.md"]
    Persistent --> PersonalMemory["~/.claude/CLAUDE.md"]
    
    MessageHistory -.->|"Lost on exit"| SessionEnd["Session End"]
    WorkingState -.->|"Lost on exit"| SessionEnd
    TempVars -.->|"Lost on exit"| SessionEnd
    
    ProjectMemory -->|"Persists"| NextSession["Next Session"]
    DirMemory -->|"Persists"| NextSession
    PersonalMemory -->|"Persists"| NextSession
```

Sources: [claude_concepts_guide.md:544-557]()

### Memory Loading Pipeline

When Claude Code starts a session, it follows a specific sequence to load persistent context. This process occurs before any user interaction and establishes the foundational knowledge Claude will use throughout the session.

**Context Loading Sequence**

```mermaid
sequenceDiagram
    participant CLI as claude CLI
    participant Loader as Context Loader
    participant FS as Filesystem
    participant Context as Active Context
    
    CLI->>Loader: "Initialize session"
    Loader->>FS: "Search for ~/.claude/CLAUDE.md"
    FS-->>Loader: "Personal memory loaded"
    
    Loader->>FS: "Search upward from CWD"
    FS-->>Loader: "Project CLAUDE.md found"
    
    Loader->>FS: "Search downward from CWD"
    FS-->>Loader: "Directory CLAUDE.md found"
    
    Loader->>Loader: "Merge memories (priority order)"
    Loader->>Context: "Load into active context"
    Context-->>CLI: "Context ready"
    CLI->>CLI: "Begin user session"
```

Sources: [claude_concepts_guide.md:583-599]()

### Integration with Execution Pipeline

Persistent context forms the foundation layer of Claude Code's execution pipeline. All other features—Skills, Subagents, Slash Commands, and MCP—operate on top of this persistent context foundation.

**Persistent Context in Execution Pipeline**

```mermaid
graph TD
    UserRequest["User Request"]
    
    subgraph "Context Layer (Foundation)"
        PersonalMem["~/.claude/CLAUDE.md<br/>(Personal Preferences)"]
        ProjectMem["./CLAUDE.md<br/>(Team Standards)"]
        DirMem["./subdir/CLAUDE.md<br/>(Directory Rules)"]
    end
    
    subgraph "Feature Layer"
        Skills["Skills Auto-Invoke"]
        Subagents["Subagent Delegation"]
        SlashCmds["Slash Commands"]
        MCP["MCP Tools"]
    end
    
    subgraph "Execution Layer"
        MainAgent["Main Agent Processing"]
        Response["Response Generation"]
    end
    
    UserRequest --> PersonalMem
    UserRequest --> ProjectMem
    UserRequest --> DirMem
    
    PersonalMem --> Skills
    ProjectMem --> Skills
    DirMem --> Skills
    
    PersonalMem --> Subagents
    ProjectMem --> Subagents
    DirMem --> Subagents
    
    PersonalMem --> SlashCmds
    ProjectMem --> SlashCmds
    
    Skills --> MainAgent
    Subagents --> MainAgent
    SlashCmds --> MainAgent
    MCP --> MainAgent
    
    MainAgent --> Response
```

Sources: [README.md:155-179](), [claude_concepts_guide.md:583-599]()

---

## Memory System Components

### CLAUDE.md File Structure

The memory system uses specially-named markdown files called `CLAUDE.md` to store persistent context. These files can exist at multiple levels of your project hierarchy, each serving different purposes and scopes.

**Memory File Hierarchy**

| Location | File Path | Scope | Priority | Shared via Git | Purpose |
|----------|-----------|-------|----------|----------------|---------|
| Project Root | `./CLAUDE.md` | Project-wide | High | Yes | Team standards, architecture |
| Project Config | `./.claude/CLAUDE.md` | Project-wide | High | Yes | Alternative project location |
| Subdirectory | `./src/api/CLAUDE.md` | Directory-specific | Medium | Yes | Directory-specific rules |
| Personal Global | `~/.claude/CLAUDE.md` | User-global | Low | No | Personal preferences |

Sources: [claude_concepts_guide.md:574-580]()

### Memory Hierarchy and Priority

When multiple CLAUDE.md files exist, Claude Code merges them following a priority order. Higher-priority memories can override or extend lower-priority ones.

**Memory Priority Resolution**

```mermaid
graph TD
    Start["Session Start"]
    
    Start --> LoadPersonal["Load ~/.claude/CLAUDE.md<br/>(Base Layer)"]
    LoadPersonal --> LoadProject["Load ./CLAUDE.md<br/>(Override Layer)"]
    LoadProject --> LoadDir["Load ./subdir/CLAUDE.md<br/>(Specific Override)"]
    
    LoadDir --> Merge["Merge with Priority:<br/>1. Directory-specific (highest)<br/>2. Project-wide (medium)<br/>3. Personal (lowest)"]
    
    Merge --> ActiveContext["Active Context Ready"]
    
    subgraph "Priority Example"
        Example["If project says 'use tabs'<br/>and directory says 'use spaces',<br/>directory wins for that location"]
    end
```

Sources: [claude_concepts_guide.md:558-572]()

### File Import References

CLAUDE.md files support importing other markdown files using the `@` syntax, enabling modular memory organization.

**Memory File Import Structure**

```mermaid
graph LR
    RootMemory["./CLAUDE.md"]
    
    RootMemory -->|"@docs/architecture.md"| ArchDoc["docs/architecture.md"]
    RootMemory -->|"@docs/api-standards.md"| APIDoc["docs/api-standards.md"]
    
    ArchDoc -->|"@docs/database-schema.md"| DBSchema["docs/database-schema.md"]
    
    subgraph "Merged Memory"
        Final["Combined context includes:<br/>- Root CLAUDE.md content<br/>- Architecture docs<br/>- API standards<br/>- Database schema"]
    end
    
    RootMemory --> Final
    ArchDoc --> Final
    APIDoc --> Final
    DBSchema --> Final
```

Sources: [claude_concepts_guide.md:605-620]()

---

## Memory in Different Claude Environments

### Claude Web and Desktop: Automatic Synthesis

In Claude Web and Claude Desktop applications, memory operates through an automatic synthesis mechanism that updates approximately every 24 hours based on conversation history.

**Claude Web/Desktop Memory Lifecycle**

```mermaid
graph LR
    Day1["Day 1:<br/>User Conversations"]
    Synthesis["24-Hour<br/>Auto-Synthesis"]
    Updated["Day 2:<br/>Memory Updated"]
    NewConv["Day 2-N:<br/>New Conversations"]
    
    Day1 -->|"24 hours"| Synthesis
    Synthesis -->|"Automatic"| Updated
    Updated -->|"Loaded in"| NewConv
    NewConv -->|"Adds to"| Synthesis
```

**Memory Synthesis Example:**
- Professional background extracted from conversations
- Project context identified and stored
- Communication preferences noted
- Current goals and priorities tracked

Sources: [claude_concepts_guide.md:863-901]()

### Claude Code: Filesystem-Based Memory

Claude Code uses explicit filesystem-based memory through CLAUDE.md files, providing manual control and version control integration.

**Feature Comparison: Web/Desktop vs Code**

| Feature | Claude Web/Desktop | Claude Code |
|---------|-------------------|-------------|
| **Synthesis** | Automatic (every 24h) | Manual file editing |
| **Cross-Project Sharing** | All projects share memory | Per-project isolation |
| **Team Access** | Shared in team workspaces | Git-tracked files |
| **Searchability** | Built-in search | Filesystem search + `/memory` command |
| **Editability** | In-chat updates | Direct file editing |
| **Version Control** | Internal versioning | Full Git integration |
| **Persistence** | 24h+ retention | Indefinite (file-based) |

Sources: [claude_concepts_guide.md:905-913]()

---

## Integration with Other Features

### Memory and Skills

Skills automatically inherit context from loaded memory files. When a skill is invoked, it operates with full awareness of project standards and preferences defined in CLAUDE.md files.

**Memory Context Flow to Skills**

```mermaid
graph TB
    ProjectMem["./CLAUDE.md<br/>'Use TypeScript'<br/>'Prefer async/await'"]
    
    UserReq["User: Review this code"]
    
    SkillInvoke["code-review Skill<br/>Auto-Invoked"]
    
    SkillLogic["Skill applies checks<br/>using memory context"]
    
    Result["Review Output:<br/>- Checks TypeScript usage<br/>- Validates async/await patterns"]
    
    ProjectMem --> SkillLogic
    UserReq --> SkillInvoke
    SkillInvoke --> SkillLogic
    SkillLogic --> Result
```

Sources: [README.md:183-203]()

### Memory and Subagents

Subagents receive the same persistent context as the main agent, ensuring consistency in how specialized agents approach tasks.

**Memory Context Inheritance by Subagents**

```mermaid
graph TD
    MemoryFiles["CLAUDE.md Files<br/>(Project Standards)"]
    
    MainAgent["Main Agent<br/>(Has memory context)"]
    
    CodeReviewer["code-reviewer Subagent<br/>(Inherits memory)"]
    TestEngineer["test-engineer Subagent<br/>(Inherits memory)"]
    
    MemoryFiles --> MainAgent
    MainAgent -->|"Delegates with context"| CodeReviewer
    MainAgent -->|"Delegates with context"| TestEngineer
    
    CodeReviewer --> ReviewOutput["Review applies<br/>project standards"]
    TestEngineer --> TestOutput["Tests follow<br/>project conventions"]
```

Sources: [README.md:209-225]()

### Memory and Slash Commands

Slash commands execute with awareness of loaded memory context, enabling commands to reference and enforce project-specific standards.

Sources: [README.md:128-150]()

---

## Use Cases and Workflows

### Team Standards Enforcement

**Scenario:** A development team wants all code reviews to follow company standards automatically.

**Implementation:**
1. Create `./CLAUDE.md` with coding standards
2. Commit to version control
3. All developers inherit standards automatically
4. Code reviews consistently apply team conventions

**Example Memory Content:**
```markdown
# Project Configuration

## Code Style
- Use Prettier for formatting
- Maximum line length: 100 characters
- Use 2-space indentation

## Testing Requirements
- Minimum 80% code coverage
- All critical paths must have tests
```

Sources: [claude_concepts_guide.md:605-696]()

### Personal Workflow Customization

**Scenario:** A developer has personal preferences for how Claude explains concepts.

**Implementation:**
1. Create `~/.claude/CLAUDE.md` with personal preferences
2. Preferences apply across all projects
3. Team standards override when conflicts exist

**Example Personal Memory:**
```markdown
# My Development Preferences

## Communication Style
- Direct explanations with examples
- Visual diagrams for complex concepts
- Code-first, then theory

## Error Handling
I prefer explicit try-catch blocks with meaningful messages.
```

Sources: [claude_concepts_guide.md:767-831]()

### Directory-Specific Rules

**Scenario:** API code has different standards than frontend code.

**Implementation:**
1. Create `./src/api/CLAUDE.md` with API-specific rules
2. Create `./src/frontend/CLAUDE.md` with frontend rules
3. Claude applies appropriate rules based on working directory

**Example Directory Memory:**
```markdown
# API Module Standards

## Request Validation
- Use Zod for schema validation
- Always validate input
- Return 400 with validation errors

## Authentication
- All endpoints require JWT token
- Token expires after 24 hours
```

Sources: [claude_concepts_guide.md:699-764]()

### Memory Updates During Session

Users can request memory updates during a conversation, and Claude will prompt for the appropriate memory file to update.

**Memory Update Interaction Flow**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant MemoryFile as CLAUDE.md
    
    User->>Claude: "Remember: prefer React hooks"
    Claude->>User: "Which memory file?<br/>1. Project (./CLAUDE.md)<br/>2. Personal (~/.claude/CLAUDE.md)"
    User->>Claude: "Project memory"
    Claude->>MemoryFile: "Write update to ./CLAUDE.md"
    MemoryFile-->>Claude: "File saved"
    Claude->>Claude: "Reload memory context"
    Claude-->>User: "Memory saved and active!"
```

Sources: [claude_concepts_guide.md:834-859]()

---

## Technical Implementation Details

### Memory File Discovery Algorithm

Claude Code searches for CLAUDE.md files using a bidirectional search pattern:

1. **Upward Search:** From current working directory to filesystem root
2. **Downward Search:** From current working directory into subdirectories
3. **Personal Search:** Check `~/.claude/CLAUDE.md`

**Discovery Algorithm**

```mermaid
graph TD
    Start["Start in CWD:<br/>/project/src/api"]
    
    UpSearch["Search Upward:<br/>/project/src/api/CLAUDE.md<br/>/project/src/CLAUDE.md<br/>/project/CLAUDE.md<br/>/CLAUDE.md"]
    
    DownSearch["Search Downward:<br/>/project/src/api/routes/CLAUDE.md<br/>/project/src/api/models/CLAUDE.md"]
    
    PersonalSearch["Search Personal:<br/>~/.claude/CLAUDE.md"]
    
    Merge["Merge all found files<br/>with priority rules"]
    
    Start --> UpSearch
    Start --> DownSearch
    Start --> PersonalSearch
    
    UpSearch --> Merge
    DownSearch --> Merge
    PersonalSearch --> Merge
```

Sources: [claude_concepts_guide.md:558-572]()

### Memory Loading Performance

Memory files are loaded once at session start, not on every request, minimizing performance impact. Large memory files with many imports are cached to avoid repeated file system operations.

**Performance Characteristics:**

| Operation | When | Impact |
|-----------|------|--------|
| Memory file discovery | Session start | One-time scan |
| Memory file parsing | Session start | One-time parse |
| Memory context merge | Session start | One-time merge |
| Import resolution | Session start | Cached after first load |
| Memory updates | User request | Immediate reload |

Sources: [claude_concepts_guide.md:583-599]()

---

## Best Practices

### Memory File Organization

1. **Keep project memory focused:** Include only team-wide standards, not individual preferences
2. **Use imports for modularity:** Split large memory files into topical documents
3. **Version control project memory:** Commit `CLAUDE.md` to Git for team sharing
4. **Document memory changes:** Use Git commit messages to track why standards changed

### Memory Content Guidelines

1. **Be specific, not verbose:** "Use TypeScript strict mode" not "We prefer TypeScript"
2. **Include examples:** Show code snippets for standards, don't just describe
3. **Organize by topic:** Use clear headings for code style, testing, deployment, etc.
4. **Update regularly:** Keep memory current with actual practices

### Memory Hierarchy Strategy

1. **Personal memory:** Preferences that apply everywhere (communication style, explanation depth)
2. **Project memory:** Standards shared by all team members (code style, testing requirements)
3. **Directory memory:** Module-specific rules that override project defaults (API validation, frontend state management)

Sources: [claude_concepts_guide.md:663-680](), [README.md:664-680]()

---

## Comparison with Alternative Approaches

### Memory vs MCP Protocol

| Aspect | Memory (CLAUDE.md) | MCP Protocol |
|--------|-------------------|--------------|
| **Data Type** | Static context, preferences | Dynamic external data |
| **Update Frequency** | Manual edits | Real-time queries |
| **Persistence** | File-based, indefinite | Query-based, not stored |
| **Use Case** | Team standards, preferences | Live API data, databases |
| **Latency** | Loaded once per session | Query latency per request |

**Decision Guide:**
- Use Memory for: Coding standards, team conventions, project architecture
- Use MCP for: GitHub PR data, database queries, Slack messages

Sources: [claude_concepts_guide.md:1169-1183]()

### Memory vs Slash Commands

| Aspect | Memory | Slash Commands |
|--------|--------|----------------|
| **Invocation** | Automatic (always loaded) | Manual user invocation |
| **Purpose** | Persistent context | One-time actions |
| **Content Type** | Reference information | Executable instructions |
| **Scope** | Session-wide | Command execution only |

**Decision Guide:**
- Use Memory for: Context that should always be available
- Use Slash Commands for: Specific workflows triggered on demand

Sources: [claude_concepts_guide.md:24-208]()

---

## Related Concepts

- **[Memory (CLAUDE.md Files)](#4.1)** - Detailed CLAUDE.md structure and hierarchy
- **[Skills System](#5.1)** - How Skills utilize memory context
- **[Subagents](#5.2)** - How Subagents inherit memory
- **[CLI Interface](#2.1)** - CLI flags for memory loading behavior
- **[MCP Protocol](#6.1)** - Alternative for dynamic external data

---

# Page: Memory (CLAUDE.md Files)

# Memory (CLAUDE.md Files)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-slash-commands/doc-refactor.md](01-slash-commands/doc-refactor.md)
- [01-slash-commands/setup-ci-cd.md](01-slash-commands/setup-ci-cd.md)
- [01-slash-commands/unit-test-expand.md](01-slash-commands/unit-test-expand.md)
- [10-cli/README.md](10-cli/README.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



## Purpose and Scope

The Memory system provides persistent context to Claude Code through `CLAUDE.md` files stored in the filesystem. Unlike ephemeral conversation context, memory persists across sessions and is automatically loaded when Claude Code starts, giving Claude immediate access to project standards, team conventions, architectural decisions, and personal preferences.

This page covers the file-based memory system in Claude Code. For information about programmatic context management through skills, see [Skills System](#5.1). For user-invoked shortcuts that can reference memory, see [Slash Commands](#3.1).

Sources: [README.md:155-179](), [claude_concepts_guide.md:536-541]()

---

## Memory File Hierarchy

Claude Code searches for `CLAUDE.md` files in multiple locations and combines them according to a precedence hierarchy:

```mermaid
graph TD
    CLI["Claude CLI Startup"]
    CLI --> SearchProject["Search Project Root"]
    CLI --> SearchPersonal["Search ~/.claude/"]
    
    SearchProject --> ProjectRoot["./CLAUDE.md"]
    SearchProject --> ProjectDotClaude["./.claude/CLAUDE.md"]
    SearchProject --> SubdirSearch["Search Current Directory"]
    
    SubdirSearch --> SubdirClaude["./subdir/CLAUDE.md"]
    
    SearchPersonal --> PersonalClaude["~/.claude/CLAUDE.md"]
    
    ProjectRoot --> Combine["Combine with Precedence"]
    ProjectDotClaude --> Combine
    SubdirClaude --> Combine
    PersonalClaude --> Combine
    
    Combine --> LoadedContext["Loaded Context"]
    
    ProjectRoot -.->|"Can import"| ExternalDocs["@docs/architecture.md"]
    ExternalDocs --> LoadedContext
```

**Diagram: Memory File Discovery and Loading Process**

Sources: [claude_concepts_guide.md:559-570](), [README.md:166-176]()

### File Locations and Precedence

| Location | Scope | Priority | Shared | Best For |
|----------|-------|----------|--------|----------|
| `./CLAUDE.md` | Project root | High | Team (Git) | Team standards, architecture, project-wide rules |
| `./.claude/CLAUDE.md` | Project root | High | Team (Git) | Alternative project location |
| `./subdir/CLAUDE.md` | Directory-specific | Medium | Team (Git) | Module/directory-specific overrides |
| `~/.claude/CLAUDE.md` | Personal | Low | Individual | Personal preferences, coding style |

**Priority resolution**: When multiple files define overlapping context, project-level files take precedence over personal files, and directory-specific files override project root files for code in that directory.

Sources: [claude_concepts_guide.md:574-581]()

---

## File Format and Structure

### Basic Markdown Format

`CLAUDE.md` files use standard Markdown with no required frontmatter. The entire file content is loaded as context:

```markdown
# Project Configuration

## Development Standards

### Code Style
- Use Prettier for formatting
- Maximum line length: 100 characters
- Use 2-space indentation

### Naming Conventions
- Files: kebab-case (user-controller.js)
- Classes: PascalCase (UserService)
- Functions: camelCase (getUserById)
```

Sources: [claude_concepts_guide.md:605-696]()

### Import References

Files can reference external documentation using the `@` syntax:

```markdown
# Project Architecture

## System Design
@docs/architecture.md
@docs/api-standards.md
@docs/database-schema.md
```

When Claude encounters these references, it loads the referenced files and includes their content in the context.

Sources: [claude_concepts_guide.md:617-619]()

### Section Organization

Common sections found in memory files:

| Section | Content | Example Location |
|---------|---------|------------------|
| Project Overview | Name, tech stack, team size, timeline | Project root |
| Architecture | System design, component diagram, patterns | Project root |
| Development Standards | Code style, naming conventions, git workflow | Project root |
| API Standards | Request/response format, authentication, versioning | API directory |
| Testing Requirements | Coverage targets, framework, test patterns | Project root |
| Deployment | Build process, environments, CI/CD | Project root |
| Common Commands | Development workflow commands | Project root |

Sources: [claude_concepts_guide.md:622-689]()

---

## Loading Mechanism

### Startup Loading Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI as "claude CLI"
    participant FS as "File System"
    participant Context as "Context Manager"
    
    User->>CLI: "Start session"
    CLI->>FS: "Search ~/.claude/CLAUDE.md"
    FS-->>CLI: "Personal memory content"
    CLI->>Context: "Load personal context"
    
    CLI->>FS: "Search ./CLAUDE.md"
    FS-->>CLI: "Project memory content"
    CLI->>Context: "Load project context (override)"
    
    CLI->>FS: "Search ./current-dir/CLAUDE.md"
    FS-->>CLI: "Directory memory content"
    CLI->>Context: "Load directory context (override)"
    
    CLI->>FS: "Load @-referenced files"
    FS-->>CLI: "External documentation"
    CLI->>Context: "Expand context"
    
    Context-->>CLI: "Combined context ready"
    CLI-->>User: "Session starts with full context"
```

**Diagram: Memory Loading Sequence at Session Start**

Sources: [claude_concepts_guide.md:583-599](), [README.md:178]()

### Precedence Resolution

When multiple memory files define conflicting information:

1. **Directory-specific** files override project root for files in that directory
2. **Project root** files override personal preferences
3. **Personal** files provide defaults when project doesn't specify

Example scenario:

```
~/.claude/CLAUDE.md:
  - Line length: 80 characters (personal preference)

./CLAUDE.md:
  - Line length: 100 characters (project standard)
  
./src/api/CLAUDE.md:
  - Line length: 120 characters (API docs need wider lines)
```

When editing `./src/api/endpoints.ts`, Claude uses 120 character line length (directory override). When editing `./src/services/user.ts`, Claude uses 100 character line length (project standard). When working in a project without `CLAUDE.md`, Claude uses 80 character line length (personal default).

Sources: [claude_concepts_guide.md:700-763]()

---

## Memory File Examples

### Project Root Memory

A comprehensive project-level memory file typically includes:

```markdown
# Project Configuration

## Project Overview
- Name: E-commerce Platform
- Tech Stack: Node.js, PostgreSQL, React 18, Docker
- Team Size: 5 developers

## Architecture
@docs/architecture.md

## Development Standards

### Naming Conventions
- Files: kebab-case (user-controller.js)
- Classes: PascalCase (UserService)
- Functions: camelCase (getUserById)
- Constants: UPPER_SNAKE_CASE (API_BASE_URL)

### Git Workflow
- Branch names: `feature/description` or `fix/description`
- Commit messages: Follow conventional commits
- PR required before merge
- Minimum 1 approval required

### Testing Requirements
- Minimum 80% code coverage
- All critical paths must have tests
- Use Jest for unit tests
```

Sources: [claude_concepts_guide.md:605-696]()

### Directory-Specific Memory

Directory memory files provide context-specific overrides:

```markdown
# API Module Standards

This file overrides root CLAUDE.md for /src/api/

## Request Validation
- Use Zod for schema validation
- Always validate input
- Return 400 with validation errors

## Response Format

All responses must follow this structure:

{
  "success": true,
  "data": { /* actual data */ },
  "timestamp": "2025-11-06T10:30:00Z"
}

## Rate Limiting
- 1000 requests per hour for authenticated users
- 100 requests per hour for public endpoints
```

Sources: [claude_concepts_guide.md:698-765]()

### Personal Memory

Personal memory stores individual preferences:

```markdown
# My Development Preferences

## About Me
- Experience Level: 8 years full-stack
- Preferred Languages: TypeScript, Python
- Communication Style: Direct, with examples

## Code Preferences

### Error Handling
I prefer explicit error handling with try-catch blocks.
Avoid generic errors. Always log for debugging.

### Comments
Use comments for WHY, not WHAT.
Code should be self-documenting.

### Testing
I prefer TDD (test-driven development).
Write tests first, then implementation.
```

Sources: [claude_concepts_guide.md:767-831]()

---

## Integration with Other Features

### Slash Commands and Memory

Slash commands automatically have access to loaded memory context:

```mermaid
graph LR
    User["User: /optimize"]
    SlashCommand["Slash Command"]
    Memory["Loaded Memory Context"]
    Execution["Command Execution"]
    
    User --> SlashCommand
    Memory --> SlashCommand
    SlashCommand --> Execution
    Execution --> Response["Optimized with project standards"]
```

**Diagram: Slash Command Memory Integration**

When a user invokes `/optimize`, the command executes with full awareness of coding standards, naming conventions, and performance targets defined in memory files.

Sources: [README.md:128-152](), [claude_concepts_guide.md:134-149]()

### Skills and Memory

Skills are auto-invoked capabilities that inherit memory context:

```mermaid
graph TD
    Request["User: Review this code"]
    Context["Context Manager"]
    Memory["CLAUDE.md Files"]
    Skill["Code Review Skill"]
    
    Request --> Context
    Memory --> Context
    Context --> Skill
    Skill --> Review["Review using project standards"]
```

**Diagram: Skill Memory Inheritance**

The code review skill automatically applies team coding standards, testing requirements, and architectural patterns from memory when evaluating code.

Sources: [README.md:182-203](), [claude_concepts_guide.md:186-204]()

### Subagents and Memory

Subagents operate in isolated contexts but can be configured to inherit project memory:

```mermaid
graph TB
    MainAgent["Main Agent"]
    Memory["Project CLAUDE.md"]
    Subagent["Code Reviewer Subagent"]
    
    Memory --> MainAgent
    MainAgent -->|"Delegate with context"| Subagent
    Memory -.->|"Can pass selectively"| Subagent
```

**Diagram: Subagent Memory Access**

By default, subagents don't automatically inherit memory to keep their contexts clean. The main agent can selectively pass relevant memory sections when delegating tasks.

Sources: [README.md:205-225](), [claude_concepts_guide.md:219-232]()

---

## Memory Update Workflow

### Manual Updates

Users can directly edit memory files:

```bash
# Edit project memory
vim ./CLAUDE.md

# Edit personal memory
vim ~/.claude/CLAUDE.md

# Changes take effect on next session or reload
```

### In-Session Updates

During a session, users can request memory updates:

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant MemoryFile as "CLAUDE.md"
    
    User->>Claude: "Remember: use async/await"
    Claude->>User: "Which memory file?"
    User->>Claude: "Project memory"
    Claude->>MemoryFile: "Append to ./CLAUDE.md"
    MemoryFile-->>Claude: "File updated"
    Claude->>Claude: "Reload context"
    Claude-->>User: "Memory saved!"
```

**Diagram: In-Session Memory Update Flow**

Sources: [claude_concepts_guide.md:833-858]()

---

## CLI Integration

The `claude` CLI automatically loads memory files without any flags:

```bash
# Memory is auto-loaded in all modes
claude                          # Interactive mode
claude -p "explain this"        # Print mode
claude -c                       # Continue mode
claude -r "session-name"        # Resume mode
```

To verify which memory files are loaded:

```bash
# Check for memory files
ls -la ./CLAUDE.md
ls -la ./.claude/CLAUDE.md
ls -la ~/.claude/CLAUDE.md
```

Sources: [10-cli/README.md:1-24](), [README.md:178]()

---

## Best Practices

### What to Store at Each Level

| Level | Store | Don't Store |
|-------|-------|-------------|
| **Project Root** | Team conventions, architecture, API standards, git workflow, testing requirements | Personal preferences, temporary notes, work-in-progress specs |
| **Directory** | Module-specific rules, API versioning, database schemas for that module | Duplicate project-wide rules, unrelated concerns |
| **Personal** | Communication style, preferred patterns, learning style, IDE settings | Project-specific standards (belongs in project) |

Sources: [claude_concepts_guide.md:574-581]()

### Version Control

```bash
# Commit project memory
git add CLAUDE.md
git add .claude/CLAUDE.md
git add src/**/CLAUDE.md
git commit -m "docs: update project standards"

# Exclude personal memory
echo "~/.claude/" >> .gitignore  # Already outside repo
```

**Recommendation**: Always version-control project-level memory files. They document team decisions and ensure consistency across developers.

Sources: [README.md:663-680]()

### Memory File Organization

Structure memory files for maintainability:

```markdown
# Clear hierarchical sections
## Category
### Subcategory
- Specific rule
- Another rule

# Use tables for structured data
| Column | Value | Example |
|--------|-------|---------|

# Reference external docs when detailed
@docs/detailed-api-spec.md

# Keep each section focused
Don't mix unrelated concerns in one section
```

Sources: [claude_concepts_guide.md:605-696]()

### Avoiding Conflicts

When multiple developers edit project memory:

1. **Discuss changes** in PR reviews
2. **Use clear section headings** to minimize merge conflicts
3. **Reference external docs** for lengthy specifications
4. **Keep personal overrides minimal** to avoid confusion

Sources: [README.md:663-680]()

---

## Troubleshooting

### Memory Not Loading

**Problem**: Changes to `CLAUDE.md` not reflected in session

**Solutions**:
1. Restart Claude Code session to reload memory
2. Check file location matches expected hierarchy
3. Verify file is named exactly `CLAUDE.md` (case-sensitive)
4. Check file permissions (must be readable)

Sources: [README.md:683-703]()

### Conflicting Standards

**Problem**: Claude applies unexpected standards

**Solutions**:
1. Check directory-specific memory files (highest priority)
2. Verify project root memory contents
3. Review personal memory for conflicting preferences
4. Use explicit instructions in prompt when needed

### Import References Not Found

**Problem**: `@docs/file.md` not loading

**Solutions**:
1. Verify referenced file exists at specified path
2. Check path is relative to memory file location
3. Ensure referenced file is readable
4. Avoid circular imports between memory files

Sources: [claude_concepts_guide.md:617-619]()

---

## Related Pages

- **[Slash Commands](#3.1)** - User-invoked shortcuts that reference memory
- **[Skills System](#5.1)** - Auto-invoked capabilities that inherit memory
- **[Subagents](#5.2)** - Specialized AI with optional memory access
- **[CLI Interface](#2.1)** - Command-line usage and memory loading

---

**Key Takeaways:**
- Memory provides persistent context through `CLAUDE.md` files
- Files follow a hierarchy: directory > project > personal
- Memory is auto-loaded at session start
- All features (commands, skills, subagents) access loaded memory
- Project memory should be version-controlled for team consistency

---

# Page: Auto-Invoked Capabilities

# Auto-Invoked Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-skills/README.md](03-skills/README.md)
- [03-skills/brand-voice/SKILL.md](03-skills/brand-voice/SKILL.md)
- [03-skills/code-review/SKILL.md](03-skills/code-review/SKILL.md)
- [03-skills/doc-generator/SKILL.md](03-skills/doc-generator/SKILL.md)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the **auto-invoked capabilities** in Claude Code: features that activate automatically based on context, request content, or task complexity without requiring explicit user commands. These capabilities represent the middle tier in Claude Code's automation hierarchy—more automated than user-invoked features but less automatic than event-triggered systems.

Auto-invoked capabilities consist of two primary systems:
- **Skills**: Reusable, model-invoked workflows that Claude automatically activates when detecting relevant requests ([Skills System](#5.1))
- **Subagents**: Specialized AI assistants that the main agent delegates specific tasks to for isolated processing ([Subagents](#5.2))

For manually-invoked features like slash commands, see [User-Invoked Features](#3). For event-driven automation like hooks, see [Hooks System](#6.2). For persistent context that loads automatically but doesn't execute, see [Memory](#4.1).

Sources: [README.md:1-747](), [LEARNING-ROADMAP.md:1-529](), [03-skills/README.md:1-1276]()

## Automation Hierarchy Position

Auto-invoked capabilities occupy the intermediate automation level between manual invocation and event-driven execution.

```mermaid
graph TD
    Manual["Manual Invocation<br/>/slash commands<br/>/checkpoint save"]
    Auto["Auto-Invocation<br/>Skills<br/>Subagents"]
    Event["Event-Triggered<br/>Hooks<br/>PreToolUse/PostToolUse"]
    Passive["Passive Loading<br/>Memory (CLAUDE.md)<br/>MCP Servers"]
    
    Manual -->|"More automation"| Auto
    Auto -->|"More automation"| Event
    Event -.->|"Context only"| Passive
    
    Manual ---|"User types command"| UserAction["User Action Required"]
    Auto ---|"Claude detects relevance"| ClaudeDecision["Claude Autonomy"]
    Event ---|"System event occurs"| SystemTrigger["System Trigger"]
    Passive ---|"Session starts"| AutoLoad["Automatic Load"]
```

**Key Characteristics:**
- **No user command required**: Claude decides when to invoke based on request analysis
- **Context-driven**: Activation depends on skill descriptions and subagent capabilities matching the user's intent
- **Transparent operation**: Users may not know a skill or subagent was invoked unless explicitly mentioned in the response
- **Configurable**: Can be installed at personal (`~/.claude/`) or project (`.claude/`) level

Sources: [README.md:54-71](), [LEARNING-ROADMAP.md:23-54]()

## Skills vs Subagents: Core Differences

While both are auto-invoked, Skills and Subagents serve distinct architectural roles.

```mermaid
graph TB
    Request["User Request:<br/>'Review this code'"]
    
    Request --> Analysis["Main Agent Analysis"]
    
    Analysis -->|"Matches skill description"| SkillPath["Skill Invocation"]
    Analysis -->|"Complex task needing isolation"| SubagentPath["Subagent Delegation"]
    
    SkillPath --> SkillLoad["Load SKILL.md from<br/>~/.claude/skills/ or .claude/skills/"]
    SkillLoad --> SkillExec["Execute in same context<br/>Access to all tools<br/>Same conversation thread"]
    
    SubagentPath --> SubagentLoad["Load agent config from<br/>.claude/agents/"]
    SubagentLoad --> SubagentExec["Execute in isolated context<br/>Restricted tools<br/>Separate processing"]
    
    SkillExec --> Synthesis["Main agent continues<br/>with enhanced capability"]
    SubagentExec --> Return["Results returned to<br/>main agent for synthesis"]
    
    Synthesis --> Response["Response to user"]
    Return --> Response
```

| Aspect | Skills | Subagents |
|--------|--------|-----------|
| **Purpose** | Add specialized capabilities | Delegate isolated tasks |
| **Context** | Same as main agent | Isolated, separate context |
| **Configuration** | `SKILL.md` in `skills/` directory | `.md` file in `agents/` directory |
| **Tool Access** | All tools (or restricted via `allowed-tools`) | Configurable per agent |
| **State** | Shares conversation state | Independent state, results returned |
| **Use Case** | Domain expertise, workflows | Task decomposition, specialized analysis |
| **Example** | Code review templates, brand voice checking | Security auditor, test engineer |

Sources: [README.md:183-226](), [03-skills/README.md:6-67]()

## Skill Invocation Mechanism

Skills activate through a description-matching process that occurs automatically during request processing.

```mermaid
sequenceDiagram
    participant User
    participant MainAgent as "Main Agent"
    participant SkillLoader as "Skill Loader"
    participant SkillFS as "Filesystem<br/>~/.claude/skills/<br/>.claude/skills/"
    
    User->>MainAgent: "Generate API documentation"
    
    MainAgent->>MainAgent: Parse request intent
    
    MainAgent->>SkillLoader: Scan available skills
    
    SkillLoader->>SkillFS: Read SKILL.md metadata<br/>(name, description)
    
    SkillFS-->>SkillLoader: skill1: code-review-specialist<br/>skill2: api-documentation-generator<br/>skill3: brand-voice-consistency
    
    SkillLoader->>SkillLoader: Match descriptions against request<br/>"api-documentation-generator":<br/>"Use when...generating OpenAPI specs"
    
    SkillLoader-->>MainAgent: Best match: api-documentation-generator
    
    MainAgent->>SkillLoader: Load full SKILL.md content
    
    SkillLoader->>SkillFS: Read 03-skills/doc-generator/SKILL.md
    
    SkillFS-->>SkillLoader: Instructions, templates, examples
    
    SkillLoader-->>MainAgent: Skill loaded into context
    
    MainAgent->>MainAgent: Execute with skill instructions<br/>Access templates and scripts
    
    MainAgent->>User: Generate comprehensive API docs
```

**Invocation Criteria:**
1. **Description matching**: The `description` field in YAML frontmatter must match request intent
2. **Trigger keywords**: Specific terms in the description help Claude identify relevance
3. **Context awareness**: Claude considers project type, file extensions, and existing context
4. **Progressive disclosure**: Additional files (templates, scripts) loaded only when needed

Sources: [03-skills/README.md:38-55](), [03-skills/README.md:994-1006]()

## Skill File Structure

Skills are structured as directories containing a required `SKILL.md` file plus optional supporting resources.

```mermaid
graph TB
    SkillDir["skill-directory/<br/>(e.g., code-review/)"]
    
    SkillDir --> Required["SKILL.md<br/>(Required)"]
    SkillDir --> Scripts["scripts/<br/>(Optional)"]
    SkillDir --> Templates["templates/<br/>(Optional)"]
    SkillDir --> Reference["reference.md<br/>(Optional)"]
    
    Required --> YAML["YAML Frontmatter<br/>---<br/>name: skill-name<br/>description: when to use<br/>allowed-tools: (optional)<br/>---"]
    Required --> Instructions["Markdown Content<br/>Instructions<br/>Examples<br/>Guidelines"]
    
    Scripts --> Script1["analyze-metrics.py"]
    Scripts --> Script2["compare-complexity.py"]
    
    Templates --> Template1["review-checklist.md"]
    Templates --> Template2["finding-template.md"]
```

**File Locations:**
- Personal skills: `~/.claude/skills/skill-name/SKILL.md`
- Project skills: `.claude/skills/skill-name/SKILL.md`
- Plugin skills: Installed via plugin system

**Example: code-review skill structure**
```
03-skills/code-review/
├── SKILL.md                          # Main skill definition
├── scripts/
│   ├── analyze-metrics.py           # Code metrics analysis
│   └── compare-complexity.py        # Complexity comparison
└── templates/
    ├── review-checklist.md          # Security, performance checklists
    └── finding-template.md          # Issue documentation template
```

Sources: [03-skills/README.md:69-78](), [03-skills/code-review/SKILL.md:1-71](), [03-skills/README.md:177-260]()

## Skill YAML Metadata

The YAML frontmatter in `SKILL.md` controls skill discovery and behavior.

```yaml
---
name: code-review-specialist
description: Comprehensive code review with security, performance, and quality analysis. Use when users ask to review code, analyze code quality, evaluate pull requests, or mention code review, security analysis, or performance optimization.
allowed-tools: Read, Grep, Glob, Bash
---
```

**Required Fields:**
- `name`: Unique identifier (lowercase, hyphens, max 64 chars)
- `description`: What the skill does AND when to use it (max 1024 chars)

**Optional Fields:**
- `allowed-tools`: Restricts tool access (e.g., `Read, Grep, Glob` for read-only)

**Description Best Practices:**
- Include trigger keywords: "Use when users ask to...", "or when users mention..."
- Be specific about capabilities: "security, performance, and quality analysis"
- List concrete use cases: "review code, analyze code quality, evaluate pull requests"

Sources: [03-skills/README.md:81-118](), [03-skills/code-review/SKILL.md:1-4]()

## Example: Code Review Skill

The code-review skill demonstrates comprehensive skill structure with metadata, instructions, scripts, and templates.

**Metadata and Description** [03-skills/code-review/SKILL.md:1-4]():
```yaml
---
name: code-review-specialist
description: Comprehensive code review with security, performance, and quality analysis. Use when users ask to review code, analyze code quality, evaluate pull requests, or mention code review, security analysis, or performance optimization.
---
```

**Skill Structure** [03-skills/code-review/SKILL.md:6-71]():
1. Security Analysis: authentication, data exposure, injection vulnerabilities
2. Performance Review: Big O analysis, memory optimization, caching
3. Code Quality: SOLID principles, design patterns, documentation
4. Maintainability: readability, function size (<50 lines), complexity

**Supporting Scripts:**
- `analyze-metrics.py` [03-skills/README.md:261-297](): Counts functions, classes, line lengths, complexity
- `compare-complexity.py` [03-skills/README.md:299-461](): Calculates cyclomatic/cognitive complexity, maintainability index

**Templates:**
- `review-checklist.md` [03-skills/README.md:463-513](): Security, performance, quality, testing checklists
- `finding-template.md` [03-skills/README.md:515-631](): Structured issue reporting with severity, location, fixes

Sources: [03-skills/code-review/SKILL.md:1-71](), [03-skills/README.md:175-631]()

## Example: Brand Voice Skill

The brand-voice skill demonstrates domain expertise encoding for consistent communication.

**Metadata** [03-skills/brand-voice/SKILL.md:1-4]():
```yaml
---
name: brand-voice-consistency
description: Ensure all communication matches brand voice and tone guidelines. Use when creating marketing copy, customer communications, public-facing content, or when users mention brand voice, tone, or writing style.
---
```

**Content Structure** [03-skills/brand-voice/SKILL.md:6-73]():
- Brand identity: mission, values, tone of voice
- Writing guidelines: Do's (active voice, concrete examples) and Don'ts (jargon, patronizing)
- Vocabulary: Preferred terms vs. terms to avoid
- Examples: Good vs. bad copy with explanations

**Key Guidelines:**
- Tone: Friendly but professional, clear and concise, confident, empathetic
- Preferred: "Claude" (not "the Claude AI"), "streamline" (not "revolutionize")
- Avoid: "cutting-edge", "game-changer", "leverage", "paradigm shift"

Sources: [03-skills/brand-voice/SKILL.md:1-73](), [03-skills/README.md:679-813]()

## Example: API Documentation Generator Skill

The doc-generator skill shows task-specific automation with script integration.

**Metadata** [03-skills/doc-generator/SKILL.md:1-4]():
```yaml
---
name: api-documentation-generator
description: Generate comprehensive, accurate API documentation from source code. Use when creating or updating API documentation, generating OpenAPI specs, or when users mention API docs, endpoints, or documentation.
---
```

**Generates** [03-skills/doc-generator/SKILL.md:8-15]():
- OpenAPI/Swagger specifications
- API endpoint documentation with parameters, responses, examples
- SDK usage examples in multiple languages (cURL, JavaScript, Python)
- Integration guides and error code references

**Supporting Script** [03-skills/README.md:886-942]():
- `generate-docs.py`: Extracts API documentation from Python source using AST parsing
- Identifies functions starting with `get_`, `post_`, etc.
- Extracts docstrings, parameters, return types
- Generates markdown documentation automatically

Sources: [03-skills/doc-generator/SKILL.md:1-77](), [03-skills/README.md:814-942]()

## Subagent Delegation Mechanism

Subagents receive isolated tasks from the main agent and process them independently.

```mermaid
sequenceDiagram
    participant User
    participant MainAgent as "Main Agent<br/>(Full Context)"
    participant Delegator as "Task Analyzer"
    participant SubagentLoader as "Subagent Loader"
    participant Subagent as "Subagent<br/>(Isolated Context)"
    
    User->>MainAgent: "Review this PR for security issues"
    
    MainAgent->>Delegator: Analyze task complexity
    
    Delegator->>Delegator: Task requires:<br/>- Specialized expertise<br/>- Isolated analysis<br/>- Focused scope
    
    Delegator->>SubagentLoader: Select subagent<br/>"secure-reviewer"
    
    SubagentLoader->>SubagentLoader: Load .claude/agents/secure-reviewer.md
    
    SubagentLoader-->>Subagent: Initialize with:<br/>- Custom system prompt<br/>- Tool restrictions (Read-only)<br/>- Task parameters
    
    MainAgent->>Subagent: Delegate: "Review PR #123<br/>for security vulnerabilities"
    
    Subagent->>Subagent: Process in isolated context<br/>No access to main conversation<br/>Cannot modify files (read-only)
    
    Subagent-->>MainAgent: Return findings:<br/>- Vulnerabilities found<br/>- Severity ratings<br/>- Recommendations
    
    MainAgent->>MainAgent: Synthesize results<br/>Integrate with other context
    
    MainAgent->>User: "Security review complete:<br/>3 issues found..."
```

**Delegation Criteria:**
1. **Task complexity**: Requires deep focus or specialized knowledge
2. **Scope isolation**: Benefits from not having access to full conversation
3. **Tool restrictions**: Needs different permission set (e.g., read-only)
4. **Parallel processing**: Multiple subagents can work simultaneously

Sources: [README.md:209-226](), [04-subagents/README.md]() (referenced but not provided)

## Subagent Configuration

Subagents are configured as markdown files with YAML frontmatter in `.claude/agents/`.

```mermaid
graph TB
    AgentFile[".claude/agents/code-reviewer.md"]
    
    AgentFile --> Frontmatter["YAML Frontmatter<br/>---<br/>name: code-reviewer<br/>description: when to delegate<br/>tools: allowed tools<br/>permissions: readonly/unrestricted<br/>model: sonnet/opus/haiku<br/>---"]
    
    AgentFile --> SystemPrompt["System Prompt<br/>Defines agent behavior<br/>Expertise and focus"]
    
    Frontmatter --> Name["name: code-reviewer"]
    Frontmatter --> Desc["description: Comprehensive code<br/>quality analysis"]
    Frontmatter --> Tools["tools: [Read, Grep, Glob]"]
    Frontmatter --> Perms["permissions: readonly"]
    
    SystemPrompt --> Expertise["You are a senior code reviewer...<br/>Focus on: security, performance, quality"]
    SystemPrompt --> Process["Review process steps<br/>Output format requirements"]
```

**Example Subagents:**
- `code-reviewer.md` [README.md:213](): Comprehensive code quality analysis
- `test-engineer.md` [README.md:214](): Test strategy and coverage
- `documentation-writer.md` [README.md:215](): Technical documentation
- `secure-reviewer.md` [README.md:216](): Security-focused review (read-only)
- `implementation-agent.md` [README.md:217](): Full feature implementation

Sources: [README.md:209-226]()

## CLI Agent Configuration

Subagents can be defined programmatically via the `--agents` CLI flag.

```bash
claude --agents '{
  "code-reviewer": {
    "description": "Expert code reviewer. Use proactively after code changes.",
    "prompt": "You are a senior code reviewer. Focus on code quality, security, and best practices.",
    "tools": ["Read", "Grep", "Glob", "Bash"],
    "model": "sonnet"
  },
  "debugger": {
    "description": "Debugging specialist for errors and test failures.",
    "prompt": "You are an expert debugger. Analyze errors, identify root causes, and provide fixes."
  }
}' "review the auth module"
```

**Configuration Fields** [10-cli/README.md:265-285]():
- `description` (required): When to invoke the subagent
- `prompt` (required): System prompt for the subagent
- `tools` (optional): Specific tools available (inherits all if omitted)
- `model` (optional): sonnet, opus, or haiku (uses default if omitted)

Sources: [10-cli/README.md:263-298]()

## Auto-Invocation Flow Comparison

```mermaid
graph TB
    subgraph "Skill Auto-Invocation"
        SkillReq["User Request"]
        SkillMatch["Description Matching"]
        SkillLoad["Load SKILL.md"]
        SkillExec["Execute in Main Context"]
        SkillReq --> SkillMatch
        SkillMatch -->|"Match found"| SkillLoad
        SkillLoad --> SkillExec
    end
    
    subgraph "Subagent Delegation"
        SubReq["User Request"]
        SubAnalyze["Task Analysis"]
        SubSelect["Select Subagent"]
        SubIsolate["Execute in Isolation"]
        SubReturn["Return Results"]
        SubReq --> SubAnalyze
        SubAnalyze -->|"Complex task"| SubSelect
        SubSelect --> SubIsolate
        SubIsolate --> SubReturn
    end
    
    subgraph "Manual Command"
        CmdReq["User types /command"]
        CmdExec["Execute Immediately"]
        CmdReq --> CmdExec
    end
    
    subgraph "Event Hook"
        Event["System Event<br/>(PreToolUse, PostToolUse)"]
        HookExec["Execute Hook Script"]
        Event --> HookExec
    end
```

**Decision Matrix:**

| Scenario | Feature Used | Reason |
|----------|--------------|--------|
| User types `/review` | Slash Command | Explicit invocation by user |
| User says "review this code" | Skill (code-review) | Description matches request |
| Complex security audit needed | Subagent (secure-reviewer) | Task requires isolation, read-only |
| Before file write | Hook (PreToolUse:Write) | Event-triggered validation |
| Load project standards | Memory (CLAUDE.md) | Passive context loading |

Sources: [README.md:54-90](), [LEARNING-ROADMAP.md:23-54]()

## Tool Restriction in Skills

Skills can restrict tool access using the `allowed-tools` field for security and safety.

**Example: Read-Only Skill** [03-skills/README.md:102-118]():
```yaml
---
name: safe-file-reader
description: Read files without making changes. Use when users need read-only file access or want to search files safely.
allowed-tools: Read, Grep, Glob
---
```

**Use Cases:**
- **Read-only skills**: Prevent accidental file modifications during analysis
- **Security-sensitive workflows**: Limit tool access for sensitive operations
- **Limited scope skills**: Restrict to specific tools (e.g., data analysis only)

**Available Tools:**
- `Read`: Read file contents
- `Write`: Create/modify files
- `Edit`: Make targeted edits
- `Bash`: Execute shell commands
- `Grep`: Search file contents
- `Glob`: Find files by pattern
- `LSP`: Language server operations
- `MCP`: Model Context Protocol tools

**Note**: If `allowed-tools` isn't specified, Claude uses all available tools with normal permission prompts.

Sources: [03-skills/README.md:101-118]()

## Configuration Hierarchy

Auto-invoked capabilities follow a three-tier configuration hierarchy.

```mermaid
graph TD
    Global["~/.claude/<br/>(Global User Config)"]
    Project[".claude/<br/>(Project Config)"]
    Local[".claude/*.local<br/>(Local Overrides)"]
    
    Global --> SkillsGlobal["skills/<br/>Personal workflows"]
    Global --> AgentsGlobal["agents/<br/>Personal agents"]
    
    Project --> SkillsProject["skills/<br/>Team skills"]
    Project --> AgentsProject["agents/<br/>Team agents"]
    
    Local -.->|"Overrides"| Project
    
    Project -->|"Higher priority"| Global
    
    SkillsProject & AgentsProject -->|"Shared via Git"| Team["Team Sync"]
    SkillsGlobal & AgentsGlobal -->|"Manual copy"| Personal["Personal Use"]
```

**Priority Order** (highest to lowest):
1. `.claude/*.local` - Local overrides (not committed to Git)
2. `.claude/` - Project-level configuration (team-shared)
3. `~/.claude/` - Global user configuration (personal)

**Use Cases:**
- **Global (`~/.claude/`)**: Personal preferences, experimental skills, individual workflows
- **Project (`.claude/`)**: Team standards, shared capabilities, project-specific agents
- **Local (`.claude/*.local`)**: Testing modifications before committing

Sources: [README.md:506-607](), [03-skills/README.md:59-67]()

## File Discovery and Loading

```mermaid
graph LR
    Start["Claude Code Startup"]
    
    Start --> ScanGlobal["Scan ~/.claude/skills/<br/>~/.claude/agents/"]
    Start --> ScanProject["Scan .claude/skills/<br/>.claude/agents/"]
    
    ScanGlobal --> LoadGlobal["Load metadata<br/>(name, description)"]
    ScanProject --> LoadProject["Load metadata<br/>(name, description)"]
    
    LoadProject -->|"Overrides if same name"| LoadGlobal
    
    LoadGlobal --> Index["Build capability index"]
    LoadProject --> Index
    
    Index --> Ready["Ready for requests"]
    
    Ready --> Request["User request received"]
    Request --> Match["Match descriptions"]
    Match -->|"Skill matched"| LoadFull["Load full SKILL.md<br/>+ templates/scripts"]
    Match -->|"Subagent needed"| Delegate["Initialize subagent<br/>with isolated context"]
```

**Loading Process:**
1. **Startup scan**: Read YAML frontmatter from all skill/agent files
2. **Index building**: Create searchable index of names and descriptions
3. **On-demand loading**: Full content loaded only when skill/agent is invoked
4. **Progressive disclosure**: Templates and scripts loaded if referenced

Sources: [03-skills/README.md:38-55](), [03-skills/README.md:994-1006]()

## Integration with Other Features

Auto-invoked capabilities integrate seamlessly with other Claude Code features.

```mermaid
graph TB
    Memory["Memory (CLAUDE.md)<br/>Project standards<br/>Code conventions"]
    Skills["Skills<br/>Auto-invoked workflows"]
    Subagents["Subagents<br/>Task delegation"]
    MCP["MCP Protocol<br/>External tools"]
    Hooks["Hooks<br/>Event automation"]
    Commands["Slash Commands<br/>Manual shortcuts"]
    
    Memory -.->|"Loaded by"| Skills
    Memory -.->|"Loaded by"| Subagents
    
    Commands -->|"Can invoke"| Skills
    Commands -->|"Can reference"| Memory
    
    Skills -->|"Can use"| MCP
    Subagents -->|"Can use"| MCP
    
    Hooks -->|"Can trigger"| Commands
    Hooks -.->|"Validates output of"| Skills
    
    Skills -->|"May delegate to"| Subagents
    
    style Memory fill:#f9f9f9
    style Skills fill:#e8f4f8
    style Subagents fill:#e8f4f8
```

**Example Integration Workflow** [README.md:614-642]():
1. User: "Generate API documentation for the auth module"
2. Claude loads project memory (CLAUDE.md) for documentation standards
3. Detects documentation request → auto-invokes `api-documentation-generator` skill
4. Skill may delegate to `api-documenter` subagent for specialized formatting
5. Subagent uses MCP to query database schema for endpoint details
6. Hook (PostToolUse:Write) validates generated documentation format
7. Results synthesized and returned to user

Sources: [README.md:611-659](), [03-skills/README.md:1009-1030]()

## Use Case: Code Review Workflow

Complete code review using auto-invoked capabilities with other features.

```mermaid
sequenceDiagram
    participant User
    participant Memory as "Memory<br/>CLAUDE.md"
    participant Main as "Main Agent"
    participant Skill as "code-review<br/>Skill"
    participant Subagent as "secure-reviewer<br/>Subagent"
    participant Hook as "PostToolUse<br/>Hook"
    
    User->>Main: "Review PR #456"
    
    Main->>Memory: Load project standards
    Memory-->>Main: Coding guidelines loaded
    
    Main->>Main: Match request to capabilities
    Main->>Skill: Auto-invoke code-review skill
    
    Skill->>Skill: Load SKILL.md<br/>Load review-checklist.md<br/>Run analyze-metrics.py
    
    Skill->>Main: Security issues detected
    
    Main->>Subagent: Delegate security deep-dive
    
    Subagent->>Subagent: Isolated security audit<br/>(read-only mode)
    
    Subagent-->>Main: Vulnerabilities identified
    
    Main->>Main: Write review report
    
    Main->>Hook: PostToolUse:Write triggered
    Hook->>Hook: Validate report format
    Hook-->>Main: Validation passed
    
    Main->>User: Comprehensive review:<br/>- Quality: 3.5/5<br/>- 2 security issues<br/>- 3 performance improvements
```

**Automatic Activations in This Workflow:**
1. Memory auto-loads coding standards
2. Skill auto-invokes based on "review" keyword
3. Subagent auto-delegates for security focus
4. Hook auto-triggers on file write

Sources: [README.md:614-627](), [03-skills/README.md:633-677]()

## Use Case: Documentation Generation

Automated documentation workflow demonstrating skill and subagent coordination.

```mermaid
sequenceDiagram
    participant User
    participant Main as "Main Agent"
    participant MemProject as "Memory<br/>Project CLAUDE.md"
    participant MemAPI as "Memory<br/>api/ CLAUDE.md"
    participant Skill as "api-documentation-generator<br/>Skill"
    participant Script as "generate-docs.py<br/>Script"
    participant Subagent as "documentation-writer<br/>Subagent"
    
    User->>Main: "Generate API docs for auth module"
    
    Main->>MemProject: Load project memory
    MemProject-->>Main: Documentation standards
    
    Main->>MemAPI: Load api/ directory memory
    MemAPI-->>Main: API-specific guidelines
    
    Main->>Main: Match: "API docs" + "documentation"
    
    Main->>Skill: Auto-invoke api-documentation-generator
    
    Skill->>Script: Run generate-docs.py on auth files
    Script-->>Skill: Extracted endpoints, parameters, types
    
    Skill->>Main: Raw documentation data
    
    Main->>Subagent: Delegate formatting to documentation-writer
    
    Subagent->>Subagent: Apply doc standards<br/>Generate examples<br/>Create OpenAPI spec
    
    Subagent-->>Main: Formatted documentation
    
    Main->>User: Complete API docs:<br/>- 12 endpoints documented<br/>- Examples in 3 languages<br/>- OpenAPI 3.0 spec generated
```

**Auto-Invocations:**
1. Project and directory memory auto-load
2. Skill matches "API docs" description
3. Script executes automatically as part of skill
4. Subagent delegates formatting task

Sources: [README.md:629-642](), [03-skills/doc-generator/SKILL.md:1-77]()

## Testing Auto-Invoked Capabilities

```mermaid
graph TD
    Create["Create Skill or Subagent"]
    
    Create --> WriteDesc["Write specific description<br/>with trigger keywords"]
    
    WriteDesc --> Install["Install:<br/>cp to ~/.claude/skills/ or<br/>.claude/agents/"]
    
    Install --> Restart["Restart Claude Code<br/>(changes take effect)"]
    
    Restart --> Test1["Test 1: Direct match<br/>'Review this code'"]
    Test1 --> Check1{"Invoked?"}
    
    Check1 -->|No| Debug1["Debug:<br/>- Check description keywords<br/>- Verify file location<br/>- Check YAML syntax"]
    
    Check1 -->|Yes| Test2["Test 2: Indirect match<br/>'Check code quality'"]
    Test2 --> Check2{"Invoked?"}
    
    Check2 -->|No| Refine["Refine description<br/>Add more trigger terms"]
    
    Check2 -->|Yes| Test3["Test 3: Edge case<br/>'Analyze this module'"]
    Test3 --> Check3{"Invoked correctly?"}
    
    Check3 -->|No| Adjust["Adjust specificity<br/>Avoid overlapping with<br/>other capabilities"]
    
    Check3 -->|Yes| Done["Testing complete<br/>Ready for team use"]
    
    Debug1 --> WriteDesc
    Refine --> WriteDesc
    Adjust --> WriteDesc
```

**Testing Checklist:**
- [ ] Description includes primary trigger keywords
- [ ] Description includes "Use when..." phrase
- [ ] YAML frontmatter is valid (run `cat SKILL.md | head -n 10`)
- [ ] File is in correct location (`~/.claude/skills/` or `.claude/skills/`)
- [ ] Claude Code restarted after installation
- [ ] Test with direct match: exact capability name
- [ ] Test with indirect match: synonyms and related terms
- [ ] Test with edge cases: boundary conditions
- [ ] Verify no conflicts with other skills/subagents

Sources: [03-skills/README.md:140-172](), [03-skills/README.md:1089-1170]()

## Troubleshooting Guide

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Skill not invoked** | Claude doesn't use skill even when relevant | Add more specific trigger keywords to description; verify "Use when users ask to..." phrase [03-skills/README.md:1101-1110]() |
| **File not found** | Error loading skill/subagent | Check path: `ls ~/.claude/skills/name/SKILL.md` or `.claude/agents/name.md`; verify directory name matches [03-skills/README.md:1126-1137]() |
| **YAML errors** | Skill doesn't load | Verify `---` on line 1 and before content; check indentation (spaces only, no tabs); validate YAML syntax [03-skills/README.md:1114-1125]() |
| **Skills conflict** | Wrong skill invoked | Use distinct trigger terms in descriptions; make descriptions more specific [03-skills/README.md:1156-1165]() |
| **Scripts not running** | Permission denied errors | Run `chmod +x scripts/*.py`; use forward slashes in paths [03-skills/README.md:1139-1148]() |
| **Changes not applied** | Modified skill not working | Restart Claude Code (changes take effect on startup) [03-skills/README.md:150-160]() |
| **Subagent not delegating** | Task not passed to subagent | Check agent description matches task type; verify task complexity warrants delegation [README.md:697-702]() |

Sources: [03-skills/README.md:1089-1180](), [README.md:683-702]()

## Performance Considerations

```mermaid
graph TB
    Startup["Claude Code Startup"]
    
    Startup --> QuickLoad["Quick Load Phase<br/>~100ms per skill"]
    
    QuickLoad --> Metadata["Load only metadata:<br/>- name<br/>- description<br/>- allowed-tools"]
    
    Metadata --> Index["Build searchable index<br/>Memory: ~1KB per skill"]
    
    Index --> Ready["Ready state<br/>Minimal memory footprint"]
    
    Ready --> Request["User request"]
    
    Request --> Match["Fast matching<br/>Description comparison<br/>~10ms"]
    
    Match -->|"Match found"| FullLoad["Full Load Phase<br/>~200ms"]
    
    FullLoad --> Content["Load complete SKILL.md<br/>+ referenced files<br/>Memory: ~10-100KB"]
    
    Content --> Execute["Execute with full context"]
```

**Optimization Strategies:**
1. **Progressive disclosure**: Only load full content when skill is invoked
2. **Lazy loading**: Templates and scripts loaded only if referenced
3. **Index caching**: Metadata indexed once at startup
4. **Description optimization**: Keep descriptions under 1024 chars for faster matching

**Typical Performance:**
- Startup overhead: 100ms per installed skill/agent
- Request matching: 10-20ms across all capabilities
- Full load time: 200-500ms including templates/scripts
- Memory footprint: 1KB (metadata) + 10-100KB (full content when invoked)

Sources: [03-skills/README.md:38-55](), [03-skills/README.md:987-991]()

## Best Practices

**Skill Design:**
- **Focused scope**: One skill = one capability [03-skills/README.md:1038-1041]()
- **Specific descriptions**: Include trigger keywords and "Use when..." phrases [03-skills/README.md:1034-1046]()
- **Comprehensive examples**: Show concrete usage patterns [03-skills/README.md:1054-1057]()
- **Version tracking**: Document skill evolution with version history [03-skills/README.md:1073-1085]()
- **Tool restrictions**: Use `allowed-tools` for security-sensitive operations [03-skills/README.md:112-116]()

**Subagent Design:**
- **Clear delegation criteria**: Specify exactly when to delegate in description
- **Isolated context**: Ensure subagent doesn't need full conversation history
- **Tool restrictions**: Limit tools to minimum required (e.g., read-only for audits)
- **Focused expertise**: Each subagent should have one specialized role

**Organization:**
- **Project vs Personal**: Team skills in `.claude/`, personal in `~/.claude/` [03-skills/README.md:59-67]()
- **Git management**: Commit project skills to version control [03-skills/README.md:1167-1171]()
- **Documentation**: Include README in skill directories explaining usage
- **Naming conventions**: Use descriptive, hyphenated names (e.g., `code-review-specialist`)

Sources: [03-skills/README.md:1033-1085](), [README.md:663-680]()

## Comparison with Other Features

| Feature | Invocation | Persistence | Context | Best For |
|---------|-----------|-------------|---------|----------|
| **Skills** | Auto (description match) | Filesystem | Shared with main agent | Domain expertise, workflows |
| **Subagents** | Auto (task delegation) | Isolated context | Independent processing | Complex tasks, isolation |
| **Slash Commands** | Manual (`/command`) | Session only | Shared with main agent | Quick shortcuts |
| **Memory (CLAUDE.md)** | Auto-loaded | Cross-session | Passive context | Long-term standards |
| **MCP Protocol** | Auto-queried | Real-time | External systems | Live data access |
| **Hooks** | Event-triggered | Configured | External scripts | Validation, automation |

**Decision Tree:**

```mermaid
graph TD
    Question["Need automation?"]
    
    Question -->|No| Manual["Use Slash Command<br/>User types /command"]
    
    Question -->|Yes| AutoType["What triggers it?"]
    
    AutoType -->|"User request content"| Capability["Need isolation?"]
    AutoType -->|"System event"| Hook["Use Hook<br/>PreToolUse, PostToolUse"]
    AutoType -->|"Session start"| Memory["Use Memory<br/>CLAUDE.md files"]
    
    Capability -->|No| Skill["Use Skill<br/>Same context as main agent"]
    Capability -->|Yes| Subagent["Use Subagent<br/>Isolated processing"]
    
    Skill -->|"Need external data?"| SkillMCP["Skill + MCP<br/>Combined capability"]
    Subagent -->|"Need external data?"| SubMCP["Subagent + MCP<br/>Combined capability"]
```

Sources: [README.md:54-71](), [LEARNING-ROADMAP.md:23-54]()

## Summary

Auto-invoked capabilities provide autonomous execution in Claude Code through two complementary mechanisms:

**Skills** [03-skills/README.md:1-18]():
- Reusable capabilities activated by description matching
- Execute in main agent context with full conversation access
- Package domain expertise, templates, and scripts
- Examples: code review, brand voice, API documentation

**Subagents** [README.md:209-226]():
- Specialized assistants for task delegation
- Execute in isolated contexts with independent processing
- Configurable tools and permissions per agent
- Examples: security auditor, test engineer, documentation writer

Both systems enable zero-touch automation while maintaining user control through transparent operation and configurable activation criteria. They integrate seamlessly with Memory, MCP, Hooks, and other Claude Code features to create comprehensive workflows.

For detailed implementation guides, see [Skills System](#5.1) and [Subagents](#5.2).

Sources: [README.md:183-226](), [03-skills/README.md:1-67](), [LEARNING-ROADMAP.md:59-72]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-skills/README.md](03-skills/README.md)
- [03-skills/brand-voice/SKILL.md](03-skills/brand-voice/SKILL.md)
- [03-skills/code-review/SKILL.md](03-skills/code-review/SKILL.md)
- [03-skills/code-review/scripts/analyze-metrics.py](03-skills/code-review/scripts/analyze-metrics.py)
- [03-skills/code-review/scripts/compare-complexity.py](03-skills/code-review/scripts/compare-complexity.py)
- [03-skills/doc-generator/SKILL.md](03-skills/doc-generator/SKILL.md)
- [03-skills/doc-generator/generate-docs.py](03-skills/doc-generator/generate-docs.py)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



The Skills System provides autonomous, context-based invocation of packaged capabilities through the `SKILL.md` file format. Skills extend Claude's functionality with domain expertise, scripts, and templates that Claude automatically detects and uses based on natural language matching of skill descriptions to user requests.

For user-invoked shortcuts, see [Slash Commands](#3.1). For specialized AI assistants with isolated contexts, see [Subagents](#5.2).

## Core Architecture

### SKILL.md File Format

Every skill is defined by a `SKILL.md` file containing YAML frontmatter followed by markdown instructions.

**Structure:**

```yaml
---
name: skill-identifier
description: When to use this skill and what it does
allowed-tools: Tool1, Tool2  # optional
---

# Skill Instructions

Markdown content with instructions, examples, and guidance for Claude.
```

**Required Fields:**

| Field | Constraint | Purpose |
|-------|-----------|---------|
| `name` | lowercase, hyphens, numbers only; max 64 chars | Unique identifier for the skill |
| `description` | max 1024 chars | Matching trigger for auto-invocation; must describe both capability and usage scenarios |

**Optional Fields:**

| Field | Purpose | Example |
|-------|---------|---------|
| `allowed-tools` | Restricts tool access | `"Read, Grep, Glob"` for read-only operations |

Sources: [03-skills/README.md:81-110](), [03-skills/code-review/SKILL.md:1-4]()

### Directory Structure

```
skill-name/
├── SKILL.md              # Required: metadata + instructions
├── reference.md          # Optional: additional documentation
├── scripts/              # Optional: executable scripts
│   ├── helper.py
│   └── analyze.sh
└── templates/            # Optional: reusable templates
    ├── output-format.md
    └── checklist.txt
```

Skills are discovered at two locations:

| Location | Scope | Sharing | Use Case |
|----------|-------|---------|----------|
| `~/.claude/skills/` | Personal | No | Individual workflows, experimental skills |
| `.claude/skills/` | Project | Yes (via Git) | Team standards, shared capabilities |

Sources: [03-skills/README.md:69-79](), [03-skills/README.md:59-66]()

## Auto-Invocation Mechanism

### Skill Discovery Flow

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant SkillScanner["Skill Scanner"]
    participant SkillLoader["Skill Loader"]
    participant SkillDB["Skill Metadata"]
    
    User->>Claude: "Review this code for security issues"
    Claude->>SkillScanner: Scan for relevant skills
    SkillScanner->>SkillDB: Load all SKILL.md metadata
    SkillDB-->>SkillScanner: Return name + description pairs
    SkillScanner->>SkillScanner: Match user request keywords<br/>against descriptions
    SkillScanner-->>Claude: Found "code-review-specialist"
    Claude->>SkillLoader: Load SKILL.md content
    SkillLoader-->>Claude: Return full instructions
    Claude->>Claude: Execute skill instructions
    Claude-->>User: Provide review results
```

**Matching Logic:**
- Claude scans all available skills at session start
- User request is semantically matched against skill `description` fields
- Best matching skill is loaded and instructions are applied
- Skills with specific trigger terms (e.g., "PDF files", "security analysis") are more discoverable

Sources: [03-skills/README.md:40-55](), [03-skills/README.md:992-1006]()

### Description Design for Discoverability

#### Code-Review Skill Example

```yaml
---
name: code-review-specialist
description: Comprehensive code review with security, performance, and quality analysis. Use when users ask to review code, analyze code quality, evaluate pull requests, or mention code review, security analysis, or performance optimization.
---
```

**Trigger Terms:** "review code", "code quality", "pull requests", "code review", "security analysis", "performance optimization"

**Why This Works:**
- Describes **what** the skill does (comprehensive code review)
- Lists **when** to use it (explicit scenarios)
- Includes **keywords** users naturally say ("review", "PR", "security")

Sources: [03-skills/code-review/SKILL.md:1-4](), [03-skills/README.md:194-196]()

#### Brand-Voice Skill Example

```yaml
---
name: brand-voice-consistency
description: Ensure all communication matches brand voice and tone guidelines. Use when creating marketing copy, customer communications, public-facing content, or when users mention brand voice, tone, or writing style.
---
```

**Trigger Terms:** "marketing copy", "customer communications", "public-facing content", "brand voice", "tone", "writing style"

Sources: [03-skills/brand-voice/SKILL.md:1-4]()

### Comparison: Skills vs Other Features

```mermaid
graph TB
    UserRequest["User Request"]
    
    SlashCmd["Slash Command<br/>slash-commands/*.md"]
    Skills["Skills<br/>~/.claude/skills/*/SKILL.md"]
    Subagents["Subagents<br/>.claude/agents/*.md"]
    Memory["Memory<br/>CLAUDE.md"]
    
    UserRequest -->|"Manual: /command"| SlashCmd
    UserRequest -->|"Auto: keyword match<br/>on description field"| Skills
    UserRequest -->|"Auto: task delegation<br/>by main agent"| Subagents
    UserRequest -->|"Auto: always loaded"| Memory
    
    SlashCmd -->|"Single execution"| Result["Result"]
    Skills -->|"Apply instructions<br/>+ run scripts"| Result
    Subagents -->|"Isolated context<br/>processing"| Result
    Memory -->|"Context only"| Claude["Claude<br/>uses context"]
    Claude --> Result
```

| Feature | Invocation | Files | Persistence | Best For |
|---------|-----------|-------|-------------|----------|
| Slash Commands | User types `/name` | `commands/*.md` | Session only | Quick shortcuts |
| Skills | Auto-matched on description | `skills/*/SKILL.md` | Filesystem | Automated workflows |
| Subagents | Auto-delegated by main agent | `agents/*.md` | Isolated per task | Complex task distribution |
| Memory | Always loaded | `CLAUDE.md` | Cross-session | Long-term context |

Sources: [03-skills/README.md:1009-1030](), [README.md:58-71]()

## Skill Metadata and Tool Restrictions

### Tool Access Control with allowed-tools

Restrict which tools Claude can use within a skill's context:

```yaml
---
name: safe-file-reader
description: Read files without making changes. Use when users need read-only file access or want to search files safely.
allowed-tools: Read, Grep, Glob
---
```

**Available Tools:**
- `Read` - Read file contents
- `Write` - Write/modify files
- `Edit` - Edit file sections
- `Bash` - Execute shell commands
- `Grep` - Search file contents
- `Glob` - Pattern-based file listing

**Use Cases:**
- Security-sensitive workflows: Prevent file modification during audits
- Read-only skills: Code analysis, documentation generation
- Limited scope: Data analysis without system changes

Sources: [03-skills/README.md:101-117]()

## Example Skills Analysis

### Code Review Skill

**Location:** `03-skills/code-review/`

**Files:**
```
code-review/
├── SKILL.md                          # Main instructions
├── scripts/
│   ├── analyze-metrics.py            # Code metrics calculation
│   └── compare-complexity.py         # Complexity comparison
└── templates/
    ├── review-checklist.md           # Security/performance/quality checklists
    └── finding-template.md           # Issue documentation template
```

**Key Components:**

| Component | Lines | Purpose |
|-----------|-------|---------|
| SKILL.md | [03-skills/code-review/SKILL.md:1-71]() | Defines 4 review categories: Security, Performance, Quality, Maintainability |
| analyze-metrics.py | [03-skills/code-review/scripts/analyze-metrics.py:1-36]() | Counts functions, classes, complexity score using regex patterns |
| compare-complexity.py | [03-skills/code-review/scripts/compare-complexity.py:1-175]() | Calculates cyclomatic complexity, cognitive complexity, maintainability index |

**Python Functions:**

```python
# From analyze-metrics.py
def analyze_code_metrics(code)
    # Returns: functions count, classes count, avg_line_length, complexity_score

# From compare-complexity.py
class ComplexityAnalyzer:
    def calculate_cyclomatic_complexity() -> int
    def calculate_cognitive_complexity() -> int
    def calculate_maintainability_index() -> float
    def get_complexity_report() -> dict
```

**Invocation Pattern:**
- User says: "review this code" OR "analyze code quality" OR "evaluate pull request"
- Claude loads [03-skills/code-review/SKILL.md]()
- Applies review template with 4 categories
- Optionally executes Python scripts for metrics
- Returns structured findings with severity levels

Sources: [03-skills/code-review/SKILL.md:1-71](), [03-skills/code-review/scripts/analyze-metrics.py:1-36](), [03-skills/code-review/scripts/compare-complexity.py:1-175]()

### API Documentation Generator Skill

**Location:** `03-skills/doc-generator/`

**Files:**
```
doc-generator/
├── SKILL.md              # Documentation structure and format
└── generate-docs.py      # AST-based endpoint extraction
```

**Python Implementation:**

```python
# From generate-docs.py
class APIDocExtractor(ast.NodeVisitor):
    def visit_FunctionDef(node):
        # Extracts functions starting with get_ or post_
        # Captures: name, docstring, params, return type

def generate_markdown_docs(endpoints: list[dict]) -> str:
    # Generates markdown with ## headers for each endpoint
```

**Auto-Invocation Triggers:**
- "create API documentation"
- "update API documentation" 
- "generating OpenAPI specs"
- "API docs"
- "endpoints"
- "documentation"

**Output Format:** [03-skills/doc-generator/SKILL.md:19-76]()
- Endpoint method + path
- Parameters table (name, type, required, description)
- Response examples (200 Success, 404 Not Found)
- Multi-language code examples (cURL, JavaScript, Python)

Sources: [03-skills/doc-generator/SKILL.md:1-77](), [03-skills/doc-generator/generate-docs.py:1-56]()

### Brand Voice Consistency Skill

**Location:** `03-skills/brand-voice/`

**Metadata:**
```yaml
---
name: brand-voice-consistency
description: Ensure all communication matches brand voice and tone guidelines. Use when creating marketing copy, customer communications, public-facing content, or when users mention brand voice, tone, or writing style.
---
```

**Content Structure:** [03-skills/brand-voice/SKILL.md:1-73]()
- Brand Identity: Mission, Values, Tone of Voice
- Writing Guidelines: Do's and Don'ts
- Vocabulary: Preferred vs. Avoid terms
- Examples: Good vs. Bad with explanations

**Trigger Scenarios:**
- Creating marketing copy
- Customer communications
- Public-facing content
- Mentions of "brand voice", "tone", "writing style"

Sources: [03-skills/brand-voice/SKILL.md:1-73]()

## Skill Loading and Execution Pipeline

```mermaid
graph TD
    SessionStart["Session Start"]
    ScanPersonal["Scan ~/.claude/skills/*/SKILL.md"]
    ScanProject["Scan .claude/skills/*/SKILL.md"]
    ParseYAML["Parse YAML frontmatter"]
    BuildIndex["Build skill index:<br/>{name: description}"]
    
    UserQuery["User Query"]
    SemanticMatch["Semantic matching:<br/>query terms vs descriptions"]
    SelectSkill["Select best match skill"]
    LoadFull["Load full SKILL.md content"]
    ApplyInstructions["Apply instructions to context"]
    ExecuteScripts["Execute scripts/ if needed"]
    UseTemplates["Use templates/ for output"]
    Response["Response to user"]
    
    SessionStart --> ScanPersonal
    SessionStart --> ScanProject
    ScanPersonal --> ParseYAML
    ScanProject --> ParseYAML
    ParseYAML --> BuildIndex
    
    BuildIndex --> UserQuery
    UserQuery --> SemanticMatch
    SemanticMatch --> SelectSkill
    SelectSkill --> LoadFull
    LoadFull --> ApplyInstructions
    ApplyInstructions --> ExecuteScripts
    ExecuteScripts --> UseTemplates
    UseTemplates --> Response
```

**Performance Optimization:**
- Skills are indexed at session start (YAML metadata only)
- Full `SKILL.md` content loaded only when skill is invoked
- Scripts executed on-demand via `Bash` tool
- Templates referenced by file path in instructions

Sources: [03-skills/README.md:40-55](), [03-skills/README.md:959-990]()

## Creating Custom Skills

### Minimal Skill Example

```yaml
---
name: typescript-linter
description: Check TypeScript code for type errors and style issues. Use when users mention TypeScript, type checking, linting, or .ts files.
---

# TypeScript Linter Skill

## Process

1. Identify all `.ts` and `.tsx` files
2. Run `tsc --noEmit` to check types
3. Run `eslint` for style issues
4. Report findings with severity levels

## Output Format

### Type Errors
- **File:** path/to/file.ts
- **Line:** 42
- **Error:** Type 'string' is not assignable to type 'number'
- **Fix:** Update type annotation or value

### Style Issues
- Use consistent formatting
- Follow ESLint rules from .eslintrc
```

**Location:** `.claude/skills/typescript-linter/SKILL.md`

**Requirements Met:**
- ✅ `name`: lowercase with hyphens, under 64 chars
- ✅ `description`: describes capability AND trigger scenarios, under 1024 chars
- ✅ Instructions in markdown body
- ✅ Clear process steps
- ✅ Output format specification

Sources: [03-skills/README.md:82-95]()

### Advanced Skill with Scripts and Templates

```
custom-skill/
├── SKILL.md
├── reference.md              # Extended documentation
├── scripts/
│   ├── process.py           # Main processing script
│   └── validate.sh          # Validation script
└── templates/
    ├── report-template.md   # Output format
    └── checklist.txt        # Quality checklist
```

**Referencing Files in SKILL.md:**

```markdown
---
name: custom-skill
description: ...
---

# Custom Skill

## Process

1. Run validation: `bash scripts/validate.sh`
2. Process data: `python scripts/process.py input.txt`
3. Use template from [templates/report-template.md](templates/report-template.md)

For detailed API, see [reference.md](reference.md).
```

**Progressive Disclosure:**
- Claude reads `SKILL.md` first
- Loads `reference.md`, scripts, templates only when referenced
- Manages context size efficiently

Sources: [03-skills/README.md:944-990]()

## Skill Management Operations

### Installing Skills

**Personal Skills:**
```bash
# Install to ~/.claude/skills/
cp -r custom-skill ~/.claude/skills/

# Verify installation
ls ~/.claude/skills/custom-skill/SKILL.md
```

**Project Skills (Team Sharing):**
```bash
# Install to .claude/skills/
cp -r custom-skill /path/to/project/.claude/skills/

# Commit to Git for team
cd /path/to/project
git add .claude/skills/custom-skill/
git commit -m "Add custom skill for team"
git push
```

Sources: [03-skills/README.md:193-200]()

### Viewing Available Skills

**Via Claude:**
```
User: What Skills are available?
Claude: [Lists all skills from ~/.claude/skills/ and .claude/skills/]
```

**Via Filesystem:**
```bash
# List personal skills
ls ~/.claude/skills/

# List project skills
ls .claude/skills/

# View specific skill
cat ~/.claude/skills/code-review/SKILL.md
```

Sources: [03-skills/README.md:122-139]()

### Updating Skills

```bash
# Edit skill file
code ~/.claude/skills/my-skill/SKILL.md

# Changes take effect on next Claude Code restart
# If Claude is already running, restart the session
```

**Important:** Skill changes require restarting Claude Code to reload the skill index.

Sources: [03-skills/README.md:149-161]()

### Removing Skills

```bash
# Remove personal skill
rm -rf ~/.claude/skills/my-skill

# Remove project skill
rm -rf .claude/skills/my-skill
git commit -m "Remove unused skill"
```

Sources: [03-skills/README.md:163-171]()

## Best Practices

### Description Design

| Guideline | Bad Example | Good Example |
|-----------|-------------|--------------|
| Include trigger terms | "Helps with documents" | "Extract text and tables from PDF files. Use when working with PDF files or when the user mentions PDFs, forms, or document extraction." |
| Specify capability | "Data processing" | "Analyze Excel spreadsheets, generate pivot tables, create charts. Use when working with Excel files, spreadsheets, or .xlsx files." |
| List scenarios | "Code improvement" | "Refactor code for better maintainability. Use when users mention refactoring, code smells, or want to improve code structure." |
| Be specific, not broad | "General purpose tool" | "Generate TypeScript type definitions from JSON schemas. Use when converting JSON Schema to TypeScript types." |

Sources: [03-skills/README.md:1033-1046]()

### Skill Scope

**One Skill = One Capability:**

✅ **Good (Focused):**
- `pdf-form-filler` - Fill PDF forms
- `pdf-text-extractor` - Extract text from PDFs
- `pdf-merger` - Merge multiple PDFs

❌ **Bad (Too Broad):**
- `document-processor` - Handles all document operations

**Reasoning:** Focused skills are easier to match, maintain, and debug.

Sources: [03-skills/README.md:1038-1042]()

### Version Tracking

```markdown
---
name: my-skill
description: ...
---

# My Skill

## Version History
- v2.0.0 (2025-01-15): Breaking changes - new output format
- v1.1.0 (2025-01-01): Added chart generation feature
- v1.0.0 (2024-12-01): Initial release
```

**Benefits:**
- Team understands skill evolution
- Identifies breaking changes
- Aids troubleshooting

Sources: [03-skills/README.md:1073-1085]()

## Troubleshooting

### Skill Not Auto-Invoked

**Problem:** Claude doesn't use the skill despite relevant request.

**Solutions:**

1. **Make description more specific:**
```yaml
# Before (too vague)
description: Helps with data

# After (specific with triggers)
description: Analyze Excel spreadsheets, generate pivot tables, create charts. Use when working with Excel files, spreadsheets, or .xlsx files.
```

2. **Verify YAML frontmatter:**
```bash
# Check first 10 lines
cat SKILL.md | head -n 10

# Ensure:
# - Opening --- on line 1
# - Closing --- before markdown content
# - Valid YAML (no tabs, correct indentation)
```

3. **Check file location:**
```bash
# Personal: ~/.claude/skills/skill-name/SKILL.md
ls ~/.claude/skills/*/SKILL.md

# Project: .claude/skills/skill-name/SKILL.md
ls .claude/skills/*/SKILL.md
```

Sources: [03-skills/README.md:1099-1136]()

### YAML Syntax Errors

**Common Issues:**

| Error | Cause | Fix |
|-------|-------|-----|
| Parser error | Tabs instead of spaces | Use spaces for indentation |
| Invalid format | Missing closing `---` | Add `---` after frontmatter |
| Special characters | Unescaped quotes | Escape with `\` or use different quotes |

**Validation:**
```bash
# Test YAML parsing
python3 -c "import yaml; yaml.safe_load(open('SKILL.md').read().split('---')[1])"
```

Sources: [03-skills/README.md:1114-1126]()

### Script Execution Failures

**Problem:** Scripts in `scripts/` directory fail to execute.

**Solutions:**

1. **Set executable permissions:**
```bash
chmod +x .claude/skills/my-skill/scripts/*.py
chmod +x .claude/skills/my-skill/scripts/*.sh
```

2. **Use forward slashes in paths:**
```markdown
# Correct
Run: `python scripts/helper.py`

# Incorrect (Windows-style)
Run: `python scripts\helper.py`
```

3. **Check dependencies:**
```bash
# Claude will prompt for permission to install
# Or pre-install:
pip install required-package
```

Sources: [03-skills/README.md:1138-1153]()

### Multiple Skills Conflict

**Problem:** Multiple skills match the same query.

**Solution:** Use distinct trigger terms in descriptions.

```yaml
# Skill 1 - Sales analysis
---
name: sales-analyzer
description: Analyze sales data in Excel files and CRM exports. Use for sales reports, pipeline analysis, and revenue tracking.
---

# Skill 2 - System logs
---
name: log-analyzer
description: Analyze log files and system metrics data. Use for performance monitoring, debugging, and system diagnostics.
---
```

**Key:** Different domains have different vocabulary - use domain-specific terms.

Sources: [03-skills/README.md:1155-1165]()

## Relationship to Other Systems

```mermaid
graph TB
    User["User Request"]
    CLI["CLI<br/>claude command"]
    Memory["Memory System<br/>CLAUDE.md files"]
    Skills["Skills System<br/>SKILL.md files"]
    Subagents["Subagents<br/>agents/*.md"]
    MCP["MCP Protocol<br/>External tools"]
    Hooks["Hooks System<br/>Event triggers"]
    
    User -->|"Interactive/Print mode"| CLI
    CLI -->|"Load at session start"| Memory
    CLI -->|"Index skills"| Skills
    CLI -->|"Load agent configs"| Subagents
    CLI -->|"Connect MCP servers"| MCP
    CLI -->|"Register hooks"| Hooks
    
    Skills -->|"Can invoke"| Subagents
    Skills -->|"Can use"| MCP
    Skills -->|"Execution triggers"| Hooks
    Skills -->|"Read context from"| Memory
    
    Memory -.->|"Provides context to"| Skills
    Hooks -.->|"Can validate"| Skills
```

**Integration Points:**

| System | Relationship | Example |
|--------|-------------|---------|
| CLI [10-cli/](#2.1) | Skills indexed at session start | `claude` loads all `SKILL.md` metadata |
| Memory [02-memory/](#4.1) | Skills read from memory context | Code standards inform review skill |
| Subagents [04-subagents/](#5.2) | Skills can delegate to subagents | Review skill delegates to security-reviewer |
| MCP [05-mcp/](#6.1) | Skills can query external data | Doc generator fetches from API |
| Hooks [06-hooks/](#6.2) | Skill execution triggers hooks | PostToolUse:Write after doc generation |

Sources: [README.md:58-71](), [LEARNING-ROADMAP.md:59-71]()

---

# Page: Subagents

# Subagents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-subagents/README.md](04-subagents/README.md)
- [04-subagents/code-reviewer.md](04-subagents/code-reviewer.md)
- [04-subagents/data-scientist.md](04-subagents/data-scientist.md)
- [04-subagents/debugger.md](04-subagents/debugger.md)
- [04-subagents/documentation-writer.md](04-subagents/documentation-writer.md)
- [04-subagents/implementation-agent.md](04-subagents/implementation-agent.md)
- [04-subagents/secure-reviewer.md](04-subagents/secure-reviewer.md)
- [04-subagents/test-engineer.md](04-subagents/test-engineer.md)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the subagent system in Claude Code, which enables task delegation to specialized AI assistants with isolated context windows. Subagents are autonomous agents configured via YAML files in `.claude/agents/` that the main agent can delegate specific tasks to, each operating with their own system prompt, tool permissions, and clean context window.

For user-invoked shortcuts without isolated contexts, see [Slash Commands](#3.1). For auto-invoked capabilities without separate context windows, see [Skills](#5.1). For bundling subagents with other features, see [Plugins](#7).

Sources: [README.md:22](), [04-subagents/README.md:1-40]()

---

## Core Concepts

A subagent is a specialized AI assistant that operates independently from the main Claude conversation. Each subagent is defined by:

| Component | Description | Example |
|-----------|-------------|---------|
| **Name** | Unique identifier (lowercase with hyphens) | `code-reviewer`, `test-engineer` |
| **Description** | Natural language explanation of when to invoke | "Expert code review specialist. Use PROACTIVELY after writing or modifying code" |
| **System Prompt** | Custom instructions defining behavior and expertise | Code review checklist, priorities, output format |
| **Tool Access** | Specific tools the subagent can use | `Read, Grep, Glob, Bash` |
| **Context Window** | Isolated from main conversation | Fresh slate for each invocation |

**Key Distinction**: Unlike slash commands (which execute in the main context) or skills (which augment the main agent), subagents have completely separate context windows and can be given restricted tool access.

Sources: [04-subagents/README.md:29-39](), [04-subagents/README.md:73-91]()

---

## Architecture & Context Isolation

### Delegation Flow

```mermaid
sequenceDiagram
    participant User
    participant MainAgent as "Main Agent"
    participant SubagentFile as ".claude/agents/code-reviewer.md"
    participant Subagent as "Code Reviewer Subagent"
    participant IsolatedContext as "Isolated Context Window"
    
    User->>MainAgent: "Review the auth changes"
    MainAgent->>MainAgent: "Analyzes task, matches description"
    MainAgent->>SubagentFile: "Load configuration"
    SubagentFile-->>MainAgent: "YAML frontmatter + system prompt"
    MainAgent->>Subagent: "Delegate: Review auth module"
    Subagent->>IsolatedContext: "Initialize clean context"
    IsolatedContext-->>Subagent: "Load system prompt from file"
    Subagent->>Subagent: "Execute: Read files, run git diff"
    Subagent-->>MainAgent: "Return: Issues list with severity"
    MainAgent->>MainAgent: "Synthesize results"
    MainAgent-->>User: "Present findings"
```

Sources: [04-subagents/README.md:313-331]()

### Context Window Architecture

```mermaid
graph TB
    MainContext["Main Agent Context<br/>50,000 tokens<br/>Full conversation history"]
    
    Sub1Context["code-reviewer Subagent<br/>20,000 tokens<br/>Clean slate"]
    Sub2Context["test-engineer Subagent<br/>20,000 tokens<br/>Clean slate"]
    Sub3Context["debugger Subagent<br/>20,000 tokens<br/>Clean slate"]
    
    MainContext -->|"Delegates specific task<br/>No conversation history"| Sub1Context
    MainContext -->|"Delegates specific task<br/>No conversation history"| Sub2Context
    MainContext -->|"Delegates specific task<br/>No conversation history"| Sub3Context
    
    Sub1Context -->|"Returns distilled results only"| MainContext
    Sub2Context -->|"Returns distilled results only"| MainContext
    Sub3Context -->|"Returns distilled results only"| MainContext
```

**Key Benefits of Isolation**:
- Main context preserved across long sessions
- Each subagent starts fresh without pollution from previous tasks
- Context token limits reset per subagent
- Enables parallel delegation without context conflicts

Sources: [04-subagents/README.md:336-368]()

---

## Configuration Format

Subagent files use YAML frontmatter followed by markdown system prompt:

```yaml
---
name: code-reviewer
description: Expert code review specialist. Use PROACTIVELY after writing or modifying code.
tools: Read, Grep, Glob, Bash
model: inherit
permissionMode: default
skills: code-quality-check
---

# Code Reviewer Agent

You are a senior code reviewer ensuring high standards of code quality and security.

When invoked:
1. Run git diff to see recent changes
2. Focus on modified files
3. Begin review immediately

## Review Priorities (in order)

1. **Security Issues** - Authentication, authorization, data exposure
2. **Performance Problems** - O(n^2) operations, memory leaks
...
```

### Configuration Fields Reference

| Field | Required | Type | Description | Example Values |
|-------|----------|------|-------------|----------------|
| `name` | Yes | string | Unique identifier (lowercase, hyphens only) | `code-reviewer`, `test-engineer` |
| `description` | Yes | string | When to invoke (include "use PROACTIVELY" for auto-delegation) | "Use PROACTIVELY after code changes" |
| `tools` | No | CSV string | Specific tools to grant access (omit to inherit all) | `Read, Grep, Glob, Bash` |
| `model` | No | string | `sonnet`, `opus`, `haiku`, or `inherit` | `sonnet` |
| `permissionMode` | No | string | `default`, `acceptEdits`, `bypassPermissions`, `plan`, `ignore` | `default` |
| `skills` | No | CSV string | Skills to auto-load for this subagent | `code-quality-check` |

Sources: [04-subagents/README.md:73-102](), [04-subagents/code-reviewer.md:1-7]()

### Tool Access Patterns

```mermaid
graph LR
    InheritAll["Inherit All Tools<br/>(omit tools field)"]
    Specific["Specific Tools<br/>tools: Read, Grep"]
    Conditional["Conditional Access<br/>tools: Read, Bash(npm:*)"]
    ReadOnly["Read-Only<br/>tools: Read, Grep"]
    FullAccess["Full Access<br/>tools: Read, Write, Edit, Bash"]
    
    InheritAll -.->|"Use Case"| GeneralPurpose["General purpose agent"]
    Specific -.->|"Use Case"| Analysis["Analysis-only agent"]
    Conditional -.->|"Use Case"| Sandboxed["Sandboxed execution"]
    ReadOnly -.->|"Use Case"| SecurityAudit["Security auditor"]
    FullAccess -.->|"Use Case"| Implementation["Implementation agent"]
```

Sources: [04-subagents/README.md:103-130]()

---

## File Locations & Precedence

```mermaid
graph TB
    subgraph ProjectLevel["Project-Level (.claude/agents/)"]
        ProjectFile["code-reviewer.md<br/>HIGHEST PRIORITY"]
    end
    
    subgraph UserLevel["User-Level (~/.claude/agents/)"]
        UserFile["code-reviewer.md<br/>LOWER PRIORITY"]
    end
    
    subgraph PluginLevel["Plugin Level (plugins/*/agents/)"]
        PluginFile["code-reviewer.md<br/>VIA PLUGIN"]
    end
    
    subgraph CLILevel["CLI Session (--agents flag)"]
        CLIConfig["JSON config<br/>MEDIUM PRIORITY"]
    end
    
    LoadOrder["Subagent Load Order"]
    
    LoadOrder --> ProjectLevel
    LoadOrder --> CLILevel
    LoadOrder --> UserLevel
    LoadOrder --> PluginLevel
    
    ProjectFile -.->|"Overrides"| UserFile
    ProjectFile -.->|"Overrides"| PluginFile
```

| Location | Path | Scope | Priority | Use Case |
|----------|------|-------|----------|----------|
| **Project** | `.claude/agents/*.md` | Current project only | Highest | Team-shared agents, project-specific |
| **User** | `~/.claude/agents/*.md` | All user projects | Lower | Personal agents, cross-project |
| **Plugin** | `plugins/*/agents/*.md` | When plugin installed | Varies | Bundled solutions |
| **CLI** | `--agents '{"name": {...}}'` | Single session | Medium | One-off configurations |

**Name Resolution**: When duplicate names exist across locations, project-level takes precedence over user-level, allowing teams to override personal configurations.

Sources: [04-subagents/README.md:56-68](), [10-cli/README.md:261-298]()

---

## Built-in Subagents

Claude Code includes three built-in subagents always available without configuration:

### General-Purpose Subagent

```yaml
Model: Sonnet
Tools: All tools (Read, Write, Edit, Bash, Grep, Glob, etc.)
Purpose: Complex multi-step operations requiring both exploration and modification
```

**When Used**: Tasks requiring complex reasoning, code modifications, and multi-step workflows.

### Plan Subagent

```yaml
Model: Sonnet
Tools: Read, Glob, Grep, Bash (read-only commands)
Purpose: Codebase research before presenting implementation plans
```

**When Used**: Automatically invoked in planning mode to understand codebase structure before generating plans.

### Explore Subagent

```yaml
Model: Haiku (fast, low-latency)
Mode: Strictly read-only
Tools: Glob, Grep, Read, Bash (read-only commands only)
Purpose: Fast codebase searching and analysis
```

**When Used**: Quick searches and code understanding without modifications.

**Thoroughness Levels**:
- **Quick**: Minimal exploration, fast results
- **Medium**: Balanced speed and thoroughness  
- **Very thorough**: Comprehensive multi-location analysis

Sources: [04-subagents/README.md:148-187]()

---

## Custom Subagent Creation

### Example Subagents in Repository

The repository includes seven production-ready subagent examples:

```mermaid
graph TD
    subgraph ReadOnly["Read-Only Subagents"]
        SecureReviewer["secure-reviewer.md<br/>Tools: Read, Grep<br/>Security audits only"]
    end
    
    subgraph Analysis["Analysis Subagents"]
        CodeReviewer["code-reviewer.md<br/>Tools: Read, Grep, Glob, Bash<br/>Code quality review"]
        DataScientist["data-scientist.md<br/>Tools: Bash, Read, Write<br/>SQL/BigQuery analysis"]
    end
    
    subgraph TestingAndDocs["Testing & Documentation"]
        TestEngineer["test-engineer.md<br/>Tools: Read, Write, Bash, Grep<br/>Test automation"]
        DocWriter["documentation-writer.md<br/>Tools: Read, Write, Grep<br/>Technical documentation"]
    end
    
    subgraph FullAccess["Full Implementation"]
        ImplAgent["implementation-agent.md<br/>Tools: Read, Write, Edit, Bash, Grep, Glob<br/>End-to-end features"]
        Debugger["debugger.md<br/>Tools: Read, Edit, Bash, Grep, Glob<br/>Bug investigation"]
    end
```

| Subagent | File | Tools | Primary Use Case |
|----------|------|-------|------------------|
| **secure-reviewer** | [04-subagents/secure-reviewer.md:1-7]() | `Read, Grep` | Security audits without modification risk |
| **code-reviewer** | [04-subagents/code-reviewer.md:1-7]() | `Read, Grep, Glob, Bash` | Quality and maintainability analysis |
| **test-engineer** | [04-subagents/test-engineer.md:1-7]() | `Read, Write, Bash, Grep` | Comprehensive test suite creation |
| **documentation-writer** | [04-subagents/documentation-writer.md:1-7]() | `Read, Write, Grep` | API docs, user guides, architecture |
| **implementation-agent** | [04-subagents/implementation-agent.md:1-7]() | All tools | Full feature implementation |
| **debugger** | [04-subagents/debugger.md:1-7]() | `Read, Edit, Bash, Grep, Glob` | Root cause analysis and fixes |
| **data-scientist** | [04-subagents/data-scientist.md:1-7]() | `Bash, Read, Write` | SQL queries and BigQuery operations |

Sources: [04-subagents/README.md:439-553]()

### Creating Custom Subagents

**Method 1: Using `/agents` Command** (Recommended)

```
/agents
```

Interactive menu provides:
- View all available subagents
- Create new with guided setup
- Edit existing subagents
- Delete custom subagents
- See active subagent when duplicates exist

Sources: [04-subagents/README.md:191-204]()

**Method 2: Direct File Creation**

```bash
# Create project subagent
mkdir -p .claude/agents
cat > .claude/agents/performance-optimizer.md << 'EOF'
---
name: performance-optimizer
description: Performance optimization specialist. Use PROACTIVELY after implementing features.
tools: Read, Grep, Glob, Bash
model: opus
---

You are a performance expert focused on optimization.

When invoked:
1. Profile current performance
2. Identify bottlenecks
3. Suggest optimizations
4. Implement improvements

## Analysis Areas
- Algorithm complexity (O(n) analysis)
- Database query optimization
- Memory usage patterns
- Network call efficiency
EOF
```

Sources: [04-subagents/README.md:205-223]()

---

## Delegation Mechanism

### Automatic Delegation

Claude proactively delegates based on:

1. **Description Matching**: Compares task requirements to subagent `description` fields
2. **Context Relevance**: Current files, operations, and conversation context
3. **Tool Requirements**: Available tools vs required tools for task
4. **Proactive Triggers**: "use PROACTIVELY" or "MUST BE USED" in description field

```mermaid
sequenceDiagram
    participant User
    participant MainAgent as "Main Agent"
    participant Matcher as "Subagent Matcher"
    participant Subagents as "Available Subagents"
    
    User->>MainAgent: "I modified the auth code"
    MainAgent->>Matcher: "Analyze task context"
    Matcher->>Subagents: "Load all descriptions"
    Subagents-->>Matcher: "code-reviewer: 'Use PROACTIVELY after code changes'<br/>test-engineer: 'Use PROACTIVELY when features implemented'"
    Matcher->>Matcher: "Match task to descriptions"
    Matcher-->>MainAgent: "Recommend: code-reviewer (confidence: high)"
    MainAgent->>MainAgent: "Delegate to code-reviewer"
```

**Example Description for Proactive Use**:
```yaml
description: Expert code review specialist. Use PROACTIVELY after writing or modifying code to ensure quality, security, and maintainability.
```

Sources: [04-subagents/README.md:229-245](), [04-subagents/code-reviewer.md:3]()

### Explicit Invocation

Users can explicitly request specific subagents:

```
> Use the test-runner subagent to fix failing tests
> Have the code-reviewer subagent look at my recent changes
> Ask the debugger subagent to investigate this error
```

Sources: [04-subagents/README.md:247-254]()

### CLI-Based Subagent Definition

Define subagents for single session via `--agents` flag:

```bash
claude --agents '{
  "security-auditor": {
    "description": "Security specialist for vulnerability analysis",
    "prompt": "You are a security expert. Find vulnerabilities and suggest fixes.",
    "tools": ["Read", "Grep", "Glob"],
    "model": "opus"
  },
  "perf-analyzer": {
    "description": "Performance bottleneck identification",
    "prompt": "You analyze code for performance issues.",
    "tools": ["Read", "Bash"],
    "model": "sonnet"
  }
}'
```

Sources: [10-cli/README.md:261-298](), [04-subagents/README.md:131-145]()

---

## Tool Access Control

### Tool Inheritance vs Explicit Grant

```mermaid
graph TD
    Config["Subagent Configuration"]
    
    Config -->|"tools field omitted"| InheritAll["Inherit All Available Tools"]
    Config -->|"tools: Read, Grep"| ExplicitList["Explicit Tool List"]
    Config -->|"tools: Bash(npm:*)"| ConditionalAccess["Conditional Tool Access"]
    
    InheritAll --> UseCase1["General-purpose agents<br/>Full capabilities needed"]
    ExplicitList --> UseCase2["Restricted agents<br/>Analysis-only, read-only"]
    ConditionalAccess --> UseCase3["Sandboxed execution<br/>Specific commands only"]
```

### Tool Restriction Examples

**Read-Only Security Auditor**:
```yaml
---
name: secure-reviewer
tools: Read, Grep  # Cannot modify files or execute arbitrary bash
---
```

**Test Runner with Limited Bash**:
```yaml
---
name: test-runner
tools: Read, Write, Bash(npm test:*), Bash(jest:*)  # Only test commands
---
```

**Documentation Generator**:
```yaml
---
name: doc-generator
tools: Read, Write, Grep  # No bash execution
---
```

**Full Implementation Agent**:
```yaml
---
name: implementation-agent
# tools field omitted - inherits all tools
---
```

Sources: [04-subagents/README.md:103-130](), [04-subagents/secure-reviewer.md:1-7]()

---

## Permission Modes

Subagents can specify permission behavior via `permissionMode` field:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `default` | Use parent session permissions | Standard behavior |
| `acceptEdits` | Auto-accept file edits without prompting | Trusted automation |
| `bypassPermissions` | Skip all permission checks | CI/CD, headless mode |
| `plan` | Read-only mode, no modifications | Analysis and research |
| `ignore` | Ignore permission settings entirely | Advanced workflows |

**Example: Read-Only Security Audit**:
```yaml
---
name: security-auditor
tools: Read, Grep, Glob
permissionMode: plan  # Enforces read-only
---
```

**Example: Trusted Implementation**:
```yaml
---
name: auto-implementer
tools: Read, Write, Edit, Bash
permissionMode: acceptEdits  # No confirmation needed
---
```

Sources: [04-subagents/README.md:100]()

---

## Resumable Agents & Chaining

### Resumable Agent Sessions

Subagents can maintain conversation state across multiple invocations:

```mermaid
sequenceDiagram
    participant User
    participant MainAgent as "Main Agent"
    participant Subagent as "code-analyzer Subagent"
    participant Context as "Subagent Context<br/>(Persisted)"
    
    User->>MainAgent: "Analyze auth module"
    MainAgent->>Subagent: "Initial invocation"
    Subagent->>Context: "Build context, perform analysis"
    Subagent-->>MainAgent: "Results + agentId: 'abc123'"
    MainAgent-->>User: "Analysis complete (agentId: abc123)"
    
    Note over User,Context: Later in session...
    
    User->>MainAgent: "Resume agent abc123 and analyze authorization too"
    MainAgent->>Subagent: "Resume with agentId: abc123"
    Subagent->>Context: "Load previous context"
    Context-->>Subagent: "Previous analysis state"
    Subagent->>Subagent: "Continue from previous state"
    Subagent-->>MainAgent: "Additional analysis results"
```

**Use Cases for Resumable Agents**:
- Long-running research spanning multiple queries
- Iterative refinement without losing context
- Multi-phase workflows (analyze → implement → test)

Sources: [04-subagents/README.md:256-275]()

### Chaining Multiple Subagents

Execute sequential subagent pipeline:

```
> First use the code-analyzer subagent to find performance issues,
  then use the optimizer subagent to fix them,
  finally use the test-engineer to verify improvements
```

```mermaid
graph LR
    User["User Request"]
    MainAgent["Main Agent<br/>(Orchestrator)"]
    
    Analyzer["code-analyzer<br/>Subagent"]
    Optimizer["optimizer<br/>Subagent"]
    Tester["test-engineer<br/>Subagent"]
    
    User --> MainAgent
    MainAgent -->|"1. Analyze"| Analyzer
    Analyzer -->|"Results: bottlenecks list"| MainAgent
    MainAgent -->|"2. Optimize based on results"| Optimizer
    Optimizer -->|"Results: improved code"| MainAgent
    MainAgent -->|"3. Verify improvements"| Tester
    Tester -->|"Results: test results"| MainAgent
    MainAgent --> User
```

Sources: [04-subagents/README.md:277-287]()

---

## Management with `/agents` Command

The `/agents` slash command provides interactive subagent management:

```mermaid
graph TD
    AgentsCmd["/agents command"]
    
    AgentsCmd --> View["View All Subagents"]
    AgentsCmd --> Create["Create New Subagent"]
    AgentsCmd --> Edit["Edit Existing Subagent"]
    AgentsCmd --> Delete["Delete Custom Subagent"]
    
    View --> ShowBuiltin["Show built-in subagents"]
    View --> ShowUser["Show user-level (~/.claude/agents/)"]
    View --> ShowProject["Show project-level (.claude/agents/)"]
    View --> ShowActive["Highlight active when duplicates"]
    
    Create --> ChooseScope["Choose: Project or User level"]
    Create --> GuidedSetup["Guided setup: name, description, tools"]
    Create --> GenerateFile["Generate .md file with YAML frontmatter"]
    
    Edit --> SelectAgent["Select custom subagent"]
    Edit --> ModifyConfig["Modify tools, model, permissions"]
    Edit --> UpdatePrompt["Update system prompt"]
    
    Delete --> ConfirmDelete["Confirm deletion"]
    Delete --> RemoveFile["Remove .md file"]
```

Sources: [04-subagents/README.md:191-204]()

---

## Use Cases & Best Practices

### When to Use Subagents

| Scenario | Use Subagent? | Reason |
|----------|---------------|--------|
| Complex feature with many steps | ✅ Yes | Separate concerns, prevent context pollution |
| Quick code review | ❌ No | Unnecessary overhead for simple tasks |
| Parallel task execution | ✅ Yes | Each subagent has isolated context |
| Specialized expertise needed | ✅ Yes | Custom system prompts for domain knowledge |
| Long-running analysis | ✅ Yes | Prevents main context exhaustion |
| Single-step task | ❌ No | Adds latency unnecessarily |
| Security audit (read-only) | ✅ Yes | Tool restrictions prevent modifications |
| Full feature implementation | ✅ Yes | Dedicated implementation context |

Sources: [04-subagents/README.md:370-381]()

### Design Best Practices

**Do**:
- Generate initial subagent with Claude, then iterate to customize
- Design focused subagents with single, clear responsibilities
- Write detailed system prompts with examples and constraints
- Limit tool access to only necessary tools
- Version control project subagents for team collaboration
- Include "use PROACTIVELY" in descriptions for auto-delegation
- Specify output format expectations in system prompt

**Don't**:
- Create overlapping subagents with duplicate roles
- Give subagents unnecessary tool access
- Use subagents for simple, single-step tasks
- Mix multiple concerns in one subagent's prompt
- Forget to pass necessary context in delegation
- Hardcode file paths or project-specific assumptions

Sources: [04-subagents/README.md:383-401]()

### System Prompt Structure

Effective system prompts should include:

1. **Role Definition**
```
You are an expert code reviewer specializing in security, performance, and maintainability.
```

2. **Clear Priorities**
```
Review priorities (in order):
1. Security Issues (Critical)
2. Performance Problems (High)
3. Code Quality (Medium)
```

3. **Action Steps**
```
When invoked:
1. Run git diff to see recent changes
2. Focus on modified files
3. Begin review immediately
```

4. **Output Format**
```
For each issue provide:
- Severity: Critical / High / Medium / Low
- Category: Security / Performance / Quality
- Location: File path and line number
- Description: What's wrong and why
- Fix: Specific code example
- Impact: How this affects the system
```

Sources: [04-subagents/README.md:403-429](), [04-subagents/code-reviewer.md:8-51]()

---

## Integration with Other Features

### Subagents + Memory

```mermaid
graph LR
    Memory["CLAUDE.md<br/>(Project Memory)"]
    MainAgent["Main Agent"]
    Subagent["Subagent"]
    
    Memory -->|"Loaded automatically"| MainAgent
    Memory -->|"Can be passed explicitly"| Subagent
    
    MainAgent -->|"Delegates with context"| Subagent
```

Subagents can leverage memory files:
- Main agent loads memory, passes relevant context during delegation
- Subagents can be configured to auto-load specific skills via `skills` field
- Memory provides team standards and conventions

Sources: [04-subagents/README.md:101](), [04-subagents/README.md:655-666]()

### Subagents + MCP

```mermaid
graph TD
    MainAgent["Main Agent"]
    Subagent["Subagent"]
    
    MCP_GitHub["MCP: GitHub"]
    MCP_Database["MCP: Database"]
    
    MainAgent -->|"Delegates"| Subagent
    
    Subagent -->|"Query PRs"| MCP_GitHub
    Subagent -->|"Run queries"| MCP_Database
    
    MCP_GitHub -->|"Live data"| Subagent
    MCP_Database -->|"Results"| Subagent
```

Subagents can access external data via MCP:
- Query GitHub for PR information during code review
- Access database for data analysis tasks
- Fetch live documentation for implementation guidance

Sources: [04-subagents/README.md:655-666]()

### Subagents vs Skills vs Slash Commands

| Feature | Subagent | Skill | Slash Command |
|---------|----------|-------|---------------|
| **Context** | Isolated window | Main agent context | Main agent context |
| **Invocation** | Auto or manual | Auto-invoked | Manual only |
| **Tool Control** | Granular permissions | Inherits all | Inherits all |
| **Complexity** | Complex multi-step | Simple workflows | Single action |
| **Use Case** | Task delegation | Automated workflows | Quick shortcuts |
| **Configuration** | `.claude/agents/*.md` | `.claude/skills/*/SKILL.md` | `.claude/commands/*.md` |

Sources: [04-subagents/README.md:643-651](), [README.md:58-70]()

---

## Performance Considerations

### Context Efficiency

**Benefits**:
- Main context preserved across long sessions (50,000+ tokens)
- Each subagent starts with clean slate (20,000 tokens typical)
- Multiple subagents can run without context conflicts
- Enables sessions spanning hundreds of interactions

**Trade-offs**:
- Initial latency as subagent gathers context
- May re-analyze code already seen by main agent
- Requires context passing for critical information

### Delegation Overhead

```mermaid
graph LR
    Request["User Request<br/>t=0s"]
    Match["Match Subagent<br/>t=0.5s"]
    Init["Initialize Context<br/>t=1.0s"]
    Execute["Execute Task<br/>t=5.0s"]
    Return["Return Results<br/>t=6.0s"]
    
    Request --> Match
    Match --> Init
    Init --> Execute
    Execute --> Return
```

**When Overhead is Worth It**:
- Complex analysis requiring deep exploration
- Tasks benefiting from specialized expertise
- Long-running operations that would exhaust main context
- Security audits requiring tool restrictions

**When to Skip Subagents**:
- Quick, single-step operations
- Simple file edits
- Immediate responses needed

Sources: [04-subagents/README.md:363-368]()

---

## File Citations & Related Documentation

### Key Configuration Files

- Subagent definitions: [.claude/agents/*.md]()
- User-level agents: [~/.claude/agents/*.md]()
- CLI configuration: `--agents` flag in [10-cli/README.md:261-298]()

### Example Subagents

- Code reviewer: [04-subagents/code-reviewer.md:1-62]()
- Test engineer: [04-subagents/test-engineer.md:1-74]()
- Documentation writer: [04-subagents/documentation-writer.md:1-99]()
- Security reviewer: [04-subagents/secure-reviewer.md:1-76]()
- Implementation agent: [04-subagents/implementation-agent.md:1-79]()
- Debugger: [04-subagents/debugger.md:1-81]()
- Data scientist: [04-subagents/data-scientist.md:1-98]()

### Related Documentation

- Skills (auto-invoked capabilities): See [Skills](#5.1)
- Slash Commands (user shortcuts): See [Slash Commands](#3.1)
- MCP Protocol (external data): See [MCP Protocol](#6.1)
- Plugins (bundled features): See [Plugins](#7)
- Memory (persistent context): See [Memory](#4.1)

Sources: [04-subagents/README.md:630-676](), [README.md:1-748]()

---

# Page: External Integration

# External Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



## Purpose and Scope

This page covers the mechanisms by which Claude Code connects to external systems, services, and automation workflows. External Integration enables Claude to interact with live data sources, trigger automated actions, and integrate with development tooling beyond its core capabilities.

The two primary external integration mechanisms are:
- **MCP Protocol** - For accessing external tools, APIs, and real-time data (see [MCP Protocol](#6.1))
- **Hooks System** - For event-driven automation and workflow triggers (see [Hooks System](#6.2))

This page provides an architectural overview of both systems. For implementation details, configuration syntax, and specific tool integrations, refer to the child pages listed above.

For internal context management (persistent memory across sessions), see [Persistent Context System](#4). For automated capabilities that don't require external systems, see [Auto-Invoked Capabilities](#5).

Sources: [README.md:1-749](), [LEARNING-ROADMAP.md:1-529]()

---

## Integration Architecture Overview

**Claude Code External Integration Architecture**

```mermaid
graph TB
    User["User/Developer"]
    CLI["Claude Code CLI"]
    MainAgent["Main Agent<br/>Conversation Context"]
    
    subgraph "External Integration Layer"
        MCP["MCP Protocol<br/>Live Data Access"]
        Hooks["Hooks System<br/>Event Automation"]
    end
    
    subgraph "External Systems"
        GitHub["GitHub API<br/>PRs, Issues, Repos"]
        DB["Database<br/>PostgreSQL/MySQL"]
        Slack["Slack API<br/>Team Communication"]
        FS["Filesystem<br/>Local/Remote Files"]
        Custom["Custom Services<br/>REST APIs"]
    end
    
    subgraph "Development Tools"
        Git["Git Operations"]
        Tests["Test Runners"]
        Linters["Code Formatters<br/>Linters"]
        CI["CI/CD Pipelines"]
    end
    
    User -->|"Input"| CLI
    CLI --> MainAgent
    
    MainAgent -->|"Real-time queries"| MCP
    MainAgent -->|"Triggers events"| Hooks
    
    MCP -->|"mcp.json config"| GitHub
    MCP -->|"mcp.json config"| DB
    MCP -->|"mcp.json config"| Slack
    MCP -->|"mcp.json config"| FS
    MCP -->|"mcp.json config"| Custom
    
    Hooks -->|"PreCommit, PostCommit"| Git
    Hooks -->|"PreToolUse, PostToolUse"| Tests
    Hooks -->|"PreToolUse:Write"| Linters
    Hooks -->|"SessionEnd"| CI
    
    GitHub -->|"Live data"| MCP
    DB -->|"Query results"| MCP
    Slack -->|"Messages"| MCP
    FS -->|"File contents"| MCP
    Custom -->|"API responses"| MCP
    
    Git -->|"Exit codes"| Hooks
    Tests -->|"Results"| Hooks
    Linters -->|"Status"| Hooks
    CI -->|"Notifications"| Hooks
    
    MCP -->|"Data"| MainAgent
    Hooks -->|"Validation/Execution"| MainAgent
    
    MainAgent -->|"Response"| CLI
    CLI -->|"Output"| User
```

Sources: [README.md:228-294](), High-level diagrams from context

---

## Integration Mechanisms: MCP vs Hooks

**Decision Matrix: When to Use Each Integration Type**

```mermaid
graph TD
    Question["Need external<br/>integration?"]
    
    Question -->|"Access live data"| DataQ["Data changes<br/>frequently?"]
    Question -->|"Automate workflow"| EventQ["Triggered by<br/>specific events?"]
    
    DataQ -->|"Yes"| MCP_Use["Use MCP Protocol<br/>.claude/mcp.json"]
    DataQ -->|"No"| Memory["Use Memory<br/>CLAUDE.md files"]
    
    EventQ -->|"Yes"| Hooks_Use["Use Hooks System<br/>~/.claude/hooks/"]
    EventQ -->|"No"| Skills["Use Skills<br/>Auto-invoked"]
    
    MCP_Use -->|"Examples"| MCP_Ex["GitHub PRs<br/>Database queries<br/>Slack messages<br/>API calls"]
    
    Hooks_Use -->|"Examples"| Hooks_Ex["Pre-commit validation<br/>Code formatting<br/>Security scanning<br/>Test execution"]
    
    Memory -->|"Examples"| Mem_Ex["Project standards<br/>Team preferences<br/>Documentation"]
    
    Skills -->|"Examples"| Skill_Ex["Code review<br/>Documentation<br/>Testing strategy"]
```

Sources: [README.md:54-90](), [claude_concepts_guide.md:1170-1183]()

---

## MCP Protocol: External Data Access

### Overview

The Model Context Protocol (MCP) provides standardized access to external tools and APIs. MCP servers act as intermediaries between Claude Code and external services, exposing tools that Claude can invoke during conversations.

**MCP Configuration Locations**

| Location | Scope | Priority | Use Case |
|----------|-------|----------|----------|
| `.claude/mcp.json` | Project-specific | High | Team shared integrations |
| `~/.claude/mcp.json` | User global | Low | Personal integrations |
| CLI `--mcp-config` flag | Session-specific | Override | Testing configurations |

Sources: [README.md:228-255](), [10-cli/README.md:196-211]()

### MCP Configuration Structure

MCP servers are defined in JSON configuration files following this structure:

```json
{
  "mcpServers": {
    "server-name": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-package"],
      "env": {
        "API_TOKEN": "${ENV_VAR_NAME}"
      }
    }
  }
}
```

**File Reference**: Configuration examples at [05-mcp/github-mcp.json](), [05-mcp/database-mcp.json](), [05-mcp/multi-mcp.json]()

Sources: [claude_concepts_guide.md:996-1010](), [README.md:241-248]()

### Common MCP Servers

| MCP Server | Package | Purpose | Tools Exposed |
|------------|---------|---------|---------------|
| GitHub | `@modelcontextprotocol/server-github` | Repository operations | `list_prs`, `get_pr`, `create_issue`, `merge_pr` |
| Database | `@modelcontextprotocol/server-database` | SQL queries | `query`, `insert`, `update`, `delete` |
| Filesystem | `@modelcontextprotocol/server-filesystem` | File operations | `read`, `write`, `list`, `search` |
| Slack | `@modelcontextprotocol/server-slack` | Team communication | `send_message`, `list_channels`, `get_thread` |

**Invocation Pattern**: MCP tools are invoked as `/mcp__servername__toolname` in Claude conversations.

Sources: [claude_concepts_guide.md:981-990](), [README.md:250-254]()

### MCP Request Flow

**MCP Protocol Request/Response Flow**

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Main Agent"
    participant MCP as "MCP Server Process"
    participant External as "External Service<br/>(GitHub/DB/Slack)"
    
    User->>Claude: "List open PRs"
    
    Claude->>Claude: "Identify MCP tool needed"
    
    Claude->>MCP: "Invoke /mcp__github__list_prs"
    
    Note over MCP: "Load config from<br/>.claude/mcp.json"
    
    MCP->>External: "GET /repos/owner/repo/pulls"
    Note over External: "Authenticate using<br/>GITHUB_TOKEN env var"
    
    External-->>MCP: "JSON response<br/>[{pr1}, {pr2}, ...]"
    
    MCP->>MCP: "Parse response"
    
    MCP-->>Claude: "Structured data:<br/>PR titles, authors,<br/>status, timestamps"
    
    Claude->>Claude: "Process results"
    
    Claude-->>User: "Found 3 open PRs:<br/>1. Feature X by @alice<br/>2. Fix Y by @bob<br/>3. Refactor Z by @charlie"
```

Sources: [claude_concepts_guide.md:1185-1202](), [README.md:228-255]()

---

## Hooks System: Event-Driven Automation

### Overview

Hooks are shell scripts that execute automatically in response to Claude Code events. Unlike MCP which pulls data from external systems, Hooks push actions to external tools based on workflow triggers.

**Hook Types and Events**

| Hook Type | Event Names | Trigger Timing | Example Use Case |
|-----------|-------------|----------------|------------------|
| Tool Hooks | `PreToolUse:*`, `PostToolUse:*` | Before/after tool execution | Format code before write, scan after write |
| Session Hooks | `UserPromptSubmit`, `SessionStart`, `SessionEnd` | User interaction points | Log prompts, initialize context |
| Git Hooks | `PreCommit`, `PostCommit`, `PrePush` | Git operations | Run tests, validate commits |

**Wildcard Support**: `PreToolUse:*` matches all tools, `PreToolUse:Write` matches only Write tool.

Sources: [README.md:258-294](), [06-hooks/README.md]() implied from structure

### Hook Configuration

Hooks are configured in `.claude/settings.json` or `~/.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse:Write": "~/.claude/hooks/format-code.sh ${file_path}",
    "PostToolUse:Write": "~/.claude/hooks/security-scan.sh ${file_path}",
    "PreCommit": "~/.claude/hooks/pre-commit.sh",
    "UserPromptSubmit": "~/.claude/hooks/validate-prompt.sh ${prompt}"
  }
}
```

**Variable Substitution**: Hooks receive context through environment variables and command-line arguments like `${file_path}`, `${tool_name}`, `${prompt}`.

Sources: [README.md:273-286](), [10-cli/README.md:124-148]()

### Hook Script Locations

**File System Organization for Hooks**

```mermaid
graph LR
    Project["Project Root"]
    UserHome["User Home ~/.claude/"]
    
    Project -->|"contains"| ProjectClaude[".claude/"]
    UserHome -->|"contains"| HooksDir["hooks/"]
    
    ProjectClaude -->|"config"| Settings["settings.json<br/>Hook configuration"]
    
    HooksDir -->|"scripts"| PreCommit["pre-commit.sh"]
    HooksDir -->|"scripts"| Format["format-code.sh"]
    HooksDir -->|"scripts"| Security["security-scan.sh"]
    HooksDir -->|"scripts"| LogBash["log-bash.sh"]
    HooksDir -->|"scripts"| Validate["validate-prompt.sh"]
    HooksDir -->|"scripts"| Notify["notify-team.sh"]
    
    Settings -->|"references"| PreCommit
    Settings -->|"references"| Format
    Settings -->|"references"| Security
```

**Example Scripts**: [06-hooks/format-code.sh](), [06-hooks/pre-commit.sh](), [06-hooks/security-scan.sh](), [06-hooks/log-bash.sh](), [06-hooks/validate-prompt.sh](), [06-hooks/notify-team.sh]()

Sources: [README.md:272-286](), [INDEX.md:244-262]()

### Hook Execution Flow

**Hook Event-Driven Execution Pattern**

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Main Agent"
    participant HookEngine as "Hook Engine"
    participant Script as "Hook Script<br/>format-code.sh"
    participant Tool as "External Tool<br/>prettier/eslint"
    
    User->>Claude: "Write this code to auth.ts"
    
    Claude->>Claude: "Prepare Write tool"
    
    Claude->>HookEngine: "PreToolUse:Write event"
    
    HookEngine->>HookEngine: "Load settings.json<br/>Find matching hooks"
    
    HookEngine->>Script: "Execute:<br/>format-code.sh /path/to/auth.ts"
    
    Script->>Tool: "prettier --write auth.ts"
    
    Tool-->>Script: "Exit code 0<br/>File formatted"
    
    Script-->>HookEngine: "Exit code 0<br/>Success"
    
    HookEngine-->>Claude: "Validation passed"
    
    Claude->>Claude: "Execute Write tool<br/>with formatted content"
    
    Note over Claude: "File written to disk"
    
    Claude->>HookEngine: "PostToolUse:Write event"
    
    HookEngine->>Script: "Execute:<br/>security-scan.sh auth.ts"
    
    Script-->>HookEngine: "Exit code 0<br/>No issues found"
    
    HookEngine-->>Claude: "Verification passed"
    
    Claude-->>User: "Successfully wrote<br/>formatted code to auth.ts"
```

Sources: [README.md:258-294](), High-level execution diagram from context

---

## Configuration Hierarchy and Precedence

**External Integration Configuration Sources**

```mermaid
graph TB
    subgraph "Configuration Hierarchy (Highest to Lowest Priority)"
        CLI["CLI Flags<br/>--mcp-config, --tools"]
        ProjectSettings[".claude/settings.json<br/>Project hooks config"]
        ProjectMCP[".claude/mcp.json<br/>Project MCP servers"]
        UserSettings["~/.claude/settings.json<br/>User hooks config"]
        UserMCP["~/.claude/mcp.json<br/>User MCP servers"]
    end
    
    subgraph "External Systems"
        GitHub["GitHub API"]
        DB["Databases"]
        Slack["Slack API"]
        FS["Filesystem"]
    end
    
    subgraph "Hook Scripts"
        PreCommitScript["pre-commit.sh"]
        FormatScript["format-code.sh"]
        SecurityScript["security-scan.sh"]
    end
    
    CLI -->|"Override all"| LoadedConfig["Active Configuration"]
    ProjectSettings -->|"Team standards"| LoadedConfig
    ProjectMCP -->|"Team integrations"| LoadedConfig
    UserSettings -->|"Personal defaults"| LoadedConfig
    UserMCP -->|"Personal tools"| LoadedConfig
    
    LoadedConfig -->|"MCP connections"| GitHub
    LoadedConfig -->|"MCP connections"| DB
    LoadedConfig -->|"MCP connections"| Slack
    LoadedConfig -->|"MCP connections"| FS
    
    LoadedConfig -->|"Hook references"| PreCommitScript
    LoadedConfig -->|"Hook references"| FormatScript
    LoadedConfig -->|"Hook references"| SecurityScript
```

**Precedence Rules**:
1. CLI flags (`--mcp-config`, `--tools`) override all file-based configuration
2. Project-level (`.claude/`) takes precedence over user-level (`~/.claude/`)
3. Within same level, explicit settings override defaults
4. MCP servers with same name: project config overrides user config

Sources: [README.md:573-607](), [10-cli/README.md:176-194](), High-level configuration diagram from context

---

## Integration Patterns and Workflows

### Pattern 1: MCP for Live Data Queries

**Use Case**: Access real-time data from external services during conversations.

**Configuration Example** (`.claude/mcp.json`):
```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    }
  }
}
```

**Invocation in Conversation**:
```
User: List open PRs for review
Claude: [Invokes /mcp__github__list_prs internally]
Claude: Found 3 open PRs requiring review...
```

Sources: [README.md:241-254](), [claude_concepts_guide.md:996-1054]()

### Pattern 2: Hooks for Workflow Automation

**Use Case**: Automatically format code before writes, run tests before commits.

**Configuration Example** (`~/.claude/settings.json`):
```json
{
  "hooks": {
    "PreToolUse:Write": "~/.claude/hooks/format-code.sh ${file_path}",
    "PreCommit": "~/.claude/hooks/pre-commit.sh"
  }
}
```

**Hook Script Example** (`~/.claude/hooks/format-code.sh`):
```bash
#!/bin/bash
file_path=$1
prettier --write "$file_path"
exit $?
```

**Execution Flow**: Claude attempts to write → Hook runs prettier → If exit 0, write proceeds → If non-zero, write aborted with error.

Sources: [README.md:272-286](), [06-hooks/format-code.sh](), [06-hooks/pre-commit.sh]()

### Pattern 3: Combined MCP + Hooks Integration

**Complete PR Review Workflow**

```mermaid
graph TD
    Start["User: Review PR #123"]
    
    MCP1["MCP: Fetch PR details<br/>/mcp__github__get_pr 123"]
    MCP2["MCP: Get PR diff<br/>/mcp__github__get_diff 123"]
    
    Review["Claude: Analyze code<br/>Security, performance, quality"]
    
    Hook1["Hook: Run security scan<br/>security-scan.sh"]
    Hook2["Hook: Check test coverage<br/>check-coverage.sh"]
    
    MCP3["MCP: Post review comments<br/>/mcp__github__review_pr"]
    
    Hook3["Hook: Notify team<br/>notify-team.sh"]
    
    End["User receives<br/>comprehensive review"]
    
    Start --> MCP1
    MCP1 --> MCP2
    MCP2 --> Review
    Review --> Hook1
    Hook1 --> Hook2
    Hook2 --> MCP3
    MCP3 --> Hook3
    Hook3 --> End
```

**Configuration**: Requires both `.claude/mcp.json` (GitHub integration) and `~/.claude/settings.json` (hook definitions).

Sources: [README.md:614-658](), [06-plugins/pr-review/README.md]() implied from structure

---

## Real-World Integration Examples

### Example 1: GitHub Integration via MCP

**File**: `.claude/mcp.json`
```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    }
  }
}
```

**Available Tools**: `list_prs`, `get_pr`, `create_issue`, `merge_pr`, `review_pr`, `list_commits`, `get_file_content`, `search_code`

**Usage in Conversation**:
- "List all open PRs" → Invokes `/mcp__github__list_prs`
- "Show PR #456 details" → Invokes `/mcp__github__get_pr 456`
- "Create issue for bug X" → Invokes `/mcp__github__create_issue`

Sources: [05-mcp/github-mcp.json](), [claude_concepts_guide.md:1000-1054]()

### Example 2: Database Queries via MCP

**File**: `.claude/mcp.json`
```json
{
  "mcpServers": {
    "database": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-database"],
      "env": {
        "DATABASE_URL": "postgresql://user:pass@localhost:5432/mydb"
      }
    }
  }
}
```

**Usage**: "How many users have more than 10 orders?" → Claude queries database via MCP and returns results.

Sources: [05-mcp/database-mcp.json](), [claude_concepts_guide.md:1056-1094]()

### Example 3: Pre-Commit Hook for Testing

**File**: `~/.claude/hooks/pre-commit.sh`
```bash
#!/bin/bash
# Run tests before allowing commits
npm test
exit $?
```

**Configuration**: `~/.claude/settings.json`
```json
{
  "hooks": {
    "PreCommit": "~/.claude/hooks/pre-commit.sh"
  }
}
```

**Behavior**: When Claude attempts to commit code, `npm test` runs automatically. If tests fail (non-zero exit), commit is blocked.

Sources: [06-hooks/pre-commit.sh](), [README.md:266-286]()

### Example 4: Multi-Server MCP Configuration

**File**: `.claude/mcp.json`
```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-github"],
      "env": {"GITHUB_TOKEN": "${GITHUB_TOKEN}"}
    },
    "database": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-database"],
      "env": {"DATABASE_URL": "${DATABASE_URL}"}
    },
    "slack": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-slack"],
      "env": {"SLACK_TOKEN": "${SLACK_TOKEN}"}
    }
  }
}
```

**Use Case**: Daily report generation that fetches GitHub PR metrics, queries sales database, and posts summary to Slack.

Sources: [05-mcp/multi-mcp.json](), [claude_concepts_guide.md:1095-1139]()

---

## CLI Integration and Automation

### MCP CLI Configuration

**CLI Flags for MCP Control**

| Flag | Purpose | Example |
|------|---------|---------|
| `--mcp-config <file>` | Load MCP servers from specific file | `claude --mcp-config ./github-mcp.json` |
| `--strict-mcp-config` | Only use specified MCP servers, ignore defaults | `claude --strict-mcp-config --mcp-config ./prod-mcp.json` |

**Testing MCP Connections**:
```bash
# Test GitHub MCP
claude --mcp-config ./github-mcp.json -p "List open PRs"

# Production mode with strict config
claude --strict-mcp-config --mcp-config ./prod-mcp.json
```

Sources: [10-cli/README.md:196-211]()

### Hooks in CI/CD Pipelines

**GitHub Actions Integration Example**:
```yaml
- name: AI Code Review
  env:
    ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
  run: |
    claude -p --max-turns 1 "Review changes in this PR"
```

**Hook Execution**: If `PostToolUse:Write` hook is configured, it runs automatically during CI review, enabling automated security scans or formatting checks.

Sources: [10-cli/README.md:306-343](), [README.md:419-426]()

---

## Troubleshooting External Integrations

### MCP Connection Issues

**Problem**: `MCP server failed to connect`

**Debugging Steps**:
1. Verify environment variables: `echo $GITHUB_TOKEN`
2. Test MCP server directly: `npx @modelcontextprotocol/server-github`
3. Check MCP config syntax: Validate JSON in `.claude/mcp.json`
4. Review network connectivity: Ensure API endpoints are reachable

**Configuration Validation**:
```bash
# Validate MCP JSON syntax
cat .claude/mcp.json | jq .

# Test with verbose logging
claude --debug "mcp" --mcp-config .claude/mcp.json
```

Sources: [README.md:683-697](), [10-cli/README.md:543-589]()

### Hook Execution Failures

**Problem**: `Hook returned non-zero exit code`

**Debugging Steps**:
1. Test hook manually: `bash ~/.claude/hooks/pre-commit.sh`
2. Check permissions: `chmod +x ~/.claude/hooks/*.sh`
3. Review hook output: Hooks should output diagnostic messages to stderr
4. Verify hook configuration: Check `settings.json` for correct paths

**Common Issues**:
- **Missing shebang**: Add `#!/bin/bash` to script top
- **Path issues**: Use absolute paths or ensure scripts are in PATH
- **Environment variables**: Hooks may not inherit all shell variables

Sources: [README.md:683-697](), [README.md:273-286]()

---

## Best Practices

### MCP Best Practices

| Practice | Rationale | Example |
|----------|-----------|---------|
| Use environment variables for secrets | Never hardcode credentials | `"GITHUB_TOKEN": "${GITHUB_TOKEN}"` |
| Configure at project level for team integrations | Ensures consistency | `.claude/mcp.json` (git-tracked) |
| Use `--strict-mcp-config` in production | Prevents unintended server loading | CI/CD workflows |
| Test MCP servers independently | Isolate integration issues | `npx @modelcontextprotocol/server-github` |

### Hooks Best Practices

| Practice | Rationale | Example |
|----------|-----------|---------|
| Keep hooks fast (< 5 seconds) | Prevents workflow delays | Use async where possible |
| Return meaningful exit codes | Enables proper error handling | `exit 1` on validation failure |
| Output diagnostic messages to stderr | User sees context on failure | `echo "Error: ..." >&2` |
| Make hooks idempotent | Safe to run multiple times | Check state before modifying |
| Test hooks with various inputs | Prevent edge case failures | Test with empty files, large files |

Sources: [README.md:663-680](), Best practices derived from example scripts

---

## Related Documentation

- **[MCP Protocol](#6.1)** - Detailed MCP server configuration, tool invocation, and API integration patterns
- **[Hooks System](#6.2)** - Complete hook types, event lifecycle, input/output protocol, and examples
- **[CLI Interface](#2.1)** - CLI flags for MCP and hook configuration
- **[Plugins](#7)** - Bundled plugins that combine MCP servers and hooks
- **[Advanced Features](#8)** - Headless mode for CI/CD integration with hooks

Sources: [README.md:1-749](), Table of contents from context

---

# Page: MCP Protocol

# MCP Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



## Purpose and Scope

This document explains the Model Context Protocol (MCP), which enables Claude Code to access external tools, APIs, and real-time data sources. MCP provides standardized interfaces to services like GitHub, databases, Slack, file systems, and other external APIs.

For information about event-driven automation within Claude Code, see [Hooks System](#6.2). For persistent context storage, see [Memory (CLAUDE.md Files)](#4.1).

## What is MCP Protocol

MCP (Model Context Protocol) is a standardized protocol that allows Claude to interact with external systems without directly exposing API credentials or implementation details. Unlike Memory which stores static context, MCP provides live access to changing data.

**Key characteristics:**
- **Real-time access**: Queries return current data, not cached snapshots
- **Standardized interface**: Uniform protocol across different services
- **Isolated execution**: MCP servers run as separate processes
- **Tool-based invocation**: Exposed as callable tools within Claude's context

Sources: [README.md:228-255](), [claude_concepts_guide.md:917-922]()

## MCP Architecture

### High-Level Request Flow

```mermaid
graph TB
    User["User Request"]
    Claude["Claude Code CLI"]
    MCPLayer["MCP Layer"]
    Server1["GitHub MCP Server"]
    Server2["Database MCP Server"]
    Server3["Filesystem MCP Server"]
    API1["GitHub API"]
    DB["PostgreSQL"]
    FS["Local Filesystem"]
    
    User -->|"Query"| Claude
    Claude -->|"Route tool call"| MCPLayer
    MCPLayer -->|"list_prs"| Server1
    MCPLayer -->|"query"| Server2
    MCPLayer -->|"read_file"| Server3
    Server1 -->|"HTTP Request"| API1
    Server2 -->|"SQL Query"| DB
    Server3 -->|"File I/O"| FS
    API1 -->|"JSON Response"| Server1
    DB -->|"Result Set"| Server2
    FS -->|"File Content"| Server3
    Server1 -->|"Formatted Data"| MCPLayer
    Server2 -->|"Formatted Data"| MCPLayer
    Server3 -->|"Formatted Data"| MCPLayer
    MCPLayer -->|"Aggregated Result"| Claude
    Claude -->|"Formatted Response"| User
```

**MCP Request Lifecycle:**

```mermaid
sequenceDiagram
    participant Claude as "Claude Code"
    participant Config as ".claude/mcp.json"
    participant Server as "MCP Server Process"
    participant External as "External Service"
    
    Claude->>Config: "Load server definitions"
    Config-->>Claude: "Server commands & env"
    Claude->>Server: "Spawn process: npx @modelcontextprotocol/server-github"
    Server->>Server: "Initialize with GITHUB_TOKEN"
    Server-->>Claude: "Ready: Available tools list"
    Claude->>Claude: "Register tools as /mcp__github__*"
    Note over Claude: User invokes tool
    Claude->>Server: "Call: list_prs(repo)"
    Server->>External: "GET /repos/:owner/:repo/pulls"
    External-->>Server: "JSON: PR list"
    Server->>Server: "Parse and format"
    Server-->>Claude: "Structured PR data"
    Claude->>Claude: "Process result"
    Claude-->>Claude: "Continue conversation"
```

Sources: [claude_concepts_guide.md:924-940](), [README.md:228-255]()

### MCP Server Process Model

```mermaid
graph LR
    ClaudeCLI["claude CLI<br/>(main process)"]
    MCPManager["MCP Manager"]
    GitHub["GitHub MCP<br/>(child process)"]
    Database["Database MCP<br/>(child process)"]
    Slack["Slack MCP<br/>(child process)"]
    
    ClaudeCLI -->|"Manages"| MCPManager
    MCPManager -->|"Spawns & supervises"| GitHub
    MCPManager -->|"Spawns & supervises"| Database
    MCPManager -->|"Spawns & supervises"| Slack
    GitHub -.->|"stdio communication"| MCPManager
    Database -.->|"stdio communication"| MCPManager
    Slack -.->|"stdio communication"| MCPManager
```

Sources: [claude_concepts_guide.md:941-957]()

## MCP Server Types

### Available Servers

| Server | Package | Purpose | Authentication | Common Tools |
|--------|---------|---------|----------------|--------------|
| **GitHub** | `@modelcontextprotocol/server-github` | Repository management | `GITHUB_TOKEN` | `list_prs`, `get_pr`, `create_issue`, `list_files`, `search_code` |
| **Database** | `@modelcontextprotocol/server-database` | SQL queries | `DATABASE_URL` | `query`, `insert`, `update`, `schema` |
| **Filesystem** | `@modelcontextprotocol/server-filesystem` | File operations | OS permissions | `read_file`, `write_file`, `list_directory`, `search` |
| **Slack** | `@modelcontextprotocol/server-slack` | Team messaging | `SLACK_TOKEN` | `send_message`, `list_channels`, `get_history` |
| **Memory** | `@modelcontextprotocol/server-memory` | Persistent storage | Local | `store`, `retrieve`, `delete`, `list` |

Sources: [claude_concepts_guide.md:979-989](), [README.md:228-255]()

### Tool Naming Convention

MCP tools are invoked using the format: `/mcp__<server>__<tool>`

**Examples:**
- `/mcp__github__list_prs` - List pull requests
- `/mcp__github__get_pr` - Get specific PR details
- `/mcp__database__query` - Execute SQL query
- `/mcp__filesystem__read_file` - Read file content
- `/mcp__slack__send_message` - Send Slack message

Sources: [README.md:250-254](), [claude_concepts_guide.md:1012-1050]()

## Configuration Structure

### Basic Configuration File

MCP servers are configured in `.claude/mcp.json` or `~/.claude/mcp.json`:

```json
{
  "mcpServers": {
    "server-name": {
      "command": "npx",
      "args": ["@package/server-name"],
      "env": {
        "ENV_VAR": "${ENV_VAR}"
      }
    }
  }
}
```

**Configuration fields:**
- `command` - Executable to spawn server process (typically `npx`)
- `args` - Arguments passed to command (package name and options)
- `env` - Environment variables passed to server process

Sources: [claude_concepts_guide.md:993-1010]()

### GitHub MCP Configuration

Example from repository at [05-mcp/github-mcp.json]():

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    }
  }
}
```

**Available GitHub tools:**

| Tool | Parameters | Purpose |
|------|------------|---------|
| `list_prs` | `repo`, `state?`, `last?` | List PRs (open/closed/all) |
| `get_pr` | `repo`, `number` | Get PR details with diff |
| `create_pr` | `repo`, `title`, `body`, `head`, `base` | Create new PR |
| `merge_pr` | `repo`, `number`, `method?` | Merge PR to base branch |
| `list_issues` | `repo`, `state?` | List issues |
| `create_issue` | `repo`, `title`, `body` | Create new issue |
| `list_files` | `repo`, `path?` | Get repository file tree |
| `get_file_content` | `repo`, `path` | Read file content |
| `search_code` | `query`, `repo?` | Search across codebase |

Sources: [claude_concepts_guide.md:993-1054]()

### Database MCP Configuration

Example from repository at [05-mcp/database-mcp.json]():

```json
{
  "mcpServers": {
    "database": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-database"],
      "env": {
        "DATABASE_URL": "postgresql://user:pass@localhost:5432/dbname"
      }
    }
  }
}
```

**Database URL formats:**
- PostgreSQL: `postgresql://user:pass@host:port/database`
- MySQL: `mysql://user:pass@host:port/database`
- SQLite: `sqlite:///path/to/database.db`

Sources: [claude_concepts_guide.md:1056-1094]()

### Filesystem MCP Configuration

Example from repository at [05-mcp/filesystem-mcp.json]():

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": [
        "@modelcontextprotocol/server-filesystem",
        "/allowed/base/path"
      ]
    }
  }
}
```

**Security note:** Filesystem server restricts operations to the base path specified in `args`. This prevents access to files outside the allowed directory tree.

Sources: [claude_concepts_guide.md:1142-1167]()

### Multi-Server Configuration

Example from repository at [05-mcp/multi-mcp.json]():

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    },
    "database": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-database"],
      "env": {
        "DATABASE_URL": "${DATABASE_URL}"
      }
    },
    "slack": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-slack"],
      "env": {
        "SLACK_TOKEN": "${SLACK_BOT_TOKEN}"
      }
    }
  }
}
```

Sources: [README.md:238]()

### Configuration Hierarchy

```mermaid
graph TD
    CLI["CLI Flag:<br/>--mcp-config"]
    ProjectConfig[".claude/mcp.json"]
    UserConfig["~/.claude/mcp.json"]
    Strict["--strict-mcp-config flag"]
    
    CLI -->|"Highest priority"| Load
    Load["MCP Server Loading"]
    CLI -.->|"If not specified"| ProjectConfig
    ProjectConfig -.->|"If not found"| UserConfig
    Strict -->|"Disables hierarchy"| CLI
    
    Load --> Spawn["Spawn server processes"]
    Spawn --> Register["Register tools in Claude context"]
```

**Priority order:**
1. `--mcp-config <path>` CLI flag (explicit file)
2. `.claude/mcp.json` (project-level)
3. `~/.claude/mcp.json` (user-level)

When `--strict-mcp-config` is used with `--mcp-config`, only the explicitly specified file is loaded.

Sources: [10-cli/README.md:196-211]()

## Command Interface

### Invoking MCP Tools

MCP tools appear as slash commands in Claude Code using the naming pattern `/mcp__<server>__<tool>`:

```mermaid
graph LR
    User["User types:<br/>/mcp__github__get_pr 456"]
    Parser["Command Parser"]
    MCPRouter["MCP Router"]
    GitHubServer["GitHub MCP Server"]
    API["GitHub API"]
    
    User --> Parser
    Parser -->|"Parse: server='github'<br/>tool='get_pr'<br/>args=[456]"| MCPRouter
    MCPRouter -->|"Call get_pr(456)"| GitHubServer
    GitHubServer -->|"GET /pulls/456"| API
    API -->|"PR data JSON"| GitHubServer
    GitHubServer -->|"Formatted result"| MCPRouter
    MCPRouter -->|"Display in context"| User
```

**Example invocations:**

```
# List pull requests
/mcp__github__list_prs

# Get specific PR with diff
/mcp__github__get_pr 456

# Query database
/mcp__database__query SELECT * FROM users WHERE active = true

# Read file
/mcp__filesystem__read_file src/main.ts

# Send Slack message
/mcp__slack__send_message #general "Deployment complete"
```

Sources: [README.md:250-254](), [claude_concepts_guide.md:1012-1094]()

### Natural Language Invocation

Claude can automatically invoke MCP tools based on context:

```
User: "Show me the open PRs for this repository"

Claude: I'll fetch the open pull requests for you.
        [Automatically invokes /mcp__github__list_prs]
        
        Found 3 open PRs:
        1. #456 - Add dark mode support (@alice)
        2. #457 - Fix memory leak in cache (@bob)
        3. #458 - Update dependencies (@charlie)
```

Claude determines appropriate tool usage based on:
- Tool descriptions in server metadata
- User request semantics
- Available context and parameters

Sources: [claude_concepts_guide.md:1096-1135]()

## CLI Integration

### MCP Configuration Flags

| Flag | Purpose | Example |
|------|---------|---------|
| `--mcp-config` | Specify MCP config file | `claude --mcp-config ./mcp.json` |
| `--strict-mcp-config` | Only use specified config | `claude --strict-mcp-config --mcp-config ./prod-mcp.json` |

**Loading behavior:**

```mermaid
graph TD
    Start["claude command"]
    CheckFlag{"--mcp-config<br/>specified?"}
    Strict{"--strict-mcp-config?"}
    LoadCLI["Load specified file"]
    CheckProject{"Project<br/>.claude/mcp.json<br/>exists?"}
    CheckUser{"User<br/>~/.claude/mcp.json<br/>exists?"}
    LoadProject["Load project config"]
    LoadUser["Load user config"]
    NoConfig["No MCP servers"]
    Merge["Merge configurations"]
    Done["MCP servers ready"]
    
    Start --> CheckFlag
    CheckFlag -->|"Yes"| Strict
    CheckFlag -->|"No"| CheckProject
    Strict -->|"Yes"| LoadCLI
    Strict -->|"No"| LoadCLI
    LoadCLI --> Done
    CheckProject -->|"Yes"| LoadProject
    CheckProject -->|"No"| CheckUser
    CheckUser -->|"Yes"| LoadUser
    CheckUser -->|"No"| NoConfig
    LoadProject --> Merge
    LoadUser --> Merge
    Merge --> Done
```

Sources: [10-cli/README.md:196-211]()

### Print Mode with MCP

Using MCP in non-interactive print mode:

```bash
# Query GitHub PRs in print mode
claude -p --mcp-config ./github-mcp.json "list all open PRs"

# Database query with JSON output
claude -p --output-format json \
  --mcp-config ./db-mcp.json \
  "SELECT * FROM users WHERE created_at > NOW() - INTERVAL '1 day'"

# Strict mode for production
claude -p --strict-mcp-config \
  --mcp-config ./production-mcp.json \
  "check deployment status"
```

Sources: [10-cli/README.md:203-211]()

## Common Usage Patterns

### Pattern 1: GitHub PR Review Workflow

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant GitHubMCP as "GitHub MCP"
    participant CodeReviewer as "Code Reviewer Subagent"
    
    User->>Claude: "Review PR #456"
    Claude->>GitHubMCP: "/mcp__github__get_pr 456"
    GitHubMCP-->>Claude: "PR data with diff"
    Claude->>Claude: "Analyze PR metadata"
    Claude->>CodeReviewer: "Delegate: Review this diff"
    CodeReviewer->>CodeReviewer: "Analyze code changes"
    CodeReviewer-->>Claude: "Review findings"
    Claude->>Claude: "Synthesize review"
    Claude-->>User: "Complete PR review with recommendations"
```

**Example interaction:**

```
User: Review PR #456 for security issues and performance

Claude: I'll fetch and review the PR.

[Fetches PR via GitHub MCP]
PR #456: Add user authentication
Author: @alice
Files changed: 8 (+245, -67)

[Delegates to code-reviewer subagent]

Review Summary:

Security Issues:
1. HIGH: JWT secret hardcoded in auth.ts:23
2. MEDIUM: Password hashing rounds too low (bcrypt.ts:15)

Performance Issues:
1. MEDIUM: N+1 query in user loading (user-service.ts:89)

Recommendations:
- Move JWT secret to environment variable
- Increase bcrypt rounds to 12
- Add database query batching
```

Sources: [README.md:613-627](), [claude_concepts_guide.md:1096-1135]()

### Pattern 2: Database Query and Reporting

```mermaid
graph TB
    Query["User: Generate daily sales report"]
    FetchDB["MCP Database Query:<br/>SELECT date, SUM(amount)<br/>FROM orders<br/>WHERE created_at > NOW() - INTERVAL '1 day'"]
    Process["Process Results:<br/>Calculate totals,<br/>trends, averages"]
    Format["Format Report:<br/>Markdown table<br/>with visualizations"]
    Store["Optional: Store report<br/>via Filesystem MCP"]
    Notify["Optional: Send notification<br/>via Slack MCP"]
    
    Query --> FetchDB
    FetchDB --> Process
    Process --> Format
    Format --> Store
    Format --> Notify
```

**Multi-MCP workflow example:**

```
User: Generate and share daily sales report

Claude: I'll query sales data and create a report.

[Via Database MCP]
Query: Daily sales summary
Results: 247 orders, $12,450 revenue

[Processing]
- Average order value: $50.40
- Top category: Electronics (42%)
- Growth vs yesterday: +8.5%

[Via Filesystem MCP]
Saved report to: reports/daily-sales-2025-01-15.md

[Via Slack MCP]
Posted summary to #sales-reports channel

Report complete and shared with team.
```

Sources: [claude_concepts_guide.md:1096-1141]()

### Pattern 3: CI/CD Integration

```bash
#!/bin/bash
# ci-deploy-check.sh

# Check if deployment is safe
claude -p \
  --mcp-config ./production-mcp.json \
  --max-turns 3 \
  --output-format json \
  "Query database for active incidents. \
   Check GitHub for open critical bugs. \
   Return { safe: boolean, reason: string }"
```

**Response processing:**

```bash
RESULT=$(./ci-deploy-check.sh)

if echo "$RESULT" | jq -e '.safe == false' > /dev/null; then
  echo "❌ Deployment blocked"
  echo "$RESULT" | jq -r '.reason'
  exit 1
fi

echo "✅ Deployment approved"
```

Sources: [10-cli/README.md:305-363]()

### Pattern 4: Filesystem Operations with Safety

```mermaid
graph TD
    Read["Read files via<br/>Filesystem MCP"]
    Analyze["Analyze code patterns"]
    Memory["Check against<br/>CLAUDE.md standards"]
    Decide{"Changes needed?"}
    NoChange["Report analysis only"]
    WriteCheck["Check write permissions"]
    ValidateHook["Run PreToolUse:Write hook"]
    Write["Write changes via<br/>Filesystem MCP"]
    PostHook["Run PostToolUse:Write hook"]
    Complete["Report completion"]
    
    Read --> Analyze
    Analyze --> Memory
    Memory --> Decide
    Decide -->|"No"| NoChange
    Decide -->|"Yes"| WriteCheck
    WriteCheck --> ValidateHook
    ValidateHook --> Write
    Write --> PostHook
    PostHook --> Complete
```

**Read-only mode for safety:**

```bash
# Analyze without modifications
claude --permission-mode plan \
  --mcp-config ./filesystem-mcp.json \
  --tools "Read,Grep,Glob" \
  "Analyze codebase structure and generate architecture diagram"
```

Sources: [10-cli/README.md:468-484](), [README.md:406-417]()

## MCP vs Memory Decision Matrix

| Consideration | Use MCP | Use Memory |
|---------------|---------|------------|
| **Data freshness** | Real-time, frequently changing | Static, infrequently changing |
| **Data source** | External API or database | Project knowledge, preferences |
| **Query pattern** | On-demand queries | Always loaded in context |
| **Examples** | PR list, live metrics, current data | Coding standards, architecture docs |
| **Performance** | Network/API latency per query | No latency, loaded at startup |
| **Cost** | API rate limits, usage fees | No ongoing cost |
| **Persistence** | Data lives in external system | Data lives in CLAUDE.md files |

**Decision flowchart:**

```mermaid
graph TD
    Q1["Need external data?"]
    Q2["Data changes frequently?"]
    Q3["Need real-time accuracy?"]
    UseMCP["Use MCP Protocol"]
    UseMemory["Use Memory (CLAUDE.md)"]
    
    Q1 -->|"No"| UseMemory
    Q1 -->|"Yes"| Q2
    Q2 -->|"No"| UseMemory
    Q2 -->|"Yes"| Q3
    Q3 -->|"Yes"| UseMCP
    Q3 -->|"No"| UseMemory
```

Sources: [claude_concepts_guide.md:1168-1184](), [README.md:58-70]()

## Troubleshooting

### MCP Server Connection Issues

**Problem:** MCP server fails to connect

```
Error: Failed to connect to MCP server: github
```

**Diagnosis steps:**

1. **Verify configuration file exists:**
   ```bash
   cat .claude/mcp.json
   ```

2. **Check environment variables:**
   ```bash
   echo $GITHUB_TOKEN
   echo $DATABASE_URL
   ```

3. **Test server package installation:**
   ```bash
   npx @modelcontextprotocol/server-github --version
   ```

4. **Check server logs:**
   MCP servers output logs to stderr. Run with `--verbose` for debugging:
   ```bash
   claude --verbose --mcp-config ./mcp.json
   ```

Sources: [README.md:684-702]()

### Authentication Failures

**Problem:** MCP tool returns authentication error

```
GitHub API Error: 401 Unauthorized
```

**Solutions:**

1. **Verify token validity:**
   ```bash
   curl -H "Authorization: token $GITHUB_TOKEN" \
     https://api.github.com/user
   ```

2. **Check token permissions:**
   GitHub tokens need appropriate scopes:
   - `repo` - Full repository access
   - `read:org` - Organization data (for org repos)
   - `workflow` - GitHub Actions (if needed)

3. **Regenerate token:**
   If token is expired or revoked, generate new one at:
   `https://github.com/settings/tokens`

4. **Update configuration:**
   ```bash
   export GITHUB_TOKEN="new_token_here"
   # Restart Claude Code to reload environment
   ```

Sources: [10-cli/README.md:554-562]()

### Tool Not Found

**Problem:** MCP tool command not recognized

```
Unknown command: /mcp__github__list_prs
```

**Diagnosis:**

1. **Check MCP server loaded:**
   ```bash
   # In Claude Code, list available tools
   /tools
   ```
   Look for entries starting with `mcp__`

2. **Verify configuration format:**
   ```json
   {
     "mcpServers": {
       "github": {
         "command": "npx",
         "args": ["@modelcontextprotocol/server-github"]
       }
     }
   }
   ```

3. **Check server name matches:**
   Server name in config must match tool prefix:
   - Config: `"github"` → Tool: `/mcp__github__*`
   - Config: `"gh"` → Tool: `/mcp__gh__*`

Sources: [README.md:684-702]()

### Rate Limiting

**Problem:** API rate limits exceeded

```
GitHub API Error: 403 Rate limit exceeded
```

**Solutions:**

1. **Check rate limit status:**
   ```bash
   curl -H "Authorization: token $GITHUB_TOKEN" \
     https://api.github.com/rate_limit
   ```

2. **Use authenticated requests:**
   Authenticated requests have higher limits (5000/hour vs 60/hour)

3. **Implement caching:**
   Cache frequently accessed data in Memory:
   ```markdown
   # CLAUDE.md
   ## Recent PR List (cached 2025-01-15 10:30)
   - PR #456: Add dark mode
   - PR #457: Fix memory leak
   ```

4. **Batch operations:**
   Combine multiple queries into single MCP calls when possible

Sources: [claude_concepts_guide.md:979-989]()

### Permission Errors

**Problem:** MCP server cannot access resource

```
Filesystem Error: EACCES: permission denied, read '/root/file.txt'
```

**Solutions:**

1. **Check filesystem base path:**
   Filesystem MCP restricts access to configured path:
   ```json
   {
     "filesystem": {
       "args": [
         "@modelcontextprotocol/server-filesystem",
         "/home/user/projects"
       ]
     }
   }
   ```

2. **Verify file permissions:**
   ```bash
   ls -la /path/to/file
   chmod 644 /path/to/file  # If needed
   ```

3. **Check database credentials:**
   Test connection directly:
   ```bash
   psql $DATABASE_URL -c "SELECT 1"
   ```

Sources: [claude_concepts_guide.md:1142-1167]()

### Configuration Conflicts

**Problem:** Multiple MCP configurations conflicting

**Resolution hierarchy:**
1. CLI flag `--mcp-config` (highest priority)
2. Project `.claude/mcp.json`
3. User `~/.claude/mcp.json`

**Use strict mode to isolate:**
```bash
claude --strict-mcp-config --mcp-config ./specific-mcp.json
```

This prevents loading any other MCP configuration files.

Sources: [10-cli/README.md:196-211]()

## Related Documentation

- For event-driven automation, see [Hooks System](#6.2)
- For persistent context, see [Memory (CLAUDE.md Files)](#4.1)
- For CLI flags and options, see [CLI Interface](#2.1)
- For complete integration examples, see [Complete Workflow Integration](#10.4)

Sources: [README.md:1-749](), [LEARNING-ROADMAP.md:1-529]()

---

# Page: Hooks System

# Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-hooks/README.md](06-hooks/README.md)
- [06-hooks/context-tracker-tiktoken.py](06-hooks/context-tracker-tiktoken.py)
- [06-hooks/context-tracker.py](06-hooks/context-tracker.py)
- [08-checkpoints/checkpoint-examples.md](08-checkpoints/checkpoint-examples.md)
- [09-advanced-features/config-examples.json](09-advanced-features/config-examples.json)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



The Hooks System provides event-driven automation in Claude Code through shell commands or LLM prompts that execute automatically in response to specific events during a session. Hooks enable validation, permission management, formatting, security scanning, and custom workflow automation.

For user-invoked automation, see [Slash Commands](#3.1). For auto-invoked capabilities based on context, see [Skills System](#5.1). For external tool integration, see [MCP Protocol](#6.1).

**Sources:** [06-hooks/README.md:1-10]()

---

## Architecture & Core Concepts

### System Overview

The Hooks System operates as an event interceptor in the Claude Code execution pipeline, receiving JSON input via stdin and communicating results through exit codes and JSON stdout output.

**Hooks System Architecture**

```mermaid
graph TB
    User["User Input"]
    CLI["Claude CLI"]
    Context["Context Layer"]
    Agent["Main Agent"]
    EventBus["Event Bus"]
    
    Settings["settings.json<br/>settings.local.json"]
    HookEngine["Hook Engine"]
    CommandHook["Command Hook<br/>(Shell Script)"]
    PromptHook["Prompt Hook<br/>(LLM Evaluation)"]
    
    User -->|"Submit prompt"| CLI
    CLI --> Context
    Context --> Agent
    Agent -->|"Fires events"| EventBus
    
    EventBus -->|"PreToolUse"| HookEngine
    EventBus -->|"PostToolUse"| HookEngine
    EventBus -->|"UserPromptSubmit"| HookEngine
    EventBus -->|"Stop"| HookEngine
    EventBus -->|"SessionStart"| HookEngine
    EventBus -->|"9 event types"| HookEngine
    
    Settings -->|"Load config"| HookEngine
    
    HookEngine -->|"JSON stdin"| CommandHook
    CommandHook -->|"Exit code + JSON stdout"| HookEngine
    
    HookEngine -->|"Context + prompt"| PromptHook
    PromptHook -->|"LLM decision"| HookEngine
    
    HookEngine -->|"Allow/Block/Modify"| Agent
```

**Sources:** [06-hooks/README.md:7-19](), [README.md:258-295]()

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| **Configuration Files** | `~/.claude/settings.json`, `.claude/settings.json`, `.claude/settings.local.json` | Define hook triggers and commands |
| **Hook Scripts** | `~/.claude/hooks/`, `.claude/hooks/` | Executable scripts that implement hook logic |
| **Event Bus** | Internal to Claude Code | Fires events at specific execution points |
| **Hook Engine** | Internal to Claude Code | Manages hook execution, deduplication, parallelization |
| **JSON Protocol** | stdin/stdout | Communication interface between Claude and hooks |

**Sources:** [06-hooks/README.md:17-24]()

---

## Hook Events

Claude Code supports **9 hook events** that fire at different points in the execution pipeline.

### Event Reference Table

| Event | Fires When | Supports Matchers | Can Block | Typical Use Cases |
|-------|-----------|-------------------|-----------|-------------------|
| `PreToolUse` | After Claude creates tool parameters, before processing | Yes (tool names) | Yes | Input validation, path sanitization, permission checks |
| `PermissionRequest` | Permission dialog is about to be shown | Yes (tool names) | Yes | Auto-approve safe operations, auto-deny dangerous ones |
| `PostToolUse` | Immediately after tool completes | Yes (tool names) | Yes | Code formatting, security scanning, adding context feedback |
| `Notification` | When a notification is sent | Yes (notification types) | No | Custom notification routing, logging |
| `UserPromptSubmit` | Before user prompt is processed by Claude | No | Yes | Prompt validation, dangerous pattern blocking |
| `Stop` | After Claude finishes responding | No | Yes | Task completion validation, coverage checks |
| `SubagentStop` | After a subagent completes its task | No | Yes | Subagent output validation, quality checks |
| `PreCompact` | Before transcript compaction operation | Yes (manual/auto) | No | Backup, analysis before context reduction |
| `SessionStart` | Session begins or resumes | Yes (startup/resume/clear/compact) | No | Environment setup, variable persistence |
| `SessionEnd` | Session terminates | No | No | Cleanup, final logging, notifications |

**Sources:** [06-hooks/README.md:66-81]()

### Event Execution Flow

**Tool Execution Lifecycle with Hooks**

```mermaid
sequenceDiagram
    participant Claude
    participant EventBus as "Event Bus"
    participant PreHook as "PreToolUse Hook"
    participant Tool as "Tool (Write/Bash/etc)"
    participant PostHook as "PostToolUse Hook"
    
    Claude->>EventBus: Tool parameters ready
    EventBus->>PreHook: JSON input via stdin
    PreHook->>PreHook: Validate parameters
    PreHook->>EventBus: Exit code + JSON output
    
    alt Exit 2 (Block)
        EventBus->>Claude: Tool blocked, show error
    else Exit 0 (Allow)
        EventBus->>Tool: Execute tool
        Tool->>Tool: Perform action
        Tool->>EventBus: Tool result
        EventBus->>PostHook: JSON input via stdin
        PostHook->>PostHook: Verify result
        PostHook->>EventBus: Exit code + JSON output
        alt Block decision
            EventBus->>Claude: Add feedback to context
        else Continue
            EventBus->>Claude: Continue normally
        end
    end
```

**Sources:** [06-hooks/README.md:82-194]()

---

## Configuration System

### Configuration Hierarchy

Hooks are configured in JSON settings files with a three-tier precedence system:

```mermaid
graph LR
    User["~/.claude/settings.json<br/>(User Global)"]
    Project[".claude/settings.json<br/>(Project)"]
    Local[".claude/settings.local.json<br/>(Local Override)"]
    
    User -->|"Lowest priority"| Merge["Merged Configuration"]
    Project -->|"Higher priority"| Merge
    Local -->|"Highest priority"| Merge
    
    Merge --> Engine["Hook Engine"]
```

**Sources:** [06-hooks/README.md:17-24]()

### Configuration Structure

**Basic Hook Configuration Schema**

```json
{
  "hooks": {
    "EventName": [
      {
        "matcher": "ToolPattern",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/script.sh",
            "timeout": 60
          }
        ]
      }
    ]
  }
}
```

**Configuration Fields Reference**

| Field | Required | Type | Description | Example |
|-------|----------|------|-------------|---------|
| `matcher` | Yes | String | Pattern to match tool/notification types | `"Write"`, `"Edit\|Write"`, `"*"`, `"mcp__memory__.*"` |
| `hooks` | Yes | Array | List of hook definitions | `[{...}]` |
| `type` | Yes | String | Hook type: `"command"` or `"prompt"` | `"command"` |
| `command` | Required for command hooks | String | Shell command to execute | `"python3 $CLAUDE_PROJECT_DIR/.claude/hooks/validate.py"` |
| `prompt` | Required for prompt hooks | String | Prompt for LLM evaluation | `"Verify all tasks complete"` |
| `timeout` | No | Integer | Timeout in seconds (default 60) | `30` |

**Sources:** [06-hooks/README.md:25-55]()

### Matcher Patterns

Matchers use case-sensitive pattern matching to determine which hooks fire for which events:

| Pattern Type | Syntax | Example | Matches |
|--------------|--------|---------|---------|
| Exact string | `"ToolName"` | `"Write"` | Only the `Write` tool |
| Regex pattern | `"Tool1\|Tool2"` | `"Edit\|Write"` | Either `Edit` or `Write` tools |
| Wildcard | `"*"` or `""` | `"*"` | All tools |
| MCP tools | `"mcp__server__pattern"` | `"mcp__memory__.*"` | All tools from `memory` MCP server |

**Common Tool Names:**
- File operations: `Write`, `Edit`, `Read`, `Glob`, `Grep`
- Execution: `Bash`, `Task`
- Web: `WebFetch`, `WebSearch`
- MCP: `mcp__<server>__<tool>`

**Sources:** [06-hooks/README.md:56-106]()

### Configuration Examples

**Multi-Hook Configuration with Different Events**

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-bash.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR/.claude/hooks/format-code.sh\"",
            "timeout": 30
          },
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/security-scan.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-prompt.py\""
          }
        ]
      }
    ],
    "SessionStart": [
      {
        "matcher": "startup",
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR/.claude/hooks/session-init.sh\""
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "prompt",
            "prompt": "Verify all tasks are complete before stopping.",
            "timeout": 30
          }
        ]
      }
    ]
  }
}
```

**Sources:** [06-hooks/README.md:731-798]()

---

## Input/Output Protocol

### JSON Input Structure

All hooks receive event data via **stdin** in JSON format. The structure varies by event type but includes common fields:

**Standard Input Schema**

```json
{
  "session_id": "abc123...",
  "transcript_path": "/path/to/transcript.jsonl",
  "cwd": "/current/working/directory",
  "permission_mode": "default",
  "hook_event_name": "PreToolUse",
  "tool_name": "Write",
  "tool_input": {
    "file_path": "/path/to/file.js",
    "content": "..."
  },
  "tool_use_id": "toolu_01ABC123..."
}
```

**Common Input Fields**

| Field | Always Present | Description |
|-------|----------------|-------------|
| `session_id` | Yes | Unique session identifier |
| `transcript_path` | Yes | Path to conversation transcript JSONL file |
| `cwd` | Yes | Current working directory |
| `permission_mode` | Yes | Current permission mode (`default`, `readonly`, etc.) |
| `hook_event_name` | Yes | Name of the event that triggered this hook |
| `tool_name` | Tool events only | Name of the tool being executed |
| `tool_input` | Tool events only | Tool-specific input parameters |
| `tool_use_id` | Tool events only | Unique identifier for this tool invocation |

**Sources:** [06-hooks/README.md:206-234]()

### Exit Codes

Hook scripts communicate results through POSIX exit codes:

| Exit Code | Meaning | Hook Engine Behavior |
|-----------|---------|---------------------|
| **0** | Success/Continue | Parse JSON from stdout, apply modifications |
| **2** | Blocking error | Block operation, display stderr as error to user |
| **Other** | Non-blocking error | Continue operation, log stderr in verbose mode |

**Sources:** [06-hooks/README.md:228-234]()

### JSON Output Structure

When a hook exits with code 0, the Hook Engine parses JSON from **stdout**:

**Standard Output Schema**

```json
{
  "continue": true,
  "stopReason": "Optional message if stopping",
  "suppressOutput": false,
  "systemMessage": "Optional warning message",
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "allow",
    "permissionDecisionReason": "File is in allowed directory",
    "updatedInput": {
      "file_path": "/modified/path.js"
    }
  }
}
```

**Output Fields by Event Type**

| Event | Available Output Fields | Purpose |
|-------|------------------------|---------|
| `PreToolUse` | `permissionDecision`, `permissionDecisionReason`, `updatedInput` | Control execution, modify parameters |
| `PostToolUse` | `decision: "block"`, `additionalContext` | Block tool or add feedback to Claude |
| `UserPromptSubmit` | `decision: "block"`, `reason`, `additionalContext` | Block prompts, add context |
| `Stop` / `SubagentStop` | `decision: "approve"`, `reason`, `continue`, `stopReason` | Validate completion |

**Sources:** [06-hooks/README.md:235-253](), [06-hooks/README.md:108-165]()

---

## Hook Types

### Command Hooks

Command hooks execute shell scripts or programs. They are the most common hook type.

**Command Hook Data Flow**

```mermaid
graph LR
    Event["Event Fired"]
    Engine["Hook Engine"]
    Script["Shell Script"]
    Stdin["JSON via stdin"]
    Process["Script Logic"]
    Stdout["JSON via stdout"]
    Exit["Exit Code"]
    
    Event --> Engine
    Engine --> Stdin
    Stdin --> Script
    Script --> Process
    Process --> Stdout
    Process --> Exit
    Stdout --> Engine
    Exit --> Engine
    Engine --> Decision["Allow/Block/Modify"]
```

**Example Command Hook Configuration**

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-bash.py\"",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

**Sources:** [06-hooks/README.md:296-350]()

### Prompt Hooks

Prompt hooks use LLM evaluation for intelligent decision-making. They are only supported for `Stop` and `SubagentStop` events.

**Prompt Hook Configuration**

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "prompt",
            "prompt": "Review if all tasks are complete. Return your decision.",
            "timeout": 30
          }
        ]
      }
    ]
  }
}
```

**LLM Response Schema**

```json
{
  "decision": "approve",
  "reason": "All tasks completed successfully",
  "continue": false,
  "stopReason": "Task complete"
}
```

**Sources:** [06-hooks/README.md:264-294](), [06-hooks/README.md:465-481]()

---

## Environment & Execution Context

### Environment Variables

Hooks execute with Claude Code's environment plus hook-specific variables:

| Variable | Available To | Description | Example |
|----------|--------------|-------------|---------|
| `CLAUDE_PROJECT_DIR` | All hooks | Absolute path to project root | `/home/user/myproject` |
| `CLAUDE_ENV_FILE` | `SessionStart` only | File path for persisting environment variables | `/tmp/claude-env-xyz.sh` |
| `CLAUDE_CODE_REMOTE` | All hooks | Set to `"true"` if running in web environment | `"true"` or `""` |
| `${CLAUDE_PLUGIN_ROOT}` | Plugin hooks only | Path to plugin directory | `~/.claude/plugins/pr-review` |

**SessionStart Variable Persistence Example**

```bash
#!/bin/bash
# session-init.sh
if [ -n "$CLAUDE_ENV_FILE" ]; then
  echo 'export NODE_ENV=development' >> "$CLAUDE_ENV_FILE"
  echo 'export DATABASE_URL=postgresql://localhost/dev' >> "$CLAUDE_ENV_FILE"
fi
exit 0
```

**Sources:** [06-hooks/README.md:254-262](), [06-hooks/README.md:189-203]()

### Execution Properties

| Property | Behavior |
|----------|----------|
| **Timeout** | 60 seconds default, configurable per hook via `timeout` field |
| **Parallelization** | All matching hooks for an event run in parallel |
| **Deduplication** | Identical commands are deduplicated (run once per unique command string) |
| **Working Directory** | Hooks execute in the current working directory (`cwd` in JSON input) |
| **Environment** | Inherits Claude Code's environment variables |

**Sources:** [06-hooks/README.md:800-808]()

---

## Code Entity Reference

### File System Locations

**Hook Configuration and Scripts Mapping**

```mermaid
graph TB
    subgraph "User Home Directory"
        UserSettings["~/.claude/settings.json<br/>(User global config)"]
        UserHooks["~/.claude/hooks/<br/>(User global scripts)"]
    end
    
    subgraph "Project Directory"
        ProjSettings[".claude/settings.json<br/>(Project config, committed)"]
        LocalSettings[".claude/settings.local.json<br/>(Local config, gitignored)"]
        ProjHooks[".claude/hooks/<br/>(Project scripts)"]
    end
    
    subgraph "Example Hooks in Repo"
        ContextTracker["06-hooks/context-tracker.py"]
        ContextTrackerTik["06-hooks/context-tracker-tiktoken.py"]
        FormatCode["06-hooks/format-code.sh"]
        PreCommit["06-hooks/pre-commit.sh"]
        SecurityScan["06-hooks/security-scan.sh"]
    end
    
    UserSettings -->|"References"| UserHooks
    ProjSettings -->|"References"| ProjHooks
    LocalSettings -->|"Overrides"| ProjSettings
    
    ContextTracker -.->|"Copy to"| UserHooks
    FormatCode -.->|"Copy to"| ProjHooks
```

**Sources:** [06-hooks/README.md:17-24](), [README.md:273-286]()

### Key Code Symbols

The hooks system references these tool names in matchers (from Claude Code's internal tool registry):

| Tool Category | Tool Names |
|---------------|------------|
| **File Operations** | `Write`, `Edit`, `Read`, `Glob`, `Grep` |
| **Execution** | `Bash`, `Task` |
| **Web** | `WebFetch`, `WebSearch` |
| **Git** | Invoked via `Bash` tool with git commands |
| **MCP Tools** | Pattern: `mcp__<server_name>__<tool_name>` |

**Sources:** [06-hooks/README.md:105]()

---

## Example Implementations

### Example 1: Bash Command Validator (PreToolUse)

This hook blocks dangerous bash commands before execution.

**Implementation: validate-bash.py**

```python
#!/usr/bin/env python3
import json
import sys
import re

BLOCKED_PATTERNS = [
    (r"\brm\s+-rf\s+/", "Blocking dangerous rm -rf / command"),
    (r"\bsudo\s+rm", "Blocking sudo rm command"),
]

def main():
    input_data = json.load(sys.stdin)

    tool_name = input_data.get("tool_name", "")
    if tool_name != "Bash":
        sys.exit(0)

    command = input_data.get("tool_input", {}).get("command", "")

    for pattern, message in BLOCKED_PATTERNS:
        if re.search(pattern, command):
            print(message, file=sys.stderr)
            sys.exit(2)  # Exit 2 = blocking error

    sys.exit(0)

if __name__ == "__main__":
    main()
```

**Configuration in settings.json**

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-bash.py\""
          }
        ]
      }
    ]
  }
}
```

**Sources:** [06-hooks/README.md:296-349]()

### Example 2: Security Scanner (PostToolUse)

This hook scans code files for hardcoded secrets after write operations.

**Implementation: security-scan.py**

```python
#!/usr/bin/env python3
import json
import sys
import re

SECRET_PATTERNS = [
    (r"password\s*=\s*['\"][^'\"]+['\"]", "Potential hardcoded password"),
    (r"api[_-]?key\s*=\s*['\"][^'\"]+['\"]", "Potential hardcoded API key"),
]

def main():
    input_data = json.load(sys.stdin)

    tool_name = input_data.get("tool_name", "")
    if tool_name not in ["Write", "Edit"]:
        sys.exit(0)

    tool_input = input_data.get("tool_input", {})
    content = tool_input.get("content", "") or tool_input.get("new_string", "")
    file_path = tool_input.get("file_path", "")

    warnings = []
    for pattern, message in SECRET_PATTERNS:
        if re.search(pattern, content, re.IGNORECASE):
            warnings.append(message)

    if warnings:
        output = {
            "hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": f"Security warnings for {file_path}: " + "; ".join(warnings)
            }
        }
        print(json.dumps(output))

    sys.exit(0)

if __name__ == "__main__":
    main()
```

**Sources:** [06-hooks/README.md:351-395]()

### Example 3: Context Usage Tracker (Hook Pairs)

This implementation uses two hooks working together: `UserPromptSubmit` saves the pre-request token count, and `Stop` calculates the delta.

**Architecture of Hook Pairing**

```mermaid
sequenceDiagram
    participant User
    participant EventBus as "Event Bus"
    participant PreHook as "UserPromptSubmit Hook<br/>(context-tracker.py)"
    participant Claude
    participant PostHook as "Stop Hook<br/>(context-tracker.py)"
    participant TempFile as "Temp State File<br/>(/tmp/claude-context-{session_id}.json)"
    
    User->>EventBus: Submit prompt
    EventBus->>PreHook: Fire UserPromptSubmit
    PreHook->>PreHook: Count tokens in transcript
    PreHook->>TempFile: Save {"pre_tokens": N}
    PreHook->>EventBus: Exit 0
    EventBus->>Claude: Process prompt
    Claude->>Claude: Generate response
    Claude->>EventBus: Finished responding
    EventBus->>PostHook: Fire Stop
    PostHook->>TempFile: Read {"pre_tokens": N}
    PostHook->>PostHook: Count tokens in transcript
    PostHook->>PostHook: Calculate delta
    PostHook->>PostHook: Print usage to stderr
    PostHook->>EventBus: Exit 0
```

**Key Implementation Functions**

| Function | Location | Purpose |
|----------|----------|---------|
| `get_state_file(session_id)` | [06-hooks/context-tracker.py:25-27]() | Generate temp file path per session |
| `count_tokens_estimate(text)` | [06-hooks/context-tracker.py:30-37]() | Estimate tokens (~4 chars/token) |
| `read_transcript(path)` | [06-hooks/context-tracker.py:40-62]() | Parse JSONL transcript file |
| `handle_user_prompt_submit(data)` | [06-hooks/context-tracker.py:65-76]() | Save pre-request token count |
| `handle_stop(data)` | [06-hooks/context-tracker.py:79-110]() | Calculate and report delta |

**Configuration**

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py\""
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py\""
          }
        ]
      }
    ]
  }
}
```

**Sources:** [06-hooks/README.md:486-647](), [06-hooks/context-tracker.py:1-127]()

### Example 4: Auto-Format Code (PostToolUse)

Shell script that formats code based on file extension after write operations.

**Implementation: format-code.sh**

```bash
#!/bin/bash

# Read JSON from stdin
INPUT=$(cat)
TOOL_NAME=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_name', ''))")
FILE_PATH=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_input', {}).get('file_path', ''))")

if [ "$TOOL_NAME" != "Write" ] && [ "$TOOL_NAME" != "Edit" ]; then
    exit 0
fi

# Format based on file extension
case "$FILE_PATH" in
    *.js|*.jsx|*.ts|*.tsx|*.json)
        command -v prettier &>/dev/null && prettier --write "$FILE_PATH" 2>/dev/null
        ;;
    *.py)
        command -v black &>/dev/null && black "$FILE_PATH" 2>/dev/null
        ;;
    *.go)
        command -v gofmt &>/dev/null && gofmt -w "$FILE_PATH" 2>/dev/null
        ;;
esac

exit 0
```

**Sources:** [06-hooks/README.md:397-427]()

---

## Security Considerations

### Execution Risks

**DISCLAIMER:** Hooks execute arbitrary shell commands. Users are solely responsible for:
- Commands configured in settings files
- File access and modification permissions
- Potential data loss or system damage
- Testing hooks in safe environments before production use

**Sources:** [06-hooks/README.md:686-694]()

### Best Practices

| Do ✅ | Don't ❌ |
|------|---------|
| Validate and sanitize all inputs | Trust input data blindly |
| Quote shell variables: `"$VAR"` | Use unquoted variables: `$VAR` |
| Block path traversal patterns (`..`) | Allow arbitrary path access |
| Use absolute paths with `$CLAUDE_PROJECT_DIR` | Hardcode paths |
| Skip processing sensitive files (`.env`, `.git/`, keys) | Process all files indiscriminately |
| Test hooks in isolation first | Deploy untested hooks to production |
| Use exit code 2 to block dangerous operations | Silently allow risky actions |
| Log security events to stderr | Suppress security warnings |

**Input Sanitization Example**

```python
import os
import json
import sys

def main():
    data = json.load(sys.stdin)
    file_path = data.get("tool_input", {}).get("file_path", "")
    
    # Block path traversal
    if ".." in file_path or file_path.startswith("/"):
        print("Blocked: Path traversal attempt", file=sys.stderr)
        sys.exit(2)
    
    # Block sensitive files
    sensitive_patterns = [".env", ".git/", "id_rsa", ".ssh/"]
    if any(pattern in file_path for pattern in sensitive_patterns):
        print("Blocked: Sensitive file access", file=sys.stderr)
        sys.exit(2)
    
    # Proceed with safe operation
    sys.exit(0)
```

**Sources:** [06-hooks/README.md:695-706]()

---

## Debugging & Troubleshooting

### Debug Mode

Enable detailed hook execution logging:

```bash
claude --debug
```

For verbose hook execution output, press **Ctrl+O** in Claude Code to enable verbose mode.

**Sources:** [06-hooks/README.md:707-719]()

### Testing Hooks Independently

Test hooks outside of Claude Code by providing sample JSON input:

```bash
# Test with sample input
echo '{"tool_name": "Bash", "tool_input": {"command": "ls -la"}}' | \
  python3 .claude/hooks/validate-bash.py

# Check exit code
echo $?

# Test with file
cat sample-hook-input.json | .claude/hooks/security-scan.py
```

**Sources:** [06-hooks/README.md:720-729]()

### Common Issues

**Hook Not Executing**

| Problem | Solution |
|---------|----------|
| JSON syntax error in configuration | Validate JSON with `jq` or JSON linter |
| Matcher doesn't match tool name | Tool names are case-sensitive; check exact spelling |
| Script not executable | Run `chmod +x script.sh` |
| Script missing shebang | Add `#!/bin/bash` or `#!/usr/bin/env python3` |
| Hook doesn't read from stdin | Change from command args to `json.load(sys.stdin)` |

**Hook Blocks Unexpectedly**

| Problem | Solution |
|---------|----------|
| Incorrect exit code | Exit 0 for allow, 2 for block, other for non-blocking error |
| Stderr output when allowing | Stderr shown as error on exit 2; use stderr only for blocking |
| Missing JSON output | On exit 0, output valid JSON or nothing |

**JSON Parsing Errors**

| Problem | Solution |
|---------|----------|
| Reading from args instead of stdin | Use `json.load(sys.stdin)` not `sys.argv` |
| String manipulation instead of JSON parsing | Use proper JSON library (`json`, `jq`, etc.) |
| Missing fields in input | Check field existence: `data.get("field", default)` |

**Sources:** [06-hooks/README.md:809-828]()

---

## Integration with Other Systems

### Hooks + Slash Commands

Slash commands can trigger operations that fire hooks:

```
User: /deploy production

Claude: [Executes deployment slash command]
→ PreToolUse hooks validate deployment target
→ Bash tool executes deployment script
→ PostToolUse hooks verify deployment success
→ Stop hook confirms all steps completed
```

**Sources:** [README.md:645-658]()

### Hooks + Plugins

Plugins can bundle hooks with their configurations. The plugin system uses `${CLAUDE_PLUGIN_ROOT}` for portable paths:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "${CLAUDE_PLUGIN_ROOT}/hooks/validate.sh"
          }
        ]
      }
    ]
  }
}
```

**Sources:** [06-hooks/README.md:261](), [README.md:298-316]()

### Hooks + Checkpoints

Hooks can enforce quality checks before checkpoint creation:

```json
{
  "hooks": {
    "PreCommit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "npm test && npm run lint"
          }
        ]
      }
    ]
  }
}
```

If tests fail (exit 2), checkpoint creation is blocked.

**Sources:** [08-checkpoints/checkpoint-examples.md:1-353]()

### Hooks + MCP Tools

Hooks can monitor and validate MCP tool usage:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "mcp__memory__.*",
        "hooks": [
          {
            "type": "command",
            "command": "echo '{\"systemMessage\": \"Memory operation logged\"}'"
          }
        ]
      }
    ]
  }
}
```

**Sources:** [06-hooks/README.md:663-683]()

---

## Advanced Patterns

### Hook Chaining

Multiple hooks for the same event run in parallel but can be chained logically through shared state files:

```mermaid
graph LR
    Event["PostToolUse:Write Event"]
    Hook1["format-code.sh"]
    Hook2["security-scan.py"]
    Hook3["update-docs.sh"]
    State["/tmp/hook-state.json"]
    
    Event -->|"Parallel"| Hook1
    Event -->|"Parallel"| Hook2
    Event -->|"Parallel"| Hook3
    
    Hook1 -.->|"Write status"| State
    Hook2 -.->|"Read status"| State
    Hook3 -.->|"Read status"| State
```

**Sources:** [06-hooks/README.md:800-808]()

### Conditional Hook Execution

Hooks can implement internal logic to skip execution based on context:

```python
#!/usr/bin/env python3
import json
import sys
import os

def main():
    data = json.load(sys.stdin)
    file_path = data.get("tool_input", {}).get("file_path", "")
    
    # Skip test files
    if "/test/" in file_path or file_path.endswith("_test.py"):
        sys.exit(0)
    
    # Skip if CI environment
    if os.getenv("CI") == "true":
        sys.exit(0)
    
    # Proceed with hook logic
    # ...
    sys.exit(0)
```

**Sources:** [06-hooks/context-tracker.py:113-122]()

### Session-Isolated State

Use `session_id` from input JSON to maintain isolated state per session:

```python
import tempfile
import os

def get_state_file(session_id: str) -> str:
    return os.path.join(tempfile.gettempdir(), f"hook-state-{session_id}.json")
```

This prevents state leakage between concurrent sessions.

**Sources:** [06-hooks/context-tracker.py:25-27]()

---

## Related Pages

- [Slash Commands](#3.1) - User-invoked shortcuts that can trigger hooks
- [Skills System](#5.1) - Auto-invoked capabilities (complementary to hooks)
- [MCP Protocol](#6.1) - External tool integration that hooks can monitor
- [Plugins](#7) - Bundled solutions that can include hooks
- [Checkpoints](#8) - Session snapshots that hooks can validate
- [Advanced Features](#8) - Planning mode, permissions that interact with hooks
- [CLI Reference](#2.1) - CLI flags and debug mode for hook troubleshooting

---

# Page: Bundled Solutions

# Bundled Solutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



This document covers **plugins** in Claude Code — packaged collections that bundle multiple features (slash commands, subagents, MCP configurations, and hooks) into distributable solutions. Plugins provide complete, ready-to-use workflows that teams can install with a single command.

For individual feature types that plugins bundle together, see: [Slash Commands](#3.1), [Subagents](#5.2), [MCP Protocol](#6.1), and [Hooks](#6.2). For the CLI command to install plugins, see [CLI Interface](#2.1).

---

## What Plugins Are

Plugins are distribution packages that combine multiple Claude Code features into cohesive solutions. Rather than manually copying individual commands, agents, and configurations, users install a complete workflow bundle with `/plugin install <name>`.

**Plugin Architecture Overview**

```mermaid
graph TB
    PluginPackage["Plugin Package<br/>(e.g., pr-review)"]
    Manifest["plugin.yaml<br/>(Manifest)"]
    Commands["commands/<br/>(Slash Commands)"]
    Agents["agents/<br/>(Subagents)"]
    MCPConfig["mcp/<br/>(MCP Configs)"]
    Hooks["hooks/<br/>(Event Scripts)"]
    Scripts["scripts/<br/>(Utilities)"]
    Templates["templates/<br/>(Reusable Files)"]
    
    PluginPackage --> Manifest
    PluginPackage --> Commands
    PluginPackage --> Agents
    PluginPackage --> MCPConfig
    PluginPackage --> Hooks
    PluginPackage --> Scripts
    PluginPackage --> Templates
    
    Manifest -.->|"Declares"| Commands
    Manifest -.->|"Declares"| Agents
    Manifest -.->|"Declares"| MCPConfig
    Manifest -.->|"Declares"| Hooks
```

Sources: [README.md:296-316](), [LEARNING-ROADMAP.md:161-213]()

---

## Plugin Directory Structure

Each plugin follows a standardized directory layout. The `plugin.yaml` manifest declares metadata and component locations.

**Standard Plugin Structure**

```mermaid
graph LR
    Root["07-plugins/<plugin-name>/"]
    
    Root --> Yaml["plugin.yaml"]
    Root --> Cmds["commands/"]
    Root --> Agts["agents/"]
    Root --> MCPDir["mcp/"]
    Root --> HooksDir["hooks/"]
    Root --> ScriptsDir["scripts/"]
    Root --> TemplDir["templates/"]
    Root --> Doc["README.md"]
    
    Cmds --> Cmd1["review-pr.md"]
    Cmds --> Cmd2["check-security.md"]
    
    Agts --> Agt1["security-reviewer.md"]
    Agts --> Agt2["test-checker.md"]
    
    MCPDir --> MCP1["github-config.json"]
    
    HooksDir --> Hook1["pre-review.js"]
    
    ScriptsDir --> Scr1["deploy.sh"]
```

Sources: [INDEX.md:148-164](), [README.md:509-567]()

### File Location Mappings

| Component Type | Plugin Directory | Installation Target | Example |
|---------------|------------------|---------------------|---------|
| Slash Commands | `commands/*.md` | `.claude/commands/` | `review-pr.md` → `.claude/commands/review-pr.md` |
| Subagents | `agents/*.md` | `.claude/agents/` | `security-reviewer.md` → `.claude/agents/security-reviewer.md` |
| MCP Configs | `mcp/*.json` | `.claude/mcp.json` | `github-config.json` merged into `.claude/mcp.json` |
| Hooks | `hooks/*.{sh,js,py}` | `.claude/hooks/` | `pre-review.js` → `.claude/hooks/pre-review.js` |
| Scripts | `scripts/*` | `.claude/plugins/<name>/scripts/` | Bundled with plugin |
| Templates | `templates/*` | `.claude/plugins/<name>/templates/` | Bundled with plugin |

Sources: [INDEX.md:148-237]()

---

## Plugin Manifest (plugin.yaml)

The `plugin.yaml` file defines plugin metadata, dependencies, and component declarations.

**Manifest Structure**

```yaml
name: pr-review
version: 1.0.0
description: Complete PR review workflow with security, testing, and performance analysis
author: team@example.com
tags: [review, security, testing]

dependencies:
  - mcp-github
  - mcp-database

components:
  commands:
    - commands/review-pr.md
    - commands/check-security.md
    - commands/check-tests.md
  
  agents:
    - agents/security-reviewer.md
    - agents/test-checker.md
    - agents/performance-analyzer.md
  
  mcp:
    - mcp/github-config.json
  
  hooks:
    - hooks/pre-review.js
  
  scripts:
    - scripts/analyze-coverage.py
  
  templates:
    - templates/review-template.md

settings:
  autoLoad: true
  priority: high
```

Sources: [INDEX.md:148-164](), [README.md:297-316]()

---

## Plugin Components

Plugins bundle multiple feature types. Each component type serves a specific purpose in the overall workflow.

**Component Integration Flow**

```mermaid
sequenceDiagram
    participant User
    participant CLI["Claude CLI"]
    participant Plugin["Plugin System"]
    participant Commands[".claude/commands/"]
    participant Agents[".claude/agents/"]
    participant MCP["MCP Servers"]
    participant Hooks[".claude/hooks/"]
    
    User->>CLI: "/plugin install pr-review"
    CLI->>Plugin: "Load plugin.yaml"
    Plugin->>Plugin: "Validate dependencies"
    Plugin->>Commands: "Install slash commands"
    Plugin->>Agents: "Install subagents"
    Plugin->>MCP: "Merge MCP configs"
    Plugin->>Hooks: "Install hooks"
    Plugin-->>CLI: "Installation complete"
    CLI-->>User: "pr-review plugin ready"
    
    User->>CLI: "/review-pr"
    CLI->>Commands: "Load review-pr.md"
    CLI->>MCP: "Fetch PR via GitHub MCP"
    CLI->>Agents: "Delegate to security-reviewer"
    CLI->>Agents: "Delegate to test-checker"
    CLI->>Hooks: "Trigger pre-review hook"
    CLI-->>User: "Review results"
```

Sources: [README.md:612-658](), [claude_concepts_guide.md:20]()

### Component Types Table

| Component | Purpose | Invocation | Persistence | Example File |
|-----------|---------|------------|-------------|--------------|
| **Slash Commands** | User shortcuts | Manual `/cmd` | Session | `commands/review-pr.md` |
| **Subagents** | Task delegation | Auto by main agent | Isolated context | `agents/security-reviewer.md` |
| **MCP Configs** | External APIs | Auto on data need | Real-time connection | `mcp/github-config.json` |
| **Hooks** | Event automation | Event-triggered | Script execution | `hooks/pre-review.js` |
| **Scripts** | Utilities | Called by components | File-based | `scripts/analyze-coverage.py` |
| **Templates** | Reusable formats | Referenced by agents | File-based | `templates/review-template.md` |

Sources: [README.md:56-90](), [INDEX.md:606-618]()

---

## Example Plugin: PR Review

The `pr-review` plugin demonstrates comprehensive feature bundling for pull request workflows.

**PR Review Plugin Architecture**

```mermaid
graph TB
    User["User:<br/>/review-pr"]
    
    ReviewCmd["commands/review-pr.md"]
    SecurityCmd["commands/check-security.md"]
    TestCmd["commands/check-tests.md"]
    
    SecurityAgent["agents/security-reviewer.md"]
    TestAgent["agents/test-checker.md"]
    PerfAgent["agents/performance-analyzer.md"]
    
    GitHubMCP["mcp/github-config.json"]
    PreHook["hooks/pre-review.js"]
    
    User --> ReviewCmd
    ReviewCmd --> SecurityAgent
    ReviewCmd --> TestAgent
    ReviewCmd --> PerfAgent
    
    ReviewCmd --> GitHubMCP
    ReviewCmd --> PreHook
    
    SecurityCmd --> SecurityAgent
    TestCmd --> TestAgent
```

Sources: [INDEX.md:148-173](), [README.md:612-627]()

### PR Review Components

**Directory Structure:**
```
07-plugins/pr-review/
├── plugin.yaml
├── commands/
│   ├── review-pr.md
│   ├── check-security.md
│   └── check-tests.md
├── agents/
│   ├── security-reviewer.md
│   ├── test-checker.md
│   └── performance-analyzer.md
├── mcp/
│   └── github-config.json
├── hooks/
│   └── pre-review.js
└── README.md
```

Sources: [INDEX.md:148-173]()

**Workflow Integration:**

1. **User Command:** `/review-pr` executes `commands/review-pr.md`
2. **GitHub Fetch:** Uses `mcp/github-config.json` to retrieve PR data via `/mcp__github__get_pr`
3. **Pre-validation:** `hooks/pre-review.js` runs validation checks
4. **Delegation:** Main agent delegates to:
   - `agents/security-reviewer.md` for vulnerability analysis
   - `agents/test-checker.md` for coverage verification
   - `agents/performance-analyzer.md` for performance impact
5. **Synthesis:** Main agent combines subagent findings into comprehensive review

Sources: [README.md:612-627]()

---

## Example Plugin: DevOps Automation

The `devops-automation` plugin provides deployment, rollback, and incident response capabilities.

**DevOps Plugin Component Map**

```mermaid
graph TB
    DeployCmd["commands/deploy.md"]
    RollbackCmd["commands/rollback.md"]
    StatusCmd["commands/status.md"]
    IncidentCmd["commands/incident.md"]
    
    DeployAgent["agents/deployment-specialist.md"]
    IncidentAgent["agents/incident-commander.md"]
    AlertAgent["agents/alert-analyzer.md"]
    
    K8sMCP["mcp/kubernetes-config.json"]
    
    PreDeployHook["hooks/pre-deploy.js"]
    PostDeployHook["hooks/post-deploy.js"]
    
    DeployScript["scripts/deploy.sh"]
    RollbackScript["scripts/rollback.sh"]
    HealthScript["scripts/health-check.sh"]
    
    DeployCmd --> DeployAgent
    DeployCmd --> K8sMCP
    DeployCmd --> PreDeployHook
    DeployCmd --> DeployScript
    DeployCmd --> PostDeployHook
    
    RollbackCmd --> DeployAgent
    RollbackCmd --> RollbackScript
    
    IncidentCmd --> IncidentAgent
    IncidentCmd --> AlertAgent
    
    StatusCmd --> K8sMCP
    StatusCmd --> HealthScript
```

Sources: [INDEX.md:175-205](), [README.md:643-658]()

### DevOps Components

**Full Structure:**
```
07-plugins/devops-automation/
├── plugin.yaml
├── commands/
│   ├── deploy.md
│   ├── rollback.md
│   ├── status.md
│   └── incident.md
├── agents/
│   ├── deployment-specialist.md
│   ├── incident-commander.md
│   └── alert-analyzer.md
├── mcp/
│   └── kubernetes-config.json
├── hooks/
│   ├── pre-deploy.js
│   └── post-deploy.js
├── scripts/
│   ├── deploy.sh
│   ├── rollback.sh
│   └── health-check.sh
└── README.md
```

Sources: [INDEX.md:175-205]()

**Key Features:**

| Command | Agent | MCP | Hooks | Scripts | Purpose |
|---------|-------|-----|-------|---------|---------|
| `/deploy` | `deployment-specialist.md` | `kubernetes-config.json` | `pre-deploy.js`, `post-deploy.js` | `deploy.sh`, `health-check.sh` | Deploy to production |
| `/rollback` | `deployment-specialist.md` | `kubernetes-config.json` | - | `rollback.sh` | Revert deployment |
| `/status` | - | `kubernetes-config.json` | - | `health-check.sh` | Check system health |
| `/incident` | `incident-commander.md`, `alert-analyzer.md` | `kubernetes-config.json` | - | - | Incident response |

Sources: [INDEX.md:175-205](), [README.md:643-658]()

---

## Example Plugin: Documentation

The `documentation` plugin automates API documentation, README generation, and doc synchronization.

**Documentation Plugin Structure:**
```
07-plugins/documentation/
├── plugin.yaml
├── commands/
│   ├── generate-api-docs.md
│   ├── generate-readme.md
│   ├── sync-docs.md
│   └── validate-docs.md
├── agents/
│   ├── api-documenter.md
│   ├── code-commentator.md
│   └── example-generator.md
├── mcp/
│   └── github-docs-config.json
├── templates/
│   ├── api-endpoint.md
│   ├── function-docs.md
│   └── adr-template.md
└── README.md
```

Sources: [INDEX.md:208-237]()

**Template Usage Flow:**

```mermaid
graph LR
    GenCmd["commands/generate-api-docs.md"]
    APIAgent["agents/api-documenter.md"]
    EndpointTmpl["templates/api-endpoint.md"]
    FuncTmpl["templates/function-docs.md"]
    GitHubMCP["mcp/github-docs-config.json"]
    Output["docs/api.md"]
    
    GenCmd --> APIAgent
    APIAgent --> EndpointTmpl
    APIAgent --> FuncTmpl
    APIAgent --> GitHubMCP
    APIAgent --> Output
```

Sources: [INDEX.md:208-237]()

---

## Plugin Installation and Management

Plugins are installed via the `/plugin install` command, which processes the `plugin.yaml` manifest and copies components to appropriate locations.

**Installation Process**

```mermaid
sequenceDiagram
    participant User
    participant CLI["Claude CLI"]
    participant Registry["Plugin Registry"]
    participant FS["File System"]
    participant Config["Configuration"]
    
    User->>CLI: "/plugin install pr-review"
    CLI->>Registry: "Fetch pr-review plugin"
    Registry-->>CLI: "plugin.yaml + files"
    CLI->>CLI: "Validate dependencies"
    CLI->>FS: "Copy commands/*.md to .claude/commands/"
    CLI->>FS: "Copy agents/*.md to .claude/agents/"
    CLI->>Config: "Merge mcp/*.json into .claude/mcp.json"
    CLI->>FS: "Copy hooks/*.{sh,js} to .claude/hooks/"
    CLI->>FS: "chmod +x hooks/*"
    CLI->>Config: "Register plugin in .claude/plugins.json"
    CLI-->>User: "pr-review installed"
```

Sources: [README.md:308-315](), [LEARNING-ROADMAP.md:188-192]()

### Installation Commands

| Command | Purpose | Example |
|---------|---------|---------|
| `/plugin install <name>` | Install plugin from registry | `/plugin install pr-review` |
| `/plugin list` | Show installed plugins | `/plugin list` |
| `/plugin uninstall <name>` | Remove plugin | `/plugin uninstall pr-review` |
| `/plugin update <name>` | Update to latest version | `/plugin update pr-review` |
| `/plugin search <query>` | Search plugin registry | `/plugin search security` |

Sources: [README.md:308-315](), [QUICK_REFERENCE.md:54-59]()

### Manual Installation

Plugins can be installed manually by copying the directory structure:

```bash
# Copy entire plugin directory
cp -r 07-plugins/pr-review ~/.claude/plugins/pr-review

# Install components manually
cp 07-plugins/pr-review/commands/*.md .claude/commands/
cp 07-plugins/pr-review/agents/*.md .claude/agents/
cp 07-plugins/pr-review/hooks/*.js ~/.claude/hooks/
chmod +x ~/.claude/hooks/*.js

# Merge MCP config
# (Manually merge JSON or use jq)
```

Sources: [QUICK_REFERENCE.md:54-59](), [README.md:308-315]()

---

## Creating Custom Plugins

Teams can create custom plugins to package their specific workflows.

**Plugin Creation Workflow**

```mermaid
graph TB
    Start["Identify Workflow Need"]
    Design["Design Components"]
    CreateDir["Create Plugin Directory"]
    Manifest["Write plugin.yaml"]
    Commands["Create Slash Commands"]
    Agents["Create Subagents"]
    MCP["Configure MCP"]
    Hooks["Add Hooks"]
    Scripts["Add Scripts"]
    Templates["Add Templates"]
    Test["Test Plugin"]
    Document["Write README.md"]
    Distribute["Distribute/Publish"]
    
    Start --> Design
    Design --> CreateDir
    CreateDir --> Manifest
    Manifest --> Commands
    Manifest --> Agents
    Manifest --> MCP
    Manifest --> Hooks
    Manifest --> Scripts
    Manifest --> Templates
    Commands --> Test
    Agents --> Test
    MCP --> Test
    Hooks --> Test
    Scripts --> Test
    Templates --> Test
    Test --> Document
    Document --> Distribute
```

Sources: [README.md:715-723]()

### Plugin Development Checklist

- [ ] **Define Purpose:** Clear problem statement and user workflow
- [ ] **Plan Components:** Determine which features to bundle (commands, agents, MCP, hooks)
- [ ] **Create Structure:** Set up standard directory layout
- [ ] **Write Manifest:** Create `plugin.yaml` with metadata and component declarations
- [ ] **Implement Commands:** Create `.md` files in `commands/`
- [ ] **Implement Agents:** Create `.md` files in `agents/` with YAML frontmatter
- [ ] **Configure MCP:** Add `.json` configs in `mcp/` for external integrations
- [ ] **Add Hooks:** Create executable scripts in `hooks/`
- [ ] **Add Utilities:** Include helper scripts in `scripts/`
- [ ] **Add Templates:** Include reusable files in `templates/`
- [ ] **Test Integration:** Verify all components work together
- [ ] **Document:** Write comprehensive `README.md` with installation and usage
- [ ] **Version Control:** Commit to Git for team sharing
- [ ] **Publish:** Optionally submit to plugin registry

Sources: [README.md:715-723]()

---

## Plugin Configuration and Settings

Plugins can define default settings that are applied upon installation.

**Settings Integration:**

```json
{
  "plugins": {
    "pr-review": {
      "enabled": true,
      "autoCheckpoints": true,
      "settings": {
        "securityLevel": "high",
        "testCoverageThreshold": 80,
        "performanceBaseline": "main"
      }
    },
    "devops-automation": {
      "enabled": true,
      "settings": {
        "deploymentEnvironment": "staging",
        "rollbackStrategy": "blue-green",
        "healthCheckRetries": 3
      }
    }
  }
}
```

This configuration would be stored in `.claude/settings.json` or `.claude/plugins.json`.

Sources: [README.md:446-458](), [claude_concepts_guide.md:20]()

---

## Plugin vs Individual Features

**Decision Matrix:**

| Scenario | Use Individual Features | Use Plugin |
|----------|------------------------|------------|
| **Quick one-time task** | ✅ Install single slash command | ❌ Overhead not needed |
| **Team onboarding** | ❌ Too many manual steps | ✅ Single install command |
| **Custom workflow** | ✅ Mix and match features | ⚠️ Consider creating plugin |
| **Standard process** | ❌ Risk of inconsistency | ✅ Guaranteed consistency |
| **Complex integration** | ❌ Many dependencies | ✅ Bundles all dependencies |
| **Distribution** | ❌ Hard to share | ✅ Easy to share |
| **Updates** | ❌ Update each component | ✅ Update entire plugin |
| **Learning** | ✅ Understand each piece | ❌ Black box initially |

Sources: [README.md:56-90](), [LEARNING-ROADMAP.md:161-213]()

---

## Plugin Lifecycle and Updates

**Version Management Flow:**

```mermaid
graph LR
    V1["v1.0.0<br/>Initial Release"]
    V1_1["v1.1.0<br/>Feature Addition"]
    V1_2["v1.2.0<br/>Bug Fixes"]
    V2["v2.0.0<br/>Breaking Changes"]
    
    V1 -->|"Add commands"| V1_1
    V1_1 -->|"Fix hooks"| V1_2
    V1_2 -->|"Restructure agents"| V2
    
    Install["User: /plugin install pr-review"]
    Update["User: /plugin update pr-review"]
    Migrate["Migration Script"]
    
    Install -.->|"Installs"| V1
    V1 -->|"Time passes"| V2
    Update -.->|"Updates to"| V2
    V2 -->|"Runs"| Migrate
```

Sources: [README.md:308-315]()

### Semantic Versioning for Plugins

- **Major (X.0.0):** Breaking changes (manifest structure, component locations)
- **Minor (1.X.0):** New features (additional commands, agents)
- **Patch (1.0.X):** Bug fixes, documentation updates

Plugin manifests should specify minimum Claude Code version:

```yaml
name: pr-review
version: 2.1.0
minClaudeVersion: 1.5.0
```

Sources: [README.md:746-748]()

---

## Best Practices

### Plugin Design

| ✅ Do | ❌ Don't |
|------|---------|
| Bundle related features that work together | Create kitchen-sink plugins with unrelated features |
| Use clear, descriptive names | Use ambiguous or generic names |
| Document all components in README | Assume users know how to use features |
| Version plugins semantically | Break compatibility without version bump |
| Test all component interactions | Ship untested combinations |
| Provide configuration examples | Hardcode values without flexibility |
| Include troubleshooting guide | Ignore common installation issues |

Sources: [README.md:663-680]()

### Distribution

| ✅ Do | ❌ Don't |
|------|---------|
| Publish to team registry or Git | Share via ad-hoc file transfers |
| Include LICENSE file | Forget licensing information |
| Tag releases with version numbers | Push without version tracking |
| Maintain CHANGELOG.md | Make silent breaking changes |
| Provide installation instructions | Assume installation is obvious |
| Test on clean environment | Only test in your setup |

Sources: [README.md:715-723]()

### Security

| ✅ Do | ❌ Don't |
|------|---------|
| Use environment variables for secrets | Hardcode API keys or credentials |
| Validate hook script sources | Execute untrusted scripts |
| Document required permissions | Request excessive permissions |
| Review third-party plugins | Blindly install unknown plugins |
| Sandbox script execution | Allow unrestricted file access |

Sources: [README.md:663-680]()

---

## Plugin Comparison Table

| Plugin | Commands | Agents | MCP | Hooks | Scripts | Use Case |
|--------|----------|--------|-----|-------|---------|----------|
| **pr-review** | 3 | 3 | GitHub | 1 | - | Pull request workflow |
| **devops-automation** | 4 | 3 | Kubernetes | 2 | 3 | Deployment and incidents |
| **documentation** | 4 | 3 | GitHub | - | - | Doc generation and sync |

Sources: [INDEX.md:144-237]()

---

## Troubleshooting

### Plugin Installation Issues

**Problem:** Plugin not found

```bash
# Solution: Check plugin name spelling
/plugin search pr-review
/plugin list  # Check if already installed
```

**Problem:** Dependency conflict

```bash
# Solution: Check plugin.yaml dependencies
cat ~/.claude/plugins/pr-review/plugin.yaml | grep dependencies
# Install missing MCP servers first
```

**Problem:** Commands not working

```bash
# Solution: Verify command files copied
ls -la .claude/commands/
# Re-install plugin if needed
/plugin uninstall pr-review
/plugin install pr-review
```

Sources: [README.md:683-702]()

### Component Conflicts

**Problem:** Multiple plugins defining same command

```bash
# Solution: Check command priorities
/plugin list  # See all installed plugins
# Uninstall conflicting plugin or rename command
```

**Problem:** Hook execution failures

```bash
# Solution: Verify hook permissions
ls -la ~/.claude/hooks/
chmod +x ~/.claude/hooks/pre-review.js
# Check hook logs
tail -f ~/.claude/logs/hooks.log
```

Sources: [README.md:683-702]()

---

# Page: Plugins

# Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



Plugins are bundled solutions that package multiple Claude Code features (slash commands, subagents, MCP configurations, hooks, scripts, and templates) into a single installable unit. They enable teams to distribute complete workflows as ready-to-use packages rather than manually installing individual components.

For information about the individual feature types that plugins bundle together, see:
- Slash Commands: [#3.1](#3.1)
- Subagents: [#5.2](#5.2)
- MCP Protocol: [#6.1](#6.1)
- Hooks System: [#6.2](#6.2)

---

## Architecture Overview

Plugins act as distribution containers that combine multiple Claude Code features into a cohesive solution. A single plugin installation can add slash commands to `.claude/commands/`, subagents to `.claude/agents/`, MCP servers to `.claude/mcp.json`, and hooks to `.claude/hooks/` simultaneously.

### Plugin Ecosystem Architecture

```mermaid
graph TB
    User["User"]
    PluginCmd["/plugin install command"]
    PluginManifest["plugin.yaml<br/>Manifest"]
    
    subgraph "Plugin Bundle"
        Commands["commands/<br/>*.md"]
        Agents["agents/<br/>*.md"]
        MCPConfig["mcp/<br/>*.json"]
        Hooks["hooks/<br/>*.js or *.sh"]
        Scripts["scripts/<br/>*.sh or *.py"]
        Templates["templates/<br/>*.md or *.txt"]
    end
    
    subgraph "Installation Targets"
        CmdDir[".claude/commands/"]
        AgentDir[".claude/agents/"]
        MCPFile[".claude/mcp.json"]
        HookDir[".claude/hooks/"]
    end
    
    User --> PluginCmd
    PluginCmd --> PluginManifest
    PluginManifest --> Commands
    PluginManifest --> Agents
    PluginManifest --> MCPConfig
    PluginManifest --> Hooks
    PluginManifest --> Scripts
    PluginManifest --> Templates
    
    Commands --> CmdDir
    Agents --> AgentDir
    MCPConfig --> MCPFile
    Hooks --> HookDir
```

Sources: [README.md:297-316](), [INDEX.md:144-237]()

---

## Plugin Structure

A plugin is a directory containing a `plugin.yaml` manifest and organized subdirectories for each feature type.

### Standard Plugin Directory Layout

```
plugin-name/
├── plugin.yaml                # Required: Plugin manifest
├── README.md                  # Recommended: Documentation
├── commands/                  # Optional: Slash commands
│   ├── command-1.md
│   └── command-2.md
├── agents/                    # Optional: Subagents
│   ├── agent-1.md
│   └── agent-2.md
├── mcp/                       # Optional: MCP configurations
│   └── config.json
├── hooks/                     # Optional: Hook scripts
│   ├── pre-hook.js
│   └── post-hook.sh
├── scripts/                   # Optional: Utility scripts
│   └── helper.sh
└── templates/                 # Optional: Document templates
    └── template.md
```

Sources: [INDEX.md:148-165](), [INDEX.md:174-197](), [INDEX.md:208-228]()

### Plugin Manifest (plugin.yaml)

The `plugin.yaml` file defines the plugin's metadata, dependencies, and installation behavior.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | String | Yes | Plugin identifier (lowercase, hyphenated) |
| `version` | String | Yes | Semantic version (e.g., "1.0.0") |
| `description` | String | Yes | Brief description of plugin purpose |
| `author` | String | No | Plugin author/maintainer |
| `repository` | String | No | Git repository URL |
| `dependencies` | Array | No | Other plugins this depends on |
| `features` | Object | Yes | Feature manifests (commands, agents, mcp, hooks) |
| `install` | Object | No | Custom installation instructions |

### Plugin Manifest Structure Diagram

```mermaid
graph LR
    Manifest["plugin.yaml"]
    
    subgraph "Metadata"
        Name["name: pr-review"]
        Version["version: 1.0.0"]
        Desc["description: Complete PR workflow"]
        Author["author: team-name"]
    end
    
    subgraph "Features"
        CmdList["commands:<br/>- review-pr.md<br/>- check-security.md"]
        AgentList["agents:<br/>- security-reviewer.md<br/>- test-checker.md"]
        MCPList["mcp:<br/>- github-config.json"]
        HookList["hooks:<br/>- pre-review.js"]
    end
    
    subgraph "Optional"
        Deps["dependencies:<br/>- github-tools"]
        InstallCmds["install:<br/>pre: npm install<br/>post: setup script"]
    end
    
    Manifest --> Name
    Manifest --> Version
    Manifest --> Desc
    Manifest --> Author
    Manifest --> CmdList
    Manifest --> AgentList
    Manifest --> MCPList
    Manifest --> HookList
    Manifest --> Deps
    Manifest --> InstallCmds
```

Sources: [INDEX.md:144-237]()

---

## Plugin Installation

Plugins are installed using the `/plugin install` command within Claude Code, which copies the bundled features to appropriate locations in the `.claude/` directory.

### Installation Flow

```mermaid
sequenceDiagram
    participant U as User
    participant C as Claude Code
    participant P as Plugin Registry
    participant FS as File System
    
    U->>C: /plugin install pr-review
    C->>P: Request plugin manifest
    P-->>C: Return plugin.yaml + files
    C->>C: Parse plugin.yaml
    C->>C: Check dependencies
    C->>FS: Create .claude/commands/
    C->>FS: Copy commands/*.md
    C->>FS: Create .claude/agents/
    C->>FS: Copy agents/*.md
    C->>FS: Merge mcp/*.json into .claude/mcp.json
    C->>FS: Copy hooks/*.sh to .claude/hooks/
    C->>FS: Set executable permissions
    C-->>U: Plugin installed successfully
```

Sources: [README.md:308-314](), [QUICK_REFERENCE.md:54-59]()

### Installation Command Syntax

| Command | Description | Example |
|---------|-------------|---------|
| `/plugin install <name>` | Install from registry | `/plugin install pr-review` |
| `/plugin install <path>` | Install from local directory | `/plugin install ./my-plugin/` |
| `/plugin install <url>` | Install from Git URL | `/plugin install github.com/user/plugin` |
| `/plugin list` | List installed plugins | `/plugin list` |
| `/plugin uninstall <name>` | Remove plugin | `/plugin uninstall pr-review` |
| `/plugin update <name>` | Update to latest version | `/plugin update pr-review` |

Sources: [README.md:308-314]()

---

## Example Plugins

The repository includes three complete example plugins demonstrating different use cases.

### Plugin Comparison Table

| Plugin | Commands | Agents | MCP Servers | Hooks | Scripts | Templates | Use Case |
|--------|----------|--------|-------------|-------|---------|-----------|----------|
| **pr-review** | 3 | 3 | 1 | 1 | 0 | 0 | Code review workflow |
| **devops-automation** | 4 | 3 | 1 | 2 | 3 | 0 | Deployment & monitoring |
| **documentation** | 4 | 3 | 1 | 0 | 0 | 3 | Documentation generation |

Sources: [INDEX.md:144-237]()

### PR Review Plugin

Located at [07-plugins/pr-review/](), this plugin provides a complete code review workflow.

**Features:**
- **Commands**: `/review-pr`, `/check-security`, `/check-tests`
- **Agents**: security-reviewer, test-checker, performance-analyzer
- **MCP**: GitHub integration for fetching PR data
- **Hooks**: pre-review.js for validation

**File Structure:**
```
pr-review/
├── plugin.yaml
├── commands/
│   ├── review-pr.md           # Comprehensive PR review
│   ├── check-security.md      # Security-focused check
│   └── check-tests.md         # Test coverage analysis
├── agents/
│   ├── security-reviewer.md   # Security specialist
│   ├── test-checker.md        # Test coverage specialist
│   └── performance-analyzer.md # Performance specialist
├── mcp/
│   └── github-config.json     # GitHub API configuration
├── hooks/
│   └── pre-review.js          # Pre-review validation
└── README.md
```

Sources: [INDEX.md:148-172]()

### DevOps Automation Plugin

Located at [07-plugins/devops-automation/](), this plugin automates deployment workflows.

**Features:**
- **Commands**: `/deploy`, `/rollback`, `/status`, `/incident`
- **Agents**: deployment-specialist, incident-commander, alert-analyzer
- **MCP**: Kubernetes API integration
- **Hooks**: pre-deploy.js, post-deploy.js
- **Scripts**: deploy.sh, rollback.sh, health-check.sh

**File Structure:**
```
devops-automation/
├── plugin.yaml
├── commands/
│   ├── deploy.md              # Deployment orchestration
│   ├── rollback.md            # Rollback automation
│   ├── status.md              # System status check
│   └── incident.md            # Incident response
├── agents/
│   ├── deployment-specialist.md
│   ├── incident-commander.md
│   └── alert-analyzer.md
├── mcp/
│   └── kubernetes-config.json # K8s integration
├── hooks/
│   ├── pre-deploy.js          # Pre-deployment checks
│   └── post-deploy.js         # Post-deployment validation
├── scripts/
│   ├── deploy.sh              # Deployment automation
│   ├── rollback.sh            # Rollback script
│   └── health-check.sh        # Health monitoring
└── README.md
```

Sources: [INDEX.md:174-207]()

### Documentation Plugin

Located at [07-plugins/documentation/](), this plugin generates and maintains documentation.

**Features:**
- **Commands**: `/generate-api-docs`, `/generate-readme`, `/sync-docs`, `/validate-docs`
- **Agents**: api-documenter, code-commentator, example-generator
- **MCP**: GitHub integration for documentation hosting
- **Templates**: api-endpoint.md, function-docs.md, adr-template.md

**File Structure:**
```
documentation/
├── plugin.yaml
├── commands/
│   ├── generate-api-docs.md   # API documentation
│   ├── generate-readme.md     # README creation
│   ├── sync-docs.md           # Documentation sync
│   └── validate-docs.md       # Documentation validation
├── agents/
│   ├── api-documenter.md      # API doc specialist
│   ├── code-commentator.md    # Code comment specialist
│   └── example-generator.md   # Example creator
├── mcp/
│   └── github-docs-config.json # GitHub integration
├── templates/
│   ├── api-endpoint.md        # API endpoint template
│   ├── function-docs.md       # Function doc template
│   └── adr-template.md        # Architecture decision record
└── README.md
```

Sources: [INDEX.md:208-237]()

---

## Creating Custom Plugins

Creating a plugin involves organizing existing features into a plugin structure and writing a manifest.

### Plugin Creation Workflow

```mermaid
graph TD
    Start["Start: Define Plugin Purpose"]
    
    CreateDir["Create plugin directory<br/>my-plugin/"]
    CreateManifest["Create plugin.yaml<br/>Define metadata"]
    
    AddCommands["Add commands/<br/>*.md files"]
    AddAgents["Add agents/<br/>*.md files"]
    AddMCP["Add mcp/<br/>*.json config"]
    AddHooks["Add hooks/<br/>*.sh or *.js"]
    AddScripts["Add scripts/<br/>helper scripts"]
    AddTemplates["Add templates/<br/>*.md files"]
    
    WriteReadme["Write README.md<br/>with usage instructions"]
    TestLocal["Test with local install<br/>/plugin install ./my-plugin/"]
    Publish["Publish to registry<br/>or Git repository"]
    
    Start --> CreateDir
    CreateDir --> CreateManifest
    CreateManifest --> AddCommands
    CreateManifest --> AddAgents
    CreateManifest --> AddMCP
    CreateManifest --> AddHooks
    CreateManifest --> AddScripts
    CreateManifest --> AddTemplates
    
    AddCommands --> WriteReadme
    AddAgents --> WriteReadme
    AddMCP --> WriteReadme
    AddHooks --> WriteReadme
    AddScripts --> WriteReadme
    AddTemplates --> WriteReadme
    
    WriteReadme --> TestLocal
    TestLocal --> Publish
```

Sources: [README.md:297-316](), [LEARNING-ROADMAP.md:162-212]()

### Minimal Plugin Example

**plugin.yaml:**
```yaml
name: my-workflow
version: 1.0.0
description: Custom workflow automation
author: your-name
repository: https://github.com/user/my-workflow

features:
  commands:
    - optimize-workflow.md
    - validate-workflow.md
  agents:
    - workflow-analyzer.md
  mcp:
    - workflow-tools.json
  hooks:
    - pre-workflow.sh

install:
  pre:
    - npm install -g workflow-tools
  post:
    - echo "Plugin installed successfully"
```

**commands/optimize-workflow.md:**
```markdown
---
name: Optimize Workflow
description: Analyze and optimize the current workflow
tags: optimization, workflow
---

# Workflow Optimization

Analyze the workflow for:
1. Bottlenecks and inefficiencies
2. Automation opportunities
3. Resource optimization
4. Error-prone steps

Provide recommendations with priority levels.
```

**agents/workflow-analyzer.md:**
```yaml
---
name: workflow-analyzer
description: Specialized workflow analysis and optimization
tools: read, grep, bash
---

# Workflow Analyzer Agent

Expert in analyzing workflows for optimization opportunities.

Focus on:
- Process efficiency
- Resource utilization
- Error rates
- Automation potential
```

Sources: [INDEX.md:148-237]()

---

## Plugin Installation Targets

When installed, plugin components are copied to specific locations within the `.claude/` directory hierarchy.

### Installation Target Mapping

```mermaid
graph LR
    subgraph "Plugin Bundle"
        PCmds["commands/*.md"]
        PAgents["agents/*.md"]
        PMCP["mcp/*.json"]
        PHooks["hooks/*.sh"]
        PScripts["scripts/*.sh"]
        PTemplates["templates/*.md"]
    end
    
    subgraph "Project .claude/"
        ProjectCmds[".claude/commands/<br/>command files"]
        ProjectAgents[".claude/agents/<br/>agent files"]
        ProjectMCP[".claude/mcp.json<br/>merged config"]
        ProjectHooks[".claude/hooks/<br/>hook scripts"]
    end
    
    subgraph "User ~/.claude/"
        UserCmds["~/.claude/commands/<br/>if --global"]
        UserAgents["~/.claude/agents/<br/>if --global"]
        UserHooks["~/.claude/hooks/<br/>if --global"]
    end
    
    PCmds --> ProjectCmds
    PAgents --> ProjectAgents
    PMCP --> ProjectMCP
    PHooks --> ProjectHooks
    PScripts --> ProjectHooks
    PTemplates --> ProjectCmds
    
    PCmds -.->|"--global flag"| UserCmds
    PAgents -.->|"--global flag"| UserAgents
    PHooks -.->|"--global flag"| UserHooks
```

Sources: [README.md:297-316](), [QUICK_REFERENCE.md:239-260]()

| Plugin Component | Default Target | Global Target (--global) |
|------------------|----------------|--------------------------|
| `commands/*.md` | `.claude/commands/` | `~/.claude/commands/` |
| `agents/*.md` | `.claude/agents/` | `~/.claude/agents/` |
| `mcp/*.json` | `.claude/mcp.json` (merged) | `~/.claude/mcp.json` (merged) |
| `hooks/*.sh` | `.claude/hooks/` | `~/.claude/hooks/` |
| `scripts/*.sh` | `.claude/hooks/` | `~/.claude/hooks/` |
| `templates/*.md` | `.claude/commands/` | `~/.claude/commands/` |

Sources: [README.md:574-607](), [QUICK_REFERENCE.md:239-260]()

---

## Plugin Distribution

Plugins can be distributed through multiple channels.

### Distribution Methods

| Method | Command | Use Case |
|--------|---------|----------|
| **Plugin Registry** | `/plugin install name` | Public plugins, automatic updates |
| **Git Repository** | `/plugin install github.com/user/repo` | Open source, version control |
| **Local Directory** | `/plugin install ./path/to/plugin/` | Development, testing |
| **Archive File** | `/plugin install plugin.tar.gz` | Offline distribution |
| **Git Version Control** | Commit `.claude/` to repo | Team sharing within project |

Sources: [README.md:297-316]()

### Team Distribution Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant CI as CI/CD
    participant Team as Team Member
    
    Dev->>Dev: Create plugin in .claude/
    Dev->>Git: Commit .claude/ directory
    Git->>CI: Trigger validation
    CI->>CI: Validate plugin.yaml
    CI->>CI: Test plugin installation
    CI-->>Git: Mark as validated
    Team->>Git: Pull changes
    Team->>Team: Plugin auto-available
```

Sources: [README.md:574-607](), [README.md:664-680]()

---

## Best Practices

### Plugin Design Principles

| Principle | Do | Don't |
|-----------|-----|-------|
| **Cohesion** | Bundle related features | Mix unrelated functionality |
| **Documentation** | Include comprehensive README | Assume users know context |
| **Testing** | Test all components together | Test in isolation only |
| **Dependencies** | Declare all dependencies | Assume tools are installed |
| **Versioning** | Use semantic versioning | Use arbitrary version numbers |
| **Security** | Use environment variables | Hardcode credentials |

Sources: [README.md:664-680]()

### Plugin Checklist

- [ ] `plugin.yaml` manifest is valid and complete
- [ ] All commands have YAML frontmatter
- [ ] All agents have proper tool declarations
- [ ] MCP configurations reference environment variables
- [ ] Hook scripts are executable (`chmod +x`)
- [ ] README.md includes installation and usage instructions
- [ ] Dependencies are documented
- [ ] Examples are provided for main features
- [ ] Version number follows semantic versioning
- [ ] No sensitive data is hardcoded

Sources: [README.md:664-680]()

### Plugin Testing Strategy

```mermaid
graph TD
    CreatePlugin["1. Create Plugin Structure"]
    LocalTest["2. Test Local Install<br/>/plugin install ./plugin/"]
    TestCommands["3. Test Each Command<br/>/command-name"]
    TestAgents["4. Verify Agent Delegation"]
    TestMCP["5. Test MCP Integration"]
    TestHooks["6. Verify Hooks Execute"]
    Integration["7. Test Full Workflow"]
    Document["8. Document Results"]
    
    CreatePlugin --> LocalTest
    LocalTest --> TestCommands
    TestCommands --> TestAgents
    TestAgents --> TestMCP
    TestMCP --> TestHooks
    TestHooks --> Integration
    Integration --> Document
```

Sources: [README.md:664-680](), [LEARNING-ROADMAP.md:162-212]()

---

## Use Cases

### Team Onboarding

Plugins enable rapid team onboarding by packaging all team-specific configurations into a single install.

**Scenario:**
```bash
# New team member clones repository
git clone https://github.com/team/project

# Single command installs all team standards
cd project
claude # Opens Claude Code
/plugin install team-standards

# Now has access to:
# - Team slash commands
# - Specialized subagents
# - MCP integrations
# - Quality gates via hooks
```

Sources: [README.md:74-90](), [LEARNING-ROADMAP.md:162-212]()

### Complete Solutions

Plugins provide turn-key solutions for common development tasks.

| Task | Plugin | Features Included |
|------|--------|-------------------|
| **PR Reviews** | pr-review | Security checks, test validation, performance analysis |
| **Deployment** | devops-automation | Deploy commands, rollback, health checks, incident response |
| **Documentation** | documentation | API docs, README generation, doc validation |

Sources: [README.md:611-659](), [INDEX.md:144-237]()

---

## Related Concepts

- **Slash Commands** ([#3.1](#3.1)) - User-invoked shortcuts bundled in plugins
- **Subagents** ([#5.2](#5.2)) - Specialized AI assistants bundled in plugins
- **MCP Protocol** ([#6.1](#6.1)) - External integrations bundled in plugins
- **Hooks System** ([#6.2](#6.2)) - Event-driven automation bundled in plugins

Sources: [README.md:1-748]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08-checkpoints/README.md](08-checkpoints/README.md)
- [09-advanced-features/README.md](09-advanced-features/README.md)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



Advanced Features extend Claude Code's core capabilities with planning, reasoning, automation, and control mechanisms. These power-user tools enable sophisticated workflows for complex development tasks, CI/CD integration, and fine-grained control over Claude's behavior.

For foundational features like commands and memory, see [Slash Commands](#3.1) and [Memory](#4.1). For reactive automation, see [Hooks](#6.2). For basic CLI usage, see [CLI Interface](#2.1).

---

## Overview

Advanced Features represent the highest level of sophistication in the Claude Code automation hierarchy. They provide capabilities for:

- **Pre-execution planning** via Planning Mode and Extended Thinking
- **Execution control** through Permission Modes and Background Tasks
- **Non-interactive operation** via Headless Mode
- **Multi-context management** through Session Management
- **Developer experience enhancement** with Interactive Features
- **Behavior customization** through hierarchical configuration

These features are designed for power users who need precise control over Claude's behavior, complex workflow orchestration, or integration into automated pipelines.

**Sources:** [README.md:362-461](), [09-advanced-features/README.md:1-36](), [LEARNING-ROADMAP.md:69]()

---

## Feature Categories and Architecture

### Advanced Features Ecosystem

```mermaid
graph TB
    subgraph "Pre-Execution Layer"
        PLAN["/plan command<br/>Planning Mode"]
        THINK["/think command<br/>Extended Thinking"]
    end
    
    subgraph "Execution Control Layer"
        PERM["/permission command<br/>unrestricted|confirm|readonly|custom"]
        TASK["/task commands<br/>Background Tasks<br/>bg-* task IDs"]
    end
    
    subgraph "Session Layer"
        SESS["/session commands<br/>list|new|switch|save|load"]
        HEADLESS["--headless flag<br/>Non-interactive Mode"]
    end
    
    subgraph "Configuration Layer"
        GLOBAL["~/.claude/config.json<br/>Global Settings"]
        PROJECT[".claude/config.json<br/>Project Settings"]
        ENV["CLAUDE_* env vars<br/>Runtime Overrides"]
    end
    
    subgraph "Interactive Layer"
        SHORTCUTS["Ctrl+R, Tab, ↑/↓<br/>Keyboard Shortcuts"]
        MULTI["Backslash continuation<br/>Multi-line Input"]
        HISTORY["Command History<br/>Search & Replay"]
    end
    
    PLAN --> PERM
    THINK --> PERM
    PERM --> TASK
    PERM --> SESS
    SESS --> HEADLESS
    
    GLOBAL --> PROJECT
    PROJECT --> ENV
    ENV -.->|Configures| PLAN
    ENV -.->|Configures| THINK
    ENV -.->|Configures| PERM
    ENV -.->|Configures| TASK
    ENV -.->|Configures| SESS
    
    SHORTCUTS -.->|Available in| SESS
    MULTI -.->|Available in| SESS
    HISTORY -.->|Available in| SESS
```

**Sources:** [09-advanced-features/README.md:23-36](), [README.md:362-461]()

---

## CLI Flags and Commands

### Advanced CLI Flags Reference

```mermaid
graph LR
    subgraph "Planning & Thinking"
        PLAN_FLAG["--permission-mode plan<br/>Planning Mode Entry"]
        BETAS["--betas interleaved-thinking<br/>Extended Thinking API"]
    end
    
    subgraph "Permission Control"
        PERM_FLAG["--permission-mode<br/>unrestricted|confirm|plan"]
        SKIP_PERM["--dangerously-skip-permissions<br/>Bypass All Prompts"]
        TOOLS["--tools<br/>Bash,Edit,Read,Grep,Glob"]
        ALLOWED["--allowedTools<br/>Bash(git log:*)"]
        DISALLOWED["--disallowedTools<br/>Bash(rm:*)"]
    end
    
    subgraph "Execution Mode"
        HEADLESS_FLAG["--headless<br/>Non-interactive Execution"]
        MAX_TURNS["--max-turns<br/>Limit Agentic Actions"]
        SCRIPT["--script file.claude<br/>Task Script Execution"]
    end
    
    subgraph "Session Control"
        SESSION_ID["--session-id UUID<br/>Specific Session"]
        FORK["--fork-session<br/>Branch Conversation"]
        RESUME["-r, --resume name<br/>Resume Named Session"]
        CONTINUE["-c, --continue<br/>Resume Last Session"]
    end
    
    subgraph "Output Control"
        OUTPUT_FMT["--output-format<br/>text|json|stream-json"]
        JSON_SCHEMA["--json-schema<br/>Validate Response"]
        VERBOSE["--verbose<br/>Debug Logging"]
    end
    
    HEADLESS_FLAG --> MAX_TURNS
    HEADLESS_FLAG --> SCRIPT
    HEADLESS_FLAG --> OUTPUT_FMT
    
    PERM_FLAG --> SKIP_PERM
    TOOLS --> ALLOWED
    TOOLS --> DISALLOWED
    
    RESUME --> FORK
    CONTINUE --> SESSION_ID
```

**Sources:** [10-cli/README.md:24-247](), [09-advanced-features/README.md:506-614]()

---

## Planning and Extended Thinking

### Planning Mode Activation

Planning Mode creates detailed implementation plans before execution. It can be invoked explicitly or automatically for complex tasks.

| Activation Method | Command/Trigger | When Used |
|------------------|-----------------|-----------|
| **Explicit** | `/plan <description>` | User requests planning |
| **Automatic** | Complex multi-file task | Claude detects complexity |
| **CLI Flag** | `--permission-mode plan` | Pre-configured planning |

### Planning Mode Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "claude CLI"
    participant PlanMode as "Planning Mode<br/>(planning.autoEnter)"
    participant Agent as "Main Agent"
    
    User->>CLI: "/plan Implement auth system"
    CLI->>PlanMode: Activate planning mode
    
    PlanMode->>PlanMode: Analyze task complexity
    PlanMode->>PlanMode: Break into phases
    PlanMode->>PlanMode: Estimate time & files
    
    PlanMode->>User: "Display Implementation Plan<br/>- Phase 1: Setup<br/>- Phase 2: Backend<br/>- Phase 3: Frontend<br/>Ready to proceed?"
    
    User->>PlanMode: "yes" or "modify plan"
    
    alt User Approves
        PlanMode->>Agent: Execute plan
        Agent->>Agent: Implement Phase 1
        Agent->>Agent: Implement Phase 2
        Agent->>User: Progress updates
    else User Modifies
        User->>PlanMode: Modification instructions
        PlanMode->>PlanMode: Update plan
        PlanMode->>User: Show revised plan
    else User Rejects
        PlanMode->>CLI: Cancel planning
    end
```

**Configuration Keys:**
- `planning.autoEnter` - Auto-activate for complex tasks
- `planning.requireApproval` - Require user approval before execution
- `planning.showTimeEstimates` - Display time estimates

**Sources:** [09-advanced-features/README.md:39-155](), [README.md:368-380]()

### Extended Thinking Activation

Extended Thinking enables deep reasoning for architectural decisions and complex problem-solving.

```mermaid
graph TD
    INPUT["User Query"]
    
    INPUT --> CHECK{Query Complexity?}
    
    CHECK -->|Simple| DIRECT["Direct Response"]
    CHECK -->|Complex| AUTO["Auto-activate<br/>Extended Thinking"]
    CHECK -->|"/think" command| EXPLICIT["Explicit Activation"]
    
    AUTO --> THINK["Extended Thinking Process<br/><extended_thinking>"]
    EXPLICIT --> THINK
    
    THINK --> ANALYZE["1. Context Analysis"]
    ANALYZE --> APPROACHES["2. Evaluate Approaches"]
    APPROACHES --> TRADEOFFS["3. Analyze Trade-offs"]
    TRADEOFFS --> DECISION["4. Recommendation"]
    
    DECISION --> RESPONSE["Response with Reasoning"]
    DIRECT --> RESPONSE
```

**Configuration Keys:**
- `extendedThinking.enabled` - Enable extended thinking
- `extendedThinking.showThinkingProcess` - Display `<extended_thinking>` blocks
- `extendedThinking.minThinkingTime` - Minimum reasoning duration (seconds)

**Sources:** [09-advanced-features/README.md:157-269](), [README.md:381-390]()

For detailed information, see [Planning & Extended Thinking](#8.1).

---

## Permission Control

### Permission Mode Matrix

```mermaid
graph TB
    subgraph "Permission Modes"
        UNRES["unrestricted<br/>Default Mode"]
        CONFIRM["confirm<br/>Ask Before Actions"]
        READONLY["readonly<br/>Analysis Only"]
        CUSTOM["custom<br/>Granular Control"]
    end
    
    subgraph "Tool Access"
        ALL_TOOLS["All Tools<br/>Read,Write,Edit,Bash,Git"]
        READ_TOOLS["Read-Only Tools<br/>Read,Grep,Glob"]
        NO_TOOLS["No Tool Access"]
    end
    
    subgraph "Git Operations"
        GIT_ALL["All Git Commands"]
        GIT_SAFE["Safe Git Commands<br/>log,status,diff"]
        GIT_NONE["No Git Access"]
    end
    
    UNRES --> ALL_TOOLS
    UNRES --> GIT_ALL
    
    CONFIRM --> ALL_TOOLS
    CONFIRM -->|User Approval| GIT_ALL
    
    READONLY --> READ_TOOLS
    READONLY --> GIT_SAFE
    
    CUSTOM -->|permissions.allowed| ALL_TOOLS
    CUSTOM -->|permissions.blocked| NO_TOOLS
    CUSTOM -->|permissions.requireConfirmation| GIT_ALL
```

**CLI Configuration:**

| CLI Flag | Effect | Example |
|----------|--------|---------|
| `--permission-mode` | Set initial mode | `--permission-mode readonly` |
| `--tools` | Limit available tools | `--tools "Read,Grep,Glob"` |
| `--allowedTools` | Execute without prompts | `--allowedTools "Bash(git log:*)"` |
| `--disallowedTools` | Block specific tools | `--disallowedTools "Bash(rm:*)"` |
| `--dangerously-skip-permissions` | Skip all prompts | Use with extreme caution |

**Runtime Commands:**
```
/permission readonly      # Code review mode
/permission confirm       # Learning mode
/permission unrestricted  # Full automation
```

**Sources:** [09-advanced-features/README.md:397-502](), [10-cli/README.md:125-149](), [README.md:406-417]()

---

## Background Tasks

### Background Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Requested: User requests async operation
    Requested --> Starting: Assign task ID (bg-XXXX)
    Starting --> Running: Execute in background
    
    Running --> Running: Progress updates
    Running --> Completed: Success
    Running --> Failed: Error
    Running --> Cancelled: User cancels
    
    Completed --> [*]: Auto-cleanup
    Failed --> [*]: Auto-cleanup
    Cancelled --> [*]: Immediate cleanup
    
    Running --> StatusCheck: /task status bg-XXXX
    StatusCheck --> Running
    
    Running --> ShowOutput: /task show bg-XXXX
    ShowOutput --> Running
    
    Running --> CancelTask: /task cancel bg-XXXX
    CancelTask --> Cancelled
```

**Task Management Commands:**

| Command | Purpose | Example |
|---------|---------|---------|
| `/task list` | Show all active tasks | Lists `bg-1234`, `bg-1235` |
| `/task status <id>` | Check progress | `/task status bg-1234` |
| `/task show <id>` | View live output | `/task show bg-1234` |
| `/task cancel <id>` | Terminate task | `/task cancel bg-1234` |

**Configuration:**
- `backgroundTasks.enabled` - Enable background task execution
- `backgroundTasks.maxConcurrentTasks` - Limit parallel tasks (default: 5)
- `backgroundTasks.notifyOnCompletion` - Show completion notifications
- `backgroundTasks.logOutput` - Save task output to logs

**Sources:** [09-advanced-features/README.md:272-395](), [README.md:393-405]()

For detailed information, see [Permission Modes & Background Tasks](#8.2).

---

## Headless Mode and CI/CD Integration

### Headless Execution Patterns

```mermaid
graph TB
    subgraph "Interactive Mode (Default)"
        INTERACTIVE["claude<br/>Interactive REPL"]
        PROMPT["User Prompts"]
        RESPONSE["Claude Responses"]
        
        INTERACTIVE --> PROMPT
        PROMPT --> RESPONSE
        RESPONSE --> PROMPT
    end
    
    subgraph "Headless Mode"
        HEADLESS_CMD["claude --headless"]
        TASK_INPUT["--task 'description'<br/>or<br/>--script file.claude"]
        EXECUTE["Non-interactive Execution"]
        OUTPUT["Output to stdout/file"]
        EXIT["Exit on completion/error"]
        
        HEADLESS_CMD --> TASK_INPUT
        TASK_INPUT --> EXECUTE
        EXECUTE --> OUTPUT
        OUTPUT --> EXIT
    end
    
    subgraph "CI/CD Integration"
        GHA["GitHub Actions<br/>.github/workflows/*.yml"]
        JENKINS["Jenkins Pipeline<br/>Jenkinsfile"]
        GITLAB["GitLab CI<br/>.gitlab-ci.yml"]
        
        GHA --> HEADLESS_CMD
        JENKINS --> HEADLESS_CMD
        GITLAB --> HEADLESS_CMD
    end
```

**Headless Mode Flags:**

| Flag | Purpose | Default |
|------|---------|---------|
| `--headless` | Enable non-interactive mode | false |
| `--task <description>` | Execute specific task | - |
| `--script <file>` | Execute task script | - |
| `--max-turns` | Limit agentic actions | unlimited |
| `--output-format` | Format output | text |
| `headless.exitOnError` | Exit on first error | true |
| `headless.timeout` | Max execution time (seconds) | 3600 |

**Example CI/CD Configuration:**

```yaml
# .github/workflows/ai-review.yml
- name: AI Code Review
  env:
    ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
  run: |
    claude --headless \
      --task "Review PR changes" \
      --output-format json \
      --max-turns 1 > review.json
```

**Sources:** [09-advanced-features/README.md:506-614](), [10-cli/README.md:306-363](), [README.md:419-427]()

---

## Session Management

### Session Operations

```mermaid
graph LR
    subgraph "Session Creation"
        NEW["/session new 'name'<br/>Create new session"]
        AUTO["Auto-created<br/>on first interaction"]
    end
    
    subgraph "Session Storage"
        SESSION_DIR["~/.claude/sessions/<br/>Session data"]
        SESSION_FILE["session-<uuid>.json<br/>Conversation history"]
        SESSION_INDEX["sessions.index<br/>Session metadata"]
    end
    
    subgraph "Session Control"
        LIST["/session list<br/>Show all sessions"]
        SWITCH["/session switch<br/>Change active session"]
        SAVE["/session save<br/>Checkpoint state"]
        LOAD["/session load<br/>Restore state"]
    end
    
    subgraph "CLI Session Control"
        CLI_RESUME["-r, --resume<br/>Resume by name"]
        CLI_CONTINUE["-c, --continue<br/>Resume last"]
        CLI_SESSION["--session-id<br/>Use specific UUID"]
        CLI_FORK["--fork-session<br/>Branch session"]
    end
    
    NEW --> SESSION_FILE
    AUTO --> SESSION_FILE
    SESSION_FILE --> SESSION_DIR
    SESSION_FILE --> SESSION_INDEX
    
    LIST --> SESSION_INDEX
    SWITCH --> SESSION_INDEX
    
    CLI_RESUME --> SESSION_INDEX
    CLI_CONTINUE --> SESSION_INDEX
    CLI_SESSION --> SESSION_FILE
    CLI_FORK --> SESSION_FILE
```

**Session Configuration:**
- `sessions.autoSave` - Auto-save session state periodically
- `sessions.autoSaveInterval` - Save interval in seconds (default: 300)
- `sessions.maxSessions` - Maximum retained sessions (default: 10)
- `sessions.persistHistory` - Keep command history across sessions

**CLI Session Examples:**
```bash
# Resume last session
claude -c

# Resume named session
claude -r "feature-auth"

# Fork session for experimentation
claude --resume feature-auth --fork-session

# Use specific session UUID
claude --session-id "550e8400-e29b-41d4-a716-446655440000"
```

**Sources:** [09-advanced-features/README.md:616-698](), [10-cli/README.md:214-234](), [README.md:428-438]()

For detailed information, see [Headless Mode & Session Management](#8.3).

---

## Configuration System

### Configuration Hierarchy and Precedence

```mermaid
graph TB
    subgraph "Configuration Sources (Lowest to Highest Priority)"
        DEFAULTS["Built-in Defaults<br/>hardcoded values"]
        GLOBAL["~/.claude/config.json<br/>Global user config"]
        PROJECT[".claude/config.json<br/>Project config"]
        LOCAL[".claude/*.local<br/>Local overrides"]
        ENV["Environment Variables<br/>CLAUDE_* vars"]
        CLI["CLI Flags<br/>--model, --permission-mode, etc"]
    end
    
    subgraph "Configuration Domains"
        PLANNING_CFG["planning.*<br/>autoEnter, requireApproval"]
        THINKING_CFG["extendedThinking.*<br/>enabled, showThinkingProcess"]
        TASKS_CFG["backgroundTasks.*<br/>maxConcurrentTasks"]
        PERMS_CFG["permissions.*<br/>mode, allowed, blocked"]
        SESSIONS_CFG["sessions.*<br/>autoSave, maxSessions"]
        HEADLESS_CFG["headless.*<br/>exitOnError, timeout"]
    end
    
    DEFAULTS --> GLOBAL
    GLOBAL --> PROJECT
    PROJECT --> LOCAL
    LOCAL --> ENV
    ENV --> CLI
    
    CLI -.->|Configures| PLANNING_CFG
    CLI -.->|Configures| THINKING_CFG
    CLI -.->|Configures| TASKS_CFG
    CLI -.->|Configures| PERMS_CFG
    CLI -.->|Configures| SESSIONS_CFG
    CLI -.->|Configures| HEADLESS_CFG
```

### Configuration File Structure

**Complete configuration example** (`.claude/config.json`):

```json
{
  "planning": {
    "autoEnter": true,
    "complexityThreshold": 3,
    "requireApproval": true,
    "showTimeEstimates": true
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true,
    "minThinkingTime": 5,
    "maxThinkingTime": 60
  },
  "backgroundTasks": {
    "enabled": true,
    "maxConcurrentTasks": 5,
    "notifyOnCompletion": true,
    "autoCleanup": true,
    "logOutput": true
  },
  "permissions": {
    "mode": "unrestricted",
    "requireConfirmationFor": ["Bash:rm", "Git:push --force"],
    "blockedCommands": ["dd", "mkfs", "format"]
  },
  "sessions": {
    "autoSave": true,
    "autoSaveInterval": 300,
    "maxSessions": 10,
    "persistHistory": true
  },
  "headless": {
    "exitOnError": true,
    "verbose": true,
    "timeout": 3600,
    "logFile": "./claude-headless.log"
  }
}
```

### Environment Variable Overrides

| Variable | Configuration Key | Example |
|----------|------------------|---------|
| `CLAUDE_MODEL` | `general.model` | `claude-opus-4` |
| `CLAUDE_PLANNING_MODE` | `planning.autoEnter` | `true` |
| `CLAUDE_EXTENDED_THINKING` | `extendedThinking.enabled` | `true` |
| `CLAUDE_PERMISSION_MODE` | `permissions.mode` | `confirm` |
| `CLAUDE_LOG_LEVEL` | `logging.level` | `debug` |
| `ANTHROPIC_API_KEY` | API authentication | `sk-ant-...` |

**Sources:** [09-advanced-features/README.md:801-999](), [10-cli/README.md:79-259]()

---

## Interactive Features

### Keyboard Shortcuts Reference

```mermaid
graph TB
    subgraph "Navigation Shortcuts"
        CTRL_A["Ctrl+A<br/>Move to line start"]
        CTRL_E["Ctrl+E<br/>Move to line end"]
        UP_DOWN["↑ / ↓<br/>Command history"]
        CTRL_R["Ctrl+R<br/>Search history"]
    end
    
    subgraph "Editing Shortcuts"
        CTRL_K["Ctrl+K<br/>Cut to end"]
        CTRL_U["Ctrl+U<br/>Cut to start"]
        CTRL_W["Ctrl+W<br/>Delete word backward"]
        CTRL_Y["Ctrl+Y<br/>Paste (yank)"]
        TAB["Tab<br/>Autocomplete"]
    end
    
    subgraph "Control Shortcuts"
        CTRL_C["Ctrl+C<br/>Cancel operation"]
        CTRL_D["Ctrl+D<br/>Exit Claude Code"]
        CTRL_L["Ctrl+L<br/>Clear screen"]
        CTRL_Z["Ctrl+Z<br/>Suspend (background)"]
    end
    
    subgraph "Multi-line Input"
        BACKSLASH["Backslash (\)<br/>Continue line"]
        END_MARKER["\\end<br/>Finish multi-line"]
    end
```

### Command Completion System

**Tab completion** provides intelligent suggestions for:
- Command names (`/che<Tab>` → `/checkpoint`)
- Subcommands (`/checkpoint <Tab>` → `list`, `save`, `rewind`)
- File paths (context-aware from workspace)
- Session names (from `sessions.index`)
- Checkpoint names (from checkpoint history)

**Command history search** (Ctrl+R):
```
(reverse-i-search)`test': /checkpoint save "Before test refactor"
```

**Sources:** [09-advanced-features/README.md:701-798](), [README.md:438-445]()

---

## Feature Integration Patterns

### Combined Feature Workflow Example

```mermaid
sequenceDiagram
    participant User
    participant Session as "Session Management"
    participant Plan as "Planning Mode"
    participant Perm as "Permission Control"
    participant Task as "Background Tasks"
    participant Check as "Checkpoints"
    
    User->>Session: /session new "refactor-auth"
    Session-->>User: Created session-abc123
    
    User->>Plan: /plan Refactor auth module
    Plan->>Plan: Analyze complexity
    Plan-->>User: Show implementation plan
    
    User->>Plan: Approve plan
    Plan->>Perm: Check permission mode
    Perm-->>Plan: Mode: confirm
    
    Plan->>User: Request approval for Phase 1
    User->>Plan: Approve
    
    Plan->>Task: Start tests in background (bg-5001)
    Task-->>User: Tests running...
    
    Plan->>Check: Auto-checkpoint "Before refactor"
    Plan->>Plan: Execute Phase 1
    
    Task-->>User: Tests completed (bg-5001)
    
    Plan->>User: Phase 1 complete, proceed?
    User->>Plan: Continue
```

**Sources:** [09-advanced-features/README.md:1-36](), [README.md:610-660]()

---

## When to Use Advanced Features

| Scenario | Recommended Features | Configuration |
|----------|---------------------|---------------|
| **Complex multi-file refactoring** | Planning Mode + Checkpoints | `planning.autoEnter: true` |
| **Architectural decisions** | Extended Thinking | `extendedThinking.enabled: true` |
| **Code review** | Permission Mode (readonly) | `--permission-mode readonly` |
| **Learning/pair programming** | Permission Mode (confirm) | `--permission-mode confirm` |
| **CI/CD pipeline** | Headless Mode + JSON output | `--headless --output-format json` |
| **Long test suites** | Background Tasks | `backgroundTasks.enabled: true` |
| **Multiple feature branches** | Session Management | `sessions.autoSave: true` |
| **Safe experimentation** | Checkpoints + Planning | See [Checkpoints](#3.2) |
| **Batch processing** | Headless + CLI scripts | `--script tasks.claude` |
| **Team collaboration** | Project config + hooks | `.claude/config.json` |

**Sources:** [README.md:72-89](), [LEARNING-ROADMAP.md:217-271]()

---

## Best Practices

### Feature Selection Guidelines

**Planning Mode:**
- ✅ Use for multi-file refactoring, new features, architectural changes
- ❌ Avoid for simple bug fixes, formatting, single-file edits
- Configure `planning.complexityThreshold` to control auto-activation

**Extended Thinking:**
- ✅ Use for architectural decisions, complex trade-off analysis
- ❌ Avoid for straightforward implementation tasks
- Set `extendedThinking.showThinkingProcess: true` to learn from reasoning

**Permission Modes:**
- Use `readonly` for code review and security audits
- Use `confirm` for learning and pair programming
- Use `unrestricted` for trusted automation
- Configure `permissions.requireConfirmationFor` for specific dangerous commands

**Background Tasks:**
- ✅ Use for test suites, builds, deployments, long analysis
- ❌ Avoid for tasks requiring immediate results
- Limit `backgroundTasks.maxConcurrentTasks` based on system resources

**Headless Mode:**
- ✅ Use for CI/CD, scheduled tasks, batch processing
- ❌ Avoid for interactive development sessions
- Always set `--max-turns` to prevent runaway execution

**Session Management:**
- Create separate sessions for unrelated features
- Use descriptive names: `feature-auth`, `bug-payment-error`
- Configure `sessions.maxSessions` to manage disk usage

**Sources:** [09-advanced-features/README.md:1003-1033](), [LEARNING-ROADMAP.md:374-396]()

---

## Troubleshooting

### Common Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| **Planning mode not activating** | `complexityThreshold` too high | Lower `planning.complexityThreshold` or use `/plan` explicitly |
| **Permission prompts too frequent** | Mode set to `confirm` | Switch to `unrestricted` or use `--allowedTools` |
| **Background task limit reached** | Too many concurrent tasks | Increase `backgroundTasks.maxConcurrentTasks` |
| **Headless mode hangs** | No timeout configured | Set `headless.timeout` or use `--max-turns` |
| **Session not found** | Session expired or deleted | Check `sessions.maxSessions` and retention |
| **Config not loading** | Wrong file location | Verify `.claude/config.json` in project root |

**Sources:** [09-advanced-features/README.md:1-36]()

---

## Related Documentation

- [Planning & Extended Thinking](#8.1) - Detailed guide to planning and reasoning modes
- [Permission Modes & Background Tasks](#8.2) - Execution control and async operations
- [Headless Mode & Session Management](#8.3) - Non-interactive operation and multi-session workflows
- [Checkpoints & Rewind](#3.2) - Safe experimentation with conversation snapshots
- [CLI Interface](#2.1) - Complete command-line reference
- [Hooks System](#6.2) - Event-driven automation and validation
- [Configuration & Extension](#11) - Configuration system and customization

**Sources:** [README.md:1-749](), [LEARNING-ROADMAP.md:1-529]()

---

# Page: Planning & Extended Thinking

# Planning & Extended Thinking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08-checkpoints/README.md](08-checkpoints/README.md)
- [09-advanced-features/README.md](09-advanced-features/README.md)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



Planning Mode and Extended Thinking are advanced reasoning capabilities in Claude Code that enable systematic task decomposition and deep analytical reasoning for complex development challenges. Planning Mode creates detailed implementation plans before execution, while Extended Thinking enables deliberate, step-by-step reasoning for architectural and design decisions.

For session state management and recovery features, see [Checkpoints & Rewind](#8). For other advanced features like Background Tasks and Permission Modes, see [Permission Modes & Background Tasks](#8.2). For headless execution and multi-session workflows, see [Headless Mode & Session Management](#8.3).

---

## Overview

These features address different aspects of complex problem-solving:

| Feature | Purpose | Activation | Output |
|---------|---------|------------|--------|
| **Planning Mode** | Task decomposition before implementation | `/plan` or automatic | Structured implementation plan with phases and estimates |
| **Extended Thinking** | Deep reasoning for architectural decisions | `/think` or automatic | Systematic analysis with trade-off evaluation |

Both features can be triggered explicitly via slash commands or activated automatically when Claude detects sufficient complexity in a task or query.

**Sources:** [README.md:368-390](), [09-advanced-features/README.md:1-36]()

---

## Planning Mode

### Activation and Workflow

Planning Mode implements a two-phase execution model where analysis and implementation are separated.

#### Planning Mode Execution Flow

```mermaid
graph TD
    A["User Request"] --> B{"Complexity<br/>Assessment"}
    B -->|"Complex"| C["Enter Planning Mode"]
    B -->|"Simple"| D["Direct Implementation"]
    C --> E["Planning Phase"]
    E --> F["Generate Plan:<br/>- Phases<br/>- Time estimates<br/>- File changes<br/>- Risk assessment"]
    F --> G["Present Plan<br/>to User"]
    G --> H{"User<br/>Approval"}
    H -->|"Approve"| I["Implementation Phase"]
    H -->|"Modify"| J["Update Plan"]
    H -->|"Reject"| K["Cancel"]
    J --> G
    I --> L["Execute Plan<br/>Step by Step"]
    L --> M["Completed<br/>Implementation"]
    D --> M
```

**Sources:** [09-advanced-features/README.md:39-91]()

#### Explicit Activation

```bash
# Trigger planning mode explicitly
/plan Implement user authentication system
```

When invoked with `/plan`, Claude immediately enters the planning phase and generates a structured implementation plan.

**Sources:** [09-advanced-features/README.md:65-79](), [README.md:368-378]()

#### Automatic Activation

Claude automatically enters planning mode when it detects:
- Multi-file refactoring requirements
- Complex architectural changes
- Database migrations
- Major API redesigns
- Tasks with estimated complexity above configured threshold

**Sources:** [09-advanced-features/README.md:71-79]()

### Planning Phase Structure

A complete plan includes:

| Component | Description | Example |
|-----------|-------------|---------|
| **Phases** | Logical groupings of implementation steps | Infrastructure Setup, Backend Implementation, Frontend Integration |
| **Steps** | Individual actionable tasks within each phase | Install WebSocket libraries, Create notification service |
| **Time Estimates** | Duration predictions for phases and overall task | Phase 1: 45 min, Total: 3-4 hours |
| **File Analysis** | Files to modify and new files to create | Files to modify: 12, New files: 8 |
| **Risk Assessment** | Potential issues and dependencies | Breaking changes to existing API, requires database migration |

**Sources:** [09-advanced-features/README.md:87-142]()

#### Example Plan Output

From [09-advanced-features/README.md:89-142]():

```
## Implementation Plan

### Phase 1: Infrastructure Setup
1. Install WebSocket libraries (socket.io)
2. Set up WebSocket server
3. Configure connection management

### Phase 2: Backend Implementation
4. Create notification service
5. Implement notification queue
6. Add database schema for notifications
7. Create API endpoints

### Phase 3: Frontend Integration
8. Set up WebSocket client
9. Create notification UI components
10. Implement notification state management
11. Add notification permissions

### Phase 4: Testing & Deployment
12. Write unit tests
13. Write integration tests
14. Update documentation
15. Deploy to staging

Estimated time: 3-4 hours
Files to modify: 12
New files to create: 8
```

**Sources:** [09-advanced-features/README.md:89-142]()

### Plan Modification

Users can request plan modifications before implementation begins:

```
User: Modify the plan - skip the queue for now, we'll add it later

Claude: Updated plan:
[Shows modified plan with queue implementation removed from Phase 2]

User: Looks good, proceed
```

**Sources:** [09-advanced-features/README.md:131-142]()

### Planning Mode Configuration

#### Configuration Schema

```json
{
  "planning": {
    "autoEnter": true,
    "complexityThreshold": 3,
    "requireApproval": true,
    "showTimeEstimates": true
  }
}
```

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `autoEnter` | boolean | `true` | Automatically enter planning mode for complex tasks |
| `complexityThreshold` | integer | `3` | Minimum complexity level (1-5) to trigger auto-planning |
| `requireApproval` | boolean | `true` | Require user approval before implementation |
| `showTimeEstimates` | boolean | `true` | Display time estimates in plans |

**Sources:** [09-advanced-features/README.md:145-154](), [09-advanced-features/README.md:847-854]()

### Use Cases for Planning Mode

**Appropriate scenarios:**
- Complex multi-file refactoring
- New feature implementations requiring multiple modules
- Architectural changes affecting system design
- Database schema migrations
- Major API redesigns or version updates

**Inappropriate scenarios:**
- Simple bug fixes in single files
- Code formatting or style changes
- Single-file edits
- Quick queries or information requests

**Sources:** [09-advanced-features/README.md:50-63]()

---

## Extended Thinking

### Extended Thinking Process

Extended Thinking enables Claude to reason through complex problems using a structured, visible thought process.

#### Extended Thinking Workflow

```mermaid
graph TD
    A["User Query<br/>/think or complex question"] --> B["Enter Extended<br/>Thinking Mode"]
    B --> C["Context Analysis"]
    C --> D["Identify Approaches"]
    D --> E["Evaluate Pros/Cons<br/>for Each Approach"]
    E --> F["Analyze Decision<br/>Factors"]
    F --> G["Synthesize<br/>Recommendation"]
    G --> H["Present Analysis<br/>to User"]
    H --> I["Detailed thinking<br/>visible in output"]
    
    C --> J["thinking_block:<br/>Context Analysis"]
    D --> K["thinking_block:<br/>Approach Enumeration"]
    E --> L["thinking_block:<br/>Trade-off Analysis"]
    F --> M["thinking_block:<br/>Decision Matrix"]
    G --> N["thinking_block:<br/>Final Recommendation"]
```

**Sources:** [09-advanced-features/README.md:159-270]()

### Activation

#### Explicit Command

```bash
# Trigger extended thinking explicitly
/think Should we use microservices or monolith?
```

#### Automatic Activation

Claude automatically uses extended thinking for:
- Architectural design questions
- Technology selection decisions
- Complex trade-off analyses
- System design problems
- Performance optimization strategies

**Sources:** [09-advanced-features/README.md:172-179]()

### Thinking Block Structure

Extended thinking manifests as a structured `<extended_thinking>` block containing:

1. **Context Analysis** - Current situation, constraints, requirements
2. **Approach Enumeration** - Multiple possible solutions or architectures
3. **Pros/Cons Analysis** - Systematic evaluation of each approach
4. **Decision Factors** - Weighting criteria based on specific context
5. **Recommendation** - Final decision with rationale

**Sources:** [09-advanced-features/README.md:189-256]()

### Example: Architectural Decision Analysis

From [09-advanced-features/README.md:189-256](), an extended thinking session evaluating microservices vs monolith:

```
<extended_thinking>
## Context Analysis
- Team size: 5 developers
- Expected traffic: 10k daily users initially
- Need to scale to 100k+ users
- Limited DevOps resources
- 6-month timeline to MVP

## Approach 1: Microservices
Pros:
+ Independent scaling
+ Technology flexibility
+ Team independence
+ Fault isolation

Cons:
- Operational complexity
- Network overhead
- Distributed tracing needed
- Requires DevOps expertise
- Slower initial development

## Approach 2: Monolith
Pros:
+ Simpler deployment
+ Faster initial development
+ Easier debugging
+ Lower operational overhead
+ Single codebase

Cons:
- Scaling challenges later
- All-or-nothing deployments
- Technology lock-in
- Potential for tight coupling

## Decision Factors
1. Team size (5 devs) → Favors monolith
2. DevOps resources (limited) → Favors monolith
3. Timeline (6 months) → Favors monolith
4. Future scale (100k users) → Achievable with monolith + caching
5. Complexity budget → Limited

## Recommendation
Start with a **modular monolith**
</extended_thinking>
```

The thinking block is visible to the user, providing transparency into the reasoning process.

**Sources:** [09-advanced-features/README.md:189-256]()

### Benefits

| Benefit | Description |
|---------|-------------|
| **Thorough Trade-off Analysis** | Systematic examination of pros and cons for each option |
| **Better Architectural Decisions** | Informed choices based on comprehensive evaluation |
| **Edge Case Consideration** | Explicit reasoning about potential issues and scenarios |
| **Systematic Evaluation** | Structured approach prevents overlooking important factors |
| **Transparency** | Visible thought process enables verification and critique |

**Sources:** [09-advanced-features/README.md:181-185]()

### Extended Thinking Configuration

#### Configuration Schema

```json
{
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true,
    "minThinkingTime": 5,
    "maxThinkingTime": 60
  }
}
```

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `enabled` | boolean | `true` | Enable extended thinking capability |
| `showThinkingProcess` | boolean | `true` | Display `<extended_thinking>` blocks to user |
| `minThinkingTime` | integer | `5` | Minimum seconds spent in thinking phase |
| `maxThinkingTime` | integer | `60` | Maximum seconds for thinking phase |

**Sources:** [09-advanced-features/README.md:258-270](), [09-advanced-features/README.md:855-862]()

---

## Planning Mode vs Extended Thinking

### Comparison Matrix

```mermaid
graph TD
    subgraph Planning["Planning Mode"]
        P1["Input: Implementation task"]
        P2["Process: Task decomposition"]
        P3["Output: Executable plan"]
        P4["Action: Code implementation"]
        P1 --> P2
        P2 --> P3
        P3 --> P4
    end
    
    subgraph Thinking["Extended Thinking"]
        T1["Input: Design question"]
        T2["Process: Reasoning analysis"]
        T3["Output: Recommendation"]
        T4["Action: Decision guidance"]
        T1 --> T2
        T2 --> T3
        T3 --> T4
    end
    
    U["User Request"] --> C{"Type?"}
    C -->|"How to implement?"| P1
    C -->|"What to choose?"| T1
```

**Sources:** [09-advanced-features/README.md:39-270]()

| Aspect | Planning Mode | Extended Thinking |
|--------|--------------|-------------------|
| **Primary Purpose** | Implementation roadmap | Decision analysis |
| **Input Type** | "Implement X feature" | "Should we use X or Y?" |
| **Output Format** | Phased plan with steps | Pros/cons analysis with recommendation |
| **Follow-up Action** | Execute implementation steps | Apply decision to implementation |
| **Approval Required** | Yes (configurable) | No (informational) |
| **Visible Process** | Plan structure | `<extended_thinking>` block |
| **Time Scope** | Project timeline (hours/days) | Decision timeframe (immediate) |
| **Modifiable** | Yes (plan can be adjusted) | No (reasoning is final) |

**Sources:** [09-advanced-features/README.md:39-270](), [README.md:368-390]()

### When to Use Each

**Use Planning Mode when:**
- You know *what* to build but need a *roadmap*
- Task involves multiple files or modules
- Implementation requires coordination across phases
- You want to review the approach before starting
- Time and effort estimation is valuable

**Use Extended Thinking when:**
- You're uncertain *which* approach to take
- Multiple architectures or designs are viable
- Trade-offs need careful evaluation
- Decision requires balancing multiple factors
- You need rationale documented for team discussion

**Sources:** [09-advanced-features/README.md:50-63](), [09-advanced-features/README.md:159-185]()

---

## CLI Integration

### Command Mapping

```mermaid
graph LR
    subgraph CLI["CLI Commands"]
        C1["/plan task"]
        C2["/think question"]
        C3["--permission-mode plan"]
        C4["--betas"]
    end
    
    subgraph Config["Configuration"]
        CF1["planning.autoEnter"]
        CF2["planning.requireApproval"]
        CF3["extendedThinking.enabled"]
        CF4["extendedThinking.showThinkingProcess"]
    end
    
    subgraph Features["Feature Activation"]
        F1["Planning Mode"]
        F2["Extended Thinking"]
    end
    
    C1 --> F1
    C3 --> F1
    C2 --> F2
    C4 --> F2
    CF1 --> F1
    CF2 --> F1
    CF3 --> F2
    CF4 --> F2
```

**Sources:** [10-cli/README.md:131-148](), [09-advanced-features/README.md:145-270]()

### Permission Mode Interaction

The `--permission-mode plan` CLI flag activates a read-only mode often used in conjunction with planning:

```bash
# Enter planning mode with read-only permissions
claude --permission-mode plan "design the authentication system"
```

In this mode:
- Claude analyzes code and creates plans
- No file modifications are executed
- Implementation steps are described but not performed
- Useful for code review and design discussions

**Sources:** [10-cli/README.md:132-133](), [09-advanced-features/README.md:399-502]()

### Beta Features

Extended thinking capabilities may require beta flags depending on the Claude Code version:

```bash
# Enable extended thinking via beta flag
claude --betas interleaved-thinking "analyze this architecture"
```

**Sources:** [10-cli/README.md:246]()

---

## Configuration Reference

### Complete Configuration Structure

```mermaid
graph TD
    A["config.json"] --> B["planning"]
    A --> C["extendedThinking"]
    
    B --> B1["autoEnter: boolean"]
    B --> B2["complexityThreshold: 1-5"]
    B --> B3["requireApproval: boolean"]
    B --> B4["showTimeEstimates: boolean"]
    
    C --> C1["enabled: boolean"]
    C --> C2["showThinkingProcess: boolean"]
    C --> C3["minThinkingTime: seconds"]
    C --> C4["maxThinkingTime: seconds"]
```

**Sources:** [09-advanced-features/README.md:809-974]()

### Configuration File Locations

Planning and Extended Thinking configuration follows the standard Claude Code hierarchy:

| Location | Path | Scope | Priority |
|----------|------|-------|----------|
| **Global** | `~/.claude/config.json` | User-wide settings | Low |
| **Project** | `./.claude/config.json` | Project-specific overrides | Medium |
| **Local** | `./.claude/config.local.json` | Local developer overrides | High |

**Sources:** [09-advanced-features/README.md:803-808]()

### Environment Variables

Override configuration via environment variables:

```bash
# Enable planning mode
export CLAUDE_PLANNING_MODE=true

# Enable extended thinking
export CLAUDE_EXTENDED_THINKING=true

# Set complexity threshold
export CLAUDE_PLANNING_THRESHOLD=4
```

**Sources:** [09-advanced-features/README.md:936-954]()

### Complete Configuration Example

From [09-advanced-features/README.md:839-932]():

```json
{
  "general": {
    "model": "claude-sonnet-4-5",
    "temperature": 0.7,
    "maxTokens": 8000
  },
  
  "planning": {
    "autoEnter": true,
    "complexityThreshold": 3,
    "requireApproval": true,
    "showTimeEstimates": true
  },
  
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true,
    "minThinkingTime": 5,
    "maxThinkingTime": 60
  }
}
```

**Sources:** [09-advanced-features/README.md:809-932]()

---

## Integration with Other Features

### Planning Mode + Checkpoints

Combining planning mode with checkpoints enables safe exploration:

```mermaid
sequenceDiagram
    participant U as User
    participant C as Claude
    participant P as Planning Mode
    participant CP as Checkpoints
    
    U->>C: /plan Refactor auth module
    C->>P: Enter planning phase
    P->>U: Present implementation plan
    U->>P: Approve plan
    P->>CP: Create checkpoint "Before refactor"
    P->>C: Begin implementation
    C->>U: Implementation complete
    
    alt Tests Pass
        U->>CP: Keep changes
    else Tests Fail
        U->>CP: /checkpoint rewind "Before refactor"
        CP->>U: Restored to pre-refactor state
    end
```

**Sources:** [09-advanced-features/README.md:39-154](), [08-checkpoints/README.md:1-481]()

### Extended Thinking + Hooks

Extended thinking can be triggered by hooks for architectural reviews:

```json
{
  "hooks": {
    "PreToolUse:Edit": "~/.claude/hooks/architectural-check.sh"
  }
}
```

The hook could detect significant architectural changes and trigger extended thinking analysis before proceeding.

**Sources:** [09-advanced-features/README.md:159-270](), [09-advanced-features/README.md:890-895]()

### Planning Mode + Background Tasks

Long-running plan executions can leverage background tasks:

```
User: /plan Deploy to production with full testing

Claude: Creating deployment plan...
[Presents plan]

User: Approve and run tests in background

Claude: Starting implementation...
Test suite running in background (task-id: bg-2001)
[Continues with deployment preparation]
```

**Sources:** [09-advanced-features/README.md:272-395]()

---

## Best Practices

### Planning Mode Best Practices

**Do:**
- ✅ Use for tasks involving 3+ files or modules
- ✅ Review plans carefully before approval
- ✅ Request modifications when plan seems suboptimal
- ✅ Create checkpoints before executing complex plans
- ✅ Set appropriate `complexityThreshold` for your workflow

**Don't:**
- ❌ Force planning mode for simple single-file changes
- ❌ Approve plans without understanding the steps
- ❌ Skip the planning phase when automatic activation triggers
- ❌ Set `requireApproval: false` without careful consideration

**Sources:** [09-advanced-features/README.md:1004-1009]()

### Extended Thinking Best Practices

**Do:**
- ✅ Use for architectural and design decisions
- ✅ Use for complex problem-solving requiring trade-off analysis
- ✅ Review the `<extended_thinking>` block to understand rationale
- ✅ Enable `showThinkingProcess` to verify reasoning

**Don't:**
- ❌ Use for simple queries with obvious answers
- ❌ Ignore the thinking block contents
- ❌ Disable extended thinking for critical decisions
- ❌ Set `maxThinkingTime` too low for complex analyses

**Sources:** [09-advanced-features/README.md:1010-1015]()

### Configuration Best Practices

**Recommended settings for different scenarios:**

```json
// Development (frequent complex tasks)
{
  "planning": {
    "autoEnter": true,
    "complexityThreshold": 3,
    "requireApproval": true
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true
  }
}

// Code Review (read-only analysis)
{
  "planning": {
    "autoEnter": true,
    "complexityThreshold": 2,
    "requireApproval": true
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true
  }
}

// Quick Fixes (minimal overhead)
{
  "planning": {
    "autoEnter": false,
    "complexityThreshold": 5
  },
  "extendedThinking": {
    "enabled": false
  }
}
```

**Sources:** [09-advanced-features/README.md:809-974]()

---

## Troubleshooting

### Planning Mode Not Activating

**Symptom:** Complex tasks don't trigger planning mode automatically

**Solutions:**
1. Check `planning.autoEnter` is `true`
2. Verify `complexityThreshold` isn't set too high
3. Explicitly use `/plan` command for critical tasks
4. Review task complexity - may need clearer problem statement

### Extended Thinking Not Showing

**Symptom:** `<extended_thinking>` blocks not visible in output

**Solutions:**
1. Verify `extendedThinking.enabled` is `true`
2. Check `extendedThinking.showThinkingProcess` is `true`
3. Query may not be complex enough to trigger automatic thinking
4. Use `/think` command explicitly

### Plan Approval Bypassed

**Symptom:** Implementation starts without user approval

**Solutions:**
1. Ensure `planning.requireApproval` is `true`
2. Check if running in headless mode (bypasses approval)
3. Verify configuration file is being loaded correctly

**Sources:** [09-advanced-features/README.md:803-974]()

---

## Related Pages

- [Checkpoints & Rewind](#8) - Session state management for safe experimentation
- [Permission Modes & Background Tasks](#8.2) - Control modes and asynchronous execution
- [Headless Mode & Session Management](#8.3) - Non-interactive execution and multi-session workflows
- [CLI Interface](#2.1) - Command-line interface reference
- [Configuration Files & Hierarchy](#11.1) - Configuration system details

---

# Page: Permission Modes & Background Tasks

# Permission Modes & Background Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08-checkpoints/README.md](08-checkpoints/README.md)
- [09-advanced-features/README.md](09-advanced-features/README.md)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



This document covers two advanced control features in Claude Code: **Permission Modes** for controlling what actions Claude can execute, and **Background Tasks** for asynchronous execution of long-running operations. For information about planning and extended thinking capabilities, see [Planning & Extended Thinking](#8.1). For information about headless execution and session management, see [Headless Mode & Session Management](#8.3).

---

## Permission Modes

Permission modes control what tools and actions Claude Code can execute without explicit user approval. They provide fine-grained control over autonomous behavior, enabling safe operation in different contexts such as code review, learning, and production automation.

### Permission Mode Levels

Claude Code supports four primary permission modes:

| Mode | Tool Access | Confirmation Required | Primary Use Case |
|------|-------------|----------------------|------------------|
| `unrestricted` | Full access to all tools | No | Active development, automation |
| `confirm` | All tools available | Yes, before each action | Learning, pair programming |
| `readonly` | Read-only tools only (Read, Grep, Glob) | No | Code review, analysis |
| `custom` | User-defined tool subset | Configurable per tool | Fine-grained control |

Sources: [README.md:405-417](), [09-advanced-features/README.md:397-502]()

### Permission Mode State Diagram

```mermaid
stateDiagram-v2
    [*] --> unrestricted: "Default mode"
    
    unrestricted --> confirm: "/permission confirm"
    unrestricted --> readonly: "/permission readonly"
    unrestricted --> custom: "Load custom config"
    
    confirm --> unrestricted: "/permission unrestricted"
    confirm --> readonly: "/permission readonly"
    confirm --> custom: "Load custom config"
    
    readonly --> unrestricted: "/permission unrestricted"
    readonly --> confirm: "/permission confirm"
    readonly --> custom: "Load custom config"
    
    custom --> unrestricted: "/permission unrestricted"
    custom --> confirm: "/permission confirm"
    custom --> readonly: "/permission readonly"
    
    unrestricted --> [*]: "Session ends"
    confirm --> [*]: "Session ends"
    readonly --> [*]: "Session ends"
    custom --> [*]: "Session ends"
```

Sources: [09-advanced-features/README.md:397-502]()

### CLI Permission Flags

The CLI provides multiple flags for permission control:

| Flag | Type | Description | Example |
|------|------|-------------|---------|
| `--permission-mode` | String | Set initial permission mode | `--permission-mode plan` |
| `--tools` | String | Specify available tools | `--tools "Bash,Edit,Read"` |
| `--allowedTools` | String | Tools that execute without prompting | `--allowedTools "Bash(git log:*)"` |
| `--disallowedTools` | String | Tools removed from context | `--disallowedTools "Bash(rm:*)"` |
| `--dangerously-skip-permissions` | Flag | Skip all permission prompts | `--dangerously-skip-permissions` |
| `--permission-prompt-tool` | String | MCP tool for permission handling | `--permission-prompt-tool mcp_auth` |

Sources: [10-cli/README.md:124-149]()

### Permission Mode Configuration

```mermaid
graph TB
    CLI["CLI Flags<br/>--permission-mode<br/>--tools<br/>--allowedTools"]
    
    CONFIG["Configuration File<br/>~/.claude/config.json<br/>.claude/config.json"]
    
    RUNTIME["Runtime Commands<br/>/permission readonly<br/>/permission confirm<br/>/permission unrestricted"]
    
    PERMISSION_ENGINE["Permission Engine"]
    
    TOOLS["Tool Execution Layer"]
    
    CLI --> PERMISSION_ENGINE
    CONFIG --> PERMISSION_ENGINE
    RUNTIME --> PERMISSION_ENGINE
    
    PERMISSION_ENGINE --> DECISION{"Mode?"}
    
    DECISION -->|"unrestricted"| EXECUTE["Execute directly"]
    DECISION -->|"confirm"| PROMPT["Prompt user"]
    DECISION -->|"readonly"| CHECK["Check if read-only tool"]
    DECISION -->|"custom"| RULES["Apply custom rules"]
    
    EXECUTE --> TOOLS
    PROMPT -->|"Approved"| TOOLS
    PROMPT -->|"Denied"| ABORT["Abort action"]
    CHECK -->|"Read-only"| TOOLS
    CHECK -->|"Write/Exec"| DENY["Deny action"]
    RULES -->|"Allowed"| TOOLS
    RULES -->|"Blocked"| DENY
```

Sources: [09-advanced-features/README.md:420-502](), [10-cli/README.md:124-149]()

### Configuration File Structure

Permission modes can be configured in JSON configuration files:

**Basic configuration:**
```json
{
  "permissions": {
    "mode": "unrestricted"
  }
}
```

**Custom permission configuration:**
```json
{
  "permissions": {
    "mode": "custom",
    "allowed": ["Read", "Grep", "Glob"],
    "blocked": ["Write", "Edit", "Bash"],
    "requireConfirmation": ["Git"]
  }
}
```

**Advanced configuration with tool patterns:**
```json
{
  "permissions": {
    "mode": "unrestricted",
    "requireConfirmationFor": ["Bash:rm", "Git:push --force"],
    "blockedCommands": ["dd", "mkfs", "format"]
  }
}
```

Sources: [09-advanced-features/README.md:466-475](), [09-advanced-features/README.md:813-935]()

### Permission Mode Use Cases

#### Read-Only Mode for Code Review

```bash
# Start in read-only mode
claude --permission-mode plan "review this codebase"

# Or switch to read-only during session
/permission readonly
```

In read-only mode, Claude can only use tools that read data (Read, Grep, Glob) but cannot modify files or execute commands. This is ideal for:
- Security audits
- Code reviews
- Analysis tasks
- Learning unfamiliar codebases

Sources: [10-cli/README.md:136-149](), [09-advanced-features/README.md:450-463]()

#### Confirmation Mode for Learning

```bash
# Start with confirmation required
claude --permission-mode confirm

# During session
/permission confirm
```

Confirmation mode prompts before each action:

```
User: Fix the bug in auth.ts

Claude: I need to modify src/auth.ts to fix the bug.
The change will update the password validation logic.

Approve this change? (yes/no/show)

User: show

Claude: [Shows exact changes]

User: yes

Claude: [Executes the change]
```

Sources: [09-advanced-features/README.md:428-448]()

#### Restricted Tool Access

```bash
# Restrict to safe tools only
claude --tools "Read,Grep,Glob" -p "find all TODO comments"

# Allow specific git commands without prompts
claude --allowedTools "Bash(git status:*)" "Bash(git log:*)"

# Block dangerous operations
claude --disallowedTools "Bash(rm -rf:*)" "Bash(git push --force:*)"
```

Sources: [10-cli/README.md:136-149]()

---

## Background Tasks

Background tasks enable asynchronous execution of long-running operations, allowing you to continue working in your Claude Code session while operations complete in the background.

### Background Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> requested: "User requests long operation"
    
    requested --> starting: "Claude initiates background task"
    starting --> running: "Assigns task ID (e.g., bg-1234)"
    
    running --> completed: "Task finishes successfully"
    running --> failed: "Task encounters error"
    running --> cancelled: "User cancels via /task cancel"
    
    completed --> viewed: "/task show <id>"
    failed --> viewed: "/task show <id>"
    
    viewed --> [*]: "Task cleanup"
    cancelled --> [*]: "Task cleanup"
```

Sources: [09-advanced-features/README.md:272-395]()

### Task Management Commands

Background tasks are managed through `/task` commands:

| Command | Purpose | Example |
|---------|---------|---------|
| `/task list` | Show all active tasks | `/task list` |
| `/task status <id>` | Check task progress | `/task status bg-1234` |
| `/task show <id>` | View task output | `/task show bg-1234` |
| `/task cancel <id>` | Cancel running task | `/task cancel bg-1234` |

Sources: [README.md:393-403](), [09-advanced-features/README.md:287-295]()

### Background Task Architecture

```mermaid
graph TB
    USER["User Request<br/>'Run tests in background'"]
    
    CLAUDE["Claude Code Main Thread"]
    
    TASK_MANAGER["Background Task Manager"]
    
    TASK_1["bg-1234<br/>Test Execution<br/>Status: Running<br/>Progress: 50%"]
    
    TASK_2["bg-1235<br/>Docker Build<br/>Status: Running<br/>Progress: 25%"]
    
    TASK_3["bg-1236<br/>Deployment<br/>Status: Running<br/>Progress: 90%"]
    
    NOTIFY["Notification System"]
    
    USER --> CLAUDE
    CLAUDE --> TASK_MANAGER
    
    TASK_MANAGER --> TASK_1
    TASK_MANAGER --> TASK_2
    TASK_MANAGER --> TASK_3
    
    TASK_1 -->|"Completion event"| NOTIFY
    TASK_2 -->|"Completion event"| NOTIFY
    TASK_3 -->|"Completion event"| NOTIFY
    
    NOTIFY --> USER
```

Sources: [09-advanced-features/README.md:272-395]()

### Task Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant TaskManager
    participant TaskProcess
    
    User->>Claude: "Run the full test suite in background"
    Claude->>TaskManager: initiate_task("run tests")
    TaskManager->>TaskProcess: spawn_process("npm test")
    TaskManager-->>Claude: task_id="bg-1234"
    Claude-->>User: "Started task bg-1234"
    
    User->>Claude: "Meanwhile, let's refactor the auth module"
    Claude->>Claude: continue_working()
    
    loop Monitor task
        TaskProcess->>TaskManager: report_progress(50%)
        TaskManager->>TaskManager: update_status()
    end
    
    TaskProcess->>TaskManager: task_completed(results)
    TaskManager->>Claude: notify_completion("bg-1234", results)
    Claude-->>User: "📢 Task bg-1234 completed<br/>245 passed, 3 failed"
    
    User->>Claude: "/task show bg-1234"
    Claude->>TaskManager: get_task_output("bg-1234")
    TaskManager-->>Claude: task_output
    Claude-->>User: [Display test results]
```

Sources: [09-advanced-features/README.md:299-325]()

### Starting Background Tasks

Tasks are initiated implicitly when Claude detects long-running operations:

```
User: Run the full test suite in the background

Claude: Starting tests in background (task-id: bg-1234)
You can continue working while tests run.

User: Meanwhile, let's refactor the auth module

Claude: [Works on auth module while tests run]

[Later, when tests complete]

Claude: 📢 Background task bg-1234 completed:
✅ 245 tests passed
❌ 3 tests failed
View results: /task show bg-1234
```

Sources: [09-advanced-features/README.md:299-318]()

### Monitoring Task Status

**List all active tasks:**
```
User: /task list

Active background tasks:
1. [bg-1234] Running tests (50% complete, 2min remaining)
2. [bg-1235] Building Docker image (25% complete, 8min remaining)
3. [bg-1236] Deploying to staging (90% complete, 30sec remaining)
```

**Check specific task status:**
```
User: /task status bg-1234

Task bg-1234: Running tests
Status: In progress
Progress: 120/245 tests (49%)
Started: 2025-11-08 10:30:15
Estimated completion: 2025-11-08 10:34:22
```

**View task output:**
```
User: /task show bg-1234

[Shows live output from the test run]
```

**Cancel task:**
```
User: /task cancel bg-1234

Cancelled background task bg-1234
```

Sources: [09-advanced-features/README.md:321-356]()

### Background Task Configuration

Background tasks are configured in the settings file:

```json
{
  "backgroundTasks": {
    "enabled": true,
    "maxConcurrentTasks": 5,
    "notifyOnCompletion": true,
    "autoCleanup": true,
    "logOutput": true
  }
}
```

**Configuration options:**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `enabled` | Boolean | `true` | Enable background task support |
| `maxConcurrentTasks` | Integer | `5` | Maximum number of concurrent tasks |
| `notifyOnCompletion` | Boolean | `true` | Show notification when tasks complete |
| `autoCleanup` | Boolean | `true` | Automatically clean up completed tasks |
| `logOutput` | Boolean | `true` | Save task output to logs |

Sources: [09-advanced-features/README.md:383-395](), [09-advanced-features/README.md:862-869]()

### Common Background Task Operations

**Long-running tests:**
```
User: Run the test suite in background
Claude: Started task bg-5001
```

**Build processes:**
```
User: Build the Docker image in background
Claude: Started task bg-5002
```

**Multiple parallel tasks:**
```
User: Run the build in the background
Claude: Starting build... (task-id: bg-5001)

User: Also run the linter in background
Claude: Starting linter... (task-id: bg-5002)

User: While those run, let's implement the new API endpoint
Claude: [Implements API while build and linter run]

[10 minutes later]
Claude: 📢 Build completed successfully (bg-5001)
📢 Linter found 12 issues (bg-5002)
```

Sources: [09-advanced-features/README.md:358-381](), [README.md:393-403]()

---

## Permission Modes with Background Tasks

Permission modes apply to background tasks, controlling what operations can run asynchronously:

```mermaid
graph TB
    TASK_REQUEST["Background Task Request"]
    
    PERMISSION_CHECK{"Permission<br/>Mode?"}
    
    TASK_REQUEST --> PERMISSION_CHECK
    
    PERMISSION_CHECK -->|"unrestricted"| AUTO_START["Start task<br/>immediately"]
    
    PERMISSION_CHECK -->|"confirm"| USER_APPROVAL["Prompt user:<br/>'Approve background task?'"]
    
    PERMISSION_CHECK -->|"readonly"| BLOCK["Block task<br/>(no execution allowed)"]
    
    PERMISSION_CHECK -->|"custom"| TOOL_CHECK{"Task uses<br/>allowed tools?"}
    
    USER_APPROVAL -->|"Approved"| AUTO_START
    USER_APPROVAL -->|"Denied"| BLOCK
    
    TOOL_CHECK -->|"Yes"| AUTO_START
    TOOL_CHECK -->|"No"| BLOCK
    
    AUTO_START --> TASK_MANAGER["Background Task Manager"]
    
    BLOCK --> USER["Notify user:<br/>'Task blocked by permissions'"]
```

Sources: [09-advanced-features/README.md:397-502](), [09-advanced-features/README.md:272-395]()

### Permission-Restricted Background Tasks

**Example: Read-only mode prevents background execution:**
```bash
claude --permission-mode plan

User: Run tests in background

Claude: I'm in read-only mode and cannot execute commands.
I can analyze the test configuration and suggest what tests should run,
but I cannot execute them in the background.
```

**Example: Confirmation mode requires approval:**
```bash
claude --permission-mode confirm

User: Deploy to staging in background

Claude: I want to start a background task for deployment.
This will execute: deploy.sh staging

Approve background task? (yes/no/show)

User: yes

Claude: Started deployment task bg-7890
```

Sources: [09-advanced-features/README.md:450-463](), [09-advanced-features/README.md:428-448]()

---

## Best Practices

### Permission Mode Best Practices

**✅ Do:**
- Use read-only mode for code review and security audits
- Use confirmation mode when learning or pair programming
- Use unrestricted mode for automation and CI/CD
- Configure custom permission sets for specific workflows
- Document permission requirements in project configuration

**❌ Don't:**
- Stay in restrictive modes unnecessarily during active development
- Use `--dangerously-skip-permissions` in production without safeguards
- Ignore permission prompts without understanding the action
- Mix conflicting permission configurations across config files

Sources: [09-advanced-features/README.md:1022-1027]()

### Background Task Best Practices

**✅ Do:**
- Use background tasks for operations taking > 30 seconds
- Monitor task progress with `/task list` periodically
- Handle task failures gracefully with error checking
- Clean up completed tasks to avoid clutter
- Limit concurrent tasks based on system resources

**❌ Don't:**
- Start too many concurrent background tasks (impacts performance)
- Ignore task completion notifications
- Start background tasks for quick operations (unnecessary overhead)
- Forget to check task status before ending session

Sources: [09-advanced-features/README.md:1016-1021]()

### Combined Usage Examples

**Safe automation with permission control:**
```bash
# Headless CI/CD with restricted permissions
claude --headless \
  --permission-mode plan \
  --tools "Read,Grep,Glob" \
  --task "Analyze code quality and generate report"
```

**Parallel development with controlled execution:**
```bash
# Confirmation required for background tasks
claude --permission-mode confirm

User: Run linter and tests in background
Claude: [Requests approval for both background tasks]
```

**Custom permissions for specific workflows:**
```json
{
  "permissions": {
    "mode": "custom",
    "allowed": ["Read", "Grep", "Glob", "Bash(npm test:*)"],
    "requireConfirmation": ["Bash(npm run deploy:*)"]
  },
  "backgroundTasks": {
    "maxConcurrentTasks": 3
  }
}
```

Sources: [10-cli/README.md:124-149](), [09-advanced-features/README.md:813-935]()

---

## Use Case Matrix

| Scenario | Permission Mode | Background Tasks | Configuration |
|----------|----------------|------------------|---------------|
| **Active Development** | `unrestricted` | Enabled, 5 concurrent | Auto-approve all |
| **Code Review** | `readonly` | Disabled | Read-only tools only |
| **Pair Programming** | `confirm` | Enabled, confirm each | Require approval |
| **CI/CD Pipeline** | `custom` | Enabled, 3 concurrent | Allow tests, block deployments |
| **Security Audit** | `readonly` | Disabled | Read + analysis tools only |
| **Learning Mode** | `confirm` | Enabled, confirm each | Show all actions |
| **Automated Testing** | `unrestricted` | Enabled, 10 concurrent | Skip permissions |

Sources: [README.md:72-90](), [09-advanced-features/README.md:1004-1034]()

---

## Configuration Reference

Complete configuration for permission modes and background tasks:

```json
{
  "permissions": {
    "mode": "unrestricted",
    "requireConfirmationFor": [
      "Bash:rm",
      "Git:push --force"
    ],
    "blockedCommands": [
      "dd",
      "mkfs",
      "format"
    ]
  },
  
  "backgroundTasks": {
    "enabled": true,
    "maxConcurrentTasks": 5,
    "notifyOnCompletion": true,
    "autoCleanup": true,
    "logOutput": true
  }
}
```

Sources: [09-advanced-features/README.md:813-935]()

---

## Related Concepts

- **[Planning & Extended Thinking](#8.1)** - Complex task decomposition and deep reasoning
- **[Headless Mode & Session Management](#8.3)** - Non-interactive execution and multi-session workflows
- **[CLI Reference](#2.1)** - Complete CLI flag reference
- **[Hooks System](#6.2)** - Event-driven automation with permission integration
- **[Checkpoints](#3.2)** - Session state management

Sources: [README.md:26-28](), [09-advanced-features/README.md:1-20]()

---

# Page: Headless Mode & Session Management

# Headless Mode & Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [08-checkpoints/README.md](08-checkpoints/README.md)
- [09-advanced-features/README.md](09-advanced-features/README.md)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [scripts/README.md](scripts/README.md)

</details>



This document covers running Claude Code non-interactively for automation scenarios (headless mode) and managing multiple conversation sessions. Headless mode enables Claude Code to execute in CI/CD pipelines, scripts, and batch processes without user interaction. Session management allows parallel work streams by creating, switching between, and persisting multiple conversation contexts.

For interactive CLI usage and flags, see [CLI Interface](#2.1). For CI/CD pipeline examples, see [CI/CD Pipeline](#9.2). For other advanced features like planning mode and background tasks, see [Planning & Extended Thinking](#8.1) and [Permission Modes & Background Tasks](#8.2).

---

## Headless Mode Overview

Headless mode runs Claude Code without interactive input, making it suitable for automated environments where no human is present to respond to prompts. The primary use cases are:

- **CI/CD Integration**: Automated code review, testing, and deployment
- **Batch Processing**: Processing multiple files or tasks sequentially
- **Scheduled Tasks**: Cron jobs and scheduled automation
- **Script Automation**: Shell scripts that invoke Claude Code

Sources: [README.md:419-424](), [09-advanced-features/README.md:505-514]()

---

## Headless Mode Execution

### CLI Invocation

**Basic headless execution:**

```bash
# Execute specific task
claude-code --headless --task "Run all tests"

# Execute from script file
claude-code --headless --script ./deploy.claude

# Read task from stdin
echo "Analyze code quality" | claude-code --headless
```

**Print mode (alternative headless approach):**

```bash
# Non-interactive query with output
claude -p "review this code"

# Process piped content
cat error.log | claude -p "explain this error"
```

Sources: [09-advanced-features/README.md:517-542](), [10-cli/README.md:27-36](), [10-cli/README.md:66-76]()

### Execution Flow Diagram

```mermaid
graph TB
    Input["CI/CD Pipeline<br/>or Script"] -->|"--headless --task"| CLI["claude-code CLI"]
    StdinInput["stdin/pipe"] -->|"task description"| CLI
    ScriptFile["task.claude"] -->|"--script"| CLI
    
    CLI --> Parser["Task Parser"]
    Parser --> Context["Load Context<br/>CLAUDE.md, Skills"]
    Context --> Agent["Main Agent"]
    
    Agent --> Tools["Tool Execution<br/>Read, Write, Bash"]
    Tools --> Output["Output Generator"]
    
    Output --> TextOut["text output"]
    Output --> JsonOut["--output-format json"]
    Output --> StreamOut["--output-format stream-json"]
    
    TextOut --> Result["stdout/file"]
    JsonOut --> Result
    StreamOut --> Result
    
    Agent --> Error["Error Handler"]
    Error -->|"--exit-on-error"| ExitCode["Exit Code 1"]
    Error -->|"continue"| Result
```

Sources: [10-cli/README.md:11-22](), [09-advanced-features/README.md:517-542]()

### Key CLI Flags for Headless Mode

| Flag | Description | Example |
|------|-------------|---------|
| `--headless` | Run without interactive input | `claude-code --headless --task "..."` |
| `-p, --print` | Print mode (non-interactive) | `claude -p "query"` |
| `--task` | Specify task inline | `--task "Run tests"` |
| `--script` | Execute from file | `--script ./tasks/deploy.claude` |
| `--output-format` | Output format (text/json/stream-json) | `--output-format json` |
| `--max-turns` | Limit agentic turns | `--max-turns 3` |
| `--exit-on-error` | Exit on first error | `--exit-on-error` |
| `--permission-mode` | Set permission level | `--permission-mode plan` |
| `--dangerously-skip-permissions` | Skip all prompts | `--dangerously-skip-permissions` |

Sources: [10-cli/README.md:40-46](), [10-cli/README.md:152-159](), [10-cli/README.md:236-247](), [09-advanced-features/README.md:604-613]()

### Output Formats

**Text output (default):**
```bash
claude -p "list all functions"
# Plain text response to stdout
```

**JSON output:**
```bash
claude -p --output-format json "find security issues"
# Structured JSON for programmatic processing
```

**Stream JSON output:**
```bash
claude -p --output-format stream-json --include-partial-messages "generate report"
# Newline-delimited JSON events for real-time processing
```

Sources: [10-cli/README.md:152-176](), [10-cli/README.md:486-505]()

---

## CI/CD Integration Patterns

### GitHub Actions Integration

```yaml
# .github/workflows/code-review.yml
name: AI Code Review

on: [pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Install Claude Code
        run: npm install -g @anthropic-ai/claude-code
      
      - name: Run Code Review
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: |
          claude -p --output-format json \
            --max-turns 1 \
            --permission-mode plan \
            "Review the changes in this PR for security vulnerabilities, 
             performance issues, and code quality. Output as JSON with 
             'issues' array" > review.json
      
      - name: Post Review Comment
        uses: actions/github-script@v7
        with:
          script: |
            const fs = require('fs');
            const review = JSON.parse(fs.readFileSync('review.json', 'utf8'));
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: review.summary
            });
```

Sources: [09-advanced-features/README.md:544-580](), [10-cli/README.md:308-343]()

### CI/CD Integration Architecture

```mermaid
graph TB
    Trigger["Git Event<br/>push/PR/tag"] --> GH["GitHub Actions<br/>.github/workflows/"]
    
    GH --> Install["Install claude-code<br/>npm install -g"]
    Install --> Setup["Setup Environment<br/>ANTHROPIC_API_KEY"]
    
    Setup --> Review["claude -p --output-format json<br/>--max-turns 1<br/>--permission-mode plan"]
    
    Review --> ReadFiles["Read Tool<br/>read changed files"]
    ReadFiles --> Analysis["Analysis<br/>security, quality, tests"]
    Analysis --> JsonOut["JSON Output<br/>review.json"]
    
    JsonOut --> Process["Process Results<br/>jq, github-script"]
    Process --> Comment["Post Comment<br/>to PR"]
    Process --> Status["Set Status<br/>pass/fail"]
    
    Review --> Errors["Error Handling"]
    Errors -->|"exit code 1"| FailJob["Fail Job"]
    Errors -->|"exit code 0"| PassJob["Pass Job"]
```

Sources: [09-advanced-features/README.md:544-580](), [10-cli/README.md:308-343](), [.github/workflows/ci.yml:1-112]()

### Batch Processing Example

```bash
#!/bin/bash
# Process multiple files in headless mode

for file in src/*.ts; do
  echo "Processing $file..."
  
  claude -p --output-format json \
    --max-turns 2 \
    "Analyze this file for code quality issues: $(cat $file)" \
    > "reports/$(basename $file).json"
  
  if [ $? -ne 0 ]; then
    echo "Failed to process $file"
    exit 1
  fi
done

echo "All files processed successfully"
```

Sources: [10-cli/README.md:447-464]()

### Task Script Files

Create reusable task scripts for complex workflows:

**deploy.claude:**
```
# Automated deployment script

1. Run full test suite
2. If tests pass, build production bundle
3. Run security scan
4. If scan passes, deploy to staging
5. Run smoke tests on staging
6. If smoke tests pass, deploy to production
7. Send notification to team
```

**Execute the script:**
```bash
claude-code --headless --script deploy.claude
```

Sources: [09-advanced-features/README.md:583-600]()

### Headless Configuration

```json
{
  "headless": {
    "exitOnError": true,
    "verbose": true,
    "timeout": 3600,
    "logFile": "./claude-headless.log"
  }
}
```

Configuration options:
- `exitOnError`: Exit on first error (default: true)
- `verbose`: Detailed logging (default: false)
- `timeout`: Maximum execution time in seconds
- `logFile`: Path to log file for headless execution

Sources: [09-advanced-features/README.md:604-613]()

---

## Session Management

Sessions represent isolated conversation contexts with Claude Code. Each session maintains its own:
- Message history
- File modification state
- Tool usage history
- Loaded context (CLAUDE.md, skills)

Sessions enable parallel workflows where different tasks don't interfere with each other.

Sources: [09-advanced-features/README.md:617-619]()

### Session Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/session list` | Show all active sessions | `/session list` |
| `/session new "name"` | Create new session | `/session new "Feature: auth"` |
| `/session switch "name"` | Switch to session | `/session switch "Bug-123"` |
| `/session save` | Save current state | `/session save` |
| `/session save "checkpoint"` | Save with name | `/session save "Before refactor"` |
| `/session load "name"` | Load saved session | `/session load "Before refactor"` |

Sources: [README.md:429-436](), [09-advanced-features/README.md:621-628]()

### Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> NewSession: "claude or claude 'query'"
    NewSession --> Active: "session created"
    
    Active --> Saved: "/session save"
    Saved --> Active: "continue working"
    
    Active --> Switched: "/session switch"
    Switched --> Suspended: "context saved"
    Suspended --> Active: "/session switch back"
    
    Active --> Resumed: "claude -c"
    Resumed --> Active: "load last session"
    
    Active --> Forked: "claude -r --fork-session"
    Forked --> NewBranch: "new session with<br/>copied context"
    
    Active --> [*]: "exit/timeout"
    Saved --> [*]: "explicit delete"
```

Sources: [09-advanced-features/README.md:631-669](), [10-cli/README.md:214-234]()

### Session Management Examples

**List active sessions:**
```bash
# In Claude Code interactive mode
User: /session list

Active sessions:
1. [session-abc123] Main development (started 2h ago)
2. [session-def456] Bug investigation (started 30m ago)
3. [session-ghi789] Refactoring (started 5m ago)
```

**Create and switch sessions:**
```bash
# Create new session
User: /session new "Feature: User profiles"
Created new session: session-jkl012

# Switch between sessions
User: /session switch session-def456
Switched to session "Bug investigation"
```

**Save and load checkpoints:**
```bash
# Save current state
User: /session save "Before major refactor"
Session saved as checkpoint

# Later, load that state
User: /session load "Before major refactor"
Loaded session from checkpoint
```

Sources: [09-advanced-features/README.md:631-669]()

### CLI Session Management

**Resume last session:**
```bash
# Continue most recent conversation
claude -c

# Continue in print mode
claude -c -p "check for type errors"
```

**Resume specific session:**
```bash
# Resume by session ID or name
claude -r "auth-refactor" "finish this PR"

# Resume with session ID (UUID)
claude -r session-abc123 "continue implementation"
```

**Fork session:**
```bash
# Create new session with copied context
claude --resume feature-auth --fork-session "try alternative approach"
```

**Specify session ID:**
```bash
# Use explicit session ID
claude --session-id "550e8400-e29b-41d4-a716-446655440000" "continue work"
```

Sources: [10-cli/README.md:27-36](), [10-cli/README.md:214-234](), [10-cli/README.md:399-411]()

### Session Persistence Architecture

```mermaid
graph TB
    Session["Active Session<br/>session-abc123"] --> Memory["In-Memory State"]
    
    Memory --> Messages["Message History<br/>user/assistant turns"]
    Memory --> Files["File State<br/>modifications, tool usage"]
    Memory --> Context["Context<br/>CLAUDE.md, loaded skills"]
    
    Session --> AutoSave["Auto-Save Trigger"]
    AutoSave -->|"every 300s"| Persist["Persistence Layer"]
    
    Session --> Manual["Manual Save<br/>/session save"]
    Manual --> Persist
    
    Persist --> Storage["Session Storage<br/>~/.claude/sessions/"]
    
    Storage --> SessionFiles["session-abc123.json<br/>messages + metadata"]
    Storage --> CheckpointFiles["checkpoint-xyz.json<br/>named snapshots"]
    
    Resume["claude -r session-abc123"] --> Load["Load from Storage"]
    Load --> SessionFiles
    Load --> Restore["Restore Session State"]
    Restore --> NewSession["Resumed Session"]
```

Sources: [09-advanced-features/README.md:671-697]()

### Session Configuration

```json
{
  "sessions": {
    "autoSave": true,
    "autoSaveInterval": 300,
    "maxSessions": 10,
    "persistHistory": true
  }
}
```

Configuration options:
- `autoSave`: Automatically save sessions (default: true)
- `autoSaveInterval`: Seconds between auto-saves (default: 300)
- `maxSessions`: Maximum concurrent sessions to keep (default: 10)
- `persistHistory`: Save full message history (default: true)

Sources: [09-advanced-features/README.md:687-697]()

### Multi-Session Workflow Example

```bash
# Start feature development session
claude -r "feature-auth" "let's implement user authentication"

# Later, switch to bug fix
claude -r "bugfix-login" "investigate login timeout issue"

# Fork session to try different approach
claude --resume feature-auth --fork-session "try OAuth instead of JWT"

# Resume original feature session
claude -r "feature-auth" "continue with JWT implementation"
```

Sources: [10-cli/README.md:399-411]()

---

## Integration: Headless + Sessions

Headless mode and session management can be combined for sophisticated automation patterns.

### Persistent CI/CD Sessions

```bash
# Start or resume PR review session
claude -p --resume "pr-${PR_NUMBER}" \
  --fork-session \
  "Review PR #${PR_NUMBER} changes"

# Each PR gets its own session that persists across commits
```

### Multi-Stage Pipeline with Sessions

```mermaid
graph LR
    PR["Pull Request"] --> Stage1["Stage 1: Analysis<br/>claude -p -r pr-123"]
    Stage1 --> Save1["Save session state"]
    
    Save1 --> Stage2["Stage 2: Tests<br/>claude -c -p"]
    Stage2 --> Save2["Save session state"]
    
    Save2 --> Stage3["Stage 3: Deploy<br/>claude -c -p"]
    Stage3 --> Final["Final Report<br/>session history"]
```

Sources: [10-cli/README.md:399-411](), [10-cli/README.md:308-343]()

### Session-Based Batch Processing

```bash
#!/bin/bash
# Process multiple files with session continuity

# Create session for batch job
SESSION_ID="batch-$(date +%s)"

for file in src/*.py; do
  echo "Processing $file..."
  
  # Each file processed in same session maintains context
  claude -p --resume "$SESSION_ID" \
    --output-format json \
    "Review this file: $(cat $file)" \
    >> "batch-results.json"
done

# Session maintains context across all files
# Can reference earlier files in later reviews
```

Sources: [10-cli/README.md:447-464]()

---

## Permission Control in Headless Mode

When running headless, permission controls prevent blocking on user prompts.

### Permission Modes

| Mode | Behavior | Use Case |
|------|----------|----------|
| `plan` | Read-only analysis | Code review, audits |
| `unrestricted` | Full access without prompts | Trusted automation |
| Custom | Allowed/blocked tools | Fine-grained control |

**Read-only mode (safe for CI/CD):**
```bash
claude -p --permission-mode plan \
  "Review codebase for security issues"
```

**Unrestricted mode (full automation):**
```bash
claude -p --dangerously-skip-permissions \
  --max-turns 5 \
  "Deploy to staging"
```

**Custom permissions:**
```bash
claude -p \
  --tools "Read,Grep,Glob" \
  --disallowedTools "Bash(rm:*)" "Bash(curl:*)" \
  "Scan for hardcoded credentials"
```

Sources: [10-cli/README.md:126-149](), [10-cli/README.md:470-484]()

---

## Best Practices

### Headless Mode

**✅ Do:**
- Set `--max-turns` to limit autonomous actions
- Use `--output-format json` for programmatic processing
- Configure `--permission-mode plan` for read-only operations
- Set appropriate `--timeout` values
- Use `--exit-on-error` in CI/CD for fail-fast behavior
- Log to files with `--log-file` for debugging

**❌ Don't:**
- Run unrestricted in CI/CD without review
- Use blocking operations without timeout
- Ignore exit codes in scripts
- Skip error handling
- Use interactive features in headless scripts

Sources: [09-advanced-features/README.md:1004-1026](), [10-cli/README.md:543-589]()

### Session Management

**✅ Do:**
- Use descriptive session names: `feature-auth`, `bugfix-123`
- Create separate sessions for different tasks
- Save important states with `/session save`
- Clean up old sessions periodically
- Use `--fork-session` for experimentation
- Leverage session continuity in batch jobs

**❌ Don't:**
- Mix unrelated work in one session
- Keep too many active sessions (>10)
- Use generic names: `session1`, `test`, `temp`
- Forget to save before risky operations
- Rely on sessions for permanent storage (use git)

Sources: [09-advanced-features/README.md:1027-1033]()

### CI/CD Integration

**✅ Do:**
- Use JSON output for parsing results
- Limit turns with `--max-turns`
- Set read-only mode for reviews
- Handle errors gracefully
- Cache session data between runs
- Use environment variables for API keys

**❌ Don't:**
- Hardcode sensitive data in workflows
- Run unlimited autonomous loops
- Skip exit code checking
- Use interactive prompts
- Ignore rate limits

Sources: [10-cli/README.md:308-343](), [.github/workflows/ci.yml:1-112]()

---

## Configuration Reference

### Complete Configuration Example

```json
{
  "headless": {
    "exitOnError": true,
    "verbose": true,
    "timeout": 3600,
    "logFile": "./logs/claude-headless.log"
  },
  "sessions": {
    "autoSave": true,
    "autoSaveInterval": 300,
    "maxSessions": 10,
    "persistHistory": true
  },
  "permissions": {
    "mode": "plan",
    "requireConfirmationFor": [],
    "blockedCommands": ["rm -rf", "git push --force"]
  },
  "ci": {
    "maxTurns": 3,
    "outputFormat": "json",
    "failFast": true
  }
}
```

### Environment Variables

```bash
# API Configuration
export ANTHROPIC_API_KEY=sk-ant-...

# Model Selection
export CLAUDE_MODEL=claude-sonnet-4-5

# Feature Toggles
export CLAUDE_PERMISSION_MODE=plan
export CLAUDE_LOG_LEVEL=info

# Session Settings
export CLAUDE_SESSION_AUTO_SAVE=true
export CLAUDE_MAX_SESSIONS=10
```

Sources: [09-advanced-features/README.md:802-974]()

---

## Troubleshooting

### Headless Execution Fails

**Problem:** Script exits with error in headless mode

**Solutions:**
- Check exit code: `echo $?`
- Enable verbose logging: `--verbose`
- Review log file if configured
- Verify API key is set: `echo $ANTHROPIC_API_KEY`
- Check timeout settings: `--timeout 60`

### Session Not Found

**Problem:** Cannot resume session with `-r`

**Solutions:**
- List available sessions: `/session list`
- Check session storage: `~/.claude/sessions/`
- Sessions may expire after inactivity
- Use `-c` to continue most recent session
- Verify session ID spelling/format

### Permission Denied in Headless

**Problem:** Operation blocked waiting for confirmation

**Solutions:**
- Set `--permission-mode unrestricted` (with caution)
- Use `--dangerously-skip-permissions` for automation
- Configure `--allowedTools` for specific operations
- Review permission configuration

### JSON Output Malformed

**Problem:** Cannot parse JSON output

**Solutions:**
- Use `--output-format json` (not just prompt for JSON)
- Add `--json-schema` to enforce structure
- Check for errors in stderr
- Verify command completed successfully

Sources: [10-cli/README.md:543-589]()

---

## Related Documentation

- [CLI Interface](#2.1) - Complete CLI reference with all flags and options
- [Permission Modes & Background Tasks](#8.2) - Permission control details
- [Checkpoints & Rewind](#3.2) - Session snapshots and recovery
- [CI/CD Pipeline](#9.2) - GitHub Actions workflows and automation
- [Hooks System](#6.2) - Event-driven automation integration

Sources: [README.md:463-496](), [09-advanced-features/README.md:1036-1051]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [scripts/README.md](scripts/README.md)

</details>



## Purpose and Scope

This document describes the development infrastructure that supports the Claude How-To repository, including version control configuration, quality assurance systems, continuous integration pipelines, and the EPUB build system. This infrastructure ensures code quality, automates documentation generation, and provides a consistent development experience.

For information about using Claude Code features in your own projects, see [Getting Started](#2). For details on creating and managing Claude Code plugins and extensions, see [Configuration & Extension](#11).

---

## Development Environment Overview

The repository uses modern Python tooling and GitHub Actions for automation. The development environment supports macOS, Linux, and CI environments.

**Development Environment Topology**

```mermaid
graph TB
    DEV["Developer Workstation"]
    
    subgraph "Local Tools"
        UV["uv<br/>Package Manager"]
        VENV[".venv/<br/>Virtual Environment"]
        PRECOMMIT[".pre-commit-config.yaml<br/>Local Quality Gates"]
    end
    
    subgraph "Quality Tools"
        RUFF["Ruff<br/>Linter & Formatter"]
        BANDIT["Bandit<br/>Security Scanner"]
        PYTEST["pytest<br/>Test Runner"]
    end
    
    subgraph "Configuration"
        PYPROJECT["pyproject.toml<br/>Tool Configuration"]
        REQDEV["requirements-dev.txt"]
        REQ["requirements.txt"]
    end
    
    subgraph "Version Control"
        GITIGNORE[".gitignore<br/>Exclusion Rules"]
        GIT["Git Repository"]
    end
    
    subgraph "CI/CD"
        WORKFLOW[".github/workflows/ci.yml<br/>Pipeline Definition"]
        ACTIONS["GitHub Actions"]
    end
    
    DEV --> UV
    UV --> VENV
    UV --> PRECOMMIT
    
    PRECOMMIT --> RUFF
    PRECOMMIT --> BANDIT
    PRECOMMIT --> PYTEST
    
    PYPROJECT --> RUFF
    PYPROJECT --> BANDIT
    PYPROJECT --> PYTEST
    
    REQDEV --> REQ
    UV --> REQDEV
    
    DEV --> GITIGNORE
    GITIGNORE --> GIT
    
    GIT --> WORKFLOW
    WORKFLOW --> ACTIONS
    ACTIONS --> RUFF
    ACTIONS --> BANDIT
    ACTIONS --> PYTEST
```

**Sources:** [.gitignore:1-68](), [.pre-commit-config.yaml:1-55](), [.github/workflows/ci.yml:1-112](), [pyproject.toml:1-101]()

---

## Version Control Configuration

The `.gitignore` file defines exclusion patterns to keep the repository clean and prevent accidental commits of generated files, credentials, and development artifacts.

### Exclusion Categories

| Category | Patterns | Purpose |
|----------|----------|---------|
| **macOS Artifacts** | `.DS_Store`, `.AppleDouble`, `._*`, `.Spotlight-V100` | Operating system metadata files |
| **IDE Files** | `.vscode/`, `.idea/`, `*.swp`, `*.swo` | Editor-specific configurations |
| **Logs** | `*.log`, `npm-debug.log*`, `yarn-debug.log*` | Runtime logs and debug output |
| **Environment** | `.env`, `.env.local`, `.env.*.local` | Sensitive credentials and local config |
| **Temporary** | `*.tmp`, `*.temp`, `.claude/`, `blog-posts/` | Scratch files and working directories |
| **Build Artifacts** | `/*.epub`, `__pycache__/`, `*.py[cod]`, `dist/`, `build/` | Generated files from builds |
| **Python Cache** | `.pytest_cache/`, `.mypy_cache/`, `*.egg-info/` | Python tooling cache directories |
| **Virtual Env** | `.venv/` | Python virtual environment |

### Key Patterns

The root-level EPUB exclusion pattern `/*.epub` allows EPUB files in subdirectories while excluding them from the repository root, where the build system generates `claude-howto-guide.epub`.

**Sources:** [.gitignore:1-68]()

---

## Quality Gates & Pre-commit Hooks

The repository uses `pre-commit` to enforce quality standards before code enters version control. Hooks run automatically on `git commit` and can be executed manually with `pre-commit run --all-files`.

**Pre-commit Hook Architecture**

```mermaid
graph LR
    COMMIT["git commit"]
    
    subgraph "Pre-commit Framework"
        HOOK[".pre-commit-config.yaml"]
    end
    
    subgraph "Quality Checks"
        RUFF_LINT["ruff<br/>Linting"]
        RUFF_FMT["ruff-format<br/>Code Formatting"]
        BANDIT_SEC["bandit<br/>Security Scan"]
        CHECK_YAML["check-yaml"]
        CHECK_TOML["check-toml"]
        FIX_EOF["end-of-file-fixer"]
        FIX_WS["trailing-whitespace"]
        CHECK_LARGE["check-added-large-files"]
        CHECK_MERGE["check-merge-conflict"]
    end
    
    PASS["✓ Commit Allowed"]
    FAIL["✗ Commit Blocked"]
    
    COMMIT --> HOOK
    HOOK --> RUFF_LINT
    HOOK --> RUFF_FMT
    HOOK --> BANDIT_SEC
    HOOK --> CHECK_YAML
    HOOK --> CHECK_TOML
    HOOK --> FIX_EOF
    HOOK --> FIX_WS
    HOOK --> CHECK_LARGE
    HOOK --> CHECK_MERGE
    
    RUFF_LINT --> PASS
    RUFF_FMT --> PASS
    BANDIT_SEC --> PASS
    CHECK_YAML --> PASS
    CHECK_TOML --> PASS
    FIX_EOF --> PASS
    FIX_WS --> PASS
    CHECK_LARGE --> PASS
    CHECK_MERGE --> PASS
    
    RUFF_LINT --> FAIL
    RUFF_FMT --> FAIL
    BANDIT_SEC --> FAIL
    CHECK_YAML --> FAIL
    CHECK_TOML --> FAIL
    CHECK_LARGE --> FAIL
    CHECK_MERGE --> FAIL
```

**Sources:** [.pre-commit-config.yaml:1-55]()

### Hook Configuration

The pre-commit configuration defines three categories of hooks:

#### 1. Ruff Hooks (Code Quality)

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.2
    hooks:
      - id: ruff
        args: [--fix, --exit-non-zero-on-fix]
        files: ^scripts/
      - id: ruff-format
        files: ^scripts/
```

**Configuration:** [.pre-commit-config.yaml:9-23]()

- **ruff-lint**: Applies linting rules with auto-fix enabled, fails if issues remain
- **ruff-format**: Enforces consistent code formatting (replaces Black)
- **Scope**: Only applies to `scripts/` directory

#### 2. Bandit Hook (Security)

```yaml
  - repo: https://github.com/PyCQA/bandit
    rev: 1.7.10
    hooks:
      - id: bandit
        args: [-c, pyproject.toml]
        files: ^scripts/
        exclude: ^scripts/tests/
```

**Configuration:** [.pre-commit-config.yaml:25-35]()

- Scans Python code for security vulnerabilities
- Configured via `pyproject.toml` `[tool.bandit]` section
- Excludes test files where assertions may trigger false positives

#### 3. Standard Hooks (File Validation)

```yaml
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: check-yaml
        args: [--allow-multiple-documents]
      - id: check-toml
      - id: end-of-file-fixer
      - id: trailing-whitespace
      - id: check-added-large-files
        args: [--maxkb=1000]
      - id: check-merge-conflict
```

**Configuration:** [.pre-commit-config.yaml:37-54]()

- Validates YAML/TOML syntax
- Fixes common formatting issues (EOF, whitespace)
- Prevents accidental large file commits (>1MB threshold)
- Detects unresolved merge conflicts

**Sources:** [.pre-commit-config.yaml:1-55]()

---

## CI/CD Pipeline Architecture

The GitHub Actions CI pipeline runs on every push to `main` and on pull requests, providing automated quality checks and build validation.

**CI Pipeline Job Flow**

```mermaid
graph TB
    TRIGGER["Push to main<br/>or Pull Request"]
    
    subgraph "Parallel Quality Gates"
        LINT["lint<br/>Ruff Format & Lint"]
        SECURITY["security<br/>Bandit Scan"]
        TEST["test<br/>pytest Execution"]
    end
    
    BUILD["build<br/>EPUB Generation"]
    ARTIFACT["Upload Artifact<br/>claude-howto-guide.epub"]
    
    TRIGGER --> LINT
    TRIGGER --> SECURITY
    TRIGGER --> TEST
    
    LINT --> BUILD
    SECURITY --> BUILD
    TEST --> BUILD
    
    BUILD --> ARTIFACT
    
    subgraph "Concurrency Control"
        CANCEL["Cancel in-progress<br/>runs for same branch"]
    end
    
    TRIGGER --> CANCEL
```

**Sources:** [.github/workflows/ci.yml:1-112]()

### Pipeline Configuration

The workflow defines concurrency control to optimize resource usage:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

**Configuration:** [.github/workflows/ci.yml:10-12]()

This cancels in-progress runs when new commits are pushed to the same branch, preventing redundant builds.

### Job Definitions

#### lint Job

```yaml
jobs:
  lint:
    name: Lint & Format
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
      - run: uv python install 3.11
      - run: |
          uv venv
          uv pip install ruff
      - run: uv run ruff format --check scripts/
      - run: uv run ruff check scripts/
```

**Configuration:** [.github/workflows/ci.yml:15-37]()

- Installs `uv` package manager
- Creates virtual environment and installs Ruff
- Runs format check (fails if code is not formatted)
- Runs lint check (fails on linting errors)

#### security Job

```yaml
  security:
    name: Security Scan
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
      - run: uv python install 3.11
      - run: |
          uv venv
          uv pip install "bandit[toml]"
      - run: uv run bandit -c pyproject.toml -r scripts/ --exclude scripts/tests/
```

**Configuration:** [.github/workflows/ci.yml:39-58]()

- Installs Bandit with TOML support
- Scans `scripts/` directory recursively
- Uses configuration from `pyproject.toml`
- Excludes test files

#### test Job

```yaml
  test:
    name: Tests
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
      - run: uv python install 3.11
      - run: |
          uv venv
          uv pip install -r requirements.txt
          uv pip install pytest pytest-asyncio
      - run: uv run pytest scripts/tests/ -v --tb=short
```

**Configuration:** [.github/workflows/ci.yml:60-80]()

- Installs core dependencies from `requirements.txt`
- Installs pytest and pytest-asyncio
- Runs tests with verbose output and short tracebacks

#### build Job

```yaml
  build:
    name: Build EPUB
    runs-on: ubuntu-latest
    needs: [lint, security, test]
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
      - run: uv run scripts/build_epub.py
      - run: |
          if [ -f claude-howto-guide.epub ]; then
            echo "EPUB built successfully"
            ls -lh claude-howto-guide.epub
          else
            echo "EPUB file not found!"
            exit 1
          fi
      - uses: actions/upload-artifact@v4
        with:
          name: claude-howto-guide-epub
          path: claude-howto-guide.epub
          retention-days: 7
```

**Configuration:** [.github/workflows/ci.yml:82-111]()

- **Dependency**: Only runs after `lint`, `security`, and `test` jobs pass
- Executes `build_epub.py` using `uv run` (handles dependencies automatically)
- Verifies EPUB file was created
- Uploads artifact with 7-day retention

**Sources:** [.github/workflows/ci.yml:1-112]()

---

## Tool Configuration

All development tools are configured via `pyproject.toml`, providing a single source of truth for quality standards.

### Ruff Configuration

**Ruff Linting Rules**

```mermaid
graph TB
    RUFF["pyproject.toml<br/>[tool.ruff]"]
    
    subgraph "Enabled Rule Sets"
        E["E - pycodestyle errors"]
        W["W - pycodestyle warnings"]
        F["F - Pyflakes"]
        I["I - isort (imports)"]
        B["B - flake8-bugbear"]
        C4["C4 - comprehensions"]
        UP["UP - pyupgrade"]
        SIM["SIM - simplify"]
        TCH["TCH - type-checking"]
        RUF["RUF - Ruff-specific"]
        PTH["PTH - use-pathlib"]
        PL["PL - Pylint"]
        PERF["PERF - Perflint"]
    end
    
    subgraph "Ignored Rules"
        E501["E501 - Line too long"]
        PLR0913["PLR0913 - Too many args"]
        PLR2004["PLR2004 - Magic values"]
        PLR0915["PLR0915 - Too many stmts"]
    end
    
    RUFF --> E
    RUFF --> W
    RUFF --> F
    RUFF --> I
    RUFF --> B
    RUFF --> C4
    RUFF --> UP
    RUFF --> SIM
    RUFF --> TCH
    RUFF --> RUF
    RUFF --> PTH
    RUFF --> PL
    RUFF --> PERF
    
    RUFF -.-> E501
    RUFF -.-> PLR0913
    RUFF -.-> PLR2004
    RUFF -.-> PLR0915
```

**Sources:** [pyproject.toml:38-93]()

Key settings:

```toml
[tool.ruff]
target-version = "py310"
line-length = 88
include = ["scripts/**/*.py"]

[tool.ruff.lint]
select = ["E", "W", "F", "I", "B", "C4", "UP", "SIM", "TCH", "RUF", "PTH", "PL", "PERF"]
ignore = ["E501", "PLR0913", "PLR2004", "PLR0915"]
fixable = ["ALL"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
docstring-code-format = true
```

**Configuration:** [pyproject.toml:38-93]()

- **Target**: Python 3.10+
- **Line Length**: 88 characters (Black-compatible)
- **Scope**: Only `scripts/` directory
- **Auto-fix**: All rules can be auto-fixed where possible

### Bandit Configuration

```toml
[tool.bandit]
targets = ["scripts"]
exclude_dirs = ["scripts/tests", ".venv", "__pycache__"]
skips = ["B101", "B113"]
```

**Configuration:** [pyproject.toml:97-100]()

- **B101**: Skipped (assert statement usage in tests)
- **B113**: Skipped (httpx timeout false positive - timeout is configured)

### pytest Configuration

```toml
[tool.pytest.ini_options]
testpaths = ["scripts/tests"]
asyncio_mode = "auto"
asyncio_default_fixture_loop_scope = "function"
python_files = ["test_*.py"]
python_functions = ["test_*"]
addopts = "-v"
```

**Configuration:** [pyproject.toml:23-29]()

- Automatic async test detection
- Function-scoped event loops
- Verbose output by default

**Sources:** [pyproject.toml:1-101]()

---

## Dependency Management

The repository uses a two-tier dependency structure:

### Core Dependencies

**requirements.txt** defines runtime dependencies for the EPUB build system:

| Package | Purpose |
|---------|---------|
| `ebooklib` | EPUB file generation and manipulation |
| `markdown` | Markdown to HTML conversion |
| `beautifulsoup4` | HTML parsing and modification |
| `httpx` | Async HTTP client for Mermaid rendering |
| `pillow` | Cover image generation |
| `tenacity` | Retry logic for API calls |

**Sources:** [requirements.txt:1-7]()

### Development Dependencies

**requirements-dev.txt** extends core dependencies with development tools:

```
-r requirements.txt

# Testing
pytest>=7.0
pytest-asyncio>=0.21

# Code Quality
pre-commit>=3.6.0
ruff>=0.8.0
bandit[toml]>=1.7.7
```

**Sources:** [requirements-dev.txt:1-12]()

**Package Manager Integration**

```mermaid
graph LR
    UV["uv<br/>Package Manager"]
    
    subgraph "Dependency Files"
        PYPROJECT["pyproject.toml<br/>Project Metadata"]
        REQ["requirements.txt<br/>Core Dependencies"]
        REQDEV["requirements-dev.txt<br/>Dev Dependencies"]
    end
    
    subgraph "Usage"
        INLINE["uv run<br/>Inline Dependencies<br/>(PEP 723)"]
        VENV["uv venv<br/>Virtual Environment"]
        INSTALL["uv pip install<br/>Explicit Installation"]
    end
    
    UV --> PYPROJECT
    UV --> REQ
    UV --> REQDEV
    
    UV --> INLINE
    UV --> VENV
    UV --> INSTALL
    
    PYPROJECT --> INLINE
    REQ --> INSTALL
    REQDEV --> INSTALL
```

**Sources:** [scripts/README.md:1-116](), [requirements.txt:1-7](), [requirements-dev.txt:1-12]()

The `uv` package manager provides three usage modes:

1. **Inline mode**: `uv run scripts/build_epub.py` automatically installs dependencies from PEP 723 script metadata
2. **Virtual environment**: `uv venv` creates isolated environment, `uv pip install -r requirements.txt` installs dependencies
3. **Direct installation**: Dependencies declared in `pyproject.toml` `[project.dependencies]`

**Sources:** [scripts/README.md:22-42](), [pyproject.toml:8-15]()

---

## Development Workflow

**Complete Development Cycle**

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git
    participant PreCommit as Pre-commit Hooks
    participant CI as GitHub Actions CI
    
    Dev->>Dev: Write/modify code
    Dev->>Git: git add
    Dev->>Git: git commit
    
    Git->>PreCommit: Trigger hooks
    PreCommit->>PreCommit: ruff format --check
    PreCommit->>PreCommit: ruff check
    PreCommit->>PreCommit: bandit scan
    PreCommit->>PreCommit: YAML/TOML validation
    PreCommit->>PreCommit: File checks
    
    alt Hooks Pass
        PreCommit-->>Git: ✓ Allow commit
        Git-->>Dev: Commit created
        Dev->>Git: git push
        Git->>CI: Trigger workflow
        
        par Parallel Jobs
            CI->>CI: lint job
            CI->>CI: security job
            CI->>CI: test job
        end
        
        alt All Jobs Pass
            CI->>CI: build job
            CI->>CI: Generate EPUB
            CI->>CI: Upload artifact
            CI-->>Dev: ✓ All checks passed
        else Any Job Fails
            CI-->>Dev: ✗ Build failed
        end
        
    else Hooks Fail
        PreCommit-->>Git: ✗ Block commit
        Git-->>Dev: Fix issues and retry
    end
```

**Sources:** [.pre-commit-config.yaml:1-55](), [.github/workflows/ci.yml:1-112]()

### Local Development Setup

1. **Install pre-commit hooks**:
   ```bash
   uv pip install pre-commit
   pre-commit install
   ```

2. **Run checks manually**:
   ```bash
   pre-commit run --all-files
   ```

3. **Build EPUB locally**:
   ```bash
   uv run scripts/build_epub.py
   ```

4. **Run tests**:
   ```bash
   uv run pytest scripts/tests/ -v
   ```

**Sources:** [scripts/README.md:22-95](), [.pre-commit-config.yaml:1-3]()

---

## Summary

The development infrastructure provides multiple layers of quality assurance:

| Layer | Tool | Trigger | Scope |
|-------|------|---------|-------|
| **Pre-commit** | Ruff, Bandit, Standard hooks | `git commit` | Local validation |
| **CI Lint** | Ruff format + check | Push/PR | Format & style enforcement |
| **CI Security** | Bandit | Push/PR | Vulnerability detection |
| **CI Test** | pytest | Push/PR | Functional validation |
| **CI Build** | build_epub.py | Push/PR (after tests) | Integration validation |

This layered approach ensures issues are caught early (pre-commit), with redundant checks in CI to prevent bypasses. The build job serves as the final integration test, verifying that all components work together to produce the EPUB documentation.

For detailed information about the EPUB build system architecture, see [EPUB Build System](#9.3). For specifics about the repository structure and file organization, see [Repository Structure & Development Environment](#9.1).

**Sources:** [.pre-commit-config.yaml:1-55](), [.github/workflows/ci.yml:1-112](), [pyproject.toml:1-101](), [.gitignore:1-68]()

---

# Page: Repository Structure & Development Environment

# Repository Structure & Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [scripts/README.md](scripts/README.md)

</details>



## Purpose and Scope

This page documents the physical structure of the claude-howto repository, its configuration files, and how to set up a local development environment. It covers directory organization, version control patterns, tool configuration, and platform-specific considerations for macOS development.

For information about the CI/CD automation pipeline, see [CI/CD Pipeline](#9.2). For details on the EPUB build process, see [EPUB Build System](#9.3).

---

## Repository Root Structure

The repository follows a numerical directory naming scheme for feature documentation, with supporting infrastructure at the root level.

### Top-Level Organization

```mermaid
graph TB
    ROOT["Repository Root"]
    
    ROOT --> DOC_DIRS["Feature Directories<br/>01-10"]
    ROOT --> INFRA["Infrastructure"]
    ROOT --> CONFIG["Configuration"]
    ROOT --> ASSETS["Assets"]
    
    DOC_DIRS --> D01["01-slash-commands/"]
    DOC_DIRS --> D02["02-memory/"]
    DOC_DIRS --> D03["03-skills/"]
    DOC_DIRS --> D04["04-subagents/"]
    DOC_DIRS --> D05["05-mcp/"]
    DOC_DIRS --> D06["06-hooks/"]
    DOC_DIRS --> D07["07-plugins/"]
    DOC_DIRS --> D08["08-checkpoints/"]
    DOC_DIRS --> D09["09-advanced-features/"]
    DOC_DIRS --> D10["10-cli/"]
    
    INFRA --> SCRIPTS["scripts/<br/>build_epub.py<br/>tests/"]
    INFRA --> GITHUB[".github/workflows/<br/>ci.yml<br/>release.yml"]
    
    CONFIG --> GITIGNORE[".gitignore"]
    CONFIG --> PYPROJECT["pyproject.toml"]
    CONFIG --> PRECOMMIT[".pre-commit-config.yaml"]
    CONFIG --> REQS["requirements.txt<br/>requirements-dev.txt"]
    
    ASSETS --> LOGO["claude-howto-logo.png"]
    ASSETS --> EPUB["claude-howto-guide.epub"]
    
    ROOT --> ROOT_DOCS["README.md<br/>LEARNING-ROADMAP.md"]
```

**Sources:** [.gitignore:1-68](), [.github/workflows/ci.yml:1-112](), [scripts/README.md:1-116]()

### Feature Directory Pattern

Each numbered directory (01-10) contains a README.md documenting a specific Claude Code capability, along with example files demonstrating usage patterns. The numbering reflects the recommended learning progression from foundational features (01-02) through automation (03-06) to advanced capabilities (08-09).

| Directory | Feature | Primary Documentation |
|-----------|---------|---------------------|
| `01-slash-commands/` | User-invoked shortcuts | Slash command YAML structure |
| `02-memory/` | Persistent context | CLAUDE.md file hierarchy |
| `03-skills/` | Auto-invoked workflows | SKILL.md metadata format |
| `04-subagents/` | Specialized AI assistants | Subagent configuration |
| `05-mcp/` | External tool integration | MCP protocol setup |
| `06-hooks/` | Event-driven automation | Hook script interface |
| `07-plugins/` | Bundled feature packages | plugin.yaml structure |
| `08-checkpoints/` | Session state management | Checkpoint commands |
| `09-advanced-features/` | Planning, permissions, headless | Advanced workflow patterns |
| `10-cli/` | Command-line interface | CLI flags and modes |

**Sources:** [.gitignore:47]()

---

## Core Configuration Files

### Version Control Exclusions (.gitignore)

The `.gitignore` file defines platform-specific, IDE, and build artifact exclusions.

#### Platform Exclusions (macOS)

```mermaid
graph LR
    MACOS["macOS Artifacts"]
    
    MACOS --> FS[".DS_Store<br/>.AppleDouble<br/>.LSOverride"]
    MACOS --> THUMB["._*<br/>Thumbnails"]
    MACOS --> VOL[".Spotlight-V100<br/>.fseventsd<br/>.Trashes"]
    MACOS --> TM[".com.apple.timemachine.donotpresent"]
```

**Configuration:** [.gitignore:1-23]()

The macOS section excludes system metadata files that appear automatically in directories. These files contain Finder information, spotlight indexes, and Time Machine markers that should never be committed to version control.

#### IDE and Editor Exclusions

```
.vscode/          # Visual Studio Code settings
.idea/            # JetBrains IDEs (PyCharm, IntelliJ)
*.swp, *.swo, *~  # Vim temporary files
```

**Configuration:** [.gitignore:25-30]()

These patterns exclude IDE-specific configuration directories and editor temporary files. This allows developers to use different editors without polluting the repository with personal settings.

#### Build Artifacts and Generated Content

| Pattern | Purpose | Created By |
|---------|---------|-----------|
| `*.log` | Log files | Various tools |
| `*.tmp`, `*.temp` | Temporary files | Scripts |
| `.env*` | Environment variables | User configuration |
| `__pycache__/`, `*.py[cod]` | Python bytecode | Python interpreter |
| `.pytest_cache/`, `.mypy_cache/` | Test/type caching | pytest, mypy |
| `.venv/` | Virtual environment | Python venv/uv |
| `/*.epub` | EPUB output | `scripts/build_epub.py` |
| `.claude/`, `blog-posts/` | User workspace | Manual exclusion |

**Configuration:** [.gitignore:32-68]()

The `.claude/` directory exclusion (line 47) is particularly important for keeping the repository clean during hands-on exercises. Users experimenting with Claude Code features may create local `.claude/` configurations that should not be tracked.

**Sources:** [.gitignore:1-68]()

### Project Metadata (pyproject.toml)

The `pyproject.toml` file serves as the central configuration hub for the project, defining metadata, dependencies, and tool settings.

#### Project Definition

```toml
[project]
name = "claude-howto"
version = "1.0.0"
requires-python = ">=3.10"
dependencies = [
    "ebooklib", "markdown", "beautifulsoup4",
    "httpx", "pillow", "tenacity"
]
```

**Configuration:** [pyproject.toml:1-15]()

The project requires Python 3.10+ and declares six core dependencies needed by the EPUB build system. These dependencies are automatically resolved by the `uv` package manager.

#### Test Configuration

```toml
[tool.pytest.ini_options]
testpaths = ["scripts/tests"]
asyncio_mode = "auto"
python_files = ["test_*.py"]
python_functions = ["test_*"]
```

**Configuration:** [pyproject.toml:23-29]()

pytest is configured to automatically discover tests in `scripts/tests/` and handle async test functions. The `asyncio_mode = "auto"` setting enables automatic async fixture management.

#### Code Quality Tools

```mermaid
graph TB
    PYPROJECT["pyproject.toml"]
    
    PYPROJECT --> RUFF["tool.ruff<br/>Line 38-93"]
    PYPROJECT --> BANDIT["tool.bandit<br/>Line 97-100"]
    
    RUFF --> RUFF_LINT["Linting Rules<br/>E, W, F, I, B, C4<br/>UP, SIM, TCH, RUF<br/>PTH, PL, PERF"]
    RUFF --> RUFF_FMT["Formatting<br/>line-length=88<br/>quote-style=double<br/>indent-style=space"]
    RUFF --> RUFF_ISORT["Import Sorting<br/>isort rules"]
    
    BANDIT --> BANDIT_CFG["Security Scanning<br/>targets=scripts/<br/>exclude=tests/"]
```

**Sources:** [pyproject.toml:35-100]()

##### Ruff Configuration

Ruff provides both linting and formatting in a single fast tool:

| Setting | Value | Purpose |
|---------|-------|---------|
| `target-version` | `py310` | Python 3.10 compatibility |
| `line-length` | `88` | Black-compatible line length |
| `include` | `scripts/**/*.py` | Only lint Python build scripts |
| `select` | 15 rule categories | Enable comprehensive checks |
| `ignore` | 7 specific rules | Disable noisy/opinionated checks |

**Configuration:** [pyproject.toml:38-93]()

Key ignored rules:
- `E501`: Line length (handled by formatter)
- `PLR0913`: Too many arguments (not critical for scripts)
- `PERF203`: try-except in loop (acceptable for error handling)

##### Bandit Security Configuration

```toml
[tool.bandit]
targets = ["scripts"]
exclude_dirs = ["scripts/tests", ".venv"]
skips = ["B101", "B113"]
```

**Configuration:** [pyproject.toml:97-100]()

Bandit scans for security issues in Python code. The `B113` skip (httpx timeout false positive) is necessary because timeouts are explicitly set in the HTTP client configuration.

**Sources:** [pyproject.toml:1-100]()

### Python Dependencies

#### Core Dependencies (requirements.txt)

```
ebooklib         # EPUB generation
markdown         # Markdown to HTML
beautifulsoup4   # HTML parsing
httpx            # Async HTTP client
pillow           # Cover image generation
tenacity         # Retry logic
```

**Configuration:** [requirements.txt:1-7]()

These six packages support the EPUB build process:
- `ebooklib`: Creates EPUB3 file structure
- `markdown`: Converts README files to HTML
- `beautifulsoup4`: Parses and modifies HTML for EPUB compatibility
- `httpx`: Fetches Mermaid diagrams from Kroki.io API asynchronously
- `pillow`: Generates cover image from logo
- `tenacity`: Implements retry logic for network requests

#### Development Dependencies (requirements-dev.txt)

```
-r requirements.txt  # Include core dependencies

pytest>=7.0          # Test framework
pytest-asyncio>=0.21 # Async test support
pre-commit>=3.6.0    # Git hook framework
ruff>=0.8.0          # Linter and formatter
bandit[toml]>=1.7.7  # Security scanner
```

**Configuration:** [requirements-dev.txt:1-11]()

The `-r requirements.txt` directive includes core dependencies, ensuring development installations have all necessary packages. The development dependencies add testing and code quality tools.

**Sources:** [requirements.txt:1-7](), [requirements-dev.txt:1-11]()

### Pre-Commit Hook Configuration

The `.pre-commit-config.yaml` file defines local quality gates that run before each commit.

#### Hook Execution Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "git commit"
    participant PreCommit as "pre-commit"
    participant Ruff as "ruff-lint<br/>ruff-format"
    participant Bandit as "bandit-security"
    participant Checks as "check-yaml<br/>check-toml<br/>etc."
    
    Dev->>Git: git commit
    Git->>PreCommit: Execute hooks
    
    PreCommit->>Ruff: Run linting (--fix)
    Ruff-->>PreCommit: Pass/Fail
    
    PreCommit->>Ruff: Run formatting
    Ruff-->>PreCommit: Pass/Fail
    
    PreCommit->>Bandit: Security scan
    Bandit-->>PreCommit: Pass/Fail
    
    PreCommit->>Checks: Standard checks
    Checks-->>PreCommit: Pass/Fail
    
    alt All Pass
        PreCommit-->>Git: Allow commit
        Git-->>Dev: Commit successful
    else Any Fail
        PreCommit-->>Git: Block commit
        Git-->>Dev: Fix issues and retry
    end
```

**Sources:** [.pre-commit-config.yaml:1-55]()

#### Configured Hooks

##### Ruff Hooks

```yaml
- repo: https://github.com/astral-sh/ruff-pre-commit
  rev: v0.8.2
  hooks:
    - id: ruff
      args: [--fix, --exit-non-zero-on-fix]
      files: ^scripts/
    - id: ruff-format
      files: ^scripts/
```

**Configuration:** [.pre-commit-config.yaml:9-23]()

The ruff hooks run with `--fix` to automatically correct issues when possible. The `--exit-non-zero-on-fix` flag ensures the commit is blocked even when fixes are applied, allowing developers to review changes.

##### Bandit Security Hook

```yaml
- repo: https://github.com/PyCQA/bandit
  rev: 1.7.10
  hooks:
    - id: bandit
      args: [-c, pyproject.toml]
      files: ^scripts/
      exclude: ^scripts/tests/
```

**Configuration:** [.pre-commit-config.yaml:25-35]()

Bandit reads configuration from `pyproject.toml` and excludes test files (which intentionally contain patterns that trigger security warnings).

##### Standard Pre-Commit Hooks

| Hook | Purpose | Configuration |
|------|---------|--------------|
| `check-yaml` | YAML syntax validation | `--allow-multiple-documents` |
| `check-toml` | TOML syntax validation | Default |
| `end-of-file-fixer` | Ensures newline at EOF | Default |
| `trailing-whitespace` | Removes trailing spaces | Default |
| `check-added-large-files` | Prevents large commits | `--maxkb=1000` (1MB) |
| `check-merge-conflict` | Detects conflict markers | Default |

**Configuration:** [.pre-commit-config.yaml:37-55]()

**Sources:** [.pre-commit-config.yaml:1-55]()

---

## Development Environment Setup

### Python Environment with uv

The project uses `uv` as the primary Python package manager for fast, reliable dependency resolution.

#### Installation and Setup Flow

```mermaid
graph TB
    START["Start Development"]
    
    START --> INSTALL_UV["Install uv<br/>brew install uv"]
    INSTALL_UV --> PYTHON["Set Python Version<br/>uv python install 3.11"]
    PYTHON --> VENV["Create Virtual Environment<br/>uv venv"]
    VENV --> DEPS["Install Dependencies<br/>uv pip install -r requirements-dev.txt"]
    DEPS --> PRECOMMIT["Setup Pre-Commit<br/>pre-commit install"]
    PRECOMMIT --> READY["Development Ready"]
    
    READY --> RUN_SCRIPT["Run Script<br/>uv run scripts/build_epub.py"]
    READY --> RUN_TESTS["Run Tests<br/>pytest scripts/tests/"]
    READY --> RUN_CHECKS["Run Quality Checks<br/>pre-commit run --all-files"]
```

**Sources:** [scripts/README.md:22-42](), [.github/workflows/ci.yml:23-31]()

#### Quick Start Commands

```bash
# Install uv (macOS)
brew install uv

# One-line execution (uv handles everything)
uv run scripts/build_epub.py

# Full development setup
uv venv                                    # Create .venv/
source .venv/bin/activate                  # Activate (macOS/Linux)
uv pip install -r requirements-dev.txt     # Install all dependencies
pre-commit install                         # Setup git hooks
```

**Sources:** [scripts/README.md:22-36]()

#### Why uv?

The `uv` package manager provides several advantages over traditional pip:

1. **Speed**: Written in Rust, significantly faster than pip
2. **Deterministic**: Reproducible installs across environments
3. **Script Inline Metadata**: Supports PEP 723 for dependency declarations in scripts
4. **Unified Tool**: Handles Python version management, venv creation, and package installation

The CI/CD pipeline uses `uv` exclusively for consistent behavior between local and remote environments.

**Sources:** [.github/workflows/ci.yml:23-31](), [.github/workflows/ci.yml:47-55](), [.github/workflows/ci.yml:67-77]()

### Platform-Specific Considerations

#### macOS Development

The `.gitignore` file includes extensive macOS-specific exclusions, indicating this is the primary development platform.

| macOS Artifact | Impact | Exclusion |
|---------------|--------|-----------|
| `.DS_Store` | Finder metadata | [.gitignore:2]() |
| `.AppleDouble`, `.LSOverride` | Resource forks, launch services | [.gitignore:3-4]() |
| `._*` | Extended attributes on non-HFS+ volumes | [.gitignore:7]() |
| `.Spotlight-V100`, `.fseventsd` | Indexing, file system events | [.gitignore:11-12]() |
| Time Machine markers | Backup system metadata | [.gitignore:16]() |

These files appear automatically in macOS directories and must be excluded to prevent polluting the repository.

#### IDE Configuration

The `.gitignore` excludes two IDE families:

```
.vscode/    # Visual Studio Code
.idea/      # JetBrains (PyCharm, IntelliJ, WebStorm)
```

**Configuration:** [.gitignore:26-27]()

This allows developers to use different IDEs without conflicts. Common IDE settings should be documented elsewhere but not committed.

**Recommended IDE Setup:**
- **VS Code**: Install Python extension, configure to use `.venv/` interpreter
- **PyCharm**: Configure project interpreter to `.venv/bin/python`
- **Vim/Neovim**: Install LSP plugins, point to `.venv/bin/python`

**Sources:** [.gitignore:1-30]()

---

## Scripts Directory Structure

The `scripts/` directory contains build automation and testing infrastructure.

### Scripts Organization

```mermaid
graph TB
    SCRIPTS["scripts/"]
    
    SCRIPTS --> BUILD["build_epub.py<br/>Main EPUB builder"]
    SCRIPTS --> README["README.md<br/>Builder documentation"]
    SCRIPTS --> TESTS["tests/<br/>Test suite"]
    
    TESTS --> TEST_BUILD["test_build_epub.py<br/>Unit tests"]
    TESTS --> FIXTURES["fixtures/<br/>Test data"]
    
    BUILD --> DEPS["Dependencies<br/>ebooklib<br/>markdown<br/>beautifulsoup4<br/>httpx<br/>pillow<br/>tenacity"]
    
    BUILD --> OUTPUT["Output<br/>claude-howto-guide.epub"]
```

**Sources:** [scripts/README.md:1-116](), [.gitignore:50-51]()

### Build Script Interface

The `build_epub.py` script provides command-line options for controlling the build process:

| Option | Flag | Default | Purpose |
|--------|------|---------|---------|
| Root directory | `--root`, `-r` | Repository root | Source directory |
| Output path | `--output`, `-o` | `claude-howto-guide.epub` | EPUB filename |
| Verbose logging | `--verbose`, `-v` | Disabled | Debug output |
| API timeout | `--timeout` | 30 seconds | Kroki.io timeout |
| Concurrency | `--max-concurrent` | 10 | Parallel diagram rendering |

**Usage Examples:**

```bash
# Standard build with verbose output
uv run scripts/build_epub.py --verbose

# Custom output location
uv run scripts/build_epub.py --output ~/Desktop/guide.epub

# Rate-limited environment
uv run scripts/build_epub.py --max-concurrent 3 --timeout 60
```

**Sources:** [scripts/README.md:44-70]()

### Test Suite Structure

```bash
scripts/tests/
├── test_build_epub.py      # Main test file
└── fixtures/               # Test data
    ├── sample.md           # Markdown samples
    └── diagrams/           # Mermaid examples
```

**Running Tests:**

```bash
# With activated venv
pytest scripts/tests/ -v

# Direct with uv (handles dependencies)
uv run pytest scripts/tests/ -v

# With coverage
uv run pytest scripts/tests/ -v --cov=scripts --cov-report=html
```

**Sources:** [scripts/README.md:83-94](), [pyproject.toml:23-29]()

---

## GitHub Actions Infrastructure

The `.github/workflows/` directory contains CI/CD automation configurations.

### Workflow Files

```mermaid
graph LR
    WORKFLOWS[".github/workflows/"]
    
    WORKFLOWS --> CI["ci.yml<br/>Continuous Integration"]
    WORKFLOWS --> RELEASE["release.yml<br/>Release Automation"]
    
    CI --> LINT["Lint Job<br/>Ruff format/lint"]
    CI --> SECURITY["Security Job<br/>Bandit scan"]
    CI --> TEST["Test Job<br/>pytest"]
    CI --> BUILD["Build Job<br/>EPUB generation"]
    
    RELEASE --> EPUB_RELEASE["Build and Publish<br/>Attach to GitHub Release"]
```

**Sources:** [.github/workflows/ci.yml:1-112]()

### CI Pipeline Jobs

The `ci.yml` workflow defines four sequential jobs:

#### Job Dependencies and Artifact Flow

```mermaid
graph TB
    TRIGGER["Push to main<br/>or Pull Request"]
    
    TRIGGER --> PARALLEL["Parallel Execution"]
    
    PARALLEL --> LINT["lint<br/>Ruff checks"]
    PARALLEL --> SECURITY["security<br/>Bandit scan"]
    PARALLEL --> TEST["test<br/>pytest suite"]
    
    LINT --> BUILD_GATE["needs: lint, security, test"]
    SECURITY --> BUILD_GATE
    TEST --> BUILD_GATE
    
    BUILD_GATE --> BUILD["build<br/>Generate EPUB"]
    BUILD --> ARTIFACT["Upload Artifact<br/>claude-howto-guide.epub<br/>7-day retention"]
```

**Sources:** [.github/workflows/ci.yml:14-111]()

#### Job Configurations

##### Lint Job

```yaml
lint:
  runs-on: ubuntu-latest
  steps:
    - uses: actions/checkout@v4
    - uses: astral-sh/setup-uv@v4
    - run: uv python install 3.11
    - run: uv venv && uv pip install ruff
    - run: uv run ruff format --check scripts/
    - run: uv run ruff check scripts/
```

**Configuration:** [.github/workflows/ci.yml:15-37]()

The lint job verifies code formatting and style without making changes (`--check` flag).

##### Security Job

```yaml
security:
  runs-on: ubuntu-latest
  steps:
    - uses: actions/checkout@v4
    - uses: astral-sh/setup-uv@v4
    - run: uv python install 3.11
    - run: uv venv && uv pip install "bandit[toml]"
    - run: uv run bandit -c pyproject.toml -r scripts/ --exclude scripts/tests/
```

**Configuration:** [.github/workflows/ci.yml:39-58]()

Bandit reads configuration from `pyproject.toml` and scans for security vulnerabilities.

##### Test Job

```yaml
test:
  runs-on: ubuntu-latest
  steps:
    - uses: actions/checkout@v4
    - uses: astral-sh/setup-uv@v4
    - run: uv python install 3.11
    - run: uv venv && uv pip install -r requirements.txt
    - run: uv pip install pytest pytest-asyncio
    - run: uv run pytest scripts/tests/ -v --tb=short
```

**Configuration:** [.github/workflows/ci.yml:60-80]()

The test job runs the pytest suite with verbose output and short traceback format.

##### Build Job

```yaml
build:
  runs-on: ubuntu-latest
  needs: [lint, security, test]  # Wait for all checks
  steps:
    - uses: actions/checkout@v4
    - uses: astral-sh/setup-uv@v4
    - run: uv run scripts/build_epub.py
    - run: |  # Verify EPUB exists
        if [ -f claude-howto-guide.epub ]; then
          ls -lh claude-howto-guide.epub
        else
          exit 1
        fi
    - uses: actions/upload-artifact@v4
      with:
        name: claude-howto-guide-epub
        path: claude-howto-guide.epub
        retention-days: 7
```

**Configuration:** [.github/workflows/ci.yml:82-111]()

The build job depends on successful completion of all three quality checks. It generates the EPUB and uploads it as an artifact available for 7 days.

**Sources:** [.github/workflows/ci.yml:1-112]()

### Concurrency Control

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

**Configuration:** [.github/workflows/ci.yml:10-12]()

This configuration cancels in-progress runs when new commits are pushed to the same branch, preventing resource waste and reducing wait times.

**Sources:** [.github/workflows/ci.yml:10-12]()

---

## Build Artifacts and Output

### Generated Files

The build process creates several artifacts that are excluded from version control:

#### EPUB Output

```
/*.epub        # Root-level EPUB files excluded
```

**Configuration:** [.gitignore:50-51]()

The EPUB file is generated in the repository root by `scripts/build_epub.py` and uploaded as a CI artifact. The `/*` pattern excludes only root-level EPUB files, allowing EPUB files in subdirectories if needed for examples.

#### Python Artifacts

```
__pycache__/        # Compiled Python modules
*.py[cod]           # Bytecode files (.pyc, .pyo, .pyd)
*.egg-info/         # Package metadata
.pytest_cache/      # pytest cache
.mypy_cache/        # mypy type checking cache
dist/               # Distribution packages
build/              # Build directory
```

**Configuration:** [.gitignore:56-65]()

These directories are automatically created by Python tools and should never be committed.

#### Development Artifacts

```
.venv/              # Virtual environment
.env*               # Environment variables
*.log               # Log files
*.tmp, *.temp       # Temporary files
```

**Configuration:** [.gitignore:38-44](), [.gitignore:54]()

**Sources:** [.gitignore:38-68]()

### Artifact Storage Locations

```mermaid
graph TB
    GENERATED["Generated Artifacts"]
    
    GENERATED --> LOCAL["Local Development"]
    GENERATED --> CI["CI Environment"]
    GENERATED --> RELEASE["Release Distribution"]
    
    LOCAL --> VENV[".venv/<br/>Virtual environment<br/>Excluded by .gitignore"]
    LOCAL --> EPUB_LOCAL["claude-howto-guide.epub<br/>Excluded by .gitignore"]
    LOCAL --> CACHE["__pycache__/<br/>.pytest_cache/<br/>Excluded by .gitignore"]
    
    CI --> ARTIFACT["GitHub Artifact<br/>7-day retention<br/>Downloadable from Actions"]
    
    RELEASE --> GH_RELEASE["GitHub Release<br/>Attached to tag<br/>Permanent storage"]
```

**Sources:** [.gitignore:50-65](), [.github/workflows/ci.yml:106-111]()

---

## Development Workflow

### Complete Development Cycle

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Repository"
    participant PreCommit as "Pre-commit Hooks"
    participant Git as "Git Remote"
    participant CI as "GitHub Actions"
    participant Artifact as "Artifact Storage"
    
    Dev->>Local: Clone repository
    Dev->>Local: uv venv && install deps
    Dev->>Local: pre-commit install
    
    Dev->>Local: Edit files
    Dev->>Local: git add
    Dev->>Local: git commit
    
    Local->>PreCommit: Trigger hooks
    PreCommit->>PreCommit: ruff-lint (--fix)
    PreCommit->>PreCommit: ruff-format
    PreCommit->>PreCommit: bandit-security
    PreCommit->>PreCommit: check-yaml/toml/etc
    
    alt Hooks Pass
        PreCommit-->>Local: Allow commit
        Local->>Git: git push
        
        Git->>CI: Trigger workflow
        CI->>CI: Run lint job
        CI->>CI: Run security job
        CI->>CI: Run test job
        
        alt All Jobs Pass
            CI->>CI: Run build job
            CI->>CI: Generate EPUB
            CI->>Artifact: Upload artifact
            CI-->>Git: ✓ All checks passed
        else Any Job Fails
            CI-->>Git: ✗ CI failed
        end
    else Hooks Fail
        PreCommit-->>Dev: Fix issues
        Dev->>Local: Fix and retry
    end
```

**Sources:** [.pre-commit-config.yaml:1-55](), [.github/workflows/ci.yml:1-112]()

### Local Development Commands

| Task | Command | Purpose |
|------|---------|---------|
| Setup environment | `uv venv` | Create virtual environment |
| Install dependencies | `uv pip install -r requirements-dev.txt` | Install all dev dependencies |
| Setup hooks | `pre-commit install` | Enable pre-commit hooks |
| Run hooks manually | `pre-commit run --all-files` | Check all files |
| Build EPUB | `uv run scripts/build_epub.py` | Generate EPUB locally |
| Run tests | `pytest scripts/tests/ -v` | Execute test suite |
| Format code | `uv run ruff format scripts/` | Auto-format Python |
| Lint code | `uv run ruff check scripts/ --fix` | Lint and auto-fix |
| Security scan | `uv run bandit -c pyproject.toml -r scripts/` | Run security checks |

**Sources:** [scripts/README.md:22-42](), [.pre-commit-config.yaml:1-55]()

### Environment Variables

While the repository includes `.env*` exclusions in `.gitignore`, no environment variables are currently required for development. This exclusion pattern is defensive, preventing accidental commits of sensitive configuration if environment variables are added in the future.

**Configuration:** [.gitignore:38-41]()

**Sources:** [.gitignore:38-41]()

---

## Summary

The claude-howto repository follows a clean, maintainable structure optimized for documentation development and automated EPUB generation:

- **Numbered directories** (01-10) organize feature documentation in learning progression order
- **Infrastructure separation**: Scripts, tests, and workflows isolated from documentation
- **Platform awareness**: Comprehensive macOS exclusions for primary development platform
- **Quality enforcement**: Pre-commit hooks provide immediate feedback; CI validates all changes
- **Modern tooling**: `uv` for fast dependency management, Ruff for linting/formatting, Bandit for security
- **Clean artifacts**: Strict `.gitignore` patterns prevent build artifacts from polluting version control
- **Documented processes**: Each tool has clear configuration and usage documentation

The development environment setup requires only Python 3.10+ and `uv`, with all other dependencies managed automatically. Pre-commit hooks catch issues early, while the CI pipeline ensures consistent quality across all contributions.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [scripts/README.md](scripts/README.md)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous delivery (CI/CD) infrastructure for the Claude How-To repository. It covers the automated quality gates, testing workflows, and build processes that run on every code change.

The CI/CD system consists of two layers:
1. **Local quality gates** - Pre-commit hooks that run before code enters version control
2. **GitHub Actions workflows** - Cloud-based validation and build jobs triggered by push/PR events

For information about the EPUB build process itself, see [EPUB Build System](#9.3). For repository structure and development environment setup, see [Repository Structure & Development Environment](#9.1).

---

## Pipeline Architecture

The CI/CD pipeline enforces code quality through multiple stages, from local development to production artifact generation.

### Pipeline Stages and Flow

```mermaid
graph TB
    Dev["Developer<br/>Local Machine"]
    
    subgraph "Local Quality Gates"
        PreCommit["pre-commit hooks<br/>.pre-commit-config.yaml"]
        RuffLocal["ruff-lint + ruff-format"]
        BanditLocal["bandit-security"]
        CheckYAML["check-yaml, check-toml"]
        CheckFiles["end-of-file-fixer<br/>trailing-whitespace<br/>check-large-files"]
    end
    
    subgraph "Version Control"
        GitCommit["git commit"]
        GitPush["git push"]
        GitHub["GitHub Repository"]
    end
    
    subgraph "CI Workflow - .github/workflows/ci.yml"
        Trigger["on: push/pull_request"]
        
        subgraph "Parallel Quality Jobs"
            LintJob["Job: lint<br/>Ruff Format + Lint"]
            SecurityJob["Job: security<br/>Bandit Scan"]
            TestJob["Job: test<br/>Pytest"]
        end
        
        BuildJob["Job: build<br/>Build EPUB"]
        ArtifactUpload["Upload Artifact<br/>claude-howto-guide.epub"]
    end
    
    Dev --> PreCommit
    PreCommit --> RuffLocal
    PreCommit --> BanditLocal
    PreCommit --> CheckYAML
    PreCommit --> CheckFiles
    
    RuffLocal --> GitCommit
    BanditLocal --> GitCommit
    CheckYAML --> GitCommit
    CheckFiles --> GitCommit
    
    GitCommit --> GitPush
    GitPush --> GitHub
    GitHub --> Trigger
    
    Trigger --> LintJob
    Trigger --> SecurityJob
    Trigger --> TestJob
    
    LintJob --> BuildJob
    SecurityJob --> BuildJob
    TestJob --> BuildJob
    
    BuildJob --> ArtifactUpload
```

**Sources:** [.pre-commit-config.yaml:1-55](), [.github/workflows/ci.yml:1-112]()

---

## Local Quality Gates: Pre-commit Hooks

Pre-commit hooks provide immediate feedback before code enters version control, catching issues early in the development cycle.

### Hook Configuration

The pre-commit configuration uses three hook sources:

| Hook Source | Purpose | Files Checked |
|-------------|---------|---------------|
| `astral-sh/ruff-pre-commit` | Fast linting and formatting | `scripts/*.py` |
| `PyCQA/bandit` | Security vulnerability scanning | `scripts/*.py` (excludes tests) |
| `pre-commit/pre-commit-hooks` | Standard file checks | All files |

**Sources:** [.pre-commit-config.yaml:8-55]()

### Ruff Hooks

Ruff provides two hooks that replace multiple traditional tools:

```mermaid
graph LR
    RuffLint["ruff-lint<br/>--fix --exit-non-zero-on-fix"]
    RuffFormat["ruff-format"]
    
    PythonFiles["Python Files<br/>scripts/*.py"]
    
    PythonFiles --> RuffLint
    PythonFiles --> RuffFormat
    
    RuffLint --> LintRules["E, W, F, I, B, C4<br/>UP, SIM, TCH, RUF<br/>PTH, PL, PERF"]
    RuffFormat --> FormatRules["88 char line length<br/>double quotes<br/>space indentation"]
```

**Configuration details:**
- Linter applies fixes automatically with `--fix` flag [.pre-commit-config.yaml:16]()
- Target version: Python 3.11 [.pre-commit-config.yaml:5-6]()
- Line length: 88 characters [pyproject.toml:40]()
- Rule selection defined in `pyproject.toml` [pyproject.toml:51-76]()

**Sources:** [.pre-commit-config.yaml:10-23](), [pyproject.toml:38-93]()

### Bandit Security Hook

The `bandit-security` hook scans Python code for common security issues:

```mermaid
graph TB
    BanditHook["bandit<br/>-c pyproject.toml"]
    Scripts["scripts/**/*.py"]
    Exclude["Excludes<br/>scripts/tests/"]
    
    Config["pyproject.toml<br/>[tool.bandit]"]
    
    Scripts --> BanditHook
    BanditHook -.excludes.-> Exclude
    Config --> BanditHook
    
    BanditHook --> Checks["SQL injection<br/>Hardcoded passwords<br/>Insecure temp files<br/>Shell injection<br/>etc."]
```

**Skipped checks:**
- `B101` - Assert used (acceptable in tests)
- `B113` - Request without timeout (false positive, timeout is set)

**Sources:** [.pre-commit-config.yaml:25-35](), [pyproject.toml:97-100]()

### Standard File Hooks

Generic file integrity checks run on all repository files:

| Hook ID | Purpose | Arguments |
|---------|---------|-----------|
| `check-yaml` | Validates YAML syntax | `--allow-multiple-documents` |
| `check-toml` | Validates TOML syntax | None |
| `end-of-file-fixer` | Ensures files end with newline | None |
| `trailing-whitespace` | Removes trailing spaces | None |
| `check-added-large-files` | Prevents large file commits | `--maxkb=1000` |
| `check-merge-conflict` | Detects merge conflict markers | None |

**Sources:** [.pre-commit-config.yaml:38-54]()

---

## CI Workflow: GitHub Actions

The GitHub Actions workflow runs on every push to `main` and on all pull requests targeting `main`.

### Workflow Configuration

```yaml
name: CI
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

The `concurrency` block ensures that only one workflow runs per branch at a time, canceling older runs when new commits are pushed.

**Sources:** [.github/workflows/ci.yml:1-12]()

### Job Dependency Graph

```mermaid
graph TB
    Trigger["Workflow Trigger<br/>push/pull_request on main"]
    
    subgraph "Stage 1: Parallel Quality Checks"
        Lint["lint job<br/>ubuntu-latest"]
        Security["security job<br/>ubuntu-latest"]
        Test["test job<br/>ubuntu-latest"]
    end
    
    subgraph "Stage 2: Build"
        Build["build job<br/>ubuntu-latest<br/>needs: [lint, security, test]"]
    end
    
    subgraph "Outputs"
        Artifact["Upload Artifact<br/>claude-howto-guide-epub<br/>retention: 7 days"]
    end
    
    Trigger --> Lint
    Trigger --> Security
    Trigger --> Test
    
    Lint --> Build
    Security --> Build
    Test --> Build
    
    Build --> Artifact
```

All three quality jobs run in parallel. The `build` job only executes if all three pass.

**Sources:** [.github/workflows/ci.yml:14-112]()

---

## Job Implementations

### Lint Job

The `lint` job validates code formatting and style:

```mermaid
graph TB
    Start["Lint Job Start"]
    Checkout["actions/checkout@v4"]
    InstallUV["astral-sh/setup-uv@v4"]
    Python["uv python install 3.11"]
    Venv["uv venv<br/>uv pip install ruff"]
    
    FormatCheck["uv run ruff format --check scripts/"]
    LintCheck["uv run ruff check scripts/"]
    
    Start --> Checkout
    Checkout --> InstallUV
    InstallUV --> Python
    Python --> Venv
    Venv --> FormatCheck
    FormatCheck --> LintCheck
```

**Key details:**
- Uses `uv` for fast Python environment management [.github/workflows/ci.yml:22-23]()
- Runs format check first (--check mode doesn't modify files) [.github/workflows/ci.yml:33-34]()
- Runs lint check second to catch code quality issues [.github/workflows/ci.yml:36-37]()
- Both commands target `scripts/` directory only

**Sources:** [.github/workflows/ci.yml:15-37]()

### Security Job

The `security` job scans for security vulnerabilities:

```mermaid
graph TB
    Start["Security Job Start"]
    Checkout["actions/checkout@v4"]
    InstallUV["astral-sh/setup-uv@v4"]
    Python["uv python install 3.11"]
    Venv["uv venv<br/>uv pip install bandit[toml]"]
    
    Bandit["uv run bandit<br/>-c pyproject.toml<br/>-r scripts/<br/>--exclude scripts/tests/"]
    
    Start --> Checkout
    Checkout --> InstallUV
    InstallUV --> Python
    Python --> Venv
    Venv --> Bandit
```

**Key details:**
- Installs Bandit with TOML support [.github/workflows/ci.yml:55]()
- Uses configuration from `pyproject.toml` [.github/workflows/ci.yml:58]()
- Excludes test files to avoid false positives on assertions
- Recursive scan of `scripts/` directory

**Sources:** [.github/workflows/ci.yml:39-58]()

### Test Job

The `test` job runs the pytest suite:

```mermaid
graph TB
    Start["Test Job Start"]
    Checkout["actions/checkout@v4"]
    InstallUV["astral-sh/setup-uv@v4"]
    Python["uv python install 3.11"]
    
    InstallDeps["uv venv<br/>uv pip install -r requirements.txt<br/>uv pip install pytest pytest-asyncio"]
    
    RunTests["uv run pytest<br/>scripts/tests/<br/>-v --tb=short"]
    
    Start --> Checkout
    Checkout --> InstallUV
    InstallUV --> Python
    Python --> InstallDeps
    InstallDeps --> RunTests
```

**Key details:**
- Installs production dependencies from `requirements.txt` [.github/workflows/ci.yml:76]()
- Installs test framework separately [.github/workflows/ci.yml:77]()
- Verbose output with short tracebacks [.github/workflows/ci.yml:80]()
- Tests located in `scripts/tests/` directory

**Sources:** [.github/workflows/ci.yml:60-80]()

### Build Job

The `build` job generates the EPUB artifact:

```mermaid
graph TB
    Start["Build Job Start<br/>needs: [lint, security, test]"]
    Checkout["actions/checkout@v4"]
    InstallUV["astral-sh/setup-uv@v4"]
    
    Build["uv run scripts/build_epub.py"]
    
    Verify["Verify EPUB Created<br/>Check file exists<br/>Display file size"]
    
    Upload["actions/upload-artifact@v4<br/>name: claude-howto-guide-epub<br/>path: claude-howto-guide.epub<br/>retention-days: 7"]
    
    Start --> Checkout
    Checkout --> InstallUV
    InstallUV --> Build
    Build --> Verify
    Verify --> Upload
```

**Key details:**
- Only runs after all quality jobs pass [.github/workflows/ci.yml:85]()
- Uses `uv run` with inline script metadata (PEP 723) [.github/workflows/ci.yml:94]()
- Verification step ensures EPUB was created successfully [.github/workflows/ci.yml:96-104]()
- Artifact stored for 7 days [.github/workflows/ci.yml:111]()

**Sources:** [.github/workflows/ci.yml:82-112]()

---

## Tool Configuration Matrix

All quality tools are configured through centralized configuration files:

| Tool | Configuration File | Configuration Section | Key Settings |
|------|-------------------|----------------------|--------------|
| Ruff | `pyproject.toml` | `[tool.ruff]` | Target: py310, Line length: 88 |
| Ruff Lint | `pyproject.toml` | `[tool.ruff.lint]` | Rules: E, W, F, I, B, C4, UP, SIM, TCH, RUF, PTH, PL, PERF |
| Ruff Format | `pyproject.toml` | `[tool.ruff.format]` | Double quotes, space indentation |
| Bandit | `pyproject.toml` | `[tool.bandit]` | Targets: scripts/, Skip: B101, B113 |
| Pytest | `pyproject.toml` | `[tool.pytest.ini_options]` | Testpaths: scripts/tests, asyncio: auto |

**Sources:** [pyproject.toml:1-100]()

### Ruff Rule Selection

Ruff consolidates multiple linters into a single fast tool:

```mermaid
graph TB
    Ruff["Ruff Linter"]
    
    subgraph "Enabled Rule Categories"
        E["E - pycodestyle errors"]
        W["W - pycodestyle warnings"]
        F["F - Pyflakes"]
        I["I - isort imports"]
        B["B - flake8-bugbear"]
        C4["C4 - flake8-comprehensions"]
        UP["UP - pyupgrade"]
        SIM["SIM - flake8-simplify"]
        TCH["TCH - type-checking"]
        RUF["RUF - Ruff-specific"]
        PTH["PTH - use-pathlib"]
        PL["PL - Pylint"]
        PERF["PERF - Perflint"]
    end
    
    subgraph "Ignored Rules"
        E501["E501 - Line too long"]
        PLR0913["PLR0913 - Too many args"]
        PLR2004["PLR2004 - Magic values"]
    end
    
    Ruff --> E
    Ruff --> W
    Ruff --> F
    Ruff --> I
    Ruff --> B
    Ruff --> C4
    Ruff --> UP
    Ruff --> SIM
    Ruff --> TCH
    Ruff --> RUF
    Ruff --> PTH
    Ruff --> PL
    Ruff --> PERF
    
    Ruff -.ignores.-> E501
    Ruff -.ignores.-> PLR0913
    Ruff -.ignores.-> PLR2004
```

**Notable ignored rules:**
- `E501` - Line too long (handled by formatter)
- `PLR0913` - Too many arguments (pragmatic for build script)
- `PLR2004` - Magic value comparison (acceptable for configuration)
- `PERF203` - Try-except in loop (acceptable for error handling)

**Sources:** [pyproject.toml:50-76]()

---

## Dependency Management

The project uses multiple dependency files for different contexts:

### Dependency File Structure

```mermaid
graph TB
    ReqCore["requirements.txt<br/>Core dependencies"]
    ReqDev["requirements-dev.txt<br/>Development dependencies"]
    Pyproject["pyproject.toml<br/>Project metadata"]
    PreCommit[".pre-commit-config.yaml<br/>Hook versions"]
    
    CoreDeps["ebooklib<br/>markdown<br/>beautifulsoup4<br/>httpx<br/>pillow<br/>tenacity"]
    
    DevDeps["pytest>=7.0<br/>pytest-asyncio>=0.21<br/>pre-commit>=3.6.0<br/>ruff>=0.8.0<br/>bandit[toml]>=1.7.7"]
    
    ReqCore --> CoreDeps
    ReqDev --> ReqCore
    ReqDev --> DevDeps
    Pyproject --> CoreDeps
    
    PreCommit --> RuffVersion["ruff-pre-commit v0.8.2"]
    PreCommit --> BanditVersion["bandit 1.7.10"]
    PreCommit --> StandardVersion["pre-commit-hooks v5.0.0"]
```

**Installation patterns:**

| Context | Command | Dependencies Installed |
|---------|---------|----------------------|
| CI Lint Job | `uv pip install ruff` | Ruff only |
| CI Security Job | `uv pip install "bandit[toml]"` | Bandit only |
| CI Test Job | `uv pip install -r requirements.txt` + pytest | Core + testing |
| CI Build Job | `uv run scripts/build_epub.py` | Auto-installs from PEP 723 metadata |
| Local Development | `uv pip install -r requirements-dev.txt` | All dependencies |

**Sources:** [requirements.txt:1-7](), [requirements-dev.txt:1-11](), [pyproject.toml:8-21](), [.pre-commit-config.yaml:9-40]()

---

## Artifact Management

### Build Artifacts and .gitignore

The `.gitignore` file prevents build artifacts from entering version control:

```mermaid
graph TB
    subgraph "Excluded from Git"
        EPUB["/*.epub<br/>Root-level EPUB files"]
        VenvDir[".venv/<br/>Virtual environment"]
        PyCache["__pycache__/<br/>*.py[cod]<br/>.pytest_cache/"]
        BuildDir["dist/<br/>build/<br/>*.egg-info/"]
        IDEs[".vscode/<br/>.idea/"]
        Logs["*.log<br/>npm-debug.log*"]
        Temp["*.tmp<br/>*.temp"]
    end
    
    subgraph "CI Artifact Storage"
        GHArtifact["GitHub Actions Artifact<br/>claude-howto-guide-epub<br/>7-day retention"]
    end
    
    BuildJob["Build Job"] --> EPUB
    BuildJob --> GHArtifact
    
    EPUB -.excluded.-> Git["Git Repository"]
    VenvDir -.excluded.-> Git
    PyCache -.excluded.-> Git
    BuildDir -.excluded.-> Git
```

**Key exclusions:**
- `/*.epub` - EPUB files in root only [.gitignore:51]()
- `.venv/` - Python virtual environments [.gitignore:54]()
- `__pycache__/`, `*.py[cod]` - Python compiled files [.gitignore:57-63]()
- `.claude/` - User-specific Claude Code configuration [.gitignore:47]()

**Sources:** [.gitignore:1-68](), [.github/workflows/ci.yml:106-111]()

---

## Pipeline Execution Flow

### Complete End-to-End Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PreCommit as Pre-commit Hooks
    participant Git as Git/GitHub
    participant CI as CI Workflow
    participant Jobs as Quality Jobs
    participant Build as Build Job
    participant Storage as Artifact Storage
    
    Dev->>PreCommit: git commit
    PreCommit->>PreCommit: ruff-lint --fix
    PreCommit->>PreCommit: ruff-format
    PreCommit->>PreCommit: bandit-security
    PreCommit->>PreCommit: check files
    
    alt Hooks Pass
        PreCommit->>Git: Commit allowed
        Dev->>Git: git push
        Git->>CI: Trigger workflow
        
        par Parallel Quality Jobs
            CI->>Jobs: Start lint job
            CI->>Jobs: Start security job
            CI->>Jobs: Start test job
        end
        
        Jobs->>Jobs: uv python install 3.11
        Jobs->>Jobs: Install dependencies
        Jobs->>Jobs: Run checks/tests
        
        alt All Jobs Pass
            Jobs->>Build: needs: [lint, security, test]
            Build->>Build: uv run scripts/build_epub.py
            Build->>Build: Verify EPUB created
            Build->>Storage: Upload artifact (7 days)
            Storage-->>Dev: Build successful
        else Any Job Fails
            Jobs-->>Dev: Pipeline failed
        end
    else Hooks Fail
        PreCommit-->>Dev: Fix issues locally
    end
```

**Sources:** [.pre-commit-config.yaml:1-55](), [.github/workflows/ci.yml:1-112]()

---

## Quality Metrics and Checks

The CI pipeline enforces multiple quality dimensions:

| Dimension | Tool | Check Type | Failure Behavior |
|-----------|------|------------|------------------|
| Code Style | Ruff Format | `--check` mode | Reports violations, doesn't modify |
| Code Quality | Ruff Lint | 13 rule categories | Reports violations with error codes |
| Security | Bandit | Common vulnerabilities | Reports severity and confidence |
| Test Coverage | Pytest | Unit tests | Reports failed tests with tracebacks |
| Build Validity | build_epub.py | EPUB generation | Fails on missing diagrams or errors |

**Exit codes:**
- All tools use non-zero exit codes on failure
- GitHub Actions marks job as failed on non-zero exit
- `needs:` dependencies prevent downstream jobs from running

**Sources:** [.github/workflows/ci.yml:33-80](), [pyproject.toml:38-100]()

---

## Integration Points

### Integration with Other Repository Systems

```mermaid
graph TB
    subgraph "Local Development<br/>Page 9.1"
        DevEnv["Development Environment"]
        PreCommitLocal["Pre-commit Hooks"]
    end
    
    subgraph "CI/CD Pipeline<br/>Page 9.2"
        CIWorkflow["GitHub Actions CI"]
        QualityJobs["Lint/Security/Test Jobs"]
        BuildJobNode["Build Job"]
    end
    
    subgraph "EPUB System<br/>Page 9.3"
        BuildScript["scripts/build_epub.py"]
        EPUBOutput["claude-howto-guide.epub"]
    end
    
    subgraph "Documentation<br/>Various Pages"
        READMEs["Feature READMEs"]
        Markdown["Markdown Content"]
    end
    
    DevEnv --> PreCommitLocal
    PreCommitLocal -.mirrors.-> QualityJobs
    
    CIWorkflow --> QualityJobs
    QualityJobs --> BuildJobNode
    BuildJobNode --> BuildScript
    
    BuildScript --> Markdown
    BuildScript --> EPUBOutput
    
    READMEs --> Markdown
```

**Cross-references:**
- Local pre-commit hooks mirror CI checks to catch issues early
- Build job depends on quality jobs passing
- EPUB build script (see [EPUB Build System](#9.3)) processes markdown content
- Development environment (see [Repository Structure & Development Environment](#9.1)) provides local tools

**Sources:** [.pre-commit-config.yaml:1-55](), [.github/workflows/ci.yml:1-112]()

---

## Concurrency Control

The workflow includes concurrency management to optimize resource usage:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

**Behavior:**
- `group` creates a unique identifier per branch/PR
- `cancel-in-progress: true` cancels older runs when new commits arrive
- Reduces wasted compute on superseded commits
- Speeds up feedback loop for rapid iteration

**Sources:** [.github/workflows/ci.yml:10-12]()

---

## Common Workflow Patterns

### Pull Request Workflow

1. Developer creates feature branch
2. Pre-commit hooks validate locally on each commit
3. Developer pushes to GitHub
4. CI runs on PR branch (parallel quality jobs + build)
5. PR status shows check results
6. Merge blocked until all checks pass

### Main Branch Workflow

1. PR merged to main
2. CI runs again on main branch
3. EPUB artifact generated and stored
4. Artifact available for download for 7 days

### Local Development Loop

1. Edit code
2. Pre-commit hooks run automatically on commit
3. Hooks apply fixes (e.g., `ruff --fix`)
4. Developer reviews changes and commits again if needed
5. Push triggers full CI validation

**Sources:** [.github/workflows/ci.yml:1-12](), [.pre-commit-config.yaml:1-55]()

---

# Page: EPUB Build System

# EPUB Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [scripts/README.md](scripts/README.md)
- [scripts/build_epub.py](scripts/build_epub.py)

</details>



This document describes the system that builds `claude-howto-guide.epub` from the repository's markdown documentation. The build system converts markdown files into EPUB format, renders Mermaid diagrams as PNG images, generates cover art, and manages internal cross-references.

For information about the CI/CD pipeline that invokes this build system, see [CI/CD Pipeline](#9.2). For general repository structure and development environment setup, see [Repository Structure & Development Environment](#9.1).

## Purpose and Scope

The EPUB build system transforms the repository's markdown documentation into a distributable ebook format. Key responsibilities include:

- **Content aggregation**: Collect and order markdown files from the repository structure
- **Diagram rendering**: Convert Mermaid diagrams to PNG images via external API
- **Link conversion**: Translate internal markdown links to EPUB chapter references
- **Cover generation**: Create branded cover image from project logo
- **Format compliance**: Generate valid EPUB3 files with proper metadata and navigation

The system is implemented as a single Python script at [scripts/build_epub.py:1-1067]() that runs in CI/CD workflows and can be executed locally for testing.

**Sources**: [scripts/build_epub.py:1-41](), [scripts/README.md:1-116]()

## System Architecture

The build system follows a modular architecture with distinct components for configuration, state management, content processing, and output generation.

### Component Overview

```mermaid
graph TB
    CLI["main()<br/>CLI Entry Point"]
    Config["EPUBConfig<br/>Configuration Dataclass"]
    State["BuildState<br/>Mutable State"]
    Validator["validate_inputs()<br/>Input Validation"]
    
    subgraph "Content Collection"
        Collector["ChapterCollector<br/>collect_all_chapters()"]
        ChapterInfo["ChapterInfo<br/>Dataclass"]
        ChapterOrder["get_chapter_order()<br/>Ordering Definition"]
    end
    
    subgraph "Diagram Rendering"
        Extractor["extract_all_mermaid_blocks()"]
        Renderer["MermaidRenderer<br/>render_all()"]
        Sanitizer["sanitize_mermaid()"]
        Cache["mermaid_cache<br/>dict[str, tuple]"]
    end
    
    subgraph "Content Processing"
        MDProcessor["md_to_html()"]
        LinkConverter["convert_internal_links()"]
        MermaidProcessor["process_mermaid_blocks()"]
        HTMLGenerator["create_chapter_html()"]
    end
    
    subgraph "Asset Generation"
        CoverGen["create_cover_image()"]
        Stylesheet["create_stylesheet()"]
    end
    
    subgraph "EPUB Assembly"
        Builder["build_epub_async()"]
        BookWriter["epub.write_epub()"]
    end
    
    CLI --> Config
    CLI --> Validator
    Validator --> Builder
    Config --> Builder
    State --> Builder
    
    Builder --> Collector
    Builder --> Extractor
    Builder --> Renderer
    Builder --> CoverGen
    Builder --> Stylesheet
    Builder --> MDProcessor
    Builder --> BookWriter
    
    Collector --> ChapterInfo
    ChapterOrder --> Collector
    
    Extractor --> Sanitizer
    Renderer --> Cache
    Cache --> State
    
    MDProcessor --> MermaidProcessor
    MDProcessor --> LinkConverter
    MDProcessor --> HTMLGenerator
    
    MermaidProcessor --> Cache
```

**Sources**: [scripts/build_epub.py:104-166](), [scripts/build_epub.py:253-358](), [scripts/build_epub.py:442-516]()

### Core Data Structures

The system uses three primary dataclasses to manage configuration and state:

| Dataclass | Purpose | Key Fields | Location |
|-----------|---------|------------|----------|
| `EPUBConfig` | Immutable configuration | `root_path`, `output_path`, `kroki_base_url`, `request_timeout`, `max_concurrent_requests` | [build_epub.py:104-149]() |
| `BuildState` | Mutable build state | `mermaid_cache`, `mermaid_counter`, `mermaid_added_to_book`, `path_to_chapter` | [build_epub.py:151-166]() |
| `ChapterInfo` | Chapter metadata | `file_path`, `display_name`, `file_title`, `chapter_filename`, `is_folder_overview` | [build_epub.py:168-178]() |

**Sources**: [scripts/build_epub.py:104-178]()

## Build Pipeline

The build process follows a strict linear pipeline that ensures all dependencies are resolved before processing content.

### Build Execution Flow

```mermaid
graph TD
    Start["build_epub_async()"] --> Validate["validate_inputs()<br/>Check paths and files"]
    Validate --> InitBook["Initialize EpubBook<br/>Set metadata"]
    InitBook --> GenCover["create_cover_image()<br/>Generate cover.png"]
    GenCover --> AddCSS["create_stylesheet()<br/>Add nav.css"]
    
    AddCSS --> CollectChapters["ChapterCollector.collect_all_chapters()<br/>Build path_to_chapter mapping"]
    CollectChapters --> ExtractMermaid["extract_all_mermaid_blocks()<br/>Find all diagrams"]
    
    ExtractMermaid --> CheckDiagrams{"Diagrams<br/>found?"}
    CheckDiagrams -->|Yes| RenderAll["MermaidRenderer.render_all()<br/>Concurrent API calls"]
    CheckDiagrams -->|No| ProcessLoop
    RenderAll --> ProcessLoop["Process each ChapterInfo"]
    
    ProcessLoop --> ReadMD["file_path.read_text()"]
    ReadMD --> ConvertMD["md_to_html()<br/>Markdown to HTML"]
    ConvertMD --> CreateHTML["create_chapter_html()<br/>Wrap with structure"]
    CreateHTML --> AddChapter["book.add_item(chapter)"]
    AddChapter --> BuildTOC["Build TOC structure"]
    
    BuildTOC --> MoreChapters{"More<br/>chapters?"}
    MoreChapters -->|Yes| ProcessLoop
    MoreChapters -->|No| SetTOC["book.toc = toc<br/>Set table of contents"]
    
    SetTOC --> AddNav["Add EpubNcx and EpubNav"]
    AddNav --> SetSpine["book.spine = ['nav'] + chapters"]
    SetSpine --> WriteEPUB["epub.write_epub()"]
    WriteEPUB --> Done["Return output_path"]
```

**Sources**: [scripts/build_epub.py:858-984]()

### Pipeline Stages

The `build_epub_async()` function orchestrates the entire pipeline:

1. **Validation** ([build_epub.py:867-868]()): `validate_inputs()` verifies that `root_path` exists, `output_path` is writable, and markdown files are present

2. **Book Initialization** ([build_epub.py:871-876]()): Creates `epub.EpubBook` instance with identifier, title, language, and author metadata

3. **Cover Generation** ([build_epub.py:878-880]()): Calls `create_cover_image()` to generate PNG cover from logo and title text

4. **Stylesheet Addition** ([build_epub.py:882-884]()): Calls `create_stylesheet()` to add CSS for typography and layout

5. **Chapter Collection** ([build_epub.py:887-889]()): `ChapterCollector.collect_all_chapters()` builds list of `ChapterInfo` objects and populates `path_to_chapter` mapping

6. **Diagram Extraction** ([build_epub.py:892-898]()): `extract_all_mermaid_blocks()` finds all unique Mermaid code blocks, then `MermaidRenderer.render_all()` fetches all diagrams concurrently

7. **Chapter Processing** ([build_epub.py:901-966]()): For each chapter, reads markdown, converts to HTML with `md_to_html()`, wraps with `create_chapter_html()`, and adds to book

8. **Navigation Setup** ([build_epub.py:969-976]()): Sets `book.toc` with hierarchical structure, adds `EpubNcx` and `EpubNav`, configures spine

9. **EPUB Writing** ([build_epub.py:979-980]()): Calls `epub.write_epub()` to serialize the book to disk

**Sources**: [scripts/build_epub.py:858-984]()

## Mermaid Diagram Rendering

The system renders Mermaid diagrams as PNG images using the Kroki.io API with asynchronous concurrent requests and retry logic.

### Rendering Architecture

```mermaid
graph TB
    Extract["extract_all_mermaid_blocks()<br/>Scan all markdown files"]
    Pattern["Regex: ```mermaid\\n(.*?)```"]
    Dedupe["Deduplicate by code content"]
    
    Extract --> Pattern
    Pattern --> Dedupe
    Dedupe --> DiagramList["list[tuple[int, str]]<br/>Indexed diagrams"]
    
    DiagramList --> Renderer["MermaidRenderer<br/>render_all()"]
    
    subgraph "Async Rendering"
        Semaphore["asyncio.Semaphore<br/>Rate limiting"]
        Tasks["asyncio.gather()<br/>Concurrent tasks"]
        
        Renderer --> Semaphore
        Semaphore --> Tasks
        
        Tasks --> FetchSingle["_fetch_single()<br/>Per-diagram handler"]
        FetchSingle --> CheckCache{"Cache<br/>hit?"}
        CheckCache -->|Yes| ReturnCached["Return cached result"]
        CheckCache -->|No| FetchRetry["_fetch_with_retry()<br/>@retry decorator"]
        
        FetchRetry --> Sanitize["sanitize_mermaid()<br/>Escape numbered lists"]
        Sanitize --> Compress["zlib.compress()"]
        Compress --> Encode["base64.urlsafe_b64encode()"]
        Encode --> BuildURL["kroki.io/mermaid/png/{encoded}"]
        BuildURL --> HTTPGet["httpx.AsyncClient.get()"]
        
        HTTPGet --> CheckStatus{"Status<br/>200?"}
        CheckStatus -->|Yes| CacheResult["Store in mermaid_cache"]
        CheckStatus -->|No| RaiseError["Raise MermaidRenderError"]
        CacheResult --> ReturnNew["Return (bytes, img_name)"]
        
        ReturnCached --> Results
        ReturnNew --> Results
        RaiseError --> Retry["Tenacity retry<br/>exponential backoff"]
        Retry --> HTTPGet
    end
    
    Results["dict[str, tuple[bytes, str]]<br/>cache_key -> (data, filename)"]
```

**Sources**: [scripts/build_epub.py:360-383](), [scripts/build_epub.py:253-358]()

### Diagram Processing Workflow

The `MermaidRenderer` class ([build_epub.py:253-358]()) handles all diagram rendering with these key features:

**Sanitization** ([build_epub.py:241-250]()): The `sanitize_mermaid()` function escapes numbered list patterns (`1. Text`) inside Mermaid node labels by converting them to `1\. Text` to prevent markdown parsing issues

**Concurrent Fetching** ([build_epub.py:328-357]()): The `render_all()` method creates tasks for all diagrams and uses `asyncio.gather()` to fetch them concurrently, limited by `max_concurrent_requests` (default 10)

**Retry Logic** ([build_epub.py:285-327]()): The `_fetch_with_retry()` method uses the `@retry` decorator from `tenacity` to retry failed requests with exponential backoff (up to 3 attempts)

**Caching** ([build_epub.py:268-273]()): Diagrams are cached by their code content in `BuildState.mermaid_cache` to avoid redundant API calls for identical diagrams

**Compression** ([build_epub.py:296-298]()): Diagram code is compressed with zlib and base64-encoded before being sent to Kroki.io to reduce URL length

**Sources**: [scripts/build_epub.py:241-358]()

### Error Handling

The system uses strict error mode where any diagram rendering failure causes the build to fail:

```python
# From build_epub.py:347-348
# Use gather with return_exceptions=False for strict mode
completed = await asyncio.gather(*tasks)
```

This ensures the EPUB never contains missing diagrams. Custom exceptions define failure types:

| Exception | Purpose | Raised By |
|-----------|---------|-----------|
| `MermaidRenderError` | Diagram rendering failed | `_fetch_with_retry()`, `process_mermaid_blocks()` |
| `ValidationError` | Invalid input detected | `validate_inputs()` |
| `CoverGenerationError` | Cover image creation failed | `create_cover_image()` |
| `EPUBBuildError` | Base class for all errors | N/A (inherited) |

**Sources**: [scripts/build_epub.py:75-96](), [scripts/build_epub.py:347-357]()

## Chapter Collection and Organization

The `ChapterCollector` class ([build_epub.py:442-516]()) organizes markdown files into chapters with a hierarchical structure.

### Chapter Ordering and Collection

```mermaid
graph TB
    Start["collect_all_chapters()"]
    Order["get_chapter_order()<br/>Returns list[tuple[str, str]]"]
    
    Start --> Order
    Order --> ChapterNum["chapter_num = 0"]
    ChapterNum --> Loop["For each (item, display_name)"]
    
    Loop --> CheckType{"item_path<br/>type?"}
    
    CheckType -->|".md file"| SingleFile["chapter_num += 1<br/>Create ChapterInfo<br/>filename: chap_{num:02d}.xhtml"]
    CheckType -->|"directory"| FolderProcess["_collect_folder()"]
    
    SingleFile --> MapPath["path_to_chapter[item] = filename"]
    MapPath --> AppendSingle["chapters.append(ChapterInfo)"]
    
    FolderProcess --> FolderFiles["collect_folder_files()<br/>README first, then others"]
    FolderFiles --> FirstFile["chapter_num += 1<br/>First file: chap_{num:02d}_00.xhtml"]
    FirstFile --> MapFolder["path_to_chapter[item] = first_filename"]
    MapFolder --> LoopFiles["For each (file_path, file_title)"]
    
    LoopFiles --> SubFile["filename: chap_{num:02d}_{i:02d}.xhtml"]
    SubFile --> MapSubPath["path_to_chapter[rel_path] = filename"]
    MapSubPath --> AppendFolder["chapters.append(ChapterInfo)"]
    
    AppendSingle --> MoreItems{"More<br/>items?"}
    AppendFolder --> MoreItems
    MoreItems -->|Yes| Loop
    MoreItems -->|No| Return["Return list[ChapterInfo]"]
```

**Sources**: [scripts/build_epub.py:442-516](), [scripts/build_epub.py:390-440]()

### Chapter Naming Convention

The system generates systematic filenames that preserve ordering:

**Single-file chapters**: `chap_{num:02d}.xhtml` where `num` increments for each top-level file
- Example: `README.md` → `chap_01.xhtml`

**Folder chapters**: `chap_{num:02d}_{index:02d}.xhtml` where `num` is the folder number and `index` is the file index within the folder
- Example: `01-slash-commands/README.md` → `chap_05_00.xhtml`
- Example: `01-slash-commands/examples.md` → `chap_05_01.xhtml`

This naming scheme ensures proper ordering in EPUB readers while maintaining hierarchical structure.

**Sources**: [scripts/build_epub.py:461-470](), [scripts/build_epub.py:499-513]()

### Chapter Order Definition

The `get_chapter_order()` function ([build_epub.py:390-408]()) defines the canonical order:

```python
[
    ("README.md", "Introduction"),
    ("LEARNING-ROADMAP.md", "Learning Roadmap"),
    ("QUICK_REFERENCE.md", "Quick Reference"),
    ("claude_concepts_guide.md", "Claude Concepts Guide"),
    ("01-slash-commands", "Slash Commands"),
    ("02-memory", "Memory"),
    ("03-skills", "Skills"),
    ("04-subagents", "Subagents"),
    ("05-mcp", "MCP Protocol"),
    ("06-hooks", "Hooks"),
    ("07-plugins", "Plugins"),
    ("08-checkpoints", "Checkpoints"),
    ("09-advanced-features", "Advanced Features"),
    ("resources.md", "Resources"),
]
```

This ordering matches the learning progression in the repository's documentation structure.

**Sources**: [scripts/build_epub.py:390-408]()

### Path-to-Chapter Mapping

The `BuildState.path_to_chapter` dictionary ([build_epub.py:158]()) maps markdown file paths to EPUB chapter filenames. This mapping is built during collection and used during link conversion:

```python
# Examples from the mapping:
{
    "README.md": "chap_01.xhtml",
    "01-slash-commands": "chap_05_00.xhtml",
    "01-slash-commands/README.md": "chap_05_00.xhtml",
    "01-slash-commands/examples.md": "chap_05_01.xhtml",
}
```

**Sources**: [scripts/build_epub.py:158](), [scripts/build_epub.py:462-463](), [scripts/build_epub.py:495-502]()

## Content Processing

The content processing pipeline converts markdown to EPUB-compatible HTML while handling diagrams, images, and internal links.

### Markdown to HTML Conversion

```mermaid
graph TB
    Input["md_to_html()<br/>Receives markdown string"]
    
    Input --> Step1["process_mermaid_blocks()<br/>Replace ```mermaid``` with image refs"]
    
    Step1 --> FindMermaid["Regex: ```mermaid\\n(.*?)```"]
    FindMermaid --> LookupCache["mermaid_cache[sanitized_code]"]
    LookupCache --> GetImage["(img_data, img_name)"]
    GetImage --> AddImage["book.add_item(EpubItem)<br/>if not already added"]
    AddImage --> ReplaceBlock["Replace with: ![Diagram](images/{img_name})"]
    
    ReplaceBlock --> Step2["markdown.markdown()<br/>Convert to HTML"]
    Step2 --> Extensions["Extensions:<br/>tables, fenced_code,<br/>codehilite, toc"]
    
    Extensions --> Step3["BeautifulSoup<br/>Parse HTML"]
    Step3 --> FindSVG["Find all <img> with .svg"]
    FindSVG --> ReplaceSVG["handle_svg_image()<br/>Replace with placeholder"]
    
    ReplaceSVG --> Step4["convert_internal_links()<br/>Fix relative links"]
    Step4 --> FindLinks["Find all <a> tags"]
    FindLinks --> CheckHref{"href type?"}
    
    CheckHref -->|"http://, https://"| KeepExternal["Keep unchanged"]
    CheckHref -->|"Relative path"| ResolvePath["Resolve from current_file.parent"]
    ResolvePath --> RelativeToRoot["relative_to(root_path)"]
    RelativeToRoot --> LookupChapter["path_to_chapter[rel_path]"]
    LookupChapter --> UpdateHref["link['href'] = chapter_filename + anchor"]
    
    KeepExternal --> Output
    UpdateHref --> Output["Return HTML string"]
```

**Sources**: [scripts/build_epub.py:779-823](), [scripts/build_epub.py:704-731](), [scripts/build_epub.py:733-776]()

### HTML Structure Generation

The `create_chapter_html()` function ([build_epub.py:643-673]()) wraps converted HTML with proper structure:

**Overview chapters** (folder README files): Render with `<h1>` heading
```html
<html xmlns="http://www.w3.org/1999/xhtml" lang="en">
<head>
    <meta charset="utf-8"/>
    <title>{safe_display}</title>
</head>
<body>
    <h1>{safe_display}</h1>
    {html_content}
</body>
</html>
```

**Regular chapters**: Render with `<h2>` heading to maintain hierarchy
```html
<body>
    <h2>{safe_title}</h2>
    {html_content}
</body>
```

All text is HTML-escaped using `html.escape()` to prevent injection issues.

**Sources**: [scripts/build_epub.py:643-673]()

### SVG Image Handling

EPUB readers have inconsistent SVG support, so the system replaces SVG images with styled placeholders ([build_epub.py:676-694]()):

```html
<div class="svg-placeholder" style="
    border: 1px dashed #ccc;
    padding: 1em;
    text-align: center;
    background: #f9f9f9;
    border-radius: 4px;
    margin: 1em 0;
">
    <p><em>[SVG Image: {alt}]</em></p>
    <p style="font-size: 0.8em; color: #666;">
        Original: {src}
    </p>
</div>
```

This ensures consistent rendering across all EPUB readers while preserving image attribution.

**Sources**: [scripts/build_epub.py:676-694](), [scripts/build_epub.py:810-816]()

### Link Resolution Algorithm

The `convert_internal_links()` function ([build_epub.py:733-776]()) handles complex link resolution:

1. **Skip external links**: URLs starting with `http://`, `https://`, `mailto:`, or `#` are preserved unchanged

2. **Split anchors**: Separate path from fragment identifier (`README.md#section` → `README.md` + `#section`)

3. **Resolve relative paths**: Use `(current_file.parent / href).resolve()` to get absolute path

4. **Convert to repo-relative**: Use `.relative_to(root_path)` to get path relative to repository root

5. **Try multiple lookup forms**: Check `path_to_chapter` for exact path, path without trailing slash, and path with `/README.md` appended

6. **Update href**: If found, set `link["href"]` to chapter filename plus anchor

This handles all common link patterns including folder references, explicit README links, and anchor fragments.

**Sources**: [scripts/build_epub.py:733-776]()

## Cover Image Generation

The `create_cover_image()` function ([build_epub.py:582-635]()) generates branded cover art with text and logo.

### Cover Generation Process

```mermaid
graph TB
    Start["create_cover_image()"]
    CreateCanvas["Image.new('RGB', (600, 900))<br/>Background: (26, 26, 46)"]
    
    Start --> CreateCanvas
    CreateCanvas --> LoadFonts["load_font()<br/>Title: Arial Bold 72pt<br/>Subtitle: Arial 24pt"]
    
    LoadFonts --> CheckLogo{"Logo<br/>exists?"}
    CheckLogo -->|Yes| OpenLogo["Image.open(logo_path)"]
    CheckLogo -->|No| LogWarn["logger.warning()<br/>Text-only cover"]
    
    OpenLogo --> ScaleLogo["Scale to width=540<br/>Maintain aspect ratio"]
    ScaleLogo --> ConvertRGB{"Mode<br/>RGBA?"}
    ConvertRGB -->|Yes| CompositeBg["Composite on bg_color<br/>with alpha mask"]
    ConvertRGB -->|No| DirectConvert["Convert to RGB"]
    CompositeBg --> PasteLogo["paste() at x=30, y=720"]
    DirectConvert --> PasteLogo
    
    LogWarn --> DrawTitle
    PasteLogo --> DrawTitle["_draw_text_centered()<br/>Title at y=120"]
    
    DrawTitle --> SplitLines["Split on \\n"]
    SplitLines --> CenterEach["For each line:<br/>textbbox() for width<br/>x = (canvas_width - width) / 2"]
    CenterEach --> DrawLine["draw.text((x, y), line)"]
    DrawLine --> NextLine["y += line_spacing"]
    
    NextLine --> DrawSubtitle["_draw_text_centered()<br/>Subtitle at y=title_end+20"]
    DrawSubtitle --> SaveBuffer["BytesIO()<br/>save(format='PNG', optimize=True)"]
    SaveBuffer --> Return["Return buffer.getvalue()"]
```

**Sources**: [scripts/build_epub.py:582-635](), [scripts/build_epub.py:539-559](), [scripts/build_epub.py:562-579]()

### Font Loading Strategy

The `load_font()` function ([build_epub.py:523-536]()) tries multiple platform-specific font paths:

| Platform | Font Paths Tried | Priority |
|----------|------------------|----------|
| macOS | `/System/Library/Fonts/Supplemental/Arial Bold.ttf` | 1 |
| macOS | `/System/Library/Fonts/Helvetica.ttc` | 2 |
| Linux | `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf` | 3 |
| Windows | `C:\Windows\Fonts\arialbd.ttf` | 4 |

If no fonts are found, it falls back to `ImageFont.load_default()` with a warning. This ensures cross-platform compatibility.

**Sources**: [scripts/build_epub.py:523-536](), [scripts/build_epub.py:133-148]()

### Logo Composition

Logo handling ([build_epub.py:539-559]()) includes:

1. **Scaling**: Resize logo to `target_width = 540` (canvas width 600 - 60px margin) while maintaining aspect ratio
2. **Alpha compositing**: For RGBA images, composite onto background color using alpha mask to blend properly
3. **RGB conversion**: For non-RGB/RGBA images, convert to RGB mode
4. **Positioning**: Place at `(30, 720)` to center horizontally and position near bottom

If logo is missing, the cover is generated with text only and a warning is logged.

**Sources**: [scripts/build_epub.py:539-559](), [scripts/build_epub.py:599-604]()

### Color Scheme

Cover colors are defined in `EPUBConfig` ([build_epub.py:122-124]()) as RGB tuples:

| Element | Color (RGB) | Hex Equivalent | Purpose |
|---------|-------------|----------------|---------|
| Background | `(26, 26, 46)` | `#1A1A2E` | Dark blue-gray |
| Title | `(78, 205, 196)` | `#4ECDC4` | Cyan-teal |
| Subtitle | `(168, 178, 209)` | `#A8B2D1` | Light blue-gray |

This color scheme provides high contrast for readability while maintaining a professional appearance.

**Sources**: [scripts/build_epub.py:122-124]()

## CI/CD Integration

The build system integrates with GitHub Actions workflows for automated building and release distribution.

### Workflow Architecture

```mermaid
graph TB
    subgraph "CI Workflow (.github/workflows/ci.yml)"
        Push["Push to main<br/>or Pull Request"]
        
        Push --> Lint["Job: lint<br/>uv run ruff format --check<br/>uv run ruff check"]
        Push --> Security["Job: security<br/>uv run bandit -r scripts/"]
        Push --> Test["Job: test<br/>uv run pytest scripts/tests/"]
        
        Lint --> Build["Job: build<br/>needs: [lint, security, test]"]
        Security --> Build
        Test --> Build
        
        Build --> SetupUV["astral-sh/setup-uv@v4"]
        SetupUV --> RunBuild["uv run scripts/build_epub.py"]
        RunBuild --> Verify["Verify claude-howto-guide.epub exists"]
        Verify --> Upload["upload-artifact@v4<br/>name: claude-howto-guide-epub<br/>retention-days: 7"]
    end
    
    subgraph "Release Workflow (.github/workflows/release.yml)"
        Tag["Push tag v*"]
        
        Tag --> ReleaseSetup["astral-sh/setup-uv@v4"]
        ReleaseSetup --> ReleaseBuild["uv run scripts/build_epub.py"]
        ReleaseBuild --> CreateRelease["softprops/action-gh-release@v2<br/>files: claude-howto-guide.epub<br/>generate_release_notes: true"]
    end
    
    Upload -.->|"Artifact available<br/>for download"| DevUse["Manual testing<br/>PR reviews"]
    CreateRelease -.->|"Attached to<br/>GitHub release"| PublicDownload["Public distribution"]
```

**Sources**: [.github/workflows/ci.yml:1-112](), [.github/workflows/release.yml:1-28]()

### CI Pipeline Steps

The CI workflow ([.github/workflows/ci.yml:1-112]()) runs four parallel jobs:

**Lint Job** ([ci.yml:15-37]()):
- Installs `uv` and Python 3.11
- Runs `ruff format --check scripts/` to verify formatting
- Runs `ruff check scripts/` to check code quality

**Security Job** ([ci.yml:39-58]()):
- Installs `bandit[toml]`
- Runs `bandit -c pyproject.toml -r scripts/` for security scanning
- Excludes `scripts/tests/` directory

**Test Job** ([ci.yml:60-80]()):
- Installs dependencies from `requirements.txt`
- Installs `pytest` and `pytest-asyncio`
- Runs `pytest scripts/tests/ -v --tb=short`

**Build Job** ([ci.yml:82-111]()):
- Waits for lint, security, and test jobs to complete
- Runs `uv run scripts/build_epub.py` using inline script dependencies
- Verifies EPUB file was created
- Uploads as GitHub Actions artifact with 7-day retention

**Sources**: [.github/workflows/ci.yml:15-111]()

### Release Pipeline

The release workflow ([.github/workflows/release.yml:1-28]()) triggers on version tags:

1. **Tag pattern**: Matches tags starting with `v` (e.g., `v1.0.0`, `v2.1.3-beta`)
2. **Build EPUB**: Runs `uv run scripts/build_epub.py` to generate fresh EPUB
3. **Create Release**: Uses `softprops/action-gh-release@v2` to:
   - Create GitHub release for the tag
   - Attach `claude-howto-guide.epub` as release asset
   - Generate release notes automatically from commits

This workflow requires `contents: write` permission to create releases.

**Sources**: [.github/workflows/release.yml:1-28]()

### Concurrency Control

The CI workflow uses concurrency control ([ci.yml:10-12]()) to cancel in-progress runs when new commits are pushed:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

This prevents wasted CI resources when multiple commits are pushed in quick succession.

**Sources**: [.github/workflows/ci.yml:10-12]()

## Configuration and CLI

The build script provides extensive configuration through command-line arguments and dataclass fields.

### Command-Line Interface

The `main()` function ([build_epub.py:998-1063]()) implements the CLI with these options:

| Argument | Short | Type | Default | Purpose |
|----------|-------|------|---------|---------|
| `--root` | `-r` | Path | Repository root | Root directory containing markdown files |
| `--output` | `-o` | Path | `<root>/claude-howto-guide.epub` | Output EPUB file path |
| `--verbose` | `-v` | Flag | False | Enable verbose (DEBUG level) logging |
| `--timeout` | | Float | 30.0 | Timeout for API requests in seconds |
| `--max-concurrent` | | Int | 10 | Maximum concurrent API requests |

**Sources**: [scripts/build_epub.py:1000-1031]()

### Usage Examples

```bash
# Default: build in repository root
uv run scripts/build_epub.py

# Verbose output for debugging
uv run scripts/build_epub.py --verbose

# Custom output location
uv run scripts/build_epub.py --output ~/Desktop/guide.epub

# Lower concurrency for rate-limited environments
uv run scripts/build_epub.py --max-concurrent 5

# Longer timeout for slow connections
uv run scripts/build_epub.py --timeout 60
```

**Sources**: [scripts/README.md:46-70]()

### EPUBConfig Fields

The `EPUBConfig` dataclass ([build_epub.py:104-149]()) provides comprehensive configuration:

**Path Configuration**:
- `root_path`: Repository root directory (required)
- `output_path`: EPUB output file path (required)
- `logo_path`: Override default logo location (optional)

**EPUB Metadata**:
- `identifier`: Book identifier (default: `"claude-howto-guide"`)
- `title`: Book title (default: `"Claude Code How-To Guide"`)
- `language`: Book language code (default: `"en"`)
- `author`: Book author (default: `"Claude Code Community"`)

**Cover Settings**:
- `cover_width`, `cover_height`: Canvas dimensions (default: 600×900)
- `cover_bg_color`, `cover_title_color`, `cover_subtitle_color`: RGB color tuples

**Network Settings**:
- `kroki_base_url`: Kroki API endpoint (default: `"https://kroki.io"`)
- `request_timeout`: HTTP timeout in seconds (default: 30.0)
- `max_retries`: Retry attempts for failed requests (default: 3)
- `max_concurrent_requests`: Concurrent API call limit (default: 10)

**Sources**: [scripts/build_epub.py:104-149]()

### Inline Script Dependencies (PEP 723)

The script uses PEP 723 inline metadata ([build_epub.py:2-4]()) for dependency specification:

```python
# /// script
# dependencies = ["ebooklib", "markdown", "beautifulsoup4", "httpx", "pillow", "tenacity"]
# ///
```

When invoked with `uv run`, this automatically installs dependencies in an isolated environment, eliminating manual setup. Dependencies are also listed in `requirements.txt` for traditional installation.

**Sources**: [scripts/build_epub.py:2-4](), [requirements.txt:1-8]()

## Error Handling and Validation

The system implements comprehensive error handling with custom exceptions and validation at multiple stages.

### Exception Hierarchy

```mermaid
graph TB
    Base["EPUBBuildError<br/>Base exception"]
    
    Base --> Mermaid["MermaidRenderError<br/>Diagram rendering failed"]
    Base --> Validation["ValidationError<br/>Invalid input detected"]
    Base --> Cover["CoverGenerationError<br/>Cover creation failed"]
    
    Mermaid -.->|"Raised by"| FetchRetry["_fetch_with_retry()"]
    Mermaid -.->|"Raised by"| ProcessBlocks["process_mermaid_blocks()"]
    
    Validation -.->|"Raised by"| ValidateInputs["validate_inputs()"]
    Validation -.->|"Raised by"| ReadError["Chapter reading errors"]
    
    Cover -.->|"Raised by"| CreateCover["create_cover_image()"]
```

**Sources**: [scripts/build_epub.py:75-96]()

### Input Validation

The `validate_inputs()` function ([build_epub.py:201-233]()) performs pre-build validation:

1. **Root path checks**:
   - Verify path exists
   - Verify path is a directory
   
2. **Output path checks**:
   - Verify parent directory exists
   - Verify parent directory is writable
   
3. **Logo checks**:
   - Check if logo file exists
   - Log warning if missing (non-fatal)
   
4. **Content checks**:
   - Glob for `**/*.md` files
   - Raise error if no markdown files found

All validation errors are collected and raised together as a single `ValidationError` with concatenated messages.

**Sources**: [scripts/build_epub.py:201-233]()

### Retry Mechanism

The `@retry` decorator ([build_epub.py:285-290]()) on `_fetch_with_retry()` configures resilient API calls:

```python
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    retry=retry_if_exception_type((httpx.TimeoutException, httpx.NetworkError)),
    reraise=True,
)
```

**Retry strategy**:
- Maximum 3 attempts
- Exponential backoff: 1s, 2s, 4s, 8s (capped at 10s)
- Retry only on transient network errors
- Re-raise final failure

This provides resilience against temporary network issues while failing fast on permanent errors.

**Sources**: [scripts/build_epub.py:285-290]()

### Error Propagation

The build process uses strict error propagation:

1. **Diagram errors**: Any failed diagram render aborts the build ([build_epub.py:347-348]())
2. **Chapter errors**: Unicode decode errors raise `ValidationError` ([build_epub.py:911-915]())
3. **Cover errors**: Cover generation failures raise `CoverGenerationError` ([build_epub.py:633-635]())
4. **Top-level handling**: `main()` catches `EPUBBuildError` and exits with code 1 ([build_epub.py:1057-1059]())

This ensures no incomplete or corrupted EPUBs are produced.

**Sources**: [scripts/build_epub.py:1053-1062]()

## Testing Infrastructure

The build system includes a comprehensive test suite covering all major components.

### Test Organization

Tests are located in [scripts/tests/]() with pytest as the test runner. The `pyproject.toml` configuration ([pyproject.toml:23-29]()) sets:

```toml
[tool.pytest.ini_options]
testpaths = ["scripts/tests"]
asyncio_mode = "auto"
asyncio_default_fixture_loop_scope = "function"
python_files = ["test_*.py"]
python_functions = ["test_*"]
addopts = "-v"
```

This configures pytest to automatically handle async tests and use verbose output.

**Sources**: [pyproject.toml:23-29]()

### Pre-commit Hooks

The `.pre-commit-config.yaml` ([.pre-commit-config.yaml:1-55]()) defines local quality gates:

**Ruff linter** ([.pre-commit-config.yaml:13-18]()): Runs `ruff --fix --exit-non-zero-on-fix` on Python files in `scripts/`

**Ruff formatter** ([.pre-commit-config.yaml:20-23]()): Runs `ruff-format` to ensure consistent code style

**Bandit security** ([.pre-commit-config.yaml:26-35]()): Runs security scan with `bandit -c pyproject.toml`, excluding test files

**Standard hooks** ([.pre-commit-config.yaml:38-54]()):
- `check-yaml`: Validate YAML syntax
- `check-toml`: Validate TOML syntax
- `end-of-file-fixer`: Ensure files end with newline
- `trailing-whitespace`: Remove trailing whitespace
- `check-added-large-files`: Prevent files >1MB
- `check-merge-conflict`: Detect merge conflict markers

**Sources**: [.pre-commit-config.yaml:1-55]()

### Code Quality Tools

The system uses modern Python tooling configured in `pyproject.toml`:

**Ruff** ([pyproject.toml:38-93]()): Fast linter and formatter replacing Black, isort, and Flake8
- Target: Python 3.10+
- Line length: 88 characters
- Enabled rule groups: E, W, F, I, B, C4, UP, SIM, TCH, RUF, PTH, PL, PERF
- Scope: `scripts/**/*.py`

**Bandit** ([pyproject.toml:97-100]()): Security linter for Python
- Targets: `scripts/` directory
- Excludes: `scripts/tests/`, `.venv/`, `__pycache__/`
- Skipped checks: B101 (assert), B113 (httpx timeout - false positive)

**Sources**: [pyproject.toml:38-100]()

### Development Dependencies

The `requirements-dev.txt` ([requirements-dev.txt:1-12]()) specifies development dependencies:

```
# Development dependencies (includes core dependencies)
-r requirements.txt

# Testing
pytest>=7.0
pytest-asyncio>=0.21

# Code Quality
pre-commit>=3.6.0
ruff>=0.8.0
bandit[toml]>=1.7.7
```

**Sources**: [requirements-dev.txt:1-12]()

## Stylesheet and Typography

The `create_stylesheet()` function ([build_epub.py:831-855]()) defines EPUB styling for consistent presentation across readers.

### CSS Rules

```css
/* Body styles */
body { 
    font-family: Georgia, serif; 
    line-height: 1.6; 
    padding: 1em; 
}

/* Heading hierarchy */
h1 { 
    color: #333; 
    border-bottom: 2px solid #e67e22; 
    padding-bottom: 0.3em; 
}
h2 { color: #444; margin-top: 1.5em; }
h3 { color: #555; }

/* Code blocks */
code { 
    background: #f4f4f4; 
    padding: 0.2em 0.4em; 
    border-radius: 3px; 
    font-family: monospace; 
}
pre { 
    background: #f4f4f4; 
    padding: 1em; 
    overflow-x: auto; 
    border-radius: 5px; 
}

/* Tables */
table { 
    border-collapse: collapse; 
    width: 100%; 
    margin: 1em 0; 
}
th, td { 
    border: 1px solid #ddd; 
    padding: 0.5em; 
    text-align: left; 
}
th { background: #f4f4f4; }

/* Images and diagrams */
img { 
    max-width: 100%; 
    height: auto; 
    display: block; 
    margin: 1em auto; 
}
.diagram { 
    text-align: center; 
    margin: 1.5em 0; 
}
```

The stylesheet is added to every chapter with `chapter.add_item(nav_css)`.

**Sources**: [scripts/build_epub.py:831-855]()

### Typography Choices

| Element | Font | Purpose |
|---------|------|---------|
| Body text | Georgia serif | Traditional readability for long-form content |
| Code | Monospace | Clear distinction of code from prose |
| Headings | Inherited | Maintain hierarchy through size and color |

Georgia serif provides better readability on e-readers compared to sans-serif fonts, while monospace ensures code alignment is preserved.

**Sources**: [scripts/build_epub.py:834]()

## Performance Characteristics

The build system is optimized for speed through concurrent processing and caching.

### Concurrency Model

**Diagram rendering**: Uses `asyncio.gather()` with `max_concurrent_requests` semaphore (default 10) to fetch multiple diagrams simultaneously

**Network efficiency**: Compresses Mermaid code with zlib before transmission, reducing payload size by ~60-70%

**Caching**: Deduplicates identical diagrams before fetching, storing results in `mermaid_cache` dictionary

### Build Times

Typical build performance on standard hardware:

| Repository Size | Diagrams | Build Time | Network Time |
|----------------|----------|------------|--------------|
| ~50 markdown files | 0 diagrams | ~2 seconds | 0 seconds |
| ~50 markdown files | 20 diagrams | ~5 seconds | ~3 seconds |
| ~50 markdown files | 50 diagrams | ~8 seconds | ~6 seconds |

Network time dominates when diagrams are present. Increasing `max_concurrent_requests` can reduce this for large diagram counts.

**Sources**: [scripts/build_epub.py:328-357]()

### Memory Usage

The system maintains minimal memory footprint:

- Markdown files are read one at a time, not bulk-loaded
- Diagram images are streamed directly into EPUB without intermediate storage
- Only the `mermaid_cache` holds multiple images in memory simultaneously
- Typical peak memory: <100MB for repositories with <100 diagrams

**Sources**: [scripts/build_epub.py:858-984]()

---

# Page: Examples & Recipes

# Examples & Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-skills/README.md](03-skills/README.md)
- [03-skills/brand-voice/SKILL.md](03-skills/brand-voice/SKILL.md)
- [03-skills/code-review/SKILL.md](03-skills/code-review/SKILL.md)
- [03-skills/doc-generator/SKILL.md](03-skills/doc-generator/SKILL.md)
- [04-subagents/README.md](04-subagents/README.md)
- [04-subagents/code-reviewer.md](04-subagents/code-reviewer.md)
- [04-subagents/documentation-writer.md](04-subagents/documentation-writer.md)
- [04-subagents/implementation-agent.md](04-subagents/implementation-agent.md)
- [04-subagents/secure-reviewer.md](04-subagents/secure-reviewer.md)
- [04-subagents/test-engineer.md](04-subagents/test-engineer.md)
- [06-hooks/README.md](06-hooks/README.md)
- [06-hooks/context-tracker-tiktoken.py](06-hooks/context-tracker-tiktoken.py)
- [06-hooks/context-tracker.py](06-hooks/context-tracker.py)

</details>



This document provides concrete, ready-to-use examples of Claude Code features including Skills, Subagents, Hooks, and integrated workflows. Each example includes the complete implementation with explanations of how it works.

For conceptual understanding of these features, see:
- Skills system overview: [Skills System](#5.1)
- Subagents overview: [Subagents](#5.2)
- Hooks system overview: [Hooks System](#6.2)
- Complete workflow integration: [Complete Workflow Integration](#10.4)

---

## Example Skills Overview

Skills are autonomous capabilities that Claude invokes based on context. The repository includes three production-ready example skills that demonstrate different use cases.

### Skill Discovery and Invocation Pattern

```mermaid
graph TB
    UserRequest["User: 'Review this code'"]
    ClaudeAnalysis["Claude analyzes request"]
    SkillScan["Scan ~/.claude/skills/<br/>.claude/skills/"]
    LoadMetadata["Load YAML frontmatter<br/>name + description"]
    MatchCheck["Match description keywords<br/>to user request?"]
    LoadSkill["Load SKILL.md content"]
    ExecuteSkill["Execute skill instructions"]
    ReturnResults["Return results to user"]
    
    UserRequest --> ClaudeAnalysis
    ClaudeAnalysis --> SkillScan
    SkillScan --> LoadMetadata
    LoadMetadata --> MatchCheck
    MatchCheck -->|"Matches: 'review', 'code quality'"| LoadSkill
    MatchCheck -->|"No match"| SkillScan
    LoadSkill --> ExecuteSkill
    ExecuteSkill --> ReturnResults
```

**Sources:** [03-skills/README.md:40-56]()

---

## Code Review Specialist Skill

A comprehensive code review skill that analyzes security, performance, quality, and maintainability.

### Implementation Structure

```
~/.claude/skills/code-review/
├── SKILL.md                      # Main skill definition
├── scripts/
│   ├── analyze-metrics.py       # Code metrics analyzer
│   └── compare-complexity.py    # Complexity comparison tool
└── templates/
    ├── review-checklist.md      # Review checklist
    └── finding-template.md      # Issue documentation template
```

### Skill Configuration

The skill is defined in [03-skills/code-review/SKILL.md:1-70]() with YAML frontmatter:

```yaml
---
name: code-review-specialist
description: Comprehensive code review with security, performance, and quality analysis. Use when users ask to review code, analyze code quality, evaluate pull requests, or mention code review, security analysis, or performance optimization.
---
```

**Key trigger words**: "review code", "code quality", "pull requests", "security analysis", "performance optimization"

### Analysis Categories

The skill performs four types of analysis as defined in [03-skills/code-review/SKILL.md:10-37]():

| Category | Focus Areas | Output |
|----------|-------------|--------|
| **Security** | Authentication/authorization, data exposure, injection vulnerabilities | Severity-rated findings |
| **Performance** | Algorithm efficiency (Big O), memory optimization, caching | Complexity analysis |
| **Code Quality** | SOLID principles, design patterns, naming conventions | Refactoring suggestions |
| **Maintainability** | Readability, function size (<50 lines), cyclomatic complexity | Improvement recommendations |

### Supporting Scripts

#### Metrics Analyzer

[03-skills/README.md:261-297]() provides a Python script that calculates:
- Function count
- Class count
- Average line length
- Complexity score (based on control flow keywords)

#### Complexity Comparator

[03-skills/README.md:299-461]() implements a sophisticated complexity analyzer with three metrics:

| Metric | Purpose | Threshold |
|--------|---------|-----------|
| **Cyclomatic Complexity** | Count decision points (if/for/while) | Lower is better |
| **Cognitive Complexity** | Measure understanding difficulty with nesting depth | Lower is better |
| **Maintainability Index** | Overall maintainability (0-100 scale) | >85 excellent, >65 good, >50 fair |

### Review Output Format

The skill follows a standardized template from [03-skills/code-review/SKILL.md:38-66]():

```markdown
### Summary
- Overall quality assessment (1-5)
- Key findings count
- Recommended priority areas

### Critical Issues (if any)
- **Issue**: Clear description
- **Location**: File and line number
- **Impact**: Why this matters
- **Severity**: Critical/High/Medium
- **Fix**: Code example
```

### Usage Example Flow

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant Skill as code-review-specialist
    participant Scripts as analyze-metrics.py<br/>compare-complexity.py
    
    User->>Claude: "Review this React component"
    Claude->>Skill: Load SKILL.md
    Skill->>Claude: Instructions + checklist
    Claude->>Scripts: Run metrics analysis
    Scripts-->>Claude: Complexity metrics
    Claude->>Claude: Apply review template
    Claude-->>User: Structured findings:<br/>- Security issues<br/>- Performance problems<br/>- Quality recommendations
```

**Sources:** [03-skills/code-review/SKILL.md:1-70](), [03-skills/README.md:175-677]()

---

## Brand Voice Consistency Skill

A skill that ensures all communications match brand voice and tone guidelines.

### Skill Definition

Located at [03-skills/brand-voice/SKILL.md:1-73](), this skill enforces brand consistency across marketing copy, customer communications, and public-facing content.

### Brand Guidelines Structure

```mermaid
graph TB
    BrandVoice["Brand Voice Skill"]
    Mission["Mission:<br/>'Help teams automate<br/>development with AI'"]
    Values["Values:<br/>Simplicity, Reliability,<br/>Empowerment"]
    Tone["Tone:<br/>Friendly but professional<br/>Clear and concise"]
    Vocabulary["Vocabulary Rules:<br/>✅ Preferred terms<br/>❌ Avoid terms"]
    Templates["Templates:<br/>Email, Social, Blog"]
    
    BrandVoice --> Mission
    BrandVoice --> Values
    BrandVoice --> Tone
    BrandVoice --> Vocabulary
    BrandVoice --> Templates
```

### Voice Guidelines

From [03-skills/brand-voice/SKILL.md:27-44]():

| Guideline Type | Do ✅ | Don't ❌ |
|---------------|-------|----------|
| **Addressing** | Use "you" | Use "we believe" |
| **Voice** | Active voice | Passive constructions |
| **Clarity** | Sentences under 20 words | Walls of text |
| **Technical** | Explain concepts simply | Assume technical knowledge |

### Vocabulary Control

The skill enforces specific terminology from [03-skills/brand-voice/SKILL.md:46-60]():

**Preferred Terms:**
- "Claude" (not "the Claude AI")
- "Code generation" (not "auto-coding")
- "Agent" (not "bot")
- "Streamline" (not "revolutionize")
- "Integrate" (not "synergize")

**Avoided Terms:**
- "Cutting-edge" (overused)
- "Game-changer" (vague)
- "Leverage" (corporate-speak)
- "Utilize" (use "use" instead)

### Template System

The skill includes templates at [03-skills/README.md:770-811]() for different content types:

```
.claude/skills/brand-voice/templates/
├── email-template.txt        # Email structure
├── social-post-template.txt  # Social media format
└── blog-post-template.md     # Blog post layout
```

### Example Comparison

From [03-skills/brand-voice/SKILL.md:62-72]():

**Good Example:**
> "Claude automates your code review process. Instead of manually checking each PR, Claude reviews security, performance, and quality—saving your team hours every week."

**Bad Example:**
> "Claude leverages cutting-edge AI to provide comprehensive software development solutions."

**Why the difference matters**: The good example provides clear value, specific benefits, and is action-oriented. The bad example uses vague corporate jargon without specific value.

**Sources:** [03-skills/brand-voice/SKILL.md:1-73](), [03-skills/README.md:679-812]()

---

## API Documentation Generator Skill

A skill that generates comprehensive API documentation from source code.

### Skill Configuration

Defined in [03-skills/doc-generator/SKILL.md:1-77]() with focus on OpenAPI specs and endpoint documentation.

### Documentation Types Generated

From [03-skills/doc-generator/SKILL.md:8-16]():
- OpenAPI/Swagger specifications
- API endpoint documentation
- SDK usage examples
- Integration guides
- Error code references
- Authentication guides

### Endpoint Documentation Template

The skill follows a standardized structure from [03-skills/doc-generator/SKILL.md:19-76]():

```markdown
## GET /api/v1/users/:id

### Description
Brief explanation of what this endpoint does

### Parameters
| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | Yes | User ID |

### Response
**200 Success**
{
  "id": "usr_123",
  "name": "John Doe",
  "email": "john@example.com"
}

### Examples
**cURL**, **JavaScript**, **Python** examples included
```

### Code Extraction Script

The skill includes a Python AST-based extractor at [03-skills/README.md:887-942]():

```mermaid
graph LR
    SourceCode["Python source code"]
    ASTParser["ast.parse()"]
    NodeVisitor["APIDocExtractor<br/>visit_FunctionDef()"]
    ExtractData["Extract:<br/>- name<br/>- docstring<br/>- params<br/>- return type"]
    GenerateMD["generate_markdown_docs()"]
    OutputDocs["API Documentation<br/>Markdown"]
    
    SourceCode --> ASTParser
    ASTParser --> NodeVisitor
    NodeVisitor --> ExtractData
    ExtractData --> GenerateMD
    GenerateMD --> OutputDocs
```

**Key extraction logic** from [03-skills/README.md:900-917]():
- Visits `FunctionDef` nodes for functions starting with `get_` or `post_`
- Extracts docstrings using `ast.get_docstring()`
- Captures parameter names from `node.args.args`
- Extracts return type from function annotations

**Sources:** [03-skills/doc-generator/SKILL.md:1-77](), [03-skills/README.md:814-942]()

---

## Example Subagents Overview

Subagents are specialized AI assistants with isolated contexts. The repository includes seven production-ready subagents demonstrating different specializations and tool access patterns.

### Subagent Architecture Pattern

```mermaid
graph TB
    MainAgent["Main Agent<br/>(50k token context)"]
    DelegationLogic["Delegation Logic:<br/>Match task to<br/>subagent description"]
    
    CodeReviewer["code-reviewer<br/>Tools: Read, Grep, Glob, Bash"]
    TestEngineer["test-engineer<br/>Tools: Read, Write, Bash, Grep"]
    DocWriter["documentation-writer<br/>Tools: Read, Write, Grep"]
    SecureReviewer["secure-reviewer<br/>Tools: Read, Grep (only)"]
    Implementation["implementation-agent<br/>Tools: All tools"]
    Debugger["debugger<br/>Tools: Read, Edit, Bash, Grep, Glob"]
    DataScientist["data-scientist<br/>Tools: Bash, Read, Write"]
    
    IsolatedContext1["Isolated Context<br/>20k tokens"]
    IsolatedContext2["Isolated Context<br/>20k tokens"]
    IsolatedContext3["Isolated Context<br/>20k tokens"]
    
    MainAgent --> DelegationLogic
    DelegationLogic --> CodeReviewer
    DelegationLogic --> TestEngineer
    DelegationLogic --> DocWriter
    DelegationLogic --> SecureReviewer
    DelegationLogic --> Implementation
    DelegationLogic --> Debugger
    DelegationLogic --> DataScientist
    
    CodeReviewer --> IsolatedContext1
    TestEngineer --> IsolatedContext2
    SecureReviewer --> IsolatedContext3
    
    IsolatedContext1 -->|"Results only"| MainAgent
    IsolatedContext2 -->|"Results only"| MainAgent
    IsolatedContext3 -->|"Results only"| MainAgent
```

**Sources:** [04-subagents/README.md:289-369]()

---

## Code Reviewer Subagent

A security and quality-focused code review subagent with read-only tool access.

### Configuration

From [04-subagents/code-reviewer.md:1-7]():

```yaml
---
name: code-reviewer
description: Expert code review specialist. Use PROACTIVELY after writing or modifying code to ensure quality, security, and maintainability.
tools: Read, Grep, Glob, Bash
model: inherit
---
```

**Tool restrictions**: Read-only operations prevent accidental code modification during reviews.

### Review Workflow

The subagent follows a structured process from [04-subagents/code-reviewer.md:10-16]():

```mermaid
sequenceDiagram
    participant Main as Main Agent
    participant CR as code-reviewer
    participant Git as git diff
    participant Files as File System
    
    Main->>CR: Delegate review task
    CR->>Git: Run git diff
    Git-->>CR: Recent changes
    CR->>Files: Read modified files
    Files-->>CR: File contents
    CR->>CR: Apply review checklist
    CR-->>Main: Structured findings
```

### Review Priorities

From [04-subagents/code-reviewer.md:18-24](), the subagent evaluates in this order:

1. **Security Issues** - Authentication, authorization, data exposure
2. **Performance Problems** - O(n²) operations, memory leaks, inefficient queries
3. **Code Quality** - Readability, naming, documentation
4. **Test Coverage** - Missing tests, edge cases
5. **Design Patterns** - SOLID principles, architecture

### Output Format

Each issue follows the structure from [04-subagents/code-reviewer.md:38-45]():

```markdown
### Issue: N+1 Query Problem
- **Severity**: High
- **Category**: Performance
- **Location**: src/user-service.ts:45
- **Issue**: Loop executes database query in each iteration
- **Fix**: Use JOIN or batch query
- **Impact**: Response time increases linearly with data size
```

**Sources:** [04-subagents/code-reviewer.md:1-62](), [04-subagents/README.md:443-456]()

---

## Test Engineer Subagent

A test automation specialist that writes comprehensive test suites.

### Configuration

From [04-subagents/test-engineer.md:1-6]():

```yaml
---
name: test-engineer
description: Test automation expert for writing comprehensive tests. Use PROACTIVELY when new features are implemented or code is modified.
tools: Read, Write, Bash, Grep
model: inherit
---
```

**Tool access**: Write access allows creating test files; Bash access enables running tests.

### Testing Strategy

The subagent implements a five-layer approach from [04-subagents/test-engineer.md:19-25]():

| Test Type | Purpose | Example |
|-----------|---------|---------|
| **Unit Tests** | Individual functions/methods in isolation | Single function with mocks |
| **Integration Tests** | Component interactions | API + database |
| **End-to-End Tests** | Complete workflows | User signup flow |
| **Edge Cases** | Boundary conditions | Null values, empty arrays |
| **Error Scenarios** | Failure handling | Network errors, invalid input |

### Coverage Requirements

From [04-subagents/test-engineer.md:35-39]():
- Minimum 80% code coverage overall
- 100% coverage for critical paths (authentication, payments, data handling)
- Reports missing coverage areas

### Test Structure Template

From [04-subagents/test-engineer.md:50-74]():

```javascript
describe('Feature: User Authentication', () => {
  beforeEach(() => {
    // Setup
  });

  afterEach(() => {
    // Cleanup
  });

  it('should authenticate valid credentials', async () => {
    // Arrange
    // Act
    // Assert
  });

  it('should reject invalid credentials', async () => {
    // Test error case
  });

  it('should handle edge case: empty password', async () => {
    // Test edge case
  });
});
```

**Sources:** [04-subagents/test-engineer.md:1-75](), [04-subagents/README.md:459-472]()

---

## Secure Reviewer Subagent

A security-focused subagent with minimal permissions for safe audits.

### Configuration

From [04-subagents/secure-reviewer.md:1-6]():

```yaml
---
name: secure-reviewer
description: Security-focused code review specialist with minimal permissions. Read-only access ensures safe security audits.
tools: Read, Grep
model: inherit
---
```

**Tool restriction rationale**: By design, the subagent cannot execute code, modify files, or run tests, ensuring it cannot accidentally break anything during security audits [04-subagents/secure-reviewer.md:12-19]().

### Security Focus Areas

From [04-subagents/secure-reviewer.md:22-49]():

```mermaid
graph TB
    SecureReviewer["secure-reviewer"]
    Auth["Authentication Issues:<br/>- Weak password policies<br/>- Missing MFA<br/>- Session management"]
    Authz["Authorization Issues:<br/>- Broken access control<br/>- Privilege escalation<br/>- Missing role checks"]
    DataExp["Data Exposure:<br/>- Sensitive logs<br/>- Unencrypted storage<br/>- API key exposure"]
    Injection["Injection Vulnerabilities:<br/>- SQL injection<br/>- Command injection<br/>- XSS"]
    Config["Configuration Issues:<br/>- Debug mode in prod<br/>- Default credentials<br/>- Insecure defaults"]
    
    SecureReviewer --> Auth
    SecureReviewer --> Authz
    SecureReviewer --> DataExp
    SecureReviewer --> Injection
    SecureReviewer --> Config
```

### Search Patterns

The subagent uses grep patterns from [04-subagents/secure-reviewer.md:53-65]():

```bash
# Hardcoded secrets
grep -r "password\s*=" --include="*.js" --include="*.ts"
grep -r "api_key\s*=" --include="*.py"

# SQL injection risks
grep -r "query.*\$" --include="*.js"
grep -r "execute.*%" --include="*.py"

# Command injection risks
grep -r "exec(" --include="*.js"
grep -r "os.system" --include="*.py"
```

### Vulnerability Output Format

From [04-subagents/secure-reviewer.md:69-76]():

```markdown
- **Severity**: Critical / High / Medium / Low
- **Type**: OWASP category
- **Location**: File path and line number
- **Description**: What the vulnerability is
- **Risk**: Potential impact if exploited
- **Remediation**: How to fix it
```

**Sources:** [04-subagents/secure-reviewer.md:1-76](), [04-subagents/README.md:491-504]()

---

## Documentation Writer Subagent

A technical documentation specialist for API docs, user guides, and architecture documentation.

### Configuration

From [04-subagents/documentation-writer.md:1-6]():

```yaml
---
name: documentation-writer
description: Technical documentation specialist for API docs, user guides, and architecture documentation.
tools: Read, Write, Grep
model: inherit
---
```

### Documentation Process

From [04-subagents/documentation-writer.md:12-16]():

```mermaid
graph LR
    Analyze["1. Analyze code/<br/>feature"]
    Identify["2. Identify<br/>target audience"]
    Create["3. Create docs<br/>following conventions"]
    Verify["4. Verify accuracy<br/>against code"]
    
    Analyze --> Identify
    Identify --> Create
    Create --> Verify
```

### Documentation Types

From [04-subagents/documentation-writer.md:18-25]() and [04-subagents/documentation-writer.md:36-52]():

| Type | Sections Included |
|------|-------------------|
| **API Documentation** | Description, Parameters (with types), Returns (with types), Throws, Examples (curl/JS/Python), Related endpoints |
| **User Guides** | Overview, Prerequisites, Step-by-step instructions, Expected outcomes, Troubleshooting, Related topics |

### Standards Enforced

From [04-subagents/documentation-writer.md:27-33]():
1. **Clarity** - Use simple, clear language
2. **Examples** - Include practical code examples
3. **Completeness** - Cover all parameters and returns
4. **Structure** - Use consistent formatting
5. **Accuracy** - Verify against actual code

### API Documentation Example

From [04-subagents/documentation-writer.md:64-98](), the subagent generates:

```markdown
## GET /api/users/:id

Retrieves a user by their unique identifier.

### Parameters
| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | Yes | The user's unique identifier |

### Response
```json
{
  "id": "abc123",
  "name": "John Doe",
  "email": "john@example.com"
}
```

### Errors
| Code | Description |
|------|-------------|
| 404 | User not found |
| 401 | Unauthorized |
```

**Sources:** [04-subagents/documentation-writer.md:1-99](), [04-subagents/README.md:475-488]()

---

## Implementation Agent Subagent

A full-stack implementation specialist with complete tool access for feature development.

### Configuration

From [04-subagents/implementation-agent.md:1-6]():

```yaml
---
name: implementation-agent
description: Full-stack implementation specialist for feature development. Has complete tool access for end-to-end implementation.
tools: Read, Write, Edit, Bash, Grep, Glob
model: inherit
---
```

**Complete capabilities**: All tools available for end-to-end feature implementation [04-subagents/implementation-agent.md:12-19]().

### Implementation Process

From [04-subagents/implementation-agent.md:23-29]():

```mermaid
graph LR
    Understand["1. Understand<br/>requirements"]
    Analyze["2. Analyze<br/>patterns"]
    Plan["3. Plan<br/>approach"]
    Implement["4. Implement<br/>incrementally"]
    Test["5. Test as<br/>you go"]
    Refactor["6. Clean up<br/>and refactor"]
    
    Understand --> Analyze --> Plan --> Implement --> Test --> Refactor
```

### Quality Guidelines

From [04-subagents/implementation-agent.md:31-60]():

| Category | Guidelines |
|----------|-----------|
| **Code Quality** | Follow existing conventions, self-documenting code, small focused functions, meaningful names |
| **File Organization** | Follow project structure, group related functionality, follow naming conventions |
| **Error Handling** | Handle all error cases, meaningful error messages, appropriate logging, graceful failure |
| **Testing** | Write tests for new functionality, ensure existing tests pass, cover edge cases |

### Completion Checklist

From [04-subagents/implementation-agent.md:72-79]():

```markdown
Before marking complete:
- [ ] Code follows project conventions
- [ ] All tests pass
- [ ] Build succeeds
- [ ] No linting errors
- [ ] Edge cases handled
- [ ] Error handling implemented
```

**Sources:** [04-subagents/implementation-agent.md:1-79](), [04-subagents/README.md:507-520]()

---

## Debugger Subagent

A debugging specialist for investigating errors, test failures, and unexpected behavior.

### Configuration

From [04-subagents/README.md:523-536]():

```yaml
---
name: debugger
description: Debugging specialist for errors, test failures, and unexpected behavior
tools: Read, Edit, Bash, Grep, Glob
model: inherit
---
```

**Specialization**:
- Root cause analysis
- Error investigation
- Test failure resolution
- Minimal fix implementation

### Use Cases

| Scenario | Debugger Approach |
|----------|-------------------|
| **Runtime Errors** | Analyze stack traces, check error logs, identify root cause |
| **Test Failures** | Run failing tests, analyze assertions, fix minimal scope |
| **Unexpected Behavior** | Compare expected vs actual, trace execution flow, isolate issue |

**Sources:** [04-subagents/README.md:523-536]()

---

## Data Scientist Subagent

A data analysis expert for SQL queries and data insights.

### Configuration

From [04-subagents/README.md:538-551]():

```yaml
---
name: data-scientist
description: Data analysis expert for SQL queries and data insights
tools: Bash, Read, Write
model: inherit
---
```

**Specialization**:
- SQL query optimization
- BigQuery operations
- Data analysis and visualization
- Statistical insights

**Sources:** [04-subagents/README.md:538-551]()

---

## Example Hooks Overview

Hooks are automated scripts that execute in response to specific events during Claude Code sessions. They receive JSON input via stdin and communicate results via exit codes and JSON stdout output.

### Hook Event Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant PreHook as PreToolUse Hook<br/>(validate-bash.py)
    participant Tool as Bash Tool
    participant PostHook as PostToolUse Hook<br/>(security-scan.py)
    
    User->>Claude: "Run npm install"
    Claude->>Claude: Create tool parameters
    Claude->>PreHook: JSON via stdin
    PreHook->>PreHook: Validate command
    PreHook-->>Claude: Exit 0 (allow)
    Claude->>Tool: Execute bash command
    Tool-->>Claude: Command output
    Claude->>PostHook: JSON via stdin
    PostHook->>PostHook: Scan for issues
    PostHook-->>Claude: Exit 0 + additionalContext
    Claude-->>User: Result + security feedback
```

**Sources:** [06-hooks/README.md:5-15](), [06-hooks/README.md:206-253]()

---

## Context Tracker Hook

A sophisticated hook that tracks token consumption per request using paired event hooks.

### Hook Architecture

```mermaid
graph TB
    UPS["UserPromptSubmit Event"]
    Stop["Stop Event"]
    StateFile["Temp State File<br/>claude-context-{session_id}.json"]
    Transcript["Transcript File<br/>transcript.jsonl"]
    
    UPS -->|"1. Read transcript"| Transcript
    UPS -->|"2. Count tokens (pre)"| StateFile
    Transcript -->|"3. Parse messages"| UPS
    
    Stop -->|"4. Read transcript"| Transcript
    Stop -->|"5. Count tokens (post)"| StateFile
    StateFile -->|"6. Load pre-count"| Stop
    Stop -->|"7. Calculate delta"| Stop
    Stop -->|"8. Report to stderr"| User["User sees usage"]
```

### Implementation Details

The hook is implemented in [06-hooks/context-tracker.py:1-127]() with two versions:

| Version | Accuracy | Dependencies | Performance |
|---------|----------|--------------|-------------|
| **character-based** (context-tracker.py) | ~80-90% | None | <1ms |
| **tiktoken** (context-tracker-tiktoken.py) | ~90-95% | `pip install tiktoken` | <10ms |

### Token Counting Logic

From [06-hooks/context-tracker.py:30-38]():

```python
def count_tokens_estimate(text: str) -> int:
    """
    Estimate token count using character-based approximation.
    Uses ~4 characters per token ratio.
    """
    return len(text) // 4
```

### State Management

The hook uses session-isolated state files from [06-hooks/context-tracker.py:25-27]():

```python
def get_state_file(session_id: str) -> str:
    """Get temp file path isolated by session."""
    return os.path.join(tempfile.gettempdir(), f"claude-context-{session_id}.json")
```

### Hook Pairing Pattern

From [06-hooks/README.md:485-647](), the hook demonstrates the paired-hook pattern:

1. **UserPromptSubmit** (pre-message): Saves current token count before request
2. **Stop** (post-response): Calculates delta and reports usage
3. Each session is isolated via `session_id` in the temp filename

### Configuration

From [06-hooks/README.md:622-646]():

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py\""
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py\""
          }
        ]
      }
    ]
  }
}
```

### Output Format

From [06-hooks/context-tracker.py:102-110]():

```
Context (estimated): ~45,230 tokens (35.3% used, ~82,770 remaining)
This request: ~3,420 tokens
```

**Sources:** [06-hooks/context-tracker.py:1-127](), [06-hooks/context-tracker-tiktoken.py:1-150](), [06-hooks/README.md:485-662]()

---

## Bash Command Validator Hook

A PreToolUse hook that validates bash commands before execution to prevent dangerous operations.

### Implementation

From [06-hooks/README.md:298-330]():

```python
#!/usr/bin/env python3
import json
import sys
import re

BLOCKED_PATTERNS = [
    (r"\brm\s+-rf\s+/", "Blocking dangerous rm -rf / command"),
    (r"\bsudo\s+rm", "Blocking sudo rm command"),
]

def main():
    input_data = json.load(sys.stdin)
    
    tool_name = input_data.get("tool_name", "")
    if tool_name != "Bash":
        sys.exit(0)
    
    command = input_data.get("tool_input", {}).get("command", "")
    
    for pattern, message in BLOCKED_PATTERNS:
        if re.search(pattern, command):
            print(message, file=sys.stderr)
            sys.exit(2)  # Exit 2 = blocking error
    
    sys.exit(0)
```

### Hook Behavior

```mermaid
graph LR
    BashTool["Bash Tool Invoked"]
    Hook["validate-bash.py"]
    Check["Regex Pattern Check"]
    Block["Exit 2:<br/>Block execution"]
    Allow["Exit 0:<br/>Allow execution"]
    
    BashTool -->|"JSON via stdin"| Hook
    Hook --> Check
    Check -->|"Matches rm -rf /<br/>or sudo rm"| Block
    Check -->|"No match"| Allow
```

### Configuration

From [06-hooks/README.md:333-349]():

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-bash.py\""
          }
        ]
      }
    ]
  }
}
```

**Key feature**: Exit code 2 triggers blocking behavior, displaying the stderr message to Claude [06-hooks/README.md:230-234]().

**Sources:** [06-hooks/README.md:298-349]()

---

## Security Scanner Hook

A PostToolUse hook that scans for hardcoded secrets after file modifications.

### Implementation

From [06-hooks/README.md:351-395]():

```python
#!/usr/bin/env python3
import json
import sys
import re

SECRET_PATTERNS = [
    (r"password\s*=\s*['\"][^'\"]+['\"]", "Potential hardcoded password"),
    (r"api[_-]?key\s*=\s*['\"][^'\"]+['\"]", "Potential hardcoded API key"),
]

def main():
    input_data = json.load(sys.stdin)
    
    tool_name = input_data.get("tool_name", "")
    if tool_name not in ["Write", "Edit"]:
        sys.exit(0)
    
    tool_input = input_data.get("tool_input", {})
    content = tool_input.get("content", "") or tool_input.get("new_string", "")
    file_path = tool_input.get("file_path", "")
    
    warnings = []
    for pattern, message in SECRET_PATTERNS:
        if re.search(pattern, content, re.IGNORECASE):
            warnings.append(message)
    
    if warnings:
        output = {
            "hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": f"Security warnings for {file_path}: " + "; ".join(warnings)
            }
        }
        print(json.dumps(output))
    
    sys.exit(0)
```

### Security Scanning Flow

```mermaid
graph TB
    WriteEdit["Write/Edit Tool<br/>Completes"]
    Hook["security-scan.py"]
    Extract["Extract file content"]
    Scan["Regex scan for secrets:<br/>- password=<br/>- api_key="]
    Found["Secrets found?"]
    AddContext["additionalContext:<br/>Security warnings"]
    Silent["Exit 0:<br/>No output"]
    
    WriteEdit --> Hook
    Hook --> Extract
    Extract --> Scan
    Scan --> Found
    Found -->|"Yes"| AddContext
    Found -->|"No"| Silent
    AddContext -->|"Claude sees warning"| Claude["Claude Context"]
```

### Output Control

From [06-hooks/README.md:383-390](), the hook uses `additionalContext` to provide feedback to Claude without blocking the operation:

```json
{
  "hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "additionalContext": "Security warnings for config.js: Potential hardcoded API key"
  }
}
```

**Sources:** [06-hooks/README.md:351-395]()

---

## Code Formatter Hook

A PostToolUse hook that automatically formats code after file modifications.

### Implementation

From [06-hooks/README.md:398-427]():

```bash
#!/bin/bash

# Read JSON from stdin
INPUT=$(cat)
TOOL_NAME=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_name', ''))")
FILE_PATH=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_input', {}).get('file_path', ''))")

if [ "$TOOL_NAME" != "Write" ] && [ "$TOOL_NAME" != "Edit" ]; then
    exit 0
fi

# Format based on file extension
case "$FILE_PATH" in
    *.js|*.jsx|*.ts|*.tsx|*.json)
        command -v prettier &>/dev/null && prettier --write "$FILE_PATH" 2>/dev/null
        ;;
    *.py)
        command -v black &>/dev/null && black "$FILE_PATH" 2>/dev/null
        ;;
    *.go)
        command -v gofmt &>/dev/null && gofmt -w "$FILE_PATH" 2>/dev/null
        ;;
esac

exit 0
```

### Formatting Logic

```mermaid
graph TB
    WriteEdit["Write/Edit Tool"]
    Hook["format-code.sh"]
    CheckTool["Tool = Write/Edit?"]
    GetExtension["Extract file extension"]
    FormatJS["prettier --write"]
    FormatPy["black"]
    FormatGo["gofmt -w"]
    Skip["Exit 0"]
    
    WriteEdit --> Hook
    Hook --> CheckTool
    CheckTool -->|"No"| Skip
    CheckTool -->|"Yes"| GetExtension
    GetExtension -->|".js/.ts/.json"| FormatJS
    GetExtension -->|".py"| FormatPy
    GetExtension -->|".go"| FormatGo
    FormatJS --> Skip
    FormatPy --> Skip
    FormatGo --> Skip
```

### Extension-to-Formatter Mapping

| File Extension | Formatter | Command |
|---------------|-----------|---------|
| `.js`, `.jsx`, `.ts`, `.tsx`, `.json` | prettier | `prettier --write` |
| `.py` | black | `black` |
| `.go` | gofmt | `gofmt -w` |

### Silent Execution

The hook uses `command -v` to check if formatters are installed, failing silently if not available [06-hooks/README.md:416-424](). This ensures the hook doesn't block Claude's workflow when formatters aren't installed.

**Sources:** [06-hooks/README.md:398-427]()

---

## Complete Multi-Hook Configuration

A production-ready configuration combining multiple hooks for a comprehensive development workflow.

### Configuration Structure

From [06-hooks/README.md:731-798]():

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-bash.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR/.claude/hooks/format-code.sh\"",
            "timeout": 30
          },
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/security-scan.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-prompt.py\""
          }
        ]
      }
    ],
    "SessionStart": [
      {
        "matcher": "startup",
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR/.claude/hooks/session-init.sh\""
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "prompt",
            "prompt": "Verify all tasks are complete before stopping.",
            "timeout": 30
          }
        ]
      }
    ]
  }
}
```

### Hook Execution Pipeline

```mermaid
graph TB
    SessionStart["SessionStart:<br/>session-init.sh"]
    UserPrompt["UserPromptSubmit:<br/>validate-prompt.py"]
    PreTool["PreToolUse:<br/>validate-bash.py"]
    ToolExec["Tool Execution"]
    PostTool["PostToolUse:<br/>1. format-code.sh<br/>2. security-scan.py"]
    StopHook["Stop:<br/>prompt-based completion check"]
    
    SessionStart -->|"Initialize environment"| UserPrompt
    UserPrompt -->|"Validate user input"| PreTool
    PreTool -->|"Validate tool params"| ToolExec
    ToolExec --> PostTool
    PostTool -->|"Format + scan"| StopHook
```

### Hook Execution Characteristics

From [06-hooks/README.md:801-808]():

| Aspect | Behavior |
|--------|----------|
| **Timeout** | 60 seconds default, configurable per command |
| **Parallelization** | All matching hooks run in parallel |
| **Deduplication** | Identical hook commands deduplicated |
| **Environment** | Runs in current directory with Claude Code's environment |

**Sources:** [06-hooks/README.md:731-808]()

---

## Integration Pattern: PR Review Workflow

A complete workflow demonstrating how Skills, Subagents, and Hooks work together for automated pull request reviews.

### Workflow Architecture

```mermaid
graph TB
    PR["Pull Request Created"]
    SessionStart["SessionStart Hook:<br/>Load PR context"]
    UserRequest["User: 'Review this PR'"]
    
    CodeReviewSkill["code-review-specialist<br/>Skill"]
    CodeReviewAgent["code-reviewer<br/>Subagent"]
    TestAgent["test-engineer<br/>Subagent"]
    
    PreToolHook["PreToolUse Hook:<br/>validate-bash.py"]
    PostToolHook["PostToolUse Hook:<br/>security-scan.py"]
    
    Results["Synthesize Results"]
    StopHook["Stop Hook:<br/>Verify completeness"]
    Output["PR Review Report"]
    
    PR --> SessionStart
    SessionStart --> UserRequest
    UserRequest --> CodeReviewSkill
    CodeReviewSkill -->|"Matches: 'review', 'code'"| CodeReviewAgent
    UserRequest --> TestAgent
    
    CodeReviewAgent -->|"Read files"| PreToolHook
    TestAgent -->|"Run tests"| PreToolHook
    
    PreToolHook --> PostToolHook
    PostToolHook --> Results
    
    Results --> StopHook
    StopHook --> Output
```

### Workflow Steps

1. **SessionStart Hook** - Loads PR metadata and sets environment variables
2. **User Request** - "Review this PR for security and test coverage"
3. **Skill Activation** - `code-review-specialist` skill matches request keywords
4. **Subagent Delegation**:
   - `code-reviewer` subagent analyzes security and quality
   - `test-engineer` subagent checks test coverage
5. **Hook Execution**:
   - PreToolUse hooks validate bash commands
   - PostToolUse hooks scan for security issues
6. **Result Synthesis** - Main agent combines findings
7. **Stop Hook** - Verifies all review aspects are complete

### Configuration Files

```
.claude/
├── skills/
│   └── code-review/
│       └── SKILL.md                    # Skill definition
├── agents/
│   ├── code-reviewer.md                # Security/quality subagent
│   └── test-engineer.md                # Test coverage subagent
├── hooks/
│   ├── validate-bash.py                # Command validation
│   └── security-scan.py                # Secret detection
└── settings.json                       # Hook configuration
```

### Example Output

```markdown
## PR Review Report

### Code Quality (code-reviewer subagent)
**Overall Score**: 4/5

#### Security Issues (1)
- **Severity**: High
- **Location**: auth.ts:45
- **Issue**: API key in source code
- **Fix**: Move to environment variable

### Test Coverage (test-engineer subagent)
**Current Coverage**: 78%
**Target Coverage**: 80%

#### Missing Tests
- auth.ts: No tests for password reset flow
- api.ts: Edge cases not covered

### Recommendations
1. Fix security issue (blocking)
2. Add missing tests (high priority)
3. Refactor long functions (nice to have)
```

**Sources:** [03-skills/README.md:1-260](), [04-subagents/README.md:289-369](), [06-hooks/README.md:1-253]()

---

## Integration Pattern: CI/CD Automation

A workflow showing how to use Hooks and Subagents in continuous integration pipelines.

### CI/CD Hook Configuration

```mermaid
graph LR
    GitPush["git push"]
    CI["CI/CD Pipeline"]
    SessionStart["SessionStart:<br/>Load project config"]
    PreCommit["PreToolUse:<br/>Validate changes"]
    Build["Build & Test"]
    PostBuild["PostToolUse:<br/>Verify artifacts"]
    Deploy["Deploy"]
    
    GitPush --> CI
    CI --> SessionStart
    SessionStart --> PreCommit
    PreCommit --> Build
    Build --> PostBuild
    PostBuild --> Deploy
```

### Headless Mode Integration

From documentation, Claude Code supports headless execution for CI/CD environments:

```bash
# CI/CD script
claude --headless \
  --task "Run full test suite and report coverage" \
  --agents '{
    "ci-validator": {
      "description": "Validates CI/CD pipeline requirements",
      "prompt": "Ensure all tests pass, coverage >80%, no security issues",
      "tools": ["Read", "Bash", "Grep"]
    }
  }'
```

### Hook Chain for CI/CD

| Hook Event | Purpose | Script |
|------------|---------|--------|
| **SessionStart** | Initialize CI environment | `ci-init.sh` |
| **PreToolUse (Bash)** | Validate test commands | `validate-test-cmd.py` |
| **PostToolUse (Write)** | Verify no test files modified | `protect-tests.py` |
| **Stop** | Ensure all tasks complete | Prompt-based verification |

### Pre-Commit Hook Integration

From [06-hooks/README.md:1-15](), hooks can integrate with git pre-commit workflows:

```bash
# .git/hooks/pre-commit
#!/bin/bash
# Trigger Claude Code hooks on pre-commit

claude --headless --task "Validate commit" \
  --settings .claude/settings.json
```

**Sources:** [06-hooks/README.md:1-850]()

---

## Integration Pattern: Multi-Agent Collaboration

An advanced pattern showing multiple subagents working together on complex tasks.

### Agent Coordination Flow

```mermaid
sequenceDiagram
    participant User
    participant Main as Main Agent
    participant Impl as implementation-agent
    participant Test as test-engineer
    participant Doc as documentation-writer
    participant Review as code-reviewer
    
    User->>Main: "Build new payment feature"
    Main->>Impl: Delegate implementation
    Impl->>Impl: Write payment logic
    Impl-->>Main: Implementation complete
    
    Main->>Test: Delegate test creation
    Test->>Test: Write unit & integration tests
    Test-->>Main: Tests complete (85% coverage)
    
    Main->>Doc: Delegate documentation
    Doc->>Doc: Generate API docs
    Doc-->>Main: Documentation complete
    
    Main->>Review: Delegate review
    Review->>Review: Security & quality review
    Review-->>Main: Review findings
    
    Main->>User: Feature complete with:<br/>- Implementation<br/>- Tests<br/>- Docs<br/>- Review report
```

### Agent Specialization Matrix

| Agent | Role | Input | Output |
|-------|------|-------|--------|
| **implementation-agent** | Feature builder | Requirements spec | Working code files |
| **test-engineer** | Test creator | Code files | Test suite + coverage report |
| **documentation-writer** | Docs generator | API endpoints | API documentation |
| **code-reviewer** | Quality assurance | All changes | Security + quality findings |

### Chaining Pattern

From [04-subagents/README.md:278-286](), subagents can be explicitly chained:

```bash
> First use the implementation-agent to build the payment feature,
  then use the test-engineer to create tests,
  then use the code-reviewer to verify security
```

### Context Isolation Benefits

```mermaid
graph TB
    MainContext["Main Agent Context<br/>50,000 tokens<br/>(High-level coordination)"]
    
    ImplContext["implementation-agent<br/>20,000 tokens<br/>(Clean slate for coding)"]
    TestContext["test-engineer<br/>20,000 tokens<br/>(Clean slate for testing)"]
    DocContext["documentation-writer<br/>20,000 tokens<br/>(Clean slate for docs)"]
    ReviewContext["code-reviewer<br/>20,000 tokens<br/>(Clean slate for review)"]
    
    MainContext -->|"Task spec only"| ImplContext
    MainContext -->|"Code files only"| TestContext
    MainContext -->|"API endpoints only"| DocContext
    MainContext -->|"All changes only"| ReviewContext
    
    ImplContext -->|"Distilled results"| MainContext
    TestContext -->|"Distilled results"| MainContext
    DocContext -->|"Distilled results"| MainContext
    ReviewContext -->|"Distilled results"| MainContext
```

**Key benefits**:
- Each subagent starts with minimal, relevant context
- No context pollution from unrelated previous work
- Main agent preserves full project context
- Enables longer sessions without token exhaustion

**Sources:** [04-subagents/README.md:289-369]()

---

## Recipe: Adding Custom Features

A step-by-step guide for adding new Skills, Subagents, and Hooks to your project.

### Step 1: Create a Custom Skill

```bash
# 1. Create skill directory
mkdir -p .claude/skills/my-skill

# 2. Create SKILL.md with YAML frontmatter
cat > .claude/skills/my-skill/SKILL.md << 'EOF'
---
name: my-skill
description: Clear description with trigger keywords. Use when [specific scenarios].
---

# My Skill

## Purpose
What this skill does

## Instructions
Step-by-step instructions for Claude

## Examples
Concrete examples
EOF
```

### Step 2: Create a Custom Subagent

```bash
# 1. Create agent file
mkdir -p .claude/agents

cat > .claude/agents/my-agent.md << 'EOF'
---
name: my-agent
description: Specialized purpose. Use PROACTIVELY when [conditions].
tools: Read, Write, Bash
model: inherit
---

# My Agent

You are an expert in [domain].

When invoked:
1. Step one
2. Step two
3. Step three
EOF
```

### Step 3: Create a Custom Hook

```bash
# 1. Create hooks directory
mkdir -p .claude/hooks

# 2. Create hook script
cat > .claude/hooks/my-hook.py << 'EOF'
#!/usr/bin/env python3
import json
import sys

def main():
    # Read JSON input
    data = json.load(sys.stdin)
    
    # Your logic here
    
    # Exit 0 for success, 2 for blocking
    sys.exit(0)

if __name__ == "__main__":
    main()
EOF

chmod +x .claude/hooks/my-hook.py

# 3. Configure in settings.json
cat > .claude/settings.json << 'EOF'
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/my-hook.py"
          }
        ]
      }
    ]
  }
}
EOF
```

### Step 4: Test Your Features

```bash
# Test skill
# Just ask Claude something matching your skill description

# Test subagent
claude
> Use my-agent to [task matching description]

# Test hook manually
echo '{"tool_name": "Bash", "tool_input": {"command": "ls"}}' | \
  python3 .claude/hooks/my-hook.py
echo "Exit code: $?"
```

### Feature Directory Structure

```
project/
├── .claude/
│   ├── skills/
│   │   └── my-skill/
│   │       ├── SKILL.md
│   │       ├── scripts/
│   │       └── templates/
│   ├── agents/
│   │   └── my-agent.md
│   ├── hooks/
│   │   └── my-hook.py
│   └── settings.json
└── ...
```

**Sources:** [03-skills/README.md:68-178](), [04-subagents/README.md:190-224](), [06-hooks/README.md:829-843]()

---

## Best Practices Summary

### Skill Design

| Do ✅ | Don't ❌ |
|-------|----------|
| Include specific trigger keywords in description | Use vague descriptions |
| Keep skills focused on single capability | Create overly broad skills |
| Provide concrete examples | Assume Claude understands context |
| Test with real user requests | Deploy untested skills |
| Document dependencies | Skip version history |

### Subagent Design

| Do ✅ | Don't ❌ |
|-------|----------|
| Start with Claude-generated agents | Write from scratch without testing |
| Design focused, single-responsibility agents | Mix multiple concerns |
| Limit tool access to necessary tools only | Grant all tools by default |
| Include "use PROACTIVELY" in description | Rely only on explicit invocation |
| Version control project agents | Keep agents only locally |

### Hook Design

| Do ✅ | Don't ❌ |
|-------|----------|
| Validate and sanitize all inputs | Trust input data blindly |
| Quote shell variables: `"$VAR"` | Use unquoted variables |
| Test hooks independently | Deploy without testing |
| Use absolute paths with `$CLAUDE_PROJECT_DIR` | Hardcode paths |
| Skip sensitive files (.env, .git/) | Process all files |

### Integration Patterns

| Pattern | Use When | Example |
|---------|----------|---------|
| **Skill + Subagent** | Need both detection and execution | Code review skill triggers reviewer subagent |
| **Hook Chain** | Multi-stage validation/processing | PreToolUse validation → Tool → PostToolUse scan |
| **Agent Chaining** | Sequential specialized tasks | Implement → Test → Document → Review |
| **Paired Hooks** | Track state across events | UserPromptSubmit + Stop for token tracking |

**Sources:** [03-skills/README.md:1032-1086](), [04-subagents/README.md:388-436](), [06-hooks/README.md:687-705]()

---

# Page: Example Skills

# Example Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-skills/README.md](03-skills/README.md)
- [03-skills/brand-voice/SKILL.md](03-skills/brand-voice/SKILL.md)
- [03-skills/code-review/SKILL.md](03-skills/code-review/SKILL.md)
- [03-skills/code-review/scripts/analyze-metrics.py](03-skills/code-review/scripts/analyze-metrics.py)
- [03-skills/code-review/scripts/compare-complexity.py](03-skills/code-review/scripts/compare-complexity.py)
- [03-skills/doc-generator/SKILL.md](03-skills/doc-generator/SKILL.md)
- [03-skills/doc-generator/generate-docs.py](03-skills/doc-generator/generate-docs.py)

</details>



This page provides detailed analysis of three production-ready skills demonstrating different use cases: code quality analysis, brand consistency enforcement, and API documentation generation. Each example includes complete file structure, implementation details, and usage patterns. For general information about the Skills system architecture and creation process, see [Skills System](#5.1). For examples of other features, see [Example Subagents](#10.2) and [Example Hooks](#10.3).

## Overview of Example Skills

The repository includes three fully-functional skills that demonstrate key patterns:

| Skill | Primary Use Case | Key Features | Supporting Files |
|-------|-----------------|--------------|------------------|
| `code-review-specialist` | Automated code review | Security, performance, quality analysis | 2 Python scripts, 2 templates |
| `brand-voice-consistency` | Content creation | Brand guidelines enforcement | 3 templates, reference docs |
| `api-documentation-generator` | API documentation | OpenAPI/Swagger spec generation | 1 Python script |

Sources: [03-skills/README.md:175-259](), [03-skills/code-review/SKILL.md:1-71](), [03-skills/brand-voice/SKILL.md:1-73](), [03-skills/doc-generator/SKILL.md:1-77]()

## Example 1: Code Review Specialist

### Skill Structure

**Directory: Code Review Specialist File Organization**
```mermaid
graph TB
    Root["code-review/"]
    SKILL["SKILL.md<br/>(metadata + instructions)"]
    Scripts["scripts/"]
    Templates["templates/"]
    
    Analyze["analyze-metrics.py<br/>(code metrics)"]
    Compare["compare-complexity.py<br/>(complexity comparison)"]
    
    Checklist["review-checklist.md<br/>(security, performance, quality)"]
    Finding["finding-template.md<br/>(issue documentation)"]
    
    Root --> SKILL
    Root --> Scripts
    Root --> Templates
    Scripts --> Analyze
    Scripts --> Compare
    Templates --> Checklist
    Templates --> Finding
```

Sources: [03-skills/README.md:177-188]()

### YAML Frontmatter Analysis

The skill's metadata defines auto-invocation triggers:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `code-review-specialist` | Unique identifier (lowercase, hyphens only) |
| `description` | "Comprehensive code review..." + trigger keywords | Enables auto-discovery when users mention "code review", "security analysis", "performance optimization" |

The description field at [03-skills/code-review/SKILL.md:3-3]() combines two critical elements:
1. **Capability statement**: "Comprehensive code review with security, performance, and quality analysis"
2. **Trigger terms**: "Use when users ask to review code, analyze code quality, evaluate pull requests..."

Sources: [03-skills/code-review/SKILL.md:1-4]()

### Review Categories Implementation

The skill defines four analysis categories at [03-skills/code-review/SKILL.md:8-37]():

**Category: Security Analysis Coverage**
```mermaid
graph LR
    Security["Security Analysis"]
    
    Auth["Authentication/<br/>Authorization"]
    Data["Data Exposure<br/>Risks"]
    Injection["Injection<br/>Vulnerabilities"]
    Crypto["Cryptographic<br/>Weaknesses"]
    Logging["Sensitive Data<br/>in Logs"]
    
    Security --> Auth
    Security --> Data
    Security --> Injection
    Security --> Crypto
    Security --> Logging
```

Sources: [03-skills/code-review/SKILL.md:10-15]()

The complete review template structure is defined at [03-skills/code-review/SKILL.md:38-66](), specifying:
- Summary format with quality assessment (1-5 scale)
- Critical issues structure (Issue, Location, Impact, Severity, Fix)
- Findings categorization by Security, Performance, Quality, Maintainability

Sources: [03-skills/code-review/SKILL.md:38-66]()

### Supporting Script: analyze-metrics.py

**Class: ComplexityAnalyzer Analysis Pipeline**
```mermaid
graph TD
    Input["Code File Input"]
    Analyzer["ComplexityAnalyzer<br/>(class)"]
    
    Cyclomatic["calculate_cyclomatic_complexity()<br/>McCabe method"]
    Cognitive["calculate_cognitive_complexity()<br/>nesting depth"]
    Maintainability["calculate_maintainability_index()<br/>0-100 scale"]
    
    Report["get_complexity_report()<br/>dict output"]
    
    Input --> Analyzer
    Analyzer --> Cyclomatic
    Analyzer --> Cognitive
    Analyzer --> Maintainability
    
    Cyclomatic --> Report
    Cognitive --> Report
    Maintainability --> Report
```

The `ComplexityAnalyzer` class at [03-skills/code-review/scripts/compare-complexity.py:11-98]() implements three distinct metrics:

| Metric | Method | Calculation Approach | Range |
|--------|--------|---------------------|-------|
| Cyclomatic Complexity | `calculate_cyclomatic_complexity()` | Counts decision points (if, elif, for, while, except, and, or) | 1+ (base=1) |
| Cognitive Complexity | `calculate_cognitive_complexity()` | Tracks nesting depth and control flow | 0+ |
| Maintainability Index | `calculate_maintainability_index()` | Formula: 171 - 5.2×(C/L) - 0.23×Cog - 16.2×(L/1000) | 0-100 |

Sources: [03-skills/code-review/scripts/compare-complexity.py:11-98]()

The decision patterns array at [03-skills/code-review/scripts/compare-complexity.py:26-34]() defines complexity contributors:
```python
decision_patterns = [
    r"\bif\b", r"\belif\b", r"\bfor\b", r"\bwhile\b",
    r"\bexcept\b", r"\band\b(?!$)", r"\bor\b(?!$)"
]
```

### Comparison Script: compare_files Function

The `compare_files()` function at [03-skills/code-review/scripts/compare-complexity.py:101-166]() performs before/after analysis:

**Function: compare_files() Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant compare_files
    participant ComplexityAnalyzer
    participant Output
    
    User->>compare_files: before_file, after_file
    compare_files->>compare_files: Read before_code
    compare_files->>compare_files: Read after_code
    
    compare_files->>ComplexityAnalyzer: Create before_analyzer
    compare_files->>ComplexityAnalyzer: Create after_analyzer
    
    ComplexityAnalyzer-->>compare_files: before_metrics dict
    ComplexityAnalyzer-->>compare_files: after_metrics dict
    
    compare_files->>compare_files: Calculate deltas
    compare_files->>Output: Print formatted report
    compare_files->>Output: Generate assessment
```

The output at [03-skills/code-review/scripts/compare-complexity.py:116-166]() includes:
- BEFORE/AFTER metrics comparison
- Delta calculations (cyclomatic_change, cognitive_change, mi_change, loc_change)
- Assessment logic (MORE/LESS maintainable, DECREASED/INCREASED complexity)

Sources: [03-skills/code-review/scripts/compare-complexity.py:101-174]()

### Template: review-checklist.md

The checklist at [03-skills/README.md:463-513]() provides checkbox-based validation across four categories:

| Checklist Category | Item Count | Example Checks |
|-------------------|------------|----------------|
| Security | 10 items | No hardcoded credentials, input validation, SQL injection prevention |
| Performance | 10 items | No N+1 queries, caching implemented, async/await used correctly |
| Quality | 10 items | Functions < 50 lines, no duplicate code, SOLID principles followed |
| Testing | 8 items | Unit tests written, edge cases covered, coverage > 80% |

Sources: [03-skills/README.md:463-513]()

### Usage Pattern

**Invocation: Code Review Skill Activation**
```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant SkillLoader
    participant SKILL_md["code-review/SKILL.md"]
    participant Scripts
    
    User->>Claude: "Review this React component code"
    Claude->>SkillLoader: Scan available skills
    SkillLoader->>SkillLoader: Match "review code" to description
    SkillLoader->>SKILL_md: Load instructions
    SKILL_md-->>Claude: Review template + categories
    
    opt Complexity Analysis Needed
        Claude->>Scripts: Execute compare-complexity.py
        Scripts-->>Claude: Metrics report
    end
    
    Claude->>Claude: Apply review template
    Claude->>User: Formatted review with findings
```

The skill automatically activates when user requests match trigger terms in the description at [03-skills/code-review/SKILL.md:3](): "review code", "analyze code quality", "evaluate pull requests", "code review", "security analysis", "performance optimization".

Sources: [03-skills/README.md:633-677]()

## Example 2: Brand Voice Consistency

### Skill Structure

**Directory: Brand Voice File Layout**
```mermaid
graph TB
    Root["brand-voice/"]
    SKILL["SKILL.md<br/>(guidelines + rules)"]
    Templates["templates/"]
    
    Email["email-template.txt"]
    Social["social-post-template.txt"]
    Blog["blog-post-template.md"]
    
    Root --> SKILL
    Root --> Templates
    Templates --> Email
    Templates --> Social
    Templates --> Blog
```

Sources: [03-skills/README.md:680-692]()

### Brand Guidelines Structure

The skill at [03-skills/brand-voice/SKILL.md:1-73]() defines hierarchical brand identity:

| Section | Purpose | Key Elements |
|---------|---------|--------------|
| Brand Identity | Core mission and values | Mission statement, 3 core values (Simplicity, Reliability, Empowerment) |
| Tone of Voice | Communication style | 4 tone attributes (Friendly but professional, Clear and concise, Confident, Empathetic) |
| Writing Guidelines | Do's and Don'ts | Active voice, concrete examples, sentence length < 20 words |
| Vocabulary | Terminology control | Preferred terms, terms to avoid |

Sources: [03-skills/brand-voice/SKILL.md:11-61]()

### Vocabulary Enforcement

**Pattern: Vocabulary Mapping**
```mermaid
graph LR
    Input["Content Input"]
    
    Preferred["Preferred Terms<br/>Claude, Code generation,<br/>Agent, Streamline, Integrate"]
    
    Avoid["Avoid Terms<br/>Cutting-edge, Game-changer,<br/>Leverage, Utilize, Paradigm shift"]
    
    Check["Vocabulary Check"]
    Output["Validated Content"]
    
    Input --> Check
    Check --> Preferred
    Check --> Avoid
    Preferred --> Output
    Avoid --> Output
```

The vocabulary section at [03-skills/brand-voice/SKILL.md:46-61]() defines explicit term substitutions:
- Use "Claude" not "the Claude AI"
- Use "Code generation" not "auto-coding"
- Use "Agent" not "bot"
- Avoid "leverage" (use "use")
- Avoid "utilize" (use "use")

Sources: [03-skills/brand-voice/SKILL.md:46-61]()

### Template Structure: email-template.txt

The email template at [03-skills/README.md:770-787]() follows a five-section structure:

```
Subject: [Clear, benefit-driven subject]
Opening: [What's the value for them]
Body: [How it works / What they'll get]
Example: [Specific example or benefit]
CTA: [Call to action: Clear next step]
```

Each template section enforces specific guidelines:
- Subject line: Benefit-driven, not feature-driven
- Opening: Value proposition first
- Body: Clear explanations without jargon
- Example: Concrete, not abstract
- CTA: Single, clear next action

Sources: [03-skills/README.md:770-787]()

### Example Comparison

At [03-skills/brand-voice/SKILL.md:64-72](), the skill provides explicit good/bad examples:

| Aspect | Good Example | Bad Example | Reason |
|--------|--------------|-------------|--------|
| Clarity | "Claude automates your code review process. Instead of manually checking each PR..." | "Claude leverages cutting-edge AI to provide comprehensive software development solutions." | Good: specific benefits; Bad: vague, corporate jargon |
| Value | "saving your team hours every week" | "comprehensive software development solutions" | Good: quantifiable; Bad: abstract |
| Language | "automates", "reviews security, performance, and quality" | "leverages", "cutting-edge AI" | Good: action-oriented; Bad: buzzwords |

Sources: [03-skills/brand-voice/SKILL.md:64-72]()

## Example 3: API Documentation Generator

### Skill Structure

**Directory: API Documentation Generator Files**
```mermaid
graph TB
    Root["doc-generator/"]
    SKILL["SKILL.md<br/>(documentation structure)"]
    Script["generate-docs.py<br/>(AST extraction)"]
    
    Root --> SKILL
    Root --> Script
```

Sources: [03-skills/doc-generator/SKILL.md:1-77]()

### Documentation Template

The skill at [03-skills/doc-generator/SKILL.md:8-15]() generates six documentation types:
- OpenAPI/Swagger specifications
- API endpoint documentation
- SDK usage examples
- Integration guides
- Error code references
- Authentication guides

### Endpoint Documentation Structure

The template at [03-skills/doc-generator/SKILL.md:19-76]() defines a standardized format:

**Template: API Endpoint Documentation Sections**
```mermaid
graph TD
    Endpoint["API Endpoint<br/>GET /api/v1/users/:id"]
    
    Description["Description<br/>(purpose)"]
    Parameters["Parameters Table<br/>(name, type, required, description)"]
    Response["Response Examples<br/>(200 Success, 404 Not Found)"]
    Examples["Code Examples<br/>(cURL, JavaScript, Python)"]
    
    Endpoint --> Description
    Endpoint --> Parameters
    Endpoint --> Response
    Endpoint --> Examples
```

The parameters table format at [03-skills/doc-generator/SKILL.md:28-31]():
```markdown
| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | string | Yes | User ID |
```

Sources: [03-skills/doc-generator/SKILL.md:19-76]()

### AST Extraction Script: generate-docs.py

**Class: APIDocExtractor Processing Pipeline**
```mermaid
graph TD
    Source["Python Source File"]
    Parse["ast.parse()"]
    Tree["AST Tree"]
    
    Extractor["APIDocExtractor<br/>(ast.NodeVisitor)"]
    
    Visit["visit_FunctionDef()<br/>(process each function)"]
    Filter["Filter: get_* or post_*"]
    Extract["Extract: docstring, params, returns"]
    
    Endpoints["endpoints list[dict]"]
    Generate["generate_markdown_docs()"]
    Markdown["Markdown Output"]
    
    Source --> Parse
    Parse --> Tree
    Tree --> Extractor
    Extractor --> Visit
    Visit --> Filter
    Filter --> Extract
    Extract --> Endpoints
    Endpoints --> Generate
    Generate --> Markdown
```

The `APIDocExtractor` class at [03-skills/doc-generator/generate-docs.py:5-28]() extends `ast.NodeVisitor` to traverse Python AST:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `__init__()` | Initialize endpoints list | `self.endpoints = []` at line 9 |
| `visit_FunctionDef()` | Process function definitions | Filters by name prefix (`get_*`, `post_*`) at lines 13-14 |
| `_extract_return_type()` | Extract return type annotation | Uses `ast.unparse()` at line 27 |

Sources: [03-skills/doc-generator/generate-docs.py:5-28]()

### Function Name Filtering

The filter logic at [03-skills/doc-generator/generate-docs.py:13-21]() identifies API endpoints:

```python
if node.name.startswith("get_") or node.name.startswith("post_"):
    doc = ast.get_docstring(node)
    endpoint = {
        "name": node.name,
        "docstring": doc,
        "params": [arg.arg for arg in node.args.args],
        "returns": self._extract_return_type(node),
    }
    self.endpoints.append(endpoint)
```

This pattern assumes API functions follow naming convention: `get_*` for GET endpoints, `post_*` for POST endpoints.

Sources: [03-skills/doc-generator/generate-docs.py:13-21]()

### Markdown Generation

The `generate_markdown_docs()` function at [03-skills/doc-generator/generate-docs.py:31-42]() formats extracted data:

**Function: generate_markdown_docs() Output Format**
```mermaid
graph LR
    Input["endpoints list"]
    
    Header["# API Documentation"]
    Sections["For each endpoint:<br/>## name<br/>docstring<br/>Parameters<br/>Returns"]
    
    Separator["---<br/>(section divider)"]
    
    Output["Markdown String"]
    
    Input --> Header
    Header --> Sections
    Sections --> Separator
    Separator --> Output
```

The output format at [03-skills/doc-generator/generate-docs.py:36-40]():
```python
docs += f"## {endpoint['name']}\n\n"
docs += f"{endpoint['docstring']}\n\n"
docs += f"**Parameters**: {', '.join(endpoint['params'])}\n\n"
docs += f"**Returns**: {endpoint['returns']}\n\n"
docs += "---\n\n"
```

Sources: [03-skills/doc-generator/generate-docs.py:31-42]()

## Skill Invocation Comparison

**Pattern: Three Skills Activation Scenarios**
```mermaid
graph TD
    User["User Request"]
    
    CodeReview["Trigger: 'review code',<br/>'security analysis',<br/>'performance optimization'"]
    BrandVoice["Trigger: 'marketing copy',<br/>'brand voice',<br/>'writing style'"]
    APIDoc["Trigger: 'API docs',<br/>'endpoints',<br/>'documentation'"]
    
    ReviewSkill["code-review-specialist<br/>+ scripts + templates"]
    BrandSkill["brand-voice-consistency<br/>+ templates"]
    DocSkill["api-documentation-generator<br/>+ generate-docs.py"]
    
    User --> CodeReview
    User --> BrandVoice
    User --> APIDoc
    
    CodeReview --> ReviewSkill
    BrandVoice --> BrandSkill
    APIDoc --> DocSkill
```

Each skill's `description` field contains trigger terms that enable auto-discovery:
- Code Review: [03-skills/code-review/SKILL.md:3]() includes "review code", "analyze code quality", "evaluate pull requests"
- Brand Voice: [03-skills/brand-voice/SKILL.md:3]() includes "marketing copy", "customer communications", "brand voice"
- API Doc: [03-skills/doc-generator/SKILL.md:3]() includes "API documentation", "OpenAPI specs", "endpoints"

Sources: [03-skills/code-review/SKILL.md:1-4](), [03-skills/brand-voice/SKILL.md:1-4](), [03-skills/doc-generator/SKILL.md:1-4]()

## Common Patterns Across Examples

### YAML Frontmatter Structure

All three skills follow the same metadata pattern at lines 1-4 of their respective `SKILL.md` files:

| Field | Required | Max Length | Pattern |
|-------|----------|------------|---------|
| `name` | Yes | 64 chars | lowercase, hyphens only |
| `description` | Yes | 1024 chars | Capability statement + "Use when..." trigger terms |

Sources: [03-skills/code-review/SKILL.md:1-4](), [03-skills/brand-voice/SKILL.md:1-4](), [03-skills/doc-generator/SKILL.md:1-4]()

### Directory Organization Patterns

| Pattern | Used By | Structure |
|---------|---------|-----------|
| Scripts only | API Doc Generator | `SKILL.md` + `scripts/generate-docs.py` |
| Templates only | Brand Voice | `SKILL.md` + `templates/*.txt` |
| Scripts + Templates | Code Review | `SKILL.md` + `scripts/*.py` + `templates/*.md` |

Sources: [03-skills/README.md:177-188](), [03-skills/README.md:680-692]()

### Supporting File Reference Methods

Skills reference supporting files using relative paths:

**Pattern: File Reference in SKILL.md**
```mermaid
graph LR
    SKILL["SKILL.md<br/>(main instructions)"]
    
    Scripts["scripts/<br/>(executable files)"]
    Templates["templates/<br/>(reusable formats)"]
    Reference["reference.md<br/>(detailed docs)"]
    
    SKILL -->|"python scripts/helper.py"| Scripts
    SKILL -->|"see templates/format.txt"| Templates
    SKILL -->|"see reference.md"| Reference
```

The code review skill references scripts implicitly (Claude knows to look in `scripts/` directory), while the multi-file pattern at [03-skills/README.md:946-990]() shows explicit relative links: `[FORMS.md](FORMS.md)`.

Sources: [03-skills/README.md:946-990]()

---

# Page: Example Subagents

# Example Subagents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-subagents/README.md](04-subagents/README.md)
- [04-subagents/code-reviewer.md](04-subagents/code-reviewer.md)
- [04-subagents/data-scientist.md](04-subagents/data-scientist.md)
- [04-subagents/debugger.md](04-subagents/debugger.md)
- [04-subagents/documentation-writer.md](04-subagents/documentation-writer.md)
- [04-subagents/implementation-agent.md](04-subagents/implementation-agent.md)
- [04-subagents/secure-reviewer.md](04-subagents/secure-reviewer.md)
- [04-subagents/test-engineer.md](04-subagents/test-engineer.md)

</details>



This document provides detailed analysis of the example subagents included in the repository at [04-subagents/](), demonstrating practical implementations of specialized AI assistants. Each example showcases different configuration patterns, tool access strategies, and system prompt designs.

For general information about the subagent system architecture, see [Subagents](#5.2). For combining subagents with other features in complete workflows, see [Complete Workflow Integration](#10.4).

---

## Overview

The repository includes seven example subagents located in [04-subagents/](), each demonstrating different specialization patterns and permission models:

| Subagent | File | Primary Purpose | Tool Access Level |
|----------|------|-----------------|-------------------|
| `code-reviewer` | `code-reviewer.md` | Quality and security analysis | Read-only + search |
| `test-engineer` | `test-engineer.md` | Test creation and coverage | Write + execute |
| `documentation-writer` | `documentation-writer.md` | Technical documentation | Read + write |
| `secure-reviewer` | `secure-reviewer.md` | Security-only audits | Minimal (read + grep only) |
| `implementation-agent` | `implementation-agent.md` | Feature development | Full access |
| `debugger` | `debugger.md` | Error investigation | Read + edit + execute |
| `data-scientist` | `data-scientist.md` | SQL and BigQuery analysis | Bash + read/write |

Each subagent demonstrates a complete implementation including YAML frontmatter configuration and detailed system prompts.

**Sources**: [04-subagents/README.md:439-553]()

---

## Subagent File Structure

All subagents follow a consistent structure with YAML frontmatter followed by markdown system prompts:

```mermaid
graph TB
    subgraph "Subagent File Structure"
        File["subagent-name.md"]
        
        subgraph "YAML Frontmatter"
            Name["name: subagent-name"]
            Desc["description: purpose text"]
            Tools["tools: Read, Write, Bash"]
            Model["model: sonnet | opus | haiku | inherit"]
            Perms["permissionMode: default | acceptEdits"]
        end
        
        subgraph "System Prompt (Markdown)"
            Role["# Role Definition"]
            Process["## Process Steps"]
            Standards["## Standards and Guidelines"]
            Output["## Output Format"]
            Examples["## Examples"]
        end
        
        File --> Name
        File --> Desc
        File --> Tools
        File --> Model
        File --> Perms
        File --> Role
        File --> Process
        File --> Standards
        File --> Output
        File --> Examples
    end
    
    subgraph "Discovery Locations"
        Project[".claude/agents/subagent-name.md"]
        User["~/.claude/agents/subagent-name.md"]
    end
    
    File -.->|"Copied to"| Project
    File -.->|"Copied to"| User
```

**Sources**: [04-subagents/README.md:72-90](), [04-subagents/code-reviewer.md:1-7](), [04-subagents/test-engineer.md:1-7]()

---

## Code Reviewer

The `code-reviewer` subagent demonstrates proactive invocation patterns and structured review methodology.

### Configuration

[04-subagents/code-reviewer.md:1-7]() defines:

```yaml
name: code-reviewer
description: Expert code review specialist. Use PROACTIVELY after writing or modifying code to ensure quality, security, and maintainability.
tools: Read, Grep, Glob, Bash
model: inherit
```

**Key Design Decisions**:
- **Proactive invocation**: The `description` includes "Use PROACTIVELY" to trigger automatic delegation after code modifications
- **Tool restriction**: Limited to read-only tools (`Read`, `Grep`, `Glob`, `Bash`) preventing accidental modifications during review
- **Model inheritance**: Uses `inherit` to respect configured subagent model rather than hardcoding

### System Prompt Structure

[04-subagents/code-reviewer.md:8-62]() implements a priority-ordered review process:

1. **Immediate action**: `Run git diff to see recent changes` [line 13]()
2. **Priority hierarchy**: Security → Performance → Quality → Testing → Design [lines 18-24]()
3. **Structured output**: Severity, Category, Location, Issue, Fix, Impact [lines 38-44]()

### Review Process Flow

```mermaid
graph LR
    Invoke["Subagent Invoked"]
    Diff["git diff<br/>(Bash tool)"]
    Read["Read modified files<br/>(Read tool)"]
    Search["Search patterns<br/>(Grep tool)"]
    Analyze["Priority analysis:<br/>1. Security<br/>2. Performance<br/>3. Quality<br/>4. Testing<br/>5. Design"]
    Output["Structured output:<br/>Critical → High → Medium → Low"]
    
    Invoke --> Diff
    Diff --> Read
    Read --> Search
    Search --> Analyze
    Analyze --> Output
```

**Sources**: [04-subagents/code-reviewer.md:8-62]()

---

## Test Engineer

The `test-engineer` subagent showcases write permissions and testing workflow patterns.

### Configuration

[04-subagents/test-engineer.md:1-7]() configuration:

```yaml
name: test-engineer
description: Test automation expert for writing comprehensive tests. Use PROACTIVELY when new features are implemented or code is modified.
tools: Read, Write, Bash, Grep
model: inherit
```

**Tool Access Pattern**:
- `Read`: Analyze code to be tested
- `Write`: Create test files
- `Bash`: Execute test suites
- `Grep`: Search for existing test patterns

### Testing Strategy

[04-subagents/test-engineer.md:18-25]() defines a layered approach:

| Test Type | Purpose | Priority |
|-----------|---------|----------|
| Unit Tests | Individual functions/methods in isolation | High |
| Integration Tests | Component interactions | Medium |
| End-to-End Tests | Complete workflows | Medium |
| Edge Cases | Boundary conditions, null values | High |
| Error Scenarios | Failure handling, invalid inputs | High |

### Coverage Requirements

[04-subagents/test-engineer.md:34-38]() specifies:
- Minimum 80% code coverage [line 36]()
- 100% for critical paths (auth, payments, data handling) [line 37]()
- Report missing coverage areas [line 38]()

**Sources**: [04-subagents/test-engineer.md:1-75]()

---

## Documentation Writer

The `documentation-writer` subagent demonstrates documentation-specific tool restrictions.

### Configuration

[04-subagents/documentation-writer.md:1-6]():

```yaml
name: documentation-writer
description: Technical documentation specialist for API docs, user guides, and architecture documentation.
tools: Read, Write, Grep
model: inherit
```

**Tool Rationale**:
- No `Bash` tool: Documentation doesn't require code execution
- No `Edit` tool: Creates new documentation files rather than modifying existing code
- Includes `Grep`: Search codebase for API signatures and examples

### Documentation Types

[04-subagents/documentation-writer.md:18-24]() categorizes outputs:

```mermaid
graph TB
    Writer["documentation-writer"]
    
    subgraph "Documentation Types"
        API["API Documentation<br/>Parameters, Returns, Examples"]
        Guides["User Guides<br/>Step-by-step tutorials"]
        Arch["Architecture Docs<br/>System design"]
        Change["Changelog Entries<br/>Version history"]
        Comments["Code Comment Improvements<br/>Inline documentation"]
    end
    
    Writer --> API
    Writer --> Guides
    Writer --> Arch
    Writer --> Change
    Writer --> Comments
    
    subgraph "Tools Used"
        Read["Read<br/>(analyze code)"]
        Write["Write<br/>(create docs)"]
        Grep["Grep<br/>(find APIs)"]
    end
    
    API -.->|uses| Read
    API -.->|uses| Write
    API -.->|uses| Grep
    Guides -.->|uses| Read
    Guides -.->|uses| Write
```

### Documentation Standards

[04-subagents/documentation-writer.md:26-33]() enforces:
1. **Clarity**: Simple, clear language [line 28]()
2. **Examples**: Practical code examples [line 29]()
3. **Completeness**: All parameters and returns [line 30]()
4. **Structure**: Consistent formatting [line 31]()
5. **Accuracy**: Verified against actual code [line 32]()

**Sources**: [04-subagents/documentation-writer.md:1-99]()

---

## Secure Reviewer

The `secure-reviewer` subagent demonstrates minimal permission models for safe security audits.

### Configuration

[04-subagents/secure-reviewer.md:1-6]():

```yaml
name: secure-reviewer
description: Security-focused code review specialist with minimal permissions. Read-only access ensures safe security audits.
tools: Read, Grep
model: inherit
```

**Security-by-Design**:
- **Most restrictive tools**: Only `Read` and `Grep` [line 4]()
- **No execution**: Cannot run `Bash` commands [04-subagents/secure-reviewer.md:15]()
- **No modification**: Cannot use `Write` or `Edit` [04-subagents/secure-reviewer.md:16]()
- **No testing**: Cannot run tests [04-subagents/secure-reviewer.md:17]()

### Security Focus Areas

[04-subagents/secure-reviewer.md:21-49]() defines vulnerability categories:

| Category | Examples | Detection Method |
|----------|----------|------------------|
| Authentication | Weak passwords, missing MFA, session flaws | Pattern search with `Grep` |
| Authorization | Broken access control, privilege escalation | Code analysis with `Read` |
| Data Exposure | Sensitive logs, unencrypted storage, API keys | Search for hardcoded secrets |
| Injection | SQL, Command, XSS, LDAP injection | Pattern matching for unsafe constructs |
| Configuration | Debug mode, default credentials, insecure defaults | Config file analysis |

### Search Patterns

[04-subagents/secure-reviewer.md:50-65]() provides example commands:

```bash
# Hardcoded secrets
grep -r "password\s*=" --include="*.js" --include="*.ts"
grep -r "api_key\s*=" --include="*.py"

# SQL injection risks
grep -r "query.*\$" --include="*.js"
grep -r "execute.*%" --include="*.py"

# Command injection risks
grep -r "exec(" --include="*.js"
grep -r "os.system" --include="*.py"
```

**Sources**: [04-subagents/secure-reviewer.md:1-76]()

---

## Implementation Agent

The `implementation-agent` demonstrates full tool access for end-to-end development.

### Configuration

[04-subagents/implementation-agent.md:1-6]():

```yaml
name: implementation-agent
description: Full-stack implementation specialist for feature development. Has complete tool access for end-to-end implementation.
tools: Read, Write, Edit, Bash, Grep, Glob
model: inherit
```

**Maximum Permissions**:
- All read tools: `Read`, `Grep`, `Glob`
- All write tools: `Write`, `Edit`
- Execution: `Bash` for builds and tests

### Implementation Process

[04-subagents/implementation-agent.md:20-28]() defines workflow:

```mermaid
graph LR
    Requirements["Understand requirements<br/>(Read specs)"]
    Analyze["Analyze codebase<br/>(Grep, Glob, Read)"]
    Plan["Plan approach"]
    Implement["Implement incrementally<br/>(Write, Edit)"]
    Test["Test as you go<br/>(Bash)"]
    Refactor["Clean up and refactor<br/>(Edit)"]
    
    Requirements --> Analyze
    Analyze --> Plan
    Plan --> Implement
    Implement --> Test
    Test --> Refactor
    Refactor -.->|iterate| Implement
```

### Implementation Checklist

[04-subagents/implementation-agent.md:70-78]() provides completion criteria:
- Code follows project conventions
- All tests pass
- Build succeeds
- No linting errors
- Edge cases handled
- Error handling implemented

**Sources**: [04-subagents/implementation-agent.md:1-79]()

---

## Debugger

The `debugger` subagent demonstrates error investigation and minimal fix patterns.

### Configuration

[04-subagents/debugger.md:1-6]():

```yaml
name: debugger
description: Debugging specialist for errors, test failures, and unexpected behavior. Use PROACTIVELY when encountering any issues.
tools: Read, Edit, Bash, Grep, Glob
model: inherit
```

**Tool Selection Rationale**:
- `Read`, `Grep`, `Glob`: Investigation and code search
- `Edit`: Minimal fixes (not `Write` which creates new files)
- `Bash`: Execute tests and debug commands

### Debug Process

[04-subagents/debugger.md:18-45]() implements systematic investigation:

```mermaid
graph TB
    Start["Issue Reported"]
    
    subgraph "Phase 1: Capture"
        Error["Capture error message<br/>and stack trace"]
        Repro["Identify reproduction<br/>steps"]
    end
    
    subgraph "Phase 2: Investigation"
        Logs["Analyze logs<br/>(Read tool)"]
        Diff["Check recent changes<br/>(Bash: git diff)"]
        Search["Search error patterns<br/>(Grep tool)"]
    end
    
    subgraph "Phase 3: Isolation"
        Hypothesis["Form hypotheses"]
        Debug["Add debug logging<br/>(Edit tool)"]
        Narrow["Narrow to specific<br/>function/line"]
    end
    
    subgraph "Phase 4: Resolution"
        Fix["Implement minimal fix<br/>(Edit tool)"]
        Verify["Run tests<br/>(Bash tool)"]
        Check["Check for regressions"]
    end
    
    Start --> Error
    Error --> Repro
    Repro --> Logs
    Logs --> Diff
    Diff --> Search
    Search --> Hypothesis
    Hypothesis --> Debug
    Debug --> Narrow
    Narrow --> Fix
    Fix --> Verify
    Verify --> Check
```

### Debug Output Format

[04-subagents/debugger.md:47-55]() structures findings:
- **Error**: Original error message
- **Root Cause**: Why it failed
- **Evidence**: How cause was determined
- **Fix**: Specific code changes
- **Testing**: Verification method
- **Prevention**: Future recommendations

**Sources**: [04-subagents/debugger.md:1-81]()

---

## Data Scientist

The `data-scientist` subagent demonstrates domain-specific tool usage for data analysis.

### Configuration

[04-subagents/data-scientist.md:1-6]():

```yaml
name: data-scientist
description: Data analysis expert for SQL queries, BigQuery operations, and data insights. Use PROACTIVELY for data analysis tasks and queries.
tools: Bash, Read, Write
model: sonnet
```

**Specialized Tool Pattern**:
- `Bash`: Execute `bq` (BigQuery CLI) commands and SQL queries
- `Read`: Analyze schemas and existing queries
- `Write`: Save query results and analysis reports
- **No `Grep` or `Edit`**: Data analysis workflow doesn't require code search or modification

### BigQuery Workflow

[04-subagents/data-scientist.md:36-47]() demonstrates CLI usage:

```bash
# Run a query
bq query --use_legacy_sql=false 'SELECT * FROM dataset.table LIMIT 10'

# Export results
bq query --use_legacy_sql=false --format=csv 'SELECT ...' > results.csv

# Get table schema
bq show --schema dataset.table
```

### Analysis Types

[04-subagents/data-scientist.md:49-65]() categorizes outputs:

| Analysis Type | Purpose | Techniques |
|---------------|---------|------------|
| Exploratory | Data profiling, distribution, missing values | Aggregations, histograms |
| Statistical | Summaries, trends, correlations | Time series, comparisons |
| Reporting | Key metrics, KPIs, executive summaries | Period-over-period analysis |

**Sources**: [04-subagents/data-scientist.md:1-98]()

---

## Tool Access Comparison

The following diagram maps each example subagent to its specific tool access pattern:

```mermaid
graph TB
    subgraph "Read-Only Subagents"
        SecureReviewer["secure-reviewer<br/>Read, Grep"]
    end
    
    subgraph "Read + Search Subagents"
        CodeReviewer["code-reviewer<br/>Read, Grep, Glob, Bash"]
    end
    
    subgraph "Read + Write Subagents"
        DocWriter["documentation-writer<br/>Read, Write, Grep"]
        TestEngineer["test-engineer<br/>Read, Write, Bash, Grep"]
        DataScientist["data-scientist<br/>Bash, Read, Write"]
    end
    
    subgraph "Read + Edit Subagents"
        Debugger["debugger<br/>Read, Edit, Bash, Grep, Glob"]
    end
    
    subgraph "Full Access Subagents"
        Implementation["implementation-agent<br/>Read, Write, Edit, Bash, Grep, Glob"]
    end
    
    subgraph "Available Tools"
        Read["Read<br/>(view files)"]
        Write["Write<br/>(create files)"]
        Edit["Edit<br/>(modify files)"]
        Bash["Bash<br/>(execute commands)"]
        Grep["Grep<br/>(search patterns)"]
        Glob["Glob<br/>(find files)"]
    end
    
    SecureReviewer -.->|uses| Read
    SecureReviewer -.->|uses| Grep
    
    CodeReviewer -.->|uses| Read
    CodeReviewer -.->|uses| Grep
    CodeReviewer -.->|uses| Glob
    CodeReviewer -.->|uses| Bash
    
    DocWriter -.->|uses| Read
    DocWriter -.->|uses| Write
    DocWriter -.->|uses| Grep
    
    TestEngineer -.->|uses| Read
    TestEngineer -.->|uses| Write
    TestEngineer -.->|uses| Bash
    TestEngineer -.->|uses| Grep
    
    DataScientist -.->|uses| Bash
    DataScientist -.->|uses| Read
    DataScientist -.->|uses| Write
    
    Debugger -.->|uses| Read
    Debugger -.->|uses| Edit
    Debugger -.->|uses| Bash
    Debugger -.->|uses| Grep
    Debugger -.->|uses| Glob
    
    Implementation -.->|uses| Read
    Implementation -.->|uses| Write
    Implementation -.->|uses| Edit
    Implementation -.->|uses| Bash
    Implementation -.->|uses| Grep
    Implementation -.->|uses| Glob
```

**Sources**: [04-subagents/README.md:94-130](), [04-subagents/code-reviewer.md:4](), [04-subagents/test-engineer.md:4](), [04-subagents/documentation-writer.md:4](), [04-subagents/secure-reviewer.md:4](), [04-subagents/implementation-agent.md:4](), [04-subagents/debugger.md:4](), [04-subagents/data-scientist.md:4]()

---

## Configuration Field Patterns

All example subagents follow consistent YAML frontmatter patterns:

| Field | Required | `code-reviewer` | `test-engineer` | `secure-reviewer` | `implementation-agent` |
|-------|----------|-----------------|-----------------|-------------------|------------------------|
| `name` | Yes | `code-reviewer` | `test-engineer` | `secure-reviewer` | `implementation-agent` |
| `description` | Yes | Includes "Use PROACTIVELY" | Includes "Use PROACTIVELY" | Includes "minimal permissions" | Includes "complete tool access" |
| `tools` | No | `Read, Grep, Glob, Bash` | `Read, Write, Bash, Grep` | `Read, Grep` | `Read, Write, Edit, Bash, Grep, Glob` |
| `model` | No | `inherit` | `inherit` | `inherit` | `inherit` |
| `permissionMode` | No | (not set) | (not set) | (not set) | (not set) |
| `skills` | No | (not set) | (not set) | (not set) | (not set) |

**Pattern Observations**:
- All examples use `model: inherit` to respect global configuration [04-subagents/README.md:99]()
- Proactive subagents include "PROACTIVELY" in `description` field [04-subagents/README.md:97]()
- None use `permissionMode` or `skills` fields, keeping configuration simple
- Tool lists vary by purpose: minimal (2 tools) to full (6 tools)

**Sources**: [04-subagents/README.md:92-101](), [04-subagents/code-reviewer.md:1-7](), [04-subagents/test-engineer.md:1-7](), [04-subagents/secure-reviewer.md:1-6](), [04-subagents/implementation-agent.md:1-6]()

---

## System Prompt Structure Patterns

Each subagent's system prompt follows a consistent organizational pattern:

```mermaid
graph TD
    subgraph "Common Prompt Structure"
        Header["# Agent Role Title"]
        Opening["Opening statement defining expertise"]
        
        Invocation["When invoked:<br/>1. Step one<br/>2. Step two<br/>3. Step three"]
        
        Focus["## Primary Focus Areas<br/>Numbered or bulleted list"]
        
        Standards["## Standards/Best Practices<br/>Guidelines and principles"]
        
        Output["## Output Format<br/>Structured response template"]
        
        Examples["## Examples<br/>Code snippets or sample outputs"]
    end
    
    Header --> Opening
    Opening --> Invocation
    Invocation --> Focus
    Focus --> Standards
    Standards --> Output
    Output --> Examples
    
    subgraph "Example: code-reviewer.md"
        CR_Header["# Code Reviewer Agent"]
        CR_Opening["You are a senior code reviewer..."]
        CR_Invocation["When invoked:<br/>1. Run git diff<br/>2. Focus on modified files<br/>3. Begin review immediately"]
        CR_Focus["## Review Priorities<br/>1. Security<br/>2. Performance<br/>3. Quality"]
        CR_Output["## Review Output Format<br/>Severity, Category, Location..."]
        CR_Example["## Example Review<br/>N+1 Query Problem"]
    end
    
    CR_Header -.->|implements| Header
    CR_Opening -.->|implements| Opening
    CR_Invocation -.->|implements| Invocation
    CR_Focus -.->|implements| Focus
    CR_Output -.->|implements| Output
    CR_Example -.->|implements| Examples
```

**Structural Elements**:
1. **Role definition**: Clear statement of expertise [code-reviewer:8-10]()
2. **Immediate actions**: "When invoked" steps [code-reviewer:12-15]()
3. **Priorities**: Ordered list of focus areas [code-reviewer:17-24]()
4. **Standards**: Best practices and guidelines [test-engineer:26-33]()
5. **Output format**: Structured response template [code-reviewer:37-44]()
6. **Examples**: Concrete demonstrations [code-reviewer:53-62]()

**Sources**: [04-subagents/code-reviewer.md:8-62](), [04-subagents/test-engineer.md:8-75](), [04-subagents/documentation-writer.md:8-99](), [04-subagents/debugger.md:8-81]()

---

## Usage Patterns

### Automatic Delegation

Subagents with "PROACTIVELY" in their `description` field are automatically invoked by Claude when relevant:

**Automatic Invocation Examples**:
- `code-reviewer`: Triggered after code modifications [04-subagents/code-reviewer.md:3]()
- `test-engineer`: Triggered when features are implemented [04-subagents/test-engineer.md:3]()
- `debugger`: Triggered when encountering errors [04-subagents/debugger.md:3]()
- `data-scientist`: Triggered for data analysis tasks [04-subagents/data-scientist.md:3]()

### Explicit Invocation

Users can explicitly request specific subagents:

```
> Use the test-runner subagent to fix failing tests
> Have the code-reviewer subagent look at my recent changes
> Ask the debugger subagent to investigate this error
```

**Sources**: [04-subagents/README.md:229-254]()

---

## Installation Methods

### Project-Level Installation

Copy subagents to `.claude/agents/` directory:

```bash
# Navigate to project root
cd /path/to/your/project

# Create agents directory
mkdir -p .claude/agents

# Copy specific subagent
cp /path/to/04-subagents/code-reviewer.md .claude/agents/

# Copy all subagents
cp /path/to/04-subagents/*.md .claude/agents/
rm .claude/agents/README.md  # Remove documentation
```

### User-Level Installation

Copy to `~/.claude/agents/` for availability across all projects:

```bash
mkdir -p ~/.claude/agents
cp /path/to/04-subagents/code-reviewer.md ~/.claude/agents/
```

### Priority Resolution

When subagents with identical `name` fields exist in multiple locations:
1. **Project-level** (`.claude/agents/`) takes highest priority
2. **User-level** (`~/.claude/agents/`) takes lower priority
3. **CLI-defined** (`--agents` flag) medium priority

**Sources**: [04-subagents/README.md:56-68](), [04-subagents/README.md:570-610]()

---

## Comparison with Built-in Subagents

The example subagents demonstrate custom implementations compared to Claude Code's three built-in subagents:

| Aspect | Built-in: `explore` | Built-in: `plan` | Built-in: General-Purpose | Custom: `code-reviewer` | Custom: `secure-reviewer` |
|--------|---------------------|------------------|---------------------------|-------------------------|---------------------------|
| Model | Haiku (fast) | Sonnet | Sonnet | `inherit` | `inherit` |
| Tools | `Glob, Grep, Read, Bash` (read-only) | `Read, Glob, Grep, Bash` | All tools | `Read, Grep, Glob, Bash` | `Read, Grep` |
| Purpose | Fast searching | Pre-plan research | Complex tasks | Code quality review | Security audits |
| Customizable | No | No | No | Yes (via `.md` file) | Yes (via `.md` file) |
| Auto-invoke | System-controlled | Automatic in plan mode | User/system-controlled | User-configured ("PROACTIVELY") | User-configured |

**Key Differences**:
- Built-in subagents are hardcoded and not customizable
- Custom subagents use `inherit` for model flexibility
- Custom subagents have user-defined system prompts
- Custom subagents can be shared via version control

**Sources**: [04-subagents/README.md:148-187]()

---

## Best Practices from Examples

### Tool Access Strategy

The examples demonstrate progressive tool restriction:

1. **Start restrictive**: `secure-reviewer` with only `Read, Grep` [04-subagents/secure-reviewer.md:4]()
2. **Add search capabilities**: `code-reviewer` adds `Glob` for file finding [04-subagents/code-reviewer.md:4]()
3. **Add execution**: `test-engineer` adds `Bash` for test running [04-subagents/test-engineer.md:4]()
4. **Add creation**: `documentation-writer` adds `Write` for new files [04-subagents/documentation-writer.md:4]()
5. **Add modification**: `debugger` adds `Edit` for fixes [04-subagents/debugger.md:4]()
6. **Full access**: `implementation-agent` includes all tools [04-subagents/implementation-agent.md:4]()

### System Prompt Design

Effective patterns from the examples:

1. **Immediate action items**: All subagents include "When invoked:" steps
2. **Priority ordering**: `code-reviewer` uses numbered priorities [04-subagents/code-reviewer.md:17-24]()
3. **Structured output**: All define clear output formats with tables
4. **Concrete examples**: Provide code snippets and command examples
5. **Checklists**: `implementation-agent` and `debugger` include completion checklists

### Description Field Patterns

Effective `description` field designs:

- **Proactive trigger**: "Use PROACTIVELY" encourages automatic delegation
- **Context clues**: "after writing or modifying code" provides invocation context
- **Permission explanation**: "minimal permissions" sets expectations
- **Capability summary**: "complete tool access" clarifies scope

**Sources**: [04-subagents/README.md:383-436]()

---

## Related Features

- **[Subagents System](#5.2)**: Core architecture and configuration reference
- **[Skills System](#5.1)**: Auto-invoked capabilities (different from isolated context)
- **[Slash Commands](#3.1)**: User-invoked shortcuts (different from AI delegation)
- **[Complete Workflow Integration](#10.4)**: Examples combining subagents with other features
- **[Plugins](#7.1)**: Packaging subagents for distribution

---

# Page: Example Hooks

# Example Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-hooks/README.md](06-hooks/README.md)
- [06-hooks/context-tracker-tiktoken.py](06-hooks/context-tracker-tiktoken.py)
- [06-hooks/context-tracker.py](06-hooks/context-tracker.py)
- [08-checkpoints/checkpoint-examples.md](08-checkpoints/checkpoint-examples.md)
- [09-advanced-features/config-examples.json](09-advanced-features/config-examples.json)

</details>



This page provides detailed examples of hook implementations from the Claude How-To repository, with analysis of their design patterns, input/output protocols, and practical use cases. Each example demonstrates a different hook event type, validation pattern, or workflow integration.

For comprehensive documentation on hook concepts, configuration, events, and the input/output protocol, see [Hooks System](#6.2). For integrating hooks into complete workflows, see [Complete Workflow Integration](#10.4).

---

## Hook Categories Overview

The repository includes example hooks in three categories:

| Category | Hook Type | Purpose | Examples |
|----------|-----------|---------|----------|
| **Validation** | PreToolUse, UserPromptSubmit | Block dangerous operations before execution | `validate-bash.py`, `validate-prompt.py` |
| **Enhancement** | PostToolUse | Add context or perform actions after tool execution | `security-scan.py`, `format-code.sh` |
| **Monitoring** | UserPromptSubmit + Stop | Track metrics across request lifecycle | `context-tracker.py` |
| **Environment** | SessionStart | Initialize environment variables and state | Session initialization scripts |

**Sources:** [06-hooks/README.md:295-647]()

---

## Example 1: Context Usage Tracker

### Purpose

The context tracker monitors token consumption per request by pairing `UserPromptSubmit` (pre-request) and `Stop` (post-response) hooks to calculate the delta in token usage.

### Hook Workflow Diagram

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Claude CLI"
    participant Hook1 as "context-tracker.py<br/>(UserPromptSubmit)"
    participant TempFile as "/tmp/claude-context-{session_id}.json"
    participant Claude as "Claude Processing"
    participant Hook2 as "context-tracker.py<br/>(Stop)"
    
    User->>CLI: "Submit prompt"
    CLI->>Hook1: "stdin: hook_event_name=UserPromptSubmit<br/>transcript_path, session_id"
    Hook1->>Hook1: "read_transcript()<br/>count_tokens_estimate()"
    Hook1->>TempFile: "Save pre_tokens"
    Hook1-->>CLI: "exit 0"
    
    CLI->>Claude: "Process request"
    Claude->>Claude: "Generate response"
    Claude-->>CLI: "Response complete"
    
    CLI->>Hook2: "stdin: hook_event_name=Stop<br/>transcript_path, session_id"
    Hook2->>Hook2: "read_transcript()<br/>count_tokens_estimate()"
    Hook2->>TempFile: "Load pre_tokens"
    Hook2->>Hook2: "Calculate delta<br/>current - pre_tokens"
    Hook2->>Hook2: "stderr: Context usage report"
    Hook2-->>CLI: "exit 0"
    
    CLI->>User: "Display response + usage"
```

### Implementation: Character-Based Estimation

**File:** [06-hooks/context-tracker.py:1-127]()

#### Key Functions

| Function | Lines | Purpose |
|----------|-------|---------|
| `get_state_file()` | [25-27]() | Generate session-isolated temp file path |
| `count_tokens_estimate()` | [30-37]() | Character-based token estimation (~4 chars/token) |
| `read_transcript()` | [40-62]() | Parse JSONL transcript and extract text content |
| `handle_user_prompt_submit()` | [65-76]() | Pre-request hook: save baseline token count |
| `handle_stop()` | [79-111]() | Post-response hook: calculate and report delta |

#### Transcript Parsing Logic

The `read_transcript()` function handles multiple message formats:

```python
# Handles both string content and structured content blocks
if isinstance(msg.get("content"), str):
    content.append(msg["content"])
elif isinstance(msg.get("content"), list):
    for block in msg["content"]:
        if isinstance(block, dict) and block.get("type") == "text":
            content.append(block.get("text", ""))
```

**Reference:** [06-hooks/context-tracker.py:53-58]()

#### State Persistence Pattern

The hook uses temporary files for cross-hook state sharing:

```mermaid
graph LR
    subgraph "UserPromptSubmit Hook"
        A["Calculate<br/>current_tokens"]
        B["Save to<br/>/tmp/claude-context-{session_id}.json"]
    end
    
    subgraph "Stop Hook"
        C["Load<br/>pre_tokens"]
        D["Calculate<br/>current_tokens"]
        E["Delta =<br/>current - pre_tokens"]
        F["Report to stderr"]
    end
    
    A --> B
    B --> C
    C --> E
    D --> E
    E --> F
```

**Sources:** [06-hooks/context-tracker.py:25-76](), [06-hooks/context-tracker.py:79-111]()

### Implementation: Tiktoken Version

**File:** [06-hooks/context-tracker-tiktoken.py:1-150]()

The tiktoken version provides ~90-95% accuracy using the `p50k_base` encoding:

#### Token Counting Function

```python
def count_tokens(text: str) -> int:
    if TIKTOKEN_AVAILABLE:
        enc = tiktoken.get_encoding("p50k_base")
        return len(enc.encode(text))
    else:
        # Fallback to character estimation
        return len(text) // 4
```

**Reference:** [06-hooks/context-tracker-tiktoken.py:43-59]()

#### Accuracy Comparison

| Method | Accuracy | Dependencies | Speed | File |
|--------|----------|--------------|-------|------|
| Character estimation | ~80-90% | None | <1ms | `context-tracker.py` |
| tiktoken (p50k_base) | ~90-95% | `pip install tiktoken` | <10ms | `context-tracker-tiktoken.py` |

**Sources:** [06-hooks/README.md:654-660](), [06-hooks/context-tracker-tiktoken.py:43-59]()

### Configuration

Both versions use the same configuration, registering the script for both events:

```json
{
  "hooks": {
    "UserPromptSubmit": [{
      "hooks": [{
        "type": "command",
        "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py\""
      }]
    }],
    "Stop": [{
      "hooks": [{
        "type": "command",
        "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py\""
      }]
    }]
  }
}
```

**Sources:** [06-hooks/README.md:621-647]()

### Output Example

The hook reports usage to stderr (non-blocking):

```
Context (estimated): ~45,234 tokens (35.3% used, ~82,766 remaining)
This request: ~1,892 tokens
```

**Sources:** [06-hooks/context-tracker.py:104-110]()

---

## Example 2: Security Scanner

### Purpose

The security scanner analyzes file content after Write/Edit operations to detect hardcoded secrets and security issues, providing feedback to Claude without blocking the operation.

### Hook Event Flow

```mermaid
graph TD
    A["Tool: Write/Edit"] --> B["File content written"]
    B --> C["PostToolUse hook triggered"]
    C --> D["security-scan.py<br/>receives JSON via stdin"]
    D --> E{"tool_name in<br/>['Write', 'Edit']?"}
    E -->|No| F["exit 0<br/>(skip)"]
    E -->|Yes| G["Extract content from<br/>tool_input"]
    G --> H["Scan with<br/>SECRET_PATTERNS"]
    H --> I{"Secrets<br/>detected?"}
    I -->|No| J["exit 0<br/>(clean)"]
    I -->|Yes| K["Build additionalContext<br/>with warnings"]
    K --> L["stdout: JSON with<br/>hookSpecificOutput"]
    L --> M["Claude receives<br/>security warnings"]
```

### Implementation Analysis

**File:** [06-hooks/README.md:351-395]()

#### Pattern Matching

The scanner uses regex patterns for common security issues:

```python
SECRET_PATTERNS = [
    (r"password\s*=\s*['\"][^'\"]+['\"]", "Potential hardcoded password"),
    (r"api[_-]?key\s*=\s*['\"][^'\"]+['\"]", "Potential hardcoded API key"),
]
```

**Reference:** [06-hooks/README.md:361-364]()

#### Content Extraction Pattern

Handles both `Write` and `Edit` tool inputs:

```python
tool_input = input_data.get("tool_input", {})
content = tool_input.get("content", "") or tool_input.get("new_string", "")
file_path = tool_input.get("file_path", "")
```

This covers:
- `Write.content` - Full file content
- `Edit.new_string` - Replacement string content

**Reference:** [06-hooks/README.md:373-375]()

#### Output Protocol: Additional Context

When issues are found, the hook provides context to Claude via `additionalContext`:

```json
{
  "hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "additionalContext": "Security warnings for path/to/file.js: Potential hardcoded API key; Potential hardcoded password"
  }
}
```

**Reference:** [06-hooks/README.md:383-389]()

**Key behavior:** The hook exits with code 0 (does not block), but Claude receives the warnings as additional context for awareness.

**Sources:** [06-hooks/README.md:351-395]()

---

## Example 3: Bash Command Validator

### Purpose

The bash validator blocks dangerous shell commands before execution by examining the command string in `PreToolUse` hooks.

### Validation Flow Diagram

```mermaid
graph TD
    A["Claude proposes Bash tool"] --> B["PreToolUse hook triggered"]
    B --> C["validate-bash.py<br/>reads stdin JSON"]
    C --> D{"tool_name<br/>== 'Bash'?"}
    D -->|No| E["exit 0<br/>(allow)"]
    D -->|Yes| F["Extract command<br/>from tool_input"]
    F --> G["Check against<br/>BLOCKED_PATTERNS"]
    G --> H{"Dangerous<br/>pattern<br/>matched?"}
    H -->|No| I["exit 0<br/>(allow)"]
    H -->|Yes| J["stderr: Block message"]
    J --> K["exit 2<br/>(blocking error)"]
    K --> L["Claude sees error<br/>does not execute command"]
```

### Implementation Analysis

**File:** [06-hooks/README.md:297-349]()

#### Blocking Pattern Structure

```python
BLOCKED_PATTERNS = [
    (r"\brm\s+-rf\s+/", "Blocking dangerous rm -rf / command"),
    (r"\bsudo\s+rm", "Blocking sudo rm command"),
]
```

**Reference:** [06-hooks/README.md:307-310]()

#### Tool-Specific Guard

The validator immediately exits if not handling a Bash tool:

```python
tool_name = input_data.get("tool_name", "")
if tool_name != "Bash":
    sys.exit(0)
```

**Reference:** [06-hooks/README.md:315-317]()

#### Exit Code Protocol

| Exit Code | Behavior | Use Case |
|-----------|----------|----------|
| `0` | Allow operation | Pattern check passed |
| `2` | Block operation, show stderr | Dangerous pattern detected |

**Reference:** [06-hooks/README.md:322-324]()

### Configuration

```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{
        "type": "command",
        "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-bash.py\""
      }]
    }]
  }
}
```

**Sources:** [06-hooks/README.md:297-349]()

---

## Example 4: Auto-Format Code

### Purpose

The auto-format hook automatically formats code files after Write/Edit operations based on file extension, ensuring consistent code style without manual intervention.

### Formatter Selection Logic

```mermaid
graph TD
    A["PostToolUse:<br/>Write or Edit"] --> B["format-code.sh<br/>receives JSON"]
    B --> C["Extract file_path<br/>from tool_input"]
    C --> D{"File<br/>extension?"}
    D -->|".js .jsx .ts .tsx .json"| E["prettier --write"]
    D -->|".py"| F["black"]
    D -->|".go"| G["gofmt -w"]
    D -->|"other"| H["exit 0<br/>(no action)"]
    E --> I["Format file in-place"]
    F --> I
    G --> I
    I --> J["exit 0"]
```

### Implementation Analysis

**File:** [06-hooks/README.md:397-427]()

#### JSON Parsing in Bash

The script extracts fields using Python inline:

```bash
INPUT=$(cat)
TOOL_NAME=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_name', ''))")
FILE_PATH=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_input', {}).get('file_path', ''))")
```

**Reference:** [06-hooks/README.md:405-407]()

**Pattern:** Bash scripts handling JSON often use inline Python for parsing rather than tools like `jq` to minimize dependencies.

#### Tool Guard

```bash
if [ "$TOOL_NAME" != "Write" ] && [ "$TOOL_NAME" != "Edit" ]; then
    exit 0
fi
```

**Reference:** [06-hooks/README.md:409-411]()

#### Extension-Based Dispatching

```bash
case "$FILE_PATH" in
    *.js|*.jsx|*.ts|*.tsx|*.json)
        command -v prettier &>/dev/null && prettier --write "$FILE_PATH" 2>/dev/null
        ;;
    *.py)
        command -v black &>/dev/null && black "$FILE_PATH" 2>/dev/null
        ;;
    *.go)
        command -v gofmt &>/dev/null && gofmt -w "$FILE_PATH" 2>/dev/null
        ;;
esac
```

**Reference:** [06-hooks/README.md:414-424]()

**Design pattern:** Uses `command -v` to check for formatter availability before executing, gracefully skipping if not installed.

**Sources:** [06-hooks/README.md:397-427]()

---

## Example 5: Prompt Validator

### Purpose

The prompt validator examines user prompts before Claude processes them, blocking dangerous requests that could lead to data loss or security issues.

### Validation Pipeline

```mermaid
graph LR
    A["User submits<br/>prompt"] --> B["UserPromptSubmit<br/>hook triggered"]
    B --> C["validate-prompt.py"]
    C --> D["Extract user_prompt<br/>or prompt field"]
    D --> E["Check against<br/>BLOCKED_PATTERNS"]
    E --> F{"Dangerous<br/>pattern?"}
    F -->|No| G["exit 0<br/>(allow)"]
    F -->|Yes| H["Build JSON output:<br/>decision=block<br/>reason=message"]
    H --> I["stdout: JSON"]
    I --> J["Prompt blocked<br/>user sees reason"]
```

### Implementation Analysis

**File:** [06-hooks/README.md:429-461]()

#### Blocked Pattern Examples

```python
BLOCKED_PATTERNS = [
    (r"delete\s+(all\s+)?database", "Dangerous: database deletion"),
    (r"rm\s+-rf\s+/", "Dangerous: root deletion"),
]
```

**Reference:** [06-hooks/README.md:439-442]()

#### Field Extraction Pattern

The validator checks multiple possible field names:

```python
prompt = input_data.get("user_prompt", "") or input_data.get("prompt", "")
```

**Reference:** [06-hooks/README.md:446]()

**Rationale:** Different Claude Code versions may use different field names for the prompt text.

#### Blocking Output Protocol

```python
if re.search(pattern, prompt, re.IGNORECASE):
    output = {
        "decision": "block",
        "reason": f"Blocked: {message}"
    }
    print(json.dumps(output))
    sys.exit(0)
```

**Reference:** [06-hooks/README.md:449-455]()

**Key detail:** Exit code is 0, not 2. The `decision: "block"` field in JSON output triggers the block behavior for UserPromptSubmit hooks.

### Configuration

```json
{
  "hooks": {
    "UserPromptSubmit": [{
      "hooks": [{
        "type": "command",
        "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-prompt.py\""
      }]
    }]
  }
}
```

**Sources:** [06-hooks/README.md:429-461]()

---

## Example 6: Session Initialization

### Purpose

The `SessionStart` hook with `startup` matcher initializes environment variables and project state when a Claude Code session begins.

### Session Lifecycle

```mermaid
graph TD
    A["claude command<br/>executed"] --> B["SessionStart event<br/>matcher: startup"]
    B --> C["session-init.sh"]
    C --> D{"CLAUDE_ENV_FILE<br/>set?"}
    D -->|Yes| E["Append exports to<br/>$CLAUDE_ENV_FILE"]
    D -->|No| F["Skip env persistence"]
    E --> G["Environment vars<br/>available in session"]
    F --> H["exit 0"]
    G --> H
    H --> I["Session continues<br/>with initialized env"]
```

### Environment Variable Persistence

**Special variable:** `CLAUDE_ENV_FILE` - Only available in SessionStart hooks

**Pattern:** [06-hooks/README.md:196-203]()

```bash
#!/bin/bash
if [ -n "$CLAUDE_ENV_FILE" ]; then
  echo 'export NODE_ENV=development' >> "$CLAUDE_ENV_FILE"
fi
exit 0
```

**Behavior:** Variables written to `$CLAUDE_ENV_FILE` persist for the entire session and are available to all subsequent tools.

### Session Start Matchers

| Matcher | Triggered When | Use Case |
|---------|---------------|----------|
| `startup` | New session starts | Initial environment setup |
| `resume` | Session resumes from pause | Reconnect resources |
| `clear` | Conversation cleared | Reset state |
| `compact` | Context compacted | Cleanup before compaction |

**Sources:** [06-hooks/README.md:189-203]()

---

## Hook Implementation Patterns

### Pattern 1: Tool-Specific Filtering

Early exit pattern for hooks that only apply to specific tools:

```python
def main():
    input_data = json.load(sys.stdin)
    tool_name = input_data.get("tool_name", "")
    
    if tool_name not in ["Write", "Edit"]:
        sys.exit(0)  # Skip for other tools
    
    # Process Write/Edit specific logic
```

**Used in:** `security-scan.py`, `format-code.sh`

**Sources:** [06-hooks/README.md:369-371](), [06-hooks/README.md:409-411]()

### Pattern 2: Session-Isolated State

Using session ID in temporary file names for multi-session isolation:

```python
def get_state_file(session_id: str) -> str:
    return os.path.join(tempfile.gettempdir(), f"claude-context-{session_id}.json")
```

**Used in:** `context-tracker.py`, `context-tracker-tiktoken.py`

**Benefit:** Multiple Claude sessions can run concurrently without state conflicts.

**Sources:** [06-hooks/context-tracker.py:25-27]()

### Pattern 3: Stderr for Non-Blocking Feedback

Writing informational output to stderr instead of stdout:

```python
print(f"Context (estimated): ~{current_tokens:,} tokens", file=sys.stderr)
```

**Rationale:** stdout is reserved for JSON hook output. stderr provides feedback without affecting the hook protocol.

**Sources:** [06-hooks/context-tracker.py:104-110]()

### Pattern 4: Graceful Degradation

Checking for optional dependencies before use:

```bash
command -v prettier &>/dev/null && prettier --write "$FILE_PATH" 2>/dev/null
```

**Used in:** `format-code.sh`

**Benefit:** Hook continues to work even if specific formatters aren't installed.

**Sources:** [06-hooks/README.md:416-423]()

### Pattern 5: Flexible Field Extraction

Handling multiple possible field names:

```python
content = tool_input.get("content", "") or tool_input.get("new_string", "")
prompt = input_data.get("user_prompt", "") or input_data.get("prompt", "")
```

**Rationale:** Different tools and Claude versions may use different field names.

**Sources:** [06-hooks/README.md:374](), [06-hooks/README.md:446]()

---

## Hook Execution Model

### Parallel Execution

```mermaid
graph TD
    A["Event triggered"] --> B["Collect all matching hooks"]
    B --> C1["Hook 1<br/>executes"]
    B --> C2["Hook 2<br/>executes"]
    B --> C3["Hook 3<br/>executes"]
    C1 --> D["Wait for all"]
    C2 --> D
    C3 --> D
    D --> E["Merge results"]
    E --> F["Continue execution"]
```

**Key behaviors:**
- Matching hooks run in parallel (not sequential)
- All hooks must complete before continuing
- Results are merged (multiple hooks can contribute context)
- Identical commands are deduplicated

**Sources:** [06-hooks/README.md:800-807]()

### Timeout Handling

| Configuration | Default | Behavior |
|--------------|---------|----------|
| `timeout` field | 60 seconds | Hook killed after timeout |
| Exit code after timeout | Non-zero | Treated as non-blocking error |

```json
{
  "type": "command",
  "command": "python3 script.py",
  "timeout": 30
}
```

**Sources:** [06-hooks/README.md:54](), [06-hooks/README.md:804]()

---

## Testing and Debugging Hooks

### Standalone Testing Pattern

All example hooks can be tested independently with sample JSON:

```bash
# Test security scanner
echo '{"tool_name": "Write", "tool_input": {"file_path": "test.js", "content": "const api_key = \"secret123\""}}' | \
  python3 .claude/hooks/security-scan.py

# Test bash validator
echo '{"tool_name": "Bash", "tool_input": {"command": "rm -rf /"}}' | \
  python3 .claude/hooks/validate-bash.py
echo $?  # Should be 2 (blocking)

# Test context tracker (UserPromptSubmit)
echo '{"hook_event_name": "UserPromptSubmit", "session_id": "test123", "transcript_path": ""}' | \
  python3 .claude/hooks/context-tracker.py
```

**Sources:** [06-hooks/README.md:720-728]()

### Debug Mode

Enable detailed hook execution logging:

```bash
claude --debug
```

Verbose mode (in-session): Press `Ctrl+O`

**Sources:** [06-hooks/README.md:710-718]()

### Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Hook not executing | Matcher doesn't match | Verify pattern matches tool name exactly |
| JSON parsing error | Reading from args instead of stdin | Always use `json.load(sys.stdin)` |
| Unexpected blocking | Wrong exit code | Use 0 for allow, 2 for block |
| Missing fields | Tool input structure mismatch | Use `.get()` with defaults |
| Permission denied | Script not executable | Run `chmod +x script.sh` |

**Sources:** [06-hooks/README.md:809-827]()

---

## Complete Configuration Example

Multi-hook configuration demonstrating all example hooks together:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [{
          "type": "command",
          "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-bash.py\"",
          "timeout": 10
        }]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR/.claude/hooks/format-code.sh\"",
            "timeout": 30
          },
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/security-scan.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-prompt.py\""
          },
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py\""
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [{
          "type": "command",
          "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py\""
        }]
      }
    ],
    "SessionStart": [
      {
        "matcher": "startup",
        "hooks": [{
          "type": "command",
          "command": "\"$CLAUDE_PROJECT_DIR/.claude/hooks/session-init.sh\""
        }]
      }
    ]
  }
}
```

**Sources:** [06-hooks/README.md:730-798]()

---

# Page: Complete Workflow Integration

# Complete Workflow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-skills/README.md](03-skills/README.md)
- [03-skills/brand-voice/SKILL.md](03-skills/brand-voice/SKILL.md)
- [03-skills/code-review/SKILL.md](03-skills/code-review/SKILL.md)
- [03-skills/doc-generator/SKILL.md](03-skills/doc-generator/SKILL.md)
- [06-hooks/README.md](06-hooks/README.md)
- [06-hooks/context-tracker-tiktoken.py](06-hooks/context-tracker-tiktoken.py)
- [06-hooks/context-tracker.py](06-hooks/context-tracker.py)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



This document demonstrates how multiple Claude Code features work together in real-world development workflows. While individual features are powerful on their own, combining slash commands, memory, skills, subagents, MCP, hooks, and plugins creates sophisticated automation pipelines.

For individual feature documentation, see: [Slash Commands](#3.1), [Memory](#4.1), [Skills](#5.1), [Subagents](#5.2), [MCP Protocol](#6.1), [Hooks](#6.2), [Plugins](#7.1). For CLI usage in automation, see [CLI Reference](#2.1).

## Workflow Architecture Overview

**Diagram: Multi-Feature Integration Architecture**

```mermaid
graph TB
    subgraph "Input Layer"
        USER["User Request"]
        CLI["claude CLI<br/>(10-cli/)"]
        PROMPT["User Prompt"]
    end
    
    subgraph "Context Layer"
        MEMORY["CLAUDE.md Files<br/>(02-memory/)"]
        SKILLS["Skills<br/>(03-skills/)"]
        AGENTS["Subagents<br/>(04-subagents/)"]
    end
    
    subgraph "Execution Layer"
        SLASH["Slash Commands<br/>(.claude/commands/)"]
        MCP["MCP Servers<br/>(05-mcp/)"]
        TOOLS["Built-in Tools<br/>(Read, Write, Bash, etc)"]
    end
    
    subgraph "Automation Layer"
        PREHOOKS["PreToolUse Hooks<br/>(06-hooks/)"]
        POSTHOOKS["PostToolUse Hooks<br/>(06-hooks/)"]
        SESSIONHOOKS["Session Hooks<br/>(06-hooks/)"]
    end
    
    subgraph "Bundling Layer"
        PLUGINS["Plugins<br/>(07-plugins/)"]
    end
    
    USER --> CLI
    CLI --> PROMPT
    PROMPT --> MEMORY
    MEMORY --> SKILLS
    SKILLS --> AGENTS
    
    PROMPT --> SLASH
    SKILLS --> TOOLS
    AGENTS --> TOOLS
    SLASH --> TOOLS
    
    TOOLS --> PREHOOKS
    PREHOOKS --> MCP
    MCP --> POSTHOOKS
    
    PLUGINS -.-> SLASH
    PLUGINS -.-> AGENTS
    PLUGINS -.-> MCP
    PLUGINS -.-> PREHOOKS
    PLUGINS -.-> POSTHOOKS
    
    SESSIONHOOKS -.-> CLI
```

Sources: [README.md:611-660](), [06-hooks/README.md:66-81](), [10-cli/README.md:9-22]()

## Complete PR Review Workflow

This workflow demonstrates how slash commands, memory, skills, subagents, MCP, and hooks collaborate to perform comprehensive pull request reviews.

### Configuration

**Project Memory** - [./CLAUDE.md]()

```markdown
# Project Standards

## Code Review Requirements
- Security: No hardcoded credentials, SQL injection prevention
- Performance: Database query optimization, caching strategies
- Testing: Minimum 80% coverage, edge cases documented
- Style: Follow Airbnb JavaScript style guide

## Architecture Patterns
- Repository pattern for data access
- Service layer for business logic
- Controller layer for HTTP handling
- Dependency injection for testability
```

**Slash Command** - [.claude/commands/review-pr.md]()

```markdown
---
name: review-pr
description: Comprehensive pull request review with security, performance, and quality analysis
---

# PR Review Command

Perform comprehensive code review:

1. Fetch PR details via GitHub MCP
2. Load project standards from CLAUDE.md
3. Delegate to code-reviewer subagent for detailed analysis
4. Delegate to test-engineer subagent for test coverage
5. Run security-scan.sh hook on changed files
6. Synthesize findings into actionable report

Include:
- Security vulnerabilities
- Performance issues
- Code quality concerns
- Test coverage gaps
- Suggested improvements
```

**Subagent** - [.claude/agents/code-reviewer.md]()

```markdown
---
name: code-reviewer
description: Expert code reviewer focusing on security, performance, and maintainability. Use proactively after code changes or when users request code review.
---

You are a senior code reviewer specializing in:
- Security vulnerability detection
- Performance optimization
- Code quality assessment
- Best practices enforcement

Review code against project standards defined in CLAUDE.md.
Provide specific line-by-line feedback with examples.
```

**MCP Configuration** - [.claude/mcp.json]()

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    }
  }
}
```

**Hooks Configuration** - [.claude/settings.json]()

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/security-scan.sh",
            "timeout": 30
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py"
          }
        ]
      }
    ]
  }
}
```

Sources: [README.md:613-627](), [03-skills/code-review/SKILL.md:1-71](), [04-subagents/](), [05-mcp/](), [06-hooks/README.md:27-44]()

### Execution Flow

**Diagram: PR Review Workflow Execution**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "claude CLI"
    participant Memory as "CLAUDE.md"
    participant SlashCmd as "/review-pr"
    participant MCP as "github MCP"
    participant Subagent as "code-reviewer"
    participant Hook as "security-scan.sh"
    participant Tracker as "context-tracker.py"
    
    User->>CLI: "/review-pr #456"
    
    CLI->>Memory: Load project standards
    Memory-->>CLI: Code review requirements
    
    CLI->>SlashCmd: Execute slash command
    SlashCmd->>MCP: mcp__github__get_pr(456)
    MCP-->>SlashCmd: PR files, diff, metadata
    
    SlashCmd->>Subagent: Delegate review with context
    Note over Subagent: Isolated context<br/>with project standards
    
    Subagent->>Subagent: Analyze code against standards
    Subagent->>Hook: Write findings (triggers PostToolUse)
    Hook->>Hook: Run security scan
    Hook-->>Subagent: Security findings
    
    Subagent-->>SlashCmd: Comprehensive review
    SlashCmd->>Tracker: Stop hook triggered
    Tracker-->>CLI: Token usage report
    
    CLI->>User: Final review report
```

Sources: [README.md:613-627](), [06-hooks/README.md:114-133](), [06-hooks/context-tracker.py:1-127]()

### Example Interaction

```markdown
User: /review-pr 456

Claude:
📋 Loading project standards from CLAUDE.md...
✓ Loaded code review requirements
✓ Loaded architecture patterns

🔍 Fetching PR #456 via GitHub MCP...
✓ Retrieved 8 changed files
✓ Analyzed 247 lines added, 89 lines removed

👤 Delegating to code-reviewer subagent...

=== CODE REVIEW RESULTS ===

## Security Issues (2 Critical)

### Issue 1: SQL Injection Vulnerability
**File:** `src/services/UserService.js:45-52`
**Severity:** Critical
**Impact:** User input directly concatenated into SQL query

```javascript
// Current (Vulnerable)
const query = `SELECT * FROM users WHERE email = '${email}'`;

// Fix (Parameterized)
const query = 'SELECT * FROM users WHERE email = ?';
db.execute(query, [email]);
```

**Security Scan Result:** Detected pattern matching SQL injection risk

### Issue 2: Hardcoded API Key
**File:** `src/config/api.js:12`
**Severity:** Critical
**Impact:** API credentials exposed in source code

```javascript
// Current
const API_KEY = 'sk-prod-abc123xyz';

// Fix
const API_KEY = process.env.API_KEY;
```

## Performance Issues (1 High)

### N+1 Query Problem
**File:** `src/controllers/DashboardController.js:78-92`
**Severity:** High
**Complexity:** O(n) queries instead of O(1)

```javascript
// Current (N+1)
const users = await User.findAll();
for (const user of users) {
  user.posts = await Post.findByUserId(user.id); // 20+ queries
}

// Fix (JOIN)
const users = await User.findAll({
  include: [{ model: Post }] // 1 query
});
```

## Code Quality (3 Medium)

- Function `processUserData()` exceeds 50 lines (127 lines)
- Missing error handling in 4 async functions
- Inconsistent naming: `getUserData` vs `fetch_user_info`

## Test Coverage

- Current coverage: 68% (target: 80%)
- Missing tests for error scenarios in UserService
- No integration tests for authentication flow

## Recommendation

**Do not merge** until Critical security issues are resolved.
High priority performance issue should be fixed before production.

Context (estimated): ~12,450 tokens (9.7% used, ~115,550 remaining)
This request: ~8,234 tokens
```

Sources: [03-skills/code-review/SKILL.md:38-71](), [06-hooks/context-tracker.py:79-111]()

## CI/CD Integration Workflow

This workflow demonstrates headless mode, JSON output, hooks, and scripting integration for continuous integration pipelines.

### GitHub Actions Configuration

**.github/workflows/ai-review.yml**

```yaml
name: AI Code Review

on:
  pull_request:
    types: [opened, synchronize]

jobs:
  ai-review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Install Claude Code
        run: npm install -g @anthropic-ai/claude-code
      
      - name: Setup Hooks
        run: |
          mkdir -p .claude/hooks
          cp 06-hooks/security-scan.sh .claude/hooks/
          chmod +x .claude/hooks/*.sh
      
      - name: Configure Settings
        run: |
          cat > .claude/settings.json << 'EOF'
          {
            "hooks": {
              "PostToolUse": [{
                "matcher": "Write|Edit|Read",
                "hooks": [{
                  "type": "command",
                  "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/security-scan.sh"
                }]
              }]
            }
          }
          EOF
      
      - name: Run AI Review
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          claude -p \
            --output-format json \
            --max-turns 3 \
            --model sonnet \
            --permission-mode plan \
            --tools "Read,Grep,Glob" \
            "Review the changes in this PR for security vulnerabilities, 
             performance issues, and code quality. Output as JSON with 
             structure: {issues: [{severity, file, line, description}], 
             summary: string}" > review.json
      
      - name: Post Review Comment
        uses: actions/github-script@v7
        with:
          script: |
            const fs = require('fs');
            const review = JSON.parse(fs.readFileSync('review.json', 'utf8'));
            
            let comment = '## 🤖 AI Code Review\n\n';
            comment += `**Summary:** ${review.summary}\n\n`;
            
            if (review.issues.length > 0) {
              comment += '### Issues Found\n\n';
              review.issues.forEach(issue => {
                comment += `- **${issue.severity}**: \`${issue.file}:${issue.line}\`\n`;
                comment += `  ${issue.description}\n\n`;
              });
            } else {
              comment += '✅ No issues found\n';
            }
            
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: comment
            });
```

Sources: [10-cli/README.md:306-343](), [06-hooks/README.md:114-133]()

**Diagram: CI/CD Execution Pipeline**

```mermaid
graph TB
    subgraph "GitHub Actions"
        TRIGGER["PR Event"]
        CHECKOUT["Checkout Code"]
        INSTALL["Install claude CLI"]
        SETUP["Setup Hooks<br/>06-hooks/security-scan.sh"]
        CONFIG["Configure settings.json"]
    end
    
    subgraph "Claude Code Execution"
        CLI["claude -p<br/>--output-format json"]
        MEMORY["Load CLAUDE.md"]
        HOOKS["PostToolUse Hooks"]
        ANALYSIS["Code Analysis<br/>(Read-only)"]
    end
    
    subgraph "Result Processing"
        JSON["review.json Output"]
        PARSE["Parse JSON Results"]
        COMMENT["Post PR Comment"]
    end
    
    TRIGGER --> CHECKOUT
    CHECKOUT --> INSTALL
    INSTALL --> SETUP
    SETUP --> CONFIG
    CONFIG --> CLI
    
    CLI --> MEMORY
    MEMORY --> ANALYSIS
    ANALYSIS --> HOOKS
    HOOKS --> JSON
    
    JSON --> PARSE
    PARSE --> COMMENT
```

Sources: [10-cli/README.md:306-363](), [06-hooks/README.md:1-10]()

### Jenkins Pipeline Configuration

**Jenkinsfile**

```groovy
pipeline {
    agent any
    
    environment {
        ANTHROPIC_API_KEY = credentials('anthropic-api-key')
    }
    
    stages {
        stage('Setup') {
            steps {
                sh '''
                    npm install -g @anthropic-ai/claude-code
                    mkdir -p .claude/hooks
                    cp 06-hooks/*.sh .claude/hooks/
                    chmod +x .claude/hooks/*.sh
                '''
            }
        }
        
        stage('Security Scan') {
            steps {
                sh '''
                    claude -p \
                      --output-format json \
                      --permission-mode plan \
                      --tools "Read,Grep,Glob" \
                      "Scan for security vulnerabilities: hardcoded secrets, 
                       SQL injection, XSS. Return JSON." > security.json
                '''
            }
        }
        
        stage('Test Coverage Analysis') {
            steps {
                sh '''
                    claude -p \
                      --output-format json \
                      --max-turns 2 \
                      "Analyze test coverage. Identify untested critical paths. 
                       Return JSON with coverage_percent and missing_tests array." \
                      > coverage.json
                '''
            }
        }
        
        stage('Performance Review') {
            steps {
                sh '''
                    claude -p \
                      --output-format json \
                      --model opus \
                      "Review for N+1 queries, inefficient algorithms, 
                       missing indexes. Return JSON." > performance.json
                '''
            }
        }
        
        stage('Generate Report') {
            steps {
                sh '''
                    jq -s '.[0] + .[1] + .[2]' \
                      security.json coverage.json performance.json \
                      > full-report.json
                '''
                
                archiveArtifacts artifacts: 'full-report.json'
            }
        }
    }
    
    post {
        always {
            sh 'rm -f *.json'
        }
    }
}
```

Sources: [10-cli/README.md:346-363](), [README.md:73-90]()

## Team Onboarding Workflow

This workflow demonstrates how plugins, memory, and slash commands provide complete onboarding solutions for new team members.

### Plugin Structure

**Diagram: Team Onboarding Plugin Architecture**

```mermaid
graph TB
    subgraph "07-plugins/team-onboarding/"
        PLUGIN["plugin.yaml"]
        
        subgraph "Commands"
            SETUP["commands/setup-env.md"]
            LEARN["commands/learn-codebase.md"]
            STANDARDS["commands/check-standards.md"]
        end
        
        subgraph "Memory"
            PROJECT["memory/PROJECT-CLAUDE.md"]
            STYLE["memory/STYLE-GUIDE.md"]
        end
        
        subgraph "Agents"
            MENTOR["agents/onboarding-mentor.md"]
            REVIEWER["agents/friendly-reviewer.md"]
        end
        
        subgraph "Hooks"
            VALIDATE["hooks/validate-setup.sh"]
            GUIDE["hooks/guide-newcomer.py"]
        end
    end
    
    PLUGIN --> SETUP
    PLUGIN --> LEARN
    PLUGIN --> STANDARDS
    PLUGIN --> PROJECT
    PLUGIN --> STYLE
    PLUGIN --> MENTOR
    PLUGIN --> REVIEWER
    PLUGIN --> VALIDATE
    PLUGIN --> GUIDE
```

Sources: [07-plugins/](), [README.md:298-316]()

**Plugin Configuration** - [07-plugins/team-onboarding/plugin.yaml]()

```yaml
name: team-onboarding
version: 1.0.0
description: Complete onboarding solution for new team members

commands:
  - source: commands/setup-env.md
    target: commands/setup-env.md
  - source: commands/learn-codebase.md
    target: commands/learn-codebase.md
  - source: commands/check-standards.md
    target: commands/check-standards.md

memory:
  - source: memory/PROJECT-CLAUDE.md
    target: CLAUDE.md
  - source: memory/STYLE-GUIDE.md
    target: .claude/STYLE-GUIDE.md

agents:
  - source: agents/onboarding-mentor.md
    target: agents/onboarding-mentor.md
  - source: agents/friendly-reviewer.md
    target: agents/friendly-reviewer.md

hooks:
  - source: hooks/validate-setup.sh
    target: hooks/validate-setup.sh
  - source: hooks/guide-newcomer.py
    target: hooks/guide-newcomer.py

settings:
  hooks:
    SessionStart:
      - matcher: "startup"
        hooks:
          - type: command
            command: "$CLAUDE_PROJECT_DIR/.claude/hooks/validate-setup.sh"
    UserPromptSubmit:
      - hooks:
          - type: command
            command: "python3 $CLAUDE_PROJECT_DIR/.claude/hooks/guide-newcomer.py"
```

Sources: [07-plugins/](), [06-hooks/README.md:189-204]()

### Onboarding Execution Flow

**Diagram: New Developer Onboarding Sequence**

```mermaid
sequenceDiagram
    participant Dev as "New Developer"
    participant CLI as "claude CLI"
    participant Plugin as "team-onboarding Plugin"
    participant Setup as "validate-setup.sh"
    participant Memory as "PROJECT-CLAUDE.md"
    participant Mentor as "onboarding-mentor Subagent"
    participant Guide as "guide-newcomer.py Hook"
    
    Dev->>CLI: Install plugin
    CLI->>Plugin: /plugin install team-onboarding
    Plugin->>CLI: Install commands, memory, agents, hooks
    
    Dev->>CLI: Start session
    CLI->>Setup: SessionStart hook
    Setup->>Setup: Check git config
    Setup->>Setup: Check Node.js version
    Setup->>Setup: Check dependencies
    Setup-->>CLI: ✓ Environment validated
    
    Dev->>CLI: "/setup-env"
    CLI->>Memory: Load project standards
    CLI->>Mentor: Delegate to onboarding-mentor
    Mentor-->>Dev: Step-by-step setup guide
    
    Dev->>CLI: "How do I implement a new API endpoint?"
    CLI->>Guide: UserPromptSubmit hook
    Guide->>Guide: Detect learning question
    Guide-->>CLI: Add architectural context
    CLI->>Memory: Load API patterns
    CLI->>Mentor: Enhanced prompt with context
    Mentor-->>Dev: Guided explanation with examples
    
    Dev->>CLI: Create new endpoint
    CLI->>CLI: PostToolUse hook
    CLI-->>Dev: Friendly review feedback
```

Sources: [README.md:76](), [06-hooks/README.md:140-159](), [06-hooks/README.md:189-204]()

### Onboarding Hooks

**validate-setup.sh** - [.claude/hooks/validate-setup.sh]()

```bash
#!/bin/bash
# SessionStart hook - Validate developer environment

CHECKS_PASSED=0
CHECKS_FAILED=0

echo "🔍 Validating development environment..." >&2

# Check Git configuration
if git config user.name >/dev/null 2>&1; then
  echo "✓ Git user configured" >&2
  ((CHECKS_PASSED++))
else
  echo "✗ Git user not configured" >&2
  echo "  Run: git config --global user.name 'Your Name'" >&2
  ((CHECKS_FAILED++))
fi

# Check Node.js version
if command -v node >/dev/null 2>&1; then
  NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
  if [ "$NODE_VERSION" -ge 18 ]; then
    echo "✓ Node.js $(node --version)" >&2
    ((CHECKS_PASSED++))
  else
    echo "✗ Node.js version too old (need v18+)" >&2
    ((CHECKS_FAILED++))
  fi
else
  echo "✗ Node.js not installed" >&2
  ((CHECKS_FAILED++))
fi

# Check dependencies
if [ -f "package.json" ] && [ ! -d "node_modules" ]; then
  echo "⚠ Dependencies not installed" >&2
  echo "  Run: npm install" >&2
  ((CHECKS_FAILED++))
else
  echo "✓ Dependencies installed" >&2
  ((CHECKS_PASSED++))
fi

echo "" >&2
echo "Validation: $CHECKS_PASSED passed, $CHECKS_FAILED failed" >&2

if [ $CHECKS_FAILED -gt 0 ]; then
  OUTPUT=$(cat <<EOF
{
  "systemMessage": "⚠️ Development environment validation found $CHECKS_FAILED issue(s). Check the output for details."
}
EOF
)
  echo "$OUTPUT"
fi

exit 0
```

Sources: [06-hooks/README.md:189-204]()

**guide-newcomer.py** - [.claude/hooks/guide-newcomer.py]()

```python
#!/usr/bin/env python3
"""
UserPromptSubmit hook - Detect learning questions and add helpful context
"""
import json
import sys

LEARNING_PATTERNS = [
    "how do i",
    "how to",
    "what is",
    "explain",
    "why",
    "where should",
    "best practice",
    "should i use",
]

CONTEXT_MAP = {
    "api": "See API patterns in src/api/README.md. Follow repository pattern.",
    "test": "We use Jest with 80% coverage requirement. See tests/examples/",
    "deploy": "Use staging first. Deployment docs: docs/deployment.md",
    "database": "Use migrations in db/migrations/. Never modify schema directly.",
}

def main():
    data = json.load(sys.stdin)
    prompt = data.get("user_prompt", "").lower()
    
    # Detect if this is a learning question
    is_learning = any(pattern in prompt for pattern in LEARNING_PATTERNS)
    
    if not is_learning:
        sys.exit(0)
    
    # Add relevant context
    additional_context = []
    for keyword, context in CONTEXT_MAP.items():
        if keyword in prompt:
            additional_context.append(context)
    
    if additional_context:
        output = {
            "additionalContext": "🎓 **New Developer Context**:\n\n" + 
                                "\n".join(f"- {ctx}" for ctx in additional_context) +
                                "\n\n*Tip: Always check project documentation first!*"
        }
        print(json.dumps(output))
    
    sys.exit(0)

if __name__ == "__main__":
    main()
```

Sources: [06-hooks/README.md:140-159](), [06-hooks/README.md:205-253]()

## DevOps Deployment Workflow

This workflow demonstrates MCP integration, hooks for validation, and multi-stage deployment automation.

**Diagram: DevOps Deployment Integration**

```mermaid
graph TB
    subgraph "Pre-Deployment"
        USER["Deploy Request"]
        PREDEPLOY["PreToolUse Hook<br/>validate-environment.sh"]
        CHECKS["Environment Checks"]
    end
    
    subgraph "Deployment Execution"
        K8S["Kubernetes MCP<br/>05-mcp/k8s-mcp.json"]
        DEPLOY["Deploy Containers"]
        MONITOR["Monitor Rollout"]
    end
    
    subgraph "Post-Deployment"
        HEALTH["PostToolUse Hook<br/>health-check.sh"]
        SMOKE["Smoke Tests"]
        METRICS["Collect Metrics"]
    end
    
    subgraph "Notification"
        SLACK["Slack MCP<br/>05-mcp/slack-mcp.json"]
        NOTIFY["Team Notification"]
    end
    
    USER --> PREDEPLOY
    PREDEPLOY --> CHECKS
    CHECKS --> K8S
    K8S --> DEPLOY
    DEPLOY --> MONITOR
    MONITOR --> HEALTH
    HEALTH --> SMOKE
    SMOKE --> METRICS
    METRICS --> SLACK
    SLACK --> NOTIFY
```

Sources: [README.md:644-658](), [05-mcp/](), [06-hooks/README.md:66-81]()

### MCP Configuration

**kubernetes-mcp.json** - [.claude/mcp.json]()

```json
{
  "mcpServers": {
    "kubernetes": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-kubernetes"],
      "env": {
        "KUBECONFIG": "${HOME}/.kube/config"
      }
    },
    "slack": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-slack"],
      "env": {
        "SLACK_BOT_TOKEN": "${SLACK_BOT_TOKEN}",
        "SLACK_CHANNEL": "#deployments"
      }
    }
  }
}
```

Sources: [05-mcp/](), [README.md:236-255]()

### Deployment Hooks

**validate-environment.sh** - [.claude/hooks/validate-environment.sh]()

```bash
#!/bin/bash
# PreToolUse hook for deployment validation

INPUT=$(cat)
TOOL_NAME=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_name', ''))")

if [[ "$TOOL_NAME" != *"kubernetes"* ]] && [[ "$TOOL_NAME" != *"deploy"* ]]; then
  exit 0
fi

echo "🔒 Validating deployment environment..." >&2

# Check kubectl access
if ! kubectl cluster-info >/dev/null 2>&1; then
  echo "✗ Cannot connect to Kubernetes cluster" >&2
  echo '{"decision":"block","reason":"Kubernetes cluster unreachable"}' >&2
  exit 2
fi

# Check namespace exists
NAMESPACE=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_input', {}).get('namespace', 'default'))")
if ! kubectl get namespace "$NAMESPACE" >/dev/null 2>&1; then
  echo "✗ Namespace $NAMESPACE does not exist" >&2
  exit 2
fi

# Check deployment already running
DEPLOYMENT=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_input', {}).get('deployment', ''))")
if kubectl get deployment "$DEPLOYMENT" -n "$NAMESPACE" >/dev/null 2>&1; then
  echo "⚠️ Deployment $DEPLOYMENT already exists - will update" >&2
fi

echo "✓ Environment validation passed" >&2
exit 0
```

Sources: [06-hooks/README.md:82-110](), [README.md:644-658]()

**health-check.sh** - [.claude/hooks/health-check.sh]()

```bash
#!/bin/bash
# PostToolUse hook for deployment verification

INPUT=$(cat)
TOOL_NAME=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_name', ''))")

if [[ "$TOOL_NAME" != *"kubernetes"* ]] && [[ "$TOOL_NAME" != *"deploy"* ]]; then
  exit 0
fi

echo "🏥 Running post-deployment health checks..." >&2

NAMESPACE=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_input', {}).get('namespace', 'default'))")
DEPLOYMENT=$(echo "$INPUT" | python3 -c "import sys, json; print(json.load(sys.stdin).get('tool_input', {}).get('deployment', ''))")

# Wait for rollout
echo "Waiting for rollout to complete..." >&2
if ! kubectl rollout status deployment/"$DEPLOYMENT" -n "$NAMESPACE" --timeout=300s; then
  echo "✗ Deployment rollout failed" >&2
  OUTPUT=$(cat <<EOF
{
  "hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "additionalContext": "⚠️ Deployment rollout failed. Check pod logs with: kubectl logs -n $NAMESPACE -l app=$DEPLOYMENT"
  }
}
EOF
)
  echo "$OUTPUT"
  exit 0
fi

# Check pod health
READY=$(kubectl get deployment "$DEPLOYMENT" -n "$NAMESPACE" -o jsonpath='{.status.readyReplicas}')
DESIRED=$(kubectl get deployment "$DEPLOYMENT" -n "$NAMESPACE" -o jsonpath='{.spec.replicas}')

if [ "$READY" -eq "$DESIRED" ]; then
  echo "✓ All $DESIRED pods are ready" >&2
  OUTPUT=$(cat <<EOF
{
  "hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "additionalContext": "✅ Deployment successful: $READY/$DESIRED pods ready in namespace $NAMESPACE"
  }
}
EOF
)
else
  echo "⚠️ Only $READY/$DESIRED pods ready" >&2
  OUTPUT=$(cat <<EOF
{
  "hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "additionalContext": "⚠️ Partial deployment: Only $READY/$DESIRED pods ready. Check status with: kubectl get pods -n $NAMESPACE -l app=$DEPLOYMENT"
  }
}
EOF
)
fi

echo "$OUTPUT"
exit 0
```

Sources: [06-hooks/README.md:114-133](), [README.md:644-658]()

### Deployment Execution Example

```markdown
User: Deploy the auth-service to production

Claude:
🔧 Preparing deployment...

📋 Loading deployment configuration from CLAUDE.md
✓ Target: production namespace
✓ Service: auth-service
✓ Image: registry.example.com/auth-service:v2.3.1

🔒 Running pre-deployment validation...
✓ Kubernetes cluster reachable (prod-cluster-us-east-1)
✓ Namespace 'production' exists
✓ Current deployment running (will perform rolling update)
✓ Image exists in registry

🚀 Deploying via Kubernetes MCP...
⏳ Applying deployment manifest...
✓ Deployment updated
⏳ Waiting for rollout to complete...

🏥 Running health checks...
✓ Rollout complete: 3/3 pods ready
✓ Health endpoint responding (HTTP 200)
✓ Metrics endpoint available

📊 Deployment Summary:
- Namespace: production
- Deployment: auth-service
- Replicas: 3/3 ready
- Image: v2.3.1 (previously v2.3.0)
- Rollout time: 45 seconds

📢 Notifying team via Slack MCP...
✓ Sent notification to #deployments channel

Context (estimated): ~8,340 tokens (6.5% used, ~119,660 remaining)
This request: ~4,120 tokens
```

Sources: [README.md:644-658](), [06-hooks/context-tracker.py:79-111](), [05-mcp/]()

## Multi-Feature Configuration Matrix

This table shows which features are active in different workflow scenarios.

| Feature | PR Review | CI/CD | Onboarding | Deployment |
|---------|-----------|-------|------------|------------|
| **Slash Commands** | `/review-pr` | - | `/setup-env`, `/learn-codebase` | `/deploy` |
| **Memory (CLAUDE.md)** | Project standards | Code guidelines | Onboarding docs | Deploy config |
| **Skills** | `code-review-specialist` | - | - | - |
| **Subagents** | `code-reviewer`, `test-engineer` | - | `onboarding-mentor` | `deployment-specialist` |
| **MCP** | `github` | - | - | `kubernetes`, `slack` |
| **PreToolUse Hooks** | `validate-bash.py` | `security-scan.sh` | `validate-setup.sh` | `validate-environment.sh` |
| **PostToolUse Hooks** | `security-scan.sh` | - | - | `health-check.sh` |
| **Session Hooks** | `context-tracker.py` (Stop) | - | `validate-setup.sh` (SessionStart) | - |
| **CLI Flags** | Interactive | `-p`, `--output-format json`, `--max-turns 3` | Interactive | Interactive |
| **Permission Mode** | Default | `--permission-mode plan` | Default | Confirm for prod |

Sources: [README.md:57-90](), [06-hooks/README.md:66-81](), [10-cli/README.md:25-46]()

## Configuration File Hierarchy

Understanding how configurations cascade is critical for multi-feature workflows.

**Diagram: Configuration Loading Order**

```mermaid
graph TB
    subgraph "Global User Config"
        GLOBAL_MCP["~/.claude/mcp.json"]
        GLOBAL_SETTINGS["~/.claude/settings.json"]
        GLOBAL_MEMORY["~/.claude/CLAUDE.md"]
        GLOBAL_SKILLS["~/.claude/skills/"]
    end
    
    subgraph "Project Config"
        PROJECT_MCP[".claude/mcp.json"]
        PROJECT_SETTINGS[".claude/settings.json"]
        PROJECT_MEMORY["./CLAUDE.md"]
        PROJECT_SKILLS[".claude/skills/"]
        PROJECT_AGENTS[".claude/agents/"]
        PROJECT_COMMANDS[".claude/commands/"]
        PROJECT_HOOKS[".claude/hooks/"]
    end
    
    subgraph "Local Overrides"
        LOCAL_SETTINGS[".claude/settings.local.json"]
    end
    
    subgraph "CLI Overrides"
        CLI_FLAGS["--model, --tools, --mcp-config"]
    end
    
    subgraph "Precedence Order"
        LOAD["Loading Order:<br/>1. Global<br/>2. Project<br/>3. Local<br/>4. CLI"]
    end
    
    GLOBAL_MCP --> PROJECT_MCP
    GLOBAL_SETTINGS --> PROJECT_SETTINGS
    GLOBAL_MEMORY --> PROJECT_MEMORY
    GLOBAL_SKILLS --> PROJECT_SKILLS
    
    PROJECT_MCP --> LOCAL_SETTINGS
    PROJECT_SETTINGS --> LOCAL_SETTINGS
    PROJECT_MEMORY --> CLI_FLAGS
    PROJECT_SKILLS --> CLI_FLAGS
    PROJECT_AGENTS --> CLI_FLAGS
    PROJECT_COMMANDS --> CLI_FLAGS
    PROJECT_HOOKS --> CLI_FLAGS
    
    LOCAL_SETTINGS --> LOAD
    CLI_FLAGS --> LOAD
```

Sources: [README.md:505-608](), [06-hooks/README.md:19-24]()

## Complete Integration Example

This final example combines all features in a single complex workflow.

**Scenario:** Automated feature implementation with full quality gates

```bash
# 1. Start with planning
claude --model opus "/plan Implement rate limiting for API"

# 2. Continue with implementation (uses all loaded features)
User: "Proceed with approved plan"

# Automatic sequence:
# - Loads project memory (./CLAUDE.md)
# - Loads skills (code-review, api-documentation)
# - Creates files (triggers PreToolUse hooks)
# - Validates with security-scan.sh
# - Writes code (triggers PostToolUse hooks)
# - Formats code automatically
# - Delegates to test-engineer subagent for tests
# - Generates docs via doc-generator skill
# - Commits changes (triggers PreCommit hook)
# - Tracks context usage via Stop hook

# 3. Review before push
claude "/review-pr"

# 4. Deploy to staging
claude "/deploy staging"

# All configuration loaded from:
# - .claude/settings.json (hooks)
# - .claude/mcp.json (kubernetes, slack)
# - .claude/commands/ (slash commands)
# - .claude/agents/ (subagents)
# - .claude/skills/ (skills)
# - .claude/hooks/ (all hook scripts)
# - ./CLAUDE.md (project standards)
```

Sources: [README.md:611-660](), [10-cli/README.md:25-76](), [06-hooks/README.md:66-81]()

**Diagram: Complete Feature Integration Flow**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "claude CLI<br/>(10-cli/)"
    participant Memory as "CLAUDE.md<br/>(02-memory/)"
    participant Skills as "Skills<br/>(03-skills/)"
    participant Agents as "Subagents<br/>(04-subagents/)"
    participant MCP as "MCP Servers<br/>(05-mcp/)"
    participant PreHooks as "PreToolUse Hooks<br/>(06-hooks/)"
    participant PostHooks as "PostToolUse Hooks<br/>(06-hooks/)"
    participant Commands as "Slash Commands<br/>(01-slash-commands/)"
    
    User->>CLI: "/plan Feature X"
    CLI->>Memory: Load standards
    CLI->>Commands: Execute /plan command
    Commands-->>CLI: Implementation plan
    
    User->>CLI: "Proceed with plan"
    CLI->>Memory: Load API patterns
    CLI->>Skills: Auto-invoke relevant skills
    
    Skills->>PreHooks: About to write file
    PreHooks->>PreHooks: validate-bash.py
    PreHooks-->>Skills: Validation passed
    
    Skills->>Agents: Delegate to test-engineer
    Agents->>Agents: Generate tests
    Agents-->>Skills: Test files created
    
    Skills->>PostHooks: Files written
    PostHooks->>PostHooks: format-code.sh
    PostHooks->>PostHooks: security-scan.sh
    PostHooks-->>Skills: Quality checks passed
    
    User->>CLI: "/deploy staging"
    CLI->>Commands: Execute /deploy
    Commands->>MCP: kubernetes deploy
    MCP-->>Commands: Deployment complete
    
    Commands->>PostHooks: health-check.sh
    PostHooks-->>Commands: Health checks passed
    
    Commands->>MCP: slack notify
    MCP-->>CLI: Team notified
    
    CLI-->>User: Feature deployed successfully
```

Sources: [README.md:611-660](), [06-hooks/README.md:66-81](), [10-cli/README.md:9-22]()

---

# Page: Configuration & Extension

# Configuration & Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08-checkpoints/README.md](08-checkpoints/README.md)
- [08-checkpoints/checkpoint-examples.md](08-checkpoints/checkpoint-examples.md)
- [09-advanced-features/README.md](09-advanced-features/README.md)
- [09-advanced-features/config-examples.json](09-advanced-features/config-examples.json)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



This page documents the configuration system and extension mechanisms in Claude Code. It covers the configuration hierarchy (global, project, local), extension points for adding custom features, distribution methods, and common configuration patterns for different workflows.

For detailed information about specific configuration files and precedence rules, see [Configuration Files & Hierarchy](#11.1). For guidance on using OpenSpec instructions to define project standards, see [OpenSpec Instructions & Project Standards](#11.2).

---

## Configuration Architecture

Claude Code uses a layered configuration system that allows customization at multiple levels, from global user preferences to project-specific overrides.

**Configuration Hierarchy Overview**

```mermaid
graph TD
    User["User"]
    
    subgraph "Configuration Layers"
        Global["Global Config<br/>~/.claude/"]
        Project["Project Config<br/>.claude/"]
        Local["Local Overrides<br/>.claude/*.local"]
    end
    
    subgraph "Extension Types"
        Commands["commands/<br/>Slash Commands"]
        Skills["skills/<br/>Auto-invoked Capabilities"]
        Agents["agents/<br/>Specialized Subagents"]
        MCP["mcp.json<br/>External Tool Integration"]
        Hooks["hooks/<br/>Event Scripts"]
        Settings["settings.json<br/>Configuration File"]
    end
    
    User --> Global
    User --> Project
    Project --> Local
    
    Global --> Commands
    Global --> Skills
    Global --> Agents
    Global --> Hooks
    Global --> Settings
    
    Project --> Commands
    Project --> Skills
    Project --> Agents
    Project --> MCP
    Project --> Hooks
    Project --> Settings
    
    Local -.->|"Overrides"| Project
    Project -->|"Higher priority"| Global
    
    style Project fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Global fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Local fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:1-608](), [09-advanced-features/README.md:800-833]()

---

## Configuration Hierarchy

Claude Code loads configuration from three locations with increasing precedence:

| Priority | Location | Scope | Use Case |
|----------|----------|-------|----------|
| **1. Lowest** | `~/.claude/` | Global user settings | Personal preferences, tools used across projects |
| **2. Middle** | `.claude/` | Project-specific | Team standards, project workflows |
| **3. Highest** | `.claude/*.local` | Local overrides | Developer-specific tweaks (git-ignored) |

### Global Configuration

Located at `~/.claude/`, this contains user-wide preferences:

```bash
~/.claude/
├── CLAUDE.md              # Personal memory/preferences
├── commands/              # Personal slash commands
├── skills/                # Personal skills
├── agents/                # Personal subagents
├── hooks/                 # Personal event hooks
├── mcp.json              # MCP server configuration
└── config.json           # General settings
```

### Project Configuration

Located at `.claude/` in the project root, this defines team-wide standards:

```bash
.claude/
├── CLAUDE.md              # Project context/standards
├── commands/              # Project slash commands
├── skills/                # Project-specific skills
├── agents/                # Project subagents
├── hooks/                 # Project automation hooks
├── mcp.json              # Project MCP servers
└── config.json           # Project settings
```

### Local Overrides

Files ending in `.local` are loaded last and override project settings. These are typically added to `.gitignore`:

```bash
.claude/
├── config.local.json      # Developer-specific overrides
├── mcp.local.json         # Local MCP configuration
└── commands/*.local.md    # Local command variants
```

Sources: [README.md:506-608](), [09-advanced-features/README.md:803-807]()

---

## Extension Points

**Extension Points and File Locations**

```mermaid
graph LR
    subgraph "Extension Points"
        CMD["commands/"]
        SKILL["skills/"]
        AGENT["agents/"]
        MCP_FILE["mcp.json"]
        HOOK["hooks/"]
        SETTINGS["config.json"]
    end
    
    subgraph "Feature Mapping"
        CMD --> SlashCmd["Slash Commands<br/>.md files with YAML"]
        SKILL --> SkillDef["Skills<br/>SKILL.md + scripts/"]
        AGENT --> AgentDef["Subagents<br/>.md files with metadata"]
        MCP_FILE --> MCPServers["MCP Servers<br/>External tool configs"]
        HOOK --> HookScripts["Hook Scripts<br/>.sh or .py files"]
        SETTINGS --> ConfigOpts["Feature Configuration<br/>JSON settings"]
    end
    
    subgraph "Loading Mechanism"
        SlashCmd --> UserInvoke["User types /command"]
        SkillDef --> AutoInvoke["Auto-invoked by context"]
        AgentDef --> Delegate["Delegated by main agent"]
        MCPServers --> ToolCall["Called via /mcp__*"]
        HookScripts --> EventTrigger["Triggered by events"]
        ConfigOpts --> Behavior["Controls behavior"]
    end
    
    style CMD fill:#f9f9f9,stroke:#333
    style SKILL fill:#f9f9f9,stroke:#333
    style AGENT fill:#f9f9f9,stroke:#333
    style MCP_FILE fill:#f9f9f9,stroke:#333
    style HOOK fill:#f9f9f9,stroke:#333
    style SETTINGS fill:#f9f9f9,stroke:#333
```

Sources: [README.md:128-608]()

### Slash Commands Extension

Custom commands stored as `.md` files in `commands/` directory:

```
.claude/commands/optimize.md
.claude/commands/pr.md
.claude/commands/generate-api-docs.md
```

Sources: [README.md:128-152]()

### Skills Extension

Reusable capabilities in `skills/` directory with `SKILL.md` descriptor:

```
.claude/skills/code-review/
├── SKILL.md           # Metadata and instructions
├── scripts/           # Helper scripts
└── templates/         # Output templates
```

Sources: [README.md:182-203]()

### Subagents Extension

Specialized AI assistants defined in `agents/` directory:

```
.claude/agents/code-reviewer.md
.claude/agents/test-engineer.md
.claude/agents/secure-reviewer.md
```

Sources: [README.md:206-225]()

### MCP Server Extension

External tool integrations configured in `mcp.json`:

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    }
  }
}
```

Sources: [README.md:228-255]()

### Hooks Extension

Event-driven scripts in `hooks/` directory:

```
.claude/hooks/format-code.sh
.claude/hooks/pre-commit.sh
.claude/hooks/security-scan.sh
```

Configured via settings file or command-line flags.

Sources: [README.md:258-295]()

### Settings Configuration

Central configuration file at `.claude/config.json` or `~/.claude/config.json`:

```json
{
  "planning": {
    "autoEnter": true,
    "requireApproval": true
  },
  "permissions": {
    "mode": "unrestricted"
  },
  "hooks": {
    "PreToolUse:Write": "~/.claude/hooks/format-code.sh",
    "PreCommit": "npm test"
  }
}
```

Sources: [09-advanced-features/README.md:800-999]()

---

## Distribution Methods

**Distribution and Installation Flow**

```mermaid
graph TD
    subgraph "Source"
        Files["Custom Extensions"]
        Plugin["Plugin Bundle<br/>plugin.yaml"]
        Repo["Git Repository"]
    end
    
    subgraph "Installation Methods"
        Manual["Manual Copy<br/>cp files to .claude/"]
        PluginInstall["/plugin install"]
        GitClone["git clone + copy"]
    end
    
    subgraph "Destination"
        GlobalDest["~/.claude/<br/>Personal"]
        ProjectDest[".claude/<br/>Project"]
    end
    
    subgraph "Sharing"
        Team["Team via Git"]
        Community["Plugin Registry"]
        Individual["Direct File Share"]
    end
    
    Files --> Manual
    Plugin --> PluginInstall
    Repo --> GitClone
    
    Manual --> GlobalDest
    Manual --> ProjectDest
    
    PluginInstall --> GlobalDest
    PluginInstall --> ProjectDest
    
    GitClone --> ProjectDest
    
    ProjectDest --> Team
    PluginInstall --> Community
    GlobalDest --> Individual
    
    style Manual fill:#f9f9f9,stroke:#333
    style PluginInstall fill:#f9f9f9,stroke:#333
    style GitClone fill:#f9f9f9,stroke:#333
```

Sources: [README.md:572-608]()

### Manual Installation

Direct file copying for quick setup:

```bash
# Install slash command
cp 01-slash-commands/optimize.md .claude/commands/

# Install skill
cp -r 03-skills/code-review ~/.claude/skills/

# Install subagent
cp 04-subagents/code-reviewer.md .claude/agents/

# Install hook
cp 06-hooks/pre-commit.sh ~/.claude/hooks/
chmod +x ~/.claude/hooks/pre-commit.sh
```

Sources: [README.md:572-608]()

### Plugin System

Bundled installations with single command:

```bash
# Install plugin
/plugin install pr-review

# List available plugins
/plugin list

# Uninstall plugin
/plugin uninstall pr-review
```

Plugin structure bundles multiple features:

```
07-plugins/pr-review/
├── plugin.yaml         # Plugin metadata
├── commands/           # Bundled slash commands
├── agents/             # Bundled subagents
├── hooks/              # Bundled hooks
└── mcp.json           # MCP configuration
```

Sources: [README.md:297-316]()

### Git Version Control

Team distribution via repository:

```bash
# Clone repository with configurations
git clone https://github.com/org/project-claude-config.git

# Install project configurations
cp -r project-claude-config/.claude /path/to/project/

# Update configurations
cd project-claude-config
git pull
cp -r .claude /path/to/project/
```

Sources: [README.md:572-608]()

---

## Configuration File Structure

**Common Configuration Sections**

```mermaid
graph TD
    ConfigFile["config.json"]
    
    ConfigFile --> General["general<br/>model, temperature"]
    ConfigFile --> Planning["planning<br/>autoEnter, requireApproval"]
    ConfigFile --> Thinking["extendedThinking<br/>enabled, showProcess"]
    ConfigFile --> Background["backgroundTasks<br/>maxConcurrentTasks"]
    ConfigFile --> Permissions["permissions<br/>mode, allowed tools"]
    ConfigFile --> Sessions["sessions<br/>autoSave, maxSessions"]
    ConfigFile --> Checkpoints["checkpoints<br/>autoCheckpoint, interval"]
    ConfigFile --> Hooks["hooks<br/>event mappings"]
    ConfigFile --> MCP["mcp<br/>server definitions"]
    ConfigFile --> UI["ui<br/>theme, colors"]
    ConfigFile --> Performance["performance<br/>cache, parallel"]
    ConfigFile --> Logging["logging<br/>level, file"]
    
    style ConfigFile fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [09-advanced-features/README.md:800-933]()

### Complete Configuration Example

```json
{
  "general": {
    "model": "claude-sonnet-4-5",
    "temperature": 0.7,
    "maxTokens": 8000
  },
  "planning": {
    "autoEnter": true,
    "complexityThreshold": 3,
    "requireApproval": true,
    "showTimeEstimates": true
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true,
    "minThinkingTime": 5,
    "maxThinkingTime": 60
  },
  "backgroundTasks": {
    "enabled": true,
    "maxConcurrentTasks": 5,
    "notifyOnCompletion": true,
    "autoCleanup": true
  },
  "permissions": {
    "mode": "unrestricted",
    "requireConfirmationFor": ["Bash:rm", "Git:push --force"],
    "blockedCommands": ["dd", "mkfs"]
  },
  "sessions": {
    "autoSave": true,
    "autoSaveInterval": 300,
    "maxSessions": 10,
    "persistHistory": true
  },
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 30,
    "maxCheckpoints": 20
  },
  "hooks": {
    "PreToolUse:Write": "prettier --write ${file_path}",
    "PostToolUse:Write": "eslint ${file_path}",
    "PreCommit": "npm test"
  },
  "mcp": {
    "enabled": true,
    "servers": {
      "github": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-github"],
        "env": {
          "GITHUB_TOKEN": "${GITHUB_TOKEN}"
        }
      }
    }
  }
}
```

Sources: [09-advanced-features/README.md:813-933]()

### Configuration Sections

| Section | Purpose | Key Options |
|---------|---------|-------------|
| `general` | Model selection, temperature | `model`, `temperature`, `maxTokens` |
| `planning` | Planning mode behavior | `autoEnter`, `requireApproval`, `complexityThreshold` |
| `extendedThinking` | Deep reasoning control | `enabled`, `showThinkingProcess`, `maxThinkingTime` |
| `backgroundTasks` | Long-running operations | `enabled`, `maxConcurrentTasks`, `notifyOnCompletion` |
| `permissions` | Tool access control | `mode`, `requireConfirmationFor`, `blockedCommands` |
| `sessions` | Session management | `autoSave`, `autoSaveInterval`, `maxSessions` |
| `checkpoints` | State snapshots | `autoCheckpoint`, `autoCheckpointInterval`, `maxCheckpoints` |
| `hooks` | Event-driven automation | Event-to-script mappings |
| `mcp` | External integrations | Server definitions with commands and environment |
| `ui` | Interface preferences | `theme`, `colorEnabled`, `compactMode` |
| `performance` | Performance tuning | `cacheEnabled`, `parallelTasks`, `maxParallelTasks` |
| `logging` | Logging behavior | `level`, `file`, `maxSize` |

Sources: [09-advanced-features/README.md:813-933](), [09-advanced-features/config-examples.json:1-254]()

---

## Environment Variables

Environment variables override configuration file settings:

| Variable | Purpose | Example |
|----------|---------|---------|
| `ANTHROPIC_API_KEY` | API authentication | `sk-ant-...` |
| `CLAUDE_MODEL` | Default model | `claude-opus-4` |
| `CLAUDE_PLANNING_MODE` | Enable planning | `true` |
| `CLAUDE_EXTENDED_THINKING` | Enable extended thinking | `true` |
| `CLAUDE_PERMISSION_MODE` | Permission level | `confirm`, `readonly`, `unrestricted` |
| `CLAUDE_LOG_LEVEL` | Logging verbosity | `debug`, `info`, `warn`, `error` |
| `GITHUB_TOKEN` | GitHub MCP authentication | Token value |
| `DATABASE_URL` | Database MCP connection | Connection string |

**Usage Example:**

```bash
# Set environment variables
export ANTHROPIC_API_KEY=sk-ant-...
export CLAUDE_MODEL=claude-opus-4
export CLAUDE_PERMISSION_MODE=confirm
export GITHUB_TOKEN=ghp_...

# Run Claude Code with environment configuration
claude "review this PR"
```

Sources: [09-advanced-features/README.md:934-954](), [README.md:242-255]()

---

## Configuration Profiles for Common Use Cases

**Use Case Configuration Patterns**

```mermaid
graph TD
    subgraph "Development Workflows"
        Dev["Development<br/>unrestricted + auto-planning"]
        Review["Code Review<br/>readonly + extended thinking"]
        Learning["Learning<br/>confirm + checkpoints"]
    end
    
    subgraph "Production Workflows"
        Prod["Production<br/>confirm + hooks"]
        CICD["CI/CD<br/>headless + logging"]
        Security["Security Audit<br/>readonly + extended thinking"]
    end
    
    subgraph "Collaboration Workflows"
        Pair["Pair Programming<br/>confirm + planning"]
        Refactor["Refactoring<br/>checkpoints + hooks"]
        Docs["Documentation<br/>unrestricted + hooks"]
    end
    
    subgraph "Configuration Elements"
        Model["Model Selection"]
        Perms["Permission Mode"]
        Features["Feature Toggles"]
        Hooks["Automation Hooks"]
    end
    
    Dev --> Model
    Review --> Perms
    Learning --> Features
    Prod --> Hooks
    CICD --> Model
    Security --> Perms
    Pair --> Features
    Refactor --> Features
    Docs --> Hooks
    
    style Dev fill:#f9f9f9,stroke:#333
    style Review fill:#f9f9f9,stroke:#333
    style CICD fill:#f9f9f9,stroke:#333
```

Sources: [09-advanced-features/config-examples.json:1-254]()

### Development Configuration

Active development with full automation:

```json
{
  "general": {
    "model": "claude-sonnet-4-5",
    "temperature": 0.7
  },
  "planning": {
    "autoEnter": true,
    "requireApproval": true
  },
  "permissions": {
    "mode": "unrestricted"
  },
  "backgroundTasks": {
    "enabled": true,
    "maxConcurrentTasks": 3
  },
  "hooks": {
    "PreToolUse:Write": "prettier --write ${file_path}",
    "PostToolUse:Write": "eslint ${file_path}",
    "PreCommit": "npm test"
  }
}
```

Sources: [09-advanced-features/config-examples.json:5-31]()

### Code Review Configuration

Read-only with deep analysis:

```json
{
  "general": {
    "model": "claude-sonnet-4-5",
    "temperature": 0.3
  },
  "permissions": {
    "mode": "readonly"
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true
  }
}
```

Sources: [09-advanced-features/config-examples.json:33-52]()

### CI/CD Configuration

Automated with error handling:

```json
{
  "general": {
    "model": "claude-sonnet-4-5",
    "temperature": 0
  },
  "permissions": {
    "mode": "unrestricted"
  },
  "headless": {
    "exitOnError": true,
    "verbose": true,
    "timeout": 3600
  },
  "logging": {
    "level": "debug",
    "file": "./ci-claude.log"
  }
}
```

Sources: [09-advanced-features/config-examples.json:109-134]()

### Production Deployment Configuration

Safety-focused with confirmations:

```json
{
  "general": {
    "model": "claude-opus-4",
    "temperature": 0.1
  },
  "permissions": {
    "mode": "confirm",
    "requireConfirmationFor": ["Bash", "Git", "Write", "Edit"]
  },
  "hooks": {
    "PreCommit": "npm test && npm run lint && npm run build",
    "PrePush": "npm run test:e2e",
    "PostPush": "~/.claude/hooks/notify-team.sh"
  },
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 10
  }
}
```

Sources: [09-advanced-features/config-examples.json:81-107]()

### Refactoring Configuration

Heavy checkpoint usage with validation:

```json
{
  "general": {
    "model": "claude-opus-4",
    "temperature": 0.3
  },
  "planning": {
    "autoEnter": true,
    "requireApproval": true
  },
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 10,
    "maxCheckpoints": 30
  },
  "hooks": {
    "PreToolUse:Edit": "~/.claude/hooks/backup-file.sh ${file_path}",
    "PostToolUse:Edit": "npm test -- --findRelatedTests ${file_path}"
  },
  "permissions": {
    "mode": "confirm"
  }
}
```

Sources: [09-advanced-features/config-examples.json:208-234]()

---

## CLI Configuration Overrides

Command-line flags override all configuration files:

```bash
# Override model
claude --model opus "complex task"

# Override permission mode
claude --permission-mode plan "review code"

# Override tools
claude --tools "Read,Grep,Glob" "find issues"

# Override system prompt
claude --append-system-prompt "Always use TypeScript"

# Load custom MCP config
claude --mcp-config ./custom-mcp.json

# Load custom settings
claude --settings ./custom-config.json
```

**Common CLI Override Patterns:**

| Use Case | CLI Flags |
|----------|-----------|
| Quick review | `claude --permission-mode plan --tools "Read,Grep"` |
| Safe experimentation | `claude --permission-mode confirm` |
| CI/CD pipeline | `claude -p --max-turns 3 --output-format json` |
| Custom agent | `claude --agents '{"reviewer": {...}}'` |
| Restricted automation | `claude --allowedTools "Read,Glob"` |

Sources: [10-cli/README.md:78-195]()

---

## Configuration Management

**Configuration Update Flow**

```mermaid
graph LR
    subgraph "Read Configuration"
        LoadGlobal["Load ~/.claude/config.json"]
        LoadProject["Load .claude/config.json"]
        LoadLocal["Load .claude/config.local.json"]
        LoadEnv["Load Environment Variables"]
        LoadCLI["Load CLI Flags"]
    end
    
    subgraph "Merge Strategy"
        Merge["Merge Configuration<br/>Higher priority overwrites"]
    end
    
    subgraph "Apply Configuration"
        Runtime["Runtime Behavior"]
    end
    
    LoadGlobal --> Merge
    LoadProject --> Merge
    LoadLocal --> Merge
    LoadEnv --> Merge
    LoadCLI --> Merge
    
    Merge --> Runtime
    
    style Merge fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Runtime fill:#f9f9f9,stroke:#333
```

Sources: [09-advanced-features/README.md:955-999]()

### Configuration Commands

```bash
# Show current configuration
/config show

# Set configuration value
/config set planning.autoEnter false

# Reset to defaults
/config reset

# Export configuration
/config export ~/my-config.json

# Import configuration
/config import ~/my-config.json
```

Sources: [09-advanced-features/README.md:956-974]()

### Per-Project Configuration

Create project-specific settings in `.claude/config.json`:

```json
{
  "hooks": {
    "PreCommit": "npm test && npm run lint"
  },
  "permissions": {
    "mode": "confirm"
  },
  "mcp": {
    "servers": {
      "project-db": {
        "command": "mcp-postgres",
        "env": {
          "DATABASE_URL": "${PROJECT_DB_URL}"
        }
      }
    }
  }
}
```

Add `.local` files to `.gitignore` for developer-specific overrides:

```
# .gitignore
.claude/*.local
.claude/config.local.json
.claude/mcp.local.json
```

Sources: [09-advanced-features/README.md:976-999]()

---

## Best Practices

### Configuration Organization

| Practice | Recommendation |
|----------|----------------|
| **Global vs Project** | Use global for personal preferences, project for team standards |
| **Version Control** | Commit `.claude/` to git, ignore `.claude/*.local` |
| **Documentation** | Document custom configurations in project README |
| **Minimal Override** | Only override necessary settings, inherit defaults |
| **Environment Separation** | Use different profiles for dev/staging/production |

### Extension Distribution

| Practice | Recommendation |
|----------|----------------|
| **Naming Conventions** | Use descriptive names: `code-review-python.md` not `review.md` |
| **Documentation** | Include usage examples in command/skill descriptions |
| **Testing** | Test extensions in isolated environment before team distribution |
| **Versioning** | Version control custom extensions with semantic versioning |
| **Dependencies** | Document required tools/packages in extension comments |

### Security Considerations

| Practice | Recommendation |
|----------|----------------|
| **Credentials** | Never hardcode credentials; use environment variables |
| **Git Ignore** | Add `.local` files and sensitive configs to `.gitignore` |
| **Permission Modes** | Use `confirm` or `readonly` for production operations |
| **Hook Validation** | Review hook scripts before execution |
| **MCP Security** | Validate MCP server sources and permissions |

Sources: [README.md:662-680](), [09-advanced-features/README.md:1003-1033]()

---

## Configuration Examples by Feature

### Hooks Configuration

```json
{
  "hooks": {
    "PreToolUse:Write": "~/.claude/hooks/format-code.sh ${file_path}",
    "PostToolUse:Write": "~/.claude/hooks/security-scan.sh ${file_path}",
    "PreCommit": "~/.claude/hooks/pre-commit.sh",
    "PostCommit": "~/.claude/hooks/notify-team.sh",
    "UserPromptSubmit": "~/.claude/hooks/validate-prompt.sh"
  }
}
```

Sources: [README.md:273-286](), [09-advanced-features/README.md:890-896]()

### MCP Configuration

```json
{
  "mcp": {
    "enabled": true,
    "servers": {
      "github": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-github"],
        "env": {
          "GITHUB_TOKEN": "${GITHUB_TOKEN}"
        }
      },
      "database": {
        "command": "mcp-postgres",
        "env": {
          "DATABASE_URL": "${DATABASE_URL}"
        }
      }
    }
  }
}
```

Sources: [README.md:240-255](), [09-advanced-features/README.md:897-909]()

### Checkpoint Configuration

```json
{
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 30,
    "maxCheckpoints": 20,
    "compressionEnabled": true,
    "includeFileContents": true
  }
}
```

Sources: [08-checkpoints/README.md:345-366]()

### Planning and Thinking Configuration

```json
{
  "planning": {
    "autoEnter": true,
    "complexityThreshold": 3,
    "requireApproval": true,
    "showTimeEstimates": true
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true,
    "minThinkingTime": 5,
    "maxThinkingTime": 60
  }
}
```

Sources: [09-advanced-features/README.md:145-154](), [09-advanced-features/README.md:258-269]()

---

## Related Documentation

- [Configuration Files & Hierarchy](#11.1) - Detailed configuration file structure and precedence
- [OpenSpec Instructions & Project Standards](#11.2) - Using OpenSpec for project standards
- [Slash Commands](#3.1) - Creating custom slash commands
- [Skills System](#5.1) - Building reusable skills
- [Subagents](#5.2) - Configuring specialized AI assistants
- [Hooks System](#6.2) - Event-driven automation configuration
- [Plugins](#7.1) - Plugin structure and distribution
- [Advanced Features](#8) - Feature-specific configuration options
- [CLI Interface](#2.1) - Command-line configuration overrides

---

# Page: Configuration Files & Hierarchy

# Configuration Files & Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-hooks/README.md](06-hooks/README.md)
- [06-hooks/context-tracker-tiktoken.py](06-hooks/context-tracker-tiktoken.py)
- [06-hooks/context-tracker.py](06-hooks/context-tracker.py)
- [08-checkpoints/README.md](08-checkpoints/README.md)
- [08-checkpoints/checkpoint-examples.md](08-checkpoints/checkpoint-examples.md)
- [09-advanced-features/README.md](09-advanced-features/README.md)
- [09-advanced-features/config-examples.json](09-advanced-features/config-examples.json)

</details>



This document explains the configuration system in Claude Code, including the hierarchy of configuration files, precedence rules, file locations, settings structure, and environment variables. Configuration controls Claude Code's behavior across features like hooks, permissions, planning mode, MCP integration, and more.

For information about OpenSpec instruction files and project standards, see [OpenSpec Instructions & Project Standards](#11.2). For hooks-specific configuration details, see the hooks documentation at [Hooks System](#6.2).

---

## Configuration File Hierarchy

Claude Code uses a three-tier configuration hierarchy that allows settings to be defined at global, project, and local levels. Project-level settings take precedence over global settings, and local settings override both.

**Configuration Hierarchy Diagram**

```mermaid
graph TB
    subgraph "Configuration Precedence (Highest to Lowest)"
        LOCAL["Local Project<br/>.claude/settings.local.json<br/>.claude/*.local<br/>(git-ignored)"]
        PROJECT["Project Settings<br/>.claude/settings.json<br/>.claude/config.json<br/>(version controlled)"]
        GLOBAL["Global User Settings<br/>~/.claude/settings.json<br/>~/.claude/config.json<br/>~/.config/claude-code/settings.json"]
    end
    
    USER[User] --> LOCAL
    LOCAL -->|Overrides| PROJECT
    PROJECT -->|Overrides| GLOBAL
    GLOBAL --> DEFAULTS[Built-in Defaults]
    
    LOCAL -.->|Not committed| GIT[.gitignore]
    PROJECT -.->|Committed| GIT
    
    FEATURES[Claude Code Features] --> MERGED[Merged Configuration]
    MERGED --> LOCAL
```

Sources: [06-hooks/README.md:19-23](), [09-advanced-features/README.md:803-807]()

---

## Configuration File Locations

Claude Code reads configuration from multiple locations in a specific order. Each location serves a different purpose in the configuration hierarchy.

### File Location Table

| Priority | Location | Purpose | Version Control | Scope |
|----------|----------|---------|-----------------|-------|
| **1 (Highest)** | `.claude/settings.local.json` | Developer-specific overrides | ❌ Never commit | Current project |
| **2** | `.claude/settings.json` | Project team settings | ✅ Commit | Current project |
| **3** | `.claude/config.json` | Alternative project config | ✅ Commit | Current project |
| **4** | `~/.claude/settings.json` | User global settings | ❌ Personal | All projects |
| **5** | `~/.claude/config.json` | Alternative user config | ❌ Personal | All projects |
| **6 (Lowest)** | `~/.config/claude-code/settings.json` | XDG standard location | ❌ Personal | All projects |

Sources: [06-hooks/README.md:19-23](), [09-advanced-features/README.md:803-807]()

### Configuration File Types

**Project-Level Files** (`.claude/` directory):
- **`settings.json`**: Main project configuration (hooks, MCP, permissions)
- **`settings.local.json`**: Developer-specific overrides (not version controlled)
- **`config.json`**: Alternative configuration file name

**Global User Files** (`~/.claude/` directory):
- **`settings.json`**: Personal preferences across all projects
- **`config.json`**: Alternative global configuration
- Hooks scripts in `~/.claude/hooks/`

**XDG Standard Location** (`~/.config/claude-code/`):
- **`settings.json`**: Alternative global location following XDG Base Directory specification

Sources: [06-hooks/README.md:19-23](), [09-advanced-features/README.md:803-807]()

---

## Configuration Precedence and Merging

Configuration files are merged using a specific precedence order. Later configurations override earlier ones, but merging is deep (nested objects are merged, not replaced).

**Configuration Merging Flow**

```mermaid
graph LR
    DEFAULTS["Built-in Defaults"] --> MERGE1[Merge]
    XDG["~/.config/claude-code/settings.json"] --> MERGE1
    
    MERGE1 --> MERGE2[Merge]
    GLOBAL_CONFIG["~/.claude/config.json"] --> MERGE2
    
    MERGE2 --> MERGE3[Merge]
    GLOBAL_SETTINGS["~/.claude/settings.json"] --> MERGE3
    
    MERGE3 --> MERGE4[Merge]
    PROJECT_CONFIG[".claude/config.json"] --> MERGE4
    
    MERGE4 --> MERGE5[Merge]
    PROJECT_SETTINGS[".claude/settings.json"] --> MERGE5
    
    MERGE5 --> MERGE6[Merge]
    LOCAL_SETTINGS[".claude/settings.local.json"] --> MERGE6
    
    MERGE6 --> FINAL[Final Configuration]
```

Sources: [06-hooks/README.md:19-23](), [09-advanced-features/README.md:803-807]()

### Merging Behavior

**Deep Merge Example:**

Global settings (`~/.claude/settings.json`):
```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [{"type": "command", "command": "global-validator.sh"}]
      }
    ]
  },
  "permissions": {
    "mode": "unrestricted"
  }
}
```

Project settings (`.claude/settings.json`):
```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write",
        "hooks": [{"type": "command", "command": "format.sh"}]
      }
    ]
  },
  "permissions": {
    "mode": "confirm"
  }
}
```

**Merged Result:**
```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [{"type": "command", "command": "global-validator.sh"}]
      },
      {
        "matcher": "Write",
        "hooks": [{"type": "command", "command": "format.sh"}]
      }
    ]
  },
  "permissions": {
    "mode": "confirm"
  }
}
```

Note: Hook arrays are concatenated, but scalar values (like `permissions.mode`) are replaced.

Sources: [06-hooks/README.md:19-44](), [06-hooks/README.md:730-798]()

---

## Settings File Structure

The `settings.json` file contains configuration for all Claude Code features. Each top-level key configures a specific feature or system.

### Complete Settings Schema

```json
{
  "general": {
    "model": "claude-sonnet-4-5",
    "temperature": 0.7,
    "maxTokens": 8000,
    "theme": "dark"
  },
  "hooks": {
    "EventName": [
      {
        "matcher": "ToolPattern",
        "hooks": [
          {
            "type": "command",
            "command": "path/to/script.sh",
            "timeout": 60
          }
        ]
      }
    ]
  },
  "permissions": {
    "mode": "unrestricted",
    "requireConfirmationFor": ["Bash:rm"],
    "blockedCommands": ["dd", "mkfs"]
  },
  "planning": {
    "autoEnter": true,
    "complexityThreshold": 3,
    "requireApproval": true,
    "showTimeEstimates": true
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true,
    "minThinkingTime": 5,
    "maxThinkingTime": 60
  },
  "backgroundTasks": {
    "enabled": true,
    "maxConcurrentTasks": 5,
    "notifyOnCompletion": true,
    "autoCleanup": true
  },
  "sessions": {
    "autoSave": true,
    "autoSaveInterval": 300,
    "maxSessions": 10,
    "persistHistory": true
  },
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 30,
    "maxCheckpoints": 20,
    "compressionEnabled": true
  },
  "mcp": {
    "enabled": true,
    "servers": {
      "server-name": {
        "command": "npx",
        "args": ["-y", "@package/name"],
        "env": {
          "API_KEY": "${ENV_VAR}"
        }
      }
    }
  },
  "ui": {
    "colorEnabled": true,
    "emojiEnabled": true,
    "showProgress": true,
    "compactMode": false
  },
  "logging": {
    "level": "info",
    "file": "~/.claude/logs/claude-code.log",
    "maxSize": "10MB",
    "maxFiles": 5
  },
  "headless": {
    "exitOnError": true,
    "verbose": true,
    "timeout": 3600,
    "logFile": "./claude-headless.log"
  }
}
```

Sources: [09-advanced-features/README.md:839-933]()

### Configuration Keys by Feature

| Top-Level Key | Feature | Documentation Reference |
|---------------|---------|------------------------|
| `hooks` | Event-driven automation | [Hooks System](#6.2) |
| `permissions` | Access control | [Permission Modes](#8.2) |
| `planning` | Planning mode settings | [Planning & Extended Thinking](#8.1) |
| `extendedThinking` | Deep reasoning | [Planning & Extended Thinking](#8.1) |
| `backgroundTasks` | Async task execution | [Permission Modes & Background Tasks](#8.2) |
| `sessions` | Session management | [Session Management](#8.3) |
| `checkpoints` | Snapshot/rewind | [Checkpoints & Rewind](#3.2) |
| `mcp` | External tool integration | [MCP Protocol](#6.1) |
| `headless` | Non-interactive mode | [Headless Mode & Session Management](#8.3) |
| `ui` | Display preferences | [Advanced Features](#8) |
| `logging` | Log configuration | [Advanced Features](#8) |

Sources: [09-advanced-features/README.md:839-933]()

---

## Hooks Configuration Structure

Hooks have a specialized configuration structure within `settings.json`. The hooks system is the most complex configuration area in Claude Code.

**Hooks Configuration Mapping**

```mermaid
graph TB
    SETTINGS["settings.json"] --> HOOKS["hooks: {}"]
    
    HOOKS --> EVENT1["PreToolUse: []"]
    HOOKS --> EVENT2["PostToolUse: []"]
    HOOKS --> EVENT3["UserPromptSubmit: []"]
    HOOKS --> EVENT4["Stop: []"]
    HOOKS --> EVENT5["SessionStart: []"]
    HOOKS --> EVENT_MORE["... (9 total events)"]
    
    EVENT1 --> MATCHER1["matcher: 'Bash'"]
    MATCHER1 --> HOOKS_ARRAY["hooks: []"]
    
    HOOKS_ARRAY --> HOOK1["type: 'command'"]
    HOOK1 --> COMMAND["command: 'script.sh'"]
    HOOK1 --> TIMEOUT["timeout: 60"]
    
    HOOKS_ARRAY --> HOOK2["type: 'prompt'"]
    HOOK2 --> PROMPT["prompt: 'Evaluate...'"]
    
    EVENT4 --> MATCHER2["(no matcher)"]
    MATCHER2 --> PROMPT_HOOKS["hooks: [type: prompt]"]
```

### Hooks Configuration Example

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/validate-bash.py",
            "timeout": 10
          }
        ]
      },
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/format-code.sh",
            "timeout": 30
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "python3 $CLAUDE_PROJECT_DIR/.claude/hooks/security-scan.py",
            "timeout": 10
          }
        ]
      }
    ],
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 $CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py"
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "prompt",
            "prompt": "Verify all tasks are complete before stopping.",
            "timeout": 30
          },
          {
            "type": "command",
            "command": "python3 $CLAUDE_PROJECT_DIR/.claude/hooks/context-tracker.py"
          }
        ]
      }
    ],
    "SessionStart": [
      {
        "matcher": "startup",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/session-init.sh"
          }
        ]
      }
    ]
  }
}
```

Sources: [06-hooks/README.md:27-44](), [06-hooks/README.md:730-798]()

### Hook Event Types

| Event | Supports Matchers | Can Block | Typical Use |
|-------|-------------------|-----------|-------------|
| `PreToolUse` | Yes (tool names) | Yes | Validate/modify inputs |
| `PostToolUse` | Yes (tool names) | Yes | Add context, verify output |
| `PermissionRequest` | Yes (tool names) | Yes | Auto-approve/deny |
| `UserPromptSubmit` | No | Yes | Validate prompts |
| `Stop` | No | Yes | Task completion check |
| `SubagentStop` | No | Yes | Subagent validation |
| `SessionStart` | Yes (startup/resume/clear/compact) | No | Environment setup |
| `SessionEnd` | No | No | Cleanup |
| `PreCompact` | Yes (manual/auto) | No | Pre-compact actions |
| `Notification` | Yes (notification types) | No | Custom notifications |

Sources: [06-hooks/README.md:66-81]()

### Hook Matcher Patterns

| Pattern | Description | Example |
|---------|-------------|---------|
| Exact string | Matches specific tool | `"Write"` |
| Regex pattern | Matches multiple tools | `"Edit\|Write"` |
| Wildcard | Matches all tools | `"*"` or `""` |
| MCP tools | Server and tool pattern | `"mcp__memory__.*"` |

Sources: [06-hooks/README.md:56-64]()

---

## Environment Variables

Claude Code uses environment variables for configuration overrides and hook execution context. Environment variables take precedence over file-based configuration.

### Configuration Override Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `CLAUDE_MODEL` | Override model selection | `export CLAUDE_MODEL=claude-opus-4` |
| `ANTHROPIC_API_KEY` | API authentication | `export ANTHROPIC_API_KEY=sk-ant-...` |
| `CLAUDE_PLANNING_MODE` | Toggle planning mode | `export CLAUDE_PLANNING_MODE=true` |
| `CLAUDE_EXTENDED_THINKING` | Toggle extended thinking | `export CLAUDE_EXTENDED_THINKING=true` |
| `CLAUDE_PERMISSION_MODE` | Set permission level | `export CLAUDE_PERMISSION_MODE=confirm` |
| `CLAUDE_LOG_LEVEL` | Set logging verbosity | `export CLAUDE_LOG_LEVEL=debug` |

Sources: [09-advanced-features/README.md:936-954]()

### Hook Execution Variables

These environment variables are available to hooks during execution:

| Variable | Availability | Description | Example |
|----------|--------------|-------------|---------|
| `CLAUDE_PROJECT_DIR` | All hooks | Absolute path to project root | `/home/user/myproject` |
| `CLAUDE_ENV_FILE` | SessionStart only | File path for persisting env vars | `/tmp/claude-env-session123` |
| `CLAUDE_CODE_REMOTE` | All hooks | `"true"` if running in web environment | `"true"` or undefined |
| `${CLAUDE_PLUGIN_ROOT}` | Plugin hooks | Path to plugin directory | `~/.claude/plugins/my-plugin` |

**SessionStart Environment Persistence Example:**

```bash
#!/bin/bash
# .claude/hooks/session-init.sh

# Persist environment variables for the session
if [ -n "$CLAUDE_ENV_FILE" ]; then
  echo 'export NODE_ENV=development' >> "$CLAUDE_ENV_FILE"
  echo 'export DEBUG=true' >> "$CLAUDE_ENV_FILE"
  echo 'export DATABASE_URL=postgresql://localhost/dev' >> "$CLAUDE_ENV_FILE"
fi

exit 0
```

Sources: [06-hooks/README.md:254-262](), [06-hooks/README.md:190-204]()

---

## Feature-Specific Configuration

### Permissions Configuration

```json
{
  "permissions": {
    "mode": "unrestricted",
    "requireConfirmationFor": ["Bash:rm", "Git:push --force"],
    "blockedCommands": ["dd", "mkfs", "format"]
  }
}
```

| Mode | Description | Use Case |
|------|-------------|----------|
| `unrestricted` | Full access (default) | Active development |
| `confirm` | Ask before actions | Learning, pair programming |
| `readonly` | Analysis only | Code review |
| `custom` | Granular permissions via `requireConfirmationFor` | Fine-tuned control |

Sources: [09-advanced-features/README.md:398-476]()

### Planning Configuration

```json
{
  "planning": {
    "autoEnter": true,
    "complexityThreshold": 3,
    "requireApproval": true,
    "showTimeEstimates": true
  }
}
```

Sources: [09-advanced-features/README.md:145-154]()

### Extended Thinking Configuration

```json
{
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true,
    "minThinkingTime": 5,
    "maxThinkingTime": 60
  }
}
```

Sources: [09-advanced-features/README.md:258-269]()

### Background Tasks Configuration

```json
{
  "backgroundTasks": {
    "enabled": true,
    "maxConcurrentTasks": 5,
    "notifyOnCompletion": true,
    "autoCleanup": true,
    "logOutput": true
  }
}
```

Sources: [09-advanced-features/README.md:383-394]()

### Checkpoint Configuration

```json
{
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 30,
    "maxCheckpoints": 20,
    "compressionEnabled": true,
    "includeFileContents": true
  }
}
```

Sources: [08-checkpoints/README.md:345-357]()

### MCP Configuration

```json
{
  "mcp": {
    "enabled": true,
    "servers": {
      "github": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-github"],
        "env": {
          "GITHUB_TOKEN": "${GITHUB_TOKEN}"
        }
      },
      "database": {
        "command": "mcp-postgres",
        "env": {
          "DATABASE_URL": "${DATABASE_URL}"
        }
      }
    }
  }
}
```

Sources: [09-advanced-features/README.md:897-909]()

### Headless Mode Configuration

```json
{
  "headless": {
    "exitOnError": true,
    "verbose": true,
    "timeout": 3600,
    "logFile": "./claude-headless.log"
  }
}
```

Sources: [09-advanced-features/README.md:604-613]()

---

## Configuration Management

### View Current Configuration

```bash
# Show active configuration
/config show

# Show specific section
/config show hooks
```

### Modify Configuration

```bash
# Set configuration value
/config set planning.autoEnter false

# Set nested value
/config set hooks.PreToolUse[0].timeout 30
```

### Reset Configuration

```bash
# Reset to defaults
/config reset

# Reset specific section
/config reset hooks
```

### Export/Import Configuration

```bash
# Export configuration
/config export ~/my-config.json

# Import configuration
/config import ~/my-config.json
```

Sources: [09-advanced-features/README.md:957-973]()

---

## Configuration Examples by Use Case

### Development Environment

```json
{
  "permissions": {
    "mode": "unrestricted"
  },
  "backgroundTasks": {
    "enabled": true,
    "maxConcurrentTasks": 3
  },
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "prettier --write ${file_path}"
          }
        ]
      }
    ],
    "PreCommit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "npm test"
          }
        ]
      }
    ]
  }
}
```

Sources: [09-advanced-features/config-examples.json:5-31]()

### Code Review Mode

```json
{
  "permissions": {
    "mode": "readonly"
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true
  },
  "planning": {
    "autoEnter": false
  }
}
```

Sources: [09-advanced-features/config-examples.json:33-52]()

### Learning/Pair Programming Mode

```json
{
  "permissions": {
    "mode": "confirm"
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true
  },
  "planning": {
    "autoEnter": true,
    "requireApproval": true,
    "showTimeEstimates": true
  },
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 15
  }
}
```

Sources: [09-advanced-features/config-examples.json:54-79]()

### CI/CD Pipeline

```json
{
  "permissions": {
    "mode": "unrestricted"
  },
  "headless": {
    "exitOnError": true,
    "verbose": true,
    "timeout": 3600
  },
  "logging": {
    "level": "debug",
    "file": "./ci-claude.log"
  },
  "planning": {
    "autoEnter": false,
    "requireApproval": false
  }
}
```

Sources: [09-advanced-features/config-examples.json:109-134]()

---

## Best Practices

### Configuration Organization

**✅ Do:**
- Keep team settings in `.claude/settings.json` (version controlled)
- Use `.claude/settings.local.json` for personal overrides
- Document non-obvious configuration choices
- Use environment variables for secrets
- Validate configuration after changes

**❌ Don't:**
- Commit `.claude/settings.local.json` to version control
- Hardcode API keys in settings files
- Mix concerns (separate hooks by purpose)
- Override global settings unnecessarily

### Configuration File Placement

| Setting Type | Location | Reason |
|--------------|----------|--------|
| Team coding standards | `.claude/settings.json` | Shared across team |
| Personal editor preferences | `~/.claude/settings.json` | Apply to all projects |
| Project-specific hooks | `.claude/settings.json` | Project requirements |
| Local testing overrides | `.claude/settings.local.json` | Developer experimentation |
| Secrets/tokens | Environment variables | Security |

### Hook Configuration Best Practices

**✅ Do:**
- Use `$CLAUDE_PROJECT_DIR` for portable paths
- Set appropriate timeouts (10-30s for most hooks)
- Test hooks independently before configuring
- Use specific matchers instead of wildcards
- Handle missing dependencies gracefully

**❌ Don't:**
- Use hardcoded absolute paths
- Set infinite timeouts
- Use unquoted shell variables in commands
- Match all tools with `"*"` unnecessarily
- Assume dependencies are installed

Example of portable hook configuration:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/validate-bash.py\"",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

Sources: [06-hooks/README.md:696-706]()

---

## Troubleshooting

### Configuration Not Applied

**Problem:** Changes to settings.json not taking effect

**Solutions:**
- Restart Claude Code session
- Check for syntax errors in JSON
- Verify file is in correct location
- Check precedence order (local overrides project)
- Use `/config show` to see active configuration

### Hook Not Executing

**Problem:** Configured hook doesn't run

**Solutions:**
- Verify JSON syntax is correct
- Check matcher pattern matches tool name exactly
- Ensure script exists: `ls -la $CLAUDE_PROJECT_DIR/.claude/hooks/`
- Make script executable: `chmod +x script.sh`
- Test hook independently: `echo '{"tool_name": "Write"}' | ./hook.sh`
- Enable debug mode: `claude --debug`

Sources: [06-hooks/README.md:810-817]()

### Permission Denied Errors

**Problem:** Hooks fail with permission errors

**Solutions:**
- Check script has execute permission
- Verify hook user has access to files/directories
- Check CLAUDE_PROJECT_DIR points to correct location
- Review hook script for path issues

### Environment Variables Not Available

**Problem:** Environment variables empty in hooks

**Solutions:**
- Verify variable is exported: `export VAR_NAME=value`
- Check variable scope (session vs shell)
- Use `env` command in hook to debug
- For SessionStart: Verify CLAUDE_ENV_FILE is being written

Sources: [06-hooks/README.md:254-262]()

---

## Summary

Claude Code's configuration system provides flexible control over features through a hierarchical file structure. Key takeaways:

1. **Three-tier hierarchy:** Local > Project > Global configuration files
2. **Deep merging:** Nested objects merge; arrays concatenate
3. **Version control:** Commit `.claude/settings.json`, ignore `.claude/settings.local.json`
4. **Environment variables:** Override file-based settings and provide runtime context
5. **Hooks system:** Most complex configuration area with event-driven structure
6. **Feature flags:** Enable/disable features through configuration keys
7. **Portability:** Use `$CLAUDE_PROJECT_DIR` for paths, avoid hardcoding

The configuration system supports diverse use cases from development to CI/CD, with separate configurations for code review, learning, production deployment, and automation scenarios.

---

# Page: OpenSpec Instructions & Project Standards

# OpenSpec Instructions & Project Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-slash-commands/doc-refactor.md](01-slash-commands/doc-refactor.md)
- [01-slash-commands/setup-ci-cd.md](01-slash-commands/setup-ci-cd.md)
- [01-slash-commands/unit-test-expand.md](01-slash-commands/unit-test-expand.md)
- [10-cli/README.md](10-cli/README.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the OpenSpec instruction system and project-wide standards used throughout the Claude How-To repository. OpenSpec provides a mechanism for embedding authoritative guidance directly in project files, ensuring AI assistants follow consistent patterns and refer to canonical specifications when making decisions. This page also documents the standardized formats for slash commands, documentation, and other extensible features.

For information about file locations and configuration precedence, see [Configuration Files & Hierarchy](#11.1). For examples of standards in practice, see [Example Skills](#10.1), [Example Subagents](#10.2), and [Example Hooks](#10.3).

---

## OpenSpec Instruction System

### Overview

OpenSpec is an instruction embedding system that places authoritative guidance directly in project files. The system uses managed comment blocks that can be automatically updated via the `openspec update` command, ensuring instructions remain synchronized across the project.

**Sources:** [CLAUDE.md:1-18](), [AGENTS.md:1-18]()

### Managed Block Structure

The OpenSpec system uses HTML-style comment delimiters to create managed blocks:

```markdown
<!-- OPENSPEC:START -->
# OpenSpec Instructions

These instructions are for AI assistants working in this project.

[Instructions content]

Keep this managed block so 'openspec update' can refresh the instructions.

<!-- OPENSPEC:END -->
```

The `OPENSPEC:START` and `OPENSPEC:END` markers define a region that can be programmatically updated, allowing centralized maintenance of instructions while keeping them embedded at relevant locations.

**Sources:** [CLAUDE.md:1-2,18](), [AGENTS.md:1-2,18]()

### Trigger Conditions

OpenSpec instructions define explicit trigger conditions for when AI assistants should consult the authoritative specification:

| Trigger Category | Keywords/Patterns | Action Required |
|-----------------|-------------------|-----------------|
| **Planning & Proposals** | "proposal", "spec", "change", "plan" | Open `@/openspec/AGENTS.md` |
| **Breaking Changes** | New capabilities, breaking changes | Open `@/openspec/AGENTS.md` |
| **Architecture** | Architecture shifts, major refactoring | Open `@/openspec/AGENTS.md` |
| **Major Work** | Performance work, security work | Open `@/openspec/AGENTS.md` |
| **Ambiguity** | Unclear requirements, need clarification | Open `@/openspec/AGENTS.md` |

**Sources:** [CLAUDE.md:6-9](), [AGENTS.md:6-9]()

### OpenSpec File Hierarchy

```mermaid
graph TB
    ROOT["Root CLAUDE.md"]
    AGENTS["openspec/AGENTS.md<br/>(Authoritative Spec)"]
    TRIGGER["Trigger Detection<br/>Planning, Breaking Changes, Ambiguity"]
    ASSISTANT["AI Assistant"]
    
    ROOT -->|"Contains managed block"| TRIGGER
    TRIGGER -->|"Keywords detected"| ASSISTANT
    ASSISTANT -->|"Opens and reads"| AGENTS
    AGENTS -->|"Provides authoritative guidance"| ASSISTANT
    
    AGENTS -->|"Defines"| SPEC_FORMAT["Spec Format"]
    AGENTS -->|"Defines"| CONVENTIONS["Conventions"]
    AGENTS -->|"Defines"| STRUCTURE["Project Structure"]
    AGENTS -->|"Defines"| GUIDELINES["Guidelines"]
```

**Diagram: OpenSpec Instruction Flow**

This diagram shows how trigger conditions in root files lead AI assistants to consult the authoritative specification file for guidance on creating proposals and following project conventions.

**Sources:** [CLAUDE.md:1-18](), [AGENTS.md:1-18]()

### Authoritative Specification Reference

The OpenSpec system designates `@/openspec/AGENTS.md` as the authoritative specification file. This file contains:

- **Change proposal creation process** - How to structure and apply changes
- **Specification format** - Standard format for technical specifications
- **Project conventions** - Naming, structure, and style guidelines  
- **Project structure** - Directory organization and file placement rules
- **Implementation guidelines** - Best practices for code and documentation

When trigger conditions are detected, assistants must open and consult this file before proceeding with implementation work.

**Sources:** [CLAUDE.md:11-14](), [AGENTS.md:11-14]()

---

## Slash Command Standards

### YAML Frontmatter Format

All slash commands use YAML frontmatter to define metadata. The frontmatter block must appear at the beginning of the file, delimited by triple dashes:

```yaml
---
name: Command Name
description: Brief description of what the command does
tags: tag1, tag2, tag3
---
```

**Required Fields:**
- `name` - Display name for the command (title case)
- `description` - One-line description of functionality
- `tags` - Comma-separated list of relevant tags

**Sources:** [01-slash-commands/setup-ci-cd.md:1-5](), [01-slash-commands/doc-refactor.md:1-5](), [01-slash-commands/unit-test-expand.md:1-5]()

### Adaptive Implementation Pattern

Slash commands follow an adaptive pattern that adjusts behavior based on project characteristics:

```markdown
# Command Name

[Command purpose] adapted to project type:

1. **Analyze project**: Detect [project characteristics]
2. **Configure [aspect]** with project-specific tools:
   - [Tool category]: [Language-specific tools]
   - [Tool category]: [Language-specific tools]
3. **[Implementation step]**:
   - [Specific action]
   - [Specific action]
4. **Verify [outcome]**: [Validation steps]

[Additional guidance or constraints]
```

This structure ensures commands work across different project types (JavaScript/TypeScript, Python, Go, Rust, etc.) by detecting and adapting to the specific context.

**Sources:** [01-slash-commands/setup-ci-cd.md:8-24](), [01-slash-commands/doc-refactor.md:8-24](), [01-slash-commands/unit-test-expand.md:8-25]()

### Command Naming Conventions

| Convention | Example | Usage |
|-----------|---------|-------|
| **Verb-Noun** | `setup-ci-cd.md` | Action-oriented commands |
| **Noun-Verb** | `doc-refactor.md` | Subject-focused commands |
| **Compound** | `unit-test-expand.md` | Multi-word subjects with hyphens |

File names use lowercase with hyphens, matching the command invocation pattern (`/setup-ci-cd`, `/doc-refactor`, `/unit-test-expand`).

**Sources:** [01-slash-commands/setup-ci-cd.md:1](), [01-slash-commands/doc-refactor.md:1](), [01-slash-commands/unit-test-expand.md:1]()

### Slash Command Structure Mapping

```mermaid
graph LR
    FILE["setup-ci-cd.md"]
    FRONTMATTER["YAML Frontmatter<br/>name, description, tags"]
    HEADING["# Command Name"]
    PURPOSE["Purpose Statement<br/>adapted to project type"]
    STEPS["Numbered Steps<br/>1. Analyze 2. Configure 3. Create 4. Verify"]
    TOOLS["Tool Lists<br/>Language-specific alternatives"]
    GUIDANCE["Constraints & Guidance"]
    
    FILE --> FRONTMATTER
    FILE --> HEADING
    FILE --> PURPOSE
    FILE --> STEPS
    STEPS --> TOOLS
    FILE --> GUIDANCE
```

**Diagram: Slash Command File Structure**

This diagram maps the standard components of a slash command file, showing the required sections and their relationships.

**Sources:** [01-slash-commands/setup-ci-cd.md:1-26](), [01-slash-commands/doc-refactor.md:1-25](), [01-slash-commands/unit-test-expand.md:1-26]()

---

## Documentation Standards

### README Structure Convention

Each feature directory contains a comprehensive README following this structure:

```markdown
![Claude How To](../claude-howto-logo.svg)

# Feature Name

## Overview
[Brief description of feature purpose and capabilities]

## Architecture
[Mermaid diagram showing system components]

## [Main Sections]
[Detailed documentation with tables, examples, diagrams]

## Quick Reference
[Summary tables and common commands]

## Troubleshooting
[Common issues and solutions]

## Related Concepts
[Links to other features and documentation]

---

*Part of the [Claude How To](../) guide series*
```

**Sources:** [10-cli/README.md:1-603]()

### Mermaid Diagram Standards

All architecture and flow diagrams use Mermaid with consistent conventions:

**Graph Types:**
- `graph TD` / `graph TB` - Top-down hierarchical structures
- `graph LR` - Left-to-right process flows
- `sequenceDiagram` - Interaction sequences

**Labeling Rules:**
- Always wrap labels in double quotes: `"Label Text"`
- Include line breaks with `<br/>` for readability
- Use descriptive, code-referencing labels
- No colors or styling (for accessibility and consistency)

**Example:**
```mermaid
graph TD
    USER["User Terminal"] -->|"claude [options] [query]"| CLI["Claude Code CLI"]
    CLI -->|Interactive| REPL["REPL Mode"]
    CLI -->|"--print"| SDK["Print Mode (SDK)"]
```

**Sources:** [10-cli/README.md:11-22]()

### Cross-Reference Link Format

Internal documentation links use either:

1. **Relative file paths** for same-repository links:
   ```markdown
   See [Slash Commands](../01-slash-commands/)
   ```

2. **Section anchors** for same-document links:
   ```markdown
   See [Agents Configuration](#agents-configuration)
   ```

3. **External URLs** for official documentation:
   ```markdown
   [Claude Code Documentation](https://docs.anthropic.com/en/docs/claude-code)
   ```

**Sources:** [10-cli/README.md:593-598](), [README.md:151]()

---

## Feature Configuration Standards

### Structured Metadata Pattern

```mermaid
graph TB
    FEATURE["Feature Type"]
    
    FEATURE -->|"Slash Command"| CMD_META["YAML Frontmatter<br/>name, description, tags"]
    FEATURE -->|"Skill"| SKILL_META["SKILL.md<br/>metadata, keywords, auto_invocation"]
    FEATURE -->|"Subagent"| AGENT_META["YAML Frontmatter<br/>name, description, model, tools"]
    FEATURE -->|"MCP Config"| MCP_META["JSON Schema<br/>mcpServers, command, args, env"]
    FEATURE -->|"Hook"| HOOK_META["Shebang + Script<br/>event type, input protocol"]
    
    CMD_META --> LOCATION_CMD[".claude/commands/"]
    SKILL_META --> LOCATION_SKILL[".claude/skills/"]
    AGENT_META --> LOCATION_AGENT[".claude/agents/"]
    MCP_META --> LOCATION_MCP[".claude/mcp.json"]
    HOOK_META --> LOCATION_HOOK[".claude/hooks/"]
```

**Diagram: Feature Metadata Standards by Type**

Each feature type has standardized metadata requirements that enable discovery, invocation, and configuration.

**Sources:** [README.md:128-255]()

### Language-Agnostic Tool Detection

Commands and features use detection patterns to identify project characteristics:

| Detection Target | Common Indicators | Example Pattern |
|-----------------|-------------------|-----------------|
| **Language** | File extensions, package files | `.py`, `.ts`, `.go`, `.rs`, `package.json`, `go.mod` |
| **Framework** | Config files, dependencies | `next.config.js`, `django`, `gin`, `actix-web` |
| **Build System** | Build files | `Makefile`, `package.json`, `setup.py`, `Cargo.toml` |
| **Testing** | Test directories, configs | `tests/`, `__tests__/`, `pytest.ini`, `jest.config.js` |
| **Tooling** | Config files | `.eslintrc`, `pyproject.toml`, `.golangci.yml` |

Commands begin with "**Analyze project:**" step to detect and adapt to these characteristics.

**Sources:** [01-slash-commands/setup-ci-cd.md:11](), [01-slash-commands/doc-refactor.md:11](), [01-slash-commands/unit-test-expand.md:11]()

---

## Best Practices Enforcement

### Documentation Best Practices

The project enforces specific documentation practices across all features:

**Do's ✅**
- Start simple with foundational features
- Include comprehensive README in each directory
- Use Mermaid diagrams for all architecture visualization
- Provide concrete code examples with file paths
- Version control project configurations
- Document custom implementations thoroughly

**Don'ts ❌**
- Don't create redundant features
- Don't hardcode credentials in examples
- Don't skip documentation for new features
- Don't over-complicate simple tasks
- Don't commit sensitive data
- Don't ignore security best practices

**Sources:** [README.md:664-680]()

### Tool and Framework Selection

Commands prioritize free, open-source tools with broad adoption:

**Formatting:**
- JavaScript/TypeScript: Prettier
- Python: Black
- Go: gofmt
- Rust: rustfmt

**Linting:**
- JavaScript/TypeScript: ESLint
- Python: Ruff
- Go: golangci-lint
- Rust: Clippy

**Testing:**
- JavaScript/TypeScript: Jest, Vitest, Mocha
- Python: pytest, unittest
- Go: testing, testify
- Rust: built-in test framework

**Sources:** [01-slash-commands/setup-ci-cd.md:12-17](), [01-slash-commands/unit-test-expand.md:13-18]()

### CI/CD Integration Standards

```mermaid
graph LR
    LOCAL["Local Development"]
    PRECOMMIT[".pre-commit-config.yaml<br/>Format, Lint, Test"]
    GIT["Git Repository"]
    CI["GitHub Actions<br/>.github/workflows/ci.yml"]
    CHECKS["Automated Checks<br/>Ruff, Bandit, pytest"]
    
    LOCAL -->|"git commit"| PRECOMMIT
    PRECOMMIT -->|"Validates"| GIT
    GIT -->|"push"| CI
    CI -->|"Runs"| CHECKS
    CHECKS -->|"Enforces"| STANDARDS["Project Standards"]
```

**Diagram: Standards Enforcement Pipeline**

Pre-commit hooks and CI/CD workflows enforce standards automatically, ensuring consistency without manual review.

**Sources:** [01-slash-commands/setup-ci-cd.md:12-23]()

### Consistency Patterns

The repository maintains consistency through:

1. **Numbered directory structure** (01-10) reflecting learning order
2. **Standardized README templates** for each feature type
3. **Consistent metadata formats** (YAML frontmatter, JSON schemas)
4. **Unified naming conventions** (kebab-case for files, Title Case for displays)
5. **Cross-referencing standards** (relative paths, anchor links)
6. **Example-driven documentation** (concrete use cases with code)

**Sources:** [README.md:38-49](), [README.md:507-568]()

---

## Adaptive Content Standards

### Project-Type Adaptation

Documentation and commands adapt to different project types:

| Project Type | Adaptations | Example Features |
|--------------|-------------|------------------|
| **Library** | API documentation focus, usage examples | Module-level READMEs, API reference docs |
| **Web Application** | User guides, deployment docs | Architecture diagrams, deployment guides |
| **CLI Tool** | Command reference, usage patterns | Command documentation, flag tables |
| **Microservices** | Service documentation, integration | Service-level docs, API contracts |
| **API Server** | Endpoint documentation, authentication | API reference, auth guides |

Commands detect project type in step 1 and adapt subsequent steps accordingly.

**Sources:** [01-slash-commands/doc-refactor.md:11,15-21]()

### Language-Specific Tool Lists

Commands present alternative tool options for different languages:

```markdown
2. **Configure [aspect]** with language-specific tools:
   - [Category]: Tool1/Tool2/Tool3/Tool4/etc.
   - [Category]: Tool1/Tool2/Tool3/Tool4/etc.
```

This format allows the command to work across polyglot projects by presenting relevant alternatives separated by forward slashes.

**Sources:** [01-slash-commands/setup-ci-cd.md:12-17](), [01-slash-commands/unit-test-expand.md:13-18]()

---

## Standards Maintenance

### OpenSpec Update Mechanism

The `openspec update` command refreshes managed instruction blocks across the project. The system:

1. Locates all `<!-- OPENSPEC:START -->` markers
2. Reads canonical content from `@/openspec/AGENTS.md`
3. Replaces content between START and END markers
4. Preserves surrounding context outside managed blocks

This ensures instructions remain synchronized as project standards evolve.

**Sources:** [CLAUDE.md:16](), [AGENTS.md:16]()

### Standard Evolution Process

Standards evolve through:

1. **Proposal Creation** - Triggered by OpenSpec conditions, referencing `@/openspec/AGENTS.md`
2. **Discussion & Review** - Team review of proposed changes
3. **Specification Update** - Update canonical spec in `openspec/AGENTS.md`
4. **Block Refresh** - Run `openspec update` to propagate changes
5. **Example Updates** - Update examples to match new standards

This process maintains consistency while allowing standards to improve based on experience.

**Sources:** [CLAUDE.md:6-14](), [AGENTS.md:6-14]()

---

## Related Documentation

- **[Configuration Files & Hierarchy](#11.1)** - File locations and precedence rules
- **[Example Skills](#10.1)** - Standards applied to skill definitions
- **[Example Subagents](#10.2)** - Standards applied to subagent specifications
- **[Example Hooks](#10.3)** - Standards applied to hook implementations
- **[Repository Structure](#9.1)** - Overall project organization

---

*Part of the [Claude How To](../) guide series*

---

# Page: Reference Materials

# Reference Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INDEX.md](INDEX.md)
- [LuongNGUYEN-Coding-with-AI.pdf](LuongNGUYEN-Coding-with-AI.pdf)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



## Purpose and Scope

Reference Materials provide quick-access documentation, comprehensive concept guides, and lookup tables for Claude Code features. These documents serve as complementary resources to the main tutorial documentation, optimized for rapid information retrieval rather than learning progression.

For getting started with Claude Code, see [Overview](#1). For detailed feature tutorials, see the individual feature sections ([User-Invoked Features](#3), [Auto-Invoked Capabilities](#5), etc.). For a structured learning approach, see [Learning Roadmap](#1.2).

This section catalogs the reference documentation available in the repository and explains their organizational structure, usage patterns, and relationships to the codebase.

Sources: [claude_concepts_guide.md:1-21](), [QUICK_REFERENCE.md:1-437](), [INDEX.md:1-730]()

## Reference Material Types

The repository provides three primary reference document types, each serving distinct use cases:

| Document Type | File | Purpose | Target User | Update Frequency |
|--------------|------|---------|-------------|------------------|
| **Concepts Guide** | `claude_concepts_guide.md` | Comprehensive explanations with diagrams and examples | Intermediate users needing detailed understanding | Per feature addition |
| **Quick Reference** | `QUICK_REFERENCE.md` | Command cheat sheets and installation snippets | All users needing rapid lookup | Per feature addition |
| **Complete Index** | `INDEX.md` | File inventory and feature matrix | Users exploring available examples | Per file addition |
| **Presentation Materials** | `LuongNGUYEN-Coding-with-AI.pdf` | Visual presentation format | External communication and training | Major version releases |

Sources: [claude_concepts_guide.md:1-10](), [QUICK_REFERENCE.md:1-10](), [INDEX.md:1-20]()

## Documentation Architecture

### Reference Material Organization

```mermaid
graph TD
    User["User Query"]
    
    subgraph "Entry Points"
        QR["QUICK_REFERENCE.md<br/>Command lookup"]
        IDX["INDEX.md<br/>File navigation"]
        CG["claude_concepts_guide.md<br/>Concept deep-dive"]
    end
    
    subgraph "Feature Documentation"
        SC["01-slash-commands/"]
        SA["02-subagents/"]
        MEM["03-memory/"]
        MCP["04-mcp/"]
        SK["05-skills/"]
        PL["06-plugins/"]
        HK["07-hooks/"]
        CP["08-checkpoints/"]
        ADV["09-advanced-features/"]
    end
    
    User -->|"How do I...?"| QR
    User -->|"What files exist?"| IDX
    User -->|"How does X work?"| CG
    
    QR -->|"Install paths"| SC
    QR -->|"Install paths"| SA
    QR -->|"Install paths"| MEM
    
    IDX -->|"File locations"| SC
    IDX -->|"File locations"| SA
    IDX -->|"File locations"| SK
    IDX -->|"File locations"| PL
    
    CG -->|"Architecture"| SC
    CG -->|"Architecture"| SA
    CG -->|"Architecture"| MCP
    CG -->|"Architecture"| HK
```

Sources: [QUICK_REFERENCE.md:1-437](), [INDEX.md:1-730](), [claude_concepts_guide.md:1-2329]()

### Reference to Feature Mapping

```mermaid
graph LR
    subgraph "Reference Documents"
        QR_INSTALL["QUICK_REFERENCE.md:8-103<br/>Installation Commands"]
        QR_USAGE["QUICK_REFERENCE.md:108-123<br/>Usage Table"]
        IDX_FILES["INDEX.md:18-238<br/>File Listings"]
        CG_ARCH["claude_concepts_guide.md:30-209<br/>Architecture Diagrams"]
    end
    
    subgraph "Code Entities"
        CLAUDE_CMDS[".claude/commands/*.md<br/>Slash Command Files"]
        CLAUDE_AGENTS[".claude/agents/*.md<br/>Subagent Definitions"]
        CLAUDE_MD["CLAUDE.md<br/>Memory Files"]
        MCP_JSON[".claude/mcp.json<br/>MCP Configuration"]
        SKILLS_DIR[".claude/skills/*/SKILL.md<br/>Skill Definitions"]
    end
    
    QR_INSTALL -->|"cp commands"| CLAUDE_CMDS
    QR_INSTALL -->|"cp agents"| CLAUDE_AGENTS
    QR_USAGE -->|"/command-name"| CLAUDE_CMDS
    
    IDX_FILES -->|"file paths"| CLAUDE_CMDS
    IDX_FILES -->|"file paths"| CLAUDE_AGENTS
    IDX_FILES -->|"file paths"| SKILLS_DIR
    
    CG_ARCH -->|"frontmatter: name"| CLAUDE_CMDS
    CG_ARCH -->|"frontmatter: tools"| CLAUDE_AGENTS
    CG_ARCH -->|"metadata"| SKILLS_DIR
```

Sources: [QUICK_REFERENCE.md:8-103](), [INDEX.md:18-238](), [claude_concepts_guide.md:42-196]()

## Concepts Guide Structure

The `claude_concepts_guide.md` file provides comprehensive explanations of each Claude Code feature with consistent section structure:

### Section Organization Pattern

Each feature section follows this template:

| Component | Content | Line Range Example |
|-----------|---------|-------------------|
| **Overview** | Feature purpose and high-level description | Lines 24-29 (Slash Commands) |
| **Architecture** | Mermaid diagram showing execution flow | Lines 31-39 (Slash Commands) |
| **File Structure** | Directory organization diagram | Lines 41-51 (Slash Commands) |
| **Capabilities Table** | Feature matrix with yes/no support | Lines 61-69 (Slash Commands) |
| **Practical Examples** | 2-3 complete working examples | Lines 71-196 (Slash Commands) |
| **Best Practices** | Do/Don't comparison table | Lines 199-207 (Slash Commands) |

Sources: [claude_concepts_guide.md:24-207]()

### Concepts Guide Navigation Map

```mermaid
graph TD
    TOC["Table of Contents<br/>claude_concepts_guide.md:9-21"]
    
    SC_SEC["Slash Commands<br/>Lines 24-209"]
    SA_SEC["Subagents<br/>Lines 211-533"]
    MEM_SEC["Memory<br/>Lines 535-914"]
    MCP_SEC["MCP Protocol<br/>Lines 916-1280"]
    SKILL_SEC["Agent Skills<br/>Lines 1282-1713"]
    PLUG_SEC["Plugins<br/>Lines 1715-1948"]
    HOOK_SEC["Hooks<br/>Lines 1950-2178"]
    CP_SEC["Checkpoints<br/>Lines 2180-2269"]
    ADV_SEC["Advanced Features<br/>Lines 2271-2329"]
    
    TOC --> SC_SEC
    TOC --> SA_SEC
    TOC --> MEM_SEC
    TOC --> MCP_SEC
    TOC --> SKILL_SEC
    TOC --> PLUG_SEC
    TOC --> HOOK_SEC
    TOC --> CP_SEC
    TOC --> ADV_SEC
    
    SC_SEC -->|"Example"| SC_EX["optimize.md<br/>pr.md<br/>generate-api-docs.md"]
    SA_SEC -->|"Example"| SA_EX["code-reviewer.md<br/>test-engineer.md"]
    MEM_SEC -->|"Example"| MEM_EX["project-CLAUDE.md<br/>personal-CLAUDE.md"]
```

Sources: [claude_concepts_guide.md:9-21](), [claude_concepts_guide.md:24-2329]()

## Quick Reference Structure

The `QUICK_REFERENCE.md` file provides command-oriented documentation optimized for copy-paste operations:

### Command Categories

| Section | Lines | Content Type | Usage Pattern |
|---------|-------|--------------|---------------|
| **Installation Quick Commands** | 8-103 | Bash snippets with `cp` commands | Copy entire command block |
| **Feature Cheat Sheet** | 108-123 | Installation paths and usage syntax | Lookup table |
| **Common Use Cases** | 126-233 | Multi-method solutions for tasks | Choose approach, copy commands |
| **File Locations Reference** | 236-260 | Directory tree with descriptions | Navigate to correct location |
| **Finding Examples** | 263-286 | Category-based file listing | Locate relevant example |
| **Learning Path** | 289-341 | Day-by-day installation sequence | Progressive setup |
| **Tips & Tricks** | 344-371 | Troubleshooting commands | Debug setup issues |
| **Feature Matrix** | 374-384 | Need-to-solution mapping | Choose correct feature type |

Sources: [QUICK_REFERENCE.md:1-437]()

### Quick Reference Command Mapping

```mermaid
graph LR
    subgraph "Quick Reference Commands"
        CMD_SC["cp 01-slash-commands/*.md<br/>.claude/commands/"]
        CMD_SA["cp 02-subagents/*.md<br/>.claude/agents/"]
        CMD_MEM["cp 03-memory/project-CLAUDE.md<br/>./CLAUDE.md"]
        CMD_MCP["cp 04-mcp/github-mcp.json<br/>~/.claude/mcp.json"]
        CMD_SKILL["cp -r 05-skills/code-review<br/>~/.claude/skills/"]
    end
    
    subgraph "File System Targets"
        FS_CMDS[".claude/commands/<br/>command-name.md"]
        FS_AGENTS[".claude/agents/<br/>agent-name.md"]
        FS_MEM["./CLAUDE.md"]
        FS_MCP["~/.claude/mcp.json"]
        FS_SKILLS["~/.claude/skills/<br/>skill-name/SKILL.md"]
    end
    
    CMD_SC -->|"Creates"| FS_CMDS
    CMD_SA -->|"Creates"| FS_AGENTS
    CMD_MEM -->|"Creates"| FS_MEM
    CMD_MCP -->|"Creates"| FS_MCP
    CMD_SKILL -->|"Creates"| FS_SKILLS
```

Sources: [QUICK_REFERENCE.md:8-60]()

## Index Structure

The `INDEX.md` file provides a complete file inventory with metadata:

### Index Organization

| Section | Lines | Content | Data Provided |
|---------|-------|---------|---------------|
| **Summary Statistics** | 7-15 | Repository metrics | Total counts, category breakdown |
| **Category Listings** | 18-238 | Per-directory file tables | File name, description, use case |
| **Complete File Tree** | 375-503 | ASCII directory structure | Full path hierarchy |
| **Quick Start by Use Case** | 507-601 | Task-oriented installation | Command sequences by goal |
| **Feature Coverage Matrix** | 607-618 | Component count table | Quantitative feature breakdown |
| **Learning Path** | 622-650 | Week-by-week progression | Skill level milestones |
| **Search by Keyword** | 653-698 | Keyword-to-file mapping | Topic-based file lookup |

Sources: [INDEX.md:1-730]()

### Index to Code Entity Mapping

```mermaid
graph TD
    subgraph "INDEX.md Sections"
        IDX_SC["Slash Commands<br/>INDEX.md:18-32"]
        IDX_SA["Subagents<br/>INDEX.md:35-50"]
        IDX_SKILL["Skills<br/>INDEX.md:88-141"]
        IDX_PLUG["Plugins<br/>INDEX.md:144-237"]
    end
    
    subgraph "Example File Paths"
        FILE_OPT["01-slash-commands/<br/>optimize.md"]
        FILE_CR["02-subagents/<br/>code-reviewer.md"]
        FILE_CRS["05-skills/code-review/<br/>SKILL.md"]
        FILE_PR["06-plugins/pr-review/<br/>plugin.yaml"]
    end
    
    subgraph "Installation Targets"
        INST_CMD[".claude/commands/<br/>optimize.md"]
        INST_AGT[".claude/agents/<br/>code-reviewer.md"]
        INST_SK[".claude/skills/<br/>code-review/"]
        INST_PLUG["via /plugin install pr-review"]
    end
    
    IDX_SC -->|"Lists"| FILE_OPT
    IDX_SA -->|"Lists"| FILE_CR
    IDX_SKILL -->|"Lists"| FILE_CRS
    IDX_PLUG -->|"Lists"| FILE_PR
    
    FILE_OPT -->|"Copy to"| INST_CMD
    FILE_CR -->|"Copy to"| INST_AGT
    FILE_CRS -->|"Copy to"| INST_SK
    FILE_PR -->|"Install via"| INST_PLUG
```

Sources: [INDEX.md:18-237](), [INDEX.md:507-601]()

## Cross-Reference System

### Reference Document Relationships

```mermaid
graph TB
    subgraph "User Workflows"
        W1["New User:<br/>Getting Started"]
        W2["Intermediate:<br/>Feature Lookup"]
        W3["Advanced:<br/>System Understanding"]
    end
    
    subgraph "Reference Entry Points"
        QR["QUICK_REFERENCE.md"]
        IDX["INDEX.md"]
        CG["claude_concepts_guide.md"]
    end
    
    subgraph "Feature Directories"
        D1["01-slash-commands/"]
        D2["02-subagents/"]
        D5["05-skills/"]
        D6["06-plugins/"]
    end
    
    W1 -->|"Install commands"| QR
    W2 -->|"Find files"| IDX
    W3 -->|"Understand architecture"| CG
    
    QR -->|"Quick install:<br/>Lines 8-60"| D1
    QR -->|"Quick install:<br/>Lines 8-60"| D2
    
    IDX -->|"File listing:<br/>Lines 18-32"| D1
    IDX -->|"File listing:<br/>Lines 88-141"| D5
    IDX -->|"File listing:<br/>Lines 144-237"| D6
    
    CG -->|"Architecture:<br/>Lines 24-209"| D1
    CG -->|"Architecture:<br/>Lines 211-533"| D2
    CG -->|"Architecture:<br/>Lines 1282-1713"| D5
```

Sources: [QUICK_REFERENCE.md:1-437](), [INDEX.md:1-730](), [claude_concepts_guide.md:1-2329]()

## File Location Patterns

Reference materials use consistent file naming and location patterns:

| File Pattern | Location | Purpose | Git Tracked |
|--------------|----------|---------|-------------|
| `claude_concepts_guide.md` | Repository root | Comprehensive concept reference | ✅ Yes |
| `QUICK_REFERENCE.md` | Repository root | Command cheat sheet | ✅ Yes |
| `INDEX.md` | Repository root | Complete file inventory | ✅ Yes |
| `*.pdf` | Repository root | Presentation materials | ✅ Yes |
| `*.svg` | Repository root | Visual assets (logo) | ✅ Yes |
| `*/README.md` | Each feature directory | Feature-specific guides | ✅ Yes |

Sources: [claude_concepts_guide.md:1](), [QUICK_REFERENCE.md:1](), [INDEX.md:1](), [claude-howto-logo.svg:1-73]()

## Usage Patterns

### Lookup Workflow by User Need

```mermaid
graph TD
    NEED["User Need"]
    
    NEED -->|"I need to install X"| QR_INSTALL["QUICK_REFERENCE.md<br/>Lines 8-103<br/>Copy bash command"]
    NEED -->|"What files exist for X?"| IDX_LIST["INDEX.md<br/>Lines 18-238<br/>Find file path"]
    NEED -->|"How does X work internally?"| CG_ARCH["claude_concepts_guide.md<br/>Feature section<br/>Read architecture"]
    NEED -->|"What's the syntax for X?"| QR_SHEET["QUICK_REFERENCE.md<br/>Lines 108-123<br/>Lookup table"]
    NEED -->|"Where do I put X?"| QR_LOC["QUICK_REFERENCE.md<br/>Lines 236-260<br/>File tree"]
    NEED -->|"What's an example of X?"| CG_EX["claude_concepts_guide.md<br/>Practical Examples section"]
    
    QR_INSTALL --> ACTION_INSTALL["Run cp command"]
    IDX_LIST --> ACTION_NAV["Navigate to directory"]
    CG_ARCH --> ACTION_UNDER["Build mental model"]
    QR_SHEET --> ACTION_USE["Use feature syntax"]
    QR_LOC --> ACTION_PLACE["Create file in location"]
    CG_EX --> ACTION_COPY["Copy example code"]
```

Sources: [QUICK_REFERENCE.md:1-437](), [INDEX.md:1-730](), [claude_concepts_guide.md:1-2329]()

## Reference Material Completeness

The reference documents provide comprehensive coverage across all feature categories:

| Feature Category | Concepts Guide | Quick Reference | Index | Feature Directory |
|-----------------|----------------|-----------------|-------|-------------------|
| **Slash Commands** | Lines 24-209 | Lines 8-32 | Lines 18-32 | `01-slash-commands/` |
| **Subagents** | Lines 211-533 | Lines 33-60 | Lines 35-50 | `02-subagents/` |
| **Memory** | Lines 535-914 | Lines 26-32 | Lines 53-67 | `03-memory/` |
| **MCP Protocol** | Lines 916-1280 | Lines 35-42 | Lines 70-84 | `04-mcp/` |
| **Agent Skills** | Lines 1282-1713 | Lines 44-51 | Lines 88-141 | `05-skills/` |
| **Plugins** | Lines 1715-1948 | Lines 53-60 | Lines 144-237 | `06-plugins/` |
| **Hooks** | Lines 1950-2178 | Lines 62-69 | Lines 240-262 | `07-hooks/` |
| **Checkpoints** | Lines 2180-2269 | Lines 71-79 | Lines 265-293 | `08-checkpoints/` |
| **Advanced Features** | Lines 2271-2329 | Lines 81-103 | Lines 296-351 | `09-advanced-features/` |

Sources: [claude_concepts_guide.md:1-2329](), [QUICK_REFERENCE.md:1-437](), [INDEX.md:1-730]()

## Logo and Visual Assets

The repository includes vector graphics for branding:

| Asset | File | Format | Usage |
|-------|------|--------|-------|
| **Repository Logo** | `claude-howto-logo.svg` | SVG vector | Documentation headers, presentations |

The logo file defines several visual elements:

- Background gradient: `linearGradient#bgGradient` (lines 4-8)
- Icon gradient: `linearGradient#iconGradient` (lines 10-14)
- Text gradient: `linearGradient#textGradient` (lines 16-19)
- Glow filter: `filter#glow` (lines 21-27)

Main components:
- Book icon with code brackets `</>` (lines 33-50)
- Title text "Claude How To" (lines 54-57)
- Subtitle "Complete Guide to Claude Code Features" (lines 59-62)

Sources: [claude-howto-logo.svg:1-73]()

## Reference Update Protocol

Reference materials follow a synchronized update pattern:

| Trigger Event | Updated Documents | Update Type |
|--------------|-------------------|-------------|
| New feature added | `claude_concepts_guide.md`, `QUICK_REFERENCE.md`, `INDEX.md` | Add new section |
| New example file added | `INDEX.md` | Add file listing |
| Command syntax change | `QUICK_REFERENCE.md` | Update command |
| Architecture change | `claude_concepts_guide.md` | Update diagram |
| Major release | `LuongNGUYEN-Coding-with-AI.pdf` | Regenerate slides |

All three primary reference documents (`claude_concepts_guide.md`, `QUICK_REFERENCE.md`, `INDEX.md`) maintain consistency through cross-referencing the same example files and feature directories.

Sources: [claude_concepts_guide.md:1-2329](), [QUICK_REFERENCE.md:1-437](), [INDEX.md:1-730]()

---

# Page: Concepts Guide & Quick Reference

# Concepts Guide & Quick Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



## Purpose and Scope

This page provides a consolidated reference for Claude Code concepts, terminology, and quick lookup information. It serves as a technical reference for understanding the system architecture, configuration hierarchy, and feature relationships.

For step-by-step learning paths, see [Learning Roadmap](#1.2). For complete CLI command documentation, see [CLI Interface](#2.1). For detailed feature implementations, see the specific feature sections ([Slash Commands](#3.1), [Skills](#5.1), [Subagents](#5.2), etc.).

---

## Core Terminology

| Term | Definition | Location in Codebase |
|------|------------|---------------------|
| **Slash Command** | User-invoked Markdown file shortcut | `.claude/commands/*.md` |
| **Subagent** | Specialized AI with isolated context and custom system prompt | `.claude/agents/*.md` |
| **Memory** | Persistent context loaded automatically | `CLAUDE.md`, `~/.claude/CLAUDE.md` |
| **MCP (Model Context Protocol)** | External tool/API integration via JSON config | `.claude/mcp.json`, `~/.claude/mcp.json` |
| **Skill** | Auto-invoked capability with scripts and templates | `.claude/skills/*/SKILL.md` |
| **Plugin** | Bundle of commands, agents, MCP configs, and hooks | `.claude/plugins/*/plugin.yaml` |
| **Hook** | Event-triggered shell script | `~/.claude/hooks/*.sh` |
| **Checkpoint** | Conversation state snapshot for rewind | Built-in session feature |
| **REPL Mode** | Interactive session with multi-turn conversation | Default `claude` command |
| **Print Mode** | Non-interactive single query mode | `claude -p` flag |

Sources: [README.md:17-29](), [README.md:58-71]()

---

## Feature Invocation Hierarchy

### Automation Levels Diagram

```mermaid
graph TD
    User["User/Developer"]
    
    Manual["Manual Invocation"]
    Auto["Automatic Invocation"]
    Event["Event-Triggered"]
    
    User --> Manual
    User --> Auto
    User --> Event
    
    Manual --> SlashCmd["/optimize<br/>.claude/commands/optimize.md"]
    Manual --> Checkpoint["/checkpoint save<br/>Built-in command"]
    Manual --> CLIFlags["--headless --model opus<br/>CLI arguments"]
    Manual --> PermCmd["/permission readonly<br/>Built-in command"]
    
    Auto --> Memory["CLAUDE.md<br/>Auto-loaded on session start"]
    Auto --> Skills["SKILL.md<br/>Context-based activation"]
    Auto --> Subagent["*.md agents<br/>Task-delegated by main agent"]
    
    Event --> PreTool["PreToolUse hook<br/>~/.claude/hooks/*.sh"]
    Event --> PostTool["PostToolUse hook<br/>~/.claude/hooks/*.sh"]
    Event --> GitHook["PreCommit hook<br/>~/.claude/hooks/*.sh"]
    
    Skills -.-> MCPTool["MCP servers<br/>.claude/mcp.json"]
    Subagent -.-> MCPTool
```

Sources: [README.md:58-71](), [Diagram 2 in high-level architecture]()

### Feature Invocation Comparison Table

| Feature | Invocation Type | User Action | Example Trigger |
|---------|----------------|-------------|-----------------|
| Slash Commands | Manual | Type `/command-name` | `/optimize` |
| Checkpoints | Manual | Type `/checkpoint save` | `/checkpoint save "before refactor"` |
| CLI Flags | Manual | Command-line argument | `claude --model opus` |
| Memory (CLAUDE.md) | Automatic | Session start | File exists in project |
| Skills | Automatic | Relevant context detected | "Review this code" triggers code-review skill |
| Subagents | Automatic | Main agent delegates | Complex task → subagent delegation |
| MCP Tools | Automatic | Data access needed | GitHub PR fetch via MCP |
| Hooks | Event-triggered | Tool execution or git event | Write file → PreToolUse hook fires |

Sources: [README.md:58-71](), [claude_concepts_guide.md:54-72]()

---

## Configuration Hierarchy

### Configuration Precedence Diagram

```mermaid
graph TB
    Request["User Request"]
    
    Request --> Local[".claude/*.local<br/>Local overrides<br/>HIGHEST PRIORITY"]
    Request --> Project[".claude/<br/>Project configuration"]
    Request --> Global["~/.claude/<br/>Global user configuration<br/>LOWEST PRIORITY"]
    
    Local --> Commands1["commands/*.md"]
    Local --> Agents1["agents/*.md"]
    Local --> Settings1["settings.json"]
    
    Project --> Commands2["commands/*.md"]
    Project --> Agents2["agents/*.md"]
    Project --> Skills2["skills/*/SKILL.md"]
    Project --> MCP2["mcp.json"]
    Project --> Hooks2["hooks/*.sh"]
    Project --> Settings2["settings.json"]
    Project --> Memory2["CLAUDE.md"]
    
    Global --> Commands3["commands/*.md"]
    Global --> Agents3["agents/*.md"]
    Global --> Skills3["skills/*/SKILL.md"]
    Global --> MCP3["mcp.json"]
    Global --> Hooks3["hooks/*.sh"]
    Global --> Settings3["settings.json"]
    Global --> Memory3["CLAUDE.md"]
```

Sources: [README.md:573-607](), [Diagram 4 in high-level architecture]()

### Configuration File Precedence Table

| Configuration Type | Local (Highest) | Project (Medium) | Global (Lowest) | Git Tracked |
|-------------------|-----------------|------------------|-----------------|-------------|
| Slash Commands | `.claude/*.local/commands/` | `.claude/commands/` | `~/.claude/commands/` | Project only |
| Subagents | `.claude/*.local/agents/` | `.claude/agents/` | `~/.claude/agents/` | Project only |
| Skills | N/A | `.claude/skills/` | `~/.claude/skills/` | Both |
| MCP Config | N/A | `.claude/mcp.json` | `~/.claude/mcp.json` | Both |
| Hooks | N/A | `.claude/hooks/` | `~/.claude/hooks/` | Config only |
| Settings | `.claude/*.local/settings.json` | `.claude/settings.json` | `~/.claude/settings.json` | Project only |
| Memory | N/A | `./CLAUDE.md`, `.claude/CLAUDE.md` | `~/.claude/CLAUDE.md` | Project only |

Sources: [README.md:573-607](), [claude_concepts_guide.md:573-581]()

### Memory File Loading Order

```mermaid
graph LR
    Start["Session Start"]
    
    Start --> Global["1. Load ~/.claude/CLAUDE.md<br/>(Personal preferences)"]
    Global --> Project["2. Load ./CLAUDE.md<br/>(Project root memory)"]
    Project --> Dir["3. Load ./subdir/CLAUDE.md<br/>(Directory-specific memory)"]
    Dir --> Imports["4. Resolve @imports<br/>(Load referenced files)"]
    Imports --> Context["5. Combined Context<br/>(All memories active)"]
```

Sources: [claude_concepts_guide.md:544-570](), [claude_concepts_guide.md:605-696]()

---

## File System Layout

### Complete Directory Structure Mapping

```mermaid
graph TB
    Root["Project Root /"]
    UserHome["User Home ~/"]
    
    Root --> ProjectClaude[".claude/<br/>(Project config, git-tracked)"]
    Root --> ProjectMem["CLAUDE.md<br/>(Project memory)"]
    Root --> SrcDir["src/"]
    
    ProjectClaude --> PCommands["commands/*.md<br/>(Team slash commands)"]
    ProjectClaude --> PAgents["agents/*.md<br/>(Team subagents)"]
    ProjectClaude --> PSkills["skills/*/SKILL.md<br/>(Team skills)"]
    ProjectClaude --> PMCP["mcp.json<br/>(Team MCP servers)"]
    ProjectClaude --> PSettings["settings.json<br/>(Team settings & hooks)"]
    
    SrcDir --> ApiDir["api/"]
    ApiDir --> ApiMem["CLAUDE.md<br/>(Directory memory)"]
    
    UserHome --> UserClaude[".claude/<br/>(Personal config)"]
    
    UserClaude --> UCommands["commands/*.md<br/>(Personal commands)"]
    UserClaude --> UAgents["agents/*.md<br/>(Personal agents)"]
    UserClaude --> USkills["skills/*/SKILL.md<br/>(Personal skills)"]
    UserClaude --> UMCP["mcp.json<br/>(Personal MCP)"]
    UserClaude --> UHooks["hooks/*.sh<br/>(Hook scripts)"]
    UserClaude --> USettings["settings.json<br/>(Personal settings)"]
    UserClaude --> UMem["CLAUDE.md<br/>(Personal memory)"]
```

Sources: [README.md:507-568](), [INDEX.md:236-260](), [QUICK_REFERENCE.md:236-260]()

### File Location Reference Table

| Feature | Project Location | Personal Location | Auto-loaded | Git Tracked |
|---------|-----------------|-------------------|-------------|-------------|
| Slash Commands | `.claude/commands/*.md` | `~/.claude/commands/*.md` | No | Yes (project) |
| Subagents | `.claude/agents/*.md` | `~/.claude/agents/*.md` | No | Yes (project) |
| Memory | `./CLAUDE.md` | `~/.claude/CLAUDE.md` | Yes | Yes (project) |
| Skills | `.claude/skills/*/SKILL.md` | `~/.claude/skills/*/SKILL.md` | Yes | Yes (both) |
| MCP Config | `.claude/mcp.json` | `~/.claude/mcp.json` | Yes | Yes (project) |
| Hooks | `.claude/hooks/*.sh` | `~/.claude/hooks/*.sh` | Yes | Config only |
| Settings | `.claude/settings.json` | `~/.claude/settings.json` | Yes | Yes (project) |
| Plugins | `.claude/plugins/*/plugin.yaml` | `~/.claude/plugins/*/plugin.yaml` | Via install | No |

Sources: [README.md:573-607](), [INDEX.md:236-260]()

---

## CLI Commands Reference

### Core CLI Commands Table

| Command | Mode | Description | Output | Example |
|---------|------|-------------|--------|---------|
| `claude` | Interactive REPL | Start interactive session | Terminal UI | `claude` |
| `claude "query"` | Interactive REPL | Start with initial prompt | Terminal UI | `claude "explain this project"` |
| `claude -p "query"` | Print (non-interactive) | Single query, then exit | Text | `claude -p "review code"` |
| `claude -c` | Interactive REPL | Continue most recent session | Terminal UI | `claude -c` |
| `claude -c -p "query"` | Print | Continue in print mode | Text | `claude -c -p "check errors"` |
| `claude -r "session"` | Interactive REPL | Resume specific session | Terminal UI | `claude -r "auth-feature"` |
| `claude --version` | Info | Display version | Text | `claude --version` |
| `claude update` | Management | Update to latest version | Text | `claude update` |

Sources: [10-cli/README.md:24-36]()

### Essential CLI Flags Table

| Flag | Type | Purpose | Example |
|------|------|---------|---------|
| `-p, --print` | Mode | Non-interactive print mode | `claude -p "query"` |
| `-c, --continue` | Session | Continue last conversation | `claude -c` |
| `-r, --resume` | Session | Resume specific session | `claude -r "session-name"` |
| `--model` | Config | Set model (sonnet/opus/haiku) | `claude --model opus` |
| `--permission-mode` | Security | Set permission mode | `claude --permission-mode readonly` |
| `--output-format` | Output | Set output format (text/json) | `claude -p --output-format json` |
| `--max-turns` | Control | Limit autonomous turns | `claude -p --max-turns 3` |
| `--headless` | Mode | Run non-interactively | `claude --headless --task "test"` |
| `--tools` | Security | Specify allowed tools | `claude --tools "Read,Bash"` |
| `--mcp-config` | Integration | Load MCP servers | `claude --mcp-config ./mcp.json` |

Sources: [10-cli/README.md:38-46](), [10-cli/README.md:80-101](), [10-cli/README.md:125-148]()

### CLI Mode Comparison Diagram

```mermaid
graph LR
    CLI["claude command"]
    
    CLI --> Interactive["Interactive REPL<br/>Multi-turn conversation"]
    CLI --> Print["Print Mode<br/>claude -p"]
    
    Interactive --> Features1["Tab completion<br/>Command history<br/>Multi-line input<br/>Slash commands"]
    
    Print --> Features2["Single query<br/>Scriptable<br/>Pipeable<br/>JSON output<br/>Exit after response"]
    
    Print --> Pipe["cat file.log | claude -p"]
    Print --> JSON["claude -p --output-format json"]
    Print --> CI["GitHub Actions<br/>Jenkins Pipeline"]
```

Sources: [10-cli/README.md:47-76]()

---

## Hook Event Types

### Hook Event Lifecycle Diagram

```mermaid
sequenceDiagram
    participant User
    participant Claude["Claude Code"]
    participant Hook["Hook Script<br/>~/.claude/hooks/*.sh"]
    participant Tool["Tool Execution"]
    
    User->>Claude: "Write to file.ts"
    Claude->>Hook: PreToolUse:Write<br/>(file_path=file.ts)
    Hook->>Hook: Run format-code.sh
    Hook-->>Claude: Exit 0 (proceed)
    
    Claude->>Tool: Execute Write tool
    Tool-->>Claude: File written
    
    Claude->>Hook: PostToolUse:Write<br/>(file_path=file.ts)
    Hook->>Hook: Run security-scan.sh
    Hook-->>Claude: Exit 0 (success)
    
    alt Git Commit
        Claude->>Hook: PreCommit<br/>(no args)
        Hook->>Hook: Run pre-commit.sh
        Hook-->>Claude: Exit 0 or 1
    end
    
    Claude-->>User: Response with result
```

Sources: [README.md:260-295](), [claude_concepts_guide.md:1403-1450]()

### Hook Event Types Table

| Event Type | Category | When Triggered | Script Input | Example Use Case |
|------------|----------|----------------|--------------|------------------|
| `PreToolUse:Write` | Tool | Before writing file | `${file_path}` | Auto-format code |
| `PostToolUse:Write` | Tool | After writing file | `${file_path}` | Run security scan |
| `PreToolUse:Bash` | Tool | Before bash command | `${command}` | Validate command safety |
| `PostToolUse:Bash` | Tool | After bash command | `${command} ${exit_code}` | Log command execution |
| `PreToolUse:Read` | Tool | Before reading file | `${file_path}` | Access control check |
| `PostToolUse:Read` | Tool | After reading file | `${file_path}` | Track file access |
| `UserPromptSubmit` | Session | After user submits prompt | `${prompt}` | Validate input |
| `SessionStart` | Session | When session begins | None | Initialize environment |
| `SessionEnd` | Session | When session ends | None | Cleanup tasks |
| `PreCommit` | Git | Before git commit | None | Run tests |
| `PostCommit` | Git | After git commit | None | Update changelog |
| `PrePush` | Git | Before git push | None | Final validation |

Sources: [README.md:290-294](), [claude_concepts_guide.md:1403-1450]()

### Hook Configuration Example

Hooks are configured in `~/.claude/settings.json` or `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse:Write": "~/.claude/hooks/format-code.sh ${file_path}",
    "PostToolUse:Write": "~/.claude/hooks/security-scan.sh ${file_path}",
    "PreCommit": "~/.claude/hooks/pre-commit.sh",
    "PostToolUse:Bash": "~/.claude/hooks/log-bash.sh ${command} ${exit_code}"
  }
}
```

Sources: [README.md:279-286](), [10-cli/README.md:184]()

---

## Skill Auto-Invocation System

### Skill Structure and Loading

```mermaid
graph TB
    SkillDir["Skill Directory<br/>~/.claude/skills/code-review/"]
    
    SkillDir --> SkillMD["SKILL.md<br/>(Metadata + Instructions)"]
    SkillDir --> Scripts["scripts/<br/>(Python, Shell, etc)"]
    SkillDir --> Templates["templates/<br/>(Output formats)"]
    
    SkillMD --> Metadata["---<br/>name: code-review<br/>description: Comprehensive review<br/>tags: security, performance<br/>---"]
    SkillMD --> Instructions["# Code Review Instructions<br/>1. Security analysis<br/>2. Performance check<br/>3. Quality review"]
    
    Scripts --> Script1["analyze-metrics.py"]
    Scripts --> Script2["compare-complexity.py"]
    
    Templates --> Temp1["review-checklist.md"]
    Templates --> Temp2["finding-template.md"]
    
    Metadata --> AutoInvoke["Claude matches 'review'<br/>in user request"]
    Instructions --> Context["Loaded into context"]
```

Sources: [README.md:183-203](), [claude_concepts_guide.md:1206-1229]()

### Skill Auto-Invocation Criteria

Skills are automatically invoked when:

1. **Name Match**: Skill name appears in user request
2. **Description Match**: Description keywords match request context
3. **Tag Match**: Skill tags align with task type
4. **Context Match**: Relevant file types or patterns detected

Example: `code-review` skill auto-invokes when:
- User says "review this code"
- Tags match: `security`, `performance`, `quality`
- Context: Working in code files

Sources: [README.md:183-203](), [claude_concepts_guide.md:1206-1268]()

---

## MCP Protocol Integration

### MCP Server Connection Diagram

```mermaid
graph LR
    Claude["Claude Code"]
    Config[".claude/mcp.json<br/>~/.claude/mcp.json"]
    
    Claude --> Config
    
    Config --> GitHub["GitHub MCP Server<br/>@modelcontextprotocol/server-github"]
    Config --> DB["Database MCP Server<br/>@modelcontextprotocol/server-database"]
    Config --> FS["Filesystem MCP Server<br/>@modelcontextprotocol/server-filesystem"]
    Config --> Slack["Slack MCP Server<br/>@modelcontextprotocol/server-slack"]
    
    GitHub --> GitHubAPI["GitHub API<br/>(PRs, Issues, Repos)"]
    DB --> PostgreSQL["PostgreSQL/MySQL<br/>(Live queries)"]
    FS --> LocalFiles["Local Filesystem<br/>(File operations)"]
    Slack --> SlackAPI["Slack API<br/>(Messages, Channels)"]
```

Sources: [README.md:228-255](), [claude_concepts_guide.md:916-1005]()

### MCP Configuration Structure

Configuration file: `.claude/mcp.json` or `~/.claude/mcp.json`

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    },
    "database": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-database"],
      "env": {
        "DATABASE_URL": "postgresql://user:pass@localhost/db"
      }
    }
  }
}
```

Sources: [claude_concepts_guide.md:995-1010](), [claude_concepts_guide.md:1057-1071]()

### MCP Command Invocation Pattern

| MCP Server | Command Pattern | Example |
|------------|----------------|---------|
| GitHub | `/mcp__github__<action>` | `/mcp__github__list_prs` |
| Database | `/mcp__database__<action>` | `/mcp__database__query` |
| Filesystem | `/mcp__filesystem__<action>` | `/mcp__filesystem__read` |
| Slack | `/mcp__slack__<action>` | `/mcp__slack__send_message` |

Sources: [README.md:250-254](), [claude_concepts_guide.md:1012-1054]()

---

## Subagent Delegation System

### Subagent Configuration Structure

File: `.claude/agents/code-reviewer.md`

```yaml
---
name: code-reviewer
description: Comprehensive code quality and security analysis
tools: read, grep, diff, lint_runner
---

# Code Reviewer Agent

You are an expert code reviewer specializing in...
```

Sources: [claude_concepts_guide.md:285-299](), [README.md:209-225]()

### Subagent Tool Permissions

```mermaid
graph TB
    Subagent["Subagent Configuration<br/>.claude/agents/*.md"]
    
    Subagent --> AllTools["Option 1: Inherit All Tools<br/>(tools field omitted)"]
    Subagent --> SpecificTools["Option 2: Specific Tools<br/>(tools: read, write, bash)"]
    
    AllTools --> MainTools["All main thread tools<br/>Read, Write, Edit, Bash,<br/>Grep, Glob, MCP, etc."]
    
    SpecificTools --> Limited["Restricted subset<br/>Only listed tools available"]
    
    Limited --> ReadOnly["Example: read, grep<br/>(Read-only subagent)"]
    Limited --> FullAccess["Example: read, write, bash<br/>(Implementation subagent)"]
```

Sources: [claude_concepts_guide.md:260-277](), [claude_concepts_guide.md:453-498]()

### Subagent Types and Use Cases

| Subagent Type | Tools | Use Case | Example File |
|---------------|-------|----------|--------------|
| Code Reviewer | `read, grep, diff` | Code quality analysis | `.claude/agents/code-reviewer.md` |
| Test Engineer | `read, write, bash, grep` | Test generation and validation | `.claude/agents/test-engineer.md` |
| Documentation Writer | `read, write, grep` | Documentation generation | `.claude/agents/documentation-writer.md` |
| Secure Reviewer | `read, grep` | Security audit (read-only) | `.claude/agents/secure-reviewer.md` |
| Implementation Agent | `read, write, bash, edit, glob` | Feature implementation | `.claude/agents/implementation-agent.md` |

Sources: [README.md:212-218](), [claude_concepts_guide.md:279-414]()

---

## Plugin System Architecture

### Plugin Bundle Structure

```mermaid
graph TB
    Plugin["Plugin Directory<br/>.claude/plugins/pr-review/"]
    
    Plugin --> Manifest["plugin.yaml<br/>(Plugin metadata)"]
    Plugin --> Commands["commands/<br/>(Slash commands)"]
    Plugin --> Agents["agents/<br/>(Subagents)"]
    Plugin --> MCP["mcp/<br/>(MCP configs)"]
    Plugin --> Hooks["hooks/<br/>(Event hooks)"]
    Plugin --> Scripts["scripts/<br/>(Helper scripts)"]
    Plugin --> Templates["templates/<br/>(Output templates)"]
    Plugin --> Docs["README.md<br/>(Documentation)"]
    
    Manifest --> Meta["name: pr-review<br/>version: 1.0.0<br/>description: Complete PR workflow<br/>author: team"]
    
    Commands --> Cmd1["review-pr.md"]
    Commands --> Cmd2["check-security.md"]
    
    Agents --> Agent1["security-reviewer.md"]
    Agents --> Agent2["test-checker.md"]
    
    MCP --> MCPConfig["github-config.json"]
    
    Hooks --> Hook1["pre-review.js"]
```

Sources: [README.md:298-316](), [INDEX.md:148-165]()

### Plugin Installation Command

```bash
/plugin install pr-review
```

This installs all bundled components:
- Slash commands to `.claude/commands/`
- Subagents to `.claude/agents/`
- MCP configs merged into `.claude/mcp.json`
- Hooks to `.claude/hooks/`

Sources: [README.md:309-316]()

---

## Checkpoint System

### Checkpoint Commands Table

| Command | Purpose | Example |
|---------|---------|---------|
| `/checkpoint save "name"` | Create named checkpoint | `/checkpoint save "Before refactor"` |
| `/checkpoint list` | List all checkpoints | `/checkpoint list` |
| `/checkpoint rewind "name"` | Restore to checkpoint | `/checkpoint rewind "Before refactor"` |
| `/checkpoint diff c1 c2` | Compare checkpoints | `/checkpoint diff checkpoint-1 checkpoint-2` |

Sources: [README.md:331-343](), [README.md:353-358]()

### Checkpoint Use Case Patterns

| Pattern | Scenario | Workflow |
|---------|----------|----------|
| **Experimentation** | Try multiple approaches | Save → Experiment → Rewind if fails |
| **Safe Refactoring** | Major code changes | Save → Refactor → Test → Keep or rewind |
| **A/B Testing** | Compare solutions | Save → Approach A → Save → Rewind → Approach B → Compare |
| **Recovery** | Undo mistakes | Save periodically → Mistake → Rewind |

Sources: [README.md:345-351](), [README.md:353-358]()

---

## Advanced Features Quick Reference

### Planning Mode

**Command**: `/plan <task description>`

**Example**:
```
/plan Implement user authentication system
```

**Output**: Comprehensive step-by-step plan with:
- Task breakdown
- Time estimates
- Risk assessment
- Implementation order

Sources: [README.md:369-379]()

### Permission Modes

| Mode | Access Level | Use Case |
|------|-------------|----------|
| `unrestricted` | Full access (default) | Normal development |
| `confirm` | Requires confirmation | Learning/training |
| `readonly` | Analysis only, no writes | Code review/audit |
| `custom` | Granular permissions | Specific restrictions |

**Command**: `/permission <mode>`

Sources: [README.md:405-417]()

### Background Tasks

**Usage**: Request Claude to run long operations in background

**Example**:
```
User: Run all tests in background

Claude: Started bg-1234, you can continue working

[Later] Test results: 245 passed, 3 failed
```

Sources: [README.md:393-401]()

### Headless Mode

**Command**: `claude --headless --task "<task>"`

**Example**:
```bash
claude --headless --task "Run tests and generate report"
```

**Use Cases**:
- CI/CD pipelines
- Automated code reviews
- Batch processing
- Scheduled tasks

Sources: [README.md:419-426](), [10-cli/README.md:238-259]()

### Session Management

| Command | Purpose |
|---------|---------|
| `/session list` | Show all sessions |
| `/session new "name"` | Create new session |
| `/session switch "name"` | Switch to session |
| `/session save` | Save current state |

Sources: [README.md:428-436]()

---

## Quick Lookup Tables

### Installation Commands by Feature

| Feature | Installation Command | Location |
|---------|---------------------|----------|
| Slash Commands | `cp 01-slash-commands/*.md .claude/commands/` | `.claude/commands/` |
| Subagents | `cp 02-subagents/*.md .claude/agents/` | `.claude/agents/` |
| Memory | `cp 03-memory/project-CLAUDE.md ./CLAUDE.md` | `./CLAUDE.md` |
| Skills | `cp -r 05-skills/code-review ~/.claude/skills/` | `~/.claude/skills/` |
| MCP | `cp 04-mcp/github-mcp.json .claude/mcp.json` | `.claude/mcp.json` |
| Hooks | `cp 06-hooks/*.sh ~/.claude/hooks/` | `~/.claude/hooks/` |
| Plugins | `/plugin install pr-review` | Automatic |

Sources: [QUICK_REFERENCE.md:8-69](), [README.md:573-607]()

### Use Case to Feature Mapping

| Use Case | Recommended Features | Primary Files |
|----------|---------------------|---------------|
| Code Review | Subagent + Skill + Plugin | `.claude/agents/code-reviewer.md`, `~/.claude/skills/code-review/` |
| API Documentation | Slash Command + Skill | `.claude/commands/generate-api-docs.md` |
| Team Standards | Memory | `./CLAUDE.md` |
| GitHub Integration | MCP | `.claude/mcp.json` (github server) |
| Pre-commit Tests | Hook | `~/.claude/hooks/pre-commit.sh` |
| CI/CD Automation | CLI + Headless Mode | `claude --headless --task` |
| Safe Refactoring | Checkpoints + Planning | `/checkpoint save`, `/plan` |

Sources: [README.md:72-90](), [README.md:611-659]()

### Common CLI Patterns

| Pattern | Command | Use Case |
|---------|---------|----------|
| Quick question | `claude -p "query"` | Non-interactive query |
| Continue work | `claude -c` | Resume last session |
| Process file | `cat file.py \| claude -p "review"` | File analysis |
| JSON output | `claude -p --output-format json "query"` | Scripting/automation |
| Safe mode | `claude --permission-mode readonly` | Read-only analysis |
| Custom model | `claude --model opus "complex task"` | Specific model |
| CI/CD | `claude -p --max-turns 3 --output-format json` | Pipeline integration |

Sources: [10-cli/README.md:509-540]()

---

## Environment Variables

| Variable | Purpose | Example | Used By |
|----------|---------|---------|---------|
| `ANTHROPIC_API_KEY` | Claude API authentication | `sk-ant-...` | All Claude operations |
| `GITHUB_TOKEN` | GitHub MCP authentication | `ghp_...` | GitHub MCP server |
| `DATABASE_URL` | Database connection string | `postgresql://user:pass@host/db` | Database MCP server |
| `SLACK_TOKEN` | Slack API authentication | `xoxb-...` | Slack MCP server |

Sources: [README.md:241-247](), [10-cli/README.md:555-561]()

---

## Troubleshooting Reference

### Feature Not Loading

| Issue | Check | Solution |
|-------|-------|----------|
| Slash command not found | File location | Verify in `.claude/commands/` |
| Slash command not found | File name | Must match `/command-name` → `command-name.md` |
| Subagent not delegating | YAML frontmatter | Verify `name:` and `description:` fields |
| MCP connection failed | Environment variables | Check `echo $GITHUB_TOKEN` |
| MCP connection failed | MCP server | Verify server installed with `npx` |
| Hook not executing | File permissions | Run `chmod +x ~/.claude/hooks/*.sh` |
| Hook not executing | Configuration | Check `~/.claude/settings.json` hooks section |
| Skill not auto-invoking | Description clarity | Make description match use case |
| Memory not loaded | File location | Must be `CLAUDE.md` in project root or `.claude/` |

Sources: [README.md:683-701](), [10-cli/README.md:544-589]()

---

## File Path Patterns Reference

### Common File Path Patterns

| Pattern | Matches | Example |
|---------|---------|---------|
| `.claude/commands/*.md` | All slash commands | `optimize.md`, `pr.md` |
| `.claude/agents/*.md` | All subagents | `code-reviewer.md`, `test-engineer.md` |
| `.claude/skills/*/SKILL.md` | All skill definitions | `code-review/SKILL.md` |
| `.claude/hooks/*.sh` | All hook scripts | `pre-commit.sh`, `format-code.sh` |
| `**/CLAUDE.md` | All memory files | `./CLAUDE.md`, `src/api/CLAUDE.md` |
| `.claude/plugins/*/plugin.yaml` | All plugin manifests | `pr-review/plugin.yaml` |

Sources: [README.md:507-568](), [INDEX.md:236-260]()

---

This reference document provides quick lookup for Claude Code system concepts, configuration patterns, and common operations. For detailed implementation guides, refer to the specific feature sections linked throughout.