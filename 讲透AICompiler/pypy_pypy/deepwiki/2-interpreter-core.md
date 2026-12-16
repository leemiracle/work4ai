<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · page 2 Interpreter Core · fetched 2026-11-17 -->

# Interpreter Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/config/pypyoption.py](pypy/config/pypyoption.py)
- [pypy/config/test/test_pypyoption.py](pypy/config/test/test_pypyoption.py)
- [pypy/interpreter/baseobjspace.py](pypy/interpreter/baseobjspace.py)
- [pypy/interpreter/error.py](pypy/interpreter/error.py)
- [pypy/interpreter/executioncontext.py](pypy/interpreter/executioncontext.py)
- [pypy/interpreter/function.py](pypy/interpreter/function.py)
- [pypy/interpreter/gateway.py](pypy/interpreter/gateway.py)
- [pypy/interpreter/generator.py](pypy/interpreter/generator.py)
- [pypy/interpreter/pycode.py](pypy/interpreter/pycode.py)
- [pypy/interpreter/pyframe.py](pypy/interpreter/pyframe.py)
- [pypy/interpreter/pyopcode.py](pypy/interpreter/pyopcode.py)
- [pypy/interpreter/pytraceback.py](pypy/interpreter/pytraceback.py)
- [pypy/interpreter/test/apptest_function.py](pypy/interpreter/test/apptest_function.py)
- [pypy/interpreter/test/apptest_generator.py](pypy/interpreter/test/apptest_generator.py)
- [pypy/interpreter/test/test_error.py](pypy/interpreter/test/test_error.py)
- [pypy/interpreter/test/test_executioncontext.py](pypy/interpreter/test/test_executioncontext.py)
- [pypy/interpreter/test/test_function.py](pypy/interpreter/test/test_function.py)
- [pypy/interpreter/test/test_gateway.py](pypy/interpreter/test/test_gateway.py)
- [pypy/interpreter/test/test_generator.py](pypy/interpreter/test/test_generator.py)
- [pypy/interpreter/test/test_interpreter.py](pypy/interpreter/test/test_interpreter.py)
- [pypy/interpreter/test/test_typedef.py](pypy/interpreter/test/test_typedef.py)
- [pypy/interpreter/typedef.py](pypy/interpreter/typedef.py)
- [pypy/objspace/descroperation.py](pypy/objspace/descroperation.py)
- [pypy/objspace/std/benchmark/bench_dict.py](pypy/objspace/std/benchmark/bench_dict.py)
- [pypy/objspace/std/identitydict.py](pypy/objspace/std/identitydict.py)
- [pypy/objspace/std/listobject.py](pypy/objspace/std/listobject.py)
- [pypy/objspace/std/objectobject.py](pypy/objspace/std/objectobject.py)
- [pypy/objspace/std/objspace.py](pypy/objspace/std/objspace.py)
- [pypy/objspace/std/test/apptest_userobject.py](pypy/objspace/std/test/apptest_userobject.py)
- [pypy/objspace/std/test/test_identitydict.py](pypy/objspace/std/test/test_identitydict.py)
- [pypy/objspace/std/test/test_identityset.py](pypy/objspace/std/test/test_identityset.py)
- [pypy/objspace/std/test/test_listobject.py](pypy/objspace/std/test/test_listobject.py)
- [pypy/objspace/std/test/test_liststrategies.py](pypy/objspace/std/test/test_liststrategies.py)
- [pypy/objspace/std/test/test_obj.py](pypy/objspace/std/test/test_obj.py)
- [pypy/objspace/std/test/test_typeobject.py](pypy/objspace/std/test/test_typeobject.py)
- [pypy/objspace/std/test/test_userobject.py](pypy/objspace/std/test/test_userobject.py)
- [pypy/objspace/std/test/test_versionedtype.py](pypy/objspace/std/test/test_versionedtype.py)
- [pypy/objspace/std/transparent.py](pypy/objspace/std/transparent.py)
- [pypy/objspace/std/typeobject.py](pypy/objspace/std/typeobject.py)
- [pypy/objspace/std/util.py](pypy/objspace/std/util.py)
- [pypy/objspace/test/apptest_descriptor.py](pypy/objspace/test/apptest_descriptor.py)
- [pypy/objspace/test/test_descroperation.py](pypy/objspace/test/test_descroperation.py)

