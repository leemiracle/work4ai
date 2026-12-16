<!-- source: DeepWiki mcp.deepwiki.com · repo Skylark0924/Rofunc · page 2 Learning Framework · fetched 2026-11-13 -->

# Learning Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/source/lfd/RofuncRL/AMP.md](doc/source/lfd/RofuncRL/AMP.md)
- [doc/source/lfd/RofuncRL/ASE.md](doc/source/lfd/RofuncRL/ASE.md)
- [doc/source/lfd/RofuncRL/PPO.md](doc/source/lfd/RofuncRL/PPO.md)
- [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py](examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py)
- [examples/learning_rl/README.rst](examples/learning_rl/README.rst)
- [rofunc/config/learning/model_zoo.json](rofunc/config/learning/model_zoo.json)
- [rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml](rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml)
- [rofunc/learning/RofuncRL/agents/base_agent.py](rofunc/learning/RofuncRL/agents/base_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py](rofunc/learning/RofuncRL/agents/mixline/amp_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py](rofunc/learning/RofuncRL/agents/mixline/ase_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py](rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/odtrans_agent.py](rofunc/learning/RofuncRL/agents/mixline/odtrans_agent.py)
- [rofunc/learning/RofuncRL/agents/online/a2c_agent.py](rofunc/learning/RofuncRL/agents/online/a2c_agent.py)
- [rofunc/learning/RofuncRL/agents/online/ppo_agent.py](rofunc/learning/RofuncRL/agents/online/ppo_agent.py)
- [rofunc/learning/RofuncRL/agents/online/sac_agent.py](rofunc/learning/RofuncRL/agents/online/sac_agent.py)
- [rofunc/learning/RofuncRL/agents/online/td3_agent.py](rofunc/learning/RofuncRL/agents/online/td3_agent.py)
- [rofunc/learning/RofuncRL/trainers/ase_trainer.py](rofunc/learning/RofuncRL/trainers/ase_trainer.py)
- [rofunc/learning/RofuncRL/trainers/base_trainer.py](rofunc/learning/RofuncRL/trainers/base_trainer.py)
- [scripts/utils/gif_cropping.sh](scripts/utils/gif_cropping.sh)
- [scripts/utils/gif_watermark.sh](scripts/utils/gif_watermark.sh)
- [scripts/utils/mp4_to_gif.sh](scripts/utils/mp4_to_gif.sh)
- [scripts/utils/zed_record.sh](scripts/utils/zed_record.sh)
- [scripts/utils/zed_setup.sh](scripts/utils/zed_setup.sh)

</details>



