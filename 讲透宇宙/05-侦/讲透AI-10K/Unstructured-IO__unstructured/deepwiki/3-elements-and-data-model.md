<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 3 Elements and Data Model · fetched 2026-11-19 -->

# Elements and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/documents/html_files/example.html](test_unstructured/documents/html_files/example.html)
- [test_unstructured/documents/html_files/example_full_doc.html](test_unstructured/documents/html_files/example_full_doc.html)
- [test_unstructured/documents/html_files/example_with_alternative_text.html](test_unstructured/documents/html_files/example_with_alternative_text.html)
- [test_unstructured/documents/html_files/example_with_inline_fields.html](test_unstructured/documents/html_files/example_with_inline_fields.html)
- [test_unstructured/documents/html_files/three_tables.html](test_unstructured/documents/html_files/three_tables.html)
- [test_unstructured/documents/test_elements.py](test_unstructured/documents/test_elements.py)
- [test_unstructured/documents/unstructured_json_output/three_tables.json](test_unstructured/documents/unstructured_json_output/three_tables.json)
- [unstructured/documents/elements.py](unstructured/documents/elements.py)
- [unstructured/documents/mappings.py](unstructured/documents/mappings.py)

</details>



## Purpose and Scope

This document describes the element representation system in Unstructured, which defines how document components are structured and represented after partitioning. Elements are the fundamental output data structure produced by all partitioning operations.

**Scope:**
- Element class hierarchy and type system
- ElementMetadata structure and dynamic field system
- Serialization/deserialization mechanisms
- Element ID generation and management

