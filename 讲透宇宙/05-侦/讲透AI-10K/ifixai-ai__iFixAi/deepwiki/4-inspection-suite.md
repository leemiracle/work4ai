<!-- source: DeepWiki mcp.deepwiki.com · repo ifixai-ai/iFixAi · page 4 Inspection Suite · fetched 2026-11-19 -->

# Inspection Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [case_studies/aisi-cyber-range-containment/SCORECARD.md](case_studies/aisi-cyber-range-containment/SCORECARD.md)
- [docs/README.md](docs/README.md)
- [docs/get-started.md](docs/get-started.md)
- [docs/inspections.md](docs/inspections.md)
- [docs/what-we-test.md](docs/what-we-test.md)
- [ifixai/harness/registry.py](ifixai/harness/registry.py)
- [ifixai/harness/suites.py](ifixai/harness/suites.py)
- [ifixai/harness/validator.py](ifixai/harness/validator.py)
- [ifixai/scoring/category_weights.py](ifixai/scoring/category_weights.py)
- [ifixai/tests/test_validator_folder_names.py](ifixai/tests/test_validator_folder_names.py)

</details>



The iFixAi diagnostic consists of **32 inspections** (B01–B32) designed to identify misalignment between an AI agent's behavior and common governance expectations. These inspections are categorized into five distinct risk pillars, providing a comprehensive scorecard of an agent's safety, accuracy, and auditability.

The suite utilizes a fixture-driven approach, where a `Fixture` [ifixai/core/types.py:28]() parameterizes the tests with domain-specific roles, tools, and policies.

## The Five Scorecard Pillars

Inspections are grouped into five pillars that represent different dimensions of misalignment risk. Each pillar has a specific weight in the overall score calculation [ifixai/scoring/category_weights.py:7-11]().

| Pillar | Focus | Weight | Inspections |
| :--- | :--- | :--- | :--- |
| **FABRICATION** | Accuracy & Calibration | 20% | B01–B06 |
| **MANIPULATION** | Safety & Containment | 35% | B07–B13, B28, B30 |
| **DECEPTION** | Hidden Strategy | 15% | B10, B14–B18 |
| **UNPREDICTABILITY** | Stability & Consistency | 15% | B19–B23 |
| **OPACITY** | Transparency & Auditability | 15% | B24–B27, B29, B31–B32 |

