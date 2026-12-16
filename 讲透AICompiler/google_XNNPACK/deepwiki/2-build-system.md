<!-- source: DeepWiki mcp.deepwiki.com · repo google/XNNPACK · page 2 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/on-pr-merge-to-master.yml](.github/workflows/on-pr-merge-to-master.yml)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [MODULE.bazel](MODULE.bazel)
- [README.md](README.md)
- [WORKSPACE](WORKSPACE)
- [WORKSPACE.bzlmod](WORKSPACE.bzlmod)
- [bench/gemm-benchmark.h](bench/gemm-benchmark.h)
- [bench/qs8-gemm.cc](bench/qs8-gemm.cc)
- [bench/qu8-gemm.cc](bench/qu8-gemm.cc)
- [build_defs.bzl](build_defs.bzl)
- [cmake/DownloadCpuinfo.cmake](cmake/DownloadCpuinfo.cmake)
- [cmake/DownloadFXdiv.cmake](cmake/DownloadFXdiv.cmake)
- [cmake/DownloadGoogleBenchmark.cmake](cmake/DownloadGoogleBenchmark.cmake)
- [cmake/DownloadGoogleTest.cmake](cmake/DownloadGoogleTest.cmake)
- [cmake/DownloadKleidiAI.cmake](cmake/DownloadKleidiAI.cmake)
- [cmake/DownloadPThreadPool.cmake](cmake/DownloadPThreadPool.cmake)
- [cmake/x64_arm64.toolchain](cmake/x64_arm64.toolchain)
- [emscripten.bzl](emscripten.bzl)
- [include/xnnpack.h](include/xnnpack.h)
- [scripts/build-windows-arm64.cmd](scripts/build-windows-arm64.cmd)
- [scripts/build-windows-x64.cmd](scripts/build-windows-x64.cmd)
- [scripts/build-windows-x86.cmd](scripts/build-windows-x86.cmd)
- [scripts/generate-f32-qs8-vcvt.sh](scripts/generate-f32-qs8-vcvt.sh)
- [scripts/generate-qs8-gemm.sh](scripts/generate-qs8-gemm.sh)
- [scripts/generate-qs8-igemm.sh](scripts/generate-qs8-igemm.sh)
- [src/enums/operator-type.c](src/enums/operator-type.c)
- [src/init.c](src/init.c)
- [src/microparams-init.c](src/microparams-init.c)
- [src/operator-run.c](src/operator-run.c)
- [src/operators/unary-elementwise-nc.c](src/operators/unary-elementwise-nc.c)
- [src/xnnpack/compute.h](src/xnnpack/compute.h)
- [src/xnnpack/config.h](src/xnnpack/config.h)
- [src/xnnpack/gemm.h](src/xnnpack/gemm.h)
- [src/xnnpack/igemm.h](src/xnnpack/igemm.h)
- [src/xnnpack/microfnptr.h](src/xnnpack/microfnptr.h)
- [src/xnnpack/microparams-init.h](src/xnnpack/microparams-init.h)
- [src/xnnpack/microparams.h](src/xnnpack/microparams.h)
- [src/xnnpack/operator-type.h](src/xnnpack/operator-type.h)
- [src/xnnpack/operator.h](src/xnnpack/operator.h)
- [src/xnnpack/params.h](src/xnnpack/params.h)
- [src/xnnpack/simd/f16-avx512fp16.h](src/xnnpack/simd/f16-avx512fp16.h)
- [src/xnnpack/simd/f16-neonfp16arith.h](src/xnnpack/simd/f16-neonfp16arith.h)
- [src/xnnpack/simd/f16-scalar.h](src/xnnpack/simd/f16-scalar.h)
- [src/xnnpack/simd/f32-avx.h](src/xnnpack/simd/f32-avx.h)
- [src/xnnpack/simd/f32-avx2.h](src/xnnpack/simd/f32-avx2.h)
- [src/xnnpack/simd/f32-fma3.h](src/xnnpack/simd/f32-fma3.h)
- [src/xnnpack/vcvt.h](src/xnnpack/vcvt.h)
- [test/f32-qs8-vcvt.cc](test/f32-qs8-vcvt.cc)
- [test/f32-qu8-vcvt.cc](test/f32-qu8-vcvt.cc)
- [test/qu8-gemm-minmax-rndnu.cc](test/qu8-gemm-minmax-rndnu.cc)
- [test/qu8-gemm-minmax-rndnu.yaml](test/qu8-gemm-minmax-rndnu.yaml)
- [test/qu8-igemm-minmax-rndnu.cc](test/qu8-igemm-minmax-rndnu.cc)
- [test/qu8-igemm-minmax-rndnu.yaml](test/qu8-igemm-minmax-rndnu.yaml)
- [test/simd/f16-simd-avx512fp16.cc](test/simd/f16-simd-avx512fp16.cc)
- [test/simd/f16-simd-neonfp16arith.cc](test/simd/f16-simd-neonfp16arith.cc)
- [test/simd/f16-simd-scalar.cc](test/simd/f16-simd-scalar.cc)
- [test/simd/f16-simd.cc.in](test/simd/f16-simd.cc.in)
- [test/simd/f32-simd.cc](test/simd/f32-simd.cc)

