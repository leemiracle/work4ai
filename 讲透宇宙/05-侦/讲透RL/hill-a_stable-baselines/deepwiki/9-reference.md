<!-- source: DeepWiki mcp.deepwiki.com · repo hill-a/stable-baselines · page 9 Reference · fetched 2026-11-13 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [docs/common/monitor.rst](docs/common/monitor.rst)
- [docs/guide/custom_policy.rst](docs/guide/custom_policy.rst)
- [docs/misc/projects.rst](docs/misc/projects.rst)
- [docs/modules/ddpg.rst](docs/modules/ddpg.rst)
- [docs/modules/dqn.rst](docs/modules/dqn.rst)
- [docs/modules/sac.rst](docs/modules/sac.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [tests/test_custom_policy.py](tests/test_custom_policy.py)

</details>



This page provides a comprehensive reference to stable-baselines components, community projects, and documentation resources. It serves as the central hub for accessing API documentation, finding code examples, and discovering real-world applications of the library.

For detailed API documentation of individual classes and methods, see [API Documentation](#9.1). For hands-on examples and community projects, see [Examples and Projects](#9.2).

## Core Algorithm Classes

The stable-baselines library organizes reinforcement learning algorithms into distinct classes based on their learning approach and implementation requirements.

```mermaid
graph TB
    subgraph "stable_baselines Package"
        INIT["__init__.py<br/>Algorithm Imports"]
    end
    
    subgraph "On-Policy Algorithms"
        PPO2["PPO2<br/>stable_baselines.PPO2"]
        A2C["A2C<br/>stable_baselines.A2C"]
        TRPO["TRPO<br/>stable_baselines.TRPO"]
        ACER["ACER<br/>stable_baselines.ACER"]
        PPO1["PPO1<br/>stable_baselines.PPO1"]
        ACKTR["ACKTR<br/>stable_baselines.ACKTR"]
    end
    
    subgraph "Off-Policy Algorithms"
        DQN["DQN<br/>stable_baselines.DQN<br/>stable_baselines.deepq"]
        DDPG["DDPG<br/>stable_baselines.DDPG<br/>stable_baselines.ddpg"]
        SAC["SAC<br/>stable_baselines.SAC<br/>stable_baselines.sac"]
        TD3["TD3<br/>stable_baselines.TD3"]
    end
    
    subgraph "Meta-Learning Extensions"
        HER["HER<br/>stable_baselines.HER"]
        GAIL["GAIL<br/>stable_baselines.GAIL"]
    end
    
    INIT --> PPO2
    INIT --> A2C
    INIT --> TRPO
    INIT --> ACER
    INIT --> PPO1
    INIT --> ACKTR
    INIT --> DQN
    INIT --> DDPG
    INIT --> SAC
    INIT --> TD3
    INIT --> HER
    INIT --> GAIL
```

**Sources**: [docs/modules/dqn.rst:1-226](), [docs/modules/ddpg.rst:1-228](), [docs/modules/sac.rst:1-209](), [tests/test_custom_policy.py:54-64]()

## Policy Architecture Reference

Policy networks define the neural network architectures that map observations to actions. Each algorithm type requires specific policy interfaces.

```mermaid
graph LR
    subgraph "Common Policies (stable_baselines.common.policies)"
        FEEDFORWARD["FeedForwardPolicy<br/>Base class for MLP/CNN"]
        ACTORCRITIC["ActorCriticPolicy<br/>Full control implementation"]
        LSTM["LstmPolicy<br/>Recurrent networks"]
    end
    
    subgraph "Algorithm-Specific Policies"
        DQNPOL["DQNPolicy<br/>stable_baselines.deepq.policies.FeedForwardPolicy"]
        DDPGPOL["DDPGPolicy<br/>stable_baselines.ddpg.policies.FeedForwardPolicy"]
        SACPOL["SACPolicy<br/>stable_baselines.sac.policies.FeedForwardPolicy"]
    end
    
    subgraph "Built-in Policy Types"
        MLP["MlpPolicy<br/>Multi-layer perceptron"]
        CNN["CnnPolicy<br/>Convolutional networks"]
        LNMLP["LnMlpPolicy<br/>Layer-normalized MLP"]
        LNCNN["LnCnnPolicy<br/>Layer-normalized CNN"]
    end
    
    FEEDFORWARD --> MLP
    FEEDFORWARD --> CNN
    FEEDFORWARD --> LNMLP
    FEEDFORWARD --> LNCNN
    
    DQNPOL --> MLP
    DDPGPOL --> MLP  
    SACPOL --> MLP
    
    DQNPOL --> CNN
    DDPGPOL --> CNN
    SACPOL --> CNN
```

**Sources**: [docs/guide/custom_policy.rst:1-247](), [tests/test_custom_policy.py:17-51](), [docs/modules/dqn.rst:119-142](), [docs/modules/ddpg.rst:97-120](), [docs/modules/sac.rst:103-126]()

## Algorithm Support Matrix

| Algorithm | Class | Recurrent | Multi-process | Discrete Actions | Continuous Actions |
|-----------|--------|-----------|---------------|------------------|-------------------|
| **PPO2** | `stable_baselines.PPO2` | ✔️ | ✔️ | ✔️ | ✔️ |
| **A2C** | `stable_baselines.A2C` | ✔️ | ✔️ | ✔️ | ✔️ |
| **DQN** | `stable_baselines.DQN` | ❌ | ❌ | ✔️ | ❌ |
| **DDPG** | `stable_baselines.DDPG` | ❌ | ✔️ (MPI) | ❌ | ✔️ |
| **SAC** | `stable_baselines.SAC` | ❌ | ❌ | ❌ | ✔️ |
| **TRPO** | `stable_baselines.TRPO` | ❌ | ✔️ (MPI) | ✔️ | ✔️ |

**Sources**: [docs/modules/dqn.rst:42-57](), [docs/modules/ddpg.rst:39-54](), [docs/modules/sac.rst:51-66]()

## Core Utility Classes

Essential utility classes for environment management, monitoring, and training infrastructure:

### Environment Management
- **`DummyVecEnv`** - Single-process vectorized environment wrapper
- **`SubprocVecEnv`** - Multi-process vectorized environment wrapper  
- **`VecNormalize`** - Observation and reward normalization wrapper

### Monitoring and Logging
- **`Monitor`** - Episode statistics tracking wrapper at [stable_baselines.bench.monitor]()
- **`Logger`** - TensorBoard, CSV, and JSON logging system
- **`CallbackList`** - Training callback management

### Noise Classes (for DDPG/SAC)
- **`NormalActionNoise`** - Gaussian action noise
- **`OrnsteinUhlenbeckActionNoise`** - Correlated action noise
- **`AdaptiveParamNoiseSpec`** - Parameter space noise

**Sources**: [docs/modules/ddpg.rst:122-136](), [docs/common/monitor.rst:1-8]()

## Custom Policy Creation

The library supports extensive policy customization through inheritance and configuration:

### Using `policy_kwargs`
```python
policy_kwargs = dict(act_fun=tf.nn.tanh, net_arch=[32, 32])
model = PPO2("MlpPolicy", env, policy_kwargs=policy_kwargs)
```

### Custom Policy Classes
```python
class CustomPolicy(FeedForwardPolicy):
    def __init__(self, *args, **kwargs):
        super(CustomPolicy, self).__init__(*args, **kwargs,
                                         net_arch=[128, 128, 128],
                                         feature_extraction="mlp")
```

### Policy Registration
```python
from stable_baselines.common.policies import register_policy
register_policy('CustomPolicy', CustomPolicy)
model = A2C(policy='CustomPolicy', env='CartPole-v1')
```

**Sources**: [docs/guide/custom_policy.rst:9-33](), [docs/guide/custom_policy.rst:82-106](), [tests/test_custom_policy.py:67-101]()

## Community Projects

The stable-baselines ecosystem includes numerous real-world applications and research projects:

### Research Applications
- **Adversarial Policies** - Multi-agent attack policies using Ray and Sacred
- **Air Learning** - UAV research platform with DQN and PPO implementations  
- **QuaRL** - Quantization effects study framework
- **Fenics-DRL** - Fluid mechanics control using reinforcement learning

### Robotics Projects  
- **S-RL Toolbox** - Robotics state representation learning (original stable-baselines project)
- **Roboy** - Tendon-driven robot shoulder control with PPO/SAC
- **Mobile Robot Navigation** - ROS-integrated dynamic obstacle avoidance

### Game and Simulation Projects
- **Slime Volleyball** - Multi-agent self-play environment
- **Snake Game AI** - Browser-based RL with TensorFlow.js export
- **FZERO AI** - Self-driving car tutorial series

**Sources**: [docs/misc/projects.rst:1-217]()

## Algorithm-Specific Features

### DQN Extensions
- **Double Q-Learning** - Enabled by default, disable with constructor parameter
- **Dueling Networks** - Enabled by default, see Issue #406 for disabling
- **Prioritized Experience Replay** - Available through replay buffer configuration

### DDPG Requirements
- **OpenMPI** - Required for multi-processing support
- **Action Noise** - `OrnsteinUhlenbeckActionNoise` or `NormalActionNoise`
- **Parameter Noise** - `AdaptiveParamNoiseSpec` for exploration

### SAC Characteristics
- **Entropy Regularization** - Uses entropy coefficient (inverse of reward scale)
- **ReLU Activation** - Default policies use ReLU instead of tanh
- **Continuous Actions Only** - Does not support discrete action spaces

**Sources**: [docs/modules/dqn.rst:35-40](), [docs/modules/ddpg.rst:10-13](), [docs/modules/sac.rst:39-48]()

## Training Callback Variables

Each algorithm exposes different variables during training for monitoring and debugging:

### Common Variables (All Algorithms)
- `self.timestep` - Current training timestep
- `total_timesteps` - Total training steps
- `episode_rewards` - List of episode rewards
- `obs`, `new_obs` - Current and next observations
- `action`, `reward`, `done` - Step transition data

### Algorithm-Specific Variables
- **DQN**: `td_errors`, `batch_idxes`, `can_sample`
- **DDPG**: `actor_loss`, `critic_loss`, `epoch_episodes` 
- **SAC**: `grad_step`, `n_updates`, `current_lr`

**Sources**: [docs/modules/dqn.rst:175-226](), [docs/modules/ddpg.rst:165-228](), [docs/modules/sac.rst:160-209]()

## Documentation Structure

- **Algorithm Guides** - Detailed usage examples and parameter explanations
- **Policy Documentation** - Custom policy creation and built-in options  
- **Environment Wrappers** - VecEnv, Monitor, and normalization utilities
- **Community Examples** - Real-world projects and research applications

For comprehensive API documentation including all class methods and parameters, see [API Documentation](#9.1). For practical examples and community projects, see [Examples and Projects](#9.2).

---

