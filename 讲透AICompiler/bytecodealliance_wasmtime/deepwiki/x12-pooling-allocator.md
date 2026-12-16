<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page Pooling Allocator · fetched 2026-11-17 -->

# Pooling Allocator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/android-ndk/action.yml](.github/actions/android-ndk/action.yml)
- [.github/actions/install-ninja/action.yml](.github/actions/install-ninja/action.yml)
- [ci/build-release-artifacts.sh](ci/build-release-artifacts.sh)
- [ci/docker/aarch64-linux/Dockerfile](ci/docker/aarch64-linux/Dockerfile)
- [ci/docker/armv7-linux/Dockerfile](ci/docker/armv7-linux/Dockerfile)
- [ci/docker/i686-linux/Dockerfile](ci/docker/i686-linux/Dockerfile)
- [ci/docker/riscv64gc-linux/Dockerfile](ci/docker/riscv64gc-linux/Dockerfile)
- [ci/docker/s390x-linux/Dockerfile](ci/docker/s390x-linux/Dockerfile)
- [ci/docker/x86_64-linux/Dockerfile](ci/docker/x86_64-linux/Dockerfile)
- [ci/docker/x86_64-musl/Dockerfile](ci/docker/x86_64-musl/Dockerfile)
- [crates/core/examples/mpk-available.rs](crates/core/examples/mpk-available.rs)
- [crates/core/src/mpk.rs](crates/core/src/mpk.rs)
- [crates/wasmtime/src/runtime/vm/cow.rs](crates/wasmtime/src/runtime/vm/cow.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/generic_stack_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/generic_stack_pool.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/index_allocator.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/index_allocator.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs)
- [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs](crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs)
- [crates/wasmtime/src/runtime/vm/memory.rs](crates/wasmtime/src/runtime/vm/memory.rs)
- [crates/wasmtime/src/runtime/vm/memory/shared_memory.rs](crates/wasmtime/src/runtime/vm/memory/shared_memory.rs)
- [crates/wasmtime/src/runtime/vm/memory/shared_memory_disabled.rs](crates/wasmtime/src/runtime/vm/memory/shared_memory_disabled.rs)
- [crates/wasmtime/src/runtime/vm/mpk/enabled.rs](crates/wasmtime/src/runtime/vm/mpk/enabled.rs)
- [crates/wasmtime/src/runtime/vm/mpk/pkru.rs](crates/wasmtime/src/runtime/vm/mpk/pkru.rs)
- [crates/wasmtime/src/runtime/vm/sys/custom/vm.rs](crates/wasmtime/src/runtime/vm/sys/custom/vm.rs)
- [crates/wasmtime/src/runtime/vm/sys/miri/vm.rs](crates/wasmtime/src/runtime/vm/sys/miri/vm.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/vm.rs](crates/wasmtime/src/runtime/vm/sys/unix/vm.rs)
- [crates/wasmtime/src/runtime/vm/sys/windows/vm.rs](crates/wasmtime/src/runtime/vm/sys/windows/vm.rs)
- [docs/examples-minimal.md](docs/examples-minimal.md)
- [tests/misc_testsuite/big-memory-behavior.wast](tests/misc_testsuite/big-memory-behavior.wast)
- [tests/misc_testsuite/custom-page-sizes/max-size-invalid-shared-memory.wast](tests/misc_testsuite/custom-page-sizes/max-size-invalid-shared-memory.wast)
- [tests/misc_testsuite/custom-page-sizes/max-size-invalid.wast](tests/misc_testsuite/custom-page-sizes/max-size-invalid.wast)
- [tests/misc_testsuite/memory-combos.wast](tests/misc_testsuite/memory-combos.wast)

</details>



## Purpose and Scope

The Pooling Allocator is a memory allocation strategy in Wasmtime designed for multi-tenant and serverless environments where predictable resource usage, strict limits, and fast instantiation are required. Unlike the on-demand allocator which dynamically allocates resources per instance, the pooling allocator pre-allocates fixed-size pools for memories, tables, stacks, and instances at engine initialization time.

This page covers the pooling allocator's design, implementation details, and hardware-based protection mechanisms.

## Architecture Overview

The pooling allocator implementation is centered around the `PoolingInstanceAllocator` struct and its specialized sub-pools. It implements the `InstanceAllocator` trait, providing the logic for allocating linear memory, tables, and instance metadata (`VMContext`).

