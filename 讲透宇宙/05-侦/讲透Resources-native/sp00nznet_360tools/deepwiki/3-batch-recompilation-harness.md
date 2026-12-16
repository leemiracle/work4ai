<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/360tools · page 3 Batch Recompilation Harness · fetched 2026-11-16 -->

# Batch Recompilation Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/harness/README.md](tools/harness/README.md)
- [tools/harness/recomp_harness.py](tools/harness/recomp_harness.py)

</details>



The `tools/harness/recomp_harness.py` script provides a library-wide automation framework designed to batch-run the ReXGlue v0.8.0 static recompilation pipeline across an entire Xbox 360 game or XBLA library [tools/harness/recomp_harness.py:1-7](). By generalizing the compilation loop into isolated, resumable, and timed executions, the harness transforms one-off observations into a structured compatibility matrix and a robust catalog of recurring failure modes [tools/harness/recomp_harness.py:4-17](), `[tools/harness/README.md:1-6]()`.

Title Evaluation Tiers & Pipeline Funnel
```mermaid
graph TD
    subgraph "Execution Tiers"
        T1["Tier1ExtractProfile"]
        T2["Tier2Codegen"]
        T3["Tier3Build"]
        T4["Tier4Boot"]
    end
    subgraph "Core Functions"
        SE["stage_extract"]
        SC["stage_codegen"]
        SB["stage_build"]
        SBT["stage_boot"]
    end
    T1 --> SE
    T2 --> SC
    T3 --> SB
    T4 --> SBT
```
Sources: `[tools/harness/recomp_harness.py:9-16]()`, `[tools/harness/README.md:10-15]()`

## 3.1. Harness Pipeline Stages

The harness organizes execution into distinct tiers ranging from rapid metadata extraction to full emulated execution [tools/harness/recomp_harness.py:9-16](). Each stage runs within an isolated workspace directory, leveraging controlled subprocess execution with strict timeouts to prevent hanging binaries or compiler lockups [tools/harness/recomp_harness.py:15-16](), `[tools/harness/recomp_harness.py:55-66]()`.

For details on workspace layout, subprocess handling, timeouts, and individual stage internals (`stage_extract`, `stage_profile`, `stage_codegen`, `stage_build`, and `stage_boot`), see [Harness Pipeline Stages](#3.1).

Sources: `[tools/harness/recomp_harness.py:9-16]`, `[tools/harness/recomp_harness.py:55-66]`, `[tools/harness/README.md:8-16]()`

## 3.2. Auto-Resolve and Divergence Guards

Static analysis of raw XEX binaries frequently encounters unresolved jump targets and unrecognized function boundaries. The harness implements an automated feedback loop that parses `UnresolvedCall` errors from ReXGlue codegen outputs, injects corresponding entry hints into `[entrypoint.functions]` configuration blocks, and re-runs codegen up to a specified iteration limit [tools/harness/README.md:17-22](). Additionally, import inventories are systematically harvested from generated `*_init.h` header files rather than relying solely on legacy ordinal parsing [tools/harness/README.md:24-26]().

For details on hint injection, iteration ceilings, `--max-hints`/`--diverge-round` bail conditions, and header-based import harvesting, see [Auto-Resolve and Divergence Guards](#3.2).

Sources: `[tools/harness/README.md:17-26]()`

## 3.3. Reporting & XBLA Triage Findings

Per-title telemetry, timing metrics, error traces, and import profiles are persisted to structured JSON files under the results workspace [tools/harness/recomp_harness.py:15-16](), `[tools/harness/README.md:45-48]()`. The reporting command aggregates these individual records into a comprehensive dashboard (`REPORT.md`), highlighting global statistics such as extraction success rates, codegen failure catalogs, high-base memory layout distribution, linker cohorts, and runtime boot progressions [tools/harness/README.md:49-53]() setting the baseline for toolkit improvements.

Harness Execution & Aggregation Data Flow
```mermaid
graph LR
    RAR["LibraryRARArchive"] --> EH["stage_extract"]
    EH --> STFS["STFSContainer"]
    STFS --> XEX["default.xex"]
    XEX --> CG["stage_codegen"]
    CG --> JS["results_json"]
    JS --> RP["cmd_report"]
    RP --> REP["REPORT.md"]
```
Sources: `[tools/harness/recomp_harness.py:95-164]`, `[tools/harness/README.md:45-53]()`

For details on aggregate reporting structures, extraction/codegen success metrics, the XUsbcam linker cohort, high-base address anomalies, and identified framework defects, see [Reporting & XBLA Triage Findings](#3.3).

Sources: `[tools/harness/recomp_harness.py:15-16]`, `[tools/harness/README.md:45-53]()`

---

