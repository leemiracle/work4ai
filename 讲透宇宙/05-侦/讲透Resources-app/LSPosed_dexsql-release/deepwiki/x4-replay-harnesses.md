<!-- source: DeepWiki mcp.deepwiki.com · repo LSPosed/dexsql-release · extra page Replay Harnesses · fetched 2026-11-16 -->

# Replay Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/agent-audit/harness/dexsql_replay.py](benchmarks/agent-audit/harness/dexsql_replay.py)
- [benchmarks/agent-audit/harness/rasc_replay.py](benchmarks/agent-audit/harness/rasc_replay.py)
- [benchmarks/agent-audit/harness/tools/JadxAuditProbe.java](benchmarks/agent-audit/harness/tools/JadxAuditProbe.java)
- [benchmarks/agent-audit/harness/tools/garlic_replay.py](benchmarks/agent-audit/harness/tools/garlic_replay.py)
- [benchmarks/agent-audit/harness/tools/replay_audit.py](benchmarks/agent-audit/harness/tools/replay_audit.py)
- [benchmarks/agent-audit/harness/whole_suite.py](benchmarks/agent-audit/harness/whole_suite.py)

</details>



## Purpose and Scope
This page details the implementation and mechanics of the agent-audit benchmark replay harnesses located in `benchmarks/agent-audit/harness/`. These harnesses orchestrate 17 discrete analysis goals across a 47-call evaluation suite against the Douyin APK (`douyin-40.7.0.apk`) [benchmarks/agent-audit/harness/tools/replay_audit.py:15-29](). They govern trial randomization, thread tuning, subprocess management, and performance data capture for DexSQL, RASC, Garlic, and JADX backends.

---

## 1. Core Replay Framework and Goal Definitions
The audit methodology centers around a shared set of analysis goals defining specific APK inspection tasks (`GOALS`) [benchmarks/agent-audit/harness/tools/replay_audit.py:18-29](). The framework uses a JSON-RPC-over-stdio client (`Mcp` class) to communicate with Model Context Protocol (MCP) servers [benchmarks/agent-audit/harness/tools/replay_audit.py:34-57]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["manifest_exported_components"] --> B["ttdownloader_provider_db"]
    B --> C["microgame_fileprovider_io"]
    end
    subgraph "CodeEntitySpace"
    GOALS["GOALS dict in replay_audit.py"] --> Mcp["Mcp class subprocess.Popen"]
    Mcp --> Ddc["Ddc class ddc-mcp"]
    Mcp --> DexDec["DexDec class dexdec-mcp"]
    end
    A -.-> GOALS
    B -.-> GOALS
    C -.-> GOALS
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Natural Language goals mapped to the core execution engine and MCP runner classes.*

- **Goal Dictionary**: Defines requirements, inspection kinds (`manifest`, `string`, `method`), target classes, and expected token validation strings [benchmarks/agent-audit/harness/tools/replay_audit.py:18-29]().
- **MCP Process Wrapper**: The `Mcp` class initializes standard I/O communication, sends standard JSON-RPC initialization payloads, and handles tool invocation requests (`tools/call`) [benchmarks/agent-audit/harness/tools/replay_audit.py:34-51]().

Sources: [benchmarks/agent-audit/harness/tools/replay_audit.py:1-72]()

---

## 2. DexSQL Replay Harness (`dexsql_replay.py`)
The DexSQL replay harness benchmarks DexSQL v0.1.1 performance under varying thread counts (`THREAD_CANDIDATES = (0, 1, 2, 4, 8, 12, 16)`) [benchmarks/agent-audit/harness/dexsql_replay.py:1-23]().

