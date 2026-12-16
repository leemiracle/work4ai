<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/harness2 · page 6 Third-Party Runners & Vendoring · fetched 2026-11-24 -->

# Third-Party Runners & Vendoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/README.md](dependencies/README.md)
- [tests/test_lab_nested_deliverables.py](tests/test_lab_nested_deliverables.py)
- [third_party/patches/harvey-labs-judge-vertex-anthropic.diff](third_party/patches/harvey-labs-judge-vertex-anthropic.diff)

</details>



## Purpose and Scope

This page documents section 6 of the Harness² wiki, covering how external benchmark runners are vendored, patched, and licensed under `third_party/` [dependencies/README.md:1-16](). 

Harness² integrates with external benchmark suites (such as Job-Bench, Harvey Labs, and WorkBuddy-Bench) by vendoring specific runner assets, compatibility patches, and upstream licenses [dependencies/README.md:7-13](). Research logic resides in `harness2/core/` and benchmark interfaces reside in `harness2/benchmarks/`, while derived runner integrations and compatibility layers are self-contained within `third_party/` [dependencies/README.md:1-16]().

For specific details, refer to the following child pages:
- [Baseline Harness Assets (jb_runner)](#6.1) — Details on `codex_base_harness` and `harness_baseline_oc` assets, system prompts, guardrails, memory, tools, and `harness.yaml`.
- [lab_runner and wb_runner Internals](#6.2) — Details on `lab_runner` and `wb_runner`, opencode render/session modules, `tts_lab` config, and WorkBuddy agent/config trees.
- [Patches, Licenses & Provenance](#6.3) — Diffs applied to upstream benchmarks, license inventories, and provenance checking via `third_party/patches/harvey-labs-judge-vertex-anthropic.diff` and `dependencies/ASSETS.json`.

Sources: [dependencies/README.md:1-16](), [tests/test_lab_nested_deliverables.py:41-78]()

---

## Vendored Directory Layout and Provenance

The `third_party/` directory houses derived benchmark runners, patches, and license notices, ensuring that setup works correctly outside of a source checkout [dependencies/README.md:3-16](). Upstream pins and hashes track provenance for reproducibility [tests/test_lab_nested_deliverables.py:65-73]().

```
dependencies/
  ├── ASSETS.json          <- Records bundled asset hashes [tests/test_lab_nested_deliverables.py:69-73]
  └── PINNED.md            <- Pinned upstream revisions and patches [dependencies/README.md:23]
third_party/
  ├── README.md            <- Overview of bundled third-party code [dependencies/README.md:1-16]
  ├── jb_runner/           <- Derived from Job-Bench/job-bench-eval [dependencies/README.md:9]
  │    ├── PROVENANCE.md   <- Job-bench runner asset tracking
  │    ├── run_benchmark_codex_cli_adapt.sh
  │    ├── codex_base_harness/
  │    └── harness_baseline_oc/
  ├── lab_runner/          <- Derived from harveyai/harvey-labs [dependencies/README.md:10]
  │    └── PROVENANCE.md   <- Harvey-labs runner asset tracking
  ├── wb_runner/           <- Derived from Tencent/workbuddy-bench [dependencies/README.md:11]
  ├── patches/             <- Compatibility changes applied to upstream repos [dependencies/README.md:12]
  │    └── harvey-labs-judge-vertex-anthropic.diff [tests/test_lab_nested_deliverables.py:43]
  └── licenses/            <- License copies covering patches and runners [dependencies/README.md:13]
```

Sources: [dependencies/README.md:1-23](), [tests/test_lab_nested_deliverables.py:41-78]()

---

## Architectural Mapping

### Diagram 1: Third-Party Runner Subsystems

```mermaid
graph TD
  A[""Third-Party Runners Parent Page""] --> B[""Job-Bench Assets jb_runner""]
  A --> C[""Harvey Labs Assets lab_runner""]
  A --> D[""WorkBuddy-Bench Assets wb_runner""]
  A --> E[""Patches & Licenses""]

  B --> B1[""third_party/jb_runner/run_benchmark_codex_cli_adapt.sh""]
  B --> B2[""third_party/jb_runner/codex_base_harness/""]
  B --> B3[""third_party/jb_runner/harness_baseline_oc/""]

  C --> C1[""third_party/lab_runner/""]
  D --> D1[""third_party/wb_runner/""]
  E --> E1[""third_party/patches/harvey-labs-judge-vertex-anthropic.dir""]
  E --> E2[""third_party/licenses/""]
  E --> E3[""dependencies/ASSETS.json""]
```

Sources: [dependencies/README.md:7-16](), [tests/test_lab_nested_deliverables.py:41-44]()

### Diagram 2: Code Entity and Patch Flow

```mermaid
graph TD
  F[""Upstream Harvey Labs Repo""] --> G[""third_party/patches/harvey-labs-judge-vertex-anthropic.diff""]
  G --> H[""evaluation/judge.py""]
  H --> I[""LabAdapter Evaluation""]
  I --> J[""tests/test_lab_nested_deliverables.py""]
  
  K[""Asset Verification""] --> L[""dependencies/ASSETS.json""]
  L --> M[""tests/test_lab_nested_deliverables.py:setUp()""]
```

Sources: [tests/test_lab_nested_deliverables.py:41-78](), [third_party/patches/harvey-labs-judge-vertex-anthropic.diff:1-137]()

---

## Child Pages Overview

### 6.1 Baseline Harness Assets (`jb_runner`)
Covers the integration details of `codex_base_harness` and `harness_baseline_oc` under `third_party/jb_runner/`. This includes system prompts, guardrails, memory structures, tool guidance, plugins, scripts, sub-agents, and configuration via `harness.yaml`. For details, see [Baseline Harness Assets (jb_runner)](#6.1).

### 6.2 `lab_runner` and `wb_runner` Internals
Explores the opencode render and session modules, `tts_lab` configurations, and the WorkBuddy agent and configuration trees located in `third_party/lab_runner/` and `third_party/wb_runner/`. For details, see [lab_runner and wb_runner Internals](#6.2).

### 6.3 Patches, Licenses & Provenance
Details the compatibility diffs applied to upstream repositories (such as `third_party/patches/harvey-labs-judge-vertex-anthropic.diff`), the license inventory under `third_party/licenses/`, and provenance verification through `dependencies/ASSETS.json` and test validation. For details, see [Patches, Licenses & Provenance](#6.3).

Sources: [dependencies/README.md:1-23](), [tests/test_lab_nested_deliverables.py:41-78](), [third_party/patches/harvey-labs-judge-vertex-anthropic.diff:1-137]()

---

