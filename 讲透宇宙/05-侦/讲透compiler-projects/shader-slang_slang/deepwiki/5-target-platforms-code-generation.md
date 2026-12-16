<!-- source: DeepWiki mcp.deepwiki.com · repo shader-slang/slang · page 5 Target Platforms & Code Generation · fetched 2026-11-19 -->

# Target Platforms & Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cuda-target.md](docs/cuda-target.md)
- [docs/shader-execution-reordering.md](docs/shader-execution-reordering.md)
- [docs/target-compatibility.md](docs/target-compatibility.md)
- [docs/user-guide/a4-02-reference-capability-atoms.md](docs/user-guide/a4-02-reference-capability-atoms.md)
- [prelude/slang-cpp-prelude.h](prelude/slang-cpp-prelude.h)
- [prelude/slang-cpp-scalar-intrinsics.h](prelude/slang-cpp-scalar-intrinsics.h)
- [prelude/slang-cuda-prelude.h](prelude/slang-cuda-prelude.h)
- [source/slang/slang-emit-cpp.cpp](source/slang/slang-emit-cpp.cpp)
- [source/slang/slang-emit-cpp.h](source/slang/slang-emit-cpp.h)
- [source/slang/slang-emit-cuda.cpp](source/slang/slang-emit-cuda.cpp)
- [source/slang/slang-emit-cuda.h](source/slang/slang-emit-cuda.h)
- [tests/cuda/optix-geometry-index.slang](tests/cuda/optix-geometry-index.slang)
- [tests/cuda/optix-intrinsics-comprehensive.slang](tests/cuda/optix-intrinsics-comprehensive.slang)
- [tests/diagnostics/cuda-half-texture-sample-grad.slang](tests/diagnostics/cuda-half-texture-sample-grad.slang)
- [tests/diagnostics/cuda-half-texture-sample-level.slang](tests/diagnostics/cuda-half-texture-sample-level.slang)
- [tests/diagnostics/cuda-sample-grad-unsupported-overloads.slang](tests/diagnostics/cuda-sample-grad-unsupported-overloads.slang)
- [tests/glsl-intrinsic/raytracing/ser-ext-triangle-vertex-positions-spirv.slang](tests/glsl-intrinsic/raytracing/ser-ext-triangle-vertex-positions-spirv.slang)
- [tests/hlsl-intrinsic/shader-execution-reordering/hit-object-get-object-ray.slang](tests/hlsl-intrinsic/shader-execution-reordering/hit-object-get-object-ray.slang)
- [tests/hlsl-intrinsic/shader-execution-reordering/hit-object-get-triangle-vertex-positions.slang](tests/hlsl-intrinsic/shader-execution-reordering/hit-object-get-triangle-vertex-positions.slang)
- [tests/hlsl-intrinsic/shader-execution-reordering/hit-object-invoke-2arg-spirv.slang](tests/hlsl-intrinsic/shader-execution-reordering/hit-object-invoke-2arg-spirv.slang)
- [tests/hlsl-intrinsic/texture-sample-grad-cuda.slang](tests/hlsl-intrinsic/texture-sample-grad-cuda.slang)

</details>



## Purpose and Scope

This parent page maps Slang’s target-platform and code-generation topics to their backend child pages. It summarizes the target families and how target choice relates to generated code and downstream compilation; backend implementation details belong in the child pages. The capability reference names targets including `cpp`, `cuda`, `glsl`, `hlsl`, `llvm`, `metal`, `slangvm`, `spirv`, and `wgsl`.[docs/user-guide/a4-02-reference-capability-atoms.md:17-52]()

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:17-52]()

## Supported Target Platforms

The target families include graphics and shading-language outputs, CPU-oriented targets, and intermediate or runtime formats. The compatibility reference compares selected features across D3D11, D3D12, Vulkan, CUDA, Metal, and CPU, and notes that OpenGL is not an officially supported target.[docs/target-compatibility.md:1-10]()

The table provides navigation rather than a complete support matrix. Capabilities, shader stages, and target versions are distinct concepts in Slang’s capability reference; actual feature availability can vary by target and version.[docs/user-guide/a4-02-reference-capability-atoms.md:17-56][docs/target-compatibility.md:9-10]()

