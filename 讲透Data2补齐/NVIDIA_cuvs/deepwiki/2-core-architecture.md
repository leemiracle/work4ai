<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/cuvs · page 2 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/src/neighbors/brute_force.cpp](c/src/neighbors/brute_force.cpp)
- [c/src/neighbors/ivf_flat.cpp](c/src/neighbors/ivf_flat.cpp)
- [c/src/neighbors/mg_ivf_flat.cpp](c/src/neighbors/mg_ivf_flat.cpp)
- [c/src/neighbors/mg_ivf_pq.cpp](c/src/neighbors/mg_ivf_pq.cpp)
- [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h](cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_diskann_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_diskann_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h)
- [cpp/cmake/thirdparty/get_cuvs.cmake](cpp/cmake/thirdparty/get_cuvs.cmake)
- [cpp/cmake/thirdparty/get_raft.cmake](cpp/cmake/thirdparty/get_raft.cmake)
- [cpp/include/cuvs/neighbors/common.hpp](cpp/include/cuvs/neighbors/common.hpp)
- [cpp/include/cuvs/util/file_io.hpp](cpp/include/cuvs/util/file_io.hpp)
- [cpp/src/neighbors/brute_force_serialize.cu](cpp/src/neighbors/brute_force_serialize.cu)
- [cpp/src/neighbors/ivf_flat/ivf_flat_serialize.cuh](cpp/src/neighbors/ivf_flat/ivf_flat_serialize.cuh)
- [examples/README.md](examples/README.md)
- [examples/cmake/thirdparty/get_cuvs.cmake](examples/cmake/thirdparty/get_cuvs.cmake)
- [examples/cpp/src/balanced_kmeans_example.cu](examples/cpp/src/balanced_kmeans_example.cu)
- [python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py](python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml)

</details>



cuVS separates its C++ algorithms from a C-facing interface and organizes shared execution and data-view concepts around RAFT types. This page outlines those architectural boundaries and links to the child pages for implementation details. [cpp/include/cuvs/neighbors/common.hpp:9-22]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:9-22]()

## Layered System Overview

The C++ layer exposes algorithm and shared types under namespaces such as `cuvs::neighbors` and `cuvs::distance`. The C API provides a C-callable boundary for operations such as brute-force index construction and search, translating tensor inputs into C++ views before invoking the C++ API. [cpp/include/cuvs/neighbors/common.hpp:46-61]()[c/src/neighbors/brute_force.cpp:27-46]()

System Layers and Code Entities:
```mermaid
graph TD
    C["C caller"] --> API["cuvsBruteForceBuild"]
    API --> DLPACK["DLManagedTensor"]
    API --> CPP["cuvs::neighbors::brute_force::build"]
    CPP --> RES["raft::resources"]
    CPP --> VIEW["raft::device_matrix_view"]
    CPP --> METRIC["cuvs::distance::DistanceType"]
```
Sources: [c/src/neighbors/brute_force.cpp:27-46](), [c/src/neighbors/brute_force.cpp:143-158](), [cpp/include/cuvs/neighbors/common.hpp:9-22](), [cpp/include/cuvs/neighbors/common.hpp:135-144]()

RAFT is a direct infrastructure dependency: cuVS configures the `raft::raft` target, and shared neighbor headers use RAFT resource, array, span, and accessor types. [cpp/cmake/thirdparty/get_raft.cmake:40-58]()[cpp/include/cuvs/neighbors/common.hpp:10-22]()

Sources: [cpp/cmake/thirdparty/get_raft.cmake:40-58](), [cpp/include/cuvs/neighbors/common.hpp:10-22]()

---

## Core Components

### RAFT Dependency and Resources

The C++ APIs accept `raft::resources` as the execution context; for example, brute-force serialization and deserialization use it directly. The C brute-force implementation converts `cuvsResources_t` to a `raft::resources` pointer before calling into C++ APIs. [cpp/src/neighbors/brute_force_serialize.cu:22-26]()[cpp/src/neighbors/brute_force_serialize.cu:86-89]()[c/src/neighbors/brute_force.cpp:29-45]()

