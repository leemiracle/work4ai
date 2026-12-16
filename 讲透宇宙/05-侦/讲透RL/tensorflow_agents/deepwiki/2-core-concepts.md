<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/agents · page 2 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/agents/data_converter.py](tf_agents/agents/data_converter.py)
- [tf_agents/agents/data_converter_test.py](tf_agents/agents/data_converter_test.py)
- [tf_agents/environments/gym_wrapper.py](tf_agents/environments/gym_wrapper.py)
- [tf_agents/environments/gym_wrapper_test.py](tf_agents/environments/gym_wrapper_test.py)
- [tf_agents/environments/test_envs.py](tf_agents/environments/test_envs.py)
- [tf_agents/environments/test_envs_test.py](tf_agents/environments/test_envs_test.py)
- [tf_agents/environments/wrappers.py](tf_agents/environments/wrappers.py)
- [tf_agents/environments/wrappers_test.py](tf_agents/environments/wrappers_test.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py)
- [tf_agents/trajectories/policy_step.py](tf_agents/trajectories/policy_step.py)
- [tf_agents/trajectories/time_step.py](tf_agents/trajectories/time_step.py)
- [tf_agents/trajectories/time_step_test.py](tf_agents/trajectories/time_step_test.py)
- [tf_agents/trajectories/trajectory.py](tf_agents/trajectories/trajectory.py)
- [tf_agents/trajectories/trajectory_test.py](tf_agents/trajectories/trajectory_test.py)
- [tf_agents/typing/types.py](tf_agents/typing/types.py)
- [tf_agents/utils/value_ops.py](tf_agents/utils/value_ops.py)
- [tf_agents/utils/value_ops_test.py](tf_agents/utils/value_ops_test.py)

</details>



This page provides a high-level explanation of the fundamental abstractions in TF-Agents. Understanding these core concepts is essential for implementing reinforcement learning solutions using the library. For detailed information about specific components, see their dedicated pages linked throughout this document.

## Reinforcement Learning Overview

TF-Agents implements the standard reinforcement learning framework, where an agent learns to interact with an environment by selecting actions that maximize cumulative rewards. The following diagram illustrates this basic loop:

```mermaid
flowchart LR
    Agent --> Policy
    Policy -- "action" --> Environment
    Environment -- "observation, reward" --> Agent
```

The reinforcement learning process involves continuous interaction between an agent and environment, with data flowing between components in a specific format.

Sources:
- [tf_agents/trajectories/time_step.py:54-113]()
- [tf_agents/trajectories/policy_step.py:31-76]()
- [tf_agents/trajectories/trajectory.py:36-124]()

## Core Data Structures

TF-Agents uses three primary data structures to represent the flow of information in reinforcement learning:

```mermaid
graph TD
    TimeStep["TimeStep
    - step_type
    - observation
    - reward
    - discount"] --> Trajectory["Trajectory
    - step_type
    - observation
    - action
    - policy_info
    - next_step_type
    - reward
    - discount"]
    
    PolicyStep["PolicyStep
    - action
    - state
    - info"] --> Trajectory
```

### TimeStep

A `TimeStep` represents the output from an environment at each point of interaction. It encapsulates:

- `step_type`: Indicates whether the step is the first, a middle step, or the last step in an episode (`FIRST`, `MID`, or `LAST`)
- `observation`: The agent's view of the environment state
- `reward`: Scalar reward value received from the previous action (zero for first steps)
- `discount`: Factor for weighting future rewards (typically zero for terminal states)

```python
# Example of a TimeStep structure
TimeStep(
    step_type=StepType.MID,
    observation=array([0.24, -0.31, 0.18, 0.42]),
    reward=1.0,
    discount=0.99
)
```

Sources:
- [tf_agents/trajectories/time_step.py:54-113]()
- [tf_agents/trajectories/time_step_test.py:31-132]()

### PolicyStep

A `PolicyStep` is returned when a policy is asked to select an action. It contains:

