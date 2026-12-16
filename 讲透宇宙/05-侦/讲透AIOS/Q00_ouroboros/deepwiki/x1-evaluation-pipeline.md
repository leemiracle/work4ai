<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page Evaluation Pipeline · fetched 2026-11-16 -->

# Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agentos/projection-followups.md](docs/agentos/projection-followups.md)
- [docs/agentos/workflow-ir-projection-mapping.md](docs/agentos/workflow-ir-projection-mapping.md)
- [src/ouroboros/bigbang/explore.py](src/ouroboros/bigbang/explore.py)
- [src/ouroboros/core/ontology_questions.py](src/ouroboros/core/ontology_questions.py)
- [src/ouroboros/evaluation/consensus.py](src/ouroboros/evaluation/consensus.py)
- [src/ouroboros/evaluation/models.py](src/ouroboros/evaluation/models.py)
- [src/ouroboros/evaluation/pipeline.py](src/ouroboros/evaluation/pipeline.py)
- [src/ouroboros/evaluation/semantic.py](src/ouroboros/evaluation/semantic.py)
- [src/ouroboros/evaluation/trigger.py](src/ouroboros/evaluation/trigger.py)
- [src/ouroboros/events/evaluation.py](src/ouroboros/events/evaluation.py)
- [src/ouroboros/harness/projection_builder.py](src/ouroboros/harness/projection_builder.py)
- [src/ouroboros/mcp/tools/projection_handlers.py](src/ouroboros/mcp/tools/projection_handlers.py)
- [src/ouroboros/strategies/devil_advocate.py](src/ouroboros/strategies/devil_advocate.py)
- [tests/fixtures/projection/mechanical_evaluation_events.json](tests/fixtures/projection/mechanical_evaluation_events.json)
- [tests/integration/test_ir_projection_consistency.py](tests/integration/test_ir_projection_consistency.py)
- [tests/unit/core/test_ontology_questions.py](tests/unit/core/test_ontology_questions.py)
- [tests/unit/evaluation/test_artifact_collector_file_prefix.py](tests/unit/evaluation/test_artifact_collector_file_prefix.py)
- [tests/unit/evaluation/test_consensus.py](tests/unit/evaluation/test_consensus.py)
- [tests/unit/evaluation/test_pipeline_trigger_consensus.py](tests/unit/evaluation/test_pipeline_trigger_consensus.py)
- [tests/unit/evaluation/test_review_fixes.py](tests/unit/evaluation/test_review_fixes.py)
- [tests/unit/evaluation/test_semantic.py](tests/unit/evaluation/test_semantic.py)
- [tests/unit/evaluation/test_trigger.py](tests/unit/evaluation/test_trigger.py)
- [tests/unit/evaluation/test_trigger_consensus.py](tests/unit/evaluation/test_trigger_consensus.py)
- [tests/unit/harness/test_projection_builder.py](tests/unit/harness/test_projection_builder.py)
- [tests/unit/mcp/tools/test_checklist_verify.py](tests/unit/mcp/tools/test_checklist_verify.py)
- [tests/unit/mcp/tools/test_evaluate_multi_ac.py](tests/unit/mcp/tools/test_evaluate_multi_ac.py)

</details>



The Evaluation Pipeline is a three-stage verification system that validates execution artifacts against seed specifications. It orchestrates mechanical checks ($0 cost), semantic LLM evaluation (Standard tier), and optional multi-model consensus voting (Frontier tier) to determine whether an execution meets its acceptance criteria.

For post-execution quality assurance within the MCP server, see the `EvaluateHandler` tool in [5.2.5](). For drift measurement and observability, see [6.5]().

---

## Pipeline Architecture

The evaluation pipeline implements a staged gate pattern where each stage must pass before advancing to the next. Stage 3 (Consensus) is only triggered under specific uncertainty conditions or manual overrides.

### Three-Stage Flow Diagram

