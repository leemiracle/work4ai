<!-- source: DeepWiki mcp.deepwiki.com · repo modular/modular · extra page Rust KV Components (rust_kv) · fetched 2026-11-19 -->

# Rust KV Components (rust_kv)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [MODULE.bazel](MODULE.bazel)
- [Mojo/include/Mojo/ToolCommon/PassManagerConfigOptions.h](Mojo/include/Mojo/ToolCommon/PassManagerConfigOptions.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/LLVMIRDowngradePass.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/LLVMIRDowngradePass.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/PointerRewriter.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/PointerRewriter.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/SetFunctionAttributes.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/SetFunctionAttributes.h)
- [Mojo/lib/Compiler/ObjectCompiler/MCLinker.cpp](Mojo/lib/Compiler/ObjectCompiler/MCLinker.cpp)
- [Mojo/lib/Compiler/ObjectCompiler/ObjectCompiler.cpp](Mojo/lib/Compiler/ObjectCompiler/ObjectCompiler.cpp)
- [Mojo/lib/ToolCommon/PassManagerConfigOptions.cpp](Mojo/lib/ToolCommon/PassManagerConfigOptions.cpp)
- [Mojo/tools/kgen-llvm-opt/kgen-llvm-opt.cpp](Mojo/tools/kgen-llvm-opt/kgen-llvm-opt.cpp)
- [bazel/common.MODULE.bazel](bazel/common.MODULE.bazel)
- [bazel/internal/BUILD.bazel](bazel/internal/BUILD.bazel)
- [bazel/public-patches/jemalloc-no-debug.patch](bazel/public-patches/jemalloc-no-debug.patch)
- [bazel/public-patches/jemalloc-no-private-namespace.patch](bazel/public-patches/jemalloc-no-private-namespace.patch)
- [bazel/public-patches/llvm-hexagon-qfp-pair-refill.patch](bazel/public-patches/llvm-hexagon-qfp-pair-refill.patch)
- [bazel/public-patches/llvm.MODULE.bazel](bazel/public-patches/llvm.MODULE.bazel)
- [max/docs/site/serve/metrics.mdx](max/docs/site/serve/metrics.mdx)
- [max/python/max/nn/kv_cache/metrics.py](max/python/max/nn/kv_cache/metrics.py)
- [max/python/max/pipelines/kv_cache/connectors/dkv/connector.py](max/python/max/pipelines/kv_cache/connectors/dkv/connector.py)
- [max/python/max/pipelines/kv_cache/connectors/null_connector.py](max/python/max/pipelines/kv_cache/connectors/null_connector.py)
- [max/python/max/pipelines/kv_cache/kv_connector.py](max/python/max/pipelines/kv_cache/kv_connector.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/kv_group_coordinator.py](max/python/max/pipelines/kv_cache/paged_kv_cache/kv_group_coordinator.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/recurrent_coordinator.py](max/python/max/pipelines/kv_cache/paged_kv_cache/recurrent_coordinator.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/scratch_coordinator.py](max/python/max/pipelines/kv_cache/paged_kv_cache/scratch_coordinator.py)
- [max/python/max/pipelines/kv_cache/registry.py](max/python/max/pipelines/kv_cache/registry.py)
- [max/python/max/serve/pipelines/BUILD.bazel](max/python/max/serve/pipelines/BUILD.bazel)
- [max/python/max/serve/scheduler/BUILD.bazel](max/python/max/serve/scheduler/BUILD.bazel)
- [max/python/max/serve/scheduler/dp_padding.py](max/python/max/serve/scheduler/dp_padding.py)
- [max/python/max/serve/scheduler/text_generation_scheduler.py](max/python/max/serve/scheduler/text_generation_scheduler.py)
- [max/python/max/serve/scheduler/utils.py](max/python/max/serve/scheduler/utils.py)
- [max/python/max/serve/telemetry/common.py](max/python/max/serve/telemetry/common.py)
- [max/python/max/serve/telemetry/metrics.py](max/python/max/serve/telemetry/metrics.py)
- [max/tests/integration/architectures/qwen3vl/tests/test_text_attention.py](max/tests/integration/architectures/qwen3vl/tests/test_text_attention.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_block_manager.py](max/tests/integration/kv_cache/jenga/test_jenga_block_manager.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_cache_manager.py](max/tests/integration/kv_cache/jenga/test_jenga_cache_manager.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_connector.py](max/tests/integration/kv_cache/jenga/test_jenga_connector.py)
- [max/tests/integration/kv_cache/jenga/test_kv_group_coordinator.py](max/tests/integration/kv_cache/jenga/test_kv_group_coordinator.py)
- [max/tests/integration/kv_cache/jenga/test_scratch_leaf.py](max/tests/integration/kv_cache/jenga/test_scratch_leaf.py)
- [max/tests/integration/kv_cache/jenga/test_state_checkpoints.py](max/tests/integration/kv_cache/jenga/test_state_checkpoints.py)
- [max/tests/integration/kv_cache/test_kv_cache_distributed_gpu.py](max/tests/integration/kv_cache/test_kv_cache_distributed_gpu.py)
- [max/tests/integration/kv_cache/test_kv_cache_manager_distributed_gpu.py](max/tests/integration/kv_cache/test_kv_cache_manager_distributed_gpu.py)
- [max/tests/integration/kv_cache/test_prefix_caching.py](max/tests/integration/kv_cache/test_prefix_caching.py)
- [max/tests/integration/nn/kv_cache/test_kv_cache_gpu.py](max/tests/integration/nn/kv_cache/test_kv_cache_gpu.py)
- [max/tests/integration/nn/kv_cache/test_kv_cache_manager.py](max/tests/integration/nn/kv_cache/test_kv_cache_manager.py)
- [max/tests/integration/nn/kv_cache/test_prefix_cache_hit_counts.py](max/tests/integration/nn/kv_cache/test_prefix_cache_hit_counts.py)
- [max/tests/integration/pipelines/text_generation_pipeline/test_dp_padding.py](max/tests/integration/pipelines/text_generation_pipeline/test_dp_padding.py)
- [max/tests/tests/kv_cache/test_kv_manager_capacity.py](max/tests/tests/kv_cache/test_kv_manager_capacity.py)
- [max/tests/tests/kv_cache/test_registry.py](max/tests/tests/kv_cache/test_registry.py)
- [max/tests/tests/serve/scheduler/test_kv_connector_take_metrics.py](max/tests/tests/serve/scheduler/test_kv_connector_take_metrics.py)
- [max/tests/tests/serve/scheduler/test_scheduler.py](max/tests/tests/serve/scheduler/test_scheduler.py)
- [max/tests/tests/serve/scheduler/test_scheduler_metrics.py](max/tests/tests/serve/scheduler/test_scheduler_metrics.py)
- [max/tests/tests/serve/test_metrics.py](max/tests/tests/serve/test_metrics.py)
- [max/tests/tests/serve/test_metrics_exported_names.py](max/tests/tests/serve/test_metrics_exported_names.py)
- [rust_kv/Cargo.lock](rust_kv/Cargo.lock)
- [rust_kv/kv-tier-connector/BUILD.bazel](rust_kv/kv-tier-connector/BUILD.bazel)
- [rust_kv/kv-tier-connector/Cargo.toml](rust_kv/kv-tier-connector/Cargo.toml)
- [rust_kv/kv-tier-connector/src/connector.rs](rust_kv/kv-tier-connector/src/connector.rs)
- [rust_kv/kv-tier-connector/src/disk_tier.rs](rust_kv/kv-tier-connector/src/disk_tier.rs)