- `action`: The selected action to take in the environment
- `state`: (Optional) Internal policy state, particularly important for stateful policies like RNNs
- `info`: Additional information like action log probabilities

```python
# Example of a PolicyStep structure
PolicyStep(
    action=array([1]),
    state=(),
    info=PolicyInfo(log_probability=array([-0.693]))
)
```

Sources:
- [tf_agents/trajectories/policy_step.py:31-76]()

### Trajectory

A `Trajectory` represents a sequence of aligned time steps with actions and policy information. It contains:

- `step_type`: Type of current step
- `observation`: Current observation
- `action`: Action taken at current step
- `policy_info`: Additional policy information
- `next_step_type`: Type of the next step
- `reward`: Reward received after taking the action
- `discount`: Discount factor for the next step

```python
# Example of a Trajectory structure
Trajectory(
    step_type=array([1, 1, 1]),  # MID steps
    observation=array([[0.2, 0.3], [0.1, 0.5], [0.4, 0.1]]),
    action=array([0, 1, 0]),
    policy_info=(),
    next_step_type=array([1, 1, 2]),  # Last step is LAST
    reward=array([1.0, 0.0, 2.0]),
    discount=array([0.9, 0.9, 0.0])
)
```

Sources:
- [tf_agents/trajectories/trajectory.py:36-124]()
- [tf_agents/trajectories/trajectory_test.py:33-106]()

## System Components and Interactions

TF-Agents organizes reinforcement learning into modular components that interact to form a complete system:

```mermaid
graph TD
    Agent["Agent
    (SAC, PPO, DQN, etc.)"] --> Policy["Policy
    (Greedy, Epsilon-Greedy, etc.)"]
    Agent --> ReplayBuffer["Replay Buffer
    (Uniform, Reverb)"]
    
    Policy --> Network["Networks
    (Q-Network, Actor-Critic, etc.)"]
    Driver["Driver
    (Step, Episode)"] --> Environment["Environment
    (Py, TF, Gym)"]
    Driver --> Policy
    Driver --> Observer["Observer"]
    
    Observer --> ReplayBuffer
    
    Environment --> TimeStep["TimeStep"]
    Policy --> TimeStep
    Policy --> PolicyStep["PolicyStep"]
    
    Spec["Specs System
    (TensorSpec, ArraySpec)"] --> Environment
    Spec --> Network
    Spec --> Agent
    
    Trajectory["Trajectory"] --> ReplayBuffer
```

### Environments

Environments define the tasks that agents learn to solve. They:
- Accept actions from agents
- Transition to new states based on these actions
- Provide observations and rewards back to the agent

TF-Agents provides several environment implementations and wrappers:

- `PyEnvironment`: Base class for Python environments
- `TFEnvironment`: TensorFlow-compatible environments
- `GymWrapper`: Integration with OpenAI Gym environments

Various environment wrappers modify environment behavior:
- `TimeLimit`: Ends episodes after a specified number of steps
- `ActionRepeat`: Repeats actions multiple times
- `FlattenObservationsWrapper`: Flattens nested observations

Sources:
- [tf_agents/environments/wrappers.py:45-96]()
- [tf_agents/environments/wrappers.py:98-134]()
- [tf_agents/environments/gym_wrapper.py:153-292]()

### Agents

Agents implement reinforcement learning algorithms that learn policies to maximize rewards. TF-Agents includes several agent implementations:

- Value-based: DQN, Categorical DQN
- Policy-gradient: REINFORCE, PPO
- Actor-critic: SAC, DDPG, TD3
- Offline RL: CQL-SAC

Each agent:
- Defines loss functions and optimization procedures
- Updates policies based on experience
- Manages training and evaluation

### Policies

Policies define how agents select actions based on observations. Common policy types include:

