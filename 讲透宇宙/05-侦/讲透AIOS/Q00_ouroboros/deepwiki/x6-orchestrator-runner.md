<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page Orchestrator Runner · fetched 2026-11-16 -->

# Orchestrator Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/issue-176-subagent-mcp-inheritance.md](docs/guides/issue-176-subagent-mcp-inheritance.md)
- [src/ouroboros/orchestrator/adapter.py](src/ouroboros/orchestrator/adapter.py)
- [src/ouroboros/orchestrator/coordinator.py](src/ouroboros/orchestrator/coordinator.py)
- [src/ouroboros/orchestrator/execution_runtime_scope.py](src/ouroboros/orchestrator/execution_runtime_scope.py)
- [src/ouroboros/orchestrator/level_context.py](src/ouroboros/orchestrator/level_context.py)
- [src/ouroboros/orchestrator/parallel_executor.py](src/ouroboros/orchestrator/parallel_executor.py)
- [src/ouroboros/orchestrator/parallel_executor_models.py](src/ouroboros/orchestrator/parallel_executor_models.py)
- [src/ouroboros/orchestrator/rate_limit.py](src/ouroboros/orchestrator/rate_limit.py)
- [src/ouroboros/orchestrator/runner.py](src/ouroboros/orchestrator/runner.py)
- [src/ouroboros/orchestrator/session.py](src/ouroboros/orchestrator/session.py)
- [tests/unit/orchestrator/test_adapter.py](tests/unit/orchestrator/test_adapter.py)
- [tests/unit/orchestrator/test_coordinator.py](tests/unit/orchestrator/test_coordinator.py)
- [tests/unit/orchestrator/test_execution_runtime_scope.py](tests/unit/orchestrator/test_execution_runtime_scope.py)
- [tests/unit/orchestrator/test_level_context.py](tests/unit/orchestrator/test_level_context.py)
- [tests/unit/orchestrator/test_parallel_executor.py](tests/unit/orchestrator/test_parallel_executor.py)
- [tests/unit/orchestrator/test_rate_limit.py](tests/unit/orchestrator/test_rate_limit.py)
- [tests/unit/orchestrator/test_runner.py](tests/unit/orchestrator/test_runner.py)
- [tests/unit/orchestrator/test_session.py](tests/unit/orchestrator/test_session.py)

</details>



The Orchestrator Runner is the core execution engine of Ouroboros. It is responsible for transforming a `Seed` specification into an executable workflow, managing the lifecycle of agent sessions, and coordinating complex, multi-step implementation tasks through parallel execution and acceptance criteria (AC) decomposition.

## Purpose and Scope

The `OrchestratorRunner` acts as the bridge between the high-level requirement space (Seeds) and the low-level execution space (Agent Runtimes). It handles:
- **Prompt Engineering**: Synthesizing system and task prompts from Seed data [src/ouroboros/orchestrator/runner.py:38-42]().
- **Session Tracking**: Managing event-sourced session state and persistence via `SessionRepository` and `SessionTracker` [src/ouroboros/orchestrator/runner.py:101-101]().
- **Execution Strategy**: Selecting appropriate toolsets and personas based on the task type via `get_strategy` [src/ouroboros/orchestrator/runner.py:77-77]().
- **Parallelism**: Orchestrating concurrent AC execution while respecting dependency constraints using `ParallelACExecutor` [src/ouroboros/orchestrator/parallel_executor.py:1-26]().

## Architecture and Data Flow

The runner integrates multiple components to manage the transition from a static specification to a dynamic execution.

### System to Code Entity Mapping

The following diagram maps high-level architectural concepts to their specific implementation classes and files.

```mermaid
graph TD
    subgraph "Orchestration_Logic"
        Runner["OrchestratorRunner [runner.py]"]
        Result["OrchestratorResult [runner.py]"]
        SessionRepo["SessionRepository [session.py]"]
    end

    subgraph "Execution_Strategy"
        Strategy["ExecutionStrategy [execution_strategy.py]"]
        Profile["ExecutionProfile [profile_loader.py]"]
        Policy["CapabilityPolicy [policy.py]"]
    end

    subgraph "Runtime_Abstraction"
        Adapter["ClaudeAgentAdapter [adapter.py]"]
        Handle["RuntimeHandle [adapter.py]"]
        Runtime["AgentRuntime [adapter.py]"]
    end

    subgraph "Parallel_Execution"
        ParallelExec["ParallelACExecutor [parallel_executor.py]"]
        Outcome["ACExecutionOutcome [parallel_executor_models.py]"]
        Coord["LevelCoordinator [coordinator.py]"]
        Context["LevelContext [level_context.py]"]
    end

    Runner --> Strategy
    Runner --> ParallelExec
    Runner --> SessionRepo
    ParallelExec --> Coord
    ParallelExec --> Adapter
    ParallelExec --> Context
    Strategy --> Profile
    Strategy --> Policy
    Adapter --> Runtime
    Runtime -.-> Handle
```
**Sources:** [src/ouroboros/orchestrator/runner.py:33-101](), [src/ouroboros/orchestrator/parallel_executor.py:48-117](), [src/ouroboros/orchestrator/parallel_executor_models.py:26-34](), [src/ouroboros/orchestrator/session.py:205-215]()

