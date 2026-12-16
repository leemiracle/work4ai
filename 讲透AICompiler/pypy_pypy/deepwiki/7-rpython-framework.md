<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · page 7 RPython Framework · fetched 2026-11-17 -->

# RPython Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/module/posix/__init__.py](pypy/module/posix/__init__.py)
- [pypy/module/posix/app_posix.py](pypy/module/posix/app_posix.py)
- [pypy/module/posix/interp_posix.py](pypy/module/posix/interp_posix.py)
- [pypy/module/posix/test/test_posix2.py](pypy/module/posix/test/test_posix2.py)
- [pypy/objspace/std/complexobject.py](pypy/objspace/std/complexobject.py)
- [pypy/objspace/std/floatobject.py](pypy/objspace/std/floatobject.py)
- [pypy/objspace/std/frame.py](pypy/objspace/std/frame.py)
- [pypy/objspace/std/intobject.py](pypy/objspace/std/intobject.py)
- [pypy/objspace/std/longobject.py](pypy/objspace/std/longobject.py)
- [pypy/objspace/std/smalllongobject.py](pypy/objspace/std/smalllongobject.py)
- [pypy/objspace/std/test/apptest_complexobject.py](pypy/objspace/std/test/apptest_complexobject.py)
- [pypy/objspace/std/test/test_complexobject.py](pypy/objspace/std/test/test_complexobject.py)
- [pypy/objspace/std/test/test_floatobject.py](pypy/objspace/std/test/test_floatobject.py)
- [pypy/objspace/std/test/test_intobject.py](pypy/objspace/std/test/test_intobject.py)
- [pypy/objspace/std/test/test_longobject.py](pypy/objspace/std/test/test_longobject.py)
- [rpython/rlib/_os_support.py](rpython/rlib/_os_support.py)
- [rpython/rlib/rarithmetic.py](rpython/rlib/rarithmetic.py)
- [rpython/rlib/rbigint.py](rpython/rlib/rbigint.py)
- [rpython/rlib/rdynload.py](rpython/rlib/rdynload.py)
- [rpython/rlib/rposix.py](rpython/rlib/rposix.py)
- [rpython/rlib/rposix_environ.py](rpython/rlib/rposix_environ.py)
- [rpython/rlib/rposix_stat.py](rpython/rlib/rposix_stat.py)
- [rpython/rlib/rstring.py](rpython/rlib/rstring.py)
- [rpython/rlib/rwin32.py](rpython/rlib/rwin32.py)
- [rpython/rlib/rwin32file.py](rpython/rlib/rwin32file.py)
- [rpython/rlib/test/ldscript_broken1.so](rpython/rlib/test/ldscript_broken1.so)
- [rpython/rlib/test/ldscript_broken2.so](rpython/rlib/test/ldscript_broken2.so)
- [rpython/rlib/test/ldscript_working1.so](rpython/rlib/test/ldscript_working1.so)
- [rpython/rlib/test/ldscript_working2.so](rpython/rlib/test/ldscript_working2.so)
- [rpython/rlib/test/test_rarithmetic.py](rpython/rlib/test/test_rarithmetic.py)
- [rpython/rlib/test/test_rbigint.py](rpython/rlib/test/test_rbigint.py)
- [rpython/rlib/test/test_rdynload.py](rpython/rlib/test/test_rdynload.py)
- [rpython/rlib/test/test_rposix.py](rpython/rlib/test/test_rposix.py)
- [rpython/rlib/test/test_rposix_stat.py](rpython/rlib/test/test_rposix_stat.py)
- [rpython/rlib/test/test_rstring.py](rpython/rlib/test/test_rstring.py)
- [rpython/rlib/test/test_rwin32.py](rpython/rlib/test/test_rwin32.py)
- [rpython/rlib/test/test_z3.py](rpython/rlib/test/test_z3.py)
- [rpython/rtyper/lltypesystem/rffi.py](rpython/rtyper/lltypesystem/rffi.py)
- [rpython/rtyper/lltypesystem/test/test_rffi.py](rpython/rtyper/lltypesystem/test/test_rffi.py)

</details>



RPython (Restricted Python) is a subset of Python designed for implementing interpreters and other systems that can be translated to efficient low-level code. It serves as the foundation of the PyPy project, enabling high-performance Python implementation through automated code generation.

This page covers the RPython framework itself - the type system, standard library, and translation toolchain used to build PyPy. For information about PyPy's implementation, see [PyPy Overview](#1).

## What is RPython?

RPython is a statically typed subset of Python with restrictions that enable it to be automatically translated to low-level languages like C. Unlike Python, RPython requires that variables maintain consistent types throughout execution and imposes other constraints to make it amenable to static analysis.

