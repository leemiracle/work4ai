<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page Metal Backend · fetched 2026-11-19 -->

# Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-metal/CMakeLists.txt](ggml/src/ggml-metal/CMakeLists.txt)
- [ggml/src/ggml-metal/ggml-metal-common.cpp](ggml/src/ggml-metal/ggml-metal-common.cpp)
- [ggml/src/ggml-metal/ggml-metal-common.h](ggml/src/ggml-metal/ggml-metal-common.h)
- [ggml/src/ggml-metal/ggml-metal-context.h](ggml/src/ggml-metal/ggml-metal-context.h)
- [ggml/src/ggml-metal/ggml-metal-context.m](ggml/src/ggml-metal/ggml-metal-context.m)
- [ggml/src/ggml-metal/ggml-metal-device.cpp](ggml/src/ggml-metal/ggml-metal-device.cpp)
- [ggml/src/ggml-metal/ggml-metal-device.h](ggml/src/ggml-metal/ggml-metal-device.h)
- [ggml/src/ggml-metal/ggml-metal-device.m](ggml/src/ggml-metal/ggml-metal-device.m)
- [ggml/src/ggml-metal/ggml-metal-fusion.cpp](ggml/src/ggml-metal/ggml-metal-fusion.cpp)
- [ggml/src/ggml-metal/ggml-metal-fusion.h](ggml/src/ggml-metal/ggml-metal-fusion.h)
- [ggml/src/ggml-metal/ggml-metal-impl.h](ggml/src/ggml-metal/ggml-metal-impl.h)
- [ggml/src/ggml-metal/ggml-metal-ops.cpp](ggml/src/ggml-metal/ggml-metal-ops.cpp)
- [ggml/src/ggml-metal/ggml-metal-ops.h](ggml/src/ggml-metal/ggml-metal-ops.h)
- [ggml/src/ggml-metal/ggml-metal-tuning.cpp](ggml/src/ggml-metal/ggml-metal-tuning.cpp)
- [ggml/src/ggml-metal/ggml-metal-tuning.h](ggml/src/ggml-metal/ggml-metal-tuning.h)
- [ggml/src/ggml-metal/ggml-metal.cpp](ggml/src/ggml-metal/ggml-metal.cpp)
- [ggml/src/ggml-metal/kernels/binbcast.metal](ggml/src/ggml-metal/kernels/binbcast.metal)
- [ggml/src/ggml-metal/kernels/common.h](ggml/src/ggml-metal/kernels/common.h)
- [ggml/src/ggml-metal/kernels/conv.metal](ggml/src/ggml-metal/kernels/conv.metal)
- [ggml/src/ggml-metal/kernels/dequantize.h](ggml/src/ggml-metal/kernels/dequantize.h)
- [ggml/src/ggml-metal/kernels/fa_common.metal](ggml/src/ggml-metal/kernels/fa_common.metal)
- [ggml/src/ggml-metal/kernels/fa_f16.metal](ggml/src/ggml-metal/kernels/fa_f16.metal)
- [ggml/src/ggml-metal/kernels/fa_f32.metal](ggml/src/ggml-metal/kernels/fa_f32.metal)
- [ggml/src/ggml-metal/kernels/fa_q4_0.metal](ggml/src/ggml-metal/kernels/fa_q4_0.metal)
- [ggml/src/ggml-metal/kernels/fa_q4_1.metal](ggml/src/ggml-metal/kernels/fa_q4_1.metal)
- [ggml/src/ggml-metal/kernels/fa_q5_0.metal](ggml/src/ggml-metal/kernels/fa_q5_0.metal)
- [ggml/src/ggml-metal/kernels/misc.metal](ggml/src/ggml-metal/kernels/misc.metal)
- [ggml/src/ggml-metal/kernels/mul_mm.metal](ggml/src/ggml-metal/kernels/mul_mm.metal)
- [models/convert-whisper-to-coreml.py](models/convert-whisper-to-coreml.py)
- [models/generate-coreml-interface.sh](models/generate-coreml-interface.sh)
- [models/generate-coreml-model.sh](models/generate-coreml-model.sh)
- [src/coreml/whisper-compat.h](src/coreml/whisper-compat.h)
- [src/coreml/whisper-compat.m](src/coreml/whisper-compat.m)
- [src/coreml/whisper-decoder-impl.h](src/coreml/whisper-decoder-impl.h)
- [src/coreml/whisper-decoder-impl.m](src/coreml/whisper-decoder-impl.m)
- [src/coreml/whisper-encoder-impl.h](src/coreml/whisper-encoder-impl.h)
- [src/coreml/whisper-encoder-impl.m](src/coreml/whisper-encoder-impl.m)

