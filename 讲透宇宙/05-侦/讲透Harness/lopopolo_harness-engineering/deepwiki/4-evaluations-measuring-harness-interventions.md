<!-- source: DeepWiki mcp.deepwiki.com · repo lopopolo/harness-engineering · page 4 Evaluations: Measuring Harness Interventions · fetched 2026-11-13 -->

# Evaluations: Measuring Harness Interventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/README.md](evals/README.md)
- [evals/artichoke-state-modeling.md](evals/artichoke-state-modeling.md)

</details>



This section provides an overview of the `evals/` directory and the methodology for measuring the effectiveness of harness engineering interventions. Evaluating a harness requires measuring the complete system—the model, agent, context, tools, and authority—operating within a real environment to produce accepted outcomes [evals/README.md:1-8]().

## Purpose and Scope

The goal of evaluation is to determine if a harness earns its carrying cost by enabling a worker to produce better outcomes [evals/README.md:3-4](). This page introduces the design principles for valid evaluations and presents a longitudinal case study on architectural coherence.

- **[Evaluation Design and Validity](#4.1)**: Guidelines for isolating decisions, holding comparisons steady, and grading the contract.
- **[Case Study: Artichoke State Refactor](#4.2)**: A retrospective analysis of a multi-month refactoring effort used to calibrate long-horizon reasoning.

## 4.1 Evaluation Design and Validity

A valid evaluation must start with a specific decision, such as whether a new tool makes a job possible or if a lint prevents a failure class [evals/README.md:20-30](). To ensure results are attributable to the harness intervention rather than variance in the worker or environment, evaluations must adhere to strict controls.

### Core Evaluation Principles

| Principle | Requirement |
| :--- | :--- |
| **Hold the Worker Constant** | Use the same model, agent host, and action interface for baseline and treatment [evals/README.md:42, 49-55](). |
| **Steady Comparison** | Maintain identical target revisions, external states, and budgets across runs [evals/README.md:51-53](). |
| **Truth with the Target** | Use the target repository's own tests and corpora as the source of truth; avoid shadow authorities [evals/README.md:77-87](). |
| **Grade the Contract** | Evaluate outcomes based on behavioral claims, worker-produced proof, and architectural preservation [evals/README.md:95-105](). |

### Mapping Evaluation Concepts to Code

The following diagram bridges the natural language requirements of an evaluation to the code entities and states defined in the harness.

**Evaluation Execution Flow**
```mermaid
graph TD
    subgraph "Target Repository Space"
        REVISION["git commit SHA"]
        TESTS["target/tests/"]
        LINT["target/.eslintrc.json"]
    end

    subgraph "Harness Evaluation Space"
        DECISION["evals/README.md#Start-with-the-decision"]
        BASELINE["Baseline: playbooks/improve-harness.md"]
        TREATMENT["Intervention: Context/Tool/Authority"]
        GRADER["evals/README.md#Grade-the-contract"]
    end

    DECISION --> REVISION
    REVISION --> BASELINE
    REVISION --> TREATMENT
    BASELINE --> TESTS
    TREATMENT --> TESTS
    TESTS --> GRADER
    LINT --> GRADER
```
**Sources:** [evals/README.md:20-55](), [evals/README.md:95-115](), [playbooks/improve-harness.md:1-10]()

For details, see [Evaluation Design and Validity](#4.1).

## 4.2 Case Study: Artichoke State Refactor

The `artichoke-state-modeling.md` evaluation serves as a retrospective calibration case for long-lived work [evals/README.md:126-135](). It documents the transition of the Artichoke Ruby interpreter from a restrictive `Rc<RefCell<State>>` model to a deconstructed, capability-based architecture [evals/artichoke-state-modeling.md:2-16]().

### The 50-PR Preparation Program
A key finding of this study is that a major architectural shift (the "destination") often requires a long stream of independently useful, mergeable changes to succeed [evals/artichoke-state-modeling.md:28-33](). In this case, over 50 preparatory pull requests were merged before the final state refactor could be integrated [evals/artichoke-state-modeling.md:39-43]().

**Artichoke State Refactor Timeline**
```mermaid
flowchart TD
    subgraph "Failure Space"
        PR442["PR #442: Destructure State (Failed)"]
    end

    subgraph "Preparation Space (50+ PRs)"
        PR458["PR #458: Remove Unused Backend"]
        PR497["PR #497: VFS Rearchitecture"]
        PR467["PR #467: Parser State Split"]
        PR562["PR #562: Global Variable Capabilities"]
    end

    subgraph "Integration Space"
        PR670["PR #670: State Refactor Merged"]
        PR_SYM["Rust Symbol Table Merged"]
    end

    PR442 -- "Extracted Lessons" --> PR458
    PR442 -- "Extracted Lessons" --> PR497
    PR458 --> PR467
    PR497 --> PR562
    PR467 --> PR670
    PR562 --> PR670
    PR670 --> PR_SYM
```
**Sources:** [evals/artichoke-state-modeling.md:18-24](), [evals/artichoke-state-modeling.md:48-56](), [evals/artichoke-state-modeling.md:58-79]()

### Longitudinal Measurement
This case study measures whether judgment compounds: does today's work make the eventual destination easier and safer to attain? [evals/README.md:126-128](). It provides a benchmark for "future-regret" reasoning, where an agent must choose a path that avoids architectural dead-ends.

For details, see [Case Study: Artichoke State Refactor](#4.2).

---
**Sources:**
- [evals/README.md:1-142]()
- [evals/artichoke-state-modeling.md:1-140]()

---

