<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLaVA-UHD · page 5 Documentation System · fetched 2026-11-22 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/docs/en/conf.py](VLMEvalKit/docs/en/conf.py)
- [VLMEvalKit/docs/en/index.rst](VLMEvalKit/docs/en/index.rst)

</details>



This document describes the documentation infrastructure for the VLMEvalKit component of the LLaVA-UHD repository. It covers the Sphinx-based build system, configuration files, multi-language support, asset management, and the various extensions that power the documentation site.

For information about the LLaVA-UHD v2 system itself, see [LLaVA-UHD v2 System](#2). For information about the VLMEvalKit evaluation framework, see [VLMEvalKit Framework](#3).

## Overview

The documentation system is built using **Sphinx**, a Python documentation generator, with the **pytorch_sphinx_theme** for styling. The system supports multiple output formats (HTML, LaTeX, EPUB, man pages) and multiple source formats (reStructuredText and Markdown). Documentation is organized by language, with separate directories for English (`docs/en/`), Chinese (`docs/zh-CN/`), and Japanese (`docs/ja/`) versions.

The documentation is deployed to Read the Docs for public access and includes comprehensive getting started guides, advanced tutorials, and API references.

**Sources:** [VLMEvalKit/docs/en/conf.py:1-235]()

## Documentation Build Infrastructure

### Sphinx Configuration

The core of the documentation system is defined in `conf.py` files located in each language directory. The English configuration serves as the reference implementation.

**Configuration File:** [VLMEvalKit/docs/en/conf.py:1-235]()

#### Build System Architecture

```mermaid
flowchart TB
    subgraph "Source Files"
        RST["RST Files<br/>(index.rst)"]
        MD["Markdown Files<br/>(Quickstart.md, Development.md)"]
        PY["Python Source<br/>(vlmeval/*)"]
    end
    
    subgraph "Sphinx Build System"
        CONF["conf.py<br/>Configuration"]
        SPHINX["Sphinx Builder"]
        EXTENSIONS["Extensions"]
    end
    
    subgraph "Extensions"
        AUTODOC["sphinx.ext.autodoc<br/>API docs from docstrings"]
        NAPOLEON["sphinx.ext.napoleon<br/>Google/NumPy style"]
        MYST["myst_parser<br/>Markdown support"]
        VIEWCODE["sphinx.ext.viewcode<br/>Source code links"]
        COPYBUTTON["sphinx_copybutton<br/>Copy code blocks"]
        INTERSPHINX["sphinx.ext.intersphinx<br/>Cross-project refs"]
    end
    
    subgraph "Theme System"
        THEME["pytorch_sphinx_theme"]
        STATIC["_static/<br/>CSS, JS, images"]
        TEMPLATES["_templates/<br/>HTML templates"]
    end
    
    subgraph "Output"
        HTML["HTML Documentation"]
        LATEX["LaTeX/PDF"]
        EPUB["EPUB"]
        MAN["Man Pages"]
    end
    
    RST --> SPHINX
    MD --> MYST
    MYST --> SPHINX
    PY --> AUTODOC
    AUTODOC --> SPHINX
    
    CONF --> SPHINX
    CONF --> EXTENSIONS
    CONF --> THEME
    
    EXTENSIONS --> SPHINX
    
    NAPOLEON --> SPHINX
    VIEWCODE --> SPHINX
    COPYBUTTON --> SPHINX
    INTERSPHINX --> SPHINX
    
    THEME --> SPHINX
    STATIC --> SPHINX
    TEMPLATES --> SPHINX
    
    SPHINX --> HTML
    SPHINX --> LATEX
    SPHINX --> EPUB
    SPHINX --> MAN
```

**Sources:** [VLMEvalKit/docs/en/conf.py:1-70](), [VLMEvalKit/docs/en/conf.py:93-131]()

### Project Metadata

The documentation system extracts project metadata from the codebase:

| Configuration Key | Value | Source |
|------------------|-------|--------|
| `project` | `'VLMEvalKit'` | [VLMEvalKit/docs/en/conf.py:26]() |
| `copyright` | `'2023, VLMEvalKit'` | [VLMEvalKit/docs/en/conf.py:27]() |
| `author` | `'VLMEvalKit Authors'` | [VLMEvalKit/docs/en/conf.py:28]() |
| `version_file` | `'../../vlmeval/__init__.py'` | [VLMEvalKit/docs/en/conf.py:31]() |
| `language` | `'en'` | [VLMEvalKit/docs/en/conf.py:81]() |
| `root_doc` | `'index'` | [VLMEvalKit/docs/en/conf.py:84]() |

The version number is dynamically extracted from `vlmeval/__init__.py` using the `get_version()` function, which parses the AST to find the `__version__` assignment.

**Sources:** [VLMEvalKit/docs/en/conf.py:24-49]()

### Build Process

The build process follows this sequence:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Sphinx as "Sphinx Builder"
    participant Config as "conf.py"
    participant Parser as "Source Parsers"
    participant Theme as "Theme Engine"
    participant Output as "Output Files"
    
    Dev->>Sphinx: "Run sphinx-build"
    Sphinx->>Config: "Load configuration"
    Config-->>Sphinx: "Extensions, theme, paths"
    
    Sphinx->>Config: "get_version()"
    Config->>Config: "Parse vlmeval/__init__.py AST"
    Config-->>Sphinx: "Return version"
    
    Sphinx->>Parser: "Parse index.rst"
    Parser-->>Sphinx: "Document tree"
    
    Sphinx->>Parser: "Parse Quickstart.md (via myst_parser)"
    Parser-->>Sphinx: "Document tree"
    
    Sphinx->>Parser: "Parse Development.md (via myst_parser)"
    Parser-->>Sphinx: "Document tree"
    
    Sphinx->>Sphinx: "Run autodoc extension"
    Sphinx->>Sphinx: "Process intersphinx refs"
    
    Sphinx->>Theme: "Apply pytorch_sphinx_theme"
    Theme-->>Sphinx: "HTML templates"
    
    Sphinx->>Output: "Write HTML files"
    Sphinx->>Output: "Copy static assets"
    Output-->>Dev: "Documentation built in _build/"
```

**Sources:** [VLMEvalKit/docs/en/conf.py:1-235]()

### Source Format Support

The documentation system supports multiple source formats through the `source_suffix` configuration:

```python
source_suffix = {
    '.rst': 'restructuredtext',
    '.md': 'markdown',
}
```

**reStructuredText (.rst):** Used for structural documents like `index.rst`. Provides native Sphinx directives like `toctree`, `automodule`, and `autoclass`.

**Markdown (.md):** Used for content-heavy documents like tutorials and guides. Supported via the `myst_parser` extension with MyST (Markedly Structured Text) syntax.

**Sources:** [VLMEvalKit/docs/en/conf.py:76-79](), [VLMEvalKit/docs/en/conf.py:62]()

## Sphinx Extensions

The documentation system uses 12 Sphinx extensions to provide various features:

### Core Documentation Extensions

| Extension | Purpose | Configuration |
|-----------|---------|---------------|
| `sphinx.ext.autodoc` | Generates API documentation from Python docstrings | `autodoc_inherit_docstrings = False`<br/>`autodoc_mock_imports = ['rich', 'attr', 'einops']`<br/>`autodoc_typehints = 'none'` |
| `sphinx.ext.autosummary` | Generates summary tables for modules/classes | Auto-generates stub files |
| `sphinx.ext.napoleon` | Supports Google and NumPy docstring styles | Custom sections for meta/data fields |
| `sphinx.ext.viewcode` | Adds links to highlighted source code | Automatic source linking |
| `sphinx.ext.intersphinx` | Links to external documentation | Mappings for Python, NumPy, PyTorch, MMEngine, Transformers |

**Sources:** [VLMEvalKit/docs/en/conf.py:56-68](), [VLMEvalKit/docs/en/conf.py:211-224](), [VLMEvalKit/docs/en/conf.py:226-231]()

### Content Enhancement Extensions

| Extension | Purpose | Configuration |
|-----------|---------|---------------|
| `myst_parser` | Markdown support with MyST syntax | `myst_heading_anchors = 3`<br/>`myst_enable_extensions = ['colon_fence', 'dollarmath']` |
| `sphinx_copybutton` | Adds copy buttons to code blocks | `copybutton_prompt_text = r'>>> |\.\.\. '`<br/>`copybutton_prompt_is_regexp = True` |
| `sphinx_tabs.tabs` | Provides tabbed content blocks | Default configuration |
| `sphinx_design` | Adds cards, grids, and other UI components | Default configuration |

**Sources:** [VLMEvalKit/docs/en/conf.py:62-67](), [VLMEvalKit/docs/en/conf.py:202-209]()

### Utility Extensions

| Extension | Purpose | Configuration |
|-----------|---------|---------------|
| `notfound.extension` | Custom 404 error page | `notfound_template = '404.html'` |
| `sphinxcontrib.jquery` | Provides jQuery for theme compatibility | Default configuration |

**Sources:** [VLMEvalKit/docs/en/conf.py:65-66](), [VLMEvalKit/docs/en/conf.py:234]()

### Intersphinx Mappings

The `intersphinx` extension enables cross-referencing to external documentation:

```python
intersphinx_mapping = {
    'python': ('https://docs.python.org/3', None),
    'numpy': ('https://numpy.org/doc/stable', None),
    'torch': ('https://pytorch.org/docs/stable/', None),
    'mmengine': ('https://mmengine.readthedocs.io/en/latest/', None),
    'transformers': ('https://huggingface.co/docs/transformers/main/en/', None),
}
```

This allows documentation to link to classes and functions from these libraries using roles like `:py:class:` and `:py:func:`.

**Sources:** [VLMEvalKit/docs/en/conf.py:211-219]()

## Theme Configuration

### PyTorch Sphinx Theme

The documentation uses the `pytorch_sphinx_theme`, which provides a clean, modern interface consistent with PyTorch's documentation style.

**Theme Setup:**

```python
html_theme = 'pytorch_sphinx_theme'
html_theme_path = [pytorch_sphinx_theme.get_html_theme_path()]
```

**Theme Options:**

```python
html_theme_options = {
    'menu': [
        {
            'name': 'GitHub',
            'url': 'https://github.com/open-compass/VLMEvalKit'
        },
    ],
    'menu_lang': 'en',
    'default_edit_on_github': False,
}
```

**Sources:** [VLMEvalKit/docs/en/conf.py:98-116]()

### Static Assets Configuration

The theme is enhanced with custom CSS and JavaScript files:

**CSS Files:**
- DataTables styling: `https://cdn.datatables.net/v/bs4/dt-1.12.1/datatables.min.css`
- Custom styling: `css/readthedocs.css` (from `_static/` directory)

**JavaScript Files:**
- DataTables functionality: `https://cdn.datatables.net/v/bs4/dt-1.12.1/datatables.min.js`
- Custom scripts: `js/custom.js` (from `_static/` directory)

**Sources:** [VLMEvalKit/docs/en/conf.py:122-130]()

### Asset Organization

```mermaid
graph TB
    subgraph "Documentation Root (docs/en/)"
        CONF["conf.py<br/>Configuration"]
        INDEX["index.rst<br/>Entry point"]
        
        subgraph "_static/ Directory"
            CSS["css/readthedocs.css<br/>Custom styles"]
            JS["js/custom.js<br/>Custom scripts"]
            IMAGES["images/<br/>Logos, diagrams"]
        end
        
        subgraph "_templates/ Directory"
            NOTFOUND["404.html<br/>Error page"]
            CUSTOM["Custom HTML templates"]
        end
        
        subgraph "Content Directories"
            GETSTARTED["get_started/<br/>Quickstart.md"]
            ADVANCED["advanced_guides/<br/>Development.md"]
        end
    end
    
    CONF -->|"html_static_path"| _static/
    CONF -->|"templates_path"| _templates/
    CONF -->|"html_css_files"| CSS
    CONF -->|"html_js_files"| JS
    CONF -->|"notfound_template"| NOTFOUND
    
    INDEX -->|"toctree"| GETSTARTED
    INDEX -->|"toctree"| ADVANCED
```

**Sources:** [VLMEvalKit/docs/en/conf.py:70-71](), [VLMEvalKit/docs/en/conf.py:122-130]()

## Documentation Structure

### Entry Point and Navigation

The main entry point is `index.rst`, which defines the documentation structure using `toctree` directives:

```rst
.. toctree::
   :maxdepth: 1
   :caption: Start Your First Step

   get_started/Quickstart.md

.. toctree::
   :maxdepth: 1
   :caption: Advanced Tutorial

   advanced_guides/Development.md
```

Each `toctree` directive creates a navigation section with:
- `:maxdepth:` controlling hierarchy depth
- `:caption:` providing section titles
- Relative paths to content files

**Sources:** [VLMEvalKit/docs/en/index.rst:1-49]()

### Content Organization

```mermaid
graph LR
    subgraph "Documentation Hierarchy"
        ROOT["index.rst<br/>Welcome Page"]
        
        subgraph "Start Your First Step"
            QUICK["Quickstart.md<br/>Environment setup<br/>First evaluation"]
        end
        
        subgraph "Advanced Tutorial"
            DEV["Development.md<br/>Custom benchmarks<br/>Model integration"]
        end
        
        subgraph "Index Pages"
            GENINDEX["genindex<br/>General Index"]
            SEARCH["search<br/>Search Page"]
        end
    end
    
    ROOT --> QUICK
    ROOT --> DEV
    ROOT --> GENINDEX
    ROOT --> SEARCH
```

**Sources:** [VLMEvalKit/docs/en/index.rst:15-48]()

## Multi-language Support

The documentation system supports three languages through separate directory structures:

### Language Directory Structure

```mermaid
graph TB
    subgraph "Repository Root"
        subgraph "docs/ Directory"
            subgraph "English (en/)"
                EN_CONF["conf.py<br/>language='en'"]
                EN_INDEX["index.rst"]
                EN_STATIC["_static/"]
                EN_CONTENT["Content directories"]
            end
            
            subgraph "Chinese (zh-CN/)"
                ZH_CONF["conf.py<br/>language='zh_CN'"]
                ZH_INDEX["index.rst"]
                ZH_STATIC["_static/"]
                ZH_CONTENT["Content directories"]
            end
            
            subgraph "Japanese (ja/)"
                JA_CONF["conf.py<br/>language='ja'"]
                JA_INDEX["index.rst"]
                JA_STATIC["_static/"]
                JA_CONTENT["Content directories"]
            end
        end
    end
    
    EN_CONF -->|"Builds to"| EN_BUILD["_build/html/"]
    ZH_CONF -->|"Builds to"| ZH_BUILD["_build/html/"]
    JA_CONF -->|"Builds to"| JA_BUILD["_build/html/"]
```

Each language directory contains:
- Its own `conf.py` with `language` setting
- Localized content files (`.rst` and `.md`)
- Shared theme configuration
- Language-specific static assets

**Language Configuration Example:**

```python
# English: docs/en/conf.py
language = 'en'

# Chinese: docs/zh-CN/conf.py
language = 'zh_CN'

# Japanese: docs/ja/conf.py
language = 'ja'
```

**Sources:** [VLMEvalKit/docs/en/conf.py:81]()

### Shared Theme Configuration

While content is localized, all languages share the same theme configuration:

```python
html_theme_options = {
    'menu': [
        {
            'name': 'GitHub',
            'url': 'https://github.com/open-compass/VLMEvalKit'
        },
    ],
    'menu_lang': 'en',  # Each language sets this appropriately
}
```

The `menu_lang` parameter determines which language's navigation menu to display.

**Sources:** [VLMEvalKit/docs/en/conf.py:105-116]()

## Output Formats

The documentation system generates multiple output formats from the same source:

### HTML Output

**Configuration:**
- Base output name: `htmlhelp_basename = 'vlmevalkitdoc'`
- Supported image types prioritized for web display
- Custom 404 error page via `notfound.extension`

**Sources:** [VLMEvalKit/docs/en/conf.py:135](), [VLMEvalKit/docs/en/conf.py:197-199]()

### LaTeX/PDF Output

**Configuration:**

```python
latex_documents = [
    (root_doc, 'vlmevalkit.tex', 'VLMEvalKit Documentation', author, 'manual'),
]
```

Generates `vlmevalkit.tex` which can be compiled to PDF using LaTeX.

**Sources:** [VLMEvalKit/docs/en/conf.py:156-159]()

### Man Pages

**Configuration:**

```python
man_pages = [
    (root_doc, 'vlmevalkit', 'VLMEvalKit Documentation', [author], 1)
]
```

Generates Unix man pages for command-line documentation.

**Sources:** [VLMEvalKit/docs/en/conf.py:165-166]()

### EPUB

**Configuration:**

```python
epub_title = project
epub_exclude_files = ['search.html']
```

Generates EPUB e-book format for offline reading.

**Sources:** [VLMEvalKit/docs/en/conf.py:182-194]()

## Build Workflow and Integration

### Local Build Process

```mermaid
flowchart LR
    subgraph "Development Environment"
        DEV["Developer"]
        EDIT["Edit .md/.rst files"]
    end
    
    subgraph "Build Commands"
        BUILD["sphinx-build -b html<br/>docs/en _build/html"]
        CLEAN["make clean"]
    end
    
    subgraph "Output"
        HTML_OUT["_build/html/<br/>Static HTML"]
        SERVE["Local preview<br/>http://localhost:8000"]
    end
    
    DEV --> EDIT
    EDIT --> BUILD
    CLEAN --> BUILD
    BUILD --> HTML_OUT
    HTML_OUT --> SERVE
    SERVE --> DEV
```

### Read the Docs Integration

The documentation is configured for automatic builds on Read the Docs:

**Configuration Elements:**
- `html_context['github_version']` set to `'latest'` for version tracking
- Theme options configured for public deployment
- Extensions chosen for Read the Docs compatibility

**Sources:** [VLMEvalKit/docs/en/conf.py:85-87]()

### Image Type Priority

For optimal web display, image types are prioritized:

```python
StandaloneHTMLBuilder.supported_image_types = [
    'image/svg+xml',  # Vector graphics (highest priority)
    'image/gif',      # Animated images
    'image/png',      # Lossless raster
    'image/jpeg'      # Compressed photos
]
```

**Sources:** [VLMEvalKit/docs/en/conf.py:197-199]()

## Summary

The VLMEvalKit documentation system is a comprehensive Sphinx-based infrastructure that provides:

1. **Multi-format support**: Both reStructuredText and Markdown content via MyST parser
2. **Multi-language support**: Separate builds for English, Chinese, and Japanese
3. **Rich extensions**: 12 Sphinx extensions for autodoc, code highlighting, cross-referencing, and UI components
4. **Professional theming**: PyTorch Sphinx theme with custom CSS and JavaScript enhancements
5. **Multiple output formats**: HTML, PDF, EPUB, and man pages from the same source
6. **External references**: Intersphinx integration with Python, PyTorch, NumPy, MMEngine, and Transformers documentation

The system is designed for maintainability with dynamic version extraction, mock imports for optional dependencies, and clear separation between content and configuration. The modular architecture allows each language version to be built independently while sharing common theme and extension configurations.

**Sources:** [VLMEvalKit/docs/en/conf.py:1-235](), [VLMEvalKit/docs/en/index.rst:1-49]()

---

