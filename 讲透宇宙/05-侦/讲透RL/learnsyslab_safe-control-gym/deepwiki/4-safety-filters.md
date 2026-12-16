<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/safe-control-gym · page 4 Safety Filters · fetched 2026-12-07 -->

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

