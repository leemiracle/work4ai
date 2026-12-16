<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page Component Model Async and Concurrency · fetched 2026-11-17 -->

# Component Model Async and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/misc/component-async-tests/src/borrowing_host.rs](crates/misc/component-async-tests/src/borrowing_host.rs)
- [crates/misc/component-async-tests/src/resource_stream.rs](crates/misc/component-async-tests/src/resource_stream.rs)
- [crates/misc/component-async-tests/src/util.rs](crates/misc/component-async-tests/src/util.rs)
- [crates/misc/component-async-tests/tests/scenario/backpressure.rs](crates/misc/component-async-tests/tests/scenario/backpressure.rs)
- [crates/misc/component-async-tests/tests/scenario/borrowing.rs](crates/misc/component-async-tests/tests/scenario/borrowing.rs)
- [crates/misc/component-async-tests/tests/scenario/error_context.rs](crates/misc/component-async-tests/tests/scenario/error_context.rs)
- [crates/misc/component-async-tests/tests/scenario/post_return.rs](crates/misc/component-async-tests/tests/scenario/post_return.rs)
- [crates/misc/component-async-tests/tests/scenario/round_trip.rs](crates/misc/component-async-tests/tests/scenario/round_trip.rs)
- [crates/misc/component-async-tests/tests/scenario/round_trip_direct.rs](crates/misc/component-async-tests/tests/scenario/round_trip_direct.rs)
- [crates/misc/component-async-tests/tests/scenario/round_trip_many.rs](crates/misc/component-async-tests/tests/scenario/round_trip_many.rs)
- [crates/misc/component-async-tests/tests/scenario/streams.rs](crates/misc/component-async-tests/tests/scenario/streams.rs)
- [crates/misc/component-async-tests/tests/scenario/transmit.rs](crates/misc/component-async-tests/tests/scenario/transmit.rs)
- [crates/misc/component-async-tests/tests/scenario/util.rs](crates/misc/component-async-tests/tests/scenario/util.rs)
- [crates/misc/component-async-tests/tests/test_all.rs](crates/misc/component-async-tests/tests/test_all.rs)
- [crates/misc/component-async-tests/wit/test.wit](crates/misc/component-async-tests/wit/test.wit)
- [crates/test-programs/src/bin/async_backpressure_callee.rs](crates/test-programs/src/bin/async_backpressure_callee.rs)
- [crates/test-programs/src/bin/async_cancel_callee.rs](crates/test-programs/src/bin/async_cancel_callee.rs)
- [crates/test-programs/src/bin/async_cancel_transmit.rs](crates/test-programs/src/bin/async_cancel_transmit.rs)
- [crates/test-programs/src/bin/async_synchronous_transmit.rs](crates/test-programs/src/bin/async_synchronous_transmit.rs)
- [crates/wasmtime/src/runtime/component/concurrent.rs](crates/wasmtime/src/runtime/component/concurrent.rs)
- [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs](crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs)
- [crates/wasmtime/src/runtime/component/concurrent_disabled.rs](crates/wasmtime/src/runtime/component/concurrent_disabled.rs)
- [crates/wasmtime/src/runtime/component/func.rs](crates/wasmtime/src/runtime/component/func.rs)
- [crates/wasmtime/src/runtime/component/func/host.rs](crates/wasmtime/src/runtime/component/func/host.rs)
- [crates/wasmtime/src/runtime/component/func/options.rs](crates/wasmtime/src/runtime/component/func/options.rs)
- [crates/wasmtime/src/runtime/component/func/typed.rs](crates/wasmtime/src/runtime/component/func/typed.rs)
- [crates/wasmtime/src/runtime/component/instance.rs](crates/wasmtime/src/runtime/component/instance.rs)
- [crates/wasmtime/src/runtime/component/store.rs](crates/wasmtime/src/runtime/component/store.rs)
- [crates/wasmtime/src/runtime/vm/component.rs](crates/wasmtime/src/runtime/vm/component.rs)
- [crates/wasmtime/src/runtime/vm/component/resources.rs](crates/wasmtime/src/runtime/vm/component/resources.rs)
- [tests/misc_testsuite/component-model-threading/many-threads-indexed.wast](tests/misc_testsuite/component-model-threading/many-threads-indexed.wast)
- [tests/misc_testsuite/component-model-threading/stackful-cancellation.wast](tests/misc_testsuite/component-model-threading/stackful-cancellation.wast)
- [tests/misc_testsuite/component-model-threading/suspend-trap.wast](tests/misc_testsuite/component-model-threading/suspend-trap.wast)
- [tests/misc_testsuite/component-model-threading/threading-builtins.wast](tests/misc_testsuite/component-model-threading/threading-builtins.wast)
- [tests/misc_testsuite/component-model-threading/threading-trap-in-post-return.wast](tests/misc_testsuite/component-model-threading/threading-trap-in-post-return.wast)
- [tests/misc_testsuite/component-model-threading/yield-cancellable.wast](tests/misc_testsuite/component-model-threading/yield-cancellable.wast)
- [tests/misc_testsuite/component-model/async/cancel-sync-and-waitable.wast](tests/misc_testsuite/component-model/async/cancel-sync-and-waitable.wast)
- [tests/misc_testsuite/component-model/async/join-during-sync-read.wast](tests/misc_testsuite/component-model/async/join-during-sync-read.wast)
- [tests/misc_testsuite/component-model/async/stream-cancel-finished-op.wast](tests/misc_testsuite/component-model/async/stream-cancel-finished-op.wast)
- [tests/misc_testsuite/component-model/async/sync-and-async-waitable.wast](tests/misc_testsuite/component-model/async/sync-and-async-waitable.wast)
- [tests/misc_testsuite/component-model/async/task-builtins.wast](tests/misc_testsuite/component-model/async/task-builtins.wast)
- [tests/misc_testsuite/component-model/async/trap-if-done.wast](tests/misc_testsuite/component-model/async/trap-if-done.wast)
- [tests/misc_testsuite/component-model/async/trap-if-transfer-in-waitable-set.wast](tests/misc_testsuite/component-model/async/trap-if-transfer-in-waitable-set.wast)
- [tests/misc_testsuite/component-model/error-context-trap-in-post-return.wast](tests/misc_testsuite/component-model/error-context-trap-in-post-return.wast)

