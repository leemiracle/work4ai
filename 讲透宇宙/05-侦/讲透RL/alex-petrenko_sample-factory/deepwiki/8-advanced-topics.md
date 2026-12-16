<!-- source: DeepWiki mcp.deepwiki.com · repo alex-petrenko/sample-factory · page 8 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [sample_factory/algo/utils/model_sharing.py](sample_factory/algo/utils/model_sharing.py)
- [sample_factory/algo/utils/running_mean_std.py](sample_factory/algo/utils/running_mean_std.py)
- [sample_factory/envs/env_wrappers.py](sample_factory/envs/env_wrappers.py)
- [sample_factory/launcher/run_slurm.py](sample_factory/launcher/run_slurm.py)
- [sample_factory/pbt/population_based_training.py](sample_factory/pbt/population_based_training.py)
- [sample_factory/utils/normalize.py](sample_factory/utils/normalize.py)
- [sf_examples/brax/brax_render.py](sf_examples/brax/brax_render.py)
- [sf_examples/brax/train_brax.py](sf_examples/brax/train_brax.py)
- [sf_examples/train_custom_env_custom_model.py](sf_examples/train_custom_env_custom_model.py)
- [sf_examples/train_custom_multi_env.py](sf_examples/train_custom_multi_env.py)
- [tests/examples/test_example_multi.py](tests/examples/test_example_multi.py)

</details>



This page covers advanced features and specialized use cases in Sample Factory that go beyond basic training scenarios. These include Population-Based Training for hyperparameter optimization, creating custom neural network architectures, multi-agent environments, and specialized training techniques.

