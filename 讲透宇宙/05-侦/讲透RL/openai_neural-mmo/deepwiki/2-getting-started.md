<!-- source: DeepWiki mcp.deepwiki.com · repo openai/neural-mmo · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Forge.py](Forge.py)
- [forge/__init__.py](forge/__init__.py)
- [forge/blade/__init__.py](forge/blade/__init__.py)

</details>



This page covers the basic steps to run your first Neural MMO simulation and understand the main entry points into the system. It provides an overview of the two primary APIs available and basic usage patterns.

For detailed information about running simulations with specific parameters, see [Running Simulations](#2.1). For comprehensive experiment configuration and management, see [Experiment Configuration](#2.2). For understanding the underlying simulation architecture, see [Core Architecture](#3).

## System Entry Points

Neural MMO provides a single main entry point through `Forge.py`, which orchestrates the entire simulation system. The entry point supports two distinct APIs for different use cases:

### Main Entry Point Architecture

```mermaid
graph TB
    CLI["Command Line Interface<br/>Forge.py parseArgs()"]
    
    subgraph "API Selection"
        NativeAPI["Native API<br/>smith.Native()"]
        VecEnvAPI["VecEnv API<br/>smith.VecEnv()"]
    end
    
    subgraph "Core Components"
        Trinity["Trinity Framework<br/>(Pantheon, God, Sword)"]
        ANN["ANN<br/>Artificial Neural Network"]
        Smith["smith Factory<br/>Environment Creation"]
    end
    
    subgraph "Configuration"
        ExpsModule["experiments module<br/>experiments.exps"]
        ConfigDict["Configuration Dictionary<br/>testchaos128"]
    end
    
    CLI --> NativeAPI
    CLI --> VecEnvAPI
    
    NativeAPI --> Trinity
    VecEnvAPI --> ANN
    
    Smith --> NativeAPI
    Smith --> VecEnvAPI
    
    ExpsModule --> ConfigDict
    ConfigDict --> NativeAPI
    ConfigDict --> VecEnvAPI
```

**Sources:** [Forge.py:1-74]()

## Quick Start Examples

The main entry point provides two concrete example implementations that demonstrate the different approaches to using Neural MMO:

### Command Line Usage

```bash
# Run with Native API (default)
python Forge.py --api native --nRealm 1

# Run with VecEnv API 
python Forge.py --api vecenv --nRealm 1

# Enable rendering
python Forge.py --render

# Multiple environments
python Forge.py --nRealm 4
```

### API Implementation Patterns

```mermaid
graph LR
    subgraph "NativeExample Class"
        NativeInit["__init__(config, args)<br/>Creates Trinity + smith.Native"]
        NativeRun["run()<br/>Continuous env.run() loop"]
    end
    
    subgraph "GymExample Class"
        GymInit["__init__(config, args)<br/>Creates VecEnv + ANN"]
        GymStep["step()<br/>Manual action processing"]
        GymRun["run()<br/>Continuous step() loop"]
    end
    
    subgraph "Core Execution"
        TrinityExec["Trinity Framework<br/>Automated AI decisions"]
        ManualExec["Manual Control<br/>Step-by-step execution"]
    end
    
    NativeInit --> NativeRun
    NativeRun --> TrinityExec
    
    GymInit --> GymStep
    GymStep --> GymRun
    GymRun --> ManualExec
```

**Sources:** [Forge.py:20-58]()

## API Overview

### Native API

The Native API uses the Trinity framework for automated AI-driven simulations:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `Trinity` | Hierarchical AI framework | [Forge.py:52]() |
| `Pantheon` | Cluster-level coordination | [Forge.py:6]() |
| `God` | Server-level management | [Forge.py:6]() |
| `Sword` | Agent-level decision making | [Forge.py:6]() |

**Characteristics:**
- Fully automated execution
- Built-in neural network integration
- Optimized for AI research workflows
- Minimal external control required

### VecEnv API

The VecEnv API provides a gym-like interface for external control:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `smith.VecEnv` | Environment wrapper | [Forge.py:25]() |
| `ANN` | Neural network component | [Forge.py:30-31]() |
| Manual stepping | External action control | [Forge.py:35-44]() |

**Characteristics:**
- Step-by-step execution control
- External decision making
- Compatible with standard RL frameworks
- Manual action specification required

### Configuration System

Both APIs use the same configuration system accessed through the `experiments` module:

```mermaid
graph TB
    ExperimentsModule["experiments module"]
    ExpsDict["experiments.exps dictionary"]
    TestChaos["testchaos128 configuration"]
    
    subgraph "Usage Pattern"
        ConfigLoad["config = experiments.exps['testchaos128']"]
        APIInit["Pass config to API constructor"]
    end
    
    ExperimentsModule --> ExpsDict
    ExpsDict --> TestChaos
    TestChaos --> ConfigLoad
    ConfigLoad --> APIInit
```

**Sources:** [Forge.py:5](), [Forge.py:62]()

## Command Line Arguments

The system accepts several command line parameters for customization:

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--nRealm` | int | 1 | Number of parallel environments |
| `--api` | str | 'native' | API selection (native/vecenv) |
| `--ray` | str | 'default' | Ray execution mode |
| `--render` | flag | False | Enable visualization |

**Sources:** [Forge.py:8-18]()

## Execution Flow

The main execution flow follows this pattern:

```mermaid
graph TD
    Start["python Forge.py"]
    ParseArgs["parseArgs()<br/>Process command line"]
    LoadConfig["Load experiments.exps['testchaos128']"]
    
    subgraph "API Branch"
        CheckAPI["Check args.api value"]
        CreateNative["NativeExample(config, args)"]
        CreateVecEnv["GymExample(config, args)"]
    end
    
    subgraph "Execution Mode"
        CheckRender["Check args.render"]
        RenderMode["example.env.render()"]
        NormalMode["example.run()"]
    end
    
    Start --> ParseArgs
    ParseArgs --> LoadConfig
    LoadConfig --> CheckAPI
    
    CheckAPI -->|"api == 'native'"| CreateNative
    CheckAPI -->|"api == 'vecenv'"| CreateVecEnv
    
    CreateNative --> CheckRender
    CreateVecEnv --> CheckRender
    
    CheckRender -->|"render == True"| RenderMode
    CheckRender -->|"render == False"| NormalMode
```

**Sources:** [Forge.py:59-74]()

## Next Steps

- For detailed simulation execution and parameter tuning, see [Running Simulations](#2.1)
- For experiment configuration and management, see [Experiment Configuration](#2.2) 
- For understanding the underlying simulation engine, see [Environment System](#3.1)
- For AI integration and research workflows, see [AI and Research Framework](#7)

---