```mermaid
graph TB
    subgraph "PoolingInstanceAllocator [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs]"
        Config["PoolingAllocationConfig"]
        
        subgraph "MemoryPool [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs]"
            MemSlot1["Memory Slot 1<br/>max_memory_size bytes"]
            MemSlot2["Memory Slot 2<br/>max_memory_size bytes"]
            MemSlotN["Memory Slot N"]
        end
        
        subgraph "TablePool [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs]"
            TableSlot1["Table Slot 1<br/>table_elements entries"]
            TableSlot2["Table Slot 2"]
            TableSlotN["Table Slot N"]
        end
        
        subgraph "StackPool [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs / generic_stack_pool.rs]"
            Stack1["Fiber Stack 1"]
            Stack2["Fiber Stack 2"]
            StackN["Fiber Stack N"]
        end

        subgraph "GcHeapPool [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs]"
            GcHeap1["GC Heap 1"]
            GcHeap2["GC Heap 2"]
            GcHeapN["GC Heap N"]
        end
        
        subgraph "Instance Pool"
            Inst1["Instance Slot 1 (VMContext)"]
            Inst2["Instance Slot 2"]
            InstN["Instance Slot N"]
        end
    end
    
    Config -->|"limits"| MemSlot1
    Config -->|"limits"| TableSlot1
    Config -->|"limits"| Stack1
    Config -->|"limits"| GcHeap1
    
    Inst1 -.->|"points to"| MemSlot1
    Inst1 -.->|"points to"| TableSlot1
    Inst1 -.->|"points to"| GcHeap1
```

**Key Characteristics:**
- **Pre-allocation**: All virtual memory regions for the pools are reserved when the `Engine` is created.
- **Fixed Limits**: Each pool has a fixed maximum size and count defined in `InstanceLimits` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:195-205]().
- **Fast Instantiation**: Reuses pre-allocated slots, minimizing syscalls during the critical path of `Instance::new` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:370-370]().
- **Zeroing**: Guarantees that resources are cleaned (zeroed) before reuse to prevent cross-instance data leakage [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:1-100]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:1-19](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:195-205](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:370-370](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:1-100]()

## Memory Pool Management

The `MemoryPool` manages a large contiguous mapping of virtual memory, subdivided into fixed-size "slots".

### Memory Slot Structure
Each memory slot is sized according to `max_memory_size`. When a module is instantiated, Wasmtime claims a `MemoryAllocationIndex` [crates/wasmtime/src/runtime/vm/instance/allocator.rs:50-50]() and associates it with a `Memory` object [crates/wasmtime/src/runtime/vm/memory.rs:111-113]().

**Memory Layout and Guard Pages:**
- **Guard Pages**: The allocator respects `memory_guard_size` and `guard_before_linear_memory` settings to catch out-of-bounds accesses via segmentation faults.
- **Linear Memory**: The actual Wasm linear memory resides in the center of the slot.
- **Zeroing**: When a slot is returned to the pool, it is zeroed. On Linux, this is often done via `MADV_DONTNEED` to decommit physical pages efficiently [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:1-100]().
- **Copy-on-Write (CoW)**: The `MemoryPool` supports CoW initialization using `MemoryImageSlot` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:118-120](). This allows multiple instances to share the same initial memory pages, reducing memory footprint. When a page is written to, a private copy is made. The `MemoryImage` [crates/wasmtime/src/runtime/vm/cow.rs:33-72]() represents the backing source for these CoW pages.

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:1-100](), [crates/wasmtime/src/runtime/vm/memory.rs:1-100](), [crates/wasmtime/src/runtime/vm/cow.rs:33-72]()

## Table Pool Management

The `TablePool` manages slots for WebAssembly tables. Each slot is pre-sized to accommodate `table_elements`.

- **Allocation**: Tables are assigned a `TableAllocationIndex` [crates/wasmtime/src/runtime/vm/instance/allocator.rs:50-50]().
- **Element Storage**: Slots store `TableElementType`, which are typically function references (`VMFuncRef`) or GC references [crates/wasmtime/src/runtime/vm/table.rs:122-122]().
- **Cleanup**: Like memories, tables are cleared (elements set to null) before being returned to the pool to prevent reference leaks. This involves committing pages and then resetting them with `reset_with_pagemap` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs:154-155]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs:1-30](), [crates/wasmtime/src/runtime/vm/table.rs:1-50](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs:154-155]()

## Stack Pool for Async Execution

For asynchronous execution, Wasmtime uses a fiber-based approach where each async call requires its own stack. The pooling allocator provides a `StackPool` to manage these.

- **Fiber Integration**: Stacks are used by the `wasmtime_fiber::FiberStack` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:96-96]() to perform native stack switching.
- **Platform Specifics**: Implementation varies between `unix_stack_pool` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:1-20]() for Unix-like systems and `generic_stack_pool` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/generic_stack_pool.rs:1-20]() for other platforms (e.g., Windows, MIRI, fuzzing). The Unix implementation uses `mprotect` to set up guard pages [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:67-71]().
- **Concurrency**: The number of concurrent `instantiate_async` calls is strictly limited by `total_stacks` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:37-39]().
- **Zeroing**: Stacks are zeroed before reuse if `async_stack_zeroing` is enabled, with a configurable `async_stack_keep_resident` amount to avoid excessive page faults [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:131-132]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:105-109](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:1-20](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/generic_stack_pool.rs:1-20](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:67-71](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/unix_stack_pool.rs:131-132]()

## GC Heap Pool Management

When the `gc` feature is enabled, the pooling allocator also manages a pool of GC heaps.

