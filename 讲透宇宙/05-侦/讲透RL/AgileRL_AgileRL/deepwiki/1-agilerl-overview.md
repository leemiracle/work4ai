<!-- source: DeepWiki mcp.deepwiki.com · repo AgileRL/AgileRL · page 1 AgileRL Overview · fetched 2026-11-13 -->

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

