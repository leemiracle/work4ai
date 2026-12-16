<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page ooo evaluate · fetched 2026-11-16 -->

# ooo evaluate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ouroboros/bigbang/explore.py](src/ouroboros/bigbang/explore.py)
- [src/ouroboros/cli/commands/uninstall.py](src/ouroboros/cli/commands/uninstall.py)
- [src/ouroboros/cli/opencode_config.py](src/ouroboros/cli/opencode_config.py)
- [src/ouroboros/core/ontology_questions.py](src/ouroboros/core/ontology_questions.py)
- [src/ouroboros/evaluation/consensus.py](src/ouroboros/evaluation/consensus.py)
- [src/ouroboros/evaluation/models.py](src/ouroboros/evaluation/models.py)
- [src/ouroboros/evaluation/pipeline.py](src/ouroboros/evaluation/pipeline.py)
- [src/ouroboros/evaluation/semantic.py](src/ouroboros/evaluation/semantic.py)
- [src/ouroboros/evaluation/trigger.py](src/ouroboros/evaluation/trigger.py)
- [src/ouroboros/events/evaluation.py](src/ouroboros/events/evaluation.py)
- [src/ouroboros/mcp/tools/evaluation_handlers.py](src/ouroboros/mcp/tools/evaluation_handlers.py)
- [src/ouroboros/opencode/plugin/ouroboros-bridge.test.ts](src/ouroboros/opencode/plugin/ouroboros-bridge.test.ts)
- [src/ouroboros/opencode/plugin/ouroboros-bridge.ts](src/ouroboros/opencode/plugin/ouroboros-bridge.ts)
- [src/ouroboros/strategies/devil_advocate.py](src/ouroboros/strategies/devil_advocate.py)
- [tests/unit/cli/test_uninstall.py](tests/unit/cli/test_uninstall.py)
- [tests/unit/core/test_ontology_questions.py](tests/unit/core/test_ontology_questions.py)
- [tests/unit/evaluation/test_artifact_collector_file_prefix.py](tests/unit/evaluation/test_artifact_collector_file_prefix.py)
- [tests/unit/evaluation/test_consensus.py](tests/unit/evaluation/test_consensus.py)
- [tests/unit/evaluation/test_pipeline_trigger_consensus.py](tests/unit/evaluation/test_pipeline_trigger_consensus.py)
- [tests/unit/evaluation/test_review_fixes.py](tests/unit/evaluation/test_review_fixes.py)
- [tests/unit/evaluation/test_semantic.py](tests/unit/evaluation/test_semantic.py)
- [tests/unit/evaluation/test_trigger.py](tests/unit/evaluation/test_trigger.py)
- [tests/unit/evaluation/test_trigger_consensus.py](tests/unit/evaluation/test_trigger_consensus.py)
- [tests/unit/mcp/tools/test_checklist_verify.py](tests/unit/mcp/tools/test_checklist_verify.py)
- [tests/unit/mcp/tools/test_evaluate_multi_ac.py](tests/unit/mcp/tools/test_evaluate_multi_ac.py)
- [tests/unit/mcp/tools/test_lateral_think_handler.py](tests/unit/mcp/tools/test_lateral_think_handler.py)

</details>



## Purpose and Scope

The `ooo evaluate` command executes a 3-stage verification pipeline to determine if an execution session's output satisfies its specification. This process bridges the gap between raw code output and validated requirements through mechanical checks, LLM-powered semantic analysis, and multi-model consensus. It is the primary gate for the Ouroboros evolutionary loop and provides the critical feedback loop for `ooo evolve` [skills/evolve/SKILL.md:1-10]() and `ooo ralph` [skills/ralph/SKILL.md:11-12]().

**Sources:** [src/ouroboros/mcp/tools/evaluation_handlers.py:1-7](), [src/ouroboros/evaluation/pipeline.py:1-9]()

---

## Usage

### CLI Interface
```bash
# Evaluate a specific session (latest artifact)
ooo evaluate <session_id>

# Evaluate a specific file artifact
ooo evaluate <session_id> path/to/file.py

# Evaluate a checklist of multiple ACs
ooo evaluate <session_id> --ac "AC-1, AC-2"
```

### MCP Tool Interface
The `ouroboros_evaluate` tool, handled by `EvaluateHandler` [src/ouroboros/mcp/tools/evaluation_handlers.py:233-240](), is the primary entry point for agentic evaluation. It supports both single-AC verification and multi-AC checklist modes.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `session_id` | string | Yes | The execution session ID to evaluate |
| `artifact` | string | Yes | The code or output text to evaluate |
| `seed_content` | string | No | YAML content of the seed (bypasses DB lookup) |
| `acceptance_criteria`| array | No | List of ACs for per-item checklist evaluation |
| `trigger_consensus` | boolean| No | Force Stage 3 multi-model deliberation |

