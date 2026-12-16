<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/cpu_rec · page 2 Recognition Engine (cpu_rec.py) · fetched 2026-11-16 -->

# Recognition Engine (cpu_rec.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu_rec.py](cpu_rec.py)

</details>



The core recognition engine of `cpu_rec` is implemented in `cpu_rec.py`. It provides statistical CPU architecture recognition for arbitrary binary blobs, operating either as a standalone CLI utility, a Python library via `which_arch()`, or as a plugin module for `binwalk` [cpu_rec.py:1-70](). The engine leverages n-gram frequency analysis and Kullback-Leibler (KL) divergence against a precompiled training corpus to identify machine instructions without relying on traditional disassemblers or header metadata [cpu_rec.py:43-55]().

Sources: `[cpu_rec.py:1-70]()`

## End-to-End Pipeline Overview

The pipeline coordinates container parsing, sliding window chunking, statistical profiling, and heuristic refinement. When an input file or byte stream is provided, `TrainingData` unpacks and extracts relevant text sections [cpu_rec.py:108-141](). The recognition engine then scans the data using `FileAnalysis` over variable window sizes, applying `MarkovCrossEntropy` models to compute cross-entropy scores against known architectures [cpu_rec.py:43-55]().

```mermaid
graph TD
    subgraph "Container Layer"
        A["Raw Binary / File"] --> B["TrainingData.unpack_file()"]
        B --> C["TrainingData.extract_section_elfesteem()"]
    end
    subgraph "Analysis Layer"
        C --> D["FileAnalysis.sliding_window()"]
        D --> E["MarkovCrossEntropy.predict()"]
    end
    subgraph "Decision Layer"
        E --> F["FileAnalysis.deduce()"]
        F --> G["which_arch() / CPUStatisticalDiscovery"]
    end
```
Sources: `[cpu_rec.py:43-55]`, `[cpu_rec.py:91-141]()`

## 2.1 Statistical Model: N-grams and KL Divergence

The statistical backend evaluates instruction byte patterns using bigram and trigram frequency distributions. By smoothing frequency counts with a base parameter (`base_count`), the model computes Kullback-Leibler divergence and cross-entropy against trained corpus profiles to score candidate instruction sets robustly against noise and varying operand structures.

For details, see [Statistical Model: N-grams and KL Divergence](#2.1).

Sources: `[cpu_rec.py:1-70]()`

## 2.2 File Analysis: Sliding Window, Heuristics, Merging

To handle mixed files, firmware images, and binaries with data sections, `FileAnalysis` employs sliding windows ranging from `0x40` to `0x1000` bytes. It combines bigram and trigram agreement checks with architecture-specific heuristics to merge adjacent scoring blocks and isolate valid executable code chunks.

For details, see [File Analysis: Sliding Window, Heuristics, Merging](#2.2).

Sources: `[cpu_rec.py:43-55]()`

## 2.3 Input Unpacking and Container Parsing

Before statistical evaluation, input files often require preprocessing. The `TrainingData` class handles decompression of `xz` and `gzip` streams, parsing of Intel HEX and C-Kermit HEX formats [cpu_rec.py:143-163](), and extraction of executable `.text` sections from container formats (`ELF`, `PE`, `Mach-O`, `COFF`) using either `elfesteem` or `lief` [cpu_rec.py:51-59]().

For details, see [Input Unpacking and Container Parsing](#2.3).

Sources: `[cpu_rec.py:51-59]`, `[cpu_rec.py:91-163]()`

## 2.4 Binwalk Integration

When integrated with firmware analysis frameworks, `cpu_rec` registers as a custom binwalk module (`CPUStatisticalDiscovery`). Activated via the `-%/--markov` CLI switch, it scans binary blocks within firmware images, computes per-block Shannon entropy, and reports identified CPU architectures alongside offset locations.

For details, see [Binwalk Integration](#2.4).

Sources: `[cpu_rec.py:34-42]()`

## 2.5 Training Data Loading and stats.pick Cache

Corpus management involves loading signature files, reading raw training corpora, building default distributions, and caching compiled statistics in `stats.pick` for fast startup. Utilities such as `load_training()`, `read_corpus()`, and corpus dumping flags (`-d`) manage the lifecycle of training data [cpu_rec.py:24-69]().

For details, see [Training Data Loading and stats.pick Cache](#2.5).

Sources: `[cpu_rec.py:24-69]()`

---

