<!-- source: DeepWiki mcp.deepwiki.com · repo david-cortes/contextualbandits · page 7 Documentation System · fetched 2026-12-07 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/__init__.py](contextualbandits/__init__.py)
- [docs/.readthedocs.yaml](docs/.readthedocs.yaml)
- [docs/conf.py](docs/conf.py)

</details>



This document describes the documentation infrastructure used for the contextualbandits package, including the Sphinx configuration, Read the Docs integration, and automated documentation generation process. The system automatically generates API documentation from docstrings and builds both HTML and downloadable formats.

For information about the examples and tutorials that form part of the user-facing documentation, see [Examples and Tutorials](#5).

## Documentation Architecture

The documentation system is built on Sphinx with automatic API documentation generation and Read the Docs hosting. The system extracts docstrings from Python modules to create comprehensive API reference documentation.

```mermaid
graph TD
    subgraph "Source Files"
        PythonModules["Python Modules\n(*.py files)"]
        Docstrings["Docstrings\n(NumPy/Google style)"]
        RSTFiles["RST Files\n(*.rst)"]
    end
    
    subgraph "Sphinx Configuration"
        ConfPy["conf.py\nSphinx Configuration"]
        Extensions["Sphinx Extensions\nautodoc, napoleon, rtd_theme"]
        Templates["Templates\n_templates/"]
        StaticFiles["Static Files\n_static/"]
    end
    
    subgraph "Build Process"
        SphinxBuild["sphinx-build\nDocumentation Generator"]
        AutoDoc["autodoc\nAPI Extraction"]
        Napoleon["napoleon\nDocstring Parser"]
    end
    
    subgraph "Output Formats"
        HTMLDocs["HTML Documentation\n_build/html/"]
        PDFDocs["PDF Documentation\n(optional)"]
        SearchIndex["Search Index\nsearchindex.js"]
    end
    
    subgraph "Deployment"
        ReadTheDocs["Read the Docs\nHosting Platform"]
        RTDConfig[".readthedocs.yaml\nBuild Configuration"]
        Requirements["requirements.txt\nBuild Dependencies"]
    end
    
    PythonModules --> AutoDoc
    Docstrings --> Napoleon
    RSTFiles --> SphinxBuild
    
    ConfPy --> SphinxBuild
    Extensions --> SphinxBuild
    Templates --> SphinxBuild
    StaticFiles --> SphinxBuild
    
    AutoDoc --> SphinxBuild
    Napoleon --> SphinxBuild
    
    SphinxBuild --> HTMLDocs
    SphinxBuild --> PDFDocs
    SphinxBuild --> SearchIndex
    
    RTDConfig --> ReadTheDocs
    Requirements --> ReadTheDocs
    HTMLDocs --> ReadTheDocs
```

Sources: [docs/conf.py:1-189](), [docs/.readthedocs.yaml:1-37]()

## Sphinx Configuration

The documentation system is configured through `conf.py` which defines the core Sphinx settings, extensions, and output formatting options.

### Core Extensions and Settings

The system uses three primary Sphinx extensions:

| Extension | Purpose | Configuration |
|-----------|---------|---------------|
| `sphinx.ext.autodoc` | Automatic API documentation from docstrings | Extracts module, class, and function documentation |
| `sphinx.ext.napoleon` | NumPy/Google docstring parsing | `napoleon_google_docstring = False`, `napoleon_use_ivar = True` |
| `sphinx_rtd_theme` | Read the Docs theme | HTML theme for consistent styling |

```mermaid
graph LR
    subgraph "Docstring Processing Pipeline"
        SourceCode["Python Source Code\nwith Docstrings"]
        AutodocExtraction["autodoc Extension\nCode Analysis"]
        NapoleonParsing["napoleon Extension\nDocstring Parsing"]
        SphinxGeneration["Sphinx Generation\nRST Creation"]
        HTMLOutput["HTML Output\nFormatted Documentation"]
    end
    
    SourceCode --> AutodocExtraction
    AutodocExtraction --> NapoleonParsing
    NapoleonParsing --> SphinxGeneration
    SphinxGeneration --> HTMLOutput
```

Sources: [docs/conf.py:34-38]()

### Project Configuration

The documentation is configured with the following project metadata and build settings:

- **Project Name**: "Contextual Bandits" [docs/conf.py:53]()
- **Author**: "David Cortes" [docs/conf.py:55]()
- **Master Document**: `index.rst` [docs/conf.py:50]()
- **Source Format**: reStructuredText (`.rst`) [docs/conf.py:47]()

### HTML Theme Configuration

The system uses the Read the Docs theme with specific navigation settings optimized for deep API documentation:

```python
html_theme_options = {
    'collapse_navigation': False,
    'sticky_navigation': False,
    'navigation_depth': 4,
}
```

Sources: [docs/conf.py:104-108]()

## Read the Docs Integration

The documentation is automatically built and deployed using Read the Docs through the `.readthedocs.yaml` configuration file.

### Build Environment

```mermaid
graph TD
    subgraph "Read the Docs Build Environment"
        BuildOS["Ubuntu 22.04\nBuild Operating System"]
        PythonVersion["Python 3.11\nPython Runtime"]
        SystemPackages["System Packages\ngcc, g++"]
    end
    
    subgraph "Build Dependencies"
        DocRequirements["docs/requirements.txt\nPython Dependencies"]
        PackageInstall["pip install .\nPackage Installation"]
    end
    
    subgraph "Build Process"
        SphinxConfig["docs/conf.py\nSphinx Configuration"]
        AutomaticBuild["Automated Build\nTriggered by Git commits"]
        DocumentationOutput["Generated Documentation\nHTML + Search Index"]
    end
    
    BuildOS --> PythonVersion
    PythonVersion --> SystemPackages
    SystemPackages --> DocRequirements
    DocRequirements --> PackageInstall
    PackageInstall --> SphinxConfig
    SphinxConfig --> AutomaticBuild
    AutomaticBuild --> DocumentationOutput
```

The build configuration specifies:
- **Operating System**: Ubuntu 22.04 [docs/.readthedocs.yaml:9]()
- **Python Version**: 3.11 [docs/.readthedocs.yaml:14]()
- **System Dependencies**: gcc, g++ for compiling extensions [docs/.readthedocs.yaml:10-12]()
- **Configuration File**: `docs/conf.py` [docs/.readthedocs.yaml:22]()

Sources: [docs/.readthedocs.yaml:1-37]()

### Dependency Management

The Read the Docs build process installs dependencies in two phases:

1. **Documentation Dependencies**: Installed from `docs/requirements.txt` [docs/.readthedocs.yaml:34]()
2. **Package Installation**: The contextualbandits package itself is installed via pip [docs/.readthedocs.yaml:35-36]()

This ensures that autodoc can import and analyze all modules from the package during documentation generation.

## Documentation Structure

The documentation system automatically generates API reference from the package structure defined in the main `__init__.py` file.

### Module Organization

The package exposes four main modules that are documented:

```mermaid
graph TD
    subgraph "Package Structure"
        InitFile["contextualbandits/__init__.py\nPackage Entry Point"]
        OnlineModule["contextualbandits.online\nOnline Learning Algorithms"]
        OffpolicyModule["contextualbandits.offpolicy\nOff-policy Methods"]
        EvaluationModule["contextualbandits.evaluation\nPolicy Evaluation"]
        LinregModule["contextualbandits.linreg\nLinear Regression"]
    end
    
    subgraph "Documentation Generation"
        AutodocScanning["autodoc Module Scanning"]
        DocstringExtraction["Docstring Extraction"]
        APIReference["Generated API Reference"]
    end
    
    InitFile --> OnlineModule
    InitFile --> OffpolicyModule  
    InitFile --> EvaluationModule
    InitFile --> LinregModule
    
    OnlineModule --> AutodocScanning
    OffpolicyModule --> AutodocScanning
    EvaluationModule --> AutodocScanning
    LinregModule --> AutodocScanning
    
    AutodocScanning --> DocstringExtraction
    DocstringExtraction --> APIReference
```

Sources: [contextualbandits/__init__.py:1-5]()

### Output Formats

The Sphinx configuration supports multiple output formats:

| Format | Purpose | Configuration |
|--------|---------|---------------|
| HTML | Primary web documentation | Read the Docs theme with navigation |
| HTMLHelp | Windows help files | `htmlhelp_basename = 'ContextualBanditsdoc'` |
| LaTeX/PDF | Printable documentation | LaTeX document class configuration |
| Manual Pages | Unix man pages | Manual page generation for command-line tools |

Sources: [docs/conf.py:134](), [docs/conf.py:160-163](), [docs/conf.py:170-173]()

## Build Process and Automation

The documentation build process is fully automated and triggered by code changes to the repository. The system handles both local development builds and production deployment.

### Local Development

For local documentation building, the system detects the environment and configures the theme appropriately:

```python
on_rtd = os.environ.get('READTHEDOCS', None) == 'True'

if not on_rtd:  # only import and set the theme if we're building docs locally
    import sphinx_rtd_theme
    html_theme = 'sphinx_rtd_theme'
    html_theme_path = [sphinx_rtd_theme.get_html_theme_path()]
```

Sources: [docs/conf.py:91-96]()

### Production Deployment

Read the Docs automatically builds documentation when:
- Code is pushed to the repository
- Pull requests are created (for preview builds)
- Manual builds are triggered through the Read the Docs interface

The build process compiles any Cython extensions needed for autodoc to successfully import the package modules, ensuring complete API documentation generation.

Sources: [docs/.readthedocs.yaml:8-19]()