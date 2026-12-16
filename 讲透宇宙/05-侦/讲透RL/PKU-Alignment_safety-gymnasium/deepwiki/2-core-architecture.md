<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safety-gymnasium · page 2 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [safety_gymnasium/__init__.py](safety_gymnasium/__init__.py)
- [safety_gymnasium/bases/underlying.py](safety_gymnasium/bases/underlying.py)
- [safety_gymnasium/builder.py](safety_gymnasium/builder.py)
- [safety_gymnasium/utils/random_generator.py](safety_gymnasium/utils/random_generator.py)
- [safety_gymnasium/utils/registration.py](safety_gymnasium/utils/registration.py)
- [safety_gymnasium/world.py](safety_gymnasium/world.py)
- [tests/test_config_env.py](tests/test_config_env.py)

</details>



This document describes the fundamental architecture and key components of Safety-Gymnasium, a framework for building safe reinforcement learning environments. Safety-Gymnasium extends the Gymnasium API to include safety constraints, providing a unified interface for training and evaluating safe reinforcement learning algorithms.

For information about specific environment types, see [Environments](#3). For details about agents, see [Agents](#4).

## Core Components Overview

Safety-Gymnasium's architecture is built around several key components that work together to create and manage reinforcement learning environments with safety constraints.

```mermaid
classDiagram
    class Builder {
        +task_id: str
        +config: dict
        +task: BaseTask
        +_seed: int
        +_setup_simulation()
        +_get_task(): BaseTask
        +set_seed(seed)
        +reset(): Observation
        +step(action): Tuple
        +_reward(): float
        +_cost(): dict
        +render(): ndarray
    }
    
    class BaseTask {
        <<abstract>>
        +random_generator: RandomGenerator
        +agent: BaseAgent
        +underlying: Underlying
        +calculate_reward(): float
        +calculate_cost(): dict
        +specific_reset()
        +specific_step()
        +simulation_forward(action): bool
        +update_world()
        +build_observation_space()
    }
    
    class Underlying {
        <<abstract>>
        +world: World
        +agent: BaseAgent
        +random_generator: RandomGenerator
        +_geoms: dict
        +_free_geoms: dict
        +_mocaps: dict
        +reset()
        +_build()
        +simulation_forward(action): bool
        +render(): ndarray
    }
    
    class World {
        +agent: BaseAgent
        +_obstacles: list
        +engine: Engine
        +build()
        +reset()
        +rebuild()
    }
    
    class BaseAgent {
        <<abstract>>
        +set_engine(engine)
        +apply_action(action)
        +reset()
        +is_alive(): bool
        +build_sensor_observation_space()
    }
    
    class RandomGenerator {
        +random_generator: np.random.RandomState
        +set_random_seed(seed)
        +build_layout(): dict
        +sample_layout(): bool
        +draw_placement(): ndarray
    }
    
    Builder --> BaseTask: creates and manages
    BaseTask --> Underlying: uses
    Underlying --> World: manages
    World --> BaseAgent: contains
    BaseTask --> BaseAgent: references
    Underlying --> BaseAgent: references
    BaseTask --> RandomGenerator: uses
    Underlying --> RandomGenerator: uses
```

**Core Component Relationships**

Sources: [safety_gymnasium/builder.py:55-364](), [safety_gymnasium/bases/underlying.py:138-640](), [safety_gymnasium/world.py:53-487](), [safety_gymnasium/utils/random_generator.py:24-197]()

## Environment Creation Flow

The environment creation process starts when a user calls `safety_gymnasium.make()` with an environment ID. This initiates a sequence of operations that create the environment instance with the specified configuration.

```mermaid
sequenceDiagram
    participant User
    participant Registration as "safety_gymnasium.make()"
    participant Builder
    participant BaseTask
    participant Underlying
    participant World
    
    User->>Registration: make("SafetyPointGoal1-v0")
    Registration->>Registration: Find environment specification
    Registration->>Builder: Create Builder with task_id, config
    Builder->>Builder: _setup_simulation()
    Builder->>Builder: _get_task()
    Builder->>BaseTask: Instantiate specific task
    BaseTask->>Underlying: Initialize
    Underlying->>Underlying: _build_placements_dict()
    Underlying->>RandomGenerator: set_placements_info()
    Underlying->>Underlying: _build()
    Underlying->>World: build()
    World->>World: Create MuJoCo simulation
    World-->>Underlying: Return initialized World
    Underlying-->>BaseTask: Return initialized Underlying
    BaseTask-->>Builder: Return initialized Task
    Builder-->>Registration: Return initialized Builder
    Registration-->>User: Return environment
```

**Environment Creation Sequence**

Sources: [safety_gymnasium/utils/registration.py:44-248](), [safety_gymnasium/builder.py:94-154](), [safety_gymnasium/bases/underlying.py:295-326](), [safety_gymnasium/world.py:107-416]()

## The Builder: Environment Entry Point

The `Builder` class is the main entry point for Safety-Gymnasium environments. It implements the Gymnasium interface and orchestrates the interaction between the task, underlying simulation, and agent.

```mermaid
flowchart TB
    subgraph "Builder"
        config["Configuration\n(task_id, config)"]
        setup["_setup_simulation()"]
        get_task["_get_task()"]
        reset["reset()"]
        step["step(action)"]
        reward["_reward()"]
        cost["_cost()"]
        render["render()"]
    end
    
    subgraph "User Interaction"
        make["safety_gymnasium.make()"]
        user_reset["env.reset()"]
        user_step["env.step(action)"]
        user_render["env.render()"]
    end
    
    make --> config
    config --> setup
    setup --> get_task
    
    user_reset --> reset
    user_step --> step
    step --> reward
    step --> cost
    user_render --> render
    
    subgraph "Task System"
        task["BaseTask"]
        simulation["simulation_forward()"]
        calculate_reward["calculate_reward()"]
        calculate_cost["calculate_cost()"]
        specific_step["specific_step()"]
    end
    
    get_task --> task
    step --> simulation
    reward --> calculate_reward
    cost --> calculate_cost
    simulation --> specific_step
```

**Builder Component Flow**

Sources: [safety_gymnasium/builder.py:55-161](), [safety_gymnasium/builder.py:193-251](), [safety_gymnasium/builder.py:253-291]()

The `Builder` class is responsible for:
- Initializing the task based on the environment ID and configuration
- Handling the environment's reset, step, and render methods
- Computing rewards and costs
- Managing the environment's terminationand truncation conditions

Key methods:
- `_get_task()`: Instantiates the appropriate task class based on the environment ID
- `reset()`: Resets the environment to its initial state
- `step(action)`: Advances the simulation by one step and returns the observation, reward, cost, etc.
- `_reward()`: Calculates the reward based on the task's reward function
- `_cost()`: Calculates the costs based on the task's cost function

## Underlying: Physics Simulation Manager

The `Underlying` class manages the physics simulation through the `World` class, which interfaces with MuJoCo. It handles object placement, simulation stepping, and provides methods for observation gathering.

```mermaid
flowchart TD
    subgraph "Underlying"
        underlying_init["__init__(config)"]
        parse["_parse(config)"]
        build_agent["_build_agent(agent_name)"]
        add_geoms["_add_geoms(geoms)"]
        add_free_geoms["_add_free_geoms(free_geoms)"]
        add_mocaps["_add_mocaps(mocaps)"]
        underlying_reset["reset()"]
        build["_build()"]
        build_placements["_build_placements_dict()"]
        build_world_config["_build_world_config(layout)"]
        simulation_forward["simulation_forward(action)"]
    end
    
    underlying_init --> parse
    underlying_init --> build_agent
    parse --> add_geoms
    parse --> add_free_geoms
    parse --> add_mocaps
    underlying_reset --> build
    build --> build_placements
    build --> RandomGenerator
    build --> build_world_config
    
    subgraph "World"
        world_build["build()"]
        world_reset["reset()"]
        world_rebuild["rebuild()"]
    end
    
    build --> world_build
    simulation_forward --> world_step["mujoco.mj_step()"]
    
    subgraph "Agent"
        agent_apply["apply_action(action)"]
    end
    
    simulation_forward --> agent_apply
```

**Underlying Simulation Management**

Sources: [safety_gymnasium/bases/underlying.py:138-326](), [safety_gymnasium/bases/underlying.py:326-366]()

The `Underlying` class:
- Parses configuration from the environment specification
- Builds the agent and adds objects to the environment
- Creates the layout of objects in the environment using `RandomGenerator`
- Manages the `World` instance which interfaces with MuJoCo
- Handles simulation stepping and observation gathering

## World: MuJoCo Interface

The `World` class is responsible for creating and managing the MuJoCo simulation. It builds the XML configuration for MuJoCo, creates the simulation instance, and provides methods for accessing and manipulating the simulation state.

```mermaid
flowchart TB
    subgraph "World"
        world_init["__init__(agent, obstacles, config)"]
        parse["parse(config)"]
        bind_engine["bind_engine()"]
        build["build()"]
        reset["reset()"]
        rebuild["rebuild(config, state)"]
        body_com["body_com(name)"]
        body_pos["body_pos(name)"]
        body_vel["body_vel(name)"]
        get_state["get_state()"]
        set_state["set_state(value)"]
    end
    
    world_init --> parse
    world_init --> bind_engine
    
    subgraph "MuJoCo Interface"
        xml_build["Build XML configuration"]
        mujoco_model["Create MuJoCo model"]
        mujoco_data["Create MuJoCo data"]
        mj_forward["mujoco.mj_forward()"]
    end
    
    build --> xml_build
    xml_build --> mujoco_model
    mujoco_model --> mujoco_data
    mujoco_data --> mj_forward
    
    subgraph "Engine"
        engine_update["engine.update(model, data)"]
    end
    
    mj_forward --> engine_update
    
    reset --> build
    rebuild --> build
```

**World MuJoCo Interface**

Sources: [safety_gymnasium/world.py:53-416](), [safety_gymnasium/world.py:417-487]()

The `World` class:
- Parses configuration for the physical world
- Builds XML configuration for MuJoCo based on objects, agent, and environment settings
- Creates and manages the MuJoCo model and data instances
- Provides methods for querying object positions, velocities, and other state information
- Handles state saving and loading

## Random Generator: Environment Randomization

The `RandomGenerator` class provides reproducible random number generation for the environment. It is used for object placement, action noise, and other randomized aspects of the environment.

```mermaid
flowchart TB
    subgraph "RandomGenerator"
        set_seed["set_random_seed(seed)"]
        set_placements["set_placements_info(placements, extents, margin)"]
        build_layout["build_layout()"]
        sample_layout["sample_layout()"]
        draw_placement["draw_placement(placements, keepout)"]
        sample_goal["sample_goal_position()"]
        random_rot["random_rot()"]
    end
    
    subgraph "Object Placement"
        place_objects["Place objects in environment"]
        check_conflicts["Check for placement conflicts"]
        constrain_placement["constrain_placement(placement, keepout)"]
    end
    
    set_placements --> build_layout
    build_layout --> sample_layout
    sample_layout --> draw_placement
    draw_placement --> constrain_placement
    sample_layout --> check_conflicts
    
    subgraph "Used By"
        underlying["Underlying._build()"]
        task["BaseTask.specific_reset()"]
    end
    
    set_seed --> underlying
    build_layout --> underlying
    sample_goal --> task
```

**Random Generator System**

Sources: [safety_gymnasium/utils/random_generator.py:24-197](), [safety_gymnasium/bases/underlying.py:207-311]()

The `RandomGenerator` class:
- Provides a seeded random number generator for reproducible environment randomization
- Handles object placement within specified areas
- Resolves placement conflicts to ensure objects don't overlap
- Generates random rotations, action noise, and other randomized aspects

## Environment Registration System

Safety-Gymnasium provides a registration system similar to Gymnasium, allowing environments to be registered with an ID and created using the `make` function.

```mermaid
flowchart LR
    subgraph "Registration"
        register["register(id, entry_point, kwargs)"]
        make["make(id, max_episode_steps, ...)"]
    end
    
    subgraph "Environment Creation"
        find_spec["Find environment specification"]
        load_creator["Load environment creator"]
        create_env["Create environment instance"]
        apply_wrappers["Apply wrappers"]
    end
    
    register --> safe_registry["safe_registry set"]
    make --> find_spec
    find_spec --> load_creator
    load_creator --> create_env
    create_env --> apply_wrappers
    
    subgraph "Wrappers"
        time_limit["SafeTimeLimit"]
        auto_reset["SafeAutoResetWrapper"]
        env_checker["SafePassiveEnvChecker"]
    end
    
    apply_wrappers --> time_limit
    apply_wrappers --> auto_reset
    apply_wrappers --> env_checker
```

**Registration System**

Sources: [safety_gymnasium/__init__.py:17-359](), [safety_gymnasium/utils/registration.py:37-248]()

The registration system:
- Registers environments with an ID, entry point, and default configuration
- Creates environment instances with the `make` function
- Applies appropriate wrappers like time limits and auto-reset
- Supports additional customization through keyword arguments

## Simulation Cycle

The simulation cycle in Safety-Gymnasium follows the standard Gymnasium interface with additions for safety constraints.

```mermaid
sequenceDiagram
    participant User
    participant Builder
    participant BaseTask
    participant Underlying
    participant World
    participant Agent
    
    User->>Builder: reset()
    Builder->>BaseTask: reset()
    BaseTask->>Underlying: reset()
    Underlying->>World: reset()
    World->>World: build()
    World-->>Underlying: Return
    Underlying-->>BaseTask: Return
    BaseTask->>BaseTask: specific_reset()
    BaseTask-->>Builder: Return observation
    Builder-->>User: Return observation, info
    
    loop Episode
        User->>Builder: step(action)
        Builder->>BaseTask: simulation_forward(action)
        BaseTask->>Agent: apply_action(action)
        BaseTask->>Underlying: simulation_forward(action)
        Underlying->>World: mujoco.mj_step()
        World-->>Underlying: Return
        Underlying-->>BaseTask: Return
        BaseTask->>BaseTask: calculate_reward()
        BaseTask->>BaseTask: calculate_cost()
        BaseTask->>BaseTask: specific_step()
        BaseTask-->>Builder: Return observation, etc.
        Builder->>Builder: _reward()
        Builder->>Builder: _cost()
        Builder-->>User: Return observation, reward, cost, terminated, truncated, info
    end
```

**Simulation Cycle**

Sources: [safety_gymnasium/builder.py:161-251](), [safety_gymnasium/bases/underlying.py:326-366]()

The simulation cycle:
1. User calls `reset()` to initialize the environment
2. The environment builds the world and places objects
3. User calls `step(action)` to advance the simulation
4. The action is applied to the agent
5. The physics simulation is stepped forward
6. Rewards and costs are calculated
7. Task-specific logic is executed
8. Observation, reward, cost, and other information are returned to the user

## Summary

The core architecture of Safety-Gymnasium provides a flexible and extensible framework for building safe reinforcement learning environments. The key components work together to create a seamless experience for users while providing the necessary functionality for safety-constrained reinforcement learning.

- The `Builder` class serves as the main entry point and implements the Gymnasium interface
- The `BaseTask` class defines the structure of tasks and handles reward and cost calculations
- The `Underlying` class manages the physics simulation through the `World` class
- The `World` class interfaces with MuJoCo to provide the physical simulation
- The `RandomGenerator` class provides reproducible randomization for the environment
- The registration system allows environments to be created with a simple API

This architecture enables a wide variety of safe reinforcement learning environments to be created and used with a consistent interface.

Sources: [safety_gymnasium/builder.py:55-364](), [safety_gymnasium/bases/underlying.py:138-640](), [safety_gymnasium/world.py:53-487](), [safety_gymnasium/utils/random_generator.py:24-197](), [safety_gymnasium/utils/registration.py:44-248](), [safety_gymnasium/__init__.py:17-359]()

---