```mermaid
graph TD
    subgraph "RPython Framework Components"
        TypeSystem["Type System"] --- StandardLib["Standard Library (rlib)"]
        TypeSystem --- TranslationChain["Translation Toolchain"]
        StandardLib --- TranslationChain
    end
    
    subgraph "Usage"
        PyPyInterpreter["PyPy Interpreter<br>(Written in RPython)"]
        OtherSystems["Other Language Implementations<br>(Written in RPython)"]
    end
    
    RPython["RPython Code"] --> TypeSystem
    TranslationChain --> LLCode["Low-Level Code (C/C++)"]
    LLCode --> Executable["Executable Binary"]
    
    PyPyInterpreter -.-> RPython
    OtherSystems -.-> RPython
```

Sources:
- rpython/rlib/rarithmetic.py
- rpython/rlib/rbigint.py
- rpython/rtyper/lltypesystem/rffi.py

## RPython Type System

RPython employs a type system that's more strict than Python's dynamic typing. Variables must maintain consistent types throughout execution, though explicit type declarations aren't required as the types are inferred during translation.

### Core Types

RPython supports these fundamental types:

| Type | Description | Example RPython Usage |
|------|-------------|----------------------|
| int | Machine-sized signed integers | `x = 42` |
| float | Double-precision floating point | `x = 3.14` |
| bool | Boolean values | `x = True` |
| str | Immutable byte strings | `x = "hello"` |
| unicode | Unicode strings | `x = u"こんにちは"` |
| list | Homogeneous lists | `x = [1, 2, 3]` |
| dict | Dictionaries with consistent key/value types | `x = {1: "one", 2: "two"}` |
| instance | User-defined class instances | `x = MyClass()` |

### Extended Numeric Types

RPython provides specialized numeric types through the `rarithmetic` module:

```mermaid
classDiagram
    class NumericTypes {
        <<interface>>
    }
    
    class r_uint {
        Unsigned machine-word integers
        No overflow checking
        Always positive
    }
    
    class r_longlong {
        Signed double-word integer
        64-bits on most platforms
    }
    
    class r_ulonglong {
        Unsigned double-word integer
        64-bits on most platforms
    }
    
    class rbigint {
        Arbitrary-precision integer
        Similar to Python's long
        Provides all arithmetic operations
    }
    
    NumericTypes <|-- r_uint
    NumericTypes <|-- r_longlong
    NumericTypes <|-- r_ulonglong
    NumericTypes <|-- rbigint
```

Sources:
- rpython/rlib/rarithmetic.py
- rpython/rlib/rbigint.py

## Standard Library (rlib)

RPython comes with a standard library providing essential functionality while ensuring compatibility with the translation process.

### Integer Arithmetic (rarithmetic)

The `rarithmetic` module provides functions and types for integer arithmetic that maintain consistent semantics before and after translation:

```mermaid
graph TD
    Rarithmetic["rarithmetic Module"] --> Types["Types (r_uint, r_longlong, etc.)"]
    Rarithmetic --> Functions["Functions"]
    
    Functions --> Overflow["Overflow Handling<br>ovfcheck() - detect overflow<br>intmask() - mask to int"]
    Functions --> Bitwise["Bitwise Operations"]
    Functions --> Conversion["Type Conversion"]
```

Key elements include:
- `r_uint`: Unsigned integer with no overflow checking
- `intmask()`: Convert a value back to a signed integer
- `ovfcheck()`: Check for overflow in integer operations
- `r_longlong`/`r_ulonglong`: 64-bit integer types

Sources:
- [rpython/rlib/rarithmetic.py:1-100]()

### Arbitrary Precision Integers (rbigint)

The `rbigint` module implements arbitrary-precision integers similar to Python's built-in `long` type:

```mermaid
classDiagram
    class rbigint {
        +_digits: list
        +_size: int
        +fromint(intval): rbigint
        +fromfloat(floatval): rbigint
        +fromdecimalstr(strval): rbigint
        +fromstr(strval, base): rbigint
        +add(other): rbigint
        +sub(other): rbigint
        +mul(other): rbigint
        +divmod(other): tuple
        +pow(other, modulus): rbigint
        +tolong(): long
        +tofloat(): float
        +str(): string
    }
```

The implementation uses a digit array to represent arbitrarily large integers and provides all standard arithmetic operations.

Sources:
- [rpython/rlib/rbigint.py:154-221]()
- [rpython/rlib/rbigint.py:680-821]()

### String Operations (rstring)

The `rstring` module provides string manipulation functions compatible with RPython:

```mermaid
graph TD
    Rstring["rstring Module"] --> Builders["String Builders<br>StringBuilder<br>UnicodeBuilder"]
    Rstring --> Operations["String Operations<br>split()<br>rsplit()<br>replace()<br>find()"]
    Rstring --> Parsing["String Parsing<br>ParseStringError<br>ParseStringOverflowError"]
```