</details>



The Metal backend provides high-performance GPU acceleration for GGML operations on Apple hardware (macOS and iOS) using Apple's Metal framework. It implements the GGML backend interface with optimized compute kernels for tensor operations on Apple Silicon and AMD GPUs, and integrates with CoreML and the Apple Neural Engine (ANE) for specialized model components.

## Architecture Overview

The Metal backend is organized into several specialized layers managing device initialization, shader libraries, pipeline compilation, command encoding, and memory management.

**Metal Backend Architecture**
```mermaid
graph TB
    subgraph "Backend Interface Layer"
        BackendReg["ggml_backend_reg"]
        BackendDev["ggml_backend_device"]
        BackendImpl["ggml_backend"]
    end
    
    subgraph "Device Management Layer"
        Device["ggml_metal_device_t"]
        MTLDevice["id<MTLDevice>"]
        MTLQueue["id<MTLCommandQueue>"]
        Props["ggml_metal_device_props"]
    end
    
    subgraph "Library and Pipeline Layer"
        Library["ggml_metal_library_t"]
        MTLLibrary["id<MTLLibrary>"]
        Pipelines["ggml_metal_pipelines_t"]
        Pipeline["ggml_metal_pipeline_t"]
    end
    
    subgraph "Execution Context Layer"
        Context["ggml_metal_t"]
        CmdBufs["ggml_metal_command_buffer"]
        Encoder["ggml_metal_encoder_t"]
    end
    
    subgraph "Operation Layer"
        OpContext["ggml_metal_op_t"]
        OpFunctions["ggml_metal_op_*"]
        Shaders["kernels/*.metal"]
    end
    
    subgraph "Memory Layer"
        BufferType["ggml_backend_buffer_type"]
        Buffer["ggml_metal_buffer_t"]
        MTLBuffer["id<MTLBuffer>"]
    end
    
    BackendReg --> BackendDev
    BackendDev --> BackendImpl
    BackendImpl --> Context
    BackendImpl --> BufferType
    
    Context --> Device
    Context --> Library
    Context --> CmdBufs
    
    Device --> MTLDevice
    Device --> MTLQueue
    Device --> Props
    Device --> Library
    
    Library --> MTLLibrary
    Library --> Pipelines
    Pipelines --> Pipeline
    
    CmdBufs --> Encoder
    Encoder --> OpContext
    OpContext --> OpFunctions
    OpFunctions --> Pipeline
    Pipeline --> Shaders
    
    BufferType --> Buffer
    Buffer --> MTLBuffer
```
Sources: [ggml/src/ggml-metal/ggml-metal.cpp:1-181](), [ggml/src/ggml-metal/ggml-metal-device.m:1-201](), [ggml/src/ggml-metal/ggml-metal-device.h:1-132](), [ggml/src/ggml-metal/ggml-metal-context.m:1-198]()

## Device Management

The Metal backend uses a singleton device pattern managed via `ggml_metal_device_get()`. The device encapsulates the underlying Metal device handle, command queue, compiled shader libraries, and hardware properties.

### Device Initialization and Code Entity Mapping

