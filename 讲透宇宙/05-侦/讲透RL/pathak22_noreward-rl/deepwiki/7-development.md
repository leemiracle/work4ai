<!-- source: DeepWiki mcp.deepwiki.com · repo pathak22/noreward-rl · page 7 Development · fetched 2026-12-07 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [src/.gitignore](src/.gitignore)
- [src/utils.py](src/utils.py)

</details>



This page provides essential information for developers working with the curiosity-driven reinforcement learning system. It covers project organization, development workflows, and the tools needed to contribute to or extend the codebase. For detailed project structure information, see [Project Structure](#7.1). For utility functions and helper modules, see [Utilities](#7.2). For licensing details, see [License](#7.3).

## Development Environment Overview

The system is designed as a research-oriented codebase with clear separation between source code, model artifacts, and temporary files. The development environment supports both local development and containerized deployment through Docker and OpenAI Universe.

### Project Organization

```mermaid
graph TD
    ROOT["noreward-rl/"]
    
    ROOT --> SRC["src/"]
    ROOT --> MODELS["models/"]
    ROOT --> SCRIPTS["Scripts"]
    ROOT --> CONFIG["Configuration"]
    
    SRC --> CORE["Core RL Components"]
    SRC --> ENV["Environment Handling"]
    SRC --> UTILS["utils.py"]
    
    MODELS --> DOOM_MODELS["doom/"]
    MODELS --> MARIO_MODELS["mario/"]
    MODELS --> OUTPUT["output/"]
    MODELS --> ARCHIVES["*.tar.gz"]
    
    SCRIPTS --> TRAIN["train.py"]
    SCRIPTS --> DEMO["demo.py"]
    SCRIPTS --> INFERENCE["inference.py"]
    SCRIPTS --> DOWNLOAD["download_models.sh"]
    
    CONFIG --> GITIGNORE[".gitignore"]
    CONFIG --> LICENSE["LICENSE"]
    CONFIG --> README["README.md"]
    
    CORE --> A3C["A3C Implementation"]
    CORE --> ICM["ICM Module"]
    CORE --> MODELS_CODE["Neural Networks"]
    
    ENV --> WRAPPERS["Environment Wrappers"]
    ENV --> DOOM_ENV["ViZDoom Integration"]
    ENV --> MARIO_ENV["Mario Environment"]
```

Sources: [.gitignore:1-11](), [src/.gitignore:1-95](), [src/utils.py:1-18]()

### Version Control Strategy

The project uses a comprehensive `.gitignore` strategy to exclude generated files, model artifacts, and environment-specific configurations from version control.

```mermaid
graph LR
    subgraph "Tracked Files"
        SOURCE["Source Code<br/>*.py files"]
        CONFIG["Configuration<br/>constants.py"]
        SCRIPTS["Scripts<br/>train.py, demo.py"]
        DOCS["Documentation<br/>README.md"]
        LICENSE_FILE["LICENSE"]
    end
    
    subgraph "Excluded Files"
        PYCACHE["__pycache__/<br/>*.pyc"]
        MODELS_DIR["models/doom/<br/>models/mario/"]
        TEMP["tmp/<br/>*.npy"]
        VIZDOOM_INI["vizdoom.ini"]
        ARCHIVES["*.tar.gz"]
        VENV["venv/<br/>unsuprl/"]
    end
    
    subgraph "Generated at Runtime"
        OUTPUT["models/output/"]
        LOGS["*.log files"]
        CHECKPOINTS["TensorFlow checkpoints"]
    end
    
    SOURCE --> GIT["Git Repository"]
    CONFIG --> GIT
    SCRIPTS --> GIT
    DOCS --> GIT
    LICENSE_FILE --> GIT
    
    PYCACHE -.-> GITIGNORE[".gitignore Rules"]
    MODELS_DIR -.-> GITIGNORE
    TEMP -.-> GITIGNORE
    VIZDOOM_INI -.-> GITIGNORE
    ARCHIVES -.-> GITIGNORE
    VENV -.-> GITIGNORE
    
    OUTPUT -.-> RUNTIME["Runtime Generation"]
    LOGS -.-> RUNTIME
    CHECKPOINTS -.-> RUNTIME
```

Sources: [.gitignore:1-11](), [src/.gitignore:1-95]()

## File Management Strategy

The project implements a two-tier `.gitignore` system with different rules for the root directory and the `src/` directory:

| Location | Purpose | Key Exclusions |
|----------|---------|----------------|
| Root `.gitignore` | Project-level artifacts | `models/doom`, `models/mario`, `models/output`, `*.tar.gz`, `tmp/` |
| `src/.gitignore` | Development artifacts | `__pycache__/`, `*.pyc`, `venv/`, `vizdoom.ini`, build artifacts |

The `models/` directory structure is designed to hold pre-trained models and training outputs:
- Pre-trained models are downloaded using `download_models.sh` but excluded from version control
- Training outputs are generated in `models/output/` during execution
- Archive files (`*.tar.gz`) containing model distributions are excluded

## Development Utilities

The system includes utility functions for common development tasks. The primary utility module is `src/utils.py`, which provides:

### Directory Management

The `mkdir_p` function [src/utils.py:7-17]() provides recursive directory creation with error handling:

```python
def mkdir_p(path):
    """
    It creates directory recursively if it does not already exist
    """
```

This utility handles the `errno.EEXIST` case gracefully, making it safe to call multiple times on the same path without errors.

Sources: [src/utils.py:1-18]()

## Development Workflow

The typical development workflow involves:

1. **Environment Setup**: Install dependencies and set up virtual environment (excluded via `unsuprl/` in `.gitignore`)
2. **Model Management**: Download pre-trained models (stored in excluded `models/` directories)
3. **Development**: Work with source code in `src/` directory
4. **Testing**: Run training and inference scripts
5. **Artifact Management**: Generated outputs go to `models/output/` (excluded from version control)

The `.gitignore` configuration ensures that:
- Source code and configuration files are tracked
- Generated artifacts, model files, and temporary data are excluded
- Virtual environments and build artifacts don't clutter the repository
- ViZDoom configuration files (`vizdoom.ini`) are excluded as they're environment-specific

Sources: [.gitignore:1-11](), [src/.gitignore:91-95]()

---

