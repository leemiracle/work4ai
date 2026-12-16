<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · page 6 CPython Compatibility · fetched 2026-11-17 -->

# CPython Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mailmap](.mailmap)
- [LICENSE](LICENSE)
- [pypy/doc/conf.py](pypy/doc/conf.py)
- [pypy/doc/contributor.rst](pypy/doc/contributor.rst)
- [pypy/doc/index-of-release-notes.rst](pypy/doc/index-of-release-notes.rst)
- [pypy/doc/index-of-whatsnew.rst](pypy/doc/index-of-whatsnew.rst)
- [pypy/doc/release-v7.3.4.rst](pypy/doc/release-v7.3.4.rst)
- [pypy/doc/release-v7.3.6.rst](pypy/doc/release-v7.3.6.rst)
- [pypy/doc/requirements.txt](pypy/doc/requirements.txt)
- [pypy/doc/tool/makecontributor.py](pypy/doc/tool/makecontributor.py)
- [pypy/doc/whatsnew-pypy2-7.3.1.rst](pypy/doc/whatsnew-pypy2-7.3.1.rst)
- [pypy/doc/whatsnew-pypy2-7.3.4.rst](pypy/doc/whatsnew-pypy2-7.3.4.rst)
- [pypy/doc/whatsnew-pypy2-7.3.6.rst](pypy/doc/whatsnew-pypy2-7.3.6.rst)
- [pypy/doc/whatsnew-pypy3-7.3.1.rst](pypy/doc/whatsnew-pypy3-7.3.1.rst)
- [pypy/doc/whatsnew-pypy3-7.3.2.rst](pypy/doc/whatsnew-pypy3-7.3.2.rst)
- [pypy/doc/whatsnew-pypy3-7.3.3.rst](pypy/doc/whatsnew-pypy3-7.3.3.rst)
- [pypy/interpreter/interactive.py](pypy/interpreter/interactive.py)
- [pypy/module/cpyext/__init__.py](pypy/module/cpyext/__init__.py)
- [pypy/module/cpyext/api.py](pypy/module/cpyext/api.py)
- [pypy/module/cpyext/buffer.py](pypy/module/cpyext/buffer.py)
- [pypy/module/cpyext/classobject.py](pypy/module/cpyext/classobject.py)
- [pypy/module/cpyext/include/Python.h](pypy/module/cpyext/include/Python.h)
- [pypy/module/cpyext/include/memoryobject.h](pypy/module/cpyext/include/memoryobject.h)
- [pypy/module/cpyext/include/object.h](pypy/module/cpyext/include/object.h)
- [pypy/module/cpyext/include/patchlevel.h](pypy/module/cpyext/include/patchlevel.h)
- [pypy/module/cpyext/include/tupleobject.h](pypy/module/cpyext/include/tupleobject.h)
- [pypy/module/cpyext/memoryobject.py](pypy/module/cpyext/memoryobject.py)
- [pypy/module/cpyext/methodobject.py](pypy/module/cpyext/methodobject.py)
- [pypy/module/cpyext/modsupport.py](pypy/module/cpyext/modsupport.py)
- [pypy/module/cpyext/object.py](pypy/module/cpyext/object.py)
- [pypy/module/cpyext/pyerrors.py](pypy/module/cpyext/pyerrors.py)
- [pypy/module/cpyext/pyobject.py](pypy/module/cpyext/pyobject.py)
- [pypy/module/cpyext/slotdefs.py](pypy/module/cpyext/slotdefs.py)
- [pypy/module/cpyext/src/intobject.c](pypy/module/cpyext/src/intobject.c)
- [pypy/module/cpyext/src/object.c](pypy/module/cpyext/src/object.c)
- [pypy/module/cpyext/src/tupleobject.c](pypy/module/cpyext/src/tupleobject.c)
- [pypy/module/cpyext/state.py](pypy/module/cpyext/state.py)
- [pypy/module/cpyext/test/_sre.c](pypy/module/cpyext/test/_sre.c)
- [pypy/module/cpyext/test/buffer_test.c](pypy/module/cpyext/test/buffer_test.c)
- [pypy/module/cpyext/test/comparisons.c](pypy/module/cpyext/test/comparisons.c)
- [pypy/module/cpyext/test/date.c](pypy/module/cpyext/test/date.c)
- [pypy/module/cpyext/test/foo.c](pypy/module/cpyext/test/foo.c)
- [pypy/module/cpyext/test/foo3.c](pypy/module/cpyext/test/foo3.c)
- [pypy/module/cpyext/test/specmethdocstring.c](pypy/module/cpyext/test/specmethdocstring.c)
- [pypy/module/cpyext/test/test_api.py](pypy/module/cpyext/test/test_api.py)
- [pypy/module/cpyext/test/test_borrow.py](pypy/module/cpyext/test/test_borrow.py)
- [pypy/module/cpyext/test/test_classobject.py](pypy/module/cpyext/test/test_classobject.py)
- [pypy/module/cpyext/test/test_cpyext.py](pypy/module/cpyext/test/test_cpyext.py)
- [pypy/module/cpyext/test/test_import_module.c](pypy/module/cpyext/test/test_import_module.c)
- [pypy/module/cpyext/test/test_memoryobject.py](pypy/module/cpyext/test/test_memoryobject.py)
- [pypy/module/cpyext/test/test_methodobject.py](pypy/module/cpyext/test/test_methodobject.py)
- [pypy/module/cpyext/test/test_object.py](pypy/module/cpyext/test/test_object.py)
- [pypy/module/cpyext/test/test_pyerrors.py](pypy/module/cpyext/test/test_pyerrors.py)
- [pypy/module/cpyext/test/test_tupleobject.py](pypy/module/cpyext/test/test_tupleobject.py)
- [pypy/module/cpyext/test/test_typeobject.py](pypy/module/cpyext/test/test_typeobject.py)
- [pypy/module/cpyext/test/test_version.py](pypy/module/cpyext/test/test_version.py)
- [pypy/module/cpyext/tupleobject.py](pypy/module/cpyext/tupleobject.py)
- [pypy/module/cpyext/typeobject.py](pypy/module/cpyext/typeobject.py)
- [pypy/module/sys/test/test_version.py](pypy/module/sys/test/test_version.py)
- [pypy/module/sys/version.py](pypy/module/sys/version.py)
- [pypy/tool/clean_old_branches.py](pypy/tool/clean_old_branches.py)
- [pypy/tool/test/test_license.py](pypy/tool/test/test_license.py)
- [rpython/doc/conf.py](rpython/doc/conf.py)
- [rpython/doc/requirements.txt](rpython/doc/requirements.txt)
- [rpython/rlib/compilerinfo.py](rpython/rlib/compilerinfo.py)
- [rpython/rlib/test/test_compilerinfo.py](rpython/rlib/test/test_compilerinfo.py)
- [rpython/translator/c/src/commondefs.h](rpython/translator/c/src/commondefs.h)

