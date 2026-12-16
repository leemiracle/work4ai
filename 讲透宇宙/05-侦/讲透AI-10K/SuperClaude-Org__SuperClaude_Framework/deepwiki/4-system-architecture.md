<!-- source: DeepWiki mcp.deepwiki.com · repo SuperClaude-Org/SuperClaude_Framework · page 4 System Architecture · fetched 2026-11-19 -->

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

