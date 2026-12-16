<!-- source: DeepWiki mcp.deepwiki.com · repo kedro-org/kedro · page 1 Kedro Overview · fetched 2026-11-19 -->

# Kedro Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [kedro/__init__.py](kedro/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Kedro framework, explaining its core purpose, architectural components, and typical usage patterns. It serves as the entry point for understanding how Kedro's various systems work together to create reproducible, maintainable data science pipelines.

For detailed information about specific subsystems, see: [Data Management](#2), [Pipeline System](#3), [Runner System](#4), [Session and Context](#5), [Configuration System](#6), [Command Line Interface](#7), and [Extension Points and Hooks](#9).

## What is Kedro?

Kedro is a Python framework designed to make data science code production-ready by applying software engineering best practices. As defined in the codebase, Kedro "makes it easy to build robust and scalable data pipelines by providing uniform project templates, data abstraction, configuration and pipeline assembly" [kedro/__init__.py:1-4]().

The framework addresses key challenges in data science workflows by providing:

- **Reproducibility**: Standardized project structure and configuration management
- **Maintainability**: Modular pipeline design and clear separation of concerns  
- **Scalability**: Multiple execution strategies and deployment options
- **Collaboration**: Consistent patterns and tooling across teams

**Core Architecture Components**

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["KedroCLI<br/>Command Router"]
        IPython["IPython Integration<br/>Jupyter Support"]
    end
    
    subgraph "Project Management Layer" 
        Session["KedroSession<br/>Lifecycle Management"]
        Context["KedroContext<br/>Project Configuration"]
        Settings["Settings<br/>Project Settings"]
    end
    
    subgraph "Configuration Layer"
        ConfigLoader["OmegaConfigLoader<br/>Config Management"]
        Hooks["Hook Manager<br/>Extension Points"]
    end
    
    subgraph "Pipeline Execution Layer"
        Pipeline["Pipeline<br/>Execution Graph"]
        Node["Node<br/>Computation Unit"]
        Runner["AbstractRunner<br/>Execution Strategy"]
    end
    
    subgraph "Data Management Layer"
        Catalog["DataCatalog<br/>Dataset Registry"]
        Dataset["AbstractDataset<br/>Data Interface"]
        Resolver["CatalogConfigResolver<br/>Pattern Resolution"]
    end
    
    CLI --> Session
    IPython --> Session
    Session --> Context
    Context --> ConfigLoader
    Context --> Hooks
    Context --> Catalog
    Context --> Settings
    
    Pipeline --> Node
    Runner --> Pipeline
    Runner --> Catalog
    
    Catalog --> Dataset
    Catalog --> Resolver
    
    ConfigLoader --> Settings
    Hooks --> Session
    Hooks --> Runner
```

Sources: [kedro/__init__.py:1-4](), README.md, system architecture diagrams

## Typical User Workflow

The following diagram illustrates the standard Kedro workflow from project creation to pipeline execution:

**Kedro Project Lifecycle**

```mermaid
graph LR
    subgraph "Project Setup"
        A["kedro new<br/>Project Creation"]
        B["Project Template<br/>Cookiecutter Structure"]
    end
    
    subgraph "Development Phase"
        C["Define Nodes<br/>Python Functions"]
        D["Configure DataCatalog<br/>catalog.yml"]
        E["Create Pipeline<br/>Pipeline Assembly"]
        F["Set Parameters<br/>parameters.yml"]
    end
    
    subgraph "Execution Phase"
        G["KedroSession.create<br/>Session Initialization"]
        H["KedroContext<br/>Load Configuration"]
        I["Pipeline.run<br/>Execute with Runner"]
        J["DataCatalog<br/>Data I/O Operations"]
    end
    
    subgraph "Management"
        K["kedro run<br/>CLI Execution"]
        L["kedro catalog<br/>Data Management"]
        M["kedro pipeline<br/>Pipeline Management"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    F --> G
    G --> H
    H --> I
    I --> J
    
    K --> G
    L --> H  
    M --> E
```

Sources: [README.md:62-68](), CLI commands documentation, project template structure

## Key Framework Features

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Project Template** | `cookiecutter` integration | Standardized project structure with best practices |
| **Data Catalog** | `DataCatalog`, `AbstractDataset` | Lightweight data connectors for various formats and storage systems |
| **Pipeline Abstraction** | `Pipeline`, `Node` | Automatic dependency resolution and visualization support |
| **Configuration Management** | `OmegaConfigLoader` | Environment-specific configuration with parameter interpolation |
| **Execution Strategies** | `SequentialRunner`, `ParallelRunner`, `ThreadRunner` | Multiple pipeline execution approaches |
| **CLI Interface** | `KedroCLI` | Command-line tools for project management and execution |
| **Extension System** | Hook Manager, Plugin System | Customization points for extending framework behavior |

Sources: [README.md:52-61](), system component documentation

## Core Code Entities and Relationships

The following diagram shows the primary code classes and their relationships:

**Primary Framework Classes**

```mermaid
graph TB
    subgraph "Session Management"
        KedroSession["KedroSession"]
        KedroContext["KedroContext"]
    end
    
    subgraph "Data Layer"
        DataCatalog["DataCatalog"]
        AbstractDataset["AbstractDataset"]
        MemoryDataset["MemoryDataset"]
        CachedDataset["CachedDataset"]
    end
    
    subgraph "Pipeline Layer"
        Pipeline["Pipeline"]
        Node["Node"]
        ModularPipeline["ModularPipeline"]
    end
    
    subgraph "Execution Layer"
        AbstractRunner["AbstractRunner"]
        SequentialRunner["SequentialRunner"]
        ParallelRunner["ParallelRunner"]
        ThreadRunner["ThreadRunner"]
    end
    
    subgraph "Configuration"
        OmegaConfigLoader["OmegaConfigLoader"]
        CatalogConfigResolver["CatalogConfigResolver"]
    end
    
    subgraph "CLI"
        KedroCLI["KedroCLI"]
        KedroClickGroup["KedroClickGroup"]
    end
    
    KedroSession --> KedroContext
    KedroContext --> DataCatalog
    KedroContext --> OmegaConfigLoader
    
    DataCatalog --> AbstractDataset
    AbstractDataset --> MemoryDataset
    AbstractDataset --> CachedDataset
    DataCatalog --> CatalogConfigResolver
    
    Pipeline --> Node
    Pipeline --> ModularPipeline
    
    AbstractRunner --> SequentialRunner
    AbstractRunner --> ParallelRunner  
    AbstractRunner --> ThreadRunner
    AbstractRunner --> Pipeline
    AbstractRunner --> DataCatalog
    
    KedroCLI --> KedroClickGroup
    KedroCLI --> KedroSession
```

Sources: Core framework class definitions, inheritance hierarchies

## Installation and Version Support

Kedro is distributed via PyPI and conda-forge, with current version `1.0.0` [kedro/__init__.py:16](). The framework supports Python versions 3.9 through 3.13 [README.md:9](), following CPython maintenance policies.

Installation options:
- PyPI: `uv pip install kedro`
- Conda: `conda install -c conda-forge kedro`
- Development: `uv pip install git+https://github.com/kedro-org/kedro@main`

Sources: [README.md:30-50](), [kedro/__init__.py:16]()

## Framework Governance and Community

Kedro is an open-source project hosted by the LF AI & Data Foundation [README.md:28](). The project is governed by a Technical Steering Committee (TSC) and maintains active community engagement through Slack channels and GitHub discussions [CONTRIBUTING.md:17-22]().

The framework enforces compatibility warnings for unsupported Python versions through custom warning classes `KedroDeprecationWarning` and `KedroPythonVersionWarning` [kedro/__init__.py:19-38]().

Sources: [README.md:28](), [CONTRIBUTING.md:17-22](), [kedro/__init__.py:19-38]()

---