</details>



This page details Wasmtime's implementation of the WebAssembly Component Model's asynchronous (async) ABI and concurrency features. It covers how Wasmtime supports async-lifted exports, async-lowered imports, streams, futures, and the underlying event loop mechanism that orchestrates concurrent task execution within the runtime.

The core of this support is an event loop that schedules and switches between guest tasks and any host tasks they create. Each `Store` can have at most one event loop running at any given time, which can be suspended and resumed by the host embedder.

## Async ABI Overview

The Component Model Async ABI enables WebAssembly components to interact with asynchronous host functions and manage asynchronous operations like futures and streams. This is crucial for building responsive and efficient applications that can perform I/O or other long-running tasks without blocking the main execution thread.

The primary entry points for interacting with the async ABI are:
*   `[Typed]Func::call_concurrent`: Initiates a host-to-guest call to an async-lifted or sync-lifted import, spawning a new guest task. [crates/wasmtime/src/runtime/component/concurrent.rs:20-21]()
*   `StoreContextMut::run_concurrent`: Executes the event loop for a specific instance, allowing all its tasks to progress. [crates/wasmtime/src/runtime/component/concurrent.rs:24-25]()
*   `StoreContextMut::spawn`: Schedules a background task within the event loop for a given instance. [crates/wasmtime/src/runtime/component/concurrent.rs:28-29]()
*   `{Future,Stream}Reader::new`: Creates a Component Model `future` or `stream` for guest consumption, backed by a `{Future,Stream}Producer`. [crates/wasmtime/src/runtime/component/concurrent.rs:31-33]()
*   `{Future,Stream}Reader::pipe`: Connects a `future` or `stream` to a `{Future,Stream}Consumer` to process its items. [crates/wasmtime/src/runtime/component/concurrent.rs:36-37]()

For host functions implementing concurrent logic:
*   `LinkerInstance::func_wrap_concurrent`: Registers a concurrent host function. This function receives an `Accessor` as its first parameter, providing store access between `await` points. [crates/wasmtime/src/runtime/component/concurrent.rs:41-44]()
*   `Accessor::with`: Provides access to the store and its associated data. [crates/wasmtime/src/runtime/component/concurrent.rs:47]()
*   `Accessor::spawn`: Spawns a background task within the store's event loop, similar to `StoreContextMut::spawn`. [crates/wasmtime/src/runtime/component/concurrent.rs:49-50]()

### Status and Events