The Rofunc Learning Framework provides a comprehensive suite of algorithms and tools for robot learning tasks, with a focus on Reinforcement Learning (RL), Imitation Learning (IL), and Learning from Demonstration (LfD). This page gives an overview of the framework architecture and the primary learning methods supported. For in-depth coverage of specific algorithms, refer to the detailed subsections on [Reinforcement Learning (RofuncRL)](#2.1) and [Machine Learning Methods](#2.2).

## Framework Architecture

The Rofunc Learning Framework follows a modular design with clear separation of concerns, enabling users to easily implement and experiment with different learning algorithms.

```mermaid
flowchart TB
    subgraph "Learning Framework"
        direction TB
        Agents["Agent Layer"]
        Trainers["Trainer Layer"]
        Models["Model Layer"]
        Memory["Memory Layer"]
        Processors["Processors Layer"]
    end

    subgraph "External Components"
        Tasks["Task/Environment Layer"]
        DataCollection["Data Collection"]
        Simulation["Simulation"]
    end

    Tasks --> |"observations,\nrewards"| Trainers
    Trainers --> |"actions"| Tasks
    Trainers --> |"coordinates\ntraining"| Agents
    Agents --> |"implements\nalgorithms"| Trainers
    Agents --> |"uses"| Models
    Agents --> |"stores\ntransitions"| Memory
    Agents --> |"uses"| Processors
    DataCollection --> |"demonstrations,\nmotions"| Trainers
    Trainers --> Simulation
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py](), [rofunc/learning/RofuncRL/agents/base_agent.py](), [README.md]()

### Core Components

The Learning Framework is structured into several layers:

| Component | Role | Key Classes |
|-----------|------|-------------|
| Agents | Implement specific learning algorithms | `BaseAgent`, `PPOAgent`, `SACAgent`, `A2CAgent`, `TD3Agent`, `AMPAgent`, `ASEAgent` |
| Trainers | Manage training loops and environments | `BaseTrainer`, `ASETrainer` |
| Models | Neural network architectures | Actor models, Critic models |
| Memory | Store and process transitions | `Memory`, `RandomMemory` |
| Processors | Handle data normalization, noise, etc. | `RunningStandardScaler`, `Normalization` |

Sources: [rofunc/learning/RofuncRL/agents/base_agent.py](), [rofunc/learning/RofuncRL/trainers/base_trainer.py]()

## RofuncRL Overview

RofuncRL is a modular and easy-to-use Reinforcement Learning sub-package designed for robot learning tasks. It supports a variety of environments including `OpenAIGym`, `IsaacGym`, `OmniIsaacGym`, and differentiable simulators like `PlasticineLab` and `DiffCloth`.

```mermaid
classDiagram
    class BaseAgent {
        +memory
        +device
        +act()
        +store_transition()
        +update_net()
        +save_ckpt()
        +load_ckpt()
    }
    
    class OnlineAgents {
        +PPOAgent
        +SACAgent 
        +TD3Agent
        +A2CAgent
    }
    
    class MixlineAgents {
        +AMPAgent
        +ASEAgent
        +ASEHRLAgent
    }
    
    class OfflineAgents {
        +DTrans
    }
    
    BaseAgent <|-- OnlineAgents
    BaseAgent <|-- MixlineAgents
    BaseAgent <|-- OfflineAgents
    
    class BaseTrainer {
        +env
        +agent
        +train()
        +eval()
        +inference()
    }
```

Sources: [rofunc/learning/RofuncRL/agents/base_agent.py](), [rofunc/learning/RofuncRL/agents/online/ppo_agent.py](), [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py](), [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py]()

### Agent Categories

RofuncRL supports three categories of reinforcement learning agents:

1. **Online RL Agents**: Standard agents that learn from online interactions with the environment
   - PPO (Proximal Policy Optimization)
   - SAC (Soft Actor-Critic)
   - TD3 (Twin Delayed Deep Deterministic Policy Gradient)
   - A2C (Advantage Actor-Critic)

2. **Mixline RL Agents**: Agents that combine online learning with demonstrations
   - AMP (Adversarial Motion Priors) - Combines task rewards with style rewards from a discriminator
   - ASE (Adversarial Skill Embeddings) - Learns generalizable skill embeddings from demonstrations
   - HOTU (Human-to-Humanoid) - Transfers skills from humans to humanoid robots

3. **Offline RL Agents**: 
   - DTrans (Decision Transformer) - Transformer-based approach for offline RL

Sources: [rofunc/learning/RofuncRL/agents/online/ppo_agent.py](), [rofunc/learning/RofuncRL/agents/online/sac_agent.py](), [rofunc/learning/RofuncRL/agents/online/td3_agent.py](), [rofunc/learning/RofuncRL/agents/online/a2c_agent.py](), [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py](), [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py](), [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py]()

## Training Architecture

The interaction between trainers, agents, and environments forms the core of the learning workflow:

```mermaid
sequenceDiagram
    participant Trainer as "BaseTrainer"
    participant Agent as "Agent"
    participant Environment as "Environment"
    
    Trainer->>Environment: reset()
    Environment-->>Trainer: states, infos
    
    loop Training Loop
        Trainer->>Trainer: pre_interaction()
        Trainer->>Agent: get_action(states)
        Agent-->>Trainer: actions
        
        Trainer->>Environment: step(actions)
        Environment-->>Trainer: next_states, rewards, terminated, truncated, infos
        
        Trainer->>Agent: store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        
        Trainer->>Trainer: post_interaction()
        Note over Trainer: Update networks, log metrics, save checkpoints
        
        Trainer->>Agent: update_net()
        
        alt Episodes Terminated
            Trainer->>Environment: reset()
            Environment-->>Trainer: states, infos
        else Episodes Continuing
            Note over Trainer: states = next_states
        end
    end
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:154-202]()

