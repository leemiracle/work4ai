<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · page 7 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-alloc.h](ggml/include/ggml-alloc.h)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/include/ggml-cpu.h](ggml/include/ggml-cpu.h)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)
- [ggml/src/ggml.c](ggml/src/ggml.c)
- [include/whisper.h](include/whisper.h)
- [models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin](models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin)
- [models/for-tests-silero-v6.2.0-ggml.bin](models/for-tests-silero-v6.2.0-ggml.bin)
- [models/generate-parakeet-test-model.py](models/generate-parakeet-test-model.py)
- [src/parakeet-arch.h](src/parakeet-arch.h)
- [src/parakeet.cpp](src/parakeet.cpp)
- [src/whisper.cpp](src/whisper.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test-parakeet.cpp](tests/test-parakeet.cpp)
- [tests/test-vad-full.cpp](tests/test-vad-full.cpp)
- [tests/test-vad.cpp](tests/test-vad.cpp)
- [tests/test-whisper-buffer-loader.cpp](tests/test-whisper-buffer-loader.cpp)
- [tests/test-whisper-lang-detect-abort.cpp](tests/test-whisper-lang-detect-abort.cpp)
- [tests/test-whisper-zero-samples.cpp](tests/test-whisper-zero-samples.cpp)

</details>



## Purpose and Scope

This page provides definitions for codebase-specific terms, jargon, and abbreviations used throughout `whisper.cpp` and its underlying `ggml` tensor library. It serves as a technical reference for onboarding engineers to understand implementation details, memory management, backend execution, and data flows within the system.

Sources: [ggml/include/ggml.h:1-175](), [src/whisper.cpp:1-221]()

---

## Core Concepts

| Term | Definition | Key Code Pointers |
| :--- | :--- | :--- |
| **GGML** | The core tensor library providing the computational foundation, memory management, and graph execution. | [ggml/include/ggml.h:1-30]() |
| **Computation Graph** | A directed acyclic graph (DAG) where nodes represent tensor operations (`ggml_tensor`) and edges represent data dependencies. | [ggml/include/ggml.h:27-30](), [ggml/src/ggml.c:57-70]() |
| **Context (`ggml_context`)** | A container for managing memory and tensor allocations. It tracks used memory and holds the state for a set of operations. | [ggml/include/ggml.h:35-43](), [ggml/src/ggml.c:1-42]() |
| **Quantization** | The process of reducing the precision of model weights (e.g., from F32 to lower-bit formats) to reduce memory footprint and increase speed. | [ggml/src/ggml-cpu/ggml-cpu.c:215-240]() |

Sources: [ggml/include/ggml.h:1-175](), [ggml/src/ggml.c:57-70](), [ggml/src/ggml-cpu/ggml-cpu.c:215-240]()

---

## Architecture and Data Flow

The following diagram bridges natural language concepts of speech recognition to specific code entities that handle data flow from raw audio buffers to model contexts and graph execution.

### Transcription Pipeline Mapping

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        Audio["Raw-Audio-PCM"]
        Model["Whisper-Model-Weights"]
        Output["Text-Transcription"]
    end

    subgraph "Code-Entity-Space"
        Audio -->|pcm_s16le| W_Ctx["whisper_context"]
        Model -->|GGUF-Load| W_Ctx
        W_Ctx -->|whisper_set_f32| Graph["ggml_cgraph"]
        Graph -->|ggml_backend_graph_compute| Backend["ggml_backend_t"]
        Backend -->|Result-Tensors| Output
    end
```

Sources: [src/whisper.cpp:1-221](), [ggml/include/ggml.h:61-75](), [ggml/include/ggml-backend.h:74-106]()

---

## Hardware Acceleration & Backends

`whisper.cpp` uses a pluggable backend system to abstract hardware execution across CPUs, GPUs, and remote nodes.

### Backend Terms

*   **`ggml_backend`**: An interface that abstracts hardware-specific execution streams and memory buffers [ggml/include/ggml-backend.h:74-113]().
*   **`ggml_backend_sched`**: A scheduler responsible for splitting computation graphs across multiple backends or devices [src/whisper.cpp:194-217]().
*   **RPC Backend**: A distributed backend transport layer allowing graph execution over network sockets [ggml/src/ggml-rpc/ggml-rpc.cpp:38-82]().

### Hardware Backend Mapping

```mermaid
graph LR
    subgraph "Natural-Language-Space"
        InferenceReq["User-Inference-Request"]
        DeviceTarget["Target-Hardware-Device"]
    end

    subgraph "Code-Entity-Space"
        InferenceReq --> Sched["ggml_backend_sched"]
        Sched --> DevCPU["ggml_backend_dev_t-CPU"]
        Sched --> DevRPC["ggml_backend_rpc_device_context"]
        DevCPU --> OpCPU["ggml_compute_forward_dup"]
        DevRPC --> NetMsg["send_msg-or-recv_msg"]
    end
```

Sources: [src/whisper.cpp:194-217](), [ggml/src/ggml-cpu/ops.cpp:15-44](), [ggml/src/ggml-rpc/ggml-rpc.cpp:216-266]()

---

## Quantization Formats

The codebase supports several quantization schemes, defined by block structures and scaling factors.

| Format | Implementation | Description |
| :--- | :--- | :--- |
| **Q1_0** | [ggml/src/ggml-cpu/ggml-cpu.c:228-233]() | 1-bit quantization of weight blocks with absolute mean scaling. |
| **Q2_0** | [ggml/src/ggml-cpu/ggml-cpu.c:234-239]() | 2-bit quantization encoding values into stepped levels across blocks. |
| **Q4_0** | [ggml/src/ggml-cpu/ggml-cpu.c:240-245]() | Standard 4-bit quantization with range scaling. |
| **Q8_0** | [ggml/src/ggml-cpu/ggml-cpu.c:215-221]() | 8-bit quantization used frequently for intermediate activations and compute buffers. |

Sources: [ggml/src/ggml-cpu/ggml-cpu.c:215-245]()

---

## Technical Jargon & Abbreviations

*   **`ne` (Number of Elements)**: Array in `ggml_tensor` representing dimensions (e.g., `ne[0]` is width, `ne[1]` is height) [ggml/include/ggml.h:125-127]().
*   **`nb` (Number of Bytes)**: Array in `ggml_tensor` representing the stride (bytes between elements in each dimension) [ggml/include/ggml.h:125-127]().
*   **`f16` / `f32` / `bf16`**: Half-precision, Single-precision, and Brain Floating Point formats [src/whisper.cpp:66-88]().
*   **`VAD` (Voice Activity Detection)**: Logic to detect if a segment of audio contains speech [tests/test-vad.cpp:1-20]().
*   **`tallocr` (Tensor Allocator)**: Sequential linear buffer allocator for static tensor graphs [ggml/src/ggml-alloc.c:61-92]().
*   **`dyn_tallocr` (Dynamic Tensor Allocator)**: Reusable memory block allocator managing free blocks and chunks for computation graphs [ggml/src/ggml-alloc.c:94-178]().

Sources: [ggml/include/ggml.h:112-146](), [ggml/src/ggml-alloc.c:61-178](), [src/whisper.cpp:66-88]()