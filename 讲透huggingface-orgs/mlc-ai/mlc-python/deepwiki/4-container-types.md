<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-python · page 4 Container Types · fetched 2026-11-18 -->

# Container Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mlc/core/dict.h](include/mlc/core/dict.h)
- [include/mlc/core/list.h](include/mlc/core/list.h)
- [python/mlc/core/dict.py](python/mlc/core/dict.py)
- [tests/python/test_core_dict.py](tests/python/test_core_dict.py)

</details>



The MLC Python framework provides container types that enable efficient data structure management across Python and C++ boundaries. This page documents the container abstractions provided in MLC and their fundamental design principles.

For information about how these containers are integrated with the Python dataclass system, see [Dataclasses](#5.1).

## Overview

MLC offers two primary container types with both typed and untyped variants:

1. **List** - A sequential, indexed collection similar to Python's `list` 
2. **Dict** - A key-value mapping similar to Python's `dict`

These containers support common operations like iteration, insertion, deletion, and lookup with consistent APIs across Python and C++. The containers are implemented in C++ for performance while providing Pythonic interfaces.

```mermaid
classDiagram
    class "Object" {
        Base class for all objects
    }
    
    class "ObjectRef" {
        Reference to Object
        +get()
        +defined()
    }
    
    class "UListObj" {
        +push_back(Any)
        +operator[](int64_t)
        +size()
    }
    
    class "ListObj~T~" {
        +push_back(T)
        +operator[](int64_t): T
        +size()
    }
    
    class "UList" {
        +push_back(Any)
        +operator[](int64_t)
        +size()
    }
    
    class "List~T~" {
        +push_back(T)
        +operator[](int64_t): T
        +size()
    }
    
    class "UDictObj" {
        +operator[](Any): Any&
        +size()
    }
    
    class "DictObj~K,V~" {
        +operator[](K): V
        +size()
    }
    
    class "UDict" {
        +operator[](Any): Any&
        +size()
    }
    
    class "Dict~K,V~" {
        +operator[](K): V
        +size()
    }
    
    Object <|-- UListObj
    Object <|-- UDictObj
    UListObj <|-- ListObj~T~
    UDictObj <|-- DictObj~K,V~
    
    ObjectRef <|-- UList
    ObjectRef <|-- UDict
    UList <|-- List~T~
    UDict <|-- Dict~K,V~
    
    UList o-- UListObj : references
    List~T~ o-- ListObj~T~ : references
    UDict o-- UDictObj : references
    Dict~K,V~ o-- DictObj~K,V~ : references
```

Sources: [include/mlc/core/list.h](), [include/mlc/core/dict.h]()

## Common Container Features

Both List and Dict containers share several common design principles and features:

1. **Object-Based Design**: All containers inherit from the `Object` base class, providing them with type information and memory management.

2. **Typed and Untyped Variants**:
   - Untyped (`UList`/`UDict`) - Can store any value type, similar to Python's dynamic typing
   - Typed (`List<T>`/`Dict<K,V>`) - Type-safe variants for use in C++ and statically-typed Python

3. **Reference Semantics**: Containers use reference semantics through `ObjectRef` to manage memory safely.

4. **Standard Container Interface**: Support for common operations like `size()`, `empty()`, iteration, and element access.

5. **Freezing**: Containers can be frozen to make them immutable after construction.

```mermaid
flowchart TB
    subgraph "Container Features"
        Typed["Typed/Untyped Variants"]
        ObjRef["Reference Semantics"]
        Iteration["Standard Iteration"]
        Access["Element Access"]
        Freeze["Freezability"]
    end
    
    subgraph "Implementation"
        CPP["C++ Implementation"]
        PY["Python Interface"]
    end
    
    subgraph "Internal Structure"
        ObjSystem["Object System"]
        Memory["Memory Management"]
        TypeInfo["Type Information"]
    end
    
    Typed --> CPP
    Typed --> PY
    ObjRef --> Memory
    Iteration --> CPP
    Iteration --> PY
    Access --> CPP
    Access --> PY
    Freeze --> CPP
    Freeze --> PY
    
    CPP --> ObjSystem
    CPP --> Memory
    CPP --> TypeInfo
    PY --> CPP
```

Sources: [include/mlc/core/list.h](), [include/mlc/core/dict.h](), [python/mlc/core/dict.py]()

### Container Interfaces

Each container type provides interfaces for both Python and C++:

#### C++ Interface:
```cpp
// Common operations in both List and Dict
size()       // Returns number of elements
empty()      // Checks if container is empty
begin()      // Returns iterator to beginning
end()        // Returns iterator to end
clear()      // Removes all elements
```

#### Python Interface:
```python
# Common Python methods and properties
len(container)      # Size of container
container.frozen    # Whether container is frozen
container.freeze()  # Make container immutable
```

Both containers also provide methods to convert between typed and untyped variants:

- `UList::AsTyped<T>()` - Convert an untyped list to a typed list
- `UDict::AsTyped<K,V>()` - Convert an untyped dictionary to a typed dictionary  

Sources: [include/mlc/core/list.h:300-314](), [include/mlc/core/dict.h:302-317]()

## List Container

The List container is a sequential collection providing random access to elements through indices.

### List Class Hierarchy

```mermaid
classDiagram
    class "ListBase" {
        <<C++>>
        #size: int64_t
        #capacity: int64_t
        #data: void*
        #frozen: int32_t
        #Resize(int64_t)
        #Append(Any)
        #Insert(int64_t, Any)
    }
    
    class "UListObj" {
        <<C++>>
        +push_back(Any)
        +pop_back()
        +operator[](int64_t): Any&
        +size(): int64_t
        +AsTyped~T~(): ListObj~T~*
    }
    
    class "ListObj~T~" {
        <<C++>>
        +push_back(T)
        +pop_back()
        +operator[](int64_t): T
        +Set(int64_t, T)
        +size(): int64_t
    }
    
    class "UList" {
        <<C++/Python>>
        +push_back(Any)
        +pop_back()
        +operator[](int64_t)
        +size(): int64_t
        +AsTyped~T~(): List~T~
        +py(): list
    }
    
    class "List~T~" {
        <<C++/Python>>
        +push_back(T)
        +pop_back()
        +operator[](int64_t): T
        +Set(int64_t, T)
        +size(): int64_t
        +py(): list
    }
    
    ListBase <|-- UListObj
    UListObj <|-- ListObj~T~
    UListObj <-- UList : references
    ListObj~T~ <-- List~T~ : references
    UList <|-- List~T~
```

Sources: [include/mlc/core/list.h:12-191](), [include/mlc/core/list.h:193-299]()

### List Operations

The list container provides the following key operations:

1. **Element Access**:
   - `operator[]` - Access element by index
   - `front()` / `back()` - Access first/last element

2. **Modification**:
   - `push_back()` / `append()` - Add element to end
   - `pop_back()` - Remove last element
   - `insert()` - Add element at specific position
   - `erase()` - Remove element at specific position
   - `clear()` - Remove all elements

3. **Capacity Management**:
   - `size()` - Number of elements
   - `capacity()` - Total capacity
   - `reserve()` - Reserve memory
   - `resize()` - Change size of list

4. **Iteration**:
   - Standard C++ iteration with `begin()` and `end()`
   - Python iteration with `__iter__`

Sources: [include/mlc/core/list.h:29-42](), [include/mlc/core/list.h:139-153]()

### List Usage Example

In Python:
```python
from mlc import List

# Create a list
my_list = List()
my_list.append(1)
my_list.append(2)

# Access elements
first = my_list[0]  # 1
second = my_list[1]  # 2

# Iterate
for item in my_list:
    print(item)

# Make immutable
my_list.freeze()
```

## Dictionary Container

The Dictionary container is a key-value mapping providing efficient lookup by key.

### Dictionary Class Hierarchy

```mermaid
classDiagram
    class "DictBase" {
        <<C++>>
        #size: int64_t
        #capacity: int64_t
        #data: void*
        #frozen: int32_t
        #Clear()
        #IterateAll()
    }
    
    class "UDictObj" {
        <<C++>>
        +operator[](Any): Any&
        +at(Any): Any&
        +erase(Any)
        +size(): int64_t
        +AsTyped~K,V~(): DictObj~K,V~*
    }
    
    class "DictObj~K,V~" {
        <<C++>>
        +operator[](K): V
        +at(K): V
        +erase(K)
        +Set(K, V)
        +size(): int64_t
    }
    
    class "UDict" {
        <<C++/Python>>
        +operator[](Any): Any&
        +erase(Any)
        +size(): int64_t
        +AsTyped~K,V~(): Dict~K,V~
        +py(): dict
    }
    
    class "Dict~K,V~" {
        <<C++/Python>>
        +operator[](K): V
        +erase(K)
        +Set(K, V)
        +size(): int64_t
        +py(): dict
    }
    
    class "Dict" {
        <<Python>>
        +keys()
        +values()
        +items()
        +get(key, default=None)
        +pop(key, default=Unspecified)
        +setdefault(key, default=None)
    }
    
    DictBase <|-- UDictObj
    UDictObj <|-- DictObj~K,V~
    UDictObj <-- UDict : references
    DictObj~K,V~ <-- Dict~K,V~ : references
    UDict <|-- Dict~K,V~
    UDict <-- Dict : implementation
```

Sources: [include/mlc/core/dict.h:10-159](), [include/mlc/core/dict.h:161-300](), [python/mlc/core/dict.py:26-160]()

### Dictionary Operations

The dictionary container provides the following key operations:

1. **Element Access**:
   - `operator[]` / `at()` - Access value by key
   - `find()` - Search for key and return iterator

2. **Modification**:
   - `operator[]` - Insert or update key-value pair
   - `erase()` - Remove entry by key
   - `clear()` - Remove all entries

3. **Queries**:
   - `size()` - Number of entries
   - `empty()` - Check if dictionary is empty
   - `count()` - Check if key exists

4. **Iteration**:
   - Standard C++ iteration with `begin()` and `end()`
   - Python iteration with `keys()`, `values()`, and `items()`

Sources: [include/mlc/core/dict.h:23-30](), [include/mlc/core/dict.h:122-141](), [python/mlc/core/dict.py:50-81]()

### Dictionary Python Features

The Python `Dict` class provides additional Pythonic features:

1. **View Methods**:
   - `keys()` - View of dictionary keys
   - `values()` - View of dictionary values
   - `items()` - View of key-value pairs

2. **Helper Methods**:
   - `get(key, default=None)` - Access with default value
   - `pop(key, default)` - Remove and return value
   - `setdefault(key, default=None)` - Set if key not present

3. **Python Integration**:
   - Implements the Python `Mapping` ABC
   - Provides equality comparison with Python dictionaries
   - `py()` - Convert to native Python dict

Sources: [python/mlc/core/dict.py:74-147](), [python/mlc/core/dict.py:159-160]()

### Dictionary Usage Example

In Python:
```python
from mlc import Dict

# Create a dictionary
my_dict = Dict()
my_dict["key1"] = "value1"
my_dict["key2"] = "value2"

# Access values
value1 = my_dict["key1"]  # "value1"
value2 = my_dict.get("key2")  # "value2"
default = my_dict.get("nonexistent", "default")  # "default"

# Iterate
for key in my_dict:
    print(key, my_dict[key])

for key, value in my_dict.items():
    print(key, value)

# Make immutable
my_dict.freeze()
```

## Container Memory Management

Both containers leverage MLC's object system for memory management:

```mermaid
flowchart TD
    subgraph "Container Creation"
        PyCreate["Create in Python"]
        CppCreate["Create in C++"]
    end
    
    subgraph "Memory Management"
        Alloc["Allocate Memory"]
        Obj["Create Object"]
        RefCount["Initialize Reference Count"]
        Wrap["Wrap in ObjectRef"]
    end
    
    subgraph "Lifecycle"
        Use["Use Container"]
        Freeze["Optional: Freeze"]
        RefDec["Decrease References"]
        Dealloc["Deallocate When Zero Refs"]
    end
    
    PyCreate --> Alloc
    CppCreate --> Alloc
    Alloc --> Obj
    Obj --> RefCount
    RefCount --> Wrap
    Wrap --> Use
    Use --> Freeze
    Use --> RefDec
    RefDec --> Dealloc
```

Sources: [include/mlc/core/list.h:125-126](), [include/mlc/core/dict.h:115-116]()

## Type Conversion and Safety

The container system provides type conversion between untyped and typed variants through the `AsTyped<>()` method. This enables:

1. **Dynamic to Static Typing**: Convert containers with runtime type checking
2. **Type Verification**: Ensure container elements match expected types
3. **Cross-Language Interoperability**: Allow containers created in Python to be used with type safety in C++

When conversion fails due to type mismatch, a `NestedTypeError` is thrown with descriptive error messages.

Sources: [include/mlc/core/list.h:300-314](), [include/mlc/core/dict.h:302-317]()

## Summary

MLC's container types provide efficient, type-safe data structures that work seamlessly across Python and C++. They combine the flexibility of Python's dynamic typing with the performance and safety of C++'s static typing, making them ideal for machine learning compilation workflows that need to bridge these two languages.

The design balances simplicity, efficiency, and usability while integrating with MLC's core object system. Whether you need a simple list or a complex dictionary, these containers provide consistent interfaces across language boundaries.

---

