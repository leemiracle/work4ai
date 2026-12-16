<!-- source: DeepWiki mcp.deepwiki.com · repo gluon-lang/gluon · page 4 Virtual Machine · fetched 2026-11-17 -->

# Virtual Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/debug.rs](tests/debug.rs)
- [tests/serialization.rs](tests/serialization.rs)
- [vm/src/channel.rs](vm/src/channel.rs)
- [vm/src/gc.rs](vm/src/gc.rs)
- [vm/src/interner.rs](vm/src/interner.rs)
- [vm/src/lazy.rs](vm/src/lazy.rs)
- [vm/src/lib.rs](vm/src/lib.rs)
- [vm/src/primitives.rs](vm/src/primitives.rs)
- [vm/src/reference.rs](vm/src/reference.rs)
- [vm/src/serialization.rs](vm/src/serialization.rs)
- [vm/src/source_map.rs](vm/src/source_map.rs)
- [vm/src/stack.rs](vm/src/stack.rs)
- [vm/src/thread.rs](vm/src/thread.rs)
- [vm/src/value.rs](vm/src/value.rs)
- [vm/src/vm.rs](vm/src/vm.rs)

</details>



This page provides an overview of the Gluon virtual machine (VM), which executes compiled Gluon code. The VM is a stack-based interpreter with garbage collection that supports threading, closures, and efficient memory management. For information about how code is compiled to VM bytecode, see [Compiler Frontend](#2) and [Core Expression System](#4.5).

## Architecture Overview

The Gluon VM follows a traditional stack-based virtual machine architecture with garbage collection. It consists of a global state that manages types and memory, thread objects for execution contexts, a stack for execution state, and a value representation system for manipulating data.

```mermaid
graph TD
    subgraph "Virtual Machine Components"
        GlobalVmState["GlobalVmState
        Manages global resources"]
        Thread["Thread
        Execution context"]
        Context["Context
        Running state"]
        Stack["Stack
        Values and frames"]
        GC["Garbage Collector
        Memory management"]
        Values["Value System
        Data representation"]
        
        GlobalVmState --> Thread
        Thread --> Context
        Context --> Stack
        Context --> GC
        Stack --> Values
        GC --> Values
    end
```

Sources:
- [vm/src/vm.rs:202-258](vm/src/vm.rs:202-258)
- [vm/src/thread.rs:449-476](vm/src/thread.rs:449-476)
- [vm/src/lib.rs:63-71](vm/src/lib.rs:63-71)

## Global VM State

The `GlobalVmState` is the central component that manages shared resources across the VM. It acts as the root for garbage collection, type information, and thread management.

### Key Components of GlobalVmState

- **Environment**: Contains global bindings and type information
- **Type System**: Manages type caching and type information
- **Garbage Collector**: Tracks memory allocation at the global level
- **Thread Management**: Tracks all active threads 
- **String Interning**: Efficiently stores and compares strings

```mermaid
classDiagram
    class GlobalVmState {
        +env: RwLock~Globals~
        +generics: RwLock~Map~
        +typeids: RwLock~Map~
        +interner: RwLock~Interner~
        +macros: MacroEnv
        +type_cache: TypeCache
        +gc: Mutex~Gc~
        +generation_0_threads: RwLock~ThreadSlab~
        +thread_reference_count: AtomicUsize
        +new()
        +register_type()
        +get_env()
        +cache_alias()
    }
    
    class Globals {
        +type_infos: TypeInfos
    }
    
    GlobalVmState --> Globals: contains
```

Sources:
- [vm/src/vm.rs:202-258](vm/src/vm.rs:202-258)
- [vm/src/vm.rs:544-737](vm/src/vm.rs:544-737)

## Threads and Execution

Gluon uses thread objects to represent independent execution contexts. Each thread has its own stack, garbage collector, and execution state.

### Thread Model

- **Thread**: Base execution context with stack and GC
- **RootedThread**: Reference-counted thread preventing GC
- **ThreadInternal**: Interface for thread manipulation
- **Context**: Contains execution state, stack and GC

```mermaid
classDiagram
    class Thread {
        +global_state: Arc~GlobalVmState~
        +parent: Option~GcPtr~Thread~~
        +rooted_values: RwLock~Vec~Value~~
        +child_threads: RwLock~ThreadSlab~
        +context: Mutex~Context~
        +new_thread()
        +root_thread()
        +collect()
        +push()
        +pop()
        +get_global()
    }
    
    class RootedThread {
        +thread: GcPtr~Thread~
        +rooted: bool
        +new()
        +with_global_state()
        +root_()
        +unroot_()
    }
    
    class Context {
        +stack: Stack
        +gc: Gc
    }
    
    RootedThread --> Thread: wraps
    Thread --> Context: contains
```

Sources:
- [vm/src/thread.rs:449-476](vm/src/thread.rs:449-476)
- [vm/src/thread.rs:533-548](vm/src/thread.rs:533-548)
- [vm/src/thread.rs:744-920](vm/src/thread.rs:744-920)

### Thread Execution

Threads execute bytecode instructions by:
1. Pushing values onto the stack
2. Manipulating stack frames
3. Calling functions (bytecode or external)
4. Managing memory through GC

Execution can be synchronous or asynchronous (via futures):

```mermaid
sequenceDiagram
    participant Application
    participant RootedThread
    participant Thread
    participant Stack
    participant GC
    
    Application->>RootedThread: run_expr()
    RootedThread->>Thread: execute()
    
    loop Execution
        Thread->>Stack: push/pop values
        Thread->>Stack: enter_scope/exit_scope
        Thread->>Thread: call functions
        Thread->>GC: allocate/collect
    end
    
    Thread-->>RootedThread: Result
    RootedThread-->>Application: Result
```

Sources:
- [vm/src/thread.rs:83-106](vm/src/thread.rs:83-106)
- [vm/src/thread.rs:108-137](vm/src/thread.rs:108-137)

## Value Representation

Gluon represents all values using the `Value` type, which wraps a `ValueRepr` enum. This provides a uniform interface for handling different types of data.

### Value Types

```mermaid
classDiagram
    class Value {
        +ValueRepr repr
        +get_repr()
        +obj_eq()
        +generation()
    }
    
    class ValueRepr {
        <<enum>>
        +Byte(u8)
        +Int(VmInt)
        +Float(f64)
        +String(GcStr)
        +Tag(VmTag)
        +Data(GcPtr~DataStruct~)
        +Array(GcPtr~ValueArray~)
        +Function(GcPtr~ExternFunction~)
        +Closure(GcPtr~ClosureData~)
        +PartialApplication(GcPtr~PartialApplicationData~)
        +Userdata(GcPtr~Box~dyn Userdata~~)
        +Thread(GcPtr~Thread~)
    }
    
    class DataStruct {
        +tag: VmTag
        +fields: Array~Value~
        +tag()
        +is_record()
    }
    
    class ClosureData {
        +function: GcPtr~BytecodeFunction~
        +upvars: Array~Value~
    }
    
    Value --> ValueRepr: contains
    ValueRepr --> DataStruct: variant
    ValueRepr --> ClosureData: variant
```

Sources:
- [vm/src/value.rs:395-445](vm/src/value.rs:395-445)
- [vm/src/value.rs:447-461](vm/src/value.rs:447-461)
- [vm/src/value.rs:61-73](vm/src/value.rs:61-73)
- [vm/src/value.rs:166-189](vm/src/value.rs:166-189)

## Stack and Frame Management

The VM uses a stack-based execution model with frames to track execution context.

### Stack Structure

- **Stack**: Contains values and frames for execution
- **Frames**: Mark function boundaries and maintain scope
- **State**: Holds execution state for different frame types

```mermaid
graph TD
    subgraph "Stack Structure"
        Stack["Stack
        values: Vec~Value~
        frames: Vec~Frame~State~~"]
        
        Frame1["Frame
        offset: VmIndex
        state: State
        excess: bool"]
        
        Frame2["Frame
        offset: VmIndex
        state: State
        excess: bool"]
        
        State1["ClosureState
        closure: GcPtr~ClosureData~
        instruction_index: usize"]
        
        State2["ExternState
        function: GcPtr~ExternFunction~
        call_state: ExternCallState"]
        
        Stack --> Frame1
        Stack --> Frame2
        Frame1 --> State1
        Frame2 --> State2
    end
```

Sources:
- [vm/src/stack.rs:422-429](vm/src/stack.rs:422-429)
- [vm/src/stack.rs:315-322](vm/src/stack.rs:315-322)
- [vm/src/stack.rs:281-285](vm/src/stack.rs:281-285)
- [vm/src/stack.rs:126-133](vm/src/stack.rs:126-133)
- [vm/src/stack.rs:166-172](vm/src/stack.rs:166-172)

### Frame Management

The stack manages frames which define function call boundaries and variable scope:

1. **Entering a function**: Push a new frame with function state
2. **Executing code**: Manipulate values within the current frame
3. **Returning from a function**: Pop the frame and return value
4. **Error handling**: Unwind frames during exceptions

Sources:
- [vm/src/stack.rs:467-583](vm/src/stack.rs:467-583)

## Garbage Collection

Gluon uses a mark-and-sweep garbage collector with generation support to manage memory.

### GC Components

- **Gc**: Main garbage collector
- **GcPtr**: Reference to garbage-collected data
- **Generation**: Tracks object age for generational GC
- **Trace**: Interface for tracing references

```mermaid
classDiagram
    class Gc {
        +values: Option~AllocPtr~
        +allocated_memory: usize
        +collect_limit: usize
        +memory_limit: usize
        +generation: Generation
        +alloc()
        +mark()
        +collect()
        +sweep()
    }
    
    class GcPtr~T~ {
        +ptr: NonNull~T~
        +generation()
        +unrooted()
        +ptr_eq()
    }
    
    class Generation {
        +is_root()
        +is_parent_of()
        +can_contain_values_from()
        +next()
    }
    
    class Trace {
        <<interface>>
        +root()
        +unroot()
        +trace()
    }
    
    Gc --> GcPtr: manages
    Gc --> Generation: uses
    GcPtr ..|> Trace: implements
```

Sources:
- [vm/src/gc.rs:210-258](vm/src/gc.rs:210-258)
- [vm/src/gc.rs:177-206](vm/src/gc.rs:177-206)

### GC Lifecycle

The garbage collection process:

1. **Allocation**: Values are allocated and tracked
2. **Marking**: Reachable values are marked recursively
3. **Sweeping**: Unmarked values are freed
4. **Compaction**: Memory is compacted (not implemented)

```mermaid
flowchart TD
    A["Allocate Value
    Track in GC"] --> B
    
    B{"Reached
    Threshold?"} -->|Yes| C
    B -->|No| A
    
    C["Mark Phase:
    Start from roots"] --> D["Mark all
    reachable values"] --> E
    
    E["Sweep Phase:
    Free unmarked values"] --> A
```

Sources:
- [vm/src/gc.rs:1050-1285](vm/src/gc.rs:1050-1285)

## Primitives and Basic Operations

The VM includes a set of primitive operations for basic types such as integers, floats, strings, and arrays.

### Primitive Operations

- **Arithmetic**: Addition, subtraction, multiplication, division
- **Comparison**: Equality, ordering
- **String**: Concatenation, slicing, searching
- **Array**: Indexing, slicing, appending

```mermaid
graph TD
    subgraph "Primitive Operations"
        Int["Integer Operations
        - Arithmetic
        - Bitwise
        - Comparisons"]
        
        Float["Float Operations
        - Arithmetic
        - Transcendental
        - Comparisons"]
        
        String["String Operations
        - Concatenation
        - Slicing
        - Searching"]
        
        Array["Array Operations
        - Indexing
        - Slicing
        - Appending"]
    end
```

Sources:
- [vm/src/primitives.rs:166-244](vm/src/primitives.rs:166-244)
- [vm/src/primitives.rs:246-363](vm/src/primitives.rs:246-363)
- [vm/src/primitives.rs:30-164](vm/src/primitives.rs:30-164)
- [vm/src/primitives.rs:478-550](vm/src/primitives.rs:478-550)

## Foreign Function Interface

The VM provides mechanisms for calling Rust functions from Gluon and vice versa.

### External Functions

- **ExternFunction**: Wrapper for external Rust functions
- **Userdata**: Interface for custom Rust types
- **Pushable/Getable**: Traits for value conversion

```mermaid
classDiagram
    class ExternFunction {
        +id: Symbol
        +function: extern "C" fn(*Thread) -> Status
    }
    
    class Userdata {
        <<trait>>
        +deep_clone()
    }
    
    class Pushable {
        <<trait>>
        +vm_push()
    }
    
    class Getable {
        <<trait>>
        +from_value()
    }
    
    ExternFunction ..> Pushable: uses
    ExternFunction ..> Getable: uses
    Userdata ..> Pushable: uses
    Userdata ..> Getable: uses
```

Sources:
- [vm/src/value.rs:38-46](vm/src/value.rs:38-46)
- [vm/src/primitives.rs:387-393](vm/src/primitives.rs:387-393)

## Channels and Concurrency

The VM supports concurrency through channels and thread spawning.

### Channels

- **Sender/Receiver**: Typed communication channels
- **spawn**: Creates new VM threads
- **yield_**: Yields control to other threads

```mermaid
classDiagram
    class Sender~T~ {
        +thread: GcPtr~Thread~
        +queue: Arc~Mutex~VecDeque~Value~~~
        +send()
    }
    
    class Receiver~T~ {
        +queue: Arc~Mutex~VecDeque~Value~~~
        +try_recv()
    }
    
    Sender~T~ --> Receiver~T~: shares queue with
```

Sources:
- [vm/src/channel.rs:38-71](vm/src/channel.rs:38-71)
- [vm/src/channel.rs:77-97](vm/src/channel.rs:77-97)
- [vm/src/channel.rs:209-267](vm/src/channel.rs:209-267)

## Serialization

The VM supports serialization of values and compiled functions for persistence and transfer.

### Serializable Components

- **Values**: All value types can be serialized
- **BytecodeFunction**: Compiled functions can be serialized
- **Thread state**: Thread execution state can be saved

```mermaid
graph TD
    subgraph "Serialization Components"
        Value["Value Serialization
        - Primitive types
        - Closures
        - Data structures"]
        
        Bytecode["Bytecode Serialization
        - Instructions
        - Constants
        - Debug info"]
        
        Thread["Thread Serialization
        - Stack
        - Globals
        - Types"]
    end
```

Sources:
- [vm/src/serialization.rs:119-280](vm/src/serialization.rs:119-280)
- [tests/serialization.rs:29-63](tests/serialization.rs:29-63)

## VM Integration and Embedding

The VM is designed to be embedded in Rust applications, providing a flexible scripting system.

### Integration Points

- **Thread creation**: Creating and managing VM threads
- **Function execution**: Running Gluon functions from Rust
- **Value conversion**: Converting between Gluon and Rust types
- **Error handling**: Managing errors between VM and host

```mermaid
flowchart LR
    subgraph "Host Application"
        RustApp["Rust Application"]
    end
    
    subgraph "Gluon VM"
        Thread["Thread"]
        Function["Function"]
        Value["Value"]
    end
    
    RustApp -->|"new_vm()"| Thread
    RustApp -->|"run_expr()"| Thread
    Thread -->|"execute()"| Function
    Function -->|"Return"| Value
    Value -->|"Getable::from_value()"| RustApp
    RustApp -->|"Pushable::vm_push()"| Value
```

Sources:
- [vm/src/thread.rs:827-860](vm/src/thread.rs:827-860)
- [vm/src/lib.rs:219-261](vm/src/lib.rs:219-261)

## Debugging Features

The VM includes debugging capabilities for runtime inspection and troubleshooting.

### Debug Features

- **Source mapping**: Maps instructions to source locations
- **Stack traces**: Generates stack traces on errors
- **Local variables**: Tracks local variable scopes
- **Hooks**: Allows for line and call hooks

```mermaid
classDiagram
    class SourceMap {
        +map: Vec~(usize, Line)~
        +emit()
        +line()
    }
    
    class LocalMap {
        +map: Vec~Local~
        +emit()
        +close()
        +locals()
    }
    
    class Local {
        +start: usize
        +end: usize
        +index: VmIndex
        +name: Symbol
        +typ: ArcType
    }
    
    SourceMap --> Local: references
    LocalMap --> Local: contains
```

Sources:
- [vm/src/source_map.rs:9-56](vm/src/source_map.rs:9-56)
- [vm/src/source_map.rs:100-138](vm/src/source_map.rs:100-138)
- [tests/debug.rs:40-70](tests/debug.rs:40-70)

## Summary

The Gluon Virtual Machine provides a robust execution environment for Gluon code with:

1. **Efficient Value Representation**: A unified system for representing all values
2. **Garbage Collection**: Automatic memory management 
3. **Concurrency Support**: Threads and channels for parallel execution
4. **FFI**: Easy integration with Rust code
5. **Debug Tools**: Source mapping and stack traces

The VM's architecture enables embedding in Rust applications while providing a safe, garbage-collected environment for executing Gluon code.

---

