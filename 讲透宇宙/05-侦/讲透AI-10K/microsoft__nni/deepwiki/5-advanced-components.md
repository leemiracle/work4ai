<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/nni · page 5 Advanced Components · fetched 2026-11-19 -->

# Advanced Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tuners/ga_customer_tuner/customer_tuner.py](examples/tuners/ga_customer_tuner/customer_tuner.py)
- [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py](examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py)
- [nni/runtime/command_channel/__init__.py](nni/runtime/command_channel/__init__.py)
- [nni/tools/nnictl/legacy_launcher.py](nni/tools/nnictl/legacy_launcher.py)
- [ts/nni_manager/common/command_channel/http.ts](ts/nni_manager/common/command_channel/http.ts)
- [ts/nni_manager/common/command_channel/interface.ts](ts/nni_manager/common/command_channel/interface.ts)
- [ts/nni_manager/common/globals/arguments.ts](ts/nni_manager/common/globals/arguments.ts)
- [ts/nni_manager/common/globals/index.ts](ts/nni_manager/common/globals/index.ts)
- [ts/nni_manager/common/globals/rest.ts](ts/nni_manager/common/globals/rest.ts)
- [ts/nni_manager/common/globals/shutdown.ts](ts/nni_manager/common/globals/shutdown.ts)
- [ts/nni_manager/common/globals/unittest.ts](ts/nni_manager/common/globals/unittest.ts)
- [ts/nni_manager/common/log.ts](ts/nni_manager/common/log.ts)
- [ts/nni_manager/common/manager.ts](ts/nni_manager/common/manager.ts)
- [ts/nni_manager/common/trial_keeper/main.ts](ts/nni_manager/common/trial_keeper/main.ts)
- [ts/nni_manager/common/utils.ts](ts/nni_manager/common/utils.ts)
- [ts/nni_manager/core/nnimanager.ts](ts/nni_manager/core/nnimanager.ts)
- [ts/nni_manager/main.ts](ts/nni_manager/main.ts)
- [ts/nni_manager/rest_server/index.ts](ts/nni_manager/rest_server/index.ts)
- [ts/nni_manager/rest_server/restHandler.ts](ts/nni_manager/rest_server/restHandler.ts)
- [ts/nni_manager/test/common/command_channel/http.test.ts](ts/nni_manager/test/common/command_channel/http.test.ts)
- [ts/nni_manager/test/common/command_channel/websocket.test.ts](ts/nni_manager/test/common/command_channel/websocket.test.ts)
- [ts/nni_manager/test/common/globals_arguments.test.ts](ts/nni_manager/test/common/globals_arguments.test.ts)
- [ts/nni_manager/test/common/globals_log_stream.test.ts](ts/nni_manager/test/common/globals_log_stream.test.ts)
- [ts/nni_manager/test/common/globals_shutdown.test.ts](ts/nni_manager/test/common/globals_shutdown.test.ts)
- [ts/nni_manager/test/common/logging.test.ts](ts/nni_manager/test/common/logging.test.ts)
- [ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts](ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts)
- [ts/nni_manager/test/rest_server/rest_server.test.ts](ts/nni_manager/test/rest_server/rest_server.test.ts)

</details>



