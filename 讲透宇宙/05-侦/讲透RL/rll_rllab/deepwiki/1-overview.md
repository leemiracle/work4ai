<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



rllab is a framework for developing and evaluating reinforcement learning algorithms. It provides a comprehensive set of tools for implementing, testing, and comparing various reinforcement learning methods for continuous control tasks. This page introduces the purpose, architecture, and key components of the rllab codebase.

For installation instructions, see [Installation and Setup](#2).

## Purpose and Scope

rllab was developed to provide a standardized platform for reinforcement learning research, with particular emphasis on continuous control tasks. The framework offers:

- A flexible architecture for implementing and testing RL algorithms
- A collection of pre-implemented benchmark algorithms
- Integration with simulation environments
- Tools for running experiments locally or on cloud platforms
- Utilities for logging, serialization, and visualization

While rllab is no longer under active development, its architecture has been adopted by the maintained [garage](https://github.com/rlworkgroup/garage) project.

Sources: [README.md:12-32]()

## High-Level Architecture

rllab follows a modular design philosophy with several core subsystems that interact to implement the reinforcement learning workflow.

**Core System Architecture**

```mermaid
graph TD
    subgraph "Core Framework"
        ENV["Environment System"]
        POL["Policy System"]
        ALG["Algorithm System"]
        SMP["Sampling System"]
        EXP["Experiment System"]
        SER["Serialization System"]
    end
    
    ALG --> ENV
    ALG --> POL
    ALG --> SMP
    
    SMP --> ENV
    SMP --> POL
    
    EXP --> ALG
    EXP --> SER
    
    POL -.-> SER
    ALG -.-> SER
    ENV -.-> SER
```

Each component has a well-defined role and interface:

- **Environment System**: Provides standardized interfaces to simulation environments
- **Policy System**: Implements agent policies (neural networks and other parametric functions)
- **Algorithm System**: Contains reinforcement learning algorithm implementations
- **Sampling System**: Manages collecting experiences from environment interactions
- **Experiment System**: Coordinates experiment execution and results collection
- **Serialization System**: Handles saving and loading of trained models and experiment states

The modular architecture allows researchers to mix and match components, for example, testing a new algorithm with existing policies or environments.

Sources: [README.md:14-32]()

## Supported Algorithms

rllab implements a diverse set of reinforcement learning algorithms:

| Algorithm | Type | File Path |
|-----------|------|-----------|
| REINFORCE (VPG) | Policy Gradient | rllab/algos/vpg.py |
| Truncated Natural Policy Gradient (TNPG) | Policy Gradient | rllab/algos/tnpg.py |
| Trust Region Policy Optimization (TRPO) | Policy Gradient | rllab/algos/trpo.py |
| Reward-Weighted Regression (RWR) | Policy Search | rllab/algos/erwr.py |
| Relative Entropy Policy Search (REPS) | Policy Search | rllab/algos/reps.py |
| Cross Entropy Method (CEM) | Evolutionary | rllab/algos/cem.py |
| Covariance Matrix Adaptation ES (CMA-ES) | Evolutionary | rllab/algos/cma_es.py |
| Deep Deterministic Policy Gradient (DDPG) | Actor-Critic | rllab/algos/ddpg.py |

Many of these algorithms inherit from a common base class structure, allowing for code reuse and simplified implementation of new methods.

**Algorithm Hierarchy**

```mermaid
graph TD
    subgraph "Algorithm System"
        RLAlg["RLAlgorithm"]
        BatchPolopt["BatchPolopt\n(Batch Policy Optimization)"]
        
        TRPO["TRPO\n(Trust Region Policy Optimization)"]
        TNPG["TNPG\n(Truncated Natural Policy Gradient)"]
        VPG["VPG\n(Vanilla Policy Gradient)"]
        CEM["CEM\n(Cross-Entropy Method)"]
        CMAES["CMA-ES\n(Covariance Matrix Adaptation)"]
        DDPG["DDPG\n(Deep Deterministic Policy Gradient)"]
        
        RLAlg --> BatchPolopt
        BatchPolopt --> TRPO
        BatchPolopt --> TNPG
        BatchPolopt --> VPG
        RLAlg --> CEM
        RLAlg --> CMAES
        RLAlg --> DDPG
    end
```

Sources: [README.md:14-24]()

## Environment System

The environment system provides a standardized interface for reinforcement learning tasks. It supports both built-in environments and integrations with external simulation platforms.

**Environment System Architecture**

```mermaid
graph LR
    subgraph "Environment System"
        BaseEnv["Env\n(Base Environment)"]
        ProxyEnv["ProxyEnv\n(Environment Wrapper)"]
        GymEnv["GymEnv\n(OpenAI Gym Integration)"]
        MujocoEnv["MujocoEnv\n(MuJoCo Physics)"]
        NormEnv["NormalizedEnv\n(Observation/Reward Normalization)"]
        
        BaseEnv --> ProxyEnv
        ProxyEnv --> NormEnv
        BaseEnv --> GymEnv
        BaseEnv --> MujocoEnv
    end
```

Key features of the environment system:
- Common interface for all environments (observation/action spaces, step, reset)
- Environment wrappers to modify behavior (e.g., normalizing observations)
- Integration with OpenAI Gym environments
- Support for MuJoCo physics-based continuous control environments

Sources: [README.md:26]()

## Policy System

The policy system implements parametric policies that map observations to actions. These are typically neural networks with various architectures.

**Policy System Architecture**

```mermaid
graph TD
    subgraph "Policy System"
        BasePolicy["Policy\n(Base Policy)"]
        StochPolicy["StochasticPolicy"]
        DetPolicy["DeterministicPolicy"]
        
        MLPTypes["MLP Policy Types"]
        RNNTypes["Recurrent Policy Types"]
        
        GaussianMLP["GaussianMLPPolicy"]
        CategoricalMLP["CategoricalMLPPolicy"]
        GaussianLSTM["GaussianLSTMPolicy"]
        GaussianGRU["GaussianGRUPolicy"]
        DetMLP["DeterministicMLPPolicy"]
        
        BasePolicy --> StochPolicy
        BasePolicy --> DetPolicy
        
        StochPolicy --> MLPTypes
        StochPolicy --> RNNTypes
        DetPolicy --> MLPTypes
        
        MLPTypes --> GaussianMLP
        MLPTypes --> CategoricalMLP
        MLPTypes --> DetMLP
        RNNTypes --> GaussianLSTM
        RNNTypes --> GaussianGRU
    end
```

The policy system includes:
- Base classes for all policies
- Stochastic policies (outputting distributions over actions)
- Deterministic policies (outputting specific actions)
- Various neural network architectures (MLPs, LSTMs, GRUs)
- Support for continuous and discrete action spaces

Sources: [README.md:31-32]()

## Experiment System

The experiment system handles the logistics of running reinforcement learning experiments, including configuration, execution, and results collection.

**Experiment System Architecture**

```mermaid
graph TD
    subgraph "Experiment System"
        runExpLite["run_experiment_lite\n(Experiment Runner)"]
        VariantGen["VariantGenerator\n(Parameter Sweeps)"]
        Snapshot["Snapshot Management"]
        
        LocalExec["Local Execution"]
        DockerExec["Docker Execution"]
        EC2Exec["EC2 Execution"]
        
        runExpLite --> LocalExec
        runExpLite --> DockerExec
        runExpLite --> EC2Exec
        
        VariantGen --> runExpLite
        runExpLite --> Snapshot
    end
```

Key features:
- Support for local and distributed execution
- Parameter sweep generation for hyperparameter tuning
- Experiment snapshotting and resuming
- Integration with cloud platforms (EC2)
- Logging and results visualization

Sources: [README.md:30]()

## Framework Features

Beyond the core components, rllab provides several additional features:

1. **OpenAI Gym Integration**: Full compatibility with Gym environments
2. **EC2 Cluster Support**: Tools for running experiments on AWS EC2
3. **Visualization Tools**: Utilities for visualizing experiment results
4. **Theano Foundation**: Main modules use Theano as the underlying framework
5. **TensorFlow Support**: Alternative implementations in the sandbox directory

Sources: [README.md:26-32]()

## Technical Requirements

- Python 3.5+ (older Python 2 version available on a separate branch)
- Theano for main implementation
- TensorFlow support in sandbox/rocky/tf directory
- MuJoCo for physics-based environments

Sources: [README.md:28-32]()

## Current Status

It's important to note that rllab is no longer under active development. An alliance of researchers has adopted the codebase and continues to maintain it under the name [garage](https://github.com/rlworkgroup/garage). For new projects, it's recommended to use the garage codebase, which shares most of its code with rllab but includes additional features and improvements.

Sources: [README.md:1-5]()

---