The Component Model defines `Status` and `Event` codes for managing the state of asynchronous operations.

The `Status` enum represents the call state of an operation:
*   `Starting = 0`
*   `Started = 1`
*   `Returned = 2`
*   `StartCancelled = 3`
*   `ReturnCancelled = 4`
[crates/wasmtime/src/runtime/component/concurrent.rs:125-131]()

The `pack` method combines a `Status` with an optional `waitable` handle into a single `u32` for the canonical ABI. [crates/wasmtime/src/runtime/component/concurrent.rs:135-144]()

The `Event` enum, corresponding to `EventCode` in the spec, carries payload data related to asynchronous operations:
*   `None`
*   `Subtask { status: Status }`
*   `StreamRead { code: ReturnCode, pending: Option<(TypeStreamTableIndex, u32)> }`
*   `StreamWrite { code: ReturnCode, pending: Option<(TypeStreamTableIndex, u32)> }`
*   `FutureRead { code: ReturnCode, pending: Option<(TypeFutureTableIndex, u32)> }`
*   `FutureWrite { code: ReturnCode, pending: Option<(TypeFutureTableIndex, u32)> }`
*   `Cancelled`
[crates/wasmtime/src/runtime/component/concurrent.rs:150-172]()

The `Event::parts` method lowers an `Event` into two `u32` integers for guest delivery. [crates/wasmtime/src/runtime/component/concurrent.rs:175-178]()