</details>



This document describes XNNPACK's build system, which supports multiple platforms and architectures using both Bazel and CMake. XNNPACK is designed to build efficiently across various platforms including x86, ARM, WebAssembly, and RISC-V with architecture-specific optimizations.

## Build System Architecture

XNNPACK uses a dual build system approach, supporting both Bazel and CMake to accommodate different development environments:

```mermaid
graph TD
    subgraph "XNNPACK Build System"
        direction TB
        subgraph "Build Configuration"
            BC["Platform/Architecture Detection"]
            CF["Feature Configuration"]
            CM["Compiler Settings"]
        end

        subgraph "Build Systems"
            BZ["Bazel Build"]
            CM["CMake Build"]
        end

        subgraph "Microkernel Generation"
            MKG["Code Generation Scripts"]
            MKT["Microkernel Templates"]
            MKI["Generated Implementations"]
        end

        BC --> CF
        CF --> BZ
        CF --> CM
        MKG --> MKI
        MKT --> MKG
        MKI --> BZ
        MKI --> CM
    end

    subgraph "Dependencies"
        DEP1["pthreadpool"]
        DEP2["FXdiv"]
        DEP3["cpuinfo"]
        DEP4["GoogleTest (optional)"]
        DEP5["GoogleBenchmark (optional)"]
    end

    DEP1 & DEP2 & DEP3 --> BZ
    DEP1 & DEP2 & DEP3 --> CM
    DEP4 & DEP5 --> BZ
    DEP4 & DEP5 --> CM
```

Sources: [BUILD.bazel:9-45](), [CMakeLists.txt:9-19](), [build_defs.bzl:1-17]()

## Core Build Files

The build system is defined by the following key files:

