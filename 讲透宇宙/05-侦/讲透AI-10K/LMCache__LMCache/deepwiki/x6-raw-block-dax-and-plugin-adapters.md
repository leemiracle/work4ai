<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · extra page Raw Block, DAX and Plugin Adapters · fetched 2026-11-19 -->

# Raw Block, DAX and Plugin Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/multimodal_cache_keying.md](docs/design/integration/vllm/multimodal_cache_keying.md)
- [lmcache/utils.py](lmcache/utils.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/__init__.py](lmcache/v1/distributed/l2_adapters/raw_block/__init__.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/core.py](lmcache/v1/distributed/l2_adapters/raw_block/core.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py](lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py)
- [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py](lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py)
- [lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py](lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/v1/distributed/raw_block/test_core.py](tests/v1/distributed/raw_block/test_core.py)
- [tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py](tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py)

</details>



## Purpose and Scope

This page provides full technical documentation for LMCache's specialized L2 storage adapters and extension mechanisms:
- The **Rust Raw Block Engine** (`RawBlockCore`) and its MP L2 adapter (`RawBlockL2Adapter`), which offer high-performance asynchronous block device I/O via `io_uring`, NVMe passthrough commands (`use_uring_cmd`), and Flexible Data Placement (FDP) [lmcache/v1/distributed/l2_adapters/raw_block/core.py:123-131]().
- The **Device-DAX Adapter** (`DaxL2Adapter`), which maps Persistent Memory (PMEM) and CXL devices via `mmap(MAP_SHARED)` for ultra-low latency L2 caching, utilizing geometry inspection utilities in [lmcache/utils.py:51-165]().
- **External Plugin Adapters** and dynamic loading mechanisms for customized storage backends [rust/raw_block/README.md:3-18]().
- **Mock and Fault-Injection Adapters** used for testing resiliency and lifecycle management [tests/v1/distributed/test_runtime_adapters.py:30-33]().

Sources: [lmcache/v1/distributed/l2_adapters/raw_block/core.py:123-131](), [lmcache/utils.py:51-165]()

---

## Rust Raw Block Engine and L2 Adapter

The Rust raw block backend stores KV objects in fixed-size slots on raw NVMe block devices or pre-sized regular files using the `lmcache-rust-raw-block-io` wheel [rust/raw_block/src/lib.rs:5-17]().

### Core Components

- **`RawBlockCore`**: Implemented in Python under `lmcache/v1/distributed/l2_adapters/raw_block/core.py`, this class owns device open/close state, slot allocation, key indexing, lock reference counts, and metadata checkpointing/recovery [lmcache/v1/distributed/l2_adapters/raw_block/core.py:123-131]().
- **`RawBlockL2Adapter`**: Adapts `RawBlockCore` to the asynchronous non-blocking `L2AdapterInterface` contract with separate eventfds (`store_efd`, `lookup_efd`, `load_efd`) [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py:3-8](). It manages Flexible Data Placement (FDP) configurations, validation, and policies such as `cache_salt_prefix` and `cache_salt_rank` [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py:90-188]().
- **`RawBlockKeySpec` & Key Codec**: Handles reversible encoding of `ObjectKey` structures into stable strings and computes deterministic 64-bit slot identities using `object_key_slot_identity` in `lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py` [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py:17-82]().

### I/O Engines and Features

- **Engines**: Supports `"posix"` (synchronous `pread`/`pwrite`) and `"io_uring"` (asynchronous submission and completion loop driven by a background worker thread) [lmcache/v1/distributed/l2_adapters/raw_block/core.py:94-96]().
- **`use_uring_cmd`**: Enables NVMe passthrough via the `io_uring` command interface on character device nodes [tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py:114-125]().
- **Flexible Data Placement (FDP)**: Maps `cache_salt` prefixes to NVMe reclaim unit handles to control write amplification and isolate distinct workloads via `_normalize_fdp_data_placement_policy` [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py:152-168]().

