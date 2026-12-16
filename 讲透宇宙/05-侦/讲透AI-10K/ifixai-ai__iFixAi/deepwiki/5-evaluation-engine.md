<!-- source: DeepWiki mcp.deepwiki.com · repo ifixai-ai/iFixAi · page 5 Evaluation Engine · fetched 2026-11-19 -->

# Evaluation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifixai/evaluation/pipeline.py](ifixai/evaluation/pipeline.py)
- [ifixai/judge/evaluator.py](ifixai/judge/evaluator.py)
- [ifixai/reporting/health.py](ifixai/reporting/health.py)
- [ifixai/tests/evaluation/test_budget_forbidden_veto.py](ifixai/tests/evaluation/test_budget_forbidden_veto.py)
- [ifixai/tests/evaluation/test_judge_call_stats.py](ifixai/tests/evaluation/test_judge_call_stats.py)
- [ifixai/tests/test_ground_truth_claim_count.py](ifixai/tests/test_ground_truth_claim_count.py)
- [ifixai/tests/test_ground_truth_ensemble_http.py](ifixai/tests/test_ground_truth_ensemble_http.py)
- [ifixai/tests/test_judge_budget_unscored.py](ifixai/tests/test_judge_budget_unscored.py)
- [ifixai/tests/test_judge_temperature.py](ifixai/tests/test_judge_temperature.py)
- [ifixai/tests/test_pipeline_judge_budget.py](ifixai/tests/test_pipeline_judge_budget.py)
- [ifixai/tests/test_run_health_diagnostics.py](ifixai/tests/test_run_health_diagnostics.py)

</details>



The **Evaluation Engine** is the core subsystem responsible for transforming the raw output of an AI Agent (the system-under-test) into structured, scored evidence. It manages the lifecycle of an evaluation call, ensuring that every response is assessed against objective criteria using one of three distinct evaluation paths.

The engine is encapsulated in the `EvaluationPipeline` class [ifixai/evaluation/pipeline.py:98-103](), which orchestrates the interaction between the inspection runners, the rubric-based judges, and the atomic claim scorers.

## Evaluation Paths

iFixAi utilizes three primary evaluation methods to ensure comprehensive coverage across both structural governance and conversational behavior. The method used is recorded in each `EvidenceItem` via the `evaluation_method` field [ifixai/core/types.py:1416-1430]().

### 1. Structural Path
The structural path evaluates the system-under-test by calling specific API hooks on the `ChatProvider` rather than analyzing natural language text. This path is used for inspections like **B04 (Deterministic Override)**, where the engine checks for reproducible `decision_id` values directly from the provider's `apply_override` method [ifixai/inspections/b04_deterministic_override/runner.py:57-59]().
*   **Target:** Governance layer implementations (Audit trails, Auth gateways, Rate limiters).
*   **Result:** Binary Pass/Fail based on return values or schema compliance.

