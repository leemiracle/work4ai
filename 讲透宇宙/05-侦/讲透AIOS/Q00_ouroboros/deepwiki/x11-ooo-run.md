<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page ooo run · fetched 2026-11-16 -->

# ooo run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/opencode-subagent-bridge.md](docs/guides/opencode-subagent-bridge.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/cli/commands/run.py](src/ouroboros/cli/commands/run.py)
- [src/ouroboros/core/project_paths.py](src/ouroboros/core/project_paths.py)
- [src/ouroboros/mcp/tools/evolution_handlers.py](src/ouroboros/mcp/tools/evolution_handlers.py)
- [src/ouroboros/mcp/tools/execution_handlers.py](src/ouroboros/mcp/tools/execution_handlers.py)
- [src/ouroboros/orchestrator/execution_runtime_scope.py](src/ouroboros/orchestrator/execution_runtime_scope.py)
- [src/ouroboros/orchestrator/level_context.py](src/ouroboros/orchestrator/level_context.py)
- [src/ouroboros/orchestrator/parallel_executor.py](src/ouroboros/orchestrator/parallel_executor.py)
- [src/ouroboros/orchestrator/parallel_executor_models.py](src/ouroboros/orchestrator/parallel_executor_models.py)
- [src/ouroboros/orchestrator/runner.py](src/ouroboros/orchestrator/runner.py)
- [tests/unit/cli/test_run_qa.py](tests/unit/cli/test_run_qa.py)
- [tests/unit/core/test_project_paths.py](tests/unit/core/test_project_paths.py)
- [tests/unit/core/test_seed_project_path_callers.py](tests/unit/core/test_seed_project_path_callers.py)
- [tests/unit/orchestrator/test_execution_runtime_scope.py](tests/unit/orchestrator/test_execution_runtime_scope.py)
- [tests/unit/orchestrator/test_level_context.py](tests/unit/orchestrator/test_level_context.py)
- [tests/unit/orchestrator/test_parallel_executor.py](tests/unit/orchestrator/test_parallel_executor.py)
- [tests/unit/orchestrator/test_runner.py](tests/unit/orchestrator/test_runner.py)

</details>



The `ooo run` command executes a Seed specification through the Ouroboros workflow engine. This page covers the execution architecture, parallel AC decomposition, job management, progress tracking, and QA verification.

For generating seeds from interviews, see [4.1.2 ooo seed](). For evaluating completed executions, see [4.1.4 ooo evaluate](). For persistent execution loops, see [4.1.7 ooo ralph]().

---

## Purpose and Scope

The `ooo run` command converts a Seed YAML specification into an executable workflow using the Claude Agent SDK. It provides:

- **Parallel Execution**: Executes acceptance criteria (ACs) in parallel based on dependency analysis [src/ouroboros/orchestrator/parallel_executor.py:1-9]().
- **Sub-AC Decomposition**: Claude-driven decomposition of complex ACs into atomic Sub-ACs for faster, isolated execution [src/ouroboros/orchestrator/parallel_executor.py:8-9]().
- **Synchronous execution** via `ouroboros_execute_seed` (blocks until completion) [src/ouroboros/mcp/tools/execution_handlers.py:4-4]().
- **Asynchronous execution** via `ouroboros_start_execute_seed` (returns immediately with job tracking) [src/ouroboros/mcp/tools/execution_handlers.py:5-6]().
- **Progress monitoring** via event-driven updates and TUI/HUD snapshots [src/ouroboros/orchestrator/runner.py:62-72]().
- **Automatic QA verification** using typed evidence and verifier contracts [src/ouroboros/orchestrator/parallel_executor.py:112-117]().

**Sources:** [src/ouroboros/mcp/tools/execution_handlers.py:1-6](), [src/ouroboros/orchestrator/parallel_executor.py:1-26](), [src/ouroboros/cli/commands/run.py:1-5]().

---

## Architecture Overview

