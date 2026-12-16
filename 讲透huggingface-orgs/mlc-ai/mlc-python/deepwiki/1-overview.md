<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-python · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cpp/dep_graph.h](cpp/dep_graph.h)
- [pyproject.toml](pyproject.toml)
- [python/mlc/__init__.py](python/mlc/__init__.py)
- [python/mlc/core/__init__.py](python/mlc/core/__init__.py)
- [python/mlc/core/dep_graph.py](python/mlc/core/dep_graph.py)
- [tests/python/test_core_dep_graph.py](tests/python/test_core_dep_graph.py)

</details>



MLC Python is a Python-first toolkit designed for developing AI compilers, runtimes, and compound AI systems. It provides a comprehensive framework that bridges Python and C++ code, enabling developers to create high-performance, type-safe AI systems with the productivity benefits of Python.

This document provides a high-level overview of the MLC Python repository, its architecture, and its key components. For more detailed information about specific subsystems, please refer to their respective pages in this documentation.

## Purpose and Scope

MLC Python serves several key purposes:

1. Enabling Python-first development of AI compilers and systems with hybrid Python-C++ interoperability
2. Providing a robust dataclass system with strict type checking and structural operations
3. Supporting seamless serialization and text representation of intermediate representations (IRs)
4. Facilitating gradual migration from pure Python prototypes to optimized C++ implementations

