<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/safe-control-gym · page 8 Glossary · fetched 2026-12-07 -->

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