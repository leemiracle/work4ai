<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page Hexagon and NPU Backends · fetched 2026-11-18 -->

# Hexagon and NPU Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-zdnn.h](ggml/include/ggml-zdnn.h)
- [ggml/include/ggml-zendnn.h](ggml/include/ggml-zendnn.h)
- [ggml/src/ggml-blas/CMakeLists.txt](ggml/src/ggml-blas/CMakeLists.txt)
- [ggml/src/ggml-blas/ggml-blas.cpp](ggml/src/ggml-blas/ggml-blas.cpp)
- [ggml/src/ggml-hexagon/CMakeLists.txt](ggml/src/ggml-hexagon/CMakeLists.txt)
- [ggml/src/ggml-hexagon/ggml-hexagon.cpp](ggml/src/ggml-hexagon/ggml-hexagon.cpp)
- [ggml/src/ggml-hexagon/htp-opnode.h](ggml/src/ggml-hexagon/htp-opnode.h)
- [ggml/src/ggml-hexagon/htp/CMakeLists.txt](ggml/src/ggml-hexagon/htp/CMakeLists.txt)
- [ggml/src/ggml-hexagon/htp/act-ops.c](ggml/src/ggml-hexagon/htp/act-ops.c)
- [ggml/src/ggml-hexagon/htp/allreduce-ops.c](ggml/src/ggml-hexagon/htp/allreduce-ops.c)
- [ggml/src/ggml-hexagon/htp/allreduce-ops.h](ggml/src/ggml-hexagon/htp/allreduce-ops.h)
- [ggml/src/ggml-hexagon/htp/argsort-ops.c](ggml/src/ggml-hexagon/htp/argsort-ops.c)
- [ggml/src/ggml-hexagon/htp/binary-ops.c](ggml/src/ggml-hexagon/htp/binary-ops.c)
- [ggml/src/ggml-hexagon/htp/binary-ops.h](ggml/src/ggml-hexagon/htp/binary-ops.h)
- [ggml/src/ggml-hexagon/htp/cmake-toolchain.cmake](ggml/src/ggml-hexagon/htp/cmake-toolchain.cmake)
- [ggml/src/ggml-hexagon/htp/concat-ops.c](ggml/src/ggml-hexagon/htp/concat-ops.c)
- [ggml/src/ggml-hexagon/htp/cpy-ops.c](ggml/src/ggml-hexagon/htp/cpy-ops.c)
- [ggml/src/ggml-hexagon/htp/dma-queue.h](ggml/src/ggml-hexagon/htp/dma-queue.h)
- [ggml/src/ggml-hexagon/htp/flash-attn-ops.c](ggml/src/ggml-hexagon/htp/flash-attn-ops.c)
- [ggml/src/ggml-hexagon/htp/flash-attn-ops.h](ggml/src/ggml-hexagon/htp/flash-attn-ops.h)
- [ggml/src/ggml-hexagon/htp/gated-delta-net-ops.c](ggml/src/ggml-hexagon/htp/gated-delta-net-ops.c)
- [ggml/src/ggml-hexagon/htp/gated-delta-net-ops.h](ggml/src/ggml-hexagon/htp/gated-delta-net-ops.h)
- [ggml/src/ggml-hexagon/htp/get-rows-ops.c](ggml/src/ggml-hexagon/htp/get-rows-ops.c)
- [ggml/src/ggml-hexagon/htp/get-rows-ops.h](ggml/src/ggml-hexagon/htp/get-rows-ops.h)
- [ggml/src/ggml-hexagon/htp/hex-cpy-dma.h](ggml/src/ggml-hexagon/htp/hex-cpy-dma.h)
- [ggml/src/ggml-hexagon/htp/hmx-fa-kernels.h](ggml/src/ggml-hexagon/htp/hmx-fa-kernels.h)
- [ggml/src/ggml-hexagon/htp/hmx-mm-kernels-tiled.h](ggml/src/ggml-hexagon/htp/hmx-mm-kernels-tiled.h)
- [ggml/src/ggml-hexagon/htp/htp-ctx.h](ggml/src/ggml-hexagon/htp/htp-ctx.h)
- [ggml/src/ggml-hexagon/htp/htp-ops.h](ggml/src/ggml-hexagon/htp/htp-ops.h)
- [ggml/src/ggml-hexagon/htp/htp-tensor.c](ggml/src/ggml-hexagon/htp/htp-tensor.c)
- [ggml/src/ggml-hexagon/htp/htp-tensor.h](ggml/src/ggml-hexagon/htp/htp-tensor.h)
- [ggml/src/ggml-hexagon/htp/hvx-arith.h](ggml/src/ggml-hexagon/htp/hvx-arith.h)
- [ggml/src/ggml-hexagon/htp/hvx-base.h](ggml/src/ggml-hexagon/htp/hvx-base.h)
- [ggml/src/ggml-hexagon/htp/hvx-erf.h](ggml/src/ggml-hexagon/htp/hvx-erf.h)
- [ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h](ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h)
- [ggml/src/ggml-hexagon/htp/hvx-sigmoid.h](ggml/src/ggml-hexagon/htp/hvx-sigmoid.h)
- [ggml/src/ggml-hexagon/htp/hvx-sin-cos.h](ggml/src/ggml-hexagon/htp/hvx-sin-cos.h)
- [ggml/src/ggml-hexagon/htp/hvx-utils.h](ggml/src/ggml-hexagon/htp/hvx-utils.h)
- [ggml/src/ggml-hexagon/htp/main.c](ggml/src/ggml-hexagon/htp/main.c)
- [ggml/src/ggml-hexagon/htp/matmul-ops.c](ggml/src/ggml-hexagon/htp/matmul-ops.c)
- [ggml/src/ggml-hexagon/htp/matmul-ops.h](ggml/src/ggml-hexagon/htp/matmul-ops.h)
- [ggml/src/ggml-hexagon/htp/rope-ops.c](ggml/src/ggml-hexagon/htp/rope-ops.c)
- [ggml/src/ggml-hexagon/htp/rope-ops.h](ggml/src/ggml-hexagon/htp/rope-ops.h)
- [ggml/src/ggml-hexagon/htp/set-rows-ops.c](ggml/src/ggml-hexagon/htp/set-rows-ops.c)
- [ggml/src/ggml-hexagon/htp/softmax-ops.c](ggml/src/ggml-hexagon/htp/softmax-ops.c)
- [ggml/src/ggml-hexagon/htp/sum-rows-ops.c](ggml/src/ggml-hexagon/htp/sum-rows-ops.c)
- [ggml/src/ggml-hexagon/htp/unary-ops.c](ggml/src/ggml-hexagon/htp/unary-ops.c)
- [ggml/src/ggml-hexagon/htp/unary-ops.h](ggml/src/ggml-hexagon/htp/unary-ops.h)
- [ggml/src/ggml-openvino/ggml-decoder.cpp](ggml/src/ggml-openvino/ggml-decoder.cpp)
- [ggml/src/ggml-openvino/ggml-openvino-extra.cpp](ggml/src/ggml-openvino/ggml-openvino-extra.cpp)
- [ggml/src/ggml-openvino/ggml-openvino.cpp](ggml/src/ggml-openvino/ggml-openvino.cpp)
- [ggml/src/ggml-openvino/openvino/op/get_rows.cpp](ggml/src/ggml-openvino/openvino/op/get_rows.cpp)
- [ggml/src/ggml-openvino/openvino/op/mul_mat_id.cpp](ggml/src/ggml-openvino/openvino/op/mul_mat_id.cpp)
- [ggml/src/ggml-openvino/openvino/op/reshape.cpp](ggml/src/ggml-openvino/openvino/op/reshape.cpp)
- [ggml/src/ggml-openvino/openvino/op/rope.cpp](ggml/src/ggml-openvino/openvino/op/rope.cpp)
- [ggml/src/ggml-openvino/openvino/op_table.cpp](ggml/src/ggml-openvino/openvino/op_table.cpp)
- [ggml/src/ggml-openvino/openvino/op_table.h](ggml/src/ggml-openvino/openvino/op_table.h)
- [ggml/src/ggml-openvino/openvino/translate_session.cpp](ggml/src/ggml-openvino/openvino/translate_session.cpp)
- [ggml/src/ggml-openvino/openvino/utils.cpp](ggml/src/ggml-openvino/openvino/utils.cpp)
- [ggml/src/ggml-openvino/openvino/utils.h](ggml/src/ggml-openvino/openvino/utils.h)
- [ggml/src/ggml-openvino/utils.cpp](ggml/src/ggml-openvino/utils.cpp)
- [ggml/src/ggml-openvino/utils.h](ggml/src/ggml-openvino/utils.h)
- [ggml/src/ggml-zdnn/.gitignore](ggml/src/ggml-zdnn/.gitignore)
- [ggml/src/ggml-zdnn/common.hpp](ggml/src/ggml-zdnn/common.hpp)
- [ggml/src/ggml-zdnn/ggml-zdnn.cpp](ggml/src/ggml-zdnn/ggml-zdnn.cpp)
- [ggml/src/ggml-zdnn/mmf.cpp](ggml/src/ggml-zdnn/mmf.cpp)
- [ggml/src/ggml-zdnn/mmf.hpp](ggml/src/ggml-zdnn/mmf.hpp)
- [ggml/src/ggml-zdnn/utils.cpp](ggml/src/ggml-zdnn/utils.cpp)
- [ggml/src/ggml-zdnn/utils.hpp](ggml/src/ggml-zdnn/utils.hpp)
- [ggml/src/ggml-zendnn/CMakeLists.txt](ggml/src/ggml-zendnn/CMakeLists.txt)
- [ggml/src/ggml-zendnn/ggml-zendnn.cpp](ggml/src/ggml-zendnn/ggml-zendnn.cpp)

