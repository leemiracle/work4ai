<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/BenchMARL · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/usage/installation.rst](docs/source/usage/installation.rst)
- [notebooks/run.ipynb](notebooks/run.ipynb)
- [test/test_magent.py](test/test_magent.py)
- [test/utils.py](test/utils.py)

</details>



This page provides an overview of how to get started with BenchMARL, including installation basics and the main ways to run experiments. It covers the essential entry points and workflows needed to begin using the library effectively.

For detailed installation instructions including environment-specific dependencies, see [Installation](#2.1). For comprehensive tutorial examples with step-by-step guidance, see [Quick Start Tutorial](#2.2). For deeper understanding of the underlying system design, see [Core Concepts](#3).

## Overview

BenchMARL provides multiple ways to run multi-agent reinforcement learning experiments, each suited to different use cases and workflows. The library is designed around a configuration-driven approach that allows experiments to be defined declaratively and executed through various interfaces.

### Entry Points and Usage Patterns

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["Command Line Interface<br/>benchmarl/run.py"]
        Python["Python API<br/>Direct Import Usage"]
        Notebook["Jupyter Notebooks<br/>Interactive Development"]
    end
    
    subgraph "Core Orchestration"
        Experiment["Experiment Class<br/>Single Experiment Runner"]
        Benchmark["Benchmark Class<br/>Multi-Experiment Manager"]
        ExperimentConfig["ExperimentConfig<br/>Training Parameters"]
    end
    
    subgraph "Configuration System"
        YAML["YAML Config Files<br/>Declarative Setup"]
        Hydra["Hydra Framework<br/>Config Composition"]
        Registry["Component Registries<br/>Available Options"]
    end
    
    CLI --> Hydra
    Python --> Experiment
    Python --> Benchmark
    Notebook --> Python
    
    Hydra --> YAML
    Hydra --> Registry
    Hydra --> ExperimentConfig
    
    Experiment --> ExperimentConfig
    Benchmark --> Experiment
    
    ExperimentConfig --> "Training Loop"
    
    style CLI fill:#f9f9f9
    style Python fill:#f9f9f9
    style Experiment fill:#e8f4f8
    style Benchmark fill:#e8f4f8
```

**Title:** BenchMARL Entry Points and Core Workflow

Sources: [benchmarl/run.py](), [notebooks/run.ipynb:154-181](), [benchmarl/experiment.py](), [benchmarl/benchmark.py]()

## Installation Overview

BenchMARL has a modular installation approach where the core library provides the essential framework, and optional dependencies can be installed based on your specific needs.

### Basic Installation

The minimal installation provides the core BenchMARL functionality:

```bash
pip install benchmarl
```

For development or to access configuration files and examples:

```bash
git clone https://github.com/facebookresearch/BenchMARL.git
pip install -e BenchMARL
```

### Component Dependencies

BenchMARL's modular design means most environment and model dependencies are optional:

| Component Type | Examples | Installation Command |
|----------------|----------|---------------------|
| Environments | VMAS, PettingZoo, SMACv2 | `pip install vmas "pettingzoo[all]"` |
| Models | GNN architectures | `pip install torch_geometric` |
| Logging | Weights & Biases, video rendering | `pip install wandb moviepy` |

For comprehensive installation details including environment-specific setup instructions, see [Installation](#2.1).

Sources: [docs/source/usage/installation.rst:17-31](), [docs/source/usage/installation.rst:48-98]()

## Quick Usage Examples

### Command Line Interface

The CLI provides the quickest way to run experiments using predefined configurations:

```bash
# Single experiment
python benchmarl/run.py algorithm=mappo task=vmas/balance experiment.max_n_frames=12000

# Multi-run benchmark
python benchmarl/run.py -m algorithm=mappo,qmix task=vmas/balance,vmas/sampling seed=0,1
```

### Python API Usage

```mermaid
graph LR
    subgraph "Configuration Loading"
        ExperimentConfig["ExperimentConfig.get_from_yaml()"]
        AlgoConfig["MappoConfig.get_from_yaml()"]
        TaskConfig["VmasTask.BALANCE.get_from_yaml()"]
        ModelConfig["MlpConfig.get_from_yaml()"]
    end
    
    subgraph "Experiment Creation"
        Experiment["Experiment(__init__)"]
        Run["experiment.run()"]
    end
    
    subgraph "Multi-Experiment"
        Benchmark["Benchmark(__init__)"]
        Sequential["benchmark.run_sequential()"]
    end
    
    ExperimentConfig --> Experiment
    AlgoConfig --> Experiment
    TaskConfig --> Experiment
    ModelConfig --> Experiment
    
    Experiment --> Run
    
    ExperimentConfig --> Benchmark
    AlgoConfig --> Benchmark
    TaskConfig --> Benchmark
    ModelConfig --> Benchmark
    
    Benchmark --> Sequential
    
    style Experiment fill:#e8f4f8
    style Benchmark fill:#e8f4f8
```

**Title:** Python API Configuration and Execution Flow

For single experiments:

```python
from benchmarl.algorithms import MappoConfig
from benchmarl.environments import VmasTask
from benchmarl.experiment import Experiment, ExperimentConfig
from benchmarl.models.mlp import MlpConfig

# Load configurations from YAML files
experiment_config = ExperimentConfig.get_from_yaml()
task = VmasTask.BALANCE.get_from_yaml()
algorithm_config = MappoConfig.get_from_yaml()
model_config = MlpConfig.get_from_yaml()

# Create and run experiment
experiment = Experiment(
    task=task,
    algorithm_config=algorithm_config,
    model_config=model_config,
    seed=0,
    config=experiment_config,
)
experiment.run()
```

For benchmarking multiple experiments:

```python
from benchmarl.benchmark import Benchmark

benchmark = Benchmark(
    algorithm_configs=[MappoConfig.get_from_yaml(), QmixConfig.get_from_yaml()],
    tasks=[VmasTask.BALANCE.get_from_yaml(), VmasTask.SAMPLING.get_from_yaml()],
    seeds={0, 1},
    experiment_config=experiment_config,
    model_config=model_config,
)
benchmark.run_sequential()
```

Sources: [notebooks/run.ipynb:112](), [notebooks/run.ipynb:130](), [notebooks/run.ipynb:154-181](), [notebooks/run.ipynb:198-230]()

## Configuration System Overview

BenchMARL uses a hierarchical configuration system built on Hydra that separates concerns into distinct configuration categories:

| Configuration Type | Purpose | Example Files |
|-------------------|---------|---------------|
| `experiment` | Training parameters, logging, device settings | `base_experiment.yaml` |
| `algorithm` | Algorithm-specific hyperparameters | `mappo.yaml`, `qmix.yaml` |
| `task` | Environment and task configuration | `vmas/balance.yaml` |
| `model` | Neural network architecture | `layers/mlp.yaml` |

The system supports both YAML-based configuration loading and programmatic configuration through dedicated config classes like `ExperimentConfig`, `MappoConfig`, and `MlpConfig`.

Sources: [notebooks/run.ipynb:160-167](), [benchmarl/conf/]()

## Next Steps

Once you have BenchMARL installed, you can:

1. **Follow the detailed tutorial**: See [Quick Start Tutorial](#2.2) for step-by-step examples
2. **Understand the system**: Read [Core Concepts](#3) to learn about experiments, algorithms, and environments
3. **Explore algorithms**: Browse [Algorithms](#4) to understand available MARL methods
4. **Try different environments**: Check [Environments](#5) for supported multi-agent tasks
5. **Customize models**: Learn about neural network options in [Models](#6)

The most common starting workflow is to begin with the command line interface using predefined configurations, then gradually move to the Python API for more customization as your needs evolve.

Sources: [notebooks/run.ipynb:94-232](), [docs/source/usage/installation.rst]()

---

