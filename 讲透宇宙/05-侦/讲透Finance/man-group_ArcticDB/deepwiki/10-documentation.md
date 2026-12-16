<!-- source: DeepWiki mcp.deepwiki.com · repo man-group/ArcticDB · page 10 Documentation · fetched 2026-11-12 -->

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs_build.yml](.github/workflows/docs_build.yml)
- [.github/workflows/ec2_runner_jobs.yml](.github/workflows/ec2_runner_jobs.yml)
- [.github/workflows/persistent_storage.yml](.github/workflows/persistent_storage.yml)
- [docs/README.md](docs/README.md)
- [docs/mkdocs/docs/api/index.md](docs/mkdocs/docs/api/index.md)
- [docs/mkdocs/docs/api/processing.md](docs/mkdocs/docs/api/processing.md)
- [docs/mkdocs/docs/faq.md](docs/mkdocs/docs/faq.md)
- [docs/mkdocs/docs/index.md](docs/mkdocs/docs/index.md)
- [docs/mkdocs/mkdocs.yml](docs/mkdocs/mkdocs.yml)
- [docs/mkdocs/overrides/main.html](docs/mkdocs/overrides/main.html)

</details>



## Purpose and Scope

This page documents ArcticDB's documentation system, covering the build pipeline, content generation, and deployment infrastructure that produces the user-facing documentation at docs.arcticdb.io. The system combines static site generation with automated API reference extraction to create comprehensive technical documentation.

