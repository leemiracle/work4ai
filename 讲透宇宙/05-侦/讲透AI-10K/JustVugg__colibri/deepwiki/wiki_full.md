# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/coli](c/coli)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/media/colibri-atlas.png](docs/media/colibri-atlas.png)
- [docs/media/colibri-brain.png](docs/media/colibri-brain.png)
- [docs/media/colibri-dashboard.png](docs/media/colibri-dashboard.png)
- [docs/media/colibri-metrics.png](docs/media/colibri-metrics.png)
- [docs/media/colibri-mobile.png](docs/media/colibri-mobile.png)
- [docs/metal.md](docs/metal.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



**colibrì** is a lightweight inference engine designed to run frontier **Mixture-of-Experts (MoE)** models—ranging from **744B (GLM-5.2)** to **2.8T (Kimi K3)** parameters—on consumer-grade and heterogeneous hardware [README.md:16-23](). It treats storage (NVMe), RAM, and VRAM as a single managed inference hierarchy, allowing massive models to run on machines with as little as 25 GB of RAM [README.md:18-19](), [c/coli:4]().

The project is written in pure C with zero engine dependencies, focusing on efficiency, portability, and faithful architectural implementation of state-of-the-art models [README.md:17-18]().

## Design Philosophy

The core premise of colibrì is that while a model like GLM-5.2 has 744 billion parameters, only a small fraction is activated per token. By treating memory as a multitier hierarchy, colibrì removes proprietary hardware dependencies [README.md:72-75]().

### Core Strategies
*   **AI Memory Multitiering**: VRAM, RAM, and NVMe are placement tiers for the same weights. Limited fast memory changes inference speed, not model semantics [README.md:18-19](), [README.md:32-37]().
*   **Resident vs. Streaming Weights**: The engine splits models into resident parts (embeddings, attention, shared experts) that stay in RAM/VRAM, and routed experts that reside on disk and are streamed on demand [README.md:93-94](), [docs/cuda.md:3-6]().
*   **Weight JIT & Expert Cache**: Measured routing heat drives a per-layer LRU cache, a learned pinned hot-store (`.coli_usage`), and one-layer-ahead prefetching [README.md:95-98](), [docs/vulkan.md:47]().
*   **Heterogeneous Execution**: CPU, CUDA, Metal, and Vulkan backends share one runtime and can be combined to overlap compute and I/O [README.md:103-105](), [docs/vulkan.md:3-7]().
*   **Lossless Speculation**: Native Multi-Token Prediction (MTP), n-gram fallbacks, and grammar-forced drafts (GBNF) generate multiple tokens per forward pass without sacrificing quality [README.md:110-112](), [docs/grammar-draft.md:10-19]().

### System Architecture to Code Mapping

The following diagram maps the logical components of the colibrì system to their respective implementations.

**System Entity Mapping**
```mermaid
graph TD
    subgraph ["User Interface & Orchestration"]
        [CLI_Entry] --> ["c/coli (Python Wrapper)"]
        ["c/coli (Python Wrapper)"] --> [Resource_Planner]
        [Resource_Planner] --> ["resource_plan.py"]
        ["c/coli (Python Wrapper)"] --> [API_Server]
        [API_Server] --> ["openai_server.py"]
    end

    subgraph ["Inference Engines (C)"]
        [GLM_Core] --> ["c/colibri.c"]
        [Kimi_Core] --> ["c/kimi_k3.c"]
        [Inkling_Core] --> ["c/inkling.c"]
        [OLMoE_Core] --> ["c/olmoe.c"]
        [Backends] --> ["backend_cuda.cu"]
        [Backends] --> ["backend_metal.mm"]
        [Backends] --> ["backend_vulkan.c"]
    end

    subgraph ["Shared C Headers"]
        [Engine_Core] --> ["st.h (Safetensors I/O)"]
        [Engine_Core] --> ["tok.h (BPE Tokenizer)"]
        [Engine_Core] --> ["quant.h (SIMD Kernels)"]
        [Engine_Core] --> ["sample.h (Sampling)"]
    end

    [CLI_Entry] -- "Subprocess" --> [GLM_Core]
    [API_Server] -- "Serve Protocol" --> [GLM_Core]
```
Sources: [README.md:21-23](), [c/coli:1-16](), [docs/ENVIRONMENT.md:9-18](), [docs/vulkan.md:3-7]()

## Repository Structure

The repository separates high-performance C inference engines from Python-based tooling for model preparation and user interaction.

| Category | Key Files | Responsibility |
| :--- | :--- | :--- |
| **Engines** | `c/colibri.c`, `c/kimi_k3.c`, `c/inkling.c` | Model-specific forward passes, MoE routing, and layer logic [docs/ENVIRONMENT.md:13-18](). |
| **Backends** | `backend_cuda.cu`, `backend_metal.mm`, `backend_vulkan.c` | GPU acceleration for resident weights and expert math [docs/cuda.md:1-6](), [docs/metal.md:3-7](), [docs/vulkan.md:3-7](). |
| **CLI** | `c/coli` | Primary entry point for `chat`, `serve`, `plan`, and `doctor` [c/coli:6-15](). |
| **Tooling** | `convert_fp8_to_int4.py`, `download_glm52.py` | Quantization pipeline and model acquisition [c/coli:14](). |
| **Planning** | `resource_plan.py`, `doctor.py` | Hardware discovery and memory budget allocation [c/coli:10-12](). |

For a comprehensive file-by-file breakdown, see [Repository Layout](#1.2).

## Data Flow: From Disk to Token

The diagram below illustrates how weights are handled during a single inference step.

**Inference Data Flow**
```mermaid
flowchart LR
    subgraph ["Storage Hierarchy"]
        [Experts_int4]
        [Dense_Weights_int4]
    end

    subgraph ["Placement Tiers"]
        [VRAM_Hot]
        [RAM_Warm]
        [Disk_Cold]
    end

    subgraph ["C Engine Subsystems"]
        [Router] --> [Batch_Union]
        [Batch_Union] --> [Expert_Loader]
        [Expert_Loader] --> [LRU_ecache]
        [LRU_ecache] --> [Dequant_Kernels]
        [Dequant_Kernels] --> [MatMul]
    end

    [Dense_Weights_int4] -- "Resident" --> [RAM_Warm]
    [Experts_int4] -- "Streaming" --> [Disk_Cold]
    [Disk_Cold] -- "O_DIRECT / pread" --> [Expert_Loader]
    [VRAM_Hot] -- "Resident Pipeline" --> [MatMul]
```
Sources: [README.md:93-102](), [docs/cuda.md:3-6](), [docs/vulkan.md:47-49](), [docs/grammar-draft.md:23-29]()

## Getting Started

To run colibrì, you need an engine binary and a compatible model (e.g., GLM-5.2 in `int4` format). The `coli` CLI automates hardware discovery and resource planning to ensure the model fits your specific system [c/coli:10-11](), [README.md:196-197]().

For step-by-step instructions, see [Getting Started](#1.1).

## Child Sections

*   **[Getting Started](#1.1)**: Prerequisites (RAM, NVMe, OS), building from source, downloading the model, and launching your first session.
*   **[Repository Layout](#1.2)**: A concise map of every file in the repository and their roles.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [c/autotune.py](c/autotune.py)
- [c/coli](c/coli)
- [c/tests/test_autotune.py](c/tests/test_autotune.py)
- [c/tests/test_inkling_prefix_serve.py](c/tests/test_inkling_prefix_serve.py)
- [c/tools/oracle-requirements.txt](c/tools/oracle-requirements.txt)
- [docs/SETTINGS.md](docs/SETTINGS.md)
- [docs/quickstart.md](docs/quickstart.md)

</details>



This page provides a comprehensive guide for setting up and running **colibrì**, a pure C inference engine designed to run frontier-class Mixture-of-Experts (MoE) models like **GLM-5.2 (744B)**, **Inkling (975B)**, and **Kimi K3 (2.8T)** on consumer-grade hardware. The core philosophy of colibrì is to enable immense model execution by treating storage, RAM, and VRAM as a single managed memory hierarchy, streaming routed experts from high-speed storage (NVMe) while keeping dense components resident. [README.md:16-19](), [README.md:21-23]()

## Hardware Prerequisites

The engine is designed for x86-64 Linux, Windows (via UCRT64/MinGW or prebuilt binaries), and macOS (Apple Silicon). Performance is primarily bound by disk I/O and RAM capacity. [docs/quickstart.md:3-5]()

| Component | Minimum Requirement | Recommended | Role in Engine |
| :--- | :--- | :--- | :--- |
| **RAM** | ~16 GB | 24 GB+ | Stores dense weights (~9.9 GB for GLM-5.2) and expert cache. [docs/quickstart.md:18](), [README.md:42]() |
| **Storage** | ~380 GB | Gen4/Gen5 NVMe | Stores the int4 model; streaming speed = token speed. [docs/quickstart.md:19]() |
| **OS** | Linux, Win 10/11, macOS | Any | Host for the C engine and Python tooling. [docs/quickstart.md:20]() |
| **Compiler** | GCC / Clang | GCC 13+ | Required only if building from source. [docs/quickstart.md:21]() |

### Performance Expectations
*   **Resident RAM:** Approximately 9.9 GB is required for the "dense" portion of GLM-5.2 (embeddings, attention, shared experts). [README.md:42]()
*   **Speculative Decoding:** Uses MTP (Multi-Token Prediction) via GLM-5.2 layer 78 to achieve higher throughput. [README.md:110-111]()
*   **Disk Throughput:** On a disk-bound machine, the engine uses `O_DIRECT` and asynchronous prefetching to minimize latency. [README.md:101-102]()

Sources: [README.md:16-45](), [docs/quickstart.md:14-25]()

---

## Installation Options

### Option A: Prebuilt Release (Fastest)
1.  Download the archive for your OS (e.g., `colibri-v1.1.0-linux-x86_64.tar.gz`) from the [Releases page](https://github.com/JustVugg/colibri/releases). [docs/quickstart.md:30-32]()
2.  Unpack and ensure Python 3 is installed. [docs/quickstart.md:33-35]()
3.  The `coli` launcher will automatically find the engine binary (`colibri` or `colibri.exe`) in the same folder or in `libexec/colibri`. [c/coli:70-87]()

### Option B: Building from Source
Building from source allows for `ARCH=native` optimizations, unlocking specific vector instructions (AVX-512, AMX, etc.) for your CPU. [docs/quickstart.md:42-44]()

*   **Linux (Ubuntu/Debian):** `sudo apt install build-essential git python3`. [docs/quickstart.md:52-55]()
*   **macOS:** `xcode-select --install` and `brew install libomp git python`. [docs/quickstart.md:110-111]()
*   **Windows:** Install [MSYS2](https://www.msys2.org/) and use the **UCRT64** shell: `pacman -S --needed mingw-w64-ucrt-x86_64-gcc make git python`. [docs/quickstart.md:100-105]()

Run the setup script to build and verify:
```bash
cd colibri/c
./setup.sh
```
This invokes the `Makefile` and runs a 32-position self-test to ensure mathematical correctness. [docs/quickstart.md:118-125]()

### System Build and Verification Flow
```mermaid
graph TD
    Start["./setup.sh"] --> Env["Check GCC & OpenMP"]
    Env --> Make["make colibri ARCH=native"]
    Make --> Binary["c/colibri binary"]
    Binary --> Test{"Tiny Oracle Present?"}
    Test -- Yes --> RunTest["colibri test-c"]
    RunTest --> Compare["Compare vs ref_glm.json"]
    Compare --> Done["System Ready"]
    Test -- No --> Done

    subgraph "Code Entities"
        Make -- "uses" --> M["c/Makefile"]
        Binary -- "source" --> G["c/colibri.c"]
        RunTest -- "logic" --> T["c/tests/test_idot.c / c/tests/test_st.c"]
    end
```
Sources: [docs/quickstart.md:118-134](), [.github/workflows/ci.yml:15-18](), [c/coli:14-15]()

---

## Model Acquisition

### 1. Download Pre-converted Model
The easiest path is downloading a ready-made **int4-g64** (group-scaled) container from Hugging Face. Group-scaling is critical for maintaining the 744B model's quality. [docs/quickstart.md:142-147]()

### 2. Manual Conversion (Disk-Safe)
If you have the FP8 source or want to convert yourself, use the `coli convert` command. It downloads shards one-by-one, converts them, and deletes the source to stay within a ~380 GB disk footprint. [docs/quickstart.md:162-171]()

```bash
./coli convert --model /path/to/nvme/glm52_i4
```

The converter supports several bit-widths and handles the extraction of the MTP speculative-draft head. [docs/SETTINGS.md:67-75]()

---

## Launching the First Session

Use the `coli` Python wrapper to launch the interactive chat. It handles subprocess communication, resource planning, and provides a formatted terminal UI. [c/coli:6-15]()

```bash
COLI_MODEL=/path/to/glm52_i4 ./coli chat --ram 24
```

### CLI to Engine Data Flow
The Python `coli` script acts as a supervisor for the C `colibri` engine, communicating via `stdin`/`stdout` using specific sentinels. [c/coli:94-95]()

```mermaid
sequenceDiagram
    participant U as User
    participant P as c/coli (Python)
    participant E as c/colibri (C Engine)
    participant D as NVMe (Shards)

    U->>P: coli chat --ram 24
    P->>E: spawn subprocess (GLM)
    E->>D: st_init() & model_init()
    D-->>E: mmap() weights
    E-->>P: READY sentinel
    P->>U: "✓ ready in 32s"
    U->>P: "Explain MoE"
    P->>E: Send text
    loop Inference
        E->>D: pread() routed experts
        E->>E: Forward Pass (MLA + MoE)
        E-->>P: STAT lines + Token
        P->>U: Streamed Markdown
    end
    E-->>P: END sentinel
```
Sources: [c/coli:94-95](), [c/coli:181-185](), [README.md:39-45](), [docs/quickstart.md:177-185]()

### Key Settings & Performance Tuning
*   `COLI_MODEL`: Path to the converted model directory. [c/coli:18]()
*   `--ram N`: Sets the RAM budget in GB for the expert working set. [docs/SETTINGS.md:37]()
*   `COLI_MODEL_MIRROR`: Path to a second copy of the model on a different SSD to double bandwidth via dual-drive streaming. [c/coli:19-21]()
*   `coli tune`: Runs a measured, quality-preserving execution sweep to find the fastest `OMP_NUM_THREADS` and `PIPE` settings for your hardware. [c/autotune.py:1-7](), [docs/SETTINGS.md:25]()

Sources: [c/coli:17-26](), [docs/SETTINGS.md:34-50](), [c/autotune.py:31-35]()

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.editorconfig](.editorconfig)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GPU_BACKENDS.md](GPU_BACKENDS.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [c/coli](c/coli)
- [c/tests/README_efficiency.md](c/tests/README_efficiency.md)
- [c/tests/test_efficiency_report.py](c/tests/test_efficiency_report.py)
- [c/tests/test_inefficiency.py](c/tests/test_inefficiency.py)
- [c/tests/test_v4_cli.py](c/tests/test_v4_cli.py)
- [c/tests/test_v4_ownership.c](c/tests/test_v4_ownership.c)
- [c/tools/clean.py](c/tools/clean.py)
- [c/tools/efficiency.py](c/tools/efficiency.py)
- [c/tools/run_tests.py](c/tools/run_tests.py)
- [colibri/__init__.py](colibri/__init__.py)
- [colibri/_version.py](colibri/_version.py)
- [colibri/cli.py](colibri/cli.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a technical map of the **colibrì** repository. The system is split into three primary layers: a high-performance **C Inference Engine** (the core), **Python Tooling** (for model conversion, planning, and evaluation), and **Web/Desktop Interfaces** (for visualization and interaction).

The design philosophy prioritizes a "tiny engine" for an "immense model," where the C engine handles the heavy lifting of streaming 744B parameters via `O_DIRECT` and SIMD kernels, while Python manages the complex logic of hardware planning and multi-terabyte checkpoint conversion.

## System Architecture Overview

The following diagram illustrates the relationship between the major components and how they map to specific files in the repository.

### Component Mapping: Natural Language to Code Entities
```mermaid
graph TD
    subgraph "User Interface & API"
        CLI["c/coli (Python CLI)"] -- "launches" --> ENGINE["c/colibri.c (Engine)"]
        CLI -- "serves" --> SRV["c/openai_server.py"]
        SRV -- "visualizes" --> WEB["dist/web/ (React)"]
        CLI -- "wraps" --> TAURI["src-tauri/ (Desktop App)"]
    end

    subgraph "Inference Engines (C)"
        ENGINE -- "GLM-5.2" --> ENGINE
        INK["c/inkling.c"] -- "975B MoE" --> INK
        KIMI["c/kimi_k3.c"] -- "2.8T MoE" --> KIMI
        DSV4["c/deepseek_v4.c"] -- "284B Flash" --> DSV4
        OLMOE["c/olmoe.c"] -- "Validation" --> OLMOE
    end

    subgraph "Backend & Hardware"
        ENGINE -- "CPU SIMD" --> Q["c/quant.h"]
        ENGINE -- "NVIDIA/AMD" --> CUDA["c/backend_cuda.cu"]
        ENGINE -- "Apple Silicon" --> METAL["c/backend_metal.mm"]
        ENGINE -- "I/O" --> ST["c/st.h"]
    end

    subgraph "Orchestration"
        PLAN["c/resource_plan.py"] -- "configures" --> ENGINE
        DOC["c/doctor.py"] -- "validates" --> SHARDS["Model Shards (.safetensors)"]
    end
```
**Sources:** [c/coli:1-25](), [c/coli:149-155](), [README.md:16-24](), [c/tests/test_v4_cli.py:45-51]()

---

## Core Inference Engine (`c/`)

The C implementation is designed to be minimal and dependency-free, relying on standard system libraries and OpenMP for parallelism.

| File | Role | Key Functions / Structs |
|:---|:---|:---|
| `colibri.c` | **Main Engine**. Implements the GLM-5.2 forward pass, expert streaming, and speculative decoding. | `forward()`, `spec_decode()`, `expert_load()`, `Model` |
| `deepseek_v4.c` | **DeepSeek V4 Engine**. Specialized implementation for the V4 Flash model architecture. | `coli_v4_engine_open()`, `coli_v4_engine_destroy()` |
| `quant.h` | **Quantization Kernels**. SIMD-accelerated dequantization for INT4, INT8, IQ3, and MXFP4. | `dot_i8i8()`, `dot_i4i8()`, `QT` |
| `st.h` | **Safetensors Reader**. Handles shard indexing and high-speed `O_DIRECT` asynchronous disk I/O. | `st_init()`, `st_read_f32()`, `st_prefetch()` |
| `tok.h` | **Tokenizer**. Implements byte-level BPE with cl100k-style regex and Unicode support. | `tok_encode()`, `tok_decode()`, `tok_load()` |
| `backend_cuda.cu` | **CUDA/HIP Backend**. GPU expert backend compiled for NVIDIA (nvcc) or AMD (hipcc). | `coli_cuda_init()`, `pipe_gemm()` |
| `backend_loader.c` | **Windows DLL Loader**. Decouples the MinGW host from MSVC-compiled GPU backends. | `coli_cuda_load_dll()`, `coli_hip_load_dll()` |
| `compat.h` | **Platform Shim**. Maps OS-specific features (like `O_DIRECT` or `pread`) across Linux, macOS, and Windows. | `compat_open_direct()`, `compat_meminfo()` |

### Data Flow: Expert Streaming & Placement
The following diagram traces how the engine manages the memory hierarchy defined in `resource_plan.py`.

```mermaid
sequenceDiagram
    participant P as c/resource_plan.py
    participant E as c/colibri.c (Engine)
    participant B as c/backend_cuda.cu
    participant S as c/st.h (Safetensors)
    participant D as NVMe Disk

    P->>E: Plan (VRAM=Hot, RAM=Warm, Disk=Cold)
    E->>B: Load Resident Layers (VRAM)
    Note over E: Token Generation Starts
    E->>E: PILOT Thread looks ahead to next layer
    E->>S: st_prefetch(expert_id)
    S->>D: O_DIRECT read (Async)
    E->>E: Check ECache (RAM)
    Note over E: If Cache Miss
    D-->>E: Load into ESlot (RAM)
    E->>E: MatMul (CPU/SIMD)
```
**Sources:** [README.md:93-106](), [c/coli:18-25](), [GPU_BACKENDS.md:3-13]()

---

## Tooling and Automation

Python is used for pre-computation, model management, and the user interface. It is not required during the actual C inference forward pass.

### Model Conversion & Management
*   **`c/convert_fp8_to_int4.py`**: The primary pipeline for transforming HuggingFace FP8 weights into optimized formats (INT4, INT8, IQ3, E8).
*   **`c/resource_plan.py`**: Analyzes system hardware (VRAM, RAM, Disk) to create an optimal execution plan [c/coli:10]().
*   **`c/doctor.py`**: A diagnostic suite that validates model shards, tensor layouts, and binary compatibility [c/coli:12]().
*   **`c/tools/make_glm_oracle.py`**: Generates a tiny random GLM-5.2 fixture for regression testing [CONTRIBUTING.md:8-10]().

### User Interface & API
*   **`c/coli`**: The main entry point script. It wraps the C binary and provides subcommands like `chat`, `serve`, `plan`, and `doctor` [c/coli:6-15]().
*   **`c/openai_server.py`**: An OpenAI-compatible API server that manages the engine lifecycle and generation scheduling.
*   **`c/tools/efficiency.py`**: Harness for parsing engine telemetry (tok/s, PROFILE phases, CUDA tier utilization) [c/tools/efficiency.py:1-21]().

### Alternative Engines
*   **`c/olmoe.c`**: Reference implementation used for initial MoE validation [c/coli:153]().
*   **`c/inkling.c`**: Inference engine for the 975B hybrid MoE architecture [c/coli:151]().
*   **`c/kimi_k3.c`**: Inference engine for the 2.8T Kimi K3 model [c/coli:152]().

---

## Build and Test System

The repository uses a central `Makefile` and a suite of Python-driven tests to ensure stability across platforms.

| File / Directory | Description |
|:---|:---|
| `Makefile` | Root Makefile that delegates to `c/Makefile` for engine builds. |
| `c/Makefile` | Handles platform detection (Linux/Darwin/Windows), SIMD feature detection, and GPU flags (`CUDA=1`, `HIP=1`, `METAL=1`). |
| `c/tests/` | Contains C unit tests (`test_v4_ownership.c`) and Python regression tests. |
| `c/tests/test_inefficiency.py` | Gates CI by asserting on throughput floors and telemetry accuracy using the `glm_tiny` fixture [c/tests/test_inefficiency.py:1-16](). |
| `c/tools/run_tests.py` | Cross-platform test runner for C binaries [c/tools/run_tests.py:1-7](). |
| `c/tools/clean.py` | Portable cleanup script used by `make clean` [c/tools/clean.py:1-6](). |

**Sources:** [Makefile:1-4](), [c/Makefile:1-10](), [c/tests/test_inefficiency.py:34-47](), [GPU_BACKENDS.md:16-20]()

---

# Page: CLI and User Interface

# CLI and User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/autotune.py](c/autotune.py)
- [c/coli](c/coli)
- [c/tests/test_autotune.py](c/tests/test_autotune.py)
- [docs/SETTINGS.md](docs/SETTINGS.md)
- [docs/quickstart.md](docs/quickstart.md)

</details>



The `coli` utility is the primary Python-based entry point for interacting with the **colibrì** engine. It provides a unified command-line interface for model execution, conversion, diagnostics, and build management. The CLI treats VRAM, RAM, and storage as one managed memory hierarchy [README.md:32-37](), abstracting the complexities of the underlying C engines (`colibri.c`, `inkling.c`, `kimi_k3.c`, `olmoe.c`, `deepseek_v4.c`) while providing a rich Terminal User Interface (TUI) and a React-based web dashboard.

## CLI Subcommands

The `coli` script uses a subcommand architecture to handle different stages of the model lifecycle. It automatically detects the appropriate engine binary based on the model architecture found in `config.json` [c/coli:140-155]().

| Command | Purpose |
| :--- | :--- |
| `chat` | Launches an interactive REPL session with persistent model loading [c/coli:6](). |
| `serve` | Starts the OpenAI-compatible HTTP API server (`openai_server.py`) [c/coli:7](). |
| `run` | Executes a single one-shot generation for a provided prompt [c/coli:8](). |
| `info` | Displays system status, RAM availability, and model configuration [c/coli:9](). |
| `plan` | Shows the computed Disk / RAM / VRAM resource placement plan [c/coli:10](). |
| `doctor` | Runs installation and execution-plan health diagnostics [c/coli:12](). |
| `tune` | Measures and saves the fastest quality-preserving execution profile for the machine [c/coli:25](). |
| `bench` | Executes quality benchmarks like MMLU or HellaSwag [c/coli:13](). |
| `convert` | Orchestrates the FP8 to INT4 streaming conversion pipeline [c/coli:14](). |

Sources: [c/coli:6-15](), [c/coli:140-155](), [docs/SETTINGS.md:19-30]()

## User Interface and Rendering

The interface is designed for high-readability streaming on consumer hardware. It includes a custom TUI, a web-based dashboard, and a native desktop shell.

### Terminal UI and MDStream
The CLI features a custom markdown-aware state machine to render model responses in real-time.
*   **Sprite Art:** Displays a pixel-art colibrì banner using ANSI colors [c/coli:110-138]().
*   **MDStream Renderer:** Handles real-time formatting of markdown elements like code fences, bold text, and headers to ensure the terminal remains readable during 744B model streaming.
*   **Subprocess Protocol:** Python communicates with the C engine using `READY` and `END` byte sequences (`\x01\x01READY\x01\x01\n`) to synchronize the UI state with the inference loop [c/coli:94-95]().

### Web Dashboard and Desktop App
Running `coli serve` or `coli web` launches a React-based dashboard that provides visual telemetry.
*   **Brain Canvas:** A live visualization of all 19,456 experts, showing storage tiers and routing heat [README.md:57-61]().
*   **Expert Atlas:** A 3-D galaxy view of expert topic affinities (e.g., poetry, law, SQL) [README.md:64-68]().
*   **Hardware Panel:** Real-time monitoring of VRAM/RAM/Disk tiers and token metrics [README.md:50-54]().
*   **Tauri Shell:** The web UI is also packaged as a native desktop application using Tauri v2.

## System Integration

The CLI bridges high-level user intent to low-level engine execution and hardware orchestration.

**Figure 1: Command Execution and Engine Selection**
```mermaid
graph TD
    "User_Input" --> "coli_Python"
    "coli_Python"["c/coli"] --> "Subcommand_Logic"
    
    "Subcommand_Logic" -- "chat/run/serve" --> "Resource_Planner"
    "Resource_Planner" --> "resource_plan_py"["resource_plan.py"]
    "resource_plan_py" --> "Env_Vars"
    
    "Env_Vars" --> "Engine_Launcher"
    "Engine_Launcher" -- "GLM-5.2" --> "colibri_C"["colibri.c"]
    "Engine_Launcher" -- "Inkling" --> "inkling_C"["inkling.c"]
    "Engine_Launcher" -- "Kimi_K3" --> "kimi_k3_C"["kimi_k3.c"]
    "Engine_Launcher" -- "DeepSeek_V4" --> "deepseek_v4_C"["deepseek_v4.c"]
    
    "colibri_C" --> "READY_END_Protocol"
    "READY_END_Protocol"["READY/END sentinels"] --> "MDStream_Renderer"
```
Sources: [c/coli:140-155](), [c/coli:94-95](), [README.md:21-23]()

**Figure 2: User Interface to Engine Mapping**
```mermaid
graph LR
    subgraph "Frontend_Space"
        "Web_Dashboard" -- "HTTP/JSON" --> "openai_server_py"["openai_server.py"]
        "coli_chat"["coli chat"] -- "Subprocess_Pipe" --> "C_Engine"
    end
    
    subgraph "Logic_Entities"
        "openai_server_py" -- "GenerationScheduler" --> "C_Engine"
        "C_Engine"["colibri.c / main"] -- "STAT_Lines" --> "Telemetry"
    end
    
    subgraph "Hardware_Tiers"
        "Telemetry" --> "VRAM_Resident"
        "Telemetry" --> "RAM_Cache"
        "Telemetry" --> "Disk_Stream"
    end
```
Sources: [c/coli:6-8](), [docs/SETTINGS.md:91-93](), [README.md:32-37]()

## Execution Tuning
The `coli tune` command uses `autotune.py` to measure and save optimal execution parameters. It performs a coordinate-descent sweep of scheduling knobs like `OMP_NUM_THREADS`, `COLI_NUMA`, and `COLI_CUDA_PIPE` [c/autotune.py:31-34](). This generates a machine-specific fingerprint to ensure that the profile matches the hardware and model architecture [c/autotune.py:47-48]().

Sources: [c/autotune.py:31-34](), [c/autotune.py:47-48]()

## Child Pages

For detailed technical specifications, refer to the following sub-pages:

*   **[coli Command Reference](#2.1)**: Detailed documentation of all subcommands, flags, and environment variables (e.g., `COLI_MODEL`, `THINK`, `RAM_GB`, `AUTOPIN`) [docs/SETTINGS.md:32-50]().
*   **[Terminal UI Internals](#2.2)**: Deep dive into the `MDStream` renderer, the `User Box` multi-line input handler, and the `READY/END` sentinel protocol [c/coli:94-95]().
*   **[Operational Scripts](#2.3)**: Documentation for `run.sh`, `supervisor.sh`, and `warmup.ps1` used for automation and stability.
*   **[Web Dashboard and Desktop App](#2.4)**: Details on the React frontend, the Expert Brain/Atlas visualizations, and the Tauri native wrapper [README.md:50-68]().

Sources: [c/coli:1-26](), [docs/SETTINGS.md:9-31]()

---

# Page: coli Command Reference

# coli Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/autotune.py](c/autotune.py)
- [c/coli](c/coli)
- [c/tests/test_autotune.py](c/tests/test_autotune.py)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/SETTINGS.md](docs/SETTINGS.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/metal.md](docs/metal.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



The `coli` command is the primary entry point for interacting with the colibrì system. It serves as a Python-based CLI wrapper around the high-performance C inference engines (`colibri.c`, `inkling.c`, `kimi_k3.c`, `olmoe.c`, `deepseek_v4.c`), the resource planning system, and the model conversion pipeline. It abstracts environment variable configuration, subprocess management, and hardware-aware orchestration to provide a unified interface for chat, serving, and diagnostics.

## Command Overview

The CLI follows a git-like subcommand structure. Global configuration can be passed via environment variables or flags, which are parsed by the launcher and injected into the engine's environment before execution [c/coli:17-26]().

| Subcommand | Purpose |
| :--- | :--- |
| `chat` | Interactive terminal session with persistent model loading [c/coli:6-6](). |
| `run` | Single-shot generation for the given prompt [c/coli:8-8](). |
| `serve` | Starts the OpenAI-compatible HTTP API server [c/coli:7-7](). |
| `web` | Launches the web dashboard (React UI) and API server [README.md:23-23](). |
| `plan` | Shows the computed RAM/VRAM placement plan for the current hardware [c/coli:10-10](). |
| `convert` | Orchestrates the FP8 to int4 streaming conversion pipeline [c/coli:14-14](). |
| `doctor` | Environment, health, and shard integrity diagnostics [c/coli:12-12](). |
| `info` | Prints model, build, and hardware configuration status [c/coli:9-9](). |
| `bench` | Runs quality benchmarks (MMLU, HellaSwag, etc.) [c/coli:13-13](). |
| `tune` | Measures and saves the fastest execution profile for the host [docs/SETTINGS.md:25-25](). |

### Data Flow: CLI to Engine
The following diagram illustrates how the `coli` Python script interfaces with the compiled engine binary.

**Subprocess Communication Flow**
```mermaid
graph TD
    subgraph "Python Space (coli / openai_server.py)"
        CLI["coli Entry"]
        RP["resource_plan.py"]
        AT["autotune.py"]
        MDS["MDStream (Markdown)"]
        UI["User Box / Spinner"]
    end

    subgraph "Code Entity Space (C Engine)"
        GLM_BIN["bin/colibri (C executable)"]
        M_INIT["model_init()"]
        LOOP["main_loop"]
        STAT["STAT output"]
    end

    CLI -->|1. analyze_model| RP
    RP -->|2. build_plan| CLI
    CLI -->|3. load_profile| AT
    AT -->|4. apply_profile| CLI
    CLI -->|5. spawn with ENV| GLM_BIN
    GLM_BIN -->|6. Load Weights| M_INIT
    GLM_BIN -->|7. READY Sentinel| UI
    UI -->|8. Send Prompt| GLM_BIN
    GLM_BIN -->|9. Token Stream| MDS
    GLM_BIN -->|10. Metrics| STAT
    STAT -->|11. Update| UI
```
Sources: [c/coli:75-87](), [c/autotune.py:91-106](), [docs/SETTINGS.md:15-15]()

---

## Environment Variables and Flags

Configuration is handled with a "Flag-over-Env" priority. The CLI maps arguments to the environment variables expected by the C engine [docs/SETTINGS.md:115-122]().

### Core Configuration
- `COLI_MODEL` (Flag: `--model`): Path to the model snapshot directory [c/coli:18-18]().
- `RAM_GB` (Flag: `--ram`): RAM budget in GB for the expert working set. If `0`, it defaults to ~88% of free RAM [docs/ENVIRONMENT.md:40-40]().
- `CTX` (Flag: `--ctx`): Maximum context length (tokens) for KV cache sizing [docs/ENVIRONMENT.md:41-41]().
- `NGEN` (Flag: `--ngen`): Max tokens to generate before stopping [docs/ENVIRONMENT.md:43-43]().

### Sampling Parameters
- `COLI_TEMP` (Flag: `--temp`): Sampling temperature. `0` enables deterministic greedy decoding [docs/ENVIRONMENT.md:44-44]().
- `TOPP` (Flag: `--topp`): Nucleus (top-p) mass kept when sampling [docs/ENVIRONMENT.md:47-47]().
- `TOPK` (Flag: `--topk`): Restricts sampling to the top N tokens [docs/ENVIRONMENT.md:46-46]().

### Performance & Advanced Tuning
- `THINK`: Set to `1` to emit a `<think>` reasoning block [docs/ENVIRONMENT.md:51-51]().
- `MTP`: Enables/disables Multi-Token Prediction speculative draft head [docs/ENVIRONMENT.md:52-52]().
- `REPIN` (Flag: `--repin`): Live re-pin the hot store every N emitted tokens [docs/SETTINGS.md:44-44]().
- `DIRECT`: Uses `O_DIRECT` for expert slabs to bypass page cache [docs/ENVIRONMENT.md:78-78]().
- `PIPE`: Overlaps expert disk-load with matmul via I/O worker threads [docs/ENVIRONMENT.md:67-67]().
- `COLI_NUMA`: Enables NUMA-aware memory placement on multi-socket systems [c/autotune.py:32-32]().

Sources: [c/coli:17-26](), [docs/ENVIRONMENT.md:36-53](), [docs/SETTINGS.md:32-50]()

---

## Subcommand Details

### `coli chat`
The primary interactive mode. It maintains a persistent subprocess to avoid model initialization overhead on every turn [c/coli:6-6]().
- **Implementation**: Uses `subprocess.Popen` with `stdin=PIPE` and `stdout=PIPE`.
- **Protocol**: Communication uses `READY` (`\x01\x01READY\x01\x01`) and `END` (`\x01\x01END\x01\x01`) sentinels to synchronize the UI and engine [c/coli:94-95]().

### `coli plan`
Invokes `resource_plan.py` to analyze hardware (RAM, VRAM, CPU cores, Disk speed) and the model shards to create an optimal placement strategy.
- **Logic**: It categorizes tensors into Resident (VRAM/RAM), Warm (RAM Expert Cache), and Cold (Disk) tiers [docs/vulkan.md:47-49]().
- **GPU Discovery**: Detects CUDA, Metal, or Vulkan devices to allocate the VRAM expert tier [docs/cuda.md:23-51]().

### `coli tune`
Measures and saves the fastest quality-preserving execution profile for the specific host machine [docs/SETTINGS.md:80-83]().
- **Mechanism**: Sweeps `OMP_NUM_THREADS`, `COLI_NUMA`, `PIPE`, and `DIRECT` using a teacher-forced replay to ensure bit-exact token comparisons [c/autotune.py:3-7]().
- **Persistence**: Saves a JSON profile keyed by a `machine_fingerprint` (CPU, GPU, model files, and engine hash) [c/autotune.py:47-88]().

### `coli doctor`
A diagnostic suite that validates safetensors headers, tensor layouts, and shard completeness [docs/SETTINGS.md:84-88]().
- **Deep Mode**: Using `--deep` performs strict preflight checks on byte-range offsets and filename-declared shard sequences [docs/SETTINGS.md:84-88]().

---

## STAT Output Format

During generation, the engine emits a `STAT` line to `stderr` after every token. The CLI parses this to update the terminal UI or web dashboard.

**Stat Line Structure:**
`STAT | T: <tokens> | S: <tok/s> | H: <hit_rate>% | R: <rss_gb> | E: <expert_loads>`

| Metric | Description |
| :--- | :--- |
| `T` | Total tokens generated in the current turn. |
| `S` | Current throughput (tokens per second). |
| `H` | Expert cache hit rate (LRU + Hot-Store) [c/autotune.py:26-26](). |
| `R` | Resident Set Size (physical memory used) in GB [docs/ENVIRONMENT.md:72-72](). |
| `E` | Number of experts loaded from disk for the last token. |

**System Monitoring Entity Map**
```mermaid
graph LR
    subgraph "C Engine (colibri.c)"
        M["Model Struct"]
        EC["ecache (LRU)"]
        RT["route_trace.h"]
        IO["expert_load()"]
    end

    subgraph "CLI Monitoring (coli / autotune.py)"
        PR["parse_replay()"]
        STAT["STAT Line"]
    end

    IO -->|expert_io_count| STAT
    EC -->|hit_rate| STAT
    RT -->|COLI_USAGE| STAT
    M -->|RSS_GUARD_GB| STAT
    STAT -->|regex match| PR
    PR -->|UI Update| CLI
```
Sources: [c/autotune.py:23-27](), [docs/ENVIRONMENT.md:70-72](), [docs/vulkan.md:98-101]()

---

# Page: Terminal UI Internals

# Terminal UI Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [c/coli](c/coli)
- [c/tests/test_inkling_prefix_serve.py](c/tests/test_inkling_prefix_serve.py)
- [c/tools/oracle-requirements.txt](c/tools/oracle-requirements.txt)

</details>



The `colibrì` terminal interface is designed to provide a rich, interactive experience for large language model inference on resource-constrained hardware. It manages the lifecycle of the C inference engine while providing real-time Markdown rendering, multi-line input handling, and progress visualization.

## MDStream: Streaming Markdown Renderer

The `MDStream` class handles the transformation of raw model output into formatted terminal text in real-time. Because the model streams tokens, the renderer must manage incomplete syntax (e.g., a partial `**` or ` ``` `) using a state machine and hold-back logic.

### State Management
The renderer tracks several states to ensure markers are never displayed to the user:
- **Code Fences**: Managed by `self.code` and `self.lang`. When a line starts with ` ``` `, the renderer draws a Unicode box using `C.dgray` coloring and characters like `╭─`, `│`, and `╰─` [c/coli:129-135]().
- **Inline Formatting**: Tracks `self.bold` for `**` and `self.icode` for backticks to toggle ANSI styles [c/coli:136-151]().
- **Line Prefixes**: Handles Markdown headers (`#`) by converting them to bold teal text and list bullets (`-`, `*`) by replacing them with the Unicode bullet `•` [c/coli:162-168]().

### Hold-back Logic
To prevent flickering or partial markers (like seeing a single `*` before the second one arrives to complete a bold tag), `MDStream` buffers the current line in `self.cur` and only emits fully resolved segments [c/coli:119-123](). It also includes `self.justclosed` logic to ignore "noisy" double code fences often generated by models [c/coli:127-135]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Code Boxes** | Uses `╭─`, `│`, and `╰─` Unicode characters [c/coli:129-135](). |
| **Header Handling** | Strips `#` characters and applies `C.teal` + `C.b` (bold) [c/coli:165-166](). |
| **Sprite Banner** | The `sprite_lines()` function generates the 8-bit pixel art banner using Unicode block characters `▀` and `▄` [c/coli:124-138](). |

**Sources:** [c/coli:113-171](), [c/coli:124-138]()

---

## User Input and Progress UI

### User Box (Multi-line Input)
The UI provides a dedicated input area using the `user_box()` function. It uses the `prompt_toolkit` (if available) or a standard `input()` fallback to capture user queries. It visually separates the user's input from the model's response using a `User` label and a horizontal line [c/coli:210-222]().

### Spinner and Prefill Progress
During the "prefill" phase (when the engine is processing the initial prompt), the UI displays a spinner.
- **Prefill Status**: The engine sends `STAT` lines containing the number of tokens processed. The Python wrapper parses these and updates the spinner with the current count [c/coli:186-202]().
- **Implementation**: The `Spinner` class runs in a separate thread, cycling through characters like `⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏` to indicate activity without blocking the main I/O loop [c/coli:176-184]().

**Sources:** [c/coli:176-222](), [c/coli:253-260]()

---

## Subprocess Communication Protocol

The Python CLI (`coli`) communicates with the C inference engine (e.g., `colibri`, `inkling`, or `kimi_k3`) via standard I/O (stdin/stdout). This protocol uses specific sentinels and control sequences to synchronize state between the high-level UI and the low-level engine.

### Protocol Sentinels
Two primary byte sequences are used to manage the flow of conversation:
- `READY` (`\x01\x01READY\x01\x01\n`): Sent by the C engine to signal it has finished loading the model or processing a prompt and is ready for new input [c/coli:95]().
- `END` (`\x01\x01END\x01\x01\n`): Sent by the C engine to signal the completion of a generation cycle [c/coli:94]().

### Message Types
The engine outputs three types of data on `stdout`:
1. **Tokens**: Raw UTF-8 strings representing the generated text.
2. **STAT Lines**: Lines starting with `STAT` containing metadata such as tokens/sec, RAM usage, and prefill progress (e.g., `STAT: prefill 50/120`) [c/coli:253-260]().
3. **Control Characters**: Specifically `\x08` (backspace) used to handle token deletion in specific speculative decoding scenarios [c/coli:248-249]().

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Python CLI (coli)"
        [A_UserInput] --> [B_chat_loop]
        [B_chat_loop] --> [C_Subprocess_stdin]
        [D_Subprocess_stdout] --> [E_Output_Parser]
        [E_Output_Parser] --> [F_MDStream_Renderer]
        [E_Output_Parser] --> [G_Spinner_STAT_Tracker]
    end

    subgraph "C Engine (colibri.c / inkling.c)"
        [C_Subprocess_stdin] --> [H_main_loop]
        [H_main_loop] --> [I_Inference_Engine]
        [I_Inference_Engine] --> [J_Token_Stream]
        [I_Inference_Engine] --> [K_STAT_Metrics]
        [J_Token_Stream] --> [D_Subprocess_stdout]
        [K_STAT_Metrics] --> [D_Subprocess_stdout]
        [L_READY_END_Sentinels] --> [D_Subprocess_stdout]
    end
```
**Sources:** [c/coli:89-95](), [c/coli:228-275](), [c/tests/test_inkling_prefix_serve.py:28-120]()

---

## Code Entity Mapping

The following diagram maps the logical UI components to their specific implementations in the `c/coli` source file.

```mermaid
classDiagram
    class "coli_CLI_Entry" {
        +chat_loop()
        +run_gen()
    }
    class "MDStream" {
        +cur: str
        +code: bool
        +_fence(line)
        +_inline(txt, out)
    }
    class "Spinner" {
        +msg: str
        +stop()
    }
    class "C_Style_Constants" {
        +teal: str
        +cyan: str
        +dim: str
    }

    "coli_CLI_Entry" --> "MDStream" : "Feeds tokens to"
    "coli_CLI_Entry" --> "Spinner" : "Updates prefill count"
    "MDStream" --> "C_Style_Constants" : "Uses for formatting"
    "coli_CLI_Entry" --> "coli_CLI_Entry" : "Sends READY/END to engine"
```

### Key Functions and Variables
| Entity | Location | Description |
| :--- | :--- | :--- |
| `READY` / `END` | [c/coli:94-95]() | Constants defining the subprocess sync sentinels. |
| `MDStream` | [c/coli:113-171]() | Class responsible for real-time Markdown to ANSI conversion. |
| `Spinner` | [c/coli:176-185]() | Threaded utility for displaying progress during prefill/load. |
| `chat_loop` | [c/coli:228-275]() | The main interactive loop managing the engine subprocess. |
| `sprite_lines` | [c/coli:124-138]() | Generates the 8-bit pixel art colibrì banner using Unicode blocks. |
| `C` | [c/coli:99-107]() | Style class containing ANSI escape codes for terminal coloring. |
| `_BANNER_MODELS` | [c/coli:149-155]() | Roster of supported models and their parameter counts for the banner. |

**Sources:** [c/coli:89-275]()

---

# Page: Operational Scripts

# Operational Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/coli](c/coli)
- [c/json.h](c/json.h)
- [c/scripts/run.sh](c/scripts/run.sh)
- [c/scripts/supervisor.sh](c/scripts/supervisor.sh)
- [c/tools/download_glm52.py](c/tools/download_glm52.py)
- [c/tools/eval_glm.py](c/tools/eval_glm.py)
- [c/tools/fetch_benchmarks.py](c/tools/fetch_benchmarks.py)

</details>



The `colibri` repository includes auxiliary shell and PowerShell scripts designed to manage the end-to-end lifecycle of the model, specifically tailored for resource-constrained environments and the idiosyncrasies of WSL (Windows Subsystem for Linux). These scripts automate the pipeline from raw weight conversion to inference execution, provide a robust supervisor for long-running network-heavy tasks, and manage expert cache warm-up.

## 1. run.sh: End-to-End Pipeline

The `run.sh` script provides a single entry point for the entire inference pipeline. It ensures data integrity by enforcing filesystem requirements, manages the transition from conversion to compilation, and finally launches the engine within specified memory constraints.

### Implementation and Logic
- **Filesystem Validation**: The script strictly enforces that the model directory (`DIR`) resides on a native Linux filesystem (e.g., `ext4`) rather than a Windows mount (`/mnt/c/` via 9p), which is critical for the performance of `O_DIRECT` and `pread` operations used in the engine [c/scripts/run.sh:17-18]().
- **Process Synchronization**: It monitors active `rsync` processes to ensure that any ongoing model transfers are completed before attempting to run the converter or engine [c/scripts/run.sh:20-24]().
- **Incremental Conversion**: It invokes `convert_fp8_to_int4.py` with specific quantization settings (`--ebits 4 --io-bits 8`). Because the converter is idempotent, this step serves to resume any interrupted conversion tasks [c/scripts/run.sh:27-28]().
- **Automatic Compilation**: The script triggers `make -s glm` to ensure the C engine is up-to-date with the latest source changes before execution [c/scripts/run.sh:34]().
- **Inference Execution**: The final step launches the `./glm` binary, passing configuration via environment variables such as `RAM_GB`, `PROMPT`, and `NGEN` [c/scripts/run.sh:37-38]().

### Pipeline Data Flow

The following diagram illustrates how `run.sh` orchestrates the various components of the system.

**Figure 1: run.sh Pipeline Orchestration**
```mermaid
graph TD
    subgraph "Shell Environment (run.sh)"
        A["[1/4] FS Check & rsync Wait"] --> B["[2/4] convert_fp8_to_int4.py"]
        B --> C["[3/4] make -s glm"]
        C --> D["[4/4] ./glm (Inference Engine)"]
    end

    subgraph "Data Entities"
        E[(".safetensors (FP8)")]
        F[(".safetensors (INT4)")]
        G[("config.json / tokenizer.json")]
    end

    B -- "Reads" --> E
    B -- "Writes" --> F
    D -- "Loads Weights" --> F
    D -- "Loads Config" --> G
```
**Sources:** [c/scripts/run.sh:1-39]()

---

## 2. supervisor.sh: Stall-Resistant Conversion

Conversion of the GLM-5.2 model involves downloading and processing 141 shards. In WSL environments, network connections can frequently enter a "zombie" state where the process remains alive but no data is transferred. `supervisor.sh` is a watchdog script designed to detect these stalls and restart the conversion process.

### Key Mechanisms
- **Locking**: Uses `flock` on a `.supervisor.lock` file to prevent multiple supervisor instances from running simultaneously [c/scripts/supervisor.sh:15-16]().
- **Stall Detection**: It monitors the `_inflight` directory for `.incomplete` files. If the file size (queried via `stat -c%s`) does not change for a defined threshold (`STALL_S`, default 180s), the script assumes a network stall [c/scripts/supervisor.sh:37-43]().
- **Process Management**: Upon detecting a stall or a crash (checked via `pgrep`), it kills the existing converter process and spawns a new one using `nohup`. The `huggingface_hub` library used by the converter automatically resumes downloads from the `.incomplete` state [c/scripts/supervisor.sh:32-34](), [c/scripts/supervisor.sh:43-45]().
- **Completion Logic**: The script tracks the number of completed shards (`out-*.safetensors`). Once the count reaches the `TOTAL` (141), it terminates the converter and exits [c/scripts/supervisor.sh:29-30]().

### Supervisor Logic Flow

This diagram bridges the supervisor logic with the underlying file-system state and process control.

**Figure 2: supervisor.sh Watchdog Loop**
```mermaid
flowchart TD
    START(["Start supervisor.sh"]) --> LOCK{"flock .supervisor.lock"}
    LOCK -- "Fail" --> EXIT(["Exit"])
    LOCK -- "Success" --> CHECK_DONE{"Count out-*.safetensors >= 141?"}
    
    CHECK_DONE -- "Yes" --> KILL_EXIT["pkill convert_fp8 & Exit"]
    CHECK_DONE -- "No" --> CHECK_ALIVE{"pgrep convert_fp8?"}
    
    CHECK_ALIVE -- "No" --> RESTART["start_conv()"]
    CHECK_ALIVE -- "Yes" --> FIND_INC["Find *.incomplete in _inflight"]
    
    FIND_INC -- "Found" --> COMPARE_SIZE{"Size == last_size?"}
    FIND_INC -- "Not Found" --> SLEEP["sleep 30"]
    
    COMPARE_SIZE -- "Yes" --> STALL_INC["stall += 30"]
    COMPARE_SIZE -- "No" --> RESET["stall = 0; last_size = size"]
    
    STALL_INC --> THRESHOLD{"stall >= 180s?"}
    THRESHOLD -- "Yes" --> RESTART
    THRESHOLD -- "No" --> SLEEP
    
    RESET --> SLEEP
    RESTART --> SLEEP
    SLEEP --> CHECK_DONE
```
**Sources:** [c/scripts/supervisor.sh:1-56]()

---

## 3. Interaction with CLI and Engine

The operational scripts interact directly with the Python `coli` wrapper and the C `colibri` engine. The `coli` script provides high-level commands like `coli chat`, `coli serve`, and `coli plan` [c/coli:6-10](), while `run.sh` acts as a lower-level orchestration layer for the `glm` engine binary.

### Command and Configuration Mapping

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **CLI Wrapper** | `c/coli` | Entry point for user commands and resource planning [c/coli:1-26](). |
| **Inference Engine** | `c/colibri.c` | Core C implementation for GLM-5.2 inference. |
| **Resource Planner** | `resource_plan.py` | Calculates RAM/VRAM tiers for the engine [c/coli:10](). |
| **Diagnostics** | `doctor.py` | Validates installation and model integrity [c/coli:12](). |

**Figure 3: System Component Interaction**
```mermaid
graph LR
    subgraph "User Interface"
        UI["coli chat / serve"]
    end

    subgraph "Operational Scripts"
        RS["run.sh"]
        SS["supervisor.sh"]
    end

    subgraph "Core Components"
        CLI["c/coli (Python Wrapper)"]
        ENG["colibri.c (Engine)"]
        RP["resource_plan.py"]
        CONV["convert_fp8_to_int4.py"]
    end

    UI --> CLI
    CLI --> RP
    CLI --> ENG
    RS --> CONV
    RS --> ENG
    SS --> CONV
```
**Sources:** [c/coli:1-16](), [c/scripts/run.sh:1-39](), [c/scripts/supervisor.sh:1-56]()

---

## 4. Summary of Environment Variables

The operational scripts act as a wrapper around the core engine and conversion tools, abstracting the complexity of environment configuration.

| Variable | Script | Purpose |
| :--- | :--- | :--- |
| `COLI_MODEL` | `run.sh`, `supervisor.sh`, `coli` | The target directory for the converted INT4 model. Must be on `ext4` for performance [c/scripts/run.sh:8](), [c/coli:18](). |
| `COLI_REPO` | `run.sh`, `supervisor.sh` | The HuggingFace repository source (`zai-org/GLM-5.2-FP8`) [c/scripts/run.sh:9](). |
| `RAM_GB` | `run.sh`, `coli` | Limits the engine's RAM usage, triggering the expert cache cap [c/scripts/run.sh:11](), [c/coli:22](). |
| `NGEN` | `run.sh`, `coli` | Number of tokens to generate per iteration [c/scripts/run.sh:13](), [c/coli:25](). |
| `PROMPT` | `run.sh` | The input text for the inference engine [c/scripts/run.sh:12](). |

**Sources:** [c/scripts/run.sh:8-13](), [c/scripts/supervisor.sh:9-12](), [c/coli:18-26]()

---

# Page: Web Dashboard and Desktop App

# Web Dashboard and Desktop App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/colibri-icon.svg](assets/colibri-icon.svg)
- [desktop/README.md](desktop/README.md)
- [desktop/src-tauri/Cargo.lock](desktop/src-tauri/Cargo.lock)
- [desktop/src-tauri/Cargo.toml](desktop/src-tauri/Cargo.toml)
- [desktop/src-tauri/build.rs](desktop/src-tauri/build.rs)
- [desktop/src-tauri/capabilities/default.json](desktop/src-tauri/capabilities/default.json)
- [desktop/src-tauri/icons/128x128.png](desktop/src-tauri/icons/128x128.png)
- [desktop/src-tauri/icons/128x128@2x.png](desktop/src-tauri/icons/128x128@2x.png)
- [desktop/src-tauri/icons/32x32.png](desktop/src-tauri/icons/32x32.png)
- [desktop/src-tauri/icons/64x64.png](desktop/src-tauri/icons/64x64.png)
- [web/README.md](web/README.md)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/public/experts.json](web/public/experts.json)
- [web/src/App.tsx](web/src/App.tsx)
- [web/src/Brain.tsx](web/src/Brain.tsx)
- [web/src/ErrorBoundary.tsx](web/src/ErrorBoundary.tsx)
- [web/src/Profiling.tsx](web/src/Profiling.tsx)
- [web/src/i18n/en.ts](web/src/i18n/en.ts)
- [web/src/i18n/index.ts](web/src/i18n/index.ts)
- [web/src/i18n/it.ts](web/src/i18n/it.ts)
- [web/src/i18n/zh-CN.ts](web/src/i18n/zh-CN.ts)
- [web/src/i18n/zh-TW.ts](web/src/i18n/zh-TW.ts)
- [web/src/index.css](web/src/index.css)
- [web/src/lib/api.test.ts](web/src/lib/api.test.ts)
- [web/src/lib/api.ts](web/src/lib/api.ts)
- [web/src/lib/runtime.test.ts](web/src/lib/runtime.test.ts)
- [web/src/lib/runtime.ts](web/src/lib/runtime.ts)
- [web/src/lib/storage.test.ts](web/src/lib/storage.test.ts)
- [web/src/lib/storage.ts](web/src/lib/storage.ts)
- [web/src/main.tsx](web/src/main.tsx)

</details>



The colibrì ecosystem provides a modern, React-based web interface and a native desktop shell designed to visualize the internal state of the 744B Mixture-of-Experts (MoE) engine. Unlike traditional LLM UIs, this dashboard exposes real-time expert routing telemetry, I/O performance profiling, and hardware tiering status.

## 1. Architecture and Data Flow

The frontend is built with **React 19** and **Tailwind CSS**, communicating with the `openai_server.py` backend via standard OpenAI-compatible SSE streams and custom telemetry endpoints. The desktop application uses **Tauri v2** to package the web build into a native window, providing a zero-dependency standalone experience.

### Web to Engine Communication

```mermaid
graph TD
    subgraph "Frontend_React_Tauri"
        UI["App.tsx"]
        BR["Brain.tsx"]
        PR["Profiling.tsx"]
        API["lib/api.ts"]
    end

    subgraph "Backend_Services"
        SRV["openai_server.py"]
        ENG["colibri.c_Engine"]
        HLT["/health_Endpoint"]
        EXP["/experts_Endpoint"]
        PRF["/profile_Endpoint"]
    end

    UI -->|"streamChat()"| API
    API -->|"POST /v1/chat/completions"| SRV
    SRV -->|"Subprocess Pipes"| ENG
    
    BR -->|"getHealth() / /experts"| API
    PR -->|"getProfile() / /profile"| API
    API -->|"JSON Telemetry"| SRV
    SRV -->|"Shared Stats"| HLT
    SRV -->|"Expert Map"| EXP
    SRV -->|"PROF Frames"| PRF
```

**Sources:** `web/src/App.tsx:50-57`(), `web/src/lib/api.ts:151-166`(), `web/src/Brain.tsx:55-82`(), `web/src/lib/api.ts:114-124`()

---

## 2. Key Interface Components

### 2.1. Expert Cortex (Brain View)
The `Brain` component in `web/src/Brain.tsx` provides a real-time heatmap of the MoE routing. It visualizes every expert in the model (e.g., 78 layers × 256 experts) as a grid cell.

*   **Tier Visualization:** Cells are colored based on their current residency: **VRAM** (Green), **RAM** (Blue), or **Disk** (Dark Grey) using the `TIER_RGB` constant [web/src/Brain.tsx:11-12](), [web/src/Brain.tsx:105-112]().
*   **Routing Heat:** Brightness indicates "routing heat" (how frequently an expert is selected).
*   **Active Pulses:** When an expert is routed in the current token generation, the cell flashes white using a decaying `pulseRef` (Float32Array) intensity updated via `requestAnimationFrame` [web/src/Brain.tsx:32](), [web/src/Brain.tsx:98-117]().
*   **Expert Atlas:** If `experts.json` is available, hovering over a cell displays its semantic "specialty" (e.g., "code_python", "math_proof") and layer role (early, middle, final) [web/src/Brain.tsx:37-41](), [web/src/Brain.tsx:13-21](), [web/public/experts.json:1-1]().

### 2.2. Performance Profiling
The **Profiling** view (`web/src/Profiling.tsx`) decomposes the wall-clock time of each generation turn into discrete phases defined in the `ProfileTurn` interface [web/src/lib/api.ts:52-62]().

| Phase | Description |
| :--- | :--- |
| **I/O Wait** | `expert_wait_s`: Time the compute thread was stalled waiting for expert weights from disk [web/src/lib/api.ts:57](). |
| **Expert Matmul** | `expert_matmul_s`: Time spent performing quantized matrix multiplication for routed experts [web/src/lib/api.ts:58](). |
| **Attention** | `attention_s`: Time spent in MLA (Multi-Head Latent Attention) kernels [web/src/lib/api.ts:59](). |
| **LM Head** | `lm_head_s`: Final token projection and sampling time [web/src/lib/api.ts:60](). |

### 2.3. KV Slot Management
The dashboard supports multi-session management through **KV Slots**.
*   Users can switch between isolated conversation contexts (slots) via the `cacheSlot` state [web/src/App.tsx:63-64]().
*   The `cache_slot` parameter is passed to the API in `streamChat` only if the backend advertises support [web/src/lib/api.ts:162](), [web/src/lib/api.test.ts:81-83]().
*   The UI displays slot-specific token counts and truncation warnings if the `max_tokens` limit is hit [web/src/i18n/en.ts:57-58]().

**Sources:** `web/src/Brain.tsx:10-21`(), `web/src/lib/api.ts:52-67`(), `web/src/App.tsx:83-93`()

---

## 3. Implementation Details

### SSE Stream Handling
The `streamChat` function in `lib/api.ts` manages the Server-Sent Events (SSE) connection. It uses `extractSSE` to handle fragmented packets, parsing `data: {...}` frames into JSON objects for the UI to render incrementally [web/src/lib/api.ts:126-136](), [web/src/lib/api.ts:170-196]().

### Localization (i18n)
The app features a custom lightweight i18n system supporting English, Italian, and Chinese (Simplified/Traditional).
*   **Dictionary Structure:** Key-value pairs in `web/src/i18n/en.ts` cover everything from technical labels like "MTP head" to UI prompts [web/src/i18n/en.ts:89-94]().
*   **Usage:** Components use the `t()` function from the `useLocale` hook to resolve strings based on the user's selected language [web/src/App.tsx:48]().

### Desktop Shell (Tauri)
The desktop application packages the React frontend using **Tauri v2**.
*   **Native Window:** Configured via `desktop/src-tauri/tauri.conf.json` (referenced by directory structure).
*   **Performance:** Unlike Electron, Tauri uses the system's native WebView (WebView2 on Windows, WebKit on macOS/Linux), significantly reducing the memory footprint of the dashboard itself.

**Sources:** `web/src/lib/api.ts:170-196`(), `web/src/i18n/en.ts:1-128`(), `web/src/App.tsx:48-51`()

---

## 4. Technical Summary Table

| Feature | Entity / File | Implementation Detail |
| :--- | :--- | :--- |
| **Health Polling** | `getHealth` / `lib/api.ts` | Polls `/health` every 5s for VRAM/RAM/Disk usage [web/src/App.tsx:117-128](). |
| **Canvas Rendering** | `Brain` / `Brain.tsx` | Uses `requestAnimationFrame` for smooth pulse decay [web/src/Brain.tsx:115-121](). |
| **Storage** | `stored` / `lib/storage.ts` | Persists `baseUrl`, `model`, and `locale` in `localStorage` [web/src/App.tsx:52-59](). |
| **Error Handling** | `ErrorBoundary.tsx` | Catches React render crashes and provides a recovery UI [web/src/ErrorBoundary.tsx:17-28](). |
| **Icons** | `lucide-react` | Standardized iconography for hardware metrics (Cpu, HardDrive, etc.) [web/src/App.tsx:1-27](). |

### Data Model Mapping

```mermaid
classDiagram
    class HealthResponse {
        +String status
        +SchedulerHealth scheduler
        +TiersHealth tiers
        +HwinfoHealth hwinfo
        +int kv_slots
    }
    class ProfileTurn {
        +float wall_s
        +int prompt_tokens
        +int completion_tokens
        +float expert_wait_s
        +float expert_matmul_s
    }
    class ExpertMap {
        +int rows
        +int cols
        +String map
        +String hits
    }
    HealthResponse --|> SchedulerHealth
    HealthResponse --|> TiersHealth
    ProfileResponse --|> ProfileTurn
```

**Sources:** `web/src/lib/api.ts:13-67`(), `web/src/Brain.tsx:7-8`(), `web/src/ErrorBoundary.tsx:1-29`()

---

# Page: Inference Engine (colibri.c)

# Inference Engine (colibri.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/Makefile](c/Makefile)
- [c/coli](c/coli)
- [c/colibri.c](c/colibri.c)

</details>



The core of **colibrì** is a high-performance C inference engine designed to run the GLM-5.2 (744B MoE) model on consumer hardware. The engine achieves this by implementing a **streaming Mixture-of-Experts (MoE)** architecture, where only the dense "resident" weights stay in RAM, while the massive library of routed experts is streamed from disk on demand.

The engine is contained primarily within `c/colibri.c`, a single-file implementation that handles model loading, memory management, the forward pass logic, and the speculative decoding loop.

### System Overview

The engine manages three distinct memory spaces to balance the 744B parameter count against limited RAM:

1.  **Resident Memory**: Stores embeddings, Multi-Head Latent Attention (MLA) projections, shared experts, and the LM head. At `int4` quantization, this occupies ~9.9 GB [c/colibri.c:10-13]().
2.  **Expert Cache (LRU)**: A per-layer cache in RAM that stores recently used experts to avoid redundant disk I/O [c/colibri.c:139-141]().
3.  **Disk Storage**: The full set of 19,456 routed experts (~370 GB in `int4`) stored in `.safetensors` shards, managed via `st_load` [c/colibri.c:55](), [README.md:58-61]().

### Core Components

The following diagram illustrates the relationship between the main C structures and the inference flow.

**Engine Architecture and Data Flow**
```mermaid
graph TD
    subgraph "Resident RAM"
        M["Model struct"]
        M --> C["Cfg c"]
        M --> L["Layer* L (Dense Projections)"]
        M --> EC["ESlot** ecache (LRU Cache)"]
        M --> PIN["ESlot** pin (Hot-Store)"]
    end

    subgraph "Forward Pass (main loop)"
        F["transformer_forward"]
        F --> MLA["MLA Attention"]
        F --> ROUTE["Router (Sigmoid)"]
        F --> MOE["moe() Dispatcher"]
    end

    subgraph "Disk (NVMe)"
        ST["shards S (st_load)"]
    end

    MOE -- "Cache Miss" --> LOAD["expert_load (pread + O_DIRECT)"]
    LOAD -- "Stream" --> ST
    LOAD -- "Populate" --> EC
    MLA -- "KV-Cache" --> KVC["Compressed KV (kv_lora / qk_rope)"]
```
Sources: [c/colibri.c:112-120](), [c/colibri.c:137-143](), [README.md:93-102]()

---

### Subsystems and Child Pages

#### 3.1 Model Architecture and Forward Pass
The engine implements the `glm_moe_dsa` architecture [c/colibri.c:1-5](). Key features include a DeepSeek-V3-style sigmoid router with `noaux_tc` (no auxiliary loss, top-centered) and a `routed_scaling_factor` to maintain activation variance [c/colibri.c:4-5](). The first few layers are treated as fully dense (no MoE) via `first_dense` configuration to stabilize early representations [c/colibri.c:113-115]().
*   **For details, see [Model Architecture and Forward Pass](#3.1)**
*   *Key Entities*: `transformer_forward`, `Cfg`, `Layer` [c/colibri.c:112-120]().

#### 3.2 Multi-Head Latent Attention (MLA)
To handle GLM-5.2's massive head count efficiently, colibrì uses MLA to compress the KV-cache [c/colibri.c:3](). By storing only the latent vector and RoPE-sensitive parts, the memory footprint is reduced from 32,768 to 576 floats per token [README.md:107-109](). The engine supports interleaved partial RoPE and weight absorption optimization for the decode phase [c/colibri.c:3-4]().
*   **For details, see [Multi-Head Latent Attention (MLA)](#3.2)**
*   *Key Entities*: `kv_lora`, `qk_rope`, `qk_nope` [c/colibri.c:114-115]().

#### 3.3 Streaming MoE and Expert Cache
This is the "heart" of the engine's memory efficiency. It uses a per-layer LRU cache (`ecache`) and a "Hot-Store" mechanism that pins frequently used experts into RAM based on past usage (`.coli_usage`) [c/colibri.c:65](). Experts are loaded using `O_DIRECT` and `pread` to bypass OS overhead, with a `PILOT` thread used for asynchronous prefetching [c/colibri.c:27-28]().
*   **For details, see [Streaming MoE and Expert Cache](#3.3)**
*   *Key Entities*: `ESlot`, `expert_load`, `cap_for_ram`, `PILOT` [c/colibri.c:27-28](), [c/colibri.c:137-143]().

#### 3.4 Speculative Decoding (MTP and N-gram)
To overcome disk latency, the engine uses Multi-Token Prediction (MTP). It utilizes GLM-5.2's native MTP head (layer 78) to draft multiple tokens, which are then verified in a single parallel forward pass [README.md:110-111](). This is supplemented by n-gram draft prompt-lookup fallbacks.
*   **For details, see [Speculative Decoding (MTP, N-gram, and Corpus Draft)](#3.4)**
*   *Key Entities*: `mtpL`, `spec_decode`, `step_all` [c/colibri.c:64]().

#### 3.5 Quantization Kernels
The engine performs "dequant-on-use." Weights are stored in various formats including `INT4`, `INT8`, or `E8/IQ3` lattice and expanded during dot products [c/colibri.c:122-130](). It features specialized SIMD kernels (AVX2, AVX-512, NEON) and GPU backends (CUDA/Metal/Vulkan) for integer matrix multiplication [c/Makefile:72-82]().
*   **For details, see [Quantization Kernels](#3.5)**
*   *Key Entities*: `QT` (Quantized Tensor), `matmul_qt`, `idot` kernels [c/colibri.c:122-134]().

#### 3.6 Sampling, Grammar, and Output Filtering
The engine includes robust sampling logic and GBNF grammar constraints [c/colibri.c:61-63](). It supports temperature, top-p, and top-k sampling, along with JSON-schema-to-GBNF compilation for structured output via `schema_gbnf.h`.
*   **For details, see [Sampling, Grammar, and Output Filtering](#3.6)**
*   *Key Entities*: `grammar.h`, `schema_gbnf.h`, `tok.h` [c/colibri.c:59-63]().

---

### Logic to Code Mapping

The following diagram maps high-level inference concepts to the specific C functions and structures that implement them in `colibri.c`.

**Conceptual Mapping to Code Entities**
```mermaid
graph LR
    subgraph "Logic Space"
        IO["Expert Streaming"]
        COMP["KV Compression"]
        SIMD["Fast Math"]
        SPEC["Speculation"]
    end

    subgraph "Code Entity Space"
        IO_C["expert_load() / st_read_raw()"]
        COMP_C["MLA / kv_lora / qk_rope"]
        SIMD_C["matmul_qt() / idot()"]
        SPEC_C["spec_decode / mtpL"]
    end

    IO --> IO_C
    COMP --> COMP_C
    SIMD --> SIMD_C
    SPEC --> SPEC_C
```
Sources: [c/colibri.c:122-134](), [c/colibri.c:114-115](), [c/colibri.c:137-143](), [c/st.h:55]()

---

# Page: Model Architecture and Forward Pass

# Model Architecture and Forward Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/Makefile](c/Makefile)
- [c/colibri.c](c/colibri.c)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/metal.md](docs/metal.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



This page details the implementation of the `glm_moe_dsa` architecture in the colibrì engine. It covers the structural design of the model, the routing mechanism, and the logic governing the forward pass.

## Architecture Overview

The colibrì engine implements a faithful replica of the GLM-5.2 architecture [c/colibri.c:1-8](). The model is a Mixture-of-Experts (MoE) transformer designed for high-efficiency streaming on consumer hardware. To fit within RAM constraints, the architecture is split into **Resident** and **Streaming** components.

| Component | Status | Quantization | Storage |
| :--- | :--- | :--- | :--- |
| Embeddings & LM Head | Resident | INT4/INT8 [c/colibri.c:11-12]() | RAM |
| Attention (MLA) | Resident | INT4/INT8 [c/colibri.c:11-12]() | RAM |
| Shared Experts | Resident | INT4/INT8 [c/colibri.c:11-12]() | RAM |
| First `first_dense` Layers | Resident | INT4/INT8 [c/colibri.c:6]() | RAM |
| Routed Experts | Streaming | INT4/INT8 [c/colibri.c:10-11]() | NVMe / Cache |

### Configuration and Model Struct
The model's hyperparameters are stored in the `Cfg` struct [c/colibri.c:112-120](), which is initialized during `model_init`. The `Model` struct serves as the primary state container, holding pointers to resident weights (`Layer *L`), the language model head (`QT lm_head`), and the expert streaming slots (`ESlot ws[COLI_MAX_WS]`).

Sources: [c/colibri.c:1-18](), [c/colibri.c:112-120]()

---

## The Forward Pass Pipeline

The forward pass processes tokens through the embedding layer, sequential transformer layers, and finally the language model head. It supports both single-token decode and batched prefill/speculative verification.

### Data Flow Diagram
This diagram maps the logical flow of a single token through the `glm_moe_dsa` forward pass to the specific code entities in `c/colibri.c`.

Title: "Forward Pass Data Flow"
```mermaid
graph TD
    subgraph "InputProcessing"
        "tok[token_id]" --> "embed_lookup[Model.embed]"
        "embed_lookup[Model.embed]" --> "h[hidden_state]"
    end

    subgraph "TransformerLayer"
        "h[hidden_state]" --> "LN1[Layer.in_ln]"
        "LN1[Layer.in_ln]" --> "MLA[Multi-Head Latent Attention]"
        "MLA[Multi-Head Latent Attention]" --> "Add1[Residual Add]"
        "Add1[Residual Add]" --> "LN2[Layer.post_ln]"
        
        "LN2[Layer.post_ln]" --> "Router[moe_block_begin]"
        
        "Router[moe_block_begin]" -- "Layer < first_dense" --> "MLP[Dense MLP]"
        "Router[moe_block_begin]" -- "Layer >= first_dense" --> "MoE_Block[moe_block_end]"
        
        subgraph "MoE_Block_Entity"
            "Shared[Shared Expert]"
            "Routed[Routed Experts]"
            "Shared[Shared Expert]" --> "Sum[Weighted Sum]"
            "Routed[Routed Experts]" --> "Sum[Weighted Sum]"
        end
        
        "MLP[Dense MLP]" --> "Add2[Residual Add]"
        "Sum[Weighted Sum]" --> "Add2[Residual Add]"
    end

    subgraph "OutputHead"
        "Add2[Residual Add]" --> "FinalLN[Model.final_norm]"
        "FinalLN[Model.final_norm]" --> "LMHead[Model.lm_head]"
        "LMHead[Model.lm_head]" --> "Logits[logits]"
    end
```
Sources: [c/colibri.c:1-15](), [c/colibri.c:112-135]()

---

## MoE Routing and Scaling

GLM-5.2 utilizes a DeepSeek-V3-style routing mechanism [c/colibri.c:4](). Unlike traditional Softmax routers, it employs a **Sigmoid-based router** with `noaux_tc` (no auxiliary loss, top-k selection) and `n_group=1` [c/colibri.c:4]().

### Routing Implementation
The router calculates scores for `n_experts` (typically 256) and selects the `topk` (typically 8) experts.
1. **Sigmoid Scoring**: Router weights are applied to the hidden state, followed by a sigmoid activation [c/colibri.c:4]().
2. **Top-K Selection**: The engine identifies the top experts per token. This can be offloaded to the GPU via `coli_cuda_pipe_router` [docs/cuda.md:120-130]() or `moe_block_begin` in Metal [docs/metal.md:44-49]().
3. **Routed Scaling Factor**: The output of the routed experts is multiplied by `routed_scale` [c/colibri.c:119]() to maintain variance stability across the mixture.

### The "First-K-Dense" Rule
To ensure stable semantic extraction in the initial stages of the network, the first few layers of GLM-5.2 (defined by `Cfg.first_dense`) do not use MoE [c/colibri.c:6](). Instead, they use a standard dense MLP. In these layers, the MoE routing logic is bypassed.

### Shared Experts
In MoE layers, "Shared Experts" process the token in parallel with the routed experts [c/colibri.c:5](). These act as a global knowledge filter that is always resident in RAM to reduce I/O pressure for common patterns.

Sources: [c/colibri.c:1-15](), [c/colibri.c:112-120](), [docs/metal.md:44-49](), [docs/cuda.md:120-130]()

---

## Initialization (`model_init`)

The `model_init` function handles the transition from disk-based weights to the memory-resident `Model` struct.

### Initialization Sequence
1. **Metadata Loading**: Reads the model configuration to populate the `Cfg` struct [c/colibri.c:112-120]().
2. **Tensor Mapping**: Uses the `shards` structure from `st.h` to index all safetensors and locate weights by name [c/colibri.c:55]().
3. **Memory Allocation**:
    - Allocates the resident dense weights (Attention, Shared Experts, Embeddings).
    - Allocates the compressed KV-cache buffers based on context length (`CTX`) [docs/ENVIRONMENT.md:41]().
    - Initializes the expert cache based on available system RAM (`RAM_GB`) [docs/ENVIRONMENT.md:40]().
4. **Quantization Setup**: Identifies the tensor format (`fmt`)—ranging from `F32` (0) to `E8/IQ3` (6) or `FP8` (8)—and initializes the `QT` structures [c/colibri.c:122-135]().

### Model Structure to Code Entity Mapping
This diagram bridges the conceptual model components to the C structures and variables used in the engine.

Title: "Model Entity Mapping"
```mermaid
classDiagram
    class Model {
        +Cfg c
        +Layer* L
        +QT embed
        +QT lm_head
        +ESlot* ws
    }
    class Layer {
        +float* in_ln
        +float* post_ln
        +QT q_a
        +QT q_b
        +QT kv_a
        +QT kv_b
        +QT o
        +float* router
    }
    class QT {
        +int fmt
        +float* qf
        +int8_t* q8
        +uint8_t* q4
        +float* s
        +int O
        +int I
    }
    class ESlot {
        +int eid
        +QT g
        +QT u
        +QT d
        +uint8_t* slab
        +atomic_int state
    }

    Model *-- Layer : "contains_n_layers"
    Model *-- QT : "resident_weights"
    Model *-- ESlot : "expert_slots"
    Layer *-- QT : "attention_weights"
    ESlot *-- QT : "routed_expert_weights"
```
Sources: [c/colibri.c:112-135](), [docs/ENVIRONMENT.md:40-41]()

---

# Page: Multi-Head Latent Attention (MLA)

# Multi-Head Latent Attention (MLA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/Makefile](c/Makefile)
- [c/colibri.c](c/colibri.c)
- [c/kv_persist.h](c/kv_persist.h)
- [c/sample.h](c/sample.h)
- [c/tests/bench_dsa_select.c](c/tests/bench_dsa_select.c)
- [c/tests/test_dsa_select.c](c/tests/test_dsa_select.c)
- [c/tests/test_stops.c](c/tests/test_stops.c)

</details>



Multi-Head Latent Attention (MLA) is the core attention mechanism used in the GLM-5.2 architecture. It significantly reduces the KV-cache memory footprint by compressing Key and Value vectors into a low-rank latent space. In `colibri`, this allows for massive context windows on consumer hardware by reducing the KV-cache from 32,768 floats per token to just 576 floats per token [c/colibri.c:7-13]().

## Architectural Overview

MLA replaces standard Multi-Head Attention (MHA) or Grouped-Query Attention (GQA) with a low-rank decomposition strategy. It utilizes two primary bottlenecks:
1.  **KV-LoRA**: Compresses the Keys and Values into a shared latent vector $c_{KV}$ (size 512 in GLM-5.2) [c/colibri.c:113-115]().
2.  **Q-LoRA**: Compresses the Queries into a latent vector $c_{Q}$ to reduce parameter count in the weights, though queries are expanded during the forward pass [c/colibri.c:113-115]().

The implementation distinguishes between "content" (non-rotated) and "positional" (rotated via RoPE) components to maintain efficiency during long-context retrieval.

### Data Flow and Weight Absorption

The following diagram illustrates the transformation from the hidden state to the final attention output, highlighting the code entities involved in `c/colibri.c`.

**Diagram: MLA Data Flow (Hidden State to Output)**
```mermaid
graph TD
    subgraph "Latent Projection"
        X["Hidden State (x)"] -- "qt_matmul (q_a)" --> CA["Latent Q (q_a_res)"]
        X -- "qt_matmul (kv_a)" --> CKV["Latent KV (Lc[t])"]
    end

    subgraph "Query Generation"
        CA -- "LayerNorm (q_a_ln)" --> CAN["Normed Latent Q"]
        CAN -- "qt_matmul (q_b)" --> Q_FULL["Full Q (q_nope + q_rope)"]
    end

    subgraph "Key/Value Reconstruction"
        CKV -- "LayerNorm (kv_a_ln)" --> CKVN["Normed Latent KV"]
        CKVN -- "qt_matmul (kv_b)" --> KV_B["Absorbed KV Projection"]
        KV_B -- "Interleaved RoPE" --> K_ROPE["Rc[t] (qk_rope)"]
    end

    subgraph "Attention Computation"
        Q_FULL -- "Score Calculation" --> ATTN["Softmax(Q @ K^T)"]
        ATTN -- "Value Weighted Sum" --> V_OUT["Latent Value Output"]
        V_OUT -- "qt_matmul (o)" --> Y["Final Output (y)"]
    end

    style X stroke-width:2px
    style Y stroke-width:2px
```
**Sources:** [c/colibri.c:112-120](), [c/colibri.c:122-134]()

## KV-Cache Compression

The most significant feature of MLA in `colibri` is the compressed KV-cache. Instead of storing the full projected Keys and Values for every head, the engine stores:
1.  **`Lc` (Latent Cache)**: The compressed $c_{KV}$ latent vector of size `kv_lora` (512) [c/kv_persist.h:71-72]().
2.  **`Rc` (RoPE Cache)**: The positional part of the Key $k_{rope}$ of size `qk_rope` (64) [c/kv_persist.h:73-74]().

### Memory Comparison
For GLM-5.2, the reduction is as follows:
| Feature | Standard MHA | colibri MLA |
| :--- | :--- | :--- |
| **Storage per Token** | 32,768 floats | 576 floats |
| **Components Stored** | Full K [nh, d], Full V [nh, d] | Latent $c_{KV}$ (512) + $k_{rope}$ (64) |
| **Reconstruction** | Direct Access | $k_{nope}$ and $v$ reconstructed via `kv_b` |

**Sources:** [c/colibri.c:113-115](), [c/kv_persist.h:18-23]()

## Interleaved Partial RoPE

MLA in `colibri` uses a specific interleaved RoPE (Rotary Positional Embedding) strategy. Unlike standard models where RoPE is applied to the entire query/key or a contiguous half, MLA splits the vector into:
-   **`qk_nope`**: The "non-positional" part (512 dims), which is involved in the latent KV reconstruction [c/colibri.c:114-114]().
-   **`qk_rope`**: The "positional" part (64 dims), which receives the rotary embedding [c/colibri.c:114-114]().

During the forward pass, RoPE is applied only to the `qk_rope` portion. The positional keys are stored in the `Rc` buffer of the model's KV state [c/kv_persist.h:73-74]().

**Sources:** [c/colibri.c:113-115](), [c/kv_persist.h:71-77]()

## Weight Absorption Optimization

During the **Decode** phase (where batch size $S=1$), `colibri` optimizes the computation of Keys and Values by "absorbing" the `kv_b` weights into the Query calculation. This allows the engine to compute the attention score directly against the latent KV-cache without ever expanding the full $K$ and $V$ matrices into VRAM/RAM.

### DSA Lightning Indexer
For long contexts, `colibri` implements a "Lightning Indexer" (DSA). It selects the top-`index_topk` (2048) context keys to attend to [c/colibri.c:117-117](). This selection was optimized by replacing a full $O(nk \log nk)$ qsort with an $O(nk)$ `partial_select_desc` (Quickselect) [c/tests/test_dsa_select.c:5-18]().

### Key Functions and Structures
-   `Cfg.index_topk`: Threshold for the DSA indexer [c/colibri.c:117-117]().
-   `partial_select_desc`: C implementation of the Quickselect algorithm used for DSA key selection [c/tests/test_dsa_select.c:72-79]().
-   `kv_rec_bytes`: Calculates the byte size of a single MLA KV record (latent + rope + optional dsa index) [c/kv_persist.h:18-23]().
-   `kv_disk_append`: Persists the compressed MLA KV-cache to disk for session resumption [c/kv_persist.h:55-84]().

**Sources:** [c/colibri.c:112-120](), [c/kv_persist.h:18-23](), [c/tests/test_dsa_select.c:5-29]()

## Implementation in `colibri.c`

The MLA logic is encapsulated within the forward pass. The engine handles the storage of `kv_lora` and `qk_rope` in contiguous memory slabs to maximize cache locality during the reduction.

**Diagram: Code Entity Mapping for MLA**
```mermaid
graph LR
    subgraph "Model Configuration (Cfg)"
        CFG_QL["q_lora"]
        CFG_KVL["kv_lora"]
        CFG_NOPE["qk_nope"]
        CFG_ROPE["qk_rope"]
    end

    subgraph "Model State (Model)"
        LC["Lc (Latent Cache)"]
        RC["Rc (RoPE Cache)"]
        IC["Ic (DSA Index Cache)"]
    end

    subgraph "Inference Logic (c/colibri.c)"
        F_PRE["forward (Prefill Path)"]
        F_DEC["forward (Decode Path)"]
        DSA["partial_select_desc"]
    end

    F_DEC --> DSA
    DSA -- "selects from" --> LC
    
    CFG_KVL -- "defines size" --> LC
    CFG_ROPE -- "defines size" --> RC
```
**Sources:** [c/colibri.c:113-118](), [c/kv_persist.h:71-77](), [c/tests/test_dsa_select.c:68-79]()

### Persistence and Resumption
Because the MLA KV-cache is so small (576 floats/token), `colibri` can persist it to disk in a `.coli_kv` file [c/kv_persist.h:1-4](). This allows for instant resumption of long conversations without re-prefilling the prompt [c/kv_persist.h:113-118]().

**Sources:** [c/kv_persist.h:1-4](), [c/kv_persist.h:113-118]()

---

# Page: Streaming MoE and Expert Cache

# Streaming MoE and Expert Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/Makefile](c/Makefile)
- [c/colibri.c](c/colibri.c)
- [c/st.h](c/st.h)
- [c/tests/fixtures/ssd_cache_vectors.txt](c/tests/fixtures/ssd_cache_vectors.txt)
- [c/tests/test_pilot_ring.c](c/tests/test_pilot_ring.c)
- [c/tests/test_pipe_block.c](c/tests/test_pipe_block.c)
- [c/tests/test_ssd_probe.c](c/tests/test_ssd_probe.c)
- [c/tests/test_st_mirror.c](c/tests/test_st_mirror.c)
- [c/tests/test_st_pread.c](c/tests/test_st_pread.c)
- [c/tests/test_uring.c](c/tests/test_uring.c)
- [c/uring.h](c/uring.h)

</details>



This section documents the streaming pipeline that enables **colibrì** to execute the 744B parameter GLM-5.2 model on consumer hardware. The core design philosophy relies on the fact that while the model is immense, only a small fraction of its weights (the routed experts) are required for any single token. By keeping the dense backbone resident in RAM and streaming the experts from NVMe storage on demand, the engine fits within a ~25 GB RAM envelope [c/colibri.c:10-13]().

## Expert Storage and ESlot Structure

Experts are stored on disk in quantized containers (INT8, INT4, or IQ3/E8) and loaded into `ESlot` structures. An `ESlot` represents a single expert's weights and serves as the unit of transfer between disk and the compute kernels.

### The ESlot Struct
The `ESlot` structure (contained within the `Layer` struct) manages the memory for an expert's three projection matrices: `gate_proj` (g), `up_proj` (u), and `down_proj` (d) [c/colibri.c:148-151]().

| Field | Description |
|---|---|
| `eid` | Expert ID within the layer [c/colibri.c:149-149](). |
| `g, u, d` | `QT` (Quantized Tensor) structures for the MLP projections [c/colibri.c:150-150](). |
| `slab` | A single contiguous memory block containing the quantized weights to allow coalesced `pread` [c/colibri.c:151-151](). |
| `slab_cap` | The allocated capacity of the slab, allowing reuse for experts of different sizes [c/colibri.c:151-151](). |

**Sources:** [c/colibri.c:113-119](), [c/colibri.c:148-151]()

## Expert Streaming Pipeline

The engine utilizes a multi-tier strategy to minimize the latency of loading expert data per token.

### I/O Implementation: O_DIRECT and pread
To bypass the overhead of the OS page cache and avoid "RSS bloat" (where the entire model eventually fills RAM), `st.h` implements a direct I/O path [c/st.h:1-6]():
1. **`O_DIRECT`**: Files are opened with the `O_DIRECT` flag on Linux, `F_NOCACHE` on macOS, or `FILE_FLAG_NO_BUFFERING` on Windows via `st_open_fd` and `st_direct_fd` [c/st.h:141-158](), [c/st.h:163-167]().
2. **`pread`**: Parallel reads are performed using `pread` (or `compat_pread` on Windows via `OVERLAPPED`) to specific offsets, ensuring thread safety without global file pointer locks [c/st.h:3-6]().
3. **Dual-SSD Mirroring**: The engine can register extra read replicas beyond the primary drive via `st_mirror_init` [c/st.h:50-54](). It verifies the mirror by comparing the `safetensors` header and file size. Reads can then be balanced across replicas using `st_fd_rep` [c/st.h:51-54]().
4. **io_uring**: On Linux, the engine can utilize `io_uring` for asynchronous, non-blocking positioned reads to maximize NVMe queue depth [c/uring.h:4-14]().

### PILOT Lookahead and Prefetch
The **PILOT** mechanism uses a dedicated lookahead thread to pre-calculate routing and prefetch weights [c/colibri.c:27-29]().
- **Async WILLNEED**: The engine issues readahead hints using `st_prefetch` (mapping to `posix_fadvise(WILLNEED)` or background reads) [c/st.h:1-6]().
- **PILOT Ring**: A lock-free Single-Producer Multi-Consumer (SPMC) ring buffer (`pilot_q`) coordinates between the pilot thread and worker threads to claim and load expert slots [c/tests/test_pilot_ring.c:1-9]().

### Batch-Union Optimization
During prefill or speculative verification, multiple tokens are processed. The engine calculates the **union** of all required experts across the batch. Each unique expert is loaded exactly once and applied to all relevant positions, significantly reducing I/O pressure.

**Sources:** [c/colibri.c:27-29](), [c/st.h:1-167](), [c/uring.h:1-138](), [c/tests/test_pilot_ring.c:1-75]()

## Memory Management and Safety

### cap_for_ram Calculation
The engine performs a "memory safety" calculation to determine the maximum expert cache capacity (`ecap`). It probes available system RAM (e.g., via `GlobalMemoryStatusEx` on Windows or `host_statistics64` on macOS) and subtracts resident weights and KV-cache requirements [c/colibri.c:102-104]().

### Per-Layer LRU/LFRU Cache
Each MoE layer maintains an expert cache. The engine uses a frequency-biased replacement policy:
- **`tier_lfru_score`**: Calculates a score where frequency (`heat`) is the primary signal and recency (`clock - last`) breaks ties [c/tier.h:30-33]().
- **`tier_pick_lfru`**: Selects a slot to replace, requiring a 25% frequency gain to prevent "ping-pong" eviction [c/tier.h:35-54]().

### Hot-Store and Auto-Pin
- **`.coli_usage`**: The engine tracks expert activation frequencies and persists them to a usage file [c/colibri.c:65-65]().
- **Auto-Pin**: On startup, the most frequently used experts (the "hot set") are "pinned" into the cache and excluded from the eviction pool to ensure zero-latency access for common topics [c/tier.h:8-25]().

**Sources:** [c/colibri.c:65-104](), [c/tier.h:8-58]()

## Data Flow Diagrams

### System Entity Mapping
This diagram bridges system concepts to the specific code structures and functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Token["Input Token"]
    end

    subgraph "Code Entity Space: colibri.c & st.h"
        Router["moe_block (c/colibri.c)"]
        CacheCheck{"tier_pick_lfru (c/tier.h)"}
        LoadExpert["st_read_raw (c/st.h)"]
        DirectIO["st_open_fd (c/st.h)"]
        ESlot["ESlot (c/colibri.c)"]
        MatMul["matmul_qt (c/colibri.c)"]
    end

    Token --> Router
    Router --> CacheCheck
    CacheCheck -->|"Cache Miss"| LoadExpert
    LoadExpert -->|"O_DIRECT / dfds"| DirectIO
    DirectIO --> ESlot
    CacheCheck -->|"Cache Hit"| ESlot
    ESlot --> MatMul
```
**Sources:** [c/colibri.c:148-151](), [c/st.h:141-158](), [c/tier.h:35-54]()

### Multi-Drive Mirroring Flow
Shows how the `shards` structure manages dual-SSD I/O.

```mermaid
graph LR
    subgraph "shards Struct (c/st.h)"
        fds["fds[512] (Primary)"]
        mfds["mfds[ST_MAX_MIR][512] (Mirror)"]
        dfds["dfds[512] (O_DIRECT Primary)"]
        mdfds["mdfds[ST_MAX_MIR][512] (O_DIRECT Mirror)"]
    end

    subgraph "I/O Path"
        Init["st_mirror_init"]
        Rep["st_fd_rep"]
        Read["st_read_raw"]
    end

    Init --> fds
    Init --> mfds
    Rep -->|"Select Replica"| Read
    Read -->|"From Primary"| fds
    Read -->|"From Mirror"| mfds
```
**Sources:** [c/st.h:42-54](), [c/st.h:141-167]()

## Key Implementation References

| Component | Code Reference |
|---|---|
| **Expert Slot Definition** | `ESlot` in [c/colibri.c:148-151]() |
| **LRU Replacement Logic** | `tier_pick_lfru` in [c/tier.h:35-54]() |
| **O_DIRECT Support** | `st_open_fd` / `dfds` in [c/st.h:141-158]() |
| **io_uring Backend** | `ColiUring` in [c/uring.h:20-29]() |
| **Mirror Replica Selection** | `st_fd_rep` in [c/st.h:116-120]() |
| **Lookahead Thread** | `PILOT` thread usage in [c/colibri.c:27-29]() |
| **Usage Persistence** | `route_trace.h` in [c/colibri.c:65-65]() |

**Sources:** [c/colibri.c:27-151](), [c/st.h:42-158](), [c/tier.h:35-54](), [c/uring.h:20-29]()

---

# Page: Speculative Decoding (MTP, N-gram, and Corpus Draft)

# Speculative Decoding (MTP, N-gram, and Corpus Draft)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/Makefile](c/Makefile)
- [c/colibri.c](c/colibri.c)
- [c/tests/test_corpus_draft.c](c/tests/test_corpus_draft.c)
- [c/tests/test_spec_decode_state.c](c/tests/test_spec_decode_state.c)
- [docs/corpus-draft.md](docs/corpus-draft.md)

</details>



Speculative decoding in `colibrì` is a multi-layered system designed to accelerate inference of the 744B GLM-5.2 model by drafting candidate tokens and verifying them in parallel. Given the high cost of disk-streaming experts (~11 GB/token), reducing the number of full-model forward passes is critical. The engine implements a triple-strategy approach: **Multi-Token Prediction (MTP)** using the native GLM-5.2 architecture, a **Corpus Draft** matching against frozen token files, and an **N-gram Prompt Lookup** fallback.

## Overview of the Speculative Loop

The core loop, implemented in the `spec_decode` function, coordinates the generation of draft tokens and their subsequent verification by the main model [c/colibri.c:4254-4366]().

1.  **Drafting**: The engine generates $K$ draft tokens using MTP, Corpus, or N-gram lookup.
2.  **Verification**: The main model performs a single batched forward pass on the $K$ draft tokens using `step_all` [c/colibri.c:4315-4320]().
3.  **Rejection Sampling**: The engine uses a lossless rejection sampling algorithm to determine how many draft tokens to accept [c/colibri.c:4323-4355]().
4.  **Correction**: If a draft is rejected, the engine samples a new token from the main model's corrected distribution and resumes.

### Data Flow: Drafting to Verification

The following diagram illustrates the transition from draft generation to the batched verification pass.

**Speculative Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt"]
        GeneratedText["Generated Tokens"]
    end

    subgraph "Code Entity Space (colibri.c)"
        MTP_Head["mtp_step() [c/colibri.c:4076]"]
        NGram["ngram_draft() [c/colibri.c:4214]"]
        Corpus["corpus_draft() [c/colibri.c:4161]"]
        MainModel["step_all() [c/colibri.c:3806]"]
        Rejection["spec_decode() Rejection [c/colibri.c:4323]"]
    end

    UserPrompt -->|"tok_encode"| MainModel
    MTP_Head -->|"Draft K tokens"| Rejection
    Corpus -->|"Suffix Match"| Rejection
    NGram -.->|"Fallback Draft"| Rejection
    Rejection -->|"Batch Input"| MainModel
    MainModel -->|"Accepted Tokens"| GeneratedText
```
Sources: [c/colibri.c:4076-4122](), [c/colibri.c:4214-4246](), [c/colibri.c:4161-4212](), [c/colibri.c:4323-4355](), [c/colibri.c:3806-3866]()

---

## Multi-Token Prediction (MTP)

GLM-5.2 includes a native MTP module (conceptually "Layer 78"). Unlike traditional draft models which are separate smaller networks, MTP uses the hidden states of the main model to predict the next-plus-one token [c/colibri.c:147-156]().

### MTP Architecture
The MTP head consists of:
*   **Projection Layers**: `eh_proj` and `enorm`/`hnorm` to map hidden states [c/colibri.c:147-148]().
*   **MTP Layer**: A full transformer layer (`mtpL`) that processes the combined representation of the current token and the previous hidden state [c/colibri.c:147]().
*   **Shared Weights**: The MTP head shares the `embed` and `lm_head` weights with the main model to save memory [c/colibri.c:89-90]().

The function `mtp_step` performs the speculative generation. It takes the last hidden state `hlast` from the main model and predicts the subsequent token [c/colibri.c:4076-4122]().

Sources: [c/colibri.c:147-156](), [c/colibri.c:4076-4122]()

---

## Frozen-Corpus Speculative Drafts

The `corpus_draft` mechanism generalizes n-gram matching by pointing the engine at a persistent file of previously generated token IDs [docs/corpus-draft.md:8-19]().

*   **Mechanism**: At each decode step, it proposes a continuation that followed the **longest suffix** of the live context found in the corpus (suffix lengths 8 down to 3) [c/colibri.c:4161-4212]().
*   **Implementation Details**: It performs a linear scan (most-recent-first) over the `g_corp` array [c/colibri.c:4161](). It respects a span separator (`-1`) to prevent bleeding across unrelated generation sessions [docs/corpus-draft.md:77-78]().
*   **Performance**: Measured at ~2.0 tok/forward in general use, but can reach 6-8 tok/forward when replaying known prompts [docs/corpus-draft.md:23-29]().
*   **Guard Rails**: The engine pauses the corpus source if acceptance falls below `COLI_CORPUS_MINACC` (default 50%) to avoid wasting time on spurious matches [docs/corpus-draft.md:58-64]().

Sources: [c/colibri.c:4161-4212](), [docs/corpus-draft.md:1-107](), [c/tests/test_corpus_draft.c:41-70]()

---

## N-gram Prompt Lookup Fallback

When MTP and Corpus sources fail to provide a proposal, the engine falls back to `ngram_draft`. This is a heuristic-based drafter that looks for the current sequence of tokens in the live context [c/colibri.c:4214-4246]().

*   **Implementation**: It scans the `tokens` array for a match of the last 3 tokens [c/colibri.c:4220-4235]().
*   **Efficiency**: It requires zero FLOPs and no disk I/O, making it "essentially free" for structured or repetitive text like code or JSON.

Sources: [c/colibri.c:4214-4246]()

---

## Rejection Sampling Algorithm

To ensure speculative decoding is **lossless** (output distribution identical to the main model), `colibrì` implements rejection sampling within `spec_decode` [c/colibri.c:4323-4355]().

### Logic for Temperature > 0
For a draft token $x$ with draft probability $q(x)$ and main model probability $p(x)$:
1.  **Accept** $x$ with probability $\min(1, \frac{p(x)}{q(x)})$ [c/colibri.c:4331-4333]().
2.  **On Reject**: The engine resamples from the adjusted distribution: $p'(x) = \text{max}(0, p(x) - q(x))$, then re-normalized [c/colibri.c:4345-4350]().

| Variable | Code Entity | Description |
| :--- | :--- | :--- |
| $p(x)$ | `probs` | Output of `step_all` (Main Model) [c/colibri.c:4323]() |
| $q(x)$ | `dprobs` | Probability assigned by the Drafter [c/colibri.c:4298]() |
| $K$ | `ndraft` | Number of tokens to speculate (Configurable via `COLI_CORPUS_K` or `MTP`) [docs/corpus-draft.md:79-81]() |

Sources: [c/colibri.c:4254-4366](), [docs/corpus-draft.md:90-107](), [c/tests/test_spec_decode_state.c:165-184]()

---

## Interface: `step` and `step_all`

The engine provides two primary interfaces for token generation:

1.  **`step`**: Performs a single-token forward pass. It handles expert streaming, MLA attention, and MoE routing for exactly one position [c/colibri.c:3996-4074]().
2.  **`step_all`**: A batched interface used during prefill and speculative verification. It processes multiple tokens at once, utilizing **Batch-Union MoE** optimization [c/colibri.c:3806-3866]().

### Batch-Union MoE Optimization
In `step_all`, the engine identifies the union of all unique experts required by the batch. Each required expert is loaded from disk exactly once and applied to all positions in the batch that routed to it, significantly reducing disk I/O during verification [c/colibri.c:3838-3855]().

**Batch Verification Logic**
```mermaid
graph TD
    subgraph "Input Handling"
        DraftTokens["Draft Tokens [K]"]
        BatchIn["step_all(pos, K) [c/colibri.c:3806]"]
    end

    subgraph "MoE Batch-Union [c/colibri.c:3838]"
        Route["Router Sigmoid"]
        Union["Unique Expert IDs"]
        Load["expert_load (O_DIRECT)"]
    end

    subgraph "Computation"
        MLA["MLA Attention"]
        Apply["Apply Experts to Positions"]
    end

    DraftTokens --> BatchIn
    BatchIn --> Route
    Route --> Union
    Union --> Load
    Load --> Apply
    MLA --> Apply
```
Sources: [c/colibri.c:3806-3866](), [c/colibri.c:2663-2750]()

---

## Performance and Metrics

Speculative decoding efficiency is measured by the acceptance rate and the resulting "tokens per forward" (tok/f) metric.

*   **Measured Performance**: The engine typically achieves ~2.0 tok/forward on standard chat workloads [docs/corpus-draft.md:28-29]().
*   **Statistics Reporting**: The `Model` struct tracks `mtp_prop` (proposed) and `mtp_acc` (accepted) to report efficiency via the CLI's `STAT` lines [c/colibri.c:150-151]().
*   **Wall Clock**: While speculation reduces the number of forwards, each forward in a verify batch is slightly slower due to the larger union of experts. The net gain is typically +20-25% in tokens per second [docs/corpus-draft.md:28-32]().

Sources: [c/colibri.c:150-151](), [docs/corpus-draft.md:23-37](), [c/tests/test_spec_decode_state.c:119-122]()

---

# Page: Quantization Kernels

# Quantization Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/abl.h](c/abl.h)
- [c/native_quant_fp4_rows16.h](c/native_quant_fp4_rows16.h)
- [c/omp_tune.h](c/omp_tune.h)
- [c/quant.h](c/quant.h)
- [c/tests/test_ablate.c](c/tests/test_ablate.c)
- [c/tests/test_cap_precedence.c](c/tests/test_cap_precedence.c)
- [c/tests/test_formats_registry.py](c/tests/test_formats_registry.py)
- [c/tests/test_fp8_load.c](c/tests/test_fp8_load.c)
- [c/tests/test_fp8_passthrough.c](c/tests/test_fp8_passthrough.c)
- [c/tests/test_i4_grouped.c](c/tests/test_i4_grouped.c)
- [c/tests/test_idot.c](c/tests/test_idot.c)
- [c/tests/test_int3.c](c/tests/test_int3.c)
- [c/tests/test_native_quant.c](c/tests/test_native_quant.c)
- [c/tests/test_omp_tune.c](c/tests/test_omp_tune.c)
- [c/tests/test_qt_addrow.c](c/tests/test_qt_addrow.c)
- [docs/FORMATS.md](docs/FORMATS.md)
- [docs/tuning.md](docs/tuning.md)

</details>



The colibrì engine utilizes a **dequant-on-use** design to minimize memory footprint while maintaining execution speed. By keeping the model weights in low-precision formats and dequantizing them into registers or temporary buffers during the forward pass, the engine fits the 744B GLM-5.2 model into consumer-grade hardware.

## QT Structure and Data Formats

All tensors in the engine are managed via the `QT` (Quantized Tensor) structure. This structure supports multiple formats, allowing the engine to mix precisions based on the sensitivity of the layer or the memory budget [c/tests/test_int3.c:83-105](). Format resolution is authoritative in `qt_resolve_fmt`, which infers the type from weight and scale byte counts [c/tests/test_int3.c:106-125]().

| Format | Identifier | Precision | Storage | Scale Strategy | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `fmt=0` | `f32` | 32-bit Float | `qf` | None | Small/sensitive weights (norms, bias, routers) [docs/FORMATS.md:61](). |
| `fmt=1` | `int8-row` | 8-bit Integer | `q8` | Per-row | High-precision weights [docs/FORMATS.md:62](). |
| `fmt=2` | `int4-row` | 4-bit Integer | `q4` | Per-row | Main weight storage (2 values per byte) [docs/FORMATS.md:63](). |
| `fmt=3` | `int2-row` | 2-bit Integer | `q4` | Per-row | Ultra-compressed weights (4 values per byte) [docs/FORMATS.md:64](). |
| `fmt=4` | `int4-grouped` | 4-bit Integer | `q4` | Per-group | Recovers accuracy on outlier-heavy rows [c/tests/test_i4_grouped.c:1-19](). |
| `fmt=5` | `int3-g64` | 3-bit Integer | `q4` | Per-group (gs=64) | Dual-plane packing (16B low + 8B high) [c/tests/test_int3.c:1-4](). |
| `fmt=6` | `e8-iq3-lattice` | 3.06 bpw | `q4` | In-block | Lattice quantization with FWHT rotation [docs/FORMATS.md:67](). |
| `fmt=7` | `mxfp4` | 4-bit E2M1 | `q4` | Per-group (gs=32) | Native OCP Microscaling for Kimi K3 [docs/FORMATS.md:68](). |
| `fmt=8` | `fp8-e4m3-b128` | 8-bit FP8 | `q8` | 128x128 Block | Native FP8 passthrough for DeepSeek-V3/V4 [c/tests/test_fp8_load.c:1-12](). |

Sources: [c/quant.h:1-125](), [c/tests/test_int3.c:1-4](), [docs/FORMATS.md:59-70](), [c/tests/test_fp8_load.c:1-31]()

## SIMD Implementation Paths

The `quant.h` header provides architecture-specific SIMD implementations for the dot-product kernels. The engine selects the most efficient path at compile-time or runtime based on feature detection.

### x86_64 (AVX2 / AVX-512 / AVX-VNNI)
*   **AVX2**: Uses `_mm256_maddubs_epi16` for INT8 dot products and `_mm256_fmadd_ps` for dequantized float accumulation [c/quant.h:18-30]().
*   **AVX-512**: Provides `dot_i4f_avx512`, which uses 512-bit ZMM registers to dequantize 32 INT4 values simultaneously and accumulate them into F32 using FMA [c/quant.h:47-61]().
*   **AVX-VNNI**: Accelerates integer dot products by avoiding the intermediate 16-bit horizontal sum required in standard AVX2 [c/quant.h:31-35]().

### ARM NEON (i8mm / SDOT)
*   **NEON**: Basic float accumulation using `vfmaq_f32` [c/quant.h:114-120]().
*   **i8mm**: Utilizes `vmmlaq_s32` (Matrix Multiply Accumulate) for high-throughput 8-bit integer dot products.
*   **SDOT**: Uses `vdotq_s32` for dot products of signed 8-bit integers into 32-bit accumulators [c/quant.h:145-146]().

Sources: [c/quant.h:17-45](), [c/quant.h:47-61](), [c/quant.h:109-122]()

## Lattice Quantization (E8 / IQ3)

The `fmt=6` format implements an IQ3_XXS-style lattice codebook. This scheme maps 4-dimensional magnitude blocks to a 256-entry grid [docs/FORMATS.md:67]().

### Layout and Rotation
*   **Storage**: One 256-weight super-block is packed into 98 bytes (3.0625 bpw) [docs/FORMATS.md:67]().
*   **Sign Parity**: Every 8-weight block uses an odd-parity constraint to derive the 8th sign bit, saving storage.
*   **FWHT Rotation**: To spread outliers across the block and prevent absmax scales from being "hostage" to a single heavy coordinate, the engine applies a Fast Walsh-Hadamard Transform (FWHT) rotation to the activations at runtime [c/tests/test_int3.c:67-68]().

Sources: [docs/FORMATS.md:67](), [c/tests/test_int3.c:67-68]()

## Integer Dot-Product (IDOT) Routing

The engine implements an `IDOT` (Integer Dot-Product) routing logic that selects between kernel families based on the input format and architecture features.

### Driver Selection Logic
The `matmul_qt_ex` function acts as the primary dispatcher. If `allow_idot` is enabled, it routes to specialized integer drivers:
*   **`dot_i8i8`**: Exact integer dot product for INT8 weights and INT8 quantized activations [c/tests/test_idot.c:16-18]().
*   **`dot_i4i8`**: Dequantizes INT4 weights into INT8 on-the-fly to participate in the integer dot product [c/tests/test_idot.c:19-23]().
*   **Exactness Requirement**: Unlike float kernels, IDOT kernels must match the plain-C reference bit-for-bit, as integer arithmetic has no rounding error [c/tests/test_idot.c:1-8]().

Sources: [c/tests/test_idot.c:1-29](), [c/tests/test_idot.c:44-67]()

## Data Flow: Quantized Execution Path

The following diagram illustrates the data flow from a `QT` structure through the SIMD units to produce a result.

**Quantization Kernel Execution Path**
```mermaid
graph TD
    subgraph Storage ["Memory (QT Struct)"]
        W_Packed["Packed Weights (q4/q3/q8)"]
        Scales["Scales (s) - Row or Grouped"]
    end

    subgraph CPU_SIMD ["SIMD Execution Unit"]
        direction TB
        Act_Reg["Activations (F32 or INT8)"]
        Unpack["Unpack/Dequant Logic"]
        FWHT["FWHT Rotation (for E8/IQ3)"]
        DotProd["SIMD Dot Product (AVX/NEON)"]
    end

    W_Packed -->|"Load"| Unpack
    Act_Reg -->|"Optional"| FWHT
    FWHT --> DotProd
    Unpack -->|"Weights"| DotProd
    Act_Reg -->|"Direct"| DotProd

    DotProd --> Accum["Accumulator (F32 or I32)"]
    Accum --> Finalize["Final Scaling (W_scale * A_scale)"]
    Scales --> Finalize
    Finalize --> Result["Output (F32)"]
```
Sources: [c/quant.h:105-122](), [c/tests/test_idot.c:44-58]()

## Code Entity Map: Kernel Components

This diagram maps system names to the specific C entities found in `quant.h` and the test suites.

**Quantization System Mapping**
```mermaid
classDiagram
    class QT {
        +int fmt
        +int8_t* q8
        +uint8_t* q4
        +uint8_t* q3
        +float* s
        +int O
        +int I
    }

    class Kernels {
        +matmul_q(float* y, float* x, int8_t* q)
        +matmul_i4(float* y, float* x, uint8_t* q4)
        +matmul_i4_grouped(float* y, float* x, uint8_t* q4, float* scale, int gs)
        +matmul_i3(float* y, float* x, uint8_t* q3)
    }

    class SIMD_Primitives {
        +dot_i4f_avx512()
        +hsum256_i32()
        +vdotq_s32()
        +dot_i8i8()
    }

    QT --* Kernels : "Input Weights"
    Kernels --* SIMD_Primitives : "Low-level implementation"
    QT : "fmt=4: int4-grouped"
    QT : "fmt=5: int3-g64"
    QT : "fmt=8: fp8-e4m3-b128"
```
Sources: [c/quant.h:1-125](), [c/tests/test_int3.c:83-105](), [c/tests/test_idot.c:16-23]()

## Format Disambiguation and Stamping

Because the container format does not carry an explicit ordinal, the engine uses byte-arithmetic inference to detect the format [docs/FORMATS.md:50-54](). 

*   **Design Landmines**: Certain shapes (e.g., `fmt=1` vs `fmt=8`) can have identical byte counts for both weights and scales.
*   **Inversion Logic**: In ambiguous cases, the engine defaults to `int8-row` (`fmt=1`) unless a metadata stamp is present [c/tests/test_fp8_load.c:13-31]().
*   **Metadata Stamps**: The `__metadata__["colibri.fmt"]` string allows explicit identification (e.g., `fp8-e4m3-b128` or `e8-iq3-lattice`) to override default inference [docs/FORMATS.md:55-58]().

Sources: [docs/FORMATS.md:1-58](), [c/tests/test_fp8_load.c:1-31](), [c/tests/test_formats_registry.py:1-39]()

---

# Page: Sampling, Grammar, and Output Filtering

# Sampling, Grammar, and Output Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/colibri.svg](assets/colibri.svg)
- [c/decode_batch.h](c/decode_batch.h)
- [c/grammar.h](c/grammar.h)
- [c/kv_persist.h](c/kv_persist.h)
- [c/route_trace.h](c/route_trace.h)
- [c/sample.h](c/sample.h)
- [c/schema_gbnf.h](c/schema_gbnf.h)
- [c/telemetry.h](c/telemetry.h)
- [c/tests/bench_dsa_select.c](c/tests/bench_dsa_select.c)
- [c/tests/test_decode_batch.c](c/tests/test_decode_batch.c)
- [c/tests/test_dsa_select.c](c/tests/test_dsa_select.c)
- [c/tests/test_grammar.c](c/tests/test_grammar.c)
- [c/tests/test_logit_nan.c](c/tests/test_logit_nan.c)
- [c/tests/test_route_trace.c](c/tests/test_route_trace.c)
- [c/tests/test_schema_gbnf.c](c/tests/test_schema_gbnf.c)
- [c/tests/test_stops.c](c/tests/test_stops.c)
- [c/tests/test_topp.c](c/tests/test_topp.c)
- [docs/routing-telemetry.md](docs/routing-telemetry.md)

</details>



This section documents the post-processing and generation control subsystems of the colibrì engine. It covers the transition from raw model logits to discrete tokens, the implementation of constrained decoding via GBNF grammars, the mechanisms for session persistence, and telemetry for expert routing.

## Sampling and Stop Sequences

The sampling logic in `sample.h` transforms the `V`-dimensional logit vector produced by the model into a single token ID. It supports standard temperature scaling and Top-P (nucleus) sampling.

### Distribution Building and Top-P
The `dist_build` function computes a softmax distribution over logits. To optimize Top-P selection without a full `qsort` of the vocabulary (which is 200k+ for GLM-5.2), colibrì uses a max-heap based partial sort [c/sample.h:29-42]().

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **RNG** | `xorshift64*` | Fast, deterministic random number generation [c/sample.h:12-16](). |
| **Top-P Heap** | `topp_siftdown` | $O(V)$ heapify followed by $O(k \log V)$ pops to reach the nucleus threshold [c/sample.h:73-80](). |
| **Argmax** | `argmax_v` | Greedy selection used when `g_temp <= 0`. It is hardened to skip `NaN` values to prevent generation lock-up [c/sample.h:19-23](), [c/tests/test_logit_nan.c:9-12](). |
| **Banning** | `dist_sample` | Excludes specific tokens (e.g., rejected speculative tokens) and renormalizes on the fly [c/sample.h:88-95](). |

### Stop Sequence Management
The engine maintains a set of stop tokens that terminate generation. The `stops_arm_tok` function initializes this set by unioning several sources to ensure turn-ending reliability [c/sample.h:129-158]().

1.  **Config Stops**: Loaded from `config.json` and `generation_config.json` [c/tests/test_stops.c:105-110]().
2.  **Tokenizer Specials**: Any token marked as `"special": true` in `tokenizer.json` (e.g., `<|user|>`, `<sop>`) is automatically added to the stop set [c/sample.h:134-135]().
3.  **Tool-Call Safety**: In batched serve mode, the engine filters non-EOS stop tokens (like role markers) to prevent premature termination during `<tool_call>` blocks caused by quantization noise [c/sample.h:148-154]().

Sources: [c/sample.h:1-158](), [c/tests/test_stops.c:1-147](), [c/tests/test_logit_nan.c:1-71]()

## Grammar-Constrained Decoding

Colibrì implements constrained decoding through a Byte-level Pushdown Automaton (PDA) that interprets a subset of GBNF (GGML Backus-Naur Form). This is primarily used as a **Draft Source** for speculative decoding: tokens forced by the grammar are proposed as drafts, achieving high acceptance rates for structured data like JSON [c/grammar.h:1-12]().

### GBNF PDA Implementation
The `grammar.h` header defines the `GrState` walker, which tracks multiple possible parse stacks in parallel to handle ambiguity [c/grammar.h:40-54]().

*   **`gr_accept`**: Advances the PDA state by consuming a byte. If a byte violates the grammar, it is rejected [c/grammar.h:95-97]().
*   **`gr_forced`**: Identifies deterministic byte sequences. If only one byte is valid according to the grammar, the walker "forces" it into the draft buffer [c/grammar.h:29-31]().
*   **Fail-Safe**: If recursion depth is exceeded or a parse error occurs, the walker disables itself (`alive=0`), allowing generation to continue unconstrained rather than crashing [c/grammar.h:24-25]().

### JSON Schema to GBNF Compiler
`schema_gbnf.h` provides a compiler that translates a subset of JSON Schema into GBNF rules. This allows users to pass a standard schema via the `SCHEMA=` environment variable or API `response_format` [c/schema_gbnf.h:1-26]().

*   **Strict Semantics**: By default, it requires all properties listed in `required` to be present, matching OpenAI's "strict" mode [c/schema_gbnf.h:115-127]().
*   **Whitespace Tolerance**: The compiler inserts `jws` (JSON whitespace) rules at separators to ensure that stray spaces from the model do not break the grammar walker [c/schema_gbnf.h:128-133]().

### Grammar Data Flow
The following diagram illustrates how a JSON Schema is transformed into a constrained generation draft.

**Diagram: Schema to Constrained Draft Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserSchema["JSON Schema {type: object, properties: {score: int}}"]
    end

    subgraph "CodeEntitySpace_schema_gbnf_h"
        S["schema_to_gbnf()"]
        GBNF["GBNF Text: root ::= '{' 'score' ':' integer '}'"]
    end

    subgraph "PD_Engine_grammar_h"
        GP["gr_parse()"]
        GS["GrState"]
        GF["gr_forced()"]
    end

    subgraph "Inference_Loop_colibri_c"
        Draft["Draft Tokens"]
        Spec["Speculative Verification"]
    end

    UserSchema --> S
    S --> GBNF
    GBNF --> GP
    GP --> GS
    GS --> GF
    GF --> Draft
    Draft --> Spec
```
Sources: [c/grammar.h:1-55](), [c/schema_gbnf.h:1-160](), [c/tests/test_grammar.c:20-149](), [c/tests/test_schema_gbnf.c:33-155]()

## Telemetry and Expert Usage

Routing and hardware telemetry are managed via `telemetry.h` and `route_trace.h`.

### Routing Trace and Usage Persistence
The engine tracks which experts are activated across layers to optimize future loading (Auto-Pinning).
*   **`.coli_usage`**: A disk-based history format that stores sparse records of `<layer> <expert> <count>` [c/route_trace.h:19-24]().
*   **`ROUTE_TRACE`**: An environment variable that, when set, triggers the engine to emit a detailed per-token routing stream [c/route_trace.h:46-50]().
*   **`rt_init`**: Initializes the routing telemetry state for a specific engine (e.g., `glm_moe_dsa`, `kimi_k3`) [c/route_trace.h:101-111]().

### Hardware Discovery and Brain Map
*   **`hw_probe`**: Probes the system for CPU model, core counts, and available RAM across Windows, macOS, and Linux [c/telemetry.h:70-117]().
*   **`emap_emit`**: Generates a hex-encoded bitmap of the entire MoE grid for the dashboard, indicating which experts are resident in VRAM, RAM, or remain on Disk [c/telemetry.h:156-178]().

Sources: [c/telemetry.h:1-178](), [c/route_trace.h:1-136]()

## KV Cache Persistence

`kv_persist.h` implements disk-based persistence for the Multi-Head Latent Attention (MLA) KV cache, enabling session resumption without re-processing long prefixes.

*   **`kv_disk_append`**: Writes newly generated tokens to the `.coli_kv` file [c/kv_persist.h:55-84]().
*   **`kv_disk_load`**: Verifies the stored cache against the current model's architecture (layers, ranks, and vocabulary size) before restoring state [c/kv_persist.h:86-122]().

Sources: [c/kv_persist.h:1-122]()

## Batched Decoding and Speculative Verification

`decode_batch.h` provides utilities for handling "ragged" batches where multiple sequences or speculative candidates are processed in a single forward pass.

*   **`coli_kv_row`**: Calculates the memory offset for a specific token position within a KV storage block, abstracting the underlying MLA structure [c/decode_batch.h:10-13]().
*   **`ColiSubmit`**: A structure used to parse the internal `SUBMIT` protocol, which defines generation parameters (temperature, top-p, max tokens) and payload sizes for batched requests [c/decode_batch.h:15-19]().

**Diagram: Batched Decode Mapping**
```mermaid
graph LR
    subgraph "Request_Handling"
        Line["SUBMIT 42 3 1024 ..."]
        Parser["coli_submit_parse()"]
    end

    subgraph "Memory_Layout_decode_batch_h"
        Base["KV Storage Base"]
        Pos["Position Offset"]
        Width["Head Dimension"]
        Row["coli_kv_row()"]
    end

    subgraph "Engine_Tensors_colibri_c"
        Lc["Model->Lc[layer]"]
        Rc["Model->Rc[layer]"]
    end

    Line --> Parser
    Parser --> Row
    Base --> Row
    Pos --> Row
    Width --> Row
    Row --> Lc
    Row --> Rc
```
Sources: [c/decode_batch.h:1-48](), [c/tests/test_decode_batch.c:6-53]()

---

# Page: GPU Backends

# GPU Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPU_BACKENDS.md](GPU_BACKENDS.md)
- [Makefile](Makefile)
- [c/tests/test_v4_cli.py](c/tests/test_v4_cli.py)
- [c/tests/test_v4_ownership.c](c/tests/test_v4_ownership.c)
- [c/tools/clean.py](c/tools/clean.py)
- [c/tools/run_tests.py](c/tools/run_tests.py)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/metal.md](docs/metal.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



The colibrì engine provides optional GPU acceleration backends to offload resident tensors and compute-intensive kernels. While the core engine is designed for high-performance CPU inference with streaming MoE, the GPU backends (CUDA/HIP, Metal, and Vulkan) enable significant speedups by keeping residual layers, attention mechanisms, and resident experts in VRAM.

### Overview of GPU Support

GPU support is opt-in via build-time flags (`CUDA=1`, `HIP=1`, `METAL=1`, or `VK=1`) [Makefile:1-4](). The architecture distinguishes between **Resident Tensors** (stored permanently in VRAM) and **IO Tensors** (streamed from NVMe to RAM).

| Backend | Platform | Primary Technologies | Key Files |
| :--- | :--- | :--- | :--- |
| **CUDA** | NVIDIA | NVCC, Tensor Cores, P2P | [backend_cuda.cu](), [backend_loader.c]() |
| **HIP** | AMD | ROCm, hipBLAS | [backend_cuda.cu]() (via [backend_gpu_compat.h]()) |
| **Metal** | Apple Silicon | Metal Shading Language (MSL) | [backend_metal.mm]() |
| **Vulkan** | Cross-platform | SPIR-V, Compute Shaders | [backend_vulkan.c]() |

---

### System Entity Mapping

The following diagrams bridge the natural language requirements for GPU acceleration to the specific code entities and data structures in the engine.

**Diagram: GPU Tensor Lifecycle and Dispatch**
```mermaid
graph TD
    subgraph "Host Space (colibri.c / quant.h)"
        A["struct QT (Quantized Tensor)"] --> B["QT.cuda (void* DevicePtr)"]
        A --> C["QT.fmt (F32/I4/E8/IQ3)"]
    end

    subgraph "Device Space (backend_cuda.cu / backend_vulkan.c)"
        B --> D["Device Buffer Allocation"]
        D --> E["Weights (Resident)"]
        D --> F["Scales/Zeros"]
    end

    subgraph "Kernel Execution"
        H["coli_cuda_matmul"] --> I["Quantized GEMM Kernels"]
        J["coli_cuda_expert_group"] --> K["Fused MoE Kernel"]
        L["coli_vk_attn_absorb"] --> M["Vulkan SPIR-V Shader"]
    end

    E -- "Dequant-on-use" --> I
    F -- "Scale Application" --> I
    K -- "Async Issue/Take" --> J
```
Sources: [docs/ENVIRONMENT.md:40-44](), [docs/cuda.md:3-7](), [docs/vulkan.md:43-50]()

**Diagram: Multi-GPU and Resident Pipeline**
```mermaid
graph LR
    subgraph "Device Contexts"
        CTX0["DeviceContext[0]"]
        CTX1["DeviceContext[1]"]
    end

    subgraph "Resident Pipeline (COLI_CUDA_PIPE)"
        P1["coli_cuda_pipe_router"]
        P2["pipe_rmsnorm"]
        P3["pipe_gemm"]
    end

    subgraph "Cross-Device Data"
        NC["P2P / Peer Access"]
    end

    CTX0 -- "On-Device Top-K" --> P1
    P1 -- "Residual Stream" --> P2
    CTX0 -- "Expert Accumulation" --> NC
    NC --> CTX1
```
Sources: [docs/cuda.md:120-130](), [docs/ENVIRONMENT.md:65-66](), [GPU_BACKENDS.md:129-135]()

---

### 4.1 CUDA and HIP Backend (backend_cuda.cu)
The NVIDIA/AMD backend provides high-performance kernels for quantized matrix multiplication and fused MoE operations. It supports multi-device setups with peer-to-peer (P2P) memory access for efficient expert accumulation across GPUs [docs/cuda.md:46-51]().

*   **Quantized GEMM:** Implements specialized kernels for `W4A4`, `W4A16`, and grouped `INT4` formats, including the `E8/IQ3` lattice format [docs/cuda.md:128-130]().
*   **Resident Pipeline:** The `COLI_CUDA_PIPE=2` mode keeps the residual stream on-device between layers, minimizing PCIe traffic [docs/cuda.md:120-125]().
*   **Windows DLL Loader:** On Windows, `backend_loader.c` decouples the MinGW-compiled engine from the MSVC-compiled CUDA/HIP DLLs, allowing for a seamless runtime link [GPU_BACKENDS.md:32-38]().

For details, see [CUDA and HIP Backend (backend_cuda.cu)](#4.1).

---

### 4.2 Metal Backend (backend_metal.mm)
The Metal backend is optimized for Apple Silicon and utilizes unified memory to perform zero-copy operations between the CPU and GPU [docs/metal.md:3-7]().

*   **Zero-Copy:** Wraps `malloc`'d slabs into `MTLBuffer` objects for direct GPU access [docs/metal.md:5-7]().
*   **Fused Attention:** Implements custom kernels for MLA (Multi-Head Latent Attention), including `a_qabs` and `a_rope` [docs/metal.md:6-7]().
*   **MoE Async API:** Uses `moe_block_begin/end` to overlap expert loading with GPU computation, improving token throughput [docs/metal.md:44-47]().

For details, see [Metal Backend (backend_metal.mm)](#4.2).

---

### 4.3 Vulkan Backend (backend_vulkan.c)
The Vulkan backend provides cross-platform compute acceleration, supporting hardware from various vendors, including older GPUs dropped by official stacks [docs/vulkan.md:3-7]().

*   **Device Selection:** Automatically picks the most capable discrete or integrated GPU [docs/vulkan.md:17-22]().
*   **VRAM Registry:** Experts are uploaded once at startup into a `VkWArena` suballocator [docs/vulkan.md:47]().
*   **Fused Shaders:** Combines gate, up-projection, and SiLU operations into a single SPIR-V shader pass [docs/vulkan.md:47-49]().

For details, see [Vulkan Backend (backend_vulkan.c)](#4.3).

---

### 4.4 Platform Compatibility and I/O Headers
The GPU backends rely on a suite of compatibility headers to handle cross-platform differences in memory management and file I/O.

*   **compat.h:** Provides shims for `mmap`, `mlock`, and `pread` across Windows, Linux, and macOS [docs/ENVIRONMENT.md:5-7]().
*   **st.h:** Manages `safetensors` shard indexing and prefetching, supporting `O_DIRECT` for high-speed streaming [docs/ENVIRONMENT.md:78-80]().
*   **uring.h:** Enables `io_uring` on Linux for asynchronous expert I/O, critical for maintaining GPU saturation [docs/ENVIRONMENT.md:77-79]().

For details, see [Platform Compatibility and I/O Headers](#4.4).

---

### Build and Linkage Configuration

The following table summarizes the build flags used in the `Makefile` to target different GPU environments.

| Flag | Effect | Toolchain Requirement |
| :--- | :--- | :--- |
| `CUDA=1` | Links `backend_cuda.o` (Linux) | `nvcc` |
| `HIP=1` | Compiles `.cu` as HIP (AMD Linux) | `hipcc` |
| `CUDA_DLL=1` | Builds `coli_cuda.dll` (Windows) | `nvcc` + `cl.exe` |
| `METAL=1` | Enables Metal backend (macOS) | Apple `clang` |
| `VK=1` | Enables Vulkan backend | `libvulkan` + `glslc` |

Sources: [Makefile:1-4](), [GPU_BACKENDS.md:16-20](), [docs/vulkan.md:9-11]()

---

# Page: CUDA and HIP Backend (backend_cuda.cu)

# CUDA and HIP Backend (backend_cuda.cu)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/backend_cuda.cu](c/backend_cuda.cu)
- [c/backend_cuda.h](c/backend_cuda.h)
- [c/backend_gpu_compat.h](c/backend_gpu_compat.h)
- [c/backend_loader.c](c/backend_loader.c)
- [c/build_cuda.bat](c/build_cuda.bat)
- [c/tests/bench_tensor_core.cu](c/tests/bench_tensor_core.cu)
- [c/tests/test_backend_cuda.cu](c/tests/test_backend_cuda.cu)
- [c/tests/test_backend_loader.py](c/tests/test_backend_loader.py)
- [c/tests/test_cuda_env.py](c/tests/test_cuda_env.py)
- [c/tests/test_fp8_cuda.cu](c/tests/test_fp8_cuda.cu)
- [c/tests/test_grouped_g4_cuda.cu](c/tests/test_grouped_g4_cuda.cu)
- [c/tests/test_pipe_cuda.cu](c/tests/test_pipe_cuda.cu)
- [c/tests/test_ragged_attention.cu](c/tests/test_ragged_attention.cu)
- [c/tools/diag_harness.py](c/tools/diag_harness.py)
- [c/tools/requirements.txt](c/tools/requirements.txt)
- [docs/BUILD-cuda-glibc241.md](docs/BUILD-cuda-glibc241.md)
- [docs/windows.md](docs/windows.md)

</details>



The CUDA and HIP backend provides hardware acceleration for NVIDIA and AMD GPUs. It implements a high-performance resident pipeline that minimizes host-device synchronization, specialized kernels for multi-bit quantization (W4A4, W4A16, E8/IQ3), and peer-to-peer (P2P) communication for multi-GPU expert accumulation. The backend is designed to be vendor-agnostic via `backend_gpu_compat.h`, allowing the same source to compile for both CUDA and ROCm/HIP [c/backend_gpu_compat.h:1-20]().

## Multi-Device Initialization and Setup

The backend is initialized via `coli_cuda_init`, which configures a set of specified GPU ordinals [c/backend_cuda.h:28](). It establishes a `DeviceContext` for each GPU, managing independent command streams, memory pools, and persistent scratch buffers for the resident pipeline [c/backend_cuda.cu:70-92]().

### Resident Tensors and Memory Management
Tensors are uploaded to GPU memory as `ColiCudaTensor` objects [c/backend_cuda.cu:49-65](). These are opaque handles to the host engine (`colibri.c`), which only tracks their metadata and residency [c/backend_cuda.h:24-25](). 
*   **Persistent Allocation**: Tensors are uploaded once during model startup to avoid allocation overhead during inference [c/backend_cuda.h:54-59]().
*   **Memory Statistics**: `coli_cuda_stats` provides aggregate or per-device VRAM usage tracking [c/backend_cuda.h:34-35]().
*   **Thread-Local Context**: To avoid the overhead of `cudaSetDevice`, the backend uses a `thread_local` cache of the current active device [c/backend_cuda.cu:144-152]().

"GPU Initialization and Context Mapping"
```mermaid
graph TD
    subgraph "Host Space (colibri.c)"
        MODEL["struct Model"]
        QT_STRUCT["struct QT"]
        MODEL -->|"layers[N].q_a"| QT_STRUCT
    end

    subgraph "Backend Space (backend_cuda.cu)"
        INIT["coli_cuda_init()"]
        CTX["DeviceContext g_ctx[16]"]
        TENSOR["ColiCudaTensor"]
        
        INIT -->|"Allocates"| CTX
        QT_STRUCT -->|"cuda*"| TENSOR
        TENSOR -->|"device"| CTX
    end

    subgraph "GPU Hardware"
        STREAM["cudaStream_t"]
        MEM["VRAM Slabs"]
        CTX --> STREAM
        TENSOR -->|"weights/scales"| MEM
    end
```
Sources: [c/backend_cuda.cu:70-101](), [c/backend_cuda.cu:144-152](), [c/backend_cuda.h:28-35]()

## Quantized GEMM Kernels

The backend supports several quantization formats to fit large models like GLM-5.2 into consumer VRAM.

### W4A16 and Grouped INT4
For the shared experts and resident MLP layers, the engine uses `shared_mlp_w4a16`. This kernel keeps 4-bit weights packed in VRAM, dequantizes them to FP16 per tile, and uses Tensor Cores for accumulation [c/backend_cuda.h:91-93]().
*   **Grouped Quantization (fmt=4)**: Supports per-group scales (e.g., `gs=64`) instead of per-row scales, improving accuracy for sensitive weights [c/backend_cuda.cu:54-56](). The `offset_to_signed_s4` kernel handles the XOR 0x88 conversion for device-side signed math [c/tests/test_grouped_g4_cuda.cu:78-80]().

### E8 / IQ3 Lattice Quantization (fmt=6)
The `fmt=6` format implements a grid-based lattice quantization (3.06 bits/weight). 
*   **Codebook Management**: The E8 codebook is uploaded once to GPU constant memory (`c_e8_grid`) to ensure consistency with the CPU decoder [c/backend_cuda.cu:175-176]().
*   **In-Block Dequantization**: E8 scales are stored inside the 98-byte super-blocks (`COLI_E8_BBYTES`), requiring byte-wise assembly in the kernel via `e8_ld_u32` [c/backend_cuda.cu:158-161, 187-190]().

Sources: [c/backend_cuda.cu:54-56](), [c/backend_cuda.cu:158-176](), [c/backend_cuda.h:91-93](), [c/tests/test_grouped_g4_cuda.cu:78-80]()

## The Resident Pipeline

To minimize PCIe overhead, the backend implements a "resident pipeline" (`pipe_*` functions). This keeps residual tensors on the GPU between operations, crossing back to the host only when necessary [c/backend_cuda.h:138-165]().

### Core Pipeline Primitives
*   **`coli_cuda_pipe_rmsnorm`**: Fused RMSNorm kernel [c/backend_cuda.h:154-155]().
*   **`coli_cuda_pipe_rope`**: Rotary Positional Embedding applied directly to device-resident KV/Query tensors [c/backend_cuda.h:161-163]().
*   **`coli_cuda_pipe_gemm`**: Performs matrix multiplication using a resident input and producing a resident output [c/backend_cuda.h:151-152]().
*   **`coli_cuda_pipe_router`**: On-device Top-K selection for MoE routing. It computes the sigmoid router logic and returns selected expert indices to the host [c/backend_cuda.h:159-160]().

### P2P Expert Accumulation and Async MoE
For multi-GPU setups, the MoE block uses `coli_cuda_expert_group_issue` and `coli_cuda_expert_group_take` to overlap computation with I/O [c/backend_cuda.h:101-105]().
1.  **Issue**: Launches the expert kernels on the device stream and returns immediately [c/backend_cuda.cu:81-84]().
2.  **Take**: Synchronizes the stream and returns the pinned result rows to the host [c/backend_cuda.h:105]().

"Resident Pipeline Data Flow"
```mermaid
graph LR
    subgraph "Host (CPU)"
        INPUT["Input Token"]
        ROUTER_OUT["Expert Indices/Weights"]
    end

    subgraph "GPU Device Context"
        X_DEV["pipe_buf[x] (Residual)"]
        NORM["pipe_rmsnorm"]
        ROPE["pipe_rope"]
        GEMM["pipe_gemm"]
        ROUTER["pipe_router"]
        
        X_DEV --> NORM
        NORM --> GEMM
        GEMM --> ROPE
        ROPE --> ROUTER
        ROUTER --> ROUTER_OUT
    end

    INPUT --> X_DEV
```
Sources: [c/backend_cuda.cu:79-84](), [c/backend_cuda.h:101-105](), [c/backend_cuda.h:138-165]()

## Ragged Attention for Speculative Decoding

Speculative decoding requires verifying multiple draft tokens in parallel. The backend provides `coli_cuda_attention_project_ragged` to handle this [c/backend_cuda.h:133-137]().
*   **Ragged Input**: verification sequences have different lengths. The kernel accepts arrays of pointers to KV keys, latents, and RoPE tensors via `RaggedKVEntry` [c/backend_cuda.cu:27-32, 63]().
*   **Fused Projection**: The kernel fuses the MLA weight absorption with the `o_proj` matrix multiplication [c/backend_cuda.h:133-134](). This is validated against a CPU reference in `test_ragged_attention.cu` [c/tests/test_ragged_attention.cu:35-41]().

Sources: [c/backend_cuda.cu:27-32](), [c/backend_cuda.h:133-137](), [c/tests/test_ragged_attention.cu:35-41]()

## Windows Runtime Loader (backend_loader.c)

On Windows, the CUDA backend is compiled into a standalone DLL (`coli_cuda.dll`) using MSVC and `nvcc` [c/backend_loader.c:1-8](). The main engine, typically built with MinGW-w64, loads this DLL at runtime [c/backend_loader.c:11-14]().

*   **Decoupling**: This split allows the engine to be distributed as a MinGW-compiled binary while the DLL handles the MSVC-coupled CUDA runtime [c/backend_loader.c:3-9]().
*   **Function Dispatch**: `backend_loader.c` defines function pointers for every `coli_cuda_*` symbol and resolves them via `RESOLVE` macros [c/backend_loader.c:53-90, 102-108]().
*   **Fallback**: If `coli_cuda.dll` is missing, the loader returns 0 or no-ops, and the engine falls back to CPU [c/backend_loader.c:13-14](). This "miss" contract is verified by `test_backend_loader.py` [c/tests/test_backend_loader.py:1-11]().

Sources: [c/backend_loader.c:1-20](), [c/backend_loader.c:53-108](), [c/build_cuda.bat:90-95](), [c/tests/test_backend_loader.py:1-11]()

---

# Page: Metal Backend (backend_metal.mm)

# Metal Backend (backend_metal.mm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SUMMARY.md](SUMMARY.md)
- [c/backend_metal.h](c/backend_metal.h)
- [c/backend_metal.mm](c/backend_metal.mm)
- [c/tests/test_backend_metal.mm](c/tests/test_backend_metal.mm)
- [c/tests/test_gemm_largebatch.mm](c/tests/test_gemm_largebatch.mm)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/metal.md](docs/metal.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



The Metal backend provides hardware acceleration for Apple Silicon (M-series) GPUs. It implements a zero-copy architecture that leverages unified memory to execute routed-expert SwiGLU kernels, fused attention layers, and large GEMMs directly on host-allocated memory slabs.

## Overview and Initialization

The backend is implemented in `backend_metal.mm` using Objective-C++ and the Metal framework. Unlike the CUDA backend, it uses runtime shader compilation via `newLibraryWithSource:`, removing the need for an offline `metallib` compilation step [c/backend_metal.mm:1-2]().

### Initialization Flow
The `coli_metal_init` function sets up the global Metal state:
1.  **Device Discovery**: Selects the default `MTLDevice` [c/backend_metal.mm:610]().
2.  **Shader Compilation**: Compiles the `SHADER` source string into an `MTLLibrary` [c/backend_metal.mm:613]().
3.  **Pipeline State Objects (PSOs)**: Creates specialized PSOs for `mm_gemv`, `moe_gemv`, `moe_silu`, and fused attention kernels (`a_rmsnorm`, `a_rope`, `a_smax`, `a_clat`) [c/backend_metal.mm:620-660]().
4.  **Residency Set (E5)**: If `COLI_METAL_RESSET=1` is set on macOS 15+, initializes an `MTLResidencySet` to batch resource residency declarations [c/backend_metal.mm:668-680]().

**Sources:** [c/backend_metal.mm:1-25](), [c/backend_metal.mm:605-690](), [c/backend_metal.h:12-23]()

---

## Zero-Copy Memory Management

The backend utilizes Apple Silicon's unified memory by wrapping `malloc`'d or `mmap`'d host slabs in `MTLBuffer` objects using `newBufferWithBytesNoCopy` [c/backend_metal.mm:530]().

### Slab Registration
*   **`coli_metal_register`**: Takes a page-aligned host pointer and wraps it. It maintains a global `g_slabs` registry to map host addresses to GPU `MTLBuffer` handles and `gpuAddress` values [c/backend_metal.mm:520-550]().
*   **Alignment Requirements**: Host allocations must be aligned to the Apple page size (16,384 bytes) [c/backend_metal.h:58-59]().
*   **Address Resolution**: During kernel dispatch, host pointers are resolved to GPU addresses by finding the containing slab in the registry [c/backend_metal.mm:568-575]().

### MTLResidencySet (Experiment E5)
To eliminate the ~25.9s overhead of calling `useResource:` for thousands of experts, the E5 experiment introduces a process-lifetime residency set attached to the command queue [SUMMARY.md:9-17]().
*   **Batching**: `resset_add` adds buffers to the set and sets a dirty flag [SUMMARY.md:46-56]().
*   **Flushing**: `moe_submit` calls `resset_flush()` to commit all pending additions in a single Metal API call before execution [SUMMARY.md:63-65]().

**Sources:** [c/backend_metal.mm:520-560](), [c/backend_metal.h:54-63](), [SUMMARY.md:1-74]()

---

## Fused Attention Kernels

For the GLM-5.2 Multi-Head Latent Attention (MLA), the backend implements a fused decode path that executes a full layer in a single command buffer [c/backend_metal.h:65-71]().

### Kernel Sequence
1.  **`a_rmsnorm`**: In-place RMSNorm using threadgroup reductions [c/backend_metal.mm:107-116]().
2.  **`a_qabs`**: Latent absorption for Queries.
3.  **`a_rope`**: Interleaved partial Rotary Positional Embedding (RoPE) [c/backend_metal.mm:118-125]().
4.  **`a_smax`**: Fused Softmax over the KV cache.
5.  **`a_clat`**: Latent KV cache projection and accumulation.

### Data Flow: Attention Dispatch
```mermaid
graph TD
    subgraph "Host (colibri.c)"
        Call["coli_metal_attn_decode()"]
    end

    subgraph "Metal Command Buffer"
        RMS["a_rmsnorm (In-place)"]
        QA["a_qabs (Query Absorption)"]
        RoPE["a_rope (Partial RoPE)"]
        Smax["a_smax (Softmax)"]
        Out["a_clat (Output Projection)"]
    end

    Call --> RMS
    RMS --> QA
    QA --> RoPE
    RoPE --> Smax
    Smax --> Out
    Out --> Result["float* out"]
```

**Sources:** [c/backend_metal.mm:103-125](), [c/backend_metal.h:115-121]()

---

## Streaming MoE Pipeline

The MoE implementation uses a two-phase async API to overlap expert I/O with GPU computation.

### Parallel Top-8 Selection
The `coli_metal_rtop8` function (gated by `COLI_RTOP8`) performs expert selection using SIMD-group shuffles. It processes expert scores in parallel across 32-lane threadgroups, validated for arbitrary expert counts up to 256 [c/backend_metal.h:96-112]().

### Expert GEMV (`moe_gemv`)
The routed expert kernel uses "bindless" execution. Instead of binding each expert weight buffer, it passes an array of `uint64_t` GPU addresses (`waddr`, `saddr`) to the kernel [c/backend_metal.mm:70-75]().
*   **Performance**: Uses 8-value loads and one SIMDGROUP per output row, achieving high bandwidth on M-series hardware [c/backend_metal.mm:68-69]().
*   **Formats**: Supports `f32` (fmt=0), `int8` (fmt=1), `int4` (fmt=2), `int2` (fmt=3), `grouped int4` (fmt=4), and `FP8-e4m3` (fmt=8) [c/backend_metal.mm:11-25]().

### Two-Phase Execution
1.  **`moe_block_begin`**: Encodes the SwiGLU operations for all currently resident experts into a command buffer and commits it to the GPU [c/backend_metal.h:135-141]().
2.  **`moe_block_end`**: Waits for the GPU to finish and then performs a scatter-add of the results into the residual stream [c/backend_metal.h:142-143]().

**Sources:** [c/backend_metal.mm:66-99](), [c/backend_metal.h:96-112](), [c/backend_metal.h:135-144]()

---

## Large-Batch GEMM Chunking

For long-context prefill (large $S$), the `coli_metal_gemm` function handles massive matmuls.

### The Grid Limit Issue
Standard Metal dispatch grids are limited by `maxComputeWorkgroupsPerGrid`. For extremely large contexts, the total number of threadgroups can exceed device limits [c/tests/test_gemm_largebatch.mm:4-9]().
*   **Chunking**: The `COLI_GEMM_CHUNK=1` setting (default) splits large GEMM dispatches into $\le 2^{25}$-thread chunks [docs/ENVIRONMENT.md:64]().
*   **Determinism**: While numerically accurate, floating-point non-associativity in parallel reductions can cause minor logit divergence compared to CPU execution [docs/metal.md:8-16]().

**Sources:** [c/backend_metal.h:94-95](), [c/tests/test_gemm_largebatch.mm:1-20](), [docs/metal.md:1-16](), [docs/ENVIRONMENT.md:64-65]()

---

## Performance Tuning and Diagnostics

### Keep-Alive Spinner
The `COLI_METAL_SPIN=1` experiment (controlled via `coli_metal_spin_start/stop`) runs a low-priority no-op kernel to prevent the GPU from entering low-power states between tokens, reducing dispatch latency [c/backend_metal.h:60-61]().

### Performance Considerations
On Apple Silicon, the CPU and GPU share a power envelope. Active OpenMP spinning on the CPU can rob the GPU of thermal headroom.
*   **Recommendation**: Set `COLI_METAL_GEMM_MIN` to tune the threshold for GPU GEMM dispatch (default 16) [docs/ENVIRONMENT.md:61]().
*   **Prefill**: `COLI_METAL_PREFILL=1` enables GPU-accelerated attention for prefill ($S>4$) [docs/ENVIRONMENT.md:63]().

### Diagnostic API
The backend provides detailed telemetry for profiling:
*   `coli_metal_moe_counts`: Tracks GPU blocks, CPU fallbacks, and expert counts [c/backend_metal.h:124]().
*   `coli_metal_moe_times`: Breaks down time into setup, GPU execution, and scatter phases [c/backend_metal.h:125]().

**Entity Association Map**
```mermaid
graph LR
    subgraph "Environment Variables"
        CM["COLI_METAL=1"]
        CR["COLI_METAL_RESSET=1"]
        CS["COLI_METAL_SPIN=1"]
    end

    subgraph "Code Entities (backend_metal.mm)"
        Init["coli_metal_init()"]
        Reg["coli_metal_register()"]
        MoeB["moe_block_begin()"]
        Spin["g_spin_active"]
    end

    CM --> Init
    CR --> Init
    CS --> Spin
    Reg -- "wraps" --> MTLB["MTLBuffer (NoCopy)"]
    MoeB -- "dispatches" --> MG["moe_gemv kernel"]
```

**Sources:** [c/backend_metal.h:123-131](), [docs/ENVIRONMENT.md:60-66](), [c/backend_metal.mm:668-680]()

---

# Page: Vulkan Backend (backend_vulkan.c)

# Vulkan Backend (backend_vulkan.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/backend_vulkan.c](c/backend_vulkan.c)
- [c/backend_vulkan.h](c/backend_vulkan.h)
- [c/shaders/attention_absorb.comp](c/shaders/attention_absorb.comp)
- [c/shaders/qmatmul.comp](c/shaders/qmatmul.comp)
- [c/shaders/qmatmul.spv](c/shaders/qmatmul.spv)
- [c/shaders/qmatmul_gate_up.comp](c/shaders/qmatmul_gate_up.comp)
- [c/shaders/rmsnorm.comp](c/shaders/rmsnorm.comp)
- [c/tests/test_vk_mxfp4.c](c/tests/test_vk_mxfp4.c)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/metal.md](docs/metal.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



The Vulkan backend provides cross-platform GPU acceleration for the `colibrì` engine, targeting any hardware with a Vulkan 1.2 compatible driver [c/vulkan.md:1-4](). Unlike the discrete-CUDA path which avoids PCIe copies for streamed experts, the Vulkan backend is specifically optimized for **unified memory** architectures (like the Strix Halo iGPU), where weight "uploads" write into `HOST_VISIBLE | DEVICE_LOCAL` memory shared by the CPU and GPU [c/backend_vulkan.c:1-6]().

## Device Selection and Initialization

The backend initializes via `coli_vk_init`, which selects the most capable physical device (preferring discrete over integrated) [c/backend_vulkan.h:19](), [c/vulkan.md:17-20](). 

### Memory Management and ReBAR
*   **Memory Types**: The backend distinguishes between `memtype` (HOST_VISIBLE|HOST_COHERENT, ideally DEVICE_LOCAL) for weights/inputs and `memtype_cached` (HOST_CACHED) for buffers the CPU must read back, such as matmul outputs [c/backend_vulkan.c:50-51]().
*   **Resizable BAR**: On discrete cards, ReBAR is required. Without it, the `DEVICE_LOCAL` host-visible window is often limited to 256MB, forcing the driver to spill weights into system RAM and causing catastrophic performance degradation (measured 0.11 vs 0.24 tok/s) [c/vulkan.md:29-37]().
*   **Secondary GPU (COLI_VK_DEV2)**: The engine supports a secondary GPU path via `coli_vk_init_dev2` [c/backend_vulkan.h:78](). This device acts as a self-contained context that hosts only tier experts and runs the asynchronous expert-group pipeline [c/backend_vulkan.h:72-77]().

### VRAM Pressure and Eviction
The backend utilizes `VK_EXT_memory_priority` to protect the attention working set (KV cache, scratches) from being evicted during VRAM oversubscription [c/backend_vulkan.c:98-102]().
*   **Priority Bracketing**: The engine sets a lower priority (e.g., 0.4) for bulk expert-tier weights via `coli_vk_alloc_priority`, while pinning the KV mirror and scratches at 1.0 [c/backend_vulkan.h:24-31]().
*   **Memory Budget**: Uses `VK_EXT_memory_budget` to report real-time usage and budget in GB [c/backend_vulkan.h:32]().

Sources: [c/backend_vulkan.c:43-51](), [c/backend_vulkan.c:112-139](), [c/backend_vulkan.h:19-32](), [c/vulkan.md:29-38]()

## Shader Architecture and Kernels

Shaders are written in GLSL and compiled to SPIR-V. The engine looks for compiled `.spv` files in a directory defined by `COLI_VK_SHADERS` [c/vulkan.md:39-41]().

### Quantized Matmul (qmatmul.comp)
The core kernel supports `int8`, `int4`, `grouped int4`, and `int3-g64` formats [c/shaders/qmatmul.comp:29-33]().
*   **Shared Staging**: For input dimensions $I \le 6144$, the kernel stages the activation vector `x` into shared memory (`xsh`) once per workgroup, avoiding repeated reads over the BAR [c/shaders/qmatmul.comp:35-41]().
*   **Subgroup Arithmetic**: Uses `GL_KHR_shader_subgroup_arithmetic` for reductions. One subgroup processes one output row, using `subgroupAdd` to replace heavy shared-memory tree reductions [c/shaders/qmatmul.comp:10-19]().

### Fused Expert Kernels (qmatmul_gate_up.comp)
To reduce dispatch overhead and memory traffic, the first half of the expert MLP is fused into a single kernel [c/backend_vulkan.h:43-51]().
*   **Mechanism**: Computes `hidden[s,o] = silu(gate(x)) * up(x)` [c/shaders/qmatmul_gate_up.comp:2-6]().
*   **Optimization**: Activations are read once and reused for both the gate and up projections, halving activation traffic [c/shaders/qmatmul_gate_up.comp:7-9]().

### MLA Attention Core (attention_absorb.comp)
The `attention_absorb` kernel implements the Multi-Head Latent Attention core in a single dispatch [c/shaders/attention_absorb.comp:2-5]().
*   **Persistent KV Cache**: Latent (`lc`) and RoPE (`rc`) caches live in persistent per-layer device buffers [c/shaders/attention_absorb.comp:24-25]().
*   **Weight Absorption**: Queries are absorbed into the latent space (`qabs`) on-device before computing scores over the causal window [c/shaders/attention_absorb.comp:6-10]().
*   **Fused O-Projection**: A variant `coli_vk_attention_absorb_o` fuses the attention core with the final output projection so the context vector never leaves GPU memory [c/backend_vulkan.h:120-123]().

Sources: [c/shaders/qmatmul.comp:1-140](), [c/shaders/qmatmul_gate_up.comp:1-105](), [c/shaders/attention_absorb.comp:1-140](), [c/backend_vulkan.h:101-123]()

## Expert Pipeline and Data Flow

The Vulkan backend implements an asynchronous expert-group pipeline to overlap CPU and GPU execution during MoE inference [c/backend_vulkan.h:60-66]().

### Async Expert Grouping
1.  **`coli_vk_expert_group_issue`**: Submits a batch of experts (gate+up+down) to the GPU and returns immediately. Hidden states stay in GPU scratch memory (`eg_h`) [c/backend_vulkan.c:68-76](), [c/backend_vulkan.h:63-65]().
2.  **CPU Concurrent Work**: While the GPU is processing the "hot" experts, the CPU computes the remaining experts in the batch-union [c/vulkan.md:47]().
3.  **`coli_vk_expert_group_take`**: Joins the GPU execution via a fence wait and reads back the final packed results [c/backend_vulkan.h:66]().

### Entity Relationship Diagram
```mermaid
graph TD
    subgraph "Host Application (colibri.c)"
        "A[coli_vk_init]" --> "B[Device Context G]"
        "C[coli_vk_kv_row]" -- "Upload" --> "D[VkKvLayer]"
        "E[coli_vk_expert_group_issue]" --> "F[eg_cmd Buffer]"
    end

    subgraph "Vulkan Backend (backend_vulkan.c)"
        "B" --> "G1[VkWArena Suballocator]"
        "F" --> "H[VkQueue Submit]"
        "D" --> "I[Persistent Buffers LB/RB]"
    end

    subgraph "Shaders (SPIR-V)"
        "H" --> "K[qmatmul_gate_up.comp]"
        "K" --> "L[qmatmul.comp Down]"
        "I" --> "M[attention_absorb.comp]"
    end

    "L" -- "Fence Signal" --> "N[coli_vk_expert_group_take]"
    "M" -- "Fence Signal" --> "O[Readback Output]"
```
Sources: [c/backend_vulkan.c:21-105](), [c/backend_vulkan.h:53-66](), [c/vulkan.md:43-50]()

## Implementation Details

### VkWArena Suballocator
To avoid the overhead of frequent `vkAllocateMemory` calls, the backend uses a scratch suballocator (`Scratch` struct) [c/backend_vulkan.c:29-31]().
*   **Static Buffers**: Large scratch buffers for activations (`eg_x`), hidden states (`eg_h`), and outputs (`eg_y`) are allocated at startup [c/backend_vulkan.c:67-71]().
*   **Resubmit Cache**: The backend caches descriptor sets and command buffer state. If the bound tensor, shape, or scratch buffers are unchanged (common in hot-expert loops), it skips `vkUpdateDescriptorSets` and command re-recording [c/backend_vulkan.c:90-95]().

### Performance Summary
| Component | Acceleration | Env Var |
| :--- | :--- | :--- |
| **Hot Experts** | Fused MLP (Gate+Up+Down) | `COLI_VK_EXPERTS=N` |
| **Dense Layers** | Resident Projections | `COLI_VK_DENSE=1` |
| **Attention** | MLA Absorption + KV Cache | `COLI_VK_ATTN=1` |
| **iGPU Opt** | Host-Visible DEVICE_LOCAL | (Automatic) |

Sources: [c/backend_vulkan.c:90-97](), [c/backend_vulkan.h:70-71](), [c/vulkan.md:43-50]()

---

# Page: Platform Compatibility and I/O Headers

# Platform Compatibility and I/O Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/performance_report.yml](.github/ISSUE_TEMPLATE/performance_report.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [c/compat.h](c/compat.h)
- [c/iobench.c](c/iobench.c)
- [c/setup.sh](c/setup.sh)
- [c/st.h](c/st.h)
- [c/tests/test_compat_direct.c](c/tests/test_compat_direct.c)
- [c/tests/test_json.c](c/tests/test_json.c)
- [c/tests/test_pipe_block.c](c/tests/test_pipe_block.c)
- [c/tests/test_st_mirror.c](c/tests/test_st_mirror.c)
- [c/tests/test_st_pread.c](c/tests/test_st_pread.c)
- [c/tests/test_uring.c](c/tests/test_uring.c)
- [c/uring.h](c/uring.h)

</details>



This page documents the support headers and utilities used by the `colibrì` engine to ensure cross-platform portability, high-performance asynchronous I/O, and efficient weight loading.

## Platform Compatibility (compat.h)

The `c/compat.h` header is a portability shim for **Windows (MinGW-w64)** and **macOS (Apple Silicon)** [c/compat.h:1-2](). On Linux, it is a no-op [c/compat.h:3-4]().

### Windows Implementation Details
Windows requires significant shimming to match the engine's POSIX-heavy I/O patterns:
*   **`pread`**: Implemented as `compat_pread` using `ReadFile` with an `OVERLAPPED` structure to ensure thread-safety (no shared file pointer) and support for offsets >4 GB [c/compat.h:149-152](). It bypasses CRT text-mode translation to prevent `0x0A` byte corruption [c/compat.h:98-102]().
*   **`posix_fadvise`**: Windows lacks a direct equivalent. `POSIX_FADV_WILLNEED` is implemented by issuing an overlapped background `ReadFile` into a throwaway 4K-aligned buffer to warm the standby page cache [c/compat.h:105-146]().
*   **O_DIRECT**: Emulated via `compat_open_direct` using `FILE_FLAG_NO_BUFFERING` [c/compat.h:182-185](). This requires 4K alignment for all reads, which the engine enforces [c/tests/test_compat_direct.c:3-4]().
*   **`compat_meminfo`**: Uses `GlobalMemoryStatusEx` to provide `ullAvailPhys`, approximating the `MemAvailable` metric used for expert cache sizing [c/compat.h:70-71]().
*   **`compat_rename`**: Uses `MoveFileEx` with `MOVEFILE_REPLACE_EXISTING` because the standard CRT `rename` fails if the destination exists, which would break atomic telemetry updates [c/compat.h:67-69]().

### macOS Implementation Details
*   **Readahead**: `POSIX_FADV_WILLNEED` maps to `F_RDADVISE` via `fcntl` [c/compat.h:34-39](). `DONTNEED` is a no-op as XNU's unified buffer cache self-regulates [c/compat.h:20-24]().
*   **Direct I/O**: `compat_open_direct` uses `F_NOCACHE` to bypass the unified buffer cache [c/compat.h:49-53]().

Sources: [c/compat.h:1-185](), [c/tests/test_compat_direct.c:1-4]()

## Safetensors and Multi-Drive Support (st.h)

`c/st.h` manages the indexing and on-demand loading of tensors. It replaces standard `mmap` with `pread` to avoid the "RSS bug" where the entire model stays resident in memory, ensuring RAM stays dense with only the active cache [c/st.h:1-6]().

### Key Features
*   **Hash Map Indexing**: Uses `st_hash` [c/st.h:76-80]() and an open-addressing hash table (`hidx`) to map tensor names to indices. This reduced metadata lookup time from seconds to milliseconds for the ~120k tensors in GLM-5.2 [c/st.h:55-58]().
*   **Twin FDs**: For every shard, it maintains a standard `fds` and a `dfds` (O_DIRECT) twin [c/st.h:45-46](). `st_open_fd` handles the eager opening of these twins [c/st.h:141-158]().
*   **Mirror/Multi-SSD Support**: `shards` supports `nrep` replica copies [c/st.h:54](). `st_mirror_add` allows registering additional model copies on different drives [c/tests/test_st_mirror.c:116-117](). If a file in the mirror matches the primary's size and header, it is accepted into the `mfds` array [c/st.h:51-53]().
*   **Dtype Conversion**: Includes optimized conversion from `BF16` [c/st.h:122-124](), `F16` [c/st.h:125-139](), and `F8_E8M0` [c/st.h:182-185]() to `F32`.

### I/O Data Flow
```mermaid
graph TD
    subgraph "Logic (colibri.c)"
        "A[expert_load]" --> "B[st_read_raw]"
        "C[pilot_thread]" --> "D[st_prefetch]"
    end

    subgraph "Indexing (st.h)"
        "B" --> "E[st_find via hidx]"
        "E" --> "F[st_direct_fd_rep]"
        "D" --> "G[st_fd_rep]"
    end

    subgraph "Platform Shim (compat.h)"
        "F" -- "Read" --> "H[pread / compat_pread]"
        "G" -- "Hint" --> "I[posix_fadvise / compat_fadvise]"
    end
```
Sources: [c/st.h:27-185](), [c/tests/test_st_mirror.c:1-141]()

## Linux Async I/O (uring.h)

For Linux, `c/uring.h` provides a minimal wrapper around `io_uring` to maximize NVMe throughput during expert streaming.

*   **Async Submission**: `coli_uring_prep_read` queues reads with `IOSQE_ASYNC` [c/uring.h:89-113](). This ensures that even buffered reads do not block the submission thread on filesystems without native nonblocking support [c/uring.h:99-103]().
*   **Batching**: `UringBatch` (used in `colibri.c` for expert loads) allows submitting multiple reads in a single syscall via `coli_uring_enter` [c/uring.h:115-125]().
*   **Zero-Spin Reaping**: CQEs are reaped via `coli_uring_peek`, which uses atomic load-acquire on the completion ring head [c/uring.h:127-134]().
*   **Worker Limits**: `coli_uring_set_workers` configures the `io-wq` bounded and unbounded worker pools [c/uring.h:84-87]().

Sources: [c/uring.h:5-134](), [c/tests/test_uring.c:15-45]()

## Performance Benchmarking (iobench.c)

`c/iobench.c` is a microbenchmark that simulates the engine's I/O pattern: multiple threads performing random reads of expert-sized blocks (default 19MB for GLM-5.2) [c/iobench.c:1-5]().

*   **Parallelism**: Uses OpenMP `#pragma omp parallel` to simulate concurrent `expert_load` calls [c/iobench.c:55-56]().
*   **Direct I/O Validation**: Compares `O_DIRECT` (or `F_NOCACHE`/`NO_BUFFERING`) against buffered I/O [c/iobench.c:26-41]().
*   **Cache Awareness**: Uses a fixed seed for random offsets to ensure reproducibility, while ensuring offsets are 4K aligned to satisfy direct I/O requirements [c/iobench.c:52-53]().
*   **Memory Alignment**: Uses `posix_memalign` (mapped to `_aligned_malloc` on Windows) to ensure buffers meet hardware requirements [c/iobench.c:57]().

Sources: [c/iobench.c:1-69]()

## JSON Parser (json.h)

`c/json.h` is a minimal, header-only recursive descent parser used primarily for parsing `safetensors` headers and `colibri.fmt` metadata stamps [c/st.h:59-69]().

*   **`jval` Structure**: Represents the JSON tree using a type enum (`jtype`) and a union for values (number, string, boolean, or children for arrays/objects) [c/json.h:12-23]().
*   **Memory Management**: Strings are duplicated into stable heap allocations via `j_dup` to support the long-lived metadata indexing in `shards` [c/json.h:25-38]().

### Code Entity Mapping
```mermaid
graph LR
    subgraph "Input Data"
        "HDR[Safetensors Header String]"
    end

    subgraph "Parser (json.h)"
        "HDR" --> "JP[json_parse]"
        "JP" --> "JV[jval tree]"
        "JV" -- "type == J_OBJ" --> "JG[json_get]"
    end

    subgraph "Consumer (st.h)"
        "JG" --> "ST[st_init_multi]"
        "ST" --> "IDX[shards.hidx]"
        "ST" --> "FMT[shards.fmt_name / fmt_val]"
    end
```
Sources: [c/json.h:12-147](), [c/st.h:19-73]()

## Summary of I/O Components

| Component | File | Role | Platform |
| :--- | :--- | :--- | :--- |
| **Compat Shim** | `compat.h` | `pread`, `fadvise`, `O_DIRECT` emulation | Windows/macOS |
| **Tensor Index** | `st.h` | Hash-mapped metadata, multi-drive logic, BF16/F16 conv | All |
| **Async I/O** | `uring.h` | `io_uring` submission and reaping | Linux |
| **Benchmark** | `iobench.c` | NVMe throughput microbenchmark | All |
| **Metadata** | `json.h` | Minimal JSON parser for headers | All |

Sources: [c/compat.h:1-5](), [c/st.h:1-6](), [c/uring.h:1-6](), [c/iobench.c:1-5](), [c/json.h:1-4]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [c/Makefile](c/Makefile)
- [c/colibri.c](c/colibri.c)
- [c/tests/test_inkling_prefix_serve.py](c/tests/test_inkling_prefix_serve.py)
- [c/tools/oracle-requirements.txt](c/tools/oracle-requirements.txt)

</details>



The colibrì build system is designed for high-performance C compilation with minimal dependencies. It focuses on leveraging platform-specific SIMD instructions (AVX2/AVX-512 on x86-64, NEON/i8mm on ARM) and OpenMP for parallelizing weight dequantization and I/O operations. The primary build interface is a standard `Makefile` that supports cross-compilation and multi-backend (CPU/CUDA/HIP/Metal) configurations.

## Overview of the Build Pipeline

The build process transforms the C source files into optimized binaries for inference and benchmarking. It uses `-dumpmachine` to detect the target triplet, allowing it to apply the most efficient compiler flags for the specific CPU architecture and operating system [c/Makefile:1-12]().

### Compilation Flow
The following diagram illustrates how source files and headers are composed into the final binaries:

**Binary Dependency Graph**
```mermaid
graph TD
    subgraph "Headers"
        ST["st.h (Safetensors)"]
        JSON["json.h (Parser)"]
        TOK["tok.h (Tokenizer)"]
        COMPAT["compat.h (Portability)"]
        RANS["rans.h (Entropy Codec)"]
    end

    subgraph "Source Files"
        COLIBRI_C["colibri.c (GLM-5.2 Engine)"]
        OLMOE_C["olmoe.c (Stage-A Engine)"]
        INKLING_C["inkling.c (975B Engine)"]
        KIMI_C["kimi_k3.c (2.8T Engine)"]
    end

    subgraph "Binaries"
        COLIBRI_BIN["colibri (Executable)"]
        OLMOE_BIN["olmoe (Executable)"]
        INKLING_BIN["inkling (Executable)"]
        KIMI_BIN["kimi_k3 (Executable)"]
    end

    COLIBRI_C --> COLIBRI_BIN
    ST --> COLIBRI_C
    JSON --> COLIBRI_C
    TOK --> COLIBRI_C
    COMPAT --> ST
    RANS --> COLIBRI_C

    OLMOE_C --> OLMOE_BIN
    INKLING_C --> INKLING_BIN
    KIMI_C --> KIMI_BIN
```
**Sources:** [c/Makefile:180-210](), [c/colibri.c:20-65]()

## Platform Detection and Toolchains

The `Makefile` distinguishes between **Darwin** (macOS), **Windows** (MinGW-w64/MSYS2), and **Linux** (x86-64/AARCH64/PPC64) to handle differences in compiler availability and OpenMP linking.

| Feature | macOS (Darwin) | Windows (MinGW) | Linux (x86-64) | Linux (AARCH64) |
| :--- | :--- | :--- | :--- | :--- |
| **Compiler** | `clang` [c/Makefile:45]() | `gcc` [c/Makefile:80]() | `gcc` [c/Makefile:136]() | `gcc` [c/Makefile:111]() |
| **SIMD** | NEON/i8mm [c/Makefile:59]() | AVX2/VNNI [c/Makefile:76]() | AVX2/AVX-512 [c/Makefile:142]() | NEON/i8mm [c/Makefile:117]() |
| **OpenMP** | `libomp` (Brew) [c/Makefile:49]() | `libgomp` [c/Makefile:82]() | `libgomp` [c/Makefile:142]() | `libgomp` [c/Makefile:131]() |
| **Default ARCH** | native [c/Makefile:60]() | `x86-64-v3` [c/Makefile:81]() | `native` [c/Makefile:141]() | `native` [c/Makefile:112]() |

### SIMD and Feature Detection
On `aarch64`, the system probes `/proc/cpuinfo` for `asimddp` (Dot Product) and `i8mm` (Matrix Multiply) features if the compiler does not automatically enable them with `-mcpu=native` [c/Makefile:115-125](). On x86-64, `ARCH=native` unlocks `AVX-VNNI` kernels (e.g., `dot_i8i8`) which are otherwise compiled out for portability [c/Makefile:76-79]().

**Sources:** [c/Makefile:1-146]()

## Makefile Targets

The build system provides specific targets for different model architectures and distribution needs.

*   **`make colibri`**: The primary target for the GLM-5.2 engine [c/Makefile:180]().
*   **`make portable`**: Forces `ARCH=x86-64-v3` to ensure the binary runs on any modern x86-64 CPU without requiring the specific instructions of the build host [c/Makefile:214]().
*   **`make olmoe` / `make inkling` / `make kimi_k3`**: Targets for alternative model engines [c/Makefile:188-202]().
*   **`make rans` / `make iq3`**: Builds the entropy codec and lattice quantization utilities [c/Makefile:220-230]().
*   **`make test-c`**: Executes the C-side unit test suite [c/Makefile:244]().

For details on GPU backend flags (CUDA=1, HIP=1, METAL=1, CUDA_DLL=1), see **[Makefile Targets and Compiler Flags](#5.1)**.

**Sources:** [c/Makefile:180-245]()

## Continuous Integration (CI)

Colibrì uses GitHub Actions to verify engine integrity across platforms. The `CI` workflow builds every engine on Linux, macOS, and Windows to prevent platform-specific regressions [ .github/workflows/ci.yml:58-74]().

### Verification Steps
*   **Engine Build Matrix**: Builds `colibri`, `inkling`, `kimi_k3`, and `olmoe` on all three major OSs [ .github/workflows/ci.yml:93-102]().
*   **Windows Backend Loader**: A dedicated step verifies the `backend_loader.c` contract using stub DLLs to ensure GPU detection logic works even without a physical GPU present in the CI runner [ .github/workflows/ci.yml:114-150]().
*   **CUDA Syntax Check**: Uses `nvcc` to perform a syntax-only check of `backend_cuda.cu` on standard Linux runners [ .github/workflows/ci.yml:151-169]().
*   **Docker Validation**: Builds `docker/Dockerfile.slim` and verifies the binary is executable within the container [ .github/workflows/ci.yml:34-56]().

For details on the full release flow, see **[Release Pipeline and Versioning](#5.2)**.

**Sources:** [.github/workflows/ci.yml:1-170]()

## Containerization and Reproducibility

The project supports containerized deployment and reproducible builds via Docker and Nix.

*   **Docker**: Provides `Dockerfile.slim` for a minimal production image and `docker-compose.yml` for multi-service setups [ .github/workflows/ci.yml:39-40]().
*   **Nix**: A `flake.nix` is provided to ensure reproducible build environments and dependencies across different Linux distributions and macOS.

For details, see **[Docker and NixOS Packaging](#5.3)**.

**Sources:** [.github/workflows/ci.yml:34-57](), [.gitignore:12-24]()

---

# Page: Makefile Targets and Compiler Flags

# Makefile Targets and Compiler Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/Makefile](c/Makefile)
- [c/colibri.c](c/colibri.c)
- [c/tests/test_doctor_engine_arch.py](c/tests/test_doctor_engine_arch.py)
- [c/tests/test_makefile_cuda_scope.py](c/tests/test_makefile_cuda_scope.py)
- [c/tests/test_makefile_platform.py](c/tests/test_makefile_platform.py)

</details>



This page details the build system for the `colibri` C engine. The build process is designed to handle cross-platform differences between macOS (Apple Silicon), Linux (x86-64/PowerPC/AArch64), and Windows (MinGW/MSVC), manage GPU backend acceleration (CUDA/HIP/Metal/Vulkan), and provide optimization tiers for different hardware generations.

## Build Architecture Overview

The `colibri` build system uses a single `Makefile` located in the `c/` directory. It automates platform detection, compiler flag selection, and dependency management for the core engine binaries.

### Platform Detection and Triplet Probing
The Makefile utilizes `-dumpmachine` to identify the target triplet, which is more robust for cross-compilation than `uname` [c/Makefile:1-12]().

| Variable | Logic / Detection | Resulting Platform |
| :--- | :--- | :--- |
| `DARWIN` | `findstring darwin,$(TRIPLET)` | macOS (Apple Silicon/Intel) |
| `LINUX` | `findstring linux,$(TRIPLET)` | Linux (x86_64, AArch64, PPC64) |
| `IS_WIN` | `findstring mingw,$(TRIPLET)` | Windows (MinGW-w64 / MSYS2) |
| `TARGET_CPU` | `firstword $(subst -, ,$(TRIPLET))` | `x86_64`, `aarch64`, `powerpc64le` |

### Natural Language to Code Entity Mapping: Build Logic

The following diagram maps high-level build requirements to the specific Makefile variables and logic paths used to implement them.

```mermaid
graph TD
    subgraph "Natural Language Requirements"
        R1["'Build for local CPU'"]
        R2["'Portable AVX2 binary'"]
        R3["'Enable NVIDIA GPU'"]
        R4["'Enable AMD GPU'"]
        R5["'Windows DLL Build'"]
        R6["'Enable Vulkan acceleration'"]
    end

    subgraph "Code Entity Space (Makefile)"
        V_ARCH["ARCH Variable"]
        T_PORT["Target: portable"]
        F_CUDA["CUDA=1 Flag"]
        F_HIP["HIP=1 Flag"]
        F_CUDADLL["CUDA_DLL=1 Flag"]
        F_VK["VULKAN=1 Flag"]
    end

    R1 --> V_ARCH
    R2 --> T_PORT
    R3 --> F_CUDA
    R4 --> F_HIP
    R5 --> F_CUDADLL
    R6 --> F_VK

    V_ARCH -- "native" --> GCC_FLAGS["-march=native / -mcpu=native"]
    T_PORT -- "x86-64-v3" --> GCC_V3["-march=x86-64-v3"]
    F_CUDA -- "nvcc" --> CU_OBJ["backend_cuda.o"]
    F_HIP -- "hipcc" --> HIP_OBJ["backend_cuda.o (HIP mode)"]
    F_CUDADLL -- "MSVC cl.exe" --> DLL_OUT["coli_cuda.dll"]
    F_VK -- "gcc/clang" --> VK_OBJ["backend_vulkan.o"]
```
**Sources:** [c/Makefile:11-132](), [c/Makefile:151-161](), [c/Makefile:170-172]()

---

## Makefile Targets

The Makefile defines several primary targets for building and maintaining the engine.

### `colibri`
The primary target. Compiles the main GLM-5.2 inference engine.
*   **Dependencies:** `colibri.c`, `st.h`, `json.h`, `tok.h`, `compat.h`, and optionally `backend_cuda.o`, `backend_vulkan.o`, or `backend_metal.o` [c/Makefile:174-176]().
*   **Output:** `colibri` (or `colibri.exe` on Windows).

### `olmoe`, `inkling`, `kimi_k3`
Compiles alternative model engines for specific architectures.
*   **olmoe:** Stage-A validation engine [c/Makefile:178]().
*   **inkling:** 975B hybrid MoE engine [c/Makefile:182]().
*   **kimi_k3:** 2.8T MXFP4 MoE engine. Note: `kimi_k3` does not support CUDA and will warn if `CUDA=1` is passed [c/Makefile:186](), [c/tests/test_makefile_cuda_scope.py:51-60]().

### `portable`
Overrides the `ARCH` variable to provide broad compatibility across different CPU architectures.
*   **x86-64:** Sets `-march=x86-64-v3` [c/Makefile:215]().
*   **AArch64:** Sets `-march=armv8-a` [c/Makefile:217]().
*   **PPC64:** Sets `-mcpu=power8` [c/Makefile:219]().

### `cuda-dll` (Windows Only)
Builds `coli_cuda.dll` using `nvcc` and the MSVC host compiler. This allows the MinGW-compiled `colibri.exe` to load CUDA acceleration at runtime without toolchain conflicts [c/Makefile:204-209]().

### `clean`, `iq3`, `rans`
*   **clean:** Removes all binaries and `.o` objects [c/Makefile:231]().
*   **iq3 / rans:** Builds shared libraries (`libiq3.so`, `librans.so`) for Python integration, typically used by the converter [c/Makefile:190-198]().

---

## GPU Backend Flags and SIMD Detection

### GPU Acceleration
Colibri supports four GPU paths, toggled via Makefile flags:

1.  **CUDA (`CUDA=1`):** Uses `nvcc` to compile `backend_cuda.cu`. Requires `CUDA_HOME` (defaults to `/usr/local/cuda` or `CUDA_PATH` on Windows) [c/Makefile:151-161]().
2.  **HIP (`HIP=1`):** Uses `hipcc` to compile the same `backend_cuda.cu` source by mapping CUDA symbols to HIP via `backend_gpu_compat.h` [c/Makefile:151-161]().
3.  **METAL (`METAL=1`):** macOS only. Compiles `backend_metal.mm` and links the Metal framework [c/Makefile:163-167]().
4.  **VULKAN (`VULKAN=1`):** Cross-platform compute. Compiles `backend_vulkan.c` and links `libvulkan` [c/Makefile:170-172]().

### SIMD Feature Detection
The engine uses `#ifdef` guards in `colibri.c` and specialized `quant.h` kernels to activate paths based on the `ARCH` flag:
*   **AVX-VNNI:** Unlocked on Intel Alder Lake+ via `ARCH=native`. Activates `dot_i8i8` / `dot_i4i8` kernels [c/Makefile:75-79]().
*   **i8mm SMMLA:** Unlocked on Apple M-series or ARMv8.6-A via `ARCH=native`. The Makefile probes for `__ARM_FEATURE_MATMUL_INT8` and re-adds `+i8mm` if the CPU supports it but the compiler defaults are stale [c/Makefile:113-125]().
*   **AVX2:** Baseline for `ARCH=x86-64-v3` [c/Makefile:81]().

---

## Dependency Graph and Build Config Stamp

To prevent stale builds when switching between CPU and GPU modes, the Makefile uses a `build-config` stamp mechanism.

```mermaid
graph BT
    subgraph "Core Components"
        C_SRC["colibri.c"]
        COMP["compat.h"]
        ST["st.h"]
        TOK["tok.h"]
    end

    subgraph "Backend Selection"
        B_CPU["Pure C (Default)"]
        B_CUDA["backend_cuda.o (CUDA=1)"]
        B_VK["backend_vulkan.o (VULKAN=1)"]
        B_METAL["backend_metal.o (METAL=1)"]
    end

    subgraph "Stamp Mechanism"
        STAMP[".build-config"]
    end

    C_SRC --> COLIBRI_BIN["colibri binary"]
    B_CPU --> COLIBRI_BIN
    B_CUDA --> COLIBRI_BIN
    B_VK --> COLIBRI_BIN
    B_METAL --> COLIBRI_BIN
    
    STAMP -.-> COLIBRI_BIN
    
    subgraph "System Libraries"
        OMP["libgomp / libomp"]
        PSAPI["lpsapi (Windows)"]
        MATH["lm"]
        VK_LIB["lvulkan (Vulkan)"]
    end

    OMP --> COLIBRI_BIN
    PSAPI --> COLIBRI_BIN
    MATH --> COLIBRI_BIN
    VK_LIB --> COLIBRI_BIN
```
**Sources:** [c/Makefile:174-176](), [c/Makefile:83-87](), [c/Makefile:223-229]()

### Build Configuration Stamp
The `.build-config` file stores the current values of `CC`, `CFLAGS`, `CUDA`, `HIP`, `VULKAN`, and `METAL`. If any of these variables change (e.g., running `make CUDA=1` after a standard `make`), the Makefile detects the mismatch and forces a full rebuild of the objects to ensure the binary matches the requested feature set [c/Makefile:223-229]().

**Sources:**
*   Makefile Platform Logic: [c/Makefile:1-147]()
*   GPU Backend Integration: [c/Makefile:151-172]()
*   Binary Targets: [c/Makefile:174-188]()
*   CUDA Scope Validation: [c/tests/test_makefile_cuda_scope.py:1-82]()
*   Portable Build Flags: [c/tests/test_makefile_platform.py:50-74]()

---

# Page: Release Pipeline and Versioning

# Release Pipeline and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [c/cfse_pack.c](c/cfse_pack.c)
- [c/fse_coli.h](c/fse_coli.h)
- [c/tests/test_fse.c](c/tests/test_fse.c)
- [c/tests/test_inkling_prefix_serve.py](c/tests/test_inkling_prefix_serve.py)
- [c/tests/test_make_deepseek_v4_oracle.py](c/tests/test_make_deepseek_v4_oracle.py)
- [c/tools/make_deepseek_v4_oracle.py](c/tools/make_deepseek_v4_oracle.py)
- [c/tools/make_deepseek_v4_tiny.py](c/tools/make_deepseek_v4_tiny.py)
- [c/tools/oracle-requirements.txt](c/tools/oracle-requirements.txt)
- [c/tools/requirements-deepseek-v4-tiny.txt](c/tools/requirements-deepseek-v4-tiny.txt)
- [c/version.py](c/version.py)

</details>



The Colibrì release pipeline is an automated CI/CD workflow implemented via GitHub Actions that handles multi-platform builds, packaging, and integrity verification. It ensures that the engine, web dashboard, and Python orchestration tools are bundled correctly for end-users while maintaining a single source of truth for versioning.

## Release Workflow and Build Matrix

The release process is triggered by pushing a version tag (e.g., `v1.5.0`) [`.github/workflows/release.yml`:3-5](). The workflow utilizes a build matrix to target three primary architectures:
*   **Linux (x86_64):** Compiled with `ARCH=x86-64-v3` for modern SIMD support [`.github/workflows/release.yml`:15-18]().
*   **macOS (arm64):** Targeted for Apple Silicon, requiring `libomp` for multi-threading [`.github/workflows/release.yml`:19-22](), [`.github/workflows/release.yml`:50]().
*   **Windows (x86_64):** Compiled using the MSYS2/UCRT64 toolchain [`.github/workflows/release.yml`:23-29]().

### Versioning Single Source of Truth
The version number is centrally defined in `c/version.py` [`c/version.py`:3-3](). This file is packaged into every release archive [`.github/workflows/release.yml`:106-106]() and is used by the `coli` CLI to report system information.

**Release Pipeline Data Flow**
Title: GitHub Actions Release Pipeline Architecture
```mermaid
graph TD
    subgraph "Trigger"
        TAG["git push v*"]
    end

    subgraph "Build Matrix"
        LINUX["Linux x86-64-v3"]
        MAC["macOS arm64"]
        WIN["Windows UCRT64"]
    end

    subgraph "Build Steps"
        MAKE["make colibri inkling kimi_k3 olmoe"]
        NPM["npm run build (Web Dashboard)"]
    end

    subgraph "Packaging"
        DIST["dist/ structure"]
        VERIFY["Engine-Search Verification"]
        ARCHIVE["tar.gz / .zip"]
    end

    TAG --> LINUX & MAC & WIN
    LINUX & MAC & WIN --> MAKE
    MAKE --> NPM
    NPM --> DIST
    DIST --> VERIFY
    VERIFY --> ARCHIVE
    ARCHIVE --> REL["GitHub Release + SHA256SUMS"]
```
**Sources:** [`.github/workflows/release.yml`:11-103](), [`c/version.py`:1-3]()

---

## Engine Packaging and Verification

To prevent "engine not found" errors in production, the pipeline enforces a strict naming convention and a post-packaging verification step.

### Multi-Engine Packaging
Archives ship all four supported model family engines: `colibri`, `inkling`, `kimi_k3`, and `olmoe` [`.github/workflows/release.yml`:93-99](). This ensures that users can run different model architectures (e.g., Kimi K3 or Inkling) using the same release package [`CHANGELOG.md`:52-55]().

### Binary Naming Convention
Unlike intermediate build artifacts, the engine binaries are stripped of platform/version suffixes inside the archive (e.g., they are always `colibri` or `colibri.exe`) [`.github/workflows/release.yml`:93-93](). This allows the `coli` CLI to locate the engine relative to its own path without environment configuration [`.github/workflows/release.yml`:88-92]().

### Verification Step
Before publishing, the workflow extracts the archive into a `verify/` directory and performs the following checks:
1.  **Binary Presence:** Asserts that all engines (`colibri`, `inkling`, `kimi_k3`, `olmoe`) are executable and located where the `coli` launcher expects them [`.github/workflows/release.yml`:135-142]().
2.  **Tooling Integrity:** Verifies that auxiliary scripts like `k3_tokenizer.py` are included and syntactically valid [`.github/workflows/release.yml`:145-151]().
3.  **Engine Resolution:** Uses a Python check to ensure `coli` can resolve the correct engine for a given model config [`.github/workflows/release.yml`:152-160]().

**Code Entity Association**
Title: Release Artifact Mapping
```mermaid
graph LR
    subgraph "Source Files"
        C_SRC["colibri.c / inkling.c / kimi_k3.c"]
        WEB_SRC["web/src/"]
        CLI_PY["c/coli (python)"]
        VER_PY["c/version.py"]
    end

    subgraph "Release Archive (dist/)"
        BIN["colibri.exe / inkling.exe"]
        WEB_DIST["web/dist/"]
        CLI_FINAL["coli"]
        VER_FINAL["version.py"]
        K3_TOK["tools/k3_tokenizer.py"]
    end

    C_SRC -- "make all" --> BIN
    WEB_SRC -- "npm build" --> WEB_DIST
    CLI_PY -- "cp" --> CLI_FINAL
    VER_PY -- "cp" --> VER_FINAL
    K3_TOK -- "cp" --> K3_TOK
```
**Sources:** [`.github/workflows/release.yml`:93-116](), [`CHANGELOG.md`:24-27]()

---

## Entropy Coding System (CFS1)

Colibrì uses a custom entropy coding system, `fse_coli.h`, to compress model weights (specifically 4-bit weights) within `.safetensors` containers.

### CFS1 Format and rANS Codec
The system implements a static Order-0 **rANS (Range Asymmetric Number Systems)** codec operating on 4-bit nibbles [`c/fse_coli.h`:3-4](). 
*   **Structure:** The format uses the "CFS1" magic header, followed by a mode byte (0=raw, 1=rans) and the original length [`c/fse_coli.h`:21-24]().
*   **Normalization:** Frequencies are normalized to a 12-bit scale (4096) [`c/fse_coli.h`:31-32](). The `cfse_normalize` function ensures that every symbol present in the data receives a frequency of at least 1, and the total sum is exactly 4096 [`c/fse_coli.h`:40-57]().
*   **Interleaved States:** To improve instruction-level parallelism, the decoder uses two interleaved rANS states (`xA`, `xB`) [`c/fse_coli.h`:76-76](), [`c/fse_coli.h`:131-132]().

### Security and Integrity
The `cfse_decompress` function includes several safety mechanisms:
*   **Integrity Seal:** The final states must return to `CFSE_RANS_L` (1<<23); any deviation indicates truncation or corruption [`c/fse_coli.h`:14-16](), [`c/fse_coli.h`:33-33]().
*   **Bounds Checking:** The decoder is designed never to read beyond the input buffer or write beyond the output capacity [`c/fse_coli.h`:13-13](), [`c/fse_coli.h`:101-102]().
*   **Raw Fallback:** If data is incompressible, the encoder defaults to `mode 0` (raw) to avoid file expansion [`c/fse_coli.h`:18-18](), [`c/fse_coli.h`:97-98]().

### Repacking Tool (`cfse_pack.c`)
The `cfse_pack` utility converts standard `.safetensors` shards into the entropy-coded format [`c/cfse_pack.c`:1-3](). It includes a `--verify` mode that performs a bit-identical round-trip check of every tensor in the shard [`c/cfse_pack.c`:108-128]().

**Sources:** [`c/fse_coli.h`:1-143](), [`c/cfse_pack.c`:1-140]()

---

## Changelog and Integrity Verification

Release notes are automatically extracted from `CHANGELOG.md` based on the version tag [`.github/workflows/release.yml`:178-184](). 

### SHA256SUMS
A `SHA256SUMS.txt` file is generated and published with every release [`.github/workflows/release.yml`:175-176](). This allows users to verify that their downloaded archive matches the artifact built by the GitHub Actions runner, providing a defense against distribution-level tampering or corruption [`CHANGELOG.md`:40-41]().

### CI vs. Release Artifacts
For every push to `main` or `dev`, the `check` workflow uploads the Windows engine as a CI artifact [`.github/workflows/check.yml`:57-60](). This facilitates proactive verification of binaries against antivirus heuristics before a formal release is tagged [`CHANGELOG.md`:42-43](). The `engines-all-platforms` job in `ci.yml` ensures that all engines (colibri, inkling, kimi_k3, olmoe) compile correctly across Linux, macOS, and Windows/MSYS2 [`.github/workflows/ci.yml`:58-102]().

**Sources:** [`.github/workflows/release.yml`:163-185](), [`.github/workflows/check.yml`:4-61](), [`CHANGELOG.md`:1-54]()

---

# Page: Docker and NixOS Packaging

# Docker and NixOS Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [README.it.md](README.it.md)
- [README.zh-CN.md](README.zh-CN.md)
- [README.zh-TW.md](README.zh-TW.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.slim](docker/Dockerfile.slim)
- [docker/README.IT.md](docker/README.IT.md)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)

</details>



This page documents the containerization and reproducible build infrastructure for colibrì. It covers the Docker deployment options for isolated inference and the Nix flake for declarative environment management on NixOS and other Linux distributions.

## Docker Deployment

Colibrì provides multiple Docker configurations to facilitate containerized inference. The primary design philosophy is to keep the engine and its Python gateway inside the image while mounting the large model weights (approx. 360 GB for GLM-5.2) as a host volume [docker/Dockerfile.slim:3-6]().

### Image Variants

| File | Purpose | Characteristics |
| :--- | :--- | :--- |
| `Dockerfile` | All-in-one setup | Clones the repo, runs `setup.sh`, and builds the engine inside the container [docker/Dockerfile:1-15](). |
| `Dockerfile.slim` | Production-ready | Multi-stage build. Ships only the inference path (C engine, Python CLI) without `torch` [docker/Dockerfile.slim:1-6](). |
| `docker-compose.yml` | API Server | Orchestrates the `coli serve` command with configurable RAM and host port mapping [docker/docker-compose.yml:10-31](). |

### Implementation Detail: Slim Runtime
The `Dockerfile.slim` uses a multi-stage approach to minimize image size and security surface area:
1.  **Build Stage**: Uses `debian:stable-slim` to compile the `colibri` binary using `make -C c colibri` [docker/Dockerfile.slim:18-25](). It defaults to `ARCH=x86-64-v3` to ensure AVX2 compatibility across different host CPUs without triggering `SIGILL` [docker/Dockerfile.slim:15-19]().
2.  **Runtime Stage**: Copies only the compiled binary and essential Python scripts (`coli`, `version.py`, `openai_server.py`, `resource_plan.py`, `doctor.py`, `autotune.py`) [docker/Dockerfile.slim:38-42](). It installs `libgomp1` to provide the OpenMP runtime required by the engine's SIMD kernels [docker/Dockerfile.slim:31-33]().

### Data Flow: Containerized Inference
The following diagram illustrates how the Docker container interacts with host resources:

**Docker Resource Mapping**
```mermaid
graph TD
    subgraph "Host_System"
        NVMe["NVMe_SSD_(Model_Weights)"]
        RAM["System_RAM"]
        Ports["Host_Port_5000"]
    end

    subgraph "Docker_Container_(colibri-i)"
        CLI["coli_CLI_(/app/coli)"]
        Engine["colibri_Engine_(/app/colibri)"]
        Server["openai_server.py"]
    end

    NVMe -- "Bind_Mount_(-v_/model)" --> Engine
    RAM -- "COLI_RAM_Env" --> Engine
    Server -- "Expose" --> Ports
    CLI -- "Executes" --> Engine
    CLI -- "Manages" --> Server
```
**Sources:** [docker/Dockerfile.slim:44-53](), [docker/docker-compose.yml:18-22](), [docker/README.md:173-182]()

## NixOS Packaging (Flake)

The `flake.nix` provides a fully reproducible build environment and package definition. It defines the system dependencies, build phases, and environment wrappers necessary to run colibrì on Nix-based systems.

### Package Definition
The `colibri` derivation in `flake.nix` handles the C compilation and Python environment wrapping:
*   **Build Inputs**: Includes `gcc` and `gmp` [flake.nix:41-44]().
*   **Python Environment**: Creates a `pythonEnv` containing `torch`, `safetensors`, `huggingface-hub`, `numpy`, `tokenizers`, and `datasets` for the offline converter tools [flake.nix:22-32]().
*   **Wrapper Logic**: The `installPhase` uses `makeWrapper` to ensure that when a user runs `coli`, the script can find the bundled engine binary via `COLI_ENGINE` and resolve its internal modules via `PYTHONPATH` [flake.nix:81-87]().

### Build and Check Phases
The flake automates the verification of the C engine during the build process:
1.  **buildPhase**: Executes `make -C c colibri` with an architecture-aware `ARCH` flag (detecting `x86_64-v3` vs `native`) [flake.nix:51-60]().
2.  **checkPhase**: Runs `make test-c` within the build sandbox to ensure kernel integrity before producing the final output [flake.nix:91-97]().

### Nix Entity Mapping
This diagram shows how Nix flake attributes map to the underlying codebase entities:

**Nix Flake Architecture**
```mermaid
graph LR
    subgraph "flake.nix"
        DefaultApp["apps.default"]
        EngineApp["apps.engine"]
        DevShell["devShells.default"]
        ColibriPkg["packages.colibri"]
    end

    subgraph "Codebase_Entities"
        ColiCLI["c/coli_(Python_Script)"]
        CEngine["c/colibri_(C_Binary)"]
        Tools["c/tools/*"]
        Tests["tools/run_tests.py"]
    end

    DefaultApp -- "Points_to" --> ColiCLI
    EngineApp -- "Points_to" --> CEngine
    ColibriPkg -- "Wraps" --> ColiCLI
    ColibriPkg -- "Includes" --> Tools
    DevShell -- "Provides_deps_for" --> CEngine
    ColibriPkg -- "Runs_via_make_test-c" --> Tests
```
**Sources:** [flake.nix:70-87](), [flake.nix:115-129]()

## Configuration and Environment

Both Docker and Nix packaging rely on specific environment variables to control the engine's behavior within isolated environments.

| Variable | Source | Description |
| :--- | :--- | :--- |
| `COLI_MODEL` | [docker/Dockerfile.slim:44]() | Path to the model directory (mounted at `/model` in Docker). |
| `COLI_ENGINE` | [flake.nix:86]() | Explicit path to the `colibri` C binary, used by the Python launcher. |
| `COLI_RAM` | [docker/docker-compose.yml:22]() | RAM budget in GB for the expert cache. |
| `PYTHONPATH` | [flake.nix:87]() | Ensures `coli` can import `resource_plan.py`, `openai_server.py`, etc. |

### Resource Planning in Containers
The `resource_plan.py` module is included in all packages [flake.nix:74-75](), [docker/Dockerfile.slim:41](). In a containerized environment, it probes the visible hardware to adjust the expert cache size. For Docker, `shm_size` is explicitly set to `2gb` in `docker-compose.yml` to accommodate the large page cache activity generated by streaming a 744B model [docker/docker-compose.yml:32-33]().

**Sources:**
*   [flake.nix:22-108]()
*   [docker/Dockerfile.slim:1-55]()
*   [docker/docker-compose.yml:1-34]()
*   [docker/README.md:173-182]()

---

# Page: Model Conversion and Weight Management

# Model Conversion and Weight Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/coli](c/coli)
- [c/tests/test_int3_convert.py](c/tests/test_int3_convert.py)
- [c/tests/test_int3_load.c](c/tests/test_int3_load.c)
- [c/tools/convert_fp8_to_int4.py](c/tools/convert_fp8_to_int4.py)
- [c/tools/repair_mtp_int8.py](c/tools/repair_mtp_int8.py)

</details>



This section covers the lifecycle of model weights in the **colibrì** ecosystem, from initial acquisition from the HuggingFace Hub to the high-performance integer quantization required for the C inference engine. Because the source model (**GLM-5.2-FP8**) is extremely large (~756 GB), the pipeline is designed to be "disk-safe," allowing users to convert the model even with limited storage by processing and deleting shards incrementally [c/tools/convert_fp8_to_int4.py:4-6]().

The conversion process transforms the industry-standard FP8 (e4m3) format into the custom **STADIO B** container format, which utilizes packed 4-bit, 3-bit, or 8-bit integers with per-row or group-scaled factors compatible with the engine's SIMD kernels.

## High-Level Pipeline

The weight management workflow consists of three primary stages:
1.  **Acquisition**: Downloading the original FP8 shards using `download_glm52.py` (which replaces older `download_fp8.py` logic) or the `coli` CLI [c/coli:14-15]().
2.  **Conversion**: Transforming FP8/BF16 tensors into `int4`, `gs64`, `int3_g64`, or `e8` formats using `convert_fp8_to_int4.py` [c/tools/convert_fp8_to_int4.py:8-15]().
3.  **Validation & Repair**: Ensuring mathematical parity using `make_glm_oracle.py` and patching specific layers (like MTP) using `repair_mtp_int8.py` [c/tools/repair_mtp_int8.py:1-12]().

### System Entity Mapping
The following diagram maps the logical conversion stages to the specific scripts and data structures in the codebase.

**Weight Lifecycle Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["HuggingFace / Hub"]
        B["Local FP8 Shards (.safetensors)"]
        C["Quantized Model (STADIO B)"]
    end

    subgraph "Code Entity Space"
        A -->|snapshot_download| B
        B -->|convert_shard| C
        
        D["download_glm52.py"] -.->|manages| A
        E["convert_fp8_to_int4.py"] -.->|implements| B
        
        F["quant_int4_grouped()"]
        G["quant_e8()"]
        H["quant_int3_g64()"]
        
        E --> F
        E --> G
        E --> H
    end
    
    C -->|loads via| I["st.h (Safetensors Reader)"]
    C -->|patched by| J["repair_mtp_int8.py"]
```
Sources: [c/tools/convert_fp8_to_int4.py:1-27](), [c/tools/repair_mtp_int8.py:1-25](), [c/coli:14-15]()

---

## FP8 to int4 Converter

The core utility for weight transformation is `convert_fp8_to_int4.py`. It implements a specialized pipeline that handles the mixed-precision nature of GLM-5.2.

### Tensor Classification
The converter classifies tensors to determine their final bit-depth:
*   **Resident**: Attention and dense MLP weights, often 4-bit or 8-bit.
*   **Group-Scaled (`gs64`)**: Uses one scale per group (e.g., 128 elements) to match FP8 source granularity, drastically reducing quantization error [c/tools/convert_fp8_to_int4.py:54-61]().
*   **int3_g64**: 3-bit quantization with per-64-group scales, using a custom 24-byte-per-group packing layout (fmt=5) [c/tools/convert_fp8_to_int4.py:86-107]().
*   **E8/IQ3**: High-performance lattice quantization (3.06 bpw) using `iq3_pack.py` [c/tools/convert_fp8_to_int4.py:111-123]().
*   **F32**: Normalization layers, router gates (`mlp.gate.weight`), and biases are kept in full precision for stability [c/tools/convert_fp8_to_int4.py:14-15]().

### Dequantization and Re-quantization
Since source weights are FP8 with 128x128 block-wise scaling (`_scale_inv`), the converter dequantizes them to FP32 before applying the engine's integer quantization [c/tools/convert_fp8_to_int4.py:8-10]().

For details on the packing logic, see [FP8 to int4 Converter (convert_fp8_to_int4.py)](#6.1).

Sources: [c/tools/convert_fp8_to_int4.py:32-52](), [c/tools/convert_fp8_to_int4.py:86-107]()

---

## Model Download and Validation

### Download Tooling
`download_glm52.py` (invoked via `coli convert --repo`) performs resumable downloads from the HuggingFace Hub. It ensures that the disk-safe conversion peak never exceeds one raw shard plus the growing output directory [c/tools/convert_fp8_to_int4.py:4-6]().

### Oracle and Benchmarking
*   `make_glm_oracle.py`: Generates tiny random models to validate the C engine's forward pass against a Python reference [c/tools/make_glm_oracle.py:1-17]().
*   `make_glm_bench_model.py`: Creates medium-sized fixtures for performance benchmarking without requiring the full model.

### Weight Repair
`repair_mtp_int8.py` is a surgical utility that patches the MTP (Multi-Token Prediction) head. It upgrades specific tensors (like `eh_proj`) from 4-bit to 8-bit using HTTP range reads against the source repo to prevent precision loss that causes speculative decoding acceptance to drop to near zero [c/tools/repair_mtp_int8.py:1-12]().

For details on acquisition and verification, see [Model Download and Validation](#6.2).

**Conversion Logic Flow**
```mermaid
graph LR
    subgraph "convert_fp8_to_int4.py"
        direction TB
        INPUT["FP8 Tensor + _scale_inv"]
        DEQ["FP8 -> F32 Dequant"]
        CLASS["classify()"]
        GS4["quant_int4_grouped()"]
        I3["quant_int3_g64()"]
        E8["quant_e8() (IQ3)"]
        OUTPUT["STADIO B Container"]

        INPUT --> DEQ
        DEQ --> CLASS
        CLASS -->|Default| GS4
        CLASS -->|--bits 3| I3
        CLASS -->|--ebits e8| E8
        GS4 --> OUTPUT
        I3 --> OUTPUT
        E8 --> OUTPUT
    end
```
Sources: [c/tools/convert_fp8_to_int4.py:54-61](), [c/tools/convert_fp8_to_int4.py:111-123](), [c/tests/test_int3_convert.py:1-6]()

## Summary of Component Roles

| File | Primary Role | Key Entities |
| :--- | :--- | :--- |
| `convert_fp8_to_int4.py` | Main conversion logic | `quant_int4_grouped`, `quant_e8`, `quant_int3_g64` |
| `repair_mtp_int8.py` | MTP precision patch | `fetch_f32` (HTTP Range), `quant_int8`, `write_shard` |
| `make_glm_oracle.py` | Regression Testing | `GlmMoeDsaConfig`, `ref_glm.json` |
| `repack_rans.py` | Entropy Coding | `rans_ctypes`, `librans.so` |

Sources: [c/tools/convert_fp8_to_int4.py:109-111](), [c/tools/repair_mtp_int8.py:116-120](), [c/tests/test_int3_load.c:1-5]()

---

- [FP8 to int4 Converter (convert_fp8_to_int4.py)](#6.1)
- [Model Download and Validation](#6.2)
- [int4-rans256-g0 Entropy Codec and IQ3 Packing](#6.3)

---

# Page: FP8 to int4 Converter (convert_fp8_to_int4.py)

# FP8 to int4 Converter (convert_fp8_to_int4.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/tests/test_fp8_e2e_loader.c](c/tests/test_fp8_e2e_loader.c)
- [c/tests/test_fp8_e2e_repack_load.py](c/tests/test_fp8_e2e_repack_load.py)
- [c/tests/test_fp8_repack.py](c/tests/test_fp8_repack.py)
- [c/tests/test_int3_convert.py](c/tests/test_int3_convert.py)
- [c/tests/test_int3_load.c](c/tests/test_int3_load.c)
- [c/tools/README.md](c/tools/README.md)
- [c/tools/convert_fp8_to_int4.py](c/tools/convert_fp8_to_int4.py)
- [c/tools/fp8_collision_census.py](c/tools/fp8_collision_census.py)
- [c/tools/repack_fp8_passthrough.py](c/tools/repack_fp8_passthrough.py)
- [c/tools/repair_mtp_int8.py](c/tools/repair_mtp_int8.py)

</details>



The `convert_fp8_to_int4.py` script is the primary gateway for preparing the GLM-5.2 model for the colibrì engine. It implements a **DISK-SAFE** conversion pipeline designed to handle the massive 756 GB FP8 checkpoint on consumer hardware by processing one shard at a time and deleting it before proceeding to the next [c/tools/convert_fp8_to_int4.py:4-6]().

## Purpose and Design Philosophy

The converter transforms weights from the official FP8 (e4m3) format into the engine's custom **STADIO B** container format [c/tools/convert_fp8_to_int4.py:2](). Key design goals include:
*   **Memory Efficiency**: Downloading and converting one shard (~5 GB) at a time to prevent disk exhaustion [c/tools/convert_fp8_to_int4.py:4-6]().
*   **Numerical Parity**: Using the exact same rounding and packing logic as the C engine (`np.rint` matching `lrintf`) to ensure token-identical outputs [c/tools/convert_fp8_to_int4.py:12-13]().
*   **Resumability**: Skipping shards that have already been converted to allow recovery from network or power failures [c/tools/convert_fp8_to_int4.py:252-254]().

### Data Flow: FP8 to STADIO B

The following diagram illustrates the transformation of a single weight tensor from the source HuggingFace repository to the final colibrì model directory.

**Weight Conversion Pipeline**
```mermaid
graph TD
    subgraph "HuggingFace_Hub_(Remote)"
        HF["GLM-5.2-FP8_Shard_(.safetensors)"]
    end

    subgraph "Local_Disk_(Processing)"
        SHARD["Downloaded_Shard_(5GB)"]
        FP8["FP8_e4m3_Weights"]
        SCALE["128x128_Block_Scales"]
    end

    subgraph "Conversion_(Python/NumPy)"
        DQ["dequant()"]
        F32["Float32_(Intermediate)"]
        Q["quant_int4_grouped/quant_e8/etc"]
    end

    subgraph "STADIO_B_Container_(Final)"
        OUT_W["Tensor_(U8_Packed)"]
        OUT_S["Tensor.qs_(F32_Scales/Tag)"]
    end

    HF -- "snapshot_download_(retry/backoff)" --> SHARD
    SHARD -- "safe_open" --> FP8
    SHARD -- "safe_open" --> SCALE
    FP8 & SCALE --> DQ
    DQ --> F32
    F32 -- "Nibble_Packing_/_Lattice_Codec" --> Q
    Q --> OUT_W
    Q --> OUT_S
    OUT_W & OUT_S -- "Delete_Shard" --> HF
```
**Sources:** [c/tools/convert_fp8_to_int4.py:4-18](), [c/tools/convert_fp8_to_int4.py:99-108](), [c/tools/convert_fp8_to_int4.py:236-248]()

## Tensor Classification

The `classify()` function determines the quantization target and storage destination for each weight based on its role in the architecture [c/tools/convert_fp8_to_int4.py:75-96]().

| Category | Tensor Types | Target Bit-width | Engine Role |
| :--- | :--- | :--- | :--- |
| **Resident (`q`)** | Attention, Dense MLP, Shared Experts | `--ebits` (Default: 4) | Stay in RAM |
| **IO (`io`)** | `embed_tokens`, `lm_head` | `--io-bits` (Default: 8) | Stay in RAM |
| **Routed (`x`)** | `.mlp.experts.*.weight` | `--xbits` (Default: 4) | Streamed from disk |
| **F32 (`f32`)** | Norms, Router Gates, Biases | 32-bit Float | Precision critical |
| **MTP** | `model.layers.78.*` | Variable | Speculative drafting [c/tools/convert_fp8_to_int4.py:83-84]() |
| **Skip** | DSA Indexer, eh_proj, shared_head | N/A | Ignored (unless `--indexer` used) |

**Sources:** [c/tools/convert_fp8_to_int4.py:75-96]()

## Quantization and Packing Methods

The converter implements several quantization functions that mirror the C engine's dequantization kernels.

### 1. `quant_int4_grouped` (gs64/gs128)
This is the recommended format for colibrì. It uses one scale per group of `gs` elements (typically 64 or 128) along the input dimension [c/tools/convert_fp8_to_int4.py:54-61](). This drastically reduces error compared to per-row scaling by matching the FP8 source's 128x128 block-scale granularity [c/tools/convert_fp8_to_int4.py:56-57]().

### 2. `quant_e8` (E8/IQ3 Lattice)
A high-performance 3.06 bpw scheme (fmt=6). It uses a block-diagonal FWHT (Fast Walsh-Hadamard Transform) to rotate rows before packing with an IQ3 codec [c/tools/convert_fp8_to_int4.py:112-116]().
*   **Sign Parity**: The encoder flips the smallest-magnitude weight in any 8-weight block that violates odd parity, allowing the 8th sign to be derived.
*   **Native Acceleration**: The script attempts to use `libiq3.so` (built via `make iq3`) for a speedup over the pure NumPy path [c/tools/convert_fp8_to_int4.py:117-123]().

### 3. `quant_int3_g64`
A dual-plane container (fmt=5) using a 16B low plane (2 bits/val) and an 8B high plane (1 bit/val) for an effective 3.5 bits/weight [c/tools/convert_fp8_to_int4.py:86-90]().

**Sources:** [c/tools/convert_fp8_to_int4.py:54-123](), [c/tests/test_int3_convert.py:1-8]()

## Specialized Extraction and Repair

### MTP and Indexer Extraction
*   **--mtp**: Extracts only Layer 78 for Multi-Token Prediction [c/tools/convert_fp8_to_int4.py:15]().
*   **--indexer**: Extracts the DSA lightning-indexer weights [c/tools/convert_fp8_to_int4.py:15]().

### `repair_mtp_int8.py`
This utility fixes a specific failure mode where `eh_proj` (MTP head) was zeroed out by 4-bit quantization due to extreme scale differences between its embedding and hidden halves [c/tools/repair_mtp_int8.py:4-9](). It performs surgical anonymous HTTP range reads against the HF repo to re-download only the affected ~355 MB of tensors and patch them at int8 [c/tools/repair_mtp_int8.py:14-17]().

**Sources:** [c/tools/convert_fp8_to_int4.py:15](), [c/tools/repair_mtp_int8.py:1-34]()

## FP8 Passthrough (fmt=8)

For users who want to avoid requantization loss, `repack_fp8_passthrough.py` allows copying FP8 weights as-is into the colibrì container format [c/tools/repack_fp8_passthrough.py:14-17]().

*   **Resident Only**: Only "resident" tensors (shared experts, attention projections) are repacked to fmt=8; routed experts remain as int4-g64 [c/tools/repack_fp8_passthrough.py:51-53]().
*   **Design Landmine**: The engine distinguishes fmt=8 from fmt=1 (int8) by scale-array geometry. The tool enforces that block-scale byte counts do not coincide with per-row counts to avoid silent misinterpretation [c/tools/repack_fp8_passthrough.py:19-33]().
*   **Metadata Stamp**: Output shards carry a `colibri.fmt` JSON object in the safetensors metadata to explicitly name the format as `fp8-e4m3-b128` [c/tools/repack_fp8_passthrough.py:78-82]().

**Sources:** [c/tools/repack_fp8_passthrough.py:1-102](), [c/tools/fp8_collision_census.py:5-13]()

## Operational Safety

### Disk Space and Concurrency
*   **Space Check**: The converter checks for available disk space before every shard to ensure space > `--min-free-gb` [c/tools/convert_fp8_to_int4.py:5-6]().
*   **Locking**: Uses `flock` on a lock file to prevent concurrent writes to the same output directory [c/tools/convert_fp8_to_int4.py:224-226]().

**Process Coordination Diagram**
```mermaid
sequenceDiagram
    participant U as User/Supervisor
    participant C as convert_fp8_to_int4.py
    participant H as HF_Hub
    participant D as Disk

    U->>C: Start_Conversion
    C->>D: Acquire_flock("lock.convert")
    loop for each shard in repo
        C->>D: Check_free_gb()
        C->>H: snapshot_download(shard_i, max_retries=10)
        H-->>C: Shard_File
        C->>C: convert_shard()
        C->>D: write(out-i.safetensors)
        C->>D: delete(shard_i)
    end
    C->>D: Release_flock
    C-->>U: Done
```
**Sources:** [c/tools/convert_fp8_to_int4.py:1-27]()

## Key Functions Summary

| Function | File:Line | Description |
| :--- | :--- | :--- |
| `quant_int4_grouped` | [c/tools/convert_fp8_to_int4.py:54]() | Group-scaled 4-bit quantization (gs64/gs128). |
| `quant_e8` | [c/tools/convert_fp8_to_int4.py:111]() | E8/IQ3 lattice quantization with row rotation. |
| `quant_int3_g64` | [c/tools/convert_fp8_to_int4.py:86]() | int3 dual-plane packing with per-group scales. |
| `fetch_f32` | [c/tools/repair_mtp_int8.py:85]() | Downloads and dequantizes a single tensor via HTTP range reads. |
| `is_ambiguous` | [c/tools/fp8_collision_census.py:50]() | Checks if a shape triggers the FP8-vs-INT8 scale byte collision. |

**Sources:** [c/tools/convert_fp8_to_int4.py:54-111](), [c/tools/repair_mtp_int8.py:85](), [c/tools/fp8_collision_census.py:50]()

---

# Page: Model Download and Validation

# Model Download and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/download_fp8.py](c/download_fp8.py)
- [c/json.h](c/json.h)
- [c/scripts/run.sh](c/scripts/run.sh)
- [c/scripts/supervisor.sh](c/scripts/supervisor.sh)
- [c/tools/download_glm52.py](c/tools/download_glm52.py)
- [c/tools/eval_glm.py](c/tools/eval_glm.py)
- [c/tools/fetch_benchmarks.py](c/tools/fetch_benchmarks.py)
- [c/tools/glm_fp8_emit.py](c/tools/glm_fp8_emit.py)
- [c/tools/make_glm_bench_model.py](c/tools/make_glm_bench_model.py)
- [c/tools/make_glm_oracle.py](c/tools/make_glm_oracle.py)

</details>



This page details the utilities used to acquire the GLM-5.2 model weights, generate tiny "oracle" models for regression testing, and the reference data used to validate the C engine's numerical accuracy. These tools ensure that the `colibri` engine maintains parity with the original PyTorch implementation while managing the significant storage requirements of the 756 GB FP8 model.

## Model Acquisition (`download_glm52.py` and `download_fp8.py`)

The repository provides two primary scripts for acquiring the production weights. While `download_glm52.py` is a standard HuggingFace utility, `download_fp8.py` offers an optimized, parallelized path with support for alternative mirrors and ModelScope.

### Standard Acquisition (`download_glm52.py`)
This script targets the `zai-org/GLM-5.2-FP8` repository, which contains the model in `e4m3` floating-point format [c/tools/download_glm52.py:20](). This specific variant is used because it fits within the recommended ~926 GB storage partition, whereas the BF16 variant (~1.5 TB) does not [c/tools/download_glm52.py:4-5]().
*   **Space Check**: Before downloading, it calculates the total repository size (approx. 756 GB) and compares it against the available disk space at the `GLM_DIR` path using `shutil.disk_usage` [c/tools/download_glm52.py:31-40]().
*   **Download Strategy**: It uses `snapshot_download` with `max_workers=8` and specific patterns to exclude unnecessary files, focusing on `.safetensors`, `.json`, and `.model` (tokenizer) files [c/tools/download_glm52.py:42-53]().

### Optimized Acquisition (`download_fp8.py`)
For users in regions with restricted access to HuggingFace, `download_fp8.py` provides a high-performance alternative:
*   **ModelScope Support**: It defaults to the `ZhipuAI/GLM-5.2-FP8` repository on ModelScope for faster downloads [c/download_fp8.py:9-10]().
*   **Parallelism**: Supports configurable parallel shard downloads (default 3) using Python `threading` and a work queue [c/download_fp8.py:83, 152-157]().
*   **Integrity**: Pins model revisions via `GLM_MS_REVISION` or `GLM_HF_REVISION` to ensure supply-chain integrity [c/download_fp8.py:56, 63]().

**Sources:** [c/tools/download_glm52.py:17-54](), [c/download_fp8.py:7-182]()

## Oracle Generation (`make_glm_oracle.py`)

To facilitate rapid development and regression testing without requiring 756 GB of weights, `make_glm_oracle.py` generates a "tiny" version of the GLM-5.2 architecture. This model uses the exact `GlmMoeDsa` architectural components—including Multi-Head Latent Attention (MLA), the sigmoid-based router, and the DSA indexer—but with drastically reduced dimensions [c/tools/make_glm_oracle.py:1-6]().

### Implementation Requirements
The oracle script enforces a strict version check for the `transformers` library. GLM-5.2's MLA uses interleaved RoPE, which was incorrectly implemented as split-half RoPE in `transformers < 5.11.0` [c/tools/make_glm_oracle.py:25-32](). The script hard-fails if the version is insufficient to prevent the generation of invalid reference logits [c/tools/make_glm_oracle.py:49-57]().

### Oracle Configuration and Output
*   **Mixed Layers**: 5 layers total, where the first 3 are dense (MLP) and the remaining 2 are sparse (MoE), matching the full model's architectural transition [c/tools/make_glm_oracle.py:80-81]().
*   **FP8 Emulation**: With the `--fp8` flag, weights are written as FP8 `e4m3` with 128x128 block scales using `glm_fp8_emit.py` [c/tools/make_glm_oracle.py:67-71](). This allows `convert_fp8_to_int4.py` to be tested on a small fixture.
*   **Unfusing Experts**: Before saving, the script calls `unfuse_experts` to split HuggingFace's 3-D `gate_up_proj` into per-expert 2-D tensors required by the `colibri` C engine [c/tools/make_glm_oracle.py:151-155]().

**Sources:** [c/tools/make_glm_oracle.py:25-107](), [c/tools/glm_fp8_emit.py:69-82]()

## Benchmarking and Quality Validation

### Benchmark Fixtures (`make_glm_bench_model.py`)
For performance testing (e.g., CUDA vs. CPU A/B tests), `make_glm_bench_model.py` builds a deterministic, medium-sized GLM-MoE model [c/tools/make_glm_bench_model.py:1-5](). Unlike the oracle, this fixture is sized to exercise SIMD kernels and memory bandwidth without the overhead of the full 379B parameter model. It supports `--fp8` to exercise the `FP8->int4` dequantization path in the converter [c/tools/make_glm_bench_model.py:7-13]().

### Evaluation Harness (`eval_glm.py`)
The `eval_glm.py` script measures the impact of quantization by running the C engine binary (./glm) against standard LLM benchmarks like MMLU and HellaSwag [c/tools/eval_glm.py:2-7]().
*   **Log-Likelihood Scoring**: Instead of full generation, it calculates the log-likelihood of multiple-choice answers, making evaluation feasible even on slower hardware [c/tools/eval_glm.py:4-5]().
*   **Prefix Handling**: Automatically prepends `[gMASK]<sop>` to contexts for GLM models to ensure inputs are in-distribution for the pre-trained weights [c/tools/eval_glm.py:51-62]().
*   **Task Management**: Uses `fetch_benchmarks.py` to download and convert standard datasets into a local JSONL format [c/tools/fetch_benchmarks.py:1-10]().

### Reference and Validation Data
Reference JSON files (e.g., `ref_glm.json`) are used for teacher-forcing validation. These are parsed in C using the minimal `json.h` parser [c/json.h:1-4]().

**Reference Validation Logic**
```mermaid
graph TD
    subgraph "Python Tooling Space"
        ORACLE["make_glm_oracle.py"]
        EMIT["glm_fp8_emit.py"]
        REF_GEN["ref_glm.json Generator"]
        ORACLE --> EMIT
        ORACLE --> REF_GEN
    end

    subgraph "Reference Data (ref_glm.json)"
        PIDS["prompt_ids"]
        FIDS["full_ids (Greedy)"]
        TPRED["tf_pred (Teacher Forcing)"]
    end

    subgraph "C Engine Validation (colibri.c)"
        JPARSE["json_parse()"]
        PREFILL["Prefill Step"]
        DECODE["Decode Loop"]
        JPARSE --> PREFILL
        PREFILL -- "Compare Logits" --> TPRED
        DECODE -- "Compare Tokens" --> FIDS
    end

    REF_GEN -- "Writes" --> PIDS
    REF_GEN -- "Writes" --> FIDS
    REF_GEN -- "Writes" --> TPRED
    PIDS -- "Input to" --> JPARSE
```
**Sources:** [c/tools/make_glm_oracle.py:135-149](), [c/json.h:150-155](), [c/tools/eval_glm.py:83-102]()

## Data Flow: Download and Storage
The following diagram illustrates the relationship between the weight sources, the download utilities, and the local filesystem.

**Model Download Pipeline**
```mermaid
graph TD
    subgraph "External Repositories"
        MS["ModelScope (ZhipuAI/GLM-5.2-FP8)"]
        HF["HuggingFace (zai-org/GLM-5.2-FP8)"]
    end

    subgraph "Download Logic (download_fp8.py)"
        MS_DL["download_file_ms()"]
        HF_DL["download_file_hf()"]
        CURL_DL["download_file_curl()"]
    end

    subgraph "Local Filesystem"
        DEST["DEST (I:/glm52_fp8)"]
        PART[".part files (resumable)"]
        SF["*.safetensors"]
        CFG["config.json"]
    end

    MS -- "API" --> MS_DL
    HF -- "hf_transfer" --> HF_DL
    MS_DL --> PART
    HF_DL --> PART
    CURL_DL --> PART
    PART -- "Atomic Rename" --> SF
    PART -- "Atomic Rename" --> CFG
    SF --> DEST
    CFG --> DEST
```
**Sources:** [c/download_fp8.py:9-12, 49-80, 170-180]()

## Operational Scripts
The project includes shell scripts to automate the end-to-end pipeline and ensure robustness against network failures.

*   **`run.sh`**: Coordinates the entire process: checking filesystem compatibility (must be ext4, not `/mnt/c`), resuming conversion, compiling the engine, and launching inference [c/scripts/run.sh:1-38]().
*   **`supervisor.sh`**: Acts as a watchdog for the conversion process. It monitors `.incomplete` download files and restarts the converter if a stall is detected for more than 180 seconds [c/scripts/supervisor.sh:1-12, 37-46]().

**Sources:** [c/scripts/run.sh:1-38](), [c/scripts/supervisor.sh:1-55]()

---

# Page: int4-rans256-g0 Entropy Codec and IQ3 Packing

# int4-rans256-g0 Entropy Codec and IQ3 Packing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/rans.h](c/rans.h)
- [c/tests/fixtures/e8_case.bin](c/tests/fixtures/e8_case.bin)
- [c/tests/fuzz_rans.c](c/tests/fuzz_rans.c)
- [c/tests/test_e8_kernel.c](c/tests/test_e8_kernel.c)
- [c/tests/test_iq3_pack.py](c/tests/test_iq3_pack.py)
- [c/tests/test_rans.c](c/tests/test_rans.c)
- [c/tests/test_rans_repack.py](c/tests/test_rans_repack.py)
- [c/tools/iq3_encode.c](c/tools/iq3_encode.c)
- [c/tools/iq3_pack.py](c/tools/iq3_pack.py)
- [c/tools/iq3xxs_grid.json](c/tools/iq3xxs_grid.json)
- [c/tools/make_e8_fixture.py](c/tools/make_e8_fixture.py)
- [c/tools/quant_ablation.py](c/tools/quant_ablation.py)
- [c/tools/rans_ctypes.c](c/tools/rans_ctypes.c)
- [c/tools/rans_format.py](c/tools/rans_format.py)
- [c/tools/rans_verify.py](c/tools/rans_verify.py)
- [c/tools/repack_rans.py](c/tools/repack_rans.py)
- [docs/int4-rans256-g0.md](docs/int4-rans256-g0.md)

</details>



This page documents the high-performance entropy coding and lattice quantization systems used to compress expert weights in the `colibri` engine. The system consists of two primary components: the **int4-rans256-g0** lossless entropy container and the **IQ3** (E8 lattice-based) lossy quantization scheme.

## 1. int4-rans256-g0 Entropy Codec

The `int4-rans256-g0` format is a lossless entropy-coded container designed for per-row `int4` expert weights. It achieves approximately a 0.76 compression ratio (24% byte reduction) by exploiting the non-uniform distribution of quantization codes in the GLM-5.2 model [docs/int4-rans256-g0.md:12-21]().

### 1.1 rANS Implementation
The core codec is based on **Range Asymmetric Numeral Systems (rANS)**, specifically the `ryg_rans` variant [c/rans.h:10-15](). It utilizes:
*   **32-bit State**: The normalization interval $[L, 256L)$ where $L = 2^{23}$ [c/rans.h:91]().
*   **Byte Renormalization**: Uses byte-level shifts to maintain state within the interval [c/rans.h:109-124]().
*   **Static Table**: A single probability table shared across an entire shard, stored in the safetensors `__metadata__` [docs/int4-rans256-g0.md:129-132]().
*   **256-way Interleaving**: Symbols are assigned round-robin to 256 independent streams. This allows wide SIMD decoders to produce coalesced output bytes [c/rans.h:36-42]().

### 1.2 Data Flow: Repacking and Verification
The `repack_rans.py` tool converts standard `int4` shards into entropy-coded shards. It utilizes a C bridge (`librans_c`) for performance, with a pure-Python fallback in `rans_format.py` [c/tools/repack_rans.py:39-41]().

**Table Construction Logic:**
1.  **Census**: Scan all target expert weights to build a global nibble histogram [c/tools/repack_rans.py:18-19]().
2.  **Quantization**: Scale frequencies to sum exactly to $M=2^{14}$ using largest-remainder quantization via `quantize_freq` [c/tools/rans_format.py:65-78]().
3.  **Encoding**: Walk nibbles backwards to generate rANS streams using `rans_encode_stream` [c/rans.h:99-104]().

### 1.3 Entity Mapping: rANS Codec

| System Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Codec Core** | `rans_encode_stream`, `rans_decode_stream` | [c/rans.h:104-135]() |
| **Record Framing** | `rans_record_parse`, `rans_record_encode` | [c/rans.h:467-523]() |
| **SIMD Dispatch** | `rans_path_select`, `rans_record_decode_packed` | [c/rans.h:435-578]() |
| **Python Tooling** | `repack_rans.py`, `rans_verify.py` | [c/tools/repack_rans.py](), [c/tools/rans_verify.py]() |
| **C Bridge** | `rc_record_encode`, `rc_record_decode` | [c/tools/rans_ctypes.c:28-69]() |

**Diagram: rANS System Data Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Lossless_Compression"]
        B["SIMD_Interleaving"]
        C["Format_Validation"]
    end

    subgraph "Code_Entity_Space_rans_h"
        A --> D["rans_encode_stream"]
        A --> E["rans_decode_stream"]
        B --> F["RANS_NSTREAMS_256"]
        B --> G["rans_record_decode_packed"]
        C --> H["rans_record_parse"]
        C --> I["rans_err_E_TRUNCATED"]
    end

    subgraph "Tooling_c_tools"
        J["repack_rans_py"] -- "calls" --> K["rc_record_encode"]
        L["rans_verify_py"] -- "calls" --> M["rc_record_parse"]
    end
    
    K -- "wraps" --> D
    M -- "wraps" --> H
```
Sources: [c/rans.h:36-42](), [c/tools/rans_ctypes.c:1-10](), [c/tools/rans_verify.py:2-4]()

---

## 2. IQ3 Packing and Lattice Quantization

The IQ3 scheme (fmt=6) provides a 3.0625 bits-per-weight (bpw) quantization tier using an E8-style lattice codebook [c/tools/iq3_pack.py:7-13]().

### 2.1 IQ3 Container Layout
Weights are stored in 256-weight super-blocks (98 bytes each) [c/tools/iq3_pack.py:40]():
*   **Grid Indices**: 64 bytes (one `uint8` index per 4-dim magnitude block) [c/tools/iq3_pack.py:15]().
*   **Signs & Sub-scales**: 32 bytes (eight `uint32` words). Each word contains four 7-bit sign words (28 bits) and one 4-bit sub-scale [c/tools/iq3_pack.py:16-21]().
*   **Super-scale**: 2 bytes (`fp16` anchor scale `d`) [c/tools/iq3_pack.py:22]().

The reconstruction formula is: `value(w) = d * (0.5 + code) * 0.5 * grid[idx][j] * 0.5 * sign` [c/tools/iq3_pack.py:24]().

### 2.2 Odd-Parity Signs
To save space, only 7 signs are stored for every 8 weights. The 8th sign is derived such that the product of all 8 signs is +1 (even number of negatives) [c/tools/iq3_pack.py:29-32](). The encoder (`iq3_encode.c`) enforces this by flipping the sign of the smallest-magnitude weight in a block if the true signs violate parity [c/tools/iq3_encode.c:139-148]().

### 2.3 SIMD Encoder (`iq3_encode.c`)
The encoder searches for the nearest lattice point in a 256-entry codebook. It uses the identity:
`argmin_g ||m/db - g||^2 = argmin_g [ db*||g||^2 - 2*(m.g) ]` [c/tools/iq3_encode.c:15-17]().

The `nearest8` function uses AVX2 `_mm256_fmadd_ps` to accelerate the search over 8-lane groups [c/tools/iq3_encode.c:87-113]().

**Diagram: IQ3 Encoding Pipeline**
```mermaid
graph LR
    subgraph "Quantization_Logic"
        Input["F32_Weights"] --> Rot["Rotation_QuaRot"]
        Rot --> Search["Lattice_Search_Nearest_Grid"]
        Search --> Parity["Odd_Parity_Sign_Fix"]
        Parity --> Pack["Record_Packing"]
    end

    subgraph "Code_Entities_iq3_pack_py"
        Search --> P1["_nearest"]
        Pack --> P2["encode"]
        P2 -- "calls" --> P3["iq3_encode_C_library"]
    end

    subgraph "Code_Entities_iq3_encode_c"
        P3 --> E1["iq3_encode_abi"]
        P3 --> E2["encode_block"]
        E2 --> E3["nearest8"]
    end
```
Sources: [c/tools/iq3_pack.py:29-33](), [c/tools/iq3_pack.py:107-126](), [c/tools/iq3_encode.c:1-10](), [c/tools/iq3_encode.c:87-126]()

---

## 3. Tooling and Validation

### 3.1 Verification Suite
*   **`rans_verify.py`**: A comprehensive validator that checks shards for structural integrity, metadata correctness, and bit-exact re-encoding [c/tools/rans_verify.py:6-48](). It issues named refusals like `E_STREAM_FINAL_STATE` or `E_TABLE_CRC` [c/tools/rans_verify.py:34-44]().
*   **`test_rans.c`**: C-level oracle testing adversarial patterns (all-zero, single-symbol) and SIMD arm identity (Scalar, NEON, AVX-512) [c/tests/test_rans.c:5-19]().
*   **`quant_ablation.py`**: Used to measure the perplexity cost of quantization schemes (e.g., `int4-g128` vs `fp16`) before full model conversion [c/tools/quant_ablation.py:10-17]().

### 3.2 Build System Integration
The Makefile produces shared libraries used by the Python tools:
*   `libiq3`: SIMD-accelerated IQ3 encoder [c/tools/iq3_pack.py:81-87]().
*   `librans_c`: SIMD-accelerated rANS record processor [c/tools/rans_format.py:5-9]().

| Target | Binary | Source |
| :--- | :--- | :--- |
| `make iq3` | `libiq3.so` / `iq3.dll` | `iq3_encode.c` |
| `make rans` | `librans_c.so` / `rans_c.dll` | `rans_ctypes.c` |

Sources: [c/tools/iq3_pack.py:81-95](), [c/tools/rans_format.py:31-37](), [c/tools/rans_ctypes.c:1-10]()

---

# Page: OpenAI-Compatible API Server

# OpenAI-Compatible API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/openai_server.py](c/openai_server.py)
- [c/tests/test_anthropic_messages.py](c/tests/test_anthropic_messages.py)
- [c/tests/test_cli_output.py](c/tests/test_cli_output.py)
- [c/tests/test_openai_server.py](c/tests/test_openai_server.py)
- [docs/api.md](docs/api.md)
- [docs/serve_protocol.md](docs/serve_protocol.md)

</details>



The `openai_server.py` middleware provides a dependency-free, production-grade HTTP gateway for the Colibri inference engine. It translates standard OpenAI and Anthropic API requests into the engine's internal **Mux Protocol**, managing concurrent client connections through a sophisticated admission controller and streaming response multiplexer.

This layer allows Colibri to serve as a drop-in replacement for proprietary LLM backends in coding tools (e.g., Aider, Claude Code), web interfaces, and custom integrations while maintaining the engine's "zero-dependency" philosophy by using only the Python standard library [c/openai_server.py:2-6]().

### System Architecture

The server operates as a multi-threaded gateway that manages the lifecycle of a single `colibri` engine subprocess. It handles HTTP parsing, chat templating, and protocol translation, while the C engine performs the heavy-lift inference.

**Request Flow: HTTP to Engine Mux**
```mermaid
graph TD
    subgraph "External Clients"
        A["OpenAI SDK / curl"] -- "POST /v1/chat/completions" --> C
        B["Anthropic SDK / Claude Code"] -- "POST /v1/messages" --> C
    end

    subgraph "Middleware (openai_server.py)"
        C["APIServer (ThreadingHTTPServer)"] -- "admit()" --> D["GenerationScheduler"]
        D -- "Rendered Prompt" --> E["Engine.generate()"]
        E -- "SUBMIT <id> <slot>" --> F["Dispatcher Thread"]
    end

    subgraph "Code Entity Space (colibri.c)"
        F -- "stdin (Mux Protocol)" --> G["run_serve_mux()"]
        G -- "KV Cache Management" --> H["glm_moe_dsa forward"]
        H -- "DATA / DONE / ERROR" --> I["stdout"]
    end

    I -- "Line Parsing" --> E
    E -- "SSE / JSON Stream" --> C
    C -- "HTTP Response" --> A
```
Sources: [c/openai_server.py:22-23](), [c/openai_server.py:93-116](), [c/openai_server.py:1260-1280](), [docs/serve_protocol.md:11-12]()

---

### Middleware Internals

The server implements several critical features to bridge the gap between a stateless HTTP API and a stateful, resource-constrained MoE engine:

*   **GenerationScheduler**: A bounded FIFO admission controller that manages independent KV contexts (slots). It prevents head-of-line blocking by routing requests to specific slots based on conversation history hashing [c/openai_server.py:93-116](), [c/openai_server.py:138-155]().
*   **Protocol Translation**: The server includes a full translation layer for the Anthropic Messages API, including `tool_use` / `tool_result` blocks and the specific SSE event sequence required by Anthropic clients [c/openai_server.py:1008-1015](), [c/tests/test_anthropic_messages.py:1-12]().
*   **Stream Processing**: Specialized splitters like `ThinkingStreamSplit` and `InklingStreamSplit` handle the extraction of reasoning tokens and tool calls from the raw token stream in real-time [c/openai_server.py:530-545](), [c/openai_server.py:588-602]().
*   **Stop Filters**: Implements `StopFilter` to buffer tokens and detect client-provided stop sequences, ensuring they are not leaked into the final response [c/openai_server.py:488-505]().

For a deep dive into the scheduler, subprocess management, and stream parsing, see [API Server Internals (openai_server.py)](#7.1).

Sources: [c/openai_server.py:93-172](), [c/openai_server.py:488-528](), [c/openai_server.py:734-750]()

---

### API Surface and Mux Protocol

The server exposes a variety of endpoints for inference, health monitoring, and telemetry visualization.

**API Mapping and Code Entities**
```mermaid
graph LR
    subgraph "HTTP Endpoints"
        V1C["POST /v1/chat/completions"]
        V1M["POST /v1/messages"]
        EXP["GET /experts"]
        PRO["GET /profile"]
    end

    subgraph "Internal Logic"
        V1C --> RENDER["render_chat()"]
        V1M --> ANTHRO["anthropic_to_openai()"]
        EXP --> ATLAS["EMAP/HITS frames"]
        PRO --> PROF["PROF snapshots"]
    end

    subgraph "Engine Protocol"
        RENDER -- "SUBMIT" --> MUX["run_serve_mux()"]
        ANTHRO -- "SUBMIT" --> MUX
        ATLAS -- "Telemetry" --> MUX
        PROF -- "PERF" --> MUX
    end
```
Sources: [c/openai_server.py:734-750](), [c/openai_server.py:844-860](), [docs/serve_protocol.md:79-92](), [docs/api.md:95-105]()

**Key Protocol Features:**
*   **Continuous Batching**: The engine supports up to 16 KV slots via `KV_SLOTS`, allowing the server to multiplex several active generations simultaneously [docs/serve_protocol.md:41-44]().
*   **KV Slot Pinning**: Requests can be pinned to specific KV slots using `conversation_cache_slot` hashing to maximize prefix reuse and speed up multi-turn chat [c/openai_server.py:465-486](), [docs/serve_protocol.md:40-44]().
*   **Telemetry Frames**: The engine emits detailed `HWINFO`, `TIERS`, `EMAP`, and `PERF` frames that the server exposes via the `/experts` and `/profile` endpoints for the web dashboard [docs/serve_protocol.md:79-92](), [c/openai_server.py:43-50]().

For a complete reference of supported HTTP parameters, environment variables, and the low-level Mux wire format, see [API Reference and Serve Protocol](#7.2).

Sources: [docs/api.md:24-40](), [docs/serve_protocol.md:32-38](), [docs/serve_protocol.md:57-68]()

---

# Page: API Server Internals (openai_server.py)

# API Server Internals (openai_server.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/openai_server.py](c/openai_server.py)
- [c/tests/test_anthropic_messages.py](c/tests/test_anthropic_messages.py)
- [c/tests/test_cli_output.py](c/tests/test_cli_output.py)
- [c/tests/test_openai_server.py](c/tests/test_openai_server.py)
- [c/tests/test_openai_tools_e2e.py](c/tests/test_openai_tools_e2e.py)
- [c/tools/try_tool_calling.py](c/tools/try_tool_calling.py)
- [docs/api.md](docs/api.md)
- [docs/serve_protocol.md](docs/serve_protocol.md)

</details>



The `openai_server.py` script is a dependency-free, standard-library-only HTTP gateway that provides an OpenAI-compatible interface for the `colibri` C inference engine [c/openai_server.py:2-22](). It manages the engine subprocess lifecycle, handles request queuing, translates between various API protocols (OpenAI, Anthropic), and provides telemetry for the web dashboard.

## System Architecture

The server operates as a middleware layer between HTTP clients and the C engine. It uses a `ThreadingHTTPServer` to handle concurrent connections and a dedicated dispatcher thread to manage the line-oriented **Mux Protocol** over the engine's `stdin`/`stdout` [c/openai_server.py:22-41](), [docs/serve_protocol.md:1-12]().

"API Server to Engine Bridge"
```mermaid
graph TD
    subgraph "HTTP_Client_Space"
        C1["OpenAI_Client"]
        C2["Anthropic_Client"]
        C3["Web_Dashboard"]
    end

    subgraph "Python_Gateway_openai_server.py"
        SVR["APIServer_ThreadingHTTPServer"]
        SCHED["GenerationScheduler_FIFO"]
        DISP["Dispatcher_Thread"]
        
        SVR --> SCHED
        SCHED --> DISP
    end

    subgraph "Engine_Process_colibri.c"
        MUX["run_serve_mux"]
        KV["KV_Cache_Slots_0_15"]
        ENG["Inference_Loop"]
        
        DISP -- "SUBMIT_CANCEL_stdin" --> MUX
        MUX -- "DATA_DONE_STAT_stdout" --> DISP
        MUX --> KV
        MUX --> ENG
    end

    C1 -- "/v1/chat/completions" --> SVR
    C2 -- "/v1/messages" --> SVR
    C3 -- "/experts" --> SVR
```
Sources: [c/openai_server.py:93-112](), [c/openai_server.py:1262-1275](), [docs/serve_protocol.md:11-12]()

## GenerationScheduler and Admission Control

Because the engine uses a fixed number of KV slots (defined by `KV_SLOTS`, default 1), the server implements a `GenerationScheduler` to manage concurrent access [c/openai_server.py:93-112]().

*   **FIFO Admission**: Requests are queued if all slots are busy [c/openai_server.py:126-130]().
*   **Fair Slot Routing**: The scheduler avoids head-of-line blocking by admitting a request as soon as its target slot is free, even if earlier waiters are blocked on different slots [c/openai_server.py:138-154]().
*   **Timeouts and Rejection**: Requests are rejected with HTTP 429 if the queue is full or if the `queue_timeout` is exceeded [c/openai_server.py:128-129](), [c/openai_server.py:166-167]().

Sources: [c/openai_server.py:93-171](), [docs/api.md:67-74]()

## Protocol Translation Layers

### OpenAI Compatibility
The `APIHandler` implements `POST /v1/chat/completions` and `POST /v1/completions` [c/openai_server.py:843-851](). It uses `render_chat` to transform OpenAI message lists into the specific `<|system|>`, `<|user|>`, and `<|assistant|>` markers required by GLM-5.2 [c/openai_server.py:348-372]().

### Anthropic Translation (/v1/messages)
The server provides a native translation layer for the Anthropic Messages API [c/openai_server.py:1022-1036]().
*   **Request Mapping**: `anthropic_to_openai` converts Anthropic content blocks (including `tool_use` and `tool_result`) into OpenAI-shaped messages [c/openai_server.py:483-535]().
*   **SSE Event Sequence**: The server translates engine `DATA` frames into the specific Anthropic event sequence: `message_start` → `content_block_start` → `content_block_delta` → `message_delta` → `message_stop` [c/openai_server.py:1086-1135]().

Sources: [c/openai_server.py:348-372](), [c/openai_server.py:483-535](), [c/openai_server.py:1086-1135](), [docs/api.md:76-81]()

## Stream Processing and Filtering

The server applies several filters to the raw token stream before sending it to the client:

| Component | Purpose |
| :--- | :--- |
| `StopFilter` | Buffers tokens to detect and remove multi-token stop sequences before they reach the client [c/openai_server.py:255-274](). |
| `ThinkingStreamSplit` | Separates the `<think>` block into the `reasoning_content` field for OpenAI or the `thinking` block for Anthropic [c/openai_server.py:298-320](). |
| `InklingStreamSplit` | Specialized splitter for the Inkling model's hybrid output format [c/openai_server.py:323-345](). |
| `parse_tool_calls` | Detects `<tool_call>` tags in the stream. It includes **tail recovery** to salvage partial calls if the engine truncates output before the closing tag [c/openai_server.py:573-614](). |

Sources: [c/openai_server.py:255-345](), [c/openai_server.py:573-614](), [c/tests/test_openai_tools_e2e.py:55-57]()

## Engine Mux Protocol Dispatcher

The server maintains a background thread that parses the engine's `stdout` into frames [c/openai_server.py:1288-1320]().

"Engine Frame Dispatcher"
```mermaid
graph LR
    subgraph "Engine_Output"
        RAW["stdout_Pipe"]
    end

    subgraph "Dispatcher_Logic"
        P["readline"]
        F{"Frame_Type"}
        
        P --> F
        F -- "DATA" --> D["Queue_to_HTTP_Stream"]
        F -- "DONE" --> DN["Finalize_Request_Stats"]
        F -- "ERROR" --> E["Raise_APIError"]
        F -- "HWINFO_EMAP" --> T["Update_Telemetry_Cache"]
        F -- "PROF" --> PR["Append_to_Profile_Turn_Window"]
    end

    RAW --> P
```
Sources: [c/openai_server.py:1288-1355](), [docs/serve_protocol.md:57-91]()

## Key Internal Functions

### conversation_cache_slot
Calculates a stable hash of the conversation history to determine if a request can reuse a specific KV slot [c/openai_server.py:465-480](). This enables prefix-caching across stateless HTTP requests.

### HTTP Keep-Alive Body Draining
To prevent socket leakage and ensure correct behavior with keep-alive connections, the server includes logic to fully drain request bodies even if an error occurs early in processing [c/openai_server.py:793-803]().

Sources: [c/openai_server.py:465-480](), [c/openai_server.py:793-803]()

---

# Page: API Reference and Serve Protocol

# API Reference and Serve Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/openai_server.py](c/openai_server.py)
- [c/route_trace.h](c/route_trace.h)
- [c/telemetry.h](c/telemetry.h)
- [c/tests/test_anthropic_messages.py](c/tests/test_anthropic_messages.py)
- [c/tests/test_cli_output.py](c/tests/test_cli_output.py)
- [c/tests/test_openai_server.py](c/tests/test_openai_server.py)
- [c/tests/test_route_trace.c](c/tests/test_route_trace.c)
- [docs/api.md](docs/api.md)
- [docs/routing-telemetry.md](docs/routing-telemetry.md)
- [docs/serve_protocol.md](docs/serve_protocol.md)

</details>



The `colibri` system exposes an OpenAI-compatible HTTP API via a Python gateway (`openai_server.py`) that communicates with the C inference engine through a specialized line-oriented multiplexing protocol [c/openai_server.py:2-7](). This architecture enables high-performance streaming MoE inference while maintaining compatibility with industry-standard tools and frontends [docs/api.md:5-9]().

## HTTP Endpoints

The `APIServer` (based on `ThreadingHTTPServer`) provides the following endpoints [c/openai_server.py:22](), [c/openai_server.py:1260-1280]():

| Endpoint | Method | Protocol | Description |
| :--- | :--- | :--- | :--- |
| `/v1/chat/completions` | `POST` | OpenAI | Primary chat interface with SSE support [docs/api.md:14-22](). |
| `/v1/messages` | `POST` | Anthropic | Translation layer for Claude-compatible clients [docs/api.md:76-82](). |
| `/v1/completions` | `POST` | OpenAI | Legacy text completion endpoint [docs/api.md:24-26](). |
| `/v1/models` | `GET` | OpenAI | Lists the currently loaded model [docs/api.md:24-25](). |
| `/health` | `GET` | Colibri | Returns `active`, `queued`, and `completed` counts [docs/api.md:72-74](). |
| `/experts` | `GET` | Colibri | Latest `EMAP`/`HITS` telemetry for the Brain UI [docs/serve_protocol.md:101-102](). |
| `/profile` | `GET` | Colibri | Rolling window of `PROF` snapshots [c/openai_server.py:43](). |
| `/` | `GET` | Static | Serves the React web dashboard from `web/dist` [docs/serve_protocol.md:103-104](). |

**Sources:** [c/openai_server.py:1260-1280](), [docs/api.md:1-40](), [docs/serve_protocol.md:95-105]()

## The Mux Protocol (Engine ⇄ Server)

When `SERVE_BATCH=1` is set, the engine uses the **Mux Protocol**, a continuous batching wire format that allows one model process to handle up to 16 independent KV slots [docs/serve_protocol.md:9-12]().

### Request Frames (Server to Engine)
The gateway sends line-prefixed frames to the engine's `stdin` [docs/serve_protocol.md:3-7]():

*   `SUBMIT <id> <slot> <bytes> <max_tokens> <temp> <top_p>`: Initiates generation. The engine reads exactly `<bytes>` of payload followed by a newline [docs/serve_protocol.md:35-47]().
*   `STOP <id>`: Gracefully ends generation, persisting KV state and usage history [docs/serve_protocol.md:48-50]().
*   `CANCEL <id>`: Aborts the request and frees the slot immediately [docs/serve_protocol.md:51-52]().

### Response Frames (Engine to Server)
The engine writes frames to `stdout` [docs/serve_protocol.md:57-60]():

*   `READY`: Emitted once when the model is loaded and IO is ready [docs/serve_protocol.md:21-28]().
*   `DATA <id> <n>\n<text>`: A decoded token fragment [docs/serve_protocol.md:62]().
*   `DONE <id> STAT <emitted> <tok_s> <hit_pct> <rss_gb> <prompt_tokens> <limited>`: Final statistics for a turn [docs/serve_protocol.md:67-68]().
*   `ERROR <id> <CODE>`: Signals failures like `CONTEXT_EXCEEDED` or `SLOT_BUSY` [c/openai_server.py:75-90](), [docs/serve_protocol.md:69-73]().

**Sources:** [docs/serve_protocol.md:1-77](), [c/openai_server.py:40-41]()

## KV Slots and Cache Management

The `GenerationScheduler` manages access to the engine's fixed KV slots [c/openai_server.py:93-96]().

*   **FIFO Admission**: Requests are queued if all slots are busy. The scheduler uses a `Condition` variable to notify waiters when slots become free [c/openai_server.py:107-130]().
*   **Cache Slot Pinning**: The `conversation_cache_slot` function hashes the conversation history to assign a stable slot ID, maximizing KV cache reuse across turns [c/openai_server.py:348-360]().
*   **Head-of-Line Blocking Prevention**: The scheduler allows a request to jump the queue if its specific target `slot` is free, even if the queue head is waiting for a different busy slot [c/openai_server.py:138-155]().

**Sources:** [c/openai_server.py:93-175](), [c/openai_server.py:348-360]()

## Protocol Extensions

Colibri supports several non-standard extensions via HTTP headers and JSON body fields:

*   **`enable_thinking`**: Enables the `<think>` block for GLM-5.2 reasoning [docs/api.md:38-40]().
*   **`x_colibri_ignore_leading_stop`**: Discards leading stop sequences until the first non-whitespace content, useful for cleaning up role-marker artifacts [docs/api.md:29-32]().
*   **`COLI_TOOL_SALVAGE`**: An internal mechanism to recover malformed tool calls by parsing the tail of the stream [c/openai_server.py:650-665]().
*   **`response_format`**: Supports `json_object`, `json_schema`, and `gbnf` for constrained decoding [c/tests/test_openai_server.py:130-140]().

**Sources:** [docs/api.md:29-40](), [c/openai_server.py:650-665](), [c/tests/test_openai_server.py:130-140]()

## Telemetry and Expert Atlas

The engine provides real-time telemetry used by the "Brain" visualization in the web dashboard [docs/serve_protocol.md:79-80]().

*   **EMAP (Expert Map)**: A row-major bitmap of all experts. Each byte encodes the 2-bit tier (VRAM/RAM/Disk) and 6-bit log-bucketed usage heat [docs/serve_protocol.md:85](). This heat is derived from the `eusage` counters maintained in the engine [c/telemetry.h:57-63]().
*   **HITS**: A 1-bit-per-expert bitmap showing which experts were routed since the last `HITS` frame [docs/serve_protocol.md:86](). The `ehit_mark` function updates this state per turn [c/telemetry.h:57-63]().
*   **PERF**: Detailed timing breakdown per turn, including `t_edisk` (disk load time), `t_emm` (expert matmul), and `t_attn` (attention) [docs/serve_protocol.md:87]().
*   **Expert History**: Routing telemetry is persisted in the `.coli_usage` file using a sparse text format defined in `route_trace.h` [c/route_trace.h:19-30](). This format includes dimension headers (layer/expert counts) and engine identification hashes to prevent model-history mismatches [c/route_trace.h:37-45]().

**Sources:** [docs/serve_protocol.md:79-91](), [c/route_trace.h:1-80](), [c/telemetry.h:55-63]()

## System Entity Mapping

The following diagrams bridge the gap between protocol concepts and their implementation in the Python gateway and C engine.

**Title: Request Handling Data Flow**
```mermaid
graph TD
    subgraph "HTTP_Client"
        REQ["POST /v1/chat/completions"]
    end

    subgraph "openai_server.py"
        Handler["APIHandler.do_POST()"]
        Sched["GenerationScheduler.admit()"]
        Template["render_chat()"]
        Mux["Engine.generate()"]
    end

    subgraph "colibri_c_engine"
        ServeMux["run_serve_mux()"]
        KV["KV_SLOTS (Buffer)"]
        Forward["glm_moe_dsa_forward()"]
    end

    REQ --> Handler
    Handler --> Sched
    Sched --> Template
    Template --> Mux
    Mux -- "SUBMIT frame" --> ServeMux
    ServeMux --> KV
    KV --> Forward
    Forward -- "DATA frame" --> Mux
    Mux -- "SSE Stream" --> REQ
```
**Sources:** [c/openai_server.py:93-175](), [c/openai_server.py:945-980](), [docs/serve_protocol.md:33-56]()

**Title: Protocol Frame to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Mux_Protocol_Wire"
        F_SUBMIT["SUBMIT <id> <slot>"]
        F_DATA["DATA <id> <n>"]
        F_EMAP["EMAP <rows> <cols> <hex>"]
        F_DONE["DONE <id> STAT"]
    end

    subgraph "openai_server.py_Entities"
        E_Scheduler["GenerationScheduler"]
        E_Dispatcher["_read_engine_turn()"]
        E_Profile["PROFILE_TURNS (window)"]
    end

    subgraph "colibri_c_Entities"
        C_Slot["Model.kv_slots[slot]"]
        C_Atlas["rt_save() in route_trace.h"]
        C_EHit["ehit_mark() in telemetry.h"]
    end

    F_SUBMIT --> E_Scheduler
    E_Scheduler --> C_Slot
    C_Slot --> F_DATA
    F_DATA --> E_Dispatcher
    F_EMAP --> C_Atlas
    C_Atlas --> E_Profile
    F_DONE --> E_Dispatcher
    C_EHit --> F_EMAP
```
**Sources:** [c/openai_server.py:18-20](), [c/openai_server.py:93-115](), [docs/serve_protocol.md:57-91](), [c/route_trace.h:142-145](), [c/telemetry.h:57-63]()

---

# Page: Alternative Model Engines

# Alternative Model Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/coli](c/coli)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/metal.md](docs/metal.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



This page provides a high-level overview of the additional per-family inference engines available in the colibrì repository. While `colibri.c` is the primary engine for GLM-5.2, the project maintains specialized engines for other Mixture-of-Experts (MoE) architectures. These engines share core utilities like `st.h` (safetensors), `tok.h` (tokenizer), and `quant.h` (quantization) but implement unique forward passes, attention mechanisms, and routing logic specific to their model families [README.md:21-24]().

## Architecture Family Comparison

| Engine | Target Model | Active Params | Total Params | Key Innovation |
| :--- | :--- | :--- | :--- | :--- |
| `olmoe.c` | OLMoE-1B-7B | 1B | 7B | Stage-A validation target, merged expert format. |
| `inkling.c` | Inkling 975B | 41B | 975B | Hybrid SWA/Global attention, learned relative bias. |
| `kimi_k3.c` | Kimi K3 2.8T | 104B | 2.8T | KDA (Recurrent), AttnRes, Native MXFP4 streaming. |
| `deepseek_v4.c`| DeepSeek V4 | 21B | 284B | DSpark extension, dedicated CI tiny-model fixtures. |

**Sources:** [README.md:21-24](), [c/coli:149-155](), [docs/ENVIRONMENT.md:13-18]()

## Engine to Code Entity Mapping

The following diagram bridges the high-level engine names to their primary entry points and data structures within the codebase.

```mermaid
graph TD
    subgraph "Inference_Engines"
        OL["olmoe.c"]
        INK["inkling.c"]
        K3["kimi_k3.c"]
        DV4["deepseek_v4.c"]
    end

    subgraph "Core_Structures"
        M_OL["Model_OLMoE"]
        M_INK["Model_Inkling"]
        M_K3["Model_Kimi"]
        M_DV4["Model_DeepSeekV4"]
    end

    subgraph "Primary_Entry_Points"
        L_OL["olmoe_main"]
        L_INK["serve_loop"]
        L_K3["k3_main / K3CHAT1"]
        L_DV4["deepseek_v4_main"]
    end

    OL --> M_OL
    INK --> M_INK
    K3 --> M_K3
    DV4 --> M_DV4

    M_OL --> L_OL
    M_INK --> L_INK
    M_K3 --> L_K3
    M_DV4 --> L_DV4
```
**Sources:** [c/coli:149-155](), [docs/ENVIRONMENT.md:13-18](), [c/coli:70-87]()

---

## 8.1 OLMoE Engine (olmoe.c)

The `olmoe.c` engine served as the project's **Stage-A validation target**. It established the baseline for streaming MoE experts from disk on consumer hardware before the more complex GLM-5.2 implementation [docs/ENVIRONMENT.md:18]().

*   **Design:** Uses a float32 dense-resident architecture with a per-layer LRU expert cache utilizing int8 quantization.
*   **Merged Format:** Employs a `merged_weight` format for single-read expert loading to minimize I/O overhead.
*   **Validation:** Verified the core streaming MoE design and pilot prefetcher against `ref.json` reference outputs.

For details, see [OLMoE Engine (olmoe.c)](#8.1).

**Sources:** [docs/ENVIRONMENT.md:18](), [c/coli:153]()

---

## 8.2 Inkling Engine (inkling.c)

The `inkling.c` engine supports the **Inkling 975B** MoE. It manages a massive parameter count (41B active) using architectural features designed for long-context efficiency [c/coli:151]().

*   **Hybrid Attention:** Combines sliding-window attention (SWA) with global attention (KDA) and depthwise short convolutions (`sconv`).
*   **Routing:** Utilizes a sigmoid router with adaptive TOPP trimming and shared experts to optimize routing stability.
*   **Backends:** Features a CUDA BF16 resident backend (`backend_cuda_ink.cu`) and supports dense-int4g64 conversion for systems with limited RAM.

For details, see [Inkling Engine (inkling.c)](#8.2).

**Sources:** [c/coli:151](), [docs/ENVIRONMENT.md:17]()

---

## 8.3 Kimi K3 Engine (kimi_k3.c)

The `kimi_k3.c` engine handles the **2.8T Kimi K3** MoE, representing the upper bound of model scale currently supported by the colibrì framework [c/coli:152]().

*   **KDA & MLA:** Implements Kimi Delta Attention recurrence with delta-rule updates and Multi-Head Latent Attention (MLA) with NoPE.
*   **MXFP4 Native:** Supports native MXFP4 quantization (`matmul_mxfp4`) to stream weights with minimal precision loss.
*   **Interface:** Uses the `K3CHAT1` wire protocol and Rank-BPE tokenizer with a Han pre-tokenizer for optimized Chinese language processing.

For details, see [Kimi K3 Engine (kimi_k3.c)](#8.3).

**Sources:** [c/coli:152](), [docs/ENVIRONMENT.md:16]()

---

## 8.4 DeepSeek V4 Engine (deepseek_v4.c)

The `deepseek_v4.c` engine is the latest addition, targeting the **DeepSeek V4 Flash** (284B) model [c/coli:150]().

*   **DSpark Extension:** Integrates the DSpark extension (`deepseek_v4_dspark.inc`) for specialized computation patterns.
*   **CI Infrastructure:** Includes a dedicated `deepseek_v4_tiny/` fixture and a test suite covering prefix reuse and CLI integration to ensure stability.
*   **Build System:** Managed via a dedicated `Makefile.deepseek-v4` to handle specific dependencies and optimizations.

For details, see [DeepSeek V4 Engine (deepseek_v4.c)](#8.4).

**Sources:** [c/coli:150](), [README.md:21-22]()

---

## System Architecture: Engine & Quantization Mapping

This diagram shows how different engines interact with the shared quantization kernels and the storage layer.

```mermaid
graph LR
    subgraph "Engine_Layers"
        OL["olmoe.c"]
        INK["inkling.c"]
        K3["kimi_k3.c"]
        DV4["deepseek_v4.c"]
    end

    subgraph "Quantization_Kernels"
        I8["matmul_q_Int8"]
        I4["matmul_i4_GS64"]
        MX["matmul_mxfp4"]
        IQ3["matmul_iq3"]
    end

    subgraph "Storage_IO"
        ST["st.h_Safetensors"]
        OD["O_DIRECT_pread"]
    end

    OL --> I8
    INK --> I4
    K3 --> MX
    DV4 --> IQ3

    I8 & I4 & MX & IQ3 --> ST
    ST --> OD
```
**Sources:** [docs/ENVIRONMENT.md:13-18](), [docs/vulkan.md:47-49](), [docs/cuda.md:10-14]()

---

# Page: OLMoE Engine (olmoe.c)

# OLMoE Engine (olmoe.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/olmoe.c](c/olmoe.c)
- [c/ref_olmoe_real.json](c/ref_olmoe_real.json)
- [c/tools/convert_olmoe.py](c/tools/convert_olmoe.py)
- [c/tools/convert_olmoe_merged.py](c/tools/convert_olmoe_merged.py)
- [c/tools/make_olmoe_real_oracle.py](c/tools/make_olmoe_real_oracle.py)
- [c/tools/test_olmoe_real.py](c/tools/test_olmoe_real.py)

</details>



The `olmoe.c` engine serves as the **Stage-A validation target** for the colibrì project. Its primary purpose was to provide a bit-exact C port of the initial Python reference implementation to validate the core streaming Mixture-of-Experts (MoE) logic before scaling the architecture to support GLM-5.2 [c/olmoe.c:1-3]().

It implements the OLMoE (Open Language Mixture of Experts) architecture with a focus on functional correctness and memory efficiency through expert quantization, a per-layer LRU expert cache, and an advanced pilot prefetcher [c/olmoe.c:5-22]().

## Architecture Overview

OLMoE in `colibrì` is designed as a hybrid memory model:
*   **Dense Resident Components:** Embeddings, Attention (Q, K, V, O), Routers, Layer Norms, and the LM Head are kept permanently in RAM as `float32` [c/olmoe.c:5-6]().
*   **Streaming Expert Components:** MLP experts (Gate, Up, and Down projections) are stored on disk in a `merged_weight` format and streamed into a per-layer cache on demand [c/olmoe.c:6, 72]().

### Model Structure and Configuration
The engine uses a `Model` struct to manage the lifecycle of the transformer. Configuration is parsed from the standard `config.json` [c/olmoe.c:51-58]().

| Entity | Role |
| :--- | :--- |
| `Cfg` | Stores hyperparameters: `hidden`, `n_layers`, `n_experts`, `topk`, etc. [c/olmoe.c:51-58]() |
| `Layer` | Holds pointers to dense resident weights for a specific transformer block [c/olmoe.c:61-63]() |
| `Slot` | Represents a single expert entry in the cache, containing quantized weights (`g`, `u`, `d`) and scales [c/olmoe.c:72]() |
| `LCache` | The per-layer LRU (Least Recently Used) cache manager [c/olmoe.c:73]() |

**Sources:** [c/olmoe.c:51-73](), [c/olmoe.c:75-99]()

## Expert Cache and Quantization

To fit the model into consumer RAM, `olmoe.c` implements a "dequant-on-use" strategy within its expert cache.

### LRU Cache Mechanism
Each layer maintains an `LCache` containing a fixed number of `Slot` structures [c/olmoe.c:73]().
1.  **Identification:** Experts are identified by `eid` [c/olmoe.c:72]().
2.  **Quantization:** Weights are stored as `int8_t` (per-row symmetric quantization) with a `float` scale factor for each row [c/olmoe.c:65-72](). This reduces the expert memory footprint from 4 bytes/param to ~1 byte/param [c/olmoe.c:67-68]().
3.  **Eviction:** The `used` timestamp tracks access patterns to facilitate LRU eviction when a new expert must be loaded from disk [c/olmoe.c:72]().

### Quantized Matmul (`matmul_q`)
The engine performs matrix multiplication directly on the quantized weights. The kernel `matmul_q` applies the row-wise scale during the accumulation process [c/olmoe.c:149-153](). On architectures with appropriate SIMD support, it utilizes optimized dot-product instructions for accelerated 8-bit integer dot products [c/olmoe.c:154-165]().

```mermaid
graph TD
    subgraph "matmul_q Execution"
        X["Input Vector (float32)"]
        Q["Quantized Weights (int8)"]
        S["Row Scales (float32)"]
        ACC["Accumulator (float32)"]
        OUT["Output (float32)"]

        X --> ACC
        Q --> ACC
        ACC -->|"Multiply by Scale"| OUT
        S --> OUT
    end
```
**Sources:** [c/olmoe.c:65-73](), [c/olmoe.c:149-165]()

## Streaming MoE and Prefetching

The engine implements a sophisticated prefetcher to hide SSD latency.

### Pilot Prefetcher
The `pilot_worker` thread runs asynchronously to pre-load experts before they are needed by the main compute thread [c/olmoe.c:117-131]().
*   **Routing Momentum:** Uses an EMA of gate logits (`momentum_logits`) to stabilize routing predictions across tokens [c/olmoe.c:89-94]().
*   **LFRU Eviction Guard:** When `PILOT_EVICT_GUARD=1`, the engine uses an LFRU (Least Frequently Recently Used) score to protect "hot" experts from being evicted by prefetcher activity [c/olmoe.c:107, 110-114]().
*   **Merged Weights:** Experts are stored in a consolidated `merged_weight` format, allowing `gate_proj`, `up_proj`, and `down_proj` to be loaded in a single `pread` call [c/tools/convert_olmoe_merged.py:4-5, 95-101]().

### System Mapping
The following diagram maps the logical transformer components to the C structures and functions in `olmoe.c`.

```mermaid
graph LR
    subgraph "Memory Space"
        RAM_DENSE["Resident RAM (float32)"]
        RAM_CACHE["Expert Cache (int8)"]
        DISK["Model Shards (Disk)"]
    end

    subgraph "Code Entities"
        MODEL_STRUCT["struct Model"]
        LAYER_STRUCT["struct Layer"]
        LC_STRUCT["struct LCache"]
        MM_Q["matmul_q()"]
        PILOT["pilot_worker()"]
    end

    MODEL_STRUCT --> RAM_DENSE
    LAYER_STRUCT --> RAM_DENSE
    LC_STRUCT --> RAM_CACHE
    DISK -->|"pread / st.h"| RAM_CACHE
    PILOT -->|"Prefetch"| RAM_CACHE
    RAM_CACHE --> MM_Q
    RAM_DENSE --> MM_Q
```
**Sources:** [c/olmoe.c:5-22](), [c/olmoe.c:72-99](), [c/olmoe.c:117-131](), [c/tools/convert_olmoe_merged.py:95-101]()

## Validation and Tooling

### Validation Targets
The engine was validated against two primary reference files:
*   `ref.json`: Original reference for the Stage-A logic [c/olmoe.c:3]().
*   `ref_olmoe_real.json`: Reference generated from the actual `OLMoE-1B-7B` HuggingFace model [c/ref_olmoe_real.json:1-28]().

The `test_olmoe_real.py` script automates this by running `olmoe.exe` and comparing output tokens against the oracle to ensure bit-exact determinism [c/tools/test_olmoe_real.py:1-9]().

### Conversion Pipeline
The `convert_olmoe_merged.py` script is the primary tool for preparing models. It is **disk-safe** and **RAM-safe**, processing source shards one at a time to minimize peak resource usage [c/tools/convert_olmoe_merged.py:7-12](). It consolidates the MLP projections and applies row-wise quantization identical to the engine's internal logic [c/tools/convert_olmoe_merged.py:45-51, 95-101]().

**Sources:** [c/olmoe.c:1-3](), [c/tools/convert_olmoe_merged.py:1-19](), [c/tools/test_olmoe_real.py:1-9](), [c/ref_olmoe_real.json:1-28]()

---

# Page: Inkling Engine (inkling.c)

# Inkling Engine (inkling.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/backend_cuda_ink.cu](c/backend_cuda_ink.cu)
- [c/backend_cuda_ink.h](c/backend_cuda_ink.h)
- [c/inkling.c](c/inkling.c)
- [c/kv_prefix.h](c/kv_prefix.h)
- [c/tests/test_kv_prefix.c](c/tests/test_kv_prefix.c)
- [c/tools/convert_inkling_dense_int4.py](c/tools/convert_inkling_dense_int4.py)
- [c/tools/convert_inkling_int4.py](c/tools/convert_inkling_int4.py)
- [c/tools/make_tiny_inkling_audio.py](c/tools/make_tiny_inkling_audio.py)
- [docs/inkling.md](docs/inkling.md)

</details>



The **Inkling Engine** is a specialized C inference implementation for the Thinking Machines Inkling 975B MoE model [c/inkling.c:1-4](). It focuses on reproducing the exact mathematical behavior of the reference transformers implementation while enabling inference on consumer hardware through a hybrid of resident weights and streamed experts [c/inkling.c:6-23]().

## Architecture Overview

Inkling's architecture differs significantly from the standard `colibri.c` (GLM-5.2) pipeline. It utilizes a hybrid attention mechanism and depthwise short convolutions (sconv) rather than MLA or RoPE [c/inkling.c:6-18]().

### 1. Hybrid Attention (KDA)
Inkling interleaves two types of attention layers, typically in a 5:1 ratio [c/inkling.c:7-8]():
*   **Sliding-Window Layers:** Uses a window size (default 512) and a specific number of KV heads (`swa_kv`) [c/inkling.c:63-64]().
*   **Global Layers:** Standard GQA that applies to the full context, utilizing a separate head configuration (`n_kv`) [c/inkling.c:62]().
*   **Log-Length Scaling:** Global layers past a certain token floor (`log_floor`) apply a `tau` scaling factor to the attention scores [c/inkling.c:11-12]().

### 2. Position Bias and Convolutions
Instead of rotary embeddings (RoPE), Inkling uses **Learned Relative-Position Bias** [c/inkling.c:9-10]().
*   A projection `r_proj(x)` mixes a per-layer bank of biases (`relp`) based on the backward distance between tokens [c/inkling.c:9-10](), [c/inkling.c:101]().
*   **Short Convolutions (sconv):** Depthwise-causal convolutions (kernel size 4) are applied at four stages: on K and V inside attention, after the attention projection, and after the MLP [c/inkling.c:12-13]().

### 3. MoE Routing (Sigmoid Router)
Inkling employs a sigmoid-based router with a loss-free bias for Top-K selection [c/inkling.c:14-15]().
*   **Shared Experts:** Results from routed experts are combined with `n_shared` shared experts, jointly normalized and scaled by `route_scale` and `global_scale` [c/inkling.c:15-16]().
*   **Routing Scaling:** Combine weights are sigmoids of the raw logits jointly normalized over topk routed and shared experts [c/inkling.c:14-16]().

### 4. Audio Input (DMel)
Inkling supports multimodal audio input through discretized log-mel frames (DMel) [docs/inkling.md:95-103]().
*   **DMel Processing:** 80 mel bands per 50ms, quantized to 16 levels [docs/inkling.md:97-98]().
*   **Audio Tower:** Uses a dedicated embedding table (`audio_enc`) and RMSNorm (`audio_norm`) [c/inkling.c:134-135]().
*   **Integration:** Audio frames are swapped in at the `<|audio|>` placeholder positions [docs/inkling.md:99-100]().

### 5. Data Layout and Types
The engine manages three distinct memory tiers to fit the 975B model:
*   **Resident Weights:** Attention projections, norms, and shared experts. Stored in RAM (BF16/F32) or VRAM [c/inkling.c:81-87]().
*   **Routed Experts:** 464 GB of weights stored on disk, loaded via an LRU cache (`LCache`) [c/inkling.c:20-22](), [c/inkling.c:122-123]().
*   **Quantized Dense Container:** An optional `dense-int4g64` container can reduce the resident set from ~50GB to ~15GB for low-RAM systems [docs/inkling.md:43-56]().

---

## Entity Map: Natural Language to Code

### Model Structure and Logic
| System Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Model Configuration** | `Cfg` struct | [c/inkling.c:60-73]() |
| **Layer Definition** | `Layer` struct | [c/inkling.c:97-108]() |
| **Resident Weight** | `Wt` struct | [c/inkling.c:92-95]() |
| **Expert Cache Slot** | `Slot` struct | [c/inkling.c:114-121]() |
| **KV Prefix Reuse** | `kv_prefix` struct | [c/kv_prefix.h:40-45]() |
| **Audio Embedding** | `audio_enc` (Wt) | [c/inkling.c:134]() |

### I/O and Conversion
| System Concept | Code Entity | File |
| :--- | :--- | :--- |
| **BF16 to Int4 Conv** | `convert_inkling_int4.py` | [c/tools/convert_inkling_int4.py:1-27]() |
| **Dense Quantizer** | `convert_inkling_dense_int4.py` | [c/tools/convert_inkling_dense_int4.py:2-39]() |
| **Multimodal Oracle** | `make_tiny_inkling_audio.py` | [c/tools/make_tiny_inkling_audio.py:2-12]() |
| **CUDA Backend** | `backend_cuda_ink.cu` | [c/backend_cuda_ink.cu:1-8]() |

---

## Data Flow: Forward Pass

The following diagram illustrates the sequence of operations within a single Inkling layer, highlighting the interaction between the resident weights and the streamed MoE experts.

### Inkling Layer Execution Flow
```mermaid
graph TD
    Input["Input Tensor (x)"] --> LN1["in_ln (RMSNorm)"]
    LN1 --> AttnBranch["Attention Branch"]
    LN1 --> MLPBranch["MLP / MoE Branch"]

    subgraph "Attention (Hybrid/KDA)"
        AttnBranch --> QKV["Q, K, V Projections (Wt)"]
        QKV --> KVSConv["K/V Short Convolutions (sconv)"]
        KVSConv --> RelBias["Relative Position Bias (relp)"]
        RelBias --> Softmax["Softmax + Global Tau Scaling"]
        Softmax --> OProj["O Projection (Wt)"]
        OProj --> AttnSConv["Post-Attn Short Conv (sconv)"]
    end

    subgraph "MLP / MoE"
        MLPBranch --> Router["Sigmoid Router (router)"]
        Router --> TOPK["Top-K Selection + Bias"]
        TOPK --> ECache["Expert Cache (Slot)"]
        ECache --> ExpertMM["Routed Expert MatMul"]
        MLPBranch --> SharedExp["Shared Experts MatMul (Wt)"]
        ExpertMM --> Combine["Weighted Sum (Sigmoid) + Global Scale"]
        SharedExp --> Combine
        Combine --> MLPSConv["Post-MLP Short Conv (sconv)"]
    end

    AttnSConv --> Add1["Residual Add"]
    MLPSConv --> Add2["Residual Add"]
    Add2 --> Output["Layer Output"]
```
**Sources:** [c/inkling.c:6-18](), [c/inkling.c:97-108](), [c/inkling.c:114-121]()

---

## Memory Management and Quantization

Inkling implements a multi-tier memory strategy to handle the 975B parameter count.

### Memory Tiering Table
| Component | Default Storage | Low-RAM Optimization | Code Reference |
| :--- | :--- | :--- | :--- |
| **Routed Experts** | Disk (Int4) | N/A (Streamed) | [c/inkling.c:20-22]() |
| **Attention Wts** | RAM (BF16) | `dense-int4g64` (Int8/Int4) | [docs/inkling.md:40-42]() |
| **Shared Experts** | RAM (BF16) | `dense-int4g64` (Int4) | [docs/inkling.md:66]() |
| **Embed/LM Head** | RAM (BF16) | Int8 Per-row | [c/tools/convert_inkling_dense_int4.py:27]() |
| **SConv/Norms** | RAM (F32) | Untouched | [c/tools/convert_inkling_dense_int4.py:28]() |

### Expert Cache Logic
The `LCache` manages routed experts using an LRU policy with optional pinning.
1.  **Pinning:** Experts can be marked as `pinned` to prevent eviction based on usage history [c/inkling.c:116]().
2.  **Container Packing:** Experts are kept packed in RAM (e.g., int4 nibbles) to double the effective cache capacity [c/inkling.c:110-113]().
3.  **Quantization on Load:** If `quant_bits` is set, experts are runtime-quantized to int8 (`q13`, `q2`) [c/inkling.c:119]().

**Sources:** [c/inkling.c:110-123](), [docs/inkling.md:40-60](), [c/tools/convert_inkling_dense_int4.py:59-86]()

---

## KV Prefix Reuse (kv_prefix.h)

To optimize long conversations, Inkling utilizes a prefix reuse mechanism that skips prefilling tokens that match the current attention state [c/kv_prefix.h:1-16]().

### Reuse Logic
*   **Invariant:** The `fed` array records exactly which token IDs produced the current state [c/kv_prefix.h:26-27]().
*   **Taint:** If the state consumes non-token input (like audio mel frames), it is marked `tainted` and cannot be reused [c/kv_prefix.h:29-33]().
*   **Match:** The `kv_prefix_reuse` function compares the new prompt against `fed` to determine the reusable length [c/kv_prefix.h:123-129]().

**Sources:** [c/kv_prefix.h:40-45](), [c/kv_prefix.h:123-129](), [c/tests/test_kv_prefix.c:22-32]()

---

## CUDA Backend (backend_cuda_ink.cu)

The CUDA backend for Inkling is "minimal," focusing purely on offloading the resident weight matmuls to VRAM to bypass the DDR5 bandwidth bottleneck [c/backend_cuda_ink.h:1-6]().

### CUDA Data Flow
```mermaid
sequenceDiagram
    participant CPU as Host (inkling.c)
    participant VRAM as Device Memory
    participant GPU as CUDA Kernel (mm_bf16_kernel)

    Note over CPU, VRAM: Initialization
    CPU->>VRAM: ink_cuda_upload (Resident Weights)
    
    Note over CPU, GPU: Per-Token Decode
    CPU->>VRAM: Async Copy Activation (x)
    VRAM->>GPU: Stride contraction (bf16)
    GPU->>GPU: f32 Accumulate (Warp-level)
    GPU->>VRAM: Write Output (y)
    VRAM->>CPU: Async Copy Result
    CPU->>CPU: ink_cuda_stream_synchronize
```
**Sources:** [c/backend_cuda_ink.cu:39-91](), [c/backend_cuda_ink.h:1-18]()

### Key Functions
*   `ink_cuda_init(int dev)`: Sets `cudaDeviceScheduleSpin` to minimize wakeup latency for the ~727 small matmul calls per token [c/backend_cuda_ink.cu:18-31]().
*   `mm_bf16_kernel`: A custom kernel where one warp handles one output row. It performs 4-byte coalesced loads of weight rows and uses `__shfl_down_sync` for warp-level reduction [c/backend_cuda_ink.cu:48-66]().
*   `ink_cuda_matmul_bf16`: Manages host-to-device staging buffers (`g_hx`, `g_hy`) using pinned memory to ensure `cudaMemcpyAsync` performance [c/backend_cuda_ink.cu:12-15](), [c/backend_cuda_ink.cu:68-91]().

---

## Implementation Details: inkling.c

### Dense Quantization Path
When RAM is limited, `convert_inkling_dense_int4.py` creates a `dense-int4g64.safetensors` sidecar [docs/inkling.md:46-56]().
*   **Format:** Nibble-packed int4 with symmetric scales every 64 elements (`gs=64`) [c/tools/convert_inkling_dense_int4.py:20-23]().
*   **Classification:** Attention, shared experts, and dense MLP projections are quantized; norms and biases are kept as raw F32 [c/tools/convert_inkling_dense_int4.py:59-86]().

### Serve Loop Protocol
Inkling implements a serve loop that polls `stdin` for commands, allowing it to interface with the `openai_server.py` gateway [c/inkling.c:32](). It supports:
*   `-p`: Streaming greedy generation [docs/inkling.md:86]().
*   `--chat`: Automatic wrapping of prompts in Inkling's specific chat template, including `<|content_text|>` and `<|message_model|>` tokens [docs/inkling.md:87]().
*   `--audio`: Support for spoken input via raw DMel frames [docs/inkling.md:89-90]().

**Sources:** [c/inkling.c:32](), [docs/inkling.md:84-90](), [c/tools/convert_inkling_dense_int4.py:2-39]()

---

# Page: Kimi K3 Engine (kimi_k3.c)

# Kimi K3 Engine (kimi_k3.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/kimi_k3.c](c/kimi_k3.c)
- [c/tests/fixtures/kimi_chat_wire.txt](c/tests/fixtures/kimi_chat_wire.txt)
- [c/tests/test_kimi_usage_cli.py](c/tests/test_kimi_usage_cli.py)
- [c/tests/test_tok_kimi.c](c/tests/test_tok_kimi.c)
- [c/tests/test_tok_kimi_tiny.c](c/tests/test_tok_kimi_tiny.c)
- [c/tests/tok_kimi_tiny.json](c/tests/tok_kimi_tiny.json)
- [c/tools/k3_ref.py](c/tools/k3_ref.py)
- [c/tools/k3_repack.py](c/tools/k3_repack.py)
- [c/tools/k3_tokenizer.py](c/tools/k3_tokenizer.py)
- [docs/kimi_k3.md](docs/kimi_k3.md)

</details>



The Kimi K3 engine is a specialized inference implementation within the colibrì ecosystem designed for the **Kimi K3 2.8T** Mixture-of-Experts (MoE) model. It operates as a sibling to `colibri.c` (GLM-5.2) and `inkling.c`, sharing core headers for I/O (`st.h`), quantization (`quant.h`), and tokenization (`tok.h`) while implementing a unique architecture characterized by hybrid recurrence, NoPE (No Positional Encoding), and AttnRes residual mixing.

## Architecture and Forward Pass

Kimi K3 utilizes a 93-layer architecture with 7168 hidden dimensions [c/kimi_k3.c:4-16](). It is distinguished by four primary structural innovations:

1.  **Hybrid Attention (KDA + MLA):** The model alternates between 69 Kimi Delta Attention (KDA) layers and 24 gated Multi-Head Latent Attention (MLA) layers [c/kimi_k3.c:5-8]().
2.  **NoPE (No Positional Encoding):** Positional information is implicitly handled via KDA's internal decay and convolution mechanisms rather than explicit RoPE or absolute embeddings [docs/kimi_k3.md:22-24]().
3.  **AttnRes (Attention Residuals):** Replaces standard residual streams with a running `prefix_sum` and block snapshots (layers 0, 12, 24, ..., 84). Mixing is performed via a softmax over normalized scores [c/kimi_k3.c:9-12]().
4.  **Stable LatentMoE:** A routing mechanism using a sigmoid router with `e_score_correction_bias` and top-16 selection [c/kimi_k3.c:13-18]().

### Kimi Delta Attention (KDA)
KDA implements a per-head recurrence (96 heads, 128 dim) [c/kimi_k3.c:25-31]().
- **ShortConv4:** Inputs $q, k, v$ are processed through a causal 4-tap depthwise convolution [docs/kimi_k3.md:28]().
- **Delta-Rule Update:** The state $S$ is updated using the rule $S = (I - \beta k k^T) \text{Diag}(\alpha) S + \beta k v^T$ [c/kimi_k3.c:30]().
- **Decay:** Per-channel decay $g_k$ is computed via a low-rank projection of the input [c/kimi_k3.c:29]().
- **Activation:** Uses **SiTU-GLU**: $b_1 \cdot \tanh(g/b_1) \cdot \sigma(g) \cdot b_2 \cdot \tanh(u/b_2)$, where $b_1=4, b_2=25$ [c/kimi_k3.c:17-18]().

### AttnRes Mixing Logic
| Component | Implementation |
| :--- | :--- |
| **Snapshots** | Layers 0, 12, 24, ..., 84 [c/kimi_k3.c:10]() |
| **Scoring** | $(v \cdot (res\_norm.w \odot res\_proj.w)) / rms(v)$ [docs/kimi_k3.md:39-40]() |
| **Mixing** | Softmax mix of raw un-normalized snapshots and prefix_sum [docs/kimi_k3.md:40]() |

**Sources:** [c/kimi_k3.c:4-31](), [docs/kimi_k3.md:18-47](), [c/tools/k3_ref.py:77-78]()

## Data Flow: From Weights to Inference

The engine manages weights in two tiers: resident weights (quantized at load) and routed experts (native MXFP4 streamed from disk).

### System Data Flow Diagram
"System-wide Data Flow for Kimi K3 Inference"
```mermaid
graph TD
    subgraph "Storage (NVMe/SSD)"
        HF["HF Safetensors (MXFP4 Experts)"]
        RPK["Repacked Container (.qs scales)"]
    end

    subgraph "RAM (Resident)"
        KDA_W["KDA Weights (Int4/Int8)"]
        MLA_W["MLA Weights (Int8)"]
        AttnRes["AttnRes Snapshots"]
    end

    subgraph "Kimi K3 Engine (kimi_k3.c)"
        LOADER["Model Loader (model_init)"]
        STREAM["Expert Streamer (O_DIRECT)"]
        KDA_REC["KDA Recurrence State (S)"]
        ROUTER["LatentMoE Sigmoid Router"]
    end

    HF -->|pread / O_DIRECT| STREAM
    RPK --> LOADER
    LOADER -->|Quantize on Load| KDA_W
    LOADER -->|Quantize on Load| MLA_W
    
    STREAM -->|MXFP4 Matmul| ROUTER
    KDA_W --> KDA_REC
    MLA_W --> KDA_REC
    
    KDA_REC -->|AttnRes Mix| Final["Final Norm & Head"]
```
**Sources:** [c/kimi_k3.c:107-135](), [docs/kimi_k3.md:49-61](), [c/tools/k3_repack.py:6-18]()

## Weight Management and Quantization

### MXFP4 Native Quantization
Kimi K3 routed experts are stored in **MXFP4** (e2m1 nibbles + ue8m0 scale per 32 elements) [c/kimi_k3.c:19-21](). The engine uses `matmul_mxfp4` from `quant.h` to compute directly on this layout without decompressing to higher precision, preserving QAT (Quantization-Aware Training) fidelity [docs/kimi_k3.md:55-57]().

### Repacking Tool (k3_repack.py)
The `k3_repack.py` utility converts HF shards into a format optimized for the colibrì engine [c/tools/k3_repack.py:1-22]().
- **Expert Alignment:** Orders experts by ID and places the six tensors of an expert back-to-back (`w1p w1s w2p w2s w3p w3s`) to enable a single `pread` per expert [c/tools/k3_repack.py:6-8](), [c/tools/k3_repack.py:120-127]().
- **Pre-Quantization:** Quantizes resident BF16 weights into Int8 or Int4-g64 with `.qs` scale sidecars, reducing startup time from minutes to seconds [c/tools/k3_repack.py:9-13]().

**Sources:** [c/tools/k3_repack.py:1-127](), [docs/kimi_k3.md:84-114]()

## Tokenizer and Protocol

### Rank-BPE Tokenizer
The engine uses a 200k vocabulary (o200k) with a specific **Han pre-tokenizer** [docs/kimi_k3.md:118-121]().
- **Logic:** If `merges` are empty in `tokenizer.json`, the engine switches to **Rank-BPE**, merging pairs with the lowest vocab ID [c/tools/k3_tokenizer.py:10-15]().
- **Pre-tokenizer:** Uses a regex that prioritizes Han character runs (`\p{Han}`) and excludes them from standard letter classes [c/tools/k3_tokenizer.py:31-40](), [c/tests/test_tok_kimi_tiny.c:20-22]().

### K3CHAT1 Wire Protocol
The engine supports a multi-channel chat format defined in `c/tests/fixtures/kimi_chat_wire.txt` [c/tests/fixtures/kimi_chat_wire.txt:1-8]().
- **Channels:** Separate channels for `think` (reasoning) and `response` [c/kimi_k3.c:56]().
- **Format:** Uses `M` (Message), `KimiA` (Kimi Answer), and `G` (Generate) sentinels [c/tests/fixtures/kimi_chat_wire.txt:1-8]().

**Sources:** [c/tools/k3_tokenizer.py:1-40](), [docs/kimi_k3.md:115-130](), [c/tests/fixtures/kimi_chat_wire.txt:1-8](), [c/tests/test_tok_kimi_tiny.c:1-28]()

## Code Entity Map

"Mapping of Architecture to Code Entities"
```mermaid
classDiagram
    class Model {
        +Cfg c
        +Layer* L
        +Slot ws[64]
        +LCache* ecache
        +float** kstate
    }
    class Layer {
        +Kda a
        +Mla m
        +Moe moe
        +float* attn_sw
        +float* mlp_sw
    }
    class Kda {
        +W q, k, v, o, g
        +float* conv_q
        +float* fa, fb
        +float* dt, A
    }
    class Moe {
        +float* router
        +W lat_down
        +W lat_up
        +W sh_gate
    }
    Model "1" *-- "93" Layer : contains
    Layer "1" *-- "1" Kda : if is_kda
    Layer "1" *-- "1" Moe : if sparse
```
**Sources:** [c/kimi_k3.c:88-135]()

## Execution Environment (ENV)

| Variable | Default | Description |
| :--- | :--- | :--- |
| `K3_BITS` | `4` | Load-time quantization bits for KDA/latent/shared/dense [c/kimi_k3.c:39]() |
| `K3_MLA_BITS` | `8` | Quantization bits for MLA projections [c/kimi_k3.c:40]() |
| `K3_EXPERT_GB` | `8` | LRU cache budget for routed experts [c/kimi_k3.c:42]() |
| `K3_DIRECT` | `1` | Enable `O_DIRECT` for expert streaming [c/kimi_k3.c:50]() |
| `K3_PIPE` | `1` | Overlap expert loads with compute [c/kimi_k3.c:52]() |
| `K3_THINK` | `1` | Enable the "think" channel in chat mode [c/kimi_k3.c:56]() |
| `K3_IDOT` | `1` | Use int8-activation expert matmuls [c/kimi_k3.c:51]() |

**Sources:** [c/kimi_k3.c:38-63](), [docs/kimi_k3.md:69-82]()

---

# Page: DeepSeek V4 Engine (deepseek_v4.c)

# DeepSeek V4 Engine (deepseek_v4.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/Makefile.deepseek-v4](c/Makefile.deepseek-v4)
- [c/deepseek_v4.c](c/deepseek_v4.c)
- [c/deepseek_v4.h](c/deepseek_v4.h)
- [c/deepseek_v4_dspark.inc](c/deepseek_v4_dspark.inc)
- [c/deepseek_v4_internal.h](c/deepseek_v4_internal.h)
- [c/tests/test_deepseek_v4.c](c/tests/test_deepseek_v4.c)
- [c/tests/test_deepseek_v4_dspark_source.py](c/tests/test_deepseek_v4_dspark_source.py)
- [c/tests/test_deepseek_v4_prefix.py](c/tests/test_deepseek_v4_prefix.py)
- [c/tests/test_deepseek_v4_tiny.py](c/tests/test_deepseek_v4_tiny.py)
- [c/tok.h](c/tok.h)
- [docs/deepseek-v4.md](docs/deepseek-v4.md)
- [docs/deepseek-v4.zh-CN.md](docs/deepseek-v4.zh-CN.md)

</details>



The DeepSeek V4 engine is a specialized inference implementation within the colibrì framework, optimized for the DeepSeek-V4-Flash architecture. It features a target-only CPU inference path with an integrated speculative decoding extension (DSpark), optimized memory management for Mixture-of-Experts (MoE) streaming, and a dedicated test suite for validating prefix reuse and teacher-forcing accuracy.

## Architecture and Core Components

The engine is built using an amalgamated design where `deepseek_v4.c` serves as the primary implementation file, including specialized units via preprocessor definitions [c/deepseek_v4.c:4-9](). The architecture separates the core transformer logic from the speculative DSpark extension to allow for modular compilation and validation.

### Key Data Structures

| Structure | Purpose | Location |
| :--- | :--- | :--- |
| `ColiV4Engine` | Opaque handle representing the loaded model, weights, and global expert cache. | [c/deepseek_v4_internal.h:79-79]() |
| `ColiV4Session` | Represents an active inference context, including KV cache and sampling state. | [c/deepseek_v4.h:115-115]() |
| `ColiDeepSeekV4Config` | Stores model hyperparameters (hidden size, heads, MoE routing, RoPE). | [c/deepseek_v4.h:15-53]() |
| `ColiDeepSeekV4LayerPlan` | Describes the tensor layout and memory requirements for a specific layer. | [c/deepseek_v4_internal.h:156-164]() |
| `V4DSparkStage` | Internal state for one of the three DSpark speculative stages. | [c/deepseek_v4_dspark.inc:32-60]() |

### Code Entity Space: Engine Initialization and Execution

The following diagram illustrates the relationship between the public API and the internal implementation entities.

```mermaid
graph TD
    subgraph "Public API (deepseek_v4.h)"
        OPEN["coli_v4_engine_open()"]
        SESS["coli_v4_session_create()"]
        GEN["coli_v4_session_generate()"]
    end

    subgraph "Internal Logic (deepseek_v4.c / internal.h)"
        PLAN["coli_v4_layer_plan()"]
        LOAD["coli_v4_layer_load()"]
        ST_IDX["coli_st_index_open()"]
        MTP["v4_dspark_draft()"]
    end

    subgraph "Storage (st.h / quant.h)"
        ST_FIND["st_find()"]
        MATMUL["matmul_fp8()"]
    end

    OPEN --> ST_IDX
    ST_IDX --> ST_FIND
    OPEN --> PLAN
    PLAN --> LOAD
    GEN --> MTP
    GEN --> MATMUL
```
**Sources:** [c/deepseek_v4.h:98-152](), [c/deepseek_v4_internal.h:45-194](), [c/deepseek_v4_dspark.inc:18-18](), [docs/deepseek-v4.md:11-18]()

---

## DSpark Speculative Decoding

DSpark is a native C implementation of the DeepSeek-V4 speculative architecture. It utilizes three "MTP" (Multi-Token Prediction) transformer stages to generate draft candidates that are subsequently verified by the target model [c/deepseek_v4_dspark.inc:1-19]().

### Implementation Details
- **Stages:** The implementation evaluates three distinct MTP stages [c/deepseek_v4_dspark.inc:21-21]().
- **Memory Management:** DSpark expert weights are stored in a separate bounded LRU cache to prevent eviction of the main model's expert cache [c/deepseek_v4_dspark.inc:10-11]().
- **Weight Formats:** FP8 weights (E4M3) are expanded to F32 scales during load to utilize branch-free hot paths in the kernel [c/deepseek_v4_dspark.inc:36-38]().
- **Verification:** Candidates generated by `v4_dspark_draft` are only committed after exact verification against the target model's hidden states [c/deepseek_v4_dspark.inc:12-12]().

**Sources:** [c/deepseek_v4_dspark.inc:1-81](), [c/tests/test_deepseek_v4_dspark_source.py:17-36]()

---

## Memory and I/O Optimization

The engine employs specialized I/O strategies to handle the large MoE expert weights (approx. 256 experts per layer) while maintaining a low memory footprint.

### Streaming Expert Loading
The engine uses `O_DIRECT` and aligned bounce buffers for large SSD reads to bypass the OS page cache [c/deepseek_v4.c:109-146](). The `coli_st_read_at_streaming` function implements this logic, falling back to standard buffered `pread` if direct I/O is unavailable or alignment fails [c/deepseek_v4.c:117-178]().

### Memory Policy
The resource planner reserves a minimum workspace and then allocates the remaining RAM to the expert cache [docs/deepseek-v4.md:36-41]().
- **Dense Weights:** Occupy ~6.27 GiB, typically kept resident [docs/deepseek-v4.md:39-40]().
- **Output Head:** BF16 head occupies ~1.06 GiB, also resident [docs/deepseek_v4.md:40-40]().
- **Expert Cache:** Scaled dynamically based on the `--ram` budget [docs/deepseek-v4.md:41-41]().

**Sources:** [c/deepseek_v4.c:109-178](), [docs/deepseek-v4.md:36-50]()

---

## Serving and Prefix Reuse

The engine supports persistent serving through the `SUBMIT`/`DATA`/`DONE` protocol, which enables KV cache prefix reuse across sequential requests [c/tests/test_deepseek_v4_prefix.py:10-12]().

### Prefix Reuse Logic
When a new request is submitted, the engine checks if the prompt is a strict extension of the previous context. If so, it reuses the existing attention state, significantly reducing prefill time [c/tests/test_deepseek_v4_prefix.py:102-123]().
- **Validation:** The `test_deepseek_v4_prefix.py` suite ensures that a "warm" session produces tokens identical to a "cold" prefill [c/tests/test_deepseek_v4_prefix.py:135-139]().
- **Reset:** If a prompt diverges from the cached prefix, the engine automatically performs a full re-prefill [c/tests/test_deepseek_v4_prefix.py:154-183]().

### Data Flow in Serving Mode

```mermaid
sequenceDiagram
    participant Client
    participant Engine as "deepseek_v4 (SERVE=1)"
    participant KV as "KV Cache Slot"

    Client->>Engine: SUBMIT (Prompt A)
    Engine->>KV: Prefill & Store Prompt A
    Engine->>Client: DATA (Tokens for A)
    Engine->>Client: DONE (reuse=0)

    Client->>Engine: SUBMIT (Prompt A + B)
    Engine->>KV: Check Prefix (Matches A)
    Engine->>KV: Append B to existing A state
    Engine->>Client: DATA (Tokens for A+B)
    Engine->>Client: DONE (reuse=len(A))
```
**Sources:** [c/tests/test_deepseek_v4_prefix.py:37-82](), [c/tests/test_deepseek_v4_prefix.py:100-152]()

---

## Build and Testing

### Compilation
The engine is compiled using a dedicated Makefile (`Makefile.deepseek-v4`) which supports x86-64 and aarch64 on Linux and Windows (MSYS2) [c/Makefile.deepseek-v4:1-3](). It uses `-march=native` (or specific x86-64-v3 targets) and OpenMP for parallelization [c/Makefile.deepseek-v4:30-46]().

### Test Infrastructure
1.  **Tiny Fixture:** A CI-friendly tiny model fixture is used for regression testing, covering teacher forcing and greedy decoding [c/tests/test_deepseek_v4_tiny.py:2-13]().
2.  **Oracle Validation:** The engine supports an `--oracle` mode to compare its output against a reference JSON file, ensuring token-exact parity [c/tests/test_deepseek_v4_tiny.py:50-79]().
3.  **Unit Tests:** `test_deepseek_v4.c` provides low-level C-side testing for the attention cache, configuration parsing, and math kernels [c/tests/test_deepseek_v4.c:19-102]().

**Sources:** [c/Makefile.deepseek-v4:1-78](), [c/tests/test_deepseek_v4_tiny.py:1-179](), [c/tests/test_deepseek_v4.c:1-102]()

---

# Page: Resource Planning and Hardware Discovery

# Resource Planning and Hardware Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/doctor.py](c/doctor.py)
- [c/resource_plan.py](c/resource_plan.py)
- [c/tests/test_doctor.py](c/tests/test_doctor.py)
- [c/tests/test_env_defaults.py](c/tests/test_env_defaults.py)
- [c/tests/test_resource_plan.py](c/tests/test_resource_plan.py)
- [docs/benchmarks.md](docs/benchmarks.md)

</details>



This section covers the **Colibrì** hardware orchestration and diagnostic suite. The system is designed to bridge the gap between high-level model requirements and the diverse constraints of consumer hardware (VRAM, RAM, and Disk tiers). It ensures that the streaming MoE engine is configured for optimal performance without exceeding physical memory limits.

The orchestration is split into two primary components:
1.  **Resource Planner (`resource_plan.py`)**: A logic engine that probes hardware, analyzes model shards, and generates an optimized execution plan.
2.  **Doctor Diagnostics (`doctor.py`)**: A diagnostic tool that validates the integrity of the model installation, environment, and binary linkage.

## System Architecture

The hardware discovery system acts as a pre-flight controller for the C inference engine. Before the engine starts, the Python-side orchestration probes the system to determine how many experts can fit into "Hot" (VRAM) and "Warm" (RAM) tiers, leaving the remainder in the "Cold" (Disk/NVMe) tier.

### Natural Language to Code Entity Space

The following diagram maps high-level hardware concepts to the specific code entities responsible for their discovery and management.

**Hardware Discovery Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Available RAM"]
        B["GPU VRAM & Count"]
        C["Physical CPU Cores"]
        D["Disk Throughput"]
        E["SSD Probe State"]
    end

    subgraph "Code Entity Space (resource_plan.py)"
        A --> F["memory_available()"]
        B --> G["discover_gpus()"]
        C --> H["physical_cpu_count()"]
        D --> I["iobench.c (External)"]
        E --> J["read_ssd_probe()"]
    end

    subgraph "Internal Logic"
        F & G & H & J --> K["build_plan()"]
        K --> L["environment_for_plan()"]
    end

    L --> M["Engine ENV (OMP_NUM_THREADS, COLI_CUDA, etc.)"]
```
**Sources:** [c/resource_plan.py:79-143](), [c/resource_plan.py:213-228](), [c/resource_plan.py:321-395](), [c/resource_plan.py:535-580]()

## Resource Planner (resource_plan.py)

The `resource_plan.py` module is responsible for calculating the allocation of model weights across hardware tiers. It performs a deep analysis of `.safetensors` shards to distinguish between **dense** weights (always resident in memory) and **expert** weights (streamed or cached).

### Key Responsibilities
*   **Model Analysis**: `analyze_model` reads safetensors headers to calculate the exact byte requirements for dense and expert components, using regex to identify expert tensors [c/resource_plan.py:15-16](), [c/resource_plan.py:37-76]().
*   **Cross-Platform Probing**: Implements platform-specific memory detection (e.g., `GlobalMemoryStatusEx` on Windows, `vm_stat` on macOS, and `/proc/meminfo` on Linux) [c/resource_plan.py:79-143]().
*   **SSD Performance Awareness**: Reads the `.coli_ssd` probe file generated by the engine to adjust cold-tier steering, using a strict grammar to avoid corrupt measurements [c/resource_plan.py:146-173](), [c/resource_plan.py:213-228]().
*   **Tier Allocation**: `build_plan` distributes experts based on a policy (e.g., `quality`, `balanced`, or `experimental-fast`), ensuring that the RAM budget is never over-allocated [c/resource_plan.py:321-395]().
*   **Environment Translation**: `environment_for_plan` converts the calculated plan into environment variables that the C engine understands, such as `OMP_NUM_THREADS`, `CUDA_EXPERT_GB`, and `DIRECT` [c/resource_plan.py:535-580]().

For detailed implementation details on tier logic and auto-tuning, see [Resource Planner (resource_plan.py)](#9.1).

**Sources:** [c/resource_plan.py:1-76](), [c/tests/test_resource_plan.py:75-91](), [c/tests/test_env_defaults.py:47-54]()

## Doctor Diagnostics (doctor.py)

The `doctor.py` suite provides a read-only diagnostic report of the installation. It is used to troubleshoot performance issues or loading failures by verifying that the model files match the expected architecture and that the system environment is correctly configured.

### Diagnostic Flow
The `run_doctor` function executes a series of checks, ranging from basic path existence to deep container validation.

**Diagnostic Verification Pipeline**
```mermaid
graph LR
    subgraph "doctor.py Diagnostic Suite"
        Check1["model.path"] --> Check2["model.config"]
        Check2 --> Check3["model.shards"]
        Check3 --> Check4["deep_container_report()"]
    end

    subgraph "Validation Logic"
        Check4 --> V1["_safetensors_header()"]
        Check4 --> V2["_tensor_layout()"]
        Check4 --> V3["_shard_sequence_report()"]
    end

    V1 & V2 & V3 --> R["JSON/Human Report"]
```
**Sources:** [c/doctor.py:30-43](), [c/doctor.py:98-173](), [c/doctor.py:176-210]()

### Key Features
*   **Shard Integrity**: Validates shard sequences (e.g., `model-X-of-Y.safetensors` vs `out-X.safetensors`) and detects missing or duplicate files [c/doctor.py:98-173]().
*   **Tensor Layout Checks**: Performs byte-range checks on every tensor in the model to ensure the file isn't truncated or corrupted, verifying `data_offsets` against `dtype` and `shape` [c/doctor.py:70-95]().
*   **Linkage Inspection**: Checks for the presence of necessary runtime libraries, such as CUDA or HIP, and warns if a GPU is detected but the engine is CPU-only [c/tests/test_doctor.py:140-151]().
*   **SSD Probe Validation**: Reports the status of the storage performance probe, identifying if it is missing, legacy, or foreign to the current volume [c/doctor.py:230-250](), [c/tests/test_doctor.py:167-175]().

For details on the diagnostic checks and output formats, see [Doctor Diagnostics (doctor.py)](#9.2).

**Sources:** [c/doctor.py:1-95](), [c/tests/test_doctor.py:80-92]()

## Summary Table: Orchestration Components

| Feature | Entity | Purpose |
| :--- | :--- | :--- |
| **Memory Probe** | `memory_available` | Determines free system RAM across Linux/Win/Mac. |
| **GPU Discovery** | `discover_gpus` | Detects NVIDIA/AMD devices and free VRAM. |
| **CPU Detection** | `physical_cpu_count` | Identifies physical cores to set `OMP_NUM_THREADS` correctly. |
| **SSD Probe** | `read_ssd_probe` | Reads engine-measured disk throughput from `.coli_ssd`. |
| **Model Analysis** | `analyze_model` | Measures dense vs expert byte counts in shards. |
| **Health Check** | `run_doctor` | Validates file integrity and environment readiness. |
| **Plan Builder** | `build_plan` | Orchestrates expert placement across VRAM/RAM/Disk. |

**Sources:** [c/resource_plan.py:37-76](), [c/resource_plan.py:79-173](), [c/resource_plan.py:213-228](), [c/doctor.py:11-34]()

---

# Page: Resource Planner (resource_plan.py)

# Resource Planner (resource_plan.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/doctor.py](c/doctor.py)
- [c/resource_plan.py](c/resource_plan.py)
- [c/tests/fixtures/glm52_replay_python.json](c/tests/fixtures/glm52_replay_python.json)
- [c/tests/fixtures/glm52_replay_smoke.json](c/tests/fixtures/glm52_replay_smoke.json)
- [c/tests/test_doctor.py](c/tests/test_doctor.py)
- [c/tests/test_env_defaults.py](c/tests/test_env_defaults.py)
- [c/tests/test_mirror_plan.py](c/tests/test_mirror_plan.py)
- [c/tests/test_placement_balance.py](c/tests/test_placement_balance.py)
- [c/tests/test_placement_crossval.py](c/tests/test_placement_crossval.py)
- [c/tests/test_resource_plan.py](c/tests/test_resource_plan.py)
- [c/tools/mirror_plan.py](c/tools/mirror_plan.py)
- [docs/benchmarks.md](docs/benchmarks.md)

</details>



The Resource Planner is the hardware orchestration layer of colibrì. It is responsible for analyzing model requirements, probing system capabilities (CPU, RAM, VRAM, Disk), and generating an optimized execution plan. This plan determines how model tensors are tiered across available hardware and sets environment variables to tune the C inference engine for the specific host environment.

## Hardware Discovery and Probing

The planner performs cross-platform hardware detection to establish the physical constraints of the host system.

### Memory Probing
The `memory_available()` function implements platform-specific logic to determine "reclaimable" memory—RAM that can be used for the expert cache without triggering swap [c/resource_plan.py:79-143]().
*   **Linux**: Reads `MemAvailable` from `/proc/meminfo` [c/resource_plan.py:81-83]().
*   **Windows**: Uses `GlobalMemoryStatusEx` via `ctypes` to retrieve `ullAvailPhys` [c/resource_plan.py:89-107](). If sandboxed, it falls back to `GetPhysicallyInstalledSystemMemory` [c/resource_plan.py:112-116]().
*   **macOS**: Aggregates `vm_stat` pages (free, inactive, speculative, purgeable) and multiplies by the system page size [c/resource_plan.py:122-133]().

### CPU and SMT Detection
To avoid performance degradation from over-subscription, the planner distinguishes between logical threads and physical cores.
*   **Physical Core Count**: On Linux, it parses `lscpu -p=core,socket` to count unique core/socket pairs, ensuring `OMP_NUM_THREADS` matches physical hardware rather than SMT threads [c/resource_plan.py:202-220]().
*   **Socket Count**: Detected via `lscpu` or `sysctl hw.packages` to inform NUMA-aware scheduling (`COLI_NUMA`) [c/resource_plan.py:223-255]().

### GPU Discovery
The `discover_gpus()` function identifies accelerators and their free VRAM [c/resource_plan.py:146-152]().
*   **NVIDIA**: Queries `nvidia-smi` for index, name, and memory stats [c/resource_plan.py:155-183]().
*   **AMD**: Falls back to `rocm-smi` if NVIDIA tools are absent [c/resource_plan.py:186-194]().

### SSD Throughput Probe
The planner reads cached storage performance data from a `.coli_ssd` file located in the model directory [c/resource_plan.py:260-264](). 
*   **Strict Grammar**: The `parse_ssd_cache` function enforces a strict `v2 <gbs> <st_dev>` format to ensure measurements are tied to the specific physical volume [c/resource_plan.py:160-188]().
*   **Volume Validation**: It compares the `st_dev` (device ID) in the cache against the current filesystem to prevent stale measurements after a model is moved to a different drive [c/resource_plan.py:277-278]().

Sources: [c/resource_plan.py:79-280](), [c/tests/test_resource_plan.py:70-155]()

## Model Analysis

The `analyze_model(model)` function scans `.safetensors` shards to calculate the exact memory footprint required for different tiers [c/resource_plan.py:37-76]().

| Category | Description | Source |
| :--- | :--- | :--- |
| `dense_bytes` | Tensors required for every forward pass (Embeddings, Attention, Shared Experts). | [c/resource_plan.py:69]() |
| `expert_bytes` | Total size of all routed MoE experts. | [c/resource_plan.py:70]() |
| `per_cap_bytes` | The size of a single "slot" (one expert per layer) across the whole model. | [c/resource_plan.py:74]() |
| `typical_expert_bytes` | Median size of an individual expert, used for cache slot sizing. | [c/resource_plan.py:73]() |

Sources: [c/resource_plan.py:18-76](), [c/tests/test_resource_plan.py:63-69]()

## Tier Allocation Logic

The `build_plan` function orchestrates the three-tier memory strategy (VRAM Hot / RAM Warm / Disk Cold) [c/resource_plan.py:330-557]().

### Allocation Tiers
1.  **VRAM (Hot)**: Prioritizes the KV Cache and Dense weights. If space remains, it allocates a portion of the expert cache to GPU memory (`CUDA_EXPERT_GB`) [c/resource_plan.py:461-483]().
2.  **RAM (Warm)**: Houses the primary expert cache. The planner calculates `cache_slots_per_layer` based on remaining RAM after accounting for dense weights and runtime overhead [c/resource_plan.py:485-508]().
3.  **Disk (Cold)**: All experts not currently in the VRAM or RAM caches reside on NVMe storage, loaded on-demand via `O_DIRECT` [c/resource_plan.py:510-518]().

### Bottleneck Classification
The planner classifies the system into one of four performance profiles [c/resource_plan.py:539-550]():
*   **Compute-bound**: High VRAM/RAM availability; bottleneck is the GPU/CPU execution.
*   **Memory-bound**: Model fits in RAM but not VRAM; bottleneck is system memory bandwidth.
*   **Disk-bound**: Model exceeds RAM; bottleneck is NVMe IOPS/throughput.
*   **Mixed**: Hybrid constraints.

### Policy Modes
*   **Quality**: Preserves quantization levels and prioritizes cache stability [c/resource_plan.py:381]().
*   **Balanced**: Default trade-off between speed and resource usage [c/resource_plan.py:384]().
*   **Experimental-Fast**: Aggressive prefetching and lower memory safety margins [c/resource_plan.py:388]().

Sources: [c/resource_plan.py:330-557](), [c/tests/test_placement_balance.py:22-28]()

## Environment Translation

The `environment_for_plan(plan)` function translates the calculated hardware plan into environment variables that the C engine (`colibri.c`) consumes [c/resource_plan.py:586-639]().

### System Architecture to Code Entity Mapping

**Orchestration Flow**
```mermaid
graph TD
    A["coli chat / coli run"] -- "calls" --> B["resource_plan.py:build_plan()"]
    B -- "probes" --> C["memory_available()"]
    B -- "probes" --> D["physical_cpu_count()"]
    B -- "probes" --> E["discover_gpus()"]
    B -- "analyzes" --> F["analyze_model()"]
    
    F -- "extracts" --> G["dense_bytes"]
    F -- "extracts" --> H["expert_bytes"]
    
    B -- "logic" --> I["Tier Allocation Logic"]
    I -- "output" --> J["Plan Object"]
    
    J -- "translation" --> K["environment_for_plan()"]
    K -- "sets" --> L["OMP_NUM_THREADS"]
    K -- "sets" --> M["CUDA_EXPERT_GB"]
    K -- "sets" --> N["RAM_GB"]
```
Sources: [c/resource_plan.py:330-639](), [c/tests/test_resource_plan.py:75-126]()

### Variable Mapping Table

| Environment Variable | Source Code Logic | Purpose |
| :--- | :--- | :--- |
| `OMP_NUM_THREADS` | `plan["cpu"]["physical_cores"]` | Prevents SMT thrashing [c/resource_plan.py:601]() |
| `RAM_GB` | `plan["tiers"]["ram"]["budget_bytes"]` | Sets the engine's expert cache size [c/resource_plan.py:612]() |
| `CUDA_EXPERT_GB` | `plan["tiers"]["vram"]["budget_bytes"]` | Offloads experts to VRAM [c/resource_plan.py:621]() |
| `COLI_NUMA` | `plan["cpu"]["sockets"] > 1` | Enables NUMA-aware matmul [c/resource_plan.py:603]() |
| `DRAFT` | `plan["policy"]["draft_mode"]` | Configures speculative decoding [c/resource_plan.py:633]() |
| `PIPE` | `sys.platform == 'win32'` | Enables Windows-specific I/O pipe [c/tests/test_env_defaults.py:47-51]() |

Sources: [c/resource_plan.py:586-639](), [c/tests/test_env_defaults.py:47-51]()

## Auto-Tune Knobs

The planner implements several "knobs" to handle platform-specific quirks:
*   **REPIN**: On Linux, suggests `COLI_REPIN=1` if the model is disk-bound to allow the kernel to cache experts in the page cache [c/resource_plan.py:637]().
*   **Windows Defaults**: On `win32`, the planner automatically sets `DIRECT=1`, `PIPE=1`, and `PILOT_REAL=1` to optimize for the Windows I/O stack [c/tests/test_env_defaults.py:47-51]().
*   **OMP Tuning**: Specifically on Windows, it sets `OMP_WAIT_POLICY=active` but avoids `OMP_PROC_BIND` to stay compatible with MinGW's `libgomp` [c/tests/test_env_defaults.py:52-53]().
*   **CUDA Auto-Enable**: On Windows, if `coli_cuda.dll` is present and a GPU is detected, CUDA is enabled by default for bare `coli chat` commands [c/tests/test_env_defaults.py:116-125]().

### Resource Allocation Data Flow
```mermaid
graph LR
    subgraph "Hardware Inputs"
        VRAM["Free VRAM"]
        RAM["Available RAM"]
        CPU["Physical Cores"]
        SSD["SSD Throughput"]
    end

    subgraph "resource_plan.py:build_plan"
        Logic["Allocation Logic"]
        Warn["Warning Generator"]
    end

    subgraph "Tiers"
        T1["VRAM Tier (Hot)"]
        T2["RAM Tier (Warm)"]
        T3["Disk Tier (Cold)"]
    end

    VRAM --> Logic
    RAM --> Logic
    CPU --> Logic
    SSD --> Logic
    
    Logic --> T1
    Logic --> T2
    Logic --> T3
    Logic --> Warn
```
Sources: [c/resource_plan.py:330-557](), [c/tests/test_resource_plan.py:140-160]()

---

# Page: Doctor Diagnostics (doctor.py)

# Doctor Diagnostics (doctor.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/doctor.py](c/doctor.py)
- [c/resource_plan.py](c/resource_plan.py)
- [c/tests/test_doctor.py](c/tests/test_doctor.py)
- [c/tests/test_doctor_engine_arch.py](c/tests/test_doctor_engine_arch.py)
- [c/tests/test_env_defaults.py](c/tests/test_env_defaults.py)
- [c/tests/test_makefile_cuda_scope.py](c/tests/test_makefile_cuda_scope.py)
- [c/tests/test_resource_plan.py](c/tests/test_resource_plan.py)
- [docs/benchmarks.md](docs/benchmarks.md)

</details>



The `doctor.py` module provides a comprehensive, read-only diagnostic suite for the `colibrì` installation. It validates model integrity, hardware availability, and binary compatibility without executing the full inference engine. It is designed to catch common configuration errors—such as corrupted `.safetensors` headers, missing CUDA runtimes, or inconsistent shard sequences—before a user attempts to launch a chat session.

## Overview and Purpose

The primary entry point is the `run_doctor` function, which aggregates multiple specialized checks into a unified report. The suite performs:
1.  **Environment Discovery**: Probes available RAM, GPUs, and disk space.
2.  **Model Validation**: Inspects `config.json`, `tokenizer.json`, and `.safetensors` shards.
3.  **Deep Container Inspection**: Validates byte-range offsets and tensor layouts within shards.
4.  **Resource Planning Simulation**: Integrates with `resource_plan.py` to verify if the requested memory budget is feasible for the detected hardware.
5.  **Binary Health**: Checks for engine executability and dynamic linkage (e.g., CUDA/HIP libraries).

### Data Flow Diagram
This diagram illustrates how `doctor.py` consumes system information and model metadata to produce a diagnostic report.

```mermaid
graph TD
    subgraph "System_Probes"
        P1["memory_available()"]
        P2["discover_gpus()"]
        P3["shutil.disk_usage()"]
    end

    subgraph "Model_Inspection"
        M1["_safetensors_header()"]
        M2["_shard_sequence_report()"]
        M3["deep_container_report()"]
    end

    subgraph "Resource_Planning"
        R1["analyze_model()"]
        R2["build_plan()"]
    end

    P1 & P2 & P3 --> R2
    M1 & M2 --> D["run_doctor()"]
    R1 --> R2
    R2 --> D
    M3 -.->|Optional_Deep_Scan| D
    
    D --> O1["JSON_Output"]
    D --> O2["Human-Readable_Terminal_Output"]
```
**Sources:** `[c/doctor.py:11-12]()`, `[c/doctor.py:71-87]()`, `[c/doctor.py:177-189]()`.

---

## Core Diagnostic Logic

### Safetensors Validation
The `_safetensors_header` function performs strict validation of the metadata block at the start of each shard. It enforces a maximum header size of 512 MiB (`SAFETENSORS_MAX_HEADER`) and ensures the JSON block is not truncated and contains valid offsets relative to the file size `[c/doctor.py:14-15]()`, `[c/doctor.py:47-68]()`.

The `_tensor_layout` helper further validates specific tensors:
*   **DType Verification**: Ensures types match supported formats (BF16, F16, F32, U8, I8) `[c/doctor.py:17-23]()`, `[c/doctor.py:74-78]()`.
*   **Byte-Span Check**: Validates that `data_offsets` do not exceed the payload size and that the span `(end - start)` matches the calculated size from the tensor's `shape` and `dtype` `[c/doctor.py:82-95]()`.

### Shard Sequencing
`_shard_sequence_report` detects the model's distribution scheme `[c/doctor.py:99-174]()`:
*   **HuggingFace Scheme**: Matches `model-NN-of-MM.safetensors`. It verifies all `MM` shards are present and contiguous `[c/doctor.py:103-144]()`.
*   **Converter Scheme**: Matches `out-NN.safetensors`. It checks for gaps or duplicates in the numbering `[c/doctor.py:145-173]()`.
*   **Mixed Detection**: If both schemes are present, the check fails to prevent loading inconsistent weight sets `[c/doctor.py:109-117]()`.

### Deep Container Report and Mirroring
When enabled, `deep_container_report` performs a full scan of every tensor in the model directory. It specifically checks for **Mirror Admission Logic**: if a mirror directory is provided (e.g., for dual-SSD setups), it ensures that the mirror contains exactly the same tensors with identical layouts as the primary directory `[c/doctor.py:177-224]()`.

### SSD Probe State
The doctor reflects the state of the `.coli_ssd` probe file, which is written by the C engine to cache storage throughput measurements. It uses `parse_ssd_cache` and `ssd_probe_state` from `resource_plan.py` to identify if a probe is "ok", "absent", "foreign" (different drive), or "legacy" (needs re-probing) `[c/resource_plan.py:146-173]()`, `[c/tests/test_resource_plan.py:157-175]()`.

**Sources:** `[c/doctor.py:47-68]()`, `[c/doctor.py:71-96]()`, `[c/doctor.py:99-174]()`, `[c/doctor.py:177-224]()`, `[c/resource_plan.py:146-173]()`.

---

## Integration with Resource Planner

`doctor.py` utilizes `resource_plan.py` to determine if the model can actually run on the current machine.

| Code Entity | Role in Diagnostics |
| :--- | :--- |
| `analyze_model` | Extracts dense vs. expert byte counts and layer topology `[c/resource_plan.py:37-76]()`. |
| `memory_available` | Cross-platform probe for reclaimable physical RAM `[c/resource_plan.py:79-143]()`. |
| `discover_gpus` | Detects NVIDIA/AMD hardware via `nvidia-smi` or `rocm-smi` `[c/resource_plan.py:189-191]()`. |
| `build_plan` | Generates the 3-tier (VRAM/RAM/Disk) allocation strategy `[c/resource_plan.py:270-394]()`. |

### Diagnostic vs. Runtime Planning
While the engine uses `resource_plan` to set environment variables (e.g., `COLI_RAM_GB`, `CUDA_EXPERT_GB`), `doctor.py` uses it to generate a `status` field:
*   **Pass**: The plan fits within detected hardware limits.
*   **Warn**: The plan requires disk-streaming (bottleneck) or uses more RAM than currently "free" (but less than total).
*   **Fail**: The model is larger than total system capacity (RAM + Disk + VRAM) or requested resources (like a specific GPU index) are missing `[c/tests/test_doctor.py:123-129]()`.

**Sources:** `[c/doctor.py:11-12]()`, `[c/tests/test_doctor.py:78-92]()`, `[c/tests/test_resource_plan.py:63-74]()`.

---

## Code Entity Map: Diagnostic Execution

This diagram maps the natural language requirements of the diagnostic suite to the specific Python functions and classes that implement them.

```mermaid
graph LR
    subgraph "CLI_Layer_(coli_doctor)"
        CLI["coli.py"] --> RD["run_doctor()"]
    end

    subgraph "Diagnostic_Suite_(doctor.py)"
        RD --> B1["_safetensors_header"]
        RD --> B2["_shard_sequence_report"]
        RD --> B3["deep_container_report"]
        RD --> B4["check_linkage"]
    end

    subgraph "Hardware_Analysis_(resource_plan.py)"
        RD --> H1["memory_available"]
        RD --> H2["discover_gpus"]
        RD --> H3["build_plan"]
    end

    subgraph "Validation_Logic"
        B1 --> V1["_json_object"]
        B3 --> V2["_tensor_layout"]
    end
```
**Sources:** `[c/doctor.py:38-44]()`, `[c/doctor.py:47-68]()`, `[c/doctor.py:71-96]()`, `[c/doctor.py:99-174]()`.

---

## Output Formats

### JSON Report
Used for machine-to-machine communication (e.g., by the Desktop App or Web Dashboard). It includes a `schema_version` and a list of `checks` with detailed metadata `[c/doctor.py:31-35]()`, `[c/tests/test_doctor.py:81-92]()`.

### Human-Readable Format
Generated by `format_doctor`, this provides a summary of the hardware plan and check results. It includes details such as the specific engine binary path being inspected (e.g., `colibri`, `inkling`, or `kimi_k3`) to ensure the diagnostic matches the model architecture `[c/doctor.py:270-322]()`, `[c/tests/test_doctor_engine_arch.py:52-62]()`.

```text
[pass] model.path      /models/glm-5.2
[pass] model.config    GLM-5.2-FP8 (78 layers, 256 experts)
[warn] storage.disk    SSD throughput may limit tokens/sec
...
result: ok
```

**Sources:** `[c/doctor.py:270-322]()`, `[c/tests/test_doctor.py:81-92]()`, `[c/tests/test_doctor_engine_arch.py:1-7]()`.

---

# Page: Quality Benchmarking and Testing

# Quality Benchmarking and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [c/tests/README_efficiency.md](c/tests/README_efficiency.md)
- [c/tests/test_efficiency_report.py](c/tests/test_efficiency_report.py)
- [c/tests/test_inefficiency.py](c/tests/test_inefficiency.py)
- [c/tests/test_inkling_prefix_serve.py](c/tests/test_inkling_prefix_serve.py)
- [c/tools/efficiency.py](c/tools/efficiency.py)
- [c/tools/oracle-requirements.txt](c/tools/oracle-requirements.txt)

</details>



This page provides an overview of the evaluation and testing infrastructure for the colibrì project. The system is designed to ensure that the 4-bit quantized streaming MoE engines (such as GLM-5.2) maintain high quality relative to published FP8/BF16 baselines while remaining performant and stable across different hardware configurations.

For detailed documentation on specific components, see:
- [Evaluation Harness and Benchmarks](#10.1)
- [Test Infrastructure](#10.2)

## Quality Assurance Overview

The colibrì quality stack bridges the gap between raw C implementation and high-level LLM performance metrics. It consists of three primary layers:
1.  **Unit and Regression Testing**: C-level kernels and Python-level API stability tests [c/tests/test_inefficiency.py:1-16]().
2.  **Teacher-Forcing Validation**: Comparing engine outputs against reference tensors (e.g., `ref.json`) or tiny random-init oracles [CONTRIBUTING.md:7-17]().
3.  **Benchmark Evaluation**: Measuring zero-shot accuracy on standard datasets (MMLU, HellaSwag, etc.) using log-likelihood scoring [c/tools/eval_glm.py:1-7]().

### From Code to Evaluation Space

The following diagram illustrates how internal C engine components are mapped to evaluation tasks and benchmark utilities.

**System to Code Mapping: Evaluation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        [HellaSwag/MMLU/ARC] --> |"JSONL Tasks"| D1["eval_glm.py"]
        [User Prompts] --> |"Chat/Serve"| D2["openai_server.py"]
    end

    subgraph "Code Entity Space"
        D1 --> |"run_score mode"| E1["colibri.c"]
        D2 --> |"Subprocess"| E1
        
        E1 --> |"Log-Likelihood"| K1["sample.h"]
        E1 --> |"Tokenization"| K2["tok.h"]
        E1 --> |"Weight Access"| K3["st.h"]
        
        K1 --> |"LogProb calculation"| E1
    end

    subgraph "Data & Tensors"
        K3 --> |"O_DIRECT Load"| T1["*.safetensors"]
        K2 --> |"Regex Split"| T2["tokenizer.json"]
    end
```
Sources: [c/tools/eval_glm.py:1-24](), [c/tests/test_inkling_prefix_serve.py:49-64](), [c/tests/test_inefficiency.py:29-36]()

## Evaluation Harness and Benchmarks (#10.1)

The evaluation harness, `eval_glm.py`, implements an EleutherAI-style log-likelihood evaluation. Instead of generating text (which is slow and non-deterministic), the engine calculates the log-probability of specific multiple-choice completions [c/tools/eval_glm.py:3-7]().

### Key Features
*   **Log-Likelihood Scoring**: Uses the engine's `run_score` mode to evaluate completion options in a single forward pass [c/tools/eval_glm.py:4-5]().
*   **Benchmark Support**: Evaluates common datasets including HellaSwag, ARC-Challenge, MMLU, Winogrande, PIQA, and OpenBookQA [c/tools/eval_glm.py:15-16]().
*   **Prefix Handling**: Automatically prepends GLM-specific control tokens like `[gMASK]<sop>` to maintain distribution alignment [c/tools/eval_glm.py:51-62]().
*   **Accuracy Reporting**: Generates both raw accuracy (`acc`) and length-normalized accuracy (`acc_norm`) per task [c/tools/eval_glm.py:83-98]().
*   **Expert Affinity**: Tools like `expert_atlas analyze.py` cluster topic-affinity to visualize MoE routing patterns.

For details, see [Evaluation Harness and Benchmarks](#10.1).

Sources: [c/tools/eval_glm.py:1-118]()

## Test Infrastructure (#10.2)

The test infrastructure ensures the reliability of the core C engine and its Python wrappers. It spans from SIMD kernel verification to end-to-end API testing and efficiency regression guards.

### Test Categories
| Category | Scope | Key Components |
| :--- | :--- | :--- |
| **Kernels** | Low-level math | `test_idot`, `test_i4_grouped`, `test_e8_kernel` [c/tests/test_inefficiency.py:85-86]() |
| **I/O** | Safetensors & NVMe | `test_st`, `test_st_mirror`, `test_st_pread` [c/tests/test_inefficiency.py:70-71]() |
| **Codec** | Entropy coding | `test_rans`, `fuzz_rans` [.github/workflows/ci.yml:25-27]() |
| **API** | Server stability | `test_openai_server`, `test_anthropic_messages` |
| **Logic** | Decoding & Planning | `test_grammar`, `test_resource_plan`, `test_inkling_prefix_serve` [c/tests/test_inkling_prefix_serve.py:1-7]() |
| **Efficiency** | Performance Regression | `test_inefficiency.py`, `test_efficiency_report.py` [c/tests/test_inefficiency.py:1-16]() |

### Infrastructure Orchestration
The CI pipeline executes tests across Linux, macOS, and Windows (via MSYS2/UCRT64) [.github/workflows/ci.yml:58-74](). The `test_inefficiency.py` suite specifically gates CI by asserting throughput floors and ensuring a fully-resident tiny model is not I/O bound [c/tests/test_inefficiency.py:117-130]().

**System to Code Mapping: Testing Architecture**
```mermaid
graph LR
    subgraph "Orchestration"
        CI[".github/workflows/ci.yml"] --> |"make test-c"| TC["C Binaries"]
        CI --> |"pytest / unittest"| TP["Python Tests"]
    end

    subgraph "C Engine Tests"
        TC --> |"Kernel Validation"| Q["quant.h"]
        TC --> |"I/O Validation"| ST["st.h"]
        TC --> |"Token Validation"| TK["tok.h"]
    end

    subgraph "Regression & Efficiency"
        TP --> |"Telemetry Parse"| EFF["tools/efficiency.py"]
        EFF --> |"Assert Floors"| TIE["test_inefficiency.py"]
        TP --> |"Optimization Dossier"| TER["test_efficiency_report.py"]
    end
```
Sources: [.github/workflows/ci.yml:9-19](), [c/tests/test_inefficiency.py:17-36](), [c/tools/efficiency.py:1-21]()

For details, see [Test Infrastructure](#10.2).

## Hardware and Efficiency Dossier

Performance is monitored through a specialized "dossier" system (`test_efficiency_report.py`). Unlike pass/fail tests, this tool generates an exhaustive optimization report answering:
*   **Provenance**: What is running, on what hardware, with what effective config [c/tests/test_efficiency_report.py:114-129]().
*   **Throughput**: Measured `tok/s` and forward latency percentiles (p50/p90/p99) [c/tests/test_efficiency_report.py:131-148]().
*   **Bottlenecks**: Breakdown of time spent in expert-I/O, matmul, attention, and LM-head [c/tests/test_efficiency_report.py:150-165]().
*   **Verdicts**: Automated flagging of inefficiencies like low cache hit rates or high tail ratios [c/tests/test_efficiency_report.py:37-43]().

Sources: [c/tests/test_efficiency_report.py:1-26](), [c/tests/README_efficiency.md:7-11]()

---

# Page: Evaluation Harness and Benchmarks

# Evaluation Harness and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/json.h](c/json.h)
- [c/scripts/run.sh](c/scripts/run.sh)
- [c/scripts/supervisor.sh](c/scripts/supervisor.sh)
- [c/tools/analyze_split_entropy.py](c/tools/analyze_split_entropy.py)
- [c/tools/benchmark_continuous_batch.py](c/tools/benchmark_continuous_batch.py)
- [c/tools/benchmark_kv_prefix.py](c/tools/benchmark_kv_prefix.py)
- [c/tools/benchmark_serving_interference.py](c/tools/benchmark_serving_interference.py)
- [c/tools/benchmark_split_entropy.cu](c/tools/benchmark_split_entropy.cu)
- [c/tools/benchmark_split_matvec.cu](c/tools/benchmark_split_matvec.cu)
- [c/tools/disaggregation_break_even.py](c/tools/disaggregation_break_even.py)
- [c/tools/download_glm52.py](c/tools/download_glm52.py)
- [c/tools/eval_glm.py](c/tools/eval_glm.py)
- [c/tools/expert_atlas/README.md](c/tools/expert_atlas/README.md)
- [c/tools/expert_atlas/analyze.py](c/tools/expert_atlas/analyze.py)
- [c/tools/expert_atlas/probes.json](c/tools/expert_atlas/probes.json)
- [c/tools/expert_atlas/sweep.sh](c/tools/expert_atlas/sweep.sh)
- [c/tools/expert_atlas/validate.py](c/tools/expert_atlas/validate.py)
- [c/tools/fetch_benchmarks.py](c/tools/fetch_benchmarks.py)
- [c/tools/route_coupling_report.py](c/tools/route_coupling_report.py)
- [c/tools/route_pairs.py](c/tools/route_pairs.py)
- [docs/experiments/glm52-4xa6000-2026-08-02.md](docs/experiments/glm52-4xa6000-2026-08-02.md)
- [docs/experiments/glm52-continuous-batching-2026-07-31.md](docs/experiments/glm52-continuous-batching-2026-07-31.md)
- [docs/experiments/glm52-split-entropy-2026-07-31.md](docs/experiments/glm52-split-entropy-2026-07-31.md)

</details>



The Evaluation Harness provides a framework for validating the quality of the **colibrì** inference engine against standard LLM benchmarks (MMLU, HellaSwag, ARC). It utilizes an EleutherAI-style log-likelihood evaluation method, allowing for deterministic quality assessment of quantized models without the overhead of full text generation.

## Overview and Purpose

The harness evaluates models by calculating the log-likelihood of multiple-choice completions. For each question, the engine performs a single forward pass over the context and candidate completions to determine which choice the model finds most probable [c/tools/eval_glm.py:4-7](). This approach is particularly effective for verifying that the **int4** quantization and streaming MoE architecture have not degraded model reasoning capabilities compared to published FP8 baselines [c/tools/eval_glm.py:6-7]().

### Data Flow and Execution
The evaluation pipeline consists of three distinct phases:
1.  **Fetching**: `fetch_benchmarks.py` downloads datasets from HuggingFace and converts them to a unified JSONL format [c/tools/fetch_benchmarks.py:1-4]().
2.  **Request Building**: `eval_glm.py` tokenizes contexts and choices, generating a request file for the C engine [c/tools/eval_glm.py:64-81]().
3.  **Scoring**: The `colibri` binary runs in a specialized mode (triggered by the presence of the `SCORE` environment variable), consuming the request file and outputting log-probabilities [c/tools/eval_glm.py:141-144]().

### Evaluation Process Diagram

"Evaluation Harness Data Flow"
```mermaid
graph TD
    subgraph "Python Space (eval_glm.py)"
        [A.JSONL] -- "load_docs()" --> [B.Docs]
        [B.Docs] -- "build_requests()" --> [C.Requests]
        [C.Requests] -- "Tokenizer (tk.encode)" --> [D.RequestFile]
    end

    subgraph "C Engine (colibri.c / glm)"
        [D.RequestFile] -- "run_score() / score_loop" --> [E.ForwardPass]
        [E.ForwardPass] -- "matmul" --> [F.LogProbOutput]
    end

    subgraph "Analysis"
        [F.LogProbOutput] -- "score_accuracy()" --> [G.Report]
        [G.Report] -- "Acc/Acc_Norm" --> [H.FinalScores]
    end
```
Sources: [c/tools/eval_glm.py:41-103](), [c/tools/fetch_benchmarks.py:31-39]()

## Dataset Management

### fetch_benchmarks.py
This utility downloads standard benchmarks and maps them to the internal JSONL format `{"ctx": "...", "choices": ["..."], "gold": 0}` [c/tools/fetch_benchmarks.py:13-29](). It includes a `load_retry` mechanism with exponential backoff to handle transient HuggingFace Hub 5xx errors [c/tools/fetch_benchmarks.py:41-58]().

Supported tasks include:
*   **HellaSwag**: Commonsense reasoning [c/tools/fetch_benchmarks.py:32]().
*   **MMLU**: Massive Multitask Language Understanding [c/tools/fetch_benchmarks.py:35]().
*   **ARC (Easy/Challenge)**: Science questions [c/tools/fetch_benchmarks.py:33-34]().
*   **Winogrande, PIQA, OpenBookQA**: Various reasoning and knowledge tasks [c/tools/fetch_benchmarks.py:36-38]().

### Smoke Test Mode
A built-in `SMOKE` task provides a minimal, offline dataset (e.g., "The capital of France is...") for testing the plumbing of the harness without requiring external downloads [c/tools/eval_glm.py:28-32]().

Sources: [c/tools/fetch_benchmarks.py:13-39](), [c/tools/eval_glm.py:28-32]()

## Log-Likelihood Scoring (run_score)

The core of the evaluation is the scoring mode. Unlike the chat mode, which generates new tokens, the scoring pass takes a sequence of tokens and a "split point" (context length).

1.  **Input**: A request line containing `cl` (context length), `len` (total length), and the token IDs [c/tools/eval_glm.py:78]().
2.  **Prefixing**: GLM-5.2 requires specific prefixing (`[gMASK]<sop>`) at the start of every sequence to avoid out-of-distribution performance degradation [c/tools/eval_glm.py:51-62]().
3.  **Execution**: The engine processes the full sequence. It calculates the sum of log-probabilities for all tokens occurring *after* the context split point.
4.  **Output**: A float representing the total log-likelihood of the completion given the context [c/tools/eval_glm.py:133-137]().

### Accuracy Metrics
The harness reports two primary metrics:
*   **acc**: Percentage of questions where the highest log-likelihood choice was the "gold" choice [c/tools/eval_glm.py:88-93]().
*   **acc_norm**: Log-likelihood normalized by the number of characters in the choice string, compensating for the bias of models toward shorter completions [c/tools/eval_glm.py:91-94]().

Sources: [c/tools/eval_glm.py:51-94](), [c/tools/eval_glm.py:133-137]()

## Expert Atlas and Topic Affinity

The Evaluation Harness is extended by the **Expert Atlas** tools, which analyze MoE routing behavior across different topics.

### analyze.py and Topic Clustering
The `analyze.py` script processes routing traces from specialized probe runs [c/tools/expert_atlas/README.md:9-10](). It uses a **replication gate** to ensure that an expert's affinity for a topic is a property of the category itself, not a fluke of a single prompt's wording [c/tools/expert_atlas/analyze.py:10-17]().

Key functions:
*   **Base-rate correction**: Renormalizes raw counts into a topic distribution per expert [c/tools/expert_atlas/README.md:42-43]().
*   **Specialization (spec)**: Calculated as `1 - H(p(c|e)) / log C`, where `H` is entropy. A value of 1.0 indicates an expert fires for exactly one topic [c/tools/expert_atlas/README.md:44]().
*   **Replication Gate**: Experts are only classified as specialists if they fire in at least `MIN_RUNS` (default 2/3) of a category's independent prompts [c/tools/expert_atlas/analyze.py:29-30]().

### Interference and Throughput Benchmarks
Additional tools measure system-level behavior under load:
*   **benchmark_serving_interference.py**: Measures decode stalls caused by serial prefill in the mux scheduler [c/tools/benchmark_serving_interference.py:2-3]().
*   **benchmark_continuous_batch.py**: Measures pure mux decode throughput as the number of active slots grows [c/tools/benchmark_continuous_batch.py:2-3]().
*   **benchmark_kv_prefix.py**: Measures cross-slot KV prefix adoption through the mux protocol [c/tools/benchmark_kv_prefix.py:2-3]().

"Natural Language to Expert Affinity Mapping"
```mermaid
graph TD
    subgraph "Natural Language (Probes)"
        [P1."Write a Python script"] -- "Category: Code" --> [E1.run_counts]
        [P2."Explain Quantum Physics"] -- "Category: Science" --> [E1.run_counts]
    end

    subgraph "Code Entity Space (analyze.py)"
        [E1.run_counts] -- "mean_share[c]" --> [E2.TopicDistribution]
        [E2.TopicDistribution] -- "replication_gate" --> [E3.CandidateSpecialist]
        [E3.CandidateSpecialist] -- "atlas.append()" --> [E4.ExpertsJSON]
    end

    subgraph "Inference Optimization"
        [E4.ExpertsJSON] -- "web/experts.json" --> [F1.WebDashboard]
        [E4.ExpertsJSON] -- "route_coupling_report.py" --> [F2.CouplingTable]
        [F2.CouplingTable] -- "route_pairs.py" --> [F3.ColiPairs]
    end
```
Sources: [c/tools/expert_atlas/analyze.py:36-91](), [c/tools/expert_atlas/README.md:37-51](), [c/tools/benchmark_serving_interference.py:2-3]()

## Performance Guidance and Hardware Benchmarking

The documentation and tools provide guidance for optimizing the engine during evaluation and inference.

*   **iobench**: Measures true NVMe throughput using `O_DIRECT` to bypass page cache [docs/experiments/glm52-4xa6000-2026-08-02.md:38-46]().
*   **Expert Pinning**: The engine uses `.coli_usage` state to persist hot experts across restarts. Benchmarking requires a strict **snapshot/restore protocol** to ensure reproducibility [docs/experiments/glm52-4xa6000-2026-08-02.md:58-67]().
*   **Bottleneck Analysis**: Tuning reveals that serialisation latency (78 sequential layers, CPU↔GPU round trips) is often the primary limiter, rather than raw bandwidth [docs/experiments/glm52-4xa6000-2026-08-02.md:126-128]().
*   **Split Entropy**: `analyze_split_entropy.py` measures whether packed INT4 experts can be split losslessly across VRAM and RAM using a global codebook [c/tools/analyze_split_entropy.py:2-7]().

Sources: [docs/experiments/glm52-4xa6000-2026-08-02.md:38-128](), [c/tools/analyze_split_entropy.py:2-7]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GPU_BACKENDS.md](GPU_BACKENDS.md)
- [Makefile](Makefile)
- [c/rans.h](c/rans.h)
- [c/tests/README_efficiency.md](c/tests/README_efficiency.md)
- [c/tests/bench_tensor_core.cu](c/tests/bench_tensor_core.cu)
- [c/tests/fuzz_rans.c](c/tests/fuzz_rans.c)
- [c/tests/test_benchmark_cuda_fixture.py](c/tests/test_benchmark_cuda_fixture.py)
- [c/tests/test_efficiency_report.py](c/tests/test_efficiency_report.py)
- [c/tests/test_inefficiency.py](c/tests/test_inefficiency.py)
- [c/tests/test_inkling_prefix_serve.py](c/tests/test_inkling_prefix_serve.py)
- [c/tests/test_pipe_cuda.cu](c/tests/test_pipe_cuda.cu)
- [c/tests/test_rans.c](c/tests/test_rans.c)
- [c/tests/test_rans_repack.py](c/tests/test_rans_repack.py)
- [c/tests/test_tok.c](c/tests/test_tok.c)
- [c/tests/test_v4_cli.py](c/tests/test_v4_cli.py)
- [c/tests/test_v4_ownership.c](c/tests/test_v4_ownership.c)
- [c/tok_unicode.h](c/tok_unicode.h)
- [c/tools/benchmark_cuda_fixture.py](c/tools/benchmark_cuda_fixture.py)
- [c/tools/clean.py](c/tools/clean.py)
- [c/tools/diag_harness.py](c/tools/diag_harness.py)
- [c/tools/efficiency.py](c/tools/efficiency.py)
- [c/tools/oracle-requirements.txt](c/tools/oracle-requirements.txt)
- [c/tools/rans_ctypes.c](c/tools/rans_ctypes.c)
- [c/tools/run_tests.py](c/tools/run_tests.py)

</details>



The Colibri test infrastructure provides a multi-layered validation suite spanning low-level C kernels, I/O performance, entropy codecs, and high-level Python API behavior. It is designed to ensure mathematical correctness (the "Oracle" property), efficiency (preventing performance regressions), and platform portability across Linux, macOS, and Windows.

## Orchestration and Core Runners

The primary entry point for C-side testing is `run_tests.py`, which acts as a cross-platform orchestrator for compiled test binaries.

### run_tests.py
This script executes positional arguments as subprocesses and exits with a non-zero code if any binary fails [c/tools/run_tests.py:1-10](). It is used by `make test-c` to provide a consistent test experience across `cmd.exe`, PowerShell, and POSIX shells without requiring complex shell scripting [c/tools/run_tests.py:4-7]().

### Local Checks (`make check`)
The `make check` target performs a lightweight validation intended for local development. It builds a portable CPU engine, runs C unit tests, and executes Python standard-library tests without requiring GPU hardware or large model downloads [CONTRIBUTING.md:18-28]().

**Sources:** [c/tools/run_tests.py:1-21](), [CONTRIBUTING.md:1-38](), [Makefile:1-10]()

## Key Test Categories

### Kernel and Quantization Validation
Low-level mathematical kernels are tested via dedicated C binaries and specialized fixtures:
*   **`test_idot`**: Validates integer dot-product kernels (AVX2, AVX-512, NEON) for accuracy against reference float32 implementations [c/tests/test_idot.c:1-20]().
*   **`test_i4_grouped`**: Tests group-scaled INT4 dequantization logic.
*   **`test_e8_kernel`**: Validates the E8 lattice quantization and Fast Walsh-Hadamard Transform (FWHT) paths used in IQ3 formats.
*   **`test_i4_acc512`**: Validates 512-bit SIMD accumulation for 4-bit weights [c/.gitignore:85]().

### I/O and Safetensors
*   **`test_st` / `test_st_mirror`**: Validates the `st.h` header's ability to index safetensors, handle multi-drive mirroring, and perform O_DIRECT reads [c/tools/clean.py:15-21]().
*   **`test_st_pread`**: Targets the `compat_pread` implementation on Windows (via `OVERLAPPED`) and Linux to ensure thread-safe concurrent reads.
*   **`test_uring`**: Validates the `io_uring` async I/O backend on Linux [c/.gitignore:87]().

### Entropy Codec (`rANS`)
The `int4-rans256-g0` codec is verified through a dedicated suite:
*   **`test_rans.c`**: The C-side oracle for the rANS codec [c/tests/test_rans.c:1-10]().
*   **`fuzz_rans.c`**: Performs fuzz testing on the rANS decoder to ensure robustness against malformed entropy streams [c/tests/fuzz_rans.c:1-5]().
*   **`test_rans_repack.py`**: End-to-end lossless round trip validation. It ensures that `repack_rans.py` and the C-bridge `rans_ctypes.c` produce byte-identical results [c/tests/test_rans_repack.py:1-15]().

### Efficiency and Regression (`test_inefficiency.py`)
This suite gates CI by running against a bundled `glm_tiny` model (~0.6 MB). It asserts that the engine meets specific performance and behavioral floors [c/tests/test_inefficiency.py:1-16]().

| Signal Under Test | Inefficiency Caught |
| :--- | :--- |
| `tok/s floor` | Throughput regressions from broken builds or bad configs [c/tests/test_inefficiency.py:9](). |
| `profile phases sum` | Telemetry accounting bugs (e.g., "other" phase ballooning) [c/tests/test_inefficiency.py:10](). |
| `disk-wait share` | Ensures resident models are not I/O-bound [c/tests/test_inefficiency.py:11](). |
| `CPU determinism` | Greedy decode reproducibility [c/tests/test_inefficiency.py:12](). |
| `CUDA TF-match` | Kernel bug guard; ensures CPU and CUDA outputs match for identical weights [c/tests/test_inefficiency.py:15](). |

**Sources:** [c/tests/test_inefficiency.py:1-16](), [c/tests/README_efficiency.md:63-73](), [c/tools/efficiency.py:1-21]()

## API and Integration Testing

### OpenAI and Anthropic API
*   **`test_openai_server.py`**: Validates the `openai_server.py` middleware, including the `GenerationScheduler` and stream splitting [c/tests/test_v4_cli.py:94-112]().
*   **`test_anthropic_messages`**: Validates the translation layer for Anthropic-style message formats.

### V4 and Inkling Engines
*   **`test_v4_cli.py`**: Tests architecture detection, environment forwarding, and multi-turn templates for the DeepSeek-V4 engine [c/tests/test_v4_cli.py:24-60]().
*   **`test_inkling_prefix_serve.py`**: A critical end-to-end proof that KV prefix reuse does not alter token output compared to a cold engine [c/tests/test_inkling_prefix_serve.py:1-14]().

## CUDA Fixture and Diagnostic System

The system uses `diag_harness.py` (referenced as `benchmark_cuda_fixture.py` in the tools directory) to perform reproducible A/B benchmarks between CPU and CUDA paths [c/tools/benchmark_cuda_fixture.py:1-8]().

### Data Flow: Engine Output to Metrics
The following diagram shows how raw engine telemetry is captured and transformed into structured data for testing and reporting.

**Title: Telemetry Extraction Pipeline**
```mermaid
graph TD
    subgraph "Inference_Engine"
        [Engine_Binary] -- "STDOUT" --> [Telemetry_Stream]
        [Engine_Binary] -- "STDERR" --> [Diagnostic_Stream]
    end

    subgraph "tools/efficiency.py"
        [Telemetry_Stream] --> [parse_run]
        [Diagnostic_Stream] --> [parse_run]
        [parse_run] --> [SPEED_RE]
        [parse_run] --> [PROFILE_RE]
        [parse_run] --> [TF_MATCH_RE]
    end

    subgraph "Test_Suites"
        [SPEED_RE] --> [test_inefficiency.py]
        [PROFILE_RE] --> [test_efficiency_report.py]
        [TF_MATCH_RE] --> [TF_Agreement_Check]
    end
```
**Sources:** [c/tools/efficiency.py:1-21](), [c/tools/benchmark_cuda_fixture.py:12-25]()

### Diagnostic Fixture Mapping
The `benchmark_cuda_fixture.py` maps engine-emitted strings to specific keys used by the test infrastructure.

**Title: Entity Mapping: Engine Output to Code Keys**
```mermaid
graph LR
    subgraph "Engine_Output_Strings"
        S1["'REPLAY decode: ... | 12.34 tok/s'"]
        S2["'expert-disk 1.25s'"]
        S3["'P0-EXEC: routed CPU 1.200s'"]
    end

    subgraph "Parser_Logic"
        P_OUT["parse_output()"]
        P_P0["parse_p0()"]
    end

    subgraph "Python_Code_Entities"
        K1["'median_tok_s'"]
        K2["'PROFILE_KEYS'"]
        K3["'P0_KEYS'"]
    end

    S1 --> P_OUT
    S2 --> P_OUT
    S3 --> P_P0
    
    P_OUT --> K1
    P_OUT --> K2
    P_P0 --> K3
```
**Sources:** [c/tools/benchmark_cuda_fixture.py:12-25](), [c/tests/test_benchmark_cuda_fixture.py:6-25]()

## Resource Planning and Grammar
*   **`test_resource_plan` / `test_env_defaults`**: Validates the `resource_plan.py` logic for tier allocation (VRAM/RAM/Disk) and environment variable translation.
*   **`test_grammar` / `test_schema_gbnf`**: Validates GBNF-constrained decoding and JSON schema to GBNF compilation [c/tok_unicode.h:1-5]().

## Utility and Cleanup

The `clean.py` script ensures a fresh state by removing build artifacts and test binaries. It is shell-agnostic, using `glob` and `shutil` to handle deletions on both Windows and POSIX systems [c/tools/clean.py:1-10](). It specifically targets test executables matching `tests/test_*` while preserving source files [c/tools/clean.py:30-31]().

**Sources:** [c/tools/clean.py:1-42](), [c/.gitignore:12-39]()

---

# Page: Tokenizer and Text Processing

# Tokenizer and Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/Makefile.deepseek-v4](c/Makefile.deepseek-v4)
- [c/deepseek_v4.c](c/deepseek_v4.c)
- [c/deepseek_v4.h](c/deepseek_v4.h)
- [c/deepseek_v4_dspark.inc](c/deepseek_v4_dspark.inc)
- [c/deepseek_v4_internal.h](c/deepseek_v4_internal.h)
- [c/tests/test_benchmark_cuda_fixture.py](c/tests/test_benchmark_cuda_fixture.py)
- [c/tests/test_deepseek_v4.c](c/tests/test_deepseek_v4.c)
- [c/tests/test_tok.c](c/tests/test_tok.c)
- [c/tok.h](c/tok.h)
- [c/tok_unicode.h](c/tok_unicode.h)
- [c/tools/benchmark_cuda_fixture.py](c/tools/benchmark_cuda_fixture.py)

</details>



The `colibri` engine utilizes a high-performance, C-native tokenizer architecture designed to handle large-scale vocabularies (up to 320k tokens) and complex multi-language pre-tokenization rules. This subsystem bridges the gap between raw natural language and the integer sequences required by the inference engines.

## Tokenizer Architecture

The core tokenizer implementation is contained in `tok.h`, providing a faithful replica of the GPT-2/GPT-4 style byte-level Byte Pair Encoding (BPE) [c/tok.h:1-11](). It supports various pre-tokenization regex families, including the `cl100k` pattern used by GLM-5.2 and the `o200k` pattern used by Inkling and Kimi K3 [c/tok.h:58-60]().

### Core Data Structures
The system uses a custom hash map for vocabulary and merge lookups to ensure $O(1)$ performance during the encoding process.

| Structure | Role |
| :--- | :--- |
| `Tok` | Main state container, holds `vocab`, `merges`, `id2str`, and configuration flags [c/tok.h:45-64](). |
| `hmap` | Binary key hash map for string-to-ID mapping [c/tok.h:29-42](). |
| `Special` | Container for atomic "added tokens" like `<|user|>` or `<|assistant|>` [c/tok.h:44](). |

### Entity Mapping: Natural Language to Code
The following diagram illustrates how natural language input is transformed into code entities within the engine.

**Text to Token ID Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw UTF-8 String"]
    end

    subgraph "Code Entity Space (tok.h)"
        Regex["Pre-tokenizer Regex (cl100k/o200k)"]
        Bytemap["tk_build_bytemap()"]
        BPE["tok_encode()"]
        Vocab["hmap vocab"]
    end

    Input --> Regex
    Regex --> Bytemap
    Bytemap --> BPE
    BPE --> Vocab
    Vocab --> Output["int* out_ids"]
```
**Sources:** [c/tok.h:9-64](), [c/tok.h:83-97]()

## Pre-tokenization and Unicode Support

The tokenizer handles complex Unicode property matching (e.g., `\p{L}`, `\p{N}`) via static lookup tables generated by `gen_unicode.py`. This allows the C engine to execute Python-style regex splitting without a heavy regex engine dependency.

*   **tok_unicode.h**: Provides binary search lookups for standard Unicode categories like `uni_L` (Letters) [c/tok_unicode.h:1-6]().
*   **tok_unicode_o200k.h**: Contains specialized range tables for the `o200k` family, including uppercase/titlecase and caseless letters [c/tok.h:25]().
*   **Kimi K3 Extensions**: Includes specific rules for Han script (`\p{Han}`) runs and modified punctuation handling to support the Kimi K3 engine [c/tok.h:59-60]().

## DeepSeek-V4 and Engine Integration

The tokenizer is designed to be loaded directly from a standard `tokenizer.json` file using `tok_load` [c/tok.h:135-154](). It is used across all model variants, including the experimental DeepSeek-V4 engine:

1.  **GLM-5.2**: Uses standard `cl100k` regex and requires specific prefix tokens for correct distribution scoring.
2.  **Kimi K3**: Utilizes a `Rank-BPE` variant which skips the merges list and performs encoding based on the lowest vocabulary ID of concatenated pairs [c/tok.h:61-63]().
3.  **DeepSeek-V4**: The engine includes specialized prompt building via `coli_v4_prompt_build` supporting `CHAT`, `THINKING`, and `RAW` modes [c/deepseek_v4.h:62-70]().

**Tokenizer Processing Pipeline**
```mermaid
graph LR
    subgraph "Input Handling"
        Load["tok_load()"]
        JSON["tokenizer.json"]
    end

    subgraph "Processing"
        U8["u8_next()"]
        Map["tk_fnv() Hash"]
        Merge["BPE Merge Loop"]
    end

    subgraph "Output"
        IDs["tok_encode() IDs"]
        Text["tok_decode() String"]
    end

    JSON --> Load
    Load --> U8
    U8 --> Map
    Map --> Merge
    Merge --> IDs
    IDs --> Text
```
**Sources:** [c/tok.h:30-42](), [c/tok.h:67-80](), [c/tok.h:135-138]()

## Child Pages

For detailed technical specifications and implementation details, refer to the following sub-sections:

### [BPE Tokenizer (tok.h and tok_unicode.h)](#11.1)
Covers the byte-level BPE tokenizer implementation, including GPT-2-style pre-tokenization, 320k merge vocabulary management, and the `tok_load`/`tok_encode`/`tok_decode` API. Details the differences between `cl100k` and `o200k` vocabularies and the `Rank-BPE` variant used in Kimi K3.

### [Grammar-Constrained Decoding](#11.2)
Documents the `grammar.h` interpreter for GBNF (Guided Backus-Naur Form) and the `schema_gbnf.h` compiler. Explains how the engine filters next-token probabilities to enforce JSON schemas or other structured formats during generation.

---
**Sources:**
- [c/tok.h:1-64]()
- [c/tok.h:135-154]()
- [c/tok_unicode.h:1-10]()
- [c/deepseek_v4.h:62-70]()
- [c/tests/test_tok.c:1-11]()

---

# Page: BPE Tokenizer (tok.h and tok_unicode.h)

# BPE Tokenizer (tok.h and tok_unicode.h)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/Makefile.deepseek-v4](c/Makefile.deepseek-v4)
- [c/deepseek_v4.c](c/deepseek_v4.c)
- [c/deepseek_v4.h](c/deepseek_v4.h)
- [c/deepseek_v4_dspark.inc](c/deepseek_v4_dspark.inc)
- [c/deepseek_v4_internal.h](c/deepseek_v4_internal.h)
- [c/tests/test_benchmark_cuda_fixture.py](c/tests/test_benchmark_cuda_fixture.py)
- [c/tests/test_deepseek_v4.c](c/tests/test_deepseek_v4.c)
- [c/tests/test_tok.c](c/tests/test_tok.c)
- [c/tests/test_tok_kimi.c](c/tests/test_tok_kimi.c)
- [c/tests/test_tok_kimi_tiny.c](c/tests/test_tok_kimi_tiny.c)
- [c/tests/test_tok_o200k.c](c/tests/test_tok_o200k.c)
- [c/tests/tok_kimi_tiny.json](c/tests/tok_kimi_tiny.json)
- [c/tests/tok_o200k_cases.txt](c/tests/tok_o200k_cases.txt)
- [c/tests/tok_o200k_tiny.json](c/tests/tok_o200k_tiny.json)
- [c/tok.h](c/tok.h)
- [c/tok_unicode.h](c/tok_unicode.h)
- [c/tools/benchmark_cuda_fixture.py](c/tools/benchmark_cuda_fixture.py)

</details>



The `colibrì` tokenizer is a pure C implementation of a byte-level Byte Pair Encoding (BPE) tokenizer, specifically designed to be a faithful replica of the GLM-5.2 tokenizer (which uses the `cl100k_base` regex pattern from Tiktoken) and the newer `o200k` family used by models like Kimi K3. It supports up to 320,000 merge vocabulary entries, handles special tokens as atomic units, and implements complex Unicode-aware regex pre-tokenization.

## Overview and API

The tokenizer is implemented as a header-only library in `tok.h` [c/tok.h:1-12](), supported by Unicode property tables in `tok_unicode.h` and `tok_unicode_o200k.h`. It follows the `GPT-2` style of mapping raw bytes to a subset of Unicode codepoints to avoid issues with control characters during the BPE merge process [c/tok.h:82-97]().

### Key Data Structures

The core state is maintained in the `Tok` struct:

| Field | Type | Description |
| :--- | :--- | :--- |
| `vocab` | `hmap` | Hash map for byte-level string to ID lookups [c/tok.h:46](). |
| `merges` | `hmap` | Hash map for BPE merge ranks, keyed by `"left\0right"` [c/tok.h:47](). |
| `id2str` | `char**` | Inverse mapping from ID to string [c/tok.h:48](). |
| `id_special`| `int*` | 1 = control token (e.g., `<|user|>`), 0 = literal text (e.g., `<think>`) [c/tok.h:49-53](). |
| `sp` | `Special*` | Array of added tokens (special or literal), sorted by length [c/tok.h:54](). |
| `o200k` | `int` | Flag for `o200k` regex family (used by Inkling/Kimi) [c/tok.h:58](). |
| `kimi` | `int` | Flag for Kimi (K3) family: o200k rules + leading `\p{Han}` run rule [c/tok.h:59-60](). |
| `rankbpe` | `int` | Flag for Rank-BPE variant (merging by lowest vocab ID) [c/tok.h:61-63](). |

### Primary API Functions

*   `tok_load(Tok *T, const char *path)`: Parses `tokenizer.json` using `json.h` and initializes the maps [c/tok.h:135-158]().
*   `tok_encode(Tok *T, const char *text, int len, int *out_ids, int max)`: Converts text to token IDs [c/tok.h:9]().
*   `tok_decode(Tok *T, int *ids, int n, char *out_buf, int max)`: Converts IDs back to UTF-8 text [c/tok.h:10]().
*   `tok_free(Tok *T)`: Releases all allocated memory, including hash maps and JSON roots [c/tok.h:123-133]().

**Sources:** [c/tok.h:27-64](), [c/tok.h:123-158]()

---

## Tokenization Pipeline

The `tok_encode` process follows a multi-stage pipeline to ensure compatibility with HuggingFace `tokenizers` and Tiktoken.

### 1. Special Token Handling
The tokenizer first scans for "added tokens". These are matched greedily using a length-descending sorted list (`sp`) to ensure the longest possible special token is identified first [c/tok.h:54](), [c/tok.h:111]().

### 2. Regex Pre-tokenization
Text segments are split using regex logic. The engine supports three families:
*   **cl100k**: Standard GPT-4/GLM-5.2 pattern using `is_L`, `is_N`, and `is_S` [c/tok_unicode.h:53-55]().
*   **o200k**: Enhanced pattern for Inkling, using `uni_U` (Uppercase/Titlecase) and `uni_X` (Caseless/Letters/Marks) [c/tok_unicode_o200k.h:1-6]().
*   **kimi**: A variant of o200k with a leading `\p{Han}` (Chinese character) run rule. Han characters are excluded from the standard letter classes, and the punctuation rule excludes the trailing `/` found in o200k [c/tok.h:59-60]().

### 3. Byte-Level Mapping
Each byte in a segment is mapped to a printable Unicode character via `tk_build_bytemap`. This prevents the BPE merger from breaking on null bytes or control characters by shifting them into the `U+0100`+ range [c/tok.h:83-97]().

### 4. BPE Merging (Standard vs Rank-BPE)
*   **Standard BPE**: Iteratively merges the adjacent pair with the lowest rank in the `merges` table [c/tok.h:47]().
*   **Rank-BPE**: Used by Kimi K3; merges the adjacent pair whose concatenation results in the lowest vocabulary ID, exactly matching Tiktoken's `byte_pair_encode` behavior [c/tok.h:61-63]().

### Data Flow: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["'Hello 123'"]
    end

    subgraph "Code Entity Space (tok.h)"
        MatchSP["tok_encode() finds T->sp"]
        Split["pretok_chunk_cl100k() or pretok_chunk_o2fam()"]
        ByteMap["tk_build_bytemap()"]
        BPE["bpe_piece() or Rank-BPE logic"]
        HMap["hm_get(T->merges) or hm_get(T->vocab)"]
    end

    Input --> MatchSP
    MatchSP --> Split
    Split --> ByteMap
    ByteMap --> BPE
    BPE --> HMap
    HMap -- "lowest rank/ID" --> BPE
    BPE --> Output["int* out_ids"]
```

**Sources:** [c/tok.h:83-97](), [c/tok.h:135-158](), [c/tok.h:58-64]()

---

## Unicode Support

### Code Generation (`gen_unicode.py`)
This script uses Python's `unicodedata` to identify characters for categories `L` (Letters), `N` (Numbers), and `White_Space`. It compresses these into sorted arrays of inclusive ranges `[lo, hi]` for binary search in C.

### Unicode Headers
*   `tok_unicode.h`: Contains `uni_L`, `uni_N`, `uni_S` tables for `cl100k` [c/tok_unicode.h:46]().
*   `tok_unicode_o200k.h`: Contains `uni_U` (Lu+Lt) and `uni_X` (Lm+Lo+M) tables for the o200k/Kimi family [c/tok_unicode_o200k.h:1-6]().
*   `uni_in(table, n, cp)`: A binary search function used by all property checks to verify if a codepoint `cp` exists in a specific range table.

**Sources:** [c/tok_unicode.h:1-56](), [c/tok_unicode_o200k.h:1-11]()

---

## Kimi K3 and o200k Validation

The tokenizer includes specific tests to ensure the complex pre-tokenization rules for Kimi K3 and o200k are correctly implemented.

### o200k Validation (`test_tok_o200k.c`)
Validates the `o200k` pre-tokenizer against expectations generated by HuggingFace `tokenizers`. It guards case-aware letter matching, contractions (e.g., `'s`, `'re`), digit groups, and whitespace branches [c/tests/test_tok_o200k.c:1-9]().

### Kimi K3 Validation (`test_tok_kimi_tiny.c`)
Specifically tests the `Kimi` family pre-tokenizer boundaries using a tiny fixture [c/tests/tok_kimi_tiny.json:1-418](). Key assertions include:
*   **Han Runs**: Chinese characters form their own chunks and do not merge with adjacent Latin [c/tests/test_tok_kimi_tiny.c:20-22]().
*   **Punctuation**: Rule D takes no `/` tail, unlike the standard o200k rule [c/tests/test_tok_kimi_tiny.c:22]().
*   **Contrastive Testing**: The test ensures that Kimi and o200k split the same text differently when the Kimi flag is toggled [c/tests/test_tok_kimi_tiny.c:51-62]().

### Validation Entity Mapping

```mermaid
graph LR
    subgraph "Validation Space"
        HF["HuggingFace/Tiktoken (Python)"]
        TestO200k["test_tok_o200k.c"]
        TestKimi["test_tok_kimi_tiny.c"]
    end

    subgraph "Implementation Space"
        TokH["tok.h"]
        UniO200k["tok_unicode_o200k.h"]
        JSON["tokenizer.json"]
    end

    HF -- "Generates expectations" --> TestO200k
    JSON -- "tok_load()" --> TokH
    TokH -- "Uses ranges" --> UniO200k
    TestKimi -- "tok_encode() vs Boundary" --> Result{"Match?"}
    Result -- "Yes" --> Pass["Pass"]
    Result -- "No" --> Fail["Mismatch Error"]
```

**Sources:** [c/tests/test_tok_o200k.c:1-9](), [c/tests/test_tok_kimi_tiny.c:1-28](), [c/tests/tok_kimi_tiny.json:1-418]()

---

# Page: Grammar-Constrained Decoding

# Grammar-Constrained Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/colibri.svg](assets/colibri.svg)
- [c/grammar.h](c/grammar.h)
- [c/schema_gbnf.h](c/schema_gbnf.h)
- [c/tests/test_grammar.c](c/tests/test_grammar.c)
- [c/tests/test_schema_gbnf.c](c/tests/test_schema_gbnf.c)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/metal.md](docs/metal.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



Grammar-constrained decoding in colibrì is implemented as a **draft source** rather than a sampling constraint. This design allows the engine to accelerate structured output (JSON, NDJSON, function calling) by injecting deterministic spans of text as speculative drafts, which are then verified in a single forward pass alongside MTP and n-gram drafts [docs/grammar-draft.md:8-19]().

## Overview and Philosophy

In a disk-streaming Mixture-of-Experts (MoE) engine like colibrì, the primary bottleneck is often the I/O cost of loading unique experts from NVMe [docs/grammar-draft.md:23-26](). By using a grammar to predict deterministic bytes (such as JSON keys, braces, and enum values), the engine can:
1. **Reduce Forward Passes**: Multiple tokens are verified in one "batch-union" forward pass [docs/grammar-draft.md:14-15]().
2. **Minimize Disk I/O**: Structural tokens often route to experts already in memory for neighboring free-text, effectively converting grammar hits into avoided disk reads [docs/grammar-draft.md:26-28]().
3. **Ensure Losslessness**: Because forced spans are verified by the target model, a mismatched or stale grammar can only cause rejected drafts (slowing down generation to baseline) but never corrupt the output [docs/grammar-draft.md:16-18]().

### Data Flow: From Schema to Tokens

The following diagram illustrates how a high-level JSON schema is transformed into a state machine that drives the inference engine's speculative draft mechanism.

**Grammar Compilation and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Client)"
        Schema["JSON Schema / response_format"]
        GBNF["GBNF String"]
    end

    subgraph "Code Entity Space (Engine)"
        SGB["schema_gbnf.h: schema_to_gbnf()"]
        GP["grammar.h: gr_parse()"]
        PDA["Grammar Struct (PDA)"]
        GS["GrState (Walker)"]
        GF["grammar.h: gr_forced()"]
        SD["colibri.c: spec_decode loop"]
    end

    Schema -->|"openai_server.py"| SGB
    GBNF --> GP
    SGB -->|"GBNF subset"| GP
    GP -->|"Rules/Alts"| PDA
    PDA -->|"gr_state_init()"| GS
    GS --> GF
    GF -->|"Draft Tokens"| SD
    SD -->|"Batch-Union Verify"| SD
```
Sources: [c/schema_gbnf.h:1-13](), [c/grammar.h:32-54](), [docs/grammar-draft.md:88-103]()

---

## The GBNF Interpreter (`grammar.h`)

The core of the system is a byte-level GBNF interpreter implemented as a Pushdown Automaton (PDA) with an ensemble of stacks to handle ambiguity [c/grammar.h:27-31]().

### Key Structures
*   **`Grammar`**: Stores the compiled rules and alternates [c/grammar.h:49]().
*   **`GrState`**: The active walker maintaining up to 64 parallel stacks (`GR_MAX_STACKS`) to follow non-deterministic paths [c/grammar.h:41-54]().
*   **`GrCls`**: A bitmask representing an admissible set of bytes (byte class) [c/grammar.h:44]().

### Critical Functions
*   **`gr_parse`**: Compiles a GBNF string into the `Grammar` structure. It supports literals, byte classes `[...]`, rule references, groups `(...)`, and postfix operators `?`, `*`, `+` [c/grammar.h:15-21]().
*   **`gr_accept`**: Advances the PDA state by one byte. If the byte is not admitted by any stack, the walker is marked as not `alive` [c/grammar.h:24-25]().
*   **`gr_forced`**: The engine calls this to find the longest sequence of bytes where exactly **one** legal path exists in the grammar [c/grammar.h:29-30](). This sequence is then tokenized and used as a speculative draft.

Sources: [c/grammar.h:1-54](), [c/tests/test_grammar.c:122-144]()

---

## JSON Schema Compiler (`schema_gbnf.h`)

To simplify usage, `schema_gbnf.h` provides a compiler that translates a subset of JSON Schema into GBNF.

### Implementation Details
The compiler is designed for **strictness** to maximize forced-span length. It assumes:
*   **Exact Key Order**: Properties are emitted in the order declared in the schema [c/schema_gbnf.h:10-12]().
*   **Strict Requirements**: If `required` is present, it must list every property (matching OpenAI "strict" semantics) [c/schema_gbnf.h:115-120]().
*   **Whitespace Tolerance**: The compiler injects a `jws` (JSON whitespace) rule at every separator. While this makes the whitespace itself not "forced" (since multiple bytes could be valid), it prevents the walker from desyncing if the model emits a stray space [c/schema_gbnf.h:128-133]().

### Supported Types
| JSON Type | GBNF Mapping |
| :--- | :--- |
| `object` | Braces, keys, and values in fixed order [c/schema_gbnf.h:110-143]() |
| `array` | Brackets and comma-separated items [c/schema_gbnf.h:145-165]() |
| `string` | Quotes with standard JSON escapes [c/schema_gbnf.h:63-75]() |
| `number` | Shortest round-trip via `%g` formatting [c/schema_gbnf.h:78-84]() |
| `enum` | Alternation group `( "a" | "b" )` [c/schema_gbnf.h:95-108]() |

Sources: [c/schema_gbnf.h:1-26](), [c/tests/test_schema_gbnf.c:36-60]()

---

## Integration and Protocol

Grammar constraints are passed from the user to the engine via environment variables or the `serve` protocol.

### Protocol Interaction
When using the OpenAI-compatible API, the `openai_server.py` gateway handles the translation:
1.  **`response_format: {"type": "json_object"}`**: Triggers a generic JSON grammar [docs/grammar-draft.md:95]().
2.  **`response_format: {"type": "json_schema", ...}`**: Compiled via `schema_gbnf.h` into GBNF [docs/grammar-draft.md:96-97]().
3.  **`SUBMIT` Protocol**: The resulting GBNF is passed as an optional `gbytes` field in the submission frame [docs/grammar-draft.md:89-92]().

### Engine Execution Loop
The engine uses the grammar to generate drafts during the speculative decoding phase.

**Draft Injection Logic**
```mermaid
sequenceDiagram
    participant E as colibri.c Engine
    participant G as grammar.h Walker
    participant M as GLM-5.2 (Forward)

    E->>G: gr_forced(state, buffer)
    G-->>E: ",\"fit_category\":\""
    E->>E: Tokenize forced string
    E->>M: Verify Batch (MTP + N-Gram + Grammar Drafts)
    M-->>E: Accept/Reject masks
    alt Rejected
        E->>G: Rewind/Reset walker to last accepted byte
    else Accepted
        E->>G: gr_accept(accepted_bytes)
    end
```
Sources: [docs/grammar-draft.md:10-19](), [c/tests/test_grammar.c:128-144](), [c/grammar.h:29-31]()

### Performance Considerations
*   **Adaptive Shut-off**: If acceptance falls below 50%, the grammar source is disabled to avoid tokenization overhead [docs/grammar-draft.md:71-72]().
*   **Draft Cap**: `GRAMMAR_DRAFT=n` (default 24, max 48) caps the number of forced bytes per forward pass [docs/grammar-draft.md:40]().
*   **Structural Density**: The speedup is proportional to the density of structural tokens. Compact JSON with many keys and enums yields the highest `tok/forward` gains [docs/grammar-draft.md:54-57]().

Sources: [docs/grammar-draft.md:46-52](), [docs/grammar-draft.md:71-72]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/Makefile](c/Makefile)
- [c/backend_cuda.cu](c/backend_cuda.cu)
- [c/backend_cuda.h](c/backend_cuda.h)
- [c/backend_gpu_compat.h](c/backend_gpu_compat.h)
- [c/backend_vulkan.c](c/backend_vulkan.c)
- [c/backend_vulkan.h](c/backend_vulkan.h)
- [c/coli](c/coli)
- [c/colibri.c](c/colibri.c)
- [c/doctor.py](c/doctor.py)
- [c/inkling.c](c/inkling.c)
- [c/kv_prefix.h](c/kv_prefix.h)
- [c/openai_server.py](c/openai_server.py)
- [c/resource_plan.py](c/resource_plan.py)
- [c/shaders/attention_absorb.comp](c/shaders/attention_absorb.comp)
- [c/shaders/qmatmul.comp](c/shaders/qmatmul.comp)
- [c/shaders/qmatmul.spv](c/shaders/qmatmul.spv)
- [c/shaders/qmatmul_gate_up.comp](c/shaders/qmatmul_gate_up.comp)
- [c/shaders/rmsnorm.comp](c/shaders/rmsnorm.comp)
- [c/tests/test_anthropic_messages.py](c/tests/test_anthropic_messages.py)
- [c/tests/test_backend_cuda.cu](c/tests/test_backend_cuda.cu)
- [c/tests/test_cli_output.py](c/tests/test_cli_output.py)
- [c/tests/test_doctor.py](c/tests/test_doctor.py)
- [c/tests/test_env_defaults.py](c/tests/test_env_defaults.py)
- [c/tests/test_grouped_g4_cuda.cu](c/tests/test_grouped_g4_cuda.cu)
- [c/tests/test_kv_prefix.c](c/tests/test_kv_prefix.c)
- [c/tests/test_openai_server.py](c/tests/test_openai_server.py)
- [c/tests/test_ragged_attention.cu](c/tests/test_ragged_attention.cu)
- [c/tests/test_resource_plan.py](c/tests/test_resource_plan.py)
- [c/tests/test_vk_mxfp4.c](c/tests/test_vk_mxfp4.c)
- [c/tools/convert_inkling_dense_int4.py](c/tools/convert_inkling_dense_int4.py)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/api.md](docs/api.md)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/inkling.md](docs/inkling.md)
- [docs/metal.md](docs/metal.md)
- [docs/serve_protocol.md](docs/serve_protocol.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



This page provides definitions for the specialized terminology, architectural concepts, and domain-specific abbreviations used throughout the **colibrì** codebase.

### Core Architecture Concepts

#### GLM-5.2 (`glm_moe_dsa`)
The primary model architecture supported by the engine. It is a Mixture-of-Experts (MoE) transformer featuring Multi-Head Latent Attention (MLA) and a specialized routing mechanism.
*   **Implementation**: The forward pass logic is encapsulated in `c/colibri.c` [c/colibri.c:1-18]().
*   **Key File**: `c/colibri.c` [c/colibri.c:112-120]().

#### Mixture-of-Experts (MoE)
A sparse neural network architecture where only a subset of parameters (experts) is activated for each token. In GLM-5.2, there are 256 experts per layer, with 8 routed experts selected per token [README.md:16-18]().
*   **Streaming MoE**: The technique of keeping experts on disk and loading them into RAM only when needed by the router [README.md:87-90]().

#### Multi-Head Latent Attention (MLA)
An attention mechanism that uses low-rank compression (LoRA) for Keys and Values to drastically reduce the KV-cache size.
*   **Compressed KV-Cache**: Instead of storing full K/V heads, colibrì stores a latent vector and reconstructs necessary components on-the-fly, achieving a 57x reduction in state size [README.md:100-103]().
*   **Weight Absorption**: An optimization for the decode phase where the `kv_b` projection is absorbed into the query, avoiding per-token reconstruction of the full KV manifold [c/backend_cuda.h:114-117]().

#### MTP (Multi-Token Prediction)
A specialized "drafting" head (layer 78 in GLM-5.2) that predicts multiple future tokens in a single forward pass to accelerate inference via speculative decoding [README.md:110-112]().
*   **Data Structure**: Managed via `mtpL` in the `Model` struct [c/colibri.c:166-166]().

---

### Memory and I/O Terms

#### Resident Weights
Tensors that remain in RAM throughout the entire execution. This includes embeddings, attention projections, shared experts, and the language model head.
*   **Quantization**: Usually stored in `int4` or `int8` to fit within consumer RAM limits [c/colibri.c:10-13]().

#### Expert Cache (`ecache`)
A per-layer Least Recently Used (LRU) cache that manages expert weights in RAM.
*   **Logic**: If a required expert is not in the cache, it is loaded from disk via `expert_load` [c/colibri.c:139-140]().

#### Hot-Store / Auto-Pin
A mechanism that identifies frequently used experts based on `.coli_usage` statistics and "pins" them in RAM at startup to prevent disk I/O.
*   **Implementation**: Managed via the `pin` and `npin` arrays in the `Model` struct [c/colibri.c:141-141]().

#### O_DIRECT / F_NOCACHE
I/O flags used to bypass the Operating System's page cache. This is critical for maintaining predictable performance and preventing the "RSS bug" where the OS cache consumes all available system RAM [docs/ENVIRONMENT.md:78-81]().
*   **Twin FDs**: The system maintains "gemelli" (twin) file descriptors—one standard and one `O_DIRECT`—to optimize different read types [c/colibri.c:55-55]().

---

### Data Structures and Code Entities

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **QT** | `QT` [c/colibri.c:122-126]() | **Quantized Tensor**: Supports F32, INT8, INT4, INT2, and E8/IQ3 lattice formats [c/colibri.c:127-134](). |
| **ESlot** | `ESlot` [c/colibri.c:139-140]() | **Expert Slot**: A container for an expert's weights (`g`, `u`, `d` projections) and its memory buffer (`slab`). |
| **Shards** | `shards` [c/resource_plan.py:43-45]() | An index of all `.safetensors` files in the model directory, providing O(1) tensor lookup via a hash map. |
| **Model** | `Model` [c/colibri.c:141-180]() | The global state containing the configuration, resident weights, KV-cache, and expert cache. |

#### Data Flow: From Natural Language to Code Execution

The following diagram maps user interaction via the CLI to the internal C engine entities.

**Diagram: CLI to Engine Mapping**
```mermaid
graph TD
    User["User Prompt"] -- "coli chat" --> CLI["c/coli (Python CLI)"]
    CLI -- "Subprocess Piped I/O" --> Engine["c/colibri (C Engine)"]
    
    subgraph "Engine Internal Space"
        Engine --> Tok["tok_encode() (tok.h)"]
        Tok --> Fwd["forward() (colibri.c)"]
        Fwd --> Router["router sigmoid (Layer.router)"]
        Router -- "Expert Indices" --> ECache["ecache (LRU Management)"]
        ECache -- "Miss" --> Disk["pread (st.h)"]
        ECache -- "Hit" --> Matmul["matmul_i4 (quant.h)"]
    end
    
    Matmul --> Out["tok_decode()"]
    Out --> CLI
    CLI -- "MDStream" --> User
```
Sources: [c/coli:6-15](), [c/colibri.c:139-140](), [c/colibri.c:55-55](), [c/colibri.c:10-11]()

---

### Quantization and Kernels

#### Dequant-on-use
A strategy where weights are stored in low-precision (INT4/INT8/E8) and converted to floating point (F32) only at the moment of multiplication within the CPU registers [c/colibri.c:10-11]().

#### IDOT
Integer Dot-Product kernels. These use SIMD instructions like `VPDPBUSD` (AVX-VNNI) or `SMMLA` (NEON i8mm) to accelerate matrix multiplication by processing multiple 8-bit integers simultaneously [c/Makefile:77-79]().

#### E8 / IQ3
A lattice quantization format that packs 256 weights into 98 bytes (~3.06 bits/weight). It uses grid indices, parity-packed signs, and fp16 super-scales [c/colibri.c:132-133]().
*   **Implementation**: `fmt=6` in the `QT` structure [c/colibri.c:132-133]().

---

### Alternative Engines

*   **Inkling**: A 975B hybrid MoE engine using sliding-window attention and depthwise short convolutions [c/inkling.c:1-17]().
*   **Kimi K3**: A 2.8T MoE engine featuring KDA (Kimi Delta Attention) recurrence and native MXFP4 quantization [c/kimi_k3.c:1-23]().
*   **OLMoE**: A 7B parameter MoE used as a Stage-A validation target [README.md:21-22]().
*   **DeepSeek V4**: A 284B parameter MoE engine [README.md:21-22]().

**Diagram: Weight Management Pipeline**
```mermaid
graph LR
    HF["HuggingFace (FP8)"] -- "coli convert" --> ST["STADIO B (.safetensors)"]
    
    subgraph "Conversion Logic"
        ST --> Classify["classify() (Tensor Type)"]
        Classify -- "Resident" --> Q4["quant_int4()"]
        Classify -- "Expert" --> QX["quant_e8() / quant_intx()"]
    end
    
    ST -- "st_init()" --> Shards["shards (st.h)"]
    Shards -- "st_find()" --> QT["QT (colibri.c)"]
```
Sources: [c/colibri.c:122-126](), [c/resource_plan.py:37-45](), [c/inkling.c:1-17](), [c/kimi_k3.c:1-23]()

---
**Sources:**
*   [c/colibri.c:1-180]()
*   [c/coli:1-158]()
*   [README.md:1-115]()
*   [c/inkling.c:1-141]()
*   [c/backend_cuda.h:1-135]()
*   [c/resource_plan.py:1-163]()
*   [docs/ENVIRONMENT.md:1-85]()
*   [c/Makefile:1-145]()