<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · page 5 Standard Library Modules · fetched 2026-11-17 -->

# Standard Library Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra_tests/test_sqlite3.py](extra_tests/test_sqlite3.py)
- [lib-python/2.7/distutils/tests/test_build_ext.py](lib-python/2.7/distutils/tests/test_build_ext.py)
- [lib-python/2.7/sqlite3/test/dbapi.py](lib-python/2.7/sqlite3/test/dbapi.py)
- [lib-python/2.7/sqlite3/test/regression.py](lib-python/2.7/sqlite3/test/regression.py)
- [lib-python/2.7/test/test_sqlite.py](lib-python/2.7/test/test_sqlite.py)
- [lib_pypy/_sqlite3.py](lib_pypy/_sqlite3.py)
- [lib_pypy/_sqlite3_build.py](lib_pypy/_sqlite3_build.py)
- [pypy/doc/architecture.rst](pypy/doc/architecture.rst)
- [pypy/doc/coding-guide.rst](pypy/doc/coding-guide.rst)
- [pypy/doc/configuration.rst](pypy/doc/configuration.rst)
- [pypy/doc/cpython_differences.rst](pypy/doc/cpython_differences.rst)
- [pypy/doc/discussion/improve-rpython.rst](pypy/doc/discussion/improve-rpython.rst)
- [pypy/doc/eventhistory.rst](pypy/doc/eventhistory.rst)
- [pypy/doc/extradoc.rst](pypy/doc/extradoc.rst)
- [pypy/doc/faq.rst](pypy/doc/faq.rst)
- [pypy/doc/index-report.rst](pypy/doc/index-report.rst)
- [pypy/doc/index.rst](pypy/doc/index.rst)
- [pypy/doc/interpreter.rst](pypy/doc/interpreter.rst)
- [pypy/doc/objspace-proxies.rst](pypy/doc/objspace-proxies.rst)
- [pypy/doc/objspace.rst](pypy/doc/objspace.rst)
- [pypy/doc/sprint-reports.rst](pypy/doc/sprint-reports.rst)
- [pypy/module/micronumpy/__init__.py](pypy/module/micronumpy/__init__.py)
- [pypy/module/micronumpy/arrayops.py](pypy/module/micronumpy/arrayops.py)
- [pypy/module/micronumpy/base.py](pypy/module/micronumpy/base.py)
- [pypy/module/micronumpy/boxes.py](pypy/module/micronumpy/boxes.py)
- [pypy/module/micronumpy/casting.py](pypy/module/micronumpy/casting.py)
- [pypy/module/micronumpy/compile.py](pypy/module/micronumpy/compile.py)
- [pypy/module/micronumpy/concrete.py](pypy/module/micronumpy/concrete.py)
- [pypy/module/micronumpy/ctors.py](pypy/module/micronumpy/ctors.py)
- [pypy/module/micronumpy/descriptor.py](pypy/module/micronumpy/descriptor.py)
- [pypy/module/micronumpy/flatiter.py](pypy/module/micronumpy/flatiter.py)
- [pypy/module/micronumpy/iterators.py](pypy/module/micronumpy/iterators.py)
- [pypy/module/micronumpy/loop.py](pypy/module/micronumpy/loop.py)
- [pypy/module/micronumpy/ndarray.py](pypy/module/micronumpy/ndarray.py)
- [pypy/module/micronumpy/nditer.py](pypy/module/micronumpy/nditer.py)
- [pypy/module/micronumpy/selection.py](pypy/module/micronumpy/selection.py)
- [pypy/module/micronumpy/strides.py](pypy/module/micronumpy/strides.py)
- [pypy/module/micronumpy/support.py](pypy/module/micronumpy/support.py)
- [pypy/module/micronumpy/test/dummy_module.py](pypy/module/micronumpy/test/dummy_module.py)
- [pypy/module/micronumpy/test/test_arrayops.py](pypy/module/micronumpy/test/test_arrayops.py)
- [pypy/module/micronumpy/test/test_base.py](pypy/module/micronumpy/test/test_base.py)
- [pypy/module/micronumpy/test/test_casting.py](pypy/module/micronumpy/test/test_casting.py)
- [pypy/module/micronumpy/test/test_compile.py](pypy/module/micronumpy/test/test_compile.py)
- [pypy/module/micronumpy/test/test_dtypes.py](pypy/module/micronumpy/test/test_dtypes.py)
- [pypy/module/micronumpy/test/test_iterators.py](pypy/module/micronumpy/test/test_iterators.py)
- [pypy/module/micronumpy/test/test_ndarray.py](pypy/module/micronumpy/test/test_ndarray.py)
- [pypy/module/micronumpy/test/test_nditer.py](pypy/module/micronumpy/test/test_nditer.py)
- [pypy/module/micronumpy/test/test_object_arrays.py](pypy/module/micronumpy/test/test_object_arrays.py)
- [pypy/module/micronumpy/test/test_outarg.py](pypy/module/micronumpy/test/test_outarg.py)
- [pypy/module/micronumpy/test/test_scalar.py](pypy/module/micronumpy/test/test_scalar.py)
- [pypy/module/micronumpy/test/test_selection.py](pypy/module/micronumpy/test/test_selection.py)
- [pypy/module/micronumpy/test/test_subtype.py](pypy/module/micronumpy/test/test_subtype.py)
- [pypy/module/micronumpy/test/test_ufuncs.py](pypy/module/micronumpy/test/test_ufuncs.py)
- [pypy/module/micronumpy/test/test_zjit.py](pypy/module/micronumpy/test/test_zjit.py)
- [pypy/module/micronumpy/types.py](pypy/module/micronumpy/types.py)
- [pypy/module/micronumpy/ufuncs.py](pypy/module/micronumpy/ufuncs.py)
- [pypy/module/posix/__init__.py](pypy/module/posix/__init__.py)
- [pypy/module/posix/app_posix.py](pypy/module/posix/app_posix.py)
- [pypy/module/posix/interp_posix.py](pypy/module/posix/interp_posix.py)
- [pypy/module/posix/test/test_posix2.py](pypy/module/posix/test/test_posix2.py)
- [rpython/rlib/_os_support.py](rpython/rlib/_os_support.py)
- [rpython/rlib/rdynload.py](rpython/rlib/rdynload.py)
- [rpython/rlib/rposix.py](rpython/rlib/rposix.py)
- [rpython/rlib/rposix_environ.py](rpython/rlib/rposix_environ.py)
- [rpython/rlib/rposix_stat.py](rpython/rlib/rposix_stat.py)
- [rpython/rlib/rwin32.py](rpython/rlib/rwin32.py)
- [rpython/rlib/rwin32file.py](rpython/rlib/rwin32file.py)
- [rpython/rlib/test/ldscript_broken1.so](rpython/rlib/test/ldscript_broken1.so)
- [rpython/rlib/test/ldscript_broken2.so](rpython/rlib/test/ldscript_broken2.so)
- [rpython/rlib/test/ldscript_working1.so](rpython/rlib/test/ldscript_working1.so)
- [rpython/rlib/test/ldscript_working2.so](rpython/rlib/test/ldscript_working2.so)
- [rpython/rlib/test/test_rdynload.py](rpython/rlib/test/test_rdynload.py)
- [rpython/rlib/test/test_rposix.py](rpython/rlib/test/test_rposix.py)
- [rpython/rlib/test/test_rposix_stat.py](rpython/rlib/test/test_rposix_stat.py)
- [rpython/rlib/test/test_rwin32.py](rpython/rlib/test/test_rwin32.py)
- [rpython/rtyper/lltypesystem/rffi.py](rpython/rtyper/lltypesystem/rffi.py)
- [rpython/rtyper/lltypesystem/test/test_rffi.py](rpython/rtyper/lltypesystem/test/test_rffi.py)
- [rpython/translator/c/src/stack.c](rpython/translator/c/src/stack.c)
- [rpython/translator/c/src/stack.h](rpython/translator/c/src/stack.h)

