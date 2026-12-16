<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · page 8 Build System and Development · fetched 2026-11-19 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/cinn.cmake](cmake/cinn.cmake)
- [cmake/cinn/core.cmake](cmake/cinn/core.cmake)
- [cmake/cudnn.cmake](cmake/cudnn.cmake)
- [cmake/external/pocketfft.cmake](cmake/external/pocketfft.cmake)
- [cmake/external/xpu.cmake](cmake/external/xpu.cmake)
- [cmake/generic.cmake](cmake/generic.cmake)
- [cmake/inference_lib.cmake](cmake/inference_lib.cmake)
- [cmake/python_module.cmake](cmake/python_module.cmake)
- [paddle/cinn/CMakeLists.txt](paddle/cinn/CMakeLists.txt)
- [paddle/fluid/distributed/CMakeLists.txt](paddle/fluid/distributed/CMakeLists.txt)
- [paddle/fluid/distributed/common/CMakeLists.txt](paddle/fluid/distributed/common/CMakeLists.txt)
- [paddle/fluid/distributed/common/afs_wrapper.cc](paddle/fluid/distributed/common/afs_wrapper.cc)
- [paddle/fluid/distributed/common/afs_wrapper.h](paddle/fluid/distributed/common/afs_wrapper.h)
- [paddle/fluid/distributed/ps/table/accessor.h](paddle/fluid/distributed/ps/table/accessor.h)
- [paddle/fluid/distributed/ps/table/depends/rocksdb_wrapper.h](paddle/fluid/distributed/ps/table/depends/rocksdb_wrapper.h)
- [paddle/fluid/pir/transforms/general/add_shadow_output_after_dead_parameter_pass.cc](paddle/fluid/pir/transforms/general/add_shadow_output_after_dead_parameter_pass.cc)
- [paddle/fluid/pir/transforms/general/add_shadow_output_after_dead_parameter_pass.h](paddle/fluid/pir/transforms/general/add_shadow_output_after_dead_parameter_pass.h)
- [paddle/phi/api/profiler/profiler.cc](paddle/phi/api/profiler/profiler.cc)
- [paddle/phi/backends/dynload/dynamic_loader.cc](paddle/phi/backends/dynload/dynamic_loader.cc)
- [paddle/phi/backends/dynload/nvtx.h](paddle/phi/backends/dynload/nvtx.h)
- [paddle/phi/core/platform/CMakeLists.txt](paddle/phi/core/platform/CMakeLists.txt)
- [paddle/phi/core/platform/device/xpu/xpu_profiler.cc](paddle/phi/core/platform/device/xpu/xpu_profiler.cc)
- [paddle/phi/core/platform/device/xpu/xpu_profiler.h](paddle/phi/core/platform/device/xpu/xpu_profiler.h)
- [paddle/phi/core/platform/profiler.cc](paddle/phi/core/platform/profiler.cc)
- [paddle/phi/core/platform/profiler_helper.h](paddle/phi/core/platform/profiler_helper.h)
- [paddle/phi/kernels/CMakeLists.txt](paddle/phi/kernels/CMakeLists.txt)
- [paddle/phi/kernels/fusion/gpu/fused_transpose_split_quant_kernel.cu](paddle/phi/kernels/fusion/gpu/fused_transpose_split_quant_kernel.cu)
- [paddle/phi/kernels/fusion/gpu/fused_transpose_split_quant_kernel.h](paddle/phi/kernels/fusion/gpu/fused_transpose_split_quant_kernel.h)
- [python/env_dict.py.in](python/env_dict.py.in)
- [python/paddle/base/framework.py](python/paddle/base/framework.py)
- [python/paddle/incubate/nn/functional/__init__.py](python/paddle/incubate/nn/functional/__init__.py)
- [python/paddle/incubate/nn/functional/fp8.py](python/paddle/incubate/nn/functional/fp8.py)
- [python/setup.py.in](python/setup.py.in)
- [setup.py](setup.py)
- [test/ir/inference/CMakeLists.txt](test/ir/inference/CMakeLists.txt)
- [test/ir/inference/test_inference_predictor_run_pir.py](test/ir/inference/test_inference_predictor_run_pir.py)
- [test/ir/inference/test_onednn_conv_hard_sigmoid_fuse_pass.py](test/ir/inference/test_onednn_conv_hard_sigmoid_fuse_pass.py)
- [test/ir/inference/test_onednn_conv_hard_swish_fuse_pass.py](test/ir/inference/test_onednn_conv_hard_swish_fuse_pass.py)
- [test/ir/inference/test_save_optimized_model_pass.py](test/ir/inference/test_save_optimized_model_pass.py)
- [test/legacy_test/CMakeLists.txt](test/legacy_test/CMakeLists.txt)
- [test/legacy_test/test_fused_transpose_split_quant_op.py](test/legacy_test/test_fused_transpose_split_quant_op.py)
- [tools/parallel_UT_rule.py](tools/parallel_UT_rule.py)
- [tools/static_mode_white_list.py](tools/static_mode_white_list.py)
- [tools/windows/run_unittests.sh](tools/windows/run_unittests.sh)
- [tools/xpu/pack_paddle_dependence.sh](tools/xpu/pack_paddle_dependence.sh)

</details>



This document describes PaddlePaddle's build infrastructure, including CMake configuration, dependency management, kernel compilation, testing framework, and code generation systems. For information about specific hardware backends and their operation implementations, see [Hardware Backends](#7). For details on operator definitions and registration, see [Operator System](#2.1).

