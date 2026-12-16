<!-- source: DeepWiki mcp.deepwiki.com · repo alex-petrenko/sample-factory · page 5 Environment Integration · fetched 2026-11-13 -->

# Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [sample_factory/algo/utils/make_env.py](sample_factory/algo/utils/make_env.py)
- [sample_factory/algo/utils/model_sharing.py](sample_factory/algo/utils/model_sharing.py)
- [sample_factory/algo/utils/running_mean_std.py](sample_factory/algo/utils/running_mean_std.py)
- [sample_factory/envs/env_wrappers.py](sample_factory/envs/env_wrappers.py)
- [sample_factory/launcher/run_slurm.py](sample_factory/launcher/run_slurm.py)
- [sample_factory/pbt/population_based_training.py](sample_factory/pbt/population_based_training.py)
- [sample_factory/utils/normalize.py](sample_factory/utils/normalize.py)
- [sf_examples/brax/brax_render.py](sf_examples/brax/brax_render.py)
- [sf_examples/brax/train_brax.py](sf_examples/brax/train_brax.py)
- [sf_examples/isaacgym_examples/experiments/isaacgym_runs.py](sf_examples/isaacgym_examples/experiments/isaacgym_runs.py)
- [sf_examples/train_custom_env_custom_model.py](sf_examples/train_custom_env_custom_model.py)
- [sf_examples/train_custom_multi_env.py](sf_examples/train_custom_multi_env.py)
- [tests/envs/dmlab/test_dmlab.py](tests/envs/dmlab/test_dmlab.py)
- [tests/examples/test_example_multi.py](tests/examples/test_example_multi.py)

</details>



