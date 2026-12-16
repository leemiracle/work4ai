<!-- source: DeepWiki mcp.deepwiki.com · repo HarnessRouter/harnessrouter · page 8 Verification, Benchmarks and Support Matrix · fetched 2026-11-13 -->

# Verification, Benchmarks and Support Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/benchmark-results.json](docs/benchmark-results.json)
- [docs/benchmark.md](docs/benchmark.md)
- [docs/support-matrix-notes.md](docs/support-matrix-notes.md)
- [docs/support-matrix-results.json](docs/support-matrix-results.json)
- [docs/support-matrix.md](docs/support-matrix.md)
- [gateway/tests/test_gpt_6_1_sol.py](gateway/tests/test_gpt_6_1_sol.py)
- [scripts/benchmark/README.md](scripts/benchmark/README.md)
- [scripts/benchmark/packs/__init__.py](scripts/benchmark/packs/__init__.py)
- [scripts/benchmark/packs/spreadsheetbench.py](scripts/benchmark/packs/spreadsheetbench.py)
- [scripts/benchmark/render.py](scripts/benchmark/render.py)
- [scripts/benchmark/run.py](scripts/benchmark/run.py)
- [scripts/benchmark/test_run.py](scripts/benchmark/test_run.py)
- [scripts/support-matrix/package.json](scripts/support-matrix/package.json)

</details>



This page provides a high-level overview of the empirical verification programs used to validate `harness`/`model` combinations and measure their performance within HarnessRouter. These systematic programs ensure the system functions as expected across various configurations and provide quantitative data on correctness, efficiency, and stability.

The verification efforts are divided into two main complementary categories: a **Benchmark Suite** focused on measurable performance and task correctness, and a **Support Matrix Framework** for extensive functional validation across scenarios and combinations.

---

## Benchmark Suite

The Benchmark Suite evaluates how well specific `harness` and `model` configurations perform on defined tasks. It runs public task suites with deterministic grading through HarnessRouter's own API, with each task executed in a clean session. The suite collects detailed per-run data such as resolved status, numeric reward scores, elapsed time, tool calls and failures, token usage, connection identities, and the exact model served.

The benchmark runner, implemented in `scripts/benchmark/run.py`, orchestrates these executions. It supports resumable runs by skipping already recorded task/harness/model combos and re-running only failed attempts. The runner reads task packs such as the `SpreadsheetBench` pack (`scripts/benchmark/packs/spreadsheetbench.py`), which provides 400 real spreadsheet manipulation problems along with a suite-specific grader invoking LibreOffice and the suite's own evaluation rules.

Importantly, the scoring applies five documented rules to each run's turn record:

1. **Expected Connection Rule:** The run must use the specified integration connection; else it is a finding, not a scored run.
2. **Expected Model Rule:** The served model must match the requested model according to `samemodel.py` alias rules; mismatches mark findings.
3. **No Unauthorized Lookup or Network Use:** Tool calls triggering network access or searching outside the workspace cause the run to be recorded as a finding and not scored.
4. **Token Usage on One Convention:** Token counts separate fresh input, cached input, and output tokens and never sum these together, preventing inflated usage statistics.
5. **No Judge Dependency:** Only deterministic grading packs are supported; ambiguous or subjective grading invalidates scoring.

The runs produce a rich JSON results file (`docs/benchmark-results.json`), which is rendered into human-readable markdown tables by `scripts/benchmark/render.py` (e.g. `docs/benchmark.md`), summarizing each harness-model pair's task counts, resolution rates, wall times, tool call statistics, and detailed notes on findings or failures.

This experimental framework enables objective comparison and continuous quality monitoring of harness implementations and model backends under controlled task conditions.

```mermaid
%% Diagram: Benchmark Suite Overview
graph TD
    subgraph "Benchmark Execution Flow"
        RUNNER["scripts/benchmark/run.py"]
        PACKS["Task Packs: scripts/benchmark/packs/__init__.py"]
        TASK_DEF["Task Definitions (e.g. SpreadsheetBench)"]
        API["HarnessRouter API"]
        TURN_RECORD["Turn Record Store"]
        GRADER["Pack Grader: suite evaluation.py"]
        FINDINGS["Findings & Scores"]
        RESULTS_JSON["docs/benchmark-results.json"]
        RENDERER["scripts/benchmark/render.py"]
        MD_OUTPUT["docs/benchmark.md"]
    end

    RUNNER --> PACKS
    PACKS --> TASK_DEF
    TASK_DEF --> API
    API --> TURN_RECORD
    TURN_RECORD --> GRADER
    GRADER --> FINDINGS
    FINDINGS --> RESULTS_JSON
    RESULTS_JSON --> RENDERER
    RENDERER --> MD_OUTPUT

    subgraph "Scoring Rules in run.py"
        Rule1["Rule 1: Expected Connection"]
        Rule2["Rule 2: Expected Model (samemodel.py)"]
        Rule3["Rule 3: No Unauthorized Lookup/Network Use"]
        Rule4["Rule 4: Token Usage Convention"]
        Rule5["Rule 5: No Judge (Deterministic Grading)"]
    end

    FINDINGS --> Rule1
    FINDINGS --> Rule2
    FINDINGS --> Rule3
    FINDINGS --> Rule4
    FINDINGS --> Rule5
```

