<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page CPU and CUDA Kernel Implementations · fetched 2026-11-17 -->

# CPU and CUDA Kernel Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/div_rtn.h](aten/src/ATen/div_rtn.h)
- [aten/src/ATen/native/AdaptivePooling.h](aten/src/ATen/native/AdaptivePooling.h)
- [aten/src/ATen/native/AveragePool2d.cpp](aten/src/ATen/native/AveragePool2d.cpp)
- [aten/src/ATen/native/AveragePool3d.cpp](aten/src/ATen/native/AveragePool3d.cpp)
- [aten/src/ATen/native/Convolution.cpp](aten/src/ATen/native/Convolution.cpp)
- [aten/src/ATen/native/DilatedMaxPool2d.cpp](aten/src/ATen/native/DilatedMaxPool2d.cpp)
- [aten/src/ATen/native/DilatedMaxPool3d.cpp](aten/src/ATen/native/DilatedMaxPool3d.cpp)
- [aten/src/ATen/native/FractionalMaxPool2d.cpp](aten/src/ATen/native/FractionalMaxPool2d.cpp)
- [aten/src/ATen/native/FractionalMaxPool3d.cpp](aten/src/ATen/native/FractionalMaxPool3d.cpp)
- [aten/src/ATen/native/FractionalMaxPooling.h](aten/src/ATen/native/FractionalMaxPooling.h)
- [aten/src/ATen/native/MaxUnpooling.cpp](aten/src/ATen/native/MaxUnpooling.cpp)
- [aten/src/ATen/native/NaiveDilatedConvolution.cpp](aten/src/ATen/native/NaiveDilatedConvolution.cpp)
- [aten/src/ATen/native/Onehot.cpp](aten/src/ATen/native/Onehot.cpp)
- [aten/src/ATen/native/PackedSequence.cpp](aten/src/ATen/native/PackedSequence.cpp)
- [aten/src/ATen/native/Pool.h](aten/src/ATen/native/Pool.h)
- [aten/src/ATen/native/PoolingChecks.h](aten/src/ATen/native/PoolingChecks.h)
- [aten/src/ATen/native/SoftMax.cpp](aten/src/ATen/native/SoftMax.cpp)
- [aten/src/ATen/native/ao_sparse/quantized/cpu/qlinear_dynamic.cpp](aten/src/ATen/native/ao_sparse/quantized/cpu/qlinear_dynamic.cpp)
- [aten/src/ATen/native/cpu/AmpGradScalerKernels.cpp](aten/src/ATen/native/cpu/AmpGradScalerKernels.cpp)
- [aten/src/ATen/native/cpu/HistogramKernel.cpp](aten/src/ATen/native/cpu/HistogramKernel.cpp)
- [aten/src/ATen/native/cpu/SpmmReduceKernel.cpp](aten/src/ATen/native/cpu/SpmmReduceKernel.cpp)
- [aten/src/ATen/native/cpu/int4mm_kernel.cpp](aten/src/ATen/native/cpu/int4mm_kernel.cpp)
- [aten/src/ATen/native/cuda/AdaptiveMaxPooling2d.cu](aten/src/ATen/native/cuda/AdaptiveMaxPooling2d.cu)
- [aten/src/ATen/native/cuda/AdaptiveMaxPooling3d.cu](aten/src/ATen/native/cuda/AdaptiveMaxPooling3d.cu)
- [aten/src/ATen/native/cuda/AveragePool2d.cu](aten/src/ATen/native/cuda/AveragePool2d.cu)
- [aten/src/ATen/native/cuda/AveragePool3d.cu](aten/src/ATen/native/cuda/AveragePool3d.cu)
- [aten/src/ATen/native/cuda/DilatedMaxPool2d.cu](aten/src/ATen/native/cuda/DilatedMaxPool2d.cu)
- [aten/src/ATen/native/cuda/DilatedMaxPool3d.cu](aten/src/ATen/native/cuda/DilatedMaxPool3d.cu)
- [aten/src/ATen/native/cuda/IndexKernelUtils.cu](aten/src/ATen/native/cuda/IndexKernelUtils.cu)
- [aten/src/ATen/native/cuda/IndexKernelUtils.h](aten/src/ATen/native/cuda/IndexKernelUtils.h)
- [aten/src/ATen/native/cuda/Indexing.cu](aten/src/ATen/native/cuda/Indexing.cu)
- [aten/src/ATen/native/cuda/MaxUnpooling.cu](aten/src/ATen/native/cuda/MaxUnpooling.cu)
- [aten/src/ATen/native/cuda/NaiveDilatedConvolution.cu](aten/src/ATen/native/cuda/NaiveDilatedConvolution.cu)
- [aten/src/ATen/native/cuda/Normalization.cuh](aten/src/ATen/native/cuda/Normalization.cuh)
- [aten/src/ATen/native/cuda/PersistentSoftmax.cuh](aten/src/ATen/native/cuda/PersistentSoftmax.cuh)
- [aten/src/ATen/native/cuda/Reduce.cuh](aten/src/ATen/native/cuda/Reduce.cuh)
- [aten/src/ATen/native/cuda/ScatterGatherKernel.cu](aten/src/ATen/native/cuda/ScatterGatherKernel.cu)
- [aten/src/ATen/native/cuda/Sort.cu](aten/src/ATen/native/cuda/Sort.cu)
- [aten/src/ATen/native/cuda/SortUtils.cuh](aten/src/ATen/native/cuda/SortUtils.cuh)
- [aten/src/ATen/native/cuda/SortingRadixSelect.cuh](aten/src/ATen/native/cuda/SortingRadixSelect.cuh)
- [aten/src/ATen/native/cuda/SummaryOps.cu](aten/src/ATen/native/cuda/SummaryOps.cu)
- [aten/src/ATen/native/cuda/TensorTopK.cu](aten/src/ATen/native/cuda/TensorTopK.cu)
- [aten/src/ATen/native/cuda/TmaScatterKernel.cu](aten/src/ATen/native/cuda/TmaScatterKernel.cu)
- [aten/src/ATen/native/cuda/group_norm_kernel.cu](aten/src/ATen/native/cuda/group_norm_kernel.cu)
- [aten/src/ATen/native/cuda/layer_norm_kernel.cu](aten/src/ATen/native/cuda/layer_norm_kernel.cu)
- [aten/src/ATen/native/cudnn/Conv_v7.cpp](aten/src/ATen/native/cudnn/Conv_v7.cpp)
- [aten/src/ATen/native/cudnn/Conv_v8.cpp](aten/src/ATen/native/cudnn/Conv_v8.cpp)
- [aten/src/ATen/native/cudnn/LossCTC.cpp](aten/src/ATen/native/cudnn/LossCTC.cpp)
- [aten/src/ATen/native/miopen/LossCTC_miopen.cpp](aten/src/ATen/native/miopen/LossCTC_miopen.cpp)
- [aten/src/ATen/native/mps/operations/Pooling.mm](aten/src/ATen/native/mps/operations/Pooling.mm)
- [aten/src/ATen/native/quantized/FakeQuantPerChannelAffine.cpp](aten/src/ATen/native/quantized/FakeQuantPerChannelAffine.cpp)
- [aten/src/ATen/native/quantized/cpu/AveragePool2d.cpp](aten/src/ATen/native/quantized/cpu/AveragePool2d.cpp)
- [aten/src/ATen/native/quantized/cpu/qconv_dynamic.cpp](aten/src/ATen/native/quantized/cpu/qconv_dynamic.cpp)
- [aten/src/ATen/native/quantized/cpu/qlinear_dynamic.cpp](aten/src/ATen/native/quantized/cpu/qlinear_dynamic.cpp)
- [aten/src/ATen/native/sparse/SparseTensor.cpp](aten/src/ATen/native/sparse/SparseTensor.cpp)
- [aten/src/ATen/native/sparse/cuda/SparseCUDAApplyUtils.cuh](aten/src/ATen/native/sparse/cuda/SparseCUDAApplyUtils.cuh)
- [c10/test/util/bfloat16_test.cpp](c10/test/util/bfloat16_test.cpp)
- [test/dynamo_expected_failures/NumpyTestsDeviceCPU.test_boolean_indexing_weirdness_cpu](test/dynamo_expected_failures/NumpyTestsDeviceCPU.test_boolean_indexing_weirdness_cpu)
- [test/dynamo_expected_failures/NumpyTestsDeviceCPU.test_boolean_shape_mismatch_cpu](test/dynamo_expected_failures/NumpyTestsDeviceCPU.test_boolean_shape_mismatch_cpu)
- [test/dynamo_expected_failures/NumpyTestsDeviceCPU.test_empty_fancy_index_cpu](test/dynamo_expected_failures/NumpyTestsDeviceCPU.test_empty_fancy_index_cpu)
- [test/dynamo_expected_failures/TestIndexingDeviceCPU.test_index_cpu](test/dynamo_expected_failures/TestIndexingDeviceCPU.test_index_cpu)
- [test/dynamo_skips/TestIndexingDeviceCPU.test_invalid_index_cpu](test/dynamo_skips/TestIndexingDeviceCPU.test_invalid_index_cpu)
- [test/inductor/test_torchinductor_dynamic_shapes.py](test/inductor/test_torchinductor_dynamic_shapes.py)
- [test/nn/test_convolution.py](test/nn/test_convolution.py)
- [test/nn/test_pooling.py](test/nn/test_pooling.py)
- [test/test_indexing.py](test/test_indexing.py)
- [torch/ao/quantization/qconfig_mapping.py](torch/ao/quantization/qconfig_mapping.py)
- [torch/csrc/api/src/nn/init.cpp](torch/csrc/api/src/nn/init.cpp)
- [torch/csrc/autograd/cpp_hook.cpp](torch/csrc/autograd/cpp_hook.cpp)
- [torch/csrc/inductor/aoti_torch/shim_common.cpp](torch/csrc/inductor/aoti_torch/shim_common.cpp)
- [torch/csrc/inductor/aoti_torch/utils.h](torch/csrc/inductor/aoti_torch/utils.h)
- [torch/csrc/profiler/standalone/execution_trace_observer.cpp](torch/csrc/profiler/standalone/execution_trace_observer.cpp)
- [torch/nn/modules/pooling.py](torch/nn/modules/pooling.py)

