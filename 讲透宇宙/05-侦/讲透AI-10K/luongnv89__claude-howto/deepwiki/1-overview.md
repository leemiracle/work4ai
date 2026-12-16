<!-- source: DeepWiki mcp.deepwiki.com · repo luongnv89/claude-howto · page 1 Overview · fetched 2026-11-19 -->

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

