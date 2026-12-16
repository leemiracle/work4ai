<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-layout · page 3 Document Processing Pipeline · fetched 2026-11-22 -->

# Document Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spacy_layout/layout.py](spacy_layout/layout.py)
- [tests/test_general.py](tests/test_general.py)

</details>



This document provides a technical overview of how documents flow through the spaCy-layout system, from input formats like PDFs and Word documents to processed spaCy Doc objects enhanced with layout information. It covers the key components, processing stages, and data transformations that occur throughout the pipeline.

For information about the main spaCyLayout class API, see [spaCyLayout Class](#2.1). For details on layout data structures, see [Layout Data Structures](#2.2).

## Pipeline Architecture

The document processing pipeline consists of a chain of components that transform raw documents into structured spaCy Doc objects with layout information:

```mermaid
flowchart LR
    Input["Input Document\n(PDF/Word/etc.)"] --> Docling["DocumentConverter\nconvert()"]
    Docling --> DoclingDoc["DoclingDocument"]
    DoclingDoc --> ResultToDoc["_result_to_doc()"]
    ResultToDoc --> TextsToDoc["_texts_to_doc()"]
    SpacyNLP["spaCy NLP Object"] --> TextsToDoc
    TextsToDoc --> Doc["spaCy Doc\nwith Layout Info"]
```

Sources: [spacy_layout/layout.py:82-89](), [spacy_layout/layout.py:132-161]()

## Data Flow and Transformations

The pipeline processes documents through several stages of transformation:

```mermaid
flowchart TD
    subgraph "Input Handling"
        InputSource["Source\n(Path, bytes, DoclingDocument)"]
        GetSource["_get_source()"]
        ConvertDoc["converter.convert()"]
    end
    
    subgraph "DoclingDocument Processing"
        ResultToDoc["_result_to_doc()"]
        ExtractPages["Extract page information"]
        ExtractItems["Extract text & table items"]
        IterateItems["Iterate over document tree"]
    end
    
    subgraph "spaCy Doc Creation"
        TextsToDoc["_texts_to_doc()"]
        Tokenize["Tokenize with spaCy nlp"]
        CreateDoc["Create Doc with words and spaces"]
        CreateSpans["Create layout Spans"]
        SetExtensions["Set extension attributes"]
    end
    
    InputSource --> GetSource
    GetSource --> ConvertDoc
    ConvertDoc --> ResultToDoc
    
    ResultToDoc --> ExtractPages
    ResultToDoc --> ExtractItems
    ResultToDoc --> IterateItems
    IterateItems --> TextsToDoc
    
    TextsToDoc --> Tokenize
    Tokenize --> CreateDoc
    CreateDoc --> CreateSpans
    CreateSpans --> SetExtensions
```

Sources: [spacy_layout/layout.py:127-197]()

## Code to Pipeline Component Mapping

This diagram maps the conceptual pipeline components to their implementation in code:

```mermaid
classDiagram
    class spaCyLayout {
        +__init__(nlp, separator, attrs, headings, display_table, docling_options)
        +__call__(source): Doc
        +pipe(sources, as_tuples): Iterator[Doc]
        -_result_to_doc(document): Doc
        -_texts_to_doc(inputs, pages): Doc
        -_get_source(source): source
        -_get_span_layout(item, pages): SpanLayout
    }
    
    class DocumentConverter {
        +convert(source): DocumentConversionResult
        +convert_all(sources): Iterator[DocumentConversionResult]
    }
    
    class DoclingDocument {
        +texts: list[DoclingItem]
        +tables: list[DoclingItem]
        +pages: dict
        +iterate_items()
        +export_to_markdown(): str
    }
    
    class Doc {
        +spans["layout"]: SpanGroup
        +_.layout: DocLayout
        +_.pages: List[Tuple[PageLayout, List[Span]]]
        +_.tables: List[Span]
        +_.markdown: str
    }
    
    spaCyLayout --> DocumentConverter: "uses"
    DocumentConverter --> DoclingDocument: "creates"
    spaCyLayout --> DoclingDocument: "processes"
    spaCyLayout --> Doc: "produces"
```

Sources: [spacy_layout/layout.py:43-81](), [README.md:121-145]()

## Processing Sequence

The detailed sequence of operations when processing a document:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Layout as "spaCyLayout"
    participant DC as "DocumentConverter"
    participant SpaCy as "spaCy NLP"
    
    User->>Layout: __call__(document_path)
    Layout->>Layout: _get_source(document_path)
    Layout->>DC: convert(source)
    DC-->>Layout: Return DoclingDocument
    
    Layout->>Layout: _result_to_doc(document)
    Layout->>Layout: Extract pages information
    Layout->>Layout: Extract text and table items
    Layout->>Layout: Iterate document tree
    
    Layout->>Layout: _texts_to_doc(inputs, pages)
    Layout->>SpaCy: nlp.pipe(text fragments)
    SpaCy-->>Layout: Return tokenized text fragments
    Layout->>Layout: Create Doc with words and spaces
    Layout->>Layout: Create Spans with layout info
    Layout->>Layout: Set extension attributes
    
    Layout-->>User: Return Doc with layout info
```

Sources: [spacy_layout/layout.py:82-89](), [spacy_layout/layout.py:132-161](), [spacy_layout/layout.py:163-197]()

## Key Transformation Methods

The pipeline's core transformation methods:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__call__(source)` | Entry point for processing a single document | Converts source to DoclingDocument, calls `_result_to_doc` |
| `pipe(sources, as_tuples)` | Process multiple documents efficiently | Handles both simple sources and (source, context) tuples |
| `_get_source(source)` | Normalize document source | Converts bytes to DocumentStream if needed |
| `_result_to_doc(document)` | Convert DoclingDocument to spaCy Doc | Extracts pages, text and table items, builds inputs list |
| `_texts_to_doc(inputs, pages)` | Create Doc from text fragments | Tokenizes texts, creates Doc and layout Spans |
| `_get_span_layout(item, pages)` | Extract layout information | Creates SpanLayout with bounding box info |

Sources: [spacy_layout/layout.py:82-126](), [spacy_layout/layout.py:132-210]()

## Table Processing

Tables receive special handling in the pipeline:

```mermaid
flowchart TD
    subgraph "Table Detection"
        DocItem["DoclingItem"]
        CheckLabel["Check if label\nin TABLE_ITEM_LABELS"]
    end
    
    subgraph "Table Text Representation"
        RenderTable["Generate text representation"]
        CustomDisplay["Custom display_table function"]
        DefaultDisplay["Default TABLE_PLACEHOLDER"]
    end
    
    subgraph "Table Data Extraction"
        ExtractData["Extract DataFrame"]
        SetSpanData["Set span._.data"]
    end
    
    DocItem --> CheckLabel
    CheckLabel -->|"Yes"| RenderTable
    RenderTable --> CustomDisplay
    RenderTable --> DefaultDisplay
    CheckLabel -->|"Yes"| ExtractData
    ExtractData --> SetSpanData
```

Key aspects of table processing:
- Tables are identified by labels `TABLE` or `DOCUMENT_INDEX` ([spacy_layout/layout.py:33-34]())
- Tables can be rendered as text using a custom `display_table` function or the default placeholder `TABLE`
- Table data is extracted as pandas DataFrames and stored in the `Span._.data` extension attribute
- Tables can be accessed through `Doc._.tables` which returns all table spans

Sources: [spacy_layout/layout.py:152-157](), [spacy_layout/layout.py:192-193](), [spacy_layout/layout.py:230-236]()

## Document Serialization

After processing, documents can be serialized for efficient storage and later use:

```mermaid
flowchart LR
    subgraph "Registration"
        RegisterEncoders["Register custom encoders"]
        RegisterDecoders["Register custom decoders"]
    end
    
    subgraph "Serialization"
        CreateDocBin["Create DocBin\nwith store_user_data=True"]
        AddDocs["Add Docs to DocBin"]
        SaveToDisk["Save to disk"]
    end
    
    subgraph "Deserialization"
        InitSpacyLayout["Initialize spaCyLayout\nto register extensions"]
        LoadDocBin["Load DocBin from disk"]
        GetDocs["Get Docs from DocBin"]
    end
    
    RegisterEncoders --> RegisterDecoders
    RegisterDecoders --> CreateDocBin
    CreateDocBin --> AddDocs
    AddDocs --> SaveToDisk
    
    SaveToDisk --> InitSpacyLayout
    InitSpacyLayout --> LoadDocBin
    LoadDocBin --> GetDocs
```

Important serialization details:
- Custom encoders and decoders are registered for layout types and DataFrames
- When deserializing, you need to initialize a `spaCyLayout` object to register the extension attributes
- The `store_user_data=True` parameter is crucial for preserving layout information

Sources: [spacy_layout/layout.py:36-40](), [README.md:100-118]()

## Practical Usage

The Document Processing Pipeline is typically used through the `spaCyLayout` class:

```python
# Initialize
nlp = spacy.blank("en")
layout = spaCyLayout(nlp)

# Process a single document
doc = layout("./document.pdf")

# Process multiple documents
docs = layout.pipe(["one.pdf", "two.pdf", "three.pdf"])

# Process with context
for doc, context in layout.pipe([("one.pdf", {"id": 1}), ("two.pdf", {"id": 2})], as_tuples=True):
    print(f"Document {context['id']} has {len(doc._.tables)} tables")
```

Sources: [README.md:27-64](), [tests/test_general.py:71-83]()

---

