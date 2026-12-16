<!-- source: DeepWiki mcp.deepwiki.com · repo Grid2op/grid2op · page 5 RL Framework Integration · fetched 2026-11-13 -->

# RL Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Observation/completeObservation.py](grid2op/Observation/completeObservation.py)
- [grid2op/Reward/alertReward.py](grid2op/Reward/alertReward.py)
- [grid2op/Reward/redispReward.py](grid2op/Reward/redispReward.py)
- [grid2op/gym_compat/base_gym_attr_converter.py](grid2op/gym_compat/base_gym_attr_converter.py)
- [grid2op/gym_compat/box_gym_actspace.py](grid2op/gym_compat/box_gym_actspace.py)
- [grid2op/gym_compat/box_gym_obsspace.py](grid2op/gym_compat/box_gym_obsspace.py)
- [grid2op/gym_compat/continuous_to_discrete.py](grid2op/gym_compat/continuous_to_discrete.py)
- [grid2op/gym_compat/discrete_gym_actspace.py](grid2op/gym_compat/discrete_gym_actspace.py)
- [grid2op/gym_compat/gym_act_space.py](grid2op/gym_compat/gym_act_space.py)
- [grid2op/gym_compat/gym_obs_space.py](grid2op/gym_compat/gym_obs_space.py)
- [grid2op/gym_compat/gym_space_converter.py](grid2op/gym_compat/gym_space_converter.py)
- [grid2op/gym_compat/gymenv.py](grid2op/gym_compat/gymenv.py)
- [grid2op/gym_compat/multi_to_tuple_converter.py](grid2op/gym_compat/multi_to_tuple_converter.py)
- [grid2op/gym_compat/multidiscrete_gym_actspace.py](grid2op/gym_compat/multidiscrete_gym_actspace.py)
- [grid2op/gym_compat/scaler_attr_converter.py](grid2op/gym_compat/scaler_attr_converter.py)
- [grid2op/gym_compat/utils.py](grid2op/gym_compat/utils.py)
- [grid2op/l2rpn_utils/idf_2023.py](grid2op/l2rpn_utils/idf_2023.py)
- [grid2op/tests/_aux_test_gym_compat.py](grid2op/tests/_aux_test_gym_compat.py)
- [grid2op/tests/test_alert_gym_compat.py](grid2op/tests/test_alert_gym_compat.py)
- [grid2op/tests/test_alert_trust_score.py](grid2op/tests/test_alert_trust_score.py)
- [grid2op/tests/test_attached_envs.py](grid2op/tests/test_attached_envs.py)
- [grid2op/tests/test_issue_418.py](grid2op/tests/test_issue_418.py)

</details>



This page documents Grid2Op's reinforcement learning framework integration system, which provides compatibility with standard RL frameworks like OpenAI Gym and Gymnasium. The system transforms Grid2Op's native environment interface into standard RL interfaces that can be used with popular RL libraries.