---

## Overview

PaddlePaddle uses CMake as its primary build system, with Python setuptools for package distribution. The build system manages:

- Multi-backend kernel compilation (CPU, GPU, XPU, etc.)
- External dependency integration (CUDA, cuDNN, TensorRT, XPU libraries)
- Conditional compilation based on hardware capabilities
- Comprehensive testing infrastructure with parallel execution
- Automated code generation for operators and Python bindings

The build process produces:
- Core C++ libraries (`libpaddle.so`, `libphi.so`)
- Python wheel packages with hardware-specific binaries
- Development headers for C++ API usage

---

## CMake Build System

### Top-Level Configuration

The root `CMakeLists.txt` orchestrates the entire build process:

```mermaid
graph TB
    CMakeRoot["CMakeLists.txt:1-1000"]
    
    subgraph "Configuration Phase"
        Options["Build Options<br/>WITH_GPU, WITH_XPU, etc."]
        SystemDetection["System Detection<br/>CUDA, Python version"]
        ExternalDeps["cmake/external/*.cmake"]
    end
    
    subgraph "Compilation Targets"
        PhiKernels["paddle/phi/kernels/<br/>CMakeLists.txt"]
        Common["paddle/common"]
        Fluid["paddle/fluid"]
        Python["python/setup.py.in"]
    end
    
    subgraph "Output"
        SharedLibs["libpaddle.so<br/>libphi.so"]
        StaticLibs["libphi.a<br/>libcommon.a"]
        WheelPkg["paddlepaddle.whl"]
    end
    
    CMakeRoot --> Options
    Options --> SystemDetection
    SystemDetection --> ExternalDeps
    
    ExternalDeps --> PhiKernels
    ExternalDeps --> Common
    ExternalDeps --> Fluid
    
    PhiKernels --> SharedLibs
    Common --> StaticLibs
    Fluid --> SharedLibs
    
    Python --> WheelPkg
```

**Key Build Options:**

| Option | Default | Description |
|--------|---------|-------------|
| `WITH_GPU` | Auto-detected | Enable NVIDIA GPU support |
| `WITH_ROCM` | OFF | Enable AMD ROCm support |
| `WITH_XPU` | OFF | Enable Baidu Kunlun XPU |
| `WITH_XPU_XRE5` | OFF | Use XPU Runtime Environment 5 |
| `WITH_TENSORRT` | OFF | Enable TensorRT integration |
| `WITH_CINN` | OFF | Enable CINN compiler |
| `WITH_ONEDNN` | OFF | Enable OneDNN (Intel MKL-DNN) |
| `WITH_TESTING` | ON | Build unit tests |
| `WITH_SHARED_PHI` | ON | Build phi as shared library |

Sources: [CMakeLists.txt:1-150](), [cmake/init.cmake]()

### Build Rules and Functions

The `cmake/generic.cmake` file defines CMake functions that mirror Bazel-like build rules:

```mermaid
graph LR
    subgraph "Build Functions"
        cc_library["cc_library()<br/>Static/shared C++ libs"]
        cc_test["cc_test()<br/>GoogleTest binaries"]
        cc_binary["cc_binary()<br/>Executables"]
        nv_library["nv_library()<br/>CUDA libraries"]
        nv_test["nv_test()<br/>CUDA tests"]
    end
    
    subgraph "Usage Pattern"
        Define["Define target<br/>name, SRCS, DEPS"]
        Compile["Compile sources"]
        Link["Link dependencies"]
        Register["Register with CMake"]
    end
    
    cc_library --> Define
    cc_test --> Define
    nv_library --> Define
    
    Define --> Compile
    Compile --> Link
    Link --> Register
```

**Example: `cc_library` function** from [cmake/generic.cmake:150-250]():

```cmake
# Creates a static or shared library
cc_library(phi_kernel 
    SRCS kernel1.cc kernel2.cc
    DEPS phi_context phi_dtype
    SHARED)
```

The function handles:
- Source file compilation with appropriate flags
- Dependency resolution and linking
- cpplint style checking
- Installation rules

Sources: [cmake/generic.cmake:1-1500]()

### External Dependencies Management

External dependencies are managed through individual CMake modules in `cmake/external/`:

```mermaid
graph TB
    subgraph "Dependency Categories"
        CUDA["CUDA Ecosystem<br/>cudnn.cmake<br/>tensorrt.cmake"]
        XPU["XPU Ecosystem<br/>xpu.cmake"]
        CPU["CPU Libraries<br/>mkl.cmake<br/>openblas.cmake"]
        Other["Other<br/>gtest.cmake<br/>protobuf.cmake"]
    end
    
    subgraph "XPU Dependency Resolution"
        XPU --> XRE["XRE Runtime<br/>libxpuapi.so<br/>libxpurt.so"]
        XPU --> XHPC["XHPC Libraries<br/>libxpu_blas.so<br/>libxpu_dnn.so"]
        XPU --> XCCL["XCCL Collective<br/>libbkcl.so"]
        XPU --> XFT["XFT FastTransformer<br/>libxft.so"]
    end
    
    subgraph "Download Strategy"
        CheckLocal["Check XPU_LIB_ROOT<br/>environment variable"]
        DownloadURL["Download from<br/>klx-sdk-release-public"]
        ExtractInstall["Extract to<br/>THIRD_PARTY_PATH/xpu"]
    end
    
    XPU --> CheckLocal
    CheckLocal -->|Not found| DownloadURL
    CheckLocal -->|Found| ExtractInstall
    DownloadURL --> ExtractInstall
```

