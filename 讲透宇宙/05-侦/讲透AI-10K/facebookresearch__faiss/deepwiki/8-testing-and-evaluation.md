<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/faiss · page 8 Testing and Evaluation · fetched 2026-11-19 -->

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchs/bench_fw/benchmark.py](benchs/bench_fw/benchmark.py)
- [benchs/bench_fw/benchmark_io.py](benchs/bench_fw/benchmark_io.py)
- [benchs/bench_fw/descriptors.py](benchs/bench_fw/descriptors.py)
- [benchs/bench_fw/index.py](benchs/bench_fw/index.py)
- [benchs/bench_fw/optimize.py](benchs/bench_fw/optimize.py)
- [benchs/bench_fw/utils.py](benchs/bench_fw/utils.py)
- [benchs/bench_fw_codecs.py](benchs/bench_fw_codecs.py)
- [benchs/bench_fw_ivf.py](benchs/bench_fw_ivf.py)
- [benchs/bench_fw_notebook.ipynb](benchs/bench_fw_notebook.ipynb)
- [benchs/bench_fw_optimize.py](benchs/bench_fw_optimize.py)
- [benchs/bench_fw_range.py](benchs/bench_fw_range.py)
- [tests/test_binary_hashindex.py](tests/test_binary_hashindex.py)
- [tests/test_binary_io.py](tests/test_binary_io.py)
- [tests/test_build_blocks.py](tests/test_build_blocks.py)
- [tests/test_index.py](tests/test_index.py)
- [tests/test_index_composite.py](tests/test_index_composite.py)
- [tests/test_io.py](tests/test_io.py)
- [tests/test_rabitq_fastscan.py](tests/test_rabitq_fastscan.py)
- [tests/test_standalone_codec.py](tests/test_standalone_codec.py)
- [tests/test_swig_wrapper.py](tests/test_swig_wrapper.py)

</details>



This document describes Faiss's testing infrastructure and evaluation framework. It covers the test suite organization, dataset utilities for benchmarking, ground truth computation methods, evaluation metrics, and performance benchmarking tools.

