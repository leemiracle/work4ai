<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page BLAS and Matrix Multiplication Operations · fetched 2026-11-19 -->

# BLAS and Matrix Multiplication Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/cuda/CUDABlas.cpp](aten/src/ATen/cuda/CUDABlas.cpp)
- [aten/src/ATen/cuda/CUDABlas.h](aten/src/ATen/cuda/CUDABlas.h)
- [aten/src/ATen/cuda/CUDAContextLight.h](aten/src/ATen/cuda/CUDAContextLight.h)
- [aten/src/ATen/cuda/CUDADataType.h](aten/src/ATen/cuda/CUDADataType.h)
- [aten/src/ATen/cuda/CublasHandlePool.cpp](aten/src/ATen/cuda/CublasHandlePool.cpp)
- [aten/src/ATen/cuda/detail/CUDAHooks.cpp](aten/src/ATen/cuda/detail/CUDAHooks.cpp)
- [aten/src/ATen/cuda/detail/CublasLtUtils.h](aten/src/ATen/cuda/detail/CublasLtUtils.h)
- [aten/src/ATen/cuda/tunable/GemmHipblaslt.h](aten/src/ATen/cuda/tunable/GemmHipblaslt.h)
- [aten/src/ATen/native/LinearAlgebra.cpp](aten/src/ATen/native/LinearAlgebra.cpp)
- [aten/src/ATen/native/ScaledBlas.cpp](aten/src/ATen/native/ScaledBlas.cpp)
- [aten/src/ATen/native/cuda/Blas.cpp](aten/src/ATen/native/cuda/Blas.cpp)
- [aten/src/ATen/native/cuda/MemoryAccess.cuh](aten/src/ATen/native/cuda/MemoryAccess.cuh)
- [aten/src/ATen/native/cuda/ScaledBlas.cpp](aten/src/ATen/native/cuda/ScaledBlas.cpp)
- [aten/src/ATen/native/cuda/ScaledBlasDeviceUtils.cpp](aten/src/ATen/native/cuda/ScaledBlasDeviceUtils.cpp)
- [aten/src/ATen/native/cuda/int4mm.cu](aten/src/ATen/native/cuda/int4mm.cu)
- [aten/src/ATen/native/mkldnn/Matmul.cpp](aten/src/ATen/native/mkldnn/Matmul.cpp)
- [aten/src/ATen/native/mkldnn/Matmul.h](aten/src/ATen/native/mkldnn/Matmul.h)
- [aten/src/ATen/native/mkldnn/xpu/ScaledBlas.cpp](aten/src/ATen/native/mkldnn/xpu/ScaledBlas.cpp)
- [aten/src/ATen/native/mps/kernels/ScaledMM.h](aten/src/ATen/native/mps/kernels/ScaledMM.h)
- [aten/src/ATen/native/mps/kernels/ScaledMM.metal](aten/src/ATen/native/mps/kernels/ScaledMM.metal)
- [aten/src/ATen/native/mps/operations/ScaledMM.mm](aten/src/ATen/native/mps/operations/ScaledMM.mm)
- [aten/src/ATen/native/sparse/cuda/cuSPARSELtOps.cpp](aten/src/ATen/native/sparse/cuda/cuSPARSELtOps.cpp)
- [aten/src/ATen/test/cuda_cublas_handle_pool_test.cpp](aten/src/ATen/test/cuda_cublas_handle_pool_test.cpp)
- [aten/src/ATen/xpu/XPUScaledBlas.cpp](aten/src/ATen/xpu/XPUScaledBlas.cpp)
- [aten/src/ATen/xpu/XPUScaledBlas.h](aten/src/ATen/xpu/XPUScaledBlas.h)
- [docs/source/notes/hip.rst](docs/source/notes/hip.rst)
- [test/distributed/fsdp/test_fsdp_memory.py](test/distributed/fsdp/test_fsdp_memory.py)
- [test/inductor/test_cudagraph_trees.py](test/inductor/test_cudagraph_trees.py)
- [test/inductor/test_custom_op_autotune.py](test/inductor/test_custom_op_autotune.py)
- [test/inductor/test_custom_op_out_lowering.py](test/inductor/test_custom_op_out_lowering.py)
- [test/inductor/test_torchbind.py](test/inductor/test_torchbind.py)
- [test/test_linalg.py](test/test_linalg.py)
- [test/test_matmul_cuda.py](test/test_matmul_cuda.py)
- [test/test_nestedtensor.py](test/test_nestedtensor.py)
- [test/test_scaled_matmul_cuda.py](test/test_scaled_matmul_cuda.py)
- [torch/_inductor/compile_fx.py](torch/_inductor/compile_fx.py)
- [torch/_inductor/cudagraph_trees.py](torch/_inductor/cudagraph_trees.py)
- [torch/_inductor/cudagraph_utils.py](torch/_inductor/cudagraph_utils.py)
- [torch/_inductor/output_code.py](torch/_inductor/output_code.py)
- [torch/cuda/__init__.py](torch/cuda/__init__.py)
- [torch/testing/_internal/common_cuda.py](torch/testing/_internal/common_cuda.py)
- [torch/testing/_internal/common_utils.py](torch/testing/_internal/common_utils.py)
- [torch/testing/_internal/logging_utils.py](torch/testing/_internal/logging_utils.py)