**Sources:** [src/ouroboros/mcp/tools/evaluation_handlers.py:245-280](), [tests/unit/mcp/tools/test_evaluate_multi_ac.py:78-88]()

---

## 3-Stage Evaluation Pipeline

The pipeline implements a progressive "fail-fast" strategy managed by the `EvaluationPipeline` [src/ouroboros/evaluation/pipeline.py:60-69](). Each stage must pass for the next to trigger, unless overridden by consensus triggers.

### Pipeline Data Flow

```mermaid
graph TD
    subgraph "InputSpace"
        S["Seed (YAML)"]
        A["Artifact (Files/Text)"]
        Ctx["EvaluationContext"]
    end

    subgraph "Stage1:Mechanical"
        MV["MechanicalVerifier"]
        LC["CheckType.LINT"]
        TC["CheckType.TEST"]
        BC["CheckType.BUILD"]
    end

    subgraph "Stage2:Semantic"
        SE["SemanticEvaluator"]
        LLM["Standard Tier LLM"]
        AC["AC Compliance"]
        DM["Drift Measurement"]
    end

    subgraph "Stage3:Consensus"
        CE["ConsensusEvaluator"]
        Judge["VoterRole.JUDGE"]
        Devil["VoterRole.DEVIL"]
        Adv["VoterRole.ADVOCATE"]
    end

    S & A --> Ctx
    Ctx --> MV
    MV -->|All Pass| SE
    SE -->|Uncertainty > Threshold| CE
    CE --> Result["EvaluationResult"]

    style Result stroke-width:4px
```
**Sources:** [src/ouroboros/evaluation/models.py:1-17](), [src/ouroboros/evaluation/pipeline.py:125-185]()

---

## Stage 1: Mechanical Verification

Deterministic verification using local environment tools via the `MechanicalVerifier` [src/ouroboros/evaluation/mechanical.py:18-20](). This stage validates that the code is syntactically correct and functional before attempting expensive semantic reasoning.

*   **LINT**: Checks style and syntax (e.g., `ruff`) [src/ouroboros/evaluation/models.py:51]().
*   **BUILD**: Verifies the artifact compiles or assembles [src/ouroboros/evaluation/models.py:52]().
*   **TEST**: Executes unit and integration tests [src/ouroboros/evaluation/models.py:53]().
*   **COVERAGE**: Measures test coverage against requirements [src/ouroboros/evaluation/models.py:55]().

**Sources:** [src/ouroboros/evaluation/models.py:40-55](), [src/ouroboros/evaluation/pipeline.py:129-164]()

---

## Stage 2: Semantic Evaluation

Uses a `Standard` tier LLM (defined via `get_semantic_model()` [src/ouroboros/evaluation/semantic.py:28]()) to verify if the artifact solves the "intent" of the requirement. The `SemanticEvaluator` [src/ouroboros/evaluation/semantic.py:214-220]() orchestrates this stage.

### Anti-Gaming & Transparency
To prevent "reward hacking" (where an AI produces code that *looks* like it passes but is hardcoded or placeholder), the `SemanticEvaluator` prompt [src/ouroboros/evaluation/semantic.py:152-165]() requires:
1.  **Anti-Gaming Verification**: Checking for hardcoded outputs or test-only branches [src/ouroboros/evaluation/semantic.py:153-158]().
2.  **Socratic Questions**: Populating `questions_used` with verification questions asked during audit [src/ouroboros/evaluation/models.py:116-119]().
3.  **Evidence**: Citing concrete file snippets or observed behavior in the `evidence` field [src/ouroboros/evaluation/models.py:120-122]().

**Sources:** [src/ouroboros/evaluation/semantic.py:31-63](), [src/ouroboros/evaluation/models.py:99-133]()

---

## Stage 3: Multi-Model Consensus

Triggered when Stage 2 uncertainty is high or when `trigger_consensus` is requested [src/ouroboros/evaluation/pipeline.py:187-200](). It supports two modes: `ConsensusEvaluator` (simple voting) and `DeliberativeConsensus` (role-based courtroom model) [src/ouroboros/evaluation/consensus.py:1-18]().

