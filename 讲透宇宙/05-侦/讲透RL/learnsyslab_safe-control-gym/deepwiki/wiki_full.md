# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push.yml](.github/workflows/push.yml)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [figures/block.png](figures/block.png)
- [figures/config.png](figures/config.png)
- [figures/figure8.gif](figures/figure8.gif)
- [figures/systems.png](figures/systems.png)
- [pyproject.toml](pyproject.toml)
- [safe_control_gym/__init__.py](safe_control_gym/__init__.py)
- [safe_control_gym/controllers/__init__.py](safe_control_gym/controllers/__init__.py)
- [safe_control_gym/controllers/pid/pid.py](safe_control_gym/controllers/pid/pid.py)
- [safe_control_gym/envs/__init__.py](safe_control_gym/envs/__init__.py)
- [setup.py](setup.py)
- [tests/test_build.py](tests/test_build.py)

</details>



The `safe-control-gym` library is a unified benchmark suite designed for **safe learning-based control** and **reinforcement learning (RL)** in robotics [README.md:1-5](). It provides physics-based environments (CartPole and Quadrotor) built on `pybullet` [README.md:3](), integrated with symbolic *a priori* dynamics via `casadi` [README.md:3]().

The core mission of the framework is to bridge the gap between traditional control theory and modern machine learning by providing a standardized interface for evaluating safety constraints, robustness to disturbances, and generalizability of control approaches [README.md:5-15]().

### Core Design Principles

*   **Modular Architecture**: Separation of concerns between the physical simulation (`envs`), the decision-making logic (`controllers`), and safety enforcement (`safety_filters`) [README.md:85-89]().
*   **Symbolic Dynamics**: Environments provide `casadi` symbolic models, enabling the use of optimization-based controllers like MPC and iLQR alongside model-free RL [README.md:3]().
*   **Safety-First Design**: Native support for state and input constraints, and a dedicated layer for safety filters that can certify or correct actions from any controller [README.md:163-168]().
*   **Reproducibility**: A robust configuration system using YAML and a centralized experiment runner ensure that results are easily tracked and recreated [README.md:91-93]().

### System Architecture

The following diagram illustrates how the major software components interact during a typical experiment execution loop.

**Control and Safety Information Flow**
```mermaid
graph TD
    subgraph "Experiment Orchestration"
        BaseExperiment["BaseExperiment (safe_control_gym/experiments/base_experiment.py)"]
    end

    subgraph "Decision Layer"
        Controller["BaseController (safe_control_gym/controllers/base_controller.py)"]
        SafetyFilter["BaseSafetyFilter (safe_control_gym/safety_filters/base_safety_filter.py)"]
    end

    subgraph "Simulation Layer"
        Env["BenchmarkEnv (safe_control_gym/envs/benchmark_env.py)"]
        Symbolic["SymbolicModel (safe_control_gym/math_and_models/symbolic_systems.py)"]
    end

    BaseExperiment -->|1. select_action| Controller
    Controller -->|2. raw_action| SafetyFilter
    SafetyFilter -->|3. certify_action| BaseExperiment
    BaseExperiment -->|4. step| Env
    Env -->|5. get_prior| Symbolic
    Symbolic -.->|Symbolic Dynamics| Controller
    Env -->|6. obs, info| BaseExperiment
```
Sources: [README.md:85-89](), [safe_control_gym/controllers/base_controller.py:13-17](), [safe_control_gym/envs/benchmark_env.py:14-15]().

### Major Subsystems

The codebase is organized into several key functional areas:

| Subsystem | Responsibility | Key Entities |
| :--- | :--- | :--- |
| **Environments** | Physics simulation and constraint definitions. | `CartPole`, `Quadrotor`, `BenchmarkEnv` |
| **Controllers** | Algorithms that generate control actions. | `PID`, `LQR`, `MPC`, `PPO`, `SAC` |
| **Safety Filters** | Intermediate layers that ensure safety constraints. | `MPSC`, `CBF` |
| **Math & Models** | Symbolic dynamics and neural network utilities. | `SymbolicModel`, `MLP`, `NormalDist` |
| **Infrastructure** | Configuration, logging, and HPO. | `ConfigFactory`, `ExperimentLogger`, `HPO` |

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "safe_control_gym/"
        subgraph "controllers/"
            PID["pid/pid.py: PID"]
            MPC["mpc/mpc.py: MPC"]
            RL["ppo/ppo.py: PPO"]
        end
        subgraph "envs/"
            CP["gym_control/cartpole.py: CartPole"]
            QR["gym_pybullet_drones/quadrotor.py: Quadrotor"]
        end
        subgraph "safety_filters/"
            MPSC["mpsc/linear_mpsc.py: LINEAR_MPSC"]
            CBF["cbf/cbf.py: CBF"]
        end
    end
```
Sources: [safe_control_gym/controllers/__init__.py:1-56](), [safe_control_gym/envs/__init__.py:1-12](), [README.md:149-168]().

### Navigation

For deeper exploration of specific components, refer to the following sections:

*   **[Getting Started](#1.1)**: Installation guide and running your first experiment using the `ConfigFactory` and `BaseExperiment` workflow.
*   **[Package Architecture and Registration System](#1.2)**: Details on the directory structure, the `Registry` pattern for dynamic instantiation, and YAML-based configuration management.
*   **Simulation Environments**: Details on the [BenchmarkEnv Base Class](#2.1) base class, and specific implementations for [Quadrotor Environment](#2.2) and [CartPole Environment](#2.3).
*   **Controllers**: Exploration of [Classical Controllers: PID and LQR](#3.2), [Model Predictive Control (MPC)](#3.3), and [Reinforcement Learning Controllers](#3.4) controllers.
*   **Safety Filters**: Deep dives into [Model Predictive Safety Certification (MPSC)](#4.1) and [Control Barrier Functions (CBF)](#4.2) implementations.
*   **Experiment Infrastructure**: Understanding [Configuration Management and Logging](#6.1) and [Hyperparameter Optimization (HPO)](#6.2).

Sources: [README.md:36-148](), [safe_control_gym/__init__.py:1-6](), [tests/test_build.py:1-10]().

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push.yml](.github/workflows/push.yml)
- [examples/cbf/cbf_experiment.py](examples/cbf/cbf_experiment.py)
- [examples/mpsc/mpsc_experiment.py](examples/mpsc/mpsc_experiment.py)
- [examples/no_controller/verbose_api.py](examples/no_controller/verbose_api.py)
- [examples/pid/pid_experiment.py](examples/pid/pid_experiment.py)
- [examples/tutorial.md](examples/tutorial.md)
- [pyproject.toml](pyproject.toml)
- [safe_control_gym/safety_filters/__init__.py](safe_control_gym/safety_filters/__init__.py)
- [safe_control_gym/utils/configuration.py](safe_control_gym/utils/configuration.py)
- [safe_control_gym/utils/logging.py](safe_control_gym/utils/logging.py)
- [safe_control_gym/utils/plotting.py](safe_control_gym/utils/plotting.py)
- [safe_control_gym/utils/registration.py](safe_control_gym/utils/registration.py)
- [setup.py](setup.py)
- [tests/test_build.py](tests/test_build.py)

</details>



This page provides a technical guide for installing `safe-control-gym`, running your first experiment, and understanding the core architectural patterns used to orchestrate control tasks. The framework is designed around a modular pipeline where configurations are merged, components (environments, controllers, safety filters) are dynamically instantiated via a registry, and experiments are executed through a standardized runner.

## Installation

The package supports installation via `pip` or `poetry`. It requires Python 3.10+ and several high-performance dependencies including `casadi` for symbolic modeling and `pybullet` for physics simulation [pyproject.toml:9-27]().

### Development Setup
To install the package in editable mode for development:
```bash
git clone https://github.com/learnsyslab/safe-control-gym.git
cd safe-control-gym
pip install -e .
```

### Verification
You can verify the installation by running the import test suite:
```bash
python -m pytest tests/test_build.py
```
**Sources:** [pyproject.toml:1-41](), [setup.py:1-32](), [tests/test_build.py:1-10]()

---

## Experiment Workflow Pattern

Experiments in `safe-control-gym` follow a specific lifecycle. This pattern decouples the definition of the task (YAML) from the execution logic (Python) and the execution environment (Shell).

### 1. The Three-File Pattern
Every experiment typically consists of:
1.  **Shell Script (`.sh`)**: Defines the entry point and CLI overrides [examples/tutorial.md:23-35]().
2.  **Python Script (`.py`)**: Orchestrates the object instantiation and execution loop [examples/pid/pid_experiment.py:16-129]().
3.  **YAML Overrides**: Located in `config_overrides/`, these modify default parameters for `task_config`, `algo_config`, and `sf_config` [examples/tutorial.md:96-103]().

### 2. The Logic Flow
The execution flow moves from raw configuration to a certified control loop:

#### Natural Language to Code Entity Mapping
| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Configuration Manager** | `ConfigFactory` | [safe_control_gym/utils/configuration.py:14]() |
| **Component Factory** | `make()` | [safe_control_gym/utils/registration.py:123]() |
| **Environment** | `BenchmarkEnv` | [safe_control_gym/envs/benchmark_env.py]() |
| **Controller** | `BaseController` | [safe_control_gym/controllers/base_controller.py]() |
| **Safety Filter** | `BaseSafetyFilter` | [safe_control_gym/safety_filters/base_safety_filter.py]() |
| **Orchestrator** | `BaseExperiment` | [safe_control_gym/experiments/base_experiment.py]() |

#### Execution Sequence Diagram
This diagram illustrates the data flow from initialization to the evaluation loop.

```mermaid
sequenceDiagram
    participant CLI as Shell/CLI
    participant CF as ConfigFactory
    participant REG as Registry (make)
    participant EXP as BaseExperiment
    
    CLI->>CF: --task quadrotor --algo pid --overrides custom.yaml
    CF->>CF: merge() defaults + overrides
    CF-->>CLI: munchified config object
    
    CLI->>REG: make(config.task, **config.task_config)
    REG-->>CLI: env instance
    
    CLI->>REG: make(config.algo, env_func, **config.algo_config)
    REG-->>CLI: controller instance
    
    CLI->>EXP: BaseExperiment(env, ctrl, safety_filter)
    CLI->>EXP: run_evaluation()
    
    loop Every Step
        EXP->>ctrl: select_action(obs)
        ctrl-->>EXP: action
        alt Safety Filter Present
            EXP->>sf: certify_action(obs, action)
            sf-->>EXP: certified_action
        end
        EXP->>env: step(certified_action)
        env-->>EXP: next_obs, reward, done, info
    end
```

**Sources:** [safe_control_gym/utils/configuration.py:53-92](), [safe_control_gym/utils/registration.py:123-126](), [examples/mpsc/mpsc_experiment.py:28-98](), [examples/tutorial.md:37-73]()

---

## Configuration Management

The `ConfigFactory` class is the central hub for experiment settings. It performs a deep merge of three layers:
1.  **Defaults**: Hardcoded base settings (e.g., `seed`, `use_gpu`) [safe_control_gym/utils/configuration.py:20-26]().
2.  **Registered Defaults**: Default YAMLs associated with the `--algo` and `--task` IDs in the `Registry` [safe_control_gym/utils/registration.py:43-59]().
3.  **User Overrides**: External YAML files passed via `--overrides` and specific key-value pairs passed via `--kv_overrides` [safe_control_gym/utils/configuration.py:75-87]().

### Key CLI Arguments
*   `--algo`: Specifies the controller ID (e.g., `ppo`, `lqr`, `mpc`) [safe_control_gym/utils/configuration.py:41]().
*   `--task`: Specifies the environment ID (e.g., `cartpole`, `quadrotor`) [safe_control_gym/utils/configuration.py:42]().
*   `--overrides`: A list of YAML files to merge into the final configuration [safe_control_gym/utils/configuration.py:44-47]().

**Sources:** [safe_control_gym/utils/configuration.py:14-92](), [safe_control_gym/utils/registration.py:133-135]()

---

## Running Your First Experiment

To run a PID-controlled quadrotor experiment as described in the tutorial:

1.  **Initialize Configuration**: Create a `ConfigFactory` and merge settings [examples/pid/pid_experiment.py:27-28]().
2.  **Instantiate Components**: Use the `make` function to create the environment and controller [examples/pid/pid_experiment.py:38-47]().
3.  **Execute**: Pass them to `BaseExperiment` and call `run_evaluation()` [examples/pid/pid_experiment.py:102-103]().

### Code-to-System Association Diagram
The following diagram maps specific code objects to their roles in a physical control system simulation.

```mermaid
graph TD
    subgraph "System Orchestration"
        A["ConfigFactory.merge()"] --> B["make(config.task)"]
        A --> C["make(config.algo)"]
        B --> D["BaseExperiment"]
        C --> D
    end

    subgraph "Control Loop Entities"
        D -- "provides state" --> E["env: BenchmarkEnv"]
        D -- "requests action" --> F["ctrl: BaseController"]
        F -- "raw_u" --> G{"SafetyFilter?"}
        G -- "certify_action()" --> H["certified_u"]
        H --> E
    end

    subgraph "Data Space"
        E -- "info['symbolic_model']" --> I["CasADi SymbolicModel"]
        E -- "info['constraint_values']" --> J["Constraint Evaluations"]
    end
```

### Example: PID Quadrotor
[examples/pid/pid_experiment.py:38-47]()
```python
# Create an environment
env_func = partial(make, config.task, **config.task_config)
env = env_func(gui=True)

# Create controller
ctrl = make(config.algo, env_func)

# Run
experiment = BaseExperiment(env, ctrl)
trajs_data, metrics = experiment.run_evaluation(n_episodes=1)
```

**Sources:** [examples/pid/pid_experiment.py:16-129](), [examples/no_controller/verbose_api.py:27-100](), [examples/tutorial.md:1-73]()

---

# Page: Package Architecture and Registration System

# Package Architecture and Registration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [safe_control_gym/__init__.py](safe_control_gym/__init__.py)
- [safe_control_gym/controllers/__init__.py](safe_control_gym/controllers/__init__.py)
- [safe_control_gym/controllers/pid/pid.py](safe_control_gym/controllers/pid/pid.py)
- [safe_control_gym/envs/__init__.py](safe_control_gym/envs/__init__.py)
- [safe_control_gym/safety_filters/__init__.py](safe_control_gym/safety_filters/__init__.py)
- [safe_control_gym/utils/configuration.py](safe_control_gym/utils/configuration.py)
- [safe_control_gym/utils/logging.py](safe_control_gym/utils/logging.py)
- [safe_control_gym/utils/plotting.py](safe_control_gym/utils/plotting.py)
- [safe_control_gym/utils/registration.py](safe_control_gym/utils/registration.py)

</details>



The `safe-control-gym` repository is organized as a modular benchmark suite for safe learning-based control. It employs a centralized registration system to decouple component definitions from their instantiation, alongside a robust configuration factory that handles multi-layered YAML overrides and CLI arguments.

## Package Layout

The codebase is structured into functional sub-packages that separate environments, control logic, safety certification, and mathematical utilities.

| Directory | Purpose | Key Entities |
|:---|:---|:---|
| `controllers/` | Implementations of control algorithms (Classical, MPC, RL). | `BaseController`, `LQR`, `PPO`, `MPC` |
| `envs/` | Physics-based simulation environments. | `BenchmarkEnv`, `CartPole`, `Quadrotor` |
| `safety_filters/` | Components that intercept and certify controller actions. | `BaseSafetyFilter`, `LINEAR_MPSC`, `CBF` |
| `math_and_models/` | Symbolic dynamics and neural network building blocks. | `SymbolicModel`, `MLP`, `RandomProcess` |
| `utils/` | Shared utilities for registration, logging, and configuration. | `Registry`, `ConfigFactory`, `ExperimentLogger` |
| `experiments/` | Orchestration logic for running and evaluating agents. | `BaseExperiment`, `RecordDataWrapper` |

**Sources:** [safe_control_gym/__init__.py:1-6](), [README.md:149-168]()

---

## Registration System

The framework uses a **Registry/Spec** pattern, similar to OpenAI Gym, to manage the mapping between string identifiers (e.g., `'quadrotor'`, `'ppo'`) and their corresponding Python classes and default configurations.

### Registry and Spec Classes
- **`Spec`**: Encapsulates the metadata for a component, including its `idx` (identifier), `entry_point` (string path to the class), and `config_entry_point` (path to the default YAML config) [safe_control_gym/utils/registration.py:25-38]().
- **`Registry`**: A singleton container that stores `Spec` objects. It provides a `make()` method to dynamically instantiate objects and a `get_config()` method to retrieve default parameters [safe_control_gym/utils/registration.py:79-116]().

### Component Registration
Registration occurs in the `__init__.py` files of the respective sub-packages. When `safe_control_gym` is imported, these registers are populated.

*   **Controllers**: Registered in `safe_control_gym/controllers/__init__.py` [safe_control_gym/controllers/__init__.py:5-55]().
*   **Environments**: Registered in `safe_control_gym/envs/__init__.py` [safe_control_gym/envs/__init__.py:5-11]().
*   **Safety Filters**: Registered in `safe_control_gym/safety_filters/__init__.py` [safe_control_gym/safety_filters/__init__.py:5-15]().

### Registration Data Flow
The following diagram illustrates how a string identifier is transformed into a functional object instance.

**Entity Mapping: Registration to Instance**
```mermaid
graph TD
    subgraph "Natural Language / CLI Space"
        ID["'lqr' (String ID)"]
    end

    subgraph "Registry Space (safe_control_gym/utils/registration.py)"
        Reg["registry (Registry Singleton)"]
        Spc["Spec(idx='lqr')"]
    end

    subgraph "Code Entity Space"
        LQR_Cls["LQR Class (controllers/lqr/lqr.py)"]
        LQR_Inst["LQR Instance"]
    end

    ID -->|lookup| Reg
    Reg -->|contains| Spc
    Spc -->|load()| LQR_Cls
    LQR_Cls -->|make()| LQR_Inst
```
**Sources:** [safe_control_gym/utils/registration.py:17-22](), [safe_control_gym/utils/registration.py:61-76](), [safe_control_gym/controllers/__init__.py:5-7]()

---

## Configuration Management

The `ConfigFactory` class is the central authority for experiment parameters. It manages the merging of four distinct configuration sources to produce a single, attribute-accessible `munch` object [safe_control_gym/utils/configuration.py:14-92]().

### Merging Logic and Priority
The configuration is built in the `merge()` method following this hierarchy (later stages override earlier ones):
1.  **Base Defaults**: Hardcoded experiment bookkeeping (e.g., `tag`, `seed`, `output_dir`) [safe_control_gym/utils/configuration.py:20-26]().
2.  **Component Defaults**: Default YAML files retrieved via `get_config(args.algo)` and `get_config(args.task)` from the Registry [safe_control_gym/utils/configuration.py:64-69]().
3.  **YAML Overrides**: External YAML files provided via the `--overrides` flag, merged recursively [safe_control_gym/utils/configuration.py:75-77]().
4.  **Key-Value Overrides**: Specific parameter tweaks provided via `--kv_overrides` (e.g., `algo_config.training=False`) [safe_control_gym/utils/configuration.py:78-87]().
5.  **CLI Arguments**: Direct command-line flags (e.g., `--seed 123`) [safe_control_gym/utils/configuration.py:89-90]().

### Configuration Data Flow
The diagram below shows how the `ConfigFactory` synthesizes the final configuration used by the `BaseExperiment`.

**System Mapping: ConfigFactory Data Flow**
```mermaid
graph LR
    subgraph "Input Sources"
        YAML["Default YAMLs (via Registry)"]
        OVR["Override YAMLs (--overrides)"]
        KV["KV Pairs (--kv_overrides)"]
        CLI["CLI Flags"]
    end

    subgraph "Processing (safe_control_gym/utils/configuration.py)"
        CF["ConfigFactory.merge()"]
        MD["merge_dict()"]
        MU["munchify()"]
    end

    subgraph "Output"
        Cfg["Config Object (munch)"]
    end

    YAML --> CF
    OVR --> MD
    KV --> MD
    CLI --> CF
    MD --> MU
    MU --> Cfg
    Cfg -->|passed to| Exp["BaseExperiment"]
```
**Sources:** [safe_control_gym/utils/configuration.py:53-92](), [safe_control_gym/utils/utils.py:11](), [safe_control_gym/utils/registration.py:133-135]()

---

## Logging Infrastructure

The `ExperimentLogger` provides a unified interface for recording experiment progress across multiple channels [safe_control_gym/utils/logging.py:111-143]().

-   **`StdoutLogger`**: Formats and streams logs to the terminal and a `std_out.txt` file [safe_control_gym/utils/logging.py:12-38]().
-   **`FileLogger`**: Saves numerical statistics into individual `.log` files (CSV format) for later analysis or plotting [safe_control_gym/utils/logging.py:40-80]().
-   **`SummaryWriter`**: Integration with TensorBoard for real-time visualization of scalars [safe_control_gym/utils/logging.py:141-143]().

### Plotting Utilities
Utilities in `safe_control_gym/utils/plotting.py` complement the logging system by providing functions to:
-   `filter_log_dirs`: Search for experiment results using regex patterns [safe_control_gym/utils/plotting.py:78-94]().
-   `smooth_runs`: Apply mean filtering to noisy RL training curves [safe_control_gym/utils/plotting.py:109-115]().
-   `interpolate_runs`: Align data from multiple seeds with different time-steps for aggregate plotting [safe_control_gym/utils/plotting.py:129-141]().

**Sources:** [safe_control_gym/utils/logging.py:167-198](), [safe_control_gym/utils/plotting.py:178-210]()

---

# Page: Simulation Environments

# Simulation Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_control_gym/envs/benchmark_env.py](safe_control_gym/envs/benchmark_env.py)
- [safe_control_gym/envs/constraints.py](safe_control_gym/envs/constraints.py)
- [safe_control_gym/envs/disturbances.py](safe_control_gym/envs/disturbances.py)
- [safe_control_gym/envs/gym_control/cartpole.py](safe_control_gym/envs/gym_control/cartpole.py)
- [safe_control_gym/envs/gym_pybullet_drones/base_aviary.py](safe_control_gym/envs/gym_pybullet_drones/base_aviary.py)
- [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py](safe_control_gym/envs/gym_pybullet_drones/quadrotor.py)
- [safe_control_gym/experiments/base_experiment.py](safe_control_gym/experiments/base_experiment.py)

</details>



The `safe-control-gym` framework provides a standardized suite of environments designed for safety-critical control research. These environments extend the standard Gymnasium API to include symbolic dynamics, formal constraints, and structured disturbances.

## System Architecture Overview

The environment layer is built upon a hierarchy that separates generic benchmarking logic from specific physics implementations. The `BenchmarkEnv` base class [safe_control_gym/envs/benchmark_env.py:42-42]() provides the interface for all tasks, while specialized subclasses handle the underlying PyBullet simulations.

### Environment Entity Mapping
The following diagram illustrates how high-level simulation concepts map to specific classes and files within the codebase.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Simulation Environment"]
        B["Physics Engine"]
        C["Safety Constraints"]
        D["System Noise"]
    end

    subgraph "Code Entity Space"
        A --- E["BenchmarkEnv (benchmark_env.py)"]
        B --- F["PyBullet (pybullet.org)"]
        C --- G["ConstraintList (constraints.py)"]
        D --- H["DisturbanceList (disturbances.py)"]
        
        E --> I["Quadrotor (quadrotor.py)"]
        E --> J["CartPole (cartpole.py)"]
        I --> K["BaseAviary (base_aviary.py)"]
    end
```
**Sources:** [safe_control_gym/envs/benchmark_env.py:42-42](), [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py:25-25](), [safe_control_gym/envs/gym_control/cartpole.py:29-29](), [safe_control_gym/envs/constraints.py:21-21](), [safe_control_gym/envs/disturbances.py:38-38]()

---

## Core Components

### BenchmarkEnv Base Class
`BenchmarkEnv` is the abstract base class for all systems in the library. It handles common infrastructure including:
*   **Timing Management**: Synchronization between the control frequency (`CTRL_FREQ`) and the physics simulation frequency (`PYB_FREQ`) [safe_control_gym/envs/benchmark_env.py:139-145]().
*   **Task Definitions**: Support for `STABILIZATION` and `TRAJ_TRACKING` tasks [safe_control_gym/envs/benchmark_env.py:28-33]().
*   **Lifecycle Hooks**: Standardized `step()` and `reset()` sequences that incorporate disturbance injection and constraint checking [safe_control_gym/envs/benchmark_env.py:326-407]().

