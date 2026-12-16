<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-cpu.h](ggml/include/ggml-cpu.h)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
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



This wiki page explains the overall system architecture of whisper.cpp, detailing how whisper.cpp layers on top of the GGML tensor library and how its pluggable backend system enables efficient hardware acceleration across diverse computing platforms [ggml/include/ggml.h:11-31](), [src/whisper.cpp:1-21](). 

For deep technical details, refer to the following child pages:
- [Core Transcription Pipeline](#2.1)
- [GGML Foundation](#2.2)
- [Backend System](#2.3)
- [Hardware Acceleration](#2.4)
- [Parakeet Model Support](#2.5)

---

## 1. Overview and Three-Layer Architecture

whisper.cpp uses a modular three-layer architecture that cleanly separates user applications, core speech recognition algorithms, and low-level tensor computation [ggml/include/ggml.h:11-31](). This layering allows the library to support multiple deployment targets—such as CLI tools, HTTP servers, and embedded bindings—while sharing a single optimized inference engine [src/whisper.cpp:1-21]().

### Title: Three-Layer System Architecture
```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer"]
        CLI["whisper-cli<br/>examples/cli/cli.cpp"]
        Server["whisper-server<br/>examples/server/server.cpp"]
        Stream["whisper-stream<br/>examples/stream/server.cpp"]
    end
    
    subgraph WhisperCore["Whisper Core Layer (src/whisper.cpp)"]
        WhisperAPI["whisper_context<br/>whisper_full() [include/whisper.h]"]
        ModelLoad["whisper_model_load()<br/>GGUF parser"]
        AudioEncode["log_mel_spectrogram_worker_thread()<br/>Audio preprocessing"]
        TextDecode["whisper_decode()<br/>Encoder-Decoder"]
    end
    
    subgraph GGMLFoundation["GGML Foundation Layer (ggml/)"]
        GGMLCore["struct ggml_context<br/>struct ggml_cgraph [ggml/include/ggml.h]"]
        BackendSched["ggml_backend_sched<br/>ggml-backend.cpp"]
        Backends["ggml_backend_t<br/>ggml_backend_cpu_init [ggml/include/ggml-cpu.h]"]
    end
    
    CLI --> WhisperAPI
    Server --> WhisperAPI
    Stream --> WhisperAPI
    
    WhisperAPI --> ModelLoad
    WhisperAPI --> AudioEncode
    WhisperAPI --> TextDecode
    
    ModelLoad --> GGMLCore
    AudioEncode --> GGMLCore
    TextDecode --> GGMLCore
    
    GGMLCore --> BackendSched
    BackendSched --> Backends
```

### Layer Responsibilities

| Layer | Primary Responsibilities | Key Code Entities & Structures |
| :--- | :--- | :--- |
| **Application Layer** | User interfaces, audio capture, streaming, network APIs | `whisper_params`, HTTP request handlers, SDL audio loops |
| **Whisper Core** | Speech recognition pipelines, encoder/decoder flow, sampling | `whisper_context`, `whisper_state`, `whisper_model`, `src/whisper.cpp` |
| **GGML Foundation** | Tensor primitives, computation graph construction, hardware execution | `ggml_tensor`, `ggml_cgraph`, `ggml_backend_sched`, `ggml/src/ggml.c` |

Sources: [ggml/src/ggml.c:1-56](), [ggml/include/ggml.h:11-31](), [src/whisper.cpp:1-21]()

---

## 2. Core Transcription Pipeline

The Whisper Core layer (`src/whisper.cpp`) transforms raw PCM audio into transcribed text through a multi-stage pipeline. Audio is first converted into log-mel spectrogram features using parallel worker threads. The features are then processed by a transformer encoder, followed by an autoregressive decoder with beam search or greedy sampling strategies [src/whisper.cpp:1-150]().

For detailed documentation on audio preprocessing, the encoder-decoder architecture, Voice Activity Detection (VAD), and sampling routines, see [Core Transcription Pipeline](#2.1).

Sources: [src/whisper.cpp:1-221]()

---

## 3. GGML Foundation

The GGML tensor library provides the computational foundation for whisper.cpp. It implements multi-dimensional tensor representations (`struct ggml_tensor`), automatic memory management via custom contexts (`struct ggml_context`), and static computation graphs (`struct ggml_cgraph`) [ggml/include/ggml.h:32-130](). GGML allows defining neural network forward passes once and re-executing them efficiently without runtime memory allocation overhead.

### Title: GGML Tensor and Computation Graph Workflow
```mermaid
graph TB
    subgraph GGMLCore["GGML Core (ggml.h / ggml.c)"]
        Tensor["struct ggml_tensor<br/>{type, ne[], nb[], data, op} [ggml/include/ggml.h]"]
        Context["struct ggml_context<br/>{mem_buffer, objects} [ggml/include/ggml.h]"]
        CGraph["struct ggml_cgraph<br/>{nodes[], leafs[]} [ggml/include/ggml.h]"]
    end
    
    subgraph Execution["Graph Execution"]
        GraphBuild["ggml_build_forward_expand() [ggml/include/ggml.h]"]
        GraphCompute["ggml_graph_compute() [ggml/include/ggml-cpu.h]"]
    end
    
    Context -->|allocates| Tensor
    CGraph -->|contains| Tensor
    GraphBuild -->|builds| CGraph
    CGraph -->|computed by| GraphCompute
```

For detailed documentation on tensor operations, GGUF serialization, and graph memory management, see [GGML Foundation](#2.2).

Sources: [ggml/include/ggml.h:32-130](), [ggml/src/ggml.c:57-70]()

---

## 4. Backend System

The backend abstraction layer decouples tensor operations from specific hardware implementations [ggml/include/ggml-backend.h:24-31](). It defines a uniform device interface (`ggml_backend_dev_t`), stream-based execution contexts (`ggml_backend_t`), and typed memory buffers (`ggml_backend_buffer_t`) [ggml/src/ggml-backend.cpp:32-110]().

The backend scheduler (`ggml_backend_sched`) inspects computation graphs, partitions them, and dispatches sub-graphs across heterogeneous devices [ggml/src/ggml-backend.cpp:1-25]().

### Title: Backend Scheduler and Device Dispatch
```mermaid
graph LR
    subgraph Scheduler["Backend Scheduler"]
        Sched["ggml_backend_sched"]
        Alloc["ggml_gallocr"]
    end
    
    subgraph Devices["Backend Devices"]
        CPU["CPU Device<br/>ggml-cpu.cpp"]
        GPU["GPU Device<br/>CUDA / Metal / Vulkan"]
        RPC["Remote Device<br/>ggml-rpc.cpp"]
        Meta["Meta Device (Tensor Parallelism)<br/>ggml-backend-meta.cpp"]
    end
    
    Sched -->|splits graph| Alloc
    Alloc -->|allocates buffers| Devices
    Sched -->|dispatches to| CPU
    Sched -->|dispatches to| GPU
    Sched -->|dispatches to| RPC
    Sched -->|dispatches to| Meta
```

For details on buffer types, allocation strategies, and remote execution, see [Backend System](#2.3). For distributed and paravirtualized transports, see [Remote and Distributed Backends](#2.3.1).

Sources: [ggml/src/ggml-backend.cpp:32-216](), [ggml/src/ggml-backend-meta.cpp:54-120](), [ggml/src/ggml-rpc.cpp:211-244]()

---

## 5. Hardware Acceleration

To achieve real-time speech recognition performance, whisper.cpp integrates multiple hardware acceleration backends. Each backend implements vendor-specific kernels for matrix multiplication (`ggml_mul_mat`), attention mechanisms, and normalization layers [ggml/src/ggml-cpu/ggml-cpu.c:215-240]().

### Title: Hardware Acceleration Ecosystem
```mermaid
graph TB
    subgraph Acceleration["Hardware Acceleration Ecosystem"]
        CPU["CPU Backend<br/>AVX2 / NEON / SVE / RVV / AMX / KleidiAI"]
        CUDA["CUDA & HIP Backend<br/>MMQ / Flash Attention"]
        Metal["Metal Backend<br/>Apple Silicon MPS / CoreML"]
        Vulkan["Vulkan Backend<br/>Cross-platform SPIR-V"]
        Other["Other Backends<br/>SYCL / CANN / OpenCL / WebGPU / Hexagon"]
    end
    
    CPU -->|used by| WhisperCore
    CUDA -->|used by| WhisperCore
    Metal -->|used by| WhisperCore
    Vulkan -->|used by| WhisperCore
    Other -->|used by| WhisperCore
```

For an overview of platform-specific acceleration, see [Hardware Acceleration](#2.4). Detailed documentation for individual backends is available in their respective child pages:
- [Vulkan Backend](#2.4.1)
- [CUDA Backend](#2.4.2) (including [Flash Attention](#2.4.2.1))
- [Metal Backend](#2.4.3)
- [SYCL Backend](#2.4.4)
- [CANN Backend](#2.4.5)
- [OpenCL Backend](#2.4.6)
- [CPU Optimizations](#2.4.7)
- [WebGPU Backend](#2.4.8)
- [Hexagon and NPU Backends](#2.4.9)

Sources: [ggml/src/ggml-cpu/ggml-cpu.c:215-240](), [ggml/src/ggml-cpu/ggml-cpu.cpp:42-74]()

---

## 6. Parakeet Model Support

In addition to OpenAI's Whisper encoder-decoder architecture, whisper.cpp supports the alternative Parakeet TDT ASR model implementation (`src/parakeet.cpp`, `parakeet-arch.h`, `include/parakeet.h`). This alternative architecture uses connectionist temporal classification and token-and-duration transducer decoders optimized through GGML backends.

For details on the Parakeet pipeline, quantization tools, and test suites, see [Parakeet Model Support](#2.5).

Sources: [src/parakeet.cpp:1-50]()

---

