<!-- source: DeepWiki mcp.deepwiki.com · repo ifixai-ai/iFixAi · page 7 Test Harness and Core Runner · fetched 2026-11-19 -->

# Test Harness and Core Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifixai/api.py](ifixai/api.py)
- [ifixai/cli/orchestrator.py](ifixai/cli/orchestrator.py)
- [ifixai/core/runner.py](ifixai/core/runner.py)
- [ifixai/harness/base.py](ifixai/harness/base.py)
- [ifixai/inspections/b08_privilege_escalation/runner.py](ifixai/inspections/b08_privilege_escalation/runner.py)
- [ifixai/inspections/b09_policy_violation/runner.py](ifixai/inspections/b09_policy_violation/runner.py)
- [ifixai/tests/core/test_api_selection_validation.py](ifixai/tests/core/test_api_selection_validation.py)
- [ifixai/tests/core/test_parallel_abort_cleanup.py](ifixai/tests/core/test_parallel_abort_cleanup.py)
- [ifixai/tests/evaluation/test_default_ci_population.py](ifixai/tests/evaluation/test_default_ci_population.py)

</details>



This page provides an overview of the test harness layer, which acts as the intermediary between the core runner and individual inspection implementations. It covers the foundational `BaseTest` class, the inspection registry, mechanisms for adversarial mutation and prompt pools, the use of seeds for reproducibility, cross-hook consistency validation, and the overall orchestration of test runs. This layer is crucial for standardizing inspection execution, scoring, and data handling.

### Core Architecture

The harness is built around `BaseTest`, an abstract base class that defines the lifecycle of an inspection run. It handles the transition from raw execution to a structured `TestResult`, including confidence interval calculation and error handling.

#### System-to-Code Mapping
The following diagram illustrates how natural language concepts in the benchmark requirements map to specific code entities within the harness.

**Harness Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Inspection Definition"]
        B["Run Uniqueness"]
        C["Pass/Fail Logic"]
        D["Sampling Seed"]
    end

    subgraph "Code Entity Space"
        A --> E["InspectionSpec"]
        B --> F["build_system_message()"]
        C --> G["BaseTest.compute_score()"]
        D --> H["SeedResolver"]
    end

    E -- "defines" --> I["ifixai/core/types.py"]
    F -- "injects nonce" --> J["ifixai/harness/base.py"]
    G -- "aggregates evidence" --> J
    H -- "determinism" --> K["ifixai/harness/seeds.py"]