For information about the actual technical content and user guides, see the published documentation at docs.arcticdb.io. For details about the build system that compiles the codebase itself, see [Build System](#7).

## Documentation Architecture

The documentation system is built on MkDocs with multiple plugins and automated workflows to handle different content types and deployment scenarios.

### Core Documentation Stack

```mermaid
graph TB
    subgraph "Content Sources"
        MarkdownFiles["Markdown Files<br/>docs/mkdocs/docs/"]
        JupyterNotebooks["Jupyter Notebooks<br/>notebooks/*.ipynb"]
        PythonDocstrings["Python Docstrings<br/>python/arcticdb/"]
        CppExtensions["C++ Extensions<br/>arcticdb_ext module"]
    end
    
    subgraph "Processing Pipeline"
        MkDocs["MkDocs<br/>Static Site Generator"]
        MkDocsStrings["mkdocstrings<br/>Python API Extraction"]
        MkDocsJupyter["mkdocs-jupyter<br/>Notebook Integration"]
        Pybind11Stubgen["pybind11-stubgen<br/>C++ Stub Generation"]
    end
    
    subgraph "Build System"
        GitHubActions["GitHub Actions<br/>docs_build.yml"]
        Mike["mike<br/>Version Management"]
        Black["black<br/>Code Formatting"]
    end
    
    subgraph "Output"
        StaticSite["Static HTML Site<br/>docs/mkdocs/site/"]
        VersionedDocs["Versioned Docs<br/>docs-pages branch"]
        LiveSite["docs.arcticdb.io<br/>Netlify Hosting"]
    end
    
    MarkdownFiles --> MkDocs
    JupyterNotebooks --> MkDocsJupyter
    PythonDocstrings --> MkDocsStrings
    CppExtensions --> Pybind11Stubgen
    
    MkDocs --> GitHubActions
    MkDocsJupyter --> GitHubActions
    MkDocsStrings --> GitHubActions
    Pybind11Stubgen --> GitHubActions
    
    GitHubActions --> Mike
    GitHubActions --> Black
    Mike --> StaticSite
    StaticSite --> VersionedDocs
    VersionedDocs --> LiveSite
```

Sources: [docs/mkdocs/mkdocs.yml:55-90](), [.github/workflows/docs_build.yml:52-56](), [docs/README.md:20-36]()

### MkDocs Configuration Structure

The documentation configuration defines the site structure, plugins, and content processing rules:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| **Site Metadata** | `site_name`, `site_url`, `repo_url` | Basic site information and GitHub integration |
| **Theme** | `material` with custom overrides | UI styling and navigation features |
| **Plugins** | `mkdocstrings`, `mkdocs-jupyter`, `mike` | Content processing and versioning |
| **Navigation** | Structured nav tree | Organized content hierarchy |
| **Extensions** | `admonition`, `pymdownx.superfences` | Enhanced markdown features |

Sources: [docs/mkdocs/mkdocs.yml:1-90]()

## Build System Components

### GitHub Actions Workflow

The documentation build process is automated through a comprehensive GitHub Actions workflow:

```mermaid
graph TB
    subgraph "Trigger Events"
        WorkflowDispatch["Manual Trigger<br/>workflow_dispatch"]
        WorkflowCall["Automated Call<br/>workflow_call"]
    end
    
    subgraph "Input Parameters"
        VersionInput["version: string<br/>Git tag format"]
        LatestInput["latest: boolean<br/>Alias as latest"]
        DeployInput["deploy: boolean<br/>Push to docs-pages"]
    end
    
    subgraph "Build Steps"
        Checkout["Checkout Code<br/>actions/checkout"]
        FetchPages["Fetch docs-pages<br/>git fetch origin"]
        DownloadWheel["Download Wheel<br/>dawidd6/action-download-artifact"]
        InstallDeps["Install Dependencies<br/>pip install mkdocs-material..."]
        StubGeneration["Generate Stubs<br/>pybind11-stubgen arcticdb_ext"]
        MikeDeploy["Version Deploy<br/>mike deploy"]
    end
    
    subgraph "Outputs"
        DocsPages["docs-pages Branch<br/>GitHub Repository"]
        NetlifyDeploy["Netlify Deploy<br/>docs.arcticdb.io"]
    end
    
    WorkflowDispatch --> VersionInput
    WorkflowCall --> VersionInput
    VersionInput --> Checkout
    LatestInput --> MikeDeploy
    DeployInput --> DocsPages
    
    Checkout --> FetchPages
    FetchPages --> DownloadWheel
    DownloadWheel --> InstallDeps
    InstallDeps --> StubGeneration
    StubGeneration --> MikeDeploy
    MikeDeploy --> DocsPages
    DocsPages --> NetlifyDeploy
```

Sources: [.github/workflows/docs_build.yml:1-98]()

### Dependency Management

The build system requires specific Python packages for different aspects of documentation generation:

- **mkdocs-material**: Material Design theme
- **mkdocs-jupyter**: Jupyter notebook integration  
- **mkdocstrings[python]**: Python API documentation extraction
- **black**: Code formatting for signatures
- **pybind11-stubgen**: C++ extension stub generation
- **mike**: Versioned documentation management

Sources: [.github/workflows/docs_build.yml:55](), [docs/README.md:30-36]()

## Content Generation Pipeline

### API Documentation Extraction

The system automatically generates API reference documentation from Python source code and C++ extensions:

```mermaid
graph LR
    subgraph "Python Sources"
        PythonModules["Python Modules<br/>arcticdb.*"]
        Docstrings["NumPy-style<br/>Docstrings"]
    end
    
    subgraph "C++ Extensions"
        Pybind11Module["arcticdb_ext<br/>pybind11 module"]
        StubFiles["Generated Stubs<br/>arcticdb_ext.pyi"]
    end
    
    subgraph "Processing"
        MkDocsStrings["mkdocstrings Handler<br/>python handler"]
        GriffeParser["griffe Parser<br/>Python AST analysis"]
    end
    
    subgraph "Output"
        APIReference["API Reference<br/>api/*.md files"]
    end
    
    PythonModules --> MkDocsStrings
    Docstrings --> MkDocsStrings
    Pybind11Module --> StubFiles
    StubFiles --> MkDocsStrings
    MkDocsStrings --> GriffeParser
    GriffeParser --> APIReference
```

Sources: [docs/mkdocs/mkdocs.yml:63-89](), [.github/workflows/docs_build.yml:68-74]()

### Content Organization

The documentation follows a hierarchical structure defined in the MkDocs navigation configuration:

| Section | Path | Content Type |
|---------|------|--------------|
| **Home** | `index.md`, `history.md`, `faq.md` | Getting started and overview |
| **Guides** | `tutorials/`, `technical/` | User tutorials and technical guides |  
| **Notebooks** | `notebooks/*.ipynb` | Interactive examples |
| **API Reference** | `api/*.md` | Auto-generated API documentation |

Sources: [docs/mkdocs/mkdocs.yml:91-142]()

## Versioned Documentation System

### Mike Version Management

The documentation uses `mike` for managing multiple versions simultaneously:

```mermaid
graph TB
    subgraph "Version Sources"
        MasterBranch["master Branch<br/>Development docs"]
        ReleaseTags["Release Tags<br/>v{version}-docs"]
    end
    
    subgraph "Mike Operations"
        MikeDeploy["mike deploy<br/>Version creation"]
        MikeSetDefault["mike set-default<br/>Latest alias"]
        MikeList["mike list<br/>Version listing"]
    end
    
    subgraph "Git Branches"
        DocsBranch["docs-pages Branch<br/>Compiled HTML"]
        WorkingBranch["Working Branch<br/>Source changes"]
    end
    
    subgraph "Deployment"
        NetlifyCD["Netlify CD<br/>Continuous deployment"]
        LiveSite["docs.arcticdb.io<br/>Version selector"]
    end
    
    MasterBranch --> MikeDeploy
    ReleaseTags --> MikeDeploy
    MikeDeploy --> DocsBranch
    MikeSetDefault --> DocsBranch
    DocsBranch --> NetlifyCD
    NetlifyCD --> LiveSite
    
    WorkingBranch --> MasterBranch
    WorkingBranch --> ReleaseTags
```

Sources: [.github/workflows/docs_build.yml:82-97](), [docs/README.md:76-108]()

### Version Workflow

The versioned documentation follows specific Git conventions:

1. **Development builds**: Built from selected branch HEAD, labeled as 'dev'
2. **Release builds**: Built from `v{version}-docs` tags  
3. **Latest alias**: Applied to the most recent stable release
4. **Branch management**: Release-specific branches like `v4.0.2-docs-branch`

Sources: [docs/README.md:92-108]()

## Development Workflow

### Local Development Setup

Developers can build and serve documentation locally using the standard MkDocs workflow:

```bash
# Install dependencies
pip install mkdocs-material mkdocs-jupyter mkdocstrings[python] black pybind11-stubgen mike

# Generate C++ extension stubs
cd docs/mkdocs  
pybind11-stubgen arcticdb_ext --ignore-all-errors -o .

# Build documentation
mkdocs build

# Serve development server
mkdocs serve -a 0.0.0.0:8000
```

Sources: [docs/README.md:52-67]()

### Template Customization

The documentation includes custom template overrides for enhanced functionality:

- **Version placeholder replacement**: Updates GitHub links to point to correct version
- **Notebook integration**: Adds GitHub and Google Colab links for notebooks  
- **Navigation enhancements**: Custom styling and navigation features

Sources: [docs/mkdocs/overrides/main.html:1-53](), [.github/workflows/docs_build.yml:57-66]()

### Quality Assurance

The build system includes several quality checks:

| Check Type | Implementation | Purpose |
|------------|----------------|---------|
| **Link validation** | `strict: true`, `validation` config | Ensures all internal links work |
| **Stub generation** | `pybind11-stubgen --ignore-all-errors` | Handles C++ extension documentation |
| **Code formatting** | `black` integration | Consistent code example formatting |

Sources: [docs/mkdocs/mkdocs.yml:7-13](), [.github/workflows/docs_build.yml:68-74]()