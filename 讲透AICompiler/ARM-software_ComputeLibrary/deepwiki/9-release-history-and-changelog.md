<!-- source: DeepWiki mcp.deepwiki.com · repo ARM-software/ComputeLibrary · page 9 Release History and Changelog · fetched 2026-11-17 -->

# Release History and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/release_version_and_change_log.dox](docs/user_guide/release_version_and_change_log.dox)
- [tests/BUILD.bazel](tests/BUILD.bazel)

</details>



This page documents the release history and changelog of the ARM Compute Library, providing a comprehensive overview of how the library has evolved over time. It covers the versioning scheme, major releases, significant feature introductions, optimizations, and important changes throughout the development history.

## Release Versioning Scheme

The ARM Compute Library uses a date-based versioning system that follows the pattern `vYY.MM` where:
- `YY` represents the last two digits of the year
- `MM` represents the month number

If multiple releases occur within a single month, an additional sequential number is appended:

```
v17.03   (First release of March 2017)
v17.03.1 (Second release of March 2017)
v17.04   (First release of April 2017)
```

The library typically aims to deliver one major public release with new features per quarter, with intermediate releases primarily containing bug fixes.

Sources: [docs/user_guide/release_version_and_change_log.dox:30-41]()

**Important Notes:** 
- Starting from release v22.05, the 'master' branch was replaced by 'main'. Users should update their clone jobs accordingly.
- After v24.08 release, changelogs are no longer included in the documentation files but can be found in the [GitHub Releases page](https://github.com/ARM-software/ComputeLibrary/releases).

Sources: [docs/user_guide/release_version_and_change_log.dox:40-44]()

## Major Release Timeline

```mermaid
timeline
    title Timeline of Major ARM Compute Library Releases
    section 2017
        v17.03 : First public release of sources
        v17.06 : Fixed point support, OMPScheduler
        v17.09 : Graph API, Memory Manager
        v17.12 : QASYMM8 data type support
    section 2018
        v18.05 : Assembly GEMM interface redesign
        v18.08 : NHWC data layout support
        v18.11 : YOLO layers support
    section 2019
        v19.05 : Per-channel quantization
        v19.11 : Native depthwise convolution
    section 2020
        v20.02 : QASYMM8_SIGNED support
        v20.05 : Bfloat16 data type support
        v20.11 : Softmax interface changes
    section 2021
        v21.02 : SVE/SVE2 support
        v21.05 : Computer vision removed
        v21.08 : Operator API exposed
    section 2022
        v22.05 : Inclusive language changes, 'main' branch
        v22.11 : Experimental dynamic fusion API
    section 2023
        v23.02 : SME/SME2 kernels
        v23.08 : Compute Kernel Writer
    section 2024
        v24.01 : Removed legacy library
        v24.07 : Experimental operators API
        v24.08 : Latest major release
```

Sources: [docs/user_guide/release_version_and_change_log.dox:46-1752]()

## Feature Evolution Across Releases

```mermaid
flowchart TD
    subgraph "Data Types"
        FP32["FP32 (Original)"]
        FP16["FP16 (v17.12)"]
        QASYMM8["QASYMM8 (v17.12)"]
        QASYMM8_SIGNED["QASYMM8_SIGNED (v20.02)"]
        BF16["Bfloat16 (v20.05)"]
        
        FP32 --> FP16
        FP32 --> QASYMM8
        QASYMM8 --> QASYMM8_SIGNED
        FP32 --> BF16
    end
    
    subgraph "Hardware Support"
        NEON["ARM Neon (Original)"]
        OPENCL["OpenCL (Original)"]
        GLES["OpenGL ES (Removed v21.05)"]
        SVE["SVE (v21.02)"]
        SVE2["SVE2 (v21.02)"]
        SME["SME (v23.02)"]
        SME2["SME2 (v23.02)"]
        
        NEON --> SVE --> SME
        SVE --> SVE2 --> SME2
    end
    
    subgraph "API Evolution"
        CORE["Core API (Original)"]
        GRAPH["Graph API (v17.09)"]
        OPERATOR["Operator API (v21.08)"]
        DYNAMIC_FUSION["Dynamic Fusion (v22.11)"]
        EXPERIMENTAL_OPERATORS["Experimental Operators (v24.07)"]
        
        CORE --> GRAPH
        CORE --> OPERATOR
        OPERATOR --> DYNAMIC_FUSION
        DYNAMIC_FUSION --> EXPERIMENTAL_OPERATORS
    end
    
    subgraph "Memory Management"
        BLOB["BlobLifetimeManager (v17.09)"]
        POOL["Memory Pools (v17.09)"]
        OFFSET["OffsetLifetimeManager (v17.09)"]
        SVM["OpenCL SVM Support (v18.05)"]
        
        BLOB --- POOL
        OFFSET --- POOL
        POOL --> SVM
    end
```

Sources: [docs/user_guide/release_version_and_change_log.dox:1549-1614](), [docs/user_guide/release_version_and_change_log.dox:1615-1695]()

## Architecture Changes Over Time

```mermaid
graph LR
    subgraph "Build Evolution"
        direction TB
        SCons["SCons (Original)"]
        CMake["CMake (Added later)"]
        Bazel["Bazel (Added later)"]
        Android["Android.bp"]
    end
    
    subgraph "Validation System"
        direction TB
        BOOST["Boost Framework (Original)"]
        GOOGLE["Google Framework (Original)"]
        CUSTOM["Custom Framework (v17.09)"]
        
        BOOST --> CUSTOM
        GOOGLE --> CUSTOM
    end
    
    subgraph "Backends"
        direction TB
        NEON_BE["Neon Backend"]
        CL_BE["OpenCL Backend"]
        GLES_BE["GLES Backend (Removed v21.05)"]
        
        NEON_BE --- CL_BE
        NEON_BE --- GLES_BE
        CL_BE --- GLES_BE
    end

    subgraph "Layout Support"
        direction TB
        NCHW["NCHW (Original)"]
        NHWC["NHWC (v18.08)"]
        
        NCHW --> NHWC
    end
```

Sources: [docs/user_guide/release_version_and_change_log.dox:1429-1464](), [tests/BUILD.bazel:1-65]()

## Recent Major Releases (2024)

### v24.08 (August 2024)
- Exposed multiple CPU operations using the experimental operators API:
  - CpuAdd, CpuDepthwiseConv2d, CpuElementwiseDivision
  - CpuElementwiseMax, CpuElementwiseMin
  - CpuGemmAssemblyDispatch (low-level API)
  - CpuMul, CpuSub

Sources: [docs/user_guide/release_version_and_change_log.dox:46-55]()

### v24.07 (July 2024)
- Exposed more CPU functions through the experimental operators API:
  - CpuActivation, CpuGemm, CpuGemmConv2d, CpuGemmDirectConv2d
  - CpuTranspose, CpuWinogradConv2d
- Optimized CPU operator memory management
- Added support for mixed sign quantized convolution and dequantized GEMM
- Added SME FP32 kernel for logistic activation function
- Added SME FP16 GEMV kernel
- Changed SME vector length function to use RDSVL instead of static variable
- Added SVE fixed format interleaved BF16 DOT kernel
- Added optimized SME kernel for QASYMM8_SIGNED elementwise multiplication

Sources: [docs/user_guide/release_version_and_change_log.dox:56-73]()

### v24.06 (June 2024)
- Enabled FP16 in multiple Neon kernels for multi_isa + v8a
- Fixed OpenMP thread scheduling for large machines
- Optimized CPU activation functions using LUT-based implementation:
  - Tanh function for FP16

Sources: [docs/user_guide/release_version_and_change_log.dox:74-79]()

### v24.05 (May 2024)
- Added `CLScatter` operator for FP32/16, S32/16/8, U32/16/8 data types
- Various fixes to enable FP16 kernels in armv8a multi_isa builds
- Updated logic in the OpenMP scheduler to exclude LITTLE cores

Sources: [docs/user_guide/release_version_and_change_log.dox:80-84]()

### v24.04 (April 2024)
- Added Bfloat16 data type support for `NEMatMul`
- Added support for SoftMax in SME2 for FP32, FP16, QASYMM8 and QASYMM8_SIGNED
- Added support for in place accumulation to CPU GEMM kernels
- Added low-precision Int8 * Int8 -> FP32 CPU GEMM with dequantization after multiplication
- Added `is_dynamic` flag to `QuantizationInfo` to signal potential changes after configuration
- Performance optimizations:
  - Optimized start-up time of `NEConvolutionLayer` for specific configurations
  - Optimized `NEConvolutionLayer` for large input tensors
  - Optimized `NESoftmaxLayer` for axis != 0

Sources: [docs/user_guide/release_version_and_change_log.dox:85-95]()

### v24.02.1 (February 2024)
- Fixed performance regression in fixed-format kernels
- Fixed compile and runtime errors in arm_compute_validation for Windows on Arm(WoA)

Sources: [docs/user_guide/release_version_and_change_log.dox:96-99]()

### v24.02 (February 2024)
- Replaced template writer with compute kernel writer in dynamic fusion
- Performance optimizations:
  - Parallelized `NEDepthwiseConvolutionLayer` over batches for single row cases

Sources: [docs/user_guide/release_version_and_change_log.dox:100-104]()

### v24.01 (January 2024)
- Removed the legacy 'libarm_compute_core' library (artifact of legacy architecture)
- Expanded GPUTarget list with Mali G720 and G620
- Optimized CPU activation functions:
  - Sigmoid function for FP16 using LUT-based implementation
- New features:
  - Added support for FP16 in all multi_isa builds
- Performance optimizations:
  - Optimized `NESoftmaxLayer`
  - Optimized `NEDepthToSpaceLayer`

Sources: [docs/user_guide/release_version_and_change_log.dox:105-116]()

## Major Feature Additions and Removals

### Key Additions

#### 2017-2019
- v17.03: First major public release of the sources
- v17.09: Experimental Graph support and Memory Manager
- v18.05: Added memory manager support and major interface redesign
- v18.08: Added NHWC data layout support
- v19.05: Added per-channel quantization support

#### 2020-2022
- v20.05: Added Bfloat16 data type support
- v21.02: Added SVE/SVE2 support and upgraded C++ standard to C++14
- v21.08: Exposed Operator API
- v22.11: Added experimental dynamic fusion API

#### 2023-2024
- v23.02: Added SME/SME2 kernels
- v23.08: Added new Compute Kernel Writer (CKW)
- v24.07: Added experimental operators API

### Key Removals
- v21.05: Removed computer vision support from Neon and CL backends
- v21.05: Removed all GLES kernels/functions/tests/examples
- v22.08: Noted that armv7a with Android build would no longer be tested or maintained
- v24.01: Removed the legacy 'libarm_compute_core' library

Sources: [docs/user_guide/release_version_and_change_log.dox:396-496](), [docs/user_guide/release_version_and_change_log.dox:106-107]()

## Validation and Benchmarking Systems

The library includes comprehensive validation and benchmarking frameworks to ensure correctness and performance of the implementations:

```mermaid
flowchart TD
    subgraph "Testing System"
        VF["validation_framework library"]
        VB["arm_compute_validation binary"]
        BB["arm_benchmark binary"]
        
        VF --> VB
        VF --> BB
        VB --> BB
    end
    
    subgraph "Components"
        HELPERS["Validation Helpers"]
        REFERENCE["Reference Implementations"]
        INSTRUMENTS["Benchmark Instruments"]
        
        HELPERS --> VF
        REFERENCE --> VF
        INSTRUMENTS --> BB
    end
    
    subgraph "Test Types"
        UNIT["UNIT Tests"]
        CPP["CPP Tests"]
        NEON["NEON Tests"]
        FIXTURES["Benchmark Fixtures"]
        
        UNIT --> VB
        CPP --> VB
        NEON --> VB
        FIXTURES --> BB
    end
```

Sources: [tests/BUILD.bazel:24-65](), [tests/BUILD.bazel:69-124](), [tests/BUILD.bazel:128-161]()

## Build System Evolution

The ARM Compute Library supports multiple build systems that have evolved over time:

### Current Build Systems
- SCons (original)
- CMake
- Bazel (added later)
- Android.bp

### Special Build Options
- Architecture-specific builds (armv8-a, armv8.2-a+fp16, etc.)
- Fat binary support (added in v21.08)
- Windows on Arm support (added in v22.08, experimental)
- macOS support (added in v21.02)

Sources: [docs/user_guide/release_version_and_change_log.dox:260-269]()

## Conclusion

The ARM Compute Library has evolved significantly since its initial release in 2017, adding support for new hardware features (SVE, SME), data types (FP16, BF16, QASYMM8), and programming models (Graph API, Operator API, Dynamic Fusion). The library continues to be actively developed with a focus on performance optimization, hardware-specific acceleration, and developer-friendly interfaces.

Recent releases have focused on exposing CPU operations through the experimental operators API, optimizing memory management, and improving kernel performance across different hardware targets.

For information about using the library in applications, please see the "Using the Library" page (#7).