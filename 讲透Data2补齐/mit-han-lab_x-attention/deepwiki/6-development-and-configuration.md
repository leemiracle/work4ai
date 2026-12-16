<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/x-attention · page 6 Development and Configuration · fetched 2026-11-22 -->

# Development and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [eval/HunyuanVideo/.gitignore](eval/HunyuanVideo/.gitignore)

</details>



This document provides comprehensive guidance for developers working with the X-Attention codebase, covering development environment setup, project structure, configuration management, and workflow considerations. It serves as a reference for contributors who need to understand the codebase organization and development practices.

For installation instructions and getting started with the framework, see [Installation and Setup](#5). For detailed project structure overview, see [Project Structure](#6.1).

## Development Environment Setup

The X-Attention repository requires a carefully configured development environment to support both the core XAttention framework and the integrated HunyuanVideo system. The development setup accommodates multiple evaluation frameworks and supports both CPU and GPU acceleration.

### Development Dependencies

The development environment must support several key components as evidenced by the project structure:

```mermaid
graph TD
    subgraph "Development Environment"
        Python["Python Environment"]
        CUDA["CUDA/GPU Support"]
        Triton["Triton Kernels"]
        PyTorch["PyTorch Framework"]
    end
    
    subgraph "Core Components"
        XAttn["xattn Package"]
        HunyuanVideo["HunyuanVideo System"]
        Evaluation["Evaluation Frameworks"]
    end
    
    subgraph "Build Artifacts"
        BuildDir["build/"]
        DistDir["dist/"]
        EggInfo["*.egg-info/"]
        Pycache["__pycache__/"]
    end
    
    Python --> XAttn
    CUDA --> Triton
    PyTorch --> XAttn
    Triton --> XAttn
    
    XAttn --> HunyuanVideo
    XAttn --> Evaluation
    
    XAttn --> BuildDir
    XAttn --> DistDir
    XAttn --> EggInfo
    Python --> Pycache
```

**Development Environment Components**

Sources: [.gitignore:1-205]()

### Environment Isolation

The project uses standard Python environment isolation practices. Multiple environment types are supported:

| Environment Type | Directory Pattern | Purpose |
|------------------|-------------------|---------|
| Virtual Environment | `.venv/`, `venv/`, `env/` | Standard Python virtual environments |
| Conda Environment | `ENV/`, `env.bak/`, `venv.bak/` | Anaconda/Miniconda environments |
| Package Environments | `__pypackages__/` | PEP 582 local package environments |

The development workflow excludes these environment directories from version control to maintain clean repository state.

Sources: [.gitignore:157-165](), [.gitignore:322-339]()

## Project Structure and Organization

The codebase follows a structured organization that separates core functionality, evaluation components, and build artifacts. Understanding this structure is essential for effective development.

### Core Directory Structure

```mermaid
graph TD
    subgraph "Repository Root"
        Root["/"]
        GitIgnore[".gitignore"]
        
        subgraph "Core Systems"
            XAttnPkg["xattn/"]
            XAttnScripts["xattn/scripts/"]
            Models["models/"]
        end
        
        subgraph "Evaluation Systems"
            EvalDir["eval/"]
            RULER["eval/RULER/"]
            HunyuanEval["eval/HunyuanVideo/"]
            VLMEval["eval/VLMEvalKit/"]
        end
        
        subgraph "Development Artifacts"
            SlurmLog["slurm_log/"]
            SlurmScripts["slurm_scripts/"]
            Output["output/"]
            Config["config/"]
            TestCode["test_code/"]
        end
        
        subgraph "Build Artifacts"
            BuildArtifacts["build/, dist/, *.egg-info/"]
            Pycache["__pycache__/, *.pyc"]
            Logs["*.log, *.out"]
        end
    end
    
    Root --> GitIgnore
    Root --> XAttnPkg
    Root --> EvalDir
    Root --> SlurmLog
    Root --> BuildArtifacts
    
    XAttnPkg --> XAttnScripts
    EvalDir --> RULER
    EvalDir --> HunyuanEval
    EvalDir --> VLMEval
```

**Project Directory Organization**

Sources: [.gitignore:1-25](), [.gitignore:207-238]()

### Ignored Development Files

The project maintains clean version control by excluding various development and runtime artifacts:

| Category | File Patterns | Purpose |
|----------|---------------|---------|
| Python Artifacts | `__pycache__/`, `*.pyc`, `*.pyo` | Compiled Python bytecode |
| Build Artifacts | `build/`, `dist/`, `*.egg-info/` | Package build outputs |
| IDE Files | `.vscode/`, `.idea/`, `.ipynb_checkpoints/` | Editor-specific configurations |
| Log Files | `*.log`, `*.out`, `*.jsonl` | Runtime and execution logs |
| Model Files | `models/`, `ckpts/**/` | Large model checkpoints |
| Evaluation Outputs | `outputs/`, `results/` | Benchmark and test results |

Sources: [.gitignore:8-25](), [.gitignore:66-78](), [eval/HunyuanVideo/.gitignore:1-3]()

## Configuration Management

The X-Attention framework employs a multi-layered configuration system to support different execution contexts and evaluation scenarios.

### Configuration Flow

```mermaid
graph LR
    subgraph "Configuration Sources"
        EnvFiles[".env files"]
        ConfigDir["config/ directory"]
        SlurmConfigs["slurm_scripts/"]
    end
    
    subgraph "Runtime Configuration"
        XAttnConfig["XAttention Parameters"]
        HunyuanConfig["HunyuanVideo Settings"]
        EvalConfig["Evaluation Configurations"]
    end
    
    subgraph "Execution Contexts"
        LocalExec["Local Development"]
        SlurmExec["SLURM Cluster"]
        EvalExec["Evaluation Pipelines"]
    end
    
    EnvFiles --> XAttnConfig
    ConfigDir --> XAttnConfig
    ConfigDir --> HunyuanConfig
    SlurmConfigs --> EvalConfig
    
    XAttnConfig --> LocalExec
    XAttnConfig --> SlurmExec
    HunyuanConfig --> EvalExec
    EvalConfig --> SlurmExec
    EvalConfig --> EvalExec
```

**Configuration Management Flow**

Sources: [.gitignore:19-20](), [.gitignore:3](), [.gitignore:332-333]()

### Environment Configuration

The development environment supports multiple configuration approaches:

- **Environment Files**: `.env` files for local development settings
- **Configuration Directory**: `config/` directory for structured configuration files  
- **SLURM Integration**: `slurm_scripts/` directory for cluster execution configurations
- **Evaluation Configs**: Evaluation-specific configurations within `eval/` subdirectories

These configuration files are excluded from version control to prevent exposure of sensitive information and allow developer-specific customizations.

Sources: [.gitignore:19-20](), [.gitignore:157-165]()

## Development Workflow

The development workflow accommodates both local development and distributed evaluation across multiple computing environments.

### Build and Development Cycle

```mermaid
graph TD
    subgraph "Development Phase"
        CodeEdit["Code Editing"]
        LocalTest["Local Testing"]
        ConfigTest["Configuration Testing"]
    end
    
    subgraph "Build Phase"
        PythonBuild["Python Package Build"]
        ArtifactGen["Artifact Generation"]
        DependencyCheck["Dependency Validation"]
    end
    
    subgraph "Evaluation Phase"
        LocalEval["Local Evaluation"]
        SlurmEval["SLURM Evaluation"]
        ResultCollection["Result Collection"]
    end
    
    subgraph "Artifacts Management"
        BuildClean["Build Cleanup"]
        LogManagement["Log Management"]
        OutputHandling["Output Processing"]
    end
    
    CodeEdit --> LocalTest
    LocalTest --> ConfigTest
    ConfigTest --> PythonBuild
    
    PythonBuild --> ArtifactGen
    ArtifactGen --> DependencyCheck
    DependencyCheck --> LocalEval
    
    LocalEval --> SlurmEval
    SlurmEval --> ResultCollection
    ResultCollection --> BuildClean
    
    BuildClean --> LogManagement
    LogManagement --> OutputHandling
```

**Development Workflow Cycle**

Sources: [.gitignore:35-53](), [.gitignore:1-3]()

### Artifact Management

The development process generates several types of artifacts that require careful management:

1. **Build Artifacts**: Package builds, distributions, and installation files are automatically generated and excluded from version control
2. **Runtime Artifacts**: Cache files, compiled Python modules, and temporary files are created during execution
3. **Evaluation Artifacts**: Benchmark results, logs, and output files are generated during testing phases
4. **Development Artifacts**: IDE configurations, notebook checkpoints, and temporary scripts are maintained locally

Sources: [.gitignore:24-53](), [.gitignore:105-107]()

## Evaluation Integration

The development environment is designed to support comprehensive evaluation across multiple frameworks and computing environments.

### Evaluation Framework Integration

```mermaid
graph TD
    subgraph "Evaluation Frameworks"
        RULER_Eval["RULER Evaluation"]
        LongBench["LongBench Testing"]
        VLMEval["VLMEvalKit"]
        HunyuanEval["HunyuanVideo Evaluation"]
    end
    
    subgraph "Computing Resources"
        LocalCompute["Local Development"]
        SlurmCluster["SLURM Cluster"]
        GPUResources["GPU Computing"]
    end
    
    subgraph "Output Management"
        EvalOutputs["Evaluation Results"]
        LogFiles["Execution Logs"]
        Metrics["Performance Metrics"]
        Artifacts["Generated Artifacts"]
    end
    
    RULER_Eval --> LocalCompute
    RULER_Eval --> SlurmCluster
    LongBench --> SlurmCluster
    VLMEval --> GPUResources
    HunyuanEval --> GPUResources
    
    LocalCompute --> EvalOutputs
    SlurmCluster --> LogFiles
    GPUResources --> Metrics
    
    EvalOutputs --> Artifacts
    LogFiles --> Artifacts
    Metrics --> Artifacts
```

**Evaluation Framework Integration Architecture**

The development environment accommodates distributed evaluation through SLURM job scheduling and supports both CPU and GPU-based evaluations. Output management ensures proper isolation and cleanup of evaluation artifacts.

Sources: [.gitignore:1-7](), [.gitignore:365-403](), [eval/HunyuanVideo/.gitignore:2-3]()

### Development Best Practices

For effective development within this framework:

1. **Environment Isolation**: Always use virtual environments to prevent dependency conflicts
2. **Artifact Cleanup**: Regularly clean build artifacts and temporary files during development
3. **Configuration Management**: Keep sensitive configurations in excluded environment files
4. **Evaluation Staging**: Test locally before submitting to SLURM clusters
5. **Resource Management**: Monitor GPU memory usage during HunyuanVideo development

The `.gitignore` configuration ensures that temporary files, build artifacts, and sensitive configurations remain excluded from version control while supporting the complex multi-framework development workflow.

Sources: [.gitignore:157-205](), [.gitignore:27-82]()

---