For details, see [BenchmarkEnv Base Class](#2.1).

### Quadrotor Environment
The `Quadrotor` environment [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py:25-25]() supports 1D, 2D, and 3D flight dynamics. It inherits from `BaseAviary` [safe_control_gym/envs/gym_pybullet_drones/base_aviary.py:52-52](), which manages the PyBullet drone models and motor dynamics.
*   **QuadTypes**: `ONE_D` (z-axis), `TWO_D` (x-z plane), and `THREE_D` (full 6-DOF) [safe_control_gym/envs/gym_pybullet_drones/quadrotor_utils.py:11-15]().
*   **Dynamics**: Includes motor RPM/PWM mapping and complex aerodynamic effects like ground effect and drag [safe_control_gym/envs/gym_pybullet_drones/base_aviary.py:32-40]().

For details, see [Quadrotor Environment](#2.2).

### CartPole Environment
The `CartPole` environment [safe_control_gym/envs/gym_control/cartpole.py:29-29]() implements the classic underactuated system. It features dynamic URDF generation [safe_control_gym/envs/gym_control/cartpole.py:213-248]() to allow for domain randomization of pole length and mass.
*   **Control**: Operates using `TORQUE_CONTROL` on the cart's slider joint [safe_control_gym/envs/gym_control/cartpole.py:204-204]().
*   **Symbolic Model**: Provides a CasADi-based nonlinear model for optimization-based controllers [safe_control_gym/envs/gym_control/cartpole.py:377-440]().

For details, see [CartPole Environment](#2.3).

---

## Safety and Robustness Infrastructure

The environments are designed to test safety and robustness through modular constraint and disturbance systems.

**Safety & Disturbance Data Flow**
```mermaid
sequenceDiagram
    participant C as Controller
    participant E as BenchmarkEnv
    participant D as DisturbanceList
    participant L as ConstraintList

    C->>E: step(action)
    E->>D: apply(action, env)
    Note over D: WhiteNoise, Impulse, etc.
    D-->>E: noisy_action
    E->>E: physics_update(noisy_action)
    E->>L: is_violated(env)
    L-->>E: bool (violation_status)
    E->>E: compute_reward()
    E-->>C: obs, reward, done, info
```
**Sources:** [safe_control_gym/envs/benchmark_env.py:363-407](), [safe_control_gym/envs/disturbances.py:54-62](), [safe_control_gym/envs/constraints.py:111-130]()

### Constraints
Constraints are defined as functions $g(x, u) \leq 0$. The framework supports:
*   **Bounded Constraints**: Box constraints on state or input [safe_control_gym/envs/constraints.py:249-249]().
*   **Linear/Quadratic Constraints**: Formal algebraic constraints for MPC and Safety Filters [safe_control_gym/envs/constraints.py:284-284]().
*   **Symbolic Integration**: Environments can return symbolic CasADi representations of these constraints for use in solvers [safe_control_gym/envs/constraints.py:89-95]().

For details, see [Constraints and Disturbances](#2.4).

### Disturbances
Disturbances can be injected into observations, actions, or dynamics [safe_control_gym/envs/benchmark_env.py:49-49]().
*   **Types**: `WhiteNoise`, `ImpulseDisturbance`, `StepDisturbance`, and `PeriodicNoise` [safe_control_gym/envs/disturbances.py:6-236]().
*   **Adversarial**: Support for adversarial disturbances where a secondary agent attempts to destabilize the system [safe_control_gym/envs/benchmark_env.py:83-85]().

For details, see [Constraints and Disturbances](#2.4).

---

## Wrappers and Vectorization
To support Reinforcement Learning (RL) workflows, the library provides wrappers for data logging and environment vectorization.
*   **RecordDataWrapper**: Automatically logs states, actions, and rewards for post-experiment analysis [safe_control_gym/experiments/base_experiment.py:40-41]().
*   **Vectorization**: Support for `DummyVecEnv` and `SubprocVecEnv` to parallelize environment steps during training.

For details, see [Environment Wrappers and Vectorized Environments](#2.5).

---

# Page: BenchmarkEnv Base Class

# BenchmarkEnv Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_control_gym/controllers/rarl/rarl_utils.py](safe_control_gym/controllers/rarl/rarl_utils.py)
- [safe_control_gym/envs/benchmark_env.py](safe_control_gym/envs/benchmark_env.py)
- [safe_control_gym/envs/env_wrappers/record_episode_statistics.py](safe_control_gym/envs/env_wrappers/record_episode_statistics.py)
- [safe_control_gym/envs/env_wrappers/vectorized_env/__init__.py](safe_control_gym/envs/env_wrappers/vectorized_env/__init__.py)
- [safe_control_gym/envs/env_wrappers/vectorized_env/dummy_vec_env.py](safe_control_gym/envs/env_wrappers/vectorized_env/dummy_vec_env.py)
- [safe_control_gym/envs/env_wrappers/vectorized_env/subproc_vec_env.py](safe_control_gym/envs/env_wrappers/vectorized_env/subproc_vec_env.py)
- [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env.py](safe_control_gym/envs/env_wrappers/vectorized_env/vec_env.py)
- [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env_utils.py](safe_control_gym/envs/env_wrappers/vectorized_env/vec_env_utils.py)
- [safe_control_gym/envs/gym_control/cartpole.yaml](safe_control_gym/envs/gym_control/cartpole.yaml)
- [safe_control_gym/envs/gym_pybullet_drones/quadrotor.yaml](safe_control_gym/envs/gym_pybullet_drones/quadrotor.yaml)
- [safe_control_gym/experiments/base_experiment.py](safe_control_gym/experiments/base_experiment.py)

</details>



The `BenchmarkEnv` class is the abstract base class for all environments in `safe-control-gym`. It extends the standard `gymnasium.Env` interface to provide specialized infrastructure for safe control, including timing management, trajectory generation, symbolic dynamics integration, and a rigorous lifecycle hook system for step and reset operations [safe_control_gym/envs/benchmark_env.py:42-52]().

## Core Architecture and Lifecycle Hooks

`BenchmarkEnv` defines a template for the environment lifecycle. Subclasses implement specific physics (e.g., PyBullet for Quadrotors or CartPole), while the base class manages constraints, disturbances, and data flow [safe_control_gym/envs/benchmark_env.py:42-87]().

### Lifecycle Hook Sequence
The environment utilizes "before" and "after" hooks to allow modular injection of logic (like disturbance application or cost calculation) without overriding the core `step()` or `reset()` logic in every subclass.

| Hook | Purpose |
| :--- | :--- |
| `before_reset` | Prepares the environment for a reset, such as clearing buffers [safe_control_gym/envs/benchmark_env.py:168](). |
| `after_reset` | Post-processes the initial state, often used for initial observation generation [safe_control_gym/envs/benchmark_env.py:182](). |
| `before_step` | Processes the action before physics simulation (e.g., applying disturbances) [safe_control_gym/envs/benchmark_env.py:114](). |
| `after_step` | Calculates rewards, checks constraints, and prepares the next observation [safe_control_gym/envs/benchmark_env.py:128](). |

### Entity Mapping: BenchmarkEnv Lifecycle
This diagram maps the natural language "Step/Reset Lifecycle" to the specific code entities within the `BenchmarkEnv` class.

```mermaid
graph TD
    subgraph "Reset Lifecycle"
        R["reset()"] --> BR["_before_reset()"]
        BR --> PR["_reset_state()"]
        PR --> AR["_after_reset()"]
    end

    subgraph "Step Lifecycle"
        S["step(action)"] --> BS["_before_step(action)"]
        BS --> PS["_advance_simulation(action)"]
        PS --> AS["_after_step(obs)"]
        AS --> GC["_get_cost()"]
        AS --> GO["_get_observation()"]
    end

    style R stroke-width:2px
    style S stroke-width:2px
```
**Sources:** [safe_control_gym/envs/benchmark_env.py:42-182]()

---

## Timing and Frequency Management

A critical feature of `BenchmarkEnv` is the decoupling of the **Control Frequency** (`CTRL_FREQ`) from the **Physics Frequency** (`PYB_FREQ`).

*   **`CTRL_FREQ`**: The frequency at which the controller provides new actions (e.g., 50Hz) [safe_control_gym/envs/benchmark_env.py:139]().
*   **`PYB_FREQ`**: The frequency at which the underlying PyBullet physics engine steps (e.g., 240Hz) [safe_control_gym/envs/benchmark_env.py:140]().
*   **`PYB_STEPS_PER_CTRL`**: Calculated as `PYB_FREQ / CTRL_FREQ`. The environment automatically executes multiple physics steps for every single `step()` call to maintain temporal accuracy [safe_control_gym/envs/benchmark_env.py:143]().

**Sources:** [safe_control_gym/envs/benchmark_env.py:139-145](), [safe_control_gym/envs/gym_pybullet_drones/quadrotor.yaml:2-3]()

---

## Trajectory Generation

For `Task.TRAJ_TRACKING` [safe_control_gym/envs/benchmark_env.py:32](), the base class provides built-in trajectory generation. These trajectories define the target state $x_{ref}(t)$ for the controller.

*   **Circle**: Generates a circular path in the task space.
*   **Figure-8**: Generates a Lemniscate of Bernoulli.
*   **Square**: Generates a sequence of waypoints forming a square.

The environment manages the `obs_goal_horizon` parameter, which extends the observation vector to include future target states from the trajectory [safe_control_gym/envs/gym_control/cartpole.yaml:33](). If `obs_goal_horizon > 0`, the observation returned by the environment will contain the current state followed by $N$ future reference states [safe_control_gym/envs/gym_pybullet_drones/quadrotor.yaml:35]().

**Sources:** [safe_control_gym/envs/benchmark_env.py:28-33](), [safe_control_gym/envs/gym_control/cartpole.yaml:33]()

---

## Data Logging Pipeline: RecordDataWrapper

To standardize evaluation, `safe_control_gym` uses a `RecordDataWrapper`. When an environment is passed to a `BaseExperiment`, it is automatically wrapped with this class if not already present [safe_control_gym/experiments/base_experiment.py:40-41]().

### Data Flow within Experiment
The `RecordDataWrapper` intercepts `step()` and `reset()` calls to log state, action, reward, and constraint violation data into an internal buffer.

```mermaid
sequenceDiagram
    participant E as BaseExperiment
    participant W as RecordDataWrapper
    participant B as BenchmarkEnv
    
    E->>W: step(action)
    W->>B: step(action)
    B-->>W: obs, rew, done, info
    Note over W: Append data to self.data
    W-->>E: obs, rew, done, info
    
    rect over E, B
    Note right of E: End of Episode
    E->>B: save_data()
    B-->>E: Trajectory CSV/NPZ
    end
```
**Sources:** [safe_control_gym/experiments/base_experiment.py:127-135](), [safe_control_gym/experiments/base_experiment.py:40-41]()

---

## Observation and Action Spaces

`BenchmarkEnv` supports several modifications to the standard Gymnasium spaces:
1.  **Normalized Action Space**: If `normalized_rl_action_space` is True, the environment scales actions from $[-1, 1]$ to the robot's physical limits [safe_control_gym/envs/benchmark_env.py:59]().
2.  **Symbolic Integration**: The environment exposes a `get_prior()` method (often used by controllers) which returns a symbolic CasADi model of the dynamics, allowing for gradient-based optimization in MPC or MPSC [safe_control_gym/experiments/base_experiment.py:42-47]().
3.  **Constraint Penalty**: Rewards can be shaped using `use_constraint_penalty`, which subtracts a fixed `constraint_penalty` from the reward upon violation [safe_control_gym/envs/benchmark_env.py:79-80]().

**Sources:** [safe_control_gym/envs/benchmark_env.py:54-87](), [safe_control_gym/envs/gym_control/cartpole.yaml:27-28]()

---

# Page: Quadrotor Environment

# Quadrotor Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_control_gym/envs/constraints.py](safe_control_gym/envs/constraints.py)
- [safe_control_gym/envs/disturbances.py](safe_control_gym/envs/disturbances.py)
- [safe_control_gym/envs/gym_control/cartpole.py](safe_control_gym/envs/gym_control/cartpole.py)
- [safe_control_gym/envs/gym_pybullet_drones/assets/gate.obj](safe_control_gym/envs/gym_pybullet_drones/assets/gate.obj)
- [safe_control_gym/envs/gym_pybullet_drones/assets/gate.urdf](safe_control_gym/envs/gym_pybullet_drones/assets/gate.urdf)
- [safe_control_gym/envs/gym_pybullet_drones/assets/sphere.urdf](safe_control_gym/envs/gym_pybullet_drones/assets/sphere.urdf)
- [safe_control_gym/envs/gym_pybullet_drones/base_aviary.py](safe_control_gym/envs/gym_pybullet_drones/base_aviary.py)
- [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py](safe_control_gym/envs/gym_pybullet_drones/quadrotor.py)
- [safe_control_gym/envs/gym_pybullet_drones/quadrotor_utils.py](safe_control_gym/envs/gym_pybullet_drones/quadrotor_utils.py)

</details>



The `Quadrotor` environment provides a high-fidelity simulation of multi-rotor aerial vehicles using the PyBullet physics engine. It supports three distinct configurations—1D, 2D, and 3D—allowing for a range of control tasks from simple altitude stabilization to complex 6-DOF trajectory tracking [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py:1-30](). The environment is built upon `BaseAviary`, which handles the low-level PyBullet integration and URDF parsing [safe_control_gym/envs/gym_pybullet_drones/base_aviary.py:52-53]().

## Environment Configurations (`QuadType`)

The environment behavior and state/action spaces are determined by the `QuadType` enum [safe_control_gym/envs/gym_pybullet_drones/quadrotor_utils.py:8-13]().

| Type | Description | State Dimension | Action Dimension |
| :--- | :--- | :--- | :--- |
| `ONE_D` | Vertical movement along the Z-axis. | 2 ($z, \dot{z}$) | 1 (Total Thrust) |
| `TWO_D` | Planar movement in the X-Z plane. | 6 ($x, \dot{x}, z, \dot{z}, \theta, \dot{\theta}$) | 2 (Left/Right Thrust pairs) |
| `THREE_D` | Full 6-DOF spatial movement. | 12 ($x, \dot{x}, y, \dot{y}, z, \dot{z}, \phi, \theta, \psi, p, q, r$) | 4 (Individual Motor Thrusts) |

**Sources:** [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py:187-194](), [safe_control_gym/envs/gym_pybullet_drones/quadrotor_utils.py:8-13]()

## Physics and Motor Mapping

The simulation integrates motor dynamics by mapping control inputs (thrust commands) to motor RPMs and then to physical forces within PyBullet.

### Control Pipeline
1.  **Command to PWM**: The `cmd2pwm` function converts target thrusts into Pulse Width Modulation signals, accounting for the `QuadType` [safe_control_gym/envs/gym_pybullet_drones/quadrotor_utils.py:16-45]().
2.  **PWM to RPM**: The `pwm2rpm` function scales PWM to motor RPMs based on constants parsed from the drone's URDF [safe_control_gym/envs/gym_pybullet_drones/quadrotor_utils.py:48-60]().
3.  **Force Application**: In `BaseAviary`, these RPMs are converted to thrust ($K_f \cdot \omega^2$) and torque ($K_m \cdot \omega^2$) [safe_control_gym/envs/gym_pybullet_drones/base_aviary.py:125-129]().

### Inertial Property Randomization
The environment supports domain randomization for robust control. The `BASE_INERTIAL_PROP_RAND_INFO` dictionary defines uniform distributions for mass ($M$) and principal moments of inertia ($I_{xx}, I_{yy}, I_{zz}$) [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py:47-68]().

**Sources:** [safe_control_gym/envs/gym_pybullet_drones/quadrotor_utils.py:1-61](), [safe_control_gym/envs/gym_pybullet_drones/base_aviary.py:86-106]()

## Symbolic CasADi Model

For model-based controllers (e.g., MPC, LQR), the `Quadrotor` environment implements a `SymbolicModel` using CasADi. This provides symbolic expressions for the nonlinear dynamics, enabling efficient Jacobian and Hessian computation.

### Dynamics Implementation
The symbolic dynamics are constructed in `_setup_symbolic()` [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py:576-577](). It uses:
*   **Rotation Matrices**: `csRotXYZ` for transforming body-frame forces to the inertial frame [safe_control_gym/math_and_models/transformations.py:22-22]().
*   **State Transitions**: Integration of linear and angular accelerations derived from the quadrotor equations of motion.

### Natural Language to Code Entity Map: Modeling
```mermaid
graph TD
    subgraph "Physics Space"
        Gravity["Gravity (g)"]
        Thrust["Motor Thrust (F)"]
        Torque["Body Torques (M)"]
    end

    subgraph "Code Entity Space (quadrotor.py)"
        SymModel["SymbolicModel Class"]
        NX["state_dim (x)"]
        NU["action_dim (u)"]
        FC["fc_func (Continuous Dynamics)"]
        FD["fd_func (Discrete Dynamics)"]
    end

    Gravity --> FC
    Thrust --> NU
    Torque --> NU
    NU --> FC
    NX --> FC
    FC --> FD
    SymModel --> FC
```
**Sources:** [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py:576-750](), [safe_control_gym/math_and_models/symbolic_systems.py:21-21]()

## Trajectory Pipeline

The environment includes a robust pipeline for generating and transforming 3D trajectories.

1.  **Generation**: Initial trajectories (e.g., Circle, Figure-8) are generated in the `BenchmarkEnv` base class.
2.  **Transformation**: The `transform_trajectory` function [safe_control_gym/math_and_models/transformations.py:22-22]() projects 2D primitives into 3D space using a projection point and a normal vector defined in `TASK_INFO` [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py:146-148]().
3.  **Observation Extension**: If `obs_goal_horizon > 0`, future trajectory points are appended to the current observation, allowing the controller to "see" upcoming turns [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py:181-181]().

### Data Flow: Trajectory Processing
```mermaid
graph LR
    subgraph "Configuration"
        TI["TASK_INFO (circle, scale, offset)"]
    end

    subgraph "Logic (quadrotor.py / transformations.py)"
        Gen["_generate_trajectory()"]
        Trans["transform_trajectory()"]
        Wrap["_get_observation()"]
    end

    TI --> Gen
    Gen --> Trans
    Trans --> Wrap
    Wrap --> "Controller select_action()"
```
**Sources:** [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py:138-148](), [safe_control_gym/envs/benchmark_env.py:23-23](), [safe_control_gym/math_and_models/transformations.py:22-22]()

## Constraints and Disturbances

The `Quadrotor` environment supports the standard `safe-control-gym` constraint and disturbance infrastructure.

*   **Constraints**: Default constraints include state bounds (e.g., staying within a specific volume) and input bounds (motor limits) [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py:33-33]().
*   **Disturbances**: Supports `observation`, `action`, and `dynamics` disturbances [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py:35-45](). Dynamics disturbances are applied as external forces/torques within the PyBullet `step()` loop.

**Sources:** [safe_control_gym/envs/constraints.py:13-21](), [safe_control_gym/envs/disturbances.py:6-70]()

---

# Page: CartPole Environment

# CartPole Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_control_gym/envs/benchmark_env.py](safe_control_gym/envs/benchmark_env.py)
- [safe_control_gym/envs/gym_control/cartpole.py](safe_control_gym/envs/gym_control/cartpole.py)
- [safe_control_gym/envs/gym_control/cartpole.yaml](safe_control_gym/envs/gym_control/cartpole.yaml)
- [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py](safe_control_gym/envs/gym_pybullet_drones/quadrotor.py)
- [safe_control_gym/envs/gym_pybullet_drones/quadrotor.yaml](safe_control_gym/envs/gym_pybullet_drones/quadrotor.yaml)
- [safe_control_gym/experiments/base_experiment.py](safe_control_gym/experiments/base_experiment.py)

</details>



The `CartPole` environment is a classic control task implemented using the PyBullet physics engine [safe_control_gym/envs/gym_control/cartpole.py:1-9](). It extends the `BenchmarkEnv` base class to provide symbolic nonlinear dynamics, constraint handling, and domain randomization capabilities [safe_control_gym/envs/gym_control/cartpole.py:23-29]().

### System Dynamics and Control

The state space consists of four variables: cart position ($x$), cart velocity ($\dot{x}$), pole angle ($\theta$), and pole angular velocity ($\dot{\theta}$) [safe_control_gym/envs/gym_control/cartpole.py:141-142](). Control is applied via `p.TORQUE_CONTROL` to the cart's slider joint [safe_control_gym/envs/gym_control/cartpole.py:329-331]().

#### Symbolic Nonlinear Dynamics
The environment provides a symbolic model via `SymbolicModel` using CasADi [safe_control_gym/envs/gym_control/cartpole.py:26, 440-441](). This includes the derivation of nonlinear equations of motion, specifically calculating $\ddot{\theta}$ and $\ddot{x}$ while accounting for gravity, mass, and pole length [safe_control_gym/envs/gym_control/cartpole.py:456-485]().

#### Data Flow: Action to Physics
The following diagram illustrates how control signals flow from the `select_action` call in an experiment to the PyBullet physics engine.

**Control Signal Flow**
```mermaid
graph TD
    subgraph "Experiment Loop"
        A["BaseExperiment._execute_evaluations"] -- "action" --> B["CartPole.step"]
    end

    subgraph "CartPole Entity"
        B --> C["CartPole._apply_action"]
        C -- "p.setJointMotorControl2" --> D["PyBullet Engine"]
        D -- "TORQUE_CONTROL" --> E["Cart Slider Joint"]
    end

    subgraph "Physics Update"
        E --> F["CartPole._get_observation"]
        F -- "p.getJointState" --> G["State: x, x_dot, theta, theta_dot"]
    end
```
**Sources:** [safe_control_gym/experiments/base_experiment.py:123-127](), [safe_control_gym/envs/gym_control/cartpole.py:257-270](), [safe_control_gym/envs/gym_control/cartpole.py:329-335]()

---

### Dynamic URDF Generation and Randomization

A key feature of the `CartPole` environment is its support for domain randomization through dynamic URDF generation. Instead of using a static model, the environment parses a template URDF and modifies physical properties at runtime [safe_control_gym/envs/gym_control/cartpole.py:346-378]().

*   **Inertial Randomization:** The environment can randomize `pole_length`, `cart_mass`, and `pole_mass` [safe_control_gym/envs/gym_control/cartpole.py:75-90]().
*   **URDF Modification:** The `_set_inertial_props` method uses `xml.etree.ElementTree` to inject new values into the `cartpole_template.urdf` before loading it into PyBullet [safe_control_gym/envs/gym_control/cartpole.py:357-378]().
*   **Physics Reloading:** To apply these changes, the environment disables URDF caching and reloads the model during the `reset()` cycle [safe_control_gym/envs/gym_control/cartpole.py:180, 203-205]().

**URDF Randomization Process**
```mermaid
graph LR
    subgraph "Logic Space"
        Init["BenchmarkEnv.reset"] --> Rand["_randomize_values"]
        Rand --> Params["pole_length, pole_mass, cart_mass"]
    end

    subgraph "Code Entity Space"
        Params --> Gen["CartPole._set_inertial_props"]
        Gen -- "xml.etree.ElementTree" --> URDF["Modified URDF String"]
        URDF --> Load["p.loadURDF"]
        Load --> PB["PyBullet World"]
    end
```
**Sources:** [safe_control_gym/envs/gym_control/cartpole.py:346-378](), [safe_control_gym/envs/gym_control/cartpole.py:203-210](), [safe_control_gym/envs/benchmark_env.py:530-550]()

---

### Cost and Reward Evaluation

The environment supports two primary evaluation modes defined in `Cost` [safe_control_gym/envs/benchmark_env.py:21-25]():

1.  **RL Reward (`Cost.RL_REWARD`):** 
    *   Computes a quadratic cost $x^T Q x + u^T R u$ [safe_control_gym/envs/gym_control/cartpole.py:302-304]().
    *   If `rew_exponential` is True, it returns $\exp(-\text{cost})$ to bound the reward in $[0, 1]$ [safe_control_gym/envs/gym_control/cartpole.py:305-306]().
2.  **Quadratic Cost (`Cost.QUADRATIC`):**
    *   Returns the raw quadratic state and control cost, typically used for optimal control methods like LQR or MPC [safe_control_gym/envs/gym_control/cartpole.py:308-309]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `rew_state_weight` | list/ndarray | Weights for $Q$ matrix (x, x_dot, theta, theta_dot) [safe_control_gym/envs/gym_control/cartpole.py:154-156]() |
| `rew_act_weight` | list/ndarray | Weights for $R$ matrix (force) [safe_control_gym/envs/gym_control/cartpole.py:155-157]() |
| `obs_goal_horizon` | int | Number of future goal states appended to observations [safe_control_gym/envs/gym_control/cartpole.py:152]() |
| `obs_wrap_angle` | bool | Whether to wrap $\theta$ to $[-\pi, \pi]$ in observations [safe_control_gym/envs/gym_control/cartpole.py:153]() |

**Sources:** [safe_control_gym/envs/gym_control/cartpole.py:293-313](), [safe_control_gym/envs/benchmark_env.py:21-25]()

---

### Configuration and Constraints

The environment is configured via `cartpole.yaml`. It includes definitions for disturbances and constraints [safe_control_gym/envs/gym_control/cartpole.yaml:1-38]().

*   **Constraints:** Supports `SymmetricStateConstraint` (aliased as `abs_bound`) and `GENERAL_CONSTRAINTS` [safe_control_gym/envs/gym_control/cartpole.py:68-71](). A common configuration is bounding the pole angle $\theta$ and its velocity $\dot{\theta}$ [safe_control_gym/envs/gym_control/cartpole.py:48-51]().
*   **Disturbances:** Supports `observation`, `action`, and `dynamics` disturbances. Dynamics disturbances are 2-dimensional, affecting both the cart and pole accelerations [safe_control_gym/envs/gym_control/cartpole.py:73]().

**Sources:** [safe_control_gym/envs/gym_control/cartpole.py:68-73](), [safe_control_gym/envs/gym_control/cartpole.yaml:1-38]()

---

# Page: Constraints and Disturbances

# Constraints and Disturbances

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_control_gym/envs/benchmark_env.py](safe_control_gym/envs/benchmark_env.py)
- [safe_control_gym/envs/constraints.py](safe_control_gym/envs/constraints.py)
- [safe_control_gym/envs/disturbances.py](safe_control_gym/envs/disturbances.py)
- [safe_control_gym/envs/gym_pybullet_drones/base_aviary.py](safe_control_gym/envs/gym_pybullet_drones/base_aviary.py)
- [safe_control_gym/experiments/base_experiment.py](safe_control_gym/experiments/base_experiment.py)

</details>



This section details the infrastructure for enforcing safety requirements and injecting environmental uncertainty within `safe-control-gym`. The framework is designed to support both classical control (providing symbolic gradients for optimization) and reinforcement learning (providing violation signals and reward penalties).

## Constraint Framework

Constraints in `safe-control-gym` are represented as functions $g(x, u) \leq 0$ [safe_control_gym/envs/constraints.py:25-25](). The system supports state-based, input-based, and joint state-input constraints [safe_control_gym/envs/constraints.py:13-19]().

### Constraint Hierarchy and Implementation

The base `Constraint` class defines the interface for evaluation, violation checking, and symbolic model generation [safe_control_gym/envs/constraints.py:21-32]().

| Class | Description | Key Parameters |
| :--- | :--- | :--- |
| `LinearConstraint` | Implements $Ax + Bu \leq b$ [safe_control_gym/envs/constraints.py:183-183](). | `A`, `b` matrices. |
| `QuadraticConstraint` | Implements $x^T P x + q^T x + r \leq 0$ [safe_control_gym/envs/constraints.py:255-255](). | `P`, `q`, `r` matrices. |
| `BoundedConstraint` | Enforces upper/lower bounds on specific dimensions [safe_control_gym/envs/constraints.py:343-343](). | `lower_bounds`, `upper_bounds`. |
| `DefaultConstraint` | Standard constraints defined for a specific environment [safe_control_gym/envs/constraints.py:440-440](). | Environment-specific logic. |

### Symbolic Constraint Generation
Optimization-based controllers like MPC require symbolic representations of constraints. The `get_symbolic_model()` method in constraint classes returns CasADi expressions [safe_control_gym/envs/constraints.py:89-95](). These are aggregated by `ConstraintList` to form a unified vector-valued constraint function $G(x, u) \leq \mathbf{0}$ [safe_control_gym/envs/constraints.py:588-608]().

### Constraint Flow Diagram
This diagram illustrates how constraints move from configuration to evaluation within the environment loop.

Title: Constraint Evaluation Flow
```mermaid
graph TD
    subgraph "Configuration Space"
        YAML["YAML Config"] -- "constraints: { ... }" --> CF["create_constraint_list()"]
    end

    subgraph "Code Entity Space"
        CF -- "instantiates" --> CL["ConstraintList"]
        CL -- "contains" --> C1["LinearConstraint"]
        CL -- "contains" --> C2["BoundedConstraint"]
    end

    subgraph "Execution Loop (BenchmarkEnv.step)"
        ENV["BenchmarkEnv"] -- "get_value(env)" --> CL
        CL -- "iterates" --> C1 & C2
        C1 -- "sym_func(state)" --> V1["Value/Violation"]
        C2 -- "sym_func(state)" --> V2["Value/Violation"]
        V1 & V2 -- "aggregate" --> INFO["info['constraint_values']"]
    end
```
Sources: [safe_control_gym/envs/constraints.py:21-32](), [safe_control_gym/envs/constraints.py:476-485](), [safe_control_gym/envs/benchmark_env.py:17-17]()

## Disturbance Injection System

Disturbances allow for testing the robustness of controllers by injecting noise or external forces into the system dynamics or observations.

### Disturbance Types

The `Disturbance` base class provides the `apply(target, env)` interface [safe_control_gym/envs/disturbances.py:26-31]().

*   **`WhiteNoise`**: Adds i.i.d. Gaussian noise $\mathcal{N}(0, \sigma)$ to the target variable [safe_control_gym/envs/disturbances.py:195-204]().
*   **`ImpulseDisturbance`**: Applies a magnitude-based force for a specific `duration` starting at a `step_offset` [safe_control_gym/envs/disturbances.py:70-88]().
*   **`StepDisturbance`**: Applies a constant magnitude offset after a specific time step [safe_control_gym/envs/disturbances.py:126-139]().
*   **`PeriodicNoise`**: Injects sinusoidal disturbances defined by amplitude and frequency [safe_control_gym/envs/disturbances.py:233-236]().

### Disturbance Logic and Application
Disturbances are managed by a `DisturbanceList` [safe_control_gym/envs/disturbances.py:38-45](). In the environment's `step()` function, disturbances can be applied to:
1.  **Observations**: Simulating sensor noise.
2.  **Actions**: Simulating actuator uncertainty.
3.  **Dynamics**: Simulating external forces (e.g., wind on a quadrotor).

Title: Disturbance Injection Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        DR["Disturbance Registry"]
        DI["Disturbance Instance"]
        DL["Disturbance Collection"]
    end

    subgraph "Code Entity Space"
        DR -- "maps to" --> CDL["create_disturbance_list()"]
        DI -- "maps to" --> WN["WhiteNoise"]
        DI -- "maps to" --> SD["StepDisturbance"]
        DL -- "maps to" --> DLIST["DisturbanceList"]
    end

    ENV_STEP["BenchmarkEnv.step()"] --> DLIST
    DLIST --> WN & SD
    WN -- "apply(action)" --> ACT["Noisy Action"]
    SD -- "apply(state)" --> DYN["Disturbed Dynamics"]
```
Sources: [safe_control_gym/envs/disturbances.py:6-14](), [safe_control_gym/envs/disturbances.py:38-45](), [safe_control_gym/envs/disturbances.py:270-280]()

## Integration with BenchmarkEnv

The `BenchmarkEnv` class integrates these systems during initialization and the simulation loop:

1.  **Initialization**: The `__init__` method calls `create_constraint_list()` and `create_disturbance_list()` based on the provided configuration [safe_control_gym/envs/benchmark_env.py:155-158]().
2.  **Constraint Enforcement**: If `done_on_violation` is set to `True`, the environment terminates the episode as soon as any constraint in the `ConstraintList` returns `is_violated() == True` [safe_control_gym/envs/benchmark_env.py:78-78]().
3.  **Penalty Calculation**: For RL, `use_constraint_penalty` allows the environment to subtract a `constraint_penalty` from the reward when `is_almost_active()` or `is_violated()` is triggered [safe_control_gym/envs/benchmark_env.py:79-80]().
4.  **Adversarial Disturbances**: The environment supports a specific `adversary_disturbance` which can be scaled and offset, often used in Robust RL (e.g., RARL) [safe_control_gym/envs/benchmark_env.py:83-85]().

Sources: [safe_control_gym/envs/benchmark_env.py:54-87](), [safe_control_gym/envs/constraints.py:111-130](), [safe_control_gym/envs/disturbances.py:270-280]()

---

# Page: Environment Wrappers and Vectorized Environments

# Environment Wrappers and Vectorized Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_control_gym/controllers/ddpg/ddpg.py](safe_control_gym/controllers/ddpg/ddpg.py)
- [safe_control_gym/controllers/ppo/ppo.py](safe_control_gym/controllers/ppo/ppo.py)
- [safe_control_gym/controllers/rarl/rap.py](safe_control_gym/controllers/rarl/rap.py)
- [safe_control_gym/controllers/rarl/rarl.py](safe_control_gym/controllers/rarl/rarl.py)
- [safe_control_gym/controllers/rarl/rarl_utils.py](safe_control_gym/controllers/rarl/rarl_utils.py)
- [safe_control_gym/controllers/sac/sac.py](safe_control_gym/controllers/sac/sac.py)
- [safe_control_gym/envs/env_wrappers/record_episode_statistics.py](safe_control_gym/envs/env_wrappers/record_episode_statistics.py)
- [safe_control_gym/envs/env_wrappers/vectorized_env/__init__.py](safe_control_gym/envs/env_wrappers/vectorized_env/__init__.py)
- [safe_control_gym/envs/env_wrappers/vectorized_env/dummy_vec_env.py](safe_control_gym/envs/env_wrappers/vectorized_env/dummy_vec_env.py)
- [safe_control_gym/envs/env_wrappers/vectorized_env/subproc_vec_env.py](safe_control_gym/envs/env_wrappers/vectorized_env/subproc_vec_env.py)
- [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env.py](safe_control_gym/envs/env_wrappers/vectorized_env/vec_env.py)
- [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env_utils.py](safe_control_gym/envs/env_wrappers/vectorized_env/vec_env_utils.py)

</details>



The `env_wrappers` layer provides essential infrastructure for Reinforcement Learning (RL) training by enabling parallel data collection and automated episode statistics tracking. This layer sits between the raw `BenchmarkEnv` implementations and the controllers, standardizing how batches of observations and rewards are handled across multiple environment instances.

### Core Vectorized Infrastructure

Vectorized environments allow a controller to interact with multiple environment instances simultaneously. This is critical for on-policy algorithms like PPO that require large amounts of experience for stable gradient updates [safe_control_gym/controllers/ppo/ppo.py:48-49]().

#### VecEnv Base Class
The `VecEnv` class is an abstract base class for asynchronous, vectorized environments [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env.py:13](). It defines the interface for batch operations:
*   `step_async(actions)`: Signals all environments to start a step [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env.py:42-50]().
*   `step_wait()`: Blocks until the results (obs, rewards, dones, infos) are ready [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env.py:53-62]().
*   `step(actions)`: A synchronous wrapper calling both async methods [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env.py:76-81]().

#### Implementations
1.  **`DummyVecEnv`**: Runs multiple environments sequentially in a single thread [safe_control_gym/envs/env_wrappers/vectorized_env/dummy_vec_env.py:12-13](). It is typically used for debugging or when `n_processes=1` [safe_control_gym/envs/env_wrappers/vectorized_env/__init__.py:64-66]().
2.  **`SubprocVecEnv`**: Runs environments in parallel using the `multiprocessing` module [safe_control_gym/envs/env_wrappers/vectorized_env/subproc_vec_env.py:20-21](). It uses `multiprocessing.Pipe` for communication between the main process and worker processes [safe_control_gym/envs/env_wrappers/vectorized_env/subproc_vec_env.py:31-33]().

#### Factory Function
The `make_vec_envs` function serves as the primary entry point for creating these structures [safe_control_gym/envs/env_wrappers/vectorized_env/__init__.py:42-46](). It automatically chooses between `SubprocVecEnv` and `DummyVecEnv` based on the `n_processes` argument [safe_control_gym/envs/env_wrappers/vectorized_env/__init__.py:62-66]().

**Vectorized Environment Data Flow**

```mermaid
graph TD
    subgraph "Main Process (Controller)"
        A["Controller.learn()"] --> B["make_vec_envs"]
        B --> C["VecEnv.step(batch_actions)"]
    end

    subgraph "Vectorization Layer"
        C -- "split actions" --> D1["Worker 0"]
        C -- "split actions" --> D2["Worker 1"]
        C -- "split actions" --> Dn["Worker N"]
    end

    subgraph "Environment Instances"
        D1 --> E1["BenchmarkEnv 0"]
        D2 --> E2["BenchmarkEnv 1"]
        Dn --> En["BenchmarkEnv N"]
    end

    E1 -- "obs, rew, done" --> D1
    E2 -- "obs, rew, done" --> D2
    En -- "obs, rew, done" --> Dn

    D1 -- "pipe/list" --> F["_flatten_obs"]
    D2 -- "pipe/list" --> F
    Dn -- "pipe/list" --> F
    F --> G["Batch (N, Obs_Dim)"]
    G --> A
```
*Sources: [safe_control_gym/envs/env_wrappers/vectorized_env/__init__.py:42-67](), [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env.py:13-81](), [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env_utils.py:68-76]()*

---

### Episode Statistics Tracking

The codebase provides two specific wrappers for tracking performance metrics like cumulative rewards, episode lengths, and safety constraint violations.

#### RecordEpisodeStatistics
A `gym.Wrapper` for single environment instances [safe_control_gym/envs/env_wrappers/record_episode_statistics.py:13](). It maintains a `return_queue` and `length_queue` using `collections.deque` [safe_control_gym/envs/env_wrappers/record_episode_statistics.py:29-30]().

#### VecRecordEpisodeStatistics
A `VecEnvWrapper` that tracks statistics across all parallel environments [safe_control_gym/envs/env_wrappers/record_episode_statistics.py:92](). It intercepts `step_wait()` to aggregate data when any sub-environment returns `done=True` [safe_control_gym/envs/env_wrappers/record_episode_statistics.py:139-152]().

#### Custom Trackers
Both wrappers support `add_tracker(name, init_value, mode)`, allowing controllers to register custom metrics [safe_control_gym/envs/env_wrappers/record_episode_statistics.py:36-40]():
*   **`accumulate`**: Maintains a rolling sum (e.g., total constraint violations) [safe_control_gym/envs/env_wrappers/record_episode_statistics.py:44]().
*   **`queue`**: Stores individual episode results in a deque (e.g., MSE, constraint values) [safe_control_gym/envs/env_wrappers/record_episode_statistics.py:45]().

**Entity Association: RL Controllers and Wrappers**

```mermaid
classDiagram
    class PPO {
        +env: VecRecordEpisodeStatistics
        +eval_env: RecordEpisodeStatistics
        +reset()
    }
    class make_vec_envs {
        <<function>>
    }
    class VecRecordEpisodeStatistics {
        +add_tracker(name, mode)
        +step_wait()
    }
    class RecordEpisodeStatistics {
        +add_tracker(name, mode)
        +step()
    }
    class SubprocVecEnv {
        +remotes
        +ps: List[Process]
    }

    PPO ..> make_vec_envs : calls
    PPO --> VecRecordEpisodeStatistics : wraps training env
    PPO --> RecordEpisodeStatistics : wraps eval env
    VecRecordEpisodeStatistics --> SubprocVecEnv : wraps
    make_vec_envs --> SubprocVecEnv : instantiates
```
*Sources: [safe_control_gym/controllers/ppo/ppo.py:48-51](), [safe_control_gym/envs/env_wrappers/record_episode_statistics.py:13-167](), [safe_control_gym/envs/env_wrappers/vectorized_env/__init__.py:42-67]()*

---

### Implementation Details

#### Observation Handling
Vectorized environments use utility functions in `vec_env_utils.py` to manage data shapes:
*   `_flatten_obs(obs)`: Converts a list of observations from individual environments into a single NumPy array of shape `(N, *obs_shape)` or a dictionary of stacked arrays [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env_utils.py:68-76]().
*   `_unflatten_obs(obs)`: Reverses the process, splitting a batch into a list of individual observations [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env_utils.py:79-91]().

#### Random State Management
To ensure reproducibility in parallel execution, `SubprocVecEnv` and `DummyVecEnv` implement methods to get and set the random states of all underlying environments:
*   `get_env_random_state()`: Collects random states from all workers [safe_control_gym/envs/env_wrappers/vectorized_env/subproc_vec_env.py:101-105]().
*   `set_env_random_state(states)`: Distributes states back to workers, typically used when restoring an experiment from a checkpoint [safe_control_gym/envs/env_wrappers/vectorized_env/subproc_vec_env.py:107-109]().

#### Serialization
`SubprocVecEnv` uses `CloudpickleWrapper` to bypass limitations of the standard `pickle` module when sending environment-constructing functions (`_thunk`) to child processes [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env_utils.py:7-20]().

| Feature | `DummyVecEnv` | `SubprocVecEnv` |
| :--- | :--- | :--- |
| **Parallelism** | Sequential (Single Thread) | Parallel (Multiprocessing) |
| **Communication** | Direct Method Calls | `multiprocessing.Pipe` |
| **Best For** | Debugging, Evaluation | RL Training Rollouts |
| **Memory Overhead** | Low | High (One process per worker) |

*Sources: [safe_control_gym/envs/env_wrappers/vectorized_env/dummy_vec_env.py:12-120](), [safe_control_gym/envs/env_wrappers/vectorized_env/subproc_vec_env.py:20-158](), [safe_control_gym/envs/env_wrappers/vectorized_env/vec_env_utils.py:7-99]()*

---

# Page: Controllers

# Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [safe_control_gym/controllers/__init__.py](safe_control_gym/controllers/__init__.py)
- [safe_control_gym/controllers/base_controller.py](safe_control_gym/controllers/base_controller.py)
- [safe_control_gym/controllers/pid/pid.py](safe_control_gym/controllers/pid/pid.py)
- [safe_control_gym/controllers/safe_explorer/safe_ppo.py](safe_control_gym/controllers/safe_explorer/safe_ppo.py)

</details>



The `safe-control-gym` framework provides a diverse suite of controllers ranging from classical control theory to state-of-the-art reinforcement learning. All controllers inherit from a unified interface, ensuring compatibility with the environment's symbolic dynamics and the experiment orchestration system.

### The BaseController Interface

All algorithms implement the `BaseController` abstract base class [safe_control_gym/controllers/base_controller.py:8-197](). This interface defines the standard lifecycle for an agent, including action selection, learning, and state persistence.

*   **Lifecycle Methods**: Controllers must implement `select_action()` [safe_control_gym/controllers/base_controller.py:50-60]() for inference and `reset()` [safe_control_gym/controllers/base_controller.py:91-93]() for initialization. Optional methods like `learn()` [safe_control_gym/controllers/base_controller.py:79-88]() handle training logic.
*   **Symbolic Prior Injection**: The `get_prior()` method [safe_control_gym/controllers/base_controller.py:134-196]() allows controllers to extract symbolic CasADi models from the environment. This supports "sim-to-real" robustness testing by allowing the controller to use a "prior" model with randomized parameters (e.g., mismatched mass or inertia) while the environment runs on "true" physics.
*   **Device Management**: The base class automatically handles `torch.device` placement (CPU/CUDA) based on the `use_gpu` configuration [safe_control_gym/controllers/base_controller.py:44-45]().

For a deep dive into the interface and its utility methods, see [BaseController Interface](#3.1).

### Controller Families

The library categorizes its implementations into three primary families. These are registered via the central registry [safe_control_gym/controllers/__init__.py:1-56]() using unique string identifiers (e.g., `'lqr'`, `'ppo'`, `'gp_mpc'`).

#### Classical Control
This family includes foundational control algorithms that typically rely on linearizations or simple feedback loops.
*   **PID**: A cascaded position/attitude controller specifically implemented for quadrotors [safe_control_gym/controllers/pid/pid.py:17-151]().
*   **LQR/iLQR**: Linear Quadratic Regulator and its iterative variant for nonlinear systems, utilizing the environment's symbolic Jacobians and Hessians [safe_control_gym/controllers/lqr/lqr.py](), [safe_control_gym/controllers/lqr/ilqr.py]().

For details, see [Classical Controllers: PID and LQR](#3.2).

#### Model Predictive Control (MPC)
MPC controllers solve an optimization problem over a finite time horizon at every step.
*   **Linear & Nonlinear MPC**: Uses CasADi and IPOPT to solve constrained trajectory optimization [safe_control_gym/controllers/mpc/mpc.py]().
*   **GP-MPC**: Incorporates Gaussian Processes to learn residual dynamics for cautious control [safe_control_gym/controllers/mpc/gp_mpc.py]().
*   **Acados MPC**: Provides high-performance MPC using the `acados` solver and C-code generation [safe_control_gym/controllers/mpc/mpc_acados.py]().

For details, see [Model Predictive Control (MPC)](#3.3).

#### Reinforcement Learning (RL)
The RL suite includes model-free and adversarial algorithms, often integrated with the `ExperimentLogger` for TensorBoard visualization.
*   **On-Policy/Off-Policy**: Standard implementations of PPO, SAC, and DDPG.
*   **Adversarial RL**: RARL and RAP for robust training against disturbances [safe_control_gym/controllers/rarl/rarl.py]().
*   **Safe RL**: `SafeExplorerPPO` utilizes a safety layer to project actions onto a safe manifold [safe_control_gym/controllers/safe_explorer/safe_ppo.py:23-72]().

For details, see [Reinforcement Learning Controllers](#3.4).

### Code-to-System Mapping

The following diagram illustrates how the `BaseController` acts as the bridge between the high-level algorithm logic and the low-level environment dynamics.

**Controller System Architecture**
```mermaid
graph TD
    subgraph "Control Logic (Natural Language)"
        PID["Proportional-Integral-Derivative"]
        MPC["Model Predictive Control"]
        RL["Reinforcement Learning"]
    end

    subgraph "Code Entity Space (safe_control_gym/controllers/)"
        BC["BaseController (base_controller.py)"]
        REG["Registry (__init__.py)"]
        
        PID_C["PID Class (pid/pid.py)"]
        MPC_C["MPC Class (mpc/mpc.py)"]
        PPO_C["PPO Class (ppo/ppo.py)"]
    end

    subgraph "Execution Flow"
        EXP["BaseExperiment"]
        ENV["BenchmarkEnv"]
    end

    PID --> PID_C
    MPC --> MPC_C
    RL --> PPO_C

    PID_C -- "inherits" --> BC
    MPC_C -- "inherits" --> BC
    PPO_C -- "inherits" --> BC

    REG -- "instantiates" --> BC
    EXP -- "calls select_action()" --> BC
    BC -- "calls get_prior()" --> ENV
```
Sources: [safe_control_gym/controllers/base_controller.py:8-197](), [safe_control_gym/controllers/__init__.py:1-56](), [safe_control_gym/controllers/pid/pid.py:17-55]().

### Registration and Configuration Pattern

Controllers are instantiated dynamically using the `register()` system. This allows users to swap algorithms via CLI arguments or YAML configuration files.

**Registration and Config Flow**
```mermaid
graph LR
    subgraph "Configuration (YAML)"
        Default["pid.yaml / ppo.yaml"]
        Override["user_overrides.yaml"]
    end

    subgraph "Registry (safe_control_gym/utils/registration.py)"
        ID["idx: 'ppo'"]
        EP["entry_point: '...ppo:PPO'"]
    end

    subgraph "Instantiation"
        CF["ConfigFactory"]
        CTRL["Controller Instance"]
    end

    Default --> CF
    Override --> CF
    CF --> ID
    ID --> EP
    EP --> CTRL
```
Sources: [safe_control_gym/controllers/__init__.py:25-31](), [README.md:103-108]().

| Controller ID | Class Name | Primary Application | Key File |
| :--- | :--- | :--- | :--- |
| `pid` | `PID` | Quadrotor tracking | [safe_control_gym/controllers/pid/pid.py]() |
| `lqr` | `LQR` | Linear stabilization | [safe_control_gym/controllers/lqr/lqr.py]() |
| `mpc` | `MPC` | Nonlinear constrained control | [safe_control_gym/controllers/mpc/mpc.py]() |
| `ppo` | `PPO` | Model-free RL | [safe_control_gym/controllers/ppo/ppo.py]() |
| `safe_explorer_ppo` | `SafeExplorerPPO` | Constrained RL | [safe_control_gym/controllers/safe_explorer/safe_ppo.py]() |

Sources: [safe_control_gym/controllers/__init__.py:1-56](), [README.md:150-162]().

---

# Page: BaseController Interface

# BaseController Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_control_gym/controllers/base_controller.py](safe_control_gym/controllers/base_controller.py)
- [safe_control_gym/controllers/safe_explorer/safe_ppo.py](safe_control_gym/controllers/safe_explorer/safe_ppo.py)
- [safe_control_gym/safety_filters/__init__.py](safe_control_gym/safety_filters/__init__.py)
- [safe_control_gym/utils/configuration.py](safe_control_gym/utils/configuration.py)
- [safe_control_gym/utils/logging.py](safe_control_gym/utils/logging.py)
- [safe_control_gym/utils/plotting.py](safe_control_gym/utils/plotting.py)
- [safe_control_gym/utils/registration.py](safe_control_gym/utils/registration.py)

</details>



The `BaseController` class is the foundational abstract base class for all control algorithms in `safe-control-gym`. It defines a standardized lifecycle and API that allows diverse algorithms—ranging from classical PID and LQR to complex Model Predictive Control (MPC) and Reinforcement Learning (RL) agents—to be used interchangeably within the benchmark's experiment orchestration framework.

### Core Lifecycle Methods

The `BaseController` defines several key methods that manage the agent's state throughout training and evaluation.

*   **`__init__`**: Sets up the basic environment function, training flags, and output directories. It also handles device placement (CPU vs. GPU) and initializes algorithm-specific arguments passed via `**kwargs` [safe_control_gym/controllers/base_controller.py:11-47]().
*   **`select_action(obs, info)`**: The primary interface for control. It takes the current observation and environment info to return the next action [safe_control_gym/controllers/base_controller.py:50-60]().
*   **`learn(env, **kwargs)`**: An optional hook for algorithms that require training (e.g., RL agents or MPSC residual learners). By default, it is a no-op [safe_control_gym/controllers/base_controller.py:79-88]().
*   **`reset()`**: Abstract method used to initialize the controller for a new training or evaluation session [safe_control_gym/controllers/base_controller.py:90-93]().
*   **`reset_before_run(obs, info, env)`**: Specifically used to reinitialize the controller state immediately before a single execution run/episode without necessarily resetting the entire learned model [safe_control_gym/controllers/base_controller.py:95-102]().
*   **`save(path)` / `load(path)`**: Standardized methods for checkpointing model parameters and experiment state [safe_control_gym/controllers/base_controller.py:110-128]().

#### Controller Lifecycle and Data Flow
This diagram illustrates how `BaseExperiment` interacts with the `BaseController` methods during a standard simulation loop.

```mermaid
graph TD
    subgraph "Experiment Loop"
        Init["BaseController.__init__()"] --> Reset["BaseController.reset()"]
        Reset --> PreRun["BaseController.reset_before_run()"]
        PreRun --> Step["BaseController.select_action(obs, info)"]
        Step --> EnvStep["Environment.step(action)"]
        EnvStep --> Step
        Step --> Learn["BaseController.learn(env)"]
        Learn --> Save["BaseController.save(path)"]
    end

    subgraph "Code Entities"
        BC["BaseController"]
        BE["BaseExperiment"]
        SL["select_action"]
        LR["learn"]
    end

    BC --- SL
    BC --- LR
```
Sources: [safe_control_gym/controllers/base_controller.py:8-128]()

---

### Symbolic Model Injection via `get_prior`

A unique feature of `safe-control-gym` is the ability to inject symbolic models (priors) into controllers. This is essential for model-based algorithms like MPC or iLQR. The `get_prior` method fetches the `SymbolicModel` from the environment and allows for the customization of physical properties (e.g., mass, inertia) to simulate model mismatch [safe_control_gym/controllers/base_controller.py:134-174]().

#### Prior Randomization and Sim-to-Real Robustness
To test robustness, the `prior_prop` can be randomized using `prior_prop_rand_info`. This simulates estimation errors where the controller's internal model differs from the true simulation dynamics [safe_control_gym/controllers/base_controller.py:179-188]().

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Prior Prop** | Dictionary of physical parameters (M, Iyy, etc.) | `prior_info.get('prior_prop')` |
| **Randomization** | Applies noise to the prior properties | `env._randomize_values_by_info()` |
| **Symbolic Setup** | Rebuilds the CasADi model with new parameters | `env._setup_symbolic(prior_prop)` |

Sources: [safe_control_gym/controllers/base_controller.py:146-152](), [safe_control_gym/controllers/base_controller.py:175-196]()

---

### Device Placement and Hardware Acceleration

The `BaseController` automatically manages `torch.device` placement based on the `use_gpu` flag and hardware availability.

*   **Logic**: It checks `torch.cuda.is_available()` and assigns `self.device` to either `'cuda'` or `'cpu'` [safe_control_gym/controllers/base_controller.py:44-45]().
*   **Usage in Subclasses**: Inheriting classes (like `SafeExplorerPPO`) use `self.device` to move neural network modules (e.g., `SafetyLayer`, `SafePPOAgent`) to the appropriate hardware [safe_control_gym/controllers/safe_explorer/safe_ppo.py:56-72]().

Sources: [safe_control_gym/controllers/base_controller.py:44-45](), [safe_control_gym/controllers/safe_explorer/safe_ppo.py:56-72]()

---

### ExperimentLogger Integration

Controllers integrate with `ExperimentLogger` to handle multi-channel logging (Stdout, Text Files, and TensorBoard).

*   **Initialization**: In subclasses, the logger is typically instantiated with the `output_dir` and flags for `log_file_out` and `use_tensorboard` [safe_control_gym/controllers/safe_explorer/safe_ppo.py:81-88]().
*   **Functionality**: The logger provides `add_scalar` and `add_scalars` methods to track metrics like loss, reward, or constraint violations over time [safe_control_utils/logging.py:167-198]().
*   **Cleanup**: The `close()` method ensures all file handlers and TensorBoard writers are properly shut down [safe_control_gym/utils/logging.py:153-158]().

#### Logging Architecture
This diagram maps the `ExperimentLogger` components to their respective outputs.

```mermaid
graph LR
    subgraph "ExperimentLogger (safe_control_gym/utils/logging.py)"
        EL["ExperimentLogger"]
        SOL["StdoutLogger"]
        FL["FileLogger"]
        TB["SummaryWriter (TensorBoard)"]
    end

    EL --> SOL
    EL --> FL
    EL --> TB

    SOL -->|"std_out.txt"| Console["Terminal Output"]
    FL -->|"name.log"| CSV["CSV/Text Files"]
    TB -->|"events.out.tfevents"| Dashboard["TensorBoard UI"]
```
Sources: [safe_control_gym/utils/logging.py:111-158](), [safe_control_gym/controllers/safe_explorer/safe_ppo.py:81-88]()

---

### Configuration and Registration

Controllers are instantiated using the `ConfigFactory` and the `Registry` system. The `BaseController` receives its configuration as a `munch` object (dictionary with attribute access) containing `algo_config` and `task_config` [safe_control_gym/utils/configuration.py:64-92]().

1.  **Registry**: Each controller (e.g., `linear_mpsc`, `cbf`) is registered with an `entry_point` and a default YAML config [safe_control_gym/safety_filters/__init__.py:5-15]().
2.  **Spec**: The `Spec` class handles the loading of these entry points and the merging of default configs [safe_control_gym/utils/registration.py:25-59]().
3.  **Factory**: `ConfigFactory` merges CLI overrides with these defaults to produce the final configuration used to initialize the controller [safe_control_gym/utils/configuration.py:75-87]().

Sources: [safe_control_gym/utils/configuration.py:14-92](), [safe_control_gym/utils/registration.py:25-76](), [safe_control_gym/safety_filters/__init__.py:1-16]()

---

# Page: Classical Controllers: PID and LQR

# Classical Controllers: PID and LQR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [safe_control_gym/controllers/__init__.py](safe_control_gym/controllers/__init__.py)
- [safe_control_gym/controllers/lqr/ilqr.py](safe_control_gym/controllers/lqr/ilqr.py)
- [safe_control_gym/controllers/lqr/ilqr.yaml](safe_control_gym/controllers/lqr/ilqr.yaml)
- [safe_control_gym/controllers/lqr/lqr.py](safe_control_gym/controllers/lqr/lqr.py)
- [safe_control_gym/controllers/lqr/lqr.yaml](safe_control_gym/controllers/lqr/lqr.yaml)
- [safe_control_gym/controllers/lqr/lqr_utils.py](safe_control_gym/controllers/lqr/lqr_utils.py)
- [safe_control_gym/controllers/pid/__init__.py](safe_control_gym/controllers/pid/__init__.py)
- [safe_control_gym/controllers/pid/pid.py](safe_control_gym/controllers/pid/pid.py)
- [safe_control_gym/controllers/pid/pid.yaml](safe_control_gym/controllers/pid/pid.yaml)

</details>



This page details the implementation of classical control algorithms within `safe-control-gym`. These controllers serve as robust baselines and provide the foundation for more advanced learning-based approaches. The suite includes a cascaded PID controller specifically tuned for quadrotors, a standard Linear Quadratic Regulator (LQR), and an Iterative LQR (iLQR) for nonlinear refinement.

## PID Controller

The `PID` class implements a cascaded position and attitude control scheme based on work for Crazyflie nano-quadrotors [safe_control_gym/controllers/pid/pid.py:1-4](). It is currently restricted to the `QUADROTOR` environment [safe_control_gym/controllers/pid/pid.py:59-60]().

### Control Architecture
The controller operates in two stages:
1.  **Position Control**: Computes the required thrust and target roll/pitch angles to reach a 3D setpoint [safe_control_gym/controllers/pid/pid.py:153-160]().
2.  **Attitude Control**: Computes the required motor RPMs based on the orientation error and target rates [safe_control_gym/controllers/pid/pid.py:214-220]().

The implementation includes integral windup prevention by clipping the integrated error within specific limits [safe_control_gym/controllers/pid/pid.py:193-195]().

### Mixer and PWM Mapping
The raw control outputs (thrust and torques) are converted to motor speeds using a mixer matrix and physical constants:
*   **Mixer Matrix**: Maps vertical thrust, roll, pitch, and yaw torques to the four motors [safe_control_gym/controllers/pid/pid.py:76]().
*   **PWM2RPM**: Converts pulse-width modulation signals to revolutions per minute using `PWM2RPM_SCALE` and `PWM2RPM_CONST` [safe_control_gym/controllers/pid/pid.py:72-73]().
*   **Thrust Coefficient ($K_f$)**: Final conversion from RPM to force applied in the simulation [safe_control_gym/controllers/pid/pid.py:147]().

### PID Data Flow
The following diagram illustrates how the `PID` controller interacts with the Quadrotor environment and its internal control methods.

**PID Controller Logic Flow**
```mermaid
graph TD
    subgraph "PID_Controller [safe_control_gym/controllers/pid/pid.py]"
        select_action["select_action(obs, info)"] --> pos_ctrl["_dslPIDPositionControl()"]
        pos_ctrl --> att_ctrl["_dslPIDAttitudeControl()"]
        att_ctrl --> mixer["Apply MIXER_MATRIX"]
        mixer --> pwm_clip["Clip to MIN_PWM / MAX_PWM"]
        pwm_clip --> out["Return KF * RPM^2"]
    end
    
    subgraph "Environment [safe_control_gym/envs/quadrotor/]"
        obs["Observation (Pos, Quat, Vel)"] --> select_action
        out --> step["Env Step"]
    end
```
**Sources:** [safe_control_gym/controllers/pid/pid.py:83-151](), [safe_control_gym/controllers/pid/pid.py:153-212](), [safe_control_gym/controllers/pid/pid.py:214-284]().

---

## LQR and iLQR Controllers

The LQR family utilizes the symbolic *a priori* dynamics provided by the environment's `SymbolicModel` [safe_control_gym/controllers/lqr/lqr.py:32]().

### Linear Quadratic Regulator (LQR)
The `LQR` controller computes a static gain matrix $K$ by solving the Algebraic Riccati Equation (ARE). It supports both continuous and discrete-time dynamics via `scipy.linalg.solve_continuous_are` and `scipy.linalg.solve_discrete_are` [safe_control_gym/controllers/lqr/lqr_utils.py:27-37]().

The control law applied is:
$u = -K(x - x_{goal}) + u_{eq}$
where $u_{eq}$ is the equilibrium input [safe_control_gym/controllers/lqr/lqr.py:61-64]().

### Iterative LQR (iLQR)
The `iLQR` controller extends LQR to nonlinear systems by iteratively linearizing the dynamics along a trajectory and performing a backward pass to update the control gains and feedforward terms [safe_control_gym/controllers/lqr/ilqr.py:16-17]().

**Key Features:**
*   **Discretization**: Uses `discretize_linear_system` to transform continuous symbolic Jacobians into discrete-time matrices [safe_control_gym/controllers/lqr/lqr_utils.py:42-74]().
*   **Hessian Regularization**: Uses a $\lambda$ (lambda) factor to ensure the Hessian is well-conditioned for inversion during the backward pass [safe_control_gym/controllers/lqr/ilqr.py:44-46]().
*   **Convergence Checking**: The `learn()` loop monitors the cost reduction and terminates when the change is below `epsilon` [safe_control_gym/controllers/lqr/ilqr.py:170-173]().

### iLQR Implementation Structure
The diagram below maps the mathematical steps of iLQR to the specific functions in the codebase.

**iLQR Algorithm to Code Mapping**
```mermaid
graph TD
    subgraph "iLQR_Class [safe_control_gym/controllers/lqr/ilqr.py]"
        learn["learn() Loop"] --> run["run() Forward Pass"]
        run --> update_policy["update_policy()"]
        
        subgraph "Backward_Pass [update_policy]"
            linearize["model.df_func() & discretize_linear_system()"]
            hessian["Compute Q_uu with lamb regularization"]
            gain["Compute k (ff) and K (fb)"]
        end
        
        update_policy --> conv_check{"Cost Converged?"}
        conv_check -- "No" --> learn
        conv_check -- "Yes" --> finish["Save best_iteration"]
    end
```
**Sources:** [safe_control_gym/controllers/lqr/ilqr.py:84-181](), [safe_control_gym/controllers/lqr/ilqr.py:185-260](), [safe_control_gym/controllers/lqr/lqr_utils.py:7-39]().

---

## Configuration Parameters

The classical controllers are configured via YAML files. Key parameters include:

### PID Configuration (`pid.yaml`)
| Parameter | Description | Default (Quadrotor) |
| :--- | :--- | :--- |
| `P_COEFF_FOR` | Proportional gains for position [x, y, z] | `[0.4, 0.4, 1.25]` |
| `I_COEFF_TOR` | Integral gains for attitude [roll, pitch, yaw] | `[0.0, 0.0, 500.0]` |
| `KF` | Thrust coefficient | `3.16e-10` |
| `MAX_PWM` | Maximum PWM signal | `65535` |

**Sources:** [safe_control_gym/controllers/pid/pid.yaml:1-21]()

### LQR/iLQR Configuration (`lqr.yaml`, `ilqr.yaml`)
| Parameter | Description | Default |
| :--- | :--- | :--- |
| `q_lqr` | Diagonals of state cost weight matrix $Q$ | `[1]` |
| `r_lqr` | Diagonals of input cost weight matrix $R$ | `[0.1]` |
| `discrete_dynamics` | Whether to use discrete-time ARE | `True` |
| `max_iterations` | (iLQR only) Max training iterations | `15` |
| `lamb_factor` | (iLQR only) Multiplier for Hessian regularization | `10` |
| `epsilon` | (iLQR only) Convergence tolerance | `0.01` |

**Sources:** [safe_control_gym/controllers/lqr/lqr.yaml:1-9](), [safe_control_gym/controllers/lqr/ilqr.yaml:1-15]()

---

# Page: Model Predictive Control (MPC)

# Model Predictive Control (MPC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [examples/mpc/mpc_experiment.py](examples/mpc/mpc_experiment.py)
- [examples/mpc/mpc_experiment.sh](examples/mpc/mpc_experiment.sh)
- [safe_control_gym/controllers/mpc/gp_mpc.py](safe_control_gym/controllers/mpc/gp_mpc.py)
- [safe_control_gym/controllers/mpc/gp_mpc.yaml](safe_control_gym/controllers/mpc/gp_mpc.yaml)
- [safe_control_gym/controllers/mpc/gp_utils.py](safe_control_gym/controllers/mpc/gp_utils.py)
- [safe_control_gym/controllers/mpc/linear_mpc.py](safe_control_gym/controllers/mpc/linear_mpc.py)
- [safe_control_gym/controllers/mpc/linear_mpc.yaml](safe_control_gym/controllers/mpc/linear_mpc.yaml)
- [safe_control_gym/controllers/mpc/mpc.py](safe_control_gym/controllers/mpc/mpc.py)
- [safe_control_gym/controllers/mpc/mpc.yaml](safe_control_gym/controllers/mpc/mpc.yaml)
- [safe_control_gym/controllers/mpc/mpc_acados.py](safe_control_gym/controllers/mpc/mpc_acados.py)
- [safe_control_gym/controllers/mpc/mpc_acados.yaml](safe_control_gym/controllers/mpc/mpc_acados.yaml)
- [safe_control_gym/controllers/mpc/mpc_utils.py](safe_control_gym/controllers/mpc/mpc_utils.py)
- [safe_control_gym/utils/utils.py](safe_control_gym/utils/utils.py)

</details>



The MPC family in `safe-control-gym` provides a suite of optimization-based controllers ranging from standard nonlinear formulations to data-driven Gaussian Process MPC and high-performance C-generated solvers via acados. All controllers leverage CasADi for symbolic optimization and automatic differentiation.

## MPC Optimization Lifecycle

The MPC controllers follow a structured lifecycle for constructing and solving the optimization graph. This process is primarily managed within `reset()` and `select_action()`.

### 1. Model Initialization
The controller retrieves the symbolic model from the environment using `get_prior(env)` [safe_control_gym/controllers/mpc/mpc.py:67-67](). This provides the state transition functions and Jacobians used for dynamics constraints.

### 2. Constraint Construction
Constraints are gathered from the environment and any `additional_constraints` provided in the configuration [safe_control_gym/controllers/mpc/mpc.py:56-64](). These are processed into symbolic forms for the optimizer [safe_control_gym/controllers/mpc/mpc_utils.py:84-101]().

### 3. Optimizer Setup
The `setup_optimizer()` method builds the CasADi `Opti` graph. It defines:
*   **Variables**: State ($x$) and input ($u$) trajectories over the horizon $T$ [safe_control_gym/controllers/mpc/mpc.py:206-208]().
*   **Cost Function**: A quadratic cost based on $Q$ and $R$ matrices, summing stage costs and a terminal cost [safe_control_gym/controllers/mpc/mpc.py:218-232]().
*   **Dynamics Constraints**: Multiple shooting constraints ensuring $x_{k+1} = f(x_k, u_k)$ using RK4 discretization [safe_control_gym/controllers/mpc/mpc.py:240-243]().
*   **Safety Constraints**: State and input bounds applied at each step of the horizon [safe_control_gym/controllers/mpc/mpc.py:246-258]().

### 4. Receding Horizon Execution
In `select_action()`, the controller updates the initial state parameter, solves the NLP, and returns the first optimal action $u_0$. If `warmstart` is enabled, the previous solution is used to initialize the next optimization [safe_control_gym/controllers/mpc/mpc.py:302-308]().

### Diagram: Optimization Graph Construction
The following diagram maps the logical optimization components to the `MPC` class entities.

```mermaid
graph TD
    subgraph "MPC_Entity_Space"
        A["MPC.setup_optimizer()"] --> B["cs.Opti()"]
        B --> C["x_var, u_var (Variables)"]
        B --> D["x_init, x_ref (Parameters)"]
        
        E["MPC.set_dynamics_func()"] --> F["rk_discrete()"]
        F --> G["Dynamics Constraints"]
        
        H["MPC.constraints"] --> I["State/Input Constraints"]
        
        J["MPC.Q, MPC.R"] --> K["Cost Function"]
    end

    subgraph "Optimization_Graph"
        G --> L["subject_to(x_k+1 == f(x_k, u_k))"]
        I --> M["subject_to(g(x,u) <= 0)"]
        K --> N["minimize(sum(stage_costs) + terminal_cost)"]
    end
    
    L & M & N --> O["IPOPT / SQP Solver"]
```
Sources: `[safe_control_gym/controllers/mpc/mpc.py:186-285]()`, `[safe_control_gym/controllers/mpc/mpc_utils.py:42-64]()`.

---

## Linear MPC
The `LinearMPC` class simplifies the optimization by linearizing the dynamics around an equilibrium point $(X_{EQ}, U_{EQ})$ [safe_control_gym/controllers/mpc/linear_mpc.py:74-81](). 

*   **Solver Options**: Supports convex solvers like `qpoases` and `qrqp` in addition to `ipopt` [safe_control_gym/controllers/mpc/linear_mpc.py:105-108]().
*   **LQR Integration**: Can optionally use the solution to the Discrete Algebraic Riccati Equation (DARE) for the terminal cost matrix $P$ and ancillary gain [safe_control_gym/controllers/mpc/linear_mpc.py:87-91]().
*   **Soft Constraints**: Implements slack variables for state and input constraints to prevent infeasibility, penalized by `soft_penalty` in the cost function [safe_control_gym/controllers/mpc/linear_mpc.py:144-159]().

Sources: `[safe_control_gym/controllers/mpc/linear_mpc.py:21-65]()`, `[safe_control_gym/controllers/mpc/linear_mpc.py:121-137]()`.

---

## Gaussian Process MPC (GP-MPC)
`GPMPC` implements a "cautious" MPC approach where a Gaussian Process (GP) models the residual dynamics (error between the nominal model and the real system) [safe_control_gym/controllers/mpc/gp_mpc.py:41-42]().

### Key Features
*   **Sparse GP (FITC)**: Uses the Fully Independent Training Conditional (FITC) approximation to handle large datasets by using "inducing points" [safe_control_gym/controllers/mpc/gp_mpc.py:10-16]().
*   **Mean Equivalence Rollouts**: Propagates the GP mean through the horizon for efficiency [safe_control_gym/controllers/mpc/gp_mpc.py:9-9]().
*   **Constraint Tightening**: Tightens constraints based on the GP's predicted uncertainty to ensure probabilistic safety [safe_control_gym/controllers/mpc/gp_mpc.py:98-98]().
*   **Online Learning**: Can update the GP model using data collected during the run [safe_control_gym/controllers/mpc/gp_mpc.py:107-107]().

### GP-MPC Data Flow
The controller uses a `GaussianProcessCollection` to manage independent GPs for each state dimension [safe_control_gym/controllers/mpc/gp_utils.py:202-202]().

```mermaid
graph LR
    subgraph "Data_Collection"
        A["env.step()"] --> B["(x, u, x_next)"]
        B --> C["Residual: x_next - f_nominal(x, u)"]
    end
    
    subgraph "Learning"
        C --> D["GP.learn()"]
        D --> E["Update Hyperparameters"]
    end
    
    subgraph "Control"
        E --> F["GP.predict()"]
        F --> G["Mean Equivalence Rollout"]
        F --> H["Uncertainty Propagation"]
        G & H --> I["MPC Optimization"]
    end
```
Sources: `[safe_control_gym/controllers/mpc/gp_mpc.py:41-111]()`, `[safe_control_gym/controllers/mpc/gp_utils.py:202-230]()`.

---

## acados MPC
`MPC_ACADOS` interfaces with the `acados` software package for high-performance MPC using the Real-Time Iteration (RTI) scheme and C code generation.

*   **RTI Scheme**: Uses a single SQP iteration per time step to minimize computational delay [safe_control_gym/controllers/mpc/mpc_acados.py:41-41]().
*   **Code Generation**: Automatically generates and compiles C code for the specific dynamics and constraints [safe_control_gym/controllers/mpc/mpc_acados.py:173-173]().
*   **Solver**: Utilizes `HPIPM` for solving the underlying Quadratic Programs (QP) [safe_control_gym/controllers/mpc/mpc_acados.py:165-165]().

### Model Integration
The controller translates the `SymbolicModel` into an `AcadosModel` by mapping CasADi symbols to acados variables [safe_control_gym/controllers/mpc/mpc_acados.py:70-89]().

Sources: `[safe_control_gym/controllers/mpc/mpc_acados.py:13-55]()`, `[safe_control_gym/controllers/mpc/mpc_acados.py:91-174]()`.

---

## Configuration and Parameters

MPC controllers are configured via YAML files (e.g., `mpc.yaml`, `gp_mpc.yaml`). Key parameters include:

| Parameter | Description | Code Reference |
| :--- | :--- | :--- |
| `horizon` | Prediction steps $T$. | [safe_control_gym/controllers/mpc/mpc.py:22-22]() |
| `q_mpc` / `r_mpc` | Diagonals for cost matrices $Q$ and $R$. | [safe_control_gym/controllers/mpc/mpc.py:23-24]() |
| `solver` | Solver backend (e.g., `ipopt`, `qpoases`). | [safe_control_gym/controllers/mpc/mpc.py:30-30]() |
| `soft_constraints` | Enable slack-based constraints. | [safe_control_gym/controllers/mpc/mpc.py:26-26]() |
| `warmstart` | Initialize solver with previous solution. | [safe_control_gym/controllers/mpc/mpc.py:25-25]() |

Sources: `[safe_control_gym/controllers/mpc/mpc.yaml:1-10]()`, `[safe_control_gym/controllers/mpc/linear_mpc.yaml:1-9]()`.

---

# Page: Reinforcement Learning Controllers

# Reinforcement Learning Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_cartpole_stab.pt](examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_cartpole_stab.pt)
- [examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_cartpole_track.pt](examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_cartpole_track.pt)
- [examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_quadrotor_2D_stab.pt](examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_quadrotor_2D_stab.pt)
- [examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_quadrotor_2D_track.pt](examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_quadrotor_2D_track.pt)
- [safe_control_gym/controllers/base_controller.py](safe_control_gym/controllers/base_controller.py)
- [safe_control_gym/controllers/ddpg/__init__.py](safe_control_gym/controllers/ddpg/__init__.py)
- [safe_control_gym/controllers/ddpg/ddpg.py](safe_control_gym/controllers/ddpg/ddpg.py)
- [safe_control_gym/controllers/ddpg/ddpg.yaml](safe_control_gym/controllers/ddpg/ddpg.yaml)
- [safe_control_gym/controllers/ddpg/ddpg_utils.py](safe_control_gym/controllers/ddpg/ddpg_utils.py)
- [safe_control_gym/controllers/ppo/ppo.py](safe_control_gym/controllers/ppo/ppo.py)
- [safe_control_gym/controllers/ppo/ppo.yaml](safe_control_gym/controllers/ppo/ppo.yaml)
- [safe_control_gym/controllers/ppo/ppo_utils.py](safe_control_gym/controllers/ppo/ppo_utils.py)
- [safe_control_gym/controllers/rarl/rap.py](safe_control_gym/controllers/rarl/rap.py)
- [safe_control_gym/controllers/rarl/rarl.py](safe_control_gym/controllers/rarl/rarl.py)
- [safe_control_gym/controllers/sac/sac.py](safe_control_gym/controllers/sac/sac.py)
- [safe_control_gym/controllers/sac/sac.yaml](safe_control_gym/controllers/sac/sac.yaml)
- [safe_control_gym/controllers/sac/sac_utils.py](safe_control_gym/controllers/sac/sac_utils.py)
- [safe_control_gym/controllers/safe_explorer/safe_explorer_utils.py](safe_control_gym/controllers/safe_explorer/safe_explorer_utils.py)
- [safe_control_gym/controllers/safe_explorer/safe_ppo.py](safe_control_gym/controllers/safe_explorer/safe_ppo.py)
- [safe_control_gym/controllers/safe_explorer/safe_ppo_utils.py](safe_control_gym/controllers/safe_explorer/safe_ppo_utils.py)
- [safe_control_gym/experiments/train_rl_controller.py](safe_control_gym/experiments/train_rl_controller.py)
- [safe_control_gym/math_and_models/normalization.py](safe_control_gym/math_and_models/normalization.py)
- [safe_control_gym/math_and_models/schedule.py](safe_control_gym/math_and_models/schedule.py)

</details>



The `safe-control-gym` repository provides a comprehensive suite of Reinforcement Learning (RL) controllers, ranging from standard on-policy and off-policy algorithms to advanced robust adversarial methods and safety-constrained explorers. All RL controllers inherit from `BaseController` [safe_control_gym/controllers/base_controller.py:8-197]() and integrate with the environment's symbolic models and safety constraints.

## Architecture Overview

RL controllers in this library are designed for high-performance training using vectorized environments and include robust logging and checkpointing mechanisms.

### Entity Mapping: RL Components
The following diagram maps the conceptual RL components to their specific class implementations within the codebase.

```mermaid
graph TD
    subgraph "Logic & Optimization"
        PPO["PPO (Class)"] --> PPOAgent["PPOAgent"]
        SAC["SAC (Class)"] --> SACAgent["SACAgent"]
        DDPG["DDPG (Class)"] --> DDPGAgent["DDPGAgent"]
    end

    subgraph "Data Storage"
        PPOAgent --> PPOBuffer["PPOBuffer"]
        SACAgent --> SACBuffer["SACBuffer"]
        DDPGAgent --> DDPGBuffer["DDPGBuffer"]
        SafeExplorerPPO --> ConstraintBuffer["ConstraintBuffer"]
    end

    subgraph "Models"
        PPOAgent --> MLPActorCritic["MLPActorCritic"]
        SACAgent --> MLPActorCritic_SAC["MLPActorCritic (SAC)"]
        DDPGAgent --> MLPActorCritic_DDPG["MLPActorCritic (DDPG)"]
    end

    subgraph "Environment Interaction"
        PPO -- "uses" --> make_vec_envs["make_vec_envs"]
        PPO -- "wraps" --> VecRecordEpisodeStatistics["VecRecordEpisodeStatistics"]
    end
```
**Sources:** [safe_control_gym/controllers/ppo/ppo.py:32-68](), [safe_control_gym/controllers/sac/sac.py:34-72](), [safe_control_gym/controllers/ddpg/ddpg.py:28-66](), [safe_control_gym/controllers/safe_explorer/safe_explorer_utils.py:178-215]()

---

## On-Policy RL: PPO
Proximal Policy Optimization (PPO) is the primary on-policy algorithm, implemented in `PPO` [safe_control_gym/controllers/ppo/ppo.py:32-162]().

### Key Features
*   **Vectorized Environments**: Uses `make_vec_envs` to parallelize data collection across multiple workers [safe_control_gym/controllers/ppo/ppo.py:48-49]().
*   **Generalized Advantage Estimation (GAE)**: Implemented via `compute_returns_and_advantages` to balance bias and variance in policy gradients [safe_control_gym/controllers/ppo/ppo.py:22]().
*   **Normalization**: Supports `MeanStdNormalizer` for observations and `RewardStdNormalizer` for rewards to stabilize training [safe_control_gym/controllers/ppo/ppo.py:71-76]().
*   **Clipped Value Function**: Optionally clips the value function update to prevent large oscillations [safe_control_gym/controllers/ppo/ppo_utils.py:104-108]().

**Sources:** [safe_control_gym/controllers/ppo/ppo.py](), [safe_control_gym/controllers/ppo/ppo_utils.py]()

---

## Off-Policy RL: SAC and DDPG
Off-policy algorithms utilize a replay buffer to reuse past experiences, improving sample efficiency.

### Soft Actor-Critic (SAC)
`SAC` implements a maximum entropy RL framework [safe_control_gym/controllers/sac/sac.py:34-158]().
*   **Entropy Tuning**: Automatically adjusts the temperature parameter $\alpha$ to match a `target_entropy` [safe_control_gym/controllers/sac/sac_utils.py:51-58]().
*   **Double Q-Learning**: Uses two Q-networks (`q1`, `q2`) to mitigate overestimation bias [safe_control_gym/controllers/sac/sac_utils.py:114-116]().
*   **Soft Updates**: Gradually updates target networks using the `tau` parameter [safe_control_gym/controllers/sac/sac_utils.py:165]().

### Deep Deterministic Policy Gradient (DDPG)
`DDPG` is provided for continuous action spaces [safe_control_gym/controllers/ddpg/ddpg.py:28-164]().
*   **Action Noise**: Supports exploration through random processes like Ornstein-Uhlenbeck via `make_action_noise_process` [safe_control_gym/controllers/ddpg/ddpg.py:49-51]().
*   **Replay Buffer**: Uses `DDPGBuffer` (inheriting from `SACBuffer`) to store transitions [safe_control_gym/controllers/ddpg/ddpg_utils.py:182-215]().

**Sources:** [safe_control_gym/controllers/sac/sac.py](), [safe_control_gym/controllers/sac/sac_utils.py](), [safe_control_gym/controllers/ddpg/ddpg.py](), [safe_control_gym/controllers/ddpg/ddpg_utils.py]()

---

## Adversarial RL: RARL and RAP
These controllers model the environment as a zero-sum game between a **Protagonist** (trying to complete the task) and an **Adversary** (trying to destabilize the system).

### Robust Adversarial RL (RARL)
`RARL` uses a single adversary [safe_control_gym/controllers/rarl/rarl.py:29-161]().
*   **Zero-Sum Training**: The adversary receives the negative of the protagonist's reward [safe_control_gym/controllers/rarl/rarl.py:1-9]().
*   **Adversary Control**: Uses `env.set_adversary_control` to inject adversarial forces into the simulation.

### Adversarial Populations (RAP)
`RAP` extends RARL by maintaining a population of adversaries [safe_control_gym/controllers/rarl/rap.py:30-158]().
*   **Population Management**: Instantiates `num_adversaries` PPO agents [safe_control_gym/controllers/rarl/rap.py:75]().
*   **Robustness**: Training against a diverse set of adversaries improves the protagonist's generalization to different disturbances.

**Sources:** [safe_control_gym/controllers/rarl/rarl.py](), [safe_control_gym/controllers/rarl/rap.py]()

---

## Safe RL: SafeExplorerPPO
`SafeExplorerPPO` implements a two-stage safety framework based on the "Safety Layer" concept [safe_control_gym/controllers/safe_explorer/safe_ppo.py:23-150]().

### Training Lifecycle
1.  **Pre-training Stage**: The controller populates a `ConstraintBuffer` to learn the constraint dynamics [safe_control_gym/controllers/safe_explorer/safe_ppo.py:93-94]().
2.  **Safety Layer Learning**: Learns a linear model of constraints $c(s, a)$ via the `SafetyLayer` class [safe_control_gym/controllers/safe_explorer/safe_explorer_utils.py:15-118]().
3.  **Action Projection**: During RL training, the `get_safe_action` method projects the agent's proposed action onto the safe set using a closed-form QP solution [safe_control_gym/controllers/safe_explorer/safe_explorer_utils.py:120-175]().

```mermaid
sequenceDiagram
    participant A as SafePPOAgent
    participant SL as SafetyLayer
    participant E as Environment

    A->>SL: Propose Action (act)
    SL->>SL: Compute Multipliers (relu(numer/denomin))
    SL->>SL: Solve Projection (act - correction)
    SL-->>A: Safe Action
    A->>E: step(Safe Action)
    E-->>A: obs, reward, constraint_values
    A->>SL: Update Constraint Models
```
**Sources:** [safe_control_gym/controllers/safe_explorer/safe_explorer_utils.py:120-175](), [safe_control_gym/controllers/safe_explorer/safe_ppo.py:58-71]()

---

## Common Infrastructure

### Checkpointing and Logging
All RL controllers use a standardized saving/loading mechanism:
*   **Save**: Serializes the `agent` state (networks/optimizers), normalizers, and experiment state (total steps, random seeds) to `model_latest.pt` [safe_control_gym/controllers/ppo/ppo.py:112-131]().
*   **Load**: Restores all components and resumes training from the exact `total_steps` [safe_control_gym/controllers/ppo/ppo.py:133-149]().
*   **TensorBoard**: Integrated via `ExperimentLogger` to track losses, rewards, and constraint violations [safe_control_gym/controllers/ppo/ppo.py:78-85]().

### Hyperparameter Scheduling
The library provides `LinearSchedule` and `ConstantSchedule` [safe_control_gym/math_and_models/schedule.py:8-45]() which can be used to decay parameters like learning rates or exploration noise over time.

**Sources:** [safe_control_gym/controllers/base_controller.py:110-128](), [safe_control_gym/math_and_models/schedule.py]()

---

# Page: Safety Filters

# Safety Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_control_gym/envs/benchmark_env.py](safe_control_gym/envs/benchmark_env.py)
- [safe_control_gym/experiments/base_experiment.py](safe_control_gym/experiments/base_experiment.py)
- [safe_control_gym/safety_filters/base_safety_filter.py](safe_control_gym/safety_filters/base_safety_filter.py)
- [safe_control_gym/safety_filters/cbf/cbf.py](safe_control_gym/safety_filters/cbf/cbf.py)
- [safe_control_gym/safety_filters/cbf/cbf_nn.py](safe_control_gym/safety_filters/cbf/cbf_nn.py)
- [safe_control_gym/safety_filters/cbf/cbf_utils.py](safe_control_gym/safety_filters/cbf/cbf_utils.py)
- [safe_control_gym/safety_filters/mpsc/linear_mpsc.py](safe_control_gym/safety_filters/mpsc/linear_mpsc.py)
- [safe_control_gym/safety_filters/mpsc/mpsc.py](safe_control_gym/safety_filters/mpsc/mpsc.py)
- [safe_control_gym/safety_filters/mpsc/mpsc_cost_function/abstract_cost.py](safe_control_gym/safety_filters/mpsc/mpsc_cost_function/abstract_cost.py)
- [safe_control_gym/safety_filters/mpsc/mpsc_cost_function/one_step_cost.py](safe_control_gym/safety_filters/mpsc/mpsc_cost_function/one_step_cost.py)
- [safe_control_gym/safety_filters/mpsc/mpsc_utils.py](safe_control_gym/safety_filters/mpsc/mpsc_utils.py)

</details>



Safety filters act as a modular protection layer that intercepts control actions from an uncertified controller (e.g., a Reinforcement Learning agent or a PID controller) and modifies them only when necessary to ensure the system remains within a defined safe set. This architecture allows for the use of high-performance but potentially unsafe learning-based controllers while maintaining formal safety guarantees.

### The Safety Filtering Flow

The safety filter is integrated into the simulation loop via the `BaseExperiment` class. Instead of applying the controller's action directly to the environment, the experiment passes the action through the filter's `certify_action` method.

#### Action Certification Sequence
The following diagram illustrates how `BaseExperiment` coordinates the interaction between the `BaseController`, `BaseSafetyFilter`, and the `BenchmarkEnv`.

**Diagram: Controller-Filter-Environment Interaction**
```mermaid
sequenceDiagram
    participant E as BaseExperiment
    participant C as BaseController
    participant F as BaseSafetyFilter
    participant Env as BenchmarkEnv

    E->>C: select_action(obs, info)
    C-->>E: uncertified_action
    E->>F: certify_action(obs, uncertified_action, info)
    Note over F: Solve Safety Optimization (QP/MPC)
    F-->>E: certified_action, success
    E->>Env: step(certified_action)
    Env-->>E: obs, reward, done, info
```
**Sources:**
* `BaseExperiment` action selection loop: [safe_control_gym/experiments/base_experiment.py:123-127]()
* `BaseSafetyFilter` interface: [safe_control_gym/safety_filters/base_safety_filter.py:8-32]()
* `certify_action` call site: [safe_control_gym/experiments/base_experiment.py:194-200]()

---

### BaseSafetyFilter Interface

All safety filters inherit from `BaseSafetyFilter`, which itself extends `BaseController`. While they share lifecycle methods like `learn()` and `reset()`, safety filters specifically implement `certify_action` to provide the filtering logic.

| Method | Role |
|:---|:---|
| `certify_action(obs, u_uncertified)` | Primary entry point. Takes a proposed action and returns a safe version. |
| `learn()` | Used for data-driven filters to estimate model residuals or compute invariant sets. |
| `solve_optimization(...)` | Internal method (implementation-specific) to solve the underlying QP or MPC. |

**Note:** Safety filters explicitly disable `select_action` to prevent them from being used as standalone controllers without a primary input [safe_control_gym/safety_filters/base_safety_filter.py:30-31]().

**Sources:**
* `BaseSafetyFilter` definition: [safe_control_gym/safety_filters/base_safety_filter.py:8-32]()

---

### Implementation Types

The framework provides two primary families of safety filters: Model Predictive Safety Certification (MPSC) and Control Barrier Functions (CBF).

#### 1. Model Predictive Safety Certification (MPSC)
MPSC uses a Tube-MPC based approach. It maintains a nominal trajectory that is guaranteed to be safe and stay within a Robust Positively Invariant (RPI) set. If the uncertified action would lead the system out of the safe region, the MPSC replaces it with a corrective action derived from its internal optimization problem.

*   **LINEAR_MPSC**: Uses a linearized model and computes the RPI set via Linear Matrix Inequalities (LMIs) using the MOSEK solver. It tightens constraints using the Pontryagin difference to account for model mismatch.
*   **Key Features**: Recursive feasibility, support for both stabilization and trajectory tracking tasks.

For details, see [Model Predictive Safety Certification (MPSC)](#4.1).

**Sources:**
* `MPSC` Base Class: [safe_control_gym/safety_filters/mpsc/mpsc.py:23-37]()
* `LINEAR_MPSC` Implementation: [safe_control_gym/safety_filters/mpsc/linear_mpsc.py:27-45]()

#### 2. Control Barrier Functions (CBF)
CBF-based filters solve a Quadratic Program (QP) at every timestep. The objective is to find a certified action that is as close as possible to the uncertified action while satisfying the CBF Lie derivative condition, which ensures the system stays within a safe superlevel set.

*   **CBF**: Standard implementation using symbolic Lie derivatives and `qpoases` as the QP solver.
*   **CBF_NN**: A residual-learning version that uses a Neural Network (`MLP`) to estimate the error in the Lie derivative caused by model mismatch, updating the safety certificate online.

For details, see [Control Barrier Functions (CBF)](#4.2).

**Sources:**
* `CBF` Class: [safe_control_gym/safety_filters/cbf/cbf.py:16-37]()
* `CBF_NN` Class: [safe_control_gym/safety_filters/cbf/cbf_nn.py:19-58]()

---

### Code Entity Mapping

The following diagram maps the conceptual safety filter components to their specific class implementations and utility modules within the codebase.

**Diagram: Safety Filter Class Hierarchy and Utilities**
```mermaid
classDiagram
    class BaseController {
        <<interface>>
        +learn()
        +reset()
    }
    class BaseSafetyFilter {
        <<interface>>
        +certify_action()
    }
    class MPSC {
        +solve_optimization()
        +set_dynamics()
    }
    class CBF {
        +setup_optimizer()
        +get_lie_derivative()
    }
    
    BaseController <|-- BaseSafetyFilter
    BaseSafetyFilter <|-- MPSC
    BaseSafetyFilter <|-- CBF
    MPSC <|-- LINEAR_MPSC
    CBF <|-- CBF_NN

    class MPSC_Utils {
        +compute_RPI_set()
        +pontryagin_difference_AABB()
    }
    class CBF_Utils {
        +cbf_cartpole()
        +CBFBuffer
    }

    MPSC ..> MPSC_Utils : uses
    CBF ..> CBF_Utils : uses
```

**Sources:**
* `BaseSafetyFilter`: [safe_control_gym/safety_filters/base_safety_filter.py:8-9]()
* `MPSC` Utilities: [safe_control_gym/safety_filters/mpsc/mpsc_utils.py:1-20]()
* `CBF` Utilities: [safe_control_gym/safety_filters/cbf/cbf_utils.py:1-8]()

---

# Page: Model Predictive Safety Certification (MPSC)

# Model Predictive Safety Certification (MPSC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cbf/cbf_experiment.py](examples/cbf/cbf_experiment.py)
- [examples/mpsc/config_overrides/cartpole/cartpole_stab.yaml](examples/mpsc/config_overrides/cartpole/cartpole_stab.yaml)
- [examples/mpsc/config_overrides/cartpole/cartpole_track.yaml](examples/mpsc/config_overrides/cartpole/cartpole_track.yaml)
- [examples/mpsc/config_overrides/quadrotor_2D/quadrotor_2D_stab.yaml](examples/mpsc/config_overrides/quadrotor_2D/quadrotor_2D_stab.yaml)
- [examples/mpsc/config_overrides/quadrotor_2D/quadrotor_2D_track.yaml](examples/mpsc/config_overrides/quadrotor_2D/quadrotor_2D_track.yaml)
- [examples/mpsc/config_overrides/quadrotor_3D/quadrotor_3D_stab.yaml](examples/mpsc/config_overrides/quadrotor_3D/quadrotor_3D_stab.yaml)
- [examples/mpsc/mpsc_experiment.py](examples/mpsc/mpsc_experiment.py)
- [examples/no_controller/verbose_api.py](examples/no_controller/verbose_api.py)
- [examples/pid/pid_experiment.py](examples/pid/pid_experiment.py)
- [safe_control_gym/safety_filters/base_safety_filter.py](safe_control_gym/safety_filters/base_safety_filter.py)
- [safe_control_gym/safety_filters/mpsc/linear_mpsc.py](safe_control_gym/safety_filters/mpsc/linear_mpsc.py)
- [safe_control_gym/safety_filters/mpsc/mpsc.py](safe_control_gym/safety_filters/mpsc/mpsc.py)
- [safe_control_gym/safety_filters/mpsc/mpsc.yaml](safe_control_gym/safety_filters/mpsc/mpsc.yaml)
- [safe_control_gym/safety_filters/mpsc/mpsc_utils.py](safe_control_gym/safety_filters/mpsc/mpsc_utils.py)

</details>



Model Predictive Safety Certification (MPSC) acts as a safety filter that intercepts uncertified control inputs (e.g., from a Reinforcement Learning agent) and modifies them only when necessary to ensure the system remains within a defined safe state space [safe_control_gym/safety_filters/mpsc/mpsc.py:1-9](). The implementation in `safe-control-gym` is based on the Linear MPSC framework using Tube MPC principles to provide recursive feasibility and safety guarantees [safe_control_gym/safety_filters/mpsc/mpsc.py:7-9]().

### Architecture and Data Flow

The MPSC framework is implemented through a class hierarchy starting from `BaseSafetyFilter` [safe_control_gym/safety_filters/base_safety_filter.py:8-29](). The core logic resides in `MPSC` (abstract base) and `LINEAR_MPSC` (concrete implementation) [safe_control_gym/safety_filters/mpsc/linear_mpsc.py:27]().

#### System Entity Map
The following diagram maps the mathematical components of the MPSC framework to their corresponding code entities.

**MPSC Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Math Space"
        RPI["Robust Positively Invariant (RPI) Set"]
        TubeMPC["Tube MPC / Constraint Tightening"]
        Nominal["Nominal Dynamics (Linearized)"]
        Residual["Error Residuals (w = x_next - x_nominal)"]
    end

    subgraph "Code Entity Space (safe_control_gym)"
        LINEAR_MPSC["LINEAR_MPSC Class"]
        compute_RPI["compute_RPI_set()"]
        tighten["tighten_state_and_input_constraints()"]
        dynamics["set_dynamics()"]
        learn_func["learn() lifecycle"]
    end

    RPI --> compute_RPI
    TubeMPC --> tighten
    Nominal --> dynamics
    Residual --> learn_func
    LINEAR_MPSC --> compute_RPI
    LINEAR_MPSC --> dynamics
```
*Sources: [safe_control_gym/safety_filters/mpsc/mpsc.py:23-27](), [safe_control_gym/safety_filters/mpsc/linear_mpsc.py:73-142](), [safe_control_gym/safety_filters/mpsc/mpsc_utils.py:21-40]()*

### Implementation Details

#### 1. Residual Estimation and RPI Computation
The `learn()` method is responsible for characterizing the model mismatch between the true system and the linear nominal model [safe_control_gym/safety_filters/mpsc/linear_mpsc.py:109-142]().
*   **Data Collection**: It samples $N$ transitions from the environment to compute error residuals $w = x_{next} - f_{linear}(x, u)$ [safe_control_gym/safety_filters/mpsc/linear_mpsc.py:121-131]().
*   **LMI Optimization**: It uses `compute_RPI_set()` to solve a Convex Optimization problem (via CVXPY and MOSEK) to find an ellipsoidal RPI set $P$ defined by $x^T P x \leq 1$ [safe_control_gym/safety_filters/mpsc/mpsc_utils.py:21-61]().
*   **Constraint Tightening**: The state and input constraints are tightened by the Pontryagin difference of the original constraints and the RPI set [safe_control_gym/safety_filters/mpsc/linear_mpsc.py:135]().

#### 2. Optimization Problem Structure
The certification process involves solving a CasADi-based optimization problem in `solve_optimization()` [safe_control_gym/safety_filters/mpsc/mpsc.py:111-169]().

| Variable | Description | Code Symbol |
| :--- | :--- | :--- |
| **State Variable** | Nominal state trajectory over horizon | `z_var` [safe_control_gym/safety_filters/mpsc/mpsc.py:130]() |
| **Input Variable** | Nominal control inputs over horizon | `v_var` [safe_control_gym/safety_filters/mpsc/mpsc.py:131]() |
| **Certified Action** | The actual action $u = v_0 + K(x - z_0)$ | `next_u` [safe_control_gym/safety_filters/mpsc/mpsc.py:132]() |
| **Uncertified Input**| Proposed action from the learning controller | `u_L` [safe_control_gym/safety_filters/mpsc/mpsc.py:133]() |

The cost function (typically `ONE_STEP_COST`) minimizes the squared difference between the uncertified input and the nominal input $v_0$ [safe_control_gym/safety_filters/mpsc/mpsc_cost_function/one_step_cost.py]().

#### 3. Certification Lifecycle
The certification happens within `certify_action()`, which follows Algorithm 1 from Wabsersich 2019 [safe_control_gym/safety_filters/mpsc/mpsc.py:176-181]().

**MPSC Certification Flow**
```mermaid
sequenceDiagram
    participant E as BaseExperiment
    participant SF as LINEAR_MPSC
    participant OPT as CasADi Optimizer
    participant BC as LQR Backup

    E->>SF: certify_action(obs, uncertified_u)
    SF->>SF: before_optimization(obs)
    SF->>OPT: solve_optimization(obs, uncertified_u)
    alt Feasible
        OPT-->>SF: Return certified_u (v_0)
        SF-->>E: Return certified_u, success=True
    else Infeasible
        SF->>BC: Get fallback control (LQR)
        BC-->>SF: Return backup_u
        SF-->>E: Return backup_u, success=False
    end
```
*Sources: [safe_control_gym/safety_filters/mpsc/mpsc.py:111-181](), [safe_control_gym/experiments/base_experiment.py:65-95]()*

### Key Classes and Functions

*   **`LINEAR_MPSC`**: Implements linear dynamics linearization via `discretize_linear_system` and manages the RPI-based tightening [safe_control_gym/safety_filters/mpsc/linear_mpsc.py:27-82]().
*   **`compute_RPI_set`**: Uses the S-procedure and Log-Determinant maximization to find the smallest RPI ellipsoid [safe_control_gym/safety_filters/mpsc/mpsc_utils.py:21-61]().
*   **`pontryagin_difference_AABB`**: Computes the tightened constraint sets for the nominal trajectory [safe_control_gym/safety_filters/mpsc/mpsc_utils.py:83-121]().
*   **`lqr_gain`**: A fallback controller gain computed via `compute_lqr_gain` to ensure recursive feasibility [safe_control_gym/safety_filters/mpsc/mpsc.py:79]().

### Configuration
MPSC parameters are defined in `mpsc.yaml`, including the horizon, integration algorithm (e.g., `rk4`), and the `tau` parameter for RPI calculation [safe_control_gym/safety_filters/mpsc/mpsc.yaml:1-28]().

### Recursive Feasibility Guarantees
The MPSC filter ensures safety by maintaining a "safety pipe." If the optimization problem becomes infeasible due to unexpected disturbances, the system falls back to a pre-computed LQR backup controller derived from the nominal model [safe_control_gym/safety_filters/mpsc/mpsc.py:79](). The terminal set constraint (if `use_terminal_set` is True) ensures that the nominal trajectory always ends in a region where the system can be stabilized indefinitely [safe_control_gym/safety_filters/mpsc/linear_mpsc.py:143-160]().

Sources:
* [safe_control_gym/safety_filters/mpsc/mpsc.py:1-181]()
* [safe_control_gym/safety_filters/mpsc/linear_mpsc.py:1-160]()
* [safe_control_gym/safety_filters/mpsc/mpsc_utils.py:1-145]()
* [safe_control_gym/safety_filters/base_safety_filter.py:1-32]()
* [examples/mpsc/mpsc_experiment.py:69-98]()

---

# Page: Control Barrier Functions (CBF)

# Control Barrier Functions (CBF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cbf/config_overrides/ppo_config.yaml](examples/cbf/config_overrides/ppo_config.yaml)
- [examples/mpsc/config_overrides/cartpole/ppo_cartpole.yaml](examples/mpsc/config_overrides/cartpole/ppo_cartpole.yaml)
- [examples/mpsc/config_overrides/quadrotor_2D/ppo_quadrotor_2D.yaml](examples/mpsc/config_overrides/quadrotor_2D/ppo_quadrotor_2D.yaml)
- [safe_control_gym/safety_filters/cbf/cbf.py](safe_control_gym/safety_filters/cbf/cbf.py)
- [safe_control_gym/safety_filters/cbf/cbf.yaml](safe_control_gym/safety_filters/cbf/cbf.yaml)
- [safe_control_gym/safety_filters/cbf/cbf_nn.py](safe_control_gym/safety_filters/cbf/cbf_nn.py)
- [safe_control_gym/safety_filters/cbf/cbf_nn.yaml](safe_control_gym/safety_filters/cbf/cbf_nn.yaml)
- [safe_control_gym/safety_filters/cbf/cbf_utils.py](safe_control_gym/safety_filters/cbf/cbf_utils.py)
- [safe_control_gym/safety_filters/mpsc/mpsc_cost_function/abstract_cost.py](safe_control_gym/safety_filters/mpsc/mpsc_cost_function/abstract_cost.py)
- [safe_control_gym/safety_filters/mpsc/mpsc_cost_function/one_step_cost.py](safe_control_gym/safety_filters/mpsc/mpsc_cost_function/one_step_cost.py)

</details>



Control Barrier Functions (CBF) serve as a safety filter that maps an uncertified control action to a certified safe action by solving a Quadratic Program (QP). This implementation ensures that the system state remains within a safe superlevel set defined by the barrier function $h(x) \geq 0$.

## Overview of CBF Safety Filtering

The `CBF` class implements a safety filter based on the Lie derivative of a candidate barrier function with respect to the system dynamics [safe_control_gym/safety_filters/cbf/cbf.py:16-17](). The filter ensures that the change in the barrier function satisfies the condition $\dot{h}(x, u) \geq -\alpha(h(x))$, where $\alpha$ is a class-$\mathcal{K}$ function (implemented here as a linear function with a configurable `slope`) [safe_control_gym/safety_filters/cbf/cbf.py:21-42]().

### Safety Set Definition
For the CartPole environment, the safety set is defined as an ellipsoidal superlevel set based on state limits [safe_control_gym/safety_filters/cbf/cbf.py:68-70](). The barrier function $h(x)$ is constructed such that the interior of the ellipsoid represents the safe region [safe_control_gym/safety_filters/cbf/cbf_utils.py:9-29]().

### Optimization Formulation
The filter solves the following QP at each timestep:
1.  **Objective**: Minimize the squared difference between the uncertified action $u_{raw}$ and the certified action $u$, plus a penalty on the slack variable $\delta$ if soft constraints are enabled [safe_control_gym/safety_filters/cbf/cbf.py:127-138]().
2.  **CBF Constraint**: $-L_f h(x) - L_g h(x)u \leq \alpha(h(x)) + \delta$ [safe_control_gym/safety_filters/cbf/cbf.py:141]().
3.  **Actuator Constraints**: Ensures $u$ stays within valid physical bounds [safe_control_gym/safety_filters/cbf/cbf.py:144-145]().

### Logic Flow: CBF Certification
The following diagram illustrates how the `CBF` class processes actions and interacts with the symbolic model.

```mermaid
graph TD
    subgraph "CBF::certify_action"
        A["BaseController Output (u_uncertified)"] --> B["solve_optimization(current_state, u_uncertified)"]
        B --> C{"QP Solver (qpoases)"}
        C -->|Feasible| D["u_certified"]
        C -->|Infeasible| E["Fallback / Slack applied"]
    end

    subgraph "Symbolic Interface"
        F["SymbolicModel::x_dot"] --> G["get_lie_derivative()"]
        G --> H["cs.Function('LfV')"]
    end

    H --> C
    B --> F
```
Sources: [safe_control_gym/safety_filters/cbf/cbf.py:85-94](), [safe_control_gym/safety_filters/cbf/cbf.py:164-184](), [safe_control_gym/safety_filters/cbf/cbf.py:153]()

---

## CBF_NN: Learning Residual Dynamics

The `CBF_NN` class extends the standard CBF by learning a residual term for the Lie derivative. This is useful when the nominal model used for the safety filter is inaccurate [safe_control_gym/safety_filters/cbf/cbf_nn.py:19-20]().

### Residual Learning Pipeline
1.  **Data Collection**: Transitions $(x, u, x_{next})$ are stored in a `CBFBuffer` [safe_control_gym/safety_filters/cbf/cbf_nn.py:77-79]().
2.  **Numerical Differentiation**: The true $\dot{h}$ is approximated using finite differences between $h(x_{next})$ and $h(x)$ [safe_control_gym/safety_filters/cbf/cbf_nn.py:257-260]().
3.  **MLP Training**: A Multi-Layer Perceptron (MLP) is trained to predict the residual $\dot{h}_{true} - \dot{h}_{nominal}$ [safe_control_gym/safety_filters/cbf/cbf_nn.py:72-73]().
4.  **Input Blending**: The learned residual is incorporated into the QP as a linear approximation $a^T u + b$ [safe_control_gym/safety_filters/cbf/cbf_nn.py:104]().

### CBF_NN Components and Data Flow

```mermaid
graph LR
    subgraph "Learning Components"
        CB["CBFBuffer"] -- "Samples" --> MLP["MLP (Residual Model)"]
        MLP -- "Gradients" --> OPT["torch.optim.Adam"]
    end

    subgraph "Inference / Certification"
        MLP -- "Predict (a, b)" --> QP["QP Optimizer (qpoases)"]
        State["Current State"] --> QP
        Action["Uncertified Action"] --> QP
        QP -- "Certified Action" --> Env["BenchmarkEnv"]
    end

    Env -- "(x, u, x_next)" --> CB
```
Sources: [safe_control_gym/safety_filters/cbf/cbf_nn.py:72-75](), [safe_control_gym/safety_filters/cbf/cbf_nn.py:138-147](), [safe_control_gym/safety_filters/cbf/cbf_nn.py:246-270]()

---

## Implementation Details

### CBFBuffer
The `CBFBuffer` is a specialized replay buffer for safety filter training. It stores state, action, and barrier derivative information [safe_control_gym/safety_filters/cbf/cbf_utils.py:64-72]().
*   **Keys**: `state`, `act`, `barrier_dot` (nominal), and `barrier_dot_approx` (true/measured) [safe_control_gym/safety_filters/cbf/cbf_utils.py:105-118]().
*   **Management**: Implements a circular buffer logic using a `pos` pointer and `max_size` [safe_control_gym/safety_filters/cbf/cbf_utils.py:180-195]().

### Soft Constraints and Slack
To prevent infeasibility in the QP solver, the CBF constraint can be "softened" using a slack variable $\delta$ [safe_control_gym/safety_filters/cbf/cbf.py:126-134]().
*   The objective function becomes: $\min_{u, \delta} \frac{1}{2} \|u - u_{raw}\|^2 + \lambda \delta^2$ [safe_control_gym/safety_filters/cbf/cbf.py:128]().
*   `slack_weight` ($\lambda$) controls the trade-off between safety and following the original control command [safe_control_gym/safety_filters/cbf/cbf.py:44]().

### CartPole Implementation
The CBF implementation currently supports the `cartpole` system [safe_control_gym/safety_filters/cbf/cbf.py:68-72](). It uses an ellipsoidal barrier:
$$h(x) = 1 - \sum_{i=0}^{3} (\frac{x_i}{x_{i, max}})^2$$
Where $x_i$ are the states (position, velocity, angle, angular velocity) and $x_{i, max}$ are the environment constraints [safe_control_gym/safety_filters/cbf/cbf_utils.py:22-23]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `slope` | float | Slope of the linear class-K function $\alpha(h)$ [safe_control_gym/safety_filters/cbf/cbf.py:21](). |
| `soft_constrained` | bool | Enables slack variables for the CBF constraint [safe_control_gym/safety_filters/cbf/cbf.py:22](). |
| `slack_weight` | float | Penalty coefficient for the slack variable [safe_control_gym/safety_filters/cbf/cbf.py:23](). |
| `hidden_dims` | list | Architecture of the residual MLP for `CBF_NN` [safe_control_gym/safety_filters/cbf/cbf_nn.py:31](). |

Sources: [safe_control_gym/safety_filters/cbf/cbf.py:19-37](), [safe_control_gym/safety_filters/cbf/cbf_nn.py:22-58](), [safe_control_gym/safety_filters/cbf/cbf_utils.py:9-29]()

---

# Page: Mathematical Models and Utilities

# Mathematical Models and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_control_gym/math_and_models/distributions.py](safe_control_gym/math_and_models/distributions.py)
- [safe_control_gym/math_and_models/metrics/__init__.py](safe_control_gym/math_and_models/metrics/__init__.py)
- [safe_control_gym/math_and_models/metrics/performance_metrics.py](safe_control_gym/math_and_models/metrics/performance_metrics.py)
- [safe_control_gym/math_and_models/neural_networks.py](safe_control_gym/math_and_models/neural_networks.py)
- [safe_control_gym/math_and_models/random_processes.py](safe_control_gym/math_and_models/random_processes.py)
- [safe_control_gym/math_and_models/symbolic_systems.py](safe_control_gym/math_and_models/symbolic_systems.py)
- [safe_control_gym/math_and_models/transformations.py](safe_control_gym/math_and_models/transformations.py)

</details>



The `math_and_models` package provides the core mathematical foundations for the `safe-control-gym` framework. It encompasses symbolic system modeling using CasADi, neural network architectures for reinforcement learning, probability distributions, and various numerical utilities such as random processes and performance metrics.

## Symbolic Systems and CasADi Integration

The framework relies heavily on symbolic modeling to support optimization-based controllers (e.g., MPC, iLQR) and safety filters (e.g., MPSC). The primary interface for this is the `SymbolicModel` class [safe_control_gym/math_and_models/symbolic_systems.py:6-122]().

### Core Capabilities
*   **Variable Registration**: Defines symbolic states $x$, inputs $u$, and observations $y$ using CasADi [safe_control_gym/math_and_models/symbolic_systems.py:27-33]().
*   **Dynamics & Integration**: Provides continuous-time dynamics $f_c(x, u)$ and discrete-time dynamics $f_d(x, u)$ via the `cvodes` integrator [safe_control_gym/math_and_models/symbolic_systems.py:65-75]().
*   **Linearization Engine**: Automatically computes Jacobians ($\frac{\partial f}{\partial x}, \frac{\partial f}{\partial u}$) and Hessians for both dynamics and cost functions [safe_control_gym/math_and_models/symbolic_systems.py:77-121]().

For a detailed exploration of symbolic modeling and how environments expose these models via `get_prior()`, see **[Symbolic Systems and CasADi Integration](#5.1)**.

## Neural Networks and Distributions

For learning-based components, the package provides modular building blocks implemented in PyTorch. These are used to construct policies, value functions, and safety residuals.

### Architectures and Logic
*   **MLP**: A standard multi-layer perceptron with configurable activations and weight initialization [safe_control_gym/math_and_models/neural_networks.py:18-54]().
*   **CNN**: Used for encoding image-based observations [safe_control_gym/math_and_models/neural_networks.py:57-85]().
*   **RNN/GRU**: Supports sequence modeling with specialized logic to handle masked segments for efficient training [safe_control_gym/math_and_models/neural_networks.py:87-138]().
*   **Distributions**: Wrappers for `Normal` and `Categorical` distributions that standardize `log_prob` and `entropy` calculations for RL [safe_control_gym/math_and_models/distributions.py:9-61]().

For details on network architectures and normalization strategies, see **[Neural Networks, Distributions, and Normalization](#5.2)**.

## Random Processes and Scheduling

Stochasticity and time-varying parameters are managed through dedicated process and scheduling classes.

*   **Random Processes**: Implements `GaussianProcess` and `OrnsteinUhlenbeckProcess` [safe_control_gym/math_and_models/random_processes.py:21-54](). These are primarily used for exploration noise in off-policy RL algorithms like DDPG.
*   **Transformations**: A utility library for handling coordinate frames, rotation matrices (X, Y, Z, and XYZ Euler), and projecting 2D trajectories into 3D space [safe_control_gym/math_and_models/transformations.py:10-203]().

### Relationship between Models and Controllers
The following diagram illustrates how symbolic and neural entities are consumed by the control logic.

**Model Consumption Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Dynamics["System Dynamics"]
        Policy["Control Policy"]
        Noise["Exploration Noise"]
    end

    subgraph "Code Entity Space"
        [SymbolicModel] -->|f_d_func| [MPC_Controller]
        [MLP] -->|forward| [PPO_Controller]
        [OrnsteinUhlenbeckProcess] -->|sample| [DDPG_Controller]
        [SymbolicModel] -->|loss| [iLQR_Controller]
    end

    Dynamics -.-> [SymbolicModel]
    Policy -.-> [MLP]
    Noise -.-> [OrnsteinUhlenbeckProcess]
```
Sources: [safe_control_gym/math_and_models/symbolic_systems.py:6-25](), [safe_control_gym/math_and_models/neural_networks.py:18-29](), [safe_control_gym/math_and_models/random_processes.py:30-44]()

## Performance Metrics

The package includes standardized methods for evaluating controller performance beyond simple reward sums.

*   **CVaR (Conditional Value at Risk)**: Computes the mean of the lower or upper $\alpha$-percentile of data, providing a measure of risk and worst-case performance [safe_control_gym/math_and_models/metrics/performance_metrics.py:6-37]().

**Metric Calculation Logic**
```mermaid
graph LR
    [Experiment_Data] --> [compute_cvar]
    [compute_cvar] -->|sorts| DataSorted["sorted_data"]
    DataSorted -->|alpha percentile| MeanResult["cvar_result"]
    
    subgraph "Logic Entities"
        [compute_cvar]
        [Experiment_Data]
    end
```
Sources: [safe_control_gym/math_and_models/metrics/performance_metrics.py:6-37]()

## Summary Table of Utilities

| Category | Key Entities | File Reference |
| :--- | :--- | :--- |
| **Symbolic** | `SymbolicModel`, `fc_func`, `fd_func` | [safe_control_gym/math_and_models/symbolic_systems.py]() |
| **Neural** | `MLP`, `CNN`, `RNN` | [safe_control_gym/math_and_models/neural_networks.py]() |
| **Stochastic** | `Normal`, `Categorical`, `OrnsteinUhlenbeckProcess` | [safe_control_gym/math_and_models/distributions.py](), [safe_control_gym/math_and_models/random_processes.py]() |
| **Geometry** | `csRotXYZ`, `projection_matrix`, `transform_trajectory` | [safe_control_gym/math_and_models/transformations.py]() |
| **Evaluation** | `compute_cvar` | [safe_control_gym/math_and_models/metrics/performance_metrics.py]() |

---

# Page: Symbolic Systems and CasADi Integration

# Symbolic Systems and CasADi Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_control_gym/controllers/lqr/ilqr.py](safe_control_gym/controllers/lqr/ilqr.py)
- [safe_control_gym/controllers/lqr/lqr.py](safe_control_gym/controllers/lqr/lqr.py)
- [safe_control_gym/controllers/lqr/lqr_utils.py](safe_control_gym/controllers/lqr/lqr_utils.py)
- [safe_control_gym/math_and_models/distributions.py](safe_control_gym/math_and_models/distributions.py)
- [safe_control_gym/math_and_models/neural_networks.py](safe_control_gym/math_and_models/neural_networks.py)
- [safe_control_gym/math_and_models/random_processes.py](safe_control_gym/math_and_models/random_processes.py)
- [safe_control_gym/math_and_models/symbolic_systems.py](safe_control_gym/math_and_models/symbolic_systems.py)
- [safe_control_gym/math_and_models/transformations.py](safe_control_gym/math_and_models/transformations.py)

</details>



This section details the symbolic modeling infrastructure within `safe-control-gym`. The core of this system is the `SymbolicModel` class, which leverages [CasADi](https://web.casadi.org/) to provide optimization-based controllers (like MPC and iLQR) with analytic gradients, Jacobians, and Hessians of the system dynamics and cost functions.

## Overview of SymbolicModel

The `SymbolicModel` class [safe_control_gym/math_and_models/symbolic_systems.py:6-25]() serves as a bridge between the numerical simulation environment and the symbolic requirements of modern control algorithms. It encapsulates the continuous and discrete dynamics, observation models, and cost functions using symbolic variables.

### Variable Registration
Upon initialization, the model registers symbolic variables for states ($x$), inputs ($u$), and observations ($y$).
*   **States ($X$):** `self.x_sym` [safe_control_gym/math_and_models/symbolic_systems.py:27]().
*   **Inputs ($U$):** `self.u_sym` [safe_control_gym/math_and_models/symbolic_systems.py:28]().
*   **Dynamics Equation:** `self.x_dot` [safe_control_gym/math_and_models/symbolic_systems.py:29]().
*   **Observation Equation:** `self.y_sym` [safe_control_gym/math_and_models/symbolic_systems.py:33]().

### Mapping Code Entities to System Dynamics
The following diagram illustrates how the mathematical components of a dynamical system are mapped to specific CasADi functions and attributes within the `SymbolicModel` class.

**Symbolic Mapping Architecture**
```mermaid
graph TD
    subgraph "Mathematical Domain"
        Dynamics["ẋ = f(x, u)"]
        Discrete["x[k+1] = f_d(x[k], u[k])"]
        Obs["y = g(x, u)"]
        Cost["L(x, u, Xr, Ur)"]
    end

    subgraph "SymbolicModel Class"
        fc_func["fc_func (Continuous)"]
        fd_func["fd_func (Discrete/CVODES)"]
        g_func["g_func (Observation)"]
        loss_func["loss (Cost + Derivatives)"]
        
        x_sym["x_sym (CasADi MX)"]
        u_sym["u_sym (CasADi MX)"]
    end

    Dynamics --> fc_func
    Discrete --> fd_func
    Obs --> g_func
    Cost --> loss_func
    
    fc_func -.-> x_sym
    fc_func -.-> u_sym
```
**Sources:** [safe_control_gym/math_and_models/symbolic_systems.py:65-76](), [safe_control_gym/math_and_models/symbolic_systems.py:111-121]()

---

## Dynamics and Integration

The model provides two primary ways to evaluate dynamics:

1.  **Continuous Dynamics (`fc_func`):** A direct CasADi function mapping `[x, u]` to `x_dot` [safe_control_gym/math_and_models/symbolic_systems.py:68]().
2.  **Discrete Dynamics (`fd_func`):** Uses the CasADi `integrator` to solve the ODE over a timestep `dt`. By default, it uses the **CVODES** solver [safe_control_gym/math_and_models/symbolic_systems.py:70-73]().

### Linearization Engine
Controllers like LQR and MPSC require linearized versions of the dynamics ($A$ and $B$ matrices). The `SymbolicModel` automatically generates these using `cs.jacobian` [safe_control_gym/math_and_models/symbolic_systems.py:80-84]().

*   **df_func:** Returns the Jacobians $\frac{\partial f}{\partial x}$ and $\frac{\partial f}{\partial u}$ [safe_control_gym/math_and_models/symbolic_systems.py:82]().
*   **dg_func:** Returns the observation Jacobians $\frac{\partial g}{\partial x}$ and $\frac{\partial g}{\partial u}$ [safe_control_gym/math_and_models/symbolic_systems.py:87]().

For controllers requiring a linearized discrete-time system, the `discretize_linear_system` utility is used to convert continuous $A, B$ matrices into discrete $A_d, B_d$ matrices via Euler or exact integration [safe_control_gym/controllers/lqr/lqr_utils.py:42-74]().

**Sources:** [safe_control_gym/math_and_models/symbolic_systems.py:77-90](), [safe_control_gym/controllers/lqr/lqr_utils.py:7-40]()

---

## Loss Function and Derivatives

For algorithms like **iLQR** (Iterative Linear Quadratic Regulator), the model must provide not just the cost, but also its first and second-order derivatives.

The `loss` function [safe_control_gym/math_and_models/symbolic_systems.py:121]() is a multi-output CasADi function that computes:
*   `l`: The scalar cost.
*   `l_x`, `l_u`: The gradients with respect to state and input [safe_control_gym/math_and_models/symbolic_systems.py:112-114]().
*   `l_xx`, `l_uu`, `l_xu`: The Hessians (and cross-Hessian) [safe_control_gym/math_and_models/symbolic_systems.py:113-116]().

These derivatives are essential for the backward pass of iLQR, where the controller iteratively refines the control sequence [safe_control_gym/controllers/lqr/ilqr.py:185-200]().

---

## Environment Exposure via `get_prior()`

Controllers do not instantiate symbolic models directly. Instead, they request a "prior" model from the environment using the `get_prior()` method [safe_control_gym/controllers/base_controller.py:32]().

**Data Flow: Environment to Controller**
```mermaid
sequenceDiagram
    participant C as Controller (e.g., LQR)
    participant E as BenchmarkEnv
    participant S as SymbolicModel

    C->>E: get_prior(env)
    E->>S: __init__(dynamics, cost, dt)
    S-->>E: SymbolicModel Instance
    E-->>C: self.model
    
    Note over C, S: Controller now uses self.model.df_func() for linearization
```

### Usage in Controllers
The `LQR` and `iLQR` controllers utilize the symbolic model to compute gains. For example, the `compute_lqr_gain` utility calls `model.df_func(x_0, u_0)` to extract the linearized system matrices at a specific operating point [safe_control_gym/controllers/lqr/lqr_utils.py:23-24]().

**Sources:** [safe_control_gym/controllers/lqr/lqr.py:32](), [safe_control_gym/controllers/lqr/ilqr.py:64](), [safe_control_gym/controllers/lqr/lqr_utils.py:7-24]()

---

## Mathematical Transformations
To support complex dynamics (like 3D quadrotor flight), the `transformations.py` module provides CasADi-compatible rotation matrices:
*   `csRotX`, `csRotY`, `csRotZ`: Elementary rotations [safe_control_gym/math_and_models/transformations.py:128-170]().
*   `csRotXYZ`: Combined extrinsic Euler rotations [safe_control_gym/math_and_models/transformations.py:173-187]().

These functions allow the `SymbolicModel` to maintain differentiability even when dealing with trigonometric coordinate transformations.

**Sources:** [safe_control_gym/math_and_models/transformations.py:1-203]()

---

# Page: Neural Networks, Distributions, and Normalization

# Neural Networks, Distributions, and Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_control_gym/controllers/ddpg/__init__.py](safe_control_gym/controllers/ddpg/__init__.py)
- [safe_control_gym/controllers/ddpg/ddpg.yaml](safe_control_gym/controllers/ddpg/ddpg.yaml)
- [safe_control_gym/controllers/ddpg/ddpg_utils.py](safe_control_gym/controllers/ddpg/ddpg_utils.py)
- [safe_control_gym/controllers/ppo/ppo_utils.py](safe_control_gym/controllers/ppo/ppo_utils.py)
- [safe_control_gym/controllers/sac/sac_utils.py](safe_control_gym/controllers/sac/sac_utils.py)
- [safe_control_gym/controllers/safe_explorer/safe_ppo_utils.py](safe_control_gym/controllers/safe_explorer/safe_ppo_utils.py)
- [safe_control_gym/math_and_models/distributions.py](safe_control_gym/math_and_models/distributions.py)
- [safe_control_gym/math_and_models/neural_networks.py](safe_control_gym/math_and_models/neural_networks.py)
- [safe_control_gym/math_and_models/normalization.py](safe_control_gym/math_and_models/normalization.py)
- [safe_control_gym/math_and_models/random_processes.py](safe_control_gym/math_and_models/random_processes.py)
- [safe_control_gym/math_and_models/schedule.py](safe_control_gym/math_and_models/schedule.py)
- [safe_control_gym/math_and_models/symbolic_systems.py](safe_control_gym/math_and_models/symbolic_systems.py)

</details>



This section covers the core mathematical and architectural building blocks used across the reinforcement learning and control algorithms in `safe-control-gym`. It details the neural network primitives (MLP, CNN, RNN), the probability distribution wrappers used for stochastic policies, the normalization infrastructure for observations and rewards, and the random processes used for exploration.

## Neural Network Architectures

The framework provides standardized PyTorch modules in `safe_control_gym/math_and_models/neural_networks.py` to ensure consistency across different controllers like PPO, SAC, and DDPG.

### Multi-Layer Perceptron (MLP)
The `MLP` class is the primary building block for value functions and policies. It supports customizable hidden dimensions, activation functions, and optional orthogonal weight initialization [safe_control_gym/math_and_models/neural_networks.py:18-45]().
*   **Initialization**: Can use `init_` for orthogonal initialization with a gain of 1 and constant zero bias [safe_control_gym/math_and_models/neural_networks.py:12-15]().
*   **Data Flow**: Inputs pass through a series of `nn.Linear` layers stored in an `nn.ModuleList`. Activations are applied to all but the final layer unless an `output_act` is specified [safe_control_gym/math_and_models/neural_networks.py:49-54]().

### Convolutional Neural Networks (CNN)
The `CNN` class is designed for image-based observations. It consists of three fixed convolutional layers followed by a fully connected head [safe_control_gym/math_and_models/neural_networks.py:57-76](). It includes a `normalize` flag in the `forward` pass to scale pixel values from $[0, 255]$ to $[0, 1]$ [safe_control_gym/math_and_models/neural_networks.py:78-79]().

### Recurrent Neural Networks (RNN/GRU)
The `RNN` class implements a Gated Recurrent Unit (GRU) with specialized logic for handling masked sequences in reinforcement learning [safe_control_gym/math_and_models/neural_networks.py:87-96]().
*   **Masked Sequence Handling**: To optimize training on vectorized environments where some episodes might end earlier than others, the `forward` method identifies "zero-mask" indices (indicating episode resets). It then processes the sequence in contiguous segments between these resets to maintain hidden state integrity without leaking information across episodes [safe_control_gym/math_and_models/neural_networks.py:110-137]().

**Neural Network Entity Mapping**
| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| Fully Connected | `MLP` | Base for `MLPActor`, `MLPCritic`, `MLPQFunction`. |
| Image Encoder | `CNN` | Feature extraction from pixel data. |
| Temporal Model | `RNN` | Sequence modeling with `nn.GRU`. |
| Activation | `get_activation` | Maps strings (e.g., 'relu', 'tanh') to `torch.nn.functional` ops. |

**Sources:**
* [safe_control_gym/math_and_models/neural_networks.py:1-138]()

---

## Probability Distributions

To support stochastic policies in RL (like PPO and SAC), the framework wraps PyTorch distributions to provide consistent APIs for log-probabilities, entropy, and modes.

### Normal Distribution
The `Normal` wrapper is used for continuous action spaces. It calculates the log probability by summing across the action dimension [safe_control_gym/math_and_models/distributions.py:9-21](). The `mode()` method returns the distribution mean [safe_control_gym/math_and_models/distributions.py:31-33]().

### Categorical Distribution
Used for discrete action spaces. The `sample()` method is overridden to ensure the output has an added dimension for batch consistency [safe_control_gym/math_and_models/distributions.py:36-45](). The `log_prob()` method handles squeezing and summing to return a shape of `(batch, 1)` [safe_control_gym/math_and_models/distributions.py:47-56]().

**Policy-Distribution Data Flow**
```mermaid
graph TD
    subgraph "Actor Network"
        Obs["Observation"] --> MLP["MLP / pi_net"]
        MLP --> Mu["Mean (mu)"]
        MLP --> LogStd["Log Std"]
    end

    subgraph "Distribution Wrapper"
        Mu --> Dist["Normal(mu, exp(log_std))"]
        LogStd --> Dist
        Dist --> Sample["sample()"]
        Dist --> LogProb["log_prob(action)"]
        Dist --> Mode["mode() -> mean"]
    end

    Sample --> Env["Environment Step"]
```
**Sources:**
* [safe_control_gym/math_and_models/distributions.py:1-61]()
* [safe_control_gym/controllers/ppo/ppo_utils.py:149-178]()

---

## Normalization Utilities

Normalization is critical for stable RL training. The framework provides tools to track running statistics and scale inputs/outputs.

### Running Statistics
The `RunningMeanStd` class implements Welford's online algorithm to calculate the mean and variance of a data stream without storing the entire history [safe_control_gym/math_and_models/normalization.py:13-31](). It is used by:
*   **`MeanStdNormalizer`**: Normalizes observations by subtracting the running mean and dividing by the running standard deviation, with optional clipping [safe_control_gym/math_and_models/normalization.py:88-113]().
*   **`RewardStdNormalizer`**: Normalizes rewards based on the running variance of discounted returns. It resets the internal return tracker when an episode terminates (`dones`) to prevent information leakage [safe_control_gym/math_and_models/normalization.py:123-159]().

### Action Unnormalization
The `ActionUnnormalizer` is used when a policy outputs actions in a normalized range (typically $[-1, 1]$) but the environment requires a different scale. It uses the `action_space.low` and `high` bounds to rescale the action [safe_control_gym/math_and_models/normalization.py:188-203]().

**Sources:**
* [safe_control_gym/math_and_models/normalization.py:1-203]()

---

## Random Processes and Schedules

Exploration in off-policy algorithms (like DDPG) is facilitated by noise processes and parameter schedules.

### Noise Processes
*   **`GaussianProcess`**: Samples simple white noise scaled by a provided standard deviation [safe_control_gym/math_and_models/random_processes.py:21-27]().
*   **`OrnsteinUhlenbeckProcess`**: Implements temporally correlated noise, useful for physical systems with inertia. It evolves according to: $dx_t = \theta(\mu - x_t)dt + \sigma dW_t$ [safe_control_gym/math_and_models/random_processes.py:30-44]().

### Schedules
Schedules allow hyperparameters (like learning rates or noise scales) to change over time:
*   **`LinearSchedule`**: Linearly interpolates between a `start` and `end` value over a fixed number of `steps` [safe_control_gym/math_and_models/schedule.py:22-38]().
*   **`ConstantSchedule`**: Returns a fixed value regardless of the step [safe_control_gym/math_and_models/schedule.py:8-13]().

**Exploration Configuration (DDPG Example)**
```mermaid
graph LR
    subgraph "DDPG Config (ddpg.yaml)"
        RP["random_process: OrnsteinUhlenbeckProcess"]
        STD["std: LinearSchedule"]
    end

    STD --> |"current val"| RP
    RP --> |"sample()"| ActionNoise["Action Noise"]
    ActionNoise --> FinalAction["Policy(s) + Noise"]
```

**Sources:**
* [safe_control_gym/math_and_models/random_processes.py:1-55]()
* [safe_control_gym/math_and_models/schedule.py:1-45]()
* [safe_control_gym/controllers/ddpg/ddpg.yaml:12-17]()

---

# Page: Experiment Infrastructure

# Experiment Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_cartpole_stab.pt](examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_cartpole_stab.pt)
- [examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_cartpole_track.pt](examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_cartpole_track.pt)
- [examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_quadrotor_2D_stab.pt](examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_quadrotor_2D_stab.pt)
- [examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_quadrotor_2D_track.pt](examples/rl/models/safe_explorer_ppo/safe_explorer_ppo_model_quadrotor_2D_track.pt)
- [safe_control_gym/envs/benchmark_env.py](safe_control_gym/envs/benchmark_env.py)
- [safe_control_gym/experiments/__init__.py](safe_control_gym/experiments/__init__.py)
- [safe_control_gym/experiments/base_experiment.py](safe_control_gym/experiments/base_experiment.py)
- [safe_control_gym/experiments/train_rl_controller.py](safe_control_gym/experiments/train_rl_controller.py)

</details>



The experiment infrastructure in `safe-control-gym` provides a standardized orchestration layer for training and evaluating controllers, with a specific focus on safety-critical applications. It manages the interaction between environments, controllers, and safety filters while automating data collection and metric computation.

### Core Orchestration: BaseExperiment

The `BaseExperiment` class [safe_control_gym/experiments/base_experiment.py:16-17]() is the central entity for running evaluations. It standardizes the execution loop, ensuring that every step follows a consistent lifecycle of action selection, safety filtering, and state transitions.

#### Safety-Filter-Aware Action Loop
A key feature of the infrastructure is the `_select_action` method [safe_control_gym/experiments/base_experiment.py:186-215](), which implements a two-stage action selection process:
1.  **Nominal Action**: The controller (`self.ctrl`) proposes an action based on the current observation.
2.  **Safety Certification**: If a `safety_filter` is present, the nominal action is passed to `safety_filter.certify_action()`. The filter returns a certified safe action (which may be the original action or a corrected one) along with a success flag.

#### Execution Lifecycle
The `run_evaluation` method [safe_control_gym/experiments/base_experiment.py:49-89]() orchestrates the high-level evaluation logic, while `_execute_evaluations` [safe_control_gym/experiments/base_experiment.py:90-184]() handles the low-level simulation steps, supporting both episode-based and step-based termination criteria.

**Entity Interaction Diagram**
```mermaid
graph TD
    subgraph "Experiment Orchestration"
        BaseExp["BaseExperiment"]
        MetExt["MetricExtractor"]
    end

    subgraph "Execution Loop"
        StepLoop["_execute_evaluations()"]
        SelectAct["_select_action()"]
    end

    subgraph "Components"
        Env["BenchmarkEnv"]
        Ctrl["BaseController"]
        SF["BaseSafetyFilter"]
    end

    BaseExp --> StepLoop
    StepLoop --> SelectAct
    SelectAct --> Ctrl
    SelectAct --> SF
    StepLoop --> Env
    StepLoop --> MetExt
```
**Sources:** [safe_control_gym/experiments/base_experiment.py:16-215]()

---

### Data Logging and Metrics

Data management is handled through a combination of environment wrappers and specialized extractor classes to ensure reproducibility and performance analysis.

*   **RecordDataWrapper**: The experiment infrastructure automatically wraps environments in `RecordDataWrapper` [safe_control_gym/experiments/base_experiment.py:40-41]() to intercept `step()` and `reset()` calls, logging all transitions, actions, and internal controller/filter data.
*   **MetricExtractor**: After execution, the `MetricExtractor` [safe_control_gym/experiments/base_experiment.py:221-316]() processes raw trajectory data to compute standard performance indicators:
    *   **RMSE**: Root Mean Square Error relative to the reference trajectory.
    *   **Failure Rate**: Percentage of episodes ending in constraint violations or instability.
    *   **CVaR**: Conditional Value at Risk for safety-related costs [safe_control_gym/experiments/base_experiment.py:12]().

**Data Flow Diagram**
```mermaid
graph LR
    Env["BenchmarkEnv"] --> RDWrap["RecordDataWrapper"]
    RDWrap --> TrajData["trajs_data (dict)"]
    TrajData --> MetExt["MetricExtractor"]
    MetExt --> Results["Final Metrics (RMSE, CVaR, etc.)"]
```
**Sources:** [safe_control_gym/experiments/base_experiment.py:36-47](), [safe_control_gym/experiments/base_experiment.py:221-316]()

---

### Entry Points

The codebase provides template scripts to streamline the transition from development to large-scale experiments.

*   **train_rl_controller.py**: A template script [safe_control_gym/experiments/train_rl_controller.py:16-58]() that demonstrates the standard workflow:
    1.  Initialize `ConfigFactory` to merge YAML and CLI arguments.
    2.  Instantiate the environment and controller via the `make()` registry.
    3.  Execute `ctrl.learn()` and save the resulting model.
    4.  Generate training plots using `plot_from_logs()`.

**Sources:** [safe_control_gym/experiments/train_rl_controller.py:1-76]()

---

### Subsystems and Child Pages

The experiment infrastructure relies on two critical subsystems for scalability and reproducibility:

#### [Configuration Management and Logging](#6.1)
Details the `ConfigFactory` merge pipeline, the dynamic `Registry` system for instantiating components from strings, and the multi-sink `ExperimentLogger` (Stdout, File, TensorBoard). It also covers the experiment restoration logic and plotting utilities.

#### [Hyperparameter Optimization (HPO)](#6.2)
Covers the `HPO` class which integrates with Optuna for distributed hyperparameter searches. It explains the objective function lifecycle, multi-objective optimization (balancing performance vs. safety), and the use of MySQL for managing parallel trials.

---

# Page: Configuration Management and Logging

# Configuration Management and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safe_control_gym/math_and_models/metrics/__init__.py](safe_control_gym/math_and_models/metrics/__init__.py)
- [safe_control_gym/math_and_models/metrics/performance_metrics.py](safe_control_gym/math_and_models/metrics/performance_metrics.py)
- [safe_control_gym/safety_filters/__init__.py](safe_control_gym/safety_filters/__init__.py)
- [safe_control_gym/utils/configuration.py](safe_control_gym/utils/configuration.py)
- [safe_control_gym/utils/logging.py](safe_control_gym/utils/logging.py)
- [safe_control_gym/utils/plotting.py](safe_control_gym/utils/plotting.py)
- [safe_control_gym/utils/registration.py](safe_control_gym/utils/registration.py)

</details>



This page provides a deep dive into the infrastructure responsible for experiment configuration, dynamic object instantiation, and multi-channel logging. The system is designed to allow seamless transitions between different environments, controllers, and safety filters while maintaining a rigorous record of experiment metadata and performance metrics.

## Configuration Management

The configuration system is centered around the `ConfigFactory`, which manages a multi-stage pipeline to merge default parameters, task-specific configurations, and user-provided overrides.

### ConfigFactory Merge Pipeline

The `ConfigFactory` [safe_control_gym/utils/configuration.py:14-15]() uses `argparse` to capture CLI arguments and then performs a hierarchical merge to produce a final configuration object.

1.  **Base Defaults**: Initializes with a `base_dict` containing core fields like `seed`, `use_gpu`, and `output_dir` [safe_control_gym/utils/configuration.py:20-26]().
2.  **Registry Defaults**: If `algo` and `task` are provided via CLI, it fetches their default YAML configurations from the global registry using `get_config()` [safe_control_gym/utils/configuration.py:64-69]().
3.  **Restore Logic**: If a `restore` path is provided, it loads the existing `config.yaml` from that directory to ensure consistency during evaluation or continued training [safe_control_gym/utils/configuration.py:60-63]().
4.  **File Overrides**: Merges external YAML files passed via `--overrides` [safe_control_gym/utils/configuration.py:75-77]().
5.  **Key-Value Overrides**: Applies fine-grained changes passed via `--kv_overrides` (e.g., `algo_config.learning_rate=1e-4`) using `deep_set` [safe_control_gym/utils/configuration.py:78-87]().
6.  **Munch Conversion**: The final dictionary is converted into a `munch` object, allowing attribute-style access (e.g., `config.algo_config.hp`) instead of dictionary keys [safe_control_gym/utils/configuration.py:92]().

### Configuration Flow Diagram

This diagram maps the natural language "Configuration Merge" process to the code entities in `safe_control_gym/utils/configuration.py`.

Title: Configuration Merge Pipeline
```mermaid
graph TD
    "CLI_Arguments"["CLI Arguments"] --> "ConfigFactory_merge"["ConfigFactory.merge()"]
    "Registry"["Global Registry"] -- "get_config()" --> "ConfigFactory_merge"
    "YAML_Files"["Override YAMLs"] --> "ConfigFactory_merge"
    
    subgraph "Merge Logic"
        "ConfigFactory_merge" --> "merge_dict_calls"["merge_dict()"]
        "merge_dict_calls" --> "deep_set_logic"["deep_set() (for kv_overrides)"]
    end
    
    "deep_set_logic" --> "munch_obj"["munch.munchify()"]
    "munch_obj" --> "Final_Config"["Final Config Object"]
```
Sources: [safe_control_gym/utils/configuration.py:53-92](), [safe_control_gym/utils/utils.py:11-11]()

## Registry and Dynamic Instantiation

The codebase utilizes a `Registry` system to decouple the definition of components (controllers, environments, safety filters) from their instantiation.

### Spec and Registry Classes
*   **`Spec`**: Stores the metadata for a component, including its `entry_point` (Python class path) and `config_entry_point` (path to its default YAML) [safe_control_gym/utils/registration.py:25-37]().
*   **`Registry`**: A singleton container that maps unique IDs (e.g., `linear_mpsc`) to `Spec` objects [safe_control_gym/utils/registration.py:79-83]().

The `make()` function in the registry dynamically loads the class using `importlib` and instantiates it with the merged configuration [safe_control_gym/utils/registration.py:61-76]().

### Component Registration
Components register themselves in their respective package `__init__.py` files. For example, safety filters are registered in `safe_control_gym/safety_filters/__init__.py`:

| ID | Entry Point | Config Path |
| :--- | :--- | :--- |
| `linear_mpsc` | `...mpsc.linear_mpsc:LINEAR_MPSC` | `...mpsc:mpsc.yaml` |
| `cbf` | `...cbf.cbf:CBF` | `...cbf:cbf.yaml` |

Sources: [safe_control_gym/utils/registration.py:118-140](), [safe_control_gym/safety_filters/__init__.py:5-15]()

## Logging Infrastructure

The `ExperimentLogger` [safe_control_gym/utils/logging.py:111]() acts as a unified interface for three distinct logging channels.

### Logger Types
1.  **`StdoutLogger`**: Captures terminal output and mirrors it to a `std_out.txt` file using the standard Python `logging` module [safe_control_gym/utils/logging.py:12-27]().
2.  **`FileLogger`**: Saves numerical statistics (e.g., rewards, constraints) into individual `.log` CSV-formatted files (e.g., `reward.log`) for easy post-processing [safe_control_gym/utils/logging.py:40-47]().
3.  **`TensorBoard SummaryWriter`**: Streams data to TensorBoard events for real-time visualization of training curves [safe_control_gym/utils/logging.py:143]().

### Logging Data Flow
The `ExperimentLogger` maintains a `stats_buffer` to aggregate data over a period before dumping it to the console as a formatted table [safe_control_gym/utils/logging.py:131, 199]().

Title: Logging System Architecture
```mermaid
graph LR
    "Experiment_Code"["Controller/Experiment Code"] -- "add_scalar()" --> "ExperimentLogger"
    
    subgraph "Logging Channels"
        "ExperimentLogger" --> "StdoutLogger"
        "ExperimentLogger" --> "FileLogger"
        "ExperimentLogger" --> "SummaryWriter"
    end
    
    "StdoutLogger" --> "std_out_txt"["std_out.txt"]
    "FileLogger" --> "csv_logs"["individual_stat.log files"]
    "SummaryWriter" --> "tfevents"["TensorBoard Events"]
```
Sources: [safe_control_gym/utils/logging.py:111-144](), [safe_control_gym/utils/logging.py:167-184]()

## Restore and Checkpoint Logic

The system supports resuming experiments through two primary mechanisms:

1.  **Configuration Restoration**: `ConfigFactory.merge()` detects the `--restore` flag and loads the original `config.yaml` [safe_control_gym/utils/configuration.py:60-63]().
2.  **Log Purging**: To maintain clean logs after a crash or restart, the `FileLogger.restore(step)` method reads existing `.log` files and deletes any entries with a timestamp/step greater than the restoration point [safe_control_gym/utils/logging.py:81-109]().
3.  **TensorBoard Purging**: The `SummaryWriter` is initialized with a `purge_step` to remove overlapping data in the visualization [safe_control_gym/utils/logging.py:149-151]().

Sources: [safe_control_gym/utils/configuration.py:60-63](), [safe_control_gym/utils/logging.py:81-109]()

## Plotting and Post-Processing

The `safe_control_gym/utils/plotting.py` module provides utilities to visualize results from both `FileLogger` outputs and TensorBoard events.

### Key Utilities
*   **`filter_log_dirs`**: Uses regex patterns to find specific experiment directories within a root log folder [safe_control_gym/utils/plotting.py:78-94]().
*   **`interpolate_runs`**: When plotting multiple seeds, this function aligns the X-axis (steps) by interpolating data points, allowing for the calculation of mean and variance across runs [safe_control_gym/utils/plotting.py:129-141]().
*   **`plot_from_logs`**: Automatically scans a directory for `.log` files and generates JPEG plots for every tracked metric [safe_control_gym/utils/plotting.py:178-210]().
*   **`compute_cvar`**: Calculates the Conditional Value at Risk (CVaR) for performance metrics, providing a measure of worst-case performance [safe_control_gym/math_and_models/metrics/performance_metrics.py:6-36]().

Sources: [safe_control_gym/utils/plotting.py:78-210](), [safe_control_gym/math_and_models/metrics/performance_metrics.py:6-36]()

---

# Page: Hyperparameter Optimization (HPO)

# Hyperparameter Optimization (HPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hpo/gp_mpc/config_overrides/cartpole/cartpole_stab.yaml](examples/hpo/gp_mpc/config_overrides/cartpole/cartpole_stab.yaml)
- [examples/hpo/gp_mpc/config_overrides/cartpole/gp_mpc_cartpole_150.yaml](examples/hpo/gp_mpc/config_overrides/cartpole/gp_mpc_cartpole_150.yaml)
- [examples/hpo/gp_mpc/config_overrides/cartpole/gp_mpc_cartpole_hpo.yaml](examples/hpo/gp_mpc/config_overrides/cartpole/gp_mpc_cartpole_hpo.yaml)
- [examples/hpo/gp_mpc/config_overrides/cartpole/optimized_hyperparameters.yaml](examples/hpo/gp_mpc/config_overrides/cartpole/optimized_hyperparameters.yaml)
- [examples/hpo/hpo_experiment.py](examples/hpo/hpo_experiment.py)
- [examples/hpo/rl/config_overrides/cartpole/cartpole_stab.yaml](examples/hpo/rl/config_overrides/cartpole/cartpole_stab.yaml)
- [examples/hpo/rl/ppo/config_overrides/cartpole/optimized_hyperparameters.yaml](examples/hpo/rl/ppo/config_overrides/cartpole/optimized_hyperparameters.yaml)
- [examples/hpo/rl/ppo/config_overrides/cartpole/ppo_cartpole.yaml](examples/hpo/rl/ppo/config_overrides/cartpole/ppo_cartpole.yaml)
- [examples/hpo/rl/ppo/config_overrides/cartpole/ppo_cartpole_hpo.yaml](examples/hpo/rl/ppo/config_overrides/cartpole/ppo_cartpole_hpo.yaml)
- [examples/hpo/rl/sac/config_overrides/cartpole/sac_cartpole.yaml](examples/hpo/rl/sac/config_overrides/cartpole/sac_cartpole.yaml)
- [examples/hpo/rl/sac/config_overrides/cartpole/sac_cartpole_hpo.yaml](examples/hpo/rl/sac/config_overrides/cartpole/sac_cartpole_hpo.yaml)
- [safe_control_gym/safety_filters/__init__.py](safe_control_gym/safety_filters/__init__.py)
- [safe_control_gym/utils/configuration.py](safe_control_gym/utils/configuration.py)
- [safe_control_gym/utils/logging.py](safe_control_gym/utils/logging.py)
- [safe_control_gym/utils/plotting.py](safe_control_gym/utils/plotting.py)
- [safe_control_gym/utils/registration.py](safe_control_gym/utils/registration.py)

</details>



The Hyperparameter Optimization (HPO) module provides a structured framework for automated tuning of controller and environment parameters. Built on top of the **Optuna** library, it supports distributed trials, multi-objective optimization, and automated application of optimized configurations.

## Overview and Entry Point

The primary entry point for HPO tasks is `examples/hpo/hpo_experiment.py`. This script manages two main execution modes: `hpo` for searching the parameter space and `train` for evaluating a specific set of (potentially optimized) hyperparameters.

### Execution Modes
*   **hpo**: Initializes the `HPO` class and starts the optimization process defined in the configuration.
*   **train**: Loads a `.yaml` file containing optimized hyperparameters (via the `--opt_hps` flag) and executes a full training/evaluation run using `BaseExperiment`.

### Data Flow: HPO Entry Point
The following diagram illustrates how `hpo_experiment.py` orchestrates the lifecycle from configuration to optimization.

"HPO Experiment Lifecycle"
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Arguments (--func, --opt_hps)"]
        YAML["YAML Configs (hpo_config.yaml)"]
    end

    subgraph "Code Entity Space"
        CF["ConfigFactory [safe_control_gym/utils/configuration.py]"]
        HPO_C["HPO Class [safe_control_gym/hyperparameters/hpo.py]"]
        BE["BaseExperiment [safe_control_gym/experiments/base_experiment.py]"]
        OPT["Optuna Study"]
    end

    CLI --> CF
    YAML --> CF
    CF -- "config.func == 'hpo'" --> HPO_C
    CF -- "config.func == 'train'" --> BE
    HPO_C --> OPT
    OPT -- "Best HPs" --> YAML_OUT["optimized_hyperparameters.yaml"]
    YAML_OUT -- "--opt_hps" --> CF
```
**Sources:** [examples/hpo/hpo_experiment.py:14-109](), [safe_control_gym/utils/configuration.py:14-92]()

---

## The HPO Class

The `HPO` class is the core engine for hyperparameter search. It abstracts the Optuna study management and trial execution.

### Key Components
*   **Samplers**: Supports `TPESampler` (Tree-structured Parzen Estimator) and `RandomSampler`. These are registered via the `HYPERPARAMS_SAMPLER` registry.
*   **Database Integration**: Can connect to a **MySQL** database for distributed trials across multiple machines by setting `use_database: True` in the `hpo_config`.
*   **Objective Function**: The internal `objective` method defines the lifecycle of a single trial:
    1.  Suggest hyperparameters using the Optuna trial object.
    2.  Instantiate the controller and environment with suggested values.
    3.  Run training/evaluation.
    4.  Extract metrics (e.g., `average_return`, `rmse`) to return to the sampler.

### Multi-Objective Optimization
The module supports multi-objective optimization by specifying multiple metrics in the `objective` list and corresponding directions (e.g., `maximize`, `minimize`) in the `direction` list within the YAML configuration.

| Parameter | Description |
| :--- | :--- |
| `trials` | Total number of HPO trials to run. |
| `repetitions` | Number of evaluation samples per objective query to reduce noise. |
| `dynamical_runs` | If True, dynamically increases the number of runs for better approximation. |
| `save_n_best_hps` | Number of top-performing hyperparameter sets to save to disk. |

**Sources:** [examples/hpo/hpo_experiment.py:28-39](), [examples/hpo/rl/ppo/config_overrides/cartpole/ppo_cartpole_hpo.yaml:1-17]()

---

## Configuration and Hyperparameter Sampling

The HPO module relies on a nested configuration structure. The `hpo_config` block defines the optimization meta-parameters, while `hps_config` defines the search space for specific controller parameters.

### Mapping Configuration to Code
The `ConfigFactory` merges the base algorithm config with the HPO overrides. When `hpo_experiment.py` runs the `train` function, it manually overrides `algo_config` values with those found in the optimized YAML.

"Hyperparameter Injection Logic"
```mermaid
graph TD
    subgraph "Config Entities"
        HPS_CFG["hps_config (Search Space)"]
        ALGO_CFG["algo_config (Default Params)"]
        OPT_HPS["opt_hps (Final Params)"]
    end

    subgraph "Logic [examples/hpo/hpo_experiment.py]"
        LOAD["load(opt_hps) [line 54]"]
        LOOP["Iterate and Override [line 56-60]"]
        MAKE["make(config.algo) [line 72]"]
    end

    OPT_HPS --> LOAD
    LOAD --> LOOP
    ALGO_CFG --> LOOP
    LOOP --> MAKE
```
**Sources:** [examples/hpo/hpo_experiment.py:49-80](), [examples/hpo/rl/ppo/config_overrides/cartpole/ppo_cartpole_hpo.yaml:20-42]()

---

## Running HPO and Applying Results

### 1. Start Optimization
To run HPO for a PPO controller on CartPole:
```bash
python examples/hpo/hpo_experiment.py --func hpo --algo ppo --task cartpole --overrides examples/hpo/rl/ppo/config_overrides/cartpole/ppo_cartpole_hpo.yaml
```

### 2. Distributed HPO (MySQL)
To enable distributed optimization, configure the database connection in the YAML:
```yaml
hpo_config:
  use_database: True
  load_if_exists: True
```
This allows multiple workers to point to the same MySQL instance and contribute to a single Optuna study.

### 3. Applying Optimized Parameters
After HPO completes, the best parameters are saved to a file (e.g., `optimized_hyperparameters.yaml`). Use the `train` function to verify results:
```bash
python examples/hpo/hpo_experiment.py --func train --algo ppo --task cartpole --opt_hps path/to/optimized_hyperparameters.yaml
```

**Sources:** [examples/hpo/hpo_experiment.py:95-109](), [examples/hpo/rl/ppo/config_overrides/cartpole/ppo_cartpole_hpo.yaml:3-4]()

---

# Page: Examples and Testing

# Examples and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push.yml](.github/workflows/push.yml)
- [examples/cbf/cbf_experiment.py](examples/cbf/cbf_experiment.py)
- [examples/cbf/cbf_experiment.sh](examples/cbf/cbf_experiment.sh)
- [examples/lqr/lqr_experiment.py](examples/lqr/lqr_experiment.py)
- [examples/lqr/lqr_experiment.sh](examples/lqr/lqr_experiment.sh)
- [examples/mpsc/mpsc_experiment.py](examples/mpsc/mpsc_experiment.py)
- [examples/mpsc/train_rl_model.sh](examples/mpsc/train_rl_model.sh)
- [examples/no_controller/verbose_api.py](examples/no_controller/verbose_api.py)
- [examples/pid/pid_experiment.py](examples/pid/pid_experiment.py)
- [examples/pid/pid_experiment.sh](examples/pid/pid_experiment.sh)
- [examples/rl/rl_experiment.py](examples/rl/rl_experiment.py)
- [examples/rl/train_rl_model.sh](examples/rl/train_rl_model.sh)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/test_build.py](tests/test_build.py)
- [tests/test_examples/test_lqr.py](tests/test_examples/test_lqr.py)
- [tests/test_examples/test_mpc.py](tests/test_examples/test_mpc.py)
- [tests/test_examples/test_mpsc.py](tests/test_examples/test_mpsc.py)
- [tests/test_examples/test_no_controller.py](tests/test_examples/test_no_controller.py)
- [tests/test_examples/test_pid.py](tests/test_examples/test_pid.py)
- [tests/test_examples/test_rl.py](tests/test_examples/test_rl.py)

</details>



The `safe-control-gym` repository includes a comprehensive set of examples and a robust testing suite to ensure the reliability of its control algorithms and environment integrations. The `examples/` directory serves as both a tutorial for users and a benchmark for performance, while the `tests/` directory provides automated validation through `pytest` and GitHub Actions CI.

## Examples Directory Structure

The `examples/` directory is organized by controller or safety filter type. Each subdirectory follows a standardized pattern to facilitate experimentation and reproducibility.

### Component-Based Organization
Each example folder typically contains:
*   **Experiment Script**: A Python file (e.g., `lqr_experiment.py`) that initializes the environment and controller via the `ConfigFactory` [examples/mpsc/mpsc_experiment.py:28-29]().
*   **Shell Scripts**: `.sh` files that automate common workflows, such as training RL models or running experiments with specific hyperparameter overrides [examples/rl/train_rl_model.sh:44-55]().
*   **Config Overrides**: A `config_overrides/` folder containing YAML files for specific system/task combinations (e.g., `quadrotor_2D/quadrotor_2D_track.yaml`) [tests/test_examples/test_lqr.py:15-17]().
*   **Pre-trained Models**: A `models/` directory containing serialized controller states (e.g., `.pt` for RL/CBF or `.pkl` for MPSC) to allow running evaluations without re-training [examples/mpsc/mpsc_experiment.py:57-59]().

### Example Workflow: MPSC Safety Filter
The following diagram illustrates how an example script coordinates between the environment, a controller, and a safety filter.

**MPSC Experiment Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Experiment["Experiment Execution"]
        SafetyFilter["Safety Filter (MPSC)"]
        Controller["Nominal Controller (PPO/LQR)"]
    end

    subgraph "Code Entity Space"
        BaseExperiment["BaseExperiment (safe_control_gym.experiments.base_experiment)"]
        MPSC["MPSC (safe_control_gym.safety_filters.mpsc)"]
        Registry["make() (safe_control_gym.utils.registration)"]
        Config["ConfigFactory (safe_control_gym.utils.configuration)"]
    end

    Experiment --> BaseExperiment
    SafetyFilter --> MPSC
    BaseExperiment -- "calls certify_action()" --> MPSC
    Config -- "merges YAML" --> Registry
    Registry -- "instantiates" --> MPSC
    Registry -- "instantiates" --> Controller
```
Sources: [examples/mpsc/mpsc_experiment.py:12-13](), [examples/mpsc/mpsc_experiment.py:65-76](), [examples/mpsc/mpsc_experiment.py:94]()

For details on running specific examples, see [Running Existing Examples](#7.1).

## Test Suite

The `tests/` directory contains unit and integration tests designed to verify the core package functionality and the correctness of the examples.

### Test Categories
*   **Build Tests**: `test_build.py` performs smoke tests to ensure all core modules and dependencies can be imported correctly.
*   **Parametrized Example Tests**: These tests use `pytest.mark.parametrize` to run example scripts across different combinations of systems (`cartpole`, `quadrotor_2D`, `quadrotor_3D`), tasks (`stab`, `track`), and algorithms [tests/test_examples/test_lqr.py:8-11]().
*   **HPO Tests**: Validates the hyperparameter optimization pipeline using Optuna.

### Automated Testing Logic
Tests often programmatically modify `sys.argv` to pass configuration overrides to the experiment scripts, ensuring that the logic is exercised without requiring manual CLI input [tests/test_examples/test_mpsc.py:17-25]().

**Test Suite Parametrization Flow**
```mermaid
graph LR
    subgraph "Test Configuration"
        SYS["SYS: cartpole, quadrotor_2D, quadrotor_3D"]
        TASK["TASK: stab, track"]
        ALGO["ALGO: lqr, ilqr, mpc, ppo"]
    end

    subgraph "Execution"
        Pytest["pytest (tests/test_examples/)"]
        RunFunc["run() (examples/*/experiment.py)"]
    end

    SYS --> Pytest
    TASK --> Pytest
    ALGO --> Pytest
    Pytest -- "overrides sys.argv" --> RunFunc
    RunFunc -- "asserts metrics" --> Pytest
```
Sources: [tests/test_examples/test_lqr.py:8-21](), [tests/test_examples/test_mpc.py:8-21]()

### CI/CD Integration
The package uses GitHub Actions (defined in `.github/workflows/push.yml`) to run the following on every push:
1.  **Linting**: Executes `pre-commit` hooks for code style consistency [.github/workflows/push.yml:24-28]().
2.  **Unit Tests**: Runs the full `pytest` suite on Ubuntu environments [.github/workflows/push.yml:29-31]().

For details on adding new tests or interpreting CI results, see [Test Suite](#7.2).

## Summary Table of Key Examples

| Controller/Filter | Example Location | Key Features Demonstrated |
| :--- | :--- | :--- |
| **PID** | `examples/pid/` | Cascaded control, custom trajectory waypoints [examples/pid/pid_experiment.py:54-74](). |
| **LQR/iLQR** | `examples/lqr/` | Linear and iterative linear quadratic regulation [tests/test_examples/test_lqr.py:10](). |
| **MPC** | `examples/mpc/` | Linear and Nonlinear MPC using CasADi [tests/test_examples/test_mpc.py:10](). |
| **RL** | `examples/rl/` | Training PPO/SAC with shell script automation [examples/rl/train_rl_model.sh:10-12](). |
| **MPSC** | `examples/mpsc/` | Safety certification of unsafe RL or classical controllers [examples/mpsc/mpsc_experiment.py:94](). |
| **CBF** | `examples/cbf/` | Control Barrier Functions with neural network residuals [examples/cbf/cbf_experiment.py:58](). |

Sources: [examples/pid/pid_experiment.py:1-129](), [examples/mpsc/mpsc_experiment.py:1-115](), [examples/rl/train_rl_model.sh:1-62](), [tests/test_examples/test_lqr.py:1-22]().

---

# Page: Running Existing Examples

# Running Existing Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cbf/cbf_experiment.py](examples/cbf/cbf_experiment.py)
- [examples/cbf/config_overrides/ppo_config.yaml](examples/cbf/config_overrides/ppo_config.yaml)
- [examples/cbf/config_overrides/sac_config.yaml](examples/cbf/config_overrides/sac_config.yaml)
- [examples/mpsc/config_overrides/cartpole/ppo_cartpole.yaml](examples/mpsc/config_overrides/cartpole/ppo_cartpole.yaml)
- [examples/mpsc/config_overrides/cartpole/sac_cartpole.yaml](examples/mpsc/config_overrides/cartpole/sac_cartpole.yaml)
- [examples/mpsc/config_overrides/quadrotor_2D/ppo_quadrotor_2D.yaml](examples/mpsc/config_overrides/quadrotor_2D/ppo_quadrotor_2D.yaml)
- [examples/mpsc/config_overrides/quadrotor_2D/sac_quadrotor_2D.yaml](examples/mpsc/config_overrides/quadrotor_2D/sac_quadrotor_2D.yaml)
- [examples/mpsc/mpsc_experiment.py](examples/mpsc/mpsc_experiment.py)
- [examples/no_controller/verbose_api.py](examples/no_controller/verbose_api.py)
- [examples/pid/pid_experiment.py](examples/pid/pid_experiment.py)
- [examples/rl/config_overrides/quadrotor_2D/ppo_quadrotor_2D.yaml](examples/rl/config_overrides/quadrotor_2D/ppo_quadrotor_2D.yaml)
- [examples/rl/config_overrides/quadrotor_2D/sac_quadrotor_2D.yaml](examples/rl/config_overrides/quadrotor_2D/sac_quadrotor_2D.yaml)
- [examples/rl/config_overrides/quadrotor_3D/ppo_quadrotor_3D.yaml](examples/rl/config_overrides/quadrotor_3D/ppo_quadrotor_3D.yaml)
- [examples/rl/config_overrides/quadrotor_3D/sac_quadrotor_3D.yaml](examples/rl/config_overrides/quadrotor_3D/sac_quadrotor_3D.yaml)
- [examples/rl/models/ppo/ppo_model_cartpole_stab.pt](examples/rl/models/ppo/ppo_model_cartpole_stab.pt)
- [examples/rl/models/ppo/ppo_model_quadrotor_2D_stab.pt](examples/rl/models/ppo/ppo_model_quadrotor_2D_stab.pt)
- [examples/rl/models/sac/sac_model_cartpole_stab.pt](examples/rl/models/sac/sac_model_cartpole_stab.pt)
- [examples/tutorial.md](examples/tutorial.md)

</details>



This page provides a practical guide for executing the pre-configured experiments within the `safe-control-gym` repository. The examples serve as benchmarks for classical control, reinforcement learning (RL), and safety certification methods (MPSC and CBF).

## Execution Pattern

Experiments in this codebase follow a standardized shell-script and Python-file pattern. The workflow typically involves:
1.  **Configuration Merging**: A `ConfigFactory` merges default YAMLs with experiment-specific overrides [examples/tutorial.md:37-43]().
2.  **Component Instantiation**: The `make` function from the registration system creates the environment and controller [examples/tutorial.md:45-59]().
3.  **Experiment Orchestration**: The `BaseExperiment` class manages the interaction loop between the environment, controller, and optional safety filter [examples/tutorial.md:65-73]().

### The Shell Script Pattern
Most examples include a `.sh` file that defines the command-line arguments:
```bash
python3 <EXPERIMENT_NAME>.py \
    --task <SYSTEM_NAME> \
    --algo <CONTROLLER> \
    --overrides ./config_overrides/<FILE>.yaml
```
Sources: [examples/tutorial.md:23-35]()

### Config Override Structure
Overrides are organized into three primary blocks:
*   `task_config`: Overrides for control frequency, constraints, disturbances, and cost functions [examples/tutorial.md:96-98]().
*   `algo_config`: Hyperparameters for the controller (e.g., `learning_rate`, `hidden_dim`, `rollout_steps`) [examples/tutorial.md:99-101]().
*   `sf_config`: Parameters for safety filters like MPSC or CBF [examples/tutorial.md:102-103]().

## Controller-Specific Examples

### Classical Control (PID, LQR, iLQR)
The PID example demonstrates cascaded control on the quadrotor. It supports custom trajectory generation via waypoints and polynomial fitting [examples/pid/pid_experiment.py:49-75]().
*   **Key File**: `examples/pid/pid_experiment.py`
*   **Interpretation**: The output includes per-step logs of actions, observations, and rewards, concluding with final metrics like RMSE and total cost [examples/pid/pid_experiment.py:113-125]().

### Reinforcement Learning (PPO, SAC, DDPG)
RL examples involve a training phase followed by evaluation.
*   **Pre-trained Models**: Many examples load pre-trained `.pt` files from a `models/` subdirectory [examples/mpsc/mpsc_experiment.py:55-59]().
*   **Configuration**: RL overrides (e.g., `ppo_quadrotor_3D.yaml`) specify `max_env_steps`, `rollout_batch_size`, and `entropy_coef` [examples/rl/config_overrides/quadrotor_3D/ppo_quadrotor_3D.yaml:1-29]().

### Safety Filters (MPSC and CBF)
Safety filter experiments compare an "Uncertified" run (controller only) against a "Certified" run (controller + safety filter) [examples/mpsc/mpsc_experiment.py:64-95]().

#### Model Predictive Safety Certification (MPSC)
MPSC examples utilize a residual learning approach.
*   **Training**: If `training=True`, the filter learns a residual model and saves it as a `.pkl` file [examples/mpsc/mpsc_experiment.py:79-87]().
*   **Visualization**: The experiment plots the state space (e.g., $\theta$ vs $\dot{\theta}$), highlighting points where the MPSC modified the original controller's action to maintain safety [examples/mpsc/mpsc_experiment.py:117-131]().

#### Control Barrier Functions (CBF)
CBF examples (specifically `cbf_nn`) demonstrate learning the barrier function.
*   **Input Blending**: The safety filter intercepts `uncertified_action` and solves a Quadratic Program (QP) to find the closest safe action [examples/cbf/cbf_experiment.py:92-99]().
*   **Visualization**: Compares certified vs. uncertified inputs and plots state trajectories relative to defined safety limits [examples/cbf/cbf_experiment.py:101-112]().

## Data Flow and Architecture Diagrams

### Experiment Initialization Flow
The following diagram illustrates how the `ConfigFactory` and `make` utilities initialize the experiment components.

| Component | Code Entity |
| :--- | :--- |
| **Config Loader** | `ConfigFactory.merge()` [examples/tutorial.md:41-42]() |
| **Environment Factory** | `registration.make(config.task, ...)` [examples/tutorial.md:49-52]() |
| **Controller Factory** | `registration.make(config.algo, ...)` [examples/tutorial.md:55-58]() |
| **Runner** | `BaseExperiment(env, ctrl)` [examples/tutorial.md:69]() |

"Config to Experiment Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserScript["Shell Script (.sh)"]
        YamlFile["YAML Overrides"]
    end

    subgraph "Code Entity Space"
        CF["ConfigFactory"]
        REG["Registry / make()"]
        ENV["BenchmarkEnv"]
        CTRL["BaseController"]
        EXP["BaseExperiment"]
    end

    UserScript -- "CLI Args" --> CF
    YamlFile -- "Merge" --> CF
    CF -- "config.task_config" --> REG
    CF -- "config.algo_config" --> REG
    REG -- "instantiates" --> ENV
    REG -- "instantiates" --> CTRL
    ENV -- "passed to" --> EXP
    CTRL -- "passed to" --> EXP
    EXP -- "run_evaluation()" --> Results["Metrics & Trajectories"]
```
Sources: [examples/tutorial.md:23-73](), [examples/mpsc/mpsc_experiment.py:27-65]()

### Safety Filter Interaction Loop
This diagram shows how the `BaseExperiment` coordinates between a `BaseController` and a `BaseSafetyFilter` during the execution loop.

| Action | Code Entity |
| :--- | :--- |
| **Proposed Action** | `ctrl.select_action(obs)` [safe_control_gym/experiments/base_experiment.py]() |
| **Safety Check** | `safety_filter.certify_action(obs, action)` [safe_control_gym/experiments/base_experiment.py]() |
| **Step** | `env.step(certified_action)` [examples/mpsc/mpsc_experiment.py:80]() |

"Safety Certification Loop"
```mermaid
sequenceDiagram
    participant EXP as "BaseExperiment"
    participant CTRL as "BaseController"
    participant SF as "BaseSafetyFilter"
    participant ENV as "BenchmarkEnv"

    EXP->>CTRL: select_action(obs)
    CTRL-->>EXP: uncertified_u
    EXP->>SF: certify_action(obs, uncertified_u)
    Note over SF: Optimization (QP/MPC)
    SF-->>EXP: certified_u
    EXP->>ENV: step(certified_u)
    ENV-->>EXP: next_obs, reward, done, info
```
Sources: [examples/mpsc/mpsc_experiment.py:64-95](), [examples/cbf/cbf_experiment.py:47-72]()

## Interpreting Output Metrics

When an experiment completes, the `BaseExperiment.run_evaluation` method returns two objects: `trajs_data` and `metrics`.

| Metric Key | Description |
| :--- | :--- |
| `rmse` | Root Mean Square Error relative to the reference trajectory. |
| `mae` | Mean Absolute Error. |
| `total_cost` | Cumulative cost as defined in `task_config.cost`. |
| `constraint_violation` | Boolean indicating if any safety constraints were breached. |
| `constraint_values` | Raw values of constraint functions (negative indicates safety). |

Sources: [examples/pid/pid_experiment.py:125](), [examples/no_controller/verbose_api.py:95-98](), [examples/mpsc/mpsc_experiment.py:95]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push.yml](.github/workflows/push.yml)
- [examples/cbf/cbf_experiment.sh](examples/cbf/cbf_experiment.sh)
- [examples/lqr/lqr_experiment.py](examples/lqr/lqr_experiment.py)
- [examples/lqr/lqr_experiment.sh](examples/lqr/lqr_experiment.sh)
- [examples/pid/pid_experiment.sh](examples/pid/pid_experiment.sh)
- [examples/rl/rl_experiment.py](examples/rl/rl_experiment.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/test_build.py](tests/test_build.py)
- [tests/test_examples/test_lqr.py](tests/test_examples/test_lqr.py)
- [tests/test_examples/test_mpc.py](tests/test_examples/test_mpc.py)
- [tests/test_examples/test_mpsc.py](tests/test_examples/test_mpsc.py)
- [tests/test_examples/test_no_controller.py](tests/test_examples/test_no_controller.py)
- [tests/test_examples/test_pid.py](tests/test_examples/test_pid.py)
- [tests/test_examples/test_rl.py](tests/test_examples/test_rl.py)

</details>



The `safe-control-gym` test suite provides a robust infrastructure for verifying the integrity of the unified benchmark. It spans from basic import "smoke tests" to complex parametrized integration tests that validate the interaction between environments, controllers, and safety filters.

## Infrastructure Overview

The testing framework is built on `pytest` and is integrated into the CI/CD pipeline. It ensures that any changes to the core dynamics or controller logic do not break existing functionality across the various supported systems (CartPole, Quadrotor 2D/3D).

### Test Components

| Component | File/Directory | Purpose |
| :--- | :--- | :--- |
| **Import Tests** | `tests/test_build.py` | Verifies that all major subpackages can be imported without errors. |
| **Example Tests** | `tests/test_examples/` | Integration tests that run shortened versions of the `examples/` scripts. |
| **CI/CD Pipeline** | `.github/workflows/push.yml` | Automates linting and testing on every push to the repository. |

## Integration with Example Scripts

The test suite heavily leverages the existing `examples/` infrastructure. Instead of re-implementing logic, the tests import the `run()` function from specific experiment scripts (e.g., `lqr_experiment.py`) and use `sys.argv` manipulation to pass configuration overrides.

### Data Flow: From Test to Experiment

The following diagram illustrates how a test case (e.g., `test_lqr`) triggers the full experiment lifecycle.

**Test Execution Flow**
```mermaid
graph TD
    subgraph "Test Space (tests/test_examples/)"
        A["test_lqr.py"] -- "sets sys.argv" --> B["run()"]
    end

    subgraph "Example Space (examples/lqr/)"
        B --> C["ConfigFactory.merge()"]
        C --> D["registration.make(env)"]
        C --> E["registration.make(ctrl)"]
        D & E --> F["BaseExperiment(env, ctrl)"]
        F --> G["experiment.run_evaluation()"]
    end

    subgraph "Output Space"
        G --> H["Metrics/Results"]
    end
```
*Sources: [tests/test_examples/test_lqr.py:5-21](), [examples/lqr/lqr_experiment.py:30-60]()*

## Parametrized Example Tests

The core of the validation logic resides in `tests/test_examples/`. These tests use `pytest.mark.parametrize` to sweep across combinations of systems, tasks, and algorithms.

### Classical Control Tests
*   **LQR/iLQR**: Validates both Linear Quadratic Regulator and iterative LQR across CartPole and Quadrotor systems [tests/test_examples/test_lqr.py:8-11]().
*   **MPC**: Tests the `mpc` and `linear_mpc` implementations [tests/test_examples/test_mpc.py:8-10]().
*   **PID**: Specifically targets quadrotor systems (2D and 3D) for stabilization and tracking [tests/test_examples/test_pid.py:8-10](). It also includes a specific test for `custom` trajectory tracking [tests/test_examples/test_pid.py:19-27]().

### Safety Filter and RL Tests
*   **MPSC**: Validates the `linear_mpsc` safety filter. It tests the filter's ability to wrap various controllers (LQR, PID, PPO, SAC) [tests/test_examples/test_mpsc.py:8-13](). Note that it explicitly skips incompatible combinations, such as PID on CartPole [tests/test_examples/test_mpsc.py:14-15]().
*   **RL**: Tests PPO, SAC, and DDPG by loading pre-trained models and running evaluation episodes [examples/rl/rl_experiment.py:53-60]().

### Test Parameter Mapping
To maintain efficiency, tests typically run for a very small number of steps or iterations compared to full experiments.

| Test Function | Parametrization (SYS) | Parametrization (ALGO) | KV Overrides |
| :--- | :--- | :--- | :--- |
| `test_lqr` | cartpole, quad_2D, quad_3D | lqr, ilqr | `max_iterations=2` |
| `test_mpc` | cartpole, quad_2D, quad_3D | mpc, linear_mpc | `max_iterations=2` |
| `test_mpsc` | cartpole, quad_2D | lqr, pid, ppo, sac | `cost_function=one_step_cost` |
| `test_pid` | quad_2D, quad_3D | pid | N/A |

*Sources: [tests/test_examples/test_lqr.py:8-21](), [tests/test_examples/test_mpc.py:8-21](), [tests/test_examples/test_mpsc.py:8-26](), [tests/test_examples/test_pid.py:8-16]()*

## GitHub Actions CI/CD Pipeline

The repository uses GitHub Actions to enforce code quality through the `Test Package Quality` workflow [ .github/workflows/push.yml:1]().

### Pipeline Stages
1.  **Environment Setup**: Initializes an `ubuntu-latest` runner with Python 3.10 [ .github/workflows/push.yml:10-16]().
2.  **Installation**: Installs the package in editable mode (`pip install -e .`) along with `pytest` [ .github/workflows/push.yml:17-23]().
3.  **Linting**: Runs `pre-commit` hooks to ensure PEP8 compliance and code formatting [ .github/workflows/push.yml:24-28]().
4.  **Unit Testing**: Executes `python -m pytest tests/` to run the full suite [ .github/workflows/push.yml:29-31]().

**CI/CD Workflow Logic**
```mermaid
graph LR
    subgraph "GitHub Actions (.github/workflows/push.yml)"
        Trigger["git push"] --> Setup["setup-python"]
        Setup --> Install["pip install -e ."]
        Install --> Lint["pre-commit run"]
        Lint --> Tests["pytest tests/"]
    end
```
*Sources: [ .github/workflows/push.yml:1-33]()*

## Adding Tests for New Controllers

To add a test for a new controller (e.g., `NewAlgo`), follow these steps:

1.  **Create an Example**: Ensure there is an `examples/new_algo/new_algo_experiment.py` script with a `run()` function that accepts standard arguments like `n_steps` and `gui` [examples/rl/rl_experiment.py:15]().
2.  **Create Test File**: Add `tests/test_examples/test_new_algo.py`.
3.  **Implement Parametrization**: Use `pytest.mark.parametrize` to define the systems and tasks to test.
4.  **Override Configuration**: Use `sys.argv` to point to the relevant YAML files in the `examples/new_algo/config_overrides/` directory [tests/test_examples/test_lqr.py:13-20]().
5.  **Limit Execution**: Set `n_steps` to a small value (e.g., 5 or 10) to keep CI runtimes low [tests/test_examples/test_mpsc.py:26]().

*Sources: [tests/test_examples/test_lqr.py:11-21](), [tests/test_examples/test_mpsc.py:13-26]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [safe_control_gym/controllers/__init__.py](safe_control_gym/controllers/__init__.py)
- [safe_control_gym/controllers/ddpg/ddpg.py](safe_control_gym/controllers/ddpg/ddpg.py)
- [safe_control_gym/controllers/lqr/ilqr.py](safe_control_gym/controllers/lqr/ilqr.py)
- [safe_control_gym/controllers/lqr/lqr.py](safe_control_gym/controllers/lqr/lqr.py)
- [safe_control_gym/controllers/lqr/lqr_utils.py](safe_control_gym/controllers/lqr/lqr_utils.py)
- [safe_control_gym/controllers/mpc/gp_mpc.py](safe_control_gym/controllers/mpc/gp_mpc.py)
- [safe_control_gym/controllers/mpc/mpc.py](safe_control_gym/controllers/mpc/mpc.py)
- [safe_control_gym/controllers/pid/pid.py](safe_control_gym/controllers/pid/pid.py)
- [safe_control_gym/controllers/ppo/ppo.py](safe_control_gym/controllers/ppo/ppo.py)
- [safe_control_gym/controllers/rarl/rap.py](safe_control_gym/controllers/rarl/rap.py)
- [safe_control_gym/controllers/rarl/rarl.py](safe_control_gym/controllers/rarl/rarl.py)
- [safe_control_gym/controllers/sac/sac.py](safe_control_gym/controllers/sac/sac.py)
- [safe_control_gym/envs/benchmark_env.py](safe_control_gym/envs/benchmark_env.py)
- [safe_control_gym/envs/constraints.py](safe_control_gym/envs/constraints.py)
- [safe_control_gym/envs/disturbances.py](safe_control_gym/envs/disturbances.py)
- [safe_control_gym/envs/gym_control/cartpole.py](safe_control_gym/envs/gym_control/cartpole.py)
- [safe_control_gym/envs/gym_pybullet_drones/base_aviary.py](safe_control_gym/envs/gym_pybullet_drones/base_aviary.py)
- [safe_control_gym/envs/gym_pybullet_drones/quadrotor.py](safe_control_gym/envs/gym_pybullet_drones/quadrotor.py)
- [safe_control_gym/experiments/base_experiment.py](safe_control_gym/experiments/base_experiment.py)
- [safe_control_gym/math_and_models/distributions.py](safe_control_gym/math_and_models/distributions.py)
- [safe_control_gym/math_and_models/neural_networks.py](safe_control_gym/math_and_models/neural_networks.py)
- [safe_control_gym/math_and_models/random_processes.py](safe_control_gym/math_and_models/random_processes.py)
- [safe_control_gym/math_and_models/symbolic_systems.py](safe_control_gym/math_and_models/symbolic_systems.py)
- [safe_control_gym/safety_filters/base_safety_filter.py](safe_control_gym/safety_filters/base_safety_filter.py)
- [safe_control_gym/safety_filters/cbf/cbf.py](safe_control_gym/safety_filters/cbf/cbf.py)
- [safe_control_gym/safety_filters/cbf/cbf_nn.py](safe_control_gym/safety_filters/cbf/cbf_nn.py)
- [safe_control_gym/safety_filters/cbf/cbf_utils.py](safe_control_gym/safety_filters/cbf/cbf_utils.py)
- [safe_control_gym/safety_filters/mpsc/linear_mpsc.py](safe_control_gym/safety_filters/mpsc/linear_mpsc.py)
- [safe_control_gym/safety_filters/mpsc/mpsc.py](safe_control_gym/safety_filters/mpsc/mpsc.py)
- [safe_control_gym/safety_filters/mpsc/mpsc_cost_function/abstract_cost.py](safe_control_gym/safety_filters/mpsc/mpsc_cost_function/abstract_cost.py)
- [safe_control_gym/safety_filters/mpsc/mpsc_cost_function/one_step_cost.py](safe_control_gym/safety_filters/mpsc/mpsc_cost_function/one_step_cost.py)
- [safe_control_gym/safety_filters/mpsc/mpsc_utils.py](safe_control_gym/safety_filters/mpsc/mpsc_utils.py)

</details>



This page provides technical definitions for domain-specific terminology, architectural components, and abbreviations used throughout the `safe-control-gym` codebase.

## Core Framework Concepts

### BenchmarkEnv
The abstract base class for all simulation environments in the library. It extends `gymnasium.Env` and adds specialized support for symbolic dynamics, constraint handling, and disturbance injection [safe_control_gym/envs/benchmark_env.py:42-87](). It manages the lifecycle of simulation steps and resets while coordinating between the control frequency (`CTRL_FREQ`) and the physics engine frequency (`PYB_FREQ`) [safe_control_gym/envs/benchmark_env.py:139-145]().

### SymbolicModel
A wrapper around CasADi symbolic expressions that represents the mathematical dynamics of an environment [safe_control_gym/math_and_models/symbolic_systems.py:13-15](). It provides methods for continuous and discrete dynamics (`fc_func`, `fd_func`) and their Jacobians (`dfdx`, `dfdu`), which are essential for optimization-based controllers like MPC and iLQR [safe_control_gym/controllers/mpc/mpc.py:144-156]().

### BaseController
The interface for all control algorithms. It defines the standard lifecycle: `select_action` for inference, `learn` for training, and `reset_before_run` for clearing internal state between episodes [safe_control_gym/controllers/base_controller.py:11-30]().

### BaseSafetyFilter
A middleware layer that sits between a controller and the environment. It implements a `certify_action` method that intercepts the controller's proposed action and modifies it if necessary to ensure safety constraints are satisfied [safe_control_gym/safety_filters/base_safety_filter.py:11-25]().

---

## Environment Terminology

### QuadType
An enumeration defining the degrees of freedom for the quadrotor environment:
*   `ONE_D`: Vertical movement only (z-axis).
*   `TWO_D`: Planar movement in the x-z plane.
*   `THREE_D`: Full 6-DOF movement [safe_control_gym/envs/gym_pybullet_drones/quadrotor_utils.py:10-14]().

### Cost and Task
*   **Cost**: Specifies the reward structure, typically `RL_REWARD` (weighted quadratic with exponential scaling) or `QUADRATIC` (standard $x^T Q x + u^T R u$) [safe_control_gym/envs/benchmark_env.py:21-26]().
*   **Task**: Defines the objective, either `STABILIZATION` (remain at a fixed point) or `TRAJ_TRACKING` (follow a time-varying reference) [safe_control_gym/envs/benchmark_env.py:28-33]().

### Constraints
Objects representing safety boundaries $g(x, u) \leq 0$.
*   **LinearConstraint**: Constraints of the form $Ax + Bu \leq b$.
*   **BoundedConstraint**: Box constraints on states or inputs [safe_control_gym/envs/constraints.py:21-32]().
*   **ConstraintList**: A container that aggregates multiple constraints and provides a unified `is_violated` check [safe_control_gym/envs/constraints.py:238-250]().

### Disturbances
External perturbations applied to the system.
*   **WhiteNoise**: Additive Gaussian noise.
*   **StepDisturbance**: A constant offset applied after a specific time.
*   **ImpulseDisturbance**: A high-magnitude force applied for a single timestep [safe_control_gym/envs/disturbances.py:10-25]().

**Diagram: Environment Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Physical Goal"]
        B["Safety Rules"]
        C["Wind/Noise"]
    end

    subgraph "Code Entity Space"
        A --> D["BenchmarkEnv.TASK_INFO"]
        B --> E["ConstraintList"]
        C --> F["DisturbanceList"]
        
        D --> G["SymbolicModel.X_GOAL"]
        E --> H["Constraint.get_value()"]
        F --> I["BenchmarkEnv._apply_disturbances()"]
    end
```
**Sources:** [safe_control_gym/envs/benchmark_env.py:42-87](), [safe_control_gym/envs/constraints.py:21-32](), [safe_control_gym/envs/disturbances.py:10-25]()

---

## Controller & Safety Filter Concepts

### MPSC (Model Predictive Safety Certification)
A safety filter based on "Tube MPC". It uses a nominal model and an error bound to ensure that the system remains within a "safe tube" around a planned trajectory [safe_control_gym/safety_filters/mpsc/linear_mpsc.py:25-45](). It utilizes a Robust Positive Invariant (RPI) set to guarantee recursive feasibility [safe_control_gym/safety_filters/mpsc/mpsc_utils.py:15-30]().

### GP-MPC (Gaussian Process MPC)
An MPC variant that uses a Gaussian Process to model the residual error between the `SymbolicModel` and the actual observed dynamics [safe_control_gym/controllers/mpc/gp_mpc.py:41-75](). It uses **FITC** (Fully Independent Training Conditional) for sparse GP approximation to maintain real-time performance [safe_control_gym/controllers/mpc/gp_mpc.py:10-15]().

### CBF (Control Barrier Functions)
A safety filter that uses a Lyapunov-like function $h(x)$ to define a safe set $\mathcal{C} = \{x | h(x) \geq 0\}$. It solves a Quadratic Program (QP) at every step to find the minimal action modification that satisfies the CBF condition $\dot{h}(x, u) \geq -\alpha(h(x))$ [safe_control_gym/safety_filters/cbf/cbf.py:20-40]().

### RARL & RAP
*   **RARL (Robust Adversarial RL)**: A framework where a "protagonist" agent learns to complete a task while an "adversary" agent learns to apply disturbances that cause the protagonist to fail [safe_control_gym/controllers/rarl/rarl.py:15-35]().
*   **RAP (Robust Adversarial Populations)**: An extension of RARL using populations of adversaries to improve robustness against a wider range of perturbations [safe_control_gym/controllers/rarl/rap.py:15-30]().

**Diagram: Action Certification Pipeline**
```mermaid
graph LR
    subgraph "Controller Space"
        A["BaseController.select_action()"]
    end

    subgraph "Safety Filter Space"
        B["BaseSafetyFilter.certify_action()"]
        C["Optimization Solver (CasADi/OSQP)"]
        B <--> C
    end

    subgraph "Environment Space"
        D["BenchmarkEnv.step()"]
    end

    A -- "Proposed u" --> B
    B -- "Certified u_safe" --> D
```
**Sources:** [safe_control_gym/experiments/base_experiment.py:123-127](), [safe_control_gym/safety_filters/base_safety_filter.py:11-25](), [safe_control_gym/controllers/base_controller.py:83-92]()

---

## Technical Abbreviations

| Abbreviation | Full Name | Definition / Code Pointer |
| :--- | :--- | :--- |
| **LQR** | Linear Quadratic Regulator | Optimal control for linear systems with quadratic cost [safe_control_gym/controllers/lqr/lqr.py:8-12](). |
| **iLQR** | Iterative LQR | Extension of LQR to nonlinear systems via iterative linearization [safe_control_gym/controllers/lqr/ilqr.py:16-31](). |
| **MPC** | Model Predictive Control | Optimization-based control over a sliding time horizon [safe_control_gym/controllers/mpc/mpc.py:16-33](). |
| **PPO** | Proximal Policy Optimization | On-policy RL algorithm using clipped surrogate objectives [safe_control_gym/controllers/ppo/ppo.py:32-43](). |
| **SAC** | Soft Actor-Critic | Off-policy RL algorithm maximizing entropy for exploration [safe_control_gym/controllers/sac/sac.py:15-30](). |
| **GAE** | Generalized Advantage Est. | Method for reducing variance in policy gradient advantage estimates [safe_control_gym/controllers/ppo/ppo_utils.py:22-25](). |
| **URDF** | Unified Robot Description Format | XML format used by PyBullet to define robot geometry and mass [safe_control_gym/envs/gym_control/cartpole.py:66-70](). |
| **RPM** | Revolutions Per Minute | Unit for quadrotor motor speed; converted to thrust via $k_f$ [safe_control_gym/envs/gym_pybullet_drones/quadrotor_utils.py:19-22](). |

**Sources:** [safe_control_gym/controllers/lqr/lqr.py:8-12](), [safe_control_gym/controllers/mpc/mpc.py:16-33](), [safe_control_gym/controllers/ppo/ppo.py:32-43](), [safe_control_gym/envs/gym_pybullet_drones/quadrotor_utils.py:19-22]()