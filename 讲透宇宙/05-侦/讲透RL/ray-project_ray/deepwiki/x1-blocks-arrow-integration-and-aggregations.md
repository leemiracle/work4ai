<!-- source: DeepWiki mcp.deepwiki.com · repo ray-project/ray · extra page Blocks, Arrow Integration, and Aggregations · fetched 2026-11-13 -->

# Blocks, Arrow Integration, and Aggregations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/data/api/_autogen.rst](doc/source/data/api/_autogen.rst)
- [doc/source/data/api/aggregate.rst](doc/source/data/api/aggregate.rst)
- [doc/source/data/api/datatype.rst](doc/source/data/api/datatype.rst)
- [python/ray/air/util/tensor_extensions/arrow.py](python/ray/air/util/tensor_extensions/arrow.py)
- [python/ray/data/_internal/arrow_aggregation.py](python/ray/data/_internal/arrow_aggregation.py)
- [python/ray/data/_internal/arrow_block.py](python/ray/data/_internal/arrow_block.py)
- [python/ray/data/_internal/arrow_ops/transform_pyarrow.py](python/ray/data/_internal/arrow_ops/transform_pyarrow.py)
- [python/ray/data/_internal/compute.py](python/ray/data/_internal/compute.py)
- [python/ray/data/_internal/datasource/databricks_uc_datasource.py](python/ray/data/_internal/datasource/databricks_uc_datasource.py)
- [python/ray/data/_internal/datasource/lerobot_datasource.py](python/ray/data/_internal/datasource/lerobot_datasource.py)
- [python/ray/data/_internal/execution/operators/hash_aggregate_v2.py](python/ray/data/_internal/execution/operators/hash_aggregate_v2.py)
- [python/ray/data/_internal/gpu_shuffle/hash_aggregate.py](python/ray/data/_internal/gpu_shuffle/hash_aggregate.py)
- [python/ray/data/_internal/object_extensions/arrow.py](python/ray/data/_internal/object_extensions/arrow.py)
- [python/ray/data/_internal/object_extensions/pandas.py](python/ray/data/_internal/object_extensions/pandas.py)
- [python/ray/data/_internal/pandas_block.py](python/ray/data/_internal/pandas_block.py)
- [python/ray/data/_internal/row.py](python/ray/data/_internal/row.py)
- [python/ray/data/_internal/table_block.py](python/ray/data/_internal/table_block.py)
- [python/ray/data/_internal/tensor_extensions/arrow.py](python/ray/data/_internal/tensor_extensions/arrow.py)
- [python/ray/data/_internal/tensor_extensions/pandas.py](python/ray/data/_internal/tensor_extensions/pandas.py)
- [python/ray/data/_internal/tensor_extensions/utils.py](python/ray/data/_internal/tensor_extensions/utils.py)
- [python/ray/data/aggregate.py](python/ray/data/aggregate.py)
- [python/ray/data/block.py](python/ray/data/block.py)
- [python/ray/data/datasource/datasource.py](python/ray/data/datasource/datasource.py)
- [python/ray/data/datatype.py](python/ray/data/datatype.py)
- [python/ray/data/preprocessor.py](python/ray/data/preprocessor.py)
- [python/ray/data/preprocessors/chain.py](python/ray/data/preprocessors/chain.py)
- [python/ray/data/preprocessors/concatenator.py](python/ray/data/preprocessors/concatenator.py)
- [python/ray/data/preprocessors/dag.py](python/ray/data/preprocessors/dag.py)
- [python/ray/data/preprocessors/discretizer.py](python/ray/data/preprocessors/discretizer.py)
- [python/ray/data/preprocessors/encoder.py](python/ray/data/preprocessors/encoder.py)
- [python/ray/data/preprocessors/hasher.py](python/ray/data/preprocessors/hasher.py)
- [python/ray/data/preprocessors/imputer.py](python/ray/data/preprocessors/imputer.py)
- [python/ray/data/preprocessors/normalizer.py](python/ray/data/preprocessors/normalizer.py)
- [python/ray/data/preprocessors/scaler.py](python/ray/data/preprocessors/scaler.py)
- [python/ray/data/preprocessors/tokenizer.py](python/ray/data/preprocessors/tokenizer.py)
- [python/ray/data/preprocessors/torch.py](python/ray/data/preprocessors/torch.py)
- [python/ray/data/preprocessors/transformer.py](python/ray/data/preprocessors/transformer.py)
- [python/ray/data/preprocessors/utils.py](python/ray/data/preprocessors/utils.py)
- [python/ray/data/preprocessors/vectorizer.py](python/ray/data/preprocessors/vectorizer.py)
- [python/ray/data/stats.py](python/ray/data/stats.py)
- [python/ray/data/tests/datasource/test_databricks_uc_datasource.py](python/ray/data/tests/datasource/test_databricks_uc_datasource.py)
- [python/ray/data/tests/datasource/test_lerobot.py](python/ray/data/tests/datasource/test_lerobot.py)
- [python/ray/data/tests/preprocessors/test_chain.py](python/ray/data/tests/preprocessors/test_chain.py)
- [python/ray/data/tests/preprocessors/test_encoder.py](python/ray/data/tests/preprocessors/test_encoder.py)
- [python/ray/data/tests/preprocessors/test_imputer.py](python/ray/data/tests/preprocessors/test_imputer.py)
- [python/ray/data/tests/preprocessors/test_preprocessors.py](python/ray/data/tests/preprocessors/test_preprocessors.py)
- [python/ray/data/tests/preprocessors/test_preprocessors_arrow_backed.py](python/ray/data/tests/preprocessors/test_preprocessors_arrow_backed.py)
- [python/ray/data/tests/preprocessors/test_scaler.py](python/ray/data/tests/preprocessors/test_scaler.py)
- [python/ray/data/tests/test_aggregations.py](python/ray/data/tests/test_aggregations.py)
- [python/ray/data/tests/test_arrow_block.py](python/ray/data/tests/test_arrow_block.py)
- [python/ray/data/tests/test_dataset_aggregrations.py](python/ray/data/tests/test_dataset_aggregrations.py)
- [python/ray/data/tests/test_dataset_stats.py](python/ray/data/tests/test_dataset_stats.py)
- [python/ray/data/tests/test_gpu_aggregate.py](python/ray/data/tests/test_gpu_aggregate.py)
- [python/ray/data/tests/test_pandas_block.py](python/ray/data/tests/test_pandas_block.py)
- [python/ray/data/tests/test_tensor_extension.py](python/ray/data/tests/test_tensor_extension.py)
- [python/ray/data/tests/test_transform_pyarrow.py](python/ray/data/tests/test_transform_pyarrow.py)
- [python/ray/data/tests/unit/test_datatype.py](python/ray/data/tests/unit/test_datatype.py)
- [python/ray/data/tests/unit/test_transform_pyarrow.py](python/ray/data/tests/unit/test_transform_pyarrow.py)