### Execution Flow

The execution follows a structured pipeline to ensure reliable execution and observability.

```mermaid
sequenceDiagram
    participant CLI as "ooo run"
    participant Runner as "OrchestratorRunner"
    participant Repo as "SessionRepository"
    participant Parallel as "ParallelACExecutor"
    participant Adapter as "ClaudeAgentAdapter"

    CLI->>Runner: execute_seed(seed, parallel=True)
    Runner->>Repo: create_session(execution_id)
    Runner->>Runner: build_system_prompt(seed)
    
    alt "Parallel Execution"
        Runner->>Parallel: execute_parallel(seed, execution_plan)
        Parallel->>Adapter: execute_task(sub_ac_prompt)
        Adapter-->>Parallel: "AgentMessage (Stream)"
        Parallel-->>Runner: ParallelExecutionResult
    else "Sequential Execution"
        Runner->>Adapter: execute_task(full_seed_prompt)
        Adapter-->>Runner: "AgentMessage (Stream)"
    end

    Runner->>Repo: update_session_status()
    Runner-->>CLI: OrchestratorResult
```
**Sources:** [src/ouroboros/orchestrator/runner.py:347-444](), [src/ouroboros/orchestrator/parallel_executor.py:14-20](), [src/ouroboros/orchestrator/session.py:213-225]()

## OrchestratorRunner

The `OrchestratorRunner` class [src/ouroboros/orchestrator/runner.py:33-36]() is the primary coordinator. It encapsulates the logic for converting a `SeedContract` into a set of prompts and managing the resulting session.

### Key Functions
- **`execute_seed`**: The main entry point. It initializes the session, prepares prompts, and dispatches to either the parallel executor or a direct runtime task [src/ouroboros/orchestrator/runner.py:347-444]().
- **`build_system_prompt`**: Constructs the agent's identity and constraints using the `Seed`'s goal, constraints, and evaluation principles [tests/unit/orchestrator/test_runner.py:96-147]().
- **`_evaluate_tool_catalog_policy`**: Filters available tools based on the current execution profile and capability policies [src/ouroboros/orchestrator/runner.py:128-140]().

**Sources:** [src/ouroboros/orchestrator/runner.py:212-444](), [tests/unit/orchestrator/test_runner.py:94-147]()

## Parallel AC Execution and Decomposition

When parallel execution is enabled, the system uses `ParallelACExecutor` [src/ouroboros/orchestrator/parallel_executor.py:28-28]() to run multiple acceptance criteria simultaneously.

### Dependency Analysis and Leveling
The executor groups ACs into levels based on a dependency graph. ACs in Level 0 have no dependencies and run first. Subsequent ACs run only after their dependencies succeed [src/ouroboros/orchestrator/parallel_executor.py:7-9]().

### Sub-AC Decomposition
If an AC is deemed too complex, the `ParallelACExecutor` can trigger a decomposition phase:
1. **LLM Analysis**: The agent is asked to break the AC into 2-5 "Sub-ACs" using the `build_decomposition_system_prompt` [src/ouroboros/orchestrator/parallel_executor.py:63-65](), [src/ouroboros/orchestrator/parallel_executor.py:135-136]().
2. **Recursive Execution**: These Sub-ACs are executed in parallel in separate sessions [src/ouroboros/orchestrator/parallel_executor.py:9-9]().
3. **Safety Nets**: Decomposition is capped by `DEFAULT_MAX_DECOMPOSITION_DEPTH` (default 2) to prevent infinite loops [src/ouroboros/orchestrator/parallel_executor.py:133-134]().

### Level Context and Continuity
To ensure continuity between levels, the system extracts a `LevelContext`. This includes modified files, public API signatures, and summaries of work completed in previous levels to inform the next set of agents [src/ouroboros/orchestrator/level_context.py:1-15](), [src/ouroboros/orchestrator/parallel_executor.py:87-93]().

**Sources:** [src/ouroboros/orchestrator/parallel_executor.py:1-137](), [src/ouroboros/orchestrator/parallel_executor_models.py:37-85](), [src/ouroboros/orchestrator/level_context.py:1-172]()

## Session Tracking and Persistence

Ouroboros uses an event-sourced model for session management to ensure reliability and replayability.

- **`SessionRepository`**: Handles the persistence and reconstruction of session state from the `EventStore` [src/ouroboros/orchestrator/session.py:205-215]().
- **`SessionTracker`**: An immutable snapshot of session state, including progress, status, and processed message counts [src/ouroboros/orchestrator/session.py:76-101]().
- **`RuntimeHandle`**: A backend-neutral identifier that allows a session to be resumed even if the underlying process was interrupted [src/ouroboros/orchestrator/adapter.py:135-137]().
- **`ExecutionRuntimeScope`**: Provides stable identities and state paths for persisted runtime state, ensuring implementation and coordinator sessions remain distinct [src/ouroboros/orchestrator/execution_runtime_scope.py:16-22]().

**Sources:** [src/ouroboros/orchestrator/session.py:76-215](), [src/ouroboros/orchestrator/execution_runtime_scope.py:1-22]()

---

