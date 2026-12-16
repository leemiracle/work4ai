<!-- source: DeepWiki mcp.deepwiki.com · repo rlworkgroup/garage · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/ci-release-2021.03.yml](.github/workflows/ci-release-2021.03.yml)
- [.mdlrc](.mdlrc)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/user/algo_bc.md](docs/user/algo_bc.md)
- [docs/user/algo_cem.md](docs/user/algo_cem.md)
- [docs/user/algo_ddpg.md](docs/user/algo_ddpg.md)
- [docs/user/algo_dqn.md](docs/user/algo_dqn.md)
- [docs/user/algo_erwr.md](docs/user/algo_erwr.md)
- [docs/user/algo_maml.md](docs/user/algo_maml.md)
- [docs/user/algo_mtppo.md](docs/user/algo_mtppo.md)
- [docs/user/algo_mttrpo.md](docs/user/algo_mttrpo.md)
- [docs/user/algo_pearl.md](docs/user/algo_pearl.md)
- [docs/user/algo_ppo.md](docs/user/algo_ppo.md)
- [docs/user/algo_rl2.md](docs/user/algo_rl2.md)
- [docs/user/algo_sac.md](docs/user/algo_sac.md)
- [docs/user/algo_td3.md](docs/user/algo_td3.md)
- [docs/user/algo_trpo.md](docs/user/algo_trpo.md)
- [docs/user/algo_vpg.md](docs/user/algo_vpg.md)
- [docs/user/images/dqn_plots.png](docs/user/images/dqn_plots.png)
- [docs/user/images/numpy.png](docs/user/images/numpy.png)
- [docs/user/references.bib](docs/user/references.bib)
- [scripts/garage](scripts/garage)
- [src/garage/experiment/experiment.py](src/garage/experiment/experiment.py)
- [src/garage/trainer.py](src/garage/trainer.py)
- [tests/fixtures/envs/dummy/dummy_multitask_box_env.py](tests/fixtures/envs/dummy/dummy_multitask_box_env.py)
- [tests/garage/experiment/test_experiment.py](tests/garage/experiment/test_experiment.py)
- [tests/garage/experiment/test_task_sampler.py](tests/garage/experiment/test_task_sampler.py)
- [tests/integration_tests/test_sigint.py](tests/integration_tests/test_sigint.py)

</details>



The garage reinforcement learning framework is organized around a modular design that separates concerns like experiment management, algorithm implementation, environment interaction, and model training. This page provides an overview of the major components and their relationships in the garage framework. It explains how these components fit together to create a flexible and extensible system for reinforcement learning research.

