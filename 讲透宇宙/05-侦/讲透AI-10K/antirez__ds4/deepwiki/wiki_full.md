# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENT.md](AGENT.md)
- [QA_BEFORE_RELEASES.md](QA_BEFORE_RELEASES.md)
- [README.md](README.md)
- [ds4.c](ds4.c)
- [ds4_metal.m](ds4_metal.m)
- [tests/dspark_acceptance_fixture.sh](tests/dspark_acceptance_fixture.sh)

</details>



## Purpose and scope

DwarfStar (`ds4`) is a small, native inference system aimed at running a deliberately selected set of large language models on hardware people can own. It is specialized rather than a general-purpose GGUF runner: it expects GGUF files produced for the project and optimizes the model-loading, prompt-rendering, and inference paths around its supported models [README.md:5-19](). This page introduces the project’s design, model and backend coverage, and major executable components; follow the child pages for implementation and setup details.

Sources: [README.md:5-19]()

## Design philosophy

The project prioritizes a narrow, readable implementation, correctness, and performance on its intended hardware. Its production path is designed around whole-model Metal graph inference; CUDA, distributed inference, and SSD streaming are important paths to preserve, while CPU inference is intended for reference and debugging. Model loading is mmap-backed for the default Metal path, and SSD streaming can make larger models practical when RAM is limited [AGENT.md:9-14](). The project also keeps public APIs narrow, avoids C++, and tests integration across model loading, prompt rendering, tool calls, KV state, the HTTP server, and the coding agent [AGENT.md:16-24](), [README.md:17-19]().

Model support is intentionally opportunistic: the focus is on useful open-weight models for personal machines and workstations, rather than comprehensive compatibility with arbitrary GGUF files [README.md:12-15](), [README.md:31-33](). For build prerequisites, hardware guidance, and a first inference, see [Getting Started](#1.1). For repository structure and design constraints, see [Project Layout and Design Principles](#1.2).

Sources: [AGENT.md:9-24](), [README.md:12-19](), [README.md:31-33]()

## Major components

DwarfStar combines a model-focused inference engine with hardware backends and user-facing programs. The engine owns model loading, tokenization, reference CPU code, Metal graph scheduling, sessions, and disk-cache payload serialization; the CLI, server, and agent provide distinct ways to use it [AGENT.md:31-40](). The repository also includes tools and data for GGUF, imatrix, quality, and speed [README.md:17-19]().

### Natural language concepts mapped to code entities

This map connects user-facing roles to the named source files and engine concepts described in the repository guidance.

**Frontend and engine mapping**

```mermaid
graph TD
    subgraph "User-facing programs"
        User["Local inference user"] --> CLI["ds4_cli.c"]
        APIUser["HTTP API client"] --> Server["ds4_server.c"]
        AgentUser["Coding-agent user"] --> Agent["ds4_agent.c"]
    end
    subgraph "Engine"
        CLI --> Public["ds4.h public API"]
        Server --> Public
        Agent --> Public
        Public --> Model["ds4.c model loading and tokenizer"]
        Public --> Session["ds4.c sessions and KV state"]
    end
```

Sources: [AGENT.md:31-40]()

### Natural language concepts mapped to backends

The engine’s hardware paths map to the runtime files and kernel directory named in the project guidance. The README identifies Metal, NVIDIA CUDA, and ROCm as supported hardware backends [AGENT.md:38-40](), [README.md:21-25]().

**Hardware backend mapping**

```mermaid
graph LR
    Engine["ds4.c inference engine"] --> Metal["ds4_metal.m"]
    Engine --> CUDA["ds4_cuda.cu"]
    Engine --> ROCm["ds4_rocm.cu"]
    Metal --> Kernels["metal/*.metal"]
    CUDA --> NVIDIA["NVIDIA CUDA hardware"]
    ROCm --> AMD["ROCm hardware"]
    Metal --> Apple["Apple Metal hardware"]
```

Sources: [AGENT.md:33-40](), [README.md:21-25]()

### Engine and backends

| Component | Role |
|---|---|
| `ds4.c` | Model loading, tokenizer, CPU reference code, Metal graph scheduling, sessions, and disk-cache payload serialization [AGENT.md:33-34](). |
| `ds4_metal.m` and `metal/*.metal` | Objective-C Metal runtime and compute kernels [AGENT.md:38-39](). |
| `ds4_cuda.cu` | CUDA backend; the README highlights NVIDIA systems, including DGX Spark and multi-GPU setups [AGENT.md:10](), [README.md:24-25](). |
| `ds4_rocm.cu` | ROCm backend, including Strix Halo systems [AGENT.md:10](), [README.md:25-25](). |

Metal is the primary target. CUDA and ROCm extend the hardware range to NVIDIA and AMD systems, while SSD streaming provides an option for machines with less RAM than a model requires [README.md:21-25](), [AGENT.md:11-11](). The [GPU Backends](#3) section of the wiki covers backend capabilities and implementation details.

Sources: [AGENT.md:9-12](), [AGENT.md:33-40](), [README.md:21-25]()

### User-facing binaries and tools

The primary user-facing runtime programs include `ds4` for interactive or one-shot local inference, `ds4-server` for HTTP inference, and `ds4-agent` for coding-agent use [README.md:109-120](). The repository’s stated integration coverage includes model loading, prompt rendering, tool calls, KV state, the HTTP server, and the coding agent [README.md:17-19](). The project also includes tools and data for GGUF, imatrix, quality, and speed [README.md:17-19]().

| Program or tool | High-level purpose |
|---|---|
| `ds4` | CLI and local inference entry point [README.md:109-120](). |
| `ds4-server` | HTTP server entry point [README.md:115-118](). |
| `ds4-agent` | Coding-agent entry point [README.md:115-117](). |
| `ds4-bench`, `ds4-eval`, `ds4_test` | Refer to the wiki’s [Offline Tooling](#6) and [Testing and Validation](#5) sections for these project utilities. |

Sources: [README.md:17-19](), [README.md:109-120]()

## Supported models and hardware

DwarfStar targets DeepSeek V4 Flash, DeepSeek V4.1 Flash, DeepSeek V4 PRO, GLM 5.2 and 5.3, GLM 5.3 Flash, and Qwen3.8 Flash Next [README.md:8-12](). The README describes model support as selective and subject to change as better replacements become available [README.md:31-33](). For the model-family overview and architecture-specific notes, see [Supported Models and Architectures](#1.3).

| Model family | High-level coverage |
|---|---|
| DeepSeek V4 Flash | A primary optimization target; the README also identifies an experimental vision model [README.md:8-10](). |
| DeepSeek V4.1 Flash | Supported on Metal and for text inference on CUDA [README.md:9-11](). |
| DeepSeek V4 PRO | Listed among the additionally supported model families [README.md:11-12](). |
| GLM 5.2, GLM 5.3, and GLM 5.3 Flash | Listed among the supported model families [README.md:11-12](). |
| Qwen3.8 Flash Next | Supported on Metal and CUDA [README.md:12-12](). |

The three GPU backend families are Metal, CUDA, and ROCm. The README calls Metal the primary target, identifies NVIDIA CUDA—including DGX Spark and multi-GPU systems—and notes ROCm support for Strix Halo systems [README.md:21-25](). For platform setup and build targets, see [Getting Started](#1.1); for backend design, see [GPU Backends](#3).

Sources: [README.md:8-12](), [README.md:21-25](), [README.md:31-33]()

## How the pieces fit together

A client uses one of the frontends to submit a prompt; the engine manages model and session state, then relies on a hardware backend for accelerated inference. This is a high-level relationship: the project’s design guidance assigns model and session responsibilities to `ds4.c`, frontend responsibilities to the CLI, server, and agent files, and runtime responsibilities to the backend files [AGENT.md:31-40]().

**Request path from interface to backend**

```mermaid
sequenceDiagram
    participant User as "User or client"
    participant Frontend as "ds4_cli.c or ds4_server.c or ds4_agent.c"
    participant API as "ds4.h public API"
    participant Engine as "ds4.c model and session logic"
    participant Backend as "ds4_metal.m or ds4_cuda.cu or ds4_rocm.cu"
    User->>Frontend: "Submit prompt"
    Frontend->>API: "Use inference API"
    API->>Engine: "Manage model and session state"
    Engine->>Backend: "Run hardware inference"
    Backend-->>Frontend: "Return inference results"
    Frontend-->>User: "Display or stream response"
```

Sources: [AGENT.md:31-40]()

The broader project workflow extends beyond runtime inference: it includes model and GGUF preparation, quality and speed tooling, and integration testing [README.md:17-19](). The wiki’s child pages separate these topics so this overview can stay focused on component boundaries.

Sources: [README.md:17-19]()

## Next steps

- **[Getting Started](#1.1)** — Build targets, model downloads, hardware requirements, and first inference.
- **[Project Layout and Design Principles](#1.2)** — Repository organization and implementation constraints.
- **[Supported Models and Architectures](#1.3)** — Model-family and architecture details.
- **[Core Engine](#2)** — Engine, sessions, loading, persistence, and inference subsystems.
- **[GPU Backends](#3)** — Metal, CUDA, and ROCm implementation overviews.
- **[Interfaces: CLI, HTTP Server, and Agent](#4)** — User-facing runtime programs.
- **[Testing and Validation](#5)** — Test infrastructure and release validation.
- **[Offline Tooling](#6)** — Model preparation, quality scoring, benchmarking, and evaluation.

Sources: [README.md:17-19](), [AGENT.md:31-49]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docs/MODELS.md](docs/MODELS.md)
- [download_model.sh](download_model.sh)
- [ds4_cuda.cu](ds4_cuda.cu)
- [gguf-tools/merge_deepseek41_shards.py](gguf-tools/merge_deepseek41_shards.py)
- [run-nvidia-tp-server.sh](run-nvidia-tp-server.sh)
- [tests/test_model_download.py](tests/test_model_download.py)

</details>



This page covers selecting a supported build, downloading compatible GGUF weights, and starting a first inference. It also documents the supplied NVIDIA tensor-parallel server wrapper. DwarfStar is a model-specialized native inference engine rather than a general-purpose GGUF runner; use weights prepared for the project because other GGUF layouts or quantization mixes may not be supported. [README.md:5-19]() [docs/MODELS.md:5-15]()

Sources: [README.md:5-19]() [docs/MODELS.md:5-15]()

## Hardware Requirements

Choose the model and quantization with both model storage and runtime memory in mind. The figures below describe model-file sizes, not the complete memory budget: context and runtime buffers also need space. [README.md:98-107]() [download_model.sh:88-107]()

| Hardware / configuration | Starting point | Notes |
| --- | --- | --- |
| Apple Silicon, 96 or 128 GB | `ds4f-q2`, about 81 GB on disk | The README recommends this as a first run on a 96 or 128 GB machine. Leave memory for context and runtime buffers. [README.md:98-107]() |
| Apple Silicon, 128 GB | `ds4f-q2-q4`, about 98 GB on disk | Mostly Q2 routed experts, with the last six layers at Q4; the downloader describes it as a higher-quality option for 128 GB MacBooks. [download_model.sh:94-98]() |
| Larger-memory machines | `ds4f-q4`, about 153 GB on disk | The downloader recommends this for machines with 256 GB RAM or more. [download_model.sh:100-102]() |
| CUDA | Select a compatible target and CUDA build | The README identifies DGX Spark as the main CUDA target and also describes multi-GPU support. [README.md:21-25]() |
| AMD ROCm | Strix Halo systems, such as Framework Desktop | The README lists ROCm support on Strix Halo systems. [README.md:21-25]() |
| Smaller-memory Mac | Use SSD streaming where appropriate | The README points to SSD streaming for smaller machines and for very large models on 128 GB systems. [README.md:104-107]() |

The project’s hardware focus is Metal on Macs, NVIDIA CUDA, and ROCm on Strix Halo systems. Model support and suitable hardware are model-specific; consult the platform guides linked from the README before choosing a configuration. [README.md:21-33]() [README.md:88-97]()

Sources: [README.md:21-33]() [README.md:88-107]() [download_model.sh:88-107]()

## 1. Build the Project

Clone the repository and enter its directory before building. [README.md:81-86]()

```sh
git clone https://github.com/antirez/ds4.git
cd ds4
```

The README associates these build targets with the platform guides: `make` for Metal on Apple Silicon, `make cuda-spark` for DGX Spark, `make cuda-generic` for one or more CUDA cards, and `make strix-halo` for Strix Halo / Framework Desktop. [README.md:88-97]()

| Build target | Intended setup |
| --- | --- |
| `make` | Metal on Apple Silicon. [README.md:91-94]() |
| `make cpu` | CPU-only build. [Makefile:78-79]() |
| `make cuda-spark` | DGX Spark. [README.md:93-95]() |
| `make cuda-generic` | One or more CUDA cards, including Ada/L40S. [README.md:95-97]() |
| `make strix-halo` | Strix Halo / Framework Desktop. [README.md:94-96]() |

For prerequisites, memory sizing, and hardware-specific setup, the README directs users to the platform guides rather than providing those details inline. [README.md:88-97]()

Sources: [README.md:81-97]() [Makefile:78-79]()

### Build Flow: Platform Choice to Build Target

This maps the platform names used in the getting-started instructions to the build targets a user invokes. The supplied README describes the target selection but does not include the Makefile recipes or binary composition. [README.md:88-97]()

**Diagram: Platform Names and Build Targets**

```mermaid
flowchart LR
    AppleSilicon["Apple Silicon"] --> MetalGuide["docs/METAL.md"]
    MetalGuide --> Make["make"]

    DGXSpark["DGX Spark"] --> SparkGuide["docs/DGX_SPARK.md"]
    SparkGuide --> CudaSpark["make cuda-spark"]

    CudaCards["CUDA cards, including Ada/L40S"] --> CudaGuide["docs/CUDA_MULTI_GPU.md"]
    CudaGuide --> CudaGeneric["make cuda-generic"]

    StrixHalo["Strix Halo / Framework Desktop"] --> HaloGuide["docs/STRIX_HALO.md"]
    HaloGuide --> StrixTarget["make strix-halo"]

    CpuOnly["CPU Only"] --> CpuTarget["make cpu"]
```

Sources: [README.md:88-97]() [Makefile:78-79]()

## 2. Download Model Weights

DwarfStar expects GGUF files with compatible tensor layouts, metadata, and quantization mixes. Use `download_model.sh` targets or another documented project preparation path rather than assuming an arbitrary GGUF will load. [docs/MODELS.md:5-11]()

For an initial run on a 96 or 128 GB machine, the README recommends DeepSeek V4 Flash Q2: [README.md:98-107]()

```sh
./download_model.sh ds4f-q2
```

The `ds4f-q2` target is described as about 81 GB on disk and recommended for 96 and 128 GB RAM machines. The `ds4f-q2-q4` mixed option is about 98 GB, while `ds4f-q4` is about 153 GB and recommended for machines with at least 256 GB RAM. [download_model.sh:88-107]()

### Downloader behavior and model selection

`download_model.sh` places downloads in `gguf/` by default; `DS4_GGUF_DIR` can select a different output directory. The downloader reads an optional `HF_TOKEN`, and the model guide says a cached Hugging Face token may also be used when present. Public weights do not necessarily require authentication. [download_model.sh:44-50]() [docs/MODELS.md:13-15]()

The model guide distinguishes main-model downloads from encoders, draft models, packaged FP8 weights, and split PRO pieces: those auxiliary or split downloads do not update `ds4flash.gguf`. Pass `-m FILE` to select a specific model rather than relying on which model last updated the default link. [docs/MODELS.md:9-11]()

| Target | Use and relevant sizing |
| --- | --- |
| `ds4f-q2` | DeepSeek V4 Flash Q2; about 81 GB on disk, recommended for 96/128 GB RAM machines. [download_model.sh:88-93]() |
| `ds4f-q2-q4` | Mostly Q2 routed experts, with the last six layers at Q4; about 98 GB. [download_model.sh:94-98]() |
| `ds4f-q4` | Q4 routed experts; about 153 GB, recommended for machines with 256 GB RAM or more. [download_model.sh:100-102]() |
| `ds4f-mxfp4` | Native MXFP4 routed experts; about 156 GB, supported by Metal and CUDA. [download_model.sh:104-107]() |
| `ds4f-dspark` | Optional DeepSeek V4 Flash speculative-decoding support GGUF; about 6 GB. [download_model.sh:109-112]() |
| `ds41f-q2` | DeepSeek V4.1 Flash Q2; about 341 GiB total file size, with 152 GiB of main weights; Engram tables remain on disk. [docs/MODELS.md:54-64]() |
| `glm53-q2` / `glm53-q4` | DeepSeek-related alternatives are not implied; these are listed as GLM 5.3 Flash download targets. [download_model.sh:79-83]() |
| `qwen38-q2` / `qwen38-q4k` | Qwen3.8 Flash Next download targets. [download_model.sh:84-86]() |

For a full list of downloader targets, run `./download_model.sh --help`; the model guide also cautions that unsupported GGUFs may have incompatible layouts, metadata, or quantization mixes. [docs/MODELS.md:5-7]()

Sources: [README.md:98-107]() [download_model.sh:44-50]() [download_model.sh:88-112]() [download_model.sh:79-86]() [docs/MODELS.md:5-15]() [docs/MODELS.md:54-64]()

### V4.1 MXFP4 Shard Merging

The `ds41f-mxfp4` downloader target fetches nine standard GGUF shards and merges them into one file. The model guide says the V4.1 loader requires a single file with page-aligned Engram tables; the downloader keeps the shard files, so the combined output and inputs require substantial free disk space. [docs/MODELS.md:93-108]()

`gguf-tools/merge_deepseek41_shards.py` performs the merge. It parses GGUF v3 headers, checks shard metadata and tensor information, removes split metadata, restores 16 KiB alignment, and verifies the output size and SHA-256 before publication. The helper is designed to retain inputs and allow an interrupted `.assembling` file to be resumed. [gguf-tools/merge_deepseek41_shards.py:1-8]() [gguf-tools/merge_deepseek41_shards.py:71-114]() [gguf-tools/merge_deepseek41_shards.py:122-161]() [gguf-tools/merge_deepseek41_shards.py:164-174]()

**Diagram: V4.1 MXFP4 Download and Merge**

```mermaid
flowchart TD
    Target["download_model.sh ds41f-mxfp4"] --> Shards["Nine verified GGUF shards"]
    Shards --> HeaderChecks["read_header and merge_plan"]
    HeaderChecks --> Rewrite["Remove split metadata and restore 16 KiB alignment"]
    Rewrite --> Output["Single DeepSeek V4.1 GGUF"]
    Output --> Verify["Verify expected size and SHA-256"]
    Verify --> DefaultLink["Update default model link after verification"]
```

Sources: [docs/MODELS.md:93-108]() [gguf-tools/merge_deepseek41_shards.py:1-8]() [gguf-tools/merge_deepseek41_shards.py:71-114]() [gguf-tools/merge_deepseek41_shards.py:122-174]()

The downloader has offline tests that exercise download verification and shard-merge fixtures, including checks for expected artifact sizes and hashes. [tests/test_model_download.py:1-3]() [tests/test_model_download.py:95-115]()

Sources: [tests/test_model_download.py:1-3]() [tests/test_model_download.py:95-115]()

## 3. Running First Inference

After building and downloading a compatible model, run `ds4` without arguments for interactive use, or pass `-p` for a one-shot prompt. The README shows both invocation forms. [README.md:109-120]()

```sh
./ds4
./ds4 -p "Explain Redis streams in one paragraph."
```

The default model is `ds4flash.gguf`, a link updated by main-model downloads. Use `-m FILE` to select an explicit model. [README.md:120-121]() [docs/MODELS.md:9-11]()

For example, to run a downloaded model by explicit path:

```sh
./ds4 -m gguf/DeepSeek-V4-Flash-IQ2XXS-w2Q2K-AProjQ8-SExpQ8-OutQ8-chat-v2-imatrix-0731.gguf \
  -p "Explain Redis streams in one paragraph."
```

The named file corresponds to the `ds4f-q2` target in the downloader. [download_model.sh:16-16]() [download_model.sh:88-93]() The supported `-m` selection behavior is documented in the model guide. [docs/MODELS.md:9-11]()

Sources: [README.md:109-121]() [download_model.sh:16-16]() [download_model.sh:88-93]() [docs/MODELS.md:9-11]()

### Inference Flow: User Command to Model Weights

The diagram connects the user-facing command and named model artifact to the documented downloader and CLI entry points. The supplied excerpts do not expose the internal engine-loading call graph, so this diagram describes only the supported invocation flow. [README.md:98-120]() [download_model.sh:16-18]()

**Diagram: First Inference Entry Points**

```mermaid
flowchart TD
    User["User"] --> Download["download_model.sh ds4f-q2"]
    Download --> Artifact["gguf/ DeepSeek V4 Flash Q2 GGUF"]
    Artifact --> DefaultChoice["ds4flash.gguf or explicit -m FILE"]
    DefaultChoice --> Cli["./ds4"]
    Cli --> Prompt["Interactive prompt or -p one-shot prompt"]
```

Sources: [README.md:98-120]() [download_model.sh:16-18]() [download_model.sh:88-93]() [docs/MODELS.md:9-11]()

## 4. Running the HTTP Server

The README shows `ds4-server` as a standard way to run the server, with a context length supplied through `--ctx`. [README.md:109-118]()

```sh
./ds4-server --ctx 32768
```

For model-specific setup and server options, consult the model guide and the server documentation. The supplied excerpts do not document the server’s full command-line interface. [README.md:104-107]() [docs/MODELS.md:74-77]()

Sources: [README.md:104-118]() [docs/MODELS.md:74-77]()

### NVIDIA Tensor Parallel Server Management

`run-nvidia-tp-server.sh` is a wrapper for a CUDA tensor-parallel `ds4-server`. With no arguments it runs in the foreground; it also accepts `start`, `restart`, `stop`, and `status` commands. [run-nvidia-tp-server.sh:25-35]() [run-nvidia-tp-server.sh:188-222]()

The wrapper’s defaults include a model path, context size, host and port, KV disk-cache directory and capacity, batched-session count, lock file, log file, and startup/shutdown timeouts. Each can be overridden through its corresponding `DS4_*` environment variable. [run-nvidia-tp-server.sh:8-18]()

| Setting | Environment override | Default |
| --- | --- | --- |
| Model | `DS4_MODEL` | DeepSeek V4 Flash MXFP4 GGUF path. [run-nvidia-tp-server.sh:8-8]() |
| Context | `DS4_CTX` | `100000`. [run-nvidia-tp-server.sh:9-9]() |
| Host / port | `DS4_SERVER_HOST` / `DS4_SERVER_PORT` | `0.0.0.0` / `8000`. [run-nvidia-tp-server.sh:10-11]() |
| KV disk directory / capacity | `DS4_KV_DIR` / `DS4_KV_SPACE_MB` | `/data/ds4-kv` / `8192` MB. [run-nvidia-tp-server.sh:12-13]() |
| Batched sessions | `DS4_BATCHED_SESSIONS` | `16`. [run-nvidia-tp-server.sh:14-14]() |
| Lock / log paths | `DS4_LOCK_FILE` / `DS4_SERVER_LOG` | `/tmp/ds4.lock` / `/tmp/ds4-server.log`. [run-nvidia-tp-server.sh:15-16]() |
| Start / stop timeout | `DS4_START_TIMEOUT` / `DS4_STOP_TIMEOUT` | `180` / `120` seconds. [run-nvidia-tp-server.sh:17-18]() |

Before starting, the script checks that `./ds4-server` is executable and the configured model file exists. It also requires `setsid` for detached startup. [run-nvidia-tp-server.sh:43-48]() [run-nvidia-tp-server.sh:143-150]()

The `run_server` function invokes `./ds4-server` with CUDA and tensor parallelism enabled, selects devices `0,2,4,6,1,3,5,7`, requests automatic GPU VRAM sizing, and passes the configured model, context, host, port, batched-session count, and KV disk-cache settings. Extra server options supplied to the wrapper are appended to that command. [run-nvidia-tp-server.sh:126-141]()

For detached startup, `start_server` launches the wrapper’s foreground mode with `setsid`, redirects output to the configured log, then waits for a managed process and the `ds4-server: listening on ` log message. [run-nvidia-tp-server.sh:143-185]() The wrapper inspects the lock-file PID and checks that the process is running from the repository directory with a `./ds4-server` command line containing `--cuda-tensor-parallel`; it distinguishes that managed process from an unrelated lock owner. [run-nvidia-tp-server.sh:50-73]() [run-nvidia-tp-server.sh:75-97]()

Example lifecycle commands: [run-nvidia-tp-server.sh:25-35]()

```sh
./run-nvidia-tp-server.sh start
./run-nvidia-tp-server.sh status
./run-nvidia-tp-server.sh stop
./run-nvidia-tp-server.sh foreground
```

**Diagram: NVIDIA Tensor-Parallel Wrapper Lifecycle**

```mermaid
flowchart TD
    Command["run-nvidia-tp-server.sh command"] --> Dispatch{"Command"}
    Dispatch -->|foreground or run| Prerequisites["check_prerequisites"]
    Dispatch -->|start| StartCheck["check_prerequisites and inspect_lock_owner"]
    Dispatch -->|restart| Stop["stop_server"]
    Dispatch -->|stop| Stop
    Dispatch -->|status| Inspect["inspect_lock_owner"]

    StartCheck --> Launch["setsid -f foreground"]
    Launch --> WaitReady["Wait for managed PID and listening log line"]
    WaitReady --> Ready["Server ready"]

    Stop --> Signal["kill -TERM managed PID"]
    Signal --> ExitWait["Wait for process exit"]
    ExitWait --> Stopped["Server stopped"]

    Inspect --> Status["Report managed, other, or no lock owner"]
    Prerequisites --> RunServer["run_server"]
    RunServer --> Ds4Server["./ds4-server --cuda --cuda-tensor-parallel"]
    Ds4Server --> Listen["Listen on configured host and port"]
```

Sources: [run-nvidia-tp-server.sh:25-35]() [run-nvidia-tp-server.sh:43-73]() [run-nvidia-tp-server.sh:75-124]() [run-nvidia-tp-server.sh:126-141]() [run-nvidia-tp-server.sh:143-185]() [run-nvidia-tp-server.sh:188-222]()

---

# Page: Project Layout and Design Principles

# Project Layout and Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENT.md](AGENT.md)
- [STRIXHALO.md](STRIXHALO.md)
- [docs/CLIENTS.md](docs/CLIENTS.md)
- [docs/CUDA_MULTI_GPU.md](docs/CUDA_MULTI_GPU.md)
- [docs/METAL.md](docs/METAL.md)
- [docs/PERFORMANCE.md](docs/PERFORMANCE.md)
- [ds4_bench.c](ds4_bench.c)
- [ds4_help.c](ds4_help.c)
- [tests/test_gpu_args_cli.sh](tests/test_gpu_args_cli.sh)

</details>



## Purpose and scope

This page describes the repository layout and the development constraints documented in `AGENT.md` and `CONTRIBUTING.md`. It focuses on the codebase’s stated goals—small, readable implementation, a narrow public API, Metal as the primary production path, and correctness- and speed-conscious validation. The supplied reference documents include backend guides under `docs/`; `STRIXHALO.md` specifically directs readers to `docs/STRIX_HALO.md` for the Strix Halo setup guide. [AGENT.md:3-5](), [AGENT.md:7-24](), [STRIXHALO.md:1-6]()

Sources: [AGENT.md:3-24](), [STRIXHALO.md:1-6]()

## File and directory structure

The documented layout puts core engine responsibilities and user-facing programs in root-level source files, with dedicated directories for Metal kernels, tests, and miscellaneous material. `AGENT.md` cautions that its list is not exhaustive. [AGENT.md:31-43]()

| Path | Responsibility documented in the supplied files |
|---|---|
| `ds4.c` | Model loading, tokenizer, CPU reference code, Metal graph scheduling, sessions, and disk-cache payload serialization. |
| `ds4_cli.c` | Command-line interface, linenoise REPL, and interactive transcript handling. |
| `ds4_server.c` | OpenAI- and Anthropic-compatible HTTP API, worker queue, streaming, tool-call mapping, and disk KV-cache policy. |
| `ds4_metal.m` | Objective-C Metal runtime and kernel wrappers. |
| `metal/*.metal` | Compute kernels. |
| `tests/` | Unit and live integration tests. |
| `misc/` | Ignored notes, experiments, and old planning material. |
| `docs/` | Reference guides; the supplied documents include Metal, CUDA multi-GPU, performance, and client guides. The Strix Halo root guide points to `docs/STRIX_HALO.md`. |

The file descriptions above are the layout specifically enumerated by `AGENT.md`; the supplied `docs/` files demonstrate the reference-document area, while `STRIXHALO.md` explicitly identifies the moved guide. [AGENT.md:31-43](), [docs/METAL.md:1-5](), [docs/CUDA_MULTI_GPU.md:1-3](), [docs/PERFORMANCE.md:1-3](), [docs/CLIENTS.md:1-5](), [STRIXHALO.md:1-6]()

Sources: [AGENT.md:31-43](), [docs/METAL.md:1-5](), [docs/CUDA_MULTI_GPU.md:1-3](), [docs/PERFORMANCE.md:1-3](), [docs/CLIENTS.md:1-5](), [STRIXHALO.md:1-6]()

### Natural-language responsibilities mapped to code entities

This map associates the responsibilities named in the project notes with their corresponding files. It is a layout map, not a call graph: the supplied sources describe responsibilities but do not provide implementation call sites. [AGENT.md:31-43]()

**Diagram: Documented responsibilities to source files**

```mermaid
flowchart LR
    U["User-facing command line"] --> CLI["ds4_cli.c"]
    U2["HTTP API and streaming"] --> SERVER["ds4_server.c"]
    U3["Model loading and session state"] --> CORE["ds4.c"]
    CORE --> METAL["ds4_metal.m"]
    METAL --> SHADERS["metal/*.metal"]
    QA["Unit and live integration tests"] --> TESTS["tests/"]
    REF["Backend and performance references"] --> DOCS["docs/"]
```

Sources: [AGENT.md:31-43](), [docs/METAL.md:1-5](), [docs/CUDA_MULTI_GPU.md:1-3](), [docs/PERFORMANCE.md:1-3]()

## Design principles

`AGENT.md` sets the project’s goals and quality rules: keep the implementation small and understandable; keep production inference centered on the whole-model Metal graph path; preserve correctness before speed; keep public APIs narrow; and do not introduce C++. It also calls for comments near implementation when model mechanics, cache lifetime, memory policy, or API orchestration are not obvious. [AGENT.md:7-24]()

Sources: [AGENT.md:7-24]()

### No-C++ rule

The explicit language constraint is “Do not introduce C++.” `AGENT.md` describes Objective-C as appropriate where Metal requires it and places Metal compute kernels under `metal/`. This is a project contribution rule; the supplied files do not specify the language or linkage details of every backend source file. [AGENT.md:3-5](), [AGENT.md:24](), [AGENT.md:38-40]()

Sources: [AGENT.md:3-5](), [AGENT.md:24](), [AGENT.md:38-40]()

### Metal-first philosophy

The stated production goal is whole-model Metal graph inference. The CPU backend is designated as CPU-only reference/debug code, not the production performance path. `AGENT.md` also requires care that changes to other areas do not affect the default Metal path, SSD streaming, CUDA, or distributed inference. The Metal guide documents building from the repository root and notes that hardware-specific fast paths are selected automatically for supported Macs. [AGENT.md:9-13](), [AGENT.md:51-56](), [docs/METAL.md:13-23]()

Sources: [AGENT.md:9-13](), [AGENT.md:51-56](), [docs/METAL.md:13-23]()

### Narrow public API

The public API should remain narrow: CLI and server code should not need to know tensor internals. This separates interface-level orchestration from implementation details. The supplied layout notes identify `ds4.c` as the location for engine and session responsibilities, and `ds4_cli.c` and `ds4_server.c` as interface-specific files. The provided sources do not include `ds4.h` or call sites, so this page does not claim specific exported types or functions. [AGENT.md:22](), [AGENT.md:33-37]()

Sources: [AGENT.md:22](), [AGENT.md:33-37]()

### Loading, streaming, and correctness

For the default Metal case, model loading should remain mmap-backed rather than eagerly copying the full GGUF. SSD streaming of routed experts is specified as an explicit-buffer path with fast disk reads; the guidance asks contributors to overlap loading missing experts with inference on shared experts and experts already resident in RAM, and to overlap prefill-layer loading with current-layer inference. The project’s correctness rule forbids retaining faster paths with unexplained attention, KV-cache, or logits drift. [AGENT.md:11-13]()

Sources: [AGENT.md:11-13]()

### Component map

The diagram connects project-level concepts to the identifiers used in the documented layout. It intentionally represents responsibilities rather than inferred function-level data flow. [AGENT.md:9-15](), [AGENT.md:31-43]()

**Diagram: Design principles mapped to code entities**

```mermaid
flowchart TD
    METALGOAL["Whole-model Metal graph inference"] --> CORE["ds4.c"]
    CORE --> METALRUNTIME["ds4_metal.m"]
    METALRUNTIME --> METALKERNELS["metal/*.metal"]
    CPUROLE["CPU-only reference and debug path"] --> CORE
    STREAMING["SSD streaming and routed-expert loading"] --> CORE
    STREAMING --> SSDGUIDANCE["Explicit buffers and overlapped reads"]
    INTERFACES["CLI and HTTP API"] --> CLI["ds4_cli.c"]
    INTERFACES --> SERVER["ds4_server.c"]
    INTERFACES --> APIRULE["Narrow public API; hide tensor internals"]
    APIRULE --> CORE
```

Sources: [AGENT.md:9-15](), [AGENT.md:22](), [AGENT.md:31-40]()

## Safety constraints

### Instance lock

The instance lock is intentional. `AGENT.md` warns against running multiple huge model processes concurrently, citing system stability and resource concerns. Contributors should treat this as an operational constraint rather than removing or bypassing it as a convenience. The supplied source describes the constraint but does not provide the lock’s implementation or location. [AGENT.md:26-30]()

Sources: [AGENT.md:26-30]()

### CPU-path caution

The CPU backend is for reference and debugging, not production performance. `AGENT.md` warns against large CPU inference runs on macOS because the path has previously exposed kernel VM failures with very large mappings. [AGENT.md:12](), [AGENT.md:26-29]()

Sources: [AGENT.md:12](), [AGENT.md:26-29]()

## Guidelines for contributors

### Implementation and review expectations

- Keep changes small and understandable; avoid fragile special cases, dead code, and unnecessary complexity. [AGENT.md:18]()
- Add compact, instructive comments beside implementation when model mechanics, cache lifetime, memory policy, or API orchestration are not obvious. [AGENT.md:19-21]()
- Keep public APIs narrow, and do not make CLI or server code depend on tensor internals. [AGENT.md:22]()
- Do not add permanent semantic variants behind flags; diagnostic switches are acceptable when they validate the release path. [AGENT.md:23]()
- Do not introduce C++. [AGENT.md:24]()
- Preserve correctness before speed; a speed regression is acceptable only when fixing an important correctness bug requires it. [AGENT.md:13]()

Sources: [AGENT.md:13](), [AGENT.md:18-24]()

### Testing and regression expectations

The agent guidance adds a cross-path review checklist: test normal Metal inference and its speed, test SSD streaming, consider distributed inference when relevant, and check whether CUDA could be affected. It says to ask the user before running distributed tests or requesting access to a CUDA machine. [AGENT.md:45-56]()

For performance comparisons, use the same machine, backend, model file, context sweep, power/thermal state, and background load; backend work should compare both prefill and generation throughput. The performance guide additionally recommends recording whether weights were resident, streamed, or distributed and comparing equivalent checkpoints, quantization, context, and sampling settings. [docs/PERFORMANCE.md:5-8]()

The `ds4_bench` utility is purpose-built for throughput benchmarking. It measures prefill and generation at successive context frontiers. It can snapshot sessions in memory or replay prefixes. [ds4_bench.c:7-15]()

**Diagram: `ds4-bench` execution flow**

```mermaid
graph TD
    A[Start ds4-bench] --> B{Parse Options};
    B --> C{Initialize Model and Session};
    C --> D{Loop through Context Frontiers};
    D --> E{Prefill New Interval};
    E --> F{Measure Prefill Throughput};
    F --> G{Snapshot Session (if small enough)};
    G --> H{Perform Greedy Decode};
    H --> I{Measure Generation Throughput};
    I --> J{Restore Snapshot or Replay Prefix};
    J --> D;
    D -- "No more frontiers" --> K[Output CSV Results];
    K --> L[End ds4-bench];
```

Sources: [ds4_bench.c:7-15]()

The `ds4_help.c` module provides a standardized way to print help messages for the various `ds4` binaries. It includes functions to format options, titles, and paragraphs with color coding if the output is a TTY. [ds4_help.c:1-32]() The `ds4_bench` utility uses `ds4_help_print` to display its usage information. [ds4_bench.c:107-109]()

**Diagram: `ds4_help` usage in `ds4-bench`**

```mermaid
flowchart TD
    ds4bench_main["ds4-bench main()"] --> parse_options["parse_options()"]
    parse_options --> usage["usage()"]
    usage --> ds4_help_print["ds4_help_print(fp, DS4_HELP_BENCH, topic)"]
    ds4_help_print --> help_make_colors["help_make_colors(fp)"]
    ds4_help_print --> title["title(fp, c, s)"]
    ds4_help_print --> opt["opt(fp, c, name, desc)"]
    opt --> print_colored_option_name["print_colored_option_name(fp, c, name)"]
    print_colored_option_name --> option_name_has_switch["option_name_has_switch(name)"]
    ds4_help_print --> para["para(fp, c, s)"]
```

Sources: [ds4_help.c:1-175](), [ds4_bench.c:107-109]()

The `tests/test_gpu_args_cli.sh` script performs smoke tests on CLI options for various `ds4` binaries, including `ds4-bench`. It checks if `--help` output contains expected flags like `--gpu-vram`, `--gpu-devices`, `--cuda-tensor-parallel`, `--mtp-model`, and `--dspark`. It also verifies that obsolete flags are rejected. [tests/test_gpu_args_cli.sh:1-184]()

Sources: [tests/test_gpu_args_cli.sh:1-184]()

### Reference documentation

Use the `docs/` reference guides for operational details that are outside this layout page. The supplied documents cover Metal, CUDA multi-GPU, performance and benchmarking, and coding-agent clients. The Strix Halo root document states that its setup guide moved to `docs/STRIX_HALO.md`. [docs/METAL.md:1-5](), [docs/CUDA_MULTI_GPU.md:1-3](), [docs/PERFORMANCE.md:1-3](), [docs/CLIENTS.md:1-5](), [STRIXHALO.md:1-6]()

Sources: [docs/METAL.md:1-5](), [docs/CUDA_MULTI_GPU.md:1-3](), [docs/PERFORMANCE.md:1-3](), [docs/CLIENTS.md:1-5](), [STRIXHALO.md:1-6]()

---

# Page: Supported Models and Architectures

# Supported Models and Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/QWEN38_FLASH_NEXT.md](docs/QWEN38_FLASH_NEXT.md)
- [docs/QWEN38_Q4_REGISTER_REUSE.md](docs/QWEN38_Q4_REGISTER_REUSE.md)
- [docs/SERVER.md](docs/SERVER.md)
- [ds4_deepseek41_cuda.cuh](ds4_deepseek41_cuda.cuh)
- [ds4_deepseek41_gpu.h](ds4_deepseek41_gpu.h)
- [ds4_qwen4_cuda.cuh](ds4_qwen4_cuda.cuh)
- [ds4_rocm_compat.cu](ds4_rocm_compat.cu)
- [metal/dsv41.metal](metal/dsv41.metal)
- [metal/qwen4.metal](metal/qwen4.metal)
- [rocm/ds4_rocm_glm.cuh](rocm/ds4_rocm_glm.cuh)
- [rocm/ds4_rocm_matmul.cuh](rocm/ds4_rocm_matmul.cuh)
- [rocm/ds4_rocm_q8.cuh](rocm/ds4_rocm_q8.cuh)
- [rocm/ds4_rocm_runtime.cuh](rocm/ds4_rocm_runtime.cuh)
- [tests/test_deepseek41_metal.c](tests/test_deepseek41_metal.c)
- [tests/test_glm53_kda.c](tests/test_glm53_kda.c)
- [tests/test_qwen4_kernels.c](tests/test_qwen4_kernels.c)

</details>



## Purpose and scope

This page describes the model families and architecture-specific runtime paths documented for DwarfStar (ds4). It focuses on DeepSeek V4 Flash/PRO, DeepSeek V4.1 Flash, GLM 5.2/5.3, and Qwen3.8 Flash Next, with emphasis on attention and recurrent state, specialized weights, and model-specific kernels. DwarfStar is not a general-purpose GGUF runner: supported downloads matter because other GGUFs may use unsupported tensor layouts, metadata, or quantization mixes. [docs/MODELS.md:5-15]()

Sources: [docs/MODELS.md:5-15]()

## Family overview

The families use distinct runtime representations. DeepSeek V4 uses compressed attention state; V4.1 adds Engram tables accessed from disk; and Qwen3.8 Flash Next combines recurrent and attention paths with native n-gram weights. The supplied source excerpts do not establish the requested GLM kernel and boundary details, so those are called out separately rather than inferred. [MODEL_CARD.md:23-71]()[docs/MODELS.md:46-64]()[docs/QWEN38_FLASH_NEXT.md:5-7]()

| Family | Architecture and runtime characteristics established by the supplied sources |
|---|---|
| DeepSeek V4 Flash / PRO | MoE family using compressed sparse and heavily compressed attention; 128-token raw window, compressed KV at ratios 4 and 128, selective indexer for ratio-4 layers, and mHC. |
| DeepSeek V4.1 Flash | Separate GGUF, tokenizer, and inference graph; Engram tables are read from the model file as needed, not loaded as resident tables. |
| GLM 5.2 / 5.3 | The requested KDA, mHC, pool-4 DSA indexer, and dense-to-sparse boundary are not detailed in the supplied GLM excerpts. |
| Qwen3.8 Flash Next | `qwen4exp` architecture with gated delta-net, gated GQA, block-sparse attention, hyper-connections, n-gram embeddings, MoE, and MTP. |

Sources: [MODEL_CARD.md:23-71]()[docs/MODELS.md:46-64]()[docs/QWEN38_FLASH_NEXT.md:5-7]()

## DeepSeek V4 Flash and PRO

### Compressed attention and KV state

The model card describes DeepSeek V4 attention as a combination of Compressed Sparse Attention (CSA) and Heavily Compressed Attention (HCA). In the documented DS4 layout, every layer retains a raw sliding window of the most recent 128 tokens. Older history is represented with layer-dependent compressed KV rows: layers 0–1 have only the raw window; even layers from 2 use ratio-4 compression plus indexer KV; and odd layers from 3 use ratio-128 compression without an indexer stream. A ratio of 4 or 128 means one compressed row represents that many token positions. [MODEL_CARD.md:23-43]()

At ratio-4 layers, the indexer scores older compressed rows and selects up to 512 rows when the history exceeds the configured top-k. Ratio-128 layers use the available compressed rows directly. Both paths combine older compressed history with the raw local window. The model card describes this as time-axis compression; compressed rows remain consumable by the mixed-attention computation. [MODEL_CARD.md:38-50]()

| Layer indexes | State retained | Older-history handling |
|---|---|---|
| 0, 1 | Raw 128-token KV window | None |
| Even layers from 2 | Raw window, ratio-4 compressed KV, indexer KV | Indexer selects up to 512 compressed rows |
| Odd layers from 3 | Raw window, ratio-128 compressed KV | Uses available compressed rows directly |

The model card lists 43 layers, 64 indexer heads, indexer head dimension 128, and indexer top-k 512. It identifies the reduced KV footprint at long context as a practical consequence of the compressed design. [MODEL_CARD.md:45-64]()

Sources: [MODEL_CARD.md:23-64]()

### Hyper-connections and weight representations

The DeepSeek V4 model card names Manifold-Constrained Hyper-Connections (mHC) as a family feature intended to improve signal-propagation stability across layers. It does not provide implementation-level details for the mHC computation in the supplied excerpt. [MODEL_CARD.md:66-72]()

The documented official instruct checkpoints use FP4 plus FP8 mixed precision, with FP4 for MoE expert parameters and FP8 for most other parameters. DwarfStar download recipes also offer quantized variants: for example, the Flash Q2 recipe uses IQ2_XXS gate/up experts and Q2_K down projections, while keeping other components at higher precision, including Q8 projections, shared experts, and output weights. The recipe is imatrix-calibrated. [MODEL_CARD.md:74-86]()[docs/MODELS.md:33-36]()

For the native MXFP4 Flash recipe, DwarfStar preserves the released MXFP4 routed experts rather than requantizing them. The docs describe Metal and CUDA support, with Blackwell using native FP4 matrix instructions for batched expert work; CUDA decode and other CUDA architectures use Q8 activations. [docs/MODELS.md:38-42]()

Sources: [MODEL_CARD.md:66-86]()[docs/MODELS.md:33-42]()

### Natural-language concepts to code and artifact map

The diagram connects model-card concepts to concrete names visible in the supplied code and documentation. It shows the available mapping, not an assertion that the named Engram functions implement DeepSeek V4 Flash/PRO attention. [MODEL_CARD.md:23-71]()[ds4_engram.c:19-38]()[docs/MODELS.md:33-42]()

**Diagram — DeepSeek concepts and visible code entities**

```mermaid
flowchart LR
    CSA["Compressed Sparse Attention"] --> RAW["Raw 128-token KV window"]
    CSA --> C4["Ratio-4 compressed KV"]
    C4 --> INDEX["Indexer KV and top-k 512"]
    HCA["Heavily Compressed Attention"] --> C128["Ratio-128 compressed KV"]
    MHC["Manifold-Constrained Hyper-Connections"] --> FAMILY["DeepSeek V4 family feature"]
    Q2["IQ2_XXS gate/up experts"] --> Q2RECIPE["Flash Q2 quantization recipe"]
    Q2RECIPE --> MODELS["docs/MODELS.md"]
    ENG["ds4_engram_layout_valid"] --> ENGRAM["ds4_engram.c"]
    ENGRAM --> EHASH["ds4_engram_hash"]
    ENGRAM --> EREAD["ds4_engram_read"]
```

Sources: [MODEL_CARD.md:23-71]()[docs/MODELS.md:33-42]()[ds4_engram.c:19-38]()[ds4_engram.c:45-86]()[ds4_engram.c:171-181]()

## DeepSeek V4.1 Flash

### Separate model path and disk-only Engram tables

V4.1 Flash is not interchangeable with V4 Flash: it has its own GGUF, tokenizer, and inference graph, and its DSpark support files are not interchangeable with V4 Flash support files. The model documentation describes Q2, Q4, and MXFP4 variants, and states that each includes 189 GiB of Engram tables. Those tables are read from the model file as needed in every mode; they are never loaded as a resident table. The documentation recommends keeping the GGUF on a fast local SSD. [docs/MODELS.md:46-64]()

The Engram implementation exposes several concrete stages:

1. `ds4_engram_layout_valid` checks the token map, compressed vocabulary bounds, multipliers, prime values, and per-layer row totals. [ds4_engram.c:19-39]()
2. `ds4_engram_hash` maps tokens through `token_map`, maintains rolling `ds4_engram_history`, applies mask handling, and generates row indexes using per-layer multipliers and prime ranges. [ds4_engram.c:41-85]()
3. `ds4_engram_table_open` opens the GGUF read-only, validates the requested byte range against the file size, and configures random-access hints where available. [ds4_engram.c:88-120]()
4. `ds4_engram_read` checks requested row indexes and reads the corresponding table rows from the file. [ds4_engram.c:171-181]()

This is a file-backed lookup path rather than a conventional preload of the whole embedding table. The documented 189 GiB table size and the implementation’s file-offset reads explain why local SSD access is a runtime requirement for this model family. [docs/MODELS.md:60-64]()[ds4_engram.c:88-112]()[ds4_engram.c:128-141]()

Sources: [docs/MODELS.md:46-64]()[ds4_engram.c:19-39]()[ds4_engram.c:41-85]()[ds4_engram.c:88-120]()[ds4_engram.c:128-141]()[ds4_engram.c:171-181]()

### Model file and execution constraints

The docs list the V4.1 Q2, Q4, and MXFP4 artifacts and distinguish main-weight size from total file size. They describe Metal text and vision inference, CUDA text inference in specified configurations, and ROCm single-host text inference with SSD streaming. V4.1 vision requires Metal; pipeline execution is not implemented for V4.1. [docs/MODELS.md:48-58]()[docs/MODELS.md:110-121]()

The V4.1 download documentation also describes its MXFP4 artifact as a merged file with page-aligned Engram tables, restored to the expected 16 KiB alignment. This packaging requirement is part of the model’s file layout, not a change to the Engram lookup contract. [docs/MODELS.md:93-108]()

The `ds4_deepseek41_gpu.h` header defines the `ds4_v41_activation_format` enum, which specifies the activation and cache formats for V4.1. These include `DS4_V41_BF16`, `DS4_V41_FP8_E8M0`, `DS4_V41_FP4_E8M0`, and `DS4_V41_FP4_E4M3`. [ds4_deepseek41_gpu.h:18-23]()
The header also declares several GPU functions specific to V4.1, such as `ds4_gpu_dsv41_router_one` for single-token routing, `ds4_gpu_dsv41_router_rows` for batch routing, `ds4_gpu_dsv41_matmul_f32_rows` for matrix multiplication, and `ds4_gpu_dsv41_quantize` for activation quantization. [ds4_deepseek41_gpu.h:25-40]()
The `dsv41.metal` Metal shader implements the `kernel_dsv41_quantize` function, which performs BF16, FP8, and FP4 quantization based on the `mode` argument. [metal/dsv41.metal:137-161]()
The `ds4_deepseek41_cuda.cuh` file provides CUDA implementations for V4.1 specific operations, including `dsv41_bf16_kernel` for BF16 rounding and `dsv41_quantize_kernel` for FP8/FP4 quantization. [ds4_deepseek41_cuda.cuh:79-119]()

Sources: [docs/MODELS.md:48-58]()[docs/MODELS.md:93-108]()[docs/MODELS.md:110-121]()[ds4_deepseek41_gpu.h:18-40]()[metal/dsv41.metal:137-161]()[ds4_deepseek41_cuda.cuh:79-119]()

### Natural-language concepts to code and artifact map

**Diagram — V4.1 Engram data flow and code entities**

```mermaid
flowchart LR
    TOKENS["Input token IDs"] --> HASH["ds4_engram_hash"]
    LAYOUT["ds4_engram_layout"] --> VALID["ds4_engram_layout_valid"]
    LAYOUT --> HASH
    HASH --> ROWS["Hashed row indexes"]
    FILE["V4.1 GGUF on local SSD"] --> OPEN["ds4_engram_table_open"]
    OPEN --> TABLE["ds4_engram_table"]
    ROWS --> READ["ds4_engram_read"]
    TABLE --> READ
    READ --> OUT["Decoded Engram values"]
    V41["DeepSeek V4.1 Flash"] --> GGUF["Dedicated V4.1 GGUF and inference graph"]
    GGUF --> FILE
    V41 --> ACT_FORMAT["ds4_v41_activation_format"]
    ACT_FORMAT --> QUANT_GPU["ds4_gpu_dsv41_quantize"]
    QUANT_GPU --> METAL_KERN["kernel_dsv41_quantize (Metal)"]
    QUANT_GPU --> CUDA_KERN["dsv41_quantize_kernel (CUDA)"]
```

The function names and data structures in the diagram are defined or used in the cited Engram implementation. The family-specific file and residency constraints come from the model documentation. [ds4_engram.c:19-39]()[ds4_engram.c:41-85]()[ds4_engram.c:88-120]()[ds4_engram.c:171-181]()[docs/MODELS.md:46-64]()

Sources: [ds4_engram.c:19-39]()[ds4_engram.c:41-85]()[ds4_engram.c:88-120]()[ds4_engram.c:171-181]()[docs/MODELS.md:46-64]()[ds4_deepseek41_gpu.h:18-23]()[ds4_deepseek41_gpu.h:38-40]()[metal/dsv41.metal:137-161]()[ds4_deepseek41_cuda.cuh:79-119]()

## GLM 5.2 and GLM 5.3

The requested GLM architecture topics are KDA recurrent attention, mHC, a pool-4 DSA indexer, and a dense-to-sparse boundary. The supplied excerpts identify GLM model download targets, but do not include the relevant GLM model documentation, runtime implementation, layer metadata, or kernel definitions. Consequently, this page cannot responsibly specify the GLM state layout, recurrence update, indexer inputs or selection procedure, boundary layer, or corresponding code entities. [download_model.sh:4-7]()[download_model.sh:29-39]()

The available downloader excerpt does establish that separate targets exist for GLM 5.2 and GLM 5.3 artifacts, including GLM 5.3 Flash Q2, Q4, and FP8 files, plus a GLM 5.3 vision encoder. Artifact names alone do not establish which architecture paths or kernels those files exercise. [download_model.sh:29-39]()

The `rocm/ds4_rocm_glm.cuh` file provides ROCm kernels for GLM-5.x models. It defines helper functions for cache loading (`glm_rocm_cache_load`) and storing (`glm_rocm_cache_store`) for both FP16 and FP32 formats. [rocm/ds4_rocm_glm.cuh:5-20]() It also includes `glm_rocm_rope_pair` and `glm_rocm_rotated_cache_rope_pair` for RoPE calculations, incorporating parameters like `freq_base`, `freq_scale`, `ext_factor`, and `attn_factor`. [rocm/ds4_rocm_glm.cuh:34-77]() The file also contains utility functions for vector operations (`glm_rocm_load4_f32`, `glm_rocm_store4_f32`, `glm_rocm_dot4`) and Q8_0 quantization dot products (`glm_rocm_q8_0_dot_row`). [rocm/ds4_rocm_glm.cuh:79-111]()

| Requested detail | What can be established from the supplied excerpts |
|---|---|
| KDA recurrent attention | Not described in the available GLM source excerpts. |
| mHC | Not described for GLM in the available excerpts. |
| Pool-4 DSA indexer | Not described in the available excerpts. |
| Dense-to-sparse boundary | No layer boundary or dispatch rule is shown. |
| GLM artifacts | GLM 5.2 and GLM 5.3 download target names are present. |
| ROCm GLM kernels | `rocm/ds4_rocm_glm.cuh` provides cache, RoPE, and Q8_0 dot product kernels for GLM-5.x. |

Sources: [download_model.sh:4-7]()[download_model.sh:29-39]()[rocm/ds4_rocm_glm.cuh:5-111]()

## Qwen3.8 Flash Next

### Architecture and model data

Qwen3.8 Flash Next uses the `qwen4exp` GGUF architecture and a dedicated Metal/CUDA graph. Its documented components are gated delta-net, gated GQA, block-sparse attention, hyper-connections, n-gram embeddings, MoE, and MTP. [docs/QWEN38_FLASH_NEXT.md:5-7]()

The Q2 and Q4 downloads each package the main model, MTP weights, and original BF16 n-grams in one GGUF. The n-gram table is 95.37 GiB and stays on disk: runtime reads selected rows directly from the GGUF without mapping or preloading the table. The docs require a fast local SSD and state that no sidecar or n-gram option is needed. [docs/QWEN38_FLASH_NEXT.md:17-27]()

The documented quantization differs by variant: Q2 uses IQ2_XXS gate/up experts and Q2_K down projections padded from 640 to 768 columns; Q4 uses calibrated Q4_K gate/up and MXFP4 down experts. The Q2 recipe is calibrated with an imatrix. [docs/QWEN38_FLASH_NEXT.md:29-33]()

### Kernel organization and data flow

The Metal kernel file groups Qwen4 operations by model path: hyper-connection mixing and combining, gated delta-net convolution and scan, gated normalization, PLE n-gram gate and dilated convolution, softmax top-k routing, QSA indexer, gated GQA attention, expert matmuls, and MTP input. The file documents f32 transients and an f32 GDN recurrent state laid out as `[head][dv][dk]`. [metal/qwen4.metal:1-6]()

The shown hyper-connection normalization kernel, `kernel_qwen4_hc_norm`, normalizes a stream chunk, applies `gamma`, and computes partial injection-row dot products. Its input and output buffers include the stream tensor `R`, normalized `xn`, and `inj_part`; the kernel uses chunked work and exposes f16, f32, and q8 weight instances. [metal/qwen4.metal:32-41]()[metal/qwen4.metal:65-81]()[metal/qwen4.metal:101-130]()

The CUDA model-specific header is `ds4_qwen4_cuda.cuh`. Its visible attention-preparation path includes Q/K and indexer preparation, RoPE application, and KV writes; `block_key` forms a block key from a configurable ratio of index keys; and `idx_score` masks blocks that are not yet visible before scoring. The header states it is included by `ds4_cuda.cu` so model residency, streams, and temporary allocations share the CUDA runtime lifetime. [ds4_qwen4_cuda.cuh:1-5]()[ds4_qwen4_cuda.cuh:41-75]()[ds4_qwen4_cuda.cuh:77-108]()

Sources: [docs/QWEN38_FLASH_NEXT.md:5-7]()[docs/QWEN38_FLASH_NEXT.md:17-33]()[metal/qwen4.metal:1-6]()[metal/qwen4.metal:32-41]()[metal/qwen4.metal:65-81]()[metal/qwen4.metal:101-130]()[ds4_qwen4_cuda.cuh:1-5]()[ds4_qwen4_cuda.cuh:41-108]()

### Native n-grams and recurrent state

Qwen3.8’s n-gram embeddings are native to the packaged GGUF: the model includes the original BF16 n-grams, while the table remains on disk and selected rows are fetched directly. This differs from a separately downloaded sidecar table or a resident embedding array. [docs/QWEN38_FLASH_NEXT.md:17-27]()

The documented Metal path keeps GDN recurrent state and attention caches per session during native session batching; n-gram convolution history also remains per session. Work that only reads weights can be shared across the batch, and the sessions share a prefill workspace. [docs/QWEN38_FLASH_NEXT.md:51-57]()

Disk KV checkpoints include recurrent state. When rewound to an earlier position, the retained prefix is replayed on the next evaluation. This makes the recurrent state part of session persistence semantics rather than a stateless per-token kernel temporary. [docs/QWEN38_FLASH_NEXT.md:67-70]()

Sources: [docs/QWEN38_FLASH_NEXT.md:17-27]()[docs/QWEN38_FLASH_NEXT.md:51-57]()[docs/QWEN38_FLASH_NEXT.md:67-70]()

### Natural-language concepts to code and artifact map

**Diagram — Qwen3.8 architecture concepts and kernel entities**

```mermaid
flowchart LR
    QWEN["Qwen3.8 Flash Next"] --> ARCH["qwen4exp GGUF architecture"]
    ARCH --> METAL["metal/qwen4.metal"]
    ARCH --> CUDA["ds4_qwen4_cuda.cuh"]
    METAL --> HC["kernel_qwen4_hc_norm"]
    METAL --> GDN["Gated delta-net kernels"]
    METAL --> PLE["PLE n-gram gate and dilated convolution"]
    METAL --> QSA["QSA indexer and gated GQA attention"]
    METAL --> EXPERT["Routed and dense expert matmuls"]
    METAL --> MTP["MTP input"]
    GGUF["Qwen GGUF"] --> NGRAM["Original BF16 n-gram table"]
    NGRAM --> SSD["Disk row reads"]
    CUDA --> PREP["attn_prep"]
    CUDA --> BLOCK["block_key"]
    CUDA --> SCORE["idx_score"]
```

The architecture, file names, and function names shown are identified in the Qwen model documentation and kernel excerpts. The disk-only n-gram path is documented separately from the Metal/CUDA kernel groupings. [docs/QWEN38_FLASH_NEXT.md:5-7]()[docs/QWEN38_FLASH_NEXT.md:17-27]()[metal/qwen4.metal:1-6]()[metal/qwen4.metal:65-81]()[ds4_qwen4_cuda.cuh:41-108]()

Sources: [docs/QWEN38_FLASH_NEXT.md:5-7]()[docs/QWEN38_FLASH_NEXT.md:17-27]()[metal/qwen4.metal:1-6]()[metal/qwen4.metal:65-81]()[ds4_qwen4_cuda.cuh:41-108]()

## Model-family implementation boundaries

These architectures should not be treated as interchangeable GGUF variants. DwarfStar documents explicit family-specific formats and graphs: V4.1 requires its own GGUF, tokenizer, and inference graph; Qwen3.8 uses `qwen4exp` with a dedicated Metal/CUDA graph; and the general model guide warns that arbitrary GGUF layouts, metadata, and quantization mixes may be unsupported. [docs/MODELS.md:5-15]()[docs/MODELS.md:46-52]()[docs/QWEN38_FLASH_NEXT.md:5-7]()

A practical selection rule is therefore to use the family’s named download target and matching auxiliary artifacts rather than assuming that a compatible filename or common GGUF container implies runtime compatibility. Examples include V4.1’s separate vision encoder and Engram-bearing GGUF, and Qwen3.8’s integrated n-gram table plus optional vision encoder. [docs/MODELS.md:60-64]()[docs/MODELS.md:129-141]()[docs/QWEN38_FLASH_NEXT.md:17-27]()[docs/QWEN38_FLASH_NEXT.md:98-106]()

Sources: [docs/MODELS.md:5-15]()[docs/MODELS.md:46-52]()[docs/MODELS.md:60-64]()[docs/MODELS.md:129-141]()[docs/QWEN38_FLASH_NEXT.md:5-7]()[docs/QWEN38_FLASH_NEXT.md:17-27]()[docs/QWEN38_FLASH_NEXT.md:98-106]()

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4.c](ds4.c)
- [ds4.h](ds4.h)
- [ds4_metal.m](ds4_metal.m)
- [ds4_server.c](ds4_server.c)
- [tests/ds4_test.c](tests/ds4_test.c)

</details>



## Purpose and Scope

The core engine is the boundary between model execution and the applications that use it. `ds4_engine` represents a loaded model; `ds4_session` represents a mutable inference timeline. Callers provide full token prefixes, and the session API can reuse, extend, or rebuild its inference state without exposing tensor internals to CLI or HTTP code. [ds4.h:11-17]()

This page maps that boundary to the major engine subsystems. It stays at overview level; implementation and API details are covered by the linked child pages. Sources: [ds4.h:11-17]()

## Engine and Session Architecture

The public header declares `ds4_engine` and `ds4_session` as opaque types. Engine options gather model paths, backend and context settings, optional MTP and DSpark settings, SSD-streaming controls, vision input, and distributed or tensor-parallel configuration. The engine is opened through `ds4_engine_open`; the public API describes each session as owning its live KV cache and logits. [ds4.h:63-66](), [ds4.h:127-179](), [ds4.h:223-223](), [ds4.h:13-17]()

At a high level, the engine holds model-level configuration and resources, while sessions hold per-timeline inference state. Model loading, tokenization, GPU execution, persistence, and optional acceleration features fit around this division rather than requiring frontends to manage tensors directly. [ds4.h:11-17](), [ds4.c:5-15](), [ds4_gpu.h:13-21]()

**Diagram: Natural-Language Roles Mapped to Public Code Entities**

```mermaid
graph TD
    App["Application or frontend"] --> Engine["ds4_engine"]
    Engine --> Options["ds4_engine_options"]
    App --> Session["ds4_session"]
    Session --> Sync["ds4_session_sync"]
    Engine --> ModelPath["model_path"]
    Options --> Backend["ds4_backend"]
```

Sources: [ds4.h:11-17](), [ds4.h:19-23](), [ds4.h:63-64](), [ds4.h:127-179]()

**Diagram: Engine Options Mapped to Layered Subsystems**

```mermaid
graph LR
    Options["ds4_engine_options"] --> Loading["model_path"]
    Options --> Speculation["mtp_path and dspark"]
    Options --> Vision["vision_path"]
    Options --> Streaming["ssd_streaming"]
    Options --> Distributed["distributed"]
    Options --> TP["tp"]
    Loading --> Engine["ds4_engine"]
    Engine --> Session["ds4_session"]
    Session --> State["KV cache and logits"]
```

Sources: [ds4.h:13-17](), [ds4.h:127-179]()

For the exported types and functions, see [Public API (ds4.h)](#2.1).

## Public API Boundary

`ds4.h` defines the public engine boundary and describes its purpose: keep CLI and HTTP consumers independent of tensor internals. The API includes backend and thinking-mode enums, engine and session types, engine configuration, callbacks, and data structures for vision embeddings, context-memory estimates, snapshots, and session payload files. [ds4.h:11-17](), [ds4.h:19-45](), [ds4.h:63-75](), [ds4.h:181-221]()

The API’s central state-management contract is that callers provide full token prefixes and `ds4_session_sync()` manages reuse, extension, or rebuilding of session graph state. The header also exposes options that connect the engine to SSD streaming, speculative decoding, vision, distributed execution, and tensor parallelism. [ds4.h:13-17](), [ds4.h:134-179]()

For the complete exported API reference, see [Public API (ds4.h)](#2.1).

Sources: [ds4.h:11-17](), [ds4.h:19-45](), [ds4.h:63-75](), [ds4.h:134-179](), [ds4.h:181-221]()

## Model Loading and Tokenizer

`ds4.c` describes a deliberately vertical engine implementation: it owns GGUF loading, fixed DeepSeek V4 tensor layouts, CPU reference kernels, the whole-model Metal graph driver, and tokenizer wiring. Its loader parses GGUF metadata and the tensor directory while leaving tensor data in the mapped file and operating-system page cache until needed. [ds4.c:5-15]()

The public options provide the model path and the engine entry point; model-family shape validation, tokenizer behavior, and inference details belong to the loader implementation. For those details, see [Model Loading and Tokenizer (ds4.c)](#2.2). [ds4.h:127-138](), [ds4.h:223-223]()

Sources: [ds4.c:5-15](), [ds4.h:127-138](), [ds4.h:223-223]()

## Sessions, KV Cache, and Persistence

A session is one mutable inference timeline. The public API describes it as owning live KV state and logits, with callers supplying complete token prefixes so `ds4_session_sync()` can reuse, extend, or rebuild graph state. This establishes the session as the ownership boundary for ongoing prompt and generation state. [ds4.h:11-17]()

The public header also defines data types for context-memory estimates, session snapshots, and payload files. Prefix matching, rewind and invalidation behavior, KV memory tiers, and disk-cache policy are covered in [Sessions, KV Cache and Persistence](#2.3). [ds4.h:202-221]()

Sources: [ds4.h:11-17](), [ds4.h:202-221]()

## SSD Streaming and Engram

SSD streaming is configured through engine options, including cache sizing, full-layer and preload controls, and flags for streaming behavior. The public header includes `ds4_ssd.h`, placing the SSD interface alongside the engine API. [ds4.h:9-9](), [ds4.h:142-163]()

Engram is included by the engine implementation, alongside distributed, image, and tensor-parallel interfaces. For the expert cache, streaming hotlists, Engram storage, and tuning guidance, see [SSD Streaming and Engram](#2.5). [ds4.c:44-49]()

Sources: [ds4.h:9-9](), [ds4.h:142-163](), [ds4.c:44-49]()

## Speculative Decoding

Speculative-decoding configuration is part of `ds4_engine_options`: it includes an MTP model path and draft controls, as well as DSpark enablement and confidence-related settings. These options let a frontend configure the feature without depending on its internal runtime structures. [ds4.h:131-160]()

The distinctions between MTP draft heads and DSpark, along with verifier behavior and acceptance semantics, are covered in [Speculative Decoding: MTP and DSpark](#2.6).

Sources: [ds4.h:131-160]()

## Vision and Multimodal Support

The engine options include a vision-model path, and the public API defines `ds4_vision_embedding` and `ds4_vision_span` for representing image-derived embeddings and their placement in a token sequence. The engine implementation includes the image interface. [ds4.h:131-136](), [ds4.h:181-198](), [ds4.c:44-49]()

For image processing, vision encoders, and server-side image paths, see [Vision and Multimodal Support](#2.7).

Sources: [ds4.h:131-136](), [ds4.h:181-198](), [ds4.c:44-49]()

## Distributed Inference and Tensor Parallelism

The public API represents distributed execution with `ds4_distributed_options`, including coordinator/worker roles, layer assignments, connection settings, and prefill controls. Tensor parallelism is configured separately through `ds4_tp_options`, with leader/worker roles and transport selection. Both configurations are grouped in `ds4_engine_options`. [ds4.h:71-96](), [ds4.h:98-129](), [ds4.h:177-179]()

The engine implementation includes both `ds4_distributed.h` and `ds4_tp.h`. Their runtime, transport, and deployment details are covered in [Distributed Inference and Tensor Parallelism](#2.4). [ds4.c:44-49]()

**Diagram: Distributed Configuration Mapped to Code Entities**

```mermaid
graph TD
    Options["ds4_engine_options"] --> DistributedOptions["ds4_distributed_options"]
    Options --> TPOptions["ds4_tp_options"]
    DistributedOptions --> Role["ds4_distributed_role"]
    DistributedOptions --> Layers["ds4_distributed_layers"]
    TPOptions --> TPRole["ds4_tp_role"]
    TPOptions --> Transport["ds4_tp_transport"]
    Engine["ds4.c"] --> DistributedHeader["ds4_distributed.h"]
    Engine --> TPHeader["ds4_tp.h"]
```

Sources: [ds4.h:71-96](), [ds4.h:98-129](), [ds4.h:177-179](), [ds4.c:44-49]()

## Child Pages

- [Public API (ds4.h)](#2.1) — Exported engine and session types, functions, and data structures.
- [Model Loading and Tokenizer (ds4.c)](#2.2) — GGUF loading, tokenizer, model shapes, and CPU inference.
- [Sessions, KV Cache and Persistence](#2.3) — Session synchronization, KV state, snapshots, and persistence.
- [Distributed Inference and Tensor Parallelism](#2.4) — Coordinator/worker execution and tensor-parallel transport.
- [SSD Streaming and Engram](#2.5) — Streaming model weights, expert caching, and Engram storage.
- [Speculative Decoding: MTP and DSpark](#2.6) — Drafting, verification, and speculative acceptance.
- [Vision and Multimodal Support](#2.7) — Vision embeddings, image handling, and encoder paths.

Sources: [ds4.h:127-179](), [ds4.h:181-221](), [ds4.c:44-49]()

---

# Page: Public API (ds4.h)

# Public API (ds4.h)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4.h](ds4.h)
- [ds4_server.c](ds4_server.c)
- [tests/ds4_test.c](tests/ds4_test.c)

</details>



## Purpose and scope

`ds4.h` is the public boundary between the inference engine and callers such as the CLI and server. It keeps callers independent of tensor internals: `ds4_engine` represents the loaded model and configuration, while `ds4_session` represents a mutable inference timeline that owns live KV state and logits. Callers provide token prefixes to `ds4_session_sync()`, which can reuse, extend, or rebuild session state. [ds4.h:11-17]()

This page references the public types and functions declared in `ds4.h`, covering engine and session lifecycle, token and chat helpers, inference and sampling, thinking modes, vision embeddings, context-memory estimates, and session persistence. [ds4.h:19-31](), [ds4.h:47-221](), [ds4.h:223-675]()

Sources: [ds4.h:11-17](), [ds4.h:19-31](), [ds4.h:47-221](), [ds4.h:223-675]()

## Engine lifecycle and configuration

`ds4_engine` is opaque to callers. Open it with an options structure, use it to create sessions and perform model-level operations, then close it when finished. The header declares `ds4_engine_open()` as the primary construction entry point. [ds4.h:63-64](), [ds4.h:223-223]()

### Public types

| Type | Purpose |
|---|---|
| `ds4_backend` | Selects `DS4_BACKEND_METAL`, `DS4_BACKEND_CUDA`, or `DS4_BACKEND_CPU`. [ds4.h:19-23]() |
| `ds4_engine` | Opaque handle for the loaded model and engine configuration. [ds4.h:63-64]() |
| `ds4_engine_options` | Model, backend, execution, memory, speculative-decoding, steering, distributed, and tensor-parallel configuration passed to engine creation. [ds4.h:131-179]() |
| `ds4_distributed_role`, `ds4_distributed_layers`, `ds4_distributed_options` | Describe distributed coordinator/worker role, layer range, network endpoints, prefill controls, activation precision, and debugging options. [ds4.h:71-96]() |
| `ds4_tp_role`, `ds4_tp_transport`, `ds4_tp_options` | Describe tensor-parallel role and transport, connection details, RDMA configuration, GLM token prefill, and state-hash debugging. [ds4.h:98-129]() |

`ds4_engine_options` includes paths for the main model, MTP model, and vision model; backend and thread settings; context and prefill controls; MTP and DSpark configuration; steering and expert-profile paths; SSD-streaming settings; quality and warm-weight flags; distributed and TP sub-options; and model-slice and placement hints. [ds4.h:131-179]()

The API also declares `ds4_engine_create_with_gpu_config()` as a multi-GPU pipeline-placement entry point. Its comment says a `NULL` GPU configuration is back-compatible with `ds4_engine_open()` and produces identical engine state. [ds4.h:225-231]()

### Engine functions

| Function | Role |
|---|---|
| `ds4_engine_open()` | Opens an engine using `ds4_engine_options`. [ds4.h:223-223]() |
| `ds4_engine_create_with_gpu_config()` | Opens an engine with optional multi-GPU placement configuration. [ds4.h:225-231]() |
| `ds4_engine_close()` | Releases engine resources. [ds4.h:232-232]() |
| `ds4_engine_summary()` | Reports model summary information. [ds4.h:233-233]() |
| `ds4_engine_vocab_size()` | Returns the model vocabulary size. [ds4.h:234-234]() |
| `ds4_engine_prefill_chunk()` | Returns the configured prefill chunk size. [ds4.h:235-235]() |
| `ds4_engine_power()` / `ds4_engine_set_power()` | Reads or changes the engine power setting. [ds4.h:236-237]() |
| `ds4_engine_model_name()` | Returns the loaded model name. [ds4.h:238-238]() |
| `ds4_engine_layer_count()` | Returns the model layer count. [ds4.h:239-239]() |

### Engine configuration data flow

**From caller options to engine and session**

```mermaid
flowchart LR
    Caller["Caller"]
    Options["ds4_engine_options"]
    Open["ds4_engine_open()"]
    Engine["ds4_engine"]
    Session["ds4_session"]
    Sync["ds4_session_sync()"]
    Caller --> Options
    Options --> Open
    Open --> Engine
    Engine --> Session
    Session --> Sync
```

Sources: [ds4.h:11-17](), [ds4.h:63-64](), [ds4.h:131-179](), [ds4.h:223-231]()

## Session management and KV cache

A `ds4_session` is an opaque, mutable inference timeline. The public contract says callers provide full token prefixes to `ds4_session_sync()`; the session can reuse matching state, extend it, or rebuild it. The session owns live KV cache and logits. [ds4.h:13-17](), [ds4.h:63-64]()

### Session lifecycle and state access

| Function | Role |
|---|---|
| `ds4_session_create()` | Creates a session for an engine and context size. [ds4.h:303-303]() |
| `ds4_session_close()` | Releases session-owned resources. [ds4.h:304-304]() |
| `ds4_session_context_size()` | Returns the session context capacity. [ds4.h:305-305]() |
| `ds4_session_tokens_count()` / `ds4_session_get_tokens()` | Read the current token count and token sequence. [ds4.h:306-307]() |
| `ds4_session_get_last_token()` | Reads the last token. [ds4.h:308-308]() |
| `ds4_session_get_last_token_text()` | Reads the text representation of the last token. [ds4.h:309-309]() |
| `ds4_session_get_last_token_score()` | Reads the last token score. [ds4.h:310-310]() |
| `ds4_session_get_last_token_logprob()` / `ds4_session_get_last_token_logit()` | Read the last token’s log-probability or logit. [ds4.h:311-313]() |
| `ds4_session_get_last_token_id()` | Reads the last token ID. [ds4.h:312-312]() |
| `ds4_session_get_last_token_is_tool_call()` | Checks whether the last token belongs to a tool call. [ds4.h:314-314]() |
| `ds4_session_get_last_token_is_tool_call_end()` | Checks whether the last token marks a tool-call end. [ds4.h:315-315]() |
| `ds4_session_get_last_token_is_tool_call_start()` | Checks whether the last token marks a tool-call start. [ds4.h:316-316]() |
| `ds4_session_get_last_token_is_tool_call_name()` | Checks whether the last token is part of a tool-call name. [ds4.h:317-317]() |
| `ds4_session_sync()` | Synchronizes session state against a supplied full token prefix. [ds4.h:318-318]() |
| `ds4_session_invalidate()` / `ds4_session_rewind()` | Invalidate state or move the timeline back. [ds4.h:334-335]() |

Progress and cancellation are caller-controlled through `ds4_session_progress_fn` and `ds4_session_cancel_fn`, registered with the corresponding session callback setters. `DS4_SESSION_SYNC_INTERRUPTED` is the declared interrupted-sync result value. [ds4.h:66-70](), [ds4.h:319-320]()

### Session synchronization data flow

**Natural-language prompt to session timeline**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Prompt["Prompt text"]
    end
    subgraph "Code Entity Space"
        Tokenize["ds4_tokenize_text()"]
        Tokens["ds4_tokens"]
        Sync["ds4_session_sync()"]
        Session["ds4_session"]
        KV["Session KV cache and logits"]
    end
    Prompt --> Tokenize
    Tokenize --> Tokens
    Tokens --> Sync
    Sync --> Session
    Session --> KV
```

The header defines `ds4_tokens` as a dynamic integer vector and documents the session as the owner of live KV state and logits; `ds4_session_sync()` is the API boundary for aligning that state with the caller’s token prefix. [ds4.h:13-17](), [ds4.h:47-51](), [ds4.h:318-318]()

Sources: [ds4.h:13-17](), [ds4.h:47-51](), [ds4.h:63-70](), [ds4.h:303-335]()

## Tokenization and chat encoding

The token API converts between text and token IDs, manages token vectors, renders chat templates, and identifies tool-call markers. `ds4_tokens` exposes an integer buffer `v`, current `len`, and allocated `cap`. [ds4.h:47-51]()

### Token and chat helpers

| Function | Role |
|---|---|
| `ds4_tokenize_text()` | Converts text to token IDs. [ds4.h:286-286]() |
| `ds4_tokens_free()` | Releases a token vector’s storage. [ds4.h:287-287]() |
| `ds4_tokens_to_text()` / `ds4_tokens_to_text_len()` | Convert token vectors to text, optionally bounded by length. [ds4.h:288-289]() |
| `ds4_tokens_to_text_with_cb()` / `ds4_tokens_to_text_with_cb_len()` | Emit decoded token text through a callback, with an optional length bound. [ds4.h:290-291]() |
| `ds4_tokens_append()` / `ds4_tokens_append_token()` | Append a token vector or individual token. [ds4.h:292-293]() |
| `ds4_tokens_trim()` | Trims tokens from the vector. [ds4.h:294-294]() |
| `ds4_chat_template_render()` | Renders a chat-template prompt. [ds4.h:295-295]() |
| `ds4_chat_append_message()` | Appends a role/message pair using chat encoding. [ds4.h:296-296]() |
| `ds4_token_text()` | Converts an individual token ID to text. [ds4.h:298-298]() |
| `ds4_token_is_tool_call_start()` / `ds4_token_is_tool_call_end()` | Test tool-call boundary tokens. [ds4.h:299-300]() |
| `ds4_token_is_tool_call_name()` / `ds4_token_is_tool_call()` | Test tool-call name and general tool-call tokens. [ds4.h:301-302]() |

### Text-to-token mapping

**Natural-language chat message to encoded tokens**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Message["Role and message text"]
    end
    subgraph "Code Entity Space"
        Append["ds4_chat_append_message()"]
        Render["ds4_chat_template_render()"]
        Tokenize["ds4_tokenize_text()"]
        TokenVector["ds4_tokens"]
        Decode["ds4_tokens_to_text_with_cb()"]
    end
    Message --> Append
    Append --> Render
    Render --> Tokenize
    Tokenize --> TokenVector
    TokenVector --> Decode
```

Sources: [ds4.h:47-51](), [ds4.h:286-302]()

## Thinking modes

`ds4_think_mode` defines named modes `DS4_THINK_NONE`, `DS4_THINK_HIGH`, `DS4_THINK_MAX`, `DS4_THINK_LOW`, and `DS4_THINK_MEDIUM`. The header notes that `LOW` corresponds to Qwen3.8 reasoning effort low/medium; other models render those values as `HIGH`. Explicit numeric effort is separated from the stable named-mode values by `DS4_THINK_LEVEL_BASE`, defined as `1000`. [ds4.h:25-34]()

Sessions expose setters and getters for the current thinking mode, and a getter for tokens in the last thinking block. [ds4.h:321-323]()

| API | Role |
|---|---|
| `ds4_session_set_think_mode()` | Sets the session thinking mode. [ds4.h:321-321]() |
| `ds4_session_get_think_mode()` | Reads the current thinking mode. [ds4.h:322-322]() |
| `ds4_session_get_think_block_tokens()` | Retrieves tokens from the last thinking block. [ds4.h:323-323]() |
| `ds4_think_max_min_context()` | Reports the minimum context requirement associated with maximum thinking mode. [ds4.h:240-242]() |

Sources: [ds4.h:25-34](), [ds4.h:240-242](), [ds4.h:321-323]()

## Inference, sampling, and speculative decoding

The session API exposes evaluation, greedy selection, stochastic sampling, candidate-score inspection, and speculative evaluation variants. `ds4_token_score` contains a token ID, logit, and log-probability. The public defaults are temperature `1.0`, top-p `1.0`, and min-p `0.05`. [ds4.h:53-61]()

### Sampling and evaluation functions

| Function | Role |
|---|---|
| `ds4_session_eval()` | Evaluates the session for the next-token distribution. [ds4.h:325-325]() |
| `ds4_session_argmax()` | Selects the highest-logit token. [ds4.h:324-324]() |
| `ds4_session_sample()` | Samples using caller-provided sampling controls. [ds4.h:326-326]() |
| `ds4_session_top_logprobs()` | Retrieves top token candidates and their scores. [ds4.h:327-327]() |
| `ds4_session_eval_speculative()` | Performs speculative evaluation. [ds4.h:328-328]() |
| `ds4_session_eval_speculative_with_cb()` | Speculative evaluation with token callback. [ds4.h:329-329]() |
| `ds4_session_eval_speculative_argmax()` | Speculative evaluation with greedy token selection. [ds4.h:330-330]() |
| `ds4_session_eval_speculative_argmax_with_cb()` | Greedy speculative evaluation with callback. [ds4.h:331-331]() |
| `ds4_session_eval_speculative_sample()` | Speculative evaluation with sampling. [ds4.h:332-332]() |
| `ds4_session_eval_speculative_sample_with_cb()` | Sampled speculative evaluation with callback. [ds4.h:333-333]() |

`ds4_token_emit_fn` is the token-emission callback type, and `ds4_generation_done_fn` represents a generation-completion callback. [ds4.h:199-200]()

The engine options include MTP model path and draft-token and margin controls, as well as DSpark enablement, strictness, exact-sampling, and confidence-threshold settings. These fields configure engine-level speculative-decoding behavior; the session API exposes the evaluation entry points. [ds4.h:131-160](), [ds4.h:328-333]()

**Evaluation and token selection**

```mermaid
flowchart LR
    Session["ds4_session"]
    Eval["ds4_session_eval()"]
    Scores["ds4_token_score"]
    Select["ds4_session_argmax() or ds4_session_sample()"]
    Spec["ds4_session_eval_speculative*()"]
    Emit["ds4_token_emit_fn"]
    Session --> Eval
    Eval --> Scores
    Scores --> Select
    Session --> Spec
    Spec --> Emit
```

Sources: [ds4.h:53-61](), [ds4.h:131-160](), [ds4.h:199-200](), [ds4.h:324-333]()

## Vision embeddings

The API represents encoded vision input with `ds4_vision_embedding`. It carries a float data pointer, token count, layout, grid dimensions, image and content dimensions, and a 32-byte fingerprint. `ds4_vision_span` associates an embedding with a token start position. [ds4.h:181-197]()

The engine options include `vision_path`, the path used to configure vision-related model support. [ds4.h:131-136]()

Sources: [ds4.h:131-136](), [ds4.h:181-197]()

## Context memory estimation

`ds4_context_memory` reports estimated memory and capacities for a context: total, raw, compressed, and scratch bytes, plus prefill, raw-KV, and compressed-KV capacities. `ds4_context_memory_estimate()` provides the estimation entry point. [ds4.h:202-210](), [ds4.h:245-245]()

| Field | Meaning |
|---|---|
| `total_bytes` | Total estimated memory. [ds4.h:202-204]() |
| `raw_bytes` | Estimated raw-state memory. [ds4.h:203-205]() |
| `compressed_bytes` | Estimated compressed-state memory. [ds4.h:204-206]() |
| `scratch_bytes` | Estimated scratch memory. [ds4.h:205-207]() |
| `prefill_cap` | Estimated prefill capacity. [ds4.h:206-208]() |
| `raw_cap` | Estimated raw-state capacity. [ds4.h:207-209]() |
| `comp_cap` | Estimated compressed-state capacity. [ds4.h:208-210]() |

Sources: [ds4.h:202-210](), [ds4.h:245-245]()

## Session payload serialization and snapshots

The public persistence types include `ds4_session_snapshot`, an owned byte buffer with pointer, length, and capacity, and `ds4_session_payload_file`, which pairs a path with a byte count. [ds4.h:212-221]()

| Function | Role |
|---|---|
| `ds4_session_save_payload()` | Saves session payload data. [ds4.h:338-339]() |
| `ds4_session_load_payload()` | Loads session payload data. [ds4.h:338-339]() |
| `ds4_session_snapshot_free()` | Releases snapshot storage. [ds4.h:340-340]() |
| `ds4_session_payload_file_free()` | Releases payload-file metadata/storage. [ds4.h:341-341]() |

The snapshot and payload-file structures describe different API representations: an in-memory byte buffer and a path/size pair. Callers should use the corresponding free functions for returned resources. [ds4.h:212-221](), [ds4.h:338-341]()

**Engine, session, and persistence entities**

```mermaid
classDiagram
    class ds4_engine {
        "Opaque loaded-model handle"
        "ds4_engine_open()"
    }
    class ds4_session {
        "Mutable inference timeline"
        "ds4_session_sync()"
        "ds4_session_sample()"
        "ds4_session_eval_speculative_argmax()"
    }
    class ds4_tokens {
        "v: int*"
        "len: int"
        "cap: int"
    }
    class ds4_context_memory {
        "total_bytes: uint64_t"
        "raw_bytes: uint64_t"
        "compressed_bytes: uint64_t"
        "scratch_bytes: uint64_t"
    }
    class ds4_session_snapshot {
        "ptr: uint8_t*"
        "len: uint64_t"
        "cap: uint64_t"
    }
    class ds4_session_payload_file {
        "path: char*"
        "bytes: uint64_t"
    }
    ds4_engine --> ds4_session : "creates"
    ds4_session ..> ds4_tokens : "syncs against"
    ds4_engine ..> ds4_context_memory : "estimates"
    ds4_session ..> ds4_session_snapshot : "serializes"
    ds4_session ..> ds4_session_payload_file : "persists payload"
```

Sources: [ds4.h:47-51](), [ds4.h:63-64](), [ds4.h:178-221](), [ds4.h:245-245](), [ds4.h:303-341]()

---

# Page: Model Loading and Tokenizer (ds4.c)

# Model Loading and Tokenizer (ds4.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4.c](ds4.c)
- [ds4_metal.m](ds4_metal.m)

</details>



## Purpose and scope

This page describes the model-loading and prompt-input responsibilities visible in `ds4.c`, together with the separate prompt-prefix parser and appender. `ds4.c` identifies itself as the owner of GGUF loading, fixed DeepSeek V4 tensor layouts, CPU reference kernels, the whole-model Metal graph driver, and tokenizer wiring. The provided source also documents the loader’s mmap-based design: it parses the GGUF header, metadata table, and tensor directory, while tensor data remains in the kernel page cache until accessed or exposed through no-copy Metal buffers. [ds4.c:4-15]()

The available source does not show the definitions of the GGUF parsing routines, shape-profile constants, tokenizer algorithms, chat-template implementations, CPU worker pool, or instance-lock operations. This page therefore distinguishes the documented responsibilities from implementation details that cannot be established from the supplied lines. [ds4.c:4-15]()

Sources: [ds4.c:4-15]()

## Overview and design

`ds4.c` is deliberately vertical: model loading, fixed tensor layouts, CPU reference kernels, Metal graph driving, and tokenizer wiring are colocated in one C implementation file. The file describes shape selection as intentionally narrow and says validation accepts known Flash and Pro layouts while failing early for other layouts. [ds4.c:4-9]()

### Design constraints

| Concern | What the available source establishes |
|---|---|
| GGUF parsing | The loader parses the header, metadata table, and tensor directory. [ds4.c:11-12]() |
| Weight residency | Tensor data is not eagerly copied by the loading path described in the file; it remains in the kernel page cache until inference touches it or Metal wraps a mapping slice as a no-copy `MTLBuffer`. [ds4.c:11-15]() |
| Supported layouts | Shape validation is intentionally limited to known Flash and Pro layouts and fails early for other shapes. [ds4.c:7-9]() |
| CPU and Metal responsibilities | The file identifies CPU reference kernels and the whole-model Metal graph driver as responsibilities of `ds4.c`. [ds4.c:4-7]() |
| Tokenizer responsibility | Tokenizer wiring is owned by `ds4.c`; the supplied lines do not expose its data structures or algorithm. [ds4.c:5-8]() |

Sources: [ds4.c:4-15]()

### Natural-language concepts mapped to code entities

This diagram connects the concepts named in the file’s design comments to the code entity that owns them. It does not imply unshown function-level call relationships. [ds4.c:4-15]()

```mermaid
flowchart LR
    GGUF["GGUF model file"] --> PARSE["ds4.c: GGUF header, metadata table, tensor directory"]
    WEIGHTS["Model tensor data"] --> MMAP["mmap-backed mapping"]
    MMAP --> PAGECACHE["Kernel page cache"]
    MMAP --> METAL["No-copy MTLBuffer slices"]
    LAYOUT["Flash / Pro layout selection"] --> VALIDATE["ds4.c: shape validation"]
    TEXT["Input text"] --> TOKENIZER["ds4.c: tokenizer wiring"]
    INFERENCE["Inference execution"] --> CPU["ds4.c: CPU reference kernels"]
    INFERENCE --> GRAPH["ds4.c: whole-model Metal graph driver"]
```

Sources: [ds4.c:4-15]()

## Model loading and mmap-backed weights

The loading design separates model structure from tensor payload access. `ds4.c` says the loader parses the GGUF header, metadata table, and tensor directory. The weight data itself remains in the kernel page cache until inference accesses it, or until Metal wraps a slice of the mapping in a no-copy `MTLBuffer`. [ds4.c:11-15]()

This approach means that “model loaded” does not necessarily mean every tensor payload has been copied into a separate application-owned buffer. The documented path is mapping-backed, with later use of tensor data driving page-cache access or Metal buffer wrapping. [ds4.c:11-15]()

### Model-loading data flow

```mermaid
flowchart TD
    FILE["GGUF file"] --> MAP["mmap-backed mapping"]
    MAP --> STRUCTURE["Parse GGUF header, metadata table, tensor directory"]
    MAP --> LAZY["Tensor data remains in kernel page cache"]
    LAZY --> INFERENCE["Inference touches tensor data"]
    MAP --> WRAP["Metal wraps mapping slices"]
    WRAP --> NOCOPY["No-copy MTLBuffer"]
```

Sources: [ds4.c:11-15]()

### Shape profiles and validation boundary

`ds4.c` describes the accepted shape space as narrow: known Flash and Pro layouts are validated, and unknown layouts fail early. The supplied lines do not include profile identifiers, dimensions, layer counts, metadata keys, or the shape-validation function, so specific names such as `DS4_SHAPE_FLASH`, `DS4_SHAPE_PRO`, or GLM profiles cannot be documented from this source excerpt. [ds4.c:7-9]()

Sources: [ds4.c:7-9]()

## Tokenizer and chat input

`ds4.c` names “tokenizer wiring” as one of its responsibilities, but the supplied portion does not show the tokenizer’s vocabulary loading, BPE merge logic, tokenization or detokenization functions, special-token handling, or per-family chat templates. Those details cannot be specified from the available source. [ds4.c:5-8]()

The supplied prompt-prefix code does establish a separate input path for loading a sequence of user and assistant turns and appending them through the public chat-message interface. It is not evidence of the tokenizer’s internal BPE implementation; it shows how parsed text turns are converted into chat messages and, for some models, followed by EOS tokens. [ds4_tool_text.h:8-47]()

### Prompt-prefix representation and parsing

The prefix API represents each turn with a `ds4_prompt_prefix_role` and owned `content` string. A `ds4_prompt_prefix` holds a dynamically sized turn array and its count. The interface provides parse, load, and free operations. [ds4_tool_text.h:8-32]()

`ds4_prompt_prefix_parse` initializes the output, rejects a null output, empty input, and embedded NUL bytes, and accepts an optional UTF-8 byte-order mark at the start. It requires turns to alternate beginning with `USER:` and requires the final turn to be an assistant turn. [ds4_tool_text.c:55-79]()[ds4_tool_text.c:92-100]()[ds4_tool_text.c:172-182]()

Turn markers are recognized at the beginning of the input or immediately after a newline. Text between markers is retained as turn content; a newline immediately before the next marker is trimmed, including a preceding carriage return. Empty turns and malformed role order produce errors and release accumulated output. [ds4_tool_text.c:18-36]()[ds4_tool_text.c:103-138]()

`ds4_prompt_prefix_load` opens the named file in binary mode; the supplied portion shows its input validation and file-open path. The parser tests cover multiline content, BOM and CRLF handling, invalid ordering, empty turns, incomplete turn sequences, and loading a temporary file. [ds4_tool_text.c:185-198]()[tests/test_prompt_prefix.c:17-38]()[tests/test_prompt_prefix.c:40-78]()[tests/test_prompt_prefix.c:80-99]()

### Appending a parsed prefix

`ds4_prompt_prefix_append` iterates over parsed turns and calls `ds4_chat_append_message` with the role name and turn content. For assistant turns, it pushes the engine EOS token unless `ds4_engine_is_glm_dsa(engine)` is true. [ds4_tool_text.h:34-47]()

### Prompt-prefix flow: text file to engine tokens

```mermaid
flowchart LR
    FILE["Prefix text file"] --> LOAD["ds4_prompt_prefix_load"]
    LOAD --> PARSE["ds4_prompt_prefix_parse"]
    PARSE --> TURNS["ds4_prompt_prefix.turns"]
    TURNS --> APPEND["ds4_prompt_prefix_append"]
    APPEND --> CHAT["ds4_chat_append_message"]
    APPEND --> EOS["ds4_token_eos for assistant turns"]
    CHAT --> TOKENS["ds4_tokens"]
    EOS --> TOKENS
    GLM["ds4_engine_is_glm_dsa"] -. "controls assistant EOS insertion" .-> APPEND
```

Sources: [ds4_tool_text.c:55-100]()[ds4_tool_text.c:103-182]()[ds4_tool_text.c:185-198]()[ds4_tool_text.h:18-47]()

### Prefix parser behavior

| Input or condition | Behavior |
|---|---|
| Empty input or null data | Reports an empty-prefix error. [ds4_tool_text.c:65-67]() |
| Embedded NUL byte | Rejects the input. [ds4_tool_text.c:69-72]() |
| UTF-8 BOM at byte zero | Skips the three-byte BOM before parsing. [ds4_tool_text.c:74-79]() |
| Turn marker | Must be `USER:` or `ASSISTANT:` at a turn boundary. [ds4_tool_text.c:18-36]()[ds4_tool_text.c:82-90]() |
| Role sequence | Alternates from user to assistant. [ds4_tool_text.c:92-100]() |
| Empty turn | Rejected. [ds4_tool_text.c:126-138]() |
| Final role | Must be assistant. [ds4_tool_text.c:172-182]() |
| Assistant EOS | Appended except for GLM DSA engines. [ds4_tool_text.h:38-46]() |

Sources: [ds4_tool_text.c:18-36]()[ds4_tool_text.c:55-100]()[ds4_tool_text.c:103-138]()[ds4_tool_text.c:172-182]()[ds4_tool_text.h:34-47]()

## CPU reference inference and execution boundary

The file header identifies CPU reference kernels as part of `ds4.c`, alongside fixed DeepSeek V4 tensor layouts and the whole-model Metal graph driver. The supplied source does not include the CPU kernel definitions, forward-pass sequence, scratch-buffer layout, worker-pool implementation, or dispatch logic; those details are therefore not described here. [ds4.c:4-7]()

The GPU abstraction header describes GPU tensors as opaque and says activations, KV state, and scratch buffers remain device-owned across a prefill/decode command sequence. It also declares GPU initialization, allocation, views, reads, writes, copies, and command-batching operations. This is the interface boundary, not evidence for the CPU worker-pool implementation. [ds4_gpu.h:13-25]()[ds4_gpu.h:46-63]()[ds4_gpu.h:79-82]()

Sources: [ds4.c:4-7]()[ds4_gpu.h:13-25]()[ds4_gpu.h:46-63]()[ds4_gpu.h:79-82]()

## Instance lock

The supplied portion of `ds4.c` includes the system file-lock header, but does not show the lock’s state, acquisition or release functions, lock scope, or failure behavior. Those implementation details cannot be established from the available lines. [ds4.c:33-35]()

Sources: [ds4.c:33-35]()

---

# Page: Sessions, KV Cache and Persistence

# Sessions, KV Cache and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4_kvstore.c](ds4_kvstore.c)
- [ds4_kvstore.h](ds4_kvstore.h)
- [metal/dsv4_kv.metal](metal/dsv4_kv.metal)
- [rocm/ds4_rocm_compressor.cuh](rocm/ds4_rocm_compressor.cuh)
- [tests/test_session_state.c](tests/test_session_state.c)

</details>





## Purpose and scope

This page describes how `ds4_session` tracks reusable inference state, how prompt-prefix matching drives incremental evaluation, and how session checkpoints relate to the in-memory KV cache and the shared disk cache format. It also summarizes the compressed-KV layout and the boundaries between engine-level state management, GPU-resident tensors, and `ds4_kvstore`. [ds4.c:13425-13506](), [ds4_gpu.h:13-43](), [ds4_kvstore.c:3-10]()

Sources: [ds4.c:13425-13506](), [ds4_gpu.h:13-43](), [ds4_kvstore.c:3-10]()

## Prefix matching and live reuse

`ds4_session_sync()` reconciles a requested prompt with the session’s existing token timeline. It finds the common prefix using `ds4_session_common_prefix()`. If the session has tokens beyond that shared prefix, it rewinds to the match point; then it evaluates only the prompt suffix that is not already represented in the session. This avoids repeating prefill work for an unchanged prefix. [ds4.c:13444-13506]()

The session’s token sequence is the bookkeeping counterpart of its inference state: it records which prompt tokens the current session state represents. It is not itself the KV tensor storage. [ds4.c:13344-13366]()

### Sync behavior

| Stage | Code entity | Effect |
|---|---|---|
| Compare | `ds4_session_common_prefix()` | Determines the matching token-prefix length. [ds4.c:13454-13472]() |
| Reconcile | `ds4_session_rewind()` | Truncates the session timeline when the requested prompt diverges from the current one. [ds4.c:13431-13437](), [ds4.c:13485-13485]() |
| Evaluate | `ds4_session_eval()` | Processes the unmatched prompt suffix. [ds4.c:13495-13498]() |
| Record | `session->tokens` | Tracks the token sequence represented by the current session state. [ds4.c:13344-13366]() |

**Diagram: Prompt-prefix reuse from request space to engine functions**

```mermaid
flowchart LR
    Prompt["Requested prompt tokens"] --> Sync["ds4_session_sync()"]
    SessionTokens["session->tokens"] --> Sync
    Sync --> Common["ds4_session_common_prefix()"]
    Common --> Rewind["ds4_session_rewind()"]
    Rewind --> Suffix["Unmatched prompt suffix"]
    Suffix --> Eval["ds4_session_eval()"]
    Eval --> State["Updated session inference state"]
    Eval --> Tokens["Updated session->tokens"]
```

Sources: [ds4.c:13344-13366](), [ds4.c:13431-13437](), [ds4.c:13444-13506]()

### Vision-conditioned prefix identity

Vision state adds identity checks alongside token-prefix matching. The session tests show that a checkpoint can match a prefix of image identities, allowing additional images after the historical prefix. A different image fingerprint or embedding row count is not reusable; a shifted token position may still match the fingerprint prefix and can be rebased when the identity matches. [tests/test_session_state.c:6-70](), [tests/test_session_state.c:74-118]()

**Diagram: Vision identity checks and session reuse**

```mermaid
flowchart LR
    Checkpoint["checkpoint_valid and checkpoint_images"] --> Fingerprint["ds4_session_vision_fingerprint_prefix_matches()"]
    Incoming["Incoming ds4_vision_span list"] --> Fingerprint
    Fingerprint -->|identity prefix matches| Rebase["ds4_session_rebase_vision_state()"]
    Rebase --> Reuse["Vision-conditioned checkpoint may be reused"]
    Fingerprint -->|fingerprint or row-count mismatch| Reject["Do not reuse checkpoint"]
    Incoming --> StateMatch["ds4_session_vision_state_matches()"]
    Checkpoint --> StateMatch
```

Sources: [tests/test_session_state.c:6-70](), [tests/test_session_state.c:74-118]()

## Session management: rewind, invalidate, and snapshots

A session is a timeline of evaluated tokens and associated inference state. `ds4_session_rewind()` truncates this timeline to a requested token index. The session-state tests exercise rewinds at several boundaries and verify that rewinding into the existing prefix preserves checkpoint validity, while rewinding to an earlier point invalidates checkpoint and MTP-draft state. [ds4.c:13431-13441](), [tests/test_session_state.c:120-144]()

`ds4_session_invalidate()` clears the session timeline, while `ds4_session_pos()` reports its current position. These operations provide the basic controls used when a caller wants to discard state rather than reuse a prefix. [ds4.c:13425-13441]()

| Operation | Meaning |
|---|---|
| `ds4_session_rewind(s, pos)` | Keep state only through the requested timeline position; tests verify checkpoint and MTP-draft validity are cleared when rewinding behind the current point. [ds4.c:13431-13437](), [tests/test_session_state.c:120-144]() |
| `ds4_session_invalidate(s)` | Reset the live session state and its position. [ds4.c:13425-13429]() |
| `ds4_session_pos(s)` | Return the current session position. [ds4.c:13439-13441]() |
| Snapshot and restore APIs | Serialize or restore session state through the public session snapshot interface. [ds4.h:188-192](), [ds4.h:276-281]() |

The session tests also cover speculative rollback bookkeeping and image checkpoint metadata. In particular, the rewind test checks that checkpoint-image storage remains attached while validity flags are cleared for an earlier rewind. [tests/test_session_state.c:120-144]()

**Diagram: Timeline rewind and validity**

```mermaid
stateDiagram-v2
    [*] --> Valid["checkpoint_valid"]
    Valid --> Valid["Rewind to current or later position"]
    Valid --> Invalid["Rewind behind current position"]
    Invalid --> Invalid["Further rewind"]
    Invalid --> Valid["Evaluate and establish reusable checkpoint"]
```

Sources: [ds4.c:13425-13441](), [tests/test_session_state.c:120-144]()

## Compressed KV architecture

DeepSeek V4 uses a hybrid long-context attention layout with compressed KV state and a bounded raw sliding window. The architecture description distinguishes ratio-4 compression, ratio-128 compression, and indexer-based selection of visible compressed rows. [MODEL_CARD.md:25-60]()

| KV component | Role |
|---|---|
| Raw sliding window | Retains recent KV rows at full temporal resolution; the described window is 128 tokens. [MODEL_CARD.md:25-28]() |
| Ratio-4 compressed rows | Stores one compressed row per four tokens. The ratio-4 path uses an indexer to select visible compressed rows. [MODEL_CARD.md:35-47]() |
| Ratio-128 compressed rows | Stores one compressed row per 128 tokens and uses the available compressed rows directly rather than the ratio-4 indexer selection path. [MODEL_CARD.md:36-50]() |
| Indexer | Scores compressed rows and selects a bounded set of visible rows for ratio-4 attention. [MODEL_CARD.md:35-47]() |

On the GPU interface, `ds4_gpu_attention_decode_row` carries the per-row decode metadata needed to address raw and compressed KV state: `raw_kv`, `comp_kv`, `topk`, raw-cache position/capacity fields, compressed-row count, selected `top_k`, sliding `window`, compression `ratio`, and an `indexed` flag. [ds4_gpu.h:27-43]()

The Metal implementation includes kernels for FP8-style KV quantization, indexer activation processing, and ratio-4 compressor operations. The KV quantization kernel quantizes the non-RoPE part of a KV row and writes the dequantized result back into a float-addressable cache representation. [metal/dsv4_kv.metal:12-56](), [metal/dsv4_kv.metal:108-159]()

The ROCm implementation provides kernels for storing compressed KV, setting rows, prefilling the compressor pool, and updating the compressor pool. For ratio-4 compression, it also includes a kernel for shifting the state. [rocm/ds4_rocm_compressor.cuh:1-172]()

Decode-time attention staging can gather the logical raw-cache ring and append the compressed cache into a contiguous F16 FlashAttention scratch region. The raw rows are ordered from `raw_start` with wraparound at `raw_cap`; compressed rows are copied after them. [metal/cpy.metal:132-180]()

**Diagram: Compressed-KV data path from architecture to decode metadata**

```mermaid
flowchart LR
    Tokens["Evaluated tokens"] --> Raw["Raw sliding window"]
    Tokens --> Ratio4["Ratio-4 compressor"]
    Tokens --> Ratio128["Ratio-128 compressor"]
    Ratio4 --> Indexer["Indexer scores and top-k"]
    Raw --> DecodeRow["ds4_gpu_attention_decode_row"]
    Ratio4 --> DecodeRow
    Ratio128 --> DecodeRow
    Indexer --> DecodeRow
    DecodeRow --> Stage["ds4_dsv4_flash_kv_stage_f16"]
    Stage --> Attention["FlashAttention decode"]
```

Sources: [MODEL_CARD.md:25-60](), [ds4_gpu.h:27-43](), [metal/dsv4_kv.metal:12-56](), [metal/cpy.metal:132-180](), [rocm/ds4_rocm_compressor.cuh:1-172]()

### Memory tiers: raw, compressed, and scratch

The context-memory accounting interface separates memory into raw, compressed, and scratch categories. These estimates describe allocation requirements; the runtime GPU interface separately exposes opaque device tensors and decode-row metadata for KV and scratch-related operations. [ds4.h:178-186](), [ds4_gpu.h:13-43]()

| Tier | Accounting field | Meaning |
|---|---|---|
| Raw | `raw_bytes` | Memory estimate for uncompressed KV state, including the recent raw window. [ds4.h:178-186](), [MODEL_CARD.md:25-28]() |
| Compressed | `compressed_bytes` | Memory estimate for compressed KV rows. [ds4.h:178-186](), [MODEL_CARD.md:35-50]() |
| Scratch | `scratch_bytes` | Temporary working memory needed by the inference graph. [ds4.h:178-186]() |

**Diagram: Memory accounting mapped to GPU-facing entities**

```mermaid
flowchart LR
    Memory["ds4_context_memory"] --> RawBytes["raw_bytes"]
    Memory --> CompressedBytes["compressed_bytes"]
    Memory --> ScratchBytes["scratch_bytes"]
    RawBytes --> RawKV["ds4_gpu_attention_decode_row.raw_kv"]
    CompressedBytes --> CompKV["ds4_gpu_attention_decode_row.comp_kv"]
    CompressedBytes --> TopK["ds4_gpu_attention_decode_row.topk"]
    ScratchBytes --> Stage["FlashAttention staging scratch"]
```

Sources: [ds4.h:178-186](), [ds4_gpu.h:27-43](), [metal/cpy.metal:132-180]()

## Implementation details: `ds4_session`

`ds4_session` is the engine’s per-conversation state object. It associates the engine with the token timeline and stores the session’s live position and cache-related state. [ds4.c:13344-13366]()

| Field or state | Role |
|---|---|
| `engine` | Refers to the engine owning the model and execution resources. [ds4.c:13344-13366]() |
| `tokens` | Token sequence represented by the live session state. [ds4.c:13344-13366]() |
| `pos` | Current session position. [ds4.c:13344-13366]() |
| KV-related tensors | Hold device-side cache state used by inference. GPU tensors are opaque and intended to keep activations, KV state, and scratch buffers device-resident across prefill/decode. [ds4.c:13344-13366](), [ds4_gpu.h:13-25]() |
| Checkpoint metadata | Tracks reusable checkpoint validity and, for vision, image identities associated with the checkpoint. [tests/test_session_state.c:6-70]() |

Sources: [ds4.c:13344-13366](), [ds4_gpu.h:13-25](), [tests/test_session_state.c:6-70]()

## Disk KV store integration

`ds4_kvstore` provides a shared on-disk checkpoint format. Its low-level file and payload helpers are shared by server and agent code, but automatic byte-prefix cache policy belongs to `ds4-server`; `ds4-agent` uses the durable format for explicit sessions under its own policy. Protocol-specific metadata can be attached through trailer hooks. [ds4_kvstore.c:3-10]()

The cache key is based on rendered prompt bytes rather than solely on a token sequence. The entry structure records the SHA string, model and quantization identifiers, token count, context size, payload and text sizes, and other bookkeeping. The header comments explicitly distinguish the rendered-byte prefix used for lookup from the exact tokens and graph state carried by the payload. [ds4_kvstore.h:36-57]()

### File format and lookup inputs

| Component | Purpose |
|---|---|
| KVC envelope | Uses the `KVC` magic and an outer file version; the serialized session payload has a separate ABI version. [ds4_kvstore.c:25-32]() |
| Rendered text key | Supports byte-prefix lookup against prompt text. [ds4_kvstore.h:36-41](), [ds4_kvstore.h:122-132]() |
| Session payload | Carries the exact tokens and graph state for a stored checkpoint. [ds4_kvstore.h:36-41]() |
| Trailer hooks | Allow protocol-owned extras to be sized, written, and loaded without moving their policy into the shared storage layer. [ds4_kvstore.h:91-98](), [ds4_kvstore.c:3-10]() |
| Cache entry metadata | Includes model ID, quantization bits, token count, context size, hit count, payload size, and text size. [ds4_kvstore.h:36-57]() |

The declared API covers opening and closing a store, rendering token text, matching a byte prefix, storing a live session prefix, finding a text-prefix entry, and evicting entries under a budget. Default options include a minimum token threshold, a cold-checkpoint maximum, continued-store interval, boundary trim, and boundary alignment. [ds4_kvstore.h:109-173](), [ds4_kvstore.c:25-56](), [ds4_kvstore.c:164-172]()

The implementation’s defaults use a 512-token minimum, a 30,000-token cold maximum, a 10,000-token continued-store interval, a 32-token boundary trim, and a 2,048-token alignment. The source comments explain that boundary trimming addresses tokenizer merges across prompt boundaries, while alignment follows the backend prefill chunk schedule. [ds4_kvstore.c:33-41](), [ds4_kvstore.c:164-172]()

**Diagram: Persistent cache lookup and restore path**

```mermaid
flowchart LR
    Prompt["Rendered prompt text"] --> Find["ds4_kvstore_find_text_prefix()"]
    Store["ds4_kvstore"] --> Find
    Find -->|prefix hit| Entry["ds4_kvstore_entry"]
    Entry --> Payload["Serialized tokens and graph state"]
    Payload --> Restore["Session restore path"]
    Restore --> Live["Live ds4_session"]
    Live --> StoreLive["ds4_kvstore_store_live_prefix()"]
    StoreLive --> Store
    Hooks["ds4_kvstore_trailer_hooks"] --> StoreLive
```

Sources: [ds4_kvstore.h:36-57](), [ds4_kvstore.h:91-98](), [ds4_kvstore.h:122-173]()

### Cache policy ownership

`ds4_kvstore` supplies shared storage primitives; it does not own every caller’s policy. The server applies automatic byte-prefix caching, while the agent uses the same durable format for explicit session persistence. The cache API exposes policy inputs and bookkeeping helpers, including store-length selection, continued-store scheduling, eviction scoring, and text-prefix lookup. [ds4_kvstore.c:3-10](), [ds4_kvstore.h:134-160]()

Sources: [ds4_kvstore.c:3-10](), [ds4_kvstore.h:134-160]()

---

# Page: Distributed Inference and Tensor Parallelism

# Distributed Inference and Tensor Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuda/mmq/VENDOR.md](cuda/mmq/VENDOR.md)
- [cuda/mmq/common.cuh](cuda/mmq/common.cuh)
- [docs/DISTRIBUTED.md](docs/DISTRIBUTED.md)
- [ds4_agent.c](ds4_agent.c)
- [ds4_cli.c](ds4_cli.c)
- [ds4_distributed.c](ds4_distributed.c)
- [ds4_gpu_tp.h](ds4_gpu_tp.h)
- [ds4_tp.c](ds4_tp.c)
- [ds4_tp.h](ds4_tp.h)
- [tests/test_cuda_shared.cu](tests/test_cuda_shared.cu)
- [tests/test_cuda_tokentile.c](tests/test_cuda_tokentile.c)
- [tests/test_cuda_tp_link.c](tests/test_cuda_tp_link.c)
- [tests/test_deepseek41_graph.c](tests/test_deepseek41_graph.c)
- [tests/test_tp_commands.c](tests/test_tp_commands.c)
- [tests/test_tp_link.c](tests/test_tp_link.c)
- [tests/test_tp_rdma.c](tests/test_tp_rdma.c)

</details>



## Purpose and scope

This section describes the two distributed execution modes in ds4: pipeline parallelism, which assigns contiguous model-layer ranges to processes on different machines, and tensor parallelism (TP), which runs a mirrored two-rank graph and exchanges partial results. It covers their APIs, wire protocols, data flow, transport choices, synchronization, expert placement, and the operational guidance documented in `docs/DISTRIBUTED.md`. [ds4_distributed.c:1-14](), [ds4_tp.h:11-25](), [docs/DISTRIBUTED.md:5-15]()

Sources: [ds4_distributed.c:1-14](), [ds4_tp.h:11-25](), [docs/DISTRIBUTED.md:5-15]()

---

## 1. Overview and purpose

Distributed inference is an engine backend rather than a separate frontend API: callers ordinarily continue using `ds4_session_*`, while `ds4.c` delegates distributed session operations to the coordinator runtime. The two modes solve different placement problems: pipeline parallelism distributes complete layer ranges across multiple machines; network TP distributes routed experts and per-layer work between two ranks. [ds4_distributed.c:5-14](), [ds4_distributed.h:10-14](), [docs/DISTRIBUTED.md:5-15]()

| Mode | Work split | Communication | Intended use |
|---|---|---|---|
| Pipeline parallelism | Non-overlapping contiguous layer ranges; the final range may include the output layer and head. | Activations move between stages over TCP. | Fit larger models across several machines and overlap long prefills. |
| Network tensor parallelism | Two ranks execute the same logical model; routed experts are sharded, with model-dependent attention partitioning. | Mirrored control commands plus per-gate partial-result exchange over RDMA or TCP. | Resident inference with less per-token work on each GPU. |
| CUDA multi-GPU TP | A separate mode from the network-distributed modes described above. | See `docs/CUDA_MULTI_GPU.md`. | Multi-GPU placement within the CUDA execution path. |

The pipeline and network-TP modes are distinct from CUDA tensor parallelism across CUDA cards. [docs/DISTRIBUTED.md:5-15]()

Sources: [ds4_distributed.c:5-14](), [ds4_distributed.h:10-14](), [docs/DISTRIBUTED.md:5-15]()

### Coordinator and worker roles

In pipeline mode, the coordinator registers workers and their layer ranges, routes work through the stages, and owns the normal session-facing operations. Workers execute their assigned contiguous layer slices and keep per-session KV state keyed by the coordinator-provided session ID. Intermediate workers forward activations directly to the next stage. [ds4_distributed.c:10-14](), [ds4_distributed.c:198-223](), [docs/DISTRIBUTED.md:146-166]()

In network TP, rank 0 is the leader and rank 1 is the worker. Both ranks execute the same graph sequence; the leader mirrors session synchronization and evaluation commands to the worker over a TCP control socket. Within a token’s graph execution, their GPU work is coordinated at gates that exchange partial outputs. [ds4_tp.h:11-25]()

**Natural-language concepts mapped to implementation entities**

```mermaid
flowchart LR
    Frontend["Frontend session calls"] -->|"delegated by ds4.c"| SessionBackend["ds4_dist_session_*"]
    SessionBackend -->|"routes work"| Coordinator["Coordinator registry"]
    Coordinator -->|"DS4D WORK frames"| WorkerEntry["ds4_dist_worker_entry"]
    WorkerEntry -->|"layer slice execution"| WorkerLayers["Contiguous worker layer range"]
    WorkerLayers -->|"DS4D RESULT"| Coordinator
    Leader["Rank 0 leader"] -->|"mirrored SYNC and EVAL commands"| TPWorker["Rank 1 worker"]
    Leader -->|"gate partial exchange"| GateAPI["ds4_tp_gate_exchange"]
    TPWorker -->|"peer partial exchange"| GateAPI
```

Sources: [ds4_distributed.c:5-14](), [ds4_distributed.c:40-76](), [ds4_distributed.c:198-223](), [ds4_tp.h:11-25](), [ds4_tp.h:147-156]()

---

## 2. Distributed inference runtime (`ds4_distributed.c/h`)

### 2.1 Session API and runtime responsibilities

The distributed runtime owns coordinator/worker transport and orchestration. The engine continues to expose normal session behavior; distributed session APIs mirror synchronization, evaluation, and payload save/load. `ds4_dist_session_route_ready()` reports whether the coordinator has full layer coverage, whether workers are still missing, or whether configuration/internal errors prevent the route from being used. [ds4_distributed.c:5-14](), [ds4_distributed.h:65-118]()

The header also exposes option parsing and engine preparation. `ds4_dist_prepare_engine_options()` applies distributed layer-loading choices before the model is loaded. `ds4_dist_run()` is the standalone distributed mode entry point; worker/coordinator serving modes call it directly, while interactive tools and the server use the ordinary session API. [ds4_distributed.h:10-14](), [ds4_distributed.h:42-63](), [ds4_distributed.h:120-124]()

### 2.2 DS4D framing and message types

DS4D frames use the `DS4_DIST_MAGIC` magic value, a message type, and a payload byte count in `ds4_dist_frame_header`. The protocol defines HELLO, ERROR, WORK, RESULT, and snapshot-transfer message types. The fixed WORK record includes session/request identifiers, token position and count, layer range, flags, and optional input-hidden-context and route metadata. [ds4_distributed.c:40-76](), [ds4_distributed.c:72-112]()

| Type constant | Value | Role |
|---|---:|---|
| `DS4_DIST_MSG_HELLO` | 1 | Worker registration and model/layer identity exchange. |
| `DS4_DIST_MSG_ERROR` | 2 | Protocol or runtime error. |
| `DS4_DIST_MSG_WORK` | 3 | Work dispatch, including token and layer-range metadata. |
| `DS4_DIST_MSG_RESULT` | 4 | Work result, with result kind and payload metadata. |
| `DS4_DIST_MSG_SNAPSHOT_SAVE_REQ` | 5 | Snapshot save request. |
| `DS4_DIST_MSG_SNAPSHOT_BEGIN` | 6 | Snapshot-transfer start and metadata. |
| `DS4_DIST_MSG_SNAPSHOT_CHUNK` | 7 | Snapshot payload chunk. |
| `DS4_DIST_MSG_SNAPSHOT_DONE` | 8 | Snapshot-transfer completion. |
| `DS4_DIST_MSG_SNAPSHOT_LOAD_BEGIN` | 9 | Snapshot load initiation. |

Message values and the frame header are defined in the distributed runtime. [ds4_distributed.c:40-76]()

The HELLO fixed record carries model ID, quantization, assigned layer range, context size, total layer count, and model-name length. The WORK record carries the request/session IDs and work-specific values; its flags include hidden-state input, logits output, session reset, and acknowledgment-only behavior. [ds4_distributed.c:78-112]()

### 2.3 Pipeline stages and layer routing

Pipeline layer ranges are inclusive. A final range written as `N:output` includes the final layer and output head. Workers register their ranges; a valid route uses non-overlapping ranges covering the model, and intermediate workers forward activations directly to the next stage. [docs/DISTRIBUTED.md:146-166]()

A worker executes its assigned slice and retains the corresponding KV state. Snapshot save gathers worker-owned layer tensors into the normal DSV4 payload; snapshot load distributes a normal DSV4 payload across the currently registered route. This makes the payload topology-independent even though the active worker layout determines where layer state resides during inference. [ds4_distributed.c:10-14]()

**Pipeline data flow from request to result**

```mermaid
sequenceDiagram
    participant Client as "Frontend using ds4_session_*"
    participant Coord as "Coordinator ds4_dist_session"
    participant W1 as "Worker stage 1"
    participant WN as "Intermediate worker"
    participant Final as "Final worker with output head"
    Client->>Coord: "sync or eval"
    Coord->>W1: "DS4D WORK for first layer range"
    W1->>WN: "activations over TCP"
    WN->>Final: "activations over TCP"
    Final-->>Coord: "DS4D RESULT"
    Coord-->>Client: "session result"
```

The session API delegation, layer-stage activation flow, and final-stage output arrangement are described by the runtime and distributed guide. [ds4_distributed.c:5-14](), [ds4_distributed.h:65-101](), [docs/DISTRIBUTED.md:146-166]()

### 2.4 Session state and snapshots

The coordinator registry is shared between the accept thread and session calls. Workers key their per-session KV state by the coordinator-provided session ID, preventing independent callers from sharing token timelines accidentally. The coordinator session APIs synchronize the distributed KV state to a prompt timeline and evaluate one additional token across the current route. [ds4_distributed.c:198-205](), [ds4_distributed.h:83-101]()

Save/load use the regular DSV4 payload format. Saving gathers remote layer shards; loading pushes the relevant portions across the active route. The distributed guide notes a TP disk-cache restore caveat: the exact saved token prefix is rebuilt on both ranks rather than restoring only the coordinator, so restore entails prefill. [ds4_distributed.h:103-118](), [ds4_distributed.c:10-14](), [docs/DISTRIBUTED.md:96-98]()

### 2.5 Key structures

| Entity | Responsibility |
|---|---|
| `ds4_dist_frame_header` | DS4D frame magic, type, and payload length. |
| `ds4_dist_hello_fixed` | Worker/model identity and assigned-layer metadata. |
| `ds4_dist_work_fixed` | Session/request, token position, layer range, flags, and route metadata for a work item. |
| `ds4_dist_result_fixed` | Result identity, status/kind, telemetry metadata, and payload size/bit-depth metadata. |
| `ds4_dist_worker_entry` | Worker socket and peer/model/layer/context registration state. |
| `ds4_dist_session` | Opaque coordinator session backend exposed by `ds4_distributed.h`. |

The listed wire records and worker-entry fields are defined in the distributed runtime; the session type is declared opaque in its public header. [ds4_distributed.c:72-152](), [ds4_distributed.c:198-223](), [ds4_distributed.h:15-16](), [ds4_distributed.h:65-81]()

Sources: [ds4_distributed.c:5-14](), [ds4_distributed.c:40-76](), [ds4_distributed.c:72-152](), [ds4_distributed.c:198-223](), [ds4_distributed.h:10-16](), [ds4_distributed.h:42-124](), [docs/DISTRIBUTED.md:96-98](), [docs/DISTRIBUTED.md:146-166]()

---

## 3. Tensor-parallel transport (`ds4_tp.c/h`)

### 3.1 Roles, responsibilities, and constraints

The TP transport is separate from pipeline layer routing. Two ranks run the same logical model, with each rank holding one contiguous half of the routed experts. Rank 0, the leader, is a normal frontend session and mirrors `ds4_session_sync()` and `ds4_session_eval()` calls to rank 1 over the TCP control connection. [ds4_tp.h:11-25]()

The transport layer does not access tensors. `ds4.c` calls session-mirroring and slab entry points, while the Metal gate machinery reaches `ds4_tp_gate_exchange()` through a registered callback. The GPU engine owns and fills the slab; TP registers the slab for transport and exchanges peer partials. [ds4_tp.h:22-25](), [ds4_tp.h:123-150]()

TP validates engine-option combinations. Its documented validation rejects CPU backend, SSD streaming, distributed mode, and MTP drafting; the test also checks CUDA TP incompatibility when setting `cuda_tensor_parallel` alongside network TP. [ds4_tp.h:87-92](), [tests/test_tp_commands.c:135-153]()

### 3.2 Bring-up and peer agreement

`ds4_tp_create()` is a blocking bring-up operation: the leader listens and accepts one worker, while the worker dials with retry. Both sides exchange and validate engine identities after the engine is loaded. Identity includes model/shape information and the gate-slot schedule, so both ranks must agree on the execution layout before gate traffic begins. [ds4_tp.h:38-60](), [ds4_tp.h:94-103]()

Before binding the GPU slab, both engines call `ds4_tp_agree_execution_mode()` so resident layouts and shared-expert ownership agree before results are reduced. Execution-mode flags include intermediate-expert splitting and V4.1 shared-expert ownership/balance and DSpark modes. [ds4_tp.h:111-120]()

**Natural-language concepts mapped to TP code entities**

```mermaid
flowchart LR
    Leader["Rank 0 leader"] -->|"ds4_tp_create"| Create["ds4_tp_create"]
    Worker["Rank 1 worker"] -->|"connect and identity validation"| Create
    Create -->|"identity includes gate schedule"| Identity["ds4_tp_identity"]
    Identity -->|"mode agreement before GPU binding"| Mode["ds4_tp_agree_execution_mode"]
    Mode -->|"register slab"| Attach["ds4_tp_attach_slab"]
    Attach -->|"GPU callback reaches transport"| Gate["ds4_tp_gate_exchange"]
    Gate -->|"fallback path"| DataTCP["full-duplex TCP data socket"]
    Gate -->|"available path"| DataRDMA["two-sided RDMA SEND/RECV"]
```

Sources: [ds4_tp.h:38-60](), [ds4_tp.h:94-120](), [ds4_tp.h:123-150](), [ds4_tp.c:1-7]()

### 3.3 Slab layout and ownership

The engine allocates a GPU-visible slab and passes its base address to `ds4_tp_attach_slab()`. The transport registers the slab with the NIC when using RDMA and exchanges remote keys. The layout has `S = n_layer * 2` per-layer gate slots, with output vectors, input vectors, sequence flags, a leader-to-worker token slot, GPU flags, and batch-verification regions. [ds4_tp.h:123-145]()

Each vector is `n_embd * 4` bytes: partials remain FP32 on the wire rather than being quantized. The API provides offset accessors for ordinary output/input slots, batch slots, and GPU flags. Before freeing registered buffers, callers must detach the slab and stop issuing gates. [ds4_tp.h:123-145]()

| Slab region | Use |
|---|---|
| Output vectors | Partial vectors written by local GPU kernels. |
| Input vectors | Peer partials received through RDMA or TCP. |
| Input sequence flags | Per-slot sequence words written after the input vector. |
| Token slot | Leader-to-worker sequence and token metadata. |
| GPU flags | Gate synchronization state for GPU-side machinery. |
| Batch output/input vectors | Row partials for speculative verify-block exchanges. |

This layout and its vector format are specified in the TP public header. [ds4_tp.h:123-145]()

### 3.4 Gate schedule and lockstep exchange

The standard schedule has two gates per layer: `DS4_TP_GATE_ATTN` and `DS4_TP_GATE_FFN`. For each gate, the transport sends the local output vector to the peer’s input region and waits until the peer’s partial for the matching `seq` has landed locally. Gate exchange runs from the GPU gate service thread. [ds4_tp.h:29-36](), [ds4_tp.h:147-150]()

The schedule is negotiated as part of the engine identity. When a nonempty mask is supplied, it gives exact slab slots in firing order; otherwise the schedule is derived from start, step, and gates-per-token. The header documents different schedules for DS4 and GLM modes, including hybrid GLM 5.3 behavior. [ds4_tp.h:38-60]()

**Lockstep gate exchange**

```mermaid
sequenceDiagram
    participant GPU0 as "Rank 0 GPU gate service"
    participant TP0 as "Rank 0 ds4_tp"
    participant Wire as "RDMA or TCP gate transport"
    participant TP1 as "Rank 1 ds4_tp"
    participant GPU1 as "Rank 1 GPU gate service"
    GPU0->>TP0: "partial ready at layer and gate"
    TP0->>Wire: "send out vector and exchange sequence"
    Wire->>TP1: "deliver peer partial"
    TP1->>GPU1: "peer input vector is ready"
    GPU1->>TP1: "matching gate partial ready"
    TP1->>Wire: "send rank 1 partial"
    Wire->>TP0: "deliver peer partial"
    TP0->>GPU0: "matching sequence has landed"
```

The gate API contract is a send-and-wait exchange keyed by layer, gate, and sequence; the transport supports RDMA or a full-duplex TCP data socket. [ds4_tp.h:147-150](), [ds4_tp.c:1-7]()

### 3.5 DS4T control protocol and command mailbox

TP has its own protocol, distinct from DS4D. The implementation defines `DS4_TP_MAGIC` (`DS4T`), a batch magic (`DS4B`), and a protocol version. Its control socket is a blocking TCP stream carrying framed commands. The hello magic also acts as a byte-order check; supported ranks are little-endian. [ds4_tp.c:1-7](), [ds4_tp.c:40-48](), [ds4_tp.c:90-94]()

When both ranks negotiate the RDMA command mailbox, leader-to-worker commands can be written by RDMA into a ring in the worker’s slab. Latency-critical commands such as VERIFY and EVAL can bypass the kernel TCP receive path. A mailbox record contains a whole frame or a marker directing the worker to receive the frame over TCP; sequence words are written after the record body, and ring order preserves command order. [ds4_tp.c:50-68](), [ds4_tp.h:105-110]()

The TP API exposes command functions and acknowledgment waits, including session synchronization, evaluation, rewind, batch evaluation, verify/commit, and stop operations. Large payloads can use the mailbox marker plus TCP control channel rather than occupying a single mailbox record. The transport test exercises command ordering, ring wrap, acknowledgments, and large SYNC messages. [ds4_tp.h:147-162](), [tests/test_tp_link.c:1-8](), [tests/test_tp_link.c:101-147]()

### 3.6 Speculative verify-block batch gates

`ds4_tp_batch_gate_exchange()` exchanges multiple row partials for one layer in a bulk operation. `ds4_tp_batch_block_begin()` and the gate-count negotiation API coordinate a verify-block window on both ranks. The public header defines a maximum of eight rows, including the seed row, and describes negotiation of one or two batch gates per layer. [ds4_tp.h:29-36](), [ds4_tp.h:152-162]()

The TCP transport test checks batch exchanges for row counts up to `DS4_TP_BATCH_MAX_ROWS` and verifies that both peers agree on the negotiated gate count. The physical-link test also exercises verify-head split exchanges and committed worker vocabulary rows. [tests/test_tp_commands.c:156-165](), [tests/test_tp_link.c:21-27]()

Sources: [ds4_tp.c:1-7](), [ds4_tp.c:40-68](), [ds4_tp.c:90-126](), [ds4_tp.h:11-25](), [ds4_tp.h:29-60](), [ds4_tp.h:87-120](), [ds4_tp.h:123-162](), [tests/test_tp_commands.c:135-153](), [tests/test_tp_commands.c:156-165](), [tests/test_tp_link.c:1-8](), [tests/test_tp_link.c:21-27](), [tests/test_tp_link.c:101-147]()

---

## 4. RDMA over Thunderbolt and TCP fallback

### 4.1 Transport selection

The TP control connection remains TCP. Gate data uses two-sided RDMA SEND/RECV when a usable verbs device is available, or a separate full-duplex TCP socket as fallback. The source describes Thunderbolt UC on Metal and RoCE RC on Linux. RDMA support is loaded at runtime, allowing builds or machines without the RDMA stack to fall back to TCP without a link-time dependency on the stack. [ds4_tp.c:1-7](), [ds4_tp.c:32-38](), [ds4_tp.c:137-141]()

The hello records advertise whether each side has a usable verbs device and carry RDMA connection metadata. The `ds4_tp_is_rdma()` API reports the negotiated transport state. [ds4_tp.c:96-126](), [ds4_tp.h:105-109]()

### 4.2 RDMA slab registration and message limits

After slab attachment, RDMA can target registered memory and use the exchanged remote keys. The hello’s `rdma_max_msg` field allows the peers to agree on a maximum message size; zero retains the legacy 16 KiB offer. The source comments describe queue-pair-based ordering for mailbox record bodies and their trailing sequence writes. [ds4_tp.c:50-56](), [ds4_tp.c:96-126](), [ds4_tp.h:123-145]()

For RDMA setup, `docs/DISTRIBUTED.md` requires an active verbs device and an IPv4-mapped GID for Thunderbolt. It cautions that a successful ping does not prove RDMA is available, and advises using addresses on the cabled member interfaces. [docs/DISTRIBUTED.md:29-47]()

### 4.3 TCP gate fallback and failure handling

The fallback carries gate frames with a header containing the batch magic, layer, gate, and sequence. The implementation comment says the header is intended to make desynchronization fail loudly instead of silently mixing partials. TCP gate operations have a default gate timeout of 750 ms; the source explains that this is intended to fail before a Metal command-buffer watchdog if a peer stalls while sockets remain open. [ds4_tp.c:84-88](), [ds4_tp.c:128-135]()

Tests exercise TCP gate ordering, batch transfers, bulk payloads, delayed peers, timeouts, EOF, and desynchronization. These tests also verify that socket descriptor mode is preserved during exchanges. [tests/test_tp_commands.c:20-78]()

### 4.4 Deployment guidance

The distributed guide documents starting the worker before the coordinator, using the same model and context configuration on both ranks, and selecting `--transport rdma` or `--transport tcp` consistently. If device/GID selection is ambiguous, it documents `--rdma-device` and `--rdma-gid-index`; it warns against probing a waiting coordinator with tools such as `curl` or `nc`, because the connection may be interpreted as a worker handshake. [docs/DISTRIBUTED.md:60-87]()

For Spark network TP, the guide requires an active RoCEv2 link and addresses on the directly connected ports. It identifies `--ssd-streaming` and `--cuda-tensor-parallel` as different execution/memory modes, not options to combine with that network TP setup. [docs/DISTRIBUTED.md:100-129]()

Sources: [ds4_tp.c:1-7](), [ds4_tp.c:32-38](), [ds4_tp.c:50-56](), [ds4_tp.c:84-88](), [ds4_tp.c:96-126](), [ds4_tp.c:128-141](), [ds4_tp.h:105-109](), [ds4_tp.h:123-145](), [tests/test_tp_commands.c:20-78](), [docs/DISTRIBUTED.md:29-47](), [docs/DISTRIBUTED.md:60-87](), [docs/DISTRIBUTED.md:100-129]()

---

## 5. Expert parallelism and execution modes

Network TP shards routed experts between two ranks. The TP header exposes execution-mode agreement flags for intermediate-expert splitting and V4.1 shared-expert ownership/balance and DSpark behavior. Both ranks agree on execution mode before the GPU slab is bound, so resident layouts and shared-expert ownership match before partial results are reduced. [ds4_tp.h:11-25](), [ds4_tp.h:111-120]()

The distributed guide characterizes the two-Mac mode as a 50/50 split with exactly one worker and says not to use `--layers` for that mode. It describes two-Spark network TP as a one-GPU-per-rank setup with a 50/50 expert split. These are network TP configurations, not pipeline layer-range assignments. [docs/DISTRIBUTED.md:17-27](), [docs/DISTRIBUTED.md:100-111]()

CUDA multi-GPU tensor parallelism is separate from the two network-distributed modes. The project documents it in `docs/CUDA_MULTI_GPU.md`; the distributed guide explicitly distinguishes it from both network TP and pipeline parallelism. [docs/DISTRIBUTED.md:5-15]()

Sources: [ds4_tp.h:11-25](), [ds4_tp.h:111-120](), [docs/DISTRIBUTED.md:5-15](), [docs/DISTRIBUTED.md:17-27](), [docs/DISTRIBUTED.md:100-111]()

---

## 6. Operational constraints and validation

The distributed guide requires trusted machines and a trusted network: the network protocols have no authentication or encryption. It also recommends using the same commit, model paths, and artifacts across peers, and updating TP peers together when changing versions. [docs/DISTRIBUTED.md:12-15]()

The guide’s launch examples start a worker first so it can retry while the coordinator loads. It recommends keeping worker processes and logs available, and says repeated handshake or RDMA timeouts should not be treated as successful QA just because a retry later works. [docs/DISTRIBUTED.md:60-87]()

Transport tests provide validation without a model or GPU. `tests/test_tp_link.c` covers command sequencing, mailbox state, peer exit, and stop behavior; `tests/test_tp_commands.c` covers TCP gate and bulk-transfer cases; `tests/test_tp_rdma.c` exercises RDMA completion accounting with a simulated verbs interface. [tests/test_tp_link.c:1-19](), [tests/test_tp_commands.c:1-165](), [tests/test_tp_rdma.c:1-3]()

Sources: [docs/DISTRIBUTED.md:12-15](), [docs/DISTRIBUTED.md:60-87](), [tests/test_tp_link.c:1-19](), [tests/test_tp_commands.c:1-165](), [tests/test_tp_rdma.c:1-3]()

---

## Summary

Pipeline parallelism divides a model into inclusive contiguous layer ranges and forwards activations between stages over TCP. The coordinator/worker runtime communicates through framed DS4D messages and keeps distributed session state behind the normal session-facing API; DSV4 payload save/load gathers or splits layer state so the payload remains topology-independent. [docs/DISTRIBUTED.md:146-166](), [ds4_distributed.c:5-14](), [ds4_distributed.h:65-118]()

Network TP instead runs a two-rank mirrored graph, shards routed experts, and exchanges per-gate FP32 partials through a registered slab. Its TCP control channel carries commands, while gate traffic uses two-sided RDMA when available and a full-duplex TCP data path otherwise. [ds4_tp.h:11-25](), [ds4_tp.h:123-150](), [ds4_tp.c:1-7]()

Sources: [ds4_distributed.c:5-14](), [ds4_distributed.h:65-118](), [ds4_tp.c:1-7](), [ds4_tp.h:11-25](), [ds4_tp.h:123-150](), [docs/DISTRIBUTED.md:146-166]()

---

# Page: SSD Streaming and Engram

# SSD Streaming and Engram

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SSD_STREAMING.md](docs/SSD_STREAMING.md)
- [ds4_engram.c](ds4_engram.c)
- [ds4_engram.h](ds4_engram.h)
- [ds4_ssd.c](ds4_ssd.c)
- [ds4_ssd.h](ds4_ssd.h)
- [ds4_streaming_hotlist.inc](ds4_streaming_hotlist.inc)
- [tests/test_engram.c](tests/test_engram.c)
- [tests/test_ssd_cache.c](tests/test_ssd_cache.c)

</details>



## Purpose and scope

This page describes two disk-backed mechanisms for operating with model data that may not fit in RAM: SSD streaming of routed experts through a bounded cache, and Engram’s on-demand lookup of n-gram rows from a separate file descriptor. SSD streaming trades speed for capacity; it does not eliminate memory requirements for other weights, activations, scratch space, or context. [docs/SSD_STREAMING.md:5-12]()

Engram’s public interface defines hash-history state, table access, batched reads, and a reusable reader for asynchronous access. [ds4_engram.h:18-72]()

Sources: [docs/SSD_STREAMING.md:5-12](), [ds4_engram.h:18-72]()

## SSD streaming: model weights beyond RAM

### What streaming changes

In resident inference, the model and runtime fit in memory; the documentation notes that this is faster. With SSD streaming, routed experts are served from a bounded cache, and cache misses are read from the GGUF. This makes larger models usable at the cost of slower inference, particularly when generation repeatedly encounters cache misses. [docs/SSD_STREAMING.md:5-8]() [docs/SSD_STREAMING.md:40-42]()

Streaming support is backend- and model-dependent: the documentation identifies Metal support for DeepSeek and GLM, CUDA streaming paths, and ROCm support for GLM 5.2/5.3. The presence of the command-line flag does not imply support for every model or tensor layout. [docs/SSD_STREAMING.md:10-12]()

The GPU interface exposes controls for enabling streaming and setting the expert-cache budget. The Metal SSD test exercises these controls and checks cache behavior while comparing streamed execution with a non-streamed reference. [tests/test_metal_ssd_experts.c:30-48]() [tests/test_metal_ssd_experts.c:120-139]() [tests/test_cuda_ssd_cache.c:76-92]()

Sources: [docs/SSD_STREAMING.md:5-8](), [docs/SSD_STREAMING.md:10-12](), [docs/SSD_STREAMING.md:40-42](), [tests/test_cuda_ssd_cache.c:76-92](), [tests/test_metal_ssd_experts.c:30-48](), [tests/test_metal_ssd_experts.c:120-139]()

### Requesting SSD streaming

The documented entry point is `--ssd-streaming`. Begin with the automatic cache budget: the startup report shows the effective cache, resident layers where applicable, and memory requirements. The documentation recommends leaving memory for the operating system and other applications, and trying a short generation before committing to longer work. [docs/SSD_STREAMING.md:14-22]() [docs/SSD_STREAMING.md:40-42]()

For a manually constrained cache, `--ssd-streaming-cache-experts` accepts either a byte budget with a `GB` suffix or a plain number of expert slots. A byte budget is a target rather than a guaranteed allocation: the effective cache may be smaller after accounting for routed-prefill headroom and the model, graph, context, and backend budget. Non-routed weights and KV state are additional memory costs. [docs/SSD_STREAMING.md:44-58]()

`--ssd-streaming-full-layers N` changes the GLM cache strategy: instead of spending the budget on selected experts across all layers, it reserves full routed prefix layers. Metal may also keep non-routed weights resident when possible; an oversized expert cache can displace those weights and slow decoding. [docs/SSD_STREAMING.md:60-65]()

| Option or setting | Effect and constraint |
|---|---|
| `--ssd-streaming` | Enables SSD streaming; actual support depends on backend, model, and tensor layout. [docs/SSD_STREAMING.md:10-12]() |
| `--ssd-streaming-cache-experts 32GB` | Requests a byte budget; the effective value can be lower after budgeting. [docs/SSD_STREAMING.md:44-55]() |
| `--ssd-streaming-cache-experts 4000` | Requests a number of dynamic expert slots, still subject to memory limits. [docs/SSD_STREAMING.md:57-58]() |
| `--ssd-streaming-full-layers N` | For GLM, reserves full routed prefix layers rather than selecting experts across all layers. [docs/SSD_STREAMING.md:60-61]() |
| `--ssd-streaming-cold` | Listed as mainly useful for controlled measurements; normal use should leave expert preloading enabled. [docs/SSD_STREAMING.md:72-74]() |
| `--ssd-streaming-preload-experts N` | Listed as mainly useful for controlled measurements; normal use should leave expert preloading enabled. [docs/SSD_STREAMING.md:72-74]() |

Sources: [docs/SSD_STREAMING.md:10-12](), [docs/SSD_STREAMING.md:14-22](), [docs/SSD_STREAMING.md:40-42](), [docs/SSD_STREAMING.md:44-74]()

### Cache planning in `ds4_ssd`

`ds4_ssd.h` defines `ds4_ssd_cache_plan`, which records the model target, preliminary cache bytes, effective cache bytes, and expert count. It also declares argument parsers, byte-budget conversion, and `ds4_ssd_auto_cache_plan`. [ds4_ssd.h:12-32]()

`ds4_parse_gib_arg` accepts a positive integer with an optional `GB` suffix and converts it to bytes. [ds4_ssd.c:18-44]() `ds4_parse_streaming_cache_experts_arg` distinguishes `GB`-suffixed byte budgets from plain positive integer expert counts. [ds4_ssd.c:46-70]()

`ds4_ssd_auto_cache_plan` validates its inputs, chooses a target percentage, applies an optional model limit, subtracts non-routed weight bytes, and derives an expert count from per-expert size. It caps that count at the model’s expert limit and at `UINT32_MAX`; the resulting effective byte count is the selected expert count multiplied by the per-expert size. [ds4_ssd.c:108-139]()

The optional `DS4_SSD_AUTO_CACHE_PCT` environment variable overrides the caller-provided default only when it parses as an integer from 50 through 95. Invalid values emit a warning and fall back to the default. The implementation comments specifically call out the tradeoff on ROCm streaming: a larger cache can improve decode throughput, but transient memory use can cause the machine to run out of RAM. [ds4_ssd.c:80-105]()

Sources: [ds4_ssd.c:18-44](), [ds4_ssd.c:46-70](), [ds4_ssd.c:80-105](), [ds4_ssd.c:108-139](), [ds4_ssd.h:12-32]()

### SSD-streaming data flow

**Diagram: Routed expert lookup and bounded-cache flow**

```mermaid
flowchart LR
    User["User: --ssd-streaming"]
    CLI["ds4 command-line configuration"]
    Plan["ds4_ssd_auto_cache_plan"]
    Budget["Cache expert count and byte target"]
    MoE["Routed MoE request"]
    Cache["ds4_gpu streaming expert cache"]
    Hit["Expert cache hit"]
    Miss["Expert cache miss"]
    GGUF["GGUF model mapping or file reads"]
    Compute["GPU routed MoE execution"]
    User --> CLI
    CLI --> Plan
    Plan --> Budget
    Budget --> Cache
    MoE --> Cache
    Cache --> Hit
    Cache --> Miss
    Hit --> Compute
    Miss --> GGUF
    GGUF --> Cache
    Cache --> Compute
```

The diagram connects user-facing streaming configuration to the named cache-planning function and GPU cache API. The documentation describes routed experts being served from a bounded cache with misses read from GGUF; the tests invoke `ds4_gpu_routed_moe_batch_tensor` and the streaming-cache controls. [docs/SSD_STREAMING.md:5-8]() [ds4_ssd.c:108-139]() [tests/test_cuda_ssd_cache.c:76-120]()

Sources: [docs/SSD_STREAMING.md:5-8](), [ds4_ssd.c:108-139](), [tests/test_cuda_ssd_cache.c:76-120]()

### CUDA selected-expert reads

DeepSeek V4.1 CUDA prefill reads selected experts in file order and combines adjacent reads by default. Single-token decode retains its original read order. The documentation says this avoids a slowdown with small expert caches and requires no additional flags. [docs/SSD_STREAMING.md:76-82]()

The documented environment switches support comparisons against earlier policies. `DS4_CUDA_ENABLE_SSD_PREFETCH=1` restores whole-next-layer prefetch, and `DS4_CUDA_DISABLE_SSD_SORT_SELECTED_READS=1` restores the original selected-read order. `DS4_CUDA_DISABLE_SSD_PREFETCH=1` overrides prefetch enablement. The experimental `DS4_CUDA_SSD_SORT_SELECTED_READS=1` also sorts single-token loads, but the explicit sort-disable switch takes precedence. These switches use presence semantics: setting one to `0` still enables it. [docs/SSD_STREAMING.md:84-93]()

Sources: [docs/SSD_STREAMING.md:76-93]()

### Memory and performance tuning

More context and more server sessions consume more memory. Metal GLM budgeting includes planned and already resident sessions, but mandatory allocations can still fail; disabling a memory guard does not solve insufficient RAM. [docs/SSD_STREAMING.md:67-70]()

A larger expert cache helps only while the rest of the working set still fits. Non-routed weights are needed for every token, and on Metal they may be kept resident when memory allows. Cache size should therefore be tuned together with context length, session count, prefill headroom, and other memory needs rather than maximized in isolation. [docs/SSD_STREAMING.md:52-55]() [docs/SSD_STREAMING.md:60-70]()

The measurements in the guide are workload references, not guaranteed performance. Generation is described as more sensitive to cache misses than prefill, and the documented results vary with model, prompt, cache size, and workload. [docs/SSD_STREAMING.md:40-42]() [docs/SSD_STREAMING.md:95-117]()

Sources: [docs/SSD_STREAMING.md:40-42](), [docs/SSD_STREAMING.md:52-55](), [docs/SSD_STREAMING.md:60-70](), [docs/SSD_STREAMING.md:95-117]()

### SSD cache test coverage

`tests/test_cuda_ssd_cache.c` runs a non-streamed reference, enables streaming, varies cache budgets, and compares streamed outputs with the reference within a tolerance. It also exercises prefetch start and completion across layers. [tests/test_cuda_ssd_cache.c:71-120]()

`tests/test_metal_ssd_experts.c` checks that persistent full-expert Q4 table overrides are not admitted during SSD streaming. Its batch-cache test varies batch sizes and cache budgets, runs both quality settings, and compares streamed and reference outputs. [tests/test_metal_ssd_experts.c:30-48]() [tests/test_metal_ssd_experts.c:94-143]()

Sources: [tests/test_cuda_ssd_cache.c:71-120](), [tests/test_metal_ssd_experts.c:30-48](), [tests/test_metal_ssd_experts.c:94-143]()

## Engram: disk-backed n-gram rows

### Data model and interface

Engram’s layout describes a token-to-compressed-token map, compressed vocabulary, padding ID, and per-layer hash parameters. The header defines two Engram layers, four-gram history, eight heads, 24 columns, a 256-element dimension, and a 264-byte stored row. [ds4_engram.h:8-24]()

`ds4_engram_history` stores the three previous compressed token IDs, newest first. Copying the structure snapshots the rolling hash state. A dead-history marker is `DS4_ENGRAM_DEAD`. [ds4_engram.h:15-16]() [ds4_engram.h:26-29]()

The disk table is represented by a file descriptor, byte offset, and row count. The header specifies that each GGUF I8 row consists of 256 E4M3 bytes followed by eight original E8M0 scales. It explicitly describes the table descriptor as separate and uncached—not an mmap or Metal model view. [ds4_engram.h:41-50]()

Sources: [ds4_engram.h:8-16](), [ds4_engram.h:26-29](), [ds4_engram.h:41-50]()

### Hashing tokens into table rows

`ds4_engram_layout_valid` checks that the token map and vocabulary sizes are present, compressed IDs and padding are in range, hash multipliers are odd and bounded, each prime is at least two, and the per-layer prime sum matches the declared row count. The header advises validating the layout once at model load. [ds4_engram.c:23-43]() [ds4_engram.h:31-35]()

`ds4_engram_history_reset` initializes the prior-token tail to the dead marker. [ds4_engram.c:45-47]() `ds4_engram_hash` validates its arguments, token IDs, and current history before processing. It maps each token to the compressed vocabulary, applies the optional mask, builds the n-gram IDs from current and historical tokens, and emits row IDs for every layer and column. [ds4_engram.c:49-88]()

A zero mask position breaks n-grams that cross that position. The function still emits rows for masked positions; the header specifies that the graph must suppress Engram at those positions, matching the reference behavior. [ds4_engram.c:63-65]() [ds4_engram.h:33-35]()

Sources: [ds4_engram.c:23-43](), [ds4_engram.c:45-47](), [ds4_engram.c:49-88](), [ds4_engram.h:31-35]()

### Reading rows without loading the table

`ds4_engram_table_open` opens the backing file read-only with close-on-exec, checks that the requested range fits within a regular file, and records the descriptor, offset, and row count. It requests uncached/random-access behavior where supported: on Apple platforms it sets `F_NOCACHE` and disables read-ahead; on systems exposing `POSIX_FADV_RANDOM`, it advises random access. [ds4_engram.c:92-124]()

`ds4_engram_read` reads requested rows using `pread`, which allows reads at offsets without changing a shared file position. The implementation retries interrupted reads and treats an unexpected end of file as an I/O error. [ds4_engram.c:132-145]() [ds4_engram.c:175-181]()

The header documents that `ds4_engram_read` returns F32 storage for BF16-rounded values and does not allocate the whole table; the caller owns the output buffer. It also declares `ds4_engram_read_batch`, which reads multiple columns per token, restores token order after deduplicated disk reads, and bounds temporary storage independently of table size and prefix length. [ds4_engram.h:52-61]()

The source’s E4M3 conversion and lookup-table setup preserve the reference scaling and BF16 rounding. This lookup is a format conversion aid rather than a cache of model rows. [ds4_engram.c:147-173]()

Sources: [ds4_engram.c:92-124](), [ds4_engram.c:132-145](), [ds4_engram.c:147-173](), [ds4_engram.c:175-181](), [ds4_engram.h:52-61]()

### Batched and asynchronous reads

`ds4_engram_read_batch` accepts row IDs with an input stride and writes packed `[token][column][dimension]` output. The header documents bounded temporary storage and bounded concurrent `pread` readers for large macOS batches. [ds4_engram.h:56-61]()

The reusable `ds4_engram_reader` API provides create, start, wait, and free operations for reading a token’s two tables. Tables and IDs are copied at start; the descriptors and output must remain valid until the reader has completed or been freed. Creation failure permits synchronous fallback, and one caller owns the reader. [ds4_engram.h:63-79]()

Sources: [ds4_engram.h:56-61](), [ds4_engram.h:63-79]()

### Engram data flow

**Diagram: Token history to disk-backed Engram output**

```mermaid
flowchart LR
    Tokens["Input token IDs"]
    Layout["ds4_engram_layout"]
    History["ds4_engram_history"]
    Hash["ds4_engram_hash"]
    RowIDs["Rows by token, layer, and column"]
    Table["ds4_engram_table"]
    Read["ds4_engram_read or ds4_engram_read_batch"]
    Output["F32 output with BF16-rounded values"]
    Graph["Model graph suppresses masked positions"]
    Tokens --> Hash
    Layout --> Hash
    History --> Hash
    Hash --> RowIDs
    RowIDs --> Read
    Table --> Read
    Read --> Output
    Tokens --> Graph
    Output --> Graph
```

The diagram maps Engram’s user-facing role—turn token history into disk-backed n-gram features—to the concrete layout, history, hashing, table, and read APIs. Hashing produces row IDs; the table-read functions retrieve row values, while the graph is responsible for suppressing Engram at masked positions. [ds4_engram.c:49-88]() [ds4_engram.h:31-61]()

Sources: [ds4_engram.c:49-88](), [ds4_engram.h:31-61]()

### Engram tests and guarantees

`tests/test_engram.c` checks layout validation, including invalid multipliers, inconsistent row totals, and invalid primes. Its hash tests compare the rolling implementation against an independent full-history formulation and exercise chunked processing, masks, invalid tokens, and history snapshots. [tests/test_engram.c:30-50]() [tests/test_engram.c:52-104]()

The row-read tests create a temporary table, exercise a file offset beyond 32 bits, check the close-on-exec flag, and validate decoded values. The batch tests cover a range of batch sizes, compare batched values to individual row results, and test invalid strides and oversized requests. [tests/test_engram.c:106-164]()

Sources: [tests/test_engram.c:30-50](), [tests/test_engram.c:52-104](), [tests/test_engram.c:106-164]()

## Natural-language concepts mapped to code entities

**Diagram: SSD streaming concepts and implementation identifiers**

```mermaid
flowchart LR
    Capacity["Run a model larger than RAM"]
    Flag["--ssd-streaming"]
    Budget["--ssd-streaming-cache-experts"]
    Planner["ds4_ssd_auto_cache_plan"]
    PlanType["ds4_ssd_cache_plan"]
    Routed["Routed expert lookup"]
    GPUCache["ds4_gpu streaming expert cache"]
    GGUF["GGUF expert data"]
    Capacity --> Flag
    Flag --> Planner
    Budget --> Planner
    Planner --> PlanType
    PlanType --> GPUCache
    Routed --> GPUCache
    GPUCache --> GGUF
```

The diagram associates the capacity goal and command-line controls with the cache planner and GPU expert-cache terminology used in the implementation and tests. [docs/SSD_STREAMING.md:5-8]() [docs/SSD_STREAMING.md:44-58]() [ds4_ssd.c:108-139]() [ds4_ssd.h:12-32]() [tests/test_cuda_ssd_cache.c:76-104]()

Sources: [docs/SSD_STREAMING.md:5-8](), [docs/SSD_STREAMING.md:44-58](), [ds4_ssd.c:108-139](), [ds4_ssd.h:12-32](), [tests/test_cuda_ssd_cache.c:76-104]()

**Diagram: Engram concepts and implementation identifiers**

```mermaid
flowchart LR
    Context["Token context"]
    Rolling["ds4_engram_history"]
    Layout["ds4_engram_layout"]
    Hash["ds4_engram_hash"]
    IDs["Engram row IDs"]
    Disk["ds4_engram_table"]
    Batch["ds4_engram_read_batch"]
    Reader["ds4_engram_reader"]
    Features["Engram feature vectors"]
    Context --> Rolling
    Context --> Hash
    Rolling --> Hash
    Layout --> Hash
    Hash --> IDs
    IDs --> Batch
    Disk --> Batch
    Disk --> Reader
    IDs --> Reader
    Batch --> Features
    Reader --> Features
```

The diagram maps the natural-language idea of looking up n-gram features from token context to the named layout, rolling history, hash, table, batch-read, and reader entities. [ds4_engram.c:49-88]() [ds4_engram.h:18-39]() [ds4_engram.h:41-79]()

Sources: [ds4_engram.c:49-88](), [ds4_engram.h:18-39](), [ds4_engram.h:41-79]()

---

# Page: Speculative Decoding: MTP and DSpark

# Speculative Decoding: MTP and DSpark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DGX_SPARK.md](docs/DGX_SPARK.md)
- [docs/SPECULATIVE_DECODING.md](docs/SPECULATIVE_DECODING.md)
- [docs/STRIX_HALO.md](docs/STRIX_HALO.md)
- [ds4_deepseek41_dspark.h](ds4_deepseek41_dspark.h)
- [gguf-tools/quality-testing/score_official.c](gguf-tools/quality-testing/score_official.c)
- [tests/deepseek41_dspark_reference.py](tests/deepseek41_dspark_reference.py)
- [tests/test_deepseek41_dspark.c](tests/test_deepseek41_dspark.c)
- [tests/test_dspark_confidence_input.py](tests/test_dspark_confidence_input.py)
- [tests/test_dspark_eos_contract.py](tests/test_dspark_eos_contract.py)
- [tests/test_dspark_rewind.py](tests/test_dspark_rewind.py)
- [tests/test_mmvq.cu](tests/test_mmvq.cu)
- [tests/test_quality_api.c](tests/test_quality_api.c)
- [tests/test_server_speculative_stop.py](tests/test_server_speculative_stop.py)

</details>



This page details the speculative decode subsystem in DwarfStar (`ds4`), covering Multi-Token Prediction (MTP) draft heads for GLM and Qwen models, the external DSpark support-model runtime for DeepSeek V4 and V4.1 (`ds4_deepseek41_dspark.h`), verifier batching, acceptance and rewind semantics, EOS contract handling, confidence/window controls, and verification test fixtures.

---

## 1. Subsystem Architecture and Overview

Speculative decoding in `ds4` proposes multiple future tokens using a lighter draft block or support model, followed by a parallel verification pass over the main target model [docs/SPECULATIVE_DECODING.md:5-7](). Speculation is strictly opt-in and does not accelerate prefill phases [docs/SPECULATIVE_DECODING.md:7-9]().

The engine supports two primary paradigms:
1. **External Support Models (DSpark)**: Used by DeepSeek V4 Flash and V4.1 Flash. DSpark runs as an auxiliary support GGUF file that proposes up to five future tokens [docs/SPECULATIVE_DECODING.md:13-16]().
2. **Built-in Multi-Token Prediction (MTP)**: Used by GLM 5.2/5.3 and Qwen3.8 Flash Next, where draft prediction layers and n-gram tables are integrated directly into the main model GGUF [docs/SPECULATIVE_DECODING.md:80-104]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Prompt Text"] --> B["Target Model Prefill"]
        B --> C["Token Generation / Speculation"]
    end

    subgraph "Code Entity Space"
        C --> D["ds41_dspark (ds4_deepseek41_dspark.h)"]
        D --> E["ds41_dspark_alloc (ds4_deepseek41_dspark.h)"]
        D --> F["ds41_dspark_capture (ds4_deepseek41_dspark.h)"]
        E --> G["ds4_sessions_eval_batch (gguf-tools/quality-testing/score_official.c)"]
        G --> H["ds4_session_rewind_speculative (tests/test_deepseek41_dspark.c)"]
    end
```

Sources: `docs/SPECULATIVE_DECODING.md`, `ds4_deepseek41_dspark.h`, `tests/test_deepseek41_dspark.c`, `gguf-tools/quality-testing/score_official.c`.

---

## 2. DeepSeek V4.1 DSpark Runtime (`ds4_deepseek41_dspark.h`)

The DSpark runtime for DeepSeek V4.1 is implemented in `ds4_deepseek41_dspark.h`. It manages draft windows, target stages, Markov embedding projections, and verifier rows [ds4_deepseek41_dspark.h:9-25]().

The core state structure `ds41_dspark` tracks weight pointers, prefill batch rows, target tensors, draft windows, confidence scores, and verification scratch buffers [ds4_deepseek41_dspark.h:9-25]().

```mermaid
graph TD
    subgraph "Runtime Initialization & Capture"
        I["ds4_engine_open"] --> A["ds41_dspark_alloc (ds4_deepseek41_dspark.h)"]
        A --> B["ds41_dspark_reset (ds4_deepseek41_dspark.h)"]
        C["Main Model Step"] --> D["ds41_dspark_capture (ds4_deepseek41_dspark.h)"]
        D --> E["ds4_gpu_hc_weighted_sum_tensor"]
        E --> F["ds4_gpu_dsv41_quantize"]
    end
```

Sources: `ds4_deepseek41_dspark.h`.

### Key Lifecycle Functions
* `ds41_dspark_alloc(const ds4_dspark_weights *dw)`: Allocates the DSpark draft graph structure, verifying 3 stages, draft window constraints (`DS41_DRAFT_WINDOW = 128u`), and verify row parameters (`DS41_VERIFY_ROWS = 6u`) [ds4_deepseek41_dspark.h:71-119]().
* `ds41_dspark_reset(ds41_dspark *d)`: Clears position arrays, resets KV validity flags (`kv_valid = false`), and zeros verification counts [ds4_deepseek41_dspark.h:27-34]().
* `ds41_dspark_capture(ds41_dspark *d, uint32_t layer, uint32_t pos, const ds4_gpu_tensor *residual, uint32_t rows)`: Captures target model intermediate residual activations across target layers to seed the draft predictor window [ds4_deepseek41_dspark.h:121-141]().
* `ds41_dspark_free(ds41_dspark *d)`: Frees GPU tensor allocations for target views, window buffers, Markov projections, confidence inputs, and host-side verification logits [ds4_deepseek41_dspark.h:36-69]().

Sources: `ds4_deepseek41_dspark.h`.

---

## 3. Verifier Batching, Acceptance, and Rewind Semantics

Speculative verification tests proposed tokens in a single parallel batch pass [docs/SPECULATIVE_DECODING.md:5-7]().

### Acceptance Policies
* **Opportunistic Sampling (Default for $T > 0$)**: Ordinary tokens use requested sampling settings, but matching greedy draft tokens are accepted directly. Sampling resumes when the proposed suffix diverges [docs/SPECULATIVE_DECODING.md:115-118]().
* **Exact Sampling (`--mtp-exact-sampling`)**: Preserves the target model's exact probability distribution. Greedy proposals are accepted based on target-to-draft probability ratios, and rejections sample from the remaining probability mass [docs/SPECULATIVE_DECODING.md:120-124]().

### Rewind and Snapshot Semantics
When a verified block crosses a tool/sampling-mode boundary or encounters rejections, the engine rewinds to the block start using speculative checkpoints [docs/SPECULATIVE_DECODING.md:125-131]().

Functions managing this workflow include:
* `ds4_session_rewind_speculative(ds4_session *s, int target_len)`: Restores session frontiers and recurrent state without replaying full prefill [docs/SPECULATIVE_DECODING.md:128-131](). This function is tested in `tests/test_dspark_rewind.py` [tests/test_dspark_rewind.py:22]().
* `spec_frontier_snapshot` and `spec_frontier_restore`: Capture and restore session state indices [tests/test_dspark_eos_contract.py:116-124]().
* `dspark_rewind_begin` and `dspark_rewind_keep`: Enforce boundary and checkpoint integrity during rewind [tests/test_dspark_eos_contract.py:126-133]() and [tests/test_dspark_rewind.py:20-21]().

Sources: `docs/SPECULATIVE_DECODING.md`, `tests/test_dspark_eos_contract.py`, `tests/test_dspark_rewind.py`.

---

## 4. EOS Contract, Confidence, and Window Controls

Speculative execution must strictly respect end-of-sequence (EOS) tokens and thinking mode boundaries [tests/test_dspark_eos_contract.py:107-109]().

### Controls and Parameters
* **Confidence Pruning (`--dspark-confidence`)**: Single-Spark Q2 configurations apply a default confidence pruning threshold of `0.4` to avoid unproductive drafting cycles [docs/SPECULATIVE_DECODING.md:46-47](). Two-Spark and exact-sampling modes disable confidence pruning or use stricter thresholds (`0.8`) [docs/SPECULATIVE_DECODING.md:46-47]().
* **Draft Windows**: V4.1 DSpark uses a draft window of 128 tokens (`DS41_DRAFT_WINDOW = 128u`) and proposes up to 5 draft rows (`DS41_DRAFT_ROWS = 5u`) [ds4_deepseek41_dspark.h:5-6](). Restored sessions warm this draft window with 128 ordinary tokens before speculation resumes [docs/SPECULATIVE_DECODING.md:75-77]().
* **Stop Token Integration**: `ds4_token_is_stop_for_think_mode` verifies whether a proposed draft token acts as a termination or stop condition under the active think mode [tests/test_dspark_eos_contract.py:107-109]().
* **Confidence Input**: The `dspark_eval_confidence0_runtime` and `dspark_apply_markov_confidence_lazy_runtime` functions, tested in `tests/test_dspark_confidence_input.py`, ensure that confidence calculations correctly use pre-normalized `hc_head` rows [tests/test_dspark_confidence_input.py:23-26]().

Sources: `docs/SPECULATIVE_DECODING.md`, `ds4_deepseek41_dspark.h`, `tests/test_dspark_eos_contract.py`, `tests/test_dspark_confidence_input.py`.

---

## 5. MTP for GLM and Qwen

Built-in MTP models do not require external support files [docs/SPECULATIVE_DECODING.md:80-91]().

* **GLM MTP (`--mtp`)**: GLM 5.2/5.3 embed draft blocks directly inside the main GGUF. The runtime commits up to two tokens per verification cycle [docs/SPECULATIVE_DECODING.md:80-91](). `--mtp-timing` enables acceptance and timing instrumentation [docs/SPECULATIVE_DECODING.md:88-89]().
* **Qwen3.8 Flash Next MTP**: Combines embedded MTP layers with native BF16 n-gram tables (`gguf/Qwen3.8-Flash-Next-Q2.gguf`) [docs/SPECULATIVE_DECODING.md:92-100](). The adaptive policy (`DS4_QWEN4_MTP_DEPTH=0` default) drafts one token ahead and dynamically engages a second chained draft step during perfect acceptance, disengaging upon rejections [docs/SPECULATIVE_DECODING.md:105-111]().

Sources: `docs/SPECULATIVE_DECODING.md`.

---

## 6. Acceptance Fixtures and Verification Harnesses

The codebase includes test harnesses that validate speculative execution logic, EOS contracts, and tensor consistency without requiring live hardware accelerators [tests/test_dspark_eos_contract.py:1-7]().

* `tests/test_dspark_eos_contract.py`: Mocks target states and tests `ds4_session_eval_dspark_speculative_argmax`, commit/frontier ownership, tensor parallel flags, and rollback semantics [tests/test_dspark_eos_contract.py:1-7,20-22]().
* `tests/test_deepseek41_dspark.c`: Performs runtime verification checks, evaluating causal max differences across candidate masks and session verification commits (`ds41_session_verify`, `ds41_session_commit`) [tests/test_deepseek41_dspark.c:128-136](). This test also includes `check_candidate_mask` for validating attention candidate block selection [tests/test_deepseek41_dspark.c:25-62]().
* `gguf-tools/quality-testing/score_official.c`: Provides evaluation hooks (`--mtp-model`, `--verify-batch`) to score local inference against official reference dumps [gguf-tools/quality-testing/score_official.c:35-37](). This file also contains `sync_prompt` for testing continued prefill scenarios [gguf-tools/quality-testing/score_official.c:81-94]().
* `tests/test_dspark_confidence_input.py`: Verifies that the DSpark confidence calculation correctly reads pre-normalized `hc_head` rows [tests/test_dspark_confidence_input.py:1-7]().
* `tests/test_dspark_rewind.py`: Exercises DSpark rewind helpers against checked, bounded host mocks, validating `dspark_rewind_begin`, `dspark_rewind_keep`, `ds4_session_restore_speculative_prefix`, `dspark_rewind_recent`, and `ds4_session_rewind_speculative` [tests/test_dspark_rewind.py:1-7,20-22]().

Sources: `tests/test_dspark_eos_contract.py`, `tests/test_deepseek41_dspark.c`, `gguf-tools/quality-testing/score_official.c`, `tests/test_dspark_confidence_input.py`, `tests/test_dspark_rewind.py`.

---

# Page: Vision and Multimodal Support

# Vision and Multimodal Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4_deepseek4_vision_gpu.cuh](ds4_deepseek4_vision_gpu.cuh)
- [ds4_glm53_vision_gpu.cuh](ds4_glm53_vision_gpu.cuh)
- [metal/glm53_vision.metal](metal/glm53_vision.metal)
- [tests/compare_glm53_vision_embeddings.py](tests/compare_glm53_vision_embeddings.py)
- [tests/test_glm53_vision_engine.c](tests/test_glm53_vision_engine.c)
- [tests/test_glm53_vision_prompt.c](tests/test_glm53_vision_prompt.c)
- [tests/test_image_decode.c](tests/test_image_decode.c)
- [tests/test_server_vision_agent.py](tests/test_server_vision_agent.py)
- [tests/test_server_vision_cache.py](tests/test_server_vision_cache.py)
- [tests/vision-fixtures/jpeg/README.md](tests/vision-fixtures/jpeg/README.md)
- [tests/vision-fixtures/jpeg/generate.sh](tests/vision-fixtures/jpeg/generate.sh)
- [tests/vision-fixtures/jpeg/prog_ac_refine_zrl_420.jpg](tests/vision-fixtures/jpeg/prog_ac_refine_zrl_420.jpg)
- [tests/vision-fixtures/jpeg/prog_ac_refine_zrl_gray.jpg](tests/vision-fixtures/jpeg/prog_ac_refine_zrl_gray.jpg)
- [tests/vision-fixtures/jpeg/prog_sos_se_oob.jpg](tests/vision-fixtures/jpeg/prog_sos_se_oob.jpg)
- [third_party/iris/jpeg.h](third_party/iris/jpeg.h)

</details>



## Purpose and Scope

This page details the vision and multimodal support architecture in DwarfStar (`ds4`), focusing on how images are ingested, decoded, preencoded into embedding vectors, accelerated via GPU kernels, and integrated into chat prompts and session caching paths. It covers the `third_party/iris` decoder integration, vision encoder APIs (`ds4_engine_vision_encode_*`), GPU implementations (`ds4_glm53_vision_gpu.cuh`, `ds4_deepseek4_vision_gpu.cuh`, and `metal/glm53_vision.metal`), vision test fixtures, and server-side multimodal input handling.

Sources: `tests/test_glm53_vision_prompt.c:1-57`[], `tests/test_image_decode.c:1-32`[]

---

## 1. Image Decoding and the Iris Decoder (`third_party/iris`)

Image ingestion begins with decoding raw file or memory bytes into uncompressed RGB or grayscale pixel buffers. DwarfStar embeds the Iris JPEG and PNG decoding library under `third_party/iris/` [third_party/iris/jpeg.h:1-47](). 

To ensure safety and robustness against malformed or untrusted inputs on server endpoints, local modifications enforce stringent memory and dimension bounds, alongside decoder patches for progressive JPEGs [third_party/iris/jpeg.h:34-47]().

```c
#ifndef JPEG_MAX_INPUT_BYTES
#define JPEG_MAX_INPUT_BYTES (64u * 1024u * 1024u)
#endif
#ifndef JPEG_MAX_DIMENSION
#define JPEG_MAX_DIMENSION 16384
#endif
#ifndef JPEG_MAX_PIXELS
#define JPEG_MAX_PIXELS (64u * 1024u * 1024u)
#endif
```
*(Cited from [third_party/iris/jpeg.h:38-46]())*

The decoder handles baseline DCT (`SOF0`) and progressive DCT (`SOF2`) streams with 4:4:4, 4:2:2, and 4:2:0 chroma subsampling [third_party/iris/jpeg.h:5-26](). Key enhancements include:
- **ZRL Fixes**: Correcting successive-approximation AC refinement (`Ss=1, Se=63, Ah=2, Al=1`) where zero-run lengths (`ZRL`) with `run=15, size=0` could overconsume bitstream correction bits [tests/vision-fixtures/jpeg/README.md:1-10]().
- **Chroma Interpolation**: Centered 2x chroma upsampling matching `libjpeg-turbo` bit-exactly [tests/vision-fixtures/jpeg/README.md:11-16]().
- **Memory Decoders**: Exposing `jpeg_load_mem` and file-backed loaders returning an allocated `jpeg_image` structure [third_party/iris/jpeg.h:56-78]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawJPEGFileBytes"]
    end
    subgraph "CodeEntitySpace"
        B["ds4_image_decode_file"] --> C["jpeg_load_mem"]
        C --> D["jpeg_image"]
    end
    A --> B
```
*Figure 1: Ingestion flow from raw file bytes to the Iris decoder structure.*

Sources: `third_party/iris/jpeg.h:1-100`[], `tests/vision-fixtures/jpeg/README.md:1-17`[]

---

## 2. Vision Encoders and Preprocessing API

Once decoded into `ds4_image` buffers, images undergo model-specific preprocessing (such as grid patching for GLM 5.3 or DeepSeek V4) before being passed to the vision encoder network.

The core engine exports vision embedding utilities [tests/test_glm53_vision_prompt.c:141-158]():
- `ds4_engine_vision_encode_file(engine, path, &embedding, error, sizeof(error))` [tests/test_glm53_vision_prompt.c:153-154](): Loads and encodes an image file into a `ds4_vision_embedding` descriptor.
- `ds4_image_preprocess_glm53(&patches, &image, 16u, 8000u, error, sizeof(error))` [tests/test_image_decode.c:1-2](), [tests/test_glm53_vision_engine.c:103-105](): Performs GLM 5.3 patch extraction, scaling, and reordering.
- `ds4_prompt_append_vision(engine, &prompt, &span, &embedding, error, sizeof(error))` [tests/test_glm53_vision_prompt.c:157-158](): Inserts vision token markers and placeholder spans into a token prompt stream.

| Structure / Function | Role / Description |
| --- | --- |
| `ds4_vision_embedding` | Holds token count, width, height, content dimensions, and contiguous `float` embedding vector data [tests/test_glm53_vision_engine.c:35-99]() |
| `ds4_vision_span` | Tracks the token range and metadata of an embedded image within a chat prompt |
| `ds4_image_patches` | Intermediate CPU/GPU tensor holding extracted and aligned image patches before projection |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ImageInputPath"]
    end
    subgraph "CodeEntitySpace"
        B["ds4_engine_vision_encode_file"] --> C["ds4_image_decode_file"]
        C --> D["ds4_image_preprocess_glm53"]
        D --> E["ds4_vision_embedding"]
    end
    A --> B
```
*Figure 2: Vision encoder pipeline mapping image inputs to embedding descriptors.*

Sources: `tests/test_glm53_vision_prompt.c:141-158`[], `tests/test_glm53_vision_engine.c:31-127`[]

---

## 3. GPU Kernels for GLM 5.3 and DeepSeek V4

Vision transformer layers execute specialized GPU kernels across Metal, CUDA, and ROCm backends. 

### DeepSeek V4 Vision-Exp Operations
Shared CUDA/ROCm headers define weight descriptors and low-level kernels for DeepSeek V4 Flash Vision-Exp blocks [ds4_deepseek4_vision_gpu.cuh:1-37]():
- `deepseek4_vision_round_bf16_kernel`: Quantizes/rounds intermediate float tensors to bfloat16 precision [ds4_deepseek4_vision_gpu.cuh:43-56]().
- `deepseek4_vision_qkv_rope_kernel`: Fuses QKV bias addition, bfloat16 rounding, and 2D Rotary Positional Embeddings (RoPE) [ds4_deepseek4_vision_gpu.cuh:58-110]().
- `deepseek4_vision_swiglu_split_kernel`: Computes split-tensor SwiGLU activation [ds4_deepseek4_vision_gpu.cuh:112-126]().
- `deepseek4_vision_aligner_reorder_kernel`: Rearranges spatial patch grids for alignment projection [ds4_deepseek4_vision_gpu.cuh:137-159]().

### GLM 5.3 Vision Operations
GLM 5.3 vision layers rely on custom RMS normalization, bias addition, and attention shaders [ds4_glm53_vision_gpu.cuh:1-37]():
- `glm53_vision_rms_kernel`: Computes root-mean-square normalization with shared-memory reduction [ds4_glm53_vision_gpu.cuh:71-96]().
- `glm53_vision_qkv_rope_kernel`: Fuses QKV projection, per-head normalization, and 2D spatial RoPE [ds4_glm53_vision_gpu.cuh:98-168]().
- `metal/glm53_vision.metal`: Implements corresponding Metal compute shaders for Apple Silicon acceleration [metal/glm53_vision.metal:1-272]().

Sources: `ds4_deepseek4_vision_gpu.cuh:1-178]`, `ds4_glm53_vision_gpu.cuh:1-184`[], `metal/glm53_vision.metal:1-273`[]

---

## 4. Server-Side Image Input, Prompt Integration, and Caching

The server-side HTTP API (`ds4-server`) parses multimodal chat completion requests containing base64 data URLs or image links, routing them through session synchronization paths [tests/test_server_vision_cache.py:31-45]().

```c
    if (ds4_session_sync_multimodal(session, &prompt, &span, 1,
                                    error, sizeof(error)) != 0) goto done;
    if (!ds4_session_has_vision_state(session) ||
        !ds4_session_vision_state_matches(session, &span, 1) ||
        ds4_session_vision_state_matches(session, NULL, 0)) {
        snprintf(error, sizeof(error), ...);
    }
```
*(Cited from [tests/test_glm53_vision_prompt.c:167-172]())*

### Caching and Replay Semantics
Server-side caching policies (`tests/test_server_vision_cache.py`) verify that:
- Repeated queries reusing identical image prefixes hit the cached KV state (`prompt_tokens_details.cached_tokens > 0`) [tests/test_server_vision_cache.py:61-66]().
- Swapping or omitting an image correctly invalidates the prefix cache [tests/test_server_vision_cache.py:126-132]().
- Multi-image conversational turns maintain correct context compaction and Live Continuation state [tests/test_server_vision_cache.py:69-97]().

Sources: `tests/test_server_vision_cache.py:31-97]`, `tests/test_glm53_vision_prompt.c:167-172`[]

---

## 5. Vision Fixtures and Validation Infrastructure

DwarfStar includes a test harness suite to guarantee bit-exact parity and numerical stability across backends.

- **Progressive JPEG Fixtures**: Located under `tests/vision-fixtures/jpeg/`, including `prog_ac_refine_zrl_gray.jpg` and `prog_ac_refine_zrl_420.jpg`, exercising ZRL AC-refinement edge cases [tests/vision-fixtures/jpeg/README.md:1-16](). These fixtures are generated by `tests/vision-fixtures/jpeg/generate.sh` using `libjpeg-turbo cjpeg` [tests/vision-fixtures/jpeg/generate.sh:1-61]().
- **Embedding Comparison**: `tests/compare_glm53_vision_embeddings.py` computes max absolute error, mean absolute error, RMS, and cosine similarity against accepted reference `.f32` dumps [tests/compare_glm53_vision_embeddings.py:10-54](). The strict pass criteria require cosine similarity $\ge 0.995$ and max absolute error $\le 0.06$ [tests/compare_glm53_vision_embeddings.py:51-53]().
- **Integration Test Binaries**: `tests/test_glm53_vision_prompt.c` and `tests/test_glm53_vision_engine.c` automate round-trip vision prompt construction, execution, and repeatability assertions [tests/test_glm53_vision_prompt.c:36-172](), [tests/test_glm53_vision_engine.c:17-130]().

Sources: `tests/compare_glm53_vision_embeddings.py:1-58]`, `tests/vision-fixtures/jpeg/README.md:1-17]`, `tests/test_glm53_vision_prompt.c:1-172`[], `tests/vision-fixtures/jpeg/generate.sh:1-61`[]

---

# Page: GPU Backends

# GPU Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4_gpu.h](ds4_gpu.h)

</details>



The GPU acceleration layer in `ds4` provides high-performance inference across Apple Silicon, NVIDIA, and AMD hardware. It unifies Metal, CUDA, and ROCm execution behind a common C interface defined in `ds4_gpu.h` [ds4_gpu.h:1-12](), allowing the core inference engine in `ds4.c` to remain platform-agnostic while executing hardware-optimized kernels.

Sources: [ds4_gpu.h:1-12]()

---

## Shared GPU Interface (`ds4_gpu.h`)

The shared abstraction layer manages device memory allocation, command queue scheduling, and weight mapping. Tensors (`ds4_gpu_tensor`) remain resident on the device across the entire prefill and decode sequence [ds4_gpu.h:17-25](). Key functions include tensor lifecycle management (`ds4_gpu_tensor_alloc`, `ds4_gpu_tensor_alloc_managed`) [ds4_gpu.h:72-73](), command batching (`ds4_gpu_begin_commands`, `ds4_gpu_flush_commands`) [ds4_gpu.h:102-104](), and specialized operations like `ds4_gpu_moe_handoff_pack_tensor` [ds4_gpu.h:87-93]() for Mixture-of-Experts (MoE) streaming and tensor parallelism.

#### Code Entity Map: Unified GPU Abstraction

```mermaid
graph TD
    subgraph "Core Engine Space"
        A["ds4_engine_forward"] --> B["ds4_gpu_begin_commands"]
        B --> C["ds4_gpu_tensor_alloc"]
        C --> D["ds4_gpu_moe_handoff_pack_tensor"]
        D --> E["ds4_gpu_flush_commands"]
    end

    subgraph "Interface Space (ds4_gpu.h)"
        B_IF["ds4_gpu_begin_commands"]
        C_IF["ds4_gpu_tensor_alloc"]
        D_IF["ds4_gpu_moe_handoff_pack_tensor"]
        E_IF["ds4_gpu_flush_commands"]
    end

    subgraph "Backend Runtime Space"
        M["ds4_metal.m"]
        CU["ds4_cuda.cu"]
        RO["ds4_rocm.cu"]
    end

    B --- B_IF
    C --- C_IF
    D --- D_IF
    E --- E_IF

    B_IF --> M
    C_IF --> M
    D_IF --> M
    E_IF --> M

    B_IF --> CU
    C_IF --> CU
    D_IF --> CU
    E_IF --> CU

    B_IF --> RO
    C_IF --> RO
    D_IF --> RO
    E_IF --> RO
```
Sources: [ds4_gpu.h:46-105]()

---

## Metal Runtime and Tensor API

The Metal backend (`ds4_metal.m` / `ds4_metal.h`) provides the acceleration layer for Apple Silicon using Objective-C and Metal compute shaders. It handles device and command-queue initialization, zero-copy GGUF weight mapping via Metal buffers, expert streaming caches for MoE models, and timeline profiling hooks. Specific Metal-only features include `ds4_gpu_v41_off` for DeepSeek V4.1 fast path opt-outs [ds4_gpu.h:49-63]() and parallel FFN execution functions like `ds4_gpu_parallel_ffn_start` [ds4_gpu.h:110-124](). Shaders are organized into dedicated files covering attention (`flash_attn.metal`), quantization (`dsv4_kv.metal`, `dsv4_rope.metal`), MoE (`moe.metal`), dense projections (`dense.metal`), and utilities (`norm.metal`, `softmax.metal`).

For details, see [Metal Runtime and Tensor API](#3.1).

Sources: [ds4_gpu.h:48-70](), [ds4_gpu.h:107-169]()

---

## CUDA Backend

The CUDA backend (`ds4_cuda.cu`) supports NVIDIA hardware with specialized lifecycle management, device/managed/pinned allocation tiers, and zero-copy weight mapping via `cudaHostRegister`. It includes optimized prefill and decode attention kernels, YaRN RoPE scaling, MoE router top-k operations, and decode-island graph capture. Multi-GPU tensor parallelism and expert parallelism are orchestrated through dedicated placement tables, alongside vendored `llama.cpp` MMQ prefill routines (`cuda/mmq/`).

For details, see [CUDA Backend](#3.2).

---

## ROCm / HIP Backend

The ROCm backend (`ds4_rocm.cu`) targets AMD Linux environments—most notably Strix Halo (`gfx1151`) APUs—using a CUDA-to-HIP compatibility shim (`ds4_rocm.h`). It integrates `rocBLAS`, `hipBLASLt`, and `rocWMMA` primitives for high-throughput matrix multiplication and quantized execution, while adapting custom MoE routers, KV compressors, and GLM 5.3 KDA recurrent kernels.

For details, see [ROCm / HIP Backend](#3.3).

---

#### Backend Capability Matrix

```mermaid
graph LR
    subgraph "Backend Capabilities"
        M["Metal (Apple Silicon)"] --> |"Unified Memory & Zero-Copy"| T1["Graph Batching & TP"]
        M --> FFN["Parallel FFN (ds4_gpu_parallel_ffn_start)"]
        CU["CUDA (NVIDIA Linux)"] --> |"Graph Capture & P2P RDMA"| T2["MMQ / Multi-GPU TP"]
        RO["ROCm (AMD Strix Halo)"] --> |"hipBLASLt & rocWMMA"| T3["gfx1151 Tuning"]
    end
```
Sources: [ds4_gpu.h:107-169]()

---

# Page: Metal Runtime and Tensor API

# Metal Runtime and Tensor API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4.c](ds4.c)
- [ds4_metal.m](ds4_metal.m)
- [tests/test_metal_command_memory.c](tests/test_metal_command_memory.c)
- [tests/test_metal_ssd_experts.c](tests/test_metal_ssd_experts.c)

</details>



## Purpose and scope

The Metal runtime is the Objective-C boundary between the C inference engine and Metal: the C side owns model semantics and graph scheduling, while `ds4_metal.m` owns Metal objects, tensor storage, command batching, and wrappers around shader kernels. This parent page summarizes that runtime and its tensor API; kernel families are covered in the child pages. [ds4_metal.m:29-38]()

Sources: [ds4_metal.m:29-38]()

## Runtime lifecycle and command submission

The public GPU API exposes initialization and cleanup, tensor operations, and command-batching controls. On Metal, `ds4_gpu_init()` sets up the device, command queue, and shader library; work is recorded and submitted through the command API. Metal decodes are eager rather than using the CUDA decode-graph capture path. [ds4_gpu.h:46-82]()[ds4_metal.m:54-60]()[ds4.c:163-169]()

**Runtime lifecycle: system roles mapped to code entities**

```mermaid
flowchart LR
    Engine["C engine graph scheduling"] --> Init["ds4_gpu_init()"]
    Init --> Device["g_device"]
    Init --> Queue["g_queue"]
    Init --> Library["g_library"]
    Engine --> Begin["ds4_gpu_begin_commands()"]
    Begin --> Batch["g_batch_cb and g_batch_enc"]
    Batch --> Dispatch["Metal kernel wrappers"]
    Dispatch --> Flush["ds4_gpu_flush_commands()"]
    Flush --> Cleanup["ds4_gpu_cleanup()"]
```

Sources: [ds4_metal.m:29-38]()[ds4_metal.m:54-60]()[ds4_gpu.h:46]()[ds4_gpu.h:79-82]()

The tensor-resident API is intended to keep activations, KV state, and scratch buffers device-owned across prefill and decode command sequences. The API includes allocation, views, reads, writes, copies, and command submission; see [Attention, KV and RoPE Metal Kernels](#3.1.1), [MoE, Projection and Activation Metal Kernels](#3.1.2), and [Utility Metal Kernels](#3.1.3) for the shader-level details. [ds4_gpu.h:13-21]()[ds4_gpu.h:46-82]()

Sources: [ds4_gpu.h:13-21]()[ds4_gpu.h:46-82]()

## Tensor storage and model-map binding

`ds4_gpu_tensor` is an opaque GPU tensor handle. The API provides ordinary and managed allocation, subrange views, byte-size inspection, host access, and tensor copy operations. [ds4_gpu.h:22-25]()[ds4_gpu.h:49-63]()

The model loader uses `mmap`; model tensor data can remain in the kernel page cache until accessed, or be exposed to Metal by wrapping mapping slices as no-copy `MTLBuffer`s. This connects GGUF weight storage to GPU kernel dispatch without requiring a second copy of the model weights. [ds4.c:11-14]()

| Concern | Code-level entry point | Role |
|---|---|---|
| Tensor allocation and views | `ds4_gpu_tensor_alloc`, `ds4_gpu_tensor_alloc_managed`, `ds4_gpu_tensor_view` | Create tensor storage or a view into existing storage. [ds4_gpu.h:49-53]() |
| Host access and transfer | `ds4_gpu_tensor_contents`, `ds4_gpu_tensor_write`, `ds4_gpu_tensor_read`, `ds4_gpu_tensor_copy` | Access or move tensor data. [ds4_gpu.h:54-63]() |
| Model weights | `mmap`-backed model map | Provide mapping slices that Metal can wrap as no-copy buffers. [ds4.c:11-14]() |

**Model weights: system names mapped to code entities**

```mermaid
flowchart LR
    GGUF["GGUF tensor data"] --> Map["mmap model map"]
    Map --> Slice["mapping slice"]
    Slice --> NoCopy["no-copy MTLBuffer"]
    NoCopy --> Wrapper["Metal kernel wrapper"]
    Tensor["ds4_gpu_tensor"] --> Wrapper
    Wrapper --> Batch["g_batch_enc"]
    Batch --> GPU["Metal GPU execution"]
```

Sources: [ds4.c:11-14]()[ds4_metal.m:29-38]()[ds4_gpu.h:22-25]()[ds4_gpu.h:79-82]()

## Expert streaming and profiling

The Metal runtime includes an expert streaming cache for workloads that cannot keep all expert weights resident at once. The public GPU API also exposes streaming-related entry points; detailed SSD-streaming behavior is covered by the engine’s streaming documentation rather than this runtime overview. [ds4_gpu.h:83-83]() The `ds4_gpu_set_model_map_spans` function allows setting multiple disjoint memory spans for the model map, which is crucial for managing large models that might not be contiguous in memory. [tests/test_metal_ssd_experts.c:74]()

Optional encoder timeline diagnostics can record per-dispatch kernel names, dispatch dimensions, and GPU timestamps. The instrumentation is controlled by `DS4_METAL_ENCODER_TIMELINE`; its pass boundaries add serialization, so the documented purpose is to inspect execution order and gaps rather than treat timings as unperturbed measurements. [ds4_metal.m:62-76]()[ds4_metal.m:91-98]()

Sources: [ds4_gpu.h:83-83]()[ds4_metal.m:62-76]()[ds4_metal.m:91-98]()[tests/test_metal_ssd_experts.c:74]()

## Quality flag and kernel families

The runtime’s quality flag selects between quality/performance behavior for supported operations. Kernel-specific behavior belongs in the child pages: [Attention, KV and RoPE Metal Kernels](#3.1.1) covers attention, KV, and rotary paths; [MoE, Projection and Activation Metal Kernels](#3.1.2) covers expert and dense operations; and [Utility Metal Kernels](#3.1.3) covers supporting shaders and dispatch. [ds4_metal.m:751]()[ds4_metal.m:1078-1093]()

Sources: [ds4_metal.m:751]()[ds4_metal.m:1078-1093]()

## Child pages

| Page | Scope |
|---|---|
| [Attention, KV and RoPE Metal Kernels](#3.1.1) | Attention variants, KV quantization and compression, RoPE, and related helpers. |
| [MoE, Projection and Activation Metal Kernels](#3.1.2) | Routed experts, dense projections, activations, hyper-connections, and Qwen kernels. |
| [Utility Metal Kernels](#3.1.3) | Supporting shader families and their dispatch. |

Sources: [ds4_metal.m:29-38]()

---

# Page: Attention, KV and RoPE Metal Kernels

# Attention, KV and RoPE Metal Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metal/argsort.metal](metal/argsort.metal)
- [metal/dsv4_kv.metal](metal/dsv4_kv.metal)
- [metal/dsv4_rope.metal](metal/dsv4_rope.metal)
- [metal/flash_attn.metal](metal/flash_attn.metal)
- [metal/moe.metal](metal/moe.metal)
- [rocm/ds4_rocm_compressor.cuh](rocm/ds4_rocm_compressor.cuh)

</details>



## Purpose and scope

This page documents the Metal shader code shown for attention support, KV transformations, rotary embeddings, top-k sorting, and tensor copies. It focuses on the visible implementations and their data layouts; the provided excerpts do not include the full `flash_attn.metal`, `dsv4_kv.metal`, or `dsv4_rope.metal` files, so behavior beyond those excerpts is not described here. [metal/flash_attn.metal:1-219](), [metal/dsv4_kv.metal:1-205](), [metal/dsv4_rope.metal:1-186]()

Sources: [metal/flash_attn.metal:1-219](), [metal/dsv4_kv.metal:1-205](), [metal/dsv4_rope.metal:1-186]()

## 1. FlashAttention support (`metal/flash_attn.metal`)

The visible portion of `flash_attn.metal` defines argument structures for padding, block scanning, and two attention-kernel families: the general `ds4_metal_args_flash_attn_ext` and the vector-oriented `ds4_metal_args_flash_attn_ext_vec`. The excerpts show the padding and block-scan kernels, but do not include the attention-kernel bodies or host dispatch logic. [metal/flash_attn.metal:31-132](), [metal/flash_attn.metal:137-219]()

Sources: [metal/flash_attn.metal:31-132](), [metal/flash_attn.metal:137-219]()

### Padding and block scanning

`kernel_flash_attn_ext_pad` copies K/V cache rows into a padded layout. Its `FC_flash_attn_ext_pad_ncpsg` function constant sets the padding chunk width `C`; the kernel computes the final partial chunk from `ne11 % C`. For rows beyond that partial chunk, it writes zero bytes to K and V. When the mask function constant is enabled, it copies valid mask entries and fills padding entries with `-MAXHALF`. [metal/flash_attn.metal:134-156](), [metal/flash_attn.metal:161-200]()

`kernel_flash_attn_ext_blk` is identified in its comment as a mask scan that marks blocks for the non-vector attention kernel to skip when entirely masked or zero. The visible excerpt begins its implementation and defines threadgroup sizing constants, but does not show the full scan or output format. [metal/flash_attn.metal:203-219]()

Sources: [metal/flash_attn.metal:134-200](), [metal/flash_attn.metal:203-219]()

### Attention argument layouts

The general and vector argument structures carry query, key, value, mask, and output dimensions/strides, along with attention parameters such as `scale`, `max_bias`, `m0`, `m1`, `n_head_log2`, and `logit_softcap`. The visible declarations establish separate parameter structures for the general and vector paths, but do not by themselves establish which raw, compressed, indexed, or mixed-KV execution paths are dispatched. [metal/flash_attn.metal:60-128]()

Sources: [metal/flash_attn.metal:60-128]()

### Code entity map: attention preparation

**Diagram: FlashAttention padding and block-scan entities**

```mermaid
flowchart LR
    K["K cache"] --> PAD["kernel_flash_attn_ext_pad"]
    V["V cache"] --> PAD
    MASK["mask"] --> PAD
    PAD --> KP["K padded"]
    PAD --> VP["V padded"]
    PAD --> MP["mask padded"]
    MASK --> BLK["kernel_flash_attn_ext_blk"]
    BLK --> MARK["block skip marks"]
    KP --> VEC["ds4_metal_args_flash_attn_ext_vec"]
    VP --> VEC
    MP --> VEC
```

Sources: [metal/flash_attn.metal:60-128](), [metal/flash_attn.metal:134-219]()

## 2. KV quantization and compressor support (`metal/dsv4_kv.metal`)

The visible KV shader code defines argument structures for FP8 KV quantization, KV storage, indexer activation processing, ratio-4 shifting, compressor packing, and compressor row storage. Of these paths, the supplied excerpt includes the FP8 quantization kernel and the beginning of the indexer Hadamard/FP4 kernel; it does not show the implementations of the compressor or storage kernels. [metal/dsv4_kv.metal:12-56](), [metal/dsv4_kv.metal:108-205]()

Sources: [metal/dsv4_kv.metal:12-56](), [metal/dsv4_kv.metal:108-205]()

### FP8 E4M3FN quantization

`kernel_dsv4_fp8_kv_quantize_f32` processes rows across the tensor’s `ne01`, `ne02`, and `ne03` dimensions. It separates the non-RoPE portion, whose length is `ne00 - n_rot`, into chunks of 64 values. For each chunk, the threadgroup reduces absolute values to an `amax`, floors the scale input at `1.0e-4`, and chooses a power-of-two scale using `exp2(ceil(log2(amax / 448.0f)))`. Each non-RoPE value is clamped to the E4M3FN range, quantized and dequantized, then written back as a float; the remaining RoPE portion is copied without this quantization step. [metal/dsv4_kv.metal:108-159]()

The E4M3FN helpers define a value table for exponent scaling and implement dequantization by finding the nearest representable magnitude, with a tie-breaking rule. The kernel’s comments describe the float output as preserving FP8 KV-cache semantics while keeping the Metal graph’s cache buffers float-addressable. [metal/dsv4_kv.metal:1-6](), [metal/dsv4_kv.metal:58-90](), [metal/dsv4_kv.metal:108-111]()

Sources: [metal/dsv4_kv.metal:1-6](), [metal/dsv4_kv.metal:58-90](), [metal/dsv4_kv.metal:108-159]()

### Indexer Hadamard and FP4 activation simulation

`kernel_dsv4_indexer_hadamard_fp4_f32` operates only when `head_dim` is 128 and the thread index is below 128. It loads a row into threadgroup scratch, performs a staged Hadamard transform, scales the result, and begins a per-32-value absolute-maximum reduction. The provided excerpt ends during that reduction, so the later activation-simulation and writeback details are not specified here. [metal/dsv4_kv.metal:161-205]()

Sources: [metal/dsv4_kv.metal:161-205]()

### Code entity map: KV and indexer paths

**Diagram: Visible KV transformation flow**

```mermaid
flowchart TD
    SRC["KV source row"] --> Q["kernel_dsv4_fp8_kv_quantize_f32"]
    Q --> SPLIT["non-RoPE and RoPE regions"]
    SPLIT --> FP8["E4M3FN round-trip for non-RoPE"]
    SPLIT --> COPY["direct copy of RoPE region"]
    FP8 --> DST["float-addressable KV output"]
    COPY --> DST
    IDX["indexer row, head_dim 128"] --> HAD["kernel_dsv4_indexer_hadamard_fp4_f32"]
    HAD --> SCRATCH["threadgroup Hadamard and reduction scratch"]
```

Sources: [metal/dsv4_kv.metal:108-159](), [metal/dsv4_kv.metal:161-205]()

### Compressor argument structures

The visible declarations include `ds4_metal_args_dsv4_ratio4_shift`, `ds4_metal_args_dsv4_compressor_pack_ratio4`, and `ds4_metal_args_dsv4_compressor_store_one`. Their fields expose width, head dimension, compressor count, replay state, thread count, ratio, position, and APE type. The corresponding kernel bodies are not present in the supplied excerpt, so their operational data flow cannot be detailed from the available content. [metal/dsv4_kv.metal:40-56]()

Sources: [metal/dsv4_kv.metal:40-56]()

## 3. Rotary embeddings (`metal/dsv4_rope.metal`)

`kernel_dsv4_rope_tail_f32` implements partial RoPE: the prefix of each row is copied, and only the tail selected by `n_dims` is rotated. The kernel reads position values from `src1`, uses tensor strides from `ds4_metal_args_dsv4_rope_tail`, and supports an optional per-frequency factor from `src2`. [metal/dsv4_rope.metal:1-25](), [metal/dsv4_rope.metal:99-136](), [metal/dsv4_rope.metal:138-185]()

Sources: [metal/dsv4_rope.metal:1-25](), [metal/dsv4_rope.metal:99-136](), [metal/dsv4_rope.metal:138-185]()

### Partial rotation and pairing modes

The kernel computes `n_nope = ne00 - n_dims`. Indices below `n_nope` are copied directly from source to destination. For the tail, `mode == 2` selects the NeoX pairing layout: paired values are drawn from two halves of the rotary region. Otherwise, the shown branch processes even tail offsets as adjacent pairs. Both branches compute sine and cosine factors and apply the rotation; `inverse` negates the sine term. [metal/dsv4_rope.metal:115-136](), [metal/dsv4_rope.metal:138-185]()

Sources: [metal/dsv4_rope.metal:115-136](), [metal/dsv4_rope.metal:138-185]()

### YaRN frequency scaling

`rope_yarn_ramp` generates a clamped ramp used to blend interpolated and extrapolated frequencies. `rope_yarn_corr_factor` and `rope_yarn_corr_dims` derive correction dimensions from `n_dims`, `n_ctx_orig`, `freq_base`, `beta_fast`, and `beta_slow`. `rope_yarn` computes the blended angle when `ext_factor` is nonzero and applies magnitude scaling before producing cosine and sine values. [metal/dsv4_rope.metal:61-97]()

Sources: [metal/dsv4_rope.metal:61-97]()

### Code entity map: RoPE flow

**Diagram: Partial RoPE input-to-output mapping**

```mermaid
flowchart LR
    QK["src0 Q or K"] --> ROPE["kernel_dsv4_rope_tail_f32"]
    POS["src1 positions"] --> ROPE
    FREQ["optional src2 frequency factors"] --> ROPE
    ROPE --> PREFIX["copy no-position prefix"]
    ROPE --> TAIL["rotate selected tail"]
    TAIL --> YARN["rope_yarn"]
    YARN --> RAMP["rope_yarn_ramp"]
    YARN --> CORR["rope_yarn_corr_dims"]
    PREFIX --> DST["dst"]
    TAIL --> DST
```

Sources: [metal/dsv4_rope.metal:61-97](), [metal/dsv4_rope.metal:99-185]()

## 4. Top-k sorting (`metal/argsort.metal`)

`kernel_argsort_f32_i32` sorts a float row into an index row using a bitonic sorting network. Its descending host-visible variants include non-causal, causal, and causal-with-shuffle forms. The causal variant limits the active width according to `causal_start` and `causal_ratio`; output is restricted to the requested `top_k` indices. [metal/argsort.metal:49-72](), [metal/argsort.metal:139-152]()

The kernel stages each block’s scores in threadgroup memory and maintains indices through the comparison network. The optional shuffle path uses SIMD shuffle operations for part of the network. `kernel_argsort_merge_f32_i32` is described as merging sorted index runs to finish top-k selection over score rows, including router or compressed-attention score rows. [metal/argsort.metal:79-137](), [metal/argsort.metal:163-170]()

Sources: [metal/argsort.metal:49-72](), [metal/argsort.metal:79-152](), [metal/argsort.metal:163-170]()

## 5. Copy and KV staging helpers (`metal/cpy.metal`)

`kernel_cpy_t_t` provides typed tensor copies and conversions for F32/F16 combinations. It uses source and destination dimensions and byte strides to map each logical element between layouts. Host-visible instantiations cover F32→F32, F32→F16, F16→F32, and F16→F16. [metal/cpy.metal:1-19](), [metal/cpy.metal:21-58]()

For contiguous buffers, `kernel_cpy_contig_f32_f16_4` and `kernel_cpy_contig_f16_f32_4` process groups of four values with a scalar tail. `kernel_cpy_contig_f16_f16_bits_4` copies binary16 encodings through `ushort` so bit patterns, including NaN payloads, are preserved. [metal/cpy.metal:60-107](), [metal/cpy.metal:109-130]()

`kernel_dsv4_flash_kv_stage_f16` stages a logical raw-cache ring followed by an already-F16 compressed cache into contiguous F16 FlashAttention scratch. It maps logical raw rows through `raw_start` and wraps at `raw_cap`, then copies compressed data after the raw region. The visible excerpt also begins an optional padding path, but does not show its full implementation. [metal/cpy.metal:132-184]()

Sources: [metal/cpy.metal:1-58](), [metal/cpy.metal:60-130](), [metal/cpy.metal:132-184]()

### Code entity map: copy and staging paths

**Diagram: Tensor conversion and gathered KV staging**

```mermaid
flowchart TD
    TENSOR["strided tensor"] --> COPY["kernel_cpy_t_t"]
    COPY --> CONVERT["F32 and F16 typed conversion"]
    F32["contiguous F32"] --> F32F16["kernel_cpy_contig_f32_f16_4"]
    F16["contiguous F16"] --> F16F32["kernel_cpy_contig_f16_f32_4"]
    F16 --> BITS["kernel_cpy_contig_f16_f16_bits_4"]
    RAW["raw KV ring"] --> STAGE["kernel_dsv4_flash_kv_stage_f16"]
    COMP["compressed F16 KV"] --> STAGE
    STAGE --> SCRATCH["contiguous F16 FlashAttention scratch"]
```

Sources: [metal/cpy.metal:21-58](), [metal/cpy.metal:60-130](), [metal/cpy.metal:132-184]()

---

# Page: MoE, Projection and Activation Metal Kernels

# MoE, Projection and Activation Metal Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/QWEN38_FLASH_NEXT.md](docs/QWEN38_FLASH_NEXT.md)
- [docs/QWEN38_Q4_REGISTER_REUSE.md](docs/QWEN38_Q4_REGISTER_REUSE.md)
- [docs/SERVER.md](docs/SERVER.md)
- [ds4_deepseek41_cuda.cuh](ds4_deepseek41_cuda.cuh)
- [ds4_deepseek41_gpu.h](ds4_deepseek41_gpu.h)
- [ds4_qwen4_cuda.cuh](ds4_qwen4_cuda.cuh)
- [metal/cpy.metal](metal/cpy.metal)
- [metal/dense.metal](metal/dense.metal)
- [metal/dsv41.metal](metal/dsv41.metal)
- [metal/dsv4_hc.metal](metal/dsv4_hc.metal)
- [metal/dsv4_rope.metal](metal/dsv4_rope.metal)
- [metal/flash_attn.metal](metal/flash_attn.metal)
- [metal/moe.metal](metal/moe.metal)
- [metal/norm.metal](metal/norm.metal)
- [metal/qwen4.metal](metal/qwen4.metal)
- [tests/test_deepseek41_metal.c](tests/test_deepseek41_metal.c)
- [tests/test_qwen4_kernels.c](tests/test_qwen4_kernels.c)

</details>



This leaf page details the Metal GPU kernels responsible for Feed-Forward Networks (FFN), Mixture-of-Experts (MoE) routing, quantized expert matvecs, dense projections, SwiGLU activations, DeepSeek-V4 Hyper-Connection (HC) Sinkhorn kernels, Qwen3.8-Flash-Next specific kernels (`qwen4.metal`), and DeepSeek V4.1 specific kernels (`dsv41.metal`).

## Mixture-of-Experts (MoE) and Router Kernels (`moe.metal`)

The MoE implementation in `[metal/moe.metal:1-9928]()` handles routed-expert matvecs and router selection. It supports multiple low-bit quantization formats, balancing VRAM footprint and model quality.

### Quantization Formats & Row Processing
Expert weights are quantized using formats such as `IQ2_XXS`, `Q2_K`, `Q4_K`, and `MXFP4`. Each format defines specialized row unrolling constants (`N_R0_*`) to optimize threadgroup execution and register file usage [metal/moe.metal:3-17]().

- **MXFP4 (`N_R0_MXFP4`)**: Uses microscaling FP4 format combining E8M0 exponent bytes (`ds4_metal_e8m0_to_f32`) with E2M1 codes [metal/moe.metal:24-27](). Dequantization is accelerated via a pre-generated half-precision lookup table `ds4_metal_mxfp4_half_lut` [metal/moe.metal:32-32]().

### System-to-Code Mapping: MoE & Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MOERT["RouterSelection"]
        MOEMV["RoutedExpertMatVec"]
        MXFP["MXFP4Dequantization"]
    end

    subgraph "CodeEntitySpace"
        KROUT["kernel_dsv4_router_select_one"]
        KMOE["kernel_moe_mul_mv_id_q4_k"]
        KMXLUT["ds4_metal_mxfp4_half_lut"]
    end

    MOERT --> KROUT
    MOEMV --> KMOE
    MXFP --> KMXLUT
```
Sources: [metal/moe.metal:1-32]()

---

## Dense Projections and Quantized MatVecs (`dense.metal`)

Dense projections (`dense.metal`) handle shared experts, output heads, and linear transformations using `Q8_0` or `F16` weight tensors. It also includes utilities for bfloat16 rounding.

### Bfloat16 Rounding
The `ds4_bf16_round` function rounds a float or float4 value to the nearest bfloat16 representation, storing it in f32 format. This is crucial for models like DeepSeek V4.1 which maintain bfloat16 precision between operators [metal/dense.metal:8-18]().

### Q8_0 Matrix-Vector Multiply
The `kernel_mul_mv_q8_0_f32` kernel performs decode-time matrix-vector multiplications for `Q8_0` weights. It leverages the `helper_mv_reduce_and_write` template to perform SIMD-group reductions and write final float sums [metal/dense.metal:87-126]().

### RoPE Folded Matvec
The `helper_mv_reduce_and_write_rope` function integrates RoPE (Rotary Positional Embedding) directly into the matvec reduction and write process. It applies rotation to the last 64 columns of every `width`-wide head at a given `start` position, rounding outputs to bfloat16 [metal/dense.metal:139-195]().

### HC Expand Folded Matvec
The `helper_mv_reduce_and_write_hc_expand4` function folds the Hyper-Connection (HC) expand operation into the matvec write. This applies the `kernel_dsv4_hc_expand4` logic to each bfloat16 output, joining an `add` value and spreading into four streams with per-stream accumulation [metal/dense.metal:207-233]().

### System-to-Code Mapping: Dense Projections
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DENSEMV["Q8_0MatrixVectorMultiply"]
        REDUCE["SIMDGroupReduction"]
        BF16ROUND["BFloat16Rounding"]
        ROPEMV["RoPEFoldedMatVec"]
        HCEXPANDMV["HCFoldedMatVec"]
    end

    subgraph "CodeEntitySpace"
        KMV["kernel_mul_mv_q8_0_f32"]
        HREDUCE["helper_mv_reduce_and_write"]
        BF16F["ds4_bf16_round"]
        HROPEMV["helper_mv_reduce_and_write_rope"]
        HHCEXPANDMV["helper_mv_reduce_and_write_hc_expand4"]
    end

    DENSEMV --> KMV
    REDUCE --> HREDUCE
    BF16ROUND --> BF16F
    ROPEMV --> HROPEMV
    HCEXPANDMV --> HHCEXPANDMV
```
Sources: [metal/dense.metal:8-18](), [metal/dense.metal:87-126](), [metal/dense.metal:139-195](), [metal/dense.metal:207-233]()

---

## Activation and SwiGLU Kernels (`glu.metal`)

Activation kernels apply nonlinearities such as SwiGLU (`silu(gate) * up`) combining gate and up-projection outputs.

Sources: [metal/glu.metal:1-63]()

---

## Hyper-Connection and Sinkhorn Kernels (`dsv4_hc.metal`)

DeepSeek-V4 Hyper-Connections mix hidden states across channel dimensions using Sinkhorn-normalized combination matrices [metal/dsv4_hc.metal:1-200]().

### Sinkhorn Normalization & Stable Sigmoid
`kernel_dsv4_hc_split_sinkhorn` splits mixer rows into pre-weights, post-gates, and combination matrices, running iterative Sinkhorn normalization [metal/dsv4_hc.metal:113-200](). To prevent overflow during large negative activations, a conditional stable sigmoid formulation using `tanh` is available via `DS4_METAL_HC_STABLE` [metal/dsv4_hc.metal:97-108]().

### System-to-Code Mapping: Hyper-Connections
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SINKHORN["SinkhornNormalization"]
        STABLESIG["StableSigmoid"]
    end

    subgraph "CodeEntitySpace"
        KSINK["kernel_dsv4_hc_split_sinkhorn"]
        HSIG["ds4_hc_sigmoid"]
    end

    SINKHORN --> KSINK
    STABLESIG --> HSIG
```
Sources: [metal/dsv4_hc.metal:97-200]()

---

## Qwen3.8-Flash-Next Kernels (`qwen4.metal`)

`qwen4.metal` provides specialized GPU kernels for Qwen3.8-Flash-Next architectures, covering hyper-connection mix/combine operations, gated delta nets, n-gram gates with dilated convolutions, softmax top-k routers, and QSA indexers [metal/qwen4.metal:1-7]().

### Gated RMSNorm and Injection
`kernel_qwen4_hc_norm` computes grouped RMSNorm across stream chunks and accumulates partial dot products for state injection [metal/qwen4.metal:70-122](). Weight readers support multiple precisions (`qwen4_w_f16`, `qwen4_w_f32`, `qwen4_w_q8`) [metal/qwen4.metal:46-63](). A variant `kernel_qwen4_hc_norm_reuse` is optimized for large batches, reusing the stream RMS computation across all eight chunks [metal/qwen4.metal:136-162]().

### System-to-Code Mapping: Qwen4 Kernels
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        QWENHCM["GroupedRMSNormAndInjection"]
        WREADERS["WeightReaders"]
        QWENHCMREUSE["GroupedRMSNormReuse"]
    end

    subgraph "CodeEntitySpace"
        KHCNORM["kernel_qwen4_hc_norm"]
        WF16["qwen4_w_f16"]
        WQ8["qwen4_w_q8"]
        KHCNORMREUSE["kernel_qwen4_hc_norm_reuse"]
    end

    QWENHCM --> KHCNORM
    WREADERS --> WF16
    WREADERS --> WQ8
    QWENHCMREUSE --> KHCNORMREUSE
```
Sources: [metal/qwen4.metal:46-130](), [metal/qwen4.metal:136-162]()

---

## DeepSeek V4.1 Kernels (`dsv41.metal`)

`dsv41.metal` contains Metal kernels specific to the DeepSeek V4.1 architecture, including activation quantization, router selection, and RoPE application.

### Bfloat16 Conversion
The `dsv41_bf16` function converts a float or float4 to bfloat16 format, used throughout V4.1 kernels to maintain precision [metal/dsv41.metal:9-17](). A linear kernel `kernel_dsv41_bf16_linear` applies this conversion across a buffer [metal/dsv41.metal:25-42]().

### Router Selection
The `kernel_dsv41_router_one` kernel performs one-token router selection for up to 1024 experts. It computes softplus/sqrt probabilities, applies biased top-k selection using a bitonic network, and normalizes weights [metal/dsv41.metal:55-110](). This corresponds to `ds4_gpu_dsv41_router_one` and `ds4_gpu_dsv41_router_rows` in the GPU API [ds4_deepseek41_gpu.h:25-34]().

### RoPE Application
The `kernel_dsv41_rope` kernel applies adjacent-pair, unit-magnitude RoPE with V4.1 frequencies. It can optionally round all input elements to bfloat16 before rotation [metal/dsv41.metal:118-134](). This is exposed via `ds4_gpu_dsv41_rope`, `ds4_gpu_dsv41_rope_bf16`, and `ds4_gpu_dsv41_rope_stride` [ds4_deepseek41_gpu.h:88-96]().

### Activation Quantization
The `kernel_dsv41_quantize` kernel quantizes activations to various formats: `BF16`, `FP8_E8M0`, `FP4_E8M0`, and `FP4_E4M3`. It calculates per-block scales and quantizes values accordingly [metal/dsv41.metal:137-161](). This functionality is exposed through `ds4_gpu_dsv41_quantize` [ds4_deepseek41_gpu.h:38-39]().

### System-to-Code Mapping: DeepSeek V4.1 Kernels
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DSV41BF16["BF16Conversion"]
        DSV41ROUTER["RouterSelection"]
        DSV41ROPE["RoPEApplication"]
        DSV41QUANT["ActivationQuantization"]
    end

    subgraph "CodeEntitySpace"
        KDSV41BF16["kernel_dsv41_bf16_linear"]
        KDSV41ROUTER["kernel_dsv41_router_one"]
        KDSV41ROPE["kernel_dsv41_rope"]
        KDSV41QUANT["kernel_dsv41_quantize"]
        APIROUTERONE["ds4_gpu_dsv41_router_one"]
        APIROUTERROWS["ds4_gpu_dsv41_router_rows"]
        APIROPE["ds4_gpu_dsv41_rope"]
        APIROPEBF16["ds4_gpu_dsv41_rope_bf16"]
        APIROPESTRIDE["ds4_gpu_dsv41_rope_stride"]
        APIQUANT["ds4_gpu_dsv41_quantize"]
    end

    DSV41BF16 --> KDSV41BF16
    DSV41ROUTER --> KDSV41ROUTER
    DSV41ROUTER --> APIROUTERONE
    DSV41ROUTER --> APIROUTERROWS
    DSV41ROPE --> KDSV41ROPE
    DSV41ROPE --> APIROPE
    DSV41ROPE --> APIROPEBF16
    DSV41ROPE --> APIROPESTRIDE
    DSV41QUANT --> KDSV41QUANT
    DSV41QUANT --> APIQUANT
```
Sources: [metal/dsv41.metal:9-17](), [metal/dsv41.metal:25-42](), [metal/dsv41.metal:55-110](), [metal/dsv41.metal:118-134](), [metal/dsv41.metal:137-161](), [ds4_deepseek41_gpu.h:25-34](), [ds4_deepseek41_gpu.h:38-39](), [ds4_deepseek41_gpu.h:88-96]()

---

# Page: Utility Metal Kernels

# Utility Metal Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metal/dsv4_misc.metal](metal/dsv4_misc.metal)
- [metal/glm53_bf16.metal](metal/glm53_bf16.metal)
- [metal/unary.metal](metal/unary.metal)
- [tests/test_v41_indexer_score.c](tests/test_v41_indexer_score.c)

</details>



Utility kernels provide the fundamental tensor manipulation and mathematical operations required to support the complex logic of attention, Mixture-of-Experts (MoE), and Hyper-Connections. These kernels handle tasks such as normalization, sorting for top-k selection, row gathering/scattering, and elementwise binary/unary operations.

### Data Flow and Coordination

Utility kernels typically operate on 1D or 2D views of tensors. While the core model logic uses specialized fused kernels for performance, these utility kernels maintain the structural integrity of the graph by performing layout conversions and essential mathematical transformations.

**Kernel Operation Categories**
- **Normalization**: RMS normalization of activation rows [metal/norm.metal:16-18]().
- **Indexing/Selection**: Sorting scores for router or indexer heads [metal/argsort.metal:43-44]().
- **Memory Ops**: Gathering embeddings [metal/get_rows.metal:45-47](), scattering KV pairs [metal/set_rows.metal:19-20](), and concatenating tensors [metal/concat.metal:34-41]().
- **Elementwise**: Fused binary ops (add, mul) [metal/bin.metal:35-37]() and unary activations (SiLU, Sigmoid) [metal/unary.metal:104-106]().

Title: "Utility Kernel Data Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["EmbeddingLookup"]
        B["LayerNormalization"]
        C["ActivationFunction"]
        D["TopkSelection"]
        E["ConceptSteering"]
    end

    subgraph CodeEntitySpace
        A --> F["kernel_get_rows_f32"]
        B --> G["kernel_rms_norm_fuse_impl"]
        C --> H["kernel_unary_impl"]
        D --> I["kernel_argsort_f32_i32"]
        I --> J["kernel_argsort_merge_f32_i32"]
        E --> K["kernel_dsv4_directional_steering_project_f32"]
    end

    F -- "src1" --> F
    G -- "F=2" --> G
    H -- "FC_OP=106" --> H
    J -- "tmp" --> J
    K -- "dot" --> K
```
Sources: [metal/get_rows.metal:45-47](), [metal/norm.metal:16-20](), [metal/unary.metal:104-108](), [metal/argsort.metal:43-46](), [metal/argsort.metal:119-122](), [metal/dsv4_misc.metal:106-110]()

---

### Normalization Kernels (`norm.metal`)

The primary normalization method in DS4 is **RMSNorm**. The implementation supports fusing the learned weight multiplication into the normalization pass to reduce memory bandwidth.

*   **`kernel_rms_norm_fuse_impl`**: Normalizes a row and optionally applies weights (`src1_0`) and biases (`src1_1`) [metal/norm.metal:20-25]().
*   **`kernel_dsv4_qkv_rms_norm_f32_4`**: A specialized kernel that normalizes both the Q-LoRA row and the KV row in a single dispatch, optimized for the attention setup [metal/norm.metal:185-195](). It uses a shared threadgroup reduction to ensure bit-identical results between Q and KV paths [metal/norm.metal:208-223]().
*   **`kernel_rms_norm_scale_f32_4`**: Computes only the row-wise RMS scaling factor, which is later applied during matrix multiplication [metal/norm.metal:137-146]().

**Function Constants for Fusion:**
| Constant `F` | Behavior |
| :--- | :--- |
| `1` | Plain RMSNorm [metal/norm.metal:69-71]() |
| `2` | RMSNorm * Weight [metal/norm.metal:72-74]() |
| `3` | RMSNorm * Weight + Bias [metal/norm.metal:75-77]() |

Sources: [metal/norm.metal:1-240]()

---

### Sorting and Selection (`argsort.metal`, `dsv4_misc.metal`)

DS4 relies on bitonic sorting and merge-sort patterns to identify the top-k experts in MoE layers and the top-k compressed KV rows in ratio-4 attention.

*   **`kernel_argsort_f32_i32`**: Implements a bitonic sort within a threadgroup to produce sorted index runs [metal/argsort.metal:46-54](). It stages score slices in threadgroup memory to replace device gathers [metal/argsort.metal:72-75]().
*   **`kernel_argsort_merge_f32_i32`**: Merges the sorted runs produced by the previous kernel to finalize the top-k selection [metal/argsort.metal:131-138](). It uses a binary-search partition to find merge fronts [metal/argsort.metal:190-211]().
*   **`kernel_dsv4_router_finalize_one`**: A specialized selection kernel for MoE routers that handles bias addition and bitonic sorting for 256 experts [metal/dsv4_misc.metal:224-230]().

Title: "MoE Selection Flow"
```mermaid
graph LR
    subgraph SelectionLogic
        direction TB
        J["RouterLogits"] --> K["kernel_dsv4_router_finalize_one"]
        K -- "Top6Indices" --> L["kernel_dsv4_router_weights_one"]
        L -- "NormalizedWeights" --> M["ExpertDispatch"]
    end

    subgraph CodeEntitySpace
        K -- "finalize" --> N["bitonic_sort"]
        L -- "weights" --> O["softmax_sum_clamp"]
    end
```
Sources: [metal/dsv4_misc.metal:224-230](), [metal/dsv4_misc.metal:201-219](), [metal/argsort.metal:46-108]()

---

### Memory and Layout Kernels (`get_rows.metal`, `set_rows.metal`, `cpy.metal`, `concat.metal`, `repeat.metal`, `bin.metal`)

These kernels manage the movement and organization of data between different stages of the transformer.

*   **Gather/Scatter**:
    *   **`kernel_get_rows_f`**: Gathers rows from a table (e.g., embeddings) based on an index tensor [metal/get_rows.metal:48-55](). It supports F32, F16, and I32 source tables [metal/get_rows.metal:79-81]().
    *   **`kernel_get_rows_q8_0_f32`**: Specialized gather for Q8_0 quantized embedding tables [metal/get_rows.metal:83-90]().
    *   **`kernel_get_rows_q4_0_f32`**: Gather for Q4_0 quantized tables, unpacking nibbles to F32 [metal/get_rows.metal:115-122]().
    *   **`kernel_get_rows_q4_K_f32`**: Gather for Q4_K quantized tables, applying scales and minimums [metal/get_rows.metal:150-157]().
    *   **`kernel_set_rows_f`**: Scatters rows into a destination (e.g., KV cache) based on position [metal/set_rows.metal:22-29](). This is critical for updating the KV cache during decode [metal/set_rows.metal:19-20]().
*   **Copy/Conversion**:
    *   **`kernel_cpy_t_t`**: Handles typed copies and precision conversions (F32 to F16, etc.) [metal/cpy.metal:25-31](). Used for layout materialization at graph boundaries [metal/cpy.metal:21-23]().
    *   **`kernel_cpy_contig_f32_f16_4`**: Vectorized contiguous copy from F32 to F16 [metal/cpy.metal:65-69]().
    *   **`kernel_dsv4_flash_kv_stage_f16`**: Fused gather-copy that packs logical raw-cache ring buffers and compressed F16 caches into a contiguous scratch space for FlashAttention [metal/cpy.metal:151-158]().
*   **Layout Manipulation**:
    *   **`kernel_concat`**: Joins two tensors along a specified dimension [metal/concat.metal:34-41]().
    *   **`kernel_repeat`**: Repeats source rows into a larger dimension, used for Hyper-Connection embedding expansion [metal/repeat.metal:25-31]().

Sources: [metal/get_rows.metal:1-186](), [metal/set_rows.metal:1-55](), [metal/cpy.metal:1-247](), [metal/concat.metal:1-62](), [metal/repeat.metal:1-52]()

---

### Hyper-Connection Kernels (`dsv4_hc.metal`)

DeepSeek V4 Flash uses Hyper-Connections (HC) to stabilize deep residual flows. These kernels implement the fused Sinkhorn normalization and weighted combination of HC mixer channels.

*   **`kernel_dsv4_hc_split_sinkhorn`**: Splits an HC mixer row into pre-weights, post-gates, and a combination matrix, applying a fused Sinkhorn iteration to ensure the combination matrix is doubly stochastic [metal/dsv4_hc.metal:113-122]().
*   **`ds4_hc_sigmoid`**: A numerically stable sigmoid implementation using `tanh` to prevent overflow for large negative inputs [metal/dsv4_hc.metal:97-102]().
*   **`kernel_dsv4_hc_expand`**: Expands the HC embeddings by repeating and adding residuals, forming the multi-channel input for the transformer block [metal/dsv4_hc.metal:540-547]().
*   **`kernel_dsv4_hc_weighted_sum`**: Performs the weighted summation of the HC channels using the Sinkhorn-normalized weights [metal/dsv4_hc.metal:328-335]().

Sources: [metal/dsv4_hc.metal:1-600]()

---

### Elementwise Operations (`bin.metal`, `unary.metal`, `sum_rows.metal`, `softmax.metal`)

Generic kernels specialized via function constants for high-performance elementwise math.

*   **`kernel_bin_fuse_impl`**: Supports broadcasted binary operations: Add, Sub, Mul, Div [metal/bin.metal:38-46](). It can handle row-wise or element-wise broadcasting via `FC_bin_rb` and `FC_bin_cb` constants [metal/bin.metal:52-106]().
*   **`kernel_unary_impl`**: Implements over 20 unary operations including `SiLU`, `GELU`, `Sigmoid`, `Sqrt`, and `Clamp` [metal/unary.metal:107-210]().
*   **`kernel_sum_rows_impl`**: Reduces activation rows to a single sum or mean value, primarily used in compressor pooling [metal/sum_rows.metal:40-49]().
*   **`kernel_soft_max`**: Standard row-wise softmax, used in the fallback path for score normalization [metal/softmax.metal:31-42](). A vectorized `kernel_soft_max_4` is provided for contiguous score rows [metal/softmax.metal:133-144]().

Sources: [metal/bin.metal:1-193](), [metal/unary.metal:1-240](), [metal/sum_rows.metal:1-102](), [metal/softmax.metal:1-216]()

---

### Miscellaneous DS4 Operations (`dsv4_misc.metal`)

This file contains operations highly specific to the DeepSeek V4 architecture, particularly for the Ratio-4 Indexer and activation steering.

*   **`kernel_dsv4_indexer_score_one_direct`**: A decode-only kernel that computes indexer scores. It avoids materializing large intermediate matrices by staging compressed rows in threadgroup memory and performing a fused dot-product and weighted sum over indexer heads [metal/dsv4_misc.metal:142-152]().
*   **`kernel_dsv4_router_weights_one`**: Performs post-processing on MoE router weights, including normalization, clamping the denominator to `6.103515625e-5f`, and applying the DS4 expert-weight scale (1.5x) [metal/dsv4_misc.metal:201-219]().
*   **`kernel_dsv4_directional_steering_project_f32`**: Implements runtime activation steering. It computes the projection of a token row onto a concept direction vector and subtracts the scaled projection in-place to amplify or suppress specific model behaviors [metal/dsv4_misc.metal:106-135]().
*   **`kernel_glm_kv_lora_rms_norm`**: Specialized RMS normalization for GLM-style KV LoRA rows [metal/dsv4_misc.metal:289-293]().
*   **`ds4_metal_args_dsv4_topk_mask`**: Structure defining arguments for a top-k masking operation [metal/dsv4_misc.metal:1-10]().
*   **`ds4_metal_args_dsv4_indexer_weighted_sum`**: Arguments for a weighted sum operation within the indexer [metal/dsv4_misc.metal:12-28]().
*   **`ds4_metal_args_dsv4_softmax_pool`**: Arguments for a softmax pooling operation [metal/dsv4_misc.metal:30-44]().
*   **`ds4_metal_args_dsv4_softmax_pool_ratio4_direct`**: Arguments for a direct ratio-4 softmax pooling operation [metal/dsv4_misc.metal:46-52]().
*   **`ds4_metal_args_dsv4_compressor_score_ape`**: Arguments for scoring the compressor's attention pattern [metal/dsv4_misc.metal:54-59]().
*   **`ds4_metal_args_dsv4_indexed_attention`**: Arguments for indexed attention, including parameters for token strides, head strides, and windowing [metal/dsv4_misc.metal:61-82]().
*   **`ds4_metal_args_dsv4_indexer_scores_fused`**: Arguments for fused indexer score computation [metal/dsv4_misc.metal:84-97]().
*   **`ds4_metal_args_dsv4_router_select_one`**: Arguments for selecting a single router expert [metal/dsv4_misc.metal:99-105]().
*   **`ds4_metal_args_dsv4_router_select_visual`**: Arguments for visual router selection [metal/dsv4_misc.metal:107-113]().
*   **`ds4_metal_args_glm_router_select_one`**: Arguments for GLM router expert selection [metal/dsv4_misc.metal:115-120]().
*   **`ds4_metal_args_glm_k_b_project`**: Arguments for GLM K/B projection [metal/dsv4_misc.metal:129-138]().
*   **`ds4_metal_args_glm_build_kv_cache`**: Arguments for building the GLM KV cache, including RoPE parameters [metal/dsv4_misc.metal:140-159]().
*   **`ds4_metal_args_glm_store_compact_kv`**: Arguments for storing compact GLM KV cache [metal/dsv4_misc.metal:161-170]().
*   **`ds4_metal_args_glm_qkv_norm_store_compact_kv`**: Arguments for QKV normalization and compact KV cache storage in GLM [metal/dsv4_misc.metal:172-185]().
*   **`ds4_metal_args_glm_store_indexer_k`**: Arguments for storing indexer K values in GLM [metal/dsv4_misc.metal:187-204]().
*   **`ds4_metal_args_glm53_indexer_pool_update`**: Arguments for updating the GLM 5.3 indexer pool [metal/dsv4_misc.metal:206-215]().
*   **`ds4_metal_args_glm_attention_full`**: Arguments for full GLM attention [metal/dsv4_misc.metal:217-230]().
*   **`ds4_metal_args_glm_fill_selected_range`**: Arguments for filling a selected range in GLM [metal/dsv4_misc.metal:232-234]().
*   **`ds4_metal_args_glm_fill_selected_range_batch`**: Arguments for batch filling a selected range in GLM [metal/dsv4_misc.metal:236-241]().
*   **`ds4_metal_args_glm53_expand_pool_selection`**: Arguments for expanding GLM 5.3 pool selection [metal/dsv4_misc.metal:243-250]().
*   **`ds4_metal_args_glm_indexer_rope_tail`**: Arguments for GLM indexer RoPE tail computation [metal/dsv4_misc.metal:252-266]().
*   **`ds4_metal_args_glm_indexer_score_one`**: Arguments for scoring a single GLM indexer entry [metal/dsv4_misc.metal:268-274]().
*   **`ds4_metal_args_dsv41_index_keys_bf16`**: Arguments for indexing BF16 keys in DSV4.1 [metal/dsv4_misc.metal:276-279]().
*   **`ds4_metal_args_glm_indexer_scores_batch`**: Arguments for batch scoring GLM indexer entries [metal/dsv4_misc.metal:281-284]().

Sources: [metal/dsv4_misc.metal:1-284](), [metal/dsv4_misc.metal:106-135](), [metal/dsv4_misc.metal:142-195](), [metal/dsv4_misc.metal:201-219](), [metal/dsv4_misc.metal:289-308]()

---

### GLM 5.3 BF16 Kernels (`glm53_bf16.metal`)

This file contains kernels specifically designed for handling BF16 (BFloat16) model weights in the GLM-5.3 Flash architecture. BF16 is used for its balance of numerical range and memory efficiency.

*   **`glm53_bf16_to_f32`**: An inline function to convert a `ushort` (representing BF16) to a `float` [metal/glm53_bf16.metal:3-5]().
*   **`glm53_bf16_matmul_args`**: A structure defining common arguments for BF16 matrix multiplication operations, including input dimension, output dimension, and number of rows [metal/glm53_bf16.metal:7-11]().
*   **`kernel_glm53_embedding_bf16`**: Performs an embedding lookup, converting BF16 weights to F32 for the output. It handles token indexing and bounds checking [metal/glm53_bf16.metal:13-27]().
*   **`glm53_mul_mv_bf16_f32_row`**: An inline function that performs a matrix-vector multiplication for a single output row, converting BF16 weights to F32 on the fly. It uses `fma` for efficient accumulation and `simd_sum` for reduction [metal/glm53_bf16.metal:29-77]().
*   **`kernel_glm53_mul_mv_bf16_f32`**: A kernel that dispatches `glm53_mul_mv_bf16_f32_row` to compute matrix-vector products for multiple output rows. Each simdgroup processes one output row [metal/glm53_bf16.metal:81-92]().
*   **`kernel_glm53_mul_mv_bf16_f32_qkv`**: A specialized kernel for QKV (Query, Key, Value) projections. It uses `tgpig.z` to select between `weights_q`, `weights_k`, and `weights_v` and dispatches to `glm53_mul_mv_bf16_f32_row` [metal/glm53_bf16.metal:94-113]().
*   **`glm53_bf16_block16`**: A structure representing a block of 16 BF16 values, used for dequantization [metal/glm53_bf16.metal:115-118]().
*   **`glm53_dequantize_bf16`**: A template function to dequantize a block of BF16 values into a `type4x4` (e.g., `float4x4`) [metal/glm53_bf16.metal:120-130]().
*   **`kernel_glm53_mul_mm_bf16_f32`**: A templated kernel for matrix-matrix multiplication with BF16 weights, using `glm53_dequantize_bf16` for on-the-fly conversion [metal/glm53_bf16.metal:138-143]().

Title: "GLM 5.3 BF16 Matmul Flow"
```mermaid
graph TD
    subgraph BF16_Processing
        A[("BF16 Weights (ushort)")] --> B{{"glm53_bf16_to_f32"}}
        C[("Input Vector (float)")] --> D{{"glm53_mul_mv_bf16_f32_row"}}
        B --> D
        D --> E[("Output Vector (float)")]
    end

    subgraph QKV_Projection
        F[("Q Weights (ushort)")]
        G[("K Weights (ushort)")]
        H[("V Weights (ushort)")]
        I[("Input (float)")]
        F,G,H,I --> J{{"kernel_glm53_mul_mv_bf16_f32_qkv"}}
        J --> K[("Output Q (float)")]
        J --> L[("Output K (float)")]
        J --> M[("Output V (float)")]
    end

    subgraph Embedding_Lookup
        N[("Embedding Weights (ushort)")]
        O[("Tokens (int)")]
        N,O --> P{{"kernel_glm53_embedding_bf16"}}
        P --> Q[("Embeddings (float)")]
    end
```
Sources: [metal/glm53_bf16.metal:3-5](), [metal/glm53_bf16.metal:7-11](), [metal/glm53_bf16.metal:13-27](), [metal/glm53_bf16.metal:29-77](), [metal/glm53_bf16.metal:81-92](), [metal/glm53_bf16.metal:94-113](), [metal/glm53_bf16.metal:115-118](), [metal/glm53_bf16.metal:120-130](), [metal/glm53_bf16.metal:138-143]()

---

### Dispatch and Argument Structures (`dsv4_misc.metal`, `unary.metal`)

The `dsv4_misc.metal` and `unary.metal` files define numerous argument structures (`ds4_metal_args_*`) that are passed to Metal kernels. These structures encapsulate the necessary dimensions, strides, scales, and other parameters for the GPU computations.

For example, `ds4_metal_args_unary` [metal/unary.metal:36-59]() defines parameters like `ne00`, `nb00` for tensor dimensions and byte strides, along with operation-specific values like `slope`, `scale`, `bias`, `val`, `min`, and `max`. These arguments allow a single generic kernel, such as `kernel_unary_impl` [metal/unary.metal:107-114](), to perform a wide range of operations based on function constants (`FC_unary_op`) and runtime arguments.

The `dsv4_misc.metal` file contains a large collection of such argument structures, each tailored to specific DeepSeek V4 or GLM operations, such as `ds4_metal_args_dsv4_indexed_attention` [metal/dsv4_misc.metal:61-82]() for indexed attention or `ds4_metal_args_glm_build_kv_cache` [metal/dsv4_misc.metal:140-159]() for GLM KV cache construction. These structures are crucial for passing complex configuration data efficiently to the GPU.

Sources: [metal/dsv4_misc.metal:1-284](), [metal/unary.metal:36-59](), [metal/unary.metal:107-114]()

---

# Page: CUDA Backend

# CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [ds4_cuda.cu](ds4_cuda.cu)
- [gguf-tools/Makefile](gguf-tools/Makefile)
- [tests/test_cuda_dspark.c](tests/test_cuda_dspark.c)
- [tests/test_cuda_grouped_q8.cu](tests/test_cuda_grouped_q8.cu)
- [tests/test_cuda_indexer.cu](tests/test_cuda_indexer.cu)
- [tests/test_dspark_window.py](tests/test_dspark_window.py)
- [tests/test_engine_mgpu_placement.c](tests/test_engine_mgpu_placement.c)

</details>



The CUDA backend provides NVIDIA GPU acceleration for the `ds4` inference engine via `ds4_cuda.cu` and supporting headers. It implements the `ds4_gpu.h` interface, providing high-performance kernels for attention, Mixture-of-Experts (MoE) routing, and various quantization formats including IQ2_XXS and MXFP4. The backend is optimized for multi-GPU platforms and massive context lengths through specialized memory tiering and vendored high-performance matmul routines.

For detailed information on the vendored llama.cpp `mul_mat_q` tier, exact Q8_0 GEMV kernels, D2R paths, and weight repacking artifacts, see [MMQ and Weight Repacking (cuda/mmq/)](#3.2.1).

---

## GPU Lifecycle and Memory Management

The CUDA backend manages a complex memory hierarchy to balance performance with the large memory requirements of large models. It coordinates device memory for transient activations, managed memory for large KV caches, and pinned host memory staging pools for zero-copy model weight mapping [ds4_cuda.cu:95-98]().

### Initialization and Cleanup
Engine lifecycle management is handled via `ds4_gpu_init` and `ds4_gpu_cleanup` [ds4_gpu.h:44-45](). Initialization establishes cuBLAS handles (`g_cublas_ready`), prefetch streams (`g_model_prefetch_stream`), and synchronization events [ds4_cuda.cu:113-115]().

### Allocation Strategies
*   **Device Memory**: Standard allocations via `cudaMalloc` for transient activations and intermediate tensors [ds4_gpu.h:47]().
*   **Managed Memory**: Unified memory (`cudaMallocManaged`) utilized for KV caches that exceed physical VRAM, managed via `ds4_gpu_should_use_managed_kv_cache` [ds4_gpu.h:48](), [ds4_gpu.h:138]().
*   **Pinned Staging Pool**: Zero-copy model mapping using `cudaHostRegister` on host memory regions [ds4_cuda.cu:95-98]().
*   **Expert Cache**: The `cuda_stream_selected_cache` struct maintains dedicated slots for MoE expert weights (`gate_ptr`, `up_ptr`, `down_ptr`) to mitigate PCIe bottlenecks during token generation [ds4_cuda.cu:142-179]().

```mermaid
graph TD
    subgraph "Host_RAM"
        A["g_model_host_base"] -- "cudaHostRegister" --> B["Pinned_Memory"]
        C["g_model_fd_host_base"] -- "mmap" --> B
    end

    subgraph "CUDA_Device_Space_VRAM"
        E["g_model_device_base"] -- "Zero-Copy_Access" --> B
        F["ds4_gpu_tensor"] -- "cudaMalloc" --> G["Device_Tensors"]
        H["Managed_KV_Cache"] -- "cudaMallocManaged" --> I["Unified_Memory"]
        J["cuda_stream_selected_cache"] -- "MoE_Expert_Storage" --> K["Expert_Weights"]
    end

    B -.-> E
    G -- "cudaMemcpyAsync" --> K
```
Sources: [ds4_cuda.cu:81-112](), [ds4_cuda.cu:130-152](), [ds4_gpu.h:47-49](), [ds4_gpu.h:138-139]()

---

## Dequantization and Weight Caching

To reduce memory bandwidth pressure during inference, weights stored in quantized formats (such as Q8_0 or IQ2_XXS) interact with specialized lookup tables and caching layers.
*   **Quantization Block Structs**: Data structures like `cuda_block_q8_K` and `cuda_block_iq2_xxs` define block layouts for 256-element quantization blocks [ds4_cuda.cu:71-81]().
*   **IQ2_XXS Tables**: Extremely low-bit formats rely on constant lookup tables (`cuda_ksigns_iq2xs`, `cuda_iq2xxs_grid`) included from `ds4_iq2_tables_cuda.inc` [ds4_cuda.cu:86]().

Sources: [ds4_cuda.cu:58-87]()

---

## Attention, RoPE, and MoE Kernels

The CUDA backend implements distinct execution paths for prefill (high parallelism) and decode (low latency), incorporating split-KV optimizations and graph capture.

### Prefill vs. Decode Attention
*   **Decode Mixed Kernel**: Stores raw window scores and visible compressed scores in shared memory up to `DS4_CUDA_ATTENTION_SCORE_CAP` (8192) [ds4_cuda.cu:38-44]().
*   **Split-KV Optimization**: Divides large context lengths into chunks (`DS4_CUDA_SPLITKV_CHUNK = 512`) to parallelize attention reduction across thread blocks [ds4_cuda.cu:47-51]().
*   **Graph Capture**: Repetitive decode sequences are captured using CUDA graph APIs to minimize CPU dispatch latency [ds4_cuda.cu:138-139]().
*   **RoPE with YaRN**: Rotary Positional Embeddings incorporate scaling parameters to support extended context windows.

### MoE Router Top-K
The MoE routing subsystem computes token-to-expert routing probabilities and selects top-$k$ experts per token, integrating with fused activation and projection kernels.

```mermaid
graph LR
    subgraph "Attention_Pipeline"
        A["Attention_Decode"] --> B["Split-KV_Kernels"]
        B --> C["YaRN_RoPE_Fusion"]
    end

    subgraph "MoE_Pipeline"
        E["MoE_Forward"] --> F["Router_TopK"]
        F --> G["Expert_MatMul_Kernels"]
    end

    subgraph "Memory_Ops"
        I["Weight_Streaming"] --> J["cuda_stream_selected_cache"]
        J --> K["cudaHostRegister_ZeroCopy"]
    end
```
Sources: [ds4_cuda.cu:38-52](), [ds4_cuda.cu:138-152]()

---

## Multi-GPU Placement and Model-Specific CUDA Headers

The backend supports multi-GPU execution topologies, organizing devices into logical tiers (`g_current_logical_tier`) and managing peer-to-peer memory transfers [ds4_cuda.cu:119-121]().

Model-specific extensions are isolated in dedicated CUDA headers:
*   **`ds4_deepseek41_cuda.cuh`**: Implements DeepSeek V4.1 specific layers including RMS normalization (`ds4_gpu_dsv41_norm`), hyper-connection weighted sums (`ds4_gpu_dsv41_hc_sum`), expansion blocks, quantization routines, and shared expert overlap [ds4_deepseek41_cuda.cuh:28-120]().
*   **`ds4_qwen4_cuda.cuh`**: Provides optimized inference kernels for Qwen-family architectures, including native n-gram verification and vision-tower integration.

Sources: [ds4_cuda.cu:119-121](), [ds4_deepseek41_cuda.cuh:1-149]()

---

# Page: MMQ and Weight Repacking (cuda/mmq/)

# MMQ and Weight Repacking (cuda/mmq/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuda/mmq/ds4_ggml_stubs.cu](cuda/mmq/ds4_ggml_stubs.cu)
- [cuda/mmq/ds4_mmq.cu](cuda/mmq/ds4_mmq.cu)
- [cuda/mmq/ds4_mmq.h](cuda/mmq/ds4_mmq.h)
- [cuda/mmq/ds4_mmq_d2r.cu](cuda/mmq/ds4_mmq_d2r.cu)
- [cuda/mmq/ds4_mmq_d2r.cuh](cuda/mmq/ds4_mmq_d2r.cuh)
- [cuda/mmq/ds4_repack.cu](cuda/mmq/ds4_repack.cu)
- [cuda/mmq/mmq.cuh](cuda/mmq/mmq.cuh)
- [cuda/mmq/test/d2r_stubs.cu](cuda/mmq/test/d2r_stubs.cu)
- [cuda/mmq/test/test_mmq_parity.cu](cuda/mmq/test/test_mmq_parity.cu)
- [cuda/mmq/test/test_mmq_soa_tiles.cu](cuda/mmq/test/test_mmq_soa_tiles.cu)
- [cuda/mmq/vendors/hip.h](cuda/mmq/vendors/hip.h)
- [gguf-tools/deepseek4-quantize.c](gguf-tools/deepseek4-quantize.c)
- [gguf-tools/quants.c](gguf-tools/quants.c)
- [speed-bench/gfx1151-prefill-results.md](speed-bench/gfx1151-prefill-results.md)
- [tests/test_cuda_dspark_tp_split.c](tests/test_cuda_dspark_tp_split.c)
- [tests/test_cuda_q8_0_gemv.cu](tests/test_cuda_q8_0_gemv.cu)
- [tests/test_mxfp4_cuda.cu](tests/test_mxfp4_cuda.cu)

</details>



## Purpose and Scope
This page documents the `cuda/mmq/` subsystem in DwarfStar (`ds4`), which vendors and adapts the `llama.cpp` `mul_mat_q` quantization tier. It covers runtime dispatch, selection logic, exact Spark `Q8_0` General Matrix-Vector (GEMV) kernels, Direct-to-Register (D2R) paths, `Q8_1` activation staging, `ds4_repack` derived artifact generation, `ds4_ggml_stubs` compatibility layers, and verification test suites.

---

## 1. Vendored llama.cpp mul_mat_q Tier and Dispatch

The `cuda/mmq/` directory hosts optimized quantized matrix multiplication kernels adapted from `llama.cpp` [cuda/mmq/ds4_mmq.cu:1-15](). The host wrapper exposes a C ABI (`ds4_mmq_*`) allowing non-C++ translation units like `ds4.c` and `ds4_cuda.cu` to invoke quantized routines without pulling in full C++ template machinery [cuda/mmq/ds4_mmq.h:1-8]().

Runtime selection and initialization are handled by `ds4_mmq_init` and `ds4_mmq_should_use` [cuda/mmq/ds4_mmq.h:29-50](). The selection function evaluates whether quantized tensor multiplication outperforms dequantization followed by `cuBLAS` for a given activation batch size (`ne11`) and expert count (`n_experts`) [cuda/mmq/ds4_mmq.h:37-49]().

```mermaid
graph TD
    A["CallerRequest"] --> B["ds4_mmq_should_use"]
    B --> C{"CheckQuantType"}
    C -->|Q8_0| D["ds4_mmq_q8_0_dense"]
    C -->|Q2_K| E["ds4_mmq_q2_K_dense"]
    C -->|IQ2_XXS| F["ds4_mmq_iq2_xxs_dense"]
    D --> G["mul_mat_q_case"]
    E --> G
    F --> G
```
*Figure 1: Dispatch flow from public selection entry point to templated kernel execution.*

**Sources:** `cuda/mmq/ds4_mmq.cu:1-50`, `cuda/mmq/ds4_mmq.h:1-50`

---

## 2. Exact Spark Q8_0 GEMV Kernels & Staging

The `Q8_0` dense kernel family provides exact GEMV execution paths tuned for NVIDIA DGX Spark environments (`sm_121`) [cuda/mmq/ds4_mmq.h:69-94](), [tests/test_cuda_q8_0_gemv.cu:1-15]().

Key entry points include:
* `ds4_mmq_q8_0_dense`: Computes dense matrix multiplication with on-the-fly activation quantization [cuda/mmq/ds4_mmq.h:69-76]().
* `ds4_mmq_q8_0_dense_preq`: Accepts pre-quantized `Q8_1` activation blocks (`block_q8_1_mmq`), bypassing the quantization prelude during repetitive decode steps [cuda/mmq/ds4_mmq.h:78-94]().
* `ds4_mmq_q8_0_quantize_ref`: Provides a reference quantization implementation used for verification [cuda/mmq/ds4_mmq.h:98-104]().

Activation staging relies on `block_q8_1_mmq`, which organizes 128-value blocks with specialized layout types (`MMQ_Q8_1_DS_LAYOUT_D4`, `DS4`, `D2S6`) to minimize shared memory bank conflicts [cuda/mmq/mmq.cuh:24-50]().

**Sources:** `cuda/mmq/ds4_mmq.h:69-105`, `cuda/mmq/mmq.cuh:24-62`, `tests/test_cuda_q8_0_gemv.cu:1-50`

---

## 3. The D2R Path and Fallback Stubs

Direct-to-Register (`D2R`) execution paths optimize Mixture of Experts (MoE) down-projections and dense layers by streaming weights directly into registers using specialized Tensor Core and assembly instructions [cuda/mmq/ds4_mmq_d2r.cu:1-15]().

Functions such as `ds4_mmq_q8_0_dense_d2r` and `ds4_mmq_q2_K_moe_d2r_launch` operate on aligned artifacts generated by the offline repacking tools [cuda/mmq/ds4_mmq.h:111-118](). For non-CUDA or non-NVIDIA execution targets (such as ROCm/HIP environments), the D2R capabilities are disabled via compile-time stubs defined in `d2r_stubs.cu` [cuda/mmq/test/d2r_stubs.cu:1-20]().

```mermaid
graph TD
    A["ModelArtifact"] --> B["ds4_mmq_q8_0_dense_d2r"]
    B --> C{"CheckArchitecture"}
    C -->|NvidiaTensorCore| D["ds4_mmq_q8_0_dense_d2r_launch"]
    C -->|HIPOrGeneric| E["ds4_mmq_q2_K_moe_d2r_available"]
    E --> F["FallbackSoAPath"]
```
*Title: D2R Hardware Path Selection and Fallback Routing*

**Sources:** `cuda/mmq/ds4_mmq.h:111-134`, `cuda/mmq/ds4_mmq_d2r.cu:1-20`, `cuda/mmq/test/d2r_stubs.cu:1-20`

---

## 4. Q8_1 Activation Staging & Memory Pools

To support CUDA Graph capture and prevent address invalidation during repeated layer execution, `cuda/mmq/` implements persistent scratch allocation strategies [cuda/mmq/ds4_mmq.cu:103-125]().

Dynamic stream-ordered allocations via asynchronous pools can return shifting virtual addresses across graph replays. To mitigate this, `ds4_mmq_q81_persistent_enabled` coordinates a pre-allocated static device buffer for `Q8_1` activation staging [cuda/mmq/ds4_mmq.cu:113-162](). Additionally, `ds4_cuda_q8_fold_take_q81` manages activation folding registries that allow subsequent layers to reuse canonical block codes without re-quantizing [cuda/mmq/ds4_mmq.cu:168-179]().

**Sources:** `cuda/mmq/ds4_mmq.cu:100-179`, `cuda/mmq/ds4_ggml_stubs.cu:116-140`

---

## 5. Weight Repacking and Derived Artifacts (`ds4_repack`)

The `ds4_repack` subsystem processes raw GGUF checkpoints into memory-aligned derived artifacts optimized for direct GPU ingestion and D2R execution [cuda/mmq/ds4_repack.cu:1-10]().

The module handles file mmaping, direct I/O initialization (`O_DIRECT`), GGUF metadata parsing, and specific tensor layout transformations (such as `Q8` alignment and `Q8` to `F16` conversions) [cuda/mmq/ds4_repack.cu:50-105](). Bit-exact preservation between offline conversion tools and in-process self-load boots is verified via FNV repack-hash checks [cuda/mmq/ds4_repack.cu:1-7]().

The `deepseek4-quantize.c` tool is a model-specific quantizer that generates GGUF files for DeepSeek V4 Flash and Pro models. It supports various quantization types including `Q8_0`, `Q4_K`, `Q2_K`, and `IQ2_XXS` [gguf-tools/deepseek4-quantize.c:1-19](). This tool can optionally use an importance matrix (`imatrix`) for `IQ2_XXS` quantization, falling back to a synthetic weight-energy heuristic if no external `imatrix` is provided [gguf-tools/deepseek4-quantize.c:19-20](). The `quants.c` file provides the underlying quantization routines and block layouts, derived from GGML/llama.cpp quantizers, ensuring byte layout compatibility [gguf-tools/quants.c:1-12]().

**Sources:** `cuda/mmq/ds4_repack.cu:1-105`, `cuda/mmq/ds4_repack.h:1-50`, `gguf-tools/deepseek4-quantize.c:1-20`, `gguf-tools/quants.c:1-12`

---

## 6. GGML Stubs and Backend Shims (`ds4_ggml_stubs`)

Because the vendored `llama.cpp` kernel collection depends on `ggml` infrastructure that is partially stripped or modified in DwarfStar, `cuda/mmq/ds4_ggml_stubs.cu` provides missing implementation symbols [cuda/mmq/ds4_ggml_stubs.cu:1-10]().

Key shim components include:
* `ggml_cuda_info`: Populates a singleton device capability registry covering compute capability, multi-processor counts, and shared memory limits [cuda/mmq/ds4_ggml_stubs.cu:38-79]().
* `ggml_cuda_error`: Implements formatted error logging and abort handling for the `CUDA_CHECK` macro [cuda/mmq/ds4_ggml_stubs.cu:110-115]().
* `ds4_naive_pool`: Provides a stream-ordered allocation wrapper supporting both CUDA stream allocations and HIP-compatible memory caching [cuda/mmq/ds4_ggml_stubs.cu:140-181](). The `vendors/hip.h` header provides a comprehensive mapping of CUDA API calls to their HIP equivalents, enabling cross-platform compatibility for GPU operations [cuda/mmq/vendors/hip.h:1-147]().

**Sources:** `cuda/mmq/ds4_ggml_stubs.cu:1-181`, `cuda/mmq/vendors/hip.h:1-147`

---

## 7. Parity Testing and Validation Infrastructure

The subsystem includes rigorous regression and parity tests under `cuda/mmq/test/` and `tests/` [cuda/mmq/test/test_mmq_parity.cu:1-1](), [tests/test_cuda_q8_0_gemv.cu:1-15]().

* `test_cuda_q8_0_gemv.cu`: Validates that `ds4_mmq_q8_0_dense` yields results bit-identical to reference `mul_mat_q` executions across random weights, extreme values (NaN/Inf), and various batch sizes ($N=1\dots9$) [tests/test_cuda_q8_0_gemv.cu:1-85]().
* `test_mmq_parity.cu`: Compares quantized matmul kernel outputs against dequantized `cuBLAS` baselines.
* `test_cuda_dspark_tp_split.c`: Tests tensor-parallel splits for MoE routed expert blocks under IQ2 and Q2_K quantization schemes [tests/test_cuda_dspark_tp_split.c:1-30]().
* `speed-bench/gfx1151-prefill-results.md`: Documents performance benchmarks for AMD Strix Halo `gfx1151` hardware, detailing prefill speeds and the impact of tuned paths for IQ2 MMQ, rocWMMA kernels, and vectorized staging [speed-bench/gfx1151-prefill-results.md:1-30](). This document also validates the byte-identity of frontier logits and the overall stability of the ROCm 7.14 build [speed-bench/gfx1151-prefill-results.md:35-40]().

**Sources:** `tests/test_cuda_q8_0_gemv.cu:1-125`, `tests/test_cuda_dspark_tp_split.c:1-30`, `cuda/mmq/test/test_mmq_parity.cu:1-1`, `speed-bench/gfx1151-prefill-results.md:1-40`

---

# Page: ROCm / HIP Backend

# ROCm / HIP Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [STRIXHALO.md](STRIXHALO.md)
- [docs/CLIENTS.md](docs/CLIENTS.md)
- [docs/CUDA_MULTI_GPU.md](docs/CUDA_MULTI_GPU.md)
- [docs/METAL.md](docs/METAL.md)
- [docs/PERFORMANCE.md](docs/PERFORMANCE.md)
- [ds4_linux_memory.h](ds4_linux_memory.h)
- [ds4_rocm.cu](ds4_rocm.cu)
- [ds4_rocm.h](ds4_rocm.h)
- [ds4_rocm_compat.cu](ds4_rocm_compat.cu)
- [ds4_rocm_memory.h](ds4_rocm_memory.h)
- [ds4_rocm_unavailable.cu](ds4_rocm_unavailable.cu)
- [rocm/ds4_rocm_attention.cuh](rocm/ds4_rocm_attention.cuh)
- [rocm/ds4_rocm_attention_launch.cuh](rocm/ds4_rocm_attention_launch.cuh)
- [rocm/ds4_rocm_current_api_compat.cuh](rocm/ds4_rocm_current_api_compat.cuh)
- [rocm/ds4_rocm_glm.cuh](rocm/ds4_rocm_glm.cuh)
- [rocm/ds4_rocm_hipblaslt.cuh](rocm/ds4_rocm_hipblaslt.cuh)
- [rocm/ds4_rocm_indexer.cuh](rocm/ds4_rocm_indexer.cuh)
- [rocm/ds4_rocm_matmul.cuh](rocm/ds4_rocm_matmul.cuh)
- [rocm/ds4_rocm_moe.cuh](rocm/ds4_rocm_moe.cuh)
- [rocm/ds4_rocm_moe_launch.cuh](rocm/ds4_rocm_moe_launch.cuh)
- [rocm/ds4_rocm_q8.cuh](rocm/ds4_rocm_q8.cuh)
- [rocm/ds4_rocm_router.cuh](rocm/ds4_rocm_router.cuh)
- [rocm/ds4_rocm_runtime.cuh](rocm/ds4_rocm_runtime.cuh)
- [tests/test_glm53_kda.c](tests/test_glm53_kda.c)
- [tests/test_linux_memory.c](tests/test_linux_memory.c)
- [tests/test_mxfp4_rocm.c](tests/test_mxfp4_rocm.c)
- [tests/test_rocm_memory.cu](tests/test_rocm_memory.cu)

</details>



The ROCm backend provides hardware acceleration for AMD GPUs, specifically optimized for the Strix Halo (`gfx1151`) architecture. It implements the `ds4_gpu.h` interface using a HIP-based compatibility layer that allows much of the core CUDA logic to be shared while utilizing AMD-specific intrinsics and `rocWMMA` for high-performance matrix operations [ds4_rocm.cu:1-44](), [rocm/ds4_rocm_runtime.cuh:20-34]().

Sources: [ds4_rocm.cu:1-44](), [rocm/ds4_rocm_runtime.cuh:20-34]()

## Architecture and Compatibility Shim

The ROCm backend is implemented in `ds4_rocm.cu`, which serves as a single translation unit that includes modular headers from the `rocm/` directory [ds4_rocm.cu:127-172]().

To maintain parity with the CUDA backend, `ds4_rocm.h` provides a comprehensive compatibility shim that maps CUDA types and functions to their HIP equivalents (`cudaStream_t` to `hipStream_t`, `cudaMalloc` to `hipMalloc`, etc.) [ds4_rocm.cu:1-24](). The `ds4_rocm_current_api_compat.cuh` header provides additional compatibility functions for operations like `ds4_gpu_tensor_read_after_selected_event` and `ds4_gpu_tensor_copy_f32_to_f16` [rocm/ds4_rocm_current_api_compat.cuh:1-93]().

### Key Intrinsics and Primitives
*   **Dot Products**: The backend uses the `__dp4a` intrinsic, which on `gfx11`-class AMD GPUs maps directly to `v_dot4_i32_i8` instructions [rocm/ds4_rocm_moe.cuh:45-54]().
*   **Precise Transcendentals**: For sensitive paths like MoE router selection, the backend uses precise math intrinsics (`expf`, `logf`, `sqrtf`) to maintain numerical stability.
*   **SIMD Byte Ops**: Custom implementations for `__vcmpne4` and `__vsub4` enable parallel byte-level comparisons and subtractions using packed integers [rocm/ds4_rocm_moe.cuh:45-86]().

### Data Flow: GPU Backend Initialization
The following diagram illustrates the relationship between the high-level GPU interface and the ROCm runtime entities defined in `rocm/ds4_rocm_runtime.cuh`.

**ROCm Runtime Entity Map**
```mermaid
graph TD
    subgraph "Public GPU Interface (ds4_gpu.h)"
        INIT["ds4_gpu_init()"]
        CLEANUP["ds4_gpu_cleanup()"]
        MALLOC["ds4_gpu_tensor_alloc()"]
        MODEL_MAP["ds4_gpu_model_map()"]
    end

    subgraph "ROCm Runtime (rocm/ds4_rocm_runtime.cuh)"
        GHB["g_model_host_base"]
        GDB["g_model_device_base"]
        GBLAS["g_cublas / g_rocblas"]
        GSTREAM["g_model_upload_stream"]
        GSELECTED_STREAM["g_selected_readback_stream"]
        GSELECTED_EVENT["g_selected_readback_event"]
        G_SSD_MODE["g_ssd_streaming_mode"]
        G_RESIDENT["g_stream_resident_experts"]
    end

    INIT -->|Initializes| GBLAS
    INIT -->|Sets| GHB
    MODEL_MAP -->|Registers| GDB
    CLEANUP -->|Releases| GDB
    G_SSD_MODE -->|Controls| G_RESIDENT
    GSELECTED_STREAM -->|Used by| READ_EVENT["ds4_gpu_tensor_read_after_selected_event"]
    GSELECTED_EVENT -->|Synchronizes| READ_EVENT
```
Sources: [ds4_rocm.cu:127-162](), [rocm/ds4_rocm_runtime.cuh:1-35](), [rocm/ds4_rocm_current_api_compat.cuh:1-66]()

## Kernel Subsystems

### Attention and KV Cache
The ROCm backend implements specialized kernels for prefill and decode phases [rocm/ds4_rocm_attention.cuh:1-179]().
*   **Decode**: `ds4_gpu_attention_decode_heads_tensor` handles attention by reading from both raw and compressed KV caches [rocm/ds4_rocm_attention_launch.cuh:146-160]().
*   **KV Compression**: `store_raw_kv_batch_kernel` manages the storage of KV state into the raw ring buffer [rocm/ds4_rocm_attention_launch.cuh:19-26]().
*   **FP8 Quantization**: `ds4_gpu_dsv4_fp8_kv_quantize_tensor` performs E4M3FN quantization on the KV cache to reduce memory footprint [rocm/ds4_rocm_attention_launch.cuh:1-11]().
*   **GLM-5.3 KDA & Kernels**: Specialized routing and recurrence kernels in `rocm/ds4_rocm_glm.cuh` handle the unique KDA (K-Distance Attention) recurrent attention mechanisms [rocm/ds4_rocm_glm.cuh:1-5312]().

### Mixture-of-Experts (MoE)
MoE operations are structured around expert routing, quantization, and specialized matrix multiplication launches [rocm/ds4_rocm_moe_launch.cuh:1-2831]().
1.  **Router Selection**: Active experts and routing weights are computed via `ds4_gpu_router_select_warp_topk_tensor` [rocm/ds4_rocm_router.cuh:1-100]().
2.  **Expert Matmuls**: Quantized expert weights (`IQ2_XXS`, `Q2_K`, `Q4_K`, `MXFP4`) are processed via optimized device functions (`dev_dot_iq2_xxs_q8_K_block`) [rocm/ds4_rocm_moe.cuh:88-143]().
3.  **Profiling**: `routed_moe_decode_profile_print` and associated tracking events record granular latencies across expert loading stages [rocm/ds4_rocm_moe_launch.cuh:38-78]().

### Matrix Operations and rocWMMA
The backend leverages `rocWMMA` (`rocwmma::fragment`, `rocwmma::mma_sync`) for half-precision tensor core acceleration on AMD hardware [rocm/ds4_rocm_matmul.cuh:25-79]().
*   **Indexer**: `indexer_scores_wmma128_kernel` uses WMMA fragments to accelerate similarity scoring against compressed indices [rocm/ds4_rocm_indexer.cuh:128-203]().
*   **Hadamard Transform**: `indexer_hadamard_fp4_kernel` implements a fast Walsh-Hadamard transform followed by FP4 quantization [rocm/ds4_rocm_indexer.cuh:1-41]().
*   **hipBLASLt Integration**: GEMM routines integrate `hipBLASLt` handle management when available in the ROCm toolchain [rocm/ds4_rocm_runtime.cuh:20-34]().

**MoE Execution Flow**
```mermaid
graph LR
    subgraph "Router Stage"
        RS["ds4_gpu_router_select_warp_topk_tensor"]
    end

    subgraph "Launch Logic (rocm/ds4_rocm_moe_launch.cuh)"
        LL["routed_moe_q2_float_down_launch"]
        PSTART["routed_moe_decode_profile_record_event"]
        PCOLLECT["routed_moe_decode_profile_collect"]
    end

    subgraph "Compute Kernels (rocm/ds4_rocm_moe.cuh)"
        BATCH["dev_dot_iq2_xxs_q8_K_block"]
        WMMA["rocwmma::mma_sync"]
        LUT["dev_dot_iq2_xxs_q8_K_block_lut"]
    end

    RS -->|Expert IDs & Weights| LL
    LL --> PSTART
    PSTART --> BATCH
    PSTART --> WMMA
    PSTART --> LUT
    BATCH --> PCOLLECT
    WMMA --> PCOLLECT
    LUT --> PCOLLECT
```
Sources: [rocm/ds4_rocm_router.cuh:1-50](), [rocm/ds4_rocm_moe_launch.cuh:1-190](), [rocm/ds4_rocm_moe.cuh:88-143]()

## Strix Halo (`gfx1151`) Setup and Tuning

The ROCm backend is specifically tuned for the AMD Strix Halo APU (`gfx1151`). Proper operation requires specific kernel-level and system configuration to manage unified memory efficiently [STRIXHALO.md:1-6]().

### Memory Configuration
Because Strix Halo shares system RAM with the GPU, the GTT (Graphics Translation Table) aperture must be expanded to accommodate large model weights and KV caches without paging faults.
*   **Kernel Parameters**: Setting `amdgpu.gttsize=126976` (approx. 124 GiB) in the bootloader configuration provides adequate addressable aperture space for large model checkpoints [STRIXHALO.md:6]().
*   **TTM Limits**: Adjusting `ttm.pages_limit` allows the kernel memory manager to handle large buffer allocations backed by system memory [STRIXHALO.md:6]().

### Build Targets and Requirements
1.  **Dependencies**: Requires `hipcc`, `libhipblaslt-dev`, `librocwmma-dev`, and `libhipcub-dev` [STRIXHALO.md:6]().
2.  **rocWMMA Source Tree**: A complete `rocwmma/` header inclusion is required, matched to the installed ROCm version [STRIXHALO.md:6]().
3.  **Makefile Targets**: Build using `make strix-halo` or `make rocm` [STRIXHALO.md:6]().

| Parameter | Recommended Value (128GB System) | Purpose |
| :--- | :--- | :--- |
| `amdgpu.gttsize` | `126976` | Expands GPU-addressable memory pool to ~124GB [STRIXHALO.md:6]() |
| `DS4_ROCM_MAX_N_EXPERT` | `384` | Maximum expert count supported by the runtime [rocm/ds4_rocm_runtime.cuh:41]() |
| `DS4_ROCM_ATTENTION_SCORE_CAP` | `8192` | Shared memory buffer limit for attention scores [ds4_rocm.cu:76]() |

Sources: [STRIXHALO.md:1-6](), [rocm/ds4_rocm_runtime.cuh:38-48](), [ds4_rocm.cu:71-78]()

---

# Page: Interfaces: CLI, HTTP Server, and Agent

# Interfaces: CLI, HTTP Server, and Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4_agent.c](ds4_agent.c)
- [ds4_bench.c](ds4_bench.c)
- [ds4_cli.c](ds4_cli.c)
- [ds4_distributed.c](ds4_distributed.c)
- [ds4_help.c](ds4_help.c)
- [tests/test_gpu_args_cli.sh](tests/test_gpu_args_cli.sh)

</details>



This section provides a high-level overview of the three primary user-facing frontends built above the core execution engine of `ds4`: the Command-Line Interface (`ds4_cli.c`), the HTTP API Server (`ds4_server.c`), and the Native Coding Agent (`ds4_agent.c`), alongside the shared help infrastructure (`ds4_help.c`). While the core inference mechanics, tensor operations, and session handling reside in `ds4_engine` and `ds4_session`, these frontends implement specific interaction policies, terminal layouts, network protocols, and agentic tool loops [ds4_help.c:103-144]().

All three interfaces share the underlying Metal, CUDA, or ROCm acceleration and KV cache state management abstractions defined in `ds4.h`, ensuring consistent performance and memory efficiency across invocation modes [ds4.h:19-24]().

### Interface Relationship to Core Engine

The following diagram bridges the natural-language description of frontend frontends to their concrete code entities defined in `ds4.h` and the corresponding source files.

**Diagram: Frontend to Core Engine Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space: Frontends"
        CLI["ds4 binary"]
        SRV["ds4-server binary"]
        AGT["ds4-agent binary"]
    end

    subgraph "Code Entity Space: Engine API"
        ENG["ds4_engine"]
        SESS["ds4_session"]
        SYNC["ds4_session_sync()"]
        GEN["ds4_session_generate()"]
    end

    CLI -->|"manages"| ENG
    CLI -->|"owns"| SESS
    SRV -->|"worker manages"| ENG
    SRV -->|"worker owns"| SESS
    AGT -->|"worker manages"| ENG
    AGT -->|"worker owns"| SESS
    CLI -->|"invokes"| SYNC
    CLI -->|"invokes"| GEN
    SRV -->|"invokes"| SYNC
    SRV -->|"invokes"| GEN
    AGT -->|"invokes"| SYNC
    AGT -->|"invokes"| GEN
```
Sources: [ds4_cli.c:9-15](), [ds4_server.c:12-16](), [ds4_agent.c:61-65](), [ds4.h:13-17]()

---

## 4.1 Command-Line Interface (`ds4_cli.c`)

The `ds4` binary implements a terminal-native frontend supporting both one-shot prompt execution and an interactive Read-Eval-Print Loop (REPL) [ds4_help.c:132-133](). It handles command-line option parsing, prompt formatting via family-specific chat templates, terminal line editing through `linenoise`, and token sampling loops [ds4_cli.c:1-15]().

The CLI also provides diagnostic routines including logit and logprob dumping, speculative decoding verification flags, and perplexity evaluations [ds4_cli.c:62-93](). It also supports distributed inference coordination [ds4_cli.c:135-137]().

For technical details on option parsing, slash commands (`/think`, `/nothink`, `/ctx`, `/power`, `/steer`, `/read`), and prompt construction, see [Command-Line Interface (ds4_cli.c)](#4.1).

Sources: [ds4_cli.c:1-105](), [ds4_help.c:132-133]()

---

## 4.2 HTTP API Server (`ds4_server.c`)

The `ds4-server` binary exposes loaded models over standard HTTP endpoints compatible with OpenAI chat completions, Anthropic messages, and specialized responses APIs [ds4_help.c:134-135](). Its architecture relies on a non-blocking network listener paired with a resident session worker thread that serializes prefill and decode execution quanta [ds4_server.c:10-16]().

```mermaid
graph LR
    subgraph "Network & IO Layer"
        SOCKET["socket accept"]
        HTTP_THR["ds4_server.c thread"]
    end

    subgraph "Worker & Engine Layer"
        QUEUE["job queue"]
        WORKER["session worker thread"]
        SYNC_API["ds4_session_sync()"]
        GEN_API["ds4_session_generate()"]
    end

    subgraph "Storage Layer"
        KVSTORE["ds4_kvstore disk cache"]
    end

    SOCKET -->|"raw connection"| HTTP_THR
    HTTP_THR -->|"parse request"| QUEUE
    QUEUE -->|"dispatch job"| WORKER
    WORKER -->|"sync state"| SYNC_API
    SYNC_API -->|"checkpoint"| KVSTORE
    WORKER -->|"generate tokens"| GEN_API
    GEN_API -->|"SSE stream"| HTTP_THR
```
Sources: [ds4_server.c:10-16](), [ds4_help.c:134-135]()

The server supports Server-Sent Events (SSE) streaming, concurrent request queuing, automatic tool-call parsing, thinking-mode block extraction, and disk-backed KV cache persistence via `ds4_kvstore.h` [ds4_server.c:1-16]().

For deep technical details on server endpoints, streaming protocols, and the disk cache policy, see [HTTP API Server (ds4_server.c)](#4.2).

Sources: [ds4_server.c:1-43](), [ds4_help.c:134-135]()

---

## 4.3 Native Coding Agent (`ds4_agent.c`)

The `ds4-agent` binary combines the core engine with an autonomous coding agent loop, featuring a split thread architecture where the main thread manages terminal rendering and input via `linenoise`, while a background worker thread executes the live `ds4_session` [ds4_agent.c:61-65]().

```mermaid
graph TD
    subgraph "Terminal UI Layer"
        UI_THR["linenoise UI thread"]
    end

    subgraph "Worker & Parsing Layer"
        AGENT_WRK["agent_worker struct"]
        DSML_PARSE["dsml/glm/qwen tool parser"]
    end

    subgraph "Tool Execution Layer"
        BASH_JOB["agent_bash_job"]
        FS_TOOL["agent_replace_file() / read"]
    end

    UI_THR -->|"enqueue prompt"| AGENT_WRK
    AGENT_WRK -->|"ds4_session_generate()"| DSML_PARSE
    DSML_PARSE -->|"dispatch command"| BASH_JOB
    DSML_PARSE -->|"dispatch io"| FS_TOOL
    BASH_JOB -->|"tool output"| AGENT_WRK
    FS_TOOL -->|"tool output"| AGENT_WRK
    AGENT_WRK -->|"update display"| UI_THR
```
Sources: [ds4_agent.c:61-65](), [ds4_agent.c:122-196]()

The agent supports multi-model tool syntaxes (DSML, DSML41, GLM, Qwen), built-in file and shell operations (`bash`, `read`, `write`, `edit`, `search`, `list`), web search integration (`ds4_web.h`), streaming tool visualization, context compaction, and session checkpoint persistence [ds4_agent.c:1-196](). The `agent_worker` struct manages the state for the worker thread, including generation options, session details, and communication channels with the UI thread [ds4_agent.c:137-196]().

For implementation details on the editor state machine, tool dispatchers, and compaction heuristics, see [Native Coding Agent (ds4_agent.c)](#4.3).

Sources: [ds4_agent.c:1-196](), [ds4_help.c:136-137]()

---

# Page: Command-Line Interface (ds4_cli.c)

# Command-Line Interface (ds4_cli.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4_agent.c](ds4_agent.c)
- [ds4_bench.c](ds4_bench.c)
- [ds4_cli.c](ds4_cli.c)
- [ds4_distributed.c](ds4_distributed.c)
- [ds4_help.c](ds4_help.c)
- [linenoise.c](linenoise.c)
- [linenoise.h](linenoise.h)
- [tests/ds4_agent_terminal_test.py](tests/ds4_agent_terminal_test.py)
- [tests/ds4_agent_test.c](tests/ds4_agent_test.c)
- [tests/test_agent_compaction.py](tests/test_agent_compaction.py)
- [tests/test_gpu_args_cli.sh](tests/test_gpu_args_cli.sh)

</details>



The `ds4` binary provides a high-level interface to the DwarfStar engine, supporting DeepSeek-V4 (Flash/PRO), V4.1 Flash, and GLM 5.2/5.3 models [ds4_cli.c:8-14](). It implements two primary operational modes: a one-shot execution mode for single prompts and an interactive REPL (Read-Eval-Print Loop) that maintains session state and KV cache continuity across multiple turns [ds4_cli.c:10-14](). The CLI manages user input, ANSI-colored output formatting for "thinking" blocks, and diagnostic utilities while delegating graph execution and cache management to the core engine API [ds4_cli.c:12-14]().

### Operational Modes

The CLI determines its mode based on the presence of prompt arguments during initialization in `main()` [ds4_cli.c:1152-1210]().

| Mode | Trigger | Behavior |
| :--- | :--- | :--- |
| **One-shot** | `-p` or `--prompt-file` | Encodes the prompt, generates up to `n_predict` tokens, and exits [ds4_cli.c:10-12](). |
| **Interactive** | No prompt argument | Starts a REPL with `linenoise` integration. Reuses the live Metal/CUDA/ROCm KV checkpoint for follow-up turns [ds4_cli.c:10-12](). |
| **Inspect** | `--inspect` | Loads the model and prints a summary of tensors and metadata only [ds4_cli.c:97](). |

#### Logic Flow: CLI Entry Point
The `main()` function initializes `cli_config` and `ds4_engine`, then branches into either `run_one_shot()` or `run_interactive()` [ds4_cli.c:1152-1210](). It also handles distributed coordination logic if the engine is configured with a distributed role via `cli_distributed_coordinator()` [ds4_cli.c:132-134](). The CLI supports selecting backends via `--backend`, including `metal`, `cuda`, `rocm`, and `cpu` [ds4_cli.c:217-235]().

Sources: [ds4_cli.c:8-14](), [ds4_cli.c:97](), [ds4_cli.c:132-134](), [ds4_cli.c:217-235](), [ds4_cli.c:1152-1210]()

---

### Interactive REPL and Linenoise Integration

The interactive mode utilizes the `linenoise` library for line editing, UTF-8 support, and history management [ds4_cli.c:6](). It supports specialized slash-commands to modify session configuration and states without restarting the process.

#### Interactive Slash Commands
The CLI parses user input for specific prefixes during the REPL session:
*   `/think`, `/think-max`, `/nothink`: Selects the `ds4_think_mode` for the next assistant turn [ds4_cli.c:84]().
*   `/ctx N`: Recreates the interactive session with a new context size `N` [ds4_cli.c:66]().
*   `/power N`: Adjusts the GPU duty-cycle target (`1..100`) [ds4_help.c:172]().
*   `/steer`: Applies or toggles directional activation steering vectors.
*   `/read FILE`: Reads a prompt from a file and runs it as the next user message.
*   `/quit`, `/exit`: Leaves the interactive prompt and cleans up resources.

#### Signal Handling
The CLI installs a `SIGINT` handler (`cli_sigint_handler`) [ds4_cli.c:111-121](). During generation, a `Ctrl+C` interrupt sets a `volatile sig_atomic_t` flag `cli_interrupted` [ds4_cli.c:104]() that causes the sampling loop to terminate early and return to the `ds4>` prompt instead of exiting the program [ds4_cli.c:123-125](). If the engine is in a distributed state, it manages the `cli_dist_busy` flag to ensure the cluster drains gracefully [ds4_cli.c:114-121]().

#### Diagram: CLI and Engine Entity Mapping
This diagram bridges the natural language concepts and CLI configuration structures (`cli_config`, `cli_generation_options`) to the core engine API (`ds4_engine`, `ds4_session`, `ds4_sample`).

```mermaid
graph TD
    subgraph CLI_Space ["ds4_cli.c"]
        A["cli_config"] --> B["cli_generation_options"]
        A --> C["ds4_engine_options"]
        D["run_interactive()"]
        E["run_one_shot()"]
    end

    subgraph Core_Engine_Space ["ds4.h / ds4.c"]
        F["ds4_engine"]
        G["ds4_session"]
        H["ds4_sample()"]
    end

    D -- "Manages_Lifecycle" --> G
    E -- "Creates_Temporary" --> G
    C -- "Configures" --> F
    B -- "Parameters_for" --> H
    F -- "Owned_by" --> A
```
Sources: [ds4_cli.c:6-7](), [ds4_cli.c:61-102](), [ds4_cli.c:111-130](), [ds4_cli.c:1152-1210]()

---

### Prompt Building, Chat Templates, and Generation Loop

The core of `ds4_cli.c` handles token generation, prompt formatting via family-specific chat templates, text streaming, and speculative verification.

#### Prompt Building and Templates
Before entering the generation loop or `ds4_session_sync()`, the CLI constructs prompts using built-in chat template formatters (supporting DeepSeek, GLM, and Qwen formatting rules) and applies `ds4_prompt_prefix` configurations [ds4_cli.c:63-65]().

#### The Token Printer and ANSI Coloring
To handle reasoning capabilities (such as DeepSeek and GLM thinking modes), the CLI uses specialized printing logic to manage thinking blocks:
*   **Thinking Detection**: Monitors the generated token stream for boundaries marking reasoning start and end tags.
*   **ANSI Coloring**: Applies visual distinctions using the `help_colors` palette [ds4_help.c:19-32](). Colors include `cyan` for options, `yellow` for paragraphs, and `grey` for separators [ds4_help.c:24-27]().

#### Speculative Decoding (MTP / DSpark)
When an MTP support GGUF or DSpark support model is provided (via `--mtp-model` or `--dspark`), the CLI enables speculative decoding to accelerate inference:
1.  **Drafting**: The draft model predicts candidate tokens per speculative step.
2.  **Verification**: The base model verifies draft tokens in parallel batches.
3.  **Greedy Settings**: Speculative decoding disables strict greedy argmax unless required, managed via `cli_greedy_argmax_requested()` [ds4_cli.c:55-59]().

#### Diagram: Sampled Generation Loop Sequence
This diagram maps the step-by-step execution flow between `ds4_cli.c`, `ds4_session`, and `ds4_engine`.

```mermaid
sequenceDiagram
    participant CLI as "ds4_cli.c (run_interactive/run_one_shot)"
    participant SES as "ds4_session (ds4_session_sync)"
    participant ENG as "ds4_engine (ds4_sample)"

    CLI->>SES: "ds4_session_sync(session, prompt)"
    Note over SES: "Prefix matching & KV cache reuse"
    Loop "until n_predict reached or EOS"
        CLI->>ENG: "ds4_sample(session, gen_options)"
        ENG-->>CLI: "token_id + logprobs"
        CLI->>CLI: "token_printer(token_id)"
        Note right of CLI: "Handles ANSI thinking blocks & streaming"
        CLI->>SES: "ds4_session_add_token(session, token_id)"
    End
```
Sources: [ds4_cli.c:55-60](), [ds4_help.c:19-32](), [ds4_help.c:71-88](), [tests/test_gpu_args_cli.sh:1-184]()

---

### Diagnostic Modes and Special Pipelines

The CLI includes robust diagnostic capabilities invoked through specific flags [ds4_cli.c:74-90]():

*   **Logits and Logprob Dump**: `--dump-logprobs-path` and `--dump-logits-path` write greedy continuation top-logprobs and raw logits to JSON or binary files [ds4_cli.c:76-79](). The number of alternatives is controlled by `--logprobs-top-k` [ds4_cli.c:79]().
*   **Decode Consistency and Perplexity**:
    *   `--decode-consistency-tokens`: Evaluates numerical consistency across repeated decode runs [ds4_cli.c:80]().
    *   `--perplexity-file-path`: Computes model perplexity over an evaluation text file [ds4_cli.c:81]().
*   **Parity Verification**:
    *   `--first-token-test`: Executes an exact CPU whole-model pass for the first prompt token to verify GPU backend numerical parity [ds4_cli.c:89]().
    *   `--metal-graph-test` / `--metal-graph-full-test`: Compares GPU-resident Metal graph stages against CPU reference executions [ds4_cli.c:90-93]().
*   **Imatrix Collection**: Collects routed-MoE activation importance matrices via `--imatrix-dataset-path` and `--imatrix-output-path` [ds4_cli.c:82-84]().

Sources: [ds4_cli.c:74-93](), [ds4_help.h:1-16](), [tests/test_gpu_args_cli.sh:1-184]()

---

# Page: HTTP API Server (ds4_server.c)

# HTTP API Server (ds4_server.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4.h](ds4.h)
- [ds4_server.c](ds4_server.c)
- [tests/ds4_test.c](tests/ds4_test.c)
- [tests/test_cuda_mixed_batch.c](tests/test_cuda_mixed_batch.c)
- [tests/test_cuda_session_batch.c](tests/test_cuda_session_batch.c)
- [tests/test_qwen4_logit_dump.py](tests/test_qwen4_logit_dump.py)
- [tests/test_qwen4_mtp_limits.py](tests/test_qwen4_mtp_limits.py)
- [tests/test_qwen4_ngram_state.c](tests/test_qwen4_ngram_state.c)
- [tests/test_qwen4_ngrams.c](tests/test_qwen4_ngrams.c)
- [tests/test_server_batching.py](tests/test_server_batching.py)
- [tests/test_server_vision_live_state.py](tests/test_server_vision_live_state.py)

</details>



The `ds4-server` binary provides a high-performance HTTP and SSE interface for DwarfStar models (DeepSeek V4, GLM 5.2/5.3, Qwen3.8), implementing full compatibility with OpenAI chat/completions, Anthropic `/v1/messages`, and custom Responses API specifications. It is architected around a multi-threaded front-end request parser paired with a single resident worker thread that serializes execution against the GPU backend and manages session KV cache isolation [ds4_server.c:10-16]().

## Architecture and Threading Model

The server uses a blocking per-client connection model combined with a serialized job queue. This ensures that GPU operations, weight updates, and graph synchronizations never occur concurrently across client threads, preventing race conditions on non-thread-safe engine structures like `ds4_session` and `ds4_engine` [ds4_server.c:10-16]().

*   **Network Listener:** A main thread monitors `g_listen_fd` for incoming TCP connections and spawns a dedicated handler thread per client [ds4_server.c:44-65]().
*   **Client Threads:** Each client connection runs in a small blocking thread that parses HTTP headers, reads JSON payloads, and submits jobs to the engine queue [ds4_server.c:10-14]().
*   **Worker Thread:** A single worker thread owns the inference session state, dequeuing and executing client inference requests sequentially [ds4_server.c:13-16]().

### Request Data Flow and Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language & HTTP Space"
        A["Client HTTP Request (/v1/chat/completions or /v1/messages)"] --> B["Client Connection Thread"]
    end

    subgraph "Code Entity Space"
        B --> C["handle_http_request() [ds4_server.c:1990-1993]"]
        C --> D["job_push() [ds4_server.c:1990-1993]"]
        D --> E["worker_thread() [ds4_server.c:2000-2003]"]
        E --> F["ds4_session_sync() [ds4.h:69-70]"]
        F --> G["ds4_sessions_eval_batch() / ds4_sessions_eval_batch_speculative_argmax() [ds4.h:69-70]"]
    end

    subgraph "Streaming & Output Space"
        G --> H["SSE Event Stream / JSON Payload [ds4_server.c:1990-1993]"]
    end

    H --> B
```
Sources: [ds4_server.c:10-16](), [ds4_server.c:44-65](), [ds4_server.c:1990-1993](), [ds4_server.c:2000-2003](), [ds4.h:69-70]()

## Supported Endpoints and Request Parsing

The server implements three major API surface areas to accommodate diverse client SDKs:

| Endpoint | Protocol Standard | Supported Features |
| :--- | :--- | :--- |
| `/v1/chat/completions` | OpenAI | Chat history, tool calls, streaming, thinking modes, image inputs |
| `/v1/messages` | Anthropic | `tool_use` / `tool_result`, live continuation, thinking budgets |
| `/v1/responses` | OpenAI / DS4 Custom | Continuation-aware tool loops, stateful tool-call binding |

Request bodies are parsed using custom zero-copy parsing utilities (`json_string()`, `json_u16()`, `json_lit()`) designed to prevent double-free bugs and string memory leaks during malformed payloads [ds4_server.c:179-243]().

Sources: [ds4_server.c:179-243]()

## Tool-Call Parsing, Rendering, and Thinking Modes

Models in the DwarfStar family utilize native tokens or strict text templates (DSML) for tool invocation and reasoning.
*   **Tool-Call Parsing:** The server extracts tool declarations from incoming JSON and renders them into model-specific chat template tokens using `ds4_chat_append_tool_call()` and `ds4_chat_append_tool_result()` [ds4_server.c:1000-1003](), [ds4_server.c:1010-1013]().
*   **Thinking Modes:** Parameterized by `ds4_think_mode` (`DS4_THINK_NONE`, `DS4_THINK_LOW`, `DS4_THINK_MEDIUM`, `DS4_THINK_HIGH`, `DS4_THINK_MAX`), reasoning effort flags direct the engine to allocate internal scratch space and emit hidden reasoning tokens prior to final generation [ds4.h:25-31]().

Sources: [ds4.h:25-31](), [ds4_server.c:1000-1003](), [ds4_server.c:1010-1013]()

## Live Continuation vs. Stateless Replay

To avoid expensive context re-prefilling during multi-turn tool interactions, `ds4-server` implements a dual-mode continuation strategy.

1.  **Live Continuation:** When an incoming request (e.g., Anthropic `tool_result` or Responses API tool output) provides a `tool_use_id` or `call_id` matching the live server session state, the server bypasses prompt re-tokenization and checkpoint canonicalization. It appends only the new tool result suffix directly to the live KV cache [ds4_server.c:1010-1013]().
2.  **Stateless Replay:** If live state is absent (due to server restart or client routing changes), the server falls back to token-prefix matching and exact DSML tool-memory reconstruction [ds4_server.c:1020-1023]().

### Continuation Decision Flow

```mermaid
graph TD
    subgraph "Natural Language & Protocol Space"
        A["Incoming Tool Result / Follow-up Request"] --> B{"Matches Live tool_use_id or call_id? [ds4_server.c:1010-1013]"}
    end

    subgraph "Code Execution Space"
        B -- "Yes" --> C["Append Tool Suffix to Live KV (ds4_chat_append_tool_result) [ds4_server.c:1010-1013]"]
        B -- "No" --> D["ds4_kvstore_find_text_prefix() [ds4_kvstore.h:159-160]"]
        D --> E{"Found Disk/Memory Checkpoint?"}
        E -- "Yes" --> F["Restore Checkpoint & Retokenize Suffix"]
        E -- "No" --> G["Cold Prefill"]
    end

    C --> H["ds4_session_sync() [ds4.h:69-70]"]
    F --> H
    G --> H
```
Sources: [ds4_server.c:1010-1013](), [ds4_server.c:1020-1023](), [ds4_kvstore.h:159-160](), [ds4.h:69-70]()

## Image Inputs and Vision Encoders

For multimodal models (such as GLM 5.3 and DeepSeek V4 Vision), the server accepts image inputs via base64 data URLs or standard URIs [tests/test_server_vision_live_state.py:41-48]().
*   Incoming image payloads are decoded via internal third-party image decoders.
*   Encodings are processed by `ds4_engine_vision_encode_*` routines to generate `ds4_vision_embedding` tensors, which are inserted directly into prompt spans at token boundaries [ds4.h:182-198]().

Sources: [tests/test_server_vision_live_state.py:41-48](), [ds4.h:182-198]()

## Disk KV Cache Policy and Persistence

The server integrates with the `ds4_kvstore` subsystem to persist session checkpoints to disk, drastically accelerating prompt initialization for recurring conversations [ds4_kvstore.h:1-2]().

*   **SHA1 Prompt Indexing:** Checkpoints are keyed by computing a SHA1 hash of the rendered prompt prefix string [ds4_kvstore.h:41-42]().
*   **Block Boundary Alignment:** Prompts are trimmed and aligned to 2048-token boundaries to match the backend prefill chunk schedule and ensure identical compressor row finalization [ds4_kvstore.c:38-41]().
*   **Eviction and Budgets:** Under memory pressure or budget limits, `ds4_kvstore_evict()` evaluates checkpoints using hit frequency and recency weighting to reclaim disk space without evicting active multimodal sessions [ds4_kvstore.h:152-158]().

Sources: [ds4_kvstore.c:38-41](), [ds4_kvstore.h:1-2](), [ds4_kvstore.h:41-42](), [ds4_kvstore.h:152-158]()

## Batching

The `ds4-server` is designed to handle multiple concurrent requests efficiently through session batching. The model coordinator batches decode-ready sessions and serializes bounded prefill quanta [ds4_server.c:13-14](). This allows the GPU to process multiple sessions in a single inference call, improving throughput. The `ds4_sessions_eval_batch` and `ds4_sessions_eval_batch_speculative_argmax` functions are central to this mechanism, enabling parallel evaluation of multiple session states [tests/test_qwen4_ngram_state.c:30-31](), [tests/test_qwen4_ngram_state.c:35-36]().

Sources: [ds4_server.c:13-14](), [tests/test_qwen4_ngram_state.c:30-31](), [tests/test_qwen4_ngram_state.c:35-36]()

## SSE Streaming

The server supports Server-Sent Events (SSE) for streaming responses, allowing clients to receive tokens as they are generated. This is implemented by sending `data:` prefixed JSON events over the HTTP connection [ds4_server.c:1700-1703](). The `stream_chunk_json()` function is responsible for formatting and sending these events, including usage information if requested [ds4_server.c:1700-1703]().

Sources: [ds4_server.c:1700-1703]()

## Distributed Inference and Tensor Parallelism

When operating in distributed or tensor-parallel configurations, `ds4-server` acts as the primary coordinator (`DS4_DISTRIBUTED_COORDINATOR` / `DS4_TP_LEADER`) [ds4.h:73-74](), [ds4.h:106-107]().
*   The coordinator accepts client connections and serializes execution quanta across distributed worker nodes.
*   Activations and partial matvec sums are exchanged over high-speed RDMA or TCP fallbacks using the `DS4D` binary wire protocol [ds4_distributed.h:1-2]().

Sources: [ds4.h:73-74](), [ds4.h:106-107](), [ds4_distributed.h:1-2]()

---

# Page: Native Coding Agent (ds4_agent.c)

# Native Coding Agent (ds4_agent.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4_agent.c](ds4_agent.c)
- [ds4_cli.c](ds4_cli.c)
- [ds4_distributed.c](ds4_distributed.c)
- [ds4_web.c](ds4_web.c)
- [ds4_web.h](ds4_web.h)
- [linenoise.c](linenoise.c)
- [linenoise.h](linenoise.h)
- [tests/ds4_agent_terminal_test.py](tests/ds4_agent_terminal_test.py)
- [tests/ds4_agent_test.c](tests/ds4_agent_test.c)
- [tests/test_agent_compaction.py](tests/test_agent_compaction.py)

</details>



The `ds4-agent` is a terminal-based coding assistant designed for local software engineering tasks. It leverages supported model families and the DeepSeek Model Language (DSML) alongside alternative format parsers to interact with the local filesystem, shell, and web browser. Unlike the stateless HTTP server, the agent maintains a persistent, stateful session with advanced context management features like automatic compaction, line-level edit validation, streaming tool visualization, and session persistence.

## Architecture Overview

The agent operates using a single-process, multi-threaded terminal multiplexing architecture to ensure the UI remains responsive while the model performs heavy inference or executes long-running shell commands [ds4_agent.c:61-65]().

### Threading Model and State
*   **UI Thread (Main):** Handles terminal I/O using `linenoise`, renders streaming output, updates status lines, and processes user keyboard interrupts [ds4_agent.c:44-46](). It manages markdown rendering and thinking block formatting [ds4_agent.c:215-241]().
*   **Worker Thread:** Manages the `ds4_engine` and `ds4_session`. It executes the prefill/generation loop, manages the `transcript` token buffer, and dispatches native tools [ds4_agent.c:106-196]().

### Communication Lifecycle
The threads synchronize using a mutex/condition variable pair (`mu`, `cond`) and a pipe-based wake mechanism (`wake_fd`) to signal the UI thread when new tokens or status updates are available [ds4_agent.c:152-157](). The `agent_status` struct tracks prefill progress, generation speed (TPS), and context utilization [ds4_agent.c:107-120]().

**Agent Subsystem Interaction**
```mermaid
graph TD
    subgraph "UI_Thread"
        A["linenoise_Input"] --> B["agent_worker_Shared_State"]
        C["Token_Renderer"] --> D["Terminal_Output"]
    end

    subgraph "Worker_Thread"
        B --> E["worker_thread_main"]
        E --> F["ds4_session_sync"]
        E --> G["ds4_session_generate"]
        G --> H["Tool_Parser"]
        H --> I["Tool_Execution"]
        I --> J["agent_status_Update"]
        J --> B
    end

    subgraph "Core_Engine_Space"
        F --> K["ds4_engine"]
        G --> K
        K --> L["ds4_session"]
    end
```
Sources: [ds4_agent.c:61-196]()

---

## Linenoise Editing and Folds

The agent embeds a multiplexed, non-blocking adaptation of the `linenoise` line-editing library to manage user inputs while model output or tool execution is ongoing [linenoise.h:59-125]().

### Line State and Folding
*   **`struct linenoiseState`:** Manages terminal dimensions, buffers, queued input bytes from outer event loops, and paste-folding state [linenoise.h:62-100]().
*   **Fold Support:** Large text pastes or deep history items are automatically folded to keep the terminal view compact using `LINENOISE_MAX_FOLDS` (supporting up to 16 folded ranges) defined by `fold_start` and `fold_end` offsets [linenoise.h:51-83]().
*   **Synchronized Updates:** The UI thread uses `linenoiseBeginUpdate` and `linenoiseEndUpdate` combined with ANSI synchronization sequences (`\x1b[?2026h` / `\x1b[?2026l`) to batch terminal refreshes and eliminate flicker during concurrent worker updates [linenoise.c:121-173]().

Sources: [linenoise.c:1-173](), [linenoise.h:51-125]()

---

## Tool Syntaxes (DSML, GLM, Qwen)

The agent supports multiple model families by parsing distinct tool-call and schema syntaxes:

*   **DSML:** XML-like or structured block delimiters used by DeepSeek models for tool emission and argument passing.
*   **GLM & Qwen:** Function-calling and tool JSON schema formats handled natively by parsing structured output blocks [tests/ds4_agent_terminal_test.py:42-55]().
*   **Text Escaping Helpers:** Tool bodies use strict escaping rules defined in `ds4_tool_text.h` to prevent collisions with closing delimiters without resorting to full HTML entity encoding. Functions like `ds4_tool_text_escaped_close` and `ds4_tool_text_partial_escape` ensure streaming fragments do not split critical escape sequences.

Sources: [tests/ds4_agent_terminal_test.py:42-55]()

---

## Native Tool Suite & Web Integration

The agent implements a native tool suite to observe and modify the host environment.

| Tool | Purpose | Implementation Reference |
| :--- | :--- | :--- |
| `bash` | Execute shell commands asynchronously | `ds4_agent.c` |
| `read` | Read file contents with range support | `ds4_agent.c` |
| `write` | Create or overwrite files atomically | `ds4_agent.c` |
| `edit` | Line-level file modification with validation | `ds4_agent.c` |
| `search` | Literal or regex-based file search | `ds4_agent.c` |
| `list` | List directory contents | `ds4_agent.c` |
| `more` | Continue reading a file from last offset | `ds4_agent.c` |
| `google_search` | Perform web searches via Chrome CDP | [ds4_web.h:28-29]() |
| `visit_page` | Navigate to a URL via Chrome CDP | [ds4_web.h:30-31]()

### Edit Validation and Safety
The `edit` tool verifies line spans and expected content hashes before modifying files on disk. If a target file changes concurrently or does not match expectations, the operation is rejected to prevent file corruption [tests/ds4_agent_test.c:31-101]().

### Web Integration (`ds4_web`)
The `ds4_web` subsystem uses Chrome DevTools Protocol (CDP) to interface with a browser instance for Google searches (`ds4_web_google_search`) and page visiting (`ds4_web_visit_page`) [ds4_web.h:25-32](). It requires explicit user confirmation via `ds4_web_confirm_fn` before launching browser processes or accessing external URLs [ds4_web.h:7-16]().

Sources: [tests/ds4_agent_test.c:31-166](), [ds4_web.c:1-53](), [ds4_web.h:1-33]()

---

## Context Compaction Lifecycle

When a conversation approaches the model's maximum context window (`ctx_size`), the agent initiates a compaction cycle to preserve task history.

1.  **Triggers:** Reaching approximately 85% of `ctx_size` or encountering a tool output overflow [tests/test_agent_compaction.py:1-177]().
2.  **Summarization:** The session rolls back to generate a durable task-state summary using the underlying `ds4_session` and engine [tests/test_agent_compaction.py:125-144]().
3.  **Reconstruction:** The transcript is rebuilt combining the system prompt, the synthesized summary, and a raw tail of recent messages [tests/test_agent_compaction.py:128-177]().

**Context Compaction Data Flow**
```mermaid
sequenceDiagram
    participant W as "agent_worker"
    participant S as "ds4_session"
    participant E as "ds4_engine"

    Note over W: Context_Exceeds_Threshold
    W->>S: "ds4_session_rewind"
    W->>E: Generate_Summary_Internal_Prompt
    E-->>W: Durable_Task_State_Text
    W->>W: Rebuild_Transcript
    W->>S: "ds4_session_sync" with summary and tail
    Note over W: Compaction_Complete
```
Sources: [tests/test_agent_compaction.py:1-177]()

---

## Session Persistence and Slash Commands

The agent allows hibernating and resuming coding tasks via built-in slash commands backed by `ds4_kvstore`.

### Supported Slash Commands
*   `/save <name>`: Persists the active transcript and KV cache state to disk.
*   `/switch <name>`: Loads a previously saved session snapshot.
*   `/history`: Displays available session archives and timestamps.
*   `/new`: Clears current session state and initializes a fresh transcript [tests/test_agent_compaction.py:145-151]().

Sources: [ds4_agent.c:1-196](), [tests/test_agent_compaction.py:145-151]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TESTING.md](docs/TESTING.md)
- [ds4.h](ds4.h)
- [ds4_server.c](ds4_server.c)
- [tests/ds4_test.c](tests/ds4_test.c)

</details>



The purpose of this page is to provide a high-level overview of the test and QA infrastructure in DwarfStar (`ds4`), covering the C test runner, backend-specific kernel tests, Python integration tests, test vectors, and the mandatory pre-release gate.

The `ds4` codebase includes a multi-layered testing infrastructure designed to ensure numerical parity between Metal, CUDA, and ROCm GPU kernels and CPU references, validate long-context stability, and verify model output against official DeepSeek and GLM API ground truths.

The testing system is primarily split between a dedicated test runner (`tests/ds4_test.c`) and a vector-based validation system used to detect regressions in model weights or inference logic. Before any release, the `QA_BEFORE_RELEASES.md` document serves as a mandatory gate, detailing specific manual and automated checks across all supported hardware backends [docs/TESTING.md:6-8]().

## Test Infrastructure Overview

The test suite is designed to be run against a real model file, typically `ds4flash.gguf`, which can be specified via the `DS4_TEST_MODEL` environment variable [tests/ds4_test.c:18-21](). It utilizes the same `ds4_engine` and `ds4_session` abstractions used by the CLI and Server, but wraps them in assertion-heavy test cases.

### Core Components

*   **ds4_test Binary**: The primary test runner that executes unit tests, kernel regression tests, and logprob vector validation [tests/ds4_test.c:1-3]().
*   **Metal/CUDA/ROCm Smoke Tests**: Backend-specific routines that validate GPU kernels against reference calculations to prevent hardware-specific regressions [tests/ds4_test.c:95-103](), [docs/TESTING.md:20-27]().
*   **Logprob Vector Validation**: A system that compares the local model's output probabilities against "official" vectors captured from the DeepSeek or OpenRouter APIs to ensure bit-compatible intelligence [docs/TESTING.md:31-32]().
*   **DSpark Acceptance**: Specialized scripts that verify speculative decoding acceptance rates and output identity.
*   **QA Release Gate**: A comprehensive checklist in `QA_BEFORE_RELEASES.md` covering repository sanity, multi-GPU placement, and SSD streaming quality [docs/TESTING.md:6-8]().

### System Architecture

The following diagram illustrates how the test runner interacts with the core engine and external validation data, bridging the natural language domain to code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Official API Ground Truth"]
        B["Long Context Prompts"]
        C["Backend-Specific Kernel Behavior"]
    end

    subgraph "Code Entity Space"
        D["tests/ds4_test.c"]
        E["ds4_engine"]
        F["ds4_gpu.h"]
        G["official.vec Fixtures"]
        H["fetch_official_vectors.py"]
        I["tests/test_session_state_gpu"]
        J["tests/test_glm53_kda"]
        K["tests/test_mxfp4_metal"]
    end

    A -- "captured by" --> H
    H -- "generates" --> G
    G -- "parsed by" --> D
    D -- "instantiates" --> E
    E -- "calls" --> F
    B -- "loaded into" --> D
    D -- "validates" --> E
    C -- "tested by" --> I
    C -- "tested by" --> J
    C -- "tested by" --> K
```
Sources: [tests/ds4_test.c:105-129](), [docs/TESTING.md:20-27]()

---

## Test Suite and Harnesses

The `ds4_test` utility is a standalone binary built from `tests/ds4_test.c`. It includes the server logic via `DS4_SERVER_TEST` to allow testing of high-level features like tool-call parsing and KV disk-cache bookkeeping alongside low-level kernel validation [tests/ds4_test.c:1-4]().

### Key Test Categories
*   **Numerical Parity**: Validates that optimized GPU kernels produce results within a small epsilon of reference calculations. It tracks ULP and absolute error stats [tests/ds4_test.c:155-186]().
*   **DSpark Verification**: Ensures speculative decoding output remains consistent with greedy-decode baselines while maintaining target acceptance rates.
*   **Multi-GPU & TP**: Validates device placement and refusal logic, ensuring that invalid VRAM budgets or device counts reach the shared GPU parser.
*   **CLI Option Parsing**: A dedicated shell script `tests/test_gpu_args_cli.sh` ensures all frontend binaries (`ds4`, `ds4-server`, `ds4-bench`, `ds4-agent`) correctly handle GPU configuration flags.

For details, see **[Test Suite and Harnesses](#5.1)**.

Sources: [tests/ds4_test.c:1-4](), [docs/TESTING.md:15-18]()

---

## Test Vectors and Reference Comparison

The test-vector system ensures that the `ds4` implementation remains aligned with official model providers. This is critical for verifying that quantization and custom kernels do not degrade model intelligence.

### Vector Categories
The system uses primary prompt categories to exercise different model capabilities, such as short factual prompts, code completion, reasoning sequences, and long memory archives.

### Tooling and Formats
*   **`official.vec`**: A compact C fixture format storing the best logprob slices provided by reference APIs.
*   **`fetch_official_vectors.py`**: A Python script used to regenerate the official fixtures from remote providers.
*   **Quality Scorer**: The `score_official` tool in `gguf-tools` measures Average NLL and top-logprob agreement against stored manifests to block releases with material quality regressions [docs/TESTING.md:55-57]().

For details, see **[Test Vectors and Reference Comparison](#5.2)**.

Sources: [docs/TESTING.md:31-32](), [docs/TESTING.md:55-57]()

---

## Release QA Gate

The release QA gate (`QA_BEFORE_RELEASES.md`) outlines the mandatory pre-release procedure, build sanity rules, and regression matrices across backends (Metal, CUDA/DGX Spark, and ROCm/Strix Halo) [docs/TESTING.md:6-8]().

```mermaid
sequenceDiagram
    participant U as "Developer"
    participant T as "ds4_test"
    participant E as "ds4_engine"
    participant G as "ds4_gpu"
    participant V as "official.vec"

    U->>T: "Run --logprob-vectors"
    T->>V: "Load ground truth tokens"
    T->>E: "ds4_engine_open()"
    E->>G: "ds4_gpu_init()"
    T->>E: "Generate tokens for prompt"
    E->>G: "Execute GPU Kernels"
    G-->>E: "Return Logits"
    E-->>T: "Return Logprobs"
    T->>T: "Compare Logprobs vs Vector"
    T-->>U: "PASS / FAIL"
```
Sources: [tests/ds4_test.c:105-137](), [docs/TESTING.md:31-32]()

For details, see **[Release QA Gate](#5.3)**.

Sources: [docs/TESTING.md:6-8]()

---

# Page: Test Suite and Harnesses

# Test Suite and Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TESTING.md](docs/TESTING.md)
- [tests/cuda_long_context_smoke.c](tests/cuda_long_context_smoke.c)
- [tests/test_mxfp4_metal.c](tests/test_mxfp4_metal.c)
- [tests/test_q4k_dot.c](tests/test_q4k_dot.c)
- [tests/test_sampling.c](tests/test_sampling.c)
- [tests/test_session_state.c](tests/test_session_state.c)

</details>



This page details the test suite and validation harnesses for DwarfStar (`ds4`), covering the directory structure under `tests/`, execution options, C unit/integration tests (`ds4_test.c`), session state and rewind logic, per-backend kernel and quantization parity checks, Python server/agent integration tests, and release build targets.

Sources: [docs/TESTING.md:1-8]()

## Test Directory Layout and Execution Harnesses

The test infrastructure is partitioned into C unit tests, model-backed integration tests, Python harness scripts, and shell test vectors located within the `tests/` directory.

### Key Make Targets and Shell Harnesses
*   `make ds4_test`: Runs the core C test suite. [docs/TESTING.md:15]()
*   `make ds4_agent_test`: Runs agent-specific tests. [docs/TESTING.md:15]()
*   `make test-session-state`: Runs session state tests. [docs/TESTING.md:15]()
*   `make test`: Also includes model-backed tests. [docs/TESTING.md:29]()
*   `make test-rocm`: For ROCm backend specific tests. [docs/TESTING.md:30]()
*   `make tests/test_session_state_gpu`: Runs GPU-specific session state tests. [docs/TESTING.md:23]()
*   `make tests/test_glm53_kda`: Runs GLM 5.3 KDA tests. [docs/TESTING.md:23]()
*   `make tests/test_mxfp4_metal`: Runs MXFP4 Metal tests. [docs/TESTING.md:23]()

Sources: [docs/TESTING.md:15](), [docs/TESTING.md:23](), [docs/TESTING.md:29-30]()

## Core Test Framework (`ds4_test.c`)

The primary test runner is implemented in `tests/ds4_test.c`, which builds against internal server and engine entry points. It initializes fast or quality engines based on environment configurations and selects hardware backends via `DS4_TEST_BACKEND`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["TestRunnerCLI"] --> B["FastEngineConfig"]
        A --> C["QualityEngineConfig"]
        A --> D["BackendSelector"]
    end

    subgraph "Code_Entity_Space"
        B --> E["test_open_engine()"]
        C --> E
        D --> F["test_model_backend()"]
        E --> G["ds4_engine_open()"]
        F --> H["DS4_BACKEND_METAL"]
        F --> I["DS4_BACKEND_CUDA"]
        F --> J["DS4_BACKEND_CPU"]
    end
```

Sources: [docs/TESTING.md:15]()

## Session State, Rewind, and Snapshot Tests

Session management, prefix matching, and speculative rollback are verified across `tests/ds4_test.c` and `tests/test_session_state.c`.

*   **Prefix Matching & Vision State**: `test_vision_prefix` and `test_vision_fingerprint_prefix` assert that cached checkpoints correctly match token indices, vision bounding spans, and pixel fingerprints while safely rejecting modified inputs. `ds4_session_vision_prefix_matches` [tests/test_session_state.c:15-19]() and `ds4_session_vision_fingerprint_prefix_matches` [tests/test_session_state.c:92-98]() are key functions for this.
*   **Rewind & Replay Semantics**: `test_rewind` [tests/test_session_state.c:120-144]() verifies that truncating a session restores cached verify snapshots and lands on identical logit distributions when replayed. The `ds4_session_rewind` function [tests/test_session_state.c:134]() is central to this.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["SessionRewind"] --> B["PrefixValidation"]
        A --> C["SnapshotRestore"]
    end

    subgraph "Code_Entity_Space"
        B --> D["ds4_session_vision_prefix_matches()"]
        B --> E["ds4_session_vision_fingerprint_prefix_matches()"]
        C --> F["ds4_session_rewind()"]
        C --> G["ds4_session_load_snapshot()"]
    end
```

Sources: [tests/test_session_state.c:6-118](), [tests/test_session_state.c:120-144]()

## Per-Backend Kernel and Quantization Parity Tests

Numerical parity between host reference loops and GPU execution paths is enforced via specialized unit test programs:

*   **Q4_K Dot Product (`tests/test_q4k_dot.c`)**: This test validates block structures (`block_q4_K` [tests/test_q4k_dot.c:15-20]() size 144 bytes, `block_q8_K` [tests/test_q4k_dot.c:22-26]() size 292 bytes), scale/min extraction (`q4_k_get_scale_min` [tests/test_q4k_dot.c:47-54]()), and vector dot products (`vec_dot_q4_K_q8_K` [tests/test_q4k_dot.c:57-95]()) against a full floating-point dequantization reference (`ref_dot` [tests/test_q4k_dot.c:98-117]()). The `test_block_sizes` [tests/test_q4k_dot.c:145-150](), `test_scale_extraction` [tests/test_q4k_dot.c:152-180](), and `test_dot_reference` [tests/test_q4k_dot.c:182-205]() functions perform these checks.
*   **MXFP4 Layout (`tests/test_mxfp4_metal.c`)**: This test checks E8M0 scale decoding (`e8m0_to_f32` [tests/test_mxfp4_metal.c:39-44]()) and nibble bit-packing for DeepSeek V4 Flash formats. The `dot_mxfp4` function [tests/test_mxfp4_metal.c:47-60]() calculates the dot product for MXFP4 blocks, and `fill_matrix` [tests/test_mxfp4_metal.c:63-82]() populates test matrices. The `compare_values` function [tests/test_mxfp4_metal.c:84-108]() is used to verify the results.
*   **CUDA Long Context Smoke Test (`tests/cuda_long_context_smoke.c`)**: This test includes `check_large_topk` [tests/cuda_long_context_smoke.c:22-87]() to verify `ds4_gpu_indexer_topk_tensor` [tests/cuda_long_context_smoke.c:44]() performance and correctness for large `top_k` values, and `check_decode_attention_overflow_path` [tests/cuda_long_context_smoke.c:89-157]() to ensure attention mechanisms handle large context sizes without overflow or data loss.

Sources: [tests/test_q4k_dot.c:13-205](), [tests/test_mxfp4_metal.c:39-108](), [tests/cuda_long_context_smoke.c:22-157]()

## Python Integration, Server, and Agent Harnesses

Higher-level subsystems use Python test scripts to validate API concurrency, streaming, and chunk boundaries.

*   **`tests/test_server_batching.py`**: Submits concurrent HTTP requests to `ds4-server` under mixed prompt lengths and seeds, asserting deterministic response matching across parallel inference slots.
*   **`tests/test_qwen4_logit_dump.py`**: Validates teacher-forced and all-row logit output streams across chunk boundaries, verifying zero shift or corruption.

Sources: [docs/TESTING.md:33-36]()

## Release QA Gate Summary

Before release tagging, verification must clear the regression matrix defined in `QA_BEFORE_RELEASES.md`:

| Validation Domain | Scope | Target Command |
| :--- | :--- | :--- |
| **Build Sanity** | Cross-backend compilation | `make clean && make cuda-spark` |
| **Core Engine** | Numerical parity and unit suite | `make test` |
| **CLI & GPU Args** | VRAM tiers and flag parsing | `tests/test_gpu_args_cli.sh` |
| **DSpark / MTP** | Speculative verification contract | `make dspark-acceptance` |

Sources: [docs/TESTING.md:3-8]()

---

# Page: Test Vectors and Reference Comparison

# Test Vectors and Reference Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/run_glm53_vision_quality.py](tests/run_glm53_vision_quality.py)
- [tests/test-vectors/README.md](tests/test-vectors/README.md)
- [tests/test-vectors/fetch_official_vectors.py](tests/test-vectors/fetch_official_vectors.py)
- [tests/test-vectors/flash-0731/local-golden.vec](tests/test-vectors/flash-0731/local-golden.vec)
- [tests/test-vectors/flash-0731/manifest.json](tests/test-vectors/flash-0731/manifest.json)
- [tests/test-vectors/flash-0731/official.vec](tests/test-vectors/flash-0731/official.vec)
- [tests/test-vectors/flash-0731/official/long_code_audit.official.json](tests/test-vectors/flash-0731/official/long_code_audit.official.json)
- [tests/test-vectors/flash-0731/official/long_memory_archive.official.json](tests/test-vectors/flash-0731/official/long_memory_archive.official.json)
- [tests/test-vectors/flash-0731/official/short_code_completion.official.json](tests/test-vectors/flash-0731/official/short_code_completion.official.json)
- [tests/test-vectors/flash-0731/official/short_italian_fact.official.json](tests/test-vectors/flash-0731/official/short_italian_fact.official.json)
- [tests/vision-fixtures/glm53/README.md](tests/vision-fixtures/glm53/README.md)
- [tests/vision-fixtures/glm53/cases.json](tests/vision-fixtures/glm53/cases.json)
- [tests/vision-fixtures/glm53/diagram.png](tests/vision-fixtures/glm53/diagram.png)
- [tests/vision-fixtures/glm53/earth.jpg](tests/vision-fixtures/glm53/earth.jpg)
- [tests/vision-fixtures/glm53/screenshot.png](tests/vision-fixtures/glm53/screenshot.png)
- [tests/vision-fixtures/glm53/spatial.png](tests/vision-fixtures/glm53/spatial.png)
- [tests/vision-fixtures/glm53/text.png](tests/vision-fixtures/glm53/text.png)

</details>



The test-vector system provides a mechanism for validating the numerical and logical correctness of the inference engine by comparing local model outputs against "golden" continuations captured from official model APIs and hosted endpoints [tests/test-vectors/README.md:3-6](). These vectors detect regressions in tokenization, chat templating, attention mechanisms, and logit distributions across supported architectures including DeepSeek V4 Flash, PRO, V4.1, GLM 5.2/5.3, and Qwen3.8 Flash [tests/test-vectors/README.md:3-18]().

## System Architecture and Vector Sets

The infrastructure spans multiple tracked vector sets and dedicated collection/audit tools. Fixtures are categorized by model family and checkpoint date to avoid cross-version contamination [tests/test-vectors/README.md:8-18]().

### Tracked Vector Sets
- `flash-0731/`: Current July 31 DeepSeek V4 Flash checkpoint and the default target for `ds4_test` [tests/test-vectors/README.md:11-12]().
- `flash-pre-0731/`: Historical vectors and local golden references from the checkpoint served before July 31 [tests/test-vectors/README.md:13-14]().
- `glm-openrouter/`: GLM 5.2 and GLM 5.3 vector sets collected via OpenRouter endpoints (`parasail/fp8` and pinned Z.AI FP8 variants) [tests/test-vectors/README.md:63-76]().
- Vision fixtures (`tests/vision-fixtures/glm53/`): Small images and `cases.json` for testing GLM 5.3 vision capabilities, including OCR, spatial relations, and photograph recognition [tests/vision-fixtures/glm53/README.md:1-6](), [tests/vision-fixtures/glm53/cases.json:1-45]().

**Diagram: Vector Generation and Entity Pipeline**

```mermaid
graph TD
    subgraph "External_API_Space"
        DS_API["DeepSeek_API_Endpoint"]
        OR_API["OpenRouter_API_Endpoint"]
    end

    subgraph "Python_Collection_Scripts"
        FETCH_OFF["fetch_official_vectors.py"]
        FETCH_GLM["fetch_openrouter_glm_vectors.py"]
        RUN_GLM_VISION["run_glm53_vision_quality.py"]
    end

    subgraph "Local_Vector_Files"
        VEC_COMP["official.vec"]
        GOLDEN_LOC["local-golden.vec"]
        MANIFEST_TSV["manifest.tsv"]
        VISION_CASES["cases.json"]
        VISION_IMAGES["diagram.png, earth.jpg, screenshot.png, text.png, spatial.png"]
    end

    DS_API -- "top_logprobs=20" --> FETCH_OFF
    OR_API -- "parasail/fp8" --> FETCH_GLM
    OR_API -- "Z.AI provider" --> RUN_GLM_VISION
    FETCH_OFF --> VEC_COMP
    FETCH_GLM --> VEC_COMP
    FETCH_GLM --> MANIFEST_TSV
    VEC_COMP --> GOLDEN_LOC
    RUN_GLM_VISION --> VISION_CASES
    VISION_CASES -- "references" --> VISION_IMAGES
```

**Sources:**  
[tests/test-vectors/README.md:3-76](),  
[tests/vision-fixtures/glm53/README.md:1-6](),  
[tests/vision-fixtures/glm53/cases.json:1-45]()

## Fetch Scripts and Collection Pipelines

Vector generation relies on Python scripts configured for strict parameter parity (temperature 0, deterministic top-k logprobs, and disabled reasoning/thinking modes where applicable) [tests/test-vectors/README.md:34-42]().

- **DeepSeek Vector Fetcher (`tests/test-vectors/fetch_official_vectors.py`)**: Queries the DeepSeek API using explicit checkpoint labels, writing raw JSON responses and compiling them into compact `official.vec` files [tests/test-vectors/README.md:31-42]().
- **GLM OpenRouter Fetcher (`tests/test-vectors/fetch_openrouter_glm_vectors.py`)**: Gathers GLM 5.2/5.3 continuations and populates `tests/test-vectors/glm-openrouter/official.vec` along with `manifest.tsv` for scoring utilities [tests/test-vectors/README.md:63-76]().
- **GLM 5.3 Vision Quality Script (`tests/run_glm53_vision_quality.py`)**: Runs fixed vision fact tests against an OpenAI-compatible endpoint, comparing responses to expected facts defined in `cases.json` [tests/vision-fixtures/glm53/README.md:12-21](), [tests/run_glm53_vision_quality.py:1-91](). It can compare against a local `ds4-server` or the official Z.AI provider via OpenRouter [tests/vision-fixtures/glm53/README.md:8-21]().

**Sources:**  
[tests/test-vectors/README.md:31-76](),  
[tests/vision-fixtures/glm53/README.md:8-21](),  
[tests/run_glm53_vision_quality.py:1-91]()

## Fixture Formats

### Compact Official Vector Format (`official.vec`)
Optimized for direct parsing by the C test suite (`tests/ds4_test.c`), `official.vec` records test cases as flat lines:
- **Case Definition**: `case <id> <ctx> <steps> <prompt-file>` [tests/test-vectors/fetch_official_vectors.py:193-194]()
- **Step Entries**: `step <index> <hex_token_bytes> <top_count>` [tests/test-vectors/fetch_official_vectors.py:195]()
- **Top Token Entries**: Alternative token hex codes and log probabilities [tests/test-vectors/fetch_official_vectors.py:196]()

### Local Golden Vectors (`local-golden.vec`)
Stores wider slices of local token logits captured from execution runs to catch backend numerical drift or GPU kernel regressions that preserve greedy tokens while altering probability distribution quality [tests/test-vectors/README.md:27-29]().

### Vision Fixtures (`tests/vision-fixtures/glm53/cases.json`)
The `cases.json` file defines a set of vision test cases, each specifying:
- `name`: A unique identifier for the test case [tests/vision-fixtures/glm53/cases.json:3]().
- `image`: The path to the image file (e.g., `diagram.png`, `earth.jpg`) [tests/vision-fixtures/glm53/cases.json:4]().
- `prompt`: The natural language prompt to be sent with the image [tests/vision-fixtures/glm53/cases.json:5]().
- `required`: A list of strings or lists of strings that must be present in the model's answer (case-insensitive) [tests/vision-fixtures/glm53/cases.json:6]().
- `forbidden`: An optional list of strings that must *not* be present in the model's answer [tests/vision-fixtures/glm53/cases.json:7]().

The images themselves are standard PNG or JPEG files, such as `diagram.png` [tests/vision-fixtures/glm53/diagram.png:1-20](), `earth.jpg` [tests/vision-fixtures/glm53/earth.jpg:1-40](), `screenshot.png` [tests/vision-fixtures/glm53/screenshot.png:1-19](), `spatial.png` [tests/vision-fixtures/glm53/spatial.png:1-39](), and `text.png` [tests/vision-fixtures/glm53/text.png:1-21]().

**Sources:**  
[tests/test-vectors/README.md:25-29](),  
[tests/test-vectors/fetch_official_vectors.py:193-196](),  
[tests/vision-fixtures/glm53/cases.json:1-45](),  
[tests/vision-fixtures/glm53/diagram.png:1-20](),  
[tests/vision-fixtures/glm53/earth.jpg:1-40](),  
[tests/vision-fixtures/glm53/screenshot.png:1-19](),  
[tests/vision-fixtures/glm53/spatial.png:1-39](),  
[tests/vision-fixtures/glm53/text.png:1-21]()

## Auditing Local Logprob Dumps and Score Validation

Engine outputs can be audited by generating detailed logprob dumps via the CLI interface and evaluating them against official references using dedicated validation scripts [tests/test-vectors/README.md:98-105]().

```sh
./ds4 --metal --nothink -sys "" --temp 0 -n 4 --ctx 16384 \
  --prompt-file tests/test-vectors/flash-0731/prompts/long_code_audit.txt \
  --dump-logprobs /tmp/long_code_audit.ds4.json \
  --logprobs-top-k 20
```

Validation utilities include:
- `gguf-tools/quality-testing/validate_scores.py`: Verifies complete score TSV files, checking NLL calculations, MAE metrics, and token-level match precision.
- `gguf-tools/quality-testing/compare_frontier_logits.py`: Enforces strict finite float32 bit identity across `ds4-bench` frontier dump files.

**Sources:**  
[tests/test-vectors/README.md:98-105]()

## Execution in the C Test Suite (`ds4_test`)

The test runner in `tests/ds4_test.c` loads fixture files and executes validation routines:
- `--logprob-vectors`: Compares official API vectors against runtime engine generations [tests/test-vectors/README.md:44-47]().
- `--local-golden-vectors`: Validates full distribution logits against stored golden files [tests/test-vectors/README.md:48-49]().
- `--metal-ssd-streaming-cache-pressure`: A focused regression check for issue #384, pinning `DS4_METAL_PREFILL_CHUNK=2048` and forcing a 16GiB routed-expert cache to verify buffer synchronization during layer-batched decode [tests/test-vectors/README.md:78-92]().

**Diagram: C Test Suite and Validation Execution Flow**

```mermaid
graph LR
    subgraph "Engine_Test_Runtime"
        MAIN_TEST["ds4_test main()"]
        ENG_OPEN["ds4_engine_open()"]
        SES_SYNC["ds4_session_sync()"]
        GEN_STEP["ds4_session_gen_step()"]
        VAL_SCRIPT["Python Validation Scripts"]
    end

    VEC_FILE["official.vec / local-golden.vec"] --> MAIN_TEST
    MAIN_TEST --> ENG_OPEN
    ENG_OPEN --> SES_SYNC
    SES_SYNC --> GEN_STEP
    GEN_STEP --> VAL_SCRIPT
```

**Sources:**  
[tests/test-vectors/README.md:44-92]()

---

# Page: Release QA Gate

# Release QA Gate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QA_BEFORE_RELEASES.md](QA_BEFORE_RELEASES.md)
- [README.md](README.md)
- [tests/dspark_acceptance_fixture.sh](tests/dspark_acceptance_fixture.sh)
- [tests/test_dspark_eos_contract.py](tests/test_dspark_eos_contract.py)
- [tests/test_dspark_rewind.py](tests/test_dspark_rewind.py)
- [tests/test_mmvq.cu](tests/test_mmvq.cu)
- [tests/test_server_speculative_stop.py](tests/test_server_speculative_stop.py)

</details>



This section specifies the pre-release quality assurance (QA) gate for DwarfStar (`ds4`), defining procedural checks, build sanity rules, target hardware environments, regression matrices, and acceptance fixture scripts that must be executed prior to tagging or pushing a release build.

Sources: `QA_BEFORE_RELEASES.md:1-40`()

---

## 1. Scope, Environment, and Safety Constraints

The QA gate exercises code paths that have historically experienced regressions, including Metal graph inference, CUDA, ROCm, SSD streaming, distributed execution, the disk KV cache, server APIs, and the agent TUI state machine.

### Preferred Release Test Hosts
- **CUDA / DGX Spark**: `antirez@dgxspark1` and `antirez@dgxspark2`, utilizing their direct 200 Gb/s RoCE link for network tensor parallelism (TP).
- **Metal / Distributed Mac Testing**: `mac-m5max-it` and `mac-m5max-us`, connected via Wi-Fi and a Thunderbolt 5 (TB5) point-to-point link.
- **ROCm**: The Strix Halo system located at `antirez@strixhalo` (Framework Desktop).

> **Critical Safety Constraint**: `192.168.60.250` is permission-only. Never connect to it for QA, start/stop its server, build there, or run tests/benchmarks without explicit, per-pass permission from Salvatore.

Sources: `QA_BEFORE_RELEASES.md:3-40`()

```mermaid
graph TD
    subcode["Code Entity & Script Space"]
        BuildTarget["make cuda-spark / strix-halo"]
        DSparkFixture["tests/dspark_acceptance_fixture.sh"]
        EOSContract["tests/test_dspark_eos_contract.py"]
        RewindTest["tests/test_dspark_rewind.py"]
        MMQTest["tests/test_mmvq.cu"]
        ServerSpeculativeStopTest["tests/test_server_speculative_stop.py"]
    end

    subsystem["Natural Language Testing Space"]
        RepoSanity["Repository & Build Sanity"] --> BuildTarget
        BackendMatrix["Per-Backend Regression"] --> MMQTest
        DSparkValidation["DSpark & Agent TUI Validation"] --> DSparkFixture
        CoreRegression["Core Regression Tests"] --> EOSContract
        CoreRegression --> RewindTest
        CoreRegression --> ServerSpeculativeStopTest
    end

    style subcode fill:none,stroke:#000,stroke-width:2px
    style subsystem fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Bridging high-level release QA categories to codebase execution scripts and build targets.*
Sources: `QA_BEFORE_RELEASES.md:41-99`(), `tests/dspark_acceptance_fixture.sh:1-25`(), `tests/test_dspark_eos_contract.py:1-40`(), `tests/test_server_speculative_stop.py:1-12`()

---

## 2. Repository and Build Sanity

Before executing functional tests, the codebase must pass a strict compilation and build sanity gate. Incremental builds are forbidden following bundle fetches, commit rewrites, or remote tree resets due to potential `mtime` discrepancies.

- **Clean Working Tree**: Verify `git status --short` shows no unintended modifications [QA_BEFORE_RELEASES.md:43-44]().
- **Target Builds**:
  - Local default target: `make clean && make` [QA_BEFORE_RELEASES.md:49-50]().
  - CPU-only compile check: `make clean && make cpu` [QA_BEFORE_RELEASES.md:51-52]().
  - Hardware-specific release targets:
    - Metal: `make clean && make` [QA_BEFORE_RELEASES.md:58]().
    - DGX Spark: `make clean && make cuda-spark` [QA_BEFORE_RELEASES.md:59]().
    - CUDA Multi-GPU host: `make clean && make cuda-generic CUDA_HOME=/usr` (requires explicit permission for `192.168.60.250`) [QA_BEFORE_RELEASES.md:60-61]().
    - Strix Halo: `make clean && make strix-halo` [QA_BEFORE_RELEASES.md:62]().
- **Warning-Free Gate**: Treat all compiler warnings and NVCC `warning #` lines as build failures [QA_BEFORE_RELEASES.md:53-56]().
- **Whitespace & Help Checks**: Run `git diff --check` and confirm `./ds4 --help`, `./ds4-server --help`, and `./ds4-agent --help` render cleanly with readable section formatting [QA_BEFORE_RELEASES.md:63-67]().

Sources: `QA_BEFORE_RELEASES.md:41-67`()

---

## 3. Core Regression Suite and Test Harnesses

The functional test suite verifies tokenizers, KV cache state machines, tensor parallelism flags, and multi-GPU argument parsers.

- **Default Test Runner**: Execute `make test` [QA_BEFORE_RELEASES.md:70-71]().
- **CLI Argument Validation**: Run `tests/test_gpu_args_cli.sh` after modifying option parsing or multi-GPU placement to ensure invalid budget counts or device mismatches are caught by the shared GPU parser across all binaries [QA_BEFORE_RELEASES.md:72-78]().
- **Vector Checks**: Validate logits and local goldens after any tokenizer, template, KV, or kernel modification [QA_BEFORE_RELEASES.md:79-87]():
  ```bash
  DS4_TEST_MODEL=/path/to/0731.gguf \
  DS4_TEST_VECTOR_FILE=tests/test-vectors/flash-0731/official.vec \
  ./ds4_test --logprob-vectors
  ```
- **Server Tests**: Run `./ds4_test --server` [QA_BEFORE_RELEASES.md:88-90]().
- **Metal Command Memory**: Run `make test-metal-command-memory` to verify compute/copy/flush batches keep the CPU heap bounded and do not leak driver objects [QA_BEFORE_RELEASES.md:92-98]().

Sources: `QA_BEFORE_RELEASES.md:68-99`()

---

## 4. Critical Input and Server Regression Checks

Post-parser or server generation changes must clear specific security and stability validations:

1. **Malformed Requests**: Send malformed OpenAI, Responses, and Anthropic requests containing repeated string or array fields under ASan to confirm clean failure without disrupting subsequent valid requests [QA_BEFORE_RELEASES.md:106-108]().
2. **History Replay Validation**: Replay at least 4,096 assistant/tool-result pairs through validators to ensure linear-time execution [QA_BEFORE_RELEASES.md:109-111]().
3. **Distributed Snapshot Bounds**: Feed distributed workers snapshot headers with out-of-bound lengths to ensure immediate rejection prior to large allocations [QA_BEFORE_RELEASES.md:112-114]().
4. **Malformed GGUF/Safetensors**: Run malformed files through `gguf-tools/deepseek4-quantize` under ASan/UBSan [QA_BEFORE_RELEASES.md:115-117]().
5. **DSpark Temperature-Zero Verification**: Compare temperature-zero outputs against no-drafter runs for 400 and 800 tokens using checkpoint-matched DSpark drafters [QA_BEFORE_RELEASES.md:118-124]().
6. **Reasoning Leak Prevention**: Exercise unterminated and twice-closed reasoning blocks in streaming/non-streaming API requests to verify reasoning never leaks into answer content [QA_BEFORE_RELEASES.md:125-127]().

Sources: `QA_BEFORE_RELEASES.md:100-127`()

---

## 5. DSpark and Speculative Execution Validation

Specialized test harnesses validate speculative decoding contracts, EOS handling, speculative rewinds, and tensor parallel commit flags.

```mermaid
graph TD
    subcode["Code Entity Space"]
        ArgmaxFunc["ds4_session_eval_dspark_speculative_argmax"]
        RewindBegin["dspark_rewind_begin"]
        RewindKeep["dspark_rewind_keep"]
        SendVerify["ds4_tp_send_verify_flags"]
        MMQKernel["ds4_mmq_q8_0_moe_vec"]
        ServerPost["post"]
        ServerCheck["check"]
    end

    subsystem["Speculative & Quantization Logic"]
        EOSContractCheck["tests/test_dspark_eos_contract.py"] --> ArgmaxFunc
        EOSContractCheck --> SendVerify
        RewindCheck["tests/test_dspark_rewind.py"] --> RewindBegin
        RewindCheck --> RewindKeep
        MMQCheck["tests/test_mmvq.cu"] --> MMQKernel
        ServerSpeculativeStopTest["tests/test_server_speculative_stop.py"] --> ServerPost
        ServerSpeculativeStopTest --> ServerCheck
    end

    style subcode fill:none,stroke:#000,stroke-width:2px
    style subsystem fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Mapping test scripts to underlying C/CUDA verification and speculative execution functions.*
Sources: `tests/test_dspark_eos_contract.py:20-21`(), `tests/test_dspark_rewind.py:20-22`(), `tests/test_mmvq.cu:80-81`(), `tests/test_server_speculative_stop.py:28-31`(), `tests/test_server_speculative_stop.py:64-65`()

### DSpark Acceptance Fixture Script
The `tests/dspark_acceptance_fixture.sh` script executes the DSpark greedy host function against checked target-state mocks and live model runs [tests/dspark_acceptance_fixture.sh:1-18]():

- **Environment Flags**: Configures `DS4_BIN`, `MODEL`, `SUPPORT`, `TOKENS`, and sampling parameters (`TEMPERATURE`, `TOP_P`, `MIN_P`, `SEED`) [tests/dspark_acceptance_fixture.sh:4-18]().
- **Proposal Quality Guard**: Automatically ensures minimum accepted token thresholds and checks tail generation behaviors [tests/dspark_acceptance_fixture.sh:27-59]().

### Speculative Contract and Rewind Unit Tests
- **EOS Contract Test (`tests/test_dspark_eos_contract.py`)**: Validates `ds4_session_eval_dspark_speculative_argmax` and commit/frontier ownership under various tensor parallel flags [tests/test_dspark_eos_contract.py:1-41](). The `PRELUDE` section defines mock structures and functions to simulate the `ds4_session` and `ds4_engine` environment, including `ds4_tp_send_verify_flags` for TP communication [tests/test_dspark_eos_contract.py:43-153]().
- **Rewind Helpers (`tests/test_dspark_rewind.py`)**: Tests `dspark_rewind_begin`, `dspark_rewind_keep`, and `ds4_session_restore_speculative_prefix` against bounded host mocks [tests/test_dspark_rewind.py:1-24](). The `PRELUDE` sets up mock `ds4_session` and `ds4_engine` structures, along with `spec_frontier_restore` and `spec_frontier_commit_prefix` to simulate state restoration and prefix commitment [tests/test_dspark_rewind.py:44-156]().
- **MMQ Parity Test (`tests/test_mmvq.cu`)**: Exercises `ds4_mmq_q8_0_dense_vec` and `ds4_mmq_q8_0_moe_vec` against reference CPU loops across various batch shapes and expert configurations [tests/test_mmvq.cu:31-110](). This test uses CUDA-specific functions like `cudaMalloc` and `cudaMemcpyAsync` to verify GPU kernel correctness [tests/test_mmvq.cu:72-79]().
- **Server Speculative Stop Test (`tests/test_server_speculative_stop.py`)**: This Python script performs two-turn SSE retrieval/tool regression against a running server. It checks for correct handling of streaming events, including `[DONE]` signals, and ensures reasoning content does not leak into answer content [tests/test_server_speculative_stop.py:1-12](). The `post` function handles HTTP requests and parses SSE events, validating the structure and content of the server's responses [tests/test_server_speculative_stop.py:64-148]().

Sources: `tests/dspark_acceptance_fixture.sh:1-59`(), `tests/test_dspark_eos_contract.py:1-41`(), `tests/test_dspark_eos_contract.py:43-153`(), `tests/test_dspark_rewind.py:1-24`(), `tests/test_dspark_rewind.py:44-156`(), `tests/test_mmvq.cu:31-110`(), `tests/test_mmvq.cu:72-79`(), `tests/test_server_speculative_stop.py:1-12`(), `tests/test_server_speculative_stop.py:64-148`()

---

# Page: Offline Tooling

# Offline Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gguf-tools/README.md](gguf-tools/README.md)
- [gguf-tools/deepseek41_quantize.py](gguf-tools/deepseek41_quantize.py)
- [gguf-tools/deepseek41_validate_gguf.py](gguf-tools/deepseek41_validate_gguf.py)

</details>



The `ds4` repository provides a comprehensive suite of offline utilities designed to bridge the gap between raw model weights (Hugging Face `safetensors`) and a production-ready inference environment. These tools facilitate quantization, importance matrix (`imatrix`) generation, performance profiling, capability evaluation, and runtime behavior modification through activation steering.

While the core inference engine is optimized for high-performance execution, these offline tools prioritize model quality, mathematical validation, and hardware-specific benchmarking.

## 1. GGUF Quantization Tools (`gguf-tools/`)

The quantization pipeline converts high-precision weights into memory-efficient formats such as `Q8_0`, `Q4_K`, `Q2_K`, `IQ2_XXS`, and `MXFP4`. This process is critical for running the DeepSeek-V4 and subsequent model families on consumer and edge hardware.

### Quantization Pipeline
The primary tool, `deepseek4-quantize.c`, is a standalone C application that maps Hugging Face `safetensors` to GGUF structures [gguf-tools/README.md:8](). It handles safetensors index/header loading, FP8 E4M3 + E8M0 dequantization for dense tensors, packed FP4 + E8M0 dequantization for routed experts, and local quantization types [gguf-tools/README.md:9-11](). The `quants.c/h` library provides the underlying quantization implementations, defining block sizes and traits for various GGUF types [gguf-tools/README.md:9-11]().
*   **Imatrix Integration**: The quantizer uses activation statistics from a calibration corpus to weight quantization error [gguf-tools/README.md:117-138](). The calibration scripts generate realistic chat and tool-use prompts to ensure low-bit routed MoE experts are calibrated against representative workloads [gguf-tools/README.md:117-121]().
*   **Model-Specific Pipelines**: Includes scripts such as `glm53_quantize.py` for GLM 5.3 manifests, `deepseek41_quantize.py` for DeepSeek V4.1 Flash [gguf-tools/deepseek41_quantize.py:1-7](), and specific packer scripts for Qwen4 n-grams and shards like `qwen4_iq2.py` for mixed IQ2_XXS/MXFP4 weights and `qwen4_native_ngrams.py` for appending BF16 n-gram shards [gguf-tools/README.md:18-20, 86-92]().
*   **Expert Splicing**: Utilities like mixed-expert layer splicers allow for creating mixed-precision GGUFs by combining layers from different quantization runs.

For details, see [GGUF Quantization Tools (gguf-tools/)](#6.1).

**Sources:** [gguf-tools/README.md:8-11, 18-20, 86-92, 117-138](), [gguf-tools/deepseek41_quantize.py:1-7]()

---

## 2. Quality Testing and Scoring

To ensure quantization does not degrade model intelligence, the `gguf-tools/quality-testing/` suite calculates the Negative Log-Likelihood (NLL) and top-logprob agreement of local GGUF files against hosted reference manifests.

### Evaluation Workflow
*   **Data Collection**: `collect_official.py` fetches deterministic continuations from reference APIs or open endpoints. Curated fixture sets compare local GGUF variants [gguf-tools/README.md:14-15]().
*   **Scoring & Validation**: The `score_official.c` utility computes metrics including target-token logprobs and matches against reference API outputs. Scripts like `compare_scores`, `validate_scores`, and `compare_frontier_logits` track regression across model checkpoints.

For details, see [Quality Testing and Scoring](#6.2).

**Sources:** [gguf-tools/README.md:14-15]()

---

## 3. Speed Benchmarking (`ds4-bench` / `speed-bench/`)

The `ds4-bench` binary and accompanying scripts provide a standardized methodology for measuring inference performance across varying context lengths and concurrent workloads.

### Methodology: Frontier Sweep
Instead of single-point measurements, benchmarking utilities perform a "frontier sweep" to observe performance degradation as the KV cache grows:
*   **Parameters**: Uses flags like `--ctx-start`, `--ctx-max`, `--step-incr`, and `--gen-tokens` to define sweep boundaries.
*   **Metrics**: Measures prefill and generation throughput (TPS) using standard benchmark corpora (e.g., `promessi_sposi.txt`).
*   **Visualization**: Results are output in CSV format and can be converted into SVG graphs via `plot_speed.py`.
*   **Concurrency & Special Benches**: Measures multi-session behavior through `session_concurrency_bench.c` and `serve_concurrency_bench.py`, alongside Metal decode-schedule and prefill-variant A/B harnesses.

For details, see [Speed Benchmarking (ds4-bench / speed-bench/)](#6.3).

**Sources:** No new information.

---

## 4. Capability Evaluation (`ds4-eval`)

`ds4-eval` is a specialized binary for testing model reasoning capabilities using embedded subsets of academic benchmarks.

### Embedded Datasets and Logic
The utility includes curated questions from benchmarks such as GPQA Diamond, SuperGPQA, AIME 2025, COMPSEC, and custom hard suites within `ds4_eval_cases.c`.

The tool features a two-pane ANSI TUI with a Think Mode budget controller to enforce token limits during evaluation. It implements model grading logic to parse answers, handle context auto-sizing, and log performance results while adhering to licensing specified in `EVAL_DATA.md`.

For details, see [Capability Evaluation (ds4-eval)](#6.4).

**Sources:** No new information.

---

## 5. Directional Steering (`dir-steering/`)

Directional steering is a runtime activation-editing subsystem that allows users to modify model behavior (such as succinctness vs. verbosity) without fine-tuning.

### Steering Mechanism
The tool applies a low-rank edit to activations at specific model layers using a pre-calculated direction vector:
```text
y = y - scale * direction[layer] * dot(direction[layer], y)
```
Positive scales suppress the represented direction, while negative scales amplify it.

### Workflow
1.  **Extraction**: `build_direction.py` compares paired prompt files (`good-file` vs `bad-file`) to extract per-layer normalized `f32` vectors.
2.  **Inference**: The `--dir-steering-file`, `--dir-steering-ffn`, and `--dir-steering-attn` flags in the `ds4` CLI apply the steering during runtime.
3.  **Evaluation**: `run_sweep.py` evaluates different scaling strengths across a fixed prompt set.

For details, see [Directional Steering (dir-steering/)](#6.5).

**Sources:** No new information.

---

## Tooling System Map

The following diagram illustrates how offline tools interact with model weights and the runtime engine.

### Tooling Workflow Diagram
```mermaid
graph TD
    subgraph "External Resources"
        HF[""HF safetensors""]
        API[""Reference API / OpenRouter""]
        CORPUS[""Benchmark Corpus""]
    end

    subgraph "Offline Tooling"
        QTOOL_C[""deepseek4-quantize.c""]
        QTOOL_PY_DS41[""deepseek41_quantize.py""]
        QTOOL_PY_QWEN[""qwen4_iq2.py / qwen4_native_ngrams.py""]
        SFIX[""score_official.c""]
        DBENCH[""ds4-bench""]
        DEVAL[""ds4-eval""]
        STEER_BUILD[""build_direction.py""]
    end

    subgraph "Runtime Engine"
        DS4_CLI[""ds4 CLI""]
        GGUF[""Model GGUF File""]
    end

    HF --> QTOOL_C
    HF --> QTOOL_PY_DS41
    HF --> QTOOL_PY_QWEN
    QTOOL_C -- "Quantized GGUF" --> GGUF
    QTOOL_PY_DS41 -- "Quantized GGUF" --> GGUF
    QTOOL_PY_QWEN -- "Quantized GGUF" --> GGUF
    API -- "Reference Data" --> SFIX
    GGUF --> SFIX
    GGUF --> DBENCH
    CORPUS -- "Input" --> DBENCH
    GGUF --> DEVAL
    GGUF --> DS4_CLI
    STEER_BUILD -- "direction.f32" --> DS4_CLI
```
**Sources:** [gguf-tools/README.md:8, 18-20, 86-92](), [gguf-tools/deepseek41_quantize.py:1-7]()

### Data Flow: Evaluation and Scoring
This diagram tracks how raw data is transformed into quality metrics using offline scoring entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PROMPT_NL[""Prompt Sets""]
        TARGET_NL[""Reference Continuations""]
    end

    subgraph "Code Entity Space"
        COLLECT[""collect_official.py""]
        SCORE[""score_official.c""]
        MANIFEST[""manifest.tsv""]
        GGUF_FILE[""ds4flash.gguf""]
    end

    PROMPT_NL --> COLLECT
    TARGET_NL --> COLLECT
    COLLECT -- "Generates" --> MANIFEST
    MANIFEST --> SCORE
    GGUF_FILE --> SCORE
    SCORE -- "NLL / Top-Logprob" --> METRICS[""Quality Metrics""]
```
**Sources:** [gguf-tools/README.md:14-15]()

---

# Page: GGUF Quantization Tools (gguf-tools/)

# GGUF Quantization Tools (gguf-tools/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuda/mmq/ds4_repack.cu](cuda/mmq/ds4_repack.cu)
- [gguf-tools/README.md](gguf-tools/README.md)
- [gguf-tools/deepseek4-quantize.c](gguf-tools/deepseek4-quantize.c)
- [gguf-tools/deepseek41_dspark.py](gguf-tools/deepseek41_dspark.py)
- [gguf-tools/deepseek41_quantize.py](gguf-tools/deepseek41_quantize.py)
- [gguf-tools/deepseek41_validate_gguf.py](gguf-tools/deepseek41_validate_gguf.py)
- [gguf-tools/glm53_manifest.py](gguf-tools/glm53_manifest.py)
- [gguf-tools/glm53_quantize.py](gguf-tools/glm53_quantize.py)
- [gguf-tools/quants.c](gguf-tools/quants.c)
- [gguf-tools/qwen4_exp_convert.py](gguf-tools/qwen4_exp_convert.py)
- [gguf-tools/qwen4_native_ngrams.py](gguf-tools/qwen4_native_ngrams.py)
- [gguf-tools/qwen4_pack_to_qwen4exp.py](gguf-tools/qwen4_pack_to_qwen4exp.py)
- [gguf-tools/tests/test_glm53_quantize.py](gguf-tools/tests/test_glm53_quantize.py)
- [gguf-tools/tests/test_qwen4_native_ngrams.py](gguf-tools/tests/test_qwen4_native_ngrams.py)
- [tests/test_cuda_dspark_tp_split.c](tests/test_cuda_dspark_tp_split.c)
- [tests/test_cuda_q8_0_gemv.cu](tests/test_cuda_q8_0_gemv.cu)
- [tests/test_deepseek41_dspark_conversion.py](tests/test_deepseek41_dspark_conversion.py)

</details>



The `gguf-tools/` directory contains the offline tooling pipeline for converting Hugging Face safetensors into optimized GGUF files across supported model architectures (DeepSeek V4 Flash/PRO, DeepSeek V4.1 DSpark, GLM 5.3, and Qwen4). The pipeline includes architecture-specific quantizer executables, the `quants.c/h` library (supporting Q8_0, Q4_K, Q2_K, IQ2_XXS, and MXFP4 formats), imatrix calibration datasets, model manifest processors, shard merge scripts, the mixed-expert layer splicer, and the offline quality-testing framework.

---

## 1. Quantization Pipeline Architecture

The offline pipeline transforms heterogeneous model distribution formats (Safetensors shards, FP8 E4M3/E8M0 weights, packed FP4 blocks) into standardized, memory-mapped GGUF files optimized for the DwarfStar runtime engines.

### Data Flow Across Model Families

1.  **Safetensors Parsing & Validation**
    Utilities parse JSON index files and shard headers to map weight names, shapes, and data types, verifying scale tensors and boundary alignment [gguf-tools/deepseek4-quantize.c:215-223](), [gguf-tools/glm53_quantize.py:190-225]().

2.  **Dequantization & Intermediate Representation**
    Dense FP8 weights and packed routed FP4 expert tensors are unpacked or dequantized into `float32` or intermediate representations for mathematical transforms or re-quantization [gguf-tools/deepseek4-quantize.c:8-10](), [gguf-tools/deepseek41_dspark.py:38-75]().

3.  **Quantization & Layout Conversion**
    The `quants.c` library or Python quantizer scripts apply target compression schemes (Q8_0, Q4_K, Q2_K, IQ2_XXS, MXFP4) using importance matrices (`imatrix.dat`) or heuristic weight-energy fallback [gguf-tools/deepseek4-quantize.c:11-20](), [gguf-tools/glm53_quantize.py:33-68]().

4.  **Assembly & Metadata Binding**
    Final tensors are serialized into GGUF containers with proper alignment (`DS4_GGUF_DEFAULT_ALIGNMENT` or family-specific alignments like 16384 for DSpark) along with model configuration metadata [gguf-tools/deepseek4-quantize.c:54](), [gguf-tools/deepseek41_dspark.py:27]().

### Quantization Pipeline Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        HF_Safetensors["HuggingFace Safetensors Shards"]
        ImatrixFile["Importance Matrix (imatrix.dat)"]
        OutputGGUF["Optimized GGUF Container"]
    end

    subgraph "Code Entity Space"
        QuantizeExe["deepseek4-quantize.c"]
        GLMQuant["glm53_quantize.py"]
        DSparkConv["deepseek41_dspark.py"]
        QuantsLib["quants.c / quants.h"]
        Splicer["splice_mixed_expert_layers_gguf.py"]
    end

    HF_Safetensors -->|parse & validate| QuantizeExe
    HF_Safetensors -->|manifest check| GLMQuant
    HF_Safetensors -->|lossless extract| DSparkConv
    ImatrixFile -->|weight scoring| QuantizeExe
    QuantizeExe -->|calls| QuantsLib
    GLMQuant -->|calls| QuantsLib
    QuantsLib --> OutputGGUF
    DSparkConv --> OutputGGUF
    OutputGGUF -->|blend layers| Splicer
```

Sources: [gguf-tools/deepseek4-quantize.c:1-230](), [gguf-tools/glm53_quantize.py:1-70](), [gguf-tools/deepseek41_dspark.py:30-76]()

---

## 2. The Quantization Library (quants.c/h) and Formats

The core compression routines reside in `quants.c` and `quants.h`, providing block-wise quantization encoders and decoders for dense and routed Mixture-of-Experts (MoE) tensors.

| Quant Type | Block Size | Block Byte Size | Requires Imatrix | Primary Usage |
|:-----------|:-----------|:----------------|:-----------------|:--------------|
| Q8_0       | 32         | 34              | No               | Dense attention, output projections, embeddings |
| Q4_K       | 256        | 144             | No               | Routed MoE expert weights (4-bit K-quant) |
| Q2_K       | 256        | 84              | No               | Routed MoE expert weights (2-bit K-quant) |
| IQ2_XXS    | 256        | 66              | Yes              | Ultra-low-bit routed MoE weights with importance weights |
| MXFP4      | 32         | 17              | No               | Native micro-scaling FP4 (E2M1 + E8M0 scale) for V4.1 DSpark |

### Key Functions and Mechanics

-   `ds4q_quantize_chunk()` — Main thread-pool dispatcher for parallel block quantization across tensor rows [gguf-tools/quants.h:66-68]().
-   `ds4q_make_qkx2_quants()` — Computes optimal scales and zero-points minimizing squared error over K-quant blocks [gguf-tools/quants.c:119-173]().
-   **Importance Weighting**: For `IQ2_XXS`, column importance scores from `imatrix.dat` scale quantization thresholds to preserve precision on frequently activated weight columns [gguf-tools/deepseek4-quantize.c:17-20]().

Sources: [gguf-tools/quants.c:1-200](), [gguf-tools/quants.h:1-75]()

---

## 3. Imatrix Calibration Dataset and Collection Pipeline

Low-bit MoE quantization (specifically `IQ2_XXS`) requires activation frequency statistics across input columns.

### Calibration Dataset Corpus

The calibration dataset (`gguf-tools/imatrix/dataset/prompts.jsonl`) provides a curated, deterministic prompt suite modeling real-world agent interactions, multi-turn reasoning, programming tasks, and multilingual factual queries across `think` and `nothink` operational modes [gguf-tools/imatrix/dataset/manifest.json:1-39]().

### Collection Workflow

1.  **Dataset Rendering**: `build_ds4_imatrix_dataset.py` formats conversation templates, system prompts, and DSML tool-calling syntax into exact runtime input strings [gguf-tools/imatrix/dataset/build_ds4_imatrix_dataset.py:1-162]().
2.  **Runtime Collection**: Running `ds4` with `--imatrix-dataset` and `--imatrix-out` passes calibration tokens through the GPU prefill pipeline, accumulating column-wise activation energy into a llama.cpp-compatible `.dat` binary file [gguf-tools/README.md:36-42]().
3.  **Fallback Heuristic**: When an external imatrix is omitted during quantization, `deepseek4-quantize.c` computes a synthetic weight-energy heuristic (`sum(row[col]^2)`) [gguf-tools/deepseek4-quantize.c:17-20]().

Sources: [gguf-tools/README.md:27-58](), [gguf-tools/imatrix/dataset/manifest.json:1-39](), [gguf-tools/imatrix/dataset/build_ds4_imatrix_dataset.py:1-162]()

---

## 4. Model-Specific Converters and Manifest Pipelines

Beyond the primary DeepSeek V4 converter, specialized offline scripts handle model-family-specific packaging and lossless extraction.

### GLM 5.3 Quantizer (`glm53_quantize.py`)
-   **Manifest Validation**: Uses `glm53_manifest.py` to inspect safetensors indices, verify FP8 E4M3 scale bounds (`_scale_inv`), and check tensor integrity [gguf-tools/glm53_quantize.py:20-21]().
-   **Quantization Dispatch**: Maps transformer layers, KDA (Kernelized Dense Attention) parameters, and FFN sub-layers to appropriate Q-types (`Q8_0`, `Q4_K`, `Q2_K`, `IQ2_XXS`) based on CLI artifact profiles (`q2`, `q4`) [gguf-tools/glm53_quantize.py:95-108]().

### DeepSeek V4.1 DSpark Extractor (`deepseek41_dspark.py`)
-   **Lossless Extraction**: Extracts next-token prediction (`mtp.*`) and speculative support layers from V4.1 checkpoints without further weight quantization [gguf-tools/deepseek41_dspark.py:2-7]().
-   **Native MXFP4 Repacking**: Validates native 32x32 FP8 blocks, verifies `F8_E8M0` scales, and repacks 4-bit nibbles into GGUF-compatible MXFP4 block byte structures (`1` scale byte + `16` packed code bytes) [gguf-tools/deepseek41_dspark.py:53-75]().
-   **Atomic Resume**: Implements session state saving and atomic file operations for robust handling of interrupted large-model extractions [gguf-tools/glm53_quantize.py:22-25]().

### Qwen4 Pack, Convert, and N-Gram Scripts
-   `qwen4_pack_to_qwen4exp.py`: Packages native Qwen4 experimental checkpoints into standard GGUF layouts.
-   `qwen4_exp_convert.py`: Performs weight transformations and type conversions for Qwen4 attention and sparse layers.
-   `qwen4_native_ngrams.py`: Extracts and serializes native n-gram acceleration structures used by Qwen4 Flash Next inference paths [gguf-tools/README.md:86-105]().

Sources: [gguf-tools/glm53_quantize.py:1-110](), [gguf-tools/deepseek41_dspark.py:1-76](), [gguf-tools/tests/test_glm53_quantize.py:1-50](), [gguf-tools/README.md:86-105]()

---

## 5. Shard Merging and Mixed-Expert Layer Splicer

To balance memory footprint and inference quality, GGUF files can be composed or spliced at the layer level.

### Mixed-Expert Layer Splicer (`splice_mixed_expert_layers_gguf.py`)
-   **Non-Destructive Splicing**: Reads two source GGUF files and selectively copies raw tensor byte arrays for specified routed MoE layer ranges from one file into another by modifying the GGUF tensor directory header metadata [gguf-tools/mixed/splice_mixed_expert_layers_gguf.py:1-50]().
-   **Recipe Applications**: Implements hybrid configurations such as the DeepSeek V4 Flash `ds4f-q2-q4` recipe, which upgrades the final 6 routed expert layers from `Q2_K` to `Q4_K` to resolve perplexity degradation without full re-quantization [gguf-tools/mixed/README.md:1-20]().
-   **Shard Merging**: Companion scripts handle multi-shard safetensors consolidation prior to quantization.

Sources: [gguf-tools/mixed/README.md:1-25](), [gguf-tools/mixed/splice_mixed_expert_layers_gguf.py:1-60]()

---

## 6. Quality Testing Suite (`quality-testing/`)

The offline validation pipeline verifies quantized GGUF fidelity by computing token-wise log-likelihoods against hosted reference API outputs.

### Scoring Methodology
Token-wise **Negative Log Likelihood (NLL)** is measured on curated official continuations, eliminating sampling variance to establish a strict accuracy baseline [gguf-tools/quality-testing/README.md:6-9]().

### Core Components
-   **`collect_official.py`**: Queries hosted model endpoints (DeepSeek V4, GLM 5.3 via OpenRouter) to build prompt-response test vector manifests [gguf-tools/quality-testing/README.md:30-80]().
-   **`score_official.c`**: Links directly against the `ds4` inference engine (`ds4_engine`, `ds4_session`) across Metal, CUDA, or CPU backends to evaluate GGUF files and output detailed logprob dumps [gguf-tools/quality-testing/score_official.c:1-110](), [gguf-tools/Makefile:51-62]().
-   **`compare_scores.py`**: Analyzes paired TSV score outputs, computing average NLL delta, top-1 agreement rate, and longest common prefix statistics [gguf-tools/quality-testing/README.md:156-179]().

### Quality Testing Pipeline

```mermaid
graph LR
    subgraph "Prompt Collection"
        Collect["collect_official.py"]
        Manifest["manifest.tsv & API References"]
    end

    subgraph "Engine Evaluation"
        ScoreProg["score_official.c"]
        Engine["ds4_engine"]
        Session["ds4_session"]
    end

    subgraph "Statistical Analysis"
        Compare["compare_scores.py"]
        DiffReport["NLL & Top-1 Match Delta"]
    end

    Collect --> Manifest
    Manifest --> ScoreProg
    ScoreProg -- loads GGUF & evaluates --> Engine
    Engine --> Session
    Session -- token logprobs --> ScoreProg
    ScoreProg --> Compare
    Compare --> DiffReport
```

Sources: [gguf-tools/quality-testing/README.md:1-179](), [gguf-tools/quality-testing/score_official.c:1-110](), [gguf-tools/Makefile:45-69]()

---

## Summary Table of Path and Roles

| System Name | Code Entity / File | Primary Purpose |
|:------------|:-------------------|:---------------------------------------------------|
| DeepSeek V4 Quantizer | `gguf-tools/deepseek4-quantize.c` | Safetensors to GGUF conversion with Q8_0, Q4_K, Q2_K, IQ2_XXS |
| Quantization Library | `gguf-tools/quants.c` / `quants.h` | Core block-quantization encoders and scaling routines |
| GLM 5.3 Quantizer | `gguf-tools/glm53_quantize.py` | GLM 5.3 GGUF builder with manifest verification |
| DSpark Extractor | `gguf-tools/deepseek41_dspark.py` | Lossless extraction and MXFP4 repacking for V4.1 MTP layers |
| Qwen4 Pack/N-Gram | `gguf-tools/qwen4_native_ngrams.py` | Qwen4 native n-gram packaging and weight conversion |
| Layer Splicer | `gguf-tools/mixed/splice_mixed_expert_layers_gguf.py` | Hybrid GGUF generation via cross-layer expert splicing |
| Imatrix Dataset Builder | `gguf-tools/imatrix/dataset/build_ds4_imatrix_dataset.py` | Generates prompt corpora for calibration |
| Quality Scorer | `gguf-tools/quality-testing/score_official.c` | Evaluates GGUF log-likelihoods against reference APIs |
| Score Comparator | `gguf-tools/quality-testing/compare_scores.py` | Computes NLL diff and top-1 agreement metrics |

Sources: [gguf-tools/deepseek4-quantize.c:1-25](), [gguf-tools/quants.c:1-50](), [gguf-tools/glm53_quantize.py:1-40](), [gguf-tools/deepseek41_dspark.py:1-35](), [gguf-tools/mixed/splice_mixed_expert_layers_gguf.py:1-30](), [gguf-tools/quality-testing/score_official.c:1-50]()

---

# Page: Quality Testing and Scoring

# Quality Testing and Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4_deepseek41_dspark.h](ds4_deepseek41_dspark.h)
- [gguf-tools/quality-testing/README.md](gguf-tools/quality-testing/README.md)
- [gguf-tools/quality-testing/compare_frontier_logits.py](gguf-tools/quality-testing/compare_frontier_logits.py)
- [gguf-tools/quality-testing/score_official.c](gguf-tools/quality-testing/score_official.c)
- [gguf-tools/quality-testing/tests/test_compare_frontier_logits.py](gguf-tools/quality-testing/tests/test_compare_frontier_logits.py)
- [gguf-tools/quality-testing/tests/test_validate_scores.py](gguf-tools/quality-testing/tests/test_validate_scores.py)
- [gguf-tools/quality-testing/validate_scores.py](gguf-tools/quality-testing/validate_scores.py)
- [tests/deepseek41_dspark_reference.py](tests/deepseek41_dspark_reference.py)
- [tests/test_deepseek41_dspark.c](tests/test_deepseek41_dspark.c)
- [tests/test_quality_api.c](tests/test_quality_api.c)

</details>



## Purpose and Scope
This page documents the offline quality testing, scoring, and verification subsystem located under `gguf-tools/quality-testing/`. The subsystem evaluates local GGUF model quantizations and runtime changes against hosted reference manifests. Rather than relying on subjective single-turn generations, it measures target-token negative log likelihood (NLL), top-logprob agreement, and token alignment against official continuation datasets. It covers official collection scripts, the C scoring engine (`score_official.c`), score validation and comparison utilities, and frontier logit bitwise validation.

---

## 1. Tracked Fixture Sets and Reference Datasets
Curated fixtures are tracked directly in the repository to allow release validation without external API dependencies. Each fixture directory contains a `manifest.tsv`, prompt texts, continuation texts, and provider response payloads.

- `data/glm52-openrouter-100`: 100 GLM 5.2 continuations collected via OpenRouter (`z-ai/glm-5.2`) with `top_logprobs=20`. [gguf-tools/quality-testing/README.md:16-17]()
- `data/glm53-flash-openrouter-zai-fp8-100`: 100 GLM 5.3 Flash continuations from OpenRouter's Z.AI FP8 endpoint (deterministic continuation fixtures without logprobs). [gguf-tools/quality-testing/README.md:18-20]()
- `data/glm53-flash-openrouter-zai-fp8-long`: 8 code-context continuations with 3K–7K token prompts. [gguf-tools/quality-testing/README.md:21-23]()
- `data/flash`: 100 DeepSeek V4 Flash 0731 continuations collected from the official DeepSeek API with `top_logprobs=20`. [gguf-tools/quality-testing/README.md:24-25]()
- `data/pro`: 100 DeepSeek V4 PRO preview continuations with `top_logprobs=20`. [gguf-tools/quality-testing/README.md:26-27]()
- `data/pro-0813`: 100 DeepSeek V4 PRO 0813 continuations collected from the official DeepSeek API with `top_logprobs=20`. [gguf-tools/quality-testing/README.md:28-29]()
- `data/qwen38-flash-alibaba-100`: 100 non-thinking Qwen3.8 Flash continuations from Alibaba through OpenRouter with top-five logprobs. [gguf-tools/quality-testing/README.md:30-31]()
- `data/qwen38-flash-alibaba-long`: 12 archive/code continuations from the same endpoint, with prompts from 2K to 24K tokens. [gguf-tools/quality-testing/README.md:32-33]()
- `deepseek-v4.1-flash-20260919-router`: 112 fresh official V4.1 Flash continuations with top-20 logprobs for paired numerical comparisons. [gguf-tools/quality-testing/README.md:34-37]()

Hosted APIs return output-token logprobs and top-logprob alternatives rather than full vocabulary logits. The scorer verifies each provider token's bytes against local token boundaries. Alternatives containing Unicode replacement characters are excluded to prevent corruption from provider-side loss. [gguf-tools/quality-testing/README.md:43-51]()

Sources:
- `gguf-tools/quality-testing/README.md` [gguf-tools/quality-testing/README.md:1-51]()

---

## 2. Official Continuation Collection (`collect_official.py`)
Hosted-model responses are gathered using `collect_official.py`, which iterates over a prompt file (`prompts.jsonl`), queries chat completion endpoints, and persists cases into structured directories.

### Key Collection Flags and Semantics
- `--model`: Target model identifier string passed to the provider API [gguf-tools/quality-testing/README.md:61-61]().
- `--endpoint`: HTTP URL for the chat completions API [gguf-tools/quality-testing/README.md:62-62]().
- `--top-logprobs`: Number of top alternative tokens requested alongside log probabilities [gguf-tools/quality-testing/README.md:67-67]().
- `--system`: Explicit system message control. Passing `--system ''` explicitly injects an empty system prompt rather than omitting it, matching model families like Qwen that alter tokenization when no system message is present [gguf-tools/quality-testing/README.md:135-158]().
- `--rendered-prompt`: Skips adding default system prompts if the local chat template is already fully rendered [gguf-tools/quality-testing/README.md:139-140]().

The collection script generates:
1. `data/<model>/prompts/case_*.txt` [gguf-tools/quality-testing/README.md:126-126]()
2. `data/<model>/continuations/case_*.txt` [gguf-tools/quality-testing/README.md:127-127]()
3. `data/<model>/responses/case_*.json` [gguf-tools/quality-testing/README.md:128-128]()
4. `data/<model>/manifest.tsv` [gguf-tools/quality-testing/README.md:129-129]()

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["API and Prompt Space"]
        A["prompts.jsonl"] -->|"collect_official.py"| B["Hosted Chat API Endpoint"]
    end
    subgraph CodeEntitySpace ["Structured Manifest Storage"]
        B -->|"--out DIR"| C["manifest.tsv"]
        B -->|"--out DIR"| D["responses/case_*.json"]
        B -->|"--out DIR"| E["continuations/case_*.txt"]
    end

    classDef default stroke:#000,fill:none;
```
Sources:
- `gguf-tools/quality-testing/README.md` [gguf-tools/quality-testing/README.md:52-165]()
- `gguf-tools/quality-testing/collect_official.py`

---

## 3. The Local Scoring Engine (`score_official.c`)
The `score_official` binary evaluates a local GGUF model against an official manifest TSV file. It computes prompt tokenization, synchronization, and target negative log likelihood.

### Implementation Mechanics
- **Model and Session Setup**: Opens an engine via `ds4_engine_open` and creates sessions to score official continuations [gguf-tools/quality-testing/score_official.c:1-114]().
- **Continued Prefill (`sync_prompt`)**: Exercises cached-prefix inference against identical official continuations by splitting the prompt into a prefix and suffix, syncing the prefix first, and then completing the prompt sync [gguf-tools/quality-testing/score_official.c:80-94]().
- **Companion Batching (`eval_with_companions`)**: Evaluates official continuations among unrelated, independently advancing sessions using `ds4_sessions_eval_batch` while rotating row orders to catch scratch state ownership defects [gguf-tools/quality-testing/score_official.c:98-113]().
- **Metric Collection**: Computes target token NLL, average NLL, top-1 match rates, top-N recall against provider top-logprobs, mean absolute error (MAE) of logprobs, and token pair agreement [gguf-tools/quality-testing/score_official.c:138-177]().

```mermaid
graph TD
    subgraph CodeEntitySpace ["C Scoring Engine Execution"]
        F["score_official.c main"] -->|"ds4_engine_open"| G["ds4_engine"]
        G -->|"ds4_session_create"| H["ds4_session"]
        H -->|"sync_prompt"| I["ds4_session_sync"]
        I -->|"eval_with_companions"| J["ds4_sessions_eval_batch"]
        J -->|"Metrics calculation"| K["Output TSV Metrics"]
    end

    classDef default stroke:#000,fill:none;
```
Sources:
- `gguf-tools/quality-testing/score_official.c` [gguf-tools/quality-testing/score_official.c:1-177]()
- `gguf-tools/quality-testing/README.md` [gguf-tools/quality-testing/README.md:1-10]()
- `tests/test_quality_api.c` [tests/test_quality_api.c:130-136]()

---

## 4. Score Validation and Comparison (`validate_scores.py`)
Before reporting quality differences between model quants, `validate_scores.py` validates complete score TSV pairs against strict schema rules.

### Validation Rules
- **Formatting and Types**: Rejects non-finite numbers, scientific notation, empty fields, bare carriage returns, and incorrect decimal places [gguf-tools/quality-testing/validate_scores.py:54-97]().
- **Denominators and Counts**: Enforces that all denominator counts are strictly positive and that `api_ref_tokens` and `api_target_tokens` equal `target_tokens` [gguf-tools/quality-testing/validate_scores.py:100-107]().
- **Ratio Consistency**: Validates that proportions (such as `api_top_coverage`, `api_top1_rate`, `api_topn_recall`, and `api_pair_rate`) fall within $[0, 1]$ and remain consistent with their integer numerator and denominator counts under source print precision [gguf-tools/quality-testing/validate_scores.py:119-124]().

```mermaid
graph TD
    subgraph CodeEntitySpace ["Validation Script Layer"]
        L["validate_scores.py"] -->|"read_lines"| M["Manifest & TSV Parsing"]
        M -->|"parse_number"| N["Decimal Precision Check"]
        N -->|"validate_row"| O["Denominator & Ratio Consistency"]
        O -->|"compare"| P["Candidate vs Baseline Delta Report"]
    end

    classDef default stroke:#000,fill:none;
```
Sources:
- `gguf-tools/quality-testing/validate_scores.py` [gguf-tools/quality-testing/validate_scores.py:1-132]()
- `tests/test_validate_scores.py` [tests/test_validate_scores.py:1-75]()

---

## 5. Frontier Logit Verification (`compare_frontier_logits.py`)
`compare_frontier_logits.py` validates complete `ds4-bench` frontier logit JSON dumps to ensure absolute numerical stability across backends.

### Key Verification Checks
- **JSON Structure**: Requires exact field match (`source`, `model`, `backend`, `quality`, `quant_bits`, `prompt_tokens`, `frontier_tokens`, `prefill_tokens`, `ctx`, `vocab`, `argmax_id`, `argmax_logit`, `logits`) [gguf-tools/quality-testing/compare_frontier_logits.py:16-18]().
- **Binary32 Float Representation**: Parses each logit as a string, converts via `struct.pack('<f', ...)` and `struct.unpack('<f', ...)`, and requires exact compliance with the C writer's canonical `%.9g` float32 representation without overflow or non-finite values [gguf-tools/quality-testing/compare_frontier_logits.py:52-69]().
- **Argmax Consistency**: Validates that `argmax_logit` matches the float32 bits of `logits[argmax_id]` and that `argmax_id` is the first maximum of the full logit vector [gguf-tools/quality-testing/compare_frontier_logits.py:128-134]().

```mermaid
graph TD
    subgraph CodeEntitySpace ["Frontier Logit Gate"]
        Q["compare_frontier_logits.py"] -->|"validate_dump"| R["json.loads with unique_object"]
        R -->|"binary32"| S["struct.pack / unpack f32"]
        S -->|"Format check"| T["Canonical %.9g String Identity"]
        T -->|"Argmax check"| U["Exact Float32 Bitwise Verification"]
    end

    classDef default stroke:#000,fill:none;
```
Sources:
- `gguf-tools/quality-testing/compare_frontier_logits.py` [gguf-tools/quality-testing/compare_frontier_logits.py:1-139]()
- `tests/test_compare_frontier_logits.py` [tests/test_compare_frontier_logits.py:1-68]()

---

# Page: Speed Benchmarking (ds4-bench / speed-bench/)

# Speed Benchmarking (ds4-bench / speed-bench/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4_bench.c](ds4_bench.c)
- [ds4_help.c](ds4_help.c)
- [speed-bench/.gitignore](speed-bench/.gitignore)
- [speed-bench/README.md](speed-bench/README.md)
- [speed-bench/concurrency_sweep.sh](speed-bench/concurrency_sweep.sh)
- [speed-bench/gb10.csv](speed-bench/gb10.csv)
- [speed-bench/m5_max.csv](speed-bench/m5_max.csv)
- [speed-bench/m5_max_ts.svg](speed-bench/m5_max_ts.svg)
- [speed-bench/metal_decode_schedule_bench.c](speed-bench/metal_decode_schedule_bench.c)
- [speed-bench/serve_concurrency_bench.py](speed-bench/serve_concurrency_bench.py)
- [speed-bench/session_concurrency_bench.c](speed-bench/session_concurrency_bench.c)
- [tests/bench_mxfp4_rocm.c](tests/bench_mxfp4_rocm.c)
- [tests/test_gpu_args_cli.sh](tests/test_gpu_args_cli.sh)
- [tests/test_serve_concurrency_bench.py](tests/test_serve_concurrency_bench.py)

</details>



This page documents the speed benchmarking infrastructure in `ds4`, covering the `ds4-bench` binary [ds4_bench.c:7-15](), the auxiliary scripts and datasets in `speed-bench/`, the engine-level concurrency harness (`session_concurrency_bench.c`), the serving throughput tool (`serve_concurrency_bench.py`), and the Metal kernel schedule/variant microbenchmarks [speed-bench/README.md:1-141]().

---

## 1. Frontier-Sweep Methodology and `ds4_bench.c`

`ds4-bench` measures incremental prefill and greedy generation throughput across a sequence of context frontiers [ds4_bench.c:7-15](). Rather than replaying the entire prompt at every step, it leverages the engine session state to extend context incrementally.

### Frontier Sweep Execution Flow

```mermaid
flowchart TD
    Start["Start ds4-bench"] --> Load["ds4_model_load()"]
    Load --> InitSession["ds4_session_create()"]
    InitSession --> Tokenize["read_file() & ds4_tokenize()"]
    Tokenize --> Loop{"For each frontier"}
    
    Loop -->|Extend context| Sync["ds4_session_sync()"]
    Sync --> Snap["ds4_session_snapshot()"]
    Snap --> Gen["ds4_generate()"]
    Gen --> Restore["ds4_session_restore()"]
    Restore --> Check{"More frontiers?"}
    Check -->|Yes| Loop
    Check -->|No| Exit["Output CSV / Exit"]

    subgraph "Code Entity Space"
        Load
        InitSession
        Tokenize
        Sync["ds4_session_sync()"]
        Snap["ds4_session_snapshot()"]
        Gen["ds4_generate()"]
        Restore["ds4_session_restore()"]
    end
```
*Sources: [ds4_bench.c:7-15](), [ds4_bench.c:215-216]()*

### Configurable Parameters

The `bench_config` structure defines parameters controlling the frontier sweep [ds4_bench.c:37-76]():
- `--ctx-start`: Starting context size in tokens [ds4_bench.c:49]()
- `--ctx-max`: Maximum context size in tokens [ds4_bench.c:50]()
- `--step-incr`: Context step increment between frontiers [ds4_bench.c:52]()
- `--gen-tokens`: Number of greedy decode tokens generated per frontier [ds4_bench.c:53]()
- `DS4_BENCH_SNAPSHOT_MAX_BYTES`: Environment variable limiting in-memory session snapshots (default: `1 GiB`) [ds4_bench.c:35](), [ds4_bench.c:84-101]()
- `--prefill-chunk`: Size of prefill chunks [ds4_bench.c:55]()
- `--ssd-streaming`: Enable SSD-backed model streaming [ds4_bench.c:67]()
- `--dspark`: Enable DSpark speculative decoding [ds4_bench.c:73]()

Sources: [ds4_bench.c:37-76](), [ds4_bench.c:84-101](), [ds4_help.c:165-175]()

---

## 2. Metrics, CSV Outputs, and `plot_speed.py`

`ds4-bench` records telemetry into structured CSV files [speed-bench/README.md:18-28](). The outputs capture:
- `ctx_tokens`: Total sequence length at the current frontier.
- `prefill_tokens`: Number of newly prefilled tokens.
- `prefill_tps`: Prefill token throughput (tokens/sec).
- `gen_tokens`: Decoded token count.
- `gen_tps`: Generation throughput (tokens/sec).
- `kvcache_bytes`: Exact memory allocated for the KV state.

The standalone Python script `speed-bench/plot_speed.py` processes these CSV files using only the standard library to render dual-axis SVG performance graphs (`_ts.svg`) [speed-bench/README.md:21-28]().

Sources: [speed-bench/README.md:18-28]()

---

## 3. Concurrency Benchmarks

Concurrency testing evaluates how the engine and HTTP server perform under multiple simultaneous request streams.

### Engine Concurrency (`session_concurrency_bench.c`)

`session_concurrency_bench` drives the core engine directly without HTTP or tokenizer overhead [speed-bench/session_concurrency_bench.c:3-11](). It uses explicit memory budgeting derived from engine accounting to prevent the host OS from swapping during wide multi-stream sweeps [speed-bench/session_concurrency_bench.c:13-25]().

```mermaid
flowchart TD
    Config["bench_config options"] --> Budget["available_memory_bytes() / session_budget_bytes()"]
    Budget --> CheckMem{"Fits within Budget?"}
    CheckMem -->|No| Skip["Skip cell to prevent swap"]
    CheckMem -->|Yes| Spawn["Create N sessions"]
    
    Spawn --> Stagger["Read corpus at staggered offsets"]
    Stagger --> WavePrefill["Batch Pre-fill ds4_session_sync()"]
    WavePrefill --> BatchDecode["Concurrent Decode ds4_generate()"]
    BatchDecode --> Metrics["Record aggregate & per-stream TPS"]

    subgraph "Code Entity Space"
        Budget --> session_budget_bytes
        Spawn --> ds4_session_create
        WavePrefill --> ds4_session_sync
        BatchDecode --> ds4_generate
    end
```
*Sources: [speed-bench/session_concurrency_bench.c:65-92](), [speed-bench/session_concurrency_bench.c:133-174]()*

The `session_concurrency_bench` also supports comparing performance with and without specific environment variables set, using `--candidate-env` and `--candidate-value` [speed-bench/session_concurrency_bench.c:89-90](). This allows for interleaved comparisons against diagnostic rollbacks [speed-bench/README.md:123-127]().

Sources: [speed-bench/session_concurrency_bench.c:3-25](), [speed-bench/session_concurrency_bench.c:65-92](), [speed-bench/session_concurrency_bench.c:133-174](), [speed-bench/README.md:123-127]()

### Server Concurrency (`serve_concurrency_bench.py`)

`serve_concurrency_bench.py` tests the HTTP server (`ds4-server`) under realistic client load, measuring standard serving metrics [speed-bench/serve_concurrency_bench.py:2-15]():
- **TTFT**: Time to First Token.
- **ITL**: Inter-Token Latency between streamed chunks.
- **TPOT**: Time Per Output Token.
- **E2EL**: End-to-End Request Latency.

It supports closed-loop concurrency (`--concurrency N`) and open-loop Poisson arrival rates (`--request-rate R`) [speed-bench/serve_concurrency_bench.py:16-24](). Prompts use fresh nonces by default, but `--shared-prefix` can be used to test prefix cache reuse [speed-bench/serve_concurrency_bench.py:142-143]().

Sources: [speed-bench/session_concurrency_bench.c:3-25](), [speed-bench/serve_concurrency_bench.py:2-24](), [speed-bench/serve_concurrency_bench.py:142-143]()

---

## 4. Kernel-Level Schedule and Variant Benchmarking

The `speed-bench/` harness includes specialized microbenchmarks to isolate kernel changes on the Metal backend [speed-bench/README.md:31-88]().

### Metal Decode Schedule Benchmark (`metal_decode_schedule_bench`)
- Compares alternative Metal graph token split schedules for decode kernel efficiency [speed-bench/README.md:31-40]().
- Uses environment variables `DS4_METAL_GRAPH_TOKEN_SPLIT_LAYERS` and `DS4_METAL_GRAPH_TOKEN_SECOND_SPLIT_LAYERS` to control the split points [speed-bench/metal_decode_schedule_bench.c:12-13]().
- Alternates variant order and asserts bit-identical logit outputs across full vocabularies [speed-bench/README.md:41-45]().
- The `--include-selection` flag can be used to include one non-EOS argmax in each timed step [speed-bench/metal_decode_schedule_bench.c:56]().

Sources: [speed-bench/README.md:31-45](), [speed-bench/metal_decode_schedule_bench.c:12-13](), [speed-bench/metal_decode_schedule_bench.c:56]()

### Metal Prefill Variant Benchmark (`metal_prefill_variant_bench`)
- Isolates prefill optimizations (e.g., pair tail-SIMDgroup culls in MXFP4 MoE kernels) via environment variable toggles [speed-bench/README.md:59-76]().
- Poisons host logit buffers before copying to prevent false positives and requires bit-identical matching against control runs [speed-bench/README.md:77-83]().
- Supports numeric runtime tuning controls using `--candidate-value TEXT` [speed-bench/README.md:89]().
- Provides detailed timing reports for prefill chunks and MoE stages via `DS4_QWEN4_TIMING=2` and `DS4_QWEN4_MOE_PROFILE=1` environment variables [speed-bench/README.md:92-97]().

Sources: [speed-bench/README.md:59-97]()

---

## 5. Published Hardware Results Overview

The repository tracks benchmark results across several hardware tiers using `ds4flash.gguf` and PRO variants [speed-bench/README.md:3-15](), [speed-bench/m5_max.csv](), [speed-bench/gb10.csv]():

| Hardware | Backend | Prefill TPS (2k ctx) | Gen TPS (2k ctx) |
| :--- | :--- | :--- | :--- |
| Apple M5 Max | Metal | ~790.18 | ~39.35 |
| NVIDIA GB10 (DGX Spark) | CUDA | ~825.76 | ~18.05 |

As context size scales, generation throughput degrades due to growing KV-cache memory and attention overhead, whereas prefill throughput remains largely stable until hardware limits are reached.

Sources: [speed-bench/README.md:3-15](), [speed-bench/m5_max.csv](), [speed-bench/gb10.csv]()

---

## Appendix: Code Reference Highlights

```c
// From ds4_bench.c: Monotonic timing helper
static double bench_now_sec(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec / 1000000000.0;
}
```

Sources: [ds4_bench.c:78-82]()

---

# Page: Capability Evaluation (ds4-eval)

# Capability Evaluation (ds4-eval)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4_eval.c](ds4_eval.c)

</details>



The `ds4-eval` utility is a specialized diagnostic and benchmarking tool designed to evaluate the reasoning and knowledge capabilities of models within the `ds4` ecosystem. Unlike the standard `ds4` CLI, `ds4-eval` integrates a set of high-difficulty benchmark datasets directly into the binary and provides a structured environment for automated grading and manual inspection via a dual-pane terminal user interface (TUI) [ds4_eval.c:7-13]().

## 1. System Overview and TUI Architecture

The `ds4-eval` binary implements a non-blocking, two-pane ANSI terminal interface. It operates without external heavy dependencies like `ncurses`, utilizing raw terminal escapes and `ioctl` terminal queries for window sizing [ds4_eval.c:9-13](), [ds4_eval.c:34-36]().

### 1.1. Two-Pane Layout
The TUI divides the terminal screen into two distinct regions:
*   **Left Pane (Question/Status):** Displays current benchmark metadata (Source, Domain, ID), formatted question text, choices, and evaluation status (`PENDING`, `PREFILL`, `THINKING`, `PASSED`, `FAILED`, etc.) [ds4_eval.c:51-60]().
*   **Right Pane (Model Output):** Displays real-time generation streamed from the model, including thinking tokens and final response segments [ds4_eval.c:7-13]().

### 1.2. Non-Blocking Input Thread
To allow user control during long inference cycles (such as skipping a slow benchmark item or quitting), `ds4-eval` spawns a dedicated input thread. This thread captures keyboard commands while the main thread coordinates session synchronization and sampling loops [ds4_eval.c:33]().

| Feature | Implementation Details |
| :--- | :--- |
| **Terminal Setup** | Configured using `tcsetattr` for raw mode and `TIOCGWINSZ` for dimensions [ds4_eval.c:34-36](). |
| **Status Tracking** | Managed via the `eval_status` enum states (`EVAL_PENDING`, `EVAL_PREFILL`, `EVAL_THINKING`, `EVAL_PASSED`, `EVAL_FAILED`, etc.) [ds4_eval.c:51-60](). |
| **Async Control** | `pthread_create` spawns an asynchronous event listener translating user keystrokes into `eval_run_result` signals [ds4_eval.c:33](), [ds4_eval.c:62-67](). |

Sources: [ds4_eval.c:7-36](), [ds4_eval.c:51-67]()

## 2. Benchmark Datasets

`ds4-eval` embeds curated suites of benchmark data structured as static arrays of `eval_case` elements [ds4_eval.c:3](), [ds4_eval_cases.h:38]().

### 2.1. Integrated Suites and Sources
The evaluation binary includes both a core suite and an extended hard suite managed via suite bitmasks (`EVAL_SUITE_CORE`, `EVAL_SUITE_HARD`, `EVAL_SUITE_HARD_SMOKE`) [ds4_eval_cases.h:20-24]():
*   **Core Suite:** Contains fixed subsets of GPQA Diamond, SuperGPQA, AIME 2025, and COMPSEC [ds4_eval.c:15-17](). An example of the `eval_core_cases` array is shown below [ds4_eval.c:76-149]().
*   **Hard Suite:** Adds MMLU-Pro, OlympiadBench, LiveBench, and NIST Juliet-derived cases [ds4_eval.c:17-18]().

Licensing terms for redistributed benchmark material are tracked under `licenses/Apache-2.0.txt` while maintaining DwarfStar's top-level MIT license [EVAL_DATA.md:46-48]().

### 2.2. Data Structure (`eval_case`)
Each test case is defined in `ds4_eval_cases.h` with flexible answer classification kinds (`eval_answer_kind`) [ds4_eval_cases.h:10-38]():

```c
typedef struct {
    const char *source;
    const char *id;
    const char *domain;
    const char *title;
    const char *question;
    const char *choice[EVAL_MAX_CHOICES];
    const char *answer;
    const char *alias[EVAL_MAX_ALIASES];
    eval_answer_kind answer_kind;
    uint32_t suites;
    uint32_t max_tokens;
} eval_case;
```

Sources: [ds4_eval.c:3](), [ds4_eval.c:15-18](), [ds4_eval.c:76-149](), [EVAL_DATA.md:1-54](), [ds4_eval_cases.h:1-38]()

## 3. Think Mode Controller and Context Auto-Sizing

The evaluation harness governs the model's reasoning behaviors and allocates working memory dynamically.

### 3.1. Think Mode Budget Controller
The runner tracks thinking state transitions and handles termination bounds via `eval_think_close_kind` strategies, preventing runaway reasoning loops or context overruns [ds4_eval.c:69-74]().

### 3.2. Context Auto-Sizing
`ds4-eval` supports context windows up to `EVAL_MAX_CONTEXT` (1,000,000 tokens) [ds4_eval.c:49](). It auto-sizes the allocated KV cache based on prompt constraints and architecture requirements, relying on underlying session sync mechanisms to manage memory tiers [ds4_eval.c:49]().

Sources: [ds4_eval.c:49](), [ds4_eval.c:69-74]()

## 4. Answer Grading Logic

Automated grading parses generated tokens using specific structural heuristics mapped to `eval_answer_kind` specifications (such as choice selection, integer extraction, rational numbers, exact text matching, or line sets) [ds4_eval_cases.h:10-18]().

### 4.1. Grading Categories
*   **Multiple-Choice (`EVAL_ANSWER_CHOICE`):** Evaluates letter markers against ground truth choices.
*   **Numeric & Rational (`EVAL_ANSWER_INTEGER`, `EVAL_ANSWER_RATIONAL`):** Extracts quantitative results for math competition benchmarks like AIME.
*   **Exact Text & Line Sets (`EVAL_ANSWER_EXACT_TEXT`, `EVAL_ANSWER_LINE_SET`):** Verifies code security analysis outputs and vulnerability locations.

### 4.2. Logic Flow: Natural Language to Code Entity Space

Title: "Evaluation Pipeline and Grading"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["eval_case.question"] --> B["ChatTemplateRendering"]
    end

    subgraph "CodeEntitySpace"
        B --> C["ds4_session_sync()"]
        C --> D["ds4_sample()"]
        D --> E{"ThinkModeController"}
        E -- "TokenLimitReached" --> F["Force-CloseThink"]
        E -- "NaturalEnd" --> G["CollectOutput"]
        G --> H["eval_answer_kind_parsing"]
        H --> I["eval_status_update"]
    end
```

Sources: [ds4_eval.c:7-13](), [ds4_eval.c:51-60](), [ds4_eval_cases.h:10-38]()

## 5. Implementation Detail: Data Flow and Execution Sequence

The interaction between the background input listener thread, the main evaluation runner loop, and the underlying `ds4` inference engine is coordinated synchronously.

Title: "ds4-eval Component Interaction"
```mermaid
sequenceDiagram
    participant U as "User (Keyboard)"
    participant IT as "InputThread (pthread)"
    participant M as "MainLoop (ds4_eval.c)"
    participant E as "Engine (ds4.c)"

    M->>E: "ds4_engine_init()"
    M->>IT: "pthread_create(input_handler)"
    loop "ForEach eval_case"
        M->>E: "ds4_session_sync(prompt)"
        loop "Generation"
            M->>E: "ds4_sample()"
            E-->>M: "token"
            M->>M: "UpdateTUI(RightPane)"
            U->>IT: "KeyPress ('s' or 'q')"
            IT-->>M: "eval_run_result"
        end
        M->>M: "GradingHeuristics"
        M->>M: "UpdateTUI(LeftPaneStatus)"
    end
```

Sources: [ds4_eval.c:7-36](), [ds4_eval.c:62-67]()

---

# Page: Directional Steering (dir-steering/)

# Directional Steering (dir-steering/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dir-steering/README.md](dir-steering/README.md)
- [dir-steering/tools/build_direction.py](dir-steering/tools/build_direction.py)
- [tests/test_qwen4_steering.py](tests/test_qwen4_steering.py)

</details>



Directional steering is a runtime activation-editing subsystem in DS4 that enables modifying the model's behavior, style, or topical focus dynamically during inference without fine-tuning. This is achieved by identifying a vector direction in the model's latent activation space representing a specific concept or style, then applying a low-rank correction to the residual streams in each transformer layer [dir-steering/README.md:1-12]().

---

## Mathematical Formulation and Projection-Removal

The central runtime operation applied at each layer's selected output activation $y$ follows the projection-removal formulation:

$$
y = y - \text{scale} \times \text{direction}[\text{layer}] \times (\text{direction}[\text{layer}] \cdot y)
$$

- `direction[layer]`: Per-layer normalized hidden-width vector extracted offline (`4096` for DeepSeek V4 Flash and GLM 5.3 Flash; `2560` for Qwen3.8 Flash Next) [dir-steering/README.md:15-21](), [dir-steering/tools/build_direction.py:25-29]().
- `scale`: Scalar controlling strength and polarity of steering [dir-steering/README.md:9-12]().
- `dot(...)`: Dot product representing the projection of $y$ onto the direction vector.

### Interpretation

- **Positive scale** suppresses or removes the component of $y$ aligned with the direction vector, effectively removing the concept or style encoded by the direction [dir-steering/README.md:9-12]().
- **Negative scale** amplifies the concept by subtracting a negative multiple, effectively adding the direction [dir-steering/README.md:9-12]().
- **Zero scale** applies no steering, preserving normal model behavior [dir-steering/README.md:13-14]().

Sources: [dir-steering/README.md:1-24](), [dir-steering/tools/build_direction.py:25-30]()

---

## Runtime CLI Flags and Slash Commands

DS4 exposes runtime controls via command-line flags and interactive REPL slash commands (`/steer`) [dir-steering/README.md:25-32]().

### CLI Options

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--dir-steering-file FILE` | Load one `f32` direction per normal model layer | None [dir-steering/README.md:28-28]() |
| `--dir-steering-ffn F` | Apply steering after FFN outputs | `1` when file provided [dir-steering/README.md:29-29]() |
| `--dir-steering-attn F` | Apply steering after attention outputs | `0` [dir-steering/README.md:30-30]() |

The FFN output is usually the preferred target because it is late enough in each layer to capture behavior, style, and topic signals reliably, whereas attention steering is more fragile [dir-steering/README.md:33-36]().

Sources: [dir-steering/README.md:25-36]()

---

## Extraction Pipeline (`build_direction.py`)

Directional steering vectors are extracted offline by comparing hidden activations across paired prompt sets representing contrasting behaviors or styles [dir-steering/README.md:37-51]().

The `build_direction.py` script orchestrates the capture of activations from the `ds4` binary. It takes `good-file` (target prompts) and `bad-file` (contrast prompts) as input [dir-steering/tools/build_direction.py:124-127](). For each pair of prompts, it invokes `ds4` in a subprocess, setting environment variables like `DS4_METAL_GRAPH_DUMP_PREFIX`, `DS4_METAL_GRAPH_DUMP_NAME`, and `DS4_METAL_GRAPH_DUMP_POS` to instruct `ds4` to dump activations [dir-steering/tools/build_direction.py:70-78](). The `run_capture` function then reads these dumped `f32` files, extracts the last prompt-row for each layer, and returns them [dir-steering/tools/build_direction.py:97-106](). These activations are then summed and normalized to form the final direction vector [dir-steering/tools/build_direction.py:155-181]().

### Process Flow Diagram: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A1["good-file: Target Prompts"]
        A2["bad-file: Contrast Prompts"]
    end

    subgraph "Code Entity Space"
        B1["build_direction.py:main()"]
        B1 -- "Reads prompts" --> B2["read_prompt_file(path: Path)"]
        B2 -- "Iterates prompt pairs" --> B3["run_capture(ds4, model, prompt, ...)"]
        B3 -- "Invokes ds4 subprocess" --> C1["ds4 CLI (with DS4_METAL_GRAPH_DUMP_*)"]
        C1 -- "Dumps f32 activation files" --> D1["dump_component-layer_pos0.bin"]
        B3 -- "Reads dump files" --> D1
        B3 -- "Returns activation rows" --> B4["add_rows(total, rows, n_layer)"]
        B4 -- "Sums activations" --> B5["normalize(v: list[float])"]
        B5 -- "Normalizes per-layer" --> B6["main(): Writes JSON/f32 output"]
    end

    A1 --> B1
    A2 --> B1
    B6 --> E1["Output: direction.json + direction.f32"]
```
Sources: [dir-steering/tools/build_direction.py:32-181](), [dir-steering/README.md:37-52]()

---

## Scale Evaluation (`run_sweep.py`) and Verbosity Example

The bundled verbosity example demonstrates how to build and evaluate a style direction from 100 paired prompts (`dir-steering/examples/succinct.txt` and `dir-steering/examples/verbose.txt`) [dir-steering/README.md:59-82]().

### Building the Verbosity Vector

```sh
python3 dir-steering/tools/build_direction.py \
  --profile deepseek-v4-flash \
  --ds4 ./ds4 \
  --model ds4flash.gguf \
  --good-file dir-steering/examples/succinct.txt \
  --bad-file dir-steering/examples/verbose.txt \
  --out dir-steering/out/verbosity.json \
  --component ffn_out \
  --ctx 512
```
This writes `dir-steering/out/verbosity.json` and `dir-steering/out/verbosity.f32` [dir-steering/README.md:73-89]().

### Evaluating Scales with `run_sweep.py`

To test multiple strengths across a fixed evaluation prompt set (`dir-steering/examples/eval_prompts.txt`), run [dir-steering/README.md:115-128]():

```sh
python3 dir-steering/tools/run_sweep.py \
  --ds4 ./ds4 \
  --model ds4flash.gguf \
  --direction dir-steering/out/verbosity.f32 \
  --prompts dir-steering/examples/eval_prompts.txt \
  --scales "-1,-0.5,0,0.5,1,2" \
  --tokens 180 \
  --nothink
```

Sources: [dir-steering/README.md:59-135](), [dir-steering/tools/build_direction.py:117-142]()

---

## Model Profiles and Implementation Details

Model shape profiles define the layer count and embedding width for activation dumping and runtime tensor indexing [dir-steering/tools/build_direction.py:25-29]():

```python
MODEL_PROFILES = {
    "deepseek-v4-flash": (43, 4096),
    "glm-5.3-flash": (45, 4096),
    "qwen3.8-flash-next": (48, 2560),
}
```

The `tests/test_qwen4_steering.py` script includes a regression test for Qwen steering, MTP, and prompt activation capture. It verifies that steering works with MTP and that activation dumps are correctly captured and consistent across different generation lengths [tests/test_qwen4_steering.py:1-80](). Specifically, it checks that the `run_capture` function from `build_direction.py` correctly extracts 48 layers, each with 2560 embedding dimensions, for the `qwen3.8-flash-next` profile [tests/test_qwen4_steering.py:51-62]().

### Architecture Integration Diagram

```mermaid
graph LR
    subgraph "Execution Pipeline"
        E1["ds4 (CLI Engine)"] --> E2["ds4_engine.c"]
        E2 --> E3["Residual Stream Activation (ffn_out / attn_out)"]
    end

    subgraph "Steering Subsystem"
        S1["--dir-steering-file FILE"] --> S2["Loaded f32 Matrix (direction[layer])"]
        S2 -- "scale (F)" --> S3["Activation Edit Kernel (y = y - scale * direction * dot(direction, y))"]
    end

    E3 --> S3
    S3 --> E4["Modified Output Stream"]

    subgraph "Offline Tooling"
        O1["build_direction.py"] -- "Generates" --> S2
        O2["run_sweep.py"] -- "Evaluates" --> E1
    end
```
Sources: [dir-steering/tools/build_direction.py:25-30](), [tests/test_qwen4_steering.py:20-80](), [dir-steering/README.md:28-30]()

---

## Failure Modes and Robustness

1. **Repetitive Outputs / Model Collapse:** Strong negative scales (e.g., $-2$ or $-3$) over-amplify the target direction, causing endless repetition loops [dir-steering/README.md:130-134]().
2. **Loss of Factuality:** Extreme scales push activations outside the model's training distribution, resulting in hallucination or degradation of logical consistency [dir-steering/README.md:130-134]().
3. **Attention Steering Fragility:** Applying edits after attention outputs is significantly more unstable than FFN output steering due to sensitivity in query-key-value scaling [dir-steering/README.md:33-36]().

Sources: [dir-steering/README.md:130-136]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QA_BEFORE_RELEASES.md](QA_BEFORE_RELEASES.md)
- [README.md](README.md)
- [ds4.c](ds4.c)
- [ds4_gpu.h](ds4_gpu.h)
- [ds4_metal.m](ds4_metal.m)
- [tests/dspark_acceptance_fixture.sh](tests/dspark_acceptance_fixture.sh)

</details>





## Purpose and Scope
This page defines the core terminology, abbreviations, model-architecture concepts, quantization formats, hardware platforms, and subsystem mechanisms used throughout the `ds4` codebase. It serves as a technical reference linking high-level model and system concepts directly to their C/Objective-C/CUDA code entities and configuration files.

---

## 1. Core Model Families & Architecture Concepts

### DeepSeek V4 Flash / PRO and V4.1
- **DeepSeek V4 Flash & PRO**: Mixture-of-Experts (MoE) transformer models featuring Compressed Sparse Attention (CSA), multi-head latent attention (MLA), and manifold-constrained hyper-connections (`mHC`) [MODEL_CARD.md:9-29](). Flash is the smaller efficient model (284B total, 13B active) [MODEL_CARD.md:14-16](); Pro is the large frontier scale (1.6T total, 49B active) [MODEL_CARD.md:14-17]().
- **DeepSeek V4.1 Flash**: An evolutionary variant integrating Engram disk-only weight storage and DSpark speculative execution support [README.md:5-12]().
- **Code Pointers**: `ds4.c` [ds4.c:1-30](), `MODEL_CARD.md` [MODEL_CARD.md:1-50]().
Sources: [ds4.c:1-30](), [README.md:5-12]()

### GLM 5.2 / 5.3 and GLM 5.3 Flash
- **GLM 5.2 & 5.3**: Transformer families supported by `ds4` featuring KDA recurrent attention, mHC connections, and pool-4 DSA indexers [README.md:5-15]().
- **Code Pointers**: `ds4.c` [README.md:10-15](), `MODEL_CARD.md` [MODEL_CARD.md:1-20]().
Sources: [README.md:5-15]()

### Qwen3.8 Flash Next
- **Qwen3.8 Flash Next**: A model family supported in Metal and CUDA backends featuring native n-gram acceleration and specialized `qwen4` GPU kernels [README.md:5-15]().
- **Code Pointers**: `ds4.c` [README.md:10-15](), `docs/QWEN38_FLASH_NEXT.md` [README.md:12-12]().
Sources: [README.md:5-15]()

### MLA (Multi-Head Latent Attention)
- **Definition**: A low-rank key-value compression mechanism used in DeepSeek architectures that compresses KV activations into latent vectors to drastically reduce KV memory footprint during long-context inference.
- **Code Pointers**: `ds4.c` [ds4.c:1-50](), `ds4_gpu.h` [ds4_gpu.h:13-30]().
Sources: [ds4.c:1-50](), [ds4_gpu.h:13-30]()

### KDA (Kernelized Dense Attention / Recurrent Attention)
- **Definition**: Recurrent attention variant used in GLM 5.2/5.3 that blends linear recurrence with local attention windows to maintain long-context performance with constant state size.
- **Code Pointers**: `ds4.c` [ds4.c:1-40](), `README.md` [README.md:10-15]().
Sources: [ds4.c:1-40](), [README.md:10-15]()

### DSA Indexer (Dynamic Sparse Attention Indexer)
- **Definition**: A specialized attention indexer sub-network (e.g., pool-4 indexer in GLM and DeepSeek V4) that scores and selects top-k compressed historical KV rows for attention evaluation.
- **Code Pointers**: `ds4.c` [MODEL_CARD.md:30-50](), `ds4_gpu.h` [ds4_gpu.h:30-50]().
Sources: [ds4_gpu.h:30-50]()

### Hyper-Connection / mHC (Manifold-Constrained Hyper-Connections)
- **Definition**: Architectural connection blocks (Sinkhorn-based or manifold-constrained) that improve signal propagation stability across deep layers and routed MoE experts.
- **Code Pointers**: `ds4_metal.m` [ds4_metal.m:1-50](), `ds4_gpu.h` [ds4_gpu.h:100-145]().
Sources: [ds4_metal.m:1-50](), [ds4_gpu.h:100-145]()

### MoE (Mixture-of-Experts) & SwiGLU
- **MoE**: Sparse expert routing mechanism where each token dynamically activates a subset of expert FFN networks (e.g., routed experts + shared experts) [MODEL_CARD.md:11-18]().
- **SwiGLU**: Swish-gated linear unit activation function used in FFN layers, frequently fused into single GPU kernels (`dense.metal`, `glu.metal`) [README.md:1-30]().
- **Code Pointers**: `ds4.c` [ds4.c:1-60](), `ds4_gpu.h` [ds4_gpu.h:60-100]().
Sources: [ds4.c:1-60](), [ds4_gpu.h:60-100]()

### RoPE / YaRN and RMSNorm / BPE
- **RoPE / YaRN**: Rotary Position Embeddings with Yet another RoPE extensioN (YaRN) scaling for long-context interpolation [ds4_gpu.h:1-40]().
- **RMSNorm**: Root Mean Square Layer Normalization applied prior to attention and FFN blocks [ds4_gpu.h:1-50]().
- **BPE**: Byte-Pair Encoding tokenizer customized for chat template rendering and special control tokens [gguf-tools/imatrix/dataset/build_ds4_imatrix_dataset.py:30-50]().
- **Sources**: `ds4.c` [ds4.c:1-50](), `ds4_gpu.h` [ds4_gpu.h:1-50](), `MODEL_CARD.md` [MODEL_CARD.md:1-50]()
Sources: [ds4.c:1-50](), [ds4_gpu.h:1-50]()

---

## 2. Subsystems and Advanced Features

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DSML** | DeepSeek Markup Language syntax used for structured tool calls, parameter passing, and agent interactions. | [gguf-tools/imatrix/dataset/build_ds4_imatrix_dataset.py:40-70]() |
| **MTP** | Multi-Token Prediction speculative decoding mechanism using draft heads to propose future tokens. | [ds4.h:120-140]() |
| **DSpark** | Specialized DeepSeek speculative execution runtime utilizing confidence thresholds and auxiliary support models. | [tests/dspark_acceptance_fixture.sh:1-25](), [ds4.c:50-70]() |
| **Engram** | Disk-only weight and n-gram storage subsystem utilized by DeepSeek V4.1 and Qwen3.8 Flash Next for memory-efficient retrieval. | [ds4_engram.h:1-30](), [ds4.c:45-55]() |
| **SSD Streaming** | On-demand streaming of model weights and MoE experts from fast NVMe SSDs into a resident GPU/RAM expert cache. | [README.md:20-25](), [ds4.c:1-50]() |
| **TP / EP** | Tensor Parallelism (splitting matrix multiplies across nodes/devices) and Expert Parallelism (partitioning MoE expert sets). | [ds4_tp.h:1-40](), [ds4_distributed.c:1-50]() |
| **Pipeline Parallelism** | Distributing sequential model layers across multiple networked nodes using the DS4D wire protocol. | [README.md:38-42](), [ds4_distributed.c:1-100]() |
| **KV Tiers** | Memory tiering for key-value caches comprising raw uncompressed sliding window bytes, time-axis compressed bytes, and scratch workspace. | [ds4.h:170-190]() |
| **RDMA** | Remote Direct Memory Access over Thunderbolt or high-speed fabric used for ultra-low latency TP synchronization. | [QA_BEFORE_RELEASES.md:17-35](), [ds4_tp.c:50-120]() |
| **Context Compaction** | Runtime session history summarization to maintain execution within token buffer limits. | [QA_BEFORE_RELEASES.md:1-20](), [README.md:1-30]() |
| **Live Continuation** | Server-side capability to resume or continue generation streams across stateless API calls. | [README.md:1-30](), [ds4_server.c:1-50]() |

### Sources
`ds4.h` [ds4.h:1-100](), `ds4_distributed.c` [ds4_distributed.c:1-50](), `ds4_tp.c` [ds4_tp.c:1-50](), `tests/dspark_acceptance_fixture.sh` [tests/dspark_acceptance_fixture.sh:1-25](), `ds4.c` [ds4.c:45-55](), `README.md` [README.md:20-25](), [README.md:38-42](), `QA_BEFORE_RELEASES.md` [QA_BEFORE_RELEASES.md:17-35]()

---

## 3. Quantization Formats and Offline Tooling

| Format / Tool | Definition | Code Pointer |
| :--- | :--- | :--- |
| `IQ2_XXS` | Intelligent 2-bit asymmetric quantization format used for MoE gate and up projection weights. | [ds4_metal.m:40-55](), [gguf-tools/imatrix/README.md:1-20]() |
| `Q2_K` | 2-bit block quantization format used for MoE down-expert weights. | [ds4_metal.m:40-55](), [gguf-tools/imatrix/README.md:1-20]() |
| `Q4_K` | 4-bit block quantization format for standard MoE expert tensors. | [ds4_metal.m:40-55](), [gguf-tools/imatrix/README.md:140-160]() |
| `Q8_0` / `Q8_1` | 8-bit quantization formats for shared experts, projections, and activation staging. | [ds4_metal.m:40-55](), [ds4_cuda.cu:1-50]() |
| `MXFP4` | Mixed 4-bit floating point tensor format supported in specific hardware kernels. | [ds4_metal.m:40-55](), [ds4_gpu.h:1-50]() |
| `FP8` | 8-bit floating point precision used for base weights, attention intermediates, and KV cache compression. | [MODEL_CARD.md:74-87](), [ds4_gpu.h:150-170]() |
| `GGUF` | Unified model container format storing metadata, tensor directories, and quantized binary weights. | [ds4.c:1-25](), [gguf-tools/imatrix/README.md:1-20]() |
| `imatrix` | Activation importance matrix dataset and binary files used by quantizers to minimize error on frequently accessed columns. | [gguf-tools/imatrix/README.md:1-60]() |
| `MMQ` | Vendored llama.cpp mul_mat_q quantization dispatch tier for exact Q8_0 and quantized matrix multiplications. | [ds4_cuda.cu:1-50]() |
| `D2R` | Dequant-to-Register optimized weight loading and staging path in CUDA/Metal kernels. | [ds4_cuda.cu:1-50]() |
| **Repack Artifacts** | Derived GGUF binary files pre-repacked for target GPU memory alignments (Q8 aligned, IQ2, Q2_K). | [README.md:10-20](), [ds4.c:1-50]() |

### Sources
`ds4_metal.m` [ds4_metal.m:40-55](), `ds4.c` [ds4.c:1-50]()

---

## 4. Hardware Platforms

- **DGX Spark (GB10)**: NVIDIA multi-GPU high-performance server platform targeted by the `cuda-spark` build target (`make cuda-spark`) [README.md:21-25]().
- **Strix Halo (gfx1151)**: AMD APU platform featuring integrated high-bandwidth memory, supported by the ROCm backend (`make strix-halo`) [README.md:21-26]().
- **Sources**: `README.md` [README.md:21-26](), `QA_BEFORE_RELEASES.md` [QA_BEFORE_RELEASES.md:17-25]()

---

## 5. Natural Language to Code Entity Mapping

### System Concept to Engine & Session Entities
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Prompt["User Prompt & Chat Session"]
        Speculative["Speculative Decoding (DSpark/MTP)"]
        Quant["Quantization & Weights (IQ2_XXS/Q2_K/FP8)"]
    end

    subgraph "Code_Entity_Space"
        Engine["ds4_engine (ds4.h)"]
        Session["ds4_session (ds4.h)"]
        MetalRunner["ds4_metal.m / ds4_cuda.cu"]
        GGUFLoader["ds4_mmap_weights (ds4.c)"]
    end

    Prompt --> Session
    Session --> Engine
    Speculative --> Session
    Quant --> GGUFLoader
    GGUFLoader --> Engine
    Engine --> MetalRunner
    Session --> MetalRunner
```
**Sources:** [ds4.h:55-75](), [ds4.c:1-30](), [ds4_metal.m:30-50]()

### Distributed and Parallelism Interconnect
```mermaid
graph TD
    subgraph "Distributed_Architecture_Space"
        TP["Tensor Parallelism (TP)"]
        PP["Pipeline Parallelism (PP)"]
        RDMA["RDMA / Thunderbolt Transport"]
    end

    subgraph "Code_Entity_Space"
        TPModule["ds4_tp.c / ds4_tp.h"]
        DistModule["ds4_distributed.c / ds4_distributed.h"]
        WireProtocol["DS4D Wire Protocol Handlers"]
    end

    TP --> TPModule
    PP --> DistModule
    RDMA --> TPModule
    DistModule --> WireProtocol
```
**Sources:** [ds4_tp.h:1-40](), [ds4_distributed.c:1-50](), [ds4.c:45-55]()