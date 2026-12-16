<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · page 5 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/contributing/agent-os-kernel-terminology.md](docs/contributing/agent-os-kernel-terminology.md)
- [docs/events.md](docs/events.md)
- [pyproject.toml](pyproject.toml)
- [scripts/install.sh](scripts/install.sh)
- [src/ouroboros/events/base.py](src/ouroboros/events/base.py)
- [src/ouroboros/orchestrator/execution_runtime_scope.py](src/ouroboros/orchestrator/execution_runtime_scope.py)
- [src/ouroboros/orchestrator/level_context.py](src/ouroboros/orchestrator/level_context.py)
- [src/ouroboros/orchestrator/parallel_executor.py](src/ouroboros/orchestrator/parallel_executor.py)
- [src/ouroboros/orchestrator/parallel_executor_models.py](src/ouroboros/orchestrator/parallel_executor_models.py)
- [src/ouroboros/orchestrator/runner.py](src/ouroboros/orchestrator/runner.py)
- [src/ouroboros/orchestrator/workflow_lifecycle.py](src/ouroboros/orchestrator/workflow_lifecycle.py)
- [tests/unit/events/test_base.py](tests/unit/events/test_base.py)
- [tests/unit/orchestrator/test_execution_runtime_scope.py](tests/unit/orchestrator/test_execution_runtime_scope.py)
- [tests/unit/orchestrator/test_level_context.py](tests/unit/orchestrator/test_level_context.py)
- [tests/unit/orchestrator/test_parallel_executor.py](tests/unit/orchestrator/test_parallel_executor.py)
- [tests/unit/orchestrator/test_runner.py](tests/unit/orchestrator/test_runner.py)
- [tests/unit/orchestrator/test_workflow_lifecycle.py](tests/unit/orchestrator/test_workflow_lifecycle.py)
- [tests/unit/orchestrator/test_workflow_lifecycle_conformance.py](tests/unit/orchestrator/test_workflow_lifecycle_conformance.py)
- [tests/unit/orchestrator/test_workflow_lifecycle_events.py](tests/unit/orchestrator/test_workflow_lifecycle_events.py)
- [tests/unit/orchestrator/workflow_ir_conformance_fixtures.py](tests/unit/orchestrator/workflow_ir_conformance_fixtures.py)
- [tests/unit/persistence/test_schema.py](tests/unit/persistence/test_schema.py)
- [tests/unit/scripts/test_install_runtime_selection.py](tests/unit/scripts/test_install_runtime_selection.py)
- [uv.lock](uv.lock)

</details>



