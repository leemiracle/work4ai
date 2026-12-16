<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page Multi-DataFrame Operations · fetched 2026-11-19 -->

# Multi-DataFrame Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/dataframe/dask_expr/_concat.py](dask/dataframe/dask_expr/_concat.py)
- [dask/dataframe/dask_expr/_merge.py](dask/dataframe/dask_expr/_merge.py)
- [dask/dataframe/dask_expr/_merge_asof.py](dask/dataframe/dask_expr/_merge_asof.py)
- [dask/dataframe/dask_expr/tests/test_concat.py](dask/dataframe/dask_expr/tests/test_concat.py)
- [dask/dataframe/dask_expr/tests/test_distributed.py](dask/dataframe/dask_expr/tests/test_distributed.py)
- [dask/dataframe/dask_expr/tests/test_merge_asof.py](dask/dataframe/dask_expr/tests/test_merge_asof.py)
- [dask/dataframe/methods.py](dask/dataframe/methods.py)
- [dask/dataframe/multi.py](dask/dataframe/multi.py)
- [dask/dataframe/shuffle.py](dask/dataframe/shuffle.py)
- [dask/dataframe/tests/test_merge_column_and_index.py](dask/dataframe/tests/test_merge_column_and_index.py)
- [dask/dataframe/tests/test_multi.py](dask/dataframe/tests/test_multi.py)
- [dask/dataframe/tests/test_shuffle.py](dask/dataframe/tests/test_shuffle.py)
- [docs/source/array-gufunc.rst](docs/source/array-gufunc.rst)
- [docs/source/dataframe-indexing.rst](docs/source/dataframe-indexing.rst)
- [docs/source/spark.rst](docs/source/spark.rst)
- [docs/source/support.rst](docs/source/support.rst)

</details>



## Purpose and Scope

This page documents operations that combine multiple DataFrames in Dask, including `merge`, `join`, and `concat`. These operations handle both aligned partitions (where divisions are known and compatible) and unaligned partitions (requiring shuffle operations). This implementation is primarily driven by the `dask-expr` query planning engine which optimizes these operations before graph construction.

## Architectural Overview

Multi-DataFrame operations in Dask fall into two fundamental categories based on how partitions interact:

**Aligned Partitions**: When DataFrames are joined on their index with known, compatible divisions, Dask can determine exactly which partitions interact with each other. This enables efficient, embarrassingly parallel operations.

**Unaligned Partitions**: When joining on arbitrary columns or when divisions are unknown, any partition from one DataFrame may interact with any partition from another. This requires a shuffle operation to redistribute data.

### High-Level Flow

```mermaid
graph TB
    Input["Multiple DataFrames"]
    CheckDivisions{"Known<br/>Divisions?"}
    CheckAligned{"Aligned<br/>on Index?"}
    AlignPath["Aligned Join Path"]
    ShufflePath["Shuffle Join Path"]
    AlignOp["Repartition / Align"]
    ParallelJoin["Parallel merge_chunk<br/>per partition"]
    ShuffleOp["RearrangeByColumn / Shuffle"]
    Result["Result DataFrame"]
    
    Input --> CheckDivisions
    CheckDivisions -->|Yes| CheckAligned
    CheckDivisions -->|No| ShufflePath
    CheckAligned -->|Yes| AlignPath
    CheckAligned -->|No| ShufflePath
    
    AlignPath --> AlignOp
    AlignOp --> ParallelJoin
    ParallelJoin --> Result
    
    ShufflePath --> ShuffleOp
    ShuffleOp --> ParallelJoin
    ParallelJoin --> Result
```

Sources: [dask/dataframe/multi.py:1-55](), [dask/dataframe/dask_expr/_merge.py:54-92]()

## Aligned Partition Joins

When DataFrames have known divisions and are joined on their index, Dask performs a process to ensure partition boundaries match.

### Partition Alignment

The system ensures all input DataFrames have matching partition boundaries. If divisions differ, Dask uses `Repartition` [dask/dataframe/dask_expr/_merge.py:29-29]() to split and concatenate existing partitions until they align. This step is relatively cheap compared to a full shuffle.

### Partition Filtering and Pushdown

The `Merge` expression in `dask-expr` supports filter pushdown through joins. If a filter is applied after a merge, Dask attempts to push that filter into the underlying DataFrames before the join occurs [dask/dataframe/dask_expr/_merge.py:100-124]().

- **Left Join**: Predicates on left-side columns can be pushed down [dask/dataframe/dask_expr/_merge.py:111-111]().
- **Right Join**: Predicates on right-side columns can be pushed down [dask/dataframe/dask_expr/_merge.py:113-113]().
- **Inner Join**: Predicates on either side can be pushed down.

### Parallel Merge

Once aligned, each partition pair is merged independently using `merge_chunk` [dask/dataframe/multi.py:77-144]().

```mermaid
graph LR
    L0["Left Partition 0"]
    L1["Left Partition 1"]
    R0["Right Partition 0"]
    R1["Right Partition 1"]
    
    MC0["merge_chunk"]
    MC1["merge_chunk"]
    
    O0["Output Partition 0"]
    O1["Output Partition 1"]
    
    L0 --> MC0
    R0 --> MC0
    MC0 --> O0
    
    L1 --> MC1
    R1 --> MC1
    MC1 --> O1
```

Sources: [dask/dataframe/multi.py:10-38](), [dask/dataframe/dask_expr/_merge.py:100-163]()

## Hash Joins via Shuffle

