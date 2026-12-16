<!-- source: DeepWiki mcp.deepwiki.com · repo silvery107/rl-mpc-locomotion · page 5 Reinforcement Learning · fetched 2026-12-07 -->

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/robot_runner/__init__.py](MPC_Controller/robot_runner/__init__.py)
- [RL_Environment/WeightPolicy.py](RL_Environment/WeightPolicy.py)
- [RL_Environment/cfg/task/A1.yaml](RL_Environment/cfg/task/A1.yaml)
- [RL_Environment/tasks/__init__.py](RL_Environment/tasks/__init__.py)
- [RL_Environment/tasks/a1.py](RL_Environment/tasks/a1.py)
- [RL_Environment/tasks/aliengo.py](RL_Environment/tasks/aliengo.py)
- [RL_Environment/tasks/base/vec_task.py](RL_Environment/tasks/base/vec_task.py)
- [RL_Environment/tasks/go1.py](RL_Environment/tasks/go1.py)
- [RL_Environment/tasks/legged_config_ppo.py](RL_Environment/tasks/legged_config_ppo.py)
- [RL_Environment/train.py](RL_Environment/train.py)
- [RL_Environment/utils/rsl_rl_utils.py](RL_Environment/utils/rsl_rl_utils.py)

</details>



This page provides a technical overview of the reinforcement learning (RL) components used in the RL-MPC Locomotion framework. It covers the RL environment design, training infrastructure, policy deployment, and the critical integration with the Model Predictive Control (MPC) system. For details about the MPC controller itself, see [MPC Controller](#3), and for information about the finite state machine implementation, see [Finite State Machine](#4).

## Purpose and Role

The RL system serves as the high-level controller in the hierarchical control framework, providing optimized parameters to the low-level MPC controller. Instead of directly generating joint torques, the RL policy produces weights that tune the MPC controller's behavior, leveraging the benefits of both approaches:

- RL provides adaptability and learning from experience
- MPC supplies real-time optimization with model-based constraints

This approach allows the system to maintain control robustness while optimizing for complex locomotion behaviors across different terrains and scenarios.

Sources: [RL_Environment/tasks/aliengo.py:227-268](), [RL_Environment/WeightPolicy.py:94-123]()

## Architecture Overview

### RL System Architecture

```mermaid
flowchart TD
    subgraph "Simulation Environment"
        IsaacGym["Isaac Gym Simulator"]
        RobotTask["Robot Task (Aliengo/Go1/A1)"]
        Rewards["Reward Computation"]
        Reset["Environment Reset"]
        Observations["Observation Collection"]
    end

    subgraph "Training Infrastructure"
        PPO["PPO Algorithm"]
        OnPolicyRunner["On-Policy Runner"]
        Hydra["Hydra Configuration"]
        Checkpoints["Policy Checkpoints"]
    end

    subgraph "Policy Deployment"
        WeightPolicy["Weight Policy"]
        NNInference["Neural Network Inference"]
        MPC["MPC Controller"]
    end

    RobotTask --> Rewards
    RobotTask --> Observations
    RobotTask --> Reset
    RobotTask <--> IsaacGym

    Observations --> PPO
    Rewards --> PPO
    
    PPO <--> OnPolicyRunner
    Hydra --> OnPolicyRunner
    OnPolicyRunner --> Checkpoints
    
    Checkpoints --> WeightPolicy
    Observations --> WeightPolicy
    WeightPolicy --> NNInference
    NNInference --> MPC
```

Sources: [RL_Environment/train.py:30-93](), [RL_Environment/WeightPolicy.py:33-89]()

### RL-MPC Integration

```mermaid
sequenceDiagram
    participant StateEstimator as "State Estimator"
    participant RLPolicy as "RL Policy (ActorCritic)"
    participant MPCController as "MPC Controller"
    participant Simulator as "Isaac Gym Simulator"
    
    Simulator->>StateEstimator: Robot state (position, velocity)
    StateEstimator->>RLPolicy: Observations (robot state, commands)
    RLPolicy->>RLPolicy: Neural network inference
    RLPolicy->>MPCController: MPC parameters (weights)
    MPCController->>MPCController: Solve optimization problem
    MPCController->>Simulator: Joint torques
    Simulator->>Simulator: Apply physics simulation step
```

Sources: [RL_Environment/tasks/aliengo.py:227-268](), [RL_Environment/WeightPolicy.py:94-123]()

## Environment Implementation

The RL environment is implemented using Isaac Gym, a GPU-accelerated physics simulation framework that allows parallel training across multiple environments simultaneously. The environment wraps around robot-specific tasks (Aliengo, Go1, A1) that define the observation space, reward function, and action application.

### Observation Space

Each robot task constructs observations that include:

| Observation Component | Description | Normalization |
|-------|-------------|--------------|
| Base position | Robot base position (x, y, z) | None |
| Base linear velocity | Robot base linear velocity (scaled) | Multiplied by `linearVelocityScale` |
| Base angular velocity | Robot base angular velocity (scaled) | Multiplied by `angularVelocityScale` |
| Commands | Target velocities (x, y, yaw) (scaled) | Multiplied by velocity scales |
| Joint positions | Difference from default positions (scaled) | Multiplied by `dofPositionScale` |
| Joint velocities | Joint velocities (scaled) | Multiplied by `dofVelocityScale` |
| Previous actions | Last actions applied | None |

The observation has a total dimension of 48 components for each robot model.

Sources: [RL_Environment/tasks/aliengo.py:410-444](), [RL_Environment/tasks/go1.py:410-444]()

### Reward Function

The reward function incentivizes the robot to track commanded velocities while minimizing energy consumption and avoiding undesired behaviors:

```mermaid
graph TD
    subgraph "Reward Components"
        Track["Velocity Tracking Rewards"]
        Penalty["Penalty Rewards"]
    end
    
    subgraph "Velocity Tracking"
        LinearXY["Linear XY Velocity Tracking"]
        AngularZ["Angular Z Velocity Tracking"]
    end
    
    subgraph "Penalties"
        LinearZ["Linear Z Velocity Penalty"]
        AngularXY["Angular XY Velocity Penalty"]
        Torque["Torque Usage Penalty"]
        Collision["Knee Collision Penalty"]
    end
    
    Track --> LinearXY
    Track --> AngularZ
    
    Penalty --> LinearZ
    Penalty --> AngularXY
    Penalty --> Torque
    Penalty --> Collision
    
    LinearXY --> Total["Total Reward"]
    AngularZ --> Total
    LinearZ --> Total
    AngularXY --> Total
    Torque --> Total
    Collision --> Total
```

The reward calculation is implemented using JIT-compiled PyTorch functions for performance optimization.

Sources: [RL_Environment/tasks/aliengo.py:357-407](), [RL_Environment/tasks/go1.py:357-407]()

### Environment Reset

The environment is reset when:
- The robot base collides with the ground
- Knee or hip joints collide with objects
- The episode reaches the maximum length

During reset, the environment:
1. Randomizes joint positions and velocities
2. Resets the MPC controller state
3. Resets the robot's root state
4. Assigns new random velocity commands

Sources: [RL_Environment/tasks/aliengo.py:321-349](), [RL_Environment/tasks/go1.py:321-349]()

## Training Process

### Training Infrastructure

The training process uses the PPO (Proximal Policy Optimization) algorithm implemented in the `rsl_rl` package. The `OnPolicyRunner` class handles:

1. Environment interaction and data collection
2. Policy and value function updates
3. Logging and checkpointing
4. Learning rate scheduling

Training is configured through Hydra, allowing for flexible parameter tuning.

Sources: [RL_Environment/train.py:30-93](), [RL_Environment/tasks/legged_config_ppo.py:1-41]()

### Neural Network Architecture

The policy architecture consists of:

```mermaid
flowchart TD
    Obs["Observations (48)"] --> Actor["Actor Network
    Hidden: [512, 256, 128]
    Activation: ELU"]
    
    Obs --> Critic["Critic Network
    Hidden: [512, 256, 128]
    Activation: ELU"]
    
    Actor --> Actions["Actions (12)"]
    Critic --> Value["Value Estimate (1)"]
```

The actor outputs the mean of a Gaussian distribution, with a learned or fixed standard deviation. Actions are then sampled from this distribution during training.

Sources: [RL_Environment/tasks/legged_config_ppo.py:5-9]()

### Training Configuration

Key training hyperparameters include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning rate | 1.0e-3 | Initial learning rate |
| Schedule | Adaptive | Learning rate schedule (adjusts based on KL divergence) |
| Epochs | 5 | Number of policy update epochs per batch |
| Mini-batches | 4 | Number of mini-batches per update |
| Clip parameter | 0.2 | PPO clipping parameter |
| Value loss coefficient | 1.0 | Weight of value function loss |
| Entropy coefficient | 0.01 | Weight of entropy bonus |
| GAE lambda | 0.95 | GAE lambda parameter |
| Discount factor | 0.99 | Reward discount factor |
| Target KL | 0.01 | Target KL divergence for adaptive learning rate |

Sources: [RL_Environment/tasks/legged_config_ppo.py:11-24]()

## Weight Policy

The `WeightPolicy` class handles the deployment of trained policies. Rather than directly generating joint torques, the RL policy outputs parameters that are used to configure the MPC controller.

### Policy Loading and Inference

```mermaid
flowchart LR
    Checkpoint["Policy Checkpoint (.pth)"] --> Load["Load Model"]
    Load --> ActorCritic["ActorCritic Model"]
    
    StateEst["State Estimation"] --> ComputeObs["Compute Observations"]
    Commands["User Commands"] --> ComputeObs
    
    ComputeObs --> Obs["Observation Vector"]
    Obs --> ActorCritic
    ActorCritic --> RawActions["Raw Actions [-1, 1]"]
    
    RawActions --> Rescale["Rescale to MPC Parameters"]
    Rescale --> MPCParams["MPC Parameters"]
    
    MPCParams --> MPCController["MPC Controller"]
```

The `WeightPolicy` class:
1. Loads a trained model checkpoint
2. Processes observations from state estimation
3. Performs neural network inference
4. Rescales the outputs to appropriate MPC parameters
5. Provides these parameters to the MPC controller

Sources: [RL_Environment/WeightPolicy.py:33-161]()

### Integration with MPC

The key integration point between RL and MPC is in the `pre_physics_step` method of robot task classes, where actions from the RL policy are rescaled and provided to the MPC controller:

```python
# Rescale actions from [-1, 1] to MPC parameter range
actions_rescale = torch.mul(self.actions, 
                            torch.tensor(Parameters.MPC_param_scale,
                                        dtype=torch.float,
                                        device=self.device)).add(
                            torch.tensor(Parameters.MPC_param_const,
                                        dtype=torch.float,
                                        device=self.device))

# Convert to CPU for MPC controller
actions_cpu = actions_rescale.detach().cpu().numpy().astype(DTYPE)

# Feed actions into MPC controller for each environment
for idx, controller in enumerate(self.controllers):
    commands = np.concatenate((commands_cpu[idx], actions_cpu[idx], [0.0]), axis=0).astype(DTYPE)
    torques_cpu[idx] = controller.run(dof_state_cpu[idx*self.num_dof:(idx+1)*self.num_dof],
                                      root_states_cpu[idx],
                                      commands)
```

This mechanism allows the RL policy to tune the MPC controller's behavior without directly generating torques.

Sources: [RL_Environment/tasks/aliengo.py:227-268](), [RL_Environment/WeightPolicy.py:94-123]()

## Supported Robot Models

The system supports multiple robot models, each with its own RL task implementation:

1. **Aliengo**: Implementation in `RL_Environment/tasks/aliengo.py`
2. **Go1**: Implementation in `RL_Environment/tasks/go1.py`
3. **A1**: Implementation in `RL_Environment/tasks/a1.py`

Each robot task follows the same general structure but may have robot-specific parameters and configurations.

Sources: [RL_Environment/tasks/__init__.py:1-12]()

## Conclusion

The RL system in this codebase serves as a high-level controller that optimizes MPC parameters for quadruped locomotion. By integrating RL with MPC, the system combines the adaptability of learning-based approaches with the robustness of model-based control. The training process leverages GPU acceleration through Isaac Gym, allowing for efficient parallel simulation of many environments simultaneously.

This hierarchical approach enables the system to achieve complex locomotion behaviors while maintaining stability and control performance across different terrains and scenarios.

---

