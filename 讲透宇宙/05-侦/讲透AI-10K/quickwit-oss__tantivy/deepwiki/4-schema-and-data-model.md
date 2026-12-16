<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/tantivy · page 4 Schema and Data Model · fetched 2026-11-19 -->

# Schema and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/indexer/segment_writer.rs](src/indexer/segment_writer.rs)
- [src/postings/postings_writer.rs](src/postings/postings_writer.rs)
- [src/query/query_parser/query_parser.rs](src/query/query_parser/query_parser.rs)
- [src/schema/field_entry.rs](src/schema/field_entry.rs)
- [src/schema/field_type.rs](src/schema/field_type.rs)
- [src/schema/mod.rs](src/schema/mod.rs)
- [src/schema/schema.rs](src/schema/schema.rs)
- [src/schema/term.rs](src/schema/term.rs)
- [src/schema/text_options.rs](src/schema/text_options.rs)

</details>



## Purpose and Scope

This document describes Tantivy's schema system and how field values are represented and serialized. It covers the `Schema` structure that defines fields and their configurations, the `Term` structure that represents indexed values, and the type system that governs value encoding. For information about how schemas are used during indexing, see [Indexing System](#3). For query parsing and schema field resolution, see [Query System](#5).

---

## Schema Structure

The `Schema` is the central contract between the application and Tantivy's indexing/search systems. It is immutable once built and defines all fields in the index along with their types and indexing options.

### Core Components

```mermaid
graph TB
    APP["Application Code"] --> BUILDER["SchemaBuilder"]
    BUILDER --> SCHEMA["Schema"]
    
    SCHEMA --> INNER["InnerSchema"]
    INNER --> ENTRIES["Vec<FieldEntry>"]
    INNER --> MAP["HashMap<String, Field>"]
    
    ENTRIES --> FE1["FieldEntry"]
    ENTRIES --> FE2["FieldEntry"]
    ENTRIES --> FEN["..."]
    
    FE1 --> NAME1["field name: String"]
    FE1 --> FT1["field_type: FieldType"]
    
    FT1 --> TYPE1["Type (U64, Str, etc.)"]
    FT1 --> OPTIONS1["Options (indexed, stored, fast)"]
    
    MAP --> LOOKUP["Field name → Field"]
    
    FIELD["Field"] --> FIELDID["field_id: u32"]
    
    style SCHEMA fill:#f9f9f9
    style BUILDER fill:#f9f9f9
```

**Schema Construction Flow**

The schema is constructed using the builder pattern:

1. Create `SchemaBuilder` via `Schema::builder()`
2. Add fields via `add_text_field()`, `add_u64_field()`, etc.
3. Each method creates a `FieldEntry` and returns a `Field` handle
4. Call `build()` to produce an immutable `Schema`

**Sources:** [src/schema/schema.rs:32-215](), [src/schema/field_entry.rs:1-135]()

---

## Field and FieldEntry

A `Field` is a lightweight handle (wrapping a `u32` field_id) used throughout the codebase to refer to a field. A `FieldEntry` contains the field's metadata.

```mermaid
graph LR
    FIELD["Field<br/>field_id: u32"] --> |"schema.get_field_entry(field)"| ENTRY["FieldEntry"]
    
    ENTRY --> NAME["name: String"]
    ENTRY --> FIELDTYPE["field_type: FieldType"]
    
    FIELDTYPE --> STR["Str(TextOptions)"]
    FIELDTYPE --> U64["U64(NumericOptions)"]
    FIELDTYPE --> JSON["JsonObject(JsonObjectOptions)"]
    FIELDTYPE --> OTHER["Date, IpAddr, Facet, etc."]
```

**Field Resolution**

The `Schema` provides methods to resolve field names:
- `get_field(name)` - Returns `Field` for exact field name
- `find_field(full_path)` - Splits on non-escaped dots, returns `(Field, json_path)` for JSON fields
- `get_field_entry(field)` - Returns the `FieldEntry` for a `Field` handle

**Sources:** [src/schema/schema.rs:278-370](), [src/schema/field_entry.rs:23-134]()

---

## Type System

Tantivy distinguishes between the **value type** (`Type`) and the **field configuration** (`FieldType`).

### Type Enum

