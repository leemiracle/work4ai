<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/nni · page 4 Experiment Management · fetched 2026-11-19 -->

# Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nni/experiment/config/base.py](nni/experiment/config/base.py)
- [nni/experiment/config/convert.py](nni/experiment/config/convert.py)
- [nni/experiment/config/experiment_config.py](nni/experiment/config/experiment_config.py)
- [nni/experiment/experiment.py](nni/experiment/experiment.py)
- [nni/experiment/launcher.py](nni/experiment/launcher.py)
- [nni/experiment/management.py](nni/experiment/management.py)
- [nni/recoverable.py](nni/recoverable.py)
- [nni/runtime/log.py](nni/runtime/log.py)
- [nni/runtime/msg_dispatcher.py](nni/runtime/msg_dispatcher.py)
- [nni/tools/nnictl/launcher.py](nni/tools/nnictl/launcher.py)
- [nni/tuner.py](nni/tuner.py)
- [test/ut/experiment/assets/trial_sklearn.py](test/ut/experiment/assets/trial_sklearn.py)
- [test/ut/experiment/test_config_base.py](test/ut/experiment/test_config_base.py)
- [test/ut/experiment/test_experiment.py](test/ut/experiment/test_experiment.py)
- [ts/nni_manager/.mocharc.json](ts/nni_manager/.mocharc.json)
- [ts/nni_manager/package.json](ts/nni_manager/package.json)
- [ts/nni_manager/test/core/nnimanager.test.ts](ts/nni_manager/test/core/nnimanager.test.ts)
- [ts/nni_manager/test/extensions/experimentManager.test.ts](ts/nni_manager/test/extensions/experimentManager.test.ts)
- [ts/nni_manager/test/mock/trainingService.ts](ts/nni_manager/test/mock/trainingService.ts)
- [ts/webui/package.json](ts/webui/package.json)
- [ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx](ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx)
- [ts/webui/src/components/nav/slideNav/NNItabs.tsx](ts/webui/src/components/nav/slideNav/NNItabs.tsx)
- [ts/webui/src/index.tsx](ts/webui/src/index.tsx)
- [ts/webui/src/static/model/localStorage.ts](ts/webui/src/static/model/localStorage.ts)
- [ts/webui/src/static/model/searchspace.ts](ts/webui/src/static/model/searchspace.ts)
- [ts/webui/src/static/style/nav/slideNavBtns.scss](ts/webui/src/static/style/nav/slideNavBtns.scss)

</details>



## Overview

This document covers the management of NNI experiments - the process of creating, configuring, running, monitoring, and controlling hyperparameter optimization experiments. Experiment management encompasses the full lifecycle of experiments from initialization to completion, including features like resuming interrupted experiments and visualizing results.