- **Lazy Allocation**: Individual GC heaps are lazily allocated when first requested [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:86-87]().
- **Shared Memory Pool**: GC heaps share the same underlying memory pool as linear memories, meaning their tunables (`memory_reservation`, `memory_guard_size`, etc.) must be consistent [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:65-80]().
- **`HeapSlot`**: The `GcHeapPool` uses `HeapSlot` to track the state of each GC heap (free or in use) [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:10-18]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:1-170](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:86-87](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:65-80](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/gc_heap_pool.rs:10-18]()

## Memory Protection Keys (MPK)

On supported x86_64 hardware, Wasmtime can use Protection Keys for Userspace (MPK) to provide isolation between instances sharing the same address space.

### MPK Design
MPK allows the kernel to assign a 4-bit "Protection Key" (PKEY) to pages in the page table. The `PKRU` register in the CPU then controls read/write access for each PKEY.

```mermaid
graph TD
    subgraph "CPU (x86_64)"
        PKRU["PKRU Register<br/>(Access rights per PKEY)"]
    end
    
    subgraph "Wasmtime Process Address Space"
        direction LR
        MemoryPool["MemoryPool<br/>(Mmap region)"]
        MemoryPool -- "Stripe 0 (PKEY 1)" --> MemSlotA["Memory Slot A"]
        MemoryPool -- "Stripe 1 (PKEY 2)" --> MemSlotB["Memory Slot B"]
        MemoryPool -- "Stripe N (PKEY N)" --> MemSlotC["Memory Slot C"]
    end
    
    PKRU -- "Controls access for PKEY 1" --> MemSlotA
    PKRU -- "Controls access for PKEY 2" --> MemSlotB
    PKRU -- "Controls access for PKEY N" --> MemSlotC
```

- **Efficiency**: Changing access rights is a userspace instruction (`WRPKRU`), which is significantly faster than changing page tables or switching address spaces.
- **Integration**: The pooling allocator manages the assignment of PKEYs to memory slots via the `ProtectionKey` type [crates/wasmtime/src/runtime/vm/mpk/enabled.rs:10-10](). The `MemoryPool` uses `Stripe`s, each associated with a `ProtectionKey`, to organize memory slots [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:85-87](). This "ColorGuard" approach allows for more efficient guard regions [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:33-51]().
- **Constraint**: Hardware typically only supports 16 keys (15 usable for Wasmtime), limiting the number of protection domains that can be active simultaneously without a context switch.

Sources: [crates/wasmtime/src/runtime/vm/mpk/enabled.rs:1-100](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:58-58](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:85-87](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:33-51]()

## Implementation Detail: Decommit Queue

The `DecommitQueue` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs:43-43]() is used to batch decommit operations for memory regions. Instead of immediately decommitting memory, tables, or stacks when they are freed, these operations are queued up.

- **Batching**: Multiple decommit requests are collected and then flushed together, potentially reducing syscall overhead, especially on Linux with `process_madvise` [crates/wasmtime/src/runtime/vm/sys/unix/vm.rs:54-58]().
- **Sharding**: The `DecommitQueue` itself is sharded across multiple threads to avoid contention on a single global mutex [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:206-209](). Each thread appends to its own shard and flushes it when full or explicitly requested.
- **`iovec`**: Raw memory regions are represented as `iovec` structures for efficient system calls [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs:20-20]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs:1-10](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs:43-43](), [crates/wasmtime/src/runtime/vm/sys/unix/vm.rs:54-58](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:206-209](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/decommit_queue.rs:20-20]()

## Implementation Detail: Instance Allocation Request

The `InstanceAllocationRequest` is the primary data structure used to communicate requirements to the allocator.

| Field | Description |
|-------|-------------|
| `id` | The `InstanceId` within the `Store` [crates/wasmtime/src/runtime/vm/instance/allocator.rs:45-45](). |
| `runtime_info` | Metadata about the compiled module, JIT code, and initialization images [crates/wasmtime/src/runtime/vm/instance/allocator.rs:52-52](). |
| `imports` | The resolved imports (functions, memories, tables) for the instance [crates/wasmtime/src/runtime/vm/instance/allocator.rs:55-55](). |
| `store` | Pointer to the `StoreOpaque` owning the instance [crates/wasmtime/src/runtime/vm/instance/allocator.rs:58-58](). |
| `limiter` | An optional `StoreResourceLimiter` to enforce additional resource constraints [crates/wasmtime/src/runtime/vm/instance/allocator.rs:61-61]().

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator.rs:42-62]()

## Concurrency and Resource Limits

The pooling allocator enforces limits at multiple stages:

1.  **Module Validation**: During `validate_module`, the allocator checks if the module's requirements (e.g., number of memories, table size) fit within the pool's per-instance limits [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:200-200](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs:62-62]().
2.  **Instantiation**: During `allocate`, it checks if a slot is available. If all slots are occupied, it returns a `PoolConcurrencyLimitError` [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:162-166]().
3.  **Growth**: Memory and table growth are capped by the pre-allocated slot size, regardless of any `ResourceLimiter` settings.

Sources: [crates/wasmtime/src/runtime/vm/instance/allocator/pooling.rs:162-166](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/memory_pool.rs:200-200](), [crates/wasmtime/src/runtime/vm/instance/allocator/pooling/table_pool.rs:62-62]()

---

