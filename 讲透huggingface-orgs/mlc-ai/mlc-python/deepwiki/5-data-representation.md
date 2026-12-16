<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-python · page 5 Data Representation · fetched 2026-11-18 -->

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

