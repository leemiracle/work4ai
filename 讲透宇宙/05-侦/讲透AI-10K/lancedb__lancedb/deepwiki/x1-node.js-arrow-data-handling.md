<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · extra page Node.js Arrow Data Handling · fetched 2026-11-19 -->

# Node.js Arrow Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/js/classes/Connection.md](docs/src/js/classes/Connection.md)
- [nodejs/__test__/arrow.test.ts](nodejs/__test__/arrow.test.ts)
- [nodejs/__test__/connection.test.ts](nodejs/__test__/connection.test.ts)
- [nodejs/__test__/sanitize.test.ts](nodejs/__test__/sanitize.test.ts)
- [nodejs/lancedb/arrow.ts](nodejs/lancedb/arrow.ts)
- [nodejs/lancedb/connection.ts](nodejs/lancedb/connection.ts)
- [nodejs/lancedb/sanitize.ts](nodejs/lancedb/sanitize.ts)
- [nodejs/src/connection.rs](nodejs/src/connection.rs)

</details>



## Purpose and Scope

This document covers Arrow data handling in the Node.js SDK, including conversion between JavaScript objects and Apache Arrow tables, schema inference, type sanitization, and embedding function integration. The system provides utilities to transform row-major JavaScript data into columnar Arrow format while handling type compatibility across different Apache Arrow library versions.

For information about the native FFI layer and module compilation, see [Node.js FFI and Native Modules](3.2.1). For embedding function architecture and registry, see [Embedding Functions](8.3).

## Overview

The Node.js SDK's Arrow handling layer serves three primary functions:

1.  **Data Conversion**: Transform JavaScript objects into Arrow tables with automatic type inference.
2.  **Sanitization**: Ensure compatibility across multiple Apache Arrow library versions using `instanceof` workarounds.
3.  **Embedding Integration**: Apply embedding functions to generate vector columns from source data.

**Sources**: [nodejs/lancedb/arrow.ts:4-57](), [nodejs/lancedb/sanitize.ts:4-10]()

## Data Conversion Pipeline

The conversion pipeline moves data from the "Natural Language Space" (JavaScript Records) to the "Code Entity Space" (Arrow IPC Buffers) used by the Rust core.

### Natural Language to Code Entity Space Mapping

```mermaid
graph TB
    subgraph "Input Data (JS Space)"
        JS_RECORDS["JavaScript Records<br/>Record&lt;string, any&gt;[]"]
        ARROW_TABLE_IN["Arrow Table<br/>(from user's Arrow lib)"]
    end
    
    subgraph "Conversion Logic (nodejs/lancedb/arrow.ts)"
        MAKE_ARROW["makeArrowTable()<br/>Line 373"]
        CONVERT_TABLE["convertToTable()<br/>Line 1059"]
        INFER_SCHEMA["inferSchema()<br/>Line 419"]
        TRANSPOSE["transposeData()<br/>Line 671"]
    end
    
    subgraph "Sanitization Logic (nodejs/lancedb/sanitize.ts)"
        SANITIZE_SCHEMA["sanitizeSchema()<br/>Line 504"]
        SANITIZE_TYPE["sanitizeType()<br/>Line 328"]
        SANITIZE_FIELD["sanitizeField()<br/>Line 457"]
        SANITIZE_TABLE["sanitizeTable()<br/>Line 531"]
    end
    
    subgraph "Embedding Processing"
        APPLY_EMBED["applyEmbeddings()<br/>nodejs/lancedb/arrow.ts:916"]
        APPLY_EMBED_META["applyEmbeddingsFromMetadata()<br/>nodejs/lancedb/arrow.ts:837"]
        COMPUTE_EMBED["EmbeddingFunction.computeSourceEmbeddings()"]
    end
    
    subgraph "Native Output (Rust Space)"
        ARROW_TABLE_OUT["Arrow Table<br/>(LanceDB's Arrow lib)"]
        BUFFER["Buffer<br/>(IPC serialized for NAPI)"]
    end
    
    JS_RECORDS --> MAKE_ARROW
    ARROW_TABLE_IN --> SANITIZE_TABLE
    
    MAKE_ARROW --> INFER_SCHEMA
    INFER_SCHEMA --> TRANSPOSE
    TRANSPOSE --> ARROW_TABLE_OUT
    
    SANITIZE_TABLE --> SANITIZE_SCHEMA
    SANITIZE_SCHEMA --> SANITIZE_FIELD
    SANITIZE_FIELD --> SANITIZE_TYPE
    
    JS_RECORDS --> CONVERT_TABLE
    CONVERT_TABLE --> MAKE_ARROW
    CONVERT_TABLE --> APPLY_EMBED
    
    APPLY_EMBED --> APPLY_EMBED_META
    APPLY_EMBED_META --> COMPUTE_EMBED
    COMPUTE_EMBED --> ARROW_TABLE_OUT
    
    ARROW_TABLE_OUT --> BUFFER
```