</details>



This page documents the hardware acceleration backends designed for niche accelerators and embedded Neural Processing Units (NPUs) within `whisper.cpp` and its underlying tensor library, `ggml`. This includes the Qualcomm Hexagon HTP/HVX/HMX DSP backend, AMD ZenDNN, OpenVINO, Vitis AI, IBM zDNN, and system BLAS backends.

---

## 1. Qualcomm Hexagon Backend (HTP / HVX / HMX)

The Qualcomm Hexagon backend (`ggml-hexagon`) targets Qualcomm Snapdragon Hexagon Digital Signal Processors (DSP) equipped with the Hexagon Tensor Processor (HTP), Hexagon Vector Extensions (HVX), and Hexagon Matrix Extensions (HMX) [ggml/src/ggml-hexagon/ggml-hexagon.cpp:1-120]().

### Architecture and Data Flow

The backend splits execution between the host CPU runtime (`ggml/src/ggml-hexagon/ggml-hexagon.cpp`) and the DSP stub/skeleton running inside the HTP environment (`ggml/src/ggml-hexagon/htp/main.c`). Tensors, memory maps (`mmap`), and operation batches are transmitted over Qualcomm's remote procedure call (RPC) framework using `htp_iface_open` and `htp_iface_profiler`.

```mermaid
graph TD
    HostRuntime["ggml_hexagon_backend (ggml-hexagon.cpp)"] -->|RPC / htp_iface_open| DSPHandle["HTP Handle (main.c)"]
    DSPHandle -->|Initialize htp_context| HTPCtx["struct htp_context (htp-ctx.h)"]
    HTPCtx -->|Dispatch Ops| WorkQueue["Work Queue (work-queue.c)"]
    WorkQueue -->|HVX Compute| HVXKernels["HVX Kernels (unary-ops.c, rope-ops.c)"]
    WorkQueue -->|HMX Compute| HMXKernels["HMX Kernels (matmul-ops.c, flash-attn-ops.c)"]
    
    subgraph Code Entity Space
        HostRuntime
        DSPHandle
        HTPCtx
        WorkQueue
        HVXKernels
        HMXKernels
    end

    style HostRuntime fill:#fff,stroke:#333,stroke-width:2px
    style DSPHandle fill:#fff,stroke:#333,stroke-width:2px
    style HTPCtx fill:#fff,stroke:#333,stroke-width:2px
    style WorkQueue fill:#fff,stroke:#333,stroke-width:2px
    style HVXKernels fill:#fff,stroke:#333,stroke-width:2px
    style HMXKernels fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `ggml/src/ggml-hexagon/ggml-hexagon.cpp` [1-120](), `ggml/src/ggml-hexagon/htp/main.c` [48-132](), `ggml/src/ggml-hexagon/htp/htp-ctx.h` [85-124]*

### Core Data Structures and Contexts

- **`struct htp_context`**: Main context residing on the HTP DSP (`ggml/src/ggml-hexagon/htp/htp-ctx.h`), managing thread pools (`work_queue`), direct memory access (`dma`), HMX hardware queues (`hmx_queue`), and VTCM allocation (`vtcm_base`) [ggml/src/ggml-hexagon/htp/htp-ctx.h:85-124]().
- **`struct htp_ops_context`**: Active operation tracking structure passed to operator handlers, storing input/output tensor references (`src`, `dst`), parameters (`op_params`), and thread configurations [ggml/src/ggml-hexagon/htp/htp-ctx.h:58-82]().
- **`struct htp_tensor`**: Compressed tensor descriptor layout sent across the RPC layer (`ggml/src/ggml-hexagon/htp/htp-ops.h`), containing dimension arrays (`ne`), strides (`nb`), data types (`type`), and offset pointers (`data`) [ggml/src/ggml-hexagon/htp/htp-ops.h:148-158]().

### DSP Operators and Kernels

The HTP backend implements a broad catalog of quantized and floating-point neural network primitives optimized for vector and matrix units:
- **Matrix Multiplication (`op_matmul`, `op_matmul_id`)**: Dispatched via `matmul-ops.c`, supporting mixed-precision FP16, Q4_0, Q8_0, IQ4_NL, and MXFP4 tiled layouts [ggml/src/ggml-hexagon/htp/matmul-ops.c:69-140]().
- **Flash Attention (`op_flash_attn_ext`)**: Implemented in `flash-attn-ops.c` utilizing HMX/HVX double-buffering for query-key-value transformations [ggml/src/ggml-hexagon/htp/flash-attn-ops.c:42-94]().
- **Unary and Activation Operations**: Vectorized activation and normalization primitives (`RMS_NORM`, `SILU`, `GELU`, `SCALE`, `CLAMP`) defined in `unary-ops.c` [ggml/src/ggml-hexagon/htp/unary-ops.c:58-95]() and `act-ops.c`.
- **Copy and Reshape Operations (`op_cpy`)**: Implemented in `cpy-ops.c`, supporting contiguous DMA memory transfers and strided reshaping [ggml/src/ggml-hexagon/htp/cpy-ops.c:21-50]().

```
Sources: 
- ggml/src/ggml-hexagon/ggml-hexagon.cpp [1-186]
- ggml/src/ggml-hexagon/htp/main.c [48-186]
- ggml/src/ggml-hexagon/htp/htp-ops.h [8-181]
- ggml/src/ggml-hexagon/htp/htp-ctx.h [25-124]
- ggml/src/ggml-hexagon/htp/unary-ops.c [58-95]
- ggml/src/ggml-hexagon/htp/matmul-ops.c [69-140]
- ggml/src/ggml-hexagon/htp/flash-attn-ops.c [42-94]
- ggml/src/ggml-hexagon/htp/cpy-ops.c [21-50]
```

---

## 2. IBM zDNN Backend

The IBM zDNN backend (`ggml-zdnn`) interfaces with the IBM z/Architecture Neural Processing Assist Facility (NPAF) via the `zdnn` library to accelerate deep learning primitives on IBM zSystems mainframes [ggml/src/ggml-zdnn/ggml-zdnn.cpp:1-42]().

### Key Components

- **`ggml_backend_zdnn_context` and `ggml_backend_zdnn_device_context`**: Manage device acquisition, parameter block format installation checks (`NNPA_PARMBLKFORMAT_0`, `NNPA_PARMBLKFORMAT_1`), and maximum index sizing (`zdnn_get_nnpa_max_dim_idx_size`) [ggml/src/ggml-zdnn/ggml-zdnn.cpp:44-156]().
- **`ggml_zdnn_compute_forward`**: Inspects operation nodes in the GGML compute graph, routing matrix multiplications (`GGML_OP_MUL_MAT`) to `ggml_zdnn_compute_forward_mul_mat` [ggml/src/ggml-zdnn/ggml-zdnn.cpp:27-42]().
- **Op Support Filtering (`ggml_zdnn_supports_op`)**: Validates tensor contiguity, dimensions, and supported types (`GGML_TYPE_F32`, `GGML_TYPE_F16`, `GGML_TYPE_BF16`) prior to device offloading [ggml/src/ggml-zdnn/ggml-zdnn.cpp:79-119]().

```mermaid
graph TD
    GGMLGraph["GGML Compute Graph"] -->|ggml_zdnn_graph_compute| OpCheck["ggml_zdnn_supports_op()"]
    OpCheck -->|Supported F32/F16/BF16 Matrix Ops| ForwardCompute["ggml_zdnn_compute_forward()"]
    ForwardCompute -->|GGML_OP_MUL_MAT| MulMat["ggml_zdnn_compute_forward_mul_mat()"]
    MulMat -->|Invoke zDNN API| ZDNNLib["zDNN Runtime (libzdnn.so)"]

    subgraph Code Entity Space
        GGMLGraph
        OpCheck
        ForwardCompute
        MulMat
        ZDNNLib
    end

    style GGMLGraph fill:#fff,stroke:#333,stroke-width:2px
    style OpCheck fill:#fff,stroke:#333,stroke-width:2px
    style ForwardCompute fill:#fff,stroke:#333,stroke-width:2px
    style MulMat fill:#fff,stroke:#333,stroke-width:2px
    style ZDNNLib fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `ggml/src/ggml-zdnn/ggml-zdnn.cpp` [27-119]*

