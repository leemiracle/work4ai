<!-- source: DeepWiki mcp.deepwiki.com · repo numba/numba · page 6 Python Language Support · fetched 2026-11-19 -->

# Python Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/pysupported.rst](docs/source/reference/pysupported.rst)
- [numba/core/typing/builtins.py](numba/core/typing/builtins.py)
- [numba/core/untyped_passes.py](numba/core/untyped_passes.py)
- [numba/cpython/builtins.py](numba/cpython/builtins.py)
- [numba/cpython/hashing.py](numba/cpython/hashing.py)
- [numba/cpython/heapq.py](numba/cpython/heapq.py)
- [numba/cpython/unicode.py](numba/cpython/unicode.py)
- [numba/cpython/unicode_support.py](numba/cpython/unicode_support.py)
- [numba/np/types/datetime_registry.py](numba/np/types/datetime_registry.py)
- [numba/tests/test_builtins.py](numba/tests/test_builtins.py)
- [numba/tests/test_hashing.py](numba/tests/test_hashing.py)
- [numba/tests/test_heapq.py](numba/tests/test_heapq.py)
- [numba/tests/test_unicode.py](numba/tests/test_unicode.py)

</details>



This page documents Python language features supported in Numba's nopython mode and their implementation. Numba compiles a strict subset of Python focused on numerical computing. Understanding what is and isn't supported is critical for writing JIT-compilable code.