For detailed installation instructions and setup, see [Installation and Setup](#1.2).

## Architecture Overview

MLC Python is organized into three main layers that work together to provide seamless integration between Python and C++.

```mermaid
flowchart TD
    subgraph "Python Interface Layer"
        PythonAPI["Python API"]
        DataClasses["Dataclasses System"]
        Printer["IR Printer & AST"]
        Containers["Container Types (List, Dict)"]
        TensorAPI["Tensor API"]
        DepGraph["Dependency Graph"]
    end
    
    subgraph "C/C++ Core Layer"
        TypeSystem["Dynamic Type System"]
        Registry["Type Registry & VTable"]
        Structures["Structural Operations"]
        Objects["Object & ObjectRef"]
        ErrorHandling["Error Handling"]
        CContainers["C++ Containers (List, Dict)"]
        TensorImpl["Tensor Implementation"]
    end
    
    subgraph "Bridge Layer"
        Cython["Cython Bindings"]
        CAPI["C API"]
    end
    
    PythonAPI -->|"uses"| DataClasses
    PythonAPI -->|"uses"| Containers
    PythonAPI -->|"uses"| Printer
    PythonAPI -->|"uses"| TensorAPI
    PythonAPI -->|"uses"| DepGraph
    
    DataClasses -->|"translates to"| Cython
    Containers -->|"translates to"| Cython
    Printer -->|"translates to"| Cython
    TensorAPI -->|"translates to"| Cython
    DepGraph -->|"translates to"| Cython
    
    Cython -->|"interfaces with"| CAPI
    
    CAPI -->|"accesses"| TypeSystem
    CAPI -->|"accesses"| Registry
    CAPI -->|"accesses"| Structures
    CAPI -->|"accesses"| Objects
    CAPI -->|"accesses"| ErrorHandling
    CAPI -->|"accesses"| CContainers
    CAPI -->|"accesses"| TensorImpl
    
    Registry -->|"uses"| TypeSystem
    Structures -->|"uses"| Objects
    CContainers -->|"uses"| Objects
    TensorImpl -->|"uses"| Objects
```

Sources: [CMakeLists.txt:1-190](), [README.md:1-188](), [python/mlc/__init__.py:1-27]()

### Core Components

The MLC Python framework consists of several key components that work together:

1. **Core Object System**: The foundation that underlies all data structures in MLC, providing a dynamic type system for runtime type information and polymorphic behavior. See [Core Object System](#2) for details.

2. **Python-C++ Interoperability**: The bridge that enables zero-copy data sharing between Python and C++ code, allowing for gradual migration from Python to C++. See [Python-C++ Interoperability](#3) for details.

3. **Container Types**: Collection data structures like `List` and `Dict` with both typed and untyped variants, implemented efficiently in C++ but exposed as Python-friendly interfaces. See [Container Types](#4) for details.

4. **Data Representation**: Systems for representing structured data, including dataclasses, tensors, and device abstractions. See [Data Representation](#5) for details.

5. **Code Generation and IR**: Facilities for intermediate representation, code generation, and dependency graph management. See [Code Generation and IR](#6) for details.

## Core Object System

At the heart of MLC Python is a robust object system that enables rich type information exchange between Python and C++.

```mermaid
classDiagram
    class "Object" {
        +GetTypeKey()
        +__str__()
    }
    
    class "ObjectRef" {
        +get()
        +defined()
        +same_as()
    }
    
    class "TypeTable" {
        +TypeRegister()
        +GetTypeInfo()
        +SetFunc()
    }
    
    class "TypeInfo" {
        +type_key: str
        +type_index: int
        +fields: list
        +methods: list
    }
    
    class "PyClass" {
        +_mlc_type_info: TypeInfo
    }
    
    "Object" <-- "ObjectRef" : references
    "TypeTable" --> "TypeInfo" : manages
    "Object" --> "TypeInfo" : has type
    "PyClass" <|-- "Object" : inherits
```

Sources: [python/mlc/__init__.py:1-27](), [python/mlc/core/__init__.py:1-12]()

The `Object` class serves as the base for all managed objects in the system, while `ObjectRef` provides a reference-counted wrapper. The type system manages metadata about classes, facilitating runtime type checking and method dispatch.

## Dataclass System

MLC Python features a powerful dataclass system that provides strict type checking, automatic serialization, and seamless C++ interoperability.

```mermaid
flowchart TD
    subgraph "Python Code"
        PyClass["@py_class / @c_class Decorator"]
        PyDataClass["Python DataClass"]
    end
    
    subgraph "Cython Bridge"
        TypeRegistry["Type Registration"]
        FieldMapping["Field Mapping"]
        MethodBinding["Method Binding"]
    end
    
    subgraph "C++ Implementation"
        CPPStruct["C++ Struct"]
        TypeInfo["MLCTypeInfo"]
        Fields["Fields & Methods"]
    end
    
    PyClass -->|"creates"| PyDataClass
    PyDataClass -->|"registers with"| TypeRegistry
    PyDataClass -->|"maps fields to"| FieldMapping
    PyDataClass -->|"binds methods to"| MethodBinding
    
    TypeRegistry -->|"creates"| TypeInfo
    FieldMapping -->|"populates"| Fields
    MethodBinding -->|"populates"| Fields
    
    TypeInfo -->|"defines"| CPPStruct
    Fields -->|"describes"| CPPStruct
```

Sources: [README.md:31-68](), [python/mlc/__init__.py:1-27]()

Key features of the dataclass system include:

- Type safety with runtime type checking
- Automatic serialization to JSON and Python objects
- Structural operations for deep equality, hashing, and copying
- Seamless interoperability with C++ code

Example usage:

```python
import mlc.dataclasses as mlcd

@mlcd.py_class("demo.MyClass")
class MyClass(mlcd.PyClass):
  a: int
  b: str
  c: float | None

instance = MyClass(12, "test", c=None)
```

## Container Types

MLC Python provides container types like `List` and `Dict` that work efficiently across Python and C++.

```mermaid
classDiagram
    class "List~T~" {
        +push_back(T)
        +pop_back()
        +operator[](int64_t)
        +size()
        +frozen()
        +freeze()
    }
    
    class "UList" {
        +push_back(Any)
        +pop_back()
        +operator[](int64_t)
        +size()
        +AsTyped~T~()
    }
    
    class "Dict~K,V~" {
        +operator[](K)
        +keys()
        +values()
        +items()
        +size()
        +frozen()
        +freeze()
    }
    
    class "UDict" {
        +operator[](Any)
        +keys()
        +values()
        +items()
        +size()
        +AsTyped~K,V~()
    }
    
    "UList" <|-- "List~T~" : typed specialization
    "UDict" <|-- "Dict~K,V~" : typed specialization
```

Sources: [python/mlc/__init__.py:1-27](), [python/mlc/core/__init__.py:1-12]()

These containers provide both typed and untyped variants to balance convenience with type safety:

- `UList` and `UDict` store heterogeneous values of type `Any`
- `List<T>` and `Dict<K,V>` provide type-safe containers for homogeneous values
- All containers work seamlessly across Python and C++ code

## Dependency Graph System

MLC Python includes a dependency graph system for representing computational graphs with input/output relationships.

```mermaid
classDiagram
    class "DepNode" {
        +stmt: Any
        +input_vars: list[Var]
        +output_vars: list[Var]
        +prev: DepNode
        +next: DepNode
    }
    
    class "DepGraph" {
        +from_stmts()
        +clear()
        +create_node()
        +get_node_from_stmt()
        +insert_before()
        +insert_after()
        +erase_node()
        +replace()
        +get_node_producers()
        +get_node_consumers()
        +get_var_producer()
        +get_var_consumers()
    }
    
    "DepGraph" --> "DepNode" : contains
```

Sources: [python/mlc/core/dep_graph.py:1-93](), [cpp/dep_graph.h:1-430](), [tests/python/test_core_dep_graph.py:1-594]()

The dependency graph system provides:

- A doubly-linked list representation of computational graphs
- Tracking of producer-consumer relationships between variables and statements
- APIs for graph manipulation, including node insertion, deletion, and replacement
- Query capabilities for finding producers and consumers of variables

This system is useful for representing, analyzing, and transforming computational graphs in compiler pipelines.

## Getting Started

To start using MLC Python, install it using pip:

```bash
pip install -U mlc-python
```

Basic usage example with dataclasses:

```python
import mlc.dataclasses as mlcd

@mlcd.py_class("demo.MyClass")
class MyClass(mlcd.PyClass):
  a: int
  b: str
  c: float | None

instance = MyClass(12, "test", c=None)
print(instance)  # demo.MyClass(a=12, b='test', c=None)
```

For developers contributing to MLC Python, the repository can be built from source:

```bash
# Install development dependencies
pip install --verbose --editable ".[dev]"
pre-commit install
```

Sources: [README.md:23-27](), [README.md:170-177](), [pyproject.toml:1-109]()

## Build System

MLC Python uses a CMake-based build system with scikit-build-core for Python packaging. Key build options include:

| Option | Description |
|--------|-------------|
| MLC_BUILD_PY | Build Python bindings (ON/OFF) |
| MLC_BUILD_STATIC | Build static library (ON/OFF) |
| MLC_BUILD_TESTS | Build tests (ON/OFF) |

The build system produces:
- A shared library (`libmlc.so`/`.dylib`/`.dll`)
- Python bindings through Cython
- Optional static library and tests

For more details on the build system, see [Build System and Development](#7).

Sources: [CMakeLists.txt:14-17](), [CMakeLists.txt:49-148](), [pyproject.toml:40-72]()

---