For information about specific data structures used throughout the framework, see [Data Structures](#2.1). For details on the experiment system including the wrap_experiment decorator, see [Experiment System](#2.2). For information about the Trainer system, see [Trainer](#2.3). For details on how samplers collect experiences, see [Samplers](#2.4).

## System Overview

At a high level, garage is organized around several key components that work together to implement and evaluate reinforcement learning algorithms:

```mermaid
graph TD
    subgraph "Core Components"
        Experiment["Experiment System"]
        Trainer
        Algorithms["RL Algorithms"]
        Samplers
        Env["Environment Interface"]
        DataStructures["Data Structures"]
    end
    
    Experiment -->|"configures"| Trainer
    Trainer -->|"runs"| Algorithms
    Algorithms -->|"interact with"| Samplers
    Samplers -->|"collect experiences from"| Env
    Samplers -->|"return"| DataStructures
    Algorithms -->|"consume"| DataStructures
    
    subgraph "Framework Implementations"
        TF["TensorFlow Implementation"]
        PyTorch["PyTorch Implementation"]
        NP["NumPy Implementation"]
    end
    
    Algorithms --> TF
    Algorithms --> PyTorch
    Algorithms --> NP
```

The framework provides a layered architecture where:
1. Experiments define the overall execution context
2. Trainers manage the training process
3. Algorithms implement specific RL techniques
4. Samplers collect experiences from environments
5. Data structures organize and store experiences

Sources: [src/garage/experiment/experiment.py:1-696](), [src/garage/trainer.py:1-666](), [README.md:1-176]()

## Core Components

### Experiment System

The experiment system provides a standardized way to configure, run, and log reinforcement learning experiments. The central component is the `wrap_experiment` decorator, which creates an experiment context that manages directories, logging, and snapshots.

```mermaid
graph TD
    subgraph "Experiment System"
        wrap_experiment["@wrap_experiment\ndecorator"]
        ExperimentTemplate["ExperimentTemplate"]
        ExperimentContext["ExperimentContext"]
        Snapshotter["Snapshotter"]
    end
    
    wrap_experiment -->|"returns"| ExperimentTemplate
    ExperimentTemplate -->|"creates"| ExperimentContext
    ExperimentContext -->|"configures"| Snapshotter
    
    subgraph "Experiment Execution"
        UserScript["User Script"]
        Logger["Logger"]
        LogDir["Log Directory"]
        SnapshotDir["Snapshot Directory"]
    end
    
    UserScript -->|"uses"| wrap_experiment
    ExperimentContext -->|"configures"| Logger
    ExperimentContext -->|"creates"| LogDir
    ExperimentContext -->|"manages"| SnapshotDir
```

A typical experiment workflow:
1. User defines an experiment function and decorates it with `@wrap_experiment`
2. When called, the decorator creates an `ExperimentContext` which sets up logging and snapshotting
3. The experiment function receives this context as its first parameter (`ctxt`)
4. The context configures where logs and snapshots are stored

Sources: [src/garage/experiment/experiment.py:75-448](), [docs/user/index.md:15-38]()

### Trainer

The Trainer class manages the training process for reinforcement learning algorithms. It provides a standardized interface for setting up algorithms and environments, running training loops, and handling logging and snapshots.

```mermaid
graph TD
    subgraph "Trainer System"
        Trainer["Trainer"]
        TFTrainer["TFTrainer"]
        ExperimentStats["ExperimentStats"]
        TrainArgs["TrainArgs"]
        Snapshotter
    end
    
    Trainer -->|"configures"| Snapshotter
    Trainer -->|"tracks"| ExperimentStats
    Trainer -->|"uses"| TrainArgs
    TFTrainer -->|"extends"| Trainer
    
    subgraph "Training Workflow"
        Setup["setup(algo, env)"]
        Train["train()"]
        StepEpochs["step_epochs()"]
        ObtainEpisodes["obtain_episodes()"]
        Save["save()"]
    end
    
    Trainer -->|"provides"| Setup
    Trainer -->|"provides"| Train
    Trainer -->|"provides"| StepEpochs
    Trainer -->|"provides"| ObtainEpisodes
    Trainer -->|"provides"| Save
    
    subgraph "Components Used"
        Algorithm["RL Algorithm"]
        Sampler["Sampler"]
        Environment["Environment"]
    end
    
    Setup -->|"configures"| Algorithm
    Setup -->|"configures"| Environment
    Train -->|"calls"| Algorithm
    ObtainEpisodes -->|"uses"| Sampler
    Sampler -->|"interacts with"| Environment
```

Key aspects of the Trainer:
1. The `setup(algo, env)` method configures the algorithm and environment
2. The `train()` method starts the training process, delegating to the algorithm's `train` method
3. The `step_epochs()` generator manages the training loop, yielding each epoch
4. The `obtain_episodes()` method collects experiences from the environment using a sampler
5. The `save()` method snapshots the current state of training

The `TFTrainer` extends the base `Trainer` with TensorFlow-specific functionality, such as session management.

Sources: [src/garage/trainer.py:60-529](), [src/garage/trainer.py:533-665]()

### Algorithms

Garage provides implementations of many reinforcement learning algorithms across different frameworks (TensorFlow, PyTorch, NumPy). Algorithms are organized into a hierarchy based on their characteristics (on-policy vs. off-policy, policy gradient vs. Q-learning, etc.).

```mermaid
graph TD
    subgraph "Algorithm Hierarchy"
        RLAlgo["RLAlgorithm base class"]
        
        OnPolicy["On-Policy Algorithms"]
        OffPolicy["Off-Policy Algorithms"]
        MetaRL["Meta-RL Algorithms"]
        
        VPG["VPG/REINFORCE"] --> OnPolicy
        TRPO["TRPO"] --> OnPolicy
        PPO["PPO"] --> OnPolicy
        
        DQN["DQN"] --> OffPolicy
        DDPG["DDPG"] --> OffPolicy
        TD3["TD3"] --> OffPolicy
        SAC["SAC"] --> OffPolicy
        
        MAML["MAML"] --> MetaRL
        RL2["RL²"] --> MetaRL
        PEARL["PEARL"] --> MetaRL
        
        RLAlgo --> OnPolicy
        RLAlgo --> OffPolicy
        RLAlgo --> MetaRL
        
        subgraph "Framework Implementations"
            TF_Impl["TensorFlow Implementation"]
            PyTorch_Impl["PyTorch Implementation"]
            NP_Impl["NumPy Implementation"]
        end
        
        VPG --> TF_Impl
        VPG --> PyTorch_Impl
        TRPO --> TF_Impl
        TRPO --> PyTorch_Impl
        PPO --> TF_Impl
        PPO --> PyTorch_Impl
        
        DQN --> TF_Impl
        DQN --> PyTorch_Impl
        DDPG --> TF_Impl
        DDPG --> PyTorch_Impl
        TD3 --> TF_Impl
        TD3 --> PyTorch_Impl
        SAC --> PyTorch_Impl
        
        MAML --> PyTorch_Impl
        RL2 --> TF_Impl
        PEARL --> PyTorch_Impl
    end
```

Each algorithm implements a common interface that includes methods like:
- `train(trainer)`: The main training method called by the Trainer
- `train_once(episodes)`: Performs a single update step using collected episodes
- Policy handling methods for updating policy parameters

The framework-specific implementations (TensorFlow, PyTorch, NumPy) provide optimized versions that leverage the specific capabilities of each framework.

Sources: [README.md:61-89](), [docs/user/algo_trpo.md:1-51](), [docs/user/algo_ppo.md:1-61](), [docs/user/algo_sac.md:1-65](), [docs/user/algo_td3.md:1-95]()

### Samplers

Samplers are responsible for collecting experiences from environments. They coordinate workers that interact with environments and collect the resulting transitions into standardized data structures like `EpisodeBatch`.

```mermaid
graph TD
    subgraph "Sampler System"
        Sampler["Sampler (base class)"]
        LocalSampler["LocalSampler"]
        RaySampler["RaySampler"]
        Worker["Worker (base class)"]
        DefaultWorker["DefaultWorker"]
        VectorWorker["VectorWorker"]
    end
    
    Sampler --> LocalSampler
    Sampler --> RaySampler
    Worker --> DefaultWorker
    Worker --> VectorWorker
    
    subgraph "Sampling Workflow"
        ObtainSamples["obtain_samples()"]
        Rollout["rollout()"]
        Step["step()"]
        GetAction["get_action()"]
    end
    
    Sampler -->|"provides"| ObtainSamples
    Worker -->|"provides"| Rollout
    Worker -->|"calls"| Step
    Worker -->|"calls"| GetAction
    
    subgraph "Components Used"
        Policy["Policy"]
        Environment["Environment"]
        EpisodeBatch["EpisodeBatch"]
    end
    
    LocalSampler -->|"creates"| Worker
    RaySampler -->|"creates remote"| Worker
    Worker -->|"uses"| Policy
    Worker -->|"interacts with"| Environment
    Worker -->|"produces"| EpisodeBatch
    ObtainSamples -->|"returns"| EpisodeBatch
    GetAction -->|"calls"| Policy
    Step -->|"calls"| Environment
```

Key aspects of the Sampler system:
1. Samplers coordinate workers to collect experiences
2. Workers interact with environments using policies
3. The `LocalSampler` runs workers in the local process
4. The `RaySampler` distributes workers across multiple processes using Ray
5. The collected experiences are organized into standardized data structures like `EpisodeBatch`

Sources: [README.md:13-26]()

### Data Structures

Garage uses several core data structures to represent and manage reinforcement learning experiences:

```mermaid
graph TD
    subgraph "Core Data Structures"
        TimeStep["TimeStep\n(Single transition)"]
        TimeStepBatch["TimeStepBatch\n(Batch of transitions)"]
        Episode["Episode\n(Sequence of transitions)"]
        EpisodeBatch["EpisodeBatch\n(Batch of episodes)"]
        ReplayBuffer["ReplayBuffer\n(Store experiences)"]
        PathBuffer["PathBuffer\n(Store trajectories)"]
    end
    
    TimeStep -->|"batched into"| TimeStepBatch
    TimeStep -->|"sequenced into"| Episode
    Episode -->|"batched into"| EpisodeBatch
    ReplayBuffer -->|"stores"| TimeStepBatch
    PathBuffer -->|"stores"| Episode
    
    subgraph "Structure Fields"
        Observation["observation"]
        Action["action"]
        Reward["reward"]
        Next_Observation["next_observation"]
        Terminal["terminal"]
        EnvInfo["env_info"]
        AgentInfo["agent_info"]
    end
    
    TimeStep -->|"contains"| Observation
    TimeStep -->|"contains"| Action
    TimeStep -->|"contains"| Reward
    TimeStep -->|"contains"| Next_Observation
    TimeStep -->|"contains"| Terminal
    TimeStep -->|"contains"| EnvInfo
    TimeStep -->|"contains"| AgentInfo
```

These data structures provide a standardized way to represent and manipulate reinforcement learning experiences throughout the framework:
- `TimeStep`: Represents a single transition (observation, action, reward, next observation, terminal)
- `TimeStepBatch`: A batch of transitions
- `Episode`: A sequence of transitions representing a complete episode
- `EpisodeBatch`: A batch of episodes, often collected from multiple environments
- `ReplayBuffer`: Stores experiences for off-policy learning algorithms
- `PathBuffer`: A specialized replay buffer for storing trajectories

Sources: [README.md:13-26]()

## Framework Implementations

Garage provides implementations of its components across multiple frameworks to support different research needs and preferences.

```mermaid
graph TD
    subgraph "Framework Organization"
        garage["garage (core)"]
        garage_tf["garage.tf\n(TensorFlow)"]
        garage_torch["garage.torch\n(PyTorch)"]
        garage_np["garage.np\n(NumPy)"]
    end
    
    garage -->|"extends with"| garage_tf
    garage -->|"extends with"| garage_torch
    garage -->|"extends with"| garage_np
    
    subgraph "Components Per Framework"
        Algos_TF["TF Algorithms\n(TRPO, PPO, DDPG, etc.)"]
        Policies_TF["TF Policies\n(Gaussian, Categorical, etc.)"]
        QFunctions_TF["TF Q-Functions"]
        
        Algos_Torch["PyTorch Algorithms\n(TRPO, PPO, SAC, etc.)"]
        Policies_Torch["PyTorch Policies"]
        QFunctions_Torch["PyTorch Q-Functions"]
        
        Algos_NP["NumPy Algorithms\n(CEM, CMA-ES)"]
        Policies_NP["NumPy Policies"]
    end
    
    garage_tf --> Algos_TF
    garage_tf --> Policies_TF
    garage_tf --> QFunctions_TF
    
    garage_torch --> Algos_Torch
    garage_torch --> Policies_Torch
    garage_torch --> QFunctions_Torch
    
    garage_np --> Algos_NP
    garage_np --> Policies_NP
```

Each framework implementation provides:
1. Algorithm implementations optimized for that framework
2. Policy implementations (neural network models)
3. Value function and Q-function implementations
4. Framework-specific utilities and helpers

Many algorithms are implemented across multiple frameworks, allowing users to choose the framework that best fits their needs or to compare implementations between frameworks.

Sources: [README.md:90-108]()

## Experiment Workflow

The following diagram illustrates the typical workflow of an experiment in garage, showing how the different components interact during the training process:

```mermaid
sequenceDiagram
    participant User as User Script
    participant Exp as Experiment System
    participant Trainer as Trainer
    participant Algo as Algorithm
    participant Sampler as Sampler
    participant Worker as Worker
    participant Env as Environment
    
    User->>Exp: @wrap_experiment
    Exp->>Exp: Setup ExperimentContext
    Exp->>Trainer: Create Trainer
    User->>Trainer: setup(algo, env)
    User->>Trainer: train(n_epochs, batch_size)
    
    loop For each epoch
        Trainer->>Trainer: step_epochs()
        Trainer->>Sampler: obtain_episodes(batch_size)
        Sampler->>Worker: rollout()
        Worker->>Env: step(action)
        Env-->>Worker: observation, reward, done, info
        Worker-->>Sampler: Episode
        Sampler-->>Trainer: EpisodeBatch
        Trainer->>Algo: train_once(episodes)
        Algo->>Algo: Update policy and value functions
        Trainer->>Trainer: Log metrics
        Trainer->>Trainer: Save snapshot (periodic)
    end
    
    Trainer-->>User: Training complete
```

A typical experiment in garage follows these steps:
1. User defines an experiment function decorated with `@wrap_experiment`
2. The experiment function sets up the algorithm and environment
3. The trainer is configured and training is started
4. During each epoch, the trainer:
   - Collects experiences using the sampler
   - Passes experiences to the algorithm for updating
   - Logs metrics and saves snapshots
5. After training completes, the final model and metrics are available for evaluation

Sources: [src/garage/trainer.py:355-399](), [src/garage/experiment/experiment.py:317-373]()

## Code Example

Here's a simplified example of how these components work together in a garage experiment:

```python
import garage
from garage.experiment import wrap_experiment
from garage.sampler import RaySampler
from garage.torch.algos import PPO
from garage.torch.policies import GaussianMLPPolicy
from garage.torch.value_functions import GaussianMLPValueFunction
import gym

@wrap_experiment
def ppo_experiment(ctxt=None):
    # Create environment
    env = gym.make('Pendulum-v1')
    
    # Create policy and value function
    policy = GaussianMLPPolicy(env.observation_space, env.action_space, hidden_sizes=[64, 64])
    value_function = GaussianMLPValueFunction(env.observation_space, hidden_sizes=[64, 64])
    
    # Create sampler
    sampler = RaySampler(agents=policy, 
                         envs=env,
                         max_episode_length=env.spec.max_episode_length)
    
    # Create algorithm
    algo = PPO(env_spec=env.spec,
               policy=policy,
               value_function=value_function,
               sampler=sampler,
               discount=0.99,
               gae_lambda=0.95,
               lr_clip_range=0.2)
    
    # Create trainer
    trainer = garage.Trainer(ctxt)
    trainer.setup(algo, env)
    trainer.train(n_epochs=100, batch_size=4000)

# Run the experiment
ppo_experiment()
```

This example demonstrates how the components fit together:
1. The experiment is wrapped with `@wrap_experiment` to set up logging and snapshotting
2. The environment, policy, and value function are created
3. A sampler is created to collect experiences
4. The algorithm is initialized with the policy, value function, and sampler
5. The trainer is set up with the algorithm and environment
6. Training is started, and the trainer manages the training loop

Sources: [docs/user/algo_ppo.md:32-48]()

## Conclusion

The core architecture of garage provides a flexible and modular framework for reinforcement learning research. By separating concerns like experiment management, training, sampling, and algorithm implementation, garage enables researchers to focus on the components they want to modify while reusing the rest.

The framework's support for multiple implementations (TensorFlow, PyTorch, NumPy) allows users to choose the tools that best fit their needs, and the standardized interfaces make it easy to compare different algorithms and approaches.

---