</details>



This page documents how PyPy maintains compatibility with CPython, particularly focusing on the CPyExt module which provides a C API compatibility layer. This compatibility layer allows C extensions written for CPython to work with PyPy with minimal or no modifications.

If you're looking for information on version compatibility between PyPy and CPython, see [Version Management](#5.2).

## Overview of CPython Compatibility

PyPy aims to be compatible with CPython at both the Python language level and the C API level. While PyPy is designed from the ground up as a different implementation of Python, it provides compatibility layers to ensure that code written for CPython works correctly on PyPy.

```mermaid
graph TD
    subgraph "Python Code"
        PythonApp["Python Application"]
        PythonLibraries["Python Libraries"]
    end
    
    subgraph "Extension Modules"
        NativeExt["Native C Extensions"]
        PurePyExt["Pure Python Extensions"]
    end
    
    subgraph "PyPy Architecture"
        PyPyInterpreter["PyPy Interpreter"]
        JIT["JIT Compiler"]
        ObjSpace["Object Space"]
        CPyExt["CPyExt (C API Compatibility)"]
    end
    
    PythonApp --> PyPyInterpreter
    PythonLibraries --> PyPyInterpreter
    PurePyExt --> PyPyInterpreter
    NativeExt --> CPyExt
    CPyExt --> ObjSpace
    ObjSpace --> PyPyInterpreter
    PyPyInterpreter --> JIT
```