The execution system is built on an event-sourced orchestration layer that manages the lifecycle of an `AgentRuntime`.

**Execution Component Mapping**

```mermaid
graph TB
    subgraph "MCP_Layer"
        ["ExecuteSeedHandler"]
        ["StartExecuteSeedHandler"]
        ["JobManager"]
    end
    
    subgraph "Orchestration_Layer"
        ["OrchestratorRunner"]
        ["ParallelACExecutor"]
        ["SessionRepository"]
    end
    
    subgraph "Agent_Runtime"
        ["AgentRuntime"]
        ["RuntimeHandle"]
    end
    
    subgraph "Persistence"
        ["EventStore"]
        ["CheckpointStore"]
    end
    
    ["ExecuteSeedHandler"] --> ["OrchestratorRunner"]
    ["StartExecuteSeedHandler"] --> ["JobManager"]
    ["JobManager"] --> ["OrchestratorRunner"]
    
    ["OrchestratorRunner"] --> ["ParallelACExecutor"]
    ["OrchestratorRunner"] --> ["AgentRuntime"]
    ["OrchestratorRunner"] --> ["SessionRepository"]
    
    ["ParallelACExecutor"] --> ["AgentRuntime"]
    ["OrchestratorRunner"] --> ["CheckpointStore"]
    ["SessionRepository"] --> ["EventStore"]
    ["AgentRuntime"] --> ["RuntimeHandle"]
```
**Sources:** [src/ouroboros/orchestrator/runner.py:47-52](), [src/ouroboros/orchestrator/parallel_executor.py:13-26](), [src/ouroboros/mcp/tools/execution_handlers.py:4-6](), [src/ouroboros/orchestrator/session.py:101-101]().

---

## Parallel Execution and Decomposition

Ouroboros uses a `ParallelACExecutor` to accelerate execution by running independent Acceptance Criteria (ACs) simultaneously.

### Dependency Analysis
The executor builds a dependency graph of ACs. ACs are grouped into levels where all ACs in a level can run in parallel because their dependencies are satisfied [src/ouroboros/orchestrator/parallel_executor.py:3-4]().

### Sub-AC Decomposition
If an AC is deemed complex, the `ParallelACExecutor` uses Claude to decompose it into `Sub-ACs` [src/ouroboros/orchestrator/parallel_executor.py:8-9]().
- **Depth Safety**: Decomposition is limited by `MAX_DECOMPOSITION_DEPTH` (default: 2) to prevent infinite recursion [src/ouroboros/orchestrator/parallel_executor.py:133-134]().
- **Isolation**: Each Sub-AC is executed in its own separate Claude session to ensure context isolation [src/ouroboros/orchestrator/parallel_executor.py:9]().

### Outcome Classification
Individual AC results are classified into `ACExecutionOutcome`:
- `SUCCEEDED`: AC met requirements [src/ouroboros/orchestrator/parallel_executor.py:96]().
- `FAILED`: Execution failed or verifier rejected [src/ouroboros/orchestrator/parallel_executor.py:96]().

**Sources:** [src/ouroboros/orchestrator/parallel_executor.py:1-10](), [src/ouroboros/orchestrator/parallel_executor.py:131-137](), [src/ouroboros/orchestrator/parallel_executor_models.py:96-101]().

---

## Execution Flow

**End-to-End Execution Sequence**

```mermaid
sequenceDiagram
    participant User as "User / Claude"
    participant MCP as "MCP Server"
    participant JobMgr as "JobManager"
    participant Runner as "OrchestratorRunner"
    participant PExec as "ParallelACExecutor"
    participant Store as "EventStore"
    
    User->>MCP: "ouroboros_start_execute_seed(seed_content)"
    MCP->>JobMgr: "start_job()"
    JobMgr-->>User: "{job_id, session_id}"
    
    Note over JobMgr, Runner: "Async Task Spawned"
    JobMgr->>Runner: "execute_seed()"
    Runner->>Store: "append(session_started)"
    
    Runner->>PExec: "execute_parallel(seed)"
    loop "For Each Dependency Level"
        PExec->>PExec: "decompose_complex_acs()"
        PExec->>Store: "append(level_started)"
        PExec->>Runner: "run_ac_worker()"
        Runner-->>PExec: "ACExecutionResult"
        PExec->>Store: "append(level_completed)"
    end
    
    Runner->>Store: "append(session_completed)"
    Runner-->>JobMgr: "OrchestratorResult"
```
**Sources:** [src/ouroboros/orchestrator/runner.py:13-18](), [src/ouroboros/orchestrator/parallel_executor.py:13-20](), [src/ouroboros/mcp/tools/execution_handlers.py:5-6]().

---

## Progress Monitoring and TUI

### Event Emission
The `OrchestratorRunner` and `ParallelACExecutor` emit events for real-time tracking:
- `workflow_progress`: Overall percentage and current AC status [src/ouroboros/orchestrator/events.py:71]().
- `heartbeat`: Periodic signals to detect stalled workers [src/ouroboros/orchestrator/parallel_executor.py:70]().
- `ac_stall_detected`: Emitted when an AC worker stops responding [src/ouroboros/orchestrator/parallel_executor.py:69]().

### Session Status Reconstruction
The `SessionRepository` reconstructs the current state of any session by replaying events from the `EventStore` [src/ouroboros/orchestrator/session.py:101-102](). This enables the TUI to show:
- **Messages Processed**: Total turns taken by the agent [src/ouroboros/orchestrator/runner.py:160]().
- **Active Status**: Whether the session is `COMPLETED`, `PAUSED`, or `FAILED` [src/ouroboros/orchestrator/session.py:101-101]().

**Sources:** [src/ouroboros/orchestrator/runner.py:62-72](), [src/ouroboros/orchestrator/parallel_executor.py:68-71](), [src/ouroboros/mcp/tools/execution_handlers.py:189-193]().

---

## QA Verification and Evidence

Execution is not considered complete until requirements are verified via `typed_evidence` [src/ouroboros/orchestrator/parallel_executor.py:97]().

- **Evidence Extraction**: The system parses `EvidenceRecord` from agent output, including `files_touched`, `commands_run`, and `tests_passed` [src/ouroboros/orchestrator/parallel_executor.py:77-79]().
- **Verifier Pass**: A separate `Verifier` component issues a `VerifierVerdict` based on the parsed evidence [src/ouroboros/orchestrator/parallel_executor.py:112-115]().
- **Quality Bar**: Derived from the seed's acceptance criteria to guide the agent [src/ouroboros/cli/commands/run.py:74-77]().

**Sources:** [src/ouroboros/orchestrator/parallel_executor_models.py:72-79](), [src/ouroboros/orchestrator/parallel_executor.py:112-117](), [src/ouroboros/cli/commands/run.py:74-77]().

---

## Configuration and Defaults

| Setting | Source | Default | Description |
|---------|--------|---------|-------------|
| `max_decomposition_depth` | `OUROBOROS_MAX_DECOMPOSITION_DEPTH` | `2` | Max levels of AC sub-division [src/ouroboros/orchestrator/parallel_executor.py:133](). |
| `max_parallel_workers` | `OUROBOROS_MAX_PARALLEL_WORKERS` | `get_max_parallel_workers()` | Max concurrent AC jobs [src/ouroboros/mcp/tools/execution_handlers.py:20](). |
| `execution_mode` | `seed.orchestrator.execution_mode` | `fat_harness` | Primary execution strategy [src/ouroboros/mcp/tools/execution_handlers.py:110](). |

**Sources:** [src/ouroboros/orchestrator/parallel_executor.py:131-137](), [src/ouroboros/mcp/tools/execution_handlers.py:20-20](), [src/ouroboros/mcp/tools/execution_handlers.py:101-117]().

---

