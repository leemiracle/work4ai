<!-- source: DeepWiki mcp.deepwiki.com · repo SuperClaude-Org/SuperClaude_Framework · page 9 Glossary · fetched 2026-11-19 -->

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