<!-- source: DeepWiki mcp.deepwiki.com · repo keon/deep-q-learning · page 6 Development Setup · fetched 2026-12-07 -->

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a high-level overview of the development environment setup for the deep-q-learning framework. It covers the project structure, development workflow, and essential configuration files needed to work with the codebase.

For detailed information about specific Python dependencies and their roles, see [Dependencies and Requirements](#6.1). For comprehensive development environment configuration including IDE setup and toolchain details, see [Development Environment Configuration](#6.2).

## Project Structure Overview

The development environment is organized around the core algorithm implementations and supporting infrastructure files. The following diagram shows the key files and directories that define the development setup:

### Development File Organization

```mermaid
graph TD
    subgraph "Project Root"
        REQ["requirements.txt<br/>Python Dependencies"]
        GIT[".gitignore<br/>Version Control Rules"]
        LIC["LICENSE<br/>MIT License"]
    end
    
    subgraph "Core Implementation Files"
        DQN["dqn.py<br/>Basic DQN Algorithm"]
        DDQN["ddqn.py<br/>Double DQN Algorithm"] 
        BATCH["dqn_batch.py<br/>Batch DQN Variant"]
    end
    
    subgraph "Model Persistence"
        DQN_MODEL["cartpole-dqn.h5<br/>Trained DQN Model"]
        DDQN_MODEL["cartpole-ddqn.h5<br/>Trained DDQN Model"]
    end
    
    subgraph "Ignored Development Files"
        PYCACHE["__pycache__/<br/>Python Bytecode"]
        VENV["venv/<br/>Virtual Environment"]
        VSCODE[".vscode/<br/>IDE Configuration"]
    end
    
    REQ --> DQN
    REQ --> DDQN  
    REQ --> BATCH
    
    GIT -.-> PYCACHE
    GIT -.-> VENV
    GIT -.-> VSCODE
    
    DQN --> DQN_MODEL
    DDQN --> DDQN_MODEL
```

**Sources:** [.gitignore:1-91](), [requirements.txt:1-5](), [LICENSE:1-22]()

## Development Workflow Integration

The development setup supports a machine learning workflow that includes dependency management, code development, model training, and version control. The following diagram illustrates how the setup files integrate with the development process:

### Development Process Flow

```mermaid
flowchart LR
    subgraph "Environment Setup"
        SETUP_VENV["Create Virtual Environment<br/>python -m venv venv/"]
        INSTALL_DEPS["Install Dependencies<br/>pip install -r requirements.txt"]
    end
    
    subgraph "Core Dependencies"
        NUMPY["numpy<br/>Numerical Computing"]
        KERAS["keras<br/>Neural Network API"]
        GYM["gym<br/>OpenAI Environment"]
        TENSORFLOW["tensorflow<br/>ML Framework"]
    end
    
    subgraph "Development Files"
        ALGO_DEV["Algorithm Development<br/>dqn.py, ddqn.py, dqn_batch.py"]
        MODEL_SAVE["Model Persistence<br/>*.h5 files"]
    end
    
    subgraph "Version Control"
        GIT_IGNORE[".gitignore<br/>Excludes venv/, __pycache__/, .vscode/"]
        LICENSE_FILE["LICENSE<br/>MIT License Terms"]
    end
    
    SETUP_VENV --> INSTALL_DEPS
    INSTALL_DEPS --> NUMPY
    INSTALL_DEPS --> KERAS
    INSTALL_DEPS --> GYM
    INSTALL_DEPS --> TENSORFLOW
    
    NUMPY --> ALGO_DEV
    KERAS --> ALGO_DEV
    GYM --> ALGO_DEV
    TENSORFLOW --> ALGO_DEV
    
    ALGO_DEV --> MODEL_SAVE
    
    GIT_IGNORE -.-> SETUP_VENV
    LICENSE_FILE -.-> ALGO_DEV
```

**Sources:** [requirements.txt:1-4](), [.gitignore:11,82-83,91]()

## Essential Configuration Files

The development setup relies on three key configuration files that define the environment:

| File | Purpose | Key Contents |
|------|---------|--------------|
| `requirements.txt` | Python package dependencies | `numpy`, `keras`, `gym`, `tensorflow` |
| `.gitignore` | Version control exclusions | Virtual environments, bytecode, IDE files |
| `LICENSE` | Legal framework | MIT License for open source distribution |

### Python Dependencies

The [requirements.txt:1-4]() file specifies the minimal set of dependencies needed for the reinforcement learning framework:

- **numpy**: Numerical computing foundation
- **keras**: High-level neural network API
- **gym**: OpenAI Gym environment interface  
- **tensorflow**: Machine learning framework backend

### Development File Exclusions

The [.gitignore:1-91]() file excludes several categories of development artifacts:

- **Python artifacts**: `__pycache__/`, `*.pyc`, `*.pyo` files [.gitignore:2-4]()
- **Virtual environments**: `env/`, `venv/`, `ENV/` directories [.gitignore:11,82-83]()
- **IDE configurations**: `.vscode/`, `.spyderproject`, `.ropeproject` [.gitignore:86,88,91]()
- **Distribution files**: `build/`, `dist/`, `*.egg-info/` [.gitignore:12,15,23]()

## Setup Process Overview

The development environment setup follows a standard Python ML project pattern:

1. **Environment Isolation**: Create virtual environment to isolate dependencies
2. **Dependency Installation**: Install required packages from `requirements.txt`
3. **Development Tools**: Configure IDE and development toolchain
4. **Algorithm Development**: Implement and test DQN variants
5. **Model Training**: Train agents and save model checkpoints

For detailed step-by-step instructions on dependency installation and version management, see [Dependencies and Requirements](#6.1). For comprehensive environment configuration including recommended IDE settings and development tools, see [Development Environment Configuration](#6.2).

**Sources:** [.gitignore:1-91](), [requirements.txt:1-5](), [LICENSE:1-22]()

---

