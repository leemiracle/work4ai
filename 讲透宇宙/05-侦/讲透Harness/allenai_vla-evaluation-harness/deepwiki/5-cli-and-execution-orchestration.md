<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/vla-evaluation-harness · page 5 CLI and Execution Orchestration · fetched 2026-11-13 -->

# CLI and Execution Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [src/vla_eval/cli/_console.py](src/vla_eval/cli/_console.py)
- [src/vla_eval/cli/main.py](src/vla_eval/cli/main.py)
- [src/vla_eval/cli/smoke.py](src/vla_eval/cli/smoke.py)

</details>



The purpose of this section is to provide a high-level overview of the `vla-eval` command-line interface and execution orchestration subsystem. The CLI serves as the primary operational gateway for the harness, handling configuration parsing, container runtime dispatch, sharded execution, smoke testing, and results export. 

For deep technical details, refer to the child pages linked below.

Sources: [src/vla_eval/cli/main.py:1-30]()

---

### Command Dispatch and Core Actions (`run`, `serve`, `export`, `test`)

The `vla-eval` CLI provides several core subcommands implemented in `src/vla_eval/cli/main.py` [src/vla_eval/cli/main.py:1-24]() to manage the evaluation lifecycle. The `cmd_run` function handles configuration resolution, environment overrides, render mode selection, and in-container detection before invoking the `Orchestrator` [src/vla_eval/cli/main.py:97-175](). The `serve` subcommand delegates to `uv` to spin up model server environments, while `export` packages SQLite recording data into portable JSONL or JSON formats.

For full details on command workflows, console helpers, and argument resolution, see [run, serve and export Commands](#5.1).

```mermaid
graph TD
    subcode["Code Entity Space"]
    CLI["cli/main.py"] -->|"invokes"| CmdRun["cmd_run()"]
    CLI -->|"invokes"| CmdServe["cmd_serve()"]
    CLI -->|"invokes"| CmdExport["cmd_export()"]
    CmdRun -->|"resolves"| LoadConfig["_load_config()"]
    CmdRun -->|"dispatches"| RunContainer["_run_in_container()"]
    CmdRun -->|"or runs locally"| Orch["Orchestrator"]

    style CLI fill:none,stroke:#000,stroke-width:2px
    style CmdRun fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: CLI command dispatch flow linking user inputs to execution code entities.*

Sources: [src/vla_eval/cli/main.py:1-175]()

---

### Container Runtimes: Docker and Charliecloud

By default, benchmark execution is encapsulated inside container runtimes to guarantee reproducibility across heterogeneous hardware clusters. The orchestration layer checks for container runtime availability (`Docker` or `Charliecloud`), handles image pulls or local builds with mirror fallbacks, and mounts necessary volumes and configuration files [src/vla_eval/cli/_docker.py:1-35](). Furthermore, `docker_resources` partitions available CPU cores and GPU devices to isolate concurrent shards and prevent resource starvation.

For complete coverage of runtime dispatch, unprivileged `ch-run` execution, SquashFS support, and resource locking, see [Container Runtimes: Docker and Charliecloud](#5.2).

Sources: [src/vla_eval/cli/_docker.py:1-40](), [src/vla_eval/cli/main.py:170-176]()

---

### Smoke Testing (`vla-eval test`)

Before launching large-scale parallel evaluation jobs, `vla-eval test` provides a rapid verification suite across three categories: `validate`, `server`, and `benchmark`. Smoke tests are dynamically discovered by scanning `README.md` YAML frontmatter (`smoke_config`) across configuration directories (`configs/benchmarks/` and `configs/model_servers/`) [src/vla_eval/cli/smoke.py:84-134](). The harness uses lightweight test doubles such as `_StubBenchmark` and echo server implementations to execute parallel, GPU-aware prerequisite checks [src/vla_eval/cli/smoke.py:1-30]().

For detailed information on test discovery, categories, and execution mechanics, see [Smoke Testing (vla-eval test)](#5.3).

```mermaid
graph TD
    subcode["Code Entity Space"]
    SmokeCLI["cli/smoke.py"] -->|"discovers"| DiscoverReg["_discover_registry()"]
    DiscoverReg -->|"reads frontmatter"| ReadMe["README.md"]
    SmokeCLI -->|"builds tests"| DiscoverVal["discover_validate_tests()"]
    SmokeCLI -->|"builds tests"| DiscoverSrv["discover_server_tests()"]
    SmokeCLI -->|"builds tests"| DiscoverBench["discover_benchmark_tests()"]
    DiscoverVal -->|"returns"| SmokeTestClass["SmokeTest"]

    style SmokeCLI fill:none,stroke:#000,stroke-width:2px
    style SmokeTestClass fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Smoke testing architecture and configuration discovery pathways.*

Sources: [src/vla_eval/cli/smoke.py:40-134](), [src/vla_eval/cli/smoke.py:150-192]()

---

### Performance Tuning: Sharding and Batching

Maximizing evaluation throughput requires balancing the benchmark demand curve $\lambda(N)$ against the model server supply curve $\mu(B)$. The harness employs dedicated experimental scripts (`bench_demand.py` and `bench_supply.py`) to profile these dynamics. Operators can tune parameters such as `num_shards`, `max_batch_size`, and `max_wait_time`, or enable throughput modes and thread pinning to optimize hardware saturation.

For quantitative methodologies and guidelines on tuning these curves, see [Performance Tuning: Sharding and Batching](#5.4).

Sources: [README.md:33-34](), [src/vla_eval/cli/main.py:118-146]()

---