Sources: [pypy/module/cpyext/api.py](). [pypy/module/cpyext/__init__.py]().

## C API Compatibility Layer (CPyExt)

The CPyExt module implements CPython's C API for PyPy. It allows C extensions written for CPython to be used with PyPy without modification or recompilation.

### API Function Registration

At the core of CPyExt is the `cpython_api` decorator that registers functions as part of the CPython C API.

```python
@cpython_api(argtypes, restype, error=_NOT_SPECIFIED, header=DEFAULT_HEADER,
             gil=None, result_borrowed=False, result_is_ll=False):
    """
    Declares a function to be exported.
    - `argtypes`, `restype` are lltypes and describe the function signature.
    - `error` is the value returned when an applevel exception is raised.
    - `header` is the header file to export the function in.
    - set `gil` to "acquire", "release" or "around" to acquire the GIL,
      release the GIL, or both
    """
```

This decorator handles argument conversion, error handling, and GIL management for C API functions.

Sources: [pypy/module/cpyext/api.py:443-476]().

### Object Conversion

A critical part of the compatibility layer is the conversion between PyPy objects and CPython's C API objects:

```mermaid
graph LR
    subgraph "PyPy World"
        W_Root["W_Root (PyPy object)"]
        W_TypeObject["W_TypeObject"]
    end
    
    subgraph "Conversion Layer"
        direction LR
        as_pyobj["as_pyobj()"]
        from_ref["from_ref()"]
        track_reference["track_reference()"]
    end
    
    subgraph "C API World"
        PyObject["PyObject (C struct)"]
        PyTypeObject["PyTypeObject (C struct)"]
    end
    
    W_Root -->|"Convert to C"| as_pyobj
    as_pyobj -->|"Create/Get"| PyObject
    PyObject -->|"Convert to PyPy"| from_ref
    from_ref -->|"Get/Create"| W_Root
    
    W_Root -.->|"Link"| PyObject
```

Key functions:
- `as_pyobj(space, w_obj)`: Converts a PyPy object to a CPython PyObject
- `from_ref(space, ref)`: Converts a CPython PyObject to a PyPy object
- `track_reference(space, py_obj, w_obj)`: Links a CPython PyObject with a PyPy object

Sources: [pypy/module/cpyext/pyobject.py:211-254](), [pypy/module/cpyext/pyobject.py:291-313]().

### Reference Counting

PyPy uses a garbage collector rather than reference counting. However, for C API compatibility, it simulates reference counting for PyObjects:

```python
def track_reference(space, py_obj, w_obj):
    """
    Ties together a PyObject and an interpreter object.
    The PyObject's refcnt is increased by REFCNT_FROM_PYPY.
    """
    assert py_obj.c_ob_refcnt < rawrefcount.REFCNT_FROM_PYPY
    py_obj.c_ob_refcnt += rawrefcount.REFCNT_FROM_PYPY
    w_obj._cpyext_attach_pyobj(space, py_obj)
```

When a PyObject's reference count drops to zero, the object is deallocated:

```python
def _dealloc(space, obj):
    # This frees an object after its refcount dropped to zero
    assert obj.c_ob_refcnt == 0
    pto = obj.c_ob_type
    obj_voidp = rffi.cast(rffi.VOIDP, obj)
    try:
        generic_cpy_call(space, pto.c_tp_free, obj_voidp)
    finally:
        if pto.c_tp_flags & Py_TPFLAGS_HEAPTYPE:
            decref(space, rffi.cast(PyObject, pto))
```

Sources: [pypy/module/cpyext/pyobject.py:236-246](), [pypy/module/cpyext/object.py:50-60]().

## Type System Compatibility

### Type Objects

CPython represents Python types as PyTypeObject structures in C. PyPy provides the W_TypeObject class that is compatible with CPython's PyTypeObject:

```mermaid
graph TD
    subgraph "PyPy Type System"
        W_TypeObject["W_TypeObject"]
        Typedef["TypeDef"]
        Layout["Layout"]
    end
    
    subgraph "C API Type System"
        PyTypeObject["PyTypeObject"]
        PyTypeObjectPtr["PyTypeObjectPtr"]
        Slots["Function Slots (tp_*)"]
    end
    
    subgraph "Compatibility Layer"
        update_slots["update_all_slots()"]
        convert_method_defs["convert_method_defs()"]
        add_operators["add_operators()"]
    end
    
    W_TypeObject -->|"Associated with"| Typedef
    W_TypeObject -->|"Defines"| Layout
    
    W_TypeObject -->|"Creates/Maps to"| PyTypeObject
    PyTypeObject -->|"Pointer"| PyTypeObjectPtr
    PyTypeObject -->|"Contains"| Slots
    
    update_slots -->|"Fills"| Slots
    convert_method_defs -->|"Populates"| PyTypeObject
    add_operators -->|"Adds"| Slots
```

Sources: [pypy/module/cpyext/typeobject.py:309-340](), [pypy/module/cpyext/typeobject.py:568-607]().

### Type Slots

CPython uses function pointers called "slots" in PyTypeObject to implement type behavior. PyPy implements these slots with wrapper functions:

```python
class wrap_unaryfunc(W_PyCWrapperObject):
    def call(self, space, w_self, __args__):
        self.check_args(__args__, 0)
        func = self.get_func_to_call()
        func_unary = rffi.cast(unaryfunc, func)
        return generic_cpy_call(space, func_unary, w_self)
```

PyPy provides wrappers for different kinds of slots:
- `wrap_unaryfunc`: For unary functions like `__str__`
- `wrap_binaryfunc`: For binary functions like `__add__`
- `wrap_ternaryfunc`: For ternary functions like `__pow__`
- `wrap_inquiry`: For inquiry functions like `__nonzero__`
- And many more...

Sources: [pypy/module/cpyext/slotdefs.py:59-487]().

### Type Customization

C extensions can customize types by setting type slots. PyPy maps these customizations to its own type system:

```python
def update_all_slots(space, w_type, pto):
    # fill slots in pto
    for method_name, slot_name, slot_names, slot_apifunc in slotdefs_for_tp_slots:
        slot_func_helper = None
        w_descr = w_type.dict_w.get(method_name, None)
        if w_descr:
            # use the slot_apifunc (userslots) to lookup at runtime
            pass
        elif len(slot_names) == 1:
            # 'inherit' from tp_base
            slot_func_helper = getattr(pto.c_tp_base, slot_names[0])
        else:
            struct = getattr(pto.c_tp_base, slot_names[0])
            if struct:
                slot_func_helper = getattr(struct, slot_names[1])

        if not slot_func_helper:
            if not slot_apifunc:
                warn_missing_slot(space, method_name, slot_name, w_type)
                continue
            slot_func_helper = slot_apifunc.get_llhelper(space)
        fill_slot(space, pto, w_type, slot_names, slot_func_helper)
```

Sources: [pypy/module/cpyext/typeobject.py:309-340]().

## Method and Function Compatibility

### Method Object Representation

PyPy provides `W_PyCFunctionObject` and related classes to represent C functions in a way compatible with CPython:

```python
class W_PyCFunctionObject(W_Root):
    _immutable_fields_ = ["flags"]

    def __init__(self, space, ml, w_self, w_module=None):
        self.ml = ml
        self.name = rffi.charp2str(rffi.cast(rffi.CCHARP, self.ml.c_ml_name))
        self.flags = rffi.cast(lltype.Signed, self.ml.c_ml_flags)
        self.w_self = w_self
        self.w_module = w_module
```

Different method types are represented by specific classes:
- `W_PyCFunctionObject`: Regular C functions
- `W_PyCMethodObject`: Methods bound to a type
- `W_PyCClassMethodObject`: Class methods
- `W_PyCWrapperObject`: Wrapper for slot functions