When joining on an arbitrary column or when divisions are unknown, Dask performs a hash join by shuffling data in each input by that column [dask/dataframe/multi.py:44-55]().

### Partitioning Index Algorithm

The `partitioning_index` function creates a deterministic mapping of rows to partitions [dask/dataframe/shuffle.py:69-95]().

**Process**:
1. Compute hash of the join column(s) using `hash_object_dispatch` [dask/dataframe/shuffle.py:92-92]().
2. Take modulo with number of partitions: `hash % npartitions` [dask/dataframe/shuffle.py:92-92]().
3. Return partition assignment array [dask/dataframe/shuffle.py:95-95]().

### Shuffle Group Implementation

The `shuffle_group` function splits a DataFrame into groups based on partition assignment [dask/dataframe/shuffle.py:168-212](). For large numbers of partitions, Dask uses multi-stage shuffling to avoid a quadratic number of tasks [dask/dataframe/shuffle.py:181-183]().

Sources: [dask/dataframe/shuffle.py:69-95](), [dask/dataframe/shuffle.py:168-212]()

## Merge Implementation Details

### merge_chunk Function

The core merge operation per partition is handled by `merge_chunk` [dask/dataframe/multi.py:77-144]().

**Key Responsibilities**:
1. **Categorical Dtype Handling**: Unions categorical columns from both DataFrames to ensure consistent categories [dask/dataframe/multi.py:89-122]().
2. **Left-Semi Join Support**: Converts left-semi joins to inner joins with de-duplicated right DataFrame [dask/dataframe/multi.py:123-131]().
3. **Empty Left Frame Workaround**: Corrects column order if the left frame is empty [dask/dataframe/multi.py:136-137]().
4. **Empty Output Workaround**: Ensures empty merge results maintain correct index dtypes [dask/dataframe/multi.py:142-143]().

### Dtype Mismatch Warning

The `warn_dtype_mismatch` function checks for merge column dtype mismatches and issues a warning with an ASCII table showing the differences [dask/dataframe/multi.py:147-173]().

Sources: [dask/dataframe/multi.py:77-144](), [dask/dataframe/multi.py:147-173]()

## Merge Asof Operations

Merge asof is a specialized ordered join that matches on the nearest key rather than exact equality.

### Partition Pairing

The `pair_partitions` function determines which partitions from the left and right DataFrames need to be joined based on their divisions [dask/dataframe/multi.py:181-214]().

### Implementation logic

```mermaid
graph TB
    L["Left Divisions"]
    R["Right Divisions"]
    Pair["pair_partitions"]
    M["merge_asof_padded"]
    
    L --> Pair
    R --> Pair
    Pair --> M
```

Sources: [dask/dataframe/multi.py:181-214](), [dask/dataframe/multi.py:217-231]()

## Concat Operations

The `Concat` expression [dask/dataframe/dask_expr/_concat.py:27-27]() handles combining multiple DataFrames along an axis.

### Division Logic
- **Axis 0**: If divisions are monotonic (last of previous < first of next), they are combined [dask/dataframe/dask_expr/_concat.py:98-104](). Otherwise, divisions are marked unknown [dask/dataframe/dask_expr/_concat.py:110-110]().
- **Axis 1**: If DataFrames are co-aligned, divisions from the first DataFrame are used [dask/dataframe/dask_expr/_concat.py:90-90]().

### Dtype Coherence
Before concatenation, Dask ensures that all DataFrames have coherent dtypes by inserting `AsType` expressions where necessary to match the output metadata [dask/dataframe/dask_expr/_concat.py:186-201]().

Sources: [dask/dataframe/dask_expr/_concat.py:27-110](), [dask/dataframe/dask_expr/_concat.py:186-201]()

## Broadcast Joins

Broadcast joins are an optimization where a small DataFrame is replicated to all partitions of a large DataFrame, avoiding shuffles.

### Implementation in dask-expr
The `Merge` expression supports a `broadcast` parameter [dask/dataframe/dask_expr/_merge.py:79-79](). When broadcasting, the system identifies the broadcast side and avoids rearranging that side by columns [dask/dataframe/dask_expr/_merge.py:211-222]().

```mermaid
graph TB
    subgraph "Broadcast Join"
        LargeDF["Large DataFrame<br/>(Partitions 0..N)"]
        SmallDF["Small DataFrame<br/>(Broadcasted)"]
        MC["merge_chunk"]
        
        LargeDF --> MC
        SmallDF -- "Replicated" --> MC
    end
```

Sources: [dask/dataframe/dask_expr/_merge.py:67-92](), [dask/dataframe/dask_expr/_merge.py:211-222]()

## Code Entity Mapping

| Concept | Code Entity | File |
| :--- | :--- | :--- |
| Partition Alignment | `Repartition` | [dask/dataframe/dask_expr/_repartition.py]() |
| Merge Expression | `Merge` | [dask/dataframe/dask_expr/_merge.py:54-54]() |
| Concat Expression | `Concat` | [dask/dataframe/dask_expr/_concat.py:27-27]() |
| Per-partition Merge | `merge_chunk` | [dask/dataframe/multi.py:77-77]() |
| Hash Calculation | `partitioning_index` | [dask/dataframe/shuffle.py:69-69]() |
| Grouping for Shuffle | `shuffle_group` | [dask/dataframe/shuffle.py:168-168]() |

Sources: [dask/dataframe/dask_expr/_merge.py](), [dask/dataframe/dask_expr/_concat.py](), [dask/dataframe/multi.py](), [dask/dataframe/shuffle.py]()

---