**XPU Dependency Configuration** from [cmake/external/xpu.cmake:15-200]():

The XPU configuration determines URLs based on platform and XRE version:

| Platform | XRE Version | Directory Pattern |
|----------|-------------|-------------------|
| Ubuntu 20.04 x86_64 | 5.7.0.0 | `xre-ubuntu_2004-x86_64-${VERSION}` |
| Kylin v10 aarch64 | 5.7.0.0 | `xre-kylin_v10_server-aarch64-${VERSION}` |
| BDCentOS x86_64 | 4.32.0.1 | `xre-bdcentos_x86_64` |

Version constants are defined at [cmake/external/xpu.cmake:37-74]():
- `XPU_XRE_BASE_VERSION`: "5.7.0.0" or "4.32.0.1"
- `XPU_XHPC_BASE_DATE`: "dev/20251106"
- `XPU_XCCL_BASE_VERSION`: "3.0.3.4"
- `XPU_XFT_BASE_VERSION`: "20250507/xpu3"

Sources: [cmake/external/xpu.cmake:1-423](), [cmake/cudnn.cmake:1-100]()

---

## Hardware Backend Configuration

### Build-Time Backend Selection

The build system conditionally compiles kernels based on enabled backends:

```mermaid
graph TB
    subgraph "CMake Configuration"
        Options["Build Options<br/>-DWITH_GPU=ON<br/>-DWITH_XPU=ON"]
    end
    
    subgraph "Conditional Compilation"
        GPUCheck{{"WITH_GPU?"}}
        XPUCheck{{"WITH_XPU?"}}
        CUDAVersion{{"CUDA >= 12.0?"}}
        XPUVersion{{"WITH_XPU_XRE5?"}}
    end
    
    subgraph "Kernel Files"
        GPUKernels["gpu/*.cu<br/>gpudnn/*.cu"]
        XPUKernels["xpu/*.cc"]
        CUTLASSKernels["cutlass/*.cu"]
        MOEKernels["moe_*.cu<br/>fp8_*.cu"]
    end
    
    Options --> GPUCheck
    Options --> XPUCheck
    
    GPUCheck -->|Yes| CUDAVersion
    CUDAVersion -->|Yes| MOEKernels
    CUDAVersion -->|No| GPUKernels
    
    GPUCheck -->|Yes| GPUKernels
    GPUKernels --> CUTLASSKernels
    
    XPUCheck -->|Yes| XPUVersion
    XPUVersion --> XPUKernels
```

### Platform-Specific Kernel Filtering

From [paddle/phi/kernels/CMakeLists.txt:54-110](), the build system removes unsupported kernels:

**CUDA 12.0+ Requirements** (lines 54-85):
```cmake
if(((WITH_GPU) AND (CUDA_VERSION VERSION_LESS 12.0))
   OR APPLE OR WIN32 OR WITH_ROCM)
  list(REMOVE_ITEM kernel_cu
    "legacy/gpu/moe_ops_partial_nosoftmaxtopk_kernel.cu"
    "legacy/gpu/fp8_gemm_blockwise_kernel.cu"
    "fusion/gpu/fused_act_dequant_kernel.cu"
    "fusion/gpu/fused_stack_transpose_quant_kernel.cu"
    ...)
endif()
```

**Architecture-Specific Requirements** (lines 94-109):
```cmake
set(has_arch_ge80 FALSE)
foreach(arch ${NVCC_ARCH_BIN})
  if(${arch} GREATER_EQUAL 80)
    set(has_arch_ge80 TRUE)
  endif()
endforeach()

if(NOT has_arch_ge80 OR (CUDA_VERSION VERSION_LESS 12.0))
  list(REMOVE_ITEM kernel_gpu 
    "gpu/moe_permute_kernel.cu"
    "gpu/moe_unpermute_kernel.cu")
endif()
```

Sources: [paddle/phi/kernels/CMakeLists.txt:1-400]()

### XPU-Specific Configuration

XPU compilation requires additional library linkage. From [cmake/external/xpu.cmake:266-412]():

```mermaid
graph LR
    subgraph "XPU XRE5 Libraries"
        XBLAS["libxpu_blas.so<br/>BLAS operations"]
        XPUDNN["libxpu_dnn.so<br/>DNN operations"]
        XFA["libxpu_flash_attention.so<br/>Flash attention"]
        XPURT["libxpurt.so<br/>Runtime"]
    end
    
    subgraph "CMake Target"
        xpulib["xpulib<br/>dummy static library"]
    end
    
    subgraph "Conditional Linking"
        XRE5Check{{"WITH_XPU_XRE5?"}}
        MKLCheck{{"WITH_MKL?"}}
    end
    
    XRE5Check -->|Yes| XBLAS
    XRE5Check -->|Yes| XPUDNN
    XRE5Check -->|Yes| XFA
    XRE5Check -->|Yes| XPURT
    
    XBLAS --> xpulib
    XPUDNN --> xpulib
    XFA --> xpulib
    XPURT --> xpulib
    
    MKLCheck -->|No| XPUDNN_OMP["libomp.so"]
    XPUDNN_OMP --> xpulib
```

The `xpulib` dummy target aggregates all XPU dependencies. From [cmake/external/xpu.cmake:379-395]():

