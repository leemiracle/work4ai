<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/safe-control-gym · page 3 Controllers · fetched 2026-12-07 -->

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

