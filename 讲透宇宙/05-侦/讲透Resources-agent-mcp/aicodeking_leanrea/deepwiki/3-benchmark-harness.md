<!-- source: DeepWiki mcp.deepwiki.com · repo aicodeking/leanrea · page 3 Benchmark Harness · fetched 2026-11-16 -->

# Benchmark Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/BENCHMARK.md](bench/BENCHMARK.md)
- [bench/run_all.sh](bench/run_all.sh)

</details>



The benchmark harness provides an empirical evaluation framework for comparing the performance, cost, token consumption, and accuracy of the `/leanrea` skill against a bare Claude Code baseline (`none`) and the full Reverse-Engineer-Anything MCP tool suite (`rea`). The harness automates workspace provisioning, parallel execution across test arms, deterministic grading via regular expression scoring keys, and context overhead measurement.

For details on how the benchmark environment is initialized, see [Environment Setup](#3.1). For orchestration details, see [Run Orchestration and Execution](#3.2). For task definitions, see [Task Definitions and Scoring Keys](#3.3). For telemetry analysis, see [Context Overhead Measurement](#3.4).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Benchmark Orchestrator"] --> B["Environment Setup"]
        A --> C["Parallel Execution Matrix"]
        A --> D["Task Scoring & Grading"]
        A --> E["Context Overhead Prober"]
    end
    subgraph "Code Entity Space"
        B --> F["bench/setup.sh"]
        C --> G["bench/run_all.sh"]
        C --> H["bench/run.py"]
        D --> I["bench/tasks.json"]
        E --> J["bench/ctx.sh"]
        E --> K["bench/mcp_list.py"]
    end
    classDef default stroke:#333,fill:#fff;
```
Sources: [bench/run_all.sh:1-7](), [bench/BENCHMARK.md:1-79]()

## Benchmark Architecture and Arms

The benchmark suite evaluates three distinct execution arms across four diverse reverse-engineering tasks, repeated across multiple iterations [bench/BENCHMARK.md:3-15]:
- **`none`**: Bare Claude Code headless invocation with no custom skills and no MCP tools [bench/BENCHMARK.md:6].
- **`leanrea`**: Invocation using the lightweight 8 KB `/leanrea` skill (`leanrea/SKILL.md`) with no MCP servers [bench/BENCHMARK.md:7].
- **`rea`**: Invocation using the REA MCP server (`rea-agents@6.5.0` with 207 tools) alongside the `/reverse-engineer-anything` skill [bench/BENCHMARK.md:3,8].

The four tasks cover distinct binary and bundle formats:
- **`electron`**: Tracing microphone and meeting detection in Notion's `app.asar` [bench/BENCHMARK.md:11].
- **`native`**: Analyzing exports, TCC permission checks, and single-instance locks in `mac_utils.node` [bench/BENCHMARK.md:12].
- **`go`**: Extracting toolchain versions, main paths, and dependencies from the `gh` binary [bench/BENCHMARK.md:13].
- **`deep`**: Deep disassembly analysis of `mac_utils.node` for socket path formats, wire protocols, and peer authentication [bench/BENCHMARK.md:14].

Sources: [bench/BENCHMARK.md:1-79]()

## Sub-Components and Child Pages

The harness is modularized into dedicated setup, execution, task configuration, and measurement components:

```mermaid
graph LR
    subgraph "Child Pages"
        L1["3.1 Environment Setup"] --> M1["bench/setup.sh"]
        L2["3.2 Run Orchestration"] --> M2["bench/run_all.sh & bench/run.py"]
        L3["3.3 Task Definitions"] --> M3["bench/tasks.json"]
        L4["3.4 Context Overhead"] --> M4["bench/ctx.sh & bench/mcp_list.py"]
    end
    classDef default stroke:#333,fill:#fff;
```
Sources: [bench/BENCHMARK.md:79]()

### Environment Setup
Staging of target binaries (`Notion app.asar`, `mac_utils.node`, `gh` binary), installation of `rea-agents@6.5.0`, and generation of `rea-mcp.json`. 
For details, see [Environment Setup](#3.1).
Sources: [bench/BENCHMARK.md:3,79]()

### Run Orchestration and Execution
Matrix loops and concurrency controls managed by shell scripts, workspace provisioning per task repetition, headless `claude` CLI invocation per arm, output parsing, and scoring.
For details, see [Run Orchestration and Execution](#3.2).
Sources: [bench/run_all.sh:1-7](), [bench/BENCHMARK.md:3,79]()

### Task Definitions and Scoring Keys
Prompt definitions for electron, native, go, and deep tasks paired with regex answer keys for automated grading.
For details, see [Task Definitions and Scoring Keys](#3.3).
Sources: [bench/BENCHMARK.md:10-15]()

### Context Overhead Measurement
Token and cost telemetry comparing base prompt overhead against deferred tool search and fully loaded MCP servers using probe functions and JSON-RPC enumeration scripts.
For details, see [Context Overhead Measurement](#3.4).
Sources: [bench/BENCHMARK.md:55-66]()

Sources: [bench/BENCHMARK.md:1-79](), [bench/run_all.sh:1-7]()

---