</details>



## Purpose and Scope

This document details the core data structures and execution primitives underlying Ray Data. It covers the `Block` abstraction (`ArrowBlock`, `PandasBlock`, `TableBlock`) [python/ray/data/block.py:55-55] and its companion accessors and builders [python/ray/data/_internal/arrow_block.py:159-198, python/ray/data/_internal/table_block.py:51-175], Apache Arrow transform utilities (`transform_pyarrow.py`, chunk combining, and hashing) [python/ray/data/_internal/arrow_ops/transform_pyarrow.py:41-110, python/ray/data/tests/test_arrow_block.py:27-95], custom tensor extension types for multi-dimensional arrays [python/ray/data/_internal/tensor_extensions/arrow.py:98-115], batching and iteration mechanisms [python/ray/data/block.py:84-104], distributed aggregation functions (`AggregateFn` and `AggregateFnV2`) [python/ray/data/aggregate.py:74-192], and the built-in feature engineering preprocessors library (`OrdinalEncoder`, etc.) [python/ray/data/preprocessors/encoder.py:74-176].

---

## 1. The Block Abstraction and Accessors

Ray Data processes datasets as a collection of immutable chunks of data called **Blocks**. A `Block` is physically represented as either a `pyarrow.Table` or a `pandas.DataFrame` [python/ray/data/block.py:55-55]. To provide a unified uniform interface over these differing underlying formats, Ray Data defines the `BlockAccessor` class hierarchy [python/ray/data/block.py:53-54].

### Block Hierarchy and Building