</details>



## Purpose and Scope
This page surveys the major ATen kernel families implemented within the PyTorch codebase at `https://github.com/pytorch/pytorch`. It details the architecture, data flow, and underlying C++ and CUDA implementations for reductions, sorting/top-k, normalization layers, pooling operations, convolutions, and indexing kernels. These device kernels form the core mathematical engines executed via ATen's dispatcher and `TensorIterator` abstractions.

---

## 1. Reductions

Reduction operations (such as `sum`, `mean`, `prod`, `amin`, `amax`) collapse tensor dimensions by aggregating elements using associative binary operators. In PyTorch, CPU reductions utilize parallel loops via `at::parallel_for`, while CUDA reductions leverage optimized grid-stride loops and warp/block reduction primitives defined in `aten/src/ATen/native/cuda/Reduce.cuh` [aten/src/ATen/native/cuda/Reduce.cuh:221-226]().

The reduction pipeline coordinates shape handling and meta-data validation via functions such as `allany_meta` in `aten/src/ATen/native/ReduceOps.cpp` (see [aten/src/ATen/native/cuda/Reduce.cuh:73-217]() for configuration management), which compute output shapes before invoking device-specific kernels.

### Diagram: Reduction Execution Flow
```mermaid
graph TD
    A["ReduceOps.cpp:allany_meta"] --> B["TensorIterator"]
    B --> C["Reduce.cuh:ReduceConfig"]
    C --> D["Reduce.cuh:reduce_kernel"]
    D --> E["DeviceGlobalMemory"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for CUDA reduction execution flows.*

Sources: `aten/src/ATen/native/ReduceOps.cpp`, `aten/src/ATen/native/cuda/Reduce.cuh`

### Implementation Details
- **`ReduceConfig`**: Configures block and grid dimensions, memory vectorization (`vectorize_input`), and multi-phase block/global reductions (`aten/src/ATen/native/cuda/Reduce.cuh:73-217`()).
- **`reduce_kernel`**: A templated CUDA entry point launching reduction functors with specialized launch bounds (`aten/src/ATen/native/cuda/Reduce.cuh:221-226`()).

Sources: `aten/src/ATen/native/ReduceOps.cpp`, `aten/src/ATen/native/cuda/Reduce.cuh`

---

## 2. Sorting and TopK

Sorting and partitioning operators (like `torch.topk` and `torch.sort`) retrieve the top-$k$ extreme values and their corresponding indices along a specified dimension. On CUDA, these operations use sorting radix select mechanisms and custom prefix scans.

In `aten/src/ATen/native/cuda/TensorTopK.cu`, the `gatherTopK` kernel performs radix selection and parallel prefix sums to locate and pack top-$k$ elements without fully sorting entire slices [aten/src/ATen/native/cuda/TensorTopK.cu:41-182]().

### Diagram: Top-K Data Flow
```mermaid
graph TD
    A["TensorTopK.cu:gatherTopK"] --> B["radixSelect"]
    B --> C["at::cuda::exclusiveBinaryPrefixScan"]
    C --> D["GlobalMemoryWrite"]
