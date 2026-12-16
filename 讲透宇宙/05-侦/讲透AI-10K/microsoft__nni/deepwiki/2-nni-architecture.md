<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/nni · page 2 NNI Architecture · fetched 2026-11-19 -->

# NNI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nni/recoverable.py](nni/recoverable.py)
- [nni/runtime/command_channel/__init__.py](nni/runtime/command_channel/__init__.py)
- [nni/runtime/msg_dispatcher.py](nni/runtime/msg_dispatcher.py)
- [nni/tools/nnictl/legacy_launcher.py](nni/tools/nnictl/legacy_launcher.py)
- [nni/tuner.py](nni/tuner.py)
- [ts/nni_manager/.mocharc.json](ts/nni_manager/.mocharc.json)
- [ts/nni_manager/common/command_channel/http.ts](ts/nni_manager/common/command_channel/http.ts)
- [ts/nni_manager/common/command_channel/interface.ts](ts/nni_manager/common/command_channel/interface.ts)
- [ts/nni_manager/common/globals/arguments.ts](ts/nni_manager/common/globals/arguments.ts)
- [ts/nni_manager/common/globals/index.ts](ts/nni_manager/common/globals/index.ts)
- [ts/nni_manager/common/globals/rest.ts](ts/nni_manager/common/globals/rest.ts)
- [ts/nni_manager/common/globals/shutdown.ts](ts/nni_manager/common/globals/shutdown.ts)
- [ts/nni_manager/common/globals/unittest.ts](ts/nni_manager/common/globals/unittest.ts)
- [ts/nni_manager/common/log.ts](ts/nni_manager/common/log.ts)
- [ts/nni_manager/common/manager.ts](ts/nni_manager/common/manager.ts)
- [ts/nni_manager/common/shellUtils.ts](ts/nni_manager/common/shellUtils.ts)
- [ts/nni_manager/common/trial_keeper/main.ts](ts/nni_manager/common/trial_keeper/main.ts)
- [ts/nni_manager/common/utils.ts](ts/nni_manager/common/utils.ts)
- [ts/nni_manager/config/aml/amlUtil.py](ts/nni_manager/config/aml/amlUtil.py)
- [ts/nni_manager/core/nnimanager.ts](ts/nni_manager/core/nnimanager.ts)
- [ts/nni_manager/main.ts](ts/nni_manager/main.ts)
- [ts/nni_manager/package.json](ts/nni_manager/package.json)
- [ts/nni_manager/rest_server/index.ts](ts/nni_manager/rest_server/index.ts)
- [ts/nni_manager/rest_server/restHandler.ts](ts/nni_manager/rest_server/restHandler.ts)
- [ts/nni_manager/test/common/command_channel/http.test.ts](ts/nni_manager/test/common/command_channel/http.test.ts)
- [ts/nni_manager/test/common/command_channel/websocket.test.ts](ts/nni_manager/test/common/command_channel/websocket.test.ts)
- [ts/nni_manager/test/common/globals_arguments.test.ts](ts/nni_manager/test/common/globals_arguments.test.ts)
- [ts/nni_manager/test/common/globals_log_stream.test.ts](ts/nni_manager/test/common/globals_log_stream.test.ts)
- [ts/nni_manager/test/common/globals_shutdown.test.ts](ts/nni_manager/test/common/globals_shutdown.test.ts)
- [ts/nni_manager/test/common/logging.test.ts](ts/nni_manager/test/common/logging.test.ts)
- [ts/nni_manager/test/common/shell_utils.test.ts](ts/nni_manager/test/common/shell_utils.test.ts)
- [ts/nni_manager/test/core/nnimanager.test.ts](ts/nni_manager/test/core/nnimanager.test.ts)
- [ts/nni_manager/test/extensions/experimentManager.test.ts](ts/nni_manager/test/extensions/experimentManager.test.ts)
- [ts/nni_manager/test/mock/trainingService.ts](ts/nni_manager/test/mock/trainingService.ts)
- [ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts](ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts)
- [ts/nni_manager/test/rest_server/rest_server.test.ts](ts/nni_manager/test/rest_server/rest_server.test.ts)
- [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts](ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts](ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts)
- [ts/nni_manager/training_service/local/gpuScheduler.ts](ts/nni_manager/training_service/local/gpuScheduler.ts)
- [ts/nni_manager/training_service/local/localTrainingService.ts](ts/nni_manager/training_service/local/localTrainingService.ts)
- [ts/nni_manager/training_service/remote_machine/gpuScheduler.ts](ts/nni_manager/training_service/remote_machine/gpuScheduler.ts)
- [ts/nni_manager/training_service/reusable/aml/amlClient.ts](ts/nni_manager/training_service/reusable/aml/amlClient.ts)
- [ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts](ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts)
- [ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/routerTrainingService.ts](ts/nni_manager/training_service/reusable/routerTrainingService.ts)
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts](ts/nni_manager/training_service/reusable/trialDispatcher.ts)
- [ts/webui/package.json](ts/webui/package.json)
- [ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx](ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx)
- [ts/webui/src/components/nav/slideNav/NNItabs.tsx](ts/webui/src/components/nav/slideNav/NNItabs.tsx)
- [ts/webui/src/index.tsx](ts/webui/src/index.tsx)
- [ts/webui/src/static/model/localStorage.ts](ts/webui/src/static/model/localStorage.ts)
- [ts/webui/src/static/model/searchspace.ts](ts/webui/src/static/model/searchspace.ts)
- [ts/webui/src/static/style/nav/slideNavBtns.scss](ts/webui/src/static/style/nav/slideNavBtns.scss)

