<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/tantivy · page 7 Fast Fields (Columnar Storage) · fetched 2026-11-19 -->

# Fast Fields (Columnar Storage)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fastfield/mod.rs](src/fastfield/mod.rs)
- [src/fastfield/writer.rs](src/fastfield/writer.rs)

</details>



Fast fields are tantivy's column-oriented storage system, equivalent to Lucene's DocValues. They provide efficient random access to field values by document ID, enabling operations that require accessing the same field across many documents: scoring, sorting, grouping, aggregation, filtering, and faceting.

Unlike the inverted index which is optimized for finding documents that contain specific terms, fast fields are optimized for retrieving field values given a document ID. This page covers the fast field architecture and data model. For implementation details, see [Fast Field Writing](#7.1) and [Fast Field Reading](#7.2). For storage layer details, see [Storage Architecture](#8).

## Core Architecture

Fast fields use a columnar storage model where each field is stored as a separate column, allowing random access by document ID with O(1) lookup performance. The system is built on the `columnar` sub-crate which handles compression and encoding.

```mermaid
graph TB
    subgraph "Fast Field System"
        FFWriter["FastFieldsWriter"]
        FFReaders["FastFieldReaders"]
        Schema["Schema<br/>(FAST flag)"]
    end
    
    subgraph "Columnar Layer"
        ColWriter["ColumnarWriter<br/>(from columnar crate)"]
        ColReader["ColumnarReader"]
        Column["Column&lt;T&gt;<br/>(typed accessor)"]
    end
    
    subgraph "Storage"
        FastFile[".fast file<br/>(per segment)"]
        Directory["Directory"]
    end
    
    Schema -->|"fields with FAST flag"| FFWriter
    FFWriter -->|"records values"| ColWriter
    ColWriter -->|"serialize"| FastFile
    
    FastFile -->|"open"| ColReader
    ColReader -->|"access column"| FFReaders
    FFReaders -->|"typed access"| Column
    
    FastFile <-->|"read/write"| Directory
    
    Column -.->|"get_val(DocId)<br/>O(1) lookup"| DocAccess["Document Value"]
```

**Sources:** [src/fastfield/mod.rs:1-29](), [src/fastfield/writer.rs:16-26]()

The system consists of three main components:

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| **Writing** | Convert document values to columnar format during indexing | `FastFieldsWriter`, `ColumnarWriter` |
| **Storage** | Persist compressed columnar data in `.fast` files | Various codecs (bitpacking, linear, etc.) |
| **Reading** | Provide random access to values by document ID | `FastFieldReaders`, `Column<T>` |

## The FastValue Trait

The `FastValue` trait defines types that can be stored in fast fields. It extends `MonotonicallyMappableToU64` from the columnar crate, which enables all numeric types to be stored efficiently as `u64` values internally.

```mermaid
graph TB
    subgraph "Type System"
        FastValue["FastValue trait"]
        Monotonic["MonotonicallyMappableToU64<br/>(from columnar crate)"]
        Type["Type enum<br/>(schema types)"]
    end
    
    subgraph "Supported Types"
        U64["u64"]
        I64["i64"]
        F64["f64"]
        Bool["bool"]
        DateTime["DateTime"]
        Str["String/Text"]
        Bytes["Bytes"]
        IpAddr["Ipv6Addr"]
        Facet["Facet"]
    end
    
    FastValue -->|"extends"| Monotonic
    FastValue -->|"to_type()"| Type
    
    U64 -.implements.-> FastValue
    I64 -.implements.-> FastValue
    F64 -.implements.-> FastValue
    Bool -.implements.-> FastValue
    DateTime -.implements.-> FastValue
    
    Str -.->|"term ordinals"| Monotonic
    Bytes -.-> Monotonic
    IpAddr -.-> Monotonic
    Facet -.->|"sorted ordinals"| Monotonic
```

**Sources:** [src/fastfield/mod.rs:39-73]()

The `FastValue` trait is implemented for numeric types that map monotonically to `u64`:

| Type | `to_type()` | Mapping Strategy |
|------|-------------|------------------|
| `u64` | `Type::U64` | Identity (no conversion) |
| `i64` | `Type::I64` | Two's complement offset mapping |
| `f64` | `Type::F64` | IEEE 754 with sign bit manipulation |
| `bool` | `Type::Bool` | 0 or 1 |
| `DateTime` | `Type::Date` | Truncated timestamp as `i64`, then mapped |

For string types, facets, and bytes, the system uses dictionary encoding: values are stored as ordinals (term IDs) that map to the actual values through a separate dictionary structure.

**Sources:** [src/fastfield/mod.rs:46-73]()

## Schema Declaration

Fields must be explicitly marked with the `FAST` flag in the schema to enable fast field storage. This flag can be combined with other flags like `INDEXED` and `STORED`.

```rust
// Examples from tests
schema_builder.add_u64_field("count", FAST);
schema_builder.add_i64_field("score", FAST);
schema_builder.add_text_field("category", TEXT | FAST);
schema_builder.add_json_field("metadata", STORED | FAST);
```

**Sources:** [src/fastfield/mod.rs:103-104](), [src/fastfield/mod.rs:269](), [src/fastfield/mod.rs:450]()

## Data Flow Overview

```mermaid
flowchart LR
    subgraph "Indexing Time"
        Doc["Document"]
        SW["SegmentWriter"]
        FFW["FastFieldsWriter"]
        CW["ColumnarWriter"]
    end
    
    subgraph "Storage"
        FF[".fast file<br/>(compressed columns)"]
    end
    
    subgraph "Query Time"
        SR["SegmentReader"]
        FFR["FastFieldReaders"]
        Col["Column&lt;T&gt;"]
        Access["get_val(doc_id)"]
    end
    
    Doc -->|"field values"| SW
    SW -->|"add_document"| FFW
    FFW -->|"record_numerical<br/>record_str<br/>record_datetime"| CW
    CW -->|"serialize"| FF
    
    FF -->|"open"| SR
    SR -->|"fast_fields()"| FFR
    FFR -->|"u64/i64/str/date"| Col
    Col -->|"O(1) lookup"| Access
```

**Sources:** [src/fastfield/writer.rs:109-118](), [src/fastfield/mod.rs:136-143]()

During indexing:
1. `SegmentWriter` calls `FastFieldsWriter::add_document` for each document
2. `FastFieldsWriter` routes values to `ColumnarWriter` based on field type
3. `ColumnarWriter` accumulates values in memory
4. On serialization, it chooses optimal compression codecs and writes to the `.fast` file

During querying:
1. `SegmentReader` opens the `.fast` file via `FastFieldReaders::open`
2. Users request typed columns by field name (e.g., `u64("field_name")`)
3. The returned `Column<T>` provides efficient random access via `get_val(doc_id)`

## Type Handling

Different field types are handled through specialized paths in the fast field system:

```mermaid
graph TB
    subgraph "Field Types"
        Numeric["Numeric Types<br/>(u64, i64, f64, bool)"]
        DateTime["DateTime<br/>(with precision)"]
        Text["Text/String<br/>(with optional tokenizer)"]
        JSON["JSON Objects<br/>(nested paths)"]
        Facet["Facets<br/>(hierarchical)"]
        Bytes["Bytes"]
        IpAddr["IP Addresses"]
    end
    
    subgraph "Processing"
        NumVal["NumericalValue<br/>(to u64 mapping)"]
        StrDict["String Dictionary<br/>(term ordinals)"]
        JsonPath["JsonPathWriter<br/>(flatten hierarchy)"]
        FacetOrd["Sorted Facet Ordinals"]
    end
    
    Numeric -->|"MonotonicallyMappableToU64"| NumVal
    DateTime -->|"truncate + map"| NumVal
    
    Text -->|"tokenize (optional)"| StrDict
    JSON -->|"recursive flatten"| JsonPath
    JsonPath --> StrDict
    JsonPath --> NumVal
    
    Facet -->|"sort values"| FacetOrd
    
    Bytes --> StrDict
    IpAddr --> NumVal
```

**Sources:** [src/fastfield/writer.rs:120-221](), [src/fastfield/writer.rs:232-347]()

### Numeric Types

Numeric types (`u64`, `i64`, `f64`, `bool`) are stored using `NumericalValue` which provides a uniform interface for the `ColumnarWriter`. Each type implements `MonotonicallyMappableToU64` to convert to/from `u64` representation:

- **u64**: Direct storage (identity mapping)
- **i64**: Maps to `u64` by adding `i64::MIN` offset
- **f64**: IEEE 754 bit pattern with sign bit manipulation for ordering
- **bool**: 0 for false, 1 for true

**Sources:** [src/fastfield/writer.rs:147-167]()

### DateTime with Precision

DateTime fields store timestamps truncated to a specified precision (`DateTimePrecision`). The precision is stored per-field and applied during indexing to reduce storage size:

```rust
// From writer.rs
let date_precision = self.date_precisions[field.field_id() as usize];
let truncated_datetime = val.truncate(date_precision);
self.columnar_writer.record_datetime(doc_id, field_name, truncated_datetime);
```

**Sources:** [src/fastfield/writer.rs:168-173](), [src/fastfield/writer.rs:43-46]()

### Text Fields with Tokenization

Text fields can optionally specify a tokenizer for fast field values. When configured, the text is tokenized and each token is stored separately in the columnar storage:

```rust
// From writer.rs
if let Some(tokenizer) = &mut self.per_field_tokenizer[field.field_id() as usize] {
    let mut token_stream = tokenizer.token_stream(val);
    token_stream.process(&mut |token: &Token| {
        self.columnar_writer.record_str(doc_id, field_name, &token.text);
    })
}
```

This enables case-insensitive or normalized term aggregations.

**Sources:** [src/fastfield/writer.rs:135-145](), [src/fastfield/writer.rs:72-81]()

### JSON Object Flattening

JSON objects are recursively flattened into individual columns with paths encoded using the null separator (`\u{1}`). The `JsonPathWriter` manages the path construction:

```rust
// Field: {"user": {"name": "Alice", "age": 30}}
// Results in columns:
// - "fieldname\u{1}user\u{1}name" -> "Alice"
// - "fieldname\u{1}user\u{1}age" -> 30
```

Optionally, the `expand_dots` flag controls whether dots in JSON keys are treated as path separators.

**Sources:** [src/fastfield/writer.rs:199-217](), [src/fastfield/writer.rs:232-251]()

### Facet Sorting

Facet fields have a special requirement: values within a single document must be sorted. This is enforced by passing `sort_values_within_row = true` to the `ColumnarWriter`:

```rust
let sort_values_within_row = value_type == Type::Facet;
columnar_writer.record_column_type(
    field_entry.name(),
    column_type,
    sort_values_within_row,
);
```

This ensures that facet hierarchies are maintained correctly.

**Sources:** [src/fastfield/writer.rs:83-90]()

## Use Cases

Fast fields are essential for several search engine operations:

| Operation | Why Fast Fields? | Access Pattern |
|-----------|------------------|----------------|
| **Scoring** | BM25 requires field lengths (field norms) | Sequential scan through matched docs |
| **Sorting** | Sort results by field value | Random access to sort key for each result |
| **Aggregations** | Group by field values, compute statistics | Random access for all matched docs |
| **Faceting** | Count unique values per facet | Random access + dictionary lookups |
| **Filtering** | Range queries on numeric fields | Bitmap generation via value comparison |
| **Grouping** | Collapse results by field value | Random access to group key |

Fast fields are **not** suitable for:
- Full-text search (use inverted index instead)
- Retrieving full document content (use document store instead)
- Fields with very high cardinality that don't need aggregation

**Sources:** [src/fastfield/mod.rs:10-11]()

## Multi-valued Fields

Fast fields naturally support multi-valued fields. When a document has multiple values for a field, they're all stored in the column. The `Column<T>` accessor provides `values_for_doc(doc_id)` which returns an iterator over all values for that document:

```rust
// From test in mod.rs
let dates_fast_field = fast_fields.column_opt::<DateTime>("multi_date").unwrap().unwrap();
let dates: Vec<DateTime> = dates_fast_field.values_for_doc(0u32).collect();
assert_eq!(dates.len(), 2);
```

For single-valued fields where a default is acceptable, `first_or_default_col(default_value)` returns a `Column` that provides exactly one value per document.

**Sources:** [src/fastfield/mod.rs:686-749]()

## Compression and Codecs

The columnar crate automatically selects the best compression codec based on the data distribution. Common codecs include:

- **Bitpacking**: For values with limited range
- **Linear interpolation**: For monotonically increasing sequences
- **GCD (Greatest Common Divisor)**: For values with common factors
- **Constant**: For uniform values

The codec selection happens transparently during serialization, optimizing for both size and access speed.

**Sources:** [src/fastfield/mod.rs:17-18](), [src/fastfield/mod.rs:865-905]()

## Memory Usage

The `FastFieldsWriter` accumulates all values in memory during indexing. When the memory threshold is reached (controlled by `IndexWriter`), the segment is finalized and fast fields are serialized to disk:

```rust
pub fn mem_usage(&self) -> usize {
    self.columnar_writer.mem_usage()
}
```

**Sources:** [src/fastfield/writer.rs:103-106]()

## Integration with Segments

Each segment has its own `.fast` file containing all fast field data for documents in that segment. During merging, fast fields from multiple segments are combined:

- **Without deletions**: Columns are simply stacked
- **With deletions**: Document IDs are remapped and values are shuffled to skip deleted documents

The merge process is handled by the segment merging system, ensuring that document ID ordering is preserved.

**Sources:** From high-level architecture diagrams

## Example: Complete Fast Field Lifecycle

```mermaid
sequenceDiagram
    participant Doc as Document
    participant IW as IndexWriter
    participant SW as SegmentWriter
    participant FFW as FastFieldsWriter
    participant CW as ColumnarWriter
    participant File as .fast file
    participant SR as SegmentReader
    participant FFR as FastFieldReaders
    participant Col as Column<u64>
    
    Doc->>IW: add_document(doc)
    IW->>SW: route to worker thread
    SW->>FFW: add_document(doc)
    FFW->>CW: record_numerical(doc_id, field, value)
    Note over CW: Values accumulate in memory
    
    IW->>SW: finalize (memory threshold)
    SW->>FFW: serialize()
    FFW->>CW: serialize(num_docs, writer)
    CW->>File: write compressed columns
    
    Note over File: Segment becomes searchable
    
    SR->>File: open segment
    File->>FFR: load .fast file
    FFR->>Col: get column("field_name")
    Col-->>SR: Column<u64> accessor
    
    Note over Col: O(1) random access
    Col->>Col: get_val(doc_id) -> value
```

**Sources:** [src/fastfield/writer.rs:109-118](), [src/fastfield/writer.rs:225-229](), [src/fastfield/mod.rs:115-145]()

## Field Name Resolution

Fast field readers support flexible field name resolution for JSON fields:

- **Exact match**: Direct field name lookup
- **JSON path**: Use `\u{1}` separator for nested paths (e.g., `"json.user.name"`)
- **Escaped dots**: Use `\` to escape dots in field names (e.g., `"field\.with\.dot"`)
- **Expand dots**: When enabled, dots are automatically converted to path separators

This flexibility allows querying nested JSON structures while supporting field names that contain literal dots.

**Sources:** [src/fastfield/mod.rs:1088-1162](), [src/fastfield/mod.rs:1186-1205]()

## Related Components

- For writing fast fields during indexing, see [Fast Field Writing](#7.1)
- For reading fast fields during queries, see [Fast Field Reading](#7.2)
- For storage details and the Directory abstraction, see [Directory Abstraction](#8.1)
- For how fast fields are used in aggregations, see [Aggregation System](#6.3)
- For the Schema system that declares fast fields, see [Schema and Data Model](#4)

---

