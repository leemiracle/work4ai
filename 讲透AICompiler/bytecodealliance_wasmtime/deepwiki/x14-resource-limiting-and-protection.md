<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page Resource Limiting and Protection · fetched 2026-11-17 -->

# Resource Limiting and Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/wasmtime/src/runtime/vm/memory/malloc.rs](crates/wasmtime/src/runtime/vm/memory/malloc.rs)
- [crates/wasmtime/src/runtime/vm/memory/mmap.rs](crates/wasmtime/src/runtime/vm/memory/mmap.rs)
- [crates/wasmtime/src/runtime/vm/memory/static_.rs](crates/wasmtime/src/runtime/vm/memory/static_.rs)
- [crates/wasmtime/src/runtime/vm/mmap.rs](crates/wasmtime/src/runtime/vm/mmap.rs)
- [crates/wasmtime/src/runtime/vm/mmap_vec.rs](crates/wasmtime/src/runtime/vm/mmap_vec.rs)
- [crates/wasmtime/src/runtime/vm/sys/custom/mmap.rs](crates/wasmtime/src/runtime/vm/sys/custom/mmap.rs)
- [crates/wasmtime/src/runtime/vm/sys/miri/mmap.rs](crates/wasmtime/src/runtime/vm/sys/miri/mmap.rs)
- [crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs](crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs)
- [crates/wasmtime/src/runtime/vm/sys/windows/mmap.rs](crates/wasmtime/src/runtime/vm/sys/windows/mmap.rs)
- [tests/all/async_functions.rs](tests/all/async_functions.rs)
- [tests/all/component_model.rs](tests/all/component_model.rs)
- [tests/all/component_model/async.rs](tests/all/component_model/async.rs)
- [tests/all/component_model/fixed_length_list.rs](tests/all/component_model/fixed_length_list.rs)
- [tests/all/component_model/func.rs](tests/all/component_model/func.rs)
- [tests/all/component_model/import.rs](tests/all/component_model/import.rs)
- [tests/all/component_model/nested.rs](tests/all/component_model/nested.rs)
- [tests/all/component_model/post_return.rs](tests/all/component_model/post_return.rs)
- [tests/all/component_model/strings.rs](tests/all/component_model/strings.rs)
- [tests/all/limits.rs](tests/all/limits.rs)
- [tests/all/main.rs](tests/all/main.rs)
- [tests/all/memory.rs](tests/all/memory.rs)
- [tests/all/pooling_allocator.rs](tests/all/pooling_allocator.rs)
- [tests/misc_testsuite/component-model/async/callback-yield-then-exit.wast](tests/misc_testsuite/component-model/async/callback-yield-then-exit.wast)
- [tests/misc_testsuite/component-model/async/drop-deadlock.wast](tests/misc_testsuite/component-model/async/drop-deadlock.wast)
- [tests/misc_testsuite/component-model/async/reentrance.wast](tests/misc_testsuite/component-model/async/reentrance.wast)
- [tests/misc_testsuite/component-model/async/task-deletion.wast](tests/misc_testsuite/component-model/async/task-deletion.wast)
- [tests/misc_testsuite/component-model/async/task-return-traps.wast](tests/misc_testsuite/component-model/async/task-return-traps.wast)
- [tests/misc_testsuite/component-model/strings.wast](tests/misc_testsuite/component-model/strings.wast)
- [tests/rlimited-memory.rs](tests/rlimited-memory.rs)

</details>



## Purpose and Scope

This document describes Wasmtime's mechanisms for limiting resource consumption and protecting against unbounded execution or memory usage in WebAssembly instances. These systems enable embedders to enforce constraints on untrusted code and prevent denial-of-service scenarios.

For information about memory allocation strategies and pooling, see [2.4.1 Pooling Allocator](). For general memory management concepts, see [2.4 Memory Management]().

## Overview of Protection Mechanisms

Wasmtime provides multiple layers of resource control:

