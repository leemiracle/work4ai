<!-- source: DeepWiki mcp.deepwiki.com · repo matrixorigin/matrixone · page 6 Core Data Structures · fetched 2026-11-28 -->

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/common/bitmap/bitmap.go](pkg/common/bitmap/bitmap.go)
- [pkg/common/bitmap/bitmap_test.go](pkg/common/bitmap/bitmap_test.go)
- [pkg/common/bitmap/types.go](pkg/common/bitmap/types.go)
- [pkg/common/hashmap/keycodec/keycodec.go](pkg/common/hashmap/keycodec/keycodec.go)
- [pkg/common/hashmap/keycodec/keycodec_test.go](pkg/common/hashmap/keycodec/keycodec_test.go)
- [pkg/container/batch/allocation_account_test.go](pkg/container/batch/allocation_account_test.go)
- [pkg/container/batch/batch.go](pkg/container/batch/batch.go)
- [pkg/container/batch/batch_test.go](pkg/container/batch/batch_test.go)
- [pkg/container/batch/types.go](pkg/container/batch/types.go)
- [pkg/container/nulls/nulls.go](pkg/container/nulls/nulls.go)
- [pkg/container/nulls/nulls_external_test.go](pkg/container/nulls/nulls_external_test.go)
- [pkg/container/nulls/nulls_test.go](pkg/container/nulls/nulls_test.go)
- [pkg/container/types/types.go](pkg/container/types/types.go)
- [pkg/container/vector/allocation_account_test.go](pkg/container/vector/allocation_account_test.go)
- [pkg/container/vector/functionTool_test.go](pkg/container/vector/functionTool_test.go)
- [pkg/container/vector/functionTools.go](pkg/container/vector/functionTools.go)
- [pkg/container/vector/tools.go](pkg/container/vector/tools.go)
- [pkg/container/vector/vector.go](pkg/container/vector/vector.go)
- [pkg/container/vector/vector_test.go](pkg/container/vector/vector_test.go)
- [pkg/container/vector/versions.go](pkg/container/vector/versions.go)
- [pkg/objectio/bitmap.go](pkg/objectio/bitmap.go)
- [pkg/objectio/bitmap_test.go](pkg/objectio/bitmap_test.go)
- [pkg/sql/colexec/evalExpressionAllocation_test.go](pkg/sql/colexec/evalExpressionAllocation_test.go)
- [pkg/sql/colexec/hashbuild/expression_memory_test.go](pkg/sql/colexec/hashbuild/expression_memory_test.go)
- [pkg/sql/colexec/spillutil/allocation_account_test.go](pkg/sql/colexec/spillutil/allocation_account_test.go)
- [pkg/sql/colexec/spillutil/join_spill.go](pkg/sql/colexec/spillutil/join_spill.go)
- [pkg/sql/colexec/spillutil/join_spill_test.go](pkg/sql/colexec/spillutil/join_spill_test.go)
- [pkg/vm/process/process.go](pkg/vm/process/process.go)
- [pkg/vm/process/process2.go](pkg/vm/process/process2.go)
- [pkg/vm/process/types.go](pkg/vm/process/types.go)
- [test/distributed/cases/dml/update/update_nullable_index_alignment.result](test/distributed/cases/dml/update/update_nullable_index_alignment.result)
- [test/distributed/cases/dml/update/update_nullable_index_alignment.sql](test/distributed/cases/dml/update/update_nullable_index_alignment.sql)

</details>



## Purpose and Scope

This document describes the fundamental data structures used throughout MatrixOne for representing and processing data. These structures form the foundation of the columnar execution engine and are used extensively in query processing, storage operations, and data transmission between system components.

The core data structures include:
- **Vector**: Columnar representation of a single column's data.
- **Batch**: Collection of vectors representing a set of rows.
- **Type System**: Type definitions and metadata.
- **Null Bitmaps**: Efficient NULL value tracking.

