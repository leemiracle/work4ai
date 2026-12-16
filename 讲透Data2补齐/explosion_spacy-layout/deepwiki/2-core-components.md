<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-layout · page 2 Core Components · fetched 2026-11-22 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spacy_layout/layout.py](spacy_layout/layout.py)
- [spacy_layout/types.py](spacy_layout/types.py)

</details>



This page provides an overview of the main components that make up the spaCy-layout system. These components work together to enable the processing of structured documents like PDFs and Word files within the spaCy ecosystem. For detailed information about specific components, see [spaCyLayout Class](#2.1), [Layout Data Structures](#2.2), and [Serialization & Utilities](#2.3).

## System Architecture Overview

The spaCy-layout system comprises several core components that work together to process structured documents and integrate them with spaCy's NLP capabilities.

```mermaid
graph TD
    subgraph "Core Components"
        SpacyLayout["spaCyLayout Class"]
        DataStructures["Layout Data Structures"]
        SpanExtensions["Custom Span Extensions"]
        DocExtensions["Custom Doc Extensions"]
        Utils["Utilities"]
    end
    
    SpacyLayout -->|"creates"| DataStructures
    SpacyLayout -->|"registers"| SpanExtensions
    SpacyLayout -->|"registers"| DocExtensions
    SpacyLayout -->|"uses"| Utils
    
    subgraph "Layout Data Structures"
        DocLayout["DocLayout"]
        PageLayout["PageLayout"]
        SpanLayout["SpanLayout"]
    end
    
    DataStructures -->|"contains"| DocLayout
    DocLayout -->|"contains"| PageLayout
    DataStructures -->|"contains"| SpanLayout
```

Sources: [spacy_layout/layout.py:43-81](). [spacy_layout/types.py:13-62]().

## The spaCyLayout Class

The `spaCyLayout` class serves as the primary interface for users. It processes documents, extracts layout information, and creates spaCy `Doc` objects with layout information.

```mermaid
classDiagram
    class spaCyLayout {
        +nlp: Language
        +sep: str
        +attrs: Attrs
        +headings: list[str]
        +display_table: Callable|str
        +converter: DocumentConverter
        +__init__(nlp, separator, attrs, headings, display_table, docling_options)
        +__call__(source): Doc
        +pipe(sources, as_tuples): Iterator[Doc]
        +_result_to_doc(document): Doc
        +_texts_to_doc(inputs, pages): Doc
        +get_pages(doc): list[tuple[PageLayout, list[Span]]]
        +get_heading(span): Span
        +get_tables(doc): list[Span]
    }
```

The `spaCyLayout` class initializes with a spaCy language model (`nlp`) and several optional parameters to customize behavior. Its key responsibilities include:

1. Converting documents (PDF, Word, etc.) to structured formats via Docling
2. Creating spaCy `Doc` objects with layout information
3. Registering and managing custom extension attributes
4. Providing utility methods to access document structure (pages, headings, tables)

Sources: [spacy_layout/layout.py:43-236]().

## Layout Data Structures

The spaCy-layout system uses three main data structures to represent document layout information:

```mermaid
classDiagram
    class DocLayout {
        +pages: list[PageLayout]
        +from_dict(dict): DocLayout
    }
    
    class PageLayout {
        +page_no: int
        +width: float
        +height: float
        +from_dict(dict): PageLayout
    }
    
    class SpanLayout {
        +x: float
        +y: float
        +width: float
        +height: float
        +page_no: int
        +from_dict(dict): SpanLayout
    }
    
    DocLayout "1" --> "*" PageLayout: contains
```

These data structures hold the layout information for documents, pages, and text spans:

- `DocLayout`: Represents the layout information for an entire document, containing a list of page layouts.
- `PageLayout`: Represents the layout information for a single page, including dimensions and page number.
- `SpanLayout`: Represents the layout information for a text span, including its position and size.

Sources: [spacy_layout/types.py:27-62]().

## Custom Extension Attributes

spaCy-layout extends spaCy's `Doc` and `Span` objects with custom extension attributes to store layout information.

| Object | Extension Attribute | Type | Description |
|--------|---------------------|------|-------------|
| `Doc`  | `doc._.layout`      | `DocLayout` | Layout features of the document |
| `Doc`  | `doc._.pages`       | `list[tuple[PageLayout, list[Span]]]` | Pages in the document and the spans they contain |
| `Doc`  | `doc._.tables`      | `list[Span]` | All tables in the document |
| `Doc`  | `doc._.markdown`    | `str` | Markdown representation of the document |
| `Span` | `span._.layout`     | `SpanLayout` | Layout features of a span |
| `Span` | `span._.heading`    | `Span` | Closest heading to a span |
| `Span` | `span._.data`       | `pandas.DataFrame` | The extracted data for table spans |

These extension attributes are registered when a `spaCyLayout` object is initialized:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant SL as "spaCyLayout"
    participant SpaCy as "spaCy Extensions"
    
    User->>SL: __init__(nlp, ...)
    SL->>SpaCy: Doc.set_extension("layout", ...)
    SL->>SpaCy: Doc.set_extension("pages", ...)
    SL->>SpaCy: Doc.set_extension("tables", ...)
    SL->>SpaCy: Doc.set_extension("markdown", ...)
    SL->>SpaCy: Span.set_extension("layout", ...)
    SL->>SpaCy: Span.set_extension("data", ...)
    SL->>SpaCy: Span.set_extension("heading", ...)
```

Sources: [spacy_layout/layout.py:73-80]().

## Document Processing Flow

The document processing flow in spaCy-layout involves multiple steps to convert a document from its source format to a spaCy `Doc` object with layout information.

```mermaid
flowchart TD
    Input["Input Document<br>(PDF/Word)"] --> Converter["DocumentConverter<br>(from Docling)"]
    Converter --> DoclingDoc["DoclingDocument"]
    DoclingDoc --> ResultToDoc["_result_to_doc()<br>Extract text and tables"]
    ResultToDoc --> TextsToDoc["_texts_to_doc()<br>Create spaCy Doc"]
    TextsToDoc --> TokenizeText["Tokenize with spaCy nlp"]
    TokenizeText --> CreateDoc["Create Doc object"]
    CreateDoc --> AddSpans["Add layout spans"]
    AddSpans --> AddExtensions["Add extension attributes"]
    AddExtensions --> ReturnDoc["Return Doc with layout"]
```

The key methods involved in this process are:

1. `__call__`: Process a single document source
2. `pipe`: Process multiple document sources
3. `_result_to_doc`: Convert a DoclingDocument to a spaCy Doc
4. `_texts_to_doc`: Create a spaCy Doc from text segments with layout information

Sources: [spacy_layout/layout.py:82-197]().

## Accessing Document Structure

The `spaCyLayout` class provides several methods to access the structured information in processed documents:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Doc as "spaCy Doc"
    participant SL as "spaCyLayout"
    
    User->>Doc: doc._.pages
    Doc->>SL: get_pages(doc)
    SL-->>Doc: list[tuple[PageLayout, list[Span]]]
    Doc-->>User: Pages with their spans
    
    User->>Doc: doc._.tables
    Doc->>SL: get_tables(doc)
    SL-->>Doc: list[Span]
    Doc-->>User: Table spans
    
    User->>Doc: span._.heading
    Doc->>SL: get_heading(span)
    SL-->>Doc: Span
    Doc-->>User: Heading span
```

These methods provide convenient access to:

- Pages and their contained spans
- Tables in the document
- Headings associated with spans

Sources: [spacy_layout/layout.py:211-236]().

## Integration with spaCy

spaCy-layout integrates with spaCy by:

1. Using a spaCy language model for tokenization
2. Extending spaCy's Doc and Span objects with custom attributes
3. Creating a Doc object that can be further processed in a spaCy pipeline

```mermaid
graph TB
    subgraph "User Application"
        App["User Code"]
    end
    
    subgraph "spaCy Pipeline"
        NLP["spaCy nlp object"]
        Tokenizer["Tokenizer"]
        Components["NLP Components<br>(tagger, parser, etc.)"]
    end
    
    subgraph "spaCy-Layout"
        Layout["spaCyLayout"]
        Convert["Document Conversion"]
        Extract["Layout Extraction"]
    end
    
    App -->|"creates"| NLP
    App -->|"creates"| Layout
    Layout -->|"uses for tokenization"| NLP
    
    Layout -->|"contains"| Convert
    Layout -->|"contains"| Extract
    
    App -->|"layout(document)"| Layout
    Layout -->|"returns"| DocWithLayout["Doc with layout"]
    App -->|"nlp(doc_with_layout)"| NLP
    NLP -->|"processes through"| Tokenizer
    Tokenizer -->|"processes through"| Components
    Components -->|"returns"| ProcessedDoc["Processed Doc"]
```

This integration allows users to:
1. Process documents to extract layout information
2. Further analyze the structured text using spaCy's NLP capabilities
3. Combine layout awareness with linguistic features

Sources: [spacy_layout/layout.py:43-81](), [README.md:25-77]().

## Table Processing

spaCy-layout has special handling for tables in documents, converting them to pandas DataFrames and making them accessible through extension attributes.

```mermaid
flowchart LR
    TableItem["Table in Document"] --> Extract["Extract table data"]
    Extract --> DataFrame["pandas.DataFrame"]
    DataFrame --> DisplayTable["Format table display<br>(via display_table)"]
    DisplayTable --> AddToDoc["Add to Doc text"]
    DataFrame --> StoreInSpan["Store in span._.data"]
    StoreInSpan --> AccessTable["Access via doc._.tables"]
```

Table processing allows:
- Extracting tabular data from documents
- Representing tables as pandas DataFrames
- Customizing how tables appear in the document text
- Accessing tables and their data through `doc._.tables`

Sources: [spacy_layout/layout.py:192-193](), [spacy_layout/layout.py:230-236](), [README.md:79-98]().

## Document and Span Relationships

The following diagram illustrates the relationships between spaCy's Doc and Span objects and the custom layout extensions:

```mermaid
classDiagram
    class Doc {
        +text: str
        +spans["layout"]: SpanGroup
        +_.layout: DocLayout
        +_.pages: list[tuple[PageLayout, list[Span]]]
        +_.tables: list[Span]
        +_.markdown: str
    }
    
    class Span {
        +text: str
        +label_: str
        +label: int
        +id: int
        +_.layout: SpanLayout
        +_.heading: Span
        +_.data: DataFrame
    }
    
    class SpanGroup {
        +name: str
        +spans: list[Span]
    }
    
    Doc "1" --> "1" SpanGroup: contains
    SpanGroup "1" --> "*" Span: contains
    Doc "1" --> "1" DocLayout: has
    Span "1" --> "0..1" SpanLayout: has
    Span "0..1" --> "0..1" Span: has heading
```

This structure enables:
- Organizing document content into structured spans
- Accessing layout information for the document and individual spans
- Navigating document structure through relationships between spans
- Processing tables and other specialized content

Sources: [spacy_layout/layout.py:73-80](), [README.md:132-145]().

---