</details>



## Purpose and Scope

This page documents PyTorch's BLAS (Basic Linear Algebra Subprograms) integration, focusing primarily on CUDA, ROCm, and XPU backends for matrix multiplication. It outlines the implementation of core GEMM-related operations (`mm`, `addmm`, `bmm`, `grouped_mm`, `scaled_mm`), advanced scaled matrix multiplication operations supporting precision formats such as FP8, MXFP8, and NVFP4, and grouped GEMM operations crucial for models with Mixture-of-Experts (MoE) architectures.

The document also details the dispatch strategies to highly optimized GPU libraries: **cuBLAS**, **cuBLASLt**, **hipBLASLt**, **oneDNN** (for XPU), and ROCm-specific backends like **Composable Kernel (CK)**. It highlights support for novel data types and scaling strategies introduced in Hopper (SM90), Blackwell (SM100), and AMD MI300+ architectures.

Sources: [aten/src/ATen/native/cuda/Blas.cpp:1-53](), [aten/src/ATen/native/cuda/ScaledBlas.cpp:1-40](), [test/test_scaled_matmul_cuda.py:1-37]()

---

## Operation-to-File Map

| Operation            | CUDA/ROCm Entry Point           | Primary Implementation File                                    |
|----------------------|--------------------------------|----------------------------------------------------------------|
| `torch.addmm`        | `addmm_out_cuda`               | [aten/src/ATen/native/cuda/Blas.cpp:35-50]()                   |
| `torch.mm`           | `mm_out_cuda`                  | [aten/src/ATen/native/cuda/Blas.cpp:45-48]()                   |
| `torch.baddbmm`      | `baddbmm_out_cuda`             | [aten/src/ATen/native/cuda/Blas.cpp:37-38]()                   |
| `torch._scaled_mm`   | `_scaled_mm_native`            | [aten/src/ATen/native/cuda/ScaledBlas.cpp:21-25]()             |
| `torch.grouped_mm`   | `grouped_mm`                   | [test/test_scaled_matmul_cuda.py:14-23]()                      |

Sources: [aten/src/ATen/native/cuda/Blas.cpp:33-51](), [aten/src/ATen/native/cuda/ScaledBlas.cpp:20-29](), [test/test_scaled_matmul_cuda.py:14-23]()

---

## Standard BLAS Operations

### addmm and mm Dispatch

The operation `addmm` computes the matrix product with an addition: $\text{out} = \beta \cdot \text{self} + \alpha \cdot (\text{mat1} @ \text{mat2})$.

#### Backend Path Selection

PyTorch uses two main backends for GPU implementation:

