<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/Megatron-LM · page 1 Megatron Lite Overview · fetched 2026-11-22 -->

# Megatron Lite Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experimental/lite/README.md](experimental/lite/README.md)
- [experimental/lite/docs/runtime.md](experimental/lite/docs/runtime.md)
- [experimental/lite/examples/bench/README.md](experimental/lite/examples/bench/README.md)
- [experimental/lite/examples/bench/__init__.py](experimental/lite/examples/bench/__init__.py)
- [experimental/lite/examples/bench/scripts/run_qwen35_correctness_pair.sh](experimental/lite/examples/bench/scripts/run_qwen35_correctness_pair.sh)
- [experimental/lite/examples/bench/scripts/run_qwen35_pair.sh](experimental/lite/examples/bench/scripts/run_qwen35_pair.sh)
- [experimental/lite/megatron/lite/__init__.py](experimental/lite/megatron/lite/__init__.py)
- [experimental/lite/megatron/lite/runtime/__init__.py](experimental/lite/megatron/lite/runtime/__init__.py)
- [experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py](experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py)
- [experimental/lite/megatron/lite/runtime/contracts/__init__.py](experimental/lite/megatron/lite/runtime/contracts/__init__.py)
- [experimental/lite/megatron/lite/runtime/contracts/config.py](experimental/lite/megatron/lite/runtime/contracts/config.py)

</details>



Megatron Lite (`mlite`) is an experimental, agentic-native training runtime and model implementation layer for Megatron-LM. It is designed to provide high-performance training capabilities (speed-aligned with Megatron-Core) while maintaining a modular architecture that is easy for both humans and AI agents to navigate and modify.

The project serves as a prototype for **Agent Compose (`agent_compose`)**, with the long-term goal of merging validated features into the upstream NVIDIA Megatron-LM `dev` branch [README.md:3-9]().

### Relationship to Upstream and VERL
*   **Upstream Megatron-LM:** `mlite` tracks the `dev` branch of [Megatron-LM](https://github.com/NVIDIA/Megatron-LM/tree/dev) [README.md:13]().
*   **VERL Integration:** `mlite` provides the `MegatronLiteEngine` to VERL, enabling advanced features like MXFP4-QAT, DeepSeek-V4 support, and R3 router replay.
*   **Parity:** `mlite` achieves bitwise parity with Megatron-Core's distributed optimizer (`distopt`) path [experimental/lite/README.md:42-45]().

---

### Three-Layer Architecture

Megatron Lite is organized into three distinct layers to enforce separation of concerns and reviewable contracts [experimental/lite/README.md:37-39]().

| Layer | Description | Key Code Path |
| :--- | :--- | :--- |
| **Runtime** | Manages the training lifecycle, backend registration, and hardware orchestration. | `megatron.lite.runtime` |
| **Model** | Contains native model implementations (e.g., Qwen3.5, DeepSeek-V4) and weight protocols. | `megatron.lite.model` |
| **Primitive** | Reusable building blocks: parallel state, attention kernels, MoE dispatchers, and optimizers. | `megatron.lite.primitive` |

#### Architectural Data Flow
The following diagram illustrates how the `Runtime` uses `Model` implementations built from `Primitive` components.

**System Architecture Overview**
```mermaid
graph TD
    subgraph "Runtime Layer"
        A["create_runtime(RuntimeConfig)"] --> B["MegatronLiteRuntime"]
        B --> C["ModelHandle"]
    end

    subgraph "Model Layer"
        C --> D["ModelProtocol"]
        D --> E["Qwen3_5 / DeepSeek-V4"]
    end

    subgraph "Primitive Layer"
        E --> F["ParallelState"]
        E --> G["Attention / MoE Modules"]
        E --> H["Optimizers (FSDP2 / DistOpt)"]
    end

    [experimental/lite/megatron/lite/runtime/__init__.py:46-49]()
    [experimental/lite/megatron/lite/runtime/contracts/handle.py:1-22]()
```
**Sources:** [experimental/lite/README.md:57-68](), [experimental/lite/megatron/lite/runtime/__init__.py:46-49]()

---

### Runtime Backends

`mlite` supports multiple backends to facilitate performance benchmarking and parity validation [experimental/lite/examples/bench/README.md:3-10]().

*   **`mlite`**: The native Megatron Lite runtime.
*   **`mbridge`**: A reference backend backed by the legacy `mbridge` package, used for Megatron-Core `distopt` parity checks [experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py:79-82]().
*   **`bridge`**: The real Megatron-Bridge path, requiring the `megatron.bridge` package [experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py:1-20]().

**Backend Configuration Mapping**
```mermaid
graph LR
    subgraph "Configuration Space"
        RC["RuntimeConfig"] -- "backend='mlite'" --> MLC["MegatronLiteConfig"]
        RC -- "backend='mbridge'" --> BC["BridgeConfig"]
    end

    subgraph "Code Entity Space"
        MLC --> MLR["MegatronLiteRuntime"]
        BC --> MBR["MBridgeRuntime"]
        MLR --> MH["ModelHandle"]
        MBR --> MH
    end

    [experimental/lite/megatron/lite/runtime/contracts/config.py:73-86]()
    [experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py:79-82]()
```
**Sources:** [experimental/lite/megatron/lite/runtime/contracts/config.py:73-86](), [experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py:79-82]()

---

### Navigation Guide

This wiki is structured to mirror the codebase hierarchy. For detailed technical specifications, refer to the child pages:

#### [Getting Started & Repository Layout](#1.1)
Covers environment setup, the `PYTHONPATH` requirements, and the directory structure spanning `megatron/`, `examples/`, and `skills/`.
*   **Key topics:** `megatron.lite` import boundary, porting rules.
*   **See also:** [experimental/lite/README.md:70-74]()

#### [Core Concepts & Terminology](#1.2)
Defines the technical vocabulary used across the project.
*   **Key topics:** 5D Parallelism (`tp`, `pp`, `cp`, `ep`, `etp`), `PackedBatch`, `ModelBundle`, and `ParallelState`.
*   **See also:** [experimental/lite/megatron/lite/runtime/contracts/config.py:22-35]()

---
**Sources:**
- [README.md:1-13]()
- [experimental/lite/README.md:1-139]()
- [experimental/lite/megatron/lite/runtime/__init__.py:1-83]()
- [experimental/lite/megatron/lite/runtime/contracts/config.py:1-88]()
- [experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py:1-167]()

---

