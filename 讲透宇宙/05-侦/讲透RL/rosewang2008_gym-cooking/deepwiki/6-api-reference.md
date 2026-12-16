<!-- source: DeepWiki mcp.deepwiki.com · repo rosewang2008/gym-cooking · page 6 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_cooking/delegation_planner/bayesian_delegator.py](gym_cooking/delegation_planner/bayesian_delegator.py)
- [gym_cooking/envs/overcooked_environment.py](gym_cooking/envs/overcooked_environment.py)
- [gym_cooking/misc/game/gameimage.py](gym_cooking/misc/game/gameimage.py)

</details>



This document provides a technical reference for the main APIs and interfaces of the gym-cooking environment. It covers the core classes and methods that users need to interact with when using the environment for multi-agent reinforcement learning experiments. For information about running experiments and configuring the environment, see [Usage Guide](#4).

## Environment API

The environment follows the OpenAI Gym interface, with the main class being `OvercookedEnvironment` which implements the standard gym.Env methods.

### OvercookedEnvironment

The primary environment class that manages the world, agents, and recipes.

```python
class OvercookedEnvironment(gym.Env):
    def __init__(self, arglist)
    def reset()
    def step(action_dict)
    def close()
```

#### Initialization

```python
env = OvercookedEnvironment(arglist)
```

The `arglist` parameter is an object containing configuration parameters:
- `level`: Level name to load
- `num_agents`: Number of agents in the environment
- `seed`: Random seed
- `model1`, `model2`, etc.: Agent models to use
- `record`: Whether to record environment states as images
- `with_image_obs`: Whether to return image observations
- `max_num_timesteps`: Maximum episode length
- `max_num_subtasks`: Maximum number of subtasks per recipe

#### Core Methods

**reset()**: Initializes or resets the environment state.
```python
observation = env.reset()
```
Returns a copy of the environment as the initial observation.

**step(action_dict)**: Executes one time step of the environment.
```python
observation, reward, done, info = env.step(action_dict)
```
Parameters:
- `action_dict`: Dictionary mapping agent names to actions

Returns:
- `observation`: Current environment state
- `reward`: Reward (1 if successful, 0 otherwise)
- `done`: Whether the episode has ended
- `info`: Additional information including:
  - `t`: Current timestep
  - `obs`: Copy of environment state
  - `image_obs`: Visual observation (if enabled)
  - `done`: Whether episode is complete
  - `termination_info`: Reason for termination

Sources: [gym_cooking/envs/overcooked_environment.py:34-217]()

### Environment State Management

The environment maintains several key state components:

- `world`: World object containing grid layout and objects
- `sim_agents`: List of SimAgent objects representing agents
- `recipes`: List of recipe objects to be completed
- `all_subtasks`: List of all subtasks derived from recipes
- `collisions`: List of collision events that occurred

#### World Representation

The world is represented as a grid of objects, including:
- Floor tiles
- Counters
- Cutting boards
- Delivery zones
- Ingredients (Tomato, Lettuce, Onion, Plate)

Sources: [gym_cooking/envs/overcooked_environment.py:142-165]()

## Delegation API

The delegation system is responsible for assigning subtasks to agents. The primary class is `BayesianDelegator` which uses Bayesian inference to model other agents' intentions.

### BayesianDelegator

```python
class BayesianDelegator(Delegator):
    def __init__(self, agent_name, all_agent_names, model_type, planner, none_action_prob)
    def select_subtask(agent_name)
    def bayes_update(obs_tm1, actions_tm1, beta)
    def set_priors(obs, incomplete_subtasks, priors_type)
```

#### Initialization

```python
delegator = BayesianDelegator(agent_name, all_agent_names, model_type, planner, none_action_prob)
```

Parameters:
- `agent_name`: Name of the agent using this delegator
- `all_agent_names`: List of all agent names in the environment
- `model_type`: Type of model to use:
  - `"bd"`: Bayesian Delegation
  - `"fb"`: Fixed Beliefs
  - `"up"`: Uniform Priors
  - `"dc"`: Divide & Conquer
  - `"greedy"`: Greedy
- `planner`: Navigation planner object
- `none_action_prob`: Probability of taking (0,0) action when doing nothing

#### Key Methods

**select_subtask(agent_name)**: Returns the subtask and assigned agents for a given agent with the highest probability.

**bayes_update(obs_tm1, actions_tm1, beta)**: Updates beliefs based on observed actions and previous state.

**set_priors(obs, incomplete_subtasks, priors_type)**: Sets prior probabilities over subtask allocations.

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:17-468]()

## Visualization API

The visualization system renders the environment state and provides image observations.

### GameImage

Extends the Game class to provide image-based observations of the environment.

```python
class GameImage(Game):
    def __init__(self, filename, world, sim_agents, record=False)
    def get_image_obs()
    def save_image_obs(t)
```

#### Initialization

```python
game = GameImage(filename, world, sim_agents, record)
```

Parameters:
- `filename`: Base filename for saved images
- `world`: World object to render
- `sim_agents`: List of SimAgent objects
- `record`: Whether to save images to disk

#### Key Methods

**get_image_obs()**: Returns the current state as an RGB image array.

**save_image_obs(t)**: Saves the current state as an image with timestep `t` in the filename.

Sources: [gym_cooking/misc/game/gameimage.py:9-42]()

## Core API Diagrams

### Environment Interface Diagram

