<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · extra page CPU Runtime · fetched 2026-11-17 -->

# CPU Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platforms/cpu/BUILD.bazel](platforms/cpu/BUILD.bazel)
- [platforms/cpu/cpu.bzl](platforms/cpu/cpu.bzl)
- [platforms/cpu/packages.lock.json](platforms/cpu/packages.lock.json)
- [platforms/cpu/packages.yaml](platforms/cpu/packages.yaml)
- [platforms/cuda/cuda.bzl](platforms/cuda/cuda.bzl)
- [platforms/cuda/libzml_cuda.BUILD.bazel](platforms/cuda/libzml_cuda.BUILD.bazel)
- [platforms/cuda/packages.lock.json](platforms/cuda/packages.lock.json)
- [platforms/cuda/packages.yaml](platforms/cuda/packages.yaml)
- [platforms/cuda/zmlxcuda.zig](platforms/cuda/zmlxcuda.zig)
- [platforms/metal/metal.bzl](platforms/metal/metal.bzl)
- [platforms/rocm/libzml_rocm.BUILD.bazel](platforms/rocm/libzml_rocm.BUILD.bazel)
- [platforms/rocm/packages.lock.json](platforms/rocm/packages.lock.json)
- [platforms/rocm/packages.yaml](platforms/rocm/packages.yaml)
- [platforms/rocm/rocm.bzl](platforms/rocm/rocm.bzl)
- [zml/Compiler.zig](zml/Compiler.zig)

</details>



## Purpose and Scope

This document details the CPU PJRT (Portable JAX Runtime) plugin implementation in ZML. The CPU runtime serves as the universal fallback execution backend, enabling model execution on x86_64 and ARM64 processors across Linux and macOS without requiring specialized accelerator hardware.

For information about other hardware accelerators, see [CUDA Runtime](3.3.2), [ROCm Runtime](3.3.3), and [TPU and Neuron Runtimes](3.3.4).

Sources: [platforms/cpu/cpu.bzl:1-60](), [platforms/cpu/BUILD.bazel:21-60]()

---

## Overview

The CPU runtime is implemented as a pre-compiled PJRT plugin (`libzml_cpu`) integrated into the ZML build system via Bazel. It interfaces between ZML's PJRT bindings and XLA's CPU compiler backend. Unlike GPU runtimes such as CUDA, which require complex dependency management and sandboxed redistributables, the CPU plugin is designed for immediate availability across supported operating systems.

### CPU Runtime Entity Mapping

The following diagram bridges the ZML build abstractions to the specific code entities and artifacts used for CPU execution.

```mermaid
graph TB
    subgraph "ZML Build Entities (Code Space)"
        ZIG_LIB["zig_library: cpu"]
        CC_LIB["cc_library: libzml_cpu"]
        SANDBOX["copy_to_directory: sandbox"]
    end
    
    subgraph "Platform Configuration"
        DARWIN_ARM["config_setting: darwin_arm64"]
        DARWIN_AMD["config_setting: darwin_amd64"]
        LINUX_OS["@platforms//os:linux"]
    end
    
    subgraph "External Artifacts (PJRT Plugins)"
        ART_DARWIN_ARM["@libzml_cpu_darwin_arm64//:libzml_cpu"]
        ART_DARWIN_AMD["@libzml_cpu_darwin_amd64//:libzml_cpu"]
        ART_LINUX_AMD["@libzml_cpu_linux_amd64//:libzml_cpu"]
    end

    ZIG_LIB -- "enables" --> CC_LIB
    CC_LIB -- "data dependency" --> SANDBOX
    
    SANDBOX -- "selects based on platform" --> DARWIN_ARM
    SANDBOX -- "selects based on platform" --> DARWIN_AMD
    SANDBOX -- "selects based on platform" --> LINUX_OS
    
    DARWIN_ARM -.-> ART_DARWIN_ARM
    DARWIN_AMD -.-> ART_DARWIN_AMD
    LINUX_OS -.-> ART_LINUX_AMD
```

Sources: [platforms/cpu/BUILD.bazel:5-60](), [platforms/cpu/cpu.bzl:29-61]()

---

## Platform-Specific Builds

The CPU runtime supports three primary platform/architecture combinations. These are managed via the `cpu_plugin` module extension in the Bazel build configuration [platforms/cpu/cpu.bzl:42-61]().

### Supported Platforms and Constraints

