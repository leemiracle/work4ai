<!-- source: DeepWiki mcp.deepwiki.com · repo PDFMathTranslate/PDFMathTranslate · page 8 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This document provides essential information for developers who want to contribute to PDFMathTranslate or understand its codebase architecture. It covers the development environment setup, code organization, testing procedures, and contribution workflow.

For information about using PDFMathTranslate as an end-user, see [Getting Started](#2). For information about deploying the application, see [Deployment and Distribution](#7).

## Purpose and Scope

This guide targets developers who need to:
- Understand the codebase structure and core components
- Set up a development environment for local testing
- Implement new features or fix bugs
- Add new translation service integrations
- Run tests and ensure code quality
- Navigate the CI/CD pipeline

The guide assumes familiarity with Python 3.11+, PDF processing concepts, and basic asynchronous programming patterns.

## Development Environment Setup

### Prerequisites

PDFMathTranslate requires Python 3.11 or 3.12. Python 3.13 is not supported due to dependency constraints [pyproject.toml:8]().

```bash
# Clone the repository
git clone https://github.com/Byaidu/PDFMathTranslate.git
cd PDFMathTranslate

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with development dependencies
pip install -e .
pip install -e ".[backend,argostranslate,mcp]"
```

The development dependencies group includes [pyproject.toml:62-69]():
- `black` - Code formatter
- `flake8` - Linter
- `pre-commit` - Git hook framework
- `pytest` - Testing framework
- `build` - Package building tool
- `bumpver` - Version management

### Code Quality Tools

Install pre-commit hooks to automatically check code quality before commits:

```bash
pre-commit install
```

The configuration [.pre-commit-config.yaml:1-15]() enforces:
- **Black**: Automatic code formatting with line length 88
- **Flake8**: Linting with exceptions for E203, E261, E501, W503, E741 [pyproject.toml:82-84]()

Manual execution:
```bash
# Format code
black pdf2zh/ test/

# Lint code
flake8 pdf2zh/ test/
```

**Sources**: pyproject.toml:8-69, pyproject.toml:82-84, .pre-commit-config.yaml:1-15

## Project Module Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["pdf2zh.pdf2zh:main<br/>CLI entry point"]
        SetupPrecise["pdf2zh.kernel.precise:setup_precise_cli<br/>Precise kernel setup"]
    end
    
    subgraph "Core Processing"
        Converter["pdf2zh.converter<br/>PDFConverterEx<br/>TranslateConverter"]
    end
    
    subgraph "Translation Services"
        Translator["pdf2zh.translator<br/>BaseTranslator<br/>24+ implementations"]
    end
    
    subgraph "External Dependencies"
        PyMuPDF["fitz (PyMuPDF)<br/>Document manipulation"]
        PdfminerLib["pdfminer.six<br/>PDF parsing"]
        ONNX["onnxruntime<br/>Model inference"]
        BabelDOC["babeldoc<br/>Alternative backend"]
    end
    
    CLI --> Converter
    CLI --> BabelDOC
    
    Converter --> Translator
    Converter --> PyMuPDF
    Converter --> PdfminerLib
    Converter --> ONNX
```

**Module Responsibilities**:

| Module | Primary Classes/Functions | Purpose |
|--------|---------------------------|---------|
| `pdf2zh.pdf2zh` | `main()` | CLI argument parsing and execution [pyproject.toml:79]() |
| `pdf2zh.kernel.precise` | `setup_precise_cli()` | Isolated venv provisioning for precise mode [pyproject.toml:80]() |
| `pdf2zh.converter` | `PDFConverterEx`, `TranslateConverter` | PDF processing pipeline coordination |
| `pdf2zh.translator` | `BaseTranslator`, service implementations | Translation service abstractions |

**Sources**: pyproject.toml:78-80

## Core Class Hierarchy

```mermaid
classDiagram
    class PDFConverter {
        <<pdfminer.converter>>
    }
    
    class PDFConverterEx {
        +render_char()
        +begin_page()
        +receive_layout()
    }
    
    class TranslateConverter {
        +translator: BaseTranslator
        +receive_layout()
    }
    
    class BaseTranslator {
        <<abstract>>
        +lang_in: str
        +lang_out: str
        +translate(text)*
        +translate_stream(text)*
    }
    
    PDFConverter <|-- PDFConverterEx
    PDFConverterEx <|-- TranslateConverter
    TranslateConverter --> BaseTranslator
```

**Key Inheritance Relationships**:

- `PDFConverterEx` extends `pdfminer.converter.PDFConverter` to capture character-level rendering data.
- `TranslateConverter` extends `PDFConverterEx` to add translation capabilities.
- `BaseTranslator` defines the interface that all translation services implement.

**Sources**: pyproject.toml:13-39

## Development Workflow

```mermaid
flowchart TD
    Start["Start Development"]
    Fork["Fork repository<br/>on GitHub"]
    Clone["Clone fork locally"]
    Branch["Create feature branch"]
    
    subgraph "Development Loop"
        Code["Write code"]
        Format["Format with Black"]
        Lint["Lint with Flake8"]
        Test["Run tests with pytest"]
        CommitCheck{"Pre-commit<br/>hooks pass?"}
    end
    
    Commit["Commit changes"]
    Push["Push to fork"]
    PR["Create Pull Request"]
    
    Start --> Fork
    Fork --> Clone
    Clone --> Branch
    Branch --> Code
    
    Code --> Format
    Format --> Lint
    Lint --> Test
    Test --> CommitCheck
    
    CommitCheck -->|Failed| Code
    CommitCheck -->|Passed| Commit
    
    Commit --> Push
    Push --> PR
```

**Development Best Practices**:

1. **Branch Naming**: Use descriptive prefixes like `feature/`, `fix/`, `docs/`
2. **Code Style**: Follow Black formatting (88 char line length) [pyproject.toml:84]()
3. **Linting**: Address all Flake8 warnings except configured exceptions [pyproject.toml:82-83]()
4. **Testing**: Write tests for new functionality, maintain existing test coverage.
5. **Commits**: Write clear commit messages describing the change.

**Sources**: pyproject.toml:82-84, .pre-commit-config.yaml:1-15

## Version Management

PDFMathTranslate uses `bumpver` for semantic versioning [pyproject.toml:88-99]().

### Current Version

The version is defined in two locations:
- [pyproject.toml:3](): `version = "1.9.11"`
- [pyproject.toml:89](): `current_version = "1.9.11"`

### Version Pattern

Format: `MAJOR.MINOR.PATCH[.PYTAGNUM]` [pyproject.toml:90]()

### Bumping Versions

```bash
# Patch version (1.9.11 -> 1.9.12)
bumpver update --patch
```

Version updates automatically modify `pyproject.toml` and `pdf2zh/__init__.py` [pyproject.toml:92-99]().

**Sources**: pyproject.toml:88-99

## Build System

PDFMathTranslate uses `hatchling` as the build backend [pyproject.toml:75-76]().

### Package Metadata

Key package configuration [pyproject.toml:1-12]():
- **Name**: `pdf2zh`
- **License**: AGPL-3.0
- **Python Version**: `>=3.11,<3.13`
- **Entry Points**: `pdf2zh` and `pdf2zh-setup-precise` [pyproject.toml:78-80]()

### Optional Dependencies

Install optional feature sets [pyproject.toml:41-60]():

| Group | Dependencies | Purpose |
|-------|--------------|---------|
| `backend` | `flask`, `celery`, `redis` | HTTP API and task queue [pyproject.toml:42-46]() |
| `mcp` | `mcp>=1.6.0` | Model Context Protocol support [pyproject.toml:50-52]() |
| `cuda` | `onnxruntime-gpu` | GPU acceleration for ONNX [pyproject.toml:53-55]() |
| `precise` | (marker) | Isolated venv for precise mode [pyproject.toml:59]() |

**Sources**: pyproject.toml:1-80

## Dependency Management

### Core Dependencies

PDFMathTranslate integrates numerous specialized libraries [pyproject.toml:13-39]():

| Category | Dependencies | Purpose |
|----------|--------------|---------|
| **PDF Processing** | `pymupdf<1.25.3`, `pdfminer-six==20250416`, `pikepdf` | Parsing and manipulation |
| **Machine Learning** | `onnx`, `onnxruntime`, `opencv-python-headless` | Layout detection |
| **Translation SDKs** | `openai`, `deepl`, `ollama`, `xinference-client`, `tencentcloud-sdk-python-tmt` | Service integrations |
| **Alternative Backend** | `babeldoc>=0.1.22, <0.3.0` | Experimental pipeline |
| **UI/Web** | `gradio<5.36`, `gradio_pdf>=0.0.21` | Web interface |
| **Database** | `peewee>=3.17.8` | SQLite ORM for caching |

**Sources**: pyproject.toml:13-39

## Child Pages

For more detailed information, please refer to the following sub-pages:

- [Project Structure](#8.1) — Organization of the codebase and main modules.
- [Core Components](#8.2) — Deep dive into `PDFConverterEx`, `BaseTranslator`, and registry systems.
- [Dependencies](#8.3) — Understanding the technology stack (PyMuPDF, ONNX, Gradio, etc.).
- [Testing](#8.4) — Test suite organization and running tests.
- [CI/CD Pipeline](#8.5) — GitHub Actions workflows and publishing process.
- [Adding a New Translation Service](#8.6) — Guide to implementing new `BaseTranslator` subclasses.

---

