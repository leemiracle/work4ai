<!-- source: DeepWiki mcp.deepwiki.com · repo ray-project/ray · page 7 Ray Tune · fetched 2026-11-13 -->

# Ray Tune

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vale.ini](.vale.ini)
- [.vale/styles/Core/Capitalization.yml](.vale/styles/Core/Capitalization.yml)
- [.vale/styles/Core/Terms.yml](.vale/styles/Core/Terms.yml)
- [.vale/styles/Google/WordList.yml](.vale/styles/Google/WordList.yml)
- [.vale/styles/KubeRay/Terms.yml](.vale/styles/KubeRay/Terms.yml)
- [.vale/styles/RLlib/Terms.yml](.vale/styles/RLlib/Terms.yml)
- [.vale/styles/Ray/PermitVerbs.yml](.vale/styles/Ray/PermitVerbs.yml)
- [.vale/styles/Ray/Terms.yml](.vale/styles/Ray/Terms.yml)
- [.vale/styles/Ray/TimeRelative.yml](.vale/styles/Ray/TimeRelative.yml)
- [.vale/styles/Tune/Capitalization.yml](.vale/styles/Tune/Capitalization.yml)
- [.vale/styles/Tune/Terms.yml](.vale/styles/Tune/Terms.yml)
- [.vale/styles/config/vocabularies/Core/accept.txt](.vale/styles/config/vocabularies/Core/accept.txt)
- [.vale/styles/config/vocabularies/General/accept.txt](.vale/styles/config/vocabularies/General/accept.txt)
- [.vale/styles/config/vocabularies/KubeRay/accept.txt](.vale/styles/config/vocabularies/KubeRay/accept.txt)
- [.vale/styles/config/vocabularies/Train/accept.txt](.vale/styles/config/vocabularies/Train/accept.txt)
- [.vale/styles/config/vocabularies/Tune/accept.txt](.vale/styles/config/vocabularies/Tune/accept.txt)
- [doc/source/core/fault-tolerance/actors.md](doc/source/core/fault-tolerance/actors.md)
- [doc/source/core/fault-tolerance/gcs.md](doc/source/core/fault-tolerance/gcs.md)
- [doc/source/core/fault-tolerance/index.md](doc/source/core/fault-tolerance/index.md)
- [doc/source/core/fault-tolerance/nodes.md](doc/source/core/fault-tolerance/nodes.md)
- [doc/source/core/fault-tolerance/objects.md](doc/source/core/fault-tolerance/objects.md)
- [doc/source/core/fault-tolerance/tasks.md](doc/source/core/fault-tolerance/tasks.md)
- [doc/source/core/scheduling/index.md](doc/source/core/scheduling/index.md)
- [doc/source/core/scheduling/labels.md](doc/source/core/scheduling/labels.md)
- [doc/source/core/scheduling/placement-group.md](doc/source/core/scheduling/placement-group.md)
- [doc/source/rllib/doc_code/rllib_on_ray_readme.py](doc/source/rllib/doc_code/rllib_on_ray_readme.py)

</details>



Ray Tune is a distributed hyperparameter optimization (HPO) framework built on Ray. It provides a unified interface for scaling hyperparameter search, supporting various search algorithms (e.g., Bayesian Optimization, HyperOpt) and scheduling strategies (e.g., ASHA, PBT) to efficiently manage cluster resources and trial lifecycles.

## Tuner API and Experiment Definition

The primary entry point for Ray Tune is the `Tuner` class (`ray.tune.Tuner`), which orchestrates the tuning process by taking a `Trainable` (the function or class to optimize) and a `param_space` (the search space) [doc/source/conf.py:113](). The `Tuner` internally manages the conversion of user inputs into an experiment specification that encapsulates the HPO run.

### Core Configuration Entities
*   **`RunConfig`**: Defines runtime configurations for individual trials, including storage paths, checkpointing policies, and failure handling.
*   **`TuneConfig`**: Specifies HPO-specific settings such as the optimization metric, mode (`min`/`max`), search algorithm, scheduler, and the number of samples to draw.
*   **`Trial`**: Represents a single execution of a `Trainable` with a specific hyperparameter configuration. It tracks its own state (`PENDING`, `RUNNING`, `TERMINATED`, `ERROR`) and resource requirements.