</details>



## Purpose and Scope

The Interpreter Core is the central component of PyPy's Python implementation, responsible for managing Python's object model, type system, and bytecode execution. This page provides an overview of the core architecture and its primary components. For detailed information about specific subsystems:

- Object space and type system details: see [Object Space and Type System](#2.1)
- Bytecode execution and frame management: see [Execution Model](#2.2)  
- Built-in type implementations with storage optimization: see [Built-in Type Implementations](#2.3)

The interpreter core sits between application-level Python code and the underlying RPython implementation, providing the semantic foundation for Python execution.

## Core Architecture Components

```mermaid
graph TB
    subgraph "Application Level"
        AppCode["Python Source Code"]
    end
    
    subgraph "Interpreter Core"
        ObjSpace["ObjSpace<br/>baseobjspace.py<br/>Object factory & operations"]
        W_Root["W_Root<br/>baseobjspace.py<br/>Base class for wrapped objects"]
        TypeSystem["Type System<br/>W_TypeObject (typeobject.py)<br/>TypeDef (typedef.py)"]
        PyCode["PyCode<br/>pycode.py<br/>Code object representation"]
        PyFrame["PyFrame<br/>pyframe.py<br/>Execution frame"]
        ExecContext["ExecutionContext<br/>executioncontext.py<br/>Thread state management"]
        Gateway["Gateway<br/>gateway.py<br/>App-level ↔ Interp-level bridge"]
    end
    
    subgraph "RPython Layer"
        RPython["RPython Implementation"]
    end
    
    AppCode --> Gateway
    Gateway --> ObjSpace
    ObjSpace --> W_Root
    ObjSpace --> TypeSystem
    ObjSpace --> PyCode
    PyCode --> PyFrame
    PyFrame --> ExecContext
    TypeSystem --> W_Root
    ExecContext --> ObjSpace
    PyFrame --> ObjSpace
    ObjSpace --> RPython
```

**Sources:** [pypy/interpreter/baseobjspace.py](), [pypy/objspace/std/objspace.py](), [pypy/objspace/std/typeobject.py](), [pypy/interpreter/pyframe.py](), [pypy/interpreter/pycode.py](), [pypy/interpreter/executioncontext.py](), [pypy/interpreter/gateway.py]()

The core architecture consists of several interrelated components that work together to implement Python semantics. The `ObjSpace` serves as the central factory and operations dispatcher, while `W_Root` defines the base interface for all Python objects at the interpreter level.

## Object Space (ObjSpace)

The `ObjSpace` is PyPy's abstraction layer that defines all operations that can be performed on Python objects. It serves as both a factory for creating wrapped objects and a dispatcher for operations.

**Key Classes:**
- `ObjSpace` [pypy/interpreter/baseobjspace.py:436-1048]()
- `StdObjSpace` [pypy/objspace/std/objspace.py:38-730]()

**Primary Responsibilities:**

| Responsibility | Examples | Methods |
|---------------|----------|---------|
| Object creation | Creating integers, strings, lists | `newint()`, `newtext()`, `newlist()` |
| Type operations | Getting object types, type checking | `type()`, `isinstance_w()`, `issubtype()` |
| Attribute access | Getting/setting attributes | `getattr()`, `setattr()`, `delattr()` |
| Operations | Arithmetic, comparison, iteration | `add()`, `eq()`, `iter()`, `next()` |
| Special support | Unwrapping, exception handling | `unwrap()`, `exception_match()` |

The `ObjSpace` maintains critical state including:
- `builtin_modules`: Dictionary of built-in module objects [pypy/interpreter/baseobjspace.py:455]()
- `interned_strings`: Cache for string interning [pypy/interpreter/baseobjspace.py:458]()
- `actionflag`: Signal mechanism for async events [pypy/interpreter/baseobjspace.py:459]()
- `threadlocals`: Thread-local storage [pypy/interpreter/baseobjspace.py:446]()

For detailed coverage of object space operations and the type system, see [Object Space and Type System](#2.1).

**Sources:** [pypy/interpreter/baseobjspace.py:436-1048](), [pypy/objspace/std/objspace.py:38-730]()

## Object Model: W_Root Hierarchy

All Python objects at the interpreter level inherit from `W_Root`, which defines the standard interface that all wrapped objects must support.

```mermaid
graph TB
    W_Root["W_Root<br/>baseobjspace.py:36-390<br/>Base class for all wrapped objects"]
    
    W_IntObject["W_IntObject<br/>Integer wrapper"]
    W_FloatObject["W_FloatObject<br/>Float wrapper"]
    W_UnicodeObject["W_UnicodeObject<br/>Unicode string wrapper"]
    W_BytesObject["W_BytesObject<br/>Bytes wrapper"]
    W_ListObject["W_ListObject<br/>List wrapper"]
    W_DictMultiObject["W_DictMultiObject<br/>Dict wrapper"]
    W_TypeObject["W_TypeObject<br/>Type wrapper"]
    
    W_Root --> W_IntObject
    W_Root --> W_FloatObject
    W_Root --> W_UnicodeObject
    W_Root --> W_BytesObject
    W_Root --> W_ListObject
    W_Root --> W_DictMultiObject
    W_Root --> W_TypeObject
```

**Core W_Root Methods:**

| Method Category | Key Methods | Purpose |
|----------------|-------------|---------|
| Type & Class | `getclass()`, `setclass()` | Type introspection and modification |
| Dictionary | `getdict()`, `setdict()`, `getdictvalue()` | Instance dictionary access |
| Unwrapping | `int_w()`, `float_w()`, `str_w()`, `utf8_w()` | Convert to interpreter-level types |
| Slots | `getslotvalue()`, `setslotvalue()` | Access to type-defined slots |
| Weakrefs | `getweakref()`, `setweakref()` | Weak reference support |
| Finalization | `_finalize_()`, `register_finalizer()` | Cleanup on object destruction |
| Buffer Protocol | `buffer_w()`, `readbuf_w()` | Buffer interface support |

The `W_Root` class is intentionally minimal, with most methods raising errors by default. Concrete subclasses override these methods to provide specific behavior [pypy/interpreter/baseobjspace.py:36-390]().

**Sources:** [pypy/interpreter/baseobjspace.py:36-390](), [pypy/objspace/std/objspace.py:38-125]()

## Type System

PyPy implements Python's type system using two parallel structures: `TypeDef` (static definition) and `W_TypeObject` (runtime representation).

```mermaid
graph LR
    subgraph "Static Layer"
        TypeDef["TypeDef<br/>typedef.py:15-112<br/>Static type definition"]
    end
    
    subgraph "Runtime Layer"
        W_TypeObject["W_TypeObject<br/>typeobject.py:137-1200<br/>Runtime type object"]
        VersionTag["VersionTag<br/>typeobject.py:68-69<br/>Invalidation tracking"]
        MethodCache["MethodCache<br/>typeobject.py:71-96<br/>Lookup optimization"]
    end
    
    TypeDef --> W_TypeObject
    W_TypeObject --> VersionTag
    W_TypeObject --> MethodCache
```

**TypeDef Structure** [pypy/interpreter/typedef.py:15-112]():
- Defines type name, base classes, and attributes
- Specifies `__dict__`, `__weakref__` support
- Holds app-level and interp-level method definitions
- Uses `interp2app` and `GetSetProperty` for descriptors

**W_TypeObject Features** [pypy/objspace/std/typeobject.py:137-1200]():
- **Version Tags**: Track type mutations for JIT optimization [pypy/objspace/std/typeobject.py:140-142]()
- **Method Cache**: Fast method lookup using version tags [pypy/objspace/std/typeobject.py:459-509]()
- **MRO Computation**: C3 linearization for method resolution [pypy/objspace/std/typeobject.py:339-340]()
- **Layout Management**: Instance memory layout tracking [pypy/objspace/std/typeobject.py:103-130]()

See [Object Space and Type System](#2.1) for comprehensive type system documentation.

**Sources:** [pypy/interpreter/typedef.py:15-112](), [pypy/objspace/std/typeobject.py:137-1200]()

## Execution Engine

The execution engine is responsible for running Python bytecode through a stack-based virtual machine.

```mermaid
graph TB
    PyCode["PyCode<br/>pycode.py:56-450<br/>Code object<br/>co_code, co_consts, co_names"]
    PyFrame["PyFrame<br/>pyframe.py:46-580<br/>Execution frame<br/>locals_cells_stack_w, valuestackdepth"]
    Bytecode["Bytecode Dispatch<br/>pyopcode.py:146-600<br/>dispatch_bytecode()"]
    Operations["Operation Handlers<br/>pyopcode.py:600+<br/>LOAD_FAST, CALL_FUNCTION, etc"]
    
    PyCode -->|"createframe()"| PyFrame
    PyFrame -->|"execute_frame()"| Bytecode
    Bytecode -->|"handle opcode"| Operations
    Operations -->|"next instruction"| Bytecode
```

**PyCode** [pypy/interpreter/pycode.py:56-450]() represents a compiled code object with:
- `co_code`: Bytecode string
- `co_consts_w`: List of wrapped constants
- `co_names_w`: List of name references
- `co_varnames`, `co_cellvars`, `co_freevars`: Variable tracking
- `_signature`: Argument signature information

**PyFrame** [pypy/interpreter/pyframe.py:46-580]() maintains execution state:
- `locals_cells_stack_w`: Combined array of locals, cells, and value stack [pypy/interpreter/pyframe.py:106-108]()
- `valuestackdepth`: Current depth of value stack [pypy/interpreter/pyframe.py:78]()
- `lastblock`: Current exception/loop block [pypy/interpreter/pyframe.py:79]()
- `last_instr`: Program counter [pypy/interpreter/pyframe.py:69]()

**Bytecode Dispatch** [pypy/interpreter/pyopcode.py:146-600]():
The `dispatch_bytecode()` method implements a large switch-like structure that decodes and executes bytecode instructions. Each opcode has a corresponding handler method (e.g., `LOAD_FAST`, `BINARY_ADD`, `CALL_FUNCTION`).

See [Execution Model](#2.2) for detailed coverage of bytecode execution, frame management, and the value/block stack.

**Sources:** [pypy/interpreter/pycode.py:56-450](), [pypy/interpreter/pyframe.py:46-580](), [pypy/interpreter/pyopcode.py:50-600]()

## Gateway Layer

The gateway layer provides the bridge between application-level Python code (app-level) and interpreter-level RPython code (interp-level).

```mermaid
graph LR
    subgraph "App-Level Space"
        AppFunc["Python Function<br/>User code"]
        AppObj["Python Objects<br/>w_obj instances"]
    end
    
    subgraph "Gateway"
        interp2app["interp2app<br/>gateway.py<br/>Exposes interp function to app-level"]
        app2interp["app2interp<br/>gateway.py<br/>Embeds app function in interp-level"]
        BuiltinCode["BuiltinCode<br/>gateway.py:700+<br/>Wrapper for interp functions"]
        UnwrapSpec["unwrap_spec<br/>gateway.py:59-104<br/>Type conversion specification"]
    end
    
    subgraph "Interp-Level Space"
        InterpFunc["RPython Function<br/>Implementation"]
        W_Root_Objects["W_Root Objects<br/>Wrapped values"]
    end
    
    AppFunc -->|"call"| interp2app
    interp2app --> BuiltinCode
    BuiltinCode --> UnwrapSpec
    UnwrapSpec --> InterpFunc
    
    InterpFunc --> app2interp
    app2interp --> AppFunc
    
    AppObj <--> W_Root_Objects
```

**Key Gateway Components:**

**`interp2app`** [pypy/interpreter/gateway.py](): Decorator that exposes an interpreter-level function as an application-level callable. Uses `unwrap_spec` to specify argument types and automatic unwrapping.

```python
# Example from code:
@unwrap_spec(w_obj=W_Root, name='text')
def some_interp_function(space, w_obj, name):
    # Called from app-level, receives unwrapped 'name'
```

**`BuiltinCode`** [pypy/interpreter/gateway.py:700+](): Represents built-in functions that can be called with `Arguments` objects. Handles signature checking and argument unwrapping based on `unwrap_spec`.

**`unwrap_spec`**: Specifies how to convert wrapped app-level arguments to interp-level types:
- `ObjSpace`: Pass the space object
- `W_Root`: Pass wrapped object as-is
- `'text'`, `'bytes'`, `'int'`: Unwrap to string/bytes/int
- `Arguments`: Pass the full Arguments object
- `'args_w'`: Unwrap to list of wrapped arguments

**Sources:** [pypy/interpreter/gateway.py:1-600]()

## ExecutionContext

The `ExecutionContext` manages thread-local interpreter state, including the call stack, tracing, and profiling.

**Key Attributes** [pypy/interpreter/executioncontext.py:31-43]():

| Attribute | Type | Purpose |
|-----------|------|---------|
| `topframeref` | `vref` | Virtual reference to top frame |
| `w_tracefunc` | `W_Root` | Trace function (for debugging) |
| `profilefunc` | function | Profile function |
| `compiler` | `PythonAstCompiler` | Bytecode compiler instance |
| `w_async_exception_type` | `W_Root` | Pending async exception |

**Critical Methods:**

- `enter(frame)` [pypy/interpreter/executioncontext.py:72-76](): Push a frame onto the call stack
- `leave(frame, w_exitvalue, got_exception)` [pypy/interpreter/executioncontext.py:78-96](): Pop a frame and handle cleanup
- `bytecode_trace(frame)` [pypy/interpreter/executioncontext.py:145-152](): Called before each bytecode (for tracing/signals)
- `call_trace(frame)` / `return_trace(frame, w_retval)` [pypy/interpreter/executioncontext.py:132-142](): Function call tracing

The `ExecutionContext` is retrieved via `space.getexecutioncontext()` and is stored in thread-local storage [pypy/interpreter/baseobjspace.py:720-749]().

**Sources:** [pypy/interpreter/executioncontext.py:17-260](), [pypy/interpreter/baseobjspace.py:720-749]()

## Error Handling

PyPy uses `OperationError` to represent exceptions that should be propagated to the application level.

```mermaid
graph TB
    InterpCode["Interpreter Code<br/>RPython functions"]
    OperationError["OperationError<br/>error.py:20-200<br/>w_type, _w_value, _application_traceback"]
    AppLevel["Application Level<br/>Python exception"]
    
    InterpCode -->|"raise OperationError"| OperationError
    OperationError -->|"propagated to"| AppLevel
```

**OperationError Structure** [pypy/interpreter/error.py:20-200]():
- `w_type`: Wrapped exception type
- `_w_value`: Wrapped exception value
- `_application_traceback`: Chain of `PyTraceback` objects

**Common Patterns:**
- `oefmt(space.w_TypeError, "message %s", arg)`: Format and raise exception [pypy/interpreter/error.py:265-350]()
- `operr.match(space, space.w_KeyError)`: Check exception type [pypy/interpreter/error.py:51-53]()
- `operr.normalize_exception(space)`: Ensure exception is properly normalized [pypy/interpreter/error.py:415-450]()

**Sources:** [pypy/interpreter/error.py:20-500]()

## Interaction Flow: Code Execution

```mermaid
sequenceDiagram
    participant User as "Python Code"
    participant Compiler as "PythonAstCompiler"
    participant PyCode as "PyCode"
    participant ObjSpace as "ObjSpace"
    participant PyFrame as "PyFrame"
    participant ExecContext as "ExecutionContext"
    
    User->>Compiler: "def func(): return 42"
    Compiler->>PyCode: create PyCode object
    User->>ObjSpace: "func()"
    ObjSpace->>PyFrame: createframe(code, globals)
    PyFrame->>ExecContext: enter(frame)
    ExecContext->>PyFrame: execute_frame()
    loop Bytecode Execution
        PyFrame->>PyFrame: dispatch_bytecode()
        PyFrame->>ExecContext: bytecode_trace()
        PyFrame->>PyFrame: handle opcode
    end
    PyFrame->>ExecContext: leave(frame, result)
    PyFrame-->>ObjSpace: w_result
    ObjSpace-->>User: 42
```

**Sources:** [pypy/interpreter/pycode.py](), [pypy/interpreter/pyframe.py](), [pypy/interpreter/executioncontext.py](), [pypy/interpreter/baseobjspace.py]()

---

The Interpreter Core forms the foundation of PyPy's Python implementation, coordinating object management, type operations, and bytecode execution. The modular design with clear separation between the object space, type system, and execution engine enables both flexibility and optimization opportunities for the JIT compiler.

---

