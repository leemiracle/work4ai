<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/HighwayEnv · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Justfile](Justfile)
- [README.md](README.md)
- [docs/faq.md](docs/faq.md)
- [docs/installation.md](docs/installation.md)
- [highway_env/__init__.py](highway_env/__init__.py)
- [highway_env/envs/__init__.py](highway_env/envs/__init__.py)
- [tests/envs/test_gym.py](tests/envs/test_gym.py)

</details>



`highway-env` is a collection of environments designed for autonomous driving and tactical decision-making tasks [README.md:10-18](). It serves as a benchmark for Reinforcement Learning (RL) and planning algorithms, offering a diverse array of urban and highway scenarios within a modular simulation framework. Built on top of the [Gymnasium](https://gymnasium.farama.org/) interface, it ensures seamless integration with standard RL libraries like Stable Baselines3 [README.md:103-107]().

### System Architecture

The codebase decouples physical road and vehicle simulations from high-level reinforcement learning logic. Every environment inherits from `AbstractEnv`, which manages the simulation lifecycle, configuration handling, observation generation, and action execution [highway_env/envs/common/abstract.py:1-40]().

**High-Level System Flow and Code Entities**
```mermaid
graph TD
    A["gym.make()"] --> B["AbstractEnv (highway_env.envs.common.abstract)"]
    B --> C["Road (highway_env.road.road)"]
    C --> D["RoadNetwork (highway_env.road.road)"]
    C --> E["Vehicle (highway_env.vehicle.kinematics)"]
    B --> F["ObservationType (highway_env.envs.common.observation)"]
    B --> G["ActionType (highway_env.envs.common.action)"]
```
Sources: [highway_env/envs/common/abstract.py:10-40](), [README.md:63-87]()

### Key Features
- **Pluggable Observations**: Support for kinematic arrays, occupancy grids, LiDAR ray casting, and grayscale camera frames [README.md:116]().
- **Flexible Action Spaces**: Supports discrete meta-actions (e.g., lane changes and speed adjustments) or continuous low-level control (acceleration and steering) [README.md:69-69]().
- **Goal-Conditioned Tasks**: Environments such as `parking-v0` utilize the `GoalEnv` pattern to support Hindsight Experience Replay (HER) [README.md:116]().
- **Multi-Agent Support**: Wrappers like `MultiAgentWrapper` and specialized environment targets enable multi-agent reinforcement learning [highway_env/__init__.py:33-85]().

---

### Getting Started

To install the package, you can use `pip` or modern packaging tools like `uv` [README.md:24-35](). HighwayEnv relies on a registration-on-import pattern; importing `highway_env` automatically registers all driving scenarios with Gymnasium [highway_env/__init__.py:22-193](). 

For full installation instructions, development task automation via `Justfile`, configuration dictionaries, and troubleshooting FAQs, see **[Getting Started](#1.1)**.

---

### Environment Catalogue

The library provides 10 core driving scenario families (such as `highway`, `intersection`, `merge`, `roundabout`, and `parking`), many of which feature fast, continuous-control, connected-lane (`-v1`/`-v2`), or multi-agent variants [README.md:41-42]().

For a complete reference table of all registered environment IDs, default observation/action spaces, and key configuration parameters, see **[Environment Catalogue](#1.2)**.

---

### Subsystem Interaction

During each environment step, the RL agent's action passes through `ActionType` into the physical simulation container (`Road`), after which `ObservationType` gathers state information to return to the agent [highway_env/envs/common/abstract.py:231-275]().

**Step Execution Sequence**
```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "AbstractEnv (highway_env.envs.common.abstract)"
    participant Act as "ActionType (highway_env.envs.common.action)"
    participant Road as "Road (highway_env.road.road)"
    participant Obs as "ObservationType (highway_env.envs.common.observation)"

    Agent->>Env: step(action)
    Env->>Act: act(action)
    Act->>Road: apply_action(ego_vehicle)
    Road->>Road: _simulate() / step()
    Env->>Obs: observe()
    Obs->>Road: fetch vehicle & road state
    Env-->>Agent: obs, reward, terminated, truncated, info
```
Sources: [highway_env/envs/common/abstract.py:231-275]()

---