```cmake
if(WITH_XPU_XRE5)
  target_link_libraries(xpulib
    ${XPU_RT_LIB}
    ${XPU_CUDA_RT_LIB}
    ${XPU_XBLAS_LIB}
    ${XPU_API_LIB}
    ${XPU_XFA_LIB}
    ${XPU_XPUDNN_LIB}
    ${XPU_ML_LIB})
endif()
```

Sources: [cmake/external/xpu.cmake:266-412]()

---

## Kernel Compilation

### Kernel Organization and Selection

Kernel source files are organized by backend and collected through glob patterns:

```mermaid
graph TB
    subgraph "Kernel Directory Structure"
        Root["paddle/phi/kernels/"]
        
        CPU["cpu/*.cc<br/>CPU implementations"]
        GPU["gpu/*.cu<br/>General GPU kernels"]
        GPUDNN["gpudnn/*.cu<br/>cuDNN-based kernels"]
        XPU["xpu/*.cc<br/>XPU implementations"]
        KPS["kps/*.cu<br/>Kernel primitives"]
        Fusion["fusion/gpu/*.cu<br/>Fused operators"]
    end
    
    subgraph "Compilation Flow"
        Glob["file(GLOB kernel_cu ...)"]
        Filter["Conditional removal<br/>based on capabilities"]
        Compile["Compilation units"]
        Library["phi_kernel library"]
    end
    
    Root --> CPU
    Root --> GPU
    Root --> GPUDNN
    Root --> XPU
    Root --> KPS
    Root --> Fusion
    
    GPU --> Glob
    GPUDNN --> Glob
    KPS --> Glob
    Fusion --> Glob
    
    Glob --> Filter
    Filter --> Compile
    Compile --> Library
```

From [paddle/phi/kernels/CMakeLists.txt:28-51]():

```cmake
file(GLOB kernel_cu RELATIVE "${CMAKE_CURRENT_SOURCE_DIR}"
  "gpudnn/*.cu"
  "kps/*.cu"
  "stride/*.cu"
  "legacy/kps/*.cu"
  "legacy/gpu/*.cu"
  "selected_rows/gpu/*.cu"
  "sparse/gpu/*.cu"
  "strings/gpu/*.cu"
  "fusion/fp8_gemm/fp8_gemm_with_cublasLt/*.cu"
  "fusion/gpu/*.cu")
```

### CUTLASS Integration

CUTLASS kernels require code generation for different GPU architectures. From [paddle/phi/kernels/CMakeLists.txt:115-258]():

```mermaid
graph TB
    subgraph "CUTLASS Codegen"
        Script1["gemm_epilogue/compile.sh"]
        Script2["conv2d/compile.sh"]
        Script3["generate_kernels.py"]
    end
    
    subgraph "Generated Code"
        GemmEpilogue["autogen/*.cu<br/>GEMM epilogue kernels"]
        MemEff["autogen/*.h<br/>Memory efficient attention"]
        FpAIntB["fpA_intB_gemm/autogen/*.cu<br/>Mixed precision GEMM"]
    end
    
    subgraph "Build Artifacts"
        Custom1["gemm_epilogue_compile_script"]
        Custom2["fused_conv2d_add_act_compile_script"]
    end
    
    Script1 --> GemmEpilogue
    Script2 --> GemmEpilogue
    Script3 --> MemEff
    
    GemmEpilogue --> Custom1
    MemEff --> Custom2
    FpAIntB --> Custom2
    
    Custom1 --> Library["libphi.so"]
    Custom2 --> Library
```

The build system executes Python scripts to generate architecture-specific CUTLASS kernels:

```cmake
execute_process(
  COMMAND ${PYTHON_EXECUTABLE}
    ${PADDLE_SOURCE_DIR}/paddle/phi/kernels/fusion/cutlass/
    memory_efficient_attention/generate_kernels.py
    --cuda_arch "${NVCC_ARCH_BIN}"
    --gen_dir "autogen_tmp"
  RESULT_VARIABLE memory_efficient_attention_gen_res)
```

Generated files are copied from `autogen_tmp/` to `autogen/` only if they differ, minimizing rebuilds.

Sources: [paddle/phi/kernels/CMakeLists.txt:115-258]()

### Conditional Kernel Compilation

The build system maintains lists of kernels that require specific hardware features:

**Example: FP8 and MOE Kernels** from [paddle/phi/kernels/CMakeLists.txt:58-85]():

These kernels are removed unless CUDA >= 12.0 on Linux:
- `fp8_gemm_blockwise_kernel.cu`
- `fp8_quant_blockwise_kernel.cu`
- `moe_gate_dispatch_and_quant_kernel.cu`
- `fused_act_dequant_kernel.cu`
- `fused_stack_transpose_quant_kernel.cu`
- `fused_transpose_split_quant_kernel.cu`
- `fused_weighted_swiglu_act_quant_kernel.cu`

**Example: cuDNN Frontend Kernels** from [paddle/phi/kernels/CMakeLists.txt:260-270]():

```cmake
if(NOT WITH_CUDNN_FRONTEND)
  list(REMOVE_ITEM kernel_cu
    "fusion/gpu/fused_scale_bias_relu_conv_bn_kernel.cu"
    "fusion/gpu/fused_dot_product_attention_op.cu"
    "fusion/gpu/max_pool2d_v2_kernel.cu")
endif()
```

Sources: [paddle/phi/kernels/CMakeLists.txt:54-270]()

---

