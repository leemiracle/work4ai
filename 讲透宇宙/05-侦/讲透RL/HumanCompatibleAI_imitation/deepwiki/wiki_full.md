# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/algorithms/sqil.rst](docs/algorithms/sqil.rst)
- [docs/index.rst](docs/index.rst)
- [docs/tutorials/10_train_custom_env.ipynb](docs/tutorials/10_train_custom_env.ipynb)
- [docs/tutorials/8_train_sqil.ipynb](docs/tutorials/8_train_sqil.ipynb)
- [setup.cfg](setup.cfg)
- [src/imitation/algorithms/sqil.py](src/imitation/algorithms/sqil.py)
- [tests/algorithms/__init__.py](tests/algorithms/__init__.py)
- [tests/algorithms/conftest.py](tests/algorithms/conftest.py)

</details>



This document provides a comprehensive introduction to the imitation learning library, covering its purpose, core algorithms, and system architecture. The library implements clean, modular implementations of major imitation and reward learning algorithms built on Stable Baselines 3 (SB3) and PyTorch.

For specific algorithm implementation details, see [Core Algorithms](#3). For training and execution workflows, see [Training and Execution](#5). For data structures and processing pipelines, see [Data Management](#4).

## Purpose and Scope

The imitation library provides production-ready implementations of imitation learning algorithms for research and practical applications. The library supports both discrete and continuous action spaces across multiple environment types, with a unified API that abstracts algorithm-specific complexities while maintaining configurability.

**Core Capabilities:**
- **Algorithm Suite**: Behavioral Cloning, DAgger, GAIL, AIRL, preference comparisons, SQIL, density-based methods, and MCE IRL
- **Integration Layer**: Built on SB3 for RL algorithms and PyTorch for neural networks
- **Data Pipeline**: Comprehensive trajectory and transition management with serialization support
- **Training Infrastructure**: Sacred-based experiment management with parallel execution capabilities
- **Evaluation Framework**: Benchmarking tools and performance analysis utilities

Sources: [README.md:1-123](), [docs/index.rst:1-126]()

## System Architecture Overview

The library follows a modular architecture with clear separation between algorithms, data management, training orchestration, and infrastructure components.

**High-Level System Architecture**

```mermaid
graph TB
    subgraph "User Interface"
        CLI["CLI Scripts<br/>(train_*.py)"]
        PythonAPI["Python API<br/>(algorithms.*)"]
        Tutorials["Jupyter Notebooks<br/>(tutorials/*.ipynb)"]
    end
    
    subgraph "Algorithm Layer"
        BC["bc.BC"]
        DAgger["dagger.DAgger"] 
        GAIL["adversarial.GAIL"]
        AIRL["adversarial.AIRL"]
        PrefComp["preference_comparisons.PreferenceComparisons"]
        SQIL["sqil.SQIL"]
        Density["density.DensityAlgorithm"]
    end
    
    subgraph "Data Management"
        Types["types.Trajectory<br/>types.Transitions"]
        Rollouts["rollout.rollout"]
        Serialize["serialize.load_policy<br/>serialize.save_policy"]
        Buffer["buffer.Buffer"]
    end
    
    subgraph "Infrastructure"
        Sacred["Sacred Framework<br/>(config management)"]
        SB3["Stable Baselines 3<br/>(RL algorithms)"]
        PyTorch["PyTorch<br/>(neural networks)"]
        Gymnasium["Gymnasium<br/>(environments)"]
    end
    
    CLI --> BC
    CLI --> GAIL
    CLI --> AIRL
    CLI --> PrefComp
    
    PythonAPI --> BC
    PythonAPI --> DAgger
    PythonAPI --> SQIL
    
    BC --> Types
    GAIL --> Types
    DAgger --> Types
    SQIL --> Buffer
    
    Types --> Rollouts
    Rollouts --> Serialize
    
    Sacred --> CLI
    BC --> SB3
    GAIL --> PyTorch
    SB3 --> Gymnasium
```

The architecture separates concerns into distinct layers: user interfaces provide multiple access patterns, algorithms implement core imitation learning methods, data management handles trajectory processing and storage, and infrastructure provides foundational services.

Sources: [README.md:6-25](), [docs/index.rst:15-24](), [setup.cfg:1-64]()

## Algorithm Ecosystem and Data Flow

The library implements eight core imitation learning algorithms, each operating on standardized data types but with different training paradigms and requirements.

**Algorithm Classification and Data Dependencies**

```mermaid
graph LR
    subgraph "Expert Data Sources"
        Trajectories["types.TrajectoryWithRew"]
        Transitions["types.Transitions"]
        Preferences["Human Preferences<br/>(preference pairs)"]
        HuggingFace["huggingface_utils<br/>TrajectoryDatasetSequence"]
    end
    
    subgraph "Supervised Learning"
        BC["bc.BC<br/>(Behavioral Cloning)"]
    end
    
    subgraph "Interactive Learning" 
        DAgger["dagger.DAgger<br/>(Dataset Aggregation)"]
    end
    
    subgraph "Adversarial Learning"
        GAIL["adversarial.GAIL<br/>(Generative Adversarial)"]
        AIRL["adversarial.AIRL<br/>(Adversarial IRL)"]
    end
    
    subgraph "Preference-Based Learning"
        PrefComp["preference_comparisons<br/>PreferenceComparisons"]
    end
    
    subgraph "Value-Based Learning"
        SQIL["sqil.SQIL<br/>(Soft Q Imitation)"]
    end
    
    subgraph "Density-Based Learning"
        Density["density.DensityAlgorithm<br/>(State Density Modeling)"]
        MCEIRL["mce_irl.MCEIRL<br/>(Max Causal Entropy)"]
    end
    
    subgraph "Output Artifacts"
        Policies["serialize.load_policy<br/>serialize.save_policy"]
        RewardNets["reward_nets.BasicRewardNet<br/>reward_nets.BasicShapedRewardNet"]
    end
    
    Trajectories --> BC
    Trajectories --> DAgger
    Trajectories --> GAIL
    Trajectories --> AIRL
    Trajectories --> SQIL
    Trajectories --> Density
    Trajectories --> MCEIRL
    
    Transitions --> BC
    Transitions --> SQIL
    
    Preferences --> PrefComp
    HuggingFace --> BC
    HuggingFace --> SQIL
    
    BC --> Policies
    DAgger --> Policies
    SQIL --> Policies
    
    GAIL --> RewardNets
    AIRL --> RewardNets
    PrefComp --> RewardNets
    Density --> RewardNets
    MCEIRL --> RewardNets
    
    RewardNets --> Policies
```

Each algorithm category has distinct data requirements and outputs: supervised methods learn directly from demonstrations, interactive methods collect additional data during training, adversarial methods learn reward functions through discriminator networks, and preference-based methods use human feedback signals.

Sources: [README.md:11-21](), [src/imitation/algorithms/sqil.py:1-252](), [tests/algorithms/conftest.py:1-122]()

## Training System Architecture

The library uses Sacred for experiment configuration and supports both single-machine and distributed training through Ray Tune integration.

**Sacred-Based Training Infrastructure**

```mermaid
graph TB
    subgraph "Configuration Management"
        Sacred["Sacred Framework"]
        Ingredients["Configuration Ingredients<br/>(environment, rl, demonstrations)"]
        ConfigFiles["config/*.py<br/>(parameter definitions)"]
    end
    
    subgraph "Training Scripts"
        TrainRL["train_rl.py<br/>(Expert Policy Training)"]
        TrainAdversarial["train_adversarial.py<br/>(GAIL/AIRL Training)"] 
        TrainImitation["train_imitation.py<br/>(BC/DAgger/SQIL)"]
        TrainPreferences["train_preference_comparisons.py<br/>(Human Feedback)"]
        EvalPolicy["eval_policy.py<br/>(Policy Evaluation)"]
    end
    
    subgraph "Parallel Execution"
        ParallelPy["parallel.py<br/>(Ray Tune Integration)"]
        AnalyzePy["analyze.py<br/>(Results Analysis)"]
        BenchmarkSh["imit_benchmark.sh<br/>(Benchmark Execution)"]
    end
    
    subgraph "Logging and Storage"
        TensorBoard["TensorBoard Logs"]
        FileObserver["Sacred File Observer<br/>(Experiment Artifacts)"]
        Serialization["Policy/Reward Serialization"]
    end
    
    Sacred --> Ingredients
    Ingredients --> ConfigFiles
    
    Sacred --> TrainRL
    Sacred --> TrainAdversarial  
    Sacred --> TrainImitation
    Sacred --> TrainPreferences
    Sacred --> EvalPolicy
    
    TrainRL --> ParallelPy
    TrainAdversarial --> ParallelPy
    TrainImitation --> ParallelPy
    
    ParallelPy --> AnalyzePy
    ParallelPy --> BenchmarkSh
    
    TrainRL --> TensorBoard
    TrainAdversarial --> TensorBoard
    TrainImitation --> FileObserver
    TrainPreferences --> Serialization
```

The training system provides hierarchical configuration management through Sacred ingredients, enabling reproducible experiments with systematic parameter sweeps and automated result analysis.

Sources: [README.md:70-96](), [docs/tutorials/8_train_sqil.ipynb:1-158](), [docs/tutorials/10_train_custom_env.ipynb:1-364]()

## Data Architecture and Processing Pipeline

The library defines a comprehensive type system for handling expert demonstrations, policy rollouts, and training data with efficient serialization and loading capabilities.

**Core Data Types and Processing Flow**

```mermaid
graph LR
    subgraph "Core Data Types"
        Obs["types.Observation<br/>(np.ndarray | DictObs)"]
        DictObs["types.DictObs<br/>(Dict[str, np.ndarray])"]
        Transitions["types.Transitions<br/>(obs, acts, next_obs, dones)"]
        TransitionsRew["types.TransitionsWithRew<br/>(+ rewards)"]
        Trajectory["types.Trajectory<br/>(obs, acts, infos, terminal)"]
        TrajectoryRew["types.TrajectoryWithRew<br/>(+ rewards)"]
    end
    
    subgraph "Data Generation"
        PolicyCallable["policies.PolicyCallable<br/>(obs -> actions)"]
        RolloutFn["rollout.rollout<br/>(policy, venv -> trajectories)"]
        FlattenFn["rollout.flatten_trajectories<br/>(trajectories -> transitions)"]
    end
    
    subgraph "Data Storage"
        Buffer["buffer.Buffer<br/>(FIFO storage)"]
        ReplayBuffer["SQILReplayBuffer<br/>(Expert + learner data)"]
        NPZFiles["*.npz files<br/>(Serialized trajectories)"]
        HFDatasets["huggingface_utils<br/>TrajectoryDatasetSequence"]
    end
    
    subgraph "Data Loading"
        SerializeLoad["serialize.load_policy<br/>serialize.load_reward"]
        DemonstrationsLoad["Loading expert data<br/>(local files, HuggingFace)"]
    end
    
    Obs --> Transitions
    Obs --> Trajectory
    Transitions --> TransitionsRew
    Trajectory --> TrajectoryRew
    
    PolicyCallable --> RolloutFn
    RolloutFn --> TrajectoryRew
    TrajectoryRew --> FlattenFn
    FlattenFn --> TransitionsRew
    
    TransitionsRew --> Buffer
    TransitionsRew --> ReplayBuffer
    TrajectoryRew --> NPZFiles
    TrajectoryRew --> HFDatasets
    
    NPZFiles --> DemonstrationsLoad
    HFDatasets --> DemonstrationsLoad
    DemonstrationsLoad --> SerializeLoad
```

The data architecture provides a unified interface for handling different data formats while maintaining type safety and efficient memory usage through specialized buffer implementations.

Sources: [src/imitation/algorithms/sqil.py:104-252](), [tests/algorithms/conftest.py:22-122](), [docs/algorithms/sqil.rst:1-62]()

## Integration and Extensibility

The library is designed for extensibility through well-defined interfaces and integration points with the broader ML ecosystem.

**Key Integration Points:**
- **Stable Baselines 3**: All algorithms work with SB3 policies and can leverage any SB3 RL algorithm
- **Gymnasium**: Standard environment interface with support for custom environments
- **HuggingFace**: Built-in support for loading expert demonstrations from HuggingFace Datasets
- **Ray Tune**: Parallel hyperparameter optimization and distributed training
- **Sacred**: Experiment tracking, configuration management, and reproducibility
- **TensorBoard**: Training visualization and metric tracking

The modular design allows users to mix and match components, extend existing algorithms, or integrate with custom training pipelines while maintaining compatibility with the existing ecosystem.

Sources: [README.md:27-69](), [docs/index.rst:15-24](), [tests/algorithms/__init__.py:1-2]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [Dockerfile](Dockerfile)
- [ci/Xdummy-entrypoint.py](ci/Xdummy-entrypoint.py)
- [ci/build_and_activate_venv.sh](ci/build_and_activate_venv.sh)
- [docs/algorithms/airl.rst](docs/algorithms/airl.rst)
- [docs/algorithms/bc.rst](docs/algorithms/bc.rst)
- [docs/algorithms/dagger.rst](docs/algorithms/dagger.rst)
- [docs/algorithms/gail.rst](docs/algorithms/gail.rst)
- [examples/quickstart.py](examples/quickstart.py)
- [setup.py](setup.py)

</details>



This document provides an overview of the imitation learning library architecture and guides new users through the essential concepts needed to understand and use the system. It covers the high-level organization of algorithms, data structures, and training infrastructure.

For detailed installation instructions, see [Installation and Setup](#2.1). For a hands-on tutorial, see [Quick Start Guide](#2.2). For comprehensive algorithm documentation, see [Core Algorithms](#3).

## Library Architecture Overview

The imitation library is organized around several core subsystems that work together to provide a comprehensive imitation learning framework. The architecture separates algorithm implementations from data management, training orchestration, and infrastructure concerns.

### Core System Components

```mermaid
graph TB
    subgraph "Algorithm Layer"
        BC["imitation.algorithms.bc.BC<br/>Behavioral Cloning"]
        DAgger["imitation.algorithms.dagger<br/>SimpleDAggerTrainer"]
        GAIL["imitation.algorithms.adversarial.gail<br/>GAIL"]
        AIRL["imitation.algorithms.adversarial.airl<br/>AIRL"]
        PrefComp["imitation.algorithms.preference_comparisons<br/>PreferenceComparisons"]
    end
    
    subgraph "Data Management Layer"
        Rollouts["imitation.data.rollout<br/>rollout(), flatten_trajectories()"]
        Types["imitation.data.types<br/>Trajectory, Transitions"]
        Serialize["imitation.policies.serialize<br/>load_policy(), save_policy()"]
        Buffer["imitation.data.buffer<br/>Buffer"]
    end
    
    subgraph "Training Infrastructure"
        TrainScripts["src/imitation/scripts/<br/>train_*.py"]
        Sacred["Sacred Configuration<br/>Ingredients & Observers"]
        Parallel["imitation.scripts.parallel<br/>Ray Tune Integration"]
    end
    
    subgraph "Environment Integration"
        VecEnv["stable_baselines3<br/>VecEnv Integration"]
        Wrappers["imitation.data.wrappers<br/>RolloutInfoWrapper"]
        Utils["imitation.util.util<br/>make_vec_env()"]
    end
    
    BC --> Types
    DAgger --> Types
    GAIL --> Types
    AIRL --> Types
    PrefComp --> Types
    
    Types --> Rollouts
    Rollouts --> Buffer
    Serialize --> BC
    Serialize --> GAIL
    
    TrainScripts --> BC
    TrainScripts --> GAIL
    TrainScripts --> Sacred
    Parallel --> TrainScripts
    
    Utils --> VecEnv
    Wrappers --> VecEnv
    Rollouts --> Wrappers
```

**Sources:** [setup.py:190-212](), [src/imitation/algorithms/](), [src/imitation/data/](), [src/imitation/scripts/](), [examples/quickstart.py:10-14]()

### Package Structure and Entry Points

The library provides both programmatic APIs and command-line interfaces through console entry points defined in the setup configuration:

| Entry Point | Script Location | Purpose |
|-------------|-----------------|---------|
| `imitation-train-imitation` | `imitation.scripts.train_imitation` | BC, DAgger, SQIL training |
| `imitation-train-adversarial` | `imitation.scripts.train_adversarial` | GAIL, AIRL training |
| `imitation-train-preference-comparisons` | `imitation.scripts.train_preference_comparisons` | Human feedback learning |
| `imitation-eval-policy` | `imitation.scripts.eval_policy` | Policy evaluation |
| `imitation-parallel` | `imitation.scripts.parallel` | Parallel experiment execution |

**Sources:** [setup.py:235-250](), [src/imitation/scripts/]()

## Core Concepts and Data Flow

### Data Types and Processing Pipeline

The library uses a standardized data type system that flows through all algorithms:

```mermaid
graph LR
    subgraph "Raw Data Sources"
        ExpertPolicy["Expert Policy<br/>PolicyCallable"]
        ExpertTrajs["Expert Trajectories<br/>.npz files"]
        HuggingFace["HuggingFace Hub<br/>huggingface_sb3"]
    end
    
    subgraph "Core Data Types"
        Trajectory["imitation.data.types<br/>Trajectory"]
        TrajectoryRew["imitation.data.types<br/>TrajectoryWithRew"]
        Transitions["imitation.data.types<br/>Transitions"]
        TransitionsRew["imitation.data.types<br/>TransitionsWithRew"]
    end
    
    subgraph "Processing Functions"
        GenerateTrajs["imitation.data.rollout<br/>rollout()"]
        FlattenTrajs["imitation.data.rollout<br/>flatten_trajectories()"]
        LoadPolicy["imitation.policies.serialize<br/>load_policy()"]
    end
    
    subgraph "Algorithm Consumption"
        BCDemo["bc.BC(demonstrations=)"]
        GAILDemo["gail.GAIL(demonstrations=)"]
        AIRLDemo["airl.AIRL(demonstrations=)"]
    end
    
    ExpertPolicy --> GenerateTrajs
    ExpertTrajs --> Trajectory
    HuggingFace --> LoadPolicy
    LoadPolicy --> GenerateTrajs
    
    GenerateTrajs --> Trajectory
    Trajectory --> FlattenTrajs
    FlattenTrajs --> Transitions
    
    Trajectory --> GAILDemo
    Trajectory --> AIRLDemo
    Transitions --> BCDemo
```

**Sources:** [src/imitation/data/types.py](), [src/imitation/data/rollout.py](), [examples/quickstart.py:52-63](), [docs/algorithms/bc.rst:46-52]()

### Algorithm Classification and Usage Patterns

The imitation learning algorithms implemented in this library fall into distinct categories based on their learning approach:

| Algorithm | Class Location | Data Requirements | Expert Query Needed |
|-----------|---------------|-------------------|-------------------|
| Behavioral Cloning | `imitation.algorithms.bc.BC` | Static demonstrations | No |
| DAgger | `imitation.algorithms.dagger.SimpleDAggerTrainer` | Initial demos + online queries | Yes |
| GAIL | `imitation.algorithms.adversarial.gail.GAIL` | Trajectory demonstrations | No |
| AIRL | `imitation.algorithms.adversarial.airl.AIRL` | Trajectory demonstrations | No |
| Preference Comparisons | `imitation.algorithms.preference_comparisons.PreferenceComparisons` | Trajectory pairs + preferences | Yes (preferences) |

**Sources:** [src/imitation/algorithms/](), [docs/algorithms/bc.rst](), [docs/algorithms/dagger.rst](), [docs/algorithms/gail.rst](), [docs/algorithms/airl.rst]()

## Development and Deployment Infrastructure

### Build System and Environment Management

The library supports multiple deployment scenarios through a comprehensive build and environment management system:

```mermaid
graph TB
    subgraph "Development Environment"
        Setup["setup.py<br/>Package Definition"]
        VenvScript["ci/build_and_activate_venv.sh<br/>Environment Setup"]
        Requirements["Dependency Groups:<br/>dev, test, docs, parallel"]
    end
    
    subgraph "Containerization"
        DockerBase["Dockerfile:base<br/>Binary Dependencies"]
        DockerPython["Dockerfile:python-req<br/>Python Environment"]
        DockerFull["Dockerfile:full<br/>Complete Image"]
        XDummy["ci/Xdummy-entrypoint.py<br/>Headless X Server"]
    end
    
    subgraph "CI/CD Pipeline"
        CircleCI[".circleci/config.yml<br/>Multi-platform Testing"]
        LinuxTests["unit-test-linux<br/>Docker-based"]
        MacOSTests["unit-test-macos<br/>Native"]
        WindowsTests["unit-test-windows<br/>PowerShell"]
    end
    
    Setup --> VenvScript
    VenvScript --> Requirements
    
    DockerBase --> DockerPython
    DockerPython --> DockerFull
    XDummy --> DockerFull
    
    CircleCI --> LinuxTests
    CircleCI --> MacOSTests
    CircleCI --> WindowsTests
    
    DockerFull --> LinuxTests
```

**Sources:** [setup.py](), [ci/build_and_activate_venv.sh](), [Dockerfile](), [.circleci/config.yml](), [ci/Xdummy-entrypoint.py]()

### Training Script Architecture

The training infrastructure uses Sacred for configuration management and supports both single-node and distributed execution:

```mermaid
graph LR
    subgraph "Configuration System"
        SacredIngredients["Sacred Ingredients<br/>environment_ingredient<br/>demonstrations_ingredient<br/>rl_ingredient"]
        ConfigFiles["Config Files<br/>src/imitation/scripts/config/"]
    end
    
    subgraph "Training Scripts"
        TrainImitation["train_imitation.py<br/>BC, DAgger, SQIL"]
        TrainAdversarial["train_adversarial.py<br/>GAIL, AIRL"]
        TrainPref["train_preference_comparisons.py<br/>Human Feedback"]
        EvalPolicy["eval_policy.py<br/>Policy Evaluation"]
    end
    
    subgraph "Execution Modes"
        Single["Single Training Run<br/>Direct Script Execution"]
        Parallel["imitation.scripts.parallel<br/>Ray Tune Integration"]
        Analysis["Result Analysis<br/>analyze.py"]
    end
    
    SacredIngredients --> TrainImitation
    SacredIngredients --> TrainAdversarial
    SacredIngredients --> TrainPref
    ConfigFiles --> SacredIngredients
    
    TrainImitation --> Single
    TrainAdversarial --> Single
    Single --> Parallel
    Parallel --> Analysis
```

**Sources:** [src/imitation/scripts/train_imitation.py](), [src/imitation/scripts/train_adversarial.py](), [src/imitation/scripts/parallel.py](), [src/imitation/scripts/config/]()

## Getting Started Workflow

### Basic Usage Pattern

The typical workflow for using this library follows these steps:

1. **Environment Setup**: Create vectorized environments using `imitation.util.util.make_vec_env()`
2. **Expert Data**: Obtain expert demonstrations through `imitation.policies.serialize.load_policy()` or direct trajectory loading
3. **Data Processing**: Generate rollouts with `imitation.data.rollout.rollout()` and convert to appropriate format
4. **Algorithm Selection**: Choose and configure an algorithm class (`BC`, `GAIL`, `AIRL`, etc.)
5. **Training**: Execute training through algorithm methods or training scripts
6. **Evaluation**: Assess performance using `stable_baselines3.common.evaluation.evaluate_policy()`

**Sources:** [examples/quickstart.py:16-99](), [docs/algorithms/bc.rst:33-62](), [docs/algorithms/gail.rst:38-97]()

### Quick Example Integration

The library provides a complete example in [examples/quickstart.py:1-100]() that demonstrates the core workflow:

```python
# Key integration points from quickstart example:
# 1. Environment creation with make_vec_env()
# 2. Expert policy loading with load_policy()  
# 3. Trajectory generation with rollout.rollout()
# 4. BC algorithm instantiation and training
# 5. Policy evaluation with evaluate_policy()
```

This example shows how the main components integrate: environment utilities, policy serialization, data rollout generation, algorithm training, and evaluation.

**Sources:** [examples/quickstart.py]()

## Next Steps

For detailed installation instructions and environment setup, proceed to [Installation and Setup](#2.1). For a hands-on tutorial walking through your first imitation learning model, see [Quick Start Guide](#2.2).

To dive deeper into specific algorithms, see [Core Algorithms](#3). For advanced topics like parallel training and custom reward networks, see [Advanced Topics](#7).

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [Dockerfile](Dockerfile)
- [ci/Xdummy-entrypoint.py](ci/Xdummy-entrypoint.py)
- [ci/build_and_activate_venv.sh](ci/build_and_activate_venv.sh)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing and setting up the imitation learning library across different platforms and deployment scenarios. It covers core installation methods, dependency management, development environment setup, and platform-specific configurations.

For information about the build system and CI/CD pipeline, see [Build System and CI/CD](#6.1). For development workflows and testing, see [Testing Infrastructure](#6.2).

## System Requirements

The imitation library supports multiple platforms and Python versions with specific hardware and software requirements.

### Python Version Requirements

| Platform | Supported Versions | Recommended |
|----------|-------------------|-------------|
| Linux    | 3.8, 3.9, 3.10   | 3.8         |
| macOS    | 3.9, 3.10         | 3.9         |
| Windows  | 3.9, 3.10         | 3.9         |

**Sources:** [setup.py:189](), [setup.py:258-261](), [.circleci/config.yml:104-106](), [.circleci/config.yml:145-147]()

### Core Dependencies

The library requires several key components that form the foundation of the imitation learning ecosystem:

```mermaid
graph TB
    subgraph "Python Environment"
        Python["Python >=3.8.0"]
    end
    
    subgraph "Core ML Stack"
        Torch["torch>=1.4.0"]
        Numpy["numpy>=1.15"]
        Sklearn["scikit-learn>=0.21.2"]
    end
    
    subgraph "RL Environment"
        Gymnasium["gymnasium[classic-control]~=0.29"]
        SB3["stable-baselines3~=2.2.1"]
        Seals["seals~=0.2.1"]
    end
    
    subgraph "Experiment Framework"
        Sacred["sacred>=0.8.4"]
        Tensorboard["tensorboard>=1.14"]
        Optuna["optuna>=3.0.1"]
    end
    
    subgraph "Utilities"
        Tqdm["tqdm"]
        Rich["rich"]
        Matplotlib["matplotlib"]
        HF["huggingface_sb3~=3.0"]
        Datasets["datasets>=2.8.0"]
    end
    
    Python --> Torch
    Python --> Numpy
    Python --> Sklearn
    
    Torch --> SB3
    Gymnasium --> SB3
    Seals --> Gymnasium
    
    Sacred --> Tensorboard
    Sacred --> Optuna
    
    style Python fill:#f9f,stroke:#333,stroke-width:2px
    style SB3 fill:#bbf,stroke:#333,stroke-width:2px
    style Sacred fill:#bfb,stroke:#333,stroke-width:2px
```

**Sources:** [setup.py:197-212]()

## Installation Methods

### Standard Installation

Install the latest stable version from PyPI:

```bash
pip install imitation
```

This installs the core package with basic dependencies defined in the `install_requires` list.

**Sources:** [setup.py:197-212]()

### Installation with Optional Features

The package provides several optional feature sets that can be installed based on your use case:

| Extra    | Purpose | Key Components |
|----------|---------|----------------|
| `dev`    | Development tools | autopep8, ipdb, isort, codespell, sphinx-autobuild |
| `test`   | Testing infrastructure | pytest, coverage, black, flake8, mypy |
| `docs`   | Documentation building | sphinx, furo, myst-nb, sphinx-copybutton |
| `parallel` | Distributed execution | ray[debug,tune]~=2.0.0 |
| `mujoco` | MuJoCo environments | gymnasium[mujoco] |
| `atari`  | Atari environments | seals[atari]~=0.2.1 |

Install with specific extras:

```bash
# Development environment
pip install imitation[dev]

# Parallel execution support
pip install imitation[parallel]

# Multiple extras
pip install imitation[test,docs,parallel]
```

**Sources:** [setup.py:214-234]()

### Development Installation

For contributing to the library or working with the latest source code:

```bash
git clone https://github.com/HumanCompatibleAI/imitation
cd imitation
pip install -e .[dev]
```

This creates an editable installation where changes to the source code are immediately reflected.

**Sources:** Repository structure and [setup.py:190-191]()

## Virtual Environment Setup

The library includes automated virtual environment setup scripts for reproducible installations.

### Linux/macOS Setup

The build script creates a virtual environment with all dependencies:

```bash
# Create virtual environment at default location
./ci/build_and_activate_venv.sh

# Specify custom location and Python version  
./ci/build_and_activate_venv.sh /path/to/venv python3.9
```

The script performs these operations:
1. Creates virtual environment with specified Python version
2. Updates pip to latest version
3. Installs PyTorch CPU version on Linux (to avoid CUDA overhead)
4. Installs imitation with development dependencies

**Sources:** [ci/build_and_activate_venv.sh:1-35]()

### Platform-Specific Configuration

```mermaid
graph LR
    subgraph "Linux Environment"
        LinuxPython["python3.8"]
        LinuxTorch["torch[cpu]"]
        LinuxDocker["Docker Available"]
    end
    
    subgraph "macOS Environment"  
        MacPython["python3.9"]
        MacBrew["Homebrew Dependencies"]
        MacTools["gnu-getopt, parallel, coreutils"]
    end
    
    subgraph "Windows Environment"
        WinPython["python3.9"]
        WinChoco["Chocolatey Packages"]
        WinFFMPEG["ffmpeg, openssl"]
        WinLongPath["Long Path Support"]
    end
    
    LinuxPython --> LinuxTorch
    LinuxDocker --> LinuxTorch
    
    MacPython --> MacBrew
    MacBrew --> MacTools
    
    WinPython --> WinChoco  
    WinChoco --> WinFFMPEG
    WinChoco --> WinLongPath
    
    style LinuxPython fill:#e1f5fe
    style MacPython fill:#fff3e0
    style WinPython fill:#f3e5f5
```

**Sources:** [.circleci/config.yml:92-93](), [.circleci/config.yml:145-147](), [.circleci/config.yml:151-153](), [.circleci/config.yml:198-202]()

#### macOS Considerations

macOS requires additional system packages that must be installed via Homebrew:

```bash
brew install gnu-getopt parallel coreutils
```

The `InstallCommand` class in setup.py automatically warns users about these requirements during installation.

**Sources:** [setup.py:95-102]()

#### Windows Considerations

Windows setup requires:
- Python 3.9 (to avoid pywinpty build issues)
- FFmpeg and OpenSSL via Chocolatey
- Long path support enabled in registry

**Sources:** [.circleci/config.yml:145-147](), [.circleci/config.yml:151-153](), [.circleci/config.yml:198-202]()

## Docker-Based Installation

The library provides multi-stage Docker containers for different use cases.

### Docker Architecture

```mermaid
graph TB
    subgraph "Docker Stages"
        Base["base"]
        PythonReq["python-req"] 
        Full["full"]
    end
    
    subgraph "Base Stage Components"
        CUDA["nvidia/cuda:11.8.0-cudnn8-runtime-ubuntu20.04"]
        SystemDeps["System Dependencies"]
        XServer["X Server Setup"]
    end
    
    subgraph "Python Requirements Stage"
        Venv["Virtual Environment"]
        PythonDeps["Python Dependencies"]
        SetupPy["setup.py Requirements"]
    end
    
    subgraph "Full Stage Components"
        SourceCode["Complete Source Code"]
        Wheel["Built Python Wheel"]
        EntryPoints["Console Entry Points"]
    end
    
    Base --> PythonReq
    PythonReq --> Full
    
    CUDA --> Base
    SystemDeps --> Base
    XServer --> Base
    
    Venv --> PythonReq
    PythonDeps --> PythonReq
    SetupPy --> PythonReq
    
    SourceCode --> Full
    Wheel --> Full  
    EntryPoints --> Full
    
    style Base fill:#e8f5e8
    style PythonReq fill:#fff3e0
    style Full fill:#e3f2fd
```

**Sources:** [Dockerfile:3-5](), [Dockerfile:56-71](), [Dockerfile:75-81]()

### Using Docker Containers

Build and run the full container:

```bash
# Build container
docker build -t imitation:latest .

# Run with default test command
docker run imitation:latest

# Run interactive session
docker run -it imitation:latest /bin/bash

# Run specific script
docker run imitation:latest python -m imitation.scripts.train_imitation
```

The containers include:
- CUDA 11.8 support for GPU acceleration
- X server setup for headless environments
- Complete development environment

**Sources:** [Dockerfile:48-51](), [Dockerfile:84]()

## Console Entry Points

After installation, the package provides several console commands for common operations:

| Command | Module | Purpose |
|---------|---------|---------|
| `imitation-eval-policy` | `imitation.scripts.eval_policy` | Policy evaluation |
| `imitation-parallel` | `imitation.scripts.parallel` | Parallel execution |  
| `imitation-train-adversarial` | `imitation.scripts.train_adversarial` | GAIL/AIRL training |
| `imitation-train-imitation` | `imitation.scripts.train_imitation` | BC/DAgger/SQIL training |
| `imitation-train-preference-comparisons` | `imitation.scripts.train_preference_comparisons` | Preference learning |
| `imitation-train-rl` | `imitation.scripts.train_rl` | RL expert training |

These commands are automatically available after installation and provide direct access to core functionality.

**Sources:** [setup.py:235-250]()

## Development Environment Verification

### Installation Verification

Verify successful installation by checking package information:

```bash
# Check installation
pip show imitation

# Verify entry points
imitation-eval-policy --help

# Run basic import test
python -c "import imitation; print(imitation.__version__)"
```

### Testing Installation

Run the test suite to verify everything works correctly:

```bash
# Run all tests
pytest tests/

# Run with parallel execution (if ray installed)
pytest -n auto tests/

# Run specific test module
pytest tests/test_algorithms/
```

**Sources:** [Dockerfile:84](), [.circleci/config.yml:348-354]()

### Common Installation Issues

| Issue | Platform | Solution |
|-------|----------|----------|
| PyTorch CUDA version too large | Linux | Use `pip install torch --index-url https://download.pytorch.org/whl/cpu` |
| Missing system dependencies | macOS | Install via Homebrew: `brew install gnu-getopt parallel coreutils` |
| pywinpty build failure | Windows | Use Python 3.9 instead of 3.8 |
| Import errors | All | Verify virtual environment activation |
| X server issues | Headless Linux | Use Docker container with X server setup |

**Sources:** [ci/build_and_activate_venv.sh:31-33](), [setup.py:95-102](), [.circleci/config.yml:145-147](), [Dockerfile:48-51]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/algorithms/airl.rst](docs/algorithms/airl.rst)
- [docs/algorithms/bc.rst](docs/algorithms/bc.rst)
- [docs/algorithms/dagger.rst](docs/algorithms/dagger.rst)
- [docs/algorithms/gail.rst](docs/algorithms/gail.rst)
- [docs/tutorials/1_train_bc.ipynb](docs/tutorials/1_train_bc.ipynb)
- [docs/tutorials/2_train_dagger.ipynb](docs/tutorials/2_train_dagger.ipynb)
- [docs/tutorials/3_train_gail.ipynb](docs/tutorials/3_train_gail.ipynb)
- [docs/tutorials/4_train_airl.ipynb](docs/tutorials/4_train_airl.ipynb)
- [docs/tutorials/7_train_density.ipynb](docs/tutorials/7_train_density.ipynb)
- [docs/tutorials/9_compare_baselines.ipynb](docs/tutorials/9_compare_baselines.ipynb)
- [examples/quickstart.py](examples/quickstart.py)

</details>



This guide provides a step-by-step walkthrough to train your first imitation learning model using the library. It covers the essential workflow from loading expert demonstrations to evaluating a trained policy, focusing on Behavioral Cloning as the simplest starting point.

For detailed algorithm-specific documentation, see [Core Algorithms](#3). For comprehensive data management concepts, see [Data Management](#4). For advanced training configurations and parallel execution, see [Training and Execution](#5).

## Overview

Imitation learning trains policies to mimic expert behavior from demonstration data. The basic workflow involves loading or generating expert demonstrations, training an imitation learning algorithm on this data, and evaluating the resulting policy.

```mermaid
graph LR
    subgraph "Expert Data Sources"
        ExpertPolicy["Expert Policy<br/>load_policy()"]
        PreTrajectories["Expert Trajectories<br/>.npz files"]
        HFHub["HuggingFace Hub<br/>ppo-huggingface"]
    end
    
    subgraph "Data Processing"
        VecEnv["Vectorized Environment<br/>make_vec_env()"]
        Rollout["Trajectory Generation<br/>rollout.rollout()"]
        Flatten["Transition Extraction<br/>rollout.flatten_trajectories()"]
    end
    
    subgraph "Training"
        BCTrainer["BC Algorithm<br/>bc.BC()"]
        GAILTrainer["GAIL Algorithm<br/>gail.GAIL()"]
        DAggerTrainer["DAgger Algorithm<br/>dagger.SimpleDAggerTrainer()"]
    end
    
    subgraph "Evaluation"
        Policy["Trained Policy<br/>bc_trainer.policy"]
        EvalPolicy["Policy Evaluation<br/>evaluate_policy()"]
    end
    
    ExpertPolicy --> Rollout
    HFHub --> ExpertPolicy
    VecEnv --> Rollout
    Rollout --> Flatten
    Flatten --> BCTrainer
    Rollout --> GAILTrainer
    ExpertPolicy --> DAggerTrainer
    
    BCTrainer --> Policy
    GAILTrainer --> Policy
    DAggerTrainer --> Policy
    Policy --> EvalPolicy
```

**Quick Start Workflow: Expert Data → Processing → Training → Evaluation**

Sources: [examples/quickstart.py:1-100](), [docs/tutorials/1_train_bc.ipynb:1-231]()

## Core Components and Data Flow

The library's architecture centers around key data types and processing functions that transform expert demonstrations into trained policies.

```mermaid
graph TB
    subgraph "Data Types"
        Trajectory["Trajectory<br/>obs, acts, infos, terminal"]
        Transitions["Transitions<br/>obs, acts, next_obs, dones"]
        RolloutInfoWrapper["RolloutInfoWrapper<br/>trajectory metadata"]
    end
    
    subgraph "Environment Setup"
        make_vec_env["make_vec_env()<br/>vectorized environment"]
        seals_env["seals:seals/CartPole-v0<br/>fixed episode length"]
    end
    
    subgraph "Expert Loading"
        load_policy["load_policy()<br/>HuggingFace integration"]
        expert_policy["expert policy<br/>PolicyCallable"]
    end
    
    subgraph "Data Generation"
        rollout_func["rollout.rollout()<br/>trajectory collection"]
        sample_until["rollout.make_sample_until()<br/>stopping criteria"]
        flatten_func["rollout.flatten_trajectories()<br/>extract transitions"]
    end
    
    subgraph "Algorithm Training"
        bc_class["bc.BC<br/>behavioral cloning"]
        bc_train["bc_trainer.train()<br/>supervised learning"]
        bc_policy["bc_trainer.policy<br/>trained policy"]
    end
    
    make_vec_env --> rollout_func
    RolloutInfoWrapper --> make_vec_env
    load_policy --> expert_policy
    expert_policy --> rollout_func
    sample_until --> rollout_func
    rollout_func --> Trajectory
    Trajectory --> flatten_func
    flatten_func --> Transitions
    Transitions --> bc_class
    bc_class --> bc_train
    bc_train --> bc_policy
```

**Core Data Flow: Environment Setup → Expert Loading → Data Generation → Algorithm Training**

Sources: [examples/quickstart.py:14-73](), [docs/tutorials/1_train_bc.ipynb:29-52](), [docs/tutorials/1_train_bc.ipynb:87-102]()

## Step-by-Step Walkthrough: Behavioral Cloning

### Step 1: Environment and Expert Setup

Create a vectorized environment and load an expert policy from HuggingFace Hub:

```python
import numpy as np
from imitation.policies.serialize import load_policy
from imitation.util.util import make_vec_env
from imitation.data.wrappers import RolloutInfoWrapper

rng = np.random.default_rng(0)
env = make_vec_env(
    "seals:seals/CartPole-v0",
    rng=rng,
    post_wrappers=[lambda env, _: RolloutInfoWrapper(env)],
)

expert = load_policy(
    "ppo-huggingface",
    organization="HumanCompatibleAI", 
    env_name="seals-CartPole-v0",
    venv=env,
)
```

The `RolloutInfoWrapper` is required for trajectory collection, and the seals environment provides fixed episode lengths.

Sources: [examples/quickstart.py:16-21](), [examples/quickstart.py:41-49]()

### Step 2: Generate Expert Demonstrations

Collect expert trajectories and convert them to individual transitions:

```python
from imitation.data import rollout

rollouts = rollout.rollout(
    expert,
    env,
    rollout.make_sample_until(min_timesteps=None, min_episodes=50),
    rng=rng,
)
transitions = rollout.flatten_trajectories(rollouts)
```

The `make_sample_until` function defines stopping criteria - here we collect 50 complete episodes.

Sources: [examples/quickstart.py:57-63](), [docs/tutorials/1_train_bc.ipynb:92-101]()

### Step 3: Configure and Train Behavioral Cloning

Set up the BC algorithm and train on the expert transitions:

```python
from imitation.algorithms import bc

bc_trainer = bc.BC(
    observation_space=env.observation_space,
    action_space=env.action_space,
    demonstrations=transitions,
    rng=rng,
)

bc_trainer.train(n_epochs=1)
```

The `BC` class performs supervised learning to map observations to expert actions.

Sources: [examples/quickstart.py:66-72](), [examples/quickstart.py:89-90]()

### Step 4: Evaluate the Trained Policy

Compare performance before and after training:

```python
from stable_baselines3.common.evaluation import evaluate_policy

# Before training
reward_before, _ = evaluate_policy(bc_trainer.policy, env, 10)
print(f"Reward before training: {reward_before}")

# After training  
reward_after, _ = evaluate_policy(bc_trainer.policy, env, 10)
print(f"Reward after training: {reward_after}")
```

Successful training should show significant improvement in episode rewards.

Sources: [examples/quickstart.py:80-87](), [examples/quickstart.py:92-99]()

## Training Workflow Summary

| Step | Component | Key Classes/Functions | Purpose |
|------|-----------|----------------------|---------|
| 1 | Environment | `make_vec_env`, `RolloutInfoWrapper` | Vectorized environment setup |
| 2 | Expert | `load_policy` | Load pretrained expert from HuggingFace |
| 3 | Data Collection | `rollout.rollout`, `make_sample_until` | Generate expert trajectories |
| 4 | Data Processing | `rollout.flatten_trajectories` | Extract observation-action pairs |
| 5 | Training | `bc.BC`, `bc_trainer.train` | Supervised learning on demonstrations |
| 6 | Evaluation | `evaluate_policy` | Measure policy performance |

Sources: [examples/quickstart.py:1-100]()

## Next Steps

Once you have completed this basic workflow, explore more advanced algorithms and techniques:

### More Sophisticated Algorithms
- **DAgger**: Interactive learning with expert feedback - see [DAgger](#3.2)
- **GAIL**: Adversarial training with discriminator networks - see [Adversarial Methods](#3.3)  
- **AIRL**: Inverse reinforcement learning for reward recovery - see [Adversarial Methods](#3.3)

### Training Script Integration
- Use Sacred-based training scripts for systematic experiments - see [Training Scripts](#5.1)
- Run parallel experiments with Ray Tune integration - see [Parallel Execution](#5.2)

### Advanced Data Management
- Load demonstrations from files or custom sources - see [Demonstrations and Data Loading](#4.4)
- Implement custom serialization for policies and rewards - see [Serialization and Registry](#4.3)

Sources: [docs/tutorials/2_train_dagger.ipynb:1-128](), [docs/tutorials/3_train_gail.ipynb:1-231](), [docs/tutorials/4_train_airl.ipynb:1-189]()

---

# Page: Core Algorithms

# Core Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.cfg](setup.cfg)
- [src/imitation/algorithms/bc.py](src/imitation/algorithms/bc.py)

</details>



This document provides a comprehensive overview of the main imitation learning algorithms implemented in the library. It covers the algorithmic taxonomy, common interfaces, and how different approaches relate to each other within the codebase architecture.

For detailed implementation specifics of individual algorithms, see their dedicated pages: [Behavioral Cloning](#3.1), [DAgger](#3.2), [Adversarial Methods](#3.3), [Preference Comparisons](#3.4), and [Other Algorithms](#3.5). For information about the data structures these algorithms operate on, see [Data Types and Structures](#4.1).

## Algorithm Taxonomy

The library implements imitation learning algorithms across several distinct methodological categories, each addressing different aspects of learning from expert demonstrations.

```mermaid
graph TB
    subgraph "Supervised Learning Approaches"
        BC[BC<br/>"Behavioral Cloning"]
    end
    
    subgraph "Interactive Learning Approaches"  
        DAgger[DAgger<br/>"Dataset Aggregation"]
    end
    
    subgraph "Adversarial Approaches"
        GAIL[GAIL<br/>"Generative Adversarial<br/>Imitation Learning"]
        AIRL[AIRL<br/>"Adversarial Inverse<br/>Reinforcement Learning"]
    end
    
    subgraph "Preference-Based Approaches"
        PrefComp[PreferenceComparisons<br/>"Deep RL from<br/>Human Preferences"]
    end
    
    subgraph "Other Approaches"
        SQIL[SQIL<br/>"Soft Q Imitation Learning"]
        MCE[MCE_IRL<br/>"Maximum Causal Entropy<br/>Inverse RL"]
        Density[DensityAlgorithm<br/>"Density-Based Reward<br/>Modeling"]
    end
    
    subgraph "Action Space Support"
        Discrete["Discrete Actions<br/>✓ BC, DAgger, GAIL, AIRL<br/>✓ PrefComp, MCE, Density<br/>✓ SQIL"]
        Continuous["Continuous Actions<br/>✓ BC, DAgger, GAIL, AIRL<br/>✓ PrefComp, Density<br/>✗ MCE, SQIL"]
    end
    
    BC --> Discrete
    BC --> Continuous
    DAgger --> Discrete  
    DAgger --> Continuous
    GAIL --> Discrete
    GAIL --> Continuous
    AIRL --> Discrete
    AIRL --> Continuous
    PrefComp --> Discrete
    PrefComp --> Continuous
    SQIL --> Discrete
    MCE --> Discrete
    Density --> Discrete
    Density --> Continuous
```

**Algorithm Categories:**

| Category | Learning Paradigm | Key Characteristic | Algorithms |
|----------|------------------|-------------------|------------|
| Supervised | Direct mimicking | Learns from fixed expert demonstrations | BC |
| Interactive | Iterative refinement | Queries expert during training | DAgger |
| Adversarial | Game-theoretic | Uses discriminator to distinguish expert/learner | GAIL, AIRL |
| Preference-based | Human feedback | Learns from comparative judgments | PreferenceComparisons |
| Other | Various specialized approaches | Domain-specific techniques | SQIL, MCE IRL, Density |

*Sources: [README.md:11-20](), [src/imitation/algorithms/bc.py:1-5]()*

## Common Framework and Interfaces

All algorithms inherit from a shared base class hierarchy that provides consistent interfaces for demonstration handling, training, and policy management.

```mermaid
graph TB
    subgraph "Base Algorithm Framework"
        BaseAlgorithm[BaseAlgorithm<br/>"algo_base.py"]
        DemoAlgorithm[DemonstrationAlgorithm<br/>"algo_base.py"]
        AnyTransitions[AnyTransitions<br/>"Union of transition types"]
    end
    
    subgraph "Concrete Algorithm Implementations"
        BCImpl[BC<br/>"bc.py"]
        DAggerImpl[DAgger<br/>"dagger.py"] 
        GAILImpl[GAIL<br/>"train_adversarial.py"]
        AIRLImpl[AIRL<br/>"train_adversarial.py"]
        PrefImpl[PreferenceComparisons<br/>"preference_comparisons.py"]
        SQILImpl[SQIL<br/>"sqil.py"]
        DensityImpl[DensityAlgorithm<br/>"density.py"]
    end
    
    subgraph "Common Data Interface"
        Trajectories[Trajectories<br/>"types.py"]
        Transitions[Transitions<br/>"types.py"] 
        TransitionMapping[TransitionMapping<br/>"types.py"]
        DataLoader[make_data_loader<br/>"algo_base.py"]
    end
    
    subgraph "Policy Interface"
        ActorCriticPolicy[ActorCriticPolicy<br/>"stable_baselines3"]
        FeedForward32Policy[FeedForward32Policy<br/>"policies/base.py"]
    end
    
    BaseAlgorithm --> DemoAlgorithm
    DemoAlgorithm --> BCImpl
    DemoAlgorithm --> DAggerImpl
    BaseAlgorithm --> GAILImpl
    BaseAlgorithm --> AIRLImpl
    BaseAlgorithm --> PrefImpl
    BaseAlgorithm --> SQILImpl
    BaseAlgorithm --> DensityImpl
    
    AnyTransitions --> Trajectories
    AnyTransitions --> Transitions
    AnyTransitions --> TransitionMapping
    AnyTransitions --> DataLoader
    
    BCImpl --> ActorCriticPolicy
    DAggerImpl --> ActorCriticPolicy
    GAILImpl --> ActorCriticPolicy
    ActorCriticPolicy --> FeedForward32Policy
    
    DataLoader --> BCImpl
    DataLoader --> DAggerImpl
```

**Core Interface Methods:**

| Method | Purpose | Required By |
|--------|---------|-------------|
| `set_demonstrations()` | Load expert data | All demonstration-based algorithms |
| `train()` | Execute training loop | All algorithms |  
| `policy` property | Access trained policy | All algorithms |
| `__init__()` | Algorithm configuration | All algorithms |

*Sources: [src/imitation/algorithms/bc.py:268-374](), [src/imitation/algorithms/bc.py:375-380]()*

## Algorithm-to-Code Entity Mapping

This diagram shows the precise mapping between algorithm names and their implementation locations in the codebase.

```mermaid
graph LR
    subgraph "Algorithm Classes"
        BC_class["BC<br/>class"]
        DAgger_class["DAgger<br/>class"] 
        GAIL_class["GAIL<br/>class"]
        AIRL_class["AIRL<br/>class"]
        PreferenceComparisons_class["PreferenceComparisons<br/>class"]
        SQIL_class["SQIL<br/>class"]
        MCE_IRL_class["MCE_IRL<br/>class"]
        DensityAlgorithm_class["DensityAlgorithm<br/>class"]
    end
    
    subgraph "Source Files"
        bc_py["src/imitation/algorithms/<br/>bc.py"]
        dagger_py["src/imitation/algorithms/<br/>dagger.py"]
        adversarial_py["src/imitation/algorithms/<br/>adversarial/<br/>gail.py & airl.py"]
        pref_py["src/imitation/algorithms/<br/>preference_comparisons.py"]
        sqil_py["src/imitation/algorithms/<br/>sqil.py"]
        mce_py["src/imitation/algorithms/<br/>mce_irl.py"]
        density_py["src/imitation/algorithms/<br/>density.py"]
    end
    
    subgraph "Training Scripts"
        train_imitation["train_imitation.py<br/>BC, DAgger, SQIL"]
        train_adversarial["train_adversarial.py<br/>GAIL, AIRL"]
        train_preference["train_preference_comparisons.py<br/>PreferenceComparisons"]
        train_density["train_density.py<br/>DensityAlgorithm"]
    end
    
    BC_class --> bc_py
    DAgger_class --> dagger_py
    GAIL_class --> adversarial_py
    AIRL_class --> adversarial_py
    PreferenceComparisons_class --> pref_py
    SQIL_class --> sqil_py
    MCE_IRL_class --> mce_py
    DensityAlgorithm_class --> density_py
    
    BC_class --> train_imitation
    DAgger_class --> train_imitation  
    SQIL_class --> train_imitation
    GAIL_class --> train_adversarial
    AIRL_class --> train_adversarial
    PreferenceComparisons_class --> train_preference
    DensityAlgorithm_class --> train_density
```

**Module Organization:**

| Algorithm | Main Class | Module Path | Training Script |
|-----------|------------|-------------|-----------------|
| Behavioral Cloning | `BC` | `src/imitation/algorithms/bc.py` | `train_imitation.py` |
| DAgger | `DAgger` | `src/imitation/algorithms/dagger.py` | `train_imitation.py` |
| GAIL | `GAIL` | `src/imitation/algorithms/adversarial/gail.py` | `train_adversarial.py` |
| AIRL | `AIRL` | `src/imitation/algorithms/adversarial/airl.py` | `train_adversarial.py` |
| Preference Comparisons | `PreferenceComparisons` | `src/imitation/algorithms/preference_comparisons.py` | `train_preference_comparisons.py` |
| SQIL | `SQIL` | `src/imitation/algorithms/sqil.py` | `train_imitation.py` |
| MCE IRL | `MCE_IRL` | `src/imitation/algorithms/mce_irl.py` | Custom scripts |
| Density | `DensityAlgorithm` | `src/imitation/algorithms/density.py` | Notebook tutorials |

*Sources: [README.md:11-20]()*

## Data Flow Through Algorithms  

Different algorithm categories process expert demonstrations and environmental interactions through distinct computational patterns.

```mermaid
graph TD
    subgraph "Expert Data Sources"
        ExpertTrajectories["Expert Trajectories<br/>(.npz files, HuggingFace)"]
        ExpertPolicy["Expert Policy<br/>(for rollout generation)"]
        UserPreferences["User Preferences<br/>(comparative judgments)"]
    end
    
    subgraph "Data Processing Pipeline"
        AnyTransitions["AnyTransitions<br/>(algo_base.py)"]
        DataLoader["make_data_loader<br/>(algo_base.py)"]
        TransitionMapping["TransitionMapping<br/>(batched data)"]
    end
    
    subgraph "Supervised Learning Path"
        BC_train["BC.train()<br/>(bc.py)"]
        BehaviorCloningLossCalculator["BehaviorCloningLossCalculator<br/>(bc.py)"]
        BCTrainingMetrics["BCTrainingMetrics<br/>(loss components)"]
    end
    
    subgraph "Interactive Learning Path"
        DAgger_train["DAgger.train()<br/>(dagger.py)"]
        RolloutCollection["rollout.generate_trajectories<br/>(rollout.py)"]
        DatasetAggregation["Dataset Aggregation<br/>(β-schedule mixing)"]
    end
    
    subgraph "Adversarial Learning Path"
        AdversarialTrainer["AdversarialTrainer<br/>(train_adversarial.py)"]
        Discriminator["RewardNet<br/>(reward network)"]
        GeneratorUpdate["Policy Update<br/>(RL algorithm)"]
    end
    
    subgraph "Preference Learning Path"
        PreferenceComparisons_train["PreferenceComparisons.train()<br/>(preference_comparisons.py)"]
        TrajectoryPairs["Trajectory Pairs<br/>(for comparison)"]
        RewardLearning["Reward Learning<br/>(from preferences)"]
    end
    
    ExpertTrajectories --> AnyTransitions
    ExpertPolicy --> RolloutCollection
    UserPreferences --> TrajectoryPairs
    
    AnyTransitions --> DataLoader
    DataLoader --> TransitionMapping
    
    TransitionMapping --> BC_train
    TransitionMapping --> DAgger_train
    TransitionMapping --> AdversarialTrainer
    
    BC_train --> BehaviorCloningLossCalculator
    BehaviorCloningLossCalculator --> BCTrainingMetrics
    
    DAgger_train --> RolloutCollection
    RolloutCollection --> DatasetAggregation
    
    AdversarialTrainer --> Discriminator
    Discriminator --> GeneratorUpdate
    
    TrajectoryPairs --> PreferenceComparisons_train
    PreferenceComparisons_train --> RewardLearning
```

**Processing Patterns:**

| Algorithm Type | Data Input | Key Processing Step | Output |
|---------------|------------|-------------------|---------|
| Supervised (BC) | Fixed demonstrations | Direct policy optimization via supervised loss | Trained policy |
| Interactive (DAgger) | Initial demos + online rollouts | Iterative dataset aggregation with β-mixing | Trained policy |
| Adversarial (GAIL/AIRL) | Fixed demonstrations | Discriminator-generator training loop | Policy + reward function |
| Preference-based | Trajectory comparisons | Reward learning from preference feedback | Reward function + policy |

*Sources: [src/imitation/algorithms/bc.py:381-511](), [src/imitation/algorithms/bc.py:94-156]()*

## Training Configuration and Sacred Integration

All algorithms integrate with the Sacred experiment framework for reproducible configuration management and logging.

```mermaid
graph TB
    subgraph "Sacred Configuration System"
        ConfigIngredients["Sacred Ingredients<br/>(environment, rl, demonstrations)"]
        ScriptConfig["Script Configuration<br/>(train_*.py files)"]
        LoggingConfig["Logging Configuration<br/>(TensorBoard, file output)"]
    end
    
    subgraph "Algorithm Instantiation"
        AlgorithmFactory["Algorithm Factory<br/>(based on script selection)"]
        ParameterInjection["Parameter Injection<br/>(from Sacred config)"]
        LoggerSetup["Custom Logger Setup<br/>(HierarchicalLogger)"]
    end
    
    subgraph "Training Execution"
        TrainingLoop["Training Loop<br/>(algorithm.train())"]
        MetricsLogging["Metrics Logging<br/>(algorithm-specific)"]
        ModelSerialization["Model Serialization<br/>(policy saving)"]
    end
    
    ConfigIngredients --> ScriptConfig
    ScriptConfig --> AlgorithmFactory
    AlgorithmFactory --> ParameterInjection
    ParameterInjection --> LoggerSetup
    LoggerSetup --> TrainingLoop
    TrainingLoop --> MetricsLogging
    MetricsLogging --> ModelSerialization
    LoggingConfig --> MetricsLogging
```

**Configuration Flow:**

1. **Sacred Ingredients** define reusable configuration components
2. **Training Scripts** compose ingredients for specific algorithm combinations  
3. **Algorithm Classes** receive configuration through constructor parameters
4. **Training Methods** execute with logging and serialization integrated

*Sources: [src/imitation/algorithms/bc.py:274-369]()*

The algorithms implemented in this library provide a comprehensive toolkit for imitation learning across different paradigms and use cases. Each algorithm addresses specific challenges in learning from demonstrations, from simple supervised mimicking to complex adversarial and preference-based approaches.

---

# Page: Behavioral Cloning

# Behavioral Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/1_train_bc.ipynb](docs/tutorials/1_train_bc.ipynb)
- [docs/tutorials/2_train_dagger.ipynb](docs/tutorials/2_train_dagger.ipynb)
- [docs/tutorials/3_train_gail.ipynb](docs/tutorials/3_train_gail.ipynb)
- [docs/tutorials/4_train_airl.ipynb](docs/tutorials/4_train_airl.ipynb)
- [docs/tutorials/7_train_density.ipynb](docs/tutorials/7_train_density.ipynb)
- [docs/tutorials/9_compare_baselines.ipynb](docs/tutorials/9_compare_baselines.ipynb)
- [src/imitation/algorithms/bc.py](src/imitation/algorithms/bc.py)

</details>



Behavioral Cloning (BC) is the most fundamental imitation learning algorithm implemented in this library. It recovers policies through supervised learning on expert observation-action pairs, treating imitation learning as a standard supervised learning problem. This document covers the BC implementation, training process, configuration options, and integration patterns within the broader imitation learning framework.

For information about interactive imitation learning approaches, see [DAgger (Dataset Aggregation)](#3.2). For adversarial approaches to imitation learning, see [Adversarial Methods (GAIL & AIRL)](#3.3).

## Core Architecture

The BC implementation centers around the `BC` class and several supporting components that handle loss computation, data iteration, logging, and evaluation.

### Main Components

```mermaid
classDiagram
    class BC {
        +policy: ActorCriticPolicy
        +loss_calculator: BehaviorCloningLossCalculator
        +optimizer: torch.optim.Optimizer
        +train(n_epochs, n_batches, ...)
        +set_demonstrations(demonstrations)
    }
    
    class BehaviorCloningLossCalculator {
        +ent_weight: float
        +l2_weight: float
        +__call__(policy, obs, acts): BCTrainingMetrics
    }
    
    class BCTrainingMetrics {
        +neglogp: Tensor
        +entropy: Tensor
        +ent_loss: Tensor
        +prob_true_act: Tensor
        +l2_norm: Tensor
        +l2_loss: Tensor
        +loss: Tensor
    }
    
    class BatchIteratorWithEpochEndCallback {
        +batch_loader: Iterable
        +n_epochs: int
        +n_batches: int
        +on_epoch_end: Callable
        +__iter__(): Iterator
    }
    
    class BCLogger {
        +log_batch(batch_num, batch_size, ...)
        +log_epoch(epoch_number)
        +reset_tensorboard_steps()
    }
    
    class RolloutStatsComputer {
        +venv: VecEnv
        +n_episodes: int
        +__call__(policy, rng): Mapping
    }
    
    BC --> BehaviorCloningLossCalculator
    BC --> BCLogger
    BehaviorCloningLossCalculator --> BCTrainingMetrics
    BC ..> BatchIteratorWithEpochEndCallback
    BC ..> RolloutStatsComputer
```

**Sources:** [src/imitation/algorithms/bc.py:268-511]()

### Loss Computation Architecture

The loss computation system separates concerns between loss calculation and metrics tracking:

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `BehaviorCloningLossCalculator` | Computes supervised learning loss | `ent_weight`, `l2_weight` |
| `BCTrainingMetrics` | Contains all loss components | `neglogp`, `entropy`, `l2_loss` |
| Policy evaluation | Computes log probabilities and entropy | Via `policy.evaluate_actions()` |

The total loss combines three components:
- Negative log probability: `-log_prob`
- Entropy regularization: `-ent_weight * entropy` 
- L2 regularization: `l2_weight * l2_norm`

**Sources:** [src/imitation/algorithms/bc.py:94-157]()

## Training Process Flow

The BC training process follows a structured pipeline from data loading through optimization steps:

```mermaid
flowchart TD
    demos["Demonstrations\n(AnyTransitions)"] --> data_loader["make_data_loader\n(minibatch_size)"]
    data_loader --> batch_iter["BatchIteratorWithEpochEndCallback\n(n_epochs, n_batches)"]
    
    batch_iter --> enumerate_fn["enumerate_batches\n(batch stats)"]
    enumerate_fn --> process["Training Loop"]
    
    process --> obs_acts["Extract obs, acts\nfrom batch"]
    obs_acts --> loss_calc["BehaviorCloningLossCalculator\n.__call__(policy, obs, acts)"]
    loss_calc --> metrics["BCTrainingMetrics\n(loss components)"]
    
    metrics --> backward["loss.backward()\naccumulate gradients"]
    backward --> step_check{"Batch complete?"}
    step_check -->|Yes| optimizer_step["optimizer.step()\noptimizer.zero_grad()"]
    step_check -->|No| process
    
    optimizer_step --> log_check{"Log interval?"}
    log_check -->|Yes| rollout_eval["RolloutStatsComputer\n(policy evaluation)"]
    log_check -->|No| epoch_check
    
    rollout_eval --> bc_logger["BCLogger.log_batch\n(metrics + rollout stats)"]
    bc_logger --> epoch_check{"Epoch complete?"}
    
    epoch_check -->|Yes| epoch_callback["on_epoch_end callback"]
    epoch_check -->|No| process
    epoch_callback --> done_check{"Training complete?"}
    done_check -->|No| process
    done_check -->|Yes| done["Training Complete"]
```

**Sources:** [src/imitation/algorithms/bc.py:381-511](), [src/imitation/algorithms/bc.py:159-168]()

### Batch Processing Details

The training system supports flexible batch processing with gradient accumulation:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `batch_size` | Number of samples per optimization step | 32 |
| `minibatch_size` | Size of forward pass batches | `batch_size` |
| `n_epochs` | Complete passes through data | Required (XOR with `n_batches`) |
| `n_batches` | Total batches to process | Required (XOR with `n_epochs`) |

The system accumulates gradients across minibatches until reaching `batch_size` samples, then performs an optimization step.

**Sources:** [src/imitation/algorithms/bc.py:274-330](), [src/imitation/algorithms/bc.py:443-511]()

## Configuration and Usage Patterns

### Basic Usage Example

The simplest BC setup requires only observation/action spaces and demonstrations:

```python
bc_trainer = bc.BC(
    observation_space=env.observation_space,
    action_space=env.action_space,
    demonstrations=transitions,
    rng=rng,
)
bc_trainer.train(n_epochs=1)
```

**Sources:** [docs/tutorials/1_train_bc.ipynb:134-146]()

### Advanced Configuration Options

The `BC` class supports extensive customization through its constructor parameters:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `policy` | `ActorCriticPolicy` | Neural network policy | `FeedForward32Policy` |
| `batch_size` | `int` | Samples per optimization step | 32 |
| `minibatch_size` | `int` | Forward pass batch size | `batch_size` |
| `optimizer_cls` | `Type[Optimizer]` | Optimizer class | `Adam` |
| `optimizer_kwargs` | `Mapping` | Optimizer parameters | `{}` |
| `ent_weight` | `float` | Entropy regularization weight | 1e-3 |
| `l2_weight` | `float` | L2 regularization weight | 0.0 |
| `device` | `str/device` | Computation device | "auto" |

**Sources:** [src/imitation/algorithms/bc.py:274-369]()

### Policy Architecture Selection

BC automatically selects appropriate feature extractors based on observation space:

```python
if isinstance(observation_space, gym.spaces.Dict):
    extractor = torch_layers.CombinedExtractor
else:
    extractor = torch_layers.FlattenExtractor
```

**Sources:** [src/imitation/algorithms/bc.py:342-354]()

## Data Integration and Preprocessing

### Demonstration Data Flow

BC integrates with the library's data management system through standardized interfaces:

```mermaid
flowchart LR
    subgraph input_types["Input Types"]
        trajs["Trajectories\n(Sequence)"]
        trans["TransitionsMinimal"]
        batches["Iterable[TransitionMapping]"]
    end
    
    subgraph processing["Data Processing"]
        make_loader["algo_base.make_data_loader\n(minibatch_size)"]
        batch_iter["BatchIteratorWithEpochEndCallback"]
    end
    
    subgraph training["Training Loop"]
        extract["Extract obs, acts"]
        tensor_conv["types.map_maybe_dict\n+ util.safe_to_tensor"]
        loss_comp["Loss Computation"]
    end
    
    trajs --> make_loader
    trans --> make_loader
    batches --> make_loader
    
    make_loader --> batch_iter
    batch_iter --> extract
    extract --> tensor_conv
    tensor_conv --> loss_comp
```

**Sources:** [src/imitation/algorithms/bc.py:375-380](), [src/imitation/algorithms/bc.py:488-495]()

### Tensor Processing Pipeline

The system handles diverse observation formats through a unified tensor conversion pipeline:

```python
obs_tensor = types.map_maybe_dict(
    lambda x: util.safe_to_tensor(x, device=self.policy.device),
    types.maybe_unwrap_dictobs(batch["obs"]),
)
acts = util.safe_to_tensor(batch["acts"], device=self.policy.device)
```

This handles both regular `np.ndarray` observations and `DictObs` observation spaces consistently.

**Sources:** [src/imitation/algorithms/bc.py:488-494]()

## Evaluation and Monitoring

### Logging Infrastructure

BC provides comprehensive logging through the `BCLogger` class:

```mermaid
flowchart TD
    training_metrics["BCTrainingMetrics\n(loss components)"] --> bc_logger["BCLogger"]
    rollout_stats["RolloutStatsComputer\n(policy evaluation)"] --> bc_logger
    batch_info["Batch Info\n(size, epoch, samples)"] --> bc_logger
    
    bc_logger --> hierarchical["HierarchicalLogger\n.record()"]
    hierarchical --> tensorboard["TensorBoard\n.dump(step)"]
    
    subgraph logged_metrics["Logged Metrics"]
        bc_metrics["bc/loss\nbc/entropy\nbc/l2_norm"]
        rollout_metrics["rollout/return\nrollout/length"]
        batch_metrics["batch_size\nbc/samples_so_far"]
    end
    
    hierarchical --> bc_metrics
    hierarchical --> rollout_metrics  
    hierarchical --> batch_metrics
```

**Sources:** [src/imitation/algorithms/bc.py:204-248]()

### Performance Evaluation

BC supports optional rollout-based evaluation during training:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `log_rollouts_venv` | Environment for evaluation rollouts | `None` |
| `log_rollouts_n_episodes` | Episodes per evaluation | 5 |
| `log_interval` | Batches between evaluations | 500 |

When enabled, the `RolloutStatsComputer` generates policy rollouts and computes performance statistics.

**Sources:** [src/imitation/algorithms/bc.py:170-202](), [src/imitation/algorithms/bc.py:427-430]()

## Integration with Training Scripts

BC integrates with the library's Sacred-based training infrastructure through standardized interfaces:

### Training Script Usage

The main training script supports BC through the imitation algorithm registry:

```python
# Via train_imitation.py with algorithm="bc"
bc_trainer = BC(
    observation_space=venv.observation_space,
    action_space=venv.action_space,
    demonstrations=demonstrations,
    # ... other config from Sacred ingredients
)
```

### Policy Serialization

BC policies can be saved and loaded using the standard serialization system:

```python
# Save policy
th.save(bc_trainer.policy, policy_path)

# Load policy  
policy = reconstruct_policy(policy_path, device="auto")
```

**Sources:** [src/imitation/algorithms/bc.py:250-266]()

The `reconstruct_policy` function handles device placement and type validation for loaded policies.

---

# Page: DAgger (Dataset Aggregation)

# DAgger (Dataset Aggregation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/imitation/algorithms/dagger.py](src/imitation/algorithms/dagger.py)
- [src/imitation/scripts/ingredients/rl.py](src/imitation/scripts/ingredients/rl.py)
- [src/imitation/scripts/ingredients/sqil.py](src/imitation/scripts/ingredients/sqil.py)
- [tests/algorithms/test_bc.py](tests/algorithms/test_bc.py)
- [tests/algorithms/test_dagger.py](tests/algorithms/test_dagger.py)
- [tests/algorithms/test_density_baselines.py](tests/algorithms/test_density_baselines.py)

</details>



DAgger is an interactive imitation learning algorithm that iteratively improves a behavioral cloning policy by collecting demonstrations that mix expert and learned policy actions. This document covers the implementation details, core components, and training workflow of the DAgger algorithm in the imitation library.

For information about basic behavioral cloning without interactive data collection, see [Behavioral Cloning](#3.1). For adversarial imitation learning methods, see [Adversarial Methods (GAIL & AIRL)](#3.3).

## Overview and Core Concepts

DAgger addresses the distribution shift problem in behavioral cloning by iteratively collecting new demonstrations while gradually transitioning from expert actions to learned policy actions. The algorithm operates in discrete "rounds" where each round consists of data collection followed by policy training.

### Key Concepts

**Beta Scheduling**: The core mechanism controlling the interpolation between expert and learned policy actions. Beta (β) represents the probability of using expert actions at each timestep, typically decreasing over training rounds.

**Interactive Data Collection**: Unlike standard BC which trains on fixed expert data, DAgger continuously collects new demonstrations using a mixture of expert and current policy actions.

**Round-based Training**: Training proceeds in discrete rounds, with each round collecting fresh demonstrations followed by BC training on all accumulated data.

Sources: [src/imitation/algorithms/dagger.py:1-7]()

## Architecture and Components

### Class Hierarchy

```mermaid
graph TB
    BaseAlgorithm["BaseImitationAlgorithm<br/>base.BaseImitationAlgorithm"]
    DAggerTrainer["DAggerTrainer<br/>Main training class"]
    SimpleDAggerTrainer["SimpleDAggerTrainer<br/>Synthetic feedback variant"]
    
    BetaSchedule["BetaSchedule<br/>Abstract schedule interface"]
    LinearBeta["LinearBetaSchedule<br/>Linear decay schedule"]
    ExponentialBeta["ExponentialBetaSchedule<br/>Exponential decay schedule"]
    
    VecEnvWrapper["VecEnvWrapper<br/>stable_baselines3.common.vec_env"]
    InteractiveCollector["InteractiveTrajectoryCollector<br/>Data collection wrapper"]
    
    BC["BC<br/>bc.BC<br/>Underlying BC trainer"]
    
    BaseAlgorithm --> DAggerTrainer
    DAggerTrainer --> SimpleDAggerTrainer
    
    BetaSchedule --> LinearBeta
    BetaSchedule --> ExponentialBeta
    
    VecEnvWrapper --> InteractiveCollector
    
    DAggerTrainer --> BC
    DAggerTrainer --> BetaSchedule
    DAggerTrainer --> InteractiveCollector
```

Sources: [src/imitation/algorithms/dagger.py:28-97](), [src/imitation/algorithms/dagger.py:294-323](), [src/imitation/algorithms/dagger.py:552-614]()

### Core Components

| Component | Class | Purpose |
|-----------|-------|---------|
| **Main Trainer** | `DAggerTrainer` | Orchestrates rounds, manages checkpoints, coordinates BC training |
| **Simple Trainer** | `SimpleDAggerTrainer` | Higher-level interface for automated training with synthetic experts |
| **Data Collector** | `InteractiveTrajectoryCollector` | VecEnv wrapper that interpolates expert/robot actions during rollout |
| **Beta Scheduler** | `LinearBetaSchedule`, `ExponentialBetaSchedule` | Controls interpolation probability over training rounds |
| **BC Engine** | `bc.BC` | Underlying behavioral cloning trainer used in each round |

## Training Workflow

### DAgger Training Loop

```mermaid
graph TB
    Start["Training Start"]
    CreateCollector["create_trajectory_collector()<br/>Creates InteractiveTrajectoryCollector<br/>with current beta value"]
    CollectData["Data Collection Phase<br/>Expert provides actions<br/>β chance of expert action<br/>(1-β) chance of robot action"]
    SaveDemos["save demonstrations<br/>to round directory<br/>scratch_dir/demos/round-XXX/"]
    LoadDemos["_try_load_demos()<br/>Load all demos from<br/>current and previous rounds"]
    TrainBC["BC Training Phase<br/>bc_trainer.train()<br/>on accumulated dataset"]
    UpdateRound["Increment round_num<br/>Update beta schedule"]
    CheckDone{"Training<br/>Complete?"}
    End["Training End"]
    
    Start --> CreateCollector
    CreateCollector --> CollectData
    CollectData --> SaveDemos
    SaveDemos --> LoadDemos
    LoadDemos --> TrainBC
    TrainBC --> UpdateRound
    UpdateRound --> CheckDone
    CheckDone -->|No| CreateCollector
    CheckDone -->|Yes| End
```

Sources: [src/imitation/algorithms/dagger.py:455-497](), [src/imitation/algorithms/dagger.py:615-694]()

### Interactive Data Collection Process

The `InteractiveTrajectoryCollector` implements the core DAgger data collection mechanism:

```mermaid
graph LR
    ExpertAction["Expert provides<br/>intended action"]
    BetaSample["Sample random<br/>value ~ U(0,1)"]
    BetaCheck{"Random value<br/>< β?"}
    UseExpert["Execute expert action<br/>in environment"]
    GetRobot["get_robot_acts()<br/>Query current policy"]
    UseRobot["Execute robot action<br/>in environment"]
    SaveExpert["Always save expert action<br/>to demonstration file"]
    
    ExpertAction --> BetaSample
    BetaSample --> BetaCheck
    BetaCheck -->|Yes| UseExpert
    BetaCheck -->|No| GetRobot
    GetRobot --> UseRobot
    UseExpert --> SaveExpert
    UseRobot --> SaveExpert
```

**Key Implementation Details:**
- Expert actions are always saved regardless of which action is executed
- Robot action sampling uses `get_robot_acts()` callback to query current policy  
- Beta probability is applied independently for each environment in vectorized settings
- Demonstrations are saved as `TrajectoryWithRew` objects with expert actions

Sources: [src/imitation/algorithms/dagger.py:151-288](), [src/imitation/algorithms/dagger.py:232-262]()

## Beta Scheduling

Beta scheduling controls the transition from expert-dominated to policy-dominated data collection:

### Linear Beta Schedule

```python
# LinearBetaSchedule implementation
beta = max(0, min(1, (rampdown_rounds - round_num) / rampdown_rounds))
```

- Linearly decreases from 1.0 to 0.0 over `rampdown_rounds`
- Default schedule in `DAggerTrainer` uses 15 rampdown rounds

### Exponential Beta Schedule

```python  
# ExponentialBetaSchedule implementation
beta = decay_probability ** round_num
```

- Exponentially decreases based on `decay_probability` parameter
- Faster initial decay, slower convergence to zero

Sources: [src/imitation/algorithms/dagger.py:45-96]()

## Directory Structure and Persistence

DAgger maintains organized storage for checkpoints and demonstrations:

```
scratch-dir/
├── checkpoint-001.pt          # Round-specific trainer checkpoints
├── checkpoint-002.pt
├── checkpoint-latest.pt       # Latest trainer state
├── policy-001.pt             # Round-specific policy checkpoints  
├── policy-latest.pt          # Latest policy state
└── demos/                    # Demonstration storage
    ├── round-000/
    │   ├── dagger-demo-0-{uuid}.npz
    │   └── dagger-demo-1-{uuid}.npz
    ├── round-001/
    │   └── dagger-demo-0-{uuid}.npz
    └── round-002/
        └── ...
```

**Checkpoint Management:**
- `save_trainer()` creates both trainer and policy checkpoints
- `reconstruct_trainer()` loads trainer state from checkpoints
- Demonstrations use UUID-based filenames to avoid collisions

Sources: [src/imitation/algorithms/dagger.py:518-549](), [src/imitation/algorithms/dagger.py:99-128](), [src/imitation/algorithms/dagger.py:130-148]()

## Usage Patterns

### Low-Level API (DAggerTrainer)

```python
# Manual round-by-round training
trainer = DAggerTrainer(
    venv=venv,
    scratch_dir=scratch_dir,
    bc_trainer=bc_trainer,
    beta_schedule=LinearBetaSchedule(15),
    rng=rng
)

# Training loop
for round_num in range(max_rounds):
    # Collect demonstrations
    collector = trainer.create_trajectory_collector()
    # ... run expert with collector ...
    
    # Train on accumulated data
    trainer.extend_and_update()
```

### High-Level API (SimpleDAggerTrainer)

```python  
# Automated training with synthetic expert
trainer = SimpleDAggerTrainer(
    venv=venv,
    scratch_dir=scratch_dir,
    expert_policy=expert_policy,
    bc_trainer=bc_trainer,
    rng=rng
)

# Single method call for full training
trainer.train(
    total_timesteps=100000,
    rollout_round_min_episodes=10,
    bc_train_kwargs=dict(n_epochs=4)
)
```

**SimpleDAggerTrainer Features:**
- Automatic expert action generation using `expert_policy`
- Built-in round management and stopping criteria
- Integration with rollout generation utilities
- Optional initial expert trajectories support

Sources: [tests/algorithms/test_dagger.py:192-221](), [tests/algorithms/test_dagger.py:224-249](), [src/imitation/algorithms/dagger.py:615-694]()

## Integration Points

### Behavioral Cloning Integration

DAgger wraps a standard `BC` trainer and delegates policy updates:

- Uses `bc.BC` for all policy training
- Shares logger between DAgger and BC components  
- Supports all BC configuration options (batch size, network architecture, etc.)
- BC trainer operates on accumulated `Transitions` from all rounds

### Environment Integration

- Compatible with any `VecEnv`-based environment
- `InteractiveTrajectoryCollector` wraps environments transparently
- Supports both continuous and discrete action spaces
- Handles vectorized environments with per-environment beta sampling

Sources: [src/imitation/algorithms/dagger.py:329-370](), [src/imitation/algorithms/dagger.py:364-370]()

---

# Page: Adversarial Methods (GAIL & AIRL)

# Adversarial Methods (GAIL & AIRL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/imitation/algorithms/adversarial/airl.py](src/imitation/algorithms/adversarial/airl.py)
- [src/imitation/algorithms/adversarial/common.py](src/imitation/algorithms/adversarial/common.py)
- [src/imitation/algorithms/adversarial/gail.py](src/imitation/algorithms/adversarial/gail.py)
- [src/imitation/scripts/config/eval_policy.py](src/imitation/scripts/config/eval_policy.py)
- [src/imitation/scripts/config/train_adversarial.py](src/imitation/scripts/config/train_adversarial.py)
- [src/imitation/scripts/eval_policy.py](src/imitation/scripts/eval_policy.py)
- [src/imitation/scripts/train_adversarial.py](src/imitation/scripts/train_adversarial.py)
- [src/imitation/util/util.py](src/imitation/util/util.py)
- [tests/algorithms/test_adversarial.py](tests/algorithms/test_adversarial.py)

</details>



This page covers the adversarial imitation learning algorithms implemented in the library: Generative Adversarial Imitation Learning (GAIL) and Adversarial Inverse Reinforcement Learning (AIRL). These methods learn policies by training a discriminator to distinguish between expert demonstrations and generated trajectories, while simultaneously training a generator policy to fool the discriminator.

For information about other imitation learning algorithms like Behavioral Cloning, see [Behavioral Cloning](#3.1). For preference-based methods, see [Preference Comparisons](#3.4).

## Algorithm Overview

Both GAIL and AIRL use an adversarial training framework where a generator policy competes against a discriminator network. The key difference lies in how they compute discriminator outputs and handle reward signals:

- **GAIL**: Uses raw discriminator logits transformed through a log-sigmoid operation
- **AIRL**: Incorporates policy action probabilities to recover reward functions that generalize beyond the training policy

## Core Architecture

The adversarial methods share a common base class `AdversarialTrainer` with algorithm-specific implementations in `GAIL` and `AIRL` classes.

### Class Hierarchy

```mermaid
classDiagram
    class AdversarialTrainer {
        +train(total_timesteps, callback)
        +train_gen(total_timesteps, learn_kwargs)
        +train_disc(expert_samples, gen_samples)
        +logits_expert_is_high()* 
        +reward_train* RewardNet
        +reward_test* RewardNet
        +policy BasePolicy
        +venv VecEnv
        +gen_algo BaseAlgorithm
        +_reward_net RewardNet
    }
    
    class GAIL {
        +logits_expert_is_high()
        +reward_train RewardNetFromDiscriminatorLogit
        +reward_test RewardNetFromDiscriminatorLogit
        +_processed_reward RewardNetFromDiscriminatorLogit
    }
    
    class AIRL {
        +logits_expert_is_high()
        +reward_train RewardNet
        +reward_test RewardNet
    }
    
    class RewardNetFromDiscriminatorLogit {
        +forward(state, action, next_state, done)
        +base RewardNet
    }
    
    AdversarialTrainer <|-- GAIL
    AdversarialTrainer <|-- AIRL
    GAIL *-- RewardNetFromDiscriminatorLogit
```

Sources: [src/imitation/algorithms/adversarial/common.py:95-633](), [src/imitation/algorithms/adversarial/gail.py:86-169](), [src/imitation/algorithms/adversarial/airl.py:15-133]()

### Training Script Integration

The training scripts provide a unified interface for both algorithms through Sacred configuration management:

```mermaid
flowchart TB
    TrainScript["train_adversarial.py"] --> TrainFunc["train_adversarial()"]
    TrainFunc --> GAILCmd["@command gail()"]
    TrainFunc --> AIRLCmd["@command airl()"]
    
    GAILCmd --> GAILClass["gail_algo.GAIL"]
    AIRLCmd --> AIRLClass["airl_algo.AIRL"]
    
    Config["train_adversarial_ex"] --> TrainFunc
    Config --> Ingredients["Sacred Ingredients"]
    
    Ingredients --> DemoIngredient["demonstrations_ingredient"]
    Ingredients --> RewardIngredient["reward_ingredient"] 
    Ingredients --> RLIngredient["rl_ingredient"]
    Ingredients --> EnvIngredient["environment_ingredient"]
    
    GAILClass --> Trainer["AdversarialTrainer instance"]
    AIRLClass --> Trainer
```

Sources: [src/imitation/scripts/train_adversarial.py:174-181](), [src/imitation/scripts/config/train_adversarial.py:16-27]()

## Training Process

The adversarial training alternates between generator and discriminator updates in a multi-round process.

### Training Loop Architecture

```mermaid
flowchart TD
    Start["train(total_timesteps)"] --> CalcRounds["n_rounds = total_timesteps / gen_train_timesteps"]
    CalcRounds --> RoundLoop["for round in range(n_rounds)"]
    
    RoundLoop --> TrainGen["train_gen(gen_train_timesteps)"]
    TrainGen --> GenLearn["gen_algo.learn()"]
    GenLearn --> PopBuffer["Pop trajectories from BufferingWrapper"]
    PopBuffer --> StoreBuffer["Store in gen_replay_buffer"]
    
    StoreBuffer --> DiscLoop["for i in range(n_disc_updates_per_round)"]
    DiscLoop --> TrainDisc["train_disc()"]
    
    TrainDisc --> MakeBatches["_make_disc_train_batches()"]
    MakeBatches --> GetExpert["_next_expert_batch()"]
    MakeBatches --> SampleGen["gen_replay_buffer.sample()"]
    
    GetExpert --> ConcatData["Concatenate expert + gen samples"]
    SampleGen --> ConcatData
    ConcatData --> ComputeLogits["logits_expert_is_high()"]
    ComputeLogits --> CalcLoss["F.binary_cross_entropy_with_logits()"]
    CalcLoss --> BackProp["loss.backward() + optimizer.step()"]
    
    BackProp --> DiscLoop
    DiscLoop --> Callback["callback(round)"]
    Callback --> RoundLoop
```

Sources: [src/imitation/algorithms/adversarial/common.py:427-462](), [src/imitation/algorithms/adversarial/common.py:391-425](), [src/imitation/algorithms/adversarial/common.py:317-389]()

### Discriminator Training Details

The discriminator training process involves several key steps for preparing and processing training batches:

| Step | Description | Implementation |
|------|-------------|----------------|
| **Batch Construction** | Combines expert demonstrations with generated samples | `_make_disc_train_batches()` |
| **Label Assignment** | Expert samples → 1, Generator samples → 0 | `labels_expert_is_one` array |
| **Policy Evaluation** | Computes log action probabilities for generator samples | `_get_log_policy_act_prob()` |
| **Logit Computation** | Algorithm-specific discriminator output | `logits_expert_is_high()` |
| **Loss Calculation** | Binary cross-entropy with logits | `F.binary_cross_entropy_with_logits()` |

Sources: [src/imitation/algorithms/adversarial/common.py:521-632](), [src/imitation/algorithms/adversarial/common.py:476-519]()

## Configuration System

The configuration system uses Sacred ingredients to manage complex hyperparameter setups across different environments and algorithms.

### Configuration Architecture

```mermaid
graph TB
    MainConfig["train_adversarial_ex"] --> LoggingConfig["logging_ingredient"]
    MainConfig --> DemoConfig["demonstrations_ingredient"]
    MainConfig --> RewardConfig["reward_ingredient"]
    MainConfig --> RLConfig["rl_ingredient"]
    MainConfig --> ExpertConfig["expert_ingredient"]
    MainConfig --> EnvConfig["environment_ingredient"]
    MainConfig --> EvalConfig["policy_evaluation_ingredient"]
    
    MainConfig --> DefaultParams["Default Parameters"]
    DefaultParams --> TotalTimesteps["total_timesteps = 1e6"]
    DefaultParams --> AlgoKwargs["algorithm_kwargs"]
    DefaultParams --> CheckpointInterval["checkpoint_interval = 0"]
    
    AlgoKwargs --> DemoBatchSize["demo_batch_size = 1024"]
    AlgoKwargs --> DiscUpdates["n_disc_updates_per_round = 4"]
    AlgoKwargs --> GenBuffer["gen_replay_buffer_capacity"]
    
    MainConfig --> NamedConfigs["Named Configurations"]
    NamedConfigs --> EnvConfigs["Environment Configs (cartpole, pendulum, etc.)"]
    NamedConfigs --> TunedConfigs["Tuned Hyperparameters"]
    
    TunedConfigs --> AIRLTuned["airl_seals_*"]
    TunedConfigs --> GAILTuned["gail_seals_*"]
```

Sources: [src/imitation/scripts/config/train_adversarial.py:30-43](), [src/imitation/scripts/config/train_adversarial.py:168-186]()

## Algorithm-Specific Details

### GAIL Implementation

GAIL uses a reward transformation that converts discriminator logits to reward signals suitable for RL training:

**Discriminator Output Transformation:**
- Raw discriminator output: logits from `_reward_net`
- Training reward: `-log(sigmoid(-logits))` via `RewardNetFromDiscriminatorLogit`
- Test reward: Same as training reward

**Key Properties:**
- Works with any policy type (stochastic or deterministic)
- Discriminator logits directly serve as the basis for reward computation
- Simple architecture with single reward network

Sources: [src/imitation/algorithms/adversarial/gail.py:14-84](), [src/imitation/algorithms/adversarial/gail.py:135-169]()

### AIRL Implementation

AIRL incorporates policy action probabilities to enable reward function recovery:

**Discriminator Output Computation:**
```
logits = reward_net(state, action, next_state, done) - log_policy_act_prob
```

**Key Properties:**
- Requires stochastic policies (checks for `ActorCriticPolicy` or `SACPolicy`)
- Reward network can be "unshaped" for testing (removes wrapper layers)
- Discriminator formula: `r_θ(s,a) - log π(a|s)`

**Policy Requirements:**
- Must implement `evaluate_actions()` method for action probability computation
- Validated at initialization time with type checking

Sources: [src/imitation/algorithms/adversarial/airl.py:67-119](), [src/imitation/algorithms/adversarial/airl.py:53-65](), [src/imitation/algorithms/adversarial/airl.py:121-133]()

## Data Flow and Buffer Management

The adversarial training process manages multiple data streams and buffers:

```mermaid
flowchart LR
    ExpertDemo["Expert Demonstrations"] --> DemoLoader["demo_data_loader"]
    DemoLoader --> EndlessIter["endless_expert_iterator"]
    
    GenPolicy["Generator Policy"] --> VenvTrain["venv_train (RewardVecEnvWrapper)"]
    VenvTrain --> BufferingWrapper["BufferingWrapper"] 
    BufferingWrapper --> GenBuffer["gen_replay_buffer"]
    
    EndlessIter --> NextBatch["_next_expert_batch()"]
    GenBuffer --> SampleBatch["sample(demo_batch_size)"]
    
    NextBatch --> DiscTraining["Discriminator Training"]
    SampleBatch --> DiscTraining
    
    DiscTraining --> RewardNet["reward_net forward pass"]
    RewardNet --> PolicyEval["_get_log_policy_act_prob()"]
    PolicyEval --> Logits["logits_expert_is_high()"]
```

Sources: [src/imitation/algorithms/adversarial/common.py:229-261](), [src/imitation/algorithms/adversarial/common.py:306-315](), [src/imitation/algorithms/adversarial/common.py:421-425]()

## Usage Patterns

### Basic Training Setup

The typical usage pattern involves:

1. **Environment Setup**: Create vectorized environment via `environment_ingredient`
2. **Expert Data Loading**: Configure demonstrations via `demonstrations_ingredient`  
3. **Reward Network**: Initialize appropriate network (basic for GAIL, shaped for AIRL)
4. **Generator Algorithm**: Set up RL algorithm (PPO, SAC, etc.)
5. **Trainer Creation**: Instantiate `GAIL` or `AIRL` with required components
6. **Training Execution**: Call `trainer.train(total_timesteps)`

### Command Line Interface

The training script provides Sacred-based commands:

```bash
# Train GAIL on CartPole
python -m imitation.scripts.train_adversarial gail with cartpole

# Train AIRL on HalfCheetah with custom timesteps
python -m imitation.scripts.train_adversarial airl with half_cheetah total_timesteps=5e6

# Use tuned hyperparameters
python -m imitation.scripts.train_adversarial gail with gail_seals_hopper
```

Sources: [src/imitation/scripts/train_adversarial.py:183-191](), [src/imitation/scripts/config/train_adversarial.py:182-186]()

### Checkpointing and Serialization

The training process supports automatic checkpointing:

- **Discriminator**: Saved as `reward_train.pt` and `reward_test.pt`
- **Generator**: Saved via `serialize.save_stable_model()` 
- **Frequency**: Controlled by `checkpoint_interval` parameter
- **Location**: `{log_dir}/checkpoints/{step}/`

Sources: [src/imitation/scripts/train_adversarial.py:25-36](), [src/imitation/scripts/train_adversarial.py:156-166]()

## Integration with RL Algorithms

The adversarial methods integrate with Stable Baselines3 algorithms through the generator interface:

| RL Algorithm | Policy Type | GAIL Support | AIRL Support | Notes |
|--------------|-------------|--------------|--------------|-------|
| **PPO** | `ActorCriticPolicy` | ✓ | ✓ | Most common choice |
| **SAC** | `SACPolicy` | ✓ | ✓ | Continuous control |
| **DQN** | `MlpPolicy` | ✓ | ✗ | Deterministic, AIRL incompatible |

The generator algorithm receives the wrapped environment with learned rewards and trains using standard RL objectives.

Sources: [tests/algorithms/test_adversarial.py:20-36](), [src/imitation/algorithms/adversarial/airl.py:61-65](), [src/imitation/algorithms/adversarial/common.py:490-519]()

---

# Page: Preference Comparisons

# Preference Comparisons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/imitation/algorithms/preference_comparisons.py](src/imitation/algorithms/preference_comparisons.py)
- [src/imitation/scripts/config/train_preference_comparisons.py](src/imitation/scripts/config/train_preference_comparisons.py)
- [src/imitation/scripts/train_preference_comparisons.py](src/imitation/scripts/train_preference_comparisons.py)
- [tests/algorithms/test_preference_comparisons.py](tests/algorithms/test_preference_comparisons.py)

</details>



This page documents the preference-based reward learning system, which enables training reward models from pairwise preferences between trajectory fragments. The system supports both synthetic preference generation (for research and debugging) and human preference collection for reward learning from human feedback (RLHF).

For information about other reward learning methods, see [Adversarial Methods (GAIL & AIRL)](#3.3). For basic supervised learning from demonstrations, see [Behavioral Cloning](#3.1).

## System Overview

The preference comparisons system implements a complete pipeline for learning reward functions from preference data. The core idea is to show fragments of trajectories to evaluators (human or synthetic), collect preferences indicating which fragment is better, and train a neural reward model to predict these preferences.

## Core Architecture

The system consists of several interconnected components that handle trajectory generation, fragment sampling, preference collection, and reward model training:

```mermaid
graph TB
    subgraph "Data Generation"
        TrajectoryGenerator["TrajectoryGenerator (ABC)"]
        TrajectoryDataset["TrajectoryDataset"]
        AgentTrainer["AgentTrainer"] 
    end
    
    subgraph "Fragment Processing"
        Fragmenter["Fragmenter (ABC)"]
        RandomFragmenter["RandomFragmenter"]
        ActiveSelectionFragmenter["ActiveSelectionFragmenter"]
    end
    
    subgraph "Preference Collection"
        PreferenceGatherer["PreferenceGatherer (ABC)"]
        SyntheticGatherer["SyntheticGatherer"]
        PreferenceDataset["PreferenceDataset"]
    end
    
    subgraph "Reward Learning"
        PreferenceModel["PreferenceModel"]
        RewardTrainer["RewardTrainer (ABC)"]
        BasicRewardTrainer["BasicRewardTrainer"]
        EnsembleTrainer["EnsembleTrainer"]
        CrossEntropyRewardLoss["CrossEntropyRewardLoss"]
    end
    
    subgraph "Orchestration"
        PreferenceComparisons["PreferenceComparisons"]
    end
    
    TrajectoryGenerator --> TrajectoryDataset
    TrajectoryGenerator --> AgentTrainer
    
    Fragmenter --> RandomFragmenter
    Fragmenter --> ActiveSelectionFragmenter
    
    PreferenceGatherer --> SyntheticGatherer
    
    RewardTrainer --> BasicRewardTrainer
    RewardTrainer --> EnsembleTrainer
    
    TrajectoryDataset --> PreferenceComparisons
    AgentTrainer --> PreferenceComparisons
    RandomFragmenter --> PreferenceComparisons
    ActiveSelectionFragmenter --> PreferenceComparisons
    SyntheticGatherer --> PreferenceComparisons
    PreferenceDataset --> PreferenceComparisons
    PreferenceModel --> PreferenceComparisons
    BasicRewardTrainer --> PreferenceComparisons
    EnsembleTrainer --> PreferenceComparisons
    CrossEntropyRewardLoss --> BasicRewardTrainer
    CrossEntropyRewardLoss --> EnsembleTrainer
```

**Sources:** [src/imitation/algorithms/preference_comparisons.py:1-1356]()

## Data Flow Pipeline

The preference comparisons system follows a multi-stage pipeline from trajectory generation to trained reward models:

```mermaid
graph LR
    subgraph "Stage 1: Trajectory Generation"
        Trajectories["TrajectoryWithRew[]<br/>Full episodes"]
    end
    
    subgraph "Stage 2: Fragment Sampling"
        Fragments["TrajectoryWithRewPair[]<br/>Fragment pairs"]
    end
    
    subgraph "Stage 3: Preference Collection"
        Preferences["np.ndarray<br/>Preference labels"]
        Dataset["PreferenceDataset<br/>Training data"]
    end
    
    subgraph "Stage 4: Model Training"
        RewardNet["RewardNet<br/>Learned reward"]
        Policy["Policy<br/>Trained agent"]
    end
    
    Trajectories -->|"fragmenter()"| Fragments
    Fragments -->|"gatherer()"| Preferences
    Preferences -->|"dataset.push()"| Dataset
    Dataset -->|"reward_trainer.train()"| RewardNet
    RewardNet -->|"agent_trainer.train()"| Policy
    Policy -->|"agent_trainer.sample()"| Trajectories
```

**Sources:** [src/imitation/algorithms/preference_comparisons.py:51-997](), [src/imitation/scripts/train_preference_comparisons.py:62-296]()

## Trajectory Generation

The system supports two modes of trajectory generation through the `TrajectoryGenerator` abstract base class:

### TrajectoryDataset

For fixed datasets of expert trajectories, `TrajectoryDataset` provides sampling functionality:

| Method | Purpose |
|--------|---------|
| `sample(steps: int)` | Sample trajectories with at least `steps` total transitions |
| `train(steps: int)` | No-op (no training needed for fixed dataset) |

### AgentTrainer

For dynamic trajectory generation, `AgentTrainer` wraps a Stable-Baselines3 algorithm and manages the training loop:

| Component | Purpose |
|-----------|---------|
| `algorithm` | SB3 algorithm (e.g., PPO) for policy training |
| `reward_fn` | Reward function or network for training |
| `buffering_wrapper` | Records trajectories during environment interaction |
| `exploration_wrapper` | Adds exploration for diverse trajectory collection |

The `AgentTrainer` supports mixed sampling with a configurable `exploration_frac` parameter that determines what fraction of trajectories include random exploration.

**Sources:** [src/imitation/algorithms/preference_comparisons.py:99-343]()

## Fragment Sampling

Fragment sampling converts full trajectories into pairs of shorter fragments for preference elicitation:

### RandomFragmenter

The `RandomFragmenter` samples fragments uniformly at random with replacement:

```mermaid
graph TB
    Trajectories["Input Trajectories"]
    FilterStep["Filter trajectories >= fragment_length"]
    WeightedSampling["Weighted sampling by trajectory length"]
    FragmentExtraction["Extract fragments of fixed length"]
    Pairing["Pair fragments randomly"]
    
    Trajectories --> FilterStep
    FilterStep --> WeightedSampling
    WeightedSampling --> FragmentExtraction
    FragmentExtraction --> Pairing
```

### ActiveSelectionFragmenter

For ensemble reward models, `ActiveSelectionFragmenter` uses uncertainty estimation to select the most informative fragment pairs:

| Parameter | Purpose |
|-----------|---------|
| `fragment_sample_factor` | Oversample factor for candidate fragments |
| `uncertainty_on` | Variable to measure uncertainty: `"logit"`, `"probability"`, or `"label"` |
| `preference_model` | Ensemble model for uncertainty estimation |

**Sources:** [src/imitation/algorithms/preference_comparisons.py:533-779]()

## Preference Collection

### SyntheticGatherer

For research and debugging, `SyntheticGatherer` generates preferences using ground-truth environment rewards:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `temperature` | 1.0 | Softmax temperature for preference probability |
| `discount_factor` | 1.0 | Discount factor for computing returns |
| `sample` | True | Whether to sample binary preferences or return probabilities |
| `threshold` | 50.0 | Clipping threshold to prevent numerical overflow |

The preference probability is computed using the Bradley-Terry model:

```
P(fragment1 > fragment2) = σ((return1 - return2) / temperature)
```

where σ is the sigmoid function and returns are computed with the specified discount factor.

**Sources:** [src/imitation/algorithms/preference_comparisons.py:821-907]()

## Preference Dataset Management

### PreferenceDataset

The `PreferenceDataset` class manages preference data as a PyTorch dataset:

| Method | Purpose |
|--------|---------|
| `push(fragments, preferences)` | Add new preference comparisons |
| `__getitem__(key)` | Retrieve preference comparisons |
| `save(path)` / `load(path)` | Serialize/deserialize dataset |

The dataset supports FIFO queue behavior with the `max_size` parameter for memory-bounded training.

**Sources:** [src/imitation/algorithms/preference_comparisons.py:909-997]()

## Preference Model

### PreferenceModel Architecture

The `PreferenceModel` converts trajectory fragments to preference probabilities:

```mermaid
graph TB
    Fragment1["Fragment 1<br/>TrajectoryWithRew"]
    Fragment2["Fragment 2<br/>TrajectoryWithRew"]
    
    Transitions1["Transitions 1<br/>flatten_trajectories()"]
    Transitions2["Transitions 2<br/>flatten_trajectories()"]
    
    RewardNet["RewardNet<br/>Neural Network"]
    
    Rewards1["Rewards 1<br/>Tensor"]
    Rewards2["Rewards 2<br/>Tensor"]
    
    Returns1["Return 1<br/>Discounted sum"]
    Returns2["Return 2<br/>Discounted sum"]
    
    Probability["Preference Probability<br/>Sigmoid(return_diff)"]
    
    Fragment1 --> Transitions1
    Fragment2 --> Transitions2
    Transitions1 --> RewardNet
    Transitions2 --> RewardNet
    RewardNet --> Rewards1
    RewardNet --> Rewards2
    Rewards1 --> Returns1
    Rewards2 --> Returns2
    Returns1 --> Probability
    Returns2 --> Probability
```

The model includes noise modeling with `noise_prob` parameter:
```
P_final = noise_prob * 0.5 + (1 - noise_prob) * P_model
```

**Sources:** [src/imitation/algorithms/preference_comparisons.py:345-531]()

## Reward Training

### Loss Functions

The system uses `CrossEntropyRewardLoss` for training reward models:

```python
loss = binary_cross_entropy(predicted_probs, target_preferences)
```

Additional metrics include accuracy and ground-truth reward loss (when available).

### Training Infrastructure

| Trainer | Purpose |
|---------|---------|
| `BasicRewardTrainer` | Standard reward network training |
| `EnsembleTrainer` | Training for `RewardEnsemble` models |

Both trainers support:
- Configurable batch sizes and minibatch sizes for gradient accumulation
- Learning rate scheduling
- Regularization through `regularizer_factory`
- Validation splits for regularization tuning

**Sources:** [src/imitation/algorithms/preference_comparisons.py:1013-1356]()

## Main Training Orchestration

### PreferenceComparisons Class

The `PreferenceComparisons` class orchestrates the complete training pipeline:

| Parameter | Purpose |
|-----------|---------|
| `num_iterations` | Number of alternating training iterations |
| `fragment_length` | Length of trajectory fragments |
| `transition_oversampling` | Factor for oversampling before fragmenting |
| `initial_comparison_frac` | Fraction of comparisons to collect initially |
| `query_schedule` | Schedule for comparison allocation across iterations |

### Training Loop

```mermaid
graph TD
    Start["Start Training"]
    InitialQueries["Collect Initial<br/>Preference Queries"]
    TrainReward["Train Reward Model"]
    
    IterationLoop["For each iteration:"]
    TrainAgent["Train Agent on<br/>Current Reward"]
    SampleTrajs["Sample New<br/>Trajectories"]
    CreateFragments["Create Fragment<br/>Pairs"]
    CollectPrefs["Collect New<br/>Preferences"]
    UpdateDataset["Update Preference<br/>Dataset"]
    UpdateReward["Update Reward<br/>Model"]
    
    Start --> InitialQueries
    InitialQueries --> TrainReward
    TrainReward --> IterationLoop
    IterationLoop --> TrainAgent
    TrainAgent --> SampleTrajs
    SampleTrajs --> CreateFragments
    CreateFragments --> CollectPrefs
    CollectPrefs --> UpdateDataset
    UpdateDataset --> UpdateReward
    UpdateReward --> IterationLoop
```

**Sources:** [src/imitation/algorithms/preference_comparisons.py:1266-1356](), [src/imitation/scripts/train_preference_comparisons.py:274-278]()

## Training Script Interface

The system provides a Sacred-based training script with comprehensive configuration:

### Key Configuration Options

| Parameter | Purpose |
|-----------|---------|
| `total_timesteps` | Total environment interaction steps |
| `total_comparisons` | Total number of preference queries |
| `gatherer_cls` | Class for preference collection |
| `active_selection` | Enable uncertainty-based fragment selection |
| `trajectory_path` | Path to pre-collected trajectories (optional) |

### Named Configurations

The system includes tuned configurations for common environments:
- `cartpole` - CartPole-v1 environment
- `seals_ant` - SEALS Ant environment  
- `half_cheetah` - HalfCheetah-v2 environment
- `fast` - Minimal configuration for testing

**Sources:** [src/imitation/scripts/train_preference_comparisons.py:62-296](), [src/imitation/scripts/config/train_preference_comparisons.py:34-245]()

## Usage Patterns

### Basic Training

```python
# Create components
agent_trainer = preference_comparisons.AgentTrainer(algorithm, reward_net, venv, rng)
fragmenter = preference_comparisons.RandomFragmenter(rng=rng)
gatherer = preference_comparisons.SyntheticGatherer(rng=rng)

# Create main trainer
trainer = preference_comparisons.PreferenceComparisons(
    trajectory_generator=agent_trainer,
    reward_net=reward_net,
    num_iterations=5,
    fragmenter=fragmenter,
    preference_gatherer=gatherer,
)

# Train
results = trainer.train(total_timesteps=100000, total_comparisons=1000)
```

### Active Learning with Ensembles

```python
# Create ensemble reward network
ensemble = reward_nets.RewardEnsemble(obs_space, act_space, members=[...])
preference_model = preference_comparisons.PreferenceModel(model=ensemble)

# Use active selection
active_fragmenter = preference_comparisons.ActiveSelectionFragmenter(
    preference_model=preference_model,
    base_fragmenter=random_fragmenter,
    fragment_sample_factor=3,
    uncertainty_on="logit"
)
```

**Sources:** [tests/algorithms/test_preference_comparisons.py:300-445]()

---

# Page: Other Algorithms

# Other Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/algorithms/sqil.rst](docs/algorithms/sqil.rst)
- [docs/index.rst](docs/index.rst)
- [docs/tutorials/10_train_custom_env.ipynb](docs/tutorials/10_train_custom_env.ipynb)
- [docs/tutorials/8_train_sqil.ipynb](docs/tutorials/8_train_sqil.ipynb)
- [docs/tutorials/8a_train_sqil_sac.ipynb](docs/tutorials/8a_train_sqil_sac.ipynb)
- [src/imitation/algorithms/base.py](src/imitation/algorithms/base.py)
- [src/imitation/algorithms/density.py](src/imitation/algorithms/density.py)
- [src/imitation/algorithms/mce_irl.py](src/imitation/algorithms/mce_irl.py)
- [src/imitation/algorithms/sqil.py](src/imitation/algorithms/sqil.py)
- [tests/algorithms/__init__.py](tests/algorithms/__init__.py)
- [tests/algorithms/conftest.py](tests/algorithms/conftest.py)
- [tests/algorithms/test_mce_irl.py](tests/algorithms/test_mce_irl.py)
- [tests/algorithms/test_sqil.py](tests/algorithms/test_sqil.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This document covers additional imitation learning algorithms implemented in the library that are not covered in the main algorithm sections. These include Soft Q Imitation Learning (SQIL), Maximum Causal Entropy Inverse Reinforcement Learning (MCE IRL), and density-based imitation methods.

For the core algorithms (Behavioral Cloning, DAgger, GAIL/AIRL, and Preference Comparisons), see their respective sections [3.1](#3.1), [3.2](#3.2), [3.3](#3.3), and [3.4](#3.4).

## SQIL (Soft Q Imitation Learning)

SQIL is a simple yet effective imitation learning algorithm that modifies off-policy reinforcement learning by replacing half the replay buffer with expert demonstrations and adjusting rewards. Expert demonstrations receive a reward of 1, while the agent's own transitions receive a reward of 0.

### SQIL Architecture

```mermaid
graph TB
    subgraph "SQIL Algorithm Structure"
        SQIL_Class["SQIL"]
        SQILReplayBuffer_Class["SQILReplayBuffer"]
        RL_Algo["rl_algo (DQN/SAC/TD3)"]
        ExpertBuffer["expert_buffer"]
        AgentBuffer["Agent Transitions"]
    end
    
    subgraph "Base Classes"
        DemonstrationAlgorithm["DemonstrationAlgorithm[Transitions]"]
        ReplayBuffer["buffers.ReplayBuffer"]
    end
    
    subgraph "Data Flow"
        Demonstrations["demonstrations"]
        Mixed_Samples["Mixed Samples (50/50)"]
        Policy["policy"]
    end
    
    SQIL_Class --> DemonstrationAlgorithm
    SQILReplayBuffer_Class --> ReplayBuffer
    SQIL_Class --> RL_Algo
    SQIL_Class --> SQILReplayBuffer_Class
    SQILReplayBuffer_Class --> ExpertBuffer
    SQILReplayBuffer_Class --> AgentBuffer
    
    Demonstrations --> SQILReplayBuffer_Class
    SQILReplayBuffer_Class --> Mixed_Samples
    RL_Algo --> Policy
    
    style SQIL_Class fill:#e8f4f8,stroke:#1565c0
    style SQILReplayBuffer_Class fill:#fff3e0,stroke:#ef6c00
```

The `SQIL` class extends `DemonstrationAlgorithm` and wraps any off-policy RL algorithm from Stable Baselines3. The key innovation is the `SQILReplayBuffer` which maintains separate expert and agent buffers and samples from both during training.

**Sources:** [src/imitation/algorithms/sqil.py:26-102](), [src/imitation/algorithms/sqil.py:104-252]()

### SQIL Implementation Details

| Component | Class/Method | Purpose |
|-----------|--------------|---------|
| Main Algorithm | `SQIL` | Wraps RL algorithm with custom replay buffer |
| Replay Buffer | `SQILReplayBuffer` | Manages expert/agent data mixing |
| Expert Storage | `expert_buffer` | Stores demonstrations with reward=1 |
| Agent Storage | Inherited from `ReplayBuffer` | Stores agent transitions with reward=0 |
| Sampling | `sample()` | Returns 50/50 mix of expert/agent data |

The algorithm supports both discrete (DQN) and continuous (SAC, TD3) action spaces by allowing different RL base algorithms.

**Sources:** [src/imitation/algorithms/sqil.py:35-86](), [tests/algorithms/test_sqil.py:14-16]()

## MCE IRL (Maximum Causal Entropy Inverse Reinforcement Learning)

MCE IRL is a tabular inverse reinforcement learning algorithm that learns reward functions by matching occupancy measures between expert demonstrations and learned policies. It operates only on finite-horizon tabular MDPs.

### MCE IRL Algorithm Flow

```mermaid
graph TD
    subgraph "MCE IRL Components"
        MCEIRL_Class["MCEIRL"]
        TabularPolicy_Class["TabularPolicy"]
        RewardNet["reward_net"]
        Environment["TabularModelPOMDP"]
    end
    
    subgraph "Core Functions"
        mce_partition_fh["mce_partition_fh()"]
        mce_occupancy_measures["mce_occupancy_measures()"]
        train_step["_train_step()"]
    end
    
    subgraph "Data Structures"
        Demonstrations["demo_state_om"]
        PolicyMatrix["pi[t,s,a]"]
        OccupancyMeasure["visitations"]
        ValueFunctions["V, Q matrices"]
    end
    
    MCEIRL_Class --> RewardNet
    MCEIRL_Class --> TabularPolicy_Class
    MCEIRL_Class --> Environment
    
    train_step --> mce_partition_fh
    mce_partition_fh --> ValueFunctions
    ValueFunctions --> mce_occupancy_measures
    mce_occupancy_measures --> OccupancyMeasure
    
    Demonstrations --> train_step
    OccupancyMeasure --> train_step
    train_step --> RewardNet
    
    mce_partition_fh --> PolicyMatrix
    PolicyMatrix --> TabularPolicy_Class
    
    style MCEIRL_Class fill:#e8f4f8,stroke:#1565c0
    style mce_partition_fh fill:#fff3e0,stroke:#ef6c00
    style mce_occupancy_measures fill:#fff3e0,stroke:#ef6c00
```

The algorithm alternates between computing soft-optimal policies via dynamic programming and updating reward networks to match expert occupancy measures.

**Sources:** [src/imitation/algorithms/mce_irl.py:38-94](), [src/imitation/algorithms/mce_irl.py:96-144]()

### MCE IRL Key Functions

| Function | Input | Output | Purpose |
|----------|--------|--------|---------|
| `mce_partition_fh` | Environment, reward | V, Q, π matrices | Soft Bellman backup for finite horizon |
| `mce_occupancy_measures` | Environment, policy | D_t, D_cum | Compute state visitation frequencies |
| `TabularPolicy.predict` | Observations, timestep | Actions | Sample from time-dependent policy |
| `MCEIRL.train` | Max iterations | Final occupancy | Optimize reward to match demonstrations |

The algorithm requires demonstrations as either trajectories, transitions, or pre-computed occupancy measures. For discounted settings, only trajectories or occupancy measures are supported since transitions lack timestep information.

**Sources:** [src/imitation/algorithms/mce_irl.py:264-556](), [src/imitation/algorithms/mce_irl.py:163-259]()

## Density-Based Methods

Density-based imitation learning constructs non-parametric density estimates from expert demonstrations and uses log-densities as reward signals. Three density types are supported: state-only, state-action, and state-state transition densities.

### Density Algorithm Architecture

```mermaid
graph TD
    subgraph "DensityAlgorithm Structure"
        DensityAlgorithm_Class["DensityAlgorithm"]
        DensityType_Enum["DensityType"]
        KernelDensity["sklearn.KernelDensity"]
        RewardWrapper["RewardVecEnvWrapper"]
    end
    
    subgraph "Density Types"
        STATE_DENSITY["STATE_DENSITY"]
        STATE_ACTION_DENSITY["STATE_ACTION_DENSITY"] 
        STATE_STATE_DENSITY["STATE_STATE_DENSITY"]
    end
    
    subgraph "Processing Pipeline"
        Demonstrations["demonstrations"]
        Preprocessing["_preprocess_transition()"]
        Scaling["StandardScaler"]
        DensityModels["_density_models"]
        LogRewards["log p(s), log p(s,a), log p(s,s')"]
    end
    
    subgraph "Training Integration"
        RLAlgorithm["rl_algo"]
        BufferingWrapper["BufferingWrapper"]
        VecEnvWrapped["venv_wrapped"]
    end
    
    DensityAlgorithm_Class --> DensityType_Enum
    DensityType_Enum --> STATE_DENSITY
    DensityType_Enum --> STATE_ACTION_DENSITY
    DensityType_Enum --> STATE_STATE_DENSITY
    
    Demonstrations --> Preprocessing
    Preprocessing --> Scaling
    Scaling --> KernelDensity
    KernelDensity --> DensityModels
    DensityModels --> LogRewards
    
    DensityAlgorithm_Class --> RewardWrapper
    RewardWrapper --> VecEnvWrapped
    RLAlgorithm --> VecEnvWrapped
    
    DensityAlgorithm_Class --> BufferingWrapper
    
    style DensityAlgorithm_Class fill:#e8f4f8,stroke:#1565c0
    style DensityType_Enum fill:#fff3e0,stroke:#ef6c00
    style KernelDensity fill:#f3e5f5,stroke:#7b1fa2
```

The algorithm supports both stationary (single density model) and non-stationary (timestep-dependent) variants. Non-stationary models require trajectory data to access timestep information.

**Sources:** [src/imitation/algorithms/density.py:24-36](), [src/imitation/algorithms/density.py:59-133]()

### Density Method Configuration

| Parameter | Options | Purpose |
|-----------|---------|---------|
| `density_type` | STATE, STATE_ACTION, STATE_STATE | What to model density over |
| `kernel` | "gaussian", "tophat", etc. | Kernel for density estimation |
| `is_stationary` | True/False | Share models across timesteps |
| `standardise_inputs` | True/False | Normalize features before modeling |
| `kernel_bandwidth` | Float | Smoothing parameter for kernel |

The reward function computes `r(s,a,s') = log p̂(·)` where the density estimate depends on the chosen density type. For non-stationary models, different density estimates are maintained for each timestep.

**Sources:** [src/imitation/algorithms/density.py:264-293](), [src/imitation/algorithms/density.py:295-361]()

## Algorithm Comparison

| Algorithm | Action Space | Environment | Reward Learning | Key Strength |
|-----------|--------------|-------------|-----------------|--------------|
| SQIL | Discrete/Continuous | Any | No | Simple, works with any off-policy RL |
| MCE IRL | Discrete | Tabular only | Yes | Principled IRL with occupancy matching |
| Density | Discrete/Continuous | Any | Yes | Non-parametric, handles complex distributions |

All three algorithms extend the base `DemonstrationAlgorithm` class and integrate with the library's training scripts and evaluation infrastructure.

**Sources:** [src/imitation/algorithms/base.py:132-183](), [docs/index.rst:69-76]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/5a_train_preference_comparisons_with_cnn.ipynb](docs/tutorials/5a_train_preference_comparisons_with_cnn.ipynb)
- [docs/tutorials/6_train_mce.ipynb](docs/tutorials/6_train_mce.ipynb)
- [src/imitation/data/buffer.py](src/imitation/data/buffer.py)
- [src/imitation/data/rollout.py](src/imitation/data/rollout.py)
- [src/imitation/data/types.py](src/imitation/data/types.py)
- [src/imitation/policies/exploration_wrapper.py](src/imitation/policies/exploration_wrapper.py)
- [tests/data/test_rollout.py](tests/data/test_rollout.py)
- [tests/data/test_types.py](tests/data/test_types.py)
- [tests/policies/test_exploration_wrapper.py](tests/policies/test_exploration_wrapper.py)

</details>



This document covers the data management system in the imitation learning library, including core data types, trajectory generation, data storage, and data transformations. The system handles the flow of demonstration data from expert policies through various processing stages to training algorithms.

For information about training scripts that consume this data, see [Training and Execution](#5). For details about specific algorithm implementations, see [Core Algorithms](#3).

## Core Data Types and Structures

The library defines a hierarchy of data types to represent observations, trajectories, and transitions in a structured way.

### Primary Data Types

**Core Data Type Hierarchy**
```mermaid
classDiagram
    class Observation {
        <<union>>
        np.ndarray | DictObs
    }
    
    class DictObs {
        -Dict[str, np.ndarray] _d
        +from_obs_list(obs_list)
        +stack(dictobs_list)
        +concatenate(dictobs_list)
        +map_arrays(fn)
        +unwrap()
    }
    
    class Trajectory {
        +Observation obs
        +np.ndarray acts
        +Optional[np.ndarray] infos
        +bool terminal
        +__len__()
        +__eq__(other)
    }
    
    class TrajectoryWithRew {
        +np.ndarray rews
    }
    
    class TransitionsMinimal {
        +Observation obs
        +np.ndarray acts
        +np.ndarray infos
        +__len__()
        +__getitem__(key)
    }
    
    class Transitions {
        +Observation next_obs
        +np.ndarray dones
    }
    
    class TransitionsWithRew {
        +np.ndarray rews
    }
    
    Observation <|-- DictObs
    Trajectory <|-- TrajectoryWithRew
    TransitionsMinimal <|-- Transitions
    Transitions <|-- TransitionsWithRew
    
    Trajectory --> Observation : contains
    TransitionsMinimal --> Observation : contains
    Transitions --> Observation : contains next_obs
```

The `DictObs` class handles dictionary-based observations from environments with complex observation spaces, providing array-like operations while maintaining the dictionary structure. `Trajectory` objects represent complete episodes, while `Transitions` represent individual state-action-next_state tuples.

Sources: [src/imitation/data/types.py:37-441]()

### Data Validation and Constraints

All data types include comprehensive input validation to ensure shape consistency and proper data types:

| Data Type | Key Constraints |
|-----------|----------------|
| `Trajectory` | `len(obs) == len(acts) + 1`, `len(infos) == len(acts)` if infos present |
| `TrajectoryWithRew` | `rews.shape == (len(acts),)`, `rews.dtype` must be float |
| `Transitions` | All arrays same length, `obs.shape == next_obs.shape`, `dones` must be boolean |
| `DictObs` | All constituent arrays must have same first dimension |

Sources: [src/imitation/data/types.py:393-440](), [src/imitation/data/types.py:515-621]()

## Trajectory Generation System

The rollout system converts policies into demonstration data through environment interaction.

**Rollout Generation Pipeline**
```mermaid
flowchart TD
    Policy["policy: AnyPolicy"] --> PolicyCallable["policy_to_callable()"]
    VecEnv["venv: VecEnv"] --> PolicyCallable
    PolicyCallable --> GenerateTrajectories["generate_trajectories()"]
    
    SampleUntil["sample_until: GenTrajTerminationFn"] --> GenerateTrajectories
    RNG["rng: np.random.Generator"] --> GenerateTrajectories
    
    GenerateTrajectories --> TrajectoryAccumulator["TrajectoryAccumulator"]
    TrajectoryAccumulator --> AddSteps["add_steps_and_auto_finish()"]
    AddSteps --> FinishTrajectory["finish_trajectory()"]
    FinishTrajectory --> TrajectoryList["List[TrajectoryWithRew]"]
    
    TrajectoryList --> Rollout["rollout()"]
    Rollout --> UnwrapTraj["unwrap_traj()"]
    Rollout --> ExcludeInfos["exclude_infos"]
    Rollout --> FinalTrajectories["Final Trajectories"]
```

### Policy Conversion System

The `policy_to_callable()` function normalizes different policy types into a consistent interface:

- `BaseAlgorithm`/`BasePolicy` objects → uses `.predict()` method
- Callable functions → used directly  
- `None` → random policy using `action_space.sample()`

Sources: [src/imitation/data/rollout.py:287-379]()

### Trajectory Accumulation

The `TrajectoryAccumulator` class builds trajectories step-by-step during environment interaction:

```python
# Key methods from TrajectoryAccumulator
def add_step(self, step_dict, key=None)  # Add single step
def finish_trajectory(self, key, terminal)  # Complete trajectory
def add_steps_and_auto_finish(self, acts, obs, rews, dones, infos)  # Batch processing
```

This handles the complexity of vectorized environments where multiple episodes may complete simultaneously.

Sources: [src/imitation/data/rollout.py:57-188]()

### Termination Conditions

The system provides flexible termination conditions through `GenTrajTerminationFn`:

| Function | Purpose |
|----------|---------|
| `make_min_episodes(n)` | Collect at least n complete episodes |
| `make_min_timesteps(n)` | Collect at least n timesteps |
| `make_sample_until(min_timesteps, min_episodes)` | Combined conditions |

Sources: [src/imitation/data/rollout.py:193-271]()

## Data Storage and Buffering

The library provides buffering mechanisms for efficient data storage and sampling during training.

**Buffer Architecture**
```mermaid
classDiagram
    class Buffer {
        +int capacity
        +Mapping[str, Tuple] sample_shapes  
        -Mapping[str, np.ndarray] _arrays
        -int _n_data
        -int _idx
        +from_data(data, capacity)
        +store(data, truncate_ok)
        +sample(n_samples)
        +size()
    }
    
    class ReplayBuffer {
        +int capacity
        -Buffer _buffer
        +from_data(transitions, capacity)
        +store(transitions, truncate_ok)
        +sample(n_samples)
        +size()
    }
    
    class TransitionsWithRew {
        +Observation obs
        +np.ndarray acts
        +Observation next_obs
        +np.ndarray dones
        +np.ndarray rews
        +np.ndarray infos
    }
    
    Buffer <-- ReplayBuffer : contains
    ReplayBuffer --> TransitionsWithRew : stores/samples
```

### Buffer Implementation Details

The `Buffer` class implements a FIFO ring buffer with these characteristics:

- **Fixed capacity**: Prevents memory overflow during long training runs
- **FIFO replacement**: Old data is overwritten when capacity is exceeded  
- **Uniform sampling**: Supports random sampling with replacement
- **Flexible schemas**: Handles arbitrary combinations of array types

Key operations:
- `store()`: Add new data with optional truncation
- `sample()`: Randomly sample n examples  
- `from_data()`: Factory method to create pre-populated buffers

Sources: [src/imitation/data/buffer.py:30-238]()

### ReplayBuffer Specialization

`ReplayBuffer` wraps the generic `Buffer` class specifically for transition data:

- Automatically infers shapes from environment or explicit parameters
- Handles `Transitions` dataclass conversion
- Validates observation and action space compatibility

Sources: [src/imitation/data/buffer.py:240-417]()

## Data Transformations

The system provides utilities to convert between different data representations.

**Data Transformation Pipeline**
```mermaid
flowchart LR
    Trajectories["List[Trajectory]"] --> FlattenTrajectories["flatten_trajectories()"]
    FlattenTrajectories --> Transitions["Transitions"]
    
    TrajectoryWithRew["List[TrajectoryWithRew]"] --> FlattenWithRew["flatten_trajectories_with_rew()"]
    FlattenWithRew --> TransitionsWithRew["TransitionsWithRew"]
    
    Policy["AnyPolicy"] --> GenerateTransitions["generate_transitions()"]
    VecEnv["VecEnv"] --> GenerateTransitions
    GenerateTransitions --> TransitionsWithRew
    
    GenerateTransitions --> GenerateTrajectories["generate_trajectories()"]
    GenerateTrajectories --> FlattenWithRew
```

### Trajectory Flattening

The `flatten_trajectories()` function converts episode data into individual transitions by:

1. Extracting `(obs[t], acts[t], obs[t+1])` tuples from trajectories
2. Setting `dones[t] = trajectory.terminal` for final timesteps  
3. Preserving info dictionaries for each transition
4. Concatenating data from multiple trajectories

This transformation enables algorithms that work on individual transitions rather than complete episodes.

Sources: [src/imitation/data/rollout.py:563-621]()

### Direct Transition Generation

For algorithms requiring transition data, `generate_transitions()` provides a direct path:

```python
def generate_transitions(
    policy: AnyPolicy,
    venv: VecEnv, 
    n_timesteps: int,
    rng: np.random.Generator,
    truncate: bool = True
) -> TransitionsWithRew
```

This combines trajectory generation with flattening and optional truncation to exact sample counts.

Sources: [src/imitation/data/rollout.py:624-666]()

## Integration with Training Systems

The data management system integrates with the broader training infrastructure through standardized interfaces.

**Data Flow Integration**
```mermaid
flowchart TB
    subgraph "Data Generation"
        ExpertPolicy["Expert Policy"] --> GenerateTrajectories
        Environment["VecEnv"] --> GenerateTrajectories
        GenerateTrajectories --> Trajectories["Trajectories"]
    end
    
    subgraph "Data Storage"
        Trajectories --> ReplayBuffer
        ReplayBuffer --> SampledTransitions["Sampled Transitions"]
    end
    
    subgraph "Training Algorithms"
        SampledTransitions --> BC["Behavioral Cloning"]
        SampledTransitions --> GAIL["GAIL/AIRL"]
        SampledTransitions --> DAgger["DAgger"]
        Trajectories --> PreferenceComparisons["Preference Comparisons"]
    end
    
    subgraph "Evaluation"
        Trajectories --> RolloutStats["rollout_stats()"]
        RolloutStats --> Metrics["Performance Metrics"]
    end
```

### Statistics and Analysis

The `rollout_stats()` function computes comprehensive statistics from trajectory data:

- Episode returns (min, mean, std, max)
- Trajectory lengths  
- Monitor-based metrics (when available)
- Sample counts

This provides standardized evaluation metrics across different algorithms and environments.

Sources: [src/imitation/data/rollout.py:509-561]()

### Unwrapping and Preprocessing

The system supports environment wrapper unwrapping through `unwrap_traj()`, which uses `RolloutInfoWrapper`-captured data to retrieve original observations and rewards, bypassing wrapper modifications during evaluation.

Sources: [src/imitation/data/rollout.py:30-54]()

---

# Page: Data Types and Structures

# Data Types and Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/imitation/data/buffer.py](src/imitation/data/buffer.py)
- [src/imitation/data/types.py](src/imitation/data/types.py)

</details>



This document covers the fundamental data types and structures used throughout the imitation learning library for representing observations, trajectories, transitions, and managing data storage. These core abstractions provide the foundation for all algorithms and data processing pipelines.

For information about how these data types are used in specific algorithms, see [Core Algorithms](#3). For details on trajectory generation and rollout collection, see [Rollouts and Trajectory Generation](#4.2).

## Core Observation Types

The library supports both simple array observations and complex dictionary-based observations through a unified type system.

### Observation Type Union

The fundamental observation type is defined as a union that can handle both simple and complex observation spaces:

```python
Observation = Union[np.ndarray, DictObs]
```

This allows algorithms to work seamlessly with environments that have either Box observation spaces (represented as `np.ndarray`) or Dict observation spaces (represented as `DictObs`).

**Sources:** [src/imitation/data/types.py:208]()

### DictObs Class

The `DictObs` class provides a sophisticated wrapper for dictionary-based observations that behaves similarly to NumPy arrays for indexing and slicing operations.

| Method | Purpose | Example Usage |
|--------|---------|---------------|
| `__len__()` | Returns first dimension length | `len(dict_obs)` |
| `__getitem__()` | Indexing/slicing by first dimension | `dict_obs[0:5]` |
| `__iter__()` | Iterate over first dimension | `for obs in dict_obs` |
| `get(key)` | Access underlying array | `dict_obs.get("image")` |
| `stack()` | Stack multiple DictObs | `DictObs.stack([obs1, obs2])` |
| `concatenate()` | Concatenate DictObs | `DictObs.concatenate([obs1, obs2])` |

Key features include:
- **Shape and dtype properties**: Access metadata without unwrapping [src/imitation/data/types.py:134-141]()
- **Array-like operations**: Slicing and indexing operate on the first dimension of all constituent arrays [src/imitation/data/types.py:95-124]()
- **Utility functions**: Static methods for stacking and concatenating multiple DictObs instances [src/imitation/data/types.py:184-202]()

**Sources:** [src/imitation/data/types.py:37-203]()

## Trajectory Data Structures

Trajectories represent complete sequences of agent interactions with the environment, typically corresponding to full or partial episodes.

### Core Trajectory Types

```mermaid
classDiagram
    class Trajectory {
        +obs: Observation
        +acts: np.ndarray
        +infos: Optional[np.ndarray] 
        +terminal: bool
        +__len__(): int
        +__eq__(other): bool
    }
    
    class TrajectoryWithRew {
        +rews: np.ndarray
        +__post_init__()
    }
    
    Trajectory <|-- TrajectoryWithRew
    
    note for Trajectory "obs.shape = (T+1, ...)<br/>acts.shape = (T, ...)<br/>infos.shape = (T,)"
    note for TrajectoryWithRew "rews.shape = (T,)<br/>dtype = float"
```

### Trajectory Class Structure

The base `Trajectory` class enforces key invariants:
- **Observation count**: Always one more observation than actions (T+1 vs T) [src/imitation/data/types.py:395-399]()
- **Info alignment**: When present, info dicts align with actions [src/imitation/data/types.py:400-404]()
- **Non-empty requirement**: Must contain at least one action [src/imitation/data/types.py:405-406]()

The `terminal` field indicates whether the trajectory ends in a terminal state, important for distinguishing complete episodes from trajectory fragments [src/imitation/data/types.py:353-358]().

**Sources:** [src/imitation/data/types.py:335-441]()

## Transition Data Structures

Transitions represent individual timesteps and are the fundamental unit for most learning algorithms.

### Transition Hierarchy

```mermaid
classDiagram
    class TransitionsMinimal {
        +obs: Observation
        +acts: np.ndarray
        +infos: np.ndarray
        +__len__(): int
        +__getitem__(key): Dict or TransitionsMinimal
    }
    
    class Transitions {
        +next_obs: Observation
        +dones: np.ndarray
        +__post_init__()
    }
    
    class TransitionsWithRew {
        +rews: np.ndarray
        +__post_init__()
    }
    
    TransitionsMinimal <|-- Transitions
    Transitions <|-- TransitionsWithRew
    
    class "th_data.Dataset" as Dataset
    Dataset <|-- TransitionsMinimal
```

### Key Features

- **PyTorch Dataset compatibility**: All transition classes inherit from `torch.utils.data.Dataset` [src/imitation/data/types.py:481]()
- **Flexible indexing**: Integer indexing returns dictionaries, slice indexing returns new transition objects [src/imitation/data/types.py:558-576]()
- **Custom collation**: Special `transitions_collate_fn` handles dictionary observations in DataLoader [src/imitation/data/types.py:447-474]()

### Validation Rules

| Class | Additional Validations |
|-------|----------------------|
| `Transitions` | `obs.shape == next_obs.shape`, `obs.dtype == next_obs.dtype` |
| `TransitionsWithRew` | `rews.shape == (batch_size,)`, `rews.dtype` is float |

**Sources:** [src/imitation/data/types.py:477-638]()

## Buffer and Storage Systems

The library provides efficient buffer implementations for storing and sampling transition data during training.

### Buffer Architecture

```mermaid
graph TB
    subgraph "Generic Storage"
        Buffer["Buffer<br/>(Generic FIFO)"]
        BufferMethods["store()<br/>sample()<br/>size()"]
    end
    
    subgraph "Transition-Specific"
        ReplayBuffer["ReplayBuffer<br/>(Transitions)"]
        ReplayMethods["store(Transitions)<br/>sample() → Transitions"]
    end
    
    subgraph "Data Flow"
        RawData["Raw Arrays<br/>{key: np.ndarray}"]
        TransitionData["Transition Objects<br/>(Transitions)"]
    end
    
    Buffer --> BufferMethods
    ReplayBuffer --> ReplayMethods
    Buffer -.-> ReplayBuffer
    RawData --> Buffer
    TransitionData --> ReplayBuffer
    ReplayBuffer --> TransitionData
```

### Buffer Class Features

The generic `Buffer` class provides:
- **FIFO ring buffer**: Fixed capacity with automatic wraparound [src/imitation/data/buffer.py:30-86]()
- **Shape validation**: Enforces consistent array shapes and dtypes [src/imitation/data/buffer.py:180-182]()
- **Sampling with replacement**: Uniform random sampling from stored data [src/imitation/data/buffer.py:216-232]()

### ReplayBuffer Specialization

The `ReplayBuffer` class specializes Buffer for transition data:
- **Type safety**: Only accepts and returns `Transitions` objects [src/imitation/data/buffer.py:385-395]()
- **Automatic shape inference**: Can infer shapes from VecEnv or from provided data [src/imitation/data/buffer.py:246-314]()
- **Easy construction**: Factory method `from_data()` for creating buffers from existing transitions [src/imitation/data/buffer.py:332-383]()

**Sources:** [src/imitation/data/buffer.py:1-417]()

## Type System and Utilities

### Type Definitions and Aliases

The library defines several important type aliases and utility types:

```python
# Core type variables
AnyPath = Union[str, bytes, os.PathLike]
AnyTensor = Union[np.ndarray, th.Tensor]
Observation = Union[np.ndarray, DictObs]

# Trajectory pairs for preference learning
TrajectoryPair = Pair[Trajectory]
TrajectoryWithRewPair = Pair[TrajectoryWithRew]

# Transition mappings for flexible interfaces
TransitionMapping = TypedDict with obs, acts, next_obs, dones, rew
```

### Utility Functions

| Function | Purpose | Key Use Case |
|----------|---------|--------------|
| `concatenate_maybe_dictobs()` | Concatenate observations regardless of type | Combining trajectory data |
| `stack_maybe_dictobs()` | Stack observations regardless of type | Batching for neural networks |
| `maybe_unwrap_dictobs()` | Convert DictObs to dict when needed | Interface with libraries expecting dicts |
| `dataclass_quick_asdict()` | Fast dataclass to dict conversion | Avoiding expensive deep copies |

### Data Flow Through Type System

```mermaid
graph LR
    subgraph "Raw Environment Data"
        EnvObs["gym.Env.observation_space<br/>Box | Dict"]
        EnvActs["gym.Env.action_space<br/>Discrete | Box | MultiDiscrete"]
    end
    
    subgraph "Imitation Data Types"
        ObsType["Observation<br/>np.ndarray | DictObs"]
        TrajType["Trajectory<br/>obs, acts, infos, terminal"]
        TransType["Transitions<br/>obs, acts, next_obs, dones"]
    end
    
    subgraph "Storage & Processing"
        BufferType["Buffer | ReplayBuffer<br/>FIFO storage"]
        DatasetType["torch.utils.data.Dataset<br/>Training batches"]
    end
    
    EnvObs --> ObsType
    EnvActs --> TrajType
    ObsType --> TrajType
    TrajType --> TransType
    TransType --> BufferType
    TransType --> DatasetType
```

**Sources:** [src/imitation/data/types.py:30-35](), [src/imitation/data/types.py:218-296](), [src/imitation/data/types.py:315-332]()

---

# Page: Rollouts and Trajectory Generation

# Rollouts and Trajectory Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/5a_train_preference_comparisons_with_cnn.ipynb](docs/tutorials/5a_train_preference_comparisons_with_cnn.ipynb)
- [docs/tutorials/6_train_mce.ipynb](docs/tutorials/6_train_mce.ipynb)
- [src/imitation/data/rollout.py](src/imitation/data/rollout.py)
- [src/imitation/policies/exploration_wrapper.py](src/imitation/policies/exploration_wrapper.py)
- [tests/data/test_rollout.py](tests/data/test_rollout.py)
- [tests/data/test_types.py](tests/data/test_types.py)
- [tests/policies/test_exploration_wrapper.py](tests/policies/test_exploration_wrapper.py)

</details>



This document covers the rollout system that generates trajectory data by executing policies in environments. The system is responsible for collecting sequences of observations, actions, and rewards from policy-environment interactions, which serve as the foundation for all imitation learning algorithms in the library.

For information about the data structures used to represent trajectories, see [Data Types and Structures](#4.1). For details on training scripts that orchestrate rollout collection, see [Training Scripts](#5.1).

## Purpose and Scope

The rollout system transforms policies into trajectory data through environment interaction. It handles the complexity of vectorized environments, manages partial trajectory accumulation, applies termination conditions, and provides statistical analysis of collected data. The system supports various policy types and provides both high-level convenience functions and low-level building blocks for custom rollout scenarios.

## System Overview

The rollout system operates through a pipeline that converts policies and environments into structured trajectory data:

```mermaid
graph TB
    subgraph "Policy Input Layer"
        BaseAlgorithm["BaseAlgorithm<br/>(SB3 algorithms)"]
        BasePolicy["BasePolicy<br/>(SB3 policies)"]
        PolicyCallable["PolicyCallable<br/>(custom functions)"]
        RandomPolicy["None<br/>(random actions)"]
    end
    
    subgraph "Policy Abstraction"
        PolicyToCallable["policy_to_callable()<br/>Standardization"]
    end
    
    subgraph "Trajectory Collection Engine"
        GenerateTrajectories["generate_trajectories()<br/>Main collection loop"]
        TrajectoryAccumulator["TrajectoryAccumulator<br/>Step-by-step building"]
        TerminationFn["GenTrajTerminationFn<br/>Stopping conditions"]
    end
    
    subgraph "Data Processing"
        RolloutWrapper["rollout()<br/>High-level interface"]
        FlattenTrajs["flatten_trajectories()<br/>Convert to transitions"]
        RolloutStats["rollout_stats()<br/>Performance metrics"]
    end
    
    subgraph "Output Data"
        Trajectories["Sequence[TrajectoryWithRew]<br/>Complete episodes"]
        Transitions["TransitionsWithRew<br/>Flattened timesteps"]
        Statistics["Dict[str, float]<br/>Performance statistics"]
    end
    
    BaseAlgorithm --> PolicyToCallable
    BasePolicy --> PolicyToCallable
    PolicyCallable --> PolicyToCallable
    RandomPolicy --> PolicyToCallable
    
    PolicyToCallable --> GenerateTrajectories
    TrajectoryAccumulator --> GenerateTrajectories
    TerminationFn --> GenerateTrajectories
    
    GenerateTrajectories --> RolloutWrapper
    GenerateTrajectories --> FlattenTrajs
    GenerateTrajectories --> RolloutStats
    
    RolloutWrapper --> Trajectories
    FlattenTrajs --> Transitions
    RolloutStats --> Statistics
```

Sources: [src/imitation/data/rollout.py:1-758]()

## Core Components

### TrajectoryAccumulator

The `TrajectoryAccumulator` class builds trajectories incrementally, handling the complexity of vectorized environments where multiple episodes run in parallel:

```mermaid
graph TB
    subgraph "TrajectoryAccumulator Workflow"
        Init["__init__()<br/>Initialize empty containers"]
        AddStep["add_step(step_dict, key)<br/>Append timestep data"]
        AutoFinish["add_steps_and_auto_finish()<br/>Process VecEnv step results"]
        FinishTraj["finish_trajectory(key, terminal)<br/>Complete and return trajectory"]
    end
    
    subgraph "Internal State"
        PartialTrajs["partial_trajectories<br/>Dict[key -> List[step_dict]]"]
        StepDict["step_dict<br/>obs, acts, rews, infos"]
    end
    
    subgraph "VecEnv Integration"
        VecEnvStep["venv.step(actions)<br/>Returns obs, rews, dones, infos"]
        DoneHandling["Handle episode termination<br/>Extract terminal_observation"]
        KeyManagement["Environment index as key<br/>Track multiple episodes"]
    end
    
    Init --> PartialTrajs
    AddStep --> PartialTrajs
    AutoFinish --> AddStep
    AutoFinish --> FinishTraj
    VecEnvStep --> AutoFinish
    DoneHandling --> AutoFinish
    KeyManagement --> AddStep
```

The accumulator manages the complex logic of episode boundaries in vectorized environments, ensuring that terminal observations are properly captured and that new episodes are initialized correctly.

Sources: [src/imitation/data/rollout.py:57-188]()

### Policy Abstraction Layer

The `policy_to_callable` function standardizes different policy types into a uniform interface:

| Policy Type | Input Type | Conversion Strategy |
|-------------|------------|-------------------|
| `BaseAlgorithm` | SB3 algorithm | Use `.predict()` method with deterministic flag |
| `BasePolicy` | SB3 policy | Use `.predict()` method with state handling |
| `PolicyCallable` | Custom function | Pass through directly (deterministic flag ignored) |
| `None` | No policy | Generate random actions using `action_space.sample()` |

The function includes space compatibility checking and provides helpful error messages for common issues like observation space mismatches in image environments.

Sources: [src/imitation/data/rollout.py:288-380]()

### Termination Conditions

The system provides flexible termination conditions through the `GenTrajTerminationFn` type:

```mermaid
graph LR
    subgraph "Termination Condition Factories"
        MakeMinEpisodes["make_min_episodes(n)<br/>Stop after n episodes"]
        MakeMinTimesteps["make_min_timesteps(n)<br/>Stop after n timesteps"]
        MakeSampleUntil["make_sample_until()<br/>Combined conditions"]
    end
    
    subgraph "Termination Logic"
        EpisodeCount["Count complete episodes<br/>len(trajectories) >= n"]
        TimestepCount["Sum trajectory lengths<br/>Σlen(traj.obs)-1 >= n"]
        LogicalAnd["All conditions must be True<br/>Combined evaluation"]
    end
    
    MakeMinEpisodes --> EpisodeCount
    MakeMinTimesteps --> TimestepCount
    MakeSampleUntil --> LogicalAnd
    
    LogicalAnd --> EpisodeCount
    LogicalAnd --> TimestepCount
```

These termination conditions ensure unbiased sampling by continuing to collect data until all active environments complete their episodes, preventing bias towards shorter episodes.

Sources: [src/imitation/data/rollout.py:193-272]()

## Trajectory Generation Process

The main `generate_trajectories` function orchestrates the complete data collection process:

```mermaid
graph TB
    subgraph "Initialization Phase"
        PolicyConvert["Convert policy to callable<br/>policy_to_callable()"]
        VecEnvReset["Reset all environments<br/>venv.reset()"]
        InitAccumulator["Initialize TrajectoryAccumulator<br/>Seed with first observations"]
    end
    
    subgraph "Collection Loop"
        ActiveCheck["Check active environments<br/>np.any(active)"]
        GetActions["Get actions from policy<br/>get_actions(obs, state, dones)"]
        EnvStep["Step environments<br/>venv.step(acts)"]
        ProcessResults["Process step results<br/>trajectories_accum.add_steps_and_auto_finish()"]
        CheckTermination["Check termination condition<br/>sample_until(trajectories)"]
        UpdateActive["Update active environment mask<br/>active &= ~dones"]
    end
    
    subgraph "Finalization Phase"
        ShuffleResults["Shuffle trajectory order<br/>rng.shuffle(trajectories)"]
        ValidateShapes["Validate observation/action shapes<br/>Sanity checks"]
        ReturnResults["Return complete trajectories<br/>Sequence[TrajectoryWithRew]"]
    end
    
    PolicyConvert --> VecEnvReset
    VecEnvReset --> InitAccumulator
    InitAccumulator --> ActiveCheck
    
    ActiveCheck --> GetActions
    GetActions --> EnvStep
    EnvStep --> ProcessResults
    ProcessResults --> CheckTermination
    CheckTermination --> UpdateActive
    UpdateActive --> ActiveCheck
    
    CheckTermination --> ShuffleResults
    ShuffleResults --> ValidateShapes
    ValidateShapes --> ReturnResults
```

The process includes sophisticated handling of episode boundaries to avoid bias towards shorter episodes. When the termination condition is met, only environments with completed episodes are deactivated, while others continue until completion.

Sources: [src/imitation/data/rollout.py:382-507]()

## Data Analysis and Utilities

### Statistical Analysis

The `rollout_stats` function computes comprehensive statistics about collected trajectories:

```mermaid
graph LR
    subgraph "Input Trajectories"
        TrajSequence["Sequence[TrajectoryWithRew]<br/>Complete episodes"]
    end
    
    subgraph "Computed Metrics"
        EpisodeReturns["Episode returns<br/>sum(traj.rews)"]
        EpisodeLengths["Episode lengths<br/>len(traj.rews)"]
        MonitorReturns["Monitor returns<br/>From infos['episode']['r']"]
    end
    
    subgraph "Summary Statistics"
        MinMeanMaxStd["min, mean, std, max<br/>For each metric type"]
        TrajectoryCount["n_traj<br/>Total episode count"]
        MonitorReturnLen["monitor_return_len<br/>Available monitor episodes"]
    end
    
    TrajSequence --> EpisodeReturns
    TrajSequence --> EpisodeLengths  
    TrajSequence --> MonitorReturns
    
    EpisodeReturns --> MinMeanMaxStd
    EpisodeLengths --> MinMeanMaxStd
    MonitorReturns --> MinMeanMaxStd
    MinMeanMaxStd --> TrajectoryCount
    MinMeanMaxStd --> MonitorReturnLen
```

Sources: [src/imitation/data/rollout.py:509-561]()

### Data Conversion Functions

The system provides utilities to convert between trajectory and transition representations:

| Function | Purpose | Input Type | Output Type |
|----------|---------|------------|-------------|
| `flatten_trajectories` | Convert episodes to timesteps | `Sequence[Trajectory]` | `Transitions` |
| `flatten_trajectories_with_rew` | Include rewards in conversion | `Sequence[TrajectoryWithRew]` | `TransitionsWithRew` |
| `generate_transitions` | Direct transition generation | Policy + VecEnv | `TransitionsWithRew` |

These functions handle the conversion from episodic data (trajectories) to the timestep-based data (transitions) required by many algorithms.

Sources: [src/imitation/data/rollout.py:563-666]()

## High-Level Interface

The `rollout` function provides a convenient high-level interface with additional features:

```mermaid
graph TB
    subgraph "rollout() Function Features"
        GenerateCall["Call generate_trajectories()<br/>Core trajectory collection"]
        UnwrapOption["Optional unwrapping<br/>unwrap_traj() for each trajectory"]
        ExcludeInfos["Optional info exclusion<br/>Set infos=None to save memory"]
        VerboseStats["Optional verbose output<br/>Log rollout statistics"]
    end
    
    subgraph "Trajectory Unwrapping"
        RolloutInfoWrapper["Requires RolloutInfoWrapper<br/>Captures original obs/rews"]
        UnwrapTraj["unwrap_traj() function<br/>Extracts wrapped data"]
        OriginalData["Access to original rewards<br/>Bypass environment wrappers"]
    end
    
    GenerateCall --> UnwrapOption
    UnwrapOption --> ExcludeInfos
    ExcludeInfos --> VerboseStats
    
    UnwrapOption --> RolloutInfoWrapper
    RolloutInfoWrapper --> UnwrapTraj
    UnwrapTraj --> OriginalData
```

This interface handles common post-processing tasks and provides logging for debugging and monitoring purposes.

Sources: [src/imitation/data/rollout.py:668-726]()

---

# Page: Serialization and Registry System

# Serialization and Registry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/imitation/policies/serialize.py](src/imitation/policies/serialize.py)
- [src/imitation/rewards/serialize.py](src/imitation/rewards/serialize.py)
- [src/imitation/util/registry.py](src/imitation/util/registry.py)

</details>



This document covers the serialization and registry infrastructure used throughout the imitation learning library to save, load, and manage policies and reward functions. The system provides a unified interface for handling different types of serialized models while maintaining extensibility for custom implementations.

For information about the underlying data structures being serialized, see [Data Types and Structures](#4.1). For details on how these serialization mechanisms are used during training, see [Training Scripts](#5.1).

## Registry Architecture

The serialization system is built around a generic registry pattern that maps string identifiers to loader functions, enabling lazy loading and modular registration of different serialization backends.

### Core Registry Implementation

```mermaid
graph TB
    subgraph "Generic Registry System"
        Registry["Registry[T]<br/>src/imitation/util/registry.py"]
        DirectValues["_values: Dict[str, T]<br/>Direct object storage"]
        IndirectValues["_indirect: Dict[str, str]<br/>Import path storage"]
        LoadAttr["load_attr(name: str)<br/>Dynamic import function"]
    end
    
    subgraph "Registry Operations"
        RegisterMethod["register(key, value=None, indirect=None)<br/>Add entries to registry"]
        GetMethod["get(key: str) -> T<br/>Retrieve and lazy-load entries"]
        KeysMethod["keys() -> Iterable[str]<br/>List available keys"]
    end
    
    subgraph "Loader Function Builders"
        BuildSpace["build_loader_fn_require_space<br/>Wraps functions needing obs/action space"]
        BuildEnv["build_loader_fn_require_env<br/>Wraps functions needing VecEnv"]
    end
    
    Registry --> DirectValues
    Registry --> IndirectValues
    Registry --> LoadAttr
    
    RegisterMethod --> DirectValues
    RegisterMethod --> IndirectValues
    
    GetMethod --> DirectValues
    GetMethod --> IndirectValues
    GetMethod --> LoadAttr
    
    BuildSpace --> RegisterMethod
    BuildEnv --> RegisterMethod
    
    style Registry fill:#e1f5fe,stroke:#01579b,stroke-width:2px
```

The `Registry[T]` class supports two registration modes: direct value storage and indirect loading via import strings formatted as `"module:attribute"`. This enables registration of objects that may have heavy dependencies without importing them until needed.

**Sources:** [src/imitation/util/registry.py:23-77]()

### Policy and Reward Registry Systems

```mermaid
graph TB
    subgraph "Policy Registry System"
        PolicyRegistry["policy_registry: Registry[PolicyLoaderFn]<br/>src/imitation/policies/serialize.py:27"]
        PolicyLoaderFn["PolicyLoaderFn<br/>Callable[..., policies.BasePolicy]<br/>VecEnv + kwargs -> Policy"]
        LoadPolicy["load_policy(policy_type: str, venv: VecEnv, **kwargs)<br/>Main policy loading interface"]
    end
    
    subgraph "Policy Loader Types"
        RandomPolicy["'random' -> RandomPolicy"]
        ZeroPolicy["'zero' -> ZeroPolicy"]
        PPOFromFile["'ppo' -> load from file"]
        PPOFromHF["'ppo-huggingface' -> load from HuggingFace"]
        SACFromFile["'sac' -> load from file"]
        SACFromHF["'sac-huggingface' -> load from HuggingFace"]
    end
    
    subgraph "Reward Registry System"
        RewardRegistry["reward_registry: Registry[RewardFnLoaderFn]<br/>src/imitation/rewards/serialize.py:17"]
        RewardLoaderFn["RewardFnLoaderFn<br/>Callable[[str, VecEnv], RewardFn]<br/>Path + VecEnv -> RewardFn"]
        LoadReward["load_reward(reward_type: str, reward_path: str, venv: VecEnv)<br/>Main reward loading interface"]
    end
    
    subgraph "Reward Loader Types"
        ZeroReward["'zero' -> constant zero reward"]
        ShapedNet["'RewardNet_shaped' -> ShapedRewardNet"]
        UnshapedNet["'RewardNet_unshaped' -> strip ShapedRewardNet wrapper"]
        NormalizedNet["'RewardNet_normalized' -> NormalizedRewardNet"]
        UnnormalizedNet["'RewardNet_unnormalized' -> strip NormalizedRewardNet"]
        STDAddedNet["'RewardNet_std_added' -> AddSTDRewardWrapper"]
    end
    
    PolicyRegistry --> PolicyLoaderFn
    PolicyLoaderFn --> LoadPolicy
    LoadPolicy --> RandomPolicy
    LoadPolicy --> ZeroPolicy
    LoadPolicy --> PPOFromFile
    LoadPolicy --> PPOFromHF
    LoadPolicy --> SACFromFile
    LoadPolicy --> SACFromHF
    
    RewardRegistry --> RewardLoaderFn
    RewardLoaderFn --> LoadReward
    LoadReward --> ZeroReward
    LoadReward --> ShapedNet
    LoadReward --> UnshapedNet
    LoadReward --> NormalizedNet
    LoadReward --> UnnormalizedNet
    LoadReward --> STDAddedNet
    
    style PolicyRegistry fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    style RewardRegistry fill:#fff3e0,stroke:#e65100,stroke-width:2px
```

**Sources:** [src/imitation/policies/serialize.py:27-28](), [src/imitation/rewards/serialize.py:17](), [src/imitation/policies/serialize.py:155-179](), [src/imitation/rewards/serialize.py:263-282]()

## Policy Serialization System

The policy serialization system handles loading policies from various sources including local files, HuggingFace Hub, and built-in policy types.

### Policy Loading Architecture

| Policy Type | Loader Function | Arguments | Description |
|-------------|----------------|-----------|-------------|
| `random` | `RandomPolicy` | None | Random action selection |
| `zero` | `ZeroPolicy` | None | Always outputs zero actions |
| `ppo` | `_load_stable_baselines_from_file(PPO)` | `path` | PPO model from file |
| `sac` | `_load_stable_baselines_from_file(SAC)` | `path` | SAC model from file |
| `ppo-huggingface` | `_load_stable_baselines_from_huggingface(PPO)` | `env_name`, `organization` | PPO from HuggingFace |
| `sac-huggingface` | `_load_stable_baselines_from_huggingface(SAC)` | `env_name`, `organization` | SAC from HuggingFace |

The system automatically registers Stable Baselines3 algorithms defined in `STABLE_BASELINES_CLASSES` for both file-based and HuggingFace loading.

**Sources:** [src/imitation/policies/serialize.py:147-152](), [src/imitation/policies/serialize.py:123-131](), [src/imitation/policies/serialize.py:133-144]()

### Policy Saving Infrastructure

```mermaid
graph LR
    subgraph "Policy Saving Components"
        SaveStableModel["save_stable_model(output_dir, model, filename)<br/>Core saving function"]
        SavePolicyCallback["SavePolicyCallback<br/>Periodic saving during training"]
        ModelZip["model.zip<br/>Standard filename format"]
    end
    
    subgraph "Usage Context"
        TrainingLoop["RL Training Loop"]
        CallbackSystem["Stable Baselines3 Callback System"]
        EveryNTimesteps["EveryNTimesteps trigger"]
    end
    
    TrainingLoop --> SaveStableModel
    TrainingLoop --> SavePolicyCallback
    SavePolicyCallback --> CallbackSystem
    CallbackSystem --> EveryNTimesteps
    
    SaveStableModel --> ModelZip
    SavePolicyCallback --> SaveStableModel
    
    style SaveStableModel fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style SavePolicyCallback fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

The `SavePolicyCallback` integrates with Stable Baselines3's callback system to automatically save model checkpoints during training, creating timestamped directories with the format `{num_timesteps:012d}`.

**Sources:** [src/imitation/policies/serialize.py:182-201](), [src/imitation/policies/serialize.py:204-231]()

## Reward Serialization System

The reward serialization system handles loading reward networks with complex wrapper hierarchies and validation logic.

### Reward Network Wrapper Management

```mermaid
graph TB
    subgraph "Wrapper Validation System"
        ValidateStructure["_validate_wrapper_structure<br/>Checks wrapper prefixes"]
        StripWrappers["_strip_wrappers<br/>Removes specific wrapper types"]
        PrefixMatches["_prefix_matches<br/>Validates wrapper order"]
    end
    
    subgraph "Wrapper Types"
        ShapedWrapper["ShapedRewardNet<br/>Adds shaping term"]
        NormalizedWrapper["NormalizedRewardNet<br/>Normalizes outputs"]
        STDWrapper["AddSTDRewardWrapper<br/>Adds standard deviation"]
    end
    
    subgraph "Functional Conversion"
        MakeFunctional["_make_functional<br/>Converts RewardNet to RewardFn"]
        ValidateRewardFn["ValidateRewardFn<br/>Adds batch size validation"]
    end
    
    subgraph "Loading Process"
        TorchLoad["torch.load(path)<br/>Load serialized network"]
        RewardLoader["Reward loader function<br/>Combines validation + conversion"]
    end
    
    TorchLoad --> ValidateStructure
    TorchLoad --> StripWrappers
    
    ValidateStructure --> ShapedWrapper
    ValidateStructure --> NormalizedWrapper
    ValidateStructure --> STDWrapper
    
    ValidateStructure --> MakeFunctional
    StripWrappers --> MakeFunctional
    MakeFunctional --> ValidateRewardFn
    ValidateRewardFn --> RewardLoader
    
    PrefixMatches --> ValidateStructure
    
    style ValidateStructure fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    style MakeFunctional fill:#fff3e0,stroke:#e65100,stroke-width:2px
```

The reward loading system validates wrapper structures against acceptable prefixes and can selectively strip wrappers to access underlying networks. For example, `RewardNet_unshaped` strips `ShapedRewardNet` wrappers while `RewardNet_unnormalized` strips `NormalizedRewardNet` wrappers.

**Sources:** [src/imitation/rewards/serialize.py:115-171](), [src/imitation/rewards/serialize.py:50-78](), [src/imitation/rewards/serialize.py:81-91]()

### Reward Registry Entries

| Registry Key | Wrapper Requirements | Function Call | Description |
|-------------|---------------------|---------------|-------------|
| `RewardNet_shaped` | `(ShapedRewardNet,)` | `predict()` | Shaped reward network |
| `RewardNet_unshaped` | Any, strips `ShapedRewardNet` | `predict()` | Unshaped reward network |
| `RewardNet_normalized` | `(NormalizedRewardNet,)` | `predict_processed(update_stats=False)` | Normalized reward network |
| `RewardNet_unnormalized` | Any, strips `NormalizedRewardNet` | `predict()` | Unnormalized reward network |
| `RewardNet_std_added` | `(AddSTDRewardWrapper,)` or `(NormalizedRewardNet, AddSTDRewardWrapper,)` | `predict_processed()` | Reward with std deviation |
| `zero` | N/A | Direct function | Always returns zero |

**Sources:** [src/imitation/rewards/serialize.py:190-259]()

## Extensibility and Custom Registration

The registry system is designed for extensibility, allowing users to register custom policy and reward loaders.

### Registration Patterns

```python
# Direct value registration
policy_registry.register("custom_policy", value=my_policy_loader)

# Indirect registration with lazy loading  
policy_registry.register("custom_policy", indirect="my_module:my_policy_loader")

# Using builder functions for standard interfaces
policy_registry.register(
    "space_policy", 
    value=registry.build_loader_fn_require_space(MyPolicyClass)
)
```

The `build_loader_fn_require_space` and `build_loader_fn_require_env` functions create standardized loader function signatures from classes that require observation/action spaces or environments respectively.

**Sources:** [src/imitation/util/registry.py:79-99]()

### Custom Loader Requirements

Policy loaders must conform to the `PolicyLoaderFn` signature, taking a `VecEnv` as the first argument followed by arbitrary keyword arguments:

```python
PolicyLoaderFn = Callable[..., policies.BasePolicy]
```

Reward loaders must conform to the `RewardFnLoaderFn` signature:

```python
RewardFnLoaderFn = Callable[[str, VecEnv], reward_function.RewardFn]
```

**Sources:** [src/imitation/policies/serialize.py:21-25](), [src/imitation/rewards/serialize.py:15]()

## Usage Patterns

The serialization system is primarily accessed through the high-level loading functions:

```python
# Load a policy
policy = load_policy("ppo", venv, path="/path/to/model")
policy = load_policy("ppo-huggingface", venv, env_name="CartPole-v1")

# Load a reward function
reward_fn = load_reward("RewardNet_shaped", "/path/to/reward.pt", venv)
reward_fn = load_reward("zero", "", venv)  # Path ignored for zero reward
```

Both functions use their respective registries to dispatch to the appropriate loader function, providing a uniform interface regardless of the underlying serialization mechanism.

**Sources:** [src/imitation/policies/serialize.py:155-179](), [src/imitation/rewards/serialize.py:263-282]()

---

# Page: Demonstrations and Data Loading

# Demonstrations and Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [src/imitation/scripts/ingredients/demonstrations.py](src/imitation/scripts/ingredients/demonstrations.py)
- [tests/algorithms/test_base.py](tests/algorithms/test_base.py)
- [tests/data/test_buffer.py](tests/data/test_buffer.py)

</details>



This document covers the demonstration loading system in the imitation learning library, which provides expert demonstrations to training algorithms from multiple data sources. The system is implemented as a Sacred ingredient that can load demonstrations from local files, the HuggingFace Hub, or generate them dynamically from expert policies.

For information about the core data types used to represent demonstrations, see [Data Types and Structures](#4.1). For details about trajectory generation and rollout mechanics, see [Rollouts and Trajectory Generation](#4.2). For policy and reward serialization, see [Serialization and Registry System](#4.3).

## Overview

The demonstration loading system centers around the `demonstrations_ingredient` Sacred component, which provides a unified interface for accessing expert demonstrations regardless of their source. The system supports three primary data sources and handles demonstration constraints, validation, and format conversion automatically.

### Demonstration Data Flow

```mermaid
graph TD
    subgraph "Data Sources"
        LocalFiles[LocalFiles<br/>"*.npz files"]
        HuggingFace[HuggingFace<br/>"Dataset Hub"]
        ExpertPolicy[ExpertPolicy<br/>"Policy callable"]
    end
    
    subgraph "demonstrations_ingredient"
        GetExpertTrajs[get_expert_trajectories]
        ConstrainDemos[_constrain_number_of_demos]
        LoadLocal[serialize.load]
        DownloadHF[_download_expert_rollouts]
        GenerateTrajs[_generate_expert_trajs]
    end
    
    subgraph "Configuration"
        SacredConfig["Sacred Config<br/>source, path, n_expert_demos"]
        EnvIngredient[environment_ingredient]
        ExpertIngredient[expert_ingredient]
        LoggingIngredient[logging_ingredient]
    end
    
    subgraph "Output"
        Trajectories["Sequence[types.Trajectory]"]
    end
    
    subgraph "Downstream Algorithms"
        BC["Behavioral Cloning"]
        DAgger["DAgger"]
        GAIL["GAIL/AIRL"]
        PrefComp["Preference Comparisons"]
    end
    
    LocalFiles --> LoadLocal
    HuggingFace --> DownloadHF
    ExpertPolicy --> GenerateTrajs
    
    LoadLocal --> GetExpertTrajs
    DownloadHF --> GetExpertTrajs
    GenerateTrajs --> GetExpertTrajs
    
    GetExpertTrajs --> ConstrainDemos
    ConstrainDemos --> Trajectories
    
    SacredConfig --> GetExpertTrajs
    EnvIngredient --> GenerateTrajs
    ExpertIngredient --> GenerateTrajs
    LoggingIngredient --> GetExpertTrajs
    
    Trajectories --> BC
    Trajectories --> DAgger
    Trajectories --> GAIL
    Trajectories --> PrefComp
```

**Sources:** [src/imitation/scripts/ingredients/demonstrations.py:1-175]()

## Sacred Ingredient Configuration

The `demonstrations_ingredient` is a Sacred ingredient that manages configuration and dependencies for demonstration loading. It depends on three other ingredients to access the environment, expert policy, and logging infrastructure.

### Ingredient Dependencies

```mermaid
graph TD
    subgraph "demonstrations_ingredient"
        DemoConfig["@demonstrations_ingredient.config<br/>source, path, loader_kwargs<br/>organization, algo_name<br/>n_expert_demos"]
        DemoFastConfig["@demonstrations_ingredient.named_config<br/>fast: n_expert_demos=10"]
        GetExpertTrajs["@demonstrations_ingredient.capture<br/>get_expert_trajectories"]
    end
    
    subgraph "Dependencies"
        ExpertIngredient["expert_ingredient<br/>get_expert_policy"]
        LoggingIngredient["logging_ingredient<br/>logger configuration"]
        EnvironmentIngredient["environment_ingredient<br/>make_rollout_venv"]
    end
    
    subgraph "External Libraries"
        Sacred["sacred<br/>Ingredient, config, capture"]
        Datasets["datasets<br/>load_dataset"]
        HuggingFaceSB3["huggingface_sb3<br/>ModelName, ModelRepoId"]
    end
    
    ExpertIngredient --> DemoConfig
    LoggingIngredient --> DemoConfig
    EnvironmentIngredient --> DemoConfig
    
    Sacred --> DemoConfig
    Datasets --> GetExpertTrajs
    HuggingFaceSB3 --> GetExpertTrajs
```

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `source` | `str` | `"generated"` | Data source: `"local"`, `"huggingface"`, or `"generated"` |
| `path` | `Optional[str]` | `None` | Local file path or HuggingFace repo ID |
| `loader_kwargs` | `Dict[str, Any]` | `{"split": "train"}` | Parameters passed to `datasets.load_dataset` |
| `organization` | `str` | `"HumanCompatibleAI"` | HuggingFace organization name for repo deduction |
| `algo_name` | `str` | `"ppo"` | Algorithm name for HuggingFace repo deduction |
| `n_expert_demos` | `Optional[int]` | `None` | Number of demonstrations to use (None = all available) |

**Sources:** [src/imitation/scripts/ingredients/demonstrations.py:30-52](), [src/imitation/scripts/ingredients/demonstrations.py:54-59]()

## Local File Loading

Local file loading reads serialized trajectory data from disk using the imitation library's serialization system. This is the most straightforward loading method for pre-collected demonstration data.

### Local Loading Process

```mermaid
graph LR
    subgraph "Input Validation"
        CheckPath["source == 'local'<br/>path is not None"]
    end
    
    subgraph "File Loading"
        SerializeLoad["serialize.load(path)"]
        PickledData["Pickled Sequence[Trajectory]"]
    end
    
    subgraph "Constraint Application"
        ConstrainDemos["_constrain_number_of_demos"]
        ValidatedDemos["Validated Trajectories"]
    end
    
    CheckPath --> SerializeLoad
    SerializeLoad --> PickledData
    PickledData --> ConstrainDemos
    ConstrainDemos --> ValidatedDemos
```

The local loading implementation validates that a path is provided and raises a `ValueError` if missing. It then loads the data using the standard serialization system and applies demonstration count constraints.

**Sources:** [src/imitation/scripts/ingredients/demonstrations.py:80-85]()

## HuggingFace Hub Integration

The system integrates with the HuggingFace Dataset Hub to access pre-trained models and their associated demonstration data. It supports both explicit repo specification and automatic repo ID deduction based on environment and algorithm names.

### HuggingFace Loading Architecture

```mermaid
graph TD
    subgraph "Repo ID Resolution"
        ExplicitPath["Explicit path provided<br/>repo_id = path"]
        AutoDeduction["Path is None<br/>Deduce from env + algo"]
        ModelName["hfsb3.ModelName<br/>(algo_name, env_name)"]
        ModelRepoId["hfsb3.ModelRepoId<br/>(organization, model_name)"]
    end
    
    subgraph "Dataset Loading"
        LoadDataset["datasets.load_dataset<br/>(repo_id, **loader_kwargs)"]
        HFDataset["HuggingFace Dataset"]
        TrajectorySequence["huggingface_utils.TrajectoryDatasetSequence"]
    end
    
    subgraph "Configuration Sources"
        Environment["environment['gym_id']"]
        Organization["organization config"]
        AlgoName["algo_name config"]
        LoaderKwargs["loader_kwargs config"]
    end
    
    ExplicitPath --> LoadDataset
    AutoDeduction --> ModelName
    Environment --> ModelName
    AlgoName --> ModelName
    ModelName --> ModelRepoId
    Organization --> ModelRepoId
    ModelRepoId --> LoadDataset
    LoaderKwargs --> LoadDataset
    
    LoadDataset --> HFDataset
    HFDataset --> TrajectorySequence
```

The automatic repo ID deduction uses the `huggingface_sb3` library to construct standardized model names and repository identifiers based on the algorithm and environment configuration.

**Sources:** [src/imitation/scripts/ingredients/demonstrations.py:155-174]()

## Generated Demonstrations

When demonstrations are not available from external sources, the system can generate them dynamically by rolling out an expert policy in the configured environment. This approach provides fresh demonstrations but requires an expert policy to be available.

### Generation Process Flow

```mermaid
graph TD
    subgraph "Validation"
        CheckDemos["n_expert_demos is not None<br/>raise ValueError if None"]
    end
    
    subgraph "Environment Setup"
        MakeVenv["environment.make_rollout_venv()"]
        VecEnv["Vectorized Environment"]
    end
    
    subgraph "Policy Access"
        GetExpert["expert.get_expert_policy(env)"]
        ExpertPolicy["Expert Policy Callable"]
    end
    
    subgraph "Trajectory Generation"
        MakeSampleUntil["rollout.make_sample_until<br/>(min_episodes=n_expert_demos)"]
        RolloutCall["rollout.rollout<br/>(policy, env, sample_until, rng)"]
        GeneratedTrajs["Generated Trajectories"]
    end
    
    CheckDemos --> MakeVenv
    MakeVenv --> VecEnv
    VecEnv --> GetExpert
    GetExpert --> ExpertPolicy
    ExpertPolicy --> MakeSampleUntil
    MakeSampleUntil --> RolloutCall
    RolloutCall --> GeneratedTrajs
```

The generation process requires `n_expert_demos` to be explicitly specified and uses the rollout system to generate the requested number of episode trajectories from the expert policy.

**Sources:** [src/imitation/scripts/ingredients/demonstrations.py:124-152]()

## Data Constraints and Validation

The system applies consistent validation and constraints to demonstrations regardless of their source. The primary constraint mechanism limits the number of demonstrations used for training.

### Constraint Application Logic

```mermaid
graph TD
    subgraph "Input Processing"
        InputDemos["Input: Sequence[Trajectory]"]
        InputCount["n_expert_demos: Optional[int]"]
    end
    
    subgraph "Constraint Logic"
        CheckNone{"n_expert_demos is None?"}
        CheckAvailable{"len(demos) < n_expert_demos?"}
        CheckExcess{"len(demos) > n_expert_demos?"}
        ReturnAll["Return all demos"]
        RaiseError["Raise ValueError<br/>Insufficient demos"]
        LogWarning["Log warning about truncation"]
        TruncateDemos["Return demos[:n_expert_demos]"]
        ReturnExact["Return demos (exact match)"]
    end
    
    InputDemos --> CheckNone
    InputCount --> CheckNone
    CheckNone -->|"Yes"| ReturnAll
    CheckNone -->|"No"| CheckAvailable
    CheckAvailable -->|"Yes"| RaiseError
    CheckAvailable -->|"No"| CheckExcess
    CheckExcess -->|"Yes"| LogWarning
    LogWarning --> TruncateDemos
    CheckExcess -->|"No"| ReturnExact
```

The constraint system ensures that:
- When `n_expert_demos` is `None`, all available demonstrations are returned
- When insufficient demonstrations are available, a `ValueError` is raised
- When excess demonstrations are available, only the first `n_expert_demos` are used with a warning logged

**Sources:** [src/imitation/scripts/ingredients/demonstrations.py:100-122]()

## Usage Patterns

The demonstration loading system is typically used within Sacred-based training scripts where the `demonstrations_ingredient` is included as a dependency. The main entry point `get_expert_trajectories()` is decorated with `@demonstrations_ingredient.capture` to automatically receive configuration parameters.

### Integration Example Structure

| Component | Role | Key Functions |
|-----------|------|---------------|
| `demonstrations_ingredient` | Configuration management | `@config`, `@named_config` |
| `get_expert_trajectories()` | Main entry point | Source routing, validation |
| `_constrain_number_of_demos()` | Data validation | Count constraints, logging |
| `serialize.load()` | Local file access | Pickle deserialization |
| `datasets.load_dataset()` | HuggingFace access | Remote dataset loading |
| `rollout.rollout()` | Trajectory generation | Expert policy execution |

**Sources:** [src/imitation/scripts/ingredients/demonstrations.py:61-98]()

---

# Page: Training and Execution

# Training and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/imitation/scripts/analyze.py](src/imitation/scripts/analyze.py)
- [src/imitation/scripts/config/analyze.py](src/imitation/scripts/config/analyze.py)
- [src/imitation/scripts/config/parallel.py](src/imitation/scripts/config/parallel.py)
- [src/imitation/scripts/config/train_imitation.py](src/imitation/scripts/config/train_imitation.py)
- [src/imitation/scripts/config/train_rl.py](src/imitation/scripts/config/train_rl.py)
- [src/imitation/scripts/parallel.py](src/imitation/scripts/parallel.py)
- [src/imitation/scripts/train_imitation.py](src/imitation/scripts/train_imitation.py)
- [src/imitation/scripts/train_rl.py](src/imitation/scripts/train_rl.py)
- [src/imitation/util/sacred.py](src/imitation/util/sacred.py)
- [tests/scripts/test_scripts.py](tests/scripts/test_scripts.py)

</details>



This document covers the training orchestration and execution infrastructure that coordinates experiments across all imitation learning algorithms in the library. The system provides standardized interfaces for running single experiments, parallel hyperparameter searches, and analyzing results at scale.

For information about specific algorithm implementations, see [Core Algorithms](#3). For data flow and storage mechanisms, see [Data Management](#4). For build and testing infrastructure, see [Infrastructure and Development](#6).

## System Overview

The training and execution system is built around the Sacred experimental framework, providing reproducible experiment management with automatic logging, configuration management, and result tracking. The system supports single-run training scripts, parallel execution via Ray Tune, and comprehensive result analysis.

**Training and Execution Architecture**

```mermaid
graph TB
    subgraph "Sacred Framework Core"
        SE["Sacred Experiments<br/>train_*_ex"]
        SC["Sacred Configuration<br/>Ingredients System"]
        SL["Sacred Logging<br/>FileStorageObserver"]
    end
    
    subgraph "Training Scripts"
        TRL["train_rl.py<br/>RL from scratch"]
        TIM["train_imitation.py<br/>BC/DAgger/SQIL"]
        TAD["train_adversarial.py<br/>GAIL/AIRL"]
        TPC["train_preference_comparisons.py<br/>Preference Learning"]
        EP["eval_policy.py<br/>Policy Evaluation"]
    end
    
    subgraph "Parallel Execution"
        PAR["parallel.py<br/>Ray Tune Integration"]
        RAY["Ray Framework<br/>Distributed Computing"]
        TUNE["Hyperparameter Search<br/>Optuna/GridSearch"]
    end
    
    subgraph "Analysis & Results"
        ANA["analyze.py<br/>Result Aggregation"]
        TB["TensorBoard<br/>Logging Integration"]
        CSV["CSV/LaTeX Export<br/>Statistical Analysis"]
    end
    
    SC --> TRL
    SC --> TIM
    SC --> TAD
    SC --> TPC
    SC --> EP
    
    SE --> TRL
    SE --> TIM
    SE --> TAD
    SE --> TPC
    SE --> EP
    
    TRL --> SL
    TIM --> SL
    TAD --> SL
    TPC --> SL
    EP --> SL
    
    PAR --> RAY
    PAR --> TUNE
    PAR --> TRL
    PAR --> TIM
    PAR --> TAD
    PAR --> TPC
    
    SL --> ANA
    ANA --> TB
    ANA --> CSV
    
    style SE fill:#e8f5e8
    style PAR fill:#f3e5f5
    style ANA fill:#e3f2fd
```

Sources: [src/imitation/scripts/parallel.py:1-262](), [src/imitation/scripts/train_rl.py:1-176](), [src/imitation/scripts/train_imitation.py:1-197](), [src/imitation/scripts/analyze.py:1-325]()

## Core Training Scripts

The library provides five main training scripts, each implemented as Sacred experiments with standardized interfaces and configuration management.

### Training Script Architecture

```mermaid
graph LR
    subgraph "Script Components"
        MAIN["@*_ex.main<br/>Main Function"]
        CONFIG["@*_ex.config<br/>Default Config"]
        NAMED["@*_ex.named_config<br/>Environment Presets"]
        CMD["@*_ex.command<br/>Algorithm Variants"]
    end
    
    subgraph "Sacred Ingredients"
        ENV["environment_ingredient<br/>Gym Environment Setup"]
        DEMO["demonstrations_ingredient<br/>Expert Data Loading"]
        RL_ING["rl_ingredient<br/>RL Algorithm Config"]
        BC_ING["bc_ingredient<br/>BC Training Config"]
        LOG["logging_ingredient<br/>Output Management"]
    end
    
    subgraph "Core Functionality"
        VENV["VecEnv Creation<br/>environment.make_venv()"]
        ALGO["Algorithm Training<br/>*.train() or *.learn()"]
        EVAL["Policy Evaluation<br/>policy_evaluation.eval_policy()"]
        SAVE["Artifact Saving<br/>Policies/Rollouts/Metrics"]
    end
    
    CONFIG --> MAIN
    NAMED --> CONFIG
    CMD --> MAIN
    
    ENV --> VENV
    DEMO --> ALGO
    RL_ING --> ALGO
    BC_ING --> ALGO
    LOG --> SAVE
    
    MAIN --> VENV
    MAIN --> ALGO
    MAIN --> EVAL
    MAIN --> SAVE
```

Sources: [src/imitation/scripts/train_rl.py:32-165](), [src/imitation/scripts/train_imitation.py:57-186](), [src/imitation/scripts/config/train_rl.py:16-24](), [src/imitation/scripts/config/train_imitation.py:13-24]()

### Individual Training Scripts

| Script | Purpose | Key Commands | Configuration |
|--------|---------|--------------|---------------|
| `train_rl.py` | RL from scratch for expert generation | `train_rl` | Environment, RL algorithm, reward type |
| `train_imitation.py` | Imitation learning algorithms | `bc`, `dagger`, `sqil` | Demonstrations, BC config, expert policy |
| `train_adversarial.py` | Adversarial methods | `gail`, `airl` | Discriminator config, generator training |
| `train_preference_comparisons.py` | Preference-based learning | `train_preference_comparisons` | Preference gathering, reward training |
| `eval_policy.py` | Policy evaluation and rollout generation | `eval_policy` | Policy path, evaluation metrics |

**Key Training Functions:**

- [`train_rl.train_rl()`][src/imitation/scripts/train_rl.py:33-165]() - Main RL training with reward wrapping and checkpointing
- [`train_imitation.bc()`][src/imitation/scripts/train_imitation.py:58-92]() - Behavioral Cloning training
- [`train_imitation.dagger()`][src/imitation/scripts/train_imitation.py:95-152]() - DAgger interactive training
- [`train_imitation.sqil()`][src/imitation/scripts/train_imitation.py:155-186]() - SQIL reinforcement learning from demonstrations

Sources: [src/imitation/scripts/train_rl.py:32-165](), [src/imitation/scripts/train_imitation.py:57-186](), [tests/scripts/test_scripts.py:46-54]()

## Sacred Configuration System

The library uses Sacred's ingredient system to provide modular, composable configuration management across all training scripts.

### Configuration Ingredient Architecture

```mermaid
graph TB
    subgraph "Core Ingredients"
        ENV_ING["environment_ingredient<br/>Gym environment setup"]
        DEMO_ING["demonstrations_ingredient<br/>Expert data loading"]
        RL_ING["rl_ingredient<br/>RL algorithm configuration"] 
        LOG_ING["logging_ingredient<br/>Output directory setup"]
        EVAL_ING["policy_evaluation_ingredient<br/>Evaluation configuration"]
    end
    
    subgraph "Algorithm-Specific Ingredients"
        BC_ING["bc_ingredient<br/>Behavioral Cloning config"]
        SQIL_ING["sqil_ingredient<br/>SQIL configuration"]
        EXPERT_ING["expert_ingredient<br/>Expert policy loading"]
        REWARD_ING["reward_ingredient<br/>Reward network config"]
    end
    
    subgraph "Named Configs"
        ENV_CONFIGS["Environment Presets<br/>cartpole, pendulum, ant"]
        FAST_CONFIGS["Fast Configs<br/>Reduced training for testing"]
        TUNED_CONFIGS["Tuned Hyperparameters<br/>Optimized settings per env"]
    end
    
    subgraph "Experiment Assembly"
        TRAIN_RL_EX["train_rl_ex<br/>Sacred.Experiment"]
        TRAIN_IM_EX["train_imitation_ex<br/>Sacred.Experiment"]
        PARALLEL_EX["parallel_ex<br/>Sacred.Experiment"]
    end
    
    ENV_ING --> TRAIN_RL_EX
    RL_ING --> TRAIN_RL_EX
    LOG_ING --> TRAIN_RL_EX
    EVAL_ING --> TRAIN_RL_EX
    
    ENV_ING --> TRAIN_IM_EX
    DEMO_ING --> TRAIN_IM_EX
    BC_ING --> TRAIN_IM_EX
    SQIL_ING --> TRAIN_IM_EX
    EXPERT_ING --> TRAIN_IM_EX
    LOG_ING --> TRAIN_IM_EX
    EVAL_ING --> TRAIN_IM_EX
    
    ENV_CONFIGS --> TRAIN_RL_EX
    FAST_CONFIGS --> TRAIN_RL_EX
    TUNED_CONFIGS --> TRAIN_IM_EX
    
    TRAIN_RL_EX --> PARALLEL_EX
    TRAIN_IM_EX --> PARALLEL_EX
```

Sources: [src/imitation/scripts/config/train_rl.py:16-24](), [src/imitation/scripts/config/train_imitation.py:13-24](), [src/imitation/scripts/config/parallel.py:20-41]()

### Configuration Pattern

Each training script follows a consistent pattern:

1. **Base Configuration**: Default parameters via `@*_ex.config`
2. **Named Configs**: Environment-specific presets via `@*_ex.named_config`  
3. **Fast Configs**: Reduced parameters for testing via `fast` named configs
4. **Ingredient Assembly**: Modular configuration via Sacred ingredients

**Example Configuration Usage:**
```bash
# Basic training
python -m imitation.scripts.train_rl with cartpole

# Fast testing  
python -m imitation.scripts.train_imitation with bc cartpole fast

# Custom config updates
python -m imitation.scripts.train_adversarial with gail seals_cartpole \
    total_timesteps=50000 demonstrations.path=/path/to/demos.npz
```

Sources: [tests/scripts/test_scripts.py:99-121](), [src/imitation/scripts/config/train_rl.py:60-76](), [src/imitation/scripts/config/train_imitation.py:36-61]()

## Parallel Execution Framework

The `parallel.py` script provides Ray Tune integration for hyperparameter optimization and large-scale experimentation.

### Parallel Execution Architecture

```mermaid
graph TB
    subgraph "Ray Tune Integration"
        TUNE_RUN["ray.tune.run()<br/>Experiment orchestration"]
        SEARCH_ALG["Search Algorithms<br/>Optuna/GridSearch/Random"]
        SCHEDULER["Schedulers<br/>ASHA/Population Based"]
    end
    
    subgraph "Sacred Wrapper"
        WRAPPER["_ray_tune_sacred_wrapper()<br/>Trainable function factory"]
        CONFIG_MERGE["Config Merging<br/>base_* + search_space"]
        SACRED_RUN["Sacred Experiment Run<br/>ex.run(**run_kwargs)"]
    end
    
    subgraph "Experiment Management"
        BASE_CONFIG["base_named_configs<br/>base_config_updates"]
        SEARCH_SPACE["search_space<br/>Ray Tune distributions"]
        REPEAT["Repeat Logic<br/>Multiple seeds per config"]
    end
    
    subgraph "Result Collection"
        METRICS["Performance Metrics<br/>return_mean extraction"]
        SACRED_LOGS["Sacred File Storage<br/>Automatic logging"]
        RAY_RESULTS["Ray Results<br/>ExperimentAnalysis"]
    end
    
    TUNE_RUN --> WRAPPER
    SEARCH_ALG --> TUNE_RUN
    SCHEDULER --> TUNE_RUN
    
    WRAPPER --> CONFIG_MERGE
    CONFIG_MERGE --> SACRED_RUN
    
    BASE_CONFIG --> CONFIG_MERGE
    SEARCH_SPACE --> CONFIG_MERGE
    REPEAT --> SEARCH_ALG
    
    SACRED_RUN --> METRICS
    SACRED_RUN --> SACRED_LOGS
    TUNE_RUN --> RAY_RESULTS
```

Sources: [src/imitation/scripts/parallel.py:18-149](), [src/imitation/scripts/parallel.py:151-251]()

### Parallel Configuration

The parallel system supports several key configuration patterns:

**Search Space Definition:**
- `search_space["named_configs"]` - Named config variations
- `search_space["config_updates"]` - Parameter distributions
- `base_named_configs` - Common settings across all trials
- `base_config_updates` - Common parameter overrides

**Key Functions:**
- [`parallel.parallel()`][src/imitation/scripts/parallel.py:19-149]() - Main parallel execution function
- [`_ray_tune_sacred_wrapper()`][src/imitation/scripts/parallel.py:151-251]() - Sacred-to-Ray adapter
- Ray Tune distributions for hyperparameter search

**Example Parallel Config:**
```python
search_space = {
    "config_updates": {
        "rl": {"rl_kwargs": {"learning_rate": tune.choice([3e-4, 1e-4])}}
    }
}
```

Sources: [src/imitation/scripts/parallel.py:19-149](), [tests/scripts/test_scripts.py:823-847](), [src/imitation/scripts/config/parallel.py:32-41]()

## Result Analysis and Evaluation

The analysis system provides tools for aggregating results from multiple experiments and generating statistical summaries.

### Analysis System Components

```mermaid
graph LR
    subgraph "Data Sources"
        SACRED_DIRS["Sacred Directories<br/>FileStorageObserver output"]
        TB_DIRS["TensorBoard Logs<br/>Training metrics"]
        CONFIG_JSON["config.json<br/>Experiment parameters"]
        RUN_JSON["run.json<br/>Results and metadata"]
    end
    
    subgraph "Analysis Functions"
        GATHER["_gather_sacred_dicts()<br/>Log file collection"]
        FILTER["Filter Functions<br/>run_name, env_name, status"]
        PARSE["SacredDicts.load_from_dir()<br/>JSON parsing"]
    end
    
    subgraph "Analysis Commands"
        ANALYZE_IMIT["analyze_imitation<br/>Statistical aggregation"]
        GATHER_TB["gather_tb_directories<br/>TensorBoard collection"]
    end
    
    subgraph "Output Formats"
        PANDAS["pd.DataFrame<br/>Structured results"]
        CSV_OUT["CSV Export<br/>Tabular data"]
        LATEX_OUT["LaTeX Export<br/>Publication tables"]
        TB_SYMLINKS["TensorBoard Symlinks<br/>Visualization"]
    end
    
    SACRED_DIRS --> GATHER
    TB_DIRS --> GATHER_TB
    CONFIG_JSON --> PARSE
    RUN_JSON --> PARSE
    
    GATHER --> FILTER
    FILTER --> PARSE
    PARSE --> ANALYZE_IMIT
    TB_DIRS --> GATHER_TB
    
    ANALYZE_IMIT --> PANDAS
    PANDAS --> CSV_OUT
    PANDAS --> LATEX_OUT
    GATHER_TB --> TB_SYMLINKS
```

Sources: [src/imitation/scripts/analyze.py:22-80](), [src/imitation/scripts/analyze.py:248-306](), [src/imitation/scripts/analyze.py:82-146]()

### Analysis Functions

**Core Analysis Functions:**
- [`analyze_imitation()`][src/imitation/scripts/analyze.py:249-306]() - Main result aggregation function
- [`_gather_sacred_dicts()`][src/imitation/scripts/analyze.py:22-80]() - Collect and filter Sacred logs
- [`gather_tb_directories()`][src/imitation/scripts/analyze.py:83-146]() - TensorBoard log collection

**Analysis Table Columns:**
| Column | Function | Description |
|--------|----------|-------------|
| `algo` | `_get_algo_name()` | Algorithm identifier (BC, GAIL, etc.) |
| `env_name` | Environment from config | Gym environment ID |
| `expert_return_summary` | `_return_summaries()` | Expert performance statistics |
| `imit_return_summary` | `_return_summaries()` | Imitation performance statistics |
| `imit_expert_ratio` | Performance ratio | Relative performance metric |

**Usage Example:**
```bash
# Analyze all results 
python -m imitation.scripts.analyze with analyze_imitation \
    source_dirs=["/path/to/sacred/logs"] \
    csv_output_path="results.csv"

# Collect TensorBoard logs
python -m imitation.scripts.analyze with gather_tb_directories \
    source_dirs=["/path/to/ray/results"]
```

Sources: [src/imitation/scripts/analyze.py:201-211](), [src/imitation/scripts/analyze.py:167-195](), [tests/scripts/test_scripts.py:975-1006]()

## Integration Patterns

The training system integrates with core algorithm components through standardized interfaces and dependency injection patterns.

### Algorithm Integration Pattern

```mermaid
graph TB
    subgraph "Training Script Layer"
        SCRIPT["Training Script<br/>train_*.py"]
        CONFIG["Sacred Configuration<br/>Ingredients + Named Configs"]
    end
    
    subgraph "Algorithm Factory Layer"
        BC_MAKE["bc_ingredient.make_bc()<br/>BC trainer factory"]
        RL_MAKE["rl.make_rl_algo()<br/>RL algorithm factory"]  
        EXPERT_GET["expert.get_expert_policy()<br/>Expert policy loading"]
        DEMO_GET["demonstrations.get_expert_trajectories()<br/>Demo loading"]
    end
    
    subgraph "Core Algorithm Layer"
        BC_TRAINER["bc.BC<br/>Behavioral Cloning trainer"]
        DAGGER_TRAINER["dagger.SimpleDAggerTrainer<br/>Interactive training"]
        SQIL_TRAINER["sqil.SQIL<br/>RL from demonstrations"]
        RL_ALGO["SB3 Algorithms<br/>PPO, SAC, etc."]
    end
    
    subgraph "Infrastructure Layer"
        VENV["VecEnv<br/>Vectorized environments"]
        LOGGER["Custom Logger<br/>TensorBoard + file logging"]
        SAVE["Serialization<br/>Policy + rollout saving"]
    end
    
    SCRIPT --> CONFIG
    CONFIG --> BC_MAKE
    CONFIG --> RL_MAKE
    CONFIG --> EXPERT_GET
    CONFIG --> DEMO_GET
    
    BC_MAKE --> BC_TRAINER
    RL_MAKE --> RL_ALGO
    DEMO_GET --> DAGGER_TRAINER
    EXPERT_GET --> DAGGER_TRAINER
    BC_TRAINER --> DAGGER_TRAINER
    RL_ALGO --> SQIL_TRAINER
    
    BC_TRAINER --> VENV
    RL_ALGO --> VENV
    BC_TRAINER --> LOGGER
    RL_ALGO --> LOGGER
    
    BC_TRAINER --> SAVE
    RL_ALGO --> SAVE
```

Sources: [src/imitation/scripts/train_imitation.py:75-88](), [src/imitation/scripts/train_imitation.py:118-142](), [src/imitation/scripts/train_rl.py:140-145]()

The training and execution system provides a comprehensive framework for reproducible experimentation with standardized interfaces, parallel execution capabilities, and systematic result analysis across all imitation learning algorithms in the library.

---

# Page: Training Scripts

# Training Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/imitation/scripts/config/train_imitation.py](src/imitation/scripts/config/train_imitation.py)
- [src/imitation/scripts/config/train_rl.py](src/imitation/scripts/config/train_rl.py)
- [src/imitation/scripts/train_imitation.py](src/imitation/scripts/train_imitation.py)
- [src/imitation/scripts/train_rl.py](src/imitation/scripts/train_rl.py)
- [tests/scripts/test_scripts.py](tests/scripts/test_scripts.py)

</details>



This page documents the training script system that provides command-line interfaces for running imitation learning experiments. The training scripts serve as the primary entry points for executing various algorithms including behavioral cloning, DAgger, GAIL/AIRL, preference comparisons, and reinforcement learning. For information about the underlying algorithms themselves, see [Core Algorithms](#3). For details about parallel execution and hyperparameter tuning, see [Parallel Execution and Analysis](#5.2).

## System Architecture

The training script system is built around the Sacred experiment framework, which provides configuration management, logging, and reproducibility features. Each training script is implemented as a Sacred experiment with modular configuration ingredients.

### Sacred Framework Integration

```mermaid
graph TB
    subgraph "Sacred Experiment Framework"
        Exp[Sacred Experiment]
        Config[Configuration Management]
        Logging[Logging System]
        Observer[File Storage Observer]
        Ingredients[Sacred Ingredients]
    end
    
    subgraph "Training Scripts"
        TrainRL["train_rl.py<br/>RL Expert Training"]
        TrainImit["train_imitation.py<br/>BC/DAgger/SQIL"]
        TrainAdv["train_adversarial.py<br/>GAIL/AIRL Training"]
        TrainPref["train_preference_comparisons.py<br/>Human Feedback"]
        EvalPolicy["eval_policy.py<br/>Policy Evaluation"]
    end
    
    subgraph "Configuration Ingredients"
        EnvIngredient["environment<br/>Environment Setup"]
        RLIngredient["rl<br/>RL Algorithm Config"]
        DemoIngredient["demonstrations<br/>Expert Data Loading"]
        ExpertIngredient["expert<br/>Expert Policy Config"]
        LogIngredient["logging<br/>Output Management"]
        PolicyEval["policy_evaluation<br/>Evaluation Config"]
    end
    
    Config --> Exp
    Logging --> Exp
    Observer --> Exp
    Ingredients --> Exp
    
    Exp --> TrainRL
    Exp --> TrainImit
    Exp --> TrainAdv
    Exp --> TrainPref
    Exp --> EvalPolicy
    
    EnvIngredient --> Ingredients
    RLIngredient --> Ingredients
    DemoIngredient --> Ingredients
    ExpertIngredient --> Ingredients
    LogIngredient --> Ingredients
    PolicyEval --> Ingredients
```

The Sacred framework provides several key capabilities:
- **Configuration Management**: Hierarchical configuration with named configs and ingredients
- **Reproducibility**: Automatic capture of hyperparameters, code versions, and random seeds
- **Logging**: Structured logging with TensorBoard integration
- **Command-line Interface**: Automatic CLI generation from configuration schemas

Sources: [tests/scripts/test_scripts.py:24-44](), [src/imitation/scripts/train_rl.py:26-30]()

### Training Script Components

```mermaid
graph LR
    subgraph "Script Structure"
        MainFunc["@experiment.main<br/>Training Function"]
        Config["@experiment.config<br/>Default Configuration"]
        NamedConfigs["@experiment.named_config<br/>Environment Presets"]
        Console["main_console()<br/>CLI Entry Point"]
    end
    
    subgraph "Sacred Ingredients"
        Environment["environment<br/>Gym Environment Setup"]
        Demonstrations["demonstrations<br/>Expert Data Loading"]
        Expert["expert<br/>Expert Policy Config"]
        BC["bc<br/>Behavioral Cloning Config"]
        RL["rl<br/>RL Algorithm Config"]
        PolicyEval["policy_evaluation<br/>Evaluation Setup"]
        Logging["logging<br/>Output Directory Setup"]
    end
    
    MainFunc --> Environment
    MainFunc --> Demonstrations
    MainFunc --> Expert
    MainFunc --> BC
    MainFunc --> RL
    MainFunc --> PolicyEval
    MainFunc --> Logging
    
    Config --> MainFunc
    NamedConfigs --> MainFunc
    Console --> MainFunc
```

Each training script follows a consistent structure with Sacred decorators defining the main training function, default configuration, and named configuration presets for specific environments.

Sources: [src/imitation/scripts/train_rl.py:32-48](), [src/imitation/scripts/config/train_rl.py:16-24]()

## Individual Training Scripts

### train_rl.py - Reinforcement Learning Training

The `train_rl` script trains policies from scratch using reinforcement learning algorithms. It supports both ground-truth reward functions and learned reward functions from other algorithms.

```mermaid
graph TB
    subgraph "train_rl Execution Flow"
        Setup["Setup Logging & Directories<br/>log_dir/rollouts, log_dir/policies"]
        EnvSetup["Environment Setup<br/>make_venv() with post_wrappers"]
        RewardWrap["Optional Reward Wrapping<br/>RewardVecEnvWrapper if reward_type"]
        Normalize["Optional Reward Normalization<br/>VecNormalize if normalize_reward"]
        Callbacks["Callback Setup<br/>SavePolicyCallback, RewardCallback"]
        Training["RL Training<br/>rl_algo.learn(total_timesteps)"]
        SaveFinal["Save Final Artifacts<br/>rollouts/final.npz, policies/final/"]
        Evaluate["Policy Evaluation<br/>policy_evaluation.eval_policy()"]
    end
    
    Setup --> EnvSetup
    EnvSetup --> RewardWrap
    RewardWrap --> Normalize
    Normalize --> Callbacks
    Callbacks --> Training
    Training --> SaveFinal
    SaveFinal --> Evaluate
```

Key features:
- **Expert Training**: Train expert policies for generating demonstrations
- **Transfer Learning**: Train on learned reward functions from IRL algorithms  
- **Checkpointing**: Automatic saving of policies and rollouts at intervals
- **Reward Normalization**: Optional VecNormalize wrapper for training stability

**Configuration**: The script supports extensive configuration through Sacred ingredients including environment setup, RL algorithm parameters, reward function overrides, and saving options.

Sources: [src/imitation/scripts/train_rl.py:32-165](), [src/imitation/scripts/config/train_rl.py:27-46]()

### train_imitation.py - Imitation Learning Training

The `train_imitation` script provides three main commands for imitation learning: `bc` (Behavioral Cloning), `dagger` (Dataset Aggregation), and `sqil` (Soft Q Imitation Learning).

**Behavioral Cloning Command**:
```mermaid
graph TB
    subgraph "BC Training Flow"
        LoadDemos["Load Expert Trajectories<br/>demonstrations.get_expert_trajectories()"]
        CreateBC["Create BC Trainer<br/>bc_ingredient.make_bc()"]
        Training["BC Training<br/>bc_trainer.train()"]
        SavePolicy["Save Trained Policy<br/>util.save_policy()"]
        Evaluate["Policy Evaluation<br/>policy_evaluation.eval_policy()"]
    end
    
    LoadDemos --> CreateBC
    CreateBC --> Training
    Training --> SavePolicy
    SavePolicy --> Evaluate
```

**DAgger Command**:
```mermaid
graph TB
    subgraph "DAgger Training Flow"
        LoadExpert["Load Expert Policy<br/>expert.get_expert_policy()"]
        CreateBC["Create BC Trainer<br/>bc_ingredient.make_bc()"]
        CreateDAgger["Create DAgger Trainer<br/>SimpleDAggerTrainer()"]
        Interactive["Interactive Training<br/>dagger_trainer.train()"]
        Save["Save Trainer State<br/>dagger_trainer.save_trainer()"]
        Evaluate["Policy Evaluation<br/>policy_evaluation.eval_policy()"]
    end
    
    LoadExpert --> CreateBC
    CreateBC --> CreateDAgger
    CreateDAgger --> Interactive
    Interactive --> Save
    Save --> Evaluate
```

**Command Structure**: Each command is implemented as a separate Sacred command using the `@train_imitation_ex.command` decorator, allowing selection via command-line arguments.

Sources: [src/imitation/scripts/train_imitation.py:57-92](), [src/imitation/scripts/train_imitation.py:94-152](), [src/imitation/scripts/train_imitation.py:154-186]()

### train_adversarial.py - Adversarial Training

Referenced in tests but not provided directly, this script handles GAIL and AIRL training through adversarial optimization between generator and discriminator networks.

### train_preference_comparisons.py - Preference-Based Training

This script trains reward functions from human preference comparisons, supporting both direct preference collection and learned reward optimization.

Sources: [tests/scripts/test_scripts.py:157-169](), [tests/scripts/test_scripts.py:175-184]()

## Configuration System

### Named Configuration Hierarchy

The configuration system uses Sacred's named config feature to provide environment-specific presets and fast training configurations for testing.

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        Base["Base Configuration<br/>@experiment.config"]
        EnvConfigs["Environment Configs<br/>cartpole, pendulum, ant, etc."]
        FastConfigs["Fast Configs<br/>Reduced training for testing"]
        TunedConfigs["Tuned Hyperparameters<br/>Optimized for specific env-algo pairs"]
    end
    
    subgraph "Configuration Files"
        TrainRL["train_rl.py config<br/>RL-specific defaults"]
        TrainImit["train_imitation.py config<br/>BC/DAgger/SQIL defaults"]
        TrainAdv["train_adversarial.py config<br/>GAIL/AIRL defaults"]
    end
    
    Base --> EnvConfigs
    EnvConfigs --> FastConfigs
    EnvConfigs --> TunedConfigs
    
    TrainRL --> Base
    TrainImit --> Base
    TrainAdv --> Base
```

**Environment Configurations**: Named configs like `cartpole`, `seals_cartpole`, `pendulum` provide environment-specific hyperparameters tuned for good performance.

**Fast Configurations**: The `fast` named config reduces training time for testing purposes by setting small values for timesteps, batch sizes, and other parameters.

**Algorithm Fast Configurations**: Test configurations combine multiple fast configs:

| Algorithm | Fast Config Components |
|-----------|----------------------|
| `adversarial` | `environment.fast`, `demonstrations.fast`, `rl.fast`, `policy_evaluation.fast`, `fast` |
| `imitation` | `environment.fast`, `demonstrations.fast`, `policy_evaluation.fast`, `fast` |
| `rl` | `environment.fast`, `rl.fast`, `fast` |

Sources: [tests/scripts/test_scripts.py:99-121](), [src/imitation/scripts/config/train_rl.py:57-317](), [src/imitation/scripts/config/train_imitation.py:36-94]()

### Ingredient System

Sacred ingredients provide modular configuration components that can be shared across multiple experiments:

| Ingredient | Purpose | Key Configuration |
|------------|---------|------------------|
| `environment` | Gym environment setup | `gym_id`, `num_vec`, wrappers |
| `demonstrations` | Expert data loading | `path`, `n_expert_demos`, `source` |
| `expert` | Expert policy configuration | `policy_type`, `loader_kwargs` |
| `rl` | RL algorithm setup | `rl_cls`, `rl_kwargs`, `batch_size` |
| `bc` | Behavioral cloning config | `train_kwargs`, `agent_path` |
| `policy_evaluation` | Evaluation parameters | `n_trajectories`, `render` |
| `logging` | Output management | `log_root`, `log_dir` |

Sources: [src/imitation/scripts/config/train_imitation.py:13-24](), [src/imitation/scripts/config/train_rl.py:16-24]()

## Command-Line Execution

### Entry Points and Console Interface

Each training script provides a `main_console()` function that sets up Sacred observers and runs the experiment from the command line:

```python
def main_console():
    observer_path = pathlib.Path.cwd() / "output" / "sacred" / "train_rl"
    observer = FileStorageObserver(observer_path)
    train_rl_ex.observers.append(observer)
    train_rl_ex.run_commandline()
```

**Command-Line Usage Patterns**:
- Basic execution: `python -m imitation.scripts.train_rl`
- With named configs: `python -m imitation.scripts.train_rl with cartpole fast`
- With config updates: `python -m imitation.scripts.train_rl with total_timesteps=50000`
- Specific commands: `python -m imitation.scripts.train_imitation bc with cartpole`

### Sacred Command System

```mermaid
graph LR
    subgraph "Command Line Interface"
        CLI["Sacred CLI<br/>run_commandline()"]
        Commands["Commands<br/>bc, dagger, sqil"]
        NamedConfigs["Named Configs<br/>cartpole, fast, etc."]
        ConfigUpdates["Config Updates<br/>key=value overrides"]
    end
    
    subgraph "Execution"
        Parser["Sacred Parser<br/>Argument Processing"]
        ConfigMerge["Configuration Merge<br/>Ingredients + Named + Updates"]
        MainFunc["Main Function<br/>@experiment.main"]
        Logging["Sacred Logging<br/>FileStorageObserver"]
    end
    
    CLI --> Parser
    Commands --> Parser
    NamedConfigs --> Parser
    ConfigUpdates --> Parser
    
    Parser --> ConfigMerge
    ConfigMerge --> MainFunc
    MainFunc --> Logging
```

**Sacred Observers**: All scripts use `FileStorageObserver` to save experiment logs, configurations, and metrics to disk in a structured format.

Sources: [src/imitation/scripts/train_rl.py:167-175](), [src/imitation/scripts/train_imitation.py:188-196](), [tests/scripts/test_scripts.py:91-96]()

### Testing and Validation

The training scripts include comprehensive smoke tests that validate:
- **Configuration Loading**: All named configs load without errors
- **Execution Completion**: Scripts run to completion with fast configs
- **Output Generation**: Policies and rollouts are saved correctly
- **Sacred Integration**: Experiment metadata is captured properly

**Test Configuration**: Tests use the `fast` named configs to reduce execution time while maintaining coverage of the full execution paths.

Sources: [tests/scripts/test_scripts.py:91-96](), [tests/scripts/test_scripts.py:461-471](), [tests/scripts/test_scripts.py:564-582]()

---

# Page: Parallel Execution and Analysis

# Parallel Execution and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/imitation/scripts/analyze.py](src/imitation/scripts/analyze.py)
- [src/imitation/scripts/config/analyze.py](src/imitation/scripts/config/analyze.py)
- [src/imitation/scripts/config/parallel.py](src/imitation/scripts/config/parallel.py)
- [src/imitation/scripts/parallel.py](src/imitation/scripts/parallel.py)
- [src/imitation/util/sacred.py](src/imitation/util/sacred.py)

</details>



This document covers the parallel execution system for running imitation learning experiments at scale and the analysis tools for processing results. The system uses Ray Tune for distributed hyperparameter search and Sacred for experiment management, with specialized utilities for analyzing experimental outcomes.

For information about individual training scripts that get parallelized, see [Training Scripts](#5.1). For systematic algorithm comparison, see [Benchmarking System](#5.3).

## System Overview

The parallel execution system enables running multiple Sacred experiments simultaneously with different hyperparameter configurations. It integrates Ray Tune's distributed execution capabilities with Sacred's configuration management to support large-scale empirical studies.

### Parallel Execution Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        parallel_ex["parallel_ex<br/>Sacred Experiment"]
        parallel_config["parallel.py config<br/>search_space, resources_per_trial"]
        named_configs["Named Configs<br/>example_cartpole_rl"]
    end
    
    subgraph "Ray Tune Integration"
        parallel_main["parallel()<br/>Main Entry Point"]
        tune_run["ray.tune.run()<br/>Distributed Execution"]
        ray_tune_sacred_wrapper["_ray_tune_sacred_wrapper()<br/>Sacred-Ray Bridge"]
    end
    
    subgraph "Inner Experiments"
        train_rl_ex["train_rl_ex"]
        train_adversarial_ex["train_adversarial_ex"] 
        train_imitation_ex["train_imitation_ex"]
        train_preference_comparisons_ex["train_preference_comparisons_ex"]
    end
    
    subgraph "Execution Environment"
        ray_init["ray.init()<br/>Cluster Setup"]
        file_storage_observer["FileStorageObserver<br/>Sacred Logging"]
        optuna_search["OptunaSearch<br/>Hyperparameter Search"]
    end
    
    parallel_ex --> parallel_main
    parallel_config --> parallel_main
    named_configs --> parallel_config
    
    parallel_main --> tune_run
    parallel_main --> ray_init
    tune_run --> ray_tune_sacred_wrapper
    
    ray_tune_sacred_wrapper --> train_rl_ex
    ray_tune_sacred_wrapper --> train_adversarial_ex
    ray_tune_sacred_wrapper --> train_imitation_ex
    ray_tune_sacred_wrapper --> train_preference_comparisons_ex
    
    tune_run --> optuna_search
    ray_tune_sacred_wrapper --> file_storage_observer
```

**Core Parallel Execution Flow**: The `parallel()` function [src/imitation/scripts/parallel.py:19-148]() orchestrates Ray Tune execution by wrapping Sacred experiments through `_ray_tune_sacred_wrapper()` [src/imitation/scripts/parallel.py:151-250](). Each trial runs independently with its own configuration and Sacred logging.

Sources: [src/imitation/scripts/parallel.py:1-262](), [src/imitation/scripts/config/parallel.py:1-96]()

### Analysis System Architecture

```mermaid
graph TB
    subgraph "Sacred Logs Discovery"
        filter_subdirs["filter_subdirs()<br/>Directory Walking"]
        SacredDicts["SacredDicts<br/>config.json + run.json"]
        _gather_sacred_dicts["_gather_sacred_dicts()<br/>Log Collection"]
    end
    
    subgraph "Analysis Commands"
        analyze_imitation["analyze_imitation<br/>DataFrame Generation"]
        gather_tb_directories["gather_tb_directories<br/>TensorBoard Aggregation"]
        analysis_ex["analysis_ex<br/>Sacred Experiment"]
    end
    
    subgraph "Data Processing"
        table_entry_fns["table_entry_fns<br/>Column Extractors"]
        _return_summaries["_return_summaries()<br/>Performance Metrics"]
        _get_algo_name["_get_algo_name()<br/>Algorithm Detection"]
    end
    
    subgraph "Output Generation"
        pandas_dataframe["pd.DataFrame<br/>Structured Results"]
        csv_output["CSV Export"]
        latex_output["LaTeX Table"]
        tensorboard_symlinks["TensorBoard Symlinks"]
    end
    
    filter_subdirs --> SacredDicts
    SacredDicts --> _gather_sacred_dicts
    _gather_sacred_dicts --> analyze_imitation
    _gather_sacred_dicts --> gather_tb_directories
    
    analysis_ex --> analyze_imitation
    analysis_ex --> gather_tb_directories
    
    analyze_imitation --> table_entry_fns
    table_entry_fns --> _return_summaries
    table_entry_fns --> _get_algo_name
    
    analyze_imitation --> pandas_dataframe
    pandas_dataframe --> csv_output
    pandas_dataframe --> latex_output
    gather_tb_directories --> tensorboard_symlinks
```

**Analysis Workflow**: The `analyze_imitation` command [src/imitation/scripts/analyze.py:248-305]() processes Sacred logs by discovering experiment directories, extracting metrics through configurable column functions, and generating structured outputs for further analysis.

Sources: [src/imitation/scripts/analyze.py:1-325](), [src/imitation/util/sacred.py:1-131]()

## Configuration Management

The parallel execution system uses a two-tier configuration approach: base configurations that apply to all trials, and search spaces that define hyperparameter variation.

### Configuration Structure

| Configuration Type | Purpose | Example |
|-------------------|---------|---------|
| `base_named_configs` | Default Sacred configs for all trials | `["cartpole", "fast"]` |
| `base_config_updates` | Default parameter overrides | `{"rollout_save_final": False}` |
| `search_space` | Hyperparameter search definition | `{"config_updates": {"rl": {"rl_kwargs": {"learning_rate": tune.choice([1e-3, 1e-4])}}}}` |
| `resources_per_trial` | Compute resource allocation | `{"cpu": 4, "gpu": 0.5}` |

The configuration priority system ensures search space parameters override base configurations [src/imitation/scripts/parallel.py:226-236]():

```python
named_configs = base_named_configs + run_kwargs["named_configs"]
config_updates.update(base_config_updates)
config_updates.update(run_kwargs["config_updates"])
```

### Named Configuration Examples

The system includes predefined configurations for common experimental setups [src/imitation/scripts/config/parallel.py:79-96]():

- `example_cartpole_rl`: Hyperparameter search over learning rates and minibatch sizes
- `generate_test_data`: Minimal configuration for testing infrastructure

Sources: [src/imitation/scripts/config/parallel.py:23-96](), [src/imitation/scripts/parallel.py:86-105]()

## Ray Tune Integration

The parallel system bridges Sacred experiments with Ray Tune's distributed execution capabilities through a custom wrapper function.

### Experiment Wrapper Implementation

```mermaid
graph LR
    subgraph "Ray Tune Side"
        config_dict["config: Dict<br/>Hyperparameters"]
        tune_run_call["tune.run(trainable, ...)<br/>Distributed Execution"]
    end
    
    subgraph "Wrapper Function"
        ray_tune_sacred_wrapper["_ray_tune_sacred_wrapper<br/>Bridge Function"]
        inner_function["inner(config, reporter)<br/>Trial Executor"]
    end
    
    subgraph "Sacred Side" 
        sacred_experiment["Sacred Experiment<br/>train_rl_ex, etc."]
        sacred_run["ex.run(**run_kwargs)<br/>Experiment Execution"]
        file_storage_observer["FileStorageObserver<br/>Logging"]
    end
    
    tune_run_call --> ray_tune_sacred_wrapper
    ray_tune_sacred_wrapper --> inner_function
    config_dict --> inner_function
    inner_function --> sacred_experiment
    sacred_experiment --> sacred_run
    sacred_run --> file_storage_observer
```

The wrapper function handles several critical integration tasks [src/imitation/scripts/parallel.py:191-248]():

1. **Configuration Merging**: Combines Ray Tune's `config` parameter with base configurations
2. **Sacred Import**: Dynamically imports experiments to maintain picklability for Ray
3. **Capture Mode Setting**: Configures Sacred's output capture for distributed execution
4. **Result Return**: Extracts experiment results for Ray Tune optimization

**Experiment Selection**: The system supports four main experiment types through a dispatch dictionary [src/imitation/scripts/parallel.py:218-224]():

```python
experiments = {
    "train_rl": train_rl_ex,
    "train_adversarial": train_adversarial_ex,  
    "train_imitation": train_imitation_ex,
    "train_preference_comparisons": train_preference_comparisons_ex,
}
```

Sources: [src/imitation/scripts/parallel.py:151-250]()

## Analysis System

The analysis system processes completed parallel runs to extract performance metrics, generate summary tables, and aggregate TensorBoard logs for visualization.

### Sacred Log Processing

The system discovers and parses Sacred experiment logs through a structured approach:

```mermaid
graph TB
    subgraph "Log Discovery"
        source_dirs["source_dirs<br/>List of Root Directories"]
        filter_subdirs_util["filter_subdirs()<br/>Walk Directory Tree"]
        sacred_jsons_check["dir_contains_sacred_jsons()<br/>Validation Filter"]
    end
    
    subgraph "Data Loading"
        SacredDicts_load["SacredDicts.load_from_dir()<br/>JSON Parsing"]
        config_json["config.json<br/>Experiment Configuration"]
        run_json["run.json<br/>Execution Results"]
    end
    
    subgraph "Filtering"
        run_name_filter["Run Name Filter<br/>experiment.name"]
        env_name_filter["Environment Filter<br/>environment.gym_id"]
        status_filter["Status Filter<br/>Skip FAILED runs"]
    end
    
    source_dirs --> filter_subdirs_util
    filter_subdirs_util --> sacred_jsons_check
    sacred_jsons_check --> SacredDicts_load
    SacredDicts_load --> config_json
    SacredDicts_load --> run_json
    
    SacredDicts_load --> run_name_filter
    run_name_filter --> env_name_filter
    env_name_filter --> status_filter
```

**Log Structure**: Each Sacred experiment creates a directory containing `config.json` and `run.json` files [src/imitation/util/sacred.py:24-30](). The `SacredDicts` class provides structured access to this data.

**Filtering Logic**: The `_gather_sacred_dicts()` function [src/imitation/scripts/analyze.py:22-79]() applies multiple filters:
- Run name matching for experiment grouping
- Environment ID filtering for specific domains  
- Status filtering to exclude failed runs

Sources: [src/imitation/scripts/analyze.py:22-79](), [src/imitation/util/sacred.py:17-36]()

### Performance Metrics Extraction

The analysis system extracts performance metrics through configurable column functions that process Sacred experiment results.

| Column Function | Purpose | Data Source |
|----------------|---------|-------------|
| `_get_algo_name` | Algorithm identification | `run.command` |
| `_return_summaries` | Performance statistics | `result.imit_stats`, `result.expert_stats` |
| `_get_exp_command` | Experiment command | `run.command` |
| Environment extraction | Domain identification | `config.environment.gym_id` |

**Return Summary Format**: Performance metrics are formatted as human-readable summaries [src/imitation/scripts/analyze.py:308-313]():

```python
def _make_return_summary(stats: dict, prefix="") -> str:
    return "{:3g} ± {:3g} (n={})".format(
        stats[f"{prefix}return_mean"],
        stats[f"{prefix}return_std"], 
        stats["n_traj"],
    )
```

**Verbosity Levels**: The system supports multiple detail levels [src/imitation/scripts/analyze.py:217-236]()):
- Level 0: Algorithm, environment, performance summaries
- Level 1: Adds expert demonstration counts
- Level 2: Adds status, ratios, commands, run names
- Level 3: All configuration parameters

Sources: [src/imitation/scripts/analyze.py:148-313]()

### TensorBoard Aggregation

The `gather_tb_directories` command aggregates TensorBoard logs from parallel runs into a unified directory structure for visualization.

```mermaid
graph LR
    subgraph "Source Structure"
        ray_results["~/ray_results/{run_name}/"]
        sacred_subdir["sacred/1/"]
        tb_logs["log/, rl/, tb/, sb_tb/<br/>TensorBoard directories"]
    end
    
    subgraph "Aggregation Process"
        gather_command["gather_tb_directories<br/>Analysis Command"]
        temp_dir["/tmp/analysis_tb/{unique}/"]
        symlink_creation["Symlink Creation<br/>run_name -> TB directory"]
    end
    
    subgraph "Output Structure" 
        aggregated_logs["log/{run_name}/<br/>rl/{run_name}/<br/>tb/{run_name}/"]
        tensorboard_launch["tensorboard --logdir /tmp/analysis_tb/{unique}/"]
    end
    
    ray_results --> sacred_subdir
    sacred_subdir --> tb_logs
    tb_logs --> gather_command
    gather_command --> temp_dir
    temp_dir --> symlink_creation
    symlink_creation --> aggregated_logs
    aggregated_logs --> tensorboard_launch
```

**Directory Discovery**: The system searches for TensorBoard directories with standard names (`log`, `rl`, `tb`, `sb_tb`) [src/imitation/scripts/analyze.py:115-125]() and creates symbolic links organized by run name.

**Cross-Platform Compatibility**: The symlink creation includes Windows compatibility checks [src/imitation/scripts/analyze.py:130-141]() with helpful error messages for Developer mode requirements.

Sources: [src/imitation/scripts/analyze.py:82-145]()

## Execution Patterns

### Hyperparameter Search Configuration

Ray Tune search spaces are defined using Ray's configuration primitives within Sacred named configs:

```python
search_space = {
    "config_updates": {
        "rl": {
            "rl_kwargs": {
                "learning_rate": tune.choice([3e-4, 1e-4, 3e-5]),
                "nminibatches": tune.grid_search([16, 32, 64]),
            }
        }
    }
}
```

### Repeat Trials and Search Algorithms  

The system automatically configures Optuna for repeated trials [src/imitation/scripts/parallel.py:116-125]():

```python
if repeat > 1:
    algo = tune_run_kwargs.get("search_alg", optuna.OptunaSearch())
    updated_tune_run_kwargs["search_alg"] = search.Repeater(algo, repeat)
```

### Resource Allocation

Compute resources are allocated per trial through the `resources_per_trial` parameter, supporting both CPU and GPU specifications for distributed execution across Ray clusters.

Sources: [src/imitation/scripts/config/parallel.py:79-96](), [src/imitation/scripts/parallel.py:116-148]()

---

# Page: Benchmarking System

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/quickstart.sh](examples/quickstart.sh)
- [experiments/bc_benchmark.sh](experiments/bc_benchmark.sh)
- [experiments/benchmark_and_table.sh](experiments/benchmark_and_table.sh)
- [experiments/dagger_benchmark.sh](experiments/dagger_benchmark.sh)
- [experiments/imit_benchmark.sh](experiments/imit_benchmark.sh)
- [experiments/rollouts_from_policies.sh](experiments/rollouts_from_policies.sh)
- [experiments/transfer_learn_benchmark.sh](experiments/transfer_learn_benchmark.sh)

</details>



## Purpose and Scope

The benchmarking system provides infrastructure for systematic evaluation and comparison of imitation learning algorithms across multiple environments and hyperparameter configurations. This system enables reproducible experiments with statistical significance testing through multiple random seeds and parallel execution.

The benchmarking system covers algorithm performance evaluation, hyperparameter sweeps, and result aggregation. For information about individual training scripts and their Sacred configuration systems, see [Training Scripts](#5.1). For details on parallel execution infrastructure used by benchmarks, see [Parallel Execution and Analysis](#5.2).

## Benchmarking Architecture

The benchmarking system follows a modular architecture where algorithm-specific benchmark scripts coordinate parallel execution of training jobs, with results aggregated through analysis pipelines.

### Benchmark Execution Pipeline

```mermaid
flowchart TD
    subgraph "Configuration Layer"
        CSV["CSV Config Files<br/>imit_benchmark_config.csv<br/>dagger_benchmark_config.csv"]
        Common["experiments/common.sh<br/>Shared utilities"]
        Seeds["SEEDS array<br/>(0 1 2 3 4)"]
    end
    
    subgraph "Benchmark Scripts"
        ImitBench["experiments/imit_benchmark.sh<br/>GAIL/AIRL benchmarks"]
        DAggerBench["experiments/dagger_benchmark.sh<br/>DAgger benchmarks"]  
        BCBench["experiments/bc_benchmark.sh<br/>BC benchmarks"]
        TransferBench["experiments/transfer_learn_benchmark.sh<br/>Transfer learning"]
        E2EBench["experiments/benchmark_and_table.sh<br/>End-to-end pipeline"]
    end
    
    subgraph "Parallel Execution"
        Parallel["GNU parallel<br/>--header : --results --colsep ,"]
        Training["Training Script Invocation<br/>train_adversarial.py<br/>train_imitation.py<br/>train_rl.py"]
        Sacred["Sacred Framework<br/>--capture=sys logging"]
    end
    
    subgraph "Result Processing"
        LogRoot["LOG_ROOT directory<br/>${TIMESTAMP}-${BASHPID}"]
        StderrGrep["stderr pattern matching<br/>grep -E '==|Result'"]
        Analysis["python -m imitation.scripts.analyze<br/>Table generation"]
    end
    
    CSV --> ImitBench
    CSV --> DAggerBench
    CSV --> BCBench
    Common --> ImitBench
    Common --> DAggerBench
    Common --> BCBench
    Seeds --> ImitBench
    Seeds --> DAggerBench
    
    ImitBench --> Parallel
    DAggerBench --> Parallel
    BCBench --> Parallel
    TransferBench --> Parallel
    
    Parallel --> Training
    Training --> Sacred
    Sacred --> LogRoot
    LogRoot --> StderrGrep
    StderrGrep --> Analysis
    
    E2EBench --> ImitBench
    E2EBench --> DAggerBench
    E2EBench --> BCBench
    E2EBench --> Analysis
```

**Sources**: [experiments/imit_benchmark.sh:1-124](), [experiments/dagger_benchmark.sh:1-101](), [experiments/bc_benchmark.sh:1-76](), [experiments/benchmark_and_table.sh:1-96]()

### Configuration and Parameter Management

```mermaid
flowchart TB
    subgraph "CSV Configuration Files"
        ImitConfig["experiments/imit_benchmark_config.csv<br/>env_config_name,n_expert_demos"]
        DAggerConfig["experiments/dagger_benchmark_config.csv<br/>Environment configurations"]
        TestConfig["tests/testdata/imit_benchmark_config.csv<br/>Fast mode configurations"]
        RolloutsConfig["experiments/rollouts_from_policies_config.csv<br/>Policy rollout configs"]
    end
    
    subgraph "Script Arguments"
        FastMode["--fast flag<br/>SEEDS=(0)<br/>*_fast configs"]
        AlgoSelect["--gail / --airl<br/>ALGORITHM variable"]
        ConfigSelect["--mvp_seals / --cheetah<br/>CSV file selection"]
        LogControl["--log_root / --run_name<br/>Output directory control"]
        DebugMode["--pdb / --tmux / --echo<br/>Debug options"]
    end
    
    subgraph "Sacred Configuration"
        BaseConfigs["Base ingredient configs<br/>environment.fast<br/>demonstrations.fast<br/>rl.fast<br/>policy_evaluation.fast"]
        ExtraConfigs["extra_configs array<br/>Dynamic config assembly"]
        LoggingConfig["logging.log_dir<br/>logging.wandb_logging"]
    end
    
    subgraph "Parallel Job Template"
        JobTemplate["python -m imitation.scripts.train_adversarial<br/>--capture=sys<br/>{algorithm} with<br/>{env_config_name} seed={seed}<br/>demonstrations.n_expert_demos={n_expert_demos}"]
    end
    
    ImitConfig --> JobTemplate
    FastMode --> BaseConfigs
    AlgoSelect --> JobTemplate
    BaseConfigs --> ExtraConfigs
    ExtraConfigs --> JobTemplate
    LogControl --> LoggingConfig
    LoggingConfig --> JobTemplate
```

**Sources**: [experiments/imit_benchmark.sh:21-95](), [experiments/imit_benchmark.sh:100-113](), [experiments/dagger_benchmark.sh:13-74]()

## Algorithm-Specific Benchmarks

### GAIL/AIRL Benchmarking

The `experiments/imit_benchmark.sh` script provides the primary benchmarking infrastructure for adversarial imitation learning algorithms.

**Key Features:**
- Support for both GAIL and AIRL algorithms via `--gail`/`--airl` flags
- Multiple environment configurations via CSV files
- Statistical significance through 5 random seeds by default
- Fast debugging mode with reduced seeds and simplified configs
- WandB integration via `--wandb` flag

**Configuration Options:**

| Flag | Purpose | Default |
|------|---------|---------|
| `--fast` | Debug mode with reduced complexity | `SEEDS=(0)`, test config CSV |
| `--gail`/`--airl` | Algorithm selection | `ALGORITHM="gail"` |
| `--mvp_seals` | SEALS environment benchmark | `imit_table_mvp_seals_config.csv` |
| `--cheetah` | HalfCheetah environment benchmark | `imit_table_cheetahs.csv` |
| `--tmux` | Background execution via tmux | Parallel `--tmux` flag |
| `--wandb` | WandB logging integration | `logging.wandb_logging` config |

**Sources**: [experiments/imit_benchmark.sh:19-95](), [experiments/imit_benchmark.sh:100-113]()

### DAgger Benchmarking

The `experiments/dagger_benchmark.sh` script focuses on interactive imitation learning benchmarks.

**Default Configuration:**
- Environments: `seals_cartpole` (default), expandable via `--paper` flag
- Seeds: `(0 1 2 3 4)` for statistical analysis
- Expert policy type: PPO via `dagger.expert_policy_type='ppo'`

**Sources**: [experiments/dagger_benchmark.sh:5-92]()

### Behavioral Cloning Benchmarking  

The `experiments/bc_benchmark.sh` script provides supervised learning baseline benchmarks.

**Features:**
- Minimal configuration for quick baseline establishment
- Same statistical methodology as other benchmarks
- Paper-ready configurations via `--paper` flag

**Sources**: [experiments/bc_benchmark.sh:12-75]()

## Parallel Execution Infrastructure

### GNU Parallel Integration

All benchmark scripts leverage GNU parallel for efficient job distribution:

```bash
parallel -j 25% --header : --results "${LOG_ROOT}/parallel/" --colsep , --progress \
  "${extra_parallel_options[@]}" \
  python -m imitation.scripts.train_adversarial \
  "${extra_options[@]}" \
  "${ALGORITHM}" \
  with \
  '{env_config_name}' seed='{seed}' \
  :::: $CONFIG_CSV \
  ::: seed "${SEEDS[@]}"
```

**Key Parameters:**
- `-j 25%`: Limits parallel jobs to 25% of CPU cores
- `--header :`: Uses first CSV line as parameter names
- `--results`: Saves stdout/stderr to organized directory structure
- `--colsep ,`: CSV parsing with comma separator
- `--progress`: Shows job completion progress

**Sources**: [experiments/imit_benchmark.sh:100-113](), [experiments/dagger_benchmark.sh:79-92]()

### Logging and Output Management

```mermaid
flowchart TB
    subgraph "Log Organization"
        LogRoot["LOG_ROOT<br/>output/{benchmark}_${TIMESTAMP}-${BASHPID}"]
        ParallelDir["${LOG_ROOT}/parallel/<br/>Job-specific outputs"]
        AlgoDir["${LOG_ROOT}/{algorithm}/<br/>Algorithm-specific logs"]
        EnvSeedDir["${LOG_ROOT}/{env_config_name}_{seed}/<br/>Environment+seed specific"]
    end
    
    subgraph "Output Processing"
        StderrFiles["stderr files<br/>Job error outputs"]
        StdoutFiles["stdout files<br/>Job standard outputs"]
        TailGrep["tail -n 15 | grep -E '==|Result'<br/>Extract final results"]
        ResultDisplay["Terminal result display<br/>Performance summaries"]
    end
    
    subgraph "Sacred Integration"
        SacredCapture["--capture=sys<br/>Sacred output capture"]
        LogDir["logging.log_dir<br/>Hierarchical log structure"]
        FileStorage["--file_storage<br/>Custom Sacred storage"]
    end
    
    LogRoot --> ParallelDir
    LogRoot --> AlgoDir
    AlgoDir --> EnvSeedDir
    
    ParallelDir --> StderrFiles
    ParallelDir --> StdoutFiles
    StderrFiles --> TailGrep
    StdoutFiles --> TailGrep
    TailGrep --> ResultDisplay
    
    SacredCapture --> LogDir
    LogDir --> EnvSeedDir
```

**Sources**: [experiments/imit_benchmark.sh:15-16](), [experiments/imit_benchmark.sh:115-123](), [experiments/dagger_benchmark.sh:8](), [experiments/dagger_benchmark.sh:96-98]()

## End-to-End Benchmarking Pipeline

The `experiments/benchmark_and_table.sh` script provides a comprehensive benchmarking pipeline that runs all algorithms and generates publication-ready tables.

### Pipeline Execution Flow

```mermaid
flowchart TB
    subgraph "Benchmark Execution"
        RunName["RUN_NAME<br/>paper-${TIMESTAMP}"]
        BCRun["BC Benchmark<br/>bc_benchmark.sh"]
        AIRLRun["AIRL Benchmark<br/>--mvp_seals --airl"]
        GAILRun["GAIL Benchmark<br/>--mvp_seals --gail"] 
        CheetahRun["HalfCheetah Benchmark<br/>--cheetah (non-fast only)"]
        DAggerRun["DAgger Benchmark<br/>dagger_benchmark.sh"]
    end
    
    subgraph "Table Generation"
        ResultDir["output/fast_table_result/<br/>Result aggregation"]
        AnalyzeScript["python -m imitation.scripts.analyze<br/>analyze_imitation"]
        VerbosityLevels["table_verbosity=[0,1,2]<br/>Multiple detail levels"]
        OutputFormats["CSV + TeX outputs<br/>.csv and .tex files"]
    end
    
    RunName --> BCRun
    RunName --> AIRLRun
    RunName --> GAILRun
    RunName --> CheetahRun
    RunName --> DAggerRun
    
    BCRun --> ResultDir
    AIRLRun --> ResultDir
    GAILRun --> ResultDir
    CheetahRun --> ResultDir
    DAggerRun --> ResultDir
    
    ResultDir --> AnalyzeScript
    AnalyzeScript --> VerbosityLevels
    VerbosityLevels --> OutputFormats
```

**Key Features:**
- Unified run naming for result correlation across algorithms
- Conditional execution (HalfCheetah skipped in fast mode)
- Multi-format output generation (CSV and TeX)
- Multiple verbosity levels for different presentation needs

**Sources**: [experiments/benchmark_and_table.sh:24-95]()

## Debug and Development Features

### Fast Mode Configuration

Fast mode (`--fast` flag) provides rapid iteration for development and testing:

- **Reduced seeds**: `SEEDS=(0)` instead of `(0 1 2 3 4)`
- **Test configurations**: Uses `tests/testdata/*_config.csv` files
- **Simplified configs**: Adds `environment.fast`, `demonstrations.fast`, `rl.fast`, `policy_evaluation.fast`, `fast` configs
- **Shortened run names**: `test-${TIMESTAMP}-$BASHPID` to prevent conflicts

**Sources**: [experiments/imit_benchmark.sh:29-33](), [experiments/benchmark_and_table.sh:39-45]()

### Debug and Monitoring Options

| Option | Purpose | Implementation |
|--------|---------|----------------|
| `--tmux` | Background execution with tmux sessions | `extra_parallel_options=("--tmux")` |
| `--pdb` | Python debugger integration | Forces tmux mode, adds `--pdb` to training scripts |
| `--echo` | Command echo without execution | `extra_parallel_options=("echo")` |
| `--wandb` | WandB logging integration | `extra_configs=("logging.wandb_logging")` |

**Sources**: [experiments/imit_benchmark.sh:48-84](), [experiments/dagger_benchmark.sh:35-64]()

## Transfer Learning Benchmarking

The `experiments/transfer_learn_benchmark.sh` script evaluates reward model transfer learning by training PPO agents on learned reward functions.

**Workflow:**
1. Load reward models from previous GAIL/AIRL training
2. Train new PPO policies using these reward models
3. Evaluate transfer learning performance

**Key Configuration:**
- Reward models directory: `data/reward_models` (configurable)
- Reward type: `RewardNet_unshaped` for transfer evaluation
- Dynamic reward path construction based on algorithm and environment

**Sources**: [experiments/transfer_learn_benchmark.sh:8-96]()

---

# Page: Infrastructure and Development

# Infrastructure and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [Dockerfile](Dockerfile)
- [ci/Xdummy-entrypoint.py](ci/Xdummy-entrypoint.py)
- [ci/build_and_activate_venv.sh](ci/build_and_activate_venv.sh)
- [runners/build_push_image.sh](runners/build_push_image.sh)
- [runners/launch_docker-dev.sh](runners/launch_docker-dev.sh)
- [setup.py](setup.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This page covers the build system, continuous integration, containerization, and testing infrastructure that supports development and deployment of the imitation learning library. For information about the training scripts and execution system, see [Training and Execution](#5). For documentation generation and maintenance, see [Documentation System](#6.3).

## Build System and Packaging

The library uses a sophisticated packaging system built around `setup.py` with dynamic versioning, multiple dependency sets, and cross-platform support.

### Package Configuration

The core package configuration in [setup.py:180-265]() defines the library metadata, dependencies, and entry points:

```mermaid
graph TD
    setuppy["setup.py"] --> metadata["Package Metadata<br/>name, description, author"]
    setuppy --> deps["Dependencies"]
    setuppy --> entry["Entry Points"]
    setuppy --> versioning["Dynamic Versioning"]
    
    deps --> install_req["install_requires<br/>Core dependencies"]
    deps --> extras["extras_require"]
    
    extras --> dev_req["dev: Development tools"]
    extras --> test_req["test: Testing framework"] 
    extras --> docs_req["docs: Documentation"]
    extras --> parallel_req["parallel: Ray Tune"]
    extras --> atari_req["atari: Atari environments"]
    extras --> mujoco_req["mujoco: MuJoCo environments"]
    
    entry --> console_scripts["Console Scripts"]
    console_scripts --> eval_script["imitation-eval-policy"]
    console_scripts --> parallel_script["imitation-parallel"]
    console_scripts --> train_scripts["imitation-train-*"]
    
    versioning --> scm["setuptools_scm"]
    scm --> get_version["get_version()"]
    scm --> get_local_version["get_local_version()"]
```

**Sources:** [setup.py:180-265](), [setup.py:105-178]()

### Dependency Management

The package defines multiple requirement sets for different use cases:

| Requirement Set | Purpose | Key Dependencies |
|-----------------|---------|------------------|
| `install_requires` | Core runtime dependencies | gymnasium, torch, stable-baselines3, sacred |
| `TESTS_REQUIRE` | Testing and quality assurance | pytest, black, flake8, mypy, coverage |
| `DOCS_REQUIRE` | Documentation generation | sphinx, furo, myst-nb |
| `PARALLEL_REQUIRE` | Distributed execution | ray[debug,tune] |
| `ATARI_REQUIRE` | Atari environment support | seals[atari] |

**Sources:** [setup.py:16-79](), [setup.py:197-234]()

### Dynamic Versioning System

The package uses a custom versioning scheme that handles development builds using git commit hashes:

```mermaid
graph LR
    git_repo["Git Repository"] --> setuptools_scm["setuptools_scm"]
    setuptools_scm --> version_obj["ScmVersion Object"]
    
    version_obj --> exact_check{"Exact Tag?"}
    exact_check -->|Yes| tagged_version["format_with('{tag}')"]
    exact_check -->|No| dev_version["Development Version"]
    
    dev_version --> commit_hash["Node: Commit Hash"]
    commit_hash --> hex_to_dec["Convert hex to decimal"]
    hex_to_dec --> final_format["{guessed}.dev{node}"]
    
    version_obj --> dirty_check{"Dirty Tree?"}
    dirty_check -->|Yes| local_suffix["+d{timestamp}"]
    dirty_check -->|No| no_local["No local version"]
```

**Sources:** [setup.py:105-178]()

## CI/CD Pipeline

The continuous integration system uses CircleCI with multiple executors and comprehensive testing across platforms.

### Pipeline Architecture

```mermaid
graph TB
    subgraph "CircleCI Executors"
        unit_test_linux["unit-test-linux<br/>xlarge, 8 CPUs"]
        static_xlarge["static-analysis-xlarge<br/>xlarge, 8 CPUs"]  
        static_medium["static-analysis-medium<br/>medium, 2 CPUs"]
    end
    
    subgraph "Quality Assurance Jobs"
        lint["lint<br/>shellcheck, flake8, black, isort"]
        doctest["doctest<br/>sphinx doctest"]
        type_check["type<br/>pytype, mypy"]
    end
    
    subgraph "Testing Jobs"
        unit_linux["unit-test-linux<br/>pytest with coverage"]
        unit_macos["unit-test-macos<br/>pytest parallel shards"]
        unit_windows["unit-test-windows<br/>pytest on Windows"]
    end
    
    subgraph "Infrastructure"
        docker_creds["docker-hub-creds<br/>Context"]
        dependencies["dependencies-*<br/>Commands"]
        cache_system["Cache System<br/>pytest, venv, lfs"]
    end
    
    docker_creds --> lint
    docker_creds --> doctest  
    docker_creds --> type_check
    docker_creds --> unit_linux
    
    dependencies --> lint
    dependencies --> unit_linux
    dependencies --> unit_macos
    dependencies --> unit_windows
    
    cache_system --> unit_linux
    cache_system --> unit_macos
    cache_system --> unit_windows
```

**Sources:** [.circleci/config.yml:425-442](), [.circleci/config.yml:16-43]()

### Caching Strategy

The CI system implements multi-layer caching to optimize build times:

| Cache Type | Key Pattern | Contents |
|------------|-------------|----------|
| Virtual Environment | `v8linux-dependencies-{setup.py checksum}` | Python packages |
| Git LFS | `v1-lfscache-{.lfs-assets-id checksum}` | Large files |
| Pytest Cache | `v7-pytest-cache-{arch}-{setup.py checksum}` | Expert policies, test data |

**Sources:** [.circleci/config.yml:66-78](), [.circleci/config.yml:54-63](), [.circleci/config.yml:211-227]()

### Cross-Platform Testing

```mermaid
graph LR
    subgraph "Linux Testing"
        linux_docker["Docker Container<br/>humancompatibleai/imitation:base"]
        linux_deps["dependencies-linux<br/>Command"]
        linux_test["pytest -n 8<br/>Parallel execution"]
    end
    
    subgraph "macOS Testing" 
        macos_brew["Homebrew Packages<br/>coreutils, parallel"]
        macos_deps["dependencies-macos<br/>Command"]  
        macos_shard["CircleCI Test Splitting<br/>2 parallel shards"]
    end
    
    subgraph "Windows Testing"
        win_choco["Chocolatey Packages<br/>python, ffmpeg, openssl"]
        win_deps["dependencies-windows<br/>PowerShell"]
        win_test["pytest -n auto<br/>PowerShell execution"]
    end
    
    linux_docker --> linux_deps --> linux_test
    macos_brew --> macos_deps --> macos_shard  
    win_choco --> win_deps --> win_test
```

**Sources:** [.circleci/config.yml:327-357](), [.circleci/config.yml:359-382](), [.circleci/config.yml:385-423]()

## Docker Infrastructure

The containerization system uses multi-stage builds to optimize for different use cases.

### Multi-Stage Build Architecture

```mermaid
graph TB
    subgraph "Dockerfile Stages"
        base["base<br/>FROM nvidia/cuda:11.8.0"]
        python_req["python-req<br/>FROM base"]
        full["full<br/>FROM python-req"]
    end
    
    subgraph "Base Stage Components"
        base --> system_deps["System Dependencies<br/>build-essential, git, python3.8"]
        base --> gl_libs["OpenGL Libraries<br/>libgl1-mesa, libosmesa6"]
        base --> xserver["X Server Setup<br/>xpra, xorg"]
        base --> entrypoint["Xdummy-entrypoint.py<br/>X server wrapper"]
    end
    
    subgraph "Python-Req Stage"
        python_req --> venv_setup["Virtual Environment<br/>/venv"]
        python_req --> pip_deps["Python Dependencies<br/>pip install .[docs,parallel,test]"]
    end
    
    subgraph "Full Stage"  
        full --> code_copy["Copy Source Code"]
        full --> wheel_build["Build Wheel<br/>python setup.py bdist_wheel"]
        full --> install["Install Package<br/>pip install dist/imitation-*.whl"]
    end
    
    subgraph "Build Scripts"
        build_script["build_push_image.sh"]
        launch_script["launch_docker-dev.sh"]
    end
    
    build_script --> base
    build_script --> python_req
    launch_script --> python_req
```

**Sources:** [Dockerfile:1-85](), [runners/build_push_image.sh:50-63](), [runners/launch_docker-dev.sh:36-56]()

### X Server Configuration

The Docker setup includes headless rendering capabilities for environments that require graphics:

```mermaid
graph LR
    xdummy_script["Xdummy-entrypoint.py"] --> xorg_start["Start Xorg Server<br/>:0 display"]
    xorg_start --> display_env["Set DISPLAY=:0<br/>Environment variable"]
    display_env --> exec_command["Execute wrapped command<br/>os.execvpe()"]
    
    xorg_config["xorg.conf<br/>Dummy configuration"] --> xorg_start
    dockerfile_copy["COPY ci/Xdummy-entrypoint.py"] --> xdummy_script
```

**Sources:** [ci/Xdummy-entrypoint.py:15-49](), [Dockerfile:49-51]()

## Testing Framework

The testing infrastructure provides fixtures, parallel execution, and cross-platform compatibility.

### Test Configuration and Fixtures

```mermaid
graph TB
    subgraph "conftest.py Fixtures"
        cartpole_venv["cartpole_venv<br/>@pytest.fixture"]
        custom_logger["custom_logger<br/>@pytest.fixture"] 
        rng_fixture["rng<br/>@pytest.fixture"]
        torch_config["torch_single_threaded<br/>@pytest.fixture(autouse=True)"]
    end
    
    subgraph "Environment Setup"
        cartpole_venv --> vec_env["VecEnv creation<br/>util.make_vec_env()"]
        vec_env --> rollout_wrapper["RolloutInfoWrapper<br/>Post-wrapper"]
        cartpole_venv --> param_n_envs["Parametrized: 1, 4 envs"]
    end
    
    subgraph "Global Configuration"
        torch_config --> single_thread["torch.set_num_threads(1)<br/>torch.set_num_interop_threads(1)"]
        single_thread --> parallel_testing["Enable parallel test execution<br/>pytest -n auto"]
    end
    
    subgraph "Utilities"
        custom_logger --> hierarchical["HierarchicalLogger<br/>logger.configure()"]
        rng_fixture --> numpy_rng["np.random.default_rng(seed=0)<br/>Deterministic randomness"]
    end
```

**Sources:** [tests/conftest.py:15-48](), [tests/conftest.py:26-38]()

### Build Environment Setup

The virtual environment creation process is standardized across platforms:

```mermaid
graph LR
    build_script["build_and_activate_venv.sh"] --> params["Parse parameters<br/>venv_path, python_version"]
    params --> create_venv["virtualenv -p {python_version}<br/>{venv_path}"]
    create_venv --> activate["source {venv_path}/bin/activate"]
    activate --> upgrade_pip["pip install --upgrade pip"]
    
    upgrade_pip --> platform_check{"Platform check<br/>$OSTYPE"}
    platform_check -->|"linux-gnu"| torch_cpu["pip install torch<br/>--index-url CPU version"]
    platform_check -->|"other"| skip_torch["Skip torch pre-install"]
    
    torch_cpu --> install_deps["pip install .[docs,parallel,test]"]
    skip_torch --> install_deps
```

**Sources:** [ci/build_and_activate_venv.sh:9-35]()

## Development Workflows

The infrastructure supports various development workflows through Docker and local development scripts.

### Docker Development Environment

```mermaid
graph TB
    subgraph "Development Containers"
        python_req_image["humancompatibleai/imitation:python-req<br/>Base development image"]
        local_mount["Volume Mount<br/>-v ${IMIT_LOCAL_MNT}:/imitation"]
        dev_install["pip install -e .[docs,parallel,test]<br/>Development mode installation"]
    end
    
    subgraph "Launch Script Flow"
        launch_script["launch_docker-dev.sh"] --> parse_args["Parse arguments<br/>--pull flag"]
        parse_args --> pull_check{"Pull image?"}
        pull_check -->|Yes| docker_pull["docker pull image"]
        pull_check -->|No| skip_pull["Use local image"]
        
        docker_pull --> run_container["docker run -it --rm --init"]
        skip_pull --> run_container
        run_container --> mount_code["Mount local code"]
        mount_code --> dev_install
    end
    
    subgraph "Build and Push Workflow"
        build_push_script["build_push_image.sh"] --> target_selection["Select build targets<br/>base, python-req"]
        target_selection --> docker_build["docker build --target {stage}"]
        docker_build --> push_check{"Push flag set?"}
        push_check -->|Yes| docker_push["docker push image"]
        push_check -->|No| local_only["Local build only"]
    end
```

**Sources:** [runners/launch_docker-dev.sh:36-56](), [runners/build_push_image.sh:45-63]()

### Quality Assurance Integration

The development workflow integrates multiple quality assurance tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | [setup.py:28]() |
| `flake8` | Linting and style checks | [setup.py:34-40]() |
| `mypy` | Static type checking | [setup.py:47]() |
| `pytype` | Additional type analysis | [setup.py:20]() |
| `pytest` | Test execution | [setup.py:49-53]() |
| `coverage` | Test coverage analysis | [setup.py:29-30]() |

**Sources:** [setup.py:26-63](), [.circleci/config.yml:263-326]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [Dockerfile](Dockerfile)
- [ci/Xdummy-entrypoint.py](ci/Xdummy-entrypoint.py)
- [ci/build_and_activate_venv.sh](ci/build_and_activate_venv.sh)
- [setup.py](setup.py)

</details>



This document covers the packaging, dependency management, and continuous integration infrastructure that enables development and distribution of the imitation learning library. It includes the Python package configuration, Docker containerization, multi-platform CI/CD pipeline, and automated testing workflows.

For information about testing infrastructure and quality assurance processes, see [Testing Infrastructure](#6.2). For documentation building and maintenance, see [Documentation System](#6.3).

## Package Structure and Dependencies

The imitation library uses a sophisticated packaging system defined in `setup.py` that manages dependencies, version schemes, and distribution artifacts.

```mermaid
graph TB
    subgraph "Package Definition"
        SetupPy["setup.py<br/>Package Configuration"]
        SetupToolsScm["setuptools_scm<br/>Version Management"]
        InstallCmd["InstallCommand<br/>Custom Install Logic"]
    end
    
    subgraph "Dependency Groups"
        CoreDeps["Core Dependencies<br/>gymnasium, torch, stable-baselines3"]
        TestDeps["Test Dependencies<br/>pytest, coverage, flake8"]
        DocsDeps["Documentation Dependencies<br/>sphinx, furo"]
        DevDeps["Development Dependencies<br/>All test + docs + extras"]
        ParallelDeps["Parallel Dependencies<br/>ray[tune]"]
        AtariDeps["Atari Dependencies<br/>seals[atari]"]
    end
    
    subgraph "Entry Points"
        ConsoleScripts["Console Scripts"]
        EvalPolicy["imitation-eval-policy"]
        TrainAdversarial["imitation-train-adversarial"]
        TrainImitation["imitation-train-imitation"]
        TrainPref["imitation-train-preference-comparisons"]
        TrainRL["imitation-train-rl"]
        Parallel["imitation-parallel"]
    end
    
    subgraph "Version Management"
        GitTags["Git Tags<br/>Release Versions"]
        CommitHash["Commit Hash<br/>Development Versions"]
        CustomScheme["Custom Version Scheme<br/>get_version() function"]
    end
    
    SetupPy --> CoreDeps
    SetupPy --> TestDeps
    SetupPy --> DocsDeps
    SetupPy --> DevDeps
    SetupPy --> ParallelDeps
    SetupPy --> AtariDeps
    
    SetupPy --> ConsoleScripts
    ConsoleScripts --> EvalPolicy
    ConsoleScripts --> TrainAdversarial
    ConsoleScripts --> TrainImitation
    ConsoleScripts --> TrainPref
    ConsoleScripts --> TrainRL
    ConsoleScripts --> Parallel
    
    SetupToolsScm --> GitTags
    SetupToolsScm --> CommitHash
    SetupToolsScm --> CustomScheme
    SetupPy --> SetupToolsScm
    SetupPy --> InstallCmd
```

**Package Dependency Management**

The library defines several dependency groups in [setup.py:16-79]():

| Group | Purpose | Key Dependencies |
|-------|---------|------------------|
| Core | Basic runtime requirements | `gymnasium`, `torch`, `stable-baselines3`, `sacred` |
| Test | Testing and quality assurance | `pytest`, `coverage`, `flake8`, `mypy` |
| Docs | Documentation generation | `sphinx`, `furo`, `myst-nb` |
| Dev | Development environment | All test + docs + convenience tools |
| Parallel | Distributed execution | `ray[debug,tune]~=2.0.0` |
| Atari | Atari environment support | `seals[atari]~=0.2.1` |

The `InstallCommand` class [setup.py:88-103]() provides custom installation logic that warns macOS users about required system dependencies (`gnu-getopt`, `parallel`, `coreutils`).

**Version Management Scheme**

The library uses a custom version scheme implemented in [setup.py:105-178]() that leverages `setuptools_scm` for git-based versioning:

- **Release versions**: Use git tags directly (e.g., `1.0.0`)
- **Development versions**: Format as `{version}.dev{commit_hash_as_int}` 
- **Local versions**: Add date suffix for uncommitted changes (`+d20231201`)

This approach avoids version conflicts when using multiple development branches, as described in the comments [setup.py:108-113]().

Sources: [setup.py:1-266](), [ci/build_and_activate_venv.sh:1-35]()

## Docker Containerization Strategy

The containerization system uses a multi-stage Docker build to optimize for both development and CI/CD workflows.

```mermaid
graph TB
    subgraph "Docker Build Stages"
        BaseStage["base<br/>Binary Dependencies Only"]
        PythonReqStage["python-req<br/>Python Environment + Dependencies"]
        FullStage["full<br/>Complete Installation"]
    end
    
    subgraph "Base Stage Components"
        UbuntuCuda["nvidia/cuda:11.8.0-cudnn8-runtime-ubuntu20.04"]
        SystemPackages["System Packages<br/>build-essential, git, python3.8"]
        XorgConfig["X Server Configuration<br/>xorg.conf, Xdummy-entrypoint.py"]
    end
    
    subgraph "Python Requirements Stage"
        Virtualenv["/venv<br/>Python Virtual Environment"]
        SetupPyOnly["setup.py + Dependencies<br/>Minimal Context Copy"]
        PipInstall["pip install .[docs,parallel,test]"]
    end
    
    subgraph "Full Stage Components"
        SourceCode["Complete Source Code"]
        WheelBuild["Wheel Build + Install"]
        EntryPoints["Console Script Entry Points"]
    end
    
    subgraph "CI Integration"
        CircleCIExecutor["humancompatibleai/imitation:base"]
        VenvMount["Volume Mount /venv"]
        CacheStrategy["Dependency Caching"]
    end
    
    UbuntuCuda --> BaseStage
    SystemPackages --> BaseStage
    XorgConfig --> BaseStage
    
    BaseStage --> PythonReqStage
    Virtualenv --> PythonReqStage
    SetupPyOnly --> PythonReqStage
    PipInstall --> PythonReqStage
    
    PythonReqStage --> FullStage
    SourceCode --> FullStage
    WheelBuild --> FullStage
    EntryPoints --> FullStage
    
    BaseStage --> CircleCIExecutor
    Virtualenv --> VenvMount
    PythonReqStage --> CacheStrategy
```

**Multi-Stage Build Architecture**

The Dockerfile [Dockerfile:1-85]() implements three build stages:

1. **Base Stage** [Dockerfile:5-51](): Contains only binary system dependencies including CUDA runtime, OpenGL libraries, and development tools. Sets up the X server configuration for headless rendering.

2. **Python Requirements Stage** [Dockerfile:56-71](): Builds the Python virtual environment with all dependencies installed. Uses minimal context copying (`setup.py`, `README.md`, `__init__.py`) to optimize Docker layer caching.

3. **Full Stage** [Dockerfile:75-84](): Copies complete source code, builds a wheel package, and installs it. This separation allows development workflows to mount source code while reusing the cached dependency layer.

**Headless Rendering Support**

The container includes `Xdummy-entrypoint.py` [ci/Xdummy-entrypoint.py:1-50]() which starts a mock X server for headless environments. This enables GUI-based testing and rendering in CI environments where no display is available.

Sources: [Dockerfile:1-85](), [ci/Xdummy-entrypoint.py:1-50](), [ci/xorg.conf]()

## CI/CD Pipeline Architecture

The continuous integration pipeline uses CircleCI with a sophisticated multi-platform testing strategy and caching system.

```mermaid
graph TB
    subgraph "CircleCI Workflow"
        LintJob["lint<br/>Code Quality Checks"]
        DoctestJob["doctest<br/>Documentation Testing"]
        TypeJob["type<br/>Static Type Analysis"]
        UnitTestLinux["unit-test-linux<br/>Linux Test Suite"]
        UnitTestMacOS["unit-test-macos<br/>macOS Test Suite"]
        UnitTestWindows["unit-test-windows<br/>Windows Test Suite"]
    end
    
    subgraph "Executors and Resources"
        DockerExecutor["Docker: humancompatibleai/imitation:base<br/>xlarge (8 CPUs)"]
        MacOSExecutor["macOS: xcode 13.4.1<br/>parallelism: 2"]
        WindowsExecutor["Windows: xlarge<br/>PowerShell + Bash"]
    end
    
    subgraph "Dependency Management"
        LinuxDeps["dependencies-linux<br/>Git LFS + Pip Cache"]
        MacOSDeps["dependencies-macos<br/>Homebrew + Python 3.9"]
        WindowsDeps["dependencies-windows<br/>Chocolatey + Python 3.9"]
    end
    
    subgraph "Caching Strategy"
        DepCache["Dependency Cache<br/>v8linux-dependencies-{checksum}"]
        LFSCache["Git LFS Cache<br/>v1-lfscache-{checksum}"]
        PytestCache["Pytest Cache<br/>v7-pytest-cache-{arch}-{checksum}"]
    end
    
    subgraph "Quality Checks"
        Shellcheck["shellcheck<br/>Shell Script Linting"]
        Flake8["flake8<br/>Python Code Style"]
        Black["black<br/>Code Formatting"]
        Mypy["mypy<br/>Type Checking"]
        Pytype["pytype<br/>Static Analysis"]
    end
    
    DockerExecutor --> LintJob
    DockerExecutor --> DoctestJob
    DockerExecutor --> TypeJob
    DockerExecutor --> UnitTestLinux
    
    MacOSExecutor --> UnitTestMacOS
    WindowsExecutor --> UnitTestWindows
    
    LinuxDeps --> LintJob
    LinuxDeps --> DoctestJob
    LinuxDeps --> TypeJob
    LinuxDeps --> UnitTestLinux
    
    MacOSDeps --> UnitTestMacOS
    WindowsDeps --> UnitTestWindows
    
    DepCache --> LinuxDeps
    LFSCache --> LinuxDeps
    PytestCache --> UnitTestLinux
    PytestCache --> UnitTestMacOS
    PytestCache --> UnitTestWindows
    
    LintJob --> Shellcheck
    LintJob --> Flake8
    LintJob --> Black
    TypeJob --> Mypy
    TypeJob --> Pytype
```

**Job Types and Responsibilities**

The CI pipeline [.circleci/config.yml:244-443]() defines several specialized job types:

- **lint** [.circleci/config.yml:245-300](): Runs comprehensive code quality checks including `shellcheck`, `flake8`, `black`, `isort`, and `codespell`
- **doctest** [.circleci/config.yml:301-312](): Validates documentation examples and builds Sphinx documentation
- **type** [.circleci/config.yml:314-325](): Performs static type analysis using both `mypy` and `pytype`
- **unit-test-linux** [.circleci/config.yml:327-357](): Runs parallel test suite with coverage reporting
- **unit-test-macos** [.circleci/config.yml:359-382](): Cross-platform testing with test splitting
- **unit-test-windows** [.circleci/config.yml:385-422](): Windows-specific testing with PowerShell integration

**Cross-Platform Dependency Management**

Each platform uses specialized dependency installation commands:

| Platform | Command | Key Features |
|----------|---------|--------------|
| Linux | `dependencies-linux` [.circleci/config.yml:46-86]() | Docker-based, Git LFS support, virtual environment caching |
| macOS | `dependencies-macos` [.circleci/config.yml:88-123]() | Homebrew packages, Python 3.9 for Ray compatibility |  
| Windows | `dependencies-windows` [.circleci/config.yml:125-202]() | Chocolatey packages, PowerShell scripting, long path support |

**Caching Strategy**

The pipeline implements multiple caching layers [.circleci/config.yml:66-78](), [.circleci/config.yml:211-227]():

- **Dependency Cache**: Keyed by `setup.py` checksum and virtual environment script
- **Git LFS Cache**: Stores large binary files separately with content-based keys
- **Pytest Cache**: Preserves expert policies and test artifacts across runs

Sources: [.circleci/config.yml:1-443](), [ci/build_and_activate_venv.sh:1-35]()

## Build and Release Workflow

The build system integrates version management, testing, and distribution into a cohesive workflow.

```mermaid
graph LR
    subgraph "Development Workflow"
        GitCommit["Git Commit<br/>Source Changes"]
        VersionCalc["setuptools_scm<br/>Version Calculation"]
        LocalBuild["Local Build<br/>pip install -e ."]
    end
    
    subgraph "CI Pipeline Trigger"
        CircleCITrigger["CircleCI Workflow<br/>Push/PR Events"]
        ParallelJobs["Parallel Job Execution<br/>lint, doctest, type, unit-test-*"]
        ArtifactCollection["Artifact Collection<br/>test-reports, coverage"]
    end
    
    subgraph "Quality Gates"
        CodeStyle["Code Style<br/>black, isort, flake8"]
        TypeSafety["Type Safety<br/>mypy, pytype"]
        TestSuite["Test Suite<br/>pytest across platforms"]
        Documentation["Documentation<br/>sphinx doctest"]
    end
    
    subgraph "Release Process"
        GitTag["Git Tag<br/>vX.Y.Z"]
        WheelBuild["Wheel Build<br/>python setup.py bdist_wheel"]
        PyPIUpload["PyPI Distribution<br/>Manual Process"]
        DockerRelease["Docker Image<br/>humancompatibleai/imitation"]
    end
    
    subgraph "Console Scripts"
        EntryPointGen["Entry Point Generation<br/>setup.py console_scripts"]
        ScriptInstall["Script Installation<br/>imitation-* commands"]
    end
    
    GitCommit --> VersionCalc
    VersionCalc --> LocalBuild
    GitCommit --> CircleCITrigger
    
    CircleCITrigger --> ParallelJobs
    ParallelJobs --> CodeStyle
    ParallelJobs --> TypeSafety  
    ParallelJobs --> TestSuite
    ParallelJobs --> Documentation
    
    CodeStyle --> ArtifactCollection
    TypeSafety --> ArtifactCollection
    TestSuite --> ArtifactCollection
    Documentation --> ArtifactCollection
    
    GitTag --> VersionCalc
    GitTag --> WheelBuild
    WheelBuild --> PyPIUpload
    WheelBuild --> DockerRelease
    
    LocalBuild --> EntryPointGen
    EntryPointGen --> ScriptInstall
```

**Console Script Entry Points**

The package defines six console scripts [setup.py:235-250]() that provide command-line interfaces to core functionality:

| Script | Entry Point | Module |
|--------|-------------|---------|
| `imitation-eval-policy` | `main_console` | `imitation.scripts.eval_policy` |
| `imitation-parallel` | `main_console` | `imitation.scripts.parallel` |
| `imitation-train-adversarial` | `main_console` | `imitation.scripts.train_adversarial` |
| `imitation-train-imitation` | `main_console` | `imitation.scripts.train_imitation` |
| `imitation-train-preference-comparisons` | `main_console` | `imitation.scripts.train_preference_comparisons` |
| `imitation-train-rl` | `main_console` | `imitation.scripts.train_rl` |

These scripts are automatically installed and made available in the system PATH when the package is installed.

**Platform-Specific Considerations**

The build system handles platform-specific requirements:

- **macOS**: Warns about required Homebrew packages [setup.py:95-102]()
- **Linux**: Installs CPU-only PyTorch to reduce CI build times [ci/build_and_activate_venv.sh:27-33]()  
- **Windows**: Uses Python 3.9 to avoid `pywinpty` build issues [.circleci/config.yml:145-147]()
- **Non-Windows**: Includes `pytype` for additional static analysis [setup.py:20]()

Sources: [setup.py:180-265](), [.circleci/config.yml:425-442](), [ci/build_and_activate_venv.sh:27-34]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runners/build_push_image.sh](runners/build_push_image.sh)
- [runners/launch_docker-dev.sh](runners/launch_docker-dev.sh)
- [tests/conftest.py](tests/conftest.py)

</details>



This document covers the testing framework, fixtures, and quality assurance processes used in the imitation learning library. The testing infrastructure ensures code reliability through automated testing, shared test utilities, and containerized execution environments.

For information about continuous integration and automated builds, see [Build System and CI/CD](#6.1). For documentation testing and validation, see [Documentation System](#6.3).

## Overview

The testing infrastructure is built on pytest and provides shared fixtures, utilities, and containerized environments for consistent test execution. The system supports both unit testing of individual components and integration testing of complete workflows.

## Test Framework Architecture

The testing system uses pytest as the primary testing framework with a centralized configuration system that provides shared fixtures and utilities across all test modules.

```mermaid
graph TB
    subgraph "Test Framework Core"
        conftest["conftest.py<br/>Central Test Configuration"]
        pytest["pytest<br/>Test Runner"]
        fixtures["Test Fixtures<br/>Shared Resources"]
    end
    
    subgraph "Test Categories"
        unit["Unit Tests<br/>Component Testing"]
        integration["Integration Tests<br/>End-to-End Testing"]
        algorithm["Algorithm Tests<br/>ML Component Testing"]
    end
    
    subgraph "Test Environment"
        cartpole["cartpole_venv<br/>Vectorized Test Environments"]
        logger["custom_logger<br/>Isolated Logging"]
        rng["rng<br/>Deterministic Random State"]
        torch_config["torch_single_threaded<br/>PyTorch Configuration"]
    end
    
    subgraph "External Dependencies"
        seals["seals<br/>Test Environments"]
        sb3["stable_baselines3<br/>RL Framework"]
        rollout_wrapper["RolloutInfoWrapper<br/>Environment Monitoring"]
    end
    
    conftest --> pytest
    conftest --> fixtures
    fixtures --> cartpole
    fixtures --> logger
    fixtures --> rng
    fixtures --> torch_config
    
    pytest --> unit
    pytest --> integration  
    pytest --> algorithm
    
    cartpole --> seals
    cartpole --> rollout_wrapper
    
    torch_config --> unit
    torch_config --> algorithm
```

**Test Framework Architecture**

The `conftest.py` file serves as the central configuration hub, providing standardized fixtures and setup that all tests can utilize. The PyTorch single-threaded configuration enables better test parallelism by avoiding resource contention within individual tests.

Sources: [tests/conftest.py:1-49]()

## Test Fixtures and Common Utilities

The testing infrastructure provides several key fixtures that standardize test environments and ensure reproducible test execution.

### Environment Fixtures

The `cartpole_venv` fixture creates vectorized environments for testing with different levels of parallelization:

| Fixture Parameter | Environment Count | Purpose |
|------------------|-------------------|---------|
| `vecenv(1)` | 1 | Single environment testing |
| `vecenv(4)` | 4 | Multi-environment parallelism testing |

```mermaid
graph TB
    subgraph "Environment Fixture Pipeline"
        request["pytest.request<br/>Test Parameters"]
        cartpole_venv["cartpole_venv<br/>Fixture Function"]
        make_vec_env["util.make_vec_env<br/>Environment Factory"]
        seals_cartpole["seals/CartPole-v0<br/>Test Environment"]
    end
    
    subgraph "Environment Configuration"
        num_envs["num_envs<br/>1 or 4 environments"]
        post_wrappers["post_wrappers<br/>RolloutInfoWrapper"]
        rng_param["rng<br/>Deterministic Seeding"]
    end
    
    subgraph "Resulting Environment"
        vec_env["VecEnv<br/>Vectorized Environment"]
        rollout_info["RolloutInfoWrapper<br/>Trajectory Monitoring"]
    end
    
    request --> cartpole_venv
    cartpole_venv --> make_vec_env
    make_vec_env --> seals_cartpole
    
    num_envs --> make_vec_env
    post_wrappers --> make_vec_env
    rng_param --> make_vec_env
    
    make_vec_env --> vec_env
    post_wrappers --> rollout_info
    vec_env --> rollout_info
```

**Environment Fixture Creation Pipeline**

Sources: [tests/conftest.py:15-23]()

### Utility Fixtures

The testing framework provides several utility fixtures for consistent test execution:

- **`custom_logger`**: Creates isolated logging instances for each test to prevent cross-test interference
- **`rng`**: Provides deterministic random number generation using `np.random.default_rng(seed=0)`
- **`torch_single_threaded`**: Configures PyTorch for single-threaded execution to optimize test parallelism

```mermaid
graph LR
    subgraph "Utility Fixtures"
        custom_logger_fix["custom_logger<br/>Isolated Logging"]
        rng_fix["rng<br/>Deterministic RNG"]
        torch_fix["torch_single_threaded<br/>PyTorch Config"]
    end
    
    subgraph "Implementation Details"
        logger_configure["logger.configure<br/>tmpdir-based"]
        np_rng["np.random.default_rng<br/>seed=0"]
        torch_threads["torch.set_num_threads(1)<br/>torch.set_num_interop_threads(1)"]
    end
    
    subgraph "Test Benefits"
        isolation["Test Isolation<br/>No Cross-Test Effects"]
        reproducibility["Reproducibility<br/>Deterministic Results"]
        parallelism["Better Parallelism<br/>Reduced Resource Contention"]
    end
    
    custom_logger_fix --> logger_configure
    rng_fix --> np_rng
    torch_fix --> torch_threads
    
    logger_configure --> isolation
    np_rng --> reproducibility
    torch_threads --> parallelism
```

**Utility Fixtures and Their Benefits**

Sources: [tests/conftest.py:26-48]()

## Containerized Testing Environment

The testing infrastructure supports containerized execution through Docker, providing consistent testing environments across different development setups.

### Development Container Setup

The development container system allows developers to run tests in isolated, reproducible environments:

```mermaid
graph TB
    subgraph "Docker Development Workflow"
        launch_script["launch_docker-dev.sh<br/>Container Launch Script"]
        docker_image["humancompatibleai/imitation:python-req<br/>Development Image"]
        local_mount["IMIT_LOCAL_MNT<br/>Local Repository Mount"]
    end
    
    subgraph "Container Configuration"
        pip_install["pip install -e .[docs,parallel,test]<br/>Development Installation"]
        gym_mujoco["gym[mujoco]<br/>Environment Dependencies"]
        bash_shell["exec bash<br/>Interactive Development"]
    end
    
    subgraph "Image Management"
        build_script["build_push_image.sh<br/>Image Build Script"]
        base_stage["base<br/>Base Image Stage"]
        python_req_stage["python-req<br/>Python Dependencies Stage"]
    end
    
    launch_script --> docker_image
    launch_script --> local_mount
    docker_image --> pip_install
    pip_install --> gym_mujoco
    gym_mujoco --> bash_shell
    
    build_script --> base_stage
    base_stage --> python_req_stage
    python_req_stage --> docker_image
```

**Docker-based Development and Testing Environment**

The containerized setup ensures that tests run in consistent environments regardless of the host system configuration, with proper dependency management and isolation.

Sources: [runners/launch_docker-dev.sh:1-56](), [runners/build_push_image.sh:1-64]()

## Test Organization and Structure

The testing infrastructure follows pytest conventions with centralized configuration and modular test organization.

### Configuration Management

The central `conftest.py` file provides:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Session Fixtures | Cross-test resource management | `torch_single_threaded` with `scope="session", autouse=True` |
| Parameterized Fixtures | Multi-scenario testing | `cartpole_venv` with `params=[1, 4]` |
| Utility Fixtures | Common test resources | `custom_logger`, `rng` for deterministic testing |

### Environment Standardization

Tests use the standardized `CARTPOLE_ENV_NAME = "seals/CartPole-v0"` environment for consistency across different test scenarios. The environment is wrapped with `RolloutInfoWrapper` to provide trajectory monitoring capabilities during testing.

Sources: [tests/conftest.py:12](), [tests/conftest.py:21]()

## Quality Assurance Processes

The testing infrastructure implements several quality assurance measures to ensure reliable and maintainable tests:

### Resource Management

- **PyTorch Thread Control**: Single-threaded execution prevents resource contention during parallel test execution
- **Deterministic Random Generation**: Fixed seed values ensure reproducible test results
- **Isolated Logging**: Per-test logging prevents cross-contamination of test outputs

### Test Parallelism Optimization

The `torch_single_threaded` fixture optimizes for across-test parallelism rather than within-test parallelism, recognizing that:
- Many tests don't require multi-threading capabilities
- Resource allocation must be based on peak consumption to avoid test failures
- Better overall throughput is achieved through test-level parallelism

Sources: [tests/conftest.py:27-38]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [docs/_templates/autosummary/module.rst](docs/_templates/autosummary/module.rst)
- [docs/algorithms/density.rst](docs/algorithms/density.rst)
- [docs/algorithms/mce_irl.rst](docs/algorithms/mce_irl.rst)
- [docs/algorithms/preference_comparisons.rst](docs/algorithms/preference_comparisons.rst)
- [docs/conf.py](docs/conf.py)

</details>



This page documents the Sphinx-based documentation system used to generate and maintain the imitation learning library's documentation. This covers the build configuration, content generation pipeline, and integration with hosting services.

For information about the overall build system and CI/CD pipeline, see [Build System and CI/CD](#6.1). For testing infrastructure that validates documentation examples, see [Testing Infrastructure](#6.2).

## Overview

The imitation library uses Sphinx as its primary documentation generation tool, configured to automatically extract API documentation from docstrings, execute Jupyter notebooks as tutorials, and integrate with Read the Docs for hosting. The system supports multiple output formats including HTML, PDF, and provides interactive features like code execution and mathematical rendering.

**Sources:** [docs/conf.py:1-156](), [.readthedocs.yml:1-19]()

## Sphinx Configuration Architecture

The documentation system is centered around the Sphinx configuration in `docs/conf.py`, which orchestrates multiple extensions and custom processing steps.

### Sphinx Configuration Structure

```mermaid
graph TB
    subgraph "Core Configuration"
        conf_py["conf.py<br/>Main Configuration"]
        project_meta["Project Metadata<br/>version, author, copyright"]
        extensions["Extensions List<br/>40+ configured extensions"]
    end
    
    subgraph "Documentation Extensions"
        napoleon["sphinx.ext.napoleon<br/>Google/NumPy docstrings"]
        autodoc["sphinx.ext.autodoc<br/>API extraction"]
        autosummary["sphinx.ext.autosummary<br/>Auto-generated summaries"]
        viewcode["sphinx.ext.viewcode<br/>Source code links"]
        mathjax["sphinx.ext.mathjax<br/>Math rendering"]
        doctest["sphinx.ext.doctest<br/>Code testing"]
    end
    
    subgraph "Notebook & Markdown"
        myst_nb["myst_nb<br/>Notebook execution"]
        nb_config["Notebook Configuration<br/>execution_mode, timeout"]
        markdown["Markdown Extensions<br/>amsmath, dollarmath"]
    end
    
    subgraph "Third-party Extensions"
        typehints["sphinx_autodoc_typehints<br/>Type annotation support"]
        copybutton["sphinx_copybutton<br/>Copy code buttons"]
        changelog["sphinx_github_changelog<br/>GitHub integration"]
    end
    
    subgraph "Theming & Output"
        furo["Furo Theme<br/>Modern documentation theme"]
        html_config["HTML Configuration<br/>CSS, static files"]
        latex["LaTeX Output<br/>PDF generation"]
    end
    
    conf_py --> project_meta
    conf_py --> extensions
    extensions --> napoleon
    extensions --> autodoc
    extensions --> autosummary
    extensions --> viewcode
    extensions --> mathjax
    extensions --> doctest
    extensions --> myst_nb
    extensions --> typehints
    extensions --> copybutton
    extensions --> changelog
    
    myst_nb --> nb_config
    myst_nb --> markdown
    
    conf_py --> furo
    furo --> html_config
    conf_py --> latex
```

**Sources:** [docs/conf.py:20-33](), [docs/conf.py:40-51](), [docs/conf.py:102-111]()

## Content Generation Pipeline

The documentation system processes multiple types of content through different pipelines before generating the final output.

### Documentation Build Pipeline

```mermaid
graph LR
    subgraph "Source Content"
        rst_files["RST Files<br/>algorithms/*.rst"]
        py_modules["Python Modules<br/>src/imitation/"]
        notebooks["Jupyter Notebooks<br/>tutorials/*.ipynb"]
        templates["Jinja Templates<br/>_templates/"]
        static_files["Static Assets<br/>_static/"]
    end
    
    subgraph "Processing Pipeline"
        autodoc_extraction["Autodoc Extraction<br/>docstring → RST"]
        nb_execution["Notebook Execution<br/>myst_nb processing"]
        rst_parsing["RST Parsing<br/>Sphinx directives"]
        template_rendering["Template Rendering<br/>autosummary generation"]
        math_rendering["Math Rendering<br/>MathJax processing"]
    end
    
    subgraph "External Data"
        benchmark_download["Benchmark Download<br/>GitHub releases"]
        github_changelog["GitHub Changelog<br/>Release integration"]
    end
    
    subgraph "Output Generation"
        html_output["HTML Documentation<br/>Furo theme"]
        pdf_output["PDF Documentation<br/>LaTeX → PDF"]
        doctest_validation["Doctest Validation<br/>Code example testing"]
    end
    
    py_modules --> autodoc_extraction
    notebooks --> nb_execution
    rst_files --> rst_parsing
    templates --> template_rendering
    
    benchmark_download --> rst_parsing
    github_changelog --> rst_parsing
    
    autodoc_extraction --> html_output
    nb_execution --> html_output
    rst_parsing --> html_output
    template_rendering --> html_output
    math_rendering --> html_output
    
    static_files --> html_output
    
    html_output --> pdf_output
    autodoc_extraction --> doctest_validation
```

**Sources:** [docs/conf.py:89-94](), [docs/conf.py:57-62](), [docs/conf.py:144-156]()

## API Documentation Generation

The system automatically generates API documentation from Python docstrings using Sphinx's autodoc extension with custom configuration for the imitation library's needs.

### Autodoc Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| `members` | `True` | Include all class/module members |
| `undoc-members` | `True` | Include members without docstrings |
| `special-members` | `"__init__"` | Include `__init__` methods |
| `show-inheritance` | `True` | Display inheritance relationships |

The system uses Google-style docstrings processed by the Napoleon extension:

```python
# Configuration in conf.py
napoleon_google_docstring = True
napoleon_numpy_docstring = False
autosummary_generate = True
```

**Sources:** [docs/conf.py:53-55](), [docs/conf.py:89-94]()

### Custom Docstring Processing

The system includes custom processing to handle namedtuple docstrings, which often contain redundant auto-generated content:

```python
def no_namedtuple_attrib_docstring(app, what, name, obj, options, lines):
    """Remove redundant documentation in named tuples."""
    is_namedtuple_docstring = 1 <= len(lines) <= 2 and lines[0].startswith(
        "Alias for field number",
    )
    if is_namedtuple_docstring:
        del lines[:]
```

**Sources:** [docs/conf.py:123-135]()

## Notebook Integration and Execution

The documentation system integrates Jupyter notebooks as executable tutorials using the MyST-NB extension, with sophisticated execution control and output management.

### Notebook Processing Configuration

```mermaid
graph TB
    subgraph "Notebook Input"
        notebook_files["Tutorial Notebooks<br/>*.ipynb files"]
        execution_mode["Execution Mode<br/>cache/auto/off"]
        timeout_config["Execution Timeout<br/>200 seconds"]
    end
    
    subgraph "MyST-NB Processing"
        nb_parser["MyST-NB Parser<br/>Markdown + code cells"]
        code_execution["Code Execution<br/>Kernel management"]
        output_capture["Output Capture<br/>stdout/stderr handling"]
        error_handling["Error Handling<br/>raise_on_error=True"]
    end
    
    subgraph "Output Processing"
        stream_merge["Stream Merging<br/>nb_merge_streams=True"]
        stderr_removal["Stderr Removal<br/>nb_output_stderr=remove"]
        traceback_display["Traceback Display<br/>nb_execution_show_tb=True"]
    end
    
    subgraph "Math Extensions"
        amsmath["AMS Math<br/>Advanced equations"]
        dollarmath["Dollar Math<br/>$...$ syntax"]
        mathjax_render["MathJax Rendering<br/>LaTeX in browser"]
    end
    
    notebook_files --> nb_parser
    execution_mode --> code_execution
    timeout_config --> code_execution
    
    nb_parser --> code_execution
    code_execution --> output_capture
    output_capture --> error_handling
    
    error_handling --> stream_merge
    stream_merge --> stderr_removal
    stderr_removal --> traceback_display
    
    nb_parser --> amsmath
    nb_parser --> dollarmath
    amsmath --> mathjax_render
    dollarmath --> mathjax_render
```

The notebook execution mode is controlled by environment variables:
```python
nb_execution_mode = os.getenv("NB_EXECUTION_MODE", "cache")
```

**Sources:** [docs/conf.py:57-62](), [docs/conf.py:69-72]()

## Theme and Presentation

The documentation uses the Furo theme with custom styling and configuration optimized for technical documentation presentation.

### Theme Configuration

```python
html_theme = "furo"
html_title = "imitation"
html_theme_options = {
    "source_repository": "https://github.com/HumanCompatibleAI/imitation",
    "source_branch": "master", 
    "source_directory": "docs",
    "light_css_variables": {
        "sidebar-item-font-size": "85%",
    },
}
```

Custom CSS files are included through `html_css_files = ["css/custom.css"]` and static assets are served from `html_static_path = ["_static"]`.

**Sources:** [docs/conf.py:102-116](), [docs/conf.py:118]()

## Build and Deployment Integration

The documentation system integrates with Read the Docs for automated building and hosting, with configuration managed through `.readthedocs.yml`.

### Read the Docs Configuration

```yaml
version: 2
sphinx:
  configuration: docs/conf.py
formats: all
build:
  os: ubuntu-22.04
  tools:
    python: "3.8"
python:
  install:
    - method: pip
      path: .
      extra_requirements:
        - docs
```

This configuration ensures the documentation is built with the `docs` extra requirements, which include all necessary Sphinx extensions and dependencies.

**Sources:** [.readthedocs.yml:1-19]()

## Dynamic Content Integration

The system automatically downloads and integrates external content, including benchmark results from GitHub releases.

### Benchmark Data Integration

```python
download_url = (
    "https://github.com/HumanCompatibleAI/imitation/releases/latest/"
    "download/benchmark_runs.zip"
)

with urllib.request.urlopen(download_url) as url:
    with zipfile.ZipFile(io.BytesIO(url.read())) as z:
        with z.open("benchmark_runs/summary.md") as f:
            with open("main-concepts/benchmark_summary.md", "wb") as out:
                out.write(f.read())
```

This process runs during documentation build to ensure benchmark summaries are always current with the latest release data.

**Sources:** [docs/conf.py:144-156]()

## Doctest Integration

The documentation system includes comprehensive doctest support for validating code examples within documentation strings and RST files.

### Doctest Configuration

```python
doctest_global_setup = """
import os

skip_doctests = os.getenv("SKIP_DOCTEST")
"""
```

Code examples in documentation use conditional execution:
```rst
.. testcode::
    :skipif: skip_doctests
    
    # Example code here
```

This allows selective execution of examples during different build contexts, enabling faster builds when full validation isn't needed.

**Sources:** [docs/conf.py:75-79]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/train_dagger_atari_interactive_policy.py](examples/train_dagger_atari_interactive_policy.py)
- [src/imitation/policies/base.py](src/imitation/policies/base.py)
- [src/imitation/policies/interactive.py](src/imitation/policies/interactive.py)
- [src/imitation/rewards/reward_nets.py](src/imitation/rewards/reward_nets.py)
- [src/imitation/testing/reward_nets.py](src/imitation/testing/reward_nets.py)
- [src/imitation/util/networks.py](src/imitation/util/networks.py)
- [tests/policies/test_interactive.py](tests/policies/test_interactive.py)
- [tests/policies/test_policies.py](tests/policies/test_policies.py)
- [tests/rewards/test_reward_nets.py](tests/rewards/test_reward_nets.py)
- [tests/util/test_networks.py](tests/util/test_networks.py)

</details>



This page covers advanced architectural patterns, specialized neural network components, and sophisticated usage patterns within the imitation learning library. These topics require deeper understanding of the codebase and are typically used for research, customization, or specialized applications.

For basic algorithm usage and training workflows, see [Core Algorithms](#3). For data handling fundamentals, see [Data Management](#4). For standard training and execution patterns, see [Training and Execution](#5).

## Neural Architecture Design Patterns

The library implements sophisticated neural architecture patterns that extend beyond basic MLP and CNN constructions. These patterns enable flexible composition of reward functions, normalization strategies, and uncertainty estimation.

### Wrapper Pattern Architecture

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        RewardNet["RewardNet<br/>(Abstract Base)"]
        RewardNetWrapper["RewardNetWrapper<br/>(Wrapper Base)"]
        ForwardWrapper["ForwardWrapper<br/>(Forward Behavior)"]
        PredictProcessedWrapper["PredictProcessedWrapper<br/>(Processing Behavior)"]
    end
    
    subgraph "Concrete Implementations"
        BasicRewardNet["BasicRewardNet<br/>MLP Implementation"]
        CnnRewardNet["CnnRewardNet<br/>CNN Implementation"]
        RewardEnsemble["RewardEnsemble<br/>Multiple Networks"]
    end
    
    subgraph "Wrapper Implementations"
        NormalizedRewardNet["NormalizedRewardNet<br/>Output Normalization"]
        ShapedRewardNet["ShapedRewardNet<br/>Potential Shaping"]
        AddSTDRewardWrapper["AddSTDRewardWrapper<br/>Uncertainty Addition"]
    end
    
    RewardNet --> BasicRewardNet
    RewardNet --> CnnRewardNet
    RewardNet --> RewardEnsemble
    RewardNet --> RewardNetWrapper
    
    RewardNetWrapper --> ForwardWrapper
    RewardNetWrapper --> PredictProcessedWrapper
    
    ForwardWrapper --> ShapedRewardNet
    PredictProcessedWrapper --> NormalizedRewardNet
    PredictProcessedWrapper --> AddSTDRewardWrapper
    
    BasicRewardNet -.-> NormalizedRewardNet
    ShapedRewardNet -.-> NormalizedRewardNet
```

The wrapper pattern enables layered composition of reward network behaviors. `ForwardWrapper` implementations modify the forward pass computation, while `PredictProcessedWrapper` implementations modify post-processing of predictions. The library enforces ordering constraints: forward wrappers must precede predict-processed wrappers.

**Sources:** [src/imitation/rewards/reward_nets.py:227-354]()

### Normalization Layer Hierarchy

```mermaid
graph TB
    subgraph "Normalization Hierarchy"
        BaseNorm["BaseNorm<br/>(Abstract Base)"]
        RunningNorm["RunningNorm<br/>Welford's Algorithm"]
        EMANorm["EMANorm<br/>Exponential Moving Average"]
    end
    
    subgraph "Integration Points"
        build_mlp["build_mlp()<br/>normalize_input_layer param"]
        NormalizeFeaturesExtractor["NormalizeFeaturesExtractor<br/>Policy Feature Processing"]
        NormalizedRewardNet["NormalizedRewardNet<br/>Reward Output Processing"]
    end
    
    BaseNorm --> RunningNorm
    BaseNorm --> EMANorm
    
    RunningNorm --> build_mlp
    EMANorm --> build_mlp
    RunningNorm --> NormalizeFeaturesExtractor
    EMANorm --> NormalizedRewardNet
```

The normalization system provides running statistics tracking for neural network inputs and outputs. `RunningNorm` uses Welford's algorithm for numerically stable variance computation, while `EMANorm` uses exponential decay weighting for streaming scenarios.

**Sources:** [src/imitation/util/networks.py:47-202](), [src/imitation/policies/base.py:123-149]()

## Reward Network System Architecture

The reward network system implements a sophisticated architecture for learning reward functions from various signal types, including demonstrations, preferences, and adversarial training.

### Core Reward Network Components

```mermaid
graph LR
    subgraph "Input Processing"
        preprocess["preprocess()<br/>obs, acts, next_obs, dones"]
        preprocessing["stable_baselines3.preprocessing<br/>Image normalization, flattening"]
    end
    
    subgraph "Forward Pass"
        forward["forward()<br/>Tensor -> Tensor"]
        BasicRewardNet_forward["BasicRewardNet.mlp<br/>Concatenated inputs"]
        CnnRewardNet_forward["CnnRewardNet.cnn<br/>Image processing"]
    end
    
    subgraph "Prediction Interface"
        predict_th["predict_th()<br/>No gradients, Tensor output"]
        predict["predict()<br/>No gradients, NumPy output"]
        predict_processed["predict_processed()<br/>With post-processing"]
    end
    
    preprocess --> preprocessing
    preprocessing --> forward
    forward --> BasicRewardNet_forward
    forward --> CnnRewardNet_forward
    BasicRewardNet_forward --> predict_th
    CnnRewardNet_forward --> predict_th
    predict_th --> predict
    predict --> predict_processed
```

The reward network interface standardizes state-action-next_state-done tuple processing across different neural architectures. The preprocessing pipeline handles observation normalization and tensor conversion, while the prediction interface provides multiple output formats for different use cases.

**Sources:** [src/imitation/rewards/reward_nets.py:16-225]()

### Uncertainty and Ensemble Architecture

```mermaid
graph TB
    subgraph "Uncertainty Estimation"
        RewardNetWithVariance["RewardNetWithVariance<br/>predict_reward_moments()"]
        RewardEnsemble["RewardEnsemble<br/>Multiple BasicRewardNet members"]
        AddSTDRewardWrapper["AddSTDRewardWrapper<br/>mean + α * std"]
    end
    
    subgraph "Ensemble Components"
        members["nn.ModuleList<br/>Individual reward networks"]
        predict_processed_all["predict_processed_all()<br/>All member outputs"]
        predict_reward_moments["predict_reward_moments()<br/>Mean and variance"]
    end
    
    RewardNetWithVariance --> RewardEnsemble
    RewardEnsemble --> members
    RewardEnsemble --> predict_processed_all
    RewardEnsemble --> predict_reward_moments
    RewardEnsemble --> AddSTDRewardWrapper
```

The uncertainty system enables epistemic uncertainty estimation through ensemble methods. `RewardEnsemble` maintains multiple reward networks and computes distributional statistics, while `AddSTDRewardWrapper` enables uncertainty-aware reward prediction with configurable pessimism/optimism.

**Sources:** [src/imitation/rewards/reward_nets.py:884-1070]()

### Potential Shaping Integration

```mermaid
graph LR
    subgraph "Shaping Components"
        ShapedRewardNet["ShapedRewardNet"]
        potential["potential()<br/>Callable[Tensor] -> Tensor"]
        BasicPotentialMLP["BasicPotentialMLP<br/>MLP-based potential"]
        BasicPotentialCNN["BasicPotentialCNN<br/>CNN-based potential"]
    end
    
    subgraph "Shaping Computation"
        base_reward["base.forward()<br/>Original reward"]
        new_potential["γ * Φ(s')<br/>Discounted next potential"]
        old_potential["Φ(s)<br/>Current potential"]
        shaped_reward["r' = r + γ*Φ(s') - Φ(s)<br/>Shaped reward"]
    end
    
    potential --> BasicPotentialMLP
    potential --> BasicPotentialCNN
    ShapedRewardNet --> base_reward
    ShapedRewardNet --> new_potential
    ShapedRewardNet --> old_potential
    base_reward --> shaped_reward
    new_potential --> shaped_reward
    old_potential --> shaped_reward
```

Potential shaping implements reward shaping theory to modify reward signals without changing optimal policies. The system handles variable-length episodes by setting terminal state potentials to zero, ensuring valid shaping properties.

**Sources:** [src/imitation/rewards/reward_nets.py:674-840]()

## Policy Architecture Patterns

The policy system extends Stable Baselines3 with specialized architectures for imitation learning scenarios, including non-trainable policies and interactive human-in-the-loop implementations.

### Policy Class Hierarchy

```mermaid
graph TB
    subgraph "Stable Baselines3 Base"
        BasePolicy["stable_baselines3.BasePolicy"]
        ActorCriticPolicy["stable_baselines3.ActorCriticPolicy"]
        SACPolicy["stable_baselines3.sac.SACPolicy"]
    end
    
    subgraph "Non-Trainable Policies"
        NonTrainablePolicy["NonTrainablePolicy<br/>Abstract base for fixed policies"]
        RandomPolicy["RandomPolicy<br/>action_space.sample()"]
        ZeroPolicy["ZeroPolicy<br/>Constant zero actions"]
    end
    
    subgraph "Specialized Trainable"
        FeedForward32Policy["FeedForward32Policy<br/>net_arch=[32, 32]"]
        SAC1024Policy["SAC1024Policy<br/>net_arch=[1024, 1024]"]
        NormalizeFeaturesExtractor["NormalizeFeaturesExtractor<br/>Input normalization"]
    end
    
    BasePolicy --> NonTrainablePolicy
    ActorCriticPolicy --> FeedForward32Policy
    SACPolicy --> SAC1024Policy
    BasePolicy --> NormalizeFeaturesExtractor
    
    NonTrainablePolicy --> RandomPolicy
    NonTrainablePolicy --> ZeroPolicy
```

The policy hierarchy separates trainable and non-trainable policies for different use cases. Non-trainable policies implement `_choose_action()` for deterministic behavior, while specialized trainable policies configure specific network architectures for research reproducibility.

**Sources:** [src/imitation/policies/base.py:17-150]()

### Interactive Policy System

```mermaid
graph TB
    subgraph "Interactive Policy Hierarchy"
        DiscreteInteractivePolicy["DiscreteInteractivePolicy<br/>Abstract keyboard input handler"]
        ImageObsDiscreteInteractivePolicy["ImageObsDiscreteInteractivePolicy<br/>Image rendering support"]
        AtariInteractivePolicy["AtariInteractivePolicy<br/>Atari-specific action mappings"]
    end
    
    subgraph "Input Processing"
        action_keys_names["action_keys_names<br/>OrderedDict[key, action_name]"]
        action_key_to_index["action_key_to_index<br/>Dict[key, action_index]"]
        _get_input_key["_get_input_key()<br/>Console input validation"]
    end
    
    subgraph "Rendering System"
        _render["_render()<br/>Abstract observation display"]
        matplotlib_render["plt.subplots(), ax.imshow()<br/>Image display"]
        _clean_up["_clean_up()<br/>Resource cleanup"]
    end
    
    DiscreteInteractivePolicy --> action_keys_names
    DiscreteInteractivePolicy --> action_key_to_index
    DiscreteInteractivePolicy --> _get_input_key
    DiscreteInteractivePolicy --> ImageObsDiscreteInteractivePolicy
    ImageObsDiscreteInteractivePolicy --> matplotlib_render
    ImageObsDiscreteInteractivePolicy --> AtariInteractivePolicy
    
    _render --> matplotlib_render
    matplotlib_render --> _clean_up
```

Interactive policies enable human-in-the-loop data collection by presenting observations and capturing keyboard input for action selection. The system supports extensible rendering backends and validates input against configured action mappings.

**Sources:** [src/imitation/policies/interactive.py:17-160]()

## Neural Network Construction Utilities

The network utilities provide advanced construction patterns for MLPs and CNNs with configurable normalization, dropout, and architectural constraints.

### Network Builder Architecture

```mermaid
graph LR
    subgraph "MLP Construction"
        build_mlp["build_mlp()<br/>Configurable MLP builder"]
        mlp_params["in_size, hid_sizes, out_size<br/>normalize_input_layer<br/>dropout_prob, activation"]
        mlp_layers["nn.Linear, activation<br/>nn.Dropout, normalization<br/>SqueezeLayer"]
    end
    
    subgraph "CNN Construction"  
        build_cnn["build_cnn()<br/>Configurable CNN builder"]
        cnn_params["in_channels, hid_channels<br/>kernel_size, stride, padding<br/>dropout_prob, activation"]
        cnn_layers["nn.Conv2d, activation<br/>nn.AdaptiveAvgPool2d<br/>nn.Flatten, nn.Linear"]
    end
    
    subgraph "Utility Components"
        SqueezeLayer["SqueezeLayer<br/>B*1 -> B tensor conversion"]
        training_mode["training_mode<br/>Context manager for eval/train"]
        evaluating["evaluating<br/>Evaluation context"]
    end
    
    build_mlp --> mlp_params
    mlp_params --> mlp_layers
    build_cnn --> cnn_params  
    cnn_params --> cnn_layers
    mlp_layers --> SqueezeLayer
    cnn_layers --> SqueezeLayer
    training_mode --> evaluating
```

The network builders enable consistent architecture construction across the codebase with standardized parameter interfaces. They support optional normalization layers, dropout, and output shape management through the squeeze layer pattern.

**Sources:** [src/imitation/util/networks.py:204-358]()

### Advanced Normalization Features

| Normalization Type | Update Algorithm | Use Case | Key Features |
|-------------------|------------------|----------|--------------|
| `RunningNorm` | Welford's Algorithm | Stable statistics | Numerically stable, unbiased variance |
| `EMANorm` | Exponential Moving Average | Streaming data | Configurable decay, recent sample emphasis |
| Input normalization | Applied at network input | Feature preprocessing | Integrated with `build_mlp` |
| Output normalization | Applied to network output | Reward standardization | Used in `NormalizedRewardNet` |

The normalization system provides both batch-agnostic running statistics and configurable exponential weighting for different statistical requirements in online learning scenarios.

**Sources:** [src/imitation/util/networks.py:98-202]()

---

# Page: Reward Networks and Neural Architectures

# Reward Networks and Neural Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/imitation/rewards/reward_nets.py](src/imitation/rewards/reward_nets.py)
- [src/imitation/testing/reward_nets.py](src/imitation/testing/reward_nets.py)
- [src/imitation/util/networks.py](src/imitation/util/networks.py)
- [tests/rewards/test_reward_nets.py](tests/rewards/test_reward_nets.py)
- [tests/util/test_networks.py](tests/util/test_networks.py)

</details>



## Purpose and Scope

This document covers the neural network architecture components used for reward function learning in imitation learning algorithms. This includes the base reward network abstractions, concrete implementations (MLP and CNN-based), wrapper systems for normalization and reward shaping, neural network building utilities, and ensemble methods.

For information about how reward networks are used in specific algorithms like GAIL and AIRL, see [Adversarial Methods (GAIL & AIRL)](#3.3). For reward network serialization and registry systems, see [Serialization and Registry System](#4.3).

## Core Reward Network Architecture

The reward network system is built around a hierarchical class structure that provides flexibility for different input types, architectures, and post-processing operations.

### Base Classes and Interfaces

The foundation of the reward network system consists of several abstract base classes that define key interfaces:

```mermaid
classDiagram
    class RewardNet {
        <<abstract>>
        +observation_space: gym.Space
        +action_space: gym.Space
        +normalize_images: bool
        +forward(state, action, next_state, done)*
        +preprocess(state, action, next_state, done)
        +predict_th(state, action, next_state, done)
        +predict(state, action, next_state, done)
        +predict_processed(state, action, next_state, done)
        +device: th.device
        +dtype: th.dtype
    }
    
    class RewardNetWithVariance {
        <<abstract>>
        +predict_reward_moments(state, action, next_state, done)*
    }
    
    class RewardNetWrapper {
        <<abstract>>
        +base: RewardNet
        -_base: RewardNet
    }
    
    class ForwardWrapper {
        <<abstract>>
    }
    
    class PredictProcessedWrapper {
        <<abstract>>
        +predict_processed(state, action, next_state, done)*
    }
    
    RewardNet <|-- RewardNetWithVariance
    RewardNet <|-- RewardNetWrapper
    RewardNetWrapper <|-- ForwardWrapper
    RewardNetWrapper <|-- PredictProcessedWrapper
```

The `RewardNet` class at [src/imitation/rewards/reward_nets.py:16-225]() defines the core interface that all reward networks must implement. It handles preprocessing of input data, provides both tensor and numpy interfaces, and manages device placement.

The `RewardNetWithVariance` class at [src/imitation/rewards/reward_nets.py:356-381]() extends the base interface for networks that can provide epistemic uncertainty estimates through variance predictions.

Sources: [src/imitation/rewards/reward_nets.py:16-381]()

### Wrapper System Architecture

The wrapper system provides a composable architecture for adding functionality to reward networks:

```mermaid
graph TD
    A["RewardNetWrapper"] --> B["ForwardWrapper"]
    A --> C["PredictProcessedWrapper"]
    B --> D["ShapedRewardNet"]
    C --> E["NormalizedRewardNet"]
    C --> F["AddSTDRewardWrapper"]
    
    G["Composition Rules"] --> H["ForwardWrapper must come before PredictProcessedWrapper"]
    G --> I["Wrappers compose through .base property"]
    G --> J["validate_wrapper_structure() enforces ordering"]
```

The wrapper hierarchy enforces strict composition rules at [src/imitation/rewards/reward_nets.py:275-301]() - `ForwardWrapper` instances cannot wrap `PredictProcessedWrapper` instances, ensuring that reward transformations happen in the correct order.

Sources: [src/imitation/rewards/reward_nets.py:227-354]()

## Concrete Reward Network Implementations

The library provides two main concrete implementations for different input modalities:

### MLP-Based Networks

```mermaid
graph LR
    A["Input Processing"] --> B["Conditional Flattening"]
    B --> C["Input Concatenation"]
    C --> D["MLP Network"]
    D --> E["Reward Output"]
    
    F["use_state"] --> B
    G["use_action"] --> B
    H["use_next_state"] --> B
    I["use_done"] --> B
```

The `BasicRewardNet` at [src/imitation/rewards/reward_nets.py:383-458]() provides an MLP-based implementation that can selectively use different components of the transition tuple (state, action, next state, done flag) as inputs.

Key features:
- Configurable input selection via `use_state`, `use_action`, `use_next_state`, `use_done` flags
- Automatic flattening of input components
- Built on top of `networks.build_mlp()` utility

### CNN-Based Networks

```mermaid
graph LR
    A["Image Inputs"] --> B["HWC to CHW Transpose"]
    B --> C["Channel Concatenation"]
    C --> D["CNN Network"]
    D --> E["Action/Done Processing"]
    E --> F["Reward Output"]
    
    G["hwc_format"] --> B
    H["use_action"] --> E
    I["use_done"] --> E
```

The `CnnRewardNet` at [src/imitation/rewards/reward_nets.py:460-601]() handles image-based observations with support for discrete actions and done flags.

Key constraints and features:
- Requires image observation spaces (validated at [src/imitation/rewards/reward_nets.py:508-511]())
- Only supports `Discrete` action spaces when `use_action=True`
- Handles both HWC and CHW image formats via `hwc_format` parameter
- Uses `cnn_transpose()` utility for format conversion at [src/imitation/rewards/reward_nets.py:603-610]()

Sources: [src/imitation/rewards/reward_nets.py:383-611]()

## Neural Network Building Utilities

The `networks.py` module provides the foundational building blocks used by reward networks:

### MLP Construction Pipeline

```mermaid
flowchart TD
    A["build_mlp()"] --> B["Input Normalization Layer"]
    B --> C["Hidden Layers Loop"]
    C --> D["Activation Functions"]
    D --> E["Dropout Layers"]  
    E --> F["Final Dense Layer"]
    F --> G["Optional Squeeze Layer"]
    
    H["normalize_input_layer"] --> B
    I["hid_sizes"] --> C
    J["activation"] --> D
    K["dropout_prob"] --> E
    L["squeeze_output"] --> G
```

The `build_mlp()` function at [src/imitation/util/networks.py:204-283]() constructs MLPs with optional input normalization, configurable hidden layers, dropout, and output squeezing.

### CNN Construction Pipeline

```mermaid
flowchart TD
    A["build_cnn()"] --> B["Convolutional Layers Loop"]
    B --> C["Activation Functions"]
    C --> D["Dropout Layers"]
    D --> E["Adaptive Average Pooling"]
    E --> F["Flatten Layer"]
    F --> G["Final Dense Layer"]
    G --> H["Optional Squeeze Layer"]
    
    I["hid_channels"] --> B
    J["kernel_size, stride, padding"] --> B
    K["activation"] --> C
    L["dropout_prob"] --> D
    M["squeeze_output"] --> H
```

The `build_cnn()` function at [src/imitation/util/networks.py:286-357]() creates CNNs with configurable convolutional layers followed by adaptive pooling and a final dense layer.

Sources: [src/imitation/util/networks.py:204-357]()

## Normalization and Wrapper Components

### Reward Normalization

```mermaid
graph TD
    A["Raw Reward Network"] --> B["NormalizedRewardNet Wrapper"]
    B --> C["predict_processed() Override"]
    C --> D["Base Network Prediction"]
    D --> E["Normalization Layer"]
    E --> F["Normalized Output"]
    
    G["RunningNorm/EMANorm"] --> E
    H["update_stats"] --> E
```

The `NormalizedRewardNet` wrapper at [src/imitation/rewards/reward_nets.py:613-672]() applies normalization to reward outputs using configurable normalization layers.

### Reward Shaping

```mermaid
graph TD
    A["State Transition"] --> B["Base Reward"]
    B --> C["Potential Function"]
    C --> D["Shaping Calculation"]
    D --> E["Final Shaped Reward"]
    
    F["potential(next_state)"] --> D
    G["potential(state)"] --> D
    H["discount_factor"] --> D
    I["r' = r + γΦ(s') - Φ(s)"] --> D
    
    J["Terminal State Handling"] --> K["Fix Φ(terminal) = 0"]
    K --> D
```

The `ShapedRewardNet` at [src/imitation/rewards/reward_nets.py:674-737]() implements potential-based reward shaping with proper handling of terminal states for variable-length episodes.

Sources: [src/imitation/rewards/reward_nets.py:613-737]()

### Normalization Layer Implementations

The system provides two main normalization approaches:

| Layer Type | Update Method | Use Case |
|------------|---------------|----------|
| `RunningNorm` | Welford's algorithm | Precise running statistics |
| `EMANorm` | Exponential moving average | Weighted recent samples |

Both inherit from `BaseNorm` at [src/imitation/util/networks.py:47-96]() and provide:
- Automatic statistics updates during training
- Fixed normalization during evaluation  
- Numerically stable computation methods

The `RunningNorm` implementation at [src/imitation/util/networks.py:98-135]() uses Chan et al.'s algorithm for numerically stable running variance computation.

The `EMANorm` implementation at [src/imitation/util/networks.py:137-202]() provides exponential decay weighting with batch-mode updates.

Sources: [src/imitation/util/networks.py:47-202]()

## Ensemble Methods and Uncertainty Estimation

### Reward Ensemble Architecture

```mermaid
graph TD
    A["RewardEnsemble"] --> B["Multiple Member Networks"]
    B --> C["predict_processed_all()"]
    C --> D["Individual Predictions"]
    D --> E["Statistical Aggregation"]
    E --> F["Mean Prediction"]
    E --> G["Variance Estimate"]
    
    H["Member 1"] --> D
    I["Member 2"] --> D  
    J["Member N"] --> D
    
    K["AddSTDRewardWrapper"] --> L["Mean + α * StdDev"]
    F --> K
    G --> K
```

The `RewardEnsemble` class at [src/imitation/rewards/reward_nets.py:884-1017]() implements a mean ensemble that provides both point estimates and uncertainty quantification through variance calculation.

Key methods:
- `predict_processed_all()`: Gets predictions from all ensemble members
- `predict_reward_moments()`: Returns mean and variance estimates
- Automatic variance calculation using unbiased estimator

### Uncertainty-Aware Reward Modification

The `AddSTDRewardWrapper` at [src/imitation/rewards/reward_nets.py:1019-1050]() enables uncertainty-aware reward modification by adding a multiple of the standard deviation to the mean reward:

```
reward_modified = mean_reward + α * std_reward
```

This supports both optimistic (α > 0) and pessimistic (α < 0) reward modification strategies.

Sources: [src/imitation/rewards/reward_nets.py:884-1050]()

## Testing Infrastructure

### Mock Networks and Test Utilities

```mermaid
graph TD
    A["Testing Infrastructure"] --> B["MockRewardNet"]
    B --> C["Configurable Return Values"]
    C --> D["Test Isolation"]
    
    A --> E["make_ensemble()"]
    E --> F["Ensemble Testing"]
    
    A --> G["Parameterized Tests"]
    G --> H["Multiple Environments"]
    G --> I["Multiple Network Types"]
    G --> J["Multiple Configurations"]
```

The testing infrastructure at [src/imitation/testing/reward_nets.py]() provides:

- `MockRewardNet`: A controllable mock implementation for unit testing
- `make_ensemble()`: Factory function for creating test ensembles
- Comprehensive test coverage across environment types and network configurations

The test suite at [tests/rewards/test_reward_nets.py]() validates:
- Network initialization across different environments
- Serialization/deserialization consistency  
- Wrapper composition rules and ordering
- Ensemble statistical properties
- Input validation and error handling

Sources: [src/imitation/testing/reward_nets.py](), [tests/rewards/test_reward_nets.py](), [tests/util/test_networks.py]()

---

# Page: Policy Architecture and Interactive Policies

# Policy Architecture and Interactive Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/train_dagger_atari_interactive_policy.py](examples/train_dagger_atari_interactive_policy.py)
- [src/imitation/policies/base.py](src/imitation/policies/base.py)
- [src/imitation/policies/interactive.py](src/imitation/policies/interactive.py)
- [tests/policies/test_interactive.py](tests/policies/test_interactive.py)
- [tests/policies/test_policies.py](tests/policies/test_policies.py)

</details>



## Purpose and Scope

This document covers the policy implementations in the imitation library, focusing on the core policy architecture and interactive policies for human-in-the-loop training. The policy system provides both standard neural network policies and interactive policies that allow human experts to provide demonstrations in real-time.

For information about policy serialization and loading, see [4.3](#4.3). For algorithm-specific policy usage in training scripts, see [5.1](#5.1).

## Policy Architecture Overview

The policy system is built on a hierarchical class structure that extends Stable Baselines3's policy framework with specialized implementations for imitation learning.

### Policy Class Hierarchy

```mermaid
graph TB
    subgraph "Stable Baselines3"
        BasePolicy["BasePolicy<br/>(SB3)"]
        ActorCriticPolicy["ActorCriticPolicy<br/>(SB3)"] 
        SACPolicy["SACPolicy<br/>(SB3)"]
    end
    
    subgraph "Imitation Base Classes"
        NonTrainablePolicy["NonTrainablePolicy<br/>base.py"]
        DiscreteInteractivePolicy["DiscreteInteractivePolicy<br/>interactive.py"]
    end
    
    subgraph "Concrete Implementations"
        RandomPolicy["RandomPolicy<br/>base.py"]
        ZeroPolicy["ZeroPolicy<br/>base.py"]
        FeedForward32Policy["FeedForward32Policy<br/>base.py"]
        SAC1024Policy["SAC1024Policy<br/>base.py"]
        ImageObsDiscreteInteractivePolicy["ImageObsDiscreteInteractivePolicy<br/>interactive.py"]
        AtariInteractivePolicy["AtariInteractivePolicy<br/>interactive.py"]
    end
    
    subgraph "Feature Extractors"
        FlattenExtractor["FlattenExtractor<br/>(SB3)"]
        NormalizeFeaturesExtractor["NormalizeFeaturesExtractor<br/>base.py"]
    end
    
    BasePolicy --> NonTrainablePolicy
    BasePolicy --> DiscreteInteractivePolicy
    ActorCriticPolicy --> FeedForward32Policy
    SACPolicy --> SAC1024Policy
    
    NonTrainablePolicy --> RandomPolicy
    NonTrainablePolicy --> ZeroPolicy
    DiscreteInteractivePolicy --> ImageObsDiscreteInteractivePolicy
    ImageObsDiscreteInteractivePolicy --> AtariInteractivePolicy
    
    FlattenExtractor --> NormalizeFeaturesExtractor
```

**Sources:** [src/imitation/policies/base.py:1-150](), [src/imitation/policies/interactive.py:1-160]()

## Core Policy Classes

### NonTrainablePolicy Base Class

The `NonTrainablePolicy` class serves as the foundation for policies that don't require gradient-based training, such as interactive policies and simple baseline policies.

| Feature | Description |
|---------|-------------|
| **Base Class** | `policies.BasePolicy` from Stable Baselines3 |
| **Key Method** | `_choose_action()` - abstract method for action selection |
| **Tensor Handling** | Converts between PyTorch tensors and NumPy arrays |
| **Observation Support** | Handles both standard and dictionary observations |

The class implements the `_predict()` method to handle batched observations and convert between tensor formats:

```python
# Key workflow in NonTrainablePolicy._predict()
for np_ob in np_obs:
    np_ob_unwrapped = types.maybe_unwrap_dictobs(np_ob)
    assert self.observation_space.contains(np_ob_unwrapped)
    np_actions.append(self._choose_action(np_ob_unwrapped))
```

**Sources:** [src/imitation/policies/base.py:17-58]()

### Simple Policy Implementations

#### RandomPolicy

Returns random actions sampled from the action space:

```python
def _choose_action(self, obs):
    return self.action_space.sample()
```

#### ZeroPolicy

Returns constant zero actions, with validation that zero actions are valid in the action space:

```python
def __init__(self, observation_space, action_space):
    self._zero_action = np.zeros_like(action_space.sample(), dtype=action_space.dtype)
    if self._zero_action not in action_space:
        raise ValueError(f"Zero action {self._zero_action} not in action space")
```

**Sources:** [src/imitation/policies/base.py:60-90]()

## Interactive Policies

Interactive policies enable human-in-the-loop training by querying users for actions in real-time. This is particularly useful for generating expert demonstrations or providing corrections during training.

### Interactive Policy Architecture

```mermaid
graph TB
    subgraph "Interactive Policy Workflow"
        ObsInput["Observation Input<br/>np.ndarray | Dict"]
        Render["_render()<br/>Display observation"]
        GetInput["_get_input_key()<br/>Query user for action"]
        ValidateInput["Validate Input<br/>Check against action_keys_names"]
        MapAction["Map Key to Action<br/>action_key_to_index"]
        CleanUp["_clean_up()<br/>Clean up display"]
        ActionOutput["Action Output<br/>np.ndarray"]
    end
    
    subgraph "Key Components"
        ActionKeysNames["action_keys_names<br/>OrderedDict[key, name]"]
        ActionKeyToIndex["action_key_to_index<br/>Dict[key, int]"]
        ClearScreen["clear_screen_on_query<br/>bool"]
    end
    
    ObsInput --> Render
    Render --> GetInput
    GetInput --> ValidateInput
    ValidateInput --> MapAction
    MapAction --> CleanUp
    CleanUp --> ActionOutput
    
    ActionKeysNames --> GetInput
    ActionKeysNames --> ValidateInput
    ActionKeyToIndex --> MapAction
    ClearScreen --> Render
```

**Sources:** [src/imitation/policies/interactive.py:17-96]()

### Discrete Interactive Policy

The `DiscreteInteractivePolicy` provides the foundation for interactive policies with discrete action spaces:

| Component | Purpose |
|-----------|---------|
| **action_keys_names** | `OrderedDict` mapping keyboard keys to semantic action names |
| **action_key_to_index** | Dictionary for fast key-to-action conversion |
| **clear_screen_on_query** | Boolean controlling console clearing behavior |

The action selection process validates user input and provides feedback:

```python
def _get_input_key(self) -> str:
    print("Please select an action. Possible choices in [ACTION_NAME:KEY] format:",
          ", ".join([f"{n}:{k}" for k, n in self.action_keys_names.items()]))
    
    key = input("Your choice (enter key):")
    while key not in self.action_keys_names.keys():
        key = input("Invalid key, please try again! Your choice (enter key):")
    
    return key
```

**Sources:** [src/imitation/policies/interactive.py:17-88]()

### Image-Based Interactive Policies

#### ImageObsDiscreteInteractivePolicy

Extends discrete interactive policies to handle image observations by rendering them using matplotlib:

```python
def _render(self, obs: np.ndarray) -> plt.Figure:
    img = self._prepare_obs_image(obs)
    fig, ax = plt.subplots()
    ax.imshow(img, cmap="gray", vmin=0, vmax=255)
    ax.axis("off")
    fig.show()
    return fig
```

#### AtariInteractivePolicy

Specialized for Atari environments with predefined key mappings:

| Action | Key | Action | Key |
|--------|-----|--------|-----|
| NOOP | 1 | FIRE | 2 |
| UP | w | DOWN | x |
| LEFT | a | RIGHT | d |
| UPFIRE | t | DOWNFIRE | b |

The policy automatically configures itself based on the environment's available actions:

```python
action_names = (
    env.get_action_meanings()
    if isinstance(env, atari_env.AtariEnv)
    else env.env_method("get_action_meanings", indices=[0])[0]
)
action_keys_names = collections.OrderedDict(
    [(ATARI_ACTION_NAMES_TO_KEYS[name], name) for name in action_names]
)
```

**Sources:** [src/imitation/policies/interactive.py:97-160]()

## Specialized Policy Architectures

### FeedForward32Policy

A specialized actor-critic policy designed to match the original AIRL paper implementation:

| Feature | Configuration |
|---------|---------------|
| **Hidden Layers** | 2 layers of 32 units each |
| **Weight Sharing** | Policy and value networks share weights except final layer |
| **Architecture** | Different from SB3 default (64 units, separate networks) |

```python
class FeedForward32Policy(policies.ActorCriticPolicy):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs, net_arch=[32, 32])
```

### SAC1024Policy

Implements the SAC policy architecture from the PEBBLE paper:

| Feature | Configuration |
|---------|---------------|
| **Hidden Layers** | 2 layers of 1024 units each |
| **Purpose** | Matches PEBBLE paper implementation |
| **Base Class** | `sac_policies.SACPolicy` |

```python
class SAC1024Policy(sac_policies.SACPolicy):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs, net_arch=[1024, 1024])
```

**Sources:** [src/imitation/policies/base.py:92-121]()

### Feature Extractors

#### NormalizeFeaturesExtractor

Extends the standard flatten extractor with observation normalization:

```mermaid
graph LR
    RawObs["Raw Observations<br/>gym.Space"] --> Flatten["FlattenExtractor<br/>Flatten to 1D"]
    Flatten --> Normalize["normalize_class<br/>RunningNorm | BatchNorm"]
    Normalize --> ProcessedObs["Processed Features<br/>Tensor"]
    
    subgraph "Normalization Options"
        RunningNorm["RunningNorm<br/>(default)"]
        BatchNorm["nn.BatchNorm*"]
        LayerNorm["nn.LayerNorm"]
    end
    
    RunningNorm --> Normalize
    BatchNorm --> Normalize  
    LayerNorm --> Normalize
```

The extractor is configurable with different normalization schemes:

```python
def __init__(self, observation_space, normalize_class=networks.RunningNorm):
    super().__init__(observation_space)
    self.normalize = normalize_class(self.features_dim)

def forward(self, observations):
    flattened = super().forward(observations)
    return self.normalize(flattened)
```

**Sources:** [src/imitation/policies/base.py:123-150]()

## Usage Patterns

### Interactive Policy Training with DAgger

Interactive policies are commonly used with DAgger for iterative improvement:

```python
# From examples/train_dagger_atari_interactive_policy.py
env = vec_env.DummyVecEnv([lambda: gym.wrappers.TimeLimit(gym.make("Pong-v4"), 10)])
expert = interactive.AtariInteractivePolicy(env)

bc_trainer = bc.BC(
    observation_space=env.observation_space,
    action_space=env.action_space,
    rng=rng,
)

dagger_trainer = dagger.SimpleDAggerTrainer(
    venv=env,
    expert_policy=expert,
    bc_trainer=bc_trainer,
    rng=rng,
)
```

### Policy Validation and Testing

The testing infrastructure validates that policies produce valid actions:

```python
# Policy action validation pattern
for a in transitions.acts:
    assert venv.action_space.contains(a)
```

**Sources:** [examples/train_dagger_atari_interactive_policy.py:1-42](), [tests/policies/test_policies.py:27-44](), [tests/policies/test_interactive.py:44-85]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/1_train_bc.ipynb](docs/tutorials/1_train_bc.ipynb)
- [docs/tutorials/2_train_dagger.ipynb](docs/tutorials/2_train_dagger.ipynb)
- [docs/tutorials/3_train_gail.ipynb](docs/tutorials/3_train_gail.ipynb)
- [docs/tutorials/4_train_airl.ipynb](docs/tutorials/4_train_airl.ipynb)
- [docs/tutorials/7_train_density.ipynb](docs/tutorials/7_train_density.ipynb)
- [docs/tutorials/9_compare_baselines.ipynb](docs/tutorials/9_compare_baselines.ipynb)

</details>



This page documents the collection of Jupyter notebook tutorials that demonstrate practical usage of the imitation learning algorithms implemented in this library. The tutorials provide hands-on examples for training agents using different imitation learning approaches, from basic behavioral cloning to advanced adversarial methods.

For information about the core algorithm implementations, see [Core Algorithms](#3). For details about training scripts and execution infrastructure, see [Training and Execution](#5).

## Tutorial Organization and Learning Path

The tutorials are structured to provide a progressive learning experience, starting with simple supervised learning approaches and advancing to more complex interactive and adversarial methods.

```mermaid
graph TD
    subgraph "Foundational Concepts"
        BC["1_train_bc.ipynb<br/>Behavioral Cloning<br/>Supervised Learning"]
        DAgger["2_train_dagger.ipynb<br/>DAgger Algorithm<br/>Interactive Learning"]
    end
    
    subgraph "Adversarial Methods"
        GAIL["3_train_gail.ipynb<br/>GAIL Training<br/>Discriminator-based"]
        AIRL["4_train_airl.ipynb<br/>AIRL Training<br/>Reward Recovery"]
    end
    
    subgraph "Alternative Approaches"
        Density["7_train_density.ipynb<br/>Density-based Learning<br/>State Distribution"]
    end
    
    subgraph "Evaluation & Comparison"
        Compare["9_compare_baselines.ipynb<br/>Statistical Comparison<br/>Performance Testing"]
    end
    
    BC --> DAgger
    BC --> GAIL
    GAIL --> AIRL
    DAgger --> Compare
    GAIL --> Compare
    AIRL --> Compare
    Density --> Compare
    
    style BC fill:#f9f9f9
    style DAgger fill:#f9f9f9
    style GAIL fill:#f9f9f9
    style AIRL fill:#f9f9f9
```

Sources: [docs/tutorials/1_train_bc.ipynb:1-208](), [docs/tutorials/2_train_dagger.ipynb:1-129](), [docs/tutorials/3_train_gail.ipynb:1-232](), [docs/tutorials/4_train_airl.ipynb:1-190](), [docs/tutorials/7_train_density.ipynb:1-214](), [docs/tutorials/9_compare_baselines.ipynb:1-482]()

## Tutorial-to-Code Entity Mapping

This diagram shows how each tutorial connects to the core classes and functions in the imitation learning library:

```mermaid
graph LR
    subgraph "Tutorial Files"
        T1["1_train_bc.ipynb"]
        T2["2_train_dagger.ipynb"] 
        T3["3_train_gail.ipynb"]
        T4["4_train_airl.ipynb"]
        T7["7_train_density.ipynb"]
        T9["9_compare_baselines.ipynb"]
    end
    
    subgraph "Core Algorithm Classes"
        BCClass["bc.BC"]
        DAggerClass["dagger.SimpleDAggerTrainer"]
        GAILClass["adversarial.gail.GAIL"]
        AIRLClass["adversarial.airl.AIRL"]
        DensityClass["density.DensityAlgorithm"]
    end
    
    subgraph "Reward Network Classes"
        BasicRN["reward_nets.BasicRewardNet"]
        ShapedRN["reward_nets.BasicShapedRewardNet"]
    end
    
    subgraph "Data Infrastructure"
        LoadPolicy["serialize.load_policy"]
        Rollout["rollout.rollout"]
        MakeVecEnv["util.make_vec_env"]
        RolloutWrapper["wrappers.RolloutInfoWrapper"]
        FlattenTrajs["rollout.flatten_trajectories"]
    end
    
    subgraph "Evaluation Functions"
        EvaluatePolicy["stable_baselines3.common.evaluation.evaluate_policy"]
        RewardImprovement["testing.reward_improvement.is_significant_reward_improvement"]
    end
    
    T1 --> BCClass
    T1 --> LoadPolicy
    T1 --> Rollout
    T1 --> FlattenTrajs
    T1 --> EvaluatePolicy
    
    T2 --> DAggerClass
    T2 --> BCClass
    T2 --> LoadPolicy
    T2 --> EvaluatePolicy
    
    T3 --> GAILClass
    T3 --> BasicRN
    T3 --> LoadPolicy
    T3 --> Rollout
    T3 --> EvaluatePolicy
    
    T4 --> AIRLClass
    T4 --> ShapedRN
    T4 --> LoadPolicy
    T4 --> Rollout
    T4 --> EvaluatePolicy
    
    T7 --> DensityClass
    T7 --> LoadPolicy
    T7 --> Rollout
    T7 --> EvaluatePolicy
    
    T9 --> BCClass
    T9 --> DAggerClass
    T9 --> RewardImprovement
    T9 --> EvaluatePolicy
```

Sources: [docs/tutorials/1_train_bc.ipynb:138-145](), [docs/tutorials/2_train_dagger.ipynb:62-79](), [docs/tutorials/3_train_gail.ipynb:88-122](), [docs/tutorials/4_train_airl.ipynb:94-127](), [docs/tutorials/7_train_density.ipynb:95-105](), [docs/tutorials/9_compare_baselines.ipynb:242-256]()

## Tutorial Overview

| Tutorial | Algorithm | Environment | Key Concepts | Duration |
|----------|-----------|-------------|--------------|----------|
| `1_train_bc.ipynb` | Behavioral Cloning | `seals/CartPole-v0` | Supervised learning from demonstrations | Short |
| `2_train_dagger.ipynb` | DAgger | `seals/CartPole-v0` | Interactive policy improvement | Short |
| `3_train_gail.ipynb` | GAIL | `seals/CartPole-v0` | Adversarial discriminator training | Medium |
| `4_train_airl.ipynb` | AIRL | `seals/CartPole-v0` | Shaped reward recovery | Medium |
| `7_train_density.ipynb` | Density Baselines | `Pendulum-v1` | State density estimation | Medium |
| `9_compare_baselines.ipynb` | Multiple | `CartPole-v1` | Statistical significance testing | Long |

## Common Tutorial Infrastructure

All tutorials share a consistent infrastructure pattern that demonstrates best practices for using the imitation learning library:

```mermaid
graph TB
    subgraph "Expert Setup"
        LoadExpert["load_policy()<br/>HuggingFace Hub"]
        CreateEnv["make_vec_env()<br/>Vectorized Environment"]
        WrapEnv["RolloutInfoWrapper<br/>Data Collection"]
    end
    
    subgraph "Data Generation"
        GenerateRollouts["rollout.rollout()<br/>Expert Trajectories"]
        ProcessData["flatten_trajectories()<br/>Transition Format"]
    end
    
    subgraph "Algorithm Training"
        InitAlgorithm["Algorithm Constructor<br/>BC, GAIL, AIRL, etc."]
        TrainModel["train() method<br/>Core Learning Loop"]
    end
    
    subgraph "Evaluation Pipeline"
        EvalBefore["evaluate_policy()<br/>Pre-training Performance"]
        EvalAfter["evaluate_policy()<br/>Post-training Performance"]
        CompareResults["Performance Comparison<br/>Statistical Testing"]
    end
    
    LoadExpert --> CreateEnv
    CreateEnv --> WrapEnv
    WrapEnv --> GenerateRollouts
    GenerateRollouts --> ProcessData
    ProcessData --> InitAlgorithm
    InitAlgorithm --> EvalBefore
    EvalBefore --> TrainModel
    TrainModel --> EvalAfter
    EvalAfter --> CompareResults
```

Sources: [docs/tutorials/1_train_bc.ipynb:34-52](), [docs/tutorials/3_train_gail.ipynb:29-49](), [docs/tutorials/4_train_airl.ipynb:26-53]()

### Expert Policy Loading

Most tutorials use the consistent pattern of loading pre-trained expert policies from the HuggingFace model hub:

```python
expert = load_policy(
    "ppo-huggingface",
    organization="HumanCompatibleAI", 
    env_name="seals/CartPole-v0",
    venv=env,
)
```

Sources: [docs/tutorials/1_train_bc.ipynb:47-52](), [docs/tutorials/3_train_gail.ipynb:44-49]()

### Environment Configuration

The tutorials consistently use the `seals` package variants of environments to ensure fixed episode durations, which is important for fair algorithm comparison:

```python
env = make_vec_env(
    "seals:seals/CartPole-v0",
    rng=np.random.default_rng(SEED),
    post_wrappers=[
        lambda env, _: RolloutInfoWrapper(env)
    ],
)
```

Sources: [docs/tutorials/1_train_bc.ipynb:40-46](), [docs/tutorials/3_train_gail.ipynb:36-43]()

### Data Collection Pattern

Trajectory generation follows a standard pattern using the `rollout` module:

```python
rollouts = rollout.rollout(
    expert,
    env,
    rollout.make_sample_until(min_timesteps=None, min_episodes=60),
    rng=np.random.default_rng(SEED),
)
```

Sources: [docs/tutorials/1_train_bc.ipynb:95-100](), [docs/tutorials/3_train_gail.ipynb:67-72]()

## Statistical Comparison Framework

Tutorial `9_compare_baselines.ipynb` introduces the `is_significant_reward_improvement` function for rigorous algorithm comparison:

```python
significant = is_significant_reward_improvement(
    baseline_rewards, improved_rewards, 0.001
)
```

This function performs permutation tests to determine if performance differences are statistically significant, addressing the common problem of making conclusions based on insufficient evidence.

Sources: [docs/tutorials/9_compare_baselines.ipynb:132-145](), [docs/tutorials/9_compare_baselines.ipynb:162-175]()

## Integration with Training Scripts

The tutorial patterns directly correspond to the command-line training scripts documented in [Training Scripts](#5.1). The notebook examples can be adapted to use the Sacred configuration system for larger experiments.

Sources: [docs/tutorials/1_train_bc.ipynb:1-208](), [docs/tutorials/2_train_dagger.ipynb:1-129](), [docs/tutorials/3_train_gail.ipynb:1-232](), [docs/tutorials/4_train_airl.ipynb:1-190](), [docs/tutorials/7_train_density.ipynb:1-214](), [docs/tutorials/9_compare_baselines.ipynb:1-482]()