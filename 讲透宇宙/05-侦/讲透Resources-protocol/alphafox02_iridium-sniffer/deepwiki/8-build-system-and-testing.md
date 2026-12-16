<!-- source: DeepWiki mcp.deepwiki.com · repo alphafox02/iridium-sniffer · page 8 Build System and Testing · fetched 2026-11-16 -->

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CMakeLists.txt](CMakeLists.txt)
- [test-configurations.sh](test-configurations.sh)

</details>



The `iridium-sniffer` project utilizes a modular CMake-based build system designed for high-performance cross-platform compilation. It supports multiple SDR hardware backends, SIMD instruction set dispatching, and optional GPU acceleration via a plugin architecture. The testing infrastructure provides a shell-based regression suite to ensure bit-identical DSP results across different hardware acceleration tiers.

## Build System Overview

The build system is managed by `CMakeLists.txt` and is designed to handle complex dependency trees across Linux and macOS (including Apple Silicon). It performs feature detection for CPU capabilities and available libraries to generate a `config.h` file that controls conditional compilation throughout the codebase [CMakeLists.txt:129-130]().

### Dependency Management

The project requires `Threads` and `FFTW` [CMakeLists.txt:46-48](). It also supports several optional components:

| Component | Detection Method | Feature Flag |
|:---|:---|:---|
| **ZMQ** | PkgConfig / find_library | `HAVE_ZMQ` |
| **libacars-2** | PkgConfig / find_path | `HAVE_LIBACARS` |
| **SDR Backends** | Custom Find Modules | `HAVE_ANY_SDR` |
| **GPU (OpenCL)** | find_package(OpenCL) | `USE_OPENCL` |
| **GPU (Vulkan)** | find_package(Vulkan) | `USE_VULKAN` |

### SIMD and Architecture Handling

The build system configures specific compiler flags for different CPU architectures to support the runtime-detected SIMD dispatch system [simd_kernels.h:1-10](). On x86_64, it explicitly compiles `simd_sse42.c` with `-msse4.2` and `simd_avx2.c` with `-mavx2 -mfma` [CMakeLists.txt:162-165](). For AArch64, NEON support is enabled as part of the base ISA [CMakeLists.txt:170-175]().

For details on source organization and SDR backend detection, see [CMake Build Configuration](#8.1).

**Sources:** [CMakeLists.txt:1-178](), [ARCHITECTURE.md:110-114]()

## Testing Infrastructure

Testing is centered around `test-configurations.sh`, a comprehensive regression suite that validates the DSP pipeline's integrity. The suite focuses on ensuring that optimizing the pipeline (via SIMD or GPU) does not introduce mathematical regressions.

### Validation Methodology

The test suite runs a single IQ file through multiple configurations and compares the resulting `RAW` and `IDA` output lines [test-configurations.sh:117-153]().

1.  **Bit-Identical Verification**: Uses MD5 hashing of normalized output (stripping timestamps) to ensure that `--no-simd`, `--no-gpu`, and default (accelerated) modes produce the same results [test-configurations.sh:149-152]().
2.  **Performance Benchmarking**: Records wall-clock time for each tier to measure the speedup provided by AVX2 or GPU plugins [test-configurations.sh:135-147]().
3.  **External Comparison**: If `iridium-toolkit` is found, the suite compares the internal `--parsed` output against the legacy `iridium-parser.py` to calculate recovery improvements [test-configurations.sh:180-205]().

For details on running the suite and interpreting results, see [Testing and Validation](#8.2).

**Sources:** [test-configurations.sh:1-210](), [ARCHITECTURE.md:68-70]()

## Code Entity Mapping

The following diagrams illustrate how the build system and testing tools interact with the core code entities.

### Build Configuration Flow
This diagram shows how `CMakeLists.txt` transforms environment and hardware detection into the `config.h` used by the C preprocessor.

```mermaid
graph TD
    subgraph "Build Environment"
        ENV["Environment Variables"]
        MODS["cmake/Modules/Find*.cmake"]
    end

    subgraph "CMake Logic"
        CML["CMakeLists.txt"]
        CFG_IN["config.h.in"]
    end

    subgraph "Code Entities"
        CFG_H["config.h"]
        OPTS["options.c"]
        MAIN["main.c"]
    end

    ENV --> CML
    MODS --> CML
    CML --> CFG_IN
    CFG_IN --> CFG_H
    CFG_H --> MAIN
    CFG_H --> OPTS
    
    style CFG_H stroke-dasharray: 5 5
```
**Sources:** [CMakeLists.txt:4-129](), [main.c:1-50](), [options.c:1-30]()

### Regression Testing Pipeline
This diagram maps the `test-configurations.sh` logic to the specific command-line flags and output formats it validates.

```mermaid
graph LR
    IQ["IQ File (.cf32/.ci16)"] --> SNIF["iridium-sniffer"]
    
    subgraph "Test Tiers"
        T1["Default (AVX2/GPU)"]
        T2["--no-gpu"]
        T3["--no-simd"]
        T4["--parsed"]
    end

    SNIF --> T1
    SNIF --> T2
    SNIF --> T3
    SNIF --> T4

    T1 --> OUT["test-results/"]
    T2 --> OUT
    T3 --> OUT
    T4 --> OUT

    OUT --> MD5["md5sum comparison"]
    OUT --> EXT["iridium-parser.py (External)"]
```
**Sources:** [test-configurations.sh:117-205](), [ARCHITECTURE.md:3-4]()

***

**Child Pages:**
- [CMake Build Configuration](#8.1)
- [Testing and Validation](#8.2)

---