For basic environment integration, see [Environment Integration](#5). For standard training procedures, see [Training System](#4). For configuration of standard parameters, see [Configuration](#7).

## Population-Based Training (PBT)

Population-Based Training enables automatic hyperparameter optimization by maintaining multiple policies that compete and evolve during training. Sample Factory implements PBT through policy replacement, mutation, and performance-based selection.

### PBT Architecture

```mermaid
graph TB
    subgraph "Population of Policies"
        P0["Policy 0<br/>(Reference)"]
        P1["Policy 1"]
        P2["Policy 2"]
        P3["Policy 3"]
    end
    
    subgraph "PBT Controller"
        PBT["PopulationBasedTraining"]
        EVAL["Performance Evaluation"]
        SELECT["Selection & Replacement"]
        MUTATE["Parameter Mutation"]
    end
    
    subgraph "Policy Management"
        CFG_FILES["policy_XX_cfg.json"]
        REWARD_FILES["policy_XX_reward_shaping.json"]
        PARAM_SERVER["ParameterServer"]
    end
    
    subgraph "Hyperparameters"
        HP_TUNE["HYPERPARAMS_TO_TUNE<br/>learning_rate<br/>exploration_loss_coeff<br/>value_loss_coeff<br/>max_grad_norm<br/>ppo_clip_ratio"]
        SPECIAL["SPECIAL_PERTURBATION<br/>gamma<br/>batch_size<br/>vtrace_rho"]
    end
    
    P0 --> EVAL
    P1 --> EVAL
    P2 --> EVAL
    P3 --> EVAL
    
    EVAL --> SELECT
    SELECT --> MUTATE
    MUTATE --> CFG_FILES
    MUTATE --> REWARD_FILES
    
    PBT --> SELECT
    PBT --> MUTATE
    PBT --> PARAM_SERVER
    
    HP_TUNE --> MUTATE
    SPECIAL --> MUTATE
```

Sources: [sample_factory/pbt/population_based_training.py:107-416]()

### PBT Implementation Details

The `PopulationBasedTraining` class orchestrates the evolutionary process:

**Core Components:**
- **Policy Evaluation**: Tracks performance using `pbt_target_objective` (typically reward)
- **Selection**: Identifies best and worst performing policies using `pbt_replace_fraction`
- **Mutation**: Perturbs hyperparameters using configurable mutation rates
- **Replacement**: Copies successful policies and mutates their parameters

**Key Configuration Parameters:**
- `with_pbt=True`: Enables PBT
- `pbt_period_env_steps`: How often to evaluate and potentially replace policies
- `pbt_replace_fraction`: Fraction of population to replace each period
- `pbt_mutation_rate`: Probability of mutating each hyperparameter
- `pbt_perturb_min`/`pbt_perturb_max`: Mutation strength bounds

**Mutation Strategies:**
```mermaid
graph LR
    PARAM["Parameter Value"] --> CHECK{"Mutation Rate<br/>Probability"}
    CHECK -->|Skip| PARAM
    CHECK -->|Mutate| TYPE{"Parameter Type"}
    
    TYPE -->|Float| PERTURB["perturb_float()"]
    TYPE -->|Bool| FLIP["Toggle Value"]
    TYPE -->|Special| SPECIAL["Custom Function"]
    
    SPECIAL --> GAMMA["perturb_exponential_decay()"]
    SPECIAL --> BATCH["perturb_batch_size()"]
    SPECIAL --> VTRACE["perturb_vtrace()"]
    
    PERTURB --> NEW["New Value"]
    FLIP --> NEW
    GAMMA --> NEW
    BATCH --> NEW
    VTRACE --> NEW
```

Sources: [sample_factory/pbt/population_based_training.py:24-84](), [sample_factory/pbt/population_based_training.py:209-271]()

### Signal-Based Communication

PBT uses Sample Factory's signal-slot system for coordination:

**Signal Types:**
- `update_cfg_signal(policy_id)`: Updates learner configuration
- `save_model_signal(policy_id)`: Triggers model checkpoint save
- `load_model_signal(policy_id)`: Loads model from another policy

The system ensures atomic operations during policy replacement by using saved model callbacks.

Sources: [sample_factory/pbt/population_based_training.py:95-105](), [sample_factory/pbt/population_based_training.py:184-196]()

## Custom Neural Network Architectures

Sample Factory provides a flexible system for implementing custom neural network components through the model factory pattern.

### Custom Encoder Architecture

```mermaid
graph TB
    subgraph "Model Factory System"
        FACTORY["global_model_factory()"]
        REG["register_encoder_factory()"]
        CREATE["make_custom_encoder()"]
    end
    
    subgraph "Custom Encoder Implementation"
        BASE["Encoder (Base Class)"]
        CUSTOM["CustomEncoder"]
        CONV["Conv2d Layers"]
        NONLIN["nonlinearity(cfg)"]
        OUT_SIZE["get_out_size()"]
    end
    
    subgraph "Integration Points"
        ENV_REG["register_env()"]
        COMP_REG["register_custom_components()"]
        PARSE["parse_custom_args()"]
    end
    
    FACTORY --> REG
    REG --> CREATE
    CREATE --> CUSTOM
    
    BASE --> CUSTOM
    CUSTOM --> CONV
    CUSTOM --> NONLIN
    CUSTOM --> OUT_SIZE
    
    COMP_REG --> ENV_REG
    COMP_REG --> REG
    COMP_REG --> PARSE
```

Sources: [sf_examples/train_custom_env_custom_model.py:99-137]()

### Custom Model Implementation

The `CustomEncoder` demonstrates the key patterns for custom architectures:

**Required Methods:**
- `__init__(self, cfg, obs_space)`: Initialize with configuration and observation space
- `forward(self, obs_dict)`: Process observations and return features
- `get_out_size(self)`: Return the dimensionality of output features

**Architecture Design:**
```python
# Key components from CustomEncoder
conv_layers = [
    nn.Conv2d(1, 8, 3, stride=2),
    nonlinearity(cfg),  # Respects cfg.nonlinearity setting
    nn.Conv2d(8, 16, 2, stride=1),
    nonlinearity(cfg),
]

self.conv_head = nn.Sequential(*conv_layers)
self.conv_head_out_size = calc_num_elements(self.conv_head, obs_shape)
```

**Integration Pattern:**
1. Create encoder factory function: `make_custom_encoder(cfg, obs_space)`
2. Register with global factory: `global_model_factory().register_encoder_factory(make_custom_encoder)`
3. Call registration in script setup: `register_custom_components()`

Sources: [sf_examples/train_custom_env_custom_model.py:99-136]()

### Observation Normalization

Advanced normalization techniques are implemented through PyTorch modules that integrate with the training pipeline.

```mermaid
graph LR
    subgraph "Normalization Pipeline"
        OBS["Raw Observations"] --> NORM["ObservationNormalizer"]
        NORM --> CLONE["_clone_tensordict()"]
        CLONE --> MEAN["Subtract Mean"]
        MEAN --> SCALE["Apply Scaling"]
        SCALE --> RMS["RunningMeanStdDictInPlace"]
        RMS --> FINAL["Normalized Observations"]
    end
    
    subgraph "Running Statistics"
        RMS_MODULE["RunningMeanStdInPlace"]
        RUNNING_MEAN["running_mean buffer"]
        RUNNING_VAR["running_var buffer"]
        COUNT["count buffer"]
        
        RMS_MODULE --> RUNNING_MEAN
        RMS_MODULE --> RUNNING_VAR
        RMS_MODULE --> COUNT
    end
```

Sources: [sample_factory/utils/normalize.py:24-76](), [sample_factory/algo/utils/running_mean_std.py:22-111]()

## Multi-Agent Training

Sample Factory supports multi-agent environments through specialized environment interfaces and policy management.

### Multi-Agent Environment Structure

```mermaid
graph TB
    subgraph "Multi-Agent Environment"
        MULTI_ENV["CustomMultiEnv"]
        AGENTS["num_agents = 2"]
        ACTIVE["inactive_steps[]"]
        REWARDS["episode_rewards[]"]
        SHAPING["reward_shaping[]"]
    end
    
    subgraph "Environment Interface"
        GYM["gym.Env"]
        TRAINING["TrainingInfoInterface"]
        REWARD_IF["RewardShapingInterface"]
        
        MULTI_ENV --> GYM
        MULTI_ENV --> TRAINING
        MULTI_ENV --> REWARD_IF
    end
    
    subgraph "Agent Management"
        OBS["_obs() -> List[np.ndarray]"]
        STEP["step(actions) -> obs, rewards, terminated, truncated, infos"]
        RESET["reset() -> obs, infos"]
        INACTIVE["Agent Deactivation Logic"]
    end
    
    subgraph "Configuration"
        IS_MULTI["is_multiagent = True"]
        NUM_POLICIES["num_policies = 2"]
        POLICY_MAP["Policy Assignment"]
    end
    
    MULTI_ENV --> OBS
    MULTI_ENV --> STEP
    MULTI_ENV --> RESET
    MULTI_ENV --> INACTIVE
    
    AGENTS --> IS_MULTI
    IS_MULTI --> NUM_POLICIES
    NUM_POLICIES --> POLICY_MAP
```

Sources: [sf_examples/train_custom_multi_env.py:26-127]()

### Multi-Agent Implementation Details

**Key Requirements:**
- Set `is_multiagent = True` and `num_agents = N`
- Return lists of observations, rewards, terminated, truncated, and info dicts
- Implement agent activity management through `is_active` info field
- Support per-agent reward shaping via `set_reward_shaping(reward_shaping, agent_idx)`

**Agent Activity Management:**
```python
# Deactivate agents randomly for testing
for agent_idx in range(self.num_agents):
    if self.inactive_steps[agent_idx] > 0:
        self.inactive_steps[agent_idx] -= 1
    else:
        if random.random() < 0.005:
            self.inactive_steps[agent_idx] = random.randint(1, 48)
    
    infos[agent_idx]["is_active"] = self.inactive_steps[agent_idx] <= 0
```

**Auto-Reset Behavior:**
Multi-agent environments must auto-reset when episodes terminate:
```python
if time_out:
    # multi-agent environments should auto-reset!
    obs, infos = self.reset()
else:
    obs = self._obs()
```

Sources: [sf_examples/train_custom_multi_env.py:69-111]()

## Advanced Environment Wrappers

Sample Factory provides sophisticated environment wrappers for specialized training scenarios.

### Wrapper Hierarchy

```mermaid
graph TB
    subgraph "Observation Wrappers"
        RESIZE["ResizeWrapper<br/>Frame resizing + grayscale"]
        CHW["PixelFormatChwWrapper<br/>HWC to CHW conversion"]
        NUMPY["NumpyObsWrapper<br/>LazyFrames to numpy"]
    end
    
    subgraph "Training Wrappers"
        REWARD_SCALE["RewardScalingWrapper<br/>Scale reward values"]
        TIME_LIMIT["TimeLimitWrapper<br/>Episode length limits"]
        CLIP_REWARD["ClipRewardEnv<br/>Reward clipping {-1,0,1}"]
    end
    
    subgraph "Atari-Specific Wrappers"
        NOOP["NoopResetEnv<br/>Random no-op starts"]
        FIRE["FireResetEnv<br/>Fire button reset"]
        EPISODIC["EpisodicLifeEnv<br/>Life loss = episode end"]
        MAXSKIP["MaxAndSkipEnv<br/>Frame skipping + pooling"]
    end
    
    subgraph "Utility Wrappers"
        RECORDING["RecordingWrapper<br/>Episode video capture"]
        EPISODE_COUNTER["EpisodeCounterWrapper<br/>Episode numbering"]
    end
```

Sources: [sample_factory/envs/env_wrappers.py:25-458]()

### Parameter Sharing Architecture

Advanced distributed training uses parameter servers for weight sharing between components.

```mermaid
graph TB
    subgraph "Parameter Sharing System"
        SERVER["ParameterServer"]
        SERIAL_CLIENT["ParameterClientSerial"]
        ASYNC_CLIENT["ParameterClientAsync"]
        VERSIONS["policy_versions tensor"]
    end
    
    subgraph "Synchronization"
        LOCK["_policy_lock"]
        UPDATE["update_weights()"]
        ENSURE["ensure_weights_updated()"]
        STATE_DICT["_shared_model_weights"]
    end
    
    subgraph "Model Management"
        ACTOR_CRITIC["actor_critic model"]
        INIT["on_weights_initialized()"]
        LOCAL_COPY["_init_local_copy()"]
        CLEANUP["cleanup()"]
    end
    
    SERVER --> SERIAL_CLIENT
    SERVER --> ASYNC_CLIENT
    SERVER --> VERSIONS
    
    SERIAL_CLIENT --> LOCK
    ASYNC_CLIENT --> LOCK
    LOCK --> UPDATE
    UPDATE --> ENSURE
    ENSURE --> STATE_DICT
    
    ACTOR_CRITIC --> INIT
    INIT --> LOCAL_COPY
    LOCAL_COPY --> CLEANUP
```

Sources: [sample_factory/algo/utils/model_sharing.py:17-163]()

## Advanced Training Configurations

### Brax Integration

Sample Factory supports high-throughput physics simulation through Brax integration with GPU acceleration.

**Key Features:**
- JAX-PyTorch tensor conversion via DLPack
- Vectorized environments with thousands of parallel agents
- GPU-accelerated action processing
- Custom rendering pipeline for visualization

**Configuration Pattern:**
```python
# Brax-specific parameters
env_agents=2048,           # High parallelization
batched_sampling=True,     # Single vectorized env
env_gpu_actions=True,      # GPU action processing
reward_scale=0.01,         # Reward normalization
```

Sources: [sf_examples/brax/train_brax.py:44-125](), [sf_examples/brax/train_brax.py:160-204]()

### SLURM Integration

For large-scale experiments, Sample Factory provides SLURM cluster integration.

**Launcher Features:**
- Automatic sbatch script generation
- GPU and CPU resource allocation
- Job monitoring and cancellation utilities
- Template-based customization

**Usage Pattern:**
```bash
# SLURM parameters
--slurm_gpus_per_job=1
--slurm_cpus_per_gpu=14
--slurm_partition=gpu
--slurm_workdir=/path/to/workdir
```

Sources: [sample_factory/launcher/run_slurm.py:23-148]()

---