Sources:
- [scripts/benchmark/run.py:1-139]()
- [scripts/benchmark/packs/__init__.py:1-27]()
- [scripts/benchmark/packs/spreadsheetbench.py:1-127]()
- [scripts/benchmark/render.py:1-128]()
- [docs/benchmark-results.json:1-255]()
- [docs/benchmark.md:1-27]()

---

## Support Matrix Framework

The Support Matrix Framework validates the functional capabilities of various `harness` and `model` combinations across a range of simulation scenarios. It systematically exercises harnesses using Playwright-driven scripted interactions against a live HarnessRouter instance, capturing behavioral correctness and feature support.

The standard scenarios tested include:

- **First Turn:** A new session initial message and response.
- **Follow-up Turn:** Continuing a session with subsequent messages.
- **Model Switch:** Switching the model mid-session and checking state continuity.
- **Artifact Generation:** Tasks that produce file outputs.
- **Recycle:** Resetting the sandbox environment and restoring session context.

These scenarios exercise the common lifecycle operations expected from a harness and backend model in daily use.

The framework's design allows dimensions like custom harness variants, plugins, plug/environment sub-runners, and aliases via the `samemodel.py` module to be integrated seamlessly. `samemodel.py` applies model naming alias rules across providers to normalize and validate served model IDs regardless of versioning or vendor-specific naming quirks.

The results are stored and rendered into a comprehensive published support matrix (`docs/support-matrix.md`) that provides a clear tabular overview of harness-model pairs and their scenario pass/fail statuses, facilitating rapid identification of supported capabilities and gaps.

This framework is primarily implemented in the `scripts/support-matrix` directory, which includes Playwright test scripts, scenario definitions, sampling rules, and rendering code.

```mermaid
%% Diagram: Support Matrix Framework Overview
graph TD
    subgraph "Support Matrix Validation"
        SM_RUNNER["scripts/support-matrix/run.py"]
        SCENARIOS["Playwright-driven Scenarios"]
        LIVE_INSTANCE["HarnessRouter Instance"]
        TURN_RECORDS["Turn Records"]
        SAMEMODEL["scripts/support-matrix/samemodel.py (alias rules)"]
        RESULTS_JSON["docs/support-matrix-results.json"]
        RENDERER["scripts/support-matrix/render.py"]
        MD_OUTPUT["docs/support-matrix.md"]
    end

    SM_RUNNER --> SCENARIOS
    SCENARIOS --> LIVE_INSTANCE
    LIVE_INSTANCE --> TURN_RECORDS
    TURN_RECORDS --> SAMEMODEL
    SAMEMODEL --> RESULTS_JSON
    RESULTS_JSON --> RENDERER
    RENDERER --> MD_OUTPUT

    subgraph "Key Scenarios Tested"
        FirstTurn["First Turn"]
        FollowUp["Follow-up Turn"]
        SwitchModel["Switch Model"]
        Artifact["Artifact Generation"]
        Recycle["Recycle Session"]
    end

    SCENARIOS --> FirstTurn
    SCENARIOS --> FollowUp
    SCENARIOS --> SwitchModel
    SCENARIOS --> Artifact
    SCENARIOS --> Recycle
```

Sources:
- [docs/support-matrix.md:1-54]()
- [docs/support-matrix-notes.md:1-50]()
- [scripts/support-matrix/samemodel.py:1-88]()

---

Together, the Benchmark Suite and the Support Matrix Framework provide a rigorous empirical basis for validating, tracking, and improving harness and model integrations in HarnessRouter. The benchmark suite quantitatively measures correctness and efficiency on public tasks, while the support matrix framework ensures functional feature compliance across diverse operational scenarios.

For deep technical details and usage instructions, see the dedicated child pages:

- [Benchmark Suite](#8.1) — Covers the benchmark runner, grading, task packs, scoring rules, and markdown rendering.
- [Support Matrix Framework](#8.2) — Details Playwright scenario tests, harness/plugin/environment sub-runners, alias rules, and published output.

This layered approach enables scalable validation and continuous improvement of the HarnessRouter ecosystem.

---