</details>



## Purpose and Scope

`rust_kv` is the Rust workspace used by MAX’s native tiered KV connector. Its connector coordinates a host block pool, a disk tier, and background transfer lanes; Python configures and invokes it through the `kv_tier_connector` extension. The scheduler receives transfer handles and waits for completion before allowing a request to read transferred KV data. [rust_kv/kv-tier-connector/src/connector.rs:13-24](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:14-38]()

This page covers the Rust connector behavior visible in the supplied source, its Python-facing configuration and shim, and the Cargo-to-Bazel dependency setup. The provided source does not include the implementations of `kv-core` hashing or block-pool internals, the PyO3 module definition, or `max-profiler`’s FFI implementation; those details are therefore not inferred here. [rust_kv/kv-tier-connector/src/connector.rs:31-40](), [MODULE.bazel:10-24]()

**System-to-code map: Python tiering and native connector**

```mermaid
flowchart LR
    Config["KVConnectorConfig"]
    Shim["tier_connector.py"]
    Import["import kv_tier_connector"]
    Native["TierConnector"]
    Pool["JengaBlockPool"]
    Disk["DiskTier"]
    Lanes["TransferLane"]
    Result["TransferResult"]
    Config --> Shim
    Shim --> Import
    Import --> Native
    Native --> Pool
    Native --> Disk
    Native --> Lanes
    Native --> Result
```

Sources: [max/python/max/pipelines/kv_cache/config.py:128-159](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:146-167](), [rust_kv/kv-tier-connector/src/connector.rs:31-55]()

---

## Cargo Workspace Layout and Bazel Integration

