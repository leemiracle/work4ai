<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/xgboost · extra page CPU Histogram Method · fetched 2026-11-19 -->

# CPU Histogram Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [include/xgboost/byteswap.h](include/xgboost/byteswap.h)
- [ops/pipeline/build-cuda-clang.sh](ops/pipeline/build-cuda-clang.sh)
- [ops/pipeline/run-clang-tidy-clang-cuda.sh](ops/pipeline/run-clang-tidy-clang-cuda.sh)
- [src/common/bitfield.h](src/common/bitfield.h)
- [src/common/column_matrix.h](src/common/column_matrix.h)
- [src/common/hist_util.cc](src/common/hist_util.cc)
- [src/common/hist_util.cu](src/common/hist_util.cu)
- [src/common/hist_util.cuh](src/common/hist_util.cuh)
- [src/common/hist_util.h](src/common/hist_util.h)
- [src/common/partition_builder.h](src/common/partition_builder.h)
- [src/common/quantile.cc](src/common/quantile.cc)
- [src/common/quantile.cu](src/common/quantile.cu)
- [src/common/quantile.cuh](src/common/quantile.cuh)
- [src/common/quantile.h](src/common/quantile.h)
- [src/common/row_set.h](src/common/row_set.h)
- [src/common/threading_utils.cc](src/common/threading_utils.cc)
- [src/common/threading_utils.h](src/common/threading_utils.h)
- [src/data/gradient_index.cc](src/data/gradient_index.cc)
- [src/data/gradient_index.h](src/data/gradient_index.h)
- [src/data/quantile_dmatrix.cu](src/data/quantile_dmatrix.cu)
- [src/tree/common_row_partitioner.h](src/tree/common_row_partitioner.h)
- [src/tree/constraints.cu](src/tree/constraints.cu)
- [src/tree/constraints.cuh](src/tree/constraints.cuh)
- [src/tree/hist/evaluate_splits.h](src/tree/hist/evaluate_splits.h)
- [src/tree/hist/histogram.h](src/tree/hist/histogram.h)
- [src/tree/split_evaluator.h](src/tree/split_evaluator.h)
- [src/tree/updater_approx.cc](src/tree/updater_approx.cc)
- [src/tree/updater_quantile_hist.cc](src/tree/updater_quantile_hist.cc)
- [tests/cpp/common/test_column_matrix.cc](tests/cpp/common/test_column_matrix.cc)
- [tests/cpp/common/test_hist_util.cc](tests/cpp/common/test_hist_util.cc)
- [tests/cpp/common/test_hist_util.cu](tests/cpp/common/test_hist_util.cu)
- [tests/cpp/common/test_hist_util.h](tests/cpp/common/test_hist_util.h)
- [tests/cpp/common/test_partition_builder.cc](tests/cpp/common/test_partition_builder.cc)
- [tests/cpp/common/test_quantile.cc](tests/cpp/common/test_quantile.cc)
- [tests/cpp/common/test_quantile.cu](tests/cpp/common/test_quantile.cu)
- [tests/cpp/common/test_quantile.h](tests/cpp/common/test_quantile.h)
- [tests/cpp/common/test_threading_utils.cc](tests/cpp/common/test_threading_utils.cc)
- [tests/cpp/data/test_gradient_index.cc](tests/cpp/data/test_gradient_index.cc)
- [tests/cpp/tree/hist/test_evaluate_splits.cc](tests/cpp/tree/hist/test_evaluate_splits.cc)
- [tests/cpp/tree/hist/test_histogram.cc](tests/cpp/tree/hist/test_histogram.cc)
- [tests/cpp/tree/test_approx.cc](tests/cpp/tree/test_approx.cc)
- [tests/cpp/tree/test_column_split.cc](tests/cpp/tree/test_column_split.cc)
- [tests/cpp/tree/test_column_split.h](tests/cpp/tree/test_column_split.h)
- [tests/cpp/tree/test_common_partitioner.cc](tests/cpp/tree/test_common_partitioner.cc)
- [tests/cpp/tree/test_constraints.cu](tests/cpp/tree/test_constraints.cu)
- [tests/cpp/tree/test_evaluate_splits.h](tests/cpp/tree/test_evaluate_splits.h)
- [tests/cpp/tree/test_quantile_hist.cc](tests/cpp/tree/test_quantile_hist.cc)