## Testing Infrastructure

### Test Organization

PaddlePaddle's testing infrastructure uses CMake to discover and configure Python unit tests:

```mermaid
graph TB
    subgraph "Test Discovery"
        Glob["file(GLOB TEST_OPS<br/>test_*.py)"]
        Filter["Platform-specific<br/>removal lists"]
        Categorize["Categorize:<br/>TRT, OneDNN, XPU"]
    end
    
    subgraph "Test Execution Functions"
        PyTest["py_test_modules()<br/>Python unittest"]
        BashTest["bash_test_modules()<br/>Shell script wrapper"]
        ParallelBash["parallel_bash_test_modules()<br/>Parallel execution"]
    end
    
    subgraph "Test Configuration"
        Envs["Environment variables<br/>FLAGS_*, CUDA_VISIBLE_DEVICES"]
        Timeout["Timeout settings<br/>Per-test overrides"]
        Labels["Test labels<br/>RUN_TYPE=INFER/EXCLUSIVE"]
    end
    
    Glob --> Filter
    Filter --> Categorize
    
    Categorize --> PyTest
    Categorize --> BashTest
    Categorize --> ParallelBash
    
    PyTest --> Envs
    BashTest --> Envs
    ParallelBash --> Envs
    
    Envs --> Timeout
    Timeout --> Labels
```

### Test Execution Framework

The `py_test_modules` function from [test/legacy_test/CMakeLists.txt:312-381]() creates CTest targets:

```cmake
function(py_test_modules TARGET_NAME)
  set(options SERIAL)
  set(oneValueArgs "")
  set(multiValueArgs MODULES DEPS ENVS)
  cmake_parse_arguments(py_test_modules "${options}" 
    "${oneValueArgs}" "${multiValueArgs}" ${ARGN})
  
  # Determine if PIR API should be enabled
  set(FLAGS_PIR_MODE "")
  if(NOT DEPRECATED_MODULES)
    set(FLAGS_PIR_MODE FLAGS_enable_pir_api=0)
  endif()
  
  if(WITH_COVERAGE)
    add_test(NAME ${TARGET_NAME}
      COMMAND ${CMAKE_COMMAND} -E env 
        PYTHONPATH=${PADDLE_BINARY_DIR}/python
        ${py_test_modules_ENVS}
        ${FLAGS_PIR_MODE}
        COVERAGE_FILE=${PADDLE_BINARY_DIR}/python-coverage.data
        ${PYTHON_EXECUTABLE} -m coverage run --branch -p
        ${PADDLE_SOURCE_DIR}/tools/test_runner.py 
        ${py_test_modules_MODULES})
  endif()
endfunction()
```

**Key Features:**
- Automatic PYTHONPATH configuration
- Coverage collection integration
- Environment variable injection
- PIR mode control based on test name patterns

Sources: [test/legacy_test/CMakeLists.txt:312-381]()

### Platform-Specific Test Filtering

Different platforms require different test exclusions. From [test/legacy_test/CMakeLists.txt:19-124]():

**Windows-Specific Exclusions** (lines 20-38):
```cmake
if(WIN32)
  list(REMOVE_ITEM TEST_OPS test_eager_tensor)
  list(REMOVE_ITEM TEST_OPS test_imperative_selected_rows)
  list(REMOVE_ITEM TEST_OPS test_sparse_elementwise_op)
  # ... 15+ more exclusions
endif()
```

**GPU-Specific Test Requirements** (lines 96-124):
```cmake
if(NOT WITH_GPU)
  list(REMOVE_ITEM TEST_OPS test_async_read_write)
  list(REMOVE_ITEM TEST_OPS test_fused_feedforward_op)
  list(REMOVE_ITEM TEST_OPS test_fused_attention_op)
  # ... 20+ more exclusions
endif()
```

**Architecture-Specific Requirements** (lines 536-567):

Tests requiring CUDA >= 12.0 and compute capability >= 80:
```cmake
if(NOT WITH_GPU OR WIN32 OR APPLE OR WITH_ROCM
   OR (${CUDA_ARCH_NAME} STREQUAL "Volta")
   OR ((WITH_GPU) AND (CUDA_VERSION VERSION_LESS 12.0)))
  list(REMOVE_ITEM TEST_OPS
    test_incubate_build_src_rank_and_local_expert_id
    test_incubate_moe_combine
    test_fp8_gemm
    test_fused_act_dequant_op)
endif()
```

Sources: [test/legacy_test/CMakeLists.txt:1-700](), [tools/windows/run_unittests.sh:1-400]()

### Parallel Test Execution

The `parallel_bash_test_modules` function enables parallel unit test execution:

```mermaid
graph LR
    subgraph "Parallel Test Configuration"
        Script["parallel_bash_test_modules()"]
        UnitTests["UnitTests list<br/>Space-separated names"]
        Timeout["TEST_TIMEOUT<br/>Per-test limit"]
    end
    
    subgraph "Shell Wrapper"
        BashScript["test_script.sh"]
        Loop["for test in $UnitTests"]
        Execute["pytest $test"]
    end
    
    subgraph "Execution"
        CTest["ctest -j N<br/>Parallel execution"]
        Results["Test results<br/>aggregation"]
    end
    
    Script --> UnitTests
    UnitTests --> BashScript
    BashScript --> Loop
    Loop --> Execute
    Execute --> CTest
    CTest --> Results
```

From [test/legacy_test/CMakeLists.txt:430-478]():