The repository’s Bazel module resolves Rust dependencies for `rust_kv` from the workspace’s own `Cargo.toml` and `Cargo.lock` using `rules_rs`’s `crate.from_cargo` extension. The configured platform triples are Apple Silicon macOS, Linux AArch64, and Linux x86-64. [MODULE.bazel:10-24]()

The module registers a PyO3 toolchain alongside the Mojo and C++ toolchains. This establishes PyO3 as part of the repository’s toolchain setup, but the supplied material does not show the Rust crate targets or the exact Bazel rules that build the extension. [MODULE.bazel:44-49]()

| Build concern | Repository evidence |
|---|---|
| Rust dependency resolution | `crate.from_cargo` uses `//rust_kv:Cargo.toml` and `//rust_kv:Cargo.lock`. [MODULE.bazel:10-17]() |
| Platform dependency resolution | `platform_triples` lists `aarch64-apple-darwin`, `aarch64-unknown-linux-gnu`, and `x86_64-unknown-linux-gnu`. [MODULE.bazel:18-23]() |
| PyO3 toolchain | `//bazel/internal:pyo3_toolchain` is registered with the other toolchains. [MODULE.bazel:44-49]() |
| Bazel invocation | `tools/bazel` rejects direct invocation unless Bazel is run through the repository wrapper. [tools/bazel:5-8]() |

**Build-system relationship: Cargo manifest to Bazel repository**

```mermaid
flowchart LR
    CargoToml["rust_kv/Cargo.toml"]
    CargoLock["rust_kv/Cargo.lock"]
    CrateExtension["rules_rs crate.from_cargo"]
    CratesRepo["@crates"]
    PyO3["//bazel/internal:pyo3_toolchain"]
    Bazel["Bazel targets"]
    CargoToml --> CrateExtension
    CargoLock --> CrateExtension
    CrateExtension --> CratesRepo
    PyO3 --> Bazel
    CratesRepo --> Bazel
```

Sources: [MODULE.bazel:10-24](), [MODULE.bazel:44-49](), [tools/bazel:5-8]()

---

## `kv-core`: Block Pool, Hashing, and Prefix-Hit Geometry

The supplied Rust connector imports `JengaBlockPool` and `PoolOptions` from `kv_core::pool::block_pool`; it uses the pool to look up hashes, allocate host blocks, and free blocks. The provided excerpt does not include the `kv-core` implementation, so its hashing algorithms, pool geometry, and prefix-hit rules cannot be documented precisely from this source set. [rust_kv/kv-tier-connector/src/connector.rs:31-32]()

### Block Pool and Hashing

The connector’s Rust-side identity types include `BlockHash` and `LeafHash`. A `LeafHash` combines a leaf index with a block hash, allowing residency and transfer work to be tracked per cache leaf. The connector asks the host pool for a matching hash and checks `DiskTier` when the host pool has no match. [rust_kv/kv-tier-connector/src/connector.rs:38-40](), [rust_kv/kv-tier-connector/src/connector.rs:80-87](), [rust_kv/kv-tier-connector/src/connector.rs:148-161]()

For an onload, `plan_load` validates that the hash lists and destination block lists match the number of leaves, and that each leaf has enough destination blocks. It then verifies that each requested hash is still present in either the host pool or disk tier; a hash missing from both produces a transfer failure. [rust_kv/kv-tier-connector/src/connector.rs:118-132](), [rust_kv/kv-tier-connector/src/connector.rs:133-163]()

### Prefix-Hit Geometry

The Python tier connector describes a division of responsibility: the native connector reports which blocks it holds and loads the blocks it is given, while Python applies prefix-hit rules using `max._kv_core`. The native connector does not determine attention shape, window widths, or null-block semantics. [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:23-29]()

The connector’s transfer result represents device blocks per leaf as nested vectors. This accommodates different transfer depths across leaves—for example, when a leaf is already host-resident or cannot obtain a free host block. [rust_kv/kv-tier-connector/src/connector.rs:42-54]()

Sources: [rust_kv/kv-tier-connector/src/connector.rs:31-40](), [rust_kv/kv-tier-connector/src/connector.rs:42-54](), [rust_kv/kv-tier-connector/src/connector.rs:80-87](), [rust_kv/kv-tier-connector/src/connector.rs:118-163](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:23-29]()

---

## `kv-tier-connector`: Disk/Host/GPU Tiering and Copy Engine

`kv-tier-connector` is the native implementation behind the `rust_tiered` connector type and the retired `tiered` alias. Its host block pool, disk tier, and copy engine run on native OS threads. Python’s shim states that the extension releases the GIL on the hot path. [rust_kv/kv-tier-connector/src/connector.rs:13-24](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:14-21]()