### Deliberation Roles
| Role | Code Entity | Responsibility |
|------|-------------|----------------|
| **ADVOCATE** | `VoterRole.ADVOCATE` | Argues in favor, focuses on strengths and AC compliance [src/ouroboros/evaluation/consensus.py:60-64](). |
| **DEVIL** | `VoterRole.DEVIL` | Critical perspective using ontological gap questions [src/ouroboros/evaluation/consensus.py:67-71](). |
| **JUDGE** | `VoterRole.JUDGE` | Neutral objective evaluator issuing the `FinalVerdict` [src/ouroboros/evaluation/consensus.py:74-79](). |

### Ontological Analysis in Consensus
The `DEVIL` advocate role leverages the `Shared Ontological Question Framework` [src/ouroboros/core/ontology_questions.py:1-21](). It applies questions like `ROOT_CAUSE` ("Is this a symptom?") and `ESSENCE` ("What IS this, really?") to probe the fundamental nature of the solution [src/ouroboros/core/ontology_questions.py:70-81]().

**Sources:** [src/ouroboros/evaluation/models.py:26-38](), [src/ouroboros/evaluation/consensus.py:58-80](), [src/ouroboros/core/ontology_questions.py:201-216]()

---

## Drift Measurement

Drift represents the semantic distance between the current implementation and the original `Seed` specification. The `MeasureDriftHandler` [src/ouroboros/mcp/tools/evaluation_handlers.py:70-76]() calculates this using `DriftMeasurement` [src/ouroboros/mcp/tools/evaluation_handlers.py:195]():

*   **Goal Drift (50%)**: Deviation from primary objective.
*   **Constraint Drift (30%)**: Violations of hard constraints.
*   **Ontology Drift (20%)**: Mismatch in defined concepts and fields.

If drift exceeds `DRIFT_THRESHOLD` [src/ouroboros/mcp/tools/evaluation_handlers.py:41](), the system identifies it as a failure requiring lateral thinking or refinement.

**Sources:** [src/ouroboros/mcp/tools/evaluation_handlers.py:83-90](), [src/ouroboros/mcp/tools/evaluation_handlers.py:193-210]()

---

## Implementation Details

### Mapping Code Entities to Pipeline Stages

```mermaid
graph LR
    subgraph "Stage_Logic"
        H1["EvaluateHandler"]
        P1["EvaluationPipeline"]
    end

    subgraph "Stage_Execution"
        MV["MechanicalVerifier"]
        SE["SemanticEvaluator"]
        CE["ConsensusEvaluator"]
    end

    subgraph "Data_Models"
        MR["MechanicalResult"]
        SR["SemanticResult"]
        CR["ConsensusResult"]
    end

    H1 --> P1
    P1 --> MV
    P1 --> SE
    P1 --> CE

    MV -.-> MR
    SE -.-> SR
    CE -.-> CR
```
**Sources:** [src/ouroboros/evaluation/pipeline.py:86-89](), [src/ouroboros/evaluation/models.py:1-17]()

### Checklist Evaluation (Multi-AC)
If `acceptance_criteria` is provided as an array to `EvaluateHandler`, the system enters a per-AC checklist path. It runs Stage 1 (Mechanical) once as it is AC-agnostic, then executes parallel Stage 2 (Semantic) evaluations for each criterion [src/ouroboros/evaluation/pipeline.py:109-121](). This is managed by `_handle_multi_ac` in the handler [src/ouroboros/mcp/tools/evaluation_handlers.py:255-265]().

**Sources:** [src/ouroboros/mcp/tools/evaluation_handlers.py:255-265](), [tests/unit/mcp/tools/test_evaluate_multi_ac.py:104-132]()

### Lateral Thinking (The "Unstuck" Loop)
When evaluation fails or progress stagnates, the `LateralThinkHandler` [src/ouroboros/mcp/tools/evaluation_handlers.py:440-445]() can be invoked to generate alternative approaches using personas like `hacker`, `contrarian`, or `researcher`. In OpenCode plugin mode, this tool uses `should_dispatch_via_plugin` [src/ouroboros/mcp/tools/evaluation_handlers.py:30]() to emit a `_subagents` envelope for parallel execution [tests/unit/mcp/tools/test_lateral_think_handler.py:23-48](). The `ouroboros-bridge.ts` plugin parses these envelopes to spawn sub-processes [src/ouroboros/opencode/plugin/ouroboros-bridge.ts:193-202]().

**Sources:** [src/ouroboros/mcp/tools/evaluation_handlers.py:447-465](), [tests/unit/mcp/tools/test_lateral_think_handler.py:127-145](), [src/ouroboros/opencode/plugin/ouroboros-bridge.ts:193-202]()

---

