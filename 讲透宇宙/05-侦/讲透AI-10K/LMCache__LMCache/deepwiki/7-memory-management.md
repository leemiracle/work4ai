<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 7 Memory Management · fetched 2026-11-19 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/coding_standards.md](docs/coding_standards.md)
- [docs/design/v1/distributed/l1_manager/l1-manager-types.md](docs/design/v1/distributed/l1_manager/l1-manager-types.md)
- [docs/design/v1/distributed/memory_tags.md](docs/design/v1/distributed/memory_tags.md)
- [lmcache/v1/distributed/api.py](lmcache/v1/distributed/api.py)
- [lmcache/v1/distributed/l1_manager/shadow.py](lmcache/v1/distributed/l1_manager/shadow.py)
- [lmcache/v1/distributed/memory_manager/__init__.py](lmcache/v1/distributed/memory_manager/__init__.py)
- [lmcache/v1/distributed/memory_manager/shadow_l1_memory_manager.py](lmcache/v1/distributed/memory_manager/shadow_l1_memory_manager.py)
- [lmcache/v1/memory_management.py](lmcache/v1/memory_management.py)
- [tests/import_utils.py](tests/import_utils.py)
- [tests/v1/distributed/borrowing_mock.py](tests/v1/distributed/borrowing_mock.py)
- [tests/v1/distributed/test_shadow_l1_manager.py](tests/v1/distributed/test_shadow_l1_manager.py)
- [tests/v1/multiprocess/transport/test_proto_generator.py](tests/v1/multiprocess/transport/test_proto_generator.py)
- [tests/v1/test_memory_allocator_import_surface.py](tests/v1/test_memory_allocator_import_surface.py)
- [tests/v1/test_unified_sglang_kv_adapter.py](tests/v1/test_unified_sglang_kv_adapter.py)
- [tools/check_test_imports.py](tools/check_test_imports.py)

</details>



The memory management subsystem in LMCache provides a comprehensive framework for allocating, tracking, and reclaiming memory buffers used to store key-value (KV) caches across diverse hardware targets including CPU, GPU, and specialized memory spaces `[lmcache/v1/distributed/storage_manager.py:131-182]()`. 

Key responsibilities of this subsystem include:
- Managing memory objects and metadata (`MemoryObj`, `MemoryObjMetadata`) representing physical and logical buffers `[lmcache/v1/memory_management.py:144-209]()`.
- Providing specialized allocators for tensor, mixed, pinned, Device-DAX, cuFile, and paged memory `[lmcache/v1/memory_management.py:7-12]()`.
- Tracking object lifecycles using reference counts and pin counts to safely coordinate eviction `[lmcache/v1/memory_management.py:158-165]()`.
- Coordinating cross-process memory operations via the `lmcache/v1/memory_orchestrator` service.

For comprehensive details on individual allocators, object metadata, reference counting, and eviction policies, see the child page: [Memory Objects and Allocators](#7.1). For cross-process coordination, see [Memory Orchestrator Service](#7.2).

Sources: `[lmcache/v1/distributed/storage_manager.py:131-182]`, `[lmcache/v1/memory_management.py:7-209]()`

---

## 7.1. Memory Objects and Allocators

LMCache implements a robust set of memory allocators and layout abstractions to handle multi-dimensional KV data efficiently `[lmcache/v1/memory_management.py:7-131]()`. Memory buffers are wrapped inside `MemoryObj` instances which link to `MemoryObjMetadata` describing logical tensor shapes, data types, physical addresses, size, reference counts, and pin counts `[lmcache/v1/memory_management.py:144-175]`.

The `MemoryFormat` enumeration defines standardized tensor layouts (such as `KV_2LTD`, `KV_T2D`, `KV_MLA_FMT`, `EC_TD`, and `HS_TD`) to ensure correct interpretation of multi-dimensional KV tensors during serialization and hardware transfers `[lmcache/v1/memory_management.py:75-131]()`. Allocators such as `PagedTensorMemoryAllocator`, `MixedMemoryAllocator`, and `CuFileMemoryAllocator` manage memory fragmentation using an underlying `AddressManager` `[lmcache/v1/memory_management.py:7-12]()`.

For detailed technical documentation on allocator implementations, lazy allocation strategies, metadata structures, and eviction policies, see the child page: [Memory Objects and Allocators](#7.1).

Diagram: "MemoryManagementCodeArchitecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        MA["Memory Allocators"] --> MO["Memory Objects & Metadata"]
        MO --> MF["Memory Formats"]
    end

    subgraph "Code Entity Space"
        MAI["MemoryAllocatorInterface lmcache/v1/memory_management.py"]
        AM["AddressManager lmcache/v1/memory_management.py"]
        MOM["MemoryObjMetadata lmcache/v1/memory_management.py"]
        MOBJ["MemoryObj lmcache/v1/memory_management.py"]
        MFORMAT["MemoryFormat lmcache/v1/memory_management.py"]
    end

    MAI --> AM
    MOBJ --> MOM
    MOM --> MFORMAT
```

Sources: `[lmcache/v1/memory_management.py:7-209]()`

---

## 7.2. Memory Orchestrator Service

The memory orchestrator service (`lmcache/v1/memory_orchestrator`) provides cross-process coordination for memory allocation, capacity tracking, and state synchronization across multiple serving instances and worker processes. 

Key components of the orchestrator service include:
- **Server and Client Modules:** Facilitates remote memory allocation requests and inventory synchronization.
- **State Tracking:** Maintains global views of memory residency and segment allocation across tier boundaries.
- **Codecs and Protobuf Service:** Implements gRPC-based service definitions and efficient serialization codecs for cross-process communication.

For complete architectural details, service APIs, and integration patterns, see the child page: [Memory Orchestrator Service](#7.2).

Diagram: "MemoryOrchestratorArchitecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Client["Orchestrator Client"] -->|"gRPC / Protobuf"| Server["Orchestrator Server"]
        Server --> State["State Tracking & Codecs"]
    end

    subgraph "Code Entity Space"
        OSClient["MemoryOrchestratorClient lmcache/v1/memory_orchestrator"]
        OSServer["MemoryOrchestratorService lmcache/v1/memory_orchestrator"]
        OSState["StateTracker lmcache/v1/memory_orchestrator"]
    end

    OSClient --> OSServer
    OSServer --> OSState
```

Sources: `[lmcache/v1/distributed/storage_manager.py:131-182]()`

---

## Child Pages

For more technical detail and implementation specifics, please refer to the following linked sub-pages:

*   **[Memory Objects and Allocators](#7.1)** — Detailed documentation of allocator implementations (`PagedTensorMemoryAllocator`, `MixedMemoryAllocator`, `CuFileMemoryAllocator`, `DevDaxMemoryAllocator`, etc.), `MemoryObj`, `MemoryObjMetadata`, `MemoryFormat`, reference counting, and eviction policies.
*   **[Memory Orchestrator Service](#7.2)** — Comprehensive guide to `lmcache/v1/memory_orchestrator`, covering client/server components, state tracking, codecs, and the underlying protobuf service definitions.

---

