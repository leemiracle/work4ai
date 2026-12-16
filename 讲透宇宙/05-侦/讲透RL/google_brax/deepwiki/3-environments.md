<!-- source: DeepWiki mcp.deepwiki.com · repo google/brax · page 3 Environments · fetched 2026-11-13 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/envs/__init__.py](brax/envs/__init__.py)
- [brax/envs/base.py](brax/envs/base.py)
- [brax/io/model.py](brax/io/model.py)
- [brax/mjx/perf_test.py](brax/mjx/perf_test.py)
- [brax/mjx/pipeline.py](brax/mjx/pipeline.py)
- [brax/mjx/pipeline_test.py](brax/mjx/pipeline_test.py)

</details>



The Brax environments system provides a standardized interface for creating and managing reinforcement learning environments built on top of the physics simulation engine. This system handles environment registration, creation, configuration, and lifecycle management through a factory pattern with configurable wrappers.

For information about the underlying physics system that environments are built upon, see [Core Physics System](#2). For details about training algorithms that use these environments, see [Reinforcement Learning](#4).

## Environment System Architecture

The environments system follows a layered architecture with base classes, specific implementations, a registry system, and configurable wrappers:

```mermaid
graph TD
    subgraph "Environment Creation Pipeline"
        CREATE["create()"]
        GET_ENV["get_environment()"]
        REGISTRY["_envs registry"]
    end
    
    subgraph "Base Classes"
        ENV["Env"]
        PIPELINE_ENV["PipelineEnv"]
        STATE["State"]
        WRAPPER["Wrapper"]
    end
    
    subgraph "Specific Environments"
        ANT["ant.Ant"]
        HUMANOID["humanoid.Humanoid"]
        HOPPER["hopper.Hopper"]
        WALKER2D["walker2d.Walker2d"]
        HALF_CHEETAH["half_cheetah.Halfcheetah"]
        REACHER["reacher.Reacher"]
        SWIMMER["swimmer.Swimmer"]
        PUSHER["pusher.Pusher"]
        PENDULUMS["inverted_*pendulum"]
        FAST["fast.Fast"]
        HUMANOID_STANDUP["humanoidstandup.HumanoidStandup"]
    end
    
    subgraph "Training Wrappers"
        EPISODE["training.EpisodeWrapper"]
        VMAP["training.VmapWrapper"]
        AUTORESET["training.AutoResetWrapper"]
    end

    CREATE --> GET_ENV
    GET_ENV --> REGISTRY
    REGISTRY --> ANT
    REGISTRY --> HUMANOID
    REGISTRY --> HOPPER
    REGISTRY --> WALKER2D
    REGISTRY --> HALF_CHEETAH
    REGISTRY --> REACHER
    REGISTRY --> SWIMMER
    REGISTRY --> PUSHER
    REGISTRY --> PENDULUMS
    REGISTRY --> FAST
    REGISTRY --> HUMANOID_STANDUP
    
    ENV --> PIPELINE_ENV
    PIPELINE_ENV --> ANT
    PIPELINE_ENV --> HUMANOID
    PIPELINE_ENV --> HOPPER
    PIPELINE_ENV --> WALKER2D
    PIPELINE_ENV --> HALF_CHEETAH
    PIPELINE_ENV --> REACHER
    PIPELINE_ENV --> SWIMMER
    PIPELINE_ENV --> PUSHER
    PIPELINE_ENV --> PENDULUMS
    PIPELINE_ENV --> FAST
    PIPELINE_ENV --> HUMANOID_STANDUP
    
    CREATE --> EPISODE
    EPISODE --> VMAP
    VMAP --> AUTORESET
    
    WRAPPER --> EPISODE
    WRAPPER --> VMAP
    WRAPPER --> AUTORESET
```

Sources: [brax/envs/__init__.py:1-107]()

## Environment Registry and Factory System

The environment system uses a registry pattern to manage available environments and provide factory functions for creation:

### Registry Structure

The `_envs` dictionary maps environment names to their implementation classes:

| Environment Name | Class | Description |
|------------------|-------|-------------|
| `ant` | `ant.Ant` | Quadrupedal robot locomotion |
| `humanoid` | `humanoid.Humanoid` | Bipedal humanoid locomotion |
| `walker2d` | `walker2d.Walker2d` | 2D bipedal walking |
| `hopper` | `hopper.Hopper` | Single-leg hopping |
| `halfcheetah` | `half_cheetah.Halfcheetah` | Fast quadrupedal running |
| `reacher` | `reacher.Reacher` | Arm reaching task |
| `swimmer` | `swimmer.Swimmer` | Swimming locomotion |
| `pusher` | `pusher.Pusher` | Object manipulation |
| `inverted_pendulum` | `inverted_pendulum.InvertedPendulum` | Single pendulum balancing |
| `inverted_double_pendulum` | `inverted_double_pendulum.InvertedDoublePendulum` | Double pendulum balancing |
| `fast` | `fast.Fast` | Fast simulation environment |
| `humanoidstandup` | `humanoidstandup.HumanoidStandup` | Humanoid standing task |

### Factory Functions

The system provides two main factory functions:

- `get_environment(env_name, **kwargs)` - Creates an environment instance directly from the registry
- `create(env_name, episode_length, action_repeat, auto_reset, batch_size, **kwargs)` - Creates an environment with automatic wrapper application

Sources: [brax/envs/__init__.py:36-49](), [brax/envs/__init__.py:53-63](), [brax/envs/__init__.py:76-106]()

## Environment Creation Pipeline

The `create()` function implements a configurable pipeline that applies wrappers based on parameters:

```mermaid
graph LR
    subgraph "Input Parameters"
        ENV_NAME["env_name"]
        EPISODE_LEN["episode_length"]
        ACTION_REP["action_repeat"]
        AUTO_RES["auto_reset"]
        BATCH["batch_size"]
        KWARGS["**kwargs"]
    end
    
    subgraph "Creation Steps"
        LOOKUP["Registry Lookup"]
        INSTANTIATE["Environment Creation"]
        WRAP_EPISODE["EpisodeWrapper Application"]
        WRAP_VMAP["VmapWrapper Application"]
        WRAP_AUTORESET["AutoResetWrapper Application"]
    end
    
    subgraph "Conditional Logic"
        CHECK_EPISODE["episode_length != None"]
        CHECK_BATCH["batch_size > 0"]
        CHECK_AUTORESET["auto_reset == True"]
    end
    
    subgraph "Output"
        FINAL_ENV["Configured Environment"]
    end

    ENV_NAME --> LOOKUP
    KWARGS --> INSTANTIATE
    LOOKUP --> INSTANTIATE
    
    INSTANTIATE --> CHECK_EPISODE
    CHECK_EPISODE -->|True| WRAP_EPISODE
    CHECK_EPISODE -->|False| CHECK_BATCH
    EPISODE_LEN --> WRAP_EPISODE
    ACTION_REP --> WRAP_EPISODE
    
    WRAP_EPISODE --> CHECK_BATCH
    CHECK_BATCH -->|True| WRAP_VMAP
    CHECK_BATCH -->|False| CHECK_AUTORESET
    BATCH --> WRAP_VMAP
    
    WRAP_VMAP --> CHECK_AUTORESET
    CHECK_AUTORESET -->|True| WRAP_AUTORESET
    CHECK_AUTORESET -->|False| FINAL_ENV
    AUTO_RES --> WRAP_AUTORESET
    
    WRAP_AUTORESET --> FINAL_ENV
```

### Wrapper Application Order

The `create()` function applies wrappers in a specific order:

1. **EpisodeWrapper** - Applied if `episode_length` is not None, manages episode termination and action repetition
2. **VmapWrapper** - Applied if `batch_size` is specified, enables vectorized environment execution  
3. **AutoResetWrapper** - Applied if `auto_reset` is True, automatically resets environments when episodes end

Sources: [brax/envs/__init__.py:97-105]()

## Base Environment Interface

The environment system is built on base classes that define the standard interface:

- `Env` - Abstract base class defining the environment interface
- `PipelineEnv` - Physics-based environment implementation that integrates with Brax physics pipelines
- `State` - Represents the current state of an environment
- `Wrapper` - Base class for environment wrappers that modify behavior

These base classes provide the foundation for all specific environment implementations and ensure compatibility with the training system.

### Registration System

The system supports dynamic environment registration through `register_environment(env_name, env_class)`, allowing users to add custom environments to the registry at runtime.

Sources: [brax/envs/__init__.py:33](), [brax/envs/__init__.py:66-73]()

---

