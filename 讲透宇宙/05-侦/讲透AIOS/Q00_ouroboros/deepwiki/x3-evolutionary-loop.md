<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page Evolutionary Loop · fetched 2026-11-16 -->

# Evolutionary Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/watchdog-cancellation.md](docs/contributing/watchdog-cancellation.md)
- [src/ouroboros/core/lineage.py](src/ouroboros/core/lineage.py)
- [src/ouroboros/core/text.py](src/ouroboros/core/text.py)
- [src/ouroboros/events/lineage.py](src/ouroboros/events/lineage.py)
- [src/ouroboros/evolution/directive_mapping.py](src/ouroboros/evolution/directive_mapping.py)
- [src/ouroboros/evolution/loop.py](src/ouroboros/evolution/loop.py)
- [src/ouroboros/evolution/material_progress.py](src/ouroboros/evolution/material_progress.py)
- [src/ouroboros/evolution/projector.py](src/ouroboros/evolution/projector.py)
- [src/ouroboros/evolution/reflect.py](src/ouroboros/evolution/reflect.py)
- [src/ouroboros/evolution/watchdog.py](src/ouroboros/evolution/watchdog.py)
- [src/ouroboros/evolution/wonder.py](src/ouroboros/evolution/wonder.py)
- [src/ouroboros/mcp/job_manager.py](src/ouroboros/mcp/job_manager.py)
- [tests/unit/core/test_lineage.py](tests/unit/core/test_lineage.py)
- [tests/unit/evolution/test_backend_drift.py](tests/unit/evolution/test_backend_drift.py)
- [tests/unit/evolution/test_directive_mapping.py](tests/unit/evolution/test_directive_mapping.py)
- [tests/unit/evolution/test_generation_watchdog.py](tests/unit/evolution/test_generation_watchdog.py)
- [tests/unit/evolution/test_material_progress.py](tests/unit/evolution/test_material_progress.py)
- [tests/unit/evolution/test_wonder_scope.py](tests/unit/evolution/test_wonder_scope.py)
- [tests/unit/test_evolve_step.py](tests/unit/test_evolve_step.py)
- [tests/unit/test_graceful_shutdown.py](tests/unit/test_graceful_shutdown.py)
- [tests/unit/test_lineage.py](tests/unit/test_lineage.py)
- [tests/unit/test_projector_directives.py](tests/unit/test_projector_directives.py)

</details>



## Purpose and Scope

This document describes the **Evolutionary Loop** subsystem, which implements the generational refinement cycle at the heart of Ouroboros. The Evolutionary Loop orchestrates the Wonder → Reflect → Seed → Execute → Evaluate cycle that transforms user requirements into progressively refined implementations across multiple generations.