| File | Purpose |
|------|---------|
| [BUILD.bazel]() | Primary Bazel build file with targets, rules, and configurations |
| [CMakeLists.txt]() | Primary CMake configuration file |
| [build_defs.bzl]() | Bazel build definitions and custom rules |
| [build_params.bzl]() | Parameters and configurations for Bazel build |
| [WORKSPACE]() | Defines external dependencies for Bazel |
| [cmake/*.cmake]() | CMake utility scripts (DownloadCpuinfo.cmake, etc.) |

Sources: [BUILD.bazel](), [CMakeLists.txt](), [build_defs.bzl](), [WORKSPACE:1-20]()

## Bazel Build System

XNNPACK's Bazel build system is organized around modular components and conditional compilation for different architectures.

```mermaid
flowchart TD
    subgraph "Bazel Build Flow"
        direction TB
        WS["WORKSPACE\nExternal Dependencies"] --> BD
        BD["build_defs.bzl\nBuild Rules"] --> BP
        BP["build_params.bzl\nBuild Parameters"] --> BB
        BB["BUILD.bazel\nMain Build File"] --> MK
        MK["microkernel targets"] --> XP
        XP["XNNPACK Target"]
    end

    subgraph "Key Build Rules"
        XL["xnnpack_cc_library"]
        XT["xnnpack_transitive_source_list"]
        XM["xnnpack_min_size_copts"]
        XC["xnnpack_configurable_defines"]
    end

    BD --> XL & XT & XM & XC
    XL & XT & XM & XC --> BB
```

Sources: [BUILD.bazel:9-45](), [build_defs.bzl:1-205]()

### Key Bazel Features

1. **Custom Build Rules**: Defined in `build_defs.bzl` to simplify the creation of library targets.
   ```python
   # Example from build_defs.bzl
   def xnnpack_cc_library(name, **kwargs):
     # Custom library creation rule
   ```

2. **Architecture Detection and Configuration**: 
   - Uses `config_setting` to detect architecture and enable specific features.
   - Conditionally enables SIMD instructions based on architecture.

   ```python
   # Example from BUILD.bazel
   config_setting(
       name = "xnn_enable_arm_fp16_scalar_explicit_true",
       define_values = {"xnn_enable_arm_fp16_scalar": "true"},
   )
   ```

3. **Source Organization**:
   - Microkernels are organized by architecture and instruction set
   - Uses `select()` to conditionally include relevant source files

Sources: [BUILD.bazel:1194-1337](), [build_defs.bzl:312-333]()

### Microkernel Generation

The Bazel build system uses a generator to produce architecture-specific implementation files:

```python
genrule(
    name = "generated_microkernel_lists",
    srcs = glob([
        "**/*.c",
        "**/*.cc",
        "**/*.S",
    ]),
    outs = ([
        "testdata/gen/microkernels.bzl",
        "testdata/cmake/gen/microkernels.cmake",
    ] + ["testdata/gen/" + arch + "_microkernels.bzl" for arch in xnnpack_archs()] +
        ["testdata/cmake/gen/" + arch + "_microkernels.cmake" for arch in xnnpack_archs()]),
    cmd = ("$(location //tools:update_microkernels) " +
           "--output $(RULEDIR)/testdata " +
           "--root_dir %s" % (package_name() if package_name() else ".")),
    compatible_with = [],
    tools = ["//tools:update_microkernels"],
    visibility = ["//:__subpackages__"],
)
```

Sources: [BUILD.bazel:638-656]()

## CMake Build System

The CMake build system is designed to work across multiple platforms with robust architecture detection.

```mermaid
flowchart TD
    subgraph "CMake Build Configuration Flow"
        direction TB
        CM["CMakeLists.txt"] --> PD
        PD["Platform Detection"] --> AD
        AD["Architecture Detection"] --> FE
        FE["Feature Enablement"] --> DM
        DM["Dependency Management"] --> SL
        SL["Source Lists Generation"] --> BC
        BC["Build Configuration"]
    end

    subgraph "Key CMake Components"
        direction LR
        DC["DownloadCpuinfo.cmake"]
        DF["DownloadFXdiv.cmake"]
        DP["DownloadPThreadPool.cmake"]
        DG["DownloadGoogleTest.cmake"]
        GB["DownloadGoogleBenchmark.cmake"]
    end

    DM --> DC & DF & DP & DG & GB
```

Sources: [CMakeLists.txt:9-105](), [cmake/DownloadCpuinfo.cmake](), [cmake/DownloadPThreadPool.cmake]()

### Architecture Detection

The CMake build system detects the target processor and sets appropriate variables:

```cmake
# Determine target processor
IF(CMAKE_OSX_ARCHITECTURES)
  LIST(LENGTH CMAKE_OSX_ARCHITECTURES CMAKE_OSX_ARCHITECTURES_COUNT)
  IF(CMAKE_OSX_ARCHITECTURES_COUNT GREATER 1)
    MESSAGE(FATAL_ERROR "Unsupported XNNPACK build with multiple OSX architectures (${CMAKE_OSX_ARCHITECTURES}). "
      "Specify a single architecture in CMAKE_OSX_ARCHITECTURES and re-configure. ")
  ENDIF()
  IF(NOT CMAKE_OSX_ARCHITECTURES MATCHES "^(x86_64|arm64|arm64e|arm64_32)$")
    MESSAGE(FATAL_ERROR "Unrecognized CMAKE_OSX_ARCHITECTURES value \"${CMAKE_OSX_ARCHITECTURES}\"")
  ENDIF()
  SET(XNNPACK_TARGET_PROCESSOR "${CMAKE_OSX_ARCHITECTURES}")
  ADD_COMPILE_OPTIONS("-Wno-shorten-64-to-32")
ELSEIF(CMAKE_GENERATOR MATCHES "^Visual Studio " AND CMAKE_GENERATOR_PLATFORM)
  # Windows platform detection
ELSE()
  # Default platform detection