```cmake
function(parallel_bash_test_modules TARGET_NAME)
  set(multiValueArgs UnitTests)
  cmake_parse_arguments(parallel_bash_test_modules 
    "${options}" "${oneValueArgs}" "${multiValueArgs}" ${ARGN})
  
  list(JOIN parallel_bash_test_modules_UnitTests " " uts_string)
  
  add_test(NAME ${TARGET_NAME}
    COMMAND ${CMAKE_COMMAND} -E env
      PYTHONPATH=${PADDLE_BINARY_DIR}/python
      TEST_TARGET_NAME=${TARGET_NAME}
      TEST_TIMEOUT=${timeout}
      UnitTests=${uts_string}
      bash ${CMAKE_CURRENT_BINARY_DIR}/${START_BASH})
endfunction()
```

The `tools/parallel_UT_rule.py` file defines test parallelization rules:

| Job Type | Description | Example Tests |
|----------|-------------|---------------|
| `HIGH_PARALLEL_JOB_NEW` | 24 jobs in single cases | `test_model`, `test_check_abi` |
| `EXCLUSIVE_TESTS` | Serial execution | GPU memory-intensive tests |
| `FOURTH_HIGH_PARALLEL_JOB` | 4 jobs per case | Distributed training tests |

Sources: [test/legacy_test/CMakeLists.txt:430-478](), [tools/parallel_UT_rule.py:1-500]()

---

## Code Generation

### Setup and Installation

The Python package build system uses setuptools with extensive CMake integration:

```mermaid
graph TB
    subgraph "Setup Entry Point"
        SetupPy["setup.py"]
        ParseArgs["filter_setup_args()"]
        CMakePhase{{"cmake_and_build?"}}
    end
    
    subgraph "CMake Integration"
        RunCMake["Run CMake<br/>configure + generate"]
        MakeBuild["Run make/ninja<br/>compile C++"]
        CopyArtifacts["Copy .so files<br/>to python/paddle"]
    end
    
    subgraph "Version Generation"
        EnvDict["env_dict.py.in<br/>CMake variables"]
        VersionPy["write_version_py()<br/>paddle/version/__init__.py"]
        CudaEnv["write_cuda_env_config_py()<br/>cuda_env.py"]
    end
    
    subgraph "Python Package"
        Wheel["paddlepaddle.whl<br/>Binary distribution"]
        Headers["C++ headers<br/>paddle/include/"]
    end
    
    SetupPy --> ParseArgs
    ParseArgs --> CMakePhase
    CMakePhase -->|Yes| RunCMake
    RunCMake --> MakeBuild
    MakeBuild --> CopyArtifacts
    
    CopyArtifacts --> VersionPy
    EnvDict --> VersionPy
    VersionPy --> CudaEnv
    
    CudaEnv --> Wheel
    CopyArtifacts --> Headers
    Headers --> Wheel
```

**Setup Arguments Filtering** from [setup.py:75-95]():

The `filter_setup_args` function recognizes special arguments:
- `rerun-cmake`: Delete CMakeCache.txt and reconfigure
- `only-cmake`: Run CMake but skip compilation
- `clean`, `egg_info`, `sdist`: Skip CMake entirely

**CMake Variable Template** from [python/env_dict.py.in:1-90]():

```python
env_dict={
    'NCCL_VERSION':'@NCCL_VERSION@',
    'PADDLE_SOURCE_DIR':'@PADDLE_SOURCE_DIR@',
    'PADDLE_VERSION':'@PADDLE_VERSION@',
    'WITH_GPU':'@WITH_GPU@',
    'WITH_XPU':'@WITH_XPU@',
    'CUDA_VERSION':'@CUDA_VERSION@',
    'XPU_XRE_BASE_VERSION':'@XPU_XRE_BASE_VERSION@',
    # ... 80+ more variables
}
```

These CMake variables are substituted during configuration and used by `setup.py` to generate version information.

Sources: [setup.py:1-500](), [python/env_dict.py.in:1-90](), [python/setup.py.in:1-700]()

### Version Management

Version information is dynamically generated based on CMake configuration and git state:

```mermaid
graph TB
    subgraph "Version Inputs"
        CMakeVars["CMake Variables<br/>PADDLE_VERSION<br/>CUDA_VERSION<br/>CUDNN_VERSION"]
        GitState["Git State<br/>commit hash<br/>tag status"]
        BuildConfig["Build Configuration<br/>WITH_GPU, WITH_XPU<br/>WITH_CINN"]
    end
    
    subgraph "Version Computation"
        GetMajor["get_major()"]
        GetMinor["get_minor()"]
        GetPatch["get_patch()"]
        IsTagged["is_tagged()"]
        GetCUDA["get_cuda_version()"]
        GetXPU["get_xpu_xre_version()"]
    end
    
    subgraph "Generated Files"
        VersionInit["paddle/version/__init__.py"]
        ShowFunc["paddle.version.show()"]
        VersionAttrs["cuda, cudnn, xpu_xre<br/>nccl, tensorrt, cinn"]
    end
    
    CMakeVars --> GetMajor
    CMakeVars --> GetMinor
    CMakeVars --> GetPatch
    GitState --> IsTagged
    BuildConfig --> GetCUDA
    BuildConfig --> GetXPU
    
    GetMajor --> VersionInit
    GetMinor --> VersionInit
    GetPatch --> VersionInit
    IsTagged --> VersionInit
    GetCUDA --> VersionAttrs
    GetXPU --> VersionAttrs
    
    VersionInit --> ShowFunc
    VersionAttrs --> ShowFunc
```

