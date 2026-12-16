<!-- source: DeepWiki mcp.deepwiki.com · repo eleurent/rl-agents · page 7 Environment Configurations · fetched 2026-12-07 -->

# Environment Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/common/factory.py](rl_agents/agents/common/factory.py)
- [rl_agents/configuration.py](rl_agents/configuration.py)
- [scripts/configs/FiniteMDPEnv/agents/kl-olop.json](scripts/configs/FiniteMDPEnv/agents/kl-olop.json)
- [scripts/configs/FiniteMDPEnv/agents/olop.json](scripts/configs/FiniteMDPEnv/agents/olop.json)
- [scripts/configs/FiniteMDPEnv/agents/value_iteration.json](scripts/configs/FiniteMDPEnv/agents/value_iteration.json)
- [scripts/configs/FiniteMDPEnv/env_garnet.json](scripts/configs/FiniteMDPEnv/env_garnet.json)
- [scripts/configs/FiniteMDPEnv/env_uniform.json](scripts/configs/FiniteMDPEnv/env_uniform.json)
- [setup.py](setup.py)

</details>



This page provides an overview of the environment configuration system within the `rl-agents` framework. All environment and agent configuration files are organized under the `scripts/configs/` directory. The framework uses a JSON-based configuration pattern that allows for environment registration, parameterization, and agent-to-environment mapping.

## Configuration Structure

The configuration system relies on the `Configurable` and `Serializable` classes to manage parameters [rl_agents/configuration.py:5-103](). Environments are typically loaded and configured via the `load_environment` factory function [rl_agents/agents/common/factory.py:59-94]().

### Environment JSON Schema
A standard environment configuration file includes the following keys:
*   `id`: The OpenAI Gym (Gymnasium) registration ID [rl_agents/agents/common/factory.py:75]().
*   `import_module`: The Python module to import to register the environment [rl_agents/agents/common/factory.py:72-73]().
*   `__class__`: (Optional) Used for serialization to identify the object type [rl_agents/configuration.py:99]().
*   **Parameters**: Environment-specific attributes (e.g., `num_states`, `gamma`, `mode`) which are passed to the environment's `configure()` method [rl_agents/agents/common/factory.py:89]().

### Agent-Environment Mapping
In `scripts/configs/`, each environment family has its own directory (e.g., `HighwayEnv/`, `FiniteMDPEnv/`). Inside these directories, an `agents/` sub-folder contains JSON configurations for various agents tuned specifically for that environment.

### System Configuration Flow
The following diagram illustrates how the `rl-agents` factory methods transform JSON configurations into functional code entities.

**Configuration to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Environment Specification"]
        B["Agent Specification"]
    end

    subgraph "Code Entity Space (rl_agents/agents/common/factory.py)"
        C["load_environment(env_config)"]
        D["load_agent(agent_config, env)"]
        E["gym.make(env_config['id'])"]
        F["agent_factory(env, config)"]
    end

    subgraph "Environment Instances"
        G["highway_env"]
        H["finite_mdp"]
    end

    A --> C
    C --> E
    E --> G
    E --> H
    B --> D
    D --> F
    F -- "Instantiates" --> I["AbstractAgent Subclass"]
```
Sources: [rl_agents/agents/common/factory.py:12-94](), [rl_agents/configuration.py:80-103]()

---

## Supported Environment Families

The framework categorizes environments into three primary families, each with distinct configuration requirements.

### 1. Finite MDP & Grid Environments
These environments represent discrete state and action spaces, often used for benchmarking planning algorithms like Value Iteration or OLOP.
*   **Key Environments**: `FiniteMDPEnv` (modes: garnet, uniform, loop), `GridWorld`.
*   **Example Config**: `scripts/configs/FiniteMDPEnv/env_garnet.json` defines a large-scale MDP with 100,000 states [scripts/configs/FiniteMDPEnv/env_garnet.json:1-10]().
*   **Details**: See [Finite MDP & Grid Environments](#7.1) for details on discrete dynamics and utility environments.

### 2. Highway-Env Environments
A suite of autonomous driving environments. These are highly configurable, supporting different observation types (Kinematics, Grids, Occupancy) and multi-agent setups.
*   **Key Environments**: `highway-v0`, `merge-v0`, `roundabout-v0`, `parking-v0`.
*   **Details**: See [Highway-Env Environments](#7.2) for details on observation modes and multi-agent configurations.

### 3. Classic Control Environments
Standard benchmarks from the Gymnasium library, used to validate core RL algorithms.
*   **Key Environments**: `CartPole-v0`, `MountainCar-v0`, `Pendulum-v1`.
*   **Details**: See [Classic Control Environments](#7.3) for details on agent configurations for DQN, MCTS, and CEM.

---

## Configuration Inheritance and Preprocessing

The framework supports a `base_config` mechanism to reduce redundancy in JSON files. The `load_agent_config` function recursively updates a base configuration with specific overrides [rl_agents/agents/common/factory.py:44-56]().

Additionally, environments can be modified before being passed to an agent using the `preprocess_env` utility, which allows calling specific environment methods (like robustification) via configuration [rl_agents/agents/common/factory.py:97-116]().

**Object Serialization Hierarchy**
```mermaid
graph LR
    subgraph "Configuration Classes (rl_agents/configuration.py)"
        Configurable["Configurable Class"]
        Serializable["Serializable Class"]
    end

    subgraph "Methods"
        rec_update["rec_update()"]
        to_dict["to_dict()"]
        serialize["serialize()"]
    end

    Configurable --> rec_update
    Serializable --> Pin["__dict__"]
    serialize --> Configurable
    serialize --> Serializable
    
    subgraph "JSON Files (scripts/configs/)"
        EnvJSON["env.json"]
        AgentJSON["agent.json"]
    end

    rec_update -- "Merges" --> AgentJSON
    serialize -- "Generates" --> EnvJSON
```
Sources: [rl_agents/configuration.py:5-103](), [rl_agents/agents/common/factory.py:44-56]()

---

## Related Pages
*   For details on discrete and grid-based environments, see [Finite MDP & Grid Environments](#7.1).
*   For details on autonomous driving configurations, see [Highway-Env Environments](#7.2).
*   For details on classic control benchmarks, see [Classic Control Environments](#7.3).

Sources: [rl_agents/agents/common/factory.py:1-135](), [rl_agents/configuration.py:1-104](), [scripts/configs/FiniteMDPEnv/env_garnet.json:1-10]()

---

