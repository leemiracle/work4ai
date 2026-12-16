<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/Mava · page 4 Environments · fetched 2026-11-13 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/arch/sebulba.yaml](mava/configs/arch/sebulba.yaml)
- [mava/configs/default/rec_iql_sebulba.yaml](mava/configs/default/rec_iql_sebulba.yaml)
- [mava/configs/env/connector.yaml](mava/configs/env/connector.yaml)
- [mava/configs/env/lbf.yaml](mava/configs/env/lbf.yaml)
- [mava/configs/env/mabrax.yaml](mava/configs/env/mabrax.yaml)
- [mava/configs/env/matrax.yaml](mava/configs/env/matrax.yaml)
- [mava/configs/env/rware.yaml](mava/configs/env/rware.yaml)
- [mava/configs/env/smax.yaml](mava/configs/env/smax.yaml)
- [mava/configs/env/vector-connector.yaml](mava/configs/env/vector-connector.yaml)
- [mava/evaluator.py](mava/evaluator.py)
- [mava/systems/ppo/sebulba/ff_ippo.py](mava/systems/ppo/sebulba/ff_ippo.py)
- [mava/utils/config.py](mava/utils/config.py)
- [mava/utils/make_env.py](mava/utils/make_env.py)
- [mava/wrappers/__init__.py](mava/wrappers/__init__.py)
- [mava/wrappers/episode_metrics.py](mava/wrappers/episode_metrics.py)
- [mava/wrappers/gigastep.py](mava/wrappers/gigastep.py)
- [mava/wrappers/gym.py](mava/wrappers/gym.py)
- [mava/wrappers/jaxmarl.py](mava/wrappers/jaxmarl.py)
- [mava/wrappers/jumanji.py](mava/wrappers/jumanji.py)
- [mava/wrappers/matrax.py](mava/wrappers/matrax.py)
- [mava/wrappers/observation.py](mava/wrappers/observation.py)

</details>



