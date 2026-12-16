<!-- source: DeepWiki mcp.deepwiki.com · repo tile-ai/tilelang · page 8 Hardware Backends · fetched 2026-11-17 -->

# Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tilelang/backend/README.md](tilelang/backend/README.md)
- [tilelang/backend/__init__.py](tilelang/backend/__init__.py)
- [tilelang/backend/device_codegen.py](tilelang/backend/device_codegen.py)
- [tilelang/backend/host_codegen.py](tilelang/backend/host_codegen.py)
- [tilelang/backend/pass_pipeline/pipeline.py](tilelang/backend/pass_pipeline/pipeline.py)
- [tilelang/cpu/__init__.py](tilelang/cpu/__init__.py)
- [tilelang/cpu/codegen.py](tilelang/cpu/codegen.py)
- [tilelang/cuda/__init__.py](tilelang/cuda/__init__.py)
- [tilelang/cuda/codegen.py](tilelang/cuda/codegen.py)
- [tilelang/metal/__init__.py](tilelang/metal/__init__.py)
- [tilelang/metal/codegen.py](tilelang/metal/codegen.py)
- [tilelang/rocm/__init__.py](tilelang/rocm/__init__.py)

</details>



## Purpose and Scope

This page provides a high-level overview of TileLang's hardware backend architecture. TileLang treats each hardware target backend as a vertical compiler slice, managing the target-specific language dialect, IR pass pipelines, and host/device code generation [tilelang/backend/README.md:3-22](). This separation keeps the frontend and core compiler infrastructure backend-neutral.

A hardware backend converts TileLang’s high-level IR and primitives—such as `T.gemm`, `T.copy`, and `T.reduce_*`—into optimized, target-specific code. The generated device and host code is then passed to a reusable execution backend responsible for building, loading, and running kernels [tilelang/backend/README.md:23-67]().

Each target backend defines:

- A **language dialect** that may extend TileLang with hardware-specific intrinsics and operations [tilelang/backend/README.md:18-18]().
- A **BackendContext** that binds target and host targets, execution backend selection, and context state [tilelang/backend/README.md:56-60]().
- A **pass pipeline** transforming TileLang IR via target-specific legalizations and optimizations [tilelang/backend/README.md:20-20]().
- **Host and device code generation** producing compilable source or runtime modules [tilelang/backend/README.md:21-21]().
- A declaration of compatible **shared execution backends** used at runtime to build and launch kernels [tilelang/backend/README.md:23-27]().

This parent page links to specialized child pages detailing each supported hardware backend and the shared backend infrastructure for extensibility.

Sources: [tilelang/backend/README.md:1-171]()

---

## Supported Hardware Backends

TileLang supports multiple hardware targets via modular backend packages that declare their `BackendModule` manifests and implement backend-specific dialects, pipelines, and codegen [tilelang/backend/README.md:87-150]().

| Backend | Target Kind(s) | Key Features | Primary Locations |
| :--- | :--- | :--- | :--- |
| **NVIDIA CUDA** | `"cuda"` | TMA, WGMMA, FP8/FP4, `cp.async`, SM100 support | `tilelang/cuda/`, `src/cuda/` |
| **AMD ROCm/HIP** | `"hip"` | MFMA, ROCWMMA, FP8, ROCm-specific optimizations | `tilelang/rocm/`, `src/rocm/` |
| **Metal and CPU** | `"metal"`, `"llvm"`, `"c"` | Metal shader generation, CPU/LLVM native codegen, WebGPU experimental | `tilelang/metal/`, `tilelang/cpu/`, `src/metal/`, `src/cpu/` |
| **CuTeDSL** | `"cutedsl"` (variant of CUDA) | Python CuTe library codegen as alternative CUDA backend | `tilelang/cuda/`, `tilelang/jit/` |
| **Huawei Ascend NPU** | `"ascend"` | NPU codegen, torch_npu interop, auto-scheduling, testing suite | `tilelang/ascend/`, `src/ascend/` |

Each backend includes code to detect and normalize its target, configure a pass pipeline, and produce device and host code artifacts. Backend manifests declare which shared execution modes they support, typically including `tvm_ffi`, `nvrtc`, `cython`, or others [tilelang/backend/README.md:142-165]().

Sources: [tilelang/backend/README.md:87-165]()

---

## Backend Context Resolution and Dispatch

TileLang uses a unified context creation mechanism for backend selection and pipeline binding [tilelang/backend/README.md:140-155](). Given a user target string, `create_backend_context()` normalizes the target and host, selects the appropriate `BackendModule` manifest, and determines the execution backend following declared preferences [tilelang/backend/README.md:142-165]().