1. **cuBLASLt / hipBLASLt Path**:
   - Supports fusion of bias (`self`) addition and activation functions (`ReLU`, `Gelu`) directly in the GEMM call [aten/src/ATen/native/cuda/Blas.cpp:91-108]().
   - The function `isInputCompliesAddmmCudaLt` verifies if the inputs satisfy restrictions, such as `beta` being 1.0 and result being contiguous [aten/src/ATen/native/cuda/Blas.cpp:152-193]().
   - On ROCm, architectural support is verified via `getHipblasltSupportedArchs` [aten/src/ATen/native/cuda/Blas.cpp:122-124]().

2. **Standard cuBLAS Path**:
   - The traditional cuBLAS API path used when Lt is disabled via `DISABLE_ADDMM_CUDA_LT` or the arguments do not comply [aten/src/ATen/native/cuda/Blas.cpp:120-148]().

**Backend Routing Diagram for `addmm`:**

```mermaid
flowchart TD
    A["at::native::addmm_out_cuda"] --> B{"isGloballyDisabledAddmmCudaLt?"}
    B -- "Yes" --> G["Standard cuBLAS Path"]
    B -- "No" --> C{"isInputCompliesAddmmCudaLt?"}
    C -- "No" --> G
    C -- "Yes" --> D["launchGemmAndBiasActivationCublasLt"]
    D --> E{"Success?"}
    E -- "No" --> G
    E -- "Yes" --> F["Return Result"]
```
Sources: [aten/src/ATen/native/cuda/Blas.cpp:91-193]()

---

### Batched Operations (`bmm` / `baddbmm`)

- The helper function `prepare_batch_matrix_for_cublas` analyzes tensor strides to correctly map the batch of matrices to the cuBLAS call [aten/src/ATen/native/cuda/Blas.cpp:58-87]().
- It determines if transposes are necessary based on whether the fast dimension stride is 1 [aten/src/ATen/native/cuda/Blas.cpp:64-74]().
- It handles complex conjugate resolution via `resolve_conj_if_indicated` [aten/src/ATen/native/cuda/Blas.cpp:67-79]().

Sources: [aten/src/ATen/native/cuda/Blas.cpp:58-87]()

---

## Scaled Matrix Multiplication Operations (`_scaled_mm`, `_scaled_mm_v2`, `_scaled_addmm`)

`_scaled_mm` and its updated variants (`_scaled_mm_v2`, `_scaled_addmm`) enable efficient computation with low-precision formats like FP8 (`float8_e4m3fn`, `float8_e8m0fnu`) and MX formats [aten/src/ATen/native/cuda/ScaledBlas.cpp:103-192]().

- `_scaled_mm_v2` handles metadata validation, shape inference, and execution wrapping for scaled matrix multiplications with optional bias and output dtypes [aten/src/ATen/native/cuda/ScaledBlas.cpp:124-159]().
- `_scaled_addmm` provides fused scaling, contraction, and accumulation for real-valued $\alpha$ and $\beta$ scaling factors [aten/src/ATen/native/cuda/ScaledBlas.cpp:160-192]().

Sources: [aten/src/ATen/native/cuda/ScaledBlas.cpp:103-192]()

---

## Precision Formats and Scaling Types

### Precision Formats and Support

- **FP8**: Supported on NVIDIA SM90+ (Hopper) and SM8.9 (Ada), and AMD MI300+ [test/test_scaled_matmul_cuda.py:78-82]().
- **MXFP8 / MXFP4**: Specialized mixed-precision formats targeting SM100+ (Blackwell) and AMD MI300+ [test/test_scaled_matmul_cuda.py:30-34]().
- **Block-wise Scaling**: Supports block-wise quantization scales (e.g., `1x16`, `1x32`, `1x128`, `128x128`) for advanced low-precision GEMMs [aten/src/ATen/native/cuda/ScaledBlas.cpp:139-181]().

### Scaling Types

