<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/ggml · page 5 Examples and Applications · fetched 2026-11-18 -->

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmake/GitVars.cmake](cmake/GitVars.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/gpt-2/README.md](examples/gpt-2/README.md)
- [examples/gpt-2/download-ggml-model.sh](examples/gpt-2/download-ggml-model.sh)
- [examples/gpt-j/README.md](examples/gpt-j/README.md)
- [examples/gpt-j/download-ggml-model.sh](examples/gpt-j/download-ggml-model.sh)
- [examples/magika/README.md](examples/magika/README.md)
- [examples/sam/README.md](examples/sam/README.md)
- [examples/sam/convert-pth-to-ggml.py](examples/sam/convert-pth-to-ggml.py)
- [examples/sam/example.jpg](examples/sam/example.jpg)

</details>



## Purpose and Scope

This page provides a high-level overview of the example applications, shared utilities, and language bindings built on top of the GGML library. These applications demonstrate how to construct computation graphs, manage memory, handle quantization, and interface with hardware backends using the core GGML API. 

Because this is a parent page, deep technical dives into individual applications and binding implementations are delegated to child pages. For exhaustive documentation on specific applications, model conversion scripts, and shared utilities in `examples/common`, see [Example Applications](#5.1). For details on the CFFI-based Python interface, tensor utilities, and stub generation, see [Python Bindings](#5.2).

Sources: [examples/CMakeLists.txt:1-34](), [README.md:28-39]()

## Application Architecture and Code Mapping

The example applications cleanly separate model definition (such as hyperparameter configuration and tensor weight mapping) from runtime execution (backend allocation and graph scheduling). 

### Natural Language Space to Code Entity Space: Configuration

The following diagram bridges high-level natural language concepts regarding application setup and configuration to the specific structures and functions defined in the codebase.

```mermaid
graph TB
    title "Natural Language Space to Code Entity Space: Configuration"
    subgraph "Natural_Language_Space"
        CLI["Command Line Arguments"]
        ParamsConfig["Model Hyperparameters"]
        Tokenizer["Vocabulary & Tokenization"]
    end

    subgraph "Code_Entity_Space"
        StructParams["struct gpt_params\nexamples/common.h"]
        FuncParse["gpt_params_parse()\nexamples/common.cpp"]
        StructHParams["struct gpt2_hparams / gptj_hparams\nexamples/gpt-2/main.cpp"]
        StructVocab["struct gpt_vocab\nexamples/common.h"]
    end

    CLI --> FuncParse
    FuncParse --> StructParams
    ParamsConfig --> StructHParams
    Tokenizer --> StructVocab
```
Sources: [examples/common.h:18-91](), [examples/common.cpp:24-88]()

### Natural Language Space to Code Entity Space: Execution Pipeline

This diagram maps high-level operations like model loading, memory graph allocation, and inference execution to their underlying GGML runtime entities.

```mermaid
graph TB
    title "Natural Language Space to Code Entity Space: Execution Pipeline"
    subgraph "Natural_Language_Space"
        ModelLoad["Model Weight Loading"]
        GraphAlloc["Memory Allocation & Reuse"]
        InferenceExec["Computation & Token Prediction"]
    end

    subgraph "Code_Entity_Space"
        FuncLoad["gpt2_model_load()\nexamples/gpt-2/main.cpp"]
        StructCGraph["struct ggml_cgraph\ninclude/ggml.h"]
        AllocGraph["ggml_gallocr_alloc_graph()\nsrc/ggml-alloc.c"]
        SchedCompute["ggml_backend_sched_graph_compute()\nsrc/ggml-backend.c"]
    end

    ModelLoad --> FuncLoad
    GraphAlloc --> StructCGraph
    GraphAlloc --> AllocGraph
    InferenceExec --> SchedCompute
```
Sources: [include/ggml.h:1-50](), [src/ggml-backend.c:1-50](), [examples/gpt-2/README.md:147-152]()

## Overview of Example Applications

The repository includes standalone reference implementations for various machine learning workloads. These include transformer language models, vision networks, and object detection pipelines.

```mermaid
graph LR
    title "Example Applications Ecosystem"
    subgraph "Example_Applications"
        GPT2["GPT-2 / Cerebras-GPT"]
        GPTJ["GPT-J 6B"]
        MNIST["MNIST Train/Eval"]
        SAM["Segment Anything Model"]
        YOLO["YOLO Object Detection"]
        Magika["Magika File Detection"]
        Simple["Simple Backend Demo"]
    end

    subgraph "Shared_Infrastructure"
        Common["examples/common"]
        Backend["ggml-backend"]
    end

    GPT2 --> Common
    GPTJ --> Common
    MNIST --> Common
    SAM --> Common
    YOLO --> Common
    Magika --> Common
    Simple --> Backend
```
Sources: [examples/CMakeLists.txt:21-30](), [examples/common.h:1-131]()

For full technical descriptions of model architectures, download workflows, conversion scripts, and execution instructions for each application, see [Example Applications](#5.1).

Sources: [examples/CMakeLists.txt:14-34](), [examples/gpt-2/README.md:1-50]()

## Common Utilities and Shared Infrastructure

Applications rely heavily on shared helper code located in `examples/common`. This directory contains utilities that abstract repetitive initialization boilerplate across different applications.

| Utility Module | Primary Responsibilities |
| :--- | :--- |
| `common.cpp` / `common.h` | Command-line argument parsing (`gpt_params`), vocabulary management, text tokenization, and audio WAV file writing. [examples/common.h:18-216]() |
| `common-ggml.cpp` / `common-ggml.h` | Shared model quantization pipelines (`ggml_common_quantize_0`) and weight serialization routines. [examples/common-ggml.h:1-18]() |

For detailed breakdowns of helper functions, audio buffer management, and quantization pipelines, see [Example Applications](#5.1).

Sources: [examples/CMakeLists.txt:14-20](), [examples/common.h:1-216](), [examples/common-ggml.h:1-18]()

## Python Bindings

For users wishing to interact with GGML from Python, lightweight bindings are provided under `examples/python`. These bindings leverage CFFI to interface directly with `ggml.h` without heavy compilation overhead.

*   **Low-Level Interface**: `examples/python/ggml/cffi.py` wraps core types and functions.
*   **NumPy Integration**: `examples/python/ggml/utils.py` handles conversion between GGML tensor memory buffers and NumPy arrays.
*   **Type Stubs**: `examples/python/ggml/__init__.pyi` ensures IDE type checking and autocomplete support.

For complete documentation on stub generation, `regenerate.py`, tensor manipulation utilities, and quantization examples using Python, see [Python Bindings](#5.2).

Sources: [examples/python/ggml/cffi.py](), [examples/python/ggml/utils.py](), [examples/python/ggml/__init__.pyi]()

---

