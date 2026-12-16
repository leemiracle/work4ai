<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-python · page 2 Core Object System · fetched 2026-11-18 -->

# Core Object System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mlc/base/ref.h](include/mlc/base/ref.h)
- [include/mlc/base/utils.h](include/mlc/base/utils.h)
- [include/mlc/core/object.h](include/mlc/core/object.h)
- [python/mlc/core/object.py](python/mlc/core/object.py)
- [tests/python/test_dataclasses_structure.py](tests/python/test_dataclasses_structure.py)

</details>



The Core Object System provides the foundational architecture for all data structures in MLC Python. It bridges Python and C++ code with a unified object model that supports reference counting, dynamic typing, and structural operations. This system enables the development of complex AI compilers and runtimes with seamless interoperability between languages.

For information about Python-C++ interoperability mechanisms built on top of this core system, see [Python-C++ Interoperability](#3). For details on specific container types that leverage this infrastructure, see [Container Types](#4).

## System Overview

The Core Object System implements a reference-counted object model that serves as the backbone for all MLC Python data structures. It provides a consistent interface across language boundaries and enables efficient memory management.

```mermaid
classDiagram
    class Object {
        +_mlc_header: MLCAny
        +GetTypeKey(): const char*
        +GetTypeIndex(): int32_t
        +str(): Str
        +__str__(): std::string
    }

    class ObjectRef {
        -ptr: MLCAny*
        +get(): Object*
        +defined(): bool
        +same_as(ObjectRef): bool
        +IsInstance~T~(): bool
        +as~T~(): T*
        +DynCast~T~(): T*
    }

    class MLCAny {
        +type_index: int32_t
        +ref_cnt: int32_t
        +v: MLCValue
        +type_code: int32_t
    }

    class PyAny {
        +_mlc_any: MLCAny*
        +_mlc_address: int
        +id_: int
        +is_(Object): bool
        +eq_s(Object): bool
        +hash_s(): int
    }

    Object o-- MLCAny : contains
    ObjectRef --> Object : references
    PyAny --> MLCAny : wraps
    
    note for Object "Base C++ class for all objects"
    note for ObjectRef "Reference-counted pointer in C++"
    note for MLCAny "Header for all managed objects"
    note for PyAny "Python wrapper for C++ objects"
```

Sources: [include/mlc/core/object.h:54-73](), [include/mlc/core/object.h:183-189](), [python/mlc/core/object.py:8-16]()

## Object and Reference Types

The system defines two primary abstractions:

1. **Object**: The base class for all objects in the system, providing fundamental identity and type information.
2. **ObjectRef**: A reference-counted smart pointer that manages object lifecycle.

### Object Class

The `Object` class serves as the root of the object hierarchy. Every object in the system inherits from this class, which provides:

- Type information through `GetTypeKey()` and `GetTypeIndex()`
- String representation through `str()` and `__str__()`
- Base structure for all data objects

In C++, the `Object` class contains an `_mlc_header` field of type `MLCAny`, which stores reference counting and type information. In Python, the `Object` class is accessible through the `PyAny` wrapper.

Sources: [include/mlc/core/object.h:54-73](), [python/mlc/core/object.py:8-16]()

### ObjectRef Class

The `ObjectRef` class provides reference-counted access to objects. It works similarly to `std::shared_ptr` in C++ but with additional features:

- Dynamic type checking through `IsInstance<T>()` and `DynCast<T>()`
- Null checking with `defined()`
- Object identity comparison with `same_as()`

```mermaid
sequenceDiagram
    participant Client
    participant ObjectRef as "ObjectRef"
    participant Object as "Object instance"
    participant RefCount as "Reference counting"
    
    Client->>ObjectRef: Create ObjectRef
    ObjectRef->>Object: Reference object
    ObjectRef->>RefCount: IncRef()
    
    Client->>ObjectRef: Copy ObjectRef
    ObjectRef->>RefCount: IncRef()
    
    Client->>ObjectRef: Destroy ObjectRef
    ObjectRef->>RefCount: DecRef()
    
    Client->>ObjectRef: Last reference destroyed
    ObjectRef->>RefCount: DecRef()
    RefCount->>Object: Delete object when ref_cnt=0
```

Sources: [include/mlc/core/object.h:78-189](), [include/mlc/base/utils.h:177-235]()

## Type System

The Core Object System implements a dynamic type system that enables runtime type checking and reflection. The type system is based on several key components:

### Type Registration and Information

Every type in the system has:

- A unique `type_key` (string identifier)
- A `type_index` (numeric identifier)
- A hierarchy of parent types
- Reflection information for fields and methods

Types are registered at program initialization through the `TypeRegister` function, which creates and stores `MLCTypeInfo` structures.

```mermaid
classDiagram
    class MLCTypeInfo {
        +type_key: const char*
        +type_index: int32_t
        +parent_index: int32_t
        +type_ancestors: int32_t*
        +num_ancestors: int32_t
    }
    
    class TypeRegistration {
        +TypeRegister(parent_index, type_index, type_key): MLCTypeInfo*
        +GetTypeInfo(type_key): MLCTypeInfo*
        +GetTypeKey(type_index): const char*
    }
    
    class MLC_DEF_STATIC_TYPE {
        <<macro>>
        +_type_key: const char*
        +_type_info: MLCTypeInfo*
        +_type_index: int32_t
        +_type_depth: int32_t
        +_type_parent: ParentType
    }
    
    TypeRegistration --> MLCTypeInfo : creates
    MLC_DEF_STATIC_TYPE --> TypeRegistration : uses
```

The type system allows objects to be identified by their type at runtime, enabling:

- Type-safe casting with `DynCast<T>()`
- Type checking with `IsInstance<T>()`
- Type information queries with `GetTypeKey()` and `GetTypeIndex()`

Sources: [include/mlc/core/object.h:25-52](), [include/mlc/base/ref.h:9-51]()

## Reference Counting and Memory Management

Memory management in the Core Object System is handled through reference counting:

1. When an object is created, its reference count is initialized to 1
2. When a new reference is created, `IncRef()` is called to increment the count
3. When a reference is destroyed, `DecRef()` is called to decrement the count
4. When the reference count reaches 0, the object is deleted

The reference counting logic is implemented in the `IncRef()` and `DecRef()` functions, which operate on the `ref_cnt` field of the `MLCAny` header.

```mermaid
flowchart TD
    Start["Object Creation"] --> Initialize["Initialize ref_cnt to 1"]
    
    Initialize --> NewRef["Create new ObjectRef"]
    NewRef --> IncRef["IncRef(): ref_cnt++"]
    IncRef --> Use["Use object"]
    
    Use --> Destroy["Destroy ObjectRef"]
    Destroy --> DecRef["DecRef(): ref_cnt--"]
    
    DecRef --> Check{"ref_cnt == 0?"}
    Check -->|Yes| Delete["Delete object"]
    Check -->|No| Continue["Object persists"]
```

Sources: [include/mlc/base/utils.h:177-235](), [include/mlc/base/ref.h:57-99]()

## Structural Operations

The Core Object System provides structural operations that allow deep comparison and manipulation of object hierarchies:

### Structural Equality and Hashing

The system supports structural equality comparison with:

- `eq_s()`: Compares objects structurally
- `hash_s()`: Generates consistent hash codes based on structure

These operations can be configured to handle free variables in different ways:

- `bind_free_vars=True`: Treats unbound variables as equal if they have the same structure
- `bind_free_vars=False`: Treats unbound variables as unequal

```
Object1.eq_s(Object2, bind_free_vars=True)  // Structural equality with variable binding
Object1.hash_s()  // Structural hash code
```

### Deep Copying

Objects can be deep-copied with:

- `__copy__()`: Shallow copy
- `__deepcopy__()`: Deep copy
- `__replace__(**changes)`: Copy with specific field changes

Sources: [python/mlc/core/object.py:30-57](), [tests/python/test_dataclasses_structure.py:74-86]()

## Python Integration

The Core Object System seamlessly bridges Python and C++ code:

### Python Wrapper

In Python, C++ objects are accessed through the `PyAny` class, which wraps a pointer to an `MLCAny` object:

- `id_`: Provides a unique identifier for the object
- `is_()`: Checks object identity
- `eq_s()` and `hash_s()`: Provides structural operations
- `eq_ptr()`: Compares object pointers

### Attribute Access

Python attribute access is mapped to C++ fields and methods:

- `_mlc_getattr()`: Gets attribute values
- `_mlc_setattr()`: Sets attribute values
- `swap()`: Exchanges object contents

This allows Python code to work with C++ objects as if they were native Python objects.

```python
# Example of using Object in Python
obj = SomeObject(field1="value")
obj.field1  # Calls _mlc_getattr
obj.field1 = "new_value"  # Calls _mlc_setattr
obj.eq_s(other_obj)  # Structural equality
```

Sources: [python/mlc/core/object.py:75-98]()

## Error Handling

The Core Object System includes an exception handling mechanism that bridges C++ and Python error reporting:

```mermaid
flowchart LR
    subgraph "C++ Side"
        CppError["MLC_THROW(ErrorKind)"]
        ErrorBuilder["ErrorBuilder"]
        Exception["Exception class"]
    end
    
    subgraph "Python Side"
        PyException["Python Exception"]
    end
    
    CppError --> ErrorBuilder
    ErrorBuilder --> Exception
    Exception --> PyException
```

The error handling system uses:

- `MLC_THROW(ErrorKind)`: Macro for throwing typed exceptions
- `Exception` class: C++ exception with reference to error object
- Error propagation across language boundaries

Sources: [include/mlc/core/object.h:192-224](), [include/mlc/base/utils.h:90-111]()

## Usage Examples

Here are some common patterns for using the Core Object System:

### Creating and Using Objects

```cpp
// In C++
ObjectRef obj = Ref<MyClass>::New(arg1, arg2);
obj->SomeMethod();

// Type checking and casting
if (obj.IsInstance<DerivedClass>()) {
    DerivedClass* derived = obj.DynCast<DerivedClass>();
    derived->SpecialMethod();
}
```

```python
# In Python
obj = MyClass(arg1=arg2)
obj.some_method()

# Structural operations
if obj.eq_s(other_obj, bind_free_vars=True):
    print("Structurally equal!")

# Deep copying
new_obj = obj.__deepcopy__(None)
```

### Implementing New Types

When implementing a new type in the system:

1. Define the C++ class inheriting from `Object`
2. Use `MLC_DEF_STATIC_TYPE` to register type information
3. Implement the Python wrapper using dataclasses
4. Implement structural operations for your type

This architecture enables seamless interoperability between Python and C++ code, with consistent behavior across language boundaries.

---

