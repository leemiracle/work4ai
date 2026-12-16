<!-- source: DeepWiki mcp.deepwiki.com · repo numba/numba · page 8 Extension and Integration APIs · fetched 2026-11-19 -->

# Extension and Integration APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer/literal.rst](docs/source/developer/literal.rst)
- [docs/source/extending/entrypoints.rst](docs/source/extending/entrypoints.rst)
- [numba/core/ccallback.py](numba/core/ccallback.py)
- [numba/core/entrypoints.py](numba/core/entrypoints.py)
- [numba/core/extending.py](numba/core/extending.py)
- [numba/core/types/functions.py](numba/core/types/functions.py)
- [numba/core/typing/templates.py](numba/core/typing/templates.py)
- [numba/core/utils.py](numba/core/utils.py)
- [numba/extending.py](numba/extending.py)
- [numba/tests/doc_examples/test_literally_usage.py](numba/tests/doc_examples/test_literally_usage.py)
- [numba/tests/test_entrypoints.py](numba/tests/test_entrypoints.py)
- [numba/tests/test_extending.py](numba/tests/test_extending.py)
- [numba/tests/test_function_type.py](numba/tests/test_function_type.py)
- [numba/tests/test_literal_dispatch.py](numba/tests/test_literal_dispatch.py)

</details>



Numba provides a comprehensive set of APIs to extend its core compilation capabilities. These APIs allow developers to integrate third-party libraries, define how custom Python types are represented in LLVM, and provide optimized implementations for existing Python functions.

## High-Level Extension API

The high-level extension API is primarily centered around decorators that allow Numba to recognize and compile external functions or custom types. The most common tool is the `@overload` decorator, which allows you to provide a Numba-compatible implementation for a function that Numba does not natively support.

### Key Components
*   **`@overload`**: Registers a Numba implementation for a specific Python function. The decorated function (the "typer") receives the Numba types of the arguments and returns a callable (the "implementation") that defines the logic in a way Numba can compile [numba/core/extending.py:63-145]().
*   **`@intrinsic`**: Provides a way to write lower-level LLVM IR generation logic for a function, granting access to the `builder` and `context` [numba/tests/test_extending.py:44-45]().
*   **`@register_jitable`**: Marks a helper function as "jitable," allowing it to be called from both Python and other JIT-compiled functions. It is essentially a wrapper for `@overload` [numba/core/extending.py:148-178]().
*   **`literally`**: A mechanism to force the compiler to treat an argument as a literal value (e.g., a specific integer or string) rather than just a type, enabling specialization based on values [docs/source/developer/literal.rst:10-13](). This is supported by `SentryLiteralArgs` for validation [numba/tests/test_literal_dispatch.py:10-12]().

### Extension Mapping: Code to Logic
The following diagram illustrates how the `@overload` system bridges Python function calls to Numba-specific implementations.

**Overload Dispatch System**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCall["User calls my_func(x)"]
        TypeInference["Numba determines argument types"]
        ImplementationSelection["Numba selects matching implementation"]
    end

    subgraph "Code Entity Space"
        Dispatcher["Dispatcher (numba.core.dispatcher)"]
        OverloadDec["@overload(my_func)"]
        TyperFunc["overload_my_func(x_type)"]
        ImplFunc["my_func_impl(x)"]
    end

    UserCall --> Dispatcher
    Dispatcher --> OverloadDec
    OverloadDec --> TyperFunc
    TyperFunc -- "returns" --> ImplFunc
    ImplementationSelection -.-> ImplFunc
```
**Sources:** [numba/core/extending.py:63-145](), [numba/tests/test_extending.py:221-264]()

For details, see [High-Level Extension API](#8.1).

## JIT Classes

The `@jitclass` decorator allows for the compilation of entire Python classes. This is useful for creating data structures that can be passed efficiently between JIT-compiled functions without the overhead of Python object boxing and unboxing.

*   **Type Specification**: A jitclass requires a specification of the types for all data members to define the memory layout [numba/tests/test_entrypoints.py:137-142]().
*   **Methods**: Methods within the class are automatically compiled into nopython mode.
*   **Boxing/Unboxing**: Numba manages the transition between Python objects and native `StructModel` representations [numba/tests/test_entrypoints.py:144-166]().

For details, see [JIT Classes](#8.2).

## C Callbacks and AOT Compilation

Numba provides tools for integrating with external C environments and for compiling code ahead-of-time (AOT) to avoid JIT overhead during application startup.

*   **`cfunc`**: Creates a C-compatible callback function from a Python function. This is frequently used to pass Numba-compiled logic to external C/C++ libraries that expect function pointers [numba/tests/test_function_type.py:30-36]().
*   **`pycc`**: A tool for AOT compilation that packages Numba-compiled functions into a standard shared library (extension module).
*   **`WrapperAddressProtocol` (WAP)**: An interface for objects that can provide a C function pointer for use in Numba-compiled code [numba/tests/test_function_type.py:69-82]().

### C-Integration Workflow
The diagram below shows how Numba entities translate into C-compatible interfaces.

**C-Callback and AOT Entity Mapping**
```mermaid
graph LR
    subgraph "Python / Numba Space"
        PyFunc["Python Function"]
        CFuncDec["@cfunc(sig)"]
        Signature["numba.core.typing.templates.Signature"]
    end

    subgraph "Native / C Space"
        CPtr["_wrapper_address (C Pointer)"]
        SharedLib["Extension Module (.so / .pyd)"]
        ExternalLib["External C Library"]
    end

    PyFunc --> CFuncDec
    Signature --> CFuncDec
    CFuncDec -- "provides" --> CPtr
    CPtr -- "consumed by" --> ExternalLib
    PyFunc -- "pycc" --> SharedLib
```
**Sources:** [numba/tests/test_function_type.py:30-82](), [numba/core/typing/templates.py:27-43]()

For details, see [C Callbacks and AOT Compilation](#8.3).

## Low-Level Type Extension

For advanced users, Numba provides a low-level API to define how custom Python objects are represented in the Numba type system and how they are lowered to LLVM values.

| API Entity | Role | File Reference |
| :--- | :--- | :--- |
| `typeof_impl` | Maps a Python object/class to a Numba `Type` | [numba/core/extending.py:12]() |
| `register_model` | Associates a Numba `Type` with a data model (LLVM representation) | [numba/core/extending.py:19]() |
| `unbox` | Defines how to convert a Python object to a native value | [numba/core/extending.py:20]() |
| `box` | Defines how to convert a native value back to a Python object | [numba/core/extending.py:20]() |
| `lower_builtin` | Defines the LLVM lowering for a specific function/operation | [numba/core/extending.py:15-16]() |
| `lower_cast` | Defines how to convert between two Numba types at the LLVM level | [numba/tests/test_extending.py:95-96]() |

### Extension Discovery
Numba supports automatic discovery of extensions via `setuptools` entry points. The `numba_extensions` group allows third-party packages to register an `init` function that Numba calls before the first compilation [numba/core/entrypoints.py:11-47]().

**Sources:** [numba/core/extending.py:1-22](), [numba/tests/test_extending.py:31-50](), [docs/source/extending/entrypoints.rst:26-40]()

---

