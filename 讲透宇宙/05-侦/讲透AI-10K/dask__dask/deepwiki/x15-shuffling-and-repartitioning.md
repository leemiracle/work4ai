<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page Shuffling and Repartitioning · fetched 2026-11-19 -->

# Shuffling and Repartitioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/dataframe/backends.py](dask/dataframe/backends.py)
- [dask/dataframe/dispatch.py](dask/dataframe/dispatch.py)
- [dask/dataframe/methods.py](dask/dataframe/methods.py)
- [dask/dataframe/multi.py](dask/dataframe/multi.py)
- [dask/dataframe/partitionquantiles.py](dask/dataframe/partitionquantiles.py)
- [dask/dataframe/shuffle.py](dask/dataframe/shuffle.py)
- [dask/dataframe/tests/test_hashing.py](dask/dataframe/tests/test_hashing.py)
- [dask/dataframe/tests/test_merge_column_and_index.py](dask/dataframe/tests/test_merge_column_and_index.py)
- [dask/dataframe/tests/test_multi.py](dask/dataframe/tests/test_multi.py)
- [dask/dataframe/tests/test_shuffle.py](dask/dataframe/tests/test_shuffle.py)

</details>



This document describes Dask DataFrame's shuffling and repartitioning system, which handles the redistribution of data across partitions. This includes hash-based shuffling for operations like `set_index`, merge/join operations on unpartitioned columns, and the calculation of optimal partition boundaries using approximate quantiles.

