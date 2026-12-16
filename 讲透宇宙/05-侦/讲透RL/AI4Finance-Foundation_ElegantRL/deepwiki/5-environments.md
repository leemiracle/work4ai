<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/ElegantRL · page 5 Environments · fetched 2026-11-13 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/helloworld/agent.rst](docs/source/helloworld/agent.rst)
- [docs/source/helloworld/env.rst](docs/source/helloworld/env.rst)
- [docs/source/helloworld/net.rst](docs/source/helloworld/net.rst)
- [docs/source/tutorial/BipedalWalker-v3.rst](docs/source/tutorial/BipedalWalker-v3.rst)
- [docs/source/tutorial/Creating_VecEnv.rst](docs/source/tutorial/Creating_VecEnv.rst)
- [docs/source/tutorial/LunarLanderContinuous-v2.rst](docs/source/tutorial/LunarLanderContinuous-v2.rst)
- [docs/source/tutorial/elegantrl-podracer.rst](docs/source/tutorial/elegantrl-podracer.rst)
- [docs/source/tutorial/isaacgym.rst](docs/source/tutorial/isaacgym.rst)
- [docs/source/tutorial/redq.rst](docs/source/tutorial/redq.rst)

</details>



This page documents the environment system in ElegantRL, which provides a standardized interface for reinforcement learning environments and includes support for various environment types, from standard Gym/Gymnasium environments to high-performance vectorized environments for parallel simulation. For information about training with these environments, see [Training System](#4).

## Environment System Overview

The environment system in ElegantRL provides a consistent interface for different types of environments while enabling high-performance parallel simulation through GPU acceleration. This system is designed to support both standard single-process environments and massively parallel vectorized environments.

```mermaid
graph TD
    EnvSystem["Environment System"] -->|"wraps"| StandardEnv["Standard Environments\nGym/Gymnasium"]
    EnvSystem -->|"wraps"| VectorizedEnv["Vectorized Environments\nCUDA-accelerated"]
    EnvSystem -->|"wraps"| ThirdPartyEnv["Third-Party Environments\nIsaac Gym"]
    
    EnvSystem -->|"provides"| EnvFunctions["Utility Functions"]
    EnvFunctions -->|"function"| GetGymEnvArgs["get_gym_env_args()"]
    EnvFunctions -->|"function"| BuildEnv["build_env()"]
    
    EnvSystem -->|"standardizes"| EnvInterface["Environment Interface"]
    EnvInterface -->|"method"| Reset["reset()"]
    EnvInterface -->|"method"| Step["step(action)"]
    
    TrainSystem["Training System"] -->|"uses"| EnvSystem
    Agent["Agent"] -->|"interacts with"| EnvSystem
```

Sources: `docs/source/helloworld/env.rst`, `docs/source/tutorial/isaacgym.rst`, `docs/source/tutorial/Creating_VecEnv.rst`

## Environment Integration in Training Process

Environments in ElegantRL are integrated into the training process through a standardized interface. During training, the environment receives actions from the agent, executes them, and returns the next state, reward, and done signal to the agent.

```mermaid
sequenceDiagram
    participant Agent as "AgentBase"
    participant Env as "Environment"
    participant Buffer as "ReplayBuffer"
    
    Note over Env: Initialized with env_func and env_args
    
    Agent->>Env: choose_action(state)
    Env->>Env: step(action)
    Env->>Agent: next_state, reward, done, info
    Agent->>Buffer: store_transition(state, action, reward, next_state, done)
    Agent->>Agent: update_net()
    
    alt done is True
        Env->>Env: reset()
    end
```

Sources: `docs/source/tutorial/BipedalWalker-v3.rst`, `docs/source/tutorial/LunarLanderContinuous-v2.rst`

## Supported Environment Types

### Standard Gym/Gymnasium Environments

ElegantRL seamlessly integrates with standard OpenAI Gym/Gymnasium environments such as BipedalWalker-v3 and LunarLanderContinuous-v2. These environments are created using the `gym.make()` function.

Example environment configuration for BipedalWalker-v3:

```python
env_func = gym.make
env_args = {
    'env_num': 1,
    'env_name': 'BipedalWalker-v3',
    'max_step': 1600,
    'state_dim': 24,
    'action_dim': 4,
    'if_discrete': False,
    'target_return': 300,
    'id': 'BipedalWalker-v3',
}
```

The `get_gym_env_args()` function is used to extract these parameters from a Gym environment:

```python
get_gym_env_args(gym.make('BipedalWalker-v3'), if_print=True)
```

Sources: `docs/source/tutorial/BipedalWalker-v3.rst:36-54`, `docs/source/tutorial/LunarLanderContinuous-v2.rst:34-55`

### Vectorized Environments (VecEnv)

Vectorized environments enable parallel simulation by processing multiple environment instances simultaneously. ElegantRL supports creating custom vectorized environments for GPU acceleration, which significantly improves training throughput.

```mermaid
graph TD
    VecEnv["VecEnv"] -->|"contains"| Env1["Environment 1"]
    VecEnv -->|"contains"| Env2["Environment 2"]
    VecEnv -->|"contains"| Env3["Environment 3"]
    VecEnv -->|"contains"| EnvN["Environment N"]
    
    Agent["AgentBase"] -->|"actions[env_num, action_dim]"| VecEnv
    VecEnv -->|"states[env_num, state_dim], rewards[env_num], dones[env_num]"| Agent
    
    TorchTensor["torch.Tensor"] -->|"enables"| ParallelComputation["Parallel Computation"]
    ParallelComputation -->|"accelerates"| VecEnv
    
    VecEnv -->|"method"| Reset["reset() → states"]
    VecEnv -->|"method"| Step["step(actions) → states, rewards, dones, info"]
    VecEnv -->|"property"| EnvNum["env_num"]
    VecEnv -->|"property"| Device["device (CUDA tensor location)"]
```

A key example is the `ChasingVecEnv` environment, which demonstrates the implementation of a GPU-accelerated vectorized environment:

```python
class ChasingVecEnv:
    def __init__(self, dim=2, env_num=4096, device_id=0):
        self.env_num = env_num
        self.device = torch.device(f"cuda:{device_id}")
        # Initialize environment state using torch tensors
        
    def reset(self):
        # Reset all environments in parallel
        return self.get_state()
        
    def step(self, actions):
        # Process batch of actions in parallel
        # Update environment state using tensor operations
        # Calculate rewards and done flags
        return next_states, rewards, dones, info
```

Sources: `docs/source/tutorial/Creating_VecEnv.rst:10-112`

### NVIDIA Isaac Gym Integration

ElegantRL integrates with NVIDIA Isaac Gym, a high-performance physics simulation environment for reinforcement learning research. Isaac Gym enables thousands of environments to run in parallel on a single GPU, achieving orders of magnitude faster training.

ElegantRL provides wrappers `IsaacVecEnv` and `IsaacOneEnv` to interface with Isaac Gym:

```python
env_func = IsaacVecEnv
env_args = {
    'env_num': 4096,
    'env_name': 'Ant',
    'max_step': 1000,
    'state_dim': 60,
    'action_dim': 8,
    'if_discrete': False,
    'target_return': 14000.0,
    'device_id': None,  # set by worker
    'if_print': False,
}
```

The `IsaacVecEnv` wrapper enables massively parallel simulation for training, while `IsaacOneEnv` is used for evaluation purposes:

```python
args.eval_env_func = IsaacOneEnv
args.eval_env_args = args.env_args.copy()
args.eval_env_args['env_num'] = 1
```

Sources: `docs/source/tutorial/isaacgym.rst:9-80`, `docs/source/tutorial/elegantrl-podracer.rst:71-119`

## Environment Configuration

Environment configuration in ElegantRL typically involves specifying an environment creation function (`env_func`) and a dictionary of environment parameters (`env_args`). These are passed to the `Arguments` class during initialization:

```mermaid
graph TD
    Arguments["Arguments Class"] -->|"initializes with"| EnvFunc["env_func\n(Environment Creation Function)"]
    Arguments -->|"initializes with"| EnvArgs["env_args\n(Environment Parameters Dictionary)"]
    
    EnvArgs -->|"parameter"| EnvNum["env_num\n(Number of environments)"]
    EnvArgs -->|"parameter"| EnvName["env_name\n(Environment name)"]
    EnvArgs -->|"parameter"| MaxStep["max_step\n(Maximum steps per episode)"]
    EnvArgs -->|"parameter"| StateDim["state_dim\n(State dimension)"]
    EnvArgs -->|"parameter"| ActionDim["action_dim\n(Action dimension)"]
    EnvArgs -->|"parameter"| IfDiscrete["if_discrete\n(Is action space discrete?)"]
    EnvArgs -->|"parameter"| TargetReturn["target_return\n(Target performance)"]
    EnvArgs -->|"parameter"| DeviceID["device_id\n(GPU ID for vectorized envs)"]
```

Common environment parameters include:

| Parameter | Description |
|-----------|-------------|
| `env_num` | Number of environments (1 for standard, many for vectorized) |
| `env_name` | Name of the environment |
| `max_step` | Maximum steps per episode |
| `state_dim` | Dimension of the state space |
| `action_dim` | Dimension of the action space |
| `if_discrete` | Boolean indicating if the action space is discrete |
| `target_return` | Target return to achieve |
| `device_id` | GPU device ID (for vectorized environments) |

Example configuration:

```python
args = Arguments(AgentPPO, env_func=env_func, env_args=env_args)
```

Sources: `docs/source/tutorial/BipedalWalker-v3.rst:56-79`, `docs/source/tutorial/LunarLanderContinuous-v2.rst:58-81`, `docs/source/tutorial/isaacgym.rst:63-80`

## Scaling Environments for Parallel Training

ElegantRL supports various levels of environment parallelism to accelerate training:

1. **Single-process training**: Uses one environment instance
2. **Multi-process training**: Distributes environment interaction across multiple worker processes
3. **GPU-accelerated vectorized environments**: Simulates thousands of environments in parallel on a single GPU
4. **Multi-GPU training**: Distributes vectorized environments across multiple GPUs

```mermaid
graph TD
    ParallelTraining["Parallel Training Approaches"] -->|"approach"| SingleProcess["Single-Process Training\n(One environment)"]
    ParallelTraining -->|"approach"| MultiProcess["Multi-Process Training\n(Multiple worker processes)"]
    ParallelTraining -->|"approach"| VectorizedEnv["GPU-Accelerated VecEnv\n(Thousands of environments)"]
    ParallelTraining -->|"approach"| MultiGPU["Multi-GPU Training\n(Multiple VecEnvs across GPUs)"]
    
    VectorizedEnv -->|"implementation"| IsaacGym["IsaacVecEnv\n(4096+ parallel environments)"]
    VectorizedEnv -->|"implementation"| CustomVecEnv["Custom VecEnv\n(ChasingVecEnv)"]
    
    ElegantRLPodracer["Tournament-based Ensemble Training"] -->|"utilizes"| MultiGPU
```

For vectorized environments, choosing the appropriate `env_num` is critical for performance. Higher values (e.g., 4096 for Isaac Gym) can dramatically accelerate training by leveraging GPU parallelism.

Sources: `docs/source/tutorial/BipedalWalker-v3.rst:93-129`, `docs/source/tutorial/isaacgym.rst:34-55`, `docs/source/tutorial/elegantrl-podracer.rst:10-41`

## Summary

The environment system in ElegantRL provides a flexible and high-performance framework for reinforcement learning environments. It supports standard Gym/Gymnasium environments, custom vectorized environments, and integration with third-party systems like NVIDIA Isaac Gym. This design enables efficient utilization of computational resources, from single-process training to massively parallel simulation on multiple GPUs.

The environment system is tightly integrated with the training system, allowing for seamless experimentation across different environments and training configurations. By leveraging GPU acceleration for vectorized environments, ElegantRL can achieve orders of magnitude faster training compared to traditional approaches.

Sources: All referenced files

---

