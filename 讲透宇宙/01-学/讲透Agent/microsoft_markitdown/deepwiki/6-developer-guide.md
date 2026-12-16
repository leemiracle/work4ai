<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/markitdown · page 6 Developer Guide · fetched 2026-11-13 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [packages/markitdown/pyproject.toml](packages/markitdown/pyproject.toml)

</details>



This document provides guidance for developers who want to contribute to MarkItDown, modify its code, or extend its functionality. It covers development environment setup, project structure, build system configuration, and the development workflow.

For detailed information about:
- Testing infrastructure and test organization, see [Testing Framework](#6.1)
- Continuous integration and code quality tools, see [CI/CD and Quality Assurance](#6.2)
- Package configuration and dependency management, see [Project Configuration](#6.3)

---

## Development Environment Setup

### Prerequisites

MarkItDown requires Python 3.10 or higher. The project uses `hatch` as its build backend and environment management tool, as configured in [packages/markitdown/pyproject.toml:1-3]().

**Sources**: [packages/markitdown/pyproject.toml:10-10]()

### Installation for Development

To set up a development environment:

```bash
# Clone the repository
git clone https://github.com/microsoft/markitdown.git
cd markitdown

# Install in development mode with all optional dependencies
cd packages/markitdown
pip install -e ".[all]"
```

The `[all]` extra installs all optional dependency groups, enabling development and testing of all converters. The optional dependency groups defined in [packages/markitdown/pyproject.toml:35-63]() are:

| Group | Dependencies | Purpose |
|-------|-------------|---------|
| `all` | All dependencies | Full feature set |
| `pptx` | `python-pptx` | PowerPoint files |
| `docx` | `mammoth`, `lxml` | Word documents |
| `xlsx` | `pandas`, `openpyxl` | Excel (modern) |
| `xls` | `pandas`, `xlrd` | Excel (legacy) |
| `pdf` | `pdfminer.six`, `pdfplumber` | PDF files |
| `outlook` | `olefile` | Outlook MSG files |
| `audio-transcription` | `pydub`, `SpeechRecognition` | Audio files |
| `youtube-transcription` | `youtube-transcript-api` | YouTube videos |
| `az-doc-intel` | `azure-ai-documentintelligence`, `azure-identity` | Azure Document Intelligence |
| `az-content-understanding` | `azure-ai-contentunderstanding`, `azure-identity` | Azure Content Understanding |

**Sources**: [packages/markitdown/pyproject.toml:35-63]()

### Using Hatch Environments

The project defines hatch environments for different development tasks:

```bash
# Run tests in the default environment (includes all features)
hatch test

# Type checking environment
hatch env run types:check
```

The `hatch-test` environment includes `openai` as an extra dependency for testing LLM integration features [packages/markitdown/pyproject.toml:79-83]().

**Sources**: [packages/markitdown/pyproject.toml:76-93]()

---

## Project Structure

The MarkItDown repository is organized as a monorepo with multiple packages:

### Repository Layout

```mermaid
graph TB
    Root["markitdown/"]
    
    Root --> Packages["packages/"]
    Root --> Tests["tests/"]
    Root --> CI[".github/"]
    Root --> Docker["Dockerfile"]
    Root --> PreCommit[".pre-commit-config.yaml"]
    
    Packages --> MarkItDown["markitdown/"]
    Packages --> MCP["markitdown-mcp/"]
    Packages --> SamplePlugin["markitdown-sample-plugin/"]
    Packages --> OCRPlugin["markitdown-ocr/"]
    
    MarkItDown --> Src["src/markitdown/"]
    MarkItDown --> PyProject["pyproject.toml"]
    
    Src --> MainModule["__main__.py"]
    Src --> CoreModule["_markitdown.py"]
    Src --> StreamInfo["_stream_info.py"]
    Src --> ConvertersDir["converters/"]
    
    ConvertersDir --> BaseConverter["_base_converter.py"]
    ConvertersDir --> DocxConverter["_docx_converter.py"]
    ConvertersDir --> PdfConverter["_pdf_converter.py"]
    ConvertersDir --> OtherConverters["...(15+ converters)"]
```

**Key directories and files**:

| Path | Purpose |
|------|---------|
| `packages/markitdown/src/markitdown/` | Core library code |
| `packages/markitdown/src/markitdown/__main__.py` | CLI entry point |
| `packages/markitdown/src/markitdown/_markitdown.py` | Main `MarkItDown` class |
| `packages/markitdown/src/markitdown/_stream_info.py` | File type detection |
| `packages/markitdown/src/markitdown/converters/` | Converter implementations |
| `packages/markitdown/pyproject.toml` | Package configuration |
| `packages/markitdown-mcp/` | MCP server implementation |
| `packages/markitdown-sample-plugin/` | Example plugin |
| `packages/markitdown-ocr/` | OCR extension plugin |
| `tests/` | Test suite with test vectors |

**Sources**: Project structure observation; [packages/markitdown/pyproject.toml:71-74]()

---

## Build System Configuration

MarkItDown uses `hatch` as its build backend, configured in `pyproject.toml`.

### Build Configuration Diagram

```mermaid
graph TB
    PyProject["pyproject.toml"]
    
    PyProject --> BuildSystem["[build-system]<br/>hatchling"]
    PyProject --> Project["[project]<br/>Metadata"]
    PyProject --> Scripts["[project.scripts]<br/>markitdown CLI"]
    PyProject --> OptionalDeps["[project.optional-dependencies]<br/>Feature groups"]
    PyProject --> HatchEnvs["[tool.hatch.envs]<br/>Development environments"]
    PyProject --> Coverage["[tool.coverage]<br/>Test coverage"]
    
    Project --> Version["dynamic = ['version']"]
    Version --> VersionPath["[tool.hatch.version]<br/>path = 'src/markitdown/__about__.py'"]
    
    Scripts --> MainEntry["markitdown = 'markitdown.__main__:main'"]
    
    HatchEnvs --> DefaultEnv["default<br/>features = ['all']"]
    HatchEnvs --> TestEnv["hatch-test<br/>features = ['all']<br/>+ openai"]
    HatchEnvs --> TypesEnv["types<br/>mypy checking"]
    
    Coverage --> CoverageRun["[tool.coverage.run]<br/>source_pkgs"]
    Coverage --> CoveragePaths["[tool.coverage.paths]<br/>Path mappings"]
    Coverage --> CoverageReport["[tool.coverage.report]<br/>Exclusions"]
```

**Sources**: [packages/markitdown/pyproject.toml:1-115]()

### Key Configuration Sections

#### Project Metadata

The `[project]` section defines core package information:

- **Name**: `markitdown` [packages/markitdown/pyproject.toml:6-6]()
- **Python requirement**: `>=3.10` [packages/markitdown/pyproject.toml:10-10]()
- **Core dependencies**: `beautifulsoup4`, `requests`, `markdownify`, `magika`, `charset-normalizer`, `defusedxml` [packages/markitdown/pyproject.toml:26-33]()

**Sources**: [packages/markitdown/pyproject.toml:5-33]()

#### Version Management

Version is dynamically read from `src/markitdown/__about__.py`:

```toml
[tool.hatch.version]
path = "src/markitdown/__about__.py"
```

This file contains a single `__version__` variable that hatch extracts during build.

**Sources**: [packages/markitdown/pyproject.toml:70-71]()

#### Entry Points

The CLI command is registered via `[project.scripts]`:

```toml
[project.scripts]
markitdown = "markitdown.__main__:main"
```

This creates the `markitdown` command that invokes the `main()` function in `__main__.py`.

**Sources**: [packages/markitdown/pyproject.toml:73-74]()

#### Test Coverage Configuration

Coverage tracking is configured with path mappings for distributed testing:

- **Source packages**: `markitdown`, `tests` [packages/markitdown/pyproject.toml:95-96]()
- **Branch coverage**: Enabled [packages/markitdown/pyproject.toml:97-97]()
- **Exclusions**: `__about__.py`, conditional type checking blocks [packages/markitdown/pyproject.toml:99-112]()

**Sources**: [packages/markitdown/pyproject.toml:95-112]()

---

## Development Workflow

### Typical Development Cycle

```mermaid
flowchart TD
    Clone["git clone repository"]
    
    Clone --> Install["pip install -e '.[all]'<br/>Install with all features"]
    
    Install --> Branch["git checkout -b feature-branch"]
    
    Branch --> Develop["Edit code in<br/>src/markitdown/"]
    
    Develop --> TestLocal["hatch test<br/>Run test suite"]
    
    TestLocal --> TypeCheck["hatch env run types:check<br/>Type validation"]
    
    TypeCheck --> PreCommit["pre-commit run --all-files<br/>Code quality checks"]
    
    PreCommit --> Commit["git commit"]
    
    Commit --> Push["git push origin feature-branch"]
    
    Push --> PR["Create pull request"]
    
    PR --> CI["GitHub Actions CI<br/>Automated testing"]
    
    CI --> Review["Code review"]
    
    Review --> Merge["Merge to main"]
    
    TestLocal -.Failures.-> Develop
    TypeCheck -.Errors.-> Develop
    PreCommit -.Issues.-> Develop
    CI -.Failures.-> Develop
```

**Sources**: Project workflow observation; [.github/workflows/tests.yml:1-19](); [.github/workflows/pre-commit.yml:1-21]()

### Running Tests Locally

The test suite uses pytest and is configured to run with all optional dependencies:

```bash
# Run all tests
hatch test

# Run specific test file
hatch test tests/test_markitdown.py

# Run with coverage report
hatch test --cover
```

The `hatch-test` environment automatically includes all features plus `openai` for LLM testing [packages/markitdown/pyproject.toml:79-83]().

For detailed test organization and test vectors, see [Testing Framework](#6.1).

**Sources**: [packages/markitdown/pyproject.toml:79-83]()

### Type Checking

The project includes mypy type checking configuration:

```bash
# Run type checker
hatch env run types:check
```

This runs mypy with options to install types and ignore missing imports [packages/markitdown/pyproject.toml:92-93]().

**Sources**: [packages/markitdown/pyproject.toml:85-93]()

---

## Code Organization Patterns

### Adding a New Converter

When adding a new file format converter:

1. Create converter file in `src/markitdown/converters/`
2. Inherit from `DocumentConverter` base class
3. Implement `accepts(self, stream_info: StreamInfo) -> bool` method
4. Implement `convert(self, stream: BinaryIO, stream_info: StreamInfo) -> DocumentConverterResult` method
5. Register converter in `_markitdown.py` with appropriate priority
6. Add optional dependencies to `pyproject.toml` if needed
7. Create test vectors in `tests/test_vectors/`

See existing converters in `packages/markitdown/src/markitdown/converters/` for patterns.

**Sources**: Converter implementation pattern observation

### Dependency Management

When adding new optional dependencies:

1. Add dependency to appropriate optional group in `[project.optional-dependencies]` [packages/markitdown/pyproject.toml:35-63]()
2. Import the dependency inside converter methods, not at module level
3. Handle `ImportError` and raise `MissingDependencyException` with installation instructions
4. Update `[all]` group if dependency should be included in full installation

**Sources**: [packages/markitdown/pyproject.toml:35-63]()

---

## Build and Distribution

### Building the Package

```bash
# Build source distribution and wheel
hatch build

# Build specific target
hatch build --target sdist
hatch build --target wheel
```

The build configuration specifies that only `src/markitdown` should be included in source distributions [packages/markitdown/pyproject.toml:114-115]().

**Sources**: [packages/markitdown/pyproject.toml:114-115]()

### Package Metadata

Package classifiers indicate:
- Development status: Beta [packages/markitdown/pyproject.toml:17-17]()
- Python versions: 3.10, 3.11, 3.12, 3.13 [packages/markitdown/pyproject.toml:19-22]()
- Implementation: CPython and PyPy [packages/markitdown/pyproject.toml:23-24]()

**Sources**: [packages/markitdown/pyproject.toml:16-25]()

---

## Quality Assurance Tools

MarkItDown uses several tools to ensure code quality:

- **Pre-commit Hooks**: Configured in `.pre-commit-config.yaml` to run `black` for code formatting [.pre-commit-config.yaml:1-6]().
- **GitHub Actions**: Automated workflows for running tests on pull requests [.github/workflows/tests.yml:1-19]() and verifying pre-commit standards [.github/workflows/pre-commit.yml:1-21]().

For more details, see [CI/CD and Quality Assurance](#6.2).

**Sources**: [.pre-commit-config.yaml:1-6](), [.github/workflows/tests.yml:1-19](), [.github/workflows/pre-commit.yml:1-21]()

---

## Additional Resources

- **Project URLs**:
  - Documentation: https://github.com/microsoft/markitdown#readme [packages/markitdown/pyproject.toml:66-66]()
  - Issues: https://github.com/microsoft/markitdown/issues [packages/markitdown/pyproject.toml:67-67]()
  - Source: https://github.com/microsoft/markitdown [packages/markitdown/pyproject.toml:68-68]()

- **License**: MIT [packages/markitdown/pyproject.toml:11-11]()
- **Author**: Adam Fourney <adamfo@microsoft.com> [packages/markitdown/pyproject.toml:13-15]()

**Sources**: [packages/markitdown/pyproject.toml:65-68](), [packages/markitdown/pyproject.toml:11-15]()

---

