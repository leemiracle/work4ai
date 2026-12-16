<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/safe-control-gym · page 1 Overview · fetched 2026-12-07 -->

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