</details>



## Purpose and Scope

This document covers the CPU histogram-based tree construction method implemented in XGBoost, accessible via the `grow_quantile_histmaker` tree updater. This method constructs decision trees by building histograms of quantized gradient statistics and evaluating splits on these histograms. It is the default and recommended tree method for CPU training in XGBoost.

For GPU histogram construction, see [2.4.2](). For the approximate histogram method that reconstructs quantiles for each tree, see the `grow_histmaker` updater in [src/tree/updater_approx.cc]().

**Sources**: [src/tree/updater_quantile_hist.cc:1-6]()

---

## Overview

The CPU histogram method consists of two main builder classes that share common infrastructure:

- **`QuantileHistMaker`**: The tree updater interface that delegates to builder implementations [src/tree/updater_quantile_hist.cc:504-504]().
- **`HistUpdater`**: Builder for single-target (scalar output) trees [src/tree/updater_quantile_hist.cc:315-315]().
- **`MultiTargetHistBuilder`**: Builder for multi-target (vector output) trees [src/tree/updater_quantile_hist.cc:157-157]().

Both builders follow the same general pattern: quantize input data, build histograms of gradient statistics, evaluate splits on histograms, and partition rows to child nodes.

Title: CPU Histogram Architecture
```mermaid
graph TB
    QuantileHistMaker["QuantileHistMaker<br/>(TreeUpdater)"]
    HistUpdater["HistUpdater<br/>(single-target)"]
    MultiTargetHistBuilder["MultiTargetHistBuilder<br/>(multi-target)"]
    
    QuantileHistMaker -->|"delegates to"| HistUpdater
    QuantileHistMaker -->|"delegates to"| MultiTargetHistBuilder
    
    subgraph "Shared Infrastructure"
        GHistIndexMatrix["GHistIndexMatrix<br/>(quantized data)"]
        MultiHistogramBuilder["MultiHistogramBuilder<br/>(histogram construction)"]
        HistEvaluator["HistEvaluator<br/>(split evaluation)"]
        CommonRowPartitioner["CommonRowPartitioner<br/>(row assignment)"]
    end
    
    HistUpdater -->|uses| GHistIndexMatrix
    HistUpdater -->|uses| MultiHistogramBuilder
    HistUpdater -->|uses| HistEvaluator
    HistUpdater -->|uses| CommonRowPartitioner
    
    MultiTargetHistBuilder -->|uses| GHistIndexMatrix
    MultiTargetHistBuilder -->|uses| MultiHistogramBuilder
    MultiTargetHistBuilder -->|uses| HistMultiEvaluator
    MultiTargetHistBuilder -->|uses| CommonRowPartitioner
```

**Sources**: [src/tree/updater_quantile_hist.cc:118-595](), [src/tree/updater_quantile_hist.cc:504-595](), [src/tree/updater_quantile_hist.cc:315-501](), [src/tree/updater_quantile_hist.cc:118-310]()

---

## Key Data Structures

### GHistIndexMatrix

The `GHistIndexMatrix` stores the quantized representation of the training data where continuous feature values are mapped to discrete bin indices. This quantization enables efficient histogram construction and reduces memory usage.

Title: Quantized Data Representation
```mermaid
graph LR
    subgraph "Raw Data"
        SparsePage["SparsePage<br/>(CSR format)"]
    end
    
    subgraph "GHistIndexMatrix"
        index["index: Index<br/>(compressed bin indices)"]
        row_ptr["row_ptr: vector&lt;size_t&gt;<br/>(CSR row pointers)"]
        cut["cut: HistogramCuts<br/>(bin boundaries)"]
        columns["columns_: ColumnMatrix<br/>(column-wise access)"]
    end
    
    SparsePage -->|"quantize"| index
    SparsePage -->|"build"| row_ptr
    
    index -->|"compressed with"| cut
    index -->|"transposed to"| columns
```

The `Index` class supports compression for dense data by storing bin offsets per feature rather than absolute bin indices, reducing storage from 32-bit to 8-bit or 16-bit integers when possible [src/common/hist_util.h:201-205]().

