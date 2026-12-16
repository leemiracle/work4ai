<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-layout · page 5 Developer Guide · fetched 2026-11-22 -->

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

