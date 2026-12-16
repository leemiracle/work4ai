<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/marker · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/scripts.yml](.github/workflows/scripts.yml)
- [data/images/olmocr_bench.png](data/images/olmocr_bench.png)
- [signatures/version1/cla.json](signatures/version1/cla.json)
- [tests/builders/test_garbled_pdf.py](tests/builders/test_garbled_pdf.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/processors/test_document_toc_processor.py](tests/processors/test_document_toc_processor.py)
- [tests/utils.py](tests/utils.py)

</details>



This guide is intended for developers who want to contribute to or extend the Marker codebase. It covers the development environment setup, architectural patterns, testing framework, and extension mechanisms.

For information about using Marker as an end user, see [User Guide](#3). For architectural details from a user perspective, see [Architecture Overview](#4). For extending Marker with custom components, see [Extending Marker](#7.2).

## Development Environment Setup

### Prerequisites

Before contributing to Marker, ensure you have:

- **Python 3.11**: Recommended for CI compatibility [ .github/workflows/ci.yml:20]().
- **uv**: Used for high-speed dependency management and virtual environments [ .github/workflows/ci.yml:14-15]().
- **GPU Access**: CI runs on `t4_gpu` runners [ .github/workflows/ci.yml:7]().
- **System Dependencies**: Required libraries include `libpango`, `libharfbuzz`, `libcairo2`, and `shared-mime-info` [ .github/workflows/ci.yml:13]().

### Installation for Development

Clone the repository and set up the development environment using `uv`:

```bash
# Clone the repository
git clone https://github.com/datalab-to/marker.git
cd marker

# Install dependencies with dev group and full extras
uv sync --frozen --group dev --extra full
```

Key development tools integrated into the environment:

| Tool | Purpose | Source |
|---------|---------|-------|
| `pytest` | Core testing framework | [tests/conftest.py:7]() |
| `datasets` | Loading test PDFs from HuggingFace (`datalab-to/pdfs`) | [tests/conftest.py:68]() |
| `PIL/Pillow` | Synthetic image generation for unit tests | [tests/conftest.py:153-157]() |
| `uv` | Modern dependency and virtualenv management | [ .github/workflows/ci.yml:14-15]() |

Sources: [ .github/workflows/ci.yml:1-28](), [tests/conftest.py:1-25]()

## Core Architecture for Developers

Marker uses a registry-based architecture where components are discovered and instantiated dynamically based on configuration.

### Component Lifecycle and Test Integration

The following diagram bridges the "Natural Language Space" of a test run to the "Code Entity Space" of the system.

**Test-to-Code Entity Mapping**
```mermaid
graph TD
    subgraph "Test Execution Context (tests/conftest.py)"
        direction TB
        FixtureModel["model_dict fixture"]
        FixtureDoc["pdf_document fixture"]
        FixtureConv["pdf_converter fixture"]
        FixtureProv["doc_provider fixture"]
    end

    subgraph "Code Entity Space"
        direction TB
        CreateModelDict["marker.models.create_model_dict"]
        DocBuilder["marker.builders.document.DocumentBuilder"]
        LayoutBuild["marker.builders.layout.LayoutBuilder"]
        LineBuild["marker.builders.line.LineBuilder"]
        PdfConvClass["marker.converters.pdf.PdfConverter"]
        ProviderReg["marker.providers.registry.provider_from_filepath"]
    end

    FixtureModel -- "calls" --> CreateModelDict
    FixtureDoc -- "uses" --> DocBuilder
    FixtureDoc -- "uses" --> LayoutBuild
    FixtureDoc -- "uses" --> LineBuild
    FixtureProv -- "calls" --> ProviderReg
    FixtureConv -- "instantiates" --> PdfConvClass
```
Sources: [tests/conftest.py:27-31](), [tests/conftest.py:86-89](), [tests/conftest.py:92-109](), [tests/conftest.py:111-122]()

### Processor and Block Interaction

Developers working on content enhancement interact primarily with the `Document` object and its block hierarchy.

**Processor Data Flow**
```mermaid
graph LR
    subgraph "Input Space"
        DOC["marker.schema.Document"]
    end

    subgraph "Processor Entities"
        TableProc["marker.processors.table.TableProcessor"]
        TOCProc["marker.processors.document_toc.DocumentTOCProcessor"]
    end

    subgraph "Block Entities"
        BT_Table["BlockTypes.Table"]
    end

    DOC -- "passed to" --> TableProc
    DOC -- "passed to" --> TOCProc
    TableProc -- "processes" --> BT_Table
    TOCProc -- "populates" --> DOC
```
Sources: [tests/builders/test_garbled_pdf.py:15-16](), [tests/processors/test_document_toc_processor.py:8-9](), [tests/conftest.py:19-20]()

## Testing Framework

Marker uses `pytest` with a sophisticated fixture system in `tests/conftest.py` to manage expensive ML models and document state. For a deep dive, see [Testing Framework](#7.1).

### Key Fixtures
- **`model_dict`**: Session-scoped fixture that calls `create_model_dict()` to load all models once [tests/conftest.py:27-31]().
- **`pdf_document`**: Function-scoped fixture that builds a `Document` object using the full builder pipeline (Layout, Line, OCR, and Structure builders) [tests/conftest.py:92-109]().
- **`pdf_converter`**: Function-scoped fixture to test the high-level `PdfConverter` API [tests/conftest.py:111-122]().
- **`temp_doc`**: Provides a temporary file path for a PDF retrieved from the `datalab-to/pdfs` dataset [tests/conftest.py:72-83]().

### Testing Patterns
Tests often use markers to pass specific configuration to fixtures:
- `@pytest.mark.config({"disable_ocr": True})`: Overrides default settings for the fixture [tests/builders/test_garbled_pdf.py:24]().
- `@pytest.mark.filename("water_damage.pdf")`: Selects a specific PDF from the `pdf_dataset` [tests/builders/test_garbled_pdf.py:9]().
- `@pytest.mark.output_format("json")`: Switches the renderer used in tests [tests/conftest.py:126-131]().

## Extending Marker

Developers can extend Marker by implementing new subclasses of base components. For detailed instructions and examples, see [Extending Marker](#7.2).

### Extension Mechanisms
- **Custom Blocks**: Register new block types using `register_block_class` [tests/conftest.py:23](), [tests/conftest.py:61]().
- **Custom Processors**: Add logic to the conversion pipeline by inheriting from base processor classes and passing them to the converter [tests/conftest.py:117]().
- **LLM Services**: Implement LLM service abstractions which are resolved via `strings_to_classes` in the test suite [tests/conftest.py:143-149]().

## Contributing Guidelines

Marker welcomes contributions. For details on PR requirements, coding standards, and CI workflows, see [Contributing Guidelines](#7.3).

### Continuous Integration (CI)
The project maintains several GitHub Action workflows to ensure quality:
- **CI Tests**: Runs the full `pytest` suite on T4 GPUs and a subset on CPU runners [ .github/workflows/ci.yml:1-54]().
- **CLI Script Tests**: Verifies `marker_single` and `marker` commands with various flags like `--use_llm` and `--page_range` [ .github/workflows/scripts.yml:27-42]().
- **CLA Verification**: Ensures all contributors have signed the Contributor License Agreement [signatures/version1/cla.json:1-280]().

Sources: [ .github/workflows/ci.yml](), [ .github/workflows/scripts.yml](), [signatures/version1/cla.json]()

---