Sources: [pypy/module/cpyext/methodobject.py:60-70](), [pypy/module/cpyext/methodobject.py:156-190]().

### Method Calling Conventions

CPython has specific calling conventions for functions. PyPy implements these conventions:

```python
def call(self, space, w_self, __args__):
    flags = self.flags & ~(METH_CLASS | METH_STATIC | METH_COEXIST)
    length = len(__args__.arguments_w)
    if not flags & METH_KEYWORDS and __args__.keywords:
        raise oefmt(space.w_TypeError,
                    "%s() takes no keyword arguments", self.name)
    if flags & METH_KEYWORDS:
        return self.call_keywords(space, w_self, __args__)
    elif flags & METH_NOARGS:
        if length == 0:
            return self.call_noargs(space, w_self, __args__)
        raise oefmt(space.w_TypeError,
                    "%s() takes no arguments", self.name)
    elif flags & METH_O:
        if length != 1:
            raise oefmt(space.w_TypeError,
                        "%s() takes exactly one argument (%d given)",
                        self.name, length)
        return self.call_o(space, w_self, __args__)
    elif flags & METH_VARARGS:
        return self.call_varargs(space, w_self, __args__)
    else:
        return self.call_oldargs(space, w_self, __args__)
```

Sources: [pypy/module/cpyext/methodobject.py:70-95]().

## Version Compatibility

PyPy maintains version information that matches CPython to ensure compatibility:

```python
CPYTHON_VERSION            = (2, 7, 18, "final", 0)
CPYTHON_API_VERSION        = 1013
```

This allows C extensions that check the Python version to find the expected version.

Sources: [pypy/module/sys/version.py:8-10](), [pypy/module/cpyext/include/patchlevel.h:21-26]().

## Testing and Verification

PyPy has a comprehensive test suite to verify its CPython compatibility:

```python
class AppTestCpythonExtensionBase(LeakCheckingTest):
    # Test base class for testing C API extensions
    # ...
```

These tests ensure that C extensions work correctly with PyPy.

Sources: [pypy/module/cpyext/test/test_cpyext.py:230-383]().

## Limitations and Differences

While PyPy strives for compatibility with CPython, there are some limitations and differences:

### Known Limitations

- Some C API functions may behave slightly differently
- Extensions that rely on CPython implementation details may not work
- Some extensions may require minor modifications
- Performance characteristics may differ from CPython

### Memory Management Differences

PyPy uses a garbage collector instead of reference counting, which can lead to differences in object lifetime behavior. CPyExt provides a compatibility layer to bridge this gap.

### Debugging and Error Handling

Error handling in PyPy's CPyExt may differ from CPython:

```python
@slot_function([PyObject], lltype.Void)
def wrapper_dealloc(space, py_obj):
    from pypy.module.cpyext.object import _dealloc
    py_descr = cts.cast('PyDescrObject*', py_obj)
    if py_descr:
        decref(space, py_descr.c_d_type)
        decref(space, py_descr.c_d_name)
        py_wrapperdescr = cts.cast('PyWrapperDescrObject*', py_obj)
        if py_wrapperdescr.c_d_base:
            lltype.free(py_wrapperdescr.c_d_base, flavor="raw", track_allocation=False)
            py_wrapperdescr.c_d_base = rffi.cast(cts.gettype('struct wrapperbase*'), 0)
    _dealloc(space, py_obj)
```

Sources: [pypy/module/cpyext/typeobject.py:259-270]().

## Best Practices for C Extension Compatibility

To maximize compatibility between CPython and PyPy for C extensions:

1. Use the Python C API as documented and avoid implementation-specific details
2. Don't assume CPython's reference counting behavior
3. Use the buffer protocol properly for memory sharing
4. Test your extension with both CPython and PyPy

## Conclusion

PyPy's CPython compatibility layer (CPyExt) provides a high level of compatibility with CPython's C API, allowing most C extensions to work with PyPy with minimal or no modifications. The compatibility layer handles object conversion, type system mapping, and reference counting in a way that bridges the gap between PyPy's architecture and CPython's API expectations.

---

