<!-- source: DeepWiki mcp.deepwiki.com · repo bitsandbytes-foundation/bitsandbytes · page 2 Installation and Setup · fetched 2026-11-28 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [docs/source/installation.mdx](docs/source/installation.mdx)

</details>



This page provides an overview of installation options, hardware backends, and the runtime distribution system for `bitsandbytes`. The library is designed to support multiple hardware platforms through a unified Python interface, dynamically detecting hardware capabilities and loading the appropriate native compiled extensions.

For comprehensive instructions and deep dives into specific topics, please refer to the child pages:
- [Installation Methods](#2.1) — Detailed installation guides via PyPI, source, and preview channels across platforms.
- [Dynamic Library Loading and Backend Detection](#2.2) — Internal mechanics of hardware scanning, library path resolution, and dynamic loading.
- [Multi-backend Support](#2.3) — Architectural overview of supported compute backends (CUDA, ROCm, XPU, CPU, MPS, HPU) and dispatch registration.

Sources: [docs/source/installation.mdx:1-35](), [bitsandbytes/__init__.py:25-71]()

## 2.1. Installation Methods

`bitsandbytes` supports pre-built PyPI installations, custom source compilations via CMake (`scikit-build-core`), and preview wheel channels [docs/source/installation.mdx:3-48](). Depending on the target hardware and operating system, users can install standard configurations or build specifically for custom toolchains and compute capabilities [docs/source/installation.mdx:98-125]().

For full step-by-step instructions, platform-specific prerequisites (such as MSVC setup on Windows or GCC versions on Linux), and environment variable configurations, see [Installation Methods](#2.1).

**Build System Components**
```mermaid
graph TD
    pyproject[""pyproject.toml""] --> setup[""setup.py""]
    setup --> BinaryDistribution[""BinaryDistribution class""]
    setup --> ExtBuildPy[""ExtBuildPy class""]
    ExtBuildPy --> CMakeBuild[""CMake build system""]
    CMakeBuild --> NativeLibs[""Native libraries""]
    NativeLibs --> CUDALibs[""libbitsandbytes_cudaXXX.so/.dll""]
    NativeLibs --> CPULib[""libbitsandbytes_cpu.so/.dll""]
```
Sources: [setup.py:14-41]()

## 2.2. Dynamic Library Loading and Backend Detection

Upon initialization (`import bitsandbytes`), the library scans the host environment to determine available compute devices [bitsandbytes/__init__.py:35-71](). It dynamically detects CUDA availability, Intel XPU extensions, Habana Gaudi HPU frameworks, and fallback CPU paths, subsequently resolving and loading the corresponding compiled C++/CUDA shared library (`.so` or ` .dll`).

For detailed architectural flows on how `bitsandbytes` discovers extensions via `importlib.metadata` entry points and loads native symbols at runtime, see [Dynamic Library Loading and Backend Detection](#2.2).

**Backend Detection Flow**
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Init as "bitsandbytes.__init__"
    participant TorchCUDA as "torch.cuda"
    participant TorchXPU as "torch.xpu"
    participant EntryPoints as "importlib.metadata"
    
    User->>Init: "import bitsandbytes"
    Init->>TorchCUDA: "torch.cuda.is_available()"
    alt CUDA Available
        TorchCUDA-->>Init: "True"
        Init->>Init: "from .backends.cuda import ops as cuda_ops"
    end
    Init->>TorchXPU: "torch.xpu.is_available()"
    alt XPU Available
        TorchXPU-->>Init: "True"
        Init->>Init: "from .backends.xpu import ops as xpu_ops"
    end
    Init->>EntryPoints: "entry_points(group='bitsandbytes.backends')"
    EntryPoints-->>Init: "External backends"
    Init-->>User: "Library loaded"
```
Sources: [bitsandbytes/__init__.py:35-71]()

## 2.3. Multi-backend Support

`bitsandbytes` goes beyond NVIDIA CUDA to support a variety of compute backends including AMD ROCm (HIP), Intel XPU, Intel Gaudi HPU, Ascend NPU, Apple MPS, and standard CPU execution paths [docs/source/installation.mdx:5-10](). Each backend integrates into the `supported_torch_devices` set and registers device-specific operator implementations through Python dispatch modules [bitsandbytes/__init__.py:25-71]().

For detailed breakdowns of backend status, hardware requirements, and dispatcher registration, see [Multi-backend Support](#2.3).

**Backend Extension System**
```mermaid
graph TD
    Init[""bitsandbytes.__init__""] --> SupportedDevices[""supported_torch_devices set""]
    SupportedDevices --> cuda[""'cuda' ""]
    SupportedDevices --> xpu[""'xpu' ""]
    SupportedDevices --> hpu[""'hpu' ""]
    SupportedDevices --> npu[""'npu' ""]
    SupportedDevices --> mps[""'mps' ""]
    SupportedDevices --> cpu[""'cpu' ""]
    Init --> ImportBackends[""_import_backends()""]
    ImportBackends --> ExternalBackends[""External backend packages""]
```
Sources: [bitsandbytes/__init__.py:25-71]()

---