```
Sources:
- ggml/src/ggml-zdnn/ggml-zdnn.cpp [1-192]
```

---

## 3. AMD ZenDNN Backend

The AMD ZenDNN backend (`ggml-zendnn`) integrates AMD's ZenDNN library (`zendnnl`) to accelerate matrix multiplication and deep learning primitives on AMD EPYC and Ryzen processors using AMX/AVX-512 extensions [ggml/src/ggml-zendnn/ggml-zendnn.cpp:1-186]().

### Key Components

- **`ggml_backend_zendnn_context`**: Manages thread counts and temporary workspace allocation for ZenDNN operations.
- **`ggml_zendnn_matmul`**: Configures `zendnnl::lowoha::matmul::matmul_params` and dispatches direct GEMM computations.
- **Type Dispatching (`ggml_zendnn_gemm`)**: Maps GGML datatypes (`GGML_TYPE_F32`, `GGML_TYPE_BF16`, `GGML_TYPE_Q8_0`) to ZenDNN internal types.

```
Sources:
- ggml/src/ggml-zendnn/ggml-zendnn.cpp [1-186]
```

---

## 4. OpenVINO and Vitis AI Offload Frameworks

`whisper.cpp` and `ggml` incorporate several target-specific plugins and vendor runtimes to offload the Whisper encoder or tensor computations.