This page documents the environment handling system in Mava, which provides a unified interface for creating and interacting with multi-agent reinforcement learning (MARL) environments across different frameworks. The environment system standardizes how environments are created, wrapped, and used within both the Anakin and Sebulba distribution architectures. For information about these distribution architectures, see [Distribution Architectures](#3.2).

## Environment Creation System

Mava centralizes environment creation through a single entry point while supporting multiple environment frameworks. This design allows algorithms to work with diverse environments through a consistent interface.

### Environment Creation Flow

```mermaid
graph TD
    subgraph "Environment Creation Process"
        Config["Configuration\n(DictConfig)"]
        MakeEnv["make(config, add_global_state)"]
        EnvType{"Environment Type?"}
        
        MakeJumanji["make_jumanji_env"]
        MakeJaxMarl["make_jaxmarl_env"]
        MakeMatrax["make_matrax_env"]
        MakeGigastep["make_gigastep_env"]
        MakeGym["make_gym_env"]
        
        AddWrappers["add_extra_wrappers\n(AgentID, AutoReset, RecordMetrics)"]
        
        EnvPair["train_env, eval_env"]
    end
    
    Config --> MakeEnv
    MakeEnv --> EnvType
    
    EnvType -->|"Jumanji"| MakeJumanji
    EnvType -->|"JaxMarl"| MakeJaxMarl
    EnvType -->|"Matrax"| MakeMatrax
    EnvType -->|"Gigastep"| MakeGigastep
    EnvType -->|"Gym"| MakeGym
    
    MakeJumanji --> AddWrappers
    MakeJaxMarl --> AddWrappers
    MakeMatrax --> AddWrappers
    MakeGigastep --> AddWrappers
    MakeGym --> EnvPair
    
    AddWrappers --> EnvPair
```

Sources: 
- [mava/utils/make_env.py:267-292]()

The main entry point for environment creation is the `make()` function which examines the configuration to determine which environment-specific factory function to call. Based on the environment type specified in the configuration, it delegates to one of several environment-specific factory functions:

1. `make_jumanji_env()` - For Jumanji environments
2. `make_jaxmarl_env()` - For JaxMarl environments
3. `make_matrax_env()` - For Matrax environments
4. `make_gigastep_env()` - For Gigastep environments
5. `make_gym_env()` - For Gymnasium (Gym) environments

Each factory function creates and configures the environment, applies appropriate wrappers, and returns a pair of environments for training and evaluation.

### Environment Registry

```mermaid
graph TD
    subgraph "Environment Registries"
        JumanjiReg["_jumanji_registry"]
        MatraxReg["_matrax_registry"]
        JaxMarlReg["_jaxmarl_registry"] 
        GigastepReg["_gigastep_registry"]
        GymReg["_gym_registry"]
    end
    
    subgraph "Jumanji Mappings"
        JumanjiReg --- RW["RobotWarehouse → RwareWrapper"]
        JumanjiReg --- LBF["LevelBasedForaging → LbfWrapper"]
        JumanjiReg --- Con["Connector → ConnectorWrapper"]
        JumanjiReg --- VCon["VectorConnector → VectorConnectorWrapper"]
        JumanjiReg --- Clean["Cleaner → CleanerWrapper"]
    end
    
    subgraph "JaxMarl Mappings"
        JaxMarlReg --- Smax["Smax → SmaxWrapper"]
        JaxMarlReg --- MaBrax["MaBrax → MabraxWrapper"]
        JaxMarlReg --- MPE["MPE → MPEWrapper"]
    end
    
    subgraph "Other Mappings"
        MatraxReg --- MT["Matrax → MatraxWrapper"]
        GigastepReg --- GS["Gigastep → GigastepWrapper"]
        GymReg --- GymUoe["RobotWarehouse/LevelBasedForaging → UoeWrapper"]
        GymReg --- SMAC["SMACLite → SmacWrapper"]
    end
```

Sources:
- [mava/utils/make_env.py:64-84]()

Mava uses registry dictionaries to map environment names to their corresponding wrapper classes and, in some cases, generator classes. These registries enable the system to select the appropriate environment implementation based on the configuration.

## Common Environment Interface

All environments in Mava conform to a unified interface, allowing algorithms to be environment-agnostic.

### Interface Structure

```mermaid
classDiagram
    class MarlEnv {
        +reset(key: PRNGKey) Tuple[State, TimeStep]
        +step(state: State, action: Array) Tuple[State, TimeStep]
        +observation_spec() specs.Spec
        +action_spec() specs.Spec
        +reward_spec() specs.Array
        +discount_spec() specs.BoundedArray
        +num_agents int
        +time_limit int
        +action_dim int
    }
    
    class Observation {
        +agents_view Array
        +action_mask Array
        +step_count Array
    }
    
    class ObservationGlobalState {
        +agents_view Array
        +action_mask Array
        +step_count Array
        +global_state Array
    }
    
    class TimeStep {
        +step_type StepType
        +reward Array
        +discount Array
        +observation Observation|ObservationGlobalState
        +extras Dict
    }
    
    MarlEnv -- TimeStep
    TimeStep -- Observation
    TimeStep -- ObservationGlobalState
```

Sources:
- [mava/wrappers/jumanji.py:49-134]()
- [mava/wrappers/jaxmarl.py:164-334]()

The environment interface consists of core methods:

1. `reset(key)`: Resets the environment to an initial state using the provided random key
2. `step(state, action)`: Advances the environment by one step given the current state and an action
3. `observation_spec()`: Returns the specification for observations
4. `action_spec()`: Returns the specification for actions
5. `reward_spec()`: Returns the specification for rewards
6. `discount_spec()`: Returns the specification for discounts

These methods operate on standardized data structures:

- `State`: Environment-specific state information
- `TimeStep`: Contains step information (observation, reward, discount, step type, extras)
- `Observation`: Contains agent-specific views, action masks, and step counts
- `ObservationGlobalState`: Extends `Observation` with global state information

### Global State

Many MARL algorithms use global state information that is shared across agents. Mava supports this through the `add_global_state` parameter in environment creation:

```python
train_env, eval_env = make_env.make(config, add_global_state=True)
```

When global state is enabled, observations include an additional `global_state` field accessible to all agents. This field typically contains information that would not be available to individual agents in a decentralized execution setting but can be used during centralized training.

Sources:
- [mava/wrappers/jumanji.py:61-97]()
- [mava/wrappers/jaxmarl.py:241-255]()

## Environment Wrappers

Mava uses the wrapper pattern to modify environment behavior or add functionality. Wrappers are arranged in a chain, with each wrapper building on the functionality of the previous one.

### Wrapper Architecture

```mermaid
graph TD
    subgraph "Environment-Specific Base Wrappers"
        JumanjiWrapper["JumanjiMarlWrapper"]
        JaxMarlWrapper["JaxMarlWrapper"]
        GymWrapper["UoeWrapper/SmacWrapper"]
        MatraxWrapper["MatraxWrapper"]
        GigastepWrapper["GigastepWrapper"]
    end
    
    subgraph "Environment-Specific Implementations"
        JumanjiWrapper --> RW["RwareWrapper"]
        JumanjiWrapper --> LBF["LbfWrapper"]
        JumanjiWrapper --> Con["ConnectorWrapper"]
        JumanjiWrapper --> VCon["VectorConnectorWrapper"]
        JumanjiWrapper --> Cln["CleanerWrapper"]
        
        JaxMarlWrapper --> SMX["SmaxWrapper"]
        JaxMarlWrapper --> MBX["MabraxWrapper"]
        JaxMarlWrapper --> MPE["MPEWrapper"]
    end
    
    subgraph "Core Wrappers"
        AgentID["AgentIDWrapper\nAdds agent IDs to observations"]
        AutoReset["AutoResetWrapper\nAutomatically resets environment"]
        RecordMetrics["RecordEpisodeMetrics\nTracks returns and episodes"]
    end
    
    RW & LBF & Con & VCon & Cln & SMX & MBX & MPE & GymWrapper & MatraxWrapper & GigastepWrapper --> AgentID
    AgentID --> AutoReset
    AutoReset --> RecordMetrics
```

Sources:
- [mava/wrappers/__init__.py:1-37]()
- [mava/utils/make_env.py:87-101]()

### Core Wrappers

1. **AgentIDWrapper**: Adds a one-hot encoded agent ID to each agent's observation, facilitating learning in environments where agent identity is important.
   - Source: [mava/wrappers/observation.py:27-84]()

2. **AutoResetWrapper**: Automatically resets the environment when an episode terminates, simplifying training loops.

3. **RecordEpisodeMetrics**: Tracks and records metrics like episode returns and lengths for evaluation and logging.
   - Source: [mava/wrappers/episode_metrics.py:47-112]()

### Environment-Specific Wrappers

Each environment type has one or more dedicated wrappers that adapt it to the common Mava interface:

1. **Jumanji Wrappers**: Adapt Jumanji environments (RobotWarehouse, LevelBasedForaging, Connector, Cleaner)
   - Source: [mava/wrappers/jumanji.py:137-605]()

2. **JaxMarl Wrappers**: Adapt JaxMarl environments (SMAX, MaBrax, MPE)
   - Source: [mava/wrappers/jaxmarl.py:337-450]()

3. **Gym Wrappers**: Adapt Gymnasium environments (UoeWrapper, SmacWrapper)
   - Source: [mava/wrappers/gym.py:70-183]()

4. **Matrax Wrapper**: Adapts Matrax matrix game environments
   - Source: [mava/wrappers/matrax.py:29-102]()

5. **Gigastep Wrapper**: Adapts Gigastep physics-based environments
   - Source: [mava/wrappers/gigastep.py:46-311]()

## Supported Environment Types

Mava supports a diverse set of MARL environments, each with different characteristics and use cases.

### Environment Comparison

| Environment Type | Implementation | JAX-Native | Distribution Architecture | Key Features |
|------------------|----------------|------------|---------------------------|--------------|
| Jumanji          | JAX            | Yes        | Anakin                    | Grid-based environments |
| JaxMarl          | JAX            | Yes        | Anakin                    | Various environment types |
| Gymnasium        | Python         | No         | Sebulba                   | Compatibility with Python envs |
| Matrax           | JAX            | Yes        | Anakin                    | Matrix game environments |
| Gigastep         | JAX            | Yes        | Anakin                    | Physics-based team combat |

Sources:
- [mava/utils/make_env.py:104-264]()

### Jumanji Environments

Jumanji provides JAX-native grid-based MARL environments:

- **RobotWarehouse**: Agents navigate a warehouse to deliver items to designated locations
- **LevelBasedForaging**: Agents collect food items with varying level requirements, encouraging cooperation
- **Connector**: Agents build paths to connect their assigned targets
- **Cleaner**: Agents clean dirty cells in a grid

Sources:
- [mava/wrappers/jumanji.py:137-605]()
- [mava/configs/env/connector.yaml:1-25]()
- [mava/configs/env/lbf.yaml:1-25]()

### JaxMarl Environments

JaxMarl provides JAX implementations of popular MARL environments:

- **SMAX**: JAX implementation of StarCraft Multi-Agent Challenge (SMAC)
- **MaBrax**: Multi-agent extensions of Brax physics-based environments
- **MPE**: Multi-Particle Environment tasks

Sources:
- [mava/wrappers/jaxmarl.py:337-450]()
- [mava/configs/env/smax.yaml:1-27]()
- [mava/configs/env/mabrax.yaml:1-26]()

### Gymnasium (Gym) Environments

Mava supports Python-based environments from the Gymnasium ecosystem:

- **RobotWarehouse and LevelBasedForaging**: University of Edinburgh implementations
- **SMACLite**: Python implementation of StarCraft Multi-Agent Challenge

Sources:
- [mava/wrappers/gym.py:70-183]()
- [mava/configs/env/rware.yaml:1-21]()

### Matrax Environments

Matrax provides JAX-native matrix game environments:

- **Penalty, Climbing, Conflict, NoConflict**: Different payoff structures to test coordination

Sources:
- [mava/wrappers/matrax.py:29-102]()
- [mava/configs/env/matrax.yaml:1-36]()

### Gigastep Environments

Gigastep is a JAX-native physics-based environment:

- Fast multi-agent team combat simulation with various team configurations

Sources:
- [mava/wrappers/gigastep.py:46-311]()

## Environment Configuration

Mava uses Hydra for configuration management, with YAML files defining environment parameters.

### Configuration Structure

```mermaid
graph TD
    subgraph "Environment Configuration"
        EnvConfig["env: EnvironmentConfig"]
        EnvName["env_name: String\n(Environment type)"]
        ScenarioConfig["scenario: ScenarioConfig\n(Environment variant)"]
        EvalMetric["eval_metric: String\n(Metric for evaluation)"]
        ImplicitAgentID["implicit_agent_id: Boolean\n(Whether to add agent IDs)"]
        LogWinRate["log_win_rate: Boolean\n(Whether to log win rate)"]
        EnvKwargs["kwargs: Dict\n(Additional parameters)"]
    end
    
    EnvConfig --> EnvName
    EnvConfig --> ScenarioConfig
    EnvConfig --> EvalMetric
    EnvConfig --> ImplicitAgentID
    EnvConfig --> LogWinRate
    EnvConfig --> EnvKwargs
    
    ScenarioConfig --> ScenarioName["name: String"]
    ScenarioConfig --> TaskName["task_name: String"]
    ScenarioConfig --> TaskConfig["task_config: Dict"]
    ScenarioConfig --> EnvKwargs2["env_kwargs: Dict"]
```

Sources:
- [mava/configs/env/connector.yaml:1-25]()
- [mava/configs/env/lbf.yaml:1-25]()
- [mava/configs/env/smax.yaml:1-27]()
- [mava/configs/env/mabrax.yaml:1-26]()
- [mava/configs/env/vector-connector.yaml:1-25]()

Key configuration fields:

- `env_name`: Specifies the environment type (e.g., "Connector", "LevelBasedForaging")
- `scenario`: Defines the specific variant or task
- `eval_metric`: Specifies which metric to use for evaluation (e.g., "episode_return", "win_rate")
- `implicit_agent_id`: Whether the environment already encodes agent IDs in observations
- `log_win_rate`: Whether to track and log win rate metrics
- `kwargs`: Additional environment-specific parameters

## Integration with Distribution Architectures

Mava integrates environments with two distribution architectures depending on whether they are JAX-native.

### Anakin (JAX Environments)

Anakin is used for JAX-native environments (Jumanji, JaxMarl, Matrax, Gigastep) and enables:
- End-to-end JIT compilation
- Efficient parallelization via JAX's pmap/vmap
- Direct environment vectorization

### Sebulba (Non-JAX Environments)

Sebulba is used for non-JAX environments (Gymnasium) and provides:

```mermaid
graph TD
    subgraph "Sebulba Environment Flow"
        EnvThreads["Environment Threads (CPU)"]
        RolloutQueue["Rollout Queue (Pipeline)"]
        Learner["Learner (GPU/TPU)"]
        ParamsSource["Parameter Source"]
    end
    
    EnvThreads -->|"Experience Collection"| RolloutQueue
    RolloutQueue -->|"Batch Experiences"| Learner
    Learner -->|"Update Parameters"| ParamsSource
    ParamsSource -->|"Updated Policy"| EnvThreads
```

In Sebulba:
1. Environment interactions run in separate CPU threads
2. Experiences are collected and sent to the learner via a queue
3. The learner, running on accelerator hardware, processes batches of experiences
4. Updated policy parameters are shared back to the environment threads

Sources:
- [mava/systems/ppo/sebulba/ff_ippo.py:66-160]()
- [mava/configs/arch/sebulba.yaml:1-26]()

## Environment Creation and Usage

### Creating Environments

Environments are created using the `make` function in `mava/utils/make_env.py`:

```python
from mava.utils import make_env
from omegaconf import DictConfig

# Configuration loaded via Hydra
config = DictConfig(...)

# Create training and evaluation environments
train_env, eval_env = make_env.make(config, add_global_state=False)
```

Sources:
- [mava/utils/make_env.py:267-292]()

### Environment in Training Loop

The basic pattern for using environments in a training loop:

```python
# Reset the environment
state, timestep = train_env.reset(key)

# Interaction loop
for _ in range(num_steps):
    # Get action from policy
    action = policy(timestep.observation)
    
    # Step the environment
    state, timestep = train_env.step(state, action)
    
    # Process the timestep (store in buffer, update policy, etc.)
    process_timestep(timestep)
```

Sources:
- [mava/systems/ppo/sebulba/ff_ippo.py:66-160]()

### Environment in Evaluation

Environments are used with an evaluator function to assess policy performance:

```python
# Create an evaluator with the environment
evaluator = get_eval_fn(env, act_fn, config, np_rng, absolute_metric=False)

# Evaluate the policy
metrics = evaluator(params, key, init_act_state)
```

The evaluator runs the policy for multiple episodes and collects metrics such as:
- Episode return
- Episode length
- Win rate (for supported environments)
- Steps per second (execution speed)

Sources:
- [mava/evaluator.py:82-170]()

---

