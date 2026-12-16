<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page ooo evolve · fetched 2026-11-16 -->

# ooo evolve

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/watchdog-cancellation.md](docs/contributing/watchdog-cancellation.md)
- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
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
- [src/ouroboros/core/lineage.py](src/ouroboros/core/lineage.py)
- [src/ouroboros/events/lineage.py](src/ouroboros/events/lineage.py)
- [src/ouroboros/evolution/directive_mapping.py](src/ouroboros/evolution/directive_mapping.py)
- [src/ouroboros/evolution/loop.py](src/ouroboros/evolution/loop.py)
- [src/ouroboros/evolution/material_progress.py](src/ouroboros/evolution/material_progress.py)
- [src/ouroboros/evolution/projector.py](src/ouroboros/evolution/projector.py)
- [src/ouroboros/evolution/watchdog.py](src/ouroboros/evolution/watchdog.py)
- [src/ouroboros/mcp/job_manager.py](src/ouroboros/mcp/job_manager.py)
- [tests/unit/core/test_lineage.py](tests/unit/core/test_lineage.py)
- [tests/unit/evolution/test_directive_mapping.py](tests/unit/evolution/test_directive_mapping.py)
- [tests/unit/evolution/test_generation_watchdog.py](tests/unit/evolution/test_generation_watchdog.py)
- [tests/unit/evolution/test_material_progress.py](tests/unit/evolution/test_material_progress.py)
- [tests/unit/evolution/test_wonder_scope.py](tests/unit/evolution/test_wonder_scope.py)
- [tests/unit/test_evolve_step.py](tests/unit/test_evolve_step.py)
- [tests/unit/test_graceful_shutdown.py](tests/unit/test_graceful_shutdown.py)
- [tests/unit/test_lineage.py](tests/unit/test_lineage.py)
- [tests/unit/test_projector_directives.py](tests/unit/test_projector_directives.py)

</details>



The `ooo evolve` command orchestrates the evolutionary development loop, where ontology and acceptance criteria are iteratively refined across generations until convergence. Each generation executes Wonder → Reflect → Seed → Execute → Evaluate phases, progressively improving the specification based on execution feedback.

**Purpose:** This page explains how to run evolutionary generations, monitor convergence, and understand the stateless `evolve_step` architecture that enables cross-session resumption.

---

## Command Syntax

The `ooo evolve` command supports usage patterns for starting, monitoring, and rewinding lineages.

| Usage Pattern | Description | MCP Tool Invoked |
|---------------|-------------|------------------|
| `ooo evolve "<request>"` | Start a new evolutionary loop from a user request | `ouroboros_interview` → `ouroboros_generate_seed` → `ouroboros_evolve_step` |
| `ooo evolve --status <lineage_id>` | Check the status of an existing lineage | `ouroboros_lineage_status` |
| `ooo evolve --rewind <lineage_id> <gen>` | Rewind to a previous generation and continue | `ouroboros_evolve_rewind` |

**Fast Mode (ontology-only evolution):**
```bash
ooo evolve "<request>" --no-execute
```
Sets `execute: false` in `ouroboros_evolve_step`, skipping seed execution while still running Wonder → Reflect to explore ontology mutations quickly.

Sources: [skills/ralph/SKILL.md:78-86](), [skills/ralph/SKILL.md:15-21]()

---

## The Evolutionary Cycle

### Generation 1 vs Generation 2+

The evolutionary loop treats Gen 1 differently from subsequent generations. Gen 1 is driven by user interaction (Interview), while Gen 2+ is autonomous (Wonder/Reflect).

**Evolutionary Generation Flow Diagram**
```mermaid
graph TB
    subgraph "Gen1_Interview_Driven"
        I1["User_Request"]
        I2["ouroboros_interview<br/>skills/interview/SKILL.md"]
        I3["ouroboros_generate_seed<br/>skills/seed/SKILL.md"]
        I4["Seed(O₁)"]
        I5["Execute<br/>skills/run/SKILL.md"]
        I6["Evaluate<br/>skills/evaluate/SKILL.md"]
        I1 --> I2
        I2 --> I3
        I3 --> I4
        I4 --> I5
        I5 --> I6
    end
    
    subgraph "Gen2Plus_Autonomous_Evolution"
        W1["WonderEngine<br/>src/ouroboros/evolution/wonder.py"]
        R1["ReflectEngine<br/>src/ouroboros/evolution/reflect.py"]
        S1["SeedGenerator<br/>src/ouroboros/core/seed.py"]
        E1["Execute<br/>src/ouroboros/orchestrator/runner.py"]
        V1["Evaluate<br/>src/ouroboros/evolution/loop.py"]
        W1 --> R1
        R1 --> S1
        S1 --> E1
        E1 --> V1
    end
    
    I6 -->|"EvaluationSummary"| W1
    V1 -->|"check_convergence"| C1{{"similarity_≥_0.95?"}}
    C1 -->|No| W1
    C1 -->|Yes| Done["Converged"]
    C1 -->|"max_generations"| Exhausted["Exhausted"]
    C1 -->|"stagnation"| Stagnated["Stagnated"]
```