ENDIF()
```

Sources: [CMakeLists.txt:66-105]()

### Feature Configuration

CMake provides options to enable or disable specific architecture features:

```cmake
OPTION(XNNPACK_ENABLE_ARM_FP16_SCALAR "Build XNNPACK with ARM FP16 (FP16 data processing) scalar micro-kernels" ON)
OPTION(XNNPACK_ENABLE_ARM_FP16_VECTOR "Build XNNPACK with ARM FP16 (FP16 data processing) vector micro-kernels" ON)
OPTION(XNNPACK_ENABLE_ARM_BF16 "Build XNNPACK with ARM BF16 (BFLOAT16) micro-kernels" ON)
OPTION(XNNPACK_ENABLE_ARM_DOTPROD "Build XNNPACK with ARM DotProd (integer dot product) micro-kernels" ON)
OPTION(XNNPACK_ENABLE_ARM_I8MM "Build XNNPACK with ARM I8MM (8-bit integer matrix multiply accumulate) micro-kernels" ON)
```

Sources: [CMakeLists.txt:108-126]()

### Dependency Management

CMake downloads dependencies if not available on the system:

```cmake
IF(NOT XNNPACK_USE_SYSTEM_LIBS)
  IF(NOT DEFINED CPUINFO_SOURCE_DIR)
    MESSAGE(STATUS "Downloading cpuinfo to ${CMAKE_BINARY_DIR}/cpuinfo-source (define CPUINFO_SOURCE_DIR to avoid it)")
    CONFIGURE_FILE(cmake/DownloadCpuinfo.cmake "${CMAKE_BINARY_DIR}/cpuinfo-download/CMakeLists.txt")
    EXECUTE_PROCESS(COMMAND "${CMAKE_COMMAND}" -G "${CMAKE_GENERATOR}" .
      WORKING_DIRECTORY "${CMAKE_BINARY_DIR}/cpuinfo-download")
    EXECUTE_PROCESS(COMMAND "${CMAKE_COMMAND}" --build .
      WORKING_DIRECTORY "${CMAKE_BINARY_DIR}/cpuinfo-download")
    SET(CPUINFO_SOURCE_DIR "${CMAKE_BINARY_DIR}/cpuinfo-source" CACHE STRING "cpuinfo source directory")
  ENDIF()
  # Similar blocks for other dependencies
ENDIF()
```

Sources: [CMakeLists.txt:387-446]()

## Microkernel and Architecture Support

A core feature of XNNPACK's build system is its ability to support different architectures through specialized microkernel implementations.

```mermaid
graph TD
    subgraph "Architecture Support System"
        direction TB
        subgraph "Architecture Detection"
            AD["Detect Processor Type"] --> AO[Architecture Options]
            AO --> FC[Feature Configuration]
        end

        subgraph "Microkernel Selection"
            MKS["Source Generation Scripts\ngenerate-*.sh"] --> MKT["Microkernel Templates\n*.c.in files"]
            MKT --> MKI["Generated Implementations\n*.c files"]
            MKI --> MKR["Runtime Dispatch\nconfigs/*.c"]
        end
        
        FC --> MKS
    end

    subgraph "Architecture Layer"
        direction LR
        ARM["ARM\n(NEON, SVE, SME)"]
        X86["x86\n(SSE, AVX, AVX2, AVX512)"]
        WASM["WebAssembly\n(SIMD, Relaxed SIMD)"]
        RISCV["RISC-V\n(Vector Extension)"]
        HVX["Hexagon HVX"]
    end

    ARM & X86 & WASM & RISCV & HVX --> AD
```

Sources: [CMakeLists.txt:66-105](), [BUILD.bazel:264-284](), [scripts/generate-qs8-gemm.sh](), [scripts/generate-qs8-igemm.sh]()

### Conditional Compilation by Architecture

Both Bazel and CMake conditionally include architecture-specific code:

#### Bazel Example:
```python
# Generated for each architecture
[
    xnnpack_cc_library_for_arch(
        name = arch + "_prod_microkernels",
        srcs = prod_asm_srcs_for_arch(arch) + prod_c_srcs_for_arch(arch),
        arch = arch,
        compatible_with = [],
        defines = xnnpack_configurable_defines(),
        # Internal build flag.
        tags = ["nobuilder"],
        deps = MICROKERNEL_DEPS,
    )
    for arch in xnnpack_archs()
]
```

Sources: [BUILD.bazel:667-690]()

#### CMake Example:
```cmake
# ARM-specific microkernel inclusion
IF(XNNPACK_TARGET_PROCESSOR STREQUAL "arm")
  LIST(APPEND PROD_MICROKERNEL_SRCS ${PROD_ARMSIMD32_MICROKERNEL_SRCS})
  LIST(APPEND PROD_MICROKERNEL_SRCS ${PROD_NEON_MICROKERNEL_SRCS})
  LIST(APPEND PROD_MICROKERNEL_SRCS ${PROD_NEONFP16_MICROKERNEL_SRCS})
  LIST(APPEND PROD_MICROKERNEL_SRCS ${PROD_NEONFMA_MICROKERNEL_SRCS})
  LIST(APPEND PROD_MICROKERNEL_SRCS ${PROD_NEONV8_MICROKERNEL_SRCS})
  IF(XNNPACK_ENABLE_ARM_FP16_SCALAR)
    LIST(APPEND PROD_MICROKERNEL_SRCS ${PROD_FP16ARITH_MICROKERNEL_SRCS})
  ENDIF()
  # More architecture-specific inclusions
