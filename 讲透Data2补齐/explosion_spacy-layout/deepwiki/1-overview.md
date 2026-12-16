<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-layout · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)

</details>



This document provides an introduction to spaCy-Layout, a plugin that extends spaCy to handle structured documents like PDFs and Word documents. It enables the processing of complex document formats and converting them into structured spaCy `Doc` objects with layout information, making them ready for NLP analysis.

For installation instructions, see [Installation & Setup](#1.1). For basic usage examples, see [Basic Usage](#1.2).

## What is spaCy-Layout?

spaCy-Layout is a plugin that integrates with Docling to bring structured processing of PDFs, Word documents, and other input formats to your spaCy pipeline. It outputs clean, structured data in a text-based format and creates spaCy's familiar `Doc` objects that let you access labeled text spans like sections or headings, and tables with their data converted to a `pandas.DataFrame`.

This workflow makes it easy to apply powerful NLP techniques to your documents, including linguistic analysis, named entity recognition, text classification, and more. It's also well-suited for implementing chunking for RAG (Retrieval Augmented Generation) pipelines.

Sources: [README.md:3-10]()

## Core Architecture

### System Components and Dependencies

The following diagram illustrates the core components of spaCy-Layout and their relationships:

```mermaid
graph TD
    subgraph "User Applications"
        UserApp["UserApp"]
    end
    
    subgraph "spaCy-Layout System"
        SpacyLayout["spaCyLayout class"]
        DocTypes["Layout Types<br>DocLayout/PageLayout/SpanLayout"]
        Utils["Utilities<br>Serialization & Coordinates"]
    end
    
    subgraph "External Dependencies"
        Spacy["spacy"]
        Docling["docling"]
        Pandas["pandas"]
        Srsly["srsly"]
    end
    
    UserApp -->|"Uses"| SpacyLayout
    SpacyLayout -->|"Contains"| DocTypes
    SpacyLayout -->|"Uses"| Utils
    SpacyLayout -->|"Extends"| Spacy
    SpacyLayout -->|"Uses"| Docling
    SpacyLayout -->|"Uses"| Pandas
    Utils -->|"Uses"| Srsly
```

Sources: [README.md:3-10](), [setup.cfg:28-35](), [requirements.txt:1-4]()

### Document Processing Flow

The following diagram shows how documents flow through the spaCy-Layout system:

```mermaid
flowchart LR
    Input["Input Document<br>(PDF/Word/etc.)"] --> Docling["docling.DocumentConverter"]
    Docling --> DoclingDoc["DoclingDocument"]
    DoclingDoc --> SpacyLayout["spacy_layout.spaCyLayout"]
    SpacyNLP["spacy.Language"] --> SpacyLayout
    SpacyLayout --> Doc["spaCy Doc<br>with Layout Info"]
    Doc --> |"Optional"| DocBin["spacy.tokens.DocBin"]
    Doc --> |"NLP Tasks"| Analysis["Further<br>Processing"]
```

Sources: [README.md:25-45](), [README.md:100-119]()

## Core Components

### spaCyLayout Class

The `spaCyLayout` class is the main interface for processing documents. It takes a spaCy `Language` object (`nlp`) and various optional parameters for customization. When called on a document path, it converts the document to a structured format using Docling, then creates a spaCy `Doc` object with layout information.

Key methods include:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `__init__` | Initialize processor | `nlp`, `separator`, `attrs`, `headings`, `display_table`, `docling_options` |
| `__call__` | Process single document | `source` (path, bytes, or DoclingDocument) |
| `pipe` | Process multiple documents | `sources` (iterable of paths/bytes), `as_tuples` |

Sources: [README.md:171-226]()

### Layout Data Structures

The system uses several custom data structures to represent document layout:

```mermaid
classDiagram
    class Doc {
        +text: str
        +spans["layout"]: SpanGroup
        +_.layout: DocLayout
        +_.pages: List[tuple[PageLayout, List[Span]]]
        +_.tables: List[Span]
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
    
    class DocLayout {
        +pages: List[PageLayout]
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
    
    class spaCyLayout {
        +__init__(nlp, separator, attrs, headings, display_table, docling_options)
        +__call__(source): Doc
        +pipe(sources, as_tuples): Iterator[Doc]
    }
    
    spaCyLayout --> Doc: "creates"
    Doc "1" --> "*" Span: "contains"
    Doc "1" --> "1" DocLayout: "has"
    DocLayout "1" --> "*" PageLayout: "contains"
    Span "1" --> "0..1" SpanLayout: "has"
    Span "0..1" --> "0..1" Span: "heading"
```

Sources: [README.md:125-170]()

### Extension Attributes

spaCy-Layout adds custom extension attributes to spaCy's `Doc` and `Span` objects:

#### Doc Extensions

| Attribute | Type | Description |
|-----------|------|-------------|
| `Doc._.layout` | `DocLayout` | Layout features of the document |
| `Doc._.pages` | `list[tuple[PageLayout, list[Span]]]` | Pages and their spans |
| `Doc._.tables` | `list[Span]` | All tables in the document |
| `Doc._.markdown` | `str` | Markdown representation of document |
| `Doc.spans["layout"]` | `spacy.tokens.SpanGroup` | Layout spans in the document |

#### Span Extensions

| Attribute | Type | Description |
|-----------|------|-------------|
| `Span.label_` | `str` | Type of layout span (e.g., "text", "section_header") |
| `Span._.layout` | `SpanLayout \| None` | Layout features of a span |
| `Span._.heading` | `Span \| None` | Closest heading to a span |
| `Span._.data` | `pandas.DataFrame \| None` | Extracted data for table spans |

Sources: [README.md:125-145]()

## Key Features

### Table Processing

spaCy-Layout can extract tables from documents and convert them to pandas DataFrames. Tables are included in the layout spans with the label `"table"` and can be accessed via `Doc._.tables`. Each table span has a `data` attribute that contains the tabular data as a DataFrame.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant SpacyLayout as "spaCyLayout"
    participant Doc as "spaCy Doc"
    participant Table as "Table Span"
    participant DataFrame as "pandas.DataFrame"
    
    User->>SpacyLayout: __call__("document.pdf")
    SpacyLayout->>Doc: Create with layout info
    User->>Doc: doc._.tables
    Doc->>Table: Access table spans
    User->>Table: table._.data
    Table->>DataFrame: Access tabular data
    User->>DataFrame: Process table content
```

Sources: [README.md:79-98]()

### Serialization Support

After processing documents, you can serialize the structured `Doc` objects in spaCy's efficient binary format using the `DocBin` class:

```python
from spacy.tokens import DocBin

docs = layout.pipe(["one.pdf", "two.pdf", "three.pdf"])
doc_bin = DocBin(docs=docs, store_user_data=True)
doc_bin.to_disk("./file.spacy")
```

When deserializing, you need to initialize the `spaCyLayout` object to ensure the custom extension attributes are properly registered and repopulated.

Sources: [README.md:100-119]()

## Integration with spaCy

spaCy-Layout integrates with the spaCy ecosystem, allowing you to apply spaCy's powerful NLP capabilities to structured documents:

```mermaid
graph TB
    subgraph "Client Application"
        App["Application Code"]
    end
    
    subgraph "spaCy Pipeline"
        NLP["spacy.Language"]
        Tokenizer["Tokenizer"]
        Tagger["Tagger"]
        Parser["Parser"]
        NER["Named Entity Recognition"]
    end
    
    subgraph "spaCy-Layout"
        Layout["spacy_layout.spaCyLayout"]
        DocConverter["docling.DocumentConverter"]
        LayoutEx["Layout Extensions"]
    end
    
    subgraph "Document Sources"
        PDF["PDF Documents"]
        DOCX["Word Documents"]
        Other["Other Formats"]
    end
    
    App -->|"Creates"| NLP
    NLP -->|"Contains Pipeline"| Tokenizer --> Tagger --> Parser --> NER
    
    App -->|"Creates"| Layout
    Layout -->|"Uses"| NLP
    Layout -->|"Uses"| DocConverter
    Layout -->|"Registers"| LayoutEx
    
    PDF -->|"Input to"| Layout
    DOCX -->|"Input to"| Layout
    Other -->|"Input to"| Layout
    
    Layout -->|"Returns"| ProcessedDoc["Doc with Layout"]
    App -->|"Uses"| ProcessedDoc
```

After creating a `Doc` object with layout information, you can run it through a spaCy pipeline:

```python
# Load the transformer-based English pipeline
nlp = spacy.load("en_core_web_trf")
layout = spaCyLayout(nlp)

doc = layout("./document.pdf")
# Apply the pipeline to access NLP annotations
doc = nlp(doc)
```

Sources: [README.md:65-77]()

## System Requirements

spaCy-Layout requires:

- Python 3.10 or above
- Dependencies:
  - spaCy >= 3.7.5
  - Docling >= 2.5.2
  - pandas
  - srsly

Sources: [README.md:19](), [setup.cfg:28-35](), [requirements.txt:1-4]()

---

