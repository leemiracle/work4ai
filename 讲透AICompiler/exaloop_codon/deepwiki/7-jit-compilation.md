<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · page 7 JIT Compilation · fetched 2026-11-17 -->

# JIT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/compiler/jit.cpp](codon/compiler/jit.cpp)
- [codon/compiler/jit.h](codon/compiler/jit.h)

</details>



The JIT (Just-In-Time) compilation system enables dynamic code execution in Codon, allowing code to be compiled and executed at runtime. This system is primarily used for interactive environments like REPL (Read-Eval-Print Loop) and Jupyter notebooks, as well as for Python integration where Codon functions are called from Python code.

For information about the overall compilation pipeline, see [Compilation Pipeline](#1.2). For details about LLVM IR generation and code generation output formats, see [Compiler Backend](#6).

## Overview

The JIT system reuses Codon's standard compilation pipeline (parsing, type checking, IR generation, optimization, and LLVM code generation) but operates in an incremental mode where code is compiled and executed in fragments. The system maintains compilation state across multiple execution requests and supports rollback for error recovery.

**Key Features:**
- Incremental compilation of code fragments
- State checkpoint and rollback mechanism
- Python interoperability with automatic wrapper generation
- Forgetful mode for isolated execution contexts
- LLVM ORC (On-Request Compilation) JIT engine integration

Sources: [codon/compiler/jit.h:1-109](), [codon/compiler/jit.cpp:1-422]()

## JIT Class Architecture

The `JIT` class [codon/compiler/jit.h:44-105]() serves as the primary interface for JIT compilation. It encapsulates a `Compiler` instance configured in `Mode::JIT`, an `Engine` for LLVM JIT execution, and a `PythonData` structure for Python integration support.

### JIT Class Diagram

```mermaid
graph TB
    JIT["JIT Class"]
    Compiler["Compiler<br/>(Mode::JIT)"]
    Engine["Engine<br/>(LLVM ORC JIT)"]
    PythonData["PythonData<br/>(Python integration)"]
    
    JIT -->|"owns"| Compiler
    JIT -->|"owns"| Engine
    JIT -->|"owns"| PythonData
    
    Compiler -->|"getCache()"| Cache["ast::Cache"]
    Compiler -->|"getModule()"| Module["ir::Module"]
    Compiler -->|"getPassManager()"| PassMgr["PassManager"]
    Compiler -->|"getLLVMVisitor()"| LLVMVis["LLVMVisitor"]
    
    PythonData -->|"contains"| CObjType["cobj Type<br/>(Ptr[byte])"]
    PythonData -->|"caches"| WrapperCache["Wrapper Function Cache<br/>Map[string, ir::Func*]"]
    
    Engine -->|"addModule()"| LLVMModule["LLVM Module"]
    Engine -->|"lookup()"| Symbol["Function Symbol"]
```

Sources: [codon/compiler/jit.h:44-76](), [codon/compiler/jit.cpp:25-36]()

### JIT Initialization

The `init()` method [codon/compiler/jit.cpp:50-86]() initializes the JIT environment by:

1. Setting up forgetful mode if requested (isolates filesystem access)
2. Marking the cache as JIT mode (`cache->isJit = true`)
3. Type-checking an empty suite to initialize the type system
4. Translating to IR and generating a `main()` function
5. Running IR optimization passes
6. Generating LLVM IR via `LLVMVisitor`
7. Adding the LLVM module to the `Engine`
8. Looking up and executing the `main()` function to initialize runtime

| Initialization Step | Purpose |
|---------------------|---------|
| Forgetful Mode Setup | Creates `ResourceFilesystem` with `allowExternal=false` to restrict imports |
| Type Checking | Initializes type context with empty suite |
| Translation | Creates initial IR module with `main()` function |
| Optimization | Runs standard IR optimization passes |
| LLVM Code Gen | Generates LLVM IR and adds to JIT engine |
| Main Execution | Initializes Codon runtime (GC, exceptions, etc.) |

Sources: [codon/compiler/jit.cpp:50-86]()

## Compilation Process

The JIT compilation process involves multiple stages, each handling different aspects of transforming source code into executable machine code.

### Compilation Flow Diagram

```mermaid
flowchart TB
    subgraph "Compile Code String"
        Code["Source Code String"]
        Parse["ast::parseCode()"]
        Scope["ScopingVisitor::apply()"]
        Typecheck["TypecheckVisitor::apply()"]
        Translate["TranslateVisitor::apply()"]
        
        Code --> Parse
        Parse --> Scope
        Scope --> Typecheck
        Typecheck --> Translate
        Translate --> IRFunc["ir::Func*"]
    end
    
    subgraph "Compile IR Function"
        IRFunc --> PassMgr["PassManager::run()"]
        PassMgr --> LLVMVis["LLVMVisitor::takeModule()"]
        LLVMVis --> LLVMModule["LLVM Module + Context"]
        LLVMModule --> EngineAdd["Engine::addModule()"]
    end
    
    subgraph "Execute"
        EngineAdd --> Lookup["Engine::lookup()"]
        Lookup --> FuncPtr["Function Pointer"]
        FuncPtr --> Call["Execute Function"]
        Call --> Output["Captured Output"]
    end
    
    subgraph "Error Handling"
        Parse -.error.-> Rollback["JITState::undo()"]
        Scope -.error.-> Rollback
        Typecheck -.error.-> Rollback
        Call -.exception.-> JITError["runtime::JITError"]
        JITError --> HandleError["handleJITError()"]
    end
```

Sources: [codon/compiler/jit.cpp:147-251]()

### Code String Compilation

The `compile(const std::string &code, const std::string &file, int line)` method [codon/compiler/jit.cpp:147-200]() compiles a code string through the following steps:

1. **Create JITState checkpoint** for potential rollback [codon/compiler/jit.cpp:152]()
2. **Parse code** using `ast::parseCode()` [codon/compiler/jit.cpp:155-159]()
3. **Wrap final expression** for REPL display by transforming the last `ExprStmt` into `_jit_display(expr, mode)` [codon/compiler/jit.cpp:162-172]()
4. **Apply scoping** via `ScopingVisitor` [codon/compiler/jit.cpp:174-175]()
5. **Type check** via `TypecheckVisitor` [codon/compiler/jit.cpp:176]()
6. **Realize pending functions** by adding newly realized generic instantiations [codon/compiler/jit.cpp:183-190]()
7. **Translate to IR** via `TranslateVisitor` [codon/compiler/jit.cpp:191]()
8. **Increment JIT cell counter** for tracking execution order [codon/compiler/jit.cpp:192]()

If any step throws a `ParserException`, the state is rolled back via `JITState::undo()` [codon/compiler/jit.cpp:195-199]().

Sources: [codon/compiler/jit.cpp:147-200]()

### IR Function Compilation

The `compile(const ir::Func *input, llvm::orc::ResourceTrackerSP rt)` method [codon/compiler/jit.cpp:88-107]() takes an IR function and compiles it to machine code:

1. **IR Optimization** - Runs `PassManager::run()` on the module [codon/compiler/jit.cpp:94]()
2. **LLVM Code Generation** - Generates LLVM IR via `LLVMVisitor::takeModule()` [codon/compiler/jit.cpp:98]()
3. **JIT Engine Addition** - Adds the LLVM module to the `Engine` [codon/compiler/jit.cpp:102]()

The method uses `Timer` objects to measure performance of each phase. The optional `ResourceTrackerSP` parameter enables cleanup of compiled code.

Sources: [codon/compiler/jit.cpp:88-107]()

### Execution Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `address()` | Compiles function and returns its address | `llvm::Expected<void*>` |
| `run()` | Executes compiled function and captures output | `llvm::Expected<std::string>` |
| `execute()` | Compiles code string and executes it | `llvm::Expected<std::string>` |
| `executeSafe()` | Safe wrapper returning `JITResult` | `JITResult` |

The `execute()` method [codon/compiler/jit.cpp:230-251]() combines compilation and execution, optionally creating a `JITState` checkpoint in forgetful mode. The `run()` method [codon/compiler/jit.cpp:215-228]() catches `runtime::JITError` exceptions and converts them to LLVM errors with backtrace information.

Sources: [codon/compiler/jit.cpp:202-251](), [codon/compiler/jit.h:82-89]()

## JIT State Management

The `JITState` class [codon/compiler/jit.h:26-42]() provides checkpoint and rollback capabilities for JIT compilation. This is essential for error recovery in interactive environments where a failed compilation should not corrupt the state.

### State Management Diagram

```mermaid
graph TB
    subgraph "JITState Structure"
        JITState["JITState"]
        CachePtr["cache: ast::Cache*"]
        Forgetful["forgetful: bool"]
        
        BCache["bCache: ast::Cache"]
        MainCtx["mainCtx: TypeContext"]
        StdlibCtx["stdlibCtx: TypeContext"]
        TypeCtx["typeCtx: TypeContext"]
        TranslateCtx["translateCtx: TranslateContext"]
        
        JITState -->|"references"| CachePtr
        JITState -->|"flag"| Forgetful
        JITState -->|"backup"| BCache
        JITState -->|"backup"| MainCtx
        JITState -->|"backup"| StdlibCtx
        JITState -->|"backup"| TypeCtx
        JITState -->|"backup"| TranslateCtx
    end
    
    subgraph "Undo Process"
        UndoCall["undo()"]
        CheckForgetful{{"forgetful?"}}
        UndoIR["undoUnusedIR()"]
        RestoreState["Restore all contexts"]
        CleanRealizations["cleanUpRealizations()"]
        
        UndoCall --> CheckForgetful
        CheckForgetful -->|"No"| UndoIR
        CheckForgetful -->|"Yes"| RestoreState
        UndoIR --> RestoreState
        RestoreState --> CheckForgetful
        CheckForgetful -->|"Yes"| CleanRealizations
    end
```

Sources: [codon/compiler/jit.h:26-42](), [codon/compiler/jit.cpp:109-145]()

### State Checkpointing

The `JITState` constructor [codon/compiler/jit.cpp:109-113]() creates snapshots of:

- `ast::Cache` - Global compilation cache
- `TypeContext` for main import
- `TypeContext` for stdlib import  
- Global `TypeContext`
- `TranslateContext` for code generation

These snapshots are stored by value, enabling complete restoration on error.

Sources: [codon/compiler/jit.cpp:109-113]()

### State Rollback

The `undo()` method [codon/compiler/jit.cpp:115-127]() rolls back state by:

1. **Cleaning unused IR nodes** (non-forgetful mode) - Removes IR functions that were created but not present in the backup snapshot [codon/compiler/jit.cpp:116-117](), [codon/compiler/jit.cpp:129-140]()
2. **Restoring cache and contexts** - Overwrites current state with backup snapshots [codon/compiler/jit.cpp:119-123]()
3. **Cleaning realizations** (forgetful mode) - Additional cleanup for isolated execution [codon/compiler/jit.cpp:125-126](), [codon/compiler/jit.cpp:142-145]()

The `undoUnusedIR()` method [codon/compiler/jit.cpp:129-140]() specifically removes IR functions that were added during the failed compilation attempt but don't exist in the backup state. This prevents the IR module from accumulating partially-compiled functions.

Sources: [codon/compiler/jit.cpp:115-145]()

### Forgetful Mode

Forgetful mode is enabled by passing `forgetful=true` to `init()` [codon/compiler/jit.cpp:51-56]() or `execute()` [codon/compiler/jit.cpp:237-238](). In this mode:

- A `ResourceFilesystem` with `allowExternal=false` restricts imports to only embedded stdlib [codon/compiler/jit.cpp:53-55]()
- State is checkpointed before each `execute()` call [codon/compiler/jit.cpp:237-238]()
- State is always rolled back after execution [codon/compiler/jit.cpp:247-248]()
- Realizations are cleaned up to prevent accumulation [codon/compiler/jit.cpp:125-126]()

This mode is useful for isolated execution contexts where each code fragment should not affect future compilations.

Sources: [codon/compiler/jit.cpp:51-56](), [codon/compiler/jit.cpp:237-248]()

## Python Integration

The JIT system provides seamless Python interoperability by automatically generating wrapper functions that handle type conversions between Python and Codon.

### Python Wrapper Generation

```mermaid
flowchart LR
    subgraph "Python Call"
        PyCall["Python calls<br/>Codon function"]
        Args["PyTuple args"]
    end
    
    subgraph "Wrapper Cache Lookup"
        BuildKey["buildKey(name, types)"]
        CacheLookup{{"Wrapper<br/>cached?"}}
    end
    
    subgraph "Generate Wrapper"
        GenWrapper["buildPythonWrapper()"]
        WrapperCode["@export def __codon_wrapped__..."]
        CompileWrapper["compile(wrapper_code)"]
        Realize["getOrRealizeFunc()"]
        GetAddr["address(wrapper)"]
    end
    
    subgraph "Execute Wrapper"
        WrapperPtr["PyWrapperFunc* wrap"]
        CallWrapper["(*wrap)(args)"]
        Convert["Convert args:<br/>PyObject* → Codon types"]
        CallTarget["Call original<br/>Codon function"]
        ConvertResult["Convert result:<br/>Codon → PyObject*"]
        Result["Return PyObject*"]
    end
    
    PyCall --> Args
    Args --> BuildKey
    BuildKey --> CacheLookup
    CacheLookup -->|"Yes"| WrapperPtr
    CacheLookup -->|"No"| GenWrapper
    GenWrapper --> WrapperCode
    WrapperCode --> CompileWrapper
    CompileWrapper --> Realize
    Realize --> GetAddr
    GetAddr --> WrapperPtr
    WrapperPtr --> CallWrapper
    CallWrapper --> Convert
    Convert --> CallTarget
    CallTarget --> ConvertResult
    ConvertResult --> Result
```

Sources: [codon/compiler/jit.cpp:265-375]()

### PythonData Structure

The `PythonData` structure [codon/compiler/jit.h:46-52]() manages Python integration state:

```cpp
struct PythonData {
    ir::types::Type *cobj;              // Cached cobj type (Ptr[byte])
    std::unordered_map<std::string, ir::Func *> cache;  // Wrapper function cache
    
    PythonData();
    ir::types::Type *getCObjType(ir::Module *M);
};
```

The `cobj` type represents Python's `PyObject*` as `Ptr[byte]` in Codon's type system. The cache maps unique keys (function name + argument types) to compiled wrapper functions, avoiding redundant compilation.

Sources: [codon/compiler/jit.h:46-52](), [codon/compiler/jit.cpp:309-316]()

### Wrapper Function Generation

The `buildPythonWrapper()` function [codon/compiler/jit.cpp:275-306]() generates Codon code for a wrapper:

```python
@export
def __codon_wrapped__<name>_<idx>(args: cobj) -> cobj:
    a0 = <type0>.__from_py__(PyTuple_GetItem(args, 0))
    a1 = <type1>.__from_py__(PyTuple_GetItem(args, 1))
    # ... more arguments
    py0 = pyobj._get_module("<pyModule>")._getattr("<pyVar0>")
    # ... more python variables
    return <name>(a0, a1, ..., py0, ...)__to_py__()
```

This wrapper:
1. Accepts a `cobj` (Python tuple of arguments)
2. Extracts each argument and converts using `Type.__from_py__()`
3. Fetches Python variables from specified module using `pyobj`
4. Calls the original Codon function
5. Converts the result to Python using `__to_py__()`

Sources: [codon/compiler/jit.cpp:275-306]()

### Python Execution Flow

The `executePython()` method [codon/compiler/jit.cpp:328-375]() implements the following flow:

1. **Build cache key** from function name and argument types [codon/compiler/jit.cpp:333]()
2. **Check wrapper cache** [codon/compiler/jit.cpp:335-342]()
   - If cached: Look up symbol in engine and get function pointer
   - If not cached: Generate wrapper code, compile it, realize it, and cache it [codon/compiler/jit.cpp:344-365]()
3. **Execute wrapper** with Python arguments [codon/compiler/jit.cpp:367-369]()
4. **Handle errors** by converting `runtime::JITError` to `JITResult` [codon/compiler/jit.cpp:370-374]()

The method returns a `JITResult` structure [codon/compiler/jit.h:54-61]():

```cpp
struct JITResult {
    void *result;         // Return value (or nullptr on error)
    std::string message;  // Error message (empty on success)
    
    operator bool() const { return message.empty(); }
    static JITResult success(void *result = nullptr);
    static JITResult error(const std::string &message);
};
```

Sources: [codon/compiler/jit.cpp:328-375](), [codon/compiler/jit.h:54-61]()

## Error Handling

The JIT system uses LLVM's `Expected<T>` and `Error` types for error propagation, along with custom error handling for runtime exceptions.

### Error Conversion

The `handleJITError()` method [codon/compiler/jit.cpp:253-263]() converts runtime exceptions to LLVM errors:

```mermaid
graph LR
    JITError["runtime::JITError<br/>thrown by runtime"]
    GetBacktrace["getBacktrace()"]
    PrettyBT["Engine::getPrettyBacktrace()"]
    CreateError["RuntimeErrorInfo<br/>LLVM error"]
    
    JITError --> GetBacktrace
    GetBacktrace --> PrettyBT
    PrettyBT --> CreateError
    
    JITError -->|"includes"| Output["Captured output"]
    JITError -->|"includes"| Type["Exception type"]
    JITError -->|"includes"| Message["Error message"]
    JITError -->|"includes"| Location["File:Line:Col"]
    
    Output --> CreateError
    Type --> CreateError
    Message --> CreateError
    Location --> CreateError
```

The method extracts:
- Captured output before the error
- Exception type name
- Error message
- Source location (file, line, column)
- Backtrace with pretty-printed source locations

Sources: [codon/compiler/jit.cpp:253-263]()

### Error Types

| Error Type | LLVM Type | Usage |
|------------|-----------|-------|
| Parse errors | `error::ParserErrorInfo` | Syntax and type errors during compilation |
| Runtime errors | `error::RuntimeErrorInfo` | Exceptions thrown during execution |

The `compile()` methods return `llvm::Expected<ir::Func*>` or `llvm::Expected<void*>`, while `execute()` returns `llvm::Expected<std::string>`. The safe variants (`executeSafe()`, `executePython()`) return `JITResult` instead.

Sources: [codon/compiler/jit.cpp:195-199](), [codon/compiler/jit.cpp:253-263](), [codon/compiler/jit.h:54-61]()

## C API for External Use

The JIT system exposes a C API [codon/compiler/jit.cpp:380-421]() for integration with other languages (primarily Python via the `codon` Python package).

### C API Functions

```mermaid
graph TB
    subgraph "C API Functions"
        Init["jit_init(char* name)"]
        Exit["jit_exit(void* jit)"]
        ExecPy["jit_execute_python(...)"]
        ExecSafe["jit_execute_safe(...)"]
        GetLib["get_jit_library()"]
    end
    
    subgraph "JIT Lifecycle"
        Init -->|"returns"| JITPtr["void* jit<br/>(opaque pointer)"]
        JITPtr -->|"passed to"| ExecPy
        JITPtr -->|"passed to"| ExecSafe
        JITPtr -->|"passed to"| Exit
    end
    
    subgraph "Return Type"
        ExecPy -->|"returns"| Result1["CJITResult"]
        ExecSafe -->|"returns"| Result2["CJITResult"]
        Result1 -->|"contains"| ResultPtr["void* result"]
        Result1 -->|"contains"| Message["char* message"]
        Result2 -->|"contains"| ResultPtr
        Result2 -->|"contains"| Message
    end
```

Sources: [codon/compiler/jit.cpp:380-421]()

### API Function Signatures

| Function | Purpose | Parameters |
|----------|---------|------------|
| `jit_init()` | Creates and initializes a JIT instance | `char* name` - Program name (argv[0]) |
| `jit_exit()` | Destroys a JIT instance | `void* jit` - JIT instance pointer |
| `jit_execute_python()` | Executes Codon function from Python | `void* jit`, `char* name`, `char** types`, `size_t types_size`, `char* pyModule`, `char** py_vars`, `size_t py_vars_size`, `void* arg`, `uint8_t debug` |
| `jit_execute_safe()` | Executes code string safely | `void* jit`, `char* code`, `char* file`, `int32_t line`, `uint8_t debug` |
| `get_jit_library()` | Returns stdlib library path | None |

The `CJITResult` struct contains:
- `void* result` - Return value on success, `nullptr` on error
- `char* message` - Error message on failure (allocated with `strndup`, caller must free)

Sources: [codon/compiler/jit.cpp:380-421](), [codon/compiler/jit_extern.h]()

### Usage Example

```c
// Initialize JIT
void* jit = jit_init("myprogram");

// Execute code
CJITResult result = jit_execute_safe(jit, "print('Hello, world!')", 
                                     "<stdin>", 1, 0);
if (result.message) {
    fprintf(stderr, "Error: %s\n", result.message);
    free(result.message);
} else {
    // Success
}

// Clean up
jit_exit(jit);
```

The C API is designed for Foreign Function Interface (FFI) usage, particularly from the Python `codon` package which wraps these functions to provide Python integration.

Sources: [codon/compiler/jit.cpp:380-421]()

---

