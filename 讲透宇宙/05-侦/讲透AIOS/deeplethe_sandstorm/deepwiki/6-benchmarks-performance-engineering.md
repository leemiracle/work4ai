<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · page 6 Benchmarks & Performance Engineering · fetched 2026-11-16 -->

# Benchmarks & Performance Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/BOXLITE.md](bench/BOXLITE.md)
- [bench/OPENSANDBOX.md](bench/OPENSANDBOX.md)
- [bench/README.md](bench/README.md)
- [bench/compare-all.py](bench/compare-all.py)

</details>



## Purpose & Scope

The `bench/` directory contains the benchmarking harnesses, comparative suites, and performance engineering instrumentation used to evaluate Sandstorm's fork-on-write microVM and container cloning speeds [bench/README.md:1-28](). Sandstorm's performance architecture prioritizes sub-second parallel spawning, minimal memory footprints through copy-on-write sharing, and predictable tail latencies under heavy fleet loads. 

This page serves as a high-level parent overview of Sandstorm's performance testing methodologies, comparative evaluations, and load testing infrastructure. For granular technical details, architectural probes, and deep-dive result sets, please refer to the dedicated child pages.

Sources: `bench/README.md:1-28()`

---

## 6.1 Pause-Window Benchmarks

The pause-window benchmarking harness measures the branch pause latency, diff sweep durations, and fork-on-write synchronization costs across kernel versions and snapshot layouts. These benchmarks track how quickly a paused parent state can branch into an isolated child instance while preserving clean memory and namespace boundaries.

For complete details on measurement harnesses, diff sweeps, historical v0.2/v0.3 results, and the multi-round ext4 delayed-allocation investigation (`posix_fallocate` fixes, `perf`, `bpftrace`, and off-CPU profiling probes), see [Pause-Window Benchmarks](#6.1).

Sources: `bench/README.md:1-49()`

---

## 6.2 Fleet Load Testing

Fleet load testing validates Sandstorm's scaling limits under high-concurrency workloads. Using automation scripts such as `bench/fleet loadtest.py`, the system simulates high-density node allocation, concurrent sandbox boots, and sustained request throughput against mixed execution profiles.

```mermaid
graph TD
    sub5["FleetLoadtest"] --> sub6["WorkloadRunner"]
    sub6 --> sub7["SandboxSpawner"]
    sub7 --> sub8["ResultAggregator"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Fleet load testing execution flow mapping test suites to execution tasks.*

Sources: `bench/README.md:21-27()`

For detailed workload configurations, baseline performance suites, recorded result sets, and scaling charts, see [Fleet Load Testing](#6.2).

Sources: `bench/README.md:1-49()`

---

## 6.3 Comparative & Specialized Benchmarks

Sandstorm evaluates its fork-on-write performance against alternative sandbox runtimes including Docker, gVisor, Firecracker, CubeSandbox, Boxlite, and OpenSandbox [bench/README.md:23-48](). The unified benchmark driver `bench/compare-all.py` executes parallel workloads across these backends to measure wall-clock initialization and execution times under identical hardware conditions (Ubuntu 24.04, Linux 6.14, 20 vCPU, 30 GiB RAM, KVM enabled) [bench/README.md:11-18, bench/compare-all.py:1-15]().

```mermaid
graph TD
    CA["compare-all.py"] --> BS["bench_sandstorm"]
    CA --> BD["bench_docker"]
    CA --> BB["bench_boxlite"]
    CA --> BO["bench_opensandbox"]
    BS --> SSDK["Sandstorm SDK"]
    BB --> BSDK["Boxlite SDK"]
    BO --> OSDK["OpenSandbox SDK"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Comparative benchmark dispatcher architecture mapping runner functions to respective SDK integrations.*

Specialized probes evaluate live-fork mechanics, Kernel Samepage Merging (KSM) behavior, `memfd` sharing, and chart generation pipelines (`bench/generate_charts.py`) [bench/README.md:26](). For comparative results against Boxlite [bench/BOXLITE.md:1-66]() and OpenSandbox [bench/OPENSANDBOX.md:1-79](), chart generation scripts, and specialized probe documentation, see [Comparative & Specialized Benchmarks](#6.3).

Sources: `bench/README.md:11-64()`, `bench/compare-all.py:1-201()`, `bench/BOXLITE.md:1-67()`, `bench/OPENSANDBOX.md:1-80()`

---