The `Type` enum represents the fundamental data type of a value. Each type has a single-byte code used in serialization.

| Type | Code | Description | Size (bytes) |
|------|------|-------------|--------------|
| `Type::Str` | `'s'` | UTF-8 string | Variable |
| `Type::U64` | `'u'` | Unsigned 64-bit integer | 8 |
| `Type::I64` | `'i'` | Signed 64-bit integer | 8 |
| `Type::F64` | `'f'` | 64-bit floating point | 8 |
| `Type::Bool` | `'o'` | Boolean | 8 (stored as u64) |
| `Type::Date` | `'d'` | DateTime (i64 timestamp) | 8 |
| `Type::Facet` | `'h'` | Hierarchical facet | Variable |
| `Type::Bytes` | `'b'` | Arbitrary byte array | Variable |
| `Type::Json` | `'j'` | JSON path + nested value | Variable |
| `Type::IpAddr` | `'p'` | IPv6 address | 16 |

**Sources:** [src/schema/field_type.rs:48-163]()

### FieldType Enum

`FieldType` wraps a `Type` with configuration options specific to that type:

```mermaid
graph TB
    FIELDTYPE["FieldType"]
    
    FIELDTYPE --> STR["Str(TextOptions)"]
    FIELDTYPE --> U64["U64(NumericOptions)"]
    FIELDTYPE --> I64["I64(NumericOptions)"]
    FIELDTYPE --> F64["F64(NumericOptions)"]
    FIELDTYPE --> BOOL["Bool(NumericOptions)"]
    FIELDTYPE --> DATE["Date(DateOptions)"]
    FIELDTYPE --> FACET["Facet(FacetOptions)"]
    FIELDTYPE --> BYTES["Bytes(BytesOptions)"]
    FIELDTYPE --> JSON["JsonObject(JsonObjectOptions)"]
    FIELDTYPE --> IP["IpAddr(IpAddrOptions)"]
    
    STR --> INDEXING["TextFieldIndexing<br/>- tokenizer<br/>- IndexRecordOption<br/>- fieldnorms"]
    STR --> STORED1["stored: bool"]
    STR --> FAST1["fast: bool"]
    
    U64 --> INDEXED["indexed: bool"]
    U64 --> STORED2["stored: bool"]
    U64 --> FAST2["fast: bool"]
    U64 --> NORM["fieldnorms: bool"]
```

**Sources:** [src/schema/field_type.rs:165-352]()

---

## Field Options

Fields can be configured with multiple indexing strategies using flags and option structs.

### Core Flags

| Flag | Meaning | Applies To |
|------|---------|-----------|
| `INDEXED` | Enables inverted index for searching | All types |
| `STORED` | Stores original value in document store | All types |
| `FAST` | Creates columnar fast field | All types |
| `COERCE` | Coerce values from JSON (e.g., number → string) | Text, Numeric |

**Sources:** [src/schema/flags.rs](), [src/schema/mod.rs:144]()

### IndexRecordOption

For text and JSON fields, `IndexRecordOption` controls what information is stored in the inverted index:

```mermaid
graph LR
    BASIC["IndexRecordOption::Basic<br/>Only presence (DocId)"]
    FREQ["IndexRecordOption::WithFreqs<br/>+ Term frequency"]
    POS["IndexRecordOption::WithFreqsAndPositions<br/>+ Token positions"]
    
    BASIC --> |"Enables"| TERMQ["TermQuery"]
    FREQ --> |"Enables"| BM25["BM25 scoring"]
    POS --> |"Enables"| PHRASE["PhraseQuery"]
    
    style BASIC fill:#f9f9f9
    style FREQ fill:#f9f9f9
    style POS fill:#f9f9f9
```

**Usage Pattern:**
- `Basic` - Minimal footprint, only boolean queries
- `WithFreqs` - Enables BM25 relevance scoring
- `WithFreqsAndPositions` - Required for phrase queries (e.g., `"hello world"`)

**Sources:** [src/schema/index_record_option.rs](), [src/schema/text_options.rs:188-261]()

### TextOptions Configuration

