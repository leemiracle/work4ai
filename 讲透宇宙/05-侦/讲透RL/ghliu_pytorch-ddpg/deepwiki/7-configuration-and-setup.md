<!-- source: DeepWiki mcp.deepwiki.com · repo ghliu/pytorch-ddpg · page 7 Configuration and Setup · fetched 2026-12-07 -->

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.rst](README.rst)

</details>



This page covers the project configuration, dependencies, licensing, and development environment setup for the PyTorch DDPG implementation. It provides guidance for setting up the development environment, understanding project dependencies, and configuring the system for training and testing.

For information about running training and testing workflows, see [Getting Started](#2). For details about the output artifacts and model checkpoints generated during execution, see [Output and Results](#8).

## Project Licensing

The PyTorch DDPG implementation is distributed under the Apache License 2.0, providing broad permissions for use, modification, and distribution. The license permits commercial use, modification, distribution, and private use while requiring preservation of copyright and license notices.

**Key License Terms:**
- **Permissions**: Commercial use, modification, distribution, patent use, private use
- **Conditions**: Include license and copyright notice, state changes made to the code
- **Limitations**: No trademark use, no warranty provided, limited liability

Sources: [LICENSE:1-202]()

## Dependencies and Requirements

The project requires specific versions of core dependencies to ensure compatibility with the DDPG implementation.

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | 3.4+ | Runtime environment |
| PyTorch | 0.1.9 | Neural network framework |
| OpenAI Gym | Latest | Reinforcement learning environments |

### Additional Dependencies

The implementation leverages utility functions from the `keras-rl` repository for components like replay buffer and random processes, though these are integrated directly into the codebase rather than as external dependencies.

**Dependency Flow:**
```mermaid
graph TD
    Python["Python 3.4+"] --> PyTorch["PyTorch 0.1.9"]
    Python --> Gym["OpenAI Gym"]
    PyTorch --> DDPG["DDPG Agent"]
    Gym --> NormEnv["NormalizedEnv"]
    DDPG --> Networks["Actor/Critic Networks"]
    NormEnv --> EnvInterface["Environment Interface"]
    
    subgraph "Integrated Components"
        KerasRL["keras-rl utilities"] --> Memory["SequentialMemory"]
        KerasRL --> RandomProcess["OrnsteinUhlenbeck"]
    end
    
    DDPG --> Memory
    DDPG --> RandomProcess
```

Sources: [README.rst:9-13]()

## Development Environment Setup

### Project Structure

The project follows a standard Python package structure with specific directories for outputs and development artifacts.

```mermaid
graph TD
    Root["Project Root"] --> Source["Source Files"]
    Root --> Output["output/"]
    Root --> Config["Configuration Files"]
    
    Source --> MainPy["main.py"]
    Source --> DDPGPy["ddpg.py"] 
    Source --> ModelPy["model.py"]
    Source --> UtilPy["util.py"]
    Source --> OtherPy["Other .py files"]
    
    Output --> EnvRuns["Environment Run Directories"]
    EnvRuns --> Models["*.pkl model files"]
    EnvRuns --> Plots["*.png validation plots"]
    
    Config --> License["LICENSE"]
    Config --> Readme["README.rst"]
    Config --> Gitignore[".gitignore"]
```

### Excluded Files and Directories

The development environment excludes several categories of files from version control:

**Output Artifacts:**
- `output/*` - All training results and model checkpoints

**Python Runtime:**
- `__pycache__/` - Compiled Python bytecode
- `*.py[cod]` - Python compiled files
- `*.so` - C extension binaries

**Development Tools:**
- `.coverage*` - Code coverage reports
- `.hypothesis/` - Hypothesis testing cache
- `venv/`, `ENV/` - Virtual environments
- `.ipynb_checkpoints` - Jupyter notebook checkpoints

**Distribution:**
- `build/`, `dist/` - Package build artifacts
- `*.egg-info/` - Package metadata

Sources: [.gitignore:1-92]()

### Environment Variables and CUDA

The implementation includes CUDA support for GPU acceleration. The utility functions in `util.py` handle GPU memory management and tensor operations, requiring proper CUDA configuration when available.

## Configuration Options

### Command Line Interface

The system provides command-line configuration through `main.py` with support for different operational modes and environment-specific parameters.

**Basic Training Configuration:**
```bash
./main.py --debug
```

**Environment-Specific Configuration:**
```bash
./main.py --env MountainCarContinuous-v0 --validate_episodes 100 --max_episode_length 2500 --ou_sigma 0.5 --debug
```

**Testing Configuration:**
```bash
./main.py --mode test --debug
```

### Configuration Flow

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> Parser["Argument Parser"]
    Parser --> EnvConfig["Environment Configuration"]
    Parser --> TrainConfig["Training Configuration"] 
    Parser --> TestConfig["Testing Configuration"]
    Parser --> DebugConfig["Debug Configuration"]
    
    EnvConfig --> EnvName["--env Environment Name"]
    EnvConfig --> MaxEpisodes["--validate_episodes"]
    EnvConfig --> EpisodeLength["--max_episode_length"]
    
    TrainConfig --> NoiseParams["--ou_sigma Noise Parameters"]
    TrainConfig --> LearningParams["Learning Rate Parameters"]
    
    TestConfig --> Mode["--mode test"]
    
    DebugConfig --> DebugFlag["--debug Verbose Output"]
    
    subgraph "System Components"
        EnvName --> NormalizedEnv["NormalizedEnv Wrapper"]
        TrainConfig --> DDPGAgent["DDPG Agent"]
        TestConfig --> Evaluator["Evaluator"]
        DebugFlag --> Logger["Debug Logging"]
    end
```

Sources: [README.rst:21-47]()

## Output Management

### Directory Structure

Training runs generate structured output directories with consistent naming conventions:

**Output Organization:**
- `output/{environment}-run{id}/` - Run-specific directories
- `*.pkl` - Serialized model files (actor, critic networks)
- `*.png` - Validation plots and training curves

### File Management

The configuration ensures clean separation between:
- **Source code** - Version controlled Python modules
- **Generated artifacts** - Models, plots, logs excluded from version control
- **Configuration** - Project metadata and setup files

**Artifact Management Flow:**
```mermaid
graph LR
    Training["Training Process"] --> OutputDir["output/{env}-run{id}/"]
    OutputDir --> ActorModel["actor.pkl"]
    OutputDir --> CriticModel["critic.pkl"] 
    OutputDir --> ValPlots["validate_reward.png"]
    OutputDir --> OtherArtifacts["Other Training Artifacts"]
    
    subgraph "Version Control"
        VC["Git Repository"] --> SourceCode["Source .py Files"]
        VC --> ConfigFiles["README, LICENSE, .gitignore"]
        VC -.-> ExcludedOutput["output/* (excluded)"]
    end
    
    style ExcludedOutput fill:#f9f9f9,stroke:#999,stroke-dasharray: 5 5
```

Sources: [.gitignore:1](), [README.rst:25-41]()

---

