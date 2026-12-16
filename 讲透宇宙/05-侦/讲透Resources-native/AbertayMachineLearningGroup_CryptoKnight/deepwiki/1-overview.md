<!-- source: DeepWiki mcp.deepwiki.com · repo AbertayMachineLearningGroup/CryptoKnight · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [crypto.py](crypto.py)
- [knight.py](knight.py)

</details>



CryptoKnight is an automated framework designed for the generation and deep-learning classification of compiled cryptographic primitives [README.md:1-3](). By leveraging Intel Pin dynamic binary instrumentation [README.md:1-3]() and PyTorch-based deep convolutional neural networks (DCNN), CryptoKnight bridges the gap between binary analysis and cryptographic identification. It procedurally generates synthetic C programs implementing various cryptographic algorithms (e.g., AES, Blowfish, RC4, MD5, RSA) [README.md:22()], compiles them into binaries [crypto.py:43-46](), traces their execution via a custom Intel Pin tool (`CryptoTrace.so`) [crypto.py:52](), featurizes the dynamic traces [Track.hpp], and trains a classification model to identify the underlying primitives [crypto.py:83]().

## High-Level Pipeline

The CryptoKnight pipeline orchestrates several distinct phases, transitioning from high-level cryptographic specifications to low-level binary analysis and neural network classification.

```mermaid
graph TD
    subgraph "Generation Phase"
        A[DataConfigPool] -->|consumes| B[GenerateClass]
    end
    subgraph "Compilation & Tracing"
        B -->|emits Makefile| C[CompileBinaries]
        C -->|executes binary| D[CryptoTracePintool]
    end
    subgraph "Classification"
        D -->|outputs features| E[DCNNClassifier]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: CryptoKnight execution pipeline linking configuration, generation, instrumentation, and classification code entities.*

Sources: `crypto.py:41-56`, `src/generate.py:Generate`, `pin_tool/source/tools/CryptoKnight/Trace.cpp`, `src/Model/dcnn.py`

1. **Generation (`src/generate.py`)**: Fabricates source files and Makefiles from JSON templates and cryptographic parameter pools.
2. **Compilation (`crypto.py`)**: Compiles generated C code into standalone executable binaries (`.exe`) [crypto.py:43-46]().
3. **Tracing (`pin_tool/.../Trace.cpp`)**: Executes binaries under Intel Pin control using the `CryptoTrace.so` pintool to capture basic blocks, memory writes, and Shannon entropy [crypto.py:52-53]().
4. **Featurization (`Track.hpp` / `Track.cpp`)**: Encodes instruction traces and basic block metrics into structured distribution feature vectors.
5. **Classification (`src/Model/dcnn.py`)**: Trains and evaluates a PyTorch DCNN model on the generated distribution matrices [crypto.py:83]().

Sources: `README.md:1-3`, `crypto.py:41-86`, `src/generate.py`

## Repository Layout

The CryptoKnight repository is organized into core functional modules:
* `crypto.py`: Primary orchestration script for distribution generation, compilation, analysis, and model training [crypto.py:92-188]().
* `knight.py`: Assessment entrypoint for single-binary prediction and distribution evaluation [knight.py:21-132]().
* `src/`: Python source directory containing procedural generation (`generate.py`), environment setup (`setup.py`), UI banners (`title.py`), and the PyTorch model (`Model/`) [crypto.py:10-12]().
* `pin_tool/`: Intel Pin workspace housing the `CryptoTrace` dynamic instrumentation tool (`Trace.cpp`, `Track.hpp`) [crypto.py:52]().
* `data/`: Configuration schemas (`config/`), fabrication templates (`fab/`), RSA certificates (`certs/`), and distribution datasets (`dist/`) [crypto.py:15-20]().

Sources: `crypto.py:14-22`, `knight.py:12-15`

## Getting Started & Environment Setup

To initialize the CryptoKnight environment, install system packages (such as `python-pip`, `python-tk`, `libssl-dev`, and PyTorch dependencies), and execute the setup routines [README.md:5-9](). The setup script automatically downloads and extracts Intel Pin into `pin_tool/` and compiles the `CryptoTrace` pintool [README.md:8]().

For details, see [Getting Started & Environment Setup](#1.1).

Sources: `README.md:5-9`, `crypto.py:96-110`, `knight.py:27-41`

## Command-Line Entrypoints

CryptoKnight provides two primary command-line interfaces: `crypto.py` for batch generation and model training via distribution scales (`-d / --dist`, `--tune`) [crypto.py:92-97](), and `knight.py` for single-binary classification (`-p / --predict`) and evaluation (`-e / --evaluate`) [knight.py:21-28](). Both entrypoints handle signal interception [crypto.py:24-27](), terminal state management [crypto.py:143](), and execution progress rendering.

For details, see [Command-Line Entrypoints](#1.2).

Sources: `crypto.py:92-97`, `knight.py:21-28`

---