</details>



This document provides a comprehensive overview of the architecture of Neural Network Intelligence (NNI), explaining how the system's components interact to enable automated machine learning experimentation. For detailed information on NNI features and usage, see [NNI Overview](#1), and for installation instructions, see [Installation Guide](#1.1).

## System Overview

NNI (Neural Network Intelligence) is an automated machine learning toolkit designed to help users automate feature engineering, neural architecture search, hyperparameter tuning, and model compression. The system uses a modular architecture that separates concerns between experiment management, hyperparameter tuning, and training execution.

```mermaid
graph TD
    User(["User"]) --> |"uses"| CLI["nnictl CLI"]
    User --> |"views"| WebUI["Web UI"]
    CLI --> |"manages"| NNIManager["NNI Manager"]
    WebUI --> |"REST API"| RestServer["REST Server"]
    RestServer --> |"forwards requests"| NNIManager
    NNIManager <--> |"command channel"| Tuner["Tuner/Assessor"]
    NNIManager --> |"submits jobs"| TrainingService["Training Service"]
    TrainingService --> |"executes"| Trials["Trial Jobs"]
    Trials --> |"report metrics"| NNIManager
    NNIManager --> |"stores data"| DataStore["Data Store"]
```

*System Architecture Overview*

Sources: [ts/nni_manager/core/nnimanager.ts:34-1403](). [ts/nni_manager/main.ts:1-87](). [ts/webui/src/index.tsx:1-41]().

## Core Components

### NNI Manager

The NNI Manager is the central controller that orchestrates the entire experiment lifecycle. It serves as the bridge between the user interface, tuning algorithms, and training platforms.

Key responsibilities:
- Managing experiment lifecycle (start, stop, resume)
- Communicating with tuners/assessors to get hyperparameter suggestions
- Scheduling and tracking trial jobs through training services
- Collecting metrics from trials and forwarding them to tuners
- Maintaining experiment state and configuration

The NNI Manager follows a state-driven approach, where the experiment transitions through various states: INITIALIZED → RUNNING → NO_MORE_TRIAL → DONE (or ERROR, STOPPED if terminated).

