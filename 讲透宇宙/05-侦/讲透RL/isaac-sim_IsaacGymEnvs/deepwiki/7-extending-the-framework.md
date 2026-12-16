<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacGymEnvs · page 7 Extending the Framework · fetched 2026-11-13 -->

# Extending the Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [isaacgymenvs/cfg/config.yaml](isaacgymenvs/cfg/config.yaml)
- [isaacgymenvs/tasks/__init__.py](isaacgymenvs/tasks/__init__.py)
- [isaacgymenvs/tasks/base/vec_task.py](isaacgymenvs/tasks/base/vec_task.py)
- [isaacgymenvs/tasks/quadcopter.py](isaacgymenvs/tasks/quadcopter.py)
- [isaacgymenvs/train.py](isaacgymenvs/train.py)
- [isaacgymenvs/utils/dr_utils.py](isaacgymenvs/utils/dr_utils.py)
- [isaacgymenvs/utils/rlgames_utils.py](isaacgymenvs/utils/rlgames_utils.py)

</details>



This guide explains how to extend the IsaacGymEnvs framework by creating custom environments and modifying the training process. It focuses on the primary extension points of the framework that allow developers to implement new robotics tasks and customize reinforcement learning algorithms for these tasks.

For basic usage of existing environments, see [Basic Usage](#2.2). For information about the core framework concepts, see [Core Framework](#3).

## Framework Extension Points

IsaacGymEnvs is designed as a flexible framework that can be extended in several key ways:

```mermaid
flowchart TD
    A["IsaacGymEnvs Framework"]
    B["1. Custom Environments"]
    C["2. Training Customization"]
    D["3. Domain Randomization"]
    E["4. Custom Observations/Actions"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> B1["Extend VecTask"]
    B --> B2["Implement Physics"]
    B --> B3["Design Reward Functions"]
    
    C --> C1["Customize PPO/SAC Config"]
    C --> C2["Integrate External RL Libraries"]
    C --> C3["Custom Network Architectures"]
    
    D --> D1["Manual Randomization"]
    D --> D2["Automatic Domain Randomization"]
    
    E --> E1["Custom Observation Space"]
    E --> E2["Custom Action Space"]
    E --> E3["Dict Observations"]
```

Sources: [isaacgymenvs/tasks/base/vec_task.py](), [isaacgymenvs/train.py](), [isaacgymenvs/utils/rlgames_utils.py]()

## Extension Architecture

To effectively extend the framework, it's important to understand the inheritance hierarchy and how different components interact:

```mermaid
classDiagram
    class Env {
        <<Abstract>>
        +allocate_buffers()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
    }
    
    class VecTask {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
        +apply_randomizations(dr_params)
    }
    
    class CustomTask {
        +__init__(cfg, ...)
        +create_sim()
        +create_envs()
        +pre_physics_step(actions)
        +post_physics_step()
        +compute_observations()
        +compute_reward()
    }
    
    class TrainingSystem {
        +preprocess_train_config()
        +register_algorithms()
        +register_networks()
        +run_training()
    }
    
    Env <|-- VecTask
    VecTask <|-- CustomTask
    CustomTask -- TrainingSystem
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:67-207](), [isaacgymenvs/train.py:38-69]()

## Creating Custom Tasks

The core of extending IsaacGymEnvs is creating custom task environments by inheriting from the `VecTask` class, which provides the foundation for vectorized physics-based environments.

### Custom Task Implementation Steps

1. **Create a new Python file** in the `isaacgymenvs/tasks/` directory
2. **Define a new class** that inherits from `VecTask`
3. **Implement required methods** including:
   - `__init__`: Initialize environment, parse configuration
   - `create_sim`: Set up the physics simulation
   - `pre_physics_step`: Process actions before simulation step
   - `post_physics_step`: Update observations, calculate rewards
   - `reset_idx`: Reset specific environments
   - `compute_observations`: Calculate and return observations
   - `compute_reward`: Calculate rewards and termination conditions

### Required Methods

Here's a more detailed breakdown of the essential methods to implement:

| Method | Purpose | Implementation Notes |
|--------|---------|---------------------|
| `__init__(self, cfg, ...)` | Initialize task | Parse config, set dimensions for observation/action spaces |
| `create_sim(self)` | Set up physics simulation | Configure simulation parameters, create assets |
| `create_envs(self, num_envs, ...)` | Create environment instances | Set up environments with actors and properties |
| `pre_physics_step(self, actions)` | Process actions | Apply actions to robot joints/forces |
| `post_physics_step(self)` | Process simulation results | Update observation and reward buffers |
| `compute_observations(self)` | Generate observations | Fill observation buffer with environment state |
| `compute_reward(self)` | Calculate rewards | Implement reward function and termination logic |
| `reset_idx(self, env_ids)` | Reset environments | Reset specific environments to initial state |

Sources: [isaacgymenvs/tasks/base/vec_task.py:348-359](), [isaacgymenvs/tasks/quadcopter.py:40-121](), [isaacgymenvs/tasks/base/vec_task.py:298-325]()

### Task Registration

After creating your custom task, register it in the `isaacgymenvs/tasks/__init__.py` file to make it accessible to the training system:

1. Import your task class at the top of the file:
   ```python
   from .your_task_file import YourTask
   ```

2. Add your task to the `isaacgym_task_map` dictionary:
   ```python
   isaacgym_task_map = {
       # ... existing tasks
       "YourTask": YourTask,
   }
   ```

Sources: [isaacgymenvs/tasks/__init__.py:29-114]()

### Example Task Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant CustomTask
    participant VecTask
    participant IsaacGym
    
    User->>CustomTask: Create new class inheriting VecTask
    CustomTask->>VecTask: Initialize with config
    VecTask->>IsaacGym: create_sim()
    CustomTask->>IsaacGym: Configure physics settings
    CustomTask->>IsaacGym: Load/create robot assets
    CustomTask->>IsaacGym: Create environments
    
    Note over CustomTask,VecTask: Training Loop
    
    VecTask->>CustomTask: pre_physics_step(actions)
    CustomTask->>IsaacGym: Apply actions to actors
    VecTask->>IsaacGym: Step simulation
    VecTask->>CustomTask: post_physics_step()
    CustomTask->>CustomTask: compute_observations()
    CustomTask->>CustomTask: compute_reward()
    CustomTask-->>VecTask: Return obs, rewards, resets
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:360-408](), [isaacgymenvs/tasks/quadcopter.py:301-380]()

## Customizing Training

In addition to creating custom tasks, the framework allows extensive customization of the training process.

### Training Configuration System

IsaacGymEnvs uses Hydra for configuration management, allowing you to override any aspect of the training configuration:

1. **Create a custom PPO configuration** file in `isaacgymenvs/cfg/train/YourTaskPPO.yaml`
2. **Override default parameters** like learning rate, network architecture, etc.
3. **Run training with your configuration** using command-line arguments

Sources: [isaacgymenvs/cfg/config.yaml:1-74](), [isaacgymenvs/train.py:38-69](), [isaacgymenvs/train.py:71-96]()

### Custom Network Architectures

You can define custom neural network architectures for your agents:

1. Create custom network builders (similar to the AMP network in the codebase)
2. Register these with the RL Games framework in the training script
3. Configure them in your training config file

```python
# Register new network architecture example
runner.algo_factory.register_builder('your_algo_name', lambda **kwargs : YourAgentClass(**kwargs))
runner.player_factory.register_builder('your_algo_name', lambda **kwargs : YourPlayerClass(**kwargs))
model_builder.register_model('your_model_name', lambda network, **kwargs : YourModelClass(network))
model_builder.register_network('your_network', lambda **kwargs : YourNetworkBuilder())
```

Sources: [isaacgymenvs/train.py:186-193]()

### Custom Observation Processing

For complex tasks with structured observations, you can customize observation processing:

```mermaid
flowchart LR
    A["Raw Environment\nObservations"] --> B["ComplexObsRLGPUEnv"]
    B -- "Dictionary Processing" --> C["Structured\nRLGames\nObservations"]
    C --> D["Policy Network"]
    
    subgraph "Observation Customization"
        B
        B1["gen_obs_dict()"]
        B2["gen_obs_space()"]
    end
    
    B --> B1
    B --> B2
```

Sources: [isaacgymenvs/utils/rlgames_utils.py:298-399]()

For complex observations, you can use dictionary-based observations by:

1. Setting up dictionary observation spaces in your task
2. Using the `ComplexObsRLGPUEnv` wrapper provided by the framework
3. Configuring the observation specification in your training script

Sources: [isaacgymenvs/utils/rlgames_utils.py:326-342](), [isaacgymenvs/utils/rlgames_utils.py:379-386]()

## Domain Randomization

Domain randomization is a key technique for developing robust policies that can transfer to the real world. IsaacGymEnvs provides tools for implementing both manual and automatic domain randomization.

### Implementing Domain Randomization

To add domain randomization to your custom task:

1. Create domain randomization configuration in your task config
2. Implement the `apply_randomizations` method from `VecTask`
3. Configure which physical properties to randomize

```python
# Example domain randomization parameters
dr_params = {
    "frequency": 10,  # How often to randomize
    "observations": {
        "range": [0, 0.2],
        "operation": "additive",
        "distribution": "gaussian"
    },
    "sim_params": {
        "gravity": {
            "range": [0.95, 1.05],
            "operation": "scaling",
            "distribution": "uniform"
        }
    },
    "actor_params": {
        "robot": {
            "dof_properties": {
                "damping": {
                    "range": [0.8, 1.2],
                    "operation": "scaling",
                    "distribution": "uniform"
                }
            }
        }
    }
}
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:610-829](), [isaacgymenvs/utils/dr_utils.py:30-227]()