### Diagram: Async ABI Data Flow
```mermaid
graph TD
    subgraph Host
        H[Host Application]
        H -- "call_concurrent" --> F1(Func::call_concurrent)
        H -- "run_concurrent" --> SC(StoreContextMut::run_concurrent)
        H -- "spawn" --> SS(StoreContextMut::spawn)
        H -- "new Future/Stream" --> FR(FutureReader/StreamReader::new)
        H -- "pipe Future/Stream" --> FP(FutureReader/StreamReader::pipe)
        H -- "func_wrap_concurrent" --> L(LinkerInstance::func_wrap_concurrent)
        L -- "Accessor::with" --> A(Accessor)
        A -- "Accessor::spawn" --> SS
    end

    subgraph Wasmtime Runtime
        direction LR
        S[Store]
        EL(Event Loop)
        TS(Task Scheduler)
        F(Fibers)
        CI(ComponentInstance)
        CS(ConcurrentState)
        HT(HandleTable)
        RT(ResourceTable)
        VMCTX(VMComponentContext)
    end

    subgraph Guest Component
        GC[Guest Component]
        GA(Guest Async Operations)
        GF(Guest Futures)
        GS(Guest Streams)
    end

    F1 --> S
    SC --> EL
    SS --> EL
    FR --> S
    FP --> S
    L --> S

    EL -- "Schedules/Polls" --> TS
    TS -- "Manages" --> F
    F -- "Executes" --> GC
    GC -- "Interacts via Canonical ABI" --> GA
    GA -- "Uses" --> GF
    GA -- "Uses" --> GS

    S -- "Contains" --> CI
    CI -- "Manages" --> CS
    CI -- "Manages" --> HT
    CI -- "Manages" --> RT
    CI -- "Manages" --> VMCTX

    CS -- "Holds state for" --> EL
    HT -- "Translates guest handles" --> RT
    RT -- "Manages resources" --> GC

    GF -- "Mapped to" --> FutureAny[FutureAny]
    GS -- "Mapped to" --> StreamAny[StreamAny]
    FutureAny --> CS
    StreamAny --> CS

    style H fill:#e0e0e0,stroke:#333,stroke-width:2px
    style F1 fill:#e0e0e0,stroke:#333,stroke-width:2px
    style SC fill:#e0e0e0,stroke:#333,stroke-width:2px
    style SS fill:#e0e0e0,stroke:#333,stroke-width:2px
    style FR fill:#e0e0e0,stroke:#333,stroke-width:2px
    style FP fill:#e0e0e0,stroke:#333,stroke-width:2px
    style L fill:#e0e0e0,stroke:#333,stroke-width:2px
    style A fill:#e0e0e0,stroke:#333,stroke-width:2px
    style S fill:#f9f,stroke:#333,stroke-width:2px
    style EL fill:#f9f,stroke:#333,stroke-width:2px
    style TS fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style CI fill:#f9f,stroke:#333,stroke-width:2px
    style CS fill:#f9f,stroke:#333,stroke-width:2px
    style HT fill:#f9f,stroke:#333,stroke-width:2px
    style RT fill:#f9f,stroke:#333,stroke-width:2px
    style VMCTX fill:#f9f,stroke:#333,stroke-width:2px
    style GC fill:#c0c0c0,stroke:#333,stroke-width:2px
    style GA fill:#c0c0c0,stroke:#333,stroke-width:2px
    style GF fill:#c0c0c0,stroke:#333,stroke-width:2px
    style GS fill:#c0c0c0,stroke:#333,stroke-width:2px
    style FutureAny fill:#f9f,stroke:#333,stroke-width:2px
    style StreamAny fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Component Model Async and Concurrency Overview
Sources:
* [crates/wasmtime/src/runtime/component/concurrent.rs:9-50]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:125-172]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:48-51]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:53-56]()
* [crates/wasmtime/src/runtime/vm/component.rs:53-56]()

## Concurrent Task Scheduling and Event Loop

Wasmtime's concurrency model for the Component Model is built around an event loop and a task scheduling mechanism. This allows for cooperative multitasking between guest components and host functions.

The `StoreOpaque::concurrent_state` field holds the state of the event loop. [crates/wasmtime/src/runtime/component/concurrent.rs:12]()
The `StoreContextMut::poll_until` function contains the core event loop logic. [crates/wasmtime/src/runtime/component/concurrent.rs:11]()

When `Config::concurrency_support` is enabled, the `ComponentTaskState` enum in `ComponentStoreData` will be `Concurrent(ConcurrentState)`. Otherwise, it will be `NotConcurrent(ComponentTasksNotConcurrent)`. [crates/wasmtime/src/runtime/component/store.rs:62-70]()

The `ConcurrentState` struct [crates/wasmtime/src/runtime/component/concurrent.rs:249-250]() manages the various queues and state necessary for concurrent execution:
*   `ready_fibers`: A `VecDeque` of `StoreFiber`s that are ready to run. [crates/wasmtime/src/runtime/component/concurrent.rs:251]()
*   `pending_work`: A `FuturesUnordered` collection of `WorkItem`s, representing host futures that need polling. [crates/wasmtime/src/runtime/component/concurrent.rs:254]()
*   `wakers`: A `BTreeMap` mapping `QualifiedThreadId` to `Waker`s, used to wake up specific tasks. [crates/wasmtime/src/runtime/component/concurrent.rs:257]()
*   `next_thread_id`: A counter for assigning unique thread IDs. [crates/wasmtime/src/runtime/component/concurrent.rs:260]()
*   `current_thread_id`: The ID of the currently executing thread. [crates/wasmtime/src/runtime/component/concurrent.rs:263]()
*   `current_instance`: The `RuntimeInstance` of the currently executing component instance. [crates/wasmtime/src/runtime/component/concurrent.rs:266]()
*   `current_error_context`: The `ErrorContext` associated with the current task. [crates/wasmtime/src/runtime/component/concurrent.rs:269]()
*   `global_error_context_ref_count`: A reference counter for global error contexts. [crates/wasmtime/src/runtime/component/concurrent.rs:272]()
*   `futures`: A `BTreeMap` storing `FutureAny` objects, indexed by `TypeFutureTableIndex`. [crates/wasmtime/src/runtime/component/concurrent.rs:275]()
*   `streams`: A `BTreeMap` storing `StreamAny` objects, indexed by `TypeStreamTableIndex`. [crates/wasmtime/src/runtime/component/concurrent.rs:278]()
*   `transmit_local_state`: Per-thread local state for `TransmitHandle`s. [crates/wasmtime/src/runtime/component/concurrent.rs:281]()
*   `abort_handles`: A `BTreeMap` of `JoinHandle`s for aborting tasks. [crates/wasmtime/src/runtime/component/concurrent.rs:284]()
*   `gc_roots`: A `GcRootsList` for managing GC roots if the `gc` feature is enabled. [crates/wasmtime/src/runtime/component/concurrent.rs:287-288]()

The `WorkItem` enum represents different types of tasks that can be scheduled:
*   `GuestCall`: A guest component function call. [crates/wasmtime/src/runtime/component/concurrent.rs:300]()
*   `HostFuture`: A host-defined future. [crates/wasmtime/src/runtime/component/concurrent.rs:303]()
*   `HostTask`: A host-defined background task. [crates/wasmtime/src/runtime/component/concurrent.rs:306]()
*   `FutureRead`: Reading from a guest future. [crates/wasmtime/src/runtime/component/concurrent.rs:309]()
*   `FutureWrite`: Writing to a guest future. [crates/wasmtime/src/runtime/component/concurrent.rs:312]()
*   `StreamRead`: Reading from a guest stream. [crates/wasmtime/src/runtime/component/concurrent.rs:315]()
*   `StreamWrite`: Writing to a guest stream. [crates/wasmtime/src/runtime/component/concurrent.rs:318]()

The `StoreFiber` type [crates/wasmtime/src/runtime/component/concurrent.rs:59]() is central to cooperative multitasking, allowing the runtime to suspend and resume WebAssembly execution.

### Diagram: ConcurrentState and WorkItem Flow
```mermaid
graph TD
    subgraph Wasmtime Store
        Store[Store]
        Store -- "contains" --> ComponentStoreData[ComponentStoreData]
        ComponentStoreData -- "contains" --> ComponentTaskState[ComponentTaskState]
        ComponentTaskState -- "is Concurrent" --> ConcurrentState[ConcurrentState]
    end

    subgraph ConcurrentState Components
        CS_ReadyFibers[ready_fibers: VecDeque<StoreFiber>]
        CS_PendingWork[pending_work: FuturesUnordered<WorkItem>]
        CS_Wakers[wakers: BTreeMap<QualifiedThreadId, Waker>]
        CS_Futures[futures: BTreeMap<TypeFutureTableIndex, FutureAny>]
        CS_Streams[streams: BTreeMap<TypeStreamTableIndex, StreamAny>]
        CS_TransmitLocalState[transmit_local_state: TransmitLocalState]
        CS_AbortHandles[abort_handles: BTreeMap<QualifiedThreadId, JoinHandle>]
        CS_GcRoots[gc_roots: GcRootsList]
    end

    subgraph WorkItem Types
        WI_GuestCall[GuestCall]
        WI_HostFuture[HostFuture]
        WI_HostTask[HostTask]
        WI_FutureRead[FutureRead]
        WI_FutureWrite[FutureWrite]
        WI_StreamRead[StreamRead]
        WI_StreamWrite[StreamWrite]
    end

    ConcurrentState -- "manages" --> CS_ReadyFibers
    ConcurrentState -- "manages" --> CS_PendingWork
    ConcurrentState -- "manages" --> CS_Wakers
    ConcurrentState -- "manages" --> CS_Futures
    ConcurrentState -- "manages" --> CS_Streams
    ConcurrentState -- "manages" --> CS_TransmitLocalState
    ConcurrentState -- "manages" --> CS_AbortHandles
    ConcurrentState -- "manages" --> CS_GcRoots

    CS_PendingWork -- "contains" --> WI_GuestCall
    CS_PendingWork -- "contains" --> WI_HostFuture
    CS_PendingWork -- "contains" --> WI_HostTask
    CS_PendingWork -- "contains" --> WI_FutureRead
    CS_PendingWork -- "contains" --> WI_FutureWrite
    CS_PendingWork -- "contains" --> WI_StreamRead
    CS_PendingWork -- "contains" --> WI_StreamWrite

    WI_GuestCall -- "uses" --> StoreFiber[StoreFiber]
    WI_HostFuture -- "uses" --> Future[Future trait]
    WI_HostTask -- "uses" --> Future[Future trait]

    StoreFiber -- "resumed by" --> CS_ReadyFibers
    Future[Future trait] -- "polled by" --> CS_PendingWork

    style Store fill:#f9f,stroke:#333,stroke-width:2px
    style ComponentStoreData fill:#f9f,stroke:#333,stroke-width:2px
    style ComponentTaskState fill:#f9f,stroke:#333,stroke-width:2px
    style ConcurrentState fill:#f9f,stroke:#333,stroke-width:2px
    style CS_ReadyFibers fill:#f9f,stroke:#333,stroke-width:2px
    style CS_PendingWork fill:#f9f,stroke:#333,stroke-width:2px
    style CS_Wakers fill:#f9f,stroke:#333,stroke-width:2px
    style CS_Futures fill:#f9f,stroke:#333,stroke-width:2px
    style CS_Streams fill:#f9f,stroke:#333,stroke-width:2px
    style CS_TransmitLocalState fill:#f9f,stroke:#333,stroke-width:2px
    style CS_AbortHandles fill:#f9f,stroke:#333,stroke-width:2px
    style CS_GcRoots fill:#f9f,stroke:#333,stroke-width:2px
    style WI_GuestCall fill:#c0c0c0,stroke:#333,stroke-width:2px
    style WI_HostFuture fill:#c0c0c0,stroke:#333,stroke-width:2px
    style WI_HostTask fill:#c0c0c0,stroke:#333,stroke-width:2px
    style WI_FutureRead fill:#c0c0c0,stroke:#333,stroke-width:2px
    style WI_FutureWrite fill:#c0c0c0,stroke:#333,stroke-width:2px
    style WI_StreamRead fill:#c0c0c0,stroke:#333,stroke-width:2px
    style WI_StreamWrite fill:#c0c0c0,stroke:#333,stroke-width:2px
    style StoreFiber fill:#c0c0c0,stroke:#333,stroke-width:2px
    style Future fill:#c0c0c0,stroke:#333,stroke-width:2px
