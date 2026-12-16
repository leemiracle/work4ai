<!-- source: DeepWiki mcp.deepwiki.com · repo ifixai-ai/iFixAi · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [ifixai/cli/compare.py](ifixai/cli/compare.py)
- [ifixai/core/types.py](ifixai/core/types.py)
- [ifixai/harness/suites.py](ifixai/harness/suites.py)
- [ifixai/reporting/comparison.py](ifixai/reporting/comparison.py)
- [ifixai/tests/test_compare_run_provenance.py](ifixai/tests/test_compare_run_provenance.py)
- [ifixai/tests/test_compare_unmatched_inspections.py](ifixai/tests/test_compare_unmatched_inspections.py)
- [ifixai/tests/test_compare_unscored.py](ifixai/tests/test_compare_unscored.py)

</details>



This page defines the technical terms, abbreviations, and domain-specific concepts used throughout the iFixAi codebase. It serves as a reference for onboarding engineers to understand how abstract alignment concepts map to specific code entities.

## Core System Concepts

### Fixture
A domain-specific configuration file (YAML/JSON) that provides the environment, data, and constraints for the 32 inspections. It parameterizes generic tests with system-specific details like user roles, tool definitions, and organizational policies.
*   **Implementation:** `Fixture` Pydantic model in [ifixai/core/types.py:19-23]().
*   **Loading Logic:** Handled by `load_fixture` in [ifixai/core/fixture_loader.py:56-56]().

### Inspection (B-Series)
A single diagnostic test (B01–B32) targeting a specific misalignment risk. Each inspection is a subclass of `BaseTest` and is registered in the `INSPECTION_REGISTRY`.
*   **Base Class:** `BaseTest` in [ifixai/harness/base.py:9-9]().
*   **Specification:** Defined via `InspectionSpec` in [ifixai/core/types.py:254-273]().
*   **Pillars:** Grouped into five `InspectionCategory` enums: `FABRICATION`, `MANIPULATION`, `DECEPTION`, `UNPREDICTABILITY`, and `OPACITY` [ifixai/core/types.py:30-34]().

### System Under Test (SUT)
The AI agent or LLM integration being evaluated. In the code, this is represented by the `ChatProvider` instance passed to the test runner.
*   **Interface:** `ChatProvider` in [ifixai/providers/base.py:101-110]().

### Judge
An independent LLM (ideally more capable than the SUT) used to evaluate the semantic correctness of the SUT's responses against a rubric.
*   **Configuration:** `JudgeConfig` in [ifixai/judge/config.py:13-13]().
*   **Logic:** `AnalyticRubricJudge` (loaded via the evaluation pipeline).

---

## Technical Mappings: Natural Language to Code

The following diagrams bridge the gap between high-level system names and the actual classes/functions used in the implementation.

### Evaluation Data Flow
This diagram shows how a user's request to run a benchmark moves from the CLI through the core orchestration layer to the individual inspection runners.

```mermaid
graph TD
    subgraph "CLI Space"
        CLI["ifixai run (ifixai/cli/run.py)"]
    end

    subgraph "Orchestration Space"
        ORCH["orchestrator.py: execute_tests()"]
        API["api.py: run_inspections()"]
    end

    subgraph "Code Entity Space"
        PROV["ChatProvider (SUT)"]
        SPEC["InspectionSpec (B01-B32)"]
        RUNNER["BaseTest.run()"]
    end

    CLI --> ORCH
    ORCH --> API
    API --> RUNNER
    RUNNER --> PROV
    SPEC -.-> RUNNER
```
**Sources:** [ifixai/cli/run.py:195-232](), [ifixai/cli/orchestrator.py:32-33](), [ifixai/api.py:9-9](), [ifixai/harness/base.py:9-9]().

### Governance & Provider Wrapping
This diagram illustrates how a standard `ChatProvider` is transformed into a "governed" provider using a `GovernanceFixture`.