```mermaid
graph TB
    TEXTOPTS["TextOptions"]
    
    TEXTOPTS --> IDX["indexing: Option<TextFieldIndexing>"]
    TEXTOPTS --> ST["stored: bool"]
    TEXTOPTS --> FST["fast: FastFieldTextOptions"]
    TEXTOPTS --> COERCE["coerce: bool"]
    
    IDX --> TOK["tokenizer: String<br/>(e.g., 'default', 'raw')"]
    IDX --> REC["record: IndexRecordOption"]
    IDX --> NORM["fieldnorms: bool"]
    
    FST --> BOOL["IsEnabled(bool)"]
    FST --> TOKTOK["EnabledWithTokenizer<br/>{ with_tokenizer: String }"]
```

**Preset Constants:**
- `TEXT` - Tokenized with positions: `TextFieldIndexing { tokenizer: "default", record: WithFreqsAndPositions, fieldnorms: true }`
- `STRING` - Untokenized: `TextFieldIndexing { tokenizer: "raw", record: Basic, fieldnorms: true }`

**Sources:** [src/schema/text_options.rs:11-349]()

### NumericOptions Configuration

For numeric types (u64, i64, f64, bool), `NumericOptions` provides:
- `indexed` - Whether to index in inverted index
- `stored` - Whether to store in document store  
- `fast` - Whether to create fast field (columnar)
- `fieldnorms` - Whether to compute field norms (for scoring)

**Sources:** [src/schema/numeric_options.rs]()

---

## Term Structure

A `Term` is the fundamental unit in the inverted index, representing a field-value pair in serialized form.

### Term Format

```mermaid
graph LR
    TERM["Term"] --> FIELD["field: Field<br/>(4 bytes when serialized)"]
    TERM --> VALBYTES["serialized_value_bytes: Vec<u8>"]
    
    VALBYTES --> TYPECODE["[0] Type code<br/>(1 byte)"]
    VALBYTES --> PAYLOAD["[1..] Value payload<br/>(variable)"]
```

**Serialized Format (deprecated API):**
```
[field_id: 4 bytes BE][type_code: 1 byte][value_payload: N bytes]
```

**Term Creation Methods:**
- `Term::from_field_text(field, "hello")` - String term
- `Term::from_field_u64(field, 42)` - Numeric term
- `Term::from_field_date(field, datetime)` - Date term
- `Term::from_field_json_path(field, "user.name", expand_dots)` - JSON term

**Sources:** [src/schema/term.rs:17-287]()

### ValueBytes Structure

`ValueBytes` wraps the serialized value (without the field id) and provides typed accessors:

```mermaid
graph TB
    VB["ValueBytes<B: AsRef<[u8]>>"]
    
    VB --> TC["typ_code() → u8"]
    VB --> TYP["typ() → Type"]
    
    VB --> STR["as_str() → Option<&str>"]
    VB --> U64["as_u64() → Option<u64>"]
    VB --> I64["as_i64() → Option<i64>"]
    VB --> JSON["as_json() → Option<(&[u8], ValueBytes)>"]
    VB --> OTHER["as_f64(), as_bool(), as_date(),<br/>as_facet(), as_bytes(), as_ip_addr()"]
```

**Sources:** [src/schema/term.rs:289-527]()

---

## Value Serialization

Tantivy serializes values to ensure lexicographical ordering matches the natural ordering of the type.

### Numeric Types (u64, i64, f64, bool, Date, IpAddr)

All fixed-size numeric types are serialized as **8 bytes in big-endian format** using the `FastValue` trait:

```
[type_code: 1 byte][value_as_u64_be: 8 bytes]
```

- **u64**: Direct `to_be_bytes()`
- **i64**: `(i64 ^ i64::MIN).to_be_bytes()` - XOR with MIN to make ordering work
- **f64**: `f64_to_u64(f64).to_be_bytes()` - Maps to unsigned preserving order
- **bool**: `0u64` or `1u64`
- **Date**: `i64` timestamp (with precision truncation for indexed values)
- **IpAddr**: 16 bytes as `u128` big-endian

**Sources:** [src/fastfield/mod.rs (FastValue trait)](), [src/schema/term.rs:128-191]()

### String and Bytes

- **Type::Str**: UTF-8 bytes directly (no length prefix)
- **Type::Bytes**: Raw bytes directly (no length prefix)
- **Type::Facet**: Encoded hierarchical path with separators

**Sources:** [src/schema/term.rs:196-207]()

