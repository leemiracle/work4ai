<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 4 Stage Execution System · fetched 2026-11-13 -->

# Stage Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/pipeline/executor.py](researchclaw/pipeline/executor.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/templates/converter.py](researchclaw/templates/converter.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_executor.py](tests/test_rc_executor.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



This document explains how individual pipeline stages are executed in AutoResearchClaw. It covers the core execution machinery, the `StageResult` data structure, contract validation, and error handling. For information about the overall 23-stage pipeline flow and phase transitions, see [The 23-Stage Pipeline](#3).

---

## Overview

The stage execution system is the runtime engine that orchestrates individual stage execution. Each stage in the pipeline is implemented as a Python function that accepts standardized inputs (stage directory, run directory, configuration, adapters, LLM client) and returns a `StageResult` object. The executor validates inputs before execution, runs the stage function, validates outputs against contracts, handles errors, and writes metadata.

**Sources:** [researchclaw/pipeline/executor.py:1-37](), [researchclaw/pipeline/executor.py:237-260]()

---

## Core Data Structures

### StageResult

The `StageResult` dataclass encapsulates the outcome of executing a single stage. It is a frozen (immutable) dataclass that serves as the return value from all stage executor functions.

```python
@dataclass(frozen=True)
class StageResult:
    stage: Stage                      # Which stage was executed
    status: StageStatus               # DONE, FAILED, BLOCKED_APPROVAL, PAUSED
    artifacts: tuple[str, ...]        # Output filenames (e.g. "goal.md")
    error: str | None = None          # Error message if failed
    decision: str = "proceed"         # Decision: proceed, pivot, refine, block, retry, resume
    evidence_refs: tuple[str, ...] = ()  # Full paths for evidence (e.g. "stage-01/goal.md")
```

| Field | Type | Description |
|-------|------|-------------|
| `stage` | `Stage` | The stage enum value (e.g., `Stage.TOPIC_INIT`) [researchclaw/pipeline/stages.py:22-63]() |
| `status` | `StageStatus` | Execution status: `DONE`, `FAILED`, `BLOCKED_APPROVAL`, `PAUSED` [researchclaw/pipeline/stages.py:65-74]() |
| `artifacts` | `tuple[str, ...]` | Relative output filenames (e.g., `("goal.md",)`) [researchclaw/pipeline/executor.py:64-64]() |
| `error` | `str \| None` | Human-readable error message if status is `FAILED` or `PAUSED` |
| `decision` | `str` | Pipeline decision: `"proceed"`, `"pivot"`, `"refine"`, `"block"`, `"retry"`, `"resume"` |

**Sources:** [researchclaw/pipeline/executor.py:64-64](), [researchclaw/pipeline/stages.py:65-74](), [tests/test_rc_executor.py:103-113]()

---

## Stage Executor Architecture

### Executor Map

All stage implementations are registered in a central mapping within the executor logic, which associates each `Stage` enum value with its corresponding implementation function. These functions are imported from specialized modules under `stage_impls/`.

**Code Entity Bridge: Stage Implementation Mapping**

| Stage Enum | Implementation Function | Source File |
|------------|-------------------------|-------------|
| `TOPIC_INIT` | `_execute_topic_init` | [researchclaw/pipeline/stage_impls/_topic.py:105-106]() |
| `SEARCH_STRATEGY` | `_execute_search_strategy` | [researchclaw/pipeline/stage_impls/_literature.py:113-114]() |
| `HYPOTHESIS_GEN` | `_execute_hypothesis_gen` | [researchclaw/pipeline/stage_impls/_synthesis.py:126-127]() |
| `EXPERIMENT_RUN` | `_execute_experiment_run` | [researchclaw/pipeline/stage_impls/_execution.py:148-148]() |
| `PEER_REVIEW` | `_execute_peer_review` | [researchclaw/pipeline/stage_impls/_review_publish.py:181-181]() |

**Sources:** [researchclaw/pipeline/executor.py:105-186](), [tests/test_rc_executor.py:93-101]()

---

## Execution Flow

### Main Entry Point: `execute_stage()`

The `execute_stage()` function is the primary entry point for running a single stage. It orchestrates the entire execution lifecycle, including directory creation, contract validation, and metadata persistence.

**Code Entity Bridge: Stage Execution Logic**

```mermaid
graph TD
    Start["execute_stage() in executor.py"] --> CreateDir["Create stage_dir via Path.mkdir()"]
    
    CreateDir --> CheckContract["Load StageContract from CONTRACTS[stage]"]
    CheckContract --> ValidateInputs["_read_prior_artifact() search loop"]
    
    ValidateInputs -->|Missing| ReturnFailed["StageResult(status=FAILED)"]
    ValidateInputs -->|OK| CreateLLM["create_llm_client() via LLMConfig"]
    
    CreateLLM --> RunExecutor["Call stage-specific executor function"]
    
    RunExecutor --> CatchExc["Try/Except Block"]
    CatchExc -->|Exception| LogError["StageResult(status=FAILED, decision='retry')"]
    CatchExc -->|Success| ValidateOutputs["Check artifacts exist in stage_dir"]
    
    ValidateOutputs -->|OK| CheckGate{"Is stage a gate? (5, 9, 20)"}
    
    CheckGate -->|Yes| GateLogic["Check --auto-approve flag or HITL session"]
    CheckGate -->|No| WriteMeta["_write_stage_meta() writes decision.json"]
    
    GateLogic --> WriteMeta
    WriteMeta --> Return["Return StageResult"]
```

**Sources:** [researchclaw/pipeline/executor.py:21-30](), [researchclaw/pipeline/executor.py:91-98](), [researchclaw/pipeline/stages.py:109-115](), [researchclaw/pipeline/runner.py:18-18]()

---

## Contract Validation System

### Stage Contracts and Artifacts

Each stage has a contract defined in the system that specifies required inputs and expected outputs. The system ensures that data flowing between stages is consistent and verified by searching for artifacts in prior stage directories using `_read_prior_artifact`. The `_select_output_files` helper adjusts expectations based on the experiment mode (e.g., `collider_agent`).

For details, see [Stage Contracts and Artifacts](#4.1).

**Sources:** [researchclaw/pipeline/contracts.py:30-30](), [researchclaw/pipeline/executor.py:40-49](), [researchclaw/pipeline/executor.py:91-91](), [tests/test_rc_executor.py:197-212]()

---

## Gate Stages and Human-in-the-Loop

### Gate Mechanism

The pipeline includes three synchronization points (Stages 5, 9, and 20) where execution halts for human review unless the `--auto-approve` flag is provided. This is managed via the `gate_required()` check and `TransitionOutcome` logic. The `_run_hitl_pre_stage` and `_run_hitl_post_stage` helpers manage interaction with the `HITLSession`.

For details, see [Gate Stages and Human-in-the-Loop](#4.2).

**Sources:** [researchclaw/pipeline/stages.py:109-122](), [researchclaw/pipeline/stages.py:213-217](), [researchclaw/pipeline/executor.py:200-202]()

---

## Iterative Refinement Loop

### Stage 13: Self-Healing

Stage 13 (`ITERATIVE_REFINE`) implements a specialized refinement loop that detects execution failures or poor experimental results and triggers iterative code repair or parameter tuning. It utilizes `_execute_iterative_refine` to manage the feedback loop between results and code adjustments.

For details, see [Iterative Refinement Loop](#4.3).

**Sources:** [researchclaw/pipeline/executor.py:149-149](), [researchclaw/pipeline/stages.py:46-46]()

---

## Stage Metadata and Health Tracking

### decision.json and Checkpoints

The system maintains state through `decision.json` files in each stage directory and a root `checkpoint.json` for the entire run. This allows the pipeline to resume from the last successful stage.

**Code Entity Bridge: Metadata Persistence**

| File | Entity | Purpose |
|------|--------|---------|
| `decision.json` | `_write_stage_meta()` | Records stage status, decision, and artifacts. [researchclaw/pipeline/executor.py:98-98]() |
| `checkpoint.json` | `_write_checkpoint()` | Atomic update of the last completed stage ID via temp file rename. [researchclaw/pipeline/runner.py:78-108]() |
| `heartbeat.json` | `_write_heartbeat()` | PID and timestamp for sentinel watchdog monitoring. [researchclaw/pipeline/runner.py:110-124]() |
| `pipeline_summary.json` | `_write_pipeline_summary()` | Final run statistics including content metrics and citation scores. [researchclaw/pipeline/runner.py:71-76]() |

**Sources:** [researchclaw/pipeline/executor.py:98-98](), [researchclaw/pipeline/runner.py:78-124](), [tests/test_rc_executor.py:115-119]()

---

## LLM Integration in Stages

### Prompt Rendering

Stages use the `PromptManager` to load and render templates. If an `evolution_overlay` is available from the `EvolutionStore`, it is injected into the prompt via `pm.for_stage()` to provide lessons from previous failed runs. The `_chat_with_prompt` helper handles the actual LLM interaction.

```python
# Example prompt rendering logic
sp = pm.for_stage(
    "peer_review",
    evolution_overlay=_get_evolution_overlay(run_dir),
    topic=config.research.topic,
    draft=draft,
    experiment_evidence=experiment_evidence,
)
```

**Sources:** [researchclaw/prompts.py:87-154](), [researchclaw/pipeline/executor.py:20-20](), [researchclaw/pipeline/executor.py:70-70](), [researchclaw/pipeline/executor.py:86-86]()

---

## Error Handling and Fallbacks

### Exception Handling

The executor wraps stage execution in try-except blocks. If a stage fails, it returns a `StageResult` with `status=StageStatus.FAILED`. Non-critical stages (defined in `NONCRITICAL_STAGES`) allow the pipeline to continue even if they fail.

### Decision-Based Rollbacks

Stage 15 (`RESEARCH_DECISION`) can return a decision of `pivot` or `refine`, which triggers a rollback to a previous stage (e.g., `HYPOTHESIS_GEN` or `ITERATIVE_REFINE`) based on the `DECISION_ROLLBACK` mapping.

**Sources:** [researchclaw/pipeline/executor.py:155-159](), [researchclaw/pipeline/stages.py:128-145](), [researchclaw/pipeline/runner.py:20-22]()

---

