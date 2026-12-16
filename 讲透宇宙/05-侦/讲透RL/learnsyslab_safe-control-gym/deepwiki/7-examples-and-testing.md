<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/safe-control-gym · page 7 Examples and Testing · fetched 2026-12-07 -->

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