For information about merges and joins on partitioned (aligned) indices, see [Multi-DataFrame Operations](#3.1.4). For query planning optimizations, see [Query Planning with dask-expr](#3.1.5).

## Overview and Purpose

Shuffling and repartitioning are critical operations when:
- Setting a new index column that requires data movement (`set_index`).
- Performing hash joins on unpartitioned columns [dask/dataframe/multi.py:41-55]().
- Rebalancing partitions for better parallelism (`repartition`).
- Grouping data by specific columns when partitions aren't already aligned.

The system provides deterministic, hash-based data distribution that ensures rows with the same key values end up in the same partition, enabling efficient parallel operations.

Sources: [dask/dataframe/shuffle.py:1-241](), [dask/dataframe/multi.py:1-55]()

## System Architecture

```mermaid
graph TB
    subgraph "High-Level Operations"
        SetIndex["set_index()<br/>DataFrame method"]
        Shuffle["shuffle()<br/>DataFrame method"]
        Repartition["repartition()<br/>Partition balancing"]
    end
    
    subgraph "Partitioning Strategy"
        PartIndex["partitioning_index()<br/>dask/dataframe/shuffle.py:69-96"]
        SetPartPre["set_partitions_pre()<br/>dask/dataframe/shuffle.py:110-139"]
        CalcQuantiles["Partition Quantiles<br/>dask/dataframe/partitionquantiles.py"]
    end
    
    subgraph "Shuffle Execution"
        ShuffleGroup["shuffle_group()<br/>dask/dataframe/shuffle.py:168-213"]
        ShuffleGroup2["shuffle_group_2()<br/>dask/dataframe/shuffle.py:141-158"]
        HashDispatch["hash_object_dispatch()<br/>dask/dataframe/dispatch.py:18"]
        GroupSplit["group_split_dispatch()<br/>dask/dataframe/dispatch.py:19"]
    end
    
    subgraph "Storage Backend"
        Partd["maybe_buffered_partd<br/>dask/dataframe/shuffle.py:16-62"]
        Collect["collect()<br/>dask/dataframe/shuffle.py:103-108"]
        Barrier["barrier()<br/>dask/dataframe/shuffle.py:98-101"]
    end
    
    SetIndex --> CalcQuantiles
    SetIndex --> SetPartPre
    Shuffle --> ShuffleGroup
    Shuffle --> ShuffleGroup2
    Repartition --> CalcQuantiles
    
    ShuffleGroup --> HashDispatch
    ShuffleGroup --> GroupSplit
    ShuffleGroup2 --> HashDispatch
    ShuffleGroup2 --> GroupSplit
    
    PartIndex --> HashDispatch
    SetPartPre --> PartIndex
    
    ShuffleGroup --> Partd
    Partd --> Collect
    Collect --> Barrier
```

Sources: [dask/dataframe/shuffle.py:1-241](), [dask/dataframe/partitionquantiles.py:1-117](), [dask/dataframe/dispatch.py:1-32]()

## Core Concepts

### Partitioning Index

The `partitioning_index` function computes a deterministic mapping from each record to a partition number [dask/dataframe/shuffle.py:69-73](). It uses hash-based partitioning to ensure identical rows are mapped to the same partition.

**Key characteristics:**
- Returns an array of partition indices [dask/dataframe/shuffle.py:85-86]().
- Uses `hash_object_dispatch` for hash computation [dask/dataframe/shuffle.py:92]().
- Deterministic: same input always produces same output.
- Handles all dtypes by casting to avoid nullability issues if `cast_dtype` is provided [dask/dataframe/shuffle.py:88-91]().

Sources: [dask/dataframe/shuffle.py:69-96]()

### Division-Based Partitioning

The `set_partitions_pre` function determines partitions based on pre-computed division boundaries [dask/dataframe/shuffle.py:110](). This is used when divisions are known (e.g., from quantile calculation) rather than using hash-based assignment.

**Key features:**
- Performs binary search on sorted divisions using `searchsorted` [dask/dataframe/shuffle.py:113]().
- Handles null values using the `na_position` parameter [dask/dataframe/shuffle.py:137]().
- Supports ascending and descending sort orders [dask/dataframe/shuffle.py:112-115]().
- Gracefully handles mixed null and non-null string comparisons that would otherwise cause `TypeError` or `ValueError` [dask/dataframe/shuffle.py:116-130]().

Sources: [dask/dataframe/shuffle.py:110-139]()

## Shuffle Operations

### shuffle_group Function

```mermaid
graph LR
    Input["Input DataFrame<br/>partition"]
    Hash["Hash Computation<br/>hash_object_dispatch()"]
    Compute["Compute target<br/>partition index"]
    Split["Group Split<br/>group_split_dispatch()"]
    Output["Dict of partitions<br/>{0: df0, 1: df1, ...}"]
    
    Input --> Hash
    Hash --> Compute
    Compute --> Split
    Split --> Output
```

The `shuffle_group` function is the core shuffle operation that splits a single DataFrame partition into multiple output partitions based on hash values [dask/dataframe/shuffle.py:168](). It is used in multi-stage shuffles to avoid a quadratic number of tasks [dask/dataframe/shuffle.py:181-182]().

**Algorithm:**
1. Compute hash values for specified columns (or the entire DataFrame) using `hash_object_dispatch` [dask/dataframe/shuffle.py:203]().
2. Apply modulo operation to determine target partitions [dask/dataframe/shuffle.py:205]().
3. Adjust for multi-stage shuffling using the `stage` parameter and `k` splits [dask/dataframe/shuffle.py:211]().
4. Use `group_split_dispatch` to efficiently split the data into a dictionary of DataFrames [dask/dataframe/shuffle.py:212]().

Sources: [dask/dataframe/shuffle.py:168-213]()

### shuffle_group_2 Function

A simpler, single-stage shuffle variant used for hash-based splitting [dask/dataframe/shuffle.py:141]().

**Differences from shuffle_group:**
- No multi-stage logic; it directly hashes and splits based on `nparts` [dask/dataframe/shuffle.py:152]().
- Returns a tuple: `(grouped_dict, empty_df_head)` where the empty DataFrame preserves metadata [dask/dataframe/shuffle.py:157]().

Sources: [dask/dataframe/shuffle.py:141-158]()

## Set Index Implementation

The `set_index` operation can proceed through two paths:

**Path 1: Known Divisions**
When divisions are explicitly provided:
1. Use `set_partitions_pre` to assign rows to partitions via binary search [dask/dataframe/shuffle.py:110-115]().
2. No shuffling required - just index assignment and repartitioning.

**Path 2: Unknown Divisions (Default)**
When divisions must be computed:
1. Sample percentiles from each partition [dask/dataframe/partitionquantiles.py:86-107]().
2. Merge samples across partitions to determine global divisions.
3. Perform hash-based shuffle to redistribute data [dask/dataframe/shuffle.py:168-196]().

Sources: [dask/dataframe/shuffle.py:110-139](), [dask/dataframe/partitionquantiles.py:86-107](), [dask/dataframe/tests/test_shuffle.py:168-194]()

## Partition Quantile Calculation

The partition quantile system determines optimal division boundaries for balanced partitioning. It uses an approximate algorithm to provide robust results in one pass over the data [dask/dataframe/partitionquantiles.py:3-6]().

### Three-Part Algorithm

The algorithm follows the standard streaming percentile approach [dask/dataframe/partitionquantiles.py:12-16]():

**1. Summarize (per partition):**
- Calculate multiple percentiles using `sample_percentiles` [dask/dataframe/partitionquantiles.py:18]().
- Returned percentiles include equally spaced percentiles and random percentiles [dask/dataframe/partitionquantiles.py:90-91]().
- Weight each value proportional to the length of the partition [dask/dataframe/partitionquantiles.py:19-20]().

**2. Merge:**
- Combine summaries to make a new summary [dask/dataframe/partitionquantiles.py:15]().
- Use `merge_sorted` of the values and their weights, typically via a reduction tree [dask/dataframe/partitionquantiles.py:21-22]().

**3. Compress:**
- Periodically compress a summary into a smaller summary [dask/dataframe/partitionquantiles.py:16]().
- In the Dask implementation, this combines weights of equal values [dask/dataframe/partitionquantiles.py:65-66]().

Sources: [dask/dataframe/partitionquantiles.py:1-138]()

### sample_percentiles Function

```python
def sample_percentiles(num_old, num_new, chunk_length, upsample=1.0, random_state=None):
    """
    Construct percentiles for a chunk for repartitioning.
    """
```

Key features:
- Adaptive sampling: The ratio of fixed percentiles to random percentiles depends on the change in partition count [dask/dataframe/partitionquantiles.py:122-127]().
- Scaling: The total number of percentiles calculated across all partitions scales as `npartitions**1.5` [dask/dataframe/partitionquantiles.py:64]().
- Always includes 0th and 100th percentiles to capture overall min and max [dask/dataframe/partitionquantiles.py:52-53]().

Sources: [dask/dataframe/partitionquantiles.py:86-142]()

## Shuffle Methods and Configuration

### Storage Backend (partd)

The disk-based shuffle method uses the `partd` library to spill data to disk when memory is constrained.

**maybe_buffered_partd class** [dask/dataframe/shuffle.py:16-19]():
- Factory for creating `partd` instances.
- Supports compression via the `dataframe.shuffle.compression` configuration [dask/dataframe/shuffle.py:24]().
- Handles temporary directory management via `temporary_directory` config [dask/dataframe/shuffle.py:22]().
- If serialized, it returns a non-buffered `partd` instance [dask/dataframe/shuffle.py:18]().

**collect function** [dask/dataframe/shuffle.py:103]():
- Retrieves partitions from `partd` [dask/dataframe/shuffle.py:106]().
- Ensures cleanup on exceptions using `ensure_cleanup_on_exception` [dask/dataframe/shuffle.py:105]().

Sources: [dask/dataframe/shuffle.py:16-108]()

### Shuffle Utilities

**barrier function** [dask/dataframe/shuffle.py:98]():
- Synchronization primitive for shuffle operations; it consumes all arguments before returning [dask/dataframe/shuffle.py:99-100]().

**shuffle_group_get function** [dask/dataframe/shuffle.py:160]():
- Retrieves a specific partition index `i` from the results of a grouping operation [dask/dataframe/shuffle.py:162-165]().

Sources: [dask/dataframe/shuffle.py:98-166]()

## Integration with Multi-DataFrame Operations

When joining along an unpartitioned index or arbitrary column, Dask performs a hash-join by shuffling data in each input [dask/dataframe/multi.py:44-46]().

**Hash Join Stages** [dask/dataframe/multi.py:50-54]():
1. **Shuffle**: Each input is shuffled on the specified column using `dd.shuffle`.
2. **Parallel Join**: An embarrassingly parallel join is performed across the now-aligned shuffled inputs.

Sources: [dask/dataframe/multi.py:1-55]()

---

