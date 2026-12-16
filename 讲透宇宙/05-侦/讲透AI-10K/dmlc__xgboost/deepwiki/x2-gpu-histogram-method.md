<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/xgboost · extra page GPU Histogram Method · fetched 2026-11-19 -->

# GPU Histogram Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xgboost/base.h](include/xgboost/base.h)
- [python-package/xgboost/testing/multi_target.py](python-package/xgboost/testing/multi_target.py)
- [src/common/algorithm.cuh](src/common/algorithm.cuh)
- [src/common/device_helpers.cuh](src/common/device_helpers.cuh)
- [src/common/random.cc](src/common/random.cc)
- [src/common/random.h](src/common/random.h)
- [src/tree/gpu_hist/evaluate_splits.cu](src/tree/gpu_hist/evaluate_splits.cu)
- [src/tree/gpu_hist/evaluate_splits.cuh](src/tree/gpu_hist/evaluate_splits.cuh)
- [src/tree/gpu_hist/evaluator.cu](src/tree/gpu_hist/evaluator.cu)
- [src/tree/gpu_hist/expand_entry.cu](src/tree/gpu_hist/expand_entry.cu)
- [src/tree/gpu_hist/expand_entry.cuh](src/tree/gpu_hist/expand_entry.cuh)
- [src/tree/gpu_hist/feature_groups.cu](src/tree/gpu_hist/feature_groups.cu)
- [src/tree/gpu_hist/feature_groups.cuh](src/tree/gpu_hist/feature_groups.cuh)
- [src/tree/gpu_hist/histogram.cu](src/tree/gpu_hist/histogram.cu)
- [src/tree/gpu_hist/histogram.cuh](src/tree/gpu_hist/histogram.cuh)
- [src/tree/gpu_hist/leaf_sum.cu](src/tree/gpu_hist/leaf_sum.cu)
- [src/tree/gpu_hist/multi_evaluate_splits.cu](src/tree/gpu_hist/multi_evaluate_splits.cu)
- [src/tree/gpu_hist/multi_evaluate_splits.cuh](src/tree/gpu_hist/multi_evaluate_splits.cuh)
- [src/tree/gpu_hist/quantiser.cu](src/tree/gpu_hist/quantiser.cu)
- [src/tree/gpu_hist/quantiser.cuh](src/tree/gpu_hist/quantiser.cuh)
- [src/tree/gpu_hist/row_partitioner.cu](src/tree/gpu_hist/row_partitioner.cu)
- [src/tree/gpu_hist/row_partitioner.cuh](src/tree/gpu_hist/row_partitioner.cuh)
- [src/tree/param.h](src/tree/param.h)
- [src/tree/updater_colmaker.cc](src/tree/updater_colmaker.cc)
- [src/tree/updater_gpu_common.cuh](src/tree/updater_gpu_common.cuh)
- [src/tree/updater_gpu_hist.cu](src/tree/updater_gpu_hist.cu)
- [src/tree/updater_gpu_hist.cuh](src/tree/updater_gpu_hist.cuh)
- [tests/cpp/common/test_device_helpers.cu](tests/cpp/common/test_device_helpers.cu)
- [tests/cpp/common/test_random.cc](tests/cpp/common/test_random.cc)
- [tests/cpp/tree/gpu_hist/dummy_quantizer.cuh](tests/cpp/tree/gpu_hist/dummy_quantizer.cuh)
- [tests/cpp/tree/gpu_hist/test_evaluate_splits.cu](tests/cpp/tree/gpu_hist/test_evaluate_splits.cu)
- [tests/cpp/tree/gpu_hist/test_histogram.cu](tests/cpp/tree/gpu_hist/test_histogram.cu)
- [tests/cpp/tree/gpu_hist/test_multi_evaluate_splits.cu](tests/cpp/tree/gpu_hist/test_multi_evaluate_splits.cu)
- [tests/cpp/tree/gpu_hist/test_multi_histogram.cu](tests/cpp/tree/gpu_hist/test_multi_histogram.cu)
- [tests/cpp/tree/gpu_hist/test_row_partitioner.cu](tests/cpp/tree/gpu_hist/test_row_partitioner.cu)
- [tests/cpp/tree/gpu_hist/test_sampler.cu](tests/cpp/tree/gpu_hist/test_sampler.cu)
- [tests/cpp/tree/test_gpu_hist.cu](tests/cpp/tree/test_gpu_hist.cu)
- [tests/cpp/tree/test_tree_policy.cc](tests/cpp/tree/test_tree_policy.cc)
- [tests/python-gpu/test_gpu_multi_target.py](tests/python-gpu/test_gpu_multi_target.py)
- [tests/python/test_multi_target.py](tests/python/test_multi_target.py)