Scaling logic is categorized by `ScalingType` [aten/src/ATen/native/cuda/ScaledBlas.cpp:115-119]():

| Scaling Type | Description | Supported Scale Tensor Shapes |
|--------------|-------------|------------------------------|
| **TensorWise**  | Single scale for entire tensor | `numel() == 1` [aten/src/ATen/native/cuda/ScaledBlas.cpp:117-119]() |
| **RowWise**     | Scale per row | `[M, 1]` [aten/src/ATen/native/cuda/ScaledBlas.cpp:121-125]() |
| **BlockWise 1x128** | 128-element row blocks | `[M, K/128]` [aten/src/ATen/native/cuda/ScaledBlas.cpp:162-168]() |
| **BlockWise 128x128** | 2D tile blocks | `[M/128, K/128]` [aten/src/ATen/native/cuda/ScaledBlas.cpp:170-181]() |
| **BlockWise 1x32 / 1x16** | MXFP8/NVFP4 microscaling | Packed scale tensors [aten/src/ATen/native/cuda/ScaledBlas.cpp:139-160]() |

Sources: [aten/src/ATen/native/cuda/ScaledBlas.cpp:115-182](), [test/test_scaled_matmul_cuda.py:78-85]()

---

## BLAS Configuration and Context Management

### cuBLAS Handle Pooling and Workspaces

PyTorch uses thread-safe handle pooling via `DeviceThreadHandlePool` for `cublasHandle_t` and `cublasLtHandle_t` to avoid expensive handle re-creation overhead [aten/src/ATen/cuda/CublasHandlePool.cpp:71-122]().
- On ROCm, `hipblaslt` handles are tracked per `(device, stream)` context [aten/src/ATen/cuda/CublasHandlePool.cpp:35-41]().
- Workspace sizes are dynamically parsed from environment variables like `CUBLAS_WORKSPACE_CONFIG` via `parseChosenWorkspaceSize` [aten/src/ATen/cuda/CublasHandlePool.cpp:169-193]().

### TunableOp

The `TunableOp` system allows dynamic benchmarking and selection of the best GEMM implementation at runtime [test/test_linalg.py:85-104]().
- Enabled via setting `PYTORCH_TUNABLEOP_ENABLED=1` [test/test_linalg.py:89-91]().
- Supports offline record generation and filename configuration for persistent kernel selection [test/test_linalg.py:92-98]().

### SM Carveout Feature

For NVIDIA SM90+, `CuBlasSMCarveoutGuard` uses `cublasSetSmCountTarget` to limit the number of SMs a GEMM kernel can occupy, improving concurrent execution and latency [aten/src/ATen/cuda/CUDABlas.cpp:124-158]().

Sources: [aten/src/ATen/cuda/CUDABlas.cpp:124-158](), [aten/src/ATen/cuda/CublasHandlePool.cpp:71-193](), [test/test_linalg.py:85-104]()

---

## System Architecture and Dispatch Routing

**BLAS Operation Dispatch Architecture:**

```mermaid
graph TD
    subgraph "Native Entry Points"
        MM["at::native::mm_native"]
        SMM["at::native::_scaled_mm_v2"]
        BMM["at::native::bmm_native"]
    end

    subgraph "Backend Dispatchers"
        CBlas["aten/src/ATen/cuda/CUDABlas.cpp"]
        SBlas["aten/src/ATen/native/cuda/ScaledBlas.cpp"]
    end

    subgraph "Vendor Libraries"
        cuBLAS["cuBLAS / cuBLASLt"]
        hipBLAS["hipBLAS / hipBLASLt"]
    end

    MM --> CBlas
    SMM --> SBlas
    BMM --> CBlas
    CBlas --> cuBLAS
    CBlas --> hipBLAS
    SBlas --> cuBLAS
    SBlas --> hipBLAS
```
Sources: [aten/src/ATen/cuda/CUDABlas.cpp:1-120](), [aten/src/ATen/native/cuda/ScaledBlas.cpp:100-192]()

---