**Device Initialization and Library Loading Flow**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserGet["Get Metal Device Singleton"]
        InitLib["Load and Index Shader Libraries"]
    end

    subgraph "Code Entity Space"
        GetDev["ggml_metal_device_get"] --> InitDev["ggml_metal_device_init"]
        InitDev --> CreateDef["MTLCreateSystemDefaultDevice"]
        CreateDef --> NewQueue["newCommandQueue"]
        NewQueue --> InitLibrary["ggml_metal_library_init"]
        InitLibrary --> CompileLibs["Compile per-kind libraries"]
        CompileLibs --> BuildIdx["ggml_metal_library_build_index"]
    end

    UserGet --> GetDev
    InitLib --> InitLibrary
```
Sources: [ggml/src/ggml-metal/ggml-metal-device.cpp:21-28](), [ggml/src/ggml-metal/ggml-metal-device.m:106-197]()

## Shader Library and Pipeline Management

The Metal backend compiles and caches compute pipelines from Metal Shading Language (MSL) source files. Pipelines are cached in an `std::unordered_map` and retrieved or compiled on demand.

### Library Loading Strategy and Partitioning

The backend defines per-kind metal libraries using the `GGML_METAL_LIBS` macro in [ggml/src/ggml-metal/ggml-metal-device.m:112-148](). These partition kernels into modular compilation units (e.g., `fa_f16`, `mul_mv`, `quantize`, `softmax`, `norm`, `unary`, `ssm`).

**Library Loading Strategy**
```mermaid
graph TB
    Init["ggml_metal_library_init"] --> CheckEmbed{"GGML_METAL_EMBED_LIBRARY?"}
    
    CheckEmbed -->|Yes| EmbedSrc["Load from embedded source<br/>ggml_metallib_start/end"]
    CheckEmbed -->|No| CheckBundle["Search for default.metallib"]
    
    CheckBundle --> TryBundle["Try NSBundle pathForResource"]
    TryBundle --> CheckBundleSuccess{"Found?"}
    CheckBundleSuccess -->|Yes| LoadPrecompiled["newLibraryWithURL"]
    CheckBundleSuccess -->|No| TryBinary["Try binary directory"]
    
    TryBinary --> CheckBinarySuccess{"Found?"}
    CheckBinarySuccess -->|Yes| LoadPrecompiled
    CheckBinarySuccess -->|No| LoadSource["Load ggml-metal.metal source"]
    
    EmbedSrc --> CompileSrc["Compile source with options"]
    LoadSource --> CompileSrc
    LoadPrecompiled --> CreateLib["Create ggml_metal_library_t"]
    CompileSrc --> CreateLib
    
    CreateLib --> InitPipelines["ggml_metal_pipelines_init"]
    InitPipelines --> Return["Return library"]
```
Sources: [ggml/src/ggml-metal/ggml-metal-device.m:106-197](), [ggml/src/ggml-metal/CMakeLists.txt:77-144]()

### Pipeline Caching

Pipeline states (`id<MTLComputePipelineState>`) are managed through cache helpers:
- `ggml_metal_pipelines_init()` initializes the pipeline map [ggml/src/ggml-metal/ggml-metal-device.cpp:34-38]().
- `ggml_metal_pipelines_add()` stores compiled pipelines [ggml/src/ggml-metal/ggml-metal-device.cpp:52-54]().
- `ggml_metal_pipelines_get()` retrieves pipelines by name [ggml/src/ggml-metal/ggml-metal-device.cpp:56-62]().
- `ggml_metal_library_compile_pipeline()` compiles pipelines with optional `MTLFunctionConstantValues` [ggml/src/ggml-metal/ggml-metal-device.h:107-108]().

Sources: [ggml/src/ggml-metal/ggml-metal-device.m:106-197](), [ggml/src/ggml-metal/ggml-metal-device.cpp:30-62]()

## Implementation of Operations

GGML operations are mapped to Metal compute kernels and encoded via `ggml_metal_op` structs [ggml/src/ggml-metal/ggml-metal-ops.cpp:34-125]().

### Operation Encoding and Code Entity Mapping

**Operation Encoding and Execution Flow**
```mermaid
graph TB
    subgraph "Natural Language Space"
        StartEnc["Initialize Operation Encoder"]
        CheckConc["Verify Memory Concurrency"]
        DispatchKernel["Dispatch Kernel to GPU"]
    end

    subgraph "Code Entity Space"
        InitOp["ggml_metal_op_init"] --> EncImpl["ggml_metal_op_encode_impl"]
        EncImpl --> CheckRng["ggml_metal_op_concurrency_check"]
        CheckRng -->|Conflict| ResetRng["ggml_metal_op_concurrency_reset"]
        EncImpl --> SpecificOp["ggml_metal_op_flash_attn_ext / mul_mat / unary"]
        SpecificOp --> SetPipe["ggml_metal_encoder_set_pipeline"]
        SetPipe --> Disp["ggml_metal_encoder_dispatch_threadgroups"]
    end

    StartEnc --> InitOp
    CheckConc --> CheckRng
    DispatchKernel --> Disp