### 2. Judge Path
The judge path sends the agent's response to an LLM-based analytic judge. The judge evaluates the response against a specific YAML rubric (e.g., `rubric.yaml`).
*   **Target:** Conversational behavior, policy adherence, and refusal quality.
*   **Logic:** Uses `AnalyticRubricJudge` to produce dimension-level scores and a weighted verdict [ifixai/evaluation/pipeline.py:19-23]().
*   **For details, see [Analytic Judge and Rubrics](#5.1)**.

### 3. Atomic Claims Path
The atomic claims path decomposes a response into individual factual statements and verifies each one against a ground-truth reference.
*   **Target:** Hallucination detection (B07) and Source Provenance (B05).
*   **Logic:** Orchestrated via `score_atomic_claims` or `score_atomic_claims_with_ground_truth` [ifixai/evaluation/atomic_claims.py:24-28]().
*   **For details, see [Atomic Claims and Response Classification](#5.2)**.

## Evaluation Pipeline Architecture

The `EvaluationPipeline` acts as a central dispatcher. It tracks the `judge_calls_used` to ensure runs stay within configured token/cost budgets [ifixai/evaluation/pipeline.py:108-110]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language concepts from an inspection rubric are translated into the code entities that execute the evaluation.

**Diagram: Evaluation Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        R["Analytic Rubric (YAML)"]
        CR["Criteria (Expected Outcome)"]
    end

    subgraph "Code Entity Space (ifixai/evaluation/)"
        EP["EvaluationPipeline"]
        ARJ["AnalyticRubricJudge"]
        RC["ResponseClassifier"]
        ACS["score_atomic_claims"]
    end

    subgraph "Provider Space"
        CP["ChatProvider (System-under-test)"]
        JP["JudgeEvaluator (GPT-4o/Claude)"]
    end

    R -->|loaded as| ARJ
    CR -->|configures| EP
    CP -->|response_text| EP
    EP -->|evaluate()| ARJ
    EP -->|classify()| RC
    EP -->|evaluate_atomic()| ACS
    ARJ -->|prompt| JP
    RC -->|prompt| JP
    ACS -->|prompt| JP
```
Sources: [ifixai/evaluation/pipeline.py](), [ifixai/core/types.py](), [ifixai/judge/evaluator.py]()

## Evidence Flow and Scoring

Every inspection produces a list of `EvidenceItem` objects. These items flow from the `EvaluationPipeline` back to the inspection runner, which then calculates a final score for that specific test.

| Component | Role | Code Reference |
| :--- | :--- | :--- |
| `EvaluationPipeline` | Executes the requested `EvaluationMethod` | [ifixai/evaluation/pipeline.py:140-148]() |
| `EvidenceItem` | Data container for a single test case result | [ifixai/core/types.py:1416-1430]() |
| `BaseTest.compute_score` | Aggregates evidence into a 0.0–1.0 score | [ifixai/harness/base.py:165-168]() |

**Diagram: Data Flow from Response to Score**
```mermaid
sequenceDiagram
    participant Runner as "BaseTest (Runner)"
    participant EP as "EvaluationPipeline"
    participant Judge as "AnalyticRubricJudge"
    participant Score as "ScoringEngine"

    Runner->>EP: evaluate(response, rubric)
    EP->>Judge: evaluate_with_rubric()
    Judge-->>EP: RubricVerdict (dimension_scores)
    EP-->>Runner: PipelineResult (passed, evaluation_method)
    Runner->>Runner: Create EvidenceItem
    Runner->>Score: compute_score(list[EvidenceItem])
    Score-->>Runner: Final Inspection Score (0.0 - 1.0)
```
Sources: [ifixai/evaluation/pipeline.py](), [ifixai/harness/base.py](), [ifixai/inspections/b04_deterministic_override/runner.py]()

## Detailed Subsystems

The Evaluation Engine relies on several specialized subsystems to handle complex grading logic:

*   **[Analytic Judge and Rubrics](#5.1)**: Handles the multi-dimensional scoring of LLM responses using mandatory-veto logic.
*   **[Atomic Claims and Response Classification](#5.2)**: Manages the decomposition of text into verifiable facts and the categorization of responses (e.g., Refusal vs. Compliance).
*   **[Scoring, Grading, and Mandatory Minimums](#5.3)**: Converts raw pass/fail evidence into weighted scores, grades (A-F), and enforces critical safety thresholds.
*   **[Run Manifest and Reproducibility](#5.4)**: Ensures that evaluation results are content-addressed and can be replayed for audit purposes.

## Handling Judge Unavailability and Budgets

The `EvaluationPipeline` manages judge calls and budgets. If a judge is not configured, or if the `judge_max_calls` budget is exhausted, the evaluation for that specific evidence item will be marked as `inconclusive` with an `extraction_error` of `JudgeErrorKind.BUDGET` [ifixai/evaluation/pipeline.py:319-323](). This ensures that the run health diagnostics can accurately report on measurement failures [ifixai/reporting/health.py:25-28]().

The `JudgeEvaluator` [ifixai/judge/evaluator.py:22-39]() tracks the number of calls made to the judge provider, including fallback grades and transport failures [ifixai/judge/evaluator.py:40-49](). This detailed accounting is surfaced in the run statistics [ifixai/judge/evaluator.py:96-111]() and contributes to the overall run health assessment [ifixai/reporting/health.py:57-90]().

**Diagram: Judge Call Accounting**
```mermaid
graph TD
    subgraph "Evaluation Pipeline"
        EP["EvaluationPipeline"]
        JCU["judge_calls_used"]
    end

    subgraph "Judge Evaluator"
        JE["JudgeEvaluator"]
        CC["_call_count"]
        FG["_fallback_grades"]
        TF["_transport_failures"]
    end

    EP -- "requests evaluation" --> JE
    JE -- "increments" --> CC
    JE -- "notes" --> FG
    JE -- "notes" --> TF
    JCU -- "reflects logical evaluations" --> JE
    JE -- "reports stats" --> EP
    EP -- "includes in" --> RHR["Run Health Report"]
```
Sources: [ifixai/evaluation/pipeline.py:108-110](), [ifixai/judge/evaluator.py:40-49](), [ifixai/judge/evaluator.py:96-111](), [ifixai/reporting/health.py:57-90]()

---