**Tuner Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCode["UserScript/Tuner.fit()"]
        Space["HyperparameterSearchSpace"]
    end

    subgraph "Code Entity Space"
        Tuner["ray.tune.Tuner"]
        TC["ray.tune.execution.tune_controller.TuneController"]
        Exp["ray.tune.experiment.Experiment"]
        TrialObj["ray.tune.experiment.trial.Trial"]
    end

    UserCode --> Tuner
    Space --> Exp
    Tuner --> TC
    Exp --> TC
    TC --> TrialObj
```
Sources: [doc/source/conf.py:113](), [python/ray/air/config.py:100-110]()

## Execution Engine and Trial Management

The execution of a Tune experiment is driven by the `TuneController`. It manages the main event loop, interacting with the Ray cluster to request resources and launch trials as Ray Actors.

The `TuneController` handles:
1.  **Trial Lifecycle**: Transitioning trials through states and managing actor placement.
2.  **Experiment Persistence**: Periodically saving the experiment state to allow for restoration after driver failures.
3.  **Result Reporting**: Aggregating metrics reported by trials via `tune.report()` and passing them to schedulers.

For a detailed deep dive into the execution loop, trial lifecycle management, result reporting, and integration with Ray Train trainables, see **[Tune Execution and Trial Management](#7.1)**.

Sources: [doc/source/conf.py:113](), [python/ray/air/config.py:27-35]()

## Search Algorithms and Schedulers

Ray Tune decouples the generation of hyperparameter configurations from the scheduling of trial execution. Search algorithms implement the logic to suggest new configurations, while schedulers decide when to stop, pause, or exploit trials based on intermediate performance.

**Search and Schedule Interaction**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAlgo["SearchStrategyAndEarlyStoppingPolicy"]
    end

    subgraph "Code Entity Space"
        SA["ray.tune.search.SearchAlgorithm"]
        TS["ray.tune.schedulers.TrialScheduler"]
        TC["ray.tune.execution.tune_controller.TuneController"]
        Trial["ray.tune.experiment.trial.Trial"]
    end

    UserAlgo --> SA
    UserAlgo --> TS
    SA -->|"suggests config"| TC
    TC -->|"launches"| Trial
    Trial -->|"reports metrics"| TC
    TC -->|"notifies"| TS
    TS -->|"stop/pause/resume"| TC
```
Sources: [doc/source/conf.py:113](), [python/ray/air/config.py:32-33]()

For details on Tune's search algorithm integrations (Optuna, HyperOpt, BayesOpt, Ax, BOHB), trial schedulers (ASHA, PBT, HyperBand, MedianStopping), the search space definition API, and the `ConcurrencyLimiter` pattern, see **[Search Algorithms and Schedulers](#7.2)**.

Sources: [doc/source/conf.py:113](), [python/ray/air/config.py:32-33]()

## Experiment Management and Restoration

Tune provides robust support for experiment management, including logging, checkpointing, and fault tolerance.

| Component | Description | Reference |
| :--- | :--- | :--- |
| **ExperimentAnalysis** | Utilities to analyze results, find the best trial, and load metrics dataframes. | [doc/source/conf.py:113]() |
| **JobManager** | Manages the lifecycle of the Tune driver job and supervisor actors. | [python/ray/dashboard/modules/job/job_manager.py:57]() |
| **JobSupervisor** | Ray actor responsible for setting up environment and executing the entrypoint. | [python/ray/dashboard/modules/job/job_supervisor.py:57]() |
| **GcsClient** | Used for persisting experiment state and internal KV storage. | [python/ray/tests/test_gcs_utils.py:46]() |

Sources: [python/ray/dashboard/modules/job/job_manager.py:57-88](), [python/ray/dashboard/modules/job/job_supervisor.py:57-79](), [python/ray/tests/test_gcs_utils.py:43-68]()

---

