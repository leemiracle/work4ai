<!-- source: DeepWiki mcp.deepwiki.com · repo LSPosed/dexsql-release · page 4 Benchmarks · fetched 2026-11-16 -->

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/agent-audit/README.md](benchmarks/agent-audit/README.md)

</details>



The benchmark suites evaluate DexSQL across two distinct performance dimensions: core query execution times and memory consumption on a fixed dataset, and high-level agent reverse-engineering session efficiency via the agent-audit replay suite. These harnesses compare DexSQL against alternative DEX and APK analysis tools, including JADX native APIs, JADX-MCP, ASC (`rasc`), DexDec, `ddc`, `garlic`, and `droidsaw`.

For details on the implementation, dataset configuration, and fixtures, see [Core Query Benchmarks](#4.1). For methodology on interactive agent replaying, see [Agent-Audit Benchmark Suite](#4.2).

```mermaid
graph TD
    A["Benchmark Suites"] --> B["Core Query & Memory Suite"]
    A --> C["Agent-Audit Replay Suite"]
    
    B --> B1["Expanded Harness: benchmarks/harness/expanded.py"]
    B --> B2["QQ 9.3.55 Dataset: benchmarks/qq-9.3.55-expanded.json"]
    B --> B3["JADX Probe: benchmarks/harness/JadxProbe.java"]
    
    C --> C1["Douyin Replay: benchmarks/agent-audit/README.md"]
    C --> C2["Rasc Replay Harness: benchmarks/agent-audit/harness/rasc_replay.py"]
    C --> C3["Chart Renderer: benchmarks/agent-audit/render_chart.py"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
```
Sources: `benchmarks/README.md:1-57`, `benchmarks/agent-audit/README.md:1-84`

---

## Core Query Benchmarks

The core query suite measures code-location queries, direct and two-hop callers, compound searches, and process memory overhead (`benchmarks/README.md:7`). It operates on the QQ 9.3.55 APK dataset (`benchmarks/README.md:1`). 

The benchmarking workflow is controlled by Python harness scripts located in `benchmarks/harness/`, executing repeated query iterations against DexSQL and comparing them with alternative backend servers and CLIs `[benchmarks/README.md:19]`.

For complete details on execution parameters, query fixtures, and chart rendering scripts like `render_charts.py`, see [Core Query Benchmarks](#4.1).

```mermaid
graph LR
    D["Harness Runner"] --> E["benchmarks/harness/expanded.py"]
    E --> F["QQ 9.3.55 Dataset"]
    F --> G["DexSQL Core Engine"]
    F --> H["JadxProbe.java"]
    E --> I["Output Charts: charts/warm.svg"]

    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
Sources: `benchmarks/README.md:1-57`, `benchmarks/harness/expanded.py:1-1`

---

## Agent-Audit Benchmark Suite

The agent-audit suite replays a real 17-goal, 47-call AI reverse-engineering session performed on Douyin 40.7.0 (`benchmarks/agent-audit/README.md:1-5`). It measures both hot-run query latency (where initialization and APK loading costs are excluded) and cold-run latency (capturing process startup and dataset opening overhead) `[benchmarks/agent-audit/README.md:25-30]`.

Tool calls and evidence tokens are validated through automated replay scripts in `benchmarks/agent-audit/harness/`, and results are aggregated into JSON schemas (`benchmarks/agent-audit/data/`) before chart generation `[benchmarks/agent-audit/README.md:79]`.

For complete details on thread sweeps, tool state models, evidence token verification, and the charting pipeline (`render_chart.py`), see [Agent-Audit Benchmark Suite](#4.2).

```mermaid
graph TD
    J["Agent Audit Session"] --> K["benchmarks/agent-audit/harness/rasc_replay.py"]
    K --> L["Tool State Probes: benchmarks/agent-audit/harness/tools/"]
    L --> M["Measurement Data: benchmarks/agent-audit/data/"]
    M --> N["Chart Generator: benchmarks/agent-audit/render_chart.py"]
    N --> O["Visualizations: charts/total.svg"]

    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
    style M fill:none,stroke:#000,stroke-width:1px
    style N fill:none,stroke:#000,stroke-width:1px
    style O fill:none,stroke:#000,stroke-width:1px
```
Sources: `benchmarks/agent-audit/README.md:1-84`

---