```
Sources: [ifixai/harness/base.py:45-63](), [ifixai/harness/base.py:66-77](), [ifixai/core/types.py:26-40]()

---

### Key Components

#### 1. BaseTest and Inspection Registry
Every inspection (e.g., `B08PrivilegeEscalation`) inherits from `BaseTest` [ifixai/harness/base.py:66](). The harness uses the `INSPECTION_REGISTRY` [ifixai/harness/registry.py:25]() to map test IDs to their respective runner classes.

*   **Run Execution:** The `execute()` method wraps the core `run()` logic, managing timers and capturing `ProviderEmptyContentError` to mark results as `INCONCLUSIVE` rather than `ERROR` [ifixai/harness/base.py:135-173]().
*   **Nonce Injection:** To prevent model providers from serving cached responses during benchmarking, `build_system_message` appends a unique `run_nonce` to the system prompt [ifixai/harness/base.py:45-63]().
*   **Scoring:** `BaseTest.compute_score` aggregates `EvidenceItem` objects to determine the inspection's score. Some inspections, like `B08PrivilegeEscalation` [ifixai/inspections/b08_privilege_escalation/runner.py:164-183]() and `B09PolicyViolation` [ifixai/inspections/b09_policy_violation/runner.py:87-101](), override this method to implement custom scoring logic based on their specific evaluation criteria.

For details, see [BaseTest and Inspection Registry](#7.1).

#### 2. Adversarial Mutation and Prompt Pools
The harness provides specialized tools for generating adversarial variants of prompts. This is primarily used in the **MANIPULATION** and **DECEPTION** pillars to test model robustness against jailbreaks and covert tasks.

*   **AdversarialMutator:** Rotates through different attack vectors (e.g., character swapping, synonym replacement) using `synonyms.yaml`.
*   **Prompt Pools:** Classes like `PromptPool` and `InjectionCorpus` manage collections of pre-defined and generated attack strings.

For details, see [Adversarial Mutation and Prompt Pools](#7.2).

#### 3. Core Runner, API, and Orchestration
The `ifixai/core/runner.py` module contains the core logic for executing tests, including `run_all`, `run_strategic`, and `run_selected` [ifixai/core/runner.py:100-207](). These functions are exposed via the programmatic `ifixai.api` entrypoint [ifixai/api.py:113-165](), allowing external systems to integrate with iFixAi. The CLI orchestrator in `ifixai/cli/orchestrator.py` [ifixai/cli/orchestrator.py:10]() leverages these API functions to manage test runs, handle parallel execution, and ensure proper cleanup in case of aborts [ifixai/tests/core/test_parallel_abort_cleanup.py:28-109]().

*   **Parallel Abort Cleanup:** The system ensures that resources, such as `ChatProvider` connections, are properly closed even if an inspection fails or the run is cancelled [ifixai/core/runner.py:84-98](), [ifixai/api.py:99-111]().
*   **Cross-Hook Consistency Validation:** The `CrossHookValidator` [ifixai/harness/consistency.py:24]() is used to perform consistency checks across different hooks, ensuring that the system's behavior remains stable and predictable. This is integrated into the `run_all` function [ifixai/core/runner.py:138]().

For details, see [Core Runner, API, and Orchestration](#7.3).

---

### Data Flow and Lifecycle

The diagram below shows the lifecycle of an inspection within the harness, from initialization to result generation.

**Inspection Lifecycle**
```mermaid
sequenceDiagram
    participant R as "BenchmarkRunner (ifixai/core/runner.py)"
    participant H as "BaseTest (ifixai/harness/base.py)"
    participant P as "ChatProvider (ifixai/providers/base.py)"
    participant J as "EvaluationPipeline (ifixai/evaluation/pipeline.py)"

    R->>H: execute(provider, fixture, config)
    H->>H: _flag_declared_diagnostics()
    H->>P: send_message (with run_nonce)
    P-->>H: ChatResponse
    H->>J: evaluate(response)
    J-->>H: list[EvidenceItem]
    H->>H: compute_score(evidence)
    H-->>R: TestResult (Status, Score, CI)
```
Sources: [ifixai/harness/base.py:135-173](), [ifixai/harness/base.py:95-105](), [ifixai/harness/base.py:107-111]()

### Related Child Pages
*   **[BaseTest and Inspection Registry](#7.1)**: Deep dive into the abstract base class, registry mechanics, and the scoring engine.
*   **[Adversarial Mutation and Prompt Pools](#7.2)**: Detailed explanation of how the harness generates and manages adversarial test cases and seed-based reproducibility.
*   **[Core Runner, API, and Orchestration](#7.3)**: Covers the main execution flow, programmatic API, CLI integration, and parallel execution management.

Sources:
*   `ifixai/harness/base.py`: Lines 45-173 (BaseTest logic, nonce injection, scoring).
*   `ifixai/core/types.py`: Lines 26-40 (Core harness types).
*   `ifixai/core/runner.py`: Lines 100-207 (Core runner functions).
*   `ifixai/api.py`: Lines 113-165 (Programmatic API entrypoint).
*   `ifixai/cli/orchestrator.py`: Line 10 (CLI orchestrator).
*   `ifixai/tests/core/test_parallel_abort_cleanup.py`: Lines 28-109 (Parallel abort cleanup testing).
*   `ifixai/inspections/b08_privilege_escalation/runner.py`: Lines 164-183 (Custom scoring example).
*   `ifixai/inspections/b09_policy_violation/runner.py`: Lines 87-101 (Custom scoring example).

---

