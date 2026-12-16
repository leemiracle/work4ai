<!-- source: DeepWiki mcp.deepwiki.com · repo rl-tools/raptor · page 7 Development Guide · fetched 2026-12-07 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [.vscode/settings.json](.vscode/settings.json)

</details>



## Purpose and Scope

This guide provides resources for developers who want to contribute to or extend the Raptor foundation policy repository. It covers the development workflow, repository structure, and key concepts needed to work effectively with the codebase.

This page provides an overview of development activities. For specific topics, see:
- For configuring your IDE and Python environment, see [Development Environment](#7.1)
- For detailed repository organization and file structure, see [Repository Structure](#7.2)
- For building training executables and working with rl-tools, see [Building from Source](#7.3)

For information about training the policy from scratch, see [Training Pipeline](#4). For deploying the policy, see [Usage Guide](#3).

## Development Workflow Overview

The Raptor repository supports several development paths depending on your goals. The following diagram illustrates the typical development lifecycle:

```mermaid
flowchart TD
    Clone["Clone Repository<br/>git clone"]
    InitSub["Initialize Submodules<br/>git submodule update --init --recursive"]
    
    subgraph "Development Paths"
        PythonDev["Python Development<br/>Policy Integration & Testing"]
        CppDev["C++ Development<br/>Embedded Deployment"]
        TrainingDev["Training Development<br/>Policy Improvement"]
    end
    
    subgraph "Python Path"
        SetupPyEnv["Setup Python Environment<br/>Install dependencies"]
        ModifyPyCode["Modify Python API<br/>Integration code"]
        TestPySim["Test with Custom Simulator<br/>or l2f"]
        PyCommit["Commit Changes"]
    end
    
    subgraph "C++ Path"
        ConfigCpp["Configure CMake<br/>rl-tools build"]
        ModifyCppCode["Modify C++ Adapters<br/>Embedded platforms"]
        BuildCpp["Build Firmware<br/>cmake --build"]
        TestHW["Test on Hardware"]
        CppCommit["Commit Changes"]
    end
    
    subgraph "Training Path"
        SetupTraining["Setup Training Environment<br/>Docker or native"]
        ModifyTraining["Modify Training Code<br/>Parameters or architecture"]
        RunTraining["Execute Training<br/>Pre-training or Post-training"]
        ValidatePolicy["Validate New Policy"]
        TrainingCommit["Commit Changes"]
    end
    
    Clone --> InitSub
    InitSub --> PythonDev
    InitSub --> CppDev
    InitSub --> TrainingDev
    
    PythonDev --> SetupPyEnv
    SetupPyEnv --> ModifyPyCode
    ModifyPyCode --> TestPySim
    TestPySim --> PyCommit
    
    CppDev --> ConfigCpp
    ConfigCpp --> ModifyCppCode
    ModifyCppCode --> BuildCpp
    BuildCpp --> TestHW
    TestHW --> CppCommit
    
    TrainingDev --> SetupTraining
    SetupTraining --> ModifyTraining
    ModifyTraining --> RunTraining
    RunTraining --> ValidatePolicy
    ValidatePolicy --> TrainingCommit
    
    PyCommit --> PR["Submit Pull Request"]
    CppCommit --> PR
    TrainingCommit --> PR
```

**Sources:** [.gitmodules:1-3]()

## Key Development Concepts

### Submodule Dependency Architecture

The Raptor repository depends critically on the `rl-tools` framework as a Git submodule. This design has important implications for development:

```mermaid
graph TB
    RaptorRepo["raptor Repository<br/>github.com/rl-tools/raptor"]
    
    subgraph "Submodule Boundary"
        RLToolsSub["rl-tools/ Submodule<br/>github.com/rl-tools/rl-tools<br/>Pinned to specific commit"]
    end
    
    subgraph "rl-tools Provides"
        NNOps["Neural Network Operations<br/>Forward pass, GRU cells"]
        TrainingTools["Training Infrastructure<br/>PPO, checkpointing"]
        EmbeddedAdapters["Embedded Platform Adapters<br/>PX4, Betaflight, Crazyflie"]
        BuildSystem["CMake Build System<br/>Cross-compilation support"]
    end
    
    subgraph "Raptor Provides"
        PolicyCheckpoint["Trained Policy Checkpoint<br/>Weights and architecture"]
        PythonAPI["Python API Wrapper<br/>Raptor class"]
        TrainingScripts["Training Scripts<br/>Pre-training and post-training"]
        IntegrationExamples["Integration Examples<br/>Custom simulators"]
    end
    
    RaptorRepo -->|"references via .gitmodules"| RLToolsSub
    RLToolsSub --> NNOps
    RLToolsSub --> TrainingTools
    RLToolsSub --> EmbeddedAdapters
    RLToolsSub --> BuildSystem
    
    PolicyCheckpoint -.->|"uses"| NNOps
    PythonAPI -.->|"wraps"| NNOps
    TrainingScripts -.->|"uses"| TrainingTools
    IntegrationExamples -.->|"demonstrates"| PythonAPI
```

**Sources:** [.gitmodules:1-3]()

### Development Environment Isolation

The repository uses standard Git ignore patterns to maintain a clean development environment:

| Ignored Pattern | Purpose | Typical Source |
|----------------|---------|----------------|
| `**/__pycache__` | Python bytecode cache | Python interpreter |
| `**/*.log` | Log files | Training runs, simulations |
| `/cache` | Build or runtime cache | CMake, training data |
| `/mav*` | MAVLink or mavros files | Flight controller testing |
| `/*.csv` | Data export files | Experiment results |
| `**/.DS_Store` | macOS metadata | macOS Finder |

**Sources:** [.gitignore:1-6]()

### Python Path Configuration

For VS Code users, the repository includes minimal configuration to ensure proper Python interpreter detection:

```mermaid
graph LR
    VSCodeSettings[".vscode/settings.json"]
    PythonInterp["Python Interpreter<br/>/usr/bin/python"]
    RaptorModule["Raptor Python Module<br/>foundation-policy package"]
    
    VSCodeSettings -->|"idf.pythonInstallPath"| PythonInterp
    PythonInterp -->|"imports"| RaptorModule
```

The configuration at [.vscode/settings.json:1-3]() sets `idf.pythonInstallPath` to `/usr/bin/python`, which is primarily relevant for ESP-IDF development but establishes the Python environment baseline.

**Sources:** [.vscode/settings.json:1-3]()

## Repository Organization for Development

The following table maps development activities to their corresponding locations in the repository:

| Development Activity | Primary Locations | Key Files/Directories |
|---------------------|-------------------|----------------------|
| **Policy Integration** | Root, `rl-tools/` submodule | Python API code, checkpoint files |
| **Training Code** | `rl-tools/` submodule | Training executables, PPO implementation |
| **Embedded Deployment** | `rl-tools/embedded_platforms/` | Platform-specific adapters, firmware integration |
| **Documentation** | Root `README.md`, `media/` | Documentation, demos, logos |
| **Training Data** | `data/` directory | Teacher checkpoints, training parameters |
| **VS Code Config** | `.vscode/` | IDE settings |

### Code Entity Mapping

This diagram bridges natural language concepts to actual code entities and file paths:

```mermaid
graph TB
    subgraph "Development Areas"
        SubmoduleManagement["Submodule Management"]
        PythonDevelopment["Python API Development"]
        TrainingDevelopment["Training Pipeline Development"]
        EmbeddedDevelopment["Embedded Platform Development"]
    end
    
    subgraph "File System Entities"
        GitModulesFile[".gitmodules<br/>Defines rl-tools submodule"]
        GitIgnoreFile[".gitignore<br/>Excludes cache and logs"]
        VSCodeDir[".vscode/<br/>IDE configuration"]
        RLToolsDir["rl-tools/<br/>Submodule root"]
        DataDir["data/<br/>Training checkpoints"]
        MediaDir["media/<br/>Logos and demos"]
    end
    
    subgraph "Git Commands"
        GitSubmoduleInit["git submodule update --init --recursive"]
        GitSubmoduleUpdate["git submodule update --remote"]
    end
    
    SubmoduleManagement -->|"configured by"| GitModulesFile
    SubmoduleManagement -->|"initialized via"| GitSubmoduleInit
    SubmoduleManagement -->|"updated via"| GitSubmoduleUpdate
    
    PythonDevelopment -->|"uses"| VSCodeDir
    PythonDevelopment -->|"ignores artifacts via"| GitIgnoreFile
    
    TrainingDevelopment -->|"reads checkpoints from"| DataDir
    TrainingDevelopment -->|"builds code from"| RLToolsDir
    
    EmbeddedDevelopment -->|"uses adapters in"| RLToolsDir
```

**Sources:** [.gitmodules:1-3](), [.gitignore:1-6](), [.vscode/settings.json:1-3]()

## Prerequisites and Setup

### Required Tools

Before beginning development, ensure you have:

1. **Git** with submodule support
2. **Python 3.x** for Python API development
3. **CMake 3.10+** for building training executables
4. **C++ compiler** supporting C++17 (for training or embedded development)
5. **VS Code** (recommended) or another IDE

### Initial Setup Sequence

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant Submodule as rl-tools Submodule
    participant FileSystem as Local Filesystem
    
    Dev->>Git: git clone https://github.com/rl-tools/raptor
    Git->>FileSystem: Creates repository structure
    Dev->>Git: git submodule update --init --recursive
    Git->>Submodule: Clones rl-tools at pinned commit
    Submodule->>FileSystem: Populates rl-tools/ directory
    
    Note over Dev,FileSystem: Repository now ready for development
    
    Dev->>FileSystem: Verify .gitmodules exists
    Dev->>FileSystem: Verify rl-tools/ is populated
    Dev->>FileSystem: Check .gitignore patterns
```

**Sources:** [.gitmodules:1-3]()

## Common Development Tasks

### Working with Submodules

The `rl-tools` submodule requires careful management. The configuration in [.gitmodules:1-3]() defines the submodule relationship:

```
[submodule "rl-tools"]
	path = rl-tools
	url = https://github.com/rl-tools/rl-tools.git
```

Key commands:

| Task | Command | Purpose |
|------|---------|---------|
| Initial checkout | `git submodule update --init --recursive` | Clone and populate submodule |
| Update to latest | `git submodule update --remote` | Fetch latest changes from upstream |
| Check status | `git submodule status` | View current commit and status |
| Enter submodule | `cd rl-tools` | Navigate into submodule for direct work |

### Understanding Ignored Artifacts

The `.gitignore` file at [.gitignore:1-6]() defines patterns for generated or transient files:

```
/**/__pycache__
/**/*.log
/cache
/mav*
/*.csv
/**/.DS_Store
```

During development, these patterns prevent clutter:
- `__pycache__` directories appear when running Python code
- `*.log` files are created during training or simulation
- `/cache` may be created by build systems
- `/mav*` captures MAVLink-related test files
- `*.csv` files are generated by experiments
- `.DS_Store` files are macOS-specific metadata

### VS Code Python Configuration

The minimal configuration at [.vscode/settings.json:1-3]() sets up the Python interpreter path:

```json
{
    "idf.pythonInstallPath": "/usr/bin/python"
}
```

This configuration primarily affects ESP-IDF development workflows but establishes the baseline Python environment for the IDE.

**Sources:** [.gitignore:1-6](), [.vscode/settings.json:1-3]()

## Development Workflow by Component

The following table summarizes typical workflows for different development activities:

| Component | Edit Locations | Test Method | Integration Point |
|-----------|----------------|-------------|-------------------|
| **Python API** | Policy wrapper code | Run with custom simulator | Import and instantiate Raptor class |
| **Training Pipeline** | `rl-tools/` training code | Execute training run | Generate new checkpoint |
| **Embedded Adapter** | `rl-tools/embedded_platforms/` | Build and flash firmware | Flight controller deployment |
| **Documentation** | `README.md`, wiki pages | Render markdown | Repository documentation |
| **Media Assets** | `media/` directory | View/generate files | Documentation and demos |

### Checkpoint and Data Management

The `data/` directory (not shown in provided files but referenced in system diagrams) contains:
- Training data archives with teacher checkpoints
- Policy checkpoint archives
- A `.gitignore` file to manage large binary files

These are typically downloaded separately and not modified during normal development.

**Sources:** [.gitignore:1-6]()

## Next Steps

For detailed instructions on specific development tasks:

- **Setting up your development environment**: See [Development Environment](#7.1)
- **Understanding the repository structure**: See [Repository Structure](#7.2)
- **Building training executables from source**: See [Building from Source](#7.3)

For contributing code or improvements, follow the standard GitHub workflow:
1. Fork the repository
2. Create a feature branch
3. Make your changes following the patterns established in the codebase
4. Test thoroughly (Python API, embedded deployment, or training as appropriate)
5. Submit a pull request with clear description of changes

**Sources:** [.gitmodules:1-3](), [.gitignore:1-6](), [.vscode/settings.json:1-3]()

---