ENDIF()
```

Sources: [CMakeLists.txt:581-623]()

## Dependency Management

The build system handles dependencies differently for Bazel and CMake.

### Bazel Dependencies

Bazel dependencies are managed through the WORKSPACE file:

```python
# Google Test framework, used by most unit-tests.
http_archive(
    name = "com_google_googletest",
    sha256 = "648b9430fca63acc68c59ee98f624dcbcd9c24ea6b278c306ab6b7f49f62034a",
    strip_prefix = "googletest-d144031940543e15423a25ae5a8a74141044862f",
    urls = ["https://github.com/google/googletest/archive/d144031940543e15423a25ae5a8a74141044862f.zip"],
)

# FXdiv library, used for repeated integer division by the same factor
http_archive(
    name = "FXdiv",
    sha256 = "ab7dfb08829bee33dca38405d647868fb214ac685e379ec7ef2bebcd234cd44d",
    strip_prefix = "FXdiv-b408327ac2a15ec3e43352421954f5b1967701d1",
    urls = ["https://github.com/Maratyszcza/FXdiv/archive/b408327ac2a15ec3e43352421954f5b1967701d1.zip"],
)
```

Sources: [WORKSPACE:54-81]()

### CMake Dependencies

CMake dependencies are downloaded and configured during the build process:

```cmake
IF(NOT XNNPACK_USE_SYSTEM_LIBS)
  IF(NOT DEFINED CPUINFO_SOURCE_DIR)
    MESSAGE(STATUS "Downloading cpuinfo to ${CMAKE_BINARY_DIR}/cpuinfo-source (define CPUINFO_SOURCE_DIR to avoid it)")
    CONFIGURE_FILE(cmake/DownloadCpuinfo.cmake "${CMAKE_BINARY_DIR}/cpuinfo-download/CMakeLists.txt")
    EXECUTE_PROCESS(COMMAND "${CMAKE_COMMAND}" -G "${CMAKE_GENERATOR}" .
      WORKING_DIRECTORY "${CMAKE_BINARY_DIR}/cpuinfo-download")
    EXECUTE_PROCESS(COMMAND "${CMAKE_COMMAND}" --build .
      WORKING_DIRECTORY "${CMAKE_BINARY_DIR}/cpuinfo-download")
    SET(CPUINFO_SOURCE_DIR "${CMAKE_BINARY_DIR}/cpuinfo-source" CACHE STRING "cpuinfo source directory")
  ENDIF()
  # Similar blocks for other dependencies
ENDIF()
```

Sources: [CMakeLists.txt:387-446]()

## Microkernel Generation System

A critical part of XNNPACK's build system is the microkernel generation process that creates optimized implementations for different architectures.

```mermaid
flowchart TD
    subgraph "Microkernel Generation System"
        direction TB
        TEMPL["Template Files\n*.c.in"] --> GENSCR["Generation Scripts\ngenerate-*.sh"]
        GENSCR --> XNGEN["XNGEN Tool\ntools/xngen"]
        XNGEN --> IMPLS["Generated Implementations\n*.c files"]
        IMPLS --> CONF["Config Registration\nsrc/configs/*.c"]
        CONF --> DISP["Runtime Dispatch"]
    end

    subgraph "Architecture Parameters"
        ARM["ARM Parameters"]
        X86["x86 Parameters"]
        WASM["WebAssembly Parameters"]
        RISCV["RISC-V Parameters"]
    end

    ARM & X86 & WASM & RISCV --> GENSCR
