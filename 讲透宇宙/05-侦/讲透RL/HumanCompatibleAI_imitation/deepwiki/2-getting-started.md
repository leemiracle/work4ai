<!-- source: DeepWiki mcp.deepwiki.com · repo HumanCompatibleAI/imitation · page 2 Getting Started · fetched 2026-11-13 -->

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