Diagram: Backend Resolution and Context Binding
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserTarget["User Target String <br/>(e.g. 'cuda', 'hip', 'cutedsl')"]
        Resolution["Backend Selection Logic"]
    end

    subgraph "Code_Entity_Space"
        create_context["create_backend_context()<br/>(tilelang/backend/__init__.py)"]
        context_obj["BackendContext Object<br/>(tilelang/backend/__init__.py)"]
        module_obj["BackendModule Manifest<br/>(tilelang/backend/__init__.py)"]
        CUDA_BM["tilelang.cuda.backend.BACKEND"]
        CUTEDSL_BM["tilelang.cuda.cutedsl_backend.BACKEND"]
        HIP_BM["tilelang.rocm.backend.BACKEND"]
        METAL_BM["tilelang.metal.backend.BACKEND"]
        CPU_BM["tilelang.cpu.backend.BACKEND"]
    end

    UserTarget --> create_context
    create_context --> context_obj
    context_obj -- "module" --> module_obj
    module_obj -- "name='cuda'" --> CUDA_BM
    module_obj -- "name='cutedsl'" --> CUTEDSL_BM
    module_obj -- "name='hip'" --> HIP_BM
    module_obj -- "name='metal'" --> METAL_BM
    module_obj -- "name='cpu'" --> CPU_BM
