<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · page 3 NCCL M2N: Cross-Group Reshard Library · fetched 2026-11-24 -->

# NCCL M2N: Cross-Group Reshard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_m2n/README.md](nccl_m2n/README.md)
- [nccl_m2n/src/m2n_init.cc](nccl_m2n/src/m2n_init.cc)
- [nccl_m2n/src/nccl_m2n.h](nccl_m2n/src/nccl_m2n.h)
- [nccl_m2n/src/reshard_cache.cc](nccl_m2n/src/reshard_cache.cc)
- [nccl_m2n/src/reshard_call_setup.h](nccl_m2n/src/reshard_call_setup.h)
- [nccl_m2n/src/reshard_staging.cu](nccl_m2n/src/reshard_staging.cu)
- [nccl_m2n/tests/basic_api_test_core.h](nccl_m2n/tests/basic_api_test_core.h)

</details>



## Purpose and Scope

NCCL M2N (`libnccl_m2n`) is a standalone NCCL-based extension library designed for cross-group GPU data movement [nccl_m2n/README.md:3-13](). Its primary capability is the **reshard** operation, which allows an application to redistribute a global distributed tensor between two disjoint groups of GPU processes—such as trainer ranks and generator/inference ranks—where each group maintains a different sharding or replication layout [nccl_m2n/README.md:4-13](). 

This page provides a high-level overview of the library's core abstractions, public entry points, and architectural structure. For exhaustive technical details, consult the child pages linked below:
- [M2N Public API and Initialization](#3.1) — C types, initialization routines, configuration management, and environment variables.
- [Reshard Engine Internals](#3.2) — Mesh geometry derivation, staging buffers, kernel pipelines, and memory transports.
- [M2N Tests and Benchmarks](#3.3) — Test matrices, validation suites, and performance benchmarking harnesses.

---

## Core Abstractions: Meshes and Distributed Tensors

The reshard library models distributed tensor layouts using two primary host-side descriptors defined in `nccl_m2n.h`:

1. **Mesh Descriptor (`ncclMesh_t`)**: Pure topology representing a multidimensional grid of ranks (analogous to PyTorch DTensor's `DeviceMesh` or JAX's `Mesh`) [nccl_m2n/src/nccl_m2n.h:68-91](). It defines the rank interval starting at `startRank` with dimensions specified by `dims` [nccl_m2n/src/nccl_m2n.h:79-91]().
2. **Distributed Tensor Descriptor (`ncclDistTensor_t`)**: Combines a local rank buffer pointer (`dataPtr`), local tensor shape (`localShape`), data type (`dtype`), a reference to an `ncclMesh_t`, and an array of per-axis **placements** [nccl_m2n/src/nccl_m2n.h:123-158]().

Placements map mesh axes onto tensor dimensions using two helper macros:
- `NCCL_RESHARD_REPLICATE` (`-1`): The mesh axis replicates the tensor slice [nccl_m2n/src/nccl_m2n.h:103-104]().
- `NCCL_RESHARD_SHARD(d)` (`d`): The mesh axis shards tensor dimension `d` (`0 <= d < ndims`) [nccl_m2n/src/nccl_m2n.h:103-107]()`.

### Diagram: Natural Language Concepts to Code Entities (Meshes & Tensors)

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        DeviceMesh["Device Mesh (Topology)"]
        TensorPlacement["Per-Axis Tensor Placement"]
        LocalTile["Rank Local Buffer & Shape"]
    end

    subgraph CodeSpace["Code Entity Space (`nccl_m2n.h`)"]
        MeshStruct["ncclMesh_t\n(dims, ndims, startRank)"]
        DistTensorStruct["ncclDistTensor_t\n(dataPtr, localShape, dtype, mesh, placements)"]
        PlacementMacro["NCCL_RESHARD_REPLICATE\nNCCL_RESHARD_SHARD(d)"]
    end

    DeviceMesh -->|Mapped to| MeshStruct
    TensorPlacement -->|Configured via| PlacementMacro
    PlacementMacro -->|Referenced by| DistTensorStruct
    LocalTile -->|Stored in| DistTensorStruct
    MeshStruct -->|Embedded in| DistTensorStruct
```
Sources: `nccl_m2n/src/nccl_m2n.h:79-158](), [nccl_m2n/README.md:53-62`

---

## Public Entry Points

Applications invoke reshard operations through two primary entry points that accept source and destination distributed tensors within an NCCL communicator [nccl_m2n/README.md:9-13]():

- `ncclReshard`: Utilizes internal staging buffers managed automatically by the library, requiring no pre-registered symmetric memory window [nccl_m2n/src/reshard_staging.cu:11-25]().
- `ncclReshardWithWindow`: Optimized for callers supplying a pre-registered user window via `ncclCommWindowRegister` [nccl_m2n/tests/basic_api_test_core.h:56-64]().

Every rank in the communicator—including those outside both source and destination meshes—must participate collectively and supply both descriptors (passing `dataPtr = NULL` on non-participating sides) so that every rank derives identical transfer geometry [nccl_m2n/README.md:63-68]().

### Diagram: Reshard Execution and Call Setup Flow

```mermaid
graph TD
    subgraph API["Public C API Layer"]
        ReshardCall["ncclReshard(...)"]
        WindowCall["ncclReshardWithWindow(...)"]
    end

    subgraph Setup["Call Setup & Validation (`reshard_call_setup.h`)"]
        PrepTensor["reshardPrepareTensorSetup()\n(Canonicalizes 1D/2D layouts)"]
        ValBuffers["reshardValidateActiveBuffers()"]
        GetComm["reshardGetOrCreateDevComm()\n(Caches device communicators)"]
    end

    subgraph Transports["Execution Engine (`reshard_staging.cu`)"]
        DirectAlgo["DIRECT Transport\n(Direct RDMA/P2P)"]
        PackAlgo["PACK Staging Transport\n(Default ring/staging path)"]
        PipeAlgo["PIPE Staging Transport\n(TMA pipeline path)"]
    end

    ReshardCall --> PrepTensor
    WindowCall --> PrepTensor
    PrepTensor --> ValBuffers
    ValBuffers --> GetComm
    GetComm --> DirectAlgo
    GetComm --> PackAlgo
    GetComm --> PipeAlgo
```
Sources: `nccl_m2n/src/reshard_staging.cu:11-25](), [nccl_m2n/src/reshard_call_setup.h:27-78`

---

## Child Pages & Detailed Architecture

The documentation for NCCL M2N is divided into the following child pages:

### 3.1 M2N Public API and Initialization
Covers the complete type definitions in `nccl_m2n.h`, library initialization (`ncclM2nInit`), configuration structures (`ncclM2nConfig_t`), group management (`ncclM2nGroupStart`/`End`), reshard call setup, the reshard cache layer, and environment variable parsing [nccl_m2n/src/nccl_m2n.h:79-158]().
- For details, see [M2N Public API and Initialization](#3.1).

### 3.2 Reshard Engine Internals
Examines mesh geometry derivation, tensor setup preparation, load-balancing heuristics, split-communicator and user-window transports, staging buffer pools, packing kernels, and profiling utilities [nccl_m2n/src/reshard_staging.cu:11-25](), [nccl_m2n/src/reshard_call_setup.h:27-77]().
- For details, see [Reshard Engine Internals](#3.2).

### 3.3 M2N Tests and Benchmarks
Details the testing surface including basic API tests [nccl_m2n/tests/basic_api_test_core.h:9-26](), pipe-graph regression tests, CTA count restrictions, CI scripts, and performance benchmarking drivers with model and system JSON configurations.
- For details, see [M2N Tests and Benchmarks](#3.3).

---

