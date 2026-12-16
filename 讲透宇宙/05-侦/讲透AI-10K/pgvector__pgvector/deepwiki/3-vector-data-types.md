<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · page 3 Vector Data Types · fetched 2026-11-19 -->

# Vector Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/halfvec.c](src/halfvec.c)
- [src/halfvec.h](src/halfvec.h)
- [src/sparsevec.h](src/sparsevec.h)
- [src/vector.c](src/vector.c)
- [src/vector.h](src/vector.h)

</details>



## Purpose and Scope

This page introduces the four vector data types provided by pgvector for storing and manipulating embeddings in PostgreSQL. Each type offers different tradeoffs between precision, storage efficiency, and supported operations.

For details on operations and distance functions that work with these types, see [Distance Functions and Operators](#4). For information on how these types are indexed, see [Index Methods](#5).

## Overview of Vector Types

pgvector provides four distinct vector types, each optimized for different use cases:

| Type | Element Type | Storage per Element | Max Dimensions | Primary Use Case |
|------|-------------|---------------------|----------------|------------------|
| `vector` | float32 | 4 bytes | 16,000 | Standard dense vectors with full precision |
| `halfvec` | float16 | 2 bytes | 16,000 | Memory-efficient dense vectors |
| `sparsevec` | float32 (sparse) | 8 bytes per non-zero | 1 billion dim, 16,000 nnz | High-dimensional sparse vectors |
| `bit` | binary | 1 bit | Unlimited | Binary quantized vectors |

Sources: [src/vector.h:1-30](), [src/halfvec.h:1-70](), [src/sparsevec.h:1-40]()

## Type System Architecture

```mermaid
graph TB
    subgraph "Dense Vector Types"
        VECTOR["vector<br/>Vector struct<br/>float32 x[]<br/>VECTOR_MAX_DIM = 16000"]
        HALFVEC["halfvec<br/>HalfVector struct<br/>half x[]<br/>HALFVEC_MAX_DIM = 16000"]
    end
    
    subgraph "Specialized Types"
        SPARSE["sparsevec<br/>SparseVector struct<br/>int32 indices[]<br/>float values[]<br/>SPARSEVEC_MAX_DIM = 1B<br/>SPARSEVEC_MAX_NNZ = 16000"]
        BIT["bit<br/>VarBit (PostgreSQL type)<br/>Binary vectors"]
    end
    
    subgraph "Input Formats"
        TEXT["Text Format<br/>'[1,2,3]'"]
        BINARY["Binary Protocol<br/>COPY BINARY"]
        ARRAY["PostgreSQL Arrays<br/>int4[], float4[], float8[]"]
    end
    
    subgraph "Common Operations"
        IO["I/O Functions<br/>_in(), _out()<br/>_recv(), _send()"]
        TYPMOD["Type Modifier<br/>vector(n)<br/>Dimension validation"]
        VALIDATE["Validation<br/>CheckDim()<br/>CheckElement()"]
    end
    
    TEXT --> VECTOR
    TEXT --> HALFVEC
    TEXT --> SPARSE
    BINARY --> VECTOR
    BINARY --> HALFVEC
    BINARY --> SPARSE
    ARRAY --> VECTOR
    ARRAY --> HALFVEC
    
    VECTOR --> IO
    HALFVEC --> IO
    SPARSE --> IO
    BIT --> IO
    
    VECTOR --> TYPMOD
    HALFVEC --> TYPMOD
    SPARSE --> TYPMOD
    
    VECTOR --> VALIDATE
    HALFVEC --> VALIDATE
    SPARSE --> VALIDATE
```

**Type System Architecture**: This diagram shows the four vector types and their relationship to input formats, I/O processing, and common validation infrastructure.

Sources: [src/vector.h:11-17](), [src/halfvec.h:60-66](), [src/sparsevec.h:15-22]()

## Storage Format and Memory Layout

Each vector type has a specific in-memory and on-disk representation:

```mermaid
graph LR
    subgraph "vector Storage"
        V_HEADER["vl_len_: int32<br/>PostgreSQL varlena header"]
        V_DIM["dim: int16<br/>Number of dimensions"]
        V_UNUSED["unused: int16<br/>Reserved (zero)"]
        V_DATA["x: float[dim]<br/>4 bytes × dim"]
        
        V_HEADER --> V_DIM
        V_DIM --> V_UNUSED
        V_UNUSED --> V_DATA
    end
    
    subgraph "halfvec Storage"
        H_HEADER["vl_len_: int32"]
        H_DIM["dim: int16"]
        H_UNUSED["unused: int16"]
        H_DATA["x: half[dim]<br/>2 bytes × dim"]
        
        H_HEADER --> H_DIM
        H_DIM --> H_UNUSED
        H_UNUSED --> H_DATA
    end
    
    subgraph "sparsevec Storage"
        S_HEADER["vl_len_: int32"]
        S_DIM["dim: int32<br/>Total dimensions"]
        S_NNZ["nnz: int32<br/>Non-zero count"]
        S_UNUSED["unused: int32"]
        S_INDICES["indices: int32[nnz]<br/>4 bytes × nnz"]
        S_VALUES["values: float[nnz]<br/>4 bytes × nnz"]
        
        S_HEADER --> S_DIM
        S_DIM --> S_NNZ
        S_NNZ --> S_UNUSED
        S_UNUSED --> S_INDICES
        S_INDICES --> S_VALUES
    end
```

**Memory Layout**: Each type follows PostgreSQL's varlena structure with a header, dimension metadata, and data payload. The `sparsevec` type stores indices separately from values for efficient sparse representation.

### Size Calculations

The macros define exact storage requirements:

- **vector**: `VECTOR_SIZE(dim) = offsetof(Vector, x) + sizeof(float) * dim`
- **halfvec**: `HALFVEC_SIZE(dim) = offsetof(HalfVector, x) + sizeof(half) * dim`
- **sparsevec**: `SPARSEVEC_SIZE(nnz) = offsetof(SparseVector, indices) + (nnz * 4) + (nnz * 4)`

Sources: [src/vector.h:6](), [src/halfvec.h:55](), [src/sparsevec.h:26-30]()

### Storage Characteristics

All vector types use PostgreSQL's TOAST (The Oversized-Attribute Storage Technique) mechanism when they exceed the inline storage threshold:

- **vector** and **halfvec**: Stored with `EXTERNAL` storage strategy for efficient out-of-line storage
- **sparsevec**: Also uses `EXTERNAL` storage
- **bit**: Uses `PLAIN` storage (standard PostgreSQL bit type)

Large vectors are automatically compressed and stored in TOAST tables when they exceed approximately 2KB.

Sources: Based on varlena structure in [src/vector.h:11-17]()

## Input and Output Formats

### Text Representation

All dense vector types (`vector`, `halfvec`, `sparsevec`) share a similar text input format:

```
'[value1,value2,value3,...]'
```

The parsing logic follows these rules:

1. **Whitespace handling**: Whitespace is allowed before/after brackets and around values
2. **Value parsing**: Uses `strtof()` to parse floating-point values (consistent with PostgreSQL's `float4` type)
3. **Validation**: Checks for NaN and infinity (both rejected)
4. **Dimension validation**: Enforces min/max dimension limits and type modifier constraints

Sources: [src/vector.c:170-275](), [src/halfvec.c:174-280]()

### Text Parsing Flow

```mermaid
graph TB
    INPUT["Input String<br/>'[1.5,2.3,...]'"]
    
    SKIP1["Skip leading whitespace<br/>vector_isspace()"]
    CHECK_OPEN["Check for '['<br/>Error if missing"]
    SKIP2["Skip whitespace"]
    CHECK_EMPTY["Check for ']'<br/>Error: must have ≥1 dim"]
    
    LOOP_START["Parse loop"]
    SKIP3["Skip whitespace"]
    STRTOF["Parse float with strtof()"]
    CHECK_RANGE["Check errno == ERANGE<br/>Check for infinity"]
    CHECK_ELEMENT["CheckElement()<br/>Reject NaN, infinity"]
    STORE["Store value in array"]
    CHECK_SEP["Check separator"]
    COMMA["Found ',' → continue"]
    BRACKET["Found ']' → done"]
    ERROR["Error: invalid syntax"]
    
    VALIDATE["CheckDim()<br/>CheckExpectedDim()<br/>Validate dimension count"]
    RESULT["InitVector(dim)<br/>Copy values to result"]
    
    INPUT --> SKIP1
    SKIP1 --> CHECK_OPEN
    CHECK_OPEN --> SKIP2
    SKIP2 --> CHECK_EMPTY
    CHECK_EMPTY --> LOOP_START
    LOOP_START --> SKIP3
    SKIP3 --> STRTOF
    STRTOF --> CHECK_RANGE
    CHECK_RANGE --> CHECK_ELEMENT
    CHECK_ELEMENT --> STORE
    STORE --> CHECK_SEP
    CHECK_SEP --> COMMA
    CHECK_SEP --> BRACKET
    CHECK_SEP --> ERROR
    COMMA --> LOOP_START
    BRACKET --> VALIDATE
    VALIDATE --> RESULT
```

**Text Parsing Flow**: The `vector_in()` function implements a state machine parser that validates format, parses values, and checks dimension constraints.

Sources: [src/vector.c:170-275](), [src/halfvec.c:174-280]()

### Binary Protocol

The binary format is more compact and efficient for bulk loading:

```
| dim: int16 | unused: int16 | value1 | value2 | ... | valueN |
```

- **vector**: Each value is a 4-byte float (network byte order via `pq_getmsgfloat4()`)
- **halfvec**: Each value is a 2-byte half (network byte order via custom `pq_getmsghalf()`)
- **sparsevec**: Uses int32 for dimensions and nnz, followed by indices array and values array

The `_recv()` and `_send()` functions implement the binary protocol using PostgreSQL's StringInfo buffer API.

Sources: [src/vector.c:368-416](), [src/halfvec.c:36-63](), [src/halfvec.c:365-413]()

## Validation Rules

### Dimension Validation

Each type enforces strict dimension limits through `CheckDim()` and `CheckExpectedDim()` functions:

| Validation | vector | halfvec | sparsevec |
|------------|--------|---------|-----------|
| Minimum dimensions | 1 | 1 | 1 |
| Maximum dimensions | 16,000 | 16,000 | 1,000,000,000 |
| Type modifier check | typmod == -1 or typmod == dim | typmod == -1 or typmod == dim | typmod == -1 or typmod == dim |
| Error code | `ERRCODE_DATA_EXCEPTION` or `ERRCODE_PROGRAM_LIMIT_EXCEEDED` | Same | Same |

Sources: [src/vector.c:89-100](), [src/halfvec.c:93-104]()

### Element Validation

The `CheckElement()` function enforces finite values for all vector types:

- **NaN**: Rejected with `ERRCODE_DATA_EXCEPTION` ("NaN not allowed in vector")
- **Infinity**: Rejected with `ERRCODE_DATA_EXCEPTION` ("infinite value not allowed in vector")

For **halfvec**, specialized functions `HalfIsNan()` and `HalfIsInf()` handle half-precision checking.

Sources: [src/vector.c:106-117](), [src/halfvec.c:109-121]()

## Type Modifiers

Type modifiers allow specifying fixed dimensions at table creation time:

```sql
CREATE TABLE items (
  id serial PRIMARY KEY,
  embedding vector(1536),      -- Fixed 1536 dimensions
  compact halfvec(768),         -- Fixed 768 dimensions
  sparse sparsevec(100000)      -- Fixed 100,000 dimensions (sparse)
);
```

The `_typmod_in()` functions parse and validate type modifiers:

1. Extract integer value from array
2. Check exactly one parameter provided
3. Validate dimension is within allowed range
4. Return dimension as `int32` type modifier

Sources: [src/vector.c:337-363](), [src/halfvec.c:334-360]()

## Type Conversion Infrastructure

```mermaid
graph TB
    subgraph "Conversion Functions"
        V2H["vector_to_halfvec()<br/>Float4ToHalf()"]
        H2V["halfvec_to_vector()<br/>HalfToFloat4()"]
        V2S["sparsevec_to_vector()<br/>Expand to dense"]
        S2H["sparsevec_to_halfvec()<br/>Expand + convert"]
        V2BIT["binary_quantize()<br/>Threshold at 0"]
        H2BIT["halfvec_binary_quantize()<br/>Threshold at 0"]
    end
    
    subgraph "Array Conversions"
        A2V["array_to_vector()<br/>int4[], float4[], float8[], numeric[]"]
        A2H["array_to_halfvec()<br/>Same array types"]
        V2A["vector_to_float4()"]
        H2A["halfvec_to_float4()"]
    end
    
    subgraph "Precision Tradeoffs"
        FULL["Full Precision<br/>vector: float32"]
        HALF["Half Precision<br/>halfvec: float16<br/>50% size reduction"]
        BINARY["Binary<br/>bit: 1 bit<br/>97% size reduction"]
    end
    
    VECTOR["vector"] --> V2H
    HALFVEC["halfvec"] --> H2V
    SPARSE["sparsevec"] --> V2S
    SPARSE --> S2H
    VECTOR --> V2BIT
    HALFVEC --> H2BIT
    
    V2H --> HALFVEC
    H2V --> VECTOR
    V2S --> VECTOR
    S2H --> HALFVEC
    V2BIT --> BIT["bit"]
    H2BIT --> BIT
    
    ARRAY["PostgreSQL Arrays"] --> A2V
    ARRAY --> A2H
    VECTOR --> V2A
    HALFVEC --> H2A
    A2V --> VECTOR
    A2H --> HALFVEC
    V2A --> ARRAY
    H2A --> ARRAY
    
    FULL --> HALF
    FULL --> BINARY
    HALF --> BINARY
```

**Type Conversion Infrastructure**: Conversion functions enable moving between vector types with explicit precision tradeoffs. Array conversions provide interoperability with standard PostgreSQL array types.

Sources: [src/vector.c:535-552](), [src/halfvec.c:532-549](), [src/vector.c:1308-1326](), [src/halfvec.c:1193-1211]()

## halfvec Optimization: F16C and Hardware Support

The `halfvec` type includes sophisticated hardware detection for optimal performance:

```mermaid
graph TB
    HALFVEC_INIT["HalfvecInit()<br/>Called at extension load"]
    
    CHECK_F16C["Check F16C support<br/>CPUID detection"]
    CHECK_FLT16["Check _Float16 support<br/>Compile-time feature"]
    
    F16C_PATH["F16C Intrinsics<br/>_mm_cvtph_ps()<br/>_mm_cvtps_ph()"]
    FLT16_PATH["Native _Float16<br/>Hardware float16 ops"]
    FALLBACK["Software Emulation<br/>Bit manipulation"]
    
    HALFVEC_INIT --> CHECK_F16C
    HALFVEC_INIT --> CHECK_FLT16
    
    CHECK_F16C -->|"F16C available"| F16C_PATH
    CHECK_F16C -->|"Not available"| CHECK_FLT16
    
    CHECK_FLT16 -->|"_Float16 supported"| FLT16_PATH
    CHECK_FLT16 -->|"Not supported"| FALLBACK
```

**halfvec Hardware Optimization**: The type system detects available CPU features and selects the fastest implementation at runtime.

The build system enables these optimizations through preprocessor macros:

- `F16C_SUPPORT`: Defined when `-mf16c` flag is available (x86-64 with F16C instruction set)
- `FLT16_SUPPORT`: Defined when compiler supports `_Float16` type
- `HALFVEC_DISPATCH`: Enables runtime CPU feature detection

Sources: [src/halfvec.h:8-51]()

## Accessor Macros and Helper Functions

Each type provides standardized accessor patterns:

### vector Type

```c
#define VECTOR_SIZE(_dim) (offsetof(Vector, x) + sizeof(float)*(_dim))
#define DatumGetVector(x) ((Vector *) PG_DETOAST_DATUM(x))
#define PG_GETARG_VECTOR_P(x) DatumGetVector(PG_GETARG_DATUM(x))
#define PG_RETURN_VECTOR_P(x) PG_RETURN_POINTER(x)

Vector *InitVector(int dim);  // Allocates and initializes
```

### halfvec Type

```c
#define HALFVEC_SIZE(_dim) (offsetof(HalfVector, x) + sizeof(half)*(_dim))
#define DatumGetHalfVector(x) ((HalfVector *) PG_DETOAST_DATUM(x))
#define PG_GETARG_HALFVEC_P(x) DatumGetHalfVector(PG_GETARG_DATUM(x))
#define PG_RETURN_HALFVEC_P(x) PG_RETURN_POINTER(x)

HalfVector *InitHalfVector(int dim);  // Allocates and initializes
```

### sparsevec Type

```c
// Size depends on number of non-zeros (nnz), not total dimensions
static inline Size SPARSEVEC_SIZE(int nnz) {
    return offsetof(SparseVector, indices) + (nnz * sizeof(int32)) + (nnz * sizeof(float));
}

// Values array comes after indices array
static inline float *SPARSEVEC_VALUES(SparseVector *x) {
    return (float *)(((char *)x) + offsetof(SparseVector, indices) + (x->nnz * sizeof(int32)));
}

SparseVector *InitSparseVector(int dim, int nnz);
```

Sources: [src/vector.h:4-19](), [src/halfvec.h:53-68](), [src/sparsevec.h:7-38]()

## Code Entity Mapping

```mermaid
graph TB
    subgraph "Core Type Structs"
        VECTOR_S["Vector<br/>src/vector.h:11-17<br/>vl_len_, dim, unused, x[]"]
        HALFVEC_S["HalfVector<br/>src/halfvec.h:60-66<br/>vl_len_, dim, unused, x[]"]
        SPARSE_S["SparseVector<br/>src/sparsevec.h:15-22<br/>vl_len_, dim, nnz, unused, indices[]"]
    end
    
    subgraph "I/O Functions - vector"
        V_IN["vector_in()<br/>src/vector.c:172"]
        V_OUT["vector_out()<br/>src/vector.c:285"]
        V_RECV["vector_recv()<br/>src/vector.c:370"]
        V_SEND["vector_send()<br/>src/vector.c:404"]
    end
    
    subgraph "I/O Functions - halfvec"
        H_IN["halfvec_in()<br/>src/halfvec.c:176"]
        H_OUT["halfvec_out()<br/>src/halfvec.c:290"]
        H_RECV["halfvec_recv()<br/>src/halfvec.c:367"]
        H_SEND["halfvec_send()<br/>src/halfvec.c:401"]
    end
    
    subgraph "Validation Functions"
        CHECKDIM["CheckDim()<br/>Validate 1 ≤ dim ≤ MAX"]
        CHECKELEM["CheckElement()<br/>Reject NaN, infinity"]
        CHECKEXP["CheckExpectedDim()<br/>Validate type modifier"]
    end
    
    subgraph "Initialization Functions"
        INITV["InitVector(dim)<br/>src/vector.c:123"]
        INITH["InitHalfVector(dim)<br/>src/halfvec.c:127"]
    end
    
    VECTOR_S --> V_IN
    VECTOR_S --> V_OUT
    VECTOR_S --> V_RECV
    VECTOR_S --> V_SEND
    
    HALFVEC_S --> H_IN
    HALFVEC_S --> H_OUT
    HALFVEC_S --> H_RECV
    HALFVEC_S --> H_SEND
    
    V_IN --> CHECKDIM
    V_IN --> CHECKELEM
    V_IN --> CHECKEXP
    V_IN --> INITV
    
    H_IN --> CHECKDIM
    H_IN --> CHECKELEM
    H_IN --> CHECKEXP
    H_IN --> INITH
```

**Code Entity Mapping**: This diagram maps system concepts to their implementation in the codebase, showing the relationship between data structures and their associated I/O and validation functions.

Sources: [src/vector.h:11-17](), [src/halfvec.h:60-66](), [src/sparsevec.h:15-22](), [src/vector.c:122-134](), [src/halfvec.c:126-138]()

## Summary

pgvector's type system provides four complementary vector types:

1. **vector**: Standard single-precision (float32) dense vectors up to 16,000 dimensions
2. **halfvec**: Half-precision (float16) dense vectors with 50% storage reduction and F16C hardware optimization
3. **sparsevec**: Sparse vectors supporting up to 1 billion dimensions with 16,000 non-zero elements
4. **bit**: Binary vectors for quantized representations

All types integrate with PostgreSQL's type system, support text and binary I/O formats, enforce dimension and element validation, and interoperate through conversion functions. The implementation leverages PostgreSQL's varlena structure for variable-length storage and TOAST for efficient handling of large vectors.

For detailed information about operations on these types, see [Distance Functions and Operators](#4). For indexing strategies, see [Index Methods](#5).

---