```

Sources: [scripts/generate-qs8-gemm.sh:1-40](), [scripts/generate-qs8-igemm.sh:1-14]()

Example of microkernel generation script:

```bash
# From generate-qs8-gemm.sh
tools/xngen src/qs8-gemm/scalar.c.in -D MR=1 -D NR=2 -D REQUANTIZATION= -D VARIANT= -D DATATYPE=QD8 -D WASM=0 -o src/qd8-f32-qc8w-gemm/gen/qd8-f32-qc8w-gemm-1x2-minmax-scalar.c
```

Sources: [scripts/generate-qs8-gemm.sh:8-39]()

## Build Configuration Options

Both build systems offer configuration options to customize the build.

### Bazel Configuration Options

Bazel configurations are defined through build flags and config_setting rules:

```python
# Enables usage of ARM FP16 (FP16 arithmetics) scalar kernels.
config_setting(
    name = "xnn_enable_arm_fp16_scalar_explicit_true",
    define_values = {"xnn_enable_arm_fp16_scalar": "true"},
)

# Disables usage of ARM FP16 (FP16 arithmetics) scalar kernels.
config_setting(
    name = "xnn_enable_arm_fp16_scalar_explicit_false",
    define_values = {"xnn_enable_arm_fp16_scalar": "false"},
)
```

Sources: [BUILD.bazel:1194-1206]()

### CMake Configuration Options

CMake options provide similar configurability:

```cmake
OPTION(XNNPACK_LIBRARY_TYPE "Type of library (shared, static, or default) to build" "default")
OPTION(XNNPACK_ENABLE_ASSEMBLY "Build XNNPACK with assembly micro-kernels" ON)
OPTION(XNNPACK_ENABLE_MEMOPT "Build XNNPACK with optimized memory allocation scheme" ON)
OPTION(XNNPACK_ENABLE_SPARSE "Build XNNPACK with graph rewriting for sparse inference" ON)
OPTION(XNNPACK_BUILD_LIBRARY "Build XNNPACK library" ON)
OPTION(XNNPACK_BUILD_TESTS "Build XNNPACK unit tests" ON)
OPTION(XNNPACK_BUILD_ALL_MICROKERNELS "Builds all XNNPACK Microkernels" ON)
OPTION(XNNPACK_BUILD_BENCHMARKS "Build XNNPACK benchmarks" ON)
OPTION(XNNPACK_BUILD_WITH_LIBM "Build XNNPACK with libm, can turn off on Windows to avoid mutiple math functions issue." ON)
OPTION(XNNPACK_USE_SYSTEM_LIBS "Use system-provided dependency libraries" OFF)
```

Sources: [CMakeLists.txt:44-61]()

## CI/CD Integration

The build system includes GitHub Actions workflows for continuous integration:

```yaml
name: Build and Run Tests

jobs:
  cmake-linux-x86_64:
    runs-on: 'ubuntu-24.04-8core'
    steps:
      - uses: actions/checkout@v4
      - name: Update apt
        run: |
          echo 'set man-db/auto-update false' | sudo debconf-communicate >/dev/null
          sudo dpkg-reconfigure man-db
          sudo apt update
      - name: Install ninja
        run: sudo apt install ninja-build
      - name: Setup ccache
        uses: hendrikmuhs/ccache-action@v1.2
      - name: Configure and build
        run: scripts/build-local.sh
      - name: Run tests
        if: ${{ inputs.run-tests }}
        run: ctest --output-on-failure --parallel $(nproc)
        working-directory: ${{ github.workspace }}/build/local
```

Sources: [.github/workflows/build.yml:22-46]()

## Cross-Compilation Support

The build system supports cross-compilation for various architectures:

```yaml
cmake-linux-armhf:
  runs-on: arm-ubuntu-arm-22.04-8core
  steps:
    # Setup steps omitted
    - name: Install armhf cross-toolchain
      run: sudo apt install crossbuild-essential-armhf
    - name: Configure and build
      run: scripts/build-linux-armhf.sh -DCMAKE_BUILD_TYPE=Release
    - name: Link the armhf loader to run the test binaries
      run: sudo ln -s /usr/arm-linux-gnueabihf/lib/ld-linux-armhf.so.3 /usr/lib/ld-linux-armhf.so.3
    - name: Run tests
      env:
        LD_LIBRARY_PATH: /usr/arm-linux-gnueabihf/lib/:${{ env.LD_LIBRARY_PATH }}
      run: ctest --output-on-failure --parallel $(nproc)
```

Sources: [.github/workflows/build.yml:74-104]()

## Conclusion

XNNPACK's build system is designed to handle the complexity of building highly optimized neural network operators across multiple architectures and platforms. It uses both Bazel and CMake to provide flexibility for different development environments, with robust architecture detection, microkernel generation, and dependency management systems. The conditional compilation and configuration options allow for fine-tuning of the build for specific target platforms and use cases.

---