```
*Figure 2: Top-K Data Flow and Kernel Invocation.*

Sources: `aten/src/ATen/native/cuda/TensorTopK.cu`

### Implementation Details
- **`gatherTopK`**: Iterates through slices using shared memory (`smem`) for warp-level and block-level prefix sums (`aten/src/ATen/native/cuda/TensorTopK.cu:64-142`()).
- **`AddOp`**: Binary addition functor utilized during exclusive prefix scans (`aten/src/ATen/native/cuda/TensorTopK.cu:31-36`()).

Sources: `aten/src/ATen/native/cuda/TensorTopK.cu`

---

## 3. Normalization Kernels (Layer, Group, Batch)

Normalization techniques stabilize training by re-centering and re-scaling activations across channels or feature dimensions. 

### Layer Norm & RMSNorm
Layer normalization computes row-wise mean and variance (or root-mean-square for RMSNorm) using Welford's online parallel algorithm. The CUDA implementation is located in `aten/src/ATen/native/cuda/layer_norm_kernel.cu` [aten/src/ATen/native/cuda/layer_norm_kernel.cu:55-103]().

### Diagram: LayerNorm Kernel Flow
```mermaid
graph TD
    A["layer_norm_kernel.cu:RowwiseMomentsCUDAKernel"] --> B["WelfordOps & BlockReduce"]
    B --> C["layer_norm_kernel.cu:LayerNormForwardCUDAKernel"]
    C --> D["NormalizedOutputY"]
