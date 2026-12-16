<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-layout · page 4 Integration with spaCy · fetched 2026-11-22 -->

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