## Putting It All Together

To create a fully functional custom environment with training:

1. Create your custom task class inheriting from `VecTask`
2. Register your task in `isaacgymenvs/tasks/__init__.py`
3. Create custom training configuration files
4. Run the training using the standard training script

```bash
python isaacgymenvs/train.py task=YourTask
```

### Extension Example Workflow

```mermaid
flowchart TD
    A["1. Extend VecTask Class"] --> B["2. Register Task in\n__init__.py"]
    B --> C["3. Create Training Config\n.yaml file"]
    C --> D["4. Run Training with\ntrain.py"]
    
    subgraph "Task Implementation"
        A1["Implement __init__()"]
        A2["Implement create_sim()"]
        A3["Implement pre_physics_step()"]
        A4["Implement post_physics_step()"]
        A5["Implement compute_reward()"]
        A6["Implement reset_idx()"]
        
        A --> A1
        A --> A2
        A --> A3
        A --> A4
        A --> A5
        A --> A6
    end
    
    subgraph "Config Customization"
        C1["Environment Parameters"]
        C2["PPO/SAC Parameters"]
        C3["Network Architecture"]
        C4["Domain Randomization"]
        
        C --> C1
        C --> C2
        C --> C3
        C --> C4
    end
```

Sources: [isaacgymenvs/train.py:123-146](), [isaacgymenvs/tasks/__init__.py:88-114]()

## Best Practices

When extending the framework, consider these best practices:

1. **Start with a similar existing task** as a reference implementation
2. **Maintain vectorization** for efficiency - avoid Python loops in core functions
3. **Use torch operations** for calculations to maintain GPU acceleration
4. **Handle resets properly** by implementing `reset_idx` correctly
5. **Design a meaningful reward function** that guides learning effectively
6. **Add domain randomization** to make policies robust for sim-to-real transfer
7. **Create a clear observation space** that provides necessary information for the task

Sources: [isaacgymenvs/tasks/base/vec_task.py:360-408](), [isaacgymenvs/tasks/quadcopter.py:359-418]()

By following this guide, you can extend the IsaacGymEnvs framework with custom environments and training configurations, leveraging the GPU-accelerated physics simulation to develop effective reinforcement learning policies for robotics tasks.

---