```mermaid
stateDiagram-v2
    [*] --> INITIALIZED: startExperiment
    INITIALIZED --> RUNNING: run
    RUNNING --> NO_MORE_TRIAL: maxTrialNum/Duration reached
    RUNNING --> TUNER_NO_MORE_TRIAL: tuner has no more suggestions
    NO_MORE_TRIAL --> DONE: all trials finished
    TUNER_NO_MORE_TRIAL --> DONE: all trials finished
    RUNNING --> STOPPING: stopExperiment
    STOPPING --> STOPPED: cleanUp completed
    RUNNING --> ERROR: error occurs
    NO_MORE_TRIAL --> ERROR: error occurs
    TUNER_NO_MORE_TRIAL --> ERROR: error occurs
```

*NNI Manager State Transitions*

Sources: [ts/nni_manager/core/nnimanager.ts:34-121](). [ts/nni_manager/core/nnimanager.ts:754-774]().

### Training Services

Training Services abstract the environments where trial jobs are executed. NNI supports multiple training platforms, including:

- **Local**: Runs trials on the local machine
- **Remote**: Executes trials on remote machines accessible via SSH
- **Kubeflow**: Deploys and manages trials on Kubernetes with Kubeflow
- **FrameworkController**: Uses FrameworkController on Kubernetes for trial management
- **AML (Azure Machine Learning)**: Leverages Azure ML for training
- **DLC (Deep Learning Container)**: Uses containerized environments

The Training Service is responsible for:
- Creating and managing execution environments
- Submitting trial jobs to the environments
- Monitoring trial job status and collecting results
- Cleaning up resources after trial completion

```mermaid
graph TD
    TrainingService["TrainingService Interface"] --> LocalTS["LocalTrainingService"]
    TrainingService --> RemoteTS["RemoteEnvironmentService"]
    TrainingService --> KubeflowTS["KubeflowTrainingService"]
    TrainingService --> FrameworkTS["FrameworkControllerTrainingService"]
    TrainingService --> AMLTS["AMLEnvironmentService"]
    TrainingService --> RouterTS["RouterTrainingService"]
    RouterTS --> TrialDispatcher["TrialDispatcher"]
    
    TrialDispatcher --> EnvironmentService["EnvironmentService"]
    EnvironmentService --> LocalEnv["LocalEnvironmentService"]
    EnvironmentService --> RemoteEnv["RemoteEnvironmentService"]
    EnvironmentService --> KubeflowEnv["KubeflowEnvironmentService"]
    EnvironmentService --> FCEnv["FrameworkControllerEnvironmentService"]
    EnvironmentService --> AMLEnv["AMLEnvironmentService"]
```

*Training Service Architecture*

Sources: [ts/nni_manager/training_service/local/localTrainingService.ts:36-498](). [ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts:19-300](). [ts/nni_manager/training_service/reusable/trialDispatcher.ts:38-1125](). [ts/nni_manager/training_service/reusable/routerTrainingService.ts:18-129](). [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts:31-456](). [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts:36-499](). [ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts:21-132]().

### Trial Dispatcher

The Trial Dispatcher is a key component used in the reusable Training Service architecture. It:
- Manages allocation of environments to trials
- Schedules trials based on resource availability
- Handles GPU resource management for GPU-enabled trials
- Provides communication between the trials and the NNI Manager

```mermaid
graph TD
    NNIManager["NNI Manager"] --> |"submits trial"| TrialDispatcher["Trial Dispatcher"]
    TrialDispatcher --> |"allocates environment"| EnvService["Environment Service"]
    TrialDispatcher --> |"schedules GPUs"| GPUScheduler["GPU Scheduler"]
    EnvService --> |"manages"| Environments["Environments"]
    TrialDispatcher --> |"stores code"| StorageService["Storage Service"]
    TrialDispatcher <--> |"commands"| CommandChannel["Command Channel"]
    Environments <--> |"communicates"| CommandChannel
```

*Trial Dispatcher Architecture*

Sources: [ts/nni_manager/training_service/reusable/trialDispatcher.ts:38-1125](). [ts/nni_manager/training_service/reusable/environment.ts]().

### Communication Channels

NNI uses different communication channels between components:

1. **REST API**: Used between Web UI and NNI Manager
2. **Command Channel**: Used between NNI Manager and Tuner/Assessor
3. **Training Platform-specific channels**: Used between Training Service and Trial Jobs