This page provides an overview of how Sample Factory integrates with reinforcement learning environments, including the standardization system, wrapper architecture, and multi-agent support. For detailed information about the core environment system components, see [Environment System](#5.1). For guides on using specific built-in environments, see [Built-in Environments](#5.2). For creating custom environments, see [Custom Environments](#5.3).

## Environment Creation System

Sample Factory uses a centralized environment creation system built around the `make_env` function pattern. This system ensures all environments are properly configured and wrapped before being used by the training pipeline.

```mermaid
graph TB
    subgraph "Environment Registration"
        REG["register_env()"]
        FACTORY["Environment Factory Function"]
    end
    
    subgraph "Environment Creation"
        CREATE_ENV["create_env()"]
        MAKE_ENV_BATCHED["make_env_func_batched()"]
        MAKE_ENV_NON_BATCHED["make_env_func_non_batched()"]
    end
    
    subgraph "Wrapper Pipeline"
        DICT_WRAPPER["BatchedDictObservationsWrapper"]
        MULTIAGENT_WRAPPER["BatchedMultiAgentWrapper"]
        VECENV_WRAPPER["BatchedVecEnv"]
        TENSOR_CONVERSION["Tensor Conversion"]
    end
    
    subgraph "Final Environment"
        STANDARDIZED_ENV["Standardized Environment<br/>Dict[str, Tensor] observations<br/>Tensor rewards/dones"]
    end
    
    REG --> FACTORY
    FACTORY --> CREATE_ENV
    CREATE_ENV --> MAKE_ENV_BATCHED
    CREATE_ENV --> MAKE_ENV_NON_BATCHED
    
    MAKE_ENV_BATCHED --> DICT_WRAPPER
    DICT_WRAPPER --> MULTIAGENT_WRAPPER
    MULTIAGENT_WRAPPER --> VECENV_WRAPPER
    VECENV_WRAPPER --> TENSOR_CONVERSION
    TENSOR_CONVERSION --> STANDARDIZED_ENV
```

**Environment Creation Flow**

Sources: [sample_factory/algo/utils/make_env.py:338-351](), [sample_factory/envs/create_env.py]()

The environment creation process follows a standardized pipeline:

1. **Registration**: Environments are registered using `register_env()` with a factory function
2. **Creation**: The `create_env()` function calls the appropriate factory
3. **Wrapper Application**: A series of wrappers standardize the environment interface
4. **Vectorization**: Environments are wrapped for either batched or non-batched sampling

## Environment Wrappers and Standardization

Sample Factory applies a comprehensive wrapper system to ensure all environments conform to a standard interface, regardless of their original implementation.

```mermaid
graph LR
    subgraph "Raw Environment"
        RAW_ENV["Any Gymnasium Environment<br/>- Various obs formats<br/>- Single/Multi-agent<br/>- Different return types"]
    end
    
    subgraph "Observation Standardization"
        DICT_OBS["_DictObservationsWrapper<br/>Ensures dict observations"]
        CHW["PixelFormatChwWrapper<br/>HWC → CHW for images"]
        RESIZE["ResizeWrapper<br/>Image resizing"]
    end
    
    subgraph "Multi-Agent Handling"
        MA_CHECK{"is_multiagent_env()"}
        MA_WRAPPER["BatchedMultiAgentWrapper<br/>Single → Multi-agent"]
        LIST_TO_DICT["BatchedListToDictWrapper<br/>List → Dict conversion"]
    end
    
    subgraph "Vectorization"
        VEC_ENV["BatchedVecEnv<br/>Tensor conversion<br/>Batch handling"]
        SEQ_VEC["SequentialVectorizeWrapper<br/>Multiple env instances"]
    end
    
    RAW_ENV --> DICT_OBS
    DICT_OBS --> CHW
    CHW --> RESIZE
    RESIZE --> MA_CHECK
    
    MA_CHECK -->|"Single Agent"| MA_WRAPPER
    MA_CHECK -->|"Multi Agent"| LIST_TO_DICT
    
    MA_WRAPPER --> VEC_ENV
    LIST_TO_DICT --> VEC_ENV
    VEC_ENV --> SEQ_VEC
```

**Key Wrapper Classes**

Sources: [sample_factory/algo/utils/make_env.py:48-237](), [sample_factory/envs/env_wrappers.py:25-458]()

- **`BatchedDictObservationsWrapper`**: Converts observations to dictionary format with `obs` key
- **`BatchedMultiAgentWrapper`**: Wraps single-agent environments to appear as multi-agent with 1 agent
- **`BatchedVecEnv`**: Ensures tensor-based observations and rewards for efficient computation
- **`SequentialVectorizeWrapper`**: Combines multiple environment instances for increased throughput

## Multi-Agent Support

Sample Factory provides comprehensive multi-agent support through automatic detection and standardization.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `get_multiagent_info()` | Detects if environment is multi-agent | Returns `(is_multiagent, num_agents)` |
| `BatchedMultiAgentWrapper` | Converts single-agent to multi-agent | Wraps actions/observations in lists |
| `NonBatchedMultiAgentWrapper` | Non-batched multi-agent handling | For policy-specific agent handling |

**Multi-Agent Detection Logic**

Sources: [sample_factory/algo/utils/make_env.py:36-45]()

```python
def get_multiagent_info(env: Any) -> Tuple[bool, int]:
    num_agents = env.num_agents if hasattr(env, "num_agents") else 1
    is_multiagent = env.is_multiagent if hasattr(env, "is_multiagent") else num_agents > 1
    return is_multiagent, num_agents
```

Environments can specify multi-agent behavior through:
- `num_agents` attribute: Number of agents in the environment
- `is_multiagent` attribute: Explicit multi-agent flag

## Vectorization Systems

Sample Factory supports two vectorization approaches depending on sampling strategy:

```mermaid
graph TB
    subgraph "Batched Sampling"
        BATCHED_INPUT["Tensor Actions<br/>[batch_size, action_dim]"]
        BATCHED_VEC["BatchedVecEnv"]
        BATCHED_OUTPUT["Dict[str, Tensor]<br/>observations, rewards, dones"]
    end
    
    subgraph "Non-Batched Sampling"
        NON_BATCHED_INPUT["List[Actions]<br/>Per-agent actions"]
        NON_BATCHED_VEC["NonBatchedVecEnv"]
        NON_BATCHED_OUTPUT["List[Dict]<br/>Per-agent observations"]
    end
    
    subgraph "Sequential Vectorization"
        SEQ_VEC["SequentialVectorizeWrapper<br/>Multiple env instances"]
        TRAINING_INFO["TrainingInfoInterface<br/>Shared training state"]
        REWARD_SHAPING["RewardShapingInterface<br/>Dynamic reward modification"]
    end
    
    BATCHED_INPUT --> BATCHED_VEC
    BATCHED_VEC --> BATCHED_OUTPUT
    
    NON_BATCHED_INPUT --> NON_BATCHED_VEC
    NON_BATCHED_VEC --> NON_BATCHED_OUTPUT
    
    BATCHED_VEC --> SEQ_VEC
    NON_BATCHED_VEC --> SEQ_VEC
    SEQ_VEC --> TRAINING_INFO
    SEQ_VEC --> REWARD_SHAPING
```

**Vectorization Comparison**

Sources: [sample_factory/algo/utils/make_env.py:147-382]()

| Approach | Use Case | Data Format | Performance |
|----------|----------|-------------|-------------|
| **Batched** | Homogeneous agents, GPU acceleration | Tensors | Higher throughput |
| **Non-Batched** | Heterogeneous agents, different policies | Lists of dicts | More flexible |

## Environment Registration

Environments are registered through a factory function pattern that enables lazy loading and configuration.

**Registration Example**

Sources: [sf_examples/train_custom_env_custom_model.py:134-136](), [sf_examples/train_custom_multi_env.py:138-140]()

```python
def make_custom_env_func(full_env_name, cfg=None, _env_config=None, render_mode=None):
    return CustomEnv(full_env_name, cfg, render_mode=render_mode)

def register_custom_components():
    register_env("my_custom_env_v1", make_custom_env_func)
    global_model_factory().register_encoder_factory(make_custom_encoder)
```

**Factory Function Requirements**:
- `full_env_name`: String identifier for the environment
- `cfg`: Configuration object with environment parameters  
- `_env_config`: Optional additional configuration
- `render_mode`: Optional rendering mode specification

## Integration Examples

### Single-Agent Environment

Sources: [sf_examples/train_custom_env_custom_model.py:30-72]()

```python
class CustomEnv(gym.Env, TrainingInfoInterface, RewardShapingInterface):
    def __init__(self, full_env_name, cfg, render_mode=None):
        self.observation_space = gym.spaces.Box(0, 1, (self.channels, self.res, self.res))
        self.action_space = gym.spaces.Discrete(cfg.custom_env_num_actions)
        
    def reset(self, **kwargs):
        return self._obs(), {}
        
    def step(self, action):
        return self._obs(), reward, terminated, truncated, {}
```

### Multi-Agent Environment

Sources: [sf_examples/train_custom_multi_env.py:26-124]()

```python
class CustomMultiEnv(gym.Env, TrainingInfoInterface, RewardShapingInterface):
    def __init__(self, full_env_name, cfg, render_mode=None):
        self.num_agents = 2
        self.is_multiagent = True
        
    def reset(self, **kwargs):
        return self._obs(), [dict() for _ in range(self.num_agents)]
        
    def step(self, actions):
        return obs, rewards, terminated, truncated, infos
```

### External Environment Integration

Sources: [sf_examples/brax/train_brax.py:44-125]()

The Brax integration demonstrates wrapping external physics simulators:

```python
class BraxEnv(gym.Env):
    def __init__(self, brax_env, num_actors, render_mode, render_res, clamp_actions, clamp_rew_obs):
        self.env = brax_env
        self.num_agents = num_actors
        
    def step(self, action):
        action_clipped = torch_to_jax(action_clipped)
        next_obs, reward, terminated, info = self.env.step(action_clipped)
        return jax_to_torch(next_obs), jax_to_torch(reward), terminated, truncated, info
```

This integration shows how to handle:
- **Tensor Format Conversion**: JAX ↔ PyTorch tensor conversion
- **Action Clamping**: Ensuring actions stay within valid ranges  
- **Vectorized Environments**: Managing multiple parallel environment instances
- **Custom Rendering**: Implementing environment-specific visualization

Sources: [sample_factory/algo/utils/make_env.py](), [sf_examples/train_custom_env_custom_model.py](), [sf_examples/train_custom_multi_env.py](), [sf_examples/brax/train_brax.py](), [sample_factory/envs/env_wrappers.py]()

---