```
*Figure 3: LayerNorm and RMSNorm Kernel Flow (`layer_norm_kernel.cu`).*

Sources: `aten/src/ATen/native/cuda/layer_norm_kernel.cu`

### Group Norm
Group normalization splits channels into groups and normalizes each group independently. The kernel handles contiguous and channels-last layouts via optimized memory access wrappers (`aten/src/ATen/native/cuda/group_norm_kernel.cu:45-98`()).

Sources: `aten/src/ATen/native/cuda/layer_norm_kernel.cu`, `aten/src/ATen/native/cuda/group_norm_kernel.cu`

---

## 4. Pooling Kernels (Max, Average, Adaptive)

Pooling layers reduce spatial dimensions (height and width) by computing maximum or average values over sliding windows. PyTorch provides comprehensive test suites (`test/nn/test_pooling.py`) and backend implementations spanning CPU, CUDA, and Apple MPS (`aten/src/ATen/native/mps/operations/Pooling.mm`) [aten/src/ATen/native/mps/operations/Pooling.mm:42-134]().

### Implementation Mechanics
- **`pool2d_template`**: Validates input memory formats, computes output dimensions using `pooling_output_shape`, and builds descriptor graphs for accelerator backends (`aten/src/ATen/native/mps/operations/Pooling.mm:55-134`()).
- **Ceil Mode & Divisors**: Supports `ceil_mode`, `count_include_pad`, and `divisor_override` parameters across 1D, 2D, and 3D variants (`test/nn/test_pooling.py` references and `aten/src/ATen/native/Pool.h`).

Sources: `test/nn/test_pooling.py`, `aten/src/ATen/native/mps/operations/Pooling.mm`, `aten/src/ATen/native/Pool.h`

---

## 5. Convolution Kernels

Convolutions are computationally intensive operators core to convolutional neural networks. PyTorch routes convolution operations through a dispatcher that selects between native implementations, specialized CPU kernels (such as MKLDNN/OneDNN), and GPU backends (cuDNN v8/v9 frontend API).

### Diagram: Convolution Dispatch Pipeline
```mermaid
graph TD
    A["test_convolution.py:TestConvolutionNN"] --> B["at::native::cudnn_convolution"]
    B --> C["Conv_v8.cpp:getConvDescriptor"]
    C --> D["cudnn_frontend::ConvolutionExecution"]