This document provides a technical overview of Ouroboros' architecture, including its deployment model, core components, and design patterns. For detailed implementation documentation:
- System deployment and component relationships: [System Architecture Overview](#5.1)
- Deep dives into engines and runners: [Core Components](#5.2)
- Event sourcing patterns: [Data Flow and State Management](#5.3)
- Skill/agent loading mechanisms: [Plugin System](#5.4)
- LLM provider integration: [LLM Integration and Adapters](#5.5)

## Architectural Principles

Ouroboros is built on three foundational patterns:

**1. Event Sourcing**  
All state mutations emit events to an event store, enabling audit trails, time-travel debugging, and cross-session resumability. The system uses a dedicated `workflow_ir` aggregate type for durable lifecycle events [src/ouroboros/orchestrator/workflow_lifecycle.py:39-47]().

**2. Hexagonal Architecture**  
Core domain logic is isolated from external concerns. The system supports multiple runtime backends (Claude, Codex, OpenCode, Hermes, etc.) through a unified `AgentRuntime` interface and `AgentRuntime` implementations [src/ouroboros/orchestrator/runner.py:47-52]().

**3. Parallel Execution & Decomposition**  
Complex Acceptance Criteria (ACs) are decomposed into sub-ACs and executed in parallel using the `ParallelACExecutor` [src/ouroboros/orchestrator/parallel_executor.py:1-10](). This allows the system to scale execution horizontally across multiple Claude sessions while maintaining dependency safety.

**Sources**: [src/ouroboros/orchestrator/workflow_lifecycle.py:39-47](), [src/ouroboros/orchestrator/runner.py:47-52](), [src/ouroboros/orchestrator/parallel_executor.py:1-10]()

## System Topology

```mermaid
graph TB
    subgraph "User Layer"
        CLI["ouroboros CLI<br/>(Typer app)"]
        Claude["Claude Code<br/>(ooo commands)"]
        Kiro["Kiro CLI<br/>(ooo commands)"]
    end
    
    subgraph "Orchestration Layer"
        MCPServer["MCPServerAdapter<br/>(mcp package)"]
        OrchestratorRunner["OrchestratorRunner<br/>(Execution Lifecycle)"]
        ParallelExecutor["ParallelACExecutor<br/>(Parallel Sub-ACs)"]
    end
    
    subgraph "Domain Layer"
        InterviewEngine["InterviewEngine<br/>(Socratic/Ambiguity)"]
        EvolutionaryLoop["EvolutionaryLoop<br/>(Wonder/Reflect)"]
        DependencyAnalyzer["DependencyAnalyzer<br/>(AC Graph)"]
        Verifier["Verifier<br/>(AC Validation)"]
    end
    
    subgraph "Persistence Layer"
        EventStore["EventStore<br/>(SQLite/aiosqlite)"]
        CheckpointStore["CheckpointStore<br/>(State Persistence)"]
        WorkflowIR["Workflow IR<br/>(Lifecycle Events)"]
    end
    
    subgraph "Integration Layer"
        AgentRuntime["AgentRuntime<br/>(Interface)"]
        ClaudeAdapter["ClaudeCodeAdapter"]
        CopilotAdapter["CopilotRuntime"]
    end
    
    CLI --> MCPServer
    Claude --> MCPServer
    Kiro --> MCPServer
    
    MCPServer --> OrchestratorRunner
    OrchestratorRunner --> ParallelExecutor
    ParallelExecutor --> DependencyAnalyzer
    ParallelExecutor --> Verifier
    
    OrchestratorRunner --> EventStore
    OrchestratorRunner --> CheckpointStore
    EventStore --> WorkflowIR
    
    ParallelExecutor --> AgentRuntime
    AgentRuntime --> ClaudeAdapter
    AgentRuntime --> CopilotAdapter
```

**Component Responsibilities**

| Component | Purpose | Primary Entities |
|-----------|---------|-----------------|
| **OrchestratorRunner** | Manages the top-level execution lifecycle of a `Seed` | `OrchestratorRunner` [src/ouroboros/orchestrator/runner.py:14-18]() |
| **ParallelACExecutor** | Executes ACs in parallel based on dependency analysis | `ParallelACExecutor` [src/ouroboros/orchestrator/parallel_executor.py:13-26]() |
| **DependencyAnalyzer** | Analyzes AC dependencies to build execution levels | `DependencyGraph` [src/ouroboros/orchestrator/parallel_executor.py:123-126]() |
| **Workflow Lifecycle** | Tracks IR-level state transitions (PENDING, STARTED, etc.) | `WorkflowLifecycleEvent` [src/ouroboros/orchestrator/workflow_lifecycle.py:89-102]() |
| **Event Store** | Durable asynchronous event persistence | `EventStore` [src/ouroboros/orchestrator/runner.py:118-118]() |

**Sources**: [src/ouroboros/orchestrator/runner.py:14-118](), [src/ouroboros/orchestrator/parallel_executor.py:13-126](), [src/ouroboros/orchestrator/workflow_lifecycle.py:89-102]()

## Deployment Model

```mermaid
graph LR
    subgraph "Distribution"
        PyPI["PyPI<br/>ouroboros-ai"]
    end
    
    subgraph "Installation"
        InstallScript["install.sh<br/>(uv/pipx detection)"]
    end
    
    subgraph "Runtime Environment"
        PythonEnv["Python 3.12+"]
        MCPServer["MCP Server<br/>(FastMCP/mcp)"]
    end
    
    subgraph "Host Agents"
        ClaudeCode["Claude Code"]
        Codex["Codex CLI"]
        Copilot["GitHub Copilot CLI"]
    end
    
    PyPI --> InstallScript
    InstallScript --> PythonEnv
    PythonEnv --> MCPServer
    MCPServer --> ClaudeCode
    MCPServer --> Codex
    MCPServer --> Copilot
```

**Python Package** (`ouroboros-ai`)  
Requires Python 3.12+ [pyproject.toml:9-9](). Distribution is managed via `hatch` [pyproject.toml:36-38](). The installer `scripts/install.sh` automatically detects available runtimes and installs corresponding extras like `[claude]` or `[mcp]` [scripts/install.sh:197-204]().

**MCP Server Registration**  
The system acts as an MCP server. Registration occurs during `ouroboros setup`, which detects the host environment (e.g., Claude Code, Codex, or Copilot) and writes the appropriate configuration to the agent's plugin directory [README.md:115-116]().

**Sources**: [pyproject.toml:9-38](), [scripts/install.sh:197-204](), [README.md:115-116]()

## Core Component Mapping

This diagram bridges the high-level system functions with specific code entities responsible for them.

```mermaid
graph TB
    subgraph "System Function"
        F1["Seed Execution"]
        F2["Parallel Dispatch"]
        F3["AC Verification"]
        F4["State Recovery"]
    end
    
    subgraph "Code Entity (Entity Space)"
        E1["OrchestratorRunner"]
        E2["ParallelACExecutor"]
        E3["Verifier"]
        E4["CheckpointStore"]
    end
    
    subgraph "Data Structures"
        D1["Seed"]
        D2["ACExecutionResult"]
        D3["VerifierVerdict"]
        D4["WorkflowLifecycleEvent"]
    end
    
    F1 --> E1
    F2 --> E2
    F3 --> E3
    F4 --> E4
    
    E1 --> D1
    E2 --> D2
    E3 --> D3
    E1 --> D4
```

**Execution Orchestration**  
The `OrchestratorRunner` converts a `Seed` into a system prompt using `render_seed_contract_for_execution` [src/ouroboros/orchestrator/runner.py:38-42](). It delegates the heavy lifting of multi-AC execution to the `ParallelACExecutor` [src/ouroboros/orchestrator/parallel_executor.py:27-28]().

**Verification Pipeline**  
Every AC execution results in an `ACExecutionResult` [src/ouroboros/orchestrator/parallel_executor.py:97-97](). The `Verifier` then issues a `VerifierVerdict` to determine if the criteria were actually met [src/ouroboros/orchestrator/parallel_executor.py:112-117]().

**Sources**: [src/ouroboros/orchestrator/runner.py:38-42](), [src/ouroboros/orchestrator/parallel_executor.py:27-117]()

## Data Flow: Requirement to Verification

```mermaid
sequenceDiagram
    participant User
    participant Runner as OrchestratorRunner
    participant Parallel as ParallelACExecutor
    participant Verifier as Verifier
    participant ES as EventStore
    
    User->>Runner: execute_seed(seed)
    Runner->>ES: create_workflow_progress_event(STARTED)
    Runner->>Parallel: execute_parallel(plan)
    
    loop For each Dependency Level
        Parallel->>Parallel: Decompose AC into Sub-ACs
        Parallel->>ES: create_subtask_event(STARTED)
        Parallel->>Verifier: verify(evidence)
        Verifier-->>Parallel: VerifierVerdict(SUCCESS)
        Parallel->>ES: create_subtask_event(COMPLETED)
    end
    
    Parallel-->>Runner: ParallelExecutionResult
    Runner->>ES: create_session_completed_event()
    Runner-->>User: OrchestratorResult
```

**Event Sourcing and Replay**  
The `WorkflowLifecycleEvent` provides a replay-safe record of the execution [src/ouroboros/orchestrator/workflow_lifecycle.py:4-7](). It filters out "replay-unsafe" keys like API tokens or raw stderr to ensure the ledger can be shared or re-executed safely [src/ouroboros/orchestrator/workflow_lifecycle.py:49-71]().

**Persistence and Checkpoints**  
State is periodically saved to the `CheckpointStore` [src/ouroboros/orchestrator/runner.py:103-103](). This allows long-running loops like `ralph` to reconstruct state across process restarts [README.ko.md:193-195]().

**Sources**: [src/ouroboros/orchestrator/workflow_lifecycle.py:4-71](), [src/ouroboros/orchestrator/runner.py:103-103](), [README.ko.md:193-195]()

---