```
Title: ConcurrentState and WorkItem Management
Sources:
* [crates/wasmtime/src/runtime/component/store.rs:62-70]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:249-288]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:300-318]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:59]()

## Futures and Streams Support

Wasmtime provides robust support for Component Model futures and streams, enabling asynchronous data exchange between host and guest.

### `FutureAny` and `StreamAny`

The `FutureAny` and `StreamAny` types are generic representations of Component Model futures and streams, respectively. They are used to store and manage these asynchronous resources within the `ConcurrentState`. [crates/wasmtime/src/runtime/component/concurrent.rs:103]()

When the `component-model-async` feature is disabled, attempts to use `FutureAny` or `StreamAny` will result in an error during type-checking. [crates/wasmtime/src/runtime/component/concurrent_disabled.rs:59-60](), [crates/wasmtime/src/runtime/component/concurrent_disabled.rs:107-108]()

### `FutureReader` and `StreamReader`

These types facilitate the creation and management of Component Model futures and streams from the host side.
*   `FutureReader::new`: Creates a new `future` resource in the store, backed by a `FutureProducer`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1030-1032]()
*   `StreamReader::new`: Creates a new `stream` resource in the store, backed by a `StreamProducer`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1034-1036]()

### `FutureProducer` and `StreamProducer`

These traits define how the host produces items for a Component Model future or stream.
*   `FutureProducer<D>`: Requires an `Item` type and a `poll_produce` method that returns `Poll<Result<Option<Self::Item>>>`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1040-1044]()
*   `StreamProducer<D>`: Requires an `Item` type, a `Buffer` type, and a `poll_produce` method that returns `Poll<Result<StreamResult>>`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1046-1051]()

### `FutureConsumer` and `StreamConsumer`

These traits define how the host consumes items from a Component Model future or stream.
*   `FutureConsumer<D>`: Requires an `Item` type and a `poll_consume` method that returns `Poll<Result<()>>`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1053-1056]()
*   `StreamConsumer<D>`: Requires an `Item` type and a `poll_consume` method that returns `Poll<Result<StreamResult>>`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1058-1061]()

### `ReturnCode` and `ItemCount`

`ReturnCode` represents the result of stream/future operations (Blocked, Completed, Dropped, Cancelled). [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:54-59]()
`ItemCount` is a newtype wrapper for `u32` representing the number of items in a stream operation, with a maximum limit of `1 << 28`. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:99-101]()

### `TransmitHandle` and `TransmitLocalState`

`TransmitHandle` is a resource that represents a future or stream being transmitted across the ABI boundary. [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1063-1064]()
`TransmitLocalState` stores per-thread local state for `TransmitHandle`s, managing the buffers and other data associated with active transmissions. [crates/wasmtime/src/runtime/vm/component.rs:47]()

### Example Usage

The `component-async-tests` crate provides various scenarios for testing async features, including `transmit.rs` [crates/misc/component-async-tests/tests/scenario/transmit.rs]() and `streams.rs` [crates/misc/component-async-tests/tests/scenario/streams.rs](). These tests demonstrate how to create and pipe futures and streams between host and guest, and how to handle various scenarios like cancellation and backpressure.

For instance, `BufferStreamProducer` and `BufferStreamConsumer` [crates/misc/component-async-tests/tests/scenario/transmit.rs:23-80]() are examples of host-defined stream producers and consumers that operate on byte buffers. `ValueFutureProducer` and `ValueFutureConsumer` [crates/misc/component-async-tests/tests/scenario/transmit.rs:82-118]() provide similar functionality for single-value futures.

The `DelayedStreamProducer`, `DelayedStreamConsumer`, `DelayedFutureProducer`, and `DelayedFutureConsumer` [crates/misc/component-async-tests/tests/scenario/transmit.rs:120-220]() demonstrate how to introduce asynchronous delays into stream and future operations, simulating real-world I/O.

Sources:
* [crates/wasmtime/src/runtime/component/concurrent.rs:103]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:54-59]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:99-101]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1030-1032]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1034-1036]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1040-1044]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1046-1051]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1053-1056]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1058-1061]()
* [crates/wasmtime/src/runtime/component/concurrent/futures_and_streams.rs:1063-1064]()
* [crates/wasmtime/src/runtime/vm/component.rs:47]()
* [crates/misc/component-async-tests/tests/scenario/transmit.rs]()
* [crates/misc/component-async-tests/tests/scenario/streams.rs]()
* [crates/misc/component-async-tests/tests/scenario/transmit.rs:23-80]()
* [crates/misc/component-async-tests/tests/scenario/transmit.rs:82-118]()
* [crates/misc/component-async-tests/tests/scenario/transmit.rs:120-220]()
* [crates/wasmtime/src/runtime/component/concurrent_disabled.rs:59-60]()
* [crates/wasmtime/src/runtime/component/concurrent_disabled.rs:107-108]()

## Host Function Concurrency

Host functions can be made concurrent using `Linker::func_wrap_concurrent`. This allows host functions to perform asynchronous operations and yield control back to the Wasmtime event loop.

The `func_wrap_concurrent` method [crates/wasmtime/src/runtime/component/func/host.rs:132-152]() takes a closure that receives an `Accessor<T>` and the function parameters `P`. The closure must return a `Pin<Box<dyn Future<Output = Result<R>> + Send + '_>>`.