This document provides an in-depth look at the internal components of the Neural Network Intelligence (NNI) system for advanced users who need to understand or customize the platform. It covers the core management and orchestration components, communication channels, and extensibility mechanisms. For information about tuners and assessors, see [Tuners and Assessors](#5.1), and for information about the trial dispatcher system, see [Trial Dispatcher](#5.2).

## NNI Manager Architecture

The NNI Manager is the central component of the system, responsible for orchestrating experiments, managing trial jobs, and communicating with tuners and training services.

### NNI Manager Component Diagram

```mermaid
graph TD
    subgraph "NNIManager"
        constructor["constructor"]
        startExperiment["startExperiment"]
        resumeExperiment["resumeExperiment"]
        stopExperiment["stopExperiment"]
        run["run"]
        manageTrials["manageTrials"]
        requestTrialJobsStatus["requestTrialJobsStatus"]
        experimentProfile["experimentProfile"]
    end
    
    constructor --> |"initializes"| experimentProfile
    startExperiment --> |"creates"| dispatcher["dispatcher (IpcInterface)"]
    startExperiment --> |"initializes"| trainingService["trainingService"]
    run --> |"starts"| pingDispatcher["pingDispatcher"]
    run --> |"starts"| manageTrials
    run --> |"starts"| periodicallyUpdateExecDuration["periodicallyUpdateExecDuration"]
    manageTrials --> |"calls"| requestTrialJobsStatus
    requestTrialJobsStatus --> |"updates"| trialJobs["trialJobs (Map)"]
```

The `NNIManager` class implements the `Manager` interface and provides the core functionality for experiment management.

| Method | Description |
|--------|-------------|
| `startExperiment` | Initializes and starts a new experiment |
| `resumeExperiment` | Resumes a previously stopped experiment |
| `stopExperiment` | Stops the current experiment |
| `run` | The main loop that manages trials and communicates with the tuner |
| `manageTrials` | Manages trial job lifecycles |
| `requestTrialJobsStatus` | Updates the status of trial jobs |

Sources: 
- [ts/nni_manager/core/nnimanager.ts]()

## Command Channel System

The command channel system enables communication between different components of NNI, such as between the NNI Manager and tuners, or between the NNI Manager and training services.

### Command Channel Architecture

```mermaid
graph TD
    subgraph "Interfaces"
        CommandChannel["CommandChannel"]
        CommandChannelClient["CommandChannelClient"]
        CommandChannelServer["CommandChannelServer"]
    end
    
    subgraph "Implementations"
        WsChannel["WebSocket Channel"]
        HttpChannel["HTTP Channel"]
    end
    
    CommandChannel --> |"extends"| CommandChannelClient
    CommandChannel --> |"used by"| CommandChannelServer
    CommandChannelClient --> |"implemented by"| WsChannel
    CommandChannelServer --> |"implemented by"| WsChannel
    CommandChannelClient --> |"implemented by"| HttpChannel
    CommandChannelServer --> |"implemented by"| HttpChannel
```

The command channel supports various methods for communication:

| Interface Method | Description |
|------------------|-------------|
| `send` | Sends a command to the peer |
| `sendAsync` | Asynchronously sends a command, ensuring delivery |
| `onReceive` | Registers a callback for receiving commands |
| `onCommand` | Registers a callback for specific command types |
| `close` | Gracefully closes the channel |
| `terminate` | Forcefully closes the channel |

Sources:
- [ts/nni_manager/common/command_channel/interface.ts]()
- [ts/nni_manager/common/command_channel/http.ts]()
- [ts/nni_manager/test/common/command_channel/websocket.test.ts]()

## Shutdown System

The shutdown system ensures clean termination of NNI components, handling errors and resource cleanup.

### Shutdown System Workflow

```mermaid
graph TD
    ShutdownManager["ShutdownManager"] --> register["register(moduleName, callback)"]
    ShutdownManager --> initiate["initiate(reason)"]
    ShutdownManager --> criticalError["criticalError(moduleName, error)"]
    ShutdownManager --> notifyInitializeComplete["notifyInitializeComplete()"]
    
    initiate --> |"calls"| shutdown["shutdown() (private)"]
    criticalError --> |"may call"| shutdown
    
    shutdown --> |"invokes"| callbacks["Registered callbacks"]
    shutdown --> |"starts timeout"| timeoutTimer["Timeout timer"]
    timeoutTimer --> |"if callbacks not completed"| forceExit["Force exit"]
```

The shutdown system provides a graceful way to terminate NNI components:

| Method | Description |
|--------|-------------|
| `register` | Registers a module's cleanup callback |
| `initiate` | Starts the shutdown process |
| `criticalError` | Reports a critical error and initiates shutdown |
| `notifyInitializeComplete` | Marks initialization as complete |

Sources:
- [ts/nni_manager/common/globals/shutdown.ts]()
- [ts/nni_manager/test/common/globals_shutdown.test.ts]()

## REST Server System

The REST server provides HTTP APIs for managing experiments, trial jobs, and retrieving metrics.

### REST Server Architecture

```mermaid
graph TD
    RestServer["RestServer"] --> start["start()"]
    RestServer --> shutdown["shutdown()"]
    
    subgraph "Request Routing"
        mainRouter["mainRouter()"]
        fallbackRouter["fallbackRouter()"]
        netronProxy["netronProxy()"]
    end
    
    start --> |"initializes"| mainRouter
    start --> |"initializes"| fallbackRouter
    mainRouter --> |"includes"| netronProxy
    
    subgraph "REST Handler"
        NNIRestHandler["NNIRestHandler"]
        createRestHandler["createRestHandler()"]
    end
    
    NNIRestHandler --> createRestHandler
    createRestHandler --> |"creates"| router["Express Router"]
    router --> |"handles"| apiEndpoints["API Endpoints"]
```

The REST server exposes various endpoints for experiment management:

| Endpoint | Description |
|----------|-------------|
| `/experiment` | Get or update experiment profile |
| `/trial-jobs` | List trial jobs |
| `/trial-jobs/:id` | Get a specific trial job |
| `/metric-data` | Get metric data |
| `/check-status` | Check experiment status |

Sources:
- [ts/nni_manager/rest_server/index.ts]()
- [ts/nni_manager/rest_server/restHandler.ts]()
- [ts/nni_manager/test/rest_server/rest_server.test.ts]()

## Customizing Tuners

NNI allows advanced users to create custom tuners by implementing the Tuner interface.

### Custom Tuner Architecture

```mermaid
graph TD
    subgraph "Tuner Interface"
        generate_parameters["generate_parameters()"]
        receive_trial_result["receive_trial_result()"]
        update_search_space["update_search_space()"]
    end
    
    Tuner["Tuner Class"] --> |"implements"| generate_parameters
    Tuner --> |"implements"| receive_trial_result
    Tuner --> |"implements"| update_search_space
    
    CustomerTuner["CustomerTuner"] --> |"extends"| Tuner
    WeightSharingTuner["WeightSharingTuner"] --> |"extends"| Tuner
```

To create a custom tuner, implement these key methods:

| Method | Description |
|--------|-------------|
| `generate_parameters` | Generates hyperparameters for a trial |
| `receive_trial_result` | Processes trial results |
| `update_search_space` | Updates the search space |

Sources:
- [examples/tuners/ga_customer_tuner/customer_tuner.py]()
- [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py]()

## Experiment Lifecycle Flow

Understanding how NNI manages the lifecycle of an experiment is crucial for advanced users.

### Experiment Lifecycle Sequence

```mermaid
sequenceDiagram
    participant User
    participant NNIManager
    participant TrainingService
    participant Tuner
    
    User->>NNIManager: startExperiment(config)
    NNIManager->>NNIManager: storeExperimentProfile()
    NNIManager->>TrainingService: initTrainingService(config)
    NNIManager->>NNIManager: setupTuner(dispatcherCommand)
    NNIManager->>NNIManager: setStatus('RUNNING')
    NNIManager->>NNIManager: run()
    
    loop Experiment Running
        NNIManager->>Tuner: REQUEST_TRIAL_JOBS
        Tuner->>NNIManager: NEW_TRIAL_JOB
        NNIManager->>TrainingService: submitTrialJob(form)
        TrainingService->>NNIManager: onTrialJobMetrics
        NNIManager->>Tuner: REPORT_METRIC_DATA
    end
    
    User->>NNIManager: stopExperiment()
    NNIManager->>Tuner: TERMINATE
    NNIManager->>TrainingService: cancelTrialJob(id)
    NNIManager->>NNIManager: setStatus('STOPPED')
```

The experiment lifecycle involves these key phases:

| Phase | Description |
|-------|-------------|
| Initialization | Setting up the experiment profile, training service, and tuner |
| Running | Managing trials, collecting metrics, and adjusting hyperparameters |
| Termination | Stopping trials, releasing resources, and saving results |

Sources:
- [ts/nni_manager/core/nnimanager.ts:206-296]() (startExperiment method)
- [ts/nni_manager/core/nnimanager.ts:333-395]() (stopExperiment methods)
- [ts/nni_manager/core/nnimanager.ts:754-773]() (run method)

## Communication Between Components

NNI uses different communication mechanisms between its components.

### Component Communication Diagram

```mermaid
graph TD
    WebUI["Web UI"] <--> |"HTTP"| RestServer["REST Server"]
    RestServer <--> |"IPC"| NNIManager["NNI Manager"]
    NNIManager <--> |"WebSocket/HTTP"| Tuner["Tuner/Dispatcher"]
    NNIManager <--> |"Platform-specific"| TrainingService["Training Service"]
    TrainingService <--> |"Platform-specific"| TrialJobs["Trial Jobs"]
```

Communication channels used in NNI:

| Channel Type | Used Between | Protocol |
|--------------|--------------|----------|
| REST API | Web UI ↔ REST Server | HTTP |
| IPC Interface | REST Server ↔ NNI Manager | Direct function calls |
| Command Channel | NNI Manager ↔ Tuner | WebSocket or HTTP |
| Training Service API | NNI Manager ↔ Training Service | Platform-specific |

Sources:
- [ts/nni_manager/core/nnimanager.ts]()
- [ts/nni_manager/rest_server/index.ts]()
- [ts/nni_manager/common/command_channel/interface.ts]()

## Initialization Flow

The initialization flow of NNI involves setting up various components and establishing communication channels.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main
    participant RestServer
    participant NNIManager
    participant TrainingService
    participant Dispatcher
    
    Main->>RestServer: new RestServer(port, urlPrefix)
    Main->>RestServer: start()
    Main->>NNIManager: startExperiment(config)
    NNIManager->>TrainingService: initTrainingService(config)
    NNIManager->>NNIManager: createCheckpointDir()
    NNIManager->>Dispatcher: setupTuner(command)
    NNIManager->>Dispatcher: init()
    NNIManager->>NNIManager: addEventListeners()
    NNIManager->>Dispatcher: sendCommand(INITIALIZE)
    NNIManager->>NNIManager: run()
```

The initialization process follows these steps:

| Step | Description |
|------|-------------|
| 1. Start REST Server | Initialize the REST server to handle API requests |
| 2. Initialize NNI Manager | Create and configure the NNI Manager |
| 3. Initialize Training Service | Set up the training service for the chosen platform |
| 4. Setup Tuner | Launch and connect to the tuner process |
| 5. Register Event Listeners | Set up event handlers for various components |
| 6. Initialize Tuner | Send initialization commands to the tuner |
| 7. Start Main Loop | Begin the main experiment management loop |

Sources:
- [ts/nni_manager/main.ts]()
- [ts/nni_manager/core/nnimanager.ts:206-239]() (startExperiment method)
- [ts/nni_manager/core/nnimanager.ts:754-773]() (run method)

## Logging System

NNI has a comprehensive logging system that allows components to log messages at different levels.

### Logging System Architecture

```mermaid
graph TD
    Logger["Logger Class"] --> trace["trace()"]
    Logger --> debug["debug()"]
    Logger --> info["info()"]
    Logger --> warning["warning()"]
    Logger --> error["error()"]
    Logger --> critical["critical()"]
    
    RobustLogger["RobustLogger"] --> |"extends"| Logger
    getLogger["getLogger()"] --> |"returns"| Logger
    getRobustLogger["getRobustLogger()"] --> |"returns"| RobustLogger
```

The logging system supports different log levels:

| Log Level | Function | Description |
|-----------|----------|-------------|
| `trace` | `logger.trace()` | Detailed debugging information |
| `debug` | `logger.debug()` | Debugging information |
| `info` | `logger.info()` | Normal operation information |
| `warning` | `logger.warning()` | Warning messages |
| `error` | `logger.error()` | Error messages |
| `critical` | `logger.critical()` | Critical errors |

Sources:
- [ts/nni_manager/common/log.ts]()
- [ts/nni_manager/test/common/logging.test.ts]()

## Global State Management

NNI uses global state management to share configuration and state across components.

### Global State Architecture

```mermaid
graph TD
    globals["globals Object"] --> args["args (NniManagerArgs)"]
    globals --> paths["paths (NniPaths)"]
    globals --> logStream["logStream (LogStream)"]
    globals --> rest["rest (RestManager)"]
    globals --> shutdown["shutdown (ShutdownManager)"]
    
    initGlobals["initGlobals()"] --> |"initializes"| globals
    parseArgs["parseArgs()"] --> |"creates"| args
    createPaths["createPaths()"] --> |"creates"| paths
    initLogStream["initLogStream()"] --> |"creates"| logStream
```

The global state includes these key components:

| Component | Description |
|-----------|-------------|
| `args` | Command-line arguments and configuration |
| `paths` | File system paths for logs, checkpoints, etc. |
| `logStream` | Stream for writing log messages |
| `rest` | REST server manager |
| `shutdown` | Shutdown manager for cleanup |

Sources:
- [ts/nni_manager/common/globals/index.ts]()
- [ts/nni_manager/common/globals/arguments.ts]()
- [ts/nni_manager/common/globals/unittest.ts]()
- [ts/nni_manager/test/common/globals_log_stream.test.ts]()

## Trial Management

While a dedicated Trial Dispatcher class is detailed in section [Trial Dispatcher](#5.2), the `NNIManager` also handles many trial management tasks through various methods.

### Trial Management Flow

```mermaid
graph TD
    NNIManager["NNIManager"] --> |"manages"| TrialJobApplicationForm["TrialJobApplicationForm"]
    NNIManager --> |"maintains"| trialJobs["trialJobs (Map)"]
    NNIManager --> |"maintains"| waitingTrials["waitingTrials (Array)"]
    
    subgraph "Trial Management"
        submitTrialJob["submitTrialJob()"]
        cancelTrialJob["cancelTrialJob()"]
        getTrialJob["getTrialJob()"]
        listTrialJobs["listTrialJobs()"]
    end
    
    NNIManager --> |"dispatches"| submitTrialJob
    NNIManager --> |"dispatches"| cancelTrialJob
    NNIManager --> |"dispatches"| getTrialJob
    NNIManager --> |"dispatches"| listTrialJobs
    
    submitTrialJob --> |"sends to"| TrainingService["TrainingService"]
```

The `NNIManager` handles trial job management through these operations:

| Operation | Description |
|-----------|-------------|
| Creating trial jobs | Creating trial job configurations from tuner suggestions |
| Submitting trials | Sending trial jobs to the training service |
| Monitoring trials | Tracking the status and results of trials |
| Cancelling trials | Stopping running trials when needed |

Sources:
- [ts/nni_manager/core/nnimanager.ts:664-746]() (manageTrials method)
- [ts/nni_manager/core/nnimanager.ts:607-662]() (requestTrialJobsStatus method)

---