The Command Channel is particularly important as it carries:
- Hyperparameter suggestions from Tuner to NNI Manager
- Trial metrics from NNI Manager to Tuner
- Control commands for experiment management

```mermaid
sequenceDiagram
    participant User
    participant WebUI
    participant NNIManager
    participant Tuner
    participant TrainingService
    participant Trial
    
    User->>WebUI: Start experiment
    WebUI->>NNIManager: REST API: create experiment
    NNIManager->>Tuner: Initialize with search space
    Tuner-->>NNIManager: Initialized
    NNIManager->>Tuner: Request trial parameters
    Tuner-->>NNIManager: Return parameters
    NNIManager->>TrainingService: Submit trial job
    TrainingService->>Trial: Launch trial
    Trial-->>NNIManager: Report metrics
    NNIManager->>Tuner: Forward metrics
    Tuner->>NNIManager: Generate next parameters
```

*Communication Flow in NNI*

Sources: [ts/nni_manager/core/nnimanager.ts:784-793](). [ts/nni_manager/core/ipcInterface.ts](). [ts/nni_manager/core/commands.ts]().

### Data Store

The Data Store is responsible for persisting experiment data, including:
- Experiment profiles and configurations
- Trial job details and status
- Trial metrics (intermediate and final)
- Event logs

NNI uses SQLite as its default database to store this information.

Sources: [ts/nni_manager/common/datastore.ts](). [ts/nni_manager/core/nniDataStore.ts](). [ts/nni_manager/core/sqlDatabase.ts]().

### Web UI and REST Server

The Web UI provides a graphical interface for:
- Monitoring experiment progress
- Visualizing trial results and metrics
- Managing experiment lifecycle (stopping trials, etc.)

The REST Server provides API endpoints for the Web UI and CLI to interact with the NNI Manager.

```mermaid
graph TD
    WebUI["Web UI"] --> |"API requests"| RestServer["REST Server"]
    RestServer --> |"route requests"| RestHandler["REST Handler"]
    RestHandler --> |"experiment management"| NNIManager["NNI Manager"]
    RestHandler --> |"experiment data"| DataStore["Data Store"]
    RestHandler --> |"tensorboard management"| TensorboardManager["Tensorboard Manager"]
```

*Web UI and REST Server Architecture*

Sources: [ts/nni_manager/rest_server/index.ts:35-174](). [ts/nni_manager/rest_server/restHandler.ts:24-405](). [ts/webui/src/index.tsx:1-41]().

## Initialization and Execution Flow

When an experiment starts, the system follows this initialization sequence:

1. **nnictl/launcher.py**: The experiment is created via CLI
2. **main.ts**: Initializes core NNI components:
   - Creates REST server
   - Binds dependency injection for core services
   - Initializes DataStore
   - Registers REST API routes
   - Initializes experiment manager

3. **NNIManager.startExperiment**: 
   - Creates experiment profile
   - Initializes TrainingService
   - Sets up Tuner and creates command channel
   - Transitions to RUNNING state
   - Starts management loops

```mermaid
graph TD
    Start["Start (main.ts)"] --> InitREST["Initialize REST Server"]
    InitREST --> BindDeps["Bind Dependencies\n(Database, DataStore, Manager)"]
    BindDeps --> InitDS["Initialize DataStore"]
    InitDS --> RegisterAPI["Register REST API Routes"]
    RegisterAPI --> InitExpMgr["Initialize Experiments Manager"]
    InitExpMgr --> StartExp["Start Experiment"]
    
    StartExp --> CreateProfile["Create Experiment Profile"]
    CreateProfile --> InitTS["Initialize Training Service"]
    InitTS --> SetupTuner["Setup Tuner"]
    SetupTuner --> StartRun["Start Run Loops"]
    
    StartRun --> UpdateDuration["Update Experiment Duration"]
    StartRun --> PingDispatcher["Ping Dispatcher"]
    StartRun --> ManageTrials["Manage Trials"]
    StartRun --> TrainingServiceRun["Run Training Service"]
```

