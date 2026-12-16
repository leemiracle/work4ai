<!-- source: DeepWiki mcp.deepwiki.com · repo RustPython/RustPython · page 3 Core Virtual Machine · fetched 2026-11-17 -->

# Core Virtual Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [Lib/test/test_context.py](Lib/test/test_context.py)
- [Lib/test/test_os.py](Lib/test/test_os.py)
- [Lib/test/test_posix.py](Lib/test/test_posix.py)
- [crates/codegen/Cargo.toml](crates/codegen/Cargo.toml)
- [crates/codegen/src/lib.rs](crates/codegen/src/lib.rs)
- [crates/stdlib/src/contextvars.rs](crates/stdlib/src/contextvars.rs)
- [crates/stdlib/src/multiprocessing.rs](crates/stdlib/src/multiprocessing.rs)
- [crates/stdlib/src/socket.rs](crates/stdlib/src/socket.rs)
- [crates/vm/src/builtins/descriptor.rs](crates/vm/src/builtins/descriptor.rs)
- [crates/vm/src/builtins/function.rs](crates/vm/src/builtins/function.rs)
- [crates/vm/src/builtins/object.rs](crates/vm/src/builtins/object.rs)
- [crates/vm/src/builtins/type.rs](crates/vm/src/builtins/type.rs)
- [crates/vm/src/class.rs](crates/vm/src/class.rs)
- [crates/vm/src/gc_state.rs](crates/vm/src/gc_state.rs)
- [crates/vm/src/intern.rs](crates/vm/src/intern.rs)
- [crates/vm/src/object/core.rs](crates/vm/src/object/core.rs)
- [crates/vm/src/object/traverse_object.rs](crates/vm/src/object/traverse_object.rs)
- [crates/vm/src/signal.rs](crates/vm/src/signal.rs)
- [crates/vm/src/stdlib/nt.rs](crates/vm/src/stdlib/nt.rs)
- [crates/vm/src/stdlib/os.rs](crates/vm/src/stdlib/os.rs)
- [crates/vm/src/stdlib/posix.rs](crates/vm/src/stdlib/posix.rs)
- [crates/vm/src/stdlib/time.rs](crates/vm/src/stdlib/time.rs)
- [crates/vm/src/types/slot.rs](crates/vm/src/types/slot.rs)
- [crates/vm/src/types/slot_defs.rs](crates/vm/src/types/slot_defs.rs)
- [crates/vm/src/vm/interpreter.rs](crates/vm/src/vm/interpreter.rs)
- [crates/vm/src/vm/mod.rs](crates/vm/src/vm/mod.rs)
- [crates/vm/src/vm/thread.rs](crates/vm/src/vm/thread.rs)

</details>



The Core Virtual Machine (VM) is the central execution engine of RustPython. It is responsible for executing Python bytecode, managing execution frames, handling exceptions, and coordinating the runtime environment.

