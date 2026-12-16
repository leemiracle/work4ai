<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · page 11 Benchmarks and Results · fetched 2026-11-19 -->

# Benchmarks and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.de.md](README.de.md)
- [README.es.md](README.es.md)
- [README.fr.md](README.fr.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.pl.md](README.pl.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/AI_REFERENCE.md](docs/AI_REFERENCE.md)
- [docs/STRIX_HALO.md](docs/STRIX_HALO.md)
- [docs/STRIX_HALO_WINDOWS.md](docs/STRIX_HALO_WINDOWS.md)
- [docs/release-notes-0.2.7.md](docs/release-notes-0.2.7.md)
- [serve/test_speed_average.py](serve/test_speed_average.py)
- [serve/web/app.js](serve/web/app.js)
- [serve/web/monitor.html](serve/web/monitor.html)
- [serve/web/monitor.js](serve/web/monitor.js)
- [strata_cli/overview.py](strata_cli/overview.py)
- [tests/terminal/test_overview.py](tests/terminal/test_overview.py)

</details>



This page provides a high-level overview of benchmarking methodologies, the layout of benchmark results under `bench/`, and highlights from recorded performance metrics across the Strata runtime. These benchmarks evaluate Strata's tiered GPU/CPU/SSD offloading architecture across various quantization tiers (`src/artifact/`), context scaling parameters, and real-world hardware platforms.

The primary objective of these tools is to measure and track token throughput rates—specifically prompt ingestion (`src/prefill/`) and output generation decode speed (`src/core/`)—to guide users and developers in tuning performance. Detailed data and technical studies are maintained in the child pages linked below.

---

## Benchmark Harnesses and Protocol

Strata captures detailed throughput metrics for prefill and decode stages across quantization tiers using automated harness scripts such as `tools/strata_bench.py` and launcher wrappers like `bench.sh` and `BENCH.bat` [tools/strata_bench.py:1-29] [bench.sh:1-4]. The standardized benchmarking protocol (`strata bench run`) implemented via `strata_cli/bench_standard.py` follows a rigorous specification (`docs/BENCHMARK_PROTOCOL.md`) using frozen prompt corpuses located in `bench/prompts/standard-v1` [docs/BENCHMARK_PROTOCOL.md:1-15, strata_cli/bench_standard.py:1-42].

Key components include:
- Automated chat, long prompt, and agent session suites driven by `tools/strata_bench.py` [tools/strata_bench.py:10-18].
- Standardized fact collection via `strata_cli/bench_facts.py` to securely log machine stats, GPU drivers, and system specs [strata_cli/bench_facts.py:1-5].
- Throughput matrices and hardware estimation models predicting performance on consumer and data-center configurations.