| Target family | Examples | Child page |
|---|---|---|
| Vulkan and SPIR-V | `spirv` | [SPIR-V & Vulkan](#5.1) |
| DirectX | `hlsl`, DXIL/DXBC | [DXIL/DXBC & DirectX](#5.2) |
| C++ and CPU | `cpp`, `llvm` | [C++ & CPU Targets](#5.3) |
| NVIDIA GPU | `cuda` | [CUDA & NVRTC](#5.4) |
| PyTorch bindings | Generated C++ bindings | [PyTorch C++ Bindings](#5.5) |
| Apple and WebGPU languages | `metal`, `wgsl` | [Metal & WGSL](#5.6) |
| External toolchains | Downstream compilers | [Downstream Compiler Integration](#5.7) |
| WebAssembly | Emscripten and web bindings | [WebAssembly Target](#5.8) |

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:17-52][docs/target-compatibility.md:1-10]()

### From target names to code entities

The following map connects target names used in the capability reference to backend entities explicitly present in the supplied code. It shows the CUDA and C++ emitters; it is not a complete inventory of backend implementation classes.

**Target names and emitter entities**

```mermaid
flowchart LR
    cuda["cuda"] --> CUDASourceEmitter["CUDASourceEmitter"]
    CUDASourceEmitter --> CPPSourceEmitter["CPPSourceEmitter"]
    cpp["cpp"] --> CPPSourceEmitter
    CUDAExtensionTracker["CUDAExtensionTracker"] --> CUDASourceEmitter
```

`CUDASourceEmitter` derives from `CPPSourceEmitter`, and its extension tracker is obtained through the code-generation context.[source/slang/slang-emit-cuda.h:44-72] The capability reference identifies `cuda` and `cpp` as target names.[docs/user-guide/a4-02-reference-capability-atoms.md:21-28]()

Sources: [source/slang/slang-emit-cuda.h:44-72][docs/user-guide/a4-02-reference-capability-atoms.md:21-28]()

### Target selection and generated artifacts

CUDA illustrates how a target can name either source output or a compiled artifact: the CUDA target is `SLANG_CUDA_SOURCE`, PTX is `SLANG_PTX`, and NVRTC is identified as a pass-through compiler. The CUDA emitter also uses `CUDAExtensionTracker` to record requirements such as a minimum SM version.[docs/cuda-target.md:29-39][source/slang/slang-emit-cuda.h:10-35]()

**CUDA target names and compiler entities**

```mermaid
flowchart LR
    SLANG_CUDA_SOURCE["SLANG_CUDA_SOURCE"] --> CUDASourceEmitter["CUDASourceEmitter"]
    CUDASourceEmitter --> CUDA_source["CUDA source"]
    CUDA_source --> SLANG_PASS_THROUGH_NVRTC["SLANG_PASS_THROUGH_NVRTC"]
    SLANG_PASS_THROUGH_NVRTC --> SLANG_PTX["SLANG_PTX"]
    CUDAExtensionTracker["CUDAExtensionTracker"] --> SM_version["Required CUDA SM version"]
```

The CUDA documentation describes NVRTC use for PTX generation and the pass-through route from CUDA source to PTX.[docs/cuda-target.md:29-39]() `CUDAExtensionTracker::requireSMVersion` records a required minimum version, while `finalize` applies a minimum SM version when half support is required.[source/slang/slang-emit-cuda.h:28-35][source/slang/slang-emit-cuda.cpp:101-111]()

Sources: [docs/cuda-target.md:29-39][source/slang/slang-emit-cuda.h:28-35][source/slang/slang-emit-cuda.cpp:101-111]()

## Code Generation Pipeline Architecture

At a high level, target-specific code generation maps Slang constructs to target-language or artifact conventions. The supplied C++ emitter defines target-specific type-name mapping, while the CUDA emitter specializes that emitter for CUDA syntax and types.[source/slang/slang-emit-cpp.h:12-16][source/slang/slang-emit-cpp.cpp:73-115][source/slang/slang-emit-cuda.h:44-60][source/slang/slang-emit-cuda.cpp:114-169]()

The CUDA path can produce CUDA source or PTX through NVRTC; other targets and their legalization and emission details are covered by the child pages.[docs/cuda-target.md:29-39]()

**High-level target output relationships**

```mermaid
flowchart LR
    Slang["Slang program"] --> Target["Selected target"]
    Target --> Source["Target source output"]
    Target --> Artifact["Target artifact"]
    Source --> DownstreamCompiler["Downstream compiler integration"]
    Artifact --> Runtime["Target runtime or platform"]
```

This is a conceptual overview, not a claim that every target follows the same compilation route. CUDA’s documented route uses NVRTC for PTX, while the capability reference lists multiple target languages and formats.[docs/cuda-target.md:29-39][docs/user-guide/a4-02-reference-capability-atoms.md:17-52]()

Sources: [docs/cuda-target.md:29-39][docs/user-guide/a4-02-reference-capability-atoms.md:17-52]()

## Source Emitter Class Hierarchy

The supplied source defines `CPPSourceEmitter` as a subclass of `CLikeSourceEmitter` and `CUDASourceEmitter` as a subclass of `CPPSourceEmitter`. The CUDA emitter overrides target-specific emission behavior and provides CUDA built-in type mappings.[source/slang/slang-emit-cpp.h:12-16][source/slang/slang-emit-cuda.h:44-60][source/slang/slang-emit-cuda.h:74-106][source/slang/slang-emit-cuda.cpp:114-169]()

**Emitter inheritance shown by supplied code**

```mermaid
classDiagram
    class CLikeSourceEmitter
    class CPPSourceEmitter
    class CUDASourceEmitter
    CLikeSourceEmitter <|-- CPPSourceEmitter
    CPPSourceEmitter <|-- CUDASourceEmitter
```

Sources: [source/slang/slang-emit-cpp.h:12-16][source/slang/slang-emit-cuda.h:44-60]()

## Target-Specific IR Legalization

Target compatibility is not uniform: the compatibility reference lists differing feature support across D3D11, D3D12, Vulkan, CUDA, Metal, and CPU. It also notes that feature support may depend on target-specific extensions, shader models, or other conditions.[docs/target-compatibility.md:9-47]()

For details on individual backend transformations and constraints, see the relevant child pages: [SPIR-V & Vulkan](#5.1), [DXIL/DXBC & DirectX](#5.2), [C++ & CPU Targets](#5.3), [CUDA & NVRTC](#5.4), and [Metal & WGSL](#5.6).

Sources: [docs/target-compatibility.md:9-47]()

### SPIR-V & Vulkan

The capability reference lists `spirv` as a code-generation target and enumerates SPIR-V version capabilities. For backend emission, legalization, descriptor sets, and Vulkan-specific behavior, see [SPIR-V & Vulkan](#5.1). [docs/user-guide/a4-02-reference-capability-atoms.md:45-47][docs/user-guide/a4-02-reference-capability-atoms.md:197-219]()

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:45-47][docs/user-guide/a4-02-reference-capability-atoms.md:197-219]()

### DXIL/DXBC & DirectX

The compatibility reference distinguishes D3D11 and D3D12 support and describes shader-model-dependent feature availability. For HLSL emission, DXIL/DXBC, compiler integration, and DirectX-specific targeting, see [DXIL/DXBC & DirectX](#5.2). [docs/target-compatibility.md:3-10][docs/target-compatibility.md:61-77]()

Sources: [docs/target-compatibility.md:3-10][docs/target-compatibility.md:61-77]()

### C++ & CPU Targets

The `CPPSourceEmitter` is a `CLikeSourceEmitter` subclass. Its source includes an ABI discussion that distinguishes varying entry-point parameters, uniforms, thread-shared values, and thread-local values; its header also declares witness-table emission.[source/slang/slang-emit-cpp.h:12-16][source/slang/slang-emit-cpp.h:78-82][source/slang/slang-emit-cpp.cpp:14-63]()

For the C++ prelude, host code generation, witness tables, and LLVM-based CPU execution, see [C++ & CPU Targets](#5.3).

Sources: [source/slang/slang-emit-cpp.h:12-16][source/slang/slang-emit-cpp.h:78-82][source/slang/slang-emit-cpp.cpp:14-63]()

### CUDA & NVRTC

`CUDASourceEmitter` specializes `CPPSourceEmitter`, and `CUDAExtensionTracker` records type and SM-version requirements.[source/slang/slang-emit-cuda.h:10-35][source/slang/slang-emit-cuda.h:44-72]() The CUDA documentation describes CUDA source and PTX targets and NVRTC pass-through compilation.[docs/cuda-target.md:29-39]()

For source emission, prelude behavior, NVRTC, PTX, and OptiX support, see [CUDA & NVRTC](#5.4).

Sources: [source/slang/slang-emit-cuda.h:10-35][source/slang/slang-emit-cuda.h:44-72][docs/cuda-target.md:29-39]()

### PyTorch C++ Bindings

PyTorch C++ bindings are a separate topic in this section’s child-page structure. For binding generation and its associated implementation details, see [PyTorch C++ Bindings](#5.5).

Sources: [source/slang/slang-emit-cpp.h:12-16]()

### Metal & WGSL

The capability reference lists `metal` and `wgsl` as code-generation targets.[docs/user-guide/a4-02-reference-capability-atoms.md:39-52]() For their emitters, legalization, and varying-parameter handling, see [Metal & WGSL](#5.6).

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:39-52]()

## Prelude and Meta-Language Integration

The supplied CUDA prelude defines CUDA-oriented types and macros, including `FixedArray`, `Array`, texture and sampler placeholders, and optional includes for half, FP8, BF16, and OptiX support.[prelude/slang-cuda-prelude.h:21-44][prelude/slang-cuda-prelude.h:141-197]() The C++ prelude contains compiler and platform detection and establishes common export and platform macros.[prelude/slang-cpp-prelude.h:32-52][prelude/slang-cpp-prelude.h:65-117][prelude/slang-cpp-prelude.h:119-168]()

For the broader prelude system and its use in host and target code generation, see [C++ & CPU Targets](#5.3) and [CUDA & NVRTC](#5.4).

**Prelude examples and their target contexts**

```mermaid
flowchart LR
    cpp["cpp"] --> slang_cpp_prelude_h["slang-cpp-prelude.h"]
    cuda["cuda"] --> slang_cuda_prelude_h["slang-cuda-prelude.h"]
    slang_cpp_prelude_h --> PlatformMacros["Compiler and platform macros"]
    slang_cuda_prelude_h --> CUDA_types["CUDA types and macros"]
```

Sources: [prelude/slang-cpp-prelude.h:32-52][prelude/slang-cpp-prelude.h:65-117][prelude/slang-cpp-prelude.h:119-168][prelude/slang-cuda-prelude.h:21-44][prelude/slang-cuda-prelude.h:141-197]()

## Target-Specific Type Mappings

Backend type mappings adapt Slang types to target-language forms. For example, `CPPSourceEmitter::getBuiltinTypeName` maps IR types to C++ spellings, while `CUDASourceEmitter::getBuiltinTypeName` maps CUDA types such as half, FP8, and BF16 to CUDA spellings.[source/slang/slang-emit-cpp.cpp:73-115][source/slang/slang-emit-cuda.cpp:114-169]()

For backend-specific mappings and resource representations, see the corresponding child pages.

Sources: [source/slang/slang-emit-cpp.cpp:73-115][source/slang/slang-emit-cuda.cpp:114-169]()

### Declarator Management

`CPPSourceEmitter` overrides C-like emitter methods for types, parameters, operands, and declarations, and exposes helpers for entry-point signatures and prototypes.[source/slang/slang-emit-cpp.h:57-76][source/slang/slang-emit-cpp.h:118-141]() The details of declarator construction are covered in [C++ & CPU Targets](#5.3).

Sources: [source/slang/slang-emit-cpp.h:57-76][source/slang/slang-emit-cpp.h:118-141]()

### Memory Qualifiers

Memory qualifiers and their target-specific interpretation are backend details. For platform-specific resource and qualifier behavior, see [SPIR-V & Vulkan](#5.1), [DXIL/DXBC & DirectX](#5.2), and [Metal & WGSL](#5.6).

Sources: [docs/target-compatibility.md:9-10]()

## Downstream Compiler Integration

Some targets involve a downstream compiler step. The CUDA documentation specifically describes NVRTC as the pass-through compiler for producing PTX from CUDA source and notes that NVRTC must be available to Slang.[docs/cuda-target.md:29-39]() For the compiler interface, discovery, loading, and other toolchains, see [Downstream Compiler Integration](#5.7).

Sources: [docs/cuda-target.md:29-39]()

## WebAssembly Target

WebAssembly and Emscripten are covered by the [WebAssembly Target](#5.8) child page, which details the build target, bindings, and web examples.

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:17-52]()

## Summary Table of Target Backends and Related Files

| Target area | Code entities or target names evidenced here | Child page |
|---|---|---|
| SPIR-V | `spirv` | [SPIR-V & Vulkan](#5.1) |
| DirectX | `hlsl`; D3D11 and D3D12 compatibility | [DXIL/DXBC & DirectX](#5.2) |
| C++ / CPU | `cpp`; `CPPSourceEmitter` | [C++ & CPU Targets](#5.3) |
| CUDA | `cuda`; `CUDASourceEmitter`; `CUDAExtensionTracker` | [CUDA & NVRTC](#5.4) |
| PyTorch | C++ bindings | [PyTorch C++ Bindings](#5.5) |
| Metal / WGSL | `metal`; `wgsl` | [Metal & WGSL](#5.6) |
| Downstream compilers | NVRTC pass-through documented for CUDA-to-PTX | [Downstream Compiler Integration](#5.7) |
| WebAssembly | Child-page topic | [WebAssembly Target](#5.8) |

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:17-52][docs/target-compatibility.md:1-10][source/slang/slang-emit-cpp.h:12-16][source/slang/slang-emit-cuda.h:10-35][source/slang/slang-emit-cuda.h:44-72][docs/cuda-target.md:29-39]()

This page is an entry point to Slang’s target-specific code-generation topics. Use the child pages for backend implementation details, constraints, and toolchain behavior.

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:17-52][docs/target-compatibility.md:1-10]

---