For details on the execution loop and internal structures, see [VM Architecture and Execution](#3.1).

## Architecture Overview

The VM is centered around the `VirtualMachine` struct, which maintains the state of the interpreter and coordinates all runtime operations.

```mermaid
classDiagram
    class VirtualMachine {
        +builtins: PyRef<PyModule>
        +sys_module: PyRef<PyModule>
        +ctx: PyRc<Context>
        +frames: RefCell<Vec<FramePtr>>
        +datastack: UnsafeCell<DataStack>
        +exceptions: RefCell<ExceptionStack>
        +import_func: PyObjectRef
        +state: PyRc<PyGlobalState>
        +recursion_limit: Cell<usize>
    }

    class PyGlobalState {
        +settings: Settings
        +module_inits: StdlibMap
        +frozen: HashMap<str, FrozenModule>
        +hash_secret: HashSecret
        +codec_registry: CodecsRegistry
    }

    class Context {
        +types: TypeZoo
        +exceptions: ExceptionZoo
        +new_int(i): PyIntRef
        +new_str(s): PyStrRef
    }

    class Frame {
        +code: PyRef<PyCode>
        +localsplus: LocalsPlus
        +globals: PyDictRef
        +builtins: PyDictRef
        +lasti: AtomicCell<u32>
    }

    VirtualMachine *-- Context : "ctx"
    VirtualMachine *-- PyGlobalState : "state"
    VirtualMachine o-- Frame : "frames stack"
```
Sources: [crates/vm/src/vm/mod.rs:69-104](), [crates/vm/src/frame.rs:97-119]()

The `VirtualMachine` manages several key subsystems:
1.  **Context (`ctx`)**: A thread-safe container for built-in types and the object "genesis" state [crates/vm/src/vm/mod.rs:72]().
2.  **Frame Stack**: A `RefCell` containing `FramePtr` objects that track the current execution depth [crates/vm/src/vm/mod.rs:73]().
3.  **Data Stack**: A specialized `DataStack` for bump-allocating frame-local data to improve performance [crates/vm/src/vm/mod.rs:76]().
4.  **Global State**: Shared state across multiple VM instances (if applicable), including settings and the codec registry [crates/vm/src/vm/mod.rs:88]().

## Subsystem Overviews

### VM Architecture and Execution
The VM utilizes a stack-based bytecode interpreter. Execution occurs within a `Frame`, which holds the bytecode (`PyCode`), local variables, and the evaluation stack. RustPython uses a "LocalsPlus" model where local variables, cell variables, and the value stack are stored in a contiguous memory block for efficiency.

For details, see [VM Architecture and Execution](#3.1).

### Configuration and Settings
The VM's behavior is highly configurable via the `Settings` and `PyConfig` structs. These control aspects like optimization levels, import paths (`sys.path`), and whether to use a frozen standard library.

For details, see [Configuration and Settings](#3.2).

### Exception Handling
RustPython implements a full Python exception hierarchy. The VM manages an `ExceptionStack` to handle `try-except` blocks and `ExceptionGroup` propagation. Tracebacks are generated dynamically as exceptions unwind the frame stack.

For details, see [Exception Handling](#3.3).

### Scope and Symbol Tables
Before execution, the compiler performs scope analysis to determine variable lifetimes (local, global, or closure-bound). The VM uses this information to manage `Scope` objects and `SymbolTable` resolutions during runtime.

For details, see [Scope and Symbol Tables](#3.4).

## Initialization and Lifecycle

The VM lifecycle is managed through the `Interpreter` and `InterpreterBuilder` structs.

```mermaid
sequenceDiagram
    participant App as Application
    participant Builder as InterpreterBuilder
    participant VM as VirtualMachine
    
    App->>Builder: new()
    Builder->>Builder: set_settings(Settings)
    Builder->>VM: init()
    Note over VM: setup_builtins()
    Note over VM: setup_sys()
    VM->>VM: initialize_importlib()
    App->>VM: run_code_obj(code, scope)
```
Sources: [crates/vm/src/vm/interpreter.rs:57-110](), [crates/vm/src/vm/mod.rs:89-104]()

## Core Components Table

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `VirtualMachine` | Central coordinator of the runtime | [crates/vm/src/vm/mod.rs:69]() |
| `Context` | Holds references to all built-in types (int, str, etc.) | [crates/vm/src/vm/context.rs:1]() |
| `Frame` | Represents a single Python execution context | [crates/vm/src/frame.rs:97]() |
| `PyType` | Implementation of the Python `type` object and MRO | [crates/vm/src/builtins/type.rs:46]() |
| `PyFunction` | Represents a Python function with globals and closures | [crates/vm/src/builtins/function.rs:66]() |

## Performance Mechanisms

- **Type Caching**: The VM employs a `TYPE_CACHE` (MRO cache) to speed up attribute lookups using version tags [crates/vm/src/builtins/type.rs:168-173]().
- **Trashcan**: To prevent stack overflows during deallocation of deeply nested structures, a "trashcan" mechanism defers recursive drops [crates/vm/src/object/core.rs:88-154]().
- **Stop-The-World (STW)**: For thread-safety during sensitive operations (like `fork()`), the VM can pause all running threads [crates/vm/src/vm/mod.rs:142-174]().

Sources: [crates/vm/src/builtins/type.rs:55-62](), [crates/vm/src/object/core.rs:158-180]()

---

