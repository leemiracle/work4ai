<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/sense2vec · page 5 Development and Setup · fetched 2026-11-19 -->

# Development and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document covers the development environment setup, package configuration, and project structure for the sense2vec codebase. It provides essential information for developers contributing to the project, including dependency management, build configuration, and development tooling setup.

For detailed installation instructions for end users, see [Installation and Dependencies](#5.1). For information about the test suite and running tests, see [Testing Framework](#5.2). For understanding the codebase organization, see [Project Structure](#5.3).

## Development Environment Overview

The sense2vec project uses a standard Python package structure with `setuptools` for build management and distribution. The development environment is configured to support Python 3.6+ with comprehensive linting and type checking tools.

### Development Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["setup.py"]
    B --> C["Install Dependencies"]
    C --> D["Development Tasks"]
    
    subgraph "Package Configuration"
        E["setup.cfg"]
        F["requirements.txt"]
        G["setup.py"]
    end
    
    subgraph "Development Tools"
        H["flake8"]
        I["mypy"]
        J["pytest"]
    end
    
    subgraph "Entry Points"
        K["spacy_factories"]
        L["prodigy_recipes"]
    end
    
    B --> E
    E --> F
    E --> H
    E --> I
    E --> K
    E --> L
    
    D --> H
    D --> I
    D --> J
```

**Sources:** [setup.cfg:1-67](), [setup.py:1-7](), [requirements.txt:1-11]()

## Package Configuration

The project configuration is centralized in `setup.cfg`, which defines package metadata, dependencies, and development tool settings. The package follows modern Python packaging standards with declarative configuration.

### Core Package Metadata

| Configuration | Value | Location |
|---------------|-------|----------|
| Package Name | `sense2vec` | [setup.py:6]() |
| Version | `2.0.2` | [setup.cfg:2]() |
| Python Support | `>=3.6` | [setup.cfg:31]() |
| License | MIT | [setup.cfg:7](), [LICENSE:1-21]() |
| Status | Production/Stable | [setup.cfg:11]() |

### Package Structure Configuration

```mermaid
graph TD
    subgraph "Package Configuration"
        A["setup.cfg"] --> B["metadata"]
        A --> C["options"]
        A --> D["options.entry_points"]
        A --> E["development_tools"]
    end
    
    subgraph "Metadata Section"
        B --> F["version = 2.0.2"]
        B --> G["description"]
        B --> H["author = Explosion"]
        B --> I["license = MIT"]
    end
    
    subgraph "Options Section"
        C --> J["python_requires = >=3.6"]
        C --> K["install_requires"]
        C --> L["include_package_data = true"]
    end
    
    subgraph "Entry Points"
        D --> M["spacy_factories"]
        D --> N["prodigy_recipes"]
    end
    
    subgraph "Development Tools"
        E --> O["flake8"]
        E --> P["mypy"]
        E --> Q["bdist_wheel"]
    end
```

**Sources:** [setup.cfg:1-27](), [setup.cfg:28-39](), [setup.cfg:40-48]()

## Development Dependencies

The project has carefully managed dependencies to ensure compatibility across different Python versions and maintain integration with the spaCy ecosystem.

### Core Runtime Dependencies

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `spacy` | `>=3.0.0,<4.0.0` | Core NLP pipeline integration |
| `wasabi` | `>=0.8.1,<1.2.0` | Pretty printing and logging |
| `srsly` | `>=2.4.0,<3.0.0` | Serialization utilities |
| `catalogue` | `>=2.0.1,<2.1.0` | Function registry system |
| `numpy` | `>=1.15.0` | Numerical operations |
| `importlib_metadata` | `>=0.20` | Python <3.8 compatibility |

### Dependency Management Strategy

```mermaid
graph LR
    subgraph "Core Dependencies"
        A["spacy>=3.0.0,<4.0.0"]
        B["numpy>=1.15.0"]
        C["wasabi>=0.8.1,<1.2.0"]
    end
    
    subgraph "Utility Dependencies"
        D["srsly>=2.4.0,<3.0.0"]
        E["catalogue>=2.0.1,<2.1.0"]
    end
    
    subgraph "Version Compatibility"
        F["importlib_metadata>=0.20"]
        G["python_version < '3.8'"]
    end
    
    subgraph "Version Constraints Strategy"
        H["Major Version Pinning"]
        I["Minor Version Flexibility"]
        J["Backward Compatibility"]
    end
    
    A --> H
    C --> H
    D --> H
    E --> H
    
    B --> I
    F --> J
    G --> J
```

**Sources:** [setup.cfg:32-38](), [requirements.txt:1-8]()

## Entry Points and Integration Setup

The package defines entry points for seamless integration with spaCy and Prodigy frameworks. These entry points enable automatic discovery and registration of sense2vec components.

### spaCy Factory Registration

The `spacy_factories` entry point registers the sense2vec component with spaCy's factory system:

`sense2vec = sense2vec:component.make_sense2vec` [setup.cfg:41-42]()

This allows users to add sense2vec to spaCy pipelines using `nlp.add_pipe('sense2vec')`.

### Prodigy Recipe Registration

Five Prodigy recipes are registered for annotation workflows:

| Recipe Name | Module Path | Purpose |
|-------------|-------------|---------|
| `sense2vec.teach` | `sense2vec:prodigy_recipes.teach` | Interactive annotation |
| `sens2vec.to-patterns` | `sense2vec:prodigy_recipes.to_patterns` | Pattern generation |
| `sense2vec.eval` | `sense2vec:prodigy_recipes.evaluate` | Model evaluation |
| `sense2vec.eval-most-similar` | `sense2vec:prodigy_recipes.eval_most_similar` | Similarity evaluation |
| `sense2vec.eval-ab` | `sense2vec:prodigy_recipes.eval_ab` | A/B testing |

**Sources:** [setup.cfg:43-48]()

## Development Tools Configuration

The project includes configuration for code quality, testing, and type checking tools to maintain consistent standards.

### Code Linting and Type Checking

The `flake8` and `mypy` configurations balance code quality with practical development needs:

| Tool | Setting | Value | Purpose |
|------|---------|-------|---------|
| `flake8` | `max-line-length` | `80` | Enforce line length limit [setup.cfg:58]() |
| `flake8` | `ignore` | `E203, E266, E501, E731, W503` | Skip specific style rules [setup.cfg:57]() |
| `mypy` | `ignore_missing_imports` | `True` | Allows development with libraries lacking type stubs [setup.cfg:66]() |

### Build and Distribution

| Tool | Configuration | Purpose |
|------|---------------|---------|
| `bdist_wheel` | `universal = true` | Create universal wheels [setup.cfg:51]() |
| `sdist` | `formats = gztar` | Source distribution format [setup.cfg:54]() |
| `MANIFEST.in` | `include LICENSE` | Ensure license is included in distribution [MANIFEST.in:1]() |

### Ignored Files
The `.gitignore` file ensures that build artifacts (`build/`, `dist/`, `*.egg-info/`), compiled files (`*.so`, `__pycache__/`), and development environment files (`.env/`, `.vscode/`) are not tracked by version control.

**Sources:** [setup.cfg:50-67](), [.gitignore:1-76](), [MANIFEST.in:1-4]()

---