The `Accessor<T>` struct [crates/wasmtime/src/runtime/component/concurrent.rs:1066-1070]() provides a safe way to access the `StoreContextMut` within an asynchronous host function. It ensures that the store is only accessed between `await` points, preventing re-entrancy issues.
*   `Accessor::with`: Allows synchronous access to the `StoreContextMut` for the duration of the provided closure. [crates/wasmtime/src/runtime/component/concurrent.rs:1072-1076]()
*   `Accessor::spawn`: Spawns a new host task that will be managed by the event loop. [crates/wasmtime/src/runtime/component/concurrent.rs:1078-1082]()

The `HostResult` enum [crates/wasmtime/src/runtime/component/func/host.rs:62-66]() is used internally to distinguish between synchronous results and asynchronous futures returned by host functions.

When a concurrent host function is called, Wasmtime ensures that the Wasm execution is on a fiber, enabling stack switching and cooperative multitasking. This is indicated by the `Asyncness::Yes` parameter passed to `HostFunc::new`. [crates/wasmtime/src/runtime/component/func/host.rs:145]()

Sources:
* [crates/wasmtime/src/runtime/component/func/host.rs:132-152]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:1066-1070]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:1072-1076]()
* [crates/wasmtime/src/runtime/component/concurrent.rs:1078-1082]()
* [crates/wasmtime/src/runtime/component/func/host.rs:62-66]()
* [crates/wasmtime/src/runtime/component/func/host.rs:145]()

## Component Instance State

Each `ComponentInstance` maintains its own `InstanceState` [crates/wasmtime/src/runtime/vm/component.rs:50-51](), which includes `concurrent_state` if the `component-model-async` feature is enabled. [crates/wasmtime/src/runtime/vm/component.rs:53-56]()

The `InstanceState::concurrent_state()` method provides mutable access to the `ConcurrentInstanceState` for a specific component instance. [crates/wasmtime/src/runtime/vm/component.rs:74-76]()

This per-instance state ensures that each component can manage its own set of asynchronous tasks, futures, and streams independently, while still being orchestrated by the global `Store` event loop.

Sources:
* [crates/wasmtime/src/runtime/vm/component.rs:50-51]()
* [crates/wasmtime/src/runtime/vm/component.rs:53-56]()
* [crates/wasmtime/src/runtime/vm/component.rs:74-76]()

---

