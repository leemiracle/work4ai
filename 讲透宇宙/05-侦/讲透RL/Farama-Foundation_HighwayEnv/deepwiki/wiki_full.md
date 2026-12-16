# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Justfile](Justfile)
- [README.md](README.md)
- [docs/environments/intersection.md](docs/environments/intersection.md)
- [docs/faq.md](docs/faq.md)
- [docs/installation.md](docs/installation.md)
- [docs/make_your_own.md](docs/make_your_own.md)
- [docs/multi_agent.md](docs/multi_agent.md)
- [docs/observations/index.md](docs/observations/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides comprehensive technical information for installing `highway-env` via `pip` and `uv`, understanding its Gymnasium integration and registration-on-import pattern, configuring environments using the configuration dictionary, utilizing the `Justfile` developer task runner, and resolving common operational questions in the FAQ.

Sources: [README.md:1-116](), [pyproject.toml:1-128](), [docs/installation.md:1-52](), [docs/faq.md:1-123]()

---

## Installation

`highway-env` supports Python 3.10 through 3.14 [pyproject.toml:9-25]() and can be installed using standard `pip` or the modern `uv` package manager [README.md:24-35](), [docs/installation.md:5-15]().

### Standard and Package Manager Installation

To install the latest stable version:

```bash
# Using pip
pip install highway-env

# Using uv (preferred for project dependency management)
uv add highway-env          
uv pip install highway-env  
```
Sources: [README.md:24-35](), [docs/installation.md:5-15]()

### Development and Testing Groups

For contributors requiring development dependencies (testing, documentation, linting), dependencies are organized into optional groups in `pyproject.toml` [pyproject.toml:40-88]() and managed via `uv` or `pip`:

```bash
# Install with testing dependencies via pip
pip install .[testing]

# Or sync the complete development environment via uv and Justfile
just install
```
Sources: [pyproject.toml:40-88](), [Justfile:6-8](), [docs/installation.md:30-52]()

---

## Environment Registration and Basic Usage

`highway-env` implements a **registration-on-import** pattern. Importing `highway_env` executes module-level registration code that binds environment identifiers to their corresponding Python entry points within the Gymnasium registry [highway_env/__init__.py:1-126](), [docs/faq.md:8-19]().

### The Registration-on-Import Pattern

```python
import gymnasium as gym
import highway_env

# This call serves as an explicit import marker for linters/IDEs 
# while registration happens automatically upon importing highway_env.
gym.register_envs(highway_env)

env = gym.make("highway-v0", config={"lanes_count": 3}, render_mode="human")
```
Sources: [README.md:63-70](), [docs/faq.md:8-19]()

### Natural Language to Code Entity Space: Registration & Execution Loop

```mermaid
graph TD
    subgraph "Natural Language & User Space"
        A["Import highway_env package"] --> B["Call gymnasium.make('highway-v0')"]
        B --> C["Execute Gymnasium Interaction Loop"]
    end

    subgraph "Code Entity Space"
        D["highway_env/__init__.py"] --> E["highway_env:_register_highway_envs()"]
        E --> F["gymnasium.envs.registration:register()"]
        F --> G["highway_env.envs.highway_env:HighwayEnv"]
        G --> H["highway_env.envs.common.abstract:AbstractEnv.reset()"]
        H --> I["highway_env.envs.common.abstract:AbstractEnv.step()"]
    end

    A -.-> D
    B -.-> G
    C -.-> H
    C -.-> I
```
Sources: [highway_env/__init__.py:1-126](), [highway_env/envs/highway_env.py:1-50](), [highway_env/envs/common/abstract.py:1-80]()

---

## Configuring Environments

Environments are parameterized via an internal configuration dictionary accessed through `env.unwrapped.config` [docs/quickstart.md:46-79](). This allows modification of observation types, action spaces, road geometry, and physical simulation parameters without altering core implementation files [docs/quickstart.md:46-51]().

### Configuration Methods

1. **At Initialization**: Pass a `config` dictionary directly to `gym.make()`.
2. **Post-Initialization / Reset**: Modify `env.unwrapped.config` before calling `env.reset()`.

```python
import gymnasium as gym
import highway_env

# Method 1: Passing config at creation
env = gym.make("highway-v0", config={"lanes_count": 2, "vehicles_count": 15})

# Method 2: Mutating config post-creation
env.unwrapped.config["duration"] = 40
obs, info = env.reset()
```
Sources: [README.md:70](), [docs/quickstart.md:46-79](), [tests/envs/test_gym.py:82-111]()

---

## Developer Task Runner (`Justfile`)

Development tasks in `highway-env` are standardized using a `Justfile` task runner [Justfile:1-32](), [docs/installation.md:48-50]().

| Target | Command Executed | Description |
| :--- | :--- | :--- |
| `install` | `uv sync --group dev --frozen && uv run pre-commit install` | Synchronizes locked dev dependencies and hooks. |
| `test` | `uv run --frozen pytest --cov=./ --cov-report=xml` | Runs pytest across the suite with XML coverage reporting. |
| `docs-serve` | `uv run --frozen sphinx-autobuild docs docs/_build/html` | Launches live-reloading documentation server. |
| `coverage-total` | `uv run --frozen pytest --cov=highway_env --cov-report=term --cov-fail-under=85` | Validates package-wide line coverage ($\ge 85\%$). |
| `coverage-diff` | `uv run --frozen diff-cover coverage.xml --compare-branch=origin/main --fail-under=80` | Validates diff coverage on modified code ($\ge 80\%$). |

Sources: [Justfile:1-32]()

### Natural Language to Code Entity Space: Development and CI Pipeline

```mermaid
graph TD
    subgraph "Developer Task Runner"
        A["just install"] --> B["Justfile:install"]
        C["just test"] --> D["Justfile:test"]
        E["just coverage"] --> F["Justfile:coverage"]
    end

    subgraph "Code & CI Tooling Space"
        B --> G["uv.lock & pyproject.toml"]
        D --> H["tests/ directory & pytest"]
        F --> I["highway_env/ package & diff-cover"]
    end
```
Sources: [Justfile:1-32](), [pyproject.toml:1-88](), [uv.lock:1-15]()

---

## Frequently Asked Questions (FAQ)

### 1. `gymnasium.error.NameNotFound: Environment highway doesn't exist.`
**Cause**: The package has not been imported prior to calling `gym.make()`, meaning registration-on-import has not executed [docs/faq.md:8-11]().
**Solution**: Ensure `import highway_env` is executed before `gym.make()` [docs/faq.md:13-17]().

### 2. Sub-optimal MLP policies with Kinematics Observation
**Cause**: MLP networks process the `KinematicsObservation` array based on vehicle row ordering. If vehicle ordering changes across steps, the network perceives a novel state [docs/faq.md:21-27]().
**Solution**: Switch to a permutation-invariant architecture (such as PointNet or attention mechanisms) or use permutation-invariant observation representations like `GrayscaleObservation` paired with a CNN [docs/faq.md:29-38]().

### 3. Setting Up a Frozen Development Environment with `uv`
To ensure exact version parity using the provided lockfile [docs/faq.md:39-43]():
```bash
git clone https://github.com/Farama-Foundation/HighwayEnv
cd HighwayEnv
uv sync --frozen --group dev
```
Sources: [docs/faq.md:39-68]()

### 4. Unit Test Coverage Requirements in CI
Pull requests are enforced against two automated coverage gates [docs/faq.md:76-85]():
* **Total Coverage**: The entire `highway_env` package must maintain $\ge 85\%$ line coverage [docs/faq.md:81]().
* **Diff Coverage**: Newly added or modified lines in `highway_env/` must maintain $\ge 80\%$ coverage [docs/faq.md:82]().

Run validation locally using [docs/faq.md:86-96]():
```bash
just coverage
```
Sources: [docs/faq.md:76-96]()

### 5. Videos Running Too Fast / Low Framerate
**Cause**: Gymnasium records a single frame per `env.step()`. Because HighwayEnv policy frequency is lower than simulation frequency, intermediate physics updates are skipped during standard recording [docs/faq.md:98-102]().
**Solution**: Bind the video recorder wrapper to the unwrapped environment to capture intermediate simulation frames [docs/faq.md:103-123]():
```python
from gymnasium.wrappers import RecordVideo

env = gym.make("highway-v0", render_mode="rgb_array")
env = RecordVideo(env, video_folder="run", episode_trigger=lambda e: True)
env.unwrapped.set_record_video_wrapper(env)
```
Sources: [docs/faq.md:98-123]()

Sources: [README.md:1-116](), [pyproject.toml:1-128](), [Justfile:1-32](), [docs/installation.md:1-52](), [docs/faq.md:1-123](), [docs/quickstart.md:1-79]()

---

# Page: Environment Catalogue

# Environment Catalogue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/exit.md](docs/environments/exit.md)
- [docs/environments/index.md](docs/environments/index.md)
- [docs/environments/lane_keeping.md](docs/environments/lane_keeping.md)
- [docs/environments/two_way.md](docs/environments/two_way.md)
- [docs/environments/u_turn.md](docs/environments/u_turn.md)
- [highway_env/__init__.py](highway_env/__init__.py)
- [highway_env/envs/__init__.py](highway_env/envs/__init__.py)
- [tests/envs/test_gym.py](tests/envs/test_gym.py)

</details>



## Purpose and Scope
This page serves as a comprehensive reference guide for all registered environments in `highway-env`. It details the environment IDs, implementation classes, default observation and action configurations, connected-lane variants, and key parameters. Each environment inherits from `AbstractEnv` and configures its road network, traffic vehicles, rewards, and termination criteria.

Sources: [highway_env/__init__.py:22-192](), [docs/environments/index.md:1-37]()

## Environment Registration and ID Catalogue
Environments are registered in `highway_env/__init__.py` using the `gymnasium.envs.registration.register` function [highway_env/__init__.py:22-192](). When `highway_env` is imported, these IDs become available for use with `gym.make(id)`.

The catalogue includes standard versions as well as connected-lane variants (`-v1` or `-v2`) which enable connected-lane neighbour detection (`neighbour_vehicles_connected_lanes = True`) for improved spatial awareness across lane boundaries.

**Environment Class Mapping**
```mermaid
graph TD
    subgraph "Gymnasium Registration"
        ID_HW["highway-v0"]
        ID_MR["merge-v1"]
        ID_RB["roundabout-v1"]
        ID_PK["parking-v0"]
        ID_IT["intersection-v2"]
        ID_RT["racetrack-v1"]
    end

    subgraph "Code Entity Space (highway_env.envs)"
        Class_HW["HighwayEnv"]
        Class_MR["ConnectedLaneMergeEnv"]
        Class_RB["ConnectedLaneRoundaboutEnv"]
        Class_PK["ParkingEnv"]
        Class_IT["ConnectedLaneIntersectionEnv"]
        Class_RT["ConnectedLaneRacetrackEnv"]
    end

    ID_HW --> Class_HW
    ID_MR --> Class_MR
    ID_RB --> Class_RB
    ID_PK --> Class_PK
    ID_IT --> Class_IT
    ID_RT --> Class_RT

    style Class_HW stroke-dasharray: 5 5
    style Class_PK stroke-dasharray: 5 5
```
Sources: [highway_env/__init__.py:22-192](), [highway_env/envs/__init__.py:1-39]()

## Comprehensive Environment Reference Table

| Environment ID | Implementation Class | Default Observation | Default Action | Connected-Lane / Variant Info |
| :--- | :--- | :--- | :--- | :--- |
| `highway-v0` | `HighwayEnv` | `KinematicObservation` | `DiscreteMetaAction` | Standard highway cruising |
| `highway-fast-v0` | `HighwayEnvFast` | `KinematicObservation` | `DiscreteMetaAction` | Lower `simulation_frequency` for fast training |
| `merge-v0`, `merge-v1` | `MergeEnv`, `ConnectedLaneMergeEnv` | `KinematicObservation` | `DiscreteMetaAction` | Merging onto a main road (`v1` uses connected lanes) |
| `merge-generic-v0`, `merge-generic-v1` | `MergeGenericEnv`, `ConnectedLaneMergeGenericEnv` | `KinematicObservation` | `DiscreteMetaAction` | Parametric merge geometry |
| `roundabout-v0`, `roundabout-v1` | `RoundaboutEnv`, `ConnectedLaneRoundaboutEnv` | `TimeToCollision` | `DiscreteMetaAction` | Circular topology, yielding logic |
| `roundabout-generic-v0`, `roundabout-generic-v1` | `RoundaboutGenericEnv`, `ConnectedLaneRoundaboutGenericEnv` | `TimeToCollision` | `DiscreteMetaAction` | Parametric roundabout |
| `parking-v0` | `ParkingEnv` | `KinematicsGoalObservation` | `ContinuousAction` | Goal-conditioned parking (HER compatible) |
| `parking-ActionRepeat-v0` | `ParkingEnvActionRepeat` | `KinematicsGoalObservation` | `ContinuousAction` | Action repeat variant |
| `parking-parked-v0` | `ParkingEnvParkedVehicles` | `KinematicsGoalObservation` | `ContinuousAction` | Parked vehicles obstruction variant |
| `intersection-v0`, `intersection-v1`, `intersection-v2` | `IntersectionEnv`, `ContinuousIntersectionEnv`, `ConnectedLaneIntersectionEnv` | `KinematicObservation` / `TimeToCollision` | `DiscreteMetaAction` / `ContinuousAction` | Urban intersection with priority rules (`v2` connected lanes) |
| `intersection-multi-agent-v0`, `v1`, `v2` | `MultiAgentIntersectionEnv` | `KinematicObservation` | `DiscreteMetaAction` | Multi-agent intersection wrappers |
| `racetrack-v0`, `racetrack-v1` | `RacetrackEnv`, `ConnectedLaneRacetrackEnv` | `OccupancyGrid` | `ContinuousAction` | Continuous path following |
| `racetrack-large-v0`, `racetrack-large-v1` | `RacetrackEnvLarge`, `ConnectedLaneRacetrackEnvLarge` | `OccupancyGrid` | `ContinuousAction` | Large racetrack layout |
| `racetrack-oval-v0`, `racetrack-oval-v1` | `RacetrackEnvOval`, `ConnectedLaneRacetrackEnvOval` | `OccupancyGrid` | `ContinuousAction` | Oval racetrack layout |
| `lane-keeping-v0` | `LaneKeepingEnv` | `AttributesObservation` | `ContinuousAction` | Precision steering on curved sine lanes |
| `two-way-v0` | `TwoWayEnv` | `TimeToCollision` | `DiscreteMetaAction` | Undivided road with oncoming traffic |
| `u-turn-v0`, `u-turn-v1` | `UTurnEnv`, `ConnectedLaneUTurnEnv` | `TimeToCollision` | `DiscreteMetaAction` | U-turn across traffic (`v1` connected lanes) |
| `exit-v0`, `exit-v1` | `ExitEnv`, `ConnectedLaneExitEnv` | `ExitObservation` | `DiscreteMetaAction` | Navigating to a highway exit ramp (`v1` connected lanes) |
| `random-road-v0` | `RandomRoadEnv` | `DictObservation` (Navigation + RelativeGoal) | `ContinuousAction` | Procedurally generated road network (experimental) |

Sources: [highway_env/__init__.py:22-192](), [docs/environments/index.md:21-36]()

## Configuration and Observation/Action Flow

Every environment inherits from `AbstractEnv` and maintains a configuration dictionary (`self.config`). This dictionary controls physical properties, simulation frequencies, observation builders via observation factory, and action processors via action factory.

**Data Flow: Observation and Action Factories**
```mermaid
graph LR
    subgraph "Agent Interaction"
        Action["Action (Discrete/Continuous)"]
        Obs["Observation (Matrix/Grid/TTC/Dict)"]
    end

    subgraph "Environment (AbstractEnv)"
        Config["self.config"]
        AF["action_factory"]
        OF["observation_factory"]
    end

    subgraph "Simulation"
        Road["Road / RoadNetwork"]
        Veh["ControlledVehicle"]
    end

    Action --> AF
    AF --> Veh
    Veh --> Road
    Road --> OF
    OF --> Obs
    Config -.-> AF
    Config -.-> OF
```
Sources: [docs/environments/roundabout.md:26-32](), [tests/envs/test_gym.py:82-90]()

### Key Configuration Parameters
Common parameters shared across environments include:
*   `observation`: Specifies the observation type and features (e.g., `KinematicObservation`, `OccupancyGrid`, `TimeToCollision`).
*   `action`: Specifies the action space type (e.g., `DiscreteMetaAction`, `ContinuousAction`, `DiscreteAction`).
*   `simulation_frequency`: Internal physics integration rate in Hz (e.g., 15 Hz).
*   `policy_frequency`: Decision-making rate of the agent in Hz (e.g., 1 Hz or matches simulation frequency for continuous control).
*   `duration`: Maximum episode duration in seconds.
*   `other_vehicles_type`: Class used for background traffic simulation (e.g., `IDMVehicle`).
*   `normalize_reward`: Boolean flag to normalize reward scale.
*   `neighbour_vehicles_connected_lanes`: Boolean flag enabling connected-lane neighbour detection (`v1`/`v2` variants).

Sources: [tests/envs/test_gym.py:97-140](), [docs/environments/lane_keeping.md:25-47]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/common/abstract.py](highway_env/envs/common/abstract.py)
- [highway_env/envs/parking_env.py](highway_env/envs/parking_env.py)
- [highway_env/road/lane.py](highway_env/road/lane.py)
- [highway_env/road/road.py](highway_env/road/road.py)
- [highway_env/vehicle/kinematics.py](highway_env/vehicle/kinematics.py)

</details>



The `highway-env` library is structured as a modular simulation framework built on top of the Gymnasium interface (`gym.Env`). Its architecture decouples the physical simulation—kinematics and road geometry—from the decision-making logic, observations, and action spaces, allowing for highly configurable autonomous driving benchmarks.

