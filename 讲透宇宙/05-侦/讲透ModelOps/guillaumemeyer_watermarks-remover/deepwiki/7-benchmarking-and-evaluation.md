<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumemeyer/watermarks-remover · page 7 Benchmarking and Evaluation · fetched 2026-11-28 -->

# Benchmarking and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coderabbit.yaml](.coderabbit.yaml)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/benchmark-full.sh](benchmarks/benchmark-full.sh)
- [benchmarks/corpus-large/beekeeping.txt](benchmarks/corpus-large/beekeeping.txt)
- [benchmarks/corpus-large/bicycle-maintenance.txt](benchmarks/corpus-large/bicycle-maintenance.txt)
- [docs/synthid-text-benchmark.md](docs/synthid-text-benchmark.md)
- [service/scripts/bench_synthid_text.py](service/scripts/bench_synthid_text.py)
- [service/scripts/requirements-semantic.txt](service/scripts/requirements-semantic.txt)
- [tests/test_bench_synthid_text.py](tests/test_bench_synthid_text.py)

</details>



The benchmarking and evaluation infrastructure measures the efficacy, cost, and semantic fidelity of Layer B statistical watermark removal [service/scripts/bench_synthid_text.py:2-29] (`rewrite_text.py`). Because statistical token-sampling watermarks (such as SynthID-text and KGW variants) are embedded across the generated document body rather than stored in metadata, their removal requires careful rewriting and rigorous evaluation metrics [docs/synthid-text-benchmark.md:3-16]. The evaluation subsystem uses reproducible, same-config MarkLLM detection to assess clear rates, score suppression, and lexical/semantic divergence [service/scripts/bench_synthid_text.py:20-22].

For details on the benchmark harness, orchestration loops, and metrics, see [bench_synthid_text.py Harness](#7.1). For details on the underlying corpus structure and shell drivers, see [Corpora and Benchmark Scripts](#7.2).

```mermaid
graph TD
    A["Natural Language Prompt"] --> B["MarkLLM Generation & Watermarking"]
    B --> C["Watermarked Artifact Corpus"]
    C --> D["bench_synthid_text.py Orchestrator"]
    D --> E["MarkLLMWorker JSON-lines Worker"]
    D --> F["rewrite_text.py Layer B Tactic Loop"]
    F --> G["SemanticEmbedder & Divergence Evaluation"]
    G --> H["Generated Metrics JSON / CSV / Report"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
    style G fill:#none,stroke:#333,stroke-width:2px
    style H fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1: Benchmark Harness Architecture linking natural language input generation to code execution paths in `bench_synthid_text.py`.*

Sources: `service/scripts/bench_synthid_text.py:1-29`, `docs/synthid-text-benchmark.md:1-18`

---

## 7.1. bench_synthid_text.py Harness

The benchmark harness orchestrated by `bench_synthid_text.py` automates the generation of watermarked corpora, runs removal variants or minimal-rewrite scans, and computes comprehensive quantitative metrics [service/scripts/bench_synthid_text.py:4-18]. It utilizes a persistent JSON-lines worker (`MarkLLMWorker`) to interface with MarkLLM detection routines without incurring high per-call model startup overhead, and optionally evaluates semantic divergence via `sentence-transformers` integration [docs/synthid-text-benchmark.md:21-32].

For deep technical details on variant specifications, strategy parsing, candidate selection loops, no-op guards, and report generation, see [bench_synthid_text.py Harness](#7.1).

Sources: `service/scripts/bench_synthid_text.py:1-107`, `tests/test_bench_synthid_text.py:1-40`, `docs/synthid-text-benchmark.md:1-127`

---

## 7.2. Corpora and Benchmark Scripts

Corpora and evaluation scripts under the `benchmarks/` directory provide standardized, factual prompts that serve as seeds for benchmark generation [benchmarks/README.md:3-6]. These include standard corpora, large supersets (`corpus-large/`), and specialized test sets (`corpus-polish/`) designed to test robust text handling across diverse domains [benchmarks/README.md:13-15]. Shell drivers such as `benchmark-smoke.sh` and `benchmark-full.sh` streamline automated, reproducible runs across multiple seeds and rewrite strategies [benchmarks/benchmark-full.sh:1-29].

```mermaid
graph TD
    A["benchmarks/corpus Directory"] --> B["benchmark-full.sh Script Driver"]
    B --> C["bench_synthid_text.py Execution"]
    C --> D["load_corpus() File Ingestion"]
    D --> E["aggregate() Statistical Metrics"]
    E --> F["out/bench-full/ Reports & CSVs"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
*Figure 2: Corpus Selection and Evaluation Pipeline mapping benchmark assets in `benchmarks/` to execution and aggregation functions.*

For details on corpus directory layouts, custom corpus integration, and shell execution drivers, see [Corpora and Benchmark Scripts](#7.2).

Sources: `benchmarks/README.md:1-22`, `benchmarks/benchmark-full.sh:1-29`, `service/scripts/bench_synthid_text.py:60-66`

---