**Sources**: [nodejs/lancedb/arrow.ts:373-417](), [nodejs/lancedb/arrow.ts:916-1039](), [nodejs/lancedb/sanitize.ts:504-529]()

## makeArrowTable Function

The `makeArrowTable` function is the core utility for converting JavaScript records to Arrow tables. It supports schema inference, explicit schemas, and special handling for vector columns.

### Basic Usage

```mermaid
graph LR
    INPUT["JavaScript Records"] --> OPTIONS["MakeArrowTableOptions"]
    OPTIONS --> SCHEMA_CHECK{"Schema<br/>Provided?"}
    SCHEMA_CHECK -->|Yes| VALIDATE["Validate & Sanitize Schema"]
    SCHEMA_CHECK -->|No| INFER["Infer Schema from Data"]
    VALIDATE --> TRANSPOSE["Transpose to Columnar"]
    INFER --> TRANSPOSE
    TRANSPOSE --> TABLE["Arrow Table"]
```

The function accepts `MakeArrowTableOptions` which includes:

| Option | Type | Purpose |
| :--- | :--- | :--- |
| `schema` | `SchemaLike` | Explicit schema to use instead of inference |
| `vectorColumns` | `Record<string, VectorColumnOptions>` | Specify vector column types (default: `{vector: Float32}`) |
| `embeddings` | `EmbeddingFunction` | (Deprecated) Embedding function to apply |
| `embeddingFunction` | `EmbeddingFunctionConfig` | Embedding function configuration |
| `dictionaryEncodeStrings` | `boolean` | Use dictionary encoding for strings (default: `false`) |

**Sources**: [nodejs/lancedb/arrow.ts:227-278](), [nodejs/lancedb/arrow.ts:373-417]()

### Type Inference Rules

When no schema is provided, `makeArrowTable` infers types from JavaScript values using the following rules:

| JavaScript Type | Arrow Type | Notes |
| :--- | :--- | :--- |
| `boolean` | `Bool` | Nullable by default |
| `number` | `Float64` | Always float, even for integers |
| `bigint` | `Int64` | Explicit integer type |
| `string` | `Utf8` or `Dictionary<Utf8, Int32>` | Based on `dictionaryEncodeStrings` |
| `Buffer` | `Binary` | Binary data |
| `Array<T>` | `List<T>` or `FixedSizeList<T>` | List for general arrays, FSL for vectors |
| `Record<string, unknown>` | `Struct` | Nested structures |

**Vector Column Detection**: Arrays are converted to `FixedSizeList` if:
1.  Column name is explicitly in `vectorColumns` option, OR
2.  Column name contains "vector" or "embedding" (case-insensitive) [nodejs/lancedb/arrow.ts:62-65]().

For detected vector columns:
*   `Float32Array`, `Float64Array`, or decimal `number[]` → `FixedSizeList<Float32>`
*   `Uint8Array` → `FixedSizeList<Uint8>` (integer vectors)

**Sources**: [nodejs/lancedb/arrow.ts:570-626](), [nodejs/lancedb/arrow.ts:62-65](), [nodejs/lancedb/arrow.ts:151-170]()

### Schema Inference Implementation

The `PathTree` data structure handles nested fields in JavaScript objects. Each path (e.g., `["metadata", "author"]`) is stored with its inferred Arrow type.