Key features:
- `StringBuilder`: Efficient string concatenation
- String manipulation: `split()`, `rsplit()`, `replace()`, etc.
- String parsing functionality

Sources:
- [rpython/rlib/rstring.py:1-110]()
- [rpython/rlib/rstring.py:141-210]()

### System Interface (rposix)

The `rposix` module provides RPython-compatible wrappers around system calls:

```mermaid
graph TD
    Rposix["rposix Module"] --> FileOps["File Operations<br>open()<br>read()<br>write()<br>close()"]
    Rposix --> DirOps["Directory Operations<br>mkdir()<br>rmdir()<br>listdir()"]
    Rposix --> ProcessOps["Process Operations<br>fork()<br>waitpid()<br>execv()"]
    Rposix --> ErrorHandling["Error Handling<br>get_saved_errno()<br>set_saved_errno()"]
```

The module abstracts system calls across different platforms while ensuring proper error handling.

Sources:
- [rpython/rlib/rposix.py:107-213]()
- [rpython/rlib/rposix.py:420-507]()

### Foreign Function Interface (rffi)

The `rffi` module provides a foreign function interface for calling C functions and manipulating C data:

```mermaid
classDiagram
    class llexternal {
        Call external C functions
        Manage GIL release
        Handle error states
    }
    
    class CTypes {
        C-compatible types
        INT
        UINT
        DOUBLE
        VOIDP
        CCHARP
    }
    
    class CDataOps {
        Operations on C data
        cast()
        sizeof()
        offsetof()
    }
    
    class ErrorFlags {
        RFFI_SAVE_ERRNO
        RFFI_FULL_ERRNO
        RFFI_SAVE_LASTERROR
    }
```

Key features:
- `llexternal()`: Create Python wrappers for C functions
- C types: `INT`, `UINT`, `DOUBLE`, `VOIDP`, etc.
- Error state handling: `RFFI_SAVE_ERRNO`, etc.

Sources:
- [rpython/rtyper/lltypesystem/rffi.py:74-348]()

## Translation Process

The RPython framework includes a translation toolchain that converts RPython code to efficient C or other low-level languages:

```mermaid
graph TD
    RPythonCode["RPython Code"] --> AnnotationPhase["Annotation Phase<br>(Type Inference)"]
    AnnotationPhase --> RTypingPhase["RTyping Phase<br>(Convert to Low-Level Representation)"]
    RTypingPhase --> Optimization["Optimization<br>(Inlining, Dead Code Elimination)"]
    Optimization --> BackendGeneration["Backend Generation<br>(C/C++ Code)"]
    BackendGeneration --> Compilation["Compilation<br>(GCC/Clang)"]
    Compilation --> Executable["Executable Binary"]
```

The translation process includes:

1. **Annotation Phase**: Type inference to determine the types of all variables
2. **RTyping Phase**: Converting high-level operations to low-level equivalents
3. **Optimization**: Applying various optimizations
4. **Backend Generation**: Generating C/C++ code
5. **Compilation**: Compiling to an executable binary

Sources:
- Various import statements across provided files

## Writing RPython Code

Writing RPython code requires adhering to a set of constraints that allow the code to be statically analyzed and translated:

### Key Restrictions

1. **Type Consistency**: Variables must maintain the same type throughout their lifetime
2. **No Dynamic Features**: No `eval()`, `exec()`, or other dynamic Python features
3. **Limited Reflection**: Limited use of `getattr()`, `setattr()`, etc.
4. **No Generator Expressions**: Cannot use generator expressions or `yield`
5. **Module Structure**: Imports must be at the top level

### Common Patterns

1. **Type Specialization**: Use `@specialize.argtype()` for type-based function specialization
2. **Error Handling**: Use explicit error handling rather than exceptions where possible
3. **Memory Management**: Be mindful of memory management when interfacing with C

Example of type specialization:

```python
@specialize.argtype(0)
def as_bytes(path):
    if isinstance(path, str):
        return path
    else:
        return path.as_bytes()
```

Sources:
- [rpython/rlib/rposix.py:371-390]()
- [rpython/rlib/objectmodel.py] (implied from imports)

## Conclusion

The RPython Framework provides a powerful system for implementing interpreters and other language tools that require high performance. By restricting Python to a statically typed subset and providing a comprehensive standard library with low-level operations, RPython enables the creation of efficient implementations that can be automatically translated to C or other low-level languages.

PyPy, the alternative Python implementation with a JIT compiler, is the most prominent project built using RPython, demonstrating the framework's capabilities for creating high-performance language implementations.

---