For detailed information about Vector and Batch containers, including their APIs and usage patterns, see [Vector and Batch Containers](#6.1).

---

## Data Structure Hierarchy

The following diagram shows how the core data structures relate to each other:

```mermaid
graph TB
    subgraph "Batch Level"
        Batch["Batch<br/>(batch.Batch)"]
        Attrs["Attrs: []string"]
        Vecs["Vecs: []*Vector"]
        RowCount["rowCount: int"]
    end
    
    subgraph "Vector Level"
        Vector["Vector<br/>(vector.Vector)"]
        VectorClass["class: int<br/>(FLAT/CONSTANT/DIST)"]
        VectorType["typ: types.Type"]
        VectorData["data: []byte"]
        VectorArea["area: []byte"]
        VectorLength["length: int"]
        VectorNsp["nsp: nulls.Nulls"]
    end
    
    subgraph "Type System"
        Type["Type<br/>(types.Type)"]
        TypeOid["Oid: T"]
        TypeSize["Size: int32"]
        TypeWidth["Width: int32"]
        TypeScale["Scale: int32"]
    end
    
    subgraph "Null Tracking"
        Nulls["Nulls<br/>(nulls.Nulls)"]
        Bitmap["np: bitmap.Bitmap"]
        BitmapData["data: []uint64"]
        BitmapLen["len: int64"]
        BitmapCount["count: int64"]
    end
    
    Batch --> Attrs
    Batch --> Vecs
    Batch --> RowCount
    
    Vecs --> Vector
    
    Vector --> VectorClass
    Vector --> VectorType
    Vector --> VectorData
    Vector --> VectorArea
    Vector --> VectorLength
    Vector --> VectorNsp
    
    VectorType --> Type
    Type --> TypeOid
    Type --> TypeSize
    Type --> TypeWidth
    Type --> TypeScale
    
    VectorNsp --> Nulls
    Nulls --> Bitmap
    Bitmap --> BitmapData
    Bitmap --> BitmapLen
    Bitmap --> BitmapCount
```

**Sources:** [pkg/container/batch/batch.go:71-77](), [pkg/container/vector/vector.go:72-139](), [pkg/container/types/types.go:150-166](), [pkg/container/nulls/nulls.go:31-33](), [pkg/common/bitmap/bitmap.go:75-80]()

---

## Vector Structure

A `Vector` is the fundamental unit for representing columnar data. Each vector contains values for a single column across multiple rows.

```mermaid
graph LR
    subgraph "Vector Memory Layout"
        V["Vector (vector.Vector)"]
        
        subgraph "Fixed-Size Data"
            D["data []byte"]
            D1["[Fixed-width binary values]"]
        end
        
        subgraph "Variable-Length Data"
            A["area []byte"]
            A1["[Var-len payloads]"]
            Varlena["data stores types.Varlena"]
        end
        
        subgraph "Metadata"
            Class["class: FLAT|CONSTANT|DIST"]
            Typ["typ: types.Type"]
            Len["length: int"]
        end
        
        subgraph "Null Bitmap"
            Nsp["nsp: nulls.Nulls"]
            Bits["bitmap.data []uint64"]
        end
    end
    
    V --> D
    V --> A
    V --> Class
    V --> Typ
    V --> Len
    V --> Nsp
    
    D --> D1
    A --> A1
    D -.references.-> Varlena
    Varlena -.points to.-> A
    Nsp --> Bits
```

### Vector Classes

The `class` field determines how vector data is stored and accessed:

| Class | Constant | Description |
|-------|----------|-------------|
| `FLAT` | 0 | Uncompressed vector with one value per row. |
| `CONSTANT` | 1 | Scalar value replicated across all rows. |
| `DIST` | 2 | Dictionary-encoded vector. |

For constant vectors, only one value is stored in `data`, regardless of the `length`. This optimization is critical for scalar expressions.

**Sources:** [pkg/container/vector/vector.go:39-43](), [pkg/container/vector/vector.go:72-139]()

---

## Type System

MatrixOne's type system defines the data types that vectors can contain. The `Type` struct carries both type identity and metadata.

```mermaid
graph TB
    subgraph "Type Categories"
        T["types.T (uint8)"]
        
        subgraph "Numeric Types"
            N1["T_int8, T_int16, T_int32, T_int64"]
            N2["T_uint8, T_uint16, T_uint32, T_uint64"]
            N3["T_float32, T_float64"]
            N4["T_decimal64, T_decimal128, T_decimal256"]
        end
        
        subgraph "Temporal Types"
            Temp["T_date, T_datetime, T_time, T_timestamp, T_year"]
        end
        
        subgraph "String Types"
            S1["T_char, T_varchar, T_binary, T_varbinary, T_json, T_blob, T_text"]
        end
        
        subgraph "Special Types"
            Sp["T_uuid, T_TS, T_Rowid, T_Blockid"]
        end
        
        subgraph "Array Types"
            Arr["T_array_float32, T_array_float64, T_array_int8, T_array_uint8"]
        end
    end
    
    subgraph "Type Metadata"
        TypeStruct["Type Struct"]
        Oid["Oid: T"]
        Size["Size: int32"]
        Width["Width: int32"]
        Scale["Scale: int32"]
    end
    
    T --> N1
    T --> N2
    T --> N3
    T --> N4
    T --> Temp
    T --> S1
    T --> Sp
    T --> Arr
    
    TypeStruct --> Oid
    TypeStruct --> Size
    TypeStruct --> Width
    TypeStruct --> Scale
    
    Oid -.uses.-> T
```

### Fixed-Size vs Variable-Length Types

The type system distinguishes between two fundamental categories:

- **Fixed-Size Types**: Have a predictable size per value and are stored directly in `Vector.data` as contiguous bytes (e.g., `int64`, `float32`).
- **Variable-Length Types**: Store `Varlena` headers in `Vector.data`, with actual content stored in `Vector.area` (e.g., `varchar`, `json`, `array_float32`).

For details on encoding, see [Type System and Encoding](#6.2).

**Sources:** [pkg/container/types/types.go:27-107](), [pkg/container/types/types.go:150-166]()

---

## Null Representation

NULL values are tracked using compressed bitmaps rather than storing a NULL indicator with each value.

```mermaid
graph TB
    subgraph "Null Tracking Architecture"
        V["Vector"]
        
        subgraph "Data Storage"
            Data["data: [v0][v1][v2][v3][v4]"]
        end
        
        subgraph "Null Bitmap"
            Nulls["nsp: nulls.Nulls"]
            BM["np: bitmap.Bitmap"]
            BitmapData["data: []uint64"]
        end
        
        subgraph "Bitmap Operations"
            Ops["Add(row)<br/>Del(row)<br/>Contains(row)<br/>Any(nsp)"]
        end
    end
    
    V --> Data
    V --> Nulls
    Nulls --> BM
    BM --> BitmapData
    Nulls -.provides.-> Ops
```

### Bitmap Implementation Details

The `Bitmap` struct stores bits in an array of `uint64` values. Each bit represents whether a row at that index is NULL.

**Sources:** [pkg/container/nulls/nulls.go:31-33](), [pkg/common/bitmap/bitmap.go:106-121](), [pkg/container/nulls/nulls.go:157-163]()

---

## Batch Structure

A `Batch` groups multiple vectors to represent a set of rows with multiple columns. It is the primary unit of data transfer in the execution engine.

```mermaid
graph TB
    subgraph "Batch Structure"
        B["Batch (batch.Batch)"]
        
        subgraph "Schema"
            Attrs["Attrs: []string"]
        end
        
        subgraph "Data"
            Vecs["Vecs: []*Vector"]
        end
        
        subgraph "Metadata"
            RC["rowCount: int"]
        end
    end
    
    B --> Attrs
    B --> Vecs
    B --> RC
```

### Batch Invariants

All vectors in a batch must satisfy these invariants:
1. **Length consistency**: `Vecs[i].Length() == rowCount` for all vectors.
2. **Schema consistency**: `len(Attrs) == len(Vecs)`.

**Sources:** [pkg/container/batch/batch.go:134-148](), [pkg/container/batch/batch.go:71-77]()

---

## Memory Management and Accessors

MatrixOne utilizes a custom memory pool (`mpool.MPool`) to manage the backing storage for `Vector` data and areas.

### Key Accessor Patterns

- `MustFixedColWithTypeCheck[T](v)`: Returns the vector's backing data reinterpreted as a slice of type `T`.
- `MustVarlenaRawData(v)`: Returns the `Varlena` headers and the `area` byte slice for variable-length columns.
- `IsNull(row)`: Checks the `nulls.Nulls` bitmap for the presence of a NULL value.

**Sources:** [pkg/container/vector/tools.go:63-66](), [pkg/container/vector/tools.go:196-200](), [pkg/container/vector/vector.go:569-577]()

---

## Storage Format

For details on how these structures are persisted to S3 in a binary columnar format, see [ObjectIO Format](#6.3).

---