For more specific details, see:
- [Supported Python Features](#6.1) - Language constructs and their limitations
- [Typed Containers](#6.2) - `numba.typed.List`, `numba.typed.Dict`, and `numba.typed.Set` implementations
- [Unicode and String Operations](#6.3) - String handling and method support
- [Built-in Function Support](#6.4) - Python built-ins and standard library modules

## Support Categories

Python features in Numba fall into three categories based on typing and lowering infrastructure:

Title: Numba Feature Support Pipeline
```mermaid
graph TB
    subgraph "Frontend Processing"
        A["Python Bytecode"]
        B["bytecode.py"]
        C["interpreter.py"]
    end
    
    subgraph "Type Inference Layer"
        D["typeinfer.py"]
        E["typing/ modules"]
        F["types.py"]
    end
    
    subgraph "Feature Categories"
        G["Language Constructs<br/>if/while/for/try/except"]
        H["Built-in Types<br/>int/float/str/tuple"]
        I["Typed Containers<br/>numba.typed.List/Dict"]
        J["Standard Library<br/>math/cmath/operator"]
    end
    
    subgraph "Lowering Layer"
        K["lowering.py"]
        L["Implementation modules<br/>cpython/unicode.py<br/>cpython/heapq.py<br/>cpython/builtins.py"]
    end
    
    A --> B --> C
    C --> D --> E --> F
    F --> G
    F --> H
    F --> I
    F --> J
    G --> K
    H --> K
    I --> K
    J --> K
    K --> L
```

**Type Inference Layer**: `numba/core/typeinfer.py` and modules in `numba/core/typing/` define typing rules for each supported feature. For example, binary operations are typed in `numba/core/typing/builtins.py` [numba/core/typing/builtins.py:168-173]().

**Lowering Layer**: `numba/core/lowering.py` and feature-specific modules like `numba/cpython/unicode.py` [numba/cpython/unicode.py:79-100]() and `numba/cpython/builtins.py` [numba/cpython/builtins.py:37-70]() generate LLVM IR.

Sources: [docs/source/reference/pysupported.rst:3-16](), [numba/core/untyped_passes.py:52-88](), [numba/cpython/builtins.py:1-27]()

## Language Construct Support Matrix

Numba's support for language constructs is determined during bytecode interpretation in `numba/core/interpreter.py`. The interpreter builds IR while checking for unsupported features.

| Construct | Support Level | Implementation | Limitations |
|-----------|---------------|----------------|-------------|
| `if`/`elif`/`else` | Full | Standard IR branching | None |
| `while` loops | Full | IR loop blocks | None |
| `for` loops | Full | `getiter`/`iternext` IR ops | Iterator must be typed [numba/core/typing/builtins.py:91-110]() |
| `break`/`continue` | Full | IR jump instructions | None |
| `assert` | Full | Conditional raise | None |
| `try`/`except` | Partial | Exception handling IR | No exception object access [docs/source/reference/pysupported.rst:180-182]() |
| `with` | Partial | Only `numba.objmode()` | Context managers not supported in nopython mode |
| List comprehensions | Partial | Rewritten as loops | Only for homogeneous lists |
| `yield` | Full | Generator lowering | No `send()`/`throw()`/`close()` [docs/source/reference/pysupported.rst:134-136]() |
| `async`/`await` | None | - | Not supported [docs/source/reference/pysupported.rst:50-50]() |
| `class` definitions | None | Use `@jitclass` | Regular classes unsupported [docs/source/reference/pysupported.rst:51-51]() |
| `del` statements | None | - | Not supported [docs/source/reference/pysupported.rst:54-54]() |

Title: Bytecode to IR Translation Flow
```mermaid
graph LR
    subgraph "Bytecode Analysis"
        A["interpreter.Interpreter"]
        B["_ControlFlowAnalysis"]
    end
    
    subgraph "IR Construction"
        C["Build IR blocks<br/>if/while/for/try"]
        D["PostProcessor.run()"]
        E["reconstruct_ssa"]
    end
    
    subgraph "Validation"
        F["Check unsupported<br/>async/class/del"]
        G["UnsupportedError"]
    end
    
    A --> B --> C
    C --> D --> E
    B --> F --> G
```

**Bytecode Processing**: `numba/core/untyped_passes.py` defines the `TranslateByteCode` pass [numba/core/untyped_passes.py:72-88]() which utilizes the `interpreter.Interpreter` [numba/core/untyped_passes.py:85-87]() to build the IR.

**Exception Handling**: Numba supports `try..except..else..finally` [docs/source/reference/pysupported.rst:193-219](), but exception objects are not materialized inside compiled functions [docs/source/reference/pysupported.rst:186-188]().

Sources: [docs/source/reference/pysupported.rst:17-55](), [docs/source/reference/pysupported.rst:132-219](), [numba/core/untyped_passes.py:72-88]()

## Built-in Type System

Numba's type system is defined in `numba/core/types/` with typing and lowering implementations in `numba/cpython/`.

| Type | Numba Type Class | Typing Module | Lowering Module | Notes |
|------|------------------|---------------|-----------------|-------|
| `int` | `types.Integer` | `typing/builtins.py` | `cpython/numbers.py` | Multiple widths (int8-int64) |
| `bool` | `types.Boolean` | `typing/builtins.py` | `cpython/builtins.py` | Implementation in [numba/cpython/builtins.py:88-104]() |
| `float` | `types.Float` | `typing/builtins.py` | `cpython/numbers.py` | IEEE float32/float64 |
| `str` | `types.UnicodeType` | `typing/unicode.py` | `cpython/unicode.py` | Data model in [numba/cpython/unicode.py:79-92]() |
| `tuple` | `types.BaseTuple` | `typing/builtins.py` | `cpython/tupleobj.py` | Typing in [numba/core/typing/builtins.py:50-68]() |

**String Implementation**: Strings are handled as `UnicodeType` [numba/cpython/unicode.py:79-80](). The data model includes the raw data pointer, length, kind (byte width), and a reference to the parent Python object for memory management [numba/cpython/unicode.py:80-92](). Hashing for strings is implemented to match CPython's behavior including hashseed randomization [numba/cpython/hashing.py:87-92]().

Sources: [docs/source/reference/pysupported.rst:220-253](), [numba/cpython/unicode.py:79-100](), [numba/core/typing/builtins.py:40-87](), [numba/cpython/hashing.py:24-41]()

## Built-in Functions and Standard Library

Numba implements built-in functions and standard library modules via overloads and intrinsics.

### Supported Built-in Functions

| Function | Implementation Site | Notes |
|----------|---------------------|-------|
| `abs()` | `typing/builtins.py` | Signature in [numba/core/typing/builtins.py:40-47]() |
| `len()` | `typing/builtins.py` | Supported for sequences and containers |
| `min()`/`max()` | `datetime_registry.py` | Overloaded for datetimes in [numba/np/types/datetime_registry.py:31-75]() |
| `range()` | `typing/builtins.py` | Signature in [numba/core/typing/builtins.py:70-87]() |
| `print()` | `typing/builtins.py` | Signature in [numba/core/typing/builtins.py:21-29]() |
| `hash()` | `cpython/hashing.py` | Overload in [numba/cpython/hashing.py:64-76]() |
| `isinstance()` | `typing/builtins.py` | Supported for many Numba and Python types [numba/tests/test_builtins.py:231-279]() |

### Heapq Module Implementation

The `heapq` module is implemented in `numba/cpython/heapq.py` using Numba's `@overload` system to provide high-performance versions of standard algorithms.

Title: Heapq Implementation Map
```mermaid
graph TD
    subgraph "Public API Overloads"
        H1["hq.heapify"]
        H2["hq.heappop"]
        H3["hq.heappush"]
        H4["hq.nsmallest"]
    end
    
    subgraph "Internal JIT Helpers"
        J1["_siftup"]
        J2["_siftdown"]
        J3["_heapify_max"]
    end
    
    subgraph "Validation"
        V1["assert_heap_type"]
        V2["check_input_types"]
    end

    H1 --> V1
    H1 --> J1
    H2 --> J1
    H3 --> J2
    H4 --> V2
    H4 --> J3
```

**Heap Algorithms**: Algorithms like `_siftdown` and `_siftup` are registered as `@register_jitable` to be reused across different heap operations.

**Type Safety**: Numba enforces that heaps must be lists [numba/tests/test_heapq.py:134-138]() and does not support complex numbers in heaps because they lack a natural ordering [numba/tests/test_heapq.py:140-145]().

Sources: [numba/tests/test_heapq.py:10-36](), [numba/core/typing/builtins.py:21-87](), [numba/cpython/hashing.py:64-76]()

## Limitations and Differences from Python

When using Numba, key differences from standard Python behavior include:

1. **Static Typing**: Numba requires consistent types for variables and container elements.
2. **Exception Objects**: While `try..except` works, the exception object itself is not materialized [docs/source/reference/pysupported.rst:186-188]().
3. **Global State**: Some built-ins like `globals()` or `locals()` have restricted or no support in compiled code [numba/tests/test_builtins.py:99-119]().
4. **Generator Methods**: `generator.send()`, `throw()`, and `close()` are unsupported [docs/source/reference/pysupported.rst:134-136]().
5. **Signals**: Numba currently masks signals like `KeyboardInterrupt` during execution of compiled code [docs/source/reference/pysupported.rst:181-184]().

Sources: [docs/source/reference/pysupported.rst:7-14](), [docs/source/reference/pysupported.rst:128-136](), [numba/tests/test_builtins.py:99-119]()

---