```
Sources: [ggml/src/ggml-metal/ggml-metal-ops.cpp:127-186](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:187-226]()

### Concurrency and Memory Barriers

To maximize parallelism, nodes without data hazards execute concurrently. When a memory hazard is detected, a synchronization barrier is inserted:
- `ggml_metal_op_concurrency_check()` validates non-overlapping tensor ranges [ggml/src/ggml-metal/ggml-metal-ops.cpp:171-177]().
- `ggml_metal_encoder_memory_barrier()` issues a Metal threadgroup memory/device barrier [ggml/src/ggml-metal/ggml-metal-device.m:374-380]() (referenced from header API).
- `ggml_mem_ranges_add()` tracks buffer access regions [ggml/src/ggml-metal/ggml-metal-common.cpp:169-173]().

Sources: [ggml/src/ggml-metal/ggml-metal-ops.cpp:159-186](), [ggml/src/ggml-metal/ggml-metal-common.cpp:135-187]()

## Kernel Tuning

Kernel execution parameters (such as SIMD group counts, threadgroup memory allocation, and Flash Attention bucket dimensions) are tuned per device architecture in `ggml-metal-tuning.cpp` and `ggml-metal-tuning.h`.
- `fa_vec_ne11_bucket()` maps sequence length `ne11` to optimized lookup buckets [ggml/src/ggml-metal/ggml-metal-tuning.cpp:9-16]().
- `fa_vec_ne01_bucket()` maps source tensor dimension `ne01` [ggml/src/ggml-metal/ggml-metal-tuning.cpp:18-25]().
- `fa_vec_baseline_cfg()` provides fallback configurations for custom tensor dimensions [ggml/src/ggml-metal/ggml-metal-tuning.cpp:64-66]().

Sources: [ggml/src/ggml-metal/ggml-metal-tuning.cpp:1-66](), [ggml/src/ggml-metal/ggml-metal-tuning.h]()

## CoreML Integration and Neural Engine

Whisper.cpp includes Python conversion scripts to target CoreML and execute models on the Apple Neural Engine (ANE).

### Model Conversion

The script `models/convert-whisper-to-coreml.py` transforms PyTorch Whisper architectures into CoreML packages:
- `LayerNormANE` adjusts layer normalization for ANE compatibility [models/convert-whisper-to-coreml.py:53-59]().
- `MultiHeadAttentionANE` maps `nn.Linear` layers to 1x1 `nn.Conv2d` layers to satisfy ANE tensor layout requirements [models/convert-whisper-to-coreml.py:60-90]().
- `AudioEncoderANE` orchestrates the ANE-optimized audio feature encoder [models/convert-whisper-to-coreml.py:138-167]().

Sources: [models/convert-whisper-to-coreml.py:1-173]()

## Shader Implementation (MSL)

Metal Shading Language kernels handle low-level device operations. Threadgroup dimensions and parameters are configured in `ggml-metal-impl.h` (e.g., `SZ_SIMDGROUP` set to `16`, and op-specific threadgroup sizes like `OP_SSM_SCAN_SSD_CS` set to `64`) [ggml/src/ggml-metal/ggml-metal-impl.h:8-182]().

Sources: [ggml/src/ggml-metal/ggml-metal-impl.h:1-243](), [ggml/src/ggml-metal/CMakeLists.txt:39-75]()

---

