<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/cuvs · page 6 Benchmarking · fetched 2026-11-22 -->

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/tests/neighbors/ann_mg_c.cu](c/tests/neighbors/ann_mg_c.cu)
- [cpp/bench/ann/CMakeLists.txt](cpp/bench/ann/CMakeLists.txt)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_diskann.cu](cpp/bench/ann/src/cuvs/cuvs_cagra_diskann.cu)
- [cpp/bench/ann/src/cuvs/cuvs_vamana.cu](cpp/bench/ann/src/cuvs/cuvs_vamana.cu)
- [cpp/bench/ann/src/cuvs/cuvs_vamana_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_vamana_wrapper.h)
- [cpp/bench/ann/src/diskann/diskann_benchmark.cpp](cpp/bench/ann/src/diskann/diskann_benchmark.cpp)
- [cpp/bench/ann/src/diskann/diskann_wrapper.h](cpp/bench/ann/src/diskann/diskann_wrapper.h)
- [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp](cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp)
- [cpp/bench/ann/src/faiss/faiss_cpu_wrapper.h](cpp/bench/ann/src/faiss/faiss_cpu_wrapper.h)
- [cpp/bench/ann/src/faiss/faiss_gpu_benchmark.cu](cpp/bench/ann/src/faiss/faiss_gpu_benchmark.cu)
- [cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h](cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h)
- [cpp/cmake/patches/faiss-1.14-cuvs-26.08.diff](cpp/cmake/patches/faiss-1.14-cuvs-26.08.diff)
- [python/cuvs_bench/cuvs_bench/config/algorithms.yaml](python/cuvs_bench/cuvs_bench/config/algorithms.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra_diskann.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra_diskann.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_vamana.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_vamana.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/diskann_memory.yaml](python/cuvs_bench/cuvs_bench/config/algos/diskann_memory.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/diskann_ssd.yaml](python/cuvs_bench/cuvs_bench/config/algos/diskann_ssd.yaml)

</details>



The benchmarking area has two related entry points: the `cuvs_bench` Python tool and a C++ ANN benchmark harness. The Python configuration maps algorithm names to benchmark executables and indicates whether they require a GPU; the C++ harness provides benchmark implementations for cuVS and external algorithms. Dataset handling and result analysis are covered in the child pages. [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84](), [cpp/bench/ann/CMakeLists.txt:13-55]()

Sources: [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84](), [cpp/bench/ann/CMakeLists.txt:13-55]()

---

### Benchmarking Architecture

At a high level, algorithm names in the Python configuration map to named C++ benchmark executables. The C++ build options determine which algorithm implementations can be included; benchmark source files provide algorithm-specific wrappers and entry points. [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84](), [cpp/bench/ann/CMakeLists.txt:13-55](), [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:101-139](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:76-106]()

**Diagram: Algorithm Configuration to Benchmark Implementation**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["algorithms.yaml: cuvs_cagra"] --> B["Executable: CUVS_CAGRA_ANN_BENCH"]
        C["algorithms.yaml: faiss_cpu_ivf_flat"] --> D["Executable: FAISS_CPU_IVF_FLAT_ANN_BENCH"]
        E["algorithms.yaml: diskann_memory"] --> F["Executable: DISKANN_MEMORY_ANN_BENCH"]
    end
    subgraph "Code Entity Space"
        B --> G["CUVS_ANN_BENCH_USE_CUVS_CAGRA"]
        D --> H["create_algo: faiss_cpu_ivf_flat"]
        F --> I["create_algo: diskann_memory"]
        H --> J["run_main"]
        I --> J
    end
```

Sources: [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:13-15](), [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:22-24](), [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:73-75](), [cpp/bench/ann/CMakeLists.txt:31-35](), [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:110-139](), [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:169-172](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:86-106](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:130-133]()

**Diagram: C++ Harness Algorithm Dispatch**

```mermaid
graph LR
    A["run_main"] --> B["REGISTER_ALGO_INSTANCE"]
    B --> C["create_algo"]
    C --> D["faiss_cpu_ivf_flat"]
    C --> E["diskann_memory"]
    C --> F["cuvs_vamana"]
    D --> G["faiss_cpu<T>"]
    E --> H["diskann_memory<T>"]
    F --> I["cuvs_vamana<T, IdxT>"]
```

Sources: [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:101-139](), [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:165-172](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:86-106](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:126-133](), [cpp/bench/ann/src/cuvs/cuvs_vamana.cu:31-50](), [cpp/bench/ann/src/cuvs/cuvs_vamana.cu:68-80]()

---

### [cuvs_bench Python Tool](#6.1)

The Python package’s `algorithms.yaml` connects benchmark algorithm names—including cuVS, Faiss, HNSWlib, and DiskANN variants—to executable names and GPU requirements. This configuration is the high-level mapping between experiment choices and the C++ benchmark programs. [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84]()

For details on the Python tool, its backends, configurations, dataset and ground-truth handling, exports, and plots, see [cuvs_bench Python Tool](#6.1).

Sources: [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84]()

---

### [C++ ANN Benchmark Harness](#6.2)

The C++ ANN benchmark build exposes options for selecting algorithm implementations, including cuVS algorithms and wrappers for Faiss, HNSWlib, DiskANN, and other implementations. Individual benchmark sources define algorithm creation and parameter parsing; for example, the Faiss CPU and DiskANN benchmark sources dispatch from algorithm names to wrappers. [cpp/bench/ann/CMakeLists.txt:13-55](), [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:101-139](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:86-106]()

For details on the runner, data loading, wrappers, instrumentation, and result storage, see [C++ ANN Benchmark Harness](#6.2).

Sources: [cpp/bench/ann/CMakeLists.txt:13-55](), [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:101-139](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:86-106]()

---

### Supported Algorithms & Dataset Management

The configuration and CMake options show that the harness can include a range of cuVS and third-party algorithms. The table gives examples rather than an exhaustive inventory; availability depends on build options and GPU requirements. Detailed dataset management and result analysis are described in the child pages. [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84](), [cpp/bench/ann/CMakeLists.txt:13-55]()

| Category | Examples in benchmark configuration/build | Configuration or build indicators |
| :--- | :--- | :--- |
| cuVS | `cuvs_cagra`, `cuvs_ivf_flat`, `cuvs_ivf_pq`, `cuvs_brute_force`, `cuvs_vamana` | `CUVS_ANN_BENCH_USE_CUVS_*` options |
| Faiss | GPU and CPU Flat, IVF, CAGRA, and HNSW variants | `CUVS_ANN_BENCH_USE_FAISS_*` options |
| Other implementations | `hnswlib`, `diskann_memory`, `diskann_ssd`, GGNN | Corresponding benchmark options and executable mappings |

Sources: [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84](), [cpp/bench/ann/CMakeLists.txt:13-55]()

---

