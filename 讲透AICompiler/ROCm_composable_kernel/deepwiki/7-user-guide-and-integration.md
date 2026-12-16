<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · page 7 User Guide and Integration · fetched 2026-11-17 -->

# User Guide and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client_example/24_grouped_conv_activation/CMakeLists.txt](client_example/24_grouped_conv_activation/CMakeLists.txt)
- [client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale/common.hpp](client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale/common.hpp)
- [client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale/conv3d_fwd_convscale_bf8_fp8.cpp](client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale/conv3d_fwd_convscale_bf8_fp8.cpp)
- [client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale/conv3d_fwd_convscale_fp8_bf8.cpp](client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale/conv3d_fwd_convscale_fp8_bf8.cpp)
- [client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale_reduce/common.hpp](client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale_reduce/common.hpp)
- [client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale_reduce/conv3d_fwd_convscale_amax_fp8.cpp](client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale_reduce/conv3d_fwd_convscale_amax_fp8.cpp)
- [client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale_reduce/conv3d_fwd_convscale_relu_amax_fp8.cpp](client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale_reduce/conv3d_fwd_convscale_relu_amax_fp8.cpp)
- [client_example/CMakeLists.txt](client_example/CMakeLists.txt)
- [example/01_gemm/common.hpp](example/01_gemm/common.hpp)
- [example/01_gemm/run_gemm_example.inc](example/01_gemm/run_gemm_example.inc)
- [example/01_gemm/run_gemm_example_v2.inc](example/01_gemm/run_gemm_example_v2.inc)
- [example/62_convnd_activ/CMakeLists.txt](example/62_convnd_activ/CMakeLists.txt)
- [example/62_convnd_activ/convscale/CMakeLists.txt](example/62_convnd_activ/convscale/CMakeLists.txt)
- [example/62_convnd_activ/convscale/convnd_fwd_xdl_convscale_bf8_fp8.cpp](example/62_convnd_activ/convscale/convnd_fwd_xdl_convscale_bf8_fp8.cpp)
- [example/62_convnd_activ/convscale/convnd_fwd_xdl_convscale_fp8_bf8.cpp](example/62_convnd_activ/convscale/convnd_fwd_xdl_convscale_fp8_bf8.cpp)
- [example/62_convnd_activ/convscale_reduce/CMakeLists.txt](example/62_convnd_activ/convscale_reduce/CMakeLists.txt)
- [example/62_convnd_activ/convscale_reduce/convnd_fwd_convscale_reduce_common.hpp](example/62_convnd_activ/convscale_reduce/convnd_fwd_convscale_reduce_common.hpp)
- [example/62_convnd_activ/convscale_reduce/convnd_fwd_xdl_convscale_amax_fp8.cpp](example/62_convnd_activ/convscale_reduce/convnd_fwd_xdl_convscale_amax_fp8.cpp)
- [example/62_convnd_activ/convscale_reduce/convnd_fwd_xdl_convscale_relu_amax_fp8.cpp](example/62_convnd_activ/convscale_reduce/convnd_fwd_xdl_convscale_relu_amax_fp8.cpp)
- [example/62_convnd_activ/convscale_reduce/run_convnd_fwd_example.inc](example/62_convnd_activ/convscale_reduce/run_convnd_fwd_example.inc)
- [include/ck/tensor_operation/gpu/device/device_gemm_multiple_d_ab_scale.hpp](include/ck/tensor_operation/gpu/device/device_gemm_multiple_d_ab_scale.hpp)
- [include/ck/tensor_operation/gpu/element/combined_element_wise_operation.hpp](include/ck/tensor_operation/gpu/element/combined_element_wise_operation.hpp)
- [library/include/ck/library/reference_tensor_operation/gpu/reference_gemm.hpp](library/include/ck/library/reference_tensor_operation/gpu/reference_gemm.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/gemm_blockscale_wp.hpp](library/include/ck/library/tensor_operation_instance/gpu/gemm_blockscale_wp.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_xdl_outelementop_instance.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_xdl_outelementop_instance.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_convscale.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_convscale.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_convscale_relu.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_convscale_relu.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/permute_scale.hpp](library/include/ck/library/tensor_operation_instance/gpu/permute_scale.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/permute_scale/device_permute_scale_instances.hpp](library/include/ck/library/tensor_operation_instance/gpu/permute_scale/device_permute_scale_instances.hpp)
- [library/src/tensor_operation_instance/gpu/grouped_conv3d_fwd_convscale/CMakeLists.txt](library/src/tensor_operation_instance/gpu/grouped_conv3d_fwd_convscale/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/grouped_conv3d_fwd_convscale_relu/CMakeLists.txt](library/src/tensor_operation_instance/gpu/grouped_conv3d_fwd_convscale_relu/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/permute_scale/CMakeLists.txt](library/src/tensor_operation_instance/gpu/permute_scale/CMakeLists.txt)
- [profiler/include/profiler/profile_elementwise_layernorm_impl.hpp](profiler/include/profiler/profile_elementwise_layernorm_impl.hpp)
- [profiler/include/profiler/profile_gemm_ab_scale_impl.hpp](profiler/include/profiler/profile_gemm_ab_scale_impl.hpp)
- [profiler/include/profiler/profile_permute_scale_impl.hpp](profiler/include/profiler/profile_permute_scale_impl.hpp)
- [profiler/src/profile_permute_scale.cpp](profiler/src/profile_permute_scale.cpp)
- [test/permute_scale/test_permute_scale.cpp](test/permute_scale/test_permute_scale.cpp)