### Trainer-Agent Relationship

The Trainer manages the overall training process, including:
- Environment interaction
- Logging and checkpointing
- Tensorboard integration
- Optional evaluation during training

The Agent implements the learning algorithm:
- Neural network models
- Action selection and exploration
- Experience storage
- Network updates

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py](), [rofunc/learning/RofuncRL/agents/base_agent.py]()

## Supported Tasks and Environments

RofuncRL supports an extensive range of robot learning tasks:

| Environment | Task Categories | Examples |
|-------------|-----------------|----------|
| IsaacGym | Locomotion | Ant, Humanoid |
| IsaacGym | Manipulation | FrankaCabinet, CURICabinet |
| IsaacGym | Dexterous Hands | BiShadowHand tasks, CURIQbSoftHandSynergyGrasp |
| IsaacGym | Motion Skills | HumanoidAMP (backflip, dance, etc.), HumanoidASE |
| OmniIsaacGym | Various | AllegroHand, Ant, Anymal, FrankaCabinet, etc. |
| OpenAI Gym | Classic Control | Pendulum, CartPole, Acrobot |
| D4RL | Benchmarks | Hopper, Walker2d, HalfCheetah, Reacher2d |

Sources: [examples/learning_rl/README.rst](), [rofunc/config/learning/model_zoo.json]()

## Machine Learning Methods

Beyond reinforcement learning, Rofunc supports several trajectory learning methods:

- **TPGMM**: Task-Parameterized Gaussian Mixture Models
- **GMR**: Gaussian Mixture Regression
- **TPGMR**: Task-Parameterized Gaussian Mixture Regression

These methods are particularly useful for learning from demonstration and trajectory generation. For details, refer to the [Machine Learning Methods](#2.2) page.

## Model Zoo

Rofunc provides a model zoo with pre-trained models for various tasks. These can be used for inference, fine-tuning, or as references for new tasks.

```mermaid
flowchart LR
    User["User"] --> |"Request model\nfor task"| ModelZoo["model_zoo(name)"]
    ModelZoo --> |"Download if not available"| LocalCache["Local Cache"]
    LocalCache --> |"Load checkpoint"| Agent["Agent.load_ckpt()"]
    Agent --> |"Run inference"| Environment["Environment"]
```

Sources: [rofunc/config/learning/model_zoo.json](), [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py:96-99]()

## Example Usage

Here's a typical workflow for using RofuncRL:

1. **Configure task and agent parameters**:
```python
args_overrides = ["task={}".format(task_name),
                 "train={}{}RofuncRL".format(task_name, agent_name.upper()),
                 "device_id={}".format(sim_device),
                 "rl_device=cuda:{}".format(rl_device)]
cfg = get_config('./learning/rl', 'config', args=args_overrides)
```

2. **Instantiate environment**:
```python
env = Tasks().task_map[task_name](cfg=cfg_dict,
                                  rl_device=cfg.rl_device,
                                  sim_device=f'cuda:{cfg.device_id}',
                                  graphics_device_id=cfg.device_id,
                                  headless=cfg.headless)
```

3. **Create trainer and agent**:
```python
trainer = Trainers().trainer_map[agent_name](cfg=cfg,
                                            env=env,
                                            device=cfg.rl_device,
                                            env_name=task_name)
```

4. **Train or run inference**:
```python
# Training
trainer.train()  

# Inference with pre-trained model
trainer.agent.load_ckpt(model_path)
trainer.inference()
```

Sources: [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py:19-59](), [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py:62-102]()

## Conclusion

The Rofunc Learning Framework provides a comprehensive and modular architecture for robot learning tasks. The RofuncRL sub-package offers a wide range of reinforcement learning algorithms, from standard online methods to advanced approaches combining demonstrations and online learning. The framework integrates seamlessly with simulation environments and provides tools for effective training, evaluation, and deployment of learned policies.

For detailed information on specific algorithms and implementations, refer to the following pages:
- [Reinforcement Learning (RofuncRL)](#2.1)
- [RL Trainers and Agents](#2.1.1)
- [RL Tasks](#2.1.2)
- [Advanced RL Algorithms](#2.1.3)
- [Machine Learning Methods](#2.2)

---