For information about specific training services, refer to [Training Services](#2.2).
For details on WebUI visualization, see [Web UI](#2.3).

## Experiment Lifecycle

```mermaid
flowchart TD
    subgraph "User Actions"
        Create["Create Experiment"]
        Configure["Configure Parameters"]
        Start["Start Experiment"]
        Monitor["Monitor Progress"]
        Update["Update Experiment"]
        Stop["Stop Experiment"]
        Resume["Resume Experiment"]
        View["View Results"]
    end

    subgraph "System States"
        Init["INITIALIZED"]
        Running["RUNNING"]
        NoMore["NO_MORE_TRIAL"]
        Stopping["STOPPING"]
        Stopped["STOPPED"]
        Viewing["VIEWED"]
        Error["ERROR"]
    end

    Create --> Configure
    Configure --> Start
    Start --> Init
    Init --> Running
    Running --> |"Max trials reached"| NoMore
    Running --> |"User stop"| Stopping
    NoMore --> Stopping
    Stopping --> Stopped
    Running --> |"Error occurs"| Error
    Stopped --> Resume
    Resume --> Running
    Stopped --> View
    View --> Viewing
```

The diagram above shows the lifecycle of an NNI experiment. Experiments can be created via Python API or command-line interface, configured with parameters, started, monitored, stopped, resumed, and viewed.

Sources: [nni/experiment/experiment.py:46-398](), [nni/tools/nnictl/launcher.py:19-130]()

## Key Components

```mermaid
graph TD
    subgraph "User Interface"
        PyAPI["Python API\n(Experiment class)"]
        CLI["Command Line Interface\n(nnictl)"]
    end

    subgraph "Core Components"
        ExpConfig["ExperimentConfig"]
        Launcher["Experiment Launcher"]
        NNIManager["NNI Manager"]
        MsgDispatcher["Message Dispatcher"]
    end

    subgraph "Execution Environment"
        TrainingService["Training Services"]
        Tuner["Tuner/Assessor"]
        Storage["Experiment Storage"]
        Trials["Trial Jobs"]
    end

    PyAPI --> ExpConfig
    CLI --> ExpConfig
    PyAPI --> Launcher
    CLI --> Launcher
    
    ExpConfig --> Launcher
    Launcher --> NNIManager
    NNIManager --> TrainingService
    NNIManager --> Tuner
    NNIManager --> MsgDispatcher
    
    TrainingService --> Trials
    Tuner --> MsgDispatcher
    MsgDispatcher --> Tuner
    NNIManager --> Storage
```

Sources: [nni/experiment/experiment.py:46-398](), [nni/experiment/launcher.py:87-156](), [nni/runtime/msg_dispatcher.py:69-257]()

## Experiment Configuration

NNI experiments are configured through the `ExperimentConfig` class, which specifies all settings for an experiment including:

| Parameter | Description |
|-----------|-------------|
| experiment_name | Name of the experiment (optional) |
| search_space | Search space definition for hyperparameters |
| trial_command | Command to execute for each trial |
| trial_code_directory | Directory containing the trial code |
| trial_concurrency | Number of trials to run simultaneously |
| trial_gpu_number | GPUs per trial (optional) |
| max_experiment_duration | Maximum experiment duration (e.g., "1h") |
| max_trial_number | Maximum number of trials to run |
| tuner | Tuner configuration |
| assessor | Assessor configuration (optional) |
| training_service | Training service (local, remote, etc.) |

Configuration can be provided either through YAML files or programmatically:

```python
# Example of programmatic configuration
experiment = Experiment('local')
experiment.config.trial_command = 'python trial.py'
experiment.config.trial_code_directory = '.'
experiment.config.search_space = {'lr': {'_type': 'uniform', '_value': [0.0001, 0.1]}}
experiment.config.tuner.name = 'TPE'
experiment.config.max_trial_number = 100
experiment.config.trial_concurrency = 2
```

Sources: [nni/experiment/config/experiment_config.py:26-203](), [nni/experiment/config/base.py:20-286]()

## Creating and Running Experiments

### Python API

```python
# Create experiment
experiment = Experiment('local')  # Or pass an ExperimentConfig object
experiment.config.trial_command = 'python trial.py'
experiment.config.trial_code_directory = '.'
experiment.config.search_space = {...}
experiment.config.tuner.name = 'Random'
experiment.config.max_trial_number = 10
experiment.config.trial_concurrency = 2

# Run experiment
experiment.run()  # Blocking call until experiment finishes
# Or
experiment.start()  # Non-blocking call
```

### Command Line Interface

```bash
# Create experiment
nnictl create --config config.yml

# Run in foreground
nnictl create --config config.yml --foreground
```

Sources: [nni/experiment/experiment.py:214-236](), [nni/tools/nnictl/launcher.py:19-85]()

## Experiment Storage Structure

NNI experiments are stored in the directory specified by `experiment_working_directory` (defaults to `~/nni-experiments`):

```mermaid
graph TD
    subgraph "Experiment Directory Structure"
        RootDir["~/nni-experiments/"]
        ExpDir["<experiment_id>/"]
        LogDir["log/"]
        DBDir["db/"]
        
        RootDir --> ExpDir
        ExpDir --> LogDir
        ExpDir --> DBDir
        
        LogDir --> ExpLog["experiment.log"]
        LogDir --> ManLog["nnimanager.log"]
        LogDir --> DispLog["dispatcher.log"]
        
        DBDir --> SQLiteDB["nni.sqlite"]
    end
```

The SQLite database stores experiment metadata, trial job information, and metrics. Log files record detailed information about the experiment execution.

Sources: [nni/experiment/launcher.py:106-113](), [nni/runtime/log.py:116-145]()

## Managing Running Experiments

Once an experiment is running, you can:

1. **Monitor progress** via Web UI or API:
   ```python
   # Get experiment status
   status = experiment.get_status()
   
   # Get trial jobs
   trial_jobs = experiment.list_trial_jobs()
   
   # Get job statistics
   stats = experiment.get_job_statistics()
   ```

2. **Update experiment parameters**:
   ```python
   # Update trial concurrency
   experiment.update_trial_concurrency(4)
   
   # Update max trial number
   experiment.update_max_trial_number(200)
   
   # Update search space
   experiment.update_search_space(new_search_space)
   ```

3. **Stop the experiment**:
   ```python
   experiment.stop()
   ```

Sources: [nni/experiment/experiment.py:404-617](), [nni/experiment/rest.py]()

## Resuming and Viewing Experiments

NNI allows resuming stopped experiments and viewing experiment results without continuing the experiment:

```python
# Resume an experiment - continue running more trials
experiment = Experiment(None, id='existing_experiment_id')
experiment.resume()

# View an experiment - examine results without running more trials
experiment = Experiment(None, id='existing_experiment_id')
experiment.view()
```

Via command line:

```bash
# Resume an experiment
nnictl resume <experiment_id>

# View an experiment
nnictl view <experiment_id>
```

The key difference:
- **Resume**: Restarts the NNI manager to continue running more trials
- **View**: Starts the manager in read-only mode, allowing access to results without running new trials

Sources: [nni/experiment/experiment.py:328-402](), [nni/tools/nnictl/launcher.py:86-130]()

## Checkpoint Mechanism

NNI implements a checkpoint mechanism to support resuming experiments:

1. **save_checkpoint()**: Called when stopping an experiment, preserves the experiment state
2. **load_checkpoint()**: Called when resuming an experiment, restores the experiment state
3. **has_checkpoint()**: Checks if a checkpoint exists for the experiment

When an experiment is resumed:
1. The experiment configuration is loaded from the checkpoint
2. The NNI manager is started with the restored state
3. The experiment continues from where it left off

Sources: [nni/experiment/experiment.py:251-267](), [nni/experiment/experiment.py:268-298](), [nni/recoverable.py:9-52]()

## Web UI Integration

Experiments can be monitored and managed through the Web UI, which provides:

1. **Overview**: Experiment status, trial statistics, top trials
2. **Trial Details**: Detailed information about each trial
3. **Visualization**: Graphs showing parameter relationships and performance

The Web UI is served at `http://<nni_manager_ip>:<port>` (default: http://localhost:8080).

```mermaid
graph LR
    subgraph "NNI Experiment Management"
        NNIManager["NNI Manager\n(ts/nni_manager)"]
        RESTServer["REST Server"]
        WebUI["Web UI\n(ts/webui)"]
        
        NNIManager --- RESTServer
        RESTServer --- WebUI
    end
    
    User["User"] --- |"http://localhost:8080"| WebUI
```

Through the Web UI, users can:
- View experiment status and progress
- Check trial details and performance
- Compare different trials
- Visualize hyperparameter importance
- Add customized trials manually

Sources: [ts/webui/src/index.tsx:1-41](), [ts/webui/package.json:1-116]()

## Summary

NNI's experiment management system provides a comprehensive set of features for the entire lifecycle of hyperparameter optimization experiments:

1. **Configuration**: Flexible experiment setup through YAML or Python API
2. **Execution**: Running trials on various platforms with customizable concurrency
3. **Monitoring**: Real-time tracking of experiment progress
4. **Control**: Updating parameters, adding trials, early stopping
5. **Persistence**: Checkpoint mechanism for resuming experiments
6. **Visualization**: Web UI for result analysis and comparison

By leveraging these capabilities, users can efficiently manage large-scale hyperparameter optimization experiments while maintaining full control over the process.

---