</details>



This page serves as the parent guide for practical application of the Composable Kernel (CK) library. It provides a high-level overview of how developers can incorporate CK kernels into their projects, explore sample workflows, and follow tutorials for both legacy CK and the modern `ck_tile` framework. For comprehensive technical details, code samples, and step-by-step walkthroughs, refer to the child pages linked below.

Sources: [example/01_gemm/run_gemm_example.inc:10-173](), [client_example/CMakeLists.txt:1-102]()

## Child Pages Overview

The user guide and integration documentation is structured into three specialized child pages:

1. **[Example Workflows and Usage Patterns](#7.1)** — Covers practical implementations under `example/` and `example/ck_tile` for GEMM, FMHA, and convolution operations, complete with code samples and CMake integration.
2. **[Integration Guide and Client Examples](#7.2)** — Details how to embed CK into external client projects using `client_example/` (header-only and library-only usage), linking strategies, and instance lookup patterns.
3. **[CK Tile Tutorials](#7.3)** — Walks through learning materials under `tutorial/ck_tile`, including copy kernels, tile distributions, and step-by-step GEMM tutorials.

```mermaid
graph TB
    PARENT["UserGuideAndIntegration"]
    C1["ExampleWorkflowsAndUsagePatterns"]
    C2["IntegrationGuideAndClientExamples"]
    C3["CKTileTutorials"]

    PARENT --> C1
    PARENT --> C2
    PARENT --> C3
```
**Diagram: User Guide and Integration Component Hierarchy**

Sources: [example/01_gemm/common.hpp:1-122](), [client_example/CMakeLists.txt:1-102]()

## High-Level Integration Strategies

Integrating Composable Kernel into an external application can be accomplished through pre-compiled instance libraries or header-only template inclusion. Choosing the right strategy depends on compile-time constraints, flexibility requirements, and target hardware.

```mermaid
graph LR
    subgraph "Application"
        APP["ClientApplicationCode"]
    end
    subgraph "Integration Options"
        LIB["PrebuiltInstanceLibraries"]
        HEADER["HeaderOnlyTemplates"]
    end
    subgraph "GPU Hardware"
        GPU["AMDGPU"]
    end

    APP --> LIB
    APP --> HEADER
    LIB --> GPU
    HEADER --> GPU
```
**Diagram: Integration Paths for Client Applications**

For details on linking libraries, configuring CMake targets, and utilizing instance lookup APIs, see [Integration Guide and Client Examples](#7.2).

Sources: [client_example/CMakeLists.txt:1-93](), [library/src/tensor_operation_instance/gpu/CMakeLists.txt:1-50]()

## Practical Workflows and Reference Examples

The `example/` and `example/ck_tile` directories provide reference implementations for core tensor operations. These examples illustrate tensor allocation, host argument construction, device memory transfers, kernel execution via `MakeInvoker()` / `Run()`, and CPU/GPU verification routines.

```mermaid
graph TD
    INIT["ProblemConfiguration"]
    ALLOC["TensorAllocation"]
    DEV["DeviceMemoryManagement"]
    RUN["KernelExecution"]
    VERIFY["VerificationAndValidation"]

    INIT --> ALLOC --> DEV --> RUN --> VERIFY
```
**Diagram: Typical Operation Execution Flow**

For walkthroughs of specific operation examples including GEMM, FMHA, and grouped convolutions, see [Example Workflows and Usage Patterns](#7.1).

Sources: [example/01_gemm/run_gemm_example.inc:11-174](), [example/01_gemm/common.hpp:34-122]()

## Learning and Development with CK Tile Tutorials

For developers seeking to build custom GPU kernels using modern C++ concepts, the `tutorial/ck_tile` directory provides progressive learning materials. These tutorials cover fundamental abstractions such as thread-tile mapping, memory copy kernels, and building custom GEMM operations from scratch.

For step-by-step instructions and code breakdowns of copy kernels, tile distributions, and custom GEMM pipelines, see [CK Tile Tutorials](#7.3).

Sources: [client_example/CMakeLists.txt:1-6](), [example/01_gemm/run_gemm_example_v2.inc:1-120]()

---

