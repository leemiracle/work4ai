<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 12 Actor Framework · fetched 2026-11-19 -->

# Actor Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/FindCoroutines.cmake](cmake/FindCoroutines.cmake)
- [cmake/FlowCommands.cmake](cmake/FlowCommands.cmake)
- [design/coroutines.md](design/coroutines.md)
- [design/fdb-coroutines-internals.md](design/fdb-coroutines-internals.md)
- [documentation/coro_tutorial/CMakeLists.txt](documentation/coro_tutorial/CMakeLists.txt)
- [documentation/coro_tutorial/tutorial.cpp](documentation/coro_tutorial/tutorial.cpp)
- [fdbclient/ActorLineageProfiler.cpp](fdbclient/ActorLineageProfiler.cpp)
- [fdbclient/FluentDSampleIngestor.cpp](fdbclient/FluentDSampleIngestor.cpp)
- [fdbrpc/FlowTests.actor.cpp](fdbrpc/FlowTests.actor.cpp)
- [fdbrpc/dsltest.actor.cpp](fdbrpc/dsltest.actor.cpp)
- [fdbserver/SigStack.cpp](fdbserver/SigStack.cpp)
- [fdbserver/clustercontroller/Status.cpp](fdbserver/clustercontroller/Status.cpp)
- [flow/CoroTests.cpp](flow/CoroTests.cpp)
- [flow/actorcompiler/ActorCompiler.cs](flow/actorcompiler/ActorCompiler.cs)
- [flow/actorcompiler/ActorParser.cs](flow/actorcompiler/ActorParser.cs)
- [flow/actorcompiler/ParseTree.cs](flow/actorcompiler/ParseTree.cs)
- [flow/actorcompiler/Program.cs](flow/actorcompiler/Program.cs)
- [flow/actorcompiler/usertype.dat](flow/actorcompiler/usertype.dat)
- [flow/actorcompiler_py/Actor checklist.txt](flow/actorcompiler_py/Actor checklist.txt)
- [flow/actorcompiler_py/__main__.py](flow/actorcompiler_py/__main__.py)
- [flow/actorcompiler_py/actor_compiler.py](flow/actorcompiler_py/actor_compiler.py)
- [flow/actorcompiler_py/actor_parser.py](flow/actorcompiler_py/actor_parser.py)
- [flow/actorcompiler_py/compare_actor_output.py](flow/actorcompiler_py/compare_actor_output.py)
- [flow/actorcompiler_py/errors.py](flow/actorcompiler_py/errors.py)
- [flow/actorcompiler_py/parse_tree.py](flow/actorcompiler_py/parse_tree.py)
- [flow/bench/BenchAsyncResult.cpp](flow/bench/BenchAsyncResult.cpp)
- [flow/bench/BenchCoroutineOverhead.cpp](flow/bench/BenchCoroutineOverhead.cpp)
- [flow/bench/BenchNoThrowOnCancel.cpp](flow/bench/BenchNoThrowOnCancel.cpp)
- [flow/bench/BenchTimeout.cpp](flow/bench/BenchTimeout.cpp)
- [flow/bench/BenchWaitForAllReady.cpp](flow/bench/BenchWaitForAllReady.cpp)
- [flow/flow.cpp](flow/flow.cpp)
- [flow/genericactors.actor.cpp](flow/genericactors.actor.cpp)
- [flow/include/flow/CoroUtils.h](flow/include/flow/CoroUtils.h)
- [flow/include/flow/Coroutines.h](flow/include/flow/Coroutines.h)
- [flow/include/flow/CoroutinesImpl.h](flow/include/flow/CoroutinesImpl.h)
- [flow/include/flow/flow.h](flow/include/flow/flow.h)
- [flow/include/flow/genericactors.actor.h](flow/include/flow/genericactors.actor.h)

</details>



The Actor Framework is FoundationDB's foundational asynchronous programming system that enables cooperative multitasking through compile-time transformation of actor code into C++ state machines. This framework provides the core asynchronous primitives used throughout FoundationDB for handling network I/O, storage operations, and complex distributed coordination. 

FoundationDB utilizes a custom language extension (Flow) that is compiled into standard C++. This allows developers to write asynchronous code that looks and behaves like synchronous code while maintaining the performance of a non-blocking event-driven system.

