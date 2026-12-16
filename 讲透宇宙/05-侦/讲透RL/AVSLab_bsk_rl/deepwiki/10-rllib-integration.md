<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 10 RLlib Integration · fetched 2026-12-07 -->

# RLlib Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ruff.toml](.ruff.toml)
- [examples/async_multiagent_training.ipynb](examples/async_multiagent_training.ipynb)
- [examples/rllib_training.ipynb](examples/rllib_training.ipynb)
- [examples/time_discounted_gae.ipynb](examples/time_discounted_gae.ipynb)
- [src/bsk_rl/utils/rllib/callbacks.py](src/bsk_rl/utils/rllib/callbacks.py)
- [src/bsk_rl/utils/rllib/discounting.py](src/bsk_rl/utils/rllib/discounting.py)

</details>



This page provides an overview of Ray RLlib integration in `bsk_rl`, enabling scalable distributed training of reinforcement learning agents on satellite tasking environments. The integration addresses domain-specific challenges including variable-duration actions (semi-MDP), asynchronous multi-agent control, and long episode reset times.

For detailed configuration instructions, see [Training Configuration](#10.1). For semi-MDP discounting theory, see [Semi-MDP Discounting](#10.2). For handling asynchronous agents with `NO_ACTION`, see [ConnectorV2 Pipeline](#10.3). For custom metrics logging, see [Custom Callbacks and Metrics](#10.4).

**Sources:** [src/bsk_rl/utils/rllib/discounting.py:1-10](), [examples/rllib_training.ipynb:1-23]()

## Motivation for RLlib

RLlib is preferred over other RL libraries (e.g., Stable Baselines 3) for `bsk_rl` environments due to three key advantages:

| Feature | Benefit for BSK-RL |
|---------|-------------------|
| **Asynchronous Environment Stepping** | Each environment copy steps independently, increasing throughput by 2-5× given variable step durations |
| **Distributed Training** | Scales training across multiple workers and GPUs |
| **Extensible Architecture** | Supports custom learners, connectors, and callbacks for domain-specific requirements |

The variable step lengths (satellites may execute actions lasting 60-300 seconds), variable episode step counts (satellites may fail early), and long episode reset times (orbit propagation initialization) make asynchronous stepping critical for training efficiency.

**Sources:** [examples/rllib_training.ipynb:7-22]()

## Environment Registration

Two RLlib-compatible environments are automatically registered when the `bsk_rl.utils.rllib` module is imported:

```python
import bsk_rl.utils.rllib  # Registers environments
from ray.rllib.algorithms.ppo import PPOConfig

config = PPOConfig().environment(
    env="SatelliteTasking-RLlib",  # Single-agent
    env_config=env_args,
)
```

| Environment Name | Base Class | Purpose |
|-----------------|------------|---------|
| `SatelliteTasking-RLlib` | `SatelliteTasking` | Single-agent training with `EpisodeDataWrapper` |
| `ConstellationTasking-RLlib` | `ConstellationTasking` | Multi-agent training with `EpisodeDataParallelWrapper` |

These registered environments wrap the base `bsk_rl` environments with logging wrappers that enable custom metrics callbacks. The wrappers are automatically applied and do not require manual configuration.

**Sources:** [examples/rllib_training.ipynb:229-253](), [examples/async_multiagent_training.ipynb:184-207]()

## RLlib Integration Architecture

The following diagram illustrates how RLlib components interact with `bsk_rl` environments and custom extensions:

```mermaid
graph TB
    subgraph "RLlib Training Framework"
        PPOAlgorithm["PPO Algorithm"]
        EnvRunner["EnvRunner<br/>(Episode Collection)"]
        Learner["Learner<br/>(Policy Update)"]
    end
    
    subgraph "Custom Learner"
        TimeDiscountedLearner["TimeDiscountedGAEPPOTorchLearner<br/>_compute_gae_from_episodes()"]
        GAEComputation["compute_value_targets_time_discounted()<br/>Uses d_ts for discounting"]
    end
    
    subgraph "ConnectorV2 Pipeline"
        ModuleToEnv["module_to_env_connector"]
        ContinuePrev["ContinuePreviousAction<br/>Override with NO_ACTION"]
        
        LearnerConnector["learner_connector"]
        MakeValid["MakeAddedStepActionValid<br/>Fix padding artifacts"]
        CondenseActions["CondenseMultiStepActions<br/>Compress NO_ACTION steps"]
    end
    
    subgraph "Environment Wrappers"
        EpisodeWrapper["EpisodeDataWrapper<br/>EpisodeDataParallelWrapper"]
        CallbackSystem["WrappedEpisodeDataCallbacks<br/>Logs custom metrics"]
    end
    
    subgraph "BSK-RL Environments"
        SatTasking["SatelliteTasking-RLlib"]
        ConstellationTasking["ConstellationTasking-RLlib"]
        
        RequiresRetasking["info['requires_retasking']<br/>Asynchronous control flag"]
        DTS["info['d_ts']<br/>Step duration"]
    end
    
    PPOAlgorithm --> EnvRunner
    PPOAlgorithm --> Learner
    
    Learner --> TimeDiscountedLearner
    TimeDiscountedLearner --> GAEComputation
    
    EnvRunner --> ModuleToEnv
    ModuleToEnv --> ContinuePrev
    ContinuePrev --> EpisodeWrapper
    
    EnvRunner --> LearnerConnector
    LearnerConnector --> MakeValid
    MakeValid --> CondenseActions
    
    EpisodeWrapper --> SatTasking
    EpisodeWrapper --> ConstellationTasking
    
    CallbackSystem -.monitors.-> EpisodeWrapper
    
    SatTasking --> RequiresRetasking
    SatTasking --> DTS
    ConstellationTasking --> RequiresRetasking
    ConstellationTasking --> DTS
    
    RequiresRetasking -.controls.-> ContinuePrev
    DTS -.used by.-> GAEComputation
    DTS -.accumulated in.-> CondenseActions
```

**Sources:** [src/bsk_rl/utils/rllib/discounting.py:1-481](), [src/bsk_rl/utils/rllib/callbacks.py:1-288]()

## Core RLlib Extensions

### Semi-MDP Discounting with TimeDiscountedGAEPPOLearner

Standard RL algorithms discount rewards by step count: $V(s_1) = r_1 + \gamma r_2 + \gamma^2 r_3 + ...$

Semi-MDP environments require discounting by step duration: $V_{\Delta t}(s_1) = \gamma^{\Delta t_1} r_1 + \gamma^{\Delta t_1 + \Delta t_2} r_2 + ...$

The `TimeDiscountedGAEPPOLearner` class modifies PPO's Generalized Advantage Estimation (GAE) to use the `d_ts` value from `info` for time-based discounting:

```python
from bsk_rl.utils.rllib.discounting import TimeDiscountedGAEPPOTorchLearner

config.training(
    learner_class=TimeDiscountedGAEPPOTorchLearner,
    gamma=0.999,
    lambda_=0.95,
    reward_time="step_end",  # Reward distributed at end of step
)
```

The learner supports two reward timing conventions:
- `reward_time="step_end"`: Reward received at conclusion of step (default)
- `reward_time="step_start"`: Reward received at beginning of step

**Key Implementation Details:**

| Component | File Location | Function |
|-----------|--------------|----------|
| Custom Learner | [src/bsk_rl/utils/rllib/discounting.py:327-462]() | Overrides `_compute_gae_from_episodes()` |
| GAE Computation | [src/bsk_rl/utils/rllib/discounting.py:270-324]() | `compute_value_targets_time_discounted()` |
| Torch Variant | [src/bsk_rl/utils/rllib/discounting.py:464-465]() | `TimeDiscountedGAEPPOTorchLearner` |
| TensorFlow Variant | [src/bsk_rl/utils/rllib/discounting.py:468-469]() | `TimeDiscountedGAEPPOTfLearner` |

**Sources:** [src/bsk_rl/utils/rllib/discounting.py:270-469](), [examples/time_discounted_gae.ipynb:1-28]()

### ConnectorV2 Pipeline for Asynchronous Control

In multi-agent scenarios, satellites may require retasking at different times. The `requires_retasking` flag in `info` indicates when a satellite needs a new action. Three connectors handle asynchronous control:

```mermaid
graph LR
    PolicyAction["Policy Action<br/>Selected by Agent"]
    ContinuePrev["ContinuePreviousAction"]
    CheckFlag{requires_retasking?}
    Override["Override with NO_ACTION"]
    PassThrough["Pass Action"]
    Environment["Environment"]
    
    PolicyAction --> ContinuePrev
    ContinuePrev --> CheckFlag
    CheckFlag -->|False| Override
    CheckFlag -->|True| PassThrough
    Override --> Environment
    PassThrough --> Environment
    
    Episode["Episode Buffer"]
    MakeValid["MakeAddedStepActionValid"]
    Condense["CondenseMultiStepActions"]
    TrainingBatch["Training Batch<br/>(Compressed)"]
    
    Environment --> Episode
    Episode --> MakeValid
    MakeValid --> Condense
    Condense --> TrainingBatch
```

#### ContinuePreviousAction

Overrides policy-selected actions with `NO_ACTION` when `requires_retasking==False`, causing satellites to continue their current action without policy intervention.

**Configuration:**
```python
from bsk_rl.utils.rllib.discounting import ContinuePreviousAction

config.env_runners(
    module_to_env_connector=lambda env: (ContinuePreviousAction(),)
)
```

**Implementation:** [src/bsk_rl/utils/rllib/discounting.py:37-77]()

#### CondenseMultiStepActions

Compresses consecutive `NO_ACTION` steps into "super-actions" for training. Removes `NO_ACTION` steps from episodes and accumulates:
- Rewards: Summed across all steps in super-action
- `d_ts`: Summed to track total duration
- Observations: Keeps only observations that triggered policy actions

**Configuration:**
```python
from bsk_rl.utils.rllib.discounting import CondenseMultiStepActions

config.training(
    learner_connector=lambda obs_space, act_space: (
        # ... other connectors
        CondenseMultiStepActions(),
    ),
)
```

**Implementation:** [src/bsk_rl/utils/rllib/discounting.py:177-268]()

#### MakeAddedStepActionValid

RLlib's learner connector may add padding steps for batch alignment. This connector ensures padded steps are not inadvertently treated as `NO_ACTION` steps by temporarily replacing them with valid actions (which are later removed).

**Configuration:**
```python
from bsk_rl.utils.rllib.discounting import MakeAddedStepActionValid

config.training(
    learner_connector=lambda obs_space, act_space: (
        MakeAddedStepActionValid(expected_train_batch_size=config.train_batch_size),
        CondenseMultiStepActions(),
    ),
)
```

**Implementation:** [src/bsk_rl/utils/rllib/discounting.py:123-175]()

**Sources:** [src/bsk_rl/utils/rllib/discounting.py:37-268](), [examples/async_multiagent_training.ipynb:339-395]()

### Custom Callbacks and Metrics

The `WrappedEpisodeDataCallbacks` class logs custom metrics at episode completion using callback functions passed through `env_config`:

```python
from bsk_rl.utils.rllib.callbacks import WrappedEpisodeDataCallbacks

def episode_data_callback(env):
    """Log environment-level metrics."""
    return dict(
        reward=env.rewarder.cum_reward,
        alive=float(env.satellite.is_alive()),
    )

config = PPOConfig().environment(
    env="SatelliteTasking-RLlib",
    env_config=dict(
        **env_args,
        episode_data_callback=episode_data_callback,
    ),
).callbacks(WrappedEpisodeDataCallbacks)
```

For multi-agent environments, a `satellite_data_callback` logs per-satellite metrics:

```python
def satellite_data_callback(env, satellite):
    """Log per-satellite metrics."""
    return dict(
        battery_valid=float(satellite.dynamics.battery_valid()),
        rw_speeds_valid=float(satellite.dynamics.rw_speeds_valid()),
    )

config = PPOConfig().environment(
    env="ConstellationTasking-RLlib",
    env_config=dict(
        **env_args,
        episode_data_callback=env_metrics_callback,
        satellite_data_callback=satellite_data_callback,
    ),
).callbacks(WrappedEpisodeDataCallbacks)
```

Per-satellite metrics are logged under `{satellite_id}/{metric_name}` and averaged across all satellites under `mean/{metric_name}`.

**Key Classes:**

| Class | Purpose | File Location |
|-------|---------|---------------|
| `WrappedEpisodeDataCallbacks` | RLlib callback interface | [src/bsk_rl/utils/rllib/callbacks.py:145-172]() |
| `EpisodeDataWrapper` | Single-agent logging wrapper | [src/bsk_rl/utils/rllib/callbacks.py:223-250]() |
| `EpisodeDataParallelWrapper` | Multi-agent logging wrapper | [src/bsk_rl/utils/rllib/callbacks.py:252-279]() |
| `EpisodeDataLogger` | Base logging functionality | [src/bsk_rl/utils/rllib/callbacks.py:174-221]() |

**Sources:** [src/bsk_rl/utils/rllib/callbacks.py:145-288](), [examples/rllib_training.ipynb:174-208](), [examples/async_multiagent_training.ipynb:276-333]()

## Basic Training Configuration

The following example demonstrates a minimal RLlib training configuration for a single-agent environment:

```python
import bsk_rl.utils.rllib  # Register environments
from ray.rllib.algorithms.ppo import PPOConfig
from bsk_rl.utils.rllib.callbacks import WrappedEpisodeDataCallbacks

# Environment setup (see page 2 for environment configuration)
env_args = dict(
    satellite=satellite,
    scenario=scenario,
    rewarder=rewarder,
    time_limit=28500.0,
    episode_data_callback=episode_data_callback,
)

# Configure PPO
config = (
    PPOConfig()
    .environment(
        env="SatelliteTasking-RLlib",
        env_config=env_args,
    )
    .env_runners(
        num_env_runners=7,
        sample_timeout_s=1000.0,
    )
    .reporting(
        metrics_num_episodes_for_smoothing=1,
        metrics_episode_collection_timeout_s=180,
    )
    .framework(framework="torch")
    .api_stack(
        enable_rl_module_and_learner=True,
        enable_env_runner_and_connector_v2=True,
    )
    .callbacks(WrappedEpisodeDataCallbacks)
    .training(
        lr=0.00003,
        gamma=0.999,
        train_batch_size=2500,
        num_sgd_iter=10,
    )
)

# Train
import ray
from ray import tune

ray.init(num_cpus=8, object_store_memory=2_000_000_000)
tune.run(
    "PPO",
    config=config.to_dict(),
    stop={"training_iteration": 100},
    checkpoint_freq=10,
)
```

**Important Configuration Parameters:**

| Parameter | Recommended Value | Rationale |
|-----------|------------------|-----------|
| `sample_timeout_s` | 1000.0 | Environments have long reset times and variable step durations |
| `metrics_episode_collection_timeout_s` | 180 | Allow sufficient time for episode metrics to be collected |
| `enable_rl_module_and_learner` | True | Required for custom learners |
| `enable_env_runner_and_connector_v2` | True | Required for ConnectorV2 pipeline |
| `object_store_memory` | 2 GB | Prevent Ray memory issues with large observation spaces |

**Sources:** [examples/rllib_training.ipynb:224-308]()

## Continuous Action Spaces

For environments with continuous action spaces (e.g., `ImpulsiveThrust`), an additional connector is required to handle `NO_ACTION` after action normalization:

```python
from bsk_rl.utils.rllib.discounting import (
    ContinuePreviousAction,
    ContinuePreviousActionAppended,
)

# First connector (before normalization)
config.env_runners(
    module_to_env_connector=lambda env: (ContinuePreviousAction(),)
)

# Append second connector after NormalizeAndClipActions
old_connector_builder = config.build_module_to_env_connector

def new_connector_builder(env):
    pipeline = old_connector_builder(env)
    pipeline.insert_after("NormalizeAndClipActions", ContinuePreviousActionAppended())
    return pipeline

config.build_module_to_env_connector = new_connector_builder
```

The `ContinuePreviousActionAppended` connector ensures that `NO_ACTION` is properly propagated through the normalization step.

**Sources:** [src/bsk_rl/utils/rllib/discounting.py:79-121]()

## Complete Semi-MDP Configuration

For environments with variable-duration actions and asynchronous multi-agent control, combine all custom extensions:

```python
from bsk_rl.utils.rllib.discounting import (
    TimeDiscountedGAEPPOTorchLearner,
    ContinuePreviousAction,
    MakeAddedStepActionValid,
    CondenseMultiStepActions,
)
from bsk_rl.utils.rllib.callbacks import WrappedEpisodeDataCallbacks

config = (
    PPOConfig()
    .environment(
        env="ConstellationTasking-RLlib",
        env_config=dict(
            **env_args,
            episode_data_callback=episode_data_callback,
            satellite_data_callback=satellite_data_callback,
        ),
    )
    .env_runners(
        num_env_runners=7,
        sample_timeout_s=1000.0,
        module_to_env_connector=lambda env: (ContinuePreviousAction(),),
    )
    .training(
        learner_class=TimeDiscountedGAEPPOTorchLearner,
        gamma=0.99997,
        lambda_=0.95,
        reward_time="step_end",
        learner_connector=lambda obs_space, act_space: (
            MakeAddedStepActionValid(expected_train_batch_size=config.train_batch_size),
            CondenseMultiStepActions(),
        ),
    )
    .callbacks(WrappedEpisodeDataCallbacks)
    .api_stack(
        enable_rl_module_and_learner=True,
        enable_env_runner_and_connector_v2=True,
    )
)
```

This configuration enables:
1. Time-based discounting with `TimeDiscountedGAEPPOTorchLearner`
2. Asynchronous agent control with `ContinuePreviousAction`
3. Episode compression with `CondenseMultiStepActions`
4. Custom metrics logging with `WrappedEpisodeDataCallbacks`

**Sources:** [examples/async_multiagent_training.ipynb:176-395](), [examples/time_discounted_gae.ipynb:151-221]()

---