### JSON Type Serialization

JSON fields have a unique two-level encoding:

```
[Type::Json code][json_path][JSON_END_OF_PATH][nested_type_code][value_payload]
```

**Example:** For `{"user": {"name": "alice"}}` on field `json_field`:
```
[j][user\x01name\x01][\x00][s][alice]
```

Where:
- `j` = Type::Json code
- `\x01` = JSON_PATH_SEGMENT_SEP
- `\x00` = JSON_END_OF_PATH marker
- `s` = Type::Str code
- `alice` = UTF-8 bytes

**JSON Path Handling:**
- Paths are separated by `\x01` (not `.`)
- The path ends with `\x00` marker
- If `expand_dots_enabled`, literal dots in keys are preserved
- If not, dots must be escaped as `\.` in queries

**Sources:** [src/schema/term.rs:70-113](), [src/json_utils.rs](), [common/src/json_path_writer.rs]()

---

## Schema Field Resolution

The schema provides flexible field resolution to support both regular and JSON fields.

### Field Lookup Process

```mermaid
graph TB
    INPUT["Input: 'user.name'"]
    
    INPUT --> EXACT["Try exact match:<br/>schema.get_field('user.name')"]
    EXACT --> |Found| RETURN1["Return (field, '')"]
    EXACT --> |Not found| SPLIT["Split on unescaped dots:<br/>['user.name'], ['user', 'name']"]
    
    SPLIT --> TRY["Try longest prefix match"]
    TRY --> CHECK1["Check 'user' in fields_map"]
    CHECK1 --> |Found| RETURN2["Return (field, 'name')"]
    CHECK1 --> |Not found| DEFAULT["Try default JSON fields"]
    
    DEFAULT --> RETURN3["Return (default_json_field, 'user.name')"]
    DEFAULT --> |No defaults| ERR["FieldDoesNotExist error"]
```

**locate_splitting_dots Algorithm:**

The function [src/schema/schema.rs:253-276]() identifies positions of unescaped dots:
```
Input: "a\.b.c.d"
Escaped state tracking:
  'a' → '\' → '.' (escaped, skip) → 'b' → '.' (split at pos 4) → 'c' → '.' (split at pos 6) → 'd'
Output: [4, 6]
```

**Sources:** [src/schema/schema.rs:253-345]()

---

## Schema Usage in Indexing

During indexing, `SegmentWriter` uses the schema to determine how to process each field in a document.

### Indexing Dispatch Flow

```mermaid
graph TB
    DOC["Document"] --> SW["SegmentWriter::add_document()"]
    SW --> ITER["Iterate fields in doc"]
    
    ITER --> GETENTRY["schema.get_field_entry(field)"]
    GETENTRY --> CHECK["field_entry.is_indexed()?"]
    CHECK --> |No| SKIP["Skip field"]
    CHECK --> |Yes| MATCH["Match field_entry.field_type()"]
    
    MATCH --> TEXT["FieldType::Str"]
    MATCH --> NUMERIC["FieldType::U64/I64/F64/Bool"]
    MATCH --> DATE["FieldType::Date"]
    MATCH --> FACET["FieldType::Facet"]
    MATCH --> JSON["FieldType::JsonObject"]
    MATCH --> BYTES["FieldType::Bytes"]
    MATCH --> IP["FieldType::IpAddr"]
    
    TEXT --> TOKENIZE["per_field_text_analyzers[field_id]<br/>.token_stream(text)"]
    TOKENIZE --> POSTWRITE["postings_writer.index_text()"]
    
    NUMERIC --> TERM["term_buffer.set_u64(val)"]
    TERM --> SUB["postings_writer.subscribe(doc_id, 0, term, ctx)"]
    
    JSON --> JSONINDEX["index_json_value(doc_id, json_value, ...)"]
```

**Key Points:**
- Schema determines which `PostingsWriter` is used per field type
- Text fields retrieve their tokenizer from `per_field_text_analyzers` (populated from schema in constructor)
- JSON fields recursively index nested values with path prefixes
- Fieldnorms are recorded only if `field_entry.has_fieldnorms()` is true

**Sources:** [src/indexer/segment_writer.rs:73-119](), [src/indexer/segment_writer.rs:147-361]()

