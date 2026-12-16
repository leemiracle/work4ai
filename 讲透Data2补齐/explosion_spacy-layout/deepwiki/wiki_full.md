# Page: Overview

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

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document provides instructions for installing and setting up spaCy-layout for document processing. It covers system requirements, installation methods, dependencies, and initial configuration. For basic usage examples, see [Basic Usage](#1.2).

## System Requirements

Before installing spaCy-layout, ensure your environment meets the following requirements:

- **Python**: Version 3.10 or higher is required
- **Supported Operating Systems**:
  - Linux
  - macOS
  - Windows

```mermaid
flowchart LR
    subgraph "Prerequisites"
        python["Python 3.10+"]
    end
    
    subgraph "Installation Target"
        spacyLayout["spaCy-layout"]
    end
    
    python -->|"Required for"| spacyLayout
```

Sources: [README.md:19-19](), [setup.cfg:20-22]()

## Installation Methods

### Standard Installation

The recommended way to install spaCy-layout is via pip:

```bash
pip install spacy-layout
```

### Development Installation

For development or to use the latest version, you can install directly from the GitHub repository:

```bash
git clone https://github.com/explosion/spacy-layout
cd spacy-layout
pip install -e .
```

Sources: [README.md:21-23]()

## Dependencies

spaCy-layout depends on the following packages, which will be automatically installed when you install the package:

| Dependency | Version | Purpose |
|------------|---------|---------|
| spaCy | ≥ 3.7.5 | Core NLP functionality |
| docling | ≥ 2.5.2 | Document conversion |
| pandas | * | Data structures for tables |
| srsly | * | Serialization utilities |

*Note: Version constraints for pandas and srsly are managed by their parent dependencies (Docling and spaCy respectively).*

```mermaid
flowchart TD
    user["User Code"] --> spacyLayout["spaCy-layout"]
    
    spacyLayout --> spacy["spaCy (≥3.7.5)"]
    spacyLayout --> docling["Docling (≥2.5.2)"]
    spacyLayout --> pandas["pandas"]
    spacyLayout --> srsly["srsly"]
    
    docling --> pandas
    spacy --> srsly
    
    spacy -->|"Used for"| tokenization["Tokenization"]
    docling -->|"Used for"| conversion["Document Conversion"]
    pandas -->|"Used for"| tables["Table Processing"]
    srsly -->|"Used for"| serialization["Serialization"]
```

Sources: [setup.cfg:31-35](), [requirements.txt:1-4]()

## Basic Setup

After installation, you'll need to set up a spaCyLayout processor with a spaCy language model. Here's how to create the basic setup:

```python
import spacy
from spacy_layout import spaCyLayout

# Initialize a spaCy language model
nlp = spacy.blank("en")  # For tokenization only
# Or use a full model: nlp = spacy.load("en_core_web_sm")

# Create a spaCyLayout processor
layout = spaCyLayout(nlp)
```

The `spaCyLayout` constructor accepts several parameters for customization:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `nlp` | `spacy.language.Language` | Required | The spaCy language model to use for tokenization |
| `separator` | `str` | `"\n\n"` | Token used to separate sections in the Doc |
| `attrs` | `dict[str, str]` | `{}` | Override custom spaCy extension attributes |
| `headings` | `list[str]` | `["section_header", "page_header", "title"]` | Labels for heading detection |
| `display_table` | `Callable[[pandas.DataFrame], str] \| str` | `"TABLE"` | Function to generate text representation of tables |
| `docling_options` | `dict` | `{}` | Format options for Docling's DocumentConverter |

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant SpL as "spaCyLayout"
    participant SpC as "spaCy"
    participant Doc as "Docling"
    
    App->>SpC: "spacy.blank('en')"
    SpC-->>App: "nlp object"
    App->>SpL: "spaCyLayout(nlp)"
    SpL->>SpL: "Register extension attributes"
    SpL-->>App: "layout processor"
    App->>SpL: "layout('document.pdf')"
    SpL->>Doc: "Convert document"
    Doc-->>SpL: "DoclingDocument"
    SpL->>SpL: "Extract layout information"
    SpL->>SpC: "Create Doc with text"
    SpC-->>SpL: "spaCy Doc"
    SpL->>SpL: "Add layout spans and metadata"
    SpL-->>App: "Doc with layout info"
```

Sources: [README.md:25-37](), [README.md:172-190]()

## Processing Documents

Once you've set up the spaCyLayout processor, you can process documents:

```python
# Process a single document
doc = layout("./document.pdf")

# Process multiple documents using pipe()
paths = ["doc1.pdf", "doc2.pdf", "doc3.pdf"]
docs = list(layout.pipe(paths))
```

### Supported Document Formats

spaCy-layout leverages Docling's document conversion capabilities to support multiple input formats:

- PDF documents
- Word documents (.docx)
- Other formats supported by Docling

```mermaid
flowchart LR
    subgraph "Document Sources"
        pdf["PDF Files"]
        docx["Word Documents (.docx)"]
        other["Other Formats"]
    end
    
    subgraph "Processing Pipeline"
        spacyLayout["spaCyLayout.__call__()"]
        docConverter["DocumentConverter"]
        docProcessor["_result_to_doc()"]
    end
    
    subgraph "Output"
        spaCyDoc["spaCy Doc with layout"]
    end
    
    pdf --> spacyLayout
    docx --> spacyLayout
    other --> spacyLayout
    
    spacyLayout --> docConverter
    docConverter --> docProcessor
    docProcessor --> spaCyDoc
```

Sources: [README.md:192-204](), [README.md:207-226]()

## Serialization Setup

After processing documents, you can serialize them using spaCy's DocBin to avoid reprocessing them later:

```python
from spacy.tokens import DocBin

# Process documents
docs = layout.pipe(["doc1.pdf", "doc2.pdf", "doc3.pdf"])

# Create a DocBin and save to disk
doc_bin = DocBin(docs=docs, store_user_data=True)
doc_bin.to_disk("./processed_docs.spacy")
```

### Loading Serialized Documents

When loading serialized documents that contain layout information, you need to initialize a spaCyLayout object to register the extension attributes:

```python
import spacy
from spacy_layout import spaCyLayout
from spacy.tokens import DocBin

# Initialize spaCy and spaCyLayout
nlp = spacy.blank("en")
layout = spaCyLayout(nlp)  # Registers extension attributes

# Load serialized documents
doc_bin = DocBin(store_user_data=True).from_disk("./processed_docs.spacy")
docs = list(doc_bin.get_docs(nlp.vocab))
```

```mermaid
flowchart TD
    subgraph "Serialization Process"
        docs["Processed Docs"]
        docBin["DocBin(store_user_data=True)"]
        disk["processed_docs.spacy"]
    end
    
    subgraph "Deserialization Process"
        spacyLayout["spaCyLayout(nlp)"]
        loadDocBin["DocBin.from_disk()"]
        loadedDocs["Loaded Docs with Layout"]
    end
    
    docs -->|"Add to"| docBin
    docBin -->|"to_disk()"| disk
    
    spacyLayout -->|"Register extensions"| loadDocBin
    disk -->|"Load"| loadDocBin
    loadDocBin -->|"get_docs()"| loadedDocs
```

Sources: [README.md:100-118]()

## Troubleshooting

### Common Installation Issues

1. **Python Version Error**:
   If you receive an error about the Python version, verify you're using Python 3.10 or higher:
   ```bash
   python --version
   ```

2. **Dependency Conflicts**:
   If you encounter dependency conflicts, consider using a virtual environment:
   ```bash
   python -m venv spacy_layout_env
   source spacy_layout_env/bin/activate  # Linux/macOS
   # or
   spacy_layout_env\Scripts\activate  # Windows
   pip install spacy-layout
   ```

3. **Document Processing Errors**:
   If you encounter errors processing specific document formats, check that the required Docling dependencies for that format are installed.

Sources: [README.md:19-19](), [setup.cfg:30-35]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spacy_layout/__init__.py](spacy_layout/__init__.py)
- [spacy_layout/layout.py](spacy_layout/layout.py)

</details>



This page demonstrates how to use spaCy-layout for common document processing tasks through simple examples. You'll learn how to initialize the system, process documents, access layout information, work with tables, and integrate with spaCy's NLP capabilities.

For installation instructions, see [Installation & Setup](#1.1).

## Basic Document Processing Workflow

The core workflow of spaCy-layout involves converting structured documents into spaCy Doc objects with layout information:

```mermaid
flowchart LR
    Input["Input Document<br>(PDF/Word/etc.)"] --> SpacyLayout["spaCyLayout"] --> Doc["spaCy Doc<br>with Layout Info"] --> Analysis["NLP Pipeline<br>(optional)"]
```

Sources: [README.md:17-26](), [spacy_layout/layout.py:82-88]()

## Initializing spaCyLayout

To use spaCy-layout, first initialize a `spaCyLayout` object with a spaCy language object:

```python
import spacy
from spacy_layout import spaCyLayout

nlp = spacy.blank("en")  # or any other spaCy model
layout = spaCyLayout(nlp)
```

The `spaCyLayout` initialization registers custom extension attributes on spaCy's `Doc` and `Span` objects that store layout information.

Sources: [README.md:27-32](), [spacy_layout/layout.py:44-81]()

## Processing a Document

After initializing, process a document by calling the `spaCyLayout` object with a document path:

```python
# Process a PDF
doc = layout("./document.pdf")

# Process a Word document
doc = layout("./document.docx")

# Process document from bytes
with open("./document.pdf", "rb") as f:
    doc = layout(f.read())
```

This creates a spaCy `Doc` object containing the document text and layout information.

Sources: [README.md:34-36](), [spacy_layout/layout.py:82-88]()

## Document Object Structure

The processed document exposes several custom extension attributes for accessing layout information:

```mermaid
classDiagram
    class Doc {
        +text
        +spans["layout"]
        +_.layout: DocLayout
        +_.pages: List[tuple[PageLayout, List[Span]]]
        +_.tables: List[Span]
        +_.markdown: str
    }
    
    class Span {
        +text
        +label_
        +label
        +id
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
    
    Doc "1" --> "*" Span: contains
    Doc "1" --> "1" DocLayout: has
    DocLayout "1" --> "*" PageLayout: contains
    Span "1" --> "0..1" SpanLayout: has
    Span "0..1" --> "0..1" Span: heading
```

Sources: [README.md:125-145](), [spacy_layout/layout.py:73-80]()

## Accessing Layout Information

The processed `Doc` object provides several ways to access layout information:

```python
# Get the document text
print(doc.text)

# Document layout including pages and page sizes
print(doc._.layout)

# Get all pages and the spans they contain
for page_layout, spans in doc._.pages:
    print(f"Page {page_layout.page_no}: {len(spans)} spans")
    print(f"Size: {page_layout.width}x{page_layout.height}")

# Get layout spans
for span in doc.spans["layout"]:
    # Text content and type of the section
    print(span.text, span.label_)
    
    # Layout features including bounding box
    if span._.layout:
        print(f"Position: ({span._.layout.x}, {span._.layout.y})")
        print(f"Size: {span._.layout.width}x{span._.layout.height}")
        print(f"Page: {span._.layout.page_no}")
    
    # Get closest heading to this span
    if span._.heading:
        print(f"Heading: {span._.heading.text}")
```

Sources: [README.md:38-56](), [spacy_layout/layout.py:211-236]()

## Working with Tables

Tables are represented as spans with the label `"table"` and expose a `data` attribute containing a pandas DataFrame:

```python
# Get all tables in the document
for table in doc._.tables:
    # Table position and size
    print(f"Table position: ({table._.layout.x}, {table._.layout.y})")
    print(f"Table size: {table._.layout.width}x{table._.layout.height}")
    
    # Table data as pandas DataFrame
    print(table._.data)
    
    # Table columns and rows
    print(f"Columns: {table._.data.columns.tolist()}")
    print(f"Rows: {len(table._.data)}")
```

You can customize how tables are rendered in the document text by providing a `display_table` callback:

```python
import pandas as pd

def display_table(df: pd.DataFrame) -> str:
    return f"TABLE with {len(df)} rows and columns: {', '.join(df.columns)}"

layout = spaCyLayout(nlp, display_table=display_table)
```

Sources: [README.md:80-98](), [spacy_layout/layout.py:230-236](), [spacy_layout/layout.py:152-157]()

## Batch Processing

For processing multiple documents efficiently, use the `pipe` method:

```python
paths = ["doc1.pdf", "doc2.pdf", "doc3.pdf"]
docs = list(layout.pipe(paths))

# Process documents with additional context
sources = [("doc1.pdf", {"id": 1}), ("doc2.pdf", {"id": 2})]
for doc, context in layout.pipe(sources, as_tuples=True):
    print(f"Document {context['id']}: {len(doc)} tokens")
```

This is especially useful for processing large volumes of documents at scale.

Sources: [README.md:58-64](), [spacy_layout/layout.py:90-125]()

## Internal Document Processing Flow

The following diagram shows the internal process flow when calling `spaCyLayout` on a document:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant SL as "spaCyLayout"
    participant DC as "DocumentConverter"
    participant SpaCy as "spaCy"
    
    User->>SL: __call__(pdf_path)
    SL->>DC: convert(pdf_path)
    DC-->>SL: Return DoclingDocument
    SL->>SL: _result_to_doc(document)
    SL->>SL: Extract text items & table items
    SL->>SpaCy: Create Doc with text
    SpaCy-->>SL: Return Doc object
    SL->>SL: Add layout spans to Doc
    SL->>SL: Set Doc._.layout = DocLayout
    SL->>SL: Set Span._.layout = SpanLayout for each span
    SL->>SL: Process tables and set Span._.data
    SL-->>User: Return Doc with layout info
```

Sources: [spacy_layout/layout.py:82-197]()

## Integration with spaCy Pipeline

After creating a `Doc` with layout information, you can process it through spaCy's standard NLP pipeline:

```python
# Load a spaCy model with linguistic analyzers
nlp = spacy.load("en_core_web_sm")
layout = spaCyLayout(nlp)

# Process document with layout information
doc = layout("./document.pdf")

# Apply the spaCy pipeline to get linguistic annotations
# (This step is optional if you passed a full spaCy model to spaCyLayout)
doc = nlp(doc)

# Now you can access both layout and linguistic information
for span in doc.spans["layout"]:
    # Get entities within this layout span
    entities = [ent.text for ent in span.ents]
    print(f"Section: {span.label_}")
    print(f"Entities: {entities}")
```

This allows you to combine structural document analysis with NLP capabilities like named entity recognition, part-of-speech tagging, dependency parsing, and more.

Sources: [README.md:66-77]()

## Code Entity Relationships

The following diagram shows the key code entities in spaCy-layout and their relationships:

```mermaid
classDiagram
    class spaCyLayout {
        +__init__(nlp, separator, attrs, headings, display_table, docling_options)
        +__call__(source): Doc
        +pipe(sources, as_tuples): Iterator[Doc]
        +get_pages(doc): List[tuple[PageLayout, List[Span]]]
        +get_heading(span): Span
        +get_tables(doc): List[Span]
    }
    
    class DocumentConverter {
        +convert(source): DoclingDocument
        +convert_all(sources): List[DoclingDocument]
    }
    
    class Doc {
        +text: str
        +spans["layout"]: SpanGroup
        +_.layout: DocLayout
        +_.pages: List[tuple]
        +_.tables: List[Span]
        +_.markdown: str
    }
    
    class Span {
        +text: str
        +label_: str
        +_.layout: SpanLayout
        +_.heading: Span
        +_.data: DataFrame
    }
    
    spaCyLayout --> DocumentConverter: uses
    spaCyLayout --> Doc: creates
    Doc --> Span: contains
```

Sources: [spacy_layout/layout.py:43-236]()

## Serialization

To save processed documents for later use, you can serialize them using spaCy's `DocBin` class:

```python
from spacy.tokens import DocBin

# Process multiple documents
docs = layout.pipe(["doc1.pdf", "doc2.pdf"])

# Create a DocBin with the processed docs
doc_bin = DocBin(docs=docs, store_user_data=True)

# Save to disk
doc_bin.to_disk("./processed_docs.spacy")

# Load saved documents
layout = spaCyLayout(nlp)  # Initialize to register extensions
loaded_doc_bin = DocBin(store_user_data=True).from_disk("./processed_docs.spacy")
docs = list(loaded_doc_bin.get_docs(nlp.vocab))
```

**Important**: Always use `store_user_data=True` to preserve layout information when serializing.

Sources: [README.md:100-118]()

## Extension Attributes

The following table summarizes the key extension attributes available on `Doc` and `Span` objects:

| Attribute | Type | Description |
|-----------|------|-------------|
| `Doc._.layout` | `DocLayout` | Document layout information including pages |
| `Doc._.pages` | `list[tuple[PageLayout, list[Span]]]` | Pages and their spans |
| `Doc._.tables` | `list[Span]` | All table spans in the document |
| `Doc._.markdown` | `str` | Markdown representation of the document |
| `Doc.spans["layout"]` | `SpanGroup` | Group of all layout spans |
| `Span.label_` | `str` | Type of layout span (e.g., "text", "section_header") |
| `Span._.layout` | `SpanLayout` | Span's bounding box and page information |
| `Span._.heading` | `Span` | Closest heading to the span |
| `Span._.data` | `pandas.DataFrame` | Table data (for table spans only) |

Sources: [README.md:125-145](), [spacy_layout/layout.py:73-80]()

---

# Page: Core Components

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

# Page: spaCyLayout Class

# spaCyLayout Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spacy_layout/__init__.py](spacy_layout/__init__.py)
- [spacy_layout/layout.py](spacy_layout/layout.py)
- [tests/test_general.py](tests/test_general.py)

</details>



This document details the `spaCyLayout` class, which is the central component of the spacy-layout package. This class provides the core functionality for processing various document formats like PDFs and Word documents into spaCy's `Doc` objects with preserved layout information. For information about the layout data structures used by this class, see [Layout Data Structures](#2.2).

## Class Purpose

The `spaCyLayout` class serves as a bridge between document processing and natural language processing by:

1. Converting document formats into structured data using Docling
2. Extracting layout information including text spans, headings, and tables
3. Creating spaCy `Doc` objects with the extracted content
4. Extending these objects with layout-specific attributes
5. Providing methods to access document structure components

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
        +get_pages(doc): List[tuple[PageLayout, List[Span]]]
        +get_heading(span): Span
        +get_tables(doc): List[Span]
        -_get_source(source): str|Path|DocumentStream
        -_result_to_doc(document): Doc
        -_texts_to_doc(inputs, pages): Doc
        -_get_span_layout(item, pages): SpanLayout|None
    }
```

Sources: [spacy_layout/layout.py:43-236]()

## Integration with spaCy

The `spaCyLayout` class integrates with spaCy by:
1. Using a spaCy `Language` object for tokenization
2. Creating spaCy `Doc` objects with extracted content
3. Adding custom extension attributes for layout information
4. Supporting spaCy's pipeline architecture

```mermaid
flowchart LR
    subgraph "Input"
        docSource["Document Source"]
    end
    
    subgraph "spaCyLayout"
        converter["DocumentConverter"]
        processor["_result_to_doc()"]
        textProcessor["_texts_to_doc()"]
    end
    
    subgraph "spaCy"
        nlp["Language Object"]
        docObject["Doc Object"]
    end
    
    subgraph "Output"
        enrichedDoc["Doc with Layout Information"]
    end
    
    docSource --> converter
    converter --> processor
    processor --> textProcessor
    nlp --"Tokenization"--> textProcessor
    textProcessor --> docObject
    docObject --> enrichedDoc
```

Sources: [spacy_layout/layout.py:82-88](), [spacy_layout/layout.py:132-161](), [spacy_layout/layout.py:163-197]()

## Constructor Parameters

The `spaCyLayout` constructor initializes the document processor with the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `nlp` | `Language` | required | spaCy Language object for tokenization |
| `separator` | `str \| None` | `"\n\n"` | Token to separate sections in created Doc (None = no separator) |
| `attrs` | `dict[str, str]` | `{}` | Override custom spaCy attribute names |
| `headings` | `list[str]` | `[...]` | Labels to consider for heading detection |
| `display_table` | `Callable \| str` | `"TABLE"` | Function to generate text representation of tables |
| `docling_options` | `dict` | `None` | Format options for Docling's DocumentConverter |

```python
# Example initialization
nlp = spacy.blank("en")
layout = spaCyLayout(nlp, separator="\n\n")
```

Sources: [spacy_layout/layout.py:44-81]()

## Custom Extension Attributes

The constructor registers several custom extension attributes on spaCy's `Doc` and `Span` objects:

```mermaid
classDiagram
    class "Doc" {
        +_.layout: DocLayout
        +_.pages: List[tuple[PageLayout, List[Span]]]
        +_.tables: List[Span]
        +_.markdown: str
        +spans["layout"]: SpanGroup
    }
    
    class "Span" {
        +label_: str
        +_.layout: SpanLayout
        +_.heading: Span
        +_.data: DataFrame
    }
    
    Doc "1" --> "*" Span: contains
```

Sources: [spacy_layout/layout.py:73-80]()

## Main Methods

### `__call__` Method

Processes a single document and creates a spaCy `Doc` object with layout information.

```python
def __call__(self, source: str | Path | bytes | DoclingDocument) -> Doc:
    """Call parser on a path to create a spaCy Doc object."""
    if isinstance(source, DoclingDocument):
        result = source
    else:
        result = self.converter.convert(self._get_source(source)).document
    return self._result_to_doc(result)
```

Sources: [spacy_layout/layout.py:82-88]()

### `pipe` Method

Processes multiple documents and yields `Doc` objects, similar to spaCy's `Language.pipe` method.

```python
def pipe(
    self,
    sources: Iterable[str | Path | bytes] | Iterable[tuple[str | Path | bytes, _AnyContext]],
    as_tuples: bool = False,
) -> Iterator[Doc] | Iterator[tuple[Doc, _AnyContext]]:
    """Process multiple documents and create spaCy Doc objects."""
    # Implementation handles both regular sources and (source, context) tuples
```

Sources: [spacy_layout/layout.py:90-125]()

## Document Processing Workflow

```mermaid
sequenceDiagram
    participant App as Application
    participant Layout as spaCyLayout
    participant Converter as DocumentConverter
    participant Docling as DoclingDocument
    participant SpaCy as spaCy Components
    
    App->>Layout: __call__(document_path)
    Layout->>Converter: convert(document_path)
    Converter->>Docling: Creates document
    Docling-->>Layout: Returns DoclingDocument
    
    Layout->>Layout: _result_to_doc(document)
    Layout->>Layout: Process text and table items
    Layout->>SpaCy: Create Doc with tokenized text
    Layout->>Layout: Add layout spans to Doc
    Layout->>Layout: Set Doc._.layout and other attributes
    Layout-->>App: Return enriched Doc
```

Sources: [spacy_layout/layout.py:82-88](), [spacy_layout/layout.py:132-161](), [spacy_layout/layout.py:163-197]()

## Helper Methods

### `get_pages` Method

Returns all pages in the document with their layout spans.

```python
def get_pages(self, doc: Doc) -> list[tuple[PageLayout, list[Span]]]:
    """Get all pages and their layout spans."""
    layout = doc._.get(self.attrs.doc_layout)
    pages = {page.page_no: page for page in layout.pages}
    page_spans = {page.page_no: [] for page in layout.pages}
    for span in doc.spans[self.attrs.span_group]:
        span_layout = span._.get(self.attrs.span_layout)
        page_spans[span_layout.page_no].append(span)
    return [(pages[i], page_spans[i]) for i in page_spans]
```

Sources: [spacy_layout/layout.py:211-219]()

### `get_heading` Method

Returns the closest heading for a span.

```python
def get_heading(self, span: Span) -> Span | None:
    """Get the closest heading for a span."""
    spans = list(span.doc.spans[self.attrs.span_group])
    if span.label_ not in self.headings:
        # Go through previous layout spans in reverse and find first match
        for candidate in spans[: span.id][::-1]:
            if candidate.label_ in self.headings:
                return candidate
```

Sources: [spacy_layout/layout.py:221-228]()

### `get_tables` Method

Returns all tables in the document.

```python
def get_tables(self, doc: Doc) -> list[Span]:
    """Get all tables in the document."""
    return [
        span
        for span in doc.spans[self.attrs.span_group]
        if span.label_ in TABLE_ITEM_LABELS
    ]
```

Sources: [spacy_layout/layout.py:230-236]()

## Internal Implementation

The `spaCyLayout` class implements several private methods for document processing:

### `_result_to_doc` Method

Converts a Docling document to a spaCy Doc object with layout information.

```mermaid
flowchart TD
    subgraph "DoclingDocument"
        docText["Text Items"]
        docTable["Table Items"]
        docPage["Page Information"]
    end
    
    subgraph "_result_to_doc Method"
        extract["Extract Items"]
        createPages["Create PageLayout Objects"]
        processText["Process Text Items"]
        processTable["Process Table Items"]
        callTextsToDoc["Call _texts_to_doc"]
        setAttributes["Set Doc Extension Attributes"]
    end
    
    subgraph "Doc Object"
        doc["spaCy Doc"]
        spans["Layout Spans"]
        layout["Doc._.layout"]
        markdown["Doc._.markdown"]
    end
    
    docText --> extract
    docTable --> extract
    docPage --> createPages
    
    extract --> processText
    extract --> processTable
    createPages --> callTextsToDoc
    processText --> callTextsToDoc
    processTable --> callTextsToDoc
    
    callTextsToDoc --> doc
    callTextsToDoc --> spans
    setAttributes --> layout
    setAttributes --> markdown
```

Sources: [spacy_layout/layout.py:132-161]()

### `_texts_to_doc` Method

Converts text items and their metadata to a spaCy Doc with layout spans.

1. Tokenizes all text items using the spaCy tokenizer
2. Creates a Doc object with the tokenized words
3. Creates Span objects for each text item
4. Adds layout information to each span
5. Adds table data to table spans
6. Adds all spans to a SpanGroup in the Doc

Sources: [spacy_layout/layout.py:163-197]()

## Usage Example

```python
import spacy
from spacy_layout import spaCyLayout

# Initialize
nlp = spacy.blank("en")
layout = spaCyLayout(nlp)

# Process a single document
doc = layout("path/to/document.pdf")

# Access layout information
print(doc._.layout)                  # Overall document layout
print(doc._.pages)                   # Pages and their spans
print(doc._.tables)                  # Tables in the document
print(doc._.markdown)                # Markdown representation

# Access layout spans
for span in doc.spans["layout"]:
    print(span.label_)               # Section type
    print(span._.layout)             # Layout features
    print(span._.heading)            # Closest heading

# Process multiple documents
paths = ["doc1.pdf", "doc2.pdf", "doc3.pdf"]
for doc in layout.pipe(paths):
    # Process each document
    pass
```

Sources: [README.md:25-64]()

## Custom Table Display

By default, tables are represented in the Doc text as a placeholder "TABLE". This can be customized by providing a function to the `display_table` parameter:

```python
import pandas as pd
import spacy
from spacy_layout import spaCyLayout

def display_table(df: pd.DataFrame) -> str:
    return f"Table with columns: {', '.join(df.columns.tolist())}"

nlp = spacy.blank("en")
layout = spaCyLayout(nlp, display_table=display_table)

doc = layout("path/to/document.pdf")
for table in doc._.tables:
    print(table.text)  # Shows "Table with columns: Name, Type, ..."
    print(table._.data)  # Access the pandas DataFrame directly
```

Sources: [README.md:91-98]()

## Integration with spaCy Pipeline

The `spaCyLayout` class is designed to work within spaCy's pipeline architecture:

```mermaid
flowchart LR
    subgraph "Document Processing"
        docSource["Document Source"]
        layout["spaCyLayout"]
    end
    
    subgraph "spaCy Pipeline"
        nlpObject["spaCy Language Object"]
        tokenizer["Tokenizer"]
        tagger["Tagger"]
        parser["Parser"]
        ner["NER"]
    end
    
    docSource --> layout
    layout --> |"Create Doc"| intermediateDoc["Doc with Layout"]
    intermediateDoc --> nlpObject
    nlpObject --> |"Apply Pipeline"| tokenizer --> tagger --> parser --> ner
    ner --> enrichedDoc["Enriched Doc"]
```

Sources: [README.md:65-77]()

---

# Page: Layout Data Structures

# Layout Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_layout/layout.py](spacy_layout/layout.py)
- [spacy_layout/types.py](spacy_layout/types.py)
- [tests/test_general.py](tests/test_general.py)

</details>



## Purpose and Scope

This document details the core data structures used to represent document layout information in spaCy-layout. These structures enable spatial and structural information from documents to be attached to spaCy's standard NLP objects. For information about how these structures are integrated with the spaCy pipeline, see [Integration with spaCy](#4).

Sources: [spacy_layout/types.py:13-62]()

## Overview of Layout Data Structures

spaCy-layout provides three primary data structures that represent different levels of document layout:

- **DocLayout**: Represents the entire document's layout structure
- **PageLayout**: Represents a single page within a document
- **SpanLayout**: Represents the spatial position of a text span on a page

These structures work together to maintain the original spatial information from source documents (PDF, Word, etc.) within the spaCy document processing pipeline.

```mermaid
classDiagram
    class "Doc" {
        +text
        +_.layout: DocLayout
        +_.pages(): List[tuple[PageLayout, List[Span]]]
        +_.tables(): List[Span]
        +_.markdown: str
    }
    
    class "DocLayout" {
        +pages: List[PageLayout]
        +from_dict(dict): DocLayout
    }
    
    class "PageLayout" {
        +page_no: int
        +width: float
        +height: float
        +from_dict(dict): PageLayout
    }
    
    class "Span" {
        +text
        +label_
        +_.layout: SpanLayout
        +_.heading: Span
        +_.data: DataFrame
    }
    
    class "SpanLayout" {
        +x: float
        +y: float
        +width: float
        +height: float
        +page_no: int
        +from_dict(dict): SpanLayout
    }
    
    "Doc" "1" --> "1" "DocLayout" : has
    "DocLayout" "1" --> "*" "PageLayout" : contains
    "Span" "1" --> "0..1" "SpanLayout" : has
```

Sources: [spacy_layout/types.py:27-62](), [spacy_layout/layout.py:73-80]()

## Data Structure Details

### DocLayout

The `DocLayout` class represents the overall layout of a document and contains a collection of page layouts.

```python
@dataclass
class DocLayout:
    """Document layout features added to Doc object"""
    pages: list[PageLayout]
    
    @classmethod
    def from_dict(cls, data: dict) -> "DocLayout":
        pages = [PageLayout.from_dict(page) for page in data.get("pages", [])]
        return cls(pages=pages)
```

DocLayout is attached to a spaCy Doc object through the custom extension attribute `doc._.layout` (by default).

Sources: [spacy_layout/types.py:38-47](), [spacy_layout/layout.py:74]()

### PageLayout

The `PageLayout` class represents the dimensions and ordering of a single page in a document.

```python
@dataclass
class PageLayout:
    page_no: int
    width: float
    height: float
    
    @classmethod
    def from_dict(cls, data: dict) -> "PageLayout":
        return cls(**data)
```

Key attributes:
- `page_no`: The page number (1-based index)
- `width`: The width of the page in points
- `height`: The height of the page in points

PageLayout objects are contained within the DocLayout's `pages` list and are also returned by the `doc._.pages` getter method, which pairs each PageLayout with the spans on that page.

Sources: [spacy_layout/types.py:27-36](), [spacy_layout/layout.py:211-219]()

### SpanLayout

The `SpanLayout` class represents the bounding box and location of a text span on a page.

```python
@dataclass
class SpanLayout:
    """Text span layout features added to Span object"""
    x: float
    y: float
    width: float
    height: float
    page_no: int
    
    @classmethod
    def from_dict(cls, data: dict) -> "SpanLayout":
        return cls(**data)
```

Key attributes:
- `x`: The x-coordinate of the span's left edge
- `y`: The y-coordinate of the span's top edge
- `width`: The width of the span
- `height`: The height of the span
- `page_no`: The page number where the span appears

SpanLayout objects are attached to spaCy Span objects through the custom extension attribute `span._.layout`.

Sources: [spacy_layout/types.py:50-62](), [spacy_layout/layout.py:78]()

## Integration with spaCy's Object Model

The layout data structures are integrated with spaCy through custom extension attributes, bridging document layout information with NLP processing.

```mermaid
flowchart TD
    subgraph "Document Source"
        DocSource["PDF/Word/Document"]
    end
    
    subgraph "Docling"
        DoclingDoc["DoclingDocument"]
    end
    
    subgraph "spaCy Extension Attributes"
        DocExt["Doc Extensions"]
        SpanExt["Span Extensions"]
    end
    
    subgraph "Layout Data Structures"
        DocLayoutObj["DocLayout"]
        PageLayoutObj["PageLayout"]
        SpanLayoutObj["SpanLayout"]
    end
    
    subgraph "spaCy Objects"
        DocObj["Doc"]
        SpanObj["Span"]
    end
    
    DocSource --> DoclingDoc
    DoclingDoc --> DocExt
    DoclingDoc --> SpanExt
    
    DocExt --> DocLayoutObj
    DocLayoutObj --> PageLayoutObj
    SpanExt --> SpanLayoutObj
    
    DocLayoutObj --> DocObj
    SpanLayoutObj --> SpanObj
```

The registration of these custom attributes happens in the `spaCyLayout` constructor:

```python
# Extension registration
Doc.set_extension(self.attrs.doc_layout, default=None, force=True)
Doc.set_extension(self.attrs.doc_pages, getter=self.get_pages, force=True)
Doc.set_extension(self.attrs.doc_tables, getter=self.get_tables, force=True)
Doc.set_extension(self.attrs.doc_markdown, default=None, force=True)
Span.set_extension(self.attrs.span_layout, default=None, force=True)
Span.set_extension(self.attrs.span_data, default=None, force=True)
Span.set_extension(self.attrs.span_heading, getter=self.get_heading, force=True)
```

The table below shows the default extension attributes and their purposes:

| Extension Attribute | Applied To | Type | Purpose |
|---------------------|------------|------|---------|
| `_.layout` | Doc | DocLayout | Document's overall structure |
| `_.pages` | Doc | List[tuple[PageLayout, List[Span]]] | Pages with associated spans |
| `_.tables` | Doc | List[Span] | Table spans in the document |
| `_.markdown` | Doc | str | Markdown representation |
| `_.layout` | Span | SpanLayout | Span's position and size |
| `_.data` | Span | DataFrame | Table data (for table spans) |
| `_.heading` | Span | Span | Associated heading span |

Sources: [spacy_layout/layout.py:73-80](), [spacy_layout/layout.py:211-236]()

## Layout Data Creation Process

Understanding how the layout structures are populated helps illustrate their purpose:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant SL as "spaCyLayout"
    participant DC as "DocumentConverter"
    participant Doc as "spaCy Doc"
    participant Spans as "spaCy Spans"
    
    User->>SL: __call__(document_path)
    SL->>DC: convert(document_path)
    DC-->>SL: Return DoclingDocument
    SL->>SL: _result_to_doc(document)
    
    Note over SL: Extract page information
    SL->>SL: Create PageLayout objects
    
    Note over SL: Process text and table items
    SL->>SL: _texts_to_doc(items, pages)
    SL->>Doc: Create Doc with text content
    
    loop For each span
        SL->>SL: _get_span_layout(item, pages)
        SL->>Spans: Create Span with SpanLayout
    end
    
    SL->>Doc: Set doc._.layout = DocLayout
    SL->>Doc: Set doc._.markdown = markdown
    SL-->>User: Return enhanced Doc
```

The layout data creation process occurs in these key functions:
- `_result_to_doc`: Creates the Doc with layout information from a DoclingDocument
- `_texts_to_doc`: Converts document items to spaCy tokens and spans
- `_get_span_layout`: Extracts spatial information to create SpanLayout objects

Sources: [spacy_layout/layout.py:132-196](), [spacy_layout/layout.py:199-210]()

## Serialization

The layout data structures support serialization through the `srsly` library, making them persistent across document serialization. This is implemented through custom encoders and decoders registered with the `srsly` library:

```python
srsly.msgpack_encoders.register("spacy-layout.dataclass", func=encode_obj)
srsly.msgpack_decoders.register("spacy-layout.dataclass", func=decode_obj)
srsly.msgpack_encoders.register("spacy-layout.dataframe", func=encode_df)
srsly.msgpack_decoders.register("spacy-layout.dataframe", func=decode_df)
```

Each layout class provides a `from_dict` class method to reconstruct instances from deserialized data:

```python
@classmethod
def from_dict(cls, data: dict) -> "DocLayout":
    pages = [PageLayout.from_dict(page) for page in data.get("pages", [])]
    return cls(pages=pages)
```

This allows layout information to be:
1. Saved to disk via DocBin
2. Loaded back with all spatial information intact
3. Used in pipeline processing

Sources: [spacy_layout/layout.py:36-40](), [spacy_layout/types.py:34-36](), [spacy_layout/types.py:44-47](), [spacy_layout/types.py:60-62](), [tests/test_general.py:179-191](), [tests/test_general.py:194-215]()

## Usage Example

The following example illustrates how layout data structures are typically used:

```python
# Initialize spaCyLayout
nlp = spacy.blank("en")
layout = spaCyLayout(nlp)

# Process a document
doc = layout("document.pdf")

# Access layout information
doc_layout = doc._.layout  # DocLayout object
page_spans = doc._.pages   # List of (PageLayout, [Spans]) tuples

# Iterate through pages and spans
for page_layout, spans in page_spans:
    print(f"Page {page_layout.page_no}: {page_layout.width}x{page_layout.height}")
    for span in spans:
        span_layout = span._.layout
        print(f"  Span: {span.text}")
        print(f"    Position: ({span_layout.x}, {span_layout.y})")
        print(f"    Size: {span_layout.width}x{span_layout.height}")
```

Sources: [tests/test_general.py:35-43](), [tests/test_general.py:46-58]()

---

# Page: Serialization & Utilities

# Serialization & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_layout/types.py](spacy_layout/types.py)
- [spacy_layout/util.py](spacy_layout/util.py)
- [tests/test_general.py](tests/test_general.py)

</details>



## Purpose and Scope

This document covers the serialization mechanisms and utility functions provided by the spaCy-layout package for handling layout information. These components enable the persistence of layout-enriched documents and provide coordinate transformation utilities for working with document layout data. For information about the layout data structures themselves, see [Layout Data Structures](#2.2).

## Serialization Framework

spaCy-layout includes a robust serialization framework that extends spaCy's native serialization capabilities to handle layout-specific data structures. This framework ensures that layout information persists when documents are saved and loaded.

```mermaid
flowchart LR
    subgraph "Layout Objects"
        SpanLayout["SpanLayout"]
        PageLayout["PageLayout"]
        DocLayout["DocLayout"]
        DataFrame["pandas.DataFrame"]
    end
    
    subgraph "Serialization Process"
        Objects["Layout Objects"] -->|"encode_obj()"| Dict["Dictionary Representation"]
        Dict -->|"srsly.msgpack_dumps()"| Bytes["Serialized Bytes"]
        DataFrame -->|"encode_df()"| DataDict["DataFrame Dictionary"]
        DataDict -->|"srsly.msgpack_dumps()"| DFBytes["Serialized DataFrame"]
    end
    
    subgraph "spaCy Integration"
        Doc["spaCy Doc"] -->|"DocBin.add()"| DocBin["DocBin"]
        DocBin -->|"DocBin.to_bytes()"| SerializedDoc["Serialized Document"]
    end
    
    DocLayout --> Objects
    PageLayout --> Objects
    SpanLayout --> Objects
```

Sources: [spacy_layout/util.py:13-30](). [spacy_layout/types.py:27-62](), [tests/test_general.py:179-191]()

### Custom Type Handling

Custom dataclasses like `SpanLayout`, `PageLayout`, and `DocLayout` are serialized using a type-registry approach. The serialization process converts these objects to dictionaries with a special `__type__` field indicating the original class.

```mermaid
flowchart TD
    subgraph "Encoding Process"
        Object["Custom Object"] -->|"encode_obj()"| Dict["Dictionary + __type__ marker"]
    end
    
    subgraph "Decoding Process"
        Dict2["Dictionary + __type__ marker"] -->|"decode_obj()"| DecodedObj["Reconstructed Object"]
        Dict2 -->|"Check __type__"| Registry["Type Registry"]
        Registry -->|"Use appropriate class"| DecodedObj
    end
    
    subgraph "Type Registry"
        Types["{
            'SpanLayout': SpanLayout,
            'DocLayout': DocLayout, 
            'PageLayout': PageLayout
        }"]
    end
```

Sources: [spacy_layout/util.py:12-30]()

### Core Serialization Functions

The package provides key serialization utility functions:

- `encode_obj`: Converts custom dataclasses to serializable dictionaries
- `decode_obj`: Reconstructs custom objects from their dictionary representations
- `encode_df`: Serializes pandas DataFrames
- `decode_df`: Reconstructs DataFrames from serialized data

These functions are designed to work with the `srsly` library (a part of the spaCy ecosystem) for actual data serialization.

Sources: [spacy_layout/util.py:16-44]()

## DataFrame Serialization

Tables extracted from documents are represented as pandas DataFrames. The serialization system includes specialized handlers to ensure DataFrames can be properly serialized and deserialized.

```mermaid
flowchart LR
    subgraph "DataFrame Serialization"
        DF["DataFrame"] -->|"encode_df()"| Dict["{'data': df_dict, '__type__': 'DataFrame'}"]
        Dict -->|"srsly.msgpack_dumps()"| Bytes["Serialized Bytes"]
    end
    
    subgraph "DataFrame Deserialization"
        Bytes2["Serialized Bytes"] -->|"srsly.msgpack_loads()"| Dict2["{'data': df_dict, '__type__': 'DataFrame'}"]
        Dict2 -->|"decode_df()"| DF2["Reconstructed DataFrame"]
    end
```

Sources: [spacy_layout/util.py:33-44](), [tests/test_general.py:187-191]()

## Coordinate Utilities

The package provides utilities for handling coordinate transformations, particularly for converting between different coordinate systems used in document processing.

### Bounding Box Conversion

The `get_bounding_box` function converts coordinates from document-specific coordinate systems (e.g., bottom-left origin vs. top-left origin) to a standardized format used throughout the library.

```mermaid
flowchart TD
    subgraph "Coordinate Conversion"
        BBox["BoundingBox (t, b, l, r, coord_origin)"] -->|"get_bounding_box()"| StandardBBox["Standardized (x, y, width, height)"]
    end
    
    subgraph "Coordinate Systems"
        BottomLeft["BOTTOMLEFT Origin"] --> Conversion["Conversion Logic"]
        TopLeft["TOPLEFT Origin"] --> Conversion
        Conversion --> Standard["Standardized Format"]
    end
```

Sources: [spacy_layout/util.py:47-54](), [tests/test_general.py:142-176]()

## Integration with spaCy Serialization

spaCy-layout seamlessly integrates with spaCy's native serialization mechanisms, particularly the `DocBin` class, to ensure that layout information persists through serialization.

```mermaid
flowchart TD
    subgraph "Document Serialization"
        EnrichedDoc["Doc with Layout Extensions"] -->|"DocBin.add(doc)"| DocBin["DocBin (store_user_data=True)"]
        DocBin -->|"to_bytes()"| SerializedDoc["Serialized Document"]
    end
    
    subgraph "Document Deserialization"
        SerializedDoc -->|"DocBin.from_bytes()"| LoadedDocBin["Loaded DocBin"]
        LoadedDocBin -->|"get_docs(vocab)"| DeserializedDoc["Reconstructed Doc with Layout"]
    end
    
    subgraph "Layout Extensions"
        Extensions["Doc & Span Extensions:
        - _.layout (DocLayout/SpanLayout)
        - _.data (DataFrames for tables)
        - etc."]
    end
```

Sources: [tests/test_general.py:194-215]()

### Roundtrip Serialization Example

To ensure layout information persists when storing and loading spaCy documents, use the `store_user_data=True` parameter with `DocBin`:

```python
# Serialize a document with layout information
doc_bin = DocBin(store_user_data=True)
doc_bin.add(doc)
bytes_data = doc_bin.to_bytes()

# Deserialize back to a document with layout
new_doc_bin = DocBin().from_bytes(bytes_data)
new_doc = list(new_doc_bin.get_docs(nlp.vocab))[0]

# Layout information is preserved
assert isinstance(new_doc._.doc_layout, DocLayout)
```

Sources: [tests/test_general.py:194-215]()

## Serialization Implementation Details

The core serialization classes implement `from_dict` methods that enable reconstruction of objects from deserialized dictionaries:

- `SpanLayout.from_dict`: Recreates a `SpanLayout` instance
- `PageLayout.from_dict`: Recreates a `PageLayout` instance
- `DocLayout.from_dict`: Recreates a `DocLayout` instance, including recreating all child `PageLayout` objects

These methods work together with the encoding/decoding utilities to form a complete serialization system.

Sources: [spacy_layout/types.py:33-62]()

## Usage in the spaCy-Layout System

Serialization is a critical component of the spaCy-layout system, enabling:

1. Persistence of processed documents with layout information
2. Sharing layout-enriched documents between applications
3. Building document collections with preserved layout features

The utilities provide essential support functions for coordinate management and data type conversions throughout the system.

---

# Page: Document Processing Pipeline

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

# Page: Document Conversion

# Document Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_layout/layout.py](spacy_layout/layout.py)
- [tests/data/simple.docx](tests/data/simple.docx)
- [tests/data/simple.pdf](tests/data/simple.pdf)
- [tests/data/table.pdf](tests/data/table.pdf)
- [tests/test_general.py](tests/test_general.py)

</details>



Document Conversion in spaCy-layout is the process of transforming input documents (PDFs, Word documents, etc.) into structured spaCy Doc objects with layout information. This is a critical first step in the document processing pipeline that enables further NLP analysis on structured documents while preserving their layout.

For information about how layout information is extracted from the converted documents, see [Layout Extraction](#3.2). For information about how tables are processed after conversion, see [Table Processing](#3.3).

## Conversion Pipeline Architecture

This diagram shows the complete document conversion flow from input to spaCy Doc:

```mermaid
flowchart LR
    Input["Input Document"] --> |"passed to"| SpacyLayoutCall["spaCyLayout.__call__()"]
    SpacyLayoutCall --> |"converts via"| GetSource["_get_source()"]
    GetSource --> |"prepares for"| DoclingConverter["DocumentConverter.convert()"]
    DoclingConverter --> |"returns"| DoclingDocument["DoclingDocument"]
    DoclingDocument --> |"processed by"| ResultToDoc["_result_to_doc()"]
    ResultToDoc --> |"calls"| TextsToDoc["_texts_to_doc()"]
    TextsToDoc --> |"creates"| SpacyDoc["spaCy Doc with layout spans"]
```

Sources: [spacy_layout/layout.py:82-88](), [spacy_layout/layout.py:127-130](), [spacy_layout/layout.py:132-161](), [spacy_layout/layout.py:163-197]()

## Input Document Handling

The `spaCyLayout.__call__` method accepts several input types, making the library flexible in how documents are provided:

```mermaid
classDiagram
    class InputTypes {
        str: "File path"
        Path: "Pathlib path"
        bytes: "Document content"
        DoclingDocument: "Pre-converted doc"
    }
    
    class spaCyLayout {
        +__call__(source)
        -_get_source(source)
        -_result_to_doc(document)
        -_texts_to_doc(inputs, pages)
    }
    
    class DocumentConverter {
        +convert(source)
        +convert_all(sources)
    }
    
    InputTypes --> spaCyLayout: "passed to"
    spaCyLayout --> DocumentConverter: "uses"
```

The `_get_source` method handles different input types and prepares them for Docling conversion:

| Input Type | Description | Processing |
|------------|-------------|------------|
| `str/Path` | File path | Passed directly to Docling |
| `bytes` | Raw document content | Wrapped in `DocumentStream` |
| `DoclingDocument` | Pre-converted document | Used directly without conversion |

Sources: [spacy_layout/layout.py:82-88](), [spacy_layout/layout.py:127-130](), [tests/test_general.py:36-45]()

## Document Conversion with Docling

spaCy-layout relies on the Docling library for actual document format conversion. The `DocumentConverter` is initialized during `spaCyLayout` construction:

```mermaid
sequenceDiagram
    participant SL as "spaCyLayout"
    participant GS as "_get_source()"
    participant DC as "DocumentConverter"
    participant DD as "DoclingDocument"
    
    SL->>GS: "source"
    GS->>DC: "convert(prepared_source)"
    DC-->>SL: "DocumentStream.document"
    SL->>SL: "_result_to_doc(document)"
    
    Note over DD: "DoclingDocument structure:<br>- document.pages: Document pages<br>- document.texts: Text elements<br>- document.tables: Table elements<br>- document.iterate_items(): Item tree"
```

The `DocumentConverter` is initialized with optional format-specific configuration:

```python
self.converter = DocumentConverter(format_options=docling_options)
```

Sources: [spacy_layout/layout.py:72](), [spacy_layout/layout.py:87](), [tests/test_general.py:71]()

## DoclingDocument to spaCy Doc Conversion

The `_result_to_doc` method converts a `DoclingDocument` into a spaCy Doc with layout information:

```mermaid
flowchart TD
    DoclingDoc["DoclingDocument"] --> |"extract"| PageInfo["Pages info"]
    DoclingDoc --> |"extract"| TextItems["Text items"]
    DoclingDoc --> |"extract"| TableItems["Table items"]
    
    PageInfo --> |"creates"| PageLayouts["PageLayout objects by page_no"]
    TextItems --> |"creates"| TextDict["Text items by self_ref"]
    TableItems --> |"creates"| TableDict["Table items by self_ref"]
    
    DoclingDoc --> |"document.iterate_items()"| TreeItems["Ordered document tree"]
    
    TreeItems --> |"for each node"| ItemCheck["Check node type"]
    
    ItemCheck --> |"if text"| AddText["Add text to inputs"]
    ItemCheck --> |"if table"| ProcessTable["Process table with display_table"]
    ProcessTable --> AddTableText["Add table text to inputs"]
    
    AddText --> TextsToDoc["_texts_to_doc(inputs, pages)"]
    AddTableText --> TextsToDoc
    
    TextsToDoc --> |"creates"| SpacyDoc["spaCy Doc object"]
    TextsToDoc --> |"for each item"| CreateSpans["Create layout spans"]
    
    SpacyDoc --> |"set"| DocLayout["doc._.layout = DocLayout"]
    SpacyDoc --> |"set"| DocMarkdown["doc._.markdown = document.export_to_markdown()"]
```

Sources: [spacy_layout/layout.py:132-161](), [spacy_layout/layout.py:163-197]()

The `_texts_to_doc` method creates a spaCy Doc and adds layout spans:

1. Tokenizes each text item separately
2. Combines tokens into a single Doc
3. Creates Span objects with layout information
4. Adds special handling for tables

Sources: [spacy_layout/layout.py:163-197](), [spacy_layout/layout.py:199-210]()

## Document Element Types

The conversion process preserves different types of document elements:

| Element Type | spaCy Representation | Access Method | Additional Information |
|--------------|----------------------|---------------|------------------------|
| Text | Span with label | `doc.spans[layout.attrs.span_group]` | Position via `span._.layout` |
| Table | Span with table label | `doc._.tables` | Content via `span._.data` as DataFrame |
| Heading | Span with heading label | `span._.heading` | Referenced by other spans |
| Page | PageLayout object | `doc._.pages` | Page dimensions and spans per page |
| Document | DocLayout object | `doc._.layout` | Collection of pages |

Sources: [spacy_layout/layout.py:73-80](), [spacy_layout/layout.py:186-193](), [spacy_layout/layout.py:211-236]()

## Table Representation

Tables deserve special attention in the conversion process:

```mermaid
classDiagram
    class TableSpan {
        +text: "str"
        +label_: "DocItemLabel value"
        +_.layout: "SpanLayout"
        +_.data: "DataFrame"
    }
    
    class display_table {
        +str: "Static placeholder"
        +Callable: "Function to format table"
    }
    
    class TABLE_ITEM_LABELS {
        +DocItemLabel.TABLE
        +DocItemLabel.DOCUMENT_INDEX
    }
    
    TableSpan --> display_table: "uses"
    TABLE_ITEM_LABELS --> TableSpan: "identifies"
```

By default, tables are represented in the text with a placeholder (`TABLE_PLACEHOLDER`), but this can be customized:

```python
# Custom table display function
def display_table(df):
    return f"Table with columns: {', '.join(df.columns.tolist())}"

layout = spaCyLayout(nlp, display_table=display_table)
```

Sources: [spacy_layout/layout.py:33-34](), [spacy_layout/layout.py:152-157](), [spacy_layout/layout.py:191-193](), [tests/test_general.py:132-139]()

## Batch Document Processing

For processing multiple documents efficiently, the `pipe` method provides batch processing:

```mermaid
flowchart LR
    Sources["List of sources"] --> |"passed to"| Pipe["spaCyLayout.pipe()"]
    Pipe --> |"for each source"| GetSource["_get_source()"]
    GetSource --> |"collects"| PreparedSources["Prepared sources list"]
    PreparedSources --> |"passed to"| ConvertAll["converter.convert_all()"]
    ConvertAll --> |"yields"| Results["DoclingDocument results"]
    Results --> |"for each result"| ResultToDoc["_result_to_doc()"]
    ResultToDoc --> |"yields"| Docs["spaCy Doc objects"]
    
    ContextSources["(source, context) tuples"] --> |"as_tuples=True"| Pipe
    Pipe --> |"yields"| DocContextPairs["(Doc, context) tuples"]
```

Usage example:

```python
# Simple batch processing
docs = list(layout.pipe(["doc1.pdf", "doc2.docx"]))

# With context metadata
for doc, context in layout.pipe([
    ("doc1.pdf", "first document"), 
    ("doc2.docx", "second document")
], as_tuples=True):
    print(f"Processing {context}")
```

Sources: [spacy_layout/layout.py:104-125](), [tests/test_general.py:71-83]()

## Configuration Options

Document conversion can be configured through the `spaCyLayout` constructor:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `separator` | `str` or `None` | Text separator between spans | `"\n\n"` |
| `docling_options` | `dict` or `None` | Format-specific options for Docling | `None` |
| `display_table` | `str` or `Callable` | How tables are represented in text | `"TABLE"` |
| `headings` | `list[str]` | Labels considered as headings | `[DocItemLabel.SECTION_HEADER, ...]` |
| `attrs` | `dict[str, str]` | Custom attribute names | Default names |

Sources: [spacy_layout/layout.py:44-72](), [tests/test_general.py:61-71](), [tests/test_general.py:132-139]()

## Supported Document Formats

The document conversion capabilities are inherited from Docling's `DocumentConverter`. spaCy-layout tests show support for:

| Format | File Extension | Tested In |
|--------|---------------|-----------|
| PDF | .pdf | [tests/test_general.py:36]() |
| Word | .docx | [tests/test_general.py:61]() |
| Raw Bytes | (PDF as bytes) | [tests/test_general.py:36]() |

Sources: [tests/test_general.py:36-45](), [tests/test_general.py:61-83]()

---

# Page: Layout Extraction

# Layout Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_layout/layout.py](spacy_layout/layout.py)
- [spacy_layout/types.py](spacy_layout/types.py)
- [tests/test_general.py](tests/test_general.py)

</details>



This document details how layout information is extracted from documents and represented within the spaCy-Layout system. Layout extraction is the process of obtaining spatial and structural information from documents and storing it in a way that's accessible within the spaCy ecosystem. For information about document conversion, see [Document Conversion](#3.1), and for details on table processing, see [Table Processing](#3.3).

## Layout Data Structures

The spaCy-Layout system uses a set of structured data classes to represent layout information:

```mermaid
classDiagram
    class "DocLayout" {
        +pages: List[PageLayout]
        +from_dict(dict): DocLayout
    }
    
    class "PageLayout" {
        +page_no: int
        +width: float
        +height: float
        +from_dict(dict): PageLayout
    }
    
    class "SpanLayout" {
        +x: float
        +y: float
        +width: float
        +height: float
        +page_no: int
        +from_dict(dict): SpanLayout
    }
    
    "DocLayout" "1" --> "*" "PageLayout" : contains
    "SpanLayout" --> "PageLayout" : references
```

**Layout Data Structure Diagram**

Sources: [spacy_layout/types.py:27-62]()

These classes store positional and dimensional information:

1. **DocLayout**: Contains a list of PageLayout objects representing all pages in the document
2. **PageLayout**: Stores information about a specific page, including page number, width, and height
3. **SpanLayout**: Represents the position and dimensions of a text span within a page

The `from_dict` class methods in each of these classes enable deserialization when loading documents.

## Layout Extraction Process

The layout extraction process occurs primarily within the `_result_to_doc` and `_texts_to_doc` methods of the `spaCyLayout` class.

```mermaid
flowchart TB
    subgraph "Layout Extraction Process"
        docLingDoc["DoclingDocument"] --> resultToDoc["_result_to_doc()"]
        resultToDoc --> extractPages["Extract page information"]
        resultToDoc --> extractItems["Extract text/table items"]
        extractPages --> pageLayouts["Create PageLayout objects"]
        extractItems --> itemList["Build input list<br>(text + metadata)"]
        pageLayouts --> textsToDoc["_texts_to_doc()"]
        itemList --> textsToDoc
        textsToDoc --> tokenize["Tokenize with spaCy"]
        tokenize --> createSpans["Create spans with layout info"]
        createSpans --> getSpanLayout["_get_span_layout()"]
        getSpanLayout --> spanLayouts["Create SpanLayout objects"]
        spanLayouts --> addToDoc["Attach to Doc object"]
        addToDoc --> finalDoc["Doc with layout information"]
    end
```

**Layout Extraction Flow**

Sources: [spacy_layout/layout.py:132-161](), [spacy_layout/layout.py:163-197]()

### Extracting Page Information

The layout extraction begins in the `_result_to_doc` method where page information is extracted:

```python
pages = {
    (page.page_no): PageLayout(
        page_no=page.page_no,
        width=page.size.width if page.size else 0,
        height=page.size.height if page.size else 0,
    )
    for _, page in document.pages.items()
}
```

Sources: [spacy_layout/layout.py:134-140]()

### Processing Document Items

The method then processes text and table items from the document structure:

1. Text items are extracted with their original text and metadata
2. Table items are processed with either a placeholder text or a custom display function

These items, along with their metadata, are passed to `_texts_to_doc` to create a spaCy Doc.

Sources: [spacy_layout/layout.py:141-158]()

### Creating the Document with Layout

The `_texts_to_doc` method:

1. Tokenizes the text using spaCy (with pipeline components disabled to ensure pure tokenization)
2. Tracks token indices to create spans in the document
3. Creates Span objects with appropriate labels
4. Attaches SpanLayout objects to each span

Sources: [spacy_layout/layout.py:163-197]()

## Span Layout Extraction

The `_get_span_layout` method extracts positional information for each span:

```mermaid
flowchart TB
    subgraph "Span Layout Extraction"
        doclingItem["DoclingItem"] --> checkProv["Check for provenance"]
        checkProv --> |"Has provenance"| getBBox["Get bounding box"]
        getBBox --> transformCoordinates["Transform coordinates<br>to top-left origin"]
        transformCoordinates --> createSpanLayout["Create SpanLayout object"]
        checkProv --> |"No provenance"| returnNone["Return None"]
    end
```

**Span Layout Extraction Flow**

Sources: [spacy_layout/layout.py:199-209]()

The method:

1. Checks if the item has provenance information (which contains bounding box data)
2. If present, extracts the bounding box information
3. Transforms coordinates if needed (using `get_bounding_box`)
4. Creates a SpanLayout object with the position and dimensions

## Coordinate System Transformation

Document formats often use different coordinate origins (bottom-left or top-left). The `get_bounding_box` utility transforms these coordinates:

```mermaid
flowchart LR
    subgraph "Coordinate Transformation"
        bbox["BoundingBox<br>t,b,l,r,origin"] --> checkOrigin["Check coordinate origin"]
        checkOrigin --> |"BOTTOMLEFT"| transformBL["Transform to top-left:<br>y = page_height - top"]
        checkOrigin --> |"TOPLEFT"| useDirectly["Use directly:<br>y = top"]
        transformBL --> createTuple["Create (x,y,width,height) tuple"]
        useDirectly --> createTuple
    end
```

**Coordinate Transformation**

Sources: [spacy_layout/util.py]() (inferred from test_bounding_box), [tests/test_general.py:142-176]()

The transformation handles different coordinate systems:
- For bottom-left origin: y = page_height - top
- For top-left origin: y = top

## Integration with spaCy

Layout information is made accessible through spaCy's extension mechanism. The spaCyLayout class registers several custom extensions:

```mermaid
classDiagram
    class "Doc" {
        +text
        +spans["layout"]
        +_.layout: DocLayout
        +_.pages: List[tuple[PageLayout, List[Span]]]
        +_.tables: List[Span]
        +_.markdown: str
    }
    
    class "Span" {
        +text
        +label_
        +_.layout: SpanLayout
        +_.data: DataFrame
        +_.heading: Span
    }
    
    class "spaCyLayout" {
        +get_pages(doc): List[tuple[PageLayout, List[Span]]]
        +get_heading(span): Span
        +get_tables(doc): List[Span]
    }
    
    "spaCyLayout" ..> "Doc" : extends
    "spaCyLayout" ..> "Span" : extends
```

**Layout Integration with spaCy**

Sources: [spacy_layout/layout.py:73-80](), [spacy_layout/layout.py:211-236]()

The class provides getter methods to access layout information:

1. `get_pages`: Returns all pages with their layout spans
2. `get_heading`: Finds the closest heading for a span
3. `get_tables`: Returns all table spans in the document

## Example Layout Data Flow

This sequence diagram shows how layout data flows through the system:

```mermaid
sequenceDiagram
    participant "Input" as i
    participant "spaCyLayout" as sl
    participant "DocumentConverter" as dc
    participant "DoclingDocument" as dd
    participant "SpaCy Doc" as doc
    
    i->>sl: __call__(pdf_path)
    sl->>dc: convert(pdf_path)
    dc-->>sl: docling_document
    sl->>sl: _result_to_doc(docling_document)
    sl->>sl: Extract pages from document
    sl->>sl: Extract text and table items
    sl->>sl: _texts_to_doc(inputs, pages)
    sl->>sl: Tokenize text items
    sl->>sl: Create spans with layout info
    sl->>sl: Set doc._.layout = DocLayout
    sl->>doc: Return Doc with layout info
```

**Layout Data Flow Sequence**

Sources: [spacy_layout/layout.py:82-88](), [spacy_layout/layout.py:132-161]()

## Access and Serialization

Layout information can be accessed through spaCy extension attributes and serialized for storage:

| Extension Attribute | Type | Description |
|---------------------|------|-------------|
| `doc._.layout` | DocLayout | Layout information for the entire document |
| `doc._.pages` | List[tuple[PageLayout, List[Span]]] | Pages with their spans |
| `doc._.tables` | List[Span] | Table spans in the document |
| `span._.layout` | SpanLayout | Layout information for a specific span |
| `span._.heading` | Span | The closest heading for a span |
| `span._.data` | DataFrame | For table spans, the table data |

The system registers custom msgpack encoders/decoders for serializing layout objects and pandas DataFrames:

```python
srsly.msgpack_encoders.register("spacy-layout.dataclass", func=encode_obj)
srsly.msgpack_decoders.register("spacy-layout.dataclass", func=decode_obj)
srsly.msgpack_encoders.register("spacy-layout.dataframe", func=encode_df)
srsly.msgpack_decoders.register("spacy-layout.dataframe", func=decode_df)
```

Sources: [spacy_layout/layout.py:36-40](), [tests/test_general.py:179-191]()

This allows for round-trip serialization using `DocBin`, preserving layout information when saving and loading documents.

Sources: [tests/test_general.py:194-215]()

---

# Page: Table Processing

# Table Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_layout/layout.py](spacy_layout/layout.py)
- [tests/data/table.pdf](tests/data/table.pdf)
- [tests/data/table_document_index.pdf](tests/data/table_document_index.pdf)
- [tests/test_general.py](tests/test_general.py)

</details>



## Purpose and Scope

This document details how spaCy-layout processes tables found in structured documents. It focuses on the detection, extraction, and representation of tabular data as pandas DataFrames that can be accessed from spaCy `Doc` and `Span` objects. For information about the general layout extraction process, see [Layout Extraction](#3.2).

Sources: [spacy_layout/layout.py:33-34](), [spacy_layout/layout.py:230-236]()

## Table Detection and Extraction Flow

The table processing in spaCy-layout follows a well-defined flow from document input to accessible pandas DataFrames:

```mermaid
flowchart TD
    subgraph "Input"
        raw["Document (PDF/DOCX)"]
    end
    
    subgraph "Processing Steps"
        docling["Docling Document Conversion"]
        extract["Extract Table Items"]
        convert["Convert to DataFrames"]
        spans["Create Table Spans"]
    end
    
    subgraph "Output"
        spacy_doc["spaCy Doc"]
        table_spans["Doc._.tables Spans"]
        dataframes["Span._.data DataFrames"]
    end
    
    raw --> docling
    docling --> extract
    extract --> convert
    convert --> spans
    spans --> spacy_doc
    spacy_doc --> table_spans
    table_spans --> dataframes
```

Sources: [spacy_layout/layout.py:132-161](), [spacy_layout/layout.py:230-236]()

## Table Identification

Tables are identified during the document conversion process by Docling. In the spaCy-layout system, they are recognized by specific label types:

```mermaid
classDiagram
    class DocItemLabel {
        TABLE
        DOCUMENT_INDEX
    }
    
    class TABLE_ITEM_LABELS {
        [DocItemLabel.TABLE, DocItemLabel.DOCUMENT_INDEX]
    }
    
    DocItemLabel -- TABLE_ITEM_LABELS
    
    class SpaCyLayout {
        get_tables(doc): List[Span]
    }
    
    SpaCyLayout -- TABLE_ITEM_LABELS: uses
```

The system specifically looks for items with the labels `DocItemLabel.TABLE` and `DocItemLabel.DOCUMENT_INDEX` to identify tabular data. These labels are defined in the `TABLE_ITEM_LABELS` constant.

Sources: [spacy_layout/layout.py:33-34](), [spacy_layout/layout.py:230-236]()

## Table Representation

Tables in spaCy-layout are represented in two main ways:

1. **As Text in the Document**: Tables appear as special placeholder text in the spaCy `Doc` 
2. **As Pandas DataFrames**: Table data is stored in a custom extension attribute

The table representation process follows these steps:

```mermaid
flowchart LR
    docling_table["Docling Table Item"] --> |"export_to_dataframe()"| df["Pandas DataFrame"]
    
    subgraph "Text Representation"
        df --> |"display_table function"| custom["Custom Text"] 
        df --> |"or default"| ph["TABLE_PLACEHOLDER"]
    end
    
    subgraph "spaCy Document"
        custom --> span["Span in Doc"]
        ph --> span
        df --> |"stored in"| attr["span._.data"]
    end
    
    span --> |"accessible via"| getter["doc._.tables"]
```

When processing a document, the system encounters table items and converts them to both textual representation and pandas DataFrames.

Sources: [spacy_layout/layout.py:143-157](), [spacy_layout/layout.py:192]()

## Custom Table Text Representation

By default, tables are represented in the document text with the placeholder `TABLE_PLACEHOLDER` (which has the value `"TABLE"`). However, this can be customized by providing a function to the `display_table` parameter of `spaCyLayout`. This function receives the DataFrame and returns a string:

```python
def display_table(df):
    return f"Table with columns: {', '.join(df.columns.tolist())}"

layout = spaCyLayout(nlp, display_table=display_table)
```

This allows for flexible text representation of tables in the document text. The original table structure remains accessible as a DataFrame.

Sources: [spacy_layout/layout.py:54-57](), [spacy_layout/layout.py:153-156](), [tests/test_general.py:132-139]()

## Accessing Tables and Their Data

Tables can be accessed through the custom extension attribute `doc._.tables` which returns a list of all table spans in the document. Each table span has its data accessible via the `span._.data` attribute:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Doc as "spaCy Doc"
    participant Tables as "doc._.tables"
    participant Span as "Table Span"
    participant DataFrame as "Pandas DataFrame"
    
    User->>Doc: doc._.tables
    Doc->>Tables: get_tables(doc)
    Tables-->>User: [table_span1, table_span2, ...]
    User->>Span: table_span._.data
    Span-->>DataFrame: Returns the DataFrame
    User->>DataFrame: Access data through pandas API
```

Here's how the access pattern works in code:

```python
doc = layout(pdf_path)
tables = doc._.tables

for table in tables:
    print(f"Table found with label: {table.label_}")
    df = table._.data
    print(f"Columns: {df.columns.tolist()}")
    print(f"First row: {df.iloc[0].to_dict()}")
```

Sources: [spacy_layout/layout.py:230-236](), [tests/test_general.py:86-103](), [tests/test_general.py:115-129]()

## Table Data Structure

Tables extracted from documents are represented as pandas DataFrames with the following characteristics:

1. The DataFrame structure reflects the original table's structure
2. Column names are derived from the table headers
3. Rows correspond to rows in the original table
4. Cell values maintain their original data types when possible

This example from the test data shows a typical table structure:

| Name | Type | Place of birth |
|------|------|----------------|
| Ines | human | Cologne, Germany |
| Matt | human | Sydney, Australia |
| Baikal | cat | Berlin, Germany |
| Stanislav Petrov | cat | Chernihiv, Ukraine |

The DataFrame for this table has column names "Name", "Type", and "Place of birth", with corresponding data in each row.

Sources: [tests/test_general.py:92-103]()

## Table Types

spaCy-layout recognizes different types of tables based on their label:

1. **Regular Tables** (`DocItemLabel.TABLE`): Standard tables found in documents
2. **Document Indexes** (`DocItemLabel.DOCUMENT_INDEX`): Special tables that serve as indexes for the document

All table types are processed in a similar way but can be distinguished by their `label_` attribute:

```python
# Get only document index tables
document_indexes = [table for table in doc._.tables 
                    if table.label_ == DocItemLabel.DOCUMENT_INDEX.value]
```

Sources: [spacy_layout/layout.py:33-34](), [tests/test_general.py:115-129]()

## Table Serialization

Tables, including their DataFrame content, can be serialized and deserialized along with the spaCy `Doc` object. This allows for saving processed documents with their table data and loading them later:

```mermaid
flowchart LR
    doc["spaCy Doc with Tables"] --> |"DocBin.add(doc)"| docbin["DocBin"]
    docbin --> |"docbin.to_bytes()"| bytes["Serialized Bytes"]
    bytes --> |"DocBin().from_bytes()"| new_docbin["New DocBin"]
    new_docbin --> |"get_docs(vocab)"| new_doc["New Doc with Tables"]
    
    subgraph "DataFrame Serialization"
        df["pandas.DataFrame"] --> |"srsly.msgpack_encoders"| encoded["Encoded Data"]
        encoded --> |"srsly.msgpack_decoders"| decoded["Decoded Data"]
        decoded --> |"pandas.DataFrame"| new_df["Restored DataFrame"]
    end
```

The serialization process uses the `srsly` library to encode and decode pandas DataFrames through custom msgpack handlers registered for the `"spacy-layout.dataframe"` type.

Sources: [spacy_layout/layout.py:36-40](), [tests/test_general.py:194-215]()

## Implementation Details

### Table Detection Logic

Tables are detected during document processing in the `_result_to_doc` method of the `spaCyLayout` class. The method:

1. Extracts table items from the document
2. For each table item, either:
   - Uses the default placeholder text
   - Calls the custom display function with the DataFrame
3. Adds the table to the document and stores its DataFrame

The key implementation is in these lines:

```python
table_items = {item.self_ref: item for item in document.tables}
# ...
for node, _ in document.iterate_items():
    # ...
    elif node.self_ref in table_items:
        item = table_items[node.self_ref]
        if isinstance(self.display_table, str):
            table_text = self.display_table
        else:
            table_text = self.display_table(item.export_to_dataframe())
        inputs.append((table_text, item))
```

Later, the DataFrame is stored in the span's custom extension attribute:

```python
if item.label in TABLE_ITEM_LABELS:
    span._.set(self.attrs.span_data, item.export_to_dataframe())
```

Sources: [spacy_layout/layout.py:132-161](), [spacy_layout/layout.py:186-193]()

### Table Access API

Tables are accessible through the `get_tables` method, which is registered as a getter for the `doc._.tables` extension attribute:

```python
def get_tables(self, doc: Doc) -> list[Span]:
    """Get all tables in the document."""
    return [
        span
        for span in doc.spans[self.attrs.span_group]
        if span.label_ in TABLE_ITEM_LABELS
    ]
```

This method simply filters the spans in the document to only include those with table labels.

Sources: [spacy_layout/layout.py:230-236](), [spacy_layout/layout.py:75]()

## Markdown Export

Tables are also represented in the document's markdown export. The markdown representation includes properly formatted markdown tables:

```
| Name             | Type   | Place of birth     |
|------------------|--------|-------------------|
| Ines             | human  | Cologne, Germany   |
| Matt             | human  | Sydney, Australia  |
| Baikal           | cat    | Berlin, Germany    |
| Stanislav Petrov | cat    | Chernihiv, Ukraine |
```

This markdown is accessible through the `doc._.markdown` extension attribute, which contains the complete document in markdown format, including all tables.

Sources: [tests/test_general.py:104-112](), [spacy_layout/layout.py:160]()

## Summary

The table processing system in spaCy-layout enables:

1. **Detection** of tables in document structures
2. **Extraction** of tabular data into pandas DataFrames
3. **Access** to tables through spaCy extension attributes
4. **Customization** of how tables appear in document text
5. **Serialization** of table data along with spaCy documents

This functionality allows for rich document processing that preserves both the textual content and the structured data found in tables.

---

# Page: Integration with spaCy

# Integration with spaCy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spacy_layout/layout.py](spacy_layout/layout.py)
- [tests/test_general.py](tests/test_general.py)

</details>



This document explains how spaCy-layout integrates with and extends the core spaCy functionality. It covers the custom extension attributes added to spaCy's `Doc` and `Span` objects, the integration mechanisms with spaCy's pipeline architecture, and how to utilize spaCy's linguistic processing capabilities with layout-enhanced documents.

For basic usage of spaCy-layout, see [Basic Usage](#1.2). For details on the core `spaCyLayout` class, see [spaCyLayout Class](#2.1).

## Extension Architecture

spaCy-layout extends spaCy's object model by adding custom extension attributes to `Doc` and `Span` objects. These extensions store layout information extracted from structured documents.

### spaCy Extension System

The diagram below illustrates how spaCy-layout extends spaCy's native objects:

```mermaid
graph TD
    subgraph "spaCy Core"
        SpacyDoc["spaCy Doc"]
        SpacySpan["spaCy Span"]
        SpacyNLP["spaCy Language"]
    end
    
    subgraph "spaCy-Layout Extensions"
        DocExt["Doc Extensions<br>_.layout<br>_.pages<br>_.tables<br>_.markdown"]
        SpanExt["Span Extensions<br>_.layout<br>_.heading<br>_.data"]
        SpacyLayoutObj["spaCyLayout"]
    end
    
    SpacyNLP -->|"used by"| SpacyLayoutObj
    SpacyDoc -->|"extended with"| DocExt
    SpacySpan -->|"extended with"| SpanExt
    SpacyLayoutObj -->|"registers"| DocExt
    SpacyLayoutObj -->|"registers"| SpanExt
    SpacyLayoutObj -->|"creates"| SpacyDoc
```

Sources: [spacy_layout/layout.py:73-80]()

### Custom Extension Attributes

spaCy-layout registers the following extension attributes during initialization:

#### Doc Extensions

| Extension Attribute | Type | Description |
| --- | --- | --- |
| `Doc._.layout` | `DocLayout` | Contains document layout information, including page sizes |
| `Doc._.pages` | `List[tuple[PageLayout, List[Span]]]` | Pages in the document and spans on each page |
| `Doc._.tables` | `List[Span]` | All tables in the document |
| `Doc._.markdown` | `str` | Markdown representation of the document |

#### Span Extensions

| Extension Attribute | Type | Description |
| --- | --- | --- |
| `Span._.layout` | `SpanLayout` | Layout information for a span, including bounding box coordinates |
| `Span._.heading` | `Span` | Closest heading to the span |
| `Span._.data` | `pandas.DataFrame` | Table data for spans representing tables |

The extension registration occurs in the `__init__` method of the `spaCyLayout` class:

```python
# Extension registration
Doc.set_extension(self.attrs.doc_layout, default=None, force=True)
Doc.set_extension(self.attrs.doc_pages, getter=self.get_pages, force=True)
Doc.set_extension(self.attrs.doc_tables, getter=self.get_tables, force=True)
Doc.set_extension(self.attrs.doc_markdown, default=None, force=True)
Span.set_extension(self.attrs.span_layout, default=None, force=True)
Span.set_extension(self.attrs.span_data, default=None, force=True)
Span.set_extension(self.attrs.span_heading, getter=self.get_heading, force=True)
```

Sources: [spacy_layout/layout.py:73-80](), [README.md:133-145]()

## Document Processing Pipeline

The integration between spaCy and spaCy-layout involves a multi-step process that transforms document inputs into enriched spaCy `Doc` objects.

### Document Processing Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant SL as "spaCyLayout"
    participant DC as "DocumentConverter"
    participant NLP as "spaCy Language"
    participant Doc as "spaCy Doc"
    
    User->>SL: "__call__(document.pdf)"
    SL->>DC: "converter.convert(source)"
    DC-->>SL: "Return DoclingDocument"
    SL->>SL: "_result_to_doc(document)"
    Note over SL: Extract text items & table items
    SL->>NLP: "Tokenize text chunks"
    NLP-->>SL: "Return tokenized text"
    SL->>Doc: "Create Doc with layout spans"
    SL->>Doc: "Set Doc._.layout = DocLayout"
    SL->>Doc: "Set Span._.layout for each span"
    SL->>Doc: "Process tables and set Span._.data"
    SL-->>User: "Return Doc with layout info"
```

Sources: [spacy_layout/layout.py:82-88](), [spacy_layout/layout.py:132-161]()

### From Document to NLP Structure

This diagram illustrates how spaCy-layout transforms document content into spaCy's native data structures for NLP processing:

```mermaid
graph TD
    subgraph "Document Space"
        PDF["PDF Document"]
        DOCX["Word Document"]
        DoclingDoc["DoclingDocument<br>- text items<br>- table items<br>- layout info"]
    end
    
    subgraph "spaCy-Layout Bridge"
        Convert["DocumentConverter.convert()"]
        ResultToDoc["spaCyLayout._result_to_doc()"]
        TextsToDoc["spaCyLayout._texts_to_doc()"]
    end
    
    subgraph "spaCy NLP Space"
        SpacyDoc["spaCy Doc"]
        Spans["Doc.spans['layout']"]
        DocExtensions["Doc._.layout<br>Doc._.tables<br>Doc._.markdown"]
        SpanExtensions["Span._.layout<br>Span._.heading<br>Span._.data"]
    end
    
    PDF -->|"input"| Convert
    DOCX -->|"input"| Convert
    Convert -->|"creates"| DoclingDoc
    DoclingDoc -->|"input to"| ResultToDoc
    ResultToDoc -->|"extracts items"| TextsToDoc
    TextsToDoc -->|"creates"| SpacyDoc
    TextsToDoc -->|"creates"| Spans
    ResultToDoc -->|"sets"| DocExtensions
    TextsToDoc -->|"sets"| SpanExtensions
```

Sources: [spacy_layout/layout.py:132-197]()

## Using spaCy-layout in a spaCy Pipeline

### Initializing with a spaCy Language Object

The `spaCyLayout` class requires a spaCy `Language` object for tokenization and text processing:

```python
import spacy
from spacy_layout import spaCyLayout

nlp = spacy.blank("en")  # or spacy.load("en_core_web_sm")
layout = spaCyLayout(nlp)
```

Sources: [README.md:31-32]()

### Processing Documents

After initialization, you can process documents to create spaCy `Doc` objects enriched with layout information:

```python
# Process a single document
doc = layout("./document.pdf")

# Process multiple documents using pipe
paths = ["one.pdf", "two.pdf", "three.pdf"]
for doc in layout.pipe(paths):
    # Work with each document
    print(doc._.layout)
```

Sources: [README.md:35-43](), [README.md:61-64]()

### Applying spaCy's NLP Pipeline

A key benefit of the integration is the ability to apply spaCy's linguistic processing to documents with layout information:

```python
# Load a spaCy pipeline with linguistic processors
nlp = spacy.load("en_core_web_trf")
layout = spaCyLayout(nlp)

# Process a document to get layout information
doc = layout("./document.pdf")

# Apply spaCy's NLP pipeline
doc = nlp(doc)

# Now you can access linguistic annotations
for token in doc:
    print(token.text, token.pos_, token.dep_)

# You can also use spaCy's named entity recognition
for ent in doc.ents:
    print(ent.text, ent.label_)
```

Sources: [README.md:66-77]()

## Working with Enhanced Documents

### Accessing Layout Spans

Layout spans are stored in the document's `spans` attribute under the key "layout" (by default):

```python
# Access layout spans
for span in doc.spans["layout"]:
    # Document section and token and character offsets into the text
    print(span.text, span.start, span.end, span.start_char, span.end_char)
    # Section type, e.g. "text", "title", "section_header" etc.
    print(span.label_)
    # Layout features of the section, including bounding box
    print(span._.layout)
    # Closest heading to the span
    print(span._.heading)
```

Sources: [README.md:47-55]()

### Working with Tables

Tables are represented as spans with a label of "table" and have an additional `data` attribute containing the table contents as a pandas DataFrame:

```python
# Access tables in the document
for table in doc._.tables:
    # Token position and bounding box
    print(table.start, table.end, table._.layout)
    # pandas.DataFrame of contents
    print(table._.data)
```

Sources: [README.md:83-89](), [tests/test_general.py:86-112]()

### Customizing Table Display

By default, tables are represented as "TABLE" placeholders in the document text. You can customize this representation by providing a `display_table` callback:

```python
def display_table(df: pd.DataFrame) -> str:
    return f"Table with columns: {', '.join(df.columns.tolist())}"

layout = spaCyLayout(nlp, display_table=display_table)
```

Sources: [README.md:91-98](), [tests/test_general.py:132-139]()

## Serialization

spaCy-layout supports serialization of `Doc` objects with layout information using spaCy's `DocBin` format.

### Serializing Documents

```python
from spacy.tokens import DocBin

# Process documents
docs = layout.pipe(["doc1.pdf", "doc2.pdf", "doc3.pdf"])

# Create a DocBin container (store_user_data is required for extensions)
doc_bin = DocBin(docs=docs, store_user_data=True)

# Save to disk
doc_bin.to_disk("./documents.spacy")
```

Sources: [README.md:104-110]()

### Loading Serialized Documents

When loading serialized documents, you need to initialize `spaCyLayout` to register the extension attributes:

```python
import spacy
from spacy_layout import spaCyLayout
from spacy.tokens import DocBin

nlp = spacy.blank("en")
layout = spaCyLayout(nlp)  # Register extension attributes

# Load documents from disk
doc_bin = DocBin(store_user_data=True).from_disk("./documents.spacy")
docs = list(doc_bin.get_docs(nlp.vocab))

# Now you can access layout information
for doc in docs:
    print(doc._.layout)
    print(doc._.tables)
```

Sources: [README.md:112-118](), [tests/test_general.py:194-215]()

## Custom Serialization Handlers

spaCy-layout registers custom serialization handlers for the layout data structures and pandas DataFrames using `srsly`:

```mermaid
graph LR
    subgraph "Layout Objects"
        DL["DocLayout"]
        PL["PageLayout"]
        SL["SpanLayout"]
        DF["pandas.DataFrame"]
    end
    
    subgraph "srsly Serialization"
        ME["msgpack_encoders"]
        MD["msgpack_decoders"]
        EO["encode_obj()"]
        DO["decode_obj()"]
        EDF["encode_df()"]
        DDF["decode_df()"]
    end
    
    DL -->|"serialized by"| EO
    PL -->|"serialized by"| EO
    SL -->|"serialized by"| EO
    DF -->|"serialized by"| EDF
    
    EO -->|"registered with"| ME
    EDF -->|"registered with"| ME
    DO -->|"registered with"| MD
    DDF -->|"registered with"| MD
    
    ME -->|"used by"| DocBin["DocBin"]
    MD -->|"used by"| DocBin
```

Source: [spacy_layout/layout.py:36-40](), [tests/test_general.py:179-191]()

The registration of custom serialization handlers allows spaCy-layout's custom data structures to be properly serialized and deserialized with the spaCy `DocBin` system:

```python
# Register msgpack encoders and decoders for custom types
srsly.msgpack_encoders.register("spacy-layout.dataclass", func=encode_obj)
srsly.msgpack_decoders.register("spacy-layout.dataclass", func=decode_obj)
srsly.msgpack_encoders.register("spacy-layout.dataframe", func=encode_df)
srsly.msgpack_decoders.register("spacy-layout.dataframe", func=decode_df)
```

Sources: [spacy_layout/layout.py:36-40]()

---

# Page: Custom Extensions

# Custom Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_layout/layout.py](spacy_layout/layout.py)
- [spacy_layout/types.py](spacy_layout/types.py)
- [tests/test_general.py](tests/test_general.py)

</details>



## Purpose and Scope

This document details the custom extension attributes that spaCy-Layout adds to spaCy's Doc and Span objects to store and access document layout information. These extensions enable spaCy to represent and process structural and positional elements of documents beyond just text, such as pages, layout coordinates, headings, and tables.

For information about how to integrate spaCy-Layout into a spaCy pipeline, see [Pipeline Integration](#4.2).

## Overview of Extension Attributes

spaCy-Layout extends spaCy's core functionality by registering custom extension attributes on Doc and Span objects using spaCy's extension mechanism. These extensions store layout-specific information that isn't natively supported by spaCy.

```mermaid
classDiagram
    class "spaCy Doc" {
        +text: str
        +_.layout: DocLayout
        +_.pages: List[tuple[PageLayout, List[Span]]]
        +_.tables: List[Span]
        +_.markdown: str
    }
    
    class "spaCy Span" {
        +text: str
        +label_: str
        +_.layout: SpanLayout
        +_.data: DataFrame
        +_.heading: Span
    }
    
    class "DocLayout" {
        +pages: List[PageLayout]
    }
    
    class "PageLayout" {
        +page_no: int
        +width: float
        +height: float
    }
    
    class "SpanLayout" {
        +x: float
        +y: float
        +width: float
        +height: float
        +page_no: int
    }
    
    "spaCy Doc" --> "DocLayout": has _.layout
    "DocLayout" --> "PageLayout": contains
    "spaCy Span" --> "SpanLayout": has _.layout
    "spaCy Span" --> "spaCy Span": has _.heading
```

Sources: [spacy_layout/layout.py:73-80](), [spacy_layout/types.py:13-63]()

## Registration of Extensions

The custom extensions are registered when a `spaCyLayout` object is initialized:

```mermaid
flowchart LR
    Init["spaCyLayout.__init__()"] --> Register["Register Extensions"]
    Register --> DocExt["Doc Extensions:
    - _.layout (default=None)
    - _.pages (getter method)
    - _.tables (getter method)
    - _.markdown (default=None)"]
    
    Register --> SpanExt["Span Extensions:
    - _.layout (default=None)
    - _.data (default=None)
    - _.heading (getter method)"]
    
    Register --> SpanGroup["Create Span Group:
    - doc.spans['layout']"]
```

Sources: [spacy_layout/layout.py:44-80]()

## Doc Extensions

### doc._.layout

A `DocLayout` object that contains information about the document's pages. This extension is populated during document processing.

```python
# Access the document layout
doc_layout = doc._.layout
# Access the pages from the layout
pages = doc_layout.pages
```

Sources: [spacy_layout/layout.py:74](), [spacy_layout/layout.py:159]()

### doc._.pages

A list of tuples, where each tuple contains a `PageLayout` object and a list of spans on that page. This extension uses a getter method that organizes spans by page number.

```python
# Access pages and their spans
for page_layout, page_spans in doc._.pages:
    page_number = page_layout.page_no
    page_width = page_layout.width
    page_height = page_layout.height
    # Process spans on this page
    for span in page_spans:
        # Do something with each span
        pass
```

Sources: [spacy_layout/layout.py:75](), [spacy_layout/layout.py:211-219]()

### doc._.tables

A list of spans that represent tables in the document. This extension uses a getter method that filters spans by their label.

```python
# Access tables in the document
for table_span in doc._.tables:
    # Access the table data as a pandas DataFrame
    dataframe = table_span._.data
    # Work with the table data
    print(dataframe.columns)
```

Sources: [spacy_layout/layout.py:76](), [spacy_layout/layout.py:230-236]()

### doc._.markdown

A string representation of the document in Markdown format, preserving the document structure including tables.

```python
# Get the markdown representation
markdown = doc._.markdown
```

Sources: [spacy_layout/layout.py:77](), [spacy_layout/layout.py:160]()

## Span Extensions

### span._.layout

A `SpanLayout` object that contains positional information for the span, including coordinates (x, y, width, height) and page number.

```python
# Access span layout information
span_layout = span._.layout
x = span_layout.x
y = span_layout.y
width = span_layout.width
height = span_layout.height
page_no = span_layout.page_no
```

Sources: [spacy_layout/layout.py:78](), [spacy_layout/layout.py:190]()

### span._.data

For spans that represent tables, this extension contains a pandas DataFrame with the table data.

```python
# Check if a span is a table
is_table = span.label_ in ["TABLE", "DOCUMENT_INDEX"]
if is_table:
    # Access the table data
    dataframe = span._.data
    # Use pandas operations on the table
    row_count = len(dataframe)
    column_names = dataframe.columns.tolist()
```

Sources: [spacy_layout/layout.py:79](), [spacy_layout/layout.py:192]()

### span._.heading

For non-heading spans, this extension returns the closest preceding heading span. This extension uses a getter method that searches through previous spans.

```python
# Get the heading for a content span
heading_span = span._.heading
if heading_span:
    heading_text = heading_span.text
```

Sources: [spacy_layout/layout.py:80](), [spacy_layout/layout.py:221-228]()

## Customizing Extension Names

The `spaCyLayout` constructor accepts an `attrs` parameter that allows customization of extension attribute names.

```mermaid
flowchart TD
    Init["spaCyLayout Constructor"] -->|"Default Attrs"| Default["Default attribute names:
    - doc_layout: 'layout'
    - doc_pages: 'pages'
    - doc_tables: 'tables'
    - doc_markdown: 'markdown'
    - span_layout: 'layout'
    - span_data: 'data'
    - span_heading: 'heading'
    - span_group: 'layout'"]
    
    Init -->|"Custom Attrs"| Custom["Custom attribute names
    provided in attrs parameter"]
    
    Default --> Register["Register extensions with
    chosen attribute names"]
    Custom --> Register
```

Example of customizing extension names:

```python
custom_attrs = {
    "doc_layout": "document_layout",
    "span_data": "table_data"
}
layout = spaCyLayout(nlp, attrs=custom_attrs)

# Now access with custom names
doc_layout = doc._.document_layout
table_data = table_span._.table_data
```

Sources: [spacy_layout/layout.py:48](), [spacy_layout/layout.py:60-69](), [spacy_layout/types.py:13-24]()

## Implementation Details

The custom extensions are implemented using spaCy's `set_extension` method, which allows three types of extensions:

1. **Attribute extensions** with a default value (e.g., `doc._.layout`)
2. **Getter extensions** that compute a value on-demand (e.g., `doc._.pages`)
3. **Method extensions** that take arguments (not used in spaCy-Layout)

The registration happens in the `__init__` method of the `spaCyLayout` class:

```mermaid
flowchart LR
    Doc["Doc.set_extension()"] -->|"Default Value"| DocLayout["doc._.layout (DocLayout)"]
    Doc -->|"Default Value"| DocMarkdown["doc._.markdown (str)"]
    Doc -->|"Getter Method"| DocPages["doc._.pages (get_pages)"]
    Doc -->|"Getter Method"| DocTables["doc._.tables (get_tables)"]
    
    Span["Span.set_extension()"] -->|"Default Value"| SpanLayout["span._.layout (SpanLayout)"]
    Span -->|"Default Value"| SpanData["span._.data (DataFrame)"]
    Span -->|"Getter Method"| SpanHeading["span._.heading (get_heading)"]
```

Sources: [spacy_layout/layout.py:73-80]()

## Serialization Support

Custom extension values are serialized and deserialized using the `srsly` library, which enables saving and loading documents with their layout information.

```mermaid
flowchart LR
    Register["Register Serializers"] -->|"For Dataclasses"| Dataclass["srsly.msgpack_encoders.register
    'spacy-layout.dataclass'"]
    Register -->|"For DataFrames"| DataFrame["srsly.msgpack_encoders.register
    'spacy-layout.dataframe'"]
    
    Serialize["Serialize Document"] --> DocBin["DocBin(store_user_data=True)"]
    DocBin --> Bytes["bytes data"]
    Bytes --> Deserialize["Deserialize Document"]
    Deserialize --> NewDoc["New Doc with Extensions"]
```

This enables round-trip serialization of documents with all their layout information, which can be verified in tests.

Sources: [spacy_layout/layout.py:36-40](), [tests/test_general.py:194-215]()

## Working with Extension Attributes

### Accessing Page Information

```python
# Get all pages with their spans
pages = doc._.pages
for page_layout, page_spans in pages:
    # Work with each page
    page_number = page_layout.page_no
    page_dimensions = (page_layout.width, page_layout.height)
    
    # Work with spans on this page
    for span in page_spans:
        # Calculate relative position on page
        layout = span._.layout
        rel_x = layout.x / page_layout.width
        rel_y = layout.y / page_layout.height
```

### Working with Tables

```python
# Get all tables in the document
tables = doc._.tables
for table_span in tables:
    # Get the table data as a DataFrame
    df = table_span._.data
    
    # Work with the DataFrame
    row_count = len(df)
    column_count = len(df.columns)
    
    # Access table content
    for row_idx, row in df.iterrows():
        for col_name in df.columns:
            cell_value = row[col_name]
            # Process cell value
```

### Finding Related Content by Heading

```python
# Group content by headings
heading_content = {}
for span in doc.spans[layout.attrs.span_group]:
    if span.label_ not in layout.headings:
        heading = span._.heading
        if heading:
            heading_text = heading.text
            if heading_text not in heading_content:
                heading_content[heading_text] = []
            heading_content[heading_text].append(span)
```

---

# Page: Pipeline Integration

# Pipeline Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spacy_layout/layout.py](spacy_layout/layout.py)
- [tests/test_general.py](tests/test_general.py)

</details>



This document explains how to integrate spaCy-Layout into spaCy pipelines, allowing you to leverage document structure analysis alongside spaCy's NLP capabilities. It covers integration patterns, workflow examples, and serialization considerations when using spaCy-Layout with other pipeline components. For information about custom extension attributes added to spaCy objects, see [Custom Extensions](#4.1).

## Integration Patterns

spaCy-Layout is designed to work seamlessly with spaCy pipelines through two primary integration patterns.

```mermaid
flowchart LR
    subgraph "Pattern 1: Pre-processing with spaCyLayout"
        Input1["Input Document"] --> Layout1["spaCyLayout\n__call__()"]
        Layout1 --> Doc1["Doc with\nLayout Info"]
        Doc1 --> NLP1["nlp(doc)\nPipeline Processing"]
        NLP1 --> EnrichedDoc1["Enriched Doc\nwith Layout + NLP"]
    end

    subgraph "Pattern 2: Integrated Processing"
        Input2["Input Document"] --> Layout2["spaCyLayout\nwith nlp pipeline"]
        Layout2 --> Doc2["Doc with\nLayout Info"]
        Doc2 --> |"Optional\nAdditional\nProcessing"| EnrichedDoc2["Enriched Doc"]
    end
```

Sources: [spacy_layout/layout.py:42-96](), [README.md:25-77]()

### Pattern 1: Pre-processing with spaCyLayout

In this pattern, spaCy-Layout is used as a pre-processor that creates a `Doc` object with layout information, which is then passed to a spaCy pipeline for further processing:

```python
# Initialize with a blank language model (just for tokenization)
nlp = spacy.blank("en")
layout = spaCyLayout(nlp)

# Process document to extract layout
doc = layout("./document.pdf")

# Apply full NLP pipeline to the document
nlp_full = spacy.load("en_core_web_trf")  
doc = nlp_full(doc)
```

This approach allows you to:
- Use a lightweight model for initial layout extraction
- Apply more resource-intensive NLP models only after layout is extracted
- Separate document structure analysis from linguistic analysis

Sources: [README.md:65-77]()

### Pattern 2: Integrated Processing

In this pattern, spaCy-Layout is initialized with a fully-loaded spaCy pipeline:

```python
# Load spaCy pipeline with all components
nlp = spacy.load("en_core_web_trf")
layout = spaCyLayout(nlp)

# Process document (tokenization happens inside spaCyLayout)
doc = layout("./document.pdf")
```

This approach:
- Simplifies the workflow with a single processing step
- Uses the same tokenization for layout and linguistic analysis
- May be more memory-efficient in some cases

Sources: [README.md:25-45](), [spacy_layout/layout.py:82-88]()

## Document Flow in an Integrated Pipeline

The following sequence diagram shows how documents flow through an integrated pipeline:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Layout as "spaCyLayout"
    participant Docling as "DocumentConverter"
    participant SpacyNLP as "spaCy NLP Object"
    participant Doc as "Doc Object"
    
    App->>Layout: __call__(document_path)
    Layout->>Docling: convert(document_path)
    Docling-->>Layout: Return DoclingDocument
    
    Layout->>Layout: _result_to_doc()
    Note over Layout: Extract text and table items
    
    Layout->>SpacyNLP: Create Doc with text content
    SpacyNLP-->>Layout: Return tokenized Doc
    
    Layout->>Doc: Add layout spans
    Layout->>Doc: Set Doc._.layout = DocLayout
    Layout->>Doc: Process tables
    
    Layout-->>App: Return Doc with layout info
    
    opt Additional Pipeline Processing
        App->>SpacyNLP: nlp(doc)
        SpacyNLP->>Doc: Apply pipeline components
        SpacyNLP-->>App: Return enriched Doc
    end
```

Sources: [spacy_layout/layout.py:132-161](), [spacy_layout/layout.py:163-197]()

## Using spaCy-Layout with Other Pipeline Components

spaCy-Layout can be used with standard spaCy pipeline components, enabling powerful document analysis workflows.

```mermaid
flowchart TD
    subgraph "Document Sources"
        PDF["PDF Documents"]
        DOCX["Word Documents"]
        Other["Other Formats"]
    end
    
    subgraph "Layout Processing"
        Layout["spaCyLayout"]
        DocConverter["DocumentConverter"]
    end
    
    subgraph "spaCy Pipeline Components"
        Tokenizer["Tokenizer"]
        Tagger["Part-of-Speech Tagger"]
        Parser["Dependency Parser"]
        NER["Named Entity Recognition"]
        TextCat["Text Categorizer"]
    end
    
    subgraph "Applications"
        InfoExtract["Information Extraction"]
        Search["Semantic Search"]
        RAG["Retrieval Augmented Generation"]
        QA["Question Answering"]
    end
    
    PDF --> Layout
    DOCX --> Layout
    Other --> Layout
    
    Layout --> DocConverter
    DocConverter --> Layout
    
    Layout --> DocWithLayout["Doc with Layout Information"]
    
    DocWithLayout --> Tokenizer --> Tagger --> Parser --> NER --> TextCat
    
    Tokenizer --> StructuredDoc["Enriched Doc\nwith Layout + NLP"]
    Tagger --> StructuredDoc
    Parser --> StructuredDoc
    NER --> StructuredDoc
    TextCat --> StructuredDoc
    
    StructuredDoc --> InfoExtract
    StructuredDoc --> Search
    StructuredDoc --> RAG
    StructuredDoc --> QA
```

Sources: [README.md:5-8](), [README.md:65-77]()

### Important Considerations

When integrating spaCy-Layout with other pipeline components:

1. **Tokenization consistency**: spaCy-Layout performs tokenization during layout extraction. When using Pattern 1, ensure tokenization compatibility between the layout tokenizer and the NLP pipeline tokenizer.

2. **Section awareness**: Pipeline components operate on the entire text without inherent awareness of document structure. For section-aware analysis, use the layout spans to process sections separately.

3. **Table handling**: Tables are represented as spans with special attributes. Pipeline components will see the table text (either the default "TABLE" placeholder or custom text defined by the `display_table` parameter).

Sources: [spacy_layout/layout.py:173-184](), [README.md:79-89]()

## Serialization in Integrated Pipelines

Serializing documents with layout information requires special consideration due to the custom extension attributes.

```mermaid
flowchart LR
    subgraph "Serialization Process"
        LayoutDoc["Doc with\nLayout Info"] --> |"DocBin with\nstore_user_data=True"| BinaryData["Binary Data"]
        BinaryData --> |"DocBin.from_bytes()"| DeserializedDoc["Deserialized Doc"]
    end
    
    subgraph "Extension Registration"
        InitLayout["Initialize\nspaCyLayout"] --> RegisterExt["Register Extensions"]
        RegisterExt --> DeserializedDoc
    end
```

Sources: [README.md:100-118](), [tests/test_general.py:194-215]()

### Serialization Example

When serializing and deserializing documents with layout information:

1. Use `DocBin` with `store_user_data=True` to preserve extension attributes
2. Initialize `spaCyLayout` before deserializing to register the extension attributes
3. Load the documents from the binary file

```python
# Serialize
docs = layout.pipe(["one.pdf", "two.pdf", "three.pdf"])
doc_bin = DocBin(docs=docs, store_user_data=True)
doc_bin.to_disk("./file.spacy")

# Deserialize
layout = spaCyLayout(nlp)  # Register extensions first
doc_bin = DocBin(store_user_data=True).from_disk("./file.spacy")
docs = list(doc_bin.get_docs(nlp.vocab))
```

Sources: [README.md:100-118](), [tests/test_general.py:194-215]()

## Batch Processing with Integrated Pipelines

For processing large volumes of documents efficiently, use the `pipe` method, which works similarly to spaCy's own pipe method:

```mermaid
flowchart LR
    subgraph "Batch Processing"
        PDFs["Document\nSources"] --> LayoutPipe["layout.pipe()"]
        LayoutPipe --> |"Doc objects"| DocStream["Stream of\nDocs with Layout"]
        DocStream --> |"Optional\nPipeline Processing"| NLPPipe["nlp.pipe()"]
        NLPPipe --> EnrichedDocs["Enriched Docs"]
    end
```

Sources: [spacy_layout/layout.py:104-125](), [README.md:57-64]()

### Context Passing

The `pipe` method supports context passing with the `as_tuples` parameter, allowing you to associate metadata with each document:

```python
sources = [("document1.pdf", {"id": 1}), ("document2.pdf", {"id": 2})]
for doc, context in layout.pipe(sources, as_tuples=True):
    print(f"Document ID: {context['id']}")
    # Process doc with pipeline
    doc = nlp(doc)
```

Sources: [spacy_layout/layout.py:104-125](), [tests/test_general.py:77-83]()

## Technical Implementation Details

The integration between spaCy-Layout and spaCy pipelines relies on several key mechanisms:

1. **Custom extension registration**: During initialization, spaCy-Layout registers custom extension attributes on `Doc` and `Span` objects [spacy_layout/layout.py:73-80]()

2. **Tokenization**: spaCy-Layout uses the tokenizer from the provided `nlp` object to ensure compatibility with the pipeline [spacy_layout/layout.py:173-184]()

3. **Span creation**: Layout information is stored as spans in a `SpanGroup` named "layout" by default [spacy_layout/layout.py:185-197]()

4. **Serialization support**: Custom encoders and decoders are registered for layout objects to enable serialization [spacy_layout/layout.py:36-40]()

Sources: [spacy_layout/layout.py:36-40](), [spacy_layout/layout.py:73-80](), [spacy_layout/layout.py:173-184](), [spacy_layout/layout.py:185-197]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document provides essential information for developers who want to contribute to or extend the spaCy-layout library. It covers development environment setup, architectural overview, extension points, testing process, and contribution guidelines. For general usage instructions, see [Overview](#1), and for API details, see [Core Components](#2).

## Development Environment Setup

### Prerequisites and Installation

To set up a development environment for spaCy-layout:

1. Ensure you have Python 3.10+ installed (required as noted in [README.md:19]())
2. Clone the repository
3. Install in development mode:

```bash
git clone https://github.com/explosion/spacy-layout.git
cd spacy-layout
pip install -e .
pip install pytest
```

### Project Structure

```mermaid
graph TD
    subgraph "Project Organization"
        MS["Main Source<br>spacy_layout/"]
        Tests["Tests<br>tests/"]
        CI["CI Configuration<br>.github/workflows/"]
        Docs["Documentation<br>README.md"]
    end
    
    subgraph "Source Components"
        Core["Core Module<br>__init__.py"]
        Layout["Layout Types<br>data.py"]
        Utils["Utilities<br>util.py"]
    end
    
    MS --> Core
    MS --> Layout
    MS --> Utils
    Tests --> TestFiles["Test Files"]
    CI --> TestWorkflow["test.yml"]
    CI --> PublishWorkflow["publish.yml"]
```

Sources: [.github/workflows/test.yml](), [.github/workflows/publish.yml]()

## Architecture Overview

The spaCy-layout library connects document processing (via Docling) with spaCy's NLP capabilities, providing a seamless workflow for processing structured documents.

### Core Components and Extension Points

```mermaid
graph TD
    subgraph "Developer Extension Points"
        CE["Custom Extensions<br>attrs parameter"]
        TF["Table Formatters<br>display_table parameter"]
        PI["Pipeline Integration<br>with other spaCy components"]
        CO["Conversion Options<br>docling_options parameter"]
    end
    
    subgraph "spaCy-Layout Core"
        SC["spaCyLayout Class"]
        DT["Layout Types<br>DocLayout/PageLayout/SpanLayout"]
        SU["Serialization Utilities"]
    end
    
    subgraph "External Dependencies"
        SP["spaCy"]
        DL["Docling"]
        PD["pandas"]
        SR["srsly"]
    end
    
    CE --> SC
    TF --> SC
    PI --> SC
    CO --> SC
    
    SC --> DT
    SC --> SU
    SC --> SP
    SC --> DL
    SC --> PD
    SU --> SR
```

Sources: [README.md:173-190]()

### Document Processing Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer Code"
    participant SL as "spaCyLayout"
    participant DC as "DocumentConverter"
    participant SP as "spaCy"
    
    Dev->>SL: Initialize(nlp, ...)
    Dev->>SL: __call__(document_path)
    SL->>DC: convert(document_path)
    DC-->>SL: Return DoclingDocument
    SL->>SL: Extract text and layout
    SL->>SP: Create Doc with text
    SP-->>SL: Return Doc object
    SL->>SL: Add spans and extension attributes
    SL-->>Dev: Return enhanced Doc
    
    Note over Dev,SP: Extensibility points:<br>- Custom table display<br>- Custom attributes<br>- Document conversion options
```

Sources: [README.md:25-41]()

## Extending spaCy-layout

spaCy-layout provides several ways for developers to extend or customize its functionality.

### Custom Table Formatters

You can customize how tables are rendered in the document text by providing a `display_table` callback:

```python
def custom_table_formatter(df: pd.DataFrame) -> str:
    return f"Table with {len(df)} rows and columns: {', '.join(df.columns)}"

layout = spaCyLayout(nlp, display_table=custom_table_formatter)
```

Sources: [README.md:91-98]()

### Custom Attributes

The extension attributes can be renamed by providing an `attrs` dictionary:

| Default Attribute | Description |
|-------------------|-------------|
| `doc_layout` | Layout features of the document |
| `doc_pages` | Pages in the document and spans they contain |
| `doc_tables` | All tables in the document |
| `doc_markdown` | Markdown representation of the document |
| `span_layout` | Layout features of a layout span |
| `span_data` | The extracted data for table spans |
| `span_heading` | Closest heading to a span |
| `span_group` | Name of the span group for layout spans |

Sources: [README.md:186-187]()

### Integration with spaCy Pipeline

spaCy-layout can be integrated with other spaCy pipeline components:

```python
# Load a pre-trained spaCy pipeline
nlp = spacy.load("en_core_web_trf")
layout = spaCyLayout(nlp)

# Process document with layout extraction
doc = layout("document.pdf")

# Apply linguistic analysis pipeline components
doc = nlp(doc)
```

Sources: [README.md:69-77]()

### Docling Conversion Options

You can customize how Docling converts documents by providing `docling_options`:

```python
layout = spaCyLayout(nlp, docling_options={
    InputFormat.PDF: PDFOptions(
        extract_tables=True,
        merge_broken_lines=True
    )
})
```

Sources: [README.md:189]()

## Testing Process

spaCy-layout uses pytest for testing. The CI workflow automatically runs tests on pull requests and pushes to the main branch.

### Running Tests

To run the test suite:

```bash
python -m pytest tests
```

Sources: [.github/workflows/test.yml:32-36]()

### Writing Tests

When contributing to spaCy-layout, follow these testing practices:

1. Create test fixtures with sample documents
2. Test different configurations of the `spaCyLayout` class
3. Verify that layout information is correctly extracted
4. Test edge cases and error handling

## Continuous Integration and Deployment

spaCy-layout uses GitHub Actions for CI/CD.

### Test Workflow

```mermaid
flowchart TD
    Push["Push to main branch<br>or Pull Request"] --> Action["GitHub Action<br>test.yml"]
    Action --> Setup["Setup Python 3.10"]
    Setup --> Install["Install Dependencies"]
    Install --> Test["Run pytest"]
    Test --> Success["Tests Passing"] 
    Test --> Failure["Tests Failing"]
```

Sources: [.github/workflows/test.yml:1-37]()

### Release Process

```mermaid
flowchart TD
    Release["GitHub Release<br>Published"] --> Action["GitHub Action<br>publish.yml"]
    Action --> Setup["Setup Python"]
    Setup --> Build["Build Package"]
    Build --> Publish["Publish to PyPI"]
```

Sources: [.github/workflows/publish.yml:1-39]()

## Contributing Guidelines

### Pull Request Process

1. Fork the repository
2. Create a branch for your feature
3. Implement your changes with tests
4. Ensure all tests pass
5. Submit a pull request

### Code Style and Documentation

- Follow PEP 8 style guidelines
- Include docstrings for new functions and classes
- Add examples for new features
- Update relevant documentation

### Versioning

spaCy-layout follows semantic versioning:
- MAJOR version for incompatible API changes
- MINOR version for new features
- PATCH version for bug fixes

## Troubleshooting Common Development Issues

### Extension Attributes Not Available

When loading serialized documents, you must initialize `spaCyLayout` first to register the extension attributes:

```python
# Required before loading serialized docs
layout = spaCyLayout(nlp)

doc_bin = DocBin(store_user_data=True).from_disk("./file.spacy")
docs = list(doc_bin.get_docs(nlp.vocab))
```

Sources: [README.md:111-118]()

### Processing Large Documents

For memory-efficient processing of large documents, use the `pipe` method:

```python
paths = ["one.pdf", "two.pdf", "three.pdf"]
for doc in layout.pipe(paths):
    # Process each document
    print(doc._.layout)
```

Sources: [README.md:58-64]()

### Document-specific Optimization

Different document types may require different conversion options. Customize the `docling_options` parameter to address format-specific issues.

## Performance Considerations

### Serialization for Caching Results

To avoid re-processing documents:

```python
from spacy.tokens import DocBin

docs = layout.pipe(["one.pdf", "two.pdf"])
doc_bin = DocBin(docs=docs, store_user_data=True)
doc_bin.to_disk("./processed_docs.spacy")
```

Sources: [README.md:104-110]()

### Batch Processing

For large document collections, use the `pipe` method with batching:

```python
all_docs = []
for doc in layout.pipe(document_paths):
    all_docs.append(doc)
```

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/simple.docx](tests/data/simple.docx)
- [tests/data/simple.pdf](tests/data/simple.pdf)
- [tests/data/table.pdf](tests/data/table.pdf)
- [tests/data/table_document_index.pdf](tests/data/table_document_index.pdf)
- [tests/test_general.py](tests/test_general.py)

</details>



This page covers the testing infrastructure for spaCy-Layout, explaining how the test suite is organized, how to run tests, and how to extend tests with new functionality. It focuses on the practical aspects of verifying the correct behavior of the library's components.

Sources: [tests/test_general.py:1-216]()

## Test Architecture

The spaCy-Layout test suite is built on [pytest](https://docs.pytest.org/), a popular Python testing framework. Tests are organized into functional categories and use fixtures to set up common test dependencies.

### Test System Architecture

```mermaid
graph TD
    subgraph "Test Environment"
        pytest["pytest Runner"]
        fixtures["Test Fixtures<br>nlp, span_labels"]
        testData["Test Data<br>PDF/DOCX files"]
        testFunctions["Test Functions"]
    end
    
    subgraph "spaCy-Layout System"
        spaCyLayout["spaCyLayout class"]
        docTypes["DocLayout/PageLayout/SpanLayout"]
        docling["Docling Document Converter"]
    end
    
    pytest --> testFunctions
    fixtures --> testFunctions
    testData --> testFunctions
    testFunctions --> spaCyLayout
    spaCyLayout --> docTypes
    spaCyLayout --> docling
    
    testFunctions -- "Asserts expected behavior" --> spaCyLayout
```

Sources: [tests/test_general.py:1-35]()

### Test Data Flow

```mermaid
sequenceDiagram
    participant T as "Test Functions"
    participant F as "Test Fixtures"
    participant L as "spaCyLayout"
    participant C as "Document Converter"
    participant D as "Doc with Layout"
    
    T->>F: Get blank nlp model
    F-->>T: Return nlp model
    T->>L: Create spaCyLayout(nlp)
    T->>L: Process test document (PDF/DOCX)
    L->>C: Convert document
    C-->>L: Return structured representation
    L->>L: Extract layout information
    L-->>T: Return Doc with layout
    T->>D: Assert layout properties
    T->>D: Assert table data
    T->>D: Assert serialization
```

Sources: [tests/test_general.py:35-85]()

## Test Fixtures

The test suite defines reusable fixtures to simplify test setup:

```mermaid
graph LR
    subgraph "Test Fixtures"
        nlp["nlp: Returns blank spaCy model"]
        spanLabels["span_labels: Returns doc item labels"]
    end
    
    subgraph "Test Functions"
        testGeneral["test_general"]
        testPages["test_pages"]
        testSimple["test_simple"]
        testTable["test_table"]
        testSerialization["test_serialize_roundtrip"]
    end
    
    nlp --> testGeneral
    nlp --> testPages
    nlp --> testSimple
    nlp --> testTable
    nlp --> testSerialization
    spanLabels --> testGeneral
```

Sources: [tests/test_general.py:25-32]()

## Test Data

The test suite uses a variety of test documents to verify different functionality:

| File | Purpose |
|------|---------|
| `starcraft.pdf` | Multi-page PDF for testing pagination |
| `simple.pdf` | Simple PDF for basic layout testing |
| `simple.docx` | Word document for testing DOCX support |
| `table.pdf` | PDF with tables for testing table extraction |
| `table_document_index.pdf` | PDF with document index tables |

These files are loaded as test inputs to verify the correct behavior of various components.

```python
PDF_STARCRAFT = Path(__file__).parent / "data" / "starcraft.pdf"
PDF_SIMPLE = Path(__file__).parent / "data" / "simple.pdf"
DOCX_SIMPLE = Path(__file__).parent / "data" / "simple.docx"
PDF_SIMPLE_BYTES = PDF_SIMPLE.open("rb").read()
PDF_TABLE = Path(__file__).parent / "data" / "table.pdf"
PDF_INDEX = Path(__file__).parent / "data" / "table_document_index.pdf"
```

Sources: [tests/test_general.py:17-22](), [tests/data/table.pdf:1-226](), [tests/data/simple.pdf:1-141](), [tests/data/table_document_index.pdf:1-435]()

## Test Categories

The test suite covers several functional categories to ensure comprehensive testing of the library.

### General Functionality

Tests that verify the basic functionality of the `spaCyLayout` class, ensuring that it correctly processes documents and extracts layout information. These tests check that the returned `Doc` contains properly structured layout data.

```python
@pytest.mark.parametrize("path", [PDF_STARCRAFT, PDF_SIMPLE, PDF_SIMPLE_BYTES])
def test_general(path, nlp, span_labels):
    layout = spaCyLayout(nlp)
    doc = layout(path)
    assert isinstance(doc._.get(layout.attrs.doc_layout), DocLayout)
    for span in doc.spans[layout.attrs.span_group]:
        assert span.text
        assert span.label_ in span_labels
        assert isinstance(span._.get(layout.attrs.span_layout), SpanLayout)
```

Sources: [tests/test_general.py:35-43]()

### Page Handling

Tests that verify the correct pagination of documents, ensuring that page numbers are consistent and that spans are correctly associated with pages.

```python
@pytest.mark.parametrize("path, pg_no", [(PDF_STARCRAFT, 6), (PDF_SIMPLE, 1)])
def test_pages(path, pg_no, nlp):
    layout = spaCyLayout(nlp)
    doc = layout(path)
    result = layout.get_pages(doc)
    assert len(result) == pg_no
    assert result[0][0].page_no == 1
    # Additional assertions for number of spans on pages
```

Sources: [tests/test_general.py:46-58]()

### Document Processing

Tests that verify document processing for different file formats and configurations.

```mermaid
graph TD
    subgraph "Document Processing Tests"
        testSimple["test_simple<br>Verifies basic document processing"]
        testPipe["test_simple_pipe<br>Verifies batch processing"]
        testPipeAsTuples["test_simple_pipe_as_tuples<br>Tests context passing"]
    end
    
    subgraph "Test Cases"
        pdfFormat["PDF format"]
        docxFormat["DOCX format"]
        separator["Text separator options"]
        batching["Document batching"]
        context["Context passing"]
    end
    
    testSimple --> pdfFormat
    testSimple --> docxFormat
    testSimple --> separator
    testPipe --> batching
    testPipeAsTuples --> context
```

Sources: [tests/test_general.py:61-83]()

### Table Handling

Tests that verify the extraction and representation of tables from documents, ensuring that table data is correctly parsed and accessible.

```python
def test_table(nlp):
    layout = spaCyLayout(nlp)
    doc = layout(PDF_TABLE)
    assert len(doc._.get(layout.attrs.doc_tables)) == 1
    table = doc._.get(layout.attrs.doc_tables)[0]
    assert table.text == TABLE_PLACEHOLDER
    df = table._.get(layout.attrs.span_data)
    assert df.columns.tolist() == ["Name", "Type", "Place of birth"]
    # Additional assertions for table data
```

Sources: [tests/test_general.py:86-113]()

### Coordinate Handling

Tests that verify the correct handling of coordinates and bounding boxes, ensuring that coordinate transformations are accurate.

```python
@pytest.mark.parametrize(
    "box,page_height,expected",
    [
        (
            (200.0, 50.0, 100.0, 400.0, CoordOrigin.BOTTOMLEFT),
            1000.0,
            (100.0, 800.0, 300.0, 150.0),
        ),
        # Additional test cases
    ],
)
def test_bounding_box(box, page_height, expected):
    top, bottom, left, right, origin = box
    bbox = BoundingBox(t=top, b=bottom, l=left, r=right, coord_origin=origin)
    assert get_bounding_box(bbox, page_height) == expected
```

Sources: [tests/test_general.py:142-176]()

### Serialization

Tests that verify the serialization and deserialization of layout objects, ensuring that layout information can be saved and loaded correctly.

```python
def test_serialize_objects():
    span_layout = SpanLayout(x=10, y=20, width=30, height=40, page_no=1)
    doc_layout = DocLayout(pages=[PageLayout(page_no=1, width=500, height=600)])
    bytes_data = srsly.msgpack_dumps({"span": span_layout, "doc": doc_layout})
    data = srsly.msgpack_loads(bytes_data)
    assert isinstance(data, dict)
    assert data["span"] == span_layout
    assert data["doc"] == doc_layout
    # Additional assertions for DataFrame serialization
```

```python
@pytest.mark.parametrize("path", [PDF_SIMPLE, PDF_TABLE])
def test_serialize_roundtrip(path, nlp):
    layout = spaCyLayout(nlp)
    doc = layout(path)
    doc_bin = DocBin(store_user_data=True)
    doc_bin.add(doc)
    bytes_data = doc_bin.to_bytes()
    new_doc_bin = DocBin().from_bytes(bytes_data)
    new_doc = list(new_doc_bin.get_docs(nlp.vocab))[0]
    # Verify layout spans and tables are preserved
```

Sources: [tests/test_general.py:179-215]()

## Running Tests

To run the tests for spaCy-Layout, you can use pytest from the root directory of the project:

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_general.py

# Run specific test function
pytest tests/test_general.py::test_table

# Run with verbosity for more details
pytest -v
```

The test suite is designed to be self-contained and uses the test data files in the `tests/data/` directory. No external resources are required.

## Extending Tests

When adding new functionality to spaCy-Layout, you should also add corresponding tests. Follow these guidelines:

1. **Test Data**: Add representative test documents to the `tests/data/` directory.
2. **Test Functions**: Create appropriately named test functions that verify specific behaviors.
3. **Parameterization**: Use `@pytest.mark.parametrize` for testing multiple cases.
4. **Assertions**: Make clear assertions that verify both the structure and content of results.

### Test Structure Template

```python
def test_new_feature(nlp):
    # Arrange
    layout = spaCyLayout(nlp, new_option=True)
    
    # Act
    doc = layout(test_document)
    
    # Assert
    assert doc._.some_property == expected_value
    # Additional assertions
```

Sources: [tests/test_general.py:1-216]()

## Test Coverage

The current test suite covers:

1. Basic document processing for PDF and DOCX
2. Document pagination
3. Table extraction and representation
4. Custom table display formatting
5. Coordinate system transformations
6. Serialization and deserialization

When adding new features, ensure that all code paths are covered by tests, especially edge cases and error handling.

```mermaid
graph LR
    subgraph "Test Coverage Areas"
        docProcessing["Document Processing"]
        layoutExtraction["Layout Extraction"]
        tableHandling["Table Handling"]
        coordinates["Coordinate Handling"]
        serialization["Serialization"]
    end
    
    subgraph "spaCy-Layout Components"
        spaCyLayout["spaCyLayout class"]
        docLayout["DocLayout class"]
        pageLayout["PageLayout class"]
        spanLayout["SpanLayout class"]
        converter["Document Converter"]
    end
    
    docProcessing --> spaCyLayout
    docProcessing --> converter
    layoutExtraction --> spaCyLayout
    layoutExtraction --> docLayout
    layoutExtraction --> pageLayout
    layoutExtraction --> spanLayout
    tableHandling --> spaCyLayout
    coordinates --> spanLayout
    serialization --> docLayout
    serialization --> pageLayout
    serialization --> spanLayout
```

Sources: [tests/test_general.py:1-216]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [setup.cfg](setup.cfg)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) workflows used in the spaCy-layout project. It covers the automated testing, building, and publishing processes implemented through GitHub Actions, providing developers with an understanding of how code changes are validated and releases are published.

For information about contributing to the project, see [Contributing](#5.3). For testing details, see [Testing](#5.1).

## CI/CD Overview

The spaCy-layout project utilizes GitHub Actions to automate testing and deployment workflows. These workflows ensure code quality and streamline the release process.

```mermaid
flowchart TB
    subgraph "Continuous Integration"
        push["Push to main branch<br>or Pull Request"] --> tests["Run Tests Workflow"]
        tests --> testResult{Tests Pass?}
        testResult -->|Yes| ready["Code Ready<br>for Release"]
        testResult -->|No| fix["Fix Issues"]
        fix --> push
    end
    
    subgraph "Continuous Deployment"
        release["Create GitHub Release"] --> publish["Run Publish Workflow"]
        publish --> build["Build Package"]
        build --> pypi["Publish to PyPI"]
    end
    
    ready -->|"Version Bump<br>in setup.cfg"| release
```

Sources: [.github/workflows/test.yml:1-37](), [.github/workflows/publish.yml:1-39](), [setup.cfg:1-42]()

## Continuous Integration Workflow

The CI workflow automatically runs tests whenever code is pushed to the main branch or when a pull request is opened. This ensures that code changes don't break existing functionality.

### Trigger Conditions

The test workflow is triggered under the following conditions:
- Push to the main branch (excluding markdown file changes)
- Pull request (excluding markdown file changes)
- Manual trigger via workflow_dispatch

```mermaid
flowchart LR
    subgraph "test.yml"
        push["Push to main"] -->|"Trigger"| workflow["Test Workflow"]
        pr["Pull Request"] -->|"Trigger"| workflow
        manual["Manual Trigger<br>workflow_dispatch"] -->|"Trigger"| workflow
        
        workflow --> setup["Setup Python 3.10"]
        setup --> install["Install Dependencies"]
        install --> test["Run pytest"]
        test --> result{Tests Pass?}
        result -->|"Yes"| success["Success"]
        result -->|"No"| failure["Failure"]
    end
```

Sources: [.github/workflows/test.yml:3-12]()

### Test Execution Process

The test workflow performs the following steps:
1. Checks out the repository code
2. Sets up Python 3.10 with pip caching
3. Installs the project in development mode (`-e .`)
4. Installs pytest
5. Runs the test suite

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant Runner as "Ubuntu Runner"
    participant Pip as "pip"
    participant Pytest as "pytest"
    
    GH->>Runner: Start Ubuntu runner
    Runner->>Runner: actions/checkout@v4
    Runner->>Runner: actions/setup-python@v5
    Runner->>Pip: pip install -U pip
    Runner->>Pip: pip install -e .
    Runner->>Pip: pip install pytest
    Runner->>Pytest: python -m pytest tests
    Pytest-->>Runner: Return test results
    Runner-->>GH: Report job status
```

Sources: [.github/workflows/test.yml:15-36]()

## Continuous Deployment Workflow

The CD workflow is responsible for building and publishing the package to PyPI when a new release is created on GitHub.

### Trigger Conditions

The publish workflow is triggered under the following conditions:
- When a GitHub release is published
- Manual trigger via workflow_dispatch

```mermaid
flowchart LR
    subgraph "publish.yml"
        release["GitHub Release<br>is published"] -->|"Trigger"| workflow["Publish Workflow"]
        manual["Manual Trigger<br>workflow_dispatch"] -->|"Trigger"| workflow
        
        workflow --> setup["Setup Python 3.10"]
        setup --> install["Install build"]
        install --> build["Build Package"]
        build --> publish["Publish to PyPI"]
    end
```

Sources: [.github/workflows/publish.yml:3-7]()

### Package Publishing Process

The publish workflow performs the following steps:
1. Checks out the repository code
2. Sets up Python 3.10
3. Installs build dependencies
4. Builds the package using `python -m build`
5. Publishes the package to PyPI using trusted publishing

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant Runner as "Ubuntu Runner"
    participant Build as "build tool"
    participant PyPI as "PyPI Registry"
    
    GH->>Runner: Start Ubuntu runner
    Runner->>Runner: actions/checkout@v4
    Runner->>Runner: actions/setup-python@v3
    Runner->>Runner: pip install build
    Runner->>Build: python -m build
    Build-->>Runner: Generate sdist and wheel
    Runner->>PyPI: pypa/gh-action-pypi-publish
    PyPI-->>Runner: Confirm publication
    Runner-->>GH: Report job status
```

Sources: [.github/workflows/publish.yml:11-38]()

## Release Process

To create a new release of spaCy-layout, the following process should be followed:

1. Update the version number in `setup.cfg`
2. Create and publish a new GitHub release
3. The publish workflow will automatically build and publish the package to PyPI

### Version Management

The version number is defined in the `setup.cfg` file and follows semantic versioning principles. At the time of writing, the current version is `0.0.12`.

```mermaid
flowchart TD
    update["Update Version in setup.cfg"] --> commit["Commit and Push Changes"]
    commit --> tag["Create GitHub Release<br>with Tag v{version}"]
    tag --> workflow["Publish Workflow<br>Triggered Automatically"]
    workflow --> pypi["Package Published<br>to PyPI"]
    pypi --> install["Available for Installation<br>pip install spacy-layout"]
```

Sources: [setup.cfg:1-2](), [.github/workflows/publish.yml:1-39]()

## Environment and Permissions

The CI/CD workflows run in a controlled environment with specific permissions to ensure security.

| Workflow | Environment | Permissions |
|----------|-------------|-------------|
| Test     | Ubuntu Latest, Python 3.10 | Repository read |
| Publish  | Ubuntu Latest, Python 3.10 | Repository read, ID token write (for trusted publishing) |

The publish workflow uses PyPI's trusted publishing mechanism, which leverages OpenID Connect (OIDC) for secure authentication between GitHub Actions and PyPI without storing API tokens.

Sources: [.github/workflows/test.yml:15-24](), [.github/workflows/publish.yml:12-19]()

## Dependencies

The CI/CD workflows depend on the following GitHub Actions:

- `actions/checkout`: Checks out the repository
- `actions/setup-python`: Sets up Python environment
- `pypa/gh-action-pypi-publish`: Publishes packages to PyPI

The build process utilizes the Python `build` package to create both source distributions (sdist) and wheel distributions as configured in `setup.cfg`.

Sources: [.github/workflows/test.yml:19-24](), [.github/workflows/publish.yml:22-32](), [setup.cfg:37-41]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides guidelines for contributing to the spaCy-Layout project, which extends spaCy to handle structured documents like PDFs and Word documents. The guide covers development setup, contribution workflow, code standards, and the pull request process. For information about testing infrastructure, see [Testing](#5.1), and for CI/CD workflows, see [CI/CD Workflows](#5.2).

## Development Environment Setup

### Prerequisites

Before contributing to spaCy-Layout, ensure you have the following:

- Python 3.10 or above
- Git
- A GitHub account
- Knowledge of spaCy and document processing concepts

### Installation for Development

```bash
# Fork and clone the repository
git clone https://github.com/YOUR-USERNAME/spacy-layout.git
cd spacy-layout

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode with all dependencies
pip install -e ".[dev]"
```

Sources: [README.md:17-23]()

## Project Architecture

The diagram below illustrates the main components of spaCy-Layout and their relationships, which is helpful to understand before making contributions:

```mermaid
classDiagram
    class "spaCyLayout" {
        +__init__(nlp, separator, attrs, headings, display_table, docling_options)
        +__call__(source): Doc
        +pipe(sources, as_tuples): Iterator[Doc]
        +get_pages(doc): List[tuple[PageLayout, List[Span]]]
        +get_heading(span): Span
        +get_tables(doc): List[Span]
    }
    
    class "Doc" {
        +text
        +spans["layout"]
        +_.layout: DocLayout
        +_.pages: List[tuple[PageLayout, List[Span]]]
        +_.tables: List[Span]
        +_.markdown: str
    }
    
    class "Span" {
        +text
        +label_
        +label
        +id
        +_.layout: SpanLayout
        +_.heading: Span
        +_.data: DataFrame
    }
    
    class "DocLayout" {
        +pages: List[PageLayout]
        +from_dict(dict): DocLayout
    }
    
    class "PageLayout" {
        +page_no: int
        +width: float
        +height: float
        +from_dict(dict): PageLayout
    }
    
    class "SpanLayout" {
        +x: float
        +y: float
        +width: float
        +height: float
        +page_no: int
        +from_dict(dict): SpanLayout
    }
    
    "spaCyLayout" --> "Doc": creates
    "Doc" "1" --> "*" "Span": contains
    "Doc" "1" --> "1" "DocLayout": has
    "DocLayout" "1" --> "*" "PageLayout": contains
    "Span" "1" --> "0..1" "SpanLayout": has
    "Span" "0..1" --> "0..1" "Span": heading
```

Sources: [README.md:172-190]()

## Document Processing Flow

Understanding how documents flow through the system is important when contributing new features or fixing bugs:

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "spaCyLayout" as SL
    participant "DocumentConverter" as DC
    participant "spaCy" as SpaCy
    
    User->>SL: __call__(pdf_path)
    SL->>DC: convert(pdf_path)
    DC-->>SL: Return DoclingDocument
    SL->>SL: _result_to_doc(document)
    SL->>SL: Extract text items & table items
    SL->>SpaCy: Create Doc with text
    SpaCy-->>SL: Return Doc object
    SL->>SL: Add layout spans to Doc
    SL->>SL: Set Doc._.layout = DocLayout
    SL->>SL: Set Span._.layout = SpanLayout for each span
    SL->>SL: Process tables and set Span._.data
    SL-->>User: Return Doc with layout info
```

Sources: [README.md:192-226]()

## Contribution Workflow

### Finding Issues to Work On

1. Browse the [GitHub Issues page](https://github.com/explosion/spacy-layout/issues) for open issues
2. Look for issues labeled with "good first issue" or "help wanted"
3. Comment on an issue to indicate you're working on it

### Fork and Clone Workflow

```mermaid
flowchart TD
    A["Original Repository<br>explosion/spacy-layout"] --> |"Fork"| B["Your Fork<br>username/spacy-layout"]
    B --> |"git clone"| C["Local Repository"]
    C --> |"git checkout -b feature-branch"| D["Feature Branch"]
    D --> |"Make changes"| E["Commit Changes"]
    E --> |"git push origin feature-branch"| F["Push to Your Fork"]
    F --> |"Create Pull Request"| A
```

### Branching Strategy

- Use descriptive branch names that reflect the changes you're making
- Prefix branches with appropriate identifiers:
  - `feature/` for new features
  - `bugfix/` for bug fixes
  - `docs/` for documentation changes
  - `test/` for changes to tests

## Code Standards and Guidelines

### Code Style

- Follow PEP 8 style guidelines for Python code
- Use type hints where appropriate
- Keep functions and methods focused on a single responsibility
- Write descriptive variable and function names

### Documentation

- Add docstrings to all public functions, classes, and methods
- Update the README.md if necessary
- Include examples for new features

### Testing

- Write unit tests for new features
- Ensure all existing tests pass before submitting a PR
- Test your changes with different document types if applicable

## Pull Request Process

1. Ensure all tests pass locally
2. Create a pull request against the `main` branch
3. Fill in the PR template with:
   - A reference to the issue being addressed (if applicable)
   - A description of the changes made
   - Any notes on implementation decisions
4. Wait for review from maintainers
5. Address any feedback from code reviews
6. Once approved, a maintainer will merge your PR

## License Considerations

All contributions to spaCy-Layout are released under the MIT License. By submitting a pull request, you agree to license your contributions under the same license.

Sources: [LICENSE:1-21]()

## Adding New Features

When adding new features to spaCy-Layout, consider how they fit into the existing architecture:

```mermaid
flowchart LR
    A["Document Sources<br>(PDF/Word/etc)"] --> B["Docling<br>Document Converter"]
    B --> C["DoclingDocument"]
    C --> D["spaCyLayout"]
    E["spaCy NLP Object"] --> D
    D --> F["Doc with<br>Layout Information"]
    F --> G["Further Processing"]
    
    subgraph "Extension Points"
        H["Custom Table Display"]
        I["Layout Attributes"]
        J["Additional Extensions"]
    end
    
    H --> D
    I --> D
    J --> D
```

When extending the codebase, consider these common extension points:
- Custom table display functions
- New layout attributes
- Integration with other spaCy components

Sources: [README.md:25-57](), [README.md:79-98]()

## Example of a Good Contribution

A good contribution typically includes:

1. Code changes that follow the project's style
2. Documentation updates
3. Tests for new functionality
4. A clear description of what problem it solves
5. Examples of usage if applicable

## Getting Help

If you have questions about contributing:

1. Open a discussion on GitHub
2. Ask specific questions in related issues
3. Reach out to the maintainers for clarification

Remember that the spaCy-Layout project is part of the broader spaCy ecosystem, so the contribution standards should align with those of spaCy while addressing the specific needs of document layout processing.