*NNI Initialization Flow*

Sources: [ts/nni_manager/main.ts:42-82](). [ts/nni_manager/core/nnimanager.ts:207-236](). [ts/nni_manager/core/nnimanager.ts:754-774]().

## Trial Lifecycle

Each trial in NNI follows a specific lifecycle:

1. **Creation**: NNI Manager requests parameters from Tuner
2. **Submission**: Trial job is submitted to Training Service
3. **Execution**: Training Service runs the trial on the target platform
4. **Monitoring**: Trial status is tracked and metrics are collected
5. **Completion**: Trial finishes (success, failure, or cancellation)
6. **Cleanup**: Resources are released

```mermaid
stateDiagram-v2
    [*] --> WAITING: submitTrialJob
    WAITING --> RUNNING: TrainingService executes
    RUNNING --> SUCCEEDED: Trial completes successfully
    RUNNING --> FAILED: Trial fails
    RUNNING --> USER_CANCELED: User cancels
    RUNNING --> SYS_CANCELED: System cancels
    RUNNING --> EARLY_STOPPED: Assessor stops
```

*Trial Job State Transitions*

Sources: [ts/nni_manager/core/nnimanager.ts:607-662](). [ts/nni_manager/training_service/reusable/trialDispatcher.ts:161-296]().

## Component Interactions

Let's examine how the components interact during a typical experiment:

1. **Experiment Creation**:
   - User configures experiment through CLI or Web UI
   - NNI Manager initializes components
   - NNI Manager sets up Tuner with search space

2. **Trial Execution Cycle**:
   - NNI Manager requests parameters from Tuner
   - NNI Manager submits trial job to Training Service
   - Training Service launches trial job in target environment
   - Trial reports metrics back to NNI Manager
   - NNI Manager forwards metrics to Tuner/Assessor
   - Tuner generates next set of parameters

3. **Experiment Completion**:
   - When stopping criteria are met (max trials, max duration), NNI Manager stops requesting new trials
   - NNI Manager waits for running trials to complete
   - NNI Manager transitions to DONE state
   - Resources are cleaned up

```mermaid
graph TB
    User["User"] -->|"Configure Experiment"| NNIManager["NNI Manager"]
    
    subgraph "NNI Core"
        NNIManager -->|"Initialize"| Tuner["Tuner"]
        NNIManager -->|"Request Parameters"| Tuner
        Tuner -->|"Generate Parameters"| NNIManager
        NNIManager -->|"Submit Trial"| TrainingService["Training Service"]
        TrainingService -->|"Launch Trial"| TrialJob["Trial Job"]
        TrialJob -->|"Report Metrics"| NNIManager
        NNIManager -->|"Forward Metrics"| Tuner
    end
    
    NNIManager -->|"Store Data"| DataStore["Data Store"]
    NNIManager <-->|"REST API"| WebUI["Web UI"]
```

*Component Interactions in NNI*

Sources: [ts/nni_manager/core/nnimanager.ts:664-746](). [nni/runtime/msg_dispatcher.py:70-256]().

## Extensibility

NNI's architecture is designed for extensibility. Users can extend:

1. **Tuners/Assessors**: Implement custom algorithms for hyperparameter tuning
2. **Training Services**: Support new execution environments
3. **Trial Code**: Implement custom training logic with NNI SDK

The system uses dependency injection to swap implementations, making it easy to extend.

Sources: [ts/nni_manager/common/ioc_shim.ts](). [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts:13-39]().

## Conclusion

NNI's architecture follows a modular design that separates concerns between experiment management, hyperparameter optimization, and trial execution. This design enables flexibility and extensibility, allowing NNI to support various tuning algorithms and training platforms.

Key architectural principles include:
- Clear separation of responsibilities between components
- Pluggable architecture for extensibility
- Event-driven communication between components
- Platform abstraction through the Training Service interface

For more details about specific components, refer to:
- [NNI Manager](#2.1)
- [Training Services](#2.2)
- [Web UI](#2.3)
- [Command Line Interface](#2.4)

---