For detailed breakdowns of each subsystem, see the child pages:
- **[AbstractEnv and Simulation Lifecycle](#2.1)**
- **[Road Network and Lane Geometry](#2.2)**
- **[Vehicle Models and Dynamics](#2.3)**
- **[Vehicle Behaviors and Traffic Models](#2.4)**

---

### System Composition

The environment is composed of three primary layers that interact during every simulation step:

1.  **The Environment Layer (`AbstractEnv`)**: Manages the Gymnasium lifecycle, configuration dictionary validation, and high-level coordination between the road, vehicles, and the agent's interface (`highway_env/envs/common/abstract.py:40-90`()).
2.  **The Simulation Layer (`Road`, `RoadNetwork`, and `Vehicle`)**: Handles the physics of the world. The `Road` contains the graph-based `RoadNetwork` and a collection of `RoadObject` instances (`highway_env/road/road.py:21-50`(), `highway_env/vehicle/kinematics.py:14-20`()).
3.  **The Interface Layer (`ObservationType` and `ActionType`)**: Bridges the simulation state to the RL agent via factories (`highway_env/envs/common/abstract.py:156-164`()).

#### Entity Relationship and Code Mapping
The following diagram illustrates how core architectural concepts map directly to underlying code entities and file modules.

```mermaid
graph TD
    subgraph "Interface Space"
        AE["AbstractEnv <highway_env/envs/common/abstract.py>"]
        OBS["ObservationType <highway_env/envs/common/observation.py>"]
        ACT["ActionType <highway_env/envs/common/action.py>"]
    end

    subgraph "Simulation Space"
        R["Road <highway_env/road/road.py>"]
        RN["RoadNetwork <highway_env/road/road.py>"]
        V["Vehicle <highway_env/vehicle/kinematics.py>"]
        BV["IDMVehicle <highway_env/vehicle/behavior.py>"]
    end

    AE -->|contains| R
    AE -->|manages| OBS
    AE -->|manages| ACT
    R -->|holds| RN
    R -->|contains| V
    V <|-- BV
    OBS -->|queries| V
    OBS -->|queries| R
    ACT -->|controls| V
```
**Sources:** [highway_env/envs/common/abstract.py:40-164](), [highway_env/road/road.py:21-50](), [highway_env/vehicle/kinematics.py:14-20]()

---

### Simulation Lifecycle and Time Scales

The simulation operates on two distinct temporal frequencies defined in the environment configuration:
*   **Policy Frequency (`policy_frequency`)**: The rate at which the agent provides new actions (e.g., `1` Hz) [highway_env/envs/common/abstract.py:114-115]().
*   **Simulation Frequency (`simulation_frequency`)**: The rate at which underlying physics and vehicle controls are integrated (e.g., `15` Hz) [highway_env/envs/common/abstract.py:114-115]().

When `env.step(action)` is invoked, the environment executes internal sub-steps through `_simulate()` to bridge the frequency gap before computing rewards and termination flags [highway_env/envs/common/abstract.py:165-199]().

#### Step Execution Flow
```mermaid
sequenceDiagram
    participant Agent
    participant AE as "AbstractEnv <abstract.py>"
    participant AT as "ActionType <action.py>"
    participant V as "Vehicle <kinematics.py>"
    participant R as "Road <road.py>"

    Agent->>AE: "step(action)"
    AE->>AT: "act(action)"
    loop "simulation_frequency / policy_frequency times"
        AE->>AE: "_simulate()"
        AE->>R: "step(dt)"
        R->>V: "step(dt)"
        V->>V: "integrate_kinematics()"
    end
    AE->>AE: "_info(), _reward(), _is_terminated()"
    AE-->>Agent: "obs, reward, terminated, truncated, info"
```
**Sources:** [highway_env/envs/common/abstract.py:103-127](), [highway_env/vehicle/kinematics.py:132-156]()

For a deeper dive into the `reset`/`step`/`_simulate` loop, two-space definition, and rendering hooks, see **[AbstractEnv and Simulation Lifecycle](#2.1)**.

---

### Road Network and Lane Geometry

The environment world is structured around a `RoadNetwork`, which acts as a directed graph where nodes are intersections/junction points and edges contain lists of `AbstractLane` objects (`highway_env/road/road.py:21-41`(), `highway_env/road/lane.py:13-22`()).

*   **Lane Geometries**: Supports straight segments, circular arcs, sinusoidal paths, and splines (`StraightLane`, `CircularLane`, `SineLane`, `LinearSpline2D`) [highway_env/road/lane.py:9-198]().
*   **Coordinate Transformation**: Relies on Frenet coordinates (longitudinal `s` and lateral `r` offsets) computed relative to the central curve of lanes for efficient navigation and control [highway_env/road/lane.py:24-42]().

For detailed coverage of graph routing, neighbor detection, and collision handling, see **[Road Network and Lane Geometry](#2.2)**.

---

### Vehicle Models and Behaviors

Vehicles range from basic geometric obstacles to sophisticated physics-based and behavioral models:
1.  **Kinematic Model (`Vehicle`)**: Implements a modified bicycle model integrating steering and acceleration actions (`highway_env/vehicle/kinematics.py:14-20](), [highway_env/vehicle/kinematics.py:132-156`()).
2.  **Traffic Behavior Models (`IDMVehicle`, `MOBIL`)**: Simulates realistic human driving dynamics via the Intelligent Driver Model (IDM) and Minimizing Overall Braking Induced by Lane Changes (MOBIL) [highway_env/envs/common/abstract.py:19]().
3.  **Control and Dynamics Extensions**: Includes PID-controlled agents, discrete MDP target speeds, and dynamic bicycle models with Runge-Kutta integration (`BicycleVehicle`).

For details on vehicle kinematics and state variables, see **[Vehicle Models and Dynamics](#2.3)**. For traffic behaviors, see **[Vehicle Behaviors and Traffic Models](#2.4)**.

---

### Configuration System

The architecture is highly data-driven. Every environment instance accepts a `config` dictionary that overrides default parameters upon initialization [highway_env/envs/common/abstract.py:71-74]().

| Key | Default | Description |
| :--- | :--- | :--- |
| `observation` | `{"type": "Kinematics"}` | Configuration dict for the active observation type. |
| `action` | `{"type": "DiscreteMetaAction"}` | Configuration dict for the active action type. |
| `simulation_frequency` | `15` | Internal physics integration rate [Hz]. |
| `policy_frequency` | `1` | External agent decision rate [Hz]. |
| `other_vehicles_type` | `"highway_env.vehicle.behavior.IDMVehicle"` | Class path used to spawn NPC traffic. |
| `neighbour_vehicles_connected_lanes` | `False` | Enables connected-lane neighbour detection mixin. |

**Sources:** [highway_env/envs/common/abstract.py:104-127]()

---

# Page: AbstractEnv and Simulation Lifecycle

# AbstractEnv and Simulation Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/common/abstract.py](highway_env/envs/common/abstract.py)
- [highway_env/envs/parking_env.py](highway_env/envs/parking_env.py)
- [highway_env/interval.py](highway_env/interval.py)
- [highway_env/utils.py](highway_env/utils.py)
- [highway_env/vehicle/uncertainty/estimation.py](highway_env/vehicle/uncertainty/estimation.py)
- [highway_env/vehicle/uncertainty/prediction.py](highway_env/vehicle/uncertainty/prediction.py)

</details>



The purpose and scope of this page is to provide a comprehensive technical deep dive into `AbstractEnv`, the foundational environment class in `highway-env`. It covers the configuration parsing and validation lifecycle, the dual-time-scale simulation loop (`simulation_frequency` versus `policy_frequency`), the two-pass space definition pattern, neighbour vehicle detection via `ConnectedLaneNeighboursMixin`, rendering hooks, the multi-agent wrapper, and the finite Markov Decision Process (MDP) conversion hook.

Sources: [highway_env/envs/common/abstract.py:40-47]()

---

## 1. Core Architecture and Configuration

`AbstractEnv` inherits from `gym.Env` and manages the global simulation state, including the road network (`self.road`), controlled ego-vehicles (`self.controlled_vehicles`), observation and action types, and simulation counters (`self.time`, `self.steps`) [highway_env/envs/common/abstract.py:40-92]().

The environment configuration is initialized via `default_config()` and modified through `configure(config)` [highway_env/envs/common/abstract.py:71-73](). The configuration dictionary controls core simulation properties, observation/action factories, and rendering preferences [highway_env/envs/common/abstract.py:104-127](). `configure()` updates the internal configuration dictionary and checks for deprecated environment variables such as `OFFSCREEN_RENDERING`, issuing warnings when necessary [highway_env/envs/common/abstract.py:129-147]().

Sources: [highway_env/envs/common/abstract.py:40-147]()

---

## 2. Simulation Loop

The environment operates on two distinct frequency parameters defined in the configuration:
*   `simulation_frequency` ($f_s$): The frequency at which physics, vehicle kinematics, and road mechanics are updated [highway_env/envs/common/abstract.py:114]().
*   `policy_frequency` ($f_p$): The frequency at which the agent provides actions and receives observations [highway_env/envs/common/abstract.py:115]().

When `step(action)` is executed, the action is passed to `action_type.act(action)` [highway_env/envs/common/abstract.py:255-256](). The environment then invokes `_simulate()`, which loops $\text{int}(f_s / f_p)$ times [highway_env/envs/common/abstract.py:257-257](), [highway_env/envs/common/abstract.py:284-285](). In each iteration of the inner loop, `road.act()` and `road.step(1 / f_s)` are called to advance traffic behaviors and vehicle physics [highway_env/envs/common/abstract.py:286-287]().

### Simulation Loop Execution Flow

```mermaid
graph TD
    subgraph CodeEntities ["Code Entity Space"]
        STEP["AbstractEnv.step"] --> ACT["ActionType.act"]
        ACT --> SIM["AbstractEnv._simulate"]
        SIM -->|"loop fs/fp times"| ROADACT["Road.act"]
        ROADACT --> ROADSTEP["Road.step"]
        ROADSTEP --> REWARD["AbstractEnv._reward"]
    end
```

Sources: [highway_env/envs/common/abstract.py:252-291]()

---

## 3. Two-Pass Space Definition

`AbstractEnv` executes a two-pass space initialization strategy to resolve dependencies between vehicle types, configurations, and spaces. 

1.  **First Pass:** During `__init__`, `define_spaces()` is invoked before the road and vehicles are constructed, instantiating the observation and action types based purely on the configuration dictionary [highway_env/envs/common/abstract.py:84-85](), [highway_env/envs/common/abstract.py:156-164]().
2.  **Second Pass:** During environment resets (`reset()`), the road and specific controlled vehicle instances are created, allowing observation and action types to bind directly to their target vehicle instances [highway_env/envs/common/abstract.py:91](), [highway_env/envs/parking_env.py:140-143]().

Sources: [highway_env/envs/common/abstract.py:80-92](), [highway_env/envs/common/abstract.py:156-164]()

---

## 4. Neighbour Vehicles Detection and ConnectedLaneNeighboursMixin

The `ConnectedLaneNeighboursMixin` is a mixin class that modifies how neighbour vehicles are detected across connected lanes [highway_env/envs/common/abstract.py:26-31](). By overriding `default_config()`, it forces `"neighbour_vehicles_connected_lanes": True` [highway_env/envs/common/abstract.py:33-37](). This alters the filtering logic in road neighbor queries to include adjacent lanes sharing connectivity junctions, which is leveraged in specific environment variants [highway_env/envs/common/abstract.py:126]().

Sources: [highway_env/envs/common/abstract.py:26-39]()

---

## 5. Rendering Hooks and Viewer Integration

Rendering is managed through `render()` and the `EnvViewer` graphics engine [highway_env/envs/common/abstract.py:17](). `AbstractEnv` supports `"human"` and `"rgb_array"` render modes defined in `metadata["render_modes"]` [highway_env/envs/common/abstract.py:52-54](). 

The `update_metadata()` method dynamically calculates `render_fps` based on whether video recording is active (`_record_video_wrapper`) and whether `simulation_frequency` or `policy_frequency` applies [highway_env/envs/common/abstract.py:148-155](). Offscreen rendering is automatically enabled when `render_mode` is not `"human"` and `offscreen_rendering` is unassigned [highway_env/envs/common/abstract.py:145-147]().

Sources: [highway_env/envs/common/abstract.py:64-69](), [highway_env/envs/common/abstract.py:148-155]()

---

## 6. Multi-Agent Wrapper

`MultiAgentWrapper` wraps an `AbstractEnv` instance to convert multi-vehicle control setups into standard multi-agent Gymnasium interfaces. 

*   **Spaces:** It aggregates individual observation and action spaces into `gym.spaces.Tuple` spaces [highway_env/envs/common/abstract.py:348-350]().
*   **Step Execution:** The wrapper accepts a tuple of actions, distributes them across `self.unwrapped.controlled_vehicles`, and returns a tuple of observations, rewards, terminations, truncations, and info dictionaries [highway_env/envs/common/abstract.py:355-373]().

Sources: [highway_env/envs/common/abstract.py:339-376]()

---

## 7. Finite MDP Conversion Hook

`AbstractEnv` exposes a `to_finite_mdp()` conversion hook that transforms continuous or hybrid environment dynamics into a discrete state-action Markov Decision Process suitable for tabular planning algorithms like Value Iteration [highway_env/envs/common/abstract.py:317-337](). This delegates computation to the `finite_mdp` module, constructing state transition matrices and time-to-collision (TTC) grid abstractions [highway_env/envs/common/finite_mdp.py:1-56]().

### Space and MDP Conversion Architecture

```mermaid
graph LR
    subgraph CodeSpace ["Code Entity Space"]
        AE["AbstractEnv"] --> DS["AbstractEnv.define_spaces"]
        DS --> OT["ObservationType"]
        DS --> AT["ActionType"]
        AE --> FM["AbstractEnv.to_finite_mdp"]
        FM --> FMP["finite_mdp.finite_mdp"]
    end
```

Sources: [highway_env/envs/common/abstract.py:317-337](), [highway_env/envs/common/finite_mdp.py:1-56]()

---

# Page: Road Network and Lane Geometry

# Road Network and Lane Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/road/lane.py](highway_env/road/lane.py)
- [highway_env/road/road.py](highway_env/road/road.py)
- [highway_env/road/spline.py](highway_env/road/spline.py)
- [highway_env/vehicle/kinematics.py](highway_env/vehicle/kinematics.py)
- [tests/road/test_neighbour_vehicles.py](tests/road/test_neighbour_vehicles.py)

</details>



This page documents the spatial and topological representation of environments in `highway-env`. The core subsystems include the directed graph representation of road topologies (`RoadNetwork`), parametric lane geometry classes (`AbstractLane` and its subclasses), Frenet coordinate transformations (`LinearSpline2D`), and the simulation container (`Road`) which handles vehicle containment, neighbourhood queries (including connected-lane lookups), and collision mechanics.

---

## 1. Road Network and Routing

The topology of an environment is managed by the `RoadNetwork` class [highway_env/road/road.py:21-22](). It stores lanes as directed edges within a nested dictionary graph structure (`self.graph`), where the keys are origin nodes (`_from`) and destination nodes (`_to`), mapping to a list of `AbstractLane` instances [highway_env/road/road.py:22-25]().

### Graph Representation and Indices
*   **`LaneIndex`**: A type alias defined as a tuple `tuple[str, str, int]`, representing `(origin_node, destination_node, lane_id)` [highway_env/road/road.py:17]().
*   **`Route`**: A list of `LaneIndex` objects specifying a planned path through the network [highway_env/road/road.py:18]().
*   **`add_lane(_from, _to, lane)`**: Adds a directed lane edge between two nodes [highway_env/road/road.py:28-40]().
*   **`add_lane_bidirectional(_from, _to, lane)`**: Adds lanes allowing travel in both directions and registers the reversed index [highway_env/road/road.py:42-50]().

### Pathfinding and Navigation
Navigation methods allow vehicles to traverse the network dynamically:
*   **`get_lane(index)`**: Retrieves the `AbstractLane` corresponding to a given `LaneIndex` [highway_env/road/road.py:51-63]().
*   **`get_closest_lane_index(position, heading)`**: Iterates over all network lanes to find the closest lane based on a weighted distance metric [highway_env/road/road.py:65-81]().
*   **`next_lane(current_index, route, position, ...)`**: Determines the next lane index when finishing the current lane, adhering to a planned `Route` if provided, or picking the closest connecting lane [highway_env/road/road.py:83-146]().
*   **`bfs_paths(start, goal)`**: Computes all possible routes between two graph nodes via a breadth-first search generator [highway_env/road/road.py:169-182]().

**Road Network Entity Relationship**
```mermaid
graph TD
    subgraph "highway_env/road/road.py"
        RN["RoadNetwork"] -->|holds| Graph["graph: dict[str, dict[str, list[AbstractLane]]]"]
        Graph -->|node key| From["_from: str"]
        Graph -->|node key| To["_to: str"]
        Graph -->|edge list| LaneList["list[AbstractLane]"]
        
        RN -->|lookup| GL["get_lane(index: LaneIndex)"]
        RN -->|search| BFS["bfs_paths(start, goal)"]
        RN -->|navigation| NL["next_lane(current_index, route, ...)"]
        RN -->|spatial mapping| GCLI["get_closest_lane_index(position, heading)"]
    end

    subgraph "highway_env/road/lane.py"
        AL["AbstractLane"]
    end

    LaneList --> AL
```
Sources: [highway_env/road/road.py:21-182](), [highway_env/road/lane.py:13-80]()

---

## 2. Lane Geometry and AbstractLane

All lane implementations inherit from the abstract base class `AbstractLane` [highway_env/road/lane.py:13](). Lanes define a central reference curve and provide local coordinate mapping between Cartesian world space `(x, y)` and Frenet coordinates `(longitudinal, lateral)`.

### Frenet Transforms and Methods
*   **`position(longitudinal, lateral)`**: Converts local lane coordinates `(s, r)` into world coordinates `(x, y)` [highway_env/road/lane.py:24-31]().
*   **`local_coordinates(position)`**: Converts a world `[x, y]` position into longitudinal distance $s$ and lateral displacement $r$ [highway_env/road/lane.py:35-42]().
*   **`heading_at(longitudinal)`**: Returns the tangent angle of the lane centerline at coordinate $s$ [highway_env/road/lane.py:45-52]().
*   **`width_at(longitudinal)`**: Returns the width of the lane at coordinate $s$ [highway_env/road/lane.py:55-62]().
*   **`on_lane(position, ...)`**: Checks whether a world position falls within the lateral and longitudinal bounds of the lane [highway_env/road/lane.py:82-104]().

### Subclasses and Splines
The environment implements several concrete lane geometries and curve wrappers:

| Class | Module | Description | Key Parameters |
| :--- | :--- | :--- | :--- |
| `StraightLane` | `highway_env/road/lane.py` | Linear segment between `start` and `end` vectors. | `start`, `end`, `width`, `line_types`, `forbidden`, `speed_limit`, `priority` [highway_env/road/lane.py:161-197]() |
| `CircularLane` | `highway_env/road/lane.py` | Circular arc defined by a center point, radius, and phase angles. | `center`, `radius`, `start_phase`, `end_phase`, `clockwise`, `width`, `line_types` |
| `SineLane` | `highway_env/road/lane.py` | Straight lane with a sinusoidal lateral offset profile. | `start`, `end`, `amplitude`, `angular_frequency`, `phase`, `width` |
| `PolyLane` | `highway_env/road/lane.py` | Complex smooth curve parameterized by a `LinearSpline2D`. | `spline`, `width`, `line_types`, `forbidden`, `speed_limit` |
| `LinearSpline2D` | `highway_env/road/spline.py` | Piece-wise linear curve fitted to 2D points with built-in Frenet conversions. | `points` [highway_env/road/spline.py:36-62]() |

### LineType Enum
Lane boundary properties are specified using the `LineType` integer enum [highway_env/road/lane.py:152-159]():
*   `LineType.NONE` (0): No boundary markings.
*   `LineType.STRIPED` (1): Broken line allowing lane changes.
*   `LineType.CONTINUOUS` (2): Solid line.
*   `LineType.CONTINUOUS_LINE` (3): Heavy solid barrier line.

Sources: [highway_env/road/lane.py:13-197](), [highway_env/road/spline.py:36-105]()

---

## 3. The Road Container and Neighbourhood Detection

The `Road` container acts as the central simulation world, holding the `RoadNetwork`, active `Vehicle` instances, and static `RoadObject` landmarks [highway_env/road/road.py:192-205]().

### Vehicle Management and Neighbourhoods
The `Road` class provides spatial query functions to find surrounding traffic:
*   **`close_vehicles_to(vehicle, distance)`**: Returns all vehicles within a specified radius of a target vehicle [highway_env/road/road.py:240-253]().
*   **`neighbour_vehicles(vehicle, lane_index)`**: Identifies the leading (`v_front`) and following (`v_rear`) vehicles relative to a target vehicle on a given lane [highway_env/road/road.py:255-275]().
*   **Connected-Lane Detection**: When `neighbour_vehicles_connected_lanes` is enabled, the neighbour search extends across connected lane segments in the road network graph (addressing multi-segment tracking) [tests/road/test_neighbour_vehicles.py:31-33]().

### Collision Handling
The road container is responsible for detecting interactions and physical collisions among its objects:
*   Vehicle bounding boxes are checked against other vehicles and obstacles during simulation steps.
*   When a collision occurs, vehicle states are updated (`crashed = True`), and impact impulses are applied [highway_env/vehicle/kinematics.py:149-152]().

**Vehicle Neighbourhood and Connected-Lane Search Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Query["Find Leading and Following Traffic across Road Segments"]
    end

    subgraph "Code Entity Space: highway_env/road/road.py"
        RV["Road.neighbour_vehicles(vehicle, lane_index)"] --> CheckConnected{"road.neighbour_vehicles_connected_lanes"}
        CheckConnected -->|False| SameSeg["Search vehicles on current lane_index only"]
        CheckConnected -->|True| GraphWalk["Traverse connected edges via RoadNetwork graph"]
        GraphWalk --> ExtSearch["Project longitudinal coordinates across segments"]
    end

    subgraph "Verification Test Space: tests/road/test_neighbour_vehicles.py"
        Test["TestSameSegmentNeighbours & TestConnectedLaneNeighbours"] --> RV
    end

    NL_Query --> RV
```
Sources: [highway_env/road/road.py:192-275](), [tests/road/test_neighbour_vehicles.py:1-209]()

---

# Page: Vehicle Models and Dynamics

# Vehicle Models and Dynamics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/common/action.py](highway_env/envs/common/action.py)
- [highway_env/envs/common/finite_mdp.py](highway_env/envs/common/finite_mdp.py)
- [highway_env/road/lane.py](highway_env/road/lane.py)
- [highway_env/road/road.py](highway_env/road/road.py)
- [highway_env/vehicle/dynamics.py](highway_env/vehicle/dynamics.py)
- [highway_env/vehicle/kinematics.py](highway_env/vehicle/kinematics.py)
- [highway_env/vehicle/objects.py](highway_env/vehicle/objects.py)

</details>



This section details the physical representation of vehicles within `highway-env`. The library employs a hierarchical approach to modeling, ranging from basic rectangular objects to complex dynamical systems using Runge-Kutta integration and Linear Parameter-Varying (LPV) representations.

## Vehicle Class Hierarchy

The vehicle models are built upon a base abstraction of road-situated objects, progressing in complexity to support different simulation requirements (e.g., kinematic vs. dynamic).

### Inheritance and Structure
The following diagram illustrates the relationship between the core classes responsible for vehicle state and movement.

**Vehicle Model Entity Relationship**
```mermaid
graph TD
    subgraph "highway_env.vehicle.objects"
        [RoadObject] --> [Landmark]
        [RoadObject] --> [Obstacle]
    end

    subgraph "highway_env.vehicle.kinematics"
        [RoadObject] --> [Vehicle]
    end

    subgraph "highway_env.vehicle.dynamics"
        [Vehicle] --> [BicycleVehicle]
    end

    [RoadObject] -- "uses" --> [Road]
    [Vehicle] -- "updates" --> [LaneIndex]
    [BicycleVehicle] -- "integrates via" --> [rk4]
```
Sources: [highway_env/vehicle/objects.py:19-251](), [highway_env/vehicle/kinematics.py:14-186](), [highway_env/vehicle/dynamics.py:32-152]()

---

## RoadObject: The Base Interface

Every entity physically present on the road inherits from `RoadObject`. It defines the spatial footprint and basic collision properties.

*   **Geometry**: Objects are represented as rectangles with a defined `LENGTH` and `WIDTH` [highway_env/vehicle/objects.py:26-27]().
*   **Collision Flags**:
    *   `collidable`: Determines if the object participates in collision checks [highway_env/vehicle/objects.py:57]().
    *   `solid`: If true, collisions result in a `crashed` state. If false (e.g., `Landmark`), the object is merely `hit` [highway_env/vehicle/objects.py:60-64]().
*   **Collision Detection**: Uses a two-stage process. A fast spherical pre-check is performed first, followed by an accurate Separating Axis Theorem (SAT) rectangular check via `utils.are_polygons_intersecting` [highway_env/vehicle/objects.py:125-141]().

Sources: [highway_env/vehicle/objects.py:19-141]()

---

## Vehicle: Kinematic Bicycle Model

The `Vehicle` class implements a modified kinematic bicycle model. This is the default model for most environments, providing a balance between realism and computational efficiency.

### State Variables and Propagation
The state is defined by position $(x, y)$, heading $\psi$, and speed $v$. The model assumes the vehicle is controlled by acceleration $a$ and steering angle $\delta_f$ [highway_env/vehicle/kinematics.py:132-156]().

The state update in `step(dt)` follows:
1.  **Slip Angle ($\beta$)**: Calculated as $\beta = \arctan(\frac{1}{2}\tan(\delta_f))$ [highway_env/vehicle/kinematics.py:144]().
2.  **Position**: Updated using the velocity vector rotated by $(\psi + \beta)$ [highway_env/vehicle/kinematics.py:145-148]().
3.  **Heading**: Updated as $\dot{\psi} = \frac{v \sin(\beta)}{L/2}$ [highway_env/vehicle/kinematics.py:153]().
4.  **Speed**: Updated linearly by acceleration [highway_env/vehicle/kinematics.py:154]().

### Crash Handling
When a collision is detected (`self.impact is not None`), the vehicle's position is adjusted by the impact vector, and the `crashed` flag is set [highway_env/vehicle/objects.py:107-119](), [highway_env/vehicle/kinematics.py:149-152](). Once crashed, actions are overridden: steering is centered, and maximum braking is applied until the vehicle stops [highway_env/vehicle/kinematics.py:158-160]().

Sources: [highway_env/vehicle/kinematics.py:13-178]()

---

## BicycleVehicle: Dynamic Model

The `BicycleVehicle` class implements a high-fidelity dynamic bicycle model that accounts for tire friction, mass, and slip angles. This model is typically used in environments where dynamical behavior is requested (e.g. via `dynamical=True` in `ContinuousAction`) [highway_env/envs/common/action.py:109]().

### Dynamics Implementation
Unlike the kinematic model, `BicycleVehicle` tracks `lateral_speed` and `yaw_rate` [highway_env/vehicle/dynamics.py:52-53]().

| Variable | Description | Source |
| :--- | :--- | :--- |
| `MASS` | Vehicle mass (default 1kg scaled) | [highway_env/vehicle/dynamics.py:39]() |
| `INERTIA_Z` | Moment of inertia around the vertical axis | [highway_env/vehicle/dynamics.py:42]() |
| `FRICTION_FRONT` / `FRICTION_REAR` | Tire cornering stiffnesses | [highway_env/vehicle/dynamics.py:43-44]() |
| `rk4` | 4th-order Runge-Kutta integration | [highway_env/vehicle/dynamics.py:13-29]() |

The `derivative_func` calculates the state derivative based on tire forces $F_{yf}$ and $F_{yr}$, which are functions of the slip angles at the front and rear wheels [highway_env/vehicle/dynamics.py:74-111]().

### LPV Representation
The class provides a Linear Parameter-Varying (LPV) structure for control purposes. The lateral dynamics are expressed via `lateral_lpv_structure` and `lateral_lpv_dynamics` where the system matrices $A_0, \Phi, B$ satisfy $\dot{x} = (A_0 + \theta^T \Phi)x + Bu$ with state $x = [\text{lateral\_speed}, \text{yaw\_rate}]^T$ [highway_env/vehicle/dynamics.py:163-190](). This representation allows for the use of robust controllers that account for varying longitudinal speeds.

Sources: [highway_env/vehicle/dynamics.py:32-212]()

---

## Trajectory Prediction

Vehicles can predict their future positions over a time horizon, which is essential for planning and observation types like `TTC` (Time-To-Collision).

**Prediction Data Flow**
```mermaid
sequenceDiagram
    participant V as Vehicle Instance
    participant P as predict_trajectory_constant_speed
    participant S as step(dt)
    
    V->>P: Call with array of times
    Note over P: Create deepcopy of self
    loop For each time interval
        P->>S: Simulate physics for dt
        S-->>P: Update position/heading
        P->>P: Store predicted state
    end
    P-->>V: Return lists of (positions, headings)
```

The `prediction_type` attribute determines the assumption made about future actions:
*   `zero_steering`: Future steering is assumed to be 0 [highway_env/vehicle/kinematics.py:184-185]().
*   `constant_steering`: Future steering is assumed to match the current `action["steering"]` [highway_env/vehicle/kinematics.py:186]().

Sources: [highway_env/vehicle/kinematics.py:181-200]()

---

## State Updates and Lane Tracking

After every simulation step, vehicles update their relationship to the road network via `on_state_update()`.

1.  **Closest Lane**: The vehicle queries the `RoadNetwork` to find the lane index $(from\_node, to\_node, lane\_id)$ closest to its current world position [highway_env/vehicle/kinematics.py:172-176]().
2.  **Frenet Coordinates**: The `RoadNetwork` and lanes convert the world position $(x, y)$ into local lane coordinates $(longitudinal, lateral)$ to determine lane conformance and distances [highway_env/road/lane.py:35-42](), [highway_env/road/road.py:65-81]().
3.  **History**: If `record_history` is enabled, a copy of the current state is appended to a `deque` for rendering trajectory trails [highway_env/vehicle/kinematics.py:177-179]().

Sources: [highway_env/vehicle/kinematics.py:172-180](), [highway_env/road/road.py:65-81](), [highway_env/road/lane.py:35-42]()

---

# Page: Vehicle Behaviors and Traffic Models

# Vehicle Behaviors and Traffic Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/road/regulation.py](highway_env/road/regulation.py)
- [highway_env/vehicle/behavior.py](highway_env/vehicle/behavior.py)
- [highway_env/vehicle/controller.py](highway_env/vehicle/controller.py)
- [tests/vehicle/test_behavior.py](tests/vehicle/test_behavior.py)

</details>



This page details the behavioral layer of the `highway-env` simulation. While the kinematics layer handles how vehicles move physically, the behavior layer defines the decision-making logic of traffic participants. This includes longitudinal acceleration models (IDM), lateral lane-change heuristics (MOBIL), and various control abstractions used by both background traffic and RL agents.

## Overview of Behavioral Hierarchy

The behavioral models are built upon the `ControlledVehicle` class [highway_env/vehicle/controller.py:12-18](), which provides low-level PID control for following lanes and maintaining speeds. Higher-level models like `IDMVehicle` [highway_env/vehicle/behavior.py:12-18]() use these controllers to execute complex traffic maneuvers.

### Behavioral Mapping
The following diagram illustrates how natural language driving behaviors map to specific code entities and their primary control functions.

**Diagram: Behavior to Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CruiseControl"]
        B["KeepSafeDistance"]
        C["Overtaking"]
        D["Yielding"]
    end

    subgraph "CodeEntitySpace"
        E["ControlledVehicle"]
        F["IDMVehicle"]
        G["MOBILModel"]
        H["MDPVehicle"]
    end

    A -->|"speed_control()"| E
    B -->|"acceleration()"| F
    C -->|"change_lane_policy()"| G
    D -->|"act('SLOWER')"| H

    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-dasharray:5 5
```
**Sources:** [highway_env/vehicle/controller.py:12-18](), [highway_env/vehicle/behavior.py:12-18]()

---

## ControlledVehicle: Low-Level Control

The `ControlledVehicle` class [highway_env/vehicle/controller.py:12-18]() implements two primary proportional controllers to bridge the gap between high-level decisions and low-level actuators (steering and acceleration).

### Lateral Control: `steering_control`
The lateral controller follows a cascaded architecture to keep the vehicle centered in a `target_lane_index` [highway_env/vehicle/controller.py:145-156]():
1. **Lateral Position Control**: Computes a lateral speed command based on the distance from the lane center using `KP_LATERAL` [highway_env/vehicle/controller.py:163]().
2. **Heading Reference**: Converts lateral speed into a target heading bounded by $\pm \pi/4$ [highway_env/vehicle/controller.py:165-170]().
3. **Heading Control**: Computes a heading rate command using `KP_HEADING` [highway_env/vehicle/controller.py:172-174]().
4. **Steering Output**: Converts the heading rate into a final steering angle using the kinematic bicycle model geometry, clipped to `MAX_STEERING_ANGLE` [highway_env/vehicle/controller.py:176-187]().

### Longitudinal Control: `speed_control`
A proportional controller used to reach and maintain a `target_speed` based on `TAU_ACC` and `KP_A` [highway_env/vehicle/controller.py:24-31]().

**Sources:** [highway_env/vehicle/controller.py:12-198]()

---

## IDMVehicle and MOBIL

The `IDMVehicle` [highway_env/vehicle/behavior.py:12-18]() is the default model for background traffic. It combines the **Intelligent Driver Model (IDM)** for longitudinal safety and the **Minimizing Overall Braking Induced by Lane-changes (MOBIL)** model for lateral decisions.

### Intelligent Driver Model (IDM)
The IDM computes acceleration based on the gap to the `front_vehicle` and `rear_vehicle`. It balances the desire to reach a target speed with the need to maintain a safe `DISTANCE_WANTED` and `TIME_WANTED` [highway_env/vehicle/behavior.py:150-190]().

| Parameter | Symbol | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `ACC_MAX` | $a_{max}$ | 6.0 $m/s^2$ | Maximum acceleration [highway_env/vehicle/behavior.py:21-22]() |
| `COMFORT_ACC_MAX` | $a$ | 3.0 $m/s^2$ | Desired maximum acceleration [highway_env/vehicle/behavior.py:24-25]() |
| `COMFORT_ACC_MIN` | $b$ | -5.0 $m/s^2$ | Desired maximum deceleration [highway_env/vehicle/behavior.py:27-28]() |
| `DISTANCE_WANTED` | $s_0$ | 5.0 + Length | Desired jam distance to the front vehicle [highway_env/vehicle/behavior.py:30-31]() |
| `TIME_WANTED` | $T$ | 1.5 $s$ | Desired time gap to the front vehicle [highway_env/vehicle/behavior.py:33-34]() |
| `DELTA` | $\delta$ | 4.0 | Exponent of the velocity term [highway_env/vehicle/behavior.py:36-37]() |

### MOBIL Lane-Change Model
The `change_lane_policy()` method evaluates lane-change decisions. A lane change is initiated if:
1. **Safety Criterion**: The new follower in the target lane does not experience excessive braking exceeding `LANE_CHANGE_MAX_BRAKING_IMPOSED` [highway_env/vehicle/behavior.py:45]().
2. **Incentive Criterion**: The ego-vehicle gains acceleration, or global traffic flow improves (weighted by `POLITENESS`) [highway_env/vehicle/behavior.py:43-44]().

**Sources:** [highway_env/vehicle/behavior.py:12-237]()

---

## Specialized Vehicle Variants

The environment provides several specialized classes for different simulation and control needs:

### MDPVehicle
Used primarily for RL agents with discrete action spaces or planning frameworks. It maps discrete commands (such as `"LANE_LEFT"`, `"LANE_RIGHT"`, `"FASTER"`, `"SLOWER"`, `"IDLE"`) to changes in `target_lane_index` and `target_speed`.

### LinearVehicle
A vehicle model where acceleration and steering are parameterized as linear functions of features (e.g., distance to front vehicle, speed differences). This is used for parameter estimation, interval uncertainty analysis, and linear regression models [highway_env/vehicle/behavior.py:330]().

### Aggressive and Defensive Variants
Subclasses of `IDMVehicle` configured with distinct behavioral parameters:
* **DefensiveVehicle**: Features a higher `TIME_WANTED` gap and lower politeness, resulting in cautious acceleration and spacing.
* **AggressiveVehicle**: Features a lower `TIME_WANTED` gap and higher acceleration limits (`ACC_MAX`, `COMFORT_ACC_MAX`), encouraging tighter following and frequent overtaking maneuvers.

**Sources:** [highway_env/vehicle/behavior.py:330-400](), [highway_env/vehicle/controller.py:12-134]()

---

## Traffic Rules and Regulated Road Integration

To handle complex topologies like intersections, `RegulatedRoad` [highway_env/road/regulation.py:12-16]() enforces traffic rules by evaluating potential conflicts using constant speed trajectory predictions (`is_conflict_possible`) and priority rules (`respect_priorities`) [highway_env/road/regulation.py:73-111](). Yielding vehicles are temporarily assigned a target speed of zero (`target_speed = 0`) and a yielding color [highway_env/road/regulation.py:67-70]().

**Sources:** [highway_env/road/regulation.py:12-111]()

---

# Page: Observations and Actions

# Observations and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/common/action.py](highway_env/envs/common/action.py)
- [highway_env/envs/common/finite_mdp.py](highway_env/envs/common/finite_mdp.py)
- [highway_env/envs/common/observation.py](highway_env/envs/common/observation.py)
- [highway_env/vehicle/objects.py](highway_env/vehicle/objects.py)
- [tests/envs/test_observations.py](tests/envs/test_observations.py)

</details>



This section provides an overview of the pluggable observation and action systems in `highway-env`. These systems are designed to be modular, allowing users to swap the representation of the environment state and the vehicle control interface without modifying the underlying physics or road logic.

The behavior of these systems is governed by the `config` dictionary passed to the environment, which uses factory patterns to instantiate specific subclasses of `ObservationType` and `ActionType`.

### Pluggable Architecture

The environment interacts with the simulation through abstract interfaces. This decoupling ensures that a policy can be trained on high-level kinematic features and then tested on low-level occupancy grids or even raw pixels by simply changing the configuration.

#### System Overview: Observation and Action Flow
The following diagram illustrates how the `AbstractEnv` utilizes the `observation_type` and `action_type` objects to bridge the gap between the `Road` simulation and the RL Agent.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph ["AbstractEnv Space"]
        [AbstractEnv] --> ["observation_type: ObservationType"]
        [AbstractEnv] --> ["action_type: ActionType"]
    end

    subgraph ["Observation Logic"]
        ["observation_type: ObservationType"] -- "queries" --> [Road]
        ["observation_type: ObservationType"] -- "tracks" --> [Vehicle]
        [ObservationType] -- "subclasses" --> [KinematicObservation]
        [ObservationType] -- "subclasses" --> [GrayscaleObservation]
    end

    subgraph ["Action Logic"]
        ["action_type: ActionType"] -- "commands" --> [Vehicle]
        [ActionType] -- "subclasses" --> [ContinuousAction]
        [ActionType] -- "subclasses" --> [DiscreteAction]
    end

    [Road] -- "contains" --> [Vehicle]
```
Sources: [highway_env/envs/common/observation.py:31-56](), [highway_env/envs/common/action.py:23-71]()

---

### Observation Systems

The observation system is responsible for transforming the internal state of the `Road` and its `Vehicle` objects into a format compatible with Gymnasium `spaces`. Every observation class inherits from `ObservationType` [highway_env/envs/common/observation.py:31]().

Key features of the observation system include:
*   **Observer Vehicle**: Observations are typically relative to an `observer_vehicle`. By default, this is the first controlled vehicle in the environment [highway_env/envs/common/observation.py:44-55]().
*   **Normalization and Clipping**: Many observations support automatic scaling of features like position and velocity [highway_env/envs/common/observation.py:176-177]().
*   **Coordinate Frames**: Observations can be configured to use absolute coordinates or coordinates relative to the ego-vehicle [highway_env/envs/common/observation.py:174]().

**Common Observation Types:**
| Class | Description |
| :--- | :--- |
| `KinematicObservation` | A matrix of nearby vehicles and features ($x, y, v_x, v_y$, etc.) [highway_env/envs/common/observation.py:163](). |
| `GrayscaleObservation` | Raw pixel output from the simulator viewer, stacked to capture temporal dynamics [highway_env/envs/common/observation.py:58](). |
| `OccupancyGridObservation` | A 2D grid representing the presence of vehicles around the ego-agent. |
| `TimeToCollisionObservation` | A grid representing the time-to-collision for different lane/speed combinations [highway_env/envs/common/observation.py:123](). |

For a full reference of all available observations and their configuration parameters, see **[Observation Types](#3.1)**.

Sources: [highway_env/envs/common/observation.py:31-188]()

---

### Action Systems

The action system defines how the RL agent's output is translated into vehicle control signals. This is managed by subclasses of `ActionType` [highway_env/envs/common/action.py:23]().

The system supports several levels of abstraction:
1.  **Low-Level Continuous Control**: Direct control over acceleration and steering angle via `ContinuousAction` [highway_env/envs/common/action.py:73]().
2.  **Low-Level Discrete Control**: Quantized versions of acceleration and steering via `DiscreteAction` [highway_env/envs/common/action.py:165]().
3.  **High-Level Meta-Actions**: Discrete commands that rely on `MDPVehicle` to handle the underlying steering and throttle loops [highway_env/vehicle/controller.py:12]().

**Action Implementation Mapping**
```mermaid
graph LR
    subgraph ["RL Agent Output"]
        [Discrete_Action]
        [Continuous_Action]
    end

    subgraph ["ActionType Entities"]
        [Discrete_Action] --> [DiscreteAction]
        [Continuous_Action] --> [ContinuousAction]
    end

    subgraph ["Vehicle Actuation"]
        [ContinuousAction] -- "direct control" --> [BicycleVehicle]
        [ContinuousAction] -- "direct control" --> [Vehicle]
    end
```
Sources: [highway_env/envs/common/action.py:73-195](), [highway_env/vehicle/controller.py:12](), [highway_env/vehicle/dynamics.py]()

**Key Configurations:**
*   **Dynamical vs. Kinematic**: The `dynamical` flag in `ContinuousAction` determines if the environment uses a `BicycleVehicle` (with tire slip and friction) or a standard `Vehicle` (kinematic bicycle model) [highway_env/envs/common/action.py:96]().
*   **Action Scaling**: The `utils.lmap` function is used to map the agent's $[-1, 1]$ output to physical ranges like `ACCELERATION_RANGE` [highway_env/envs/common/action.py:146]().

For details on action space quantization, meta-action logic, and multi-agent action handling, see **[Action Types](#3.2)**.

Sources: [highway_env/envs/common/action.py:23-195]()

---

### Finite MDP Conversion

The observation and action infrastructure also bridges into classical planning via `highway_env/envs/common/finite_mdp.py`, which computes Time-To-Collision (TTC) grids and converts the environment into a state/transition/reward matrix representation suitable for Value Iteration and finite MDP solvers [highway_env/envs/common/finite_mdp.py:17-102]().

For a detailed walkthrough of TTC grid computation, transition models, and `to_finite_mdp()` integration, see **[Finite MDP Conversion](#3.3)**.

Sources: [highway_env/envs/common/finite_mdp.py:17-102]()

---

### Configuration via the Config Dict

Both systems are instantiated via factory methods based on the environment's `config`. A typical configuration might look like this:

```python
config = {
    "observation": {
        "type": "Kinematic",
        "vehicles_count": 5,
        "features": ["presence", "x", "y", "vx", "vy"],
        "normalize": True
    },
    "action": {
        "type": "DiscreteMetaAction",
        "target_speeds": [0, 10, 20, 30]
    }
}
```
Sources: [highway_env/envs/common/observation.py:31-188](), [highway_env/envs/common/action.py:23-195]()

---

# Page: Observation Types

# Observation Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/intersection.md](docs/environments/intersection.md)
- [docs/make_your_own.md](docs/make_your_own.md)
- [docs/multi_agent.md](docs/multi_agent.md)
- [docs/observations/index.md](docs/observations/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [highway_env/envs/common/observation.py](highway_env/envs/common/observation.py)
- [tests/envs/test_observations.py](tests/envs/test_observations.py)

</details>



## Purpose and Scope

This page serves as a comprehensive technical reference for all `ObservationType` subclasses and the observation factory pattern in `highway-env`. Observations define how the simulation state—including road topology, the ego-vehicle, surrounding traffic, and goals—is transformed into numerical tensors or dictionaries suitable for reinforcement learning agents via Gymnasium interfaces.

Sources: [highway_env/envs/common/observation.py:31-57](), [docs/observations/index.md:5-41]()

---

## Observation Architecture and Factory Pattern

All observation types inherit from the base `ObservationType` class [highway_env/envs/common/observation.py:31-57](), which defines two core abstract methods: `space()` to return the Gymnasium `spaces.Space`, and `observe()` to extract and format the observation tensor or structure during environment steps and resets. 

Environments instantiate these types dynamically using `observation_factory` based on the configuration dictionary supplied under `config["observation"]`.

### Natural Language to Code Entity Space: Observation Factory Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Config Type String"]
        N2["Kinematics Observation"]
        N3["Occupancy Grid"]
        N4["Grayscale Render"]
        N5["Multi-Agent Tuple"]
    end

    subgraph "Code Entity Space"
        C1["highway_env.envs.common.observation.observation_factory"]
        C2["highway_env.envs.common.observation.KinematicObservation"]
        C3["highway_env.envs.common.observation.OccupancyGridObservation"]
        C4["highway_env.envs.common.observation.GrayscaleObservation"]
        C5["highway_env.envs.common.observation.MultiAgentObservation"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4
    N5 --> C5

    C1 -- "instantiates" --> C2
    C1 -- "instantiates" --> C3
    C1 -- "instantiates" --> C4
    C1 -- "instantiates" --> C5
```
Sources: [highway_env/envs/common/observation.py:31-57](), [docs/observations/index.md:38-41]()

---

## Kinematic Observation

`KinematicObservation` generates a $V \times F$ feature matrix representing the ego-vehicle and $V-1$ nearby vehicles, where $F$ is the count of selected features [docs/observations/index.md:45-47]().

*   **Vehicle Ordering**: The ego-vehicle is always located at index 0 [docs/observations/index.md:57-59](). Neighboring vehicles are ordered by distance or shuffled according to the `order` parameter [highway_env/envs/common/observation.py:175-176]().
*   **Normalization & Clipping**: If `normalize` is enabled, feature values are scaled using configured bounds in `features_range` [highway_env/envs/common/observation.py:173-176]().
*   **Coordinates**: When `absolute` is `false`, positions and velocities are relative to the ego-vehicle (except for the ego-vehicle row itself, which retains absolute coordinates) [docs/observations/index.md:72-74]().
*   **Presence Flag**: A binary presence indicator ($0$ or $1$) handles padding when fewer than `vehicles_count` vehicles are present in the vicinity [docs/observations/index.md:83-88]().

Sources: [highway_env/envs/common/observation.py:163-188](), [docs/observations/index.md:43-105]()

---

## Occupancy Grid Observation

`OccupancyGridObservation` discretizes the spatial area surrounding the ego-vehicle into a multi-layered grid of dimensions $W \times H \times F$ [docs/observations/index.md:187-191]().

*   **Grid Definition**: Configured via `grid_size` (spatial boundaries in meters) and `grid_step` (resolution per cell) [docs/observations/index.md:29-30]().
*   **Feature Layers**: Each spatial bin accumulates feature values (such as vehicle presence, relative velocities, and road markings) corresponding to the vehicles occupying that coordinate cell [docs/observations/index.md:187-193]().

Sources: [highway_env/envs/common/observation.py:465-480](), [docs/observations/index.md:185-195](), [tests/envs/test_observations.py:37-52]()

---

## Lidar and Lane Lidar Observations

`LidarObservation` and `LaneLidarObservation` perform directional ray-casting around the vehicle to model sensor inputs.

*   **LidarObservation**: Casts rays across a $360^\circ$ span, intersecting bounding boxes of nearby vehicles and environment obstacles to compute distance profiles [highway_env/envs/common/observation.py:644-715]().
*   **LaneLidarObservation**: Focuses specifically on lane geometries, barriers, and road boundaries within structured lane networks.

Sources: [highway_env/envs/common/observation.py:644-750](), [tests/envs/test_observations.py:10-22]()

---

## Grayscale Observation

`GrayscaleObservation` captures rendered frames directly from the simulation viewer and formats them for visual RL models [highway_env/envs/common/observation.py:58-64]().

*   **Frame Stacking**: Maintains a rolling buffer of size `stack_size` along the channel axis to capture temporal dynamics, matching the standard Atari DQN observation format [highway_env/envs/common/observation.py:76-90]().
*   **Offscreen Rendering**: Instantiates an internal `EnvViewer` with `offscreen_rendering=True` to render frames without GUI overhead [highway_env/envs/common/observation.py:93-104]().
*   **Color Conversion**: Converts raw RGB frames into grayscale arrays using configurable linear weights [highway_env/envs/common/observation.py:81-120]().

Sources: [highway_env/envs/common/observation.py:58-121](), [docs/observations/index.md:136-169]()

---

## Specialized Observations

*   **TimeToCollisionObservation**: Computes a time-to-collision grid (`compute_ttc_grid`) across speed and lane slices relative to the observer vehicle [highway_env/envs/common/observation.py:123-160]().
*   **KinematicsGoalObservation**: Designed for goal-conditioned tasks like `ParkingEnv`, returning a dictionary containing `observation`, `achieved_goal`, and `desired_goal` to support Hindsight Experience Replay (HER) [highway_env/envs/common/observation.py:764-775](), [docs/quickstart.md:141-167]().
*   **ExitObservation & NavigationObservation**: Provide navigation metrics, distance to exits, and route-following guidance features for complex road layouts.
*   **RelativeGoalObservation**: Encodes relative displacement vectors towards intermediate or final destination coordinates.
*   **AttributesObservation**: Extracts raw scalar attributes and configuration states from the ego-vehicle or environment.

Sources: [highway_env/envs/common/observation.py:123-160](), [highway_env/envs/common/observation.py:764-830](), [docs/quickstart.md:141-167]()

---

## Tuple, Dict, and Multi-Agent Observations

When handling multi-agent settings or heterogeneous observation spaces, composite observation wrappers aggregate multiple sub-observations:

*   **TupleObservation**: Packs multiple `ObservationType` instances into a Gymnasium `spaces.Tuple`.
*   **DictObservation**: Returns a `dict` mapping custom string keys to distinct observation spaces [tests/envs/test_observations.py:14-20]().
*   **MultiAgentObservation**: Automatically maps individual observations for each controlled vehicle into a tuple or list structure, enabling decentralized multi-agent reinforcement learning algorithms [docs/multi_agent.md:69-97]().

Sources: [highway_env/envs/common/observation.py:881-915](), [docs/multi_agent.md:69-97](), [tests/envs/test_observations.py:10-35]()

---

## Data Flow: From Simulation State to Agent Input

### Natural Language to Code Entity Space: Observation Pipeline

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["Road Simulation State"]
        NL2["Ray Casting & Bounding Boxes"]
        NL3["Normalization & Stacking"]
    end

    subgraph "Code Entity Space"
        CE1["highway_env.road.road.Road"]
        CE2["highway_env.envs.common.observation.ObservationType.observe()"]
        CE3["highway_env.envs.common.observation.GrayscaleObservation._render_to_grayscale()"]
        CE4["gymnasium.spaces.Box"]
    end

    NL1 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
```
Sources: [highway_env/envs/common/observation.py:31-120](), [highway_env/road/road.py:1-50]()

---

# Page: Action Types

# Action Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/actions/index.md](docs/actions/index.md)
- [highway_env/envs/common/action.py](highway_env/envs/common/action.py)
- [highway_env/envs/common/finite_mdp.py](highway_env/envs/common/finite_mdp.py)
- [highway_env/vehicle/objects.py](highway_env/vehicle/objects.py)

</details>



The action subsystem in `highway-env` defines the interface between the reinforcement learning agent and the vehicle's actuators. Every environment has a default action type, which can be overridden via the `action` field in the environment configuration dictionary [highway_env/envs/common/action.py:12-24]().

---

## Action Architecture and Factory

The action framework is built around the `ActionType` abstract base class [highway_env/envs/common/action.py:23-71](). Subclasses define the Gymnasium action space via `space()`, track the vehicle being controlled via `controlled_vehicle`, and execute commands through `act(action)` [highway_env/envs/common/action.py:30-59]().

Actions are instantiated dynamically using an action factory pattern during environment setup, parsing the `action` configuration dictionary to select the appropriate `ActionType` implementation.

### System Mapping: Action Subsystems to Code Entities

The following diagram bridges the high-level conceptual action types to their exact implementation classes and factory functions in the codebase.

**Action Type Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Continuous Throttle/Steering"]
        B["Quantized Grid Actions"]
        C["High-Level Lane/Speed Choices"]
        D["Multi-Vehicle Control"]
    end

    subgraph "Code Entity Space (highway_env.envs.common.action)"
        E["ContinuousAction"]
        F["DiscreteAction"]
        G["DiscreteMetaAction"]
        H["MultiAgentAction"]
        I["action_factory()"]
    end

    subgraph "Vehicle Execution Layer (highway_env.vehicle)"
        J["Vehicle.act()"]
        K["BicycleVehicle.act()"]
        L["MDPVehicle.act()"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    I --> E
    I --> F
    I --> G
    I --> H
    E --> J
    E --> K
    F --> E
    G --> L
```
Sources: [highway_env/envs/common/action.py:23-200](), [highway_env/envs/common/action.py:348]()

---

## Continuous Action

The `ContinuousAction` class provides a continuous `Box` space for low-level control of acceleration and/or steering angle [highway_env/envs/common/action.py:73-80]().

*   **Space**: Defined as `spaces.Box(-1.0, 1.0, shape=(size,), dtype=np.float32)` [highway_env/envs/common/action.py:129-130]().
*   **Scaling**: Input actions in $[-1, 1]$ are linearly mapped to physical actuator ranges using `utils.lmap` [highway_env/envs/common/action.py:146-157]().
*   **Ranges**:
    *   `acceleration_range`: Default $[-5, 5.0]$ $m/s^2$ [highway_env/envs/common/action.py:82-83]().
    *   `steering_range`: Default $[-\pi/4, \pi/4]$ rad [highway_env/envs/common/action.py:85-86]().
*   **Dynamical vs Kinematic Flag**: The `dynamical` boolean flag determines whether the action maps to a kinematic model (`Vehicle`) or a dynamic model taking friction and slip into account (`BicycleVehicle`) [highway_env/envs/common/action.py:109](), [highway_env/envs/common/action.py:133-134]().
*   **Configuration Flags**: Controlled via `longitudinal` (throttle) and `lateral` (steering) parameters [highway_env/envs/common/action.py:107-108]().

Sources: [highway_env/envs/common/action.py:73-164]()

---

## Discrete Action

`DiscreteAction` inherits from `ContinuousAction` and provides a uniform discretization of the continuous action space [highway_env/envs/common/action.py:165-177]().

*   **Quantization**: Configured via `actions_per_axis`. For a 2D space with `actions_per_axis=3`, the resulting space has $3^2 = 9$ discrete action indices [highway_env/envs/common/action.py:187-192]().
*   **Mapping**: Maps discrete action integers back to underlying continuous box values before dispatching to the vehicle [highway_env/envs/common/action.py:193-196]().

Sources: [highway_env/envs/common/action.py:165-198]()

---

## Discrete Meta-Action and Available Actions

The `DiscreteMetaAction` class wraps high-level driving decisions around `MDPVehicle`, using internal PID controllers to track target speeds and lanes automatically [docs/actions/index.md:63-68]().

### Available Actions and Filtering
The complete set of discrete meta-actions is defined in `ACTIONS_ALL`:
*   `0`: `LANE_LEFT`
*   `1`: `IDLE`
*   `2`: `LANE_RIGHT`
*   `3`: `FASTER`
*   `4`: `SLOWER`

[docs/actions/index.md:82-89]()

Not all actions are valid at all times (e.g., attempting `LANE_LEFT` when already in the leftmost lane). The `get_available_actions()` method filters invalid indices based on road topology, defaulting unavailable action selections to `IDLE` [docs/actions/index.md:91-93]().

### Meta-Action Data Flow

**Meta-Action Execution and Filtering**
```mermaid
sequenceDiagram
    participant Agent
    participant DMA as DiscreteMetaAction
    participant V as MDPVehicle
    participant C as PIDControllers

    Agent->>DMA: act(action_index)
    DMA->>DMA: get_available_actions() & filter
    DMA->>V: act(meta_action_label)
    V->>V: update target_lane_index / target_speed
    V->>C: compute longitudinal/lateral control commands
    C->>V: apply actuators
```
Sources: [docs/actions/index.md:63-99](), [highway_env/vehicle/controller.py:1-50]()

---

## Multi-Agent Action

The `MultiAgentAction` class coordinates action execution for multiple ego-vehicles simultaneously within a multi-agent environment setup [highway_env/envs/common/action.py:348]().

*   **Space**: Aggregates individual action spaces into a `gymnasium.spaces.Tuple` [highway_env/envs/common/action.py:348]().
*   **Execution**: Dispatches sub-actions from the tuple to the respective vehicle action handlers [highway_env/envs/common/action.py:348]().

Sources: [highway_env/envs/common/action.py:348]()

---

## Summary of Action Configurations

| Configuration Key | Type | Description |
| :--- | :--- | :--- |
| `type` | `str` | Action class identifier (e.g., `"ContinuousAction"`, `"DiscreteMetaAction"`) |
| `longitudinal` | `bool` | Enable or disable acceleration/speed control |
| `lateral` | `bool` | Enable or disable steering/lane-change control |
| `dynamical` | `bool` | Toggle between kinematic (`Vehicle`) and dynamic (`BicycleVehicle`) models |
| `acceleration_range` | `tuple` | Acceleration limits in $m/s^2$ |
| `steering_range` | `tuple` | Steering angle limits in radians |
| `actions_per_axis` | `int` | Discretization level per control dimension for `DiscreteAction` |

Sources: [highway_env/envs/common/action.py:88-128](), [highway_env/envs/common/action.py:166-187]()

---

# Page: Finite MDP Conversion

# Finite Origin and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [highway_env/envs/common/action.py](highway_env/envs/common/action.py)
- [highway_env/envs/common/finite_mdp.py](highway_env/envs/common/finite_mdp.py)
- [highway_env/vehicle/objects.py](highway_env/vehicle/objects.py)
- [tests/envs/test_finite_mdp.py](tests/envs/test_finite_mdp.py)

</details>



This section covers `highway_env/envs/common/finite_mdp.py` [highway_env/envs/common/finite_mdp.py:1-203](), detailing the conversion of continuous driving environments into discrete, finite Markov Decision Processes (MDPs) via Time-To-Collision (TTC) grid representations. This conversion enables exact dynamic programming and planning algorithms such as Value Iteration.

Sources: [highway_env/envs/common/finite_mdp.py:1-203]()

## TTC Grid Computation and MDP Construction

The `finite_mdp` function transforms an `AbstractEnv` instance into a `DeterministicMDP` container by evaluating a 3D occupancy grid of time-to-collision values across quantized speeds, lanes, and time horizons [highway_env/envs/common/finite_mdp.py:17-101]().

### Core Functions

| Function / Class | Role | File Reference |
| :--- | :--- | :--- |
| `finite_mdp()` | Main builder constructing transition matrices, reward vectors, and terminal states. | [highway_env/envs/common/finite_mdp.py:17-101]() |
| `compute_ttc_grid()` | Computes the 3D collision risk tensor (`SPEED x LANES x TIME`) for observed traffic. | [highway_env/envs/common/finite_mdp.py:104-163]() |
| `transition_model()` | Defines deterministic state transitions within the grid tensor given discrete maneuver choices. | [highway_env/envs/common/finite_mdp.py:166-183]() |
| `DeterministicMDP` | External container housing `transition`, `reward`, and `terminal` arrays. | [highway_env/envs/common/finite_mdp.py:93-97]() |

Sources: [highway_env/envs/common/finite_mdp.py:17-101](), [highway_env/envs/common/finite_mdp.py:104-163](), [highway_env/envs/common/finite_mdp.py:166-183]()

### Pipeline: Natural Language to Code Entities

Title: "MDP Construction Pipeline"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Env["SimulationState"]
        Rules["DrivingGoals"]
        Actions["DiscreteManeuvers"]
    end

    subgraph "Code_Entity_Space"
        AE["AbstractEnv"]
        TTC["compute_ttc_grid"]
        TM["transition_model"]
        RM["state_reward_calculation"]
        DMDP["DeterministicMDP"]
    end

    AE -- "vehicle_and_road" --> TTC
    TTC -- "grid_tensor_V_L_T" --> TM
    TTC -- "grid_tensor_V_L_T" --> RM
    TM -- "transition_matrix" --> DMDP
    RM -- "reward_matrix" --> DMDP
    Actions -- "lane_change_reward" --> RM
```
Sources: [highway_env/envs/common/finite_mdp.py:17-101](), [highway_env/envs/common/finite_mdp.py:104-163]()

## State, Transition, and Reward Matrix Construction

### State Representation
The discrete state is represented as a flattened multi-index derived from the coordinate tuple `(speed_index, lane_index, time_step)` [highway_env/envs/common/finite_mdp.py:48-49]().
- **Initial State**: Defined by the ego-vehicle's current speed index and lane index at time step `0` [highway_env/envs/common/finite_mdp.py:48-49]().
- **Terminal States**: Marked true where collision risk is `1` or where the prediction reaches the end of the horizon [highway_env/envs/common/finite_mdp.py:86-90]().

### Transition Logic
The transition function `transition_model` computes successor states under constant speed and lane assumptions [highway_env/envs/common/finite_mdp.py:166-183](). Actions alter lane or speed indices while advancing the time quantization index.

### Reward Function
Rewards are synthesized from configuration parameters:
1. **Collision Penalty**: Multiplied by grid collision probabilities [highway_env/envs/common/finite_mdp.py:64]().
2. **Lane and Speed Rewards**: Encourages higher speeds and right-lane preferences [highway_env/envs/common/finite_mdp.py:65-68]().
3. **Action Costs**: Penalties for lane-changing maneuvers [highway_env/envs/common/finite_mdp.py:72-78]().

Sources: [highway_env/envs/common/finite_mdp.py:48-90](), [highway_env/envs/common/finite_mdp.py:166-183]()

## The `to_finite_mdp()` Interface and Planning Architecture

Environments inheriting from `AbstractEnv` expose the `to_finite_mdp()` interface, allowing direct hooks into formal planning solvers.

Title: "Planning Architecture"
```mermaid
graph LR
    subgraph "Agent_Logic"
        MCTS["MCTS"]
        VI["ValueIteration"]
    end

    subgraph "Environment_Interface"
        STEP["AbstractEnv.step"]
        MDP["AbstractEnv.to_finite_mdp"]
    end

    MCTS -- "simulates" --> STEP
    VI -- "solves" --> MDP
```
Sources: [highway_env/envs/common/finite_mdp.py:17-101](), [highway_env/envs/common/abstract.py]()

## Test Coverage

The finite MDP conversion is validated via `tests/envs/test_finite_mdp.py`, which exercises grid boundary clipping, transition consistency, and collision detection [tests/envs/test_finite_mdp.py:1-59]().

| Test Case | Target Function | Purpose | File Reference |
| :--- | :--- | :--- | :--- |
| `test_clip_position_clips_to_grid_bounds` | `clip_position` | Verifies index clamping to grid shape limits. | [tests/envs/test_finite_mdp.py:13-18]() |
| `test_transition_model_via_fromfunction` | `transition_model` | Validates successor state evaluation across discrete actions. | [tests/envs/test_finite_mdp.py:20-32]() |
| `test_compute_ttc_grid_on_highway_env` | `compute_ttc_grid` | Asserts correct tensor dimensions on `highway-v0`. | [tests/envs/test_finite_mdp.py:34-46]() |
| `test_compute_ttc_grid_predicts_collision` | `compute_ttc_grid` | Checks that impending vehicle proximities yield positive collision values. | [tests/envs/test_finite_mdp.py:49-59]() |

Sources: [tests/envs/test_finite_mdp.py:1-59]()

---

# Page: Environments In Depth

# Environments In Depth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/exit.md](docs/environments/exit.md)
- [docs/environments/index.md](docs/environments/index.md)
- [docs/environments/lane_keeping.md](docs/environments/lane_keeping.md)
- [docs/environments/two_way.md](docs/environments/two_way.md)
- [docs/environments/u_turn.md](docs/environments/u_turn.md)
- [highway_env/envs/highway_env.py](highway_env/envs/highway_env.py)
- [highway_env/envs/merge_env.py](highway_env/envs/merge_env.py)

</details>



This page provides a technical overview of the environment implementations in `highway-env`. All environments inherit from a common base and follow standardized patterns for road generation, vehicle spawning, and reward computation.

## Core Environment Patterns

Every environment in this repository extends `AbstractEnv` [highway_env/envs/common/abstract.py:13-14](). They typically override a set of private methods to define the specific task logic:

| Method | Role | Example Implementation |
| :--- | :--- | :--- |
| `_reset` | Orchestrates the environment setup. | [highway_env/envs/highway_env.py:55-58]() |
| `_make_road` / `_create_road` | Constructs the `RoadNetwork` and `Road` container. | [highway_env/envs/merge_env.py:90-159]() |
| `_make_vehicles` / `_create_vehicles` | Populates the road with ego and traffic vehicles. | [highway_env/envs/highway_env.py:72-99]() |
| `_reward` | Computes the scalar reward for the current step. | [highway_env/envs/highway_env.py:100-120]() |
| `_is_terminated` | Defines terminal conditions (e.g., collisions). | [highway_env/envs/highway_env.py:141-147]() |

### Environment Logic Flow
The following diagram illustrates how `AbstractEnv` triggers the specific implementations within a concrete environment class (using `HighwayEnv` as the reference).

**Diagram: Simulation Lifecycle to Concrete Implementation**
```mermaid
graph TD
    subgraph AbstractEnv
        RESET["reset()"]
        STEP["step(action)"]
        SIM["_simulate()"]
    end

    subgraph HighwayEnv
        M_ROAD["_create_road()"]
        M_VEH["_create_vehicles()"]
        REW["_reward(action)"]
        TERM["_is_terminated()"]
    end

    RESET --> M_ROAD
    M_ROAD --> M_VEH
    STEP --> REW
    STEP --> TERM
    STEP --> SIM
```
Sources: [highway_env/envs/highway_env.py:17-148](), [highway_env/envs/common/abstract.py:13-14]()

---

## Environment Groups

The environments are categorized based on their road topology and task objectives.

### Highway and Longitudinal Tasks
These environments focus on high-speed driving, lane changes, and overtaking. 
*   **HighwayEnv**: A multi-lane straight road where the agent is rewarded for speed and staying in the right-most lane [highway_env/envs/highway_env.py:17-50]().
*   **MergeEnv**: Adds a `SineLane` based access ramp where the agent must negotiate merging with traffic [highway_env/envs/merge_env.py:15-38]().
*   **TwoWayEnv**: Features oncoming traffic on a two-lane road, requiring risk management during overtaking [docs/environments/two_way.md:7-10]().
*   **LaneKeepingEnv**: A control-centric task using `BicycleVehicle` dynamics on a winding `SineLane` [docs/environments/lane_keeping.md:7-10]().

For details, see [Highway, Merge, Two-Way, and Lane-Keeping Environments](#4.1).

Sources: [highway_env/envs/highway_env.py:17-50](), [highway_env/envs/merge_env.py:15-38](), [docs/environments/two_way.md:7-10](), [docs/environments/lane_keeping.md:7-10]()

### Intersections and Topology
These environments use complex graph-based road networks and traffic regulation.
*   **IntersectionEnv**: A 4-way intersection using `RegulatedRoad` to manage right-of-way and yielding [docs/environments/index.md:29]().
*   **RoundaboutEnv**: Uses `CircularLane` segments to form a continuous loop with multiple entries and exits [docs/environments/index.md:27]().

For details, see [Intersection and Roundabout Environments](#4.2).

Sources: [docs/environments/index.md:27-29]()

### Goal-Conditioned Tasks
*   **ParkingEnv**: Implements the `GoalEnv` interface, providing `achieved_goal` and `desired_goal` in the observation for Hindsight Experience Replay (HER) compatibility [docs/environments/index.md:28]().

For details, see [Parking Environment](#4.3).

Sources: [docs/environments/index.md:28]()

### Specialized Maneuvers
*   **RacetrackEnv**: A continuous control task on a closed-loop track with `OccupancyGrid` observations [docs/environments/index.md:30]().
*   **ExitEnv**: A highway variant where the agent must navigate to a specific exit ramp [docs/environments/exit.md:7-10]().
*   **UTurnEnv**: A task requiring a 180-degree turn across traffic lanes [docs/environments/u_turn.md:7-10]().

For details, see [Racetrack, Exit, and U-Turn Environments](#4.4).

Sources: [docs/environments/index.md:30](), [docs/environments/exit.md:7-10](), [docs/environments/u_turn.md:7-10]()

---

## Technical Mapping: Config to Road Objects

The environments bridge high-level configurations to specific geometric entities. The diagram below maps how environment configuration keys materialize as `Road` and `Lane` objects.

**Diagram: Config to Road Entity Mapping**
```mermaid
classDiagram
    class HighwayEnv {
        +default_config()
        +_create_road()
        +_create_vehicles()
    }
    class RoadNetwork {
        +straight_road_network()
        +add_lane()
    }
    class StraightLane {
        +LineType line_types
        +float width
    }
    class CircularLane {
        +float radius
        +float start_phase
    }

    HighwayEnv ..> RoadNetwork : "populates"
    RoadNetwork *-- StraightLane : "used in Highway/Merge"
    RoadNetwork *-- CircularLane : "used in Roundabout/Exit"
```
Sources: [highway_env/envs/highway_env.py:25-70](), [highway_env/envs/merge_env.py:90-150]()

### Reward Components Comparison
Most environments use a weighted sum of rewards defined in their `default_config`.

| Environment | Primary Reward Components | File Reference |
| :--- | :--- | :--- |
| `HighwayEnv` | `collision_reward`, `right_lane_reward`, `high_speed_reward` | [highway_env/envs/highway_env.py:41-47]() |
| `MergeEnv` | `collision_reward`, `high_speed_reward`, `merging_speed_reward` (altruistic) | [highway_env/envs/merge_env.py:30-35]() |
| `ParkingEnv` | Weighted p-norm of state difference to goal | [docs/environments/index.md:28]() |
| `IntersectionEnv`| `collision_reward`, `high_speed_reward`, `arrived_reward` | [docs/environments/index.md:29]() |
| `LaneKeepingEnv` | Lane centering reward (continuous control) | [docs/environments/lane_keeping.md:7-10]() |

Sources: [highway_env/envs/highway_env.py:41-47](), [highway_env/envs/merge_env.py:30-35](), [docs/environments/index.md:28-29](), [docs/environments/lane_keeping.md:7-10]()

---

# Page: Highway, Merge, Two-Way, and Lane-Keeping Environments

# Highway, Encourage, Two-Way, and Lane-Keeping Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/highway_env.py](highway_env/envs/highway_env.py)
- [highway_env/envs/lane_keeping_env.py](highway_env/envs/lane_keeping_env.py)
- [highway_env/envs/merge_env.py](highway_env/envs/merge_env.py)
- [highway_env/envs/two_way_env.py](highway_env/envs/two_way_env.py)

</details>



This section provides a detailed technical overview of the primary driving environments implemented in `highway-env`. These environments focus on longitudinal and lateral control in structured road networks, ranging from simple multi-lane highways to complex merging scenarios, oncoming traffic management, and low-level bicycle dynamics control.

Sources: `[highway_env/envs/highway_env.py:1-182](), [highway_env/envs/merge_env.py:1-191](), [highway_env/envs/two_way_env.py:1-158](), [highway_env/envs/lane_keeping_env.py:1-185]()`

---

## Highway Environment

The `HighwayEnv` class implements a multi-lane driving task where an ego-vehicle navigates through dense traffic. The primary objectives are maintaining high speed, staying in the rightmost lanes, and avoiding collisions `[highway_env/envs/highway_env.py:17-23]()`.

### Implementation and Road Geometry
The road is generated using `RoadNetwork.straight_road_network()`, which constructs parallel `StraightLane` components `[highway_env/envs/highway_env.py:58-70]()`. By default, the environment initializes with 4 lanes, 50 vehicles, and a duration of 40 seconds `[highway_env/envs/highway_env.py:34-39]()`.

### Reward Structure
The reward is a weighted sum of components normalized to the $[0, 1]$ range when `normalize_reward` is enabled `[highway_env/envs/highway_env.py:100-120]()`:
*   **Collision Reward**: Penalizes crashes (`collision_reward = -1`) `[highway_env/envs/highway_env.py:42]()[highway_env/envs/highway_env.py:135]()`.
*   **Right Lane Reward**: Incentivizes driving in rightmost lanes (`right_lane_reward = 0.1`) `[highway_env/envs/highway_env.py:43]()[highway_env/envs/highway_env.py:136]()`.
*   **High Speed Reward**: Linearly mapped according to `reward_speed_range` (`[20, 30]` m/s by default) `[highway_env/envs/highway_env.py:45-48]()[highway_env/envs/highway_env.py:137]()`.
*   **On-Road Reward**: Acts as a multiplier (`0` or `1`) based on whether the vehicle remains on the road surface `[highway_env/envs/highway_env.py:119]()[highway_env/envs/highway_env.py:138]()`.

### HighwayEnvFast
`HighwayEnvFast` is a subclass optimized for faster reinforcement learning experimentation [highway_env/envs/highway_env.py:154-160](). It reduces computational overhead by:
1.  Lowering `simulation_frequency` to `5` Hz `[highway_env/envs/highway_env.py:168]()`.
.   Decreasing `vehicles_count` to `20` and `lanes_count` to `3` `[highway_env/envs/highway_env.py:169-170]()`.
3.  Disabling collision checks between background (uncontrolled) vehicles, restricting checks exclusively to the ego-vehicle `[highway_env/envs/highway_env.py:177-180]()`.

Sources: `[highway_env/envs/highway_env.py:1-182]()`

---

## Merge Environment

`MergeEnv` simulates a highway access ramp scenario where the ego-vehicle must negotiate space with incoming traffic from a merging ramp `[highway_env/envs/merge_env.py:15-22]()`. Connected-lane variants such as `ConnectedLaneMergeEnv` utilize `ConnectedLaneNeighboursMixin` to expand neighbour detection across connected road segments `[highway_env/envs/merge_env.py:8]()[highway_env/envs/merge_env.py:189-190]()`.

### Road Topology and Geometry
The network combines `StraightLane` and `SineLane` instances to model the merging geometry `[highway_env/envs/merge_env.py:90-159]()`:
*   **Main Highway**: Three sequential sections ("a"->"b", "b"-> "c", "c"->"d") composed of parallel straight lanes `[highway_env/envs/merge_env.py:96-126]()`.
*   **Access Ramp**: A straight segment ("j"->"k"), a smooth curving `SineLane` ("k"->"b"), and a merging lane segment ("b"->"c") `[highway_env/envs/merge_env.py:127-149]()`. An `Obstacle` is placed at the end of the merge ramp `[highway_env/envs/merge_env.py:158]()`.

### Altruistic Reward Function
In addition to standard speed and collision metrics, `MergeEnv` introduces `merging_speed_reward` [highway_env/envs/merge_env.py:34](). This altruistic penalty is proportional to the speed deficit of controlled vehicles on the merging lane (`vehicle.lane_index == ("b", "c", 2)`), encouraging the ego-vehicle to yield or adjust speed to facilitate merging [highway_env/envs/merge_env.py:71-76]().

Sources: `[highway_env/envs/merge_env.py:1-190]()`

---

## Two-Way Environment

`TwoWayEnv` implements a risk-management task where the agent drives on a bidirectional road with oncoming traffic, balancing overtaking progress against safety constraints `[highway_env/envs/two_way_env.py:11-19]()`.

### Configuration and Setup
*   **Observation**: Defaults to `TimeToCollision` with a 5-second horizon `[highway_env/envs/two_way_env.py:27]()`.
*   **Road Layout**: Built using bidirectional `StraightLane` configurations, where lane `("b", "a", 0)` handles oncoming traffic in the opposite direction `[highway_env/envs/two_way_env.py:78-105]()`.
*   **Reward Formulation**: Combines a `high_speed_reward` with a `left_lane_reward` penalizing prolonged occupancy of the opposing traffic lane `[highway_env/envs/two_way_env.py:39-59]()`.

Sources: `[highway_env/envs/two_way_env.py:1-158]()`

---

## Lane-Keeping Environment

`LaneKeepingEnv` focuses on low-level continuous lateral control using advanced vehicle dynamics and complex reference trajectories `[highway_env/envs/lane_keeping_env.py:14-15]()`.

### Technical Architecture
*   **Vehicle Dynamics**: Utilizes the `BicycleVehicle` kinematic/dynamic model supporting steering and slip angle modeling `[highway_env/envs/lane_keeping_env.py:11]()[highway_env/envs/lane_keeping_env.py:140-142]()`.
*   **Controller Integration**: Integrates a Linear Parameter-Varying (`lpv`) controller that steps synchronously with the simulation frequency `[highway_env/envs/lane_keeping_env.py:58-62]()`.
*   **Road Geometry**: Uses winding `SineLane` networks to test tracking performance under curvature changes `[highway_env/envs/lane_keeping_env.py:88-99]()`.
*   **Observation and State**: Exposes raw states, numerical derivatives, and reference states computed via local Frenet coordinate projections (`local_coordinates`) `[highway_env/envs/lane_keeping_env.py:31-34]()[highway_env/envs/lane_keeping_env.py:165-172]()`.

Sources: `[highway_env/envs/lane_keeping_env.py:1-185]()`

---

## System Architecture Diagrams

### Environment Entity Mapping

Title: Environment Logic Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Hwy["Multi-lane Highway"]
        Mrg["Highway Merging"]
        Tway["Oncoming Traffic"]
        Lkeep["Precision Tracking"]
    end

    subgraph "Code Entity Space"
        HE["HighwayEnv"]
        ME["MergeEnv"]
        TWE["TwoWayEnv"]
        LKE["LaneKeepingEnv"]
        HEF["HighwayEnvFast"]
        CLM["ConnectedLaneMergeEnv"]
        
        HE -- "extends" --> HEF
        ME -- "extends" --> CLM
    end

    Hwy --> HE
    Mrg --> ME
    Tway --> TWE
    Lkeep --> LKE

    subgraph "Shared Primitives"
        SL["StraightLane"]
        SN["SineLane"]
        BV["BicycleVehicle"]
        MSR["merging_speed_reward"]
    end

    HE -- "uses" --> SL
    ME -- "uses" --> SN
    ME -- "implements" --> MSR
    LKE -- "uses" --> BV
```
Sources: `[highway_env/envs/highway_env.py:17-182](), [highway_env/envs/merge_env.py:15-190](), [highway_env/envs/two_way_env.py:11-158](), [highway_env/envs/lane_keeping_env.py:14-185]()`

### Reward and Physics Data Flow

Title: Reward Calculation Data Flow
```mermaid
graph LR
    subgraph "Vehicle State"
        Pos["position"]
        Spd["speed"]
        Crsh["crashed"]
    end

    subgraph "Road Geometry"
        LI["lane_index"]
        LC["local_coordinates"]
    end

    subgraph "Reward Logic"
        HSR["high_speed_reward"]
        RLR["right_lane_reward"]
        CR["collision_reward"]
        ASR["merging_speed_reward"]
    end

    Spd --> HSR
    LI --> RLR
    Crsh --> CR
    
    subgraph "Merge Specifics"
        TS["target_speed"]
        TS --> ASR
        Spd --> ASR
    end

    HSR & RLR & CR & ASR --> Final["Total Reward"]
```
Sources: `[highway_env/envs/highway_env.py:100-140](), [highway_env/envs/merge_env.py:40-77](), [highway_env/envs/two_way_env.py:39-59]()`

---

## Environment Comparison Table

| Environment | Default Action Type | Road Geometry | Primary Reward | Key Config Parameter |
| :--- | :--- | :--- | :--- | :--- |
| `HighwayEnv` | `DiscreteMetaAction` | `StraightLane` | Speed + Right Lane | `lanes_count` |
| `MergeEnv` | `DiscreteMetaAction` | `SineLane` + `StraightLane` | Speed + Altruism | `merging_speed_reward` |
| `TwoWayEnv` | `DiscreteMetaAction` | Bidirectional `StraightLane` | Speed - Left Lane | `left_lane_constraint` |
| `LaneKeepingEnv` | `ContinuousAction` | Winding `SineLane` | Lateral Tracking | `steering_range` |

Sources: `[highway_env/envs/highway_env.py:26-53](), [highway_env/envs/merge_env.py:25-38](), [highway_env/envs/two_way_env.py:22-37](), [highway_env/envs/lane_keeping_env.py:25-52]()`

---

# Page: Intersection and Roundabout Environments

# Intersection and Roundabout Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/racetrack.md](docs/environments/racetrack.md)
- [docs/environments/roundabout.md](docs/environments/roundabout.md)
- [highway_env/envs/intersection_env.py](highway_env/envs/intersection_env.py)
- [highway_env/envs/roundabout_env.py](highway_env/envs/roundabout_env.py)

</details>



This section details the environments designed for complex topological navigation, specifically focusing on intersections and circular road networks. These environments utilize specialized road classes and priority logic to simulate urban driving rules.

## Intersection Environment

The `IntersectionEnv` simulates a 4-way intersection where the agent must navigate across or turn while managing traffic with varying degrees of priority.

### Implementation and Road Network
The environment is built upon a `RegulatedRoad` [highway_env/envs/intersection_env.py:8](), which extends the standard `Road` class to enforce traffic rules. The road network is constructed as a directed graph where nodes are identified by a specific naming convention: `(o:outer | i:inner + [r:right, l:left]) + (0:south | 1:west | 2:north | 3:east)` [highway_env/envs/intersection_env.py:151-152]().

The topology includes:
*   **Straight Lanes**: Connecting opposite sides of the intersection.
*   **Circular Lanes**: Used for right and left turns with specific radii [highway_env/envs/intersection_env.py:157-158]().
*   **Priority Levels**: Right-of-way is assigned via lane priority:
    *   **3**: Horizontal straight lanes and right-turns.
    *   **2**: Horizontal left-turns.
    *   **1**: Vertical straight lanes and right-turns.
    *   **0**: Vertical left-turns [highway_env/envs/intersection_env.py:145-149]().

Sources: `[highway_env/envs/intersection_env.py:8-164]()`

### Priority and Yielding Logic
Traffic regulation is handled by `RegulatedRoad.enforce_road_rules()`. This function identifies potential conflicts using trajectory prediction and assigns yielding behavior based on lane priority [highway_env/road/regulation.py:34-63]().

| Feature | Code Entity | Role |
| :--- | :--- | :--- |
| **Conflict Detection** | `is_conflict_possible` | Uses a spherical pre-check followed by a Separating Axis Theorem (SAT) rectangular check [highway_env/road/regulation.py:81-103](). |
| **Priority Resolver** | `respect_priorities` | Compares `lane.priority`. If equal, the vehicle further behind yields [highway_env/road/regulation.py:65-78](). |
| **Yielding State** | `is_yielding` | A vehicle sets `target_speed = 0` when yielding [highway_env/road/regulation.py:60](). |

Title: Regulation and Yielding Data Flow
```mermaid
graph TD
    subgraph "Simulation Loop"
        STEP["AbstractEnv.step()"] --> REG["RegulatedRoad.step()"]
    end

    subgraph "Regulation Logic"
        REG --> FREQ{"steps % REGULATION_FREQUENCY == 0?"}
        FREQ -- "Yes" --> ENFORCE["enforce_road_rules()"]
        ENFORCE --> CONFLICT["is_conflict_possible(v1, v2)"]
        CONFLICT -- "Intersection Found" --> PRIO["respect_priorities(v1, v2)"]
        PRIO --> YIELD["Set yielding_vehicle.target_speed = 0"]
    end

    subgraph "Vehicle Dynamics"
        YIELD --> ACT["ControlledVehicle.act()"]
        ACT --> KIN["Kinematic Bicycle Model"]
    end
```
Sources: `[highway_env/road/regulation.py:28-104]()`, `[highway_env/envs/intersection_env.py:135-140]()`

### Vehicle Spawning Mechanism
Unlike the highway environment which populates the road once, the intersection environment uses a dynamic spawn mechanism in the `step()` function [highway_env/envs/intersection_env.py:135-139]().
1.  **Clearance**: `_clear_vehicles()` removes vehicles that have reached their destination [highway_env/envs/intersection_env.py:138]().
2.  **Probability**: `_spawn_vehicle()` adds new traffic based on the `spawn_probability` config (default 0.6) [highway_env/envs/intersection_env.py:47, 139]().

Sources: `[highway_env/envs/intersection_env.py:46-47]()`, `[highway_env/envs/intersection_env.py:132-140]()`

### Reward Structure
The reward function favors high speed and successful arrival at the destination while penalizing collisions.
*   **Arrived Reward**: Granted when the vehicle reaches its target node via `has_arrived(vehicle)` [highway_env/envs/intersection_env.py:54, 103]().
*   **High Speed Reward**: Scaled within the `reward_speed_range` (default `[7.0, 9.0]` m/s) [highway_env/envs/intersection_env.py:55, 96-98]().

Sources: `[highway_env/envs/intersection_env.py:52-56]()`, `[highway_env/envs/intersection_env.py:79-105]()`

---

## Roundabout Environment

The `RoundaboutEnv` presents a circular topology where the agent must merge into and exit from a roundabout.

### Circular Topology
The environment uses `CircularLane` objects to define the central ring. The network consists of two concentric circles (radii 20m and 24m) [highway_env/envs/roundabout_env.py:79-84]().
*   **Ring Segments**: The circle is divided into segments named by their compass entry/exit points (e.g., `se` for south-east, `nx` for north-exit) [highway_env/envs/roundabout_env.py:78, 88-182]().
*   **Access Roads**: Entry and exit ramps are implemented using a combination of `StraightLane` and `SineLane` to create smooth transitions into the circular flow [highway_env/envs/roundabout_env.py:185-207]().
*   **Environment Versions**: Variants include `roundabout-v0` (same-segment neighbour search), `roundabout-v1` (connected-lane neighbour search enabled by default), `roundabout-generic-v0`, and `roundabout-generic-v1` [docs/environments/roundabout.md:23-30]().

Sources: `[highway_env/envs/roundabout_env.py:77-208]()`, `[docs/environments/roundabout.md:23-30]()`

### Pre-planned Routes
Vehicles in the roundabout environment often follow pre-defined routes. The `other_vehicles_type` (defaulting to `IDMVehicle`) handles longitudinal control, while the agent uses `DiscreteMetaAction` to control speed targets `[0, 8, 16]` m/s [highway_env/envs/roundabout_env.py:29]() [docs/environments/roundabout.md:50, 61]().

Sources: `[highway_env/envs/roundabout_env.py:28-30]()`, `[docs/environments/roundabout.md:50-61]()`

---

## Continuous Intersection Environment

The `ContinuousIntersectionEnv` (and variants like `ContinuousAction` configurations) transitions from discrete meta-actions (`LANE_LEFT`, `IDLE`, etc.) to continuous control of acceleration and steering.

*   **Action Space**: Uses `ContinuousAction` which maps to throttle and steering angle [highway_env/envs/intersection_env.py:37-42]().
*   **Dynamics**: Can be paired with continuous vehicle representations for more realistic lateral dynamics, including slip angles and heading derivatives.

Sources: `[highway_env/envs/intersection_env.py:37-42]()`

---

## Multi-Agent Intersection and Connected-Lane Variants

The `MultiAgentIntersectionEnv` extends the base intersection to control multiple vehicles simultaneously.
*   **Reward Aggregation**: The global reward is the average of individual agent rewards: `sum(self._agent_reward(action, vehicle) for vehicle in self.controlled_vehicles) / len(self.controlled_vehicles)` [highway_env/envs/intersection_env.py:63-66]().
*   **Termination**: The episode ends if *any* controlled vehicle crashes or if *all* controlled vehicles arrive at their destination [highway_env/envs/intersection_env.py:107-112]().
*   **Connected-Lane Variants**: Utilizing `ConnectedLaneNeighboursMixin` [highway_env/envs/intersection_env.py:6](), these variants enable robust neighbour detection across lane transitions in complex junctions.

### Mapping Code Entities to Driving Concepts

Title: Environment Component Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        R["Right of Way"]
        T["Turns / Curves"]
        S["Traffic Flow"]
    end

    subgraph "Code Entity Space"
        R_CODE["lane.priority"]
        T_CODE["CircularLane / SineLane"]
        S_CODE["_spawn_vehicle()"]
        REG_CODE["RegulatedRoad"]
    end

    R --- R_CODE
    T --- T_CODE
    S --- S_CODE
    R_CODE --- REG_CODE
```
Sources: `[highway_env/envs/intersection_env.py:6-160]()`, `[highway_env/road/lane.py:7-9]()`, `[highway_env/road/regulation.py:65-75]()`

Title: Intersection Topology and Priority Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_PRIORITY["Priority Rules / Right-of-Way"]
        NL_TURNS["Turning Paths"]
        NL_DYNAMICS["Multi-Agent Aggregation"]
    end

    subgraph "Code Entity Space"
        CE_PRIORITY["RegulatedRoad.respect_priorities()"]
        CE_TURNS["CircularLane / StraightLane"]
        CE_DYNAMICS["IntersectionEnv._reward()"]
    end

    NL_PRIORITY --> CE_PRIORITY
    NL_TURNS --> CE_TURNS
    NL_DYNAMICS --> CE_DYNAMICS
```
Sources: `[highway_env/envs/intersection_env.py:63-78]()`, `[highway_env/road/regulation.py:65-78]()`, `[highway_env/road/lane.py:7-10]()`

---

# Page: Parking Environment

# Parking Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/common/abstract.py](highway_env/envs/common/abstract.py)
- [highway_env/envs/parking_env.py](highway_env/envs/parking_env.py)

</details>



The **Parking Environment** (`parking-v0`) is a goal-conditioned continuous control task where the ego-vehicle must navigate to a specific parking spot and align itself with a target heading [highway_env/envs/parking_env.py:59-67](). Unlike other environments in `highway-env`, it implements the `GoalEnv` interface, making it natively compatible with Hindsight Experience Replay (HER) [highway_env/envs/parking_env.py:20-36]().

## Overview of GoalEnv Interface

`ParkingEnv` inherits from both `AbstractEnv` and a custom `GoalEnv` class. The `GoalEnv` interface requires the observation space to be a dictionary containing three specific keys:
1.  **`observation`**: The current state of the environment.
2.  **`desired_goal`**: The target state the agent is attempting to reach.
3.  **`achieved_goal`**: The state the agent has currently reached (often a subset of the observation).

This structure allows agents to learn from failures by re-evaluating transitions as if a different goal (the one actually achieved) had been intended [highway_env/envs/parking_env.py:30-36]().

### Data Flow and Goal Observation

The environment uses `KinematicsGoalObservation` to manage these three components. The default features include spatial coordinates, velocities, and heading orientation [highway_env/envs/parking_env.py:89-95]().

| Feature | Description | Scale Factor |
| :--- | :--- | :--- |
| `x`, `y` | Cartesian coordinates | 100 |
| `vx`, `vy` | Velocity components | 5 |
| `cos_h`, `sin_h` | Heading orientation | 1 |

Sources: [highway_env/envs/parking_env.py:89-95](), [highway_env/envs/parking_env.py:72-79]()

## Reward Function

The reward is defined as a **weighted p-norm** (specifically the 0.5-norm of the weighted absolute error) between the `achieved_goal` and the `desired_goal` [highway_env/envs/parking_env.py:228-241]().

### Weighted Reward Components
The `reward_weights` configuration [highway_env/envs/parking_env.py:97]() determines the importance of each state dimension:
*   **Position (x, y):** High weight (1.0, 0.3) to prioritize reaching the spot.
*   **Velocity (vx, vy):** Zero weight (0, 0) by default, as the goal is position-based.
*   **Heading (cos_h, sin_h):** Small weight (0.02, 0.02) to ensure the vehicle aligns with the spot.

### Mathematical Definition
The reward $R$ is calculated in `compute_reward()`:
$R = - \left( \sum_{i} w_i |g_i - a_i| \right)^{0.5}$
Where $w$ are weights, $g$ is the desired goal, and $a$ is the achieved goal [highway_env/envs/parking_env.py:228-241]().

If the vehicle crashes, a `collision_reward` (default -5) is applied [highway_env/envs/parking_env.py:99]().

Sources: [highway_env/envs/parking_env.py:86-113](), [highway_env/envs/parking_env.py:228-241]()

## Road Objects: Obstacles and Landmarks

The environment populates the `Road` with specific `RoadObject` subclasses to define the task:

*   **`Landmark`**: Used to represent the `desired_goal`. It is a non-collidable visual indicator of where the vehicle should park [highway_env/vehicle/objects.py:17]().
*   **`Obstacle`**: If `add_walls` is enabled in the config, `Obstacle` objects are placed around the perimeter of the parking lot to act as collidable boundaries [highway_env/envs/parking_env.py:110]().

### Environment Layout Generation
The parking lot is generated in `_create_road(spots=14)`. It creates two rows of `StraightLane` objects facing each other, representing the parking stalls [highway_env/envs/parking_env.py:141-169]().

Sources: [highway_env/envs/parking_env.py:141-169](), [highway_env/vehicle/objects.py:1-25]()

## Multi-Agent Parking

`MultiAgentParkingEnv` extends the base environment to support multiple controlled vehicles simultaneously.

### Multi-Agent Data Flow
The environment wraps observations and actions using `MultiAgentObservation` and `MultiAgentAction`.

Title: Multi-Agent Parking Data Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        MAPE["MultiAgentParkingEnv"]
        MA_OBS["MultiAgentObservation"]
        MA_ACT["MultiAgentAction"]
        KGO["KinematicsGoalObservation"]
        VEH["Vehicle"]
    end

    subgraph "Logic Flow"
        MAPE -- "contains" --> VEH
        MAPE -- "calls" --> MA_OBS
        MA_OBS -- "aggregates" --> KGO
        KGO -- "extracts from" --> VEH
        MA_ACT -- "dispatches to" --> VEH
    end

    subgraph "Output structure"
        KGO_DATA["{observation, achieved_goal, desired_goal}"]
        MA_OBS_DATA["Tuple(KGO_DATA, ...)"]
    end

    KGO -- "returns" --> KGO_DATA
    MA_OBS -- "returns" --> MA_OBS_DATA
```
Sources: [highway_env/envs/parking_env.py:126-130](), [highway_env/envs/common/observation.py:9-12]()

## Technical Implementation Details

### Kinematics and Observations
The environment uses `PARKING_OBS` to define the internal state representation even when a different observation type (like `GrayscaleObservation`) is used for the agent. This ensures that reward and success logic always have access to kinematic data [highway_env/envs/parking_env.py:72-79]().

Title: ParkingEnv Implementation Architecture
```mermaid
graph DT
    subgraph "ParkingEnv (Leaf Class)"
        DEF_CFG["default_config()"]
        RESET["_reset()"]
        REWARD["compute_reward()"]
        INFO["_info()"]
    end

    subgraph "Infrastructure"
        ROAD["Road / RoadNetwork"]
        GOAL_ENV["GoalEnv (Interface)"]
        ABS_ENV["AbstractEnv (Base)"]
    end

    subgraph "Objects"
        LMARK["Landmark (Goal)"]
        OBST["Obstacle (Walls)"]
        V_KIN["Vehicle (Kinematic Bicycle)"]
    end

    ABS_ENV <|-- ParkingEnv
    GOAL_ENV <|-- ParkingEnv
    ParkingEnv --> ROAD
    ROAD --> LMARK
    ROAD --> OBST
    ROAD --> V_KIN
    ParkingEnv -- "calculates" --> REWARD
```
Sources: [highway_env/envs/parking_env.py:59-246]()

### Key Functions
*   **`_is_success(achieved, desired)`**: Returns `True` if the weighted p-norm distance is below the `success_goal_reward` threshold [highway_env/envs/parking_env.py:243-246]().
*   **`_create_vehicles()`**: Randomly places the ego-vehicle in one spot and the target `Landmark` in another, ensuring they do not overlap [highway_env/envs/parking_env.py:176-213]().

Sources: [highway_env/envs/parking_env.py:59-246]()

---

# Page: Racetrack, Exit, and U-Turn Environments

# Racetrack, Exit, and U-Turn Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/racetrack.md](docs/environments/racetrack.md)
- [docs/environments/roundabout.md](docs/environments/roundabout.md)
- [highway_env/envs/exit_env.py](highway_env/envs/exit_env.py)
- [highway_env/envs/racetrack_env.py](highway_env/envs/racetrack_env.py)
- [highway_env/envs/u_turn_env.py](highway_env/envs/u_turn_env.py)

</details>



This page covers specialized environments designed for continuous control, complex maneuvers, and risk analysis. These environments extend the core `AbstractEnv` or `HighwayEnv` to support closed-loop topologies (`RacetrackEnv`), high-speed merging and exiting (`ExitEnv`), and safety-critical overtaking (`UTurnEnv`).

---

## 1. Racetrack Environment

The `RacetrackEnv` is a continuous control task where the agent must follow a closed-loop track while avoiding collisions with other vehicles [highway_env/envs/racetrack_env.py:15-24](). It features a complex road network composed of `StraightLane` and `CircularLane` segments [highway_env/envs/racetrack_env.py:97-211]().

### Configuration and Dynamics
By default, the environment uses an `OccupancyGrid` observation type with `"presence"` and `"on_road"` features [highway_env/envs/racetrack_env.py:34-41](). The action space is configured as `ContinuousAction` for lateral control while maintaining target speeds [highway_env/envs/racetrack_env.py:42-47]().

### Reward Function
The reward is a weighted sum of lane centering, action magnitude, and collision penalties, scaled by whether the vehicle is on the road [highway_env/envs/racetrack_env.py:66-73]().

| Reward Component | Formula / Logic | Source |
| :--- | :--- | :--- |
| **Lane Centering** | $1 / (1 + \text{lane\_centering\_cost} \times \text{lateral}^2)$ | [highway_env/envs/racetrack_env.py:75-79]() |
| **Action Reward** | $-\| \text{action} \|$ | [highway_env/envs/racetrack_env.py:80]() |
| **Collision** | Boolean `vehicle.crashed` | [highway_env/envs/racetrack_env.py:81]() |
| **On Road** | Boolean `vehicle.on_road` multiplier | [highway_env/envs/racetrack_env.py:72,82]() |

### Racetrack Variants
As documented in `docs/environments/racetrack.md`, several variants exist depending on map size and neighbour detection:
*   `racetrack-v0` / `racetrack-v1`: Standard track with same-segment or connected-lane neighbour searches [docs/environments/racetrack.md:29-30]().
*   `racetrack-large-v0` / `racetrack-large-v1`: Large three-lane map variants [docs/environments/racetrack.md:31-32]().
*   `racetrack-oval-v0` / `racetrack-oval-v1`: Simplified oval map variants [docs/environments/racetrack.md:33-34]().

### Racetrack Architecture
The following diagram illustrates the relationship between the environment class, the road network generation, and the reward calculation.

**Racetrack System Entity Map**
```mermaid
graph TD
    subgraph "Environment_Layer"
        RE["RacetrackEnv"] --> DC["default_config"]
        RE --> RW["_reward"]
        RE --> MR["_make_road"]
    end

    subgraph "Road_Network_Space"
        MR --> RN["RoadNetwork"]
        RN --> SL["StraightLane"]
        RN --> CL["CircularLane"]
    end

    subgraph "Reward_Computation"
        RW --> RWS["_rewards"]
        RWS --> LC["lane_centering_cost"]
        RWS --> OR["vehicle.on_road"]
    end

    RE --> OG["OccupancyGridObservation"]
    RE --> CA["ContinuousAction"]
```
Sources: [highway_env/envs/racetrack_env.py:15-95](), [highway_env/envs/racetrack_env.py:97-150]()

---

## 2. Exit Environment

The `ExitEnv` simulates a highway exit maneuver. It extends `HighwayEnv` and modifies the road network to include a branching `CircularLane` that leads to an exit node [highway_env/envs/exit_env.py:15-16, 89-98]().

### Success Criteria
The environment tracks success via the `_is_success()` method, which checks if the vehicle has reached specific lane indices or target locations associated with the exit ramp [highway_env/envs/exit_env.py:51-54, 180-185]().

### Road Construction
The road is structured into distinct sequential sections:
1.  **Entry Segment**: Straight road from node `"0"` to `"1"` [highway_env/envs/exit_env.py:56-64]().
2.  **Branching Segment**: Straight road from node `"1"` to `"2"` with an expanded lane count [highway_env/envs/exit_env.py:65-71]().
3.  **Terminal Segment**: Straight road from `"2"` to `"3"` continuing the main highway [highway_env/envs/exit_env.py:72-78]().
4.  **Exit Ramp**: A `CircularLane` branching from node `"2"` to `"exit"` [highway_env/envs/exit_env.py:89-98]().

Sources: [highway_env/envs/exit_env.py:15-107](), [highway_env/envs/exit_env.py:145-185]()

---

## 3. U-Turn Environment

The `UTurnEnv` focuses on risk analysis during overtaking and U-turn maneuvers, balancing high-speed progress with safety when encountering blocking vehicles [highway_env/envs/u_turn_env.py:12-16]().

### Road Topology
The road consists of two sets of straight lanes in opposite directions connected by a 180-degree `CircularLane` arc [highway_env/envs/u_turn_env.py:84-167]().
1.  **Lower Starting Lanes (`a` to `b`)**: Initial straight road section [highway_env/envs/u_turn_env.py:137-167]().
2.  **Circular Arc (`b` to `c`)**: Counter-clockwise circular U-turn lanes [highway_env/envs/u_turn_env.py:112-132]().
3.  **Upper Return Lanes (`c` to `d`)**: Return lanes after completing the turn [highway_env/envs/u_turn_env.py:92-110]().

### Observation and Reward
*   **Observation Type**: Uses `TimeToCollision` with a configurable horizon (default 16) for risk assessment [highway_env/envs/u_turn_env.py:24]().
*   **Reward Logic**: Incentivizes high speed, maintaining the leftmost lane for overtaking, and avoiding collisions [highway_env/envs/u_turn_env.py:39-72]().

### Risk Analysis Interaction
Traffic is populated strategically to test safety limits during the U-turn maneuver [highway_env/envs/u_turn_env.py:179-195]().

**U-Turn Environment Data Flow**
```mermaid
graph LR
    subgraph "State_Generation"
        RN["RoadNetwork"] --> TC["TimeToCollisionObservation"]
        V["Vehicles"] --> TC
    end

    subgraph "Decision_Loop"
        TC --> AG["Agent_Policy"]
        AG --> MV["MDPVehicle"]
    end

    subgraph "Physics_and_Constraints"
        MV --> VP["vehicle.position"]
        VP --> RW["_reward"]
        RN --> LI["lane_index"]
        LI --> RW
    end
```
Sources: [highway_env/envs/u_turn_env.py:12-73](), [highway_env/envs/u_turn_env.py:84-178]()

---

# Page: Rendering and Visualization

# Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/common/graphics.py](highway_env/envs/common/graphics.py)
- [highway_env/road/graphics.py](highway_env/road/graphics.py)
- [highway_env/vehicle/graphics.py](highway_env/vehicle/graphics.py)

</details>



This wiki page covers the `pygame`-based rendering pipeline, coordinate transformations, and traffic regulation visualization in `highway-env`. It acts as a high-level overview of the graphics subsystem, connecting environment simulation states to visual outputs.

For deep technical dives into specific modules, see the child pages:
- **[EnvViewer and WorldSurface](#5.1)**
- **[RegulatedRoad and Traffic Rules](#5.2)**

## System Overview

The visualization architecture separates the simulation state from its graphical representation. Key components include a high-level viewer that manages the display loop, a specialized surface for coordinate transformations, and a set of graphics classes that handle the drawing logic for specific entities.

### Visualization Architecture

The following diagram illustrates the relationship between simulation entities and their corresponding code entities in the rendering pipeline.

**Rendering Entity Mapping**
```mermaid
graph TD
    subgraph "Simulation Space"
        AbstractEnv["AbstractEnv"]
        Road["Road"]
        Vehicle["Vehicle"]
        Obs["ObservationType"]
    end

    subgraph "Rendering Space"
        EnvViewer["EnvViewer"]
        WorldSurface["WorldSurface"]
        RoadGraphics["RoadGraphics"]
        VehicleGraphics["VehicleGraphics"]
        ObservationGraphics["ObservationGraphics"]
    end

    AbstractEnv -->|"manages"| EnvViewer
    EnvViewer -->|"owns"| WorldSurface
    Road -->|"drawn by"| RoadGraphics
    Vehicle -->|"drawn by"| VehicleGraphics
    Obs -->|"drawn by"| ObservationGraphics
    RoadGraphics -.->|"uses"| WorldSurface
    VehicleGraphics -.->|"uses"| WorldSurface
```
Sources: [highway_env/envs/common/graphics.py:30-72](), [highway_env/road/graphics.py:21-40](), [highway_env/vehicle/graphics.py:20-39]()

---

## 5.1 EnvViewer and WorldSurface

The `EnvViewer` class in `highway_env/envs/common/graphics.py` acts as the central coordinator for the rendering process [highway_env/envs/common/graphics.py:30-31](). It initializes `pygame`, manages window/offscreen surfaces, handles event forwarding [highway_env/envs/common/graphics.py:124-132](), and runs the main display loop [highway_env/envs/common/graphics.py:133-178](). 

The `WorldSurface` class extends `pygame.Surface` to implement local coordinate mapping between meters and pixels [highway_env/road/graphics.py:21-22](). It provides scaling factors, camera tracking via `move_display_window_to()` [highway_env/road/graphics.py:83-94](), and visibility checks [highway_env/road/graphics.py:70-81](). Rendering helpers such as `LaneGraphics`, `VehicleGraphics` (including `blit_rotate()`), and `ObservationGraphics` draw lanes, rotated vehicle bounding boxes, tires, and sensors onto these surfaces [highway_env/road/graphics.py:127-149](), [highway_env/vehicle/graphics.py:31-182]().

For detailed coverage of offscreen rendering, trajectory overlay, and user controls, see [EnvViewer and WorldSurface](#5.1).

Sources: [highway_env/envs/common/graphics.py:30-179](), [highway_env/road/graphics.py:21-112](), [highway_env/vehicle/graphics.py:20-182]()

---

## 5.2 RegulatedRoad and Traffic Rules

In intersection and regulated environments, traffic rules and right-of-way dynamics are managed by `RegulatedRoad` and associated regulation logic. The visualization system interacts with these components to render traffic states, such as yielding indicators and priority conflicts.

For detailed breakdowns of conflict detection, collision checking via SAT, yielding states, and regulation frequencies, see [RegulatedRoad and Traffic Rules](#5.2).

Sources: [highway_env/envs/common/graphics.py:133-178]()

---

## Rendering Pipeline Flow

During each call to `env.render()`, operations execute in a precise sequence to update the display window or capture frames offscreen:

**Sequence of Rendering Operations**
```mermaid
sequenceDiagram
    participant E as AbstractEnv
    participant V as EnvViewer
    participant S as WorldSurface
    participant RG as RoadGraphics
    participant VG as VehicleGraphics

    E->>V: display()
    V->>S: move_display_window_to(position)
    V->>RG: display(road, surface)
    RG->>S: pos2pix() transforms
    V->>VG: display_traffic(road, surface)
    VG->>S: blit_rotate(vehicle_surface, angle)
    V->>S: pygame.display.flip()
```
Sources: [highway_env/envs/common/graphics.py:133-178](), [highway_env/road/graphics.py:51-59](), [highway_env/vehicle/graphics.py:149-182]()

## Coordinate Systems

| System | Units | Origin | Description |
| :--- | :--- | :--- | :--- |
| **World Space** | Meters (m) | Defined by `RoadNetwork` | Used for simulation physics, kinematics, and trajectory planning. |
| **Surface Space** | Pixels (px) | Top-left of `WorldSurface` | Scaled and translated world coordinates mapped via `WorldSurface`. |
| **Screen Space** | Pixels (px) | Top-left of Window | The actual `pygame` display window. |

Conversions between World and Surface coordinates are governed by `scaling` (pixels per meter) and `centering_position` properties [highway_env/road/graphics.py:29-40]().

Sources: [highway_env/road/graphics.py:21-69](), [highway_env/envs/common/graphics.py:36-68]()

---

# Page: EnvViewer and WorldSurface

# EnvViewer and WorldSurface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/highway.md](docs/environments/highway.md)
- [docs/environments/merge.md](docs/environments/merge.md)
- [docs/environments/parking.md](docs/environments/parking.md)
- [docs/graphics/index.md](docs/graphics/index.md)
- [highway_env/envs/common/graphics.py](highway_env/envs/common/graphics.py)
- [highway_env/road/graphics.py](highway_env/road/graphics.py)
- [highway_env/vehicle/graphics.py](highway_env/vehicle/graphics.py)
- [tests/graphics/test_gym_render_mode.py](tests/graphics/test_gym_render_mode.py)

</details>



This section details the rendering pipeline of `highway-env`, which is built upon the `pygame` community edition library [docs/graphics/index.md:7](). It covers the transformation from world coordinates to screen pixels, the visualization of road geometries, and the rendering of vehicle dynamics and observations.

## EnvViewer

The `EnvViewer` class is the primary interface for rendering a driving environment [highway_env/envs/common/graphics.py:30-31](). It manages the simulation window, handles user input events, and coordinates the drawing of all environment components.

### Display Loop and Rendering
The rendering process is triggered by the `display()` method [highway_env/envs/common/graphics.py:133-178](). It follows a specific sequence to layer the visualization correctly:
1. **Window Positioning**: The `WorldSurface` is centered on the current display window position via `move_display_window_to()` [highway_env/envs/common/graphics.py:139]().
2. **Road Rendering**: Static road elements (lanes and markings) are drawn via `RoadGraphics.display()` [highway_env/envs/common/graphics.py:140]().
3. **Trajectory Prediction**: If an action sequence is set, the predicted path of the vehicle is rendered [highway_env/envs/common/graphics.py:142-145]().
4. **Road Objects**: Road objects and obstacles are displayed using `RoadGraphics.display_road_objects()` [highway_env/envs/common/graphics.py:147-149]().
5. **Agent Display**: Optional custom agent displays are blitted if configured [highway_env/envs/common/graphics.py:151-163]().
6. **Traffic Vehicles**: Dynamic traffic vehicles are drawn via `RoadGraphics.display_traffic()` [highway_env/envs/common/graphics.py:164-170]().
7. **Observations**: Specific observation overlays, such as lidar rays and navigation arrows, are rendered via `ObservationGraphics.display()` [highway_env/envs/common/graphics.py:172]().

### Offscreen Rendering and `get_image()`
`EnvViewer` supports headless environments via the `offscreen_rendering` configuration key [highway_env/envs/common/graphics.py:39](). When `offscreen_rendering` is enabled (or derived from Gymnasium's `render_mode="rgb_array"`), `pygame.display.set_mode` is bypassed, allowing the environment to render to an offscreen surface memory buffer [highway_env/envs/common/graphics.py:51-57](). Images can be captured as `numpy.ndarray` buffers formatted for Gymnasium compliance [docs/graphics/index.md:35-40]().

### Agent Action Sequences
The viewer can visualize an agent's planned future actions using `set_agent_action_sequence()` [highway_env/envs/common/graphics.py:99-123](). This method maps high-level discrete meta-actions or continuous actions and calls `vehicle.predict_trajectory()` to generate a predicted path [highway_env/envs/common/graphics.py:105-122]().

### EventHandler
User interaction is managed by `handle_events()` [highway_env/envs/common/graphics.py:124-132]() which forwards events to `WorldSurface.handle_event()` and `EventHandler.handle_event()` to map keyboard inputs to vehicle or action type controls [highway_env/envs/common/graphics.py:129-131]().

Sources: [highway_env/envs/common/graphics.py:30-178](), [docs/graphics/index.md:1-51]()

## WorldSurface

`WorldSurface` extends `pygame.Surface` to implement a local coordinate system, enabling panning and zooming within the world [highway_env/road/graphics.py:21-40]().

### Coordinate Transformations
The core of the rendering logic relies on converting world meters [m] to screen pixels [px]:
*   **`pix(length)`**: Scales a distance value by the current `scaling` factor [highway_env/road/graphics.py:42-49]().
*   **`pos2pix(x, y)`**: Converts world coordinates to pixel coordinates relative to the `origin` of the current view [highway_env/road/graphics.py:51-59]().
*   **`vec2pix(vec)`**: Converts a world position vector into surface pixels [highway_env/road/graphics.py:61-68]().
*   **`move_display_window_to(position)`**: Updates the `origin` so that the specified world position appears at the `centering_position` [highway_env/road/graphics.py:83-94]().

### Camera Tracking and Scaling
The surface maintains a `scaling` factor (default 5.5) and a `centering_position` [highway_env/road/graphics.py:29-30](). Users can interactively zoom in/out using the `O` and `L` keys, or shift the horizontal focus using `M` and `K` [highway_env/road/graphics.py:102-111]().

Sources: [highway_env/road/graphics.py:21-111]()

## LaneGraphics

`LaneGraphics` provides static methods to render different types of lane markings based on the `LineType` enum [highway_env/road/graphics.py:113-125]().

| Markings | Implementation | Description |
| :--- | :--- | :--- |
| **STRIPED** | `striped_line` | Draws broken lines using `STRIPE_LENGTH` (3m) and `STRIPE_SPACING` (4.33m) [highway_env/road/graphics.py:152-176](). |
| **CONTINUOUS** | `continuous_curve` | Draws a solid line by setting the stripe length equal to the spacing [highway_env/road/graphics.py:179-203](). |
| **CONTINUOUS_LINE**| `continuous_line` | Optimized rendering for straight continuous lines [highway_env/road/graphics.py:206-224](). |

Sources: [highway_env/road/graphics.py:113-224]()

## VehicleGraphics and blit_rotate

`VehicleGraphics` handles the visual representation of vehicles as rotated rectangles with additional details like headlights and tires [highway_env/vehicle/graphics.py:20-147]().

### Tire Rendering and Rotation
For `Vehicle` and `BicycleVehicle` types, the class renders four tires. Front tires are rotated according to the vehicle's `steering` angle [highway_env/vehicle/graphics.py:97-131]().

### blit_rotate
Since `pygame` rotates images around their top-left corner by default, `VehicleGraphics.blit_rotate()` implements a custom rotation around a pivot point (usually the vehicle center) to ensure the vehicle rotates correctly around its center of mass [highway_env/vehicle/graphics.py:149-182]().

### Color Coding
Vehicles are colored based on their role:
*   **Green**: Ego-vehicle (`EGO_COLOR`) [highway_env/vehicle/graphics.py:28]().
*   **Yellow**: Default traffic vehicles [highway_env/vehicle/graphics.py:27]().
*   **Purple**: Controlled vehicles [highway_env/vehicle/graphics.py:26]().
*   **Red**: Vehicles involved in a collision [highway_env/vehicle/graphics.py:21]().

Sources: [highway_env/vehicle/graphics.py:20-182]()

## ObservationGraphics

`ObservationGraphics` provides visual debugging overlays for various observation types, such as drawing lidar rays, detection cones, or navigation arrows mapped from active observation models [highway_env/envs/common/graphics.py:172]().

Sources: [highway_env/envs/common/graphics.py:172]()

## System Architecture Diagrams

### Rendering Pipeline Flow
This diagram maps the natural language concept of "rendering a frame" to the specific code entities involved in `EnvViewer` and graphics classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Render Frame"]
        B["Update Camera Position"]
        C["Draw Road Network"]
        D["Draw Vehicles"]
        E["Draw Observations"]
    end

    subgraph "Code Entity Space"
        A --> EnvViewer_display["EnvViewer.display()"]
        EnvViewer_display --> WorldSurface_move["WorldSurface.move_display_window_to()"]
        EnvViewer_display --> RoadGraphics_display["RoadGraphics.display()"]
        EnvViewer_display --> VehicleGraphics_display["RoadGraphics.display_traffic()"]
        EnvViewer_display --> ObsGraphics_display["ObservationGraphics.display()"]

        B --> WorldSurface_move
        C --> RoadGraphics_display
        D --> VehicleGraphics_display
        E --> ObsGraphics_display
    end
```
Sources: [highway_env/envs/common/graphics.py:133-178](), [highway_env/road/graphics.py:83-94](), [highway_env/vehicle/graphics.py:31-39]()

### Coordinate Transformation Process
This diagram shows how world-space coordinates are transformed into pixel-space for display on a `WorldSurface`.

```mermaid
graph LR
    subgraph "World Space (meters)"
        WS_Pos["vec[x, y]"]
    end

    subgraph "Transformation Logic (WorldSurface)"
        Origin["self.origin"]
        Scale["self.scaling"]
        Calc["WorldSurface.pos2pix()"]
    end

    subgraph "Pixel Space (pixels)"
        PS_Pos["[px_x, px_y]"]
    end

    WS_Pos --> Calc
    Origin --> Calc
    Scale --> Calc
    Calc --> PS_Pos
    
    style PS_Pos stroke-dasharray: 5 5
```
Sources: [highway_env/road/graphics.py:51-68]()

---

# Page: RegulatedRoad and Traffic Rules

# RegulatedRoad and Traffic Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/intersection_env.py](highway_env/envs/intersection_env.py)
- [highway_env/road/regulation.py](highway_env/road/regulation.py)
- [highway_env/vehicle/behavior.py](highway_env/vehicle/behavior.py)
- [highway_env/vehicle/controller.py](highway_env/vehicle/controller.py)

</details>



The `RegulatedRoad` class extends the standard `Road` simulation to incorporate traffic rules and right-of-way logic. It provides a mechanism to detect potential future collisions between vehicles and resolve them by enforcing yielding behaviors based on lane priorities. This is primarily utilized in complex scenarios like `IntersectionEnv` where merging flows and crossing paths require structured coordination.

## RegulatedRoad Class

`RegulatedRoad` manages the lifecycle of traffic regulation by overriding the simulation `step` and introducing a periodic rule enforcement check defined by `REGULATION_FREQUENCY` [highway_env/road/regulation.py:12-41]().

### Key Constants and Attributes
| Attribute | Type | Description |
| :--- | :--- | :--- |
| `REGULATION_FREQUENCY` | `int` | Frequency (in Hz) at which road rules are evaluated [highway_env/road/regulation.py:14](). |
| `YIELD_DURATION` | `float` | Duration for which a vehicle remains in a yielding state [highway_env/road/regulation.py:15](). |
| `steps` | `int` | Counter of simulation steps to trigger regulation at the correct intervals [highway_env/road/regulation.py:34](). |

### Data Flow: Simulation to Regulation
The following diagram illustrates how the `RegulatedRoad` intercepts the standard simulation loop to apply traffic logic.

**Traffic Regulation Lifecycle**
```mermaid
graph TD
    subgraph ["RegulatedRoad.step(dt)"]
        A["Increment self.steps"] --> B{"steps % int(1 / dt / REGULATION_FREQUENCY) == 0?"}
        B -- "Yes" --> C["enforce_road_rules()"]
        B -- "No" --> D["super().step(dt)"]
        C --> D
    end

    subgraph ["enforce_road_rules()"]
        E["Unfreeze yielding vehicles if yield_timer expired"] --> F["Loop pairs (vehicles[i], vehicles[j])"]
        F --> G{"is_conflict_possible(v1, v2)?"}
        G -- "True" --> H["respect_priorities(v1, v2)"]
        H --> I["Set yielding_vehicle.target_speed = 0"]
    end
```
Sources: [highway_env/road/regulation.py:36-71]()

## Conflict Detection

The `is_conflict_possible` method determines if two vehicles are on a collision course within a specific time horizon. It uses a two-stage verification process to balance computational efficiency with geometric accuracy [highway_env/road/regulation.py:89-111]().

1.  **Trajectory Prediction**: Both vehicles' future positions and headings are predicted over a `horizon` (default `3`s) using `predict_trajectory_constant_speed` with a `step` of `0.25` [highway_env/road/regulation.py:92-97]().
2.  **Spherical Pre-check**: A fast distance check between predicted center points. If the Euclidean distance is greater than the vehicle length `v1.LENGTH`, the pair is discarded immediately [highway_env/road/regulation.py:102-104]().
3.  **SAT Rectangular Check**: If the pre-check passes, the Separating Axis Theorem (SAT) is applied via `utils.rotated_rectangles_intersect` to detect overlaps between the oriented bounding boxes of the vehicles using scaled dimensions [highway_env/road/regulation.py:106-111]().

Sources: [highway_env/road/regulation.py:89-111]()

## Priority and Yielding Logic

When a conflict is detected, `respect_priorities` identifies which vehicle must yield based on the properties of the lanes they currently occupy [highway_env/road/regulation.py:73-87]().

### Priority Comparison
Lanes within the road network carry a `priority` attribute [highway_env/road/lane.py:170-193]().
*   **Lane Priority**: The vehicle on the lane with the lower priority value must yield [highway_env/road/regulation.py:81-84]().
*   **Distance Tie-break**: If priorities are equal (e.g., two vehicles on the same road), the vehicle further behind (greater `front_distance_to`) is assigned the yielding role [highway_env/road/regulation.py:85-86]().

### Yielding State Implementation
A vehicle marked to yield undergoes the following state changes:
*   **Target Speed**: Its `target_speed` is set to `0` [highway_env/road/regulation.py:68]().
*   **Visual Feedback**: The vehicle's color is set to `YIELDING_COLOR` to indicate its status in the renderer [highway_env/road/regulation.py:67]().
*   **Timer**: A `yield_timer` is initialized to track duration and `is_yielding` is set to `True` [highway_env/road/regulation.py:69-70]().

Once the `yield_timer` exceeds `YIELD_DURATION * REGULATION_FREQUENCY`, the vehicle is "unfrozen" by restoring its `target_speed` to the lane's `speed_limit`, deleting its custom color, and resetting its yielding flags [highway_env/road/regulation.py:46-53]().

Sources: [highway_env/road/regulation.py:42-87]()

## Code Entity Map

This diagram maps the natural language concepts of traffic rules to the specific classes and methods in the codebase.

**Traffic Rules Mapping**
```mermaid
classDiagram
    class RegulatedRoad {
        +int REGULATION_FREQUENCY
        +float YIELD_DURATION
        +step(dt)
        +enforce_road_rules()
        +respect_priorities(v1, v2)
        +is_conflict_possible(v1, v2)
    }
    class AbstractLane {
        +int priority
        +float speed_limit
    }
    class ControlledVehicle {
        +float target_speed
        +bool is_yielding
        +int yield_timer
    }
    class RoadNetwork {
        +dict graph
        +get_lane(index)
    }

    RegulatedRoad --> RoadNetwork : uses network
    RegulatedRoad --> ControlledVehicle : manages yielding
    ControlledVehicle --> AbstractLane : follows
    RegulatedRoad ..> AbstractLane : evaluates priority
```
Sources: [highway_env/road/regulation.py:12-111](), [highway_env/road/lane.py:170-193](), [highway_env/road/road.py:21-53]()

## Usage in Intersection Environments

The `IntersectionEnv` leverages `RegulatedRoad` to manage the complex interactions at junctions [highway_env/envs/intersection_env.py:13-162](). By assigning priority values to lanes (e.g., priority `3` for horizontal straight lanes and right-turns, `1` for vertical straight/right-turns, `2` for horizontal left-turns, and `0` for vertical left-turns), the environment automatically generates realistic yielding behavior [highway_env/envs/intersection_env.py:146-150]().

| Component | Role in Traffic Rules |
| :--- | :--- |
| `Lane.priority` | Defines right-of-way hierarchy across crossing trajectories [highway_env/envs/intersection_env.py:146-150](). |
| `ControlledVehicle` | The base class capable of obeying the `target_speed=0` yielding command [highway_env/road/regulation.py:62-70](). |
| `MDPVehicle` | Excluded from automatic yielding regulation (`not isinstance(yielding_vehicle, MDPVehicle)`) to allow the RL agent to learn its own navigation policy [highway_env/road/regulation.py:62-66](). |

Sources: [highway_env/road/regulation.py:42-71](), [highway_env/envs/intersection_env.py:142-162]()

---

# Page: Uncertainty Estimation and Robust Control

# Uncertainty Estimation and Robust Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/interval.py](highway_env/interval.py)
- [highway_env/utils.py](highway_env/utils.py)
- [highway_env/vehicle/uncertainty/estimation.py](highway_env/vehicle/uncertainty/estimation.py)
- [highway_env/vehicle/uncertainty/prediction.py](highway_env/vehicle/uncertainty/prediction.py)

</details>



The purpose of this section is to provide an overview of the uncertainty quantification subsystem in `highway-env`, which is designed to handle parameter uncertainty and state estimation errors in autonomous driving scenarios. This system allows for the propagation of state intervals and the refinement of vehicle models based on observed data, enabling safe planning under uncertainty.

The core of this subsystem is built on **Interval Arithmetic** and **Linear Parameter-Varying (LPV)** models, which provide a mathematical framework for bounding the future states of vehicles given uncertain parameters (e.g., driver aggressiveness or friction coefficients).

### System Overview

The uncertainty estimation pipeline bridges high-level vehicle behaviors with formal verification methods. It is primarily implemented across `highway_env/interval.py` and the `highway_env/vehicle/uncertainty/` directory.

#### Conceptual to Code Mapping
The following diagram illustrates how theoretical concepts of uncertainty are mapped to specific classes and modules within the codebase.

**Uncertainty Mapping Diagram**
```mermaid
graph TD
    subgraph "Uncertainty Concepts"
        ParametricUncertainty["ParametricUncertainty"] --> Intervals["Intervals"]
        StateBounds["StateBounds"] --> Polytopes["Polytopes"]
        DynamicEvolution["DynamicEvolution"] --> LPVModels["LPVModels"]
    end

    subgraph "Code Entities"
        Intervals --- interval_py["highway_env/interval.py"]
        Polytopes --- polytope_func["polytope"]
        LPVModels --- LPV_class["LPV"]
        interval_py --> IntervalVehicle["IntervalVehicle"]
        RegressionVehicle["RegressionVehicle"] --> confidence_polytope["confidence_polytope"]
    end

    linkStyle default stroke-width:1px;
```
Sources: [highway_env/interval.py:1-209](), [highway_env/vehicle/uncertainty/prediction.py:33-100]()

---

### Interval Arithmetic and LPV Models
The foundation of the uncertainty subsystem is a set of utilities for interval arithmetic and the representation of Linear Parameter-Varying (LPV) systems.

*   **Interval Operations**: Functions such as `intervals_product`, `intervals_diff`, and `intervals_scaling` allow for the computation of bounds on mathematical expressions where the operands are ranges `[min, max]` rather than scalar values [highway_env/interval.py:13-63]().
*   **LPV Systems**: The `LPV` class represents systems where the dynamics matrix is not fixed but belongs to a polytope of matrices defined by a nominal matrix `a0` and a set of deviations `da` [highway_env/interval.py:180-209]().
*   **Coordinate Transformations**: Specialized functions like `interval_absolute_to_local` and `interval_local_to_absolute` manage the conversion of position intervals between Cartesian and Frenet (lane-relative) frames [highway_env/interval.py:107-152]().

For details, see [Interval Arithmetic and LPV Models](#6.1).

Sources: [highway_env/interval.py:13-152](), [highway_env/interval.py:180-209]()

---

### IntervalVehicle and Parameter Estimation
The environment implements specialized vehicle classes that utilize interval arithmetic for prediction and parameter estimation.

**Vehicle Uncertainty Architecture**
```mermaid
graph LR
    LinearVehicle["LinearVehicle"] --> IntervalVehicle["IntervalVehicle"]
    IntervalVehicle --> RegressionVehicle["RegressionVehicle"]
    LinearVehicle --> MultipleModelVehicle["MultipleModelVehicle"]

    IntervalVehicle -- "uses" --> VehicleInterval["VehicleInterval"]
    RegressionVehicle -- "updates" --> Parameters["theta_a_i_theta_b_i"]
    MultipleModelVehicle -- "tracks" --> RouteHypotheses["RouteHypotheses"]

    linkStyle default stroke-width:1px;
```
Sources: [highway_env/vehicle/uncertainty/prediction.py:33-82](), [highway_env/vehicle/uncertainty/estimation.py:13-65]()

#### Key Components:
*   **IntervalVehicle**: Extends `LinearVehicle` to maintain a `VehicleInterval` representing the set of all possible states the vehicle might occupy [highway_env/vehicle/uncertainty/prediction.py:33-79](). It supports different integration modes like `partial` (observer-based) and `predictor` [highway_env/vehicle/uncertainty/prediction.py:105-116]().
*   **RegressionVehicle**: Refines the parameter intervals `theta_a_i` (acceleration) and `theta_b_i` (steering) by performing online regression on observed state transitions [highway_env/vehicle/uncertainty/estimation.py:13-37]().
*   **MultipleModelVehicle**: Handles discrete uncertainty, such as which route a vehicle might take at an intersection, by maintaining multiple hypotheses and pruning those inconsistent with observed movement [highway_env/vehicle/uncertainty/estimation.py:40-122]().

For details, see [IntervalVehicle and Parameter Estimation](#6.2).

Sources: [highway_env/vehicle/uncertainty/prediction.py:33-116](), [highway_env/vehicle/uncertainty/estimation.py:13-122]()

---

### Role in Robust Planning
The uncertainty estimation system is primarily used by advanced agents to perform **Robust Planning**. Instead of planning against a single predicted trajectory for traffic participants, the agent considers the entire reachable set (the interval) of other vehicles.

1.  **Prediction**: The `IntervalVehicle` predicts the future bounds of all surrounding vehicles [highway_env/vehicle/uncertainty/prediction.py:105-116]().
2.  **Collision Checking**: The planner checks for intersections between the ego-vehicle's trajectory and the *worst-case* intervals of others.
3.  **Refinement**: As the simulation progresses, `RegressionVehicle` narrows the intervals, allowing the planner to become less conservative as it learns the specific behaviors of surrounding drivers [highway_env/vehicle/uncertainty/estimation.py:13-37]().

Sources: [highway_env/vehicle/uncertainty/prediction.py:105-116](), [highway_env/vehicle/uncertainty/estimation.py:13-37]()

---

# Page: Interval Arithmetic and LPV Models

# Interval Arithmetic and LPV Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/interval.py](highway_env/interval.py)
- [highway_env/utils.py](highway_env/utils.py)
- [highway_env/vehicle/uncertainty/estimation.py](highway_env/vehicle/uncertainty/estimation.py)
- [highway_env/vehicle/uncertainty/prediction.py](highway_env/vehicle/uncertainty/prediction.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This section covers the mathematical foundations and implementation of interval arithmetic and Linear Parameter-Varying (LPV) models within `highway-env`. These tools enable tight uncertainty propagation for robust control and safety verification by representing vehicle states and parameters as bounded intervals rather than point estimates.

---

## Interval Representation and Arithmetic

The core of the uncertainty system is the representation of intervals as `[min, max]` arrays or vector/matrix bounds. This allows the simulation to track the set of all possible states a vehicle might occupy given uncertain parameters (e.g., driver behavior or friction).

### Key Functions in `highway_env/interval.py`

The library implements a specialized set of arithmetic operations to maintain the tightest possible bounds during calculations:

*   `intervals_product(a, b)`: Computes the product of two intervals $[a_{min}, a_{max}]$ and $[b_{min}, b_{max}]$ using sign-dependent combinations of positive and negative parts [highway_env/interval.py:13-34]().
*   `intervals_scaling(a, b)`: Scales an interval $b$ by a constant matrix $a$ [highway_env/interval.py:37-52]().
*   `intervals_diff(a, b)`: Computes the difference $a - b$ as `[a[0] - b[1], a[1] - b[0]]` [highway_env/interval.py:55-64]().
*   `integrator_interval(x, k)`: Computes the interval for a stable integrator system $\dot{x} = -kx$ where $k > 0$, handling the sign of the state to avoid wrapping effects [highway_env/interval.py:76-94]().
*   `interval_negative_part(a)`: Returns the interval representing $\min(a, 0)$ [highway_env/interval.py:66-73]().

### Coordinate Transformations
Uncertainty is often easier to express in a specific frame. The library provides utilities to transform intervals between Cartesian and Frenet (road-relative) coordinates:
*   `interval_absolute_to_local`: Converts absolute $(x, y)$ position intervals into longitudinal and lateral intervals relative to an `AbstractLane` [highway_env/interval.py:107-128]().
*   `interval_local_to_absolute`: Projects road-relative longitudinal and lateral intervals back into the global Cartesian frame [highway_env/interval.py:131-152]().

Sources:
* `highway_env/interval.py:13-152`

---

## Linear Parameter-Varying (LPV) Models

The `LPV` class represents dynamical systems where the state transition matrix depends on time-varying parameters known to reside within a bounded set (a polytope) [highway_env/interval.py:180-209]().

### System Definition and Metzler Transformation
The system is defined by the differential equation:
$$\dot{x} = (A_0 + \sum \Delta A_i)(x - x_{center}) + Bd + c$$

Where:
*   `a0`: The nominal dynamics matrix [highway_env/interval.py:184]().
*   `da`: A list of matrices representing deviations from the nominal dynamics (polytope vertices) [highway_env/interval.py:185]().
*   `center`: The equilibrium or target state the system is converging toward [highway_env/interval.py:191]().

To ensure stable and tight interval propagation, the LPV system uses a **Metzler transformation**. A Metzler matrix has non-negative off-diagonal elements. If a system is Metzler, the evolution of the lower and upper bounds of the state can be decoupled and computed efficiently. The function `is_metzler` checks whether a matrix meets this condition [highway_env/interval.py:176-178]().

### Matrix Polytopes
The `polytope` function generates a matrix polytope from a parametrized matrix function and a box of parameter intervals. This is used to map physical parameter uncertainty (such as acceleration or steering gains) into the state-space representation [highway_env/interval.py:155-173]().

Sources:
* `highway_env/interval.py:155-209`

---

## Uncertainty Propagation Data Flow

The following diagram illustrates how physical parameter uncertainty in a vehicle model is transformed into an `LPV` model and finally into a `VehicleInterval` for state estimation.

### Uncertainty Propagation Logic
Title: "Parameter to State Interval Mapping"
```mermaid
graph TD
    subgraph "Parameter Space"
        PA["theta_a_i"]
        PB["theta_b_i"]
    end

    subgraph "Matrix Space (highway_env/interval.py)"
        POLY["polytope"]
        A0["a0"]
        DA["da"]
    end

    subgraph "Dynamic Model (highway_env/interval.py)"
        LPVOBJ["LPV"]
    end

    subgraph "State Space (highway_env/vehicle/uncertainty/prediction.py)"
        VI["IntervalVehicle"]
        VEHINT["VehicleInterval"]
    end

    PA --> POLY
    PB --> POLY
    POLY --> A0
    POLY --> DA
    A0 --> LPVOBJ
    DA --> LPVOBJ
    LPVOBJ --> VI
    VI --> VEHINT
```
Sources:
* `highway_env/interval.py:155-173`
* `highway_env/interval.py:180-209`
* `highway_env/vehicle/uncertainty/prediction.py:33-86`

---

## Integration with Vehicle Dynamics

The `IntervalVehicle` class uses these interval tools to perform observer steps or predictor steps under parameter uncertainty [highway_env/vehicle/uncertainty/prediction.py:33-116]().

### Implementation in `IntervalVehicle`
When `IntervalVehicle.step()` is called, it updates the `VehicleInterval` bounds (`min_vehicle` and `max_vehicle` storage) [highway_env/vehicle/uncertainty/prediction.py:33-116]().
1.  **Observer Step (`observer_step`)**: Computes feature intervals (front vehicle distance, lateral offset) and parameter products to bound acceleration and steering intervals [highway_env/vehicle/uncertainty/prediction.py:117-192]().
2.  **Predictor Step (`predictor_step`)**: Propagates the state intervals forward using the LPV model dynamics [highway_env/vehicle/uncertainty/prediction.py:113-115]().

### Code Entity Association
Title: "Interval Arithmetic Code Entities"
```mermaid
classDiagram
    class IntervalVehicle {
        +theta_a_i list
        +theta_b_i list
        +VehicleInterval interval
        +step(dt, mode)
        +observer_step(dt)
        +predictor_step(dt)
    }
    class VehicleInterval {
        +position Interval
        +speed Interval
        +heading Interval
    }
    class LPV {
        +Matrix a0
        +Sequence da
    }
    
    IntervalVehicle *-- VehicleInterval : "manages"
    IntervalVehicle --> LPV : "uses"
    LPV ..> intervals_product : "calls"
```
Sources:
* `highway_env/vehicle/uncertainty/prediction.py:33-116`
* `highway_env/interval.py:13-34`
* `highway_env/interval.py:180-209`

---

## Robustness, Stability, and Utility Helpers

The use of `integrator_interval` is critical for stability. For a longitudinal controller $\dot{v} = k(v_{target} - v)$, if $k$ is an interval $[k_{min}, k_{max}]$, a naive interval product might lead to over-approximation due to the wrapping effect. The `integrator_interval` function specifically inspects the sign of the state error to ensure the resulting interval for $\dot{v}$ always points toward the target [highway_env/interval.py:76-94]().

Additionally, `highway_env/utils.py` provides foundational geometric helpers used across uncertainty and collision checking:
*   `rotated_rectangles_intersect`: Checks bounding box intersections for vehicles [highway_env/utils.py:115-125]().
*   `interval_distance`: Computes signed distances between scalar intervals [highway_env/utils.py:188-194]().
*   `confidence_polytope`: Computes parameter confidence polytopes from regression data [tests/test_utils.py:45-56]().

Sources:
* `highway_env/interval.py:76-94`
* `highway_env/utils.py:115-194`
* `tests/test_utils.py:45-56`

---

# Page: IntervalVehicle and Parameter Estimation

# IntervalVehicle and Parameter Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/interval.py](highway_env/interval.py)
- [highway_env/utils.py](highway_env/utils.py)
- [highway_env/vehicle/uncertainty/__init__.py](highway_env/vehicle/uncertainty/__init__.py)
- [highway_env/vehicle/uncertainty/estimation.py](highway_env/vehicle/uncertainty/estimation.py)
- [highway_env/vehicle/uncertainty/prediction.py](highway_env/vehicle/uncertainty/prediction.py)
- [tests/vehicle/test_uncertainty.py](tests/vehicle/test_uncertainty.py)

</details>



This section covers the uncertainty estimation, robust prediction, and multi-model hypothesis tracking subsystem implemented in `highway_env/vehicle/uncertainty/`. These components allow vehicles to represent parameter uncertainties (such as driver acceleration and steering parameters), propagate state bounds via interval arithmetic, refine parameters online through regression, and handle discrete route ambiguities at intersections.

## IntervalVehicle and VehicleInterval Bounds

The `IntervalVehicle` class extends `LinearVehicle` to track the bounds of possible future states under parameter uncertainty [highway_env/vehicle/uncertainty/prediction.py:33-40](). The parameter ranges for acceleration ($\theta_a$) and steering ($\theta_b$) default to `LinearVehicle.ACCELERATION_RANGE` and `LinearVehicle.STEERING_RANGE` [highway_env/vehicle/uncertainty/prediction.py:72-81]().

The state bounds—position $(x, y)$, speed $v$, and heading $\psi$—are stored inside a `VehicleInterval` container attached to the vehicle as `self.interval` [highway_env/vehicle/uncertainty/prediction.py:83](). `IntervalVehicle` can also be instantiated from any base `Vehicle` using the class method `create_from(vehicle)` [highway_env/vehicle/uncertainty/prediction.py:89-103]().

### Data Flow: Interval Propagation
The following diagram bridges natural language state representations to code entities within `highway_env/vehicle/uncertainty/prediction.py`, illustrating how parameter intervals feed into the step methods and populate `VehicleInterval`.

Title: "IntervalPropagationDataFlow"
```mermaid
graph TD
    subgraph "ParameterSpace"
        TA["theta_a_i (LinearVehicle.ACCELERATION_RANGE)"]
        TB["theta_b_i (LinearVehicle.STEERING_RANGE)"]
    end

    subgraph "IntervalVehicle[prediction.py]"
        IV["IntervalVehicle.step(dt, mode)"]
        OBS["partial_observer_step(dt)"]
        PRED["predictor_spec(dt)"]
    end

    subgraph "VehicleInterval"
        POS["position_i (x, y bounds)"]
        SPD["speed_i (v bounds)"]
        HDG["heading_i (psi bounds)"]
    end

    TA --> IV
    TB --> IV
    IV --> OBS
    IV --> PRED
    OBS --> POS
    OBS --> SPD
    OBS --> HDG
    PRED --> POS
    PRED --> SPD
    PRED --> HDG
```
Sources: [highway_env/vehicle/uncertainty/prediction.py:33-116]()

---

## Observer vs Predictor Step Modes

`IntervalVehicle.step(dt, mode)` accepts a `mode` argument (`"partial"` or `"predictor"`) to determine how the state intervals evolve over a time step `dt` [highway_env/vehicle/uncertainty/prediction.py:105-115]():

1. **Partial Observer Step (`partial_observer_step`)**: Evaluates feature intervals based on front vehicle distances, relative speeds, and lane-keeping requirements [highway_env/vehicle/uncertainty/prediction.py:112](). It computes acceleration commands $a_i$ and steering commands $b_i$ using interval arithmetic (`intervals_product`, `integrator_interval`) and updates the state intervals accordingly [highway_env/interval.py:13-94]().
2. **Predictor Step (`predictor_step`)**: Utilizes Linear Parameter-Varying (LPV) models to project the state intervals forward based on system dynamics and matrix polytopes.

When a vehicle is marked as crashed (`self.crashed`), its interval resets to a fresh `VehicleInterval(self)` [highway_env/vehicle/uncertainty/prediction.py:107-109]().

Sources: [highway_env/vehicle/uncertainty/prediction.py:105-192]()

---

## RegressionVehicle and Parameter Refinement

The `RegressionVehicle` class inherits from `IntervalVehicle` and acts as an estimator for the true parameters of a `LinearVehicle` [highway_env/vehicle/uncertainty/estimation.py:13-14](). 

### Parameter Refinement Mechanism
- **Matrix Polytopes**: It computes longitudinal and lateral matrix polytopes via `longitudinal_matrix_polytope()` and `lateral_matrix_polytope()` [highway_env/vehicle/uncertainty/estimation.py:16-24]().
- **Confidence Polytope**: When historical data is present in `self.data`, `polytope_from_estimation()` invokes `utils.confidence_polytope` to narrow down the parameter bounding box (`theta_a_i`, `theta_b_i`) into a tighter confidence polytope [highway_env/vehicle/uncertainty/estimation.py:26-38](). If no data is available, it falls back to the static parameter box [highway_env/vehicle/uncertainty/estimation.py:29-30]().

Sources: [highway_env/vehicle/uncertainty/estimation.py:13-38]()

---

## MultipleModelVehicle and Route Hypothesis Pruning

When discrete uncertainties arise—such as determining which path or exit a vehicle will select at an intersection—`MultipleModelVehicle` tracks multiple route hypotheses simultaneously [highway_env/vehicle/uncertainty/estimation.py:40-139]().

### Hypothesis Management Logic
- **Data Collection**: `collect_data()` gathers features for each active route hypothesis and compares them against observed outputs [highway_env/vehicle/uncertainty/estimation.py:74-78]().
- **Route Updates**: `update_possible_routes()` identifies candidate routes at intersections, normalizes lane indices, merges overlapping route suffixes, advances the followed lane index when past lane ends, and prunes inconsistent hypotheses [highway_env/vehicle/uncertainty/estimation.py:79-123]().
- **Dataset Consistency**: Hypotheses whose lateral tracking data fails `is_consistent_dataset` checks are eliminated from `self.data` [highway_env/vehicle/uncertainty/estimation.py:117-122]().
- **Model Instantiation**: `assume_model_is_valid(index)` extracts a specific route hypothesis and returns a configured `RegressionVehicle` [highway_env/vehicle/uncertainty/estimation.py:124-139]().

### Logic: Route Pruning Workflow
The following diagram maps the natural language route pruning process to the underlying functions in `highway_env/vehicle/uncertainty/estimation.py`.

Title: "MultipleModelVehicleHypothesisManagement"
```mermaid
graph TD
    A["act()"] --> B["update_possible_routes()"]
    B --> C["get_routes_at_intersection()"]
    C --> D["Append New Route Hypotheses to self.data"]
    D --> E["Check Dataset Consistency (is_consistent_dataset)"]
    E -->|Inconsistent| F["Remove Route from self.data"]
    E -->|Consistent| G["Retain Hypothesis"]
    H["assume_model_is_valid(index)"] --> I["Return RegressionVehicle with Selected Route"]
```
Sources: [highway_env/vehicle/uncertainty/estimation.py:69-139]()

---

## Test Coverage in test_uncertainty.py

Uncertainty propagation and interval boundaries are validated by unit tests located in `tests/vehicle/test_uncertainty.py` [tests/vehicle/test_uncertainty.py:1-25]().

- **Partial Step Test (`test_partial`)**: Instantiates an `IntervalVehicle` on a straight road network, executes `v.step(dt, mode="partial")` over multiple frames, and asserts that the physical vehicle states remain strictly bounded within the computed interval extremes `[0, 0]` and `[1, 0]` for position and heading [tests/vehicle/test_uncertainty.py:8-16]().
- **Predictor Step Test (`test_predictor`)**: Exercises `v.step(dt, mode="predictor")` over simulated time steps to verify invariant interval bounds under predictor dynamics [tests/vehicle/test_uncertainty.py:18-25]().

Sources: [tests/vehicle/test_uncertainty.py:1-25]()

---

# Page: Procedural Road Generation

# Procedural Road Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/random_road_env.py](highway_env/envs/random_road_env.py)
- [highway_env/road/generation/generator.py](highway_env/road/generation/generator.py)

</details>



This page provides a high-level overview of the experimental procedural road-generation subsystem located in `highway_env/road/generation/` [highway_env/road/generation/generator.py:1-](), and the reinforcement learning environment built upon it, `RandomRoadEnv` [highway_env/envs/random_road_env.py:32-40](). Procedural generation allows `highway-env` to dynamically synthesize diverse, complex road networks—complete with arbitrary junctions, dead-ends, and boundaries—offering scalable exploration and navigation testbeds beyond fixed hand-crafted layouts.

```mermaid
graph TD
    subgraph "Natural Language Space"
        GenEngine["Procedural Generation Engine"]
        RandEnv["Random Navigation Environment"]
        SpatialPart["Spatial Partitioning"]
    end
    subgraph "Code Entity Space"
        GenPy["highway_env/road/generation/generator.py"]
        RandEnvPy["highway_env/envs/random_road_env.py"]
        PartRoadPy["highway_env/road/partitioned_road.py"]
    end
    GenEngine --> GenPy
    RandEnv --> RandEnvPy
    SpatialPart --> PartRoadPy

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `highway_env/road/generation/generator.py:1-`, `highway_env/envs/random_road_env.py:32-40`

---

## 7.1. Generation Engine and Algorithms

The generation engine uses an agent-based skeleton growth strategy governed by Perlin-noise-varying parameters [highway_env/road/generation/generator.py:52-82] to construct road lane networks. The pipeline proceeds through multiple automated phases: random swarm skeleton growth, map rectification, twist optimization for smooth lane geometries, boundary generation with junction correction, and obstruction validation [highway_env/road/generation/generator.py:72-116]. 

Configurable parameters are defined via `default_params()` [highway_env/road/generation/generator.py:19-49], which controls target endpoint counts, agent forward speeds, maturity ages, and upper/lower bounds for Perlin-noised jitteriness, max turn speed, replication chance, and spontaneous death chance [highway_env/road/generation/generator.py:22-31]. Serialization utilities (`serialize_lanes`, `unserialize_lanes`, `save_lanes_to_disk`, and `load_lanes_from_disk`) allow generated road maps to be archived and reloaded [highway_env/road/generation/generator.py:121-204].

For deep technical details on the underlying engine code, spatial hashing gridpoint indexing (`spatial_hash.py`), junction corrections, and unit tests, see [Generation Engine and Algorithms](#7.1).

Sources: `highway_env/road/generation/generator.py:19-204`

---

## 7.2. RandomRoadEnv and PartitionedRoadNetwork

`RandomRoadEnv` is an experimental Gymnasium environment [highway_env/envs/random_road_env.py:32-40] where an agent must navigate a procedurally generated road network [highway_env/road/generation/generator.py:52-119] to reach a target `ParkingSpot` landmark [highway_env/envs/random_road_env.py:27-30] while avoiding curbs and other vehicles [highway_env/envs/random_road_env.py:37-40]. 

The environment uses a composite `DictObservation` combining lane lidars, navigation observations, and relative goal vectors [highway_env/envs/random_road_env.py:80-88]. Because procedurally generated networks can contain arbitrary geometries, `PartitionedRoadNetwork` (`partitioned_road.py`) provides spatial partitioning grids (`lane_partition_gridsize`) to optimize proximal lane queries, curb-collision checks, and lane lidars [highway_env/envs/random_road_env.py:73-75, 103]. Because of its experimental nature, instantiating `RandomRoadEnv` triggers a `HighwayEnvExperimentalWarning` [highway_env/envs/random_road_env.py:50-54].

For detailed information on reward shaping, parking score computations, spatial partitioning algorithms, and related tests, see [RandomRoadEnv and PartitionedRoadNetwork](#7.2).

```mermaid
graph TD
    subgraph "Environment and Spatial Space"
        Env["RandomRoadEnv"] --> Obs["DictObservation"]
        Env --> Network["PartitionedRoadNetwork"]
        Network --> SpatialHash["spatial_hash.py"]
        Env --> Spots["ParkingSpot Landmarks"]
    end
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `highway_env/envs/random_road_env.py:27-105`, `highway_env/road/partitioned_road.py:1-`

---

# Page: Generation Engine and Algorithms

# Generation Engine and Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/road/generation/engine/agents.py](highway_env/road/generation/engine/agents.py)
- [highway_env/road/generation/engine/boundaries.py](highway_env/road/generation/engine/boundaries.py)
- [highway_env/road/generation/engine/gen_utils.py](highway_env/road/generation/engine/gen_utils.py)
- [highway_env/road/generation/engine/optimize.py](highway_env/road/generation/engine/optimize.py)
- [highway_env/road/generation/engine/rectify.py](highway_env/road/generation/engine/rectify.py)
- [highway_env/road/generation/engine/validation.py](highway_env/road/generation/engine/validation.py)
- [highway_env/road/generation/generator.py](highway_env/road/generation/generator.py)
- [highway_env/road/generation/spatial_hash.py](highway_env/road/generation/spatial_hash.py)
- [scripts/generation_visualizer.py](scripts/generation_visualizer.py)
- [tests/road/test_generator.py](tests/road/test_generator.py)

</details>



The procedural road generation subsystem (`highway_env/road/generation/`) provides automated, stochastic generation of complex road networks with multiple intersections, varied curvatures, lanes, and boundaries. This engine enables the creation of diverse map topologies for training robust autonomous driving policies. 

---

## High-Level Generation Pipeline

The generation process is orchestrated by `generate_random_lanes()` in `highway_env/road/generation/generator.py:52-118`, which executes five sequential phases: swarm skeleton growth, map rectification, gradient-based twist optimization, boundary generation with junction correction, and physics-based validation/cleanup. 

```mermaid
graph TD
    A["Start generate_random_lanes"] --> B["Phase 1: generate_road_network_skeleton"]
    B --> C["Phase 2: rectify_map"]
    C --> D["Phase 3: twist_optimize"]
    D --> E["Phase 4: generate_lane_boundaries & correct_junction_boundaries"]
    E --> F["Phase 5: get_invalid_lanes & kill_lanes"]
    F --> G["Return valid list[Lane]"]

    sub5["highway_env/road/generation/generator.py"]
    style A fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `highway_env/road/generation/generator.py:52-118`

---

## Phase 1: Swarm Skeleton Growth and Perlin Noise (`agents.py`)

The skeleton growth phase uses an agent-based simulation where a swarm of `ConstructionAgent` instances moves through a 2D plane, laying down center-line waypoints, replicating (branching into new road segments), and dying (terminating or merging) [highway_env/road/generation/engine/agents.py:10-152]().

### Perlin Variation Parameters
Spatial variations across the map are modulated using 2D Perlin noise (`noise.pnoise2`) via the `PerlinVariation` parameter getter [highway_env/road/generation/engine/agents.py:39](). The parameters configured in `default_params()` dictate [highway_env/road/generation/generator.py:19-49]():
* **`jitteriness`**: Controls the erraticity of turning behavior.
* **`max_turn_speed`**: Limits the maximum angular velocity of agents.
* **`replication_chance`**: Governs the probability of road bifurcation (forks).
* **`spontaneous_death_chance`**: Governs dead-end formation likelihood.

```mermaid
graph TD
    subgraph "Agents Engine"
        S[generate_road_network_skeleton] --> P[PerlinVariation]
        P --> A[ConstructionAgent.step]
        A --> R[ConstructionAgent.replicate]
        R --> D[ConstructionAgent.death_outcome]
    end
```
Sources: `highway_env/road/generation/engine/agents.py:10-152`, `highway_env/road/generation/generator.py:19-49`

---

## Phase 2: Map Rectification (`rectify.py`)

Once the raw skeleton lanes are generated, `rectify_map()` processes the topology to eliminate defects, merge proximal endpoints into shared logical intersection nodes, and split intersecting road segments [highway_env/road/generation/engine/rectify.py:16-48]().

Key steps performed in rectification:
1. **Short Lane Removal**: `rectify_short_lanes()` removes lanes with fewer than 2 points or subdivides 2-point segments [highway_env/road/generation/engine/rectify.py:50-68]().
2. **Node Combining**: `combine_nodes()` groups proximal endpoints within a `merge_radius` to form single intersection identifiers (`start`/`end` attributes) [highway_env/road/generation/engine/rectify.py:69-170]().
3. **Map Splitting**: `split_lanes()` introduces intersection points where road centerlines cross without an existing junction.

```mermaid
graph TD
    subgraph "Rectification Pipeline"
        RM[rectify_map] --> RSL[rectify_short_lanes]
        RSL --> CN[combine_nodes]
        CN --> SL[split_lanes]
        SL --> PIR[prune_intersecting_lanes]
    end
```
Sources: `highway_env/road/generation/engine/rectify.py:16-48`

---

## Phase 3: Twist Optimization (`optimize.py`)

To ensure smooth curvature and correct alignment at junctions, `twist_optimize()` applies gradient descent on the endpoint segments of lanes meeting at intersections [highway_env/road/generation/engine/optimize.py:13-53]().

The objective function minimized by `step_twist_gradient()` penalizes the squared distance between the tip of an imaginary rigid appendage attached to an endpoint and the geometric center of the junction [highway_env/road/generation/engine/optimize.py:56-130](). Each line segment acts as an actuator that rotates by a calculated differential angle `angle = -loss_gradient * step`.

```mermaid
graph TD
    subgraph "Optimization Engine"
        TO[twist_optimize] --> RO[rotate_optimize]
        RO --> STG[step_twist_gradient]
        STG --> TE[twist_endpoint]
        TE --> PR[prune_redundant_lanes]
    end
```
Sources: `highway_env/road/generation/engine/optimize.py:13-53`

---

## Phase 4: Boundary Generation and Junction Correction (`boundaries.py`)

After centerline optimization, lateral boundary points for left and right lane edges are computed via `generate_lane_boundaries()` [highway_env/road/generation/engine/boundaries.py:6-57]().

* **Lateral Offsets**: For each centerline point, normal vectors are calculated using adjacent points, scaled to half the `lane_width`.
* **Junction Correction**: `correct_junction_boundaries()` sorts intersection endpoints radially and aligns boundary corners so that adjacent lane edges meet precisely at shared intersection points [highway_env/road/generation/engine/boundaries.py:58-124]().
* **Dead-End Sealing**: `seal_dead_end()` closes off single-endpoint junctions with connecting boundary segments [highway_env/road/generation/engine/boundaries.py:125-149]().

```mermaid
graph TD
    subgraph "Boundary Engine"
        GLB[generate_lane_boundaries] --> CJB[correct_junction_boundaries]
        CJB --> GRS[get_radially_sorted_endpoints]
        CJB --> FLI[find_line_intersection]
        CJB --> SDE[seal_dead_end]
    end
```
Sources: `highway_env/road/generation/engine/boundaries.py:6-150`

---

## Phase 5: Physics-Based Validation (`validation.py`)

The final phase evaluates whether generated lanes are drivable and free of blockages using `get_invalid_lanes()` [highway_env/road/generation/engine/validation.py:27-83]().

`determine_lane_validity()` simulates car-sized ball particles pulled along the centerline pathway while being repelled by wall boundaries and neighboring particles [highway_env/road/generation/engine/validation.py:86-202](). If particles fail to reach the goal within the maximum timestep cap or become trapped, the lane is marked as invalid, removed via `kill_lanes()`, and filtered for disjoint clusters.

```mermaid
graph TD
    subgraph "Validation Engine"
        GIL[get_invalid_lanes] --> DLV[determine_lane_validity]
        DLV --> BP[BallParticle simulation]
        BP --> KL[kill_lanes]
        KL --> RDC[remove_disjoint_clusters]
    end
```
Sources: `highway_env/road/generation/engine/validation.py:27-83`, `highway_env/road/generation/generator.py:107-116`

---

## Spatial Hash Gridpoint Indexing (`spatial_hash.py`)

To ensure high performance during spatial queries (such as proximal lane checks, intersection merging, and collision validation), the generator utilizes spatial hashing (`highway_env/road/generation/spatial_hash.py`) [highway_env/road/generation/spatial_hash.py:1-125]().

* `point_to_gridpoint()` maps continuous 2D world coordinates into discrete integer grid indices based on a configurable `gridsize` [highway_env/road/generation/spatial_hash.py:10-20]().
* `lanes_spatial_hash()` constructs bidirectional dictionaries mapping lane indices to occupied gridpoints (`lane_to_grid`) and gridpoints to inhabiting lanes (`grid_to_lanes`) [highway_env/road/generation/spatial_hash.py:22-67]().
* Proximal query helpers (`get_proximal_lanes_wrt_gridpoint()`, `get_proximal_lanes_wrt_lane()`) retrieve neighboring lanes efficiently across extended grid windows [highway_env/road/generation/spatial_hash.py:83-125]().

```mermaid
graph TD
    subgraph "Spatial Hash Subsystem"
        LSH[lanes_spatial_hash] --> P2G[point_to_gridpoint]
        LSH --> LTG[lane_to_grid mapping]
        LSH --> GTL[grid_to_lanes mapping]
        GTL --> GPL[get_proximal_lanes_wrt_gridpoint]
        LTG --> GPL_LANE[get_proximal_lanes_wrt_lane]
    end
```
Sources: `highway_env/road/generation/spatial_hash.py:1-125`

---

## Testing and Interactive Visualization

### Test Suite (`test_generator.py`)
The generator is validated across multiple configurations (small maps, big/chaotic topologies, fast/slow agents, wide/skinny lanes, and extreme jitteriness/twistiness parameters) in `tests/road/test_generator.py` [tests/road/test_generator.py:1-195]().

### Generation Visualizer (`generation_visualizer.py`)
For debugging and development, `scripts/generation_visualizer.py` provides a Pygame-based interactive window that visualizes the step-by-step procedural generation pipeline, camera panning/zooming, node merge radii, and centerline/boundary construction [scripts/generation_visualizer.py:1-422]().

```mermaid
graph TD
    subgraph "Verification and Tooling"
        TG[tests/road/test_generator.py] -->|Validates| GR[generate_random_lanes]
        GV[scripts/generation_visualizer.py] -->|Renders Steps| ENG[highway_env/road/generation/engine/]
    end
```
Sources: `tests/road/test_generator.py:1-195`, `scripts/generation_visualizer.py:1-423`

---

# Page: RandomRoadEnv and PartitionedRoadNetwork

# RandomRoadEnv and PartitionedRoadNetwork

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/animations/environments/random-road.gif](docs/_static/animations/environments/random-road.gif)
- [docs/_static/img/procedural-generation.png](docs/_static/img/procedural-generation.png)
- [docs/dynamics/road/procedural_generation.md](docs/dynamics/road/procedural_generation.md)
- [docs/environments/random_road.md](docs/environments/random_road.md)
- [highway_env/envs/random_road_env.py](highway_env/envs/random_road_env.py)
- [highway_env/road/partitioned_road.py](highway_env/road/partitioned_road.py)
- [scripts/random_road_game.py](scripts/random_road_game.py)
- [tests/envs/test_randomroadenv.py](tests/envs/test_randomroadenv.py)
- [tests/road/test_partitioned_road.py](tests/road/test_partitioned_road.py)

</details>



## Purpose and Scope
This page covers the experimental procedural navigation, negotiation, and parking environment (`RandomRoadEnv`) alongside its spatial indexing backend (`PartitionedRoadNetwork`). These components enable complex autonomous driving tasks on dynamically generated road networks. We detail environment initialization, observation composition, reward structures, spatial hashing optimizations, and the interactive gameplay/testing harness.

Sources: [highway_env/envs/random_road_env.py:32-40](), [highway_env/road/partitioned_road.py:15-23]()

---

## 1. RandomRoadEnv Implementation and Lifecycle
`RandomRoadEnv` inherits from `AbstractEnv` and sets up a driving task where an ego-vehicle navigates a procedurally generated road network to reach a designated `ParkingSpot` landmark [highway_env/envs/random_road_env.py:27-40]().

### Initialization and Configuration
During initialization, the environment instantiates an experimental warning via `HighwayEnvExperimentalWarning` to signify that the task is subject to change [highway_env/envs/random_road_env.py:42-55](). The default configuration establishes a `DictObservation` space, continuous control actions, reward weights, and procedural generation parameters [highway_env/envs/random_road_env.py:56-106]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["AbstractEnv"] --> B["RandomRoadEnv"]
    B --> C["ParkingSpot(Landmark)"]
    B --> D["DictObservation"]
    D --> E["LaneLidarObservation"]
    D --> F["NavigationObservation"]
    D --> G["RelativeGoalObservation"]
    D --> H["LidarObservation"]
    B --> I["ContinuousAction"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Class composition and architecture of `RandomRoadEnv`.*

Sources: [highway_env/envs/random_road_env.py:27-106](), [highway_env/envs/common/warnings.py]()

### Reset and Road Construction
The `_reset()` method generates road lanes via procedural generators, initializes parking spots using a configured pseudorandom number generator (`parking_seed`), spawns the ego-vehicle at a starting landmark position, and assigns a goal `ParkingSpot` object [highway_env/envs/random_road_env.py:114-132]().

```mermaid
sequenceDiagram
    participant RE as RandomRoadEnv
    participant Gen as generate_random_lanes
    participant Net as PartitionedRoadNetwork
    participant Veh as Vehicle

    RE->>Gen: _make_road()
    Gen-->>RE: Return raw lane specs
    RE->>Net: Construct network & add lanes
    RE->>RE: create_parking_spots()
    RE->>Veh: Instantiate vehicle at spawn_spot.position
    RE->>Veh: Assign vehicle.goal = goal_spot
```
*Figure 2: Sequence flow during `RandomRoadEnv._reset()` initialization.*

Sources: [highway_env/envs/random_road_env.py:114-132]()

### Reward Function and Termination
The reward function evaluates collisions (curb vs. vehicle), parking success, living penalties, and progress along the route [highway_env/envs/random_road_env.py:133-169](). 
- **Curb Collision**: Detected via `detect_object_lane_collision`, yielding a `curb_collision_reward` penalty [highway_env/envs/random_road_env.py:143-158]().
- **Vehicle Collision**: Triggered if `vehicle.crashed` is true, incurring `car_collision_reward` [highway_env/envs/random_road_env.py:144-162]().
- **Parking Success**: Evaluated via `compute_parking_score()`, returning `parking_reward` upon successful placement [highway_env/envs/random_road_env.py:165-168]().
- **Route Following**: Scales velocity projection onto the navigation vector if enabled [highway_env/envs/random_road_env.py:170-175]() (see also [docs/environments/random_road.md:114-120]()).

Sources: [highway_env/envs/random_road_env.py:133-175](), [docs/environments/random_road.md:76-125]()

---

## 2. PartitionedRoadNetwork and Spatial Partitioning
To accelerate proximity and lane queries over dense procedural networks containing hundreds of endpoints, `PartitionedRoadNetwork` extends `RoadNetwork` using spatial hashing [highway_env/road/partitioned_road.py:15-23]().

### Spatial Hashing Grid Mapping
When adding lanes via `add_lane`, boundary points are discretized into grid cells of size `partition_gridsize` using helper functions from `spatial_hash.py` [highway_env/road/partitioned_road.py:24-44](). Diagonal transitions are automatically interpolated to prevent missing proximal lookups [highway_env/road/partitioned_road.py:45-54]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    PRN["PartitionedRoadNetwork"] --> RN["RoadNetwork"]
    PRN --> GT["grid_to_lanes (defaultdict)"]
    PRN --> SH["spatial_hash.py"]
    SH --> PTG["point_to_gridpoint()"]
    SH --> GPL["get_proximal_lanes_wrt_gridpoint()"]
    PRN --> PL["PolyLane"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 3: Spatial indexing mapping in `PartitionedRoadNetwork`.*

Sources: [highway_env/road/partitioned_road.py:15-59](), [docs/dynamics/road/procedural_generation.md:98-103]()

### Efficient Closest Lane Lookups
`get_closest_lane_index` restricts distance evaluations to lanes sharing proximal grid cells, significantly outperforming brute-force traversal across the full road graph [highway_env/road/partitioned_road.py:60-79]() (validated in benchmarks [tests/road/test_partitioned_road.py:14-35]()).

Sources: [highway_env/road/partitioned_road.py:60-79](), [tests/road/test_partitioned_road.py:14-35]()

---

## 3. Interactive Gameplay and Test Suite
The subsystem includes manual evaluation scripts and automated unit tests.

### Random Road Game Script
`scripts/random_road_game.py` spins up `random-road-v0` with a Pygame human rendering loop, translating `WASD` keyboard inputs into continuous acceleration and steering commands (`np.array([acceleration, steer])`) [scripts/random_road_game.py:1-89]().

Sources: [scripts/random_road_game.py:1-89]()

### Test Coverage
- **Environment Tests**: `tests/envs/test_randomroadenv.py` exercises step execution, collision handling, parking success, and truncation [tests/envs/test_randomroadenv.py:1-24]().
- **Partitioned Network Tests**: `tests/road/test_partitioned_road.py` runs comparative performance time trials verifying that `PartitionedRoadNetwork.get_closest_lane_index` executes faster than standard `RoadNetwork` search across varying network densities [tests/road/test_partitioned_road.py:1-91]().

Sources: [tests/envs/test_randomroadenv.py:1-24](), [tests/road/test_partitioned_road.py:1-91]()

---

# Page: Training Scripts and RL Integration

# Training Scripts and RL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/README.md](scripts/README.md)
- [scripts/highway_planning.ipynb](scripts/highway_planning.ipynb)
- [scripts/intersection_social_dqn.ipynb](scripts/intersection_social_dqn.ipynb)
- [scripts/sb3_highway_dqn.py](scripts/sb3_highway_dqn.py)
- [scripts/sb3_highway_dqn_cnn.py](scripts/sb3_highway_dqn_cnn.py)
- [scripts/sb3_highway_ppo.py](scripts/sb3_highway_ppo.py)
- [scripts/sb3_highway_ppo_transformer.py](scripts/sb3_highway_ppo_transformer.py)
- [scripts/sb3_racetracks_ppo.py](scripts/sb3_racetracks_ppo.py)
- [scripts/utils.py](scripts/utils.py)

</details>



This section provides an overview of the `scripts/` directory, which contains practical examples for training Reinforcement Learning (RL) agents, interactive tutorials, and validation benchmarks within the `highway-env` framework [scripts/README.md:1-37](). These scripts demonstrate integration with popular libraries like **Stable Baselines3 (SB3)** and the **rl-agents** research framework, covering algorithms such as DQN, PPO, and SAC, as well as specialized architectures like Social Attention, Hindsight Experience Replay (HER), and transformers [scripts/README.md:5-37]().

### RL Integration Ecosystem

The codebase is designed to be fully compatible with the Gymnasium API, allowing for seamless integration with external RL libraries. The following diagram illustrates how training scripts bridge the gap between environment definitions and agent implementations.

**Agent-Environment Interaction Flow**
```mermaid
graph TD
    subgraph "Training Scripts (scripts/)"
        SB3_DQN["sb3_highway_dqn.py"]
        SB3_PPO["sb3_highway_ppo.py"]
        Notebooks["Jupyter Notebooks"]
    end

    subgraph "External Libraries"
        SB3["Stable Baselines3"]
        RL_Agents["rl-agents"]
    end

    subgraph "highway-env Core"
        Gym_API["Gymnasium API"]
        Env["AbstractEnv Subclasses"]
    end

    SB3_DQN --> SB3
    SB3_PPO --> SB3
    Notebooks --> RL_Agents
    SB3 --> Gym_API
    RL_Agents --> Gym_API
    Gym_API --> Env
```
**Sources:** [scripts/sb3_highway_dqn.py:1-12](), [scripts/highway_planning.ipynb:27-30]()

---

### Stable Baselines3 Integration

The repository includes several standalone Python scripts that use **Stable Baselines3** to solve various driving tasks. These scripts serve as templates for defining models, setting up tensorboard logging, and implementing evaluation loops with video recording [scripts/sb3_highway_dqn.py:16-45]().

*   **DQN & PPO:** Basic implementations for `highway-fast-v0` using Multi-Layer Perceptrons (MLP) [scripts/sb3_highway_dqn.py:16-30](), [scripts/sb3_highway_ppo.py:19-30]().
*   **CNN Policies:** Example of using `GrayscaleObservation` to train a `CnnPolicy` directly from image data [scripts/sb3_highway_dqn_cnn.py:8-19]().
*   **Attention Mechanisms:** A specialized script for `EgoAttention` (Transformer-like) architectures that process the list of neighboring vehicles as a sequence [scripts/sb3_highway_ppo_transformer.py:112-126]().
*   **Continuous Control:** PPO implementation for the `racetrack-v0` environment [scripts/sb3_racetracks_ppo.py:16-27]().

For detailed configuration, model saving/loading patterns, and wrapper usage, see **[Stable Baselines3 Integration](#8.1)**.

**Sources:** [scripts/sb3_highway_dqn.py:35-42](), [scripts/sb3_highway_dqn_cnn.py:34-48](), [scripts/sb3_highway_ppo_transformer.py:166-187]()

---

### Jupyter Notebook Examples

The `scripts/` directory also hosts interactive notebooks that demonstrate advanced RL concepts and integration with the `rl-agents` library [scripts/README.md:1-37](). These notebooks are particularly useful for research-oriented workflows and Google Colab execution [scripts/README.md:1-37]().

| Notebook | Key Concept | Algorithm/Agent |
| :--- | :--- | :--- |
| `parking_her.ipynb` | Goal-conditioned RL | SB3 SAC + Hindsight Experience Replay [scripts/README.md:21-23]() |
| `highway_planning.ipynb` | Model-based planning | DeterministicPlannerAgent (OPD) [scripts/highway_planning.ipynb:59-65]() |
| `intersection_social_dqn.ipynb` | Social Attention | DQNAgent + Ego-Attention [scripts/intersection_social_dqn.ipynb:67-75]() |
| `parking_model_based.ipynb` | Dynamics Modeling | Model-based RL (Planning + Learning) [scripts/README.md:31-33]() |

For workflows involving goal-conditioned training, tree-search planning, and helper utilities from `scripts/utils.py`, see **[Jupyter Notebook Examples](#8.2)**.

**Sources:** [scripts/README.md:21-33](), [scripts/highway_planning.ipynb:59-65](), [scripts/intersection_social_dqn.ipynb:67-75]()

---

### Validation and Benchmark Scripts

In addition to training scripts and notebooks, the repository includes validation and regression testing utilities under `scripts/validate/` and `scripts/regression_test/`. These scripts are used to verify behavioral consistency across environment version updates and measure rendering performance (FPS benchmarking) [scripts/README.md:1-37]().

For details on neighbor detection comparisons, interpolation checks, and rendering performance benches, see **[Validation and Benchmark Scripts](#8.3)**.

**Sources:** [scripts/README.md:1-37]()

---

### Code Entity Mapping

The following diagram maps the training script components to the underlying codebase entities they manipulate.

**Training Script to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Script Components"
        Config["Config Dict"]
        Model["RL Model (DQN/PPO/SAC)"]
        Predict["model.predict()"]
    end

    subgraph "Code Entities"
        EnvClass["AbstractEnv"]
        ObsType["ObservationType"]
        ActType["ActionType"]
        Wrapper["RecordVideo / SubprocVecEnv"]
    end

    Config -- "defines" --> ObsType
    Config -- "defines" --> ActType
    Model -- "interacts with" --> EnvClass
    Predict -- "returns" --> ActType
    EnvClass -- "wrapped by" --> Wrapper
```
**Sources:** [scripts/sb3_highway_dqn.py:12-16](), [scripts/sb3_highway_dqn_cnn.py:11-19](), [scripts/sb3_highway_ppo.py:18-22]()

### Integration Patterns

Common patterns across these scripts include:
1.  **Environment Factory:** Using `gym.make` or `make_vec_env` to instantiate environments with specific `config` dictionaries [scripts/sb3_highway_dqn_cnn.py:8-22]().
2.  **Observation Customization:** Overriding default observations (e.g., to `GrayscaleObservation`) within the script to match policy requirements [scripts/sb3_highway_dqn_cnn.py:12-19]().
3.  **Visualization:** Using the `RecordVideo` wrapper and `env.render()` to generate MP4 files of agent performance [scripts/sb3_highway_dqn.py:40-55]().
4.  **Logging:** Integration with Tensorboard for monitoring training metrics like reward and loss [scripts/sb3_highway_dqn.py:29-30]().

**Sources:** [scripts/sb3_highway_dqn.py:29-44](), [scripts/sb3_highway_dqn_cnn.py:57-63](), [scripts/sb3_highway_ppo_transformer.py:11-13]()

---

# Page: Stable Baselines3 Integration

# Stable Baselines3 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/sb3_highway_dqn.py](scripts/sb3_highway_dqn.py)
- [scripts/sb3_highway_dqn_cnn.py](scripts/sb3_highway_dqn_cnn.py)
- [scripts/sb3_highway_ppo.py](scripts/sb3_highway_ppo.py)
- [scripts/sb3_highway_ppo_transformer.py](scripts/sb3_highway_ppo_transformer.py)
- [scripts/sb3_racetrack_oval_ppo.py](scripts/sb3_racetrack_oval_ppo.py)
- [scripts/sb3_racetracks_ppo.py](scripts/sb3_racetracks_ppo.py)

</details>



This page details the integration between `highway-env` and [Stable Baselines3 (SB3)](https://github.com/DLR-RM/stable-baselines3), a set of reliable implementations of reinforcement learning algorithms in PyTorch. Since `highway-env` follows the standard `gymnasium` interface, it is natively compatible with SB3's training workflows, including vectorization, callbacks, and various policy architectures.

## Overview of Training Scripts

The `scripts/` directory contains several reference implementations for training agents on different environments using SB3 algorithms like DQN and PPO.

### Value-Based Learning (DQN)
The `sb3_highway_dqn.py` script demonstrates training a Deep Q-Network on the `highway-fast-v0` environment [scripts/sb3_highway_dqn.py:12](). It uses an `MlpPolicy` with a custom architecture of two hidden layers of 256 units [scripts/sb3_highway_dqn.py:17-19]().

For vision-based tasks, `sb3_highway_dqn_cnn.py` configures the environment to use `GrayscaleObservation` [scripts/sb3_highway_dqn_cnn.py:12-19](). This transforms the state into a stacked set of 4 grayscale frames, which are then processed by SB3's `CnnPolicy` [scripts/sb3_highway_dqn_cnn.py:35]().

### Policy Gradient Methods (PPO)
Standard PPO training is implemented in `sb3_highway_ppo.py` for highway tasks, `sb3_racetracks_ppo.py` for the standard racetrack environment, and `sb3_racetrack_oval_ppo.py` for oval racetrack configurations [scripts/sb3_highway_ppo.py:18-19](); [scripts/sb3_racetracks_ppo.py:15](); [scripts/sb3_racetrack_oval_ppo.py:68]() [scripts/sb3_racetrack_oval_ppo.py:15-58](). These scripts frequently utilize `SubprocVecEnv` to parallelize environment execution across multiple CPU cores [scripts/sb3_highway_ppo.py:18](); [scripts/sb3_racetrack_oval_ppo.py:68]().

### Attention-Based Policies
The `sb3_highway_ppo_transformer.py` script provides a sophisticated example of using a custom `BaseFeaturesExtractor` to implement an **Ego-Attention** mechanism [scripts/sb3_highway_ppo_transformer.py:112-163](). This architecture is particularly suited for autonomous driving as it can handle a variable number of neighboring vehicles by computing attention scores between the ego-vehicle and others [scripts/sb3_highway_ppo_transformer.py:203-214]().

**Sources:** [scripts/sb3_highway_dqn.py](), [scripts/sb3_highway_ppo.py](), [scripts/sb3_highway_dqn_cnn.py](), [scripts/sb3_highway_ppo_transformer.py](), [scripts/sb3_racetracks_ppo.py](), [scripts/sb3_racetrack_oval_ppo.py]()

## System Architecture: SB3 to Code Entities

The following tables and diagrams map the conceptual RL components to the specific classes and functions used in the SB3 integration scripts.

### Training Pipeline and Policy Mapping
| Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Environment Factory** | `gym.make("highway-fast-v0")` | [scripts/sb3_highway_dqn.py:12]() |
| **Observation Wrapper** | `GrayscaleObservation` | [scripts/sb3_highway_dqn_cnn.py:13]() |
| **Algorithm Class** | `stable_baselines3.DQN` or `PPO` | [scripts/sb3_highway_dqn.py:3]() |
| **Feature Extraction** | `EgoAttention` | [scripts/sb3_highway_ppo_transformer.py:112]() |
| **Video Recording** | `gymnasium.wrappers.RecordVideo` | [scripts/sb3_highway_dqn.py:40]() |

### Data Flow Diagram
This diagram illustrates how the environment state flows through SB3 policies into actions.

Data Flow from HighwayEnv to SB3 Policy
```mermaid
graph TD
    subgraph "HighwayEnvSpace"
        ENV["AbstractEnv(highway-fast-v0)"]
        OBS_GEN["ObservationType(Kinematic/Grayscale)"]
    end

    subgraph "StableBaselines3Space"
        MODEL["SB3Algorithm(DQN/PPO)"]
        FE["FeaturesExtractor(Mlp/Cnn/EgoAttention)"]
        ACT["model.predict(obs)"]
    end

    ENV -->|RawState| OBS_GEN
    OBS_GEN -->|obs(Tensor/Array)| FE
    FE -->|LatentFeatures| MODEL
    MODEL --> ACT
    ACT -->|action| ENV
```
**Sources:** [scripts/sb3_highway_dqn.py:12-30](), [scripts/sb3_highway_dqn_cnn.py:12-20](), [scripts/sb3_highway_ppo_transformer.py:188-214]()

## Model Management and Recording

### Save and Load Patterns
Models are persisted using the standard SB3 `save` and `load` methods.
1. **Training**: The agent is trained using `model.learn()` and saved to a target path [scripts/sb3_highway_dqn.py:34-35]().
2. **Evaluation**: The model is reloaded using `DQN.load()` or `PPO.load()`, often associated with a new environment instance for testing [scripts/sb3_highway_dqn.py:39]().

### Video Recording
To visualize agent behavior, the scripts utilize the `RecordVideo` wrapper from Gymnasium. A common pattern across these integration scripts is to increase the `simulation_frequency` during recording to produce smoother videos (higher FPS) compared to the frequency used during training [scripts/sb3_highway_dqn.py:43]().

Video Recording Setup Lifecycle
```mermaid
graph LR
    subgraph "RecordingLifecycle"
        INIT["gym.make(render_mode='rgb_array')"]
        WRAP["RecordVideo(env,video_folder)"]
        CFG["env.unwrapped.config['simulation_frequency']=15"]
        LINK["env.unwrapped.set_record_video_wrapper(env)"]
    end
    INIT --> WRAP
    WRAP --> CFG
    CFG --> LINK
```
**Sources:** [scripts/sb3_highway_dqn.py:40-44](), [scripts/sb3_racetracks_ppo.py:38-41](), [scripts/sb3_racetrack_oval_ppo.py:87-91]()

## Custom Policy Architectures

### Ego-Attention Implementation
The `EgoAttention` module [scripts/sb3_highway_ppo_transformer.py:112]() is a key technical highlight for SB3 integration. It processes the observation by splitting it into "ego" and "others" components [scripts/sb3_highway_ppo_transformer.py:192-201]().

1. **Embeddings**: Both ego and neighboring vehicle features are passed through `MultiLayerPerceptron` embeddings [scripts/sb3_highway_ppo_transformer.py:182-183]().
2. **Attention**: The `EgoAttention` layer computes a weighted sum of neighbor features based on their relevance to the ego-vehicle state [scripts/sb3_highway_ppo_transformer.py:131-163]().
3. **Output**: The resulting feature vector is used by the PPO policy to sample actions.

### Vectorized Environments
For high-throughput training, `make_vec_env` is used alongside `SubprocVecEnv` [scripts/sb3_highway_ppo.py:18](); [scripts/sb3_racetrack_oval_ppo.py:68](). This allows the agent to collect experience from multiple environment instances simultaneously, which is critical for the convergence of PPO on complex driving scenarios like `racetrack-v0` and `racetrack-oval-v0` [scripts/sb3_racetracks_ppo.py:15-27](); [scripts/sb3_racetrack_oval_ppo.py:62-77]().

**Sources:** [scripts/sb3_highway_ppo_transformer.py:112-214](), [scripts/sb3_highway_ppo.py:16-30](), [scripts/sb3_racetracks_ppo.py:13-27](), [scripts/sb3_racetrack_oval_ppo.py:61-77]()

---

# Page: Jupyter Notebook Examples

# Jupyter Notebook Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/algorithms.md](docs/content/algorithms.md)
- [scripts/README.md](scripts/README.md)
- [scripts/highway_planning.ipynb](scripts/highway_planning.ipynb)
- [scripts/intersection_social_dqn.ipynb](scripts/intersection_social_dqn.ipynb)
- [scripts/parking_her.ipynb](scripts/parking_her.ipynb)
- [scripts/parking_model_based.ipynb](scripts/parking_model_based.ipynb)
- [scripts/sb3_highway_dqn.ipynb](scripts/sb3_highway_dqn.ipynb)
- [scripts/utils.py](scripts/utils.py)

</details>



The `highway-env` repository provides several Jupyter notebooks in the `scripts/` directory that demonstrate advanced Reinforcement Learning (RL) and planning techniques. These examples showcase integration with external libraries like Stable Baselines3 (SB3) and `rl-agents`, as well as custom model-based implementations and helper utilities like `scripts/utils.py`.

## Goal-Conditioned RL with HER

The `parking_her.ipynb` notebook demonstrates how to solve the `parking-v0` environment using **Hindsight Experience Replay (HER)** combined with **Soft Actor-Critic (SAC)** [scripts/parking_her.ipynb:12-15](). 

### Implementation Details
Because `parking-v0` is a goal-conditioned environment (returning a dictionary observation with `achieved_goal` and `desired_goal`), it is compatible with SB3's `HerReplayBuffer` [scripts/parking_her.ipynb:94-102]().

*   **Algorithm**: SAC with `MultiInputPolicy` to handle the dictionary observation space [scripts/parking_her.ipynb:96]().
*   **HER Strategy**: Uses the `future` goal selection strategy, sampling 4 additional goals for each transition [scripts/parking_her.ipynb:95]().
*   **Network Architecture**: A deep MLP with three hidden layers of 512 units each [scripts/parking_her.ipynb:102]().

### Data Flow for HER Training
The following diagram illustrates the interaction between the environment and the HER-enabled agent.

**Parking HER System Flow**
```mermaid
graph TD
    subgraph "Gymnasium Environment"
        ENV["parking-v0"]
        OBS["Observation Dict: observation, achieved_goal, desired_goal"]
    end

    subgraph "Stable Baselines3 Agent"
        SAC["SAC Algorithm"]
        HER["HerReplayBuffer"]
        POLICY["MultiInputPolicy"]
    end

    ENV -->|step| OBS
    OBS -->|store| HER
    HER -->|sample_with_relabelling| SAC
    SAC -->|update| POLICY
    POLICY -->|predict| ENV
```
Sources: [scripts/parking_her.ipynb:37-41](), [scripts/parking_her.ipynb:94-104]()

---

## Behavioural Planning (MCTS/OPD)

The `highway_planning.ipynb` notebook demonstrates trajectory planning using the **Optimistic Planning for Deterministic systems (OPD)** algorithm [scripts/highway_planning.ipynb:9-11](). This approach uses the environment as a model to perform tree searches.

### Implementation Details
*   **Agent**: Uses the `DeterministicPlannerAgent` from the `rl-agents` library [scripts/highway_planning.ipynb:58-65]().
*   **Simplification**: The environment is pre-processed using the `simplify` method via `env_preprocessors` to remove non-essential simulation overhead during planning [scripts/highway_planning.ipynb:61]().
*   **Configuration**: The agent is configured with a search `budget` of 50 and a discount factor `gamma` of 0.7 [scripts/highway_planning.ipynb:62-63]().

**OPD Planning Workflow**
```mermaid
graph LR
    subgraph "Planning Loop"
        AGENT["DeterministicPlannerAgent"]
        ENV_MODEL["Environment (Simplified)"]
        ACTION["agent.act(obs)"]
    end

    AGENT -->|Search Tree| ENV_MODEL
    ENV_MODEL -->|Simulated Transitions| AGENT
    AGENT --> ACTION
    ACTION -->|Execute| REAL_ENV["highway-fast-v0"]
```
Sources: [scripts/highway_planning.ipynb:54-70]()

---

## Social Attention DQN

The `intersection_social_dqn.ipynb` notebook focuses on the `intersection-v0` environment, where an agent must navigate complex traffic with multiple vehicles [scripts/intersection_social_dqn.ipynb:9]().

### Implementation Details
*   **Architecture**: Implements a **Social Attention** mechanism (Ego-Attention) that allows the agent to weigh the importance of surrounding vehicles differently [scripts/intersection_social_dqn.ipynb:50]().
*   **Agent Configuration**: Loads the `ego_attention_2h.json` configuration, which defines a DQN agent with an attention-based neural network [scripts/intersection_social_dqn.ipynb:71]().
*   **Trainer**: Uses the `Evaluation` class from `rl-agents` to manage the training loop and logging to Tensorboard [scripts/intersection_social_dqn.ipynb:64-76]().

Sources: [scripts/intersection_social_dqn.ipynb:60-76]()

---

## Model-Based Reinforcement Learning

The `parking_model_based.ipynb` notebook explores a pure model-based approach where the dynamics of the vehicle are learned from scratch through regression [scripts/parking_model_based.ipynb:19-23]().

### Workflow
1.  **Model Learning**: A neural network $f_\theta$ is trained to predict the next state $s_{t+1}$ given $(s_t, a_t)$ [scripts/parking_model_based.ipynb:20-21]().
2.  **Planning**: The learned model is used to compute an optimal trajectory by maximizing the known reward function over the predicted states $\hat{s}_t$ [scripts/parking_model_based.ipynb:22-23]().

### Motivation in Parking
*   **Dynamics vs. Policy**: The dynamics of a car (kinematic bicycle model) are simpler to learn than the complex, goal-dependent optimal policy required for parking [scripts/parking_model_based.ipynb:34-39]().
*   **Interpretability**: Model-based planning allows for safety checks of the intended trajectory before execution [scripts/parking_model_based.ipynb:47-48]().

**Model-Based Learning Architecture**
```mermaid
graph TD
    subgraph "Data Collection"
        RAND_ACT["Random Actions"]
        ENV["parking-v0"]
        BUFFER["Transition Buffer (s, a, s')"]
    end

    subgraph "Learning"
        MODEL["Dynamics Model (f_theta)"]
        LOSS["MSE Loss"]
    end

    subgraph "Control"
        PLANNER["CEMIPlanner / OPD"]
        EXEC["Environment Step"]
    end

    RAND_ACT --> ENV
    ENV --> BUFFER
    BUFFER --> LOSS
    LOSS -->|Optimize| MODEL
    MODEL --> PLANNER
    PLANNER --> EXEC
```
Sources: [scripts/parking_model_based.ipynb:12-48](), [scripts/parking_model_based.ipynb:146-154]()

---

## Standard DQN with Stable Baselines3

The `sb3_highway_dqn.ipynb` notebook serves as a standard reference for training a Deep Q-Network on `highway-fast-v0` using Stable Baselines3 [scripts/sb3_highway_dqn.ipynb:12-108]().

### Implementation Details
*   **Algorithm**: SB3's `DQN` with an `MlpPolicy` [scripts/sb3_highway_dqn.ipynb:94]().
*   **Network Architecture**: Two hidden layers of 256 units (`net_arch=[256, 256]`) [scripts/sb3_highway_dqn.ipynb:95]().
*   **Hyperparameters**: Learning rate `5e-4`, buffer size `15000`, target update interval `50`, and exploration fraction `0.7` [scripts/sb3_highway_dqn.ipynb:96-104]().

Sources: [scripts/sb3_highway_dqn.ipynb:94-108]()

---

## Utility Helpers (`scripts/utils.py`)

The `scripts/utils.py` module supplies shared helper functions used across notebooks for virtual display setup, video recording, and Jupyter/Colab video rendering [scripts/utils.py:1-36]().

### Key Functions and Classes
*   `Display`: Initializes an offscreen X11 virtual display (`Display(visible=0, size=(1400, 900))`) to enable headless rendering in cloud notebooks like Google Colab [scripts/utils.py:6-10]().
*   `record_videos(env, video_folder="videos")`: Wraps a Gymnasium environment with `RecordVideo` and hooks into the unwrapped environment via `set_record_video_wrapper` to capture simulation rollouts [scripts/utils.py:13-21]().
*   `show_videos(path="videos")`: Searches for generated `.mp4` recordings, encodes them in base64, and embeds HTML video player components directly into the IPython/Jupyter notebook output [scripts/utils.py:24-36]().

**Utility Video Pipeline Architecture**
```mermaid
graph TD
    subgraph "Environment Setup"
        DISP["Display (Headless Xvfb)"]
        ENV["gym.make(..., render_mode='rgb_array')"]
    end

    subgraph "scripts/utils.py"
        REC["record_videos()"]
        SHOW["show_videos()"]
    end

    DISP --> ENV
    ENV -->|Wrapped| REC
    REC -->|Writes MP4| DISK["videos/ directory"]
    DISK --> SHOW
    SHOW -->|IPython HTML Display| NOTEBOOK["Jupyter / Colab Output"]
```
Sources: [scripts/utils.py:1-36]()

---

## Comparison of Approaches

| Notebook | Environment | Agent/Algorithm | Key Feature |
| :--- | :--- | :--- | :--- |
| `parking_her.ipynb` | `parking-v0` | SAC + HER | Goal-conditioned RL with relabeling |
| `highway_planning.ipynb` | `highway-fast-v0` | OPD (MCTS) | Deterministic tree search planning |
| `intersection_social_dqn.ipynb` | `intersection-v0` | DQN + Attention | Relational modeling of traffic |
| `parking_model_based.ipynb` | `parking-v0` | Learned Dynamics | Planning with a regressed model |
| `sb3_highway_dqn.ipynb` | `highway-fast-v0` | SB3 DQN | Standard tabular/MLP value-based RL |

Sources: [scripts/parking_her.ipynb:12](), [scripts/highway_planning.ipynb:11](), [scripts/intersection_social_dqn.ipynb:9](), [scripts/parking_model_based.ipynb:12](), [scripts/sb3_highway_dqn.ipynb:12]()

---

# Page: Validation and Benchmark Scripts

# Validation and Benchmark Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dynamics/road/neighbour_vehicles.md](docs/dynamics/road/neighbour_vehicles.md)
- [scripts/regression_test/bench_render_fps.py](scripts/regression_test/bench_render_fps.py)
- [scripts/validate/compare_interp1d.py](scripts/validate/compare_interp1d.py)
- [scripts/validate/compare_neighbour_detection.py](scripts/validate/compare_neighbour_detection.py)
- [tests/road/test_spline.py](tests/road/test_spline.py)

</details>



## Purpose and Scope

This page documents the validation, correctness checking, and performance benchmarking scripts located under `scripts/validate/` and `scripts/regression_test/`. These tools ensure behavioral parity across environment versions, validate high-performance numerical replacements (such as custom interpolators versus SciPy), and track rendering performance regressions across headless, offscreen, and onscreen display modes.

Sources: `scripts/validate/compare_neighbour_detection.py` [scripts/validate/compare_neighbour_detection.py:1-12](), `scripts/validate/compare_interp1d.py` [scripts/validate/compare_interp1d.py:1-8](), `scripts/regression_test/bench_render_fps.py` [scripts/regression_test/bench_render_fps.py:1-16]()

---

## 1. Neighbour Search Validation (`compare_neighbour_detection.py`)

The script `scripts/validate/compare_neighbour_detection.py` provides a side-by-side Pygame visualization comparing legacy (pre-1.12) same-segment neighbour searches against updated connected-lane searches [scripts/validate/compare_neighbour_detection.py:1-12](), [docs/dynamics/road/neighbour_vehicles.md:10-18]().

### Problem Context & Version Mapping

Before version 1.12, `Road.neighbour_vehicles()` only searched the current lane segment [docs/dynamics/road/neighbour_vehicles.md:10-14](). Vehicles on adjacent connected segments were invisible, creating incorrect behavior near segment boundaries [docs/dynamics/road/neighbour_vehicles.md:16-18](). To preserve reproducibility, legacy IDs retain same-segment searches, while new versions enable connected-lane searches via `ConnectedLaneNeighboursMixin` [docs/dynamics/road/neighbour_vehicles.md:38-44]().

| Environment Family | Legacy (Same-Segment) ID | Connected-Lane ID |
|---|---|---|
| `exit` | `exit-v0` [docs/dynamics/road/neighbour_vehicles.md:55]() | `exit-v1` [docs/dynamics/road/neighbour_vehicles.md:55]() |
| `merge` | `merge-v0` [docs/dynamics/road/neighbour_vehicles.md:56]() | `merge-v1` [docs/dynamics/road/neighbour_vehicles.md:56]() |
| `roundabout` | `roundabout-v0` [docs/dynamics/road/neighbour_vehicles.md:57]() | `roundabout-v1` [docs/dynamics/road/neighbour_vehicles.md:57]() |
| `racetrack` | `racetrack-v0` [docs/dynamics/road/neighbour_vehicles.md:58]() | `racetrack-v1` [docs/dynamics/road/neighbour_vehicles.md:58]() |
| `intersection` | `intersection-v0` [docs/dynamics/road/neighbour_vehicles.md:60]() | `intersection-v2` [docs/dynamics/road/neighbour_vehicles.md:60]() |

Sources: `docs/dynamics/road/neighbour_vehicles.md` [docs/dynamics/road/neighbour_vehicles.md:1-65]()

### Implementation and Data Flow

The validation tool centers around the `DualEnvReplay` class, which synchronizes two environment instances under identical action sequences and random seeds [scripts/validate/compare_neighbour_detection.py:76-117]().

```mermaid
graph TD
    A["UserCommand"] -->|"--env"| B["DualEnvReplay"]
    B -->|reset(seed)| C["AbstractEnv_v0"]
    B -->|reset(seed)| D["AbstractEnv_v1"]
    C -->|step(action)| E["LegacySegmentSearch"]
    D -->|step(action)| F["ConnectedLaneNeighboursMixin"]
    E --> G["PygameRendererLeft"]
    F --> H["PygameRendererRight"]

    subgraph CodeEntitySpace
        B["DualEnvReplay"]
        C["AbstractEnv"]
        D["AbstractEnv"]
        F["ConnectedLaneNeighboursMixin"]
    end
```
*Diagram 1: Control flow mapping between `DualEnvReplay` and synchronized environment instances.*

Sources: `scripts/validate/compare_neighbour_detection.py` [scripts/validate/compare_neighbour_detection.py:76-160]()

### Key Classes and Functions

- `DualEnvReplay`: Synchronizes two environments, maintaining a rolling buffer of actions to support stepping forward, rewinding (`rewind()`), unwinding (`unwind()`), and episode looping (`complete_loop_and_reset()`) [scripts/validate/compare_neighbour_detection.py:76-160]().
- `ENV_VERSIONS`: Mapping dictionary linking environment shortnames to their legacy and updated version IDs [scripts/validate/compare_neighbour_detection.py:33-48]().
- `main()`: Parses command-line arguments (`--env`, `--fixed-seed`, `--steps`, `--patch`, `--validate`) and runs the Pygame event loop [scripts/validate/compare_neighbour_detection.py:161-208]().

Sources: `scripts/validate/compare_neighbour_detection.py` [scripts/validate/compare_neighbour_detection.py:33-208]()

---

## 2. Interpolation Performance & Correctness (`compare_interp1d.py`)

The script `scripts/validate/compare_interp1d.py` benchmarks and validates `highway_env.road.spline.numpy_interp1d` against `scipy.interpolate.interp1d` with `fill_value="extrapolate"` [scripts/validate/compare_interp1d.py:1-8]().

### Benchmark Design

The script evaluates performance across multiple dimensions:
1. **Correctness Validation (`validate_correctness`)**: Asserts `np.testing.assert_allclose` between NumPy and SciPy interpolator outputs across various data and query sizes with `atol=1e-10` [scripts/validate/compare_interp1d.py:80-101]().
2. **Construction Time (`bench_construction`)**: Measures time required to instantiate interpolators across `DATA_SIZES = [2, 10, 100, 1_000, 10_000]` over `100_000` repetitions [scripts/validate/compare_interp1d.py:11-49]().
3. **Evaluation Time (`bench_evaluation`)**: Measures evaluation latency across combinations of `DATA_SIZES` and `QUERY_SIZES` [scripts/validate/compare_interp1d.py:11-78]().

Sources: `scripts/validate/compare_interp1d.py` [scripts/validate/compare_interp1d.py:1-107](), `tests/road/test_spline.py` [tests/road/test_spline.py:28-167]()

---

## 3. Rendering Performance Regression Testing (`bench_render_fps.py`)

The script `scripts/regression_test/bench_render_fps.py` measures wall-clock frames-per-second (FPS) across environments for different rendering configurations [scripts/regression_test/bench_render_fps.py:1-16]().

### Render Modes and Execution Flow

Three rendering configurations are benchmarked (`RENDER_MODES`) [scripts/regression_test/bench_render_fps.py:44-48]():
1. `None` (headless, offscreen `True`) [scripts/regression_test/bench_render_fps.py:45]()
2. `"rgb_array"` (offscreen `True`, calls `env.render()`) [scripts/regression_test/bench_render_fps.py:46]()
3. `"human"` (onscreen display, offscreen `False`) [scripts/regression_test/bench_render_fps.py:47]()

```mermaid
graph TD
    A["CLIArguments"] -->|"--envs --steps --repeat"| B["main"]
    B -->|iterates| C["bench_render_mode"]
    C -->|sets env var| D["OFFSCREEN_RENDERING"]
    C -->|repeats| E["run_episode"]
    E -->|gym.make| F["AbstractEnv"]
    F -->|step & render| G["PygameSurfaceBuffer"]
    E -->|measures time| H["perf_counter"]
    B -->|serializes JSON| I["bench_render_fps.json"]

    subgraph CodeEntitySpace
        B["main"]
        C["bench_render_mode"]
        E["run_episode"]
        F["AbstractEnv"]
    end
```
*Diagram 2: Execution flow of rendering benchmarks and result serialization.*

Sources: `scripts/regression_test/bench_render_fps.py` [scripts/regression_test/bench_render_fps.py:55-194]()

### Data Output and Structure

Results are stored under `scripts/regression_test/results/bench_render_fps.json` [scripts/regression_test/bench_render_fps.py:35-36](). The output JSON structure includes metadata (`platform`, `python`, `numpy`, `seed`, `timestamp`) and a list of performance dictionaries containing `mean_fps`, `std_fps`, `min_fps`, `max_fps`, and `mean_elapsed_s` [scripts/regression_test/bench_render_fps.py:110-121, 174-185]().

Sources: `scripts/regression_test/bench_render_fps.py` [scripts/regression_test/bench_render_fps.py:35-190]()

---

# Page: Testing and CI/CD Infrastructure

# Testing and CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [tests/envs/test_actions.py](tests/envs/test_actions.py)
- [tests/envs/test_env_preprocessors.py](tests/envs/test_env_preprocessors.py)
- [tests/envs/test_time.py](tests/envs/test_time.py)
- [tests/graphics/test_render.py](tests/graphics/test_render.py)

</details>



This section provides an overview of the verification and deployment mechanisms for `highway-env`. The infrastructure is designed to ensure Gymnasium API compliance, physical simulation accuracy, and robust delivery through automated pipelines.

The infrastructure is divided into three primary domains:
1.  **Test Suite**: A comprehensive set of `pytest` modules covering environment logic, vehicle dynamics, observations, actions, rendering, and preprocessors [.github/workflows/build.yml:50-51](), [tests/graphics/test_render.py:11-23](), [tests/envs/test_actions.py:11-27]().
2.  **Build, Packaging, and CI Workflows**: GitHub Actions workflows and configuration files (`pyproject.toml`, `.github/workflows/build.yml`) that manage dependency resolution, cross-version testing, and coverage gates [.github/workflows/build.yml:23-51]().
3.  **Documentation Site and Contribution Process**: Sphinx-based documentation tree and contribution guidelines.

For detailed information, refer to the child pages:
- [Test Suite](#9.1)
- [Build, Packaging, and CI Workflows](#9.2)
- [Documentation Site and Contribution Process](#9.3)

### System Overview Diagram

The following diagram illustrates the relationship between the codebase, the testing framework, and the CI/CD pipeline.

**CI/CD and Testing Flow**
```mermaid
graph TD
    subgraph "Local Development"
        ["pyproject.toml"] --> ["uv sync"]
        ["Source Code"] --> ["pytest"]
    end

    subgraph "GitHub Actions CI"
        ["build.yml"] --> ["MatrixPythonVersions"]
        ["MatrixPythonVersions"] --> ["pytest --cov"]
    end

    subgraph "Distribution"
        ["pyproject.toml"] --> ["BuildSystem"]
    end

    ["Source Code"] -- "Push/PR" --> ["GitHubActionsCI"]
```
**Sources:** [.github/workflows/build.yml:1-51]()

---

### Test Suite

The test suite is located in the `tests/` directory and utilizes `pytest`. It focuses on validating that environments adhere to the Gymnasium interface and that physical and rendering behaviors remain stable.

Key components include:
*   **Environment and Action Testing**: Validating action spaces, rendering output shapes, and Gymnasium compliance [tests/envs/test_actions.py:11-27](), [tests/graphics/test_render.py:11-23]().
*   **Environment Preprocessors**: Testing wrapper extensions and helper pipelines [tests/envs/test_env_preprocessors.py:9-26]().
*   **Performance and Timing**: Benchmarking execution speed ratios via `test_running_time()` [tests/envs/test_time.py:27-40]().

For a detailed breakdown, see **[Test Suite](#9.1)**.

**Testing Entity Map**
```mermaid
graph LR
    subgraph "Test Modules"
        ["test_render.py"] --> ["test_render"]
        ["test_actions.py"] --> ["test_action_type"]
        ["test_env_preprocessors.py"] --> ["test_preprocessors"]
        ["test_time.py"] --> ["test_running_time"]
    end

    subgraph "Code Entities"
        ["test_render"] -.-> ["gym.make"]
        ["test_action_type"] -.-> ["AbstractEnv"]
        ["test_preprocessors"] -.-> ["AbstractEnv"]
        ["test_running_time"] -.-> ["timeit"]
    end
```
**Sources:** [tests/graphics/test_render.py:11-23](), [tests/envs/test_actions.py:19-27](), [tests/envs/test_env_preprocessors.py:9-26](), [tests/envs/test_time.py:27-40]()

---

### Build, Packaging, and CI Workflows

The project uses modern Python packaging standards with `uv` and GitHub Actions to automate the lifecycle of the software across multiple operating systems and Python versions (`3.10` through `3.14`) [.github/workflows/build.yml:21-36]().

*   **Dependency Management**: Defined with groups (e.g., test dependencies) resolved via `uv sync --group test` [.github/workflows/build.yml:49]().
*   **Continuous Integration**: The `build.yml` workflow executes the test suite with coverage reporting (`pytest -n logical --cov=./ --cov-report=xml`) on push and pull requests [.github/workflows/build.yml:3-13](), [.github/workflows/build.yml:51]().

For details on configuration files and specific workflow steps, see **[Build, Packaging, and CI Workflows](#9.2)**.

**Sources:** [.github/workflows/build.yml:1-51]()

---

### Documentation Site and Contribution Process

Documentation is maintained using Sphinx within the `docs/` tree, covering environments, dynamics, observations, actions, rewards, and graphics. Contribution guidelines, issue templates, and automated dependency updates via Dependabot coordinate community involvement.

For details, see **[Documentation Site and Contribution Process](#9.3)**.

**Sources:** [tests/envs/test_env_preprocessors.py:9-26]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/__init__.py](highway_env/__init__.py)
- [highway_env/envs/__init__.py](highway_env/envs/__init__.py)
- [tests/envs/test_actions.py](tests/envs/test_actions.py)
- [tests/envs/test_env_preprocessors.py](tests/envs/test_env_preprocessors.py)
- [tests/envs/test_gym.py](tests/envs/test_gym.py)
- [tests/envs/test_multiprocessing.py](tests/envs/test_multiprocessing.py)
- [tests/envs/test_time.py](tests/envs/test_time.py)
- [tests/graphics/test_render.py](tests/graphics/test_render.py)
- [tests/road/test_road.py](tests/road/test_road.py)
- [tests/vehicle/test_control.py](tests/vehicle/test_control.py)
- [tests/vehicle/test_dynamics.py](tests/vehicle/test_dynamics.py)

</details>



The Test Suite ensures the reliability, API compliance, and physical correctness of the autonomous driving environments in `highway-env`. Spanning low-level vehicle dynamics, road geometry, spatial partitioning, procedural generation, rendering pipelines, and high-level Gymnasium API compatibility, the suite is built with `pytest` and validates the complete simulation pipeline across multiple subsystems.

---

## 1. Environment and API Testing (`tests/envs`)

The environment test suite verifies that all registered environments adhere strictly to the Gymnasium API, support vectorization and dynamic configuration, handle multiprocessing without import leaks, and process preprocessor utilities correctly.

### 1.1. Gymnasium API Compliance
The test suite utilizes `gymnasium.utils.env_checker.check_env` to validate lifecycle compliance across all registered environment IDs [tests/envs/test_gym.py:17-58](). It automatically catches and filters expected warnings, such as infinite observation space bounds or deprecation notices for legacy environment versions (`exit-v0`, `merge-v0`, `racetrack-v0`, `roundabout-v0`, `u-turn-v0`, and `intersection-v0/-v1`) [tests/envs/test_gym.py:24-47](). Additionally, `test_env_step` samples actions from the environment's action space and ensures returned observations conform to the observation space bounds [tests/envs/test_gym.py:83-94]().

### 1.2. Vectorization, Reset Options, and Multiprocessing
*   **Vectorization & Info dtypes**: Environments are tested with `gym.vector.SyncVectorEnv` to guarantee compatibility with vectorized RL loops. A specific check asserts that the `info` dictionary (e.g., `"speed"`) retains floating-point dtypes across steps and auto-resets [tests/envs/test_gym.py:155-179]().
*   **Reset Options**: The suite validates dynamic configuration overrides via `env.reset(options={"config": {"duration": ...}})` without re-instantiating the environment [tests/envs/test_gym.py:97-106]().
*   **Multiprocessing**: `tests/envs/test_multiprocessing.py` verifies that environments can be created inside subprocesses using `forkserver` or `spawn` start methods via Gymnasium's `module:env_name` syntax, ensuring that subprocesses successfully import and register environments on demand [tests/envs/test_multiprocessing.py:1-59]().

### 1.3. Preprocessors and Wrappers
The test suite validates programmatic state modification and environment simplification utilities defined on `AbstractEnv` [tests/envs/test_env_preprocessors.py:9-26]().

| Preprocessor Method | Purpose |
| :--- | :--- |
| `simplify()` | Reduces environment complexity for rapid evaluation [tests/envs/test_env_preprocessors.py:11](). |
| `change_vehicles(type)` | Swaps traffic vehicle classes dynamically (e.g., to `IDMVehicle`) [tests/envs/test_env_preprocessors.py:12](). |
| `set_preferred_lane(lane)` | Configures preferred driving lanes [tests/envs/test_env_preprocessors.py:13](). |
| `randomize_behavior()` | Randomizes driver parameters for traffic vehicles [tests/envs/test_env_preprocessors.py:17](). |

Sources: [tests/envs/test_gym.py:1-179](), [tests/envs/test_env_preprocessors.py:1-26](), [tests/envs/test_multiprocessing.py:1-59]()

---

## 2. Road Network and Geometry Testing (`tests/road`)

Road network tests validate graph connectivity, lane transformations, polygonal approximations, spatial partitioning, and neighbour vehicle detection.

### 2.1. Road Network, Splines, and Polylanes
The `tests/road/test_road.py` file tests graph routing and geometric lane representations:
*   **Network Graphs**: Validates that vehicles correctly resolve their `lane_index` within graph structures like a diamond-shaped test network [tests/road/test_road.py:10-28]().
*   **PolyLane Approximation**: Samples centreline and boundary points from a `CircularLane` and instantiates a `PolyLane` approximation, verifying that piecewise linear sampling stays within a strict $0.7\text{m}$ tolerance of the original geometry [tests/road/test_road.py:49-132]().
*   **Config Serialization**: Tests roundtrip serialization using `RoadNetwork.to_config()` and `RoadNetwork.from_config()` [tests/road/test_road.py:43-47]().

### 2.2. Neighbour Detection and Connected Lanes
Connected-lane neighbour variants are verified in `test_gym.py`, ensuring that environment specs with `neighbour_vehicles_connected_lanes=True` correctly configure the `Road` instance to evaluate neighbourhood relationships across connecting lane boundaries [tests/envs/test_gym.py:124-140]().

Sources: [tests/road/test_road.py:1-132](), [tests/envs/test_gym.py:124-140]()

---

## 3. Vehicle Models, Dynamics, Control, and Uncertainty (`tests/vehicle`)

Vehicle tests cover kinematic stepping, closed-loop controller stabilization, collision detection mechanics, and robust control behavior.

### 3.1. Kinematics, Dynamics, and Control
*   **Kinematic Stepping**: `tests/vehicle/test_dynamics.py` verifies kinematic integration, ensuring a vehicle moving at $20\text{m/s}$ travels precisely $40\text{m}$ in $2\text{seconds}$ [tests/vehicle/test_dynamics.py:11-18]().
*   **Collision Detection**: Validates the two-pass collision system, ensuring `Obstacle` objects trigger vehicle crashes while `Landmark` objects register hits without stopping movement [tests/vehicle/test_dynamics.py:53-73]().
*   **Closed-Loop Control**: `tests/vehicle/test_control.py` tests `ControlledVehicle` PID controllers, verifying lateral lane changes (e.g., `LANE_RIGHT`) and longitudinal speed adjustments (`FASTER`) converge properly [tests/vehicle/test_control.py:21-54]().

### Simulation Validation Architecture
The following diagram illustrates how physical concepts map to code entities and test modules:

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Physics["Vehicle Kinematics & Physics"]
        RoadMap["Road Network Topology"]
        Collision["Collision & Obstacle Logic"]
        Control["PID Controller & Behaviors"]
    end

    subgraph "Code Entity Space"
        VehicleClass["highway_env.vehicle.kinematics.Vehicle"]
        RoadNet["highway_env.road.road.RoadNetwork"]
        CollCheck["Vehicle.handle_collisions"]
        PIDCtrl["highway_env.vehicle.controller.ControlledVehicle"]
    end

    subgraph "Test Suite Modules"
        DynTest["tests/vehicle/test_dynamics.py"]
        RoadTest["tests/road/test_road.py"]
        CtrlTest["tests/vehicle/test_control.py"]
    end

    Physics --> VehicleClass
    VehicleClass --> DynTest
    
    RoadMap --> RoadNet
    RoadNet --> RoadTest
    
    Collision --> CollCheck
    CollCheck --> DynTest
    
    Control --> PIDCtrl
    PIDCtrl --> CtrlTest
```

Sources: [tests/vehicle/test_dynamics.py:1-73](), [tests/vehicle/test_control.py:1-54](), [tests/road/test_road.py:1-132]()

---

## 4. Rendering and Graphics Testing (`tests/graphics`)

The rendering test suite in `tests/graphics/test_render.py` validates the `pygame`-based rendering pipeline, offscreen rendering modes, observation visualizers, and spatial sensor drawing calculations.

### 4.1. Render Modes and Offscreen Grayscale
*   **RGB Array Rendering**: Asserts that `env.render()` with `render_mode="rgb_array"` returns a NumPy array matching shape `(screen_height, screen_width, 3)` [tests/graphics/test_render.py:11-23]().
*   **Grayscale Observation Stacking**: Tests offscreen rendering coupled with `GrayscaleObservation`, validating that returned observation tensors have the correct stacked shape `(stack_size, width, height)` [tests/graphics/test_render.py:25-50]().
*   **Lidar Observation Rendering**: Validates sector drawing across various cell counts (e.g., `cells=3, 16, 60, 61, 62, 123`), preventing index errors during angular step accumulations [tests/graphics/test_render.py:52-74]().

### Action-Observation Lifecycle Data Flow
The sequence below details the validation flow between actions, environment steps, and observation generation:

```mermaid
sequenceDiagram
    participant T as test_action_type
    participant E as gym.make(highway-v0)
    participant A as ActionType (Continuous/Discrete)
    participant O as ObservationType (Lidar/Kinematic)

    T->>E: reset(seed=0)
    E->>A: action_factory(config)
    T->>E: env.step(action)
    E->>A: act(action)
    E->>E: _simulate(dt)
    E->>O: observe()
    O-->>T: return observation array
    Note over T: assert observation_space.contains(obs)
```

Sources: [tests/graphics/test_render.py:1-74](), [tests/envs/test_actions.py:1-68]()

---

## 5. Performance and Timing (`tests/envs/test_time.py`)

To prevent performance regressions, `tests/envs/test_time.py` monitors simulation throughput using `timeit` [tests/envs/test_time.py:1-43](). 

The test computes a **Real-Time Ratio**:
$$\text{Ratio} = \frac{\text{Simulated Time}}{\text{Wall-Clock Time}}$$

Environments such as `highway-v0`, `highway-fast-v0`, and `parking-v0` are evaluated against a minimum ratio threshold of $0.5$, ensuring the simulation speed remains viable for reinforcement learning training workflows [tests/envs/test_time.py:27-40]().

Sources: [tests/envs/test_time.py:1-43]()

---

# Page: Build, Packaging, and CI Workflows

# Build, Packaging, and CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build-docs-dev.yml](.github/workflows/build-docs-dev.yml)
- [.github/workflows/build-docs-version.yml](.github/workflows/build-docs-version.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/coverage-diff.yml](.github/workflows/coverage-diff.yml)
- [.github/workflows/coverage-total.yml](.github/workflows/coverage-total.yml)
- [.github/workflows/manual-build-docs-version.yml](.github/workflows/manual-build-docs-version.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Justfile](Justfile)
- [README.md](README.md)
- [docs/faq.md](docs/faq.md)
- [docs/installation.md](docs/installation.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [uv.lock](uv.lock)

</details>



This page details the infrastructure supporting the `highway-env` lifecycle, including dependency management via `pyproject.toml` and `uv.lock` dependency groups, dynamic versioning in `setup.py`, pre-commit hooks, Justfile targets, and the GitHub Actions automation pipelines (including `build.yml`, `pre-commit`, `publish`, code coverage gates, and documentation build/version workflows).

---

## Project Configuration and Dependency Groups

The project uses `pyproject.toml` as the primary configuration hub for build systems and metadata, adhering to modern PEP 517/518 standards [pyproject.toml:1-3]().

### Core Dependencies
The environment relies on several key scientific and simulation libraries:
*   **Gymnasium**: The core RL interface (`gymnasium>=1.0.0a2`) [pyproject.toml:30]().
*   **Farama Notifications**: Notification system (`farama-notifications>=0.0.1`) [pyproject.toml:31]().
*   **NumPy**: Numerical computation (`numpy>=1.23.0`) [pyproject.toml:32]().
*   **Pygame-ce**: Community edition of pygame for rendering (`pygame-ce>=2.1.3`) [pyproject.toml:33]().
*   **Matplotlib & Pandas**: Data visualization and tabular analysis [pyproject.toml:34-35]().
*   **Noise**: Perlin noise generation (`noise>=1.2.2`) [pyproject.toml:36]().

### `uv` Dependency Groups and Optional Extras
`pyproject.toml` defines modern dependency groups (`[dependency-groups]`) used alongside `uv.lock` for deterministic local and CI installations:
*   **`test`**: Includes `diff-cover`, `pytest`, `pytest-cov`, `pytest-xdist`, and `scipy` [pyproject.toml:60-67](). Also exposed as a legacy optional dependency extra `testing` [pyproject.toml:40-47]().
*   **`docs`**: Includes documentation generation tools such as `sphinx`, `sphinx-autobuild`, `myst-parser`, `celshast`, `sphinx_github_changelog`, `sphinxcontrib-bibtex`, `ipykernel`, and `jupyter-sphinx` [pyproject.toml:68-77]().
*   **`style`**: Includes `pre-commit`, `ruff`, `ty`, and `tqdm` [pyproject.toml:78-83]().
*   **`dev`**: Combines `test`, `docs`, and `style` groups [pyproject.toml:84-88]().

### Package Discovery
The build system uses `setuptools` to automatically discover packages under `highway_env` and its subpackages [pyproject.toml:93-94]().

**Sources:** [pyproject.toml:1-88](), [pyproject.toml:93-95]()

---

## Dynamic Versioning and Setup

While `pyproject.toml` handles static metadata, `setup.py` is maintained to support editable installations (`pip install -e .`) [setup.py:1-3]().

### Version Extraction
The project version is defined dynamically to maintain a single source of truth. The `get_version()` function in `setup.py` parses `highway_env/__init__.py` to extract the `__version__` string [setup.py:13-21](). This version is passed to the `setup()` call [setup.py:24]().

**Build Metadata and Version Flow**

**Title: "Version and Metadata Aggregation Flow"**
```mermaid
graph TD
    subgraph "Source Files"
        INIT["highway_env/__init__.py"]
        PYPROJ["pyproject.toml"]
    end

    subgraph "Build Logic"
        S_PY["setup.py"]
        FUNC["get_version()"]
    end

    INIT -- "__version__ string" --> FUNC
    FUNC -- "return version" --> S_PY
    PYPROJ -- "dependencies & metadata" --> S_PY
    S_PY -- "pip install -e" --> DEV["Editable Environment"]
```
**Sources:** [setup.py:1-24](), [pyproject.toml:5-37]()

---

## Pre-Commit Configuration and Code Style

The project enforces strict code quality standards via `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-56]().

### Pre-Commit Hooks
*   **File checks**: Symlink validation, trailing whitespace removal, end-of-file fixing, YAML/TOML/AST syntax verification, and large file exclusions [.pre-commit-config.yaml:7-15]().
*   **Line endings**: Enforces LF line endings for scripts/code/configs and CRLF specifically for batch files [.pre-commit-config.yaml:16-21]().
*   **Codespell**: Checks for common spelling mistakes [.pre-commit-config.yaml:27-32]().
*   **Flake8**: Linting with complexity and line-length limits [.pre-commit-config.yaml:33-43]().
*   **Pyupgrade**: Automatically upgrades syntax for modern Python versions [.pre-commit-config.yaml:44-48]().
*   **Isort & Black**: Import sorting and PEP 8 formatting [.pre-commit-config.yaml:49-56]().

**Sources:** [.pre-commit-config.yaml:1-56](), [pyproject.toml:98-128]()

---

## Continuous Integration (CI) Workflows

GitHub Actions pipelines automate testing, linting, code coverage gates, and package publishing.

### Automated Testing (`build.yml`)
The build workflow triggers on pushes and pull requests targeting `main` (filtered by path changes) [.github/workflows/build.yml:3-14]().
*   **Matrix Strategy**: Executes across a matrix of OS and Python versions, supporting Linux (`ubuntu-latest` with Python 3.10–3.14), Windows (`windows-latest` with Python 3.10, 3.14), and macOS (`macos-latest` with Python 3.10, 3.14) [.github/workflows/build.yml:21-36]().
*   **OS Dependencies**: Installs SDL2 development libraries, FreeType, and PortMidi on Linux for pygame rendering [.github/workflows/build.yml:39-43]().
*   **Test Execution**: Synchronizes dependencies via `uv sync --group test` and runs `pytest` with `pytest-xdist` (`-n logical`) and coverage reporting (`--cov=./ --cov-report=xml`) [.github/workflows/build.yml:44-51]().

### Pre-commit CI (`pre-commit.yml`)
Runs `pre-commit run --all-files` via `uv` on pull requests and pushes [.github/workflows/pre-commit.yml:3-21]().

### Publishing Workflow (`publish.yml`)
Managed by `publish.yml`, building distributions via `uv build` and publishing to PyPI upon GitHub release publication [.github/workflows/publish.yml:7-58]().

**CI and Packaging Pipeline Architecture**

**Title: "CI and Publishing Pipeline Architecture"**
```mermaid
graph TD
    subgraph "Triggers"
        PR["Pull Request / Push"]
        REL["GitHub Release Published"]
    end

    subgraph "Workflows"
        BW["build.yml (Matrix Test)"]
        PC["pre-commit.yml"]
        PW["publish.yml (build-wheels & publish)"]
    end

    PR --> BW
    PR --> PC
    REL --> PW

    BW -- "uv run pytest" --> TEST["Pytest + Coverage"]
    PC -- "pre-commit run" --> STYLE["Linter & Format Checks"]
    PW -- "uv build & pypa publish" --> PYPI["PyPI Registry"]
```
**Sources:** [.github/workflows/build.yml:1-51](), [.github/workflows/pre-commit.yml:1-21](), [.github/workflows/publish.yml:1-58]()

---

## Documentation Build and Version Workflows

The documentation site is built with Sphinx and hosted on GitHub Pages.

### Documentation Workflows
*   **`build-docs-dev.yml`**: Builds the documentation website for `main` pushes or PRs touching docs/source files using Sphinx with `dirhtml` format, handles `404.html` redirection via `docs/scripts/move_404.py`, and deploys to GitHub Pages under `main` [.github/workflows/build-docs-dev.yml:1-54]().
*   **`build-docs-version.yml`**: Automatically triggers on version tags (`v*.*`), extracting the tag name and deploying documentation to a version-specific folder on GitHub Pages [.github/workflows/build-docs-version.yml:1-59]().
*   **`manual-build-docs-version.yml`**: Allows manual dispatch (`workflow_dispatch`) to generate and version documentation for arbitrary commits and version strings [.github/workflows/manual-build-docs-version.yml:1-71]().

**Sources:** [.github/workflows/build-docs-dev.yml:1-54](), [.github/workflows/build-docs-version.yml:1-59](), [.github/workflows/manual-build-docs-version.yml:1-71]()

---

## Summary of Configuration and CI Files

| File | Primary Role |
| :--- | :--- |
| `pyproject.toml` | PEP 517 build system, project metadata, dependency groups (`test`, `docs`, `style`, `dev`) |
| `setup.py` | Dynamic version extraction from `highway_env/__init__.py` for editable installs |
| `.pre-commit-config.yaml` | Hook definitions for formatting, linting, and spellchecking |
| `.github/workflows/build.yml` | Multi-platform matrix testing across Python 3.10–3.14 via `uv` and `pytest` |
| `.github/workflows/publish.yml` | Wheel/sdist generation and automated PyPI publishing on release |
| `.github/workflows/build-docs-dev.yml` | Sphinx documentation generation and deployment for the `main` branch |

**Sources:** [pyproject.toml:1-88](), [setup.py:1-24](), [.pre-commit-config.yaml:1-56](), [.github/workflows/build.yml:1-51](), [.github/workflows/publish.yml:1-58](), [.github/workflows/build-docs-dev.yml:1-54]()

---

# Page: Documentation Site and Contribution Process

# Documentation Site and Contribution Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/perf.yml](.github/ISSUE_TEMPLATE/perf.yml)
- [.github/ISSUE_TEMPLATE/proposal.yml](.github/ISSUE_TEMPLATE/proposal.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/404.md](docs/404.md)
- [docs/Makefile](docs/Makefile)
- [docs/bibliography/biblio.bib](docs/bibliography/biblio.bib)
- [docs/bibliography/index.md](docs/bibliography/index.md)
- [docs/conf.py](docs/conf.py)
- [docs/content/publications.md](docs/content/publications.md)
- [docs/dynamics/index.md](docs/dynamics/index.md)
- [docs/dynamics/road/lane.md](docs/dynamics/road/lane.md)
- [docs/dynamics/road/regulation.md](docs/dynamics/road/regulation.md)
- [docs/dynamics/road/road.md](docs/dynamics/road/road.md)
- [docs/index.md](docs/index.md)
- [docs/scripts/move_404.py](docs/scripts/move_404.py)
- [docs/user_guide.md](docs/user_guide.md)
- [tests/envs/test_finite_mdp.py](tests/envs/test_finite_mdp.py)

</details>



## Purpose and Scope

This page documents the technical architecture of the HighwayEnv documentation site, built with Sphinx and the MyST parser, and details the contribution workflow, governance policies, issue/PR templates, and automated CI/CD dependency management. It bridges the human-facing documentation assets with the underlying code entities and developer tooling.

Sources: `docs/conf.py:1-127` [docs/conf.py](), `CONTRIBUTING.md:1-85` [CONTRIBUTING.md]()

---

## Documentation Site Architecture & Sphinx Configuration

The documentation site for HighwayEnv is structured around a Sphinx project located in the `docs/` directory. It uses custom configurations, third-party extensions, bibliography support, and a dedicated theme.

### Sphinx Configuration (`conf.py`)

The Sphinx builder is configured in `docs/conf.py`. The project metadata establishes `HighwayEnv` as the target project with Farama Foundation as the author [docs/conf.py:24-26](). 

The active Sphinx extensions cover autodoc processing, markdown parsing, math rendering, and changelog generation:

```python
extensions = [
    "sphinx.ext.napoleon",
    "sphinx.ext.coverage",
    "sphinx.ext.doctest",
    "sphinx.ext.autodoc",
    "sphinx.ext.githubpages",
    "sphinx.ext.viewcode",
    "sphinx.ext.autosectionlabel",
    "sphinxcontrib.bibtex",
    "jupyter_sphinx",
    "myst_parser",
    "sphinx_github_changelog",
]
```
Sources: `docs/conf.py:37-49` [docs/conf.py]()

### Theme and Navigation Options

The HTML output relies on the custom Farama theme `celshast` [docs/conf.py:90](). The `html_theme_options` dictionary maps logos, GitHub repositories, and analytics tags:

| Theme Option Key | Value / Target | Role |
| :--- | :--- | :--- |
| `html_theme` | `"celshast"` | Specifies the primary visual theme. |
| `light_logo` / `dark_logo` | `"img/highway.svg"` / `"img/highway-white.svg"` | Assets for light and dark modes [docs/conf.py:96-97](). |
| `source_repository` | `"https://github.com/Farama-Foundation/HighwayEnv/"` | Links pages to source control [docs/conf.py:102](). |
| `versioning` | `True` | Enables documentation version switcher. |

Sources: `docs/conf.py:90-105` [docs/conf.py]()

### Bibliography and 404 Handling

- **BibTeX Integration**: References are managed via `sphinxcontrib.bibtex` pointing to `bibliography/biblio.bib` using the `alpha` style [docs/conf.py:120-122]().
- **404 Error Handling**: Custom 404 error page routing is defined in `docs/404.md` and handled during the build script pipeline via `docs/scripts/move_404.py`.

Sources: `docs/conf.py:120-123` [docs/conf.py](), `docs/index.md:1-111` [docs/index.md]()

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        DocIndex["docs/index.md"]
        ConfPy["docs/conf.py"]
        BibFile["docs/bibliography/biblio.bib"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        SphinxEngine["sphinx.ext.autodoc"]
        MystParser["myst_parser"]
        BibtexExt["sphinxcontrib.bibtex"]
    end

    DocIndex -->|"Parsed by"| MystParser
    ConfPy -->|"Configures"| SphinxEngine
    BibFile -->|"Loaded by"| BibtexExt

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Documentation Build Flow connecting natural language documentation sources to Sphinx code entity processors.*

Sources: `docs/conf.py:37-49` [docs/conf.py](), `docs/index.md:72-111` [docs/index.md]()

---

## Contribution Guidelines and Governance (`CONTRIBUTING.md`)

HighwayEnv welcomes bug reports, feature proposals, documentation enhancements, and new environments [CONTRIBUTING.md:3-9](). 

### Reproducibility and Behavioral Consistency

Because reinforcement learning results are sensitive to environment variations, changes to existing environment behaviors (reward shaping, observation/action spaces, dynamics) should be avoided where possible. Any necessary behavioral changes require a version bump and explicit documentation in the pull request description [CONTRIBUTING.md:11]().

### AI-Assisted Contribution Policy

Pull requests aided by coding agents (such as Codex, Claude Code, or Cursor) are permitted under strict compliance rules:
1. **User Awareness**: Coding agents must confirm user awareness of the project's AI policy [CONTRIBUTING.md:17]().
2. **Human Ownership**: The submitting human takes full ownership of all proposed changes and must manually review every line [CONTRIBUTING.md:18]().
3. **Grounding**: Contributors must visually inspect generated environments and documentation [CONTRIBUTING.md:19]().
4. **Disclosure**: Pull requests must contain a explicit `## Disclosure` section detailing which agentic tools aided code exploration or planning [CONTRIBUTING.md:22-30]().

Sources: `CONTRIBUTING.md:1-31` [CONTRIBUTING.md]()

---

## Developer Tooling, Testing, and CI/CD Coverage Gates

The recommended development workflow relies on [`uv`](https://docs.astral.sh/uv/) for dependency management and [`just`](https://github.com/casey/just) as a task runner [CONTRIBUTING.md:36]().

### Developer Task Runner (`justfile`)

| Command | Action Performed | Target Subsystems |
| :--- | :--- | :--- |
| `just install` | Sets up virtual environments and hooks | [`pre-commit`](https://pre-commit.com/) [CONTRIBUTING.md:40-44]() |
| `just test` | Executes the unit test suite | `tests/` [CONTRIBUTING.md:41]() |
| `just docs-build` | Compiles the Sphinx documentation | `docs/` [CONTRIBUTING.md:42]() |
| `just coverage` | Runs total and differential test coverage | `highway_env/` [CONTRIBUTING.md:60]() |

Sources: `CONTRIBUTING.md:36-45` [CONTRIBUTING.md]()

### Test Coverage Requirements

Continuous Integration enforces strict test coverage thresholds on pull requests and pushes:

| Check Type | Threshold | Target Scope | GitHub Workflow / Target |
| :--- | :--- | :--- | :--- |
| **Total Coverage** | $\ge 85\%$ | `highway_env` package | `coverage (total)` [CONTRIBUTING.md:52]() |
| **Diff Coverage** | $\ge 80\%$ | Modified lines in `highway_env/` | `coverage (diff)` [CONTRIBUTING.md:53]() |

Sources: `CONTRIBUTING.md:46-65` [CONTRIBUTING.md]()

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        Guide["CONTRIBUTING.md"]
        PRDesc[".github/PULL_REQUEST_TEMPLATE.md"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        Justfile["justfile targets"]
        PreCommit[".pre-commit-config.yaml"]
        CoverageEngine["tests/envs/test_finite_mdp.py"]
    end

    Guide -->|"Enforces rules via"| Justfile
    PRDesc -->|"Checklist items run"| PreCommit
    Justfile -->|"Invokes test suite"| CoverageEngine

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Contribution and CI/CD Pipeline mapping human workflow documentation to automated validation code entities.*

Sources: `CONTRIBUTING.md:32-68` [CONTRIBUTING.md](), `.github/PULL_REQUEST_TEMPLATE.md:35-43` [.github/PULL_REQUEST_TEMPLATE.md]()

---

## Issue and Pull Request Templates

To maintain code quality and standard report formats, GitHub issue templates and pull request templates guide contributors.

### Issue Templates

- **Bug Report (`.github/ISSUE_TEMPLATE/bug.yml`)**: Requires environment ID, minimal code example, and system information (Gymnasium, pygame versions) [`.github/ISSUE_TEMPLATE/bug.yml:1-60`]().
- **Performance (`.github/ISSUE_TEMPLATE/perf.yml`)**: Captures metrics (steps/sec, render FPS) and profiling outputs [`.github/ISSUE_TEMPLATE/perf.yml:1-50`]().
- **Proposal (`.github/ISSUE_TEMPLATE/proposal.yml`)**: Structured for enhancements, motivation, and pitches [`.github/ISSUE_TEMPLATE/proposal.yml:1-40`]().
- **Question (`.github/ISSUE_TEMPLATE/question.yml`)**: Directs basic support questions to community channels [`.github/ISSUE_TEMPLATE/question.yml:1-22`]().

### Pull Request Template (`.github/PULL_REQUEST_TEMPLATE.md`)

The pull request template mandates a description of changes, issue linking, type classification (documentation, bug fix, feature, performance), visual screenshots for rendering changes, and a pre-commit verification checklist [`.github/PULL_REQUEST_TEMPLATE.md:1-44`]().

Sources: `.github/ISSUE_TEMPLATE/bug.yml:1-60` [.github/ISSUE_TEMPLATE/bug.yml](), `.github/PULL_REQUEST_TEMPLATE.md:1-44` [.github/PULL_REQUEST_TEMPLATE.md]()

---

## Automated Dependency Maintenance (`dependabot.yml`)

Dependabot manages automatic dependency updates for the repository [`.github/dependabot.yml:1-18`](). It is configured to check GitHub Actions workflows weekly, explicitly excluding lockfiles (`uv.lock`) to prevent automated dependency breakage:

```yaml
version: 2
updates:
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
    exclude-paths:
      - "uv.lock"
      - "**/uv.lock"
```
Sources: `.github/dependabot.yml:1-18` [.github/dependabot.yml]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/common/observation.py](highway_env/envs/common/observation.py)
- [highway_env/interval.py](highway_env/interval.py)
- [highway_env/road/generation/generator.py](highway_env/road/generation/generator.py)
- [highway_env/road/lane.py](highway_env/road/lane.py)
- [highway_env/road/regulation.py](highway_env/road/regulation.py)
- [highway_env/road/road.py](highway_env/road/road.py)
- [highway_env/utils.py](highway_env/utils.py)
- [highway_env/vehicle/behavior.py](highway_env/vehicle/behavior.py)
- [highway_env/vehicle/controller.py](highway_env/vehicle/controller.py)
- [highway_env/vehicle/kinematics.py](highway_env/vehicle/kinematics.py)
- [highway_env/vehicle/uncertainty/estimation.py](highway_env/vehicle/uncertainty/estimation.py)
- [highway_env/vehicle/uncertainty/prediction.py](highway_env/vehicle/uncertainty/prediction.py)
- [tests/envs/test_observations.py](tests/envs/test_observations.py)

</details>



## Purpose and Scope
This section provides technical definitions for domain-specific terminology, architectural components, simulation concepts, and mathematical models used throughout the `highway-env` codebase. It serves as a comprehensive reference linking natural language concepts to their precise code implementations, classes, and functions.

Sources: [highway_env/road/road.py:1-20](), [highway_env/vehicle/behavior.py:1-18]()

---

## Core Simulation Concepts

### Ego-Vehicle and Observer Vehicle
The principal vehicle being controlled by an agent or acting as the focal point for sensory collection (`observer_vehicle`). By default, the observer vehicle is the first vehicle present in `env.vehicle`.
*   **Implementation**: `ObservationType.observer_vehicle` retrieves or sets the active observation target.
*   **Sources**: [highway_env/envs/common/observation.py:44-56]()

### Road and RoadNetwork
The `Road` container manages all traffic participants (`Vehicle`, `Obstacle`, `Landmark`), while `RoadNetwork` encodes the topological layout as a directed graph where nodes are string identifiers and edges are lists of `AbstractLane` objects.
*   **LaneIndex**: A tuple `(origin, destination, id)` uniquely referencing an individual lane edge within the network graph.
*   **Sources**: [highway_env/road/road.py:17-41]()

### Frenet Coordinates
A local coordinate system $(s, d)$ attached to a lane central curve, where $s$ represents longitudinal displacement along the lane arc-length, and $d$ represents the lateral offset from the lane centerline.
*   **Implementation**: Converted via `AbstractLane.local_coordinates()` and `AbstractLane.position()`.
*   **Sources**: [highway_env/road/lane.py:24-42](), [highway_env/interval.py:107-152]()

Sources: [highway_env/road/road.py:17-41](), [highway_env/envs/common/observation.py:44-56](), [highway_env/road/lane.py:24-42]()

---

## Vehicle Dynamics and Behavioral Models

### Kinematic Bicycle Model
The baseline vehicle motion model used in `Vehicle`. It updates position, heading, and speed assuming no tire slip, governed by steering angle and acceleration commands integrated via kinematic relations.
*   **Implementation**: `Vehicle.step()` integrates position and heading using slip angle approximations.
*   **Sources**: [highway_env/vehicle/kinematics.py:13-20](), [highway_env/vehicle/kinematics.py:132-156]()

### Longitudinal and Lateral Controllers (`ControlledVehicle`)
Pilots a vehicle using low-level proportional feedback controllers for speed and heading rate combined with lateral position tracking. High-level actions such as `FASTER`, `SLOWER`, `LANE_LEFT`, and `LANE_RIGHT` (`meta-actions`) modify target states.
*   **Implementation**: `ControlledVehicle.act()` and `ControlledVehicle.steering_control()`.
*   **Sources**: [highway_env/vehicle/controller.py:12-18](), [highway_env/vehicle/controller.py:99-134]()

### IDM (Intelligent Driver Model)
A longitudinal car-following behavioral model implemented by `IDMVehicle` that computes acceleration targets based on speed matching and keeping a minimum headway time/distance to the leading vehicle.
*   **Implementation**: `IDMVehicle.acceleration()` evaluates front and rear vehicle spacing.
*   **Sources**: [highway_env/vehicle/behavior.py:12-38](), [highway_env/vehicle/behavior.py:150-184]()

### MOBIL (Minimizing Overall Braking Induced by Lane-changes)
A lane-change decision model used alongside IDM to evaluate whether executing a lateral lane shift increases the acceleration of the ego-vehicle or satisfies politeness constraints toward background traffic.
*   **Implementation**: Integrated within `IDMVehicle.act()`.
*   **Sources**: [highway_env/vehicle/behavior.py:12-18](), [highway_env/vehicle/behavior.py:93-113]()

Sources: [highway_env/vehicle/kinematics.py:13-20](), [highway_env/vehicle/controller.py:12-18](), [highway_env/vehicle/behavior.py:12-38]()

---

## Advanced Mechanics and Uncertainty

### LPV (Linear Parameter-Varying) Systems and Metzler Matrices
Mathematical formulations used for interval prediction and robust control. An `LPV` system models dynamics where system matrices vary within bounded polytopes. A **Metzler matrix** is a matrix whose off-diagonal entries are non-negative, preserving the monotonicity properties essential for interval observers.
*   **Implementation**: `LPV` class and `is_metzler()` check in `highway_env/interval.py`.
*   **Sources**: [highway_env/interval.py:176-180](), [highway_env/interval.py:180-209]()

### IntervalVehicle and RegressionVehicle
Uncertainty-aware estimators that propagate interval-bounded states under uncertain system parameters using interval arithmetic. `RegressionVehicle` refines these bounds using recorded trajectory datasets and confidence polytopes.
*   **Implementation**: `IntervalVehicle.observer_step()` and `RegressionVehicle.longitudinal_matrix_polytope()`.
*   **Sources**: [highway_env/vehicle/uncertainty/prediction.py:33-40](), [highway_env/vehicle/uncertainty/estimation.py:13-25]()

### Connected-Lane Neighbours and PartitionedRoadNetwork
Spatial indexing structures used to query neighboring vehicles across adjacent or connecting lanes (e.g., at intersections or merging junctions) rather than strictly parallel lanes. `PartitionedRoadNetwork` accelerates spatial lookups and collision checks.
*   **Sources**: [highway_env/road/road.py:21-41](), [highway_env/road/partitioned_road.py]()

### Perlin Generation Parameters
Procedural road generation configurations (jitteriness, max turn speed, replication/death chance) driven by Perlin noise to create randomized road topologies and intersections.
*   **Sources**: [highway_env/road/generation/generator.py]()

Sources: [highway_env/interval.py:176-209](), [highway_env/vehicle/uncertainty/prediction.py:33-40](), [highway_env/road/road.py:21-41]()

---

## System Mapping: Natural Language to Code Entities

The following diagrams bridge natural language concepts to their concrete code entities within the repository.

### Diagram: Environment and Physics Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ENV["RL_Environment"]
        PHYS["Physics_Engine"]
        NET["Road_Topology"]
        VEH["Traffic_Participants"]
    end

    subgraph "Code_Entity_Space"
        AE["AbstractEnv<br/>(envs/common/abstract.py)"]
        RD["Road<br/>(road/road.py)"]
        RN["RoadNetwork<br/>(road/road.py)"]
        VK["Vehicle<br/>(vehicle/kinematics.py)"]
        RR["RegulatedRoad<br/>(road/regulation.py)"]
    end

    ENV --> AE
    PHYS --> VK
    NET --> RN
    VEH --> RD
    RD --> RN
    AE --> RD
    RD -.-> RR
```
Sources: [highway_env/envs/common/abstract.py:25-32](), [highway_env/road/road.py:21-22](), [highway_env/vehicle/kinematics.py:13-19](), [highway_env/road/regulation.py:12-16]()

### Diagram: Observation and Action Factory Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        CONFIG["Config_Dictionary"]
        SENSE["Sensory_Input"]
        CTRL["Actuation"]
    end

    subgraph "Code_Entity_Space"
        OF["observation_factory<br/>(envs/common/observation.py)"]
        AF["action_factory<br/>(envs/common/action.py)"]
        KO["KinematicObservation"]
        GO["GrayscaleObservation"]
        DMA["DiscreteMetaAction"]
        CA["ContinuousAction"]
    end

    CONFIG -- "observation_type" --> OF
    CONFIG -- "action_type" --> AF
    OF --> KO
    OF --> GO
    AF --> DMA
    AF --> CA
    SENSE --> OF
    CTRL --> AF
```
Sources: [highway_env/envs/common/observation.py:31-56](), [highway_env/envs/common/action.py]()

---

## Terminology Reference Table

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Frenet Coordinates** | Local road-aligned coordinate system $(s, d)$ for longitudinal and lateral tracking. | `AbstractLane.local_coordinates()` [highway_env/road/lane.py:35-42]() |
| **LaneIndex** | Tuple `(origin, destination, id)` uniquely referencing an edge in the road network graph. | `LaneIndex` [highway_env/road/road.py:17-17]() |
| **MDPVehicle** | Vehicle translating discrete macro-actions into low-level acceleration/steering targets. | `MDPVehicle` [highway_env/vehicle/controller.py:7-7]() |
| **RegulatedRoad** | Subclass of `Road` enforcing intersection priority rules and yielding behaviors. | `RegulatedRoad` [highway_env/road/regulation.py:12-16]() |
| **TTC (Time To Collision)** | Estimated duration before collision based on projected constant-velocity trajectories. | `TimeToCollisionObservation` [highway_env/envs/common/observation.py:123-146]() |
| **LPV** | Linear Parameter-Varying system representation for robust trajectory prediction under uncertainty. | `LPV` [highway_env/interval.py:180-209]() |
| **Metzler Matrix** | Square matrix with non-negative off-diagonal elements preserving monotonic interval bounds. | `is_metzler()` [highway_env/interval.py:176-178]() |
| **PartitionedRoadNetwork** | Spatial hashing structure optimized for rapid lane and boundary proximity queries. | `PartitionedRoadNetwork` [highway_env/road/partitioned_road.py]() |

Sources: [highway_env/road/road.py:17-17](), [highway_env/road/lane.py:35-42](), [highway_env/road/regulation.py:12-16](), [highway_env/interval.py:176-209]()