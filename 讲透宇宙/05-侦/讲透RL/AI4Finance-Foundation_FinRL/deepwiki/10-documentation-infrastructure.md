<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL · page 10 Documentation Infrastructure · fetched 2026-11-13 -->

# Documentation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)

</details>



## Purpose and Scope

This document covers the documentation generation and build infrastructure for the FinRL framework. The documentation system is built using Sphinx and configured to automatically generate API documentation from source code, support multiple output formats, and provide a professional web-based interface for users and developers.

For information about development environment setup and contribution guidelines, see [Development Guide](#9). For installation and setup procedures, see [Installation and Setup](#7).

## Documentation Build System Overview

The FinRL documentation infrastructure is centered around Sphinx, a powerful documentation generator that creates comprehensive documentation from reStructuredText files and Python docstrings. The system automatically extracts API documentation from the codebase and combines it with manually written documentation to create a unified documentation website.

```mermaid
graph TB
    subgraph "Source Files"
        RST["RST Files<br/>docs/source/*.rst"]
        DOCSTRINGS["Python Docstrings<br/>finrl/**/*.py"]
        MARKDOWN["Markdown Files<br/>*.md"]
        STATIC["Static Assets<br/>docs/source/_static/"]
        TEMPLATES["Templates<br/>docs/source/_templates/"]
    end
    
    subgraph "Sphinx Build Process"
        CONF["conf.py<br/>Sphinx Configuration"]
        AUTODOC["sphinx.ext.autodoc<br/>API Documentation Extraction"]
        RECOMMONMARK["recommonmark<br/>Markdown Processing"]
        RTDTHEME["sphinx_rtd_theme<br/>Theme Engine"]
    end
    
    subgraph "Output Formats"
        HTML["HTML Documentation<br/>_build/html/"]
        LATEX["LaTeX Output<br/>_build/latex/"]
        EPUB["EPUB Output<br/>_build/epub/"]
        HTMLHELP["HTML Help<br/>_build/htmlhelp/"]
    end
    
    RST --> CONF
    DOCSTRINGS --> AUTODOC
    MARKDOWN --> RECOMMONMARK
    STATIC --> CONF
    TEMPLATES --> CONF
    
    CONF --> HTML
    AUTODOC --> HTML
    RECOMMONMARK --> HTML
    RTDTHEME --> HTML
    
    CONF --> LATEX
    CONF --> EPUB
    CONF --> HTMLHELP
```

Sources: [docs/source/conf.py:1-206]()

## Sphinx Configuration Architecture

The documentation system is configured through the main Sphinx configuration file, which defines project metadata, extensions, theme settings, and output configurations.

### Core Configuration Components

The Sphinx configuration is structured into several key sections:

| Configuration Section | Purpose | Key Settings |
|----------------------|---------|--------------|
| Project Information | Defines project metadata | `project`, `copyright`, `author`, `release` |
| Path Setup | Configures Python path for autodoc | `sys.path.insert()` calls |
| Extensions | Enables Sphinx features | `autodoc`, `viewcode`, `githubpages` |
| Theme Configuration | Sets appearance and layout | `sphinx_rtd_theme`, logo, theme options |
| Output Formats | Defines multiple output targets | HTML, LaTeX, EPUB, HTMLHelp |

```mermaid
graph LR
    subgraph "conf.py Structure"
        PATHS["Path Setup<br/>sys.path configuration"]
        PROJECT["Project Information<br/>project = 'FinRL'<br/>release = '0.3.1'"]
        EXTENSIONS["Extensions List<br/>sphinx.ext.autodoc<br/>sphinx.ext.viewcode<br/>recommonmark"]
        THEME["Theme Configuration<br/>html_theme = 'sphinx_rtd_theme'<br/>html_logo configuration"]
        AUTODOC["Autodoc Configuration<br/>autodoc_mock_imports"]
        OUTPUT["Output Configuration<br/>latex_documents<br/>epub_title<br/>htmlhelp_basename"]
    end
    
    PATHS --> PROJECT
    PROJECT --> EXTENSIONS
    EXTENSIONS --> AUTODOC
    AUTODOC --> THEME
    THEME --> OUTPUT
```

Sources: [docs/source/conf.py:19-21](), [docs/source/conf.py:25-32](), [docs/source/conf.py:44-52](), [docs/source/conf.py:100-106]()

### Extension Configuration

The documentation system uses several Sphinx extensions to provide advanced functionality:

**Core Sphinx Extensions:**
- `sphinx.ext.autodoc`: Automatically generates API documentation from docstrings
- `sphinx.ext.doctest`: Supports executable code examples in documentation  
- `sphinx.ext.viewcode`: Adds source code links to API documentation
- `sphinx.ext.githubpages`: Enables GitHub Pages deployment
- `sphinx.ext.autosectionlabel`: Automatic section labeling for cross-references

**Third-party Extensions:**
- `recommonmark`: Enables Markdown file support alongside reStructuredText

```mermaid
graph TD
    subgraph "Autodoc System"
        FINRL_SRC["FinRL Source Code<br/>finrl/**/*.py"]
        DOCSTRINGS["Python Docstrings<br/>Class & Function Documentation"]
        MOCK_IMPORTS["Mock Imports<br/>gym, matplotlib, numpy<br/>pybullet, torch, opencv-python"]
        API_DOCS["Generated API Documentation<br/>Automatic class/function pages"]
    end
    
    subgraph "Content Processing"
        RST_PARSER["reStructuredText Parser<br/>sphinx.parsers.rst"]
        MD_PARSER["Markdown Parser<br/>recommonmark"]
        VIEWCODE["Source Code Linking<br/>sphinx.ext.viewcode"]
        DOCTEST["Code Example Testing<br/>sphinx.ext.doctest"]
    end
    
    FINRL_SRC --> DOCSTRINGS
    DOCSTRINGS --> API_DOCS
    MOCK_IMPORTS --> API_DOCS
    
    API_DOCS --> RST_PARSER
    RST_PARSER --> VIEWCODE
    MD_PARSER --> RST_PARSER
    RST_PARSER --> DOCTEST
```

Sources: [docs/source/conf.py:44-52](), [docs/source/conf.py:54-61]()

## Theme and Presentation Configuration

The documentation uses the Read the Docs theme (`sphinx_rtd_theme`) to provide a professional, responsive interface optimized for technical documentation.

### Theme Settings

The theme configuration includes:

- **Logo Integration**: Custom FinRL logo displayed in the navigation bar
- **Version Display**: Version information is hidden to maintain clean appearance  
- **Responsive Design**: Mobile-friendly layout with collapsible navigation
- **Search Integration**: Built-in search functionality across all documentation

**Key Theme Configuration:**
```python
html_theme = "sphinx_rtd_theme"
html_logo = "./image/logo_transparent_background.png"
html_theme_options = {
    "logo_only": True,
    "display_version": False,
}
```

Sources: [docs/source/conf.py:100-106](), [docs/source/conf.py:118]()

## Output Format Configuration

The Sphinx build system is configured to generate documentation in multiple formats to serve different use cases:

### HTML Documentation
- **Primary Format**: Interactive web documentation with navigation, search, and cross-references
- **Static Files**: CSS, JavaScript, and image assets served from `_static` directory
- **Templates**: Custom HTML templates from `_templates` directory

### LaTeX and PDF Output  
- **Academic Format**: Professional typeset documentation suitable for printing
- **Configuration**: Paper size, font settings, and document class options
- **Output**: Generates both LaTeX source and compiled PDF documents

### EPUB Format
- **E-book Output**: Packaged documentation for e-reader devices
- **Metadata**: Dublin Core bibliographic information
- **Exclusions**: Search functionality excluded from EPUB output

### HTML Help Format
- **Windows Integration**: CHM files for Windows Help system
- **Base Name**: Configured as `FinRLdoc` for help file generation

```mermaid
graph LR
    subgraph "Build Targets"
        SPHINX_BUILD["sphinx-build command"]
        HTML_TARGET["HTML Output<br/>Interactive web docs<br/>_build/html/"]
        LATEX_TARGET["LaTeX Output<br/>Academic format<br/>_build/latex/FinRL.tex"]
        EPUB_TARGET["EPUB Output<br/>E-book format<br/>_build/epub/"]
        HELP_TARGET["HTML Help<br/>Windows CHM<br/>_build/htmlhelp/FinRLdoc"]
    end
    
    SPHINX_BUILD --> HTML_TARGET
    SPHINX_BUILD --> LATEX_TARGET  
    SPHINX_BUILD --> EPUB_TARGET
    SPHINX_BUILD --> HELP_TARGET
    
    HTML_TARGET -.-> "Web deployment"
    LATEX_TARGET -.-> "PDF generation"
    EPUB_TARGET -.-> "E-reader distribution"
    HELP_TARGET -.-> "Windows integration"
```

Sources: [docs/source/conf.py:134](), [docs/source/conf.py:157-159](), [docs/source/conf.py:174-184](), [docs/source/conf.py:190-202]()

## Documentation Standards and Best Practices

### File Organization
- **Source Directory**: All documentation source files located in `docs/source/`
- **Master Document**: Main table of contents defined in `index.rst`
- **Static Assets**: Images, CSS, and JavaScript files in `_static/` directory
- **Templates**: Custom HTML templates in `_templates/` directory

### Content Format Support
- **Primary Format**: reStructuredText (`.rst`) for structured documentation
- **Markdown Support**: Limited Markdown support through `recommonmark` extension
- **Code Documentation**: Automatic extraction from Python docstrings using `autodoc`

### Dependency Management
The documentation build system uses mock imports to handle external dependencies that may not be available in the build environment, including scientific computing libraries like `numpy`, `matplotlib`, and machine learning frameworks like `torch`.

Sources: [docs/source/conf.py:67](), [docs/source/conf.py:73](), [docs/source/conf.py:76](), [docs/source/conf.py:54-61]()