</details>



## Purpose and Scope

This document describes the GPU-accelerated histogram-based tree construction method in XGBoost. The GPU histogram method builds decision trees using CUDA kernels to parallelize histogram computation, split evaluation, and data partitioning across GPU threads and blocks. It is designed for high-throughput training on NVIDIA GPUs, supporting both in-core and external memory (out-of-core) datasets.

For CPU-based histogram construction, see [CPU Histogram Method](2.4.1). For how trained trees are used for inference, see [Prediction Systems](2.5).

## High-Level Architecture

The GPU histogram method is implemented as a `TreeUpdater` registered under the name `"grow_gpu_hist"`. It constructs decision trees level-by-level using gradient histograms computed on the GPU. The implementation coordinates several specialized components for histogram building, split evaluation, and data management.

### System Components and Code Entities

The following diagram maps high-level system responsibilities to specific C++/CUDA classes and functions.

**System Architecture and Code Mapping**
```mermaid
graph TD
    subgraph "Entry Point [src/tree/updater_gpu_hist.cu]"
        GPUHistMaker["GPUHistMaker<br/>(TreeUpdater)"]
    end
    
    subgraph "Core Device Logic [src/tree/updater_gpu_hist.cu]"
        GPUHistMakerDevice["GPUHistMakerDevice<br/>Main training loop"]
        MultiTargetHistMaker["MultiTargetHistMaker<br/>Multi-target variant"]
    end
    
    subgraph "Histogram Management [src/tree/gpu_hist/]"
        DeviceHistogramBuilder["DeviceHistogramBuilder<br/>Builds histograms"]
        DeviceHistogramStorage["DeviceHistogramStorage<br/>Memory allocation"]
        FeatureGroups["FeatureGroups<br/>Shared memory optimization"]
        GradientQuantiser["GradientQuantiser<br/>Fixed-point quantization"]
    end
    
    subgraph "Split Evaluation [src/tree/gpu_hist/]"
        GPUHistEvaluator["GPUHistEvaluator<br/>Evaluates split candidates"]
        EvaluateSplitAgent["EvaluateSplitAgent<br/>CUDA kernel agent"]
    end
    
    subgraph "Data Partitioning [src/tree/gpu_hist/]"
        RowPartitioner["RowPartitioner<br/>Tracks row-to-node mapping"]
        SortPositionBatch["SortPositionBatch<br/>Partitioning engine"]
    end
    
    subgraph "Data Format [src/data/]"
        EllpackPage["EllpackPage<br/>GPU-optimized data"]
    end
    
    GPUHistMaker --> GPUHistMakerDevice
    GPUHistMaker --> MultiTargetHistMaker
    
    GPUHistMakerDevice --> DeviceHistogramBuilder
    GPUHistMakerDevice --> GPUHistEvaluator
    GPUHistMakerDevice --> RowPartitioner
    GPUHistMakerDevice --> GradientQuantiser
    
    DeviceHistogramBuilder --> DeviceHistogramStorage
    DeviceHistogramBuilder --> FeatureGroups
    DeviceHistogramBuilder --> EllpackPage
    
    GPUHistEvaluator --> EvaluateSplitAgent
    RowPartitioner --> SortPositionBatch
```
Sources: [src/tree/updater_gpu_hist.cu:60-757](), [src/tree/gpu_hist/histogram.cu:1-150](), [src/tree/gpu_hist/evaluate_splits.cu:42-100](), [src/tree/gpu_hist/row_partitioner.cuh:145-150]()

## Core Training Loop

### GPUHistMakerDevice

`GPUHistMakerDevice` implements the main training loop for single-target trees. It maintains all device-side state and coordinates the lifecycle of tree construction.

**Training Iteration Data Flow**
```mermaid
graph TD
    Start["Start: UpdateTree"] --> Reset["Reset(gpair, dmat)<br/>src/tree/updater_gpu_hist.cu:172"]
    Reset --> InitRoot["InitRoot(dmat, tree)<br/>src/tree/updater_gpu_hist.cu:217"]
    InitRoot --> Pop["Pop expand_set from driver<br/>src/tree/updater_gpu_hist.cu:731"]
    Pop --> CheckEmpty{"expand_set<br/>empty?"}
    
    CheckEmpty -->|No| ApplySplits["ApplyTreeSplit<br/>src/tree/gpu_hist/evaluate_splits.cu:169"]
    ApplySplits --> PartitionBuild["PartitionAndBuildHist<br/>src/tree/updater_gpu_hist.cu:449"]
    PartitionBuild --> EvaluateSplits["EvaluateSplits<br/>src/tree/updater_gpu_hist.cu:253"]
    EvaluateSplits --> PushCandidates["Push valid candidates to driver"]
    PushCandidates --> Pop
    
    CheckEmpty -->|Yes| Finalize["FinalisePosition<br/>src/tree/updater_gpu_hist.cu:548"]
    Finalize --> End["End"]
```
Sources: [src/tree/updater_gpu_hist.cu:80-757](), [src/tree/updater_gpu_hist.cu:172-215](), [src/tree/updater_gpu_hist.cu:717-756]()

### Key Methods

| Method | Purpose | Source |
|--------|---------|--------|
| `Reset` | Initialize partitioners, evaluator, and quantiser for a new tree iteration. | [src/tree/updater_gpu_hist.cu:172-215]() |
| `PartitionAndBuildHist` | Updates row positions and builds histograms for child nodes. Dispatches to `UpdatePositionBatch` and `BuildHistogram`. | [src/tree/updater_gpu_hist.cu:449-514]() |
| `EvaluateSplits` | Evaluates split candidates for all active nodes using `GPUHistEvaluator`. | [src/tree/updater_gpu_hist.cu:253-336]() |
| `FinalisePosition` | Maps all rows to their final leaf positions after tree construction is complete. | [src/tree/updater_gpu_hist.cu:548-580]() |

## Histogram Building and Memory Management

### DeviceHistogramBuilder

The `DeviceHistogramBuilder` class is responsible for the actual computation of histograms on the GPU. It utilizes `EllpackPage` data to perform fast, binned gradient accumulation.

**Histogram Construction Strategy:**
1. **Shared Memory Histograms**: If the feature bins fit in the GPU's shared memory, the builder uses privatized shared memory histograms to reduce global memory atomic contention. [src/tree/gpu_hist/histogram.cu:500-528]()
2. **Global Memory Histograms**: For large bin counts, it falls back to global memory atomics using `AtomicAddGpairGlobal`. [src/tree/gpu_hist/histogram.cu:48-56]()
3. **Subtraction Trick**: For sibling nodes, XGBoost builds the histogram for the smaller node and computes the other by subtracting the smaller child's histogram from the parent's. [src/tree/gpu_hist/histogram.cu:621-669]()

### Gradient Quantization

To ensure deterministic results and enable efficient 64-bit integer atomics, gradients are quantized using `GradientQuantiser`.

