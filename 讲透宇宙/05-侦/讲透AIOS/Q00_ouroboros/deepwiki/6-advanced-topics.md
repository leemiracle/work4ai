<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · page 6 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ouroboros/auto/adapters.py](src/ouroboros/auto/adapters.py)
- [src/ouroboros/auto/interview_driver.py](src/ouroboros/auto/interview_driver.py)
- [src/ouroboros/auto/pipeline.py](src/ouroboros/auto/pipeline.py)
- [src/ouroboros/auto/state.py](src/ouroboros/auto/state.py)
- [src/ouroboros/cli/commands/auto.py](src/ouroboros/cli/commands/auto.py)
- [src/ouroboros/core/lineage.py](src/ouroboros/core/lineage.py)
- [src/ouroboros/events/lineage.py](src/ouroboros/events/lineage.py)
- [src/ouroboros/evolution/loop.py](src/ouroboros/evolution/loop.py)
- [src/ouroboros/evolution/projector.py](src/ouroboros/evolution/projector.py)
- [src/ouroboros/mcp/job_manager.py](src/ouroboros/mcp/job_manager.py)
- [src/ouroboros/mcp/tools/auto_handler.py](src/ouroboros/mcp/tools/auto_handler.py)
- [src/ouroboros/mcp/tools/ralph_handlers.py](src/ouroboros/mcp/tools/ralph_handlers.py)
- [src/ouroboros/mcp/tools/subagent.py](src/ouroboros/mcp/tools/subagent.py)
- [src/ouroboros/ralph_loop.py](src/ouroboros/ralph_loop.py)
- [tests/unit/auto/test_interview_pipeline.py](tests/unit/auto/test_interview_pipeline.py)
- [tests/unit/auto/test_pipeline_defaulted_sections_surface.py](tests/unit/auto/test_pipeline_defaulted_sections_surface.py)
- [tests/unit/auto/test_pipeline_evaluate.py](tests/unit/auto/test_pipeline_evaluate.py)
- [tests/unit/auto/test_pipeline_ralph_handoff.py](tests/unit/auto/test_pipeline_ralph_handoff.py)
- [tests/unit/auto/test_safe_default_observability.py](tests/unit/auto/test_safe_default_observability.py)
- [tests/unit/auto/test_surface.py](tests/unit/auto/test_surface.py)
- [tests/unit/cli/test_auto_command.py](tests/unit/cli/test_auto_command.py)
- [tests/unit/core/test_lineage.py](tests/unit/core/test_lineage.py)
- [tests/unit/evolution/test_wonder_scope.py](tests/unit/evolution/test_wonder_scope.py)
- [tests/unit/mcp/tools/test_ralph_handler.py](tests/unit/mcp/tools/test_ralph_handler.py)
- [tests/unit/mcp/tools/test_subagent.py](tests/unit/mcp/tools/test_subagent.py)
- [tests/unit/test_detached_auto_docs.py](tests/unit/test_detached_auto_docs.py)
- [tests/unit/test_graceful_shutdown.py](tests/unit/test_graceful_shutdown.py)
- [tests/unit/test_lineage.py](tests/unit/test_lineage.py)
- [tests/unit/test_projector_directives.py](tests/unit/test_projector_directives.py)
- [tests/unit/test_ralph_loop_timeout.py](tests/unit/test_ralph_loop_timeout.py)

</details>



This page covers advanced features and patterns for power users who need fine-grained control over Ouroboros workflows, integration points, and execution strategies. Topics include persistent evolutionary loops (Ralph), asynchronous job management, brownfield codebase exploration, and the fully automated pipeline.