For details on specific test categories, see:
- [Testing Infrastructure](#8.1) — Detailed organization of Python and C++ tests, common utilities, and serialization testing.
- [Benchmarking Framework](#8.2) — Performance measurement tools, automated parameter optimization, and distributed benchmarking.
- [Tutorials and Examples](#8.3) — Step-by-step implementation examples for various index types and hardware backends.

---

## Test Suite Organization

Faiss includes a comprehensive test suite organized by functionality area. Tests are written using Python's `unittest` framework and verify both correctness and performance characteristics.

### Test File Structure

```mermaid
graph TB
    subgraph "Core Index Tests"
        TEST_INDEX["test_index.py<br/>IndexFlat, IVF, PQ, SQ<br/>RangeSearch, Reconstruct"]
        TEST_COMPOSITE["test_index_composite.py<br/>IDMap, PreTransform<br/>Shards, Replicas"]
    end
    
    subgraph "Specialized Index Tests"
        TEST_GRAPH["test_graph_based.py<br/>HNSW, NSG, NNDescent"]
        TEST_FASTSCAN["test_fast_scan.py<br/>test_fast_scan_ivf.py<br/>PQFastScan, IVFPQFastScan"]
        TEST_RABITQ["test_rabitq_fastscan.py<br/>RaBitQ specialized tests"]
    end
    
    subgraph "Infrastructure Tests"
        TEST_IO["test_io.py<br/>Serialization, Callbacks<br/>Memory-mapped IO"]
        TEST_BINARY_IO["test_binary_io.py<br/>Binary index serialization"]
        TEST_BUILD_BLOCKS["test_build_blocks.py<br/>PCA, LinearTransform<br/>HadamardRotation"]
    end
    
    subgraph "Common Utilities"
        COMMON["common_faiss_tests.py<br/>get_dataset, get_dataset_2"]
    end
    
    TEST_INDEX --> COMMON
    TEST_COMPOSITE --> COMMON
    TEST_GRAPH --> COMMON
    TEST_FASTSCAN --> COMMON
    TEST_BUILD_BLOCKS --> COMMON
    
    style TEST_RABITQ fill:#f9f9f9
    style COMMON fill:#e1f5e1
```

**Sources:** [tests/test_index.py:1-12](), [tests/test_index_composite.py:1-20](), [tests/test_io.py:1-16](), [tests/test_build_blocks.py:1-14](), [tests/test_binary_io.py:1-13]()

### Key Test Classes

| Test Class | Purpose | Key Methods |
|------------|---------|-------------|
| `TestIndexFlat` | Exact search correctness | `test_with_blas`, `test_noblas`, `do_test` |
| `EvalIVFPQAccuracy` | IVF+PQ accuracy validation | `test_IndexIVFPQ` |
| `TestPCA` | Vector transform validation | `test_pca`, `test_pca_epsilon` |
| `TestIOVariants` | Serialization error handling | `test_io_error` |
| `TestRemove` | ID management and removal | `test_remove_id_map`, `test_remove_ondisk` |

**Sources:** [tests/test_index.py:26-111](), [tests/test_index.py:194-220](), [tests/test_build_blocks.py:16-67](), [tests/test_io.py:25-58](), [tests/test_index_composite.py:59-160]()

---

## Dataset Utilities

The testing framework utilizes `common_faiss_tests.py` to generate consistent datasets for unit testing. For large-scale evaluation, the `DatasetDescriptor` in the benchmarking framework provides a unified abstraction.

### Dataset Interface Association

```mermaid
graph LR
    subgraph "Natural Language Space"
        DS_GEN["Dataset Generation"]
        STD_DS["Standard Datasets"]
        SYN_DS["Synthetic Data"]
    end

    subgraph "Code Entity Space"
        GET_DS2["common_faiss_tests.get_dataset_2()"]
        DS_DESC["benchs.bench_fw.descriptors.DatasetDescriptor"]
        DS_FROM_NAME["faiss.contrib.datasets.dataset_from_name()"]
        SYN_CLASS["faiss.contrib.datasets.SyntheticDataset"]
    end

    DS_GEN --> GET_DS2
    STD_DS --> DS_FROM_NAME
    SYN_DS --> SYN_CLASS
    DS_DESC --> DS_FROM_NAME
```

**Sources:** [tests/test_index.py:33](), [benchs/bench_fw/descriptors.py:57-128](), [benchs/bench_fw/benchmark_io.py:127-171]()

### Benchmarking Dataset Management
The `DatasetDescriptor` class handles dataset identification and loading across different namespaces:
- **std_t/d/q**: Standard training, database, or query sets (e.g., SIFT1M).
- **syn**: Synthetic data generated with specific seeds.
- **Local**: Files referenced relative to a `BenchmarkIO` path.

**Sources:** [benchs/bench_fw/descriptors.py:57-114](), [benchs/bench_fw/benchmark_io.py:127-151]()

---

## Benchmarking Framework

Faiss includes a structured benchmarking framework (`bench_fw`) designed for reproducible performance evaluation across various index configurations and hardware backends.

### Framework Architecture

```mermaid
graph TB
    subgraph "Benchmarking Core"
        BIO["BenchmarkIO<br/>Handles file I/O, nparray<br/>caching, and remote storage"]
        OP["IndexOperator<br/>Base for Train, Add,<br/>and Search operators"]
    end

    subgraph "Index Management"
        IDX_DESC["IndexDescriptorClassic<br/>Factory strings, params,<br/>and construction logic"]
        IDX_BASE["IndexBase<br/>Wraps IndexFromFactory<br/>and IndexFromCodec"]
    end

    subgraph "Evaluation Logic"
        OPT["optimizer()<br/>Pareto-optimal parameter<br/>search for search_params"]
        METRICS["Metrics<br/>knn_intersection_measure<br/>distance_ratio_measure"]
    end

    BIO --> IDX_BASE
    IDX_DESC --> IDX_BASE
    IDX_BASE --> OP
    OP --> OPT
    OPT --> METRICS
```

**Sources:** [benchs/bench_fw/benchmark_io.py:47-56](), [benchs/bench_fw/descriptors.py:24-54](), [benchs/bench_fw/index.py:49-143](), [benchs/bench_fw/benchmark.py:78-112]()

### Performance Evaluation
The framework evaluates performance using `OperatingPoints` to track the trade-off between accuracy (e.g., `knn_intersection`) and cost (e.g., search time). It supports:
- **Parameter Sweeps**: Automated testing of `nprobe`, `efSearch`, and `max_beam_size`.
- **Pareto Optimization**: Identifying the most efficient configurations for a given accuracy target.
- **Serialization Benchmarking**: Measuring index size and loading times.

For details, see [Benchmarking Framework](#8.2).

**Sources:** [benchs/bench_fw/benchmark.py:78-112](), [benchs/bench_fw/index.py:99-118](), [benchs/bench_fw_notebook.ipynb:101-122]()

---

## Codecs and Transforms Evaluation

Testing also covers standalone codecs and vector transformations to ensure reconstruction accuracy and mathematical correctness.

### Codec Test Components

| Component | Code Entity | Validation Method |
|-----------|-------------|-------------------|
| **Scalar Quantizer** | `TestEncodeDecode.test_SQ8` | `sa_encode` -> `sa_decode` consistency |
| **Product Quantizer** | `TestEncodeDecode.test_PQ6x8` | Double encoding stability check |
| **Vector Transform** | `TestPCA.test_pca` | Energy per component decrease check |
| **Linear Transform** | `TestOrthogonalReconstruct` | `reverse_transform` error margin |

**Sources:** [tests/test_standalone_codec.py:19-81](), [tests/test_build_blocks.py:16-35](), [tests/test_build_blocks.py:159-181]()

---

## Tutorials and Examples

Faiss provides a set of tutorials in both C++ and Python to demonstrate standard usage patterns. These serve as both documentation and functional tests for the library's high-level API.

- **Basic Indexes**: Flat, IVF, and PQ usage.
- **GPU Acceleration**: Single and multi-GPU indexing.
- **Advanced Features**: HNSW, FastScan, and cuVS integration.

For details, see [Tutorials and Examples](#8.3).

**Sources:** [benchs/bench_fw_notebook.ipynb:1-26]() (Note: Notebooks often serve as interactive tutorials for the benchmarking framework).

---

