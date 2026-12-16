<!-- source: DeepWiki mcp.deepwiki.com · repo tensor-compiler/taco · page 2 Tensor Representation · fetched 2026-11-17 -->

# Tensor Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/format.h](include/taco/format.h)
- [include/taco/storage/pack.h](include/taco/storage/pack.h)
- [include/taco/storage/storage.h](include/taco/storage/storage.h)
- [include/taco/tensor.h](include/taco/tensor.h)
- [src/format.cpp](src/format.cpp)
- [src/storage/pack.cpp](src/storage/pack.cpp)
- [src/storage/storage.cpp](src/storage/storage.cpp)
- [src/tensor.cpp](src/tensor.cpp)
- [tools/taco.cpp](tools/taco.cpp)

</details>



This page describes the tensor representation system in TACO (Tensor Algebra Compiler), explaining how tensors are stored, formatted, and accessed throughout the compiler infrastructure. For information about tensor storage implementation details, see [Tensor Storage](#2.1), and for details about available tensor formats, see [Tensor Formats](#2.2).

## Overview

The tensor representation system in TACO provides a flexible way to define and manipulate tensors with different storage formats, enabling efficient computation of tensor algebraic expressions across various sparsity patterns. The system includes abstractions for tensor objects, storage formats, and efficient data layout.

```mermaid
classDiagram
    class TensorBase {
        +Format format
        +TensorStorage storage
        +operator()
        +compile()
        +assemble()
        +compute()
    }
    
    class Tensor~T~ {
        +operator()
        +at()
        +insert()
    }
    
    class Format {
        +vector~ModeFormatPack~ modeFormatPacks
        +vector~int~ modeOrdering
    }
    
    class ModeFormat {
        +isOrdered()
        +isUnique()
        +isCompact()
    }
    
    class ModeFormatPack {
        +vector~ModeFormat~ modeFormats
    }
    
    class TensorStorage {
        +Index index
        +Array values
        +Datatype componentType
        +Literal fillValue
    }
    
    Tensor~T~ --|> TensorBase : inherits from
    TensorBase --> TensorStorage : contains
    TensorBase --> Format : has
    Format --> ModeFormatPack : contains
    ModeFormatPack --> ModeFormat : contains
```

Sources: [include/taco/tensor.h:42-686](), [include/taco/format.h:21-74](), [include/taco/storage/storage.h:27-77]()

## Key Classes

### TensorBase and Tensor\<T\>

The `TensorBase` class serves as the foundational class for all tensors in TACO. It provides functionality common to all tensors regardless of their data type. The templated `Tensor<T>` class inherits from `TensorBase` and provides type-specific operations.

Key features of the `TensorBase` class include:

- Tensor creation with various formats
- Storage management
- Compilation of tensor operations
- Assembly and computation mechanisms
- Index notation construction (through the `operator()` method)

```mermaid
classDiagram
    class TensorBase {
        -Content* content
        +TensorBase()
        +TensorBase(Datatype ctype)
        +TensorBase(string name, Datatype ctype)
        +TensorBase(Datatype ctype, vector~int~ dimensions, Format format)
        +getOrder()
        +getDimension(int mode)
        +getFormat()
        +getStorage()
        +operator()(vector~IndexVar~ indices)
        +compile()
        +assemble()
        +compute()
        +pack()
    }
    
    class Tensor~T~ {
        +Tensor()
        +Tensor(string name)
        +Tensor(T value)
        +Tensor(vector~int~ dimensions, Format format)
        +at(vector~int~ coords)
        +insert(vector~int~ coords, T value)
        +begin()
        +end()
    }
    
    class Content {
        +string name
        +Datatype dataType
        +vector~int~ dimensions
        +TensorStorage storage
        +Assignment assignment
        +shared_ptr~Module~ module
    }
    
    Tensor~T~ --|> TensorBase : inherits from
    TensorBase --> Content : contains
```

Sources: [include/taco/tensor.h:42-555](), [src/tensor.cpp:52-205]()

### Format

The `Format` class describes the data layout of a tensor and the sparse index data structures that define the locations of non-zero tensor components. It specifies how each mode (dimension) of the tensor is stored.

```mermaid
classDiagram
    class Format {
        -vector~ModeFormatPack~ modeFormatPacks
        -vector~int~ modeOrdering
        -vector~vector~Datatype~~ levelArrayTypes
        +Format()
        +Format(ModeFormat modeFormat)
        +Format(vector~ModeFormatPack~ modeFormatPacks)
        +Format(vector~ModeFormatPack~ modeFormatPacks, vector~int~ modeOrdering)
        +getOrder()
        +getModeFormats()
        +getModeFormatPacks()
        +getModeOrdering()
        +getLevelArrayTypes()
    }
    
    class ModeFormat {
        -shared_ptr~ModeFormatImpl~ impl
        +static ModeFormat Dense
        +static ModeFormat Compressed
        +static ModeFormat Sparse
        +static ModeFormat Singleton
        +getName()
        +isOrdered()
        +isUnique()
        +isBranchless()
        +isCompact()
    }
    
    class ModeFormatPack {
        -vector~ModeFormat~ modeFormats
        +ModeFormatPack(vector~ModeFormat~ modeFormats)
        +ModeFormatPack(ModeFormat modeFormat)
        +getModeFormats()
    }
    
    Format --> ModeFormatPack : contains
    ModeFormatPack --> ModeFormat : contains
```

Sources: [include/taco/format.h:21-74](), [include/taco/format.h:84-165](), [include/taco/format.h:168-180](), [src/format.cpp:20-134]()

### TensorStorage

The `TensorStorage` class manages the concrete storage for tensor data. It consists of a value array that contains the tensor values and an index structure for each mode.

```mermaid
classDiagram
    class TensorStorage {
        -Content* content
        +TensorStorage(Datatype componentType, vector~int~ dimensions, Format format, Literal fillVal)
        +getFormat()
        +getComponentType()
        +getOrder()
        +getDimensions()
        +getIndex()
        +getValues()
        +getFillValue()
        +getSizeInBytes()
        +setIndex(Index index)
        +setValues(Array values)
    }
    
    class Content {
        +Datatype componentType
        +vector~int~ dimensions
        +Format format
        +taco_tensor_t* tensorData
        +Index index
        +Array values
        +Literal fillValue
    }
    
    class Index {
        +Format format
        +vector~ModeIndex~ modeIndices
    }
    
    class Array {
        +void* data
        +Datatype type
        +size_t size
    }
    
    TensorStorage --> Content : contains
    Content --> Index : contains
    Content --> Array : contains
    Content --> Format : contains
```

Sources: [include/taco/storage/storage.h:27-77](), [src/storage/storage.cpp:20-69](), [src/storage/storage.cpp:71-196]()

## Storage Formats

TACO supports multiple storage formats for tensors, allowing efficient representation of different sparsity patterns. The format system is designed to be extensible, supporting both built-in formats and custom formats.

### Built-in Formats

TACO provides several built-in formats:

| Format | Description | Application |
|--------|-------------|-------------|
| Dense | Stores all elements contiguously | Dense vectors and matrices |
| Compressed/Sparse | Stores only non-zero elements using compressed storage | Sparse matrices and tensors (CSR, CSC, etc.) |
| Singleton | Stores coordinates of non-zero elements | Used in coordinate format (COO) |

```mermaid
graph TD
    subgraph "Format Hierarchy"
        F["Format"] --> P["ModeFormatPack"]
        P --> M["ModeFormat"]
        M --> |"Built-in Types"| Types
    end
    
    subgraph "Types"
        D["Dense"] 
        C["Compressed/Sparse"]
        S["Singleton"]
    end
    
    subgraph "Common Formats"
        CSR["CSR (Dense, Sparse)"]
        CSC["CSC (Dense, Sparse)"]
        DCSR["DCSR (Sparse, Sparse)"]
        DCSC["DCSC (Sparse, Sparse)"]
        COO["COO (coordinates)"]
    end
```

Sources: [include/taco/format.h:187-206](), [src/format.cpp:383-440]()

### Format Configuration

A tensor's format is defined by:

1. **Mode Formats**: How each mode (dimension) is stored
2. **Mode Ordering**: The order in which modes are stored
3. **Level Array Types**: Data types used for index arrays

The `Format` class allows you to configure these aspects:

```cpp
// CSR format (Dense row, Sparse column)
Format csr({Dense, Sparse}, {0, 1});

// CSC format (Dense column, Sparse row)
Format csc({Dense, Sparse}, {1, 0});

// DCSR format (Sparse row, Sparse column)
Format dcsr({Sparse, Sparse}, {0, 1});
```

Sources: [include/taco/format.h:21-74](), [src/format.cpp:23-45](), [src/format.cpp:402-406]()

## Tensor Packing

Tensor packing is the process of organizing tensor coordinates and values according to the specified format. This process is crucial for efficient storage and computation.

```mermaid
flowchart TB
    subgraph "Packing Process"
        coords["Coordinates (i,j,k,...) -> value"]
        pack["Pack Function"]
        storage["TensorStorage"]
        
        coords --> pack
        pack --> storage
    end
    
    subgraph "Storage Components"
        idx["Index Structure"]
        vals["Values Array"]
        
        storage --> idx
        storage --> vals
    end
```

The packing process:

1. Takes coordinates and values as input
2. Organizes them according to the specified format
3. Creates appropriate index structures based on mode formats
4. Stores the values in a contiguous array

Sources: [src/storage/pack.cpp:57-196](), [src/tensor.cpp:294-463]()

### Coordinate Sorting and Processing

Before packing, coordinates are sorted lexicographically according to the mode ordering specified in the format. This ensures efficient iteration during computation.

For sparse formats, the packing process:
1. Identifies unique entries in each mode
2. Creates appropriate index arrays (e.g., position and index arrays for compressed formats)
3. Recursively processes each segment of coordinates

Sources: [src/storage/pack.cpp:36-55](), [src/storage/pack.cpp:121-196](), [src/tensor.cpp:399-422]()

## Tensor Operations

Tensors in TACO support various operations:

1. **Creation**: Creating tensors with specific formats
2. **Access**: Reading tensor elements using coordinates
3. **Insertion**: Adding values at specific coordinates
4. **Computation**: Evaluating expressions involving tensors

```mermaid
sequenceDiagram
    participant U as User
    participant T as Tensor
    participant S as TensorStorage
    participant P as PackingSystem
    
    U->>T: Create tensor with format
    T->>S: Initialize storage
    
    U->>T: Insert(coords, value)
    T->>T: Store in coordinate buffer
    
    U->>T: Pack()
    T->>P: Process coordinates
    P->>S: Create index structure
    P->>S: Store values
    
    U->>T: Access/Compute
    T->>S: Query storage
    S->>U: Return value/result
```

Sources: [include/taco/tensor.h:134-145](), [src/tensor.cpp:294-463](), [src/tensor.cpp:804-858]()

## Integration with the TACO System

The tensor representation system integrates with other components of TACO:

1. **Index Notation**: Tensors are used to create index expressions through the `operator()` method
2. **Compilation**: Tensor operations are compiled into efficient code
3. **Execution**: Compiled code operates on the tensor storage

```mermaid
graph LR
    subgraph "Tensor Representation System"
        TB["TensorBase"]
        TS["TensorStorage"]
        F["Format"]
    end
    
    subgraph "Other TACO Components"
        IN["Index Notation"]
        L["Lowering"]
        CG["Code Generation"]
        E["Execution"]
    end
    
    TB --> IN
    TB --> TS
    TS --> F
    IN --> L
    L --> CG
    CG --> E
    E --> TS
```

Sources: [src/tensor.cpp:473-577](), [src/tensor.cpp:605-672](), [src/tensor.cpp:777-858]()

## Memory Management

The tensor representation system uses shared pointers (`std::shared_ptr`) to manage the lifetime of tensor data. This allows multiple `Tensor` objects to reference the same underlying data without copying. When the last reference to a tensor's data is released, the memory is automatically deallocated.

```mermaid
graph TD
    T1["Tensor A"] --> C["Shared Content"]
    T2["Tensor B (copy of A)"] --> C
    C --> S["TensorStorage"]
    C --> M["Module (Compiled Code)"]
    S --> I["Index"]
    S --> V["Values"]
```

Sources: [include/taco/tensor.h:541-542](), [src/tensor.cpp:51-150]()

## Conclusion

The tensor representation system in TACO provides a flexible and efficient way to store and manipulate tensors with different storage formats. It forms the foundation of TACO's ability to generate efficient code for tensor algebra operations on both dense and sparse tensors.

---