### Host Staging Allocation Strategies

`KVConnectorConfig` carries the connector type and connector settings. Its `host_staging_alloc` field defaults to `registered`. The documented `registered` strategy maps ordinary host memory and registers it with the GPU; the `driver` strategy allocates staging memory from the GPU driver in chunks. The configuration documentation notes that driver allocation also requires `HSA_USERPTR_FOR_PAGED_MEM=0` on AMD. [max/python/max/pipelines/kv_cache/config.py:128-140](), [max/python/max/pipelines/kv_cache/config.py:172-186]()

The Python shim owns the host staging region and passes its chunk addresses, device buffer pointers, and compute queues to the native connector. [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:45-47]()

### Copy Engine and Transfer Backends

`load` and `offload` perform host-pool bookkeeping on the scheduler thread, then delegate copies and disk I/O to background lanes. A load returns a `Counter` that the scheduler polls; the request remains cordoned until the transfer completes, preventing a forward pass from reading KV that has not arrived. [rust_kv/kv-tier-connector/src/connector.rs:17-24]()

A `TransferResult` includes the per-leaf device blocks that the manager pins, a completion counter, and an `already_held` count for blocks that were already in the host tier. The scheduler-side caller can distinguish already-resident blocks from blocks dropped because the pool had no room. [rust_kv/kv-tier-connector/src/connector.rs:42-55]()

The Python shim documents a copy-lane design with separate H2D and D2H auxiliary streams per device. Each lane synchronizes its copy before proceeding to the next block; the H2D lane count is configurable through `num_h2d_onload_lanes`, defaulting to one. [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:39-43]()

**Transfer path: planning, asynchronous work, and completion**

```mermaid
sequenceDiagram
    participant Scheduler as "Scheduler thread"
    participant Connector as "kv_tier_connector"
    participant Pool as "JengaBlockPool"
    participant Disk as "DiskTier"
    participant Lane as "TransferLane"
    participant Device as "Device KV blocks"

    Scheduler->>Connector: "load or offload"
    Connector->>Pool: "lookup / allocate / pin bookkeeping"
    Connector->>Disk: "check disk residency when needed"
    Connector->>Lane: "submit copy or disk work"
    Connector-->>Scheduler: "TransferResult and Counter"
    Scheduler->>Scheduler: "poll Counter; cordon request"
    Lane->>Device: "copy KV blocks"
    Lane-->>Scheduler: "completion event"
    Scheduler->>Pool: "reclaim completed host blocks"
    Scheduler->>Scheduler: "allow request to proceed"
```

Sources: [rust_kv/kv-tier-connector/src/connector.rs:17-24](), [rust_kv/kv-tier-connector/src/connector.rs:31-55](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:30-43]()

---

## PyO3 Bindings and Python Consumers

The Python `tier_connector.py` module is a shim over the native `kv_tier_connector` extension. It lazily imports the extension through `_native_connector_class`; if the module is absent, it raises a `ValueError` indicating that the build does not ship the required extension. [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:146-167]()

The native connector’s `load` and `offload` operations run through PyO3 with the GIL released, according to both the Python shim’s module documentation and the Rust connector’s documentation. The provided files do not show the PyO3 class or method definitions themselves. [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:14-21](), [rust_kv/kv-tier-connector/src/connector.rs:17-20]()

### Connector Configuration

`KVConnectorConfig` is a frozen Pydantic configuration model with `extra="allow"`. Its `type` defaults to `KVConnectorType.null`; the model also defines host offload capacity and staging allocation settings. The `type` validator handles the removed `"mojo_tiered"` value specially before Pydantic’s enum validation. [max/python/max/pipelines/kv_cache/config.py:128-159](), [max/python/max/pipelines/kv_cache/config.py:161-186]()

### Native Extension Loading

The shim imports `kv_tier_connector` dynamically and only when its native connector class is requested. This allows importing the Python shim without immediately loading the optional extension. [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:146-167]()

Sources: [max/python/max/pipelines/kv_cache/config.py:128-186](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:14-21](), [max/python/max/pipelines/kv_cache/connectors/tier_connector.py:146-167](), [rust_kv/kv-tier-connector/src/connector.rs:17-20]()

---

## `max-profiler` FFI Shim

The supplied file list identifies `rust_kv/max-profiler/BUILD.bazel`, but its contents and the Rust profiler implementation are not included. The available source therefore does not establish the FFI surface, profiling functions, or how profiler events are connected to Python. [rust_kv/kv-tier-connector/src/connector.rs:1-12]()

Sources: [rust_kv/kv-tier-connector/src/connector.rs:1-12]()

---

