<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 4 Compute Backends · fetched 2026-11-19 -->

# Compute Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/gpu_backend.c](llamafile/gpu_backend.c)
- [llamafile/gpu_backend.h](llamafile/gpu_backend.h)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)
- [llamafile/vulkan.c](llamafile/vulkan.c)
- [tests/gpu_backend_test.cpp](tests/gpu_backend_test.cpp)

</details>



## Purpose and Scope

This document describes llamafile's compute backend system, which provides CPU and GPU acceleration for matrix multiplication and tensor operations. The system uses runtime detection to select optimal implementations based on available hardware capabilities, supporting x86_64 (AVX, AVX2, AVX512, Zen4) and ARM (NEON, DOTPROD, FP16) architectures on CPU, and CUDA, ROCm, Vulkan, and Metal on GPU.

The system is designed for high portability and performance, utilizing a dynamic dispatch mechanism that allows a single "Actually Portable Executable" (APE) to run with hardware acceleration across diverse operating systems and processor generations.

For detailed technical specifications, see the following child pages:
- [Backend Architecture](#4.1) — Function pointers, dynamic loading, crash guards, and the `GpuBackend` abstraction layer.
- [CPU Backend](#4.2) — SIMD feature discovery, the `GemmFuncs` dispatcher, and the TinyBLAS kernel implementation.
- [GPU Backends](#4.3) — CUDA, ROCm, Vulkan, and Metal integration with runtime DSO loading and out-of-process probing.

---

## Backend Selection Architecture

The compute backend system uses a multi-tier selection hierarchy: GPU backend selection (governed by `FLAG_gpu` [llamafile/llamafile.h:39]()), safety probing (including out-of-process checks), and runtime CPU kernel dispatch based on SIMD features.

### Backend Selection Flow

```mermaid
flowchart TD
    Start["Application Startup"] --> CheckFlags["Check FLAG_gpu"]
    
    CheckFlags -->|"LLAMAFILE_GPU_AUTO"| TryMetal
    CheckFlags -->|"LLAMAFILE_GPU_VULKAN"| TryVulkan
    CheckFlags -->|"LLAMAFILE_GPU_AMD"| TryROCm
    CheckFlags -->|"LLAMAFILE_GPU_NVIDIA"| TryCUDA
    CheckFlags -->|"LLAMAFILE_GPU_DISABLE"| CPUPath
    
    TryVulkan["ImportVulkan()"] --> VulkanProbe{"gpu_backend_probe"}
    VulkanProbe -->|"Success"| VulkanInit["g_vulkan.supported = true"]
    VulkanProbe -->|"Fail"| CPUPath

    TryMetal["llamafile_has_metal()"] -->|"Success"| MetalInit["g_metal.supported = true"]
    TryMetal -->|"Fail"| TryCUDA
    
    TryCUDA["llamafile_has_cuda()"] -->|"Success"| g_cuda["g_cuda.supported = true"]
    TryCUDA -->|"Fail"| TryROCm
    
    TryROCm["TryLoadPrebuiltDso()"] -->|"AMD GPU Found"| ROCmInit["g_cuda.is_amd = true"]
    TryROCm -->|"Fail"| CPUPath
    
    MetalInit --> Done
    g_cuda --> Done
    ROCmInit --> Done
    VulkanInit --> Done
    
    CPUPath["CPU Backend Selection"] --> ArchDetect{{"Architecture?"}}
    
    ArchDetect -->|"x86_64"| X86Features["CPUID Detection"]
    ArchDetect -->|"aarch64"| ARMFeatures["getauxval(AT_HWCAP)"]
    
    X86Features --> X86Dispatch["GemmFuncs Constructor"]
    ARMFeatures --> ARMDispatch["GemmFuncs Constructor"]
    
    X86Dispatch --> CheckAVX512{{"AVX512F?"}}
    CheckAVX512 -->|"Yes + Zen4 Flags"| Zen4["llamafile_sgemm_amd_zen4"]
    CheckAVX512 -->|"Yes"| AVX512["llamafile_sgemm_amd_avx512f"]
    CheckAVX512 -->|"No"| CheckAVX2
    
    CheckAVX2{{"AVX2?"}} -->|"Yes + AVXVNNI"| AVXVNNI["llamafile_sgemm_amd_avxvnni"]
    CheckAVX2 -->|"Yes + FMA"| AVX2["llamafile_sgemm_amd_avx2"]
    CheckAVX2 -->|"No"| CheckAVX
    
    CheckAVX{{"AVX?"}} -->|"Yes + FMA"| FMA["llamafile_sgemm_amd_fma"]
    CheckAVX -->|"Yes"| AVX["llamafile_sgemm_amd_avx"]
    CheckAVX -->|"No"| Unsupported["llamafile_sgemm_unsupported"]
    
    ARMDispatch --> CheckARM82{{"DOTPROD + FP16?"}}
    CheckARM82 -->|"Yes"| ARM82["llamafile_sgemm_arm82"]
    CheckARM82 -->|"No"| ARM80["llamafile_sgemm_arm80"]
    
    Zen4 --> Done
    AVX512 --> Done
    AVXVNNI --> Done
    AVX2 --> Done
    FMA --> Done
    AVX --> Done
    ARM82 --> Done
    ARM80 --> Done
    Unsupported --> Done
    
    Done["Backend Ready"]
```

**Sources:** [llamafile/vulkan.c:56-94](), [llamafile/gpu_backend.c:176-213](), [llamafile/cuda.c:84-129]()

---

## Runtime Detection and Safety

### GPU Abstraction Layer

llamafile uses a standardized `GpuBackend` structure to manage dynamically loaded GPU drivers. This ensures that CUDA, ROCm, and Vulkan follow the same safety protocols.

| Entity | File | Purpose |
|----------|------|---------|
| `GpuBackend` | [llamafile/gpu_backend.h:74-87]() | Runtime state for a loaded backend DSO (handles, symbols, path). |
| `GpuBackendDesc` | [llamafile/gpu_backend.h:56-63]() | Static identity and symbol names for a backend (e.g., `VULKAN_DESC`). |
| `gpu_backend_probe` | [llamafile/gpu_backend.c:176-213]() | In-process crash guard using `siglongjmp` to handle driver faults. |
| `gpu_backend_probe_oop` | [llamafile/gpu_backend.c:215-258]() | Out-of-process probe (Windows) to prevent driver init from corrupting the parent. |

### ABI-Correct Call Helpers

On Windows, DSOs export functions using the `ms_abi` calling convention, while the host executable uses System V. llamafile provides wrappers to bridge this gap safely.

| Helper | Purpose |
|--------|---------|
| `gpu_call_reg` | Invokes `ggml_backend_reg_t` export [llamafile/gpu_backend.c:46-52]() |
| `gpu_call_device_count` | Invokes device count probe [llamafile/gpu_backend.c:54-60]() |
| `gpu_call_log_set` | Sets backend-specific logging [llamafile/gpu_backend.c:71-78]() |

**Sources:** [llamafile/gpu_backend.c:38-78]()

---

## CPU Backend Implementation

### Architecture-Specific Compilation

The build system compiles specialized kernels for various microarchitectures. These are linked into the final executable and selected by the `GemmFuncs` dispatcher.

| Implementation | Target Architecture | Description |
|----------------|---------------------|-------------|
| `amd_zen4` | Zen 4 | AVX-512 VNNI/BF16 optimizations. |
| `amd_avx512f` | Skylake+ | Standard AVX-512 foundation. |
| `amd_avxvnni` | Alderlake+ | AVX2 with VNNI instructions. |
| `arm82` | ARMv8.2-A | DotProd and FP16 hardware support. |

**Sources:** [llamafile/llamafile.h:36](), [llamafile/gpu_backend.h:29-36]()

---

## GPU Backend Implementation

### Vulkan, CUDA, and ROCm

These backends share a common lifecycle: loading a bundled DSO (e.g., `ggml-vulkan.so`), resolving symbols, and performing a safety probe to ensure usable hardware is present.

- **Vulkan:** Implemented in `vulkan.c`, it uses `gpu_backend_link` to bind to the Vulkan GGML backend [llamafile/vulkan.c:52-54](). It handles Windows driver faults via `gpu_backend_probe_oop` [llamafile/vulkan.c:89]().
- **CUDA/ROCm:** Managed in `cuda.c`. It defines two descriptors (`CUDA_DESC` and `ROCM_DESC`) that share the same underlying `GpuBackend` structure but target different library tags [llamafile/cuda.c:42-62]().

### Metal (Apple Silicon)

The Metal backend is specialized for macOS. It utilizes a dynamic compilation pipeline where Metal source files are extracted from the ZIP archive and compiled into a self-contained dylib at runtime [llamafile/metal.c:22-31]().

For details, see [GPU Backends](#4.3).

---

## Source Code Organization

| File | Purpose |
|------|---------|
| [llamafile/gpu_backend.c]() | Core logic for DSO loading, crash guards, and out-of-process probing. |
| [llamafile/gpu_backend.h]() | Definitions for `GpuBackend`, `GpuBackendDesc`, and ABI-correct call helpers. |
| [llamafile/vulkan.c]() | Vulkan-specific backend registration and DSO linking. |
| [llamafile/cuda.c]() | CUDA and ROCm dynamic loading and device detection. |
| [llamafile/metal.c]() | Metal JIT compilation and dylib loading for macOS. |
| [llamafile/llamafile.h]() | Global GPU flags (`FLAG_gpu`) and detection API. |

**Sources:** [llamafile/gpu_backend.c:1-31](), [llamafile/cuda.c:19-32](), [llamafile/metal.c:19-32]()

---