### OpenVINO Backend (`whisper.openvino`)
- **Purpose**: Offloads the Whisper audio encoder model to Intel CPUs, integrated GPUs, or OpenVINO-supported NPUs via the OpenVINO C++ Runtime API [src/CMakeLists.txt:47-49]().
- **Implementation**: Built as an object library (`whisper.openvino`), compiling `openvino/whisper-openvino-encoder.cpp` and `openvino/whisper-openvino-encoder.h`, linking against `openvino::runtime` [src/CMakeLists.txt:140-157](). Buffer management leverages `ggml_backend_openvino_buffer_context` wrapping `ov::Tensor` and USM device tensors [ggml/src/ggml-openvino/ggml-openvino.cpp:66-115]().

### Vitis AI Backend (`whisper.vitisai`)
- **Purpose**: Accelerates inference on AMD/Xilinx FPGAs and Versal Adaptive SoCs using the FlexMLRT (`flexmlrt`) runtime library [src/CMakeLists.txt:51-104]().
- **Implementation**: Managed by `vitisai/whisper-vitisai-encoder.cpp` and helper utilities, requiring C++17 compilation features and legacy runtime overrides where applicable [src/CMakeLists.txt:159-184]().

```
Sources:
- src/CMakeLists.txt [47-184]
- ggml/src/ggml-openvino/ggml-openvino.cpp [66-115]
```

---

## 5. BLAS Backend

The BLAS backend (`ggml-blas`) interfaces with system-provided BLAS libraries (OpenBLAS, Apple Accelerate, Intel MKL) to provide accelerated Single Precision General Matrix Multiply (SGEMM) operations for GGML compute graphs.

```
Sources:
- ggml/src/ggml-blas/ggml-blas.cpp [1-150]
```

---