- **Client Class**: `McpClient` starts the DexSQL binary with configured threads (`--threads <N> mcp`) and executes JSON-RPC handshakes [benchmarks/agent-audit/harness/dexsql_replay.py:25-45]().
- **Dataset Setup**: The harness invokes `open_dataset` with a 60-second timeout to ingest the target APK [benchmarks/agent-audit/harness/dexsql_replay.py:96-102]().
- **Scenario Execution**: `scenario_functions` maps analysis goals to specialized SQL queries against DexSQL relational schema tables (such as `method_strings`) and code-decoding operations (`decode` tool in `smali` mode) [benchmarks/agent-audit/harness/dexsql_replay.py:104-179]().

Sources: [benchmarks/agent-audit/harness/dexsql_replay.py:1-179]()

---

## 3. RASC Replay Harness (`rasc_replay.py`)
Because RASC operates via a CLI without a resident session daemon, `rasc_replay.py` treats each analysis step as an independent short-lived process execution [benchmarks/agent-audit/harness/rasc_replay.py:1-8]().

- **Command Generation**: The helper function `rasc(*args)` constructs command arguments targeting the compiled release binary [benchmarks/agent-audit/harness/rasc_replay.py:29-30]().
- **Scenario Definitions**: The `SCENARIOS` dictionary maps goals like `manifest_exported_components`, `class_inventory`, and `ttdownloader_provider_db` to lists of concrete CLI commands (`manifest`, `findrefs`, `getclass`) [benchmarks/agent-audit/harness/rasc_replay.py:33-133]().

Sources: [benchmarks/agent-audit/harness/rasc_replay.py:1-133]()

---

## 4. Whole Suite End-to-End Orchestrator (`whole_suite.py`)
`whole_suite.py` measures the complete 17-goal suite end-to-end for both DexSQL and RASC to capture aggregate execution metrics [benchmarks/agent-audit/harness/whole_suite.py:1-10]().

- **Trial Alternation**: Trials alternate which backend executes first (`dexsql_trial` vs `rasc_trial`) to prevent cache skew or unfair disk warm-up advantages [benchmarks/agent-audit/harness/whole_suite.py:60-63]().
- **DexSQL Suite Timing**: Measures MCP process initialization, database opening, preparation duration, and hot suite execution across goals [benchmarks/agent-audit/harness/whole_suite.py:28-47]().
- **RASC Suite Timing**: Iterates through all non-excluded CLI commands across scenarios, accumulating process execution time [benchmarks/agent-audit/harness/whole_suite.py:50-55]().

Sources: [benchmarks/agent-audit/harness/whole_suite.py:1-79]()

---

## 5. Tool Probes (`garlic_replay.py` & `JadxAuditProbe.java`)
Alternative backends and audit tool probes rely on specialized harnesses to evaluate comparative execution times and retrieval efficacy.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    N1["AnalysisGoal"] --> N2["GarlicQuery"]
    N1 --> N3["JadxResidentProbe"]
    end
    subgraph "CodeEntitySpace"
    N2 --> GCode["garlic_replay.py: run_goal()"]
    N3 --> JCode["JadxAuditProbe.java: main()"]
    GCode --> Duck["analysis.duckdb"]
    JCode --> Decompiler["JadxDecompiler.load()"]
    end
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Architecture mapping audit goal execution flows to Garlic and JADX probe code entities.*

- **Garlic Replay (`garlic_replay.py`)**: Uses DuckDB SQL queries via Garlic MCP (`cg_query`) combined with external `rg` (ripgrep) file inspections to locate evidence tokens [benchmarks/agent-audit/harness/tools/garlic_replay.py:1-56]().
- **Resident JADX Probe (`JadxAuditProbe.java`)**: Maintains a resident JADX 1.5.6 decompiler instance in memory, reading JSON requests from standard input and evaluating parallel stream searches across class methods and string tables [benchmarks/agent-audit/harness/tools/JadxAuditProbe.java:8-75]().

Sources: 
- [benchmarks/agent-audit/harness/tools/garlic_replay.py:1-68]()
- [benchmarks/agent-audit/harness/tools/JadxAuditProbe.java:1-75]()

---

