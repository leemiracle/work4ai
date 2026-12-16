<!-- source: DeepWiki mcp.deepwiki.com · repo SuperClaude-Org/SuperClaude_Framework · page 3 User Guide · fetched 2026-11-19 -->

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