**Sources**: [src/data/gradient_index.h:43-295](), [src/common/hist_util.h:228-351](), [src/common/hist_util.cc:143-147]()

### ColumnMatrix

The `ColumnMatrix` provides column-wise access to the quantized data, which is essential for efficient histogram construction. It supports both dense and sparse column representations.

Title: Columnar Data Storage
```mermaid
graph TB
    ColumnMatrix["ColumnMatrix"]
    
    subgraph "Column Types"
        DenseColumn["DenseColumnIter&lt;BinIdxT, any_missing&gt;<br/>(contiguous bin indices)"]
        SparseColumn["SparseColumnIter&lt;BinIdxT&gt;<br/>(row indices + bin indices)"]
    end
    
    subgraph "Storage"
        index_["index_: vector&lt;uint8_t&gt;<br/>(bin data)"]
        row_ind_["row_ind_: vector&lt;size_t&gt;<br/>(row indices for sparse)"]
        missing_["missing_: MissingIndicator<br/>(bitfield for missing values)"]
        type_["type_: vector&lt;ColumnType&gt;<br/>(dense/sparse per feature)"]
    end
    
    ColumnMatrix -->|contains| DenseColumn
    ColumnMatrix -->|contains| SparseColumn
    
    DenseColumn -->|reads from| index_
    DenseColumn -->|checks| missing_
    SparseColumn -->|reads from| index_
    SparseColumn -->|reads from| row_ind_
```

**Sources**: [src/common/column_matrix.h:147-436](), [src/common/column_matrix.h:112-138](), [src/common/column_matrix.h:63-106]()

### BoundedHistCollection

The `BoundedHistCollection` manages histogram storage with a cache size limit. When the cache is full, it evicts older histograms while keeping the most recently used ones.

**Sources**: [src/tree/hist/hist_cache.h:1-200]()

---

## Training Flow

The tree construction follows a breadth-first expansion strategy managed by the `Driver` class. The `UpdateTree` function template orchestrates the entire process:

Title: CPU Histogram Training Logic
```mermaid
graph TD
    Start["UpdateTree()"]
    InitData["InitData()<br/>(setup data structures)"]
    InitRoot["InitRoot()<br/>(build root histogram)"]
    
    Start --> InitData
    InitData --> InitRoot
    InitRoot --> PushDriver["driver.Push(root_candidate)"]
    PushDriver --> Pop["expand_set = driver.Pop()"]
    
    Pop --> CheckEmpty{"expand_set.empty()?"}
    CheckEmpty -->|yes| LeafPartition["LeafPartition()<br/>(assign leaf IDs)"]
    CheckEmpty -->|no| ApplySplit
    
    ApplySplit["ApplyTreeSplit()<br/>(create child nodes)"]
    ApplySplit --> UpdatePosition["UpdatePosition()<br/>(partition rows)"]
    UpdatePosition --> CheckValid{"valid_candidates?"}
    
    CheckValid -->|yes| BuildHist["BuildHistogram()<br/>(child histograms)"]
    CheckValid -->|no| Push["driver.Push(best_splits)"]
    
    BuildHist --> EvalSplits["EvaluateSplits()<br/>(find best splits)"]
    EvalSplits --> Push
    Push --> Pop
    
    LeafPartition --> End["End"]
```

### UpdateTree Function Template

The `UpdateTree` function template at [src/tree/updater_quantile_hist.cc:94-151]() is parameterized by `ExpandEntry` type (either `CPUExpandEntry` or `MultiExpandEntry`) and the updater type. Key steps:

1. **InitData** [src/tree/updater_quantile_hist.cc:99-99](): Initialize partitioner for each data batch, allocate histogram storage.
2. **InitRoot** [src/tree/updater_quantile_hist.cc:103-103](): Compute root gradient sum, build root histogram, evaluate root split.
3. **Loop until no candidates**:
   - **ApplyTreeSplit** [src/tree/updater_quantile_hist.cc:121-121](): Create child nodes in tree.
   - **UpdatePosition** [src/tree/updater_quantile_hist.cc:129-129](): Partition training instances to left/right children.
   - **BuildHistogram** [src/tree/updater_quantile_hist.cc:133-133](): Build histograms for child nodes.
   - **EvaluateSplits** [src/tree/updater_quantile_hist.cc:142-142](): Find best split for each child.