**Sources**: [nodejs/lancedb/arrow.ts:419-504](), [nodejs/lancedb/arrow.ts:506-521](), [nodejs/lancedb/arrow.ts:628-669]()

## Sanitization System

The sanitization layer solves a critical Node.js ecosystem problem: multiple versions of `apache-arrow` may be installed simultaneously, causing `instanceof` checks to fail. The sanitization utilities reconstruct Arrow types using LanceDB's own Arrow library instance.

### Why Sanitization is Needed

```mermaid
graph TB
    subgraph "User's Dependencies"
        USER_APP["User Application"]
        ARROW_V15["apache-arrow@15.0.0"]
        USER_LIB["Other Library<br/>uses arrow@16.0.0"]
    end
    
    subgraph "LanceDB Internal (@lancedb/lancedb)"
        LANCEDB["Table Class<br/>nodejs/lancedb/table.ts"]
        ARROW_INTERNAL["apache-arrow<br/>(bundled version)"]
    end
    
    USER_APP --> ARROW_V15
    USER_APP --> USER_LIB
    USER_LIB --> |"creates Schema"| ARROW_V16["Arrow Schema<br/>from v16"]
    
    USER_APP --> |"passes Schema to Table.add()"| LANCEDB
    LANCEDB --> ARROW_INTERNAL
    
    ARROW_V16 -.->|"instanceof fails"| CHECK["Type Check<br/>schema instanceof Schema"]
    CHECK -.->|"FAILS"| ERROR["❌ Type Error"]
    
    ARROW_V16 --> SANITIZE["sanitizeSchema()"]
    LANCEDB --> SANITIZE
    SANITIZE --> NEW_SCHEMA["New Schema<br/>using internal lib"]
    NEW_SCHEMA --> CHECK2["Type Check"]
    CHECK2 --> SUCCESS["✓ Success"]
```

**Sources**: [nodejs/lancedb/sanitize.ts:4-11]()

### Sanitization Functions

The sanitization layer provides type-specific functions that extract properties from user-provided objects and reconstruct them using LanceDB's Arrow library:

| Function | Purpose | Key Logic |
| :--- | :--- | :--- |
| `sanitizeType()` | Convert any type-like object to Arrow DataType | Inspects `typeId`, dispatches to specific sanitizer [nodejs/lancedb/sanitize.ts:328-455]() |
| `sanitizeField()` | Convert field-like object to Arrow Field | Extracts `name`, `type`, `nullable`, `metadata` [nodejs/lancedb/sanitize.ts:457-495]() |
| `sanitizeSchema()` | Convert schema-like object to Arrow Schema | Sanitizes all fields, preserves metadata [nodejs/lancedb/sanitize.ts:504-529]() |
| `sanitizeTable()` | Convert table-like object to Arrow Table | Sanitizes schema and all record batches [nodejs/lancedb/sanitize.ts:531-558]() |

**Sources**: [nodejs/lancedb/sanitize.ts:328-455](), [nodejs/lancedb/sanitize.ts:457-495](), [nodejs/lancedb/sanitize.ts:504-529](), [nodejs/lancedb/sanitize.ts:531-558]()

### Type Sanitization by Category

The system provides specific sanitizers for various Arrow types:
*   **Integers**: `sanitizeInt` extracts `bitWidth` and `isSigned` [nodejs/lancedb/sanitize.ts:110-122]().
*   **Floats**: `sanitizeFloat` extracts `precision` [nodejs/lancedb/sanitize.ts:124-129]().
*   **Decimals**: `sanitizeDecimal` handles `scale`, `precision`, and `bitWidth` [nodejs/lancedb/sanitize.ts:131-145]().
*   **Lists/Structs**: `sanitizeList` and `sanitizeStruct` recursively sanitize child fields [nodejs/lancedb/sanitize.ts:202-219](), [nodejs/lancedb/sanitize.ts:221-237]().

**Sources**: [nodejs/lancedb/sanitize.ts:110-145](), [nodejs/lancedb/sanitize.ts:202-237]()

### String Type Name Support

The sanitizer also supports string type names (e.g., `"int32"`, `"float64"`), enabling simplified schema definitions. The `dataTypeFromName()` function maps lowercase type names to constructors.

