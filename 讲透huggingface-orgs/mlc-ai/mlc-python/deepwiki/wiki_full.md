# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/c_api.cc](cpp/c_api.cc)
- [include/mlc/base/lib.h](include/mlc/base/lib.h)
- [include/mlc/core/all.h](include/mlc/core/all.h)
- [include/mlc/core/typing.h](include/mlc/core/typing.h)
- [python/mlc/_cython/__init__.py](python/mlc/_cython/__init__.py)
- [python/mlc/_cython/core.pyx](python/mlc/_cython/core.pyx)

</details>



## Purpose and Scope

This document outlines the architectural foundations of the MLC Python framework. It explains how the system enables interoperability between Python and C++ to create a unified environment for ML compilation tasks. The architecture provides a common type system, object model, and interoperation mechanisms that bridge these languages.

For detailed information about installing the framework, see [Installation and Setup](#1.2). For deeper explanations of specific components, refer to the relevant specialized sections such as [Core Object System](#2) or [Python-C++ Interoperability](#3).

## High-Level Architecture

MLC Python's architecture consists of three primary layers that work together to provide a seamless experience across Python and C++.

```mermaid
flowchart TB
    subgraph "Python Interface Layer"
        API["Python API"]
        DS["Dataclass System"]
        IRAST["IR Printer & AST"]
        CT["Container Types"]
        TA["Tensor API"]
        DG["Dependency Graph"]
    end
    
    subgraph "Bridge Layer"
        CY["Cython Bindings<br>(MLCAny conversion)"]
        CAPI["C API<br>(MLCFunc, MLCType, etc.)"]
    end
    
    subgraph "C++ Core Layer"
        TS["Type System<br>(MLCTypeIndex, TypeInfo)"]
        REG["Registry<br>(TypeTable, VTable)"]
        OBJ["Object System<br>(Object, ObjectRef)"]
        SO["Structural Operations"]
        EH["Error Handling"]
        CC["C++ Containers"]
        TI["Tensor Implementation"]
    end
    
    %% Python to Bridge connections
    API --> CY
    DS --> CY
    IRAST --> CY
    CT --> CY
    TA --> CY
    DG --> CY
    
    %% Bridge to C++ connections
    CY --> CAPI
    CAPI --> TS
    CAPI --> REG
    CAPI --> OBJ
    CAPI --> SO
    CAPI --> EH
    CAPI --> CC
    CAPI --> TI
    
    %% C++ interdependencies
    TS <--> REG
    REG --> OBJ
    OBJ --> SO
    CC --> OBJ
```

Sources: [python/mlc/_cython/core.pyx:1-100](), [cpp/c_api.cc:1-50](), [include/mlc/core/all.h:1-17]()

This architecture allows Python code to seamlessly interact with C++ implementations through a carefully designed bridge layer. Each component serves a specific purpose in enabling this interoperability.

## Core Object System

The foundation of MLC Python is its core object system, which provides a type-aware object model that works consistently across both Python and C++.

```mermaid
classDiagram
    class Object {
        +GetTypeIndex(): int32_t
        +GetTypeKey(): const char*
    }
    
    class ObjectRef {
        +get(): Object*
        +defined(): bool
        +same_as(ObjectRef): bool
        +operator->(): Object*
    }
    
    class PyAny {
        +_mlc_any: MLCAny
        +__repr__(): str
        +_mlc_json(): str
    }
    
    class PyClass {
        +_mlc_type_info: TypeInfo
        +_mlc_init(...): None
    }
    
    Object <-- ObjectRef : references
    PyAny --|> Object : Python binding
    PyClass --|> PyAny : Python class
    
    note for Object "C++ base class for\nall managed objects"
    note for ObjectRef "Smart pointer to\nmanaged objects"
    note for PyAny "Python wrapper for\nC++ objects"
    note for PyClass "Base for Python classes\nthat map to C++ types"
```

Sources: [python/mlc/_cython/core.pyx:311-399](), [include/mlc/core/all.h:7-8]()

The core object system consists of:

1. **Object**: The base class for all managed objects in C++, providing type reflection capabilities
2. **ObjectRef**: A smart pointer for managed objects, providing reference counting
3. **PyAny**: The Python wrapper for C++ objects, handling cross-language conversion
4. **PyClass**: The base for Python classes that map to C++ types through the dataclass system

This object model allows objects to maintain their identity and type information when crossing the language boundary.

## Type System and Registration

The type system provides runtime type information, reflection capabilities, and the ability to define types that work across both Python and C++.

```mermaid
flowchart TD
    subgraph "Type Definition"
        CDEF["C++ Type Definition<br>MLC_DEF_DYN_TYPE<br>MLC_DEF_OBJ_REF"]
        PDEF["Python Type Definition<br>@py_class/@c_class"]
    end
    
    subgraph "Type Registration"
        TREG["MLCTypeRegister<br>TypeTable::TypeRegister"]
        FREG["MLCTypeRegisterFields<br>TypeTable::SetFields"]
        SREG["MLCTypeRegisterStructure<br>TypeTable::SetStructure"]
    end
    
    subgraph "Type Information"
        TI["MLCTypeInfo<br>type_index, type_key,<br>fields, methods"]
        TIND["MLCTypeIndex<br>kMLCNone, kMLCBool,<br>kMLCObject, etc."]
        TF["MLCTypeField<br>name, offset, type"]
        TM["MLCTypeMethod<br>name, function"]
    end
    
    %% Connections
    CDEF --> TREG
    PDEF --> TREG
    TREG --> TI
    FREG --> TF
    SREG --> TI
    TI --> TIND
    TI --> TF
    TI --> TM
```

Sources: [python/mlc/_cython/core.pyx:60-94](), [cpp/c_api.cc:62-101](), [include/mlc/base/lib.h:49-84]()

The type system includes:

1. **TypeTable**: The central registry for all types, functions, and virtual tables
2. **MLCTypeInfo**: Contains type metadata including fields, methods, and inheritance
3. **MLCTypeIndex**: Enum of predefined static type identifiers
4. **Type Registration**: Process that connects Python and C++ type definitions

This system enables both statically and dynamically typed operations across the language boundary, allowing for both performance and flexibility.

## Python-C++ Interoperability

The bridge between Python and C++ is implemented through Cython and a well-defined C API that handles type conversion, function calling, and memory management.

```mermaid
sequenceDiagram
    participant PY as Python Code
    participant CY as Cython Layer
    participant CA as C API
    participant CPP as C++ Implementation
    
    PY->>CY: Call Python function/method
    CY->>CY: Convert Python objects to MLCAny
    CY->>CA: Call MLCFuncSafeCall with arguments
    CA->>CPP: Invoke C++ implementation
    CPP->>CA: Return result as MLCAny
    CA->>CY: Pass MLCAny result back
    CY->>CY: Convert MLCAny to Python objects
    CY->>PY: Return Python result
    
    Note over CY,CA: Error handling and reference counting
```

Sources: [python/mlc/_cython/core.pyx:664-789](), [cpp/c_api.cc:186-205]()

The key elements of the interoperability layer are:

1. **MLCAny**: The universal type for representing both primitive and object values
2. **Type Conversion**: Mechanisms for converting between Python objects and C++ types
3. **Function Registration**: System for exposing C++ functions to Python
4. **Reference Counting**: Coordinated memory management across language boundaries

This bridge layer enables seamless calling of functions across language boundaries while maintaining proper memory management and error handling.

## Data Representation

MLC Python provides various data structures for representing and manipulating data across the language boundary, with consistent semantics in both Python and C++.

### Dataclass System

```mermaid
flowchart LR
    subgraph "Python Definition"
        PD["@py_class<br>class MyClass:"]
        PF["Fields with type annotations"]
    end
    
    subgraph "C++ Definition"
        CD["struct MyClassObj : public Object"]
        CF["Fields with C++ types"]
        COF["MLC_DEF_OBJ_REF<br>.Field(...).MemFn(...)"]
    end
    
    subgraph "Runtime Registration"
        REG["type_register_fields<br>MLCTypeRegisterFields"]
        STRUCT["type_register_structure<br>MLCTypeRegisterStructure"]
    end
    
    %% Connections
    PD --> PF
    CD --> CF
    CF --> COF
    PD --> REG
    PF --> REG
    CD --> REG
    COF --> REG
    REG --> STRUCT
```

Sources: [python/mlc/_cython/core.pyx:788-846](), [cpp/c_api.cc:80-95]()

### Container Types

MLC implements container types like `List` and `Dict` that work seamlessly across Python and C++, with both typed and untyped variants.

```mermaid
classDiagram
    class UListObj {
        +capacity: int64_t
        +size: int64_t
        +frozen: bool
        +data(): MLCAny*
        +push_back(Any)
        +AsTyped~E~(): ListObj~E~*
    }
    
    class ListObj~E~ {
        +push_back(E)
        +operator[](int64_t): E
    }
    
    class UDictObj {
        +capacity: int64_t
        +size: int64_t
        +frozen: bool
        +keys(): UList
        +AsTyped~K,V~(): DictObj~K,V~*
    }
    
    class DictObj~K,V~ {
        +operator[](K): V
        +items(): List~Tuple~K,V~~
    }
    
    UListObj <|-- ListObj~E~ : specialized
    UDictObj <|-- DictObj~K,V~ : specialized
```

Sources: [python/mlc/_cython/core.pyx:137-149](), [include/mlc/core/all.h:3-4]()

## Type Checking and Safety

MLC Python provides a robust typing system that ensures type safety across language boundaries while still allowing flexibility when needed.

```mermaid
flowchart TD
    subgraph "Type Annotations"
        ATOM["Atomic Types<br>bool, int, float,<br>Ptr, Device, DataType"]
        CONT["Container Types<br>List[T], Dict[K,V]"]
        OPT["Optional Types<br>Optional[T]"]
        COMP["Compound Types<br>custom classes"]
    end
    
    subgraph "Type Checking"
        STAT["Static Type Checking<br>in Python & C++"]
        DYN["Dynamic Type Checking<br>NestedTypeCheck"]
        CONV["Type Conversion<br>_any_py2c, _any_c2py"]
    end
    
    %% Connections
    ATOM --> STAT
    CONT --> STAT
    OPT --> STAT
    COMP --> STAT
    
    ATOM --> DYN
    CONT --> DYN
    OPT --> DYN
    COMP --> DYN
    
    DYN --> CONV
```

Sources: [python/mlc/_cython/core.pyx:867-1050](), [include/mlc/core/typing.h:1-293](), [include/mlc/core/all.h:20-46]()

The type system supports:

1. **Atomic Types**: Basic types like boolean, integer, float
2. **Container Types**: Collections like List and Dict with type parameters
3. **Optional Types**: Types that may be null/None
4. **Nested Type Checking**: Recursive validation of nested container contents
5. **Automatic Conversion**: Type-safe conversion between Python and C++ representations

## Error Handling

MLC Python provides unified error handling across Python and C++, ensuring that exceptions propagate properly across language boundaries.

```mermaid
flowchart TD
    subgraph "C++ Exception"
        MLC_THROW["MLC_THROW(ExceptionType)<br>throw Exception"]
        C_EXC["Exception Object<br>stores error details"]
    end
    
    subgraph "C API Bridge"
        SAFE_CALL["MLCFuncSafeCall<br>captures exceptions"]
        ERR_CREATE["MLCErrorCreate<br>converts to MLCAny"]
    end
    
    subgraph "Python Exception"
        TRANSLATE["translate_exception_from_c<br>converts to Python"]
        PY_EXC["Python Exception<br>with traceback"]
    end
    
    %% Connections
    MLC_THROW --> C_EXC
    C_EXC --> SAFE_CALL
    SAFE_CALL --> ERR_CREATE
    ERR_CREATE --> TRANSLATE
    TRANSLATE --> PY_EXC
```

Sources: [python/mlc/_cython/core.pyx:280-308](), [cpp/c_api.cc:207-220]()

The error handling system ensures that:

1. **Exceptions Cross Boundaries**: C++ exceptions become Python exceptions and vice versa
2. **Context Is Preserved**: Error information, including stack traces, is retained
3. **Memory Safety**: Resources are properly cleaned up even when exceptions occur

## Summary

The MLC Python architecture provides a robust foundation for building ML compilation tools that leverage both Python's ease of use and C++'s performance. The key components work together to create a seamless experience across language boundaries:

| Component | Python Side | Bridge Layer | C++ Side |
|-----------|-------------|--------------|----------|
| Object System | PyAny, PyClass | MLCAny conversion | Object, ObjectRef |
| Type System | @py_class, @c_class | Type registration | MLC_DEF_DYN_TYPE |
| Functions | Python functions | MLCFunc | C++ functions |
| Containers | Python List/Dict wrappers | Type conversion | List\<T\>, Dict\<K,V\> |
| Error Handling | Python exceptions | Exception translation | C++ exceptions |

This architecture enables developers to work primarily in Python while seamlessly leveraging C++ for performance-critical components, creating a powerful environment for ML compilation tasks.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [python/mlc/config.py](python/mlc/config.py)
- [tests/cpp/CMakeLists.txt](tests/cpp/CMakeLists.txt)
- [tests/python/test_cli_config.py](tests/python/test_cli_config.py)

</details>



This document provides detailed instructions for installing and setting up the MLC Python repository. MLC Python is a Python-first toolkit for developing AI compilers, runtimes, and compound AI systems. For an architectural overview of the framework, see [Architecture Overview](#1.1).

## Prerequisites

Before installing MLC Python, ensure your system meets the following requirements:

```mermaid
flowchart LR
    subgraph "System Requirements"
        Python["Python >= 3.9"]
        OS["Operating Systems:\nWindows, macOS, Linux"]
        Deps["Core Dependencies"]
    end

    subgraph "Dependencies"
        Numpy["numpy >= 1.22"]
        MLDtypes["ml-dtypes >= 0.1"]
        Pygments["Pygments >= 2.4.0"]
        Colorama["colorama"]
        Windows["setuptools\n(Windows only)"]
    end

    Python --- Deps
    OS --- Deps
    Deps --- Numpy
    Deps --- MLDtypes
    Deps --- Pygments
    Deps --- Colorama
    Deps --- Windows
```

Sources: [pyproject.toml:4-10]()

## Basic Installation

The simplest way to install MLC Python is via pip:

```bash
pip install -U mlc-python
```

This command installs the latest version of MLC Python, including all necessary dependencies. The package provides Python interfaces to MLC's core functionality and C++ components.

After installation, you can verify your installation by checking the build information:

```bash
mlc.config --build-info
```

This command displays version information and build configuration details.

Sources: [README.md:23-27](), [pyproject.toml:25-26]()

## Package Structure

After installation, the MLC Python package is organized as follows:

```mermaid
flowchart TD
    MLC["mlc-python package"]
    PyAPI["Python API\n(mlc/)"]
    CythonCore["Cython Bindings\n(mlc/_cython/)"]
    LibFiles["Library Files\n(mlc/lib/)"]
    IncludeFiles["Include Files\n(include/)"]

    MLC --> PyAPI
    MLC --> CythonCore
    MLC --> LibFiles
    MLC --> IncludeFiles

    subgraph "Library Files"
        SharedLib["Shared Library\n(libmlc.so/.dll/.dylib)"]
        StaticLib["Static Library\n(libmlc-static.a/.lib)"]
    end

    LibFiles --> SharedLib
    LibFiles --> StaticLib
```

On different platforms, the library files have different extensions:
- Windows: libmlc.dll and libmlc-static.lib
- macOS: libmlc.dylib and libmlc-static.a
- Linux: libmlc.so and libmlc-static.a

Sources: [tests/python/test_cli_config.py:13-25]()

## Development Setup

For developers who want to contribute to MLC Python or make local modifications, follow these steps:

### 1. Clone the Repository with Submodules

```bash
git clone --recursive https://github.com/mlc-ai/mlc-python.git
cd mlc-python
```

The repository contains submodules for third-party dependencies:
- dlpack: Located in 3rdparty/dlpack
- googletest: Located in 3rdparty/googletest (for testing)

If you've already cloned the repository without the `--recursive` flag, initialize and update the submodules:

```bash
git submodule update --init --recursive
```

Sources: [.gitmodules:1-7]()

### 2. Install in Development Mode

To install MLC Python in development mode with all development dependencies:

```bash
pip install --verbose --editable ".[dev]"
```

The development dependencies include:
- cython (version 3 or newer)
- pre-commit
- pytest (for testing)
- pipx (for isolating Python applications)
- ipdb (for debugging)
- ruff (for linting)
- mypy (for type checking)
- torch (for some tests)

### 3. Setup Pre-commit Hooks

To ensure code quality when committing changes:

```bash
pre-commit install
```

This sets up hooks that run formatters and linters before each commit.

Sources: [README.md:170-176](), [pyproject.toml:27-38]()

## Build System Architecture

MLC Python uses a hybrid build system that integrates Python's packaging tools with CMake for building C++ components:

```mermaid
flowchart TD
    PyProj["pyproject.toml"]
    ScikitBuild["scikit-build-core"]
    CMake["CMake Build System"]
    CPP["C++ Source Files"]
    Cython["Cython Source Files"]
    Py["Python Source Files"]
    Package["MLC Python Package"]

    PyProj --> ScikitBuild
    ScikitBuild --> CMake
    CMake --> CPP
    CMake --> Cython
    Cython --> Package
    Py --> Package

    subgraph "CMake Options"
        PyBindings["MLC_BUILD_PY: Build Python bindings"]
        StaticLib["MLC_BUILD_STATIC: Build static library"]
        Tests["MLC_BUILD_TESTS: Build tests"]
    end

    CMake --> PyBindings
    CMake --> StaticLib
    CMake --> Tests
```

The build process is managed by scikit-build-core, which integrates with CMake. The CMake configuration controls building the C++ components, including Python bindings through Cython.

Sources: [CMakeLists.txt:14-17](), [pyproject.toml:40-66]()

## Building from Source

### Building with Default Options

```bash
pip install -e .
```

This builds MLC Python with default options, which includes Python bindings and both static and shared libraries.

### Building with Custom CMake Options

You can customize the build by setting environment variables:

```bash
# Example: Turn off static library building for a release build
export MLC_RELEASE=1
pip install -e .
```

CMake options controlled through the scikit-build configuration:
- `MLC_BUILD_PY`: Builds Python bindings (ON by default)
- `MLC_BUILD_STATIC`: Builds the static library (ON for development, OFF for releases)
- `MLC_BUILD_TESTS`: Builds C++ tests (OFF by default)

Sources: [pyproject.toml:63-66](), [pyproject.toml:68-71]()

## Cross-Platform Wheels

MLC Python provides pre-built wheels for various platforms through its release process:

```mermaid
flowchart LR
    subgraph "Supported Platforms"
        Windows["Windows (x86_64)"]
        MacOSARM["macOS (ARM64)"]
        MacOSX86["macOS (x86_64)"]
        LinuxX86["Linux (x86_64)"]
        LinuxARM["Linux (ARM64)"]
    end

    Build["Build Process\n(cibuildwheel)"]
    PyPI["PyPI Repository"]

    Windows --> Build
    MacOSARM --> Build
    MacOSX86 --> Build
    LinuxX86 --> Build
    LinuxARM --> Build
    Build --> PyPI
```

The release workflow uses cibuildwheel to build wheels for all supported platforms. These wheels are then published to PyPI, making them available through the pip install command.

For developers who need to create wheels for specific platforms:

```bash
export CIBW_BUILD_VERBOSITY=3
export CIBW_BUILD="cp3*-manylinux_x86_64"  # Adjust for your target platform
python -m pip install pipx
pipx run cibuildwheel==2.22.0 --output-dir wheelhouse
```

Sources: [.github/workflows/release.yml:8-17](), [README.md:179-187]()

## Configuration and Verification

MLC Python includes a configuration tool (`mlc.config`) that helps with locating components and checking system compatibility:

```bash
# Display build information
mlc.config --build-info

# Find include directories
mlc.config --includedir

# Find library directories
mlc.config --libdir

# Probe for compatible compilers
mlc.config --probe-compiler
```

On Windows, additional commands are available:
```bash
# Find MSVC compiler
mlc.config --probe-msvc

# Find vcvarsall.bat script
mlc.config --probe-vcvarsall
```

The configuration tool is useful for integrating MLC Python with other build systems or for troubleshooting installation issues.

Sources: [python/mlc/config.py:78-112]()

## Troubleshooting

If you encounter issues with the installation, consider the following:

1. **Compiler Issues**: Ensure you have a compatible C++ compiler installed. The configuration tool can help identify available compilers:
   ```bash
   mlc.config --probe-compiler
   ```

2. **Missing Dependencies**: Verify all dependencies are installed:
   ```bash
   pip install "mlc-python[dev]"
   ```

3. **Build Directory**: If rebuilding, you may need to clear the build directories:
   ```bash
   rm -rf build build-wheels
   ```

4. **Submodule Issues**: Ensure submodules are properly initialized:
   ```bash
   git submodule update --init --recursive
   ```

Sources: [python/mlc/config.py:63-66](), [.gitignore:3-5]()

---

# Page: Core Object System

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

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/c_api.cc](cpp/c_api.cc)
- [cpp/registry.h](cpp/registry.h)
- [include/mlc/core/func.h](include/mlc/core/func.h)
- [include/mlc/core/func_details.h](include/mlc/core/func_details.h)
- [include/mlc/core/reflection.h](include/mlc/core/reflection.h)
- [include/mlc/core/typing.h](include/mlc/core/typing.h)
- [python/mlc/core/tensor.py](python/mlc/core/tensor.py)

</details>



The MLC Python Type System provides a foundation for dynamic type information, type checking, and type conversion across the Python-C++ boundary. It enables seamless interoperability between the two languages by maintaining consistent type representations and behaviors. This page documents the core type system components, type registration mechanisms, and how they enable cross-language polymorphism.

For information about dataclass definitions that use this type system, see [Dataclasses](#5.1).

## Core Type System Architecture

The type system is built around a dynamic registration mechanism that allows types to be defined, registered, and queried at runtime. This provides the flexibility needed to bridge Python's dynamic typing with C++'s static typing.

### Type Hierarchy

The type system is organized as a hierarchy, with each type having a unique identifier and potential parent types.

```mermaid
classDiagram
    class "Object" {
        +GetTypeKey(): const char*
        +GetTypeIndex(): int32_t
        +__str__(): Str
    }
    
    class "MLCTypeInfo" {
        +type_key: const char*
        +type_index: int32_t
        +type_key_hash: uint64_t
        +type_depth: int32_t
        +type_ancestors: int32_t*
        +fields: MLCTypeField*
        +methods: MLCTypeMethod*
        +structure_kind: int32_t
        +sub_structure_indices: int32_t*
        +sub_structure_kinds: int32_t*
    }
    
    class "TypeTable" {
        +TypeRegister(): MLCTypeInfo*
        +GetTypeInfo(): MLCTypeInfo*
        +SetFields(): void
        +AddMethod(): void
        +Global(): TypeTable*
    }
    
    class "MLCVTable" {
        +Set(): void
        +GetFunc(): FuncObj*
        +Call(): void
    }
    
    class "TypeObj" {
        <<core::typing>>
    }
    
    class "AtomicTypeObj" {
        +type_index: int32_t
        +__str__(): Str
        +__cxx_str__(): Str
    }
    
    class "AnyTypeObj" {
        +__str__(): Str
        +__cxx_str__(): Str
    }
    
    class "ListObj" {
        +ty: Type
        +__str__(): Str
        +__cxx_str__(): Str
    }
    
    class "DictObj" {
        +ty_k: Type
        +ty_v: Type
        +__str__(): Str
        +__cxx_str__(): Str
    }
    
    TypeObj --|> Object: inherits
    AtomicTypeObj --|> TypeObj: inherits
    AnyTypeObj --|> TypeObj: inherits
    ListObj --|> TypeObj: inherits
    DictObj --|> TypeObj: inherits
    
    Object ..> MLCTypeInfo: has type info
    TypeTable o-- MLCTypeInfo: manages
    TypeTable o-- MLCVTable: manages
    MLCVTable --> FuncObj: stores
```

Sources: [include/mlc/core/typing.h:15-258](), [cpp/registry.h:139-612]()

## Type Registration and Identification

All types in MLC Python are registered with a central `TypeTable` which assigns each type a unique `type_index` and stores its metadata. Types are identified by both a string key (`type_key`) and a numeric index (`type_index`).

```mermaid
sequenceDiagram
    participant Client
    participant TypeTable as "TypeTable::Global()"
    participant TypeInfo as "TypeInfoWrapper"
    participant ObjectSystem as "Object System"
    
    Client->>TypeTable: TypeRegister(parent_index, type_index, type_key)
    TypeTable->>TypeInfo: Create new TypeInfoWrapper
    TypeTable->>TypeInfo: Set type key, index, and depth
    TypeTable->>TypeInfo: Setup type ancestor relationship
    TypeTable-->>Client: Return MLCTypeInfo*
    
    Client->>TypeTable: SetFields(type_index, fields)
    TypeTable->>TypeInfo: Store field information
    
    Client->>TypeTable: AddMethod(type_index, method)
    TypeTable->>TypeInfo: Store method information
    
    Client->>ObjectSystem: Create object of registered type
    ObjectSystem->>TypeTable: GetTypeInfo(type_index)
    TypeTable-->>ObjectSystem: Return type information
```

Sources: [cpp/registry.h:401-525](), [cpp/c_api.cc:62-101]()

### Type Registration Process

Type registration occurs through the TypeTable's methods:

1. `TypeRegister`: Creates a new type entry with a unique identifier
2. `SetFields`: Registers the fields of a struct/class type
3. `AddMethod`: Registers methods associated with a type
4. `SetStructure`: Defines structural relationships between types 

The registration usually happens through macros like `MLC_DEF_STATIC_TYPE` and `MLC_DEF_OBJ_REF` which automate parts of this process.

Sources: [cpp/registry.h:450-525]()

## Type Table and Global Registry

The `TypeTable` is the central registry for all type information. It maintains mappings between type keys, type indices, and `MLCTypeInfo` structures.

### Key Components of TypeTable

| Component | Purpose |
|-----------|---------|
| `type_table` | Vector of TypeInfoWrapper pointers indexed by type_index |
| `type_key_to_info` | Map from type keys (strings) to MLCTypeInfo pointers |
| `global_funcs` | Map of global functions by name |
| `global_vtables` | Map of virtual method tables by name |
| `dtype_presets` | Predefined data types (int32, float32, etc.) |
| `device_type_code_to_str` | Map device type codes to string names |

The TypeTable also provides a global singleton instance accessible via `TypeTable::Global()`.

```mermaid
flowchart TD
    subgraph "Type Registration"
        TypeRegister["TypeTable::TypeRegister()"]
        SetFields["TypeTable::SetFields()"]
        AddMethod["TypeTable::AddMethod()"]
        SetStructure["TypeTable::SetStructure()"]
    end
    
    subgraph "Type Lookup"
        GetTypeInfo["TypeTable::GetTypeInfo(type_index)"]
        GetTypeInfoByKey["TypeTable::GetTypeInfo(type_key)"]
        GetVTable["TypeTable::GetVTable()"]
        GetFunc["TypeTable::GetFunc()"]
    end
    
    subgraph "Storage"
        TypeTableVec["std::vector<TypeInfoWrapper>"]
        TypeKeyMap["std::unordered_map<string, MLCTypeInfo*>"]
        GlobalFuncs["std::unordered_map<string, FuncObj*>"]
        GlobalVTables["std::unordered_map<string, MLCVTable*>"]
    end
    
    TypeRegister --> TypeTableVec
    TypeRegister --> TypeKeyMap
    SetFields --> TypeTableVec
    AddMethod --> TypeTableVec
    AddMethod --> GlobalVTables
    SetStructure --> TypeTableVec
    
    GetTypeInfo --> TypeTableVec
    GetTypeInfoByKey --> TypeKeyMap
    GetVTable --> GlobalVTables
    GetFunc --> GlobalFuncs
```

Sources: [cpp/registry.h:268-445](), [cpp/c_api.cc:6-10]()

## Type Specializations

The type system includes specialized representations for different types of data, including built-in types, container types, and custom types.

### Basic Types

MLC defines representations for basic types like `bool`, `int64_t`, `double`, and pointers, mapping them to both Python and C++ equivalents.

### Container Types

Container types like `List` and `Dict` are represented through specialized type objects that contain information about their element types.

```mermaid
classDiagram
    class "Type" {
        <<ObjectRef>>
    }
    
    class "AtomicType" {
        +type_index: int32_t
    }
    
    class "AnyType" {
    }
    
    class "List~T~" {
        +ty: Type
    }
    
    class "Dict~K,V~" {
        +ty_k: Type
        +ty_v: Type
    }
    
    class "Optional~T~" {
        +ty: Type
    }
    
    class "PtrType~T~" {
        +ty: Type
    }
    
    Type <|-- AtomicType: inherits
    Type <|-- AnyType: inherits
    Type <|-- List~T~: inherits
    Type <|-- Dict~K,V~: inherits 
    Type <|-- Optional~T~: inherits
    Type <|-- PtrType~T~: inherits
    
    note for AtomicType "Represents primitive and\nclass types"
    note for AnyType "Represents the dynamic\nAny type"
    note for List~T~ "Typed list container"
    note for Dict~K,V~ "Typed dictionary with\nkey and value types"
    note for Optional~T~ "Type that can be null"
```

Sources: [include/mlc/core/typing.h:15-258]()

## Python-C++ Type Interoperability

The type system forms the bridge between Python and C++ by providing consistent representations of types that work in both languages.

### Type Mapping

The system maintains mappings between Python types and C++ types, ensuring that data can be properly converted between the two languages.

```mermaid
flowchart LR
    subgraph "Python Types"
        PyBool["bool"]
        PyInt["int"]
        PyFloat["float"]
        PyNone["None"]
        PyList["list"]
        PyDict["dict"]
        PyStr["str"]
        PyObj["Python objects"]
    end
    
    subgraph "MLC Type System"
        MLCBool["MLCTypeIndex::kMLCBool"]
        MLCInt["MLCTypeIndex::kMLCInt"]
        MLCFloat["MLCTypeIndex::kMLCFloat"]
        MLCNone["MLCTypeIndex::kMLCNone"]
        MLCList["MLCTypeIndex::kMLCList"]
        MLCDict["MLCTypeIndex::kMLCDict"]
        MLCStr["MLCTypeIndex::kMLCStr"]
        MLCObj["MLCTypeIndex::kMLCObject"]
    end
    
    subgraph "C++ Types"
        CXXBool["bool"]
        CXXInt["int64_t"]
        CXXFloat["double"]
        CXXNull["std::nullptr_t"]
        CXXList["List<T>"]
        CXXDict["Dict<K,V>"]
        CXXStr["Str"]
        CXXObj["Object classes"]
    end
    
    PyBool <--> MLCBool <--> CXXBool
    PyInt <--> MLCInt <--> CXXInt
    PyFloat <--> MLCFloat <--> CXXFloat
    PyNone <--> MLCNone <--> CXXNull
    PyList <--> MLCList <--> CXXList
    PyDict <--> MLCDict <--> CXXDict
    PyStr <--> MLCStr <--> CXXStr
    PyObj <--> MLCObj <--> CXXObj
```

Sources: [include/mlc/core/typing.h:15-115](), [cpp/registry.h:630-715]()

### Type Conversion

The system provides mechanisms for converting between different types, with appropriate error handling for type mismatches.

```mermaid
sequenceDiagram
    participant PyCode as "Python Code"
    participant CythonBridge as "Cython Bridge"
    participant TypeSystem as "MLC Type System"
    participant CppCode as "C++ Code"
    
    PyCode->>CythonBridge: Pass Python value
    CythonBridge->>TypeSystem: Convert to Any/AnyView
    TypeSystem->>TypeSystem: Check type compatibility
    
    alt Compatible Types
        TypeSystem->>CppCode: Convert to C++ type
        CppCode-->>TypeSystem: Return C++ value/result
        TypeSystem-->>CythonBridge: Convert to Any
        CythonBridge-->>PyCode: Convert to Python type
    else Type Mismatch
        TypeSystem-->>CythonBridge: Throw TypeError
        CythonBridge-->>PyCode: Raise Python exception
    end
```

Sources: [include/mlc/core/func_details.h:12-103]()

## Type Reflection

The type system supports reflection, allowing code to inspect type properties, fields, and methods at runtime.

### Field and Method Reflection

Type information includes detailed field and method metadata, enabling both static and dynamic field access.

```mermaid
classDiagram
    class "MLCTypeField" {
        +name: const char*
        +index: int32_t
        +offset: int64_t
        +num_bytes: int32_t
        +frozen: bool
        +ty: MLCTypeInfo*
    }
    
    class "MLCTypeMethod" {
        +name: const char*
        +func: MLCFunc*
        +kind: int32_t
    }
    
    class "Reflect" {
        +Field(): Reflect&
        +MemFn(): Reflect&
        +StaticFn(): Reflect&
        +Structure(): Reflect&
    }
    
    MLCTypeInfo *-- MLCTypeField: contains
    MLCTypeInfo *-- MLCTypeMethod: contains
    Reflect --> MLCTypeField: creates
    Reflect --> MLCTypeMethod: creates
```

Sources: [include/mlc/core/reflection.h:14-169]()

## Function Types and Interoperability

The type system also handles function types, allowing functions to be passed between Python and C++.

### Function Registration and Calling

Functions can be registered globally and called from either language, with automatic argument conversion.

```mermaid
flowchart TD
    subgraph "Function Registration"
        RegisterFunc["MLC_REGISTER_FUNC"]
        SetBody[".set_body()"]
        FuncSetGlobal["TypeTable::SetFunc()"]
    end
    
    subgraph "Function Calling"
        FuncRef["Func objectref"]
        FuncCall["operator()"]
        UnpackCall["UnpackCall"]
        ConvertArgs["Argument Conversion"]
        Execution["Function Execution"]
    end
    
    RegisterFunc --> SetBody
    SetBody --> FuncSetGlobal
    
    FuncRef --> FuncCall
    FuncCall --> UnpackCall
    UnpackCall --> ConvertArgs
    ConvertArgs --> Execution
```

Sources: [include/mlc/core/func.h:10-124](), [include/mlc/core/func_details.h:12-103]()

## Key Type System Implementations

The type system is implemented through several key files:

1. **registry.h/cc**: Contains the `TypeTable` implementation, the central registry for all types
2. **typing.h**: Defines type representation classes like `AtomicType`, `List`, `Dict`, etc.
3. **object.h**: Defines the base `Object` class that all typed objects inherit from
4. **reflection.h**: Provides mechanisms for type reflection

## Conclusion

The MLC Python Type System serves as the foundation for interoperability between Python and C++. By maintaining a consistent representation of types across language boundaries, it enables seamless data exchange and function calling between the two languages. The dynamic type registry, type hierarchy, and specialized container types work together to provide a robust system for type checking, conversion, and reflection.

---

# Page: Structural Operations

# Structural Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/structure.cc](cpp/structure.cc)
- [include/mlc/core/visitor.h](include/mlc/core/visitor.h)
- [python/mlc/core/object.py](python/mlc/core/object.py)
- [tests/python/test_dataclasses_structure.py](tests/python/test_dataclasses_structure.py)

</details>



Structural operations enable deep inspection, comparison, and manipulation of complex object hierarchies based on their structure and content rather than their identity. These operations form a crucial foundation for compiler tools like pattern matching, canonicalization, and memoization.

This document explains the built-in structural operations provided by MLC's core object system, including equality checking, hashing, and copying. For information about the core object system itself, see [Core Object System](#2).

## Overview

The MLC Python repository provides several structural operations that work on any object derived from `Object`. These operations allow deep analysis and manipulation of object trees:

```mermaid
graph TD
    subgraph "Structural Operations"
        EqS["eq_s() - Structural Equality"]
        HashS["hash_s() - Structural Hashing"]
        Copy["__copy__() - Shallow Copy"]
        DeepCopy["__deepcopy__() - Deep Copy"]
        Replace["__replace__() - Copy with Field Replacement"]
    end
    
    Object["Object base class"] --> EqS
    Object --> HashS
    Object --> Copy
    Object --> DeepCopy
    Object --> Replace
    
    EqS -->|"Detailed error info"| EqSFail["eq_s_fail_reason()"]
    
    EqS -.->|"Consistent with"| HashS
    Copy -.->|"Simpler version of"| DeepCopy
    Copy -.->|"Used by"| Replace
```

Sources: [python/mlc/core/object.py:30-38](), [python/mlc/core/object.py:47-64]()

## Structural Equality

Structural equality (`eq_s`) compares two objects by recursively examining their fields and sub-objects. Unlike pointer equality (`==` or `is` in Python), structural equality checks if two objects have the same structure and content, even if they are different instances.

### API and Basic Usage

```python
# Basic usage
obj1.eq_s(obj2)                 # Returns True if structurally equal
obj1.eq_s(obj2, assert_mode=True)  # Raises ValueError if not equal

# Get detailed error information
is_equal, reason = obj1.eq_s_fail_reason(obj2)
```

Sources: [python/mlc/core/object.py:30-45]()

### How Structural Equality Works

The equality check traverses both object hierarchies simultaneously, comparing corresponding fields:

```mermaid
flowchart TD
    Start["Start Comparison"] --> CheckType["Check Type Match"]
    CheckType -->|"Types Match"| VisitFields["Visit Fields"]
    CheckType -->|"Types Differ"| NotEqual["Not Equal"]
    
    VisitFields --> CompareFields["Compare Corresponding Fields"]
    CompareFields -->|"Fields Match"| Equal["Objects Equal"]
    CompareFields -->|"Fields Differ"| NotEqual
    
    subgraph "Field Comparison Process"
        CompareField1["Compare Field 1"]
        CompareField2["Compare Field 2"]
        CompareFieldN["Compare Field N..."]
        
        CompareFields --> CompareField1
        CompareField1 --> CompareField2
        CompareField2 --> CompareFieldN
    end
    
    NotEqual --> BuildError["Build Error Message with Path"]
```

The implementation uses a visitor pattern to traverse object structures and handles various types including primitives, containers, and custom objects.

Sources: [cpp/structure.cc:368-662](), [include/mlc/core/visitor.h:98-185]()

### Variable Binding

One of the most powerful features of structural equality in MLC is variable binding support, controlled by the `bind_free_vars` parameter. This feature is essential for compiler applications where pattern matching is needed regardless of variable names.

When `bind_free_vars=True` (the default), variables in expressions are bound to corresponding variables in the other expression, creating a mapping that must be consistent throughout the comparison.

```mermaid
graph TD
    subgraph "Expression 1"
        Add1["Add"]
        X1["Var(x)"]
        Y1["Var(y)"]
        Add1 --> X1
        Add1 --> Y1
    end
    
    subgraph "Expression 2"
        Add2["Add"]
        A2["Var(a)"]
        B2["Var(b)"]
        Add2 --> A2
        Add2 --> B2
    end
    
    Binding[/"Binding Map
    x → a
    y → b"/]
    
    X1 -.- Binding -.- A2
    Y1 -.- Binding -.- B2
    
    Result["eq_s Result: True (with bind_free_vars=True)
           False (with bind_free_vars=False)"]
    
    Add1 --> Result
    Add2 --> Result
```

This binding mechanism allows MLC to recognize pattern equivalence regardless of specific variable names, which is essential for compiler optimizations and transformations.

Sources: [cpp/structure.cc:409-447](), [cpp/structure.cc:558-580](), [tests/python/test_dataclasses_structure.py:74-96]()

### Error Reporting

When structural equality fails, the `eq_s_fail_reason` method provides detailed information about where and why the comparison failed:

```python
# Example error: "Structural equality check failed at {root}.shape: List length mismatch: 3 vs 2"
is_equal, error_message = tensor1.eq_s_fail_reason(tensor2)
```

The error message includes the path to the field where the comparison failed (like `{root}.shape`), making it easy to identify the source of the inequality.

Sources: [python/mlc/core/object.py:39-45](), [cpp/structure.cc:380-383](), [tests/python/test_dataclasses_structure.py:117-130]()

## Structural Hashing

Structural hashing (via `hash_s`) computes a hash value based on the structure and content of an object. This hash is consistent with structural equality, meaning if two objects are structurally equal, they will have the same hash.

```python
hash_value = obj.hash_s()
```

The implementation ensures that:
- If `obj1.eq_s(obj2)` is `True`, then `obj1.hash_s() == obj2.hash_s()`
- The hash considers all fields recursively, similar to structural equality
- The hash handles variable bindings in the same way as structural equality

This consistency property makes structural hashing ideal for hash-based containers and memoization in compiler applications.

```mermaid
graph LR
    subgraph "Same Hash Value"
        Expr1["a + (b * c)"]
        Expr2["a + (b * c)"]
        Expr3["x + (y * z)"]
        
        Expr1 -->|"hash_s() = 42"| HashA[["Hash: 42"]]
        Expr2 -->|"hash_s() = 42"| HashA
        Expr3 -->|"hash_s() = 42 (with bind_free_vars=True)"| HashA
    end
    
    subgraph "Different Hash Value"
        Expr4["a + b + c"]
        Expr5["(a + b) * c"]
        
        Expr4 -->|"hash_s() = 57"| HashB[["Hash: 57"]]
        Expr5 -->|"hash_s() = 89"| HashC[["Hash: 89"]]
    end
```

Sources: [python/mlc/core/object.py:47-48](), [cpp/structure.cc:665-935](), [tests/python/test_dataclasses_structure.py:140-143]()

## Object Copying

MLC provides several methods for copying objects:

### Shallow Copy

```python
copy = obj.__copy__()  # or copy.copy(obj) in Python
```

Creates a new object with the same type and copies all direct fields, but doesn't recursively copy referenced objects.

### Deep Copy

```python
deep_copy = obj.__deepcopy__(None)  # or copy.deepcopy(obj) in Python
```

Creates a completely independent copy by recursively copying all referenced objects.

### Copy with Replacement

```python
modified = obj.__replace__(field1=new_value1, field2=new_value2)
```

Creates a new object that's identical to the original except for the specified field changes. Similar to Python's `dataclasses.replace()` function, this allows for efficient creation of modified variants of immutable objects.

```mermaid
graph TD
    subgraph "Original Object"
        Orig["Person Object"]
        Name["name = 'Alice'"]
        Age["age = 30"]
        Email["email = 'alice@example.com'"]
        
        Orig --> Name
        Orig --> Age
        Orig --> Email
    end
    
    Replace["__replace__(age=31)"]
    
    subgraph "Modified Copy"
        Copy["Person Object"]
        NameCopy["name = 'Alice'"]
        AgeCopy["age = 31"]
        EmailCopy["email = 'alice@example.com'"]
        
        Copy --> NameCopy
        Copy --> AgeCopy
        Copy --> EmailCopy
    end
    
    Orig --> Replace --> Copy
    
    style AgeCopy stroke-width:3px
```

Sources: [python/mlc/core/object.py:53-64](), [cpp/structure.cc:947-1044]()

## Practical Applications

### Pattern Matching and Rewriting

With variable binding, structural equality facilitates pattern matching in code transformation passes. The system can recognize specific patterns regardless of variable names, enabling optimizations like constant folding and algebraic simplifications.

```mermaid
flowchart LR
    subgraph "Pattern"
        PMul["Mul"]
        PVar["Var(x)"]
        PZero["Constant(0)"]
        PMul --> PVar
        PMul --> PZero
    end
    
    subgraph "Target Code"
        TMul["Mul"]
        TVar["Var(foo)"]
        TZero["Constant(0)"]
        TMul --> TVar
        TMul --> TZero
    end
    
    PMul -->|"eq_s()"| Match["Match Found"]
    TMul -->|"eq_s()"| Match
    
    Match -->|"Apply Rule"| Optimized["Constant(0)"]
```

Sources: [tests/python/test_dataclasses_structure.py:74-96](), [tests/python/test_dataclasses_structure.py:146-186](), [tests/python/test_dataclasses_structure.py:232-253]()

### Memoization and Common Subexpression Elimination

Structural hashing enables efficient memoization based on the structure of input arguments rather than their identity. This is particularly useful in compiler optimizations like common subexpression elimination.

```python
# Example of using structural hashing for memoization
memo_cache = {}

def memoized_transform(expr):
    # Use structural hash as cache key
    key = expr.hash_s()
    if key in memo_cache:
        return memo_cache[key]
    
    # Compute result and cache it
    result = complex_transformation(expr)
    memo_cache[key] = result
    return result
```

Sources: [tests/python/test_dataclasses_structure.py:197-206](), [tests/python/test_dataclasses_structure.py:292-333]()

## Implementation Details

### Visitor Pattern

All structural operations are implemented using a visitor pattern that traverses object hierarchies. The key components are:

- `VisitFields`: Visits all fields of an object
- `VisitStructure`: Visits fields specifically marked for structural operations
- `TopoVisit`: Performs a topological traversal to handle cyclic references

The traversal handles different field types, including primitives, objects, optional fields, and containers.

```mermaid
classDiagram
    class VisitStructure {
        <<function>>
        +Traverse object hierarchy
        +Apply visitor to each field
    }
    
    class Visitor {
        +operator()(field, field_kind, value)
        +Handle different field types
    }
    
    class Object {
        +GetTypeIndex()
        +GetTypeKey()
    }
    
    class MLCTypeInfo {
        +type_key: const char*
        +fields: MLCTypeField*
        +structure_kind: int32_t
        +sub_structure_indices: int32_t*
    }
    
    VisitStructure --> Object: Traverses
    VisitStructure --> MLCTypeInfo: Uses type info
    VisitStructure --> Visitor: Applies to fields
    Object --> MLCTypeInfo: Has type
```

Sources: [include/mlc/core/visitor.h:98-185](), [cpp/structure.cc:374-579]()

## Conclusion

Structural operations provide a powerful foundation for compiler tools and transformations in MLC. By enabling deep comparison, hashing, and copying of object hierarchies, these operations facilitate pattern matching, memoization, and other optimization techniques essential for building efficient ML compilers.

---

# Page: Python-C++ Interoperability

# Python-C++ Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/c_api.cc](cpp/c_api.cc)
- [include/mlc/core/typing.h](include/mlc/core/typing.h)
- [python/mlc/_cython/__init__.py](python/mlc/_cython/__init__.py)
- [python/mlc/_cython/core.pyx](python/mlc/_cython/core.pyx)

</details>



This document describes the architecture and mechanisms that enable seamless interoperation between Python and C++ code in MLC Python. It explains the core bridging system, type conversion, memory management, and function calling across language boundaries. For details on defining hybrid classes that work in both languages, see [Hybrid Class Definition](#3.1). For information about the foreign function interface, see [Foreign Function Interface](#3.2).

## Overview

MLC Python provides a sophisticated interoperability layer that allows Python code to interact with high-performance C++ implementations efficiently. This enables developers to:

1. Write high-level APIs in Python while leveraging C++ for performance-critical components
2. Define data structures that work identically in both languages
3. Pass complex objects between Python and C++ without data copying
4. Preserve type safety across language boundaries

```mermaid
flowchart TD
    subgraph "Python Layer"
        PY["Python Code"]
        PyTypes["Python Classes"]
    end

    subgraph "Bridge Layer"
        CythonBridge["Cython Bridge"]
        CAPI["C API Functions"]
    end

    subgraph "C++ Layer"
        CPP["C++ Implementation"]
        TypeReg["Type Registry"]
        ObjSystem["Object System"]
    end

    PY -->|"calls"| PyTypes
    PyTypes -->|"uses"| CythonBridge
    CythonBridge -->|"calls"| CAPI
    CAPI -->|"interacts with"| CPP
    CAPI -->|"registers with"| TypeReg
    CPP -->|"uses"| ObjSystem
    TypeReg -->|"defines"| ObjSystem
```

Sources: [python/mlc/_cython/core.pyx:10-15](), [python/mlc/_cython/__init__.py:3-64](), [cpp/c_api.cc:44-64]()

## Bridge Architecture

The interoperability layer consists of three main components:

1. **Python Classes**: Pure Python classes that present a Pythonic interface to users
2. **Cython Bridge**: Translates between Python objects and C++ data structures
3. **C API**: C interface for the C++ implementation that handles type conversion and function calls

```mermaid
sequenceDiagram
    participant PyCode as "Python Code"
    participant PyObj as "Python Objects"
    participant Cython as "Cython Bridge"
    participant CAPI as "C API"
    participant CPP as "C++ Objects"
    
    PyCode->>PyObj: Create/call object
    PyObj->>Cython: Convert to C representation
    Cython->>CAPI: Call C API function
    CAPI->>CPP: Convert to C++ objects
    CPP-->>CAPI: Return result
    CAPI-->>Cython: Convert to Python-compatible form
    Cython-->>PyObj: Create Python wrapper
    PyObj-->>PyCode: Return result
```

Sources: [python/mlc/_cython/core.pyx:16-246](), [cpp/c_api.cc:56-245]()

### Key Components of the Bridge

1. **`PyAny` Class**: Base Python class that wraps a C++ object and manages its memory
   ```python
   class PyAny:
       _mlc_any: MLCAny  # Holds the C++ object reference
   ```

2. **`MLCAny` C Structure**: Represents any value in the C layer
   ```c
   typedef struct MLCAny {
       int32_t type_index;  // Type identifier
       int32_t ref_cnt;     // Reference count
       MLCPODValueUnion v;  // Actual value or pointer to object
   }
   ```

3. **Type Conversion Functions**: Convert between Python and C++ representations
   - `_any_c2py_no_inc_ref`: C++ to Python without increasing reference count
   - `_any_c2py_inc_ref`: C++ to Python with reference count increment
   - `_any_py2c`: Python to C++ conversion

Sources: [python/mlc/_cython/core.pyx:312-334](), [python/mlc/_cython/core.pyx:108-115](), [python/mlc/_cython/core.pyx:533-706]()

## Type System and Registration

The interoperability layer maintains a dynamic type system that bridges Python and C++ types. Types are registered at runtime, with information about their fields, methods, and inheritance relationships.

```mermaid
classDiagram
    class MLCTypeInfo {
        +type_index: int32_t
        +type_key: const char*
        +type_depth: int32_t
        +type_ancestors: int32_t*
        +fields: MLCTypeField*
        +methods: MLCTypeMethod*
    }
    
    class MLCTypeField {
        +name: const char*
        +index: int32_t
        +offset: int64_t
        +num_bytes: int32_t
        +frozen: int32_t
        +ty: MLCAny*
    }
    
    class MLCTypeMethod {
        +name: const char*
        +func: MLCFunc*
        +kind: int32_t
    }
    
    class TypeTable {
        +TypeRegister()
        +GetTypeInfo()
        +SetFields()
        +AddMethod()
    }
    
    TypeTable --> MLCTypeInfo : manages
    MLCTypeInfo --> MLCTypeField : contains
    MLCTypeInfo --> MLCTypeMethod : contains
```

Sources: [python/mlc/_cython/core.pyx:189-215](), [cpp/c_api.cc:62-101]()

### Type Registration Process

1. Register a type in the type table with a unique type index and type key
2. Define fields and their types, offsets, and sizes
3. Register methods for the type
4. Associate functions with the type's vtable

```mermaid
flowchart LR
    RegType["Type Registration"]-->RegFields["Field Registration"]
    RegFields-->RegMethods["Method Registration"]
    RegMethods-->VTable["VTable Population"]
    
    subgraph Python
        PyClass["@c_class Decorator"]-->RegType
    end
    
    subgraph "C++"
        CPPClass["MLC_DEF_OBJ_REF"]-->RegType
    end
```

Sources: [python/mlc/_cython/core.pyx:792-817](), [cpp/c_api.cc:62-101](), [include/mlc/core/typing.h:14-258]()

## Memory Management

Memory management across language boundaries is handled through reference counting. Each object maintains a reference count that is incremented when a new reference is created and decremented when a reference is removed.

```mermaid
sequenceDiagram
    participant PyObj as "Python Object"
    participant Bridge as "Cython Bridge"
    participant CObj as "C++ Object"
    
    PyObj->>Bridge: Create object
    Bridge->>CObj: Allocate memory
    CObj-->>Bridge: Return handle
    Bridge-->>PyObj: Return wrapped object
    
    PyObj->>Bridge: Copy object
    Bridge->>CObj: Increment ref count
    CObj-->>Bridge: Confirm
    Bridge-->>PyObj: Return new reference
    
    PyObj->>Bridge: Delete reference
    Bridge->>CObj: Decrement ref count
    alt Ref count == 0
        CObj->>CObj: Free memory
    end
```

Sources: [python/mlc/_cython/core.pyx:156-177](), [cpp/c_api.cc:156-177]()

### Key Memory Management Functions

1. **Reference Count Manipulation**:
   - `MLCAnyIncRef`: Increments the reference count of a C++ object
   - `MLCAnyDecRef`: Decrements the reference count and frees memory if it reaches zero

2. **View-to-Owned Conversion**:
   - `MLCAnyInplaceViewToOwned`: Converts a view (non-owning reference) to an owned object

Sources: [python/mlc/_cython/core.pyx:156-177](), [cpp/c_api.cc:156-177]()

## Function Interoperability

Functions can be defined in either Python or C++ and called from the other language. The function calling mechanism handles argument conversion, error propagation, and return value conversion.

```mermaid
classDiagram
    class MLCFunc {
        +MLCAny _mlc_header
        +MLCFuncCallType call
        +MLCFuncSafeCallType safe_call
    }
    
    class MLCFuncCallType {
        <<function pointer>>
        +void call(const void*, int32_t, const MLCAny*, MLCAny*)
    }
    
    class MLCFuncSafeCallType {
        <<function pointer>>
        +int32_t safe_call(const void*, int32_t, const MLCAny*, MLCAny*)
    }
    
    MLCFunc --> MLCFuncCallType
    MLCFunc --> MLCFuncSafeCallType
```

Sources: [python/mlc/_cython/core.pyx:132-135](), [cpp/c_api.cc:192-205]()

### Function Calling Process

1. Convert Python arguments to C++ objects
2. Call the function through the C API
3. Handle any exceptions that occur during execution
4. Convert the C++ return value back to Python

```mermaid
flowchart TD
    PyFunc["Python Function Call"]-->ConvArgs["Convert Arguments"]
    ConvArgs-->CallCFunc["Call C Function"]
    CallCFunc-->HandleErr["Handle Errors"]
    HandleErr-->ConvRet["Convert Return Value"]
    ConvRet-->PyRet["Python Return"]
```

Sources: [python/mlc/_cython/core.pyx:768-789](), [cpp/c_api.cc:192-205]()

## Type Conversion

Type conversion between Python and C++ is handled by specialized conversion functions for each type. The system supports primitive types (bool, int, float), container types (List, Dict), and complex objects.

### Basic Type Conversion Table

| Python Type | C++ Type | Conversion Functions |
|-------------|----------|---------------------|
| `None` | `nullptr_t` | `_MLCAnyNone()` |
| `bool` | `bool` | `_MLCAnyBool()` |
| `int` | `int64_t` | `_MLCAnyInt()` |
| `float` | `double` | `_MLCAnyFloat()` |
| `str` | `Str` | `_MLCAnyRawStr()` |
| `list` | `UList` | `_any_py2c_list()` |
| `dict` | `UDict` | `_any_py2c_dict()` |
| `PyAny` | `ObjectRef` | Direct reference |

Sources: [python/mlc/_cython/core.pyx:433-501](), [python/mlc/_cython/core.pyx:533-596](), [python/mlc/_cython/core.pyx:665-717]()

### Container Type Conversion

Container types like `List` and `Dict` receive special handling to preserve type information and ensure efficient conversion:

```mermaid
flowchart TD
    PyList["Python list"]-->MLCList["MLCList"]
    PyDict["Python dict"]-->MLCDict["MLCDict"]
    
    MLCList-->UList["UList (Untyped)"]
    MLCDict-->UDict["UDict (Untyped)"]
    
    UList-->TypedList["List<T> (Typed)"]
    UDict-->TypedDict["Dict<K,V> (Typed)"]
```

Sources: [python/mlc/_cython/core.pyx:707-717](), [include/mlc/core/typing.h:190-258]()

## Error Handling

Errors and exceptions are propagated across language boundaries with preserved stack traces and error information.

```mermaid
flowchart LR
    CPPErr["C++ Exception"]-->Translate["Translate to MLCError"]
    Translate-->CErr["C Error Code"]
    CErr-->PyTranslate["Translate to Python Exception"]
    PyTranslate-->PyErr["Python Exception"]
    
    PyErr["Python Exception"]-->PyTranslate2["Capture in C"]
    PyTranslate2-->CErr2["C Error Code"]
    CErr2-->Translate2["Translate to C++ Exception"]
    Translate2-->CPPErr2["C++ Exception"]
```

Sources: [python/mlc/_cython/core.pyx:281-308](), [cpp/c_api.cc:207-220]()

### Key Error Handling Components

1. **Error Translation**:
   - Python to C++: Captures exception information to pass through C boundary
   - C++ to Python: Recreates appropriate exception type with stack trace

2. **Error Propagation**:
   - Return codes indicate error states (-1 for runtime error, -2 for translated exception)
   - Error information is stored in thread-local storage for retrieval

Sources: [python/mlc/_cython/core.pyx:281-308](), [cpp/c_api.cc:53-60](), [cpp/c_api.cc:207-220]()

## Conclusion

The Python-C++ interoperability layer in MLC Python provides a robust foundation for building hybrid systems that leverage the strengths of both languages. Its core features include:

1. Seamless object exchange between Python and C++
2. Efficient memory management with reference counting
3. Type-safe function calls across language boundaries
4. Rich container type support
5. Comprehensive error handling

This interoperability enables developers to build high-performance machine learning compilers and runtimes that are accessible through a Pythonic interface.

---

# Page: Hybrid Class Definition

# Hybrid Class Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mlc/core/error.h](include/mlc/core/error.h)
- [include/mlc/core/opaque.h](include/mlc/core/opaque.h)
- [python/mlc/_cython/base.py](python/mlc/_cython/base.py)
- [python/mlc/dataclasses/c_class.py](python/mlc/dataclasses/c_class.py)
- [python/mlc/dataclasses/py_class.py](python/mlc/dataclasses/py_class.py)
- [python/mlc/dataclasses/utils.py](python/mlc/dataclasses/utils.py)
- [tests/cpp/test_core_list.cc](tests/cpp/test_core_list.cc)
- [tests/python/test_cc.py](tests/python/test_cc.py)
- [tests/python/test_cython_traceback.py](tests/python/test_cython_traceback.py)
- [tests/python/test_dataclasses_prototype.py](tests/python/test_dataclasses_prototype.py)
- [tests/python/test_dataclasses_py_class.py](tests/python/test_dataclasses_py_class.py)

</details>



## Purpose and Scope

The MLC Python framework provides a system for defining classes that work seamlessly between Python and C++. This mechanism allows developers to create data structures that can be efficiently used from both languages while maintaining type safety and proper memory management.

This page explains the two main approaches for creating hybrid classes:

1. **Python to C++ (`py_class`)**: Define a class in Python and make it accessible from C++
2. **C++ to Python (`c_class`)**: Wrap an existing C++ class for use in Python

For information about the underlying type system, see [Type System (2.1)](#2.1). For details on the container types that build on these mechanisms, see [Container Types (4)](#4).

## Architecture Overview

The hybrid class system bridges Python and C++ by establishing a shared type system with standardized memory layout and accessor patterns.

### Class Definition System

```mermaid
graph TD
    subgraph "Python Domain"
        PyClass["Python Class Definition"]
        PyInstance["Python Object Instance"]
        PyMethod["Python Method Call"]
    end

    subgraph "MLC Type System"
        TypeRegistry["Type Registry"]
        TypeInfo["TypeInfo"]
        Fields["Type Fields"]
        VTable["Method VTable"]
    end

    subgraph "C++ Domain"
        CppClass["C++ Class Definition"]
        CppInstance["C++ Object Instance"]
        CppMethod["C++ Method Call"]
    end

    PyClass -->|"@py_class"| TypeRegistry
    CppClass -->|"Registration"| TypeRegistry
    
    TypeRegistry -->|"Creates"| TypeInfo
    TypeInfo -->|"Contains"| Fields
    TypeInfo -->|"Maps to"| VTable
    
    PyInstance -->|"References"| TypeInfo
    PyMethod -->|"Dispatches via"| VTable
    
    CppInstance -->|"References"| TypeInfo
    CppMethod -->|"Dispatches via"| VTable
    
    TypeRegistry -->|"@c_class"| PyClass
```

Sources: [python/mlc/dataclasses/py_class.py:37-45](), [python/mlc/dataclasses/c_class.py:27-72]()

## Python to C++: py_class Decorator

The `py_class` decorator transforms a Python class into a hybrid class by registering it with the MLC type system and generating the necessary bindings.

### Basic Usage

```python
@mlc.dataclasses.py_class("my.type.key")
class MyClass(mlc.dataclasses.PyClass):
    a: int
    b: str
    
    def my_method(self, x: int) -> int:
        return self.a + x
```

### Registration Flow

```mermaid
sequenceDiagram
    participant PyClass as "Python Class"
    participant Decorator as "@py_class decorator"
    participant TypeSystem as "MLC Type System"
    participant Registry as "Type Registry"
    participant Fields as "Field Registry"
    
    PyClass->>Decorator: Apply decorator
    Decorator->>TypeSystem: Create type (type_create)
    TypeSystem->>Registry: Register type with key
    Decorator->>Fields: Inspect fields from type hints
    Fields-->>Decorator: Return field definitions
    Decorator->>TypeSystem: Register fields
    Decorator->>PyClass: Generate property accessors
    Decorator->>TypeSystem: Register methods in VTable
    Decorator-->>PyClass: Return enhanced class
```

Sources: [python/mlc/dataclasses/py_class.py:47-164](), [python/mlc/dataclasses/utils.py:123-190]()

### Decorator Options

The `py_class` decorator accepts several options:

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `type_key` | `str` or `type` | Class name | Unique identifier for the class |
| `init` | `bool` | `True` | Generate `__init__` method |
| `repr` | `bool` | `True` | Generate `__repr__` method |
| `frozen` | `bool` | `False` | Make fields immutable |
| `structure` | `str` or `None` | `"nobind"` | Control serialization behavior |

Example with options:

```python
@mlc.dataclasses.py_class(
    type_key="mlc.MyConfig",
    frozen=True,
    structure="bind"
)
class Config(mlc.dataclasses.PyClass):
    name: str
    value: int
```

Sources: [python/mlc/dataclasses/py_class.py:47-67]()

### Field Definition

Fields in hybrid classes use Python type annotations to define their type and can have additional attributes:

```python
@mlc.dataclasses.py_class
class WithFields(mlc.dataclasses.PyClass):
    # Regular field 
    simple: int
    
    # Field with default value
    with_default: str = mlc.dataclasses.field(default="hello")
    
    # Field with default factory
    items: list[int] = mlc.dataclasses.field(default_factory=list)
    
    # Field with serialization behavior
    nested: Config = mlc.dataclasses.field(structure="bind")
```

The `field` function provides control over field behavior, similar to Python's standard `dataclasses.field`.

Sources: [python/mlc/dataclasses/utils.py:106-120]()

### Object Memory Layout

Hybrid classes use a common memory layout accessible from both Python and C++:

```mermaid
classDiagram
    class MLCHeader {
        +type_index: int32
        +ref_cnt: int32
        +deleter: Ptr
    }
    
    class ObjectMemoryLayout {
        +_mlc_header: MLCHeader
        +field1: Type1
        +field2: Type2
        +...more fields
    }
    
    class PythonInstance {
        +Property accessors
        -_mlc_ptr: pointer to C++ data
    }
    
    class CppInstance {
        +Method accessors
        -Internal pointer to data
    }
    
    MLCHeader --|> ObjectMemoryLayout
    ObjectMemoryLayout <-- PythonInstance: references
    ObjectMemoryLayout <-- CppInstance: references
```

Sources: [python/mlc/_cython/base.py:105-118]()

### Method Registration

Methods can be registered with the VTable for access from C++ using the `vtable_method` decorator:

```python
@mlc.dataclasses.py_class
class WithMethods(mlc.dataclasses.PyClass):
    value: int
    
    @mlc.dataclasses.vtable_method(is_static=False)
    def increment(self, amount: int) -> int:
        self.value += amount
        return self.value
    
    @mlc.dataclasses.vtable_method(is_static=True)
    @staticmethod
    def create_default() -> 'WithMethods':
        return WithMethods(0)
```

Sources: [python/mlc/dataclasses/utils.py:293-331]()

### Method Dispatch

When methods are called, a dispatch system routes the call to the appropriate implementation:

```mermaid
sequenceDiagram
    participant PyCode as "Python Code"
    participant PyObj as "Python Object"
    participant VTable as "MLC VTable"
    participant CFunc as "C Function"
    
    PyCode->>PyObj: Call method
    PyObj->>VTable: Look up in type_index2type_methods
    VTable-->>PyObj: Return function pointer
    PyObj->>CFunc: Forward call with args
    CFunc-->>PyObj: Execute and return result
    PyObj-->>PyCode: Return Python value
```

Sources: [python/mlc/_cython/base.py:179-196]()

## C++ to Python: c_class Decorator

The `c_class` decorator exposes existing C++ classes to Python:

```python
@mlc.dataclasses.c_class("mlc.core.DataType")
class DataType(mlc.Object):
    code: int
    bits: int
    lanes: int
    
    def __eq__(self, other) -> bool:
        return (self.code == other.code and 
                self.bits == other.bits and 
                self.lanes == other.lanes)
```

This approach works with C++ types that have already been registered with the MLC type system.

### Registration Process

```mermaid
sequenceDiagram
    participant CppClass as "C++ Class"
    participant Registry as "Type Registry"
    participant PyClass as "Python Class"
    participant Decorator as "@c_class"
    
    CppClass->>Registry: Register type and fields (in C++)
    PyClass->>Decorator: Apply decorator with type_key
    Decorator->>Registry: Look up TypeInfo by key
    Registry-->>Decorator: Return TypeInfo object
    Decorator->>PyClass: Create property accessors
    Decorator->>PyClass: Bind methods 
    Decorator-->>PyClass: Return enhanced class
```

Sources: [python/mlc/dataclasses/c_class.py:27-72](), [python/mlc/_cython/base.py:417-467]()

### Type Mapping

When using `c_class`, Python type annotations should match the C++ field types:

| C++ Type | Python Type |
|----------|-------------|
| `int64_t`, `int32_t`, etc. | `int` |
| `double`, `float` | `float` |
| `bool` | `bool` |
| `char*`, `Str` | `str` |
| `List<T>` | `list[T]` |
| `Dict<K, V>` | `dict[K, V]` |
| `Optional<T>` | `T | None` |
| Custom object types | Corresponding Python class |

The system will emit warnings when type annotations don't match the C++ types.

Sources: [python/mlc/dataclasses/c_class.py:75-121]()

### Error Handling

The bridge between Python and C++ includes robust error handling to ensure exceptions propagate properly across language boundaries:

```mermaid
sequenceDiagram
    participant PyCode as "Python Code"
    participant Bridge as "Cython Bridge"
    participant CppCode as "C++ Code"
    participant Error as "Error System"
    
    PyCode->>Bridge: Call method
    Bridge->>CppCode: Execute C++ code
    CppCode->>Error: Throw C++ exception
    Error->>Bridge: Translate to Python exception
    Bridge->>PyCode: Raise exception
    
    CppCode->>Bridge: Call Python callback
    Bridge->>PyCode: Execute Python code
    PyCode->>Error: Raise Python exception
    Error->>Bridge: Create Error object
    Bridge->>CppCode: Throw C++ exception
```

Exception information is preserved across the language boundary, maintaining stack traces and error messages.

Sources: [python/mlc/_cython/base.py:228-285](), [include/mlc/core/error.h:10-126]()

## Advanced Usage

### Class Hierarchy and Inheritance

Hybrid classes support inheritance hierarchies:

```python
@mlc.dataclasses.py_class("base.class")
class Base(mlc.dataclasses.PyClass):
    base_field: int
    
@mlc.dataclasses.py_class("derived.class")
class Derived(Base):
    derived_field: str
```

The type system tracks inheritance relationships, ensuring proper field offset calculation and method resolution.

Sources: [python/mlc/dataclasses/utils.py:283-290]()

### Structure Definition for Serialization

The structure parameter controls serialization behavior:

```python
@mlc.dataclasses.py_class(structure="bind")
class Container(mlc.dataclasses.PyClass):
    # Fields marked as "bind" participate in deep structuring
    nested: NestedClass = mlc.dataclasses.field(structure="bind")
    
    # Fields marked as "nobind" are handled as simple values
    values: list[int] = mlc.dataclasses.field(structure="nobind")
```

Structure options:
- `None`: No special handling
- `"nobind"`: Simple field copying (default)
- `"bind"`: Deep structural copying including nested fields
- `"var"`: Variable encoding for polymorphic types

Sources: [python/mlc/dataclasses/utils.py:193-239](), [python/mlc/dataclasses/utils.py:242-261]()

### Code Generation with Prototype

The `prototype` utility can generate Python or C++ class definitions from type information:

```python
# Generate Python class definition
py_code = mlc.dataclasses.prototype(my_type, lang="py")

# Generate C++ class definition
cpp_code = mlc.dataclasses.prototype(my_type, lang="c++")
```

This is useful for documentation, code generation, and debugging type mismatches.

Sources: [python/mlc/dataclasses/utils.py:426-454]()

### JIT Compilation

For advanced use cases, you can define C++ classes at runtime and expose them to Python:

```python
# Define C++ class via JIT compilation
mlc.cc.jit_load("""
struct MyObj : public mlc::Object {
    mlc::Str x;
    int32_t y;
    
    MyObj(mlc::Str x, int y) : x(x), y(y) {}
    int32_t YPlusOne() const { return y + 1; }
    
    MLC_DEF_DYN_TYPE(MLC_JIT_EXPORTS, MyObj, Object, "mlc.MyObj");
};

struct MyObjRef : public mlc::ObjectRef {
    MLC_DEF_OBJ_REF(MLC_JIT_EXPORTS, MyObjRef, MyObj, mlc::ObjectRef)
        .Field("x", &MyObj::x)
        .Field("y", &MyObj::y)
        .StaticFn("__init__", mlc::InitOf<MyObj, mlc::Str, int32_t>)
        .MemFn("YPlusOne", &MyObj::YPlusOne);
    MLC_DEF_OBJ_REF_FWD_NEW(MyObjRef)
};
""")

# Use the JIT-defined class from Python
@mlc.dataclasses.c_class("mlc.MyObj")
class MyObj(mlc.Object):
    x: str
    y: int
    
    def YPlusOne(self) -> int:
        return type(self)._C("YPlusOne", self)
```

Sources: [tests/python/test_cc.py:7-54]()

## Usage Examples

### Basic py_class Example

```python
@mlc.dataclasses.py_class
class Point3D(mlc.dataclasses.PyClass):
    x: float
    y: float
    z: float
    
    @mlc.dataclasses.vtable_method(is_static=False)
    def distance_to(self, other: 'Point3D') -> float:
        dx = self.x - other.x
        dy = self.y - other.y
        dz = self.z - other.z
        return (dx*dx + dy*dy + dz*dz) ** 0.5
    
    def __post_init__(self) -> None:
        # Called after initialization
        print(f"Created point at ({self.x}, {self.y}, {self.z})")
```

### Frozen Class Example

```python
@mlc.dataclasses.py_class(frozen=True)
class FrozenConfig(mlc.dataclasses.PyClass):
    name: str
    value: int
    options: list[str]

# Attempt to modify will raise AttributeError
config = FrozenConfig("settings", 42, ["opt1", "opt2"])
# config.value = 43  # This raises AttributeError
```

Sources: [tests/python/test_dataclasses_py_class.py:61-76]()

### Default Values Example

```python
@mlc.dataclasses.py_class
class WithDefaults(mlc.dataclasses.PyClass):
    required: int
    optional: str = "default"
    items: list[int] = mlc.dataclasses.field(default_factory=list)

# Only need to provide required parameters
obj = WithDefaults(42)
assert obj.optional == "default"
assert obj.items == []
```

Sources: [tests/python/test_dataclasses_py_class.py:29-39]()

---

# Page: Foreign Function Interface

# Foreign Function Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/c_api.cc](cpp/c_api.cc)
- [include/mlc/base/lib.h](include/mlc/base/lib.h)
- [include/mlc/core/all.h](include/mlc/core/all.h)
- [include/mlc/core/func.h](include/mlc/core/func.h)
- [include/mlc/core/func_details.h](include/mlc/core/func_details.h)
- [include/mlc/core/reflection.h](include/mlc/core/reflection.h)
- [include/mlc/core/typing.h](include/mlc/core/typing.h)

</details>



The Foreign Function Interface (FFI) system in MLC Python provides the mechanism for seamless function calls across language boundaries between Python and C++. This page documents how functions are registered, exposed, and invoked across these language boundaries, with details on type conversion, error handling, and memory management.

For information about the hybrid class definition system that works with the FFI, see [Hybrid Class Definition](#3.1).

## Overview

The MLC Python FFI system enables bidirectional function calls:

1. C++ functions can be exposed to Python
2. Python functions can be called from C++ code
3. Type conversions happen automatically
4. Errors are properly propagated across language boundaries

```mermaid
flowchart TD
    subgraph "Python Layer"
        PyFunc["Python Function"]
        PyCall["Python Function Call"]
    end
    
    subgraph "Bridge Layer"
        FFI["Foreign Function Interface"]
        Registry["Function Registry"]
        TypeConv["Type Conversion"]
    end
    
    subgraph "C++ Layer"
        CppFunc["C++ Function"]
        CppCall["C++ Function Call"]
    end
    
    PyFunc -- "registered as" --> FFI
    FFI -- "exposed as" --> CppFunc
    CppFunc -- "registered as" --> FFI
    FFI -- "exposed as" --> PyFunc
    
    PyCall -- "invokes" --> FFI
    FFI -- "executes" --> CppCall
    CppCall -- "invokes" --> FFI
    FFI -- "executes" --> PyCall
    
    FFI -- "uses" --> Registry
    FFI -- "performs" --> TypeConv
```

Sources: [include/mlc/core/func.h:1-127](), [include/mlc/core/func_details.h:1-209]()

## Function Object Model

At the core of the FFI system are the `FuncObj` and `Func` classes, which represent callable functions.

```mermaid
classDiagram
    class MLCFunc {
        <<C struct>>
        +call: MLCFuncCallType
        +safe_call: MLCFuncSafeCallType
    }
    
    class FuncObj {
        +operator()(Args...)
        +SafeCallImpl()
        +FromForeign()
    }
    
    class Func {
        +operator()(Args...)
        +GetGlobal(name)
    }
    
    class FuncImpl~FuncType~ {
        +func_: callable
    }
    
    MLCFunc <|-- FuncObj : "inherits"
    FuncObj <|-- FuncImpl : "specializes"
    Func o-- FuncObj : "references"
    
    note for FuncObj "Base class for all callable\nfunction objects"
    note for Func "Reference wrapper for\nfunction objects"
    note for FuncImpl "Template implementation\nthat stores callable"
```

- **FuncObj**: Core representation of a callable function that stores function pointers
- **Func**: Reference wrapper that provides a high-level interface for calling functions
- **FuncImpl**: Template implementation that stores the actual C++ callable

Sources: [include/mlc/core/func.h:13-42](), [include/mlc/core/func.h:49-61](), [include/mlc/core/func_details.h:65-70]()

## Function Registration

Functions are registered in a global registry to make them accessible across language boundaries.

### Registration Mechanism

The `MLC_REGISTER_FUNC` macro is the primary way to register C++ functions for use in Python:

```mermaid
sequenceDiagram
    participant Dev as "Developer Code"
    participant Macro as "MLC_REGISTER_FUNC"
    participant Helper as "FuncRegistryHelper"
    participant Lib as "Lib::FuncSetGlobal"
    participant Registry as "Global Type Table"
    
    Dev->>Macro: MLC_REGISTER_FUNC("func.name")
    Macro->>Helper: Create FuncRegistryHelper
    Helper->>Helper: set_body(lambda function)
    Helper->>Lib: Register function
    Lib->>Registry: Store in global registry
```

Sources: [include/mlc/core/func.h:10-10](), [include/mlc/core/func.h:72-80](), [cpp/c_api.cc:180-190]()

### Example Registrations

```cpp
// Register a void function with no arguments
MLC_REGISTER_FUNC("mlc.example.void_func").set_body([]() -> void { return; });

// Register a function with arguments and return value
MLC_REGISTER_FUNC("mlc.example.add").set_body([](int a, int b) -> int { return a + b; });

// Register a function that handles MLC types
MLC_REGISTER_FUNC("mlc.example.list_func").set_body([](UList list) -> int { 
    return list.size(); 
});
```

Sources: [cpp/c_api.cc:254-263]()

## Function Invocation Mechanism

When a function is invoked through the FFI, several steps occur to handle arguments and return values properly.

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant FFI as "FFI System"
    participant ArgConv as "Argument Conversion"
    participant FuncExec as "Function Execution"
    participant RetConv as "Return Conversion"
    participant ErrorHandler as "Error Handler"
    
    Caller->>FFI: Call function with arguments
    FFI->>ArgConv: Pack and convert arguments
    
    alt Type Mismatch
        ArgConv-->>ErrorHandler: Report type error
        ErrorHandler-->>Caller: Propagate exception
    else Arguments Valid
        ArgConv-->>FFI: Converted arguments
        FFI->>FuncExec: Execute function
        
        alt Function Succeeds
            FuncExec-->>FFI: Raw result
            FFI->>RetConv: Convert return value
            RetConv-->>Caller: Final result
        else Function Throws
            FuncExec-->>ErrorHandler: Capture exception
            ErrorHandler-->>Caller: Propagate exception
        end
    end
```

Sources: [include/mlc/core/func_details.h:15-126](), [include/mlc/core/func.h:18-25]()

### Packed vs. Unpacked Calling

The FFI system supports two calling conventions:

1. **Packed Calling**: Arguments are passed as an array of `AnyView` objects
2. **Unpacked Calling**: Arguments are extracted and passed individually to the function

```cpp
// Packed function signature
void(int32_t num_args, const AnyView *args, Any *ret)

// Unpacked function signature (example)
int(int x, float y, const char* z)
```

The system automatically selects the appropriate calling convention based on the function signature.

Sources: [include/mlc/core/func_details.h:130-147](), [include/mlc/core/func_details.h:192-204]()

## Type Conversion System

The FFI relies on a sophisticated type conversion system to bridge Python and C++ types.

```mermaid
classDiagram
    class AnyView {
        +type_index: int32_t
        +v: MLCValue
        +operator T()
    }
    
    class UnpackCallArgConverter {
        +AsType~Type,i~::Run(AnyView, storage)
    }
    
    class NestedTypeCheck {
        +Run(AnyView)
    }
    
    class FFIStorageInfo {
        +total: int
        +indices: sequence
    }
    
    AnyView <-- UnpackCallArgConverter : "converts"
    UnpackCallArgConverter --> NestedTypeCheck : "verifies nested types"
    UnpackCallArgConverter --> FFIStorageInfo : "uses for storage"
```

- **AnyView**: Base type for all values passed between languages
- **UnpackCallArgConverter**: Handles conversion of arguments to appropriate C++ types
- **NestedTypeCheck**: Verifies type compatibility for nested containers
- **FFIStorageInfo**: Manages temporary storage for complex type conversions

Sources: [include/mlc/core/func_details.h:36-49](), [include/mlc/core/func_details.h:51-102](), [include/mlc/core/typing.h:13-293]()

### Type Checking and Error Handling

The FFI system performs thorough type checking:

1. Basic type compatibility is verified
2. For container types, element types are recursively checked
3. Detailed error messages are generated for type mismatches

```
// Example error message
"Mismatched type on argument #2 when calling: `int(int, str, float)`. Expected `std::string` but got `int`"
```

Sources: [include/mlc/core/func_details.h:63-78](), [include/mlc/core/all.h:20-72]()

## C API Interface

The FFI exposes several C API functions to enable interoperation with Python and other languages.

```mermaid
flowchart TD
    subgraph "Python/Cython Layer"
        PythonCall["Python Function Call"]
    end
    
    subgraph "C API Layer"
        MLCFuncCreate["MLCFuncCreate"]
        MLCFuncSafeCall["MLCFuncSafeCall"]
        MLCFuncSetGlobal["MLCFuncSetGlobal"]
        MLCFuncGetGlobal["MLCFuncGetGlobal"]
    end
    
    subgraph "C++ Implementation"
        FuncObj["FuncObj"]
        TypeTable["TypeTable"]
        SafeCall["FuncObj::SafeCallImpl"]
    end
    
    PythonCall --> MLCFuncSafeCall
    MLCFuncSafeCall --> SafeCall
    
    PythonCall --> MLCFuncCreate
    MLCFuncCreate --> FuncObj
    
    PythonCall --> MLCFuncSetGlobal
    MLCFuncSetGlobal --> TypeTable
    
    PythonCall --> MLCFuncGetGlobal
    MLCFuncGetGlobal --> TypeTable
```

Key C API functions:

| Function | Purpose |
|----------|---------|
| `MLCFuncSetGlobal` | Register a function in the global registry |
| `MLCFuncGetGlobal` | Retrieve a function from the global registry |
| `MLCFuncSafeCall` | Call a function with error handling |
| `MLCFuncCreate` | Create a function object from foreign callable |

Sources: [cpp/c_api.cc:180-205](), [cpp/c_api.cc:192-199]()

## Error Handling and Propagation

The FFI system includes robust error handling to ensure errors are properly propagated across language boundaries.

```mermaid
sequenceDiagram
    participant CppFunc as "C++ Function"
    participant SafeCall as "SafeCallImpl"
    participant CppError as "C++ Exception"
    participant AnyError as "Error in Any"
    participant PyError as "Python Exception"
    
    CppFunc->>CppError: Throw exception
    CppError->>SafeCall: Caught in MLC_SAFE_CALL_BEGIN/END
    SafeCall->>AnyError: Converted to Any
    AnyError->>PyError: Translated to Python exception
    
    note over CppError,AnyError: Error context and traceback preserved
```

Error handling mechanisms:

1. **SafeCallImpl**: Wraps function calls in try-catch blocks
2. **MLC_SAFE_CALL_BEGIN/END**: Macros for standardized error handling
3. **Error objects**: Structured representation of errors

Sources: [include/mlc/core/func.h:29-34](), [cpp/c_api.cc:54-60](), [include/mlc/base/lib.h:85-102]()

## Advanced Use Cases

### Member Function Binding

The FFI system can bind class member functions to make them callable:

```cpp
// Binding a class member function
class MyClass {
public:
    int method(float x) { return static_cast<int>(x); }
};

// Automatically wrapped to expect a MyClass* as first argument
auto bound_method = &MyClass::method;
```

Sources: [include/mlc/core/func_details.h:163-181]()

### Foreign Function Creation

Python functions can be wrapped for use in C++:

```cpp
// Creating a C++ function from a Python function
MLCAny py_func = /* Python function object */;
Func cpp_func = static_cast<AnyView>(py_func);

// Now can call the Python function from C++
cpp_func(1, 2, "hello");
```

Sources: [cpp/c_api.cc:201-205](), [include/mlc/core/func.h:26-28]()

## Integration with the Type System

The FFI works closely with the MLC type system to enable accurate type checking and conversion.

```mermaid
classDiagram
    class TypeObj {
        <<base class>>
    }
    
    class AtomicTypeObj {
        +type_index: int32_t
        +__str__()
        +__cxx_str__()
    }
    
    class ListObj {
        +ty: Type
        +__str__()
        +__cxx_str__()
    }
    
    class DictObj {
        +ty_k: Type
        +ty_v: Type
        +__str__()
        +__cxx_str__()
    }
    
    TypeObj <|-- AtomicTypeObj
    TypeObj <|-- ListObj
    TypeObj <|-- DictObj
    
    note for AtomicTypeObj "Represents primitive types\nlike int, float, bool"
    note for ListObj "Represents List[T] types"
    note for DictObj "Represents Dict[K,V] types"
```

During function calls, the system performs type checking:

1. For simple types, direct conversion is attempted
2. For container types, nested type checking is performed
3. For custom types, registered conversion functions are used

Sources: [include/mlc/core/typing.h:13-293](), [include/mlc/core/all.h:20-72]()

## Best Practices

When working with the FFI system, consider these best practices:

1. **Type Safety**: Use concrete types rather than `Any` when possible
2. **Error Handling**: Always handle potential exceptions from foreign function calls
3. **Memory Management**: Be aware of ownership semantics when passing objects
4. **Performance**: For frequently called functions, prefer static typing over dynamic

Sources: [include/mlc/core/func_details.h:51-102](), [cpp/c_api.cc:254-263]()

---

# Page: Container Types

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

# Page: List Implementation

# List Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mlc/core/dict.h](include/mlc/core/dict.h)
- [include/mlc/core/list.h](include/mlc/core/list.h)
- [python/mlc/core/list.py](python/mlc/core/list.py)
- [tests/python/test_core_list.py](tests/python/test_core_list.py)

</details>



This document details the implementation of the `List` container type in MLC Python, a versatile sequence container designed for seamless interoperability between Python and C++. Both typed and untyped variants are supported, providing flexibility while maintaining strong performance characteristics. For the related dictionary implementation, see [Dictionary Implementation](#4.2).

## Overview

The `List` implementation provides a container similar to Python's built-in `list` but with additional capabilities:

- Optional type safety through generic typing (e.g., `List[int]`)
- Seamless interoperability between Python and C++
- Support for freezing to create immutable sequences
- Standard sequence operations (indexing, iteration, modification)

```mermaid
classDiagram
    class "Object" {
        Base class for all MLC objects
    }
    
    class "UListObj" {
        +capacity: int64_t
        +size: int64_t
        +_frozen: int
        +data: MLCAny*
        +push_back(Any)
        +pop_back()
        +operator[](int64_t)
    }
    
    class "UList" {
        +push_back(Any)
        +pop_back()
        +operator[](int64_t)
        +AsTyped~T~()
    }
    
    class "ListObj~T~" {
        +push_back(T)
        +pop_back()
        +operator[](int64_t)
    }
    
    class "List~T~" {
        +push_back(T)
        +pop_back()
        +operator[](int64_t)
    }
    
    class "Python List" {
        +__getitem__(i)
        +__setitem__(i, value)
        +append(x)
        +insert(i, x)
        +pop(i)
        +clear()
        +extend(iterable)
        +freeze()
        +py()
    }
    
    "Object" <|-- "UListObj" : inherits
    "UListObj" <|-- "ListObj~T~" : specializes
    "ObjectRef" <|-- "UList" : inherits
    "UList" o-- "UListObj" : references
    "UList" <|-- "List~T~" : specializes
    "List~T~" o-- "ListObj~T~" : references
    "Python List" -- "UList" : binds to
```

Sources: [python/mlc/core/list.py:17-24]()(python/mlc/core/list.py:17-24), [include/mlc/core/list.h:12-112]()(include/mlc/core/list.h:12-112), [include/mlc/core/list.h:114-191]()(include/mlc/core/list.h:114-191), [include/mlc/core/list.h:193-253]()(include/mlc/core/list.h:193-253), [include/mlc/core/list.h:255-298]()(include/mlc/core/list.h:255-298)

## Architecture

The `List` implementation uses a layered architecture that separates the Python interface from the C++ implementation, with bindings that enable interoperability.

### Type Hierarchy

```mermaid
flowchart TB
    subgraph "Python Layer"
        PyList["List[T] (Python)"]
    end
    
    subgraph "C++ Layer"
        Object["Object (Base class)"]
        UListObj["UListObj (Untyped storage)"]
        ListObj["ListObj&lt;T&gt; (Typed storage)"]
        UList["UList (Untyped reference)"]
        ListT["List&lt;T&gt; (Typed reference)"]
    end
    
    Object --> UListObj
    UListObj --> ListObj
    
    UList -- "References" --> UListObj
    ListT -- "References" --> ListObj
    
    PyList -- "@c_class_core binding" --> UListObj
    
    classDef container fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class PyList,UListObj,ListObj,UList,ListT container;
```

Sources: [python/mlc/core/list.py:17-18]()(python/mlc/core/list.py:17-18), [include/mlc/core/list.h:12-112]()(include/mlc/core/list.h:12-112), [include/mlc/core/list.h:193-253]()(include/mlc/core/list.h:193-253)

## Implementation Details

### C++ Implementation

The C++ implementation consists of four main classes:

1. **`UListObj`** - Base container for untyped lists:
   - Inherits from `core::ListBase`
   - Stores elements as `Any` objects
   - Provides core list operations
   - Declared in [include/mlc/core/list.h:12-112]()(include/mlc/core/list.h:12-112)

2. **`UList`** - Reference wrapper for `UListObj`:
   - Inherits from `ObjectRef`
   - Provides reference counting for `UListObj`
   - Simplifies memory management
   - Declared in [include/mlc/core/list.h:114-191]()(include/mlc/core/list.h:114-191)

3. **`ListObj<T>`** - Type-specific list container:
   - Inherits from `UListObj`
   - Restricts elements to type `T`
   - Provides type-safe operations
   - Declared in [include/mlc/core/list.h:193-253]()(include/mlc/core/list.h:193-253)

4. **`List<T>`** - Reference wrapper for `ListObj<T>`:
   - Inherits from `UList`
   - Provides type-safe interface
   - Maintains reference counting
   - Declared in [include/mlc/core/list.h:255-298]()(include/mlc/core/list.h:255-298)

#### Memory Layout

```mermaid
flowchart LR
    subgraph "List&lt;T&gt; reference"
        Address["Object address"]
    end
    
    subgraph "ListObj&lt;T&gt; in memory"
        Header["MLCList header"]
        Capacity["capacity: int64_t"]
        Size["size: int64_t"]
        Frozen["_frozen: int"]
        DataPtr["data: Ptr"]
        DataPtr --> Elements
    end
    
    subgraph "Elements array"
        Elem0["Element 0"]
        Elem1["Element 1"]
        ElemN["..."]
        ElemLast["Element (size-1)"]
        
        Elem0 --- Elem1 --- ElemN --- ElemLast
    end
    
    Address ---> Header
```

Sources: [include/mlc/core/list.h:19-22]()(include/mlc/core/list.h:19-22), [include/mlc/core/list.h:27-28]()(include/mlc/core/list.h:27-28)

### Python Implementation

The Python interface is implemented in `python/mlc/core/list.py` and provides a Pythonic API with type annotations support:

```mermaid
classDiagram
    class "Object" {
        Base class
    }
    
    class "List[T]" {
        +capacity: int
        +size: int
        +_frozen: int
        +data: Ptr
        +__getitem__(i)
        +__setitem__(i, value)
        +__iter__()
        +append(x)
        +insert(i, x)
        +pop(i)
        +clear()
        +extend(iterable)
        +freeze()
        +frozen: bool
        +py()
    }
    
    "Object" <|-- "List[T]" : inherits
    "Sequence[T]" <|.. "List[T]" : implements
```

Sources: [python/mlc/core/list.py:17-135]()(python/mlc/core/list.py:17-135)

## Key Features and Usage

### Creating Lists

Lists can be created in several ways:

1. **Empty list:** `List()` or `List[T]()`
2. **From iterables:** `List([1, 2, 3])` or `List[int]([1, 2, 3])`
3. **From generators:** `List[int](i * i for i in range(5))`

Sources: [python/mlc/core/list.py:24-25]()(python/mlc/core/list.py:24-25), [tests/python/test_core_list.py:10-10]()(tests/python/test_core_list.py:10-10), [tests/python/test_core_list.py:17-18]()(tests/python/test_core_list.py:17-18)

### Element Access and Manipulation

Lists support standard Python-like indexing and manipulation:

| Operation | Python Example | C++ Equivalent |
|-----------|----------------|----------------|
| Indexing | `item = my_list[3]` | `item = my_list[3]` |
| Negative indices | `item = my_list[-1]` | N/A (use `size()-1`) |
| Assignment | `my_list[2] = value` | `my_list.Set(2, value)` |
| Append | `my_list.append(value)` | `my_list.push_back(value)` |
| Insert | `my_list.insert(i, value)` | `my_list.insert(i, value)` |
| Pop | `value = my_list.pop(i)` | Manual erase and save |
| Clear | `my_list.clear()` | `my_list.clear()` |
| Extend | `my_list.extend(iterable)` | Loop with push_back |

Sources: [python/mlc/core/list.py:38-53]()(python/mlc/core/list.py:38-53), [python/mlc/core/list.py:55-135]()(python/mlc/core/list.py:55-135), [include/mlc/core/list.h:35-42]()(include/mlc/core/list.h:35-42), [include/mlc/core/list.h:272-292]()(include/mlc/core/list.h:272-292)

### Iteration

```python
# Python iteration
for item in my_list:
    # Process item

# C++ iteration
for (auto& item : my_list) {
    // Process item
}
```

The C++ implementation provides STL-compatible iterators:
- `begin()`, `end()` - Forward iteration
- `rbegin()`, `rend()` - Reverse iteration
- Bidirectional iterator capabilities

Sources: [python/mlc/core/list.py:65-66]()(python/mlc/core/list.py:65-66), [include/mlc/core/list.h:44-76]()(include/mlc/core/list.h:44-76), [include/mlc/core/list.h:82-89]()(include/mlc/core/list.h:82-89)

### Type Safety

Type-safe lists ensure that only elements of the specified type can be stored:

```python
# Python typed list
numbers = List[int]()
numbers.append(1)  # OK
numbers.append("string")  # Runtime type error

# C++ typed list
List<int> numbers;
numbers.push_back(1);  # OK
numbers.push_back("string");  # Compile-time error
```

Type checking for Python lists happens at runtime, while C++ lists benefit from compile-time type checking.

Sources: [include/mlc/core/list.h:194-195]()(include/mlc/core/list.h:194-195), [include/mlc/core/list.h:256-257]()(include/mlc/core/list.h:256-257)

### Freezing Lists

Lists can be made immutable by freezing them:

```python
my_list = List([1, 2, 3])
my_list.freeze()
# my_list.append(4)  # Raises RuntimeError: Cannot modify a frozen list
```

The freeze operation sets an internal flag that causes modification operations to raise exceptions.

Sources: [python/mlc/core/list.py:30-36]()(python/mlc/core/list.py:30-36), [tests/python/test_core_list.py:259-278]()(tests/python/test_core_list.py:259-278)

### Converting to Python Lists

The `py()` method converts an MLC List to a native Python list:

```python
mlc_list = List([1, "text", {3: 4}])
python_list = mlc_list.py()  # Returns a native Python list
```

Sources: [python/mlc/core/list.py:126-127]()(python/mlc/core/list.py:126-127), [tests/python/test_core_list.py:234-256]()(tests/python/test_core_list.py:234-256)

## Python-C++ Interoperability

### Type Conversion

```mermaid
flowchart TD
    subgraph "Python"
        PyList["List[T]"]
        NativeList["Python list"]
    end
    
    subgraph "C++"
        UListObj["UListObj"]
        ListObj["ListObj&lt;T&gt;"]
        UList["UList"]
        ListT["List&lt;T&gt;"]
    end
    
    PyList <---> UListObj
    PyList -- "py()" --> NativeList
    UList -- "AsTyped&lt;T&gt;()" --> ListT
    ListT -- "References" --> ListObj
    UList -- "References" --> UListObj
```

Sources: [python/mlc/core/list.py:126-127]()(python/mlc/core/list.py:126-127), [include/mlc/core/list.h:96-96]()(include/mlc/core/list.h:96-96), [include/mlc/core/list.h:133-133]()(include/mlc/core/list.h:133-133), [include/mlc/core/list.h:301-314]()(include/mlc/core/list.h:301-314)

## Implementation Notes

### Memory Management

- Lists use reference counting via `ObjectRef` for automatic memory management
- The underlying storage is managed in the `MLCList` structure
- Elements are stored contiguously for better cache locality
- Capacity may exceed size, with automatic resizing when needed

Sources: [include/mlc/core/list.h:24-31]()(include/mlc/core/list.h:24-31)

### Performance Considerations

- Contiguous memory layout provides efficient indexing
- Operations like `append()` have amortized O(1) complexity due to capacity management
- Reference counting simplifies memory management but may add overhead
- Type checking in Python happens at runtime, which can affect performance compared to C++

### Example Usage Patterns

```python
# Creating and populating a list
items = List[int]()
for i in range(10):
    items.append(i * i)

# Accessing elements
first = items[0]
last = items[-1]

# Iteration
for item in items:
    print(item)

# Modification with type safety
items[5] = 100  # OK
# items[6] = "string"  # Type error

# Freezing to prevent modification
items.freeze()
# items.append(100)  # RuntimeError
```

Sources: [tests/python/test_core_list.py]()(tests/python/test_core_list.py)

## Summary

The `List` implementation in MLC Python provides a flexible, high-performance sequence container that works seamlessly between Python and C++. It combines Python's ease of use with C++'s type safety and performance characteristics, making it suitable for a wide range of applications within the MLC ecosystem.

---

# Page: Dictionary Implementation

# Dictionary Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mlc/core/dict.h](include/mlc/core/dict.h)
- [include/mlc/core/list.h](include/mlc/core/list.h)
- [python/mlc/core/dict.py](python/mlc/core/dict.py)
- [tests/python/test_core_dict.py](tests/python/test_core_dict.py)

</details>



This page documents the dictionary container type in MLC Python, which provides a key-value mapping data structure with both typed and untyped variants. The dictionary implementation enables seamless operations across Python and C++ code while maintaining type safety where needed. For information about other container types, see the [Container Types Overview](#4) and [List Implementation](#4.1).

## Dictionary Architecture

The dictionary implementation follows MLC's pattern of providing typed and untyped variants with a consistent API. Both variants are built on a common base structure with Python integration.

### Dictionary Class Hierarchy

```mermaid
classDiagram
    class Object {
        Base class for all objects
    }
    
    class ObjectRef {
        Reference wrapper
    }
    
    class UDictObj {
        Untyped dictionary
        +at(Any)
        +operator[](Any)
        +erase(Any)
        +clear()
        +size()
        +begin()
        +end()
    }
    
    class UDict {
        Untyped dictionary ref
        +at(Any)
        +operator[](Any)
        +find(Any)
        +erase(Any)
        +AsTyped~K,V~()
    }
    
    class "DictObj~K,V~" {
        Typed dictionary
        +at(K)
        +operator[](K)
        +Set(K, V)
        +find(K)
    }
    
    class "Dict~K,V~" {
        Typed dictionary ref
        +at(K)
        +operator[](K)
        +Set(K, V)
        +find(K)
    }
    
    class "PythonDict" {
        Python-facing Dict class
        +keys()
        +values() 
        +items()
        +freeze()
        +py()
    }
    
    Object <|-- UDictObj
    ObjectRef <|-- UDict
    UDictObj <|-- "DictObj~K,V~"
    UDict <|-- "Dict~K,V~"
    UDict -- "PythonDict" : Python binding
    "Dict~K,V~" -- "PythonDict" : Python binding
```

Sources: [include/mlc/core/dict.h:10-300](), [python/mlc/core/dict.py:26-160]()

### Type Management and Variant Relationships

```mermaid
flowchart TB
    subgraph "Python Layer"
        PyDict["Python Dict Class"]
        PyKeys["KeysView"]
        PyValues["ValuesView"]
        PyItems["ItemsView"]
    end
    
    subgraph "C++ Layer"
        UDict["UDict\nUntyped Dictionary"]
        TypedDict["Dict<K,V>\nTyped Dictionary"]
        AsTyped["AsTyped<K,V>() Method"]
    end
    
    PyDict --> PyKeys
    PyDict --> PyValues
    PyDict --> PyItems
    
    PyDict -.-> UDict
    UDict --> AsTyped
    AsTyped --> TypedDict
    TypedDict -.-> PyDict
    
    style UDict stroke-width:2px
    style TypedDict stroke-width:2px
    style PyDict stroke-width:2px
```

Sources: [include/mlc/core/dict.h:302-317](), [python/mlc/core/dict.py:74-81]()

## Dictionary API

The dictionary provides a flexible API for both Python and C++ users, supporting standard dictionary operations.

### Creation and Initialization

Dictionaries can be created in several ways:

- Empty dictionary: `Dict()`
- From key-value pairs: `Dict({key1: value1, key2: value2})`
- From an iterable of tuples: `Dict([('a', 1), ('b', 2)])`
- With keyword arguments: `Dict(a=1, b=2)`
- In C++: `Dict<KeyType, ValueType> myDict;`

Sources: [python/mlc/core/dict.py:33-48](), [include/mlc/core/dict.h:115-119](), [include/mlc/core/dict.h:270-275]()

### Core Operations

#### Access Operations

| Operation | Python Example | C++ Example | Description |
|-----------|----------------|-------------|-------------|
| Get item | `value = dict[key]` | `value = dict[key]` | Access value by key |
| Get with default | `value = dict.get(key, default)` | `auto it = dict.find(key)` | Access with default value |
| Contains | `key in dict` | `dict.count(key) > 0` | Check if key exists |
| Size | `len(dict)` | `dict.size()` | Number of key-value pairs |

Sources: [python/mlc/core/dict.py:91-147](), [include/mlc/core/dict.h:122-133](), [include/mlc/core/dict.h:280-283]()

#### Modification Operations

| Operation | Python Example | C++ Example | Description |
|-----------|----------------|-------------|-------------|
| Set item | `dict[key] = value` | `dict.Set(key, value)` | Set/update value for key |
| Delete item | `del dict[key]` | `dict.erase(key)` | Remove a key-value pair |
| Pop item | `value = dict.pop(key)` | `dict.erase(key)` | Remove and return value |
| Clear | `dict.clear()` | `dict.clear()` | Remove all items |

Sources: [python/mlc/core/dict.py:94-127](), [include/mlc/core/dict.h:284-289]()

### Iteration

Dictionaries support standard iteration patterns:

```python
# Iterate over keys
for key in my_dict:
    print(key)
    
# Iterate over values
for value in my_dict.values():
    print(value)
    
# Iterate over key-value pairs
for key, value in my_dict.items():
    print(key, value)
```

In C++, iteration is supported via standard iterator methods:

```cpp
// Iterate using range-based for
for (const auto& pair : my_dict) {
    auto key = pair.first;
    auto value = pair.second;
}

// Iterate using explicit iterators
for (auto it = my_dict.begin(); it != my_dict.end(); ++it) {
    auto key = (*it).first;
    auto value = (*it).second;
}
```

Sources: [python/mlc/core/dict.py:53-72](), [python/mlc/core/dict.py:163-210](), [include/mlc/core/dict.h:245-252](), [include/mlc/core/dict.h:290-297]()

## Special Features

### Dictionary Freezing

Dictionaries can be frozen to make them immutable:

```python
my_dict = Dict({"a": 1, "b": 2})
my_dict.freeze()  # Dictionary becomes immutable
# my_dict["c"] = 3  # This would raise a RuntimeError
```

Once frozen, any attempt to modify the dictionary will raise a `RuntimeError`.

Sources: [python/mlc/core/dict.py:83-89](), [python/mlc/core/dict.py:94-126]()

### Conversion to Python Native Dict

MLC dictionaries can be converted to Python native dictionaries:

```python
mlc_dict = Dict({"a": 1, "b": Dict({"c": 2})})
py_dict = mlc_dict.py()  # Converts to native Python dict recursively
```

Sources: [python/mlc/core/dict.py:159-160]()

### Type Conversion

Untyped dictionaries can be converted to typed ones using `AsTyped`:

```cpp
UDict udict = /* ... */;
Dict<std::string, int> typed_dict = udict.AsTyped<std::string, int>();
```

Sources: [include/mlc/core/dict.h:120-120](), [include/mlc/core/dict.h:302-304]()

## Implementation Details

### Internal Storage

The dictionary is implemented using a hash table structure for efficient lookups. The implementation manages memory for both keys and values while supporting the bridge between Python and C++.

```mermaid
flowchart LR
    subgraph "Dict Internal Structure"
        Header["_mlc_header"]
        Size["size"]
        Capacity["capacity"]
        Frozen["frozen"]
        DataPtr["data pointer"]
        
        subgraph "Hash Table"
            Buckets["Hash Buckets"]
            Entries["Key-Value Entries"]
        end
    end
    
    Header --- Size
    Header --- Capacity
    Header --- Frozen
    Header --- DataPtr
    DataPtr --> Buckets
    Buckets --> Entries
```

Sources: [include/mlc/core/dict.h:10-17](), [include/mlc/core/dict.h:145-149]()

### Iterator Implementation

The dictionary uses specialized iterator implementations to support traversal of key-value pairs:

```mermaid
classDiagram
    class "IterState" {
        -dict_obj
        -index
        +At()
        +Add()
        +Sub()
    }
    
    class "Iter~bool~" {
        -State i
        +operator++()
        +operator--()
        +operator*()
    }
    
    class "iterator" {
        Typed iterator
    }
    
    class "const_iterator" {
        Const iterator
    }
    
    "IterState" <-- "Iter~bool~" : contains
    "Iter~bool~" <|-- "iterator" : specializes
    "Iter~bool~" <|-- "const_iterator" : specializes
```

Sources: [include/mlc/core/dict.h:32-62](), [include/mlc/core/dict.h:182-217]()

## Python-C++ Integration

The dictionary implementation exemplifies MLC's approach to Python-C++ interoperability, with a Python class that wraps and exposes the C++ functionality.

```mermaid
sequenceDiagram
    participant PyCode as "Python Code"
    participant PyDict as "Python Dict Class"
    participant Bridge as "C++ Bridge"
    participant CDict as "C++ Dict Implementation"
    
    PyCode->>PyDict: Create Dict
    PyDict->>Bridge: _mlc_init(key, value, ...)
    Bridge->>CDict: Allocate and initialize
    
    PyCode->>PyDict: dict[key]
    PyDict->>Bridge: Dict._C(b"__getitem__", self, key)
    Bridge->>CDict: C++ lookup operation
    CDict-->>PyDict: Return value
    PyDict-->>PyCode: Return Python value
```

Sources: [python/mlc/core/dict.py:33-48](), [python/mlc/core/dict.py:91-102](), [include/mlc/core/dict.h:151-158]()

## Mapping to Standard Interfaces

The Python `Dict` class implements the standard Python `Mapping` protocol, providing compatible behavior with native Python dictionaries:

```mermaid
classDiagram
    class "Mapping~K,V~" {
        <<Python ABC>>
        +__getitem__(K)
        +__iter__()
        +__len__()
        +get(K, default)
        +items()
        +keys()
        +values()
    }
    
    class "Dict~K,V~" {
        <<MLC Python>>
        +__getitem__(K)
        +__setitem__(K, V)
        +__delitem__(K)
        +__iter__()
        +__len__()
        +get(K, default)
        +items()
        +keys()
        +values()
        +freeze()
        +py()
    }
    
    class "_DictKeysView" {
        +__iter__()
        +__contains__()
    }
    
    class "_DictValuesView" {
        +__iter__()
        +__contains__()
    }
    
    class "_DictItemsView" {
        +__iter__()
        +__contains__()
    }
    
    "Mapping~K,V~" <|-- "Dict~K,V~" : implements
    "Dict~K,V~" --> "_DictKeysView" : returns
    "Dict~K,V~" --> "_DictValuesView" : returns
    "Dict~K,V~" --> "_DictItemsView" : returns
```

Sources: [python/mlc/core/dict.py:27-27](), [python/mlc/core/dict.py:50-147](), [python/mlc/core/dict.py:163-210]()

---

# Page: Data Representation

# Data Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mlc/core/object_path.h](include/mlc/core/object_path.h)
- [include/mlc/core/tensor.h](include/mlc/core/tensor.h)
- [python/mlc/dataclasses/utils.py](python/mlc/dataclasses/utils.py)
- [tests/python/test_core_tensor.py](tests/python/test_core_tensor.py)
- [tests/python/test_dataclasses_prototype.py](tests/python/test_dataclasses_prototype.py)
- [tests/python/test_dataclasses_py_class.py](tests/python/test_dataclasses_py_class.py)

</details>



## Overview

The MLC Python framework includes a comprehensive data representation system that enables seamless interoperability between Python and C++. This page documents the core data structures, types, and mechanisms used to represent and manipulate data within the framework.

For details on container types that build on this foundation, see [Container Types](#4). For information about the Python-C++ interoperability layer that enables these data representations, see [Python-C++ Interoperability](#3).

The data representation system provides:
- A structured way to define and manipulate composite data types via dataclasses
- Tensor objects for efficient numerical computation
- Object paths for referencing nested data structures
- Support for device and data type abstractions

```mermaid
graph TD
    subgraph "Data Representation Layer"
        DataClasses["Dataclasses System"]
        TensorObjects["Tensor Objects"]
        ObjectPaths["Object Paths"]
        DeviceTypes["Device & Data Types"]
    end
    
    subgraph "Core Object System"
        Object["mlc.Object"]
        TypeSystem["Type System"]
        StructOps["Structural Operations"]
    end
    
    subgraph "Container Layer"
        List["List Container"]
        Dict["Dictionary Container"]
    end
    
    DataClasses -->|extends| Object
    TensorObjects -->|extends| Object
    ObjectPaths -->|extends| Object
    
    DataClasses -->|uses| TypeSystem
    TensorObjects -->|uses| TypeSystem
    ObjectPaths -->|uses| TypeSystem
    
    DataClasses -->|contains| List
    DataClasses -->|contains| Dict
    
    List -->|references via| ObjectPaths
    Dict -->|references via| ObjectPaths
    
    TensorObjects -->|uses| DeviceTypes
```

Sources: [python/mlc/dataclasses/utils.py:123-190](), [include/mlc/core/tensor.h:11-135](), [include/mlc/core/object_path.h:12-38]()

## Dataclasses System

The dataclass system provides a way to define structured data types that work seamlessly across Python and C++. It is built on Python's standard dataclasses but enhanced with C++ interoperability and additional features like field customization and structural operations.

### Key Components

```mermaid
classDiagram
    class PyClass {
        +_mlc_type_info: TypeInfo
        +_mlc_init()
        +_mlc_setattr()
        +__post_init__()
    }
    
    class TypeInfo {
        +type_key: str
        +type_index: int
        +fields: list[TypeField]
        +d_fields: list[Field]
    }
    
    class TypeField {
        +name: str
        +offset: int
        +num_bytes: int
        +frozen: bool
        +ty: Type
    }
    
    class Field {
        +name: str
        +structure: str
        +default_factory: Callable
    }
    
    class Structure {
        +kind: str
        +fields: tuple[str]
    }
    
    PyClass *-- TypeInfo : contains
    TypeInfo *-- TypeField : contains
    TypeInfo *-- Field : contains
    Field --> Structure : configures
```

Sources: [python/mlc/dataclasses/utils.py:29-56](), [python/mlc/dataclasses/utils.py:193-219]()

### Defining Dataclasses

Dataclasses in MLC are defined using decorators: `@py_class` for Python-only classes and `@c_class` for classes with C++ interoperability. These decorators register the class with the type system and set up the necessary infrastructure for cross-language compatibility.

Example of a dataclass definition:

```python
@mlcd.py_class("my.namespace.MyClass")
class MyClass(mlcd.PyClass):
    field_a: int
    field_b: str
    optional_field: Optional[float] = None
    container_field: list[int] = mlcd.field(default_factory=list)
```

The fields in a dataclass can have various types, including primitive types, container types, and other dataclasses. Fields can also have default values or default factory functions.

Sources: [tests/python/test_dataclasses_py_class.py:8-37](), [tests/python/test_dataclasses_py_class.py:67-76]()

### Field Customization

Fields can be customized using the `field` function, which allows specifying:
- Default values or factory functions
- Structural binding options for equality and copying

```mermaid
flowchart TD
    subgraph "Field Definition"
        Field["Field"]
        Default["Default Value"]
        DefaultFactory["Default Factory"]
        Structure["Structure Options"]
    end
    
    subgraph "Structure Options"
        Bind["bind - Include in equality/copying"]
        NoBind["nobind - Exclude from equality/copying"]
    end
    
    Field -->|may have| Default
    Field -->|may have| DefaultFactory
    Field -->|has| Structure
    
    Structure -->|can be| Bind
    Structure -->|can be| NoBind
```

Sources: [python/mlc/dataclasses/utils.py:106-120](), [python/mlc/dataclasses/utils.py:262-280]()

### Frozen Dataclasses

Dataclasses can be created as immutable ("frozen") by setting the `frozen=True` parameter. Frozen dataclasses prevent direct modification of attributes after initialization, ensuring data consistency.

```python
@mlcd.py_class("my.namespace.FrozenClass", frozen=True)
class FrozenClass(mlcd.PyClass):
    field_a: int
    field_b: str
```

When a dataclass is frozen, both its fields and any container fields (like lists or dictionaries) are also frozen, preventing modification at any level.

Sources: [tests/python/test_dataclasses_py_class.py:61-76](), [tests/python/test_dataclasses_py_class.py:191-220]()

### Python-C++ Bridging

The dataclass system automatically handles conversion between Python and C++ representations. This includes:
- Automatic type conversion for primitive types
- Reference handling for object types
- Container type conversion

```mermaid
flowchart TB
    subgraph "Python Side"
        PyClass["Python Dataclass"]
        PyFields["Python Fields"]
    end
    
    subgraph "Bridge Layer"
        TypeInfo["TypeInfo Registration"]
        FieldMapping["Field Mapping"]
        TypeConversion["Type Conversion"]
    end
    
    subgraph "C++ Side"
        CppStruct["C++ Structure"]
        CppFields["C++ Fields"]
    end
    
    PyClass -->|registers| TypeInfo
    PyFields -->|mapped to| FieldMapping
    
    TypeInfo -->|defines| CppStruct
    FieldMapping -->|converts| TypeConversion
    TypeConversion -->|populates| CppFields
    
    CppStruct -->|accessed from| PyClass
    CppFields -->|accessed from| PyFields
```

Sources: [python/mlc/dataclasses/utils.py:356-454](), [tests/python/test_dataclasses_prototype.py:5-47]()

## Tensor Objects

Tensors are a fundamental data structure in MLC for representing multi-dimensional arrays with specific data types and device placements. They are designed to be efficiently manipulated and transferred between Python and C++, with optional integration with other ML frameworks.

### Tensor Structure

The `Tensor` class is a reference-counting wrapper around `TensorObj`, which contains the actual tensor data. The internal structure follows the DLPack convention for interoperability with other ML frameworks.

```mermaid
classDiagram
    class Tensor {
        +data(): void*
        +device(): DLDevice
        +ndim(): int32_t
        +dtype(): DLDataType
        +shape(): int64_t*
        +strides(): int64_t*
        +byte_offset(): uint64_t
        +numpy(): numpy.ndarray
        +torch(): torch.Tensor
        +base64(): str
    }
    
    class TensorObj {
        -tensor: DLTensor
        -manager_ctx: void*
        +DLPack(): DLManagedTensor*
        +ToBytes(): Str
        +ToBase64(): Str
        +FromBytes(source: Str): TensorObj
        +FromBase64(source: Str): TensorObj
    }
    
    class DLTensor {
        +data: void*
        +device: DLDevice
        +ndim: int32_t
        +dtype: DLDataType
        +shape: int64_t*
        +strides: int64_t*
        +byte_offset: uint64_t
    }
    
    Tensor --> TensorObj : references
    TensorObj *-- DLTensor : contains
```

Sources: [include/mlc/core/tensor.h:11-92](), [include/mlc/core/tensor.h:172-191]()

### Creating and Using Tensors

Tensors can be created from various sources, including NumPy arrays, PyTorch tensors, DLPack tensors, or from serialized representations.

Key tensor operations and properties:
- Creation from external array libraries
- Shape, stride, and data type information
- Device placement information (CPU, CUDA, etc.)
- Serialization to/from bytes or base64

```mermaid
flowchart LR
    subgraph "External Sources"
        Numpy["NumPy Array"]
        PyTorch["PyTorch Tensor"]
        DLPack["DLPack Tensor"]
        Base64["Base64 String"]
    end
    
    subgraph "MLC Tensor"
        Tensor["mlc.Tensor"]
        Properties["Shape, Dtype, Device"]
        Data["Data Buffer"]
    end
    
    Numpy -->|conversion| Tensor
    PyTorch -->|conversion| Tensor
    DLPack -->|conversion| Tensor
    Base64 -->|deserialization| Tensor
    
    Tensor -->|serialization| Base64
    Tensor -->|exposes| Properties
    Tensor -->|contains| Data
```

Sources: [tests/python/test_core_tensor.py:12-50](), [tests/python/test_core_tensor.py:79-111]()

## Object Paths

Object Paths provide a way to reference nested components within complex data structures. They can represent field access, list indexing, or dictionary key access, enabling precise navigation through nested objects.

### Structure and Components

```mermaid
classDiagram
    class ObjectPath {
        +Root(): ObjectPath
        +with_field(name: str): ObjectPath
        +with_list_index(index: int): ObjectPath
        +with_dict_key(key: Any): ObjectPath
        +equal(other: ObjectPathObj): bool
        +get_prefix(length: int): ObjectPathObj
        +is_prefix_of(other: ObjectPathObj): bool
    }
    
    class ObjectPathObj {
        +kind: int32_t
        +key: Any
        +prev: Optional[ObjectRef]
        +length: int64_t
    }
    
    ObjectPath --> ObjectPathObj : references
    ObjectPathObj --> ObjectPathObj : links to previous
```

The `kind` field in `ObjectPathObj` determines the type of path segment:
- `-1`: Root path
- `0`: Field access (key is a field name)
- `1`: List index access (key is an integer index)
- `2`: Dictionary key access (key is any value)

Sources: [include/mlc/core/object_path.h:12-38](), [include/mlc/core/object_path.h:40-61]()

### Object Path Navigation

Object Paths can be built incrementally to navigate through complex nested data structures:

```mermaid
flowchart LR
    Root["Root Path"]
    Field["Field Access"]
    List["List Index"]
    Dict["Dictionary Key"]
    
    Root -->|with_field| Field
    Field -->|with_list_index| List
    List -->|with_dict_key| Dict
    
    subgraph "Example Path"
        Path["obj.field_a[5]['key']"]
    end
    
    Root -->|"with_field('field_a')"| FA["field_a"]
    FA -->|"with_list_index(5)"| LI["field_a[5]"]
    LI -->|"with_dict_key('key')"| DK["field_a[5]['key']"]
    DK === Path
```

Object Paths also support equality comparison and prefix checking, which is useful for determining relationships between different paths.

Sources: [include/mlc/core/object_path.h:63-172]()

## Device and Data Types

MLC provides abstractions for device placement and data types, which are particularly important for tensor operations and cross-device computation.

### Device Representation

Devices are represented using the `DLDevice` structure, which includes the device type (e.g., CPU, CUDA) and device ID. This allows specifying where data should be stored and computations performed.

```mermaid
classDiagram
    class DLDevice {
        +device_type: int
        +device_id: int
    }
    
    class DeviceTypes {
        CPU: 1
        CUDA: 2
        OpenCL: 4
        Vulkan: 7
        Metal: 8
        WebGPU: 12
    }
    
    DLDevice --> DeviceTypes : uses
```

### Data Types

Data types are represented using the `DLDataType` structure, which specifies the data type code (e.g., float, int), bits (e.g., 32, 64), and lanes (for vectorized types).

```mermaid
classDiagram
    class DLDataType {
        +code: uint8_t
        +bits: uint8_t
        +lanes: uint16_t
    }
    
    class TypeCodes {
        Float: 2
        Int: 0
        UInt: 1
        Bool: 6
    }
    
    DLDataType --> TypeCodes : uses
```

The data type system enables consistent representation of different numeric types across languages and devices, ensuring data integrity during computations.

Sources: [include/mlc/core/tensor.h:66-67](), [include/mlc/core/tensor.h:181-183](), [tests/python/test_core_tensor.py:16-21](), [tests/python/test_core_tensor.py:61-66]()

## Summary

The data representation system in MLC Python provides a comprehensive foundation for defining, manipulating, and transferring data between Python and C++. Key components include:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| Dataclasses | Define structured data types | Python-C++ interoperability, field customization, frozen instances |
| Tensor Objects | Represent numerical arrays | Multi-dimensional data, device placement, framework interoperability |
| Object Paths | Reference nested data | Field access, list indexing, dictionary key access |
| Device & Data Types | Specify computation targets | Device abstraction, consistent data type representation |

This data representation system forms the foundation for higher-level operations and components in the MLC framework, enabling efficient and consistent data manipulation across language boundaries.

---

# Page: Dataclasses

# Dataclasses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/mlc/_cython/base.py](python/mlc/_cython/base.py)
- [python/mlc/dataclasses/c_class.py](python/mlc/dataclasses/c_class.py)
- [python/mlc/dataclasses/py_class.py](python/mlc/dataclasses/py_class.py)
- [python/mlc/dataclasses/utils.py](python/mlc/dataclasses/utils.py)
- [tests/python/test_cython_traceback.py](tests/python/test_cython_traceback.py)
- [tests/python/test_dataclasses_prototype.py](tests/python/test_dataclasses_prototype.py)
- [tests/python/test_dataclasses_py_class.py](tests/python/test_dataclasses_py_class.py)

</details>



## Introduction

The MLC Python dataclasses system provides a bridge between Python's declarative data structures and C++ object representations, enabling seamless interoperability between the two languages. This system is a fundamental part of the Python-C++ interoperation layer in MLC Python, allowing developers to define classes that work consistently across both languages.

For information about the Type System that underlies dataclasses, see [Type System](#2.1). For details about Container Types that can be used within dataclasses, see [Container Types](#4).

Sources: [python/mlc/dataclasses/utils.py:1-459](), [python/mlc/dataclasses/py_class.py:1-205]()

## Architecture

The dataclasses system builds on the core object system of MLC Python to provide a higher-level abstraction for defining structured data. It integrates with Python's typing system while mapping to C++ types and memory layouts.

```mermaid
graph TD
    subgraph "Python Layer"
        PyClass["PyClass"]
        Decorators["Decorators (@py_class, @c_class)"]
        FieldDef["Field Definitions"]
        TypeAnnos["Type Annotations"]
    end
    
    subgraph "Dataclasses Bridge Layer"
        TypeInfo["TypeInfo"]
        Fields["Fields & TypeFields"]
        Methods["Method Binding"]
        Structure["Structure Definition"]
        Prototype["Prototype Generation"]
    end
    
    subgraph "C++ Layer"
        CppObject["C++ Object Representation"]
        VTable["Virtual Method Table"]
        MemLayout["Memory Layout"]
        Reflection["Field Reflection"]
    end
    
    PyClass --> TypeInfo
    Decorators --> TypeInfo
    FieldDef --> Fields
    TypeAnnos --> Fields
    
    TypeInfo --> CppObject
    Fields --> MemLayout
    Methods --> VTable
    Structure --> Reflection
    Prototype --> CppObject
    
    style PyClass stroke-width:2px
    style TypeInfo stroke-width:2px
    style CppObject stroke-width:2px
```

Sources: [python/mlc/dataclasses/py_class.py:37-44](), [python/mlc/_cython/base.py:211-226]()

## Key Components

### Decorator System

MLC Python provides two main decorators for defining dataclasses:

1. `@py_class` - Creates a new Python class with C++ interoperability
2. `@c_class` - Wraps an existing C++ class with a Python interface

These decorators handle type registration, field mapping, and method binding to create a seamless interface between Python and C++.

```mermaid
flowchart LR
    subgraph "Class Definition"
        PythonClass["Python Class Definition"]
        TypeAnnotations["Type Annotations"]
        DefaultValues["Default Values"]
        Methods["Method Definitions"]
    end
    
    subgraph "Decorator Processing"
        py_class["@py_class Decorator"]
        inspect["inspect_dataclass_fields()"]
        add_fields["_add_field_properties()"]
        register["Type Registration"]
    end
    
    subgraph "Result"
        ProxyClass["Proxy Class"]
        FieldProps["Field Properties"]
        VtableMethods["VTable Methods"]
        InitMethod["__init__ Method"]
    end
    
    PythonClass --> py_class
    TypeAnnotations --> inspect
    DefaultValues --> inspect
    Methods --> py_class
    
    py_class --> inspect
    inspect --> add_fields
    add_fields --> register
    
    register --> ProxyClass
    register --> FieldProps
    register --> VtableMethods
    register --> InitMethod
```

Sources: [python/mlc/dataclasses/py_class.py:47-164](), [python/mlc/dataclasses/c_class.py:27-72]()

### PyClass Base

All dataclasses in MLC Python inherit from the `PyClass` base, which itself inherits from `Object`. This base class provides the foundation for reflection and C++ interoperability.

```python
@py_class("mlc.testing.MyClass")
class MyClass(mlcd.PyClass):
    field1: int
    field2: str
    optional_field: Optional[float] = None
    
    def some_method(self) -> str:
        return f"{self.field1}: {self.field2}"
```

Sources: [python/mlc/dataclasses/py_class.py:37-45](), [tests/python/test_dataclasses_py_class.py:8-21]()

### Fields and Type Mapping

The system maps Python type annotations to C++ types at runtime, generating the appropriate memory layout and accessors.

```mermaid
classDiagram
    class Field {
        +structure: "bind"|"nobind"|None
        +default_factory: Callable
        +name: str|None
    }
    
    class TypeField {
        +name: str
        +offset: int
        +num_bytes: int
        +frozen: bool
        +ty: Type
        +getter: Callable
        +setter: Callable
    }
    
    class TypeInfo {
        +type_cls: type|None
        +type_index: int
        +type_key: str
        +type_depth: int
        +type_ancestors: tuple[int,...]
        +fields: tuple[TypeField,...]
        +d_fields: tuple[Field,...]
        +get_parent(): TypeInfo
    }
    
    TypeInfo "1" --> "*" TypeField : contains
    TypeInfo "1" --> "*" Field : contains
```

Sources: [python/mlc/_cython/base.py:168-226](), [python/mlc/dataclasses/utils.py:106-120]()

## Structure and Field Attributes

Fields in MLC dataclasses can be customized using the `field()` function, which allows setting default values and structure behavior.

### Field Configuration

```python
field(*, default: Any = MISSING, default_factory: Any = MISSING, 
      structure: Literal["bind", "nobind"] | None = "nobind") -> Any
```

- `default`: Direct default value for the field
- `default_factory`: A callable that returns a default value
- `structure`: How the field interacts with structural operations:
  - `"nobind"` (default): Field participates in structure but not binding
  - `"bind"`: Field participates in structural binding
  - `None`: Field doesn't participate in structure

### Structure Definition

The Structure class defines how a dataclass participates in structural operations:

```mermaid
classDiagram
    class Structure {
        +kind: "bind"|"nobind"|"var"|None
        +fields: tuple[str,...]
        +_type_check()
        +__post_init__()
    }
    
    class py_class {
        +type_key: str
        +init: bool
        +repr: bool
        +frozen: bool
        +structure: str|None
    }
    
    py_class ..> Structure : creates
    
    note for Structure "Controls structural operations\nfor equal, hash, and copy"
    note for py_class "Decorator that configures\nstructure behavior"
```

Sources: [python/mlc/dataclasses/utils.py:193-239](), [python/mlc/dataclasses/py_class.py:52-67]()

## Python-C++ Interoperability

### Type Registration Flow

The dataclasses system registers types with a global type registry, allowing runtime lookup and interoperability.

```mermaid
sequenceDiagram
    participant PY as Python Code
    participant DC as Dataclass Decorator
    participant TI as TypeInfo Creation
    participant TR as Type Registration
    participant CT as C++ Type System
    
    PY->>DC: @py_class decorated class
    DC->>TI: Create TypeInfo
    TI->>DC: Return TypeInfo object
    DC->>TR: Register fields and structure
    TR->>CT: Register with C++ type system
    CT-->>TR: Return type_index
    TR-->>DC: Store type_index
    DC->>PY: Return decorated class
```

Sources: [python/mlc/dataclasses/py_class.py:80-96](), [python/mlc/dataclasses/utils.py:123-190]()

### Memory Layout and Field Access

When a dataclass is created, the system computes memory offsets for fields and generates getter/setter functions.

```mermaid
graph TD
    subgraph "Memory Layout"
        MLCHeader["_mlc_header: MLCHeader"]
        Field1["field1: type1"]
        Field2["field2: type2"]
        FieldN["fieldN: typeN"]
    end
    
    subgraph "Property Access"
        Getter1["field1 Getter"]
        Setter1["field1 Setter"]
        Getter2["field2 Getter"]
        Setter2["field2 Setter"]
        GetterN["fieldN Getter"]
        SetterN["fieldN Setter"]
    end
    
    MLCHeader --> Field1 --> Field2 --> FieldN
    
    Field1 --> Getter1
    Field1 --> Setter1
    Field2 --> Getter2
    Field2 --> Setter2
    FieldN --> GetterN
    FieldN --> SetterN
```

Sources: [python/mlc/dataclasses/py_class.py:167-180](), [python/mlc/_cython/base.py:367-390]()

## Usage Patterns

### Basic Class Definition

The most common usage pattern is creating a new class with the `@py_class` decorator:

```python
@mlcd.py_class("my.module.ClassName")
class ClassName(mlcd.PyClass):
    field1: int
    field2: str
    optional_field: Optional[float] = None
```

Sources: [tests/python/test_dataclasses_py_class.py:8-21]()

### Inheritance and Field Override

Derived classes can add new fields and inherit fields from parent classes:

```python
@mlcd.py_class("my.module.BaseClass")
class BaseClass(mlcd.PyClass):
    base_field1: int
    base_field2: str

@mlcd.py_class("my.module.DerivedClass")
class DerivedClass(BaseClass):
    derived_field1: float
    derived_field2: Optional[str]
```

Sources: [tests/python/test_dataclasses_py_class.py:23-27](), [tests/python/test_dataclasses_py_class.py:41-44]()

### Default Values

Fields can have default values either directly or through a default factory:

```python
@mlcd.py_class("my.module.WithDefaults")
class WithDefaults(mlcd.PyClass):
    required_field: int
    list_field: list[int] = mlcd.field(default_factory=list)
    optional_field: Optional[str] = None
```

Sources: [tests/python/test_dataclasses_py_class.py:29-38]()

### Frozen Classes

Classes can be made immutable using the `frozen=True` parameter:

```python
@mlcd.py_class("my.module.FrozenClass", frozen=True)
class FrozenClass(mlcd.PyClass):
    field1: int
    field2: str
```

Sources: [tests/python/test_dataclasses_py_class.py:61-65](), [tests/python/test_dataclasses_py_class.py:73-76]()

## Advanced Features

### VTable Methods

Methods can be registered with the virtual method table for polymorphic behavior:

```python
@mlcd.py_class("my.module.ClassWithMethods")
class ClassWithMethods(mlcd.PyClass):
    field1: int
    
    @mlcd.vtable_method(is_static=False)
    def instance_method(self) -> str:
        return f"Instance: {self.field1}"
    
    @mlcd.vtable_method(is_static=True)
    @staticmethod
    def static_method(value: int) -> int:
        return value * 2
```

Sources: [python/mlc/dataclasses/utils.py:293-331](), [tests/python/test_dataclasses_py_class.py:13-20]()

### Custom Post-Initialization

Classes can define `__post_init__` methods for custom initialization:

```python
@mlcd.py_class("my.module.PostInitClass")
class PostInitClass(mlcd.PyClass):
    field1: int
    field2: str
    
    def __post_init__(self) -> None:
        self.field2 = self.field2.upper()
```

Sources: [tests/python/test_dataclasses_py_class.py:52-58](), [python/mlc/dataclasses/utils.py:94-102]()

### Prototype Generation

The dataclasses system can generate Python and C++ prototypes for existing types:

```python
# Generate Python prototype
py_proto = mlcd.prototype(SomeClass, lang="py")

# Generate C++ prototype
cpp_proto = mlcd.prototype(SomeClass, lang="c++")
```

Sources: [python/mlc/dataclasses/utils.py:426-454](), [tests/python/test_dataclasses_prototype.py:5-147]()

## Integration with Container Types

Dataclasses can include container fields like `List` and `Dict`, which get special handling:

```python
@mlcd.py_class
class ContainerFields(mlcd.PyClass):
    list_field: list[int]
    dict_field: dict[str, int]
```

When a container field is part of a frozen class, the containers themselves are also frozen (immutable).

Sources: [tests/python/test_dataclasses_py_class.py:67-76](), [tests/python/test_dataclasses_py_class.py:180-220]()

## Internal Implementation Details

### Field Property Binding

Field properties are bound to getters and setters that operate on memory offsets:

```mermaid
flowchart TD
    subgraph "Field Definition"
        TypeAnnotation["Type Annotation"]
        FieldDef["field() Definition"]
    end
    
    subgraph "Field Processing"
        InspectFields["inspect_dataclass_fields()"]
        CalculateOffsets["_add_field_properties()"]
        CreateAccessors["type_field_get_accessor()"]
    end
    
    subgraph "Property Binding"
        AttachField["attach_field()"]
        PropertyDef["property() Definition"]
        GetterFunc["Getter Function"]
        SetterFunc["Setter Function"]
    end
    
    TypeAnnotation --> InspectFields
    FieldDef --> InspectFields
    InspectFields --> CalculateOffsets
    CalculateOffsets --> CreateAccessors
    CreateAccessors --> AttachField
    AttachField --> PropertyDef
    PropertyDef --> GetterFunc
    PropertyDef --> SetterFunc
```

Sources: [python/mlc/dataclasses/py_class.py:167-180](), [python/mlc/_cython/base.py:367-390]()

### Python to C++ Type Mapping

The system maps Python type annotations to C++ types using the type system:

| Python Type | C++ Type |
|-------------|----------|
| `int` | `int64_t` |
| `float` | `double` |
| `bool` | `bool` |
| `str` | `::mlc::Str` |
| `list[T]` | `::mlc::List<T>` |
| `dict[K, V]` | `::mlc::Dict<K, V>` |
| `Optional[T]` | `::mlc::Optional<T>` |
| `Any` | `::mlc::Any` |

Sources: [python/mlc/dataclasses/utils.py:355-423](), [tests/python/test_dataclasses_prototype.py:52-147]()

Through this system, MLC Python enables seamless interoperability between Python and C++ for structured data, providing a foundation for building complex AI systems with both languages.

---

# Page: Tensor Objects

# Tensor Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [cpp/registry.h](cpp/registry.h)
- [include/mlc/core/object_path.h](include/mlc/core/object_path.h)
- [include/mlc/core/tensor.h](include/mlc/core/tensor.h)
- [python/mlc/core/device.py](python/mlc/core/device.py)
- [python/mlc/core/dtype.py](python/mlc/core/dtype.py)
- [python/mlc/core/tensor.py](python/mlc/core/tensor.py)
- [tests/python/test_core_dtype.py](tests/python/test_core_dtype.py)
- [tests/python/test_core_tensor.py](tests/python/test_core_tensor.py)

</details>



This page documents the `Tensor` class in MLC Python, which provides a cross-language representation for multi-dimensional arrays with specific data types and device locations. Tensor objects serve as a fundamental data structure for passing numerical data between Python and C++, supporting interoperability with popular frameworks like NumPy and PyTorch.

For information about data types used in tensors, see [Device and Data Types](#5.3).

## Overview and Architecture

The MLC Tensor system is designed as a bridge between Python and C++ tensor representations, with core implementation in C++ and a Python interface layer. It implements the DLPack protocol for zero-copy data exchange between frameworks.

```mermaid
classDiagram
    class TensorObj {
        <<C++>>
        +DLTensor tensor
        +void* manager_ctx
        +ToBytes()
        +FromBytes()
        +ToBase64()
        +FromBase64()
        +DLPack() DLManagedTensor*
        +__str__()
    }
    
    class MLCTensor {
        <<C++>>
        +DLTensor tensor
        +void* manager_ctx
    }
    
    class DLTensor {
        <<C++>>
        +void* data
        +DLDevice device
        +int32_t ndim
        +DLDataType dtype
        +int64_t* shape
        +int64_t* strides
        +uint64_t byte_offset
    }
    
    class Tensor {
        <<Python>>
        +data() Ptr
        +device() Device
        +dtype() DataType
        +ndim() int
        +shape() tuple
        +strides() tuple|None
        +byte_offset() int
        +base64() str
        +from_base64(str) Tensor
        +numpy() ndarray
        +torch() torch.Tensor
    }
    
    MLCTensor <|-- TensorObj
    DLTensor --* MLCTensor: contains
    TensorObj <.. Tensor: wraps
```

Sources: [include/mlc/core/tensor.h:11-135](), [python/mlc/core/tensor.py:30-82]()

## Core Implementation

The C++ implementation of tensors consists of the `TensorObj` class which extends `MLCTensor`. The main tensor data is stored in the `DLTensor` structure, which defines the memory layout, shape, and other properties.

### Memory Layout and Management

Tensors in MLC use a memory layout that follows the DLPack convention. Shape, strides, and data are managed with appropriate memory handling during creation and destruction.

```mermaid
flowchart TB
    subgraph "Tensor Memory Layout"
        Data["Data Buffer"]
        Shape["Shape Array"]
        Strides["Strides Array (optional)"]
        Meta["Metadata (device, dtype, etc.)"]
    end
    
    subgraph "Memory Management"
        Create["Creation (from NumPy, PyTorch, etc.)"]
        Access["Access (via properties)"]
        Convert["Conversion (to NumPy, PyTorch)"]
        Delete["Deletion (reference counting)"]
    end
    
    Create --> Data
    Access --> Data
    Convert --> Data
    Data --> Delete
    
    Create --> Shape
    Access --> Shape
    
    Create --> Strides
    Access --> Strides
    
    Create --> Meta
    Access --> Meta
```

Sources: [include/mlc/core/tensor.h:11-135](), [include/mlc/core/tensor.h:137-170]()

When a `TensorObj` is created, it properly manages the shape and strides arrays:

1. It copies the shape data to its own internal buffer
2. It determines if the tensor is contiguous, and if so, simplifies the strides representation
3. It handles appropriate cleanup in the destructor

The `_Init` method handles this initialization, ensuring consistent memory representation.

## Python Interface

The Python `Tensor` class wraps the C++ `TensorObj` implementation, providing a convenient interface with properties and methods that are more Pythonic.

### Key Properties and Methods

The Python Tensor class exposes the following key properties:

| Property/Method | Type | Description |
|-----------------|------|-------------|
| `data` | Ptr | Pointer to the raw data buffer |
| `device` | Device | Device where tensor data is located |
| `dtype` | DataType | Data type of the tensor elements |
| `ndim` | int | Number of dimensions |
| `shape` | tuple | Shape of each dimension |
| `strides` | tuple or None | Strides for each dimension (or None if contiguous) |
| `byte_offset` | int | Byte offset into the data pointer |
| `base64()` | str | Serialize tensor to base64 string |
| `from_base64()` | Tensor | Create tensor from base64 string |
| `numpy()` | ndarray | Convert to NumPy array |
| `torch()` | Tensor | Convert to PyTorch tensor |

Sources: [python/mlc/core/tensor.py:30-82]()

### DLPack Protocol Implementation

The tensor implements the DLPack protocol with `__dlpack__` and `__dlpack_device__` methods, enabling zero-copy data exchange with frameworks that support this protocol, such as NumPy and PyTorch.

```mermaid
sequenceDiagram
    participant PyFramework as "Python Framework (NumPy/PyTorch)"
    participant PyTensor as "MLC Tensor (Python)"
    participant CPPTensor as "TensorObj (C++)"
    participant DLPack as "DLPack Protocol"
    
    PyFramework->>PyTensor: Create from framework tensor
    PyTensor->>CPPTensor: Initialize C++ tensor
    CPPTensor->>CPPTensor: _Init() memory layout
    
    PyFramework->>PyTensor: Request DLPack (__dlpack__)
    PyTensor->>CPPTensor: Call DLPack()
    CPPTensor->>DLPack: Create DLManagedTensor
    DLPack-->>PyFramework: Return DLManagedTensor
    
    PyTensor->>PyFramework: Convert to framework tensor
    PyTensor->>CPPTensor: Get DLPack representation
    CPPTensor-->>PyFramework: Zero-copy data exchange
```

Sources: [include/mlc/core/tensor.h:49-61](), [python/mlc/core/tensor.py:70-82]()

## Serialization and Interoperability

Tensors can be serialized to bytes or base64 strings, and deserialized back. This functionality is implemented both in C++ and exposed to Python.

### Tensor Serialization Methods

MLC Tensors provide the following serialization methods:

1. Byte serialization (`ToBytes`/`FromBytes`)
2. Base64 encoding (`ToBase64`/`FromBase64`)
3. Integration with MLC's object serialization system

These methods are registered in the global function registry and can be used to save and load tensor data efficiently.

```mermaid
flowchart LR
    subgraph "C++ Core"
        TensorToBytes["TensorToBytes()"]
        TensorFromBytes["TensorFromBytes()"]
        TensorToBase64["TensorToBase64()"]
        TensorFromBase64["TensorFromBase64()"]
    end
    
    subgraph "Python Interface"
        PyToBase64["tensor.base64()"]
        PyFromBase64["Tensor.from_base64()"]
        PyJson["tensor.json() / list.json()"]
    end
    
    PyToBase64 --> TensorToBase64
    TensorToBase64 --> Binary["Binary Representation"]
    PyFromBase64 --> TensorFromBase64
    TensorFromBase64 --> Binary
    
    PyJson --> TensorToBase64
    TensorFromBase64 --> PyJson
```

Sources: [cpp/registry.h:33-36](), [include/mlc/core/tensor.h:29-47](), [python/mlc/core/tensor.py:63-68]()

## Using Tensor Objects

### Creating Tensors

Tensors can be created in several ways:

1. From NumPy arrays
2. From PyTorch tensors
3. From DLPack-compatible data structures
4. From serialized (base64) representations

### Converting Between Frameworks

The Tensor class provides seamless conversion to and from common ML frameworks:

```python
# Convert to NumPy
numpy_array = tensor.numpy()

# Convert to PyTorch
torch_tensor = tensor.torch()

# Create from NumPy
tensor = mlc.Tensor(numpy_array)

# Create from PyTorch 
tensor = mlc.Tensor(torch_tensor)
```

### Device Handling

Tensors track their device location (CPU, CUDA, etc.) and manage device-specific memory correctly. The device information is stored in the `DLDevice` structure.

```mermaid
flowchart TD
    subgraph "Device System"
        CPU["CPU Device"]
        CUDA["CUDA Device"]
        Other["Other Devices (MPS, Vulkan, etc.)"]
    end
    
    subgraph "Tensor Creation"
        NPCreate["From NumPy"]
        TorchCreate["From PyTorch"]
        DLPackCreate["From DLPack"]
    end
    
    NPCreate --> CPU
    TorchCreate --> CPU
    TorchCreate --> CUDA
    TorchCreate --> Other
    DLPackCreate --> CPU
    DLPackCreate --> CUDA
    DLPackCreate --> Other
    
    CPU --> TensorObj
    CUDA --> TensorObj
    Other --> TensorObj
    
    TensorObj --> DLPackT["DLPack Tensor"]
    DLPackT --> NPT["NumPy Array"]
    DLPackT --> TorchT["PyTorch Tensor"]
```

Sources: [cpp/registry.h:355-396](), [python/mlc/core/device.py:1-51]()

## Internal Details

### Shape and Strides Management

The tensor implementation handles shape and strides efficiently:

1. For contiguous tensors, strides are omitted (set to NULL)
2. For non-contiguous tensors, strides are explicitly stored
3. The implementation detects contiguity using the `IsContiguous` method

Sources: [include/mlc/core/tensor.h:96-134]()

### Reference Counting

Tensors use reference counting for memory management:

1. When creating a DLPack tensor, the reference count is incremented
2. When a DLPack tensor's deleter is called, the reference count is decremented
3. The deleter function handles appropriate cleanup when the count reaches zero

Sources: [include/mlc/core/tensor.h:137-170]()

### Tensor Size Calculation

The `core::ShapeToNumel` utility function calculates the total number of elements in a tensor from its shape:

Sources: [include/mlc/core/tensor.h:193-197]()

## Integration with Object System

Tensor objects are integrated with MLC's core object system, allowing them to be used in container types like `List` and serialized with other objects.

The tensor extends the `Object` class and implements the necessary interfaces for structural operations and serialization.

```mermaid
classDiagram
    class Object {
        <<C++>>
        +GetTypeKey()
        +__str__()
    }
    
    class MLCTensor {
        <<C++>>
        +DLTensor tensor
        +void* manager_ctx
    }
    
    class TensorObj {
        <<C++>>
        +ToBytes()
        +FromBytes()
        +ToBase64()
        +FromBase64()
        +DLPack()
    }
    
    class ObjectRef {
        <<C++>>
        +get()
        +defined()
        +same_as()
    }
    
    class Tensor {
        <<C++>>
        +data()
        +device()
        +dtype()
        +ndim()
        +shape()
        +strides()
    }
    
    Object <|-- MLCTensor
    MLCTensor <|-- TensorObj
    ObjectRef <|-- Tensor
    Tensor --> TensorObj: references
```

Sources: [include/mlc/core/tensor.h:172-191](), [include/mlc/core/object_path.h:1-177]()

This integration allows tensors to be used in more complex data structures and serialized/deserialized together with other objects.

---

# Page: Device and Data Types

# Device and Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [cpp/registry.h](cpp/registry.h)
- [python/mlc/core/device.py](python/mlc/core/device.py)
- [python/mlc/core/dtype.py](python/mlc/core/dtype.py)
- [python/mlc/core/tensor.py](python/mlc/core/tensor.py)
- [tests/python/test_core_dtype.py](tests/python/test_core_dtype.py)

</details>



## Purpose and Scope

This document describes the device abstraction and data type system in MLC Python. These are core components that define where computation happens (devices) and what format the data is stored in (data types). These abstractions provide a foundation for tensor operations and are essential for working with hardware accelerators and different numerical representations.

For information about tensor representation and operations, see [Tensor Objects](#5.2).

## Device Abstraction

MLC Python provides a hardware-agnostic way to specify which device (CPU, GPU, etc.) should be used for computation through the `Device` class.

### Device Class

The `Device` class encapsulates the concept of a hardware device used for computation:

```mermaid
classDiagram
    class Device {
        +_device_pair: tuple[int, int]
        +device_type: DeviceType|int
        +device_id: int
        +__init__(device: str|Device|torch.device)
        +__eq__(other)
        +__hash__()
        +torch() -> torch.device
        +register(name: str) -> int
    }
    
    Device --> DeviceType : "uses"
```

A device is represented by a tuple of two integers:
- **device_type**: A code representing the kind of hardware (CPU, CUDA, etc.)
- **device_id**: An integer identifying a specific device instance (e.g., GPU number)

Sources: [python/mlc/core/device.py:1-51]()

### Supported Device Types

MLC supports various device types, each identified by both a string name and a numeric code:

| Device Type | Code  | Description                  |
|-------------|-------|------------------------------|
| meta        | 0     | Meta device (for compilation)|
| cpu         | 1     | CPU                          |
| cuda        | 2     | NVIDIA CUDA GPU              |
| cuda_host   | 3     | CUDA pinned host memory      |
| opencl      | 4     | OpenCL device                |
| vulkan      | 5     | Vulkan device                |
| mps (metal) | 6     | Metal/Apple GPU              |
| rocm        | 8     | AMD ROCm device              |
| webgpu      | 13    | WebGPU device                |

Additional device types include vpi, ext_dev, cuda_managed, oneapi, hexagon, and maia.

Sources: [cpp/registry.h:355-370](), [cpp/registry.h:373-396]()

### Device Creation and Usage

Devices can be created in multiple ways:

```python
# From string
device = Device("cuda:0")  # CUDA device 0
device = Device("cpu")     # CPU device

# From torch.device
import torch
device = Device(torch.device("cuda:1"))

# Getting device properties
device_type = device.device_type  # Returns DeviceType enum or int
device_id = device.device_id      # Returns the device ID number
```

### Device Registration

Custom device types can be registered with:

```python
# Register a new device type
device_code = Device.register("my_custom_device")
```

This allows extending the system to support new hardware accelerators beyond those built in.

Sources: [python/mlc/core/device.py:46-51]()

## Data Type System

MLC Python provides a comprehensive system for dealing with different data types through the `DataType` class.

### DataType Class

The `DataType` class encapsulates the concept of a numeric data type:

```mermaid
classDiagram
    class DataType {
        +_dtype_triple: tuple[int, int, int]
        +code: DataTypeCode|int
        +bits: int
        +lanes: int
        +__init__(dtype: str|np.dtype|torch.dtype|DataType)
        +from_triple(code, bits, lanes) -> DataType
        +__eq__(other)
        +__hash__()
        +torch() -> torch.dtype
        +numpy() -> np.dtype
        +register(name: str, bits: int) -> int
    }
    
    DataType --> DataTypeCode : "uses"
```

A data type is represented by a triple of integers:
- **code**: A numeric code representing the type category (int, float, etc.)
- **bits**: The number of bits used to store each value
- **lanes**: The number of values packed together (vectorization)

Sources: [python/mlc/core/dtype.py:1-79]()

### Supported Data Types

MLC supports a wide range of data types:

```mermaid
graph TD
    subgraph "Data Types"
        Integer["Integer Types"]
        Float["Floating Point Types"]
        Special["Special Types"]
        
        Integer --> SignedInt["Signed Integers:<br>int2, int4, int8,<br>int16, int32, int64"]
        Integer --> UnsignedInt["Unsigned Integers:<br>uint2, uint4, uint8,<br>uint16, uint32, uint64"]
        
        Float --> StandardFloat["Standard:<br>float16, float32, float64"]
        Float --> BFloat["Brain Float:<br>bfloat16"]
        Float --> Float8["8-bit Float:<br>float8_e4m3, float8_e5m2,<br>float8_e4m3fn, etc."]
        Float --> MicroFloat["Sub-byte Float:<br>float4_e2m1fn,<br>float6_e2m3fn, etc."]
        
        Special --> Other["Other:<br>complex, bool, void"]
    end
```

The naming convention follows the pattern:
- `[type][bits]` (e.g., `int32`, `float16`)
- For float8 variants, `float8_[format]` where format defines exponent/mantissa bits

Sources: [cpp/registry.h:277-310](), [cpp/registry.h:311-354]()

### Data Type Creation and Usage

Data types can be created in various ways:

```python
# From string
dtype = DataType("int32")
dtype = DataType("float16")
dtype = DataType("float8_e4m3fn")

# With vector lanes
dtype = DataType("int32x4")  # 4-lane int32 vector

# From NumPy or PyTorch
dtype = DataType(numpy.float32)
dtype = DataType(torch.float16)

# Access components
code = dtype.code  # Returns DataTypeCode enum or int
bits = dtype.bits  # Returns number of bits
lanes = dtype.lanes  # Returns vector width
```

### Data Type Conversion

Data types can be converted to other frameworks:

```python
# Convert to NumPy dtype
numpy_dtype = dtype.numpy()

# Convert to PyTorch dtype
torch_dtype = dtype.torch()
```

### Data Type Registration

Custom data types can be registered:

```python
# Register a new data type
dtype_code = DataType.register("my_custom_float", bits=10)
```

Sources: [python/mlc/core/dtype.py:74-79](), [tests/python/test_core_dtype.py:115-119]()

## Device and Data Type Interaction with Tensors

Devices and data types are fundamental properties of tensors in MLC Python.

```mermaid
classDiagram
    class Tensor {
        +data: Ptr
        +device: Device
        +dtype: DataType
        +ndim: int
        +shape: tuple[int, ...]
        +strides: tuple[int, ...]
        +byte_offset: int
        +base64() -> str
        +from_base64(str) -> Tensor
        +numpy() -> np.ndarray
        +torch() -> torch.Tensor
    }
    
    Tensor --> Device : "has"
    Tensor --> DataType : "has"
```

Each tensor has:
- A **device** property indicating where its data resides
- A **dtype** property indicating the format of its elements

### Accessing Tensor Properties

```python
tensor = Tensor(some_data)

# Get device and data type
device = tensor.device  # Returns Device object
dtype = tensor.dtype    # Returns DataType object

# Use in conversions
numpy_array = tensor.numpy()  # Converts to NumPy array
torch_tensor = tensor.torch() # Converts to PyTorch tensor
```

Sources: [python/mlc/core/tensor.py:30-86]()

## Implementation Details

The device and data type systems are implemented with C++ backends that are exposed to Python through a Cython bridge.

```mermaid
flowchart TD
    subgraph "Python Interface"
        PyDevice["Device Class"]
        PyDataType["DataType Class"]
    end
    
    subgraph "C++ Implementation"
        DeviceRegistry["Device Type Registry<br>device_type_code_to_str<br>device_type_str_to_code"]
        DataTypeRegistry["Data Type Registry<br>dtype_presets<br>dtype_code_to_str"]
        DLDevice["DLDevice Struct"]
        DLDataType["DLDataType Struct"]
    end
    
    PyDevice -->|"calls"| DeviceRegistry
    PyDataType -->|"calls"| DataTypeRegistry
    DeviceRegistry -->|"manages"| DLDevice
    DataTypeRegistry -->|"manages"| DLDataType
```

The key implementation components include:
- **TypeTable**: Central registry for both device types and data types
- **device_type_str_to_code** and **device_type_code_to_str**: Bidirectional mappings for device types
- **dtype_presets** and **dtype_code_to_str**: Bidirectional mappings for data types

Sources: [cpp/registry.h:277-354](), [cpp/registry.h:355-396](), [cpp/registry.h:535-611]()

## Extending the System

Both the device and data type systems are designed to be extensible:

1. **Register a new device type**:
   ```python
   # Register a new device type
   my_device_code = Device.register("my_custom_accelerator")
   ```

2. **Register a new data type**:
   ```python
   # Register a new data type with 12 bits
   my_dtype_code = DataType.register("float12_custom", bits=12)
   ```

After registration, these custom types can be used just like built-in types.

Sources: [python/mlc/core/device.py:46-51](), [python/mlc/core/dtype.py:74-79]()

---

# Page: Code Generation and IR

# Code Generation and IR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/dep_graph.h](cpp/dep_graph.h)
- [include/mlc/printer/ast.h](include/mlc/printer/ast.h)
- [include/mlc/printer/ir_printer.h](include/mlc/printer/ir_printer.h)
- [python/mlc/__init__.py](python/mlc/__init__.py)
- [python/mlc/core/__init__.py](python/mlc/core/__init__.py)
- [python/mlc/core/dep_graph.py](python/mlc/core/dep_graph.py)
- [python/mlc/printer/ast.py](python/mlc/printer/ast.py)
- [python/mlc/printer/ir_printer.py](python/mlc/printer/ir_printer.py)
- [tests/python/test_core_dep_graph.py](tests/python/test_core_dep_graph.py)
- [tests/python/test_printer_ir_printer.py](tests/python/test_printer_ir_printer.py)

</details>



This document provides an overview of the code generation and intermediate representation (IR) system in MLC Python. This system enables representation, manipulation, and generation of code through structured abstractions, facilitating the conversion between MLC's internal data representations and human-readable Python code.

For more detailed information about specific components of this system, see:
- [IR Printer](#6.1) - Details about the IR printer implementation
- [AST Representation](#6.2) - Explanation of the Abstract Syntax Tree system
- [Dependency Graph](#6.3) - Documentation of computational graphs

## System Architecture

The Code Generation and IR system consists of three primary components that work together to represent code and its execution flow:

```mermaid
graph TD
    subgraph "AST Representation"
        NodeObj["Node (NodeObj)"]
        ExprObj["Expr (ExprObj)"]
        StmtObj["Stmt (StmtObj)"]
        LiteralObj["Literal (LiteralObj)"]
        IdObj["Id (IdObj)"]
        CallObj["Call (CallObj)"]
    end
    
    subgraph "IR Printer"
        IRPrinterObj["IRPrinter (IRPrinterObj)"]
        VarInfoObj["VarInfo (VarInfoObj)"]
        DefaultFrameObj["DefaultFrame (DefaultFrameObj)"]
        ToPythonFunc["to_python() function"]
    end
    
    subgraph "Dependency Graph"
        DepGraphObj["DepGraph (DepGraphObj)"]
        DepNodeObj["DepNode (DepNodeObj)"]
        GraphOps["Node Operations\n(insert, erase, replace)"]
    end
    
    IRPrinterObj -->|"generates"| NodeObj
    IRPrinterObj -->|"tracks variables"| VarInfoObj
    IRPrinterObj -->|"uses frames"| DefaultFrameObj
    ToPythonFunc -->|"uses"| IRPrinterObj
    
    NodeObj -->|"base for"| ExprObj
    NodeObj -->|"base for"| StmtObj
    ExprObj -->|"base for"| LiteralObj
    ExprObj -->|"base for"| IdObj
    ExprObj -->|"base for"| CallObj
    
    DepGraphObj -->|"contains"| DepNodeObj
    DepGraphObj -->|"provides"| GraphOps
    
    DepGraphObj -.->|"can generate code via"| IRPrinterObj
```

Sources: [include/mlc/printer/ast.h:20-67](include/mlc/printer/ast.h:20-67), [include/mlc/printer/ir_printer.h:42-201](include/mlc/printer/ir_printer.h:42-201), [python/mlc/core/dep_graph.py:13-40](python/mlc/core/dep_graph.py:13-40)

## AST Representation

The Abstract Syntax Tree (AST) system provides a structured representation of Python code elements. The AST is built from a hierarchy of node classes:

```mermaid
classDiagram
    class NodeObj {
        +source_paths: List~ObjectPath~
        +ToPython(cfg: PrinterConfig): String
    }
    
    class ExprObj {
        +Attr(name: String): Expr
        +Index(idx: List~Expr~): Expr
        +Call(args: List~Expr~): Expr
    }
    
    class StmtObj {
        +comment: Optional~String~
    }
    
    class LiteralObj {
        +value: Any
    }
    
    class IdObj {
        +name: String
    }
    
    class CallObj {
        +callee: Expr
        +args: List~Expr~
        +kwargs_keys: List~String~
        +kwargs_values: List~Expr~
    }
    
    class AssignObj {
        +lhs: Expr
        +rhs: Optional~Expr~
        +annotation: Optional~Expr~
    }
    
    NodeObj <|-- ExprObj
    NodeObj <|-- StmtObj
    ExprObj <|-- LiteralObj
    ExprObj <|-- IdObj
    ExprObj <|-- CallObj
    StmtObj <|-- AssignObj
```

Sources: [include/mlc/printer/ast.h:50-779](include/mlc/printer/ast.h:50-779), [python/mlc/printer/ast.py:20-375](python/mlc/printer/ast.py:20-375)

### Key AST Node Types

| Category | Class | Description |
|----------|-------|-------------|
| Base | `Node` | Base class for all AST nodes with path tracking |
| Expressions | `Expr` | Base expression class with operator overloads |
| | `Literal` | Constants (int, string, boolean, None) |
| | `Id` | Variable/identifier references |
| | `Call` | Function/method calls |
| | `Operation` | Arithmetic and logical operations |
| Statements | `Stmt` | Base statement class |
| | `Assign` | Assignment statements |
| | `If` | Conditional statements |
| | `For` | Looping constructs |
| | `Return` | Function return statements |
| Containers | `StmtBlock` | Block of statements |
| | `List` | List expressions |
| | `Dict` | Dictionary expressions |

Sources: [include/mlc/printer/ast.h:168-489](include/mlc/printer/ast.h:168-489), [python/mlc/printer/ast.py:156-248](python/mlc/printer/ast.py:156-248)

## IR Printer

The IR Printer system converts MLC objects to Python code by generating and manipulating AST nodes. It manages variable naming, scoping, and code generation through a frame-based system.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant ToPython as "to_python()"
    participant IRPrinter as "IRPrinterObj"
    participant Frame as "DefaultFrame"
    participant AST as "AST Nodes"
    
    Client->>ToPython: Call to_python(obj, cfg)
    ToPython->>IRPrinter: Create printer
    ToPython->>Frame: Create DefaultFrame
    ToPython->>IRPrinter: printer.frame_push(frame)
    ToPython->>IRPrinter: Lib.IRPrint(obj, printer, path)
    
    loop Object Processing
        IRPrinter->>AST: Create AST nodes
        IRPrinter->>IRPrinter: Track variables with var_def()
        IRPrinter->>IRPrinter: Generate unique variable names
    end
    
    ToPython->>IRPrinter: printer.frame_pop()
    ToPython->>AST: ret.ToPython(cfg)
    AST->>ToPython: Return Python code string
    ToPython->>Client: Return formatted code
```

Sources: [include/mlc/printer/ir_printer.h:180-225](include/mlc/printer/ir_printer.h:180-225), [python/mlc/printer/ir_printer.py:62-132](python/mlc/printer/ir_printer.py:62-132)

### Key IR Printer Components

| Component | Purpose |
|-----------|---------|
| `IRPrinter` | Main class that converts objects to AST |
| `VarInfo` | Stores variable information and creator functions |
| `DefaultFrame` | Maintains a scope for variable definitions |
| `to_python()` | Helper function that uses IRPrinter to generate code |
| Variable tracking | Mechanisms to ensure unique, consistent variable names |

Sources: [include/mlc/printer/ir_printer.h:10-178](include/mlc/printer/ir_printer.h:10-178), [python/mlc/printer/ir_printer.py:42-115](python/mlc/printer/ir_printer.py:42-115)

### Variable Management Process

The IRPrinter tracks variables through:

1. **Variable Definition**: When variables are encountered, they are registered with:
   - A unique name (derived from name hints)
   - A creator function to generate the variable's code

2. **Name Management**: The system ensures variables have unique names by:
   - Tracking already defined names
   - Adding suffixes to create unique identifiers
   - Optionally including memory addresses for disambiguation

3. **Scoping**: Variables are tracked within frames to ensure proper scoping:
   - Each frame maintains its own set of variables
   - Variables are removed when their frame is popped

Sources: [include/mlc/printer/ir_printer.h:54-126](include/mlc/printer/ir_printer.h:54-126), [tests/python/test_printer_ir_printer.py:82-107](tests/python/test_printer_ir_printer.py:82-107)

## Dependency Graph

The Dependency Graph system represents computational flows as interconnected nodes with input and output variables. This enables analysis and manipulation of computation sequences.

```mermaid
graph TD
    subgraph "DepGraph Structure"
        HeadNode["Head Node (inputs)"]
        Node1["DepNode 1"]
        Node2["DepNode 2"]
        Node3["DepNode 3"]
        
        VarA["Variable A"]
        VarB["Variable B"]
        VarC["Variable C"]
        VarD["Variable D"]
    end
    
    HeadNode -->|"produces"| VarA
    VarA -->|"consumed by"| Node1
    Node1 -->|"produces"| VarB
    VarB -->|"consumed by"| Node2
    Node2 -->|"produces"| VarC
    VarC -->|"consumed by"| Node3
    Node3 -->|"produces"| VarD
    
    HeadNode -->|"next"| Node1
    Node1 -->|"next"| Node2
    Node2 -->|"next"| Node3
    
    Node1 -->|"prev"| HeadNode
    Node2 -->|"prev"| Node1
    Node3 -->|"prev"| Node2
```

Sources: [python/mlc/core/dep_graph.py:13-92](python/mlc/core/dep_graph.py:13-92), [cpp/dep_graph.h:15-425](cpp/dep_graph.h:15-425)

### Key Dependency Graph Components

| Component | Purpose |
|-----------|---------|
| `DepGraph` | Main class representing the computational graph |
| `DepNode` | Nodes in the graph with input/output variables |
| `from_stmts()` | Static method to create a graph from statements |
| `create_node()` | Creates a new node (not yet linked to graph) |
| `insert_before()` | Inserts a node before another node |
| `insert_after()` | Inserts a node after another node |
| `erase_node()` | Removes a node from the graph |
| `replace()` | Replaces a node with another node |

Sources: [python/mlc/core/dep_graph.py:30-92](python/mlc/core/dep_graph.py:30-92), [cpp/dep_graph.h:116-294](cpp/dep_graph.h:116-294)

### Graph Operations

The DepGraph provides sophisticated operations to manipulate computational flows:

1. **Node Creation**: Create new computation nodes that consume and produce variables
2. **Node Insertion**: Insert nodes at specific points in the computation sequence
3. **Node Removal**: Remove nodes that are no longer needed (only if their outputs aren't consumed)
4. **Node Replacement**: Replace nodes with modified alternatives while maintaining dependencies

The system maintains consistency by tracking:
- Variable producers (which node creates each variable)
- Variable consumers (which nodes use each variable)
- Node ordering through a doubly-linked list structure

Sources: [cpp/dep_graph.h:116-213](cpp/dep_graph.h:116-213), [tests/python/test_core_dep_graph.py:85-107](tests/python/test_core_dep_graph.py:85-107)

## Integration with the Overall System

The Code Generation and IR system serves several key roles in the MLC Python architecture:

```mermaid
graph TD
    subgraph "Python Interface Layer"
        DataClasses["Dataclasses System"]
        TensorAPI["Tensor API"]
    end
    
    subgraph "Code Generation and IR"
        AST["AST Representation"]
        IRPrinter["IR Printer"]
        DepGraph["Dependency Graph"]
    end
    
    subgraph "Core Layer"
        TypeSystem["Dynamic Type System"]
        Objects["Object System"]
    end
    
    DataClasses -->|"generates code via"| IRPrinter
    TensorAPI -->|"represents computations with"| DepGraph
    DepGraph -->|"produces code via"| IRPrinter
    IRPrinter -->|"generates AST with"| AST
    AST -->|"leverages"| Objects
    DepGraph -->|"leverages"| Objects
```

Sources: [python/mlc/__init__.py:1-26](python/mlc/__init__.py:1-26), [python/mlc/core/__init__.py:1-12](python/mlc/core/__init__.py:1-12)

## Usage Examples

### Code Generation Example

```python
from mlc.printer import to_python
from mlc.printer.ast import Id, Literal, Call

# Create AST nodes
x = Id("x")
y = Id("y")
add_call = Call(Id("add"), [x, y])

# Generate Python code
code = to_python(add_call)  # Outputs: "add(x, y)"
```

### Dependency Graph Example

```python
from mlc import DepGraph
from mlc.testing.toy_ir import Var, Assign, Add

# Create variables
a = Var("a")
b = Var("b")
c = Var("c")

# Create statements
stmt1 = Assign(lhs=b, rhs=a)
stmt2 = Assign(lhs=c, rhs=Add(b, a))

# Create dependency graph
graph = DepGraph.from_stmts(
    input_vars=[a],
    stmts=[stmt1, stmt2],
    stmt_to_inputs=lambda s: s.args,
    stmt_to_outputs=lambda s: s.outs
)

# Add a new computation
d = Var("d")
new_stmt = Assign(lhs=d, rhs=c)
new_node = graph.create_node(new_stmt)
graph.insert_after(graph.get_node_from_stmt(stmt2), new_node)
```

Sources: [tests/python/test_printer_ir_printer.py:32-51](tests/python/test_printer_ir_printer.py:32-51), [tests/python/test_core_dep_graph.py:34-45](tests/python/test_core_dep_graph.py:34-45)

---

# Page: IR Printer

# IR Printer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mlc/printer/ast.h](include/mlc/printer/ast.h)
- [include/mlc/printer/ir_printer.h](include/mlc/printer/ir_printer.h)
- [python/mlc/printer/ast.py](python/mlc/printer/ast.py)
- [python/mlc/printer/ir_printer.py](python/mlc/printer/ir_printer.py)
- [tests/python/test_printer_ir_printer.py](tests/python/test_printer_ir_printer.py)

</details>



The IR Printer is a component within MLC Python that generates readable Python code representations from intermediate representation (IR) objects. It serves as a key tool for debugging, visualizing, and understanding complex IR structures by converting them into familiar Python syntax. For information about the underlying AST representation used by the IR Printer, see [AST Representation](#6.2).

## Overview

The IR Printer translates various IR objects into human-readable Python code, supporting both simple expressions and complex nested structures. It manages variable naming, ensures proper scoping, and provides configurable output formatting.

```mermaid
graph TD
    subgraph "MLC Python System"
        IR["Intermediate Representation"]
        AST["Abstract Syntax Tree"]
        IRPrinter["IR Printer"]
        ToPython["to_python()"]
    end
    
    User["User Code"] -->|"Passes IR objects"| ToPython
    ToPython -->|"Uses"| IRPrinter
    IRPrinter -->|"Traverses"| IR
    IRPrinter -->|"Builds"| AST
    AST -->|"Renders to"| PythonCode["Python Source Code"]
    PythonCode -->|"Returns to"| User
```

Sources: [include/mlc/printer/ir_printer.h:42-178](), [python/mlc/printer/ir_printer.py:62-115]()

## Core Components

### IRPrinter Class

The `IRPrinter` class is the central component responsible for traversing IR objects and generating their Python code representation. It maintains:

- Variable tracking across different scopes
- Frame management for proper variable scoping
- Name uniqueness for variable definitions

```mermaid
classDiagram
    class IRPrinter {
        +cfg: PrinterConfig
        +obj2info: Dict~Any, VarInfo~
        +defined_names: Dict~Str, int64_t~
        +frames: UList
        +frame_vars: UDict
        +__call__(Any, ObjectPath): Node
        +var_def(Str, Object, Optional): Id
        +var_def_no_name(Func, Object, Optional)
        +var_get(Object): Optional~Expr~
        +var_is_defined(Object): bool
        +frame_push(Frame)
        +frame_pop()
    }
    
    class VarInfo {
        +name: Optional~Str~
        +creator: Func
    }
    
    class DefaultFrame {
        +stmts: List~Stmt~
    }
    
    class Node {
        +source_paths: List~ObjectPath~
        +to_python(PrinterConfig): Str
    }
    
    class Expr {
        +source_paths: List~ObjectPath~
    }
    
    class Stmt {
        +source_paths: List~ObjectPath~
        +comment: Optional~Str~
    }
    
    IRPrinter *-- PrinterConfig : uses
    IRPrinter *-- "many" VarInfo : tracks
    IRPrinter o-- "many" DefaultFrame : manages
    DefaultFrame *-- "many" Stmt : contains
    Node <|-- Expr : extends
    Node <|-- Stmt : extends
```

Sources: [include/mlc/printer/ir_printer.h:42-178](), [include/mlc/printer/ast.h:49-72]()

### AST Hierarchy

The printer builds an abstract syntax tree (AST) that represents Python code constructs:

| AST Class | Purpose | Key Fields |
|-----------|---------|------------|
| `Node` | Base class for all AST nodes | `source_paths` |
| `Expr` | Base class for expressions | Methods for operators, attribute access, etc. |
| `Stmt` | Base class for statements | `comment` |
| `Literal` | Represents constants (int, str, bool, etc.) | `value` |
| `Id` | Represents identifiers/names | `name` |
| `Call` | Represents function calls | `callee`, `args`, `kwargs_keys`, `kwargs_values` |
| `Attr` | Represents attribute access | `obj`, `name` |
| `StmtBlock` | Groups multiple statements | `stmts` |

Sources: [include/mlc/printer/ast.h:73-120](), [python/mlc/printer/ast.py:20-48]()

### Frames and Variable Management

The IR Printer uses frames to manage variable scoping:

- Each frame represents a scope (like function bodies)
- Variables are tracked within their respective frames
- The `DefaultFrame` is used when no explicit frame is provided

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant ToPython as "to_python()"
    participant Printer as "IRPrinter"
    participant Frame as "DefaultFrame"
    participant Lib as "mlc::Lib::IRPrint"
    
    Client->>ToPython: Call with IR object
    ToPython->>Printer: Create IRPrinter
    ToPython->>Frame: Create DefaultFrame
    ToPython->>Printer: frame_push(frame)
    ToPython->>Lib: IRPrint(obj, printer, path)
    Lib->>Printer: var_def() for variables
    Note over Printer: Tracks variables with unique names
    Lib-->>ToPython: Return Node
    ToPython->>Printer: frame_pop()
    ToPython->>+Node: to_python(cfg)
    Node-->>-ToPython: Return formatted Python code
    ToPython-->>Client: Return Python string
```

Sources: [include/mlc/printer/ir_printer.h:10-24](), [include/mlc/printer/ir_printer.h:162-175]()

## Variable Name Management

The IR Printer ensures that variable names remain unique within each frame:

1. When defining a variable with `var_def()`, the printer checks if the name already exists
2. If the name exists, it either:
   - Appends a numeric suffix (e.g., `a_1`, `a_2`) if `print_addr_on_dup_var` is `False`
   - Appends a hexadecimal memory address if `print_addr_on_dup_var` is `True`
3. The unique name is registered in `defined_names` to prevent future collisions

Variable names containing special characters are also automatically normalized by replacing non-alphanumeric characters with underscores.

Sources: [include/mlc/printer/ir_printer.h:54-95]()

## Configuration Options

The `PrinterConfig` class allows customization of the generated Python code:

```python
config = mlcp.PrinterConfig(
    def_free_var=True,           # Whether to automatically define free variables
    indent_spaces=2,             # Number of spaces for indentation
    print_line_numbers=0,        # Whether to include line numbers (0=no, 1=yes)
    num_context_lines=-1,        # Number of context lines around the code (-1=all)
    print_addr_on_dup_var=False, # Whether to use memory addresses for duplicate vars
    path_to_underline=[]         # List of object paths to underline
)
```

Sources: [include/mlc/printer/ast.h:12-44](), [python/mlc/printer/ast.py:10-17]()

## Usage Examples

### Basic Usage

```python
import mlc.printer as mlcp
from mlc.testing.toy_ir import Var, Add, Assign

# Print a simple variable
a = Var(name="a")
print(mlcp.to_python(a))  # Outputs: a

# Print an expression
b = Var(name="b")
c = Add(lhs=a, rhs=b)
print(mlcp.to_python(c))  # Outputs: a + b

# Print an assignment
d = Assign(lhs=a, rhs=b)
print(mlcp.to_python(d))  # Outputs: a = b
```

### Handling Primitive Types

The IR Printer can handle primitive types directly:

```python
printer = mlcp.IRPrinter()
path = mlcp.ObjectPath.root()

printer(42, path).to_python()     # "42"
printer("hello", path).to_python() # "\"hello\""
printer(True, path).to_python()    # "True"
printer(None, path).to_python()    # "None"
```

### Complex Structures

The IR Printer handles complex nested structures like functions:

```python
from mlc.testing.toy_ir import Func

a = Var(name="a")
b = Var(name="b")
c = Var(name="c")
d = Var(name="d")
e = Var(name="e")
stmts = [
    Assign(lhs=d, rhs=Add(a, b)),
    Assign(lhs=e, rhs=Add(d, c)),
]
f = Func(name="f", args=[a, b, c], stmts=stmts, ret=e)
print(mlcp.to_python(f))
# Outputs:
# def f(a, b, c):
#   d = a + b
#   e = d + c
#   return e
```

### Variable Name Handling

The IR Printer ensures variable names are unique:

```python
# Two variables with the same name
a = Var(name="a")
b = Var(name="a")  # Same name as 'a'
stmts = [
    Assign(lhs=b, rhs=Add(a, a)),
]
f = Func(name="f", args=[a], stmts=stmts, ret=b)
print(mlcp.to_python(f))
# Outputs:
# def f(a):
#   a_1 = a + a
#   return a_1

# With memory addresses in variable names
config = mlcp.PrinterConfig(print_addr_on_dup_var=True)
print(mlcp.to_python(f, config))
# Outputs something like:
# def f(a):
#   a_0x7f8b4c1b0a90 = a + a
#   return a_0x7f8b4c1b0a90
```

Sources: [tests/python/test_printer_ir_printer.py:7-107]()

## Integration with the MLC System

The IR Printer is a bridge between IR objects and human-readable Python code. It fits into the MLC Python system as a key debugging and visualization tool, working directly with the AST and IR components.

```mermaid
graph TD
    subgraph "Code Generation & IR System"
        AST["AST Representation"]
        IRPrinter["IR Printer"]
        DepGraph["Dependency Graph"]
    end
    
    subgraph "MLC Core"
        TensorIR["Tensor IR"]
        NNCBuilder["Neural Network Compiler Builder"]
        FXImporter["FX Graph Importer"]
    end
    
    User["User Code"]
    PythonCode["Generated Python Code"]
    
    User -->|"Constructs IR"| TensorIR
    User -->|"Imports models"| FXImporter
    User -->|"Builds NN"| NNCBuilder
    
    TensorIR --> DepGraph
    FXImporter --> DepGraph
    NNCBuilder --> DepGraph
    
    DepGraph -->|"Visualization"| IRPrinter
    TensorIR -->|"Debugging"| IRPrinter
    
    IRPrinter -->|"Generates"| PythonCode
    PythonCode -->|"Views"| User
    
    AST <-->|"Uses"| IRPrinter
```

Sources: [include/mlc/printer/ir_printer.h:1-230](), [include/mlc/printer/ast.h:1-921]()

## Summary

The IR Printer is a powerful tool for generating human-readable Python code from IR objects. It provides:

1. Accurate Python syntax representation of complex IR structures
2. Variable management across different scopes
3. Configurable output formatting
4. Support for primitive types and complex nested structures

By converting IR to readable Python code, the IR Printer enables easier debugging, visualization, and understanding of the intermediate representations used throughout the MLC Python system.

---

# Page: AST Representation

# AST Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/printer.cc](cpp/printer.cc)
- [include/mlc/printer/ast.h](include/mlc/printer/ast.h)
- [include/mlc/printer/ir_printer.h](include/mlc/printer/ir_printer.h)
- [python/mlc/printer/ast.py](python/mlc/printer/ast.py)
- [python/mlc/printer/ir_printer.py](python/mlc/printer/ir_printer.py)
- [tests/python/test_printer_ast.py](tests/python/test_printer_ast.py)
- [tests/python/test_printer_ir_printer.py](tests/python/test_printer_ir_printer.py)

</details>



This document describes the Abstract Syntax Tree (AST) representation in MLC Python, which enables code generation and manipulation of Python-like syntax. The AST system is used to represent, transform, and generate code for various parts of the compiler infrastructure. For information about printing the generated code, see [IR Printer](#6.1).

## Overview of the AST System

The AST representation in MLC Python provides a structured way to build and manipulate Python-like code. It consists of a hierarchy of node types that represent expressions, statements, and code blocks which can be transformed into Python code. The AST system is used extensively throughout the codebase to generate code representations of various IR (Intermediate Representation) constructs.

```mermaid
graph TD
    subgraph "AST Node Hierarchy"
        Node["NodeObj (Base)"] --> Expr["ExprObj"]
        Node --> Stmt["StmtObj"]
        
        Expr --> Literal["LiteralObj"]
        Expr --> Id["IdObj"]
        Expr --> Attr["AttrObj"]
        Expr --> Index["IndexObj"]
        Expr --> Call["CallObj"]
        Expr --> Operation["OperationObj"]
        Expr --> Lambda["LambdaObj"]
        Expr --> Collections["Collection Nodes\n(Tuple, List, Dict, Slice)"]
        
        Stmt --> StmtBlock["StmtBlockObj"]
        Stmt --> Assign["AssignObj"]
        Stmt --> ControlFlow["Control Flow\n(If, While, For, With)"]
        Stmt --> Function["FunctionObj"]
        Stmt --> Class["ClassObj"]
        Stmt --> Others["Other Stmts\n(ExprStmt, Assert, Return, etc.)"]
    end
```

Sources: [include/mlc/printer/ast.h:50-781](), [python/mlc/printer/ast.py:20-375]()

## Core AST Components

The AST system is built around a core set of classes that represent different code constructs. Each node in the AST is derived from the `Node` base class, which provides common functionality.

### Node Base Class

All AST nodes derive from the `Node` class, which provides common functionality including:

- Source path tracking for error reporting and highlighting
- Conversion to Python code via the `to_python` method
- Pretty-printing capabilities

```mermaid
classDiagram
    class Node {
        +source_paths: List[ObjectPath]
        +to_python(config): str
        +print_python(config, style): void
        +add_path(path): Node
    }
    
    class Expr {
        +attr(name): Expr
        +index(indices): Expr
        +call(args): Expr
        +call_kw(args, kwargs_keys, kwargs_values): Expr
        +operators(+, -, *, /, etc.)
    }
    
    class Stmt {
        +comment: Optional[str]
    }
    
    Node <|-- Expr
    Node <|-- Stmt
```

Sources: [include/mlc/printer/ast.h:53-112](). [python/mlc/printer/ast.py:20-145]()

### Expression Nodes

Expression nodes represent values, operations, and function calls. The hierarchy includes:

| Expression Type | Description | Example Usage |
|-----------------|-------------|---------------|
| `Literal` | Represents literal values (integers, strings, booleans, etc.) | `Literal(42)` |
| `Id` | Represents variable names and identifiers | `Id("variable_name")` |
| `Attr` | Represents attribute access | `obj.attr("method")` |
| `Index` | Represents indexing operations | `array.index([idx])` |
| `Call` | Represents function calls | `func.call(arg1, arg2)` |
| `Operation` | Represents operations (arithmetic, comparison, etc.) | `a + b`, `x < y` |
| `Lambda` | Represents lambda expressions | `Lambda([x], body)` |
| Collections | `Tuple`, `List`, `Dict`, `Slice` | Various collection types |

Sources: [include/mlc/printer/ast.h:168-516](). [python/mlc/printer/ast.py:156-254]()

### Statement Nodes

Statement nodes represent executable statements and control flow:

| Statement Type | Description |
|----------------|-------------|
| `StmtBlock` | A block of statements |
| `Assign` | Variable assignment |
| `If` | Conditional statements |
| `While`, `For` | Loop constructs |
| `With` | Context manager |
| `ExprStmt` | Expression statement |
| `Assert` | Assertion |
| `Return` | Return statement |
| `Function` | Function definition |
| `Class` | Class definition |
| `Comment`, `DocString` | Documentation |

Sources: [include/mlc/printer/ast.h:120-376](). [python/mlc/printer/ast.py:147-375]()

## Expression Precedence

The AST system handles expression precedence to ensure correct parenthesization when generating code. Precedence levels are defined to match Python's operator precedence rules.

```mermaid
graph TD
    subgraph "Expression Precedence Hierarchy"
        Identity["Identity\n(atomic, attr, index, call)"]
        Exp["Exponentiation\n(**)"]
        Unary["Unary\n(+, -, ~)"]
        Mult["Multiplication\n(*, /, //, %)"]
        Add["Addition\n(+, -)"]
        Shift["Bit Shifts\n(<<, >>)"]
        BitAnd["Bitwise AND\n(&)"]
        BitXor["Bitwise XOR\n(^)"]
        BitOr["Bitwise OR\n(|)"]
        Compare["Comparisons\n(<, >, ==, !=)"]
        BoolNot["Boolean NOT\n(not)"]
        BoolAnd["Boolean AND\n(and)"]
        BoolOr["Boolean OR\n(or)"]
        IfThen["Conditional\n(if..else)"]
        Lambda["Lambda Expression"]
    end
    
    Identity --> Exp --> Unary --> Mult --> Add --> Shift --> BitAnd --> BitXor --> BitOr --> Compare --> BoolNot --> BoolAnd --> BoolOr --> IfThen --> Lambda
```

Sources: [cpp/printer.cc:163-241](). [tests/python/test_printer_ast.py:104-152]()

## Operation Types

The `Operation` node represents various operations using an enumeration of operation types:

```mermaid
classDiagram
    class OperationKind {
        +USub: -x
        +Invert: ~x
        +Not: not x
        +Add: +
        +Sub: -
        +Mult: *
        +Div: /
        +FloorDiv: //
        +Mod: %
        +Pow: **
        +Comparison: <, <=, ==, !=, >, >=
        +BitOps: &, |, ^, <<, >>
        +BooleanOps: and, or
        +IfThenElse: x if y else z
    }
```

Sources: [include/mlc/printer/ast.h:320-354](). [python/mlc/printer/ast.py:186-220]()

## IR Printer Integration

The AST system is integrated with the IR printer to convert IR objects to AST nodes, which can then be converted to Python code.

```mermaid
sequenceDiagram
    participant IR as "IR Objects"
    participant Printer as "IRPrinterObj"
    participant AST as "AST Nodes"
    participant Code as "Python Code"
    
    IR->>Printer: Pass IR object
    Printer->>Printer: Create variable context
    Printer->>AST: Convert to AST nodes
    Printer->>Printer: Track variables & dependencies
    AST->>Code: to_python(config)
    Code-->>Printer: Formatted Python code
```

The `IRPrinter` class manages:
- Variable definitions and references
- Frame-based scoping
- Object-to-AST conversion

Sources: [include/mlc/printer/ir_printer.h:42-202](). [python/mlc/printer/ir_printer.py:42-115]()

## PrinterConfig Options

The `PrinterConfig` class provides options for code generation, including:

| Option | Description | Default |
|--------|-------------|---------|
| `def_free_var` | Whether to define free variables | `True` |
| `indent_spaces` | Number of spaces for indentation | `2` |
| `print_line_numbers` | Whether to print line numbers | `0` |
| `num_context_lines` | Number of context lines | `-1` |
| `print_addr_on_dup_var` | Print memory address for duplicate variables | `False` |
| `path_to_underline` | List of paths to underline in output | `[]` |

Sources: [include/mlc/printer/ast.h:12-44](). [python/mlc/printer/ast.py:10-17]()

## AST Node Creation Process

The AST system allows for node creation through both C++ and Python interfaces, using a consistent pattern for constructing complex code structures.

```mermaid
flowchart TD
    subgraph "AST Node Creation Flow"
        Literal["Create Literals & Ids"]
        Expressions["Build Expressions"]
        Statements["Create Statements"]
        Block["Assemble Statement Blocks"]
        Program["Build Complete Program"]
        ToPython["Generate Python Code"]
    end
    
    Literal --> Expressions
    Expressions --> Statements
    Statements --> Block
    Block --> Program
    Program --> ToPython
```

Sources: [tests/python/test_printer_ast.py:13-489]()

## Code Generation Examples

Here are simplified examples of how AST nodes can be used to build Python code:

1. Variable assignment:
```python
# Represents: x = 42
assign = Assign(Id("x"), Literal(42))
```

2. Function call:
```python
# Represents: print("hello")
call = Id("print").call(Literal("hello"))
```

3. Conditional statement:
```python
# Represents: if x > 0: return True else: return False
if_stmt = If(
    Operation(OperationKind.Gt, [Id("x"), Literal(0)]),
    [Return(Literal(True))],
    [Return(Literal(False))]
)
```

Sources: [tests/python/test_printer_ast.py:419-489]()

## AST to Python Conversion

The conversion from AST to Python code is handled by the `to_python` method, which traverses the AST and generates formatted Python code. The DocPrinter class (implemented in C++) handles the actual code generation.

```mermaid
flowchart TD
    AST["AST Node"] --> ToPython["node.to_python(config)"]
    ToPython --> DocPrinter["DocPrinter class"]
    
    subgraph "DocPrinter Process"
        Traverse["Traverse AST"]
        Format["Format code with indentation"]
        Handle["Handle special cases (operators, blocks, etc.)"]
        Output["Generate output string"]
    end
    
    DocPrinter --> Traverse --> Format --> Handle --> Output
    Output --> Result["Python code string"]
```

Sources: [cpp/printer.cc:15-1037]()

## Integration with Other MLC Components

The AST representation system is a core part of the code generation and IR facilities in MLC, connecting with:

1. The IR printer system, which converts IR objects to AST
2. The dependency graph system, which may generate code using the AST
3. The core object system, which provides the base classes and type handling

Sources: [include/mlc/printer/ir_printer.h:204-225]()

---

# Page: Dependency Graph

# Dependency Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/c_api.cc](cpp/c_api.cc)
- [cpp/dep_graph.h](cpp/dep_graph.h)
- [include/mlc/core/typing.h](include/mlc/core/typing.h)
- [python/mlc/__init__.py](python/mlc/__init__.py)
- [python/mlc/core/__init__.py](python/mlc/core/__init__.py)
- [python/mlc/core/dep_graph.py](python/mlc/core/dep_graph.py)
- [tests/python/test_core_dep_graph.py](tests/python/test_core_dep_graph.py)

</details>



The Dependency Graph system in MLC Python provides a representation of computational dependencies between statements and variables. It enables tracking data flow relationships, manipulating computation graphs, and analyzing dependencies in computational pipelines. This is particularly useful for compiler optimization passes, code transformation, and computational graph analysis.

Sources: [python/mlc/core/dep_graph.py:1-93](), [cpp/dep_graph.h:9-43]()

## Core Components

The Dependency Graph system consists of two primary classes that work together to model computational dependencies:

```mermaid
classDiagram
    class DepNode {
        +stmt: Any
        +input_vars: List[Var]
        +output_vars: List[Var]
        +_prev: DepNode
        +_next: DepNode
    }

    class DepGraph {
        +_stmt_to_inputs: Func
        +_stmt_to_outputs: Func
        +_stmt_to_node: Dict
        +_var_to_producer: Dict
        +_var_to_consumers: Dict
        +_head: DepNode
        +clear()
        +create_node(stmt)
        +get_node_from_stmt(stmt)
        +insert_before(anchor, node)
        +insert_after(anchor, node)
        +erase_node(node)
        +replace(old, new)
        +get_node_producers(node)
        +get_node_consumers(node)
        +get_var_producer(var)
        +get_var_consumers(var)
    }

    DepGraph o-- "1" DepNode : "has _head"
    DepNode --> DepNode : "linked list (_next, _prev)"
```

Sources: [cpp/dep_graph.h:15-53](), [cpp/dep_graph.h:56-95](), [python/mlc/core/dep_graph.py:13-29](), [python/mlc/core/dep_graph.py:30-93]()

### DepNode

The `DepNode` class represents a computational statement in the graph along with its input and output variables:

- `stmt`: The computational statement this node represents
- `input_vars`: List of variables consumed by this statement
- `output_vars`: List of variables produced by this statement
- `_prev` and `_next`: References to adjacent nodes in the doubly-linked list

In the C++ implementation, the nodes are stored as a doubly-linked list, with each node connecting to its predecessors and successors.

Sources: [cpp/dep_graph.h:15-40](), [python/mlc/core/dep_graph.py:13-29]()

### DepGraph

The `DepGraph` class manages the entire computational graph:

- `_stmt_to_inputs` and `_stmt_to_outputs`: Functions that extract input and output variables from statements
- `_stmt_to_node`: Maps statements to their corresponding nodes
- `_var_to_producer`: Maps each variable to the node that produces it
- `_var_to_consumers`: Maps each variable to a list of nodes that consume it
- `_head`: The first node in the graph, typically containing input variables

The graph maintains invariants such as ensuring each variable has exactly one producer and tracking all consumers of each variable.

Sources: [cpp/dep_graph.h:56-72](), [python/mlc/core/dep_graph.py:30-36]()

## Graph Structure

The dependency graph has a precise structure that enables efficient traversal and transformation:

```mermaid
flowchart LR
    subgraph "DepGraph Structure"
        subgraph "Node Sequence"
            head["_head (inputs)"]
            n1["Node1: b = f(a)"]
            n2["Node2: c = g(b)"]
            n3["Node3: d = h(c)"]

            head-->|"_next"|n1
            n1-->|"_next"|n2
            n2-->|"_next"|n3
            
            n1-->|"_prev"|head
            n2-->|"_prev"|n1
            n3-->|"_prev"|n2
        end

        subgraph "Var Relationships"
            a["a (input)"]
            b["b"]
            c["c"]
            d["d"]
            
            head-->|"producer of"|a
            n1-->|"producer of"|b
            n2-->|"producer of"|c
            n3-->|"producer of"|d
            
            a-->|"consumed by"|n1
            b-->|"consumed by"|n2
            c-->|"consumed by"|n3
        end
    end
```

Key characteristics of the graph structure:
- Nodes form a doubly-linked list for efficient traversal
- Each variable has exactly one producer node
- A variable can be consumed by multiple nodes
- The head node typically contains input variables

Sources: [cpp/dep_graph.h:77-91](), [python/mlc/core/dep_graph.py:87-92]()

## Graph Construction and Manipulation

### Creating a Dependency Graph

A dependency graph is typically created from a list of statements and input variables:

```python
graph = DepGraph.from_stmts(
    input_vars=[a],  # List of input variables
    stmts=[stmt1, stmt2, stmt3],  # Ordered list of statements
    stmt_to_inputs=lambda stmt: stmt.args,  # Function to get inputs from a statement
    stmt_to_outputs=lambda stmt: stmt.outs  # Function to get outputs from a statement
)
```

The constructor:
1. Creates a head node containing input variables
2. Creates nodes for each statement and inserts them into the linked list
3. Sets up variable mappings for producers and consumers

Sources: [python/mlc/core/dep_graph.py:39-52](), [cpp/dep_graph.h:76-91]()

### Graph Manipulation Operations

The `DepGraph` class provides several methods for manipulating the graph structure:

```mermaid
flowchart TD
    subgraph "DepGraph Manipulation API"
        create["create_node(stmt)"]
        insert_before["insert_before(anchor, node)"]
        insert_after["insert_after(anchor, node)"] 
        erase["erase_node(node)"]
        replace["replace(old_node, new_node)"]
        
        create-->|"1. Creates unattached node"|unattached["Unlinked DepNode"]
        
        subgraph "Insertion Operations"
            insert_before-->|"2a. Links before anchor"|before["... → node → anchor → ..."]
            insert_after-->|"2b. Links after anchor"|after["... → anchor → node → ..."]
        end
        
        subgraph "Modification Operations"
            erase-->|"3. Removes node"|removed["Node removed from graph"]
            replace-->|"4. Swaps nodes"|replaced["Old node replaced with new"]
        end
    end
```

#### Creating and Inserting Nodes

Nodes are first created independently and then inserted into the graph:

```python
# Create a new node (not yet in graph)
node = graph.create_node(stmt)

# Insert the node at specific positions
graph.insert_before(anchor_node, node)  # Before an existing node
graph.insert_after(anchor_node, node)   # After an existing node
```

The insertion process:
1. Verifies the node isn't already in the graph
2. Updates the doubly-linked list pointers
3. Updates variable producer and consumer mappings

Sources: [cpp/dep_graph.h:115-117](), [cpp/dep_graph.h:136-160](), [cpp/dep_graph.h:353-393]()

#### Removing and Replacing Nodes

Nodes can be removed or replaced within the graph:

```python
# Remove a node (only if its outputs aren't consumed)
graph.erase_node(node)

# Replace one node with another
graph.replace(old_node, new_node)
```

The `erase_node` operation:
1. Checks that the node's outputs aren't consumed by other nodes
2. Unlinks the node from the list
3. Updates variable mappings

The `replace` operation:
1. Updates variable mappings for all inputs and outputs
2. Preserves the linked list structure
3. Updates the statement-to-node mapping

Sources: [cpp/dep_graph.h:166-213](), [cpp/dep_graph.h:219-294]()

## Querying the Graph

The `DepGraph` provides methods to query and analyze the dependency relationships:

```mermaid
flowchart TD
    subgraph "DepGraph Query API"
        get_node["get_node_from_stmt(stmt)"]
        get_producers["get_node_producers(node)"]
        get_consumers["get_node_consumers(node)"]
        get_var_producer["get_var_producer(var)"]
        get_var_consumers["get_var_consumers(var)"]
        
        get_node-->|"Finds node for statement"|stmt_node["DepNode"]
        get_producers-->|"Nodes that produce this node's inputs"|input_producers["List[DepNode]"]
        get_consumers-->|"Nodes that consume this node's outputs"|output_consumers["List[DepNode]"]
        get_var_producer-->|"Node that produces variable"|var_producer["DepNode"]
        get_var_consumers-->|"Nodes that consume variable"|var_consumers["List[DepNode]"]
    end
```

These methods enable:
- Finding a node that contains a specific statement
- Identifying dependencies between nodes
- Tracing the flow of variables through the graph

Sources: [cpp/dep_graph.h:123-129](), [cpp/dep_graph.h:299-350]()

## Usage Examples

### Linear Dependency Chain

A simple linear dependency chain can be constructed as follows:

```python
# Define variables
a, b, c, d = Var("a"), Var("b"), Var("c"), Var("d")

# Define statements: a → b → c → d
stmts = [
    Stmt(args=[a], outs=[b]),  # b = f(a)
    Stmt(args=[b], outs=[c]),  # c = g(b)
    Stmt(args=[c], outs=[d])   # d = h(c)
]

# Create graph
g = DepGraph.from_stmts(
    input_vars=[a],
    stmts=stmts,
    stmt_to_inputs=lambda stmt: stmt.args,
    stmt_to_outputs=lambda stmt: stmt.outs
)
```

Sources: [tests/python/test_core_dep_graph.py:33-45]()

### Branched Computation

A graph with branches can be constructed similarly:

```python
# Define variables
a, b, c, d, e = Var("a"), Var("b"), Var("c"), Var("d"), Var("e")

# Define statements with branching: a → (b,c) → (d,e)
stmts = [
    Stmt(args=[a], outs=[b, c]),  # b, c = f(a)
    Stmt(args=[b], outs=[d]),     # d = g(b)
    Stmt(args=[c], outs=[e])      # e = h(c)
]

# Create graph
g = DepGraph.from_stmts(
    input_vars=[a],
    stmts=stmts,
    stmt_to_inputs=lambda stmt: stmt.args,
    stmt_to_outputs=lambda stmt: stmt.outs
)
```

Sources: [tests/python/test_core_dep_graph.py:48-57]()

### Graph Transformation

Replacing a node in the graph:

```python
# Get an existing node
old_node = g.get_node_from_stmt(stmts[1])

# Create a new replacement node
new_var = Var("new_var")
new_stmt = Stmt(args=[b], outs=[new_var])
new_node = g.create_node(new_stmt)

# Replace the old node with the new one
g.replace(old_node, new_node)
```

This operation:
1. Preserves the linked list structure
2. Updates variable mappings
3. The new node takes the place of the old one in the graph

Sources: [tests/python/test_core_dep_graph.py:344-358](), [tests/python/test_core_dep_graph.py:617-628]()

## Implementation Details

The Dependency Graph system is implemented with a C++ core and Python bindings. The implementation ensures several important invariants:

1. Each variable has exactly one producer node
2. Variable producer/consumer relationships are consistently maintained
3. The head node cannot be erased or replaced
4. Nodes with outputs consumed by other nodes cannot be erased

The C++ implementation uses a doubly-linked list for the node sequence and dictionaries for efficient lookup of nodes by statements and variables.

Sources: [cpp/dep_graph.h:40-425](), [python/mlc/core/dep_graph.py:13-93]()

## API Reference

### DepNode Methods and Properties

| Property/Method | Description |
|-----------------|-------------|
| `stmt` | The statement this node represents |
| `input_vars` | List of variables this node consumes |
| `output_vars` | List of variables this node produces |
| `prev` | Previous node in the linked list (or None) |
| `next` | Next node in the linked list (or None) |

### DepGraph Methods

| Method | Description |
|--------|-------------|
| `from_stmts(input_vars, stmts, stmt_to_inputs, stmt_to_outputs)` | Create a graph from statements and input variables |
| `clear()` | Reset the graph to its initial state |
| `create_node(stmt)` | Create a new unattached node for a statement |
| `get_node_from_stmt(stmt)` | Find the node for a statement |
| `insert_before(anchor, node)` | Insert a node before an existing node |
| `insert_after(anchor, node)` | Insert a node after an existing node |
| `erase_node(node)` | Remove a node from the graph |
| `replace(old_node, new_node)` | Replace a node with another node |
| `get_node_producers(node)` | Get nodes that produce this node's input variables |
| `get_node_consumers(node)` | Get nodes that consume this node's output variables |
| `get_var_producer(var)` | Get the node that produces a variable |
| `get_var_consumers(var)` | Get nodes that consume a variable |
| `nodes` | Generator that yields nodes in order from head |

Sources: [python/mlc/core/dep_graph.py:13-93](), [cpp/dep_graph.h:396-425]()

## Error Handling

The Dependency Graph system performs validation and throws appropriate errors when operations would violate the graph invariants:

- Inserting a node that produces a variable already in the graph
- Erasing a node whose outputs are still consumed
- Replacing the head node
- Operating on nodes not in the graph

These validations help maintain graph consistency during transformations.

Sources: [cpp/dep_graph.h:127-128](), [cpp/dep_graph.h:138-140](), [cpp/dep_graph.h:169-175](), [cpp/dep_graph.h:224-232]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides technical documentation for the build system and development workflow used in the MLC-Python project. It covers the CMake build configuration, Python package build process, development environment setup, and the continuous integration and deployment (CI/CD) pipeline. For detailed information about the CMake configuration specifically, see [CMake Configuration](#7.1).

## Build System Overview

MLC-Python uses a hybrid build system that combines CMake for C++ components with Python packaging tools for creating a cohesive Python package. The build process bridges Python and C++ code through Cython bindings, allowing for a Python-first development approach with high-performance C++ implementations.

```mermaid
flowchart TD
    subgraph "Build Tools"
        CMake["CMake"]
        CPM["CPM Package Manager"]
        Cython["Cython"]
        SCB["scikit-build-core"]
        CIBW["cibuildwheel"]
    end
    
    subgraph "Source Code"
        CPP["C++ Source"]
        PY["Python Source"]
        CYT["Cython Source"]
    end
    
    subgraph "Build Targets"
        LIB["mlc-shared Library"]
        STATIC["mlc-static Library (Optional)"]
        PYM["Python Extension Module"]
        WHEEL["Python Wheel Package"]
    end
    
    CMake --> CPM
    CMake --> |"Compiles"| CPP
    CMake --> |"Processes"| CYT
    SCB --> |"Invokes"| CMake
    SCB --> |"Packages"| PY
    SCB --> |"Includes"| LIB
    SCB --> |"Includes"| STATIC
    SCB --> |"Includes"| PYM
    CIBW --> |"Creates"| WHEEL
    CYT --> |"Generates C++"| PYM
    CPP --> LIB
    CPP --> STATIC
```

Sources: [CMakeLists.txt:1-190](), [pyproject.toml:40-71]()

## Core Build Targets

The build system defines several key targets:

1. **mlc_objs**: An object library containing all C++ source files
2. **mlc-shared**: A shared library built from mlc_objs
3. **mlc-static**: An optional static library (enabled with MLC_BUILD_STATIC)
4. **mlc_py**: Python extension module built with Cython (enabled with MLC_BUILD_PY)

The build process is configured through CMake options that control which components are built:

| Option | Description | Default |
|--------|-------------|---------|
| MLC_BUILD_TESTS | Build unit tests | OFF |
| MLC_BUILD_PY | Build Python bindings | OFF |
| MLC_BUILD_STATIC | Build static library | OFF |

Sources: [CMakeLists.txt:14-16](), [CMakeLists.txt:49-148]()

## Python Package Architecture

MLC-Python uses scikit-build-core to bridge between Python's packaging tools and CMake. This enables seamless integration of C++ components into the Python package.

```mermaid
classDiagram
    class "pyproject.toml" {
        +Configures build system
        +Defines package metadata
        +Sets CMake options
    }
    
    class "scikit_build_core" {
        +Invokes CMake
        +Packages Python modules
        +Creates wheel distribution
    }
    
    class "CMakeLists.txt" {
        +Defines C++ build targets
        +Processes Cython source
        +Creates libraries
    }
    
    class "Python Module" {
        +Pure Python code
        +_cython/ extension modules
        +libmlc shared library
    }
    
    "pyproject.toml" --> "scikit_build_core": configures
    "scikit_build_core" --> "CMakeLists.txt": invokes
    "CMakeLists.txt" --> "Python Module": produces
```

Sources: [pyproject.toml:40-71](), [CMakeLists.txt:153-178]()

## Development Environment Setup

For development purposes, MLC-Python supports an editable installation mode that allows for iterative development without reinstalling the package after code changes.

### Editable Build Process

To set up a development environment with an editable build:

1. Clone the repository and navigate to its root directory
2. Install the package in editable mode with development dependencies
3. Set up pre-commit hooks for code quality checks

```bash
pip install --verbose --editable ".[dev]"
pre-commit install
```

This installs the package with development dependencies listed in `pyproject.toml`, including:
- Cython (for working with C++ bindings)
- pre-commit (for Git hooks)
- pytest (for testing)
- ruff and mypy (for linting and type checking)

Sources: [README.md:170-176](), [pyproject.toml:27-38]()

## Python Wheel Building

MLC-Python uses cibuildwheel to create cross-platform Python wheels for distribution. The process is configured in both `pyproject.toml` and CI workflows.

### Local Wheel Building

For local development and testing, wheels can be built using:

```bash
export CIBW_BUILD_VERBOSITY=3
export CIBW_BUILD="cp3*-manylinux_x86_64"  # Platform specification
python -m pip install pipx
pipx run cibuildwheel==2.22.0 --output-dir wheelhouse
```

The `CIBW_BUILD` environment variable specifies which Python versions and platforms to build for. The resulting wheels are placed in the `wheelhouse` directory.

Sources: [README.md:180-187]()

## Continuous Integration and Deployment Pipeline

MLC-Python uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline handles building, testing, and releasing the package for multiple platforms.

```mermaid
flowchart TD
    GithubRelease["GitHub Release Created"] --> |"Triggers"| ReleaseWorkflow["Release Workflow"]
    
    subgraph "Release Workflow"
        Windows["Build Windows Wheels"]
        MacOS["Build macOS ARM64 Wheels"]
        MacOSX86["Build macOS x86_64 Wheels"]
        LinuxX86["Build Linux x86_64 Wheels"]
        LinuxARM["Build Linux aarch64 Wheels"]
        
        Windows --> Publish["Publish Step"]
        MacOS --> Publish
        MacOSX86 --> Publish
        LinuxX86 --> Publish
        LinuxARM --> Publish
        
        Publish --> |"Upload assets to"| ReleaseAssets["GitHub Release Assets"]
        Publish --> |"Publish to"| PyPI["PyPI Repository"]
    end
```

The release workflow is triggered when a GitHub release is published and performs these steps:
1. Builds wheels for multiple platforms (Windows, macOS, Linux) and architectures (x86_64, arm64/aarch64)
2. Collects all wheels into a single directory
3. Uploads the wheels as assets to the GitHub release
4. Publishes the wheels to PyPI

Sources: [.github/workflows/release.yml:1-194]()

### Build Matrices

The CI/CD pipeline builds wheels for various platforms and Python versions:

| Platform | Architecture | Python Versions |
|----------|--------------|-----------------|
| Windows | x86_64 | 3.x |
| macOS | arm64 | 3.x |
| macOS | x86_64 | 3.x |
| Linux | x86_64 | 3.x |
| Linux | aarch64 | 3.x |

Each platform build job:
1. Checks out the repository with submodules
2. Sets up Python
3. Installs cibuildwheel
4. Builds wheels for the specific platform
5. Uploads the resulting wheels as artifacts

Sources: [.github/workflows/release.yml:20-134]()

## Version Management

MLC-Python uses Git-based versioning through setuptools-scm. The version is derived from Git tags and is used for both C++ and Python components:

1. Git version information is extracted using CMake utilities
2. Version information is embedded in C++ source through compile definitions
3. Python version is managed through setuptools-scm and written to `python/mlc/_version.py`

This ensures consistent versioning across all components of the project.

Sources: [CMakeLists.txt:3-12](), [CMakeLists.txt:26-47](), [pyproject.toml:44-46]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake/CPM.cmake](cmake/CPM.cmake)
- [cmake/Utils/CxxUtils.cmake](cmake/Utils/CxxUtils.cmake)
- [pyproject.toml](pyproject.toml)

</details>



This document explains the CMake build system configuration for MLC-Python, covering the build targets, options, and package integration. For information about continuous integration and deployment, see [CI/CD Pipeline](#7.2).

## Overview of Build System

MLC-Python uses CMake as its primary build system with scikit-build-core providing Python integration. The build system supports creating both standalone C++ libraries and Python bindings, allowing for flexible deployment scenarios.

```mermaid
flowchart TD
    subgraph "Build Entry Points"
        cmake["Direct CMake Build"]
        pip["Python pip install"]
    end

    subgraph "Build Configuration"
        cmaker["CMakeLists.txt"]
        pyproject["pyproject.toml"]
        scikitbuild["scikit-build-core"]
    end

    subgraph "Build Outputs"
        libs["C++ Libraries (libmlc.so/dylib/dll)"]
        pymodule["Python Extension Module"]
        staticlib["Static Library (libmlc-static.a)"]
    end

    cmake -->|configures| cmaker
    pip -->|uses| scikitbuild
    scikitbuild -->|configures| cmaker
    pyproject -->|configures| scikitbuild
    cmaker -->|generates| libs
    cmaker -->|generates| staticlib
    cmaker -->|generates| pymodule
```

Sources: [CMakeLists.txt:1-190](), [pyproject.toml:40-66]()

## CMake Options

The build system provides several configuration options that control what components are built:

| Option | Default | Description |
|--------|---------|-------------|
| `MLC_BUILD_TESTS` | OFF | Build tests. Enables a test target `mlc_tests` |
| `MLC_BUILD_PY` | OFF | Build Python bindings |
| `MLC_BUILD_STATIC` | OFF | Build static library |

When building through Python's packaging system, these options are set to appropriate values in the `pyproject.toml` file:

```mermaid
flowchart LR
    subgraph "pyproject.toml"
        pyoptions["[tool.scikit-build.cmake.define]
        MLC_BUILD_PY = ON
        MLC_BUILD_STATIC = ON
        MLC_BUILD_TESTS = OFF"]
    end

    subgraph "CMakeLists.txt"
        options["option(MLC_BUILD_TESTS ...)
        option(MLC_BUILD_PY ...)
        option(MLC_BUILD_STATIC ...)"]
    end

    pyoptions -->|configures| options
```

Sources: [CMakeLists.txt:14-16](), [pyproject.toml:63-66]()

## Build Targets

The MLC CMake configuration defines several targets:

```mermaid
flowchart TD
    subgraph "Top-Level Target"
        mlc["mlc (custom target)"]
    end
    
    subgraph "Core Library Targets"
        mlc_objs["mlc_objs (OBJECT library)"]
        mlc_shared["mlc-shared (SHARED library)"]
        mlc_static["mlc-static (STATIC library)"]
    end
    
    subgraph "Python Module Target"
        mlc_py["mlc_py (Python MODULE)"]
    end
    
    mlc -->|depends on| mlc_shared
    mlc -->|depends on if MLC_BUILD_STATIC=ON| mlc_static
    
    mlc_shared -->|uses objects from| mlc_objs
    mlc_static -->|uses objects from| mlc_objs
    
    mlc_py -->|depends on| mlc_shared
```

Sources: [CMakeLists.txt:49-50](), [CMakeLists.txt:52-84](), [CMakeLists.txt:87-117](), [CMakeLists.txt:119-149](), [CMakeLists.txt:153-178]()

### Target Details

#### mlc_objs

This is an OBJECT library that compiles all C++ source files. The key aspects include:

- Position-independent code (for use in shared libraries)
- C++17 standard
- Private include paths for MLC headers and DLPack headers
- Compiler warnings enabled

Sources: [CMakeLists.txt:52-84]()

#### mlc-shared

This is a SHARED library (`.so`/`.dylib`/`.dll`) that uses the objects from `mlc_objs`:

- Output name: `libmlc` (with appropriate platform-specific prefix/suffix)
- Installs both the library and headers
- Uses CPack for creating packages
- Links with `mlc_backtrace-static`

Sources: [CMakeLists.txt:119-149]()

#### mlc-static (conditional)

If `MLC_BUILD_STATIC=ON`, this STATIC library (`.a`/`.lib`) is built:

- Output name: `libmlc-static`
- Shares the same object files as `mlc-shared`
- Provides the same public interface

Sources: [CMakeLists.txt:87-117]()

#### mlc_py (conditional)

If `MLC_BUILD_PY=ON`, this Python module is built:

- Compiles Cython source files to C++
- Output name: `core` (becomes `mlc.core` in Python)
- Uses Python's development module infrastructure
- Installed to `_cython/` directory

Sources: [CMakeLists.txt:153-178]()

## Integration with Python Packaging

The project uses scikit-build-core to integrate CMake with Python's packaging system:

```mermaid
sequenceDiagram
    participant User
    participant pip as "pip install"
    participant pyproject as "pyproject.toml"
    participant scikit as "scikit-build-core"
    participant cmake as "CMakeLists.txt"
    participant build as "Build Process"
    
    User->>pip: pip install mlc-python
    pip->>pyproject: Read configuration
    pyproject->>scikit: Configure build
    scikit->>cmake: Set CMAKE_ARGS
    
    Note over scikit,cmake: Sets MLC_BUILD_PY=ON
    Note over scikit,cmake: Sets MLC_BUILD_STATIC=ON
    
    cmake->>build: Configure & build targets
    build->>pip: Provide built artifacts
    pip->>User: Install package
```

Sources: [pyproject.toml:40-66](), [CMakeLists.txt:153-178]()

Key configurations in `pyproject.toml`:

- Specifies `scikit-build-core` as the build backend
- Defines the build targets to include: `mlc_py` and `mlc`
- Sets the appropriate CMake variables
- Configures installation paths and wheel metadata

Sources: [pyproject.toml:40-66]()

## Version Management

The project version is managed through Git tags and the GitVersion.cmake utility:

```mermaid
flowchart LR
    subgraph "Version Sources"
        git["Git Tags & Commits"]
        gitversion["GitVersion.cmake"]
    end
    
    subgraph "Version Consumers"
        cmake["CMakeLists.txt"]
        pyversion["_version.py"]
        setuptools["setuptools_scm"]
    end
    
    git -->|provides version info| gitversion
    gitversion -->|extracts MLC_VERSION_*| cmake
    git -->|provides version info| setuptools
    setuptools -->|generates| pyversion
    
    cmake -->|embeds version in| c_api["c_api.cc"]
```

Sources: [CMakeLists.txt:3-5](), [CMakeLists.txt:26-46](), [pyproject.toml:44-46]()

The version information from Git is:
- Embedded into C++ code at compile time
- Generated into `_version.py` for Python packaging
- Used for package metadata

## Development Setup

For development, an editable build can be created using pip:

```
pip install --verbose --editable ".[dev]"
```

This setup:
- Builds the C++ components using CMake
- Links the Python package to the source directory
- Installs development dependencies listed in `pyproject.toml`

When creating wheels for distribution, the project uses cibuildwheel to handle cross-platform building:

```
python -m pip install pipx
pipx run cibuildwheel==2.22.0 --output-dir wheelhouse
```

Sources: [README.md:174-175](), [README.md:186-187](), [pyproject.toml:27-38]()

## Utility Functions

The build system includes several utility functions in `cmake/Utils/CxxUtils.cmake`:

| Function | Purpose |
|----------|---------|
| `add_cxx_warning` | Adds compiler-specific warning flags (Clang/GCC/MSVC) |
| `add_debug_symbol_apple` | Adds debug symbols for Apple platforms |
| `add_sanitizer_address` | Adds address sanitizer options if supported |

Sources: [cmake/Utils/CxxUtils.cmake:6-47]()

## External Dependencies

The project uses CPM.cmake (CMake Package Manager) to handle external dependencies:

```mermaid
flowchart TD
    subgraph "Dependency Management"
        cpm["CPM.cmake v0.40.8"]
    end
    
    subgraph "Direct Dependencies"
        mlc_backtrace["mlc-backtrace v0.1.5"]
        package_project["PackageProject.cmake v1.13.1"]
    end
    
    subgraph "Targets"
        mlc_objs["mlc_objs (OBJECT)"]
        mlc_shared["mlc-shared (SHARED)"]
        mlc_static["mlc-static (STATIC)"]
    end
    
    cpm -->|manages| mlc_backtrace
    cpm -->|manages| package_project
    
    mlc_backtrace -->|linked by| mlc_objs
    package_project -->|used by| mlc_shared
    package_project -->|used by if MLC_BUILD_STATIC=ON| mlc_static
```

Sources: [CMakeLists.txt:19-22](), [CMakeLists.txt:83](), [cmake/CPM.cmake:1-24]()

The main external dependencies are:
- mlc-backtrace: For error handling and stack traces
- PackageProject.cmake: For CMake package configuration

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline used in the MLC Python project. The pipeline automates the process of building, testing, and releasing the MLC Python package for multiple platforms and architectures.

For information about the general build system configuration, see [CMake Configuration](#7.1).

## Pipeline Overview

The MLC Python CI/CD pipeline is implemented using GitHub Actions workflows. The primary workflow is the release pipeline, which is triggered when a new release is published in the GitHub repository. This pipeline builds Python wheels for multiple platforms and publishes them to both GitHub Releases and PyPI.

```mermaid
flowchart TD
    subgraph "Triggers"
        Release["GitHub Release Published"]
    end
    
    subgraph "Build Jobs"
        Windows["Windows Build"]
        MacOS["MacOS ARM64 Build"]
        MacOSx86["MacOS x86_64 Build"]
        LinuxX86["Linux x86_64 Build"]
        LinuxARM["Linux ARM64 Build"]
    end
    
    subgraph "Publish"
        CollectWheels["Collect Wheel Artifacts"]
        UploadToRelease["Upload to GitHub Release"]
        PublishToPyPI["Publish to PyPI"]
    end
    
    Release --> Windows
    Release --> MacOS
    Release --> MacOSx86
    Release --> LinuxX86
    Release --> LinuxARM
    
    Windows --> CollectWheels
    MacOS --> CollectWheels
    MacOSx86 --> CollectWheels
    LinuxX86 --> CollectWheels
    LinuxARM --> CollectWheels
    
    CollectWheels --> UploadToRelease
    CollectWheels --> PublishToPyPI
```

Sources: [.github/workflows/release.yml:3-6](), [.github/workflows/release.yml:135-194]()

## Build Environment Configuration

The CI/CD pipeline uses a set of environment variables to configure the build process. These variables control the build verbosity, test commands, and which Python versions and platforms to build for.

| Variable | Purpose |
|----------|---------|
| `CIBW_BUILD_VERBOSITY` | Controls the verbosity of the cibuildwheel output |
| `CIBW_TEST_COMMAND` | Specifies a simple test to verify the built package |
| `CIBW_ENVIRONMENT` | Sets environment variables for the build process |
| `MLC_CIBW_VERSION` | Specifies the version of cibuildwheel to use |
| `MLC_PYTHON_VERSION` | Specifies the Python version used for the build environment |
| `MLC_CIBW_WIN_BUILD` | Specifies which Python versions to build for on Windows |
| `MLC_CIBW_MAC_BUILD` | Specifies which Python versions to build for on macOS ARM64 |
| `MLC_CIBW_MAC_X86_BUILD` | Specifies which Python versions to build for on macOS x86_64 |
| `MLC_CIBW_LINUX_X86_BUILD` | Specifies which Python versions to build for on Linux x86_64 |
| `MLC_CIBW_LINUX_ARM_BUILD` | Specifies which Python versions to build for on Linux ARM64 |

Sources: [.github/workflows/release.yml:7-17]()

## Platform-Specific Build Jobs

The CI/CD pipeline includes separate build jobs for each supported platform and architecture combination. Each job runs on an appropriate GitHub Actions runner and uses `cibuildwheel` to build Python wheels.

```mermaid
classDiagram
    class BuildJob {
        <<Interface>>
        +checkout_code()
        +setup_python()
        +install_cibuildwheel()
        +build_wheels()
        +show_package_contents()
        +upload_artifacts()
    }
    
    class WindowsBuild {
        runner: windows-latest
        CIBW_BUILD: cp3*-win_amd64
    }
    
    class MacOSBuild {
        runner: macos-latest
        CIBW_BUILD: cp3*-macosx_arm64
    }
    
    class MacOSx86Build {
        runner: macos-13
        CIBW_BUILD: cp3*-macosx_x86_64
    }
    
    class LinuxX86Build {
        runner: ubuntu-latest
        CIBW_BUILD: cp3*-manylinux_x86_64
    }
    
    class LinuxARMBuild {
        runner: ubuntu-24.04-arm
        CIBW_BUILD: cp3*-manylinux_aarch64
    }
    
    BuildJob <|-- WindowsBuild
    BuildJob <|-- MacOSBuild
    BuildJob <|-- MacOSx86Build
    BuildJob <|-- LinuxX86Build
    BuildJob <|-- LinuxARMBuild
```

Sources: [.github/workflows/release.yml:20-134]()

### Common Build Steps

Each platform-specific build job follows a similar sequence of steps:

1. **Checkout code** with recursive submodules
2. **Setup Python** environment with the specified version
3. **Install cibuildwheel** package
4. **Build wheels** for the specific platform using cibuildwheel
5. **Show package contents** using a helper script
6. **Upload wheel artifacts** for later use in the publish job

```mermaid
sequenceDiagram
    participant Actions as "GitHub Actions"
    participant Checkout as "actions/checkout@v4"
    participant Python as "actions/setup-python@v5"
    participant CIBW as "cibuildwheel"
    participant Helper as "scripts/show_wheel_content.py"
    participant Artifacts as "actions/upload-artifact@v4"
    
    Actions->>Checkout: Checkout code with submodules
    Actions->>Python: Setup Python environment
    Actions->>Python: pip install cibuildwheel
    Actions->>CIBW: Build wheels
    CIBW-->>Actions: Output wheels to wheelhouse/
    Actions->>Helper: Show package contents
    Actions->>Artifacts: Upload wheel artifacts
```

Sources: [.github/workflows/release.yml:24-39](), [.github/workflows/release.yml:47-65](), [.github/workflows/release.yml:70-88](), [.github/workflows/release.yml:93-111](), [.github/workflows/release.yml:116-134]()

## Publication Process

After all platform-specific build jobs complete successfully, the publish job runs to collect the wheels and publish them to both GitHub Releases and PyPI.

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        Setup["Setup Python"]
        Checkout["Checkout Code"]
        Download["Download All Artifacts"]
        Prepare["Prepare Distribution Files"]
        UploadToRelease["Upload Wheels to GitHub Release"]
        PublishToPyPI["Publish to PyPI"]
    end
    
    subgraph "External Services"
        GitHubReleases["GitHub Releases"]
        PyPIRegistry["PyPI Registry"]
    end
    
    Setup --> Checkout
    Checkout --> Download
    Download --> Prepare
    Prepare --> UploadToRelease
    Prepare --> PublishToPyPI
    
    UploadToRelease -->|"POST to uploads.github.com"| GitHubReleases
    PublishToPyPI -->|"pypa/gh-action-pypi-publish"| PyPIRegistry
```

Sources: [.github/workflows/release.yml:135-194]()

### Publication Steps

The publication process consists of several key steps:

1. **Setup Python** environment
2. **Checkout code**
3. **Download all artifacts** from the build jobs
4. **Prepare distribution files** by moving wheel files to the `dist` directory
5. **Upload wheels to GitHub Release** using the GitHub API
6. **Publish to PyPI** using the official PyPA GitHub Action

Sources: [.github/workflows/release.yml:146-193]()

## Use of cibuildwheel

The pipeline uses [cibuildwheel](https://github.com/pypa/cibuildwheel), a tool that builds Python wheels for multiple platforms. This tool handles the complexity of building binary extensions across different environments.

Key cibuildwheel configurations used in the pipeline:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `CIBW_BUILD_VERBOSITY` | 3 | Increases build output verbosity for debugging |
| `CIBW_TEST_COMMAND` | `python -c "import mlc"` | Simple test to verify the built package |
| `CIBW_ENVIRONMENT` | `MLC_RELEASE=1` | Sets environment variable for release builds |

Sources: [.github/workflows/release.yml:8-10]()

## Platform and Python Version Support

The CI/CD pipeline builds wheels for multiple platforms and Python versions:

| Platform | Architecture | Python Versions |
|----------|--------------|----------------|
| Windows | x86_64 | Python 3.x |
| macOS | ARM64 | Python 3.x |
| macOS | x86_64 | Python 3.x |
| Linux | x86_64 | Python 3.x |
| Linux | ARM64 | Python 3.x |

Sources: [.github/workflows/release.yml:13-17](), [.github/workflows/release.yml:35](), [.github/workflows/release.yml:58](), [.github/workflows/release.yml:81](), [.github/workflows/release.yml:104](), [.github/workflows/release.yml:127]()

## Release Process Flow

The entire release process follows this workflow:

```mermaid
sequenceDiagram
    participant Developer as "Developer"
    participant GitHub as "GitHub"
    participant Actions as "GitHub Actions"
    participant PyPI as "PyPI"
    
    Developer->>GitHub: Create and publish release
    GitHub->>Actions: Trigger release workflow
    
    par Platform Builds
        Actions->>Actions: Build Windows wheels
        Actions->>Actions: Build macOS ARM64 wheels
        Actions->>Actions: Build macOS x86_64 wheels
        Actions->>Actions: Build Linux x86_64 wheels
        Actions->>Actions: Build Linux ARM64 wheels
    end
    
    Actions->>Actions: Collect all wheel artifacts
    Actions->>GitHub: Upload wheels to release
    Actions->>PyPI: Publish package to PyPI
    
    PyPI-->>Developer: Confirm publication
    GitHub-->>Developer: Release complete with artifacts
```

Sources: [.github/workflows/release.yml:3-194]()

## GitHub Actions Environment

The pipeline uses a GitHub environment named "pypi" for the publication step, which enables additional security and deployment controls.

```mermaid
flowchart LR
    subgraph "GitHub Actions"
        Workflow["Release Workflow"]
    end
    
    subgraph "GitHub Environment"
        PyPIEnv["pypi Environment"]
        Permissions["Permissions:
        - id-token: write
        - contents: write"]
    end
    
    subgraph "External"
        PyPI["PyPI Registry"]
    end
    
    Workflow -->|"uses"| PyPIEnv
    PyPIEnv -->|"contains"| Permissions
    PyPIEnv -->|"deploys to"| PyPI
```

Sources: [.github/workflows/release.yml:139-144]()