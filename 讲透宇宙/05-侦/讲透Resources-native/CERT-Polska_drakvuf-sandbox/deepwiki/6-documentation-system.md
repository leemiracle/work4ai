<!-- source: DeepWiki mcp.deepwiki.com · repo CERT-Polska/drakvuf-sandbox · page 6 Documentation System · fetched 2026-11-16 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/.gitignore](docs/.gitignore)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/faq.rst](docs/faq.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [drakrun/version.py](drakrun/version.py)

</details>



The DRAKVUF Sandbox project uses a comprehensive documentation system built with Sphinx to create and maintain technical documentation. This page describes how documentation is structured, built, and deployed, providing a guide for both documentation contributors and readers.

## Overview

DRAKVUF Sandbox documentation is written in reStructuredText (RST) format and built using Sphinx, a powerful documentation generator. The documentation is automatically built and published to Read the Docs whenever changes are pushed to the repository.

Sources: [docs/conf.py](), [.readthedocs.yaml]()

## Documentation Architecture

### Documentation System Components

```mermaid
flowchart TD
    subgraph "Source Files"
        RST["RST Content Files"]
        CONF["conf.py Configuration"]
        REQ["requirements.txt"]
        MAKE["Makefile"]
    end
    
    subgraph "Build Tools"
        SPHINX["Sphinx Generator"]
        RTD["Read the Docs Platform"]
    end
    
    subgraph "Output Formats"
        HTML["HTML Documentation"]
        PDF["PDF Documentation"]
    end
    
    RST --> SPHINX
    CONF --> SPHINX
    REQ --> SPHINX
    SPHINX --> HTML
    SPHINX --> PDF
    
    MAKE --> SPHINX
    
    GIT["GitHub Repository"] --> RTD
    RTD --> SPHINX
    HTML --> WEBSITE["Published Website"]
    PDF --> WEBSITE
```

Sources: [docs/conf.py](), [.readthedocs.yaml](), [docs/Makefile]()

### Documentation Build Process

```mermaid
sequenceDiagram
    participant Author as "Documentation Author"
    participant Repo as "GitHub Repository"
    participant RTD as "Read the Docs"
    participant Sphinx as "Sphinx Builder"
    
    Author->>Repo: Push documentation changes
    Repo->>RTD: Webhook triggers build
    RTD->>Sphinx: Launch build process
    Sphinx->>Sphinx: Install dependencies from requirements.txt
    Sphinx->>Sphinx: Process RST files
    Sphinx->>Sphinx: Generate HTML and PDF
    Sphinx->>RTD: Return build artifacts
    RTD->>RTD: Publish documentation
```

Sources: [.readthedocs.yaml]()

## File Structure

The documentation system consists of several key files and directories that work together to produce the final documentation:

```mermaid
flowchart TD
    DOCS["docs/ (Documentation Root)"]
    DOCS --> CONF["conf.py (Sphinx Configuration)"]
    DOCS --> REQ["requirements.txt (Dependencies)"]
    DOCS --> RST["*.rst (Content Files)"]
    DOCS --> MAKE["Makefile (Build Commands)"]
    DOCS --> STATIC["_static/ (Static Assets)"]
    DOCS --> TEMPLATES["_templates/ (Custom Templates)"]
    DOCS --> BUILD["_build/ (Build Output)"]
    
    ROOT["Repository Root"]
    ROOT --> DOCS
    ROOT --> RTDYAML[".readthedocs.yaml (RTD Configuration)"]
```

Sources: [docs/.gitignore](), [docs/Makefile](), [docs/conf.py]()

### Key Files

| File | Purpose |
|------|---------|
| `docs/conf.py` | Sphinx configuration file that defines project settings, extensions, themes and build options |
| `docs/requirements.txt` | Lists Python packages required to build the documentation |
| `.readthedocs.yaml` | Configuration for the Read the Docs build environment |
| `docs/Makefile` | Contains commands for building documentation locally |
| `docs/*.rst` | ReStructuredText content files (e.g., faq.rst) |

Sources: [docs/conf.py](), [docs/requirements.txt](), [.readthedocs.yaml](), [docs/Makefile](), [docs/faq.rst]()

## Sphinx Configuration

The documentation uses Sphinx 6.1.3 with the following key configuration settings:

### Project Information

```python
project = 'DRAKVUF Sandbox'
copyright = '2025, CERT Polska'
author = 'CERT Polska'
release = 'v0.19.0-alpha2'
```

This information is defined in [docs/conf.py:25-30]()

### Extensions and Theme

The documentation system uses several Sphinx extensions:

```python
extensions = [
    "sphinx_rtd_theme",
    "IPython.sphinxext.ipython_console_highlighting",
    "sphinx.ext.graphviz",
]

html_theme = 'sphinx_rtd_theme'
```

These extensions provide:
- Read the Docs theme integration
- IPython console syntax highlighting
- Graphviz diagram support

Sources: [docs/conf.py:39-43](), [docs/conf.py:61]()

## Read the Docs Integration

The `.readthedocs.yaml` file configures the automatic build process on Read the Docs:

```yaml
version: 2
build:
  os: ubuntu-22.04
  tools:
    python: "3.11"
sphinx:
  configuration: docs/conf.py
formats:
  - pdf
python:
  install:
  - requirements: docs/requirements.txt
```

This configuration:
- Specifies Ubuntu 22.04 as the build environment
- Uses Python 3.11
- Points to the Sphinx configuration file
- Enables PDF output generation
- Installs required dependencies

Sources: [.readthedocs.yaml]()

## Building Documentation Locally

To build the documentation locally, follow these steps:

1. Install required dependencies:
   ```bash
   pip install -r docs/requirements.txt
   ```

2. Navigate to the docs directory and run make:
   ```bash
   cd docs
   make html     # For HTML output
   # or
   make latexpdf # For PDF output
   ```

3. The built documentation will be available in the `docs/_build` directory.

Sources: [docs/Makefile](), [docs/requirements.txt]()

## Documentation Format

DRAKVUF Sandbox documentation is written in reStructuredText (RST), a plaintext markup language. Here's an example from the FAQ page:

```
===================
DRAKVUF Sandbox FAQ
===================

Can I run DRAKVUF Sandbox in the cloud?
---------------------------------------

We've done some research regarding the deployment of the sandbox in the cloud.
...
```

RST features used in the documentation include:
- Section headers with underlines
- Code blocks with syntax highlighting
- Hyperlinks
- Lists and tables
- Cross-references between documents

Sources: [docs/faq.rst]()

## Dependencies

The documentation build process relies on several key Python packages:

| Package | Version | Purpose |
|---------|---------|---------|
| Sphinx | 6.1.3 | Core documentation generator |
| sphinx-rtd-theme | 1.2.0 | Read the Docs theme |
| sphinxcontrib-applehelp | 1.0.4 | Apple Help output |
| sphinxcontrib-devhelp | 1.0.2 | DevHelp output |
| sphinxcontrib-htmlhelp | 2.0.1 | HTML help output |
| sphinxcontrib-jsmath | 1.0.1 | JavaScript math support |
| sphinxcontrib-qthelp | 1.0.3 | Qt help output |
| sphinxcontrib-serializinghtml | 1.1.5 | Serialized HTML output |

Sources: [docs/requirements.txt]()

## Documentation Workflow

```mermaid
flowchart LR
    subgraph "Documentation Process"
        Write["Write/Update RST Files"] --> LocalBuild["Local Build & Test"]
        LocalBuild --> Commit["Commit Changes"]
        Commit --> Push["Push to GitHub"]
        Push --> AutoBuild["Automatic Build on Read the Docs"]
        AutoBuild --> Publish["Published Documentation"]
    end
```

Sources: [.readthedocs.yaml](), [docs/Makefile]()

## Version Management

The documentation version is tied to the software version, which is defined in [drakrun/version.py]() and referenced in [docs/conf.py:30](). This ensures that documentation versions match the software release they document.

---

