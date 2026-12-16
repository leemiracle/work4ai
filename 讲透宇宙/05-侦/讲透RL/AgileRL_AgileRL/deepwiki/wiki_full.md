# Page: AgileRL Overview

# AgileRL Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/reusable-linux.yml](.github/workflows/reusable-linux.yml)
- [.github/workflows/reusable-type-checks.yml](.github/workflows/reusable-type-checks.yml)
- [README.md](README.md)
- [agilerl/__init__.py](agilerl/__init__.py)
- [docs/api/algorithms/neural_ts.rst](docs/api/algorithms/neural_ts.rst)
- [docs/api/algorithms/neural_ucb.rst](docs/api/algorithms/neural_ucb.rst)
- [docs/bandits/index.rst](docs/bandits/index.rst)
- [docs/get_started/index.rst](docs/get_started/index.rst)
- [docs/index.rst](docs/index.rst)
- [tests/test_check_extras.py](tests/test_check_extras.py)
- [tests/test_init.py](tests/test_init.py)

</details>



## Purpose and Scope

This document introduces AgileRL, its core concepts of evolutionary hyperparameter optimization for RL, and provides getting started examples. AgileRL is a Deep Reinforcement Learning library that introduces RLOps (MLOps for reinforcement learning) principles to streamline RL development and significantly reduce training time through automated hyperparameter optimization.

This page covers the high-level architecture, core components, and explains how AgileRL's systems work together. For specific implementation details about algorithms, see [Reinforcement Learning Algorithms](#2), for details about the evolutionary optimization process, see [Evolutionary Hyperparameter Optimization](#5), and for foundational base classes, see [Core Architecture](#1.2).

Sources: [README.md:20-24](), [docs/index.rst:28-32]()

## What is AgileRL?

AgileRL is a reinforcement learning library designed to streamline the development and optimization of RL agents. Its distinguishing feature is the built-in evolutionary hyperparameter optimization (HPO) methodology, which has been demonstrated to reduce overall training times by automatically converging on optimal hyperparameters without requiring numerous separate training runs.

The library supports a wide range of reinforcement learning paradigms:
- Off-policy algorithms (DQN, Rainbow DQN, DDPG, TD3)
- On-policy algorithms (PPO)
- Multi-agent algorithms (MADDPG, MATD3, IPPO)
- Offline algorithms (CQL, ILQL)
- Contextual multi-armed bandits (NeuralUCB, NeuralTS)
- Large language model fine-tuning (GRPO, GSPO, CISPO, PPO, REINFORCE, DPO, SFT)

Sources: [README.md:20-24](), [README.md:34-34]()

## Core Architecture

### AgileRL System Architecture

```mermaid
graph TB
    subgraph "User Interface & Configuration"
        USER[User Scripts & Tutorials]
        CONFIG[YAML Configs]
        DOCS[Documentation & Examples]
    end
    
    subgraph "Core Training System"
        TRAINER_LOCAL[LocalTrainer]
        TRAINER_ARENA[ArenaTrainer]
    end
    
    subgraph "Algorithm Implementations"
        SINGLE[Single-Agent Algorithms]
        MULTI[Multi-Agent Algorithms]
        BANDIT[Bandit Algorithms]
        LLM[LLM Algorithms]
        
        SINGLE --> DQN["DQN, Rainbow DQN, PPO, DDPG, TD3, CQL"]
        MULTI --> MADDPG["MADDPG, MATD3, IPPO"]
        BANDIT --> UCB["NeuralUCB, NeuralTS"]
        LLM --> GRPO["GRPO, GSPO, CISPO, PPO, REINFORCE, DPO, SFT"]
    end
    
    subgraph "Evolutionary HPO System"
        POP[create_population]
        TOURNAMENT[TournamentSelection]
        MUTATIONS[Mutations]
        FITNESS[Fitness Evaluation]
    end
    
    subgraph "Network Architecture System"
        EVOLVABLE[EvolvableModule Base]
        NETWORKS[EvolvableNetwork Types]
        MAKE_EVO[MakeEvolvable Wrapper]
        
        NETWORKS --> MLP[EvolvableMLP]
        NETWORKS --> CNN[EvolvableCNN]
        NETWORKS --> MULTI_INPUT[EvolvableMultiInput]
    end
    
    subgraph "Data Management"
        REPLAY[ReplayBuffer Systems]
        ENV_UTILS[Environment Utilities]
        
        REPLAY --> STANDARD[ReplayBuffer]
        REPLAY --> PRIORITIZED[PrioritizedReplayBuffer]
        REPLAY --> MULTI_AGENT[MultiAgentReplayBuffer]
    end
    
    subgraph "Infrastructure"
        BASE[Base Classes]
        DISTRIBUTED[Distributed Training]
        LOGGING[Logging & Monitoring]
        
        BASE --> EVOLVABLE_ALG[EvolvableAlgorithm]
        BASE --> RL_ALG[RLAlgorithm]
        BASE --> MA_ALG[MultiAgentRLAlgorithm]
    end
    
    USER --> CONFIG
    CONFIG --> TRAINER_LOCAL
    CONFIG --> TRAINER_ARENA
    
    TRAINER_LOCAL --> SINGLE
    TRAINER_LOCAL --> MULTI
    TRAINER_LOCAL --> BANDIT
    TRAINER_LOCAL --> LLM
    
    TRAINER_ARENA --> SINGLE
    TRAINER_ARENA --> MULTI
    TRAINER_ARENA --> BANDIT
    TRAINER_ARENA --> LLM
    
    POP --> SINGLE
    POP --> MULTI
    POP --> BANDIT
    POP --> LLM
    
    SINGLE --> EVOLVABLE_ALG
    MULTI --> MA_ALG
    BANDIT --> RL_ALG
    LLM --> EVOLVABLE_ALG
    
    EVOLVABLE_ALG --> EVOLVABLE
    RL_ALG --> EVOLVABLE_ALG
    MA_ALG --> EVOLVABLE_ALG
    
    EVOLVABLE --> NETWORKS
    MAKE_EVO --> EVOLVABLE
    
    TRAINER_LOCAL --> REPLAY
    TRAINER_ARENA --> REPLAY
    
    TOURNAMENT --> FITNESS
    FITNESS --> MUTATIONS
    MUTATIONS --> POP
    
    DISTRIBUTED --> TRAINER_ARENA
```

The diagram illustrates AgileRL's complete system architecture, showing how users interact with training functions that orchestrate algorithm implementations, evolutionary optimization, and supporting infrastructure. The system is built around the `create_population` function that creates evolvable agents, which are then trained using specialized trainer classes like `LocalTrainer` and `ArenaTrainer`.

Sources: [agilerl/__init__.py:19-21](), [docs/bandits/index.rst:35-36]()

### Base Classes

AgileRL's architecture is built around a few key base classes:

1.  **EvolvableAlgorithm**: The root class that defines the interface for evolvable components, checkpoint management, and evolutionary operations.
2.  **RLAlgorithm**: Extends `EvolvableAlgorithm` for single-agent reinforcement learning, handling observation/action space processing.
3.  **MultiAgentRLAlgorithm**: Extends `EvolvableAlgorithm` for multi-agent environments, managing multiple agents and their interactions.

These base classes define methods for:
- Creating agent populations
- Retrieving and processing actions
- Learning from experiences
- Saving and loading checkpoints
- Creating clones for evolution

Sources: [agilerl/algorithms/core/base.py:182-1163]()

### Network Architecture and Algorithm Integration

```mermaid
graph TB
    subgraph "Base Class Hierarchy"
        EVOLVABLE_MODULE[EvolvableModule]
        EVOLVABLE_ALG[EvolvableAlgorithm]
        RL_ALG[RLAlgorithm]
        MA_ALG[MultiAgentRLAlgorithm]
    end
    
    subgraph "Network Architectures"
        EVOLVABLE_NET[EvolvableNetwork]
        Q_NET[Q-Networks]
        ACTOR_NET[Actor Networks]
        VALUE_NET[Value Networks]
        
        Q_NET --> QNETWORK[QNetwork]
        Q_NET --> RAINBOW[RainbowQNetwork]
        Q_NET --> CONT_Q[ContinuousQNetwork]
        
        ACTOR_NET --> DET_ACTOR[DeterministicActor]
        ACTOR_NET --> STOCH_ACTOR[StochasticActor]
        
        VALUE_NET --> VALUE_FUNC[ValueNetwork]
    end
    
    subgraph "Evolvable Modules"
        EVO_MLP[EvolvableMLP]
        EVO_CNN[EvolvableCNN]
        EVO_MULTI[EvolvableMultiInput]
        MAKE_EVO[MakeEvolvable]
    end
    
    subgraph "Single-Agent Algorithms"
        DQN_ALG[DQN Family]
        DDPG_ALG[DDPG/TD3]
        PPO_ALG[PPO]
        CQL_ALG[CQL/ILQL]
    end
    
    subgraph "Multi-Agent Algorithms"
        MA_DDPG[MADDPG]
        MA_TD3[MATD3]
        IPPO_ALG[IPPO]
    end
    
    subgraph "Specialized Algorithms"
        BANDIT_ALG[Bandit Algorithms]
        LLM_SPECIAL[LLM Algorithms]
        
        BANDIT_ALG --> NEURAL_UCB[NeuralUCB]
        BANDIT_ALG --> NEURAL_TS[NeuralTS]
        
        LLM_SPECIAL --> GRPO_ALG[GRPO, GSPO, CISPO, PPO, REINFORCE, DPO, SFT]
    end
    
    EVOLVABLE_MODULE --> EVOLVABLE_ALG
    EVOLVABLE_MODULE --> EVOLVABLE_NET
    EVOLVABLE_MODULE --> EVO_MLP
    EVOLVABLE_MODULE --> EVO_CNN
    EVOLVABLE_MODULE --> EVO_MULTI
    EVOLVABLE_MODULE --> MAKE_EVO
    
    EVOLVABLE_ALG --> RL_ALG
    EVOLVABLE_ALG --> MA_ALG
    
    RL_ALG --> DQN_ALG
    RL_ALG --> DDPG_ALG
    RL_ALG --> PPO_ALG
    RL_ALG --> CQL_ALG
    RL_ALG --> BANDIT_ALG
    
    MA_ALG --> MA_DDPG
    MA_ALG --> MA_TD3
    MA_ALG --> IPPO_ALG
    
    EVOLVABLE_NET --> Q_NET
    EVOLVABLE_NET --> ACTOR_NET
    EVOLVABLE_NET --> VALUE_NET
```

This diagram shows the complete hierarchy from base classes to specific algorithm implementations. All components inherit from `EvolvableModule`, which provides mutation capabilities. The `EvolvableAlgorithm` base class is extended by `RLAlgorithm` for single-agent and `MultiAgentRLAlgorithm` for multi-agent scenarios. Each algorithm uses appropriate network architectures that can evolve during training.

Sources: [docs/api/networks/index.rst:4-11](), [docs/api/algorithms/index.rst:17-155]()

## Evolutionary Hyperparameter Optimization

AgileRL's key innovation is its evolutionary approach to hyperparameter optimization, which enables 10x faster optimization compared to traditional methods. For details, see [Evolutionary Hyperparameter Optimization](#5).

### Evolutionary Hyperparameter Optimization (EvoHPO) Flow

```mermaid
graph TD
    START[Initialize Population] --> TRAIN[Training Loop]
    
    subgraph "Population Management"
        CREATE[create_population]
        POP[Population of Agents]
        ELITE[Elite Agent]
    end
    
    subgraph "Training Phase"
        TRAIN --> ENV_INTERACT[Environment Interaction]
        ENV_INTERACT --> EXPERIENCE[Collect Experiences]
        EXPERIENCE --> LEARN[Agent Learning]
        LEARN --> FITNESS_EVAL[Fitness Evaluation]
    end
    
    subgraph "Evolution Phase"
        FITNESS_EVAL --> TOURNAMENT[TournamentSelection]
        TOURNAMENT --> SELECT[Select Parents]
        SELECT --> MUTATE[Apply Mutations]
        
        MUTATE --> ARCH_MUT[Architecture Mutation]
        MUTATE --> PARAM_MUT[Parameter Mutation]
        MUTATE --> HP_MUT[Hyperparameter Mutation]
        MUTATE --> ACT_MUT[Activation Mutation]
        MUTATE --> NO_MUT[No Mutation]
    end
    
    subgraph "Mutation Types"
        ARCH_MUT --> ADD_LAYER[Add/Remove Layers]
        ARCH_MUT --> ADD_NODE[Add/Remove Nodes]
        PARAM_MUT --> WEIGHT_NOISE[Weight Perturbation]
        HP_MUT --> LR_CHANGE[Learning Rate]
        HP_MUT --> BATCH_CHANGE[Batch Size]
        ACT_MUT --> ACTIVATION_CHANGE[Change Activation Functions]
    end
    
    START --> CREATE
    CREATE --> POP
    
    ARCH_MUT --> NEW_POP[New Population]
    PARAM_MUT --> NEW_POP
    HP_MUT --> NEW_POP
    ACT_MUT --> NEW_POP
    NO_MUT --> NEW_POP
    
    NEW_POP --> POP
    POP --> TRAIN
    
    TOURNAMENT --> ELITE
    ELITE --> SAVE[Save Elite Agent]
    
    FITNESS_EVAL --> TARGET_CHECK{Target Reached?}
    TARGET_CHECK -->|No| TOURNAMENT
    TARGET_CHECK -->|Yes| END[Training Complete]
```

The evolutionary process begins with `create_population` generating a diverse set of agents. During training, agents interact with environments and learn from experiences. The `TournamentSelection` class identifies high-performing agents, and the `Mutations` class applies various mutation operators to create new variants. This process continues until convergence, automatically discovering optimal hyperparameters without requiring separate optimization runs.

Sources: [README.md:189-202](), [README.md:133-143]()

### Mutation Parameters

AgileRL supports several types of mutations:

| Mutation Type | Description |
|---------------|-------------|
| No Mutation | Agent is preserved without changes |
| Architecture Mutation | Network architecture is modified |
| New Layer Mutation | New layers are added to the network |
| Parameters Mutation | Network weights are perturbed |
| Activation Mutation | Activation functions are changed |
| RL Hyperparameter Mutation | Learning hyperparameters are modified |

These mutations are controlled by relative probabilities defined in the configuration, allowing fine-grained control over the evolutionary process.

Sources: [README.md:133-143]()

## Algorithm Ecosystem

AgileRL implements a diverse range of reinforcement learning algorithms across different paradigms. For details, see [Reinforcement Learning Algorithms](#2).

### Algorithm Categories and Action Space Compatibility

```mermaid
graph TD
    subgraph "RL Algorithms"
        RL["RL Algorithms"]
        
        RL --> OnPolicy["On-Policy"]
        RL --> OffPolicy["Off-Policy"]
        RL --> Offline["Offline RL"]
        RL --> MultiAgent["Multi-Agent"]
        RL --> Bandits["Contextual Bandits"]
        RL --> LLM["LLM Fine-tuning"]
        
        OnPolicy --> PPO["PPO"]
        
        OffPolicy --> DQN["DQN"]
        OffPolicy --> RainbowDQN["Rainbow DQN"]
        OffPolicy --> DDPG["DDPG"]
        OffPolicy --> TD3["TD3"]
        
        Offline --> CQL["CQL"]
        Offline --> ILQL["ILQL"]
        
        MultiAgent --> MADDPG["MADDPG"]
        MultiAgent --> MATD3["MATD3"]
        MultiAgent --> IPPO["IPPO"]
        
        Bandits --> NeuralUCB["NeuralUCB"]
        Bandits --> NeuralTS["NeuralTS"]
        
        LLM --> GRPO["GRPO, GSPO, CISPO, PPO, REINFORCE, DPO, SFT"]
    end
```

The following tables summarize algorithm compatibility with different action spaces:

#### Single-Agent Algorithms

| Algorithm | Discrete | Continuous | MultiDiscrete | MultiBinary |
|-----------|:--------:|:----------:|:-------------:|:-----------:|
| DQN       | ✓        |            |               |             |
| Rainbow DQN| ✓       |            |               |             |
| DDPG      |          | ✓          |               |             |
| TD3       |          | ✓          |               |             |
| PPO       | ✓        | ✓          | ✓             | ✓           |
| CQL       | ✓        | ✓          |               |             |
| ILQL      | ✓        |            |               |             |

#### Multi-Agent Algorithms

| Algorithm | Discrete | Continuous | MultiDiscrete | MultiBinary |
|-----------|:--------:|:----------:|:-------------:|:-----------:|
| MADDPG    |          | ✓          |               |             |
| MATD3     |          | ✓          |               |             |
| IPPO      | ✓        | ✓          | ✓             | ✓           |

Sources: [docs/api/algorithms/index.rst:36-85](), [docs/api/algorithms/index.rst:100-129](), [README.md:83-103]()

## Training System

AgileRL provides specialized training functions for different reinforcement learning paradigms, each integrating the evolutionary optimization process. For details, see [Training Framework](#4).

### Training System Functions

```mermaid
flowchart TB
    subgraph "Training Functions"
        LOCAL_TRAINER[LocalTrainer]
        ARENA_TRAINER[ArenaTrainer]
    end
    
    subgraph "Shared Components"
        CREATE_POP[create_population]
        TOURNAMENT_SEL[TournamentSelection]
        MUTATIONS[Mutations]
        MAKE_VECT_ENVS[make_vect_envs]
    end
    
    subgraph "Memory Systems"
        REPLAY_BUFFER[ReplayBuffer]
        PRIORITIZED_BUFFER[PrioritizedReplayBuffer]
        MULTI_AGENT_BUFFER[MultiAgentReplayBuffer]
    end
    
    subgraph "Algorithm Categories"
        OFF_POLICY_ALGOS["DQN, Rainbow DQN, DDPG, TD3"]
        ON_POLICY_ALGOS["PPO"]
        OFFLINE_ALGOS["CQL, ILQL"]
        MULTI_AGENT_ALGOS["MADDPG, MATD3, IPPO"]
        LLM_ALGOS["GRPO, GSPO, CISPO, PPO, REINFORCE, DPO, SFT"]
    end
    
    CREATE_POP --> LOCAL_TRAINER
    CREATE_POP --> ARENA_TRAINER
    
    TOURNAMENT_SEL --> LOCAL_TRAINER
    TOURNAMENT_SEL --> ARENA_TRAINER
    
    MUTATIONS --> LOCAL_TRAINER
    MUTATIONS --> ARENA_TRAINER
    
    MAKE_VECT_ENVS --> LOCAL_TRAINER
    MAKE_VECT_ENVS --> ARENA_TRAINER
    
    REPLAY_BUFFER --> LOCAL_TRAINER
    REPLAY_BUFFER --> ARENA_TRAINER
    
    MULTI_AGENT_BUFFER --> LOCAL_TRAINER
    MULTI_AGENT_BUFFER --> ARENA_TRAINER
    
    LOCAL_TRAINER --> OFF_POLICY_ALGOS
    LOCAL_TRAINER --> ON_POLICY_ALGOS
    LOCAL_TRAINER --> OFFLINE_ALGOS
    LOCAL_TRAINER --> MULTI_AGENT_ALGOS
    LOCAL_TRAINER --> LLM_ALGOS
    
    ARENA_TRAINER --> OFF_POLICY_ALGOS
    ARENA_TRAINER --> ON_POLICY_ALGOS
    ARENA_TRAINER --> OFFLINE_ALGOS
    ARENA_TRAINER --> MULTI_AGENT_ALGOS
    ARENA_TRAINER --> LLM_ALGOS
```

AgileRL provides specialized training functions for each RL paradigm, encapsulated within `LocalTrainer` for local execution and `ArenaTrainer` for managed cluster training. Both trainers share common evolutionary components: `create_population` for agent initialization, `TournamentSelection` for parent selection, and `Mutations` for generating variants. The `make_vect_envs` utility creates vectorized environments for efficient data collection.

Sources: [agilerl/__init__.py:19-21](), [docs/bandits/index.rst:35-36]()

## Getting Started

AgileRL offers flexible installation options and quickstart methods for both classic RL and LLM post-training. For details, see [Getting Started](#1.1).

### Installation

AgileRL can be installed via `pip` with various extras to include specific dependencies:

```bash
pip install "agilerl[llm]"        # LLM post-training
pip install agilerl               # classic RL + the Arena CLI
```

| Installation | Description |
|--------------|-------------|
| `agilerl[llm]` | Hugging Face transformers, PEFT, datasets, Liger, bitsandbytes, and vLLM (Linux). |
| `agilerl[cpu-llm]` | Same Hugging Face stack as `[llm]`, without vLLM. Use this when you do not need the vLLM engine (for example with `[cpu]`). |
| `agilerl[box2d]` | Box2D physics engine for Gymnasium environments. |
| `agilerl[cpu]` | CPU-only PyTorch wheels (no NVIDIA stack). |
| `agilerl[all]` | Box2D and LLM extras. |
| `agilerl-arena` | [Arena](https://arena.agilerl.com) SDK and CLI only, no torch. Included with `agilerl`. |

For development, you can install from the `main` branch or in editable mode:
```bash
pip install git+https://github.com/AgileRL/AgileRL.git@main
git clone https://github.com/AgileRL/AgileRL.git && cd AgileRL
pip install -e .
```

Sources: [README.md:58-74](), [docs/get_started/index.rst:8-58]()

### Quickstart with `LocalTrainer`

The simplest way to train an agent is using a YAML manifest and the `LocalTrainer` class. This handles population creation, dataset loading, evolutionary HPO, and the training loop automatically.

An example manifest for training `NeuralUCB` on the Iris dataset:

```yaml
algorithm:
  name: NeuralUCB
  batch_size: 64
  lr: 0.001
  learn_step: 2
  gamma: 1.0
  lamb: 1.0
  reg: 0.000625

environment:
  name: IRIS
  features: data/iris_features.csv
  targets: data/iris_targets.csv

training:
  max_steps: 10_000
  target_score: 96.0
  pop_size: 4
  evo_steps: 500

network:
  latent_dim: 128
  encoder_config:
    hidden_size: [128]
  head_config:
    hidden_size: [128]

replay_buffer:
  max_size: 10_000

mutation:
  probabilities:
    no_mut: 0.4
    arch_mut: 0.2
    new_layer: 0.2
    params_mut: 0.2
    act_mut: 0.2
    rl_hp_mut: 0.2
  rl_hp_selection:
    lr:
      min: 0.0000625
      max: 0.01
    batch_size:
      min: 8
      max: 512
  mutation_sd: 0.1
  rand_seed: 42

selection_strategy:
  tournament_size: 2
  elitism: true
```

To run this manifest:

```python
from agilerl import LocalTrainer

trainer = LocalTrainer.from_manifest("neural_ucb.yaml")
population, fitnesses = trainer.train()
```

Or via the CLI:

```bash
python -m agilerl.train neural_ucb.yaml
```

Sources: [docs/bandits/index.rst:32-113]()

### Training at Scale with Arena

AgileRL integrates with Arena, a managed GPU cluster platform, for scalable training and deployment. The `arena` CLI is included with `agilerl`.

```bash
arena login
arena models list                                   # supported base models
arena experiments submit my_manifest.yaml --project my-project
arena agent deploy my-experiment                    # deploy the best checkpoint
arena agent run my-deployment
arena agent generate --prompt "What is 17 * 23?"
```

Sources: [README.md:75-85]()

## Summary

AgileRL is a comprehensive reinforcement learning library that introduces evolutionary hyperparameter optimization to significantly reduce training time. Its modular architecture supports a wide range of RL paradigms and algorithms, with specialized components for different tasks.

The key innovation is the evolutionary approach that allows hyperparameters to be optimized during training, eliminating the need for separate optimization runs. This is achieved through a population of agents that share experiences while evolving their hyperparameters through tournament selection and mutation.

By leveraging this approach, AgileRL provides a more efficient and streamlined way to develop reinforcement learning solutions, addressing one of the major pain points in RL research and application - the time-consuming process of hyperparameter tuning.

Sources: [README.md:20-29](), [README.md:54-62]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/reusable-linux.yml](.github/workflows/reusable-linux.yml)
- [.github/workflows/reusable-type-checks.yml](.github/workflows/reusable-type-checks.yml)
- [README.md](README.md)
- [agilerl-arena/agilerl/arena/output.py](agilerl-arena/agilerl/arena/output.py)
- [agilerl-arena/pyproject.toml](agilerl-arena/pyproject.toml)
- [agilerl-arena/tests/test_output.py](agilerl-arena/tests/test_output.py)
- [demos/llm/debugging/debugging_llm.py](demos/llm/debugging/debugging_llm.py)
- [demos/llm/debugging/debugging_llm_stage_1.py](demos/llm/debugging/debugging_llm_stage_1.py)
- [demos/llm/debugging/debugging_llm_stage_2.py](demos/llm/debugging/debugging_llm_stage_2.py)
- [demos/llm/debugging/debugging_llm_stage_3.py](demos/llm/debugging/debugging_llm_stage_3.py)
- [demos/llm/debugging/debugging_llm_training_matrix.py](demos/llm/debugging/debugging_llm_training_matrix.py)
- [docs/get_started/index.rst](docs/get_started/index.rst)
- [docs/tutorials/pettingzoo/index.rst](docs/tutorials/pettingzoo/index.rst)
- [docs/tutorials/pettingzoo/maddpg.rst](docs/tutorials/pettingzoo/maddpg.rst)
- [docs/tutorials/pettingzoo/matd3.rst](docs/tutorials/pettingzoo/matd3.rst)
- [pyproject.toml](pyproject.toml)
- [tests/test_check_extras.py](tests/test_check_extras.py)
- [uv.lock](uv.lock)

</details>



This page provides instructions for installing AgileRL, including optional dependencies for specific use cases. It also covers how to quickly start training with `LocalTrainer` and how to configure training runs using YAML manifests. Finally, it points to the directories containing demos and tutorials to help users get familiar with the codebase.

## Installation

AgileRL can be installed via `pip`. The core library provides functionalities for classic Reinforcement Learning and includes the `agilerl-arena` CLI for interacting with the Arena platform [pyproject.toml:11-12, agilerl-arena/pyproject.toml:24-25]().

```bash
pip install agilerl
```

For development purposes, you can clone the repository and install it in editable mode:

```bash
git clone https://github.com/AgileRL/AgileRL.git && cd AgileRL
pip install -e .
```

### Optional Dependencies

AgileRL offers several optional dependency groups to cater to different needs [pyproject.toml:47-73](). These can be installed by specifying them in square brackets after `agilerl`. When installing in development mode (`-e .`), remember to quote the extras, e.g., `pip install -e ".[all]"`.

| Installation | Description |
|---|---|
| `agilerl[llm]` | Includes Hugging Face transformers, PEFT, datasets, Liger, bitsandbytes, and vLLM (Linux only) for LLM post-training [pyproject.toml:68-70](). |
| `agilerl[cpu-llm]` | Provides the same Hugging Face stack as `[llm]` but without vLLM. Useful when vLLM is not required, for example, with the `[cpu]` extra [pyproject.toml:57-64](). |
| `agilerl[box2d]` | Adds the Box2D physics engine, necessary for certain Gymnasium environments [pyproject.toml:48-51](). |
| `agilerl[cpu]` | Installs CPU-only PyTorch wheels, excluding NVIDIA-specific dependencies [pyproject.toml:53-55](). |
| `agilerl[all]` | A comprehensive installation that includes both `box2d` and `llm` extras [pyproject.toml:71-73](). |
| `agilerl-arena` | The Arena SDK and CLI can be installed separately if only cloud training and deployment functionalities are needed without the full AgileRL framework [README.md:70](). Note that `pip install agilerl` already includes `agilerl-arena` [README.md:70](). |

Sources: [pyproject.toml:1-73](), [README.md:59-70](), [docs/get_started/index.rst:10-51]()

## Quickstart with LocalTrainer

The `LocalTrainer` is the primary entry point for local training runs. It orchestrates the training process based on a provided configuration.

### Training with a YAML Manifest

AgileRL supports defining training configurations using YAML manifests. These manifests specify the algorithm, environment, network architecture, and other hyperparameters. This approach allows for reproducible and easily shareable training setups.

For example, to train an LLM, you might use a manifest like `llm_training_manifest.yaml`. The `LocalTrainer` can then be invoked with this manifest.

```python
# Example of how LocalTrainer might be used with a YAML manifest
from agilerl.training.local_trainer import LocalTrainer

# Assuming 'llm_training_manifest.yaml' exists in your project
trainer = LocalTrainer(config_path="llm_training_manifest.yaml")
trainer.train()
```

The `LocalTrainer` class is responsible for parsing the configuration, initializing the necessary components (like the environment, agent, and replay buffer), and executing the training loop [demos/llm/debugging/debugging_llm.py:10-11]().

### LocalTrainer Workflow

The `LocalTrainer`'s workflow involves several key steps:
1. **Configuration Loading**: It loads the training configuration, typically from a YAML file, which defines the entire setup.
2. **Environment Setup**: Initializes the environment where the agent will learn.
3. **Agent Initialization**: Creates the reinforcement learning agent based on the specified algorithm and network architecture.
4. **Training Loop**: Executes the main training loop, handling interactions with the environment, experience collection, model updates, and logging.

The `LocalTrainer` is designed to be flexible, supporting various RL paradigms including single-agent, multi-agent, and LLM fine-tuning.

```mermaid
graph TD
    A[Start Training] --> B{LocalTrainer};
    B --> C[Load Configuration (YAML)];
    C --> D[Initialize Environment];
    D --> E[Initialize Agent];
    E --> F{Training Loop};
    F --> G[Collect Experience];
    F --> H[Update Agent];
    F --> I[Log Metrics];
    G --> F;
    H --> F;
    I --> F;
    F --> J{Training Complete?};
    J -- Yes --> K[End Training];
    J -- No --> F;
```
**Diagram: LocalTrainer Workflow**

Sources: [demos/llm/debugging/debugging_llm.py:10-11]()

## Demos and Tutorials

AgileRL provides a rich set of demos and tutorials to help users understand and utilize the library's capabilities. These resources are organized into dedicated directories within the repository.

### Demos Directory

The `demos/` directory contains various examples showcasing different aspects of AgileRL, including LLM fine-tuning and classic RL scenarios.

- **LLM Demos**: The `demos/llm/` subdirectory includes examples for LLM post-training, such as debugging scripts for different stages of LLM training [demos/llm/debugging/debugging_llm.py](), [demos/llm/debugging/debugging_llm_stage_1.py](), [demos/llm/debugging/debugging_llm_stage_2.py](), [demos/llm/debugging/debugging_llm_stage_3.py](), [demos/llm/debugging/debugging_llm_training_matrix.py](). These demos illustrate how to set up and run LLM training with AgileRL.

### Tutorials Directory

The `tutorials/` directory offers step-by-step guides for various use cases, making it easier to get started with specific algorithms and environments.

- **PettingZoo Multi-agent Tutorials**: The `tutorials/pettingzoo/` subdirectory focuses on multi-agent reinforcement learning using the PettingZoo library [docs/tutorials/pettingzoo/index.rst:1-8](). These tutorials demonstrate how to train multiple agents in competitive and cooperative environments. Examples include:
    - **DQN - Connect4**: A tutorial for training a DQN agent in the Connect4 environment [docs/tutorials/pettingzoo/index.rst:98-101]().
    - **MADDPG - Space Invaders**: Demonstrates training a MADDPG agent in the Atari Space Invaders environment [docs/tutorials/pettingzoo/index.rst:102-105](), [docs/tutorials/pettingzoo/maddpg.rst:1-54]().
    - **MATD3 - Speaker Listener**: A guide to training a MATD3 agent in the `simple_speaker_listener` multi-particle environment [docs/tutorials/pettingzoo/index.rst:106-109](), [docs/tutorials/pettingzoo/matd3.rst:1-55]().

These tutorials often include code snippets and explanations of the algorithms and their application.

Sources: [demos/llm/debugging/debugging_llm.py](), [demos/llm/debugging/debugging_llm_stage_1.py](), [demos/llm/debugging/debugging_llm_stage_2.py](), [demos/llm/debugging/debugging_llm_stage_3.py](), [demos/llm/debugging/debugging_llm_training_matrix.py](), [docs/tutorials/pettingzoo/index.rst:1-120](), [docs/tutorials/pettingzoo/maddpg.rst:1-54](), [docs/tutorials/pettingzoo/matd3.rst:1-55]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/core/base.py](agilerl/algorithms/core/base.py)
- [agilerl/algorithms/core/registry.py](agilerl/algorithms/core/registry.py)
- [agilerl/metrics.py](agilerl/metrics.py)
- [agilerl/utils/algo_utils.py](agilerl/utils/algo_utils.py)
- [agilerl/utils/llm_utils.py](agilerl/utils/llm_utils.py)
- [docs/_static/examples/merge-env/merge_env.py](docs/_static/examples/merge-env/merge_env.py)
- [tests/test_algorithms/test_core_base.py](tests/test_algorithms/test_core_base.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_protocols.py](tests/test_protocols.py)
- [tests/test_utils/test_algo_utils.py](tests/test_utils/test_algo_utils.py)
- [tests/test_utils/test_llm_utils.py](tests/test_utils/test_llm_utils.py)

</details>



This document details the core architecture of AgileRL, centering on the base classes that define evolvable algorithms, the mutation registry system, protocol interfaces, metrics tracking, and algorithm utilities supporting the evolutionary hyperparameter optimization and reinforcement learning algorithms. This serves as the foundation upon which classic RL methods, multi-agent extensions, and LLM post-training algorithms are constructed.

## Base Classes: `EvolvableAlgorithm` and Subclasses

At the foundation lies the abstract `EvolvableAlgorithm` base class, which implements the core functionality required for evolutionary hyperparameter optimization (HPO). This includes abilities to clone algorithms, manage mutation hooks, serialize/deserialize checkpoints, and track fitness scores and training progress.

Concrete algorithm classes inherit from `EvolvableAlgorithm`, specializing based on the RL paradigm:

- **`SingleAgentAlgorithm`**: Designed for single-agent RL algorithms, handling a single observation and action space.
- **`MultiAgentAlgorithm`**: Extends `EvolvableAlgorithm` to support multiple agents with separate observation and action spaces, agent identifiers, masking strategies, and grouping by policy homogeneity.
- **`LLMAlgorithm`**: Tailored for large language model (LLM) post-training algorithms, supporting specialized device handling (e.g., zero stage optimization), vocabulary and tokenizer processing, and fine-tuning schedules.

### Key Class Features

```mermaid
classDiagram
    class EvolvableAlgorithm {
        +index: int
        +registry: MutationRegistry
        +scores: list[float]
        +fitness: list[float]
        +steps: int
        +device: str | torch.device
        +accelerator: Optional[Accelerator]
        
        +preprocess_observation(observation) TorchObsType
        +learn(experiences) Any
        +get_action(obs) ActionType
        +test() ArrayLike
        +clone(index: int, wrap: bool) EvolvableAlgorithm
        +save_checkpoint(path: str) None
        +load_checkpoint(path: str) None
        +wrap_models() None
        +unwrap_models() None
        +evolvable_attributes(networks_only: bool) dict[str, Any]
        +register_network_group(group: NetworkGroup) None
        +register_mutation_hook(hook: MutationHook) None
        +mutation_hook() None
        +get_policy() EvolvableModule
    }
    
    class SingleAgentAlgorithm {
        +observation_space: spaces.Space
        +action_space: spaces.Space
        +state_dim: tuple[int, ...]
        +action_dim: int
        +discrete_actions: bool
        +normalize_images: bool
        +preprocess_observation(observation) TorchObsType
    }
    
    class MultiAgentAlgorithm {
        +observation_spaces: list[spaces.Space]
        +action_spaces: list[spaces.Space]
        +agent_ids: list[str]
        +n_agents: int
        +homogeneous_groups: dict[str, list[str]]
        +shared_agent_ids: list[str]
        +preprocess_observation(observation) dict[str, TorchObsType]
        +extract_action_masks(infos) dict[str, ArrayDict]
        +extract_agent_masks(infos) tuple[dict, dict]
        +stack_critic_observations(obs) TorchObsType
        +get_homo_id(agent_id) str
    }
    
    class LLMAlgorithm {
        +observation_space: spaces.Space
        +action_space: spaces.Space
        +zero_stage: int | None
        +rng: np.random.RandomState
        
        +preprocess_observation(observation) TorchObsType
        +wrap_models() None
        +clean_up() None
        +clone(index: int, wrap: bool) EvolvableAlgorithm
    }
    
    EvolvableAlgorithm <|-- SingleAgentAlgorithm
    EvolvableAlgorithm <|-- MultiAgentAlgorithm
    EvolvableAlgorithm <|-- LLMAlgorithm
```

The methods `preprocess_observation` across classes handle environment-specific conversion of raw observations to tensor formats suitable for neural network inputs, handling spaces such as Box, Discrete, Dict, Tuple, and MultiDiscrete. The `clone` method supports creating new algorithm instances with copied or mutated parameters for evolution.

**Sources**: [agilerl/algorithms/core/base.py:180-3605]()

---

## Mutation Registry System

To orchestrate evolvable components, AgileRL introduces a robust mutation registry system organized around several key data classes and a metaclass. This structure records groups of networks, optimizers, and hyperparameters subject to mutation during evolutionary cycles.

### Mutation-Related Data Classes

| Class              | Responsibilities                                                                                                                            |
|--------------------|---------------------------------------------------------------------------------------------------------------------------------------------|
| `NetworkGroup`     | Defines sets of networks treated collectively during mutation, e.g., actor, critic, target, policy, or multi-agent groups.                  |
| `OptimizerConfig`  | Holds optimizer configurations including associated network names, learning rates, classes, and keyword arguments for construction.          |
| `HyperparameterConfig` | Contains hyperparameters to mutate, with metadata on mutation factors and data types.                                                      |
| `RLParameter`      | Represents a single evolutionary mutable RL hyperparameter with mutation range and scaling factors.                                         |

### Mutation Registry Components and Relationships

```mermaid
graph TB
    MR[MutationRegistry]
    NG[NetworkGroup]
    OC[OptimizerConfig]
    HC[HyperparameterConfig]
    RP[RLParameter]
    
    MR --> NG
    MR --> OC
    MR --> HC
    HC --> RP
```

- The `MutationRegistry` acts as the container and lookup interface for all these elements.
- Networks are grouped via `NetworkGroup` which defines roles such as `eval_network`, shared parameters, and policy flags.
- Optimizers configured in `OptimizerConfig` can apply to multiple networks, and support split learning rates for multi-agent or multi-optimizer schemes.
- `HyperparameterConfig` combined with `RLParameter` defines numerical parameters that evolve using shrink/grow mutation factors.

**Example: NetworkGroup Options**

- `eval`: Boolean indicating whether the network is trained (must have optimizer).
- `shared`: Indicates shared parameters with the eval network (e.g., target networks).
- `policy`: Marks the network as a "policy" used for action selection.
- `multiagent`: Marks group used in multi-agent settings.

**Sources**: [agilerl/algorithms/core/registry.py:20-164](), [agilerl/algorithms/core/base.py:530-580]()

---

## Evolvable Component Discovery and Management

The architecture facilitates identifying all evolvable parts of an algorithm for mutation and cloning:

- Evolvable components are modules subclasses of `EvolvableModule`, networks (`EvolvableNetwork`), optimizer wrappers, or DeepSpeed optimizer wrappers.
- A recursive utility scans algorithm attributes to detect and catalog these components.
- Cloning uses safe deep-copying with special handling for modules to avoid unwanted shared references or GPU memory issues.
- Mutation hooks registered by name can be invoked during cloning or mutation to apply custom changes.

### Diagram: Discovery and Clone Operations

```mermaid
graph TD
    AA[EvolvableAlgorithm instance]
    RA[recursive_check_module_attrs()]
    EMA[EvolvableModule / EvolvableNetwork]
    OPT[OptimizerWrapper classes]
    DS_OPT[DeepSpeedOptimizerWrapper]
    CLONE[clone() via deepcopy and custom handling]
    MUT[mutation_hook method]
    
    AA --> RA
    RA --> EMA
    RA --> OPT
    RA --> DS_OPT
    AA --> CLONE
    CLONE --> MUT
```

These mechanisms guarantee that all necessary parts of an algorithm model are considered during mutation, checkpointing, and restoration cycles.

**Sources**: [agilerl/algorithms/core/base.py:640-700](), [agilerl/utils/algo_utils.py:220-282]()

---

## Metrics Tracking

AgileRL includes per-agent and multi-agent metric accumulators to support detailed tracking of training statistics and fitness values. The base `BaseMetrics` class abstracts common functionality for scalar and histogram metrics.

### Features of Metrics System

- Supports registering scalar and non-scalar (histogram) metrics dynamically.
- Accumulators maintain bounded memory usage via windowed storage (deque).
- Tracks aggregate fitness, step counts, and scores over training sessions.
- Provides thread-safe context manager integration for beginning and ending training steps.

### Simplified Metrics Class Diagram

```mermaid
classDiagram
    class BaseMetrics {
        +register(name: str) None
        +register_histogram(name: str) None
        +log(name: str, value: float) None
        +log_histogram(name: str, values: np.ndarray) None
        +clear() None
        +add_fitness(value: FitnessValue) None
        +add_scores(scores: list[float|list[float]]) None
        +increment_steps(n: int) None
        +get_mean(name: str, agent_id: str | None) float
        +get_histogram(name: str, agent_id: str | None) np.ndarray | None
    }
    
    class AgentMetrics {
        <<extends>> BaseMetrics
    }
    class MultiAgentMetrics {
        <<extends>> BaseMetrics
        +agent_ids: list[str]
    }
```

The `AgentMetrics` class is specialized for single-agent settings, while `MultiAgentMetrics` manages separate accumulators for multiple sub-agents identified by IDs.

**Sources**: [agilerl/metrics.py:1-211]()

---

## Utility Functions and Helpers

`algo_utils.py` provides a collection of utility functions that support the core algorithm base classes and their workflows:

- **Observation Preprocessing**: Functions like `obs_to_tensor` convert various gym spaces observations to PyTorch tensors, adding batch dimensions, handling normalization and image transpositions.
- **Learning Rate and Optimizer Helpers**: Utilities to reconcile learning rates, create warm-up cosine schedulers, and detect model invariants for train/eval modes.
- **Mutation Support**: Deep copy helpers for modules, methods for stacking and padding experience batches, and tensor concatenation.
- **Device Management**: Functions for moving model parameters across CPU/GPU devices, memory release, and distributed synchronization.

### Observation Preprocessing Flowchart

```mermaid
flowchart TD
    ObsRaw["Raw Observation"]
    SpcType{"Observation Space Type?"}
    Box["spaces.Box"]
    Discrete["spaces.Discrete"]
    Dict["spaces.Dict or Tuple"]
    Process["obs_to_tensor() + apply_image_normalization() + maybe_add_batch_dim() + handle_nans"]
    TorchObs["TorchObsType (Tensor)"]
    
    ObsRaw --> SpcType
    SpcType -- Box --> Process
    SpcType -- Discrete --> Process
    SpcType -- Dict --> Process
    Process --> TorchObs
```

This pipeline ensures that observations from diverse environments and observation spaces are normalized and batched appropriately for neural networks.

**Sources**: [agilerl/utils/algo_utils.py:560-820](), [agilerl/algorithms/core/base.py:1110-1140]()

---

## Domain-Specific Protocols

To ensure interoperability and guarantee implementation conformity, AgileRL defines protocols for primary abstractions via typing and interface enforcement:

- **EvolvableAlgorithmProtocol**: Specifies required methods such as `clone`, `learn`, `get_action`, and properties like `index`.
- **EvolvableModuleProtocol**: For modules that support mutation and cloning.
- **EvolvableNetworkProtocol**: For network classes compatible with evolutionary changes.
- **SelectionStrategyProtocol**: Interfaces for selection strategies used in population-based training.

These protocols enable rigorous static type checking and ensure algorithm classes adhere to expected interfaces.

**Sources**: [agilerl/protocols.py] (implied from references) and usage in [agilerl/algorithms/core/base.py]()

---

## Summary Diagram: From Natural Language Concepts to Code Entities

```mermaid
graph TD
    NaturalLanguage[/"Natural Language Space"/]
    AlgorithmConcept["Evolvable Algorithm Concept"]
    MutationRegistryConcept["Mutation Registry"]
    MetricsConcept["Metrics Tracking"]
    UtilsConcept["Algorithm Utilities"]
    
    CodeBase["AgileRL Codebase"]
    
    subgraph Algorithms
        EvolvableAlgorithmClass["EvolvableAlgorithm (class)"]
        SingleAgentClass["SingleAgentAlgorithm (class)"]
        MultiAgentClass["MultiAgentAlgorithm (class)"]
        LLMAlgorithmClass["LLMAlgorithm (class)"]
    end
    
    subgraph Registry
        MutationRegistryClass["MutationRegistry (class)"]
        NetworkGroupClass["NetworkGroup (dataclass)"]
        OptimizerConfigClass["OptimizerConfig (dataclass)"]
        RLParameterClass["RLParameter (dataclass)"]
    end
    
    subgraph Metrics
        BaseMetricsClass["BaseMetrics (class)"]
        AgentMetricsClass["AgentMetrics (class)"]
        MultiAgentMetricsClass["MultiAgentMetrics (class)"]
    end
    
    subgraph AlgUtils
        ObsPreprocessFunc["preprocess_observation (method)"]
        CloneFunc["clone (method)"]
        CheckpointFunc["save_checkpoint / load_checkpoint (methods)"]
        MiscUtils["miscellaneous functions in algo_utils.py"]
    end

    NaturalLanguage --> AlgorithmConcept
    NaturalLanguage --> MutationRegistryConcept
    NaturalLanguage --> MetricsConcept
    NaturalLanguage --> UtilsConcept
    
    AlgorithmConcept --> EvolvableAlgorithmClass
    AlgorithmConcept --> SingleAgentClass
    AlgorithmConcept --> MultiAgentClass
    AlgorithmConcept --> LLMAlgorithmClass
    
    MutationRegistryConcept --> MutationRegistryClass
    MutationRegistryConcept --> NetworkGroupClass
    MutationRegistryConcept --> OptimizerConfigClass
    MutationRegistryConcept --> RLParameterClass
    
    MetricsConcept --> BaseMetricsClass
    MetricsConcept --> AgentMetricsClass
    MetricsConcept --> MultiAgentMetricsClass
    
    UtilsConcept --> ObsPreprocessFunc
    UtilsConcept --> CloneFunc
    UtilsConcept --> CheckpointFunc
    UtilsConcept --> MiscUtils
    
    EvolvableAlgorithmClass --> MutationRegistryClass
    EvolvableAlgorithmClass --> BaseMetricsClass
    EvolvableAlgorithmClass --> ObsPreprocessFunc
```

This diagram maps the conceptual blocks in natural language describing AgileRL's core architecture to their actual code entities and locations, helping bridge high-level understanding to the implementation.

**Sources**: [agilerl/algorithms/core/base.py:10-3600](), [agilerl/algorithms/core/registry.py:1-589](), [agilerl/metrics.py:1-211](), [agilerl/utils/algo_utils.py:1-800]()

---

# References

- AgileRL Base Algorithm Implementation: `agilerl/algorithms/core/base.py` [1-3605]()
- Mutation Registry and Configuration: `agilerl/algorithms/core/registry.py` [1-590]()
- Metrics System Definitions: `agilerl/metrics.py` [1-211]()
- Algorithm Utilities: `agilerl/utils/algo_utils.py` [1-800]()
- Tests and Protocol Conformance: `tests/test_algorithms/test_core_base.py`, `tests/test_metrics.py`, `tests/test_protocols.py`

---

This page captures the foundational design that enables AgileRL’s evolutionary strategies for reinforcement learning, modular mutability of networks and optimizers, and comprehensive metrics logging for training analysis.

---

# Page: Reinforcement Learning Algorithms

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/__init__.py](agilerl/algorithms/__init__.py)
- [agilerl/algorithms/cqn.py](agilerl/algorithms/cqn.py)
- [agilerl/algorithms/ddpg.py](agilerl/algorithms/ddpg.py)
- [agilerl/algorithms/dqn.py](agilerl/algorithms/dqn.py)
- [agilerl/algorithms/dqn_rainbow.py](agilerl/algorithms/dqn_rainbow.py)
- [agilerl/algorithms/maddpg.py](agilerl/algorithms/maddpg.py)
- [agilerl/algorithms/matd3.py](agilerl/algorithms/matd3.py)
- [agilerl/algorithms/ppo.py](agilerl/algorithms/ppo.py)
- [agilerl/algorithms/td3.py](agilerl/algorithms/td3.py)
- [docs/api/algorithms/index.rst](docs/api/algorithms/index.rst)
- [docs/api/components/index.rst](docs/api/components/index.rst)
- [docs/api/hpo/index.rst](docs/api/hpo/index.rst)
- [docs/api/networks/index.rst](docs/api/networks/index.rst)

</details>



This document provides an overview of the reinforcement learning algorithms implemented in AgileRL. It covers the different types of algorithms, their characteristics, compatible action spaces, and implementation details. For information on how these algorithms are trained, see [Training Framework](#4).

## Algorithm Classification and Hierarchy

AgileRL implements a diverse set of reinforcement learning algorithms that can be categorized based on their learning approach, action space compatibility, and specialized domains.

```mermaid
graph TD
    subgraph "Algorithm Classification"
        RL["Reinforcement Learning Algorithms"]
        
        RL --> OnPolicy["On-Policy<br>Algorithms"]
        RL --> OffPolicy["Off-Policy<br>Algorithms"]
        RL --> Offline["Offline<br>Algorithms"]
        RL --> MultiAgent["Multi-Agent<br>Algorithms"]
        RL --> Bandits["Contextual<br>Bandits"]
        RL --> LLM["LLM<br>Fine-tuning"]
        
        OnPolicy --> PPO["PPO"]
        OnPolicy --> RecurrentPPO["RecurrentPPO"]
        
        OffPolicy --> DQN["DQN"]
        OffPolicy --> RainbowDQN["Rainbow DQN"]
        OffPolicy --> DDPG["DDPG"]
        OffPolicy --> TD3["TD3"]
        
        Offline --> CQN["CQN"]
        Offline --> ILQL["ILQL"]
        Offline --> BC_LM["BC_LM"]
        
        MultiAgent --> MADDPG["MADDPG"]
        MultiAgent --> MATD3["MATD3"]
        MultiAgent --> IPPO["IPPO"]
        
        Bandits --> NeuralUCB["NeuralUCB"]
        Bandits --> NeuralTS["NeuralTS"]
        
        LLM --> GRPO["GRPO"]
        LLM --> GSPO["GSPO"]
        LLM --> CISPO["CISPO"]
        LLM --> DPO["DPO"]
        LLM --> SFT["SFT"]
        LLM --> LLMPPO["LLMPPO"]
        LLM --> LLMREINFORCE["LLMREINFORCE"]
    end
```

Sources:
- `agilerl/algorithms/__init__.py:6-19`
- `agilerl/algorithms/__init__.py:40-49`

## Action Space Compatibility

Different algorithms in AgileRL are compatible with different types of action spaces. This table shows the compatibility of each algorithm with different action space types:

| Algorithm | Discrete | Continuous (Box) | MultiDiscrete | MultiBinary |
|-----------|:--------:|:----------------:|:-------------:|:-----------:|
| DQN       | ✅       | ❌               | ❌            | ❌          |
| Rainbow DQN| ✅       | ❌               | ❌            | ❌          |
| DDPG      | ❌       | ✅               | ❌            | ❌          |
| TD3       | ❌       | ✅               | ❌            | ❌          |
| PPO       | ✅       | ✅               | ✅            | ✅          |
| RecurrentPPO | ✅       | ✅               | ✅            | ✅          |
| MADDPG    | ✅       | ✅               | ❌            | ❌          |
| MATD3     | ✅       | ✅               | ❌            | ❌          |
| IPPO      | ✅       | ✅               | ✅            | ✅          |
| CQN       | ✅       | ❌               | ❌            | ❌          |
| ILQL      | ✅       | ❌               | ❌            | ❌          |
| BC_LM     | ✅       | ❌               | ❌            | ❌          |
| NeuralUCB | ✅       | ❌               | ❌            | ❌          |
| NeuralTS  | ✅       | ❌               | ❌            | ❌          |
| GRPO      | N/A*     | N/A*             | N/A*          | N/A*        |
| GSPO      | N/A*     | N/A*             | N/A*          | N/A*        |
| CISPO     | N/A*     | N/A*             | N/A*          | N/A*        |
| DPO       | N/A*     | N/A*             | N/A*          | N/A*        |
| SFT       | N/A*     | N/A*             | N/A*          | N/A*        |
| LLMPPO    | N/A*     | N/A*             | N/A*          | N/A*        |
| LLMREINFORCE | N/A*     | N/A*             | N/A*          | N/A*        |

*LLM algorithms (GRPO, GSPO, CISPO, DPO, SFT, LLMPPO, LLMREINFORCE) are specialized for LLM fine-tuning and work with language model token spaces rather than traditional RL action spaces.

Sources:
- `docs/api/algorithms/index.rst:41-84`
- `docs/api/algorithms/index.rst:104-128`
- `agilerl/algorithms/cqn.py:47-48`
- `agilerl/algorithms/ddpg.py:56-58`
- `agilerl/algorithms/dqn.py:49-51`
- `agilerl/algorithms/dqn_rainbow.py:49-50`
- `agilerl/algorithms/ppo.py:62-63`
- `agilerl/algorithms/td3.py:57-58`

## Algorithm Implementation Architecture

The algorithms in AgileRL share a common base architecture structure but differ in their specific implementations. Below is a diagram showing how the core algorithm components relate to each other:

```mermaid
graph TD
    subgraph "Algorithm Implementation Architecture"
        BaseAlgo["SingleAgentAlgorithm/MultiAgentAlgorithm<br>Base Classes"]
        Networks["Neural Networks<br>(Actor, Critic, Value)"]
        Optimizer["Optimizer<br>(OptimizerWrapper)"]
        Memory["Memory Components<br>(ReplayBuffer, RolloutBuffer)"]
        
        BaseAlgo --> Networks
        BaseAlgo --> Optimizer
        BaseAlgo <--> Memory
        
        subgraph "Core Methods"
            GetAction["get_action()"]
            Learn["learn()"]
            SoftUpdate["soft_update()"]
            Test["test()"]
        end
        
        BaseAlgo --> GetAction
        BaseAlgo --> Learn
        BaseAlgo --> SoftUpdate
        BaseAlgo --> Test
    end
```

Sources:
- `agilerl/algorithms/core/`
- `agilerl/algorithms/ddpg.py:143-152`
- `agilerl/algorithms/dqn.py:123-132`
- `agilerl/algorithms/ppo.py:163-167`

## Off-Policy Algorithms

Off-policy algorithms learn from experiences that may have been generated by a different policy than the one being updated. These algorithms typically use a replay buffer to store and sample past experiences. For details, see [Off-Policy Algorithms](#2.1).

### DQN (Deep Q-Network)

DQN is a value-based algorithm that learns the optimal action-value function (Q-function) using neural networks. It uses experience replay and target networks to stabilize learning.

```mermaid
graph TD
    subgraph "DQN Architecture"
        Input["Environment<br>Observation"]
        QNetwork["QNetwork"]
        TargetQNetwork["Target QNetwork"]
        ReplayBuffer["Replay Buffer"]
        
        Input --> QNetwork
        QNetwork --> Action["Action"]
        ExperienceWithReward["Experience<br>(s, a, r, s')"] --> ReplayBuffer
        ReplayBuffer --> BatchExperience["Batch Experience"]
        BatchExperience --> QNetwork
        BatchExperience --> TargetQNetwork
        QNetwork -->|"polyak_update()"| TargetQNetwork
    end
```

Key features:
- Uses Q-learning with neural networks
- Experience replay buffer to break correlations between consecutive samples
- Target network to provide stable learning targets
- Optional double Q-learning to reduce overestimation bias

Implementation:
- Class: `DQN` in [agilerl/algorithms/dqn.py:43-478]()
- Core methods: `get_action()` [agilerl/algorithms/dqn.py:202-240](), `_update_impl()` [agilerl/algorithms/dqn.py:329-348]()
- Compatible with discrete action spaces only

Sources:
- `agilerl/algorithms/dqn.py`
- `agilerl/utils/algo_utils.py:39`

### DDPG (Deep Deterministic Policy Gradient)

DDPG is an actor-critic, model-free algorithm that extends DQN to work with continuous action spaces. It learns a deterministic policy that directly maps states to actions.

```mermaid
graph TD
    subgraph "DDPG Architecture"
        Input["Environment<br>Observation"]
        Actor["Actor Network<br>(DeterministicActor)"]
        Critic["Critic Network<br>(ContinuousQNetwork)"]
        TargetActor["Target Actor"]
        TargetCritic["Target Critic"]
        ReplayBuffer["Replay Buffer"]
        ExplNoise["Exploration Noise<br>(O-U Noise or Gaussian)"]
        
        Input --> Actor
        Actor --> ActionWithoutNoise["Action (without noise)"]
        ActionWithoutNoise --> |"Add noise"| Action["Action (with noise)"]
        ExplNoise --> |"Provides"| Action
        
        Input --> Critic
        Action --> Critic
        
        ExperienceWithReward["Experience<br>(s, a, r, s')"] --> ReplayBuffer
        ReplayBuffer --> BatchExperience["Batch Experience"]
        
        BatchExperience --> Actor
        BatchExperience --> Critic
        BatchExperience --> TargetActor
        BatchExperience --> TargetCritic
        
        Actor -->|"polyak_update()"| TargetActor
        Critic -->|"polyak_update()"| TargetCritic
    end
```

Key features:
- Actor-critic architecture with deterministic policy
- Exploration using Ornstein-Uhlenbeck noise or Gaussian noise
- Uses replay buffer and target networks for stability
- Soft updates to target networks

Implementation:
- Class: `DDPG` in [agilerl/algorithms/ddpg.py:50-591]()
- Core methods: `get_action()` [agilerl/algorithms/ddpg.py:291-314](), `learn()` [agilerl/algorithms/ddpg.py:377-452]()
- Compatible with continuous action spaces only

Sources:
- `agilerl/algorithms/ddpg.py`
- `agilerl/utils/algo_utils.py:39`

### TD3 (Twin Delayed Deep Deterministic Policy Gradient)

TD3 is an extension of DDPG that addresses overestimation bias by using twin critics, target policy smoothing, and delayed policy updates.

```mermaid
graph TD
    subgraph "TD3 Architecture"
        Input["Environment<br>Observation"]
        Actor["Actor Network<br>(DeterministicActor)"]
        Critic1["Critic Network 1<br>(ContinuousQNetwork)"]
        Critic2["Critic Network 2<br>(ContinuousQNetwork)"]
        TargetActor["Target Actor"]
        TargetCritic1["Target Critic 1"]
        TargetCritic2["Target Critic 2"]
        ReplayBuffer["Replay Buffer"]
        ExplNoise["Exploration Noise"]
        
        Input --> Actor
        Actor --> ActionWithoutNoise["Action (without noise)"]
        ActionWithoutNoise --> |"Add noise"| Action["Action (with noise)"]
        ExplNoise --> |"Provides"| Action
        
        Input --> Critic1
        Input --> Critic2
        Action --> Critic1
        Action --> Critic2
        
        ExperienceWithReward["Experience<br>(s, a, r, s')"] --> ReplayBuffer
        ReplayBuffer --> BatchExperience["Batch Experience"]
        
        BatchExperience --> Actor
        BatchExperience --> Critic1
        BatchExperience --> Critic2
        BatchExperience --> TargetActor
        BatchExperience --> TargetCritic1
        BatchExperience --> TargetCritic2
        
        Actor -->|"Delayed<br>polyak_update()"| TargetActor
        Critic1 -->|"polyak_update()"| TargetCritic1
        Critic2 -->|"polyak_update()"| TargetCritic2
    end
```

Key features:
- Twin critics to reduce overestimation bias
- Delayed policy updates (actor updates less frequently than critics)
- Target policy smoothing by adding noise to target actions
- Uses replay buffer and target networks like DDPG

Implementation:
- Class: `TD3` in [agilerl/algorithms/td3.py:50-651]()
- Core methods: `get_action()` [agilerl/algorithms/td3.py:346-369](), `learn()` [agilerl/algorithms/td3.py:399-486]()
- Compatible with continuous action spaces only

Sources:
- `agilerl/algorithms/td3.py`
- `agilerl/utils/algo_utils.py:39`

### Rainbow DQN

Rainbow DQN combines multiple improvements to DQN, including distributional RL, prioritized experience replay, dueling networks, multi-step learning, and noisy networks.

```mermaid
graph TD
    subgraph "Rainbow DQN Architecture"
        Input["Environment<br>Observation"]
        RainbowQNetwork["RainbowQNetwork<br>(with distributional output)"]
        TargetRainbowQNetwork["Target RainbowQNetwork"]
        PriorityReplayBuffer["Prioritized Replay Buffer"]
        
        Input --> RainbowQNetwork
        RainbowQNetwork --> Action["Action"]
        
        ExperienceWithReward["Experience<br>(s, a, r, s')"] --> PriorityReplayBuffer
        PriorityReplayBuffer --> BatchExperience["Batch Experience"]
        
        BatchExperience --> RainbowQNetwork
        BatchExperience --> TargetRainbowQNetwork
        
        RainbowQNetwork -->|"polyak_update()"| TargetRainbowQNetwork
        
        QDistribution["Q-Value Distribution<br>(num_atoms)"] --> RainbowQNetwork
        NoisyLayers["Noisy Network Layers"] --> RainbowQNetwork
    end
```

Key features:
- Distributional RL (C51) to model the distribution of returns
- Prioritized experience replay to focus on important transitions
- Noisy networks for exploration without explicit epsilon-greedy
- Multi-step learning for better bootstrapping

Implementation:
- Class: `RainbowDQN` in [agilerl/algorithms/dqn_rainbow.py:42-593]()
- Core methods: `get_action()` [agilerl/algorithms/dqn_rainbow.py:233-273](), `learn()` [agilerl/algorithms/dqn_rainbow.py:358-454]()
- Compatible with discrete action spaces only

Sources:
- `agilerl/algorithms/dqn_rainbow.py`
- `agilerl/utils/algo_utils.py:39`

## On-Policy Algorithms

On-policy algorithms learn directly from recent experiences generated by the current policy. These algorithms typically collect experiences in batches and update the policy based on those specific batches. For details, see [On-Policy Algorithms](#2.2).

### PPO (Proximal Policy Optimization)

PPO is a policy gradient method that uses a surrogate objective function with clipped probability ratios to constrain policy updates, preventing too large policy changes.

```mermaid
graph TD
    subgraph "PPO Architecture"
        Input["Environment<br>Observation"]
        Actor["Actor Network<br>(StochasticActor)"]
        Critic["Critic Network<br>(ValueNetwork)"]
        
        Input --> Actor
        Input --> Critic
        
        Actor --> ActionDistribution["Action Distribution<br>(Policy)"]
        ActionDistribution --> Action["Sampled Action"]
        ActionDistribution --> LogProb["Log Probability"]
        
        Critic --> StateValue["State Value V(s)"]
        
        ExperienceWithReward["Experience<br>(s, a, r, s', log_prob)"] --> BatchExperiences["Batch Experiences<br>(Trajectory)"]
        
        BatchExperiences --> |"Compute GAE<br>Advantages"| ProcessedExperiences["Processed Experiences<br>with Advantages"]
        
        ProcessedExperiences --> Actor
        ProcessedExperiences --> Critic
    end
```

Key features:
- Clipped surrogate objective to constrain policy updates
- Generalized Advantage Estimation (GAE) for variance reduction
- Multiple epochs of minibatch updates on the same trajectory
- Supports both discrete and continuous action spaces
- Optionally shares encoder parameters between actor and critic

Implementation:
- Class: `PPO` in [agilerl/algorithms/ppo.py:56-1263]()
- Core methods: `get_action()` [agilerl/algorithms/ppo.py:321-362](), `learn()` [agilerl/algorithms/ppo.py:364-495]()
- Compatible with all action space types (Discrete, Box, MultiDiscrete, MultiBinary)

Sources:
- `agilerl/algorithms/ppo.py`

## Multi-Agent Algorithms

Multi-agent algorithms extend single-agent algorithms to environments with multiple learning agents. AgileRL implements several multi-agent variants. For details, see [Multi-Agent Algorithms](#2.3).

### MADDPG (Multi-Agent Deep Deterministic Policy Gradient)

MADDPG extends DDPG to multi-agent settings, where each agent has its own actor but uses critics that consider the joint observations and actions of all agents.

```mermaid
graph TD
    subgraph "MADDPG Architecture"
        JointObs["Joint Observations<br>from all agents"]
        Agent1Actor["Agent 1<br>Actor Network"]
        Agent2Actor["Agent 2<br>Actor Network"]
        AgentNActor["Agent N<br>Actor Network"]
        
        Critic1["Critic 1<br>for Agent 1"]
        Critic2["Critic 2<br>for Agent 2"]
        CriticN["Critic N<br>for Agent N"]
        
        JointObs --> Agent1Actor
        JointObs --> Agent2Actor
        JointObs --> AgentNActor
        
        Agent1Actor --> Action1["Action 1"]
        Agent2Actor --> Action2["Action 2"]
        AgentNActor --> ActionN["Action N"]
        
        JointObs --> Critic1
        JointObs --> Critic2
        JointObs --> CriticN
        
        Action1 --> Critic1
        Action2 --> Critic1
        ActionN --> Critic1
        
        Action1 --> Critic2
        Action2 --> Critic2
        ActionN --> Critic2
        
        Action1 --> CriticN
        Action2 --> CriticN
        ActionN --> CriticN
        
        ReplayBuffer["Multi-Agent<br>Replay Buffer"]
        
        JointExperience["Joint Experience<br>(s, a, r, s')"] --> ReplayBuffer
        ReplayBuffer --> BatchExperience["Batch Experience"]
        
        BatchExperience --> Agent1Actor
        BatchExperience --> Agent2Actor
        BatchExperience --> AgentNActor
        BatchExperience --> Critic1
        BatchExperience --> Critic2
        BatchExperience --> CriticN
    end
```

Key features:
- Each agent has its own actor network for decentralized execution
- Centralized critics consider joint observations and actions
- Extends DDPG to multi-agent settings
- Uses a multi-agent replay buffer

Implementation:
- Class: `MADDPG` in [agilerl/algorithms/maddpg.py:61-1008]()
- Core methods: `get_action()` [agilerl/algorithms/maddpg.py:405-508](), `learn()` [agilerl/algorithms/maddpg.py:543-633]()
- Supports discrete and continuous action spaces

Sources:
- `agilerl/algorithms/maddpg.py`

### MATD3 (Multi-Agent Twin Delayed DDPG)

MATD3 extends TD3 to multi-agent settings with twin critics for each agent and delayed policy updates.

```mermaid
graph TD
    subgraph "MATD3 Architecture"
        JointObs["Joint Observations<br>from all agents"]
        Agent1Actor["Agent 1<br>Actor Network"]
        Agent2Actor["Agent 2<br>Actor Network"]
        AgentNActor["Agent N<br>Actor Network"]
        
        Critic1A["Critic 1A<br>for Agent 1"]
        Critic1B["Critic 1B<br>for Agent 1"]
        
        Critic2A["Critic 2A<br>for Agent 2"]
        Critic2B["Critic 2B<br>for Agent 2"]
        
        CriticNA["Critic NA<br>for Agent N"]
        CriticNB["Critic NB<br>for Agent N"]
        
        JointObs --> Agent1Actor
        JointObs --> Agent2Actor
        JointObs --> AgentNActor
        
        Agent1Actor --> Action1["Action 1"]
        Agent2Actor --> Action2["Action 2"]
        AgentNActor --> ActionN["Action N"]
        
        JointActions["Joint Actions"] --> Critic1A
        JointActions --> Critic1B
        JointActions --> Critic2A
        JointActions --> Critic2B
        JointActions --> CriticNA
        JointActions --> CriticNB
        
        JointObs --> Critic1A
        JointObs --> Critic1B
        JointObs --> Critic2A
        JointObs --> Critic2B
        JointObs --> CriticNA
        JointObs --> CriticNB
        
        Action1 --> JointActions
        Action2 --> JointActions
        ActionN --> JointActions
        
        DelayedUpdate["Delayed Policy<br>Updates"] --> Agent1Actor
        DelayedUpdate --> Agent2Actor
        DelayedUpdate --> AgentNActor
    end
```

Key features:
- Twin critics for each agent to reduce overestimation bias
- Delayed policy updates like TD3
- Centralized critics with joint observations and actions
- Decentralized execution with individual actor networks

Implementation:
- Class: `MATD3` in [agilerl/algorithms/matd3.py:62-1093]()
- Similar structure to MADDPG but with twin critics and delayed updates
- Supports discrete and continuous action spaces

Sources:
- `agilerl/algorithms/matd3.py`

## Offline Algorithms

Offline algorithms are designed to learn from pre-collected datasets without additional environment interaction during training. For details, see [Offline Algorithms](#2.4).

### CQN (Conservative Q-Learning)

CQN addresses the overestimation issue in offline RL by learning conservative Q-functions that lower-bound the true value. AgileRL implements CQN, which is CQL applied to DQN.

```mermaid
graph TD
    subgraph "CQN Architecture"
        Input["Environment<br>Observation"]
        QNetwork["QNetwork"]
        TargetQNetwork["Target QNetwork"]
        OfflineBuffer["Offline Dataset/<br>Replay Buffer"]
        
        Input --> QNetwork
        QNetwork --> Action["Action"]
        
        OfflineBuffer --> BatchExperience["Batch Experience"]
        BatchExperience --> QNetwork
        BatchExperience --> TargetQNetwork
        
        QNetwork -->|"polyak_update()"| TargetQNetwork
        
        ConservativeRegularization["Conservative<br>Regularization Term"] --> QNetwork
    end
```

Key features:
- Conservative value function estimation
- Additional regularization term to penalize overestimation
- Learns from offline datasets without environment interaction
- Can be applied to different base algorithms (CQN is CQL + DQN)

Implementation:
- Class: `CQN` in [agilerl/algorithms/cqn.py:40-362]()
- Core methods: `get_action()` [agilerl/algorithms/cqn.py:162-210](), `learn()` [agilerl/algorithms/cqn.py:212-262]()
- Compatible with discrete action spaces

Sources:
- `agilerl/algorithms/cqn.py`
- `agilerl/utils/algo_utils.py:39`

## Contextual Bandits

Contextual bandits are a simplified form of reinforcement learning where an agent chooses an action based on the current context (observation) and receives an immediate reward, without considering future states. For details, see [Contextual Bandits](#2.5).

## LLM Fine-tuning Algorithms

AgileRL also includes algorithms specifically designed for fine-tuning Large Language Models (LLMs) using reinforcement learning from human feedback (RLHF) or other preference-based learning methods. These algorithms operate on token spaces rather than traditional environment action spaces. For details, see [LLM Algorithms (GRPO, GSPO, CISPO, PPO, REINFORCE, DPO, SFT)](#3.1).

## Algorithm Selection Guide

Choosing the right algorithm depends on your environment's characteristics and requirements. Here's a guide to help with algorithm selection:

```mermaid
flowchart TD
    Start["Start"] --> ActionSpaceQ["What type of Action<br>Space is in your<br>environment?"]
    
    ActionSpaceQ --> Discrete["Discrete"]
    ActionSpaceQ --> Continuous["Continuous"]
    ActionSpaceQ --> Complex["MultiDiscrete/MultiBinary"]
    ActionSpaceQ --> LLMToken["LLM Token Space"]
    
    Discrete --> OffPolicyQ["On-policy or<br>Off-policy?"]
    Continuous --> OffPolicyQ2["On-policy or<br>Off-policy?"]
    Complex --> PPO_RecurrentPPO["PPO / RecurrentPPO"]
    LLMToken --> LLMAlgo["LLM Algorithms"]
    
    OffPolicyQ --> OffPolicy["Off-policy"]
    OffPolicyQ --> OnPolicy["On-policy"]
    
    OffPolicyQ2 --> OffPolicy2["Off-policy"]
    OffPolicyQ2 --> OnPolicy2["On-policy"]
    
    OnPolicy --> PPO_RecurrentPPO
    OnPolicy2 --> PPO_RecurrentPPO
    
    OffPolicy --> AdvancedFeaturesQ["Need advanced<br>features?"]
    OffPolicy2 --> ExplorationStabilityQ["Prioritize exploration<br>or stability?"]
    
    AdvancedFeaturesQ --> Yes["Yes"] --> RainbowDQN
    AdvancedFeaturesQ --> No["No"] --> DQN
    
    ExplorationStabilityQ --> Exploration["Exploration"] --> DDPG
    ExplorationStabilityQ --> Stability["Stability"] --> TD3
    
    MultiAgentQ["Multi-agent<br>environment?"] --> MultiAgent["Yes"]
    MultiAgentQ --> SingleAgent["No"]
    
    MultiAgent --> ActionSpaceMAQ["Action<br>Space?"]
    ActionSpaceMAQ --> DiscreteMA["Discrete"] --> IPPO
    ActionSpaceMAQ --> ContinuousMA["Continuous"] --> MADDPGORMATD3["MADDPG or MATD3"]
    ActionSpaceMAQ --> ComplexMA["MultiDiscrete/MultiBinary"] --> IPPO
    
    OfflineQ["Learning from<br>offline dataset?"] --> Offline["Yes"] --> OfflineAlgos["CQN / ILQL / BC_LM"]
    OfflineQ --> Online["No"] --> MultiAgentQ
    
    LLMAlgo --> GRPO_GSPO_CISPO_DPO_SFT_LLMPPO_LLMREINFORCE["GRPO / GSPO / CISPO / DPO / SFT / LLMPPO / LLMREINFORCE"]
    
    SingleAgent --> OfflineQ
```

This guide should help users select the appropriate algorithm based on their environment's characteristics, such as action space type, learning approach preference, and whether they're dealing with a multi-agent setting or offline data.

Sources:
- `agilerl/algorithms/__init__.py`
- `docs/api/algorithms/index.rst`

## Common Base Architecture

All reinforcement learning algorithms in AgileRL inherit from base classes that provide common functionality. The single-agent algorithms inherit from `SingleAgentAlgorithm`, while multi-agent algorithms inherit from `MultiAgentAlgorithm`.

```mermaid
classDiagram
    class SingleAgentAlgorithm {
        +observation_space
        +action_space
        +device
        +accelerator
        +name
        +get_action()
        +learn()
        +test()
        +set_training_mode()
        +soft_update()
        +save_checkpoint()
        +load()
    }
    
    class MultiAgentAlgorithm {
        +observation_spaces
        +action_spaces
        +agent_ids
        +device
        +accelerator
        +name
        +get_action()
        +learn()
        +test()
        +set_training_mode()
        +soft_update()
        +save_checkpoint()
        +load()
    }
    
    class DQN {
        +actor
        +actor_target
        +batch_size
        +lr
        +gamma
        +tau
        +double
        +get_action()
        +learn()
        +soft_update()
        +test()
    }
    
    class DDPG {
        +actor
        +actor_target
        +critic
        +critic_target
        +batch_size
        +lr_actor
        +lr_critic
        +gamma
        +tau
        +action_noise()
        +get_action()
        +learn()
        +soft_update()
        +test()
    }
    
    class PPO {
        +actor
        +critic
        +batch_size
        +lr
        +gamma
        +gae_lambda
        +clip_coef
        +ent_coef
        +vf_coef
        +get_action()
        +learn()
        +test()
    }
    
    class MADDPG {
        +actors
        +actor_targets
        +critics
        +critic_targets
        +batch_size
        +lr_actor
        +lr_critic
        +gamma
        +tau
        +get_action()
        +learn()
        +soft_update()
        +test()
    }
    
    SingleAgentAlgorithm <|-- DQN
    SingleAgentAlgorithm <|-- DDPG
    SingleAgentAlgorithm <|-- PPO
    SingleAgentAlgorithm <|-- TD3
    SingleAgentAlgorithm <|-- RainbowDQN
    SingleAgentAlgorithm <|-- CQN
    MultiAgentAlgorithm <|-- MADDPG
    MultiAgentAlgorithm <|-- MATD3
```

Sources:
- `agilerl/algorithms/core/`
- `agilerl/algorithms/dqn.py`
- `agilerl/algorithms/ddpg.py`
- `agilerl/algorithms/ppo.py`
- `agilerl/algorithms/td3.py`
- `agilerl/algorithms/maddpg.py`
- `agilerl/algorithms/matd3.py`
- `agilerl/algorithms/dqn_rainbow.py`
- `agilerl/algorithms/cqn.py`

## Summary

This page has provided an overview of the reinforcement learning algorithms implemented in AgileRL, including their classification, action space compatibility, architecture, and implementation details. The algorithms range from standard off-policy methods like DQN and DDPG to on-policy methods like PPO, as well as specialized algorithms for multi-agent settings, offline learning, and LLM fine-tuning.

Each algorithm is designed with a similar structure, inheriting from base classes that provide common functionality, but with specific implementations tailored to their unique characteristics. The modular design allows for easy extension and customization of algorithms for different environments and requirements.

For more information on how to train these algorithms, see [Training Framework](#4). For details on evolutionary hyperparameter optimization, see [Evolutionary Hyperparameter Optimization](#5).

---

# Page: Off-Policy Algorithms

# Off-Policy Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/cqn.py](agilerl/algorithms/cqn.py)
- [agilerl/algorithms/ddpg.py](agilerl/algorithms/ddpg.py)
- [agilerl/algorithms/dqn.py](agilerl/algorithms/dqn.py)
- [agilerl/algorithms/dqn_rainbow.py](agilerl/algorithms/dqn_rainbow.py)
- [agilerl/algorithms/maddpg.py](agilerl/algorithms/maddpg.py)
- [agilerl/algorithms/matd3.py](agilerl/algorithms/matd3.py)
- [agilerl/algorithms/ppo.py](agilerl/algorithms/ppo.py)
- [agilerl/algorithms/td3.py](agilerl/algorithms/td3.py)
- [docs/api/algorithms/cql.rst](docs/api/algorithms/cql.rst)
- [docs/api/algorithms/ddpg.rst](docs/api/algorithms/ddpg.rst)
- [docs/api/algorithms/dqn.rst](docs/api/algorithms/dqn.rst)
- [docs/api/algorithms/dqn_rainbow.rst](docs/api/algorithms/dqn_rainbow.rst)
- [docs/api/algorithms/ppo.rst](docs/api/algorithms/ppo.rst)
- [docs/api/algorithms/td3.rst](docs/api/algorithms/td3.rst)
- [tests/test_algorithms/test_single_agent/test_cqn.py](tests/test_algorithms/test_single_agent/test_cqn.py)
- [tests/test_algorithms/test_single_agent/test_ddpg.py](tests/test_algorithms/test_single_agent/test_ddpg.py)
- [tests/test_algorithms/test_single_agent/test_dqn_rainbow.py](tests/test_algorithms/test_single_agent/test_dqn_rainbow.py)
- [tests/test_algorithms/test_single_agent/test_td3.py](tests/test_algorithms/test_single_agent/test_td3.py)

</details>



## Purpose and Scope

This page documents the off-policy reinforcement learning algorithms implemented in AgileRL. Off-policy algorithms learn from experiences generated by any policy, not just the current policy being optimized. This makes them data-efficient as they can reuse past experiences stored in a replay buffer. For information about on-policy algorithms, see [On-Policy Algorithms](#2.2).

## Introduction to Off-Policy Algorithms

Off-policy reinforcement learning algorithms decouple the behavior policy (used to generate experiences) from the target policy (being optimized). This key characteristic enables them to learn from stored experiences, making them generally more sample-efficient than on-policy methods.

AgileRL implements several state-of-the-art off-policy algorithms:

- **DQN** (Deep Q-Network): For discrete action spaces
- **Rainbow DQN**: An enhanced version of DQN incorporating multiple improvements
- **DDPG** (Deep Deterministic Policy Gradient): For continuous action spaces
- **TD3** (Twin Delayed Deep Deterministic Policy Gradient): An improved version of DDPG
- **CQN** (Conservative Q-Learning): For offline reinforcement learning with discrete action spaces.

```mermaid
graph TD
    RLAlgo["SingleAgentAlgorithm<br>(Base Class)"] --> DQN["DQN<br>(Discrete Actions)"]
    RLAlgo --> DDPG["DDPG<br>(Continuous Actions)"]
    RLAlgo --> TD3["TD3<br>(Continuous Actions)"]
    RLAlgo --> RainbowDQN["RainbowDQN<br>(Discrete Actions)"]
    RLAlgo --> CQN["CQN<br>(Discrete Actions, Offline)"]
    DQN -.-> |"Extends with<br>distributional RL"| RainbowDQN
    DDPG -.-> |"Extends with<br>twin critics"| TD3
```

Title: Off-Policy Algorithm Hierarchy in AgileRL

Sources: [agilerl/algorithms/dqn.py:43-45](), [agilerl/algorithms/ddpg.py:50-52](), [agilerl/algorithms/td3.py:50-52](), [agilerl/algorithms/dqn_rainbow.py:42-44](), [agilerl/algorithms/cqn.py:40-42]()

## Core Components

Off-policy algorithms in AgileRL share several key components that enable their functionality:

### Experience Replay Buffer

All off-policy algorithms use a replay buffer to store transitions (state, action, reward, next state, done) from agent-environment interactions. This buffer allows the algorithms to:

1. Learn from past experiences multiple times
2. Break the correlation between consecutive samples
3. Improve data efficiency

### Target Networks

Target networks are copies of the main networks that are updated slowly (soft updates). They provide stable learning targets, preventing oscillations and divergence during training.

### Exploration Strategies

Each algorithm uses specific exploration strategies:

- **DQN/Rainbow DQN/CQN**: Epsilon-greedy exploration (random actions with probability ε)
- **DDPG/TD3**: Action noise strategies (Ornstein-Uhlenbeck process or Gaussian noise)

```mermaid
graph TD
    subgraph "Off-Policy Algorithm Components"
        AgentNet["Agent Networks<br>(Actor/Q-Network)"]
        TargetNet["Target Networks<br>(Slow-updating copies)"]
        ExpBuf["Experience Replay Buffer"]
        ExpStrat["Exploration Strategy"]
    end

    subgraph "Learning Process"
        Sample["Sample experiences<br>from buffer"]
        ComputeLoss["Compute TD loss"]
        UpdateNet["Update agent networks"]
        SoftUpdate["Soft update<br>target networks"]
    end

    ExpBuf --> Sample
    Sample --> ComputeLoss
    AgentNet --> ComputeLoss
    TargetNet --> ComputeLoss
    ComputeLoss --> UpdateNet
    UpdateNet --> SoftUpdate
    SoftUpdate --> TargetNet
    ExpStrat --> |"Generate experiences"| ExpBuf
```

Title: Key Components and Learning Process of Off-Policy Algorithms

Sources: [agilerl/algorithms/dqn.py:177-180](), [agilerl/algorithms/ddpg.py:291-299](), [agilerl/algorithms/td3.py:301-309](), [agilerl/algorithms/cqn.py:161-164]()

## Algorithm Details

### DQN (Deep Q-Network)

DQN uses a neural network to approximate the Q-value function for discrete action spaces.

#### Key Features:
- Q-network learns to predict action values [agilerl/algorithms/dqn.py:242-243]()
- Target network provides stable learning targets [agilerl/algorithms/dqn.py:177-180]()
- Epsilon-greedy exploration policy [agilerl/algorithms/dqn.py:275-277]()
- Optional double Q-learning to reduce overestimation [agilerl/algorithms/dqn.py:115]()

#### Network Architecture:

```mermaid
graph LR
    subgraph "DQN Architecture"
        Input["Observation"] --> QNetwork["QNetwork<br>(agilerl.networks.q_networks.QNetwork)"]
        QNetwork --> QValues["Q-Values<br>(One per action)"]
        QValues --> |"argmax"| Action["Selected Action"]
        
        Input --> |"For learning"| TargetQNetwork["Target QNetwork"]
        TargetQNetwork --> |"Provides learning targets"| Learning["TD Learning"]
        QNetwork --> |"Parameters<br>updated"| Learning
        Learning --> |"Soft update"| TargetQNetwork
    end
```

Title: DQN Architecture and Learning Flow

Sources: [agilerl/algorithms/dqn.py:25-26](), [agilerl/algorithms/dqn.py:177-180](), [agilerl/algorithms/dqn.py:329-348]()

### DDPG (Deep Deterministic Policy Gradient)

DDPG is designed for continuous action spaces, using an actor-critic architecture where the actor directly outputs actions.

#### Key Features:
- Actor network that directly produces actions [agilerl/algorithms/ddpg.py:26-27]()
- Critic network that estimates Q-values [agilerl/algorithms/ddpg.py:28-29]()
- Target networks for both actor and critic [agilerl/algorithms/ddpg.py:291-299]()
- Action noise for exploration (Ornstein-Uhlenbeck or Gaussian) [agilerl/algorithms/ddpg.py:59-70]()

#### Network Architecture:

```mermaid
graph TD
    subgraph "DDPG Architecture"
        Input["Observation"] --> Actor["DeterministicActor<br>(agilerl.networks.actors.DeterministicActor)"]
        Actor --> Action["Action"]
        Input --> Critic["ContinuousQNetwork<br>(agilerl.networks.q_networks.ContinuousQNetwork)"]
        Action --> Critic
        Critic --> QValue["Q-Value"]
        
        Input --> |"For learning"| TargetActor["Target DeterministicActor"]
        TargetActor --> TargetAction["Target Action"]
        Input --> TargetCritic["Target ContinuousQNetwork"]
        TargetAction --> TargetCritic
        TargetCritic --> |"Provides learning targets"| Learning["TD Learning"]
        
        QValue --> |"Actor Loss"| ActorUpdate["Actor Update"]
        Learning --> |"Critic Loss"| CriticUpdate["Critic Update"]
    end
```

Title: DDPG Architecture and Learning Flow

Sources: [agilerl/algorithms/ddpg.py:26-29](), [agilerl/algorithms/ddpg.py:291-299](), [agilerl/algorithms/ddpg.py:377-451]()

### TD3 (Twin Delayed Deep Deterministic Policy Gradient)

TD3 improves upon DDPG by using twin critics to reduce overestimation bias and implementing delayed policy updates.

#### Key Improvements Over DDPG:
1. Twin critics for more conservative value estimates [agilerl/algorithms/td3.py:301-309]()
2. Delayed policy updates (update actor less frequently than critics) [agilerl/algorithms/td3.py:93-94]()
3. Target policy smoothing (adding noise to target actions) [agilerl/algorithms/td3.406-408]()

#### Network Architecture:

```mermaid
graph TD
    subgraph "TD3 Architecture"
        Input["Observation"] --> Actor["DeterministicActor<br>(agilerl.networks.actors.DeterministicActor)"]
        Actor --> Action["Action"]
        Input --> Critic1["ContinuousQNetwork 1<br>(agilerl.networks.q_networks.ContinuousQNetwork)"]
        Input --> Critic2["ContinuousQNetwork 2<br>(agilerl.networks.q_networks.ContinuousQNetwork)"]
        Action --> Critic1
        Action --> Critic2
        Critic1 --> QValue1["Q-Value 1"]
        Critic2 --> QValue2["Q-Value 2"]
        
        Input --> |"For learning"| TargetActor["Target DeterministicActor"]
        TargetActor --> |"+ noise"| TargetAction["Target Action"]
        Input --> TargetCritic1["Target ContinuousQNetwork 1"]
        Input --> TargetCritic2["Target ContinuousQNetwork 2"]
        TargetAction --> TargetCritic1
        TargetAction --> TargetCritic2
        TargetCritic1 --> TargetQ1["Target Q1"]
        TargetCritic2 --> TargetQ2["Target Q2"]
        TargetQ1 --> |"min(Q1,Q2)"| MinQ["Min Target Q"]
        TargetQ2 --> |"min(Q1,Q2)"| MinQ
        
        MinQ --> |"TD target"| TDTarget["TD Target"]
        TDTarget --> CriticLoss["Twin Critics Loss"]
        QValue1 --> CriticLoss
        QValue2 --> CriticLoss
        
        QValue1 --> |"Every policy_freq steps"| ActorLoss["Actor Loss"]
    end
```

Title: TD3 Architecture with Twin Critics and Delayed Updates

Sources: [agilerl/algorithms/td3.py:26-29](), [agilerl/algorithms/td3.py:301-309](), [agilerl/algorithms/td3.py:399-486]()

### Rainbow DQN

Rainbow DQN combines several improvements to DQN:

#### Key Enhancements:
1. Double Q-learning [agilerl/algorithms/dqn_rainbow.py:45]()
2. Prioritized experience replay [agilerl/algorithms/dqn_rainbow.py:67-68]()
3. Dueling networks [agilerl/algorithms/dqn_rainbow.py:24]()
4. Multi-step learning [agilerl/algorithms/dqn_rainbow.py:79-80]()
5. Distributional RL (categorical DQN) [agilerl/algorithms/dqn_rainbow.py:71-76]()
6. Noisy networks for exploration [agilerl/algorithms/dqn_rainbow.py:77-78]()

#### Network Architecture:

```mermaid
graph TD
    subgraph "Rainbow DQN Architecture"
        Input["Observation"] --> Rainbow["RainbowQNetwork<br>(agilerl.networks.q_networks.RainbowQNetwork)"]
        Rainbow --> |"Distributional output"| QDist["Q-Value Distribution<br>(per action)"]
        QDist --> |"Expected value"| Action["Selected Action"]
        
        Input --> |"For learning"| TargetRainbow["Target RainbowQNetwork"]
        TargetRainbow --> |"Distributional targets"| Learning["Distributional TD Learning"]
        Rainbow --> Learning
        Learning --> |"Project distribution"| ProjDist["Projected Distribution"]
        ProjDist --> |"KL divergence"| Loss["Loss"]
    end
```

Title: Rainbow DQN Architecture with Distributional RL

Sources: [agilerl/algorithms/dqn_rainbow.py:24-25](), [agilerl/algorithms/dqn_rainbow.py:275-356]()

### CQN (Conservative Q-Learning)

CQN is an offline reinforcement learning algorithm designed to mitigate overestimation issues in Q-learning when learning from static datasets. It adds a regularization term to the Q-learning objective to encourage conservative Q-value estimates.

#### Key Features:
- Offline learning from a fixed dataset.
- Adds a conservative penalty to the Q-function to prevent overestimation of unseen actions.
- Supports discrete action spaces.
- Can use double Q-learning.

#### Network Architecture:

```mermaid
graph TD
    subgraph "CQN Architecture"
        Input["Observation"] --> QNetwork["QNetwork<br>(agilerl.networks.q_networks.QNetwork)"]
        QNetwork --> QValues["Q-Values<br>(One per action)"]
        QValues --> |"argmax"| Action["Selected Action"]
        
        Input --> |"For learning"| TargetQNetwork["Target QNetwork"]
        TargetQNetwork --> |"Provides learning targets"| Learning["Conservative TD Learning"]
        QNetwork --> |"Parameters<br>updated"| Learning
        Learning --> |"Soft update"| TargetQNetwork
    end
```

Title: CQN Architecture and Learning Flow

Sources: [agilerl/algorithms/cqn.py:24-25](), [agilerl/algorithms/cqn.py:161-164](), [agilerl/algorithms/cqn.py:249-290]()

## Implementation Details

### Common Algorithm Structure

All off-policy algorithms in AgileRL follow a similar implementation structure:

1. Initialize policy and target networks
2. Define exploration strategy
3. Implement `get_action()` method to select actions
4. Implement `learn()` method to update from experiences
5. Implement `soft_update()` method to update target networks

```mermaid
flowchart TD
    subgraph "Off-Policy Algorithm Workflow"
        Init["Initialize Networks<br>and Hyperparameters"]
        GetAction["get_action()<br>Select Action + Exploration"]
        Learn["learn()<br>Update from Experiences"]
        SoftUpdate["soft_update()<br>Update Target Networks"]
        
        Init --> GetAction
        GetAction --> |"Interact with<br>Environment"| Store["Store in<br>Replay Buffer"]
        Store --> |"Sample batch"| Learn
        Learn --> SoftUpdate
        SoftUpdate --> |"Next step"| GetAction
    end
```

Title: Common Workflow of Off-Policy Algorithms in AgileRL

Sources: [agilerl/algorithms/dqn.py:242-357](), [agilerl/algorithms/ddpg.py:291-465](), [agilerl/algorithms/td3.py:346-493](), [agilerl/algorithms/cqn.py:249-290]()

### Learning Process

The off-policy learning process typically follows these steps:

1. Sample a batch of experiences from the replay buffer
2. Compute target values using target networks
3. Compute current value estimates
4. Calculate loss (TD error)
5. Update network parameters
6. Soft update target networks

#### DQN Learning

```python
# DQN learn pseudocode
# 1. Sample batch from replay buffer
# 2. Compute target Q-values using target network
if double:
    # Double Q-learning: Use main network to select actions, target network to evaluate
    next_actions = actor(next_states).argmax(dim=1) 
    target_q = actor_target(next_states).gather(1, next_actions)
else:
    # Standard DQN: Use max Q-value from target network
    target_q = actor_target(next_states).max(dim=1)[0]

# 3. Compute TD targets
td_targets = rewards + gamma * target_q * (1 - dones)

# 4. Compute current Q-values and loss
current_q = actor(states).gather(1, actions)
loss = criterion(current_q, td_targets)

# 5. Update network
optimizer.zero_grad()
loss.backward()
optimizer.step()

# 6. Soft update target network
soft_update(actor, actor_target)
```

Sources: [agilerl/algorithms/dqn.py:329-348]()

#### DDPG/TD3 Learning

```python
# DDPG/TD3 learn pseudocode
# 1. Sample batch from replay buffer
# 2. Get next actions from target actor
next_actions = actor_target(next_states)
if TD3:
    # Add noise to target actions for smoothing
    next_actions = next_actions + noise.clamp(-noise_clip, noise_clip)
    next_actions = next_actions.clamp(min_action, max_action)
    
    # Use minimum of two critics
    q1_next = critic1_target(next_states, next_actions)
    q2_next = critic2_target(next_states, next_actions)
    q_next = torch.min(q1_next, q2_next)
else: # DDPG
    q_next = critic_target(next_states, next_actions)

# 3. Compute TD targets
td_targets = rewards + gamma * q_next * (1 - dones)

# 4. Update critic(s)
current_q1 = critic1(states, actions)
critic1_loss = criterion(current_q1, td_targets)

if TD3:
    current_q2 = critic2(states, actions)
    critic2_loss = criterion(current_q2, td_targets)
    critic_loss = critic1_loss + critic2_loss
else:
    critic_loss = critic1_loss

critic_optimizer.zero_grad()
critic_loss.backward()
critic_optimizer.step()

# 5. Update actor less frequently (TD3) or every step (DDPG)
if TD3 and step % policy_freq == 0 or DDPG:
    # Actor loss is negative of critic value
    actions = actor(states)
    actor_loss = -critic1(states, actions).mean()
    
    actor_optimizer.zero_grad()
    actor_loss.backward()
    actor_optimizer.step()
    
    # Soft update target networks
    soft_update(actor, actor_target)
    soft_update(critic1, critic1_target)
    if TD3:
        soft_update(critic2, critic2_target)
```

Sources: [agilerl/algorithms/ddpg.py:377-451](), [agilerl/algorithms/td3.py:399-486]()

#### CQN Learning

```python
# CQN learn pseudocode
# 1. Sample batch from replay buffer
# 2. Compute target Q-values
with torch.no_grad():
    next_q_values = actor_target(next_states)
    if double:
        next_actions = actor(next_states).argmax(dim=1)
        next_q_values = next_q_values.gather(1, next_actions.unsqueeze(-1))
    else:
        next_q_values = next_q_values.max(dim=1)[0].unsqueeze(-1)
    td_targets = rewards + gamma * next_q_values * (1 - dones)

# 3. Compute current Q-values
current_q_values = actor(states)
current_q = current_q_values.gather(1, actions)

# 4. Calculate conservative Q-loss
# The conservative penalty is applied to the Q-values of actions not taken
# This encourages the Q-function to be lower for out-of-distribution actions
conservative_loss = (current_q_values.logsumexp(dim=1) - current_q_values).mean()

# 5. Compute total loss
loss = F.mse_loss(current_q, td_targets) + alpha * conservative_loss

# 6. Update network
optimizer.zero_grad()
loss.backward()
clip_grad_norm_(actor.parameters(), max_grad_norm)
optimizer.step()

# 7. Soft update target network
polyak_update(actor, actor_target, tau)
```

Sources: [agilerl/algorithms/cqn.py:249-290]()

## Usage and Configuration

### Basic Usage Example

Here's how to initialize and use an off-policy algorithm (DQN in this example):

```python
# Create environment
env = gym.make('CartPole-v1')
observation_space = env.observation_space
action_space = env.action_space

# Create replay buffer
memory = ReplayBuffer(max_size=10000)

# Create DQN agent
agent = DQN(observation_space, action_space)

# Training loop
state, _ = env.reset()
while True:
    # Get action with exploration
    action = agent.get_action(state, epsilon=0.1)
    
    # Take step in environment
    next_state, reward, done, truncated, _ = env.step(action)
    
    # Store transition
    memory.add((state, action, reward, next_state, done))
    
    # Learn from experiences
    if len(memory) >= agent.batch_size:
        experiences = memory.sample(agent.batch_size)
        agent.learn(experiences)
    
    # Update state
    state = next_state
    
    if done or truncated:
        state, _ = env.reset()
```

Sources: [docs/api/algorithms/dqn.rst:29-69]()

### Network Configuration

AgileRL allows for extensive customization of neural network architectures:

```python
# Example network configuration for DDPG
net_config = {
    "encoder_config": {
        "hidden_size": [256, 256]  # Encoder hidden layers
    },
    "head_config": {
        "hidden_size": [128]  # Head hidden layers
    }
}

# Create DDPG agent with custom network config
agent = DDPG(
    observation_space=observation_space,
    action_space=action_space,
    net_config=net_config,
    lr_actor=3e-4,
    lr_critic=1e-3
)
```

Sources: [docs/api/algorithms/ddpg.rst:107-113]()

## Evolutionary Hyperparameter Optimization

A unique feature of AgileRL is its support for evolutionary hyperparameter optimization. This enables automatic tuning of algorithm hyperparameters during training.

### Tournament Selection Process

```mermaid
flowchart TD
    subgraph "Evolutionary HPO"
        Init["Initialize Population<br>with Different Hyperparameters"]
        Eval["Evaluate Agents<br>using test() method"]
        Tournament["Tournament Selection<br>Select Best Agents"]
        Mutate["Mutate Hyperparameters<br>Create New Agents"]
        
        Init --> Eval
        Eval --> Tournament
        Tournament --> Mutate
        Mutate --> |"Next generation"| Eval
    end
```

Title: Evolutionary Hyperparameter Optimization Process

Sources: System Architecture Overview diagrams

## Summary

Off-policy algorithms in AgileRL provide a suite of modern reinforcement learning methods that can be applied to a variety of domains. They share common components like experience replay and target networks, while each algorithm brings specific innovations:

| Algorithm | Action Space | Key Innovations | Best Use Cases |
|-----------|-------------|-----------------|----------------|
| DQN | Discrete | Target networks, Experience replay | Problems with discrete actions |
| Rainbow DQN | Discrete | Distributional RL, Prioritized replay, Dueling networks | Improved performance on discrete action tasks |
| DDPG | Continuous | Actor-critic architecture, Action noise | Continuous control tasks |
| TD3 | Continuous | Twin critics, Delayed policy updates, Target policy smoothing | Stable learning for continuous control |
| CQN | Discrete | Conservative penalty, Offline learning | Learning from static datasets with discrete actions |

All algorithms are designed to work with AgileRL's evolutionary hyperparameter optimization, allowing for automatic tuning of hyperparameters during training.

For more detailed information about training frameworks that use these algorithms, see [LLM Post-Training](#3).

---

# Page: On-Policy Algorithms

# On-Policy Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/cqn.py](agilerl/algorithms/cqn.py)
- [agilerl/algorithms/ddpg.py](agilerl/algorithms/ddpg.py)
- [agilerl/algorithms/dqn.py](agilerl/algorithms/dqn.py)
- [agilerl/algorithms/dqn_rainbow.py](agilerl/algorithms/dqn_rainbow.py)
- [agilerl/algorithms/maddpg.py](agilerl/algorithms/maddpg.py)
- [agilerl/algorithms/matd3.py](agilerl/algorithms/matd3.py)
- [agilerl/algorithms/ppo.py](agilerl/algorithms/ppo.py)
- [agilerl/algorithms/td3.py](agilerl/algorithms/td3.py)
- [agilerl/networks/distributions.py](agilerl/networks/distributions.py)
- [configs/training/ppo/ppo.yaml](configs/training/ppo/ppo.yaml)
- [tests/test_algorithms/test_single_agent/test_dqn.py](tests/test_algorithms/test_single_agent/test_dqn.py)
- [tests/test_algorithms/test_single_agent/test_ilql.py](tests/test_algorithms/test_single_agent/test_ilql.py)
- [tests/test_algorithms/test_single_agent/test_ppo.py](tests/test_algorithms/test_single_agent/test_ppo.py)
- [tests/test_hpo/test_reinit_shared_networks.py](tests/test_hpo/test_reinit_shared_networks.py)
- [tests/test_networks/test_distributions.py](tests/test_networks/test_distributions.py)
- [tests/test_utils/test_utils_evolvable.py](tests/test_utils/test_utils_evolvable.py)

</details>



This document covers on-policy reinforcement learning algorithms available in AgileRL. On-policy algorithms learn from data collected by the current policy and require fresh experience collection for each learning update, unlike off-policy methods that can reuse historical data. For off-policy algorithms like DQN and DDPG, see [Off-Policy Algorithms](#2.1). For multi-agent extensions of these algorithms, see [Multi-Agent Algorithms](#2.3).

## Overview of On-Policy Learning

On-policy algorithms collect experience data using the current policy and immediately use that data for learning updates. This approach ensures that the learning data distribution matches the current policy, but requires more environment interactions compared to off-policy methods that can reuse stored experiences.

AgileRL currently implements Proximal Policy Optimization (PPO) as the primary on-policy algorithm, providing support for both discrete and continuous action spaces across various observation types.

**PPO Algorithm Architecture**

```mermaid
graph TB
    subgraph "PPO Class Structure"
        PPO["PPO(SingleAgentAlgorithm)"]
        SingleAgentAlgorithm["SingleAgentAlgorithm"]
        EvolvableAlgorithm["EvolvableAlgorithm"]
    end

    subgraph "Core Networks"
        StochasticActor["StochasticActor"]
        ValueNetwork["ValueNetwork"]
    end

    subgraph "Key Methods"
        get_action["get_action()"]
        learn["learn()"]
        evaluate_actions["evaluate_actions()"]
        get_action_values["_get_action_and_values()"]
    end

    subgraph "Training Components"
        GAE["GAE Computation"]
        ClippedObjective["Clipped Policy Objective"]
        ValueLoss["Value Function Loss"]
        EntropyBonus["Entropy Regularization"]
    end

    PPO --> StochasticActor
    PPO --> ValueNetwork
    PPO --> get_action
    PPO --> learn
    PPO --> evaluate_actions
    PPO --> get_action_values

    learn --> GAE
    learn --> ClippedObjective
    learn --> ValueLoss
    learn --> EntropyBonus

    SingleAgentAlgorithm --> PPO
    EvolvableAlgorithm --> SingleAgentAlgorithm
```
Sources: [agilerl/algorithms/ppo.py:56-162](), [agilerl/algorithms/core.py:18-20]()

## PPO Implementation

PPO (Proximal Policy Optimization) is implemented in the `PPO` class [agilerl/algorithms/ppo.py:56]() which inherits from `SingleAgentAlgorithm` [agilerl/algorithms/ppo.py:163](). The algorithm uses a clipped objective function to prevent large policy updates while maintaining stable learning.

**Key Components:**

- **Actor Network**: `StochasticActor` for policy representation [agilerl/algorithms/ppo.py:127]()
- **Critic Network**: `ValueNetwork` for value function estimation [agilerl/algorithms/ppo.py:128]()
- **GAE**: Generalized Advantage Estimation for advantage computation [agilerl/algorithms/ppo.py:403-416]()
- **Clipped Objective**: Prevents destructively large policy updates [agilerl/algorithms/ppo.py:451-457]()

```mermaid
graph LR
    subgraph "PPO Training Flow"
        CollectExp["Collect Experience<br/>get_action()"]
        ComputeGAE["Compute GAE<br/>Advantages"]
        MiniBatch["Mini-batch<br/>Updates"]
        PolicyLoss["Policy Loss<br/>(Clipped)"]
        ValueLoss["Value Loss"]
        EntropyLoss["Entropy Loss"]
        UpdateNets["Update Networks"]
    end

    CollectExp --> ComputeGAE
    ComputeGAE --> MiniBatch
    MiniBatch --> PolicyLoss
    MiniBatch --> ValueLoss
    MiniBatch --> EntropyLoss
    PolicyLoss --> UpdateNets
    ValueLoss --> UpdateNets
    EntropyLoss --> UpdateNets
    UpdateNets --> CollectExp
```
Sources: [agilerl/algorithms/ppo.py:364-495]()

### Network Architecture

PPO uses two separate networks that can optionally share encoder parameters:

| Network | Purpose | Output |
|---------|---------|---------|
| `StochasticActor` [agilerl/networks/stochastic_actor.py]() | Policy representation | Action probabilities/distributions |
| `ValueNetwork` [agilerl/networks/value_networks.py]() | State value estimation | State value estimates |

The networks can share encoder parameters when `share_encoders=True` [agilerl/algorithms/ppo.py:153](), improving sample efficiency by leveraging shared feature representations.

```mermaid
graph TB
    subgraph "Shared Encoder Architecture"
        Obs["Observation Input"]
        SharedEnc["Shared Encoder<br/>(EvolvableNetwork)"]
        ActorHead["Actor Head<br/>(Policy Output)"]
        CriticHead["Critic Head<br/>(Value Output)"]

        Obs --> SharedEnc
        SharedEnc --> ActorHead
        SharedEnc --> CriticHead
    end

    subgraph "Separate Architecture"
        Obs2["Observation Input"]
        ActorNet["StochasticActor<br/>(Complete Network)"]
        CriticNet["ValueNetwork<br/>(Complete Network)"]

        Obs2 --> ActorNet
        Obs2 --> CriticNet
    end
```
Sources: [agilerl/algorithms/ppo.py:241-269](), [agilerl/algorithms/ppo.py:262-269]()

### Learning Process

The PPO learning process implements several key algorithmic components:

**1. Experience Collection**
The `get_action()` method [agilerl/algorithms/ppo.py:280]() samples actions from the current policy and returns action, log probability, entropy, and value estimates. For recurrent policies, it also returns hidden states [agilerl/algorithms/ppo.py:52-53]().

**2. GAE Computation**
Generalized Advantage Estimation computes advantage estimates using the formula:
```
A_t = δ_t + (γλ)δ_{t+1} + (γλ)²δ_{t+2} + ...
```
where `δ_t = r_t + γV(s_{t+1}) - V(s_t)` [agilerl/algorithms/ppo.py:403-416]()

**3. Clipped Policy Objective**
The policy loss uses a clipped objective to prevent large updates:
```
L^CLIP(θ) = min(r_t(θ)Â_t, clip(r_t(θ), 1-ε, 1+ε)Â_t)
```
where `r_t(θ) = π_θ(a_t|s_t) / π_{θ_old}(a_t|s_t)` [agilerl/algorithms/ppo.py:451-457]()

Sources: [agilerl/algorithms/ppo.py:374-401](), [agilerl/algorithms/ppo.py:451-457]()

### Key Hyperparameters

| Parameter | Purpose | Default | Location |
|-----------|---------|---------|----------|
| `clip_coef` | Clipping parameter for policy objective | 0.2 | [agilerl/algorithms/ppo.py:102]() |
| `gae_lambda` | GAE lambda parameter | 0.95 | [agilerl/algorithms/ppo.py:99]() |
| `ent_coef` | Entropy regularization coefficient | 0.01 | [agilerl/algorithms/ppo.py:103]() |
| `vf_coef` | Value function loss coefficient | 0.5 | [agilerl/algorithms/ppo.py:104]() |
| `update_epochs` | Number of policy update epochs | 4 | [agilerl/algorithms/ppo.py:108]() |
| `recurrent` | Flag to use hidden states for recurrent policies | False | [agilerl/algorithms/ppo.py:111]() |
| `bptt_sequence_type` | How recurrent rollouts are cut into training sequences | `chunked` | [agilerl/algorithms/ppo.py:118]() |
| `max_seq_len` | Maximum sequence length for truncated BPTT | `None` | [agilerl/algorithms/ppo.py:121]() |

Sources: [agilerl/algorithms/ppo.py:88-122]()

## Rollout Buffers

PPO utilizes a `RolloutBuffer` [agilerl/components/rollout_buffer.py:1]() to store experiences collected during policy rollouts. Unlike replay buffers used in off-policy algorithms, rollout buffers are typically cleared after each policy update.

The `PPO` class initializes a `RolloutBuffer` [agilerl/algorithms/ppo.py:271]() with a specified `num_envs` [agilerl/algorithms/ppo.py:154]() and `rollout_buffer_config` [agilerl/algorithms/ppo.py:155](). This buffer stores observations, actions, rewards, log probabilities, values, and dones for each step of the rollout.

```mermaid
graph TD
    A[Environment Interaction] --> B{PPO.get_action()};
    B --> C[Collect Experience];
    C --> D[RolloutBuffer.add()];
    D --> E{Buffer Full?};
    E -- Yes --> F[PPO.learn()];
    F --> G[RolloutBuffer.clear()];
    E -- No --> A;
```
Sources: [agilerl/algorithms/ppo.py:271](), [agilerl/algorithms/ppo.py:364-495]()

## Recurrent Policies and Backpropagation Through Time (BPTT)

AgileRL's PPO implementation supports recurrent policies, allowing the agent to learn from sequential data by maintaining hidden states. This is enabled by setting the `recurrent` parameter to `True` [agilerl/algorithms/ppo.py:111]().

When `recurrent` is `True`, the `StochasticActor` and `ValueNetwork` are configured to handle hidden states. The `get_action` method [agilerl/algorithms/ppo.py:280]() then returns these hidden states, which are stored in the `RolloutBuffer`.

During learning, Backpropagation Through Time (BPTT) is used to train the recurrent networks. The `bptt_sequence_type` parameter [agilerl/algorithms/ppo.py:118]() controls how sequences are formed for BPTT:
- **`chunked`**: Sequences are divided into fixed-length chunks.
- **`episode`**: Each episode forms a single sequence.

The `max_seq_len` parameter [agilerl/algorithms/ppo.py:121]() can be used to limit the length of sequences for truncated BPTT.

```mermaid
graph TD
    A[Observation] --> B{Recurrent Actor/Critic};
    B --> C[Action, Value, LogProb, HiddenState];
    C --> D[RolloutBuffer.add(HiddenState)];
    D --> E{RolloutBuffer.get_minibatch()};
    E --> F[BPTT Training Step];
    F --> B;
```
Sources: [agilerl/algorithms/ppo.py:111](), [agilerl/algorithms/ppo.py:118](), [agilerl/algorithms/ppo.py:121](), [agilerl/algorithms/ppo.py:280]()

## Action Distributions

The `StochasticActor` network [agilerl/networks/stochastic_actor.py]() in PPO outputs parameters for an action distribution, from which actions are sampled. AgileRL supports different action distributions based on the action space:

- **`Categorical`**: For discrete action spaces [agilerl/networks/distributions.py:10-11]().
- **`DiagGaussian`**: For continuous action spaces [agilerl/networks/distributions.py:13-14]().

The `StochasticActor` class handles the creation of the appropriate distribution based on the `action_space` provided during initialization. The `action_std_init` parameter [agilerl/algorithms/ppo.py:101]() in PPO controls the initial standard deviation for continuous action distributions.

```mermaid
graph TD
    A[StochasticActor Output] --> B{Action Space Type?};
    B -- Discrete --> C[Categorical Distribution];
    B -- Continuous --> D[Diagonal Gaussian Distribution];
    C --> E[Sample Action];
    D --> E;
    E --> F[Log Probability, Entropy];
```
Sources: [agilerl/networks/stochastic_actor.py](), [agilerl/networks/distributions.py:10-14](), [agilerl/algorithms/ppo.py:101]()

## On-Policy vs Off-Policy Training

The key architectural difference between on-policy and off-policy algorithms in AgileRL lies in their data collection and usage patterns:

**On-Policy Training Flow**

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Agent as "PPO Agent"
    participant Buffer as "RolloutBuffer<br/>(Temporary)"

    loop "Training Episode"
        Agent->>Env: "get_action(obs)"
        Env->>Agent: "next_obs, reward, done"
        Agent->>Buffer: "Store experience"

        Note over Buffer: "Collect full episodes or fixed steps"

        Agent->>Buffer: "learn(experiences)"
        Buffer->>Agent: "Fresh experiences only"

        Note over Buffer: "Clear buffer after use"
    end
```

**Key Differences:**

| Aspect | On-Policy (PPO) | Off-Policy (DQN/DDPG) |
|--------|-----------------|----------------------|
| Experience Usage | Fresh data only | Reuse stored experiences |
| Replay Buffer | Temporary `RolloutBuffer` [agilerl/components/rollout_buffer.py:1]() | Persistent `ReplayBuffer` [agilerl/components/data.py:1]() |
| Sample Efficiency | Lower | Higher |
| Policy-Data Match | Guaranteed | May diverge |
| Training Frequency | After episode/rollout collection | Every step |

Sources: [agilerl/algorithms/ppo.py:364-495](), [agilerl/training/train_on_policy.py](), [agilerl/algorithms/dqn.py:152](), [agilerl/algorithms/ddpg.py:126]()

## Network Registration and Evolution

PPO registers its networks for evolutionary hyperparameter optimization through the `NetworkGroup` system:

```python
# Actor network (policy=True for mutation targeting)
self.register_network_group(NetworkGroup(eval=self.actor, policy=True))

# Critic network
self.register_network_group(NetworkGroup(eval=self.critic))
```
[agilerl/algorithms/ppo.py:258-261]()

The `share_encoder_parameters()` method [agilerl/utils/algo_utils.py:43]() is registered as a mutation hook to maintain parameter sharing after evolutionary mutations when `share_encoders=True` [agilerl/algorithms/ppo.py:248-249](). This ensures that if the shared encoder is mutated, both the actor and critic networks reflect these changes.
Sources: [agilerl/algorithms/ppo.py:258-261](), [agilerl/algorithms/ppo.py:248-249]()

---

# Page: Multi-Agent Algorithms

# Multi-Agent Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/ippo.py](agilerl/algorithms/ippo.py)
- [agilerl/training/train_multi_agent_off_policy.py](agilerl/training/train_multi_agent_off_policy.py)
- [agilerl/training/train_multi_agent_on_policy.py](agilerl/training/train_multi_agent_on_policy.py)
- [docs/api/algorithms/maddpg.rst](docs/api/algorithms/maddpg.rst)
- [docs/api/algorithms/matd3.rst](docs/api/algorithms/matd3.rst)
- [docs/multi_agent_training/index.rst](docs/multi_agent_training/index.rst)
- [tests/test_algorithms/test_multi_agent/test_ippo.py](tests/test_algorithms/test_multi_agent/test_ippo.py)
- [tests/test_algorithms/test_multi_agent/test_maddpg.py](tests/test_algorithms/test_multi_agent/test_maddpg.py)
- [tests/test_components/test_sampler.py](tests/test_components/test_sampler.py)
- [tests/test_modules/test_lstm.py](tests/test_modules/test_lstm.py)
- [tests/test_train/test_train.py](tests/test_train/test_train.py)

</details>



This document covers the multi-agent reinforcement learning algorithms available in AgileRL, their architecture, and their integration with the evolutionary hyperparameter optimization system. These algorithms enable training multiple agents in shared environments for both cooperative and competitive scenarios.

For single-agent RL algorithms, see [Off-Policy Algorithms](2.1.md), [On-Policy Algorithms](2.2.md), and [Offline Algorithms](2.4.md). For multi-agent training orchestration, see [Multi-Agent and Offline Training](4.3.md).

## Overview

AgileRL provides three multi-agent algorithms that extend single-agent methods to multi-agent settings:

| Algorithm | Base Method | Action Spaces | Key Features |
|-----------|-------------|---------------|--------------|
| MADDPG | DDPG | Continuous, Discrete (via Gumbel-Softmax) | Centralized critic, decentralized actors |
| MATD3 | TD3 | Continuous, Discrete (via Gumbel-Softmax) | Twin critics, delayed policy updates |
| IPPO | PPO | Continuous, Discrete, MultiDiscrete, MultiBinary | Independent learning, homogeneous agent support |

### Multi-Agent Algorithm Architecture

```mermaid
graph TB
    subgraph "Multi-Agent RL Base"
        MARL["MultiAgentAlgorithm"]
        MARL --> EVOLVABLE["EvolvableAlgorithm"]
    end

    subgraph "Algorithm Implementations"
        MADDPG["MADDPG"]
        MATD3["MATD3"]
        IPPO["IPPO"]
    end

    subgraph "Network Components"
        ACTORS["DeterministicActor[] / StochasticActor[]"]
        CRITICS["ContinuousQNetwork[] / ValueNetwork[]"]
        ACTOR_TARGETS["Actor Targets"]
        CRITIC_TARGETS["Critic Targets"]
    end

    subgraph "Multi-Agent Infrastructure"
        MA_REPLAY["MultiAgentReplayBuffer"]
        AGENT_MASKING["Agent Masking"]
        HOMO_AGENTS["Homogeneous Agent Support"]
    end

    MARL --> MADDPG
    MARL --> MATD3
    MARL --> IPPO

    MADDPG --> ACTORS
    MADDPG --> CRITICS
    MATD3 --> ACTORS
    MATD3 --> CRITICS
    IPPO --> ACTORS
    IPPO --> CRITICS

    MADDPG --> MA_REPLAY
    MATD3 --> MA_REPLAY
    IPPO --> AGENT_MASKING
    IPPO --> HOMO_AGENTS
```

Sources: [agilerl/algorithms/ippo.py:59-119](), [agilerl/algorithms/maddpg.py:37-142](), [agilerl/algorithms/matd3.py:36-145]()

## MADDPG (Multi-Agent Deep Deterministic Policy Gradient)

`MADDPG` [agilerl/algorithms/maddpg.py:37-142]() extends DDPG to multi-agent environments using a centralized critic and decentralized actors architecture. Each agent has its own actor network but critics observe the global state and all agents' actions.

### Architecture Components

```mermaid
graph LR
    subgraph "Agent Networks"
        A1["DeterministicActor_0"]
        A2["DeterministicActor_1"]
        A3["DeterministicActor_N"]

        C1["ContinuousQNetwork_0"]
        C2["ContinuousQNetwork_1"]
        C3["ContinuousQNetwork_N"]
    end

    subgraph "Target Networks"
        AT1["actor_targets[0]"]
        AT2["actor_targets[1]"]
        AT3["actor_targets[N]"]

        CT1["critic_targets[0]"]
        CT2["critic_targets[1]"]
        CT3["critic_targets[N]"]
    end

    subgraph "Optimizers"
        AO["actor_optimizers"]
        CO["critic_optimizers"]
    end

    A1 --> AT1
    A2 --> AT2
    A3 --> AT3
    C1 --> CT1
    C2 --> CT2
    C3 --> CT3

    AO --> A1
    AO --> A2
    AO --> A3
    CO --> C1
    CO --> C2
    CO --> C3
```

Sources: [agilerl/algorithms/maddpg.py:96-100](), [agilerl/algorithms/maddpg.py:333-349]()

### Key Features

**Centralized Critic Architecture**: Critics use concatenated observations and actions from all agents to estimate Q-values, enabling better coordination.
The `MADDPG` class initializes actor and critic networks for each agent. The critic networks are `ContinuousQNetwork` instances [agilerl/networks/q_networks.py]() that take a concatenated observation and action space as input [tests/test_algorithms/test_multi_agent/test_maddpg.py:30]().

**Gumbel-Softmax for Discrete Actions**: Enables gradient-based learning in discrete action spaces through continuous relaxation. If the action space is discrete, the `output_activation` of the actor network is automatically set to `GumbelSoftmax` [docs/api/algorithms/maddpg.rst:26-33]().

**Action Noise**: Supports both Ornstein-Uhlenbeck and Gaussian noise for exploration in continuous action spaces. The `get_action` method [agilerl/algorithms/maddpg.py:510-535]() applies this noise.

Sources: [agilerl/algorithms/maddpg.py:324-331](), [agilerl/algorithms/maddpg.py:510-535](), [docs/api/algorithms/maddpg.rst:26-33](), [tests/test_algorithms/test_multi_agent/test_maddpg.py:30]()

## MATD3 (Multi-Agent Twin Delayed Deep Deterministic Policy Gradient)

`MATD3` [agilerl/algorithms/matd3.py:36-145]() extends MADDPG with twin critic networks and delayed policy updates to reduce overestimation bias, following the TD3 improvements to DDPG.

### Twin Critic Architecture

```mermaid
graph TB
    subgraph "Actor Networks"
        ACTORS_M["actors[]"]
        ACTOR_TARGETS_M["actor_targets[]"]
    end

    subgraph "Twin Critic Networks"
        CRITICS_1["critics_1[]"]
        CRITICS_2["critics_2[]"]
        CRITIC_TARGETS_1["critic_targets_1[]"]
        CRITIC_TARGETS_2["critic_targets_2[]"]
    end

    subgraph "Optimizers"
        ACTOR_OPT["actor_optimizers"]
        CRITIC_1_OPT["critic_1_optimizers"]
        CRITIC_2_OPT["critic_2_optimizers"]
    end

    ACTORS_M --> ACTOR_TARGETS_M
    CRITICS_1 --> CRITIC_TARGETS_1
    CRITICS_2 --> CRITIC_TARGETS_2

    ACTOR_OPT --> ACTORS_M
    CRITIC_1_OPT --> CRITICS_1
    CRITIC_2_OPT --> CRITICS_2
```

Sources: [agilerl/algorithms/matd3.py:97-102](), [agilerl/algorithms/matd3.py:344-349]()

### Delayed Policy Updates

`MATD3` implements delayed policy updates using per-agent learn counters [agilerl/algorithms/matd3.py:180]():

```python
self.learn_counter = {agent: 0 for agent in self.agent_ids}
# Policy updated every policy_freq critic updates
```

The twin critics use the minimum Q-value for target computation to reduce overestimation bias [agilerl/algorithms/matd3.py:485-489]().

Sources: [agilerl/algorithms/matd3.py:180](), [agilerl/algorithms/matd3.py:485-489]()

## IPPO (Independent Proximal Policy Optimization)

`IPPO` [agilerl/algorithms/ippo.py:59-119]() extends PPO to multi-agent settings using independent learning, where each agent estimates its local value function. It's particularly effective for environments with many homogeneous agents.

### Homogeneous Agent Support

`IPPO` efficiently handles environments with large numbers of identical agents by sharing networks. Agents with the same prefix (e.g., "bob_0", "bob_1") are considered homogeneous and can share actor and critic networks. This is determined by parsing agent IDs in the format `<group_id>_<agent_idx>` [docs/multi_agent_training/index.rst:30-34]().

```python
# Agents with same prefix share networks
agent_ids = ["bob_0", "bob_1", "fred_0"]
# "bob_0" and "bob_1" share actor/critic networks
```

This enables fast exploration through shared experience collection across homogeneous agents. The `IPPO` class uses `ModuleDict` [agilerl/modules/module_dict.py]() to manage potentially shared actor and critic networks for different agent groups.

Sources: [docs/multi_agent_training/index.rst:30-34](), [agilerl/algorithms/ippo.py:123-124]()

## Agent Masking

All multi-agent algorithms support agent masking for environments where agents act at different timesteps. Environment-defined actions are provided via the `info` dictionary [docs/api/algorithms/maddpg.rst:40-67]():

```python
info = {
    'agent_0': {'env_defined_actions': None},
    'agent_1': {'env_defined_actions': np.array([0.5, 0.5])}
}
```

The algorithms automatically handle masked agents by using provided actions instead of computing new ones. The `apply_env_defined_actions` utility function [agilerl/utils/algo_utils.py:41]() is used to integrate these actions.

Sources: [agilerl/algorithms/maddpg.py:387-403](), [docs/api/algorithms/maddpg.rst:40-67](), [agilerl/utils/algo_utils.py:41]()

## Multi-Agent Training Integration

### Training Flow

```mermaid
graph TD
    subgraph "Environment Interaction"
        ENV_RESET["env.reset()"]
        GET_ACTION["agent.get_action()"]
        ENV_STEP["env.step()"]
        PROCESS_INFO["process_infos()"]
    end

    subgraph "Experience Management"
        SAVE_EXP["memory.add()"]
        SAMPLE_EXP["memory.sample()"]
    end

    subgraph "Learning"
        AGENT_LEARN["agent.learn()"]
        SOFT_UPDATE["soft_update()"]
        RESET_NOISE["reset_action_noise()"]
    end

    subgraph "Evolutionary HPO"
        TOURNAMENT["TournamentSelection"]
        MUTATION["Mutations"]
        POPULATION["Population Management"]
    end

    ENV_RESET --> GET_ACTION
    GET_ACTION --> PROCESS_INFO
    PROCESS_INFO --> ENV_STEP
    ENV_STEP --> SAVE_EXP
    SAVE_EXP --> SAMPLE_EXP
    SAMPLE_EXP --> AGENT_LEARN
    AGENT_LEARN --> SOFT_UPDATE
    SOFT_UPDATE --> RESET_NOISE

    AGENT_LEARN --> TOURNAMENT
    TOURNAMENT --> MUTATION
    MUTATION --> POPULATION
```

Sources: [agilerl/training/train_multi_agent_off_policy.py:1-164](), [agilerl/training/train_multi_agent_on_policy.py:1-161](), [docs/api/algorithms/maddpg.rst:106-146](), [docs/api/algorithms/matd3.rst:111-147]()

### Multi-Agent Replay Buffer

Off-policy multi-agent algorithms (`MADDPG`, `MATD3`) use a `ReplayBuffer` [agilerl/components/replay_buffer.py]() for experience storage. The `MultiAgentTransition` [agilerl/components/data.py]() class is used to structure experiences from multi-agent environments.

```python
from agilerl.components.data import MultiAgentTransition
from agilerl.components.replay_buffer import ReplayBuffer

memory = ReplayBuffer(max_size=1_000_000, device=device)

# ... inside training loop ...
transition = MultiAgentTransition(
    obs=obs, action=raw_action, reward=reward,
    next_obs=next_obs, done=termination,
)
transition = transition.to_tensordict()
transition.batch_size = [num_envs]
memory.add(transition)
```

The buffer handles agent-specific data storage and sampling for centralized training. The `Sampler` class [agilerl/components/sampler.py:18-20]() is used to sample experiences from the replay buffer.

Sources: [agilerl/components/replay_buffer.py](), [agilerl/components/data.py](), [agilerl/components/sampler.py:18-20](), [docs/api/algorithms/maddpg.rst:90-91](), [docs/api/algorithms/maddpg.rst:122-128]()

## Network Configuration

Multi-agent algorithms support flexible network architectures through the `net_config` parameter. This can be a single configuration for all agents, or a nested dictionary for individual agents or groups of homogeneous agents [docs/multi_agent_training/index.rst:57-63]().

### Individual Agent Configuration

```yaml
bob_0:
    latent_dim: 32
    encoder_config:
        hidden_size: [32]
        activation: ReLU
    head_config:
        hidden_size: [32]
bob_1:
    latent_dim: 32
    encoder_config:
        hidden_size: [64, 64]
        activation: ReLU
    head_config:
        hidden_size: [32]
```

### Homogeneous Agent Group Configuration

```yaml
bob:
    latent_dim: 32
    encoder_config:
        hidden_size: [32]
        activation: ReLU
    head_config:
        hidden_size: [32]
fred:
    latent_dim: 32
    encoder_config:
        hidden_size: [64, 64]
        activation: ReLU
    head_config:
        hidden_size: [32]
```

### Single Configuration for All Agents

```yaml
latent_dim: 32
encoder_config:
    hidden_size: [32]
    activation: ReLU
head_config:
    hidden_size: [32]
```

Sources: [docs/multi_agent_training/index.rst:57-157]()

## Evolutionary Hyperparameter Optimization

Multi-agent algorithms integrate with AgileRL's evolutionary HPO system through:

- **Population-based training**: Multiple agent instances with different hyperparameters. The `Population` class [agilerl/population.py]() manages these agents.
- **Tournament selection**: Best-performing agents survive to the next generation, implemented by `TournamentSelection` [agilerl/hpo/tournament.py]() or `MultiFrequencySelection` [agilerl/hpo/multi_frequency.py]().
- **Mutation operators**: Architecture, parameter, and RL hyperparameter mutations, handled by the `Mutations` class [agilerl/hpo/mutation.py]().
- **Shared experience**: Population members can share a replay buffer for efficient exploration, as seen in the `train_multi_agent_off_policy` function [agilerl/training/train_multi_agent_off_policy.py:51]().

The evolutionary system operates at the population level while individual agents learn from shared experiences.

Sources: [agilerl/population.py](), [agilerl/hpo/tournament.py](), [agilerl/hpo/multi_frequency.py](), [agilerl/hpo/mutation.py](), [agilerl/training/train_multi_agent_off_policy.py:51]()

---

# Page: Offline Algorithms

# Offline Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/bc_lm.py](agilerl/algorithms/bc_lm.py)
- [agilerl/algorithms/ilql.py](agilerl/algorithms/ilql.py)
- [agilerl/data/__init__.py](agilerl/data/__init__.py)
- [agilerl/data/language_environment.py](agilerl/data/language_environment.py)
- [agilerl/data/rl_data.py](agilerl/data/rl_data.py)
- [agilerl/data/tokenizer.py](agilerl/data/tokenizer.py)
- [agilerl/data/torch_datasets.py](agilerl/data/torch_datasets.py)
- [agilerl/training/train_bandits.py](agilerl/training/train_bandits.py)
- [agilerl/training/train_off_policy.py](agilerl/training/train_off_policy.py)
- [agilerl/training/train_offline.py](agilerl/training/train_offline.py)
- [agilerl/training/train_on_policy.py](agilerl/training/train_on_policy.py)
- [agilerl/utils/ilql_utils.py](agilerl/utils/ilql_utils.py)
- [agilerl/utils/log_utils.py](agilerl/utils/log_utils.py)
- [agilerl/utils/sampling_utils.py](agilerl/utils/sampling_utils.py)
- [docs/api/algorithms/ilql.rst](docs/api/algorithms/ilql.rst)
- [tests/test_utils/test_ilql_utils.py](tests/test_utils/test_ilql_utils.py)

</details>



Offline reinforcement learning (RL) algorithms learn policies exclusively from static datasets of previously collected interactions, without requiring active environment interaction during training. This approach is particularly valuable for real-world applications like healthcare, robotics, and education, where live exploration can be expensive, dangerous, or impractical.

Unlike online algorithms (see [Off-Policy Algorithms](2.1) and [On-Policy Algorithms](2.2)), offline algorithms must address the challenge of distribution shift when learning from fixed datasets. AgileRL implements offline reinforcement learning through Conservative Q-Learning techniques, specifically the Conservative Q-Network (CQN) algorithm that applies conservative Q-learning principles to DQN, and also supports Implicit Language Q-Learning (ILQL) and Behavioral Cloning for Language Models (BC-LM) for language-based offline RL.

## Offline RL Algorithm Overview

Offline RL algorithms in AgileRL are designed to effectively learn from pre-collected datasets without the need for further environment interaction during training. These algorithms include specialized techniques to handle the distribution shift and extrapolation errors that often occur in offline settings.

```mermaid
graph LR
    subgraph "Offline RL Framework"
        Dataset["Static Dataset (HDF5, Minari, RL_Dataset)"]
        ReplayBuffer["ReplayBuffer"]
        train_offline["train_offline()"]
        create_population["create_population()"]
        TournamentSelection["TournamentSelection"]
        Mutations["Mutations"]
        
        Dataset -->|"Load Data"| ReplayBuffer
        ReplayBuffer -->|"Sample Experiences"| train_offline
        create_population -->|"CQN/ILQL/BC-LM Agents"| train_offline
        train_offline -->|"Evaluate"| TournamentSelection
        TournamentSelection -->|"Select"| Mutations
        Mutations -->|"Evolve"| create_population
    end
    
    subgraph "Offline Algorithms"
        CQN["CQN (Conservative Q-Network)"]
        ILQL["ILQL (Implicit Language Q-Learning)"]
        BC_LM["BC-LM (Behavioral Cloning for LMs)"]
        QNetwork["QNetwork"]
        EvolvableGPT["EvolvableGPT"]
        cql_loss["CQL Loss"]
        ilql_loss["ILQL Loss"]
        awac_loss["AWAC Loss"]
        
        CQN -->|"Extends"| QNetwork
        CQN -->|"Adds"| cql_loss
        ILQL -->|"Uses"| EvolvableGPT
        ILQL -->|"Adds"| ilql_loss
        BC_LM -->|"Uses"| EvolvableGPT
        BC_LM -->|"Adds"| awac_loss
        
        CQN -->|"Used by"| create_population
        ILQL -->|"Used by"| create_population
        BC_LM -->|"Used by"| create_population
    end
```

Sources:
- [agilerl/training/train_offline.py]()
- [agilerl/algorithms/cqn.py]()
- [agilerl/algorithms/ilql.py]()
- [agilerl/algorithms/bc_lm.py]()

## Conservative Q-Network (CQN)

Conservative Q-Network implements Conservative Q-Learning principles for offline RL by extending the standard DQN algorithm. CQN addresses the distributional shift problem by adding a conservative regularization term that prevents overestimation of Q-values for out-of-distribution actions.

### CQN Algorithm Details

```mermaid
graph TD
    subgraph "CQN Architecture"
        actor["self.actor (QNetwork)"]
        actor_target["self.actor_target (QNetwork)"]
        optimizer["self.optimizer (OptimizerWrapper)"]
        criterion["self.criterion (MSELoss)"]
        
        actor -->|"Forward Pass"| q_a_s["Q-values for all actions"]
        q_a_s -->|"Gather"| q_eval["Q-values for taken actions"]
        q_a_s -->|"LogSumExp"| cql1_loss["CQL Loss Term"]
        
        actor_target -->|"Target Q-values"| q_target["Target Q-values"]
        q_eval -->|"MSE Loss"| loss["Standard Q-loss"]
        cql1_loss -->|"Add"| loss
        loss -->|"Combined Loss"| q1_loss["Final CQN Loss"]
        
        q1_loss -->|"Backward"| optimizer
    end
```

The key innovation in CQN is the conservative loss term calculated as:

```python
cql1_loss = torch.logsumexp(q_a_s, dim=1).mean() - q_a_s.mean()
q1_loss = cql1_loss + 0.5 * loss
```
[agilerl/algorithms/cqn.py:246-248]()

This term penalizes high Q-values for actions not present in the dataset, encouraging conservative estimates.

### CQN Class Structure

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| `self.actor` | Main Q-network | `QNetwork` instance |
| `self.actor_target` | Target Q-network | `QNetwork` instance for stable learning |
| `self.optimizer` | Network optimizer | `OptimizerWrapper` with Adam |
| `self.double` | Double Q-learning flag | Boolean for DDQN variant |
| `get_action()` | Action selection | Epsilon-greedy with action masking |
| `learn()` | Learning update | CQL loss + standard Q-learning |
| `soft_update()` | Target network update | Polyak averaging |

Sources:
- [agilerl/algorithms/cqn.py:21-320]()

## Implicit Language Q-Learning (ILQL)

ILQL is an algorithm designed for fine-tuning large language models (LLMs) using reinforcement learning from human feedback (RLHF) in an offline setting. It extends Implicit Q-learning to language models.

### ILQL Algorithm Details

ILQL uses a GPT-like architecture (`EvolvableGPT`) and introduces several Q-networks and a value network to learn from a static dataset of language interactions. The core idea is to learn Q-values for tokens and use them to guide the language model's generation.

```mermaid
graph TD
    subgraph "ILQL Architecture"
        LM["self.model (EvolvableGPT)"]
        Q1["self.q1 (EvolvableMLP)"]
        Q2["self.q2 (EvolvableMLP)"]
        V["self.v (EvolvableMLP)"]
        Q1_target["self.q1_target (EvolvableMLP)"]
        Q2_target["self.q2_target (EvolvableMLP)"]
        V_target["self.v_target (EvolvableMLP)"]
        
        LM -->|"Embeddings"| Q1
        LM -->|"Embeddings"| Q2
        LM -->|"Embeddings"| V
        
        Q1 -->|"Q-values"| ILQL_Loss["ILQL Loss"]
        Q2 -->|"Q-values"| ILQL_Loss
        V -->|"Value"| ILQL_Loss
        Q1_target -->|"Target Q-values"| ILQL_Loss
        Q2_target -->|"Target Q-values"| ILQL_Loss
        V_target -->|"Target Value"| ILQL_Loss
        
        ILQL_Loss -->|"Backward"| Optimizer["self.optimizer"]
    end
```

The `ILQL.learn()` method computes several loss components:
- **Value Loss**: `F.mse_loss(v, target_v)` [agilerl/algorithms/ilql.py:609]()
- **Q-Loss**: `F.mse_loss(q1, target_q)` and `F.mse_loss(q2, target_q)` [agilerl/algorithms/ilql.py:610-611]()
- **Policy Loss (AWAC Loss)**: `self.awac_loss(tokens, attn_mask, logits, w)` [agilerl/algorithms/ilql.py:612]()
- **CQL Loss (optional)**: `cql_loss = torch.logsumexp(q_values, dim=-1).mean() - q_values.mean()` [agilerl/algorithms/ilql.py:613]()

These losses are combined to update the networks. The `awac_loss` [agilerl/algorithms/ilql.py:509-516]() is a weighted cross-entropy loss that encourages the policy to mimic actions with high Q-values.

### ILQL Class Structure

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| `self.model` | Language Model | `EvolvableGPT` instance [agilerl/algorithms/ilql.py:176]() |
| `self.q1`, `self.q2` | Q-networks | `EvolvableMLP` instances [agilerl/algorithms/ilql.py:186-187]() |
| `self.v` | Value network | `EvolvableMLP` instance [agilerl/algorithms/ilql.py:188]() |
| `self.q1_target`, `self.q2_target`, `self.v_target` | Target networks | Copies of main networks for stability [agilerl/algorithms/ilql.py:190-192]() |
| `self.optimizer` | Network optimizer | `AdamW` optimizer [agilerl/algorithms/ilql.py:200]() |
| `learn()` | Learning update | Computes and applies ILQL, AWAC, and optional CQL losses [agilerl/algorithms/ilql.py:520-620]() |
| `get_action()` | Token generation | Samples tokens based on Q-values and policy logits [agilerl/algorithms/ilql.py:622-689]() |
| `soft_update()` | Target network update | Polyak averaging [agilerl/algorithms/ilql.py:691-696]() |

Sources:
- [agilerl/algorithms/ilql.py:42-696]()
- [docs/api/algorithms/ilql.rst]()

## Behavioral Cloning for Language Models (BC-LM)

BC-LM is a simpler offline algorithm for language models that focuses on behavioral cloning. It trains a language model to mimic the actions (token generation) observed in a given dataset.

### BC-LM Algorithm Details

BC-LM uses an `EvolvableGPT` model and trains it using a weighted cross-entropy loss, similar to the AWAC loss used in ILQL. The weights can be used to emphasize certain tokens or actions in the dataset.

```mermaid
graph TD
    subgraph "BC-LM Architecture"
        LM["self.model (EvolvableGPT)"]
        
        LM -->|"Forward Pass"| Logits["Logits for next token"]
        Logits -->|"AWAC Loss"| BC_LM_Loss["BC-LM Loss"]
        
        BC_LM_Loss -->|"Backward"| Optimizer["self.optimizer"]
    end
```

The `BC_LM.awac_loss()` method [agilerl/algorithms/bc_lm.py:133-147]() computes the weighted cross-entropy loss:
```python
losses = F.cross_entropy(
    logits[:, :-1, :].reshape(-1, logits.shape[-1]),
    tokens[:, 1:].reshape(-1),
    reduction="none",
)
losses = losses.reshape(tokens.shape[0], tokens.shape[1] - 1)
return (losses * w[:, :-1] * attn_mask[:, 1:]).sum() / attn_mask[:, 1:].sum()
```
[agilerl/algorithms/bc_lm.py:141-147]()

The `get_weights()` method [agilerl/algorithms/bc_lm.py:117-131]() assigns weights to tokens, allowing for differential learning based on whether a token is part of an action or a state.

### BC-LM Class Structure

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| `self.model` | Language Model | `EvolvableGPT` instance [agilerl/algorithms/bc_lm.py:53]() |
| `self.dataset` | Language dataset | `RL_Dataset` instance [agilerl/algorithms/bc_lm.py:48]() |
| `forward()` | Forward pass | Computes logits and past key-values [agilerl/algorithms/bc_lm.py:72-114]() |
| `get_weights()` | Weight calculation | Assigns weights to tokens based on `transition_weight` [agilerl/algorithms/bc_lm.py:117-131]() |
| `awac_loss()` | Loss computation | Weighted cross-entropy loss [agilerl/algorithms/bc_lm.py:133-147]() |
| `get_loss()` | Main loss function | Prepares inputs and calls `awac_loss` [agilerl/algorithms/bc_lm.py:149-162]() |
| `get_action()` | Token generation | Samples tokens from the model's logits [agilerl/algorithms/bc_lm.py:194-220]() |

Sources:
- [agilerl/algorithms/bc_lm.py:38-220]()

## Dataset Plumbing for Language-Based RL

For ILQL and BC-LM, AgileRL uses specialized data structures and utilities to handle language-based datasets.

### `RL_Dataset` and `DataPoint`

The `RL_Dataset` [agilerl/data/rl_data.py:175-193]() is an abstract base class for language datasets, requiring implementation of an iterator over `DataPoint` objects.
A `DataPoint` [agilerl/data/rl_data.py:53-65]() encapsulates a single interaction sequence, including:
- `raw_str`: The original string.
- `tokens`: Tokenized representation.
- `state_idxs`, `action_idxs`: Indices marking states and actions within the token sequence.
- `rewards`: Rewards associated with actions.
- `terminals`: Terminal flags.
- `utterance_state_idxs`, `utterance_action_idxs`, `utterance_rewards`, `utterance_terminals`: Similar indices and values for utterances.
- `meta`: Optional metadata.

The `DataPoint.from_obs()` method [agilerl/data/rl_data.py:94-164]() converts a `Language_Observation` into a `DataPoint`, tokenizing the sequence and assigning rewards based on a `TokenReward` strategy.

### `Language_Environment` and `Language_Observation`

These abstract base classes define the interface for language-based environments and observations:
- `Language_Environment` [agilerl/data/language_environment.py:27-37]() provides `step()`, `reset()`, and `is_terminal()` methods.
- `Language_Observation` [agilerl/data/language_environment.py:12-25]() defines `to_sequence()` to convert an observation into a list of (string, reward) tuples and a terminal flag, and `metadata()` for additional information.

### `Tokenizer`

The `Tokenizer` [agilerl/data/tokenizer.py:8-57]() abstract base class provides methods for encoding and decoding strings to/from token IDs, managing special tokens (e.g., `pad_token_id`, `eos_token_id`, `eoa_token_id`), and accessing the vocabulary.

### Data Flow for Language-Based Offline RL

```mermaid
graph TD
    UserDataset["Raw Language Data"]
    Language_Environment["Language_Environment (e.g., QA, Storytelling)"]
    Policy["Policy (e.g., Human, Expert)"]
    interact_environment["interact_environment()"]
    Language_Observation["Language_Observation"]
    Tokenizer["Tokenizer"]
    TokenReward["TokenReward (e.g., ConstantTokenReward)"]
    DataPoint_from_obs["DataPoint.from_obs()"]
    DataPoint["DataPoint"]
    RL_Dataset["RL_Dataset (Collection of DataPoints)"]
    DataLoader["DataLoader"]
    ILQL_BC_LM_Learn["ILQL/BC-LM.learn()"]
    
    UserDataset -->|"Used to define"| Language_Environment
    Language_Environment -- "Interactions" --> interact_environment
    Policy -- "Actions" --> interact_environment
    interact_environment -->|"Generates"| Language_Observation
    Language_Observation -->|"Processed by"| DataPoint_from_obs
    Tokenizer --> DataPoint_from_obs
    TokenReward --> DataPoint_from_obs
    DataPoint_from_obs --> DataPoint
    DataPoint -->|"Collected into"| RL_Dataset
    RL_Dataset -->|"Batched by"| DataLoader
    DataLoader -->|"Input to"| ILQL_BC_LM_Learn
```

Sources:
- [agilerl/data/rl_data.py]()
- [agilerl/data/language_environment.py]()
- [agilerl/data/tokenizer.py]()
- [agilerl/algorithms/ilql.py:99]()
- [agilerl/algorithms/bc_lm.py:48]()

## Offline Training Framework

AgileRL's offline training framework leverages evolutionary hyperparameter optimization for training on static datasets. The framework integrates with AgileRL's population-based training approach:

### Training Workflow

```mermaid
flowchart TD
    subgraph "train_offline Function Flow"
        dataset_input["Dataset Input (HDF5, Minari, RL_Dataset)"]
        create_population["create_population()"]
        ReplayBuffer["ReplayBuffer.add()"]
        sample_experiences["memory.sample()"]
        agent_learn["agent.learn()"]
        tournament_select["tournament.select()"]
        mutations_mutate["mutations.mutate()"]
        
        dataset_input -->|"Load transitions"| ReplayBuffer
        create_population -->|"CQN/ILQL/BC-LM agents"| agent_learn
        ReplayBuffer -->|"Sample batch"| sample_experiences
        sample_experiences -->|"Experiences"| agent_learn
        agent_learn -->|"Every evo_steps"| tournament_select
        tournament_select -->|"Select parents"| mutations_mutate
        mutations_mutate -->|"New population"| agent_learn
    end
    
    subgraph "Algorithm Integration"
        CQN_class["CQN"]
        ILQL_class["ILQL"]
        BC_LM_class["BC_LM"]
        
        CQN_class -->|"Implements learn()"| agent_learn
        ILQL_class -->|"Implements learn()"| agent_learn
        BC_LM_class -->|"Implements get_loss()"| agent_learn
    end
```

### Core Training Components

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Population Creation | `create_population()` | Initialize CQN, ILQL, or BC-LM agents with hyperparameters |
| Data Storage | `ReplayBuffer` | Store offline dataset transitions (for CQN) |
| Data Storage | `RL_Dataset` | Store language dataset (for ILQL/BC-LM) |
| Experience Sampling | `memory.sample()` / `DataLoader` | Sample mini-batches for learning |
| Agent Learning | `CQN.learn()`, `ILQL.learn()`, `BC_LM.get_loss()` | Update networks with respective offline losses |
| Evolution | `TournamentSelection`, `Mutations` | Evolve hyperparameters |

Sources:
- [agilerl/training/train_offline.py]()
- [agilerl/algorithms/cqn.py:212-261]()
- [agilerl/algorithms/ilql.py:520-620]()
- [agilerl/algorithms/bc_lm.py:149-162]()
- [agilerl/hpo/create_population.py]()

### Dataset Loading and Preprocessing

The `train_offline` function supports loading data from standard offline RL datasets (HDF5, Minari) or from `RL_Dataset` for language models. The data is then preprocessed and loaded into a replay buffer or used with a `DataLoader` for training.

Key steps:
1. Load the dataset (either standard format, Minari, or `RL_Dataset`).
2. For standard RL, process observations (optionally swapping channels if needed).
3. Create `Transition` objects with state, action, reward, next state, and done flag.
4. Store `Transition` objects in the `ReplayBuffer`.
5. For language RL, `RL_Dataset` handles `DataPoint` collection and `DataLoader` provides batches.

```mermaid
graph TD
    InputDataset["OfflineDataset (HDF5, Minari)"]
    MinariUtils["minari_to_agile_buffer()"]
    LoadTransitions["load_offline_transitions()"]
    ReplayBuffer["ReplayBuffer"]
    
    LanguageDataset["RL_Dataset"]
    DataLoader["torch.utils.data.DataLoader"]
    
    InputDataset --> LoadTransitions
    MinariUtils --> ReplayBuffer
    LoadTransitions --> ReplayBuffer
    
    LanguageDataset --> DataLoader
```

Sources:
- [agilerl/training/train_offline.py:45-65]()
- [agilerl/training/train_offline.py:166-206]()
- [agilerl/utils/minari_utils.py]()
- [agilerl/data/rl_data.py]()
- [agilerl/data/torch_datasets.py]()

### Population Creation and Training

The offline training process begins with creating a population of offline RL agents:

1. Create a population of agents (CQN, ILQL, or BC-LM) with initial hyperparameters.
2. Sample experiences from the replay buffer (for CQN) or use a `DataLoader` (for ILQL/BC-LM).
3. Train each agent using its `learn()` (or `get_loss()`) method.
4. Evaluate agents on the environment (if applicable, for CQN) or track language generation metrics.
5. Apply tournament selection and mutation to evolve the population.

The key advantage of using evolutionary HPO with offline RL is that it allows efficient hyperparameter tuning without requiring additional environment interactions.

Sources:
- [agilerl/training/train_offline.py:246-313]()

## Example Workflow

Here's a typical workflow for offline RL training in AgileRL:

### 1. Create Population

```python
pop = create_population(
    algo="CQN",  # Or "ILQL", "BC_LM"
    observation_space=observation_space,
    action_space=action_space,
    net_config=NET_CONFIG,
    INIT_HP=INIT_HP,
    population_size=INIT_HP["POP_SIZE"],
    device=device,
)
```

### 2. Initialize Replay Buffer/Dataset and Fill with Data

For CQN:
```python
memory = ReplayBuffer(max_size=10000, device=device)

# Load dataset and fill buffer
for i in range(dataset_length - 1):
    state = dataset["observations"][i]
    next_state = dataset["observations"][i + 1]
    action = dataset["actions"][i]
    reward = dataset["rewards"][i]
    done = bool(dataset["terminals"][i])
    
    transition = Transition(
        obs=state, action=action, reward=reward, 
        next_obs=next_state, done=done
    ).to_tensordict().unsqueeze(0)
    transition.batch_size = [1]
    memory.add(transition)
```
[agilerl/training/train_offline.py:45-65]()

For ILQL/BC-LM:
```python
# Assuming 'language_data_points' is a list of DataPoint objects
rl_dataset = RL_Dataset(tokenizer, token_reward, max_len=1024)
# Add data points to rl_dataset (implementation depends on RL_Dataset subclass)
# For example, if using a custom dataset class:
# rl_dataset.add_data_points(language_data_points)

# DataLoader for batching
dataloader = DataLoader(rl_dataset, batch_size=batch_size, shuffle=True, collate_fn=rl_dataset.collate)
```

### 3. Train with Evolutionary HPO

```python
trained_pop, pop_fitnesses = train_offline(
    env=env, # For CQN evaluation, can be None for language models
    env_name="Environment-v1",
    dataset=dataset, # Or pass rl_dataset for language models
    algo="CQN", # Or "ILQL", "BC_LM"
    pop=pop,
    memory=memory, # Or pass dataloader for language models
    max_steps=500000,
    evo_steps=10000,
    tournament=tournament,
    mutation=mutations,
)
```

Sources:
- [agilerl/training/train_offline.py:67-98]()
- [agilerl/algorithms/cqn.py:60-320]()
- [agilerl/algorithms/ilql.py:97-123]()
- [agilerl/algorithms/bc_lm.py:39-45]()

## Action Space Support and Limitations

CQN currently supports discrete action spaces only, as it extends the DQN algorithm. The algorithm handles action selection through epsilon-greedy exploration with action masking support:

### Action Selection Implementation (CQN)

```mermaid
graph LR
    subgraph "CQN Action Selection"
        obs["Observation"]
        preprocess["preprocess_observation()"]
        epsilon_check["Epsilon < Random?"]
        random_action["Random Action"]
        q_values["actor(obs)"]
        action_mask["Action Masking"]
        argmax["argmax()"]
        
        obs --> preprocess
        preprocess --> epsilon_check
        epsilon_check -->|"Yes"| random_action
        epsilon_check -->|"No"| q_values
        q_values --> action_mask
        action_mask --> argmax
    end
```

### Action Generation (ILQL/BC-LM)

For language models, "actions" are token generations. The `get_action()` method in ILQL and BC-LM handles this by sampling from the model's output logits, potentially using temperature, top-k, or top-p sampling.

```mermaid
graph TD
    subgraph "ILQL/BC-LM Action Generation"
        InputTokens["Input Tokens"]
        ModelForward["model.forward()"]
        Logits["Output Logits"]
        ProcessLogits["process_logits()"]
        SampleToken["Sample Token (greedy, top-k, top-p)"]
        NextToken["Next Token"]
        
        InputTokens --> ModelForward
        ModelForward --> Logits
        Logits --> ProcessLogits
        ProcessLogits --> SampleToken
        SampleToken --> NextToken
    end
```
Sources:
- [agilerl/algorithms/ilql.py:622-689]()
- [agilerl/algorithms/bc_lm.py:194-220]()
- [agilerl/utils/sampling_utils.py:28-34]()

### Supported Action Spaces

| Algorithm | Action Space | Support | Implementation |
|-----------|--------------|---------|---------------|
| CQN       | `spaces.Discrete` | ✅ | Full CQN support with conservative Q-learning |
| CQN       | `spaces.Box` | ❌ | Not implemented (continuous actions) |
| CQN       | `spaces.MultiDiscrete` | ❌ | Not implemented |
| CQN       | `spaces.MultiBinary` | ❌ | Not implemented |
| ILQL      | Language (token generation) | ✅ | `EvolvableGPT` output logits |
| BC-LM     | Language (token generation) | ✅ | `EvolvableGPT` output logits |

The conservative Q-learning loss in CQN specifically targets discrete action spaces where the `logsumexp` operation over all possible actions is computationally feasible. ILQL and BC-LM are designed for the discrete action space of token generation in language models.

Sources:
- [agilerl/algorithms/cqn.py:162-210]()
- [agilerl/algorithms/ilql.py:176]()
- [agilerl/algorithms/bc_lm.py:53]()

## Comparison with Online Algorithms

| Feature | Offline Algorithms (CQN, ILQL, BC-LM) | Off-Policy Algorithms (DQN, DDPG, TD3) | On-Policy Algorithms (PPO) |
|---------|---------------------------------------|----------------------------------------|----------------------------|
| Data source | Static datasets | Replay buffer with online collection | Current policy trajectories |
| Environment interaction | None during training | Required | Required |
| Sample efficiency | Leverages all available data | Moderate to high | Lower |
| Distribution shift handling | Conservative Q-learning loss (CQN), specialized LM losses (ILQL, BC-LM) | Implicit through online collection | N/A (on-policy) |
| Key challenges | Extrapolation error, dataset coverage | Exploration-exploitation trade-off | Sample efficiency |
| Best use cases | Real-world applications with existing data, LLM fine-tuning | Tasks where simulation is available | Complex environments requiring robust policies |

The offline algorithms in AgileRL enable leveraging existing datasets for policy learning without requiring environment interaction during training. This makes them particularly valuable for real-world applications where data collection is expensive or risky, while still benefiting from AgileRL's evolutionary hyperparameter optimization approach.

Sources:
- [agilerl/training/train_offline.py]()
- [agilerl/training/train_off_policy.py]()
- [agilerl/training/train_on_policy.py]()

---

# Page: Contextual Bandits

# Contextual Bandits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/neural_ts_bandit.py](agilerl/algorithms/neural_ts_bandit.py)
- [agilerl/algorithms/neural_ucb_bandit.py](agilerl/algorithms/neural_ucb_bandit.py)
- [docs/tutorials/bandits/NeuralTS-PenDigits-regret.png](docs/tutorials/bandits/NeuralTS-PenDigits-regret.png)
- [docs/tutorials/bandits/NeuralTS-PenDigits-reward.png](docs/tutorials/bandits/NeuralTS-PenDigits-reward.png)
- [docs/tutorials/bandits/NeuralUCB-IRIS-regret.png](docs/tutorials/bandits/NeuralUCB-IRIS-regret.png)
- [docs/tutorials/bandits/NeuralUCB-IRIS-reward.png](docs/tutorials/bandits/NeuralUCB-IRIS-reward.png)
- [docs/tutorials/bandits/agilerl_neural_ts_tutorial.rst](docs/tutorials/bandits/agilerl_neural_ts_tutorial.rst)
- [docs/tutorials/bandits/agilerl_neural_ucb_tutorial.rst](docs/tutorials/bandits/agilerl_neural_ucb_tutorial.rst)
- [docs/tutorials/bandits/index.rst](docs/tutorials/bandits/index.rst)

</details>



This page documents AgileRL's contextual bandit algorithms, which solve multi-armed bandit problems with contextual information. Contextual bandits are a simplified form of reinforcement learning where actions are selected based on context (observations) but there are no sequential state transitions - each decision is independent.

AgileRL provides two neural contextual bandit algorithms: `NeuralUCB` and `NeuralTS`, which use neural networks to estimate reward functions and handle uncertainty estimation for effective exploration-exploitation trade-offs.

For full sequential reinforcement learning algorithms, see [Off-Policy Algorithms](#2.1) and [On-Policy Algorithms](#2.2).

## Overview

Contextual bandits sit between supervised learning and full reinforcement learning. Unlike standard multi-armed bandits that have no context, contextual bandits receive observations (context) that inform action selection. Unlike full RL, there are no sequential states or long-term rewards to consider.

```mermaid
graph TB
    subgraph "Contextual Bandit Problem"
        OBS["Context/Observation"] --> AGENT["Bandit Agent"]
        AGENT --> ACTION["Select Action"]
        ACTION --> ENV["Environment"]
        ENV --> REWARD["Immediate Reward"]
        REWARD --> AGENT
    end
    
    subgraph "AgileRL Implementation"
        NEURAL_UCB["NeuralUCB"]
        NEURAL_TS["NeuralTS"]
        
        NEURAL_UCB --> VALUE_NET["ValueNetwork"]
        NEURAL_TS --> VALUE_NET
        
        VALUE_NET --> UNCERTAINTY["Uncertainty Estimation"]
        UNCERTAINTY --> ACTION_SELECT["Action Selection"]
    end
    
    OBS --> NEURAL_UCB
    OBS --> NEURAL_TS
    ACTION_SELECT --> ACTION
    
    subgraph "Key Components"
        SIGMA_INV["Covariance Matrix (sigma_inv)"]
        GRADIENT["Gradient Computation"]
        SMW["Sherman-Morrison Update"]
        
        GRADIENT --> UNCERTAINTY
        SIGMA_INV --> UNCERTAINTY
        ACTION_SELECT --> SMW
        SMW --> SIGMA_INV
    end
```

**Algorithm Comparison**

| Algorithm | Paper | Uncertainty Method | Action Selection |
|-----------|-------|-------------------|------------------|
| `NeuralUCB` | [Neural Contextual Bandits](https://arxiv.org/abs/1911.04462) | Upper Confidence Bound | Deterministic UCB |
| `NeuralTS` | [Neural Thompson Sampling](https://arxiv.org/abs/2010.00827) | Stochastic Sampling | Stochastic Sampling |

Sources: [agilerl/algorithms/neural_ucb_bandit.py:34-73](), [agilerl/algorithms/neural_ts_bandit.py:34-73]()

## Algorithm Implementations

### NeuralUCB

The `NeuralUCB` class implements Neural Upper Confidence Bound, which uses deterministic upper confidence bounds for action selection with neural network function approximation.
It inherits from `SingleAgentAlgorithm` [agilerl/algorithms/neural_ucb_bandit.py:34]().

```mermaid
graph TB
    subgraph "NeuralUCB Architecture"
        OBS_INPUT["obs: ObservationType"] --> PREPROCESS["preprocess_observation()"]
        PREPROCESS --> ACTOR["actor: ValueNetwork"]
        ACTOR --> MU["μ: Predicted Rewards"]
        
        MU --> GRAD_COMP["Gradient Computation"]
        GRAD_COMP --> G_MATRIX["g: Gradient Matrix"]
        
        G_MATRIX --> UCB_CALC["UCB Calculation"]
        SIGMA_INV_UCB["sigma_inv: Covariance⁻¹"] --> UCB_CALC
        GAMMA_UCB["gamma: Scaling Factor"] --> UCB_CALC
        
        UCB_CALC --> ACTION_VALUES["action_values = μ + γ√(g^T Σ⁻¹ g)"]
        ACTION_VALUES --> ARGMAX["np.argmax()"]
        ARGMAX --> ACTION_OUT["Selected Action"]
        
        ACTION_OUT --> SMW_UPDATE["Sherman-Morrison Update"]
        SMW_UPDATE --> SIGMA_INV_UCB
    end
    
    subgraph "Key Parameters"
        GAMMA_UCB
        LAMB_UCB["lamb: Regularization λ"]
        REG_UCB["reg: L2 Regularization"]
        LR_UCB["lr: Learning Rate"]
    end
    
    LAMB_UCB --> SIGMA_INV_UCB
```

**Key Methods:**

- `get_action()`: Computes UCB values and selects action with highest upper confidence bound [agilerl/algorithms/neural_ucb_bandit.py:180-231]().
- `learn()`: Updates network parameters using MSE loss with L2 regularization [agilerl/algorithms/neural_ucb_bandit.py:233-271]().
- `init_params()`: Initializes covariance matrix and reference parameters [agilerl/algorithms/neural_ucb_bandit.py:168-178]().

Sources: [agilerl/algorithms/neural_ucb_bandit.py:34-73](), [agilerl/algorithms/neural_ucb_bandit.py:168-178](), [agilerl/algorithms/neural_ucb_bandit.py:180-231](), [agilerl/algorithms/neural_ucb_bandit.py:233-271]()

### NeuralTS

The `NeuralTS` class implements Neural Thompson Sampling, which uses stochastic sampling from posterior distributions for action selection.
It inherits from `SingleAgentAlgorithm` [agilerl/algorithms/neural_ts_bandit.py:34]().

```mermaid
graph TB
    subgraph "NeuralTS Architecture"
        OBS_INPUT_TS["obs: ObservationType"] --> PREPROCESS_TS["preprocess_observation()"]
        PREPROCESS_TS --> ACTOR_TS["actor: ValueNetwork"]
        ACTOR_TS --> MU_TS["μ: Predicted Rewards"]
        
        MU_TS --> GRAD_COMP_TS["Gradient Computation"]
        GRAD_COMP_TS --> G_MATRIX_TS["g: Gradient Matrix"]
        
        G_MATRIX_TS --> NORMAL_SAMPLE["torch.normal()"]
        SIGMA_INV_TS["sigma_inv: Covariance⁻¹"] --> NORMAL_SAMPLE
        GAMMA_TS["gamma: Scaling Factor"] --> NORMAL_SAMPLE
        MU_TS --> NORMAL_SAMPLE
        
        NORMAL_SAMPLE --> SAMPLED_VALUES["Sampled Action Values"]
        SAMPLED_VALUES --> ARGMAX_TS["np.argmax()"]
        ARGMAX_TS --> ACTION_OUT_TS["Selected Action"]
        
        ACTION_OUT_TS --> SMW_UPDATE_TS["Sherman-Morrison Update"]
        SMW_UPDATE_TS --> SIGMA_INV_TS
    end
    
    subgraph "Thompson Sampling"
        SAMPLED_VALUES --> STOCHASTIC["Stochastic Selection"]
        STOCHASTIC --> EXPLORATION["Natural Exploration"]
    end
```

**Key Difference from NeuralUCB:**
- Uses `torch.normal(mean=μ, std=γ√(g^T Σ⁻¹ g))` for stochastic action value sampling [agilerl/algorithms/neural_ts_bandit.py:214-223]().
- Action selection is based on samples from posterior rather than deterministic upper bounds.

Sources: [agilerl/algorithms/neural_ts_bandit.py:34-73](), [agilerl/algorithms/neural_ts_bandit.py:187-239](), [agilerl/algorithms/neural_ts_bandit.py:214-223]()

## Network Architecture Integration

Both algorithms use `ValueNetwork` as their core neural network component and integrate with AgileRL's evolvable network system.

```mermaid
graph TB
    subgraph "Network Configuration"
        NET_CONFIG["net_config: Dict"] --> ENCODER_CONFIG["encoder_config"]
        NET_CONFIG --> SIMBA_FLAG["simba: bool"]
        
        ENCODER_CONFIG --> DEFAULT_ENC["get_default_encoder_config()"]
        OBSERVATION_SPACE["observation_space"] --> DEFAULT_ENC
        SIMBA_FLAG --> DEFAULT_ENC
    end
    
    subgraph "ValueNetwork Creation"
        DEFAULT_ENC --> VALUE_NET_INIT["ValueNetwork()"]
        OBSERVATION_SPACE --> VALUE_NET_INIT
        DEVICE["device"] --> VALUE_NET_INIT
        
        VALUE_NET_INIT --> ACTOR_NET["actor: ValueNetwork"]
    end
    
    subgraph "Evolvable Integration"
        ACTOR_NET --> NETWORK_GROUP["NetworkGroup"]
        NETWORK_GROUP --> REGISTER["register_network_group()"]
        
        ACTOR_NET --> MUTATION_HOOK["register_mutation_hook()"]
        MUTATION_HOOK --> INIT_PARAMS["init_params()"]
    end
    
    subgraph "Parameter Extraction"
        ACTOR_NET --> GET_OUTPUT["get_output_dense()"]
        GET_OUTPUT --> EXP_LAYER["exp_layer"]
        EXP_LAYER --> THETA_0["theta_0: Reference Parameters"]
        EXP_LAYER --> NUMEL["numel: Parameter Count"]
    end
```

**Network Initialization:**
- Uses `init_weights_gaussian(std_coeff=4, output_coeff=2)` for proper weight initialization [agilerl/algorithms/neural_ucb_bandit.py:168-178]().
- Extracts final dense layer for gradient computation and uncertainty estimation.
- Disables layer normalization for non-SIMBA configurations to match original implementations [agilerl/algorithms/neural_ucb_bandit.py:170-171]().

Sources: [agilerl/algorithms/neural_ucb_bandit.py:130-166](), [agilerl/algorithms/neural_ts_bandit.py:129-174](), [agilerl/algorithms/neural_ucb_bandit.py:168-178]()

## Uncertainty Estimation and Learning

Both algorithms implement sophisticated uncertainty estimation through covariance matrix tracking and Sherman-Morrison-Woodbury updates.

### Covariance Matrix Management

```mermaid
graph TB
    subgraph "Initialization"
        LAMB_PARAM["lamb: Regularization"] --> EYE_MATRIX["λ * I"]
        NUMEL_PARAM["numel: Parameter Count"] --> EYE_MATRIX
        EYE_MATRIX --> SIGMA_INV_INIT["sigma_inv = λI"]
    end
    
    subgraph "Gradient Computation"
        ACTOR_OUTPUT["actor(obs)"] --> BACKWARD["fx.backward()"]
        BACKWARD --> GRAD_EXTRACT["Extract Gradients"]
        GRAD_EXTRACT --> NORMALIZE["/ √(weight_size)"]
        NORMALIZE --> G_VECTOR["g[k]: Action Gradients"]
    end
    
    subgraph "Sherman-Morrison Update"
        G_VECTOR --> V_SELECTED["v = g[selected_action]"]
        V_SELECTED --> SMW_FORMULA["Σ⁻¹ - (Σ⁻¹vv^TΣ⁻¹)/(1 + v^TΣ⁻¹v)"]
        SIGMA_INV_CURRENT["Current σ⁻¹"] --> SMW_FORMULA
        SMW_FORMULA --> SIGMA_INV_UPDATED["Updated σ⁻¹"]
    end
    
    subgraph "Learning Process"
        EXPERIENCES["experiences: Dict"] --> STATES["states"]
        EXPERIENCES --> REWARDS["rewards"]
        
        STATES --> PRED_REWARDS["actor(states)"]
        PRED_REWARDS --> MSE_LOSS["MSE Loss"]
        REWARDS --> MSE_LOSS
        
        THETA_0_REF["theta_0: Reference"] --> L2_REG["L2 Regularization"]
        CURRENT_PARAMS["Current Parameters"] --> L2_REG
        REG_COEFF["reg: Coefficient"] --> L2_REG
        
        MSE_LOSS --> TOTAL_LOSS["Total Loss"]
        L2_REG --> TOTAL_LOSS
    end
```

**Key Mathematical Components:**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `sigma_inv` | Inverse covariance matrix | `lamb * torch.eye(numel)` [agilerl/algorithms/neural_ucb_bandit.py:195]() |
| `g` | Gradient matrix | Per-action gradients normalized by √(layer_width) [agilerl/algorithms/neural_ucb_bandit.py:201-229]() |
| Sherman-Morrison | Efficient rank-1 update | `sigma_inv - (sigma_inv @ v @ v.T @ sigma_inv) / (1 + v.T @ sigma_inv @ v)` [agilerl/algorithms/neural_ucb_bandit.py:201-229]() |
| `theta_0` | Reference parameters | Initial network parameters for regularization [agilerl/algorithms/neural_ucb_bandit.py:247]() |

Sources: [agilerl/algorithms/neural_ucb_bandit.py:195-229](), [agilerl/algorithms/neural_ts_bandit.py:201-237](), [agilerl/algorithms/neural_ucb_bandit.py:247-271]()

## Integration with AgileRL Framework

Both contextual bandit algorithms fully integrate with AgileRL's evolutionary hyperparameter optimization system.

### Base Class Hierarchy

```mermaid
graph TB
    subgraph "Class Inheritance"
        RL_ALGORITHM["SingleAgentAlgorithm"] --> NEURAL_UCB_CLASS["NeuralUCB"]
        RL_ALGORITHM --> NEURAL_TS_CLASS["NeuralTS"]
        
        EVOLVABLE_ALGORITHM["EvolvableAlgorithm"] --> RL_ALGORITHM
        
        BASE_FEATURES["Base Features"] --> EVOLVABLE_ALGORITHM
        BASE_FEATURES --> FITNESS_TRACKING["fitness: List"]
        BASE_FEATURES --> MUTATION_SUPPORT["Mutation Support"]
        BASE_FEATURES --> DEVICE_HANDLING["Device Handling"]
    end
    
    subgraph "Shared Components"
        OPTIMIZER_WRAPPER["OptimizerWrapper"] --> NEURAL_UCB_CLASS
        OPTIMIZER_WRAPPER --> NEURAL_TS_CLASS
        
        VALUE_NETWORK_SHARED["ValueNetwork"] --> NEURAL_UCB_CLASS
        VALUE_NETWORK_SHARED --> NEURAL_TS_CLASS
        
        HYPERPARAMETER_CONFIG["HyperparameterConfig"] --> NEURAL_UCB_CLASS
        HYPERPARAMETER_CONFIG --> NEURAL_TS_CLASS
    end
    
    subgraph "Common Interface"
        GET_ACTION_METHOD["get_action()"] --> NEURAL_UCB_CLASS
        GET_ACTION_METHOD --> NEURAL_TS_CLASS
        
        LEARN_METHOD["learn()"] --> NEURAL_UCB_CLASS
        LEARN_METHOD --> NEURAL_TS_CLASS
        
        TEST_METHOD["test()"] --> NEURAL_UCB_CLASS
        TEST_METHOD --> NEURAL_TS_CLASS
    end
```

**Evolutionary Features:**
- Both algorithms support network architecture mutations through `NetworkGroup` registration.
- Hyperparameter mutations via `HyperparameterConfig` [agilerl/algorithms/neural_ucb_bandit.py:143-148](), [agilerl/algorithms/neural_ts_bandit.py:142-147]().
- Tournament selection compatibility with fitness tracking.
- Distributed training support through `accelerator` parameter [agilerl/algorithms/neural_ucb_bandit.py:95](), [agilerl/algorithms/neural_ts_bandit.py:95]().

Sources: [agilerl/algorithms/neural_ucb_bandit.py:80-89](), [agilerl/algorithms/neural_ts_bandit.py:88-97](), [agilerl/algorithms/neural_ucb_bandit.py:143-148](), [agilerl/algorithms/neural_ts_bandit.py:142-147]()

## Configuration and Usage

### Algorithm Parameters

| Parameter | NeuralUCB Default | NeuralTS Default | Description |
|-----------|-------------------|------------------|-------------|
| `gamma` | 1.0 | 1.0 | Exploration scaling factor [agilerl/algorithms/neural_ucb_bandit.py:49](), [agilerl/algorithms/neural_ts_bandit.py:49]() |
| `lamb` | 1.0 | 1.0 | Regularization parameter λ [agilerl/algorithms/neural_ucb_bandit.py:51](), [agilerl/algorithms/neural_ts_bandit.py:51]() |
| `reg` | 0.000625 | 0.000625 | L2 regularization coefficient [agilerl/algorithms/neural_ucb_bandit.py:53](), [agilerl/algorithms/neural_ts_bandit.py:53]() |
| `batch_size` | 64 | 64 | Training batch size [agilerl/algorithms/neural_ucb_bandit.py:55](), [agilerl/algorithms/neural_ts_bandit.py:55]() |
| `lr` | 1e-3 | 3e-3 | Learning rate [agilerl/algorithms/neural_ucb_bandit.py:59](), [agilerl/algorithms/neural_ts_bandit.py:59]() |
| `learn_step` | 2 | 2 | Learning frequency [agilerl/algorithms/neural_ucb_bandit.py:62](), [agilerl/algorithms/neural_ts_bandit.py:62]() |

### Network Configuration

Both algorithms accept custom network configurations through the `net_config` parameter:

```python
net_config = {
    "simba": False,  # Use SIMBA architecture
    "encoder_config": {
        "layer_norm": False,  # Disabled for original implementation compatibility
        # ... other encoder options
    }
}
```

**Custom Networks:**
- Can accept pre-built `EvolvableModule` networks via `actor_network` parameter [agilerl/algorithms/neural_ucb_bandit.py:93](), [agilerl/algorithms/neural_ts_bandit.py:93]().
- Automatically creates `ValueNetwork` if no custom network provided [agilerl/algorithms/neural_ucb_bandit.py:159-166](), [agilerl/algorithms/neural_ts_bandit.py:159-166]().
- Supports various observation spaces including `Dict` and `Tuple` spaces [agilerl/algorithms/neural_ucb_bandit.py:169-170](), [agilerl/algorithms/neural_ts_bandit.py:168-169]().

Sources: [agilerl/algorithms/neural_ucb_bandit.py:122-149](), [agilerl/algorithms/neural_ts_bandit.py:129-156](), [agilerl/algorithms/neural_ucb_bandit.py:93](), [agilerl/algorithms/neural_ts_bandit.py:93](), [agilerl/algorithms/neural_ucb_bandit.py:159-166](), [agilerl/algorithms/neural_ts_bandit.py:159-166](), [agilerl/algorithms/neural_ucb_bandit.py:169-170](), [agilerl/algorithms/neural_ts_bandit.py:168-169]()

---

# Page: LLM Post-Training

# LLM Post-Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/dpo.py](agilerl/algorithms/dpo.py)
- [agilerl/algorithms/grpo.py](agilerl/algorithms/grpo.py)
- [agilerl/algorithms/ppo_llm.py](agilerl/algorithms/ppo_llm.py)
- [agilerl/algorithms/reinforce_llm.py](agilerl/algorithms/reinforce_llm.py)
- [agilerl/algorithms/sft.py](agilerl/algorithms/sft.py)
- [docs/api/algorithms/grpo.rst](docs/api/algorithms/grpo.rst)
- [docs/api/algorithms/gspo.rst](docs/api/algorithms/gspo.rst)
- [docs/api/algorithms/llmppo.rst](docs/api/algorithms/llmppo.rst)
- [docs/api/algorithms/llmreinforce.rst](docs/api/algorithms/llmreinforce.rst)
- [docs/llm_finetuning/index.rst](docs/llm_finetuning/index.rst)
- [docs/tutorials/llm_finetuning/grpo_finetuning.rst](docs/tutorials/llm_finetuning/grpo_finetuning.rst)
- [docs/tutorials/llm_finetuning/grpo_hpo.rst](docs/tutorials/llm_finetuning/grpo_hpo.rst)
- [docs/tutorials/llm_finetuning/index.rst](docs/tutorials/llm_finetuning/index.rst)
- [tests/test_algorithms/test_llms/test_dpo.py](tests/test_algorithms/test_llms/test_dpo.py)
- [tests/test_algorithms/test_llms/test_grpo.py](tests/test_algorithms/test_llms/test_grpo.py)

</details>



This page provides a high-level overview of AgileRL's capabilities for Large Language Model (LLM) post-training, encompassing various fine-tuning algorithms, environment integration, specialized kernels, and model architecture handling. LLM post-training in AgileRL focuses on enhancing reasoning capabilities and aligning models with human preferences through reinforcement learning (RL), preference-based learning, and supervised fine-tuning (SFT).

The core idea is to treat LLMs as agents that learn to optimize rewards by generating sequences of tokens. This approach allows models to develop emergent behaviors and sophisticated reasoning patterns through trial and error, rather than relying solely on supervised examples.

## LLM Algorithms

AgileRL provides a suite of algorithms tailored for LLM post-training, building upon the `LLMAlgorithm` base class [agilerl/algorithms/core/base.py:36-36](). These algorithms address different aspects of fine-tuning, from direct policy optimization to preference-based learning and supervised methods.

The available algorithms include:
- **GRPO (Group Relative Policy Optimization)**: An efficient PPO variant that eliminates the critic network by normalizing rewards across a batch of samples and uses group-based evaluation to reduce variance [agilerl/algorithms/grpo.py:170-174]().
- **GSPO (Group Sequence Policy Optimization)**: A specialization of GRPO focusing on sequence-level importance ratios.
- **CISPO (Clamped Importance-Weighted Sequence Policy Optimization)**: Another GRPO specialization using a clamped importance-weighted log-probability objective.
- **PPO (Proximal Policy Optimization)**: A standard RL algorithm adapted for LLMs, often using a learned value head for advantage estimation [agilerl/algorithms/ppo_llm.py:67-68]().
- **REINFORCE**: A policy gradient method for LLMs, often incorporating Return Batch Normalization (ReBN) for stable updates [agilerl/algorithms/reinforce_llm.py:64-67]().
- **DPO (Direct Preference Optimization)**: A preference-based algorithm that directly optimizes a policy to align with human preferences without explicit reward modeling [agilerl/algorithms/dpo.py:44-45]().
- **SFT (Supervised Fine-Tuning)**: A foundational supervised learning approach that trains LLMs via token-level cross-entropy loss on prompt-response pairs [agilerl/algorithms/sft.py:42-45]().

For detailed documentation on each algorithm, including their loss variants, importance sampling levels, and advantage granularity, see [LLM Algorithms (GRPO, GSPO, CISPO, PPO, REINFORCE, DPO, SFT)](#3.1).

## LLM Environments and Rollouts

AgileRL's `llm_envs` module provides the necessary harness to integrate LLMs with reinforcement learning environments. This includes tools for managing environment servers, collecting rollouts, and logging completion data. The system supports various types of environments, including those for reasoning tasks, QA, and dataset-driven scenarios.

The `RolloutHarness` [tests/test_algorithms/test_llms/test_grpo.py:160-160]() class is central to this, converting datasets into Gymnasium-style environments. It defines how prompts are presented, how LLM completions are processed, and how rewards are calculated.

```mermaid
graph TD
    subgraph "LLM Post-Training Stack"
        A[LLM Algorithms] --> B[LLM Environments & Rollouts]
        B --> C[LLM Kernels, LoRA & Quantization]
        C --> D[Model Architectures & Runtime Dispatch]
    end

    subgraph "LLM Algorithms"
        GRPO_ALG["`GRPO`"]
        PPO_ALG["`PPO`"]
        REINFORCE_ALG["`REINFORCE`"]
        DPO_ALG["`DPO`"]
        SFT_ALG["`SFT`"]
    end

    subgraph "LLM Environments & Rollouts"
        LLM_ENVS_MODULE["`agilerl/llm_envs`"]
        ROLLOUT_HARNESS["`RolloutHarness`"]
        DATASET_ENV["`DatasetEnv`"]
        ENV_SERVERS["`Env Servers`"]
        COLLECTORS["`Collectors`"]
        RUBRICS["`Rubrics`"]
        QA_ENVS["`QA/Dataset Envs`"]
        LOGGING_PIPELINE["`Completion Logging Pipeline`"]
    end

    GRPO_ALG --> LLM_ENVS_MODULE
    PPO_ALG --> LLM_ENVS_MODULE
    REINFORCE_ALG --> LLM_ENVS_MODULE
    DPO_ALG --> LLM_ENVS_MODULE
    SFT_ALG --> LLM_ENVS_MODULE

    LLM_ENVS_MODULE --> ROLLOUT_HARNESS
    LLM_ENVS_MODULE --> DATASET_ENV
    LLM_ENVS_MODULE --> ENV_SERVERS
    LLM_ENVS_MODULE --> COLLECTORS
    LLM_ENVS_MODULE --> RUBRICS
    LLM_ENVS_MODULE --> QA_ENVS
    LLM_ENVS_MODULE --> LOGGING_PIPELINE
```
Sources: [agilerl/llm_envs](), [tests/test_algorithms/test_llms/test_grpo.py:160-160](), [agilerl/algorithms/dpo.py:21-21]()

For a deeper dive into the `agilerl/llm_envs` harness, OpenEnv integration, environment servers, collectors, rubrics, QA/dataset environments, and the LLM rollout/completion logging pipeline, refer to [LLM Environments and Rollouts](#3.2).

## LLM Kernels, LoRA and Quantization

To optimize performance and memory usage during LLM fine-tuning, AgileRL leverages specialized kernels, LoRA (Low-Rank Adaptation) techniques, and quantization options.

Key features include:
- **Fused LoRA/MoE-LoRA Operations**: Efficiently integrates LoRA adapters, including support for Mixture-of-Experts (MoE) architectures.
- **Fused Loss and Logprobs**: Utilizes optimized kernels (e.g., from `liger-kernel`) for memory-efficient computation of loss and log-probabilities, especially critical for large sequence lengths [agilerl/algorithms/grpo.py:23-28](), [agilerl/algorithms/ppo_llm.py:21-30](), [agilerl/algorithms/reinforce_llm.py:20-29](), [agilerl/algorithms/dpo.py:40-41](), [agilerl/algorithms/sft.py:36-40]().
- **vLLM Colocation**: Enables efficient co-location of the training process with vLLM for accelerated inference during rollouts.
- **LoRA Merging**: Tools for merging LoRA adapters back into the base model.
- **Quantization Options**: Support for various quantization schemes (e.g., 4-bit, 8-bit) to reduce memory footprint, often via `BitsAndBytesConfig` [agilerl/algorithms/ppo_llm.py:47-47](), [agilerl/algorithms/reinforce_llm.py:46-46]().

```mermaid
graph TD
    subgraph "LLM Kernels, LoRA & Quantization"
        KERNELS_MODULE["`agilerl/algorithms/core/llm_ops`"]
        LIGER_KERNEL["`liger-kernel`"]
        FUSED_LORA["`Fused LoRA/MoE-LoRA Ops`"]
        FUSED_LOSS_LOGPROBS["`Fused Loss & Logprobs`"]
        VLLM_COLOCATION["`vLLM Colocation`"]
        LORA_MERGING["`LoRA Merging`"]
        QUANTIZATION_OPTIONS["`Quantization Options`"]
        LLM_UTILS["`agilerl/utils/llm_utils`"]
    end

    KERNELS_MODULE --> LIGER_KERNEL
    KERNELS_MODULE --> FUSED_LORA
    KERNELS_MODULE --> FUSED_LOSS_LOGPROBS
    VLLM_COLOCATION --> LLM_UTILS
    LORA_MERGING --> LLM_UTILS
    QUANTIZATION_OPTIONS --> LLM_UTILS

    FUSED_LOSS_LOGPROBS -- "Used by" --> GRPO_ALG
    FUSED_LOSS_LOGPROBS -- "Used by" --> PPO_ALG
    FUSED_LOSS_LOGPROBS -- "Used by" --> REINFORCE_ALG
    FUSED_LOSS_LOGPROBS -- "Used by" --> DPO_ALG
    FUSED_LOSS_LOGPROBS -- "Used by" --> SFT_ALG
```
Sources: [agilerl/algorithms/grpo.py:23-28](), [agilerl/algorithms/ppo_llm.py:21-30](), [agilerl/algorithms/reinforce_llm.py:20-29](), [agilerl/algorithms/dpo.py:40-41](), [agilerl/algorithms/sft.py:36-40](), [agilerl/algorithms/ppo_llm.py:47-47](), [agilerl/algorithms/reinforce_llm.py:46-46]()

For an in-depth look at fused LoRA/MoE-LoRA operations, fused loss and logprobs, vLLM colocation, LoRA merging, quantization options, and `llm_utils`, see [LLM Kernels, LoRA and Quantization](#3.3).

## Model Architectures and Runtime Dispatch

The `agilerl/architectures` module provides a catalog of supported LLM architectures and mechanisms for runtime configuration and dispatch. This allows AgileRL to work with a variety of HuggingFace `PreTrainedModel` [agilerl/algorithms/grpo.py:21-21]() and PEFT `PeftModel` [agilerl/algorithms/grpo.py:20-20]() models.

Key aspects include:
- **Model Catalog**: A registry of compatible LLM architectures.
- **Runtime Configuration**: Dynamic loading and configuration of models based on specified parameters.
- **Dispatch Mechanisms**: Efficiently routes requests to the appropriate model implementation.
- **Expert Kernels**: Integration with specialized kernels for models like Nemotron-H Mamba and GPT-OSS.

For comprehensive details on the model catalog, runtime configuration, dispatch mechanisms, and expert kernels, refer to [Model Architectures and Runtime Dispatch](#3.4).

Sources: [agilerl/architectures](), [agilerl/algorithms/grpo.py:20-21]()

---

# Page: LLM Algorithms (GRPO, GSPO, CISPO, PPO, REINFORCE, DPO, SFT)

# LLM Algorithms (GRPO, GSPO, CISPO, PPO, REINFORCE, DPO, SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/cispo.py](agilerl/algorithms/cispo.py)
- [agilerl/algorithms/dpo.py](agilerl/algorithms/dpo.py)
- [agilerl/algorithms/grpo.py](agilerl/algorithms/grpo.py)
- [agilerl/algorithms/ppo_llm.py](agilerl/algorithms/ppo_llm.py)
- [agilerl/algorithms/reinforce_llm.py](agilerl/algorithms/reinforce_llm.py)
- [agilerl/algorithms/sft.py](agilerl/algorithms/sft.py)
- [agilerl/builders/llm.py](agilerl/builders/llm.py)
- [tests/test_algorithms/test_llms/test_dpo.py](tests/test_algorithms/test_llms/test_dpo.py)
- [tests/test_algorithms/test_llms/test_grpo.py](tests/test_algorithms/test_llms/test_grpo.py)
- [tests/test_algorithms/test_llms/test_grpo_loss_norm.py](tests/test_algorithms/test_llms/test_grpo_loss_norm.py)
- [tests/test_algorithms/test_llms/test_grpo_metric_naming.py](tests/test_algorithms/test_llms/test_grpo_metric_naming.py)
- [tests/test_algorithms/test_llms/test_ppo_llm.py](tests/test_algorithms/test_llms/test_ppo_llm.py)
- [tests/test_algorithms/test_llms/test_quantization.py](tests/test_algorithms/test_llms/test_quantization.py)
- [tests/test_algorithms/test_llms/test_reinforce_llm.py](tests/test_algorithms/test_llms/test_reinforce_llm.py)
- [tests/test_train/test_builders.py](tests/test_train/test_builders.py)

</details>



This page provides detailed documentation for the Large Language Model (LLM) post-training algorithms implemented in AgileRL: Group Relative Policy Optimization (GRPO), Grouped Supervised Policy Optimization (GSPO), Clipped Importance-Sampled Policy Optimization (CISPO), Proximal Policy Optimization (PPO), REINFORCE, Direct Preference Optimization (DPO), and Supervised Fine-Tuning (SFT). For each algorithm, we cover its implementation, data flow, key functions and classes, loss variants, importance sampling levels, and advantage granularity.

## 1. Group Relative Policy Optimization (GRPO)

GRPO is an LLM post-training algorithm designed to optimize policy relative to a reference model. It is implemented in the `GRPO` class [agilerl/algorithms/grpo.py:170-171]().

### 1.1. Implementation Details

The `GRPO` class [agilerl/algorithms/grpo.py:170-171]() inherits from `LLMAlgorithm` [agilerl/algorithms/core/base.py](). It manages an actor network and a reference network, typically LoRA adapters on a base LLM. The core of GRPO involves calculating a policy loss that encourages the actor to generate responses with higher rewards while staying close to the reference policy.

**Key Parameters:**
*   `beta`: Controls the strength of the KL divergence penalty [agilerl/algorithms/grpo.py:190-191]().
*   `advantage_granularity`: Determines whether advantages are computed at the "turn" or "token" level, or "auto" [agilerl/algorithms/grpo.py:160-161]().
*   `importance_sampling_level`: Specifies the level at which importance sampling ratios are pooled ("token", "turn", "sequence") [agilerl/algorithms/grpo.py:161-162]().
*   `use_liger_loss`: A boolean flag to enable the use of a fused kernel for memory-efficient loss computation [agilerl/algorithms/grpo.py:106-107]().

### 1.2. Data Flow and Loss Calculation

The `learn` method [agilerl/algorithms/grpo.py:1000-1001]() is the entry point for training. It processes `LLMRolloutExperiences` [agilerl/typing.py]() which contain prompt and completion IDs, attention masks, rewards, and other relevant data.

**Loss Variants:**
GRPO supports both a standard PyTorch-based loss calculation and an optimized fused kernel from `liger-kernel` [agilerl/algorithms/grpo.py:24-28]().

*   **Standard Loss:** The `_grpo_loss` method [agilerl/algorithms/grpo.py:200-201]() computes the GRPO objective. It involves:
    *   Calculating log probabilities for the current policy, old policy, and reference policy.
    *   Computing importance sampling ratios.
    *   Applying a KL divergence penalty.
    *   Normalizing advantages.
    *   The loss can be token-level or turn-level based on `advantage_granularity`.
*   **Liger Fused Kernel Loss:** When `use_liger_loss` is `True` and `liger-kernel` is installed, `LigerFusedLinearGRPOFunction` [agilerl/algorithms/grpo.py:24-28]() is used. This kernel optimizes memory usage and computation by fusing linear operations and the GRPO loss calculation. The `_liger_normalizer_slot` [agilerl/algorithms/grpo.py:111-113]() and `_liger_args_with_normalizer` [agilerl/algorithms/grpo.py:135-137]() functions handle passing the `num_items_in_batch` parameter to the fused kernel.

**Advantage Granularity:**
The `advantage_granularity` parameter [agilerl/algorithms/grpo.py:160-161]() dictates how advantages are computed and applied:
*   `"token"`: Advantages are calculated and applied at the individual token level.
*   `"turn"`: Advantages are calculated and applied at the turn level, meaning all tokens within a turn share the same advantage.
*   `"auto"`: Dynamically switches to token-level advantages only when all samples are single-turn.

**Importance Sampling Levels:**
The `importance_sampling_level` parameter [agilerl/algorithms/grpo.py:161-162]() controls how importance sampling ratios are pooled:
*   `"token"`: Ratios are computed and pooled per token.
*   `"turn"`: Ratios are pooled per turn.
*   `"sequence"`: Ratios are pooled across the entire sequence.

### 1.3. Key Functions and Classes

*   `GRPO` [agilerl/algorithms/grpo.py:170-171](): Main algorithm class.
*   `LLMAlgorithm` [agilerl/algorithms/core/base.py](): Base class for all LLM algorithms.
*   `_grpo_loss` [agilerl/algorithms/grpo.py:200-201](): Computes the standard GRPO loss.
*   `LigerFusedLinearGRPOFunction` [agilerl/algorithms/grpo.py:24-28](): Fused kernel for optimized GRPO loss.
*   `resolve_batch_advantage_granularity` [agilerl/utils/llm_utils.py:59-60](): Determines the effective advantage granularity.
*   `pool_log_ratio_by_level` [agilerl/utils/llm_utils.py:60-61](): Pools log ratios based on the specified importance sampling level.

```mermaid
graph TD
    subgraph "GRPO Algorithm (agilerl/algorithms/grpo.py)"
        GRPO["GRPO (LLMAlgorithm)"] --> learn["learn(experiences)"]
        learn --> calculate_log_probs["Calculate Log Probs (actor, old, reference)"]
        calculate_log_probs --> resolve_advantage_granularity["resolve_batch_advantage_granularity"]
        resolve_advantage_granularity --> calculate_advantages["Calculate Advantages (GAE)"]
        calculate_advantages --> pool_log_ratios["pool_log_ratio_by_level"]
        pool_log_ratios --> compute_loss["Compute Loss (GRPO Objective)"]
        compute_loss --> backward["Loss.backward()"]
        compute_loss --> update_actor["Optimizer.step()"]

        subgraph "Loss Calculation"
            compute_loss -- "use_liger_loss=True" --> LigerFusedLinearGRPOFunction["LigerFusedLinearGRPOFunction (liger_kernel)"]
            compute_loss -- "use_liger_loss=False" --> _grpo_loss["_grpo_loss (Standard PyTorch)"]
        end
    end

    subgraph "LLM Utilities (agilerl/utils/llm_utils.py)"
        resolve_advantage_granularity --> "resolve_batch_advantage_granularity()"
        pool_log_ratios --> "pool_log_ratio_by_level()"
    end

    subgraph "Core Components"
        LLMAlgorithm["LLMAlgorithm (agilerl/algorithms/core/base.py)"]
        LLMRolloutExperiences["LLMRolloutExperiences (agilerl/typing.py)"]
    end

    GRPO --> LLMAlgorithm
    learn --> LLMRolloutExperiences
```
Sources: [agilerl/algorithms/grpo.py:1-191](), [agilerl/algorithms/grpo.py:200-201](), [agilerl/algorithms/grpo.py:1000-1001](), [agilerl/algorithms/grpo.py:111-113](), [agilerl/algorithms/grpo.py:135-137](), [agilerl/algorithms/grpo.py:24-28](), [agilerl/typing.py](), [agilerl/utils/llm_utils.py:59-60](), [agilerl/utils/llm_utils.py:60-61]()

## 2. Grouped Supervised Policy Optimization (GSPO)

GSPO is a variant of GRPO that focuses on supervised policy optimization within groups. The implementation details are similar to GRPO, leveraging the same underlying mechanisms for log probability calculation, advantage estimation, and importance sampling.

### 2.1. Implementation Details

The `GSPO` class [agilerl/algorithms/grpo.py:2471]() (not fully shown in provided snippets, but inferred from `GRPO` context and `LIGER_TOKEN_NORMALIZED_LOSS_TYPE` [agilerl/algorithms/grpo.py:82-83]()) likely shares a common structure with `GRPO`. It would also inherit from `LLMAlgorithm` and manage actor and reference networks.

**Key Parameters:**
Similar to GRPO, GSPO would have parameters for `beta`, `advantage_granularity`, and `importance_sampling_level`. The primary distinction lies in its objective function, which is more aligned with supervised learning principles, potentially using a different loss variant or a modified reward signal.

### 2.2. Data Flow and Loss Calculation

The `learn` method for GSPO would process `LLMRolloutExperiences` [agilerl/typing.py]() in a similar fashion to GRPO.

**Loss Variants:**
GSPO also supports both standard and Liger fused kernel loss. The `LIGER_TOKEN_NORMALIZED_LOSS_TYPE` [agilerl/algorithms/grpo.py:82-83]() indicates that for `loss_norm="accumulation_window"`, `grpo` maps to Liger's `dapo` reduction, while `cispo` maps to `cispo`. GSPO would likely have its own specific mapping or a dedicated Liger kernel.

### 2.3. Key Functions and Classes

*   `GSPO` (inferred to be similar to `GRPO` [agilerl/algorithms/grpo.py:170-171]())
*   `LLMAlgorithm` [agilerl/algorithms/core/base.py]()
*   `LigerFusedLinearGRPOFunction` [agilerl/algorithms/grpo.py:24-28]() (or a GSPO-specific variant)
*   `resolve_batch_advantage_granularity` [agilerl/utils/llm_utils.py:59-60]()
*   `pool_log_ratio_by_level` [agilerl/utils/llm_utils.py:60-61]()

Sources: [agilerl/algorithms/grpo.py:82-83](), [agilerl/algorithms/grpo.py:170-171](), [agilerl/algorithms/grpo.py:24-28](), [agilerl/typing.py](), [agilerl/utils/llm_utils.py:59-60](), [agilerl/utils/llm_utils.py:60-61]()

## 3. Clipped Importance-Sampled Policy Optimization (CISPO)

CISPO is another policy optimization algorithm, likely a variant of PPO or GRPO, that incorporates importance sampling and clipping mechanisms.

### 3.1. Implementation Details

The `CISPO` class [agilerl/algorithms/cispo.py]() (not fully shown in provided snippets, but referenced in `LIGER_TOKEN_NORMALIZED_LOSS_TYPE` [agilerl/algorithms/grpo.py:82-83]()) would also inherit from `LLMAlgorithm`. It would feature similar components to GRPO and PPO, including an actor and reference network.

**Key Parameters:**
CISPO would likely have parameters for `beta`, `clip_coef` (for PPO-style clipping), `advantage_granularity`, and `importance_sampling_level`. The `LIGER_TOKEN_NORMALIZED_LOSS_TYPE` [agilerl/algorithms/grpo.py:82-83]() indicates that `cispo` maps to a specific Liger type for token-count normalized loss.

### 3.2. Data Flow and Loss Calculation

The `learn` method for CISPO would process `LLMRolloutExperiences` [agilerl/typing.py]().

**Loss Variants:**
CISPO would support both standard and Liger fused kernel loss. The `cispo` entry in `LIGER_TOKEN_NORMALIZED_LOSS_TYPE` [agilerl/algorithms/grpo.py:82-83]() suggests a dedicated Liger kernel for CISPO, which already divides by the token count.

### 3.3. Key Functions and Classes

*   `CISPO` (inferred to be similar to `GRPO` [agilerl/algorithms/grpo.py:170-171]())
*   `LLMAlgorithm` [agilerl/algorithms/core/base.py]()
*   `LigerFusedLinearGRPOFunction` [agilerl/algorithms/grpo.py:24-28]() (or a CISPO-specific variant)
*   `resolve_batch_advantage_granularity` [agilerl/utils/llm_utils.py:59-60]()
*   `pool_log_ratio_by_level` [agilerl/utils/llm_utils.py:60-61]()

Sources: [agilerl/algorithms/grpo.py:82-83](), [agilerl/algorithms/grpo.py:170-171](), [agilerl/algorithms/grpo.py:24-28](), [agilerl/typing.py](), [agilerl/utils/llm_utils.py:59-60](), [agilerl/utils/llm_utils.py:60-61]()

## 4. Proximal Policy Optimization (PPO)

PPO for LLMs is a turn-level algorithm that optimizes an actor network using a clipped surrogate objective and a value head. It is implemented in the `PPO` class [agilerl/algorithms/ppo_llm.py:67-68]().

### 4.1. Implementation Details

The `PPO` class [agilerl/algorithms/ppo_llm.py:67-68]() inherits from `LLMAlgorithm` [agilerl/algorithms/core/base.py](). It uses an actor network (which can be a `PreTrainedModel` or `PeftModel`) and a critic/value head. The algorithm treats each generation sequence (turn) as a single RL action, with GAE discounts applied between turns.

**Key Parameters:**
*   `beta`: KL penalty coefficient against the reference policy [agilerl/algorithms/ppo_llm.py:90-91]().
*   `vf_coef`: Value loss coefficient [agilerl/algorithms/ppo_llm.py:92-93]().
*   `clip_coef`: PPO clipping coefficient [agilerl/algorithms/ppo_llm.py:94-95]().
*   `gamma`: Discount factor across turns [agilerl/algorithms/ppo_llm.py:96-97]().
*   `gae_lambda`: GAE lambda for turn-level advantage estimation [agilerl/algorithms/ppo_llm.py:98-99]().
*   `update_epochs`: Number of PPO epochs per update [agilerl/algorithms/ppo_llm.py:105-106]().
*   `use_liger_loss`: Flag to use the fused kernel for policy loss [agilerl/algorithms/ppo_llm.py:197-199]().

### 4.2. Data Flow and Loss Calculation

The `learn` method [agilerl/algorithms/ppo_llm.py:600-601]() processes `LLMRolloutExperiences` [agilerl/typing.py](). It performs multiple update epochs, where each epoch iterates over mini-batches.

**Loss Variants:**
PPO calculates a combined loss consisting of a policy loss (clipped surrogate objective), a value loss, and a KL divergence penalty.

*   **Policy Loss:** The `_ppo_loss` method [agilerl/algorithms/ppo_llm.py:200-201]() computes the clipped surrogate objective using `clipped_is_surrogate` [agilerl/utils/llm_utils.py:51-52]().
*   **Value Loss:** The value head predicts values, and the loss is typically Mean Squared Error (MSE) against the estimated returns.
*   **KL Divergence:** A KL penalty is applied between the current policy and a reference policy (or the old policy) to prevent large policy shifts.
*   **Liger Fused Kernel Loss:** When `use_liger_loss` is `True`, `LigerFusedLinearPolicyLossFunction` [agilerl/algorithms/ppo_llm.py:22-25]() is used for an optimized policy loss calculation.

**Advantage Granularity:**
PPO in AgileRL primarily uses turn-level advantages [agilerl/algorithms/ppo_llm.py:68-69](). The `resolve_batch_advantage_granularity` [agilerl/utils/llm_utils.py:59-60]() function is used to determine the effective granularity.

**Importance Sampling Levels:**
The `importance_sampling_level` parameter [agilerl/algorithms/ppo_llm.py:160-161]() (inherited from `LLMAlgorithm`) controls how importance sampling ratios are pooled, similar to GRPO.

### 4.3. Key Functions and Classes

*   `PPO` [agilerl/algorithms/ppo_llm.py:67-68](): Main algorithm class.
*   `LLMAlgorithm` [agilerl/algorithms/core/base.py](): Base class.
*   `_ppo_loss` [agilerl/algorithms/ppo_llm.py:200-201](): Computes the standard PPO policy loss.
*   `LigerFusedLinearPolicyLossFunction` [agilerl/algorithms/ppo_llm.py:22-25](): Fused kernel for policy loss.
*   `clipped_is_surrogate` [agilerl/utils/llm_utils.py:51-52](): Calculates the clipped importance-sampled surrogate objective.
*   `AutoModelForCausalLMWithValueHead` [agilerl/utils/ppo_value_head.py](): A wrapper for causal LMs that adds a value head, used by PPO.

```mermaid
graph TD
    subgraph "PPO Algorithm (agilerl/algorithms/ppo_llm.py)"
        PPO["PPO (LLMAlgorithm)"] --> learn["learn(experiences)"]
        learn --> for_update_epochs["For update_epochs"]
        for_update_epochs --> for_mini_batches["For mini-batches"]
        for_mini_batches --> calculate_log_probs_values["Calculate Log Probs & Values (actor, old, reference)"]
        calculate_log_probs_values --> calculate_advantages_returns["Calculate Advantages (GAE) & Returns"]
        calculate_advantages_returns --> compute_policy_loss["Compute Policy Loss (Clipped Surrogate)"]
        calculate_advantages_returns --> compute_value_loss["Compute Value Loss (MSE)"]
        calculate_log_probs_values --> compute_kl_loss["Compute KL Loss"]
        compute_policy_loss & compute_value_loss & compute_kl_loss --> total_loss["Total Loss"]
        total_loss --> backward["Loss.backward()"]
        total_loss --> update_optimizers["Optimizers.step()"]

        subgraph "Policy Loss Calculation"
            compute_policy_loss -- "use_liger_loss=True" --> LigerFusedLinearPolicyLossFunction["LigerFusedLinearPolicyLossFunction (liger_kernel)"]
            compute_policy_loss -- "use_liger_loss=False" --> _ppo_loss["_ppo_loss (Standard PyTorch)"]
        end
    end

    subgraph "LLM Utilities (agilerl/utils/llm_utils.py)"
        clipped_is_surrogate["clipped_is_surrogate()"]
        resolve_batch_advantage_granularity["resolve_batch_advantage_granularity()"]
    end

    subgraph "Core Components"
        LLMAlgorithm["LLMAlgorithm (agilerl/algorithms/core/base.py)"]
        LLMRolloutExperiences["LLMRolloutExperiences (agilerl/typing.py)"]
        AutoModelForCausalLMWithValueHead["AutoModelForCausalLMWithValueHead (agilerl/utils/ppo_value_head.py)"]
    end

    PPO --> LLMAlgorithm
    learn --> LLMRolloutExperiences
    calculate_policy_loss --> clipped_is_surrogate
    calculate_advantages_returns --> resolve_batch_advantage_granularity
    PPO --> AutoModelForCausalLMWithValueHead
```
Sources: [agilerl/algorithms/ppo_llm.py:67-68](), [agilerl/algorithms/ppo_llm.py:90-91](), [agilerl/algorithms/ppo_llm.py:92-93](), [agilerl/algorithms/ppo_llm.py:94-95](), [agilerl/algorithms/ppo_llm.py:96-97](), [agilerl/algorithms/ppo_llm.py:98-99](), [agilerl/algorithms/ppo_llm.py:105-106](), [agilerl/algorithms/ppo_llm.py:197-199](), [agilerl/algorithms/ppo_llm.py:600-601](), [agilerl/algorithms/ppo_llm.py:200-201](), [agilerl/algorithms/ppo_llm.py:22-25](), [agilerl/algorithms/ppo_llm.py:68-69](), [agilerl/algorithms/ppo_llm.py:160-161](), [agilerl/typing.py](), [agilerl/utils/llm_utils.py:51-52](), [agilerl/utils/llm_utils.py:59-60](), [agilerl/utils/ppo_value_head.py]()

## 5. REINFORCE

REINFORCE for LLMs is a turn-level algorithm that uses Return Batch Normalization (ReBN) for credit assignment. It can optionally use PPO-style clipped surrogate objectives. It is implemented in the `REINFORCE` class [agilerl/algorithms/reinforce_llm.py:64-65]().

### 5.1. Implementation Details

The `REINFORCE` class [agilerl/algorithms/reinforce_llm.py:64-65]() inherits from `LLMAlgorithm` [agilerl/algorithms/core/base.py](). It focuses on optimizing an actor network. ReBN normalizes per-turn Monte Carlo returns across the batch.

**Key Parameters:**
*   `beta`: KL penalty coefficient against the reference policy [agilerl/algorithms/reinforce_llm.py:91-92]().
*   `clip_coef`: PPO-style surrogate clipping coefficient [agilerl/algorithms/reinforce_llm.py:93-94]().
*   `gamma`: Discount factor for multi-turn returns [agilerl/algorithms/reinforce_llm.py:95-96]().
*   `update_epochs`: Number of policy update epochs per batch [agilerl/algorithms/reinforce_llm.py:100-101]().
*   `advantage_granularity`: Policy-action granularity for ReBN advantage axis ("turn", "token", "auto") [agilerl/algorithms/reinforce_llm.py:160-161]().
*   `importance_sampling_level`: IS / ratio-pooling level for the clipped surrogate ("token", "turn", "sequence") [agilerl/algorithms/reinforce_llm.py:161-162]().
*   `use_liger_loss`: Flag to use the fused kernel for policy loss [agilerl/algorithms/reinforce_llm.py:192-194]().

### 5.2. Data Flow and Loss Calculation

The `learn` method [agilerl/algorithms/reinforce_llm.py:500-501]() processes `LLMRolloutExperiences` [agilerl/typing.py](). It calculates Monte Carlo returns and applies ReBN.

**Loss Variants:**
REINFORCE calculates a policy loss, optionally with a KL divergence penalty.

*   **Policy Loss:** The `_reinforce_loss` method [agilerl/algorithms/reinforce_llm.py:200-201]() computes the policy loss. If `clip_coef` is greater than 0, it uses `clipped_is_surrogate` [agilerl/utils/llm_utils.py:49-50]() for a PPO-style clipped objective.
*   **KL Divergence:** A KL penalty can be applied against a reference policy.
*   **Liger Fused Kernel Loss:** When `use_liger_loss` is `True`, `LigerFusedLinearPolicyLossFunction` [agilerl/algorithms/reinforce_llm.py:22-25]() is used for an optimized policy loss calculation.

**Advantage Granularity:**
The `advantage_granularity` parameter [agilerl/algorithms/reinforce_llm.py:160-161]() is crucial for ReBN, determining whether advantages are computed at the turn or token level.

**Importance Sampling Levels:**
The `importance_sampling_level` parameter [agilerl/algorithms/reinforce_llm.py:161-162]() controls how importance sampling ratios are pooled, similar to GRPO and PPO.

### 5.3. Key Functions and Classes

*   `REINFORCE` [agilerl/algorithms/reinforce_llm.py:64-65](): Main algorithm class.
*   `LLMAlgorithm` [agilerl/algorithms/core/base.py](): Base class.
*   `_reinforce_loss` [agilerl/algorithms/reinforce_llm.py:200-201](): Computes the standard REINFORCE policy loss.
*   `LigerFusedLinearPolicyLossFunction` [agilerl/algorithms/reinforce_llm.py:22-25](): Fused kernel for policy loss.
*   `clipped_is_surrogate` [agilerl/utils/llm_utils.py:49-50](): Calculates the clipped importance-sampled surrogate objective.
*   `pool_by_turns` [agilerl/utils/llm_utils.py:54-55](): Pools data by turns for turn-level processing.

Sources: [agilerl/algorithms/reinforce_llm.py:64-65](), [agilerl/algorithms/reinforce_llm.py:91-92](), [agilerl/algorithms/reinforce_llm.py:93-94](), [agilerl/algorithms/reinforce_llm.py:95-96](), [agilerl/algorithms/reinforce_llm.py:100-101](), [agilerl/algorithms/reinforce_llm.py:160-161](), [agilerl/algorithms/reinforce_llm.py:161-162](), [agilerl/algorithms/reinforce_llm.py:192-194](), [agilerl/algorithms/reinforce_llm.py:500-501](), [agilerl/algorithms/reinforce_llm.py:200-201](), [agilerl/algorithms/reinforce_llm.py:22-25](), [agilerl/typing.py](), [agilerl/utils/llm_utils.py:49-50](), [agilerl/utils/llm_utils.py:54-55]()

## 6. Direct Preference Optimization (DPO)

DPO is an algorithm for fine-tuning LLMs using human preference data. It directly optimizes a policy to maximize the probability of chosen responses over rejected responses, without explicit reward modeling. It is implemented in the `DPO` class [agilerl/algorithms/dpo.py:44-45]().

### 6.1. Implementation Details

The `DPO` class [agilerl/algorithms/dpo.py:44-45]() inherits from `LLMAlgorithm` [agilerl/algorithms/core/base.py](). It requires pairs of chosen and rejected responses for a given prompt. DPO maintains an actor network and a reference network. The reference network's weights are typically frozen snapshots of the actor, or a separate adapter.

**Key Parameters:**
*   `beta`: DPO beta parameter, controlling the strength of the preference optimization [agilerl/algorithms/dpo.py:67-68]().
*   `nll_alpha`: Weight for the Negative Log Likelihood (NLL) loss on chosen responses (DPO + NLL) [agilerl/algorithms/dpo.py:69-71]().
*   `use_separate_reference_adapter`: Whether to keep a dedicated LoRA adapter for the frozen reference policy [agilerl/algorithms/dpo.py:116-120]().
*   `use_liger_loss`: Flag to enable the Liger kernel for memory-efficient loss computation [agilerl/algorithms/dpo.py:101-106]().

### 6.2. Data Flow and Loss Calculation

The `learn` method [agilerl/algorithms/dpo.py:300-301]() processes `PreferencePrompts` [agilerl/typing.py](), which contain tokenized prompts, chosen responses, and rejected responses.

**Loss Variants:**
DPO's objective is to maximize the log-probability difference between chosen and rejected responses, scaled by `beta`. It can also include an NLL term for chosen responses.

*   **Standard DPO Loss:** The `_dpo_loss` method [agilerl/algorithms/dpo.py:160-161]() computes the DPO loss. It involves:
    *   Calculating log probabilities for chosen and rejected responses using both the actor and reference networks.
    *   Computing the log-ratio of probabilities.
    *   Applying the DPO objective function.
    *   Optionally adding an NLL loss on chosen responses.
*   **Liger Fused Kernel Loss:** When `use_liger_loss` is `True`, `LigerDPOWithAlpha` [agilerl/algorithms/dpo.py:40-41]() is used for an optimized DPO loss calculation.

### 6.3. Key Functions and Classes

*   `DPO` [agilerl/algorithms/dpo.py:44-45](): Main algorithm class.
*   `LLMAlgorithm` [agilerl/algorithms/core/base.py](): Base class.
*   `_dpo_loss` [agilerl/algorithms/dpo.py:160-161](): Computes the standard DPO loss.
*   `LigerDPOWithAlpha` [agilerl/algorithms/dpo.py:40-41](): Fused kernel for DPO loss.
*   `PreferencePrompts` [agilerl/typing.py](): Data structure for DPO training.

```mermaid
graph TD
    subgraph "DPO Algorithm (agilerl/algorithms/dpo.py)"
        DPO["DPO (LLMAlgorithm)"] --> learn["learn(preference_prompts)"]
        learn --> for_update_epochs["For update_epochs"]
        for_update_epochs --> for_mini_batches["For mini-batches"]
        for_mini_batches --> calculate_log_probs_chosen_rejected["Calculate Log Probs (actor, reference) for Chosen & Rejected"]
        calculate_log_probs_chosen_rejected --> compute_dpo_loss["Compute DPO Loss"]
        compute_dpo_loss --> backward["Loss.backward()"]
        compute_dpo_loss --> update_optimizer["Optimizer.step()"]

        subgraph "Loss Calculation"
            compute_dpo_loss -- "use_liger_loss=True" --> LigerDPOWithAlpha["LigerDPOWithAlpha (liger_kernel)"]
            compute_dpo_loss -- "use_liger_loss=False" --> _dpo_loss["_dpo_loss (Standard PyTorch)"]
        end
    end

    subgraph "Core Components"
        LLMAlgorithm["LLMAlgorithm (agilerl/algorithms/core/base.py)"]
        PreferencePrompts["PreferencePrompts (agilerl/typing.py)"]
    end

    DPO --> LLMAlgorithm
    learn --> PreferencePrompts
```
Sources: [agilerl/algorithms/dpo.py:44-45](), [agilerl/algorithms/dpo.py:67-68](), [agilerl/algorithms/dpo.py:69-71](), [agilerl/algorithms/dpo.py:116-120](), [agilerl/algorithms/dpo.py:101-106](), [agilerl/algorithms/dpo.py:300-301](), [agilerl/algorithms/dpo.py:160-161](), [agilerl/algorithms/dpo.py:40-41](), [agilerl/typing.py]()

## 7. Supervised Fine-Tuning (SFT)

SFT is a foundational LLM post-training technique that trains an LLM using token-level cross-entropy loss on prompt-response pairs. It is typically the first stage in a multi-step alignment pipeline. It is implemented in the `SFT` class [agilerl/algorithms/sft.py:42-43]().

### 7.1. Implementation Details

The `SFT` class [agilerl/algorithms/sft.py:42-43]() inherits from `LLMAlgorithm` [agilerl/algorithms/core/base.py](). It takes a prompt and a target response, and computes the cross-entropy loss only on the response tokens. SFT does not use a reference model for its primary objective, though it can optionally create a reference adapter for downstream algorithms like DPO.

**Key Parameters:**
*   `lr`: Learning rate [agilerl/algorithms/sft.py:152-152]().
*   `max_grad_norm`: Gradient clipping norm [agilerl/algorithms/sft.py:77-78]().
*   `update_epochs`: Number of passes over each data batch [agilerl/algorithms/sft.py:79-80]().
*   `use_liger_loss`: Flag to use the Liger fused-linear cross-entropy kernel [agilerl/algorithms/sft.py:110-115]().
*   `chunk_rows`: Primary chunk-size knob for fused logit tiles [agilerl/algorithms/sft.py:116-118]().
*   `use_separate_reference_adapter`: Whether to also create a `reference` LoRA adapter, useful for subsequent DPO/GRPO training [agilerl/algorithms/sft.py:120-125]().

### 7.2. Data Flow and Loss Calculation

The `learn` method [agilerl/algorithms/sft.py:200-201]() processes `SFTPrompts` [agilerl/typing.py](), which contain tokenized prompts and responses.

**Loss Variants:**
SFT's primary loss is token-level cross-entropy.

*   **Standard Cross-Entropy Loss:** The `_sft_loss` method [agilerl/algorithms/sft.py:160-161]() computes the cross-entropy loss. It masks out prompt tokens and padding tokens, calculating the loss only on the response tokens.
*   **Liger Fused Kernel Loss:** When `use_liger_loss` is `True`, `LigerFusedLinearCrossEntropyLoss` [agilerl/algorithms/sft.py:37-39]() is used for an optimized cross-entropy loss calculation. This kernel is designed for memory efficiency by avoiding the materialization of full `(B, L, V)` logits.

### 7.3. Key Functions and Classes

*   `SFT` [agilerl/algorithms/sft.py:42-43](): Main algorithm class.
*   `LLMAlgorithm` [agilerl/algorithms/core/base.py](): Base class.
*   `_sft_loss` [agilerl/algorithms/sft.py:160-161](): Computes the standard SFT cross-entropy loss.
*   `LigerFusedLinearCrossEntropyLoss` [agilerl/algorithms/sft.py:37-39](): Fused kernel for SFT loss.
*   `SFTPrompts` [agilerl/typing.py](): Data structure for SFT training.

```mermaid
graph TD
    subgraph "SFT Algorithm (agilerl/algorithms/sft.py)"
        SFT["SFT (LLMAlgorithm)"] --> learn["learn(sft_prompts)"]
        learn --> for_update_epochs["For update_epochs"]
        for_update_epochs --> for_mini_batches["For mini-batches"]
        for_mini_batches --> calculate_logits["Calculate Logits (actor)"]
        calculate_logits --> compute_sft_loss["Compute SFT Loss (Cross-Entropy)"]
        compute_sft_loss --> backward["Loss.backward()"]
        compute_sft_loss --> update_optimizer["Optimizer.step()"]

        subgraph "Loss Calculation"
            compute_sft_loss -- "use_liger_loss=True" --> LigerFusedLinearCrossEntropyLoss["LigerFusedLinearCrossEntropyLoss (liger_kernel)"]
            compute_sft_loss -- "use_liger_loss=False" --> _sft_loss["_sft_loss (Standard PyTorch)"]
        end
    end

    subgraph "Core Components"
        LLMAlgorithm["LLMAlgorithm (agilerl/algorithms/core/base.py)"]
        SFTPrompts["SFTPrompts (agilerl/typing.py)"]
    end

    SFT --> LLMAlgorithm
    learn --> SFTPrompts
```
Sources: [agilerl/algorithms/sft.py:42-43](), [agilerl/algorithms/sft.py:152-152](), [agilerl/algorithms/sft.py:77-78](), [agilerl/algorithms/sft.py:79-80](), [agilerl/algorithms/sft.py:110-115](), [agilerl/algorithms/sft.py:116-118](), [agilerl/algorithms/sft.py:120-125](), [agilerl/algorithms/sft.py:200-201](), [agilerl/algorithms/sft.py:160-161](), [agilerl/algorithms/sft.py:37-39](), [agilerl/typing.py]()

---

# Page: LLM Environments and Rollouts

# LLM Environments and Rollouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/llm_envs/openenv_server.py](agilerl/llm_envs/openenv_server.py)
- [agilerl/models/env.py](agilerl/models/env.py)
- [agilerl/training/llm/__init__.py](agilerl/training/llm/__init__.py)
- [agilerl/training/llm/completion_logging.py](agilerl/training/llm/completion_logging.py)
- [agilerl/training/llm/rollout.py](agilerl/training/llm/rollout.py)
- [configs/training/llm_finetuning/cispo_gemma4_group5.yaml](configs/training/llm_finetuning/cispo_gemma4_group5.yaml)
- [configs/training/llm_finetuning/cispo_quant_bench.yaml](configs/training/llm_finetuning/cispo_quant_bench.yaml)
- [configs/training/llm_finetuning/cispo_quant_bench_qwen.yaml](configs/training/llm_finetuning/cispo_quant_bench_qwen.yaml)
- [tests/test_models/test_env.py](tests/test_models/test_env.py)
- [tests/test_train/test_completion_logging.py](tests/test_train/test_completion_logging.py)
- [tests/test_train/test_train_llm.py](tests/test_train/test_train_llm.py)
- [tests/test_wrappers/test_openenv.py](tests/test_wrappers/test_openenv.py)

</details>



This page details the LLM environment harness within AgileRL, focusing on the `agilerl/llm_envs` package. It covers the integration with OpenEnv, the architecture of environment servers, collectors, and rubrics, as well as the specifics of QA/dataset environments and the comprehensive LLM rollout and completion logging pipeline.

## LLM Environment Types

AgileRL supports two primary types of LLM environments, each tailored to different training paradigms:

1.  **Rollout Environments**: Used for generative RL training (e.g., GRPO, PPO, REINFORCE). These environments involve an agent interacting with the environment over multiple turns, generating completions, and receiving rewards. The core component for this is `RolloutHarness` [agilerl/llm_envs/openenv.py]().
2.  **Dataset Environments**: Used for supervised fine-tuning (SFT) or preference-based learning (e.g., DPO). These environments provide static datasets of prompts and desired responses or preferences, which the agent learns from in a teacher-forced manner. The core component for this is `DatasetEnv` [agilerl/llm_envs/qa_dataset.py]().

Both types of environments are designed to be compatible with the OpenEnv protocol, allowing for flexible deployment and interaction patterns, including remote execution via WebSocket servers.

### Environment Specification and Creation

LLM environments are configured via `LLMEnvSpec` [agilerl/models/env.py:22-25](), a Pydantic model that defines the environment's type, entrypoint, factory, and other parameters. The `make_llm_env` function [agilerl/models/env.py:300-303]() is responsible for instantiating these environments based on the specification.

```mermaid
graph TD
    A[LLMEnvSpec] --> B{env_type?};
    B -- "rollout" --> C[make_rollout_env_factory];
    B -- "dataset" --> D[make_dataset_env_factory];
    C --> E[RolloutHarness];
    D --> F[DatasetEnv];
    E -- "OpenEnvWrapper" --> G[OpenEnvServer];
    F -- "OpenEnvWrapper" --> G;
    G -- "WebSocket" --> H[RemoteEnvClient];
    H -- "In-process" --> I[InProcessEnvClient];
    I -- "RolloutCollector" --> J[collect_rollouts_llm];
    J -- "train_llm_rollout" --> K[LLM Algorithms];
    F -- "train_llm_dataset" --> K;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: LLM Environment Creation and Training Flow**

Sources:
* [agilerl/models/env.py:22-25]()
* [agilerl/models/env.py:300-303]()
* [agilerl/llm_envs/openenv.py]()
* [agilerl/llm_envs/qa_dataset.py]()

## OpenEnv Integration and Environment Servers

AgileRL leverages the OpenEnv protocol to standardize interaction with LLM environments. This allows for seamless integration of various environment implementations, whether they are local or remote.

### `OpenEnvWrapper`

The `OpenEnvWrapper` class [agilerl/llm_envs/openenv_server.py:83-103]() adapts a `TextEnvProtocol` compliant environment to OpenEnv's typed `Environment` ABC. It translates between the environment's string-based `reset` and `step` methods and OpenEnv's `Action`, `Observation`, and `State` types. This wrapper also surfaces `dataset_size` and `tools` from the inner environment into the OpenEnv state.

Key functionalities of `OpenEnvWrapper`:
*   **`reset`**: Resets the inner environment and returns an initial `TextObservation` [agilerl/llm_envs/openenv_server.py:124-157](). It handles `seed`, `row_index`, and `evaluation` parameters, and can return `VLTextObservation` if an image is present.
*   **`step`**: Steps the inner environment with the action's text and returns a `TextObservation` [agilerl/llm_envs/openenv_server.py:159-177]().
*   **`state`**: Provides the current `TextState` [agilerl/llm_envs/openenv_server.py:179-186](), including `dataset_size`, `tools`, and `rubric_components`.

### `OpenEnvServer`

The `OpenEnvServer` class [agilerl/llm_envs/openenv_server.py:300-303]() hosts any `TextEnvProtocol` compliant environment behind a WebSocket URL. It uses `uvicorn` to serve the environment, making it accessible to `RemoteEnvClient` instances. Each WebSocket session gets its own fresh instance of the inner environment, ensuring state isolation between clients.

```mermaid
graph TD
    A[TextEnvProtocol] --> B[OpenEnvWrapper];
    B --> C[OpenEnvServer];
    C -- "WebSocket (HTTP)" --> D[RemoteEnvClient];
    D -- "reset()" --> E[TextObservation];
    D -- "step(TextAction)" --> E;
    D -- "state" --> F[TextState];
    E -- "prompt, reward, done, truncated, metadata" --> G[LLM Agent];
    F -- "dataset_size, tools, rubric_components" --> G;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: OpenEnv Server and Client Interaction**

Sources:
* [agilerl/llm_envs/openenv_server.py:83-103]()
* [agilerl/llm_envs/openenv_server.py:124-157]()
* [agilerl/llm_envs/openenv_server.py:159-177]()
* [agilerl/llm_envs/openenv_server.py:179-186]()
* [agilerl/llm_envs/openenv_server.py:300-303]()

## Rollout Collectors and Rubrics

For generative RL, the `RolloutCollector` [agilerl/llm_envs/openenv.py:300-303]() is a crucial component. It manages the interaction between the LLM agent and the environment, collecting trajectories for training.

### `RolloutCollector`

The `RolloutCollector` is responsible for:
*   **Environment Management**: It holds a factory for creating `RolloutHarness` instances, ensuring each trajectory is collected in an isolated environment.
*   **Trajectory Collection**: It orchestrates the `reset`, `get_action`, and `step` calls to the environment, accumulating token-level data.
*   **Reward Calculation**: It uses a `Rubric` to calculate rewards based on the environment's feedback.

### Rubrics

Rubrics define how rewards are calculated for LLM environments. They are typically functions that take the environment's state and agent's actions/completions and return a scalar reward. The `get_rubric_factory` function [agilerl/utils/env_utils:35-36]() helps in constructing these reward functions.

Sources:
* [agilerl/llm_envs/openenv.py:300-303]()
* [agilerl/utils/env_utils:35-36]()

## QA/Dataset Environments

`DatasetEnv` [agilerl/llm_envs/qa_dataset.py:29-32]() is designed for training LLMs on static datasets, primarily for supervised fine-tuning (SFT) and preference-based learning (DPO).

### `DatasetEnv`

This environment wraps a dataset (e.g., a Pandas DataFrame or HuggingFace Dataset) and presents rows as prompts to the agent. It supports:
*   **Dataset Loading**: It can load datasets from various sources, including Parquet files [agilerl/data/parquet:10-11]() or directly from HuggingFace datasets.
*   **Row Selection**: It allows for selecting specific rows based on an index, useful for batching and distributed training.
*   **Reward Mechanism**: For preference-based learning, it can provide rewards based on chosen vs. rejected responses. For SFT, the "reward" is typically implicit in the loss calculation against the target response.

The `train_llm_dataset` function [agilerl/training/llm/dataset:10-11]() is the entry point for training LLMs using `DatasetEnv`.

Sources:
* [agilerl/llm_envs/qa_dataset.py:29-32]()
* [agilerl/data/parquet:10-11]()
* [agilerl/training/llm/dataset:10-11]()

## LLM Rollout and Completion Logging Pipeline

The LLM rollout and completion logging pipeline is critical for monitoring and debugging LLM training. It captures sampled trajectories (prompt, completion, reward) and writes them to various destinations.

### `CompletionLoggingConfig`

This dataclass [agilerl/training/llm/completion_logging.py:44-64]() defines how often and how much rollout text to log. Key parameters include:
*   `interval`: Training steps between writes.
*   `num_groups`: Number of prompt groups sampled per step.
*   `samples_per_group`: Trajectories logged per sampled group.
*   `max_chars`: Character limit per text field, with truncation.
*   `history_size`: Number of latest records kept in a ring buffer for failure dumps.
*   `jsonl_path`: Optional path to a JSONL file for logging.

### `CompletionRecord`

A `CompletionRecord` [agilerl/training/llm/completion_logging.py:76-92]() represents one sampled trajectory, containing the step, agent index, group index, sample index, reward, number of turns, completion tokens, prompt, and completion text. The `render` method [agilerl/training/llm/completion_logging.py:94-103]() provides a human-readable string representation.

### `build_completion_record`

This function [agilerl/training/llm/completion_logging.py:125-171]() decodes a raw trajectory (token IDs, action mask, rewards) into a `CompletionRecord`. It uses the tokenizer to convert token IDs back to human-readable text, identifies the prompt and completion parts based on the action mask, and calculates the total reward. It also applies truncation to long text fields using `truncate_middle` [agilerl/training/llm/completion_logging.py:106-113]().

### `CompletionWriter` and Implementations

The `CompletionWriter` [agilerl/training/llm/completion_logging.py:174-185]() is an abstract base class for destinations of completion records. AgileRL provides several concrete implementations:
*   **`ConsoleCompletionWriter`**: Writes records to the console [agilerl/training/llm/completion_logging.py:209-216]().
*   **`JsonlCompletionWriter`**: Appends records to a file as JSON lines [agilerl/training/llm/completion_logging.py:188-198]().
*   **`WandbCompletionWriter`**: Logs records to Weights & Biases [agilerl/training/llm/completion_logging.py:219-230]().

### `CompletionLogger`

The `CompletionLogger` [agilerl/training/llm/completion_logging.py:233-249]() orchestrates the logging process. It holds a `CompletionLoggingConfig` and a list of `CompletionWriter` instances. It samples records from a batch of trajectories and dispatches them to the writers at specified intervals. It also maintains a ring buffer of recent records for debugging purposes.

The `_build_completion_logger` function [agilerl/training/llm/rollout.py:82-97]() constructs a `CompletionLogger` on the main process, ensuring that logging only occurs from the primary rank in distributed training setups.

```mermaid
graph TD
    A[LLM Rollout Batch] --> B{build_completion_record};
    B -- "token_ids, action_mask, rewards" --> C[CompletionRecord];
    C --> D[CompletionLogger];
    D -- "Config: interval, num_groups, samples_per_group" --> E{Writers};
    E -- "ConsoleCompletionWriter" --> F[Console Output];
    E -- "JsonlCompletionWriter" --> G[JSONL File];
    E -- "WandbCompletionWriter" --> H[Weights & Biases];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Completion Logging Pipeline**

Sources:
* [agilerl/training/llm/completion_logging.py:44-64]()
* [agilerl/training/llm/completion_logging.py:76-92]()
* [agilerl/training/llm/completion_logging.py:94-103]()
* [agilerl/training/llm/completion_logging.py:106-113]()
* [agilerl/training/llm/completion_logging.py:125-171]()
* [agilerl/training/llm/completion_logging.py:174-185]()
* [agilerl/training/llm/completion_logging.py:188-198]()
* [agilerl/training/llm/completion_logging.py:209-216]()
* [agilerl/training/llm/completion_logging.py:219-230]()
* [agilerl/training/llm/completion_logging.py:233-249]()
* [agilerl/training/llm/rollout.py:82-97]()

---

# Page: LLM Kernels, LoRA and Quantization

# LLM Kernels, LoRA and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/core/llm_ops/__init__.py](agilerl/algorithms/core/llm_ops/__init__.py)
- [agilerl/algorithms/core/llm_ops/fused_logprobs.py](agilerl/algorithms/core/llm_ops/fused_logprobs.py)
- [agilerl/algorithms/core/llm_ops/fused_lora.py](agilerl/algorithms/core/llm_ops/fused_lora.py)
- [agilerl/algorithms/core/llm_ops/fused_loss.py](agilerl/algorithms/core/llm_ops/fused_loss.py)
- [agilerl/algorithms/core/llm_ops/moe_lora.py](agilerl/algorithms/core/llm_ops/moe_lora.py)
- [agilerl/algorithms/core/llm_ops/vllm_colocate.py](agilerl/algorithms/core/llm_ops/vllm_colocate.py)
- [agilerl/utils/lora_merge.py](agilerl/utils/lora_merge.py)
- [docs/llm_finetuning/quantization.rst](docs/llm_finetuning/quantization.rst)
- [tests/test_algorithms/test_llm_ops/test_fused_logprobs.py](tests/test_algorithms/test_llm_ops/test_fused_logprobs.py)
- [tests/test_algorithms/test_llm_ops/test_fused_lora.py](tests/test_algorithms/test_llm_ops/test_fused_lora.py)
- [tests/test_algorithms/test_llm_ops/test_fused_loss.py](tests/test_algorithms/test_llm_ops/test_fused_loss.py)
- [tests/test_algorithms/test_llm_ops/test_moe_lora.py](tests/test_algorithms/test_llm_ops/test_moe_lora.py)
- [tests/test_utils/test_lora_merge.py](tests/test_utils/test_lora_merge.py)

</details>



This page details the LLM-specific kernel optimizations, LoRA (Low-Rank Adaptation) integration, and quantization options available in AgileRL. It covers fused LoRA/MoE-LoRA operations, fused loss and log-probability calculations, vLLM colocation strategies, LoRA merging utilities, and various quantization techniques.

## Fused LoRA and MoE-LoRA Operations

AgileRL implements fused LoRA operations to optimize the forward pass when multiple LoRA adapters are active, such as for actor and critic networks in RL. This avoids adapter switching overhead by routing batch rows to their respective adapters within a single forward pass. For Mixture-of-Experts (MoE) models, specialized LoRA wrappers are provided to handle packed expert weights efficiently.

### Fused LoRA Forward Pass

The core idea behind fused LoRA is to run the frozen base layer once over the entire batch and then add each adapter's low-rank delta only to its corresponding rows. This is particularly important for gradient-checkpointed recomputation, where adapter switching would otherwise desynchronize the process [agilerl/algorithms/core/llm_ops/fused_lora.py:4-10]().

The `LORA_LAYER_CACHE` and `ROUTING_STATE` `WeakKeyDictionary` objects are used to remember LoRA layers and their current routing states, respectively [agilerl/algorithms/core/llm_ops/fused_lora.py:33-37]().

The `_routed_forward` function is a replacement `forward` method installed on patched LoRA layers [agilerl/algorithms/core/llm_ops/fused_lora.py:100-108](). It takes the input `x` and a `routing` sequence, which specifies the adapter for each batch row. If routing is inactive, it falls back to the original forward pass [agilerl/algorithms/core/llm_ops/fused_lora.py:119-121](). Otherwise, it computes the base output and then iteratively adds the delta from each adapter to its corresponding slice of rows [agilerl/algorithms/core/llm_ops/fused_lora.py:142-151]().

The `_lora_delta` function calculates one adapter's low-rank delta for a slice of input rows [agilerl/algorithms/core/llm_ops/fused_lora.py:75-86]().

#### Fused LoRA Routing Diagram

```mermaid
graph TD
    subgraph "Fused LoRA Forward Pass"
        A[Input Batch X] --> B{Is Routing Active?}
        B -- "No" --> C[Original Forward Pass]
        B -- "Yes" --> D[Base Layer Forward Pass on X]
        D --> E[Base Output]
        E --> F{Iterate through Routing Groups}
        F -- "Group 1 (e.g., Actor)" --> G[Slice Base Output for Group 1]
        G --> H[Calculate LoRA Delta for Group 1]
        H --> I[Add Delta to Slice]
        F -- "Group 2 (e.g., Critic)" --> J[Slice Base Output for Group 2]
        J --> K[Calculate LoRA Delta for Group 2]
        K --> L[Add Delta to Slice]
        F -- "..." --> M[...]
        I --> N[Collect Slices]
        L --> N
        M --> N
        N --> O[Concatenate Slices]
        O --> P[Final Output]
    end
    C --> P
```
Sources:
- [agilerl/algorithms/core/llm_ops/fused_lora.py:4-10]()
- [agilerl/algorithms/core/llm_ops/fused_lora.py:33-37]()
- [agilerl/algorithms/core/llm_ops/fused_lora.py:75-86]()
- [agilerl/algorithms/core/llm_ops/fused_lora.py:100-108]()
- [agilerl/algorithms/core/llm_ops/fused_lora.py:119-121]()
- [agilerl/algorithms/core/llm_ops/fused_lora.py:142-151]()

### MoE-LoRA Wrappers

For Mixture-of-Experts (MoE) models, PEFT's `ParamWrapper` can be inefficient as it materializes the full-rank delta for every expert. AgileRL provides specialized wrappers like `RoutedExpertsLoraWrapper`, `SortedExpertsLoraWrapper`, and `TransposedExpertsLoraWrapper` to keep the low-rank factorization split [agilerl/algorithms/core/llm_ops/moe_lora.py:4-13](). These wrappers group tokens per expert and push them through the expert's rank-`r` slice of `lora_A`/`lora_B`, ensuring that the largest adapter intermediate is `[tokens, r]` [agilerl/algorithms/core/llm_ops/moe_lora.py:11-13]().

The `_grouped_mm_supported` function checks if `torch._grouped_mm` computes correct results for a given device and dtype, enabling a fast path for grouped GEMM operations [agilerl/algorithms/core/llm_ops/moe_lora.py:48-76](). The `_grouped_linear` function performs per-expert linear operations over expert-sorted rows, potentially utilizing `torch._grouped_mm` for efficiency [agilerl/algorithms/core/llm_ops/moe_lora.py:141-173]().

#### MoE-LoRA Data Flow

```mermaid
graph TD
    subgraph "MoE-LoRA Data Flow"
        A[Input Hidden States] --> B{Router (e.g., _SortedTopKGate)}
        B --> C[Token-to-Expert Mapping & Weights]
        C --> D{Expert-Sorted Input Rows}
        D --> E[LoRA-Wrapped Expert Module (e.g., _SortedExperts)]
        E -- "Per-Expert Linear Op" --> F[Expert Outputs]
        F --> G[Combine Expert Outputs]
        G --> H[Final Output]
    end
    subgraph "LoRA-Wrapped Expert Module"
        E_in[Expert-Sorted Input Rows] --> E_lora_A[LoRA_A for Expert Slice]
        E_lora_A --> E_dropout[LoRA Dropout]
        E_dropout --> E_lora_B[LoRA_B for Expert Slice]
        E_lora_B --> E_scaling[Scaling]
        E_scaling --> E_delta[Low-Rank Delta]
        E_delta --> E_out[Expert Outputs]
    end
```
Sources:
- [agilerl/algorithms/core/llm_ops/moe_lora.py:4-13]()
- [agilerl/algorithms/core/llm_ops/moe_lora.py:48-76]()
- [agilerl/algorithms/core/llm_ops/moe_lora.py:141-173]()
- [tests/test_algorithms/test_llm_ops/test_moe_lora.py:46-62]()
- [tests/test_algorithms/test_llm_ops/test_moe_lora.py:64-87]()

## Fused Loss and Log-Prob Kernels

AgileRL leverages fused kernels for efficient calculation of policy gradient loss and log-probabilities, especially in LLM post-training. These kernels are designed to avoid materializing large intermediate tensors, which is crucial for memory efficiency.

### Fused Log-Prob Computation

The `fused_linear_logprobs_chunked` function computes per-token target log-probabilities directly from last-hidden-states without materializing the full `(B, T, V)` logits slab [agilerl/algorithms/core/llm_ops/fused_logprobs.py:135-141](). Instead, it operates over bounded `(chunk_rows, V)` tiles, reducing memory footprint. This is used for both no-gradient old/reference passes and gradient-enabled forward passes [agilerl/algorithms/core/llm_ops/fused_logprobs.py:147-151]().

The `_fused_logprob_chunk` function performs the per-token log-probability calculation for a single chunk of hidden states. It is designed to be functional and safe for `torch.compile` and autograd recomputation [agilerl/algorithms/core/llm_ops/fused_logprobs.py:48-79](). The `_fused_logprob_chunk_dispatch` function handles dispatching to a compiled version of `_fused_logprob_chunk` on CUDA devices, with a fallback to eager execution if compilation fails or the device is not CUDA [agilerl/algorithms/core/llm_ops/fused_logprobs.py:104-132]().

### Fused Policy Gradient Loss

The `llm_policy_loss_fn` calculates the per-chunk policy and KL loss at token, turn, or trajectory ratio granularity [agilerl/algorithms/core/llm_ops/fused_loss.py:80-82](). This function is wrapped by `LigerFusedLinearPolicyLossFunction` (if `liger-kernel` is installed), which provides a chunked forward and backward pass [agilerl/algorithms/core/llm_ops/fused_loss.py:83-85](). This prevents the `(B, T, V)` logits tensor from being materialized during gradient computation, similar to the log-prob fusion [agilerl/algorithms/core/llm_ops/fused_loss.py:13-16]().

The `importance_sampling_level` parameter (`"token"`, `"turn"`, or `"trajectory"`) determines how log-ratios are pooled and how advantages are applied [agilerl/algorithms/core/llm_ops/fused_loss.py:135-137](). The `calculate_k3_kl` function, re-exported from `agilerl.utils.llm_utils`, is used for KL-divergence estimation [agilerl/algorithms/core/llm_ops/fused_loss.py:20-22]().

#### Fused Loss and Logprobs Process

```mermaid
graph TD
    subgraph "Fused Loss and Logprobs"
        A[Hidden States (B, T, H)] --> B[LM Head Weight (V, H)]
        B --> C[LM Head Bias (V)]
        A --> D[Target Token IDs (B, T)]
        D --> E[Flatten Hidden States (N, H)]
        E --> F[Flatten Target IDs (N)]
        F --> G{Chunked Processing}
        G -- "Chunk 1" --> H[h_chunk, target_chunk]
        H --> I[Fused Logprob Chunk Kernel]
        I --> J[Per-token Logprobs (chunk_rows)]
        G -- "..." --> K[...]
        J --> L[Concatenate Logprobs (N)]
        L --> M[Reshape Logprobs (B, T)]
        M --> N[Attention Mask (B, T)]
        N --> O[Advantages (B, T) or (B, max_turns) or (B, 1)]
        O --> P[Old/Ref Logprobs (B, T)]
        P --> Q[LLM Policy Loss Function]
        Q --> R[Loss & Metrics]
    end
```
Sources:
- [agilerl/algorithms/core/llm_ops/fused_logprobs.py:48-79]()
- [agilerl/algorithms/core/llm_ops/fused_logprobs.py:104-132]()
- [agilerl/algorithms/core/llm_ops/fused_logprobs.py:135-141]()
- [agilerl/algorithms/core/llm_ops/fused_logprobs.py:147-151]()
- [agilerl/algorithms/core/llm_ops/fused_loss.py:13-16]()
- [agilerl/algorithms/core/llm_ops/fused_loss.py:20-22]()
- [agilerl/algorithms/core/llm_ops/fused_loss.py:80-82]()
- [agilerl/algorithms/core/llm_ops/fused_loss.py:83-85]()
- [agilerl/algorithms/core/llm_ops/fused_loss.py:135-137]()

## vLLM Colocation

AgileRL supports colocating the vLLM rollout engine with the trainer on the same GPU. This is achieved by having both components load their own (quantized) base models and taking turns using the GPU.

During rollout, the trainer's base model is offloaded to the CPU (`offload_trainer_during_rollout` is on by default for colocated trainers) to free up GPU memory for vLLM. Between rollout and training, vLLM is put to sleep using `sleep(level=1)`, which backs its base model up to host RAM and frees the KV cache. The trainer's base is then moved back to the GPU for the training step. `wake_up()` restores vLLM's base before the next rollout [docs/llm_finetuning/quantization.rst:90-105](). This mechanism requires vLLM `>= 0.22` (AgileRL pins `>=0.23`) [docs/llm_finetuning/quantization.rst:107-111]().

This approach ensures that only the small LoRA adapter weights are exported from the trainer and loaded into vLLM at each step, keeping the per-step synchronization cheap [docs/llm_finetuning/quantization.rst:80-86]().

## LoRA Merging

AgileRL provides utilities to merge LoRA adapters into a Hugging Face model checkpoint. This process writes adapter-free Hugging Face weights without assembling a full state dictionary, which is beneficial for deployment and sharing.

The `export_merged_pretrained` function handles the merging process. It can operate on a live PEFT-wrapped model or replay from a saved PEFT adapter directory and a base model path [agilerl/utils/lora_merge.py:133-141](). The function writes the merged model to an `output_dir`, including `config.json`, safetensors, and optional tokenizer files [agilerl/utils/lora_merge.py:145-148]().

The merging process involves iterating through the model's parameters. For LoRA-wrapped modules, the base weight or bias is merged with the adapter's delta. For other parameters, they are copied directly [agilerl/utils/lora_merge.py:62-70](). The `BaseWeightStore` class provides lazy loading of CPU tensors from a safetensors Hugging Face checkpoint, supporting both single and sharded weight files [agilerl/utils/lora_merge.py:73-130]().

After merging, `write_merged_completeness_files` creates an `arena_artifact_manifest.json` and a `.complete` marker file, which contain hashes and sizes of the exported files to ensure integrity [agilerl/utils/lora_merge.py:40-43]().

### LoRA Merging Process

```mermaid
graph TD
    subgraph "LoRA Merging"
        A[PEFT-Wrapped Model (Live) or Adapter Path + Base Model Path (Replay)] --> B{export_merged_pretrained}
        B --> C[Identify LoRA Layers]
        C --> D[Iterate through Model Parameters]
        D -- "LoRA-Wrapped Module" --> E[Merge Base Weight/Bias with LoRA Delta]
        D -- "Other Parameter" --> F[Copy Parameter Directly]
        E --> G[Collect Merged/Copied Tensors]
        F --> G
        G --> H[Shard and Save to Safetensors]
        H --> I[Write config.json, tokenizer, etc.]
        I --> J[Write arena_artifact_manifest.json]
        J --> K[Write .complete Marker]
        K --> L[Merged Hugging Face Checkpoint]
    end
```
Sources:
- [agilerl/utils/lora_merge.py:40-43]()
- [agilerl/utils/lora_merge.py:62-70]()
- [agilerl/utils/lora_merge.py:73-130]()
- [agilerl/utils/lora_merge.py:133-141]()
- [agilerl/utils/lora_merge.py:145-148]()

## Quantization Options

Quantization in AgileRL focuses on reducing the memory footprint of LLMs by storing weights at lower numerical precision, typically 8-bit integers or 4-bit floats. This is crucial for fitting larger models on smaller GPUs and leaving headroom for other training components like optimizer states, gradients, activations, and the vLLM KV cache [docs/llm_finetuning/quantization.rst:6-10]().

AgileRL uses `bitsandbytes` for quantizing the Hugging Face trainer and pairs it with a matching `bitsandbytes`-quantized vLLM rollout engine [docs/llm_finetuning/quantization.rst:11-15]().

### QLoRA

QLoRA (Quantized LoRA) is the primary quantization strategy. It involves quantizing the base model to 4-bit NF4 (NormalFloat 4-bit) and keeping it frozen, while the LoRA adapters are trained at full precision (BF16) [docs/llm_finetuning/quantization.rst:46-49](). This approach offers negligible quality cost while significantly reducing memory usage [docs/llm_finetuning/quantization.rst:46-49]().

To enable QLoRA, a `transformers.BitsAndBytesConfig` is passed as `quantization_config` to any LLM algorithm (e.g., `GRPO`, `LLMPPO`, `SFT`, `DPO`, `LLMREINFORCE`). The base model is quantized during loading, and PEFT's k-bit preprocessing prepares it for LoRA training [docs/llm_finetuning/quantization.rst:128-133]().

### Quantization in Trainer vs. Rollout

AgileRL decouples the quantization of the trainer and the rollout engine:

| Component | Weight Quantization | What is Synced |
| :-------- | :------------------ | :------------- |
| Trainer (Hugging Face) | `bitsandbytes`: `int8` or `nf4` (4-bit) | Trains the BF16 LoRA adapters |
| Rollout (vLLM) | `bitsandbytes` (AgileRL-validated); other vLLM methods (AWQ, GPTQ, ...) forward verbatim via `VLLMConfig.quantization` but are not validated here | Receives **only** the LoRA adapters each step; base weights are never re-uploaded |

The quantized base weights remain frozen in 4-bit and are never dequantized, merged, or re-uploaded, ensuring cheap per-step synchronization [docs/llm_finetuning/quantization.rst:80-86]().

### `llm_utils`

The `agilerl.utils.llm_utils` module contains various utilities supporting LLM operations, including:
- `expert_lora_vllm_key_map`: Maps expert LoRA keys for vLLM integration [tests/test_algorithms/test_llm_ops/test_moe_lora.py:36-37]().
- `filter_peft_state_dict_for_vllm_lora`: Filters PEFT state dictionaries for vLLM LoRA [tests/test_algorithms/test_llm_ops/test_moe_lora.py:38-39]().
- `calculate_k3_kl`: Calculates the K3 KL-divergence, used in fused loss functions [agilerl/algorithms/core/llm_ops/fused_loss.py:20-22]().

Sources:
- [agilerl/algorithms/core/llm_ops/fused_loss.py:20-22]()
- [docs/llm_finetuning/quantization.rst:6-10]()
- [docs/llm_finetuning/quantization.rst:11-15]()
- [docs/llm_finetuning/quantization.rst:46-49]()
- [docs/llm_finetuning/quantization.rst:80-86]()
- [docs/llm_finetuning/quantization.rst:90-105]()
- [docs/llm_finetuning/quantization.rst:107-111]()
- [docs/llm_finetuning/quantization.rst:128-133]()
- [tests/test_algorithms/test_llm_ops/test_moe_lora.py:36-39]()

---

# Page: Model Architectures and Runtime Dispatch

# Model Architectures and Runtime Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/architectures/__init__.py](agilerl/architectures/__init__.py)
- [agilerl/architectures/catalog.py](agilerl/architectures/catalog.py)
- [agilerl/architectures/gptoss/__init__.py](agilerl/architectures/gptoss/__init__.py)
- [agilerl/architectures/gptoss/experts.py](agilerl/architectures/gptoss/experts.py)
- [agilerl/architectures/nemotron_h/__init__.py](agilerl/architectures/nemotron_h/__init__.py)
- [agilerl/architectures/nemotron_h/mamba.py](agilerl/architectures/nemotron_h/mamba.py)
- [agilerl/architectures/runtime.py](agilerl/architectures/runtime.py)
- [tests/test_architectures/gptoss/__init__.py](tests/test_architectures/gptoss/__init__.py)
- [tests/test_architectures/gptoss/test_experts.py](tests/test_architectures/gptoss/test_experts.py)
- [tests/test_architectures/nemotron_h/test_fused_path_gradient_flow.py](tests/test_architectures/nemotron_h/test_fused_path_gradient_flow.py)
- [tests/test_architectures/nemotron_h/test_mamba.py](tests/test_architectures/nemotron_h/test_mamba.py)
- [tests/test_architectures/test_dispatch.py](tests/test_architectures/test_dispatch.py)
- [tests/test_architectures/test_runtime_config.py](tests/test_architectures/test_runtime_config.py)
- [tests/test_components/test_llm_rollout_data.py](tests/test_components/test_llm_rollout_data.py)

</details>



This page details the `agilerl/architectures` module, which provides a catalog of model-specific runtime configurations and mechanisms for dispatching architecture-specific patches. This includes configurations for various LLM families like Nemotron-H, Mamba, and GPT-OSS, covering aspects such as attention implementation, vLLM settings, and custom patching for performance or compatibility.

## Architecture Catalog and Runtime Configuration

The core of the architecture dispatch system is the `FAMILY_RUNTIME_CONFIGS` dictionary, defined in `agilerl/architectures/catalog.py` [agilerl/architectures/catalog.py:70-78](). This dictionary maps Hugging Face `model_type` strings to `ModelRuntimeConfig` objects. Each `ModelRuntimeConfig` [agilerl/architectures/runtime.py:81-94]() encapsulates runtime settings for a specific model family, including:

*   `VllmRuntimeConfig` [agilerl/architectures/runtime.py:13-27](): Specifies vLLM engine keyword arguments, such as `mamba_cache_mode`, `max_num_batched_tokens`, and `reasoning_parser`.
*   `TrainerRuntimeConfig` [agilerl/architectures/runtime.py:30-40](): Contains `from_pretrained` keyword arguments for the Hugging Face `Trainer`, like `attn_implementation` and `trust_remote_code`.
*   `PatchRuntimeConfig` [agilerl/architectures/runtime.py:56-65](): Defines architecture-specific patches, including an `install` callable and `MambaPatchConfig` [agilerl/architectures/runtime.py:43-54]() for Mamba-specific settings.
*   `LanguageTowerRuntimeConfig` [agilerl/architectures/runtime.py:68-79](): Provides vLLM language-tower mappings, including `hf_overrides` and `model_class_overrides` for custom vLLM classes.

The `family_runtime` function [agilerl/architectures/catalog.py:87-92]() is responsible for retrieving the appropriate `ModelRuntimeConfig` for a given model. It first determines the `model_type` using `pretrained_model_type` [agilerl/architectures/catalog.py:81-85](), which reads the `config.json` of the pretrained model. If a specific `model_type` is not found in `FAMILY_RUNTIME_CONFIGS`, it returns a default `ModelRuntimeConfig` with empty settings.

### Example Configurations

Here are some examples of how different model families are configured:

*   **Nemotron-H**:
    *   `attn_implementation`: `"flash_attention_2"` [agilerl/architectures/catalog.py:27-28]()
    *   `trust_remote_code`: `True` [agilerl/architectures/catalog.py:29]()
    *   vLLM settings: `mamba_cache_mode="align"`, `max_num_batched_tokens=8192`, `reasoning_parser="nemotron_v3"`, `enable_prefix_caching=True` [agilerl/architectures/catalog.py:31-35]()
    *   Patch: `install_mamba_patches` [agilerl/architectures/catalog.py:38]() with `MambaPatchConfig` [agilerl/architectures/catalog.py:39-41]()
*   **Nemotron-H Omni**: Inherits Nemotron-H settings and adds specific `LanguageTowerRuntimeConfig` for multimodal capabilities [agilerl/architectures/catalog.py:45-60]().
*   **Gemma (SWA) and GPT-OSS**:
    *   `attn_implementation`: `"flex_attention"` [agilerl/architectures/catalog.py:63](), [agilerl/architectures/catalog.py:67]()

```mermaid
graph TD
    A[User Request: model_name_or_path] --> B{pretrained_model_type(model_name_or_path)}
    B --> C[Read config.json]
    C --> D[Extract "model_type"]
    D --> E{FAMILY_RUNTIME_CONFIGS.get(model_type)}
    E -- Found --> F[ModelRuntimeConfig for model_type]
    E -- Not Found --> G[Default ModelRuntimeConfig()]
    F --> H[VllmRuntimeConfig]
    F --> I[TrainerRuntimeConfig]
    F --> J[PatchRuntimeConfig]
    F --> K[LanguageTowerRuntimeConfig]
    G --> H
    G --> I
    G --> J
    G --> K
```
**Diagram 1: Model Runtime Configuration Dispatch Flow**

Sources:
- [agilerl/architectures/catalog.py:70-78]()
- [agilerl/architectures/catalog.py:87-92]()
- [agilerl/architectures/catalog.py:81-85]()
- [agilerl/architectures/runtime.py:81-94]()
- [agilerl/architectures/runtime.py:13-27]()
- [agilerl/architectures/runtime.py:30-40]()
- [agilerl/architectures/runtime.py:56-65]()
- [agilerl/architectures/runtime.py:43-54]()
- [agilerl/architectures/runtime.py:68-79]()
- [agilerl/architectures/catalog.py:27-28]()
- [agilerl/architectures/catalog.py:29]()
- [agilerl/architectures/catalog.py:31-35]()
- [agilerl/architectures/catalog.py:38]()
- [agilerl/architectures/catalog.py:39-41]()
- [agilerl/architectures/catalog.py:45-60]()
- [agilerl/architectures/catalog.py:63]()
- [agilerl/architectures/catalog.py:67]()

## Runtime Patch Dispatch

The `install_family_patches` function [agilerl/architectures/__init__.py:47-62]() is the entry point for applying architecture-specific patches. It takes a `model_type` and an optional `model` object. It retrieves the `ModelRuntimeConfig` for the given `model_type` and, if the `patch.install` callable is defined, it invokes it with the `PatchRuntimeConfig` and the `model`.

This mechanism allows for dynamic application of optimizations or workarounds based on the detected model architecture.

```mermaid
graph TD
    A[Call install_family_patches(model_type, model)] --> B{Get ModelRuntimeConfig for model_type}
    B --> C{Is runtime.patch.install defined?}
    C -- Yes --> D[Call runtime.patch.install(runtime.patch, model)]
    C -- No --> E[Return (no-op)]
```
**Diagram 2: Family Patch Installation Flow**

Sources:
- [agilerl/architectures/__init__.py:47-62]()

### Nemotron-H Mamba Patches

For Nemotron-H models, the `install_mamba_patches` function [agilerl/architectures/nemotron_h/mamba.py:380-390]() is dispatched. This function applies two main patches to the `NemotronHMamba2Mixer` class:

1.  **Fused Path Patch (`patch_nemotron_mamba_fused_path`)**: This patch ensures that the Mamba2 mixer uses the memory-efficient fused path for its operations. It modifies the `__init__` method of the mixer to set `use_mem_eff_path` to `True` if the `MambaPatchConfig.fused_path` is enabled [agilerl/architectures/nemotron_h/mamba.py:400-401](). It also includes logic to handle cases where the mixer class might not have the `use_mem_eff_path` attribute initially [agilerl/architectures/nemotron_h/mamba.py:403-404]().
    *   **LoRA Gradient Flow**: This patch is crucial for ensuring correct LoRA gradient flow through the Mamba2 mixer's kernels. Without it, the `out_proj` LoRA layers might not receive gradients, as the fused kernel path starves them [tests/test_architectures/nemotron_h/test_fused_path_gradient_flow.py:138-151](). The patch ensures that even with the fused kernel, `in_proj` LoRA gradients are correctly propagated [tests/test_architectures/nemotron_h/test_fused_path_gradient_flow.py:153-167]().
    *   **CUDA Kernel Stubs**: For testing and debugging, the system can route the mixer through `cuda_kernels_forward` with CPU kernel stubs, allowing for gradient flow analysis without a GPU [tests/test_architectures/nemotron_h/test_fused_path_gradient_flow.py:99-111]().
2.  **Stream Ordering Patch (`patch_nemotron_mamba_stream_ordering`)**: This patch addresses potential issues with CUDA stream ordering in the Mamba2 mixer, particularly when using `torch.distributed.tensor.DTensor` [agilerl/architectures/nemotron_h/mamba.py:600-601](). It wraps the `forward` method of the mixer to ensure that operations on `DTensor`s are correctly synchronized across CUDA streams, preventing deadlocks or incorrect results [agilerl/architectures/nemotron_h/mamba.py:603-604]().

The `_resolve_mixer_class` function [agilerl/architectures/nemotron_h/mamba.py:90-109]() dynamically resolves the mixer class from a dotted path, allowing the patches to be applied even if the `transformers` class is not available at import time.

Sources:
- [agilerl/architectures/nemotron_h/mamba.py:380-390]()
- [agilerl/architectures/nemotron_h/mamba.py:400-401]()
- [agilerl/architectures/nemotron_h/mamba.py:403-404]()
- [tests/test_architectures/nemotron_h/test_fused_path_gradient_flow.py:138-151]()
- [tests/test_architectures/nemotron_h/test_fused_path_gradient_flow.py:153-167]()
- [tests/test_architectures/nemotron_h/test_fused_path_gradient_flow.py:99-111]()
- [agilerl/architectures/nemotron_h/mamba.py:600-601]()
- [agilerl/architectures/nemotron_h/mamba.py:603-604]()
- [agilerl/architectures/nemotron_h/mamba.py:90-109]()

### GPT-OSS Expert Kernels

For GPT-OSS models, the `agilerl.architectures.gptoss.experts` module provides specialized kernels for handling expert layers, particularly in Mixture-of-Experts (MoE) architectures.

The `is_gpt_oss_experts_module` function [agilerl/architectures/gptoss/experts.py:11-12]() checks if a given `nn.Module` conforms to the expected layout of a GPT-OSS experts module. This involves verifying the presence and shape of specific parameters like `gate_up_proj`, `gate_up_proj_bias`, `down_proj`, and `down_proj_bias`, as well as attributes like `alpha` and `limit` [tests/test_architectures/gptoss/test_experts.py:19-34]().

The `expert_matmul_loop` function [agilerl/architectures/gptoss/experts.py:10]() provides a loop-based implementation for expert matrix multiplication. It can handle both regular `torch.Tensor` and `DTensor` inputs, extracting the local shard for `DTensor`s before performing the computation [tests/test_architectures/gptoss/test_experts.py:77-95](). This is crucial for distributed training scenarios where expert weights might be sharded across multiple devices.

Sources:
- [agilerl/architectures/gptoss/experts.py:11-12]()
- [tests/test_architectures/gptoss/test_experts.py:19-34]()
- [agilerl/architectures/gptoss/experts.py:10]()
- [tests/test_architectures/gptoss/test_experts.py:77-95]()

---

# Page: Training Framework

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/ilql.py](agilerl/algorithms/ilql.py)
- [agilerl/training/train_bandits.py](agilerl/training/train_bandits.py)
- [agilerl/training/train_off_policy.py](agilerl/training/train_off_policy.py)
- [agilerl/training/train_offline.py](agilerl/training/train_offline.py)
- [agilerl/training/train_on_policy.py](agilerl/training/train_on_policy.py)
- [agilerl/training/trainer.py](agilerl/training/trainer.py)
- [agilerl/utils/log_utils.py](agilerl/utils/log_utils.py)
- [docs/api/train.rst](docs/api/train.rst)
- [tests/test_models/test_pydantic_models.py](tests/test_models/test_pydantic_models.py)
- [tests/test_train/test_trainer.py](tests/test_train/test_trainer.py)

</details>



AgileRL's Training Framework provides the core orchestration system that coordinates reinforcement learning training across different paradigms. It serves as the central hub that integrates algorithms, evolutionary hyperparameter optimization, neural networks, and data management components into unified training loops.

This framework handles five main training paradigms: on-policy, off-policy, offline, multi-agent, and LLM fine-tuning. For specific algorithm implementations, see [Reinforcement Learning Algorithms](#2). For evolutionary optimization details, see [Training Framework](#4).

## Training Framework Architecture

The Training Framework consists of specialized training functions that orchestrate different RL paradigms while maintaining a consistent interface for evolutionary hyperparameter optimization.

### Core Training Functions

```mermaid
graph TB
    subgraph "Training Framework Entry Points"
        TRAIN_ON["train_on_policy()"]
        TRAIN_OFF["train_off_policy()"]
        TRAIN_OFFLINE["train_offline()"]
        TRAIN_MA_ON["train_multi_agent_on_policy()"]
        TRAIN_MA_OFF["train_multi_agent_off_policy()"]
        TRAIN_LLM_ROLLOUT["train_llm_rollout()"]
        TRAIN_LLM_DATASET["train_llm_dataset()"]
        TRAIN_BANDITS["train_bandits()"]
    end

    subgraph "Common Infrastructure"
        SELECTION_STRATEGY["SelectionStrategyProtocol"]
        TOURNAMENT["TournamentSelection"]
        MUTATIONS["Mutations"]
        CHECKPOINT["save_population_checkpoint()"]
        LOGGERS["init_loggers()"]
        RUN_EVO["run_selection_and_mutation()"]
    end

    subgraph "Algorithm Integration"
        POP["Population of Agents"]
        ALGO_INTERFACE["Algorithm.learn()"]
        ALGO_TEST["Algorithm.test()"]
    end

    subgraph "Data Management"
        ENV["Environment Interface"]
        MEMORY["ReplayBuffer"]
        SAMPLER["Sampler"]
        DATASET["ReplayDataset"]
    end

    TRAIN_ON --> SELECTION_STRATEGY
    TRAIN_OFF --> SELECTION_STRATEGY
    TRAIN_OFFLINE --> SELECTION_STRATEGY
    TRAIN_MA_ON --> SELECTION_STRATEGY
    TRAIN_MA_OFF --> SELECTION_STRATEGY
    TRAIN_LLM_ROLLOUT --> SELECTION_STRATEGY
    TRAIN_LLM_DATASET --> SELECTION_STRATEGY
    TRAIN_BANDITS --> SELECTION_STRATEGY

    TRAIN_ON --> MUTATIONS
    TRAIN_OFF --> MUTATIONS
    TRAIN_OFFLINE --> MUTATIONS
    TRAIN_MA_ON --> MUTATIONS
    TRAIN_MA_OFF --> MUTATIONS
    TRAIN_LLM_ROLLOUT --> MUTATIONS
    TRAIN_LLM_DATASET --> MUTATIONS
    TRAIN_BANDITS --> MUTATIONS

    SELECTION_STRATEGY --> RUN_EVO
    MUTATIONS --> RUN_EVO

    TRAIN_ON --> POP
    TRAIN_OFF --> POP
    TRAIN_OFFLINE --> POP
    TRAIN_MA_ON --> POP
    TRAIN_MA_OFF --> POP
    TRAIN_LLM_ROLLOUT --> POP
    TRAIN_LLM_DATASET --> POP
    TRAIN_BANDITS --> POP

    POP --> ALGO_INTERFACE
    POP --> ALGO_TEST

    TRAIN_OFF --> MEMORY
    TRAIN_OFFLINE --> MEMORY
    TRAIN_BANDITS --> MEMORY

    MEMORY --> SAMPLER
    SAMPLER --> DATASET

    TRAIN_ON --> ENV
    TRAIN_OFF --> ENV
    TRAIN_OFFLINE --> ENV
    TRAIN_MA_ON --> ENV
    TRAIN_MA_OFF --> ENV
    TRAIN_LLM_ROLLOUT --> ENV
    TRAIN_LLM_DATASET --> ENV
    TRAIN_BANDITS --> ENV

    TRAIN_ON --> CHECKPOINT
    TRAIN_OFF --> CHECKPOINT
    TRAIN_OFFLINE --> CHECKPOINT
    TRAIN_MA_ON --> CHECKPOINT
    TRAIN_MA_OFF --> CHECKPOINT
    TRAIN_LLM_ROLLOUT --> CHECKPOINT
    TRAIN_LLM_DATASET --> CHECKPOINT
    TRAIN_BANDITS --> CHECKPOINT

    TRAIN_ON --> LOGGERS
    TRAIN_OFF --> LOGGERS
    TRAIN_OFFLINE --> LOGGERS
    TRAIN_MA_ON --> LOGGERS
    TRAIN_MA_OFF --> LOGGERS
    TRAIN_LLM_ROLLOUT --> LOGGERS
    TRAIN_LLM_DATASET --> LOGGERS
    TRAIN_BANDITS --> LOGGERS
```

Sources:
- [agilerl/training/train_on_policy.py:41-69]()
- [agilerl/training/train_off_policy.py:37-48]()
- [agilerl/training/train_offline.py:30-40]()
- [agilerl/training/train_bandits.py:23-32]()
- [agilerl/utils/utils.py:25-28]()
- [docs/api/train.rst:28-50]()

### Training Function Interface

All training functions share a consistent interface that enables seamless integration with evolutionary hyperparameter optimization:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env` | `gym.Env` | Training environment |
| `env_name` | `str` | Environment identifier |
| `algo` | `str` | Algorithm name |
| `pop` | `List[Algorithm]` | Population of agents |
| `max_steps` | `int` | Maximum training steps |
| `evo_steps` | `int` | Evolution frequency |
| `selection_strategy` | `SelectionStrategyProtocol` | Selection mechanism for evolution |
| `mutation` | `Mutations` | Mutation operators |
| `accelerator` | `Accelerator` | Distributed training support |

Sources:
- [agilerl/training/train_on_policy.py:41-69]()
- [agilerl/training/train_off_policy.py:123-155]()
- [agilerl/training/train_offline.py:67-98]()
- [agilerl/training/train_bandits.py:37-66]()

## Training Paradigm Implementation

### Training Loop Structure

Each training paradigm follows a consistent structure while adapting to specific requirements. The `train_on_policy` function, for example, iterates through steps, collects rollouts, learns from experiences, and periodically evaluates and evolves the population [agilerl/training/train_on_policy.py:199-314](). Similarly, `train_off_policy` manages experience replay and learning steps [agilerl/training/train_off_policy.py:235-511]().

```mermaid
graph TD
    START["Initialize Training"] --> SETUP["Setup Environment & Population"]
    SETUP --> PREMUT["Pre-training Mutation"]
    PREMUT --> LOOP_START["Training Loop Start"]

    LOOP_START --> POP_LOOP["For Each Agent in Population"]
    POP_LOOP --> COLLECT["Collect Experiences"]
    COLLECT --> LEARN["Agent.learn()"]
    LEARN --> NEXT_AGENT["Next Agent"]
    NEXT_AGENT --> POP_LOOP

    NEXT_AGENT --> EVAL["Evaluate Population"]
    EVAL --> FITNESS["Calculate Fitness Scores"]
    FITNESS --> TARGET_CHECK{"Target Reached?"}

    TARGET_CHECK -->|"Yes"| END["Training Complete"]
    TARGET_CHECK -->|"No"| EVO_CHECK{"Evolution Time?"}

    EVO_CHECK -->|"Yes"| SELECTION["selection_strategy.select()"]
    SELECTION --> MUTATE["mutation.mutation()"]
    MUTATE --> CHECKPOINT["Save Checkpoints"]

    EVO_CHECK -->|"No"| CHECKPOINT
    CHECKPOINT --> LOOP_START
```

Sources:
- [agilerl/training/train_on_policy.py:199-314]()
- [agilerl/training/train_off_policy.py:235-511]()
- [agilerl/training/train_offline.py:245-345]()
- [agilerl/training/train_bandits.py:170-319]()

### Experience Collection Patterns

Different paradigms handle experience collection distinctly:

```mermaid
graph LR
    subgraph "On-Policy Pattern"
        ON_ENV["env.step()"] --> ON_BATCH["Collect Rollouts (collect_rollouts)"]
        ON_BATCH --> ON_LEARN["Immediate Learning (agent.learn())"]
    end

    subgraph "Off-Policy Pattern"
        OFF_ENV["env.step()"] --> OFF_BUFFER["ReplayBuffer.add()"]
        OFF_BUFFER --> OFF_SAMPLE["Sampler.sample()"]
        OFF_SAMPLE --> OFF_LEARN["Deferred Learning (agent.learn())"]
    end

    subgraph "Offline Pattern"
        DATASET["Static Dataset (HDF5/Minari)"] --> PRE_FILL["Pre-fill ReplayBuffer (load_offline_transitions)"]
        PRE_FILL --> OFFLINE_SAMPLE["Sampler.sample()"]
        OFFLINE_SAMPLE --> OFFLINE_LEARN["Learning Only (agent.learn())"]
    end

    subgraph "Bandit Pattern"
        BANDIT_CONTEXT["Context"] --> BANDIT_ACTION["Action Selection"]
        BANDIT_ACTION --> BANDIT_REWARD["Immediate Reward"]
        BANDIT_REWARD --> BANDIT_BUFFER["ReplayBuffer.add()"]
        BANDIT_BUFFER --> BANDIT_LEARN["Learn from Buffer (agent.learn())"]
    end
```

Sources:
- [agilerl/training/train_on_policy.py:212-296]()
- [agilerl/training/train_off_policy.py:255-408]()
- [agilerl/training/train_offline.py:45-65]()
- [agilerl/training/train_offline.py:173-207]()
- [agilerl/training/train_bandits.py:208-239]()

## Integration with Evolutionary Components

### Population Management Flow

The training framework integrates evolutionary hyperparameter optimization through a standardized flow. The `create_population_from_spec` utility function initializes the population [tests/test_train/test_trainer.py:70](), and `run_selection_and_mutation` orchestrates the evolutionary steps [agilerl/utils/utils.py:25-28]().

```mermaid
graph TD
    INIT_POP["create_population_from_spec()"] --> TRAIN_CYCLE["Training Cycle"]

    TRAIN_CYCLE --> AGENT_LOOP["For Each Agent"]
    AGENT_LOOP --> EXPERIENCE["Collect Experiences"]
    EXPERIENCE --> AGENT_LEARN["agent.learn()"]
    AGENT_LEARN --> NEXT["Next Agent"]
    NEXT --> AGENT_LOOP

    NEXT --> EVAL_POP["Evaluate Population"]
    EVAL_POP --> RUN_EVO["run_selection_and_mutation()"]
    RUN_EVO --> SELECTION_STRATEGY["SelectionStrategyProtocol.select()"]
    SELECTION_STRATEGY --> MUTATION_OP["Mutations.mutation()"]

    MUTATION_OP --> NEW_POP["Updated Population"]
    NEW_POP --> SAVE_ELITE["save_elite()"]
    SAVE_ELITE --> TRAIN_CYCLE

    subgraph "Mutation Types Applied"
        ARCH_MUT["Architecture Mutation"]
        PARAM_MUT["Parameter Mutation"]
        HP_MUT["Hyperparameter Mutation"]
        ACT_MUT["Activation Mutation"]
        NO_MUT["No Mutation"]
    end

    MUTATION_OP --> ARCH_MUT
    MUTATION_OP --> PARAM_MUT
    MUTATION_OP --> HP_MUT
    MUTATION_OP --> ACT_MUT
    MUTATION_OP --> NO_MUT
```

Sources:
- [agilerl/training/train_on_policy.py:314]()
- [agilerl/training/train_off_policy.py:511]()
- [agilerl/utils/utils.py:25-28]()
- [tests/test_train/test_trainer.py:70]()

### Distributed Training Integration

The framework supports distributed training through `HuggingFace Accelerate`. The `Accelerator` object is passed to the training functions [agilerl/training/train_on_policy.py:65](), which then use it to prepare models and data loaders for distributed execution. Logging is also handled in a distributed-aware manner using `DistributeCombineLogs` [agilerl/utils/log_utils.py:16-20]().

```mermaid
graph TB
    ACCELERATOR["Accelerator()"] --> PREPARE["accelerator.prepare()"]
    PREPARE --> DIST_DATA["Distributed DataLoader"]
    PREPARE --> DIST_MODEL["Distributed Models"]

    DIST_DATA --> SAMPLER_DIST["Sampler(distributed=True)"]
    DIST_MODEL --> AGENT_TRAIN["Distributed Agent Training"]

    AGENT_TRAIN --> SYNC1["accelerator.wait_for_everyone()"]
    SYNC1 --> MAIN_PROCESS["accelerator.is_main_process"]

    MAIN_PROCESS -->|"True"| EVOLUTION["Selection & Mutation"]
    MAIN_PROCESS -->|"False"| WAIT["Wait for Evolution"]

    EVOLUTION --> SAVE_MODELS["Save Population"]
    WAIT --> LOAD_MODELS["Load Population"]

    SAVE_MODELS --> SYNC2["accelerator.wait_for_everyone()"]
    LOAD_MODELS --> SYNC2
    SYNC2 --> AGENT_TRAIN
```

Sources:
- [agilerl/training/train_on_policy.py:65]()
- [agilerl/training/train_off_policy.py:152]()
- [agilerl/training/train_offline.py:95]()
- [agilerl/utils/log_utils.py:16-20]()

## Monitoring and Checkpointing

### Logging Integration

The framework provides comprehensive logging through Weights & Biases and TensorBoard, initialized via `init_loggers` [agilerl/utils/utils.py:26](). The `DistributeCombineLogs` class handles log accumulation and gathering in distributed environments [agilerl/utils/log_utils.py:16-20]().

| Metric Category | Tracked Values |
|-----------------|----------------|
| Training Progress | `global_step`, `fps`, `train/mean_score` |
| Evaluation | `eval/mean_fitness`, `eval/best_fitness` |
| Population Stats | Individual agent losses, entropy values |
| Evolution | Agent indices, mutation types, step counts |

Sources:
- [agilerl/training/train_on_policy.py:314]()
- [agilerl/training/train_off_policy.py:448-507]()
- [agilerl/utils/utils.py:26]()
- [agilerl/utils/log_utils.py:16-20]()

### Checkpoint Management

Checkpoints are managed by the `save_population_checkpoint` function [agilerl/utils/utils.py:28](), which can save the entire population at specified intervals. The `overwrite_checkpoints` and `save_elite` parameters control the behavior of checkpointing [agilerl/training/train_on_policy.py:58-60]().

```mermaid
graph LR
    CHECKPOINT_FREQ["checkpoint"] --> CHECK_TIME{"Checkpoint Time?"}
    CHECK_TIME -->|"Yes"| SAVE_POP["save_population_checkpoint()"]
    SAVE_POP --> OVERWRITE_CHECK{"overwrite_checkpoints?"}

    OVERWRITE_CHECK -->|"True"| OVERWRITE["Overwrite Previous"]
    OVERWRITE_CHECK -->|"False"| TIMESTAMP["Add Timestamp"]

    OVERWRITE --> SAVED["Checkpoint Saved"]
    TIMESTAMP --> SAVED

    ELITE_FLAG["save_elite"] --> ELITE_CHECK{"Save Elite?"}
    ELITE_CHECK -->|"True"| ELITE_SAVE["Save Best Agent"]
    ELITE_CHECK -->|"False"| CONTINUE["Continue Training"]

    ELITE_SAVE --> ELITE_PATH["elite_path"]
```

Sources:
- [agilerl/training/train_on_policy.py:314]()
- [agilerl/training/train_off_policy.py:511]()
- [agilerl/utils/utils.py:28]()
- [agilerl/training/train_on_policy.py:58-60]()

---

# Page: Trainer, Manifests and Builders

# Trainer, Manifests and Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/builders/__init__.py](agilerl/builders/__init__.py)
- [agilerl/builders/base.py](agilerl/builders/base.py)
- [agilerl/builders/llm.py](agilerl/builders/llm.py)
- [agilerl/builders/multi_agent.py](agilerl/builders/multi_agent.py)
- [agilerl/builders/single_agent.py](agilerl/builders/single_agent.py)
- [agilerl/training/trainer.py](agilerl/training/trainer.py)
- [tests/test_algorithms/test_llms/test_ppo_llm.py](tests/test_algorithms/test_llms/test_ppo_llm.py)
- [tests/test_algorithms/test_llms/test_quantization.py](tests/test_algorithms/test_llms/test_quantization.py)
- [tests/test_algorithms/test_llms/test_reinforce_llm.py](tests/test_algorithms/test_llms/test_reinforce_llm.py)
- [tests/test_models/test_manifest.py](tests/test_models/test_manifest.py)
- [tests/test_models/test_pydantic_models.py](tests/test_models/test_pydantic_models.py)
- [tests/test_train/test_builders.py](tests/test_train/test_builders.py)
- [tests/test_train/test_trainer.py](tests/test_train/test_trainer.py)

</details>



This page details the core components responsible for orchestrating training runs in AgileRL. It covers the `LocalTrainer` and `Trainer` classes, the Pydantic models used for defining training configurations (manifests), and the builder classes that construct algorithms from these manifests. It also touches upon `trainer_utils` which provide helper functions for the training process.

## Trainer Orchestration

The `Trainer` class [agilerl/training/trainer.py:138-180]() serves as an abstract base class for evolutionary training in AgileRL. It defines the common interface and responsibilities for managing the training lifecycle, including algorithm and environment setup, hyperparameter optimization (HPO) components, and checkpointing.

The `LocalTrainer` [agilerl/training/trainer.py:65]() is a concrete implementation of the `Trainer` designed for local execution. It handles the end-to-end training process, from parsing manifests to running the evolutionary loop.

### Key Responsibilities of `Trainer` and `LocalTrainer`

*   **Manifest Parsing**: Both `Trainer` and `LocalTrainer` are initialized with a `TrainingManifest` [agilerl/training/trainer.py:47](), which encapsulates the entire training configuration.
*   **Algorithm Resolution**: The trainer resolves the appropriate algorithm class based on the `algorithm` field in the manifest [agilerl/training/trainer.py:98-117]().
*   **Environment Setup**: It initializes the training environment based on the `environment` specification in the manifest [agilerl/training/trainer.py:50-61]().
*   **HPO Component Initialization**: The trainer builds mutation and selection strategy components (e.g., `Mutations`, `TournamentSelection`, `MultiFrequencySelection`) from their respective specifications in the manifest [agilerl/training/trainer.py:83-85]().
*   **Population Creation**: It creates an initial population of agents based on the algorithm and network specifications [agilerl/training/trainer.py:85]().
*   **Replay Buffer Management**: For off-policy algorithms, it initializes replay buffers according to the `replay_buffer` specification [agilerl/training/trainer.py:84]().
*   **Checkpointing and Resumption**: It supports resuming training from a checkpoint or loading weights from a pre-trained model [agilerl/training/trainer.py:153-162]().

### Trainer Initialization Flow

The `LocalTrainer`'s `__init__` method orchestrates the setup of all necessary components.

```mermaid
graph TD
    A[LocalTrainer.__init__] --> B{Parse TrainingManifest};
    B --> C[Resolve Accelerator];
    C --> D[Make Environment];
    D --> E[Get Observation/Action Spaces];
    E --> F[Build Mutations];
    F --> G[Build Selection Strategy];
    G --> H[Create Population];
    H --> I[Build Replay Buffer];
    I --> J[Initialize Training Loop Arguments];
```

Sources:
* [agilerl/training/trainer.py:138-180]()
* [agilerl/training/trainer.py:65]()
* [agilerl/training/trainer.py:47]()
* [agilerl/training/trainer.py:98-117]()
* [agilerl/training/trainer.py:50-61]()
* [agilerl/training/trainer.py:83-85]()
* [agilerl/training/trainer.py:85]()
* [agilerl/training/trainer.py:84]()
* [agilerl/training/trainer.py:153-162]()

## Manifests: Pydantic Models for Configuration

AgileRL uses Pydantic models to define structured and validated configurations, known as "manifests." These manifests allow users to specify all aspects of a training run, from the algorithm and environment to HPO parameters and network architectures, typically through YAML files.

The primary manifest model is `TrainingManifest` [agilerl/models/manifest.py:51](). It aggregates various sub-specifications:

*   `algorithm`: An `AlgoSpec` [agilerl/models/manifest.py:36]() defining the reinforcement learning algorithm.
*   `environment`: An `EnvSpec` [agilerl/models/manifest.py:52]() defining the training environment.
*   `training`: A `TrainingSpec` [agilerl/models/training.py:56]() for general training parameters (e.g., `max_steps`, `pop_size`, `evo_steps`).
*   `mutation`: A `MutationSpec` [agilerl/models/hpo.py:26]() for defining mutation probabilities and hyperparameter ranges.
*   `selection_strategy`: A `SelectionStrategySpec` [agilerl/models/hpo.py:26]() for specifying the evolutionary selection mechanism (e.g., `TournamentSelectionSpec` [agilerl/models/hpo.py:26](), `MultiFrequencySelectionSpec` [agilerl/models/hpo.py:26]()).
*   `replay_buffer`: A `ReplayBufferSpec` [agilerl/models/training.py:56]() for configuring the replay memory.
*   `network`: A `NetworkSpec` [agilerl/models/networks.py:49]() for defining the neural network architecture.

### Example Manifest Structure

```yaml
# Example manifest.yaml
algorithm:
  name: PPO
  learn_step: 128
  net_config:
    encoder_config:
      arch: mlp
      hidden_size: [64, 64]
    head_config:
      arch: mlp
      hidden_size: [64]
environment:
  name: CartPole-v1
  num_envs: 8
training:
  max_steps: 1000000
  evo_steps: 10000
  pop_size: 4
mutation:
  probabilities:
    no_mut: 0.5
    params_mut: 0.3
    rl_hp_mut: 0.2
  mutation_sd: 0.05
selection_strategy:
  name: tournament
  tournament_size: 2
  elitism: true
replay_buffer:
  memory_size: 100000
```

### Network Specification (`NetworkSpec`)

The `NetworkSpec` [agilerl/models/networks.py:49]() allows for flexible definition of neural network architectures. It supports various types of networks, including:

*   `MlpSpec` [agilerl/models/networks.py:48]() for Multi-Layer Perceptrons.
*   `CnnSpec` [agilerl/models/networks.py:43]() for Convolutional Neural Networks.
*   `LstmSpec` [agilerl/models/networks.py:45]() for Long Short-Term Memory networks.
*   `MultiInputSpec` [agilerl/models/networks.py:47]() for networks with multiple input streams.
*   `SimbaSpec` [agilerl/models/networks.py:50]() for Simba networks.
*   `FinetuningNetworkSpec` [agilerl/models/networks.py:44]() for LLM finetuning.

These specifications include validators to ensure valid configurations, such as `min_max_validator` [tests/test_models/test_pydantic_models.py:93-102]() for hidden layer sizes and node counts. The `normalize_manifest_network` function [tests/test_models/test_pydantic_models.py:64-90]() handles the placement of network architecture definitions, ensuring that `arch` is correctly identified, even if initially omitted or nested.

Sources:
* [agilerl/models/manifest.py:51]()
* [agilerl/models/manifest.py:36]()
* [agilerl/models/manifest.py:52]()
* [agilerl/models/training.py:56]()
* [agilerl/models/hpo.py:26]()
* [agilerl/models/hpo.py:26]()
* [agilerl/models/hpo.py:26]()
* [agilerl/models/training.py:56]()
* [agilerl/models/networks.py:49]()
* [agilerl/models/networks.py:48]()
* [agilerl/models/networks.py:43]()
* [agilerl/models/networks.py:45]()
* [agilerl/models/networks.py:47]()
* [agilerl/models/networks.py:50]()
* [agilerl/models/networks.py:44]()
* [tests/test_models/test_pydantic_models.py:93-102]()
* [tests/test_models/test_pydantic_models.py:64-90]()

## Builders for Algorithm Populations

AgileRL employs a builder pattern to construct algorithm instances from their respective specifications. The `AlgorithmBuilder` [agilerl/builders/base.py:30]() is the base class, with specialized builders for different paradigms: `SingleAgentBuilder`, `MultiAgentBuilder`, and `LLMBuilder`. The `select_builder` function [agilerl/builders/__init__.py]() dispatches to the correct builder based on the algorithm specification type [tests/test_train/test_builders.py:51-54]().

### `AlgorithmBuildRuntime`

The `AlgorithmBuildRuntime` [agilerl/builders/base.py:64]() dataclass provides essential runtime context for building an algorithm, including:

*   `index`: The agent's slot in the population.
*   `device`: The PyTorch device (e.g., "cpu", "cuda").
*   `accelerator`: An `accelerate.Accelerator` instance for distributed training.
*   `hp_config`: Hyperparameter configuration for HPO.
*   `resume_from_checkpoint`: Path to a checkpoint for resuming training.
*   `load_weights_from`: Path to a checkpoint for loading weights only.

### Single-Agent Builder (`SingleAgentBuilder`)

The `SingleAgentBuilder` [agilerl/builders/single_agent.py:24]() is responsible for constructing `SingleAgentAlgorithm` instances. It requires `observation_space`, `action_space`, and the agent `index` as runtime arguments [agilerl/builders/single_agent.py:68-70]().

```mermaid
graph TD
    A[SingleAgentBuilder.build] --> B{Validate Inputs: obs_space, act_space, index};
    B -- Valid --> C[Resolve Algo Class];
    C --> D[Prepare Constructor Kwargs];
    D --> E[Instantiate SingleAgentAlgorithm];
    E --> F[Apply Checkpoint (if any)];
    F --> G[Return Algorithm Instance];
    B -- Invalid --> H[Raise ValueError];
```

Sources:
* [agilerl/builders/base.py:30]()
* [agilerl/builders/__init__.py]()
* [tests/test_train/test_builders.py:51-54]()
* [agilerl/builders/base.py:64]()
* [agilerl/builders/single_agent.py:24]()
* [agilerl/builders/single_agent.py:68-70]()

### Multi-Agent Builder (`MultiAgentBuilder`)

The `MultiAgentBuilder` [agilerl/builders/multi_agent.py:24]() constructs `MultiAgentAlgorithm` instances. It takes `observation_spaces` and `action_spaces` (dictionaries mapping agent IDs to their respective spaces) and the agent `index` [agilerl/builders/multi_agent.py:67-71]().

```mermaid
graph TD
    A[MultiAgentBuilder.build] --> B{Validate Inputs: obs_spaces, act_spaces, index};
    B -- Valid --> C[Resolve Algo Class];
    C --> D[Prepare Constructor Kwargs];
    D --> E[Instantiate MultiAgentAlgorithm];
    E --> F[Apply Checkpoint (if any)];
    F --> G[Return Algorithm Instance];
    B -- Invalid --> H[Raise ValueError];
```

Sources:
* [agilerl/builders/multi_agent.py:24]()
* [agilerl/builders/multi_agent.py:67-71]()

### LLM Builder (`LLMBuilder`)

The `LLMBuilder` [agilerl/builders/llm.py:46]() is specialized for building `LLMAlgorithm` instances. It requires a `tokenizer` and handles LLM-specific configurations like LoRA and vLLM settings, as well as quantization [agilerl/builders/llm.py:90-92]().

```mermaid
graph TD
    A[LLMBuilder.build] --> B{Validate Inputs: tokenizer};
    B -- Valid --> C[Resolve Algo Class];
    C --> D[Prepare Constructor Kwargs];
    D --> D1{Handle Colocated vLLM Config};
    D1 --> D2{Process LoRA Config};
    D2 --> D3{Build BitsAndBytes Quantization Config};
    D3 --> D4{Resolve Pad Token ID};
    D4 --> E[Instantiate LLMAlgorithm];
    E --> F[Apply Checkpoint (if any)];
    F --> G[Return Algorithm Instance];
    B -- Invalid --> H[Raise ValueError];
```

Sources:
* [agilerl/builders/llm.py:46]()
* [agilerl/builders/llm.py:90-92]()

### Checkpointing Logic

The `apply_checkpoint` function [agilerl/builders/base.py:75]() handles loading weights or resuming training from a checkpoint. It distinguishes between `resume_from_checkpoint` (restores optimizer state and hyperparameters) and `load_weights_from` (loads weights only) [agilerl/builders/base.py:100-106](). If both are provided, it raises a `ValueError` [agilerl/builders/base.py:101-106](). When resuming, `_resume_and_warn_on_drift` [agilerl/builders/base.py:114]() warns if hyperparameters in the checkpoint differ from the manifest, as the checkpoint's values take precedence.

Sources:
* [agilerl/builders/base.py:75]()
* [agilerl/builders/base.py:100-106]()
* [agilerl/builders/base.py:101-106]()
* [agilerl/builders/base.py:114]()

## `trainer_utils`

The `agilerl.utils.trainer_utils` module provides several utility functions crucial for the `Trainer`'s operation:

*   `build_mutations_from_spec`: Constructs a `Mutations` object from a `MutationSpec` [tests/test_train/test_trainer.py:183-192]().
*   `build_tournament_from_spec`: Creates a `TournamentSelection` object from a `TournamentSelectionSpec` [tests/test_train/test_trainer.py:194-203]().
*   `build_replay_buffer_from_spec`: Initializes a `ReplayBuffer` or `MultiStepReplayBuffer` based on the algorithm type and `ReplayBufferSpec` [tests/test_train/test_trainer.py:205-220]().
*   `create_population_from_spec`: Generates an initial population of agents using the appropriate builders.
*   `resolve_accelerator`: Configures and returns an `accelerate.Accelerator` instance.
*   `get_spaces_from_env`: Extracts observation and action spaces from an environment.

Sources:
* [tests/test_train/test_trainer.py:183-192]()
* [tests/test_train/test_trainer.py:194-203]()
* [tests/test_train/test_trainer.py:205-220]()

---

# Page: Off-Policy and On-Policy Training Loops

# Off-Policy and On-Policy Training Loops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/ilql.py](agilerl/algorithms/ilql.py)
- [agilerl/algorithms/ippo.py](agilerl/algorithms/ippo.py)
- [agilerl/training/train_bandits.py](agilerl/training/train_bandits.py)
- [agilerl/training/train_multi_agent_off_policy.py](agilerl/training/train_multi_agent_off_policy.py)
- [agilerl/training/train_multi_agent_on_policy.py](agilerl/training/train_multi_agent_on_policy.py)
- [agilerl/training/train_off_policy.py](agilerl/training/train_off_policy.py)
- [agilerl/training/train_offline.py](agilerl/training/train_offline.py)
- [agilerl/training/train_on_policy.py](agilerl/training/train_on_policy.py)
- [agilerl/utils/log_utils.py](agilerl/utils/log_utils.py)
- [tests/test_train/test_train.py](tests/test_train/test_train.py)

</details>



This page covers AgileRL's off-policy and on-policy training frameworks, which enable agents to learn from experiences collected by different policies through experience replay (off-policy) or directly from current policy rollouts (on-policy). The system supports algorithms like DQN, DDPG, TD3, and Rainbow DQN for off-policy learning, and PPO for on-policy learning, all integrated with evolutionary hyperparameter optimization.

For multi-agent and offline training, see [4.3. Multi-Agent and Offline Training]().

## Off-Policy Training Loop (`train_off_policy`)

The off-policy training system centers around the `train_off_policy` function, which orchestrates environment interaction, experience collection, learning, and evolutionary optimization. This loop is designed for algorithms that can learn from experiences collected by older policies, typically utilizing a replay buffer.

### Core Training Flow

The `train_off_policy` function manages the main training loop, including environment interaction, experience storage, agent learning, and evolutionary processes.

```mermaid
flowchart TD
    Start["train_off_policy()"] --> Init["Initialize Environment, Population, and Replay Buffer"]
    Init --> EnvLoop["Environment Interaction Loop (max_steps)"]
    
    EnvLoop --> GetAction["agent.get_action(state, epsilon)"]
    GetAction --> StepEnv["env.step(action)"]
    StepEnv --> StoreExp["memory.add(transition)"]
    StoreExp --> LearnCheck{"steps > learning_delay?"}
    
    LearnCheck -->|Yes| LearnLoop["Agent Learning Loop"]
    LearnCheck -->|No| NextStep["Continue to next step"]
    
    LearnLoop --> Sample["sampler.sample(batch_size)"]
    LearnLoop --> AgentLearn["agent.learn(experiences)"]
    AgentLearn --> NextStep
    
    NextStep --> EvoCheck{"steps % evo_steps == 0?"}
    EvoCheck -->|No| EnvLoop
    EvoCheck -->|Yes| Evaluate["Evaluate Population Fitness"]
    
    Evaluate --> Tournament["selection_strategy.select(pop)"]
    Tournament --> Mutate["mutation.mutation(pop)"]
    Mutate --> Checkpoint{"steps % checkpoint == 0?"}
    Checkpoint -->|Yes| SaveCheckpoint["save_population_checkpoint()"]
    Checkpoint -->|No| Complete{"Training complete (max_steps or target)?"}
    SaveCheckpoint --> Complete
    Complete -->|No| EnvLoop
    Complete -->|Yes| Finish["finish_training_run()"]
    Finish --> Return["Return trained population"]
```

**Sources:**
- [agilerl/training/train_off_policy.py:122-155]()
- [agilerl/training/train_off_policy.py:208-497]()
- [agilerl/utils/utils.py:210-226]()
- [agilerl/utils/utils.py:229-245]()

### Algorithm-Specific Action Selection

Different off-policy algorithms implement distinct exploration and action selection strategies within the training loop:

```mermaid
flowchart LR
    State["Environment State"] --> ActionSelect{"Algorithm Type"}
    
    ActionSelect -->|DQN| EpsGreedy["Epsilon-Greedy Exploration"]
    ActionSelect -->|RainbowDQN| Noisy["Noisy Networks"]
    ActionSelect -->|DDPG/TD3| Noise["Action Noise"]
    
    EpsGreedy --> EpsDecay["epsilon = max(eps_end, epsilon * eps_decay)"]
    Noisy --> DirectAction["action = agent.get_action(state)"]
    Noise --> ActionNoise["action + exploration_noise"]
    
    EpsDecay --> Action["Selected Action"]
    DirectAction --> Action
    ActionNoise --> Action
```

**Sources:** [agilerl/training/train_off_policy.py:248-298]()

### Experience Replay Integration

Off-policy training relies heavily on experience replay buffers to store and sample past experiences, enabling agents to learn from diverse data collected by different policies.

#### Buffer Types and Sampling

The system supports various replay buffer types, each with its own sampling mechanism:

```mermaid
graph TD
    BufferInit["Memory Buffer Creation"] --> BufferType{"Buffer Type"}
    
    BufferType --> Standard["ReplayBuffer"]
    BufferType --> Prioritized["PrioritizedReplayBuffer"] 
    BufferType --> MultiStep["MultiStepReplayBuffer"]
    
    Standard --> StandardSample["sampler.sample(batch_size)"]
    Prioritized --> PERSample["sampler.sample(batch_size, beta)"]
    MultiStep --> NStepSample["n_step_sampler.sample(idxs)"]
    
    StandardSample --> Experience["experiences"]
    PERSample --> Experience
    NStepSample --> Experience
    
    Experience --> Learn["agent.learn(experiences)"]
    
    PERSample --> UpdatePriorities["memory.update_priorities(idxs, priorities)"]
```

**Sources:**
- [agilerl/training/train_off_policy.py:34-35]()
- [agilerl/training/train_off_policy.py:79-120]()
- [agilerl/components/replay_buffer.py]()
- [agilerl/components/sampler.py]()

#### Experience Storage Process

The training loop stores each environment transition as a `Transition` object, which is then converted to a `TensorDict` for efficient storage and processing.

```mermaid
sequenceDiagram
    participant Agent
    participant Env as "Environment"
    participant Memory as "ReplayBuffer"
    participant Sampler
    
    Agent->>Env: step(action)
    Env->>Agent: next_state, reward, done, trunc, info
    
    Agent->>Agent: Create Transition(obs, action, reward, next_obs, done)
    Agent->>Memory: add(transition_to_tensordict(transition))
    
    Note over Memory: Store in circular buffer
    
    Agent->>Sampler: sample(batch_size)
    Sampler->>Memory: Sample experiences
    Memory->>Sampler: Return batch
    Sampler->>Agent: experiences
    Agent->>Agent: learn(experiences)
```

**Sources:**
- [agilerl/training/train_off_policy.py:307-325]()
- [agilerl/components/data.py:20-25]()

### Exploration Strategies

Off-policy algorithms implement different exploration mechanisms to balance exploitation of current knowledge with discovery of new strategies.

#### Epsilon-Greedy Exploration

For DQN-based algorithms, the system implements epsilon-greedy exploration with exponential decay. The `eps_start`, `eps_end`, and `eps_decay` parameters control this behavior.

```mermaid
graph LR
    EpsStart["eps_start = 1.0"] --> ActionLoop["Action Selection Loop"]
    ActionLoop --> GetAction["agent.get_action(state, epsilon)"]
    GetAction --> EpsDecay["epsilon = max(eps_end, epsilon * eps_decay)"]
    EpsDecay --> EpsReset{"Episode Complete?"}
    EpsReset -->|No| ActionLoop
    EpsReset -->|Yes| UpdateStart["eps_start = epsilon"]
    UpdateStart --> NextEpisode["Next Episode"]
```

**Sources:**
- [agilerl/training/train_off_policy.py:135-138]()
- [agilerl/training/train_off_policy.py:252-264]()
- [agilerl/training/train_off_policy.py:427-429]()

#### Continuous Action Exploration

For continuous control algorithms like DDPG and TD3, exploration uses action noise that gets reset when episodes terminate.

```mermaid
flowchart TD
    ActionSelect["Get Base Action"] --> AddNoise["Add Exploration Noise"]
    AddNoise --> CheckDone{"Episode Done?"}
    CheckDone -->|Yes| ResetNoise["agent.reset_action_noise(reset_indices)"]
    CheckDone -->|No| NextStep["Continue"]
    ResetNoise --> NextStep
```

**Sources:** [agilerl/training/train_off_policy.py:296-297]()

### Algorithm Support

The off-policy training framework supports multiple algorithm families, each with specific implementation details:

| Algorithm | Exploration | Experience Replay | Special Features |
|-----------|-------------|------------------|------------------|
| `DQN` | Epsilon-greedy | Standard/Prioritized | Double Q-learning, action masking |
| `RainbowDQN` | Noisy networks | Multi-step, Prioritized | Distributional, dueling architecture |
| `DDPG` | Action noise | Standard | Continuous actions, actor-critic |
| `TD3` | Action noise | Standard | Delayed policy updates, target smoothing |

**Sources:** [agilerl/training/train_off_policy.py:46]()

### Learning Frequency Management

The training loop handles different learning frequencies efficiently, accommodating both frequent and infrequent learning schedules. The `learn_step` parameter in the agent determines how often the agent's `learn()` method is called.

```mermaid
flowchart TD
    LearnCheck{"agent.learn_step > num_envs?"} 
    LearnCheck -->|Yes| CalcFreq["learn_freq = agent.learn_step // num_envs"]
    LearnCheck -->|No| MultiLearn["Learn num_envs // agent.learn_step times"]
    
    CalcFreq --> StepCheck{"idx_step % learn_freq == 0?"}
    StepCheck -->|Yes| SingleLearn["Learn once"]
    StepCheck -->|No| Skip["Skip learning"]
    
    MultiLearn --> LearnLoop["Learning loop"]
    SingleLearn --> UpdateAgent["Update agent"]
    LearnLoop --> UpdateAgent
    Skip --> Continue["Continue training"]
    UpdateAgent --> Continue
```

**Sources:** [agilerl/training/train_off_policy.py:334-403]()

## On-Policy Training Loop (`train_on_policy`)

The `train_on_policy` function handles training for on-policy algorithms like PPO. These algorithms typically learn directly from experiences collected by the current policy and do not use a replay buffer in the same way off-policy methods do. Instead, they use rollout buffers.

### Core Training Flow

The `train_on_policy` function manages the main training loop, including environment interaction, rollout collection, agent learning, and evolutionary processes.

```mermaid
flowchart TD
    Start["train_on_policy()"] --> Init["Initialize Environment, Population"]
    Init --> EnvLoop["Environment Interaction Loop (max_steps)"]
    
    EnvLoop --> CollectRollouts["collect_rollouts() or collect_rollouts_recurrent()"]
    CollectRollouts --> AgentLearn["agent.learn(rollouts)"]
    
    AgentLearn --> EvoCheck{"steps % evo_steps == 0?"}
    EvoCheck -->|No| EnvLoop
    EvoCheck -->|Yes| Evaluate["Evaluate Population Fitness"]
    
    Evaluate --> Tournament["selection_strategy.select(pop)"]
    Tournament --> Mutate["mutation.mutation(pop)"]
    Mutate --> Checkpoint{"steps % checkpoint == 0?"}
    Checkpoint -->|Yes| SaveCheckpoint["save_population_checkpoint()"]
    Checkpoint -->|No| Complete{"Training complete (max_steps or target)?"}
    SaveCheckpoint --> Complete
    Complete -->|No| EnvLoop
    Complete -->|Yes| Finish["finish_training_run()"]
    Finish --> Return["Return trained population"]
```

**Sources:**
- [agilerl/training/train_on_policy.py:41-69]()
- [agilerl/training/train_on_policy.py:162-309]()
- [agilerl/rollouts.py]()
- [agilerl/utils/utils.py:210-226]()
- [agilerl/utils/utils.py:229-245]()

### Rollout Collection

On-policy algorithms collect a batch of experiences (rollouts) using the current policy before performing a learning step. The `collect_rollouts` and `collect_rollouts_recurrent` functions handle this process.

```mermaid
sequenceDiagram
    participant Agent
    participant Env as "Environment"
    participant RolloutCollector as "collect_rollouts_fn"
    
    Agent->>RolloutCollector: collect_rollouts(agent, env, ...)
    loop Environment Steps
        RolloutCollector->>Agent: get_action(state)
        Agent->>Env: step(action)
        Env->>RolloutCollector: next_state, reward, done, trunc, info
        RolloutCollector->>RolloutCollector: Store transition in rollout buffer
    end
    RolloutCollector->>Agent: Return collected rollouts
    Agent->>Agent: learn(rollouts)
```

**Sources:**
- [agilerl/training/train_on_policy.py:18]()
- [agilerl/training/train_on_policy.py:228-237]()
- [agilerl/rollouts.py:16-100]()
- [agilerl/rollouts.py:103-200]()

## Evaluation and Checkpointing

Both `train_off_policy` and `train_on_policy` functions include mechanisms for evaluating agent performance and saving checkpoints.

### Evaluation

Periodically, the population's fitness is evaluated. This involves running each agent in the environment for a specified number of `eval_steps` and `eval_loop` episodes without exploration. The scores are then used by the selection strategy.

```mermaid
graph TD
    EvoCheck --> Evaluate["Evaluate Population Fitness"]
    Evaluate --> ForEachAgent["For each agent in population"]
    ForEachAgent --> EvalLoop["Run eval_loop episodes"]
    EvalLoop --> CollectEvalRollouts["Collect rollouts in evaluation mode"]
    CollectEvalRollouts --> CalculateScore["Calculate mean score for agent"]
    CalculateScore --> StoreFitness["Store agent's fitness"]
    StoreFitness --> Selection["Selection Strategy"]
```

**Sources:**
- [agilerl/training/train_off_policy.py:176-181]()
- [agilerl/training/train_off_policy.py:405-429]()
- [agilerl/training/train_on_policy.py:240-245]()
- [agilerl/training/train_on_policy.py:250-274]()

### Checkpointing

The training process can save checkpoints of the entire population at regular `checkpoint` intervals. This allows for resuming training or analyzing intermediate results. The `save_population_checkpoint` utility function handles the serialization.

```mermaid
graph TD
    Mutate --> Checkpoint{"steps % checkpoint == 0?"}
    Checkpoint -->|Yes| SaveCheckpoint["save_population_checkpoint(pop, checkpoint_path, ...)"]
    SaveCheckpoint --> Complete
```

**Sources:**
- [agilerl/training/train_off_policy.py:143-145]()
- [agilerl/training/train_off_policy.py:450-454]()
- [agilerl/training/train_on_policy.py:106-108]()
- [agilerl/training/train_on_policy.py:284-288]()
- [agilerl/utils/utils.py:229-245]()

## Distributed Training Support

Both off-policy and on-policy training loops integrate with distributed computing through the `Accelerator` framework, enabling multi-GPU and multi-node training.

```mermaid
graph TB
    DistInit["accelerator = Accelerator()"] --> DataLoader["replay_dataloader = accelerator.prepare()"]
    DataLoader --> Sampler["Sampler(dataset, dataloader)"]
    
    Sampler --> WaitSync["accelerator.wait_for_everyone()"]
    WaitSync --> TrainLoop["Training Loop"]
    TrainLoop --> LogCheck{"Logging time?"}
    
    LogCheck -->|Yes| MainProcess{"accelerator.is_main_process?"}
    LogCheck -->|No| SkipLog["Skip logging"]
    
    MainProcess -->|Yes| WandbLog["wandb.log(metrics)"]
    MainProcess -->|No| SkipLog
    
    WandbLog --> Continue["Continue training"]
    SkipLog --> Continue
```

The distributed setup for off-policy training creates a `ReplayDataset` from the replay buffer and wraps it with an `Accelerator`-prepared `DataLoader` for efficient distributed sampling across devices. For on-policy training, the `Accelerator` is used to prepare the agent's models and optimizers for distributed training. Logging is also handled in a distributed-aware manner using `DistributeCombineLogs`.

**Sources:**
- [agilerl/training/train_off_policy.py:9]()
- [agilerl/training/train_off_policy.py:197-206]()
- [agilerl/training/train_off_policy.py:500-506]()
- [agilerl/training/train_on_policy.py:11]()
- [agilerl/training/train_on_policy.py:200-206]()
- [agilerl/training/train_on_policy.py:300-306]()
- [agilerl/utils/log_utils.py:13-128]()

---

# Page: Multi-Agent and Offline Training

# Multi-Agent and Offline Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/ilql.py](agilerl/algorithms/ilql.py)
- [agilerl/algorithms/ippo.py](agilerl/algorithms/ippo.py)
- [agilerl/training/train_bandits.py](agilerl/training/train_bandits.py)
- [agilerl/training/train_multi_agent_off_policy.py](agilerl/training/train_multi_agent_off_policy.py)
- [agilerl/training/train_multi_agent_on_policy.py](agilerl/training/train_multi_agent_on_policy.py)
- [agilerl/training/train_off_policy.py](agilerl/training/train_off_policy.py)
- [agilerl/training/train_offline.py](agilerl/training/train_offline.py)
- [agilerl/training/train_on_policy.py](agilerl/training/train_on_policy.py)
- [agilerl/utils/log_utils.py](agilerl/utils/log_utils.py)
- [agilerl/utils/minari_utils.py](agilerl/utils/minari_utils.py)
- [tests/test_train/test_train.py](tests/test_train/test_train.py)

</details>



This document covers AgileRL's multi-agent training orchestration system, which coordinates the training of multiple reinforcement learning agents within shared environments, as well as the offline training capabilities using pre-collected datasets. The system handles agent coordination, experience sharing, environment interaction patterns, and specialized multi-agent and offline training components.

For information about specific multi-agent algorithms, see [Multi-Agent Algorithms](). For general training concepts, see [Training Framework]().

## Purpose and Scope

Multi-agent training in AgileRL orchestrates the simultaneous training of multiple agents in cooperative, competitive, or mixed environments. The system provides specialized training loops, memory management, environment vectorization, and coordination mechanisms that differ from single-agent training paradigms.

Offline training in AgileRL focuses on learning policies from static, pre-collected datasets without further interaction with the environment. This is crucial for applications where online data collection is expensive, dangerous, or impractical.

The multi-agent training framework supports:
- Centralized training with decentralized execution patterns
- Shared experience replay across agent populations
- Vectorized multi-agent environment integration
- Agent masking and selective action execution

The offline training framework supports:
- Loading datasets from HDF5 files or Minari datasets.
- Training offline RL algorithms like CQN and ILQL.
- Integration with evolutionary hyperparameter optimization.

## Training Architecture Overview

The multi-agent and offline training systems extend the standard RL training loop to handle multiple agents or to learn from static datasets.

```mermaid
graph TD
    subgraph "Multi-Agent Training Loop"
        ENV_MA["PettingZoo Environment<br/>AsyncPettingZooVecEnv"]
        AGENTS_MA["Agent Population<br/>MADDPG, MATD3, IPPO"]
        MEMORY_MA["MultiAgentReplayBuffer<br/>shared experience storage"]
        COORD_MA["Agent Coordinator<br/>action collection & distribution"]
    end

    subgraph "Offline Training Loop"
        DATASET_OFF["Minari/HDF5 Dataset"]
        MEMORY_OFF["ReplayBuffer<br/>pre-filled with offline data"]
        AGENTS_OFF["Agent Population<br/>CQN, ILQL"]
        EVAL_ENV_OFF["Evaluation Environment"]
    end

    subgraph "Bandit Training Loop"
        ENV_BANDIT["BanditEnvProtocol"]
        AGENTS_BANDIT["Agent Population<br/>NeuralTS, NeuralUCB"]
        MEMORY_BANDIT["ReplayBuffer"]
    end

    subgraph "Training Orchestration"
        TRAIN_MA_OFF_FUNC["train_multi_agent_off_policy()"]
        TRAIN_MA_ON_FUNC["train_multi_agent_on_policy()"]
        TRAIN_OFF_FUNC["train_offline()"]
        TRAIN_BANDIT_FUNC["train_bandits()"]
        STEP_COORD["Step Coordination"]
        EXP_SHARING["Experience Sharing"]
        EVAL["Population Evaluation"]
    end

    TRAIN_MA_OFF_FUNC --> ENV_MA
    TRAIN_MA_ON_FUNC --> ENV_MA
    ENV_MA --> AGENTS_MA
    AGENTS_MA --> COORD_MA
    COORD_MA --> MEMORY_MA
    MEMORY_MA --> AGENTS_MA

    TRAIN_OFF_FUNC --> DATASET_OFF
    DATASET_OFF --> MEMORY_OFF
    MEMORY_OFF --> AGENTS_OFF
    AGENTS_OFF --> EVAL_ENV_OFF

    TRAIN_BANDIT_FUNC --> ENV_BANDIT
    ENV_BANDIT --> AGENTS_BANDIT
    AGENTS_BANDIT --> MEMORY_BANDIT

    STEP_COORD --> ENV_MA
    EXP_SHARING --> MEMORY_MA
    EVAL --> AGENTS_MA
    EVAL --> AGENTS_OFF
    EVAL --> AGENTS_BANDIT
```

**Multi-Agent, Offline, and Bandit Training Architecture**

Sources: [agilerl/training/train_multi_agent_off_policy.py:1-405](), [agilerl/training/train_multi_agent_on_policy.py:1-428](), [agilerl/training/train_offline.py:1-345](), [agilerl/training/train_bandits.py:1-319]()

## Core Training Functions

### Multi-Agent Off-Policy Training

The primary training function for multi-agent off-policy scenarios is `train_multi_agent_off_policy()` [agilerl/training/train_multi_agent_off_policy.py:46-76](). It follows the off-policy paradigm with shared experience replay.

```mermaid
graph LR
    subgraph "train_multi_agent_off_policy"
        INIT["Environment Reset"]
        GET_ACT["agent.get_action()"]
        ENV_STEP["env.step()"]
        SAVE_EXP["memory.save_to_memory()"]
        LEARN["agent.learn()"]
        EVAL["Population Evaluation"]
    end

    INIT --> GET_ACT
    GET_ACT --> ENV_STEP
    ENV_STEP --> SAVE_EXP
    SAVE_EXP --> LEARN
    LEARN --> GET_ACT
    EVAL --> INIT
```

**Multi-Agent Off-Policy Training Loop Flow**

The training function manages the coordination between multiple agents by:
1. Collecting actions from all agents simultaneously [agilerl/training/train_multi_agent_off_policy.py:200-204]().
2. Executing environment steps with all agent actions [agilerl/training/train_multi_agent_off_policy.py:206]().
3. Storing experiences in shared replay buffers [agilerl/training/train_multi_agent_off_policy.py:210-216]().
4. Triggering learning updates based on agent-specific schedules [agilerl/training/train_multi_agent_off_policy.py:220-234]().

Sources: [agilerl/training/train_multi_agent_off_policy.py:46-76]()

### Multi-Agent On-Policy Training

The `train_multi_agent_on_policy()` function [agilerl/training/train_multi_agent_on_policy.py:43-70]() handles on-policy multi-agent training, typically for algorithms like IPPO. This loop involves collecting rollouts, learning from them, and then discarding the rollouts.

```mermaid
graph LR
    subgraph "train_multi_agent_on_policy"
        INIT["Environment Reset"]
        COLLECT_ROLLOUTS["collect_rollouts_multi_agent()"]
        LEARN["agent.learn()"]
        EVAL["Population Evaluation"]
    end

    INIT --> COLLECT_ROLLOUTS
    COLLECT_ROLLOUTS --> LEARN
    LEARN --> COLLECT_ROLLOUTS
    EVAL --> INIT
```

**Multi-Agent On-Policy Training Loop Flow**

Key aspects of this loop include:
- **Rollout Collection**: Experiences are collected for a fixed number of steps or episodes using the current policy [agilerl/training/train_multi_agent_on_policy.py:200-204]().
- **Learning**: Agents learn from the collected rollouts [agilerl/training/train_multi_agent_on_policy.py:206-210]().
- **Evaluation**: The population is periodically evaluated [agilerl/training/train_multi_agent_on_policy.py:240-260]().

Sources: [agilerl/training/train_multi_agent_on_policy.py:43-70]()

### Offline Training

The `train_offline()` function [agilerl/training/train_offline.py:67-97]() enables training agents using pre-collected datasets. This function is designed for algorithms that do not interact with the environment during training, such as CQN or ILQL.

```mermaid
graph LR
    subgraph "train_offline"
        LOAD_DATA["Load Offline Dataset (Minari/HDF5)"]
        FILL_MEMORY["Fill ReplayBuffer with Data"]
        LEARN_LOOP["Learning Loop"]
        EVAL["Population Evaluation"]
    end

    LOAD_DATA --> FILL_MEMORY
    FILL_MEMORY --> LEARN_LOOP
    LEARN_LOOP --> EVAL
```

**Offline Training Loop Flow**

The process involves:
1. **Loading Data**: Datasets can be loaded from HDF5 files or Minari datasets [agilerl/training/train_offline.py:190-200](). The `load_offline_transitions()` function [agilerl/training/train_offline.py:45-65]() copies HDF5 transitions into the replay buffer. Minari datasets are handled by `minari_to_agile_buffer()` [agilerl/utils/minari_utils.py:87-133]() or `minari_to_agile_dataset()` [agilerl/utils/minari_utils.py:136-181]().
2. **Filling Replay Buffer**: The `ReplayBuffer` is populated with the loaded offline transitions [agilerl/training/train_offline.py:202-203]().
3. **Learning Loop**: Agents learn from batches sampled from the pre-filled replay buffer [agilerl/training/train_offline.py:210-214]().
4. **Evaluation**: Periodically, the agents are evaluated in a separate environment (if provided) to assess performance [agilerl/training/train_offline.py:244-264]().

Sources: [agilerl/training/train_offline.py:67-97](), [agilerl/training/train_offline.py:45-65](), [agilerl/utils/minari_utils.py:87-133](), [agilerl/utils/minari_utils.py:136-181]()

### Bandit Training Loop

The `train_bandits()` function [agilerl/training/train_bandits.py:37-66]() is specifically designed for contextual bandit problems, training algorithms like NeuralUCB and NeuralTS.

```mermaid
graph LR
    subgraph "train_bandits"
        INIT["Environment Reset"]
        GET_ACT["agent.get_action()"]
        ENV_STEP["env.step()"]
        SAVE_EXP["memory.add()"]
        LEARN["agent.learn()"]
        EVAL["Population Evaluation"]
    end

    INIT --> GET_ACT
    GET_ACT --> ENV_STEP
    ENV_STEP --> SAVE_EXP
    SAVE_EXP --> LEARN
    LEARN --> GET_ACT
    EVAL --> INIT
```

**Bandit Training Loop Flow**

The bandit training loop involves:
1. **Environment Interaction**: The agent selects an action based on the current context (observation) [agilerl/training/train_bandits.py:190-191]().
2. **Experience Collection**: The environment provides a reward for the chosen action, and this experience is stored in the replay buffer [agilerl/training/train_bandits.py:193-200]().
3. **Learning**: The agent learns from the collected experiences to improve its action selection strategy [agilerl/training/train_bandits.py:204-206]().
4. **Evaluation**: The population is periodically evaluated to track performance [agilerl/training/train_bandits.py:236-256]().

Sources: [agilerl/training/train_bandits.py:37-66]()

### Agent Action Coordination

Multi-agent environments require coordinated action collection and execution. The `get_action` method of multi-agent algorithms handles this.

```python
# Action collection pattern from training loop
cont_actions, discrete_action = agent.get_action(
    obs=obs, training=True, infos=info
)
if agent.discrete_actions:
    action = discrete_action
else:
    action = cont_actions
```

The system handles both continuous and discrete action spaces, with automatic action space detection and appropriate action processing.

Sources: [agilerl/training/train_multi_agent_off_policy.py:200-204]()

## Environment Integration

### PettingZoo Environment Support

AgileRL integrates with PettingZoo's parallel environment API through the `AsyncPettingZooVecEnv` wrapper [agilerl/vector/pz_async_vec_env.py]() and `PettingZooVecEnv` [agilerl/vector/pz_vec_env.py]().

```mermaid
graph TD
    subgraph "Environment Stack"
        PZENV["PettingZoo Parallel Environment"]
        VECENV["AsyncPettingZooVecEnv / PettingZooVecEnv"]
        PREPROC["Environment Preprocessing"]
    end

    subgraph "Agent Interface"
        OBS_SPACES["observation_spaces"]
        ACT_SPACES["action_spaces"]
        AGENT_IDS["agent_ids"]
    end

    subgraph "Training Integration"
        TRAINING_LOOP["Multi-Agent Training Loop"]
        BATCH_PROC["Batch Processing"]
        REWARD_COLLECT["Reward Collection"]
    end

    PZENV --> VECENV
    VECENV --> PREPROC
    PREPROC --> OBS_SPACES
    PREPROC --> ACT_SPACES
    PREPROC --> AGENT_IDS

    OBS_SPACES --> TRAINING_LOOP
    ACT_SPACES --> TRAINING_LOOP
    AGENT_IDS --> TRAINING_LOOP

    TRAINING_LOOP --> BATCH_PROC
    BATCH_PROC --> REWARD_COLLECT
```

**PettingZoo Environment Integration**

The vectorized environment wrapper enables:
- Parallel execution of multiple environment instances.
- Batch processing of observations and actions.
- Automatic handling of agent termination and truncation.
- Reward aggregation across agents and environments.

Sources: [agilerl/vector/pz_async_vec_env.py](), [agilerl/vector/pz_vec_env.py]()

### Observation and Action Processing

Multi-agent environments require specialized processing for heterogeneous agent spaces:

```python
# Observation space processing
observation_spaces = [env.single_observation_space(agent) for agent in env.agents]
action_spaces = [env.single_action_space(agent) for agent in env.agents]

# Channel swapping for image observations
if INIT_HP["CHANNELS_LAST"]:
    observation_spaces = [
        observation_space_channels_to_first(obs) for obs in observation_spaces
    ]
```

The system handles:
- Heterogeneous observation spaces across agents.
- Image observation preprocessing (channel swapping).
- Action space validation and clipping.
- Agent-specific observation transformations.

Sources: [tests/test_train/test_train.py:64-66]() (example of `generate_multi_agent_box_spaces` and `generate_multi_agent_discrete_spaces` which would use these concepts)

## Memory Management

### Multi-Agent Replay Buffer

The `ReplayBuffer` [agilerl/components/replay_buffer.py]() is used for multi-agent off-policy training to manage shared experience storage across agents. For multi-agent, the `MultiAgentTransition` [agilerl/components/data.py:17-23]() is used to store experiences.

```mermaid
graph TD
    subgraph "ReplayBuffer (Multi-Agent)"
        FIELDS["field_names<br/>['obs', 'action', 'reward', 'next_obs', 'done']"]
        AGENTS["agent_ids<br/>from environment"]
        STORAGE["Experience Storage<br/>by agent and field"]
    end

    subgraph "Experience Operations"
        SAVE["save_to_memory()"]
        SAMPLE["sample()"]
        BATCH["Batch Processing"]
    end

    subgraph "Training Integration"
        COLLECT["Experience Collection"]
        SHARE["Experience Sharing"]
        LEARN["Learning Updates"]
    end

    FIELDS --> STORAGE
    AGENTS --> STORAGE
    STORAGE --> SAVE
    SAVE --> SAMPLE
    SAMPLE --> BATCH

    COLLECT --> SAVE
    SHARE --> SAMPLE
    LEARN --> BATCH
```

**Multi-Agent Memory Architecture**

The replay buffer supports:
- Agent-specific experience storage with shared access.
- Vectorized experience saving from multiple environments.
- Batch sampling for learning updates.
- Configurable field names for different experience formats.

Sources: [agilerl/components/replay_buffer.py](), [agilerl/components/data.py:17-23]()

### Experience Sharing Patterns

Multi-agent training enables experience sharing across the population:

```python
# Experience saving from vectorized environments
memory.save_to_memory(
    obs,
    cont_actions,
    reward,
    next_obs,
    termination,
    is_vectorised=True,
)

# Experience sampling for learning
if len(memory) >= agent.batch_size and memory.counter > learning_delay:
    experiences = memory.sample(agent.batch_size)
    agent.learn(experiences)
```

This pattern allows agents to learn from experiences collected by other agents in the population, accelerating exploration and learning.

Sources: [agilerl/training/train_multi_agent_off_policy.py:210-216](), [agilerl/training/train_multi_agent_off_policy.py:220-222]()

## Agent Coordination Features

### Agent Masking

The system supports selective agent action execution through agent masking. The `infos` dictionary passed to `agent.get_action()` can contain agent-specific information, including action masks.

```python
# Agent masking through info dictionary
info = {
    'speaker_0': {'env_defined_actions': None},
    'listener_0': {'env_defined_actions': np.array([0,0,0,0,0])}
}

# Automatic handling in get_action
cont_actions, discrete_action = agent.get_action(obs, infos=info)
```

Agent masking enables:
- Temporal coordination between agents.
- Selective action execution based on environment state.
- Support for turn-based or asynchronous multi-agent scenarios.

Sources: [agilerl/algorithms/ippo.py:33-35]() (for `IPPOActionMasks` type hint), [agilerl/algorithms/ippo.py:41]() (for `coerce_action_mask` utility)

### Learning Coordination

The training system coordinates learning updates across agents with different learning frequencies:

```python
# Handle different learn step configurations
if agent.learn_step > num_envs:
    learn_step = agent.learn_step // num_envs
    if (idx_step % learn_step == 0
        and len(memory) >= agent.batch_size
        and memory.counter > learning_delay):
        experiences = memory.sample(agent.batch_size)
        agent.learn(experiences)
elif len(memory) >= agent.batch_size and memory.counter > learning_delay:
    for _ in range(num_envs // agent.learn_step):
        experiences = memory.sample(agent.batch_size)
        agent.learn(experiences)
```

This coordination ensures efficient learning across agents with different batch sizes and learning frequencies.

Sources: [agilerl/training/train_multi_agent_off_policy.py:220-234]()

## Specialized Multi-Agent Features

### Curriculum Learning

The system supports curriculum learning for multi-agent scenarios through environment wrappers. While not explicitly shown in the provided code snippets, the framework is designed to integrate with such mechanisms, often implemented via custom environment wrappers or external curriculum managers.

```mermaid
graph TD
    subgraph "Curriculum Learning System"
        LESSON_CONFIG["Lesson Configuration<br/>YAML files"]
        CURRICULUM_ENV["CurriculumEnv<br/>wrapper"]
        REWARD_SHAPING["Reward Shaping"]
        OPPONENT_CONFIG["Opponent Configuration"]
    end

    subgraph "Training Progression"
        WARM_UP["Warm-up Phase"]
        SKILL_BUILD["Skill Building"]
        ADVANCED["Advanced Training"]
    end

    subgraph "Evaluation Metrics"
        WIN_PATTERNS["Win Pattern Analysis"]
        SKILL_METRICS["Skill-specific Metrics"]
        PROGRESSION["Progression Tracking"]
    end

    LESSON_CONFIG --> CURRICULUM_ENV
    CURRICULUM_ENV --> REWARD_SHAPING
    REWARD_SHAPING --> OPPONENT_CONFIG

    WARM_UP --> SKILL_BUILD
    SKILL_BUILD --> ADVANCED

    WIN_PATTERNS --> PROGRESSION
    SKILL_METRICS --> PROGRESSION
```

**Curriculum Learning Architecture**

The curriculum system provides:
- Lesson-based training progression.
- Dynamic opponent difficulty adjustment.
- Skill-specific reward shaping.
- Performance-based progression criteria.

Sources: No direct code citations for curriculum learning were provided in the given files, but the concept is supported by the flexible environment integration.

### Population-Based Training

Multi-agent training supports evolutionary hyperparameter optimization across agent populations:

```python
# Population creation for multi-agent scenarios
pop = create_population(
    "MADDPG",
    observation_spaces,
    action_spaces,
    NET_CONFIG,
    INIT_HP,
    hp_config=hp_config,
    population_size=INIT_HP["POPULATION_SIZE"],
    num_envs=num_envs,
    device=device,
)
```

Population-based training enables:
- Hyperparameter evolution across multiple agents.
- Fitness evaluation in multi-agent contexts.
- Tournament selection and mutation for agent improvement.
- Distributed exploration of hyperparameter space.

Sources: [tests/test_train/test_train.py:52]() (for `Population` class), [agilerl/training/train_multi_agent_off_policy.py:50]() (for `pop` parameter)

---

# Page: Selection Strategies and Distributed Training

# Selection Strategies and Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/distributed/fsdp.py](agilerl/distributed/fsdp.py)
- [agilerl/distributed/fsdp_meta.py](agilerl/distributed/fsdp_meta.py)
- [agilerl/strategies/__init__.py](agilerl/strategies/__init__.py)
- [agilerl/strategies/bandit.py](agilerl/strategies/bandit.py)
- [agilerl/strategies/base.py](agilerl/strategies/base.py)
- [agilerl/strategies/llm.py](agilerl/strategies/llm.py)
- [agilerl/strategies/multi_agent.py](agilerl/strategies/multi_agent.py)
- [agilerl/strategies/single_agent.py](agilerl/strategies/single_agent.py)
- [docs/distributed_training/index.rst](docs/distributed_training/index.rst)
- [docs/off_policy/index.rst](docs/off_policy/index.rst)
- [docs/offline_training/index.rst](docs/offline_training/index.rst)
- [docs/on_policy/index.rst](docs/on_policy/index.rst)
- [docs/tutorials/gymnasium/agilerl_ppo_tutorial.rst](docs/tutorials/gymnasium/agilerl_ppo_tutorial.rst)
- [docs/tutorials/gymnasium/agilerl_rainbow_dqn_tutorial.rst](docs/tutorials/gymnasium/agilerl_rainbow_dqn_tutorial.rst)
- [docs/tutorials/gymnasium/agilerl_td3_tutorial.rst](docs/tutorials/gymnasium/agilerl_td3_tutorial.rst)
- [tests/conftest.py](tests/conftest.py)
- [tests/subprocess_runner.py](tests/subprocess_runner.py)
- [tests/test_algorithms/test_fsdp2_offload_units.py](tests/test_algorithms/test_fsdp2_offload_units.py)
- [tests/test_algorithms/test_llms/conftest.py](tests/test_algorithms/test_llms/conftest.py)
- [tests/test_train/test_strategies.py](tests/test_train/test_strategies.py)

</details>



This page details the implementation of selection strategies within AgileRL's evolutionary hyperparameter optimization (HPO) framework and its distributed training capabilities. It covers the `agilerl/strategies` package, which defines how different algorithm types are mapped to specific training loops and configurations, and the integration with HuggingFace Accelerate for distributed execution, including FSDP/FSDP-meta setups.

## Selection Strategies

AgileRL employs a strategy pattern to select the appropriate training loop and configuration based on the algorithm specification. This allows for a flexible and extensible system where different types of algorithms (single-agent, multi-agent, offline, bandit, LLM) can be trained using specialized pipelines.

The core of this system is the `TrainingStrategy` protocol [agilerl/strategies/base.py:16-20](), which defines the interface for selecting training loops and preparing keyword arguments for the trainer.

### Strategy Dispatch Mechanism

The `select_strategy` function [agilerl/strategies/base.py:22-40]() is responsible for dispatching an algorithm specification to its corresponding `TrainingStrategy` implementation. This dispatch is based on flags defined within the algorithm specification classes, such as `single_agent`, `multi_agent`, `offline`, `bandit`, and `llm`.

```mermaid
graph TD
    A[AlgorithmSpec] --> B{select_strategy(spec)}
    B -- single_agent=True, offline=False, bandit=False --> C[SingleAgentStrategy]
    B -- single_agent=True, offline=True --> D[OfflineStrategy]
    B -- single_agent=True, bandit=True --> E[BanditStrategy]
    B -- multi_agent=True, on_policy=True --> F[MultiAgentOnPolicyStrategy]
    B -- multi_agent=True, on_policy=False --> G[MultiAgentOffPolicyStrategy]
    B -- llm=True, rollout=True --> H[LLMRolloutStrategy]
    B -- llm=True, dataset=True --> I[LLMDatasetStrategy]

    C --> J[get_training_loop()]
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J

    J --> K[train_off_policy]
    J --> L[train_on_policy]
    J --> M[train_offline]
    J --> N[train_bandits]
    J --> O[train_multi_agent_off_policy]
    J --> P[train_multi_agent_on_policy]
    J --> Q[train_llm_rollout]
    J --> R[train_llm_dataset]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C,D,E,F,G,H,I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#ddf,stroke:#333,stroke-width:2px
    style K,L,M,N,O,P,Q,R fill:#eef,stroke:#333,stroke-width:2px
```
**Diagram: Training Strategy Dispatch Flow**

The `select_strategy` function checks these flags in a specific order to determine the most appropriate strategy [tests/test_train/test_strategies.py:39-51](). For example, an algorithm marked as `llm=True` and `rollout=True` will be handled by `LLMRolloutStrategy` [agilerl/strategies/llm.py:97-109]().

### Strategy Implementations

AgileRL provides several concrete implementations of `TrainingStrategy` for different training paradigms:

*   **`SingleAgentOnPolicyStrategy`**: For single-agent on-policy algorithms like PPO.
*   **`SingleAgentOffPolicyStrategy`**: For single-agent off-policy algorithms like DQN, TD3.
*   **`OfflineStrategy`**: For offline RL algorithms like CQL, ILQL.
*   **`BanditStrategy`**: For contextual bandit algorithms like NeuralUCB, NeuralTS.
*   **`MultiAgentOnPolicyStrategy`**: For multi-agent on-policy algorithms like IPPO.
*   **`MultiAgentOffPolicyStrategy`**: For multi-agent off-policy algorithms like MADDPG, MATD3.
*   **`LLMRolloutStrategy`**: For LLM fine-tuning algorithms that involve generative rollouts (e.g., GRPO, LLM PPO, LLM REINFORCE) [agilerl/strategies/llm.py:97-109]().
*   **`LLMDatasetStrategy`**: For LLM fine-tuning algorithms that operate on datasets (e.g., DPO, SFT) [agilerl/strategies/llm.py:112-121]().

Each strategy implements the `get_training_loop` method to return the specific training function (e.g., `train_on_policy`, `train_llm_rollout`) and `get_trainer_kwargs` to provide relevant arguments for that loop [agilerl/strategies/base.py:42-50]().

For LLM strategies, `_warn_ignored_training_fields` [agilerl/strategies/llm.py:33-47]() is used to inform users about `TrainingSpec` fields that are not applicable to LLM fine-tuning loops.

Sources: [agilerl/strategies/base.py:16-50](), [agilerl/strategies/llm.py:33-121](), [tests/test_train/test_strategies.py:39-51]()

## Distributed Training

AgileRL supports distributed training for both classic RL and LLM fine-tuning. For classic RL algorithms (DQN, PPO, MADDPG, etc.), HuggingFace Accelerate is used. For LLM fine-tuning, a separate stack based on `torchrun` and optional FSDP2 is employed.

### HuggingFace Accelerate for Classic RL

For classic RL, distributed training is launched using `accelerate launch`. The `agilerl.train` CLI automatically detects this launcher and constructs the `Accelerator` object [docs/distributed_training/index.rst:11-13]().

Key considerations for Accelerate-based distributed training:
*   **Main Process Operations**: Use `if accelerator.is_main_process:` for operations that should only run once (e.g., printing, W&B logging) [docs/distributed_training/index.rst:23-24]().
*   **Global Step Counting**: Multiply local steps by the number of processes to get global steps [docs/distributed_training/index.rst:25-27]().

An example distributed training loop for classic RL is provided in the documentation [docs/distributed_training/index.rst:29-167]().

Sources: [docs/distributed_training/index.rst:6-27]()

### FSDP/FSDP-meta for LLM Fine-tuning

LLM fine-tuning in AgileRL leverages `torchrun` and PyTorch's Fully Sharded Data Parallel (FSDP) for efficient distributed training. This includes support for FSDP2 and FSDP-meta, which are crucial for scaling large language models.

#### FSDP Configuration (`FSDPConfig`)

The `FSDPConfig` class [agilerl/arena/models/fsdp.py]() defines various parameters for FSDP, including:
*   `cpu_offload`: Whether to offload model parameters to CPU.
*   `optim_cpu_offload`: Whether to offload optimizer states to CPU.
*   `mixed_precision`: Configuration for mixed precision training.
*   `sharding_strategy`: How model parameters are sharded.
*   `auto_wrap_policy`: Strategy for automatically wrapping modules with FSDP.
*   `gradient_checkpointing`: Whether to use gradient checkpointing to save memory.

#### `LLMAlgorithm.wrap_models`

The `LLMAlgorithm.wrap_models` method [tests/test_algorithms/test_fsdp2_offload_units.py:47]() is responsible for applying FSDP wrapping to LLM models. This method handles:
*   **CPU Offload Validation**: Ensures that `cpu_offload` is only used with colocated vLLM and that `cpu_offload` and `optim_cpu_offload` are mutually exclusive [tests/test_algorithms/test_fsdp2_offload_units.py:70-90]().
*   **Optimizer Wrapping**: If `optim_cpu_offload` is enabled, the optimizer is wrapped with `CPUOffloadOptimizer` [tests/test_algorithms/test_fsdp2_offload_units.py:109-125]().
*   **FSDP Materialization**: Uses `materialize_fsdp2_from_cpu_state` to initialize FSDP modules [agilerl/distributed/runtime.py]().

#### FSDP Utilities

The `agilerl.distributed.fsdp` module provides several utility functions for FSDP management:
*   `reshard_fsdp_modules(model: nn.Module)`: Returns FSDP2 units to a sharded state after operations like Hugging Face `generate` [agilerl/distributed/fsdp.py:99-101](). This is important because `reshard_after_forward=False` leaves all-gathered parameters live, which can lead to stale buffers.
*   `set_full_model_state_dict(model: nn.Module, state_dict: dict[str, Any], strict: bool = False)`: Scatters a full (unsharded) state dictionary onto an FSDP2-sharded model [agilerl/distributed/fsdp.py:104-142](). It handles both DTensor shards and replicated parameters.
*   `materialize_dtensors(*tensors: torch.Tensor | None)`: A context manager that all-gathers `DTensor` shards to dense local tensors without swapping module parameters [agilerl/distributed/fsdp.py:167-188](). This is useful for ephemeral operations like fused `lm_head` logprobs.
*   `_shard_embed_and_lm_head`: A helper function that shards embedding layers and the language model head, potentially disabling `reshard_after_forward` for the `lm_head` if it's untied [tests/test_algorithms/test_fsdp2_offload_units.py:147-179]().

```mermaid
graph TD
    A[LLMAlgorithm.wrap_models] --> B{FSDPConfig}
    B -- cpu_offload=True, colocated=True --> C[Validate CPU Offload]
    B -- optim_cpu_offload=True --> D[Wrap Optimizer with CPUOffloadOptimizer]
    B -- mixed_precision, sharding_strategy, auto_wrap_policy --> E[Apply FSDP Wrapping]
    E --> F[materialize_fsdp2_from_cpu_state]
    F --> G[FSDP-wrapped Model]

    subgraph FSDP Utilities
        H[reshard_fsdp_modules] --> I[FSDPModule.reshard()]
        J[set_full_model_state_dict] --> K[distribute_tensor]
        J --> L[Copy replicated params]
        M[materialize_dtensors] --> N[DTensor.full_tensor()]
    end

    G --> H
    G --> J
    G --> M
```
**Diagram: LLM Distributed Training with FSDP**

Sources: [agilerl/arena/models/fsdp.py](), [agilerl/distributed/fsdp.py:99-188](), [tests/test_algorithms/test_fsdp2_offload_units.py:47-179]()

## Conclusion

AgileRL's robust selection strategy system ensures that the correct training pipeline is chosen for each algorithm type, providing flexibility and maintainability. Coupled with its comprehensive distributed training capabilities, leveraging HuggingFace Accelerate for classic RL and FSDP/FSDP-meta for LLM fine-tuning, AgileRL offers a powerful framework for scaling reinforcement learning and large language model development.

---

# Page: Metrics and Logging

# Metrics and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/ilql.py](agilerl/algorithms/ilql.py)
- [agilerl/metrics.py](agilerl/metrics.py)
- [agilerl/training/llm/__init__.py](agilerl/training/llm/__init__.py)
- [agilerl/training/llm/completion_logging.py](agilerl/training/llm/completion_logging.py)
- [agilerl/training/llm/rollout.py](agilerl/training/llm/rollout.py)
- [agilerl/training/train_bandits.py](agilerl/training/train_bandits.py)
- [agilerl/training/train_off_policy.py](agilerl/training/train_off_policy.py)
- [agilerl/training/train_offline.py](agilerl/training/train_offline.py)
- [agilerl/training/train_on_policy.py](agilerl/training/train_on_policy.py)
- [agilerl/utils/log_utils.py](agilerl/utils/log_utils.py)
- [docs/_static/examples/merge-env/merge_env.py](docs/_static/examples/merge-env/merge_env.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_train/test_completion_logging.py](tests/test_train/test_completion_logging.py)
- [tests/test_train/test_train_llm.py](tests/test_train/test_train_llm.py)

</details>



This page details AgileRL's approach to metrics tracking and logging, including integration with Weights & Biases (W&B) and TensorBoard, and specialized completion logging for Large Language Model (LLM) training runs. The core components for metrics are found in `agilerl/metrics.py` and logging utilities in `agilerl/utils/log_utils.py`. LLM-specific completion logging is handled by `agilerl/training/llm/completion_logging.py`.

## Metrics Tracking

AgileRL uses a dedicated `BaseMetrics` class [agilerl/metrics.py:31-39]() and its subclasses, `AgentMetrics` and `MultiAgentMetrics`, to track various performance indicators during training. These classes provide a structured way to record scalar metrics (like loss, entropy, reward) and non-scalar metrics (like action distributions).

### Core Metrics Classes

#### `BaseMetrics`
The abstract base class `BaseMetrics` [agilerl/metrics.py:31-39]() defines the common interface for metric tracking. It manages:
- `steps`: Cumulative environment step count [agilerl/metrics.py:53]().
- `steps_per_second`: Training throughput [agilerl/metrics.py:52]().
- `scores`: A list of episode scores [agilerl/metrics.py:54]().
- `fitness`: A `deque` storing recent fitness values, with a configurable `fitness_window` [agilerl/metrics.py:55-56]().
- `_additional_metrics`: A dictionary to store registered scalar metrics [agilerl/metrics.py:47]().
- `_nonscalar_metrics`: A dictionary to store registered non-scalar (histogram) metrics [agilerl/metrics.py:48]().
- `_hyperparameters`: A dictionary to store hyperparameters [agilerl/metrics.py:49]().

Key methods include:
- `register(name: str)`: Registers a new scalar metric [agilerl/metrics.py:127-135]().
- `register_histogram(name: str)`: Registers a new non-scalar metric [agilerl/metrics.py:137-149]().
- `log(name: str, value: float)`: Logs a value for a registered scalar metric [agilerl/metrics.py:68-71]().
- `log_histogram(name: str, values: npt.NDArray)`: Extends the accumulator for a registered non-scalar metric [agilerl/metrics.py:73-76]().
- `add_fitness(value: FitnessValue)`: Adds a fitness value to the history [agilerl/metrics.py:154-161]().
- `add_scores(scores: Sequence[float | list[float]])`: Adds episode scores [agilerl/metrics.py:163-170]().
- `increment_steps(n: int)`: Increments the total step count [agilerl/metrics.py:172-177]().
- `clear()`: Clears all accumulated scores and additional metric accumulators [agilerl/metrics.py:151-152]().

#### `AgentMetrics`
`AgentMetrics` is a concrete implementation of `BaseMetrics` for single-agent scenarios. It stores scalar metrics in lists and non-scalar metrics in `deque` objects [agilerl/metrics.py:30-31]().

#### `MultiAgentMetrics`
`MultiAgentMetrics` extends `BaseMetrics` to handle multi-agent environments. It stores metrics per agent, using dictionaries where keys are agent IDs [agilerl/metrics.py:30-31](). For example, `_additional_metrics` would map metric names to dictionaries of agent IDs, which then map to lists of values.

### Metrics Data Flow

```mermaid
graph TD
    subgraph "Training Loop (e.g., train_on_policy)"
        A[Agent Interaction with Environment] --> B{Collect Data: rewards, losses, etc.};
        B --> C{Agent.learn()};
        C --> D[Agent.metrics.log() / Agent.metrics.log_histogram()];
        D --> E[Agent.metrics.add_scores() / Agent.metrics.add_fitness()];
        E --> F[Agent.metrics.increment_steps()];
    end

    subgraph "Metrics Storage (agilerl/metrics.py)"
        D --> G[BaseMetrics._additional_metrics (scalar)];
        D --> H[BaseMetrics._nonscalar_metrics (histogram)];
        E --> I[BaseMetrics.scores];
        E --> J[BaseMetrics.fitness];
        F --> K[BaseMetrics.steps];
    end

    subgraph "Logging Utilities (agilerl/utils/log_utils.py)"
        L[init_loggers()] --> M[W&B / TensorBoard Setup];
        M --> N[DistributeCombineLogs];
        N --> O[DistributeCombineLogs.accum_logs()];
        O --> P[DistributeCombineLogs.gather_logs()];
        P --> Q[W&B / TensorBoard Logging];
    end

    subgraph "LLM Completion Logging (agilerl/training/llm/completion_logging.py)"
        R[LLM Rollout Data: token_ids, action_mask, rewards] --> S[build_completion_record()];
        S --> T[CompletionRecord];
        T --> U[CompletionLogger.log_step()];
        U --> V[CompletionWriter (Console, JSONL, W&B)];
    end

    F --> L;
    Q --> User[User Interface / Reports];
    V --> User;
```
**Diagram: Metrics and Logging Data Flow**

Sources:
- `agilerl/metrics.py`
- `agilerl/training/train_on_policy.py`
- `agilerl/utils/log_utils.py`
- `agilerl/training/llm/completion_logging.py`

## W&B and TensorBoard Integration

AgileRL provides built-in support for Weights & Biases (W&B) and TensorBoard for visualizing training progress. This integration is managed through the `init_loggers` function [agilerl/utils/utils.py:24]() and the `DistributeCombineLogs` class [agilerl/utils/log_utils.py:13-33]().

### `init_loggers`
The `init_loggers` function [agilerl/utils/utils.py:24]() is responsible for initializing the logging backend based on the `wb` and `tensorboard` flags passed to the training functions (e.g., `train_on_policy` [agilerl/training/train_on_policy.py:117-122](), `train_offline` [agilerl/training/train_offline.py:88-91](), `train_bandits` [agilerl/training/train_bandits.py:59-62]()). It sets up the W&B run and/or TensorBoard `SummaryWriter` if enabled.

### `DistributeCombineLogs`
This class [agilerl/utils/log_utils.py:13-33]() is crucial for handling distributed logging, especially when using `accelerate`. It ensures that metrics from all processes are correctly gathered and combined before being logged to W&B or TensorBoard.

- **`__init__(self, accelerator: Accelerator, use_wandb: bool = False)`**: Initializes the logger with an `Accelerator` instance and a flag for W&B usage [agilerl/utils/log_utils.py:16-33]().
- **`accum_logs(self, logs: dict)`**: Accumulates logs from a single process. It flattens the log dictionary and stores items and their counts, converting them to `torch.Tensor` and moving them to the accelerator's device [agilerl/utils/log_utils.py:74-90]().
- **`gather_logs(self, *postproc_funcs: Any, **additional_items: Any)`**: Gathers logs from all distributed processes. It uses `accelerator.gather` to collect `str_totals` (flattened log dictionaries) from all ranks, then combines them by summing values and counts. Finally, it computes the average for each metric and applies any post-processing functions [agilerl/utils/log_utils.py:91-119]().
- **`log(self, *postproc_funcs: Any, **additional_items: Any)`**: The main logging method. It waits for all processes, gathers logs, and if it's the main process and W&B is enabled, it calls `wandb.log` [agilerl/utils/log_utils.py:57-72]().

```mermaid
graph TD
    subgraph "Distributed Training Process"
        P1[Process 1] --> A1{Agent 1 Metrics};
        P2[Process 2] --> A2{Agent 2 Metrics};
        PN[Process N] --> AN{Agent N Metrics};
    end

    subgraph "agilerl/utils/log_utils.py"
        A1 --> DCL1[DistributeCombineLogs.accum_logs()];
        A2 --> DCL2[DistributeCombineLogs.accum_logs()];
        AN --> DCLN[DistributeCombineLogs.accum_logs()];

        DCL1 --> G[DistributeCombineLogs.gather_logs()];
        DCL2 --> G;
        DCLN --> G;

        G --> C[Combined Metrics (Main Process)];
    end

    subgraph "Logging Backends"
        C --> WB[Weights & Biases];
        C --> TB[TensorBoard];
    end

    style P1 fill:#f9f,stroke:#333,stroke-width:2px
    style P2 fill:#f9f,stroke:#333,stroke-width:2px
    style PN fill:#f9f,stroke:#333,stroke-width:2px
    style A1 fill:#ccf,stroke:#333,stroke-width:2px
    style A2 fill:#ccf,stroke:#333,stroke-width:2px
    style AN fill:#ccf,stroke:#333,stroke-width:2px
    style DCL1 fill:#bbf,stroke:#333,stroke-width:2px
    style DCL2 fill:#bbf,stroke:#333,stroke-width:2px
    style DCLN fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#99f,stroke:#333,stroke-width:2px
    style C fill:#66f,stroke:#333,stroke-width:2px
    style WB fill:#afa,stroke:#333,stroke-width:2px
    style TB fill:#afa,stroke:#333,stroke-width:2px
```
**Diagram: Distributed Logging with `DistributeCombineLogs`**

Sources:
- `agilerl/utils/log_utils.py`
- `agilerl/utils/utils.py`
- `agilerl/training/train_on_policy.py`
- `agilerl/training/train_offline.py`
- `agilerl/training/train_bandits.py`

## LLM Completion Logging

For LLM post-training, AgileRL provides specialized logging for sampled prompts, completions, and rewards. This is handled by the `CompletionLogger` and `CompletionWriter` classes in `agilerl/training/llm/completion_logging.py`.

### `CompletionLoggingConfig`
This dataclass [agilerl/training/llm/completion_logging.py:45-64]() defines the configuration for completion logging, including:
- `interval`: How often to log (training steps).
- `num_groups`: Number of prompt groups to sample.
- `samples_per_group`: Number of trajectories to log per sampled group.
- `max_chars`: Maximum characters for text fields, with truncation.
- `history_size`: Number of recent records to keep in a ring buffer for debugging.
- `jsonl_path`: Optional path to save records as JSON lines.
- `seed`: Seed for the group sampler.

### `CompletionRecord`
A `dataclass` [agilerl/training/llm/completion_logging.py:76-92]() representing a single sampled trajectory, containing:
- `step`, `agent_index`, `group_index`, `sample_index`
- `reward`, `num_turns`, `completion_tokens`
- `prompt`, `completion`

The `render()` method [agilerl/training/llm/completion_logging.py:94-104]() provides a human-readable string representation of the record.

### `build_completion_record`
This function [agilerl/training/llm/completion_logging.py:125-171]() decodes raw token IDs, action masks, and rewards into a `CompletionRecord`. It uses a tokenizer to convert token IDs back to strings and applies truncation if `max_chars` is exceeded.

### `CompletionWriter` and Implementations
`CompletionWriter` [agilerl/training/llm/completion_logging.py:174-185]() is an abstract base class for destinations of completion records. AgileRL provides three concrete implementations:
- **`ConsoleCompletionWriter`**: Logs records to the console (standard output) [agilerl/training/llm/completion_logging.py:90-93]().
- **`JsonlCompletionWriter`**: Appends records as JSON lines to a specified file [agilerl/training/llm/completion_logging.py:187-198]().
- **`WandbCompletionWriter`**: Logs records to Weights & Biases, typically as a `wandb.Table` [agilerl/training/llm/completion_logging.py:90-93]().

### `CompletionLogger`
The `CompletionLogger` class [agilerl/training/llm/completion_logging.py:90-93]() orchestrates the completion logging process.
- It holds a `CompletionLoggingConfig` and a list of `CompletionWriter` instances.
- It maintains a `deque` (`_history`) to store recent `CompletionRecord` objects, allowing for post-mortem analysis or dumping on failure.
- The `log_step` method [agilerl/training/llm/completion_logging.py:90-93]() is called at each training step. It samples a subset of trajectories based on the configuration, builds `CompletionRecord` objects, and passes them to all registered `CompletionWriter`s.

### LLM Completion Logging Flow

```mermaid
graph TD
    subgraph "LLM Training Loop (train_llm_rollout)"
        A[RolloutCollector.collect_rollouts_llm()] --> B{Raw Rollout Data: token_ids, action_mask, rewards};
        B --> C[CompletionLoggingConfig];
        C --> D[CompletionLogger];
        D --> E{Is it time to log? (interval)};
        E -- Yes --> F[Sample Trajectories];
        F --> G[build_completion_record()];
        G --> H[CompletionRecord];
        H --> I[CompletionLogger.log_step()];
    end

    subgraph "Completion Writers"
        I --> J[ConsoleCompletionWriter];
        I --> K[JsonlCompletionWriter];
        I --> L[WandbCompletionWriter];
    end

    J --> Console[Console Output];
    K --> JsonlFile[JSONL File];
    L --> WandbDashboard[W&B Dashboard];
```
**Diagram: LLM Completion Logging Flow**

Sources:
- `agilerl/training/llm/completion_logging.py`
- `agilerl/training/llm/rollout.py`
- `tests/test_train/test_completion_logging.py`

---

# Page: Evolutionary Hyperparameter Optimization

# Evolutionary Hyperparameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/hpo/mutation.py](agilerl/hpo/mutation.py)
- [agilerl/protocols.py](agilerl/protocols.py)
- [agilerl/utils/utils.py](agilerl/utils/utils.py)
- [docs/api/components/replay_buffer.rst](docs/api/components/replay_buffer.rst)
- [docs/api/hpo/mutation.rst](docs/api/hpo/mutation.rst)
- [docs/api/hpo/tournament.rst](docs/api/hpo/tournament.rst)
- [tests/test_hpo/test_mutation.py](tests/test_hpo/test_mutation.py)

</details>





This document covers AgileRL's core evolutionary hyperparameter optimization (EvoHPO) system, which automatically optimizes neural network architectures, parameters, and RL hyperparameters during training. The system creates populations of agents, applies various mutations, and uses tournament selection to evolve better-performing agents over time.

For information about specific training loops that use this system, see [LLM Post-Training](#3). For details about the evolvable neural network architectures, see [Neural Network Architecture](#6).

## Overview

AgileRL's evolutionary approach replaces traditional hyperparameter tuning by treating RL agents as individuals in an evolving population. During training, agents are periodically evaluated, selected based on fitness, and mutated to explore the hyperparameter space.

### EvoHPO System Architecture

```mermaid
graph TB
    subgraph "Population Management"
        CREATE_POP["create_population()"]
        POPULATION["Population of Agents"]
        ELITE["Elite Agent"]
    end
    
    subgraph "Selection Process"
        TOURNAMENT["TournamentSelection"]
        SELECT_METHOD["select()"]
        ELITISM["_elitism()"]
        TOURNAMENT_SELECT["_tournament()"]
    end
    
    subgraph "Mutation System"
        MUTATIONS["Mutations"]
        NO_MUT["no_mutation()"]
        ARCH_MUT["architecture_mutate()"]
        PARAM_MUT["parameter_mutation()"]
        ACT_MUT["activation_mutation()"]
        RL_HP_MUT["rl_hyperparam_mutation()"]
    end
    
    subgraph "Training Integration"
        TRAIN_LOOP["Training Loop"]
        TOURNAMENT_AND_MUT["tournament_selection_and_mutation()"]
        FITNESS_EVAL["Fitness Evaluation"]
    end
    
    CREATE_POP["agilerl.utils.utils.create_population"] --> POPULATION["agilerl.population.Population"]
    POPULATION --> TRAIN_LOOP
    TRAIN_LOOP --> FITNESS_EVAL
    FITNESS_EVAL --> TSM_FUNC["agilerl.utils.utils.tournament_selection_and_mutation"]
    TSM_FUNC --> TOURNAMENT["agilerl.hpo.tournament.TournamentSelection"]
    TOURNAMENT --> SELECT_METHOD["agilerl.hpo.tournament.TournamentSelection.select"]
    SELECT_METHOD --> ELITISM["agilerl.hpo.tournament.TournamentSelection._elitism"]
    SELECT_METHOD --> TOURNAMENT_SELECT["agilerl.hpo.tournament.TournamentSelection._tournament"]
    TSM_FUNC --> MUTATIONS["agilerl.hpo.mutation.Mutations"]
    MUTATIONS --> NO_MUT["agilerl.hpo.mutation.Mutations.no_mutation"]
    MUTATIONS --> ARCH_MUT["agilerl.hpo.mutation.Mutations.architecture_mutate"]
    MUTATIONS --> PARAM_MUT["agilerl.hpo.mutation.Mutations.parameter_mutation"]
    MUTATIONS --> ACT_MUT["agilerl.hpo.mutation.Mutations.activation_mutation"]
    MUTATIONS --> RL_HP_MUT["agilerl.hpo.mutation.Mutations.rl_hyperparam_mutation"]
    MUTATIONS --> POPULATION
    TOURNAMENT --> ELITE
```

Sources: [agilerl/utils/utils.py:154-552](), [agilerl/hpo/tournament.py:11-191](), [agilerl/hpo/mutation.py:132-489]()

## Population Creation and Management

The evolutionary system begins by creating a population of identical agents using the `create_population` function. Each agent is assigned a unique index and can be configured with custom network architectures and hyperparameters.

### Population Creation Process

```mermaid
graph LR
    subgraph "Input Parameters"
        ALGO["algo: str"]
        OBS_SPACE["observation_space"]
        ACT_SPACE["action_space"]
        NET_CONFIG["net_config"]
        INIT_HP["INIT_HP"]
        HP_CONFIG["hp_config"]
    end
    
    subgraph "Algorithm Selection"
        DQN_CREATE["DQN Creation"]
        DDPG_CREATE["DDPG Creation"]
        PPO_CREATE["PPO Creation"]
        MA_CREATE["Multi-Agent Creation"]
        LLM_CREATE["LLM Creation"]
    end
    
    subgraph "Population Output"
        POP_LIST["PopulationType"]
        AGENT_0["Agent[0]"]
        AGENT_N["Agent[n]"]
    end
    
    ALGO --> DQN_CREATE["agilerl.algorithms.DQN"]
    ALGO --> DDPG_CREATE["agilerl.algorithms.DDPG"]
    ALGO --> PPO_CREATE["agilerl.algorithms.PPO"]
    ALGO --> MA_CREATE["agilerl.algorithms.MADDPG / MATD3 / IPPO"]
    ALGO --> LLM_CREATE["agilerl.algorithms.LLMAlgorithm"]
    
    OBS_SPACE --> DQN_CREATE
    ACT_SPACE --> DQN_CREATE
    NET_CONFIG --> DQN_CREATE
    INIT_HP --> DQN_CREATE
    HP_CONFIG --> DQN_CREATE
    
    DQN_CREATE --> POP_LIST["agilerl.population.Population"]
    DDPG_CREATE --> POP_LIST
    PPO_CREATE --> POP_LIST
    MA_CREATE --> POP_LIST
    LLM_CREATE --> POP_LIST
    
    POP_LIST --> AGENT_0["agilerl.wrappers.agent.AgentWrapper"]
    POP_LIST --> AGENT_N
```

The `create_population` function supports all major RL algorithms:

| Algorithm | Class | Key Parameters |
|-----------|-------|----------------|
| DQN | `DQN` [agilerl/utils/utils.py:23-34]() | `batch_size`, `lr`, `learn_step`, `gamma`, `tau` |
| Rainbow DQN | `RainbowDQN` [agilerl/utils/utils.py:23-34]() | `beta`, `prior_eps`, `num_atoms`, `v_min`, `v_max` |
| DDPG | `DDPG` [agilerl/utils/utils.py:23-34]() | `lr_actor`, `lr_critic`, `O_U_noise`, `expl_noise` |
| TD3 | `TD3` [agilerl/utils/utils.py:23-34]() | `policy_freq`, additional critic networks |
| PPO | `PPO` [agilerl/utils/utils.py:23-34]() | `gae_lambda`, `clip_coef`, `ent_coef`, `vf_coef` |
| MADDPG | `MADDPG` [agilerl/utils/utils.py:23-34]() | `agent_ids`, multi-agent specific parameters |
| MATD3 | `MATD3` [agilerl/utils/utils.py:23-34]() | Multi-agent TD3 parameters |
| IPPO | `IPPO` [agilerl/utils/utils.py:23-34]() | Independent PPO for multi-agent |
| GRPO | `GRPO` [agilerl/utils/utils.py:62-64]() | LLM-specific parameters, `group_size`, `temperature` |

Sources: [agilerl/utils/utils.py:154-552]()

## Tournament Selection

The `TournamentSelection` class implements the selection mechanism that determines which agents survive and reproduce. It uses fitness-based selection with optional elitism to maintain the best-performing agent. For details, see [Tournament Selection](#5.2).

### Tournament Selection Components

```mermaid
graph TB
    subgraph "TournamentSelection Class"
        INIT["__init__()"]
        SELECT["select()"]
        ELITISM["_elitism()"]
        TOURNAMENT["_tournament()"]
        SELECT_STANDARD["_select_standard_agents()"]
        SELECT_LLM["_select_llm_agents()"]
    end
    
    subgraph "Selection Parameters"
        TOURNAMENT_SIZE["tournament_size"]
        ELITISM_FLAG["elitism"]
        POP_SIZE["population_size"]
        EVAL_LOOP["eval_loop"]
    end
    
    subgraph "Fitness Evaluation"
        FITNESS_VALUES["fitness_values"]
        LAST_FITNESS["last_fitness"]
        RANK["rank"]
        MAX_ID["max_id"]
    end
    
    subgraph "Output"
        ELITE_AGENT["Elite Agent"]
        NEW_POP["New Population"]
    end
    
    INIT["agilerl.hpo.tournament.TournamentSelection.__init__"] --> TOURNAMENT_SIZE
    INIT --> ELITISM_FLAG
    INIT --> POP_SIZE
    INIT --> EVAL_LOOP
    
    SELECT["agilerl.hpo.tournament.TournamentSelection.select"] --> SELECT_STANDARD["agilerl.hpo.tournament.TournamentSelection._select_standard_agents"]
    SELECT --> SELECT_LLM["agilerl.hpo.tournament.TournamentSelection._select_llm_agents"]
    
    SELECT_STANDARD --> ELITISM["agilerl.hpo.tournament.TournamentSelection._elitism"]
    SELECT_LLM --> ELITISM
    
    ELITISM --> FITNESS_VALUES
    ELITISM --> LAST_FITNESS
    ELITISM --> RANK
    ELITISM --> MAX_ID
    
    TOURNAMENT["agilerl.hpo.tournament.TournamentSelection._tournament"] --> RANK
    
    SELECT_STANDARD --> ELITE_AGENT
    SELECT_STANDARD --> NEW_POP
    SELECT_LLM --> ELITE_AGENT
    SELECT_LLM --> NEW_POP
```

The selection process differs between standard RL algorithms and LLM algorithms:

**Standard Agents**: Use `_select_standard_agents` which creates clones of selected agents with new indices.
**LLM Agents**: Use `_select_llm_agents` which handles memory management more carefully due to the large size of language models, including cleanup of unwanted agents.

Sources: [agilerl/hpo/tournament.py:11-191]()

## Mutation System

The `Mutations` class implements five types of mutations that can be applied to agents. Each mutation type has a configurable probability and targets different aspects of the agent. For details, see [Mutation System](#5.1).

### Mutation Types and Implementation

```mermaid
graph TB
    subgraph "Mutations Class"
        MUTATIONS_INIT["__init__()"]
        MUTATION_METHOD["mutation()"]
        GET_MUT_OPTIONS["get_mutations_options()"]
    end
    
    subgraph "Mutation Methods"
        NO_MUTATION["no_mutation()"]
        ARCH_MUTATE["architecture_mutate()"]
        PARAM_MUTATION["parameter_mutation()"]
        ACT_MUTATION["activation_mutation()"]
        RL_HP_MUTATION["rl_hyperparam_mutation()"]
    end
    
    subgraph "Architecture Mutations"
        GET_OFFSPRING["get_offspring_eval_modules()"]
        GET_ARCH_METHOD["get_architecture_mut_method()"]
        APPLY_ARCH_MUT["_apply_arch_mutation()"]
        REINIT_BANDIT["_reinit_bandit_grads()"]
    end
    
    subgraph "Parameter Mutations"
        CLASSIC_PARAM_MUT["classic_parameter_mutation()"]
        TO_DEVICE["to_device()"]
        REINIT_OPT["reinit_opt()"]
    end
    
    subgraph "Hyperparameter Mutations"
        HP_CONFIG["hp_config.sample()"]
        MUTATE_PARAM["mutate_param.mutate()"]
        SETATTR["setattr()"]
    end
    
    MUTATIONS_INIT["agilerl.hpo.mutation.Mutations.__init__"] --> GET_MUT_OPTIONS["agilerl.hpo.mutation.Mutations.get_mutations_options"]
    MUTATION_METHOD["agilerl.hpo.mutation.Mutations.mutation"] --> NO_MUTATION["agilerl.hpo.mutation.Mutations.no_mutation"]
    MUTATION_METHOD --> ARCH_MUTATE["agilerl.hpo.mutation.Mutations.architecture_mutate"]
    MUTATION_METHOD --> PARAM_MUTATION["agilerl.hpo.mutation.Mutations.parameter_mutation"]
    MUTATION_METHOD --> ACT_MUTATION["agilerl.hpo.mutation.Mutations.activation_mutation"]
    MUTATION_METHOD --> RL_HP_MUTATION["agilerl.hpo.mutation.Mutations.rl_hyperparam_mutation"]
    
    ARCH_MUTATE --> GET_OFFSPRING["agilerl.utils.mutation_utils.get_offspring_eval_modules"]
    ARCH_MUTATE --> GET_ARCH_METHOD["agilerl.hpo.mutation.Mutations._get_architecture_mut_method"]
    ARCH_MUTATE --> APPLY_ARCH_MUT["agilerl.hpo.mutation.Mutations._apply_arch_mutation"]
    ARCH_MUTATE --> REINIT_BANDIT["agilerl.hpo.mutation.Mutations._reinit_bandit_grads"]
    
    PARAM_MUTATION --> CLASSIC_PARAM_MUT["agilerl.hpo.mutation.Mutations._classic_parameter_mutation"]
    PARAM_MUTATION --> TO_DEVICE
    PARAM_MUTATION --> REINIT_OPT["agilerl.hpo.mutation.Mutations._reinit_opt"]
    
    RL_HP_MUTATION --> HP_CONFIG["agilerl.algorithms.core.registry.HyperparameterConfig.sample"]
    RL_HP_MUTATION --> MUTATE_PARAM["agilerl.algorithms.core.registry.RLParameter.mutate"]
    RL_HP_MUTATION --> SETATTR
```

### Mutation Type Details

| Mutation Type | Method | Target | Key Features |
|---------------|--------|--------|--------------|
| No Mutation | `no_mutation` [agilerl/hpo/mutation.py:492-500]() | None | Returns agent unchanged, sets `mut = "None"` |
| Architecture | `architecture_mutate` [agilerl/hpo/mutation.py:502-696]() | Network structure | Adds/removes layers/nodes, handles bandit algorithms |
| Parameters | `parameter_mutation` [agilerl/hpo/mutation.py:698-800]() | Network weights | Applies noise to weight matrices, supports vectorized operations |
| Activation | `activation_mutation` [agilerl/hpo/mutation.py:802-870]() | Activation functions | Changes activation layers, excluded for policy gradient methods |
| RL Hyperparameters | `rl_hyperparam_mutation` [agilerl/hpo/mutation.py:872-1006]() | Learning parameters | Mutates learning rates, batch sizes, etc. |

**Architecture Mutations**: Use the evolvable module's `sample_mutation_method` [agilerl/protocols.py:169-174]() to determine specific architectural changes. The same mutation is applied consistently across all evaluation networks (policy, critics, etc.).

**Parameter Mutations**: Implement sophisticated weight perturbation with three strategies:
- Normal mutation: Add noise proportional to current weight magnitude
- Super mutation: Add larger noise with higher probability
- Reset mutation: Completely reinitialize weights

**RL Hyperparameter Mutations**: Sample from a configured `HyperparameterConfig` [agilerl/algorithms/core/registry.py:37]() and apply multiplicative/additive changes to parameters like learning rates, batch sizes, and algorithm-specific parameters.

Sources: [agilerl/hpo/mutation.py:132-1006]()

## Integration with Training

The evolutionary system integrates with training through the `tournament_selection_and_mutation` function, which orchestrates the complete evolutionary cycle.

### Training Integration Workflow

```mermaid
graph TB
    subgraph "Training Loop"
        TRAIN_START["Training Iteration"]
        FITNESS_CALC["Calculate Fitness"]
        EVO_TRIGGER["Evolution Trigger"]
    end
    
    subgraph "tournament_selection_and_mutation()"
        TSM_FUNC["tournament_selection_and_mutation()"]
        ACCELERATOR_CHECK["Accelerator Check"]
        UNWRAP_MODELS["unwrap_models()"]
        TOURNAMENT_SELECT["tournament.select()"]
        MUTATION_APPLY["mutation.mutation()"]
        WRAP_MODELS["wrap_models()"]
        SAVE_ELITE["Save Elite"]
    end
    
    subgraph "Distributed Training Support"
        MAIN_PROCESS["Main Process Only"]
        TEMP_MODELS["Temporary Model Storage"]
        MODEL_SYNC["Model Synchronization"]
        LLM_CONSOLIDATE["consolidate_mutations()"]
    end
    
    subgraph "Output"
        NEW_POPULATION["Updated Population"]
        ELITE_SAVED["Elite Checkpoint"]
    end
    
    TRAIN_START --> FITNESS_CALC
    FITNESS_CALC --> EVO_TRIGGER
    EVO_TRIGGER --> TSM_FUNC["agilerl.utils.utils.tournament_selection_and_mutation"]
    
    TSM_FUNC --> ACCELERATOR_CHECK["agilerl.distributed.is_distributed"]
    ACCELERATOR_CHECK --> UNWRAP_MODELS["accelerate.Accelerator.unwrap_model"]
    UNWRAP_MODELS --> TOURNAMENT_SELECT["agilerl.hpo.tournament.TournamentSelection.select"]
    TOURNAMENT_SELECT --> MUTATION_APPLY["agilerl.hpo.mutation.Mutations.mutation"]
    MUTATION_APPLY --> WRAP_MODELS["accelerate.Accelerator.prepare"]
    WRAP_MODELS --> SAVE_ELITE
    
    ACCELERATOR_CHECK --> MAIN_PROCESS["agilerl.distributed.is_main_process"]
    MAIN_PROCESS --> TEMP_MODELS
    TEMP_MODELS --> MODEL_SYNC["agilerl.distributed.broadcast_object_list"]
    MUTATION_APPLY --> LLM_CONSOLIDATE["agilerl.utils.algo_utils.consolidate_mutations"]
    
    SAVE_ELITE --> NEW_POPULATION
    SAVE_ELITE --> ELITE_SAVED
```

### Distributed Training Considerations

The system handles distributed training through HuggingFace Accelerate:

1.  **Model Unwrapping**: Models are unwrapped from the accelerator before selection/mutation [agilerl/utils/utils.py:620-621]().
2.  **Main Process Execution**: Selection and mutation occur only on the main process [agilerl/utils/utils.py:623]().
3.  **Model Synchronization**: Updated models are saved and loaded across processes [agilerl/utils/utils.py:630-631]().
4.  **LLM Special Handling**: Language models use `consolidate_mutations` [agilerl/utils/algo_utils.py:100]() to broadcast changes.

### Configuration Parameters

The evolutionary system accepts several configuration parameters:

```python
# Mutation probabilities (relative weights)
mutation_config = {
    'no_mutation': 0.4,                      # No mutation
    'architecture': 0.2,                     # Architecture mutation
    'new_layer_prob': 0.5,                   # New layer mutation (type of architecture mutation)
    'parameters': 0.2,                       # Network parameters mutation
    'activation': 0.1,                       # Activation layer mutation
    'rl_hp': 0.1,                            # Learning HP mutation
    'mutation_sd': 0.1,                      # Mutation strength
    'dormant_threshold': 0.01,               # Normalised score at or below which a neuron is dormant
    'activation_selection': ["ReLU", "ELU", "GELU"], # Activation functions to choose from
    'mutate_elite': True,                    # Mutate elite member of population
    'rand_seed': 1,                          # Random seed
    'device': "cpu",                         # Device for accelerated computing
}

# Tournament selection config
tournament_config = {
    'tournament_size': 2,
    'elitism': True,
    'population_size': 6,
    'eval_loop': 5  # Fitness evaluation window
}
```

Sources: [agilerl/utils/utils.py:605-696](), [agilerl/hpo/mutation.py:163-177](), [agilerl/hpo/tournament.py:24-39]()

## Fitness Evaluation and Tracking

Agents track their performance through fitness scores stored in their `fitness` attribute. The tournament selection uses the mean of the last `eval_loop` fitness scores to determine agent ranking.

### Fitness Management

```mermaid
graph LR
    subgraph "Agent Fitness Tracking"
        FITNESS_LIST["agent.fitness[]"]
        STEPS_LIST["agent.steps[]"]
        INDEX["agent.index"]
    end
    
    subgraph "Evaluation Process"
        LAST_FITNESS["last_fitness = mean(fitness[-eval_loop:])"]
        RANK_CALC["rank = argsort(last_fitness)"]
        ELITE_SELECT["elite = population[best_rank]"]
    end
    
    subgraph "Mutation Tracking"
        MUT_ATTR["agent.mut"]
        MUT_HOOK["agent.mutation_hook()"]
        INSPECT_ATTR["inspect_attributes()"]
    end
    
    FITNESS_LIST --> LAST_FITNESS
    LAST_FITNESS --> RANK_CALC
    RANK_CALC --> ELITE_SELECT
    
    MUT_ATTR --> MUT_HOOK
    MUT_HOOK --> INSPECT_ATTR
```

Agents maintain several tracking attributes:
- `fitness`: List of fitness scores over time
- `steps`: List of training steps corresponding to fitness evaluations  
- `mut`: String indicating the last mutation applied
- `index`: Unique identifier for the agent

The system also provides utility functions like `print_hyperparams` and `plot_population_score` for monitoring evolutionary progress.

Sources: [agilerl/utils/utils.py:822-852](), [agilerl/hpo/tournament.py:66-71]()

---

# Page: Mutation System

# Mutation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/hpo/mutation.py](agilerl/hpo/mutation.py)
- [agilerl/protocols.py](agilerl/protocols.py)
- [agilerl/utils/mutation_utils.py](agilerl/utils/mutation_utils.py)
- [agilerl/utils/torch_utils.py](agilerl/utils/torch_utils.py)
- [agilerl/utils/utils.py](agilerl/utils/utils.py)
- [docs/evo_hyperparam_opt/mutation.rst](docs/evo_hyperparam_opt/mutation.rst)
- [tests/test_hpo/test_mutation.py](tests/test_hpo/test_mutation.py)
- [tests/test_utils/test_mutation_utils.py](tests/test_utils/test_mutation_utils.py)
- [tests/test_utils/test_torch_utils.py](tests/test_utils/test_torch_utils.py)

</details>



The Mutation System implements evolutionary operators for neural network architectures, parameters, and reinforcement learning hyperparameters within AgileRL's evolutionary hyperparameter optimization framework. This system enables automatic optimization of both network structures and learning parameters through biologically-inspired mutation operators applied to populations of RL agents.

For information about tournament selection (the complementary evolutionary operator), see [Off-Policy and On-Policy Training Loops](#4.2). For details about the evolvable network architectures that support mutation, see [Mutation System](#5.1).

## Mutation Types Overview

The mutation system supports five distinct mutation types, each targeting different aspects of RL agent optimization:

| Mutation Type | Target | Description |
|---------------|--------|-------------|
| No Mutation | - | Preserves agent unchanged (maintains elite) |
| Architecture | Network Structure | Adds/removes layers or nodes |
| Parameter | Network Weights | Applies noise to weight matrices |
| Activation | Activation Functions | Changes activation function types |
| RL Hyperparameter | Learning Parameters | Modifies learning rates, batch sizes, etc. |

The system uses probabilistic selection to choose which mutation to apply to each agent in the population, with configurable relative probabilities for each mutation type.

**Mutation Selection Flow**
```mermaid
graph TD
    pop["Population"] --> choice["Choose Mutation Type"]
    choice --> no_mut["no_mutation()"]
    choice --> arch_mut["architecture_mutate()"]
    choice --> param_mut["parameter_mutation()"]
    choice --> act_mut["activation_mutation()"]
    choice --> hp_mut["rl_hyperparam_mutation()"]
    
    no_mut --> result["Mutated Individual"]
    arch_mut --> result
    param_mut --> result
    act_mut --> result
    hp_mut --> result
    
    result --> reinit["reinit_opt()"]
    reinit --> hook["mutation_hook()"]
    hook --> final["Final Individual"]
```
Sources: [agilerl/hpo/mutation.py:413-489]()

## The Mutations Class

The `Mutations` class serves as the central orchestrator for all evolutionary mutations. It manages mutation probabilities, applies mutations to populations, and handles device management and optimizer reinitialization.

**Core Mutations Class Structure**
```mermaid
graph TB
    Mutations["Mutations"] --> init["__init__()"]
    Mutations --> mutation["mutation()"]
    Mutations --> get_opts["get_mutations_options()"]
    
    subgraph "Mutation Methods"
        no_mutation["no_mutation()"]
        arch_mutate["architecture_mutate()"]
        param_mut["parameter_mutation()"]
        act_mut["activation_mutation()"]
        hp_mut["rl_hyperparam_mutation()"]
    end
    
    subgraph "Helper Methods"
        reinit_opt["reinit_opt()"]
        to_device["to_device()"]
        reinit_module["reinit_module()"]
        compile_modules["compile_modules()"]
    end
    
    mutation --> no_mutation
    mutation --> arch_mutate
    mutation --> param_mut
    mutation --> act_mut
    mutation --> hp_mut
    
    arch_mutate --> reinit_opt
    param_mut --> reinit_opt
    act_mut --> reinit_opt
    hp_mut --> reinit_opt
```
The class initialization requires mutation probabilities and strength parameters:

```python
# Key initialization parameters from Mutations.__init__()
no_mutation: float          # Probability of no mutation
architecture: float         # Probability of architecture mutation  
new_layer_prob: float      # Probability of new layer vs node mutation
parameters: float          # Probability of parameter mutation
activation: float          # Probability of activation mutation
rl_hp: float              # Probability of RL hyperparameter mutation
mutation_sd: float        # Mutation strength (standard deviation)
```
The `Mutations` class constructor `__init__` validates the input probabilities and sets up the random number generator and device. It ensures that probabilities are non-negative and `new_layer_prob` is between 0 and 1 [agilerl/hpo/mutation.py:124-164]().

Sources: [agilerl/hpo/mutation.py:132-251]()

## Architecture Mutations

Architecture mutations modify the structure of neural networks by adding or removing layers and nodes. This system works with `EvolvableModule` networks that expose mutation methods.

**Architecture Mutation Process**
```mermaid
graph TD
    start["architecture_mutate()"] --> check_llm{"LLM Algorithm?"}
    check_llm -->|Yes| warn["Warning + No Mutation"]
    check_llm -->|No| get_offspring["get_offspring_eval_modules()"]
    
    get_offspring --> sample_method["get_architecture_mut_method()"]
    sample_method --> policy_mut["Apply to Policy Network"]
    policy_mut --> other_nets["Apply Same to Other Networks"]
    
    other_nets --> bandit_check{"Bandit Algorithm?"}
    bandit_check -->|Yes| reinit_bandit["_reinit_bandit_grads()"]
    bandit_check -->|No| reinit_opt["reinit_opt()"]
    reinit_bandit --> reinit_opt
    
    reinit_opt --> mutation_hook["mutation_hook()"]
    mutation_hook --> complete["Complete"]
```
The `architecture_mutate` method [agilerl/hpo/mutation.py:790-858]() handles the application of architectural changes. It first checks if the algorithm is an LLM algorithm, which currently do not support architecture mutations [agilerl/hpo/mutation.py:792-794](). For other algorithms, it identifies the policy network and other evolvable modules using `get_offspring_eval_modules` [agilerl/hpo/mutation.py:800]().

The method then samples a mutation method (e.g., `add_node`, `add_layer`) from the policy network's available methods [agilerl/hpo/mutation.py:803-804]() and applies it. To maintain consistency, the same mutation is then applied to other evolvable networks within the agent [agilerl/hpo/mutation.py:806-814]().

For bandit algorithms (`NeuralUCB` or `NeuralTS`), a specific reinitialization of gradients is performed via `_reinit_bandit_grads` [agilerl/hpo/mutation.py:816-820](). Finally, the optimizers are reinitialized using `reinit_opt` [agilerl/hpo/mutation.py:822]() and a `mutation_hook` is called [agilerl/hpo/mutation.py:823]().

The `get_architecture_mut_method` function [agilerl/hpo/mutation.py:917-1005]() is responsible for selecting a specific architecture mutation. It considers the `new_layer_prob` to decide between adding a layer or a node, and then randomly selects from the available mutation methods of the `EvolvableModule` [agilerl/hpo/mutation.py:930-949]().

Sources: [agilerl/hpo/mutation.py:790-858](), [agilerl/hpo/mutation.py:79-109](), [agilerl/hpo/mutation.py:917-1005]()

### Function-Preserving Mutations (ReGraMa)

AgileRL employs function-preserving mutations where possible, particularly for adding nodes or layers. This means that when new capacity is added to a network, it is initialized in a way that minimizes disruption to the network's existing function. This is achieved by setting new weights and biases such that the output of the network remains largely unchanged immediately after the mutation.

The `preserve_architecture_mutation` function [agilerl/utils/mutation_utils.py:700-760]() is central to this. It takes a network, a mutation method, and a random number generator. It attempts to apply the mutation while preserving the network's function. For example, when adding a node, the incoming weights to the new node are initialized to zero, and its outgoing weights are initialized to maintain the original output.

The system also incorporates ReGraMa (Regularized Gradient Magnitude) for resetting dormant neurons during parameter mutations. The `reset_dormant_neurons` function [agilerl/utils/mutation_utils.py:389-419]() identifies neurons that have become "dormant" (i.e., their activations or gradients are consistently very small) based on a `dormant_threshold`. These dormant neurons are then re-initialized to encourage new learning pathways. This process involves:
1. Calculating GraMa scores for each neuron.
2. Identifying dormant neurons based on the `dormant_threshold` [agilerl/utils/mutation_utils.py:370-387]().
3. Re-initializing the incoming weights and biases of dormant neurons using Xavier initialization [agilerl/utils/mutation_utils.py:421-430]().
4. Re-seeding the outgoing weights of dormant neurons with a small, scaled noise to maintain the network's output scale [agilerl/utils/mutation_utils.py:432-447]().

Sources: [agilerl/utils/mutation_utils.py:700-760](), [agilerl/utils/mutation_utils.py:389-419](), [agilerl/utils/mutation_utils.py:370-387](), [agilerl/utils/mutation_utils.py:421-430](), [agilerl/utils/mutation_utils.py:432-447]()

## Parameter Mutations

Parameter mutations apply stochastic noise to network weights using a sophisticated scheme that includes normal mutations, super mutations, and reset mutations.

**Parameter Mutation Algorithm**
```mermaid
graph TD
    start["parameter_mutation()"] --> check_llm{"LLM Algorithm?"}
    check_llm -->|Yes| warn["Warning + No Mutation"]
    check_llm -->|No| policy_only["Target Policy Network Only"]
    
    policy_only --> classic["classic_parameter_mutation()"]
    classic --> select_keys["Select Weight Matrix Keys"]
    select_keys --> choose_indices["Choose Random Indices"]
    
    choose_indices --> rand_vals["Generate Random Values"]
    rand_vals --> mask_super["Mask: rand < super_mut_prob"]
    rand_vals --> mask_reset["Mask: super_mut_prob ≤ rand < reset_prob"]
    rand_vals --> mask_normal["Mask: rand ≥ reset_prob"]
    
    mask_super --> super_mut["Super Mutation: noise ∝ |weight| × 10"]
    mask_reset --> reset_mut["Reset Mutation: N(0,1)"]
    mask_normal --> normal_mut["Normal Mutation: noise ∝ |weight| × 0.1"]
    
    super_mut --> clamp["Clamp to [-1M, 1M]"]
    reset_mut --> clamp
    normal_mut --> clamp
    clamp --> complete["Complete"]
```
The `parameter_mutation` method [agilerl/hpo/mutation.py:663-788]() applies noise to the weights of the policy network. It first checks if the algorithm is an LLM algorithm, which are currently not supported for parameter mutations [agilerl/hpo/mutation.py:665-667]().

The core logic resides in `classic_parameter_mutation` [agilerl/hpo/mutation.py:697-788](). This function iterates through the parameters of the network and applies different types of noise based on probabilities:
- **Normal Mutation**: Adds noise with a standard deviation proportional to the current weight magnitude (`mutation_sd`) [agilerl/hpo/mutation.py:750-751]().
- **Super Mutation**: Applies a larger noise (10 times `mutation_sd`) for more aggressive exploration [agilerl/hpo/mutation.py:744-745]().
- **Reset Mutation**: Resets weights to a random value sampled from a standard normal distribution, effectively re-initializing a portion of the weights [agilerl/hpo/mutation.py:747-748]().

The `num_mutation_frac` parameter determines the fraction of weights to be mutated [agilerl/hpo/mutation.py:709](). All mutated weights are clamped to a magnitude limit of 1e6 to prevent divergence [agilerl/hpo/mutation.py:753]().

Sources: [agilerl/hpo/mutation.py:663-788](), [agilerl/hpo/mutation.py:697-788]()

## Hyperparameter Mutations

RL hyperparameter mutations modify learning parameters like learning rates, batch sizes, and algorithm-specific parameters. The system uses a configuration-driven approach to determine which hyperparameters can be mutated.

**Hyperparameter Mutation Flow**
```mermaid
graph TD
    start["rl_hyperparam_mutation()"] --> check_config{"hp_config exists?"}
    check_config -->|No| no_mut["No Mutation"]
    check_config -->|Yes| sample["hp_config.sample()"]
    
    sample --> mutate_attr["Get mutate_attr"]
    sample --> mutate_param["Get mutate_param"]
    
    mutate_param --> get_value["mutate_param.value or getattr()"]
    get_value --> new_value["mutate_param.mutate()"]
    new_value --> setattr["setattr(individual, mutate_attr, new_value)"]
    
    setattr --> check_lr{"Learning Rate?"}
    check_lr -->|Yes| reinit_lr["Reinitialize Optimizer"]
    check_lr -->|No| complete["Complete"]
    reinit_lr --> complete
```
The `rl_hyperparam_mutation` method [agilerl/hpo/mutation.py:540-578]() applies mutations to the algorithm's hyperparameters. It relies on the `hp_config` attribute of the `EvolvableAlgorithm` to determine which hyperparameters are mutable and their mutation ranges.

If an `hp_config` is present, it samples a hyperparameter to mutate using `hp_config.sample()` [agilerl/hpo/mutation.py:547](). The `RLParameter` object associated with the sampled hyperparameter then generates a new value using its `mutate()` method [agilerl/hpo/mutation.py:550-551](). This new value is then set on the `individual` agent using `setattr` [agilerl/hpo/mutation.py:552]().

If the mutated hyperparameter is a learning rate, the `reinit_opt` method is called to reinitialize the optimizers with the new learning rate [agilerl/hpo/mutation.py:554-556](). The `mutation_hook` is also called to record the mutation [agilerl/hpo/mutation.py:557]().

Sources: [agilerl/hpo/mutation.py:540-578]()

## Activation Mutations

Activation mutations change the activation functions used in neural networks, but are disabled for certain algorithms that require stable activation functions.

**Activation Mutation Constraints**
```mermaid
graph TD
    start["activation_mutation()"] --> check_algo{"Algorithm in restricted list?"}
    check_algo -->|Yes| warn["Warning + No Mutation"]
    check_algo -->|No| get_modules["Get Evaluation Modules"]
    
    get_modules --> check_activation{"Has activation mutation capability?"}
    check_activation -->|No| warn_capability["Warning + No Mutation"]
    check_activation -->|Yes| permutate["_permutate_activation()"]
    
    permutate --> select_new["Select New Activation"]
    select_new --> change["network.change_activation()"]
    change --> bandit_check{"Bandit Algorithm?"}
    bandit_check -->|Yes| update_exp["Update exp_layer"]
    bandit_check -->|No| complete["Complete"]
    update_exp --> complete
```
The `activation_mutation` method [agilerl/hpo/mutation.py:581-661]() attempts to change the activation functions within an agent's networks. It first checks if the algorithm is in a predefined set of algorithms (`_UNSUPPORTED_ACTIVATION_MUTATION_ALGOS`) that do not support activation mutations (e.g., PPO, DDPG, TD3, IPPO, MADDPG, MATD3) [agilerl/hpo/mutation.py:583-586](). This is because these algorithms often rely on specific activation properties for stability and performance.

For supported algorithms, it retrieves the evolvable modules and then calls `_permutate_activation` [agilerl/hpo/mutation.py:594](). This helper function selects a new activation function from `activation_selection` [agilerl/hpo/mutation.py:637-640]() and applies it to the network using `network.change_activation()` [agilerl/hpo/mutation.py:641](). For bandit algorithms, the `exp_layer` is updated after the activation change [agilerl/hpo/mutation.py:643-645]().

Sources: [agilerl/hpo/mutation.py:581-661](), [agilerl/hpo/mutation.py:637-661]()

## Integration with Evolutionary Training

The mutation system integrates with AgileRL's broader evolutionary training loop through the `tournament_selection_and_mutation()` function, which coordinates tournament selection and mutation application.

**Evolutionary Training Integration**
```mermaid
graph TB
    training_loop["Training Loop"] --> tournament["TournamentSelection.select()"]
    tournament --> elite["Elite Agent"]
    tournament --> population["Selected Population"]
    
    population --> mutation_system["Mutations.mutation()"]
    mutation_system --> device_mgmt["Device Management"]
    device_mgmt --> accelerator_check{"Accelerator?"}
    
    accelerator_check -->|Yes| unwrap["unwrap_models()"]
    accelerator_check -->|No| direct_mut["Apply Mutations"]
    unwrap --> main_process["Main Process Mutation"]
    main_process --> save_temp["Save Temp Checkpoints"]
    save_temp --> load_other["Load on Other Processes"]
    load_other --> wrap["wrap_models()"]
    wrap --> final_pop["Final Population"]
    direct_mut --> final_pop
    
    elite --> save_elite{"Save Elite?"}
    save_elite -->|Yes| checkpoint["Save Checkpoint"]
    save_elite -->|No| continue["Continue Training"]
    checkpoint --> continue
    final_pop --> continue
```
The `Mutations.mutation()` method [agilerl/hpo/mutation.py:413-489]() is the entry point for applying mutations to a population. It iterates through the provided `population` and, for each `individual` (agent), decides which type of mutation to apply based on the configured probabilities [agilerl/hpo/mutation.py:440-449]().

For distributed training using `accelerate.Accelerator`, the mutation process involves additional steps to ensure consistency across processes [agilerl/hpo/mutation.py:253-286]():
1. **Unwrap Models**: Models are unwrapped from the Accelerator for direct manipulation on the main process [agilerl/hpo/mutation.py:260]().
2. **Main Process Mutation**: The actual mutation is performed only on the main process [agilerl/hpo/mutation.py:262]().
3. **Broadcast/Save/Load**: The mutated agent is then broadcast to other processes or saved to temporary checkpoints and reloaded by other processes to synchronize the changes [agilerl/hpo/mutation.py:264-276]().
4. **Wrap Models**: Finally, models are re-wrapped by the Accelerator [agilerl/hpo/mutation.py:278]().

The `mutate_elite` parameter in the `Mutations` constructor [agilerl/hpo/mutation.py:116]() controls whether the elite agent (best performing) is also subjected to mutation. By default, it is `True`, meaning the elite can also be mutated, but it can be set to `False` to preserve the elite unchanged.

Sources: [agilerl/utils/utils.py:605-695](), [agilerl/hpo/mutation.py:413-489](), [agilerl/hpo/mutation.py:253-286]()

---

# Page: Tournament Selection

# Tournament Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/hpo/tournament.py](agilerl/hpo/tournament.py)
- [tests/test_hpo/test_tournament.py](tests/test_hpo/test_tournament.py)
- [tests/test_utils/test_probe_envs_ma.py](tests/test_utils/test_probe_envs_ma.py)
- [tests/test_utils/test_utils.py](tests/test_utils/test_utils.py)

</details>



The Tournament Selection system implements the selection mechanism for evolutionary hyperparameter optimization in AgileRL. This component determines which agents from the current population become parents for the next generation, balancing exploration and exploitation through competitive selection and optional elitism.

For information about the mutation operators applied after selection, see [Mutation System](). For the broader evolutionary optimization framework, see [Evolutionary Hyperparameter Optimization]().

## Purpose and Core Functionality

The `TournamentSelection` class manages the selection process that drives evolutionary optimization of RL agents. It implements tournament-based selection where agents compete based on their fitness scores, with special handling for Large Language Model (LLM) agents that require careful memory management.

The system supports two main selection strategies:
- **Standard Selection**: For traditional RL algorithms with lightweight agent cloning
- **LLM Selection**: For LLM algorithms with memory-efficient distributed processing

Sources: [agilerl/hpo/tournament.py:69-94]()

## Tournament Selection Algorithm

The core selection mechanism uses tournament selection where a subset of agents compete based on their fitness values. The algorithm randomly selects `tournament_size` agents from the population and chooses the agent with the highest fitness as the winner.

```mermaid
flowchart TD
    START["Population with Fitness Scores"] --> ELITE["_elitism()"]
    ELITE --> CHECK_ELITISM{"elitism == True?"}
    
    CHECK_ELITISM -->|Yes| ADD_ELITE["Add Elite to New Population"]
    CHECK_ELITISM -->|No| SKIP_ELITE["Skip Elite Addition"]
    
    ADD_ELITE --> TOURNAMENT_LOOP["For each remaining slot"]
    SKIP_ELITE --> TOURNAMENT_LOOP
    
    TOURNAMENT_LOOP --> SELECT_RANDOM["Randomly select tournament_size agents"]
    SELECT_RANDOM --> FIND_BEST["Find agent with highest fitness"]
    FIND_BEST --> CLONE_WINNER["Clone winner with new index"]
    CLONE_WINNER --> ADD_TO_POP["Add to new population"]
    
    ADD_TO_POP --> MORE_SLOTS{"More slots needed?"}
    MORE_SLOTS -->|Yes| TOURNAMENT_LOOP
    MORE_SLOTS -->|No| RETURN_RESULTS["Return (elite, new_population)"]
```

The tournament selection process operates on fitness rankings rather than raw fitness values, using the most recent fitness scores for evaluation. The `_tournament` method [agilerl/hpo/tournament.py:96-107]() performs this selection.

Sources: [agilerl/hpo/tournament.py:96-107]()

## Elitism and Fitness Evaluation

The elitism mechanism preserves the best-performing agent across generations. The system calculates fitness using `scalar_fitness` [agilerl/utils/population_utils.py](), then ranks the population accordingly. The `_elitism` method [agilerl/hpo/tournament.py:109-123]() handles this.

| Parameter | Purpose | Impact |
|-----------|---------|---------|
| `tournament_size` | Number of agents competing in each tournament | Higher values increase selection pressure |
| `elitism` | Whether to preserve the best agent | Ensures best solutions aren't lost |
| `population_size` | Total number of agents in population | Balances diversity vs computational cost |

The elitism function returns three key components:
- **Elite agent**: Best performing member of the population.
- **Rank array**: Sorted rankings of all agents based on their fitness.
- **Max ID**: Highest agent index, used for assigning new indices to cloned agents.

Sources: [agilerl/hpo/tournament.py:109-123]()

## Standard Agent Selection

For traditional RL algorithms, the selection process is straightforward with efficient agent cloning. The system creates new agent instances by cloning selected parents with updated indices. This is handled by the `_select_standard_agents` method [agilerl/hpo/tournament.py:151-176]().

```mermaid
flowchart TD
    POP["Population"] --> ELITISM["_elitism(population)"]
    ELITISM --> ELITE_AGENT["elite"]
    ELITISM --> RANK_ARRAY["rank"]
    ELITISM --> MAX_ID["max_id"]
    
    ELITE_AGENT --> CHECK_ELITISM{"self.elitism?"}
    CHECK_ELITISM -->|True| ADD_ELITE["new_population.append(elite.clone())"]
    CHECK_ELITISM -->|False| SKIP_ELITE["selection_size = population_size"]
    
    ADD_ELITE --> SET_SIZE["selection_size = population_size - 1"]
    SET_SIZE --> TOURNAMENT_LOOP["for idx in range(selection_size)"]
    SKIP_ELITE --> TOURNAMENT_LOOP
    
    TOURNAMENT_LOOP --> INCREMENT_ID["max_id += 1"]
    INCREMENT_ID --> TOURNAMENT_SELECT["actor_parent = population[_tournament(rank)]"]
    TOURNAMENT_SELECT --> CLONE_PARENT["new_individual = actor_parent.clone(index=max_id, wrap=False)"]
    CLONE_PARENT --> ADD_INDIVIDUAL["new_population.append(new_individual)"]
    
    ADD_INDIVIDUAL --> MORE_NEEDED{"More agents needed?"}
    MORE_NEEDED -->|Yes| TOURNAMENT_LOOP
    MORE_NEEDED -->|No| RETURN["return (elite, new_population, None)"]
```

The cloning process creates independent copies of selected agents with new unique indices, ensuring proper tracking throughout the evolutionary process.

Sources: [agilerl/hpo/tournament.py:151-176]()

## LLM Agent Selection with Memory Management

LLM agents require special handling due to their large memory footprint and distributed training requirements. The selection process includes explicit memory cleanup and accelerator synchronization. This is managed by the `_select_llm_agents` method [agilerl/hpo/tournament.py:192-240](), which utilizes helper functions like `_cleanup_unwanted_llm_slots` [agilerl/hpo/tournament.py:27-39]() and `_clone_llm_population` [agilerl/hpo/tournament.py:41-67]().

```mermaid
flowchart TD
    POP["Population"] --> CHECK_MAIN{"is_main_process()?"}
    
    CHECK_MAIN -->|True| ELITISM["_elitism(population)"]
    CHECK_MAIN -->|False| WAIT_BROADCAST["Wait for broadcast_object_list()"]
    
    ELITISM --> ELITE_IDX["elite_idx, rank, max_id"]
    ELITE_IDX --> BUILD_SELECTION["Build new_population_idxs"]
    BUILD_SELECTION --> FIND_UNWANTED["unwanted_agents = old_idxs - new_idxs"]
    
    FIND_UNWANTED --> BROADCAST_DATA["broadcast_object_list()"]
    
    BROADCAST_DATA --> CLEANUP_UNWANTED["_cleanup_unwanted_llm_slots()"]
    CLEANUP_UNWANTED --> CLONE_POPULATION["_clone_llm_population()"]
    
    CLONE_POPULATION --> RETURN_LLM["return (elite, new_population, old_population_idxs)"]
```

Key differences in LLM selection:
- **Index-based tracking**: Uses agent indices instead of direct references.
- **Memory cleanup**: Explicit `clean_up()` calls on unwanted agents [agilerl/hpo/tournament.py:37]() with `barrier()` synchronization [agilerl/hpo/tournament.py:36]().
- **Distributed coordination**: `broadcast_object_list()` [agilerl/distributed.py]() is used to synchronize selection decisions across processes.
- **Reference management**: `agent_slots` are set to `None` after an agent is cleaned up [agilerl/hpo/tournament.py:58]().
- **Elitism requirement**: `elitism` must be `True` for LLM populations [agilerl/hpo/tournament.py:138-143]().

Sources: [agilerl/hpo/tournament.py:27-67](), [agilerl/hpo/tournament.py:138-143](), [agilerl/hpo/tournament.py:192-240]()

## Integration with Evolutionary Framework

The Tournament Selection system integrates with the broader evolutionary optimization framework through the `select()` method [agilerl/hpo/tournament.py:125-149](), which automatically detects agent types and applies appropriate selection strategies.

```mermaid
flowchart LR
    POPULATION["Population<br/>List[AgentT]"] --> SELECT["TournamentSelection.select()"]
    
    SELECT --> DETECT_TYPE{"isinstance(population[0], LLMAlgorithm)?"}
    DETECT_TYPE -->|True| LLM_PATH["_select_llm_agents()"]
    DETECT_TYPE -->|False| STANDARD_PATH["_select_standard_agents()"]
    
    LLM_PATH --> LLM_ELITE["Elite Agent"]
    LLM_PATH --> LLM_POP["New Population"]
    LLM_PATH --> OLD_POP_IDXS["Old Population Indices"]
    
    STANDARD_PATH --> STD_ELITE["Elite Agent"]
    STANDARD_PATH --> STD_POP["New Population"]
    STANDARD_PATH --> NULL_INDICES["None"]
    
    LLM_ELITE --> MUTATION["Mutation Operators"]
    STD_ELITE --> MUTATION
    LLM_POP --> MUTATION
    STD_POP --> MUTATION
```

The selection process occurs within the evolutionary training loop, where it determines which agents contribute to the next generation before mutation operators are applied.

| Agent Type | Selection Method | Key Features |
|------------|------------------|--------------|
| Standard RL | `_select_standard_agents` [agilerl/hpo/tournament.py:151-176]() | Lightweight cloning, direct references |
| LLM | `_select_llm_agents` [agilerl/hpo/tournament.py:192-240]() | Memory management, distributed coordination, `elitism=True` enforced |

Sources: [agilerl/hpo/tournament.py:125-149](), [agilerl/algorithms/core/base.py:12]()

## Configuration and Parameters

The `TournamentSelection` class is initialized with parameters that control the selection pressure and population dynamics:

```python
TournamentSelection(
    tournament_size=2,      # Agents per tournament
    elitism=True,          # Preserve best agent
    population_size=10,    # Total population size
)
```

- `tournament_size`: The number of agents that compete in each tournament. Must be greater than zero [agilerl/hpo/tournament.py:87]().
- `elitism`: A boolean indicating whether the best agent from the current population is automatically carried over to the next generation. Must be a boolean value [agilerl/hpo/tournament.py:88](). For LLM populations, `elitism` must be `True` [agilerl/hpo/tournament.py:138-143]().
- `population_size`: The total number of agents in the population. Must be greater than zero [agilerl/hpo/tournament.py:89]().

The system automatically adapts its behavior based on the detected algorithm type, with no additional configuration required for LLM vs standard agent handling.

Sources: [agilerl/hpo/tournament.py:73-94]()

---

# Page: Neural Network Architecture

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/modules/base.py](agilerl/modules/base.py)
- [agilerl/modules/cnn.py](agilerl/modules/cnn.py)
- [agilerl/modules/mlp.py](agilerl/modules/mlp.py)
- [agilerl/modules/multi_input.py](agilerl/modules/multi_input.py)
- [agilerl/networks/actors.py](agilerl/networks/actors.py)
- [agilerl/networks/base.py](agilerl/networks/base.py)
- [agilerl/networks/q_networks.py](agilerl/networks/q_networks.py)
- [agilerl/typing.py](agilerl/typing.py)
- [agilerl/utils/evolvable_networks.py](agilerl/utils/evolvable_networks.py)
- [configs/training/bandit/neural_ucb_func_preserving.yaml](configs/training/bandit/neural_ucb_func_preserving.yaml)
- [configs/training/cqn_func_preserving.yaml](configs/training/cqn_func_preserving.yaml)
- [configs/training/dqn/dqn_func_preserving.yaml](configs/training/dqn/dqn_func_preserving.yaml)
- [configs/training/multi_agent/ippo_func_preserving.yaml](configs/training/multi_agent/ippo_func_preserving.yaml)
- [configs/training/multi_agent/maddpg_func_preserving.yaml](configs/training/multi_agent/maddpg_func_preserving.yaml)
- [configs/training/ppo/ppo_func_preserving.yaml](configs/training/ppo/ppo_func_preserving.yaml)
- [docs/evolvable_networks/index.rst](docs/evolvable_networks/index.rst)

</details>



AgileRL's neural network architecture system provides evolvable neural networks that can automatically adapt their structure and parameters during training through evolutionary hyperparameter optimization. This system forms the foundation for all reinforcement learning algorithms in AgileRL, enabling networks to grow, shrink, and modify their architectures based on performance feedback.

This page provides a high-level overview of the evolvable module and network system. For detailed information, refer to the child pages:
- [Evolvable Modules and Networks](#6.1) — Covers the `EvolvableModule` and `EvolvableNetwork` base classes, specific module implementations like `EvolvableMLP`, `EvolvableCNN`, `EvolvableLSTM`, and `EvolvableMultiInput`, and their mutation methods.
- [Q-Networks, Value Functions and Actors](#6.2) — Details the various Q-network and value network variants, deterministic and stochastic actors, and action distributions.
- [Custom Networks and MakeEvolvable](#6.3) — Explains how to use the `MakeEvolvable` wrapper for custom modules, and introduces dummy and GPT modules and agent wrappers.

## System Overview

The neural network architecture is built on a hierarchical foundation with `EvolvableModule` as the base class for all evolvable components, and `EvolvableNetwork` as the specialized base for complete neural networks used in RL algorithms.

### Core Architecture Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        EvolvableModule["EvolvableModule<br/>(agilerl/modules/base.py)"]
        EvolvableNetwork["EvolvableNetwork<br/>(agilerl/networks/base.py)"]
    end

    subgraph "Evolvable Modules"
        EvolvableMLP["EvolvableMLP<br/>(agilerl/modules/mlp.py)"]
        EvolvableCNN["EvolvableCNN<br/>(agilerl/modules/cnn.py)"]
        EvolvableLSTM["EvolvableLSTM<br/>(agilerl/modules/lstm.py)"]
        EvolvableMultiInput["EvolvableMultiInput<br/>(agilerl/modules/multi_input.py)"]
        EvolvableResNet["EvolvableResNet<br/>(agilerl/modules/resnet.py)"]
        EvolvableSimBa["EvolvableSimBa<br/>(agilerl/modules/simba.py)"]
    end

    subgraph "Network Types"
        QNetwork["QNetwork<br/>(agilerl/networks/q_networks.py)"]
        RainbowQNetwork["RainbowQNetwork<br/>(agilerl/networks/q_networks.py)"]
        ContinuousQNetwork["ContinuousQNetwork<br/>(agilerl/networks/q_networks.py)"]
        DeterministicActor["DeterministicActor<br/>(agilerl/networks/actors.py)"]
        StochasticActor["StochasticActor<br/>(agilerl/networks/actors.py)"]
        ValueNetwork["ValueNetwork<br/>(agilerl/networks/value_networks.py)"]
    end

    EvolvableModule --> EvolvableNetwork
    EvolvableModule --> EvolvableMLP
    EvolvableModule --> EvolvableCNN
    EvolvableModule --> EvolvableLSTM
    EvolvableModule --> EvolvableMultiInput
    EvolvableModule --> EvolvableResNet
    EvolvableModule --> EvolvableSimBa

    EvolvableNetwork --> QNetwork
    EvolvableNetwork --> RainbowQNetwork
    EvolvableNetwork --> ContinuousQNetwork
    EvolvableNetwork --> DeterministicActor
    EvolvableNetwork --> StochasticActor
    EvolvableNetwork --> ValueNetwork

    EvolvableMLP --> QNetwork
    EvolvableMLP --> DeterministicActor
    EvolvableCNN --> QNetwork
    EvolvableMultiInput --> QNetwork
```
Sources: [agilerl/modules/base.py:26-28](), [agilerl/networks/base.py:15-22](), [agilerl/networks/base.py:168-170](), [agilerl/networks/q_networks.py:22](), [agilerl/networks/actors.py:43](), [agilerl/modules/mlp.py:13](), [agilerl/modules/cnn.py:16](), [agilerl/modules/multi_input.py:72]()

### Network Component Structure

Each `EvolvableNetwork` follows a consistent encoder-head architecture pattern where observations are processed through an encoder to produce latent features, which are then processed by specialized heads for different tasks.

```mermaid
graph LR
    subgraph "Network Architecture Pattern"
        Input["Observation Input<br/>(TorchObsType)"]
        Encoder["Encoder<br/>(EvolvableModule)"]
        Latent["Latent Features<br/>(latent_dim)"]
        Head["Head Network<br/>(head_net)"]
        Output["Network Output<br/>(actions/values)"]
    end

    Input --> Encoder
    Encoder --> Latent
    Latent --> Head
    Head --> Output

    subgraph "Encoder Types"
        CNN["EvolvableCNN<br/>(image inputs)"]
        MLP["EvolvableMLP<br/>(vector inputs)"]
        MultiInput["EvolvableMultiInput<br/>(dict/tuple inputs)"]
        LSTM["EvolvableLSTM<br/>(sequential inputs)"]
        SimBa["EvolvableSimBa<br/>(vector inputs)"]
        ResNet["EvolvableResNet<br/>(image inputs)"]
    end

    subgraph "Head Types"
        QHead["Q-Value Head<br/>(discrete actions)"]
        ActorHead["Actor Head<br/>(continuous actions)"]
        ValueHead["Value Head<br/>(state values)"]
    end
```
Sources: [agilerl/networks/base.py:177-183](), [agilerl/networks/q_networks.py:103-114](), [agilerl/networks/actors.py:166]()

## Evolvability System

The core innovation of AgileRL's architecture is the mutation system that allows networks to evolve their structure during training. This is implemented through the `@mutation` decorator and specialized mutation methods. For details, see [Evolvable Modules and Networks](#6.1).

### Mutation Types and Methods

The `mutation` decorator [agilerl/modules/base.py:30-65]() registers a method as a mutation function of a specific type. This signals that the module should be recreated after the function has been called.

| Mutation Type | Purpose | Example Methods |
|---------------|---------|-----------------|
| `MutationType.LAYER` | Add/remove entire layers | `add_layer()`, `remove_layer()` |
| `MutationType.NODE` | Modify layer sizes | `add_node()`, `remove_node()`, `add_latent_node()` |
| `MutationType.ACTIVATION` | Change activation functions | `change_activation()` |

The mutation system automatically tracks which methods were applied and recreates networks with preserved parameters using `EvolvableModule.preserve_parameters()` [agilerl/modules/base.py:669-689]().
Sources: [agilerl/modules/base.py:30-65](), [agilerl/modules/base.py:669-689]()

## Network Type Categories

AgileRL provides a range of pre-built evolvable networks tailored for common reinforcement learning tasks. For details, see [Q-Networks, Value Functions and Actors](#6.2).

### Value-Based Networks

Used for algorithms like DQN, Rainbow DQN, and TD3 critics:

- **`QNetwork`**: Basic Q-value estimation for discrete action spaces [agilerl/networks/q_networks.py:22-133]()
- **`RainbowQNetwork`**: Distributional Q-learning with dueling architecture and noisy networks [agilerl/networks/q_networks.py:142-309]()
- **`ContinuousQNetwork`**: Q-value estimation for continuous action spaces (state-action pairs) [agilerl/networks/q_networks.py:312-448]()

### Policy Networks

Used for actor-critic and policy gradient algorithms:

- **`DeterministicActor`**: Outputs deterministic actions (DDPG, TD3) [agilerl/networks/actors.py:43-259]()
- **`StochasticActor`**: Outputs action distributions with sampling capabilities (PPO, SAC) [agilerl/networks/actors.py:262-476]()

### Value Networks

- **`ValueNetwork`**: Outputs a single value given an observation (PPO, bandit algorithms) [agilerl/networks/value_networks.py:16-133]()

### Encoder Modules

Automatically selected based on observation space:

- **`EvolvableMLP`**: For vector observations [agilerl/modules/mlp.py:13-289]()
- **`EvolvableCNN`**: For image observations [agilerl/modules/cnn.py:16-608]()
- **`EvolvableMultiInput`**: For dict/tuple observation spaces [agilerl/modules/multi_input.py:72-490]()
- **`EvolvableLSTM`**: For sequential/recurrent processing [agilerl/modules/lstm.py:16-289]()
- **`EvolvableSimBa`**: For vector observations, using a SimBa architecture [agilerl/modules/simba.py:16-225]()
- **`EvolvableResNet`**: For image observations, using a ResNet architecture [agilerl/modules/resnet.py:16-286]()
Sources: [agilerl/networks/q_networks.py:22-448](), [agilerl/networks/actors.py:43-476](), [agilerl/modules/mlp.py:13-289](), [agilerl/modules/cnn.py:16-608](), [agilerl/modules/multi_input.py:72-490]()

## Configuration and Initialization

Networks are configured through standardized config objects and automatically adapt to environment observation and action spaces.

```python
# Example network initialization pattern
from gymnasium.spaces import Box, Discrete
from agilerl.networks.q_networks import QNetwork
from agilerl.modules.configs import MlpNetConfig

# Assuming env.observation_space and env.action_space are defined
# For example:
# env = gym.make("CartPole-v1")

network = QNetwork(
    observation_space=env.observation_space,
    action_space=env.action_space,
    encoder_config=MlpNetConfig(hidden_size=[64, 64]),
    head_config=MlpNetConfig(hidden_size=[32]),
    latent_dim=32,
    device="cuda"
)
```
The system automatically:
- Selects appropriate encoder architecture based on `observation_space` [agilerl/networks/base.py:200-263]()
- Configures output dimensions based on `action_space` [agilerl/networks/actors.py:159-164]()
- Sets up mutation methods for evolutionary optimization [agilerl/modules/base.py:30-65]()
- Handles parameter preservation during network recreation [agilerl/modules/base.py:669-689]()
Sources: [agilerl/networks/base.py:177-263](), [agilerl/utils/evolvable_networks.py:206-215](), [agilerl/typing.py:44]()

## Integration with RL Algorithms

The evolvable networks integrate seamlessly with AgileRL's algorithm implementations through the `EvolvableAlgorithm` base class. Each algorithm maintains multiple networks (e.g., actor, critic, target networks) that can all evolve independently or together during training.

The mutation and recreation system ensures that:
- Network architectures can change during training
- Parameters are preserved across structural changes [agilerl/networks/base.py:50-61]()
- Multiple networks in an algorithm can share architectural mutations [agilerl/networks/base.py:151-164]()
- Evolution is guided by performance feedback from the training process
Sources: [agilerl/networks/base.py:168-170](), [agilerl/modules/base.py:106-137]()

---

# Page: Evolvable Modules and Networks

# Evolvable Modules and Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/modules/base.py](agilerl/modules/base.py)
- [agilerl/modules/cnn.py](agilerl/modules/cnn.py)
- [agilerl/modules/mlp.py](agilerl/modules/mlp.py)
- [agilerl/modules/multi_input.py](agilerl/modules/multi_input.py)
- [agilerl/networks/actors.py](agilerl/networks/actors.py)
- [agilerl/networks/base.py](agilerl/networks/base.py)
- [agilerl/networks/q_networks.py](agilerl/networks/q_networks.py)
- [agilerl/typing.py](agilerl/typing.py)
- [agilerl/utils/evolvable_networks.py](agilerl/utils/evolvable_networks.py)
- [docs/api/algorithms/dpo.rst](docs/api/algorithms/dpo.rst)
- [tests/test_modules/test_base.py](tests/test_modules/test_base.py)
- [tests/test_modules/test_cnn.py](tests/test_modules/test_cnn.py)

</details>



This document covers the base evolvable network classes and architectural evolution capabilities in AgileRL. It focuses on the foundational `EvolvableModule` and `EvolvableNetwork` classes that enable neural networks to evolve their architecture during training through mutation operations.

For specific network implementations, see [Q-Networks, Value Functions and Actors](), [Actor Networks](), and [Custom Networks and MakeEvolvable](). For the broader evolutionary optimization system, see [Evolutionary Hyperparameter Optimization]().

## Architecture Overview

AgileRL's evolvable networks follow a hierarchical structure where all networks inherit from `EvolvableModule`, which provides the core mutation capabilities. The `EvolvableNetwork` class extends this to provide a standardized architecture for RL networks with automatic encoder building and head network management.

### Network Structure Diagram

```mermaid
graph TB
    subgraph "EvolvableNetwork Structure"
        OBS["observation"] --> ENC["encoder (EvolvableModule)"]
        ENC --> LATENT["latent representation"]
        LATENT --> HEAD["head_net (EvolvableModule)"]
        HEAD --> OUT["network output"]
    end
    
    subgraph "Encoder Types"
        ENC --> CNN["EvolvableCNN"]
        ENC --> MLP["EvolvableMLP"] 
        ENC --> MULTI["EvolvableMultiInput"]
        ENC --> LSTM["EvolvableLSTM"]
        ENC --> SIMBA["EvolvableSimBa"]
        ENC --> RESNET["EvolvableResNet"]
    end
    
    subgraph "Head Types"
        HEAD --> QHEAD["QNetwork head"]
        HEAD --> ACTORHEAD["DeterministicActor head"]
        HEAD --> VALUEHEAD["ValueNetwork head"]
    end
```

Sources: [agilerl/networks/base.py:168-183]()

## EvolvableModule Base Class

The `EvolvableModule` class provides the foundation for all evolvable components in AgileRL. It extends `nn.Module` with mutation capabilities and automatic network recreation.

### Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Mutation Decorators | Methods decorated with `@mutation()` become evolvable | [agilerl/modules/base.py:42-65]() |
| Automatic Recreation | Networks are rebuilt after mutations | [agilerl/modules/base.py:104-137]() |
| Parameter Preservation | Weights are preserved when possible during evolution | [agilerl/modules/base.py:423-453]() |
| Mutation Context | Tracks nested mutations to avoid redundant recreation | [agilerl/modules/base.py:75-165]() |

### Mutation Types

```mermaid
graph LR
    subgraph "MutationType Enum"
        LAYER["MutationType.LAYER"]
        NODE["MutationType.NODE"]
        ACTIVATION["MutationType.ACTIVATION"]
        PARAMETER["MutationType.PARAMETER"]
    end
    
    LAYER --> LAYER_OPS["Add/Remove Layers"]
    NODE --> NODE_OPS["Add/Remove Nodes<br/>Change Parameters"]
    ACTIVATION --> ACT_OPS["Change Activation Functions"]
    PARAMETER --> PARAM_OPS["Change Hyperparameters"]
    
    LAYER_OPS --> RECREATE["recreate_network()"]
    NODE_OPS --> RECREATE
    ACT_OPS --> RECREATE
    PARAM_OPS --> RECREATE
```

Sources: [agilerl/protocols.py:23]()

## EvolvableNetwork Base Class

The `EvolvableNetwork` class provides a standardized structure for RL networks with automatic encoder building based on observation spaces.

### Automatic Encoder Selection

The network automatically selects the appropriate encoder based on the observation space:

```mermaid
flowchart TD
    OBS_SPACE["observation_space"] --> CHECK_TYPE{"Space Type?"}
    
    CHECK_TYPE --> DICT["Dict/Tuple"] --> MULTI_INPUT["EvolvableMultiInput"]
    CHECK_TYPE --> IMAGE["Box (3D)"] --> CNN_CHECK{"is_image_space?"}
    CHECK_TYPE --> BOX2D["Box (2D)"] --> RECURRENT_CHECK{"recurrent=True?"}
    CHECK_TYPE --> BOX1D["Box (1D/0D)"] --> VECTOR_CHECK{"simba=True?"}
    
    CNN_CHECK --> |Yes| CNN_ENC["EvolvableCNN"]
    CNN_CHECK --> |No| FLATTEN["nn.Flatten + EvolvableMLP"]
    
    RECURRENT_CHECK --> |Yes| LSTM_ENC["EvolvableLSTM"] 
    RECURRENT_CHECK --> |No| FLATTEN
    
    VECTOR_CHECK --> |Yes| SIMBA_ENC["EvolvableSimBa"]
    VECTOR_CHECK --> |No| MLP_ENC["EvolvableMLP"]
```

Sources: [agilerl/networks/base.py:32-33](), [agilerl/utils/evolvable_networks.py:218]()

### Latent Space Evolution

Networks can evolve their latent dimension within specified bounds:

```python
# Example latent space mutations
@mutation(MutationType.NODE)
def add_latent_node(self, numb_new_nodes: Optional[int] = None) -> Dict[str, Any]: # agilerl/networks/base.py:420-437
    # ... implementation ...

@mutation(MutationType.NODE) 
def remove_latent_node(self, numb_new_nodes: Optional[int] = None) -> Dict[str, Any]: # agilerl/networks/base.py:439-456
    # ... implementation ...
```

Sources: [agilerl/networks/base.py:420-456]()

## Mutation System

The mutation system enables networks to evolve their architecture during training. Mutations are applied through decorated methods and trigger automatic network recreation.

### Mutation Flow Diagram

```mermaid
sequenceDiagram
    participant ALG as "Algorithm"
    participant NET as "EvolvableNetwork"
    participant MOD as "EvolvableModule"
    participant CTX as "MutationContext"
    
    ALG->>NET: apply_mutation()
    NET->>CTX: __enter__()
    CTX->>NET: increment mutation_depth
    NET->>MOD: encoder.add_layer()
    MOD->>MOD: modify architecture
    MOD->>CTX: __exit__()
    CTX->>NET: mutation_depth == 0?
    NET->>NET: recreate_network()
    NET->>NET: preserve_parameters()
    CTX->>ALG: mutation complete
```

Sources: [agilerl/modules/base.py:75-136](), [agilerl/modules/base.py:167-194]()

### Built-in Mutation Methods

Different evolvable modules provide specific mutation methods:

| Module | Layer Mutations | Node Mutations |
|--------|----------------|----------------|
| `EvolvableMLP` | `add_layer()`, `remove_layer()` | `add_node()`, `remove_node()` |
| `EvolvableCNN` | `add_layer()`, `remove_layer()` | `add_channel()`, `remove_channel()`, `change_kernel()` |
| `EvolvableNetwork` | (inherited from components) | `add_latent_node()`, `remove_latent_node()` |

Sources: [agilerl/modules/mlp.py:193-261](), [agilerl/modules/cnn.py:457-578](), [agilerl/networks/base.py:420-456]()

## Network Recreation

After mutations, networks must be recreated to reflect architectural changes while preserving learned parameters where possible.

### Recreation Process

```mermaid
graph TD
    MUTATION["Mutation Applied"] --> CHECK_DEPTH{"mutation_depth == 0?"}
    CHECK_DEPTH --> |No| WAIT["Wait for outer mutation"]
    CHECK_DEPTH --> |Yes| RECREATE["recreate_network()"]
    
    RECREATE --> ENCODER_REC["recreate_encoder()"]
    RECREATE --> HEAD_REC["recreate head_net"]
    
    ENCODER_REC --> PRESERVE_ENC["preserve_parameters(old_encoder, new_encoder)"]
    HEAD_REC --> PRESERVE_HEAD["preserve_parameters(old_head, new_head)"]
    
    PRESERVE_ENC --> COMPLETE["Recreation Complete"]
    PRESERVE_HEAD --> COMPLETE
```

Sources: [agilerl/modules/base.py:104-131](), [agilerl/networks/base.py:458-468]()

### Parameter Preservation

The `preserve_parameters()` method intelligently copies weights between old and new networks:

```python
# Key parameter preservation logic
if old_size == new_size:
    param.data = old_param.data  # Direct copy
elif "norm" not in key:
    slice_index = tuple(slice(0, min(o, n)) for o, n in zip(old_size, new_size))
    param.data[slice_index] = old_param.data[slice_index]  # Partial copy
```

Sources: [agilerl/modules/base.py:423-453]()

## Built-in Evolvable Modules

AgileRL provides several evolvable modules that can be used as building blocks:

### Module Comparison

| Module | Use Case | Key Features |
|--------|----------|--------------|
| `EvolvableMLP` | Dense layers | Variable layers, nodes, activations |
| `EvolvableCNN` | Image processing | Variable channels, kernels, layers |
| `EvolvableMultiInput` | Complex observations | Handles Dict/Tuple spaces |
| `EvolvableLSTM` | Sequential data | Recurrent processing |
| `EvolvableSimBa` | Efficient dense | Residual blocks with scaling |
| `EvolvableResNet` | Deep image processing | Residual connections |

Sources: [agilerl/modules/mlp.py:11-289](), [agilerl/modules/cnn.py:168-608](), [agilerl/modules/multi_input.py:73-519](), [agilerl/networks/base.py:15-22]()

### Network Configuration

Networks are configured through dataclass configs that specify architecture parameters. These configurations are used to assert correct network configurations for different module types.

```python
# Example configurations
MlpNetConfig(hidden_size=[64, 64], activation="ReLU")
CnnNetConfig(channel_size=[32, 64], kernel_size=[3, 3], stride_size=[1, 1])
```

The `assert_correct_mlp_net_config` function [agilerl/networks/base.py:64-77]() ensures that MLP configurations include a `hidden_size` list with at least one element. Similarly, `assert_correct_simba_net_config` [agilerl/networks/base.py:80-96]() checks for `hidden_size` (as an integer) and `num_blocks`. For CNNs, `assert_correct_cnn_net_config` [agilerl/networks/base.py:99-120]() validates `channel_size`, `kernel_size`, and `stride_size` as lists. LSTM configurations are checked by `assert_correct_lstm_net_config` [agilerl/networks/base.py:123-137]() for an integer `hidden_state_size`.

Sources: [agilerl/networks/base.py:64-137](), [agilerl/modules/configs.py]()

The evolvable network system provides a flexible foundation for evolving neural network architectures during RL training, enabling automatic discovery of optimal network structures for specific tasks and environments.

---

# Page: Q-Networks, Value Functions and Actors

# Q-Networks, Value Functions and Actors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/modules/base.py](agilerl/modules/base.py)
- [agilerl/modules/cnn.py](agilerl/modules/cnn.py)
- [agilerl/modules/mlp.py](agilerl/modules/mlp.py)
- [agilerl/modules/multi_input.py](agilerl/modules/multi_input.py)
- [agilerl/networks/actors.py](agilerl/networks/actors.py)
- [agilerl/networks/base.py](agilerl/networks/base.py)
- [agilerl/networks/distributions.py](agilerl/networks/distributions.py)
- [agilerl/networks/q_networks.py](agilerl/networks/q_networks.py)
- [agilerl/typing.py](agilerl/typing.py)
- [agilerl/utils/evolvable_networks.py](agilerl/utils/evolvable_networks.py)
- [configs/training/ppo/ppo.yaml](configs/training/ppo/ppo.yaml)
- [tests/test_modules/test_multi_input.py](tests/test_modules/test_multi_input.py)
- [tests/test_networks/test_actors.py](tests/test_networks/test_actors.py)
- [tests/test_networks/test_q_networks.py](tests/test_networks/test_q_networks.py)
- [tests/test_networks/test_value_functions.py](tests/test_networks/test_value_functions.py)

</details>



This document covers the Q-network and value function implementations in AgileRL, which are neural networks that approximate state-action value functions or state value functions for value-based reinforcement learning algorithms. These networks predict the expected return for taking specific actions in given states (Q-networks) or the expected return from a given state (value networks). They are fundamental components of algorithms like DQN, Rainbow DQN, DDPG, and TD3.

This page also details the actor networks, which are responsible for outputting actions or action distributions. These are used in policy-gradient algorithms such as DDPG, SAC, TD3, and PPO.

For the base evolvable network infrastructure, see [6.1. Evolvable Modules and Networks]().

## Overview

AgileRL provides several network implementations that inherit from the `EvolvableNetwork` base class, enabling architectural evolution during training. All these networks automatically build appropriate encoders based on the observation space and use evolvable MLP heads for value or action prediction.

## Network Class Hierarchy

```mermaid
graph TD
    EvolvableModule["EvolvableModule<br/>(agilerl/modules/base.py)"]
    EvolvableNetwork["EvolvableNetwork<br/>(agilerl/networks/base.py)"]

    subgraph "Q-Networks"
        QNetwork["QNetwork<br/>(agilerl/networks/q_networks.py)"]
        RainbowQNetwork["RainbowQNetwork<br/>(agilerl/networks/q_networks.py)"]
        ContinuousQNetwork["ContinuousQNetwork<br/>(agilerl/networks/q_networks.py)"]
    end

    subgraph "Value Networks"
        ValueNetwork["ValueNetwork<br/>(agilerl/networks/value_networks.py)"]
    end

    subgraph "Actor Networks"
        DeterministicActor["DeterministicActor<br/>(agilerl/networks/actors.py)"]
        StochasticActor["StochasticActor<br/>(agilerl/networks/actors.py)"]
    end

    EvolvableModule --> EvolvableNetwork

    EvolvableNetwork --> QNetwork
    EvolvableNetwork --> RainbowQNetwork
    EvolvableNetwork --> ContinuousQNetwork
    EvolvableNetwork --> ValueNetwork
    EvolvableNetwork --> DeterministicActor
    EvolvableNetwork --> StochasticActor

    QNetwork -.-> DiscreteSpace["gymnasium.spaces.Discrete"]
    QNetwork -.-> MultiDiscreteSpace["gymnasium.spaces.MultiDiscrete"]
    RainbowQNetwork -.-> DiscreteSpace2["gymnasium.spaces.Discrete"]
    ContinuousQNetwork -.-> BoxSpace["gymnasium.spaces.Box"]
    DeterministicActor -.-> BoxSpace2["gymnasium.spaces.Box"]
    DeterministicActor -.-> DiscreteSpace3["gymnasium.spaces.Discrete"]
    StochasticActor -.-> BoxSpace3["gymnasium.spaces.Box"]
    StochasticActor -.-> DiscreteSpace4["gymnasium.spaces.Discrete"]
```

Sources: [agilerl/networks/base.py:168-170](), [agilerl/networks/q_networks.py:22-23](), [agilerl/networks/q_networks.py:142-143](), [agilerl/networks/q_networks.py:294-295](), [agilerl/networks/value_networks.py:22-23](), [agilerl/networks/actors.py:43-44](), [agilerl/networks/actors.py:250-251]()

## Network Architecture Components

All networks (Q-networks, Value Networks, and Actors) follow a consistent encoder-head architecture where the encoder processes observations into latent representations and the head performs the final prediction:

```mermaid
graph LR
    Input["obs: TorchObsType"] --> Encoder["encoder: EvolvableModule"]
    Encoder --> Latent["latent: torch.Tensor"]
    Latent --> Head["head_net: EvolvableMLP | DuelingDistributionalMLP | EvolvableDistribution"]
    Head --> Output["Output: torch.Tensor | EvolvableDistribution"]

    subgraph "Encoder Types"
        CNN["EvolvableCNN<br/>(image spaces)"]
        MLP["EvolvableMLP<br/>(vector spaces)"]
        MultiInput["EvolvableMultiInput<br/>(dict/tuple spaces)"]
        LSTM["EvolvableLSTM<br/>(recurrent)"]
        SimBa["EvolvableSimBa<br/>(vector spaces, SimBa)"]
    end

    Encoder -.-> CNN
    Encoder -.-> MLP
    Encoder -.-> MultiInput
    Encoder -.-> LSTM
    Encoder -.-> SimBa
```

Sources: [agilerl/networks/base.py:177-263](), [agilerl/networks/base.py:470-534]()

## Q-Networks

Q-networks approximate the state-action value function $Q(s, a)$.

### QNetwork (Discrete Actions)

The `QNetwork` class [agilerl/networks/q_networks.py:22-133]() handles discrete and multi-discrete action spaces, outputting Q-values for each possible action.

#### Architecture

| Component | Type | Purpose |
|-----------|------|---------|
| `encoder` | `EvolvableModule` | Feature extraction from observations |
| `head_net` | `EvolvableMLP` | Maps latent features to Q-values |
| `num_actions` | `int` | Number of discrete actions |
| `latent_dim` | `int` | Dimension of latent representation |

#### Forward Pass

```mermaid
graph LR
    obs["obs"] --> extract["extract_features()"]
    extract --> latent["latent"]
    latent --> head["head_net()"]
    head --> qvals["Q-values<br/>[batch_size, num_actions]"]
```

The `forward` method [agilerl/networks/q_networks.py:116-126]() implements:
1. Extract features using `self.extract_features(obs)`
2. Pass latent representation through `self.head_net(latent)`
3. Return Q-values tensor with shape `[batch_size, num_actions]`

Sources: [agilerl/networks/q_networks.py:22-133](), [agilerl/networks/q_networks.py:98-99](), [agilerl/networks/q_networks.py:116-126]()

### RainbowQNetwork (Distributional)

The `RainbowQNetwork` [agilerl/networks/q_networks.py:142-284]() implements distributional Q-learning with dueling architecture and noisy networks from the Rainbow DQN paper. It outputs probability distributions over value supports rather than point estimates.

#### Key Features

- **Distributional Values**: Uses `support` tensor and `num_atoms` for value distribution.
- **Dueling Architecture**: Separates value and advantage estimation via `DuelingDistributionalMLP` [agilerl/networks/custom_modules.py]().
- **Noisy Networks**: Supports noisy linear layers with `noise_std` parameter.
- **Layer Normalization**: Enhanced stability for encoder and head networks.

#### Architecture Components

| Component | Type | Purpose |
|-----------|------|---------|
| `head_net` | `DuelingDistributionalMLP` | Dueling network with distributional outputs |
| `support` | `torch.Tensor` | Value support for distribution |
| `num_atoms` | `int` | Number of atoms in value distribution |
| `noise_std` | `float` | Standard deviation for noisy layers |

#### Forward Pass Options

The `forward` method [agilerl/networks/q_networks.py:252-268]() accepts additional parameters:
- `q`: Return Q-values (default) or raw distributions.
- `log`: Return log probabilities instead of probabilities.

Sources: [agilerl/networks/q_networks.py:142-284](), [agilerl/networks/q_networks.py:252-268]()

### ContinuousQNetwork (Continuous Actions)

The `ContinuousQNetwork` [agilerl/networks/q_networks.py:294-423]() handles continuous action spaces by concatenating state and action representations before Q-value prediction, commonly used in DDPG and TD3 algorithms.

#### Architecture Differences

```mermaid
graph LR
    obs["obs"] --> encoder["encoder"]
    actions["actions"] --> concat["torch.cat()"]
    encoder --> latent["latent"]
    latent --> concat
    concat --> head["head_net"]
    head --> qval["Q-value<br/>[batch_size, 1]"]

    subgraph "Action Processing"
        raw_actions["raw actions"] --> normalize["layer_norm<br/>(if enabled)"]
        normalize --> processed["processed actions"]
        processed --> concat
    end
```

#### Key Features

- **State-Action Input**: Concatenates latent state features with action vectors.
- **Action Normalization**: Optional layer normalization for actions when `normalize_actions=True`.
- **Single Output**: Returns scalar Q-value for state-action pair.
- **Continuous Support**: Handles `gymnasium.spaces.Box` action spaces.

#### Forward Method Signature

The `forward` method [agilerl/networks/q_networks.py:385-409]() requires both observations and actions:
```python
def forward(self, obs: TorchObsType, actions: ArrayOrTensor) -> torch.Tensor
```

Sources: [agilerl/networks/q_networks.py:294-423](), [agilerl/networks/q_networks.py:385-409]()

## Value Networks

Value networks approximate the state value function $V(s)$.

### ValueNetwork

The `ValueNetwork` class [agilerl/networks/value_networks.py:22-133]() approximates the value function $V(s)$, which estimates the expected return from a given state. This is commonly used in actor-critic methods or as a baseline for policy gradient algorithms.

#### Architecture

| Component | Type | Purpose |
|-----------|------|---------|
| `encoder` | `EvolvableModule` | Feature extraction from observations |
| `head_net` | `EvolvableMLP` | Maps latent features to a single value |
| `latent_dim` | `int` | Dimension of latent representation |

#### Forward Pass

```mermaid
graph LR
    obs["obs"] --> extract["extract_features()"]
    extract --> latent["latent"]
    latent --> head["head_net()"]
    head --> value["Value<br/>[batch_size, 1]"]
```

The `forward` method [agilerl/networks/value_networks.py:116-126]() implements:
1. Extract features using `self.extract_features(obs)`
2. Pass latent representation through `self.head_net(latent)`
3. Return a value tensor with shape `[batch_size, 1]`

Sources: [agilerl/networks/value_networks.py:22-133](), [agilerl/networks/value_networks.py:116-126]()

## Actor Networks

Actor networks are policies that map states to actions or distributions over actions.

### DeterministicActor

The `DeterministicActor` class [agilerl/networks/actors.py:43-248]() outputs a deterministic action given an observation. This is typically used in off-policy algorithms like DDPG, TD3, and SAC where the policy directly outputs the action.

#### Architecture

| Component | Type | Purpose |
|-----------|------|---------|
| `encoder` | `EvolvableModule` | Feature extraction from observations |
| `head_net` | `EvolvableMLP` | Maps latent features to action values |
| `output_activation` | `str` | Activation function for the output layer (e.g., "Tanh" for continuous, "GumbelSoftmax" for discrete) |
| `action_low`, `action_high` | `torch.Tensor` | Bounds for continuous action spaces, used for rescaling |

#### Action Rescaling

For continuous action spaces (`gymnasium.spaces.Box`), the network output is rescaled from the activation function's range (e.g., `[-1, 1]` for Tanh) to the environment's action space bounds `[action_low, action_high]` using the `rescale_action` static method [agilerl/networks/actors.py:168-180]().

#### Forward Pass

```mermaid
graph LR
    obs["obs"] --> extract["extract_features()"]
    extract --> latent["latent"]
    latent --> head["head_net()"]
    head --> raw_action["raw_action"]
    raw_action --> rescale["rescale_action()<br/>(if continuous)"]
    rescale --> action["action<br/>[batch_size, action_dim]"]
```

The `forward` method [agilerl/networks/actors.py:230-248]() implements:
1. Extract features using `self.extract_features(obs)`.
2. Pass latent representation through `self.head_net(latent)`.
3. If the action space is continuous, rescale the output to the environment's action bounds.
4. Return the action tensor.

Sources: [agilerl/networks/actors.py:43-248](), [agilerl/networks/actors.py:168-180](), [agilerl/networks/actors.py:230-248]()

### StochasticActor

The `StochasticActor` class [agilerl/networks/actors.py:250-476]() outputs a distribution over actions, from which an action can be sampled. This is typically used in on-policy algorithms like PPO and A2C, and also in off-policy algorithms like SAC.

#### Architecture

| Component | Type | Purpose |
|-----------|------|---------|
| `encoder` | `EvolvableModule` | Feature extraction from observations |
| `head_net` | `EvolvableMLP` | Maps latent features to distribution parameters (e.g., mean and log standard deviation) |
| `distribution` | `EvolvableDistribution` | Creates and manages the action distribution (e.g., `Normal`, `Categorical`) |

#### Action Distributions

The `StochasticActor` supports different action distributions based on the action space:
- **Continuous (`gymnasium.spaces.Box`)**: Uses a `Normal` distribution, outputting mean and log standard deviation.
- **Discrete (`gymnasium.spaces.Discrete`)**: Uses a `Categorical` distribution, outputting logits.

The `EvolvableDistribution` class [agilerl/networks/distributions.py]() handles the creation and sampling from these distributions.

#### Forward Pass

```mermaid
graph LR
    obs["obs"] --> extract["extract_features()"]
    extract --> latent["latent"]
    latent --> head["head_net()"]
    head --> dist_params["distribution_parameters"]
    dist_params --> create_dist["distribution.create_distribution()"]
    create_dist --> action_dist["action_distribution"]
    action_dist --> sample["sample()"]
    action_dist --> log_prob["log_prob()"]
    sample --> action["action"]
    log_prob --> log_p["log_prob"]
```

The `forward` method [agilerl/networks/actors.py:439-476]() returns an `EvolvableDistribution` object, which can then be used to `sample()` actions and compute `log_prob()`:
1. Extract features using `self.extract_features(obs)`.
2. Pass latent representation through `self.head_net(latent)` to get distribution parameters.
3. Create an `EvolvableDistribution` object using these parameters.
4. Return the `EvolvableDistribution` object.

Sources: [agilerl/networks/actors.py:250-476](), [agilerl/networks/actors.py:439-476](), [agilerl/networks/distributions.py]()

## Evolution Capabilities

All Q-networks, Value Networks, and Actor Networks inherit mutation capabilities from `EvolvableNetwork`, enabling architectural evolution during training:

### Mutation Types

| Mutation | Target | Effect |
|----------|--------|--------|
| `add_latent_node` | Latent dimension | Increases representational capacity |
| `remove_latent_node` | Latent dimension | Reduces network complexity |
| `encoder.*` | Encoder architecture | Modifies feature extraction |
| `head_net.*` | MLP head | Changes prediction capacity |

### Network Recreation

When mutations modify architecture, the `recreate_network` method [agilerl/networks/base.py:420-456]() preserves learned parameters:

```mermaid
graph TD
    mutation["Mutation Applied"] --> recreate["recreate_network()"]
    recreate --> encoder_rec["recreate_encoder()"]
    recreate --> head_rec["Recreate head_net"]
    head_rec --> preserve["preserve_parameters()"]
    preserve --> new_net["Updated Network"]
```

Sources: [agilerl/networks/base.py:420-456](), [agilerl/networks/q_networks.py:128-140](), [agilerl/networks/q_networks.py:270-283](), [agilerl/networks/q_networks.py:411-422](), [agilerl/networks/value_networks.py:128-139](), [agilerl/networks/actors.py:209-228](), [agilerl/networks/actors.py:420-437]()

## Integration with RL Algorithms

These networks integrate with AgileRL algorithms through standardized interfaces:

### Usage Patterns

| Algorithm | Network Type | Purpose |
|-----------|--------------|---------|
| DQN | `QNetwork` | Action-value estimation |
| Rainbow DQN | `RainbowQNetwork` | Distributional value learning |
| DDPG | `DeterministicActor`, `ContinuousQNetwork` | Policy and critic networks |
| TD3 | `DeterministicActor`, `ContinuousQNetwork` | Policy and twin critic networks |
| PPO | `StochasticActor`, `ValueNetwork` | Policy and value networks |
| SAC | `StochasticActor`, `ContinuousQNetwork` | Policy and critic networks |
| CQL | `ContinuousQNetwork` | Conservative Q-learning |

### Configuration

Networks are configured through `head_config` and `encoder_config` parameters, with automatic encoder selection based on observation space type detected in the `EvolvableNetwork` base class.

Sources: [agilerl/networks/base.py:177-263](), [agilerl/networks/q_networks.py:87-93](), [agilerl/networks/q_networks.py:355-370](), [agilerl/networks/value_networks.py:87-93](), [agilerl/networks/actors.py:105-118](), [agilerl/networks/actors.py:312-325]()

---

# Page: Custom Networks and MakeEvolvable

# Custom Networks and MakeEvolvable

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/modules/dummy.py](agilerl/modules/dummy.py)
- [agilerl/networks/custom_modules.py](agilerl/networks/custom_modules.py)
- [agilerl/wrappers/agent.py](agilerl/wrappers/agent.py)
- [agilerl/wrappers/make_evolvable.py](agilerl/wrappers/make_evolvable.py)
- [tests/test_wrappers/test_agent.py](tests/test_wrappers/test_agent.py)

</details>



This document covers the `MakeEvolvable` wrapper class and AgileRL's approach to making arbitrary PyTorch neural networks evolvable. The `MakeEvolvable` wrapper enables evolutionary hyperparameter optimization on custom network architectures by automatically detecting their structure and providing mutation capabilities.

For information about pre-built evolvable network architectures, see [Mutation System](#5.1). For specific network types like Q-networks and actor networks, see [Q-Networks, Value Functions and Actors](#6.2).

## Overview and Purpose

The `MakeEvolvable` class serves as a bridge between standard PyTorch neural networks and AgileRL's evolutionary optimization system. It automatically analyzes the architecture of an existing network and reconstructs it as an evolvable module capable of structural and parametric mutations.

**Important Deprecation Notice**: The `MakeEvolvable` class will be deprecated in future releases. The recommended approach is to define evolvable networks directly through the `EvolvableModule` and `EvolvableNetwork` class hierarchies. [agilerl/wrappers/make_evolvable.py:85-93]()

```mermaid
graph TB
    subgraph "Custom Network Integration"
        PYTORCH["PyTorch nn.Module"]
        INPUT["input_tensor"]
        SECONDARY["secondary_input_tensor"]
        
        PYTORCH --> MAKE_EVO["MakeEvolvable"]
        INPUT --> MAKE_EVO
        SECONDARY --> MAKE_EVO
    end
    
    subgraph "Architecture Detection"
        MAKE_EVO --> DETECT["detect_architecture()"]
        DETECT --> HOOKS["Forward Hooks"]
        HOOKS --> ANALYSIS["Layer Analysis"]
        ANALYSIS --> INFO["Architecture Info"]
    end
    
    subgraph "Network Construction"
        INFO --> BUILD["build_networks()"]
        BUILD --> FEATURE["feature_net"]
        BUILD --> VALUE["value_net"]
        BUILD --> ADVANTAGE["advantage_net"]
    end
    
    subgraph "Mutation System"
        FEATURE --> MUTATIONS["Mutation Methods"]
        VALUE --> MUTATIONS
        ADVANTAGE --> MUTATIONS
        
        MUTATIONS --> LAYER_MUT["Layer Mutations"]
        MUTATIONS --> NODE_MUT["Node Mutations"]
        MUTATIONS --> ACTIVATION_MUT["Activation Mutations"]
    end
    
    style MAKE_EVO fill:#f9f,stroke:#333,stroke-width:2px
    style DETECT fill:#bbf,stroke:#333,stroke-width:2px
    style BUILD fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [agilerl/wrappers/make_evolvable.py:42-163]()

## Architecture Detection Process

The `MakeEvolvable` wrapper uses a sophisticated architecture detection system that performs a forward pass through the network while registering hooks to capture layer information.

### Detection Workflow

```mermaid
graph TD
    START["detect_architecture()"] --> HOOKS["Register Forward Hooks"]
    HOOKS --> FORWARD["Forward Pass with input_tensor"]
    FORWARD --> COLLECT["Collect Layer Information"]
    
    subgraph "Layer Type Detection"
        COLLECT --> CONV_CHECK["Conv2d/Conv3d Layers"]
        COLLECT --> LINEAR_CHECK["Linear Layers"]
        COLLECT --> NORM_CHECK["Normalization Layers"]
        COLLECT --> POOL_CHECK["Pooling Layers"]
        COLLECT --> ACT_CHECK["Activation Layers"]
    end
    
    subgraph "Information Storage"
        CONV_CHECK --> CNN_INFO["cnn_layer_info"]
        LINEAR_CHECK --> MLP_INFO["mlp_layer_info"]
        NORM_CHECK --> CNN_INFO
        NORM_CHECK --> MLP_INFO
        POOL_CHECK --> CNN_INFO
        ACT_CHECK --> CNN_INFO
        ACT_CHECK --> MLP_INFO
    end
    
    subgraph "Architecture Classification"
        CNN_INFO --> ARCH_TYPE["self.arch = 'cnn' or 'mlp'"]
        MLP_INFO --> ARCH_TYPE
        ARCH_TYPE --> PARAMS["Set Architecture Parameters"]
    end
    
    PARAMS --> CLEANUP["Remove Hooks"]
```

The detection process captures:
- **Convolutional layers**: Channel sizes, kernel sizes, stride, padding
- **Linear layers**: Input/output feature dimensions
- **Normalization layers**: BatchNorm, LayerNorm, InstanceNorm
- **Pooling layers**: MaxPool, AvgPool configurations
- **Activation functions**: ReLU, Tanh, Sigmoid, etc.

Sources: [agilerl/wrappers/make_evolvable.py:283-482]()

## Network Building and Reconstruction

After architecture detection, `MakeEvolvable` reconstructs the network using evolvable components that support mutation operations.

### Network Components

| Component | Purpose | When Created |
|-----------|---------|--------------|
| `feature_net` | Main feature extraction network | Always |
| `value_net` | Value estimation (for Rainbow DQN or CNN architectures) | CNN or Rainbow configurations |
| `advantage_net` | Advantage estimation (for Rainbow DQN) | Rainbow DQN only |

### Building Process

```mermaid
graph TB
    subgraph "Network Building Decision Tree"
        BUILD_START["build_networks()"] --> HAS_CNN{"has_conv_layers?"}
        
        HAS_CNN -->|Yes| CNN_PATH["CNN Architecture"]
        HAS_CNN -->|No| MLP_PATH["MLP Architecture"]
        
        CNN_PATH --> CREATE_CNN["create_cnn()"]
        CREATE_CNN --> CNN_OUTPUT["Calculate CNN Output Size"]
        CNN_OUTPUT --> CNN_MLP["create_mlp() for value_net"]
        
        MLP_PATH --> RAINBOW_CHECK{"rainbow?"}
        RAINBOW_CHECK -->|Yes| RAINBOW_NETS["Create feature_net, value_net, advantage_net"]
        RAINBOW_CHECK -->|No| SIMPLE_NET["Create single feature_net"]
        
        CNN_MLP --> RAINBOW_CNN{"rainbow?"}
        RAINBOW_CNN -->|Yes| CNN_RAINBOW["Add advantage_net"]
        RAINBOW_CNN -->|No| CNN_SIMPLE["Standard CNN"]
    end
    
    subgraph "MLP Factory"
        CREATE_MLP["create_mlp()"] --> MLP_LAYERS["Sequential Layers"]
        MLP_LAYERS --> LINEAR_LAYER["Linear/NoisyLinear"]
        MLP_LAYERS --> NORM_LAYER["Normalization"]
        MLP_LAYERS --> ACTIVATION_LAYER["Activation"]
    end
    
    subgraph "CNN Factory" 
        CREATE_CNN_FUNC["create_cnn()"] --> CNN_LAYERS["Sequential Layers"]
        CNN_LAYERS --> CONV_LAYER["Conv2d/Conv3d"]
        CNN_LAYERS --> CNN_NORM["Normalization"]
        CNN_LAYERS --> CNN_ACT["Activation"]
        CNN_LAYERS --> POOLING["Pooling"]
    end
```

Sources: [agilerl/wrappers/make_evolvable.py:484-793]()

## Mutation Capabilities

The `MakeEvolvable` wrapper supports comprehensive mutation operations for evolutionary optimization.

### Mutation Categories

```mermaid
graph TB
    subgraph "MLP Mutations"
        MLP_LAYER["Layer Mutations"] --> ADD_MLP_LAYER["add_mlp_layer()"]
        MLP_LAYER --> REMOVE_MLP_LAYER["remove_mlp_layer()"]
        
        MLP_NODE["Node Mutations"] --> ADD_MLP_NODE["add_mlp_node()"]
        MLP_NODE --> REMOVE_MLP_NODE["remove_mlp_node()"]
    end
    
    subgraph "CNN Mutations"
        CNN_LAYER["Layer Mutations"] --> ADD_CNN_LAYER["add_cnn_layer()"]
        CNN_LAYER --> REMOVE_CNN_LAYER["remove_cnn_layer()"]
        
        CNN_NODE["Node Mutations"] --> ADD_CNN_CHANNEL["add_cnn_channel()"]
        CNN_NODE --> REMOVE_CNN_CHANNEL["remove_cnn_channel()"]
        CNN_NODE --> CHANGE_KERNEL["change_cnn_kernel()"]
    end
    
    subgraph "Global Mutations"
        ACTIVATION["Activation Mutations"] --> CHANGE_ACT["change_activation()"]
    end
    
    subgraph "Constraints"
        LIMITS["Hard Limits"] --> MIN_MAX_LAYERS["min/max_hidden_layers"]
        LIMITS --> MIN_MAX_NODES["min/max_mlp_nodes"]
        LIMITS --> MIN_MAX_CHANNELS["min/max_channel_size"]
    end
    
    ADD_MLP_LAYER --> RECREATE["recreate_network()"]
    REMOVE_MLP_LAYER --> RECREATE
    ADD_CNN_LAYER --> RECREATE
    REMOVE_CNN_LAYER --> RECREATE
    ADD_MLP_NODE --> RECREATE
    REMOVE_MLP_NODE --> RECREATE
    ADD_CNN_CHANNEL --> RECREATE
    REMOVE_CNN_CHANNEL --> RECREATE
```

### Mutation Constraints

| Parameter | Default Min | Default Max | Purpose |
|-----------|-------------|-------------|---------|
| `min_hidden_layers` | 1 | - | Minimum MLP layers |
| `max_hidden_layers` | 3 | - | Maximum MLP layers |
| `min_mlp_nodes` | 64 | - | Minimum nodes per layer |
| `max_mlp_nodes` | 1024 | - | Maximum nodes per layer |
| `min_cnn_hidden_layers` | 1 | - | Minimum CNN layers |
| `max_cnn_hidden_layers` | 6 | - | Maximum CNN layers |
| `min_channel_size` | 32 | - | Minimum CNN channels |
| `max_channel_size` | 256 | - | Maximum CNN channels |

Sources: [agilerl/wrappers/make_evolvable.py:827-1207]()

## Configuration Parameters

The `MakeEvolvable` constructor accepts extensive configuration options to control behavior and constraints.

### Core Parameters

```mermaid
graph TB
    subgraph "Required Parameters"
        NETWORK["network: nn.Module"]
        INPUT_TENSOR["input_tensor: torch.Tensor"]
    end
    
    subgraph "Optional Architecture Control"
        SECONDARY["secondary_input_tensor"]
        MIN_HIDDEN["min_hidden_layers: int = 1"]
        MAX_HIDDEN["max_hidden_layers: int = 3"]
        MIN_NODES["min_mlp_nodes: int = 64"]
        MAX_NODES["max_mlp_nodes: int = 1024"]
    end
    
    subgraph "CNN-Specific Parameters"
        MIN_CNN_LAYERS["min_cnn_hidden_layers: int = 1"]
        MAX_CNN_LAYERS["max_cnn_hidden_layers: int = 6"]
        MIN_CHANNELS["min_channel_size: int = 32"]
        MAX_CHANNELS["max_channel_size: int = 256"]
    end
    
    subgraph "Rainbow DQN Support"
        NUM_ATOMS["num_atoms: int = 51"]
        SUPPORT["support: torch.Tensor"]
        RAINBOW_FLAG["rainbow: bool = False"]
    end
    
    subgraph "Initialization Options"
        OUTPUT_VANISH["output_vanish: bool = False"]
        INIT_LAYERS["init_layers: bool = False"]
        DEVICE["device: str = 'cpu'"]
        ACCELERATOR["accelerator: Accelerator"]
    end
```

### Rainbow DQN Integration

The wrapper provides special support for Rainbow DQN distributional reinforcement learning:

- **Distributional outputs**: Creates separate value and advantage networks
- **Atom support**: Configurable number of atoms for value distribution
- **Noisy layers**: Uses `NoisyLinear` layers for exploration
- **Dueling architecture**: Implements dueling network structure

Sources: [agilerl/wrappers/make_evolvable.py:76-168]()

## Forward Pass and Network Execution

The `forward` method handles different network configurations and output types.

### Forward Pass Logic

```mermaid
graph TD
    FORWARD_START["forward(x, xc, q)"] --> INPUT_PROC["Process Input Tensor"]
    INPUT_PROC --> FEATURE_PASS["feature_net(x)"]
    
    FEATURE_PASS --> CNN_CHECK{"CNN Architecture?"}
    CNN_CHECK -->|Yes| RESHAPE["Reshape CNN Output"]
    CNN_CHECK -->|No| DIRECT_VALUE["Direct to Value Processing"]
    
    RESHAPE --> CONCAT_CHECK{"secondary input (xc)?"}
    CONCAT_CHECK -->|Yes| CONCAT["Concatenate xc"]
    CONCAT_CHECK -->|No| VALUE_NET_PASS["value_net(x)"]
    CONCAT --> VALUE_NET_PASS
    
    DIRECT_VALUE --> RAINBOW_CHECK{"Rainbow DQN?"}
    VALUE_NET_PASS --> RAINBOW_CHECK
    
    RAINBOW_CHECK -->|Yes| DUAL_NET["value_net + advantage_net"]
    RAINBOW_CHECK -->|No| STANDARD_OUTPUT["Standard Output"]
    
    DUAL_NET --> DUELING["Dueling Calculation"]
    DUELING --> SOFTMAX["Softmax Distribution"]
    SOFTMAX --> Q_CHECK{"Return Q-values?"}
    Q_CHECK -->|Yes| Q_VALUES["Sum with Support"]
    Q_CHECK -->|No| DISTRIBUTION["Return Distribution"]
    
    STANDARD_OUTPUT --> FINAL_OUTPUT["Final Output"]
    Q_VALUES --> FINAL_OUTPUT
    DISTRIBUTION --> FINAL_OUTPUT
```

Sources: [agilerl/wrappers/make_evolvable.py:220-281]()

## Network Reconstruction and Parameter Preservation

During mutations, networks are reconstructed while preserving learned parameters where possible.

### Reconstruction Process

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `build_networks()` | Create new network structure |
| 2 | `preserve_parameters()` | Transfer compatible weights |
| 3 | `shrink_preserve_parameters()` | Handle size reductions |
| 4 | Network replacement | Update instance networks |

The reconstruction system ensures evolutionary changes don't completely discard learned representations, maintaining training stability across generations.

Sources: [agilerl/wrappers/make_evolvable.py:1208-1238]()

## Custom Modules

AgileRL provides custom `EvolvableModule` implementations for specific use cases, such as the `DuelingDistributionalMLP`.

### `DuelingDistributionalMLP`

The `DuelingDistributionalMLP` [agilerl/networks/custom_modules.py:15-184]() is a multi-layer perceptron network designed for distributional reinforcement learning, specifically used in algorithms like Rainbow DQN. It combines dueling network architecture with distributional value estimation.

```mermaid
graph TD
    INPUT_X["Input (x)"] --> VALUE_NET["self.model (Value Network)"]
    INPUT_X --> ADVANTAGE_NET["self.advantage_net (Advantage Network)"]

    VALUE_NET --> VALUE_OUT["Value Output (V(s))"]
    ADVANTAGE_NET --> ADVANTAGE_OUT["Advantage Output (A(s,a))"]

    VALUE_OUT --> DUELING_AGGREGATION["Dueling Aggregation"]
    ADVANTAGE_OUT --> DUELING_AGGREGATION

    DUELING_AGGREGATION --> SOFTMAX["F.softmax"]
    SOFTMAX --> DISTRIBUTION_OUT["Distribution (P(s,a))"]

    DISTRIBUTION_OUT --> Q_VALUE_CALC{"if q:"}
    Q_VALUE_CALC -->|Yes| Q_VALUES["torch.sum(P(s,a) * support)"]
    Q_VALUE_CALC -->|No| DISTRIBUTION_OUT

    Q_VALUES --> FINAL_OUTPUT["Q-Values or Distribution"]
    DISTRIBUTION_OUT --> FINAL_OUTPUT
```

Key features:
- **Dueling Architecture**: Separates state-value (`self.model`) and advantage (`self.advantage_net`) streams. [agilerl/networks/custom_modules.py:147-148]()
- **Distributional Output**: Outputs a distribution of values (`num_atoms`) rather than a single Q-value. [agilerl/networks/custom_modules.py:151-152]()
- **Configurable**: Supports `noisy` layers, `layer_norm`, and various `activation` functions. [agilerl/networks/custom_modules.py:65-77]()
- **Evolvable**: Inherits from `EvolvableMLP`, allowing for architectural mutations. [agilerl/networks/custom_modules.py:15]()

Sources: [agilerl/networks/custom_modules.py:15-184]()

## Dummy and GPT Modules

AgileRL provides mechanisms to integrate arbitrary `nn.Module` objects into its evolutionary framework, even if they are not inherently evolvable.

### `DummyEvolvable`

The `DummyEvolvable` class [agilerl/modules/dummy.py:26-80]() acts as a wrapper to convert any PyTorch `nn.Module` into an `EvolvableModule`. This allows non-evolvable networks to be used within an `EvolvableAlgorithm` without requiring them to implement mutation methods.

```mermaid
graph TD
    NN_MODULE["nn.Module (e.g., GPT, custom network)"] --> DUMMY_EVOLVABLE["DummyEvolvable"]
    DUMMY_EVOLVABLE --> EVOLVABLE_ALGORITHM["EvolvableAlgorithm"]

    subgraph "DummyEvolvable Internals"
        DUMMY_EVOLVABLE -- "Proxies forward()" --> NN_MODULE
        DUMMY_EVOLVABLE -- "No-op change_activation()" --> NO_MUTATION["No Architectural Mutation"]
    end
```

- **Purpose**: Enables the use of pre-trained models or custom architectures that are not designed for evolution within AgileRL's framework. [agilerl/modules/dummy.py:30-34]()
- **`to_evolvable` function**: A convenience function to create a `DummyEvolvable` instance from a module function and its arguments. [agilerl/modules/dummy.py:14-23]()
- **No Architectural Mutation**: The `change_activation` method is a no-op, meaning the architecture of the wrapped module cannot be mutated. [agilerl/modules/dummy.py:70-71]()
- **Attribute Proxying**: It proxies arbitrary attributes and method calls to the wrapped `nn.Module`. [agilerl/modules/dummy.py:76-80]()

Sources: [agilerl/modules/dummy.py:14-80]()

## Agent Wrappers

AgileRL provides agent wrappers to add functionality to `EvolvableAlgorithm` instances without modifying the core algorithm logic.

### `AgentWrapper` Base Class

The `AgentWrapper` [agilerl/wrappers/agent.py:44-165]() is an abstract base class for all agent wrappers. It allows for extending the `get_action()` and `learn()` methods of an `EvolvableAlgorithm`.

```mermaid
graph TD
    AGENT_T["AgentT (SingleAgentAlgorithm | MultiAgentAlgorithm)"] --> AGENT_WRAPPER["AgentWrapper"]

    subgraph "AgentWrapper Functionality"
        AGENT_WRAPPER -- "Wraps get_action()" --> WRAPPED_GET_ACTION["self.wrapped_get_action"]
        AGENT_WRAPPER -- "Wraps learn()" --> WRAPPED_LEARN["self.wrapped_learn"]
        AGENT_WRAPPER -- "Proxies attributes" --> AGENT_T
        AGENT_WRAPPER -- "Clones wrapped agent" --> CLONE_METHOD["clone()"]
        AGENT_WRAPPER -- "Saves/Loads wrapped agent" --> CHECKPOINT_METHODS["save_checkpoint()/load_checkpoint()"]
    end
```

- **Method Wrapping**: It intercepts and wraps the `get_action` and `learn` methods of the underlying agent, allowing custom logic to be injected before or after the original method calls. [agilerl/wrappers/agent.py:63-67]()
- **Attribute Proxying**: It transparently proxies attribute access to the wrapped agent, making the wrapper behave like the agent itself. [agilerl/wrappers/agent.py:117-128]()
- **Cloning and Checkpointing**: Provides mechanisms to clone the wrapper and its underlying agent, and to save/load checkpoints. [agilerl/wrappers/agent.py:138-207]()

Sources: [agilerl/wrappers/agent.py:44-207]()

### `RSNorm` (Reward Scaling Normalization)

The `RSNorm` wrapper [agilerl/wrappers/agent.py:300-400]() applies reward scaling normalization to the rewards received by the agent. This is particularly useful in environments where reward magnitudes vary significantly or are unbounded.

```mermaid
graph TD
    AGENT_T_RS["AgentT"] --> RSNORM["RSNorm"]

    subgraph "RSNorm Internals"
        RSNORM -- "Intercepts learn() call" --> REWARD_INPUT["Raw Rewards"]
        REWARD_INPUT --> RUNNING_MEAN_STD["RunningMeanStd (reward_norm)"]
        RUNNING_MEAN_STD --> NORMALIZE_REWARDS["Normalize Rewards"]
        NORMALIZE_REWARDS --> WRAPPED_LEARN_CALL["self.wrapped_learn(normalized_rewards)"]
    end
```

- **Reward Normalization**: Uses a `RunningMeanStd` object to track the mean and standard deviation of rewards and normalizes them before passing to the agent's `learn` method. [agilerl/wrappers/agent.py:300-309]()
- **Observation Space Handling**: Can handle various observation space types (Box, Dict, Tuple) for single and multi-agent scenarios. [tests/test_wrappers/test_agent.py:149-206]()

Sources: [agilerl/wrappers/agent.py:300-400](), [tests/test_wrappers/test_agent.py:149-206]()

### `AsyncAgentsWrapper`

The `AsyncAgentsWrapper` [agilerl/wrappers/agent.py:403-986]() is designed for multi-agent environments where agents might not observe or act at every step, or where observations are grouped. It manages the asynchronous interaction between a multi-agent algorithm and the environment.

```mermaid
graph TD
    MULTI_AGENT_ALGO["MultiAgentAlgorithm"] --> ASYNC_WRAPPER["AsyncAgentsWrapper"]
    ENV_STEP["Environment Step (obs, rew, done, trunc, info)"] --> ASYNC_WRAPPER

    subgraph "AsyncAgentsWrapper Internals"
        ASYNC_WRAPPER -- "Processes grouped observations" --> GROUP_OBS["Grouped Observations"]
        GROUP_OBS --> AGENT_GET_ACTION["self.wrapped_get_action()"]
        AGENT_GET_ACTION --> GROUP_ACTIONS["Grouped Actions"]
        GROUP_ACTIONS --> ENV_ACTION["Actions for Environment"]

        ASYNC_WRAPPER -- "Manages experience collection" --> EXPERIENCE_BUFFER["Internal Experience Buffer"]
        EXPERIENCE_BUFFER -- "Passes to learn()" --> AGENT_LEARN["self.wrapped_learn()"]
    end
```

- **Asynchronous Observation Handling**: It can handle environments where agents observe at different frequencies or where observations are provided in groups. [agilerl/wrappers/agent.py:403-410](), [tests/test_wrappers/test_agent.py:39-48]()
- **Experience Buffering**: It buffers experiences for agents that don't observe at every step, ensuring that the `learn` method receives complete transitions. [agilerl/wrappers/agent.py:500-503]()
- **Action Grouping**: It groups actions from the multi-agent algorithm to be passed to the environment. [agilerl/wrappers/agent.py:510-513]()
- **Multi-Agent Compatibility**: Specifically designed for `MultiAgentAlgorithm` instances. [agilerl/wrappers/agent.py:403]()

Sources: [agilerl/wrappers/agent.py:403-986](), [tests/test_wrappers/test_agent.py:29-122]()

## Alternative Approaches and Migration

Given the deprecation warning for `MakeEvolvable`, users should consider migrating to direct `EvolvableModule` implementations:

### Recommended Migration Path

1.  **Analyze current architecture**: Use `MakeEvolvable` temporarily to understand structure.
2.  **Create custom `EvolvableModule`**: Implement network directly inheriting from `EvolvableModule`.
3.  **Define mutation methods**: Implement specific mutations for your architecture.
4.  **Test compatibility**: Ensure evolutionary operations work correctly.

This approach provides better control over the evolutionary process and eliminates the architecture detection overhead.

Sources: [agilerl/wrappers/make_evolvable.py:85-93]()

---

# Page: Data Components and Environments

# Data Components and Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl-arena/agilerl/arena/utils.py](agilerl-arena/agilerl/arena/utils.py)
- [agilerl-arena/tests/test_arena_utils.py](agilerl-arena/tests/test_arena_utils.py)
- [agilerl/components/replay_buffer.py](agilerl/components/replay_buffer.py)
- [agilerl/vector/dummy_vec_env.py](agilerl/vector/dummy_vec_env.py)
- [agilerl/vector/pz_async_vec_env.py](agilerl/vector/pz_async_vec_env.py)
- [agilerl/vector/pz_vec_env.py](agilerl/vector/pz_vec_env.py)
- [agilerl/wrappers/pettingzoo_wrappers.py](agilerl/wrappers/pettingzoo_wrappers.py)
- [tests/pz_vector_test_utils.py](tests/pz_vector_test_utils.py)

</details>



This page provides a high-level overview of AgileRL's data components, focusing on memory structures like replay and rollout buffers, and its environment integration, including vectorized environments and wrappers. These components are crucial for efficient data collection, storage, and interaction with diverse simulation environments, supporting both single-agent and multi-agent reinforcement learning paradigms.

## SCOPING: This page has child pages

This is a PARENT page. The following child pages exist and will cover their topics in detail:
- [Replay and Rollout Buffers](#7.1) — Standard/prioritized/multi-step and multi-agent replay buffers, samplers, rollout buffers and LLM rollout data
- [Environment Integration and Wrappers](#7.2) — Gymnasium/PettingZoo wrappers, async vectorized envs, learning wrappers
- [Probe Environments and Debugging](#7.3) — Single and multi-agent probe environments for debugging RL implementations

## Memory Components

Memory components in AgileRL provide experience storage and sampling systems that enable off-policy reinforcement learning algorithms to learn from past experiences. These components implement various replay buffer strategies including standard experience replay, prioritized experience replay, and n-step returns, along with unified sampling interfaces that support both standard and distributed training configurations.

For information about multi-agent specific replay buffers, see [Replay and Rollout Buffers](#7.1). For details on how these components integrate with training loops, see [Training Framework](#4).

### Architecture Overview

The memory system in AgileRL is built around a modular design that separates storage from sampling logic. The core components include replay buffer implementations that handle experience storage, and a unified sampler that provides consistent interfaces across different buffer types and training configurations.

#### Memory Component Class Hierarchy

```mermaid
classDiagram
    class ReplayBuffer {
        +max_size: int
        +device: torch.device
        +storage: TensorDict
        +add(data: TensorDict)
        +sample(batch_size: int) TensorDict
        +clear()
    }

    class MultiStepReplayBuffer {
        +n_step: int
        +gamma: float
        +n_step_buffer: Deque[TensorDict]
        +add(data: TensorDict) Optional[TensorDict]
        +sample_from_indices(idxs: torch.Tensor) TensorDict
        +_get_n_step_info() TensorDict
    }

    class PrioritizedReplayBuffer {
        +alpha: float
        +sum_tree: SumSegmentTree
        +min_tree: MinSegmentTree
        +sample(batch_size: int, beta: float) TensorDict
        +update_priorities(indices: torch.Tensor, priorities: torch.Tensor)
        +_sample_proportional(batch_size: int) torch.Tensor
    }

    class Sampler {
        +memory: BufferType
        +distributed: bool
        +per: bool
        +n_step: bool
        +sample_standard(batch_size: int) TensorDict
        +sample_per(batch_size: int, beta: float) TensorDict
        +sample_distributed(batch_size: int) TensorDict
    }

    ReplayBuffer <|-- MultiStepReplayBuffer
    ReplayBuffer <|-- PrioritizedReplayBuffer
    Sampler --> ReplayBuffer : uses
    Sampler --> MultiStepReplayBuffer : uses
    Sampler --> PrioritizedReplayBuffer : uses
```

Sources: [agilerl/components/replay_buffer.py:29-50]()

### Core Replay Buffer Implementations

#### Standard Replay Buffer

The `ReplayBuffer` class provides the foundational circular buffer implementation for experience replay. It uses `TensorDict` for efficient storage and supports dynamic initialization based on the first transition added. For details, see [Replay and Rollout Buffers](#7.1).

| Feature | Implementation |
|---------|----------------|
| Storage Backend | TensorDict with circular indexing |
| Capacity Management | Fixed maximum size with overwriting |
| Device Support | CPU and GPU storage |
| Batch Sampling | Random uniform sampling |

Key methods include:
- `add(data: TensorDict)` - Adds transitions with automatic shape handling [agilerl/components/replay_buffer.py:119-152]()
- `sample(batch_size: int)` - Returns randomly sampled batch [agilerl/components/replay_buffer.py:188-190]()
- `storage` property - Provides access to underlying TensorDict [agilerl/components/replay_buffer.py:58-60]()

Sources: [agilerl/components/replay_buffer.py:29-190]()

#### Multi-Step Replay Buffer

The `MultiStepReplayBuffer` extends the base replay buffer to compute n-step returns, which can improve learning efficiency by incorporating longer-term rewards. For details, see [Replay and Rollout Buffers](#7.1).

```mermaid
graph LR
    subgraph "N-Step Buffer Processing"
        A["New Transition"] --> B["n_step_buffer"]
        B --> C{"Buffer Full?"}
        C -->|No| D["Wait for More"]
        C -->|Yes| E["Calculate N-Step Return"]
        E --> F["Add to ReplayBuffer"]
        E --> G["Return First Transition"]
    end

    subgraph "N-Step Calculation"
        H["First Transition"] --> I["Accumulate Rewards"]
        I --> J["Apply Discount Factor"]
        J --> K["Update Next State"]
        K --> L["Handle Episode Termination"]
    end

    E --> H
```

The n-step return calculation follows the formula: `R_t = r_t + γ*r_{t+1} + γ²*r_{t+2} + ... + γ^{n-1}*r_{t+n-1}`.

Sources: [agilerl/components/replay_buffer.py:143-258]()

#### Prioritized Replay Buffer

The `PrioritizedReplayBuffer` implements the prioritized experience replay algorithm, which samples transitions based on their temporal difference (TD) error magnitude, allowing the agent to learn more efficiently from important experiences. For details, see [Replay and Rollout Buffers](#7.1).

| Component | Purpose |
|-----------|---------|
| `SumSegmentTree` | Efficient priority-based sampling |
| `MinSegmentTree` | Importance sampling weight calculation |
| `alpha` parameter | Controls prioritization strength (0=uniform, 1=full prioritization) |
| `beta` parameter | Controls importance sampling correction |

The sampling process involves:
1. Proportional sampling based on priorities stored in segment trees
2. Importance sampling weight calculation to correct for sampling bias
3. Priority updates based on TD errors from learning

Sources: [agilerl/components/replay_buffer.py:260-426]()

### Unified Sampling Interface

The `Sampler` class provides a unified interface for sampling from different replay buffer types and supports both standard and distributed training configurations. For details, see [Replay and Rollout Buffers](#7.1).

#### Sampler Architecture and Data Flow

```mermaid
graph TD
    subgraph "Sampler Initialization"
        A["Sampler.__init__"] --> B{"Buffer Type?"}
        B --> C["PrioritizedReplayBuffer"]
        B --> D["MultiStepReplayBuffer"]
        B --> E["Standard ReplayBuffer"]
        B --> F["Distributed Dataset"]
    end

    subgraph "Sampling Methods"
        C --> G["sample_per(batch_size, beta)"]
        D --> H["sample_n_step(idxs)"]
        E --> I["sample_standard(batch_size)"]
        F --> J["sample_distributed(batch_size)"]
    end

    subgraph "Output Processing"
        G --> K["TensorDict + weights + indices"]
        H --> L["TensorDict from indices"]
        I --> M["TensorDict (uniform random)"]
        J --> N["TensorDict (distributed)"]
    end

    K --> O["Training Algorithm"]
    L --> O
    M --> O
    N --> O
```

#### Sampling Method Selection

The sampler automatically selects the appropriate sampling method based on the buffer type:

```python
# Method assignment during initialization
if self.distributed:
    self.sample = self.sample_distributed
elif self.per:
    self.sample = self.sample_per
elif self.n_step:
    self.sample = self.sample_n_step
else:
    self.sample = self.sample_standard
```

Sources: [agilerl/components/sampler.py:84-102]()

### Integration with Training Systems

Memory components integrate with AgileRL's training framework through standardized interfaces. The key integration points include:

#### TensorDict Integration

All replay buffers use `TensorDict` as the standard data format, providing:
- Efficient batched operations
- Device-agnostic storage
- Automatic shape handling for scalar observations [agilerl/components/replay_buffer.py:78-100]()
- Seamless integration with PyTorch training loops

#### Distributed Training Support

The sampler supports distributed training through:
- `ReplayDataset` integration for data sharding
- Custom `tensordict_collate_fn` for proper `TensorDict` batching
- DataLoader compatibility with distributed samplers

#### Memory Buffer Selection Pattern

```mermaid
graph LR
    subgraph "Algorithm Requirements"
        A["Off-Policy Algorithm"] --> B{"Priority Sampling?"}
        B -->|Yes| C["PrioritizedReplayBuffer"]
        B -->|No| D{"N-Step Returns?"}
        D -->|Yes| E["MultiStepReplayBuffer"]
        D -->|No| F["ReplayBuffer"]
    end

    subgraph "Training Configuration"
        G["Distributed Training?"] --> H["Sampler + Dataset"]
        I["Standard Training"] --> J["Sampler + Buffer"]
    end

    C --> K["Algorithm Training Loop"]
    E --> K
    F --> K
    H --> K
    J --> K
```

The memory components are designed to be transparent to the training algorithms, with the sampler handling the complexity of different buffer types and training configurations.

Sources: [agilerl/components/replay_buffer.py:78-100]()

## Environment Integration and Wrappers

AgileRL provides robust environment integration, supporting both single-agent (Gymnasium) and multi-agent (PettingZoo) environments. This includes various wrappers for preprocessing observations, actions, and rewards, as well as vectorized environments for parallel simulation. For details, see [Environment Integration and Wrappers](#7.2).

### Vectorized Environments

AgileRL leverages vectorized environments to run multiple instances of an environment in parallel, significantly speeding up data collection. The `AsyncPettingZooVecEnv` is a key component for multi-agent vectorized environments.

#### `AsyncPettingZooVecEnv` Architecture

```mermaid
graph TD
    A["AsyncPettingZooVecEnv (Main Process)"] --> B["_async_worker (Subprocess 1)"]
    A --> C["_async_worker (Subprocess 2)"]
    A --> D["..."]
    A --> E["_async_worker (Subprocess N)"]

    subgraph "Main Process"
        A -- "Manages" --> F["parent_pipes (List[Connection])"]
        A -- "Manages" --> G["processes (List[mp.Process])"]
        A -- "Manages" --> H["error_queue (mp.Queue)"]
        A -- "Reads from" --> I["_obs_buffer (SharedMemory)"]
        A -- "Calls" --> J["step_async(actions)"]
        A -- "Calls" --> K["step_wait()"]
    end

    subgraph "Subprocess (e.g., _async_worker)"
        B -- "Receives commands from" --> F
        B -- "Sends results to" --> F
        B -- "Writes observations to" --> I
        B -- "Wraps" --> L["PzSubEnvType (e.g., PettingZoo ParallelEnv)"]
        L -- "Performs" --> M["env.reset()"]
        L -- "Performs" --> N["env.step(actions)"]
    end

    J -- "Sends actions" --> F
    F -- "Sends actions to" --> B
    B -- "Sends results to" --> F
    K -- "Receives results from" --> F
```

The `AsyncPettingZooVecEnv` [agilerl/vector/pz_async_vec_env.py:101-110]() runs multiple PettingZoo environments in parallel using multiprocessing. It uses shared memory (`_obs_buffer`) [agilerl/vector/pz_async_vec_env.py:160-164]() to efficiently transfer observations between worker processes and the main process.

Key features:
- **Parallel Execution**: Each environment runs in a separate process, preventing GIL limitations.
- **Shared Memory**: Observations are stored in shared memory, reducing communication overhead.
- **Asynchronous Operations**: `step_async` [agilerl/vector/pz_vec_env.py:104-116]() and `step_wait` [agilerl/vector/pz_vec_env.py:118-123]() methods allow for asynchronous interaction, enabling the main process to perform other tasks while environments are stepping.
- **Observation Reshaping**: The `reshape_observation` function [agilerl/vector/pz_async_vec_env.py:51-89]() handles reshaping raw observation data from shared memory into the correct format for various observation spaces.

Sources: [agilerl/vector/pz_async_vec_env.py:101-191](), [agilerl/vector/pz_vec_env.py:20-167]()

### Environment Wrappers

AgileRL provides several wrappers to modify environment behavior or observation/action spaces. For details, see [Environment Integration and Wrappers](#7.2).

#### `PettingZooAutoResetParallelWrapper`

This wrapper [agilerl/wrappers/pettingzoo_wrappers.py:25-26]() automatically resets a PettingZoo `ParallelEnv` when all agents terminate or truncate. This simplifies the training loop by ensuring a continuous stream of episodes.

```mermaid
graph TD
    A["Original PettingZoo ParallelEnv"] --> B["PettingZooAutoResetParallelWrapper"]
    B -- "step(actions)" --> C{"All agents terminated or truncated?"}
    C -- "Yes" --> D["env.reset()"]
    C -- "No" --> E["env.step(actions)"]
    D --> F["Return new observations, info"]
    E --> F
```

Sources: [agilerl/wrappers/pettingzoo_wrappers.py:25-82]()

#### `DummyVecEnv` and `PzDummyVecEnv`

These "dummy" vectorized environments [agilerl/vector/dummy_vec_env.py:31-32]() wrap a single Gymnasium `Env` or PettingZoo `ParallelEnv` respectively, exposing a vectorized API. They are useful for testing and for algorithms that expect a vectorized input even when only a single environment is used.

- `DummyVecEnv` [agilerl/vector/dummy_vec_env.py:47-57]() for Gymnasium environments.
- `PzDummyVecEnv` [agilerl/vector/dummy_vec_env.py:171-185]() for PettingZoo environments, handling inactive agents with NaN placeholders [agilerl/vector/dummy_vec_env.py:161-168]().

Sources: [agilerl/vector/dummy_vec_env.py:31-116](), [agilerl/vector/dummy_vec_env.py:171-190]()

## Probe Environments and Debugging

AgileRL includes specialized probe environments designed for debugging and testing RL implementations. These environments are simple, controllable, and allow developers to quickly verify the correctness of algorithms and components. For details, see [Probe Environments and Debugging](#7.3).

### `SpeakerListenerLikeEnv`

The `SpeakerListenerLikeEnv` [tests/pz_vector_test_utils.py:24-35]() is a lightweight stand-in for more complex PettingZoo environments like `simple_speaker_listener_v4`. It mimics the agent names and observation/action shapes without heavy dependencies, making it ideal for fast testing of multi-agent vectorized environments.

Sources: [tests/pz_vector_test_utils.py:24-75]()

---

# Page: Replay and Rollout Buffers

# Replay and Rollout Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/components/replay_buffer.py](agilerl/components/replay_buffer.py)
- [agilerl/components/sampler.py](agilerl/components/sampler.py)
- [docs/api/components/replay_buffer.rst](docs/api/components/replay_buffer.rst)
- [docs/api/hpo/mutation.rst](docs/api/hpo/mutation.rst)
- [docs/api/hpo/tournament.rst](docs/api/hpo/tournament.rst)
- [tests/test_algorithms/test_bc_lm.py](tests/test_algorithms/test_bc_lm.py)
- [tests/test_components/test_rollout_buffer.py](tests/test_components/test_rollout_buffer.py)

</details>



## Purpose and Scope

Replay buffers are core memory components in AgileRL that store and sample experiences for off-policy reinforcement learning algorithms. This document covers the standard, multi-step, and prioritized replay buffer implementations, along with their sampling mechanisms. It also details the `RolloutBuffer` used in on-policy algorithms and the data structures for LLM rollout data. For multi-agent replay buffers, see [Q-Networks, Value Functions and Actors](#6.2). For information about how replay buffers integrate with training loops, see [LLM Algorithms (GRPO, GSPO, CISPO, PPO, REINFORCE, DPO, SFT)](#3.1) and [LLM Kernels, LoRA and Quantization](#3.3).

## System Overview

AgileRL provides three main replay buffer implementations that handle experience storage and sampling for different off-policy learning scenarios. All replay buffers use TensorDict as the underlying storage format and support circular buffering for memory efficiency. Additionally, a `RolloutBuffer` is provided for on-policy algorithms.

### Replay and Rollout Buffer Architecture

```mermaid
graph TB
    subgraph "Storage System"
        TensorDict_Storage["TensorDict Storage"]
        CircularBuffer_Logic["Circular Buffer Logic"]
        DeviceManagement["Device Management"]
    end

    subgraph "Core Buffer Types"
        ReplayBuffer_Class["ReplayBuffer"]
        MultiStepReplayBuffer_Class["MultiStepReplayBuffer"]
        PrioritizedReplayBuffer_Class["PrioritizedReplayBuffer"]
        RolloutBuffer_Class["RolloutBuffer"]
    end

    subgraph "Sampling Components"
        Sampler_Class["Sampler"]
        StandardSampling["sample_standard()"]
        PERSampling["sample_per()"]
        NStepSampling["sample_n_step()"]
DistributedSampling["sample_distributed()"]
    end

    subgraph "Supporting Structures"
        SegmentTrees["SumSegmentTree, MinSegmentTree"]
        NStepBuffer["n_step_buffer (deque)"]
        ReplayDataset_Class["ReplayDataset"]
    end

    ReplayBuffer_Class --> TensorDict_Storage
    ReplayBuffer_Class --> CircularBuffer_Logic

    MultiStepReplayBuffer_Class --> ReplayBuffer_Class
    MultiStepReplayBuffer_Class --> NStepBuffer

    PrioritizedReplayBuffer_Class --> ReplayBuffer_Class
    PrioritizedReplayBuffer_Class --> SegmentTrees

    RolloutBuffer_Class --> TensorDict_Storage
    RolloutBuffer_Class --> CircularBuffer_Logic

    Sampler_Class --> ReplayBuffer_Class
    Sampler_Class --> MultiStepReplayBuffer_Class
    Sampler_Class --> PrioritizedReplayBuffer_Class
    Sampler_Class --> ReplayDataset_Class

    Sampler_Class --> StandardSampling
    Sampler_Class --> PERSampling
    Sampler_Class --> NStepSampling
    Sampler_Class --> DistributedSampling
```

Sources: [agilerl/components/replay_buffer.py:1-527](), [agilerl/components/sampler.py:1-232](), [agilerl/components/rollout_buffer.py:1-1063]()

## Standard ReplayBuffer

The `ReplayBuffer` class provides the foundation for experience storage in off-policy learning. It implements a circular buffer that automatically overwrites old experiences when the buffer reaches capacity.

### Core Features

| Feature | Implementation |
|---------|----------------|
| Storage | TensorDict-based circular buffer |
| Initialization | Lazy initialization on first `add()` |
| Device Support | Automatic device placement |
| Sampling | Uniform random sampling |
| Data Types | Support for scalar and multi-dimensional observations |

### Key Methods and Properties

```mermaid
graph LR
    subgraph "ReplayBuffer Methods"
        add["add(data: TensorDict)"]
        sample["sample(batch_size: int)"]
        clear["clear()"]
        _init["_init(data: TensorDict)"]
        _normalize_dims["_normalize_dims(data: TensorDict, n: int)"]
    end

    subgraph "Properties"
        storage["storage: TensorDict"]
        size["size: int"]
        is_full["is_full: bool"]
        max_size["max_size: int"]
        counter["counter: int"]
    end

    subgraph "Internal State"
        _cursor["_cursor: int"]
        _size["_size: int"]
        _storage["_storage: TensorDict"]
        initialized["initialized: bool"]
    end

    add --> _init
    add --> _normalize_dims
    add --> _cursor
    add --> _size
    sample --> storage
    sample --> size
```

The buffer handles automatic reshaping of scalar observations to ensure proper tensor dimensions [agilerl/components/replay_buffer.py:78-100]() and supports circular storage with wraparound logic [agilerl/components/replay_buffer.py:138-147]().

Sources: [agilerl/components/replay_buffer.py:13-190]()

## MultiStepReplayBuffer

The `MultiStepReplayBuffer` extends the base replay buffer to compute n-step returns, which can improve learning efficiency by providing longer-horizon reward signals.

### N-Step Return Computation

```mermaid
graph TD
    subgraph "N-Step Buffer Management"
        transition1["Transition t"]
        transition2["Transition t+1"]
        transition3["Transition t+2"]
        nstep_buffer["n_step_buffer (deque)"]
    end

    subgraph "N-Step Calculation"
        first_transition["First Transition Copy"]
        reward_accumulation["Reward Accumulation"]
        gamma_discount["γ^i Discounting"]
        done_check["Episode Termination Check"]
    end

    subgraph "Output"
        nstep_return["N-Step Return"]
        final_next_state["Final Next State"]
        combined_done["Combined Done Flag"]
    end

    transition1 --> nstep_buffer
    transition2 --> nstep_buffer
    transition3 --> nstep_buffer

    nstep_buffer --> first_transition
    nstep_buffer --> reward_accumulation
    reward_accumulation --> gamma_discount
    gamma_discount --> done_check

    first_transition --> nstep_return
    done_check --> final_next_state
    done_check --> combined_done
```

The n-step return calculation follows the formula: `R_t^(n) = Σ(i=0 to n-1) γ^i * R_(t+i)` where computation stops early if a terminal state is encountered [agilerl/components/replay_buffer.py:235-256]().

### Key Parameters

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `n_step` | Number of steps to accumulate | 3 |
| `gamma` | Discount factor | 0.99 |
| `n_step_buffer` | Temporary storage for transitions | deque(maxlen=n_step) |

Sources: [agilerl/components/replay_buffer.py:143-258]()

## PrioritizedReplayBuffer

The `PrioritizedReplayBuffer` implements prioritized experience replay, which samples transitions based on their temporal difference (TD) errors rather than uniformly. This allows the agent to learn more efficiently from surprising or important experiences.

### Priority Management System

```mermaid
graph TB
    subgraph "Segment Tree Structure"
        SumTree["SumSegmentTree"]
        MinTree["MinSegmentTree"]
        TreeCapacity["tree_capacity (power of 2)"]
    end

    subgraph "Priority Calculation"
        TDError["TD Error"]
        AlphaExponent["priority^α"]
        MaxPriority["max_priority"]
        TreePtr["tree_ptr (circular index)"]
    end

    subgraph "Sampling Process"
        ProportionalSampling["_sample_proportional()"]
        WeightCalculation["_calculate_weights()"]
        ImportanceSampling["Importance Sampling Weights"]
        BetaCorrection["β correction"]
    end

    TDError --> AlphaExponent
    AlphaExponent --> SumTree
    AlphaExponent --> MinTree
    MaxPriority --> TreePtr

    SumTree --> ProportionalSampling
    MinTree --> WeightCalculation
    ProportionalSampling --> ImportanceSampling
    WeightCalculation --> BetaCorrection
```

### Priority Update Process

The prioritized replay buffer maintains two segment trees for efficient priority-based sampling:

1.  **Sum Tree**: Stores priority^α values for efficient proportional sampling [agilerl/components/replay_buffer.py:367-380]()
2.  **Min Tree**: Tracks minimum priorities for importance sampling weight calculation [agilerl/components/replay_buffer.py:397-408]()

### Key Methods

| Method | Purpose |
|--------|---------|
| `_update_priority(idx, priority)` | Updates priority in both segment trees |
| `_sample_proportional(batch_size)` | Samples indices based on priority distribution |
| `_calculate_weights(indices, beta)` | Computes importance sampling weights |
| `update_priorities(indices, priorities)` | Updates priorities after learning |

Sources: [agilerl/components/replay_buffer.py:260-426]()

## RolloutBuffer

The `RolloutBuffer` is designed for on-policy algorithms like PPO, which collect a batch of experiences and then use them for a few learning updates before discarding them. It supports Generalized Advantage Estimation (GAE) and can handle recurrent policies.

### RolloutBuffer Architecture

```mermaid
graph TD
    subgraph "RolloutBuffer"
        Capacity["capacity: int"]
        NumEnvs["num_envs: int"]
        ObservationSpace["observation_space"]
        ActionSpace["action_space"]
        Device["device: str"]
        Gamma["gamma: float"]
        GAELambda["gae_lambda: float"]
        Recurrent["recurrent: bool"]
        HiddenStateArchitecture["hidden_state_architecture: dict"]
        BufferStorage["buffer: TensorDict"]
        Pos["pos: int"]
        Full["full: bool"]
    end

    subgraph "Key Operations"
        Add["add(obs, action, reward, done, value, log_prob, next_obs, hidden_states)"]
        ComputeGAE["compute_returns_and_advantages(last_value, dones)"]
        Get["get(batch_size, sequence_length)"]
        Clear["clear()"]
        _init_buffer["_init_buffer()"]
        _process_observation_space["_process_observation_space()"]
        _process_action_space["_process_action_space()"]
    end

    Add --> BufferStorage
    Add --> Pos
    Add --> Full
    ComputeGAE --> BufferStorage
    Get --> BufferStorage
    _init_buffer --> BufferStorage
    _process_observation_space --> _init_buffer
    _process_action_space --> _init_buffer
```

The `RolloutBuffer` initializes its internal `TensorDict` storage based on the provided observation and action spaces, supporting `Box`, `Discrete`, and `Dict` spaces [tests/test_components/test_rollout_buffer.py:19-79](). It also handles the allocation for hidden states if `recurrent` is set to `True` [tests/test_components/test_rollout_buffer.py:105-125]().

### Key Methods

| Method | Purpose |
|--------|---------|
| `add` | Adds a single step of experience (observation, action, reward, etc.) to the buffer [tests/test_components/test_rollout_buffer.py:173-174]() |
| `compute_returns_and_advantages` | Calculates Generalized Advantage Estimation (GAE) and returns for the collected experiences [agilerl/components/rollout_buffer.py:300-301]() |
| `get` | Samples a batch of experiences from the buffer, optionally supporting sequences for recurrent policies [agilerl/components/rollout_buffer.py:360-361]() |
| `clear` | Resets the buffer, typically after a learning update [agilerl/components/rollout_buffer.py:420-421]() |

Sources: [agilerl/components/rollout_buffer.py:1-1063](), [tests/test_components/test_rollout_buffer.py:1-190]()

## Sampling System

The `Sampler` class provides a unified interface for sampling from different replay buffer types, supporting both standard and distributed training scenarios.

### Sampler Architecture

```mermaid
graph TB
    subgraph "Sampler Initialization"
        BufferType["BufferType Detection"]
        DistributedCheck["Distributed Training Check"]
        MethodAssignment["Sample Method Assignment"]
    end

    subgraph "Sampling Methods"
        sample_standard["sample_standard()"]
        sample_per["sample_per(beta)"]
        sample_n_step["sample_n_step(idxs)"]
        sample_distributed["sample_distributed()"]
    end

    subgraph "Buffer Integration"
        ReplayBuffer_ref["ReplayBuffer"]
        PrioritizedReplayBuffer_ref["PrioritizedReplayBuffer"]
        MultiStepReplayBuffer_ref["MultiStepReplayBuffer"]
        MultiAgentReplayBuffer_ref["MultiAgentReplayBuffer"]
    end

    subgraph "Distributed Components"
        ReplayDataset_ref["ReplayDataset"]
        DataLoader_ref["DataLoader"]
        tensordict_collate_fn["tensordict_collate_fn"]
    end

    BufferType --> MethodAssignment
    DistributedCheck --> MethodAssignment

    MethodAssignment --> sample_standard
    MethodAssignment --> sample_per
    MethodAssignment --> sample_n_step
    MethodAssignment --> sample_distributed

    sample_standard --> ReplayBuffer_ref
    sample_per --> PrioritizedReplayBuffer_ref
    sample_n_step --> MultiStepReplayBuffer_ref
    sample_distributed --> DataLoader_ref

    DataLoader_ref --> tensordict_collate_fn
    ReplayDataset_ref --> DataLoader_ref
```

### Sampling Method Selection

The sampler automatically selects the appropriate sampling method during initialization based on buffer type detection [agilerl/components/sampler.py:66-102]():

| Buffer Type | Detected Method | Key Features |
|-------------|----------------|--------------|
| `PrioritizedReplayBuffer` | `sample_per` | Requires β parameter for importance sampling |
| `MultiStepReplayBuffer` | `sample_n_step` | Samples from specific indices |
| Standard buffers | `sample_standard` | Uniform random sampling |
| Distributed setup | `sample_distributed` | Uses DataLoader with custom collate function |

### TensorDict Collate Function

For distributed training, the sampler provides a custom collate function that properly handles TensorDict objects [agilerl/components/sampler.py:35-48]():

```python
# Custom collate function implementation
def tensordict_collate_fn(batch: list[TensorDict],) -> TensorDict | list[TensorDict]:
    # The buffer yields plain TensorDicts; algorithms apply the typed
    # TensorClass schema downstream in learn() via from_tensordict.
    collated: TensorDict = TensorDict.stack(batch)
    return collated
```

Sources: [agilerl/components/sampler.py:22-208]()

## LLM Rollout Data

For LLM post-training, the `BC_LM` algorithm, for example, utilizes `RL_Dataset` to manage rollout data. This dataset handles tokenized sequences, attention masks, and action indices, which are crucial for language model training.

### LLM Rollout Data Flow

```mermaid
graph TD
    subgraph "LLM Environment Interaction"
        LanguageEnvironment["MockLanguageEnvironment"]
        LanguageObservation["MockLanguageObservation"]
    end

    subgraph "Data Collection and Processing"
        DataPoint_Class["DataPoint"]
        RL_Dataset_Class["RL_Dataset"]
        MockTokenizer_Class["MockTokenizer"]
        MockTokenReward_Class["MockTokenReward"]
    end

    subgraph "Training Input"
        Tokens["tokens: torch.Tensor"]
        AttentionMask["attn_mask: torch.Tensor"]
        ActionIndices["action_idxs: torch.Tensor"]
    end

    LanguageEnvironment -- "step()" --> LanguageObservation
    LanguageObservation -- "to_sequence()" --> DataPoint_Class
    DataPoint_Class -- "add to" --> RL_Dataset_Class
    MockTokenizer_Class -- "used by" --> RL_Dataset_Class
    MockTokenReward_Class -- "used by" --> RL_Dataset_Class
    RL_Dataset_Class -- "collate()" --> Tokens
    RL_Dataset_Class -- "collate()" --> AttentionMask
    RL_Dataset_Class -- "collate()" --> ActionIndices
    Tokens & AttentionMask & ActionIndices -- "input to" --> BC_LM_Model["BC_LM Model"]
```

The `RL_Dataset` class, as demonstrated by `MockDataset`, stores `DataPoint` objects which encapsulate raw strings, tokenized sequences, state/action indices, rewards, and terminal flags [tests/test_algorithms/test_bc_lm.py:54-66](). The `collate` method of `RL_Dataset` is responsible for converting a batch of `DataPoint` objects into `torch.Tensor`s suitable for model input, including `tokens`, `attn_mask`, and `action_idxs` [tests/test_algorithms/test_bc_lm.py:68-80]().

Sources: [tests/test_algorithms/test_bc_lm.py:1-117]()

## Integration with Training Systems

Replay and rollout buffers integrate seamlessly with AgileRL's training framework through the sampler interface. The training loops handle buffer filling and sampling coordination:

### Buffer Usage Pattern

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Agent as "RL Agent"
    participant Buffer as "Replay/Rollout Buffer"
    participant Sampler as "Sampler"
    participant Trainer as "Training Loop"

    Trainer->>Env: step()
    Env->>Agent: observation
    Agent->>Env: action
    Env->>Agent: reward, next_obs, done
    Agent->>Buffer: add(transition)

    Trainer->>Sampler: sample(batch_size)
    Sampler->>Buffer: sample()
    Buffer->>Sampler: batch
    Sampler->>Trainer: experiences
    Trainer->>Agent: learn(experiences)

    Note over Agent,Buffer: For PER: Agent returns TD errors
    Agent->>Buffer: update_priorities(indices, priorities)
```

The replay buffers support different data collection and sampling patterns required by various RL algorithms, from simple uniform sampling in DQN to sophisticated priority-based sampling in Rainbow DQN implementations. Rollout buffers are specifically designed for on-policy methods, where data is collected for a fixed number of steps, used for updates, and then cleared.

Sources: [agilerl/components/replay_buffer.py:1-527](), [agilerl/components/sampler.py:1-232](), [agilerl/components/rollout_buffer.py:1-1063]()

---

# Page: Environment Integration and Wrappers

# Environment Integration and Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl-arena/agilerl/arena/utils.py](agilerl-arena/agilerl/arena/utils.py)
- [agilerl-arena/tests/test_arena_utils.py](agilerl-arena/tests/test_arena_utils.py)
- [agilerl/vector/dummy_vec_env.py](agilerl/vector/dummy_vec_env.py)
- [agilerl/vector/pz_async_vec_env.py](agilerl/vector/pz_async_vec_env.py)
- [agilerl/vector/pz_vec_env.py](agilerl/vector/pz_vec_env.py)
- [agilerl/wrappers/learning.py](agilerl/wrappers/learning.py)
- [agilerl/wrappers/pettingzoo_wrappers.py](agilerl/wrappers/pettingzoo_wrappers.py)
- [docs/api/utils/index.rst](docs/api/utils/index.rst)
- [docs/api/utils/llm_utils.rst](docs/api/utils/llm_utils.rst)
- [docs/api/utils/probe_envs.rst](docs/api/utils/probe_envs.rst)
- [docs/api/utils/utils.rst](docs/api/utils/utils.rst)
- [docs/api/wrappers/index.rst](docs/api/wrappers/index.rst)
- [docs/api/wrappers/learning.rst](docs/api/wrappers/learning.rst)
- [tests/pz_vector_test_utils.py](tests/pz_vector_test_utils.py)

</details>



This page provides an in-depth technical overview of environment integration and wrappers in AgileRL. It covers the key implementations and data flows enabling interoperability with Gymnasium (formerly OpenAI Gym), PettingZoo multi-agent environments, asynchronous vectorized environment execution, and wrappers designed for curriculum learning and bandit-style tasks.

## Purpose and Scope

AgileRL supports a wide range of reinforcement learning environments including:

- **Single-agent environments** via the Gymnasium standard API
- **Multi-agent environments** via PettingZoo Parallel API
- **Vectorized execution** of multiple environment instances asynchronously for efficient batch training
- **Learning wrappers** that modify or extend environment behavior during training, such as skill wrappers and bandit environments

This page details the core classes, key functions, and dataflow patterns for these components, aiming to facilitate custom environment integration and efficient large-scale multi-agent training.

---

## 1. PettingZoo Environment Integration and Wrappers

### 1.1 PettingZooAutoResetParallelWrapper

AgileRL includes a wrapper class `PettingZooAutoResetParallelWrapper` that extends PettingZoo Parallel environments with automatic environment reset functionality once all agents have terminated or truncated.

**Key Characteristics:**

- Wraps any `PettingZoo.utils.env.ParallelEnv` instance transparently.
- Automatically triggers an environment `reset()` call in `step()` when *all* agents are done (either terminated or truncated).
- Forwards all standard methods and properties (`render()`, `close()`, `state`, `action_space()`, `observation_space()`) to the original environment.

**Class Essentials (from `agilerl/wrappers/pettingzoo_wrappers.py` [18:133])**:

```python
class PettingZooAutoResetParallelWrapper(ParallelEnv):
    def __init__(self, env: ParallelEnv):
        self.env = env
        self.metadata = env.metadata
        self.possible_agents = env.possible_agents
        # optional state_space attribute if exists
        ...

    def reset(self, seed=None, options=None):
        self.np_random, _ = seeding.np_random(seed)
        obs, info = self.env.reset(seed=seed, options=options)
        self.agents = self.env.agents
        return obs, info

    def step(self, actions):
        obs, rewards, terminations, truncations, infos = self.env.step(actions)
        # If all agents terminated or truncated, reset the environment automatically
        if np.all(list(terminations.values()) or list(truncations.values())):
            obs, infos = self.env.reset()
        return obs, rewards, terminations, truncations, infos

    # Pass-through methods: render, close, unwrapped, action_space, observation_space, etc.
```

This wrapper enforces a cleaner reset semantics for multi-agent training loops by abstracting manual reset logic after episode terminations.

---

### 1.2 Data Flow Overview for PettingZoo Environment Wrapping

```mermaid
flowchart TD
    PZEnv[PettingZoo ParallelEnv]
    AutoResetWrapper[PettingZooAutoResetParallelWrapper]
    Trainer[Training Loop]

    Trainer -->|Calls reset()| AutoResetWrapper
    Trainer -->|Calls step(actions)| AutoResetWrapper

    AutoResetWrapper -->|Calls reset()| PZEnv
    AutoResetWrapper -->|Calls step(actions)| PZEnv

    PZEnv -->|Returns (obs, rewards, terminations, truncations, infos)| AutoResetWrapper
    AutoResetWrapper -->|Returns same data, with auto-reset behavior| Trainer
```

---

### 1.3 Supplementary Properties and Methods

- `state`: Access the environment's internal state either as a method or attribute
- `possible_agents`: List of all agents the environment may use
- `agents`: Current active agents (updated on reset/step)
- `action_space(agent)`, `observation_space(agent)`: Query spaces for each agent

---

**Sources:**  
[agilerl/wrappers/pettingzoo_wrappers.py:18-132]()

---

## 2. Asynchronous Vectorized PettingZoo Environments

### 2.1 Motivation

For high-throughput training in multi-agent settings, executing multiple PettingZoo environments in parallel (vectorized) is crucial. Asynchronous execution reduces wall-clock time by interleaving environment steps and leveraging multiprocessing.

### 2.2 `AsyncPettingZooVecEnv` Class

- Inherits from `PettingZooVecEnv` (abstract vectorized env base class).
- Spawns multiple subprocesses, each running an independent environment instance.
- Uses multiprocessing pipes for remote procedure calls and shared memory for observations.
- Supports environment reset and step calls asynchronously, collecting and batching results.

Key features include:

- Creating shared memory buffers for batched observations (`_obs_buffer`).
- Managing subprocesses and communication pipes (`parent_pipes`, `processes`).
- Maintaining the vectorized view of agents and observations.
- Allowing `reset`, `step_async`, `step_wait`, and `step` API calls consistent with Gymnasium vector environments.

Due to length constraints, only the initialization and main multiprocessing setup are shown here (from `agilerl/vector/pz_async_vec_env.py` [100:191]):

```python
class AsyncPettingZooVecEnv(PettingZooVecEnv):
    def __init__(self, env_fns, copy=True, context=None):
        ctx = mp.get_context(context)
        self.env_fns = env_fns
        dummy_env = env_fns[0]()
        # Extract metadata and spaces from dummy environment
        ...
        super().__init__(...)
        # Create shared observation buffer
        self._obs_buffer = create_shared_memory(...)
        self.observations = Observations(shared_memory=..., ...)
        # Setup multiprocessing pipes and worker processes
        self.parent_pipes, self.processes = [], []
        self.error_queue = ctx.Queue()
        for idx, env_fn in enumerate(self.env_fns):
            parent_pipe, child_pipe = ctx.Pipe()
            process = ctx.Process(target=_async_worker, args=(idx, CloudpickleWrapper(env_fn), child_pipe, parent_pipe, ...))
            self.parent_pipes.append(parent_pipe)
            self.processes.append(process)
            ...
```

The workers execute environment logic and communicate results back for batching and synchronization.

---

### 2.3 Reshaping Observations

PettingZoo environments may use complex nested observation spaces (`Dict`, `Tuple`). `reshape_observation` recursively matches raw observations returned by subprocesses to the specified batched shape (`num_envs` + space.shape).

---

### 2.4 State Diagram of Async PettingZoo Vectorized Environment

```mermaid
stateDiagram-v2
    [*] --> INIT
    INIT --> RUNNING : Spawn subprocesses
    RUNNING --> STEP_CALLED : step_async(actions)
    STEP_CALLED --> WAITING_STEP : wait for worker responses
    WAITING_STEP --> STEP_FINISHED : step results collected
    STEP_FINISHED --> RUNNING : step() returns batched data
    RUNNING --> RESET_CALLED : reset()
    RESET_CALLED --> WAITING_RESET : wait for resets
    WAITING_RESET --> RESET_FINISHED : reset results collected
    RESET_FINISHED --> RUNNING
    RUNNING --> CLOSED : close()
    CLOSED --> [*]
```

---

### 2.5 Usage Pattern

Typical training loop:

- Call `reset()` to start all environments, get batched initial observations.
- For each step:
  - Call `step_async(actions)` with a list of dictionaries of multi-agent actions.
  - Call `step_wait()` to receive batched observations, rewards, dones, etc.
- At the end, call `close()`.

---

**Sources:**  
[agilerl/vector/pz_async_vec_env.py:92-191]()  
[agilerl/vector/pz_vec_env.py:20-189]()  

---

## 3. Dummy Vectorized Environment Wrappers

### 3.1 `DummyVecEnv`

For single-agent environments that do not natively support vectorized operation, `DummyVecEnv` wraps a standard Gymnasium environment to expose the `VectorEnv` API with a batch size of one.

Key behaviors (from `agilerl/vector/dummy_vec_env.py` [31:137]):

- Observations and rewards are wrapped with a leading batch dimension of size 1.
- Supports next-step auto-reset semantics on termination/truncation.
- `step()` strips the batch dimension from incoming actions before forwarding.
- The `reset()` method returns observations with a batch dimension.

This class promotes uniform API usage when training algorithms expect vectorized inputs.

---

### 3.2 `PzDummyVecEnv`

Similarly, `PzDummyVecEnv` wraps a single PettingZoo ParallelEnv to provide a vectorized environment API with batch size 1, useful for unit testing or environments without native vectorization.

---

**Sources:**  
[agilerl/vector/dummy_vec_env.py:31-190]()

---

## 4. Learning Wrappers

AgileRL provides wrappers that augment Gymnasium environments for specific learning scenarios such as curriculum learning and bandit problems.

### 4.1 Skill Wrapper (`Skill`)

This wrapper (`agilerl/wrappers/learning.py` [14:64]) augments an environment to:

- Modify rewards to encourage learning a specific skill.
- Acts as a transparent Gymnasium wrapper.
- By default, forwards all calls and returns unmodified rewards.
- Users subclass and override `skill_reward()` to reshape rewards as needed.

Key methods:

```python
class Skill(gym.Wrapper):
    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        return self.skill_reward(obs, reward, terminated, truncated, info)

    def skill_reward(self, obs, reward, terminated, truncated, info):
        # Can modify reward here
        return obs, reward, terminated, truncated, info
```

---

### 4.2 Bandit Environment Wrapper (`BanditEnv`)

Implements a Gym-style environment converting supervised datasets into bandit problems (from `agilerl/wrappers/learning.py` [66:150]):

- Takes pandas DataFrames of `features` and `targets`.
- Defines discrete action space corresponding to bandit arms.
- Observations are contextual features structured per arm.
- Rewards are 1 for correct arm, 0 otherwise.
- Supports `reset()` and `step()` returning observations and rewards.

This enables experimenting with bandit algorithms inside the RL training framework.

---

**Sources:**  
[agilerl/wrappers/learning.py:14-149]()

---

## 5. Summary Diagrams Linking Natural Language Concepts to Code Entities

### 5.1 Overview of Environment Wrappers in AgileRL

```mermaid
graph TD
    Env["Environment Interface"] --> GymEnv["Gymnasium Env (Single-Agent)"]
    Env --> PZEnv["PettingZoo ParallelEnv (Multi-Agent)"]
    Env --> CustomEnv["Custom Env"]

    GymEnv --> DummyVec["DummyVecEnv: Dummy wrapper for Gym Env"]
    PZEnv --> AutoReset["PettingZooAutoResetParallelWrapper"]
    PZEnv --> PzDummyVec["PzDummyVecEnv: Single-env vector wrapper"]
    PZEnv --> AsyncVec["AsyncPettingZooVecEnv: Multiprocess vector env"]

    DummyVec --> VectorAPI["VectorEnv API"]
    PzDummyVec --> VectorAPI
    AsyncVec --> VectorAPI

    SkillWrap["Skill Wrapper (Curriculum Learning)"] --> GymEnv
    BanditEnv["BanditEnv Wrapper (Dataset-based)"] --> GymEnv
```

### 5.2 Vectorized Environment Control Flow

```mermaid
sequenceDiagram
    participant Trainer
    participant AsyncVecEnv
    participant Worker

    Trainer->>AsyncVecEnv: reset()
    AsyncVecEnv->>Worker: reset()
    Worker-->>AsyncVecEnv: obs, info
    AsyncVecEnv-->>Trainer: batched obs, info

    Trainer->>AsyncVecEnv: step_async(actions)
    AsyncVecEnv->>Worker: step(actions)
    Worker-->>AsyncVecEnv: obs, reward, done, info
    AsyncVecEnv-->>Trainer: (later) step_wait() returns batched outputs
```

---

## References and Further Reading

- For training workflows integrating these environments, see Section 4 [Training Framework].
- For multi-agent algorithm specifics, see Section 2.3 [Multi-Agent Algorithms].
- For environment creation utilities, see `agilerl.utils.utils.make_vect_envs` and `make_multi_agent_vect_envs`.
- For probes and debugging environments, see Section 7.3.

---

**Sources:**  
- [agilerl/wrappers/pettingzoo_wrappers.py:18-132]()  
- [agilerl/vector/pz_async_vec_env.py:92-191]()  
- [agilerl/vector/pz_vec_env.py:20-189]()  
- [agilerl/vector/dummy_vec_env.py:31-190]()  
- [agilerl/wrappers/learning.py:14-149]()

---

# Page: Probe Environments and Debugging

# Probe Environments and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/utils/probe_envs.py](agilerl/utils/probe_envs.py)
- [agilerl/utils/probe_envs_ma.py](agilerl/utils/probe_envs_ma.py)
- [docs/_static/thumbnails/iris-thumbnail.png](docs/_static/thumbnails/iris-thumbnail.png)
- [docs/_static/thumbnails/pendigits-thumbnail.png](docs/_static/thumbnails/pendigits-thumbnail.png)
- [docs/debugging_rl/index.rst](docs/debugging_rl/index.rst)

</details>



Reinforcement Learning (RL) implementations can be challenging to debug due to the complex interplay of agents, environments, and learning algorithms. AgileRL provides a suite of "probe environments" designed to isolate and diagnose issues in RL agents. These environments are simplified, controlled scenarios with predictable optimal behaviors, allowing developers to verify that their algorithms are learning correctly. This page details the single-agent and multi-agent probe environments available in AgileRL and how to use them for debugging.

## Single-Agent Probe Environments

AgileRL offers several single-agent probe environments, each designed to test specific aspects of an RL algorithm's learning capabilities. These environments are subclasses of `ProbeEnv` [agilerl/utils/probe_envs.py:19-28] and are implemented using the Gymnasium API. They provide predefined `sample_obs`, `sample_actions`, `q_values`, `v_values`, and `policy_values` to serve as ground truth for debugging.

### Environment Types

The single-agent probe environments cover various observation and action spaces:

*   **Constant Reward Environments**: These environments provide a constant reward, making them suitable for testing basic reward accumulation and Q-value estimation.
    *   `ConstantRewardEnv` [agilerl/utils/probe_envs.py:29-57]: Discrete observation and action spaces.
    *   `ConstantRewardImageEnv` [agilerl/utils/probe_envs.py:59-87]: Image-based observation space, discrete action space.
    *   `ConstantRewardDictEnv` [agilerl/utils/probe_envs.py:89-119]: Dictionary observation space, discrete action space.
    *   `ConstantRewardContActionsEnv` [agilerl/utils/probe_envs.py:121-150]: Discrete observation space, continuous action space.
    *   `ConstantRewardContActionsImageEnv` [agilerl/utils/probe_envs.py:152-181]: Image-based observation space, continuous action space.
    *   `ConstantRewardContActionsDictEnv` [agilerl/utils/probe_envs.py:183-213]: Dictionary observation space, continuous action space.

*   **Observation-Dependent Reward Environments**: The reward depends on the observation, requiring the agent to learn state-value associations.
    *   `ObsDependentRewardEnv` [agilerl/utils/probe_envs.py:215-243]: Discrete observation and action spaces.
    *   `ObsDependentRewardImageEnv` [agilerl/utils/probe_envs.py:245-273]: Image-based observation space, discrete action space.
    *   `ObsDependentRewardDictEnv` [agilerl/utils/probe_envs.py:275-305]: Dictionary observation space, discrete action space.
    *   `ObsDependentRewardContActionsEnv` [agilerl/utils/probe_envs.py:307-336]: Discrete observation space, continuous action space.
    *   `ObsDependentRewardContActionsImageEnv` [agilerl/utils/probe_envs.py:338-367]: Image-based observation space, continuous action space.
    *   `ObsDependentRewardContActionsDictEnv` [agilerl/utils/probe_envs.py:369-399]: Dictionary observation space, continuous action space.

*   **Discounted Reward Environments**: These environments introduce discounting, testing the agent's ability to learn long-term rewards.
    *   `DiscountedRewardEnv` [agilerl/utils/probe_envs.py:401-429]: Discrete observation and action spaces.
    *   `DiscountedRewardImageEnv` [agilerl/utils/probe_envs.py:431-459]: Image-based observation space, discrete action space.
    *   `DiscountedRewardDictEnv` [agilerl/utils/probe_envs.py:461-491]: Dictionary observation space, discrete action space.
    *   `DiscountedRewardContActionsEnv` [agilerl/utils/probe_envs.py:493-522]: Discrete observation space, continuous action space.
    *   `DiscountedRewardContActionsImageEnv` [agilerl/utils/probe_envs.py:524-553]: Image-based observation space, continuous action space.
    *   `DiscountedRewardContActionsDictEnv` [agilerl/utils/probe_envs.py:555-585]: Dictionary observation space, continuous action space.

*   **Fixed Observation Policy Environments**: The optimal policy is fixed for a given observation.
    *   `FixedObsPolicyEnv` [agilerl/utils/probe_envs.py:587-615]: Discrete observation and action spaces.
    *   `FixedObsPolicyImageEnv` [agilerl/utils/probe_envs.py:617-645]: Image-based observation space, discrete action space.
    *   `FixedObsPolicyDictEnv` [agilerl/utils/probe_envs.py:647-677]: Dictionary observation space, discrete action space.
    *   `FixedObsPolicyContActionsEnv` [agilerl/utils/probe_envs.py:679-708]: Discrete observation space, continuous action space.
    *   `FixedObsPolicyContActionsImageEnv` [agilerl/utils/probe_envs.py:710-739]: Image-based observation space, continuous action space.
    *   `FixedObsPolicyContActionsDictEnv` [agilerl/utils/probe_envs.py:741-771]: Dictionary observation space, continuous action space.

*   **Policy Environments**: These environments require the agent to learn a specific policy.
    *   `PolicyEnv` [agilerl/utils/probe_envs.py:773-801]: Discrete observation and action spaces.
    *   `PolicyImageEnv` [agilerl/utils/probe_envs.py:803-831]: Image-based observation space, discrete action space.
    *   `PolicyDictEnv` [agilerl/utils/probe_envs.py:833-863]: Dictionary observation space, discrete action space.
    *   `PolicyContActionsEnv` [agilerl/utils/probe_envs.py:865-894]: Discrete observation space, continuous action space.
    *   `PolicyContActionsImageEnv` [agilerl/utils/probe_envs.py:896-925]: Image-based observation space, continuous action space.
    *   `PolicyContActionsDictEnv` [agilerl/utils/probe_envs.py:927-957]: Dictionary observation space, continuous action space.

### Debugging Functions

AgileRL provides helper functions to facilitate debugging with these probe environments:

*   `check_q_learning_with_probe_env` [agilerl/utils/probe_envs.py:960-1040]: This function is used to check Q-learning algorithms (e.g., DQN) against discrete action probe environments. It trains an agent and then evaluates its learned Q-values against the ground truth `q_values` provided by the environment.
*   `check_policy_q_learning_with_probe_env` [agilerl/utils/probe_envs.py:1043-1123]: For continuous action spaces, this function checks policy-based Q-learning algorithms (e.g., DDPG). It evaluates both the learned Q-values and the policy's actions against the environment's ground truth.
*   `check_policy_on_policy_with_probe_env` [agilerl/utils/probe_envs.py:1126-1206]: This function is designed for on-policy algorithms (e.g., PPO). It verifies the learned policy and value function against the environment's ground truth.

#### Example: Checking Q-learning with `DQN`

```python
import torch
from agilerl.algorithms.dqn import DQN
from agilerl.components.replay_buffer import ReplayBuffer
from agilerl.utils.probe_envs import check_q_learning_with_probe_env, ConstantRewardEnv, ObsDependentRewardEnv, DiscountedRewardEnv, FixedObsPolicyEnv, PolicyEnv

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

vector_envs = [
    (ConstantRewardEnv(), 1000),
    (ObsDependentRewardEnv(), 1000),
    (DiscountedRewardEnv(), 3000),
    (FixedObsPolicyEnv(), 1000),
    (PolicyEnv(), 1000),
]

for env, learn_steps in vector_envs:
    algo_args = {
        "observation_space": env.observation_space,
        "action_space": env.action_space,
        "lr": 1e-2,
    }

    memory = ReplayBuffer(
        max_size=1000,  # Max replay buffer size
        device=device,
    )

    check_q_learning_with_probe_env(env, DQN, algo_args, memory, learn_steps, device)
```
Sources: [docs/debugging_rl/index.rst:24-56]()

### Single-Agent Probe Environment Structure

The following diagram illustrates the general structure of a single-agent probe environment and its interaction with a debugging function.

```mermaid
graph TD
    subgraph "Probe Environment (e.g., ConstantRewardEnv)"
        EnvInit["__init__()"]
        EnvStep["step(action)"]
        EnvReset["reset()"]
        EnvObsSpace["observation_space"]
        EnvActSpace["action_space"]
        EnvSampleObs["sample_obs"]
        EnvQValues["q_values"]
        EnvVValues["v_values"]
        EnvPolicyValues["policy_values"]
    end

    subgraph "Debugging Function (e.g., check_q_learning_with_probe_env)"
        DebugFunc["check_q_learning_with_probe_env(env, Algo, algo_args, memory, learn_steps, device)"]
        AgentInit["Algo(algo_args)"]
        CollectRollouts["collect_rollouts()"]
        TrainAgent["Agent.learn()"]
        EvaluateAgent["Evaluate Q-values/Policy"]
        CompareTruth["Compare with env.q_values/policy_values"]
    end

    EnvInit --> EnvObsSpace
    EnvInit --> EnvActSpace
    EnvInit --> EnvSampleObs
    EnvInit --> EnvQValues
    EnvInit --> EnvVValues
    EnvInit --> EnvPolicyValues

    DebugFunc --> EnvInit
    DebugFunc --> AgentInit
    DebugFunc --> CollectRollouts
    CollectRollouts --> EnvStep
    CollectRollouts --> EnvReset
    CollectRollouts --> memory["ReplayBuffer.save_to_memory()"]
    DebugFunc --> TrainAgent
    TrainAgent --> memory
    DebugFunc --> EvaluateAgent
    EvaluateAgent --> EnvSampleObs
    EvaluateAgent --> CompareTruth
    CompareTruth --> EnvQValues
    CompareTruth --> EnvPolicyValues
```
Sources: [agilerl/utils/probe_envs.py:19-28](), [agilerl/utils/probe_envs.py:29-57](), [agilerl/utils/probe_envs.py:960-1040]()

## Multi-Agent Probe Environments

For multi-agent systems, AgileRL provides a similar set of probe environments in `agilerl/utils/probe_envs_ma.py`. These environments are designed to test multi-agent algorithms (e.g., MADDPG, MATD3, IPPO) and follow the PettingZoo API. They also include ground truth values for Q-values, V-values, and policies for each agent.

### Environment Types

The multi-agent probe environments mirror the single-agent ones in their design:

*   **Constant Reward Environments**:
    *   `ConstantRewardEnv` [agilerl/utils/probe_envs_ma.py:18-70]: Discrete observation and action spaces.
    *   `ConstantRewardImageEnv` [agilerl/utils/probe_envs_ma.py:72-133]: Image-based observation space, discrete action space.
    *   `ConstantRewardContActionsEnv` [agilerl/utils/probe_envs_ma.py:135-184]: Discrete observation space, continuous action space.
    *   `ConstantRewardContActionsImageEnv` [agilerl/utils/probe_envs_ma.py:186-247]: Image-based observation space, continuous action space.

*   **Observation-Dependent Reward Environments**:
    *   `ObsDependentRewardEnv` [agilerl/utils/probe_envs_ma.py:249-301]: Discrete observation and action spaces.
    *   `ObsDependentRewardImageEnv` [agilerl/utils/probe_envs_ma.py:303-364]: Image-based observation space, discrete action space.
    *   `ObsDependentRewardContActionsEnv` [agilerl/utils/probe_envs_ma.py:366-415]: Discrete observation space, continuous action space.
    *   `ObsDependentRewardContActionsImageEnv` [agilerl/utils/probe_envs_ma.py:417-478]: Image-based observation space, continuous action space.

*   **Discounted Reward Environments**:
    *   `DiscountedRewardEnv` [agilerl/utils/probe_envs_ma.py:480-532]: Discrete observation and action spaces.
    *   `DiscountedRewardImageEnv` [agilerl/utils/probe_envs_ma.py:534-595]: Image-based observation space, discrete action space.
    *   `DiscountedRewardContActionsEnv` [agilerl/utils/probe_envs_ma.py:597-646]: Discrete observation space, continuous action space.
    *   `DiscountedRewardContActionsImageEnv` [agilerl/utils/probe_envs_ma.py:648-709]: Image-based observation space, continuous action space.

*   **Fixed Observation Policy Environments**:
    *   `FixedObsPolicyEnv` [agilerl/utils/probe_envs_ma.py:711-763]: Discrete observation and action spaces.
    *   `FixedObsPolicyImageEnv` [agilerl/utils/probe_envs_ma.py:765-826]: Image-based observation space, discrete action space.
    *   `FixedObsPolicyContActionsEnv` [agilerl/utils/probe_envs_ma.py:828-877]: Discrete observation space, continuous action space.
    *   `FixedObsPolicyContActionsImageEnv` [agilerl/utils/probe_envs_ma.py:879-940]: Image-based observation space, continuous action space.

*   **Policy Environments**:
    *   `PolicyEnv` [agilerl/utils/probe_envs_ma.py:942-994]: Discrete observation and action spaces.
    *   `PolicyImageEnv` [agilerl/utils/probe_envs_ma.py:996-1057]: Image-based observation space, discrete action space.
    *   `PolicyContActionsEnv` [agilerl/utils/probe_envs_ma.py:1059-1108]: Discrete observation space, continuous action space.
    *   `PolicyContActionsImageEnv` [agilerl/utils/probe_envs_ma.py:1110-1171]: Image-based observation space, continuous action space.

*   **Multi-Policy Environments**: These environments introduce scenarios where different agents might have different optimal policies.
    *   `MultiPolicyEnv` [agilerl/utils/probe_envs_ma.py:1173-1234]: Discrete observation and action spaces.
    *   `MultiPolicyImageEnv` [agilerl/utils/probe_envs_ma.py:1236-1297]: Image-based observation space, discrete action space.
    *   `MultiPolicyContActionsEnv` [agilerl/utils/probe_envs_ma.py:1299-1348]: Discrete observation space, continuous action space.
    *   `MultiPolicyContActionsImageEnv` [agilerl/utils/probe_envs_ma.py:1350-1411]: Image-based observation space, continuous action space.

### Debugging Functions

*   `check_policy_q_learning_with_probe_env` [agilerl/utils/probe_envs_ma.py:1414-1500]: This function is used to check multi-agent policy and Q-learning algorithms (e.g., MADDPG) against multi-agent probe environments. It trains agents and evaluates their learned Q-values and policies against the ground truth.

#### Example: Checking Multi-Agent Policy and Q-learning with `MADDPG`

```python
import torch
from agilerl.algorithms.maddpg import MADDPG
from agilerl.components.replay_buffer import ReplayBuffer
from agilerl.utils.probe_envs_ma import check_policy_q_learning_with_probe_env, ConstantRewardEnv, ObsDependentRewardEnv, DiscountedRewardEnv, FixedObsPolicyEnv, PolicyEnv, MultiPolicyEnv

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

vector_envs = [
    (ConstantRewardEnv(), 1000),
    (ObsDependentRewardEnv(), 1000),
    (DiscountedRewardEnv(), 3000),
    (FixedObsPolicyEnv(), 1000),
    (PolicyEnv(), 4000),
    (MultiPolicyEnv(), 8000),
]

for env, learn_steps in vector_envs:
    algo_args = {
        "observation_spaces": [env.observation_space[agent] for agent in env.agents],
        "action_spaces": [env.action_space[agent] for agent in env.agents],
        "agent_ids": env.possible_agents,
        "net_config": {"head_config": {"hidden_size": [32, 32]}},
        "batch_size": 256,
    }
    memory = ReplayBuffer(
        max_size=10_000,
        device=device,
    )

    check_policy_q_learning_with_probe_env(env, MADDPG, algo_args, memory, learn_steps, device)
```
Sources: [docs/debugging_rl/index.rst:130-162]()

### Multi-Agent Probe Environment Structure

The following diagram illustrates the general structure of a multi-agent probe environment and its interaction with a debugging function.

```mermaid
graph TD
    subgraph "Multi-Agent Probe Environment (e.g., ConstantRewardEnv)"
        MAEnvInit["__init__()"]
        MAEnvStep["step(action_dict)"]
        MAEnvReset["reset()"]
        MAEnvPossibleAgents["possible_agents"]
        MAEnvAgents["agents"]
        MAEnvObsSpace["observation_space (dict)"]
        MAEnvActSpace["action_space (dict)"]
        MAEnvSampleObs["sample_obs (list of dicts)"]
        MAEnvQValues["q_values (list of dicts)"]
        MAEnvVValues["v_values (list of dicts)"]
        MAEnvPolicyValues["policy_values (list of dicts)"]
    end

    subgraph "Debugging Function (e.g., check_policy_q_learning_with_probe_env)"
        MADebugFunc["check_policy_q_learning_with_probe_env(env, Algo, algo_args, memory, learn_steps, device)"]
        MAAgentInit["Algo(algo_args)"]
        MACollectRollouts["collect_rollouts()"]
        MATrainAgent["Agent.learn()"]
        MAEvaluateAgent["Evaluate Q-values/Policy for each agent"]
        MACompareTruth["Compare with env.q_values/policy_values for each agent"]
    end

    MAEnvInit --> MAEnvPossibleAgents
    MAEnvInit --> MAEnvAgents
    MAEnvInit --> MAEnvObsSpace
    MAEnvInit --> MAEnvActSpace
    MAEnvInit --> MAEnvSampleObs
    MAEnvInit --> MAEnvQValues
    MAEnvInit --> MAEnvVValues
    MAEnvInit --> MAEnvPolicyValues

    MADebugFunc --> MAEnvInit
    MADebugFunc --> MAAgentInit
    MADebugFunc --> MACollectRollouts
    MACollectRollouts --> MAEnvStep
    MACollectRollouts --> MAEnvReset
    MACollectRollouts --> MAMemory["ReplayBuffer.save_to_memory()"]
    MADebugFunc --> MATrainAgent
    MATrainAgent --> MAMemory
    MADebugFunc --> MAEvaluateAgent
    MAEvaluateAgent --> MAEnvSampleObs
    MAEvaluateAgent --> MACompareTruth
    MACompareTruth --> MAEnvQValues
    MACompareTruth --> MAEnvPolicyValues
```
Sources: [agilerl/utils/probe_envs_ma.py:18-70](), [agilerl/utils/probe_envs_ma.py:1414-1500]()

## LLM Probe Environments

For debugging Large Language Model (LLM) based agents, AgileRL provides specific probe environments in `agilerl.utils.probe_envs_llm`. These environments are tailored to isolate failures related to token generation, reward wiring, and multi-turn conversational behavior, which are common challenges in LLM fine-tuning.
Sources: [docs/debugging_rl/index.rst:165-169]()

Sources:
- [agilerl/utils/probe_envs.py:19-28]()
- [agilerl/utils/probe_envs.py:29-57]()
- [agilerl/utils/probe_envs.py:59-87]()
- [agilerl/utils/probe_envs.py:89-119]()
- [agilerl/utils/probe_envs.py:121-150]()
- [agilerl/utils/probe_envs.py:152-181]()
- [agilerl/utils/probe_envs.py:183-213]()
- [agilerl/utils/probe_envs.py:215-243]()
- [agilerl/utils/probe_envs.py:245-273]()
- [agilerl/utils/probe_envs.py:275-305]()
- [agilerl/utils/probe_envs.py:307-336]()
- [agilerl/utils/probe_envs.py:338-367]()
- [agilerl/utils/probe_envs.py:369-399]()
- [agilerl/utils/probe_envs.py:401-429]()
- [agilerl/utils/probe_envs.py:431-459]()
- [agilerl/utils/probe_envs.py:461-491]()
- [agilerl/utils/probe_envs.py:493-522]()
- [agilerl/utils/probe_envs.py:524-553]()
- [agilerl/utils/probe_envs.py:555-585]()
- [agilerl/utils/probe_envs.py:587-615]()
- [agilerl/utils/probe_envs.py:617-645]()
- [agilerl/utils/probe_envs.py:647-677]()
- [agilerl/utils/probe_envs.py:679-708]()
- [agilerl/utils/probe_envs.py:710-739]()
- [agilerl/utils/probe_envs.py:741-771]()
- [agilerl/utils/probe_envs.py:773-801]()
- [agilerl/utils/probe_envs.py:803-831]()
- [agilerl/utils/probe_envs.py:833-863]()
- [agilerl/utils/probe_envs.py:865-894]()
- [agilerl/utils/probe_envs.py:896-925]()
- [agilerl/utils/probe_envs.py:927-957]()
- [agilerl/utils/probe_envs.py:960-1040]()
- [agilerl/utils/probe_envs.py:1043-1123]()
- [agilerl/utils/probe_envs.py:1126-1206]()
- [agilerl/utils/probe_envs_ma.py:18-70]()
- [agilerl/utils/probe_envs_ma.py:72-133]()
- [agilerl/utils/probe_envs_ma.py:135-184]()
- [agilerl/utils/probe_envs_ma.py:186-247]()
- [agilerl/utils/probe_envs_ma.py:249-301]()
- [agilerl/utils/probe_envs_ma.py:303-364]()
- [agilerl/utils/probe_envs_ma.py:366-415]()
- [agilerl/utils/probe_envs_ma.py:417-478]()
- [agilerl/utils/probe_envs_ma.py:480-532]()
- [agilerl/utils/probe_envs_ma.py:534-595]()
- [agilerl/utils/probe_envs_ma.py:597-646]()
- [agilerl/utils/probe_envs_ma.py:648-709]()
- [agilerl/utils/probe_envs_ma.py:711-763]()
- [agilerl/utils/probe_envs_ma.py:765-826]()
- [agilerl/utils/probe_envs_ma.py:828-877]()
- [agilerl/utils/probe_envs_ma.py:879-940]()
- [agilerl/utils/probe_envs_ma.py:942-994]()
- [agilerl/utils/probe_envs_ma.py:996-1057]()
- [agilerl/utils/probe_envs_ma.py:1059-1108]()
- [agilerl/utils/probe_envs_ma.py:1110-1171]()
- [agilerl/utils/probe_envs_ma.py:1173-1234]()
- [agilerl/utils/probe_envs_ma.py:1236-1297]()
- [agilerl/utils/probe_envs_ma.py:1299-1348]()
- [agilerl/utils/probe_envs_ma.py:1350-1411]()
- [agilerl/utils/probe_envs_ma.py:1414-1500]()
- [docs/debugging_rl/index.rst:24-56]()
- [docs/debugging_rl/index.rst:130-162]()
- [docs/debugging_rl/index.rst:165-169]()

---

# Page: Arena Platform (agilerl-arena)

# Arena Platform (agilerl-arena)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl-arena/agilerl/arena/auth.py](agilerl-arena/agilerl/arena/auth.py)
- [agilerl-arena/agilerl/arena/cli.py](agilerl-arena/agilerl/arena/cli.py)
- [agilerl-arena/agilerl/arena/client.py](agilerl-arena/agilerl/arena/client.py)
- [agilerl-arena/agilerl/arena/config.py](agilerl-arena/agilerl/arena/config.py)
- [agilerl-arena/agilerl/arena/output.py](agilerl-arena/agilerl/arena/output.py)
- [agilerl-arena/pyproject.toml](agilerl-arena/pyproject.toml)
- [agilerl-arena/tests/test_cli.py](agilerl-arena/tests/test_cli.py)
- [agilerl-arena/tests/test_client.py](agilerl-arena/tests/test_client.py)
- [agilerl-arena/tests/test_datasets.py](agilerl-arena/tests/test_datasets.py)
- [agilerl-arena/tests/test_output.py](agilerl-arena/tests/test_output.py)
- [docs/arena/index.rst](docs/arena/index.rst)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The Arena Platform provides a robust RLOps solution, streamlining the reinforcement learning development process through managed cluster training and evolutionary hyperparameter optimization. It offers cloud infrastructure specifically designed for RL workloads, allowing researchers and engineers to concentrate on algorithms and environments rather than infrastructure management.

The `agilerl-arena` package serves as the client-side interface to this platform, offering both a Command Line Interface (CLI) and a Python SDK. This allows users to interact with Arena directly from their development environments, enabling tasks such as validating custom environments, submitting training experiments, monitoring progress, and deploying trained agents for inference.

The `agilerl-arena` package is a core dependency of the main `agilerl` library [pyproject.toml:12](). It can also be installed standalone for users who only need the client functionalities [docs/arena/index.rst:29-31]().

## Arena CLI and Client

The Arena CLI, accessible via the `arena` command, and the Python SDK, provided by the `ArenaClient` class, are the primary interfaces for interacting with the Arena Platform. These tools handle authentication, environment management, training job submission, and inference deployment.

The `ArenaClient` [agilerl-arena/agilerl/arena/client.py:132-135]() manages communication with the Arena backend, including authentication, request handling, and error management. It supports various authentication methods, including API keys, organization keys with external user IDs, and interactive OAuth device login [agilerl-arena/agilerl/arena/client.py:137-151](). The `arena` CLI leverages this client to expose platform functionalities through command-line commands like `arena login`, `arena env validate`, and `arena experiment submit` [agilerl-arena/agilerl/arena/cli.py:131-154]().

For details on CLI commands, SDK usage, authentication flows, and streaming output, see [Arena CLI and Client](#8.1).

### Arena Client Architecture

```mermaid
graph TD
    User["User (CLI/SDK)"] --> ArenaCLI["agilerl.arena.cli:main()"]
    User --> ArenaClientSDK["agilerl.arena.client:ArenaClient()"]

    ArenaCLI -- "Parses CLI args" --> CommandConfig["agilerl.arena.config:CommandConfig"]
    ArenaClientSDK -- "Initializes with args" --> CommandConfig

    CommandConfig -- "Builds client" --> BuildClient["agilerl.arena.config:build_client()"]
    BuildClient --> ArenaClient["agilerl.arena.client:ArenaClient"]

    ArenaClient -- "Handles Auth" --> ArenaOAuth2["agilerl.arena.auth:ArenaOAuth2"]
    ArenaClient -- "Makes HTTP requests" --> HTTPX["httpx"]

    ArenaClient -- "Processes streams" --> NDJsonStream["agilerl.arena.stream:NDJsonStream"]
    ArenaClient -- "Renders output" --> StreamRichRenderer["agilerl.arena.output:StreamRichRenderer"]

    ArenaClient -- "Manages inference agents" --> Agent["agilerl.arena.inference:Agent"]
    ArenaClient -- "Caches bindings" --> Cache["agilerl.arena.inference.cache"]

    ArenaClient -- "Validates manifests" --> TrainingManifest["agilerl.arena.models:TrainingManifest"]

    ArenaClient --> ArenaPlatformAPI["Arena Platform API"]

    ArenaOAuth2 -- "Interacts with" --> KeycloakOpenID["keycloak.KeycloakOpenID"]
    KeycloakOpenID --> ArenaPlatformAPI

    subgraph Authentication
        ArenaOAuth2
        KeycloakOpenID
    end

    subgraph Data Flow
        NDJsonStream
        StreamRichRenderer
    end

    subgraph Local Storage
        Cache
    end

    style ArenaCLI fill:#ace,stroke:#333,stroke-width:2px
    style ArenaClientSDK fill:#ace,stroke:#333,stroke-width:2px
    style CommandConfig fill:#f9f,stroke:#333,stroke-width:2px
    style BuildClient fill:#f9f,stroke:#333,stroke-width:2px
    style ArenaClient fill:#ace,stroke:#333,stroke-width:2px
    style ArenaOAuth2 fill:#afa,stroke:#333,stroke-width:2px
    style KeycloakOpenID fill:#afa,stroke:#333,stroke-width:2px
    style HTTPX fill:#ccc,stroke:#333,stroke-width:2px
    style NDJsonStream fill:#fcc,stroke:#333,stroke-width:2px
    style StreamRichRenderer fill:#fcc,stroke:#333,stroke-width:2px
    style Agent fill:#cfa,stroke:#333,stroke-width:2px
    style Cache fill:#cfa,stroke:#333,stroke-width:2px
    style TrainingManifest fill:#acf,stroke:#333,stroke-width:2px
    style ArenaPlatformAPI fill:#eee,stroke:#333,stroke-width:2px
```
Sources:
- [agilerl-arena/agilerl/arena/cli.py:50-128]()
- [agilerl-arena/agilerl/arena/client.py:132-193]()
- [agilerl-arena/agilerl/arena/auth.py:140-152]()
- [agilerl-arena/agilerl/arena/config.py:18-30]()
- [agilerl-arena/agilerl/arena/config.py:61-81]()
- [agilerl-arena/agilerl/arena/output.py]()
- [agilerl-arena/agilerl/arena/stream.py]()
- [agilerl-arena/agilerl/arena/inference/cache.py]()
- [agilerl-arena/agilerl/arena/inference.py]()
- [agilerl-arena/agilerl/arena/models.py]()

## Arena Manifest Schema and Models

The Arena Platform relies on Pydantic models to define the schema for training manifests. These manifests describe the configuration for algorithms, neural networks, and environments used in training runs. The `agilerl-arena` package includes `TrainingManifest` [agilerl-arena/agilerl/arena/client.py:40]() and related models that enforce validation rules, ensuring that submitted configurations adhere to the platform's requirements.

The CLI provides commands like `arena manifest validate` [agilerl-arena/agilerl/arena/cli.py:171-204]() to check a manifest file against the defined schema and `arena manifest schema` [agilerl-arena/agilerl/arena/cli.py:206-209]() to print the JSON Schema itself. This allows users to pre-validate their configurations locally before submission, reducing errors and speeding up the development cycle.

For a detailed breakdown of the Pydantic models, schema definitions, and validation processes, see [Arena Manifest Schema and Models](#8.2).

### Manifest Validation Flow

```mermaid
graph TD
    ManifestFile["Manifest File (YAML/JSON)"] --> ReadManifest["agilerl.arena.cli:read_manifest()"]
    ReadManifest --> Document["Parsed Document"]
    Document --> ValidateManifest["agilerl.arena.models.verdict:verdict()"]
    ValidateManifest -- "Uses" --> ManifestSchema["agilerl.arena.models.schema:manifest_schema()"]
    ValidateManifest --> ValidationResult["Validation Result (ok, errors, payload)"]

    ValidationResult -- "If not ok" --> ErrorOutput["CLI Error Messages"]
    ValidationResult -- "If ok and --payload" --> PayloadOutput["Resolved Manifest Payload (JSON)"]
    ValidationResult -- "If ok and no --payload" --> SuccessMessage["CLI Success Message"]

    style ManifestFile fill:#f9f,stroke:#333,stroke-width:2px
    style ReadManifest fill:#ace,stroke:#333,stroke-width:2px
    style Document fill:#ccc,stroke:#333,stroke-width:2px
    style ValidateManifest fill:#ace,stroke:#333,stroke-width:2px
    style ManifestSchema fill:#acf,stroke:#333,stroke-width:2px
    style ValidationResult fill:#ccc,stroke:#333,stroke-width:2px
    style ErrorOutput fill:#f00,stroke:#333,stroke-width:2px
    style PayloadOutput fill:#0f0,stroke:#333,stroke-width:2px
    style SuccessMessage fill:#0f0,stroke:#333,stroke-width:2px
```
Sources:
- [agilerl-arena/agilerl/arena/cli.py:185-209]()
- [agilerl-arena/agilerl/arena/models/schema.py]()
- [agilerl-arena/agilerl/arena/models/verdict.py]()

## Arena Inference and Deployment

After training, agents can be deployed on the Arena Platform for inference. The `agilerl-arena` package facilitates this by providing functionalities to deploy agents, manage deployed instances, and perform inference. The `ArenaClient` includes methods for deploying agents and interacting with them once they are live [agilerl-arena/agilerl/arena/client.py:132-135]().

The client also handles caching of deployment bindings to optimize repeated inference calls and supports on-premise deployments for users with specific infrastructure requirements. This allows for seamless integration of trained models into various applications, whether hosted on the Arena cloud or within a private environment.

For detailed information on deploying agents, managing inference endpoints, caching mechanisms, and on-premise deployment options, see [Arena Inference and Deployment](#8.3).

Sources:
- [agilerl-arena/agilerl/arena/client.py:35-39]()
- [agilerl-arena/agilerl/arena/inference/cache.py]()
- [agilerl-arena/agilerl/arena/inference.py]()

---

# Page: Arena CLI and Client

# Arena CLI and Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl-arena/agilerl/arena/auth.py](agilerl-arena/agilerl/arena/auth.py)
- [agilerl-arena/agilerl/arena/cli.py](agilerl-arena/agilerl/arena/cli.py)
- [agilerl-arena/agilerl/arena/client.py](agilerl-arena/agilerl/arena/client.py)
- [agilerl-arena/agilerl/arena/config.py](agilerl-arena/agilerl/arena/config.py)
- [agilerl-arena/agilerl/arena/output.py](agilerl-arena/agilerl/arena/output.py)
- [agilerl-arena/pyproject.toml](agilerl-arena/pyproject.toml)
- [agilerl-arena/tests/test_cli.py](agilerl-arena/tests/test_cli.py)
- [agilerl-arena/tests/test_client.py](agilerl-arena/tests/test_client.py)
- [agilerl-arena/tests/test_datasets.py](agilerl-arena/tests/test_datasets.py)
- [agilerl-arena/tests/test_output.py](agilerl-arena/tests/test_output.py)
- [docs/arena/index.rst](docs/arena/index.rst)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page details the `agilerl-arena` package, which provides both a Command Line Interface (CLI) tool, `arena`, and a Python SDK, `ArenaClient`, for interacting with the AgileRL Arena RLOps platform. It covers how to use the CLI commands, the `ArenaClient` HTTP SDK, authentication mechanisms, configuration options, and how streaming and terminal output are handled.

## Installation

The `agilerl-arena` package can be installed directly or as a dependency of `agilerl`:
```bash
pip install agilerl-arena
# or
pip install agilerl
```
Sources: [docs/arena/index.rst:29-32]()

## ArenaClient HTTP SDK

The `ArenaClient` class [agilerl-arena/agilerl/arena/client.py:132-167]() is the primary interface for programmatic interaction with the Arena platform. It manages authentication, environment management, and training job submission.

### Authentication

`ArenaClient` handles authentication automatically, following a priority order:
1.  **Organisation key** (`org_key`) and **external user ID** (`external_user_id`): These can be provided as constructor arguments or via `ARENA_ORG_KEY` and `ARENA_EXTERNAL_USER_ID` environment variables. This method sends an `Authorization: Bearer <org key>` header and an `X-External-User-Id` header [agilerl-arena/agilerl/arena/client.py:140-142](). This is typically used for partner servers.
2.  **API key** (`api_key`): Provided as a constructor argument [agilerl-arena/agilerl/arena/client.py:143]().
3.  **`ARENA_API_KEY` environment variable**: If set, no further login is required [agilerl-arena/agilerl/arena/client.py:144]().
4.  **Stored OAuth credentials**: Loaded from `~/.arena/credentials.json` after a successful `arena login` [agilerl-arena/agilerl/arena/client.py:145]().
5.  **Interactive device login**: If no other authentication method is found, the client initiates an OAuth device authorization flow via the `login` method [agilerl-arena/agilerl/arena/client.py:146]().

Personal Access Tokens (PATs) are recommended for scripting and CI/CD pipelines and can be found in the Arena account profile. Organisation keys are for platform operators and require an `X-External-User-Id` header [docs/arena/index.rst:54-58]().

The `_TokenStore` dataclass [agilerl-arena/agilerl/arena/client.py:93-107]() is used internally to hold OAuth tokens in memory. The `oauth_access_token_expires_at` function [agilerl-arena/agilerl/arena/auth.py:42-68]() decodes JWTs to extract their expiration timestamp, and `is_oauth_access_token_valid` [agilerl-arena/agilerl/arena/auth.py:71-89]() checks if an access token is still valid, accounting for clock skew. Credentials are loaded from `~/.arena/credentials.json` using `load_credentials` [agilerl-arena/agilerl/arena/auth.py:118-137]() and `load_credentials_payload` [agilerl-arena/agilerl/arena/auth.py:91-116]().

#### Authentication Flow
```mermaid
graph TD
    A[ArenaClient Initialization] --> B{Authentication Method Found?};
    B -- Yes --> C{Org Key + External User ID?};
    C -- Yes --> D[Use Org Key Auth];
    C -- No --> E{API Key (arg or env)?};
    E -- Yes --> F[Use API Key Auth];
    E -- No --> G{Stored OAuth Credentials?};
    G -- Yes --> H[Use Stored OAuth];
    G -- No --> I[Interactive Device Login (arena login)];
    I --> J[Persist Credentials to ~/.arena/credentials.json];
    D --> K[Authenticated Client];
    F --> K;
    H --> K;
    J --> K;
    B -- No --> I;
```
Title: "ArenaClient Authentication Flow"
Sources: [agilerl-arena/agilerl/arena/client.py:132-167](), [docs/arena/index.rst:36-47](), [agilerl-arena/agilerl/arena/auth.py:42-68](), [agilerl-arena/agilerl/arena/auth.py:71-89](), [agilerl-arena/agilerl/arena/auth.py:91-116](), [agilerl-arena/agilerl/arena/auth.py:118-137]()

### Configuration

The `ArenaClient` can be configured with various parameters, including `api_key`, `org_key`, `external_user_id`, `request_timeout`, and `upload_timeout` [agilerl-arena/agilerl/arena/client.py:190-193](). The `BASE_URL`, `CONFIG_DIR`, and `CONFIG_FILE` are class variables that define default paths and URLs [agilerl-arena/agilerl/arena/client.py:169-172](). These can be overridden via environment variables like `ARENA_BASE_URL` [agilerl-arena/tests/test_client.py:177-181]() or through the `configure` class method of `ArenaClient` [agilerl-arena/agilerl/arena/client.py:179-186]() and `ArenaOAuth2` [agilerl-arena/agilerl/arena/auth.py:162-191]().

The `CommandConfig` dataclass [agilerl-arena/agilerl/arena/config.py:18-31]() holds configuration parameters for the CLI, which are then used by `build_client` [agilerl-arena/agilerl/arena/config.py:61-81]() to instantiate an `ArenaClient`.

### Error Handling

The `ArenaClient` defines a mapping of API paths to specific `ArenaAPIError` subclasses, such as `ArenaValidationError` and `ArenaTrainingError`, to provide more granular error handling [agilerl-arena/agilerl/arena/client.py:180-186](). The `handle_error` function [agilerl-arena/agilerl/arena/output.py:35]() is used to process exceptions and present them to the user in a CLI-friendly format.

## Arena CLI Commands

The `arena` CLI tool is built using `click` [agilerl-arena/agilerl/arena/cli.py:50](). The main entry point is the `main` function [agilerl-arena/agilerl/arena/cli.py:105-128](), which sets up the `CommandConfig` based on command-line options and environment variables.

### Global Options

The `arena` command supports several global options that configure the client:
*   `--api-key`: Bearer secret for authentication.
*   `--org-key`: Organisation API key, requires `--external-user-id`.
*   `--external-user-id`: Partner user ID, requires `--org-key`.
*   `--base-url`: Overrides the Arena API base URL.
*   `--keycloak-url`: Overrides the Keycloak URL for authentication.
*   `--realm`: Overrides the Keycloak realm.
*   `--client-id`: Overrides the Keycloak client ID.
*   `--request-timeout`: Default timeout for API requests (default: 30 seconds).
*   `--upload-timeout`: Timeout for file upload requests (default: 300 seconds).
*   `-h`, `--help`: Displays help message.
Sources: [agilerl-arena/agilerl/arena/cli.py:55-103]()

### Authentication Commands

*   `arena login`: Authenticates with Arena using an interactive device authorization flow. It persists credentials to `~/.arena/credentials.json`. Options include `--force` to bypass existing credentials and `--timeout` for the device authorization wait time [agilerl-arena/agilerl/arena/cli.py:131-154]().
*   `arena logout`: Clears persisted credentials [agilerl-arena/agilerl/arena/cli.py:156-163]().

### Manifest Commands

The `arena manifest` group provides tools for managing training manifests.
*   `arena manifest validate <MANIFEST>`: Validates a training manifest (YAML or JSON file, or stdin) against the Arena contract. It can optionally print the resolved payload (`--payload`) or report the verdict as JSON (`--json`) [agilerl-arena/agilerl/arena/cli.py:171-204](). The `manifest_verdict.read_manifest` function [agilerl-arena/agilerl/arena/cli.py:186]() reads the manifest, and `manifest_verdict.verdict` [agilerl-arena/agilerl/arena/cli.py:191]() performs the validation.
*   `arena manifest schema`: Prints the JSON Schema for training manifests [agilerl-arena/agilerl/arena/cli.py:206-209](). The `manifest_schema()` function [agilerl-arena/agilerl/arena/cli.py:209]() provides the schema.

### User Commands

The `arena user` group provides commands to retrieve user and account information.
*   `arena user profile`: Displays the current authenticated user's profile information (name, email) [agilerl-arena/agilerl/arena/cli.py:217-227]().
*   `arena user credits`: Displays the user's available credits [agilerl-arena/agilerl/arena/cli.py:229-230]().

### Environment Commands

The `arena env` group manages custom environments.
*   `arena env validate <NAME>`: Uploads, creates, and validates a custom Gymnasium/PettingZoo environment or re-validates an existing one. It supports specifying a source directory/file (`--source`), requirements file (`--requirements`), and environment configuration (`--env-config`) [docs/arena/index.rst:169-174](). The `ArenaClient.validate_environment` method is used for this purpose [docs/arena/index.rst:156]().
*   `arena env profile <NAME>`: Profiles an environment to determine its compute and memory footprint [docs/arena/index.rst:114-116]().

### Dataset Commands

The `arena dataset` group manages LLM datasets.
*   `arena dataset create <NAME>`: Creates a new dataset, either by uploading a file or referencing a HuggingFace dataset ID. It supports specifying a category (`--category`), column mapping (`--column-mapping`), and HuggingFace details (`--hf-dataset-name`, `--hf-config`, `--hf-split`) [agilerl-arena/tests/test_datasets.py:124-166](). The `ArenaClient.create_dataset` method is used [agilerl-arena/tests/test_datasets.py:124]().
*   `arena dataset list`: Lists available datasets, with options for filtering by name (`--name`) or searching (`--search`) [agilerl-arena/tests/test_datasets.py:46-75](). The `ArenaClient.list_datasets` method is used [agilerl-arena/tests/test_datasets.py:48]().
*   `arena dataset exists <NAME>`: Checks if a dataset with the given name exists [agilerl-arena/tests/test_datasets.py:100-116](). The `ArenaClient.dataset_exists` method is used [agilerl-arena/tests/test_datasets.py:100]().
*   `arena dataset delete <NAME>`: Deletes a dataset.

### Inference Commands

The `arena infer` group manages deployed agents for inference.
*   `arena infer deploy <EXPERIMENT_ID> <CHECKPOINT_ID>`: Deploys a trained agent for inference.
*   `arena infer list`: Lists deployed inference agents.
*   `arena infer open <DEPLOYMENT_NAME>`: Opens an interactive session with a deployed agent.
*   `arena infer close <DEPLOYMENT_NAME>`: Closes an active inference session.

### Training Commands

The `arena train` group manages training experiments.
*   `arena train submit <MANIFEST>`: Submits a training experiment using a manifest file.
*   `arena train list`: Lists submitted experiments.
*   `arena train resume <EXPERIMENT_ID>`: Resumes a paused or stopped experiment.
*   `arena train stop <EXPERIMENT_ID>`: Stops a running experiment.
*   `arena train checkpoints <EXPERIMENT_ID>`: Lists checkpoints for an experiment.
*   `arena train download-metrics <EXPERIMENT_ID>`: Downloads experiment metrics.

## Streaming and Terminal Output

The `agilerl-arena` package uses `rich` for enhanced terminal output. The `StreamRichRenderer` class [agilerl-arena/agilerl/arena/output.py:30]() is responsible for rendering streaming events from the Arena platform, such as validation checks and status updates.

### StreamRichRenderer

The `StreamRichRenderer` processes various event types:
*   `CheckEvent`: Represents the result of a validation check (e.g., imports, entrypoint). It displays the status (PASS, FAIL, WARNING) and any associated details [agilerl-arena/agilerl/arena/output.py:75-114]().
*   `StatusEvent`: Provides updates on the status of a stage (e.g., "validation", "submission"). It can log messages at different levels (info, warning, secondary-info) and closes the live display when a stage is "completed" [agilerl-arena/agilerl/arena/output.py:125-209]().
*   `LogEvent`: Displays general log messages.
*   `ErrorEvent`: Handles and displays error messages.

The `emit_result` function [agilerl-arena/agilerl/arena/output.py:33]() is a generic utility for printing structured results, while `emit_csv_preview` [agilerl-arena/agilerl/arena/output.py:32]() is used for displaying CSV data. `emit_session_transcript` [agilerl-arena/agilerl/arena/output.py:34]() is specifically for displaying inference session transcripts.

### Interactive Selection

The `select_row` function [agilerl-arena/agilerl/arena/output.py:38]() provides interactive row selection in the terminal, allowing users to choose from a list of items. This functionality is enabled only if the terminal supports interactive selection, as determined by `supports_interactive_selection` [agilerl-arena/agilerl/arena/output.py:39]().

### Error Handling in CLI

The `ArenaError.enable_cli_mode()` call [agilerl-arena/agilerl/arena/cli.py:43]() configures error handling to be suitable for CLI environments, ensuring that exceptions are caught and presented gracefully to the user.

Sources: [agilerl-arena/agilerl/arena/client.py:180-186](), [agilerl-arena/agilerl/arena/output.py:35](), [agilerl-arena/agilerl/arena/cli.py:50](), [agilerl-arena/agilerl/arena/cli.py:105-128](), [agilerl-arena/agilerl/arena/cli.py:55-103](), [agilerl-arena/agilerl/arena/cli.py:131-154](), [agilerl-arena/agilerl/arena/cli.py:156-163](), [agilerl-arena/agilerl/arena/cli.py:171-204](), [agilerl-arena/agilerl/arena/cli.py:186](), [agilerl-arena/agilerl/arena/cli.py:191](), [agilerl-arena/agilerl/arena/cli.py:206-209](), [agilerl-arena/agilerl/arena/cli.py:209](), [agilerl-arena/agilerl/arena/cli.py:217-227](), [agilerl-arena/agilerl/arena/cli.py:229-230](), [docs/arena/index.rst:169-174](), [docs/arena/index.rst:156](), [docs/arena/index.rst:114-116](), [agilerl-arena/tests/test_datasets.py:124-166](), [agilerl-arena/tests/test_datasets.py:124](), [agilerl-arena/tests/test_datasets.py:46-75](), [agilerl-arena/tests/test_datasets.py:48](), [agilerl-arena/tests/test_datasets.py:100-116](), [agilerl-arena/tests/test_datasets.py:100](), [agilerl-arena/agilerl/arena/output.py:30](), [agilerl-arena/agilerl/arena/output.py:75-114](), [agilerl-arena/agilerl/arena/output.py:125-209](), [agilerl-arena/agilerl/arena/output.py:33](), [agilerl-arena/agilerl/arena/output.py:32](), [agilerl-arena/agilerl/arena/output.py:34](), [agilerl-arena/agilerl/arena/output.py:38](), [agilerl-arena/agilerl/arena/output.py:39](), [agilerl-arena/agilerl/arena/cli.py:43]()

---

# Page: Arena Manifest Schema and Models

# Arena Manifest Schema and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl-arena/agilerl/arena/models/algorithms/__init__.py](agilerl-arena/agilerl/arena/models/algorithms/__init__.py)
- [agilerl-arena/agilerl/arena/models/algorithms/base.py](agilerl-arena/agilerl/arena/models/algorithms/base.py)
- [agilerl-arena/agilerl/arena/models/algorithms/dqn.py](agilerl-arena/agilerl/arena/models/algorithms/dqn.py)
- [agilerl-arena/agilerl/arena/models/algorithms/grpo.py](agilerl-arena/agilerl/arena/models/algorithms/grpo.py)
- [agilerl-arena/agilerl/arena/models/algorithms/ippo.py](agilerl-arena/agilerl/arena/models/algorithms/ippo.py)
- [agilerl-arena/agilerl/arena/models/algorithms/ppo.py](agilerl-arena/agilerl/arena/models/algorithms/ppo.py)
- [agilerl-arena/agilerl/arena/models/algorithms/rainbow_dqn.py](agilerl-arena/agilerl/arena/models/algorithms/rainbow_dqn.py)
- [agilerl-arena/agilerl/arena/models/env.py](agilerl-arena/agilerl/arena/models/env.py)
- [agilerl-arena/agilerl/arena/models/manifest.py](agilerl-arena/agilerl/arena/models/manifest.py)
- [agilerl-arena/agilerl/arena/models/networks.py](agilerl-arena/agilerl/arena/models/networks.py)
- [agilerl-arena/agilerl/arena/models/schema.py](agilerl-arena/agilerl/arena/models/schema.py)
- [agilerl-arena/tests/test_arena_models.py](agilerl-arena/tests/test_arena_models.py)
- [agilerl-arena/tests/test_arena_networks.py](agilerl-arena/tests/test_arena_networks.py)
- [agilerl-arena/tests/test_manifest_validation.py](agilerl-arena/tests/test_manifest_validation.py)
- [agilerl/utils/trainer_utils.py](agilerl/utils/trainer_utils.py)

</details>



This page details the Pydantic models and JSON schema used by AgileRL Arena for defining training manifests. These manifests specify the configuration for algorithms, networks, environments, and training parameters, ensuring validation and consistency across different training runs. The schema enforces rules for various components, including hyperparameter ranges, network architectures, and environment types, and supports both classic reinforcement learning (RL) and large language model (LLM) post-training.

## Manifest Structure

The core of the Arena configuration is the `TrainingManifest` class [agilerl-arena/agilerl/arena/models/manifest.py:30-30](), which is a Pydantic `BaseModel`. This manifest is composed of several top-level sections: `algorithm`, `environment`, `network`, and `training`. Each section is represented by its own Pydantic model, allowing for modular and validated configuration.

```mermaid
graph TD
    A[TrainingManifest] --> B{algorithm};
    A --> C{environment};
    A --> D{network};
    A --> E{training};

    B --> B1[AlgoSpec];
    C --> C1[EnvSpec];
    D --> D1[NetworkSpec];
    E --> E1[TrainingSpec];
```
**Diagram 1: TrainingManifest Structure**

Sources:
- [agilerl-arena/agilerl/arena/models/manifest.py:30-30]()

### Algorithm Specification (`AlgoSpec`)

The `algorithm` section defines the specific reinforcement learning or LLM post-training algorithm to be used. It is dynamically dispatched based on the `name` field within the algorithm section. All algorithm specifications inherit from `AlgorithmSpec` [agilerl-arena/agilerl/arena/models/algorithms/base.py:98-139](), which provides common fields like `batch_size` and `cluster_supported`.

Key characteristics of `AlgorithmSpec` and its subclasses:
-   `cluster_supported`: A `ClassVar` indicating if the algorithm can run on a cluster [agilerl-arena/agilerl/arena/models/algorithms/base.py:109-109]().
-   `batch_size`: Number of transitions or prompts sampled per learn step [agilerl-arena/agilerl/arena/models/algorithms/base.py:111-117]().
-   `off_policy`, `offline`, `bandit`: `ClassVar` booleans to categorize the algorithm type [agilerl-arena/agilerl/arena/models/algorithms/base.py:120-122]().
-   `hpo_ranges`: A `ClassVar` dictionary defining hyperparameter optimization ranges for the algorithm [agilerl-arena/agilerl/arena/models/algorithms/base.py:124-124]().
-   `agent_type`: Specifies if it's a `SingleAgent`, `MultiAgent`, or `LLM` algorithm [agilerl-arena/agilerl/arena/models/algorithms/base.py:125-125]().
-   `env_type`: Infers the environment type if not explicitly set in the `environment` section [agilerl-arena/agilerl/arena/models/algorithms/base.py:129-129]().

Algorithms are registered using the `@register()` decorator [agilerl-arena/agilerl/arena/models/registry.py]() (not shown in provided files, but implied by usage in `agilerl-arena/agilerl/arena/models/algorithms/__init__.py`). This allows the `MANIFEST_REGISTRY` [agilerl-arena/agilerl/arena/models/manifest.py:47-47]() to dynamically create the correct `AlgoSpec` subclass based on the `name` field in the manifest.

Example algorithm specifications include:
-   `DQNSpec` [agilerl-arena/agilerl/arena/models/algorithms/dqn.py]() (Single-Agent, Off-Policy)
-   `RainbowDQNSpec` [agilerl-arena/agilerl/arena/models/algorithms/rainbow_dqn.py]() (Single-Agent, Off-Policy)
-   `PPOSpec` [agilerl-arena/agilerl/arena/models/algorithms/ppo.py:36-95]() (Single-Agent, On-Policy)
-   `RecurrentPPOSpec` [agilerl-arena/agilerl/arena/models/algorithms/ppo.py:98-132]() (PPO with recurrent encoder)
-   `GRPOSpec` [agilerl-arena/agilerl/arena/models/algorithms/grpo.py:25-99]() (LLM, Rollout)

The `_resolve_algorithm` function [agilerl-arena/agilerl/arena/models/manifest.py:125-154]() handles the dynamic dispatch of the algorithm section to its corresponding Pydantic model based on the `name` field.

```mermaid
graph TD
    subgraph "Algorithm Section"
        A[Input Manifest Algorithm Dict] --> B{Has "name" field?};
        B -- Yes --> C[Extract "name" and other fields];
        B -- No --> E[ValidationError: "name" missing];
        C --> F{Lookup "name" in MANIFEST_REGISTRY};
        F -- Found --> G[Create AlgoSpec instance using MANIFEST_REGISTRY.create()];
        F -- Not Found --> H[ValidationError: Unknown algorithm name];
        G --> I[Validated AlgoSpec Object];
    end
```
**Diagram 2: Algorithm Resolution Flow**

Sources:
- [agilerl-arena/agilerl/arena/models/algorithms/base.py:98-139]()
- [agilerl-arena/agilerl/arena/models/algorithms/__init__.py]()
- [agilerl-arena/agilerl/arena/models/manifest.py:47-47]()
- [agilerl-arena/agilerl/arena/models/manifest.py:125-154]()
- [agilerl-arena/agilerl/arena/models/algorithms/dqn.py]()
- [agilerl-arena/agilerl/arena/models/algorithms/rainbow_dqn.py]()
- [agilerl-arena/agilerl/arena/models/algorithms/ppo.py:36-95]()
- [agilerl-arena/agilerl/arena/models/algorithms/ppo.py:98-132]()
- [agilerl-arena/agilerl/arena/models/algorithms/grpo.py:25-99]()

### Environment Specification (`EnvSpec`)

The `environment` section defines the simulation or dataset used for training. It is discriminated by the `env_type` field. All environment specifications inherit from `EnvSpecBase` [agilerl-arena/agilerl/arena/models/env.py:56-72](), which includes common fields like `num_envs` and `version`.

Key environment types:
-   `GymEnvSpec` [agilerl-arena/agilerl/arena/models/env.py:75-161](): For Gymnasium or PettingZoo environments, including custom ones. Fields include `name`, `num_envs`, `entrypoint`, `factory`, and `env_config`.
-   `OfflineEnvSpec` [agilerl-arena/agilerl/arena/models/env.py:164-180](): Extends `GymEnvSpec` for environments where transitions come from a fixed dataset (e.g., Minari or HDF5).
-   `BanditEnvSpec` [agilerl-arena/agilerl/arena/models/env.py:183-195](): For contextual bandit environments, typically backed by tabular datasets.
-   `LLMEnvSpec` (not fully shown, but implied by `LLMEnvType` [agilerl-arena/agilerl/arena/models/env.py:41-54]()): For LLM post-training environments, which can be `rollout` (generative) or `dataset` (teacher-forced).

The `LLMEnvType` enum [agilerl-arena/agilerl/arena/models/env.py:41-54]() explicitly defines `ROLLOUT` and `DATASET` types for LLM environments.

Sources:
- [agilerl-arena/agilerl/arena/models/env.py:56-72]()
- [agilerl-arena/agilerl/arena/models/env.py:75-161]()
- [agilerl-arena/agilerl/arena/models/env.py:164-180]()
- [agilerl-arena/agilerl/arena/models/env.py:183-195]()
- [agilerl-arena/agilerl/arena/models/env.py:41-54]()

### Network Specification (`NetworkSpec`)

The `network` section defines the neural network architecture for the agent. This section can specify different types of encoders and heads, and also includes configurations for LLM fine-tuning.

Key network types:
-   `MlpSpec` [agilerl-arena/agilerl/arena/models/networks.py:62-158](): Defines a multi-layer perceptron (MLP) with configurable hidden layers, activations, and normalization. Includes validation for `min_hidden_layers`, `max_hidden_layers`, `min_mlp_nodes`, and `max_mlp_nodes`.
-   `SimbaSpec` [agilerl-arena/agilerl/arena/models/networks.py:161-205](): Defines a SimBa residual encoder, which is designed to scale better with width.
-   `CnnSpec` (not shown in full, but tested in [agilerl-arena/tests/test_arena_networks.py:90-132]()): For convolutional neural networks.
-   `LstmSpec` (not shown in full, but tested in [agilerl-arena/tests/test_arena_networks.py:145-155]()): For recurrent neural networks.
-   `FinetuningNetworkSpec` (not shown in full, but imported in [agilerl-arena/agilerl/arena/models/manifest.py:40-40]()): For LLM fine-tuning, including LoRA configurations.

The `normalize_network_section` function [agilerl-arena/agilerl/arena/models/manifest.py:167-181]() handles the normalization and resolution of the network section, especially for classic RL where the encoder architecture might be inferred later.

Sources:
- [agilerl-arena/agilerl/arena/models/networks.py:62-158]()
- [agilerl-arena/agilerl/arena/models/networks.py:161-205]()
- [agilerl-arena/tests/test_arena_networks.py:90-132]()
- [agilerl-arena/tests/test_arena_networks.py:145-155]()
- [agilerl-arena/agilerl/arena/models/manifest.py:40-40]()
- [agilerl-arena/agilerl/arena/models/manifest.py:167-181]()

### Training Specification (`TrainingSpec`)

The `training` section defines the overall training parameters, including steps, population size, and hyperparameter optimization (HPO) settings.

Key fields in `TrainingSpec` [agilerl-arena/agilerl/arena/models/training.py]() (not shown in full, but tested in [agilerl-arena/tests/test_arena_models.py:53-77]()):
-   `max_steps`: Total training steps.
-   `pop_size`: Population size for evolutionary HPO.
-   `evo_steps`: Frequency of evolutionary steps.
-   `hpo`: Boolean to enable HPO.
-   `mutation`: `MutationSpec` [agilerl-arena/agilerl/arena/models/hpo.py]() (not shown in full, but imported in [agilerl-arena/agilerl/arena/models/manifest.py:35-35]()) for defining mutation probabilities and ranges.
-   `selection`: `SelectionStrategySpec` [agilerl-arena/agilerl/arena/models/hpo.py]() (not shown in full, but imported in [agilerl-arena/agilerl/arena/models/manifest.py:35-35]()) for defining the selection strategy (e.g., `TournamentSelectionSpec` or `MultiFrequencySelectionSpec`).
-   `replay_buffer`: `BufferSpec` [agilerl-arena/agilerl/arena/models/training.py]() (not shown in full, but imported in [agilerl-arena/agilerl/arena/models/manifest.py:49-49]()) or `LLMRolloutBufferSpec` [agilerl-arena/agilerl/arena/models/training.py]() (not shown in full, but imported in [agilerl-arena/agilerl/arena/models/manifest.py:49-49]()) for configuring experience replay.

Validation rules for `TrainingSpec` include:
-   `evo_steps` must be less than or equal to `max_steps` [agilerl-arena/tests/test_arena_models.py:66-71]().
-   `eps_start` must be greater than or equal to `eps_end` [agilerl-arena/tests/test_arena_models.py:73-77]().

Sources:
- [agilerl-arena/tests/test_arena_models.py:53-77]()
- [agilerl-arena/agilerl/arena/models/hpo.py]()
- [agilerl-arena/agilerl/arena/models/manifest.py:35-35]()
- [agilerl-arena/agilerl/arena/models/training.py]()
- [agilerl-arena/agilerl/arena/models/manifest.py:49-49]()

## Validation Rules and Schema Generation

The manifest models leverage Pydantic for robust data validation. This includes:
-   **Type checking**: Ensuring fields have the correct data types.
-   **Range constraints**: Using `ge` (greater than or equal to), `le` (less than or equal to), `gt` (greater than), `lt` (less than) for numeric fields (e.g., `batch_size` [agilerl-arena/agilerl/arena/models/algorithms/base.py:111-117](), `gamma` [agilerl-arena/agilerl/arena/models/algorithms/base.py:148-152]()).
-   **Enum constraints**: Restricting string fields to a predefined set of values (e.g., `MlpActivation` [agilerl-arena/agilerl/arena/models/networks.py:23-35](), `LLMEnvType` [agilerl-arena/agilerl/arena/models/env.py:41-54]()).
-   **Custom validators**: Using `@model_validator` and `@field_validator` for more complex logic, such as `min_max_validator` [agilerl-arena/agilerl/arena/models/networks.py:38-59]() for ensuring min/max relationships, or `_check_hidden_layers` [agilerl-arena/agilerl/arena/models/networks.py:123-139]() in `MlpSpec`.
-   **Conditional validation**: The `agilerl.arena.models.schema` module [agilerl-arena/agilerl/arena/models/schema.py]() defines conditional rules using `allOf`, `anyOf`, and `not` to apply validation based on other fields. For example, `algorithm_name_if` [agilerl-arena/agilerl/arena/models/schema.py:58-66]() applies rules if the algorithm name matches a specific set.
-   **Error handling**: Unknown keys or malformed sections raise `ValidationError` [agilerl-arena/tests/test_manifest_validation.py:125-186](), providing clear error messages.

The `manifest_schema` (imported in [agilerl-arena/tests/test_manifest_validation.py:33-33]()) is a JSON Schema generated from these Pydantic models, which can be used for external validation of manifest files.

Sources:
- [agilerl-arena/agilerl/arena/models/algorithms/base.py:111-117]()
- [agilerl-arena/agilerl/arena/models/algorithms/base.py:148-152]()
- [agilerl-arena/agilerl/arena/models/networks.py:23-35]()
- [agilerl-arena/agilerl/arena/models/env.py:41-54]()
- [agilerl-arena/agilerl/arena/models/networks.py:38-59]()
- [agilerl-arena/agilerl/arena/models/networks.py:123-139]()
- [agilerl-arena/agilerl/arena/models/schema.py]()
- [agilerl-arena/agilerl/arena/models/schema.py:58-66]()
- [agilerl-arena/tests/test_manifest_validation.py:125-186]()
- [agilerl-arena/tests/test_manifest_validation.py:33-33]()

## Hyperparameter Optimization (HPO) Ranges

The `RL_HPO_RANGES` [agilerl-arena/agilerl/arena/models/algorithms/base.py:54-73](), `ON_POLICY_HPO_RANGES` [agilerl-arena/agilerl/arena/models/algorithms/base.py:77-80](), and `LLM_HPO_RANGES` [agilerl-arena/agilerl/arena/models/algorithms/base.py:82-95]() dictionaries define the default mutation ranges for various hyperparameters. These ranges are used by the evolutionary HPO system to explore different hyperparameter values during training. Each entry in these dictionaries is an `RLHyperparameter` object, specifying `min`, `max`, `grow_factor`, and `shrink_factor`.

The `hp_config_from_mutation_spec` function [agilerl/utils/trainer_utils.py:119-137]() converts a `MutationSpec` into a `HyperparameterConfig` for use by the HPO system.

Sources:
- [agilerl-arena/agilerl/arena/models/algorithms/base.py:54-73]()
- [agilerl-arena/agilerl/arena/models/algorithms/base.py:77-80]()
- [agilerl-arena/agilerl/arena/models/algorithms/base.py:82-95]()
- [agilerl/utils/trainer_utils.py:119-137]()

## Registry and Dynamic Instantiation

The `MANIFEST_REGISTRY` [agilerl-arena/agilerl/arena/models/registry.py]() (not shown in full, but imported in [agilerl-arena/agilerl/arena/models/manifest.py:47-47]()) plays a crucial role in dynamically instantiating the correct Pydantic models based on the `name` field in the manifest. Algorithms are registered using the `@register()` decorator, allowing them to be looked up by name, including aliases (e.g., "Rainbow DQN" and "RainbowDQN" map to `RainbowDQNSpec` [agilerl-arena/tests/test_manifest_validation.py:101-103]()).

The `test_every_registered_algorithm_is_reachable_by_name` [agilerl-arena/tests/test_manifest_validation.py:96-99]() and `test_registry_aliases_algorithm_names` [agilerl-arena/tests/test_manifest_validation.py:101-108]() tests demonstrate this functionality.

Sources:
- [agilerl-arena/agilerl/arena/models/registry.py]()
- [agilerl-arena/agilerl/arena/models/manifest.py:47-47]()
- [agilerl-arena/tests/test_manifest_validation.py:101-103]()
- [agilerl-arena/tests/test_manifest_validation.py:96-99]()
- [agilerl-arena/tests/test_manifest_validation.py:101-108]()

## Example Manifests

The test suite provides concrete examples of valid manifest structures for different scenarios:

-   **DQN (Classic RL)**:
    ```python
    DQN = {
        "algorithm": {"name": "DQN", "lr": 0.001},
        "environment": {"name": "LunarLander-v3", "num_envs": 8},
        "network": {
            "latent_dim": 64,
            "encoder_config": {"hidden_size": [64]},
            "head_config": {"hidden_size": [64]},
        },
        "training": {"max_steps": 1000, "pop_size": 2},
    }
    ```
    [agilerl-arena/tests/test_manifest_validation.py:52-61]()

-   **GRPO (LLM Post-Training)**:
    ```python
    GRPO = {
        "algorithm": {"name": "GRPO", "group_size": 4, "batch_size": 2},
        "environment": {
            "env_type": "rollout",
            "dataset": "openai/gsm8k",
            "reward_file_path": "reward.py",
            "prompt_template": {"user_0": "{question}"},
        },
        "network": {
            "pretrained_model_name_or_path": "Qwen/Qwen2.5-0.5B-Instruct",
            "max_context_length": 512,
        },
        "training": {"max_steps": 100},
    }
    ```
    [agilerl-arena/tests/test_manifest_validation.py:63-76]()

These examples illustrate how the different sections (`algorithm`, `environment`, `network`, `training`) are structured and how specific fields are used for different algorithm types.

Sources:
- [agilerl-arena/tests/test_manifest_validation.py:52-61]()
- [agilerl-arena/tests/test_manifest_validation.py:63-76]()

---

# Page: Arena Inference and Deployment

# Arena Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl-arena/README.md](agilerl-arena/README.md)
- [agilerl-arena/agilerl/arena/inference/__init__.py](agilerl-arena/agilerl/arena/inference/__init__.py)
- [agilerl-arena/agilerl/arena/inference/agent.py](agilerl-arena/agilerl/arena/inference/agent.py)
- [agilerl-arena/agilerl/arena/inference/cache.py](agilerl-arena/agilerl/arena/inference/cache.py)
- [agilerl-arena/tests/conftest.py](agilerl-arena/tests/conftest.py)
- [agilerl-arena/tests/test_inference.py](agilerl-arena/tests/test_inference.py)

</details>



This page details the inference and deployment capabilities within the AgileRL Arena platform. It covers how deployed agents perform inference, the caching mechanisms for deployment bindings and active sessions, and the underlying serialization/deserialization processes. The scope includes both traditional Reinforcement Learning (RL) agents and Large Language Models (LLMs) deployed for inference.

## Agent Inference

The `Agent` class [agilerl-arena/agilerl/arena/inference/agent.py:41-41]() is the primary interface for interacting with deployed models. It handles communication with the Arena inference endpoint, including authentication, data serialization, and deserialization of results.

### Agent Initialization and Status

An `Agent` instance is initialized with the base URL of the deployed model. During initialization, it fetches metadata about the deployed agent via a `GET /status` request [agilerl-arena/tests/test_inference.py:194-196](). This metadata, represented by the `StatusResponse` [agilerl-arena/agilerl/arena/inference/agent.py:111-134]() Pydantic model, includes information such as the deployment ID, instance ID, and details about the agent itself (e.g., algorithm, whether it's multi-agent, LLM, recurrent, or supervised) [agilerl-arena/agilerl/arena/inference/agent.py:88-109]().

```mermaid
graph TD
    A[Agent("base_url")] --> B{HTTP GET /status};
    B --> C{Parse StatusResponse};
    C --> D[Agent.metadata: AgentInfo];
    D --> E{Determine Agent Type};
    E -- "llm=True" --> F[LLM Agent];
    E -- "llm=False" --> G[RL Agent];
```
**Diagram: Agent Initialization and Metadata Retrieval**

Sources:
* [agilerl-arena/agilerl/arena/inference/agent.py:41-41]()
* [agilerl-arena/agilerl/arena/inference/agent.py:88-109]()
* [agilerl-arena/agilerl/arena/inference/agent.py:111-134]()
* [agilerl-arena/tests/test_inference.py:194-196]()

### RL Agent Prediction

For traditional RL agents, inference is performed by calling the `predict` method. This method sends observations to the `/predict` endpoint. The observations are serialized into a `SerializedRLData` format before transmission and deserialized back into `RLData` upon receipt. The `PredictResult` [agilerl-arena/agilerl/arena/inference/agent.py:139-156]() model captures metadata about the prediction, such as batch size and inference time.

### LLM Agent Generation

LLM agents use the `generate` method, which interacts with the `/generate` endpoint. This method supports streaming responses and manages chat sessions. LLM-specific parameters like `max_new_tokens`, `temperature`, `top_p`, and `do_sample` are defined in the `LLMParams` [agilerl-arena/agilerl/arena/inference/agent.py:62-83]() model. The results are encapsulated in `LLMResults` [agilerl-arena/agilerl/arena/inference/agent.py:176-198](), which contains a list of `LLMCompletionResult` [agilerl-arena/agilerl/arena/inference/agent.py:159-173]() objects, each holding a prompt and its completion.

```mermaid
graph TD
    A[Agent] --> B{Is LLM Agent?};
    B -- Yes --> C[Call agent.generate(prompt, LLMParams)];
    C --> D{HTTP POST /generate};
    D --> E{Stream/Receive LLMResults};
    B -- No --> F[Call agent.predict(observation)];
    F --> G{HTTP POST /predict};
    G --> H{Receive PredictResult};
```
**Diagram: Inference Flow for RL and LLM Agents**

Sources:
* [agilerl-arena/agilerl/arena/inference/agent.py:62-83]()
* [agilerl-arena/agilerl/arena/inference/agent.py:139-156]()
* [agilerl-arena/agilerl/arena/inference/agent.py:159-173]()
* [agilerl-arena/agilerl/arena/inference/agent.py:176-198]()

### Serialization and Deserialization

The `Agent` class provides static methods `serialize` and `deserialize` [agilerl-arena/agilerl/arena/inference/agent.py:35-36]() for converting between Python objects (like NumPy arrays, dictionaries, and tuples) and the `SerializedRLData` format used for HTTP requests. This ensures that observations and actions can be efficiently transmitted. The `get_batch_size` [agilerl-arena/agilerl/arena/inference/agent.py:37-37]() method helps determine the batch dimension of observations, which is crucial for handling batched inference requests.

The serialization process handles various data structures:
*   **1D/2D NumPy arrays**: Can be serialized as unbatched or batched, with the `serialize` method adding a batch dimension if `batched=False` and `deserialize` removing it [agilerl-arena/tests/test_inference.py:106-126]().
*   **Dictionaries**: Keys are preserved, and values are recursively serialized [agilerl-arena/tests/test_inference.py:128-137]().
*   **Tuples**: Elements are recursively serialized [agilerl-arena/tests/test_inference.py:139-147]().
*   **Nested structures**: Dictionaries containing tuples, or other nested combinations, are handled correctly [agilerl-arena/tests/test_inference.py:152-158]().
*   `None` values are passed through directly [agilerl-arena/tests/test_inference.py:149-150]().

Sources:
* [agilerl-arena/agilerl/arena/inference/agent.py:35-36]()
* [agilerl-arena/agilerl/arena/inference/agent.py:37-37]()
* [agilerl-arena/tests/test_inference.py:106-126]()
* [agilerl-arena/tests/test_inference.py:128-137]()
* [agilerl-arena/tests/test_inference.py:139-147]()
* [agilerl-arena/tests/test_inference.py:149-150]()
* [agilerl-arena/tests/test_inference.py:152-158]()

## Caching and On-Prem Support

The `agilerl.arena.inference.cache` module [agilerl-arena/agilerl/arena/inference/cache.py:4-4]() manages local persistence of deployment bindings and active agent selections. This allows the CLI and SDK to remember frequently used deployments and resume chat sessions.

### Inference File Structure

All cached inference-related data is stored in a JSON file located at `~/.arena/inference.json` [agilerl-arena/agilerl/arena/inference/cache.py:18](). This file is managed with restricted permissions (`stat.S_IRUSR | stat.S_IWUSR`) [agilerl-arena/agilerl/arena/inference/cache.py:50-50]() to ensure only the user can read and write to it.

The file typically contains three top-level keys:
*   `deployments`: Stores mappings from deployment names to their URLs.
*   `active_agent`: Records the currently selected default deployment for CLI commands.
*   `active_sessions`: Stores the active chat session ID for each deployment.

```mermaid
graph TD
    A[User Home Directory] --> B[~/.arena/inference.json];
    B --> C{JSON Data};
    C -- "deployments" --> D[Deployment Bindings];
    C -- "active_agent" --> E[Active Agent Selection];
    C -- "active_sessions" --> F[Active Chat Sessions];
```
**Diagram: Inference Cache File Structure**

Sources:
* [agilerl-arena/agilerl/arena/inference/cache.py:4-4]()
* [agilerl-arena/agilerl/arena/inference/cache.py:18]()
* [agilerl-arena/agilerl/arena/inference/cache.py:50-50]()

### Deployment Bindings

The `save_binding` [agilerl-arena/agilerl/arena/inference/cache.py:78-100]() and `load_binding` [agilerl-arena/agilerl/arena/inference/cache.py:53-76]() functions manage the association between a user-defined deployment name and its URL. This allows users to refer to deployments by a short name instead of the full URL. Importantly, the cache explicitly scrubs any `api_key` entries from older releases to prevent sensitive information from being stored [agilerl-arena/agilerl/arena/inference/cache.py:93-95](). The `normalized_deployment_name` [agilerl-arena/agilerl/arena/inference/cache.py:24-32]() function ensures consistent naming for cache keys.

### Active Agent Selection

The `ActiveAgentSelection` [agilerl-arena/agilerl/arena/inference/cache.py:103-117]() dataclass represents the default deployment chosen by the user for CLI commands that don't explicitly specify a deployment. `save_active_agent` [agilerl-arena/agilerl/arena/inference/cache.py:178-201]() and `load_active_agent` [agilerl-arena/agilerl/arena/inference/cache.py:203-207]() handle the persistence and retrieval of this selection.

### Chat Session Management

For LLM deployments, the system supports managing chat sessions. `save_active_session` [agilerl-arena/agilerl/arena/inference/cache.py:120-137]() stores the ID of the active session for a given deployment, allowing subsequent `generate` calls to continue the conversation. `load_active_session` [agilerl-arena/agilerl/arena/inference/cache.py:140-156]() retrieves this ID, and `clear_active_session` [agilerl-arena/agilerl/arena/inference/cache.py:159-175]() removes it, effectively starting a new conversation. Sessions are stored per deployment, as an ID from one deployment is not meaningful to another [agilerl-arena/agilerl/arena/inference/cache.py:123-125]().

Sources:
* [agilerl-arena/agilerl/arena/inference/cache.py:24-32]()
* [agilerl-arena/agilerl/arena/inference/cache.py:53-76]()
* [agilerl-arena/agilerl/arena/inference/cache.py:78-100]()
* [agilerl-arena/agilerl/arena/inference/cache.py:93-95]()
* [agilerl-arena/agilerl/arena/inference/cache.py:103-117]()
* [agilerl-arena/agilerl/arena/inference/cache.py:120-137]()
* [agilerl-arena/agilerl/arena/inference/cache.py:123-125]()
* [agilerl-arena/agilerl/arena/inference/cache.py:140-156]()
* [agilerl-arena/agilerl/arena/inference/cache.py:159-175]()
* [agilerl-arena/agilerl/arena/inference/cache.py:178-201]()
* [agilerl-arena/agilerl/arena/inference/cache.py:203-207]()

### On-Premise Support

The `agilerl-arena` package is designed to be distributed independently from the core `agilerl` library [agilerl-arena/README.md:20-20](). This modularity, combined with the ability to specify arbitrary deployment URLs, inherently supports on-premise deployments. Users can deploy their AgileRL agents to their own infrastructure and then configure the `Agent` client with the appropriate endpoint URL. The caching mechanisms for deployment bindings further streamline interaction with these custom deployments.

Sources:
* [agilerl-arena/README.md:20-20]()

---

# Page: Configuration and Benchmarking

# Configuration and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/training/cqn.yaml](configs/training/cqn.yaml)
- [configs/training/multi_input.yaml](configs/training/multi_input.yaml)
- [configs/training/td3.yaml](configs/training/td3.yaml)

</details>



This document covers AgileRL's configuration system and benchmarking framework. The configuration system uses YAML files to define hyperparameters, network architectures, and training settings with support for evolutionary optimization bounds. The benchmarking framework provides comprehensive scripts for evaluating different RL paradigms including on-policy, off-policy, offline, multi-agent, and contextual bandit algorithms.

For information about the actual training implementations, see [LLM Post-Training](#3). For details about the evolutionary optimization process, see [Training Framework](#4).

## Configuration Architecture

AgileRL's configuration system is built around YAML files that define three main sections: initialization hyperparameters (`INIT_HP`), mutation parameters (`MUTATION_PARAMS`), and network configurations (`NET_CONFIG`). The system integrates with the evolutionary optimization framework through the `HyperparameterConfig` and `RLParameter` classes.

```mermaid
graph TB
    subgraph "Configuration Files"
        YAML["YAML Config Files"]
        AlgorithmConfig["algorithm:"]
        EnvironmentConfig["environment:"]
        MutationConfig["mutation:"]
        NetworkConfig["network:"]
        ReplayBufferConfig["replay_buffer:"]
        SelectionStrategyConfig["selection_strategy:"]
        TrainingConfig["training:"]
    end
    
    subgraph "Configuration Classes"
        HP_CONFIG["HyperparameterConfig"]
        RL_PARAM["RLParameter"]
        REGISTRY["Algorithm Registry"]
    end
    
    subgraph "Evolutionary System"
        MUTATIONS["Mutations Class"]
        TOURNAMENT["TournamentSelection"]
        POPULATION["create_population"]
    end
    
    subgraph "Training Integration"
        TRAIN_FUNCS["Training Functions"]
        AGENTS["Agent Population"]
        BENCHMARKS["Benchmark Scripts"]
    end
    
    YAML --> AlgorithmConfig
    YAML --> EnvironmentConfig
    YAML --> MutationConfig
    YAML --> NetworkConfig
    YAML --> ReplayBufferConfig
    YAML --> SelectionStrategyConfig
    YAML --> TrainingConfig
    
    AlgorithmConfig --> HP_CONFIG
    MutationConfig --> MUTATIONS
    MutationConfig --> RL_PARAM
    NetworkConfig --> POPULATION
    
    HP_CONFIG --> RL_PARAM
    RL_PARAM --> MUTATIONS
    
    MUTATIONS --> TOURNAMENT
    TOURNAMENT --> POPULATION
    POPULATION --> AGENTS
    AGENTS --> TRAIN_FUNCS
    TRAIN_FUNCS --> BENCHMARKS
    
    REGISTRY --> POPULATION
```

Sources: [configs/training/td3.yaml:1-76](), [configs/training/cqn.yaml:1-59](), [configs/training/multi_input.yaml:1-73]()

## Benchmarking Framework Architecture

The benchmarking framework consists of specialized scripts for each RL paradigm, all following a consistent pattern of configuration loading, environment setup, population creation, and training execution. The framework supports both single-node and distributed training configurations.

```mermaid
graph TB
    subgraph "Benchmarking Scripts"
        BANDITS["benchmarking_bandits.py"]
        ON_POLICY["benchmarking_on_policy.py"]
        OFF_POLICY["benchmarking_off_policy.py"]
        OFFLINE["benchmarking_offline.py"]
        MULTI_AGENT["benchmarking_multi_agent.py"]
        MAKE_EVO["make_evolvable_benchmarking.py"]
    end
    
    subgraph "Distributed Variants"
        OFF_DIST["benchmarking_off_policy_distributed.py"]
        OFFLINE_DIST["benchmarking_offline_distributed.py"]
        ACCELERATOR["Accelerator"]
    end
    
    subgraph "Common Components"
        YAML_LOADER["yaml.safe_load"]
        ENV_SETUP["Environment Setup"]
        POP_CREATE["create_population"]
        TRAIN_EXEC["Training Execution"]
    end
    
    subgraph "Training Functions"
        TRAIN_BANDITS["train_bandits"]
        TRAIN_ON["train_on_policy"]
        TRAIN_OFF["train_off_policy"]
        TRAIN_OFFLINE["train_offline"]
        TRAIN_MA["train_multi_agent_off_policy"]
    end
    
    BANDITS --> YAML_LOADER
    ON_POLICY --> YAML_LOADER
    OFF_POLICY --> YAML_LOADER
    OFFLINE --> YAML_LOADER
    MAKE_EVO --> YAML_LOADER
    
    OFF_DIST --> ACCELERATOR
    OFFLINE_DIST --> ACCELERATOR
    
    YAML_LOADER --> ENV_SETUP
    ENV_SETUP --> POP_CREATE
    POP_CREATE --> TRAIN_EXEC
    
    TRAIN_EXEC --> TRAIN_BANDITS
    TRAIN_EXEC --> TRAIN_ON
    TRAIN_EXEC --> TRAIN_OFF
    TRAIN_EXEC --> TRAIN_OFFLINE
    TRAIN_EXEC --> TRAIN_MA
    
    ACCELERATOR --> TRAIN_OFF
    ACCELERATOR --> TRAIN_OFFLINE
```

Sources: [benchmarking/benchmarking_bandits.py:23-138](), [benchmarking/benchmarking_on_policy.py:24-143](), [benchmarking/benchmarking_off_policy_distributed.py:22-104]()

## Configuration Structure

AgileRL's configuration system uses YAML files to define various aspects of a training run. These files are typically found in the `configs/training/` directory and are structured into several top-level keys, each corresponding to a specific component or set of parameters. For details on the specific YAML layouts for different RL paradigms, see [Configuration System](#9.1).

### `algorithm` Section

The `algorithm` section defines algorithm-specific hyperparameters such as learning rates, batch sizes, and discount factors. These parameters are directly used by the chosen RL algorithm.

```yaml
algorithm:
    name: TD3
    batch_size: 128
    lr_actor: 0.0001
    lr_critic: 0.001
    learn_step: 1
    gamma: 0.99
    tau: 0.005
    policy_freq: 2
    O_U_noise: true
    expl_noise: 0.1
    mean_noise: 0.0
    theta: 0.15
    dt: 0.01
    share_encoders: true
```

Sources: [configs/training/td3.yaml:2-17](), [configs/training/cqn.yaml:2-9](), [configs/training/multi_input.yaml:2-16]()

### `environment` Section

The `environment` section specifies the environment to be used for training, including its name and the number of parallel instances. For offline RL, it can also include dataset identifiers.

```yaml
environment:
    name: LunarLanderContinuous-v3
    num_envs: 16
    # minari_dataset_id: cartpole/random-v0 # Example for offline RL
```

Sources: [configs/training/td3.yaml:19-20](), [configs/training/cqn.yaml:12-14](), [configs/training/multi_input.yaml:19-20]()

### `mutation` Section

The `mutation` section defines parameters for the evolutionary hyperparameter optimization process. This includes probabilities for different mutation types (e.g., architectural, parameter, RL hyperparameter mutations) and the bounds for RL hyperparameters that can be mutated.

```yaml
mutation:
    mutation_sd: 0.1
    rand_seed: 42
    probabilities:
        no_mut: 0.4
        arch_mut: 0.2
        new_layer: 0.2
        params_mut: 0.2
        act_mut: 0.0
        rl_hp_mut: 0.2
    rl_hp_selection:
        lr_actor:
            min: 0.0001
            max: 0.01
        lr_critic:
            min: 0.0001
            max: 0.01
        batch_size:
            min: 8
            max: 512
        learn_step:
            min: 1
            max: 16
```

Sources: [configs/training/td3.yaml:21-44](), [configs/training/cqn.yaml:15-34](), [configs/training/multi_input.yaml:21-38]()

### `network` Section

The `network` section describes the architecture of the neural networks used by the agents. This includes the latent dimension and configurations for encoders and heads, often with bounds for evolutionary architecture search.

```yaml
network:
    latent_dim: 64
    encoder_config:
        hidden_size:
            - 64
        min_mlp_nodes: 64
        max_mlp_nodes: 500
    head_config:
        hidden_size:
            - 64
        min_hidden_layers: 1
        max_hidden_layers: 2
        min_mlp_nodes: 64
        max_mlp_nodes: 500
```

Sources: [configs/training/td3.yaml:45-61](), [configs/training/cqn.yaml:36-43](), [configs/training/multi_input.yaml:42-61]()

### `replay_buffer` Section

The `replay_buffer` section specifies parameters for the agent's experience replay buffer, primarily its maximum size.

```yaml
replay_buffer:
    max_size: 100_000
```

Sources: [configs/training/td3.yaml:63-64](), [configs/training/cqn.yaml:45-46]()

### `selection_strategy` Section

The `selection_strategy` section configures the evolutionary selection process, such as the tournament size and whether elitism is applied.

```yaml
selection_strategy:
    tournament_size: 2
    elitism: true
```

Sources: [configs/training/td3.yaml:66-68](), [configs/training/cqn.yaml:48-50](), [configs/training/multi_input.yaml:63-65]()

### `training` Section

The `training` section defines overall training parameters, including the maximum number of steps, target score for early stopping, population size for evolution, and evaluation frequency.

```yaml
training:
    max_steps: 1_000_000
    target_score: 200.0
    pop_size: 4
    evo_steps: 10_000
    eval_steps:
    eval_loop: 1
    learning_delay: 1000
```

Sources: [configs/training/td3.yaml:69-76](), [configs/training/cqn.yaml:52-59](), [configs/training/multi_input.yaml:67-73]()

## Hyperparameter Configuration Classes

### HyperparameterConfig

The `HyperparameterConfig` class defines the structure for evolvable hyperparameters, specifying which parameters can be mutated and their bounds. Each hyperparameter is defined as an `RLParameter` with minimum and maximum values.

```python
hp_config = HyperparameterConfig(
    lr=RLParameter(min=MUTATION_PARAMS["MIN_LR"], max=MUTATION_PARAMS["MAX_LR"]),
    batch_size=RLParameter(
        min=MUTATION_PARAMS["MIN_BATCH_SIZE"],
        max=MUTATION_PARAMS["MAX_BATCH_SIZE"],
        dtype=int,
    ),
    learn_step=RLParameter(
        min=MUTATION_PARAMS["MIN_LEARN_STEP"],
        max=MUTATION_PARAMS["MAX_LEARN_STEP"],
        dtype=int,
    ),
)
```

Sources: [benchmarking/benchmarking_on_policy.py:78-94](), [benchmarking/benchmarking_bandits.py:73-87]()

### RLParameter

The `RLParameter` class defines individual hyperparameters with their bounds, data types, and optional scaling factors. Parameters can specify growth and shrink factors for evolutionary mutations.

```python
learn_step=RLParameter(
    min=MUTATION_PARAMS["MIN_LEARN_STEP"],
    max=MUTATION_PARAMS["MAX_LEARN_STEP"],
    dtype=int,
    grow_factor=1.5,
    shrink_factor=0.75,
)
```

Sources: [benchmarking/benchmarking_bandits.py:80-86]()

## Benchmarking Script Patterns

### Standard Benchmarking Flow

All benchmarking scripts follow a consistent pattern for setup, execution, and evaluation. The `main()` function in each script implements this standardized flow.

```mermaid
flowchart TD
    START["Script Start"] --> LOAD_CONFIG["Load YAML Configuration"]
    LOAD_CONFIG --> DEVICE_SETUP["Device Setup (CPU/CUDA)"]
    DEVICE_SETUP --> ENV_CREATE["Environment Creation"]
    ENV_CREATE --> SPACE_CONFIG["Observation/Action Space Configuration"]
    SPACE_CONFIG --> COMPONENT_SETUP["Component Setup"]
    
    subgraph "Component Setup"
        MEMORY["Memory/ReplayBuffer"]
        TOURNAMENT["TournamentSelection"]
        MUTATIONS["Mutations"]
        NETWORKS["Network Creation"]
    end
    
    COMPONENT_SETUP --> POP_CREATE["create_population"]
    POP_CREATE --> TRAINING["Training Execution"]
    TRAINING --> RESULTS["Print Results"]
    RESULTS --> CLEANUP["Cleanup Resources"]
    CLEANUP --> END["Script End"]
```

Sources: [benchmarking/benchmarking_on_policy.py:24-143](), [benchmarking/benchmarking_bandits.py:23-138]()

### Environment Setup Patterns

The benchmarking scripts handle different environment types through consistent setup patterns. Each script adapts to its specific environment requirements while maintaining the same interface.

| Environment Type | Setup Pattern | Key Components |
|------------------|---------------|----------------|
| Standard Gym | `make_vect_envs()` | Vectorized environments, observation space handling |
| Atari | `AtariPreprocessing`, `ClipReward` | Frame stacking, reward clipping |
| Multi-Agent | `pettingzoo` environments | Agent coordination, shared observation/action spaces |
| Bandit | `BanditEnv` wrapper | Context-action mapping, reward structure |

Sources: [benchmarking/benchmarking_on_policy.py:29-34](), [make_evolvable_benchmarking.py:42-45](), [benchmarking/benchmarking_bandits.py:36-37]()

## Distributed Training Configuration

### Accelerator Integration

Distributed benchmarking scripts use HuggingFace Accelerate for multi-GPU and multi-node training. The `Accelerator` class handles device management and process synchronization.

```python
accelerator = Accelerator()
accelerator.wait_for_for_everyone()
if accelerator.is_main_process:
    print("============ AgileRL Distributed ============")
accelerator.wait_for_for_everyone()
```

The accelerator is passed to key components including `Mutations`, `create_population`, and training functions to enable distributed execution.

Sources: [benchmarking/benchmarking_off_policy_distributed.py:23-28](), [benchmarking/benchmarking_offline_distributed.py:23-28]()

### Distributed Component Configuration

Components in distributed training are configured to work with the accelerator device and synchronization mechanisms. The replay buffer, mutations, and agent population all receive the accelerator instance.

```python
memory = ReplayBuffer(INIT_HP["MEMORY_SIZE"], device=accelerator.device)
mutations = Mutations(
    # ... other parameters ...
    accelerator=accelerator,
)
agent_pop = create_population(
    # ... other parameters ...
    accelerator=accelerator,
)
```

Sources: [benchmarking/benchmarking_off_policy_distributed.py:37-64](), [benchmarking/benchmarking_offline_distributed.py:39-71]()

## MakeEvolvable Benchmarking

### Custom Network Integration

The `make_evolvable_benchmarking.py` script demonstrates how to integrate custom PyTorch networks with AgileRL's evolutionary system using the `MakeEvolvable` wrapper. This approach allows users to evolve arbitrary network architectures.

```python
network_actor = BasicNetActor(state_dims[0], [64, 64], action_dims)
actor = MakeEvolvable(
    network_actor,
    input_tensor=torch.ones(state_dims[0]),
    device=device,
)
```

Sources: [make_evolvable_benchmarking.py:101-108]()

### Multi-Paradigm Support

The MakeEvolvable benchmarking script supports multiple RL paradigms and environment types within a single script, demonstrating the flexibility of the wrapper approach.

```mermaid
graph TB
    subgraph "Algorithm Support"
        DQN_ALGO["DQN"]
        PPO_ALGO["PPO"]
        DDPG_ALGO["DDPG"]
        TD3_ALGO["TD3"]
        MADDPG_ALGO["MADDPG"]
        MATD3_ALGO["MATD3"]
    end
    
    subgraph "Environment Types"
        STANDARD["Standard Gym"]
        ATARI["Atari Games"]
        MULTI_AGENT["Multi-Agent"]
    end
    
    subgraph "Network Types"
        BASIC_NET["BasicNetActor/Critic"]
        CNN_NET["SimpleCNNActor/Critic"]
        SOFTMAX_NET["SoftmaxActor"]
        EVOLVABLE_MLP["EvolvableMLP"]
    end
    
    DQN_ALGO --> STANDARD
    DQN_ALGO --> ATARI
    PPO_ALGO --> STANDARD
    PPO_ALGO --> ATARI
    DDPG_ALGO --> STANDARD
    TD3_ALGO --> STANDARD
    MADDPG_ALGO --> MULTI_AGENT
    MATD3_ALGO --> MULTI_AGENT
    
    STANDARD --> BASIC_NET
    STANDARD --> EVOLVABLE_MLP
    ATARI --> CNN_NET
    MULTI_AGENT --> SOFTMAX_NET
```

Sources: [make_evolvable_benchmarking.py:356-489]()

## Configuration Loading and Validation

### YAML Loading Pattern

All benchmarking scripts use a consistent pattern for loading and validating YAML configurations. The configuration is loaded using `yaml.safe_load()` and unpacked into the required sections.

```python
if __name__ == "__main__":
    with open("configs/training/ppo/ppo.yaml") as file:
        ppo_config = yaml.safe_load(file)
    INIT_HP = ppo_config["INIT_HP"]
    MUTATION_PARAMS = ppo_config["MUTATION_PARAMS"]
    NET_CONFIG = ppo_config["NET_CONFIG"]
    main(INIT_HP, MUTATION_PARAMS, NET_CONFIG, use_net=False)
```

Sources: [benchmarking/benchmarking_on_policy.py:136-143](), [benchmarking/benchmarking_bandits.py:131-138]()

### Parameter Validation

The benchmarking scripts include parameter validation and default value handling for optional parameters. This ensures robust execution across different configuration variations.

```python
eps_start=INIT_HP["EPS_START"] if "EPS_START" in INIT_HP else 1.0,
eps_end=INIT_HP["EPS_END"] if "EPS_END" in INIT_HP else 0.01,
eps_decay=INIT_HP["EPS_DECAY"] if "EPS_DECAY" in INIT_HP else 0.999,
```

Sources: [make_evolvable_benchmarking.py:338-340](), [benchmarking/benchmarking_off_policy_distributed.py:81-83]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/networks/distributions.py](agilerl/networks/distributions.py)
- [configs/training/cqn.yaml](configs/training/cqn.yaml)
- [configs/training/llm_finetuning/grpo_env.yaml](configs/training/llm_finetuning/grpo_env.yaml)
- [configs/training/llm_finetuning/reinforce_quant_bench.yaml](configs/training/llm_finetuning/reinforce_quant_bench.yaml)
- [configs/training/multi_input.yaml](configs/training/multi_input.yaml)
- [configs/training/ppo/ppo.yaml](configs/training/ppo/ppo.yaml)
- [configs/training/td3.yaml](configs/training/td3.yaml)
- [docs/tutorials/llm_finetuning/remote_env_server.rst](docs/tutorials/llm_finetuning/remote_env_server.rst)

</details>



## Purpose and Scope

The Configuration System in AgileRL provides a YAML-based approach for defining algorithm hyperparameters, evolutionary mutation settings, and neural network architectures. This system enables users to specify complete experimental setups declaratively, supporting reproducible research and easy parameter sweeps across different algorithms and environments.

For information about the evolutionary optimization process itself, see [Evolutionary Hyperparameter Optimization](#5). For details about specific mutation operators, see [Mutation System](#5.1). For training orchestration, see [Training Framework](#4).

## Configuration File Structure

AgileRL configurations are organized into YAML files with several top-level sections that control different aspects of the training and evolution process:

| Section | Purpose | Key Components |
|---------|---------|----------------|
| `algorithm` | Algorithm-specific hyperparameters | Algorithm name, learning rates, batch size, discount factor, exploration parameters |
| `environment` | Environment setup | Environment name, number of parallel environments, dataset IDs |
| `mutation` | Evolutionary mutation probabilities and constraints | Mutation type probabilities, hyperparameter bounds, random seeds |
| `network` | Neural network architecture specifications | Latent dimensions, encoder/head configurations, LoRA settings for LLMs |
| `replay_buffer` | Replay buffer configuration (for off-policy RL) | Maximum size |
| `selection_strategy` | Evolutionary selection strategy parameters | Tournament size, elitism flag |
| `training` | General training and evolution parameters | Maximum steps, target score, population size, evaluation frequency |

### Example Configuration (`td3.yaml`)

Below is an example of a configuration file for a TD3 agent training on `LunarLanderContinuous-v3`.

```yaml
---
algorithm:
    name: TD3
    batch_size: 128
    lr_actor: 0.0001
    lr_critic: 0.001
    learn_step: 1
    gamma: 0.99
    tau: 0.005
    policy_freq: 2
    O_U_noise: true
    expl_noise: 0.1
    mean_noise: 0.0
    theta: 0.15
    dt: 0.01
    share_encoders: true

environment:
    name: LunarLanderContinuous-v3
    num_envs: 16
mutation:
    mutation_sd: 0.1
    rand_seed: 42
    probabilities:
        no_mut: 0.4
        arch_mut: 0.2
        new_layer: 0.2
        params_mut: 0.2
        act_mut: 0.0
        rl_hp_mut: 0.2
    rl_hp_selection:
        lr_actor:
            min: 0.0001
            max: 0.01
        lr_critic:
            min: 0.0001
            max: 0.01
        batch_size:
            min: 8
            max: 512
        learn_step:
            min: 1
            max: 16

network:
    latent_dim: 64

    encoder_config:
        hidden_size:
            - 64
        min_mlp_nodes: 64
        max_mlp_nodes: 500

    head_config:
        hidden_size:
            - 64
        min_hidden_layers: 1
        max_hidden_layers: 2
        min_mlp_nodes: 64
        max_mlp_nodes: 500

replay_buffer:
    max_size: 100_000

selection_strategy:
    tournament_size: 2
    elitism: true

training:
    max_steps: 1_000_000
    target_score: 200.0
    pop_size: 4
    evo_steps: 10_000
    eval_steps:
    eval_loop: 1
    learning_delay: 1000
```
Sources: [configs/training/td3.yaml:1-76]()

### `algorithm` Configuration

The `algorithm` section defines algorithm-specific hyperparameters. These vary significantly between different RL algorithms.

```mermaid
graph TD
    subgraph "algorithm Configuration Keys"
        ALGO_NAME["name<br/>Algorithm Name (e.g., TD3, PPO, CQN, LLMREINFORCE)"]
        BATCH_SIZE["batch_size<br/>Training batch size"]
        LR_ACTOR["lr_actor<br/>Actor learning rate (for actor-critic)"]
        LR_CRITIC["lr_critic<br/>Critic learning rate (for actor-critic)"]
        LR["lr<br/>Learning rate (for single-network algos)"]
        GAMMA["gamma<br/>Discount factor"]
        TAU["tau<br/>Target network update rate"]
        POLICY_FREQ["policy_freq<br/>Policy update frequency (TD3)"]
        O_U_NOISE["O_U_noise<br/>Ornstein-Uhlenbeck noise (TD3)"]
        EXPL_NOISE["expl_noise<br/>Exploration noise (TD3)"]
        SHARE_ENCODERS["share_encoders<br/>Share encoders between actor/critic"]
        DOUBLE["double<br/>Double Q-learning (DQN, CQN)"]
        GAE_LAMBDA["gae_lambda<br/>GAE lambda (PPO)"]
        CLIP_COEF["clip_coef<br/>PPO clip coefficient"]
        ENT_COEF["ent_coef<br/>Entropy coefficient (PPO)"]
        VF_COEF["vf_coef<br/>Value function coefficient (PPO)"]
        MAX_GRAD_NORM["max_grad_norm<br/>Gradient clipping norm"]
        UPDATE_EPOCHS["update_epochs<br/>Number of update epochs (PPO)"]
        TEMP["temperature<br/>Sampling temperature (LLM)"]
        IS_LEVEL["importance_sampling_level<br/>IS level (LLM)"]
        MAX_OUTPUT_TOKENS["max_output_tokens<br/>Max tokens (LLM)"]
        LORA_TARGET_SCOPE["lora_target_scope<br/>LoRA target scope (LLM)"]
        QUANTIZATION["quantization<br/>Quantization type (LLM)"]
        VLLM_CONFIG["vllm_config<br/>vLLM specific settings"]
    end

    ALGO_NAME
    BATCH_SIZE
    LR_ACTOR
    LR_CRITIC
    LR
    GAMMA
    TAU
    POLICY_FREQ
    O_U_NOISE
    EXPL_NOISE
    SHARE_ENCODERS
    DOUBLE
    GAE_LAMBDA
    CLIP_COEF
    ENT_COEF
    VF_COEF
    MAX_GRAD_NORM
    UPDATE_EPOCHS
    TEMP
    IS_LEVEL
    MAX_OUTPUT_TOKENS
    LORA_TARGET_SCOPE
    QUANTIZATION
    VLLM_CONFIG
```
Sources: [configs/training/td3.yaml:3-16](), [configs/training/cqn.yaml:3-9](), [configs/training/multi_input.yaml:3-15](), [configs/training/ppo/ppo.yaml:3-15](), [configs/training/llm_finetuning/reinforce_quant_bench.yaml:11-30](), [configs/training/llm_finetuning/grpo_env.yaml:3-16]()

### `environment` Configuration

The `environment` section specifies the environment to be used for training and evaluation.

```mermaid
graph TD
    subgraph "environment Configuration Keys"
        ENV_NAME["name<br/>Environment name (e.g., LunarLanderContinuous-v3, CartPole-v1)"]
        NUM_ENVS["num_envs<br/>Number of parallel environments"]
        MINARI_DATASET_ID["minari_dataset_id<br/>Minari dataset ID (for offline RL)"]
        ENV_TYPE["env_type<br/>Environment type (e.g., rollout for LLM)"]
        FACTORY["factory<br/>Environment factory (for LLM)"]
        ENTRYPOINT["entrypoint<br/>Environment entrypoint (for LLM)"]
        MAX_TURNS["max_turns<br/>Max turns (for LLM)"]
        MAX_REWARD["max_reward<br/>Max reward (for LLM)"]
    end

    ENV_NAME
    NUM_ENVS
    MINARI_DATASET_ID
    ENV_TYPE
    FACTORY
    ENTRYPOINT
    MAX_TURNS
    MAX_REWARD
```
Sources: [configs/training/td3.yaml:19-20](), [configs/training/cqn.yaml:12-14](), [configs/training/multi_input.yaml:19-20](), [configs/training/ppo/ppo.yaml:19-20](), [configs/training/llm_finetuning/reinforce_quant_bench.yaml:33-38](), [configs/training/llm_finetuning/grpo_env.yaml:18-23]()

### `mutation` Configuration

The `mutation` section defines parameters for the evolutionary mutation process.

```mermaid
graph TD
    subgraph "mutation Configuration Keys"
        MUTATION_SD["mutation_sd<br/>Mutation standard deviation"]
        RAND_SEED["rand_seed<br/>Random seed for mutation"]
        PROBABILITIES["probabilities<br/>Mutation type probabilities"]
        RL_HP_SELECTION["rl_hp_selection<br/>RL hyperparameter selection bounds"]
    end

    subgraph "Mutation Probabilities"
        NO_MUT["no_mut<br/>No mutation probability"]
        ARCH_MUT["arch_mut<br/>Architecture mutation probability"]
        NEW_LAYER["new_layer<br/>New layer mutation probability"]
        PARAMS_MUT["params_mut<br/>Parameter mutation probability"]
        ACT_MUT["act_mut<br/>Activation mutation probability"]
        RL_HP_MUT["rl_hp_mut<br/>RL hyperparameter mutation probability"]
    end

    subgraph "RL Hyperparameter Selection"
        LR_ACTOR_BOUNDS["lr_actor<br/>Min/max for actor LR"]
        LR_CRITIC_BOUNDS["lr_critic<br/>Min/max for critic LR"]
        LR_BOUNDS["lr<br/>Min/max for LR"]
        BATCH_SIZE_BOUNDS["batch_size<br/>Min/max for batch size"]
        LEARN_STEP_BOUNDS["learn_step<br/>Min/max for learn step"]
        ENT_COEF_BOUNDS["ent_coef<br/>Min/max for entropy coefficient"]
        UPDATE_EPOCHS_BOUNDS["update_epochs<br/>Min/max for update epochs"]
        BETA_BOUNDS["beta<br/>Min/max for beta (LLM)"]
    end

    MUTATION_SD
    RAND_SEED
    PROBABILITIES --> NO_MUT
    PROBABILITIES --> ARCH_MUT
    PROBABILITIES --> NEW_LAYER
    PROBABILITIES --> PARAMS_MUT
    PROBABILITIES --> ACT_MUT
    PROBABILITIES --> RL_HP_MUT
    RL_HP_SELECTION --> LR_ACTOR_BOUNDS
    RL_HP_SELECTION --> LR_CRITIC_BOUNDS
    RL_HP_SELECTION --> LR_BOUNDS
    RL_HP_SELECTION --> BATCH_SIZE_BOUNDS
    RL_HP_SELECTION --> LEARN_STEP_BOUNDS
    RL_HP_SELECTION --> ENT_COEF_BOUNDS
    RL_HP_SELECTION --> UPDATE_EPOCHS_BOUNDS
    RL_HP_SELECTION --> BETA_BOUNDS
```
Sources: [configs/training/td3.yaml:22-44](), [configs/training/cqn.yaml:15-34](), [configs/training/multi_input.yaml:21-41](), [configs/training/ppo/ppo.yaml:21-46](), [configs/training/llm_finetuning/reinforce_quant_bench.yaml:50-67]()

### `network` Configuration

The `network` section defines the neural network architecture and its evolutionary constraints. For LLM fine-tuning, it also includes pretrained model paths and LoRA configurations.

```mermaid
graph TD
    subgraph "network Configuration Keys"
        LATENT_DIM["latent_dim<br/>Latent dimension size"]
        ENCODER_CONFIG["encoder_config<br/>Encoder architecture configuration"]
        HEAD_CONFIG["head_config<br/>Head architecture configuration"]
        PRETRAINED_MODEL["pretrained_model_name_or_path<br/>Pretrained LLM model path"]
        MAX_CONTEXT_LENGTH["max_context_length<br/>Max context length (LLM)"]
        LORA_CONFIG["lora_config<br/>LoRA configuration (LLM)"]
    end

    subgraph "Encoder/Head Config Details"
        HIDDEN_SIZE["hidden_size<br/>List of layer dimensions"]
        ACTIVATION["activation<br/>Activation function"]
        MIN_MLP_NODES["min_mlp_nodes<br/>Minimum MLP nodes for mutation"]
        MAX_MLP_NODES["max_mlp_nodes<br/>Maximum MLP nodes for mutation"]
        MIN_HIDDEN_LAYERS["min_hidden_layers<br/>Minimum hidden layers for mutation"]
        MAX_HIDDEN_LAYERS["max_hidden_layers<br/>Maximum hidden layers for mutation"]
        LAYER_NORM["layer_norm<br/>Apply layer normalization"]
        OUTPUT_VANISH["output_vanish<br/>Output vanishing (PPO head)"]
    end

    subgraph "LoRA Config Details"
        LORA_R["lora_r<br/>LoRA rank"]
        LORA_ALPHA["lora_alpha<br/>LoRA alpha"]
        TARGET_MODULES["target_modules<br/>Modules to apply LoRA to"]
        LORA_DROPOUT["lora_dropout<br/>LoRA dropout"]
        TASK_TYPE["task_type<br/>LoRA task type"]
    end

    LATENT_DIM
    ENCODER_CONFIG --> HIDDEN_SIZE
    ENCODER_CONFIG --> ACTIVATION
    ENCODER_CONFIG --> MIN_MLP_NODES
    ENCODER_CONFIG --> MAX_MLP_NODES
    ENCODER_CONFIG --> LAYER_NORM
    HEAD_CONFIG --> HIDDEN_SIZE
    HEAD_CONFIG --> ACTIVATION
    HEAD_CONFIG --> MIN_HIDDEN_LAYERS
    HEAD_CONFIG --> MAX_HIDDEN_LAYERS
    HEAD_CONFIG --> MIN_MLP_NODES
    HEAD_CONFIG --> MAX_MLP_NODES
    HEAD_CONFIG --> LAYER_NORM
    HEAD_CONFIG --> OUTPUT_VANISH
    PRETRAINED_MODEL
    MAX_CONTEXT_LENGTH
    LORA_CONFIG --> LORA_R
    LORA_CONFIG --> LORA_ALPHA
    LORA_CONFIG --> TARGET_MODULES
    LORA_CONFIG --> LORA_DROPOUT
    LORA_CONFIG --> TASK_TYPE
```
Sources: [configs/training/td3.yaml:46-61](), [configs/training/cqn.yaml:36-44](), [configs/training/multi_input.yaml:42-61](), [configs/training/ppo/ppo.yaml:48-68](), [configs/training/llm_finetuning/reinforce_quant_bench.yaml:69-83](), [configs/training/llm_finetuning/grpo_env.yaml:30-42]()

### `replay_buffer` Configuration

The `replay_buffer` section specifies parameters for the experience replay buffer, primarily used in off-policy algorithms.

```mermaid
graph TD
    subgraph "replay_buffer Configuration Keys"
        MAX_SIZE["max_size<br/>Maximum size of the replay buffer"]
    end

    MAX_SIZE
```
Sources: [configs/training/td3.yaml:63-64](), [configs/training/cqn.yaml:45-46]()

### `selection_strategy` Configuration

The `selection_strategy` section defines parameters for the evolutionary selection process.

```mermaid
graph TD
    subgraph "selection_strategy Configuration Keys"
        TOURNAMENT_SIZE["tournament_size<br/>Size of the tournament for selection"]
        ELITISM["elitism<br/>Whether to use elitism"]
    end

    TOURNAMENT_SIZE
    ELITISM
```
Sources: [configs/training/td3.yaml:66-68](), [configs/training/cqn.yaml:48-50](), [configs/training/multi_input.yaml:63-65](), [configs/training/ppo/ppo.yaml:69-71](), [configs/training/llm_finetuning/reinforce_quant_bench.yaml:46-48](), [configs/training/llm_finetuning/grpo_env.yaml:25-27]()

### `training` Configuration

The `training` section contains general parameters for the overall training and evolution loop.

```mermaid
graph TD
    subgraph "training Configuration Keys"
        MAX_STEPS["max_steps<br/>Maximum total training steps"]
        TARGET_SCORE["target_score<br/>Target score for early stopping"]
        POP_SIZE["pop_size<br/>Population size for evolution"]
        EVO_STEPS["evo_steps<br/>Steps between evolutionary cycles"]
        EVAL_STEPS["eval_steps<br/>Number of steps for evaluation"]
        EVAL_LOOP["eval_loop<br/>Evaluation loop frequency"]
        LEARNING_DELAY["learning_delay<br/>Initial steps before learning starts"]
        EVALUATION_INTERVAL["evaluation_interval<br/>Interval for evaluation (LLM)"]
    end

    MAX_STEPS
    TARGET_SCORE
    POP_SIZE
    EVO_STEPS
    EVAL_STEPS
    EVAL_LOOP
    LEARNING_DELAY
    EVALUATION_INTERVAL
```
Sources: [configs/training/td3.yaml:70-76](), [configs/training/cqn.yaml:52-59](), [configs/training/multi_input.yaml:68-73](), [configs/training/ppo/ppo.yaml:74-79](), [configs/training/llm_finetuning/reinforce_quant_bench.yaml:40-45](), [configs/training/llm_finetuning/grpo_env.yaml:29-32]()

## Configuration to Code Entity Mapping

The configuration system integrates with AgileRL's core components through a structured mapping process. The YAML configuration is parsed and used to instantiate various Python objects that drive the training process.

```mermaid
graph TD
    subgraph "Configuration Processing Flow"
        YAML_FILE["YAML Configuration File<br/>(e.g., configs/training/td3.yaml)"]
        CONFIG_PARSER["Configuration Parser<br/>(e.g., `LocalTrainer` or `Trainer` reads YAML)"]
        VALIDATION["Parameter Validation<br/>(Pydantic models, type checks)"]
        INSTANTIATION["Component Instantiation<br/>(Creates Python objects)"]
    end

    subgraph "Code Entity Targets"
        ALGORITHM_CLASS["Algorithm Class<br/>(e.g., `TD3`, `PPO`, `CQN`, `LLMREINFORCE`)"]
        ENVIRONMENT_WRAPPER["Environment Wrapper<br/>(e.g., `GymnasiumWrapper`, `PettingZooWrapper`, `RolloutHarness`)"]
        REPLAY_BUFFER_CLASS["ReplayBuffer Class<br/>(e.g., `ReplayBuffer`, `MultiStepReplayBuffer`)"]
        SELECTION_STRATEGY_CLASS["Selection Strategy Class<br/>(e.g., `TournamentSelection`)"]
        POPULATION_MANAGER["Population Manager<br/>(e.g., `create_population` function)"]
        NETWORK_INSTANCES["EvolvableNetwork Instances<br/>(e.g., `EvolvableMLP`, `EvolvableCNN`)"]
        MUTATION_OPERATORS["Mutation Operators<br/>(e.g., `ArchitectureMutation`, `RLHyperparameterMutation`)"]
    end

    YAML_FILE --> CONFIG_PARSER
    CONFIG_PARSER --> VALIDATION
    VALIDATION --> INSTANTIATION

    INSTANTIATION --> ALGORITHM_CLASS
    INSTANTIATION --> ENVIRONMENT_WRAPPER
    INSTANTIATION --> REPLAY_BUFFER_CLASS
    INSTANTIATION --> SELECTION_STRATEGY_CLASS
    INSTANTIATION --> POPULATION_MANAGER
    INSTANTIATION --> NETWORK_INSTANCES
    INSTANTIATION --> MUTATION_OPERATORS

    ALGORITHM_CLASS -- "algorithm section" --> ALGORITHM_CLASS
    ENVIRONMENT_WRAPPER -- "environment section" --> ENVIRONMENT_WRAPPER
    REPLAY_BUFFER_CLASS -- "replay_buffer section" --> REPLAY_BUFFER_CLASS
    SELECTION_STRATEGY_CLASS -- "selection_strategy section" --> SELECTION_STRATEGY_CLASS
    POPULATION_MANAGER -- "training.pop_size" --> POPULATION_MANAGER
    NETWORK_INSTANCES -- "network section" --> NETWORK_INSTANCES
    MUTATION_OPERATORS -- "mutation section" --> MUTATION_OPERATORS
```
Sources: [configs/training/td3.yaml:1-76](), [docs/tutorials/llm_finetuning/remote_env_server.rst:56-57]()

## Integration with Training System

The configuration system serves as the primary interface between user specifications and AgileRL's training components.

### Algorithm Instantiation

Configuration keys from the `algorithm` section map directly to algorithm constructor parameters. For example, `TD3` uses `lr_actor`, `lr_critic`, `gamma`, `tau`, etc. [configs/training/td3.yaml:3-16](). `PPO` uses `lr`, `gae_lambda`, `clip_coef`, `ent_coef`, etc. [configs/training/ppo/ppo.yaml:3-15](). LLM algorithms like `LLMREINFORCE` have parameters like `temperature`, `importance_sampling_level`, and `vllm_config` [configs/training/llm_finetuning/reinforce_quant_bench.yaml:11-30]().

### Evolutionary Parameter Integration

Parameters from the `training`, `mutation`, and `selection_strategy` sections control the evolutionary optimization process.
- `training.pop_size` [configs/training/td3.yaml:72]() determines the number of agents in the population.
- `training.evo_steps` [configs/training/td3.yaml:73]() dictates how often evolutionary cycles occur.
- `selection_strategy.tournament_size` [configs/training/td3.yaml:66]() and `selection_strategy.elitism` [configs/training/td3.yaml:67]() configure the selection process.
- `mutation.probabilities` [configs/training/td3.yaml:24-30]() define the likelihood of different mutation types.
- `mutation.rl_hp_selection` [configs/training/td3.yaml:31-44]() specifies the bounds for hyperparameter mutations.

### Network Architecture Configuration

The `network` section defines constraints and initial parameters for evolvable networks.
- `network.latent_dim` [configs/training/td3.yaml:46]() sets the size of the latent space.
- `network.encoder_config` [configs/training/td3.yaml:48-53]() and `network.head_config` [configs/training/td3.yaml:55-61]() specify the structure of the encoder and head networks, including `hidden_size`, `min_mlp_nodes`, `max_mlp_nodes`, `min_hidden_layers`, and `max_hidden_layers`.
- For LLMs, `network.pretrained_model_name_or_path` [configs/training/llm_finetuning/reinforce_quant_bench.yaml:69]() and `network.lora_config` [configs/training/llm_finetuning/reinforce_quant_bench.yaml:71-83]() are crucial for loading and configuring the base model and LoRA adapters.

### Environment Configuration

The `environment` section configures the simulation environment.
- `environment.name` [configs/training/td3.yaml:19]() specifies the Gymnasium or PettingZoo environment.
- `environment.num_envs` [configs/training/td3.yaml:20]() sets up vectorized environments.
- For offline RL, `environment.minari_dataset_id` [configs/training/cqn.yaml:14]() points to a dataset.
- For LLM environments, `environment.env_type`, `environment.factory`, and `environment.entrypoint` [configs/training/llm_finetuning/grpo_env.yaml:19-21]() are used to resolve and instantiate the environment, potentially remotely via `RolloutHarness` and `OpenEnvServer` [docs/tutorials/llm_finetuning/remote_env_server.rst:7-8, 56-57]().

## Configuration Validation and Processing

The configuration system implements validation to ensure parameter consistency and algorithm compatibility.

### Parameter Bounds Validation

Mutation parameters include explicit bounds checking, defined within the `rl_hp_selection` sub-section of `mutation`. For example, `lr_actor` has `min` and `max` values [configs/training/td3.yaml:32-35](), as do `batch_size` [configs/training/td3.yaml:38-41]() and `learn_step` [configs/training/td3.yaml:41-44]().

### Algorithm-Specific Validation

Different algorithms require specific parameter sets. For instance, `TD3` requires `lr_actor` and `lr_critic` [configs/training/td3.yaml:5-6](), while `CQN` uses a single `lr` [configs/training/cqn.yaml:5](). The presence of `double: true` [configs/training/cqn.yaml:9]() indicates a Double Q-learning variant. PPO-specific parameters include `gae_lambda`, `clip_coef`, `ent_coef`, `vf_coef`, `max_grad_norm`, and `update_epochs` [configs/training/ppo/ppo.yaml:8-15]().

### Environment Compatibility

Configuration validation ensures environment and algorithm compatibility. For continuous action spaces, parameters like `action_std_init` [configs/training/ppo/ppo.yaml:9]() (for PPO) or `O_U_noise`, `expl_noise` [configs/training/td3.yaml:11-12]() (for TD3) are relevant. The `EvolvableDistribution` class handles the distinction between continuous (`spaces.Box`) and discrete (`spaces.Discrete`) action spaces when sampling and calculating log probabilities or entropy [agilerl/networks/distributions.py:187-200](). For LLM environments, `env_type: rollout` [configs/training/llm_finetuning/grpo_env.yaml:19]() indicates a specific type of environment harness.

Sources: [configs/training/td3.yaml:1-76](), [configs/training/cqn.yaml:1-59](), [configs/training/multi_input.yaml:1-73](), [configs/training/ppo/ppo.yaml:1-79](), [configs/training/llm_finetuning/reinforce_quant_bench.yaml:1-83](), [configs/training/llm_finetuning/grpo_env.yaml:1-42](), [agilerl/networks/distributions.py:187-200]()

---

# Page: Demos, Tutorials and Benchmarks

# Demos, Tutorials and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/llm/debugging/debugging_llm.py](demos/llm/debugging/debugging_llm.py)
- [demos/llm/debugging/debugging_llm_stage_1.py](demos/llm/debugging/debugging_llm_stage_1.py)
- [demos/llm/debugging/debugging_llm_stage_2.py](demos/llm/debugging/debugging_llm_stage_2.py)
- [demos/llm/debugging/debugging_llm_stage_3.py](demos/llm/debugging/debugging_llm_stage_3.py)
- [demos/llm/debugging/debugging_llm_training_matrix.py](demos/llm/debugging/debugging_llm_training_matrix.py)
- [docs/api/modules/dummy.rst](docs/api/modules/dummy.rst)
- [docs/tutorials/custom_networks/agilerl_rainbow_tutorial.rst](docs/tutorials/custom_networks/agilerl_rainbow_tutorial.rst)
- [docs/tutorials/pettingzoo/dqn.rst](docs/tutorials/pettingzoo/dqn.rst)
- [docs/tutorials/skills/LunarLander-v2_center.gif](docs/tutorials/skills/LunarLander-v2_center.gif)
- [docs/tutorials/skills/LunarLander-v2_landing.gif](docs/tutorials/skills/LunarLander-v2_landing.gif)
- [docs/tutorials/skills/LunarLander-v2_selector.gif](docs/tutorials/skills/LunarLander-v2_selector.gif)
- [docs/tutorials/skills/LunarLander-v2_stabilize.gif](docs/tutorials/skills/LunarLander-v2_stabilize.gif)
- [docs/tutorials/skills/index.rst](docs/tutorials/skills/index.rst)

</details>



This page details the various demonstration, tutorial, and benchmarking scripts available in the AgileRL codebase. These resources serve to illustrate the usage of AgileRL's features, provide step-by-step guides for common reinforcement learning tasks, and offer a framework for evaluating algorithm performance and evolutionary hyperparameter optimization. The content covers `demos/` and `tutorials/` trees, including examples for Gymnasium, PettingZoo, skill learning, language-based tasks (like Wordle and LLM finetuning), and multi-frequency Population-Based Training (PBT).

## Demos and Tutorials Overview

The `demos/` and `tutorials/` directories provide practical examples and guided walkthroughs for various AgileRL functionalities.

### Tutorials

The `tutorials/` directory contains detailed guides, often focusing on specific techniques or environments.

#### PettingZoo Tutorials

The PettingZoo tutorials demonstrate how to apply AgileRL to multi-agent environments. A notable example is the "Self-Play Connect4 with DQN + Curriculum Learning" tutorial [docs/tutorials/pettingzoo/dqn.rst:3-57](). This tutorial showcases:
- **Curriculum Learning**: Training an agent on tasks of increasing difficulty [docs/tutorials/pettingzoo/dqn.rst:14-18](). This is implemented by modifying the environment's reward structure, as defined in YAML configuration files (e.g., `tutorials/pettingzoo/curriculums/connect_four/lesson1.yaml`) and managed by a `CurriculumEnv` wrapper [docs/tutorials/pettingzoo/dqn.rst:118-136]().
- **Self-Play**: An agent trains by playing against a copy of itself, iteratively improving [docs/tutorials/pettingzoo/dqn.rst:20-22]().
- **DQN Algorithm**: Utilizes the `agilerl.algorithms.DQN` for learning [docs/tutorials/pettingzoo/dqn.rst:83]().

#### Skills Tutorials

The skills tutorials illustrate hierarchical reinforcement learning, where agents learn and combine discrete skills to achieve complex goals. The "Hierarchical Skills" tutorial [docs/tutorials/skills/index.rst:3-11](), for instance, uses the LunarLander environment to demonstrate:
- **Skill Definition**: Modifying environment rewards to encourage specific behaviors, such as `StabilizeSkill`, `CenterSkill`, and `LandingSkill` [docs/tutorials/skills/index.rst:78-85](). These are implemented as subclasses of `agilerl.wrappers.learning.Skill` [docs/tutorials/skills/index.rst:71]().
- **Skill Combination**: A "selector" agent learns to choose which skill to execute [docs/tutorials/skills/index.rst:38-39]().
- **PPO Algorithm**: The `agilerl.algorithms.ppo.PPO` algorithm is used for training the skill agents [docs/tutorials/skills/index.rst:69]().

The tutorial includes visual examples of learned skills:
- Stabilize skill: [docs/tutorials/skills/LunarLander-v2_stabilize.gif]()
- Center skill: [docs/tutorials/skills/LunarLander-v2_center.gif]()
- Landing skill: [docs/tutorials/skills/LunarLander-v2_landing.gif]()
- Selector combining skills: [docs/tutorials/skills/LunarLander-v2_selector.gif]()

#### Custom Networks Tutorials

The custom networks tutorials guide users on how to implement and integrate custom neural network architectures within AgileRL's evolutionary framework. The "Building a Dueling Distributional Q Network" tutorial [docs/tutorials/custom_networks/agilerl_rainbow_tutorial.rst:3-15]() explains how to extend the `QNetwork` to support Dueling Networks and Categorical DQN (C51), which are components of the Rainbow DQN algorithm. It highlights:
- **EvolvableModule Integration**: Custom networks should inherit from `EvolvableMLP` and manage mutation methods carefully [docs/tutorials/custom_networks/agilerl_rainbow_tutorial.rst:32-39]().
- **`recreate_network()`**: Overwriting this method is crucial for ensuring consistent architecture mutations between different heads of a custom network [docs/tutorials/custom_networks/agilerl_rainbow_tutorial.rst:37-38, 44-45]().
- **`DuelingDistributionalMLP`**: An example implementation of a custom head with distributional dueling architecture using noisy linear layers [docs/tutorials/custom_networks/agilerl_rainbow_tutorial.rst:50-105]().

Sources:
- [docs/tutorials/pettingzoo/dqn.rst:3-57]()
- [docs/tutorials/pettingzoo/dqn.rst:14-18]()
- [docs/tutorials/pettingzoo/dqn.rst:118-136]()
- [docs/tutorials/pettingzoo/dqn.rst:20-22]()
- [docs/tutorials/pettingzoo/dqn.rst:83]()
- [docs/tutorials/skills/index.rst:3-11]()
- [docs/tutorials/skills/index.rst:78-85]()
- [docs/tutorials/skills/index.rst:71]()
- [docs/tutorials/skills/index.rst:38-39]()
- [docs/tutorials/skills/index.rst:69]()
- [docs/tutorials/skills/LunarLander-v2_stabilize.gif]()
- [docs/tutorials/skills/LunarLander-v2_center.gif]()
- [docs/tutorials/skills/LunarLander-v2_landing.gif]()
- [docs/tutorials/skills/LunarLander-v2_selector.gif]()
- [docs/tutorials/custom_networks/agilerl_rainbow_tutorial.rst:3-15]()
- [docs/tutorials/custom_networks/agilerl_rainbow_tutorial.rst:32-39]()
- [docs/tutorials/custom_networks/agilerl_rainbow_tutorial.rst:37-38]()
- [docs/tutorials/custom_networks/agilerl_rainbow_tutorial.rst:44-45]()
- [docs/tutorials/custom_networks/agilerl_rainbow_tutorial.rst:50-105]()

### LLM Demos

The `demos/llm/debugging/` directory contains various debugging and demonstration scripts for LLM fine-tuning. These scripts are designed to test different aspects of the LLM training pipeline, from basic conditional generation to multi-turn interactions.

#### LLM Debugging Stages

The LLM debugging demos progress through increasing complexity:

1.  **`debugging_llm_stage_1.py`**: Conditional single-digit target probe using `ConditionalTargetEnv` [demos/llm/debugging/debugging_llm_stage_1.py:4-5]().
    -   **Purpose**: Verifies basic conditional generation and reward shaping for a single target token.
    -   **Evaluation**: `evaluate_accuracy` function measures the hit rate for generating a specific target digit [demos/llm/debugging/debugging_llm_stage_1.py:41-102]().
    -   **Environment**: `ConditionalTargetEnv` provides a simple environment where the agent needs to generate a specific digit based on the input [demos/llm/debugging/debugging_llm_stage_1.py:64]().
    -   **Algorithms**: Supports `LLMPPO`, `LLMREINFORCE`, and `GRPO` [demos/llm/debugging/debugging_llm_stage_1.py:31]().
    -   **REINFORCE-style Advantages**: Includes a function `enable_reinforce_style_advantages` to modify `LLMPPO` to use REINFORCE-style advantages for debugging policy-only training [demos/llm/debugging/debugging_llm_stage_1.py:105-114]().

2.  **`debugging_llm_stage_2.py`**: Two-digit conditional target probe using `MultiInputConditionalEnv` [demos/llm/debugging/debugging_llm_stage_2.py:4-5]().
    -   **Purpose**: Extends `stage_1` to a more complex conditional generation task involving two digits.
    -   **Environment**: `MultiInputConditionalEnv` requires the agent to generate a two-digit target [demos/llm/debugging/debugging_llm_stage_2.py:64]().
    -   **Evaluation**: `evaluate_accuracy` measures the accuracy of generating the correct two-digit target [demos/llm/debugging/debugging_llm_stage_2.py:41-99]().

3.  **`debugging_llm_stage_3.py`**: Multi-turn grid navigation probe using `GridNavigationEnv` and `RolloutHarness` [demos/llm/debugging/debugging_llm_stage_3.py:4-5]().
    -   **Purpose**: Tests multi-turn interaction and sequential decision-making in a simple grid world.
    -   **Environment**: `GridNavigationEnv` simulates a grid where the agent receives feedback and must navigate to a target over multiple turns [demos/llm/debugging/debugging_llm_stage_3.py:77]().
    -   **Evaluation**: `evaluate_accuracy` measures the success rate of reaching the target within `max_turns` [demos/llm/debugging/debugging_llm_stage_3.py:60-132](). A `detailed_eval` function provides more granular insights into agent actions [demos/llm/debugging/debugging_llm_stage_3.py:135-194]().

#### LLM Training Matrix

The `debugging_llm_training_matrix.py` script provides a comprehensive compatibility check for LLM training loops, covering various algorithms, population sizes, and evolutionary settings [demos/llm/debugging/debugging_llm_training_matrix.py:4-9]().

-   **Test Cases**: Defined by `MatrixCase` dataclass, specifying `loop_name`, `algo`, `population_size`, and `with_tournament` [demos/llm/debugging/debugging_llm_training_matrix.py:49-57]().
-   **Algorithms**: Supports `GRPO`, `LLMPPO`, `LLMREINFORCE`, and `DPO` [demos/llm/debugging/debugging_llm_training_matrix.py:176-198]().
-   **Training Loops**: Tests both `train_llm_rollout` (for RL from human feedback) and `train_llm_dataset` (for preference/supervised learning) [demos/llm/debugging/debugging_llm_training_matrix.py:42-43]().
-   **Tiny Preference Environment**: `TinyPreferenceEnv` is a minimal environment for `train_llm_dataset` to ensure basic functionality [demos/llm/debugging/debugging_llm_training_matrix.py:65-155]().
-   **Evolutionary Components**: Verifies the interaction of `TournamentSelection` and `Mutations` with LLM training [demos/llm/debugging/debugging_llm_training_matrix.py:38-39]().

```mermaid
graph TD
    A[LLM Demos] --> B{Debugging Scripts}
    B --> C[debugging_llm.py: Constant Target]
    B --> D[debugging_llm_stage_1.py: Conditional Single Digit]
    B --> E[debugging_llm_stage_2.py: Conditional Two Digits]
    B --> F[debugging_llm_stage_3.py: Multi-Turn Grid Navigation]
    B --> G[debugging_llm_training_matrix.py: Training Matrix]

    C --> C1[ConstantTargetEnv]
    D --> D1[ConditionalTargetEnv]
    E --> E1[MultiInputConditionalEnv]
    F --> F1[GridNavigationEnv]

    C1 & D1 & E1 & F1 --> H[RolloutHarness.local]
    H --> I[TinyDigitTokenizer]
    H --> J[LLMPPO, LLMREINFORCE, GRPO]
    J --> K[train_llm_rollout]

    G --> G1[MatrixCase]
    G1 --> G2[TinyPreferenceEnv]
    G1 --> G3[LLMPPO, LLMREINFORCE, GRPO, DPO]
    G3 --> G4[train_llm_rollout, train_llm_dataset]
    G4 --> G5[TournamentSelection, Mutations]

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
```

Sources:
- [demos/llm/debugging/debugging_llm_stage_1.py:4-5]()
- [demos/llm/debugging/debugging_llm_stage_1.py:41-102]()
- [demos/llm/debugging/debugging_llm_stage_1.py:64]()
- [demos/llm/debugging/debugging_llm_stage_1.py:31]()
- [demos/llm/debugging/debugging_llm_stage_1.py:105-114]()
- [demos/llm/debugging/debugging_llm_stage_2.py:4-5]()
- [demos/llm/debugging/debugging_llm_stage_2.py:64]()
- [demos/llm/debugging/debugging_llm_stage_2.py:41-99]()
- [demos/llm/debugging/debugging_llm_stage_3.py:4-5]()
- [demos/llm/debugging/debugging_llm_stage_3.py:77]()
- [demos/llm/debugging/debugging_llm_stage_3.py:60-132]()
- [demos/llm/debugging/debugging_llm_stage_3.py:135-194]()
- [demos/llm/debugging/debugging_llm_training_matrix.py:4-9]()
- [demos/llm/debugging/debugging_llm_training_matrix.py:49-57]()
- [demos/llm/debugging/debugging_llm_training_matrix.py:176-198]()
- [demos/llm/debugging/debugging_llm_training_matrix.py:42-43]()
- [demos/llm/debugging/debugging_llm_training_matrix.py:65-155]()
- [demos/llm/debugging/debugging_llm_training_matrix.py:38-39]()

## Benchmarking Framework

The benchmarking framework provides comprehensive testing and evaluation scripts for all reinforcement learning paradigms supported by AgileRL. These scripts validate algorithm implementations, test evolutionary hyperparameter optimization effectiveness, and enable performance comparisons across different RL approaches. The framework covers single-agent, multi-agent, offline, and contextual bandit scenarios, with support for both standard and distributed training configurations.

For information about the underlying training systems, see [Training Framework](#4). For configuration management details, see [Configuration System](#9.1).

## Framework Architecture

The benchmarking framework is organized around specialized scripts that target different RL paradigms, each following a consistent pattern for setup, execution, and evaluation.

```mermaid
graph TB
    subgraph "Benchmarking Scripts"
        OFF_POLICY[benchmarking_off_policy.py]
        ON_POLICY[benchmarking_on_policy.py]
        OFFLINE[benchmarking_offline.py]
        BANDITS[benchmarking_bandits.py]
        RAINBOW[benchmarking_rainbow.py]
        MAKE_EVO[make_evolvable_benchmarking.py]
    end
    
    subgraph "Distributed Variants"
        OFF_POLICY_DIST[benchmarking_off_policy_distributed.py]
        OFFLINE_DIST[benchmarking_offline_distributed.py]
    end
    
    subgraph "Training Functions"
        TRAIN_OFF[train_off_policy]
        TRAIN_ON[train_on_policy] 
        TRAIN_OFFLINE[train_offline]
        TRAIN_BANDITS[train_bandits]
        TRAIN_MA[train_multi_agent_off_policy]
    end
    
    subgraph "Configuration System"
        YAML_CONFIGS[YAML Config Files]
        INIT_HP[INIT_HP]
        MUTATION_PARAMS[MUTATION_PARAMS]
        NET_CONFIG[NET_CONFIG]
    end
    
    subgraph "Core Components"
        CREATE_POP[create_population]
        TOURNAMENT[TournamentSelection]
        MUTATIONS[Mutations]
        MEMORY[ReplayBuffer variants]
    end
    
    OFF_POLICY --> TRAIN_OFF
    ON_POLICY --> TRAIN_ON
    OFFLINE --> TRAIN_OFFLINE
    BANDITS --> TRAIN_BANDITS
    MAKE_EVO --> TRAIN_OFF
    MAKE_EVO --> TRAIN_ON
    MAKE_EVO --> TRAIN_MA
    
    OFF_POLICY_DIST --> TRAIN_OFF
    OFFLINE_DIST --> TRAIN_OFFLINE
    
    YAML_CONFIGS --> INIT_HP
    YAML_CONFIGS --> MUTATION_PARAMS
    YAML_CONFIGS --> NET_CONFIG
    
    OFF_POLICY --> CREATE_POP
    ON_POLICY --> CREATE_POP
    OFFLINE --> CREATE_POP
    BANDITS --> CREATE_POP
    
    OFF_POLICY --> TOURNAMENT
    ON_POLICY --> TOURNAMENT
    OFFLINE --> TOURNAMENT
    BANDITS --> TOURNAMENT
    
    OFF_POLICY --> MUTATIONS
    ON_POLICY --> MUTATIONS
    OFFLINE --> MUTATIONS
    BANDITS --> MUTATIONS
    
    OFF_POLICY --> MEMORY
    OFFLINE --> MEMORY
    BANDITS --> MEMORY
```

Sources:
- `benchmarking/benchmarking_off_policy.py`
- `benchmarking/benchmarking_on_policy.py`
- `benchmarking/benchmarking_offline.py`
- `benchmarking/benchmarking_bandits.py`

## Common Benchmarking Pattern

All benchmarking scripts follow a standardized execution pattern that ensures consistent testing across different RL paradigms.

```mermaid
graph TD
    START[Load YAML Configuration] --> DEVICE[Set Device - GPU/CPU]
    DEVICE --> ENV_SETUP[Environment Setup]
    ENV_SETUP --> SPACE_CONFIG[Configure Observation/Action Spaces]
    
    SPACE_CONFIG --> MEMORY_SETUP[Initialize Memory Buffers]
    MEMORY_SETUP --> EVO_SETUP[Setup Evolutionary Components]
    
    subgraph "Evolutionary Setup"
        EVO_SETUP --> TOURNAMENT_INIT[TournamentSelection]
        EVO_SETUP --> MUTATIONS_INIT[Mutations]
        EVO_SETUP --> HP_CONFIG[HyperparameterConfig]
    end
    
    TOURNAMENT_INIT --> NET_SETUP[Network Setup]
    MUTATIONS_INIT --> NET_SETUP
    HP_CONFIG --> NET_SETUP
    
    subgraph "Network Configuration"
        NET_SETUP --> CUSTOM_NET{Custom Networks?}
        CUSTOM_NET -->|Yes| USER_NET[User-Defined Networks]
        CUSTOM_NET -->|No| CONFIG_NET[NET_CONFIG Networks]
    end
    
    USER_NET --> POP_CREATE[create_population]
    CONFIG_NET --> POP_CREATE
    
    POP_CREATE --> TRAIN_EXEC[Execute Training Function]
    TRAIN_EXEC --> RESULTS[print_hyperparams]
    RESULTS --> CLEANUP[Memory Cleanup]
```

Sources:
- [benchmarking/benchmarking_off_policy.py:26-158]()
- [benchmarking/benchmarking_on_policy.py:24-134]()
- [benchmarking/benchmarking_offline.py:51-135]()

## Off-Policy Benchmarking

The off-policy benchmarking system supports algorithms like DQN, DDPG, and TD3, with specialized configurations for different algorithm requirements.

### Standard Off-Policy Testing

The `benchmarking_off_policy.py` script provides comprehensive testing for off-policy algorithms with experience replay.

**Key Components:**
- **Memory Management**: Uses `ReplayBuffer` for experience storage [benchmarking/benchmarking_off_policy.py:40]()
- **Algorithm Support**: Configurable for DQN, DDPG, TD3 with appropriate hyperparameter configs [benchmarking/benchmarking_off_policy.py:74-112]()
- **Network Flexibility**: Supports both custom networks via `DummyEvolvable` and config-based networks [benchmarking/benchmarking_off_policy.py:61-72]()

**Hyperparameter Configuration:**
| Algorithm | Learning Rates | Special Parameters |
|-----------|---------------|-------------------|
| DQN | Single `lr` | Epsilon decay params |
| DDPG/TD3 | `lr_actor`, `lr_critic` | Actor-critic specific |

### Rainbow DQN Benchmarking

The `benchmarking_rainbow.py` script provides specialized testing for the Rainbow DQN algorithm with its advanced features.

**Advanced Features Tested:**
- **Prioritized Experience Replay**: `PrioritizedReplayBuffer` with alpha parameter [benchmarking/benchmarking_rainbow.py:44-49]()
- **Multi-Step Learning**: `MultiStepReplayBuffer` for n-step returns [benchmarking/benchmarking_rainbow.py:50-67]()
- **Distributional RL**: `RainbowQNetwork` with value distribution support [benchmarking/benchmarking_rainbow.py:93-99]()

Sources:
- `benchmarking/benchmarking_off_policy.py`
- `benchmarking/benchmarking_rainbow.py`

## On-Policy Benchmarking

The on-policy benchmarking system focuses on algorithms like PPO that don't use experience replay.

**Distinctive Features:**
- **No Replay Buffer**: Direct trajectory-based learning [benchmarking/benchmarking_on_policy.py:110-126]()
- **Policy-Specific Networks**: Actor-critic architecture with `EvolvableMLP` [benchmarking/benchmarking_on_policy.py:58-76]()
- **Entropy Regularization**: `ent_coef` parameter in hyperparameter config [benchmarking/benchmarking_on_policy.py:90-93]()

Sources:
- `benchmarking/benchmarking_on_policy.py`

## Offline RL Benchmarking

The offline benchmarking system tests learning from static datasets without environment interaction.

**Dataset Integration:**
- **HDF5 Dataset Loading**: Uses `h5py.File` for dataset access [benchmarking/benchmarking_offline.py:71]()
- **Custom Network Architecture**: `BasicNetActor` with Softmax output [benchmarking/benchmarking_offline.py:26-48]()
- **MakeEvolvable Wrapper**: Converts standard PyTorch networks to evolvable [benchmarking/benchmarking_offline.py:67-69]()

Sources:
- `benchmarking/benchmarking_offline.py`

## Contextual Bandit Benchmarking

The bandit benchmarking system tests contextual multi-armed bandit algorithms using real-world datasets.

**Dataset Integration:**
```mermaid
graph LR
    UCI[UCI ML Repository] --> FETCH[fetch_ucirepo]
    FETCH --> FEATURES[features DataFrame]
    FETCH --> TARGETS[targets DataFrame]
    FEATURES --> BANDIT_ENV[BanditEnv]
    TARGETS --> BANDIT_ENV
    BANDIT_ENV --> CONTEXT[context_dim]
```

**Specialized Components:**
- **UCI Dataset Integration**: `fetch_ucirepo` for real-world data [benchmarking/benchmarking_bandits.py:32-34]()
- **BanditEnv Wrapper**: Converts dataset to bandit environment [benchmarking/benchmarking_bandits.py:36]()
- **Context Processing**: Channel dimension handling for different data formats [benchmarking/benchmarking_bandits.py:39-40]()

Sources:
- `benchmarking/benchmarking_bandits.py`

## MakeEvolvable Benchmarking

The `make_evolvable_benchmarking.py` script provides comprehensive testing of the `MakeEvolvable` wrapper system across multiple algorithms and environments.

### Multi-Algorithm Support

The script supports testing across different RL paradigms:

**Algorithm Coverage:**
- **Value-Based**: DQN with `SimpleCNNActor` for Atari [benchmarking/make_evolvable_benchmarking.py:62-67]()
- **Actor-Critic**: DDPG, TD3, PPO with separate actor/critic networks [benchmarking/make_evolvable_benchmarking.py:100-133]()
- **Multi-Agent**: MADDPG, MATD3 with coordinated networks [benchmarking/make_evolvable_benchmarking.py:218-243]()

### Environment Flexibility

**Environment Types:**
- **Standard Gym**: Vector environments for control tasks [benchmarking/make_evolvable_benchmarking.py:40]()
- **Atari**: CNN-based networks with preprocessing [benchmarking/make_evolvable_benchmarking.py:42-45]()
- **Multi-Agent**: PettingZoo environments with agent coordination [benchmarking/make_evolvable_benchmarking.py:177-189]()

Sources:
- `benchmarking/make_evolvable_benchmarking.py`

## Distributed Benchmarking

The distributed benchmarking variants enable multi-GPU and multi-node training evaluation.

### Accelerate Integration

Both distributed scripts use HuggingFace Accelerate for distributed coordination:

```mermaid
graph TD
    ACCELERATOR[Accelerator] --> WAIT[accelerator.wait_for_everyone]
    WAIT --> MAIN_CHECK{accelerator.is_main_process}
    MAIN_CHECK -->|True| PRINT[Print Status]
    MAIN_CHECK -->|False| SILENT[Silent Process]
    PRINT --> DEVICE[accelerator.device]
    SILENT --> DEVICE
    DEVICE --> MUTATIONS[Mutations with accelerator]
    DEVICE --> CREATE_POP[create_population with accelerator]
    MUTATIONS --> TRAIN[Training Function]
    CREATE_POP --> TRAIN
```

**Key Differences from Standard Benchmarking:**
- **Device Management**: Uses `accelerator.device` instead of manual device selection [benchmarking/benchmarking_off_policy_distributed.py:37]()
- **Component Initialization**: Passes `accelerator` parameter to `Mutations` and `create_population` [benchmarking/benchmarking_off_policy_distributed.py:53, 64]()
- **Process Synchronization**: `accelerator.wait_for_everyone()` for coordinated execution [benchmarking/benchmarking_off_policy_distributed.py:25, 28]()

Sources:
- `benchmarking/benchmarking_off_policy_distributed.py`
- `benchmarking/benchmarking_offline_distributed.py`

## Configuration Integration

The benchmarking framework integrates closely with AgileRL's YAML-based configuration system, loading standardized parameter sets for consistent testing.

**Configuration Structure:**
- **INIT_HP**: Algorithm and training parameters
- **MUTATION_PARAMS**: Evolutionary optimization settings  
- **NET_CONFIG**: Network architecture specifications

**Usage Pattern:**
```python
with open("configs/training/dqn/dqn.yaml") as file:
    config = yaml.safe_load(file)
INIT_HP = config["INIT_HP"]
MUTATION_PARAMS = config["MUTATION_PARAMS"] 
NET_CONFIG = config["NET_CONFIG"]
```

Sources:
- [benchmarking/benchmarking_off_policy.py:161-166]()
- [benchmarking/benchmarking_on_policy.py:137-142]()

---

# Page: Contributing and Development

# Contributing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-status.yml](.github/workflows/ci-status.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [justfile](justfile)
- [scripts/check-extras.py](scripts/check-extras.py)

</details>



This document covers the development workflow, quality gates, and release process for AgileRL. It provides a high-level overview for developers interested in contributing to the codebase.

## Development Workflow Overview

The AgileRL development workflow emphasizes code quality, automated testing, and a streamlined release process. Contributions are guided by pre-commit hooks, continuous integration (CI), and a structured release mechanism.

### Development Workflow Diagram

```mermaid
graph TD
    A[Start Development] --> B{Code Changes};
    B --> C[Run `just typecheck`];
    C --> D[Run `just test`];
    D --> E[Install Pre-commit Hooks];
    E --> F[Commit Changes];
    F --> G{Pre-commit Hooks Pass?};
    G -- No --> F;
    G -- Yes --> H[Push to GitHub];
    H --> I[CI Pipeline Triggered];
    I --> J{CI Checks Pass?};
    J -- No --> B;
    J -- Yes --> K[Code Review];
    K --> L{Approved?};
    L -- No --> B;
    L -- Yes --> M[Merge to `main`];
    M --> N[Release Process];
```
Sources: [CONTRIBUTING.md:33-48]()

## Quality Gates

AgileRL enforces strict quality gates at various stages of the development cycle to maintain code integrity and reliability. These include local pre-commit checks and comprehensive CI workflows.

### Pre-commit Hooks

Pre-commit hooks are configured to run automatically before each commit, ensuring that code adheres to formatting, linting, and other quality standards. This prevents common issues from reaching the main codebase.

For details, see [Tooling, Pre-commit and CI](#10.1).

#### Pre-commit Configuration

```mermaid
graph TD
    subgraph "Pre-commit Hooks (.pre-commit-config.yaml)"
        A[check-symlinks] --> B[destroyed-symlinks];
        B --> C[trailing-whitespace];
        C --> D[end-of-file-fixer];
        D --> E[check-yaml];
        E --> F[check-toml];
        F --> G[check-ast];
        G --> H[check-added-large-files];
        H --> I[check-merge-conflict];
        I --> J[check-executables-have-shebangs];
        J --> K[check-shebang-scripts-are-executable];
        K --> L[detect-private-key];
        L --> M[debug-statements];
        M --> N[mixed-line-ending];
        N --> O[codespell];
        O --> P[ruff-check];
        P --> Q[ruff-format];
        Q --> R[yamlfmt];
        R --> S[uv-lock];
        S --> T[arena-symlink];
        T --> U[check-extras];
        U --> V[ty];
        V --> W[codeql-python];
    end
```
Sources: [.pre-commit-config.yaml:1-89]()

### Continuous Integration (CI)

The CI pipeline, powered by GitHub Actions, runs a suite of checks on every pull request and push to `main`. This includes linting, formatting, type checking, and extensive testing across different operating systems.

For details, see [Tooling, Pre-commit and CI](#10.1).

#### CI Workflow Overview

```mermaid
graph TD
    A[Pull Request / Push to main] --> B(GitHub Actions);
    B --> C{Linux Tests};
    B --> D{macOS Tests};
    B --> E{Windows Tests};
    B --> F{Type Checks};
    B --> G{CodeQL Analysis};

    C --> C1[Run `reusable-linux.yml`];
    D --> D1[Run `reusable-macos.yml`];
    E --> E1[Run `reusable-windows.yml`];
    F --> F1[Run `reusable-type-checks.yml`];
    G --> G1[Run `codeql.yml`];

    C1 & D1 & E1 & F1 & G1 --> H[All Checks Pass?];
    H -- No --> I[Fail PR / Notify];
    H -- Yes --> J[Allow Merge];
```
Sources: [.github/workflows/ci.yml:1-39](), [.github/workflows/codeql.yml:1-45]()

## Testing Infrastructure

AgileRL utilizes `pytest` for its testing framework, with a structured `tests/` directory, `conftest.py` fixtures, and helper functions to facilitate robust and reproducible tests. Special attention is given to LLM-related testing with `tiny_llm` assets.

For details, see [Testing Infrastructure](#10.2).

## Release Process

The release process involves building, checking, and publishing the `agilerl` and `agilerl-arena` packages to PyPI. This is managed through `justfile` commands and `uv` for dependency resolution and packaging.

For details, see [Release, Packaging and Docs Build](#10.3).

### Dual-Package Publishing Workflow

AgileRL maintains a dual-package structure (`agilerl` and `agilerl-arena`), which requires a specific publishing order due to inter-package dependencies. The `justfile` orchestrates this process.

```mermaid
graph TD
    A[Start Release] --> B[clean-dist];
    B --> C[check-extras];
    C --> D[build];
    D --> E[check-dist];
    E --> F[publish-arena];
    F --> G[publish-core];
    G --> H[End Release];

    subgraph "justfile Commands"
        B["`just clean-dist`"]
        C["`just check-extras`"]
        D["`just build`"]
        E["`just check-dist`"]
        F["`just publish-arena`"]
        G["`just publish-core`"]
    end

    subgraph "Package Dependencies"
        F -- "agilerl depends on agilerl-arena" --> G;
    end
```
Sources: [justfile:17-47]()

The `check-extras.py` script plays a crucial role in validating the `agilerl-arena` requirement and ensuring that the `all` extra correctly unions all other extras, preventing dependency drift [scripts/check-extras.py:1-284](). This script ensures that the `agilerl-arena` dependency is either an exact pin during build or a compatible range in committed code [scripts/check-extras.py:173-193]().

### Documentation Build

The project documentation is built using Sphinx and hosted on ReadTheDocs. The `justfile` includes a command to build and serve the documentation locally for development and review.

For details, see [Release, Packaging and Docs Build](#10.3).
Sources: [justfile:52-55]()

---

# Page: Tooling, Pre-commit and CI

# Tooling, Pre-commit and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-durations.yml](.github/workflows/ci-durations.yml)
- [.github/workflows/ci-status.yml](.github/workflows/ci-status.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/reusable-macos.yml](.github/workflows/reusable-macos.yml)
- [.github/workflows/reusable-windows.yml](.github/workflows/reusable-windows.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [justfile](justfile)
- [scripts/check-extras.py](scripts/check-extras.py)
- [scripts/pytest_shard.py](scripts/pytest_shard.py)
- [scripts/run-tests.sh](scripts/run-tests.sh)
- [tests/test_xdist_async_vec.py](tests/test_xdist_async_vec.py)
- [tests/xdist_async_vec.py](tests/xdist_async_vec.py)

</details>



This page provides a detailed technical overview of the tooling, pre-commit hooks, and Continuous Integration (CI) setup used in the AgileRL repository to streamline development, maintain code quality, and manage automated testing. It covers the `justfile` commands to interact with common workflows, the use of the `uv` workspace tool, the configuration and roles of pre-commit hooks, the custom `check-extras` validation script, and the design of GitHub Actions CI workflows, including test sharding strategies.

---

## 1. Justfile Commands and uv Workspace Integration

The repository uses a `justfile` as a task runner to define common development commands and workflows with consistent invocation syntax.

### Key Commands

- **default**: Lists all available `just` commands.
- **clean-dist**: Removes the `dist/` directory where build artifacts reside.
- **check-extras**: Runs the `scripts/check-extras.py` Python script to ensure dependency consistency between `agilerl` and `agilerl-arena` packages.
- **build**: Cleans distributions and builds both workspace packages (`agilerl-arena` and `agilerl`) into `dist/`.
- **check-dist**: Runs `check-extras` and `build`, then performs a dry-run publish check with `uv publish`.
- **publish-arena**: Publishes the `agilerl-arena` package, ensuring it is released before `agilerl` since the latter depends on it.
- **publish-core**: Publishes the main `agilerl` package.
- **publish**: Publishes both packages in dependency order.
- **build-docs**: Serves Sphinx documentation locally with autobuild.
- **test**: Runs all test suites via the shell script `scripts/run-tests.sh`.
- **typecheck**: Runs static type checking using the `ty` tool, fully synchronized with pinned pre-commit hooks to ensure consistency between local and CI checks.
- **pre-commit**: Runs all configured pre-commit hooks on all files.

### uv Workspace

- `uv` is used for managing Python workspace builds, installations, and pinned dependency synchronization. It executes commands like `uv build`, `uv run`, and `uv sync` inside the monorepo to ensure reproducible environments.
- Builds place artifacts in a centralized `dist/` directory in the workspace root, shared between the `agilerl` and `agilerl-arena` packages.

### Diagram: justfile Commands to Underlying Scripts

```mermaid
graph TD
  J[justfile commands]
  UV["uv workspace commands"]
  CHECK_EXTRAS["scripts/check-extras.py"]
  RUN_TESTS["scripts/run-tests.sh"]
  TYPECHECK["ty typechecker (pre-commit hook)"]
  DOCS["Sphinx docs build"]
  
  J --> UV
  J -- check-extras --> CHECK_EXTRAS
  J -- test --> RUN_TESTS
  J -- typecheck --> TYPECHECK
  J -- build-docs --> DOCS
```

Sources: justfile lines 1-81()

---

## 2. Pre-commit Hooks Configuration

The repository utilizes [pre-commit](https://pre-commit.com) to automate code quality checks before commits are made, improving consistency and catching issues early.

### Configuration Highlights (`.pre-commit-config.yaml`)

- Hooks exclude vendored binary test fixtures under `tests/assets/tiny_llm`.
- A wide suite of hooks from external sources:
  - `pre-commit-hooks` repository provides common checks (trailing whitespace, YAML/TOML validation, merged conflict detection, debug statements, shebang correctness, etc.).
  - `codespell` for common spelling errors.
  - `ruff` linter and formatter (with auto-fix enabled).
  - `yamlfmt` for YAML formatting.
  - `uv` workspace's `uv-lock` to ensure lockfile consistency.
  - `ty` for Python static typing checks.
- Custom local hooks:
  - `arena-symlink`: Ensures the `agilerl/arena` symlink exists, pointing to `agilerl-arena`.
  - `check-extras`: Runs the custom Python script `scripts/check-extras.py` to verify dependency extras.
  - `codeql-python`: Runs CodeQL security and quality analysis manually.

### Usage Workflow

- Installation: `pre-commit install` sets up Git hooks.
- Hooks run automatically before each commit.
- Pre-commit also integrates into CI workflows to enforce checks on all files.

### Diagram: Pre-commit Hooks Workflow

```mermaid
flowchart TD
  GIT_COMMIT[Git commit]
  PRECOMMIT[pre-commit invocation]
  HOOKS[Individual hooks]
  STD_LIB["pre-commit-hooks repo"]
  CODESPELL["codespell"]
  RUFF["ruff linter/formatter"]
  YAMLFMT["yamlfmt formatter"]
  UV_LOCK["uv-lock hook"]
  TY["ty typechecker"]
  LOCAL_ARENA_SYMLINK["arena-symlink (local)"]
  LOCAL_CHECK_EXTRAS["check-extras (local)"]
  CODEQL["codeql-python (manual)"]
  
  GIT_COMMIT --> PRECOMMIT
  PRECOMMIT --> HOOKS
  HOOKS --> STD_LIB
  HOOKS --> CODESPELL
  HOOKS --> RUFF
  HOOKS --> YAMLFMT
  HOOKS --> UV_LOCK
  HOOKS --> TY
  HOOKS --> LOCAL_ARENA_SYMLINK
  HOOKS --> LOCAL_CHECK_EXTRAS
  HOOKS --> CODEQL
```

Sources: `.pre-commit-config.yaml` lines 1-90()

---

## 3. The `check-extras.py` Validation Script

Located at `scripts/check-extras.py`, this Python script enforces a critical requirement around package dependency consistency between the `agilerl` and `agilerl-arena` packages.

### Purpose

- Verify that `agilerl-arena` appears as a base dependency (not an optional extra) in the main package's `pyproject.toml`.
- Ensure the `agilerl-arena` version specified is either an exact pin or compatible range that covers a known namespaced git tag version (`agilerl-arena/vX.Y.Z`).
- Confirm that the `all` extra in the main package covers every other extra except accelerator-specific ones (`cpu` is recognized as an accelerator extra).
- Helps maintain a strict dependency contract and prevent drifting or incomplete extras specification which can cause installation or runtime conflicts.

### Key Implementation Sketch

- Parses `pyproject.toml` using `tomllib`.
- Extracts optional dependencies (`extras`) and base dependencies.
- Uses regex to parse pinned (`==`) and ranged (`>=, <`) version specifiers.
- Fetches latest git tags with prefix `agilerl-arena/v` to identify the latest release version.
- Validates that `all` extra union contains all non-accelerator extras.
- Exits with an error message and non-zero status if inconsistencies are detected.

### Diagram: Dependency Extras Validation Flow

```mermaid
graph TD
  START["Start check-extras.py"]
  READ_PYPROJECT["Read pyproject.toml files"]
  EXTRACT_DEPS["Extract project.dependencies & optional-dependencies"]
  VALIDATE_ARENA_DEPENDENCY["Check agilerl-arena dependency presence & version range"]
  FETCH_GIT_TAGS["Fetch agilerl-arena/v* git tags"]
  CHECK_VERSION_COVERAGE["Validate version range covers latest tag"]
  CHECK_EXTRAS_COVERAGE["Ensure 'all' extra includes all others except accelerator extras"]
  FAIL["Exit with failure and error message"]
  PASS["Exit successful"]
  
  START --> READ_PYPROJECT --> EXTRACT_DEPS
  EXTRACT_DEPS --> VALIDATE_ARENA_DEPENDENCY
  VALIDATE_ARENA_DEPENDENCY --> FETCH_GIT_TAGS
  FETCH_GIT_TAGS --> CHECK_VERSION_COVERAGE
  CHECK_VERSION_COVERAGE --> CHECK_EXTRAS_COVERAGE
  CHECK_EXTRAS_COVERAGE --> PASS
  VALIDATE_ARENA_DEPENDENCY -- error --> FAIL
  CHECK_VERSION_COVERAGE -- error --> FAIL
  CHECK_EXTRAS_COVERAGE -- error --> FAIL
```

Sources: `scripts/check-extras.py` lines 1-193()

---

## 4. CI Workflows in GitHub Actions

The AgileRL repository implements thorough CI using GitHub Actions configured under `.github/workflows/`. The CI orchestrates linting, security analysis, type checking, testing, and duration data collection to enable efficient PR validation and benchmarking.

### Key Workflow Files

- **ci.yml**: Main pull request gated workflow.
  - Runs on pull requests to main branch affecting code or workflow files.
  - Jobs:
    - `linux`: Using `reusable-linux.yml` (not shown here) for Linux tests.
    - `macos`: Using `reusable-macos.yml`.
    - `windows`: Using `reusable-windows.yml`.
    - `ty`: Type checking using `reusable-type-checks.yml`.
    - `codeql`: Runs CodeQL security analysis.

- **ci-durations.yml**: Runs after successful CI workflows to collect and merge test duration data per platform, caching them for use in sharded test jobs to balance workload.

- **reusable-macos.yml**:
  - Runs tests on macOS-26 runner.
  - Uses matrix for sharded test runs (`shard: 1, 2, 3`).
  - Restores cached test durations JSON to guide test distribution.
  - Runs tests filtered by markers (e.g., skip GPU/VLLM).
  - Uploads junit XML artifacts per shard.

- **reusable-windows.yml**:
  - Runs tests on `windows-2025`.
  - Matrix combines Python versions (`3.10` to `3.13`) and two shards.
  - Caps CPU ISA dispatch to AVX2 for runner stability.
  - Runs sharded tests with coverage and markers filtering.
  - Uploads junit artifacts with shard and python version metadata.

### Test Sharding and Duration Balancing

- Test runs are split into shards to run in parallel jobs using the `scripts/pytest_shard.py` helper script.
- This script:
  - Reads per-test durations from cached JSON files (built from junit XML from prior runs).
  - Uses a Longest Processing Time (LPT) scheduler to distribute tests evenly to minimize overall runtime.
  - Strips pytest xdist group suffixes in node ids.
  - Supports incremental duration map merging from junit XML reports.
  - Allows exact shard index and total shard count specification for precise balancing.

---

### Diagram: CI Workflow for macOS with Test Sharding

```mermaid
flowchart TD
  PR_PULL_REQUEST["Pull Request to main"]
  RUN_WORKFLOW["Start ci.yml workflow"]
  JOB_MACOS["MacOS Tests Job with matrix shards"]
  CACHE_RESTORE["Restore .ci-durations/macos.json cache"]
  INSTALL_DEPS["Install dependencies (`uv sync`)"]
  PYTEST_SHARD_SCRIPT["Run pytest_shard.py with shard and durations"]
  RUN_TESTS["pytest executes tests for shard"]
  UPLOAD_ARTIFACT["Upload junit-macos-3.13-<shard>.xml artifact"]
  JOB_DONE["Job complete"]
  
  PR_PULL_REQUEST --> RUN_WORKFLOW --> JOB_MACOS
  JOB_MACOS --> CACHE_RESTORE --> INSTALL_DEPS --> PYTEST_SHARD_SCRIPT --> RUN_TESTS --> UPLOAD_ARTIFACT --> JOB_DONE
```

Sources:
- `.github/workflows/ci.yml` lines 1-40()
- `.github/workflows/reusable-macos.yml` lines 1-59()
- `.github/workflows/reusable-windows.yml` lines 1-74()
- `.github/workflows/ci-durations.yml` lines 1-61()
- `scripts/pytest_shard.py` lines 1-191()

---

## 5. Detailed Test Sharding Implementation (`scripts/pytest_shard.py`)

This script is a crucial part of the CI testing toolchain, providing fine-grained test distribution and duration balancing to optimize CI runtime.

### Core Functions

- **shard_nodeids**: Assigns test node ids to shards using LPT scheduling based on historical durations, with fallback to equal weights.
- **load_durations**: Loads previous test duration data from a JSON file.
- **collect_durations**: Parses JUnit XML files to extract test execution times, picking the slowest time if duplicates exist.
- **junit_xml_paths**: Helper to find XML reports in directories or files.
- **write_durations_json**: Writes aggregated durations to a JSON file for reuse.
- **nodeid_from_junit**: Reconstructs pytest node ids from JUnit XML `classname` and `name` attributes.
- **strip_xdist_group**: Removes xdist group suffixes from node ids for normalization.

### Test Distribution Algorithm

The LPT heuristic sorts tests by descending duration and assigns each to the shard with the lowest current load iteratively, minimizing the overall makespan.

### Usage in CI

- The script is invoked with args like `--root` to specify test roots, `--total-shards`, `--shard-index`, and `--durations-file`.
- Shards run independently in parallel, improving CI efficiency.

Sources: `scripts/pytest_shard.py` lines 1-191()

---

## Summary Table: Tooling and CI Components

| Component            | Location / File                     | Description                                                     |
|----------------------|-----------------------------------|-----------------------------------------------------------------|
| Task Runner          | `justfile`                        | Defines common commands for building, testing, publishing       |
| Workspace Manager    | `uv` commands in justfile         | Manages Python workspace builds, syncs dependencies             |
| Pre-commit Hooks     | `.pre-commit-config.yaml`          | Automates code quality checks pre-commit                        |
| Dependency Validator  | `scripts/check-extras.py`          | Validates cross-package Python dependency extras consistency    |
| CI Pipeline          | `.github/workflows/ci.yml` + others| Defines multi-platform PR gating, test sharding, code analysis  |
| Test Sharder         | `scripts/pytest_shard.py`           | Implements duration-balanced test splitting for parallel CI runs|

---

This comprehensive setup ensures AgileRL remains reliably tested, consistent in dependencies, and easy to work with across multiple developer environments and platforms.

# References

- justfile: lines 1-81
- .pre-commit-config.yaml: lines 1-90
- scripts/check-extras.py: lines 1-193
- .github/workflows/ci.yml: lines 1-40
- .github/workflows/reusable-macos.yml: lines 1-59
- .github/workflows/reusable-windows.yml: lines 1-74
- .github/workflows/ci-durations.yml: lines 1-61
- scripts/pytest_shard.py: lines 1-191

---

# Page: Testing Infrastructure

# 10.2. Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/distributed/fsdp.py](agilerl/distributed/fsdp.py)
- [agilerl/distributed/fsdp_meta.py](agilerl/distributed/fsdp_meta.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/helper_functions.py](tests/helper_functions.py)
- [tests/subprocess_runner.py](tests/subprocess_runner.py)
- [tests/test_algorithms/test_base.py](tests/test_algorithms/test_base.py)
- [tests/test_algorithms/test_fsdp2_offload_units.py](tests/test_algorithms/test_fsdp2_offload_units.py)
- [tests/test_algorithms/test_llms/conftest.py](tests/test_algorithms/test_llms/conftest.py)

</details>



This page details the testing infrastructure within the AgileRL codebase, focusing on the `tests/` directory layout, common `conftest.py` fixtures, helper functions, and assets used for testing. It aims to provide a comprehensive understanding of how tests are structured and executed, particularly in distributed and LLM-related scenarios.

## Tests Directory Layout

The `tests/` directory is organized to mirror the main `agilerl/` codebase, allowing for easy navigation and association of tests with their corresponding modules.

```
tests/
├── assets/                     # Static assets for tests, e.g., tiny_llm
│   └── tiny_llm/               # Small LLM model for quick tests
│       ├── config.json
│       ├── generation_config.json
│       ├── model.safetensors
│       └── tokenizer.json
├── conftest.py                 # Global pytest fixtures and hooks
├── envs/                       # Custom test environments
│   └── image_env.py
├── helper_functions.py         # Utility functions for tests
├── subprocess_runner.py        # Script for running tests in isolated subprocesses
├── test_algorithms/            # Tests for RL algorithms
│   ├── conftest.py             # Fixtures specific to algorithm tests
│   ├── test_base.py            # Base algorithm tests and common fixtures
│   ├── test_dqn.py
│   ├── ...
│   └── test_llms/              # Tests for LLM post-training algorithms
│       ├── conftest.py         # Fixtures specific to LLM algorithm tests
│       ├── test_dpo.py
│       └── ...
├── test_arena/                 # Tests for the Arena platform
├── test_components/            # Tests for data components (buffers, etc.)
├── test_distributed/           # Tests for distributed training utilities
│   ├── test_fsdp2_offload_units.py
│   └── ...
├── test_hpo/                   # Tests for evolutionary HPO
├── test_modules/               # Tests for evolvable neural network modules
├── test_utils/                 # Tests for general utility functions
└── xdist_async_vec.py          # Utilities for xdist and async vector environments
```

Sources: `tests/` directory structure

## `conftest.py` Fixtures and Hooks

The `tests/conftest.py` file [tests/conftest.py:1-717]() defines global fixtures and pytest hooks that apply to all tests. These are crucial for setting up the testing environment, managing resources, and ensuring test isolation and reproducibility.

### Environment Variable Management

`conftest.py` sets several environment variables to control test behavior:
*   `COVERAGE_FILE`: Ensures coverage data is collected correctly, especially with `pytest-xdist` [tests/conftest.py:17-19]().
*   `TORCHINDUCTOR_CACHE_DIR`: Assigns a unique `torch.inductor` cache directory to each `pytest-xdist` worker to prevent race conditions during compilation [tests/conftest.py:35-65](). It also includes logic to handle unwritable cache directories by attempting to clean and recreate them.
*   `HF_HUB_OFFLINE` and `TRANSFORMERS_OFFLINE`: Forces Hugging Face libraries offline to prevent unexpected downloads and rate limiting during CI runs [tests/conftest.py:69-71](). Tests requiring LLMs use local assets.
*   `MASTER_PORT`: Assigns a unique `MASTER_PORT` to each `pytest-xdist` worker for distributed tests, preventing port conflicts [tests/conftest.py:77-80]().

### Distributed Environment Cleanup

The `_reset_distributed_env()` function [tests/conftest.py:128-144]() clears distributed launch environment variables that might be leaked by GPU or LLM tests. This is important to prevent subsequent `Accelerator()` calls from incorrectly initializing distributed training.

### Pytest Hooks

The `pytest_collection_modifyitems` hook [tests/conftest.py:146-168]() is used to pin tests that share mutable global state (e.g., GPU-intensive tests, vLLM tests) to dedicated `xdist` workers. This prevents them from running in parallel with each other, mitigating resource contention and port races.

### Test Environment Registration

A lightweight `DummyImage-v0` Gymnasium environment is registered for testing purposes [tests/conftest.py:23-26]().

### Common Fixtures

`conftest.py` provides several fixtures for generating various Gymnasium spaces and multi-agent configurations:
*   `mlp_config`, `cnn_config`, `multi_input_config`: Provide basic configuration dictionaries for different network types [tests/test_algorithms/test_base.py:31-47]().
*   `single_level_net_config`, `homogeneous_group_net_config`, `homogeneous_agent_net_config`, `mixed_group_net_config`, `mixed_agent_net_config`, `heterogeneous_agent_net_config`: Fixtures for generating network configurations for single-agent, homogeneous multi-agent, and heterogeneous multi-agent setups [tests/test_algorithms/test_base.py:51-112]().
*   `homogeneous_agent`, `mixed_agent`, `heterogeneous_agent`: Fixtures that return instances of `DummyMARLAlgorithm` configured with different observation and action spaces to simulate various multi-agent scenarios [tests/test_algorithms/test_base.py:115-179]().

### `DummyRLAlgorithm` and `DummyMARLAlgorithm`

These are minimal implementations of `SingleAgentAlgorithm` and `MultiAgentAlgorithm` respectively, used for testing the core functionalities of the algorithm base classes without the overhead of a full RL algorithm implementation [tests/test_algorithms/test_base.py:182-197]().

```mermaid
graph TD
    subgraph "tests/conftest.py"
        A[pytest_collection_modifyitems] --> B{Pin GPU/vLLM tests to specific xdist workers}
        C[Environment Variable Setup] --> D{Set COVERAGE_FILE, TORCHINDUCTOR_CACHE_DIR, HF_HUB_OFFLINE, MASTER_PORT}
        E[Gym Environment Registration] --> F[Register "DummyImage-v0"]
        G[Distributed Environment Cleanup] --> H[_reset_distributed_env]
    end

    subgraph "tests/test_algorithms/test_base.py"
        I[mlp_config]
        J[cnn_config]
        K[multi_input_config]
        L[single_level_net_config]
        M[homogeneous_group_net_config]
        N[homogeneous_agent_net_config]
        O[mixed_group_net_config]
        P[mixed_agent_net_config]
        Q[heterogeneous_agent_net_config]
        R[homogeneous_agent]
        S[mixed_agent]
        T[heterogeneous_agent]
        U[DummyRLAlgorithm]
        V[DummyMARLAlgorithm]
    end

    B -- Prevents conflicts --> C
    H -- Clears state for --> C
    I -- Used by --> L, M, N, O, P, Q
    J -- Used by --> O, P, Q
    K -- Used by --> Q
    R, S, T -- Instantiate --> V
    U, V -- Inherit from --> "agilerl.algorithms.core.SingleAgentAlgorithm"
    V -- Inherit from --> "agilerl.algorithms.core.MultiAgentAlgorithm"
```
**Diagram: `conftest.py` and `test_base.py` Fixtures and Hooks**

Sources:
*   [tests/conftest.py:1-717]()
*   [tests/test_algorithms/test_base.py:31-179]()
*   [tests/test_algorithms/test_base.py:182-197]()

## Helper Functions

The `tests/helper_functions.py` file [tests/helper_functions.py:1-712]() contains a collection of utility functions used across various tests.

*   `build_from_spec()`: A helper to build algorithms from a specification using the appropriate builder, packing runtime arguments [tests/helper_functions.py:34-39]().
*   `skip_torch_compile_on_windows_cpu`: A pytest marker to skip `torch.compile` tests on Windows CPU, as it requires MSVC [tests/helper_functions.py:42-45]().
*   `assert_state_dicts_equal()`: Compares two PyTorch state dictionaries for equality, including checks for keys, shapes, and tensor values using `torch.allclose` [tests/helper_functions.py:48-90]().
*   `assert_not_equal_state_dict()`: Asserts that two state dictionaries are *not* equal, by attempting to call `assert_state_dicts_equal` and catching the `AssertionError` [tests/helper_functions.py:92-115]().
*   `check_equal_params_ind()`: Checks if parameters of two `nn.Module` or `EvolvableModule` instances are equal, handling cases where sizes might differ due to mutation by comparing overlapping slices [tests/helper_functions.py:118-143]().
*   `unpack_network()`: Recursively unpacks an `nn.Sequential` model into a flat list of layers [tests/helper_functions.py:146-157]().
*   `check_models_same()`: Compares two `nn.Module` instances to check if their parameters are identical [tests/helper_functions.py:160-164]().
*   `generate_random_box_space()`, `generate_discrete_space()`, `generate_multidiscrete_space()`: Functions to create various Gymnasium observation and action spaces [tests/helper_functions.py:167-185]().
*   `generate_dict_or_tuple_space()`, `gen_multi_agent_dict_or_tuple_spaces()`, `generate_multi_agent_box_spaces()`, `generate_multi_agent_discrete_spaces()`, `generate_multi_agent_multidiscrete_spaces()`: Functions to generate more complex, nested, or multi-agent Gymnasium spaces [tests/helper_functions.py:188-202]().

```mermaid
graph TD
    subgraph "tests/helper_functions.py"
        A[build_from_spec] --> B{Select Builder and Build Algorithm}
        C[skip_torch_compile_on_windows_cpu] --> D{Pytest Marker}
        E[assert_state_dicts_equal] --> F{Compare PyTorch State Dicts}
        G[assert_not_equal_state_dict] --> H{Assert State Dicts Not Equal}
        I[check_equal_params_ind] --> J{Compare Module Parameters (with slicing)}
        K[unpack_network] --> L{Flatten nn.Sequential}
        M[check_models_same] --> N{Compare Module Parameters for Identity}
        O[generate_random_box_space] --> P{Create Box Space}
        Q[generate_discrete_space] --> R{Create Discrete Space}
        S[generate_multidiscrete_space] --> T{Create MultiDiscrete Space}
        U[generate_dict_or_tuple_space] --> V{Create Dict/Tuple Space}
        W[gen_multi_agent_dict_or_tuple_spaces] --> X{Create Multi-Agent Dict/Tuple Spaces}
        Y[generate_multi_agent_box_spaces] --> Z{Create Multi-Agent Box Spaces}
        AA[generate_multi_agent_discrete_spaces] --> BB{Create Multi-Agent Discrete Spaces}
        CC[generate_multi_agent_multidiscrete_spaces] --> DD{Create Multi-Agent MultiDiscrete Spaces}
    end

    B -- Uses --> "agilerl.builders.select_builder"
    H -- Calls --> E
    J -- Used in mutation tests --> "agilerl.hpo.mutation_utils"
    P, R, T, V, X, Z, BB, DD -- Used to create --> "gymnasium.spaces"
```
**Diagram: Helper Functions and Their Roles**

Sources:
*   [tests/helper_functions.py:1-712]()

## `tiny_llm` Assets

The `tests/assets/tiny_llm/` directory [tests/assets/tiny_llm/]() contains a minimal LLM model and its associated tokenizer configuration. This asset is crucial for running LLM-related tests quickly and efficiently without requiring large model downloads.

*   `config.json`: Model configuration.
*   `generation_config.json`: Configuration for text generation.
*   `model.safetensors`: The model weights in safetensors format.
*   `tokenizer.json`: Tokenizer configuration.

These assets are loaded by fixtures like `model_factory` [tests/test_algorithms/test_llms/conftest.py:112-114]() in `tests/test_algorithms/test_llms/conftest.py` to instantiate `AutoModelForCausalLM` or `AutoModelForCausalLMWithValueHead` for testing LLM algorithms.

```mermaid
graph TD
    subgraph "LLM Testing Workflow"
        A["tests/assets/tiny_llm/"] --> B["config.json"]
        A --> C["generation_config.json"]
        A --> D["model.safetensors"]
        A --> E["tokenizer.json"]
        F["tests/test_algorithms/test_llms/conftest.py::model_factory"] --> G["transformers.AutoModelForCausalLM.from_pretrained()"]
        F --> H["agilerl.utils.ppo_value_head.AutoModelForCausalLMWithValueHead.from_pretrained()"]
        G -- Loads --> B, C, D, E
        H -- Loads --> B, C, D, E
        G, H --> I["LLM Algorithm Tests"]
    end
```
**Diagram: `tiny_llm` Asset Usage**

Sources:
*   `tests/assets/tiny_llm/` directory structure
*   [tests/test_algorithms/test_llms/conftest.py:85-109]()

## LLM Test Fixtures in `tests/test_algorithms/test_llms/conftest.py`

This `conftest.py` file [tests/test_algorithms/test_llms/conftest.py:1-114]() provides fixtures specifically for LLM-related tests.

*   `_cuda_bf16_available()`: A helper function to check if BF16 is supported on the current CUDA device, guarding against `RuntimeError` if no CUDA device is visible [tests/test_algorithms/test_llms/conftest.py:20-34]().
*   `cleanup_after_test()`: An autouse fixture that performs GPU memory cleanup and distributed environment teardown after each test. It specifically handles vLLM distributed cleanup and `torch.distributed` process group destruction [tests/test_algorithms/test_llms/conftest.py:37-71]().
*   `set_seed()`: An autouse fixture to set random seeds for `torch`, `numpy`, and `random` for reproducibility across tests [tests/test_algorithms/test_llms/conftest.py:74-83]().
*   `generate_model()`: A function wrapped by the `model_factory` fixture that loads a Hugging Face `AutoModelForCausalLM` or `AutoModelForCausalLMWithValueHead` from `pretrained_model_name_or_path` (typically `tiny_llm`). It configures `torch_dtype` based on BF16 availability and enables gradient checkpointing [tests/test_algorithms/test_llms/conftest.py:85-109]().
*   `model_factory`: A pytest fixture that returns the `generate_model` function [tests/test_algorithms/test_llms/conftest.py:112-114]().

## Subprocess Runner

The `tests/subprocess_runner.py` script [tests/subprocess_runner.py:1-249]() is a lightweight test runner designed to execute individual test functions in isolated subprocesses. This is particularly useful for tests that require a clean environment, such as distributed training tests, or to avoid `pytest` overhead for specific scenarios.

It handles:
*   Parsing command-line arguments for module path, test function name, parameters, and required fixtures [tests/subprocess_runner.py:189-197]().
*   Setting up distributed environment variables (`MASTER_ADDR`, `MASTER_PORT`, `RANK`, `WORLD_SIZE`, etc.) using `setup_distributed_env()` [tests/subprocess_runner.py:51-61]().
*   Setting common test environment variables with `setup_test_env_vars()` [tests/subprocess_runner.py:64-70]().
*   Setting random seeds with `set_seed()` [tests/subprocess_runner.py:73-82]().
*   Waiting for GPU memory to clear with `wait_for_gpu_memory()` [tests/subprocess_runner.py:85-93]().
*   Resolving and providing necessary fixtures (e.g., `distributed_env`, `model_factory`, `tmpdir`) to the test function [tests/subprocess_runner.py:140-185]().
*   Performing cleanup after the test, mirroring the `conftest.py` autouse fixtures for vLLM and `torch.distributed` [tests/subprocess_runner.py:96-111]().

```mermaid
graph TD
    A[subprocess_runner.py] --> B{Parse Arguments: --module, --test, --params, --fixtures}
    B --> C[Import Test Module]
    B --> D[setup_test_env_vars()]
    B --> E[set_seed()]
    B --> F[wait_for_gpu_memory()]
    B --> G[resolve_fixtures()]
    G -- If "distributed_env" --> H[setup_distributed_env()]
    G -- If "model_factory" --> I[tests.test_algorithms.test_llms.conftest.generate_model]
    G -- If "tmpdir" --> J[tempfile.mkdtemp()]
    C, G --> K[Execute Test Function with Resolved Fixtures and Params]
    K --> L[cleanup_after_test()]
    L -- Cleans up --> H, I
```
**Diagram: Subprocess Runner Workflow**

Sources:
*   [tests/subprocess_runner.py:1-249]()

## FSDP2 Offload Validation

The `tests/test_algorithms/test_fsdp2_offload_units.py` file [tests/test_algorithms/test_fsdp2_offload_units.py:1-2387]() contains tests specifically for validating the FSDP2 wrap, gather, and optimizer offload functionalities.

*   `_make_wrap_stub()`: Creates a minimal `LLMAlgorithm` stub for testing `LLMAlgorithm.wrap_models` [tests/test_algorithms/test_fsdp2_offload_units.py:41-64]().
*   `TestLLMWrapModelsOffloadValidation`: Contains tests that validate the configuration-time checks within `LLMAlgorithm.wrap_models` for FSDP2 offload flags. It ensures that mutually exclusive flags raise errors and that `cpu_offload` is only allowed with colocated vLLM [tests/test_algorithms/test_fsdp2_offload_units.py:67-141](). It also verifies that the optimizer is correctly wrapped with `CPUOffloadOptimizer` when `optim_cpu_offload` is enabled [tests/test_algorithms/test_fsdp2_offload_units.py:109-141]().
*   `TestUntiedLmHeadNoReshard`: Tests the behavior of `_shard_embed_and_lm_head` in `agilerl.distributed.fsdp` to ensure that an untied `lm_head` disables `reshard_after_forward` [tests/test_algorithms/test_fsdp2_offload_units.py:144-179]().
*   `TestGatherLayer`: Tests the `gather_layer` functionality, ensuring that DTensors are materialized and moved to the correct device [tests/test_algorithms/test_fsdp2_offload_units.py:187-198]().

The `agilerl/distributed/fsdp.py` module [agilerl/distributed/fsdp.py:1-1709]() provides the core FSDP2 utilities, including:
*   `canonical_fsdp_param_fqn()`: Maps a live checkpoint-wrapped FQN to its pre-wrap state-dict key [agilerl/distributed/fsdp.py:66-74]().
*   `reshard_fsdp_modules()`: Returns FSDP2 units to a sharded state after operations like Hugging Face `generate` [agilerl/distributed/fsdp.py:90-101]().
*   `set_full_model_state_dict()`: Scatters a full (unsharded) state dictionary onto an FSDP2-sharded model, handling both DTensors and plain parameters [agilerl/distributed/fsdp.py:104-143]().
*   `_write_full_tensor()`: Copies a full tensor into a plain parameter or an FSDP2 DTensor shard [agilerl/distributed/fsdp.py:146-153]().
*   `materialize_dtensors()`: A context manager to all-gather `DTensor` shards to dense locals without swapping module parameters [agilerl/distributed/fsdp.py:167-188]().
*   `parameter_owners()`: Identifies the owner module for a given set of parameters [agilerl/distributed/fsdp.py:190-193]().

The `agilerl/distributed/fsdp_meta.py` module [agilerl/distributed/fsdp_meta.py:1-79]() provides utilities for restoring model state after FSDP `to_empty` operations:
*   `restore_after_to_empty()`: Re-ties input/output embeddings that `to_empty` might untie [agilerl/distributed/fsdp_meta.py:28-52]().
*   `init_rope_buffers()`: Fills RoPE frequency buffers after a meta-device safetensors load, as these are non-persistent [agilerl/distributed/fsdp_meta.py:55-79]().

```mermaid
graph TD
    subgraph "FSDP2 Offload Testing"
        A["tests/test_algorithms/test_fsdp2_offload_units.py"] --> B["_make_wrap_stub()"]
        B --> C["TestLLMWrapModelsOffloadValidation"]
        C -- Validates FSDPConfig --> D["agilerl.algorithms.core.base.LLMAlgorithm.wrap_models()"]
        D -- Uses --> E["agilerl.distributed.runtime.materialize_fsdp2_from_cpu_state"]
        D -- May wrap optimizer with --> F["agilerl.distributed.CPUOffloadOptimizer"]

        A --> G["TestUntiedLmHeadNoReshard"]
        G -- Tests --> H["agilerl.distributed.fsdp._shard_embed_and_lm_head"]

        A --> I["TestGatherLayer"]
        I -- Tests --> J["agilerl.distributed.fsdp.gather_layer"]
    end

    subgraph "agilerl.distributed.fsdp.py"
        H --> K["fully_shard()"]
        J --> L["materialize_dtensors()"]
        M["set_full_model_state_dict()"] -- Uses --> N["_write_full_tensor()"]
        N -- Handles --> O["torch.distributed.tensor.DTensor"]
        P["canonical_fsdp_param_fqn()"]
        Q["reshard_fsdp_modules()"]
    end

    subgraph "agilerl.distributed.fsdp_meta.py"
        R["restore_after_to_empty()"]
        S["init_rope_buffers()"]
    end

    D -- Interacts with --> M, Q
    E -- Interacts with --> R, S
```
**Diagram: FSDP2 Offload Testing and Related Modules**

Sources:
*   [tests/test_algorithms/test_fsdp2_offload_units.py:1-198]()
*   [agilerl/distributed/fsdp.py:1-193]()
*   [agilerl/distributed/fsdp_meta.py:1-79]()

---

# Page: Release, Packaging and Docs Build

# Release, Packaging and Docs Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-release.yml](.github/workflows/publish-release.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [agilerl-arena/agilerl/arena/output.py](agilerl-arena/agilerl/arena/output.py)
- [agilerl-arena/pyproject.toml](agilerl-arena/pyproject.toml)
- [agilerl-arena/tests/test_output.py](agilerl-arena/tests/test_output.py)
- [docs/_static/css/custom.css](docs/_static/css/custom.css)
- [docs/_static/js/expand_sidebar.js](docs/_static/js/expand_sidebar.js)
- [docs/_static/logo_teal.png](docs/_static/logo_teal.png)
- [docs/_static/logo_white.png](docs/_static/logo_white.png)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.txt](docs/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [scripts/await_pypi_dependency.py](scripts/await_pypi_dependency.py)
- [scripts/ci_status.py](scripts/ci_status.py)
- [scripts/fetch_arena_internal_dist.py](scripts/fetch_arena_internal_dist.py)
- [scripts/previous_spoke_tag.py](scripts/previous_spoke_tag.py)
- [scripts/spoke_release_notes.py](scripts/spoke_release_notes.py)
- [uv.lock](uv.lock)

</details>



This page details the release and packaging process for the AgileRL library and its companion `agilerl-arena` package, including dependency management with `uv` and `pyproject.toml`, the dual-package publishing workflow to PyPI, and the Sphinx-based documentation build process configured for Read the Docs.

## Dependency Management and Packaging

AgileRL uses `pyproject.toml` for project metadata and dependency management, leveraging `uv` as its package manager. This setup ensures consistent and reproducible builds across development and production environments.

### `pyproject.toml` Configuration

The `pyproject.toml` file [pyproject.toml:1-217]() defines the core project metadata, dependencies, and build system.

- **Project Metadata**: Basic information like `name` (`agilerl`), `description`, `authors`, `license`, and `requires-python` are specified [pyproject.toml:1-10]().
- **Core Dependencies**: The `dependencies` section lists all packages required for the main `agilerl` library [pyproject.toml:11-45]().
- **Optional Dependencies**: `project.optional-dependencies` defines groups of extra dependencies for specific functionalities, such as `box2d`, `cpu`, `cpu-llm`, `vllm`, and `llm` (which combines `cpu-llm` and `vllm`) [pyproject.toml:47-73](). The `all` extra includes `box2d` and `llm` [pyproject.toml:71-73]().
- **Development and Documentation Dependencies**: `dependency-groups` are used to separate `dev` dependencies (for testing) [pyproject.toml:76-83]() and `docs` dependencies (for building documentation) [pyproject.toml:84-97]().
- **`uv` Workspace and Sources**: The `[tool.uv.workspace]` section declares `agilerl-arena` as a member of the `uv` workspace [pyproject.toml:99-100](). `[tool.uv.sources]` configures `torch` to use a specific PyTorch CPU index for the `cpu` extra [pyproject.toml:103-106](), and `[[tool.uv.index]]` explicitly defines the `pytorch-cpu` index URL [pyproject.toml:108-111]().
- **`uv` Conflicts and Overrides**: `[tool.uv.conflicts]` specifies mutually exclusive optional dependency groups, such as `cpu` with `vllm` or `llm` [pyproject.toml:179-188](). `uv` also handles specific build issues, like the `box2d-py` dependency on `swig` [pyproject.toml:189-196](), and provides `override-dependencies` for transitive pin issues, such as the `nvidia-nccl-cu13` version requirement for `torch` [pyproject.toml:198-208]().
- **Build System**: `hatchling` and `hatch-vcs` are used as the build backend [pyproject.toml:155-157](). `hatch-vcs` dynamically determines the package version from Git tags [pyproject.toml:158-176]().
- **Wheel and sdist Configuration**: `[tool.hatch.build.targets.wheel]` and `[tool.hatch.build.targets.sdist]` define which files are included in the wheel and source distribution packages, respectively. For `agilerl`, the `agilerl/arena` directory is excluded from the main package [pyproject.toml:210-217]().

The `agilerl-arena` package has its own `pyproject.toml` [agilerl-arena/pyproject.toml:1-58]() which defines its specific dependencies and build targets, ensuring it can be built and distributed independently. It also uses `hatch-vcs` for versioning, with a `tag_regex` specific to `agilerl-arena` tags [agilerl-arena/pyproject.toml:39]().

### `uv.lock` for Reproducible Environments

The `uv.lock` file [uv.lock:1-90]() is generated by `uv` and provides a fully reproducible dependency graph. It pins the exact versions of all direct and transitive dependencies, including their hashes and download URLs. This ensures that anyone installing the project with `uv` will get the exact same set of packages, preventing "works on my machine" issues.

- **Version and Requirements**: The lock file specifies the `version` of the lock format, a `revision` number, and the `requires-python` range [uv.lock:1-3]().
- **Resolution Markers**: `resolution-markers` capture the specific Python versions and platforms for which the lock file was generated, allowing `uv` to resolve platform-specific dependencies correctly [uv.lock:4-20]().
- **Conflicts**: The `conflicts` section mirrors the `pyproject.toml` conflicts, ensuring `uv` respects these constraints during resolution [uv.lock:21-27]().
- **Manifest and Overrides**: The `manifest` lists the workspace members (`agilerl` and `agilerl-arena`) [uv.lock:29-33]() and `overrides` for specific packages, like `nvidia-nccl-cu13` [uv.lock:34]().
- **Package Entries**: Each `[[package]]` entry details a specific dependency, including its `name`, `version`, `source`, `dependencies`, `sdist` information (URL, hash, size), and `wheels` information (URL, hash, size) [uv.lock:36-90](). This comprehensive detail allows `uv` to perform fast and reliable installations.

```mermaid
graph TD
    A[pyproject.toml] --> B{uv resolve};
    B --> C[uv.lock];
    C --> D[uv install];
    D --> E[Reproducible Environment];

    subgraph "pyproject.toml"
        A1[project.name="agilerl"]
        A2[dependencies]
        A3[project.optional-dependencies]
        A4[dependency-groups.dev]
        A5[dependency-groups.docs]
        A6[tool.uv.workspace]
        A7[tool.uv.sources]
        A8[tool.uv.conflicts]
        A9[tool.hatch.version]
        A10[tool.hatch.build.targets.wheel]
        A11[tool.hatch.build.targets.sdist]
    end

    subgraph "uv.lock"
        C1[version]
        C2[requires-python]
        C3[resolution-markers]
        C4[conflicts]
        C5[manifest]
        C6[overrides]
        C7[package entries]
    end

    A -- "Defines project metadata, dependencies, build config" --> B;
    B -- "Generates exact dependency graph" --> C;
    C -- "Installs pinned dependencies" --> D;
    D -- "Ensures consistent environment" --> E;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#fcf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#9cf,stroke:#333,stroke-width:2px
```
**Diagram: `pyproject.toml` and `uv.lock` Workflow**
Sources: [pyproject.toml:1-217](), [uv.lock:1-90]()

## Dual-Package Publish Workflow

AgileRL employs a dual-package publishing workflow for `agilerl` and `agilerl-arena`. This process is orchestrated by a GitHub Actions workflow defined in `.github/workflows/publish-release.yml` [publish-release.yml:1-175](). The workflow ensures that both packages are released to PyPI in a controlled and verified manner.

### Release Trigger and Permissions

The workflow is triggered by `push` events on specific Git tags: `v*` for the main `agilerl` package and `agilerl-arena/v*` for the `agilerl-arena` package [publish-release.yml:28-29](). It can also be manually triggered via `workflow_dispatch` to backfill missing versions or retry failed runs [publish-release.yml:30-31]().
Permissions are carefully managed, granting `contents: read` and `id-token: write` for OIDC authentication with AWS CodeArtifact and PyPI Trusted Publishing [publish-release.yml:33-34](), [publish-release.yml:45-47](), [publish-release.yml:157-160]().

### `fetch` Job

The `fetch` job [publish-release.yml:41-151]() is responsible for identifying the package to be released and downloading its distribution artifacts from an internal AWS CodeArtifact repository.

1.  **Resolve Tag**: This step parses the Git tag to determine the `package` name (`agilerl` or `agilerl-arena`), `version`, and `dist_name` [publish-release.yml:54-83]().
2.  **Previous Same-Family Tag**: The `scripts/previous_spoke_tag.py` script is used to find the previous release tag for the same package family [publish-release.yml:91-105]().
3.  **AWS Credentials**: AWS credentials are configured using OIDC to assume a read-only IAM role (`AWS_CODEARTIFACT_READ_ROLE_ARN`) for accessing CodeArtifact [publish-release.yml:117-127]().
4.  **Fetch Internal Dist**: The `scripts/fetch_arena_internal_dist.py` script [scripts/fetch_arena_internal_dist.py:1-333]() downloads the `sdist` and `wheel` files for the specified package and version from the internal CodeArtifact repository [publish-release.yml:128-143](). This script includes checks to ensure the package version exists and has an `INTERNAL` origin type, preventing accidental publication of external dependencies [scripts/fetch_arena_internal_dist.py:87-97](). It also verifies SHA256 hashes of the downloaded assets [scripts/fetch_arena_internal_dist.py:128-138]().
5.  **Upload Dist**: The fetched distribution files are uploaded as a GitHub Actions artifact named `pypi-dist` [publish-release.yml:145-150]().

### `publish` Job

The `publish` job [publish-release.yml:153-175]() takes the artifacts from the `fetch` job and publishes them to PyPI.

1.  **Download Dist**: The `pypi-dist` artifact is downloaded [publish-release.yml:168-172]().
2.  **Install `uv`**: The `uv` package manager is installed [publish-release.yml:174-175]().
3.  **Publish to PyPI**: (Not shown in provided snippet, but implied by the workflow name and `environment: pypi`) `uv publish` is used to upload the `sdist` and `wheel` files to PyPI. This step leverages PyPI Trusted Publishing via OIDC.

```mermaid
graph TD
    A[Push Git Tag] --> B{Tag Type?};

    B -- "vX.Y.Z" --> C[Package: agilerl];
    B -- "agilerl-arena/vX.Y.Z" --> D[Package: agilerl-arena];

    C --> E[fetch Job];
    D --> E;

    subgraph "fetch Job"
        E1[Resolve Tag: package, version]
        E2[Find Previous Tag]
        E3[Configure AWS Credentials (OIDC)]
        E4[Call scripts/fetch_arena_internal_dist.py]
        E5[Download sdist/wheel from CodeArtifact]
        E6[Upload dist as GitHub Artifact]
    end

    E --> F[publish Job];

    subgraph "publish Job"
        F1[Download GitHub Artifact]
        F2[Install uv]
        F3[Publish to PyPI (uv publish)]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#fcf,stroke:#333,stroke-width:2px
    style F fill:#9cf,stroke:#333,stroke-width:2px
```
**Diagram: Dual-Package PyPI Publish Workflow**
Sources: [publish-release.yml:1-175](), [scripts/fetch_arena_internal_dist.py:1-333]()

## Sphinx Documentation Build and Read the Docs Configuration

The AgileRL documentation is built using Sphinx and hosted on Read the Docs. The configuration for this process is defined in `docs/conf.py` and `.readthedocs.yaml`.

### Sphinx Configuration (`docs/conf.py`)

The `docs/conf.py` file [docs/conf.py:1-103]() is the main configuration file for Sphinx.

-   **Project Information**: Defines basic project details like `project`, `copyright`, `author`, `release`, and `version` [docs/conf.py:12-17]().
-   **Extensions**: A wide range of Sphinx extensions are enabled to enhance documentation capabilities, including:
    -   `sphinx.ext.autodoc`: For automatic documentation from docstrings.
    -   `sphinxcontrib.autodoc_pydantic`: Specifically for documenting Pydantic models, ensuring field descriptions, constraints, and defaults are shown [docs/conf.py:58-66]().
    -   `sphinx.ext.autosummary`: For generating summary tables.
    -   `sphinx.ext.intersphinx`: For linking to documentation of other projects (e.g., Python, Sphinx) [docs/conf.py:41-44]().
    -   `sphinx_copybutton`: Adds a "copy" button to code blocks.
    -   `sphinx_design`, `sphinx_tabs.tabs`, `sphinx_toolbox.collapse`: For improved layout and interactive elements.
    -   `agilerl_directives`: Custom directives specific to AgileRL.
    -   `sphinx_github_changelog`: For integrating a changelog from GitHub.
    -   `notfound.extension`: For handling 404 pages [docs/conf.py:90-101]().
    -   `sphinxcontrib.googleanalytics`: For tracking usage [docs/conf.py:36-39]().
-   **HTML Output**: Configures the HTML theme (`furo`) [docs/conf.py:68](), custom CSS (`_static/css/custom.css`) [docs/conf.py:70](), and JavaScript (`_static/js/expand_sidebar.js`) [docs/conf.py:71](). It also sets light and dark mode logos [docs/conf.py:75-76]() and custom CSS variables for branding colors [docs/conf.py:80-87]().
-   **Pygments Styling**: Defines `pygments_style` for code highlighting [docs/conf.py:51-52]().

### Read the Docs Configuration (`.readthedocs.yaml`)

The `.readthedocs.yaml` file [readthedocs.yaml:1-33]() configures how Read the Docs builds the documentation.

-   **Version**: Specifies the configuration file version [readthedocs.yaml:7]().
-   **Build Environment**: Sets the operating system (`ubuntu-22.04`), Python version (`3.10`), and additional system packages (`graphviz`) required for the build [readthedocs.yaml:10-15]().
-   **Sphinx Configuration**: Points to the Sphinx configuration file `docs/conf.py` [readthedocs.yaml:18-19]().
-   **Python Installation**: Instructs Read the Docs to install dependencies:
    -   From `docs/requirements.txt` [readthedocs.yaml:28](). This file lists Sphinx extensions and themes [docs/requirements.txt:1-10]().
    -   The main `agilerl` package itself, using `pip install .` with the `llm` extra requirements [readthedocs.yaml:29-32](). This ensures that all necessary code and its dependencies are available for `autodoc` to generate API reference documentation.

```mermaid
graph TD
    A[docs/conf.py] --> B{Sphinx Build};
    C[.readthedocs.yaml] --> B;
    D[docs/requirements.txt] --> C;
    E[pyproject.toml] --> C;

    subgraph "docs/conf.py"
        A1[Project Info]
        A2[Extensions: autodoc, autodoc_pydantic, intersphinx, etc.]
        A3[HTML Theme: Furo]
        A4[Custom CSS/JS]
        A5[Pydantic Model Display Options]
    end

    subgraph ".readthedocs.yaml"
        C1[Build OS: ubuntu-22.04]
        C2[Python Version: 3.10]
        C3[Sphinx Config: docs/conf.py]
        C4[Python Install: docs/requirements.txt]
        C5[Python Install: . (with llm extra)]
    end

    B --> F[Generated Documentation];
    F --> G[Read the Docs Hosting];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#fcf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#9cf,stroke:#333,stroke-width:2px
    style G fill:#9cf,stroke:#333,stroke-width:2px
```
**Diagram: Sphinx Docs Build and Read the Docs Configuration**
Sources: [docs/conf.py:1-103](), [.readthedocs.yaml:1-32](), [docs/requirements.txt:1-10](), [pyproject.toml:84-97]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/reusable-linux.yml](.github/workflows/reusable-linux.yml)
- [.github/workflows/reusable-type-checks.yml](.github/workflows/reusable-type-checks.yml)
- [README.md](README.md)
- [agilerl/algorithms/core/base.py](agilerl/algorithms/core/base.py)
- [agilerl/algorithms/dpo.py](agilerl/algorithms/dpo.py)
- [agilerl/algorithms/grpo.py](agilerl/algorithms/grpo.py)
- [agilerl/algorithms/ppo_llm.py](agilerl/algorithms/ppo_llm.py)
- [agilerl/algorithms/reinforce_llm.py](agilerl/algorithms/reinforce_llm.py)
- [agilerl/algorithms/sft.py](agilerl/algorithms/sft.py)
- [agilerl/hpo/mutation.py](agilerl/hpo/mutation.py)
- [agilerl/protocols.py](agilerl/protocols.py)
- [agilerl/utils/algo_utils.py](agilerl/utils/algo_utils.py)
- [agilerl/utils/llm_utils.py](agilerl/utils/llm_utils.py)
- [agilerl/utils/utils.py](agilerl/utils/utils.py)
- [docs/get_started/index.rst](docs/get_started/index.rst)
- [tests/test_algorithms/test_core_base.py](tests/test_algorithms/test_core_base.py)
- [tests/test_algorithms/test_llms/test_dpo.py](tests/test_algorithms/test_llms/test_dpo.py)
- [tests/test_algorithms/test_llms/test_grpo.py](tests/test_algorithms/test_llms/test_grpo.py)
- [tests/test_check_extras.py](tests/test_check_extras.py)
- [tests/test_hpo/test_mutation.py](tests/test_hpo/test_mutation.py)
- [tests/test_utils/test_algo_utils.py](tests/test_utils/test_algo_utils.py)
- [tests/test_utils/test_llm_utils.py](tests/test_utils/test_llm_utils.py)

</details>



This page defines key terms, jargon, and abbreviations specific to the AgileRL codebase. It aims to provide a clear understanding of the concepts and their implementation within the framework, with direct references to the relevant code.

## Core Concepts

### EvolvableAlgorithm
The base class for all RL algorithms in AgileRL that can undergo evolutionary hyperparameter optimization (HPO). It provides common interfaces for agent initialization, learning, and checkpointing.
Sources: [agilerl/algorithms/core/base.py:1-6398]()

### LLMAlgorithm
A specialized subclass of `EvolvableAlgorithm` designed for Large Language Model (LLM) post-training algorithms. It extends the base functionality with LLM-specific features like tokenization, generation, and LoRA integration.
Sources: [agilerl/algorithms/core/base.py:1-6398]()

### Mutations
The central class responsible for applying evolutionary mutations to a population of `EvolvableAlgorithm` agents. It orchestrates various mutation types, including architecture, parameter, activation, and RL hyperparameter mutations.
Sources: [agilerl/hpo/mutation.py:59-121]()

#### Mutation Types

AgileRL supports several types of mutations to evolve agents:

*   **Architecture Mutation**: Modifies the neural network structure by adding layers or nodes. Weights are preserved where possible, and new capacity is initialized to maintain function.
    Sources: [agilerl/hpo/mutation.py:65-67]()
*   **Parameter Mutation**: Applies Gaussian noise to network weights, often preceded by a reset of dormant neurons using ReGraMa.
    Sources: [agilerl/hpo/mutation.py:68-69]()
*   **Activation Layer Mutation**: Changes the activation function of network layers.
    Sources: [agilerl/hpo/mutation.py:70-71]()
*   **RL Hyperparameter Mutation**: Adjusts learning hyperparameters such as learning rate or batch size.
    Sources: [agilerl/hpo/mutation.py:72-73]()

**Mutation Process Flow**
```mermaid
graph TD
    A[Mutations.mutation()] --> B{Sample Mutation Type};
    B -- "Architecture" --> C[Mutations._architecture_mutation()];
    B -- "Parameters" --> D[Mutations._parameters_mutation()];
    B -- "Activation" --> E[Mutations._activation_mutation()];
    B -- "RL Hyperparameter" --> F[Mutations._rl_hp_mutation()];
    B -- "No Mutation" --> G[Return Original Agent];
    C --> H[Modify Network Architecture];
    D --> I[Apply Gaussian Noise to Weights];
    E --> J[Change Activation Function];
    F --> K[Adjust RL Hyperparameters];
    H --> L[Return Mutated Agent];
    I --> L;
    J --> L;
    K --> L;
```
Sources: [agilerl/hpo/mutation.py:59-121]()

### Population
A collection of `EvolvableAlgorithm` agents that undergo evolutionary processes. The `Population` class manages the agents, their fitness scores, and facilitates operations like selection and mutation.
Sources: [agilerl/utils/utils.py:50-50]()

### Tournament Selection
A selection strategy used in evolutionary algorithms where agents compete in tournaments, and the winners are chosen for the next generation. AgileRL's implementation supports elitism and multi-frequency PBT subpopulations.
Sources: [agilerl/hpo/tournament.py](), [agilerl/utils/utils.py:48-48]()

## Algorithms

### Classic RL Algorithms

AgileRL provides implementations for a variety of classic Reinforcement Learning algorithms.

*   **DQN (Deep Q-Network)**: An off-policy, value-based algorithm for discrete action spaces.
    Sources: [agilerl/algorithms/dqn.py]()
*   **Rainbow DQN**: An extension of DQN incorporating several improvements like Double DQN, Prioritized Replay, Dueling Networks, Multi-step Learning, and Distributional RL.
    Sources: [agilerl/algorithms/rainbow_dqn.py]()
*   **DDPG (Deep Deterministic Policy Gradient)**: An off-policy, actor-critic algorithm for continuous action spaces.
    Sources: [agilerl/algorithms/ddpg.py]()
*   **TD3 (Twin Delayed DDPG)**: An extension of DDPG that addresses overestimation bias and improves robustness.
    Sources: [agilerl/algorithms/td3.py]()
*   **PPO (Proximal Policy Optimization)**: An on-policy, actor-critic algorithm known for its stability and performance.
    Sources: [agilerl/algorithms/ppo.py]()
*   **CQN (Categorical Q-Network)**: A distributional RL algorithm that models the full distribution of returns.
    Sources: [agilerl/algorithms/cqn.py]()

### Multi-Agent RL Algorithms

*   **MADDPG (Multi-Agent Deep Deterministic Policy Gradient)**: An extension of DDPG for multi-agent environments.
    Sources: [agilerl/algorithms/maddpg.py]()
*   **MATD3 (Multi-Agent Twin Delayed DDPG)**: An extension of TD3 for multi-agent environments.
    Sources: [agilerl/algorithms/matd3.py]()
*   **IPPO (Independent Proximal Policy Optimization)**: Applies PPO independently to each agent in a multi-agent setting.
    Sources: [agilerl/algorithms/ippo.py]()

### Offline RL Algorithms

*   **CQL (Conservative Q-Learning)**: An offline RL algorithm that aims to prevent Q-value overestimation by penalizing Q-values of actions not present in the dataset.
    Sources: [agilerl/algorithms/cql.py]()
*   **ILQL (Implicit Q-Learning)**: An offline RL algorithm that learns a Q-function and a policy implicitly from a dataset.
    Sources: [agilerl/algorithms/ilql.py]()

### Contextual Bandits

*   **NeuralUCB (Neural Upper Confidence Bound)**: A neural network-based approach for contextual bandit problems using the UCB exploration strategy.
    Sources: [agilerl/algorithms/neural_ucb.py]()
*   **NeuralTS (Neural Thompson Sampling)**: A neural network-based approach for contextual bandit problems using the Thompson Sampling exploration strategy.
    Sources: [agilerl/algorithms/neural_ts.py]()

### LLM Post-Training Algorithms

AgileRL offers a comprehensive suite of algorithms for fine-tuning Large Language Models.

*   **SFT (Supervised Fine-Tuning)**: A foundational step in LLM post-training, where the model is fine-tuned on a dataset of high-quality examples.
    Sources: [agilerl/algorithms/sft.py]()
*   **DPO (Direct Preference Optimization)**: An algorithm that directly optimizes a policy to align with human preferences, bypassing the need for a reward model.
    Sources: [agilerl/algorithms/dpo.py]()
*   **GRPO (Group Relative Policy Optimization)**: An LLM-specific RL algorithm for fine-tuning, focusing on group-wise policy optimization.
    Sources: [agilerl/algorithms/grpo.py:170-173]()
*   **GSPO (Group Symmetric Policy Optimization)**: A variant of GRPO that emphasizes symmetric policy updates.
    Sources: [agilerl/algorithms/gspo.py]()
*   **CISPO (Clipped Importance Sampled Policy Optimization)**: An LLM-specific RL algorithm that uses clipped importance sampling for stable updates.
    Sources: [agilerl/algorithms/cispo.py]()
*   **LLMPPO (LLM Proximal Policy Optimization)**: An adaptation of PPO for LLM fine-tuning.
    Sources: [agilerl/algorithms/ppo_llm.py]()
*   **LLMREINFORCE (LLM REINFORCE)**: An adaptation of the REINFORCE algorithm for LLM fine-tuning.
    Sources: [agilerl/algorithms/reinforce_llm.py]()

**LLM Post-Training Algorithm Hierarchy**
```mermaid
graph TD
    A[LLMAlgorithm] --> B[SFT];
    A --> C[DPO];
    A --> D[GRPO];
    A --> E[GSPO];
    A --> F[CISPO];
    A --> G[LLMPPO];
    A --> H[LLMREINFORCE];
```
Sources: [agilerl/algorithms/core/base.py:1-6398](), [agilerl/algorithms/sft.py](), [agilerl/algorithms/dpo.py](), [agilerl/algorithms/grpo.py:170-173](), [agilerl/algorithms/gspo.py](), [agilerl/algorithms/cispo.py](), [agilerl/algorithms/ppo_llm.py](), [agilerl/algorithms/reinforce_llm.py]()

## LLM-Specific Terms

### LoRA (Low-Rank Adaptation)
A parameter-efficient fine-tuning technique that injects small, trainable low-rank matrices into the layers of a pre-trained LLM, significantly reducing the number of trainable parameters and memory footprint.
Sources: [README.md:36-37](), [agilerl/utils/utils.py:111-134]()

### QLoRA (Quantized Low-Rank Adaptation)
An extension of LoRA that quantizes the pre-trained model to 4-bit, allowing for fine-tuning of much larger models on consumer GPUs.
Sources: [README.md:36-37]()

### vLLM
A fast and efficient LLM serving engine used by AgileRL for rapid generation during rollouts. It can be colocated with the trainer on a single GPU for optimized performance.
Sources: [README.md:40-40](), [agilerl/algorithms/core/base.py:211-216]()

### Fused Kernels
Optimized CUDA kernels that combine multiple operations into a single kernel launch, reducing overhead and improving performance. AgileRL uses fused kernels for operations like log-probability calculation and LoRA.
Sources: [agilerl/algorithms/core/base.py:49-51](), [agilerl/algorithms/grpo.py:24-28]()

### `LigerFusedLinearGRPOFunction`
A specific fused kernel implementation from the `liger-kernel` library used in GRPO for efficient calculation of the GRPO loss.
Sources: [agilerl/algorithms/grpo.py:24-28]()

### `NUM_ITEMS_PARAM`
A parameter name used in fused kernels, particularly `LigerFusedLinearGRPOFunction`, to specify the number of items in a batch for normalization purposes.
Sources: [agilerl/algorithms/grpo.py:81-81]()

## Training and Infrastructure

### Arena
AgileRL's companion platform for managed cluster training and deployment of RL agents and LLMs. It provides a CLI for interacting with the platform, submitting experiments, and deploying models.
Sources: [README.md:14-14](), [README.md:75-85]()

### `arena` CLI
The command-line interface tool for interacting with the AgileRL Arena platform. It allows users to log in, list supported models, submit experiments, deploy agents, and generate text.
Sources: [README.md:75-85]()

### `FSDPConfig`
A configuration object for PyTorch's Fully Sharded Data Parallel (FSDP) strategy, used for distributed training of large models.
Sources: [agilerl/algorithms/core/base.py:67-67]()

### `Accelerator`
A utility from the HuggingFace Accelerate library that simplifies distributed training, mixed precision training, and other advanced training setups.
Sources: [agilerl/hpo/mutation.py:101-102](), [agilerl/algorithms/core/base.py:38-38]()

### `HyperparameterConfig`
A configuration object that defines the range and types of hyperparameters that can be mutated during evolutionary hyperparameter optimization.
Sources: [agilerl/algorithms/core/registry.py:54-54]()

### `EvolvableModule`
A base class for neural network modules in AgileRL that are designed to be evolvable, meaning their architecture or parameters can be mutated during HPO.
Sources: [agilerl/modules/base.py](), [agilerl/algorithms/core/base.py:84-84]()

### `ModuleDict`
A dictionary-like container for `EvolvableModule` instances, often used to manage multiple networks within an agent or in multi-agent settings.
Sources: [agilerl/modules/module_dict.py](), [agilerl/algorithms/core/base.py:84-84]()

## Utilities

### `_is_readonly_property`
A utility function that checks if a given attribute of an object is a read-only property. This is important for checkpointing to avoid attempting to set attributes that cannot be modified.
Sources: [agilerl/algorithms/core/base.py:228-235]()

### `get_checkpoint_dict`
A function that generates a dictionary containing the state of an `EvolvableAlgorithm` agent suitable for checkpointing. It handles various components like networks, optimizers, and excludes non-serializable or read-only attributes.
Sources: [tests/test_algorithms/test_core_base.py:126-127]()

### `configure_tf32_precision`
A utility function that configures TF32 (TensorFloat-32) precision for CUDA operations, optimizing performance on compatible hardware.
Sources: [agilerl/utils/algo_utils.py:167-174]()

### `check_supported_space`
A utility function that validates if a given Gymnasium observation space is supported by AgileRL, raising an error for unsupported types like `Graph` or nested `Tuple`/`Dict` spaces.
Sources: [agilerl/utils/algo_utils.py:177-206]()

### `polyak_update`
A function that performs a Polyak (soft) update of target network parameters towards source network parameters, commonly used in DDPG and TD3.
Sources: [agilerl/utils/algo_utils.py:128-139]()

### `adam_kwargs`
A utility function that augments Adam optimizer keyword arguments, specifically adding `fused=True` when the fused CUDA kernel is usable for performance optimization.
Sources: [agilerl/utils/algo_utils.py:141-164]()

### `_lora_config_from_init_hp`
A utility function that constructs a `peft.LoraConfig` object from a dictionary of initial hyperparameters (`INIT_HP`), extracting relevant LoRA-specific settings.
Sources: [agilerl/utils/utils.py:111-134]()

### `_prepare_llm_algo_kwargs`
A utility function that merges tokenizer, model, and LoRA defaults into the algorithm's keyword arguments, preparing them for LLM algorithm initialization.
Sources: [agilerl/utils/utils.py:136-189]()

### `LLM_RL_COMMON_METRIC_NAMES`
A tuple listing common metric names reported by all LLM RL `learn` methods (GRPO, PPO, REINFORCE), such as `loss`, `entropy`, and `completion_length`.
Sources: [agilerl/utils/llm_utils.py:99-104]()

### `GRPO_METRIC_NAMES`
A tuple listing GRPO-specific diagnostic metric names, including KL divergence, clip fraction, advantage statistics, and gradient norms.
Sources: [agilerl/utils/llm_utils.py:106-127]()

### `PPO_METRIC_NAMES`
A tuple listing PPO-specific diagnostic metric names, such as policy loss, value loss, KL divergence, and clip fraction.
Sources: [agilerl/utils/llm_utils.py:129-135]()

### `REINFORCE_METRIC_NAMES`
A tuple listing REINFORCE-specific diagnostic metric names, including KL divergence and policy loss.
Sources: [agilerl/utils/llm_utils.py:137-141]()

### `VLLM_IS_METRIC_NAMES`
A tuple listing diagnostic metric names related to sampling mismatch between the trainer and vLLM, including logprob gaps and importance ratio statistics.
Sources: [agilerl/utils/llm_utils.py:143-151]()

### `BNB_QUANT_PRESETS`
A set of accepted string aliases for bitsandbytes quantization presets (e.g., "int8", "nf4").
Sources: [agilerl/utils/llm_utils.py:153-161]()

### `CLIPPABLE_LINEAR_WRAPPER_SUFFIX`
A string constant used to identify specific linear layer wrappers in models like Gemma 4, which require special handling for PEFT LoRA targeting.
Sources: [agilerl/utils/llm_utils.py:163-166]()

## Code Entity to Natural Language Mapping

**AgileRL System Components**
```mermaid
graph TD
    subgraph "Evolutionary HPO"
        Mutations["Mutations (agilerl/hpo/mutation.py)"]
        Population["Population (agilerl/population.py)"]
        TournamentSelection["TournamentSelection (agilerl/hpo/tournament.py)"]
    end

    subgraph "RL Algorithms"
        EvolvableAlgorithm["EvolvableAlgorithm (agilerl/algorithms/core/base.py)"]
        SingleAgentAlgorithm["SingleAgentAlgorithm (agilerl/algorithms/core/base.py)"]
        MultiAgentAlgorithm["MultiAgentAlgorithm (agilerl/algorithms/core/base.py)"]
        LLMAlgorithm["LLMAlgorithm (agilerl/algorithms/core/base.py)"]
    end

    subgraph "Neural Networks"
        EvolvableModule["EvolvableModule (agilerl/modules/base.py)"]
        ModuleDict["ModuleDict (agilerl/modules/module_dict.py)"]
    end

    subgraph "LLM Specifics"
        LoRA["LoRA (peft library, integrated via agilerl/utils/utils.py)"]
        vLLM["vLLM (vllm library, integrated via agilerl/algorithms/core/base.py)"]
        FusedKernels["Fused Kernels (liger-kernel, integrated via agilerl/algorithms/grpo.py)"]
    end

    subgraph "Training Infrastructure"
        ArenaCLI["arena CLI (agilerl-arena package)"]
        FSDPConfig["FSDPConfig (agilerl/distributed/fsdp.py)"]
        Accelerator["Accelerator (accelerate library)"]
    end

    Mutations --> EvolvableAlgorithm;
    Population --> EvolvableAlgorithm;
    TournamentSelection --> Population;
    EvolvableAlgorithm --> EvolvableModule;
    EvolvableAlgorithm --> ModuleDict;
    LLMAlgorithm --> LoRA;
    LLMAlgorithm --> vLLM;
    LLMAlgorithm --> FusedKernels;
    ArenaCLI --> FSDPConfig;
    ArenaCLI --> Accelerator;
```
Sources: [agilerl/hpo/mutation.py:59-121](), [agilerl/population.py](), [agilerl/hpo/tournament.py](), [agilerl/algorithms/core/base.py:1-6398](), [agilerl/modules/base.py](), [agilerl/modules/module_dict.py](), [agilerl/utils/utils.py:111-134](), [agilerl/algorithms/core/base.py:211-216](), [agilerl/algorithms/grpo.py:24-28](), [README.md:75-85](), [agilerl/algorithms/core/base.py:67-67](), [agilerl/hpo/mutation.py:101-102]()

**LLM Post-Training Workflow**
```mermaid
graph TD
    A[Start: Pre-trained LLM] --> B{SFT (agilerl/algorithms/sft.py)};
    B --> C{Preference Tuning (DPO, agilerl/algorithms/dpo.py)};
    C --> D{RL Fine-tuning (GRPO, LLMPPO, etc.)};
    D -- "Uses" --> E[LoRA (peft)];
    D -- "Uses" --> F[vLLM for Rollouts];
    D -- "Uses" --> G[Fused Kernels (liger-kernel)];
    D -- "Manages with" --> H[LLMAlgorithm (agilerl/algorithms/core/base.py)];
    H -- "Distributed Training" --> I[FSDPConfig (agilerl/distributed/fsdp.py)];
    H -- "Distributed Training" --> J[Accelerator (accelerate)];
    D --> K[Evolutionary HPO (Mutations, Population)];
    K --> L[Metrics & Logging (agilerl/utils/llm_utils.py)];
    L --> M[End: Deployed Agent (arena CLI)];
```
Sources: [agilerl/algorithms/sft.py](), [agilerl/algorithms/dpo.py](), [agilerl/algorithms/grpo.py:170-173](), [agilerl/algorithms/ppo_llm.py](), [agilerl/utils/utils.py:111-134](), [agilerl/algorithms/core/base.py:211-216](), [agilerl/algorithms/grpo.py:24-28](), [agilerl/algorithms/core/base.py:1-6398](), [agilerl/algorithms/core/base.py:67-67](), [agilerl/hpo/mutation.py:101-102](), [agilerl/hpo/mutation.py:59-121](), [agilerl/population.py](), [agilerl/utils/llm_utils.py:99-151](), [README.md:75-85]()