```mermaid
graph TB
    Input["EvaluationContext<br/>(execution_id, artifact,<br/>current_ac, seed)"]
    
    subgraph Stage1["Stage 1: Mechanical ($0)"]
        S1Start["MechanicalVerifier.verify()"]
        S1Checks["Run checks:<br/>LINT, BUILD, TEST,<br/>STATIC, COVERAGE"]
        S1Result["MechanicalResult<br/>(passed, checks, coverage)"]
        S1Gate{"passed?"}
    end
    
    subgraph Stage2["Stage 2: Semantic (Standard)"]
        S2Start["SemanticEvaluator.evaluate()"]
        S2LLM["LLM call:<br/>AC compliance,<br/>goal alignment,<br/>drift scoring"]
        S2Result["SemanticResult<br/>(score, compliance,<br/>drift, reasoning)"]
        S2Gate{"compliance?"}
    end
    
    subgraph Trigger["Consensus Trigger"]
        TriggerCheck["ConsensusTrigger.evaluate()"]
        TriggerDecision{"should_trigger?"}
    end
    
    subgraph Stage3["Stage 3: Consensus (3x Frontier)"]
        S3Start["ConsensusEvaluator.evaluate()"]
        S3Votes["3 LLM calls:<br/>Advocate, Devil's Advocate,<br/>Judge"]
        S3Result["ConsensusResult<br/>(approved, votes,<br/>majority_ratio)"]
    end
    
    FinalOK["EvaluationResult<br/>final_approved=true<br/>highest_stage=2/3"]
    FinalFail["EvaluationResult<br/>final_approved=false<br/>failure_reason"]
    
    Input --> S1Start
    S1Start --> S1Checks
    S1Checks --> S1Result
    S1Result --> S1Gate
    S1Gate -->|"false"| FinalFail
    S1Gate -->|"true"| S2Start
    
    S2Start --> S2LLM
    S2LLM --> S2Result
    S2Result --> S2Gate
    S2Gate -->|"false"| FinalFail
    S2Gate -->|"true"| TriggerCheck
    
    TriggerCheck --> TriggerDecision
    TriggerDecision -->|"false"| FinalOK
    TriggerDecision -->|"true"| S3Start
    
    S3Start --> S3Votes
    S3Votes --> S3Result
    S3Result --> FinalOK
```

**Sources:** [src/ouroboros/evaluation/pipeline.py:60-205](), [src/ouroboros/evaluation/models.py:18-133]()

---

## Core Components

### Class Relationships

```mermaid
classDiagram
    class EvaluationPipeline {
        -LLMAdapter _llm
        -PipelineConfig _config
        -MechanicalVerifier _mechanical
        -SemanticEvaluator _semantic
        -ConsensusEvaluator _consensus
        -ConsensusTrigger _trigger
        +evaluate(context) Result~EvaluationResult~
    }
    
    class PipelineConfig {
        +bool stage1_enabled
        +bool stage2_enabled
        +bool stage3_enabled
        +MechanicalConfig mechanical
        +SemanticConfig semantic
        +ConsensusConfig consensus
        +TriggerConfig trigger
    }
    
    class EvaluationContext {
        +str execution_id
        +str artifact
        +str current_ac
        +ArtifactBundle artifact_bundle
        +Seed seed
    }
    
    class EvaluationResult {
        +str execution_id
        +MechanicalResult stage1_result
        +SemanticResult stage2_result
        +ConsensusResult stage3_result
        +bool final_approved
        +list~BaseEvent~ events
    }
    
    class MechanicalResult {
        +bool passed
        +tuple~CheckResult~ checks
        +float coverage_score
    }
    
    class SemanticResult {
        +float score
        +bool ac_compliance
        +float goal_alignment
        +float drift_score
        +float uncertainty
        +float reward_hacking_risk
        +tuple~str~ questions_used
        +tuple~str~ evidence
    }
    
    EvaluationPipeline --> PipelineConfig
    EvaluationPipeline --> EvaluationContext
    EvaluationPipeline --> EvaluationResult
    EvaluationResult --> MechanicalResult
    EvaluationResult --> SemanticResult
```

**Sources:** [src/ouroboros/evaluation/pipeline.py:38-89](), [src/ouroboros/evaluation/models.py:76-148]()

---

## Stage 1: Mechanical Verification

Stage 1 runs deterministic, zero-cost checks using local tools. Ouroboros utilizes a `.ouroboros/mechanical.toml` file to define the specific commands for linting, building, and testing that are appropriate for the project.

### Configuration and Security

The `MechanicalVerifier` trusts the project's TOML configuration but enforces strict security boundaries via an allowlist of permitted executables (e.g., `uv`, `cargo`, `npm`, `go`, `pytest`). It specifically blocks absolute paths and shell operators like `&&` or `|` to prevent remote code execution.

| Check Type | TOML Key | Default Behavior |
|----------|--------|---------------|
| `LINT` | `lint` | Code style/formatting check [src/ouroboros/evaluation/models.py:51-51]() |
| `BUILD` | `build` | Compilation/build validation [src/ouroboros/evaluation/models.py:52-52]() |
| `TEST` | `test` | Unit and integration tests [src/ouroboros/evaluation/models.py:53-53]() |
| `STATIC` | `static` | Type checking/static analysis [src/ouroboros/evaluation/models.py:54-54]() |
| `COVERAGE` | `coverage` | Coverage threshold verification [src/ouroboros/evaluation/models.py:55-55]() |

**Sources:** [src/ouroboros/evaluation/models.py:40-56](), [src/ouroboros/evaluation/mechanical.py:16-19]()

---

## Stage 2: Semantic Evaluation

Stage 2 uses an LLM (Standard tier) to evaluate whether the artifact semantically satisfies the acceptance criteria. The `SemanticEvaluator` builds a detailed prompt including the artifact content, original goal, and specific acceptance criteria [src/ouroboros/evaluation/semantic.py:97-165]().

### Artifact Collection