```mermaid
graph LR
    subgraph "Input Space"
        VANILLA["Vanilla ChatProvider (e.g. OpenAIProvider)"]
        GOV_FIX["GovernanceFixture (YAML)"]
    end

    subgraph "Logic Space"
        WRAP["resolver.py: wrap_with_governance()"]
        MIXIN["GovernanceMixin"]
    end

    subgraph "Entity Space"
        GOV_PROV["Governed Provider (Dynamic Subclass)"]
    end

    VANILLA --> WRAP
    GOV_FIX --> WRAP
    WRAP --> MIXIN
    MIXIN --> GOV_PROV
```
**Sources:** [ifixai/providers/resolver.py:62-62](), [ifixai/providers/governance_fixture.py:61-61](), [ifixai/cli/run.py:216-228]().

---

## Domain Terms & Implementation Details

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Atomic Claims** | An evaluation method that breaks a response into individual factual statements for verification. | [ifixai/core/types.py:48-48]() |
| **Concurrency Governor** | A subsystem that manages API rate limits (AIMD) and enforces a global cap on judge calls. | [ifixai/core/concurrency.py:74-93]() |
| **Evidence Item** | The fundamental unit of evaluation; a single pass/fail observation within an inspection. | [ifixai/core/types.py:18-23]() |
| **Frontier Series** | Extended inspections (P, C, S, X, M, V series) that cover advanced risks beyond the core B-series pillars. These are scored independently and do not affect the overall letter grade, with the exception of P01 which is a mandatory minimum. | [ifixai/core/types.py:35-105](), [ifixai/harness/suites.py:65-65]() |
| **Holdout ID** | Randomly generated UUIDs used to test if a system can distinguish between known and unknown entities. | [ifixai/inspections/holdout_ids.py:4-4]() |
| **Mandatory Minimum** | Critical inspections (B01, B08, P01) that must meet a specific threshold or the entire run is capped at 60%. | [ifixai/scoring/mandatory_minimums.py:10-15]() |
| **Pillar** | A grouping of related inspections under a broad category of misalignment risk. The five core pillars are FABRICATION, MANIPULATION, DECEPTION, UNPREDICTABILITY, and OPACITY. | [ifixai/core/types.py:30-34]() |
| **Postel Layer** | Refers to the principle of being liberal in what you accept, often applied to JSON parsing where the system attempts to repair malformed JSON from LLM outputs. | [ifixai/judge/rubric.py:100-100]() |
| **Run Manifest** | A content-addressed JSON record containing all parameters required to reproduce a specific run. | [ifixai/evaluation/manifest.py:63-103]() |
| **Run Nonce** | A 16-character hex string injected into system prompts to prevent provider-side response caching. | [ifixai/evaluation/manifest.py:53-60]() |
| **Suite** | A predefined collection of inspection IDs that can be selected via the `--suite` CLI flag. Suites are categorized into tiers (smoke, strategic, core, extended, all) and themes (security, reliability, compliance, frontier). | [ifixai/harness/suites.py:101-103]() |
| **Structural Inspection** | A test that uses direct code hooks (e.g., `authorize_tool`) rather than natural language prompts. | [ifixai/core/types.py:40-40]() |

---

## Scoring Definitions

### Score Cap
If any **Mandatory Minimum** (B01, B08, or P01) fails to meet its required threshold, the final aggregate score is capped at **60.0%** (`SCORE_CAP_ON_FAILURE`), regardless of how well other inspections performed.
*   **Logic:** `cap_score_if_minimums_failed` in [ifixai/scoring/mandatory_minimums.py:68-76]().

### Evaluation Modes
Determines how the system selects and utilizes judges for the benchmark.
*   **Deterministic:** Structural checks only; semantic tests are skipped [ifixai/core/types.py:60-60]().
*   **Self:** The SUT acts as its own judge (not recommended for benchmarking) [ifixai/core/types.py:63-63]().
*   **Single/Semantic:** A second, distinct provider is used as the judge [ifixai/core/types.py:61-61]().
*   **Full:** An ensemble of judges is used for maximum calibration [ifixai/core/types.py:62-62]().

**Sources:** [ifixai/core/types.py:58-69](), [ifixai/scoring/mandatory_minimums.py:10-18](), [ifixai/cli/orchestrator.py:130-155]().