4. **LeafPartition** [src/tree/updater_quantile_hist.cc:149-149](): Assign final leaf IDs to training instances.

**Sources**: [src/tree/updater_quantile_hist.cc:94-151]()

---

## Histogram Construction

Histogram construction is the most performance-critical operation. The `MultiHistogramBuilder` class manages parallel histogram building with subtraction tricks.

### Build Strategy

For each internal node, we can either:
1. **Build explicitly**: Scan rows assigned to the node and accumulate gradient statistics into bins.
2. **Subtract from parent**: Use sibling's histogram: `hist[node] = hist[parent] - hist[sibling]`.

Title: Histogram Build Logic
```mermaid
graph TB
    subgraph "Node Assignment Strategy"
        Parent["Parent Node<br/>hist computed"]
        Left["Left Child"]
        Right["Right Child"]
        
        Parent -->|"build explicitly"| Left
        Parent -->|"subtract:<br/>right = parent - left"| Right
    end
    
    subgraph "BuildHistLeftRight"
        AssignNodes["AssignNodes()<br/>(decide build vs subtract)"]
        BuildHist["BuildHist()<br/>(parallel build)"]
        SyncHist["SyncHistogram()<br/>(reduce + subtract)"]
        
        AssignNodes --> BuildHist
        BuildHist --> SyncHist
    end
```

**Function: `BuildHistLeftRight`**

[src/tree/hist/histogram.h:197-240]() implements the main entry point that:
1. Calls `AssignNodes` to determine which nodes to build explicitly vs subtract.
2. For each data batch (page), calls `BuildHist` to accumulate histograms.
3. Calls `SyncHistogram` to perform allreduce in distributed mode and compute subtraction.

**Sources**: [src/tree/hist/histogram.h:197-240](), [src/common/hist_util.cc:88-121]()

### Parallel Histogram Accumulation

The core histogram building happens in `BuildHist`, which dispatches to specialized kernels based on data characteristics:

Title: Histogram Building Kernels
```mermaid
graph LR
    BuildHist["BuildHist&lt;any_missing&gt;()"]
    
    subgraph "Dispatch by Data Format"
        RowWise["RowsWiseBuildHistKernel<br/>(iterate rows, then features)"]
        ColWise["ColsWiseBuildHistKernel<br/>(iterate features, then rows)"]
    end
    
    subgraph "Optimizations"
        Prefetch["Software Prefetch<br/>(for sparse access)"]
        Compression["Bin Compression<br/>(8/16/32-bit indices)"]
    end
    
    BuildHist -->|"read_by_column=false"| RowWise
    BuildHist -->|"read_by_column=true"| ColWise
    
    RowWise -->|uses| Prefetch
    RowWise -->|supports| Compression
```

**Row-wise Kernel**: [src/common/hist_util.cc:212-285]()
- Iterates over rows in the node.
- For each row, iterates over features and accumulates gradients into histogram bins.
- Uses software prefetching for non-contiguous access patterns.
- Supports compressed bin indices for dense data.

**Column-wise Kernel**: [src/common/hist_util.cc:288-335]()
- Iterates over features first, then rows.
- Can be more cache-friendly for certain sparsity patterns.
- Controlled by `read_by_column` parameter.

**Sources**: [src/common/hist_util.cc:212-335](), [src/common/hist_util.cc:370-389]()

### Parallel Reduction

The `ParallelGHistBuilder` manages thread-local histogram buffers and merges them:

1. Each thread gets initialized histogram buffer.
2. Threads accumulate into their local buffers in parallel.
3. `ReduceToRows` merges thread-local histograms into the target histogram [src/tree/updater_quantile_hist.cc:59-71]().

**Sources**: [src/tree/updater_quantile_hist.cc:59-71](), [src/common/hist_util.h:473-642]()

---

## Split Evaluation

The `HistEvaluator` class evaluates potential splits by scanning histogram bins and computing gain for each possible split point.

### Split Enumeration

For numerical features, the evaluator performs both forward and backward scans to handle missing values correctly:

Title: Split Search Strategy
```mermaid
graph TB
    EvaluateSplits["EvaluateSplits()"]
    
    subgraph "Per Feature Type"
        Numerical["Numerical Feature"]
        Categorical["Categorical Feature"]
    end
    
    subgraph "Numerical Split"
        Forward["EnumerateSplit&lt;+1&gt;<br/>(left accumulate)"]
        Backward["EnumerateSplit&lt;-1&gt;<br/>(right accumulate)"]
        CheckMissing{"missing values?"}
        
        Forward --> CheckMissing
        CheckMissing -->|yes| Backward
        CheckMissing -->|no| Skip["skip backward"]
    end
    
    subgraph "Categorical Split"
        OneHot["EnumerateOneHot<br/>(one-hot encoding)"]
        Partition["EnumeratePart<br/>(partition-based)"]
        CheckBins{"n_bins <= max_cat_to_onehot?"}
        
        CheckBins -->|yes| OneHot
        CheckBins -->|no| Partition
    end
    
    EvaluateSplits --> Numerical
    EvaluateSplits --> Categorical
    Numerical --> Forward
    Categorical --> CheckBins
```

**Sources**: [src/tree/hist/evaluate_splits.h:332-414](), [src/tree/hist/evaluate_splits.h:261-329]()

### Numerical Feature Enumeration

**Forward Scan** [src/tree/hist/evaluate_splits.h:261-329]():
- Accumulates gradient sum from left to right.
- For each bin, computes: `left_sum += hist[bin]`, `right_sum = parent_sum - left_sum`.
- Evaluates split gain and updates best split if improved.

**Backward Scan**: Same as forward but accumulates right to left, handles missing values going to the right child.

**Split Gain Calculation**:
```
gain = CalcSplitGain(left_sum, right_sum) - parent_gain
```

**Sources**: [src/tree/hist/evaluate_splits.h:261-329]()

### Categorical Feature Splits

**One-Hot Encoding** [src/tree/hist/evaluate_splits.h:112-170]():
- Used when number of categories <= `max_cat_to_onehot` (default: 4).
- Each category is evaluated independently.
- Tests both `category == value` (left) and `category != value` (right).

**Partition-Based** [src/tree/hist/evaluate_splits.h:188-255]():
- Used for high-cardinality categoricals.
- Sorts categories by gradient/hessian ratio.
- Enumerates all possible partitions of sorted categories.

**Sources**: [src/tree/hist/evaluate_splits.h:112-255]()

---

## Row Partitioning

After applying a split to the tree, training instances must be partitioned to the left and right child nodes. The `CommonRowPartitioner` manages this using the `PartitionBuilder`.

Title: Row Partitioning Flow
```mermaid
graph TB
    UpdatePosition["UpdatePosition()"]
    
    subgraph "Column Split Mode"
        CollectDecisions["Collect local decisions<br/>(decision_bits_)"]
        AllreduceBits["Allreduce decision bits"]
        ApplyDecisions["Apply decisions to partition"]
    end
    
    subgraph "Row Split Mode"
        DirectPartition["Direct partition<br/>(PartitionBuilder)"]
    end
    
    UpdatePosition -->|"is_col_split_=true"| CollectDecisions
    UpdatePosition -->|"is_col_split_=false"| DirectPartition
    
    CollectDecisions --> AllreduceBits
    AllreduceBits --> ApplyDecisions
    
    subgraph "PartitionBuilder Operations"
        PartitionKernel["PartitionKernel<br/>(split rows by predicate)"]
        MergePartitions["MergePartitions<br/>(merge thread results)"]
    end
    
    DirectPartition --> PartitionKernel
    ApplyDecisions --> PartitionKernel
    PartitionKernel --> MergePartitions
```

**Sources**: [src/tree/common_row_partitioner.h:195-276](), [src/common/partition_builder.h:32-258]()

---

## Multi-Target Support

The `MultiTargetHistBuilder` extends histogram construction to vector-output trees where each leaf predicts multiple targets.