- `GreedyPolicy`: Always selects highest-value action
- `EpsilonGreedyPolicy`: Usually selects best action, occasionally explores randomly
- `BoltzmannPolicy`: Samples actions based on their relative values
- `PPOPolicy`: Uses clipped importance sampling for stable policy gradient updates

Sources:
- [tf_agents/trajectories/policy_step.py:31-76]()

### Networks

Networks are the neural networks that power policies and value functions:

- `EncodingNetwork`: Processes observations into features
- `QNetwork`: Estimates action values for DQN-type algorithms
- `ActorNetwork`: Outputs actions or action distributions
- `CriticNetwork`: Estimates state-action values
- `ValueNetwork`: Estimates state values

### Replay Buffers

Replay buffers store experience for agent training:

- `TFUniformReplayBuffer`: Simple buffer with uniform sampling
- `ReverbReplayBuffer`: Integration with Google's Reverb for efficient storage and prioritized sampling

### Drivers

Drivers manage the interaction between agents and environments:

- `DynamicEpisodeDriver`: Collects complete episodes
- `DynamicStepDriver`: Collects a specified number of steps

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Pol as Policy
    participant Drv as Driver
    participant Obs as Observer
    participant RB as Replay Buffer
    participant Agt as Agent
    
    Env->>Pol: TimeStep(observation)
    Note over Pol: Policy selects action
    Pol->>Drv: PolicyStep(action)
    Drv->>Env: action
    Note over Env: Environment transitions
    Env->>Drv: TimeStep(next_observation, reward)
    Drv->>Obs: Trajectory
    Obs->>RB: add_batch(Trajectory)
    
    loop Training
        Agt->>RB: get_next()
        RB->>Agt: sample batch
        Note over Agt: Agent updates networks
        Agt->>Pol: update policy
    end
```

Sources:
- [tf_agents/trajectories/time_step.py:54-113]()
- [tf_agents/trajectories/policy_step.py:31-76]()
- [tf_agents/trajectories/trajectory.py:36-124]()

### Specs System

The specs system describes the shapes, dtypes, and valid ranges of tensors:

- `ArraySpec`: For numpy arrays
- `TensorSpec`: For TensorFlow tensors
- `BoundedArraySpec` and `BoundedTensorSpec`: For values with min/max bounds

These specs are used to validate inputs and outputs throughout the system and for automatic tensor conversion.

Sources:
- [tf_agents/typing/types.py:42-133]()

## Typical Workflow Example

Below is a simplified example of how these components work together in a typical reinforcement learning scenario:

1. **Environment Setup**: Create an environment that conforms to the `PyEnvironment` or `TFEnvironment` interface
2. **Network Construction**: Create networks for your agent (e.g., Q-network, actor-critic networks)
3. **Agent Creation**: Instantiate an agent with the networks and appropriate hyperparameters
4. **Replay Buffer Setup**: Create a replay buffer to store experience
5. **Driver Configuration**: Configure a driver to collect experience
6. **Training Loop**:
   - Driver collects experience from the environment via the policy
   - Experience is stored in the replay buffer
   - Agent samples from the buffer and updates its networks
   - Process repeats until convergence

This modular design allows users to customize individual components while maintaining interoperability with the rest of the system.

| Component | Purpose | Examples |
|-----------|---------|----------|
| Environment | Defines the RL problem | CartPole, MountainCar, custom environments |
| Policy | Selects actions | Greedy, ε-greedy, stochastic policies |
| Agent | Implements RL algorithm | DQN, PPO, SAC, DDPG |
| Network | Powers learning | Dense networks, CNNs, RNNs |
| Replay Buffer | Stores experience | Uniform, prioritized replay |
| Driver | Manages interaction | Episode-based, step-based collection |

Sources:
- [tf_agents/environments/test_envs.py:32-65]()
- [tf_agents/environments/test_envs.py:78-117]()

Understanding these core concepts provides the foundation needed to build effective reinforcement learning systems with TF-Agents. For more detailed information on each component, refer to their dedicated pages.

---