Sources: [cpp/src/neighbors/brute_force_serialize.cu:22-26](), [cpp/src/neighbors/brute_force_serialize.cu:86-89](), [c/src/neighbors/brute_force.cpp:29-45]()

### Common Data Structures

Shared neighbor headers include RAFT mdarray, mdspan, resource, and accessor facilities. They declare `dataset` and `dataset_view` abstractions, while the C brute-force API adapts `DLManagedTensor` inputs to RAFT device-matrix views. [cpp/include/cuvs/neighbors/common.hpp:10-22]()[cpp/include/cuvs/neighbors/common.hpp:163-177]()[c/src/neighbors/brute_force.cpp:35-45]()

Code entities at the tensor boundary:
```mermaid
flowchart LR
    TENSOR["DLManagedTensor"] --> CONVERT["cuvs::core::from_dlpack"]
    CONVERT --> VIEW["raft::device_matrix_view"]
    VIEW --> BUILD["cuvs::neighbors::brute_force::build"]
    BUILD --> INDEX["cuvs::neighbors::brute_force::index"]
```
Sources: [c/src/neighbors/brute_force.cpp:27-46](), [c/src/neighbors/brute_force.cpp:60-67]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:10-22](), [cpp/include/cuvs/neighbors/common.hpp:163-177](), [c/src/neighbors/brute_force.cpp:35-45]()

### Distance Metrics

`cuvs::neighbors::index_params` carries a `cuvs::distance::DistanceType` metric and a `metric_arg`. The C brute-force build path converts its `cuvsDistanceType` input to that C++ metric type before building the index. For details, see [Distance Metrics & Primitives](#2.1). [cpp/include/cuvs/neighbors/common.hpp:135-144]()[c/src/neighbors/brute_force.cpp:40-45]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:135-144](), [c/src/neighbors/brute_force.cpp:40-45]()

---

## Subsystem Interaction

This example traces the C brute-force build boundary: a C API function receives a managed tensor and resource handle, adapts the tensor to a RAFT view, then calls the C++ build API. [c/src/neighbors/brute_force.cpp:27-46]()[c/src/neighbors/brute_force.cpp:143-158]()

Brute-Force Build Boundary:
```mermaid
sequenceDiagram
    participant Caller as "C caller"
    participant CAPI as "cuvsBruteForceBuild"
    participant Adapt as "cuvs::core::from_dlpack"
    participant Core as "cuvs::neighbors::brute_force::build"
    Caller->>CAPI: "dataset_tensor, cuvsResources_t"
    CAPI->>Adapt: "DLManagedTensor*"
    Adapt-->>CAPI: "raft::device_matrix_view"
    CAPI->>Core: "raft::resources, index_params, view"
    Core-->>CAPI: "brute_force::index"
    CAPI-->>Caller: "opaque index address"
```
Sources: [c/src/neighbors/brute_force.cpp:27-46](), [c/src/neighbors/brute_force.cpp:143-158]()

Sources: [c/src/neighbors/brute_force.cpp:27-46](), [c/src/neighbors/brute_force.cpp:143-158]()

---

## Child Pages

### [Distance Metrics & Primitives](#2.1)

Covers distance metrics and related primitives. [cpp/include/cuvs/neighbors/common.hpp:135-144]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:135-144]()

### [C API Layer](#2.2)

Covers the C ABI, including resource handles, opaque index handles, and DLPack tensor interoperability. [c/src/neighbors/brute_force.cpp:27-46]()[c/src/neighbors/brute_force.cpp:120-140]()

Sources: [c/src/neighbors/brute_force.cpp:27-46](), [c/src/neighbors/brute_force.cpp:120-140]()

### [JIT LTO Kernel System](#2.3)

Covers the JIT LTO kernel system and its supporting build components. [cpp/cmake/thirdparty/get_raft.cmake:40-58]()

Sources: [cpp/cmake/thirdparty/get_raft.cmake:40-58]()

---

