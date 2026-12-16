<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/cpu_rec · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cpu_rec.py](cpu_rec.py)

</details>



`cpu_rec` is a statistical CPU architecture recognition tool designed to identify instruction sets within arbitrary binary blobs [README.md:2-3, cpu_rec.py:4-5]. Developed by Airbus [cpu_rec.py:8], it evaluates statistical properties of instruction byte sequences using Markov cross-entropy and Kullback-Leibler (KL) divergence against a pre-trained corpus of known architectures. It operates as a standalone command-line tool, a Python module via `which_arch()`, or an integrated plugin for `binwalk` [README.md:2-5, cpu_rec.py:6,63-65].

## Repository Layout

The repository is structured into core implementation scripts, the signature corpus, documentation, and CI automation pipelines.

```mermaid
graph TD
    Repo["cpu_rec Repository Root"] --> PyModule["cpu_rec.py"]
    Repo --> CEngine["cpu_rec.c"]
    Repo --> CorpusDir["cpu_rec_corpus/"]
    Repo --> DocDir["doc/"]
    Repo --> GitDir[".github/"]
    
    PyModule --> TData["TrainingData"]
    PyModule --> MCE["MarkovCrossEntropy"]
    PyModule --> FA["FileAnalysis"]
    PyModule --> BinMod["CPUStatisticalDiscovery"]
    
    CEngine --> CNgrams["count_ngrams"]
    CEngine --> CMain["main"]
    
    CorpusDir --> CorpusFiles["85 .corpus.xz Signatures"]
    DocDir --> SSTIC["cpu_rec_sstic_english.md"]
    GitDir --> Workflows["portability.yml & codeql.yml"]
```
Sources: `cpu_rec.py:1-965`, `README.md:1-156`

The primary components of the repository include:
- **`cpu_rec.py`**: The core Python implementation containing the training data parser (`TrainingData`), statistical model (`MarkovCrossEntropy`), sliding-window file analyzer (`FileAnalysis`), and `binwalk` integration module (`CPUStatisticalDiscovery`) [cpu_rec.py:91-965].
- **`cpu_rec.c`**: A high-performance native C implementation of the recognition engine offering faster signature generation and analysis [cpu_rec.c:1-250].
- **`cpu_rec_corpus/`**: A collection of 85 compressed (`.corpus.xz`) and raw signature files representing various instruction set architectures, endianness variants, and control profiles [README.md:78-80].
- **`doc/`**: Research materials, including the SSTIC 2017 presentation paper and slide decks detailing the methodology and evaluation [README.md:155-156].
- **`.github/`**: Continuous integration workflows, including CodeQL static analysis and multi-platform portability tests.

## High-Level Processing Pipeline

The architectural flow of the Python recognition engine chains data extraction, windowing, and probabilistic matching:

```mermaid
graph LR
    Input["Binary Blob / Executable"] --> Unpack["TrainingData.unpack_file()"]
    Unpack --> Window["FileAnalysis.sliding_window()"]
    Window --> Engine["MarkovCrossEntropy.compute_KL()"]
    Engine --> Deduce["FileAnalysis.deduce()"]
    Deduce --> Report["Architecture & Offset Output"]
```
Sources: `cpu_rec.py:108-163`, `cpu_rec.py:350-450`

## Child Pages

For detailed information on specific subsystems, consult the following child pages:

- **[Getting Started and Usage Modes](#1.1)** — Covers installation instructions, corpus placement, command-line interface flags (`-v`, `-f`, `-l`, `-d`), `binwalk` module setup under `$HOME/.config/binwalk/modules`, the Python `which_arch()` API, and expected performance and RAM utilization [README.md:7-76, cpu_rec.py:24-69].
- **[Interpreting Results and Limitations](#1.2)** — Details how to read offset, size, entropy, and architecture analysis outputs, the entropy threshold caveat (`entropy > 0.9` for encrypted or compressed blocks), Mach-O FAT multi-architecture handling, and known false positives such as OCaml bytecode or IA-64 chunks [README.md:92-152].

Sources: `README.md:1-156`, `cpu_rec.py:1-90`

---

