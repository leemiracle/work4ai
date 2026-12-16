<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/kuna · page 8 Agent Workflows and Quality Pipelines · fetched 2026-11-16 -->

# Agent Workflows and Quality Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-decomp/src/infra/action.rs](decompiler/crates/kuna-decomp/src/infra/action.rs)
- [docs/features/decompiling-3396-byte-main/pr_body.md](docs/features/decompiling-3396-byte-main/pr_body.md)
- [docs/features/decompiling-3396-byte-main/record.json](docs/features/decompiling-3396-byte-main/record.json)
- [docs/re-needs/analysis-generated-function-name.md](docs/re-needs/analysis-generated-function-name.md)
- [docs/re-needs/argument-recovery-knobs-still.md](docs/re-needs/argument-recovery-knobs-still.md)
- [docs/re-needs/c-string-objects-become.md](docs/re-needs/c-string-objects-become.md)
- [docs/re-needs/cli-mode-read-raw.md](docs/re-needs/cli-mode-read-raw.md)
- [docs/re-needs/cold-load-xref-lookup.md](docs/re-needs/cold-load-xref-lookup.md)
- [docs/re-needs/decompiling-3396-byte-main.md](docs/re-needs/decompiling-3396-byte-main.md)
- [docs/re-needs/direct-address-keyboard-handler.md](docs/re-needs/direct-address-keyboard-handler.md)
- [docs/re-needs/disassembling-non-executable-rdata.md](docs/re-needs/disassembling-non-executable-rdata.md)
- [docs/re-needs/getprocaddress-result-discarded.md](docs/re-needs/getprocaddress-result-discarded.md)
- [docs/re-needs/index.json](docs/re-needs/index.json)
- [docs/re-needs/keyboard-callback-uses-undefined.md](docs/re-needs/keyboard-callback-uses-undefined.md)
- [docs/re-needs/mach-o-entry-function.md](docs/re-needs/mach-o-entry-function.md)
- [docs/re-needs/ppc64-localentry-splits-function.md](docs/re-needs/ppc64-localentry-splits-function.md)
- [docs/re-needs/simd-constant-string-initializer.md](docs/re-needs/simd-constant-string-initializer.md)
- [docs/re-needs/strings-json-fails-report.md](docs/re-needs/strings-json-fails-report.md)
- [docs/re-needs/xrefs-unify-pe-import.md](docs/re-needs/xrefs-unify-pe-import.md)

</details>



This page provides a high-level overview of the automated improvement loops that drive kuna development. These workflows are designed to continuously identify, diagnose, and resolve issues, ensuring the quality and performance of the decompiler. The system leverages a structured approach to issue tracking, automated pipelines for verification and testing, and regular benchmarking to measure progress.

## re-needs Issue Tracking

The `re-needs` system is kuna's structured approach to issue tracking and quality improvement. It formalizes the process of identifying symptoms, reproducing them, hypothesizing root causes, and verifying fixes. Each "need" represents a specific problem or desired improvement, documented with detailed reproduction steps and acceptance criteria. These needs are stored in a structured format, allowing for automated processing and tracking.

The core of the `re-needs` system is an index file, `docs/re-needs/index.json` [docs/re-needs/index.json:1-10](), which provides an overview of all tracked issues, categorized by status, track (e.g., `quality`, `perf`, `tooling`), and severity. Each entry in this index points to a detailed Markdown file describing the specific need. For example, the need "Decompiling the 3396-byte main function takes about 68 seconds" [docs/re-needs/decompiling-3396-byte-main.md:3-4]() is tracked as a `perf` issue with `major` severity. These detailed records include the symptom, reproduction steps (often as a JSON-formatted CLI probe), acceptance criteria, and a hypothesis about the underlying cause. The system also tracks the history of attempts to resolve the need and the decision log from the "captain" (the human overseeing the process).

Sources:
- `docs/re-needs/index.json`
- `docs/re-needs/decompiling-3396-byte-main.md`
- `docs/re-needs/cold-load-xref-lookup.md`
- `docs/re-needs/simd-constant-string-initializer.md`
- `docs/re-needs/keyboard-callback-uses-undefined.md`
- `docs/re-needs/mach-o-entry-function.md`
- `docs/re-needs/direct-address-keyboard-handler.md`
- `docs/re-needs/getprocaddress-result-discarded.md`
- `docs/re-needs/analysis-generated-function-name.md`