For information about the initial interview that produces the first seed, see [Interview Engine](#5.2.1). For details on execution of individual seeds, see [Orchestrator Runner](#5.2.2). For the evaluation process that assesses each generation, see [Evaluation Pipeline](#5.2.6).

**Sources:** [src/ouroboros/evolution/loop.py:1-12]()

---

## Architectural Overview

The Evolutionary Loop serves as the central orchestrator that coordinates multiple subsystems to implement a closed feedback cycle. It manages state across generations, detects convergence, and handles both continuous execution (`run()`) and stateless single-step execution (`evolve_step()`).

### Component Relationships

```mermaid
graph TB
    subgraph "Evolutionary Loop Orchestration"
        EL["EvolutionaryLoop"]
        Config["EvolutionaryLoopConfig"]
        CC["ConvergenceCriteria"]
        WD["GenerationProgressWatchdog"]
    end
    
    subgraph "Generation Phases"
        WE["WonderEngine"]
        RE["ReflectEngine"]
        SG["SeedGenerator"]
        Exec["OrchestratorRunner"]
        EP["EvaluationPipeline"]
        Val["Validator"]
    end
    
    subgraph "State Management"
        ES["EventStore"]
        LP["LineageProjector"]
        OL["OntologyLineage"]
    end
    
    subgraph "Outputs"
        WO["WonderOutput"]
        RO["ReflectOutput"]
        GR["GenerationResult"]
        ER["EvolutionaryResult"]
        SR["StepResult"]
    end
    
    EL -->|"uses"| WE
    EL -->|"uses"| RE
    EL -->|"uses"| SG
    EL -->|"uses"| Exec
    EL -->|"uses"| EP
    EL -->|"uses"| Val
    EL -->|"uses"| CC
    EL -->|"monitors with"| WD
    EL -->|"configures"| Config
    
    EL -->|"appends events"| ES
    EL -->|"replays lineage"| ES
    LP -->|"reconstructs from"| ES
    LP -->|"builds"| OL
    
    WE -->|"produces"| WO
    RE -->|"produces"| RO
    EL -->|"produces"| GR
    EL -->|"produces"| ER
    EL -->|"produces"| SR
    
    CC -->|"evaluates"| OL
    CC -->|"checks"| WO
```

**Sources:** [src/ouroboros/evolution/loop.py:181-209](), [src/ouroboros/evolution/projector.py:31-40](), [src/ouroboros/evolution/watchdog.py:53-74]()

---

## Generation Lifecycle

The Evolutionary Loop executes different phases depending on generation number. Generation 1 starts from a user-provided seed (from interview), while Generation 2+ autonomously evolve through Wonder and Reflect.

### Generation Flow by Type

```mermaid
graph TB
    subgraph "Generation 1 Flow"
        G1Start["Initial Seed<br/>from Interview"]
        G1Exec["Execute(Seed₁)<br/>OrchestratorRunner"]
        G1Eval["Evaluate(output)<br/>EvaluationPipeline"]
        G1Record["Record GenerationRecord<br/>emit events"]
        
        G1Start --> G1Exec
        G1Exec --> G1Eval
        G1Eval --> G1Record
    end
    
    subgraph "Generation N Flow (N > 1)"
        GNWonder["Wonder(Oₙ, Eₙ)<br/>WonderEngine.wonder()"]
        GNReflect["Reflect(Seedₙ, output, Eₙ, wonder)<br/>ReflectEngine.reflect()"]
        GNSeed["Generate Seed(Oₙ₊₁)<br/>SeedGenerator"]
        GNExec["Execute(Seedₙ₊₁)<br/>OrchestratorRunner"]
        GNVal["Validate(output)<br/>Validator"]
        GNEval["Evaluate(output)<br/>EvaluationPipeline"]
        GNRecord["Record GenerationRecord<br/>emit events"]
        
        GNWonder --> GNReflect
        GNReflect --> GNSeed
        GNSeed --> GNExec
        GNExec --> GNVal
        GNVal --> GNEval
        GNEval --> GNRecord
    end
    
    subgraph "Convergence Check"
        Check{"ConvergenceCriteria<br/>evaluate()"}
        Continue["action = CONTINUE"]
        Converged["action = CONVERGED"]
        Stagnated["action = STAGNATED"]
        Exhausted["action = EXHAUSTED"]
        
        G1Record --> Check
        GNRecord --> Check
        Check -->|"similarity < 0.95"| Continue
        Check -->|"similarity ≥ 0.95"| Converged
        Check -->|"stagnation detected"| Stagnated
        Check -->|"max generations"| Exhausted
    end
```

**Sources:** [src/ouroboros/evolution/loop.py:182-197](), [src/ouroboros/evolution/loop.py:132-140]()

---

## Core Components

### EvolutionaryLoop Class

The `EvolutionaryLoop` class is the main orchestrator located in [src/ouroboros/evolution/loop.py:181-209](). It manages generation execution, convergence detection, and event emission.

| Component | Type | Purpose |
|-----------|------|---------|
| `event_store` | `EventStore` | Persists generation events and enables stateless replay [src/ouroboros/persistence/event_store.py:52-146]() |
| `config` | `EvolutionaryLoopConfig` | Controls loop behavior (max generations, convergence threshold) [src/ouroboros/evolution/loop.py:81-102]() |
| `wonder_engine` | `WonderEngine` | Identifies ontological gaps for Gen 2+ [src/ouroboros/evolution/wonder.py:51-143]() |
| `reflect_engine` | `ReflectEngine` | Proposes ontology mutations for Gen 2+ [src/ouroboros/evolution/reflect.py:65-173]() |
| `seed_generator` | `Any` | Creates evolved seeds from reflect output |
| `executor` | `Any` | Executes seeds (typically `OrchestratorRunner`) |
| `evaluator` | `Any` | Evaluates execution results (typically `EvaluationPipeline`) |
| `validator` | `Any` | Reconciles parallel execution artifacts |
| `watchdog` | `GenerationProgressWatchdog` | Monitors for material progress and timeouts [src/ouroboros/evolution/watchdog.py:53-74]() |

**Sources:** [src/ouroboros/evolution/loop.py:199-209]()

### EvolutionaryLoopConfig

Configuration dataclass that controls loop termination and behavior:

```python
@dataclass
class EvolutionaryLoopConfig:
    max_generations: int = 30
    convergence_threshold: float = 0.95
    stagnation_window: int = 3
    min_generations: int = 3
    generation_timeout_seconds: int = 0
    runtime_controls: RuntimeControlsConfig = field(default_factory=_default_runtime_controls)
    enable_oscillation_detection: bool = True
    eval_gate_enabled: bool = True
    eval_min_score: float = 0.7
```

**Sources:** [src/ouroboros/evolution/loop.py:81-93]()

### Result Types

The loop produces structured result types for different execution patterns:

| Type | Purpose | Key Fields |
|------|---------|------------|
| `GenerationResult` | Single generation outcome | `generation_number`, `seed`, `execution_output`, `evaluation_summary`, `wonder_output`, `reflect_output`, `ontology_delta` [src/ouroboros/evolution/loop.py:106-119]() |
| `EvolutionaryResult` | Full loop completion | `lineage`, `total_generations`, `converged`, `final_seed`, `generation_results` [src/ouroboros/evolution/loop.py:122-129]() |
| `StepResult` | Single `evolve_step()` call | `generation_result`, `convergence_signal`, `lineage`, `action`, `next_generation` [src/ouroboros/evolution/loop.py:144-152]() |
| `StepAction` | Next action directive | `CONTINUE`, `CONVERGED`, `STAGNATED`, `EXHAUSTED`, `FAILED`, `INTERRUPTED` [src/ouroboros/evolution/loop.py:132-140]() |

**Sources:** [src/ouroboros/evolution/loop.py:106-152]()

---

## Wonder Phase: Identifying Ontological Gaps

The **Wonder Phase** examines the current ontology and evaluation results to identify what is still unknown. It asks Socratic questions about the domain rather than implementation details.

### WonderEngine Architecture

```mermaid
graph TB
    subgraph "WonderEngine Inputs"
        CO["current_ontology<br/>OntologySchema"]
        ES["evaluation_summary<br/>EvaluationSummary"]
        EO["execution_output<br/>str"]
        Lin["lineage<br/>OntologyLineage"]
    end
    
    subgraph "WonderEngine Process"
        WE["WonderEngine"]
        SP["_system_prompt<br/>Socratic questioning"]
        BP["_build_prompt<br/>Context assembly"]
        LLM["LLMAdapter.complete"]
        Parse["_parse_response<br/>JSON extraction"]
        Degrade["_degraded_output<br/>Heuristic fallback"]
    end
    
    subgraph "WonderOutput"
        Questions["questions<br/>tuple of str"]
        Tensions["ontology_tensions<br/>tuple of str"]
        Continue["should_continue<br/>bool"]
        Reason["reasoning<br/>str"]
    end
    
    CO --> BP
    ES --> BP
    EO --> BP
    Lin --> BP
    
    SP --> WE
    BP --> LLM
    LLM -->|"success"| Parse
    LLM -->|"failure"| Degrade
    Parse --> Questions
    Parse --> Tensions
    Parse --> Continue
    Parse --> Reason
    Degrade --> Questions
```

**Sources:** [src/ouroboros/evolution/wonder.py:51-66](), [src/ouroboros/evolution/wonder.py:145-192]()

### Backend Drift and Adapter Freshness

`WonderEngine` and `ReflectEngine` implement logic to handle changes in the LLM backend during execution. If `adapter_factory` is provided, the engine invokes it per call to ensure the live configuration is honored. If the backend drifts from the captured state, the adapter is rebuilt via `create_llm_adapter`.

**Sources:** [src/ouroboros/evolution/wonder.py:88-135](), [src/ouroboros/evolution/reflect.py:116-164]()

### Degraded Mode

If the LLM call fails, Wonder enters **degraded mode** with heuristic question generation based on evaluation gaps to avoid halting the loop. This emits a `lineage_wonder_degraded` event.

**Sources:** [src/ouroboros/evolution/wonder.py:57-59](), [src/ouroboros/evolution/wonder.py:185-190]()

---

## Reflect Phase: Ontological Evolution

The **Reflect Phase** examines execution results, evaluation feedback, and Wonder questions to propose specific ontology mutations and refined acceptance criteria for the next generation.

### ReflectEngine Architecture

```mermaid
graph TB
    subgraph "ReflectEngine Inputs"
        CS["current_seed<br/>Seed"]
        EO["execution_output<br/>str"]
        EV["evaluation_summary<br/>EvaluationSummary"]
        WO["wonder_output<br/>WonderOutput"]
        Lin["lineage<br/>OntologyLineage"]
    end
    
    subgraph "ReflectEngine Process"
        RE["ReflectEngine"]
        SP["_system_prompt<br/>Ontological thinking"]
        BP["_build_prompt<br/>Context assembly"]
        LLM["LLMAdapter.complete"]
        Parse["_parse_response<br/>JSON + validation"]
    end
    
    subgraph "ReflectOutput"
        RG["refined_goal<br/>str"]
        RC["refined_constraints<br/>tuple of str"]
        RAC["refined_acs<br/>tuple of str"]
        OM["ontology_mutations<br/>tuple of OntologyMutation"]
        Rsn["reasoning<br/>str"]
    end
    
    CS --> BP
    EO --> BP
    EV --> BP
    WO --> BP
    Lin --> BP
    
    SP --> RE
    BP --> LLM
    LLM --> Parse
    Parse --> RG
    Parse --> RC
    Parse --> RAC
    Parse --> OM
    Parse --> Rsn
```

**Sources:** [src/ouroboros/evolution/reflect.py:65-87](), [src/ouroboros/evolution/reflect.py:174-181]()

### OntologyMutation Structure

Each mutation specifies a precise change to the ontology schema:

```python
class OntologyMutation(BaseModel, frozen=True):
    action: MutationAction  # "add" | "modify" | "remove"
    field_name: str
    field_type: str | None = None
    description: str | None = None
    reason: str = ""
```

**Sources:** [src/ouroboros/evolution/reflect.py:40-48](), [src/ouroboros/core/lineage.py:47-52]()

---

## Directive Mapping and Control Plane

The system translates `StepAction` outcomes and `GenerationProgressWatchdog` timeouts into a unified `Directive` vocabulary for the control plane.

| `StepAction` | `Directive` | Terminal? |
|--------------|-------------|-----------|
| `CONVERGED`  | `CONVERGE`  | Yes       |
| `STAGNATED`  | `UNSTUCK`   | No        |
| `EXHAUSTED`  | `CANCEL`    | Yes       |
| `FAILED`     | `RETRY` / `CANCEL` | Budget dependent |
| `INTERRUPTED`| `CANCEL`    | Yes       |

**Sources:** [src/ouroboros/evolution/directive_mapping.py:44-98](), [src/ouroboros/evolution/directive_mapping.py:101-108]()

### Watchdog Integration

The `GenerationProgressWatchdog` monitors for absolute time limits (`safety_timeout`), inactivity (`idle_timeout`), and lack of progress (`no_material_progress_timeout`). These are mapped to `CANCEL` or `UNSTUCK` directives.

**Sources:** [src/ouroboros/evolution/directive_mapping.py:149-173](), [src/ouroboros/evolution/loop.py:166-174](), [src/ouroboros/evolution/watchdog.py:100-168]()

---

## Stateless Execution and Persistence

The Evolutionary Loop is designed for resumability through the `EventStore`.

### Lineage Projection

The `LineageProjector` reconstructs the state of an `OntologyLineage` by replaying events from the `EventStore`. It handles:
- `lineage.created`: Initializing the lineage [src/ouroboros/events/lineage.py:13-25]().
- `lineage.generation.completed`: Adding completed generation records [src/ouroboros/events/lineage.py:47-80]().
- `lineage.generation.interrupted`: Tracking partial progress for resume [src/ouroboros/events/lineage.py:116-149]().

**Sources:** [src/ouroboros/evolution/projector.py:31-172]()

### Graceful Shutdown and Resume

The loop handles `SIGINT` (Ctrl+C) by setting a `_shutdown_requested` flag. If a generation is interrupted:
1. It emits a `lineage_generation_interrupted` event [src/ouroboros/events/lineage.py:116-149]().
2. It stores the `last_completed_phase` and the `seed_json` to enable phase-level resume.
3. `LineageProjector` marks the generation phase as `INTERRUPTED` [src/ouroboros/evolution/projector.py:144-169]().

**Sources:** [src/ouroboros/evolution/loop.py:154-157](), [src/ouroboros/core/lineage.py:33-44]()

---