**Related Pages:**
- For how elements are created during partitioning, see [Core Partitioning System](#2)
- For the full list of concrete classes, see [Element Type Hierarchy](#3.1)
- For the dynamic metadata structure, see [Metadata System](#3.2)
- For persistence and ID details, see [Serialization and ID Management](#3.3)

---

## Element Class Hierarchy

The element system uses a multi-level inheritance hierarchy where all document components derive from the abstract `Element` base class. The hierarchy provides two intermediate classes—`Text` and `CheckBox`—with most concrete element types inheriting from `Text`.

### Class Structure Diagram

```mermaid
graph TB
    Element["Element<br/>(Abstract Base)<br/>unstructured/documents/elements.py:662"]
    
    Text["Text<br/>Base for text elements<br/>unstructured/documents/elements.py:807"]
    CheckBox["CheckBox<br/>Form checkboxes<br/>unstructured/documents/elements.py:763"]
    
    Title["Title<br/>category='Title'<br/>unstructured/documents/elements.py:909"]
    NarrativeText["NarrativeText<br/>category='NarrativeText'<br/>unstructured/documents/elements.py:896"]
    ListItem["ListItem<br/>category='ListItem'<br/>unstructured/documents/elements.py:903"]
    Table["Table<br/>category='Table'<br/>unstructured/documents/elements.py:939"]
    Image["Image<br/>category='Image'<br/>unstructured/documents/elements.py:927"]
    Header["Header<br/>category='Header'<br/>unstructured/documents/elements.py:951"]
    Footer["Footer<br/>category='Footer'<br/>unstructured/documents/elements.py:957"]
    FigureCaption["FigureCaption<br/>category='FigureCaption'<br/>unstructured/documents/elements.py:890"]
    CompositeElement["CompositeElement<br/>category='CompositeElement'<br/>Created by chunking<br/>unstructured/documents/elements.py:879"]
    Formula["Formula<br/>category='Formula'<br/>unstructured/documents/elements.py:873"]
    
    PageBreak["PageBreak"]
    CodeSnippet["CodeSnippet"]
    Address["Address"]
    EmailAddress["EmailAddress"]
    PageNumber["PageNumber"]
    FormKeysValues["FormKeysValues"]
    DocumentData["DocumentData"]
    
    Element --> Text
    Element --> CheckBox
    
    Text --> Title
    Text --> NarrativeText
    Text --> ListItem
    Text --> Table
    Text --> Image
    Text --> Header
    Text --> Footer
    Text --> FigureCaption
    Text --> CompositeElement
    Text --> Formula
    Text --> PageBreak
    Text --> CodeSnippet
    Text --> Address
    Text --> EmailAddress
    Text --> PageNumber
    Text --> FormKeysValues
    Text --> DocumentData
```

**Sources:** [unstructured/documents/elements.py:662-987]()

### Element Base Class

The `Element` class ([unstructured/documents/elements.py:662-761]()) defines the core behavior for all element types:

**Key Attributes:**
- `text`: String content (defaults to empty string even when not defined) [unstructured/documents/elements.py:679-680]()
- `category`: String identifier (e.g., "Title", "NarrativeText") [unstructured/documents/elements.py:674-674]()
- `_element_id`: Lazily-generated unique identifier [unstructured/documents/elements.py:748-752]()
- `metadata`: `ElementMetadata` instance containing all metadata fields [unstructured/documents/elements.py:682-682]()

**Key Behaviors:**
1. **Lazy ID Generation**: IDs are generated as UUIDs on first access [unstructured/documents/elements.py:748-752]()
2. **Coordinate Conversion**: Can convert spatial coordinates between coordinate systems using `convert_coordinates_to_new_system` [unstructured/documents/elements.py:711-731]()
3. **Hash ID Conversion**: Can convert UUID to deterministic hash-based ID via `id_to_hash()` [unstructured/documents/elements.py:733-746]()
4. **Serialization**: Provides `to_dict()` method for JSON-compatible representation [unstructured/documents/elements.py:684-696]()

**Sources:** [unstructured/documents/elements.py:662-761]()

### Text Element Class

The `Text` class ([unstructured/documents/elements.py:807-871]()) extends `Element` and serves as the base for most concrete element types:

**Additional Attributes:**
- `text`: Required string parameter (overrides base class default) [unstructured/documents/elements.py:815-815]()
- `embeddings`: Optional list of float values for vector embeddings [unstructured/documents/elements.py:816-816]()

**Key Methods:**
- `apply(*cleaners)`: Applies text cleaning functions in sequence [unstructured/documents/elements.py:851-863]()

For a deep dive into the specific subclasses and their semantic meanings, see [Element Type Hierarchy](#3.1).

**Sources:** [unstructured/documents/elements.py:807-871](), [test_unstructured/documents/test_elements.py:77-89]()

---

## Metadata System

The metadata system uses a fully dynamic design that supports both predefined "known" fields and arbitrary user-defined fields.

### ElementMetadata Architecture

```mermaid
graph LR
    subgraph "ElementMetadata Design"
        ElementMetadata["ElementMetadata<br/>Fully dynamic fields<br/>unstructured/documents/elements.py:149"]
        KnownFields["Known Fields<br/>Declared at class level<br/>Type-checked"]
        AdHocFields["Ad-Hoc Fields<br/>User-defined<br/>No type checking"]
        
        ElementMetadata --> KnownFields
        ElementMetadata --> AdHocFields
    end
    
    subgraph "Sub-Object Metadata"
        CoordinatesMetadata["CoordinatesMetadata<br/>Spatial information<br/>unstructured/documents/elements.py:54"]
        DataSourceMetadata["DataSourceMetadata<br/>Provenance<br/>unstructured/documents/elements.py:30"]
        
        Points["points: tuple[tuple[float, float], ...]"]
        System["system: CoordinateSystem"]
        
        URL["url: str"]
        Version["version: str"]
        Dates["date_created/modified/processed"]
        
        CoordinatesMetadata --> Points
        CoordinatesMetadata --> System
        
        DataSourceMetadata --> URL
        DataSourceMetadata --> Version
        DataSourceMetadata --> Dates
    end
    
    ElementMetadata -.contains.-> CoordinatesMetadata
    ElementMetadata -.contains.-> DataSourceMetadata
```

**Sources:** [unstructured/documents/elements.py:30-450]()

### ElementMetadata Class

The `ElementMetadata` class ([unstructured/documents/elements.py:149-450]()) implements a fully dynamic field system. Unlike traditional dataclasses, it:

1. **Only stores non-None values**: Setting a field to `None` removes it from `__dict__` [unstructured/documents/elements.py:318-326]()
2. **Supports known and ad-hoc fields**: Known fields get type-checking support, ad-hoc fields are preserved [unstructured/documents/elements.py:162-301]()
3. **Consolidation**: Uses `ConsolidationStrategy` to define how fields merge during chunking [unstructured/documents/elements.py:452-524]()

For details on available fields, coordinate systems, and consolidation rules, see [Metadata System](#3.2).

**Sources:** [unstructured/documents/elements.py:149-301](), [unstructured/documents/elements.py:452-524]()

---

## Serialization and Deserialization

The serialization system converts elements to and from various representations, with JSON being the primary interchange format.

### Serialization Pipeline

```mermaid
graph LR
    Elements["list[Element]<br/>In-memory objects"]
    
    ToDict["elements_to_dicts()<br/>unstructured/staging/base.py:138"]
    ElementDicts["list[dict]<br/>Element dicts"]
    
    ToJSON["elements_to_json()<br/>unstructured/staging/base.py:211"]
    ToCSV["convert_to_csv()<br/>unstructured/staging/base.py:382"]
    ToDF["convert_to_dataframe()<br/>unstructured/staging/base.py:458"]
    ToBase64["elements_to_base64_gzipped_json()<br/>unstructured/staging/base.py:116"]
    ToMD["elements_to_md()<br/>unstructured/staging/base.py:170"]
    
    JSONStr["JSON string"]
    CSVStr["CSV string"]
    DataFrame["pd.DataFrame"]
    Base64Str["Base64 gzipped JSON"]
    MDStr["Markdown string"]
    
    Elements --> ToDict
    ToDict --> ElementDicts
    
    ElementDicts --> ToJSON
    ElementDicts --> ToCSV
    ElementDicts --> ToDF
    ElementDicts --> ToBase64
    Elements --> ToMD
    
    ToJSON --> JSONStr
    ToCSV --> CSVStr
    ToDF --> DataFrame
    ToBase64 --> Base64Str
    ToMD --> MDStr
```

**Sources:** [unstructured/staging/base.py:103-458]()

### Core Serialization and ID Management

The repository maintains a dual ID system:
- **UUIDs**: Randomly assigned upon element creation [unstructured/documents/elements.py:748-752]()
- **Hash IDs**: Deterministic IDs calculated from element content and context via `assign_and_map_hash_ids` [unstructured/documents/elements.py:529-561]()

For full details on staging functions and ID management logic, see [Serialization and ID Management](#3.3).

**Sources:** [unstructured/documents/elements.py:529-561](), [unstructured/staging/base.py:70-140]()

---

## Element Equality and Comparison

Element equality is based on content, not identity.

**Text Element Equality** ([unstructured/documents/elements.py:832-842]()): Compares `text`, `metadata.coordinates`, `category`, and `embeddings`.

**ElementMetadata Equality** ([unstructured/documents/elements.py:302-310]()): Compares all populated fields except debug fields (those listed in `DEBUG_FIELD_NAMES`).

**Sources:** [unstructured/documents/elements.py:302-310](), [unstructured/documents/elements.py:832-842]()

---

## Summary Table: Key Classes and Functions

| Component | Location | Purpose |
|-----------|----------|---------|
| `Element` | [unstructured/documents/elements.py:662]() | Abstract base class for all elements |
| `Text` | [unstructured/documents/elements.py:807]() | Base class for text-containing elements |
| `ElementMetadata` | [unstructured/documents/elements.py:149]() | Dynamic metadata container |
| `CoordinatesMetadata` | [unstructured/documents/elements.py:54]() | Spatial bounding box information |
| `DataSourceMetadata` | [unstructured/documents/elements.py:30]() | Document provenance information |
| `elements_to_dicts()` | [unstructured/staging/base.py:138]() | Serialize elements to dicts |
| `elements_from_dicts()` | [unstructured/staging/base.py:70]() | Deserialize dicts to elements |

**Sources:** [unstructured/documents/elements.py](), [unstructured/staging/base.py]()

---