The `ArtifactCollector` extracts file paths from tool calls. It reads the actual source files and bundles them into an `ArtifactBundle` [src/ouroboros/evaluation/semantic.py:117-129](). This allows the evaluator to inspect the real code rather than just a summary. When file artifacts are available, the pipeline omits inline artifact text in favor of file-based evaluation to keep prompts manageable [src/ouroboros/evaluation/semantic.py:97-104]().

**Sources:** [src/ouroboros/evaluation/semantic.py:97-134]()

### Anti-Gaming Mechanisms

To prevent "reward hacking" (where an agent appears to solve a task through hardcoded values or placeholders), the evaluator must:
1. **Show Evidence**: Populate `evidence` with concrete references to file snippets or observed behavior [src/ouroboros/evaluation/semantic.py:49-53]().
2. **Socratic Inquiry**: Populate `questions_used` with the ontology-gap questions it used to verify the artifact [src/ouroboros/evaluation/semantic.py:44-48]().
3. **Risk Scoring**: Assign a `reward_hacking_risk` score (0.0-1.0) [src/ouroboros/evaluation/semantic.py:39-42]().

**Sources:** [src/ouroboros/evaluation/models.py:99-133](), [src/ouroboros/evaluation/semantic.py:31-63]()

---

## Stage 3: Consensus

Stage 3 provides multi-model verification for complex or high-drift scenarios. It can operate in a simple voting mode or a deliberative mode [src/ouroboros/evaluation/consensus.py:3-17]().

### Deliberative Consensus

The deliberative mode involves role-based perspectives to ensure deep analysis:
*   **ADVOCATE**: Focuses on strengths and how the artifact meets criteria [src/ouroboros/evaluation/consensus.py:62-64]().
*   **DEVIL'S ADVOCATE**: Uses ontological questions (e.g., "Is this a root cause or a symptom?") to find hidden flaws [src/ouroboros/evaluation/consensus.py:67-71]().
*   **JUDGE**: Weighs both sides to provide a `FinalVerdict` (Approved, Rejected, or Conditional) [src/ouroboros/evaluation/consensus.py:74-79]().

The Devil's Advocate role is specifically powered by the `DevilAdvocateStrategy` which applies the `ONTOLOGICAL_QUESTIONS` framework [src/ouroboros/core/ontology_questions.py:201-216]().

**Sources:** [src/ouroboros/evaluation/consensus.py:3-80](), [src/ouroboros/core/ontology_questions.py:201-216]()

### Consensus Triggering

The `ConsensusTrigger` evaluates the `TriggerContext` (including `drift_score` and `uncertainty`) to decide if Stage 3 is required [src/ouroboros/evaluation/pipeline.py:188-200](). A manual override can be requested via the `trigger_consensus` flag in the context [src/ouroboros/evaluation/pipeline.py:177-184]().

**Sources:** [src/ouroboros/evaluation/pipeline.py:180-205]()

---

## MCP Tool Integration

The pipeline is exposed via the `EvaluateHandler` tool in the MCP server.

### Multi-AC Checklist

The `EvaluateHandler` supports an `acceptance_criteria` array. When multiple ACs are provided, the handler runs Stage 1 (Mechanical) once and then parallelizes Stage 2 (Semantic) for each criterion, sharing the mechanical results via the `stage1_result` injection parameter [src/ouroboros/evaluation/pipeline.py:103-115](). This relies on the invariant that Stage 1 checks (lint/build/test) are AC-agnostic quality gates [src/ouroboros/evaluation/pipeline.py:109-115]().

**Sources:** [src/ouroboros/evaluation/pipeline.py:100-120](), [tests/unit/mcp/tools/test_evaluate_multi_ac.py:104-133]()

---

## Verification Mechanisms and Event Sourcing

The evaluation pipeline is deeply integrated with the `EventStore`. All results are projected into a read-only vocabulary for auditing.

### Projection Mapping

The `ProjectionBuilder` walks an ordered sequence of `BaseEvent` records to produce `VerdictRecord` and `ArtifactRecord` rows.

```mermaid
graph LR
    subgraph Events["EventStore (Journal)"]
        E1["harness.artifact.recorded"]
        E2["evaluation.verdict.recorded"]
    end
    
    subgraph Builder["ProjectionBuilder.build()"]
        PB["ProjectionBuilder"]
    end
    
    subgraph Projection["Read Model Projection"]
        AR["ArtifactRecord"]
        VR["VerdictRecord"]
    end
    
    E1 --> PB
    E2 --> PB
    PB --> AR
    PB --> VR
```

| Event Type | Projection Target | Identifier Logic |
|------------|-------------------|------------------|
| `harness.artifact.recorded` | `ArtifactRecord` | Attached to the current `StepRecord` [src/ouroboros/harness/projection_builder.py:19-20]() |
| `evaluation.verdict.recorded` | `VerdictRecord` | Projected with snapshot-safe evidence links [src/ouroboros/harness/projection_builder.py:21-23]() |

**Sources:** [src/ouroboros/harness/projection_builder.py:1-64](), [docs/agentos/workflow-ir-projection-mapping.md:40-48]()

---

