<!-- source: DeepWiki mcp.deepwiki.com · repo LSPosed/dexsql-release · extra page Measurement Datasets · fetched 2026-11-16 -->

# Measurement Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/agent-audit/data/dexsql_benchmark.json](benchmarks/agent-audit/data/dexsql_benchmark.json)
- [benchmarks/agent-audit/data/dexsql_thread_confirmation.json](benchmarks/agent-audit/data/dexsql_thread_confirmation.json)
- [benchmarks/agent-audit/data/dexsql_whole_suite.json](benchmarks/agent-audit/data/dexsql_whole_suite.json)
- [benchmarks/agent-audit/data/rasc_benchmark.json](benchmarks/agent-audit/data/rasc_benchmark.json)
- [benchmarks/agent-audit/data/rasc_whole_suite.json](benchmarks/agent-audit/data/rasc_whole_suite.json)
- [benchmarks/agent-audit/data/tools/ddc.json](benchmarks/agent-audit/data/tools/ddc.json)
- [benchmarks/agent-audit/data/tools/dexdec-open.json](benchmarks/agent-audit/data/tools/dexdec-open.json)
- [benchmarks/agent-audit/data/tools/dexdec.json](benchmarks/agent-audit/data/tools/dexdec.json)
- [benchmarks/agent-audit/data/tools/droidsaw-failed-calls.json](benchmarks/agent-audit/data/tools/droidsaw-failed-calls.json)
- [benchmarks/agent-audit/data/tools/droidsaw-thread-sweep.json](benchmarks/agent-audit/data/tools/droidsaw-thread-sweep.json)
- [benchmarks/agent-audit/data/tools/droidsaw.json](benchmarks/agent-audit/data/tools/droidsaw.json)
- [benchmarks/agent-audit/data/tools/garlic.json](benchmarks/agent-audit/data/tools/garlic.json)
- [benchmarks/agent-audit/data/tools/jadx-api.json](benchmarks/agent-audit/data/tools/jadx-api.json)

</details>



The `benchmarks/agent-audit/data/` directory contains structured JSON result schemas that record performance metrics, latency breakdowns, cold/hot execution times, trial samples, and diagnostic error states for `dexsql`, `rasc`, and competing decompilation tools (`dexdec`, `ddc`, `jadx-api`, `garlic`, and `droidsaw`). These datasets form the empirical foundation for the agent-audit replay suite.

---

## 1. Per-Tool Record Schemas

Each external analysis backend or MCP tool has an individual JSON record under `benchmarks/agent-audit/data/tools/` [benchmarks/agent-audit/data/tools/ddc.json:1-5] [benchmarks/agent-audit/data/tools/dexdec.json:1-5] [benchmarks/agent-audit/data/tools/garlic.json:1-5] [benchmarks/agent-audit/data/tools/jadx-api.json:1-5] [benchmarks/agent-audit/data/tools/droidsaw.json:1-5]. These schemas track how specific audit goals (e.g., manifest parsing, string referencing, class decompilation) are translated into tool-specific commands or Model Context Protocol (MCP) method calls.

### Schema Structure Overview
* **`backend`**: Identifies the tool wrapper interface (e.g., `ddc-mcp`, `dexdec-mcp`, `garlic-mcp`, `jadx-api`, `droidsaw-cli`) [benchmarks/agent-audit/data/tools/ddc.json:2] [benchmarks/agent-audit/data/tools/dexdec.json:2] [benchmarks/agent-audit/data/tools/garlic.json:2].
* **`apk`**: Target artifact file name (`douyin-40.7.0.apk`) [benchmarks/agent-audit/data/tools/ddc.json:3].
* **`trials`**: Number of repeated test passes executed for latency stabilization [benchmarks/agent-audit/data/tools/ddc.json:4].
* **`first_use`**: Maps individual audit goals (e.g., `manifest_exported_components`, `ttdownloader_provider_db`) to ordered arrays of tool calls, arguments, and execution durations in milliseconds (`ms`) [benchmarks/agent-audit/data/tools/ddc.json:5-39].
* **`hot`**: Records median and sample execution times for subsequent runs where database state, indexes, or caches are already warm [benchmarks/agent-audit/data/tools/jadx-api.json:192-273].
* **`validation`**: Stores output verification tokens, byte lengths, or missing artifact tokens [benchmarks/agent-audit/data/tools/jadx-api.json:274-282].

```mermaid
graph TD
    sub5["ToolRecordSchema"] --> sub6["backend: String"]
    sub5 --> sub7["apk: String"]
    sub5 --> sub8["trials: Integer"]
    sub5 --> sub9["first_use: Map<Goal, CallList>"]
    sub5 --> sub10["hot: Map<Goal, Metrics>"]
    sub5 --> sub11["validation: Map<Goal, ValidationData>"]

    sub9 --> sub12["calls[]: ToolCall"]
    sub12 --> sub13["tool / api: String"]
    sub12 --> sub14["arguments / needle: Object"]
    sub12 --> sub15["ms: Float"]
```
*Sources: `benchmarks/agent-audit/data/tools/ddc.json:1-17`, `benchmarks/agent-audit/data/tools/dexdec.json:1-23`, `benchmarks/agent-audit/data/tools/jadx-api.json:1-282`*

---

## 2. Core Engine & Suite Benchmark Datasets

Aggregated benchmark runs for `dexsql` and `rasc` capture end-to-end suite metrics, thread configuration sweeps, and startup overhead.