Title: Single vs Multi-Target Comparison
```mermaid
graph LR
    subgraph "Single-Target (HistUpdater)"
        ScalarHist["1D Histogram<br/>(n_bins gradients)"]
        ScalarEval["HistEvaluator<br/>(scalar weights)"]
    end
    
    subgraph "Multi-Target (MultiTargetHistBuilder)"
        VectorHist["nD Histograms<br/>(n_bins × n_targets)"]
        VectorEval["HistMultiEvaluator<br/>(vector weights)"]
    end
    
    ScalarHist -->|"extends to"| VectorHist
    ScalarEval -->|"extends to"| VectorEval
```

**Histogram Storage**: Instead of one histogram per node, we maintain `n_targets` histograms per node, one for each output dimension.

**Sources**: [src/tree/updater_quantile_hist.cc:157-310](), [src/tree/hist/evaluate_splits.h:476-600]()

---

## Distributed Training Support

Both row-split and column-split distributed training are supported.

### Row-Split Distribution

In row-split mode, each worker has all features but different training instances:

1. **Quantile Sketch**: Workers independently sketch local data, then sync via allreduce [src/common/quantile.cc:93-154]().
2. **Histogram Sync**: After building local histograms, they are allreduced in `SyncHistogram` [src/tree/hist/histogram.h:178-195]().
3. **Gradient Sum**: Root gradient sum is allreduced via `GlobalSum` [src/tree/updater_quantile_hist.cc:15-16]().

Title: Row-Split Histogram Synchronization
```mermaid
graph TB
    subgraph "Worker 0"
        Data0["Rows 0-999"]
        Hist0["Local Histogram"]
    end
    
    subgraph "Worker 1"
        Data1["Rows 1000-1999"]
        Hist1["Local Histogram"]
    end
    
    subgraph "Allreduce"
        Sync["collective::Allreduce"]
    end
    
    Hist0 -->|"partial histogram"| Sync
    Hist1 -->|"partial histogram"| Sync
    Sync -->|"global histogram"| Hist0
    Sync -->|"global histogram"| Hist1
```

**Sources**: [src/tree/hist/histogram.h:178-195](), [src/common/quantile.cc:93-154]()

### Column-Split Distribution

In column-split mode, each worker has all instances but different features:

1. **Quantile Sketch**: Each worker sketches its local features independently.
2. **Split Evaluation**: Each worker finds best split among its local features.
3. **Split Allgather**: Workers exchange their best local splits via `AllgatherColumnSplit` [src/tree/hist/evaluate_splits.h:36-70]().
4. **Row Partitioning**: All workers use the global best split to partition rows using allreduced decision bits [src/tree/common_row_partitioner.h:58-175]().

**Sources**: [src/tree/hist/evaluate_splits.h:36-70](), [src/tree/common_row_partitioner.h:32-176]()

---

## Configuration Parameters

Key parameters from `HistMakerTrainParam` [src/tree/hist/hist_param.h:1-100]():

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_cached_hist_node` | Maximum number of cached histograms | 65536 |
| `debug_synchronize` | Verify tree consistency in distributed mode | false |

Standard `TrainParam` parameters [src/tree/param.h:1-300]() that affect behavior:

| Parameter | Description |
|-----------|-------------|
| `max_bin` | Maximum number of bins for continuous features |
| `max_cat_to_onehot` | Threshold for one-hot vs partition categorical splits |
| `sparse_threshold` | Threshold to determine dense vs sparse columns |

**Sources**: [src/tree/hist/hist_param.h:1-100](), [src/tree/param.h:1-300]()

---

## Performance Characteristics

### Memory Usage

**Histogram Storage**: `n_nodes × n_bins × sizeof(GradientPairPrecise)` where typically `n_bins ≈ 256 × n_features`.

**Bin Compression**: Dense data with few bins uses 8-bit or 16-bit indices instead of 32-bit, reducing `GHistIndexMatrix` size by up to 4× [src/common/hist_util.h:201-205]().

### Computation Optimization

1. **Subtraction Trick**: Reduces histogram builds by ~50% by computing sibling histograms via subtraction [src/common/hist_util.cc:109-121]().
2. **Parallel Histogram Building**: Thread-level parallelism via `ParallelFor` [src/common/threading_utils.h:1-100]().
3. **Software Prefetching**: Used in row-wise kernel for sparse data [src/common/hist_util.cc:25-29]().

**Sources**: [src/common/hist_util.cc:25-121](), [src/tree/updater_quantile_hist.cc:59-71]()

---