- **`Block`**: A type alias union representing `pyarrow.Table` or `pandas.DataFrame` [python/ray/data/block.py:55-55].
- **`BlockAccessor`**: An abstract base class providing uniform methods to query block length, column names, slice data, and iterate over rows or batches.
- **`TableBlockAccessor`**: Implements shared tabular operations for both Arrow and Pandas blocks [python/ray/data/_internal/table_block.py:175-177].
- **`ArrowBlockAccessor`**: Specialized accessor for `pyarrow.Table` blocks, managing `ArrowRow` creation and tensor column projections [python/ray/data/_internal/arrow_block.py:89-146].
- **`TableBlockBuilder` / `ArrowBlockBuilder`**: Incremental builders that buffer Python dictionaries or rows before compacting them into vectorized Arrow tables or Pandas dataframes [python/ray/data/_internal/table_block.py:51-72, python/ray/data/_internal/arrow_block.py:166-198].

Diagram: Block Abstraction and Accessor Hierarchy
```mermaid
graph TD
    BlockUnion["Block"] --> BlockAcc["BlockAccessor"]
    BlockAcc --> TableAcc["TableBlockAccessor"]
    TableAcc --> ArrowAcc["ArrowBlockAccessor"]
    TableAcc --> PandasAcc["PandasBlockAccessor"]
    
    BuilderBase["BlockBuilder"] --> TableBuilder["TableBlockBuilder"]
    TableBuilder --> ArrowBuilder["ArrowBlockBuilder"]
    TableBuilder --> PandasBuilder["PandasBlockBuilder"]

    subcode1["python/ray/data/block.py"] -.-> BlockUnion
    subcode2["python/ray/data/_internal/table_block.py"] -.-> TableAcc
    subcode3["python/ray/data/_internal/arrow_block.py"] -.-> ArrowAcc
    subcode4["python/ray/data/_internal/arrow_block.py"] -.-> ArrowBuilder

    style BlockUnion fill:#fff,stroke:#333,stroke-width:1px
    style BlockAcc fill:#fff,stroke:#333,stroke-width:1px
    style TableAcc fill:#fff,stroke:#333,stroke-width:1px
    style ArrowAcc fill:#fff,stroke:#333,stroke-width:1px
    style TableBuilder fill:#fff,stroke:#333,stroke-width:1px
    style ArrowBuilder fill:#fff,stroke:#333,stroke-width:1px
```

Sources:
- `python/ray/data/block.py:53-81`
- `python/ray/data/_internal/arrow_block.py:159-198`
- `python/ray/data/_internal/table_block.py:51-175`

---

## 2. Arrow Integration and Transform Utilities

Ray Data relies heavily on Apache Arrow for zero-copy deserialization, columnar memory layout, and vectorized computation. When operations like sorting, hashing, or chunk joining are requested, Ray Data routes them through high-performance transform modules.

### Pyarrow Transform Operations

- **Sorting (`transform_pyarrow.py` / `transform_polars.py`)**: Computes sort indices via `pyarrow.compute.sort_indices` and materializes sorted tables using `take_table` [python/ray/data/_internal/arrow_ops/transform_pyarrow.py:70-74].
- **Hash Partitioning (`_hash_partition_vectorized`)**: Partitions an Arrow table into `num_partitions` by hashing specified columns [python/ray/data/_internal/arrow_ops/transform_pyarrow.py:158-173]. It inspects schemas via `_has_unhashable_pandas_types()` to detect unhashable nested or tensor types and switches between vectorized pandas hashing and row-by-row PyArrow scalar hashing [python/ray/data/_internal/arrow_ops/transform_pyarrow.py:85-110].
- **Chunk Combining (`combine_chunked_array`)**: Recombines fragmented chunked arrays exceeding 2 GiB or fragment limits into contiguous memory chunks up to `INT32_MAX` to accelerate slicing operations [python/ray/data/tests/test_arrow_block.py:27-95].

Diagram: Arrow Transform Pipeline for Hash Partitioning
```mermaid
graph TD
    InputTable["pyarrow.Table"] --> CheckHash["_has_unhashable_pandas_types"]
    CheckHash -- "HashablePrimitives" --> PandasHash["pd.util.hash_pandas_object"]
    CheckHash -- "UnhashableNestedOrTensors" --> RowHash["RowByRowScalarHashing"]
    PandasHash --> PartIndices["ComputePartitionIndices"]
    RowHash --> PartIndices
    PartIndices --> SortIndices["pac.sort_indices"]
    SortIndices --> ZeroCopySlice["ContiguousZeroCopySlices"]

    subcode5["python/ray/data/_internal/arrow_ops/transform_pyarrow.py"] -.-> CheckHash
    subcode6["python/ray/data/_internal/arrow_ops/transform_pyarrow.py"] -.-> PandasHash
    subcode7["python/ray/data/_internal/arrow_ops/transform_pyarrow.py"] -.-> RowHash

    style InputTable fill:#fff,stroke:#333,stroke-width:1px
    style PandasHash fill:#fff,stroke:#333,stroke-width:1px
    style RowHash fill:#fff,stroke:#333,stroke-width:1px
    style ZeroCopySlice fill:#fff,stroke:#333,stroke-width:1px
```

