<!-- source: DeepWiki mcp.deepwiki.com · repo aicodeking/leanrea · page 4 Results and Analysis · fetched 2026-11-16 -->

# Results and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/BENCHMARK.md](bench/BENCHMARK.md)

</details>



## Purpose and Scope
This page provides a high-level overview of the measured outcomes comparing `leanrea` against the REA MCP tool server (`rea`) and a baseline with no auxiliary tools or skills (`none`). The evaluation is driven by the benchmark harness in `bench/` [bench/BENCHMARK.md:1-3]. 

For comprehensive schema details of individual run records, see [Results Data Format](#4.1). For detailed aggregate comparisons, context overhead tables, and tool-level microbenchmarks, see [Findings and Tool-Level Microbenchmarks](#4.2).

```mermaid
graph TD
    BenchmarkExecution["Benchmark Execution"] --> NoneArm["Baseline Arm: none"]
    BenchmarkExecution --> LeanreaArm["Leanrea Arm: leanrea"]
    BenchmarkExecution --> ReaArm["REA Arm: rea"]
    NoneArm --> ClaudeCLI["claude -p headless"]
    LeanreaArm --> LeanSkill["SKILL.md /leanrea"]
    ReaArm --> ReaMCP["rea --mcp (207 tools)"]
```
*Sources: [bench/BENCHMARK.md:1-9]*

---

## Benchmark Overview and Headline Results
The benchmark harness evaluates all three arms across four distinct reverse-engineering tasks (`electron`, `native`, `go`, and `deep`) with 3 repetitions per arm per task [bench/BENCHMARK.md:10-15]. Across 12 runs per arm, `leanrea` achieves significant efficiency gains over the heavy REA MCP setup while maintaining equivalent accuracy [bench/BENCHMARK.md:33-40].

Compared to REA MCP, `leanrea` delivers:
- 38% less wall time (388s vs 627s total).
- 35% lower cost ($2.17 vs $3.36 total).
- 56% fewer agent turns (55 vs 124 total).
- 60% fewer tokens (2.40M vs 5.93M total).
- Identical correctness (74/75 vs 75/75 score) [bench/BENCHMARK.md:37-39, 43-48].

```mermaid
graph TD
    TaskOperation["Task Operations"] --> GoTask["Go Task: go version -m"]
    TaskOperation --> NativeTask["Native Task: otool/nm"]
    TaskOperation --> ElectronTask["Electron Task: asar + rg -uu"]
    GoTask --> CodeGo["BinaryTarget: gh"]
    NativeTask --> CodeNative["BinaryTarget: mac_utils.node"]
    ElectronTask --> CodeElectronicon["ArchiveTarget: Notion app.asar"]
```
*Sources: [bench/BENCHMARK.md:11-14, 67-74]*

---

## Results Data Format
Raw execution telemetry from every benchmark repetition is logged into structured JSONL files. Each record captures performance indicators including wall clock time, turn counts, financial cost, token usage metrics, final task score, missing answer keys, and invoked tools [bench/BENCHMARK.md:3, 79].

For a complete breakdown of the JSONL schema, field definitions, and record parsing logic, see [Results Data Format](#4.1).

*Sources: [bench/BENCHMARK.md:3, 79]*

---

## Findings and Tool-Level Microbenchmarks
Microbenchmarks reveal that loading heavy MCP tool suites introduces substantial token overhead and context bloat. While deferred tool search mitigates some costs, native CLI invocation patterns consistently outperform MCP tool wrappers in speed and token economy. Furthermore, complex MCP tools frequently encounter strict failure modes such as `artifact_integrity_mismatch` when analyzing compiled binary or archive targets without explicit policy flags [bench/BENCHMARK.md:55-77].

For detailed tables of context token overhead, raw command versus REA CLI timing breakdowns, and failure mode analyses, see [Findings and Tool-Level Microbenchmarks](#4.2).

*Sources: [bench/BENCHMARK.md:55-77]*

---

