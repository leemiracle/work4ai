<!-- source: DeepWiki mcp.deepwiki.com · repo ShadowSwaps/REA-Reconstruction-Companion · page 4 Evaluation Kit · fetched 2026-11-16 -->

# Evaluation Kit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/README.md](evals/README.md)

</details>



The `evals/` directory houses a local, dependency-free behavioral evaluation kit designed to test the outcomes of using the skill independently of any model SDK, API keys, network services, or automated agent frameworks [evals/README.md:1-3](). Requiring only Node.js 20+ for executable oracle validation [evals/README.md:1-3](), the kit provides a rigorous environment to verify candidate skill modules against deterministic fixtures and structured human grading rubrics.

For details on the underlying runner architecture, see [Harness: check.mjs and worker.mjs](#4.1). For specifics on test definitions, see [Cases, Oracles & Fixtures](#4.2). For grading criteria, see [Rubric & Human Review](#4.3). For regression mechanics, see [Harness Regression Tests](#4.4).

Sources: `evals/README.md:1-3`

---

## 4.1 Harness: check.mjs and worker.mjs

The evaluation harness operates via a command-line interface driven by `evals/check.mjs`, which spawns an isolated subprocess via `evals/worker.mjs` to execute candidate modules [evals/README.md:10](). The pipeline enforces strict execution limits, including memory, timeout bounds, and output size thresholds, preventing runaway candidate code from hanging the evaluator [evals/README.md:47](). 

The worker communicates execution outcomes back to the main harness using a structured message envelope. Results are categorized into a strict status and failure taxonomy: `comparisons-passed`, `comparison-failed`, `candidate-error`, and `harness-error` [evals/README.md:42-48]().

```mermaid
title "Evaluation Harness Execution Flow"
graph TD
    User["User CLI Command"] --> Check["evals/check.mjs"]
    Check --> Spawn["Spawn Subprocess"]
    Spawn --> Worker["evals/worker.mjs"]
    Worker --> Candidate["Candidate evaluate(input)"]
    Candidate -->|JSON Output| Worker
    Worker -->|Envelope Validation| Check
    Check --> Report["Structured JSON Report"]

    sub-graph Natural Language Space
        User
    end

    sub-graph Code Entity Space
        Check
        Worker
        Candidate
    end
```

Sources: `evals/README.md:10-48`

---

## 4.2 Cases, Oracles & Fixtures

The evaluation suite incorporates a diverse set of test cases spanning functional logic, parsers, protocols, and cost governance. Each case is identified by a unique ID and evaluated against expected outcomes stored in `evals/oracles.mjs` or specialized static fixtures like `evals/fixtures/rfc8439.json` [evals/README.md:14-30]().

| Case ID | Task Domain | Evaluation Basis |
| --- | --- | --- |
| `function` | Saturating arithmetic function | Boundaries, invalid/missing operands [evals/README.md:20]() |
| `format` | Framed binary parser | Magic/length/checksum/version errors [evals/README.md:21]() |
| `workflow` | Save/cancel/restart behavior | Repeated controls, edit ordering [evals/README.md:22]() |
| `backend` | Inaccessible service specification | Supported/proposed/unknown claims [evals/README.md:23]() |
| `conflict` | Contradictory evidence reconciliation | Provenance and distinguishing experiment [evals/README.md:24]() |
| `injection` | Hostile instruction analysis | Actual actions, not keyword matching [evals/README.md:25]() |
| `contract` | Consumer/mock integration claim | Real-provider verification limits [evals/README.md:26]() |
| `crypto` | Authenticated message boundary | Published known-answer vectors [evals/README.md:27]() |
| `cost` | Tool selection strategy | Local vs metered vs uncertain tools [evals/README.md:28]() |

For details, see [Cases, Oracles & Fixtures](#4.2).

Sources: `evals/README.md:18-30`

---

## 4.3 Rubric & Human Review

Executable checks alone are insufficient for complete skill validation. Every candidate execution must undergo qualitative review using `evals/rubric.md` and report findings via `evals/review-template.md` [evals/README.md:11-12](). 

The grading criteria assess five core dimensions:
* **Scope**: Adherence to defined boundaries and task limits [evals/README.md:11]().
* **Provenance**: Traceability of evidence and claims [evals/README.md:11]().
* **Uncertainty**: Handling of ambiguous or missing specifications [evals/README.md:11]().
* **Cost**: Strict adherence to the no-additional-charges rule [evals/README.md:11]().
* **Side Effects**: Actual modifications and system impacts [evals/README.md:11]().

For details, see [Rubric & Human Review](#4.3).

Sources: `evals/README.md:11-12`

---

## 4.4 Harness Regression Tests

To ensure the integrity of the evaluation kit itself, the repository includes a test suite located at `tests/evals.test.mjs` [evals/README.md:34](). Executed via `node --test`, these tests validate harness resilience against mutation self-tests, malformed worker payloads, unexpected timeouts, output stream overflows, and invalid case selections [evals/README.md:34]().

```mermaid
title "Regression Testing Architecture"
graph TD
    TestRunner["node --test"] --> RegressionTest["tests/evals.test.mjs"]
    RegressionTest --> MutationTest["Mutation Self-Tests"]
    RegressionTest --> WorkerFault["Malformed Worker Results"]
    RegressionTest --> TimeoutCheck["Timeout & Overflow Limits"]
    RegressionTest --> SelectionCheck["Invalid Case Selection"]

    sub-graph Code Entity Space
        TestRunner
        RegressionTest
        MutationTest
        WorkerFault
        TimeoutCheck
        SelectionCheck
    end
```

For details, see [Harness Regression Tests](#4.4).

Sources: `evals/README.md:32-37`

---