Sources:
- `python/ray/data/_internal/arrow_ops/transform_pyarrow.py:41-173`
- `python/ray/air/util/tensor_extensions/arrow.py:5-9`
- `python/ray/data/tests/test_arrow_block.py:27-95`

### Tensor Extension Types

To support machine learning workloads involving multi-dimensional arrays (such as images and tensors), Ray Data implements custom Arrow extension types and formats (`FixedShapeTensorFormat`, `ArrowTensorTypeV2`, etc.) [python/ray/data/_internal/tensor_extensions/arrow.py:98-115]. These extensions wrap raw numeric buffers and allow zero-copy conversions between Ray datasets, PyArrow tables, and NumPy/PyTorch tensors, complete with robust metadata deserialization fallback mechanisms [python/ray/data/_internal/tensor_extensions/arrow.py:131-149].

Sources:
- `python/ray/data/_internal/tensor_extensions/arrow.py:98-149`
- `python/ray/air/util/tensor_extensions/arrow.py:5-10`

---

## 3. Batching and Data Iteration

Ray Data supports batch processing via user-facing formats and internal batchers to feed machine learning training loops and UDF execution pipelines efficiently.

- **Batch Formats (`BatchFormat`, `DataBatch`)**: Users can specify batch formats as Pandas DataFrames (`pandas`), PyArrow Tables (`pyarrow`), NumPy dictionaries (`numpy`), or cuDF DataFrames (`cudf`) [python/ray/data/block.py:84-104].
- **Block Batching (`batch_blocks`)**: Combines and slices internal blocks to form uniform batch sizes defined by row counts or byte limits (e.g., `RAY_DATA_DEFAULT_BATCH_SIZE_BYTES`) [python/ray/data/block.py:78-104].

Sources:
- `python/ray/data/block.py:78-104`

---

## 4. Distributed Aggregation Functions

Ray Data provides a rich set of aggregations for grouped datasets (`dataset.groupby(...).aggregate(...)`). 

- **`AggregateFn` (Deprecated)**: The legacy class defining custom aggregations through `init`, `accumulate_row` or `accumulate_block`, `merge`, and `finalize` callables [python/ray/data/aggregate.py:74-186].
- **`AggregateFnV2`**: The modern base class designed for high-performance distributed aggregations, requiring subclasses to implement vectorized block accumulation and combination methods [python/ray/data/aggregate.py:189-192].
- **Arrow Aggregation Specs (`ArrowAggSpec`)**: Built-in aggregations (`sum_spec`, `mean_spec`, `count_spec`, `minmax_spec`, `distinct_spec`) push down execution directly into Apache Arrow compute kernels for maximal throughput [python/ray/data/aggregate.py:25-35].

Sources:
- `python/ray/data/aggregate.py:25-192`
- `python/ray/data/_internal/arrow_aggregation.py`

---

## 5. Preprocessors Library

The `ray.data.preprocessors` library provides stateful feature engineering transformers built directly on top of the Dataset API. Preprocessors implement a `fit`, `transform`, and `fit_transform` lifecycle.

- **`Preprocessor`**: Base abstract class handling metadata collection, state persistence, and pandas-like conversion routines such as `_to_pandas_like` and `_drop_stale_pandas_metadata` [python/ray/data/preprocessor.py:26-115, python/ray/data/preprocessor.py:125-180].
- **`OrdinalEncoder`**: Encodes categorical features into ordinal integers ranging from $0$ to $n-1$, handling unseen values as `float("nan")` and supporting list-valued columns [python/ray/data/preprocessors/encoder.py:74-176].
- **Other Preprocessors**: Includes scalers (`StandardScaler`, `MinMaxScaler`), imputers (`SimpleImputer`), vectorizers, and concatenators.

Sources:
- `python/ray/data/preprocessor.py:26-180`
- `python/ray/data/preprocessors/encoder.py:74-176`

---