### Term Creation During Indexing

The `IndexingTerm` (alias for `Term`) is reused for efficiency:

```mermaid
sequenceDiagram
    participant SW as SegmentWriter
    participant TB as term_buffer (IndexingTerm)
    participant PW as PostingsWriter
    participant CTX as IndexingContext
    
    SW->>TB: clear_with_field(field)
    Note over TB: Sets field, clears value,<br/>keeps type code
    
    alt Text Field
        SW->>TB: append_bytes(token.text)
        Note over TB: Grows serialized_value_bytes
    else Numeric Field
        SW->>TB: set_u64(val) / set_i64(val)
        Note over TB: Overwrites value bytes
    else JSON Field
        SW->>TB: append JSON path bytes
        SW->>TB: append nested type + value
    end
    
    SW->>PW: subscribe(doc_id, pos, term_buffer, ctx)
    PW->>CTX: term_index.mutate_or_create(term.serialized_term(), ...)
    Note over CTX: Stores term in MemoryArena
```

**Sources:** [src/indexer/indexing_term.rs](), [src/indexer/segment_writer.rs:174-341]()

---

## Schema Usage in Query Parsing

The `QueryParser` uses the schema to validate fields, determine types, and generate appropriate `Term` objects for queries.

### Query Field Resolution

```mermaid
graph TB
    QUERY["Query: 'title:hello'"] --> PARSE["QueryParser::parse_query()"]
    PARSE --> LITERAL["UserInputLiteral { field_name: 'title', phrase: 'hello' }"]
    
    LITERAL --> TRIPLET["compute_path_triplets_for_literal()"]
    TRIPLET --> SPLIT["schema.split_full_path('title')"]
    SPLIT --> FOUND["Found: (title_field, '')"]
    
    FOUND --> LEAF["compute_logical_ast_for_leaf(field, '', 'hello', ...)"]
    LEAF --> ENTRY["schema.get_field_entry(field)"]
    ENTRY --> TYPE["Match field_entry.field_type()"]
    
    TYPE --> STRTYPE["FieldType::Str"]
    TYPE --> U64TYPE["FieldType::U64"]
    TYPE --> JSONTYPE["FieldType::JsonObject"]
    
    STRTYPE --> TOK["Get tokenizer from tokenizer_manager"]
    TOK --> TOKENIZE["text_analyzer.token_stream('hello')"]
    TOKENIZE --> TERMS["Generate Term objects"]
    TERMS --> LITERAL1["LogicalLiteral::Term(term)"]
    
    U64TYPE --> PARSENUM["u64::from_str('hello')?"]
    PARSENUM --> |Error| ERR["QueryParserError::ExpectedInt"]
    PARSENUM --> |Ok| TERM["Term::from_field_u64(field, val)"]
```

**Type Validation:**

The query parser enforces type constraints:
- Numeric fields: Must parse as valid u64/i64/f64
- Date fields: Must parse as RFC3339
- IP fields: Must parse as valid IP address
- Boolean fields: Must parse as true/false
- Text fields: Any string accepted (tokenized if indexed)

**Sources:** [src/query/query_parser/query_parser.rs:429-628]()

### Boundary Term Generation for Range Queries

Range queries (`field:[a TO b]`) create boundary terms:

```mermaid
graph LR
    RANGE["RangeQuery: count:[10 TO 100]"] --> LOWER["compute_boundary_term(field, '', '10')"]
    RANGE --> UPPER["compute_boundary_term(field, '', '100')"]
    
    LOWER --> CHECKTYPE["schema.get_field_entry(field).field_type()"]
    CHECKTYPE --> U64["FieldType::U64"]
    U64 --> PARSE["u64::from_str('10') = 10"]
    PARSE --> TERM1["Term::from_field_u64(field, 10)"]
    
    UPPER --> TERM2["Term::from_field_u64(field, 100)"]
    
    TERM1 --> RQ["RangeQuery::new(Bound::Included(term1), Bound::Excluded(term2))"]
    TERM2 --> RQ
```

**Sources:** [src/query/query_parser/query_parser.rs:429-528]()

---

## Field Type Methods

The `FieldType` enum provides query methods for indexing options:

| Method | Returns | Description |
|--------|---------|-------------|
| `value_type()` | `Type` | Returns the underlying value type |
| `is_indexed()` | `bool` | Whether field appears in inverted index |
| `is_stored()` | `bool` | Whether field appears in document store |
| `is_fast()` | `bool` | Whether field has fast field (columnar) |
| `has_fieldnorms()` | `bool` | Whether field norms are computed |
| `index_record_option()` | `Option<IndexRecordOption>` | Returns indexing level for text fields |

**Usage Example from SegmentWriter:**

```rust
let field_entry = schema.get_field_entry(field);
if !field_entry.is_indexed() {
    continue; // Skip non-indexed fields
}
match field_entry.field_type() {
    FieldType::Str(text_options) => {
        let text_indexing = text_options.get_indexing_options()?;
        let tokenizer = tokenizer_manager.get(text_indexing.tokenizer())?;
        // ... tokenize and index
    }
    FieldType::U64(_) => {
        term_buffer.set_u64(value);
        postings_writer.subscribe(doc_id, 0, term_buffer, ctx);
    }
    // ...
}
```

**Sources:** [src/schema/field_type.rs:194-352](), [src/indexer/segment_writer.rs:176-341]()

---

## JSON Field Handling

JSON fields require special handling due to their dynamic schema.

### JSON Path Construction

```mermaid
graph TB
    JSON["JSON: {\"user\": {\"age\": 30}}"] --> FIELD["json_field"]
    
    FIELD --> PATH["JsonPathWriter"]
    PATH --> PUSH1["push('user')"]
    PUSH1 --> PUSH2["push('age')"]
    PUSH2 --> END["set_end()"]
    
    END --> BYTES["as_str() → 'user\x01age\x01\x00'"]
    
    BYTES --> TERM["Term::from_field_json_path(field, 'user.age', expand_dots)"]
    TERM --> APPEND["append_type_and_fast_value(30i64)"]
    
    APPEND --> FINAL["Final Term:<br/>[field][j][user\x01age\x01][\x00][i][30_as_be_bytes]"]
```

**Dynamic Type Handling:**

JSON values are indexed with their runtime type:
- String → `Type::Str`
- Number (integer) → `Type::I64`
- Number (float) → `Type::F64`
- Boolean → `Type::Bool`
- Array → Each element indexed separately with same path
- Object → Recursively processed with extended path

**Sources:** [src/json_utils.rs](), [src/indexer/segment_writer.rs:305-326](), [src/schema/term.rs:70-113]()

### JSON Fast Fields

When a JSON field has `fast: true`, the columnar store automatically detects types and creates appropriate columns:

- Path `"user.age"` with i64 values → Column `"json_field.user.age"` of type `ColumnType::I64`
- Path `"user.name"` with string values → Column `"json_field.user.name"` of type `ColumnType::Str`

Multiple types at the same path create multiple columns with type suffixes.

**Sources:** [src/fastfield/writer.rs](), [columnar crate]()

---

## Summary

The schema and data model system provides:

1. **Schema Definition:** Immutable schema built via `SchemaBuilder`, containing `FieldEntry` objects that define field names, types, and options

2. **Type System:** Separation between `Type` (value type) and `FieldType` (configuration), enabling flexible indexing strategies

3. **Term Serialization:** Terms serialize field values with type tags, ensuring lexicographical ordering matches natural ordering for efficient range queries

4. **Field Options:** Fine-grained control via `INDEXED`, `STORED`, `FAST` flags and type-specific options like `IndexRecordOption` for text fields

5. **JSON Support:** Dynamic schema for JSON fields with path-based indexing and type detection

6. **Integration Points:** Schema governs both indexing (`SegmentWriter`) and querying (`QueryParser`), ensuring type safety and proper term generation

**Key Files:**
- [src/schema/schema.rs:1-413]() - Schema and SchemaBuilder
- [src/schema/term.rs:1-574]() - Term and ValueBytes
- [src/schema/field_type.rs:1-600]() - Type and FieldType enums
- [src/schema/field_entry.rs:1-135]() - FieldEntry
- [src/schema/text_options.rs:1-437]() - Text field configuration
- [src/indexer/segment_writer.rs:147-361]() - Schema usage in indexing
- [src/query/query_parser/query_parser.rs:429-628]() - Schema usage in query parsing

---

