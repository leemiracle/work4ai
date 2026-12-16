<!-- source: DeepWiki mcp.deepwiki.com · repo ray-project/ray · page 5 Ray RLlib · fetched 2026-11-19 -->

# Ray RLlib

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vale.ini](.vale.ini)
- [.vale/styles/Core/Capitalization.yml](.vale/styles/Core/Capitalization.yml)
- [.vale/styles/Core/Terms.yml](.vale/styles/Core/Terms.yml)
- [.vale/styles/Google/WordList.yml](.vale/styles/Google/WordList.yml)
- [.vale/styles/KubeRay/Terms.yml](.vale/styles/KubeRay/Terms.yml)
- [.vale/styles/RLlib/Terms.yml](.vale/styles/RLlib/Terms.yml)
- [.vale/styles/Ray/PermitVerbs.yml](.vale/styles/Ray/PermitVerbs.yml)
- [.vale/styles/Ray/Terms.yml](.vale/styles/Ray/Terms.yml)
- [.vale/styles/Ray/TimeRelative.yml](.vale/styles/Ray/TimeRelative.yml)
- [.vale/styles/Tune/Capitalization.yml](.vale/styles/Tune/Capitalization.yml)
- [.vale/styles/Tune/Terms.yml](.vale/styles/Tune/Terms.yml)
- [.vale/styles/config/vocabularies/Core/accept.txt](.vale/styles/config/vocabularies/Core/accept.txt)
- [.vale/styles/config/vocabularies/General/accept.txt](.vale/styles/config/vocabularies/General/accept.txt)
- [.vale/styles/config/vocabularies/KubeRay/accept.txt](.vale/styles/config/vocabularies/KubeRay/accept.txt)
- [.vale/styles/config/vocabularies/Train/accept.txt](.vale/styles/config/vocabularies/Train/accept.txt)
- [.vale/styles/config/vocabularies/Tune/accept.txt](.vale/styles/config/vocabularies/Tune/accept.txt)
- [doc/source/core/fault-tolerance/actors.md](doc/source/core/fault-tolerance/actors.md)
- [doc/source/core/fault-tolerance/gcs.md](doc/source/core/fault-tolerance/gcs.md)
- [doc/source/core/fault-tolerance/index.md](doc/source/core/fault-tolerance/index.md)
- [doc/source/core/fault-tolerance/nodes.md](doc/source/core/fault-tolerance/nodes.md)
- [doc/source/core/fault-tolerance/objects.md](doc/source/core/fault-tolerance/objects.md)
- [doc/source/core/fault-tolerance/tasks.md](doc/source/core/fault-tolerance/tasks.md)
- [doc/source/core/scheduling/index.md](doc/source/core/scheduling/index.md)
- [doc/source/core/scheduling/labels.md](doc/source/core/scheduling/labels.md)
- [doc/source/core/scheduling/placement-group.md](doc/source/core/scheduling/placement-group.md)
- [doc/source/rllib/doc_code/rllib_on_ray_readme.py](doc/source/rllib/doc_code/rllib_on_ray_readme.py)

</details>



## Purpose and Scope

Ray RLlib is a scalable reinforcement learning library built on Ray. It provides a unified framework for training RL agents across multiple algorithms (such as PPO, IMPALA, DQN) with native support for distributed training, multi-agent scenarios, and state-of-the-art optimization techniques. This page provides a high-level overview of RLlib's core architecture, including training orchestration via `Algorithm` and `AlgorithmConfig` [rllib/algorithms/algorithm.py:208-216](), experience collection through `EnvRunnerGroup` [rllib/env/env_runner_group.py:70-85](), and distributed model updates via `LearnerGroup`.