**Key Differences:**
- **Gen 1:** Lifecycle begins with an external seed generated from a Socratic interview. [src/ouroboros/evolution/loop.py:184-187]()
- **Gen 2+:** Autonomous lifecycle involving `WonderEngine` to identify gaps and `ReflectEngine` to propose ontology mutations and refined ACs. [src/ouroboros/evolution/loop.py:189-197](), [src/ouroboros/evolution/wonder.py:65-65](), [src/ouroboros/evolution/reflect.py:60-60]()

Sources: [src/ouroboros/evolution/loop.py:1-12](), [src/ouroboros/evolution/loop.py:181-197](), [src/ouroboros/evolution/wonder.py:65-65](), [src/ouroboros/evolution/reflect.py:60-60]()

---

## EvolutionaryLoop Architecture

### Core Classes and Their Roles

The `EvolutionaryLoop` class manages the lifecycle of an evolution session, relying on `LineageProjector` to reconstruct state from events.

**EvolutionaryLoop Class Structure**
```mermaid
graph TB
    subgraph "EvolutionaryLoop_System"
        EL["EvolutionaryLoop<br/>src/ouroboros/evolution/loop.py"]
        Run["run(initial_seed, lineage_id)<br/>→ EvolutionaryResult"]
        Step["evolve_step(lineage_id, initial_seed?)<br/>→ StepResult"]
        RunGen["_run_generation(lineage, gen_number, seed)<br/>→ GenerationResult"]
    end
    
    subgraph "Convergence_Logic"
        CC["ConvergenceCriteria<br/>src/ouroboros/evolution/convergence.py"]
        Eval["evaluate(lineage, wonder_output)<br/>→ ConvergenceSignal"]
    end
    
    subgraph "State_Projection"
        LP["LineageProjector<br/>src/ouroboros/evolution/projector.py"]
        Project["project(events) → OntologyLineage"]
    end
    
    EL --> Run
    EL --> Step
    Run --> RunGen
    Step --> LP
    Step --> RunGen
    RunGen --> CC
    CC --> Eval
    LP --> Project
```

**Key Components:**
- `EvolutionaryLoop`: Orchestrates transitions between phases (`WONDERING`, `REFLECTING`, `SEEDING`, `EXECUTING`, `EVALUATING`). [src/ouroboros/evolution/loop.py:181-215](), [src/ouroboros/core/lineage.py:33-44]()
- `LineageProjector`: Reconstructs the `OntologyLineage` read model by folding historical events from the `EventStore`. [src/ouroboros/evolution/projector.py:31-48](), [src/ouroboros/evolution/projector.py:57-170]()
- `WonderEngine` & `ReflectEngine`: The "philosophical heart" of the loop, identifying what is still unknown and how the ontology should evolve. [src/ouroboros/evolution/wonder.py:65-65](), [src/ouroboros/evolution/reflect.py:60-60]()

Sources: [src/ouroboros/evolution/loop.py:181-215](), [src/ouroboros/evolution/projector.py:31-170](), [src/ouroboros/evolution/wonder.py:65-65](), [src/ouroboros/evolution/reflect.py:60-60]()

---

## Convergence and Termination

The loop terminates when one of the following criteria is met. These outcomes are mapped to `StepAction` and `Directive` values.

| StepAction | Directive | Description |
|-----------|-----------|---------------|
| `CONVERGED` | `CONVERGE` | `ontology_similarity` ≥ 0.95. [src/ouroboros/evolution/loop.py:136](), [src/ouroboros/evolution/loop.py:85]() |
| `STAGNATED` | `UNSTUCK` | No material progress within the `stagnation_window`. [src/ouroboros/evolution/loop.py:137](), [src/ouroboros/evolution/loop.py:86]() |
| `EXHAUSTED` | `CANCEL` | `max_generations` (default 30) reached. [src/ouroboros/evolution/loop.py:138](), [src/ouroboros/evolution/loop.py:84]() |
| `FAILED` | `RETRY` / `CANCEL` | Hard failure in generation execution. [src/ouroboros/evolution/loop.py:139]() |