For details on the specific Flow framework components, see [Flow Framework](#12.2). For details about the compilation process, see [Actor Compilation](#12.1). For details on the lineage profiling system, see [Actor Lineage Profiling](#12.3).

## Actor Compilation Process

The actor compilation process transforms high-level asynchronous code written with the `ACTOR` keyword into efficient C++ state machines. This transformation is handled by a compiler (implemented in both C# and Python) that parses actor syntax and generates continuation-based code.

### Actor Syntax and Keywords

The actor compiler recognizes several key language constructs:

- `ACTOR`: Declares an asynchronous function that returns a `Future<T>` [flow/include/flow/genericactors.actor.h:56-56]().
- `wait()`: Suspends execution until a future is ready [flow/include/flow/genericactors.actor.h:60-60]().
- `choose`/`when`: Provides non-deterministic choice between multiple asynchronous operations [flow/include/flow/genericactors.actor.h:224-232]().
- `state`: Declares variables that persist across suspension points [flow/include/flow/genericactors.actor.h:58-58]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCode["Developer writes .actor.cpp"]
        AsyncLogic["Asynchronous Logic (wait/choose)"]
    end

    subgraph "Code Entity Space"
        ActorCompiler["ActorCompiler.cs"]
        ActorParser["ActorParser.cs"]
        Token["Token Class"]
        Function["Function Class"]
        GeneratedCpp["*.actor.g.cpp"]
    end

    UserCode --> ActorCompiler
    AsyncLogic --> ActorParser
    ActorParser --> Token
    ActorCompiler --> Function
    Function --> GeneratedCpp
```
**Actor Compilation Bridge**

Sources: [flow/actorcompiler/ActorCompiler.cs:79-173](), [flow/actorcompiler/ActorParser.cs:54-112](), [flow/include/flow/genericactors.actor.h:56-60]()

### State Machine Generation

The compiler transforms each actor into a C++ class that inherits from `Actor<T>` and implements a state machine. Each `wait()` statement becomes a suspension point where the actor yields control and registers a callback for continuation. The `actorcompiler` handles complex control flow, including loops and try-catch blocks, by generating nested continuation functions [flow/actorcompiler/ActorCompiler.cs:175-186]().

Sources: [flow/actorcompiler/ActorCompiler.cs:175-200](), [flow/include/flow/CoroutinesImpl.h:133-166]()

## Flow Framework Core Types

The Flow framework provides the fundamental types and operations for asynchronous programming. While the legacy `ACTOR` system is widely used, FoundationDB is increasingly adopting C++20 coroutines, integrated into Flow via `AsyncResult<T>` and `AsyncGenerator<T>` [flow/include/flow/Coroutines.h:142-203]().

### Future and Promise Types

| Type | Purpose | Usage |
|------|---------|-------|
| `Future<T>` | Represents a value that will be available asynchronously | [flow/include/flow/genericactors.actor.h:57-57]() |
| `Promise<T>` | Allows setting the value of a future | [fdbrpc/FlowTests.actor.cpp:224-224]() |
| `FutureStream<T>` | Stream of asynchronous values | [flow/include/flow/genericactors.actor.h:195-195]() |
| `AsyncResult<T>` | Move-only coroutine result for C++20 `co_await` | [flow/include/flow/Coroutines.h:142-177]() |

### Asynchronous Operations

The framework provides several primitives for composing asynchronous operations, such as `timeout`, `waitForAll`, and `quorum`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Parallel["Run in Parallel"]
        Race["First one wins"]
        Limit["Stop after time"]
    end

    subgraph "Code Entity Space"
        WaitAll["waitForAllReady()"]
        ChooseBlock["choose/when"]
        TimeoutFunc["timeout()"]
        QuorumFunc["quorumEqualsTrue()"]
    end

    Parallel --> WaitAll
    Race --> ChooseBlock
    Limit --> TimeoutFunc
    QuorumFunc --> Parallel
```
**Asynchronous Primitive Bridge**

Sources: [flow/include/flow/genericactors.actor.h:207-219](), [flow/include/flow/genericactors.actor.h:222-245](), [flow/genericactors.actor.cpp:89-107]()

## Actor Lineage and Profiling

The Actor Framework includes comprehensive profiling and debugging capabilities through the actor lineage system. This allows FoundationDB to track the "causality" of asynchronous tasks.

### Lineage Tracking

Actor lineage provides a hierarchical view of actor relationships. The system maintains a `currentLineage` pointer using `thread_local` storage to track the active execution context [flow/flow.cpp:44-45]().

- `ActorLineage`: Stores properties and a reference to a parent lineage [flow/flow.cpp:50-53]().
- `StackLineage`: Captures the current execution stack as part of the lineage [flow/flow.cpp:84-84]().

Sources: [flow/flow.cpp:42-85](), [fdbclient/ActorLineageProfiler.cpp:164-200]()

### Sampling and Profiling

The `ActorLineageProfiler` coordinates the collection of lineage data. It uses a `SampleCollector` to gather information from active lineages at defined intervals [fdbclient/ActorLineageProfiler.cpp:168-178](). Data is typically serialized using `msgpack` via a custom `Packer` class before being ingested into monitoring backends like FluentD [fdbclient/ActorLineageProfiler.cpp:34-93]().

Sources: [fdbclient/ActorLineageProfiler.cpp:168-200](), [fdbclient/ActorLineageProfiler.cpp:202-225]()

## Integration with FoundationDB Systems

The Actor Framework serves as the foundation for all asynchronous operations in FoundationDB. It is used for:

- **Cluster Coordination**: Managing state transitions via `AsyncVar<T>` [flow/genericactors.actor.cpp:35-47]().
- **Failure Detection**: Monitoring network endpoints with delays [flow/flow.cpp:172-172]().
- **Performance Probing**: The `CodeProbe` system integrates with actors to track execution of rare code paths [flow/include/flow/genericactors.actor.h:25-25]().

Sources: [flow/genericactors.actor.cpp:35-47](), [flow/flow.cpp:172-172](), [fdbrpc/FlowTests.actor.cpp:75-78]()

---