| Name | OS Constraint | CPU Constraint | External Repository |
| :--- | :--- | :--- | :--- |
| `darwin_arm64` | `macos` | `aarch64` | `@libzml_cpu_darwin_arm64` [platforms/cpu/BUILD.bazel:6-11](), [platforms/cpu/cpu.bzl:56-61]() |
| `darwin_amd64` | `macos` | `x86_64` | `@libzml_cpu_darwin_amd64` [platforms/cpu/BUILD.bazel:13-19](), [platforms/cpu/cpu.bzl:49-55]() |
| `linux_amd64` | `linux` | `x86_64` | `@libzml_cpu_linux_amd64` [platforms/cpu/cpu.bzl:42-48]() |

Sources: [platforms/cpu/BUILD.bazel:5-19](), [platforms/cpu/cpu.bzl:42-61]()

### Artifact Management

The CPU runtime artifacts are fetched as compressed tarballs from the ZML mirror servers [platforms/cpu/cpu.bzl:46,53,60](). The build system distinguishes between Linux and Darwin via target configurations:
- **Linux**: Uses shared objects (`.so`) alongside `llvm-libunwind1` [platforms/cpu/cpu.bzl:9-21]().
- **Darwin**: Uses dynamic libraries (`.dylib`) [platforms/cpu/cpu.bzl:23-27]().

The `copy_to_directory` rule named `sandbox` aggregates these platform-specific binaries into a standardized directory structure at `sandbox/lib` [platforms/cpu/BUILD.bazel:21-34]().

Sources: [platforms/cpu/cpu.bzl:9-61](), [platforms/cpu/BUILD.bazel:21-34]()

---

## Runtime Implementation and Loading

The Zig interface for the CPU runtime is defined in `platforms/cpu/cpu.zig`. It provides the logic to detect availability and load the PJRT API via the Bazel runfiles system.

### Logic Flow: CPU Runtime Selection

```mermaid
sequenceDiagram
    participant Platform as "zml.Platform"
    participant CPU as "platforms/cpu/cpu.zig"
    participant Bazel as "bazel.runfiles"
    participant PJRT as "pjrt.Api"

    Platform->>CPU: isEnabled()
    Note over CPU: Checks @hasDecl(c, "ZML_RUNTIME_CPU")
    CPU-->>Platform: bool

    Platform->>CPU: load(allocator, io)
    CPU->>Bazel: rlocation("zml/platforms/cpu/sandbox/lib")
    Bazel-->>CPU: sandbox_path
    CPU->>CPU: Determine extension (.so vs .dylib)
    CPU->>PJRT: loadFrom(path_to_sandbox_plugin)
    PJRT-->>CPU: *const pjrt.Api
    CPU-->>Platform: *const pjrt.Api
```

Sources: [platforms/cpu/BUILD.bazel:42-60](), [platforms/cpu/cpu.bzl:9-27]()

### Key Functions

- **`isEnabled()`**: Returns true if the build was configured with CPU support enabled, verifying compile-time declarations in the C bindings [platforms/cpu/BUILD.bazel:48-60]().
- **`load()`**: Orchestrates the loading of the PJRT plugin utilizing Bazel runfiles to locate the library binary in the execution sandbox.

Sources: [platforms/cpu/BUILD.bazel:42-60]()

---

## Comparison with Accelerator Runtimes

The CPU runtime is distinct from accelerator runtimes (CUDA, ROCm) in its dependency management and initialization requirements. While accelerator runtimes require hardware probing and dynamic loading shims (e.g., `zmlxcuda`), the CPU runtime assumes standard host OS compatibility.

| Feature | CPU Runtime (`platforms/cpu`) | CUDA Runtime (`platforms/cuda`) |
| :--- | :--- | :--- |
| **Primary Artifact** | Pre-compiled PJRT `.so`/`.dylib` [platforms/cpu/cpu.bzl:13,25]() | `libzml_cuda.so` + Sandbox [platforms/cuda/libzml_cuda.BUILD.bazel:8-24]() |
| **Hardware Probe** | None (Host CPU fallback) | Device capability check [platforms/cuda/cuda.bzl:29-35]() |
| **Compatibility** | Cross-platform (Linux/Darwin) [platforms/cpu/BUILD.bazel:24-26]() | Linux x86_64 / SBSA [platforms/cuda/cuda.bzl:6]() |

### XLA Integration

The CPU runtime utilizes the XLA CPU backend. The PJRT plugin interfaces directly with the XLA CPU compilation pipeline, which leverages LLVM code generation to target host instructions (such as AVX or NEON) for maximum numerical execution efficiency.

Sources: [platforms/cpu/cpu.bzl:42-61](), [platforms/cpu/BUILD.bazel:21-34]()

---

