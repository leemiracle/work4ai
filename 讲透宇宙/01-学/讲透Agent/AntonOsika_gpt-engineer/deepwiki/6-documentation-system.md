<!-- source: DeepWiki mcp.deepwiki.com · repo AntonOsika/gpt-engineer · page 6 Documentation System · fetched 2026-11-13 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/open_models.md](docs/open_models.md)
- [docs/terms_link.rst](docs/terms_link.rst)

</details>



## Purpose and Scope

This document describes the documentation system used in the gpt-engineer project, explaining how documentation is structured, built, and maintained. It covers the tools and technologies used, the organization of documentation files, and guidelines for contributing to documentation.

For information about implementing actual code documentation and docstrings, see [Technical Reference](#5).

## Documentation System Overview

The gpt-engineer project uses Sphinx as its documentation generator, supporting both reStructuredText (.rst) and Markdown (.md) formats. This hybrid approach provides flexibility while maintaining powerful documentation capabilities.

### Documentation Tools

```mermaid
graph TD
    Doc["Documentation System"] --> Sphinx["Sphinx Generator"]
    Sphinx --> RST["reStructuredText (.rst)"]
    Sphinx --> Markdown["Markdown via MyST Parser (.md)"]
    Sphinx --> Extensions["Sphinx Extensions"]
    Extensions --> Autodoc["autodoc: API docs from docstrings"]
    Extensions --> Napoleon["napoleon: Google/NumPy style docstrings"]
    Extensions --> ViewCode["viewcode: Links to source code"]
    Extensions --> CopyButton["sphinx_copybutton: Code copy buttons"]
    Extensions --> AutoSummary["autosummary: API summary tables"]
    Sphinx --> Theme["Read the Docs Theme"]
```

Sources: [docs/conf.py:61-69]()

### Documentation Structure

The documentation is organized into logical sections following this structure:

```mermaid
graph TD
    Root["Documentation Root (docs/)"] --> IndexRST["index.rst: Main TOC"]
    IndexRST --> GetStarted["GET STARTED section"]
    IndexRST --> UserGuides["USER GUIDES section"]
    IndexRST --> Contribute["CONTRIBUTE section"]
    IndexRST --> PackageAPI["PACKAGE API section"]
    
    GetStarted --> Intro["introduction.md"]
    GetStarted --> Install["installation.rst"]
    GetStarted --> QuickStart["quickstart.rst"]
    
    UserGuides --> Windows["windows_readme_link.rst"]
    UserGuides --> OpenModels["open_models.md"]
    UserGuides --> Tracing["tracing_debugging.md"]
    
    Contribute --> ContribLink["contributing_link.rst"]
    Contribute --> Roadmap["roadmap_link.rst"]
    Contribute --> CodeConduct["code_conduct_link.rst"]
    Contribute --> Disclaimer["disclaimer_link.rst"]
    Contribute --> DocsBuild["docs_building.md"]
    Contribute --> Terms["terms_link.rst"]
    
    PackageAPI --> APIRef["api_reference.rst"]
```

Sources: [docs/index.rst:1-41]()

## File Formats and Organization

The documentation system supports two primary file formats:

1. **reStructuredText (.rst)** - Used for structural documents with advanced features like cross-references, complex tables, and directives.
2. **Markdown (.md)** - Used for content-heavy documents where ease of writing is important.

### File Structure

The documentation files are organized in the `docs/` directory with this structure:

| File/Directory | Purpose |
|----------------|---------|
| `conf.py` | Sphinx configuration file |
| `index.rst` | Main table of contents |
| `*.rst` | reStructuredText documents |
| `*.md` | Markdown documents |
| `_build/` | Generated documentation (not in repo) |
| `_templates/` | Custom Sphinx templates |

Sources: [docs/conf.py:1-205](), [docs/index.rst:1-41]()

### Link Files

The documentation uses special "link" files to include content from external files:

```mermaid
graph LR
    LinkFile["Link File (e.g., terms_link.rst)"] --> Include["include:: directive"]
    Include --> ExternalFile["External File (e.g., TERMS_OF_USE.md)"]
    Include --> Parser["myst_parser.sphinx_"]
```

Sources: [docs/terms_link.rst:1-3]()

## Building Documentation

The documentation build process follows a typical Sphinx flow:

```mermaid
flowchart TD
    Sources["Source Files (.rst, .md)"] --> Sphinx["Sphinx Build Process"]
    PyFiles["Python Source Files"] --> Autodoc["autodoc Extension"]
    Autodoc --> Sphinx
    Config["conf.py Configuration"] --> Sphinx
    TOC["index.rst Table of Contents"] --> Sphinx
    Metadata["Project Metadata (pyproject.toml)"] --> Sphinx
    
    Sphinx --> HTML["HTML Documentation"]
    Sphinx --> PDF["PDF Documentation (optional)"]
    
    subgraph "Build Process"
    Sphinx --> ParseRST["Process RST Files"]
    Sphinx --> ParseMD["Process MD Files (via MyST)"]
    Sphinx --> GenAPI["Generate API Documentation"]
    Sphinx --> ApplyTheme["Apply Read the Docs Theme"]
    Sphinx --> CreateIndex["Create Index and Search"]
    end
```

### Building Documentation Locally

To build the documentation:

1. Install required dependencies:
   ```bash
   pip install sphinx sphinx_rtd_theme myst-parser sphinx-copybutton
   ```

2. Navigate to the docs directory:
   ```bash
   cd docs
   ```

3. Build HTML documentation:
   ```bash
   make html
   ```

4. View the documentation at `_build/html/index.html`

Sources: [docs/conf.py:97-98](), [docs/conf.py:127-128]()

## Configuration Details

The Sphinx configuration file (`conf.py`) contains important settings for the documentation system:

### Key Configuration Options

| Setting | Value | Purpose |
|---------|-------|---------|
| `extensions` | List of extensions | Enables Sphinx extensions |
| `source_suffix` | [".rst", ".md"] | Supported file formats |
| `html_theme` | "sphinx_rtd_theme" | Documentation theme |
| `autosummary_generate` | True | Auto-generate API summaries |
| `myst_enable_extensions` | ["colon_fence"] | MyST Markdown extensions |

Sources: [docs/conf.py:61-69](), [docs/conf.py:75](), [docs/conf.py:128](), [docs/conf.py:198](), [docs/conf.py:200-202]()

### API Documentation Configuration

The autodoc extension is configured with these settings:

```python
autodoc_default_options = {
    "members": True,
    "show-inheritance": True,
    "inherited-members": "BaseModel",
    "undoc-members": False,
}
```

This ensures API documentation includes class members and inheritance information.

Sources: [docs/conf.py:89-94]()

## Contributing to Documentation

When contributing to the gpt-engineer documentation, follow these guidelines:

### Documentation Standards

1. **File Format Selection**:
   - Use Markdown (.md) for user guides and content-heavy documents
   - Use reStructuredText (.rst) for structural documents and advanced features

2. **Documentation Style**:
   - Write clear, concise technical information
   - Include practical examples
   - Use proper heading hierarchy
   - Include diagrams for complex concepts

3. **Code Documentation**:
   - Document public APIs with docstrings
   - Follow Google or NumPy style for docstrings (supported by napoleon)
   - Include type hints

### Documentation Testing

Always build and test documentation locally before submitting changes to ensure:
- No build errors occur
- Links function correctly
- Content displays as expected
- Code examples work properly

## Open Model Documentation

The project includes specific documentation for using gpt-engineer with open-source LLM models, covering:

1. Setup instructions for local models
2. Model recommendations based on performance
3. Configuration examples
4. Testing procedures

This section shows how the documentation system handles specialized technical topics with a mix of explanatory text, code examples, and command-line instructions.

Sources: [docs/open_models.md:1-149]()

## Special Documentation Features

### Multi-format Support

The documentation system uses MyST parser to support Markdown within the Sphinx system:

```mermaid
flowchart LR
    MD["Markdown (.md)"] --> MyST["MyST Parser"]
    RST["reStructuredText (.rst)"] --> Sphinx["Sphinx Core"]
    MyST --> Sphinx
    Sphinx --> HTML["HTML Output"]
    Sphinx --> PDF["PDF Output"]
```

This enables writers to use either format based on their preference and needs.

Sources: [docs/conf.py:68](), [docs/conf.py:75]()

### Automatic API Documentation

The documentation system automatically extracts API documentation from Python docstrings:

```mermaid
flowchart TD
    PythonCode["Python Source Code"] --> Docstrings["Docstrings"]
    Docstrings --> Autodoc["autodoc Extension"]
    Docstrings --> Napoleon["napoleon Extension"]
    Autodoc --> APIRef["API Reference Documentation"]
    Napoleon --> APIRef
    APIRef --> HTMLDocs["HTML Documentation"]
```

This allows the API documentation to stay synchronized with the code.

Sources: [docs/conf.py:62-64](), [docs/conf.py:89-94]()

## Installation Documentation Example

The documentation includes an installation guide formatted in reStructuredText, demonstrating:

1. Installation from PyPI
2. Installation from source code
3. Troubleshooting common issues

This example shows how the documentation system handles technical procedures with code blocks and notes.

Sources: [docs/installation.rst:1-68]()