```mermaid
classDiagram
    class "gym.Env" {
        +reset()
        +step(action)
        +close()
    }
    
    class "OvercookedEnvironment" {
        -world: World
        -sim_agents: List[SimAgent]
        -recipes: List[Recipe]
        -all_subtasks: List[Subtask]
        -collisions: List[CollisionRepr]
        -t: int
        +__init__(arglist)
        +reset()
        +step(action_dict)
        +close()
        +load_level(level, num_agents)
        +done()
        +reward()
        +check_collisions()
        +execute_navigation()
    }
    
    class "World" {
        -objects: Dict
        -distances: Dict
        -width: int
        -height: int
        +get_object_at(location, desired_obj, find_held_objects)
        +insert(obj)
        +make_reachability_graph()
    }
    
    class "SimAgent" {
        -name: string
        -location: Tuple
        -action: Tuple
        -holding: Object
        +get_repr()
    }
    
    "gym.Env" <|-- "OvercookedEnvironment"
    "OvercookedEnvironment" *-- "World"
    "OvercookedEnvironment" *-- "SimAgent"
```

Sources: [gym_cooking/envs/overcooked_environment.py:34-48](), [gym_cooking/envs/overcooked_environment.py:144-146]()

### Delegation and Planning System

```mermaid
classDiagram
    class "Delegator" {
        <<interface>>
        +select_subtask(agent_name)
    }
    
    class "BayesianDelegator" {
        -agent_name: string
        -all_agent_names: List[string]
        -model_type: string
        -priors: string
        -planner: NavigationPlanner
        -probs: SubtaskAllocDistribution
        +__init__(agent_name, all_agent_names, model_type, planner, none_action_prob)
        +select_subtask(agent_name)
        +bayes_update(obs_tm1, actions_tm1, beta)
        +set_priors(obs, incomplete_subtasks, priors_type)
        +get_subtask_alloc_probs()
        +subtask_alloc_is_doable(env, subtask, subtask_agent_names)
    }
    
    class "SubtaskAllocDistribution" {
        -subtask_allocs: List[List[SubtaskAllocation]]
        -probs: Dict
        +update(subtask_alloc, factor)
        +normalize()
        +get_max()
        +enumerate_subtask_allocs()
    }
    
    class "SubtaskAllocation" {
        +subtask: Subtask
        +subtask_agent_names: Tuple[string]
    }
    
    class "NavigationPlanner" {
        +get_next_action(env, subtask, subtask_agent_names, other_agent_planners)
        +Q(state, action, value_f)
    }
    
    "Delegator" <|-- "BayesianDelegator"
    "BayesianDelegator" --> "SubtaskAllocDistribution"
    "SubtaskAllocDistribution" --> "SubtaskAllocation"
    "BayesianDelegator" --> "NavigationPlanner"
```

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:17-22](), [gym_cooking/delegation_planner/bayesian_delegator.py:402-414]()

### Visualization System

```mermaid
flowchart TB
    subgraph "GameImage Class"
        A["GameImage.__init__(filename, world, sim_agents, record)"]
        B["GameImage.get_image_obs()"]
        C["GameImage.save_image_obs(t)"]
        D["Game.on_render()"]
    end
    
    subgraph "Environment Integration"
        E["OvercookedEnvironment.reset()"]
        F["OvercookedEnvironment.step(action_dict)"]
    end
    
    subgraph "Rendering Process"
        G["pygame.PixelArray()"]
        H["Convert to RGB array"]
        I["pygame.image.save()"]
    end
    
    E -->|"creates if record=True"| A
    F -->|"calls if record=True"| C
    B -->|"renders current state"| D
    C -->|"renders current state"| D
    D -->|"draws to screen"| G
    B --> G
    G --> H
    C --> I
```

Sources: [gym_cooking/misc/game/gameimage.py:9-42](), [gym_cooking/envs/overcooked_environment.py:168-176](), [gym_cooking/envs/overcooked_environment.py:204-210]()

## Environment Configuration

The environment can be configured through the `arglist` object passed to the `OvercookedEnvironment` constructor. The following are the main configuration parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `level` | string | Name of the level file to load |
| `num_agents` | int | Number of agents in the environment |
| `seed` | int | Random seed for reproducibility |
| `model1` | string | Model type for agent 1 |
| `model2` | string | Model type for agent 2 |
| `model3` | string | Model type for agent 3 |
| `model4` | string | Model type for agent 4 |
| `record` | bool | Whether to record environment states as images |
| `with_image_obs` | bool | Whether to return image observations |
| `max_num_timesteps` | int | Maximum episode length |
| `max_num_subtasks` | int | Maximum number of subtasks per recipe |

Sources: [gym_cooking/envs/overcooked_environment.py:37-40](), [gym_cooking/envs/overcooked_environment.py:77-89]()

## Action and Observation Spaces

### Action Space

The action space consists of directional movements and interactions:

| Action | Description |
|--------|-------------|
| `(0, 0)` | No movement |
| `(1, 0)` | Move right |
| `(-1, 0)` | Move left |
| `(0, 1)` | Move down |
| `(0, -1)` | Move up |

Actions are provided to the environment in a dictionary mapping agent names to actions.

### Observation Space

The environment provides two types of observations:

1. **State-based**: A copy of the environment object with the current state
2. **Image-based**: An RGB array representing the visual state (if enabled)

The state-based observation includes:
- World state (grid layout, object positions)
- Agent states (positions, held objects)
- Recipe states (subtasks, completion status)

Sources: [gym_cooking/envs/overcooked_environment.py:195-216]()