For details, see [re-needs Issue Tracking](#8.1).

## re-pipe and Improvement Pipeline Scripts

The `re-pipe` system orchestrates the automated improvement pipeline, moving `re-needs` through various stages of diagnosis, development, and verification. This system is driven by a set of scripts located in `scripts/repipe` and `scripts/pipeline`. These scripts embody the roles of "captain," "builder," and "tester," automating the workflow from issue identification to resolution.

The pipeline uses `probe` and `acceptance` JSON files (e.g., `docs/re-needs/decompiling-3396-byte-main.md:35-61`, `docs/re-needs/decompiling-3396-byte-main.md:67-93`) to define how to reproduce a symptom and how to verify a fix. These probes are typically CLI commands with expected outcomes, such as exit codes, stdout/stderr patterns, and performance metrics (`wall_ms`). The `re-pipe` system executes these probes, records the results, and updates the status of the associated `re-need`. The `tools/*.sh` runners are used to execute various tasks within the pipeline.

The `re-pipe` system also tracks the "touches" for each need, indicating which parts of the codebase are affected by a particular issue (e.g., `docs/re-needs/decompiling-3396-byte-main.md:17-17`). This helps in understanding the scope of a problem and prioritizing fixes. The `Action` and `Rule` framework [decompiler/crates/kuna-decomp/src/infra/action.rs:1-26]() within `kuna-decomp` is a key component that enables fine-grained control over transformations, allowing builders to implement targeted fixes that are then verified by the `re-pipe` system.

```mermaid
graph TD
    A[Issue Identification] --> B{re-needs Index};
    B -- "Open Needs" --> C[Captain Triage];
    C -- "Assign to Builder" --> D[Builder Development];
    D -- "Proposed Fix (PR)" --> E[Tester Verification];
    E -- "Acceptance Probe Pass" --> F[Need Closed];
    E -- "Acceptance Probe Fail" --> D;
    C -- "Refute Hypothesis" --> D;
    subgraph "re-needs Issue Tracking"
        B
    end
    subgraph "re-pipe and Improvement Pipeline Scripts"
        C
        D
        E
        F
    end
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Title: "re-pipe" Workflow Overview
Sources:
- `docs/re-needs/index.json`
- `docs/re-needs/decompiling-3396-byte-main.md`
- `decompiler/crates/kuna-decomp/src/infra/action.rs`

For details, see [re-pipe and Improvement Pipeline Scripts](#8.2).

## DecBench and Nightly Benchmarking

DecBench is kuna's benchmarking system, designed to continuously monitor the decompiler's performance and quality. It operates in a loop, running various campaigns to measure specific aspects like type inference, recall, and overall decompilation speed. Nightly benchmarks are executed against a curated dataset, and the results are compared against baselines to detect regressions or improvements.

The `DecBench` loop scripts orchestrate these benchmarking campaigns. For instance, performance needs like "Cold-load xref lookup takes about four seconds on a 466 KB ELF" [docs/re-needs/cold-load-xref-lookup.md:3-4]() are tracked with specific `probe` and `acceptance` criteria that include `wall_ms` expectations. The system records detailed measurements, including median execution times and statistical analysis, to provide objective evidence of changes. The `record.json` files (e.g., `docs/features/decompiling-3396-byte-main/record.json:1-109`) store the outcomes of these measurements, including profiling data, regression sweeps, and gate checks.

The benchmarking process helps in triaging documentation, identifying areas for optimization, and ensuring that new features do not negatively impact existing functionality. The system also tracks "refuted leads" and "left on the table" items, providing insights into areas that require further investigation or represent long-term campaigns rather than immediate fixes.

```mermaid
graph TD
    A[Nightly Build] --> B[DecBench Loop Scripts];
    B -- "Run Benchmarks" --> C[Execute Probes & Acceptance Tests];
    C -- "Collect Metrics (e.g., wall_ms)" --> D[Compare to Baselines];
    D -- "Detect Regressions/Improvements" --> E[Generate Triage Docs];
    E --> F[Update re-needs Status];
    subgraph "DecBench and Nightly Benchmarking"
        B
        C
        D
        E
    end
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Title: DecBench Nightly Benchmarking Workflow
Sources:
- `docs/re-needs/cold-load-xref-lookup.md`
- `docs/features/decompiling-3396-byte-main/record.json`

For details, see [DecBench and Nightly Benchmarking](#8.3).

---