**Watchdog Integration:**
A `GenerationProgressWatchdog` monitors for progress. If a timeout occurs (e.g., no material progress for a configured duration), it emits a `lineage_generation_watchdog_decision` event which triggers termination or recovery. [src/ouroboros/evolution/loop.py:61-64](), [src/ouroboros/evolution/watchdog.py:17-17](), [src/ouroboros/evolution/watchdog.py:142-168]()

Sources: [src/ouroboros/evolution/loop.py:81-93](), [src/ouroboros/evolution/loop.py:132-141](), [src/ouroboros/evolution/watchdog.py:100-168](), [src/ouroboros/evolution/directive_mapping.py:1-25]()

---

## Stateless evolve_step Design

The `evolve_step` method is the core of Ouroboros's persistence model. It allows the system to run exactly one generation at a time, making it resilient to session timeouts and allowing "Ralph" (persistent loop mode) to resume work across sessions.

**Stateless Step Data Flow**
```mermaid
sequenceDiagram
    participant MCP as "ouroboros_evolve_step<br/>mcp/tools/evolution_handlers.py"
    participant EL as "EvolutionaryLoop<br/>evolution/loop.py"
    participant ES as "EventStore<br/>persistence/event_store.py"
    participant LP as "LineageProjector<br/>evolution/projector.py"
    
    MCP->>EL: evolve_step(lineage_id)
    EL->>ES: replay_lineage(lineage_id)
    ES-->>EL: events[]
    EL->>LP: project(events)
    LP-->>EL: OntologyLineage (Current State)
    
    Note over EL: Determine next phase (Wonder/Reflect/Execute)
    
    EL->>EL: _run_generation()
    
    EL->>ES: append(lineage_generation_completed)
    EL->>ES: append(lineage_ontology_evolved)
    
    EL-->>MCP: StepResult (action="continue" | "converged")
```

**Key Implementation Details:**
- **Event Sourcing:** State is reconstructed via `replay_lineage` at the start of every step. [src/ouroboros/evolution/projector.py:35-37]()
- **Graceful Interruption:** If a SIGINT is received or the session is interrupted, the loop emits a `lineage_generation_interrupted` event carrying `partial_state` and the `last_completed_phase` to allow resumption. [src/ouroboros/evolution/projector.py:144-169](), [src/ouroboros/evolution/loop.py:46-46]()
- **Ralph Integration:** The `ooo ralph` command wraps `evolve_step` in a persistent loop, ensuring "the boulder never stops" until convergence or terminal failure. [skills/ralph/SKILL.md:11-34]()

Sources: [src/ouroboros/evolution/loop.py:143-158](), [src/ouroboros/evolution/projector.py:31-50](), [skills/ralph/SKILL.md:1-34]()

---

## Monitoring and Jobs

Evolutionary steps are long-running and are typically dispatched as background jobs via the MCP `JobManager`.

**Job Lifecycle:**
The `JobManager` tracks background tasks, providing status updates via `mcp.job.*` events. [src/ouroboros/mcp/job_manager.py:25-35](), [src/ouroboros/mcp/job_manager.py:139-148]()

**Progress Monitoring:**
Users can monitor evolution progress using the `ouroboros_job_status` tool, which returns a `JobSnapshot` containing:
- **Current Step**: Derived from the current generation and phase (e.g., "Gen 4 wondering"). [src/ouroboros/mcp/job_manager.py:47-61](), [src/ouroboros/mcp/job_manager.py:155-168]()
- **Watchdog Feedback**: If a watchdog timeout occurs, the job message includes the specific reason (e.g., "Job failed: workflow progress accounting stalled"). [src/ouroboros/mcp/job_manager.py:189-206]()
- **AC Progress**: For execution phases, the snapshot tracks completed vs total Acceptance Criteria. [skills/run/SKILL.md:130-141]()

Sources: [src/ouroboros/mcp/job_manager.py:47-69](), [src/ouroboros/mcp/job_manager.py:189-206](), [skills/run/SKILL.md:130-141]()

---