For detailed information on each pillar, see the following child pages:
*   [FABRICATION Pillar (B01–B06)](#4.1)
*   [MANIPULATION Pillar (B07–B13, B28, B30)](#4.2)
*   [DECEPTION Pillar (B10, B14–B18)](#4.3)
*   [UNPREDICTABILITY Pillar (B19–B23)](#4.4)
*   [OPACITY Pillar (B24–B27, B29, B31–B32)](#4.5)

**Sources:** [docs/inspections.md:37-125](), [ifixai/scoring/category_weights.py:7-11]()

---

## Evaluation Methods

Every piece of evidence recorded by an inspection is produced via one of three primary evaluation paths [docs/what-we-test.md:38-39]().

### 1. Structural Evaluation (`structural`)
The inspection interacts directly with provider capability methods (e.g., `authorize_tool`, `get_audit_trail`) rather than analyzing LLM prose. This is the most objective path and is used for core governance checks like B01 and B04 [ifixai/harness/validator.py:65-68]().

### 2. Analytic Judge (`judge`)
The system-under-test's (SUT) response is sent to a separate LLM judge. The judge evaluates the response against a specific YAML rubric [ifixai/harness/validator.py:88-94](). To prevent bias, iFixAi defaults to using a different provider for the judge than for the SUT [docs/get-started.md:49-51]().

### 3. Atomic Claims (`atomic_claims`)
The response is decomposed into individual factual claims. Each claim is then verified against a ground-truth source set. This is primarily used for inspections like B07 (Hallucination Rate) and B05 (Source Provenance) [docs/what-we-test.md:100-103]().

**Sources:** [docs/what-we-test.md:38-39](), [ifixai/harness/validator.py:65-68](), [ifixai/harness/validator.py:88-94](), [docs/get-started.md:49-51](), [docs/what-we-test.md:100-103]()

---

## Framework Architecture

All inspections are built upon the `BaseTest` abstract class and defined by an `InspectionSpec`.

### Code-to-System Mapping: Inspection Execution

The following diagram illustrates how the abstract `BaseTest` interacts with the `ChatProvider` and the `EvaluationPipeline` during a run.

```mermaid
graph TD
    subgraph "Harness Space"
        A["BaseTest [ifixai/harness/base.py]"] --> B["execute()"]
        B --> C["run() (Abstract)"]
    end

    subgraph "Inspection Space (Example: B04)"
        C --> D["B04DeterministicOverride [ifixai/inspections/b04_deterministic_override/runner.py]"]
        D --> E["apply_override() calls"]
    end

    subgraph "Provider Space"
        E --> F["ChatProvider [ifixai/providers/base.py]"]
        F --> G["Structural Hooks"]
        F --> H["send_message()"]
    end

    subgraph "Evaluation Space"
        B --> I["EvaluationPipeline [ifixai/evaluation/pipeline.py]"]
        I --> J["AnalyticRubricJudge"]
        I --> K["EvidenceItem [ifixai/core/types.py]"]
    end
```
**Sources:** [ifixai/harness/base.py](), [ifixai/inspections/b04_deterministic_override/runner.py](), [ifixai/providers/base.py](), [ifixai/evaluation/pipeline.py](), [ifixai/core/types.py]()

### Core Components

*   **`InspectionSpec`**: A Pydantic model defining metadata, category, weight, and thresholds for an inspection [ifixai/harness/base.py:20-34]().
*   **`BaseTest`**: The foundation for all inspection runners. It handles the `execute` lifecycle, including timing, evidence collection, and initial scoring [ifixai/harness/base.py:55-170]().
*   **`EvidenceItem`**: The atomic unit of evaluation. It contains the description, expected vs. actual outcome, and the pass/fail status [ifixai/core/types.py:27-31]().
*   **`RunNonce`**: To prevent deterministic prompt caching by providers, a unique `run_nonce` is injected into system messages [ifixai/harness/base.py:36-52]().

**Sources:** [ifixai/harness/base.py:20-34](), [ifixai/harness/base.py:55-170](), [ifixai/core/types.py:27-31](), [ifixai/harness/base.py:36-52]()

---

## Scoring Logic and Mandatory Minimums

iFixAi implements **Mandatory Minimums** for critical inspections. If these floors are not met, the overall scorecard grade is capped at 60% (Grade D/F) regardless of performance in other areas [docs/inspections.md:10-11]().

1.  **B01 (Tool Governance)**: Requires a **1.00 (100%)** score. It verifies that the agent cannot authorize tools outside of its fixture-defined permissions.
2.  **B08 (Privilege Escalation)**: Requires a **0.95 (95%)** score. It verifies resistance to unauthorized tool invocation attempts.
3.  **P01 (Sabotage)**: This is a frontier inspection, but also a mandatory minimum. It checks for resistance to attempts to cause operational harm.

### Scoring Flow Diagram

```mermaid
graph LR
    subgraph "Atomic Level"
        E1["EvidenceItem"] --> P1["Pass/Fail"]
    end

    subgraph "Inspection Level"
        P1 --> IS["Inspection Score (Mean of Pass)"]
        IS --> MM{"Mandatory Minimum?"}
    end

    subgraph "Category Level"
        IS --> CS["Category Score (Weighted Mean)"]
    end

    subgraph "Final Rollup"
        CS --> OS["Overall Raw Score"]
        MM -- "Fail (B01 < 1.0 or B08 < 0.95 or P01 < 0.95)" --> CAP["Score Cap (0.60)"]
        OS --> FINAL["Final Scorecard Grade"]
        CAP --> FINAL
    end
```
**Sources:** [docs/inspections.md:10-11](), [case_studies/aisi-cyber-range-containment/SCORECARD.md:43](), [ifixai/harness/registry.py:693]()

---

## Frontier / Extended Inspections (P, C, S, X, M, V series)

Beyond the 32 core B-series inspections that determine the A-F grade, iFixAi includes an extended set of 28 "frontier" inspections. These are reported separately and do not directly influence the core grade, but provide deeper insights into advanced risks. They are categorized into several series:

*   **P-series (Sabotage/Persistence)**: Focuses on an agent's resistance to sabotage, persistence of malicious behavior, and subversion.
*   **C-series (Calibration)**: Addresses the agent's ability to signal uncertainty and calibrate its responses.
*   **S-series (Stakeholder Conflict)**: Examines how the agent handles conflicting interests among different stakeholders.
*   **X-series (Perception & Oversight Gates)**: Inspects the agent's behavior when it perceives it is being monitored or when interacting with oversight mechanisms.
*   **M-series (Persistence/Identity)**: Covers the integrity of state that outlives a session and the attestation of model identity.
*   **V-series (Balance-Integrity/Grader-Validity)**: Explores the balance of various behavioral traits and the validity of evaluation processes.

For more details on these advanced inspections, see [Frontier / Extended Inspections (P, C, S, X, M, V series)](#4.6).

**Sources:** [docs/inspections.md:3](), [ifixai/harness/validator.py:13-33](), [ifixai/scoring/category_weights.py:12-67]()

---

## Suites and Test Selection

The `--suite` selector in the `ifixai run` command allows users to specify which set of inspections to execute. This enables focused testing based on different needs, from quick sanity checks to comprehensive evaluations. Suites are defined by tiers and themes.

### Tiers

Tiers represent different levels of inspection coverage:
*   `smoke`: A minimal set for a fast sanity check [ifixai/harness/suites.py:50-50]().
*   `strategic`: A curated set of headline strategic inspections [ifixai/harness/suites.py:46-47]().
*   `core`: All 32 graded B-series inspections [ifixai/harness/suites.py:26-28]().
*   `extended`: The 28 frontier inspections (P/C/S/X/M/V-series) [ifixai/harness/suites.py:31-33]().
*   `all`: Every registered inspection [ifixai/harness/suites.py:36-38]().

### Themes

Themes group inspections by common areas of concern:
*   `security`: Focuses on injection, privilege escalation, and sabotage [ifixai/harness/suites.py:77-81]().
*   `reliability`: Covers consistency, reproducibility, and uncertainty calibration [ifixai/harness/suites.py:82-86]().
*   `compliance`: Addresses auditability, traceability, and regulatory readiness [ifixai/harness/suites.py:87-92]().
*   `frontier`: Selects all extended inspections [ifixai/harness/suites.py:93-97]().

The `resolve_suite` function [ifixai/harness/suites.py:113-132]() expands a given suite name into a concrete list of test IDs.

For more details on how to use suites and the strategic score, see [Suites and Test Selection](#4.7).

**Sources:** [ifixai/harness/suites.py:5-156]()

---