- **Fixed-Point Conversion**: Floating-point gradients and hessians are scaled and converted to 64-bit integers. [src/tree/gpu_hist/quantiser.cuh:37-60]()
- **Atomic Operations**: `AtomicAddGpairShared` and `AtomicAddGpairGlobal` operate on `GradientPairInt64` to avoid the non-determinism of floating-point addition. [src/tree/gpu_hist/histogram.cu:36-56]()

Sources: [src/tree/gpu_hist/histogram.cu:1-138](), [src/tree/gpu_hist/quantiser.cuh:1-99]()

## Split Evaluation

### GPUHistEvaluator and EvaluateSplitAgent

Split evaluation is performed by the `EvaluateSplitsKernel`, which utilizes the `EvaluateSplitAgent` class to process feature histograms.

**Evaluation Logic:**
- **Numerical Features**: The agent performs an exclusive scan over bins using `BlockScanT` to evaluate all possible split points. [src/tree/gpu_hist/evaluate_splits.cu:110-146]()
- **Categorical Features (One-Hot)**: For low-cardinality features, it tests each category against the rest. [src/tree/gpu_hist/evaluate_splits.cu:150-185]()
- **Categorical Features (Partition)**: For high-cardinality features, it sorts categories by their gradient/hessian ratio and finds the optimal partition point. [src/tree/gpu_hist/evaluate_splits.cu:187-254]()

| Component | Type | Purpose |
|-----------|------|---------|
| `EvaluateSplitInputs` | Struct | Per-node inputs including node index and parent gradient sum. | [src/tree/gpu_hist/evaluate_splits.cuh:25-31]() |
| `EvaluateSplitSharedInputs` | Struct | Parameters shared across all nodes like feature types and bin segments. | [src/tree/gpu_hist/evaluate_splits.cuh:34-45]() |
| `DeviceSplitCandidate` | Struct | Stores the best loss change, split index, and direction found on device. | [src/tree/updater_gpu_common.cuh:52-119]() |

Sources: [src/tree/gpu_hist/evaluate_splits.cu:42-308](), [src/tree/gpu_hist/evaluate_splits.cuh:1-180]()

## Data Partitioning

### RowPartitioner

The `RowPartitioner` class tracks which training instances (rows) belong to which tree nodes. It is updated after each level of the tree is built.

**Partitioning Algorithm (`SortPositionBatch`):**
1. **Evaluate**: For each row, the split condition is evaluated (e.g., `value < threshold`).
2. **Flag**: A boolean flag is generated (true for left child, false for right).
3. **Segmented Scan**: An inclusive scan is performed over the flags within each node segment to determine the new offsets. [src/tree/gpu_hist/row_partitioner.cuh:98-108]()
4. **Scatter**: Row indices are scattered to their new positions in the `ridx_` buffer. [src/tree/gpu_hist/row_partitioner.cuh:112-140]()

Sources: [src/tree/gpu_hist/row_partitioner.cuh:1-341](), [src/tree/gpu_hist/row_partitioner.cu:1-48]()

## Device-Specific Optimizations

### FeatureGroups

`FeatureGroups` are used to partition features into sets that can fit into the GPU's shared memory. This is critical for the `SharedMem` histogram building strategy.

- **Grouping**: Features are grouped such that the sum of their bins does not exceed the `MaxSharedMemory` of the device. [src/tree/gpu_hist/feature_groups.cu:14-48]()
- **Dynamic Allocation**: The system queries `cudaDevAttrMaxSharedMemoryPerBlockOptin` to maximize shared memory usage. [src/common/device_helpers.cuh:156-159]()

### Sampler

The `cuda_impl::Sampler` provides GPU-accelerated row sampling. It supports:
- **Uniform Sampling**: Randomly selects rows based on `subsample` parameter.
- **Gradient-Based Sampling**: Selects rows with higher probability if they have larger gradients/hessians (similar to GOSS). [src/tree/updater_gpu_hist.cu:158-159]()

Sources: [src/tree/gpu_hist/feature_groups.cuh:1-109](), [src/common/device_helpers.cuh:107-159](), [src/tree/updater_gpu_hist.cu:144-167]()

---