For details, see [Benchmark Harnesses and Protocol](#11.1).

```mermaid
flowchart TD
    A["tools/strata_bench.py"] --> B["StartOrConnectToServer"]
    B --> C["RunBenchmarkRequests"]
    C --> D["MeasurePrefillAndDecodeTokS"]
    D --> E["CollectMediansAndTTFT"]
    E --> F["GenerateReportInBenchResults"]
    F --> G["ThroughputMatrixAndEstimates"]
```
Title: Throughput Measurement Pipeline with strata_bench.py

Sources:  
- [tools/strata_bench.py:1-143]()  
- [bench/results/COMMUNITY.md:1-43]()  

---

## Community Hardware Reports

The Strata project maintains a central index of community-submitted benchmark reports spanning diverse GPU models, CPUs, platform operating systems, and engine versions under `bench/results/COMMUNITY.md` [bench/results/COMMUNITY.md:1-4]. These community results provide real-world performance validation beyond controlled core test benches.

Users can invoke benchmark runner scripts (`BENCH.bat` on Windows or `./bench.sh` on Linux) [tools/strata_bench.py:4, bench.sh:1-4] to execute `tools/strata_bench.py` [tools/strata_bench.py:1-29]. Reports are scrubbed and archived in `bench/results/<date>-community-<gpu>-<model>/` [tools/strata_bench.py:23-26]. Per-GPU reproduction kits cover platforms like RTX 5090/5080/5060 Ti, dual P40s, RX 9070, Strix Halo, Arc B60, V100/P100, and gfx906 probes [docs/COMMUNITY_BENCHMARKS.md:21-66].

For details, see [Community Hardware Reports](#11.2).

```mermaid
graph TD
    U["UserRunBenchScript"] --> SB["tools/strata_bench.py"]
    SB --> S{"ServerRunning?"}
    S -- Yes --> SBAPI["ConnectsToExistingServer"]
    S -- No --> SBAPI["SpawnStrataServer"]
    SBAPI --> API["SendChatCompletionsRequest"]
    API --> E["StrataCoreSessionEngine"]
    E --> SB["CollectMetricsAndTimings"]
    SB --> R["WriteSanitizedReportToBenchResults"]
    R --> PR["UserSubmitViaPullRequest"]
```
Title: Community Benchmark Generation Workflow

Sources:  
- [tools/strata_bench.py:2-26]()  
- [docs/COMMUNITY_BENCHMARKS.md:3-13]()  
- [bench/results/COMMUNITY.md:1-43]()  

---

## Long-Context and Kernel Studies

Strata supports extended context windows and specialized positional encodings. To characterize performance and numerical correctness under load, specialized benchmarks and microstudies focus on:
- **RoPE scaling** and YaRN long-context needle runs.
- **Layer-split and layer-split-limits sweeps** for multi-device pipelines.
- **Older-GPU/V100/P40 decode kernel studies** (Volta/Pascal architecture optimizations) [docs/COMMUNITY_BENCHMARKS.md:37-44,63-65].
- **Arena async/pin-by-need** and callback affinity micro-benchmarks (`src/core/`).

For details, see [Long-Context and Kernel Studies](#11.3).

Sources:  
- [docs/COMMUNITY_BENCHMARKS.md:37-44,63-65]()

---

# Natural Language Space to Code Entity Space

To navigate the Strata benchmark architecture, the following diagrams bridge natural language concepts to their underlying code entities and modules.

```mermaid
graph LR
    NL["NaturalLanguageSpace"] --- BenchmarkingDomain
    BenchmarkingDomain -->|"Benchmark Suite Runner" | SB["tools/strata_bench.py"]
    BenchmarkingDomain -->|"Standardized Protocol" | BS["strata_cli/bench_standard.py"]
    BenchmarkingDomain -->|"Hardware Facts Probe" | BF["strata_cli/bench_facts.py"]
    BenchmarkingDomain -->|"Community Reports Index" | CR["bench/results/COMMUNITY.md"]

    SB --> HTTP["serve/server.py"]
    HTTP --> Engine["src/core/session.cpp"]
    BS --> HTTP
    BF --> HTTP
```
Title: Mapping Benchmark Concepts to Code Entities

Sources:  
- [tools/strata_bench.py:1-143]()  
- [strata_cli/bench_standard.py:1-45]()  
- [strata_cli/bench_facts.py:1-20]()  
- [bench/results/COMMUNITY.md:1-43]()  

```mermaid
graph TD
    Engine["src/core/session.cpp"] --> Speculative["src/spec"]
    Engine --> Prefill["src/prefill"] --> ExpertCache["src/core/expert_cache.cpp"]
    BenchTools["tools/strata_bench.py"] --> BenchResults["bench/results/"]
    BenchResults --> CommunityIndex["bench/results/COMMUNITY.md"]
    CommunityIndex --> Reports["CommunityBenchmarkReports"]
    StandardRunner["strata_cli/bench_standard.py"] --> Protocol["docs/BENCHMARK_PROTOCOL.md"]
    FactsProbe["strata_cli/bench_facts.py"] --> MachineInfo["MachineHardwareProbes"]
```
Title: Internal Execution and Benchmarking Toolchain Associations

Sources:  
- [tools/strata_bench.py:1-143]()  
- [strata_cli/bench_standard.py:1-42]()  
- [strata_cli/bench_facts.py:1-25]()  
- [bench/results/COMMUNITY.md:1-43]()  

---

# Summary

This parent page introduces:
- Performance metrics organization through throughput matrices and hardware estimates measuring prompt prefill and output decode speeds via `tools/strata_bench.py` [tools/strata_bench.py:1-29].
- Collection and community sharing of benchmarks via standardized reports [docs/COMMUNITY_BENCHMARKS.md:1-15] and structured fact extraction [strata_cli/bench_facts.py:1-6].
- Advanced benchmarking studies exploring long-context support, RoPE scaling, kernel optimizations, and multi-GPU layer-splitting.

Each of these topics is detailed in its respective child page:
- [Benchmark Harnesses and Protocol](#11.1)  
- [Community Hardware Reports](#11.2)  
- [Long-Context and Kernel Studies](#11.3)  

---

Sources throughout this page:  
- [tools/strata_bench.py:1-143]()  
- [bench/results/COMMUNITY.md:1-43]()  
- [docs/COMMUNITY_BENCHMARKS.md:1-63]()  
- [docs/BENCHMARK_PROTOCOL.md:1-20]()  
- [strata_cli/bench_standard.py:1-42]()  
- [strata_cli/bench_facts.py:1-25]()  
- [bench.sh:1-4]()

---

