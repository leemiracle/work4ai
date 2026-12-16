<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/hip · page 8 Utilities, Porting, and Packaging · fetched 2026-11-17 -->

# Utilities, Porting, and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faq.rst](docs/faq.rst)
- [docs/how-to/hip_porting_guide.rst](docs/how-to/hip_porting_guide.rst)
- [docs/install/install.rst](docs/install/install.rst)
- [docs/tutorial/saxpy.rst](docs/tutorial/saxpy.rst)
- [include/hip/hip_profile.h](include/hip/hip_profile.h)

</details>



## Purpose and Scope

This document provides a high-level overview of the HIP utility programs, the CUDA-to-HIP porting ecosystem, and the packaging infrastructure. HIP includes a suite of diagnostic tools for device characterization, specialized tools for automated code translation, and a robust CMake-based packaging system that integrates with the broader ROCm ecosystem.

For detailed technical information on each sub-topic, refer to the following child pages:
- [Profiling and Diagnostics Tools](#8.1) — Detailed documentation on `hipInfo`, `hipBusBandwidth`, and runtime logging.
- [Porting CUDA Code to HIP](#8.2) — Guidance on using `HIPIFY` tools and mapping CUDA APIs to HIP.
- [Package Targets and Installation](#8.3) — Technical details on CMake exported targets and system installation layouts.

---

## Profiling and Diagnostics Tools

HIP provides several command-line utilities and runtime mechanisms for device diagnostics, performance measurement, and debugging. These tools allow developers to verify their installation and characterize GPU performance.

| Tool / Mechanism | Function | Key File / Symbol |
|------------------|----------|-------------------|
| `hipInfo` | Queries and displays GPU device properties | `hipGetDeviceProperties` |
| `hipBusBandwidth`| Measures H2D, D2H, and D2D memory bandwidth | `hipMemcpy` |
| `hipconfig` | Queries HIP version and configuration | `hipconfig` |
| `AMD_LOG_LEVEL` | Environment variable for runtime logging | N/A |
| `hip_profile.h` | Macros for application-level profiling markers | `HIP_SCOPED_MARKER` |

The `hip_profile.h` header provides empty marker definitions like `HIP_SCOPED_MARKER`, `HIP_BEGIN_MARKER`, and `HIP_END_MARKER` which are intended for integration with profiling tools [include/hip/hip_profile.h:10-12](). For basic installation verification, the `hipconfig --full` command is the recommended starting point [docs/install/install.rst:101-103]().

For details, see [Profiling and Diagnostics Tools](#8.1).

**Sources:** [include/hip/hip_profile.h:7-15](), [docs/install/install.rst:96-103]()

---

## Porting CUDA Code to HIP

Porting existing CUDA codebases to HIP is a primary use case for the HIP API. Because the HIP runtime API closely mirrors the CUDA runtime and driver APIs, much of the porting process can be automated [docs/how-to/hip_porting_guide.rst:39-43]().

### The HIPIFY Workflow
The HIPIFY ecosystem consists of two primary tools:
1. **hipify-clang**: A Clang-based tool that performs sophisticated translation using an Abstract Syntax Tree (AST). It requires a valid CUDA installation and correct source syntax [docs/how-to/hip_porting_guide.rst:65-68]().
2. **hipify-perl**: A regex-based pattern matching tool that is easier to set up and can handle syntactically incorrect code, but is less powerful than the Clang version [docs/how-to/hip_porting_guide.rst:70-74]().

### API Mapping Examples
HIP unifies many CUDA driver and runtime concepts. For example, `cuEventCreate` (driver) and `cudaEventCreate` (runtime) both map to `hipEventCreate` [docs/how-to/hip_porting_guide.rst:57-61]().

**CUDA to HIP Entity Mapping**
```mermaid
graph LR
    subgraph "CUDA Space"
        cuEvent["cuEventCreate (Driver)"]
        cudaEvent["cudaEventCreate (Runtime)"]
        cuMemcpy["cuMemcpyHtoD"]
    end

    subgraph "HIP Translation Logic"
        hipify["hipify-clang / hipify-perl"]
    end

    subgraph "HIP Code Entity Space"
        hipEvent["hipEventCreate"]
        hipMemcpy["hipMemcpyHtoD"]
    end

    cuEvent --> hipify
    cudaEvent --> hipify
    cuMemcpy --> hipify
    hipify --> hipEvent
    hipify --> hipMemcpy
```

For details, see [Porting CUDA Code to HIP](#8.2).

**Sources:** [docs/how-to/hip_porting_guide.rst:11-35](), [docs/how-to/hip_porting_guide.rst:54-74](), [docs/faq.rst:55-68]()

---

## Package Targets and Installation

HIP is distributed as part of the ROCm Core SDK. It uses a CMake-based configuration system to export targets that downstream applications can consume.

### Installation Layout
By default, HIP is installed into `/opt/rocm` on Linux systems [docs/install/install.rst:35-36](). Users can install the full `amdrocm-core-sdk` for a complete environment or the `amdrocm-runtime` for just the HIP runtime and compiler ecosystem [docs/install/install.rst:25-27](), [docs/install/install.rst:46-48]().

### Integration and Verification
Verification of the installation is performed using the `hipconfig` utility [docs/install/install.rst:99](). Downstream projects typically integrate HIP via CMake, which handles the necessary include paths and library linking for `libamdhip64` [docs/faq.rst:164-167]().

**Installation to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        InstallRoot["Installation Root"]
        RuntimePkg["Runtime Package"]
        ConfigTool["Configuration Utility"]
    end

    subgraph "Code Entity Space"
        Path["/opt/rocm"]
        PkgName["amdrocm-runtime"]
        Binary["hipconfig"]
        Lib["libamdhip64"]
    end

    InstallRoot -. maps to .-> Path
    RuntimePkg -. provides .-> Lib
    RuntimePkg -. identified as .-> PkgName
    ConfigTool -. implemented by .-> Binary
```

For details, see [Package Targets and Installation](#8.3).

**Sources:** [docs/install/install.rst:33-41](), [docs/install/install.rst:46-61](), [docs/faq.rst:160-167]()

---

