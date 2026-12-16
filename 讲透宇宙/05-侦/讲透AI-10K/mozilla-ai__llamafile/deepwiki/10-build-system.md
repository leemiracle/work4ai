<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 10 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [build/config.mk](build/config.mk)
- [build/deps.mk](build/deps.mk)
- [build/rules.mk](build/rules.mk)
- [build/tags.mk](build/tags.mk)
- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)

</details>



The Build System orchestrates the compilation of llamafile from source code into cross-platform executables. It manages multi-architecture compilation, architecture-specific optimizations, asset embedding, and the creation of "Actually Portable Executables" (APE) that run natively on Linux, macOS, Windows, and BSD systems across both x86_64 and AARCH64 architectures without modification.

For information about the distribution format produced by the build system, see [Distribution System](#7). For details on how the runtime selects optimal code paths, see [CPU Backend](#4.2) and [Architecture-Specific Builds](#10.3).

## Build Configuration

The build system is configured through `build/config.mk`, which defines essential variables and environment settings for the compilation process.

### Toolchain Variables

The build system uses the Cosmopolitan Libc toolchain, referenced through several key variables [build/config.mk:18-27]():

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `PREFIX` | `/usr/local` | Installation directory for binaries and man pages |
| `COSMOCC` | `.cosmocc/4.0.2` | Directory containing the Cosmopolitan compiler toolchain |
| `TOOLCHAIN` | `$(COSMOCC)/bin/cosmo` | Path prefix for compiler executables |
| `CC` | `$(TOOLCHAIN)cc` | C compiler |
| `CXX` | `$(TOOLCHAIN)c++` | C++ compiler |
| `AR` | `$(COSMOCC)/bin/ar.ape` | Static library archiver |
| `ZIPOBJ` | `$(COSMOCC)/bin/zipobj` | Tool for embedding assets as ZIP objects |

The Cosmopolitan toolchain is automatically downloaded if not present [build/config.mk:75-76]():

```makefile
.cosmocc/4.0.2:
	build/download-cosmocc.sh $@ 4.0.2 85b8c37a406d862e656ad4ec14be9f6ce474c1b436b9615e91a55208aced3f44
```

### Compiler Flags

Default compilation flags are defined in [build/config.mk:29-34]():

- `ARFLAGS = rcsD` - Archive flags for creating static libraries.
- `CXXFLAGS = -frtti -std=gnu++23` - C++ standard with RTTI enabled.
- `CCFLAGS = -O2 -g -fexceptions -ffunction-sections -fdata-sections -mclang` - Common C/C++ flags with optimization and section separation.
- `CPPFLAGS_ = -iquote. -mcosmo -DGGML_MULTIPLATFORM -Wno-attributes -DLLAMAFILE_DEBUG` - Preprocessor flags including Cosmopolitan mode and platform defines.
- `TARGET_ARCH = -Xx86_64-mtune=znver4` - Default target architecture (AMD Zen 4).

### Build Modes and Environment

The build system supports different build modes through the `MODE` variable [build/config.mk:47-52](). All build artifacts are placed in `o/$(MODE)/` directories. Deterministic builds are enforced by setting `SOURCE_DATE_EPOCH = 0` [build/config.mk:56]().

For details, see [Build Configuration](#10.1).

**Sources:** [build/config.mk:1-76]()

## Makefile Structure

The main `Makefile` orchestrates the build by including specialized build files for different components [Makefile:12-26]().

### Component Inclusion Map

```mermaid
graph TB
    Main["Makefile"]
    Config["build/config.mk"]
    Rules["build/rules.mk"]
    
    ThirdParty["third_party/BUILD.mk"]
    Llamafile["llamafile/BUILD.mk"]
    LlamaCpp["llama.cpp/BUILD.mk"]
    WhisperCpp["whisper.cpp/BUILD.mk"]
    Whisperfile["whisperfile/BUILD.mk"]
    Transcribefile["transcribefile/BUILD.mk"]
    Diffusionfile["diffusionfile/BUILD.mk"]
    Tests["tests/BUILD.mk"]
    
    Main --> Config
    Main --> Rules
    
    Main --> ThirdParty
    Main --> Llamafile
    Main --> LlamaCpp
    Main --> WhisperCpp
    Main --> Whisperfile
    Main --> Transcribefile
    Main --> Diffusionfile
    Main --> Tests
```

Each `BUILD.mk` file defines package-specific sources (`SRCS`), headers (`HDRS`), and compiler flags (e.g., `LLAMAFILE_CPPFLAGS`) [llamafile/BUILD.mk:32-64]().

**Sources:** [Makefile:1-26](), [llamafile/BUILD.mk:1-64]()

## Compilation Pipeline

The `build/rules.mk` file defines pattern rules for compiling different source file types into object files.

### Core Compilation Rules

The pipeline uses standard and extension-preserving rules to handle filename collisions (e.g., when `ggml.c` and `ggml.cpp` exist in the same directory) [build/rules.mk:8-54]().

| Rule | Input | Output | Tool |
|------|-------|--------|------|
| `COMPILE.c` | `.c` | `.o` | `$(CC)` |
| `COMPILE.cc` | `.cc`, `.cpp` | `.o` | `$(CXX)` |
| `o/$(MODE)/%.c` | `.gperf` | `.c` | `build/gperf` |
| `o/$(MODE)/%.zip.o` | Any asset | `.zip.o` | `$(ZIPOBJ)` |

### Dual-Architecture Archives

Static libraries are created with special handling for dual-architecture support [build/rules.mk:68-71]():

```makefile
o/$(MODE)/%.a:
	@mkdir -p $(dir $@)/.aarch64
	$(AR) $(ARFLAGS) $@ $^
	$(AR) $(ARFLAGS) $(dir $@)/.aarch64/$(notdir $@) $(foreach x,$^,$(dir $(x)).aarch64/$(notdir $(x)))
```

This creates both x86_64 and AARCH64 versions of each library, with the ARM version stored in a `.aarch64` subdirectory.

For details, see [Compilation Pipeline](#10.2).

**Sources:** [build/rules.mk:1-115]()

## Multi-Architecture Optimized Kernels

The build system compiles source code into multiple architecture-specific variants within a single build. This is most prominent in the `llamafile` package, which provides runtime CPU dispatch to SIMD implementations [llamafile/BUILD.mk:175-200]().

### CPU Kernel Dispatch Logic

The `llamafile/sgemm.cpp` file acts as a runtime dispatcher, selecting the best kernel based on CPU features detected via `X86_HAVE` or `getauxval(AT_HWCAP)`.

```mermaid
graph TD
    subgraph "Natural Language Space"
    Dispatch["Runtime Dispatcher"]
    X86_Path["x86 SIMD Paths"]
    ARM_Path["ARM SIMD Paths"]
    end

    subgraph "Code Entity Space"
    GemmFuncs["GemmFuncs::funcs"]
    Zen4["llamafile_sgemm_amd_zen4"]
    AVX2["llamafile_sgemm_amd_avx2"]
    ARM82["llamafile_sgemm_arm82"]
    ARM80["llamafile_sgemm_arm80"]
    end

    Dispatch --- GemmFuncs
    X86_Path --- Zen4
    X86_Path --- AVX2
    ARM_Path --- ARM82
    ARM_Path --- ARM80

    GemmFuncs --> Zen4
    GemmFuncs --> AVX2
    GemmFuncs --> ARM82
    GemmFuncs --> ARM80
```

### Specialized Source Groups

| Group | Files | Optimizations |
|-------|-------|---------------|
| **SGEMM** | `tinyblas_cpu_sgemm_*.cpp` | AVX, AVX2, AVX512, Zen4, ARM80, ARM82 [llamafile/BUILD.mk:175-184]() |
| **MIXMUL** | `tinyblas_cpu_mixmul_*.cpp` | Mixture-of-Experts kernels for SIMD [llamafile/BUILD.mk:186-194]() |
| **IQK** | `iqk_mul_mat_*.cpp` | Integer Quantized Kernels (Q4_K, Q8_K) [llamafile/BUILD.mk:198-201]() |

For details, see [Architecture-Specific Builds](#10.3).

**Sources:** [llamafile/BUILD.mk:175-201]()

## GPU Backend Targets

The build system includes standalone targets for building GPU shared libraries (`.so`/`.dll`) that can be loaded at runtime [Makefile:65-80]().

```mermaid
graph LR
    subgraph "Make Targets"
    T_CUDA["make cuda"]
    T_ROCM["make rocm"]
    T_VULKAN["make vulkan"]
    end

    subgraph "Build Scripts"
    S_CUDA["llamafile/cuda.sh"]
    S_ROCM["llamafile/rocm.sh"]
    S_VULKAN["llamafile/vulkan.sh"]
    end

    subgraph "Version Metadata"
    GV["GGML_VERSION"]
    GC["GGML_COMMIT"]
    end

    T_CUDA --> S_CUDA
    T_ROCM --> S_ROCM
    T_VULKAN --> S_VULKAN
    GV -.-> S_CUDA
    GC -.-> S_CUDA
```

- `make cuda`: Builds CUDA backend with TinyBLAS [Makefile:65-67]().
- `make cublas`: Builds CUDA backend using NVIDIA's cuBLAS library [Makefile:69-71]().
- `make rocm`: Builds ROCm backend for AMD GPUs [Makefile:73-75]().
- `make vulkan`: Builds Vulkan backend [Makefile:77-79]().

These targets invoke specialized scripts, passing the `GGML_VERSION` and `GGML_COMMIT` extracted from the submodules [build/config.mk:8-12]().

**Sources:** [Makefile:65-80](), [build/config.mk:8-12]()

## Setup and Patch Management

Before building, the system requires initialization via `make setup` [Makefile:87-128]().

1. **Submodule Initialization**: Fetches `llama.cpp`, `whisper.cpp`, `stable-diffusion.cpp`, `transcribe.cpp`, and `zipalign` [Makefile:92-125]().
2. **Patch Application**: Applies custom llamafile patches to submodules to enable Cosmopolitan support and TUI integration [Makefile:97, 104, 113, 120]().
3. **Toolchain Setup**: Downloads the required `cosmocc` version [Makefile:127]().

If the submodules need to be restored to their original state, `make reset-repo` can be used [Makefile:129-141]().

**Sources:** [Makefile:87-141]()

---