### Engine Benchmark Schemas (`dexsql_benchmark.json` & `rasc_benchmark.json`)
* **`version` & `binary_sha256`**: Git build hash and cryptographic hash verifying the measured binary [benchmarks/agent-audit/data/dexsql_benchmark.json:2-3].
* **`thread_sweep`**: Maps concurrency thread counts (0, 1, 2, 4, 8, 12, 16) to median open times, hot probe latencies, preparation times, and composite execution latencies [benchmarks/agent-audit/data/dexsql_benchmark.json:5-166].
* **`startup`**: Micro-benchmarks measuring CLI version response times and MCP initialize roundtrip latencies across 30 samples [benchmarks/agent-audit/data/dexsql_benchmark.json:168-235].
* **`scenarios`**: Detailed breakdown per audit goal, including intent descriptions, minimum/maximum values, and sample arrays [benchmarks/agent-audit/data/dexsql_benchmark.json:251-277].

```mermaid
graph TD
    sub16["DexSQLBenchmarkDataset"] --> sub17["version & binary_sha256"]
    sub16 --> sub18["best_threads: 16"]
    sub16 --> sub19["thread_sweep: Map<ThreadCount, SweepMetrics>"]
    sub16 --> sub20["startup: CLI & MCP Init Distributions"]
    sub16 --> sub21["scenarios: Map<ScenarioID, ScenarioResult>"]

    sub19 --> sub22["open_median_ms"]
    sub19 --> sub23["hot_probe_median_ms"]
    sub19 --> sub24["prepare_median_ms"]
    sub19 --> sub25["composite_median_ms"]
```
*Sources: `benchmarks/agent-audit/data/dexsql_benchmark.json:1-167`, `benchmarks/agent-audit/data/rasc_benchmark.json:1-58`*

---

## 3. Diagnostics and Thread Concurrency Sweeps

Specialized JSON schemas capture failure modes, fallback mechanics, and performance ceilings under high-concurrency threading constraints.

### Failed Calls & Fallback Recovery (`droidsaw-failed-calls.json`)
Records runtime exceptions and non-zero exit codes encountered during strict replay attempts. For example, when a tool fails to match an exact inner-class descriptor, the dataset documents the error code (`INTERNAL`), the failing command structure, and the automated fallback strategy (e.g., falling back to decompile the enclosing class) [benchmarks/agent-audit/data/tools/droidsaw-failed-calls.json:1-16].

### Thread Scaling Sweeps (`droidsaw-thread-sweep.json`)
Measures the impact of thread pool allocation on total execution time. Each entry records the thread count, elapsed time in milliseconds, and the process return code (`rc`), establishing optimal concurrency limits for multi-threaded APK indexing operations [benchmarks/agent-audit/data/tools/droidsaw-thread-sweep.json:1-17].

```mermaid
graph TD
    sub26["AuditDiagnostics"] --> sub27["droidsaw-failed-calls.json"]
    sub27 --> sub28["phase: String"]
    sub27 --> sub29["command: List<String>"]
    sub27 --> sub30["error_code: String"]
    sub27 --> sub31["fallback: String"]

    sub26 --> sub32["droidsaw-thread-sweep.json"]
    sub32 --> sub33["threads: Integer"]
    sub32 --> sub34["elapsed_ms: Float"]
    sub32 --> sub35["rc: Integer"]
```
*Sources: `benchmarks/agent-audit/data/tools/droidsaw-failed-calls.json:1-16`, `benchmarks/agent-audit/data/tools/droidsaw-thread-sweep.json:1-17`*

---

## 4. Entity Mapping: Natural Language Space to Measurement Artifacts

The following diagrams illustrate how abstract audit tasks and tool identifiers correspond to physical JSON schema structures and benchmark measurement files.

### Tool Identifier to JSON Schema Mapping
```mermaid
graph TD
    sub36["ToolIdentifier"] --> sub37["ddc-mcp --> benchmarks/agent-audit/data/tools/ddc.json"]
    sub36 --> sub38["dexdec-mcp --> benchmarks/agent-audit/data/tools/dexdec.json"]
    sub36 --> sub39["garlic-mcp --> benchmarks/agent-audit/data/tools/garlic.json"]
    sub36 --> sub40["jadx-api --> benchmarks/agent-audit/data/tools/jadx-api.json"]
    sub36 --> sub41["droidsaw-cli --> benchmarks/agent-audit/data/tools/droidsaw.json"]
    sub36 --> sub42["dexsql --> benchmarks/agent-audit/data/dexsql_benchmark.json"]
    sub36 --> sub43["rasc --> benchmarks/agent-audit/data/rasc_benchmark.json"]
```
*Sources: `benchmarks/agent-audit/data/tools/ddc.json:1-5`, `benchmarks/agent-audit/data/tools/dexdec.json:1-5`, `benchmarks/agent-audit/data/tools/garlic.json:1-5`, `benchmarks/agent-audit/data/tools/jadx-api.json:1-5`, `benchmarks/agent-audit/data/tools/droidsaw.json:1-5`, `benchmarks/agent-audit/data/dexsql_benchmark.json:1-5`, `benchmarks/agent-audit/data/rasc_benchmark.json:1-5`*

### Benchmark Aggregation Data Flow
```mermaid
graph TD
    sub44["AuditHarnessExecution"] --> sub45["python_replay_script"]
    sub45 --> sub46["RawInvocationMetrics"]
    sub46 --> sub47["dexsql_whole_suite.json"]
    sub46 --> sub48["dexsql_thread_confirmation.json"]
    sub46 --> sub49["droidsaw-thread-sweep.json"]
    sub47 --> sub50["ChartRenderer: render_chart.py"]
    sub48 --> sub50
    sub49 --> sub50
```
*Sources: `benchmarks/agent-audit/data/dexsql_whole_suite.json:1-68`, `benchmarks/agent-audit/data/dexsql_thread_confirmation.json:1-180`, `benchmarks/agent-audit/data/tools/droidsaw-thread-sweep.json:1-17`*

---