For information about the core Grid2Op environment system, see [Core Environment System](#3). For details about action and observation systems, see [Actions and Observations](#3.2).

## Purpose and Architecture

The RL framework integration system serves as a compatibility layer that wraps Grid2Op environments to conform to standard RL framework APIs. It handles the translation between Grid2Op's power system specific data structures and the standardized spaces expected by RL frameworks.

### System Architecture

```mermaid
graph TB
    subgraph "RL Frameworks"
        RLLIB["Ray RLLib"]
        SB3["Stable Baselines3"]
        CUSTOM["Custom RL Agents"]
    end
    
    subgraph "Grid2Op RL Integration"
        GYMENV["GymEnv<br/>Main Wrapper"]
        
        subgraph "Action Space Converters"
            GYMACT["GymActionSpace<br/>(Dict)"]
            BOXACT["BoxGymActSpace<br/>(Box)"]
            MULTIACT["MultiDiscreteActSpace<br/>(MultiDiscrete)"]
            DISCACT["DiscreteActSpace<br/>(Discrete)"]
        end
        
        subgraph "Observation Space Converters"
            GYMOBS["GymObservationSpace<br/>(Dict)"]
            BOXOBS["BoxGymObsSpace<br/>(Box)"]
        end
        
        subgraph "Data Converters"
            C2D["ContinuousToDiscreteConverter"]
            SCALER["ScalerAttrConverter"]
            MULTI2TUPLE["MultiToTupleConverter"]
        end
    end
    
    subgraph "Grid2Op Core"
        ENV["Environment"]
        ACTSPACE["ActionSpace"]
        OBSSPACE["ObservationSpace"]
        ACTION["BaseAction"]
        OBS["BaseObservation"]
    end
    
    RLLIB --> GYMENV
    SB3 --> GYMENV
    CUSTOM --> GYMENV
    
    GYMENV --> GYMACT
    GYMENV --> GYMOBS
    GYMENV --> BOXACT
    GYMENV --> BOXOBS
    GYMENV --> MULTIACT
    GYMENV --> DISCACT
    
    GYMACT --> ENV
    GYMOBS --> ENV
    BOXACT --> ACTSPACE
    BOXOBS --> OBSSPACE
    
    C2D --> BOXACT
    C2D --> MULTIACT
    SCALER --> BOXOBS
    MULTI2TUPLE --> MULTIACT
    
    ENV --> ACTION
    ENV --> OBS
```

Sources: [grid2op/gym_compat/gymenv.py:1-369](), [grid2op/gym_compat/gym_act_space.py:1-410](), [grid2op/gym_compat/gym_obs_space.py:1-503]()

## Core Components

The system consists of four main component categories:

| Component Type | Classes | Purpose |
|---|---|---|
| Environment Wrapper | `GymEnv`, `GymnasiumEnv` | Main API compatibility layer |
| Action Space Converters | `GymActionSpace`, `BoxGymActSpace`, `MultiDiscreteActSpace`, `DiscreteActSpace` | Convert Grid2Op actions to Gym spaces |
| Observation Space Converters | `GymObservationSpace`, `BoxGymObsSpace` | Convert Grid2Op observations to Gym spaces |
| Data Transformers | `ContinuousToDiscreteConverter`, `ScalerAttrConverter`, `MultiToTupleConverter` | Transform data representations |

### Framework Compatibility

The system maintains compatibility with both legacy Gym and modern Gymnasium packages through dynamic inheritance:

```mermaid
graph TB
    subgraph "Dynamic Inheritance Strategy"
        CHECK["check_gym_version()"]
        
        subgraph "Gym Available"
            LEGACYENV["GymEnv_Legacy<br/>gym < 0.26"]
            MODERNENV["GymEnv_Modern<br/>gym >= 0.26"]
        end
        
        subgraph "Gymnasium Available"
            GYMNASIUMENV["GymnasiumEnv<br/>gymnasium"]
        end
        
        FINALENV["GymEnv<br/>(Final Class)"]
    end
    
    CHECK --> LEGACYENV
    CHECK --> MODERNENV
    CHECK --> GYMNASIUMENV
    
    LEGACYENV --> FINALENV
    MODERNENV --> FINALENV
    GYMNASIUMENV --> FINALENV
```

Sources: [grid2op/gym_compat/gymenv.py:257-368](), [grid2op/gym_compat/utils.py:99-111]()

## Action Space Converters

Grid2Op provides multiple action space representations to accommodate different RL algorithm requirements.

### Action Space Types

```mermaid
graph TB
    subgraph "Grid2Op ActionSpace"
        G2OPACT["BaseAction<br/>set_bus, set_line_status<br/>redispatch, curtail, etc."]
    end
    
    subgraph "Gym Action Space Representations"
        DICTACT["GymActionSpace<br/>Dict Space<br/>Human-readable keys"]
        BOXACT["BoxGymActSpace<br/>Box Space<br/>Continuous vector"]
        MULTIACT["MultiDiscreteActSpace<br/>MultiDiscrete Space<br/>Multiple discrete choices"]
        DISCACT["DiscreteActSpace<br/>Discrete Space<br/>Single action ID"]
    end
    
    G2OPACT --> DICTACT
    G2OPACT --> BOXACT
    G2OPACT --> MULTIACT
    G2OPACT --> DISCACT
    
    DICTACT --> |"from_gym()"| G2OPACT
    BOXACT --> |"from_gym()"| G2OPACT
    MULTIACT --> |"from_gym()"| G2OPACT
    DISCACT --> |"from_gym()"| G2OPACT
```

### Dict Action Space (GymActionSpace)

The `GymActionSpace` provides a dictionary-based representation where each action type is a separate key:

```mermaid
graph LR
    subgraph "Dict Action Space Structure"
        REDISPATCH["redispatch<br/>Box(n_gen)"]
        SETBUS["set_bus<br/>Box(dim_topo)"]
        SETLINE["set_line_status<br/>Box(n_line)"]
        CURTAIL["curtail<br/>Box(n_gen)"]
        STORAGE["set_storage<br/>Box(n_storage)"]
    end
    
    GYMDICT["gym_action<br/>{dict}"] --> REDISPATCH
    GYMDICT --> SETBUS
    GYMDICT --> SETLINE
    GYMDICT --> CURTAIL
    GYMDICT --> STORAGE
```

Sources: [grid2op/gym_compat/gym_act_space.py:95-119](), [grid2op/gym_compat/gym_act_space.py:317-346]()

### Box Action Space (BoxGymActSpace)

The `BoxGymActSpace` flattens all actions into a single continuous vector:

```mermaid
graph TB
    subgraph "Box Action Space Processing"
        GYMVEC["gym_action<br/>np.array[n]"]
        
        subgraph "Vector Segments"
            SEG1["redispatch<br/>[0:n_redisp]"]
            SEG2["curtail<br/>[n_redisp:n_redisp+n_curtail]"]
            SEG3["set_storage<br/>[...]"]
            SEG4["set_bus<br/>[...]"]
        end
        
        GRIDACT["Grid2Op BaseAction"]
    end
    
    GYMVEC --> SEG1
    GYMVEC --> SEG2
    GYMVEC --> SEG3
    GYMVEC --> SEG4
    
    SEG1 --> GRIDACT
    SEG2 --> GRIDACT
    SEG3 --> GRIDACT
    SEG4 --> GRIDACT
```

Sources: [grid2op/gym_compat/box_gym_actspace.py:588-631](), [grid2op/gym_compat/box_gym_actspace.py:545-587]()

## Observation Space Converters

Observation space converters transform Grid2Op's rich observation data into formats suitable for RL algorithms.

### Observation Space Architecture

```mermaid
graph TB
    subgraph "Grid2Op Observation"
        G2OPOBS["BaseObservation<br/>gen_p, load_p, line_status<br/>topo_vect, rho, etc."]
    end
    
    subgraph "Gym Observation Representations"
        DICTOBS["GymObservationSpace<br/>Dict Space<br/>All attributes as dict keys"]
        BOXOBS["BoxGymObsSpace<br/>Box Space<br/>Selected attributes as vector"]
    end
    
    subgraph "Customization Options"
        ATTRSEL["attr_to_keep<br/>Select specific attributes"]
        TRANSFORM["subtract/divide<br/>Data normalization"]
        FUNCTS["functs<br/>Custom transformations"]
    end
    
    G2OPOBS --> DICTOBS
    G2OPOBS --> BOXOBS
    
    ATTRSEL --> BOXOBS
    TRANSFORM --> BOXOBS
    FUNCTS --> BOXOBS
```

### Box Observation Space Processing

The `BoxGymObsSpace` allows fine-grained control over which observation attributes to include:

```mermaid
graph TB
    subgraph "BoxGymObsSpace Data Flow"
        GRID2OPOBS["Grid2Op Observation"]
        
        subgraph "Attribute Processing"
            EXTRACT["Extract attributes<br/>attr_to_keep"]
            SUBTRACT["Apply subtract<br/>normalization"]
            DIVIDE["Apply divide<br/>scaling"]
            FUNCTS["Apply custom<br/>functions"]
        end
        
        GYMVEC["Gym Vector<br/>np.array"]
    end
    
    GRID2OPOBS --> EXTRACT
    EXTRACT --> SUBTRACT
    SUBTRACT --> DIVIDE
    DIVIDE --> FUNCTS
    FUNCTS --> GYMVEC
```

Sources: [grid2op/gym_compat/box_gym_obsspace.py:789-817](), [grid2op/gym_compat/box_gym_obsspace.py:781-788]()

## Environment Wrapper

The `GymEnv` class serves as the main interface between Grid2Op environments and RL frameworks.

### GymEnv Core Methods

```mermaid
graph TB
    subgraph "GymEnv API Methods"
        RESET["reset(seed, options)<br/>Returns: obs, info"]
        STEP["step(action)<br/>Returns: obs, reward, terminated, truncated, info"]
        CLOSE["close()<br/>Cleanup resources"]
        RENDER["render()<br/>Visualization"]
        SEED["seed(seed)<br/>Random seeding"]
    end
    
    subgraph "Internal Processing"
        ACTCONV["action_space.from_gym()<br/>Convert gym → grid2op"]
        G2OPSTEP["init_env.step()<br/>Execute on Grid2Op env"]
        OBSCONV["observation_space.to_gym()<br/>Convert grid2op → gym"]
    end
    
    STEP --> ACTCONV
    ACTCONV --> G2OPSTEP
    G2OPSTEP --> OBSCONV
    OBSCONV --> STEP
```

### Environment Creation Flow

```mermaid
graph TB
    subgraph "GymEnv Initialization"
        GRID2OPENV["Grid2Op Environment"]
        GYMENV["GymEnv(env)"]
        
        subgraph "Space Configuration"
            ACTSPACE["action_space<br/>GymActionSpace"]
            OBSSPACE["observation_space<br/>GymObservationSpace"]
        end
        
        subgraph "Customization"
            CUSTOMACT["gym_env.action_space =<br/>BoxGymActSpace(...)"]
            CUSTOMOBS["gym_env.observation_space =<br/>BoxGymObsSpace(...)"]
        end
    end
    
    GRID2OPENV --> GYMENV
    GYMENV --> ACTSPACE
    GYMENV --> OBSSPACE
    
    ACTSPACE --> CUSTOMACT
    OBSSPACE --> CUSTOMOBS
```

Sources: [grid2op/gym_compat/gymenv.py:107-133](), [grid2op/gym_compat/gymenv.py:138-154]()

## Data Transformation Pipeline

The system includes several data transformation utilities for adapting representations to specific RL algorithm requirements.

### Converter Classes

```mermaid
graph TB
    subgraph "Data Transformation Converters"
        C2D["ContinuousToDiscreteConverter<br/>Bins continuous values<br/>into discrete choices"]
        
        SCALER["ScalerAttrConverter<br/>Normalize data<br/>(subtract mean, divide std)"]
        
        M2T["MultiToTupleConverter<br/>Convert MultiBinary/MultiDiscrete<br/>to Tuple of Discrete"]
        
        BASE["BaseGymAttrConverter<br/>Base converter interface"]
    end
    
    subgraph "Usage Context"
        BOXSPACE["BoxGymActSpace<br/>BoxGymObsSpace"]
        MULTISPACE["MultiDiscreteActSpace"]
        FRAMEWORKS["RL Frameworks<br/>(e.g., Ray RLLib)"]
    end
    
    BASE --> C2D
    BASE --> SCALER
    BASE --> M2T
    
    C2D --> MULTISPACE
    SCALER --> BOXSPACE
    M2T --> FRAMEWORKS
```

Sources: [grid2op/gym_compat/continuous_to_discrete.py:15-73](), [grid2op/gym_compat/scaler_attr_converter.py:16-43](), [grid2op/gym_compat/multi_to_tuple_converter.py:58-86]()

## Usage Patterns

### Basic GymEnv Usage

The most common pattern for integrating Grid2Op with RL frameworks:

```python
# Basic setup
env = grid2op.make("environment_name")
gym_env = GymEnv(env)

# Use with RL framework
obs, info = gym_env.reset()
action = agent.predict(obs)
obs, reward, terminated, truncated, info = gym_env.step(action)
```

### Custom Action Space Configuration

```python
# Box action space for continuous control
gym_env.action_space = BoxGymActSpace(
    env.action_space,
    attr_to_keep=['redispatch', 'curtail', 'set_storage']
)

# Discrete action space for discrete algorithms  
gym_env.action_space = DiscreteActSpace(
    env.action_space,
    attr_to_keep=['set_bus', 'set_line_status']
)
```

Sources: [grid2op/gym_compat/gymenv.py:77-105](), [grid2op/gym_compat/box_gym_actspace.py:72-84](), [grid2op/gym_compat/discrete_gym_actspace.py:138-152]()

---