```mermaid
graph TB
    subgraph "Execution Control"
        Fuel["Fuel System<br/>Deterministic metering"]
        Epoch["Epoch Interruption<br/>Async-friendly timeouts"]
    end
    
    subgraph "Memory Limits"
        ResourceLimiter["ResourceLimiter Trait<br/>Custom limit enforcement"]
        StoreLimits["StoreLimits<br/>Built-in implementation"]
        StackLimit["Stack Size Limits<br/>max_wasm_stack"]
    end
    
    subgraph "Hardware Protection"
        Guards["Guard Pages<br/>Bounds checking"]
        MPK["Memory Protection Keys<br/>Hardware isolation"]
    end
    
    Store["Store&lt;T&gt;"]
    
    Store --> Fuel
    Store --> Epoch
    Store --> ResourceLimiter
    Store --> StackLimit
    
    ResourceLimiter --> StoreLimits
    
    StackLimit --> Guards
    ResourceLimiter --> Guards
    ResourceLimiter --> MPK
```

**Sources:** [crates/wasmtime/src/runtime/vm/memory.rs:79-80](), [crates/wasmtime/src/runtime/vm/traphandlers.rs:1-45]()

## The ResourceLimiter Trait

The `ResourceLimiter` trait provides a customizable interface for controlling resource allocation during WebAssembly execution. Embedders implement this trait to enforce application-specific limits.

### Trait Definition

The `ResourceLimiter` trait defines callbacks invoked during memory and table operations:

```mermaid
graph TB
    ResourceLimiter["ResourceLimiter trait"]
    ResourceLimiterAsync["ResourceLimiterAsync trait"]
    
    MemoryGrowing["memory_growing(current, desired, maximum)<br/>Returns Result&lt;bool&gt;<br/>Called before memory.grow"]
    TableGrowing["table_growing(current, desired, maximum)<br/>Returns Result&lt;bool&gt;<br/>Called before table.grow"]
    MemoryGrowFailed["memory_grow_failed(error)<br/>Called when grow fails<br/>after approval"]
    TableGrowFailed["table_grow_failed(error)<br/>Called when grow fails<br/>after approval"]

    MemoryGrowingAsync["memory_growing_async(current, desired, maximum)<br/>Returns Result&lt;bool&gt;<br/>Called before memory.grow_async"]
    TableGrowingAsync["table_growing_async(current, desired, maximum)<br/>Returns Result&lt;bool&gt;<br/>Called before table.grow_async"]
    
    ResourceLimiter --> MemoryGrowing
    ResourceLimiter --> TableGrowing
    ResourceLimiter --> MemoryGrowFailed
    ResourceLimiter --> TableGrowFailed

    ResourceLimiterAsync --> MemoryGrowingAsync
    ResourceLimiterAsync --> TableGrowingAsync
    
    StoreAPI["Store::limiter(&mut self, f)<br/>Sets the ResourceLimiter"]
    StoreAPIAsync["Store::limiter_async(&mut self, f)<br/>Sets the ResourceLimiterAsync"]

    StoreAPI --> ResourceLimiter
    StoreAPIAsync --> ResourceLimiterAsync
```

The trait enables embedders to approve or deny growth requests before allocation and track current usage. The `ResourceLimiterAsync` trait provides an asynchronous version of these callbacks, allowing for non-blocking resource checks.

**Sources:** [tests/all/limits.rs:26-27](), [tests/all/limits.rs:107-124]()

### Usage Pattern

**Sequence diagram: Memory Growth Flow**

```mermaid
sequenceDiagram
    participant Wasm as "Wasm Instance"
    participant Store as "Store&lt;T&gt;"
    participant Limiter as "ResourceLimiter"
    participant Allocator as "Memory Allocator"
    
    Wasm->>Store: memory.grow(delta)
    Store->>Limiter: memory_growing(current, desired, maximum)
    
    alt Limiter Denies
        Limiter-->>Store: Ok(false)
        Store-->>Wasm: Error: failed to grow memory
    else Limiter Approves
        Limiter-->>Store: Ok(true)
        Store->>Allocator: Attempt allocation
        
        alt Allocation Succeeds
            Allocator-->>Store: Success
            Store-->>Wasm: New size
        else Allocation Fails
            Allocator-->>Store: Error
            Store->>Limiter: memory_grow_failed(error)
            Limiter-->>Store: ()
            Store-->>Wasm: Error: failed to grow memory
        end
    end
```

**Sources:** [tests/all/limits.rs:35-46](), [tests/all/limits.rs:88-89]()

## StoreLimits: Built-in Implementation

Wasmtime provides `StoreLimits` and `StoreLimitsBuilder` as a ready-to-use implementation of `ResourceLimiter` for common limiting scenarios.

**Basic usage pattern:**

Test [tests/all/limits.rs:19-26]() shows the standard setup:

