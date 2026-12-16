<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/safe-control-gym · page 2 Simulation Environments · fetched 2026-12-07 -->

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