For deeper technical details, refer to the child pages:
- For training architectures, `AlgorithmConfig`, `RLModule`, fault tolerance, and algorithm specifications, see [Training Architecture and Configuration](#5.1).
- For environment abstractions, episode data structures (`SingleAgentEpisode`, `MultiAgentEpisode`), and `ConnectorV2` pipelines, see [Environments, Episodes, and Connectors](#5.2).

Sources: [rllib/algorithms/algorithm.py:208-216](), [rllib/algorithms/algorithm_config.py:109-138](), [rllib/env/env_runner_group.py:70-85]()

---

## Core Architecture

RLlib follows a distributed actor-based architecture where independent components coordinate to collect experience data and train neural network policies concurrently across a Ray cluster.

### System Overview

Title: "RLlibDistributedSystemOverview"
```mermaid
graph TB
    subgraph "AlgorithmCoordinator"
        Algo["ray.rllib.algorithms.algorithm.Algorithm"]
        Config["ray.rllib.algorithms.algorithm_config.AlgorithmConfig"]
    end
    
    subgraph "ExperienceCollection"
        ERG["ray.rllib.env.env_runner_group.EnvRunnerGroup"]
        ER1["ray.rllib.env.single_agent_env_runner.SingleAgentEnvRunner"]
        ER2["ray.rllib.env.multi_agent_env_runner.MultiAgentEnvRunner"]
    end
    
    subgraph "InferenceAndModules"
        Module["ray.rllib.core.rl_module.multi_rl_module.MultiRLModule"]
    end
    
    subgraph "DistributedTraining"
        LG["ray.rllib.core.learner.learner_group.LearnerGroup"]
        L1["ray.rllib.core.learner.torch.torch_learner.TorchLearner"]
    end
    
    Config --> Algo
    Algo --> ERG
    Algo --> LG
    ERG --> ER1
    ERG --> ER2
    ER1 --> Module
    ER2 --> Module
    Algo -.-> LG
    LG --> L1
    L1 -.-> ER1
```
Sources: [rllib/algorithms/algorithm.py:208-253](), [rllib/algorithms/algorithm_config.py:109-138](), [rllib/env/env_runner_group.py:70-85]()

### Key Components

| Component | Code Entity / Class | Purpose |
|-----------|---------------------|---------|
| Algorithm Coordinator | `ray.rllib.algorithms.algorithm.Algorithm` | Coordinates training iterations, workers, and learners |
| Configuration | `ray.rllib.algorithms.algorithm_config.AlgorithmConfig` | Fluent builder config for all parameters |
| Environment Runner | `ray.rllib.env.env_runner.EnvRunner` | Base class for environment interaction and sampling |
| Runner Group | `ray.rllib.env.env_runner_group.EnvRunnerGroup` | Manages distributed `EnvRunner` actors |
| Learner | `ray.rllib.core.learner.learner.Learner` | Computes losses and updates neural network weights |
| Learner Group | `ray.rllib.core.learner.learner_group.LearnerGroup` | Coordinates distributed `Learner` workers |
| RL Module | `ray.rllib.core.rl_module.rl_module.RLModule` | Neural network policy and value function abstraction |

Sources: [rllib/algorithms/algorithm.py:208-216](), [rllib/algorithms/algorithm_config.py:109-138](), [rllib/env/env_runner.py:36-45](), [rllib/env/env_runner_group.py:70-75](), [rllib/core/learner/learner.py:112-118]()

---

## Training Orchestration and Algorithm Execution

The `Algorithm` class serves as the central control plane coordinator [rllib/algorithms/algorithm.py:210-216](). It inherits from `Trainable` and `Checkpointable`, driving training iterations by sampling experience batches from the `EnvRunnerGroup` and dispatching them to the `LearnerGroup` for weight updates.

Title: "AlgorithmTrainingOrchestrationFlow"
```mermaid
graph LR
    subgraph "TrainingLoop"
    Train["Algorithm.train()"]
    Step["Algorithm.training_step()"]
    Sample["EnvRunnerGroup.sample()"]
    Update["LearnerGroup.update_from_episodes()"]
    Sync["EnvRunnerGroup.sync_weights()"]
    end
    
    Train --> Step
    Step --> Sample
    Sample --> Update
    Update --> Sync
```
Sources: [rllib/algorithms/algorithm.py:208-216](), [rllib/env/env_runner_group.py:70-85]()

For complete details on configuration options, algorithm subclasses (PPO, IMPALA, DQN, SAC), and fault tolerance via `FaultTolerantActorManager`, see [Training Architecture and Configuration](#5.1).

---

## Environments, Episodes, and Data Pipelines

RLlib abstracts environment interactions using vectorized wrappers and typed episode containers (`SingleAgentEpisode` and `MultiAgentEpisode`). Data flowing between environments, neural network modules, and learners is transformed via `ConnectorV2` pipelines (`EnvToModule` and `LearnerConnector`).

For comprehensive documentation on environment wrappers, infinite-lookback buffers, and custom `ConnectorV2` components, see [Environments, Episodes, and Connectors](#5.2).

Sources: [rllib/env/single_agent_env_runner.py:68-127](), [rllib/env/multi_agent_env_runner.py:73-140]()

---

## Child Pages

- [Training Architecture and Configuration](#5.1)
- [Environments, Episodes, and Connectors](#5.2)

---