```

Sources: [tilelang/backend/README.md:142-165](), [tilelang/backend/__init__.py:5-12]()

---

## NVIDIA CUDA Backend

The NVIDIA CUDA backend is TileLang's primary GPU accelerator target, specializing in generating CUDA C++ code for NVIDIA GPUs [tilelang/cuda/codegen.py:1-19]().

It supports advanced hardware features including:

- Tensor Memory Accelerator (TMA) for efficient memory coalescing
- Warp GEMM Matrix Multiply-Accumulate (WGMMA) instructions
- Low-precision formats (FP8, FP4) and blockscaled GEMM
- Asynchronous `cp.async` tensor copies
- Support up to SM100 (Blackwell) architecture

The backend manifest, `tilelang.cuda.backend.BACKEND`, declares its target kind `"cuda"`, pass pipelines, code generators, and execution backends such as `tvm_ffi` and `nvrtc` [tilelang/backend/README.md:103-118]().

For comprehensive details, see the dedicated NVIDIA CUDA Backend page [#8.1].

Sources: [tilelang/cuda/codegen.py:1-19](), [tilelang/backend/README.md:103-118]()

---

## AMD ROCm/HIP Backend

The ROCm backend targets AMD GPUs using the HIP API and supports AMD-specific instructions like MFMA and ROCWMMA [tilelang/rocm/__init__.py:1-4]().

This backend provides:

- HIP C++ code generation and integration using `hipcc`
- ROCm-specific IR passes and intrinsic legalization
- Support for FP8 formats and matrix multiply instructions optimized for AMD architectures

It registers under the `"hip"` target kind with its own `BackendModule` and compatible execution backends such as `tvm_ffi` and `cython` [tilelang/backend/README.md:23-27]().

For further exploration, see the AMD ROCm/HIP Backend documentation [#8.2].

Sources: [tilelang/rocm/__init__.py:1-4](), [tilelang/backend/README.md:87-95]()

---

## Metal and CPU Backends

TileLang supports Apple Silicon and CPU execution via the Metal and CPU backends [tilelang/metal/__init__.py:1-6](), [tilelang/cpu/__init__.py:1-3]().

- The **Metal backend** generates Metal Shading Language (MSL) kernels suitable for Apple GPUs. It supports accelerating workloads on macOS/iOS devices [tilelang/metal/codegen.py:1-16]().
- The **CPU backend** emits LLVM IR or plain C code for CPU execution with SIMD vectorization capabilities. It supports traditional CPU targets using TVM’s `"llvm"` or `"c"` target kinds [tilelang/cpu/codegen.py:1-6]().

Additionally, there is an **experimental WebGPU backend** for web-based GPU execution using `tvm_ffi` [tilelang/backend/README.md:94-95](). These backends declare compatible execution backends like `tvm_ffi`, `cython`, and `torch`.

See the Metal and CPU Backends page [#8.3] for technical specifics.

Sources: [tilelang/cpu/codegen.py:1-6](), [tilelang/metal/codegen.py:1-16](), [tilelang/backend/README.md:87-95]()

---

## CuTeDSL Backend

CuTeDSL is a CUDA-compatible variant backend that generates Python code using the CuTe (CUTLASS Tensor Expression) DSL for NVIDIA GPUs [tilelang/cuda/codegen.py:8-19]().

Key details:

- Shares the `"cuda"` target kind and code pipeline with the native CUDA backend [tilelang/cuda/codegen.py:8-14]().
- Provides alternative device codegen output in Python rather than CUDA C++ [tilelang/cuda/codegen.py:18-19]().
- Declares execution backend compatibility exclusive to `cutedsl` [tilelang/backend/README.md:65-67]().
- Useful for integration with Python-based runtime systems leveraging CuTe.

Its manifest explicitly reuses the CUDA pipeline [tilelang/backend/README.md:134-138]().

For detailed implementation and codegen, refer to the CuTeDSL Backend documentation [#8.4].

Sources: [tilelang/cuda/codegen.py:8-19](), [tilelang/backend/README.md:134-138]()

---

## Huawei Ascend NPU Backend

The Ascend backend targets Huawei's Ascend NPU architecture, providing specialized codegen, passes, and tooling [tilelang/backend/README.md:87-95]().

Features include:

- Dedicated codegen in `src/ascend/` with op and transform passes
- A Python compilation pipeline integration under `tilelang/ascend/`
- Torch NPU interoperability and exchange mechanisms
- Auto-scheduling capabilities targeting Ascend hardware
- Testing suite in `testing/ascend/`
- Connections to AI agent skills under `.agents/skills/tilelang-ascend/`

For implementation details, see the Huawei Ascend NPU Backend page [#8.5].

Sources: [tilelang/backend/README.md:87-95]()

---

## Backend Module Abstraction and Extensibility

TileLang employs a pluggable backend registration model centered around the `BackendModule` manifest type [tilelang/backend/README.md:97-140]().

Each backend module declares:

- Backend name and owned target kinds [tilelang/backend/README.md:103-106]()
- Predicate functions for variant selection if sharing target kinds [tilelang/backend/README.md:107-108]()
- Pass pipelines for IR lowering and legalization [tilelang/backend/README.md:109-109]()
- Device and host code generators with hooks [tilelang/backend/README.md:110-111]()
- Compatible execution backend specifications (`ExecutionBackendSpec`) [tilelang/backend/README.md:112-115]()
- FFI callbacks for validation, compilation integration, or native interop [tilelang/backend/README.md:116-116]()

This modular design allows new targets or device codegen variants (e.g., CuTeDSL) to reuse common pipelines or execution backends while maintaining explicit separation [tilelang/backend/README.md:134-138]().

The shared backend infrastructure includes a registry (`register_backend()`), context preparation (`create_backend_context()`), and helpers to resolve and use the appropriate backend at compile time [tilelang/backend/README.md:130-154]().

For deep details, see the Backend Module Abstraction page [#8.6].

Sources: [tilelang/backend/README.md:97-140](), [tilelang/backend/__init__.py:5-12]()

---

## Target Code Generation Dispatch Flow

To map high-level TileLang programs to target-specific code, TileLang routes lowered IR to the appropriate device code generator after target resolution [tilelang/backend/README.md:45-54]().

Diagram: Target Code Generation Routing
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        TileLangCode["TileLang DSL Kernel"]
        TargetChoice["Target Kind (e.g. 'cuda', 'hip', 'metal', 'llvm')"]
    end

    subgraph "Code_Entity_Space"
        detect_target["auto_detect_target()<br/>(tilelang/backend/__init__.py)"]
        cuda_codegen["build_cuda (DeviceCodegen)<br/>(tilelang/cuda/codegen.py)"]
        hip_codegen["build_hip (DeviceCodegen)<br/>(tilelang/rocm/__init__.py)"]
        metal_codegen["build_metal (DeviceCodegen)<br/>(tilelang/metal/codegen.py)"]
        cpu_codegen["build_llvm / build_c (DeviceCodegen)<br/>(tilelang/cpu/codegen.py)"]
    end

    TileLangCode --> TargetChoice
    TargetChoice --> detect_target
    detect_target -- "cuda" --> cuda_codegen
    detect_target -- "hip" --> hip_codegen
    detect_target -- "metal" --> metal_codegen
    detect_target -- "llvm" --> cpu_codegen
    detect_target -- "c" --> cpu_codegen
```

Sources: [tilelang/backend/__init__.py:13-18](), [tilelang/cuda/codegen.py:16-19](), [tilelang/metal/codegen.py:9-10](), [tilelang/cpu/codegen.py:5-6]()

---

For detailed backend-specific technical information and integration workflows, see the following child pages:

- [NVIDIA CUDA Backend](#8.1)
- [AMD ROCm/HIP Backend](#8.2)
- [Metal and CPU Backends](#8.3)
- [CuTeDSL Backend](#8.4)
- [Huawei Ascend NPU Backend](#8.5)
- [Backend Module Abstraction](#8.6)

---