```
*Figure 4: Convolution dispatch and cuDNN v8 frontend pipeline.*

Sources: `test/nn/test_convolution.py`, `aten/src/ATen/native/cudnn/Conv_v8.cpp`, `aten/src/ATen/native/Convolution.cpp`

### Implementation Details
- **`getConvDescriptor`**: Builds cuDNN v8 descriptors specifying data types, strides, padding, and dilations (`aten/src/ATen/native/cudnn/Conv_v8.cpp:116-135`()).
- **Memory Format Suggestions**: Automatic selection of channels-last (NHWC/NDHWC) memory formats to maximize Tensor Core utilization.

Sources: `test/nn/test_convolution.py`, `aten/src/ATen/native/cudnn/Conv_v8.cpp`, `aten/src/ATen/native/Convolution.cpp`

---

## 6. Indexing Kernels

Advanced indexing (`index`, `index_put`, `gather`, `scatter`) maps tensor elements dynamically using integer index tensors. CUDA indexing kernels use `OffsetCalculator` and index-translation utilities to handle sparse and non-contiguous memory layouts safely across dimensions. 

Modern GPU architectures (SM90+) also leverage Tensor Memory Accelerator (TMA) based pipelines and CuTeDSL kernels for high-bandwidth scattered operations [torch/_native/ops/scatter_add/tma_kernel.py:99-170]().

### Implementation Details
- **`indexing_backward_kernel_many_indices`**: Handles duplicate index accumulation and shared memory caching during backward passes on device [aten/src/ATen/native/cuda/Indexing.cu:65-147]().
- **`ReduceAdd`**: Atomic reduction functor utilizing fast atomic additions or opportunistic fast atomics on compatible ROCm/CUDA architectures [aten/src/ATen/native/cuda/ScatterGatherKernel.cu:31-48]().

Sources: `aten/src/ATen/native/cuda/IndexKernelUtils.cu`, `aten/src/ATen/native/cuda/Indexing.cu`, `aten/src/ATen/native/cuda/ScatterGatherKernel.cu`, `torch/_native/ops/scatter_add/tma_kernel.py`, `test/test_indexing.py`

---

