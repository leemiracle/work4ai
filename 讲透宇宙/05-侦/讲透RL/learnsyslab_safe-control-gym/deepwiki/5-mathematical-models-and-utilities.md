<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/safe-control-gym · page 5 Mathematical Models and Utilities · fetched 2026-12-07 -->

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