```rust
let mut store = Store::new(
    &engine,
    StoreLimitsBuilder::new()
        .memory_size(10 * WASM_PAGE_SIZE)
        .table_elements(5)
        .build(),
);
store.limiter(|s| s as &mut dyn ResourceLimiter);
```

For asynchronous contexts, `ResourceLimiterAsync` can be implemented:

```rust
struct LimitsAsync {
    memory_size: usize,
    table_elements: usize,
}
#[async_trait::async_trait]
impl ResourceLimiterAsync for LimitsAsync {
    async fn memory_growing(
        &mut self,
        _current: usize,
        desired: usize,
        _maximum: Option<usize>,
    ) -> Result<bool> {
        Ok(desired <= self.memory_size)
    }
    async fn table_growing(
        &mut self,
        _current: usize,
        desired: usize,
        _maximum: Option<usize>,
    ) -> Result<bool> {
        Ok(desired <= self.table_elements)
    }
}

let mut store = Store::new(
    &engine,
    LimitsAsync {
        memory_size: 10 * WASM_PAGE_SIZE,
        table_elements: 5,
    },
);
store.limiter_async(|s| s as &mut dyn ResourceLimiterAsync);
```

**Sources:** [tests/all/limits.rs:19-26](), [tests/all/limits.rs:192-198](), [tests/all/limits.rs:101-135]()

## Execution Control: Fuel vs Epochs

### Fuel System

The fuel system provides deterministic execution metering by instrumenting compiled code to consume fuel for each operation.

```mermaid
graph LR
    Config["Config::consume_fuel(true)"]
    Store["Store::set_fuel(N)"]
    Instr["Each Wasm Instruction<br/>Consumes Fuel"]
    Check["Periodic Fuel Checks<br/>in Generated Code"]
    
    Config --> Store
    Store --> Instr
    Instr --> Check
    
    Check -->|"Fuel > 0"| Continue["Continue Execution"]
    Check -->|"Fuel == 0"| Trap["Trap: out of fuel"]
```

**Sources:** [tests/all/main.rs:22-22](), [tests/all/async_functions.rs:190-215]()

### Epoch Interruption

Epoch interruption provides a lightweight timeout mechanism using a global counter.

```mermaid
graph TB
    Config["Config::epoch_interruption(true)"]
    Engine["Engine::increment_epoch()"]
    Store["Store::set_epoch_deadline(N)"]
    
    Config --> Store
    Engine --> GlobalEpoch["Global Epoch Counter"]
    
    Store --> Deadline["Store Deadline"]
    
    Check["Periodic Epoch Checks"]
    GlobalEpoch --> Check
    Deadline --> Check
    
    Check -->|"epoch < deadline"| Continue["Continue"]
    Check -->|"epoch >= deadline"| Handler["Trap/Yield"]
```

**Sources:** [tests/all/main.rs:79-87](), [tests/all/main.rs:66-71]()

## Memory Protection Mechanisms

### Guard Pages

Guard pages are unmapped memory regions that catch out-of-bounds accesses using hardware memory protection. Wasmtime uses these to eliminate the need for explicit bounds checks in generated code for most accesses.

**Memory layout with guard pages**

```mermaid
graph TB
    subgraph MemLayout["Memory Layout (MmapMemory/StaticMemory)"]
        direction LR
        GuardBefore["Guard Before<br/>(Optional)<br/>PROT_NONE"]
        LinearMem["Linear Memory<br/>PROT_READ|PROT_WRITE"]
        GuardAfter["Guard After<br/>PROT_NONE"]
        
        GuardBefore --> LinearMem
        LinearMem --> GuardAfter
    end
    
    Access["Out-of-Bounds Access"]
    Access --> GuardAfter
    
    GuardAfter --> Fault["Hardware Fault<br/>(SIGSEGV)"]
    
    Fault --> Handler["SignalHandler"]
    Handler --> Trap["Trap::MemoryOutOfBounds"]
```

The `Mmap::reserve` function [crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs:60-84]() is used to allocate virtual memory that starts off in a state where it cannot be accessed (`PROT_NONE`). The `MMAP_NORESERVE_FLAG` is used to indicate that backing physical/swap pages should not be reserved for this memory, as it's primarily for guard pages. The `Mmap::make_accessible` function [crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs:110-125]() then changes the protection flags to `PROT_READ | PROT_WRITE` for the actual linear memory region.

**Sources:** [crates/wasmtime/src/runtime/vm/memory/mmap.rs:59-62](), [crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs:60-84](), [crates/wasmtime/src/runtime/vm/sys/unix/mmap.rs:110-125](), [crates/wasmtime/src/runtime/vm/sys/miri/mmap.rs:43-59](), [crates/wasmtime/src/runtime/vm/sys/miri/mmap.rs:80-95](), [tests/all/memory.rs:147-191]()

### Memory Protection Keys (MPK)

MPK provides hardware-based memory isolation on supported x86-64 Linux systems. It allows Wasmtime to protect multiple memory slots in the pooling allocator using different hardware keys, even if they share the same virtual address space.

```mermaid
graph TB
    subgraph "MemoryPool (MPK Enabled)"
        direction TB
        Stripe0["Stripe 0 (Key 1)"]
        Stripe1["Stripe 1 (Key 2)"]
        Stripe2["Stripe 2 (Key 3)"]
    end
    
    Stripe0 --> Slot0["Slot 0"]
    Stripe0 --> SlotN["Slot N"]
    
    Execution["VM Execution"]
    Execution --> PKRU["Update PKRU Register"]
    PKRU --> Access["Access Stripe 0"]
```

The `PoolingAllocationConfig::memory_protection_keys` option [tests/all/main.rs:124-126]() allows enabling or disabling MPK for pooling allocator tests.

**Sources:** [crates/wasmtime/src/runtime/vm/memory/static_.rs:27-51](), [crates/wasmtime/src/runtime/vm/memory/static_.rs:107-141](), [tests/all/main.rs:124-126]()

## Trap Handling and Out-of-Bounds Access

### Signal-Based Traps

When a WebAssembly instance accesses memory outside its defined bounds (into a guard page), the hardware triggers a signal (e.g., `SIGSEGV` on Linux). Wasmtime's signal handlers intercept this and convert it into a WebAssembly `Trap`. For example, in [tests/all/pooling_allocator.rs:163-164](), an out-of-bounds memory access is asserted to result in a `Trap::MemoryOutOfBounds`.

**Code Entity Mapping: Trap Handling**

```mermaid
graph LR
    subgraph "Signal Layer"
        SH["SignalHandler (vm/traphandlers.rs)"]
        SU["sys/unix/signals.rs"]
    end
    
    subgraph "Trap Layer"
        TH["traphandlers.rs::test_if_trap"]
        RT["traphandlers.rs::raise_preexisting_trap"]
    end
    
    SH --> TH
    TH -->|"Is Wasm Trap"| RT
    RT -->|"Unwind"| WasmTrap["Trap::MemoryOutOfBounds"]
```

**Sources:** [crates/wasmtime/src/runtime/vm/traphandlers.rs:44-61](), [crates/wasmtime/src/runtime/vm/traphandlers.rs:95-97](), [tests/all/pooling_allocator.rs:163-164]()

### Resource Limit Traps

If a memory or table growth operation is denied by a `ResourceLimiter`, the operation returns an error which is typically converted to a `wasm.grow` failure (returning -1) or a trap if triggered via the host API. For instance, [tests/all/limits.rs:39-46]() demonstrates how a `memory.grow` operation fails with a specific error message when the `ResourceLimiter` denies the request. Similarly, [tests/all/limits.rs:88-88]() shows a Wasm `memory.grow` instruction returning -1 when the limit is reached.

**Sources:** [tests/all/limits.rs:39-46](), [tests/all/limits.rs:88-88]()

## Debugging Protection Violations

Wasmtime provides APIs to inspect the state of a store and its activations when traps occur.

**Code Entity Mapping: Debugging**

```mermaid
graph TD
    Store["Store&lt;T&gt;"]
    Opaque["StoreOpaque (runtime/store.rs)"]
    Backtrace["Backtrace (vm/traphandlers/backtrace.rs)"]
    FrameHandle["FrameHandle (runtime/debug.rs)"]
    
    Store --> Opaque
    Opaque -->|"debug_exit_frames"| Backtrace
    Backtrace --> FrameHandle
    FrameHandle -->|"wasm_function_index_and_pc"| Info["Function/PC Info"]
```

**Sources:** [crates/wasmtime/src/runtime/debug.rs:32-48](), [crates/wasmtime/src/runtime/debug.rs:136-149](), [tests/all/debug.rs:101-118]()

---