</details>



This document provides an overview of how PyPy implements the Python standard library, with a focus on general strategies and MicroNumPy as a key example. For information about specific modules like SQLite, see [SQLite and Other Modules](#4.2).

## General Implementation Strategies

PyPy implements the Python standard library using several different approaches, each with its own advantages and trade-offs:

| Strategy | Description | Pros | Cons | Examples |
|----------|-------------|------|------|----------|
| Pure Python/RPython | Implementing modules in pure Python/RPython | - Better JIT optimization<br>- Easier maintenance | - May be slower for some operations | Most standard library modules |
| CFFI-based Wrappers | Using CFFI to interface with C libraries | - Good compatibility<br>- Avoids CPython C API penalty | - Small overhead for C calls | SQLite, SSL |
| Special Optimized Implementations | Custom implementations for performance-critical modules | - Best performance<br>- JIT-friendly | - More complex<br>- Higher maintenance effort | MicroNumPy |

```mermaid
flowchart TD
    PyPyInterpreter["PyPy Interpreter"] --> StdLib["Standard Library"]
    StdLib --> PurePython["Pure Python/RPython\nModules"]
    StdLib --> CFExtensions["CFFI-wrapped\nC Libraries"]
    StdLib --> SpecialImpl["Special Optimized\nImplementations"]
    CFExtensions --> SQLite["_sqlite3"]
    CFExtensions --> SSL["_ssl"]
    SpecialImpl --> MicroNumPy["MicroNumPy"]
    MicroNumPy --> NDArray["N-dimensional Arrays"]
    MicroNumPy --> DataTypes["Data Types"]
    MicroNumPy --> Ufuncs["Universal Functions"]
    MicroNumPy --> JIT["JIT Optimization"]
```

Sources:
- `pypy/module/micronumpy/`
- `lib_pypy/_sqlite3.py`
- `pypy/doc/cpython_differences.rst`

### Pure Python/RPython Implementations

Most of PyPy's standard library is implemented in pure Python/RPython. This allows PyPy's JIT compiler to optimize the library code along with the application code, leading to better performance.

### CFFI-based Wrappers

For modules that interface with C libraries (like `_sqlite3`, `_ssl`), PyPy uses CFFI (C Foreign Function Interface) instead of the CPython C API. This approach makes it easier to maintain compatibility with different Python versions and avoids the performance penalty of using the CPython C API in PyPy.

The CFFI approach involves:
1. Defining a Python interface to the C library using CFFI
2. Implementing the Python module using this interface
3. Wrapping the C library's functionality in a Pythonic API

For example, the SQLite module uses CFFI to interface with the SQLite C library at [lib_pypy/_sqlite3.py:51-52]():

```python
from _sqlite3_cffi import ffi as _ffi, lib as _lib
```

### Special Optimized Implementations

For performance-critical modules, PyPy provides special optimized implementations. MicroNumPy is a prime example, implementing the NumPy API in a way that works well with PyPy's JIT compiler.

## MicroNumPy: PyPy's NumPy Implementation

MicroNumPy is PyPy's implementation of NumPy, designed to be compatible with the NumPy API while taking advantage of PyPy's JIT compiler for better performance.

### Architecture

```mermaid
classDiagram
    class W_NDimArray {
        +implementation
        +get_shape()
        +get_dtype()
        +descr_get_shape()
        +descr_get_strides()
        +descr_get_dtype()
    }
    
    class BaseConcreteArray {
        +dtype
        +storage
        +shape
        +strides
        +backstrides
        +get_shape()
        +get_strides()
        +getitem()
        +setitem()
    }
    
    class W_Dtype {
        +itemtype
        +byteorder
        +elsize
        +names
        +fields
    }
    
    class BaseType {
        +box()
        +unbox()
        +coerce()
        +read()
        +store()
    }
    
    class W_Ufunc {
        +name
        +nin
        +nout
        +identity
        +call()
        +reduce()
    }
    
    W_NDimArray --> BaseConcreteArray: implementation
    BaseConcreteArray --> W_Dtype: dtype
    W_Dtype --> BaseType: itemtype
    W_Ufunc ..> W_NDimArray: operates on
```

Sources:
- `pypy/module/micronumpy/ndarray.py`
- `pypy/module/micronumpy/concrete.py`
- `pypy/module/micronumpy/descriptor.py`
- `pypy/module/micronumpy/types.py`
- `pypy/module/micronumpy/ufuncs.py`

### Data Types

MicroNumPy implements NumPy's data types as RPython classes:

- `BaseType` [pypy/module/micronumpy/types.py:137-212](): The base class for all data types, defining the core interface.
- `Primitive` [pypy/module/micronumpy/types.py:158-206](): Base class for primitive data types.
- `Integer` [pypy/module/micronumpy/types.py:461-607](): Base class for integer types.
- `Float` [pypy/module/micronumpy/types.py:739-1093](): Base class for floating-point types.
- `ComplexFloating` [pypy/module/micronumpy/types.py:1156-1294](): Base class for complex types.

Specific types are implemented as subclasses, such as:
- `Int8` [pypy/module/micronumpy/types.py:608-615]()
- `UInt8` [pypy/module/micronumpy/types.py:616-624]()
- `Float32` [pypy/module/micronumpy/types.py:1138-1146]()
- `Float64` [pypy/module/micronumpy/types.py:1147-1155]()

Sources:
- `pypy/module/micronumpy/types.py`
- `pypy/module/micronumpy/test/test_dtypes.py`
- `pypy/module/micronumpy/test/test_scalar.py`

### N-dimensional Arrays

The core array object is `W_NDimArray` [pypy/module/micronumpy/ndarray.py:54-126](), which wraps an implementation object that handles the actual storage and operations:

- `BaseConcreteArray` [pypy/module/micronumpy/concrete.py:39-85](): Base class for array implementations.
- `ConcreteArray` [pypy/module/micronumpy/concrete.py:314-403](): A concrete implementation for regular arrays.
- `SliceArray` [pypy/module/micronumpy/concrete.py:538-591](): An implementation for array slices.

This separation allows for different array implementations with the same interface.

Sources:
- `pypy/module/micronumpy/ndarray.py`
- `pypy/module/micronumpy/concrete.py`
- `pypy/module/micronumpy/test/test_ndarray.py`

### Universal Functions (ufuncs)

Universal functions (ufuncs) are implemented as RPython classes:

- `W_Ufunc` [pypy/module/micronumpy/ufuncs.py:87-159](): Base class for all ufuncs.
- `W_Ufunc1` [pypy/module/micronumpy/ufuncs.py:162-322](): Base class for unary ufuncs (like `sin`, `cos`).
- `W_Ufunc2` [pypy/module/micronumpy/ufuncs.py:325-471](): Base class for binary ufuncs (like `add`, `multiply`).

These classes implement the core functionality of NumPy's ufuncs, such as broadcasting, type promotion, and reduction operations.

Sources:
- `pypy/module/micronumpy/ufuncs.py`
- `pypy/module/micronumpy/test/test_ufuncs.py`

### JIT Optimization

MicroNumPy is designed to work well with PyPy's JIT compiler through several key techniques:

```mermaid
flowchart TD
    PythonCode["Python NumPy Code"] --> Interpreter["PyPy Interpreter"]
    Interpreter --> MicroNumPy["MicroNumPy"]
    MicroNumPy --> Operations["Array Operations"]
    Operations --> Traces["JIT Traces"]
    Traces --> Optimization["Optimization Passes"]
    Optimization --> LoopUnrolling["Loop Unrolling"]
    Optimization --> Vectorization["SIMD Vectorization"]
    Optimization --> Specialization["Type Specialization"]
    Optimization --> MachineCode["Optimized Machine Code"]
    MachineCode --> Execution["Fast Execution"]
```

The main optimization techniques are:

1. **Loop specialization** [pypy/module/micronumpy/loop.py:17-129](): Creating specialized loops for different array operations.
   
2. **JIT hints** and drivers [pypy/module/micronumpy/loop.py:131-160](): Adding hints for the JIT compiler to optimize loops:
   ```python
   call1_driver = jit.JitDriver(
       name='numpy_call1',
       greens=['shapelen', 'share_iterator', 'func', 'calc_dtype', 'res_dtype'],
       reds='auto', vectorize=True)
   ```

3. **Vectorization** [pypy/module/micronumpy/test/test_zjit.py:1-20](): Using SIMD instructions when available.

4. **Specialized iterators** [pypy/module/micronumpy/iterators.py](): Optimized for different access patterns.

Sources:
- `pypy/module/micronumpy/loop.py`
- `pypy/module/micronumpy/compile.py`
- `pypy/module/micronumpy/test/test_zjit.py`

## Other Standard Library Modules

### SQLite Module

PyPy implements the SQLite module (`_sqlite3`) using CFFI to interface with the SQLite C library. This approach avoids the CPython C API compatibility layer, resulting in better performance. The implementation can be found in [lib_pypy/_sqlite3.py]().

Key classes include:
- `Connection` [lib_pypy/_sqlite3.py:197-447]()
- `Cursor` [lib_pypy/_sqlite3.py:449-1161]()
- `Statement` [lib_pypy/_sqlite3.py:1163-1311]()

For more details, see [SQLite and Other Modules](#4.2).

Sources:
- `lib_pypy/_sqlite3.py`

## Performance Considerations

PyPy's standard library implementation is designed to work well with PyPy's JIT compiler. This leads to better performance compared to CPython for many operations.

### JIT Optimization

PyPy's JIT compiler can optimize the standard library code along with the application code. This is particularly beneficial for compute-intensive operations like array processing in NumPy. The JIT optimization is enabled by special annotations in the code, like `@jit.unroll_safe` [pypy/module/micronumpy/loop.py:76]().

### Memory Management

PyPy's garbage collector is different from CPython's reference counting approach. This affects the behavior of resources like file handles and sockets, which might not be closed immediately when they go out of scope. The implications of this for standard library modules are documented in [PyPy's documentation on differences from CPython](cpython_differences.html).

### Trade-offs

The choice of implementation strategy involves trade-offs between compatibility, performance, and maintainability. PyPy aims to be compatible with CPython's standard library while taking advantage of PyPy's unique features for better performance.

Sources:
- `pypy/doc/cpython_differences.rst`
- `pypy/doc/faq.rst`

## Conclusion

PyPy's approach to implementing the standard library is focused on leveraging its JIT compiler for better performance. It uses pure Python/RPython for most modules, CFFI for interfacing with C libraries, and special optimized implementations for performance-critical modules like NumPy.

MicroNumPy is a prime example of this approach, providing a highly optimized implementation of the NumPy API that takes full advantage of PyPy's JIT compiler.

---