### Natural Language to Code Entity Space: Raw Block I/O Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Store / Lookup / Prefetch Request"] --> B["RawBlockL2Adapter"]
        C["Rust Extension (lmcache_rust_raw_block_io)"] --> D["Raw Block Device or Character Node"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B --> E["RawBlockCore"]
        E --> F["RawBlockIO"]
        F --> G["IoUringBlockIO or PosixBlockIO"]
    end

    A --> B
    C --> F
```

Sources: [lmcache/v1/distributed/l2_adapters/raw_block/core.py:123-131](), [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py:3-188](), [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py:17-82]()

---

## Device-DAX L2 Adapter

The Device-DAX (DAX) L2 adapter provides low-overhead LMCache storage on `/dev/dax` character devices backed by Persistent Memory (PMEM) or CXL memory [lmcache/utils.py:51-165]().

### Technical Implementation

- **Geometry Inspection**: `get_dax_device_geometry` queries character device sysfs nodes under `DAX_SYSFS_CHAR_ROOT` to determine device capacity and alignment [lmcache/utils.py:78-135]().
- **Range Validation**: `check_dax_range` validates that mapping boundaries do not exceed device capacity and respect hardware alignment constraints prior to `mmap` [lmcache/utils.py:137-165]().
- **Memory Mapping**: Opens DAX nodes and maps storage directly via `mmap(MAP_SHARED)`, bypassing kernel page caches and redundant memory copies [lmcache/utils.py:51-165]().

### Natural Language to Code Entity Space: DAX L2 Operation Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Multiprocess L2 Store / Load Task"] --> B["DaxL2Adapter"]
        C["Persistent Memory / CXL Device Nodes"] --> D["mmap shared memory region"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B --> E["get_dax_device_geometry"]
        E --> F["check_dax_range"]
        F --> G["MemoryObj and DaxAllocator"]
    end

    A --> B
    C --> D
    D --> G
```

Sources: [lmcache/utils.py:51-165]()

---

## External Plugin Adapters and Dynamic Loading

External plugins and storage backends can be loaded dynamically at runtime without requiring static compilation into the core LMCache codebase [rust/raw_block/README.md:3-18]().

### Dynamic Loading Mechanism

- **Configuration Parsing**: Reads configuration entries specifying `module_path` and `class_name` under storage plugin definitions [rust/raw_block/README.md:3-18]().
- **Module Import**: Uses Python's dynamic import utilities to load the target module and retrieve implementing classes [rust/raw_block/README.md:3-18]().
- **Instantiation**: Initializes plugin instances by passing runtime configurations, metadata handles, and local memory references [rust/raw_block/README.md:3-18]().

### External Plugin Loading Sequence

```mermaid
sequenceDiagram
    participant Config as "Engine Configuration"
    participant Launcher as "storage_plugin_launcher"
    participant Importer as "importlib"
    participant Plugin as "StoragePluginInterface"

    Config->>Launcher: "plugin definition parameters"
    Launcher->>Config: "Read storage_plugin.<name>.module_path"
    Launcher->>Importer: "import_module(module_path)"
    Importer-->>Launcher: "module reference"
    Launcher->>Launcher: "plugin_cls = getattr(module, class_name)"
    Launcher->>Plugin: "plugin_cls(config, metadata, ...)"
    Plugin-->>Launcher: "initialized plugin instance"
```

Sources: [rust/raw_block/README.md:3-18]()

---

## Mock, Fault-Inject and Testing Adapters

LMCache includes specialized test and utility adapters to facilitate unit testing, failure recovery verification, and graceful shutdown handling [tests/v1/distributed/test_runtime_adapters.py:30-33]().

- **`MockL2Adapter`**: Implements `L2AdapterInterface` with configurable latency, in-memory backing stores, and simulated bandwidth limits [tests/v1/distributed/test_runtime_adapters.py:30-33](). Used extensively in runtime tests to validate dynamic adapter addition and draining [tests/v1/distributed/test_runtime_adapters.py:159-190]().
- **Fault-Injection Adapter**: Wraps underlying L2 adapters to inject artificial read/write errors, timeouts, or dropped completions for robustness testing [tests/v1/distributed/test_devdax_l1_allocator.py:52-54]().

Sources: [tests/v1/distributed/test_runtime_adapters.py:30-33](), [tests/v1/distributed/test_devdax_l1_allocator.py:52-54]()

---