**Version File Generation** from [setup.py:504-856]():

```python
def write_version_py(filename='paddle/version/__init__.py'):
    cnt = '''
full_version     = '%(paddle_version)s'
major            = '%(major)d'
minor            = '%(minor)d'
patch            = '%(patch)s'
cuda_version     = '%(cuda)s'
cudnn_version    = '%(cudnn)s'
xpu_xre_version  = '%(xpu_xre)s'
xpu_xccl_version = '%(xpu_xccl)s'
tensorrt_version = '%(tensorrt)s'
compiled_cuda_archs = %(compiled_cuda_archs)s
'''
    
    with open(filename, 'w') as f:
        f.write(cnt % {
            'paddle_version': get_paddle_version(),
            'major': get_major(),
            'cuda': get_cuda_version(),
            'xpu_xre': get_xpu_xre_version(),
            # ... more substitutions
        })
```

**Runtime Version API** from [python/setup.py.in:182-495]():

The generated file provides functions like:
- `paddle.version.show()`: Display all version information
- `paddle.version.cuda()`: Get CUDA version (returns 'False' for CPU-only)
- `paddle.version.xpu_xre()`: Get XPU XRE version
- `paddle.version.tensorrt()`: Get TensorRT version
- `paddle.version.cuda_archs()`: Get compiled CUDA architectures

Sources: [setup.py:504-856](), [python/setup.py.in:182-495]()

### Dynamic Library Loading

The `paddle/phi/backends/dynload/dynamic_loader.cc` implements a flexible library search strategy for runtime dependencies:

```mermaid
graph TB
    subgraph "Library Search Strategy"
        UserPath["1. User Config Path<br/>FLAGS_cudnn_dir<br/>FLAGS_cuda_dir"]
        SystemPath["2. System Default Path<br/>LD_LIBRARY_PATH<br/>/usr/local/cuda"]
        ExtraPath["3. Extra Paths<br/>cuda_lib_path<br/>cupti_lib_path"]
    end
    
    subgraph "Platform-Specific Handling"
        Linux["Linux:<br/>dlopen() with RTLD_LAZY"]
        Mac["macOS:<br/>Search Homebrew paths"]
        Windows["Windows:<br/>LoadLibraryA()<br/>AddDllDirectory()"]
    end
    
    subgraph "Loaded Libraries"
        CUDA["CUDA Runtime<br/>libcuda.so"]
        cuDNN["cuDNN<br/>libcudnn.so"]
        cuBLAS["cuBLAS<br/>libcublas.so"]
        TensorRT["TensorRT<br/>libnvinfer.so"]
    end
    
    UserPath --> Linux
    UserPath --> Mac
    UserPath --> Windows
    
    SystemPath --> Linux
    SystemPath --> Mac
    SystemPath --> Windows
    
    ExtraPath --> Linux
    
    Linux --> CUDA
    Linux --> cuDNN
    Linux --> cuBLAS
    Linux --> TensorRT
```

**Search Implementation** from [paddle/phi/backends/dynload/dynamic_loader.cc:325-400]():

```cpp
static inline void* GetDsoHandleFromSearchPath(
    const std::string& config_path,
    const std::string& dso_name,
    bool throw_on_error = true,
    const std::vector<std::string>& extra_paths = {}) {
  
  std::vector<std::string> dso_names = split(dso_name, ";");
  void* dso_handle = nullptr;
  
  for (auto const& dso : dso_names) {
    // 1. Search in user config path by FLAGS
    dso_handle = GetDsoHandleFromSpecificPath(config_path, dso, dynload_flags);
    
    // 2. Search in system default path
    if (nullptr == dso_handle) {
      dso_handle = GetDsoHandleFromDefaultPath(dso, dynload_flags);
    }
    
    // 3. Search in extra paths
    if (nullptr == dso_handle) {
      for (auto const& path : extra_paths) {
        dso_handle = GetDsoHandleFromSpecificPath(path, dso, dynload_flags);
      }
    }
    
    if (nullptr != dso_handle) break;
  }
  
  return dso_handle;
}
```

**Windows DLL Search Path Configuration** from [paddle/phi/backends/dynload/dynamic_loader.cc:336-357]():

On Windows, the build system adds CUDA library paths using `AddDllDirectory`:

```cpp
std::vector<std::wstring> cuda_bin_search_path = {
    L"cublas", L"cuda_nvrtc", L"cuda_runtime",
    L"cudnn", L"cufft", L"curand",
    L"cusolver", L"cusparse", L"nvjitlink"};

for (auto search_path : cuda_bin_search_path) {
    std::wstring_convert<std::codecvt_utf8_utf16<wchar_t>> converter;
    std::wstring win_path = converter.from_bytes(FLAGS_win_cuda_bin_dir);
    search_path = win_path + L"\\" + search_path + L"\\bin";
    AddDllDirectory(search_path.c_str());
}
```

This enables loading CUDA libraries from pip-installed packages on Windows.

Sources: [paddle/phi/backends/dynload/dynamic_loader.cc:1-700]()

---

## Development Workflow

### Building from Source

**Prerequisites:**
- CMake >= 3.18 (>= 3.19.2 for Apple Silicon)
- Python >= 3.9
- C++17 compatible compiler
- CUDA Toolkit (for GPU builds)
- XPU SDK (for XPU builds)