For basic command usage and workflows, see [User Guide](#4). For system architecture and component details, see [Core Components](#5.2).

---

## Ralph and Persistent Loops

Ralph implements a persistent evolutionary loop that manages the lifecycle of an ontology across multiple generations (O₁ → O₂ → ... → Oₙ). Unlike a standard run, Ralph mode can reconstruct state across sessions using an event-sourced architecture.

### Evolutionary Cycle Architecture

```mermaid
graph TD
    subgraph "Generation N"
        Wonder["WonderEngine<br/>(Generate Questions)"]
        Reflect["ReflectEngine<br/>(Analyze Feedback)"]
        SeedGen["SeedGenerator<br/>(Evolve Specification)"]
        Execute["OrchestratorRunner<br/>(Apply Changes)"]
        Evaluate["EvaluationPipeline<br/>(Verify Results)"]
    end

    Wonder --> Reflect
    Reflect --> SeedGen
    SeedGen --> Execute
    Execute --> Evaluate
    Evaluate -->|"Not Converged"| Wonder
    Evaluate -->|"Similarity >= 0.95"| Converged["Converged Status"]

    subgraph "Persistence Layer"
        Events[("EventStore<br/>(SQLite/JSONL)")]
        Projector["LineageProjector<br/>(State Reconstruction)"]
    end

    Wonder -.->|Emit Event| Events
    Execute -.->|Emit Event| Events
    Events -.-> Projector
    Projector -.->|"Rebuild Lineage"| Wonder
```

The loop is managed by the `EvolutionaryLoop` class [src/ouroboros/evolution/loop.py:181](), which coordinates the `WonderEngine` [src/ouroboros/evolution/loop.py:65]() and `ReflectEngine` [src/ouroboros/evolution/loop.py:60]() to drive autonomous evolution. It uses `ConvergenceCriteria` [src/ouroboros/evolution/loop.py:53]() to determine when the specification has stabilized.

For details, see [Ralph and Persistent Loops](#6.1).

**Sources:** [src/ouroboros/evolution/loop.py:1-198](), [src/ouroboros/core/lineage.py:33-44]()

---

## Job Management and Async Execution

For long-running operations triggered via MCP, Ouroboros uses a `JobManager` to handle background execution, status polling, and state reconstruction from events.

### Job Lifecycle

| Status | Description |
|--------|-------------|
| `QUEUED` | Job created but not yet picked up by the event loop [src/ouroboros/mcp/job_manager.py:28](). |
| `RUNNING` | Active execution; `JobSnapshot` provides real-time progress [src/ouroboros/mcp/job_manager.py:29](). |
| `CANCEL_REQUESTED` | User signaled cancellation via `request_cancellation` [src/ouroboros/mcp/job_manager.py:30](). |
| `COMPLETED` | Terminal state; results available in `result_text` [src/ouroboros/mcp/job_manager.py:31](). |
| `FAILED` | Terminal state; error details captured in `error` field [src/ouroboros/mcp/job_manager.py:32](). |

The `JobManager` [src/ouroboros/mcp/job_manager.py:189]() persists lifecycle transitions as events (e.g., `mcp.job.completed` [src/ouroboros/mcp/job_manager.py:171]()), allowing long-running tasks to survive server restarts or client disconnections.

For details, see [Job Management and Async Execution](#6.2).

**Sources:** [src/ouroboros/mcp/job_manager.py:25-69](), [src/ouroboros/mcp/job_manager.py:189-205]()

---

## Brownfield Project Exploration

Ouroboros handles existing codebases through deep context injection. During the `ooo auto` or `ooo interview` phase, the system uses a `CodebaseExplorer` (via the interview backend) to ground the `Seed` in actual repository constraints.

### Context Injection Flow

```mermaid
graph LR
    User["User Goal"]
    Explorer["CodebaseExplorer<br/>(Repo Scan)"]
    Driver["AutoInterviewDriver"]
    Backend["HandlerInterviewBackend"]
    LLM["Claude / OpenCode"]

    User --> Driver
    Explorer -->|Repo Context| Driver
    Driver --> Backend
    Backend -->|Subagent Payload| LLM
    LLM -->|Context-Aware Question| User
```

The `AutoInterviewDriver` [src/ouroboros/auto/interview_driver.py:9]() utilizes `repo_auto_answer_context` [src/ouroboros/auto/interview_driver.py:33]() to ensure that interview questions and answers are relevant to the local development environment. It interacts with the `HandlerInterviewBackend` [src/ouroboros/auto/adapters.py:111]() to manage session persistence.

For details, see [Brownfield Project Exploration](#6.3).

**Sources:** [src/ouroboros/auto/interview_driver.py:1-132](), [src/ouroboros/auto/adapters.py:111-165]()

---

## Lineage Tracking and Evolution

Every change in the ontology is tracked as a `GenerationRecord` [src/ouroboros/core/lineage.py:32]() within an `OntologyLineage` [src/ouroboros/core/lineage.py:35]().

### Lineage Projection

The `LineageProjector` [src/ouroboros/evolution/projector.py:59]() reconstructs the history of an evolutionary loop by replaying events. It processes `lineage_generation_started` [src/ouroboros/evolution/loop.py:48]() and `lineage_generation_completed` [src/ouroboros/evolution/loop.py:44]() to build a consistent view of how the `Seed` evolved across generations.

For details, see [Lineage Tracking and Evolution](#6.4).

**Sources:** [src/ouroboros/evolution/projector.py:59-69](), [src/ouroboros/core/lineage.py:35-45](), [src/ouroboros/evolution/loop.py:40-52]()

---

## Drift Detection and Observability

To prevent the AI from drifting away from the original user intent, Ouroboros tracks `DriftMeasurement` [src/ouroboros/evolution/loop.py:66]() and emits `DriftMeasuredEvent` during the evolutionary cycle.

### Observability Metrics

| Metric | Code Entity | Description |
|--------|-------------|-------------|
| **Drift Score** | `DriftMeasurement` | Measures goal/constraint divergence [src/ouroboros/evolution/loop.py:66](). |
| **Ambiguity Score** | `BACKEND_READY_AMBIGUITY_THRESHOLD` | Threshold (0.20) for interview completion [src/ouroboros/auto/interview_driver.py:120](). |
| **Convergence** | `ConvergenceCriteria` | Measures similarity between generations [src/ouroboros/evolution/loop.py:85](). |

For details, see [Drift Detection and Observability](#6.5).

**Sources:** [src/ouroboros/evolution/loop.py:53-66](), [src/ouroboros/auto/interview_driver.py:120-130]()

---

## Auto Pipeline and Domain Profiles

The `ooo auto` command [src/ouroboros/cli/commands/auto.py:106]() runs a bounded, full-quality pipeline (`AutoPipeline`) that automates the interview, seed generation, and execution handoff.

### Recovery Loop

If an evaluation fails, the pipeline can enter an `UNSTUCK_LATERAL` phase [src/ouroboros/auto/state.py:32](). It uses `build_lateral_recovery_plan` [src/ouroboros/auto/pipeline.py:48]() to select a `ThinkingPersona` [src/ouroboros/auto/state.py:167]() (e.g., hacker, architect, researcher) to provide advisory feedback, attempting to break stagnation patterns without human intervention.

For details, see [Auto Pipeline and Domain Profiles](#6.6).

**Sources:** [src/ouroboros/auto/pipeline.py:1-85](), [src/ouroboros/auto/state.py:21-55](), [src/ouroboros/cli/commands/auto.py:106-189]()

---

## Human-in-the-Loop (HITL) and Session Resume

Ouroboros supports persistent session state [src/ouroboros/auto/state.py:58](), allowing complex workflows to be paused and resumed across process restarts. The `AutoStore` [src/ouroboros/auto/state.py:62]() manages the serialization of `AutoPipelineState`, including the `hitl_state` and `hitl_resume` contracts that define how a human can intervene when the system reaches a `BLOCKED` state [src/ouroboros/auto/state.py:54]().

For details, see [Human-in-the-Loop (HITL) and Session Resume](#6.7).

**Sources:** [src/ouroboros/auto/state.py:53-110](), [src/ouroboros/auto/pipeline.py:85-104]()

---