**Sources**: [nodejs/lancedb/sanitize.ts:596-637](), [nodejs/lancedb/sanitize.ts:781]()

## Embedding Function Integration

The Node.js SDK integrates embedding functions directly into the data conversion pipeline, automatically generating vector columns from source data.

### Embedding Application Flow

Embedding function configurations are stored in the Arrow schema metadata as JSON under the key `"embedding_functions"`. The `applyEmbeddings` function orchestrates the transformation by iterating over configured functions and calling `computeSourceEmbeddings`.

**Sources**: [nodejs/lancedb/arrow.ts:916-1039](), [nodejs/lancedb/arrow.ts:837-913]()

### Handling Missing and Null Values

The embedding system has specific logic for handling missing or null vector columns. This allows pre-computed vectors to be provided (skipping embedding) or null/undefined vector fields to be filled by embeddings.

**Sources**: [nodejs/lancedb/arrow.ts:861-868](), [nodejs/lancedb/arrow.ts:988-1003]()

## Vector Column Handling

Vector columns require special handling because they represent fixed-size tensors, which must be stored as `FixedSizeList` arrays in Arrow format.

### Vector Type Construction

The `newVectorType()` helper creates `FixedSizeList` types with nullable elements (required for Lance compatibility). The `nullable=true` flag on the `"item"` field is critical for avoiding schema mismatches with stored data.

**Sources**: [nodejs/lancedb/arrow.ts:1083-1091]()

### Vector Column Options

The `VectorColumnOptions` class configures vector column type. The default is `Float32`.

**Sources**: [nodejs/lancedb/arrow.ts:203-210]()

## Buffer Serialization

The SDK provides utilities for serializing Arrow tables to IPC (Inter-Process Communication) format buffers.

### Serialization Functions

| Function | Format | Use Case |
| :--- | :--- | :--- |
| `fromTableToBuffer()` | IPC File | Standard table serialization [nodejs/lancedb/arrow.ts:1100-1107]() |
| `fromRecordsToBuffer()` | IPC File | Direct from JS records with embeddings [nodejs/lancedb/arrow.ts:1164-1178]() |
| `fromDataToBuffer()` | IPC File | From Arrow table with schema override [nodejs/lancedb/arrow.ts:1115-1126]() |
| `fromRecordBatchToBuffer()` | IPC File | Single record batch [nodejs/lancedb/arrow.ts:1134-1142]() |
| `fromBufferToRecordBatch()` | IPC File | Deserialize single batch [nodejs/lancedb/arrow.ts:1151-1156]() |

**Sources**: [nodejs/lancedb/arrow.ts:1100-1178]()

## Schema Alignment

The `alignTable()` function reorders table columns to match a target schema and handles missing columns. This ensures:
1.  Columns appear in schema order.
2.  Missing columns are filled with null values.
3.  Extra columns are omitted.

**Sources**: [nodejs/lancedb/arrow.ts:1192-1216]()

## Error Handling

The Arrow handling layer provides specific error messages for common issues:

| Error Condition | Error Message |
| :--- | :--- |
| Empty data without schema | `"At least one record or a schema needs to be provided"` [nodejs/lancedb/arrow.ts:398-406]() |
| Field not in schema | `"Found field not in schema: {path} at row {rowI}"` [nodejs/lancedb/arrow.ts:434-447]() |
| Missing source column | `"Cannot apply embedding function because the source column '{name}' was not present"` [nodejs/lancedb/arrow.ts:851-857]() |

**Sources**: [nodejs/lancedb/arrow.ts:398-406](), [nodejs/lancedb/arrow.ts:434-447](), [nodejs/lancedb/arrow.ts:851-857]()

## Test Coverage

The Arrow handling system has comprehensive test coverage across multiple Apache Arrow versions.

### Multi-Version Testing

Tests run against Apache Arrow versions 15, 16, 17, and 18 simultaneously to ensure sanitization works across all supported versions using `describe.each([arrow15, arrow16, arrow17, arrow18])`.

**Sources**: [nodejs/__test__/arrow.test.ts:39-48](), [nodejs/__test__/sanitize.test.ts:7-32]()

---