**Basic Build Commands:**

```bash
# Configure with CMake
mkdir build && cd build
cmake .. \
  -DWITH_GPU=ON \
  -DWITH_TESTING=ON \
  -DCMAKE_BUILD_TYPE=Release

# Compile
make -j$(nproc)

# Install Python package
cd ..
pip install -e python
```

**Platform-Specific Notes:**

| Platform | Considerations |
|----------|----------------|
| Linux | Standard build, all features supported |
| Windows | Use Visual Studio 2019+, limited operator support |
| macOS Intel | CPU-only, OneDNN support |
| macOS ARM | CPU-only, requires CMake 3.19.2+ |

Sources: [CMakeLists.txt:15-150]()

### Development Mode Installation

The `DevelopCommand` class in [setup.py:216-258]() provides a development installation mode:

```python
class DevelopCommand(DevelopCommandBase):
    def run(self):
        # Copy proto files to source directory
        shutil.copytree(
            paddle_binary_dir + '/python/paddle/base/proto/',
            paddle_source_dir + '/python/paddle/base/proto/')
        
        # Copy compiled .so files
        shutil.copy(
            paddle_binary_dir + '/python/paddle/base/libpaddle.so',
            paddle_source_dir + '/python/paddle/base/')
        
        # Write version files
        write_version_py(
            filename=f'{paddle_source_dir}/python/paddle/version/__init__.py')
        
        DevelopCommandBase.run(self)
```

This enables editable installations with `pip install -e .`, allowing code changes without reinstallation.

### Incremental Builds

The build system supports incremental compilation:

```bash
# Rebuild specific target
make phi_kernel -j8

# Rebuild tests
make test_matmul_op -j8

# Rebuild Python bindings only
make eager_pybind -j8
```

CMake tracks dependencies between targets, recompiling only what's necessary.

### Custom Operator Compilation

From [cmake/generic.cmake:400-500](), developers can create custom operators:

```cmake
# Custom operator library
cc_library(my_custom_op
    SRCS my_op.cc my_op.cu
    DEPS phi_context phi_kernel)

# Custom operator Python binding
pybind_library(my_custom_op_py
    SRCS my_op_pybind.cc
    DEPS my_custom_op)
```

Sources: [setup.py:216-258](), [cmake/generic.cmake:1-1500]()

---

## Build Configuration Reference

### Common CMake Options

| Category | Option | Default | Description |
|----------|--------|---------|-------------|
| **GPU** | `WITH_GPU` | Auto | Enable NVIDIA GPU support |
| | `WITH_TENSORRT` | OFF | Enable TensorRT |
| | `CUDA_ARCH_NAME` | Auto | Target GPU architecture |
| | `WITH_PIP_CUDA_LIBRARIES` | ON | Use pip CUDA packages |
| **XPU** | `WITH_XPU` | OFF | Enable Kunlun XPU |
| | `WITH_XPU_XRE5` | OFF | Use XRE 5 runtime |
| | `WITH_XPU_XFT` | OFF | Enable FastTransformer |
| | `WITH_XPU_FFT` | `${WITH_XPU}` | Enable FFT support |
| **CPU** | `WITH_MKL` | ON | Use Intel MKL |
| | `WITH_ONEDNN` | OFF | Use OneDNN (MKL-DNN) |
| | `WITH_ONEMKL` | OFF | Use Intel oneMKL |
| **Features** | `WITH_CINN` | OFF | Enable CINN compiler |
| | `WITH_TESTING` | ON | Build unit tests |
| | `WITH_SHARED_PHI` | ON | Build phi as shared lib |
| **Development** | `CMAKE_BUILD_TYPE` | Release | Build configuration |
| | `WITH_COVERAGE` | OFF | Enable code coverage |
| | `WITH_CPP_TEST` | ON | Build C++ tests |

### Environment Variables

The build system recognizes these environment variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `XPU_LIB_ROOT` | Local XPU library directory | `/opt/xpu_libs` |
| `CUDA_TOOLKIT_ROOT_DIR` | CUDA installation path | `/usr/local/cuda-12.0` |
| `FLAGS_enable_pir_api` | Enable PIR at runtime | `1` or `0` |
| `PYTHONPATH` | Python module search path | Set by test infrastructure |

Sources: [CMakeLists.txt:1-600](), [cmake/external/xpu.cmake:229-264]()

---

**Key Takeaways:**

1. **CMake is the Primary Build System**: All compilation orchestrated through CMakeLists.txt files with custom functions mirroring Bazel rules

2. **Multi-Backend Support**: Conditional compilation based on `WITH_GPU`, `WITH_XPU`, `WITH_ROCM` flags; platform-specific kernel filtering

3. **External Dependencies**: Managed through `cmake/external/*.cmake`; XPU libraries downloaded from cloud storage or used from local paths

4. **Testing Infrastructure**: Comprehensive Python test framework with parallel execution, platform-specific filters, and CTest integration

5. **Code Generation**: Version files, Python bindings, and CUTLASS kernels generated during build; `setup.py` integrates CMake artifacts

6. **Development Mode**: `pip install -e .` enables iterative development without reinstallation; incremental builds supported

Sources: [CMakeLists.txt:1-600](), [setup.py:1-1500](), [cmake/generic.cmake:1-1500](), [test/legacy_test/CMakeLists.txt:1-1000](), [paddle/phi/kernels/CMakeLists.txt:1-400]()

---

