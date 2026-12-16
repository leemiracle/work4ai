<!-- source: DeepWiki mcp.deepwiki.com · repo kscalelabs/ksim-gym · page 5 Development Environment · fetched 2026-12-07 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [train.py](train.py)

</details>



This document provides a guide to setting up and working with the development environment for K-Sim Gym. It covers dependency installation, development tools, code quality checks, and common development workflows. For information about using the training system itself, see [Training System](#2), and for details about model conversion and deployment, see [Model Conversion and Deployment](#3).

## Environment Setup

K-Sim Gym requires several dependencies for training, inference, and development. The project uses a standard Python environment with additional libraries for reinforcement learning, simulation, and model deployment.

### Required Dependencies

The project's dependencies are specified in `requirements.txt` and can be categorized as follows:

| Category | Dependencies |
| -------- | ------------ |
| Training | ksim, xax, mujoco-scenes |
| Inference | kinfer[jax] |
| Development | jupyter, ipykernel, pre-commit |

Sources: [requirements.txt:1-14]()

### Installation

The installation process is simplified through Make commands:

```bash
# Install runtime dependencies
make install

# Install development dependencies
make install-dev
```

These commands will install all the necessary packages to run and develop the codebase.

Sources: [Makefile:5-11]()

## Development Tools and Configuration

K-Sim Gym uses several tools to ensure code quality and maintainability.

### Code Quality Tools

```mermaid
flowchart LR
    subgraph "Code Quality Tools"
        Ruff["Ruff"] --> Formatting["Code Formatting"]
        Ruff --> Linting["Linting"]
        MyPy["MyPy"] --> TypeChecking["Type Checking"]
        PreCommit["Pre-commit Hooks"] --> AutomaticChecks["Automatic Code Checks"]
    end

    subgraph "File Types"
        PyFiles["Python Files (.py)"]
        ConfigFiles["Configuration Files (.toml)"]
        NotebookFiles["Jupyter Notebooks (.ipynb)"]
    end
    
    Formatting --> PyFiles
    Linting --> PyFiles
    TypeChecking --> PyFiles
    AutomaticChecks --> PyFiles
    AutomaticChecks --> ConfigFiles
    AutomaticChecks --> NotebookFiles
```

Sources: [Makefile:13-22](), [pyproject.toml:10-83]()

### Tool Configuration

The project uses `pyproject.toml` to configure code quality tools:

1. **MyPy** - Strict type checking with the following settings:
   - Disallow untyped definitions
   - Strict equality checking
   - Show error context and codes

2. **Ruff** - All-in-one linting and formatting tool:
   - Line length: 120 characters
   - Python target version: 3.10
   - Selected rule sets: ANN, D, E, F, G, I, N, PGH, PLC, PLE, PLR, PLW, W
   - Format with double quotes and Google-style docstrings

3. **Pytest** - Testing framework:
   - Configured to show test summary
   - Has markers for slow tests

Sources: [pyproject.toml:1-82]()

## Development Workflow

The development workflow for K-Sim Gym involves several common tasks that are streamlined using Make commands.

```mermaid
flowchart TD
    Start["Start Development"] --> Install["Install Dependencies
    make install
    make install-dev"]
    
    Install --> Development["Development Cycle"]
    
    subgraph "Development Cycle"
        direction LR
        Edit["Edit Code"] --> Format["Format Code
        make format"]
        Format --> Check["Static Checks
        make static-checks"]
        Check --> Test["Run Tests
        pytest"]
        Test --> Edit
    end
    
    Development --> Notebook["Use Jupyter Notebook
    make notebook"]
```

Sources: [Makefile:5-26]()

### Common Development Tasks

| Task | Command | Description |
| ---- | ------- | ----------- |
| Install dependencies | `make install` | Installs runtime dependencies |
| Install dev tools | `make install-dev` | Installs development dependencies |
| Format code | `make format` | Formats Python files using ruff |
| Run static checks | `make static-checks` | Runs ruff and mypy on Python files |
| Run Jupyter notebook | `make notebook` | Starts a Jupyter notebook server |

Sources: [Makefile:5-26]()

## Component Integration

The following diagram shows how the development environment components integrate with the K-Sim Gym system components:

```mermaid
flowchart TD
    subgraph "Development Environment"
        Make["Makefile Commands"] --> InstallCommand["make install
        make install-dev"]
        Make --> FormatCommand["make format"]
        Make --> CheckCommand["make static-checks"]
        Make --> NotebookCommand["make notebook"]
        
        DevTools["Development Tools"] --> Ruff["ruff"]
        DevTools --> MyPy["mypy"]
        DevTools --> Pytest["pytest"]
        DevTools --> Jupyter["jupyter"]
        
        Config["Tool Configuration"] --> PyProject["pyproject.toml"]
        Config --> Requirements["requirements.txt"]
    end
    
    subgraph "K-Sim Gym Components"
        Training["Training System
        (HumanoidWalkingTask)"] 
        Conversion["Conversion System"]
        Deployment["Deployment System"]
    end
    
    InstallCommand --> Training
    InstallCommand --> Conversion
    InstallCommand --> Deployment
    
    FormatCommand -.-> Training
    CheckCommand -.-> Training
    NotebookCommand -.-> Training
```

Sources: [Makefile:1-26](), [requirements.txt:1-14](), [train.py:1-680]()

## Code Structure and Tooling Relationships

The following diagram illustrates how the tools in the development environment interact with different parts of the codebase:

```mermaid
flowchart LR
    subgraph "Tools & Commands"
        MakeInstall["make install"]
        MakeFormat["make format"]
        MakeCheck["make static-checks"]
        MakeNotebook["make notebook"]
    end
    
    subgraph "Development Tools"
        Ruff["ruff"]
        MyPy["mypy"]
        Jupyter["jupyter"]
    end
    
    subgraph "Code Files"
        TrainPy["train.py"]
        OtherPy["Other .py files"]
        IPython["Notebooks (.ipynb)"]
    end
    
    MakeInstall --> Dependencies["Install Dependencies"]
    Dependencies --> TrainPy
    Dependencies --> OtherPy
    Dependencies --> IPython
    
    MakeFormat --> Ruff
    Ruff --> |"format"| TrainPy
    Ruff --> |"format"| OtherPy
    
    MakeCheck --> Ruff
    MakeCheck --> MyPy
    Ruff --> |"check"| TrainPy
    Ruff --> |"check"| OtherPy
    MyPy --> TrainPy
    MyPy --> OtherPy
    
    MakeNotebook --> Jupyter
    Jupyter --> IPython
```

Sources: [Makefile:1-26](), [pyproject.toml:1-82]()

## Common Development Scenarios

### Setting Up a New Development Environment

To set up a new development environment:

1. Clone the repository
2. Install dependencies with `make install`
3. Install development tools with `make install-dev`
4. Install pre-commit hooks (recommended for automatic checks)

### Making Code Changes

When making code changes:

1. Format your code with `make format`
2. Run static checks with `make static-checks`
3. Fix any issues identified by the tools
4. Run tests to ensure functionality works correctly

### Using Jupyter Notebooks

For interactive development and experimentation:

1. Run `make notebook` to start a Jupyter server
2. Open the notebook interface in your browser
3. Navigate to the notebook you want to work with

See [Using Jupyter Notebooks](#5.2) for more details on working with notebooks.

### Type Safety

K-Sim Gym uses type annotations extensively. The MyPy configuration in `pyproject.toml` is set to enforce strict type checking, which helps catch type-related errors early.

Sources: [pyproject.toml:10-42]()

### Formatting and Style Guidelines

The code follows a consistent style enforced by Ruff:
- 120 character line length
- Double quotes for strings
- Google-style docstrings
- Organized imports

Sources: [pyproject.toml:43-83]()

## Continuous Integration

The pre-commit hooks configuration helps ensure that code meets quality standards before being committed. These hooks automatically run the formatting and linting tools on changed files.

For more details on development tools and configuration, see [Development Tools and Configuration](#5.1).

Sources: [requirements.txt:12-14]()

---

