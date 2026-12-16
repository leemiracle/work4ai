<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/safe-control-gym · page 6 Experiment Infrastructure · fetched 2026-12-07 -->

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

