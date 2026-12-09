# Page: TensorBoard Overview

# TensorBoard Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ADDING_A_PLUGIN.md](ADDING_A_PLUGIN.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/_book.yaml](docs/_book.yaml)
- [docs/_index.yaml](docs/_index.yaml)
- [docs/design/colab_integration.md](docs/design/colab_integration.md)
- [docs/design/images/colab_screenshot.png](docs/design/images/colab_screenshot.png)
- [docs/images/text_simple.png](docs/images/text_simple.png)
- [docs/r1/graphs.md](docs/r1/graphs.md)
- [docs/r1/histograms.md](docs/r1/histograms.md)
- [docs/r1/overview.md](docs/r1/overview.md)
- [docs/r1/summaries.md](docs/r1/summaries.md)
- [docs/text_summaries.ipynb](docs/text_summaries.ipynb)
- [tensorboard/plugins/metrics/README.md](tensorboard/plugins/metrics/README.md)
- [tensorboard/plugins/metrics/images/timeseries_frontend_component_hierarchy.png](tensorboard/plugins/metrics/images/timeseries_frontend_component_hierarchy.png)
- [tensorboard/plugins/metrics/images/timeseries_ui.png](tensorboard/plugins/metrics/images/timeseries_ui.png)

</details>



This document provides a high-level introduction to TensorBoard, its architecture, and the relationships between its major components. It covers the purpose of TensorBoard as a visualization tool for machine learning experiments, its core architectural patterns, and how data flows through the system.

For detailed information about specific subsystems, see [Core Backend System](#2), [Data Processing Pipeline](#3), [Plugin System](#4), and [Web Frontend Architecture](#5). For deployment and build information, see [Build System](#6) and [Deployment and Distribution](#7).

## What is TensorBoard

TensorBoard is a suite of web applications for inspecting and understanding machine learning experiments. It provides visualization tools for metrics, graphs, images, and other data generated during model training and evaluation.

The system operates entirely offline without requiring internet access, making it suitable for local development, corporate environments, and datacenter deployments. TensorBoard reads event files written by TensorFlow (or other ML frameworks) and serves an interactive web interface for data exploration.

**Sources:** [README.md:1-20]()

## Core Architecture

TensorBoard follows a client-server architecture with three main layers: a Python backend that processes event files and serves data, a web frontend built with Angular that provides the user interface, and a plugin system that enables extensibility.

### System Components Overview

```mermaid
graph TB
    subgraph "TensorBoard Process"
        TB["TensorBoard Application<br/>tensorboard.program"]
        WSGI["WSGI Application<br/>tensorboard.backend.application"]
        PM["Plugin Manager<br/>tensorboard.plugins"]
    end
    
    subgraph "Data Layer"
        EM["EventMultiplexer<br/>backend.event_processing"]
        DP["DataProvider<br/>backend.data_provider"]
        EF["Event Files<br/>(.tfevents)"]
        RS["Rust Data Server<br/>data_server"]
    end
    
    subgraph "Web Frontend"
        NG["Angular App<br/>webapp/"]
        RX["NgRx Store<br/>webapp/store"]
        CP["Core Plugins<br/>webapp/plugins"]
    end
    
    subgraph "Plugin Ecosystem"
        SP["Scalar Plugin<br/>plugins/scalar"]
        GP["Graph Plugin<br/>plugins/graph"]
        IP["Image Plugin<br/>plugins/image"]
        HP["HParams Plugin<br/>plugins/hparams"]
        PP["Projector Plugin<br/>plugins/projector"]
    end
    
    TB --> WSGI
    WSGI --> PM
    PM --> SP
    PM --> GP
    PM --> IP
    PM --> HP
    PM --> PP
    
    EF --> EM
    EM --> DP
    DP --> RS
    
    DP --> PM
    
    WSGI --> NG
    NG --> RX
    RX --> CP
```

**Sources:** [README.md:1-60](), [ADDING_A_PLUGIN.md:15-50]()

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Training Process"
        TF["TensorFlow Code"]
        SW["tf.summary.FileWriter"]
        SO["tf.summary Operations"]
    end
    
    subgraph "Storage"
        EF["Event Files<br/>events.out.tfevents.*"]
        LD["Log Directory<br/>--logdir"]
    end
    
    subgraph "TensorBoard Backend"
        EA["EventAccumulator<br/>event_processing.event_accumulator"]
        EM["EventMultiplexer<br/>event_processing.event_multiplexer"]
        DP["DataProvider<br/>data_provider.data_provider"]
        PE["Plugin Endpoints<br/>base_plugin.TBPlugin"]
    end
    
    subgraph "Web Interface"
        HTTP["HTTP Requests<br/>/data/plugin/*"]
        UI["Angular Components<br/>webapp/"]
        VIZ["Visualizations<br/>Charts, Graphs, Images"]
    end
    
    TF --> SO
    SO --> SW
    SW --> EF
    EF --> LD
    
    LD --> EA
    EA --> EM
    EM --> DP
    DP --> PE
    
    PE --> HTTP
    HTTP --> UI
    UI --> VIZ
```

**Sources:** [README.md:62-108](), [docs/r1/overview.md:60-140]()

## Key Concepts

### Event Files and Summaries

TensorBoard consumes event files (`.tfevents`) written by summary operations during training. These files contain serialized protocol buffers with scalar values, histograms, images, and other data.

Summary operations like `tf.summary.scalar`, `tf.summary.histogram`, and `tf.summary.image` produce tensors containing serialized data that gets written to disk via `tf.summary.FileWriter`.

### Runs and Experiments

A **run** represents a single training or evaluation session, typically corresponding to a subdirectory containing event files. TensorBoard discovers runs by recursively scanning the log directory for subdirectories containing `.tfevents` files.

The current logdir represents an **experiment** - a collection of related runs that can be compared and analyzed together.

### Tags and Namespaces

Each summary operation has a **tag** that serves as a unique identifier for the data series. Tags can be hierarchical using forward slashes (e.g., `"train/loss"`, `"validation/accuracy"`), which TensorBoard uses to organize visualizations into folder-like structures.

**Sources:** [README.md:62-144](), [docs/r1/overview.md:60-140]()

## Backend Architecture

The TensorBoard backend is implemented in Python and consists of several key components:

### Main Application Entry Point

The `tensorboard.program.TensorBoard` class serves as the main entry point, handling command-line argument parsing and application lifecycle. It creates a WSGI application that serves both the web interface and plugin endpoints.

### Event Processing

The `EventMultiplexer` class aggregates data from multiple event files and provides a unified interface for plugins to access summary data. It uses `EventAccumulator` instances to read and process individual event files.

### Plugin System

Plugins extend TensorBoard functionality by implementing the `TBPlugin` interface. Each plugin provides HTTP endpoints for data access and frontend metadata for UI integration.

**Sources:** [README.md:20-60](), [ADDING_A_PLUGIN.md:35-80]()

## Frontend Architecture

The TensorBoard frontend is built with Angular and uses NgRx for state management. It provides a responsive web interface with multiple dashboard views for different data types.

### Component Structure

The frontend follows a modular architecture with feature-specific modules for different plugin types. Shared components handle common UI elements like charts, tables, and navigation.

### State Management

NgRx manages application state including run selection, plugin data, and UI preferences. Effects handle HTTP requests to backend endpoints and update the store with response data.

**Sources:** [docs/_book.yaml:1-50](), [tensorboard/plugins/metrics/README.md:36-63]()

## Plugin Ecosystem

TensorBoard's plugin system enables extensibility through a well-defined interface. Core plugins handle common data types, while custom plugins can add domain-specific visualizations.

### Core Plugins

- **Scalar Plugin**: Line charts for time series data
- **Graph Plugin**: Computational graph visualization  
- **Image Plugin**: Image galleries and sequences
- **Histogram Plugin**: Distribution visualization over time
- **HParams Plugin**: Hyperparameter comparison
- **Projector Plugin**: High-dimensional data embedding

### Plugin Development

Custom plugins implement the `TBPlugin` interface and provide both backend data processing and frontend visualization components. The plugin system uses Python entry points for discovery and loading.

**Sources:** [README.md:145-250](), [ADDING_A_PLUGIN.md:1-200]()

## Deployment and Usage

TensorBoard is distributed as a Python package via PyPI and can be installed with `pip install tensorboard`. The main executable is invoked as:

```bash
tensorboard --logdir path/to/logs
```

The application starts a local web server (default port 6006) and serves the web interface at `http://localhost:6006`.

### Build System

TensorBoard uses Bazel for building the complete application, with Yarn for frontend dependencies and Python setuptools for packaging. The build process handles TypeScript compilation, asset bundling, and multi-platform distribution.

**Sources:** [README.md:35-60](), [CONTRIBUTING.md:1-25]()

## Integration Points

TensorBoard integrates with various environments and tools:

- **TensorFlow**: Primary integration through summary operations
- **Jupyter/Colab**: Embedded viewing via `%tensorboard` magic commands
- **TensorBoard.dev**: Cloud sharing service for public experiments
- **Other ML Frameworks**: Support for PyTorch, JAX, and others through compatible summary writing

**Sources:** [docs/design/colab_integration.md:1-50](), [docs/text_summaries.ipynb:1-100]()

---

# Page: Core Concepts and Terminology

# Core Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ADDING_A_PLUGIN.md](ADDING_A_PLUGIN.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/_book.yaml](docs/_book.yaml)
- [docs/_index.yaml](docs/_index.yaml)
- [docs/design/colab_integration.md](docs/design/colab_integration.md)
- [docs/design/images/colab_screenshot.png](docs/design/images/colab_screenshot.png)
- [docs/images/text_simple.png](docs/images/text_simple.png)
- [docs/r1/graphs.md](docs/r1/graphs.md)
- [docs/r1/histograms.md](docs/r1/histograms.md)
- [docs/r1/overview.md](docs/r1/overview.md)
- [docs/r1/summaries.md](docs/r1/summaries.md)
- [docs/text_summaries.ipynb](docs/text_summaries.ipynb)
- [tensorboard/plugins/metrics/README.md](tensorboard/plugins/metrics/README.md)
- [tensorboard/plugins/metrics/images/timeseries_frontend_component_hierarchy.png](tensorboard/plugins/metrics/images/timeseries_frontend_component_hierarchy.png)
- [tensorboard/plugins/metrics/images/timeseries_ui.png](tensorboard/plugins/metrics/images/timeseries_ui.png)

</details>



## Purpose and Scope

This document defines the core concepts and terminology used throughout the TensorBoard codebase and explains TensorBoard's fundamental data model. It covers the essential abstractions that developers need to understand when working with TensorBoard's architecture, from data ingestion to visualization.

For information about the overall system architecture, see [TensorBoard Overview](#1). For details about specific plugin implementations, see [Plugin System](#4).

## Data Model Concepts

### Runs and Experiments

A **Run** represents a single execution of a machine learning model or training process. Each run writes summary data to a dedicated directory containing event files (`.tfevents`).

An **Experiment** represents a collection of related runs, typically organized under a common log directory structure. When TensorBoard is launched with `--logdir`, it treats all subdirectories containing event files as separate runs within the same experiment.

```mermaid
graph TB
    Experiment["Experiment<br/>(logdir)"]
    Run1["Run: 'train'<br/>(subdirectory)"]
    Run2["Run: 'eval'<br/>(subdirectory)"]
    Run3["Run: 'test'<br/>(subdirectory)"]
    
    EventFile1["events.out.tfevents.123"]
    EventFile2["events.out.tfevents.456"]
    EventFile3["events.out.tfevents.789"]
    
    Experiment --> Run1
    Experiment --> Run2
    Experiment --> Run3
    
    Run1 --> EventFile1
    Run2 --> EventFile2
    Run3 --> EventFile3
```

**Run Directory Structure Example:**
```
/experiment_logdir/
├── train/
│   ├── events.out.tfevents.1456525581.hostname
│   └── events.out.tfevents.1456525585.hostname
├── eval/
│   └── events.out.tfevents.1456525385.hostname
└── test/
    └── events.out.tfevents.1456525400.hostname
```

Sources: [README.md:94-131](), [docs/r1/overview.md:93-139]()

### Summaries and Tags

A **Summary** is a protocol buffer containing data to be visualized in TensorBoard. Summaries are created using TensorFlow summary operations like `tf.summary.scalar`, `tf.summary.image`, and `tf.summary.histogram`.

A **Tag** is a string identifier that uniquely names a data series within a run. Tags organize data in the frontend and support hierarchical grouping using forward slashes (e.g., `"layer1/weights"`, `"layer1/biases"`).

```mermaid
graph LR
    TFCode["TensorFlow Code"]
    SummaryOp["Summary Operations<br/>tf.summary.scalar<br/>tf.summary.image<br/>tf.summary.histogram"]
    FileWriter["tf.summary.FileWriter"]
    EventFile["Event File<br/>(.tfevents)"]
    
    TFCode --> SummaryOp
    SummaryOp --> FileWriter
    FileWriter --> EventFile
    
    Summary["Summary Protocol Buffer"]
    Tag["Tag: 'accuracy'"]
    Step["Step: 1000"]
    Tensor["Tensor Data"]
    Metadata["Plugin Metadata"]
    
    Summary --> Tag
    Summary --> Step
    Summary --> Tensor
    Summary --> Metadata
```

**Summary Structure:**
- **Tag**: Unique identifier for the data series
- **Step**: Temporal index (batch number, epoch, etc.)
- **Tensor**: The actual data values
- **Metadata**: Plugin-specific information

Sources: [README.md:62-92](), [docs/r1/overview.md:61-91](), [ADDING_A_PLUGIN.md:167-176]()

### Event Files and Data Processing

**Event Files** are append-only record dumps with `.tfevents` in the filename that store serialized summary data. The **EventMultiplexer** reads these files and organizes data across runs and tags.

```mermaid
graph TB
    subgraph "Data Storage"
        LogDir["Log Directory"]
        EventFiles["Event Files<br/>(.tfevents)"]
    end
    
    subgraph "Data Processing"
        EventAccumulator["EventAccumulator"]
        EventMultiplexer["EventMultiplexer"]
        DataProvider["DataProvider Interface"]
    end
    
    subgraph "Core Classes"
        PluginEventMultiplexer["PluginEventMultiplexer"]
        TBContext["TBContext"]
    end
    
    LogDir --> EventFiles
    EventFiles --> EventAccumulator
    EventAccumulator --> EventMultiplexer
    EventMultiplexer --> DataProvider
    EventMultiplexer --> PluginEventMultiplexer
    PluginEventMultiplexer --> TBContext
```

**Key Data Processing Classes:**
- **EventAccumulator**: Processes individual event files
- **EventMultiplexer**: Aggregates data across multiple runs
- **PluginEventMultiplexer**: Provides plugin-specific data access
- **DataProvider**: Abstract interface for data access

Sources: [README.md:94-108](), [ADDING_A_PLUGIN.md:111-146]()

## Plugin Architecture Concepts

### Plugin Components

TensorBoard plugins consist of three main components:

```mermaid
graph TB
    subgraph "Plugin Architecture"
        TBPlugin["TBPlugin<br/>(base_plugin.py)"]
        TBLoader["TBLoader<br/>(optional)"]
        TBContext["TBContext"]
    end
    
    subgraph "Plugin Components"
        Backend["Backend (Python)<br/>Data processing & HTTP routes"]
        Frontend["Frontend (JavaScript)<br/>Visualization & UI"]
        Summary["Summary (Python)<br/>Data writing API"]
    end
    
    subgraph "Core Plugin Methods"
        IsActive["is_active()"]
        GetPluginApps["get_plugin_apps()"]
        FrontendMetadata["frontend_metadata()"]
    end
    
    TBPlugin --> Backend
    TBPlugin --> Frontend
    TBPlugin --> Summary
    
    TBPlugin --> IsActive
    TBPlugin --> GetPluginApps
    TBPlugin --> FrontendMetadata
    
    TBContext --> TBPlugin
    TBLoader --> TBPlugin
```

**Plugin Base Classes:**
- **TBPlugin**: Base class for all plugins, defines core interface
- **TBLoader**: Optional base class for plugins requiring custom loading
- **TBContext**: Container of information passed to plugins during construction

**Essential Plugin Methods:**
- **`is_active()`**: Returns whether plugin has relevant data to display
- **`get_plugin_apps()`**: Returns WSGI applications for HTTP routes
- **`frontend_metadata()`**: Defines how plugin appears in frontend

Sources: [ADDING_A_PLUGIN.md:37-106]()

### Plugin Discovery and Loading

```mermaid
graph LR
    subgraph "Plugin Discovery"
        EntryPoints["Python Entry Points<br/>(setup.py)"]
        PluginRegistry["Plugin Registry"]
        PluginLoader["Plugin Loader"]
    end
    
    subgraph "Plugin Types"
        ScalarPlugin["Scalar Plugin"]
        ImagePlugin["Image Plugin"] 
        GraphPlugin["Graph Plugin"]
        HParamsPlugin["HParams Plugin"]
        ProjectorPlugin["Projector Plugin"]
        CustomPlugin["Custom Plugin"]
    end
    
    EntryPoints --> PluginRegistry
    PluginRegistry --> PluginLoader
    PluginLoader --> ScalarPlugin
    PluginLoader --> ImagePlugin
    PluginLoader --> GraphPlugin
    PluginLoader --> HParamsPlugin
    PluginLoader --> ProjectorPlugin
    PluginLoader --> CustomPlugin
```

Plugins are discovered using Python's entry points mechanism and loaded dynamically at runtime. Each plugin must declare an entry point in its `setup.py` file.

Sources: [ADDING_A_PLUGIN.md:46-50]()

## Frontend Architecture Concepts

### Experiments and Run Management

In the frontend, an **Experiment** represents the currently selected logdir scope. A **RunId** is a unique identifier for a single run within an experiment, supporting future multi-experiment scenarios.

```mermaid
graph TB
    subgraph "Frontend Data Model"
        Experiment["Experiment<br/>(current logdir scope)"]
        RunId["RunId<br/>(unique identifier)"]
        RunName["Run Name<br/>(user-provided)"]
    end
    
    subgraph "UI Components"
        RunSelector["Run Selector"]
        MetricCard["Metric Card"]
        Dashboard["Dashboard"]
    end
    
    subgraph "State Management"
        NgRxStore["NgRx Store"]
        RunsStore["Runs Store"]
        MetricsStore["Metrics Store"]
    end
    
    Experiment --> RunId
    RunId --> RunName
    RunSelector --> RunsStore
    MetricCard --> MetricsStore
    Dashboard --> NgRxStore
```

**Frontend Concepts:**
- **Experiment**: Collection of runs in current logdir
- **RunId**: Unique identifier supporting multi-experiment scenarios
- **Card**: Rectangular visualization item in dashboard
- **Run Selector**: UI component for choosing which runs to display

Sources: [tensorboard/plugins/metrics/README.md:40-48]()

### Plugin Visualization Types

```mermaid
graph TB
    subgraph "Plugin Categorization"
        SampledPlugin["Sampled Plugins<br/>(images, audio)"]
        NonSampledPlugin["Non-sampled Plugins<br/>(scalars, histograms)"]
    end
    
    subgraph "Run Display Types"
        SingleRun["Single-run Cards<br/>(show one run per card)"]
        MultiRun["Multi-run Cards<br/>(show multiple runs per card)"]
    end
    
    subgraph "Examples"
        ImageCard["Image Card<br/>(sampled, single-run)"]
        ScalarCard["Scalar Card<br/>(non-sampled, multi-run)"]
        HistogramCard["Histogram Card<br/>(non-sampled, single-run)"]
    end
    
    SampledPlugin --> SingleRun
    NonSampledPlugin --> MultiRun
    NonSampledPlugin --> SingleRun
    
    SingleRun --> ImageCard
    MultiRun --> ScalarCard
    SingleRun --> HistogramCard
```

**Plugin Visualization Categories:**
- **Sampled vs Non-sampled**: Whether plugin data contains multiple samples per step
- **Single-run vs Multi-run**: Whether cards show one run or multiple runs
- **Card**: Individual visualization component in dashboard

Sources: [tensorboard/plugins/metrics/README.md:49-57]()

## Core System Integration

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Data Source"
        TensorFlowCode["TensorFlow Training Code"]
        SummaryOps["tf.summary Operations"]
        FileWriter["tf.summary.FileWriter"]
    end
    
    subgraph "Storage Layer"
        EventFiles["Event Files (.tfevents)"]
        LogDirectory["Log Directory Structure"]
    end
    
    subgraph "Backend Processing"
        EventMultiplexer["EventMultiplexer"]
        PluginEventMultiplexer["PluginEventMultiplexer"]
        TBContext["TBContext"]
        BasePlugin["base_plugin.TBPlugin"]
    end
    
    subgraph "HTTP Layer"
        WSGIApp["TensorBoard WSGI App"]
        PluginRoutes["Plugin HTTP Routes"]
    end
    
    subgraph "Frontend"
        AngularApp["Angular Application"]
        NgRxStore["NgRx State Management"]
        DashboardCards["Dashboard Cards"]
    end
    
    TensorFlowCode --> SummaryOps
    SummaryOps --> FileWriter
    FileWriter --> EventFiles
    EventFiles --> LogDirectory
    
    LogDirectory --> EventMultiplexer
    EventMultiplexer --> PluginEventMultiplexer
    PluginEventMultiplexer --> TBContext
    TBContext --> BasePlugin
    
    BasePlugin --> WSGIApp
    WSGIApp --> PluginRoutes
    PluginRoutes --> AngularApp
    AngularApp --> NgRxStore
    NgRxStore --> DashboardCards
```

This diagram shows how data flows from TensorFlow training code through TensorBoard's processing pipeline to the frontend visualization layer.

Sources: [README.md:23-108](), [ADDING_A_PLUGIN.md:25-34]()

### Plugin Lifecycle

```mermaid
graph TB
    subgraph "Plugin Initialization"
        TBStart["tensorboard --logdir ..."]
        PluginDiscovery["Plugin Discovery<br/>(entry points)"]
        PluginConstruction["Plugin Construction<br/>(TBContext passed)"]
        RouteRegistration["Route Registration<br/>(get_plugin_apps)"]
    end
    
    subgraph "User Interaction"
        UserLoadsTB["User Opens TensorBoard"]
        PluginMetadata["Plugin Metadata Collection<br/>(frontend_metadata)"]
        ActiveCheck["Active Plugin Check<br/>(is_active)"]
        DashboardLoad["Dashboard Load<br/>(ES module)"]
    end
    
    subgraph "Runtime Operations"
        HTTPRequests["HTTP Requests to Plugin"]
        RouteHandlers["Route Handlers<br/>(WSGI apps)"]
        DataServing["Data Serving<br/>(JSON responses)"]
    end
    
    TBStart --> PluginDiscovery
    PluginDiscovery --> PluginConstruction
    PluginConstruction --> RouteRegistration
    
    UserLoadsTB --> PluginMetadata
    PluginMetadata --> ActiveCheck
    ActiveCheck --> DashboardLoad
    
    DashboardLoad --> HTTPRequests
    HTTPRequests --> RouteHandlers
    RouteHandlers --> DataServing
```

The plugin lifecycle encompasses discovery, initialization, metadata collection, and runtime request handling.

Sources: [ADDING_A_PLUGIN.md:25-34]()

## Summary

TensorBoard's core architecture revolves around the concepts of **runs** (individual training executions), **experiments** (collections of runs), **summaries** (data points with tags and steps), and **plugins** (modular visualization components). The system processes data through the **EventMultiplexer** and **PluginEventMultiplexer** classes, serves it via **TBPlugin** implementations, and visualizes it through **Angular** frontend components organized as **cards** in dashboards.

Understanding these fundamental concepts is essential for working with any part of the TensorBoard codebase, from developing new plugins to modifying the core data processing pipeline.

---

# Page: Core Backend System

# Core Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/BUILD](tensorboard/BUILD)
- [tensorboard/assets.py](tensorboard/assets.py)
- [tensorboard/assets_test.py](tensorboard/assets_test.py)
- [tensorboard/backend/BUILD](tensorboard/backend/BUILD)
- [tensorboard/backend/application.py](tensorboard/backend/application.py)
- [tensorboard/backend/application_test.py](tensorboard/backend/application_test.py)
- [tensorboard/components/tf_backend/backend.ts](tensorboard/components/tf_backend/backend.ts)
- [tensorboard/components/tf_backend/router.ts](tensorboard/components/tf_backend/router.ts)
- [tensorboard/default.py](tensorboard/default.py)
- [tensorboard/default_test.py](tensorboard/default_test.py)
- [tensorboard/http_api.md](tensorboard/http_api.md)
- [tensorboard/main.py](tensorboard/main.py)
- [tensorboard/main_dev.py](tensorboard/main_dev.py)
- [tensorboard/main_lib.py](tensorboard/main_lib.py)
- [tensorboard/plugins/base_plugin.py](tensorboard/plugins/base_plugin.py)
- [tensorboard/plugins/core/BUILD](tensorboard/plugins/core/BUILD)
- [tensorboard/plugins/core/core_plugin.py](tensorboard/plugins/core/core_plugin.py)
- [tensorboard/plugins/core/core_plugin_test.py](tensorboard/plugins/core/core_plugin_test.py)
- [tensorboard/program.py](tensorboard/program.py)
- [tensorboard/program_test.py](tensorboard/program_test.py)
- [tensorboard/test.py](tensorboard/test.py)

</details>



## Purpose and Scope

This document covers the Python-based TensorBoard backend system, which provides the foundational architecture for serving TensorBoard's web application. The core backend system encompasses the main application lifecycle, WSGI application structure, request routing, and integration with the plugin system.

For information about the plugin system architecture and individual plugin implementations, see [Plugin System Architecture](#2.2). For details about data processing and event handling, see [Data Processing Pipeline](#3). For the web frontend architecture, see [Web Frontend Architecture](#5).

## High-Level Architecture

The TensorBoard backend is built around a layered architecture that separates concerns between application lifecycle management, WSGI request handling, and plugin integration:

```mermaid
graph TB
    subgraph "Application Layer"
        TBProgram["TensorBoard (program.py)"]
        TBMain["main.py"]
        TBServer["TensorBoardServer"]
    end
    
    subgraph "WSGI Layer"
        WSGIApp["TensorBoardWSGIApp"]
        RouteHandler["_route_request"]
        ExactRoutes["exact_routes"]
        PrefixRoutes["prefix_routes"]
    end
    
    subgraph "Plugin Layer"
        CorePlugin["CorePlugin"]
        PluginApps["Plugin Applications"]
        PluginRoutes["Plugin Routes"]
    end
    
    subgraph "Middleware Stack"
        AuthMiddleware["auth_context_middleware"]
        PathPrefixMiddleware["path_prefix"]
        SecurityMiddleware["security_validator"]
        ErrorHandling["_handling_errors"]
    end
    
    TBMain --> TBProgram
    TBProgram --> WSGIApp
    WSGIApp --> RouteHandler
    RouteHandler --> ExactRoutes
    RouteHandler --> PrefixRoutes
    
    CorePlugin --> PluginApps
    PluginApps --> PluginRoutes
    PluginRoutes --> ExactRoutes
    PluginRoutes --> PrefixRoutes
    
    WSGIApp --> AuthMiddleware
    AuthMiddleware --> PathPrefixMiddleware
    PathPrefixMiddleware --> SecurityMiddleware
    SecurityMiddleware --> ErrorHandling
    
    TBProgram --> TBServer
    TBServer --> WSGIApp
```

Sources: [tensorboard/main.py:36-48](), [tensorboard/program.py:85-157](), [tensorboard/backend/application.py:63-146](), [tensorboard/backend/application.py:323-337]()

## Application Lifecycle

The TensorBoard application follows a well-defined lifecycle from startup to serving requests:

### Entry Point and Initialization

The application starts through `main.py`, which initializes the global environment and creates a `TensorBoard` instance:

```mermaid
graph TD
    runMain["run_main()"]
    globalInit["main_lib.global_init()"]
    createTB["TensorBoard(plugins=default.get_plugins())"]
    configure["tensorboard.configure()"]
    appRun["app.run(tensorboard.main)"]
    
    runMain --> globalInit
    globalInit --> createTB
    createTB --> configure
    configure --> appRun
    
    subgraph "TensorBoard Constructor"
        pluginLoaders["plugin_loaders"]
        assetsZipProvider["assets_zip_provider"]
        serverClass["server_class"]
    end
    
    createTB --> pluginLoaders
    createTB --> assetsZipProvider
    createTB --> serverClass
```

Sources: [tensorboard/main.py:36-48](), [tensorboard/program.py:96-157]()

### Configuration and Flag Processing

The `TensorBoard.configure()` method processes command-line arguments and creates the application's configuration:

```mermaid
graph TD
    configure["configure(argv, **kwargs)"]
    baseParser["argparse_flags.ArgumentParser"]
    subparsers["add_subparsers()"]
    serveParser["serve subcommand parser"]
    
    configure --> baseParser
    baseParser --> subparsers
    subparsers --> serveParser
    
    subgraph "Plugin Flag Processing"
        loaderDefineFlags["loader.define_flags()"]
        loaderFixFlags["loader.fix_flags()"]
    end
    
    serveParser --> loaderDefineFlags
    configure --> loaderFixFlags
    
    subgraph "Result"
        flagsNamespace["flags: argparse.Namespace"]
        cacheKey["cache_key"]
    end
    
    configure --> flagsNamespace
    configure --> cacheKey
```

Sources: [tensorboard/program.py:158-252]()

### Server Creation and Startup

The `TensorBoard.main()` method creates the server and starts serving requests:

```mermaid
graph TD
    main["main()"]
    makeServer["_make_server()"]
    makeDataProvider["_make_data_provider()"]
    createWSGIApp["TensorBoardWSGIApp()"]
    serverClass["server_class(app, flags)"]
    
    main --> makeServer
    makeServer --> makeDataProvider
    makeServer --> createWSGIApp
    makeServer --> serverClass
    
    subgraph "Server Lifecycle"
        printServing["server.print_serving_message()"]
        registerInfo["_register_info()"]
        serveForever["server.serve_forever()"]
    end
    
    makeServer --> printServing
    printServing --> registerInfo
    registerInfo --> serveForever
```

Sources: [tensorboard/program.py:280-303](), [tensorboard/program.py:466-476]()

## WSGI Application Structure

The `TensorBoardWSGIApp` class implements the core WSGI application that handles HTTP requests:

### Application Construction

```mermaid
graph TD
    WSGIApp["TensorBoardWSGIApp.__init__()"]
    plugins["plugins: List[TBPlugin]"]
    
    WSGIApp --> plugins
    
    subgraph "Route Registration"
        exactRoutes["exact_routes: Dict[str, WSGI_APP]"]
        prefixRoutes["prefix_routes: OrderedDict[str, WSGI_APP]"]
        pluginApps["plugin.get_plugin_apps()"]
    end
    
    plugins --> pluginApps
    pluginApps --> exactRoutes
    pluginApps --> prefixRoutes
    
    subgraph "Core Routes"
        pluginsListing["'/data/plugins_listing'"]
        pluginEntry["'/data/plugin_entry.html'"]
    end
    
    WSGIApp --> pluginsListing
    WSGIApp --> pluginEntry
    
    subgraph "Middleware Stack"
        createWSGIApp["_create_wsgi_app()"]
        routeRequest["_route_request"]
        middlewares["experimental_middlewares"]
    end
    
    WSGIApp --> createWSGIApp
    createWSGIApp --> routeRequest
    createWSGIApp --> middlewares
```

Sources: [tensorboard/backend/application.py:176-321]()

### Request Routing

The WSGI application uses a two-tier routing system with exact matches and prefix matches:

```mermaid
graph TD
    routeRequest["_route_request(environ, start_response)"]
    cleanPath["_clean_path(parsed_url.path)"]
    exactMatch["path in exact_routes"]
    prefixMatch["path.startswith(prefix)"]
    
    routeRequest --> cleanPath
    cleanPath --> exactMatch
    exactMatch -->|Yes| exactApp["exact_routes[path]"]
    exactMatch -->|No| prefixMatch
    prefixMatch -->|Yes| prefixApp["prefix_routes[prefix]"]
    prefixMatch -->|No| notFound["404 Not Found"]
    
    subgraph "Route Types"
        coreRoutes["Core Routes<br/>(/data/plugins_listing)"]
        pluginRoutes["Plugin Routes<br/>(/data/plugin/{name}/{route})"]
        wildcardRoutes["Wildcard Routes<br/>(/path/*)"]
    end
    
    exactApp --> coreRoutes
    exactApp --> pluginRoutes
    prefixApp --> wildcardRoutes
```

Sources: [tensorboard/backend/application.py:530-563]()

## Plugin Integration

The core backend system integrates with the plugin system through well-defined interfaces:

### Plugin Loading and Registration

```mermaid
graph TD
    TBWSGIApp["TensorBoardWSGIApp.__init__()"]
    
    subgraph "Plugin Processing"
        pluginLoop["for plugin in plugins"]
        validateName["validate plugin_name"]
        getApps["plugin.get_plugin_apps()"]
        registerRoutes["register routes"]
    end
    
    TBWSGIApp --> pluginLoop
    pluginLoop --> validateName
    validateName --> getApps
    getApps --> registerRoutes
    
    subgraph "Route Registration"
        corePluginRoutes["CorePlugin: direct routes"]
        otherPluginRoutes["Other plugins: /data/plugin/{name}/{route}"]
    end
    
    registerRoutes --> corePluginRoutes
    registerRoutes --> otherPluginRoutes
    
    subgraph "Validation Rules"
        pluginNameValid["plugin_name matches [A-Za-z0-9_-]+"]
        routeStartsSlash["route starts with '/'"]
        uniqueNames["unique plugin names"]
    end
    
    validateName --> pluginNameValid
    registerRoutes --> routeStartsSlash
    validateName --> uniqueNames
```

Sources: [tensorboard/backend/application.py:242-308]()

### Core Plugin Special Handling

The `CorePlugin` receives special treatment in the routing system:

```mermaid
graph TD
    pluginType["type(plugin) is CorePlugin"]
    
    pluginType -->|Yes| directRoute["path = route"]
    pluginType -->|No| prefixedRoute["path = /data/plugin/{name}{route}"]
    
    subgraph "CorePlugin Routes"
        dataEnvironment["'/data/environment'"]
        dataRuns["'/data/runs'"]
        staticAssets["'/{asset_path}'"]
        indexHtml["'/index.html', '/'"]
    end
    
    directRoute --> dataEnvironment
    directRoute --> dataRuns
    directRoute --> staticAssets
    directRoute --> indexHtml
    
    subgraph "Other Plugin Routes"
        pluginData["'/data/plugin/{name}/data'"]
        pluginAssets["'/data/plugin/{name}/assets'"]
    end
    
    prefixedRoute --> pluginData
    prefixedRoute --> pluginAssets
```

Sources: [tensorboard/backend/application.py:277-288](), [tensorboard/plugins/core/core_plugin.py:81-99]()

## Request Handling Pipeline

The request handling pipeline processes incoming HTTP requests through multiple layers:

### Middleware Stack

```mermaid
graph TD
    incomingRequest["HTTP Request"]
    
    subgraph "Middleware Layers (Applied in Reverse Order)"
        securityValidator["SecurityValidatorMiddleware"]
        pathPrefix["PathPrefixMiddleware"]
        experimentId["ExperimentIdMiddleware"]
        emptyPathRedirect["EmptyPathRedirectMiddleware"]
        clientFeatureFlags["ClientFeatureFlagsMiddleware"]
        authContext["AuthContextMiddleware"]
        experimentalMiddlewares["experimental_middlewares"]
    end
    
    subgraph "Core Application"
        routeRequest["_route_request"]
        routeHandler["Route Handler"]
        response["HTTP Response"]
    end
    
    incomingRequest --> securityValidator
    securityValidator --> pathPrefix
    pathPrefix --> experimentId
    experimentId --> emptyPathRedirect
    emptyPathRedirect --> clientFeatureFlags
    clientFeatureFlags --> authContext
    authContext --> experimentalMiddlewares
    experimentalMiddlewares --> routeRequest
    routeRequest --> routeHandler
    routeHandler --> response
```

Sources: [tensorboard/backend/application.py:323-337]()

### Error Handling

The system includes comprehensive error handling for both public and internal errors:

```mermaid
graph TD
    errorWrapper["_handling_errors wrapper"]
    
    subgraph "Error Types"
        publicError["errors.PublicError"]
        internalError["Other Exceptions"]
    end
    
    errorWrapper --> publicError
    errorWrapper --> internalError
    
    subgraph "Error Responses"
        publicResponse["HTTP Response<br/>status=e.http_code<br/>body=str(e)"]
        internalPropagation["Exception propagated<br/>to server"]
    end
    
    publicError --> publicResponse
    internalError --> internalPropagation
    
    subgraph "Public Error Examples"
        unauthenticated["UnauthenticatedError (401)"]
        notFound["NotFoundError (404)"]
        forbidden["ForbiddenError (403)"]
    end
    
    publicError --> unauthenticated
    publicError --> notFound
    publicError --> forbidden
```

Sources: [tensorboard/backend/application.py:566-583]()

## Core Plugin Functionality

The `CorePlugin` provides essential TensorBoard functionality including static asset serving and core data endpoints:

### Asset Serving

```mermaid
graph TD
    corePlugin["CorePlugin"]
    assetsZipProvider["assets_zip_provider"]
    
    subgraph "Asset Processing"
        zipFile["ZipFile(assets_zip_provider())"]
        assetLoop["for path in zip.namelist()"]
        gzipAssets["_gzip(content)"]
        serveAsset["_serve_asset()"]
    end
    
    corePlugin --> assetsZipProvider
    assetsZipProvider --> zipFile
    zipFile --> assetLoop
    assetLoop --> gzipAssets
    gzipAssets --> serveAsset
    
    subgraph "Special Cases"
        indexHtml["index.html: no gzip"]
        jsFiles["*.js: cache based on _file_hash"]
        otherFiles["other files: gzipped"]
    end
    
    assetLoop --> indexHtml
    assetLoop --> jsFiles
    assetLoop --> otherFiles
    
    subgraph "Route Mappings"
        rootRoute["'/' -> '/index.html'"]
        assetRoute["'/{path}' -> gzipped content"]
    end
    
    serveAsset --> rootRoute
    serveAsset --> assetRoute
```

Sources: [tensorboard/plugins/core/core_plugin.py:101-123](), [tensorboard/plugins/core/core_plugin.py:134-151]()

### Data Endpoints

```mermaid
graph TD
    corePlugin["CorePlugin.get_plugin_apps()"]
    
    subgraph "Core Data Endpoints"
        environment["'/data/environment'"]
        runs["'/data/runs'"]
        logdir["'/data/logdir'"]
        experiments["'/data/experiments'"]
        notifications["'/data/notifications'"]
        windowProperties["'/data/window_properties'"]
    end
    
    corePlugin --> environment
    corePlugin --> runs
    corePlugin --> logdir
    corePlugin --> experiments
    corePlugin --> notifications
    corePlugin --> windowProperties
    
    subgraph "Data Sources"
        dataProvider["self._data_provider"]
        flags["self._flags"]
        windowTitle["self._window_title"]
    end
    
    environment --> dataProvider
    runs --> dataProvider
    environment --> flags
    environment --> windowTitle
    
    subgraph "Response Processing"
        environmentResponse["version, data_location, window_title"]
        runsResponse["sorted run names"]
        experimentsResponse["experiments list"]
    end
    
    environment --> environmentResponse
    runs --> runsResponse
    experiments --> experimentsResponse
```

Sources: [tensorboard/plugins/core/core_plugin.py:81-99](), [tensorboard/plugins/core/core_plugin.py:178-204](), [tensorboard/plugins/core/core_plugin.py:247-264]()

---

# Page: WSGI Application

# WSGI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/BUILD](tensorboard/BUILD)
- [tensorboard/assets.py](tensorboard/assets.py)
- [tensorboard/assets_test.py](tensorboard/assets_test.py)
- [tensorboard/backend/BUILD](tensorboard/backend/BUILD)
- [tensorboard/backend/application.py](tensorboard/backend/application.py)
- [tensorboard/backend/application_test.py](tensorboard/backend/application_test.py)
- [tensorboard/components/tf_backend/backend.ts](tensorboard/components/tf_backend/backend.ts)
- [tensorboard/components/tf_backend/router.ts](tensorboard/components/tf_backend/router.ts)
- [tensorboard/default.py](tensorboard/default.py)
- [tensorboard/default_test.py](tensorboard/default_test.py)
- [tensorboard/http_api.md](tensorboard/http_api.md)
- [tensorboard/main.py](tensorboard/main.py)
- [tensorboard/main_dev.py](tensorboard/main_dev.py)
- [tensorboard/main_lib.py](tensorboard/main_lib.py)
- [tensorboard/plugins/base_plugin.py](tensorboard/plugins/base_plugin.py)
- [tensorboard/plugins/core/BUILD](tensorboard/plugins/core/BUILD)
- [tensorboard/plugins/core/core_plugin.py](tensorboard/plugins/core/core_plugin.py)
- [tensorboard/plugins/core/core_plugin_test.py](tensorboard/plugins/core/core_plugin_test.py)
- [tensorboard/program.py](tensorboard/program.py)
- [tensorboard/program_test.py](tensorboard/program_test.py)
- [tensorboard/test.py](tensorboard/test.py)

</details>



This document covers TensorBoard's WSGI (Web Server Gateway Interface) application implementation, which serves as the core HTTP server backend that handles web requests and routes them to appropriate plugins. The WSGI application is responsible for request routing, middleware processing, plugin integration, and static asset serving.

For information about the broader TensorBoard backend architecture, see [Core Backend System](#2). For details about individual plugin implementations, see [Plugin System](#4).

## Architecture Overview

The TensorBoard WSGI application follows a layered architecture with a central routing system that delegates requests to plugins and handles static assets.

### WSGI Application Structure

```mermaid
graph TB
    TensorBoardWSGIApp["TensorBoardWSGIApp()<br/>Factory Function"]
    TensorBoardWSGI["TensorBoardWSGI<br/>Main WSGI Class"]
    
    subgraph "Core Components"
        Router["_route_request()<br/>Request Router"]
        ExactRoutes["exact_routes<br/>Dict[str, Callable]"]
        PrefixRoutes["prefix_routes<br/>OrderedDict[str, Callable]"]
    end
    
    subgraph "Middleware Stack"
        ErrorHandler["_handling_errors()<br/>Error Middleware"]
        SecurityValidator["SecurityValidatorMiddleware"]
        PathPrefix["PathPrefixMiddleware"]
        ExperimentId["ExperimentIdMiddleware"]
        EmptyRedirect["EmptyPathRedirectMiddleware"]
        FeatureFlags["ClientFeatureFlagsMiddleware"]
        AuthContext["AuthContextMiddleware"]
    end
    
    subgraph "Plugin Integration"
        PluginApps["plugin.get_plugin_apps()"]
        CorePlugin["CorePlugin<br/>Static Assets"]
        DataPlugins["Data Plugins<br/>(scalar, image, etc.)"]
    end
    
    TensorBoardWSGIApp --> TensorBoardWSGI
    TensorBoardWSGI --> Router
    Router --> ExactRoutes
    Router --> PrefixRoutes
    
    TensorBoardWSGI --> ErrorHandler
    ErrorHandler --> SecurityValidator
    SecurityValidator --> PathPrefix
    PathPrefix --> ExperimentId
    ExperimentId --> EmptyRedirect
    EmptyRedirect --> FeatureFlags
    FeatureFlags --> AuthContext
    AuthContext --> Router
    
    PluginApps --> ExactRoutes
    PluginApps --> PrefixRoutes
    CorePlugin --> PluginApps
    DataPlugins --> PluginApps
```

Sources: [tensorboard/backend/application.py:63-146](), [tensorboard/backend/application.py:173-338]()

## Core Components

### TensorBoardWSGIApp Factory Function

The `TensorBoardWSGIApp` function serves as the main factory for creating WSGI applications. It handles plugin loading, context creation, and middleware configuration.

| Parameter | Type | Description |
|-----------|------|-------------|
| `flags` | `argparse.Namespace` | CLI flags and configuration |
| `plugins` | `List[TBPlugin]` | List of plugin instances or loaders |
| `data_provider` | `DataProvider` | Data access interface |
| `assets_zip_provider` | `Callable` | Static asset provider |
| `deprecated_multiplexer` | `EventMultiplexer` | Legacy data multiplexer |
| `auth_providers` | `Dict` | Authentication providers |
| `experimental_middlewares` | `List` | Additional WSGI middlewares |

### TensorBoardWSGI Class

The `TensorBoardWSGI` class is the core WSGI application that implements the WSGI callable interface and handles all HTTP requests.

```mermaid
graph TB
    WSGIApp["TensorBoardWSGI.__call__()<br/>WSGI Entry Point"]
    RouteRequest["_route_request()<br/>Request Routing"]
    
    subgraph "Route Tables"
        ExactRoutes["exact_routes<br/>{'/data/plugins_listing': handler}"]
        PrefixRoutes["prefix_routes<br/>{'/data/plugin/': handler}"]
    end
    
    subgraph "Core Routes"
        PluginsListing["/data/plugins_listing<br/>_serve_plugins_listing()"]
        PluginEntry["/data/plugin_entry.html<br/>_serve_plugin_entry()"]
    end
    
    subgraph "Plugin Routes"
        PluginPrefix["/data/plugin/{name}/*<br/>Plugin Handlers"]
        CoreRoutes["Core Plugin Routes<br/>/, /data/*, static assets"]
    end
    
    WSGIApp --> RouteRequest
    RouteRequest --> ExactRoutes
    RouteRequest --> PrefixRoutes
    
    ExactRoutes --> PluginsListing
    ExactRoutes --> PluginEntry
    PrefixRoutes --> PluginPrefix
    PrefixRoutes --> CoreRoutes
```

Sources: [tensorboard/backend/application.py:173-338](), [tensorboard/backend/application.py:518-563]()

## Request Routing System

The WSGI application uses a two-tier routing system with exact matches taking precedence over prefix matches.

### Route Resolution Process

```mermaid
graph TB
    Request["HTTP Request<br/>request.path"]
    CleanPath["_clean_path()<br/>Remove trailing slash"]
    
    subgraph "Route Matching"
        ExactCheck["path in exact_routes?"]
        PrefixCheck["path.startswith(prefix)?"]
        NotFound["404 Not Found"]
    end
    
    subgraph "Route Handlers"
        ExactHandler["exact_routes[path]"]
        PrefixHandler["prefix_routes[prefix]"]
    end
    
    Request --> CleanPath
    CleanPath --> ExactCheck
    ExactCheck -->|Yes| ExactHandler
    ExactCheck -->|No| PrefixCheck
    PrefixCheck -->|Yes| PrefixHandler
    PrefixCheck -->|No| NotFound
```

### Key Route Patterns

| Route Pattern | Type | Handler | Description |
|---------------|------|---------|-------------|
| `/data/plugins_listing` | Exact | `_serve_plugins_listing()` | Plugin metadata and status |
| `/data/plugin_entry.html` | Exact | `_serve_plugin_entry()` | Plugin iframe entry point |
| `/data/plugin/{name}/*` | Prefix | Plugin handler | Plugin-specific routes |
| `/` | Exact | CorePlugin | Main dashboard |
| `/data/environment` | Exact | CorePlugin | Environment metadata |
| `/data/runs` | Exact | CorePlugin | Available runs |

Sources: [tensorboard/backend/application.py:230-320](), [tensorboard/backend/application.py:530-563]()

## Plugin Integration

The WSGI application integrates with TensorBoard's plugin system by registering plugin routes and serving plugin metadata.

### Plugin Route Registration

```mermaid
graph TB
    PluginInit["Plugin Initialization"]
    GetApps["plugin.get_plugin_apps()"]
    
    subgraph "Route Processing"
        ValidateRoute["Validate route format"]
        CheckWildcard["Check for wildcard /*"]
        BuildPath["Build full path"]
    end
    
    subgraph "Route Storage"
        ExactRoute["exact_routes[path] = handler"]
        PrefixRoute["prefix_routes[prefix] = handler"]
    end
    
    PluginInit --> GetApps
    GetApps --> ValidateRoute
    ValidateRoute --> CheckWildcard
    CheckWildcard -->|No wildcard| BuildPath
    CheckWildcard -->|Has wildcard| BuildPath
    BuildPath --> ExactRoute
    BuildPath --> PrefixRoute
```

### Plugin Metadata Service

The `/data/plugins_listing` endpoint provides frontend-consumable metadata about available plugins:

```python
{
  "plugin_name": {
    "enabled": bool,
    "loading_mechanism": {
      "type": "CUSTOM_ELEMENT" | "IFRAME" | "NG_COMPONENT" | "NONE",
      "element_name": str,  # for CUSTOM_ELEMENT
      "module_path": str    # for IFRAME
    },
    "tab_name": str,
    "disable_reload": bool,
    "remove_dom": bool
  }
}
```

Sources: [tensorboard/backend/application.py:242-320](), [tensorboard/backend/application.py:398-516]()

## Middleware Stack

The WSGI application applies a stack of middleware for cross-cutting concerns like security, authentication, and request processing.

### Middleware Application Order

```mermaid
graph TB
    Request["HTTP Request"]
    
    subgraph "Middleware Stack (Outside to Inside)"
        ErrorHandling["_handling_errors()<br/>Error Handling"]
        Security["SecurityValidatorMiddleware<br/>Security Headers"]
        PathPrefix["PathPrefixMiddleware<br/>Path Prefix Handling"]
        ExperimentId["ExperimentIdMiddleware<br/>Experiment ID Extraction"]
        EmptyRedirect["EmptyPathRedirectMiddleware<br/>Empty Path Redirect"]
        FeatureFlags["ClientFeatureFlagsMiddleware<br/>Feature Flag Processing"]
        AuthContext["AuthContextMiddleware<br/>Authentication Context"]
    end
    
    CoreApp["_route_request()<br/>Core Routing"]
    
    Request --> ErrorHandling
    ErrorHandling --> Security
    Security --> PathPrefix
    PathPrefix --> ExperimentId
    ExperimentId --> EmptyRedirect
    EmptyRedirect --> FeatureFlags
    FeatureFlags --> AuthContext
    AuthContext --> CoreApp
```

Sources: [tensorboard/backend/application.py:323-337]()

## Static Asset Handling

The CorePlugin handles static asset serving through the WSGI application, including HTML, JavaScript, CSS, and other web assets.

### Asset Serving Architecture

```mermaid
graph TB
    AssetsZip["assets_zip_provider()<br/>Zip File Provider"]
    CorePlugin["CorePlugin<br/>Asset Handler"]
    
    subgraph "Asset Processing"
        ReadZip["Read from ZIP<br/>zip_.read(path)"]
        GzipAsset["_gzip()<br/>Compress Asset"]
        ServeAsset["_serve_asset()<br/>Serve with Headers"]
    end
    
    subgraph "Special Cases"
        IndexHTML["index.html<br/>_serve_index()"]
        JSCache["JS Files<br/>Cache Headers"]
    end
    
    AssetsZip --> CorePlugin
    CorePlugin --> ReadZip
    ReadZip --> GzipAsset
    GzipAsset --> ServeAsset
    
    ReadZip --> IndexHTML
    ServeAsset --> JSCache
```

### Asset Caching Strategy

| Asset Type | Cache Strategy | Headers |
|------------|----------------|---------|
| `index.html` | No cache | `Cache-Control: no-cache, must-revalidate` |
| JavaScript with `_file_hash` | 1 day cache | `Cache-Control: private, max-age=86400` |
| JavaScript without hash | No cache | `Cache-Control: no-cache, must-revalidate` |
| Other assets | Conditional | Based on `_file_hash` parameter |

Sources: [tensorboard/plugins/core/core_plugin.py:101-151](), [tensorboard/plugins/core/core_plugin.py:134-151]()

## Request Lifecycle

The complete request lifecycle shows how an HTTP request flows through the WSGI application.

### Request Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant WSGIApp as "TensorBoardWSGI"
    participant Middleware as "Middleware Stack"
    participant Router as "_route_request()"
    participant Handler as "Route Handler"
    participant Plugin as "Plugin/CorePlugin"
    
    Client->>WSGIApp: HTTP Request
    WSGIApp->>Middleware: Apply middleware stack
    Middleware->>Router: Route request
    Router->>Router: _clean_path()
    Router->>Router: Check exact_routes
    Router->>Router: Check prefix_routes
    Router->>Handler: Execute handler
    Handler->>Plugin: Delegate to plugin
    Plugin->>Handler: Return response
    Handler->>Router: WSGI response
    Router->>Middleware: Response
    Middleware->>WSGIApp: Response
    WSGIApp->>Client: HTTP Response
```

Sources: [tensorboard/backend/application.py:518-563](), [tensorboard/backend/application.py:530-563]()

## Error Handling

The WSGI application includes comprehensive error handling for both public and internal errors.

### Error Processing

```mermaid
graph TB
    Request["HTTP Request"]
    Handler["Route Handler"]
    
    subgraph "Error Types"
        PublicError["errors.PublicError<br/>(4xx, 5xx with message)"]
        InternalError["Internal Exception<br/>(500, opaque)"]
    end
    
    subgraph "Error Responses"
        PublicResponse["HTTP Response<br/>error.http_code + message"]
        InternalResponse["Exception Propagation<br/>Server handles as 500"]
    end
    
    Request --> Handler
    Handler --> PublicError
    Handler --> InternalError
    PublicError --> PublicResponse
    InternalError --> InternalResponse
```

Sources: [tensorboard/backend/application.py:566-583]()

---

# Page: Plugin System Architecture

# Plugin System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/BUILD](tensorboard/BUILD)
- [tensorboard/assets.py](tensorboard/assets.py)
- [tensorboard/assets_test.py](tensorboard/assets_test.py)
- [tensorboard/backend/BUILD](tensorboard/backend/BUILD)
- [tensorboard/backend/application.py](tensorboard/backend/application.py)
- [tensorboard/backend/application_test.py](tensorboard/backend/application_test.py)
- [tensorboard/backend/event_processing/plugin_asset_util.py](tensorboard/backend/event_processing/plugin_asset_util.py)
- [tensorboard/components/tf_backend/backend.ts](tensorboard/components/tf_backend/backend.ts)
- [tensorboard/components/tf_backend/router.ts](tensorboard/components/tf_backend/router.ts)
- [tensorboard/default.py](tensorboard/default.py)
- [tensorboard/default_test.py](tensorboard/default_test.py)
- [tensorboard/http_api.md](tensorboard/http_api.md)
- [tensorboard/main.py](tensorboard/main.py)
- [tensorboard/main_dev.py](tensorboard/main_dev.py)
- [tensorboard/main_lib.py](tensorboard/main_lib.py)
- [tensorboard/plugin_util.py](tensorboard/plugin_util.py)
- [tensorboard/plugin_util_test.py](tensorboard/plugin_util_test.py)
- [tensorboard/plugins/audio/BUILD](tensorboard/plugins/audio/BUILD)
- [tensorboard/plugins/audio/audio_plugin.py](tensorboard/plugins/audio/audio_plugin.py)
- [tensorboard/plugins/audio/audio_plugin_test.py](tensorboard/plugins/audio/audio_plugin_test.py)
- [tensorboard/plugins/base_plugin.py](tensorboard/plugins/base_plugin.py)
- [tensorboard/plugins/core/BUILD](tensorboard/plugins/core/BUILD)
- [tensorboard/plugins/core/core_plugin.py](tensorboard/plugins/core/core_plugin.py)
- [tensorboard/plugins/core/core_plugin_test.py](tensorboard/plugins/core/core_plugin_test.py)
- [tensorboard/plugins/distribution/BUILD](tensorboard/plugins/distribution/BUILD)
- [tensorboard/plugins/distribution/compressor.py](tensorboard/plugins/distribution/compressor.py)
- [tensorboard/plugins/distribution/compressor_test.py](tensorboard/plugins/distribution/compressor_test.py)
- [tensorboard/plugins/distribution/distributions_plugin.py](tensorboard/plugins/distribution/distributions_plugin.py)
- [tensorboard/plugins/distribution/distributions_plugin_test.py](tensorboard/plugins/distribution/distributions_plugin_test.py)
- [tensorboard/plugins/distribution/metadata.py](tensorboard/plugins/distribution/metadata.py)
- [tensorboard/plugins/histogram/BUILD](tensorboard/plugins/histogram/BUILD)
- [tensorboard/plugins/histogram/histograms_plugin.py](tensorboard/plugins/histogram/histograms_plugin.py)
- [tensorboard/plugins/histogram/histograms_plugin_test.py](tensorboard/plugins/histogram/histograms_plugin_test.py)
- [tensorboard/plugins/image/BUILD](tensorboard/plugins/image/BUILD)
- [tensorboard/plugins/image/images_plugin.py](tensorboard/plugins/image/images_plugin.py)
- [tensorboard/plugins/image/images_plugin_test.py](tensorboard/plugins/image/images_plugin_test.py)
- [tensorboard/plugins/metrics/BUILD](tensorboard/plugins/metrics/BUILD)
- [tensorboard/plugins/metrics/metrics_plugin.py](tensorboard/plugins/metrics/metrics_plugin.py)
- [tensorboard/plugins/projector/BUILD](tensorboard/plugins/projector/BUILD)
- [tensorboard/plugins/projector/__init__.py](tensorboard/plugins/projector/__init__.py)
- [tensorboard/plugins/projector/metadata.py](tensorboard/plugins/projector/metadata.py)
- [tensorboard/plugins/projector/projector_api_test.py](tensorboard/plugins/projector/projector_api_test.py)
- [tensorboard/plugins/projector/projector_plugin.py](tensorboard/plugins/projector/projector_plugin.py)
- [tensorboard/plugins/projector/projector_plugin_test.py](tensorboard/plugins/projector/projector_plugin_test.py)
- [tensorboard/plugins/scalar/BUILD](tensorboard/plugins/scalar/BUILD)
- [tensorboard/plugins/scalar/scalars_plugin.py](tensorboard/plugins/scalar/scalars_plugin.py)
- [tensorboard/plugins/scalar/scalars_plugin_test.py](tensorboard/plugins/scalar/scalars_plugin_test.py)
- [tensorboard/plugins/text/BUILD](tensorboard/plugins/text/BUILD)
- [tensorboard/plugins/text/text_plugin.py](tensorboard/plugins/text/text_plugin.py)
- [tensorboard/plugins/text/text_plugin_test.py](tensorboard/plugins/text/text_plugin_test.py)
- [tensorboard/program.py](tensorboard/program.py)
- [tensorboard/program_test.py](tensorboard/program_test.py)
- [tensorboard/test.py](tensorboard/test.py)
- [tensorboard/util/BUILD](tensorboard/util/BUILD)
- [tensorboard/util/img_mime_type_detector.py](tensorboard/util/img_mime_type_detector.py)

</details>



This document describes TensorBoard's plugin system architecture, which provides a modular framework for extending TensorBoard with custom visualization and data processing capabilities. The plugin system allows for both first-party plugins (bundled with TensorBoard) and third-party plugins (loaded dynamically).

For information about specific plugin implementations, see [Plugin System](#4). For details about the WSGI application structure, see [WSGI Application](#2.1).

## Plugin Interface Design

The plugin system is built around a core interface that defines how plugins integrate with TensorBoard's backend and frontend systems.

### Base Plugin Interface

The foundation of the plugin system is the `TBPlugin` abstract class, which defines the contract all plugins must implement:

```mermaid
classDiagram
    class TBPlugin {
        <<abstract>>
        +plugin_name: str
        +__init__(context: TBContext)
        +get_plugin_apps()* dict
        +is_active()* bool
        +frontend_metadata() FrontendMetadata
        +data_plugin_names() collection
    }
    
    class TBContext {
        +data_provider: DataProvider
        +flags: Namespace
        +logdir: str
        +multiplexer: EventMultiplexer
        +assets_zip_provider: callable
        +plugin_name_to_instance: dict
        +sampling_hints: dict
        +window_title: str
    }
    
    class FrontendMetadata {
        +disable_reload: bool
        +element_name: str
        +es_module_path: str
        +remove_dom: bool
        +tab_name: str
        +is_ng_component: bool
    }
    
    TBPlugin --> TBContext : receives
    TBPlugin --> FrontendMetadata : returns
```

The `TBPlugin` class requires plugins to implement two core methods:
- `get_plugin_apps()`: Returns a dictionary mapping URL routes to WSGI applications
- `is_active()`: Determines if the plugin has data to display and should be enabled

**Sources:** [tensorboard/plugins/base_plugin.py:26-102]()

### Plugin Loading System

TensorBoard uses a loader pattern to handle plugin instantiation and error recovery:

```mermaid
graph TD
    TBLoader["TBLoader"] --> |"load(context)"| TBPlugin["TBPlugin"]
    BasicLoader["BasicLoader"] --> |"wraps"| TBPlugin
    
    make_plugin_loader["make_plugin_loader()"] --> |"creates"| TBLoader
    
    PluginClass["Plugin Class"] --> |"if TBPlugin subclass"| BasicLoader
    LoaderClass["Loader Class"] --> |"if TBLoader subclass"| TBLoader
    LoaderInstance["Loader Instance"] --> |"if TBLoader instance"| TBLoader
    
    make_plugin_loader --> |"handles"| PluginClass
    make_plugin_loader --> |"handles"| LoaderClass
    make_plugin_loader --> |"handles"| LoaderInstance
```

The `make_plugin_loader()` function handles three plugin specification formats:
- Direct `TBPlugin` subclasses (wrapped in `BasicLoader`)
- `TBLoader` subclasses (instantiated)
- `TBLoader` instances (used directly)

**Sources:** [tensorboard/backend/application.py:149-170]()

## Plugin Registration and Routing

The `TensorBoardWSGI` class manages plugin registration and HTTP request routing through a two-phase process.

### Plugin Registration Flow

```mermaid
sequenceDiagram
    participant TB as TensorBoard
    participant App as TensorBoardWSGIApp
    participant WSGI as TensorBoardWSGI
    participant Plugin as TBPlugin
    
    TB->>App: create with plugin_loaders
    App->>WSGI: __init__(plugins)
    
    loop for each plugin_spec
        App->>App: make_plugin_loader(plugin_spec)
        App->>Plugin: loader.load(context)
        App->>WSGI: add to plugins list
    end
    
    WSGI->>WSGI: validate plugin_names
    WSGI->>Plugin: get_plugin_apps()
    WSGI->>WSGI: register routes
    WSGI->>WSGI: create WSGI app
```

During initialization, the system:
1. Converts plugin specifications to `TBLoader` instances
2. Loads plugins using the `TBContext`
3. Validates plugin names for uniqueness and format
4. Registers plugin routes with the WSGI application

**Sources:** [tensorboard/backend/application.py:108-146](), [tensorboard/backend/application.py:176-320]()

### Route Registration System

Plugin routes are registered in a hierarchical pattern:

```mermaid
graph TD
    subgraph "Route Registration"
        PluginApps["plugin.get_plugin_apps()"] --> |"returns"| RouteDict["{'/route': wsgi_app}"]
        RouteDict --> |"prefixed with"| PluginPath["/data/plugin/{plugin_name}/route"]
        PluginPath --> |"stored in"| ExactRoutes["exact_routes"]
        
        WildcardRoute["/route/*"] --> |"becomes"| PrefixPath["/data/plugin/{plugin_name}/route/"]
        PrefixPath --> |"stored in"| PrefixRoutes["prefix_routes"]
    end
    
    subgraph "Core Plugin Exception"
        CorePlugin["CorePlugin"] --> |"routes serve at"| RootPath["/route"]
        RootPath --> |"no plugin prefix"| ExactRoutes
    end
    
    subgraph "Special Routes"
        PluginsListing["/data/plugins_listing"] --> ExactRoutes
        PluginEntry["/data/plugin_entry.html"] --> ExactRoutes
    end
```

The routing system supports:
- Exact route matching for specific endpoints
- Prefix route matching for wildcard paths (ending with `/*`)
- Special handling for `CorePlugin` routes (no prefix)
- Built-in routes for plugin discovery and loading

**Sources:** [tensorboard/backend/application.py:230-319]()

## Plugin Lifecycle Management

### Plugin Activation and Discovery

The plugin system includes mechanisms for determining which plugins should be active and visible to users:

```mermaid
flowchart TD
    PluginsListing["/data/plugins_listing"] --> |"calls"| IsActive["plugin.is_active()"]
    IsActive --> |"checks"| DataProvider["data_provider.list_plugins()"]
    DataProvider --> |"returns"| PluginNames["plugin names with data"]
    
    PluginNames --> |"compared with"| DataPluginNames["plugin.data_plugin_names()"]
    DataPluginNames --> |"intersection determines"| ActiveStatus["plugin active status"]
    
    IsActive --> |"fallback to"| PluginIsActive["plugin.is_active() method"]
    PluginIsActive --> |"with error handling"| ActiveStatus
    
    ActiveStatus --> |"combined with"| FrontendMetadata["plugin.frontend_metadata()"]
    FrontendMetadata --> |"produces"| PluginListing["plugin listing response"]
```

The activation logic:
1. Checks if the plugin has data via `DataProvider.list_plugins()`
2. Compares available data plugins with `plugin.data_plugin_names()`
3. Falls back to calling `plugin.is_active()` if no data provider match
4. Includes error handling for plugin failures

**Sources:** [tensorboard/backend/application.py:408-449]()

### Experimental Plugin Support

The system includes support for experimental plugins that are only activated when explicitly requested:

```mermaid
graph LR
    ExperimentalPlugins["experimental_plugins set"] --> |"contains"| PluginName["plugin_name"]
    URLParam["?experimentalPlugin=name"] --> |"enables"| PluginName
    
    PluginName --> |"if not in URL"| Skip["skip in plugins_listing"]
    PluginName --> |"if in URL"| Include["include in plugins_listing"]
    
    Skip --> |"plugin not visible"| Frontend["Frontend"]
    Include --> |"plugin visible"| Frontend
```

**Sources:** [tensorboard/backend/application.py:417-422]()

## Frontend Integration

### Plugin Loading Mechanisms

TensorBoard supports multiple frontend loading mechanisms for plugins:

```mermaid
graph TD
    subgraph "Frontend Loading Types"
        NgComponent["NG_COMPONENT"] --> |"is_ng_component=True"| BuiltinAngular["Built-in Angular Components"]
        CustomElement["CUSTOM_ELEMENT"] --> |"element_name set"| LegacyPolymer["Legacy Polymer Components"]
        Iframe["IFRAME"] --> |"es_module_path set"| ModernES["Modern ES Module Plugins"]
        None["NONE"] --> |"fallback"| FrontendRegistry["Frontend Registry Lookup"]
    end
    
    subgraph "Plugin Metadata"
        FrontendMetadata["FrontendMetadata"] --> |"determines"| LoadingMechanism["loading_mechanism"]
        LoadingMechanism --> NgComponent
        LoadingMechanism --> CustomElement
        LoadingMechanism --> Iframe
        LoadingMechanism --> None
    end
    
    subgraph "Validation"
        NgComponent --> |"validates mutually exclusive"| ElementName["element_name"]
        NgComponent --> |"validates mutually exclusive"| EsModulePath["es_module_path"]
        CustomElement --> |"validates mutually exclusive"| EsModulePath
    end
```

The frontend metadata system enforces mutual exclusivity between loading mechanisms and provides different integration paths for different plugin types.

**Sources:** [tensorboard/backend/application.py:465-513]()

### Plugin Entry Point System

For ES module plugins, TensorBoard provides a special entry point system:

```mermaid
sequenceDiagram
    participant Browser as Browser
    participant Backend as TensorBoard Backend
    participant Plugin as Plugin
    
    Browser->>Backend: GET /data/plugin_entry.html?name=plugin_name
    Backend->>Plugin: get frontend_metadata()
    Plugin->>Backend: returns es_module_path
    Backend->>Backend: validate module_path (non-absolute)
    Backend->>Backend: generate HTML with import()
    Backend->>Backend: create script SHA256 hash
    Backend->>Browser: return HTML with CSP headers
    Browser->>Browser: execute import(module_path)
    Browser->>Plugin: call render() function
```

The entry point system:
1. Generates a minimal HTML page with module import
2. Calculates SHA256 hash for Content Security Policy
3. Validates module paths to prevent security issues
4. Provides a standardized plugin loading interface

**Sources:** [tensorboard/backend/application.py:340-396]()

## Default Plugin System

### Static Plugin Configuration

TensorBoard includes a comprehensive set of default plugins configured in a specific order:

```mermaid
graph TD
    subgraph "Default Plugin Loading"
        GetPlugins["get_plugins()"] --> |"combines"| StaticPlugins["get_static_plugins()"]
        GetPlugins --> |"combines"| DynamicPlugins["get_dynamic_plugins()"]
        
        StaticPlugins --> |"returns"| PluginList["_PLUGINS list"]
        DynamicPlugins --> |"discovers via"| EntryPoints["pkg_resources.iter_entry_points()"]
    end
    
    subgraph "Static Plugin Order"
        CorePlugin["CorePluginLoader"] --> |"tab order"| MetricsPlugin["MetricsPlugin"]
        MetricsPlugin --> ScalarsPlugin["ScalarsPlugin"]
        ScalarsPlugin --> CustomScalarsPlugin["CustomScalarsPlugin"]
        CustomScalarsPlugin --> ImagesPlugin["ImagesPlugin"]
        ImagesPlugin --> AudioPlugin["AudioPlugin"]
        AudioPlugin --> DebuggerPlugin["DebuggerV2Plugin"]
        DebuggerPlugin --> GraphsPlugin["GraphsPlugin"]
        GraphsPlugin --> DistributionsPlugin["DistributionsPlugin"]
        DistributionsPlugin --> HistogramsPlugin["HistogramsPlugin"]
        HistogramsPlugin --> TextPlugin["TextPlugin"]
        TextPlugin --> PrCurvesPlugin["PrCurvesPlugin"]
        PrCurvesPlugin --> ProfileRedirectPlugin["ProfileRedirectPlugin"]
        ProfileRedirectPlugin --> HParamsPlugin["HParamsPlugin"]
        HParamsPlugin --> MeshPlugin["MeshPlugin"]
        MeshPlugin --> WitRedirectPlugin["WitRedirectPlugin"]
    end
```

The plugin order determines the tab order in the TensorBoard UI, with core functionality appearing first followed by specialized visualization plugins.

**Sources:** [tensorboard/default.py:55-86]()

### Dynamic Plugin Discovery

The system also supports dynamic plugin loading through Python entry points:

| Entry Point Group | Purpose | Discovery Method |
|-------------------|---------|------------------|
| `tensorboard_plugins` | Third-party plugins | `pkg_resources.iter_entry_points()` |

Dynamic plugins are resolved and added to the plugin list alongside static plugins, allowing for extensibility without modifying TensorBoard's core code.

**Sources:** [tensorboard/default.py:106-126]()

## Plugin Implementation Examples

### Scalar Plugin Architecture

The scalar plugin demonstrates the standard plugin implementation pattern:

```mermaid
graph TD
    subgraph "ScalarsPlugin Implementation"
        ScalarsPlugin["ScalarsPlugin"] --> |"extends"| TBPlugin["TBPlugin"]
        ScalarsPlugin --> |"implements"| GetPluginApps["get_plugin_apps()"]
        ScalarsPlugin --> |"implements"| IsActive["is_active()"]
        ScalarsPlugin --> |"implements"| FrontendMetadata["frontend_metadata()"]
        
        GetPluginApps --> |"returns routes"| Routes["{'/scalars': scalars_route, '/tags': tags_route}"]
        IsActive --> |"returns"| False["False (uses list_plugins)"]
        FrontendMetadata --> |"returns"| ElementName["element_name='tf-scalar-dashboard'"]
    end
    
    subgraph "Route Handlers"
        ScalarsRoute["scalars_route"] --> |"calls"| ScalarsImpl["scalars_impl()"]
        TagsRoute["tags_route"] --> |"calls"| IndexImpl["index_impl()"]
        
        ScalarsImpl --> |"uses"| DataProvider["data_provider.read_scalars()"]
        IndexImpl --> |"uses"| ListScalars["data_provider.list_scalars()"]
    end
```

**Sources:** [tensorboard/plugins/scalar/scalars_plugin.py:45-76]()

### Core Plugin Special Cases

The `CorePlugin` has special handling in the routing system:

```mermaid
graph TD
    subgraph "CorePlugin Special Handling"
        CorePlugin["CorePlugin"] --> |"type check"| TypeCheck["type(plugin) is core_plugin.CorePlugin"]
        TypeCheck --> |"if True"| NoPrefix["route served without /data/plugin prefix"]
        TypeCheck --> |"if False"| WithPrefix["route served with /data/plugin/name prefix"]
        
        NoPrefix --> |"serves"| RootRoutes["/, /data/environment, /data/runs, etc."]
        WithPrefix --> |"serves"| PluginRoutes["/data/plugin/name/route"]
    end
    
    subgraph "CorePlugin Routes"
        DataEnvironment["/data/environment"] --> |"serves"| Environment["environment metadata"]
        DataRuns["/data/runs"] --> |"serves"| Runs["run information"]
        DataLogdir["/data/logdir"] --> |"serves"| Logdir["log directory info"]
        IndexHtml["/index.html"] --> |"serves"| StaticAssets["static assets"]
    end
```

**Sources:** [tensorboard/backend/application.py:277-288](), [tensorboard/plugins/core/core_plugin.py:81-99]()

This architecture provides a flexible, extensible system for adding visualization and data processing capabilities to TensorBoard while maintaining consistency in the plugin interface and integration patterns.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/BUILD](tensorboard/BUILD)
- [tensorboard/assets.py](tensorboard/assets.py)
- [tensorboard/assets_test.py](tensorboard/assets_test.py)
- [tensorboard/backend/BUILD](tensorboard/backend/BUILD)
- [tensorboard/backend/application.py](tensorboard/backend/application.py)
- [tensorboard/backend/application_test.py](tensorboard/backend/application_test.py)
- [tensorboard/components/tf_backend/backend.ts](tensorboard/components/tf_backend/backend.ts)
- [tensorboard/components/tf_backend/router.ts](tensorboard/components/tf_backend/router.ts)
- [tensorboard/default.py](tensorboard/default.py)
- [tensorboard/default_test.py](tensorboard/default_test.py)
- [tensorboard/http_api.md](tensorboard/http_api.md)
- [tensorboard/main.py](tensorboard/main.py)
- [tensorboard/main_dev.py](tensorboard/main_dev.py)
- [tensorboard/main_lib.py](tensorboard/main_lib.py)
- [tensorboard/plugins/base_plugin.py](tensorboard/plugins/base_plugin.py)
- [tensorboard/plugins/core/BUILD](tensorboard/plugins/core/BUILD)
- [tensorboard/plugins/core/core_plugin.py](tensorboard/plugins/core/core_plugin.py)
- [tensorboard/plugins/core/core_plugin_test.py](tensorboard/plugins/core/core_plugin_test.py)
- [tensorboard/program.py](tensorboard/program.py)
- [tensorboard/program_test.py](tensorboard/program_test.py)
- [tensorboard/test.py](tensorboard/test.py)

</details>



This document describes the Command Line Interface (CLI) for TensorBoard, focusing on how arguments are parsed, processed, and used to configure the TensorBoard server. This covers the main program entry point, command-line flags, and how these flags affect TensorBoard behavior. For information about the WSGI application architecture, see [Core Backend System](#2).

## Overview

TensorBoard's CLI is implemented through the `program.TensorBoard` class and provides command-line argument parsing, server configuration, and plugin loading. The entry point is the `tensorboard` binary defined in the build system, which delegates to `main.py` and ultimately creates a `TensorBoard` instance.

### CLI Component Architecture

```mermaid
flowchart TB
    subgraph "Entry Points"
        tensorboard_binary["tensorboard\n(BUILD:23-40)"] -->|"executes"| main_py["main.py\nrun_main()"]
        main_py -->|"creates"| program_TensorBoard["program.TensorBoard\nclass instance"]
    end
    
    subgraph "TensorBoard Class Methods"
        program_TensorBoard -->|"configure()"| configure_method["configure()\nparse CLI args"]
        configure_method -->|"main()"| main_method["main()\nstart server"]
        configure_method -->|"launch()"| launch_method["launch()\nAPI mode"]
    end
    
    subgraph "Server Infrastructure"
        main_method -->|"_make_server()"| server_creation["_make_server()"]
        server_creation -->|"creates"| TensorBoardServer["TensorBoardServer\nWerkzeug-based"]
        server_creation -->|"creates"| TensorBoardWSGIApp["TensorBoardWSGIApp\nWSGI application"]
    end
    
    subgraph "Plugin System"
        configure_method -->|"loads"| plugin_loaders["plugin_loaders\nlist of TBLoader"]
        plugin_loaders -->|"define_flags()"| argument_parser["ArgumentParser\nflag definitions"]
        plugin_loaders -->|"fix_flags()"| flag_validation["flag validation"]
    end
```

Sources: [tensorboard/BUILD:22-40](), [tensorboard/main.py:36-44](), [tensorboard/program.py:85-157](), [tensorboard/program.py:158-252](), [tensorboard/program.py:466-476]()

## Command-Line Arguments

TensorBoard offers a wide range of command-line options that control its behavior. These options can be broadly categorized into:

1. Core options (server, paths, data loading)
2. Plugin-specific options
3. Subcommands (serve, etc.)

### Core Command-Line Options

The core CLI flags are defined in `CorePluginLoader.define_flags()`:

| Option | Default | Description |
|--------|---------|-------------|
| `--logdir` | "" | Directory containing TensorFlow event files |
| `--logdir_spec` | "" | Alternative format with comma-separated logdirs |
| `--host` | None | What host to listen to (defaults to localhost) |
| `--port` | "default" | Port to serve TensorBoard on (DEFAULT_PORT=6006) |
| `--bind_all` | False | Serve on all public interfaces (IPv4/IPv6) |
| `--path_prefix` | "" | Optional path prefix for TensorBoard |
| `--window_title` | "" | Browser window title |
| `--load_fast` | "auto" | Use alternate fast data loading mechanism |
| `--reload_interval` | 5.0 | How often to reload data (in seconds) |
| `--max_reload_threads` | 1 | Max number of threads for reload operations |
| `--purge_orphaned_data` | True | Whether to purge orphaned data on restart |
| `--db` | "" | SQL database URI for DB backend mode |
| `--inspect` | False | Print event file digests to command line |
| `--version_tb` | False | Print TensorBoard version |

Sources: [tensorboard/plugins/core/core_plugin.py:313-506](), [tensorboard/plugins/core/core_plugin.py:40-41]()

### Usage Examples

Basic usage with a local log directory:
```
tensorboard --logdir=/path/to/logs
```

Multiple log directories with custom names:
```
tensorboard --logdir_spec=name1:/path/to/logs/1,name2:/path/to/logs/2
```

Custom host and port:
```
tensorboard --logdir=/path/to/logs --host=0.0.0.0 --port=8888
```

Path prefix for reverse proxy setups:
```
tensorboard --logdir=/path/to/logs --path_prefix=/tensorboard
```

Sources: [tensorboard/plugins/core/core_plugin.py:313-621]()

## CLI Architecture

TensorBoard's CLI architecture centers around the `program.TensorBoard` class and integrates with the plugin system for extensible flag definitions.

### Program.TensorBoard Class Structure

```mermaid
flowchart TB
    subgraph "TensorBoard Class Initialization"
        init["TensorBoard.__init__()"] -->|"stores"| plugin_loaders["self.plugin_loaders\nlist of TBLoader"]
        init -->|"stores"| assets_zip_provider["self.assets_zip_provider"]
        init -->|"stores"| server_class["self.server_class\n(default: create_port_scanning_werkzeug_server)"]
        init -->|"stores"| subcommands["self.subcommands\ndict of TensorBoardSubcommand"]
    end
    
    subgraph "Configure Method Flow"
        configure["configure(argv, **kwargs)"] -->|"creates"| base_parser["ArgumentParser\nwith subparsers"]
        base_parser -->|"adds"| serve_subparser["serve subparser\n(default subcommand)"]
        base_parser -->|"adds"| custom_subparsers["custom subparsers\nfor TensorBoardSubcommand"]
        
        plugin_loaders -->|"define_flags(serve_parser)"| serve_subparser
        serve_subparser -->|"parse_args(argv[1:])"| flags["argparse.Namespace\nself.flags"]
        
        plugin_loaders -->|"fix_flags(flags)"| flag_validation["flag validation"]
        flag_validation -->|"sets"| cache_key["self.cache_key\nmanager.cache_key()"]
    end
    
    subgraph "Server Creation Methods"
        main_method["main(ignored_argv)"] -->|"calls"| _run_serve_subcommand["_run_serve_subcommand(flags)"]
        _run_serve_subcommand -->|"calls"| _make_server["_make_server()"]
        _make_server -->|"calls"| _make_data_provider["_make_data_provider()"]
        _make_data_provider -->|"creates"| TensorBoardWSGIApp["TensorBoardWSGIApp"]
        _make_server -->|"creates"| server_instance["self.server_class(app, flags)"]
    end
```

Sources: [tensorboard/program.py:96-156](), [tensorboard/program.py:158-252](), [tensorboard/program.py:254-304](), [tensorboard/program.py:466-476]()

### Command Processing Flow

1. The `tensorboard` binary executes `main.py:run_main()` which calls `main_lib.global_init()`.
2. Creates a `program.TensorBoard` instance with plugins from `default.get_plugins()`.
3. The `configure()` method uses `argparse_flags.ArgumentParser` to parse command-line arguments.
4. Plugin loaders register flags through their `define_flags(parser)` method.
5. All flags are validated and adjusted by each plugin's `fix_flags(flags)` method.
6. The `main()` method calls `_run_serve_subcommand()` which creates the server via `_make_server()`.

Sources: [tensorboard/main.py:36-44](), [tensorboard/main_lib.py:35-63](), [tensorboard/program.py:158-252](), [tensorboard/program.py:280-304]()

## Subcommands

TensorBoard implements a subcommand system through the `TensorBoardSubcommand` abstract base class. The default subcommand is `_SERVE_SUBCOMMAND_NAME = "serve"`.

### Subcommand Implementation

```mermaid
flowchart TB
    subgraph "Subcommand System"
        TensorBoardSubcommand["TensorBoardSubcommand\n(abstract base class)"] -->|"implements"| custom_subcommands["Custom Subcommands"]
        custom_subcommands -->|"name()"| subcommand_name["returns subcommand name"]
        custom_subcommands -->|"define_flags(parser)"| flag_definition["adds flags to parser"]
        custom_subcommands -->|"run(flags)"| execution["executes subcommand"]
    end
    
    subgraph "Subcommand Registration"
        TensorBoard_init["TensorBoard.__init__"] -->|"stores"| subcommands_dict["self.subcommands\ndict[str, TensorBoardSubcommand]"]
        configure_method["configure()"] -->|"creates"| subparsers["base_parser.add_subparsers()"]
        subparsers -->|"adds"| serve_subparser["serve subparser\n(default)"]
        subcommands_dict -->|"for each"| custom_subparser["custom subparsers.add_parser()"]
    end
    
    subgraph "Subcommand Execution"
        main_method["main()"] -->|"checks"| subcommand_flag["getattr(flags, _SUBCOMMAND_FLAG)"]
        subcommand_flag -->|"if serve"| _run_serve_subcommand["_run_serve_subcommand()"]
        subcommand_flag -->|"else"| custom_run["self.subcommands[name].run(flags)"]
    end
```

Sources: [tensorboard/program.py:506-561](), [tensorboard/program.py:62-65](), [tensorboard/program.py:150-155](), [tensorboard/program.py:273-278]()

## Flag Definition and Validation

TensorBoard flags are defined and validated in two main steps:

1. **Flag Definition**: Each plugin's loader can define flags through the `define_flags()` method.
2. **Flag Validation**: After parsing, flags are validated through each plugin's `fix_flags()` method.

The core flags are mainly defined in `CorePluginLoader.define_flags()` in `core_plugin.py`.

Sources: [tensorboard/plugins/core/core_plugin.py:311-622](), [tensorboard/plugins/core/core_plugin.py:676-723]()

### Flag Validation Process

The `fix_flags()` method in `CorePluginLoader` performs validations including:

- Ensuring either `--logdir`, `--db`, or `--grpc_data_provider` is specified
- Preventing both `--logdir` and `--logdir_spec` from being specified
- Ensuring path prefix starts with a slash and removing trailing slashes
- Preventing both `--host` and `--bind_all` from being specified
- Ensuring compatibility between `--load_fast` and `--detect_file_replacement`
- Handling special cases for `--inspect` and `--version_tb` flags

The validation raises `base_plugin.FlagsError` for invalid flag combinations:

```python
def fix_flags(self, flags):
    if not (flags.db or flags.logdir or flags.logdir_spec or flags.grpc_data_provider):
        raise FlagsError("A logdir or db must be specified.")
    if flags.logdir and flags.logdir_spec:
        raise FlagsError("May not specify both --logdir and --logdir_spec")
    if flags.host is not None and flags.bind_all:
        raise FlagsError("Must not specify both --host and --bind_all.")
```

Sources: [tensorboard/plugins/core/core_plugin.py:676-723]()

## Server Initialization

The server initialization process involves data ingester creation, WSGI app construction, and server instantiation:

### Server Creation Pipeline

```mermaid
flowchart TB
    subgraph "Data Pipeline Creation"
        _make_data_ingester["_make_data_ingester()"] -->|"creates"| data_ingester["DataIngester\n(Local or Server)"]
        data_ingester -->|"provides"| data_provider["DataProvider\ninterface"]
        data_ingester -->|"optionally provides"| deprecated_multiplexer["EventMultiplexer\n(legacy)"]
    end
    
    subgraph "WSGI Application Creation"
        _make_server["_make_server()"] -->|"calls"| _make_data_provider["_make_data_provider()"]
        _make_data_provider -->|"returns"| data_provider
        _make_server -->|"creates"| TensorBoardWSGIApp["TensorBoardWSGIApp(\n  flags,\n  plugin_loaders,\n  data_provider,\n  assets_zip_provider,\n  deprecated_multiplexer\n)"]
    end
    
    subgraph "Server Instance Creation"
        _make_server -->|"creates"| server_instance["self.server_class(\n  app,\n  flags\n)"]
        server_instance -->|"default class"| WerkzeugServer["WerkzeugServer\n(or port scanning wrapper)"]
    end
    
    subgraph "Server Execution"
        main_method["main()"] -->|"calls"| _register_info["_register_info(server)"]
        _register_info -->|"creates"| TensorBoardInfo["TensorBoardInfo\nfile in temp dir"]
        main_method -->|"calls"| serve_forever["server.serve_forever()"]
    end
```

Sources: [tensorboard/program.py:414-452](), [tensorboard/program.py:454-464](), [tensorboard/program.py:466-476](), [tensorboard/program.py:326-344]()

### Port Selection

TensorBoard implements intelligent port handling through the `with_port_scanning` decorator:

1. If `--port` is a specific number, it attempts to bind to that exact port.
2. If `--port="default"` (the default), it tries to bind to `DEFAULT_PORT = 6006`.
3. If the default port is unavailable, it scans up to 100 nearby ports.
4. If `--port=0` is specified, the operating system chooses an available port.

The `create_port_scanning_werkzeug_server` function wraps `WerkzeugServer` with port scanning:

```python
def with_port_scanning(cls):
    def init(wsgi_app, flags):
        should_scan = flags.port is None
        base_port = (
            core_plugin.DEFAULT_PORT if flags.port is None else flags.port
        )
        max_attempts = 100 if should_scan else 1
        # ... port scanning logic
    return init

create_port_scanning_werkzeug_server = with_port_scanning(WerkzeugServer)
```

Sources: [tensorboard/program.py:622-675](), [tensorboard/program.py:142](), [tensorboard/program.py:697-733]()

## Integration with Plugins

The CLI is extensible through plugins, which can define their own flags and extend TensorBoard's functionality.

```mermaid
flowchart TB
    subgraph "Plugin System Integration"
        TB["TensorBoard Instance"] -->|"loads"| Plugins["Plugin Loaders"]
        Plugins -->|"define_flags"| Parser["Argument Parser"]
        Parser -->|"parse_args"| Flags["Command-line Flags"]
        Flags -->|"fix_flags"| Plugins
        Plugins -->|"load"| PluginInstances["Plugin Instances"]
    end
    
    subgraph "Core Plugin Integration"
        CorePlugin["CorePluginLoader"] -->|"defines"| CoreFlags["Core Flags\n--logdir, --host, --port, etc."]
        CoreFlags -->|"included in"| Parser
    end
    
    subgraph "Custom Plugin Integration"
        CustomPlugin["Custom Plugin Loader"] -->|"defines"| CustomFlags["Plugin-specific Flags"]
        CustomFlags -->|"included in"| Parser
    end
```

Sources: [tensorboard/program.py:219-227](), [tensorboard/plugins/base_plugin.py:294-363]()

### Plugin Flag Definition

Plugins define their flags by implementing the `define_flags` method in their loader class:

```python
def define_flags(self, parser):
    """Adds plugin-specific CLI flags to parser."""
    # Add plugin-specific flags here
    parser.add_argument(
        "--example_flag",
        help="Example plugin-specific flag",
    )
```

Sources: [tensorboard/plugins/base_plugin.py:309-321]()

## Environment Setup

TensorBoard's CLI also handles environment setup, such as:

1. Installing signal handlers to gracefully handle termination
2. Setting MIME type mappings for proper content types
3. Loading modules and libraries
4. Printing startup messages

Sources: [tensorboard/program.py:346-397](), [tensorboard/main_lib.py:35-63]()

## Error Handling

TensorBoard's CLI includes robust error handling to provide clear feedback when:

1. Required flags are missing or invalid
2. Data sources cannot be accessed
3. The server can't bind to the specified port
4. Plugins fail to load

When errors occur, TensorBoard provides user-friendly error messages rather than cryptic stack traces whenever possible.

Sources: [tensorboard/program.py:599-619](), [tensorboard/main.py:42-44]()

## Programmatic API

Beyond the command-line, TensorBoard provides a programmatic API through the `TensorBoard` class:

```python
from tensorboard import program

# Create and configure TensorBoard
tb = program.TensorBoard()
tb.configure(logdir='/path/to/logs')

# Launch TensorBoard server (returns URL)
url = tb.launch()
print(f"TensorBoard started at {url}")

# Alternative: Run blocking server
tb.main()  # Blocks until server terminates
```

### Key API Methods

The `TensorBoard` class provides these main methods:

- `configure(argv=("",), **kwargs)` - Parse command-line arguments and configure flags
- `main(ignored_argv=("",))` - Run the main TensorBoard server (blocking)
- `launch()` - Start TensorBoard in a background thread and return the URL
- `_make_server()` - Create the underlying server instance

This API is particularly useful for embedding TensorBoard in notebooks or custom applications.

Sources: [tensorboard/program.py:305-324](), [tensorboard/program.py:158-252](), [tensorboard/program.py:254-304]()

## Summary

TensorBoard's command-line interface is a comprehensive and extensible system that:

1. Parses user-provided arguments
2. Validates and normalizes flag values
3. Configures data providers based on input flags
4. Loads appropriate plugins
5. Starts a web server to serve the TensorBoard web application
6. Handles various error cases gracefully

The CLI architecture is designed to be modular, allowing plugins to extend it with their own flags and functionality, while providing a consistent user experience.

Sources: [tensorboard/program.py:85-504](), [tensorboard/main.py:36-44](), [tensorboard/plugins/core/core_plugin.py:305-723]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/backend/event_processing/BUILD](tensorboard/backend/event_processing/BUILD)
- [tensorboard/backend/event_processing/data_provider.py](tensorboard/backend/event_processing/data_provider.py)
- [tensorboard/backend/event_processing/data_provider_test.py](tensorboard/backend/event_processing/data_provider_test.py)
- [tensorboard/backend/event_processing/event_accumulator.py](tensorboard/backend/event_processing/event_accumulator.py)
- [tensorboard/backend/event_processing/event_accumulator_test.py](tensorboard/backend/event_processing/event_accumulator_test.py)
- [tensorboard/backend/event_processing/event_file_inspector.py](tensorboard/backend/event_processing/event_file_inspector.py)
- [tensorboard/backend/event_processing/event_file_loader.py](tensorboard/backend/event_processing/event_file_loader.py)
- [tensorboard/backend/event_processing/event_file_loader_test.py](tensorboard/backend/event_processing/event_file_loader_test.py)
- [tensorboard/backend/event_processing/event_multiplexer.py](tensorboard/backend/event_processing/event_multiplexer.py)
- [tensorboard/backend/event_processing/event_multiplexer_test.py](tensorboard/backend/event_processing/event_multiplexer_test.py)
- [tensorboard/backend/event_processing/plugin_event_accumulator.py](tensorboard/backend/event_processing/plugin_event_accumulator.py)
- [tensorboard/backend/event_processing/plugin_event_accumulator_test.py](tensorboard/backend/event_processing/plugin_event_accumulator_test.py)
- [tensorboard/backend/event_processing/plugin_event_multiplexer.py](tensorboard/backend/event_processing/plugin_event_multiplexer.py)
- [tensorboard/backend/event_processing/plugin_event_multiplexer_test.py](tensorboard/backend/event_processing/plugin_event_multiplexer_test.py)
- [tensorboard/data_compat.py](tensorboard/data_compat.py)
- [tensorboard/data_compat_test.py](tensorboard/data_compat_test.py)
- [tensorboard/dataclass_compat.py](tensorboard/dataclass_compat.py)
- [tensorboard/dataclass_compat_test.py](tensorboard/dataclass_compat_test.py)

</details>



This page provides an overview of how TensorBoard processes event files written by TensorFlow training runs and serves the extracted data to the frontend and plugins. The pipeline transforms raw event files into structured data accessible through standardized interfaces.

For information about the event processing system components, see [Event Processing System](#3.1). For details on the data provider interface, see [Data Provider Interface](#3.2). For the Rust-based data server implementation, see [Rust Data Server](#3.3).

## Pipeline Overview

The data processing pipeline consists of several layers that transform raw event data into a format suitable for visualization and analysis:

```mermaid
graph TB
    subgraph "TensorFlow Training"
        TFRun["TensorFlow Run"]
        SummaryOps["tf.summary Operations"]
        FileWriter["tf.summary.FileWriter"]
    end
    
    subgraph "Event Storage"
        EventFiles["Event Files<br/>(.tfevents)"]
        LogDir["Log Directory<br/>Structure"]
    end
    
    subgraph "Data Processing Pipeline"
        EventFileLoader["EventFileLoader"]
        EventAccumulator["EventAccumulator"]
        EventMultiplexer["EventMultiplexer"]
        DataProvider["DataProvider"]
    end
    
    subgraph "Data Compatibility"
        DataCompat["data_compat.py"]
        DataclassCompat["dataclass_compat.py"]
    end
    
    subgraph "Frontend/Plugins"
        Plugins["TensorBoard Plugins"]
        WebUI["Web UI"]
    end
    
    TFRun --> SummaryOps
    SummaryOps --> FileWriter
    FileWriter --> EventFiles
    EventFiles --> LogDir
    
    LogDir --> EventFileLoader
    EventFileLoader --> EventAccumulator
    EventAccumulator --> EventMultiplexer
    EventMultiplexer --> DataProvider
    
    DataCompat --> EventAccumulator
    DataclassCompat --> EventAccumulator
    
    DataProvider --> Plugins
    DataProvider --> WebUI
```

Sources: [tensorboard/backend/event_processing/event_file_loader.py:17-294](), [tensorboard/backend/event_processing/event_accumulator.py:1-952](), [tensorboard/backend/event_processing/event_multiplexer.py:1-415](), [tensorboard/backend/event_processing/data_provider.py:1-539]()

## Event File Loading

The first stage of the pipeline involves loading event data from disk. TensorBoard supports multiple event file loader implementations with different capabilities:

### Loader Hierarchy

```mermaid
graph TB
    RawEventFileLoader["RawEventFileLoader<br/>Yields raw proto bytes"]
    LegacyEventFileLoader["LegacyEventFileLoader<br/>Yields parsed Event protos"]
    EventFileLoader["EventFileLoader<br/>Applies compatibility layers"]
    TimestampedEventFileLoader["TimestampedEventFileLoader<br/>Yields (timestamp, Event) pairs"]
    
    RawEventFileLoader --> LegacyEventFileLoader
    LegacyEventFileLoader --> EventFileLoader
    EventFileLoader --> TimestampedEventFileLoader
```

The `RawEventFileLoader` class handles low-level file reading and supports file replacement detection through the `detect_file_replacement` parameter. It uses TensorFlow's record format readers to parse the binary event files.

The `EventFileLoader` class applies data compatibility transformations through `data_compat.migrate_event()` and `dataclass_compat.migrate_event()` to ensure legacy event formats are converted to modern equivalents.

Sources: [tensorboard/backend/event_processing/event_file_loader.py:117-294]()

## Event Accumulation

Event accumulators process individual events and organize them by tag and data type. TensorBoard provides two main accumulator implementations:

### EventAccumulator

The standard `EventAccumulator` class processes events and stores them in memory using reservoir sampling for efficient storage:

```mermaid
graph TB
    EventAccumulator["EventAccumulator"]
    
    subgraph "Data Storage"
        Scalars["scalars<br/>reservoir.Reservoir"]
        Histograms["histograms<br/>reservoir.Reservoir"]
        Images["images<br/>reservoir.Reservoir"]
        Audio["audios<br/>reservoir.Reservoir"]
        Tensors["tensors<br/>reservoir.Reservoir"]
        CompressedHist["compressed_histograms<br/>reservoir.Reservoir"]
    end
    
    subgraph "Metadata Storage"
        SummaryMetadata["summary_metadata<br/>Dict[tag, SummaryMetadata]"]
        PluginTagContent["_plugin_to_tag_to_content<br/>Dict[plugin, Dict[tag, content]]"]
    end
    
    EventAccumulator --> Scalars
    EventAccumulator --> Histograms
    EventAccumulator --> Images
    EventAccumulator --> Audio
    EventAccumulator --> Tensors
    EventAccumulator --> CompressedHist
    EventAccumulator --> SummaryMetadata
    EventAccumulator --> PluginTagContent
```

The accumulator uses `DEFAULT_SIZE_GUIDANCE` and `STORE_EVERYTHING_SIZE_GUIDANCE` configurations to control memory usage. It supports purging orphaned data from TensorFlow restarts through the `purge_orphaned_data` parameter.

### Plugin EventAccumulator

The `plugin_event_accumulator.EventAccumulator` is a specialized version focused on tensor data processing for plugins:

- Stores tensor data in `tensors_by_tag` using `reservoir.Reservoir`
- Provides plugin-specific size guidance through `tensor_size_guidance`
- Supports advanced features like multifile directory loading and file replacement detection

Sources: [tensorboard/backend/event_processing/event_accumulator.py:210-952](), [tensorboard/backend/event_processing/plugin_event_accumulator.py:74-706]()

## Event Multiplexing

Event multiplexers manage multiple runs and their associated accumulators, providing a unified interface for accessing data across runs:

### EventMultiplexer Architecture

```mermaid
graph TB
    EventMultiplexer["EventMultiplexer"]
    
    subgraph "Run Management"
        AccumulatorsMutex["_accumulators_mutex<br/>threading.Lock"]
        Accumulators["_accumulators<br/>Dict[run_name, EventAccumulator]"]
        Paths["_paths<br/>Dict[run_name, path]"]
    end
    
    subgraph "Loading Options"
        SizeGuidance["_size_guidance<br/>Memory limits per data type"]
        TensorSizeGuidance["_tensor_size_guidance<br/>Plugin-specific limits"]
        ReloadThreads["_max_reload_threads<br/>Parallel loading"]
    end
    
    EventMultiplexer --> AccumulatorsMutex
    EventMultiplexer --> Accumulators
    EventMultiplexer --> Paths
    EventMultiplexer --> SizeGuidance
    EventMultiplexer --> TensorSizeGuidance
    EventMultiplexer --> ReloadThreads
```

The multiplexer supports two main initialization patterns:
- **Explicit runs**: `EventMultiplexer({'run1': 'path1', 'run2': 'path2'})`
- **Directory scanning**: `AddRunsFromDirectory('/logdir')` recursively discovers runs

The `Reload()` method can use multiple threads for parallel loading when `max_reload_threads > 1`, with thread-safe queue management for concurrent accumulator updates.

Sources: [tensorboard/backend/event_processing/event_multiplexer.py:32-415](), [tensorboard/backend/event_processing/plugin_event_multiplexer.py:35-561]()

## Data Provider Interface

The data provider layer abstracts the underlying event storage and provides a standardized interface for accessing TensorBoard data:

### MultiplexerDataProvider

The `MultiplexerDataProvider` class bridges the event multiplexer storage to the generic data APIs:

```mermaid
graph TB
    MultiplexerDataProvider["MultiplexerDataProvider"]
    
    subgraph "Data Access Methods"
        ListScalars["list_scalars()<br/>ScalarTimeSeries metadata"]
        ReadScalars["read_scalars()<br/>ScalarDatum values"]
        ListTensors["list_tensors()<br/>TensorTimeSeries metadata"]
        ReadTensors["read_tensors()<br/>TensorDatum values"]
        ListBlobs["list_blob_sequences()<br/>BlobSequenceTimeSeries metadata"]
        ReadBlobs["read_blob_sequences()<br/>BlobSequenceDatum values"]
    end
    
    subgraph "Filtering & Sampling"
        RunTagFilter["RunTagFilter<br/>runs, tags selection"]
        Downsample["_downsample()<br/>Uniform sampling"]
        Index["_index()<br/>Metadata caching"]
    end
    
    MultiplexerDataProvider --> ListScalars
    MultiplexerDataProvider --> ReadScalars
    MultiplexerDataProvider --> ListTensors
    MultiplexerDataProvider --> ReadTensors
    MultiplexerDataProvider --> ListBlobs
    MultiplexerDataProvider --> ReadBlobs
    
    ListScalars --> RunTagFilter
    ReadScalars --> Downsample
    ListTensors --> Index
```

The provider supports efficient querying through the `_index()` method which caches metadata lookups and provides optimizations for single time series access. The `_downsample()` function implements deterministic sampling with `random.Random(0)` for consistent results.

Sources: [tensorboard/backend/event_processing/data_provider.py:32-539]()

## Data Compatibility Layers

TensorBoard maintains backward compatibility with legacy event formats through two transformation layers:

### data_compat.py

Migrates legacy summary formats to modern tensor-based representations:

| Legacy Format | Modern Format | Function |
|---------------|---------------|----------|
| `simple_value` | `tensor` with scalar metadata | `_migrate_scalar_value()` |
| `histo` | `tensor` with histogram metadata | `_migrate_histogram_value()` |
| `image` | `tensor` with image metadata | `_migrate_image_value()` |
| `audio` | `tensor` with audio metadata | `_migrate_audio_value()` |

### dataclass_compat.py

Populates `SummaryMetadata.data_class` fields for proper plugin routing:

| Plugin | Data Class | Transformation |
|--------|------------|----------------|
| `scalars` | `DATA_CLASS_SCALAR` | Direct assignment |
| `histograms` | `DATA_CLASS_TENSOR` | Direct assignment |
| `images` | `DATA_CLASS_BLOB_SEQUENCE` | Direct assignment |
| `audio` | `DATA_CLASS_BLOB_SEQUENCE` | Tensor shape projection |
| `graphs` | `DATA_CLASS_BLOB_SEQUENCE` | Graph event conversion |

Sources: [tensorboard/data_compat.py:29-161](), [tensorboard/dataclass_compat.py:42-226]()

## Memory Management

The pipeline includes several memory management strategies:

### Reservoir Sampling

The `reservoir.Reservoir` class implements reservoir sampling to maintain fixed-size samples of large event streams. Each data type has configurable size limits through `DEFAULT_SIZE_GUIDANCE`:

```python
DEFAULT_SIZE_GUIDANCE = {
    COMPRESSED_HISTOGRAMS: 500,
    IMAGES: 4,
    AUDIO: 4,
    SCALARS: 10000,
    HISTOGRAMS: 1,
    TENSORS: 10,
}
```

### Orphaned Data Purging

The accumulators detect TensorFlow restarts and purge orphaned data through two mechanisms:
- **File version < 2**: Out-of-order step detection in `_CheckForOutOfOrderStepAndMaybePurge()`
- **File version >= 2**: Session log START events in `_CheckForRestartAndMaybePurge()`

### Threading and Synchronization

The multiplexer uses thread-safe patterns for concurrent loading:
- `_accumulators_mutex` protects the accumulator dictionary
- `_plugin_tag_lock` protects plugin metadata
- `_generator_mutex` protects event generators

Sources: [tensorboard/backend/event_processing/event_accumulator.py:191-207](), [tensorboard/backend/event_processing/plugin_event_accumulator.py:111-183]()

---

# Page: Event Processing System

# Event Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/backend/event_processing/BUILD](tensorboard/backend/event_processing/BUILD)
- [tensorboard/backend/event_processing/data_provider.py](tensorboard/backend/event_processing/data_provider.py)
- [tensorboard/backend/event_processing/data_provider_test.py](tensorboard/backend/event_processing/data_provider_test.py)
- [tensorboard/backend/event_processing/event_accumulator.py](tensorboard/backend/event_processing/event_accumulator.py)
- [tensorboard/backend/event_processing/event_accumulator_test.py](tensorboard/backend/event_processing/event_accumulator_test.py)
- [tensorboard/backend/event_processing/event_file_inspector.py](tensorboard/backend/event_processing/event_file_inspector.py)
- [tensorboard/backend/event_processing/event_file_loader.py](tensorboard/backend/event_processing/event_file_loader.py)
- [tensorboard/backend/event_processing/event_file_loader_test.py](tensorboard/backend/event_processing/event_file_loader_test.py)
- [tensorboard/backend/event_processing/event_multiplexer.py](tensorboard/backend/event_processing/event_multiplexer.py)
- [tensorboard/backend/event_processing/event_multiplexer_test.py](tensorboard/backend/event_processing/event_multiplexer_test.py)
- [tensorboard/backend/event_processing/plugin_event_accumulator.py](tensorboard/backend/event_processing/plugin_event_accumulator.py)
- [tensorboard/backend/event_processing/plugin_event_accumulator_test.py](tensorboard/backend/event_processing/plugin_event_accumulator_test.py)
- [tensorboard/backend/event_processing/plugin_event_multiplexer.py](tensorboard/backend/event_processing/plugin_event_multiplexer.py)
- [tensorboard/backend/event_processing/plugin_event_multiplexer_test.py](tensorboard/backend/event_processing/plugin_event_multiplexer_test.py)
- [tensorboard/data_compat.py](tensorboard/data_compat.py)
- [tensorboard/data_compat_test.py](tensorboard/data_compat_test.py)
- [tensorboard/dataclass_compat.py](tensorboard/dataclass_compat.py)
- [tensorboard/dataclass_compat_test.py](tensorboard/dataclass_compat_test.py)

</details>



This document describes TensorBoard's event processing system, which handles the loading, parsing, and accumulation of TensorFlow event files (.tfevents) to provide structured data access for visualization plugins. The system transforms raw event data into organized time series data and metadata that can be efficiently queried by the frontend.

For information about the broader data processing pipeline, see [Data Processing Pipeline](#3). For details on the Rust-based data server optimization, see [Rust Data Server](#3.3).

## System Architecture

The event processing system follows a multi-layered architecture that progressively transforms raw event file data into structured, queryable formats:

```mermaid
graph TD
    EventFiles["Event Files<br/>(.tfevents)"] --> EventFileLoader["EventFileLoader<br/>RawEventFileLoader<br/>LegacyEventFileLoader"]
    EventFileLoader --> EventAccumulator["EventAccumulator<br/>plugin_event_accumulator.EventAccumulator"]
    EventAccumulator --> EventMultiplexer["EventMultiplexer<br/>plugin_event_multiplexer.EventMultiplexer"]
    EventMultiplexer --> DataProvider["MultiplexerDataProvider<br/>data_provider.MultiplexerDataProvider"]
    DataProvider --> Plugins["TensorBoard Plugins"]
    
    DirectoryWatcher["DirectoryWatcher"] --> EventFileLoader
    Reservoir["Reservoir Sampling"] --> EventAccumulator
    
    subgraph "Legacy Components"
        LegacyAccumulator["event_accumulator.EventAccumulator"]
        LegacyMultiplexer["event_multiplexer.EventMultiplexer"]
    end
```

**Event Processing Flow Architecture**

Sources: [tensorboard/backend/event_processing/event_file_loader.py:1-294](), [tensorboard/backend/event_processing/plugin_event_accumulator.py:1-640](), [tensorboard/backend/event_processing/plugin_event_multiplexer.py:1-400](), [tensorboard/backend/event_processing/data_provider.py:1-539]()

## Event File Loading Layer

The bottom layer handles raw event file I/O and parsing:

### EventFileLoader Classes

The system provides multiple loader implementations for different processing needs:

| Class | Purpose | Key Features |
|-------|---------|-------------|
| `RawEventFileLoader` | Raw bytestring loading | File replacement detection, EOF polling |
| `LegacyEventFileLoader` | Proto parsing | Converts bytestrings to Event protos |
| `EventFileLoader` | Compatibility layer | Applies `data_compat` and `dataclass_compat` transformations |

```mermaid
graph TD
    TFEvents["TensorFlow Event Files<br/>(.tfevents)"] --> RawLoader["RawEventFileLoader<br/>_make_tf_record_iterator()"]
    RawLoader --> LegacyLoader["LegacyEventFileLoader<br/>event_pb2.Event.FromString()"]
    LegacyLoader --> ModernLoader["EventFileLoader<br/>data_compat.migrate_event()<br/>dataclass_compat.migrate_event()"]
    
    ModernLoader --> EventAccumulator["EventAccumulator"]
    
    subgraph "File Watching"
        DirectoryWatcher["DirectoryWatcher"] --> RawLoader
        DetectReplacement["detect_file_replacement"] --> RawLoader
    end
```

**Event File Loading Pipeline**

The `RawEventFileLoader` handles the lowest level file operations, including detection of file replacement through size monitoring [tensorboard/backend/event_processing/event_file_loader.py:190-230](). The `LegacyEventFileLoader` parses raw records into Event protocol buffers [tensorboard/backend/event_processing/event_file_loader.py:244-246](). The `EventFileLoader` applies compatibility transformations to migrate legacy event formats [tensorboard/backend/event_processing/event_file_loader.py:271-276]().

Sources: [tensorboard/backend/event_processing/event_file_loader.py:117-294](), [tensorboard/backend/event_processing/directory_watcher.py:1-200]()

## Event Accumulation Layer

The `EventAccumulator` processes events from individual runs and organizes them by data type:

### EventAccumulator Core Components

```mermaid
graph TD
    EventStream["Event Stream"] --> ProcessEvent["_ProcessEvent()<br/>event.wall_time<br/>event.step<br/>event.summary"]
    
    ProcessEvent --> ScalarReservoir["scalars<br/>reservoir.Reservoir"]
    ProcessEvent --> HistogramReservoir["histograms<br/>reservoir.Reservoir"]
    ProcessEvent --> ImageReservoir["images<br/>reservoir.Reservoir"]
    ProcessEvent --> TensorReservoir["tensors_by_tag<br/>reservoir.Reservoir"]
    
    ProcessEvent --> GraphDef["_graph<br/>graph_pb2.GraphDef"]
    ProcessEvent --> MetaGraph["_meta_graph<br/>meta_graph_pb2.MetaGraphDef"]
    
    subgraph "Memory Management"
        SizeGuidance["size_guidance<br/>DEFAULT_SIZE_GUIDANCE"]
        PurgeOrphaned["_MaybePurgeOrphanedData()"]
    end
    
    SizeGuidance --> ScalarReservoir
    SizeGuidance --> HistogramReservoir
    SizeGuidance --> ImageReservoir
    PurgeOrphaned --> ProcessEvent
```

**EventAccumulator Data Organization**

The accumulator maintains separate reservoirs for different data types, each with configurable size limits defined in `DEFAULT_SIZE_GUIDANCE` [tensorboard/backend/event_processing/plugin_event_accumulator.py:48-54](). The `_ProcessEvent` method routes events to appropriate processing functions based on event type [tensorboard/backend/event_processing/plugin_event_accumulator.py:328-448]().

### Memory Management and Reservoir Sampling

Event accumulators use reservoir sampling to prevent memory exhaustion:

```python
DEFAULT_SIZE_GUIDANCE = {
    TENSORS: 500,
}
```

The system implements orphaned data purging to handle TensorFlow restarts [tensorboard/backend/event_processing/plugin_event_accumulator.py:534-640](). When a restart is detected through `SessionLog.START` events or out-of-order steps, the accumulator purges outdated events to maintain consistency.

Sources: [tensorboard/backend/event_processing/plugin_event_accumulator.py:74-448](), [tensorboard/backend/event_processing/reservoir.py:1-200]()

## Event Multiplexing Layer

The `EventMultiplexer` manages multiple runs and provides unified access across experiments:

```mermaid
graph TD
    LogDir["Log Directory"] --> AddRunsFromDirectory["AddRunsFromDirectory()"]
    AddRunsFromDirectory --> RunDiscovery["io_wrapper.GetLogdirSubdirectories()"]
    
    RunDiscovery --> AccumulatorCreation["EventAccumulator Creation"]
    AccumulatorCreation --> AccumulatorMap["_accumulators<br/>Dict[run_name, EventAccumulator]"]
    
    AccumulatorMap --> ReloadThreads["Reload()<br/>Threading Pool"]
    ReloadThreads --> IndividualReload["accumulator.Reload()"]
    
    subgraph "Thread Management"
        MaxThreads["_max_reload_threads"]
        ThreadPool["threading.Thread Pool"]
    end
    
    MaxThreads --> ReloadThreads
    ThreadPool --> ReloadThreads
    
    subgraph "Error Handling"
        DirectoryDeleted["DirectoryDeletedError"]
        IOError["OSError/IOError"]
    end
    
    IndividualReload --> DirectoryDeleted
    IndividualReload --> IOError
```

**EventMultiplexer Run Management**

The multiplexer automatically discovers runs by scanning directory structures [tensorboard/backend/event_processing/plugin_event_multiplexer.py:177-212](). It supports parallel reloading using configurable thread pools [tensorboard/backend/event_processing/plugin_event_multiplexer.py:250-264]().

### Plugin Integration

The multiplexer provides plugin-specific data access methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `PluginTagToContent()` | Plugin metadata by tag | `Dict[tag, bytes]` |
| `ActivePlugins()` | Available plugins | `Set[plugin_name]` |
| `AllSummaryMetadata()` | All summary metadata | `Dict[tag, SummaryMetadata]` |

Sources: [tensorboard/backend/event_processing/plugin_event_multiplexer.py:35-400](), [tensorboard/backend/event_processing/io_wrapper.py:1-200]()

## Data Provider Interface

The `MultiplexerDataProvider` bridges the event processing system to TensorBoard's generic data APIs:

```mermaid
graph TD
    Multiplexer["EventMultiplexer"] --> DataProvider["MultiplexerDataProvider"]
    
    DataProvider --> ListMethods["list_scalars()<br/>list_tensors()<br/>list_blob_sequences()"]
    DataProvider --> ReadMethods["read_scalars()<br/>read_tensors()<br/>read_blob_sequences()"]
    
    ListMethods --> TimeSeriesMetadata["ScalarTimeSeries<br/>TensorTimeSeries<br/>BlobSequenceTimeSeries"]
    ReadMethods --> DataPoints["ScalarDatum<br/>TensorDatum<br/>BlobSequenceDatum"]
    
    subgraph "Filtering and Sampling"
        RunTagFilter["RunTagFilter<br/>runs, tags"]
        Downsample["_downsample()<br/>random.Random(0)"]
    end
    
    RunTagFilter --> ListMethods
    RunTagFilter --> ReadMethods
    Downsample --> ReadMethods
    
    subgraph "Data Transformation"
        ConvertScalar["_convert_scalar_event()"]
        ConvertTensor["_convert_tensor_event()"]
        ConvertBlob["_convert_blob_sequence_event()"]
    end
    
    ConvertScalar --> DataPoints
    ConvertTensor --> DataPoints
    ConvertBlob --> DataPoints
```

**Data Provider Query Interface**

The data provider implements standardized query methods with filtering and downsampling capabilities [tensorboard/backend/event_processing/data_provider.py:114-296](). It supports deterministic downsampling using seeded random sampling [tensorboard/backend/event_processing/data_provider.py:507-538]().

### Blob Key Encoding

For blob sequence data, the system encodes references as URL-safe base64 strings:

```python
def _encode_blob_key(experiment_id, plugin_name, run, tag, step, index):
    stringified = json.dumps(
        (experiment_id, plugin_name, run, tag, step, index),
        separators=(",", ":"),
    )
    bytesified = stringified.encode("ascii")
    encoded = base64.urlsafe_b64encode(bytesified)
    return encoded.decode("ascii").rstrip("=")
```

Sources: [tensorboard/backend/event_processing/data_provider.py:32-539](), [tensorboard/data/provider.py:1-200]()

## Data Compatibility and Migration

The system includes compatibility layers to handle evolution of event formats:

### Migration Pipeline

```mermaid
graph TD
    LegacyEvent["Legacy Event Format"] --> DataCompat["data_compat.migrate_event()"]
    DataCompat --> DataclassCompat["dataclass_compat.migrate_event()"]
    DataclassCompat --> ModernEvent["Modern Event Format"]
    
    subgraph "Legacy Format Handlers"
        SimpleValue["simple_value → scalar"]
        Histo["histo → histogram"]
        Image["image → blob_sequence"]
        Audio["audio → blob_sequence"]
    end
    
    DataCompat --> SimpleValue
    DataCompat --> Histo
    DataCompat --> Image
    DataCompat --> Audio
    
    subgraph "Data Class Assignment"
        ScalarClass["DATA_CLASS_SCALAR"]
        TensorClass["DATA_CLASS_TENSOR"]
        BlobClass["DATA_CLASS_BLOB_SEQUENCE"]
    end
    
    DataclassCompat --> ScalarClass
    DataclassCompat --> TensorClass
    DataclassCompat --> BlobClass
```

**Event Format Migration Pipeline**

The `data_compat` module handles conversion from legacy summary formats to tensor-based formats [tensorboard/data_compat.py:46-74](). The `dataclass_compat` module assigns appropriate data classes and applies format-specific transformations [tensorboard/dataclass_compat.py:114-154]().

Sources: [tensorboard/data_compat.py:1-200](), [tensorboard/dataclass_compat.py:1-226]()

## Error Handling and Recovery

The event processing system includes robust error handling for production environments:

### Orphaned Data Management

```mermaid
graph TD
    EventStep["Event Step"] --> StepComparison["step < most_recent_step"]
    StepComparison --> OutOfOrder["Out of Order Detection"]
    
    FileVersion["file_version >= 2"] --> SessionLog["SessionLog.START"]
    SessionLog --> RestartDetection["Restart Detection"]
    
    OutOfOrder --> PurgeByTags["_Purge(by_tags=True)"]
    RestartDetection --> PurgeGlobal["_Purge(by_tags=False)"]
    
    subgraph "Purge Operations"
        FilterItems["reservoir.FilterItems()"]
        NotExpired["lambda x: x.step < event.step"]
    end
    
    PurgeByTags --> FilterItems
    PurgeGlobal --> FilterItems
    NotExpired --> FilterItems
```

**Orphaned Data Purging Logic**

The system detects TensorFlow restarts through file version analysis and session logs [tensorboard/backend/event_processing/plugin_event_accumulator.py:552-591](). It purges outdated events to maintain data consistency across restarts.

### File System Error Recovery

The multiplexer handles various file system errors gracefully:

- `DirectoryDeletedError`: Removes accumulator from active set
- `OSError`/`IOError`: Logs error and continues with other runs
- Thread pool management for parallel reload operations

Sources: [tensorboard/backend/event_processing/plugin_event_accumulator.py:534-640](), [tensorboard/backend/event_processing/plugin_event_multiplexer.py:240-270]()

---

# Page: Data Provider Interface

# Data Provider Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/data/BUILD](tensorboard/data/BUILD)
- [tensorboard/data/grpc_provider.py](tensorboard/data/grpc_provider.py)
- [tensorboard/data/grpc_provider_test.py](tensorboard/data/grpc_provider_test.py)
- [tensorboard/data/provider.py](tensorboard/data/provider.py)
- [tensorboard/data/provider_test.py](tensorboard/data/provider_test.py)
- [tensorboard/data/server/server.rs](tensorboard/data/server/server.rs)
- [tensorboard/plugins/hparams/api.proto](tensorboard/plugins/hparams/api.proto)
- [tensorboard/plugins/hparams/backend_context.py](tensorboard/plugins/hparams/backend_context.py)
- [tensorboard/plugins/hparams/backend_context_test.py](tensorboard/plugins/hparams/backend_context_test.py)
- [tensorboard/plugins/hparams/get_experiment.py](tensorboard/plugins/hparams/get_experiment.py)
- [tensorboard/plugins/hparams/hparams_plugin.py](tensorboard/plugins/hparams/hparams_plugin.py)
- [tensorboard/plugins/hparams/list_session_groups.py](tensorboard/plugins/hparams/list_session_groups.py)
- [tensorboard/plugins/hparams/list_session_groups_test.py](tensorboard/plugins/hparams/list_session_groups_test.py)
- [tensorboard/plugins/hparams/metrics.py](tensorboard/plugins/hparams/metrics.py)
- [tensorboard/plugins/hparams/tf_hparams_query_pane/tf-hparams-query-pane.ts](tensorboard/plugins/hparams/tf_hparams_query_pane/tf-hparams-query-pane.ts)
- [tensorboard/plugins/hparams/tf_hparams_utils/tf-hparams-utils.ts](tensorboard/plugins/hparams/tf_hparams_utils/tf-hparams-utils.ts)

</details>



The Data Provider Interface is TensorBoard's core abstraction for accessing experiment data across different storage backends and data formats. It provides a standardized API for reading scalar metrics, tensor data, blob sequences, hyperparameters, and experiment metadata, enabling plugins to work with data regardless of the underlying storage mechanism.

For information about the event processing system that feeds data to providers, see [Event Processing System](#3.1). For details about the Rust gRPC server implementation, see [Rust Data Server](#3.3).

## Core Interface Architecture

The `DataProvider` abstract base class defines the contract for accessing TensorBoard data. It serves as the central abstraction between TensorBoard's plugin system and various data storage backends.

```mermaid
graph TB
    subgraph "Plugin Layer"
        HParamsPlugin["HParamsPlugin"]
        ScalarPlugin["ScalarPlugin"]
        GraphPlugin["GraphPlugin"]
        OtherPlugins["Other Plugins"]
    end
    
    subgraph "Data Provider Interface"
        DataProvider["DataProvider (ABC)"]
        BackendContext["backend_context.Context"]
    end
    
    subgraph "Concrete Implementations"
        GrpcDataProvider["GrpcDataProvider"]
        MultiplexerDataProvider["MultiplexerDataProvider"]
        LogdirDataProvider["LogdirDataProvider"]
    end
    
    subgraph "Data Storage"
        RustServer["Rust gRPC Server"]
        EventFiles["Event Files"]
        Database["Database"]
    end
    
    HParamsPlugin --> BackendContext
    ScalarPlugin --> DataProvider
    GraphPlugin --> DataProvider
    OtherPlugins --> DataProvider
    
    BackendContext --> DataProvider
    DataProvider --> GrpcDataProvider
    DataProvider --> MultiplexerDataProvider
    DataProvider --> LogdirDataProvider
    
    GrpcDataProvider --> RustServer
    MultiplexerDataProvider --> EventFiles
    LogdirDataProvider --> Database
```

Sources: [tensorboard/data/provider.py:26-131](), [tensorboard/plugins/hparams/backend_context.py:37-125](), [tensorboard/data/grpc_provider.py:35-51]()

## Data Classes and Types

The interface defines several key data classes that represent different types of TensorBoard data:

### Core Data Types

```mermaid
classDiagram
    class DataProvider {
        <<abstract>>
        +list_runs(experiment_id) Run[]
        +list_scalars(experiment_id, plugin_name) ScalarTimeSeries[]
        +read_scalars(experiment_id, plugin_name, downsample) ScalarDatum[]
        +list_tensors(experiment_id, plugin_name) TensorTimeSeries[]
        +read_tensors(experiment_id, plugin_name, downsample) TensorDatum[]
        +list_blob_sequences(experiment_id, plugin_name) BlobSequenceTimeSeries[]
        +read_blob_sequences(experiment_id, plugin_name, downsample) BlobSequenceDatum[]
        +list_hyperparameters(experiment_ids) ListHyperparametersResult
        +read_hyperparameters(experiment_ids, filters) HyperparameterSessionGroup[]
    }
    
    class Run {
        +run_id: str
        +run_name: str
        +start_time: float
    }
    
    class ScalarTimeSeries {
        +max_step: int
        +max_wall_time: float
        +plugin_content: bytes
        +description: str
        +display_name: str
    }
    
    class ScalarDatum {
        +step: int
        +wall_time: float
        +value: float
    }
    
    class TensorTimeSeries {
        +max_step: int
        +max_wall_time: float
        +plugin_content: bytes
        +description: str
        +display_name: str
    }
    
    class TensorDatum {
        +step: int
        +wall_time: float
        +numpy: ndarray
    }
    
    class Hyperparameter {
        +hyperparameter_name: str
        +hyperparameter_display_name: str
        +domain_type: HyperparameterDomainType
        +domain: Union[Tuple, Collection]
        +differs: bool
    }
    
    class HyperparameterSessionGroup {
        +root: HyperparameterSessionRun
        +sessions: Sequence[HyperparameterSessionRun]
        +hyperparameter_values: Collection[HyperparameterValue]
    }
    
    DataProvider --> Run
    DataProvider --> ScalarTimeSeries
    DataProvider --> ScalarDatum
    DataProvider --> TensorTimeSeries
    DataProvider --> TensorDatum
    DataProvider --> Hyperparameter
    DataProvider --> HyperparameterSessionGroup
```

Sources: [tensorboard/data/provider.py:557-609](), [tensorboard/data/provider.py:876-928](), [tensorboard/data/provider.py:1042-1064](), [tensorboard/data/provider.py:624-664](), [tensorboard/data/provider.py:689-738]()

### Hyperparameter Data Types

The interface includes specialized support for hyperparameter experiments:

| Type | Purpose | Key Fields |
|------|---------|------------|
| `HyperparameterDomainType` | Enum for hyperparameter value types | `INTERVAL`, `DISCRETE_FLOAT`, `DISCRETE_STRING`, `DISCRETE_BOOL` |
| `HyperparameterValue` | Single hyperparameter value | `hyperparameter_name`, `domain_type`, `value` |
| `HyperparameterFilter` | Filter for hyperparameter queries | `hyperparameter_name`, `filter_type`, `filter` |
| `HyperparameterSort` | Sort criteria for hyperparameter queries | `hyperparameter_name`, `sort_direction` |
| `ListHyperparametersResult` | Result from listing hyperparameters | `hyperparameters`, `session_groups` |

Sources: [tensorboard/data/provider.py:611-622](), [tensorboard/data/provider.py:666-687](), [tensorboard/data/provider.py:751-777](), [tensorboard/data/provider.py:788-801](), [tensorboard/data/provider.py:803-816]()

## Key Interface Methods

### Core Data Access Methods

The `DataProvider` interface defines several categories of methods for different data types:

```mermaid
graph LR
    subgraph "Metadata Methods"
        experiment_metadata["experiment_metadata()"]
        list_plugins["list_plugins()"]
        list_runs["list_runs()"]
    end
    
    subgraph "Scalar Methods"
        list_scalars["list_scalars()"]
        read_scalars["read_scalars()"]
        read_last_scalars["read_last_scalars()"]
    end
    
    subgraph "Tensor Methods"
        list_tensors["list_tensors()"]
        read_tensors["read_tensors()"]
    end
    
    subgraph "Blob Methods"
        list_blob_sequences["list_blob_sequences()"]
        read_blob_sequences["read_blob_sequences()"]
        read_blob["read_blob()"]
    end
    
    subgraph "Hyperparameter Methods"
        list_hyperparameters["list_hyperparameters()"]
        read_hyperparameters["read_hyperparameters()"]
    end
    
    DataProvider --> experiment_metadata
    DataProvider --> list_plugins
    DataProvider --> list_runs
    DataProvider --> list_scalars
    DataProvider --> read_scalars
    DataProvider --> read_last_scalars
    DataProvider --> list_tensors
    DataProvider --> read_tensors
    DataProvider --> list_blob_sequences
    DataProvider --> read_blob_sequences
    DataProvider --> read_blob
    DataProvider --> list_hyperparameters
    DataProvider --> read_hyperparameters
```

### Method Signatures and Parameters

| Method | Key Parameters | Return Type |
|--------|---------------|-------------|
| `list_scalars` | `experiment_id`, `plugin_name`, `run_tag_filter` | `Dict[run][tag] -> ScalarTimeSeries` |
| `read_scalars` | `experiment_id`, `plugin_name`, `downsample`, `run_tag_filter` | `Dict[run][tag] -> List[ScalarDatum]` |
| `read_last_scalars` | `experiment_id`, `plugin_name`, `run_tag_filter` | `Dict[run][tag] -> ScalarDatum` |
| `list_hyperparameters` | `experiment_ids`, `limit` | `ListHyperparametersResult` |
| `read_hyperparameters` | `experiment_ids`, `filters`, `sort`, `hparams_to_include` | `Sequence[HyperparameterSessionGroup]` |

Sources: [tensorboard/data/provider.py:186-210](), [tensorboard/data/provider.py:212-249](), [tensorboard/data/provider.py:252-293](), [tensorboard/data/provider.py:431-448](), [tensorboard/data/provider.py:450-481]()

## Implementations

### GrpcDataProvider

The `GrpcDataProvider` implementation communicates with a gRPC server to access data:

```mermaid
graph TB
    subgraph "Python Client"
        GrpcDataProvider["GrpcDataProvider"]
        TensorBoardDataProviderStub["TensorBoardDataProviderStub"]
    end
    
    subgraph "gRPC Protocol"
        GetExperimentRequest["GetExperimentRequest"]
        ListScalarsRequest["ListScalarsRequest"]
        ReadScalarsRequest["ReadScalarsRequest"]
        ListTensorsRequest["ListTensorsRequest"]
        ReadTensorsRequest["ReadTensorsRequest"]
    end
    
    subgraph "Rust Server"
        DataProviderHandler["DataProviderHandler"]
        TensorBoardDataProvider["TensorBoardDataProvider trait"]
    end
    
    GrpcDataProvider --> TensorBoardDataProviderStub
    TensorBoardDataProviderStub --> GetExperimentRequest
    TensorBoardDataProviderStub --> ListScalarsRequest
    TensorBoardDataProviderStub --> ReadScalarsRequest
    TensorBoardDataProviderStub --> ListTensorsRequest
    TensorBoardDataProviderStub --> ReadTensorsRequest
    
    GetExperimentRequest --> DataProviderHandler
    ListScalarsRequest --> DataProviderHandler
    ReadScalarsRequest --> DataProviderHandler
    ListTensorsRequest --> DataProviderHandler
    ReadTensorsRequest --> DataProviderHandler
    
    DataProviderHandler --> TensorBoardDataProvider
```

Sources: [tensorboard/data/grpc_provider.py:35-51](), [tensorboard/data/grpc_provider.py:30-32](), [tensorboard/data/server/server.rs:37-51]()

### Rust gRPC Server Implementation

The Rust server provides high-performance data access:

```mermaid
graph TB
    subgraph "gRPC Service Methods"
        get_experiment["get_experiment()"]
        list_plugins["list_plugins()"]
        list_runs["list_runs()"]
        list_scalars["list_scalars()"]
        read_scalars["read_scalars()"]
        list_tensors["list_tensors()"]
        read_tensors["read_tensors()"]
        list_blob_sequences["list_blob_sequences()"]
        read_blob_sequences["read_blob_sequences()"]
        read_blob["read_blob()"]
    end
    
    subgraph "Data Storage"
        Commit["Commit"]
        RunData["HashMap<Run, RwLock<RunData>>"]
        ScalarTimeSeries["ScalarTimeSeries"]
        TensorTimeSeries["TensorTimeSeries"]
        BlobSequenceTimeSeries["BlobSequenceTimeSeries"]
    end
    
    DataProviderHandler --> get_experiment
    DataProviderHandler --> list_plugins
    DataProviderHandler --> list_runs
    DataProviderHandler --> list_scalars
    DataProviderHandler --> read_scalars
    DataProviderHandler --> list_tensors
    DataProviderHandler --> read_tensors
    DataProviderHandler --> list_blob_sequences
    DataProviderHandler --> read_blob_sequences
    DataProviderHandler --> read_blob
    
    get_experiment --> Commit
    list_plugins --> RunData
    list_runs --> RunData
    list_scalars --> ScalarTimeSeries
    read_scalars --> ScalarTimeSeries
    list_tensors --> TensorTimeSeries
    read_tensors --> TensorTimeSeries
    list_blob_sequences --> BlobSequenceTimeSeries
    read_blob_sequences --> BlobSequenceTimeSeries
```

Sources: [tensorboard/data/server/server.rs:60-134](), [tensorboard/data/server/server.rs:136-188](), [tensorboard/data/server/server.rs:190-245](), [tensorboard/data/server/server.rs:247-299]()

## Usage in Plugins

### HParams Plugin Integration

The HParams plugin demonstrates extensive use of the DataProvider interface:

```mermaid
graph TB
    subgraph "HParams Plugin"
        HParamsPlugin["HParamsPlugin"]
        BackendContext["backend_context.Context"]
        ListSessionGroups["list_session_groups.Handler"]
        GetExperiment["get_experiment.Handler"]
    end
    
    subgraph "DataProvider Methods Used"
        list_tensors["list_tensors()"]
        list_scalars["list_scalars()"]
        read_last_scalars["read_last_scalars()"]
        list_hyperparameters["list_hyperparameters()"]
        read_hyperparameters["read_hyperparameters()"]
    end
    
    subgraph "Data Processing"
        hparams_metadata["hparams_metadata()"]
        scalars_metadata["scalars_metadata()"]
        experiment_from_metadata["experiment_from_metadata()"]
        session_groups_from_data_provider["session_groups_from_data_provider()"]
    end
    
    HParamsPlugin --> BackendContext
    BackendContext --> ListSessionGroups
    BackendContext --> GetExperiment
    
    BackendContext --> list_tensors
    BackendContext --> list_scalars
    BackendContext --> read_last_scalars
    BackendContext --> list_hyperparameters
    BackendContext --> read_hyperparameters
    
    list_tensors --> hparams_metadata
    list_scalars --> scalars_metadata
    read_last_scalars --> experiment_from_metadata
    list_hyperparameters --> session_groups_from_data_provider
    read_hyperparameters --> session_groups_from_data_provider
```

Sources: [tensorboard/plugins/hparams/backend_context.py:48-55](), [tensorboard/plugins/hparams/backend_context.py:136-155](), [tensorboard/plugins/hparams/backend_context.py:175-193](), [tensorboard/plugins/hparams/backend_context.py:195-211]()

### Context and Request Handling

The `backend_context.Context` class wraps the base TensorBoard context and provides specialized methods for plugin data access:

| Method | Purpose | DataProvider Method Used |
|--------|---------|-------------------------|
| `hparams_metadata` | Read hparams tensor metadata | `list_tensors` |
| `scalars_metadata` | Read scalar metadata | `list_scalars` |
| `read_last_scalars` | Get latest scalar values | `read_last_scalars` |
| `hparams_from_data_provider` | Get hyperparameter definitions | `list_hyperparameters` |
| `session_groups_from_data_provider` | Get hyperparameter session groups | `read_hyperparameters` |

Sources: [tensorboard/plugins/hparams/backend_context.py:136-155](), [tensorboard/plugins/hparams/backend_context.py:157-173](), [tensorboard/plugins/hparams/backend_context.py:175-193](), [tensorboard/plugins/hparams/backend_context.py:195-199](), [tensorboard/plugins/hparams/backend_context.py:201-211]()

## Data Flow Architecture

The complete data flow from storage to frontend demonstrates how the DataProvider interface enables modular data access:

```mermaid
graph TB
    subgraph "Data Storage Layer"
        EventFiles["Event Files (.tfevents)"]
        Database["Database"]
        RustServer["Rust gRPC Server"]
    end
    
    subgraph "DataProvider Layer"
        DataProvider["DataProvider Interface"]
        GrpcDataProvider["GrpcDataProvider"]
        MultiplexerDataProvider["MultiplexerDataProvider"]
    end
    
    subgraph "Plugin Layer"
        BackendContext["backend_context.Context"]
        HParamsPlugin["HParamsPlugin"]
        ScalarPlugin["ScalarPlugin"]
    end
    
    subgraph "Frontend Layer"
        HTTPEndpoints["HTTP API Endpoints"]
        AngularComponents["Angular Components"]
    end
    
    EventFiles --> MultiplexerDataProvider
    Database --> MultiplexerDataProvider
    RustServer --> GrpcDataProvider
    
    GrpcDataProvider --> DataProvider
    MultiplexerDataProvider --> DataProvider
    
    DataProvider --> BackendContext
    BackendContext --> HParamsPlugin
    DataProvider --> ScalarPlugin
    
    HParamsPlugin --> HTTPEndpoints
    ScalarPlugin --> HTTPEndpoints
    HTTPEndpoints --> AngularComponents
```

Sources: [tensorboard/data/provider.py:26-131](), [tensorboard/data/grpc_provider.py:35-51](), [tensorboard/plugins/hparams/backend_context.py:37-55](), [tensorboard/plugins/hparams/hparams_plugin.py:45-76]()

The DataProvider interface serves as the critical abstraction layer that enables TensorBoard's modular architecture, allowing different storage backends to be used transparently while providing a consistent API for plugins to access experiment data.

---

# Page: Rust Data Server

# Rust Data Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/data/proto/BUILD](tensorboard/data/proto/BUILD)
- [tensorboard/data/proto/data_provider.proto](tensorboard/data/proto/data_provider.proto)
- [tensorboard/data/server/BUILD](tensorboard/data/server/BUILD)
- [tensorboard/data/server/Cargo.lock](tensorboard/data/server/Cargo.lock)
- [tensorboard/data/server/Cargo.toml](tensorboard/data/server/Cargo.toml)
- [tensorboard/data/server/gen_protos_tool.rs](tensorboard/data/server/gen_protos_tool.rs)
- [tensorboard/data/server/lib.rs](tensorboard/data/server/lib.rs)
- [tensorboard/data/server/main.rs](tensorboard/data/server/main.rs)
- [tensorboard/data/server/pip_package/tensorboard_data_server/__init__.py](tensorboard/data/server/pip_package/tensorboard_data_server/__init__.py)
- [tensorboard/data/server/tensorboard.data.pb.rs](tensorboard/data/server/tensorboard.data.pb.rs)
- [third_party/rust/BUILD.bazel](third_party/rust/BUILD.bazel)
- [third_party/rust/crates.bzl](third_party/rust/crates.bzl)
- [third_party/rust/remote/BUILD.const_fn-0.4.5.bazel](third_party/rust/remote/BUILD.const_fn-0.4.5.bazel)
- [third_party/rust/remote/BUILD.crossbeam-0.8.0.bazel](third_party/rust/remote/BUILD.crossbeam-0.8.0.bazel)
- [third_party/rust/remote/BUILD.crossbeam-channel-0.5.0.bazel](third_party/rust/remote/BUILD.crossbeam-channel-0.5.0.bazel)
- [third_party/rust/remote/BUILD.crossbeam-deque-0.8.1.bazel](third_party/rust/remote/BUILD.crossbeam-deque-0.8.1.bazel)
- [third_party/rust/remote/BUILD.crossbeam-epoch-0.9.1.bazel](third_party/rust/remote/BUILD.crossbeam-epoch-0.9.1.bazel)
- [third_party/rust/remote/BUILD.crossbeam-queue-0.3.1.bazel](third_party/rust/remote/BUILD.crossbeam-queue-0.3.1.bazel)
- [third_party/rust/remote/BUILD.crossbeam-utils-0.8.8.bazel](third_party/rust/remote/BUILD.crossbeam-utils-0.8.8.bazel)
- [third_party/rust/remote/BUILD.memoffset-0.6.5.bazel](third_party/rust/remote/BUILD.memoffset-0.6.5.bazel)
- [third_party/rust/remote/BUILD.rayon-1.5.0.bazel](third_party/rust/remote/BUILD.rayon-1.5.0.bazel)
- [third_party/rust/remote/BUILD.rayon-core-1.9.0.bazel](third_party/rust/remote/BUILD.rayon-core-1.9.0.bazel)

</details>



## Purpose and Scope

The Rust Data Server (internally called `rustboard`) is a high-performance gRPC-based data server that provides an alternative backend for TensorBoard data access. It serves as an efficient replacement or supplement to the Python-based data processing pipeline, offering faster data retrieval and processing capabilities for TensorBoard experiments.

For information about the Python-based data processing pipeline, see [Data Processing Pipeline](#3). For details about the overall plugin system that consumes this data, see [Plugin System Architecture](#2.2).

## Architecture Overview

The Rust Data Server is implemented as a standalone gRPC service that reads TensorBoard event files and serves structured data to clients. It provides a well-defined protocol buffer interface for accessing experiment data including scalars, tensors, and blob sequences.

```mermaid
graph TB
    subgraph "TensorBoard Frontend"
        WebApp["Angular Web App"]
        Plugins["TensorBoard Plugins"]
    end
    
    subgraph "Data Sources"
        EventFiles["Event Files (.tfevents)"]
        LogDir["Log Directory"]
        GCS["Google Cloud Storage"]
    end
    
    subgraph "Rust Data Server (rustboard)"
        GrpcService["gRPC Service<br/>TensorBoardDataProvider"]
        EventProcessor["Event File Processor"]
        DataProvider["Data Provider Interface"]
        
        subgraph "Core Modules"
            EventFile["event_file"]
            TfRecord["tf_record"]
            Reservoir["reservoir"]
            Downsample["downsample"]
            BlobKey["blob_key"]
        end
        
        subgraph "Storage Backends"
            DiskLogdir["disk_logdir"]
            GcsModule["gcs"]
        end
    end
    
    subgraph "Build System"
        Bazel["Bazel Build"]
        Cargo["Cargo/Rust Toolchain"]
    end
    
    EventFiles --> EventProcessor
    LogDir --> DiskLogdir
    GCS --> GcsModule
    
    EventProcessor --> EventFile
    EventProcessor --> TfRecord
    
    DataProvider --> Reservoir
    DataProvider --> Downsample
    DataProvider --> BlobKey
    
    DiskLogdir --> DataProvider
    GcsModule --> DataProvider
    
    DataProvider --> GrpcService
    GrpcService --> WebApp
    GrpcService --> Plugins
    
    Bazel --> Cargo
    Cargo --> GrpcService
```

**Sources:** [tensorboard/data/server/lib.rs:24-38](), [tensorboard/data/server/BUILD:31-85](), [tensorboard/data/proto/data_provider.proto:12-36]()

## gRPC Service Interface

The server implements the `TensorBoardDataProvider` gRPC service, which provides a comprehensive API for accessing TensorBoard experiment data. The service is defined in protocol buffers and supports various data types and filtering options.

### Service Methods

```mermaid
graph LR
    subgraph "TensorBoardDataProvider Service"
        GetExperiment["GetExperiment"]
        ListPlugins["ListPlugins"]
        ListRuns["ListRuns"]
        ListScalars["ListScalars"]
        ReadScalars["ReadScalars"]
        ListTensors["ListTensors"]
        ReadTensors["ReadTensors"]
        ListBlobSequences["ListBlobSequences"]
        ReadBlobSequences["ReadBlobSequences"]
        ReadBlob["ReadBlob"]
    end
    
    subgraph "Request Types"
        GetExperimentRequest
        ListPluginsRequest
        ListRunsRequest
        ListScalarsRequest
        ReadScalarsRequest
        ListTensorsRequest
        ReadTensorsRequest
        ListBlobSequencesRequest
        ReadBlobSequencesRequest
        ReadBlobRequest
    end
    
    subgraph "Response Types"
        GetExperimentResponse
        ListPluginsResponse
        ListRunsResponse
        ListScalarsResponse
        ReadScalarsResponse
        ListTensorsResponse
        ReadTensorsResponse
        ListBlobSequencesResponse
        ReadBlobSequencesResponse
        ReadBlobResponse
    end
    
    GetExperimentRequest --> GetExperiment
    ListPluginsRequest --> ListPlugins
    ListRunsRequest --> ListRuns
    ListScalarsRequest --> ListScalars
    ReadScalarsRequest --> ReadScalars
    ListTensorsRequest --> ListTensors
    ReadTensorsRequest --> ReadTensors
    ListBlobSequencesRequest --> ListBlobSequences
    ReadBlobSequencesRequest --> ReadBlobSequences
    ReadBlobRequest --> ReadBlob
    
    GetExperiment --> GetExperimentResponse
    ListPlugins --> ListPluginsResponse
    ListRuns --> ListRunsResponse
    ListScalars --> ListScalarsResponse
    ReadScalars --> ReadScalarsResponse
    ListTensors --> ListTensorsResponse
    ReadTensors --> ReadTensorsResponse
    ListBlobSequences --> ListBlobSequencesResponse
    ReadBlobSequences --> ReadBlobSequencesResponse
    ReadBlob --> ReadBlobResponse
```

### Key Data Types

| Type | Purpose | Fields |
|------|---------|--------|
| `GetExperimentResponse` | Experiment metadata | `data_location`, `name`, `description`, `creation_time` |
| `ScalarData` | Time series scalar data | `step[]`, `wall_time[]`, `value[]` |
| `TensorData` | Time series tensor data | `step[]`, `wall_time[]`, `value[]` |
| `BlobSequenceData` | Time series blob sequences | `step[]`, `wall_time[]`, `values[]` |
| `PluginFilter` | Filter by plugin name | `plugin_name` |
| `RunTagFilter` | Filter by runs and tags | `runs`, `tags` |
| `Downsample` | Downsampling specification | `num_points` |

**Sources:** [tensorboard/data/proto/data_provider.proto:12-36](), [tensorboard/data/server/tensorboard.data.pb.rs:16-461]()

## Core Components

The Rust Data Server is organized into several key modules that handle different aspects of data processing and serving.

### Module Architecture

```mermaid
graph TB
    subgraph "rustboard_core Library"
        LibMain["lib.rs<br/>VERSION: 0.8.0-alpha.0"]
        
        subgraph "Data Processing"
            EventFile["event_file.rs<br/>Event File Reader"]
            TfRecord["tf_record.rs<br/>TFRecord Parser"]
            MaskedCrc["masked_crc.rs<br/>CRC Validation"]
            Reservoir["reservoir.rs<br/>Reservoir Sampling"]
            Downsample["downsample.rs<br/>Data Downsampling"]
        end
        
        subgraph "Storage Backends"
            DiskLogdir["disk_logdir.rs<br/>Local Filesystem"]
            GcsModule["gcs/<br/>Google Cloud Storage"]
            GcsAuth["gcs/auth.rs"]
            GcsClient["gcs/client.rs"]
            GcsLogdir["gcs/logdir.rs"]
        end
        
        subgraph "Core Services"
            Server["server.rs<br/>gRPC Server"]
            DataCompat["data_compat.rs<br/>Data Compatibility"]
            BlobKey["blob_key.rs<br/>Blob Key Management"]
            Types["types.rs<br/>Core Data Types"]
        end
        
        subgraph "CLI and Utilities"
            Cli["cli.rs<br/>Command Line Interface"]
            DynamicLogdir["cli/dynamic_logdir.rs"]
            Run["run.rs<br/>Run Management"]
            Commit["commit.rs<br/>Commit Information"]
        end
    end
    
    subgraph "Protocol Buffers"
        TensorboardProto["tensorboard.pb.rs<br/>TensorFlow Protos"]
        DataProviderProto["tensorboard.data.pb.rs<br/>Data Provider API"]
        FileDescriptor["descriptor.bin<br/>Proto Descriptors"]
    end
    
    LibMain --> EventFile
    LibMain --> TfRecord
    LibMain --> Server
    LibMain --> Cli
    
    EventFile --> MaskedCrc
    EventFile --> TfRecord
    
    Server --> DataCompat
    Server --> BlobKey
    Server --> Types
    
    DiskLogdir --> EventFile
    GcsModule --> GcsAuth
    GcsModule --> GcsClient
    GcsModule --> GcsLogdir
    
    Reservoir --> Downsample
    
    Server --> TensorboardProto
    Server --> DataProviderProto
    Server --> FileDescriptor
```

### Key Dependencies

The server utilizes several important Rust crates for its functionality:

| Crate | Purpose | Usage |
|-------|---------|--------|
| `tonic` | gRPC framework | Server implementation and client generation |
| `prost` | Protocol buffer serialization | Message parsing and generation |
| `tokio` | Async runtime | Asynchronous I/O and task management |
| `rayon` | Parallel processing | Multi-threaded data processing |
| `gcp_auth` | Google Cloud authentication | GCS access credentials |
| `crossbeam` | Concurrent data structures | Thread-safe collections |
| `walkdir` | Directory traversal | File system scanning |

**Sources:** [tensorboard/data/server/lib.rs:24-38](), [tensorboard/data/server/Cargo.toml:26-52](), [tensorboard/data/server/BUILD:31-85]()

## Build System Integration

The Rust Data Server is integrated into TensorBoard's Bazel-based build system, with support for cross-platform compilation and dependency management.

### Build Configuration

```mermaid
graph LR
    subgraph "Bazel Build System"
        BuildFile["BUILD<br/>Bazel Configuration"]
        RustLibrary["rust_library<br/>rustboard_core"]
        RustBinary["rust_binary<br/>server"]
        RustTest["rust_test<br/>rustboard_core_test"]
    end
    
    subgraph "Cargo Integration"
        CargoToml["Cargo.toml<br/>Rust Dependencies"]
        CargoLock["Cargo.lock<br/>Dependency Lock"]
        ThirdPartyRust["//third_party/rust<br/>Bazel-Cargo Bridge"]
    end
    
    subgraph "Protocol Buffer Generation"
        GenProtos["gen_protos<br/>Proto Generation"]
        GenProtosTool["gen_protos_tool.rs<br/>Prost/Tonic Builder"]
        ProtoSrcs["Proto Source Files"]
        GeneratedBindings["Generated Rust Bindings"]
    end
    
    subgraph "Python Package"
        PipPackage["pip_package/<br/>Python Distribution"]
        TensorboardDataServer["tensorboard_data_server<br/>Python Module"]
        ServerBinary["server_binary()<br/>Path Resolution"]
    end
    
    BuildFile --> RustLibrary
    BuildFile --> RustBinary
    BuildFile --> RustTest
    
    CargoToml --> ThirdPartyRust
    CargoLock --> ThirdPartyRust
    ThirdPartyRust --> RustLibrary
    
    GenProtos --> GenProtosTool
    ProtoSrcs --> GenProtos
    GenProtos --> GeneratedBindings
    GeneratedBindings --> RustLibrary
    
    RustBinary --> PipPackage
    PipPackage --> TensorboardDataServer
    TensorboardDataServer --> ServerBinary
```

### Cross-Platform Support

The build system supports multiple target platforms as defined in the Cargo configuration:

- `x86_64-apple-darwin` (macOS)
- `x86_64-pc-windows-msvc` (Windows)
- `x86_64-unknown-linux-gnu` (Linux)

**Sources:** [tensorboard/data/server/BUILD:1-221](), [tensorboard/data/server/Cargo.toml:75-85](), [tensorboard/data/server/gen_protos_tool.rs:18-50]()

## Integration with TensorBoard

The Rust Data Server integrates with the broader TensorBoard ecosystem through multiple interfaces and deployment mechanisms.

### Python Integration

```mermaid
graph TB
    subgraph "Python TensorBoard"
        TensorboardApp["TensorBoard Application"]
        DataProvider["Data Provider Interface"]
        EventMultiplexer["Event Multiplexer"]
    end
    
    subgraph "Rust Data Server Package"
        PipPackage["tensorboard-data-server<br/>Python Package"]
        ServerBinary["server_binary()<br/>Binary Path Function"]
        RustboardBinary["rustboard<br/>Compiled Binary"]
    end
    
    subgraph "Process Management"
        Subprocess["subprocess.Popen<br/>Process Spawning"]
        GrpcClient["gRPC Client<br/>Python → Rust"]
        GrpcServer["gRPC Server<br/>Rust Process"]
    end
    
    subgraph "Data Flow"
        EventFiles["Event Files"]
        LogDirectory["Log Directory"]
        ScalarData["Scalar Data"]
        TensorData["Tensor Data"]
        BlobData["Blob Data"]
    end
    
    TensorboardApp --> DataProvider
    DataProvider --> EventMultiplexer
    
    DataProvider --> PipPackage
    PipPackage --> ServerBinary
    ServerBinary --> RustboardBinary
    
    RustboardBinary --> Subprocess
    Subprocess --> GrpcServer
    TensorboardApp --> GrpcClient
    GrpcClient --> GrpcServer
    
    EventFiles --> GrpcServer
    LogDirectory --> GrpcServer
    GrpcServer --> ScalarData
    GrpcServer --> TensorData
    GrpcServer --> BlobData
```

### Command Line Interface

The server provides a comprehensive CLI for standalone operation:

```bash
# Basic usage
rustboard --logdir /path/to/logs --port 6806

# With specific experiment ID
rustboard --logdir /path/to/logs --experiment-id my-experiment

# With Google Cloud Storage
rustboard --logdir gs://my-bucket/logs --port 6806
```

**Sources:** [tensorboard/data/server/main.rs:16-18](), [tensorboard/data/server/pip_package/tensorboard_data_server/__init__.py:25-35](), [tensorboard/data/server/cli.rs]()

## Performance Characteristics

The Rust Data Server is designed for high performance data serving with several optimization strategies:

### Data Processing Optimizations

- **Parallel Processing**: Uses `rayon` for multi-threaded data processing
- **Reservoir Sampling**: Efficient downsampling for large datasets
- **Streaming I/O**: Async processing with `tokio` for non-blocking operations
- **Memory-Efficient**: Streaming blob responses to handle large files
- **Caching**: Intelligent caching of parsed event file data

### Benchmarking

The server includes benchmarking utilities for performance testing:

```mermaid
graph LR
    subgraph "Benchmarking Tools"
        BenchBinary["bench<br/>Benchmark Binary"]
        BenchRs["bench.rs<br/>Benchmark Implementation"]
        PerformanceTests["Performance Test Suite"]
    end
    
    subgraph "Utility Tools"
        GsutilBinary["gsutil<br/>GCS Utility"]
        GsutilRs["gcs/gsutil.rs<br/>GCS Operations"]
        GcsTests["GCS Integration Tests"]
    end
    
    BenchBinary --> BenchRs
    BenchRs --> PerformanceTests
    
    GsutilBinary --> GsutilRs
    GsutilRs --> GcsTests
```

**Sources:** [tensorboard/data/server/BUILD:96-119](), [tensorboard/data/server/Cargo.toml:42-53]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/backend/event_processing/plugin_asset_util.py](tensorboard/backend/event_processing/plugin_asset_util.py)
- [tensorboard/plugin_util.py](tensorboard/plugin_util.py)
- [tensorboard/plugin_util_test.py](tensorboard/plugin_util_test.py)
- [tensorboard/plugins/audio/BUILD](tensorboard/plugins/audio/BUILD)
- [tensorboard/plugins/audio/audio_plugin.py](tensorboard/plugins/audio/audio_plugin.py)
- [tensorboard/plugins/audio/audio_plugin_test.py](tensorboard/plugins/audio/audio_plugin_test.py)
- [tensorboard/plugins/distribution/BUILD](tensorboard/plugins/distribution/BUILD)
- [tensorboard/plugins/distribution/compressor.py](tensorboard/plugins/distribution/compressor.py)
- [tensorboard/plugins/distribution/compressor_test.py](tensorboard/plugins/distribution/compressor_test.py)
- [tensorboard/plugins/distribution/distributions_plugin.py](tensorboard/plugins/distribution/distributions_plugin.py)
- [tensorboard/plugins/distribution/distributions_plugin_test.py](tensorboard/plugins/distribution/distributions_plugin_test.py)
- [tensorboard/plugins/distribution/metadata.py](tensorboard/plugins/distribution/metadata.py)
- [tensorboard/plugins/histogram/BUILD](tensorboard/plugins/histogram/BUILD)
- [tensorboard/plugins/histogram/histograms_plugin.py](tensorboard/plugins/histogram/histograms_plugin.py)
- [tensorboard/plugins/histogram/histograms_plugin_test.py](tensorboard/plugins/histogram/histograms_plugin_test.py)
- [tensorboard/plugins/image/BUILD](tensorboard/plugins/image/BUILD)
- [tensorboard/plugins/image/images_plugin.py](tensorboard/plugins/image/images_plugin.py)
- [tensorboard/plugins/image/images_plugin_test.py](tensorboard/plugins/image/images_plugin_test.py)
- [tensorboard/plugins/metrics/BUILD](tensorboard/plugins/metrics/BUILD)
- [tensorboard/plugins/metrics/metrics_plugin.py](tensorboard/plugins/metrics/metrics_plugin.py)
- [tensorboard/plugins/projector/BUILD](tensorboard/plugins/projector/BUILD)
- [tensorboard/plugins/projector/__init__.py](tensorboard/plugins/projector/__init__.py)
- [tensorboard/plugins/projector/metadata.py](tensorboard/plugins/projector/metadata.py)
- [tensorboard/plugins/projector/projector_api_test.py](tensorboard/plugins/projector/projector_api_test.py)
- [tensorboard/plugins/projector/projector_plugin.py](tensorboard/plugins/projector/projector_plugin.py)
- [tensorboard/plugins/projector/projector_plugin_test.py](tensorboard/plugins/projector/projector_plugin_test.py)
- [tensorboard/plugins/scalar/BUILD](tensorboard/plugins/scalar/BUILD)
- [tensorboard/plugins/scalar/scalars_plugin.py](tensorboard/plugins/scalar/scalars_plugin.py)
- [tensorboard/plugins/scalar/scalars_plugin_test.py](tensorboard/plugins/scalar/scalars_plugin_test.py)
- [tensorboard/plugins/text/BUILD](tensorboard/plugins/text/BUILD)
- [tensorboard/plugins/text/text_plugin.py](tensorboard/plugins/text/text_plugin.py)
- [tensorboard/plugins/text/text_plugin_test.py](tensorboard/plugins/text/text_plugin_test.py)
- [tensorboard/util/BUILD](tensorboard/util/BUILD)
- [tensorboard/util/img_mime_type_detector.py](tensorboard/util/img_mime_type_detector.py)

</details>



This page documents TensorBoard's plugin system architecture, which enables extensibility through a standardized interface for adding new visualizations and functionality. The plugin system allows TensorBoard to be modular, with each plugin responsible for a specific type of data visualization or analysis capability.

## Overview

TensorBoard's plugin system provides a framework for extending TensorBoard with custom visualizations and data processing capabilities. Each plugin is responsible for:

1. Processing specific types of TensorFlow summary data
2. Providing backend HTTP endpoints to serve that data
3. Delivering frontend code to visualize the data

The plugin architecture follows a clear separation between backend (Python) and frontend (JavaScript/TypeScript) components, with a well-defined interface between them.

```mermaid
graph TD
    subgraph "TensorBoard Plugin Architecture"
        TBWSGIApp["TensorBoardWSGI"]
        BasePlugin["base_plugin.TBPlugin"]
        PluginLoader["Plugin Loading"]
        DataProvider["DataProvider"]
        
        TBWSGIApp --> PluginLoader
        PluginLoader --> BasePlugin
        DataProvider --> BasePlugin
        
        subgraph "Core Plugin Implementations"
            BasePlugin --> ScalarsPlugin["scalars_plugin.ScalarsPlugin"]
            BasePlugin --> ProjectorPlugin["projector_plugin.ProjectorPlugin"]
            BasePlugin --> HistogramsPlugin["histograms_plugin.HistogramsPlugin"]
            BasePlugin --> ImagesPlugin["images_plugin.ImagesPlugin"]
            BasePlugin --> TextPlugin["text_plugin.TextPlugin"]
            BasePlugin --> AudioPlugin["audio_plugin.AudioPlugin"]
        end
        
        subgraph "Plugin Routes"
            ScalarsPlugin --> ScalarsRoutes["/scalars, /tags"]
            ProjectorPlugin --> ProjectorRoutes["/runs, /tensor, /metadata"]
            HistogramsPlugin --> HistRoutes["/histograms, /tags"]
            ImagesPlugin --> ImagesRoutes["/images, /individualImage"]
            TextPlugin --> TextRoutes["/text, /tags"]
            AudioPlugin --> AudioRoutes["/audio, /individualAudio"]
        end
    end
```

Sources:
- [tensorboard/plugins/scalar/scalars_plugin.py:45-76](tensorboard/plugins/scalar/scalars_plugin.py:45-76)
- [tensorboard/plugins/projector/projector_plugin.py:224-273](tensorboard/plugins/projector/projector_plugin.py:224-273)
- [tensorboard/plugins/histogram/histograms_plugin.py:35-72](tensorboard/plugins/histogram/histograms_plugin.py:35-72)
- [tensorboard/plugins/image/images_plugin.py:33-65](tensorboard/plugins/image/images_plugin.py:33-65)
- [tensorboard/plugins/text/text_plugin.py:210-290](tensorboard/plugins/text/text_plugin.py:210-290)
- [tensorboard/plugins/audio/audio_plugin.py:40-68](tensorboard/plugins/audio/audio_plugin.py:40-68)

## Plugin Architecture

### Core Components

The plugin system has several key components:

1. **TBPlugin**: Abstract base class that all plugins must extend
2. **TBLoader**: Interface for loading plugins and handling command-line flags
3. **BasicLoader**: Simple loader implementation for most plugins
4. **TBContext**: Object that provides plugins with access to data and configuration

```mermaid
classDiagram
    class TBPlugin {
        <<abstract>>
        +plugin_name: string
        +__init__(context)
        +get_plugin_apps()
        +is_active()
        +frontend_metadata()
        +data_plugin_names()
    }
    
    class ScalarsPlugin {
        +plugin_name = "scalars"
        +scalars_route()
        +tags_route()
        +scalars_impl()
        +index_impl()
    }
    
    class ProjectorPlugin {
        +plugin_name = "projector"
        +_serve_runs()
        +_serve_config()
        +_serve_tensor()
        +_serve_metadata()
        +is_active()
    }
    
    class HistogramsPlugin {
        +plugin_name = "histograms"
        +histograms_route()
        +tags_route()
        +histograms_impl()
        +index_impl()
    }
    
    class TBContext {
        +logdir
        +data_provider
        +sampling_hints
        +window_title
    }
    
    TBPlugin <|-- ScalarsPlugin
    TBPlugin <|-- ProjectorPlugin
    TBPlugin <|-- HistogramsPlugin
    TBPlugin --> TBContext: uses
```

Sources:
- [tensorboard/plugins/scalar/scalars_plugin.py:45-76](tensorboard/plugins/scalar/scalars_plugin.py:45-76)
- [tensorboard/plugins/projector/projector_plugin.py:224-273](tensorboard/plugins/projector/projector_plugin.py:224-273)
- [tensorboard/plugins/histogram/histograms_plugin.py:35-69](tensorboard/plugins/histogram/histograms_plugin.py:35-69)
- [tensorboard/plugins/base_plugin.py:26-102](tensorboard/plugins/base_plugin.py:26-102)

### Frontend Integration

Plugins expose their frontend components through metadata that specifies how they should be loaded:

```mermaid
classDiagram
    class FrontendMetadata {
        +disable_reload: boolean
        +element_name: string
        +es_module_path: string
        +remove_dom: boolean
        +tab_name: string
        +is_ng_component: boolean
    }
    
    class TBPlugin {
        +frontend_metadata()
    }
    
    TBPlugin --> FrontendMetadata: returns
```

Sources:
- [tensorboard/plugins/base_plugin.py:104-131](tensorboard/plugins/base_plugin.py:104-131)
- [tensorboard/backend/application.py:449-513](tensorboard/backend/application.py:449-513)

## Plugin Data Processing Pipeline

Plugins process data through a standardized pipeline that integrates with TensorBoard's data providers:

```mermaid
graph LR
    subgraph "Data Sources"
        EventFiles["Event Files (.tfevents)"]
        DataProvider["data_provider.DataProvider"]
    end
    
    subgraph "Plugin Processing"
        ScalarsPlugin["scalars_plugin.ScalarsPlugin"]
        ProjectorPlugin["projector_plugin.ProjectorPlugin"]
        HistogramsPlugin["histograms_plugin.HistogramsPlugin"]
        
        ScalarsPlugin --> ScalarsImpl["scalars_impl()"]
        ProjectorPlugin --> TensorCache["LRUCache"]
        HistogramsPlugin --> HistImpl["histograms_impl()"]
    end
    
    subgraph "HTTP Routes"
        ScalarsRoute["/data/plugin/scalars/*"]
        ProjectorRoute["/data/plugin/projector/*"]
        HistRoute["/data/plugin/histograms/*"]
    end
    
    EventFiles --> DataProvider
    DataProvider --> ScalarsPlugin
    DataProvider --> ProjectorPlugin
    DataProvider --> HistogramsPlugin
    
    ScalarsImpl --> ScalarsRoute
    TensorCache --> ProjectorRoute
    HistImpl --> HistRoute
```

### Plugin Utility Functions

The `plugin_util` module provides common functionality used across plugins:

| Function | Purpose |
|----------|---------|
| `markdown_to_safe_html()` | Converts markdown to sanitized HTML |
| `safe_html()` | Sanitizes HTML content |
| `context()` | Extracts TensorBoard context from WSGI environ |
| `experiment_id()` | Gets experiment ID from request |
| `_MetadataVersionChecker` | Validates plugin metadata versions |

### Plugin Frontend Integration

Plugins specify their frontend integration through `frontend_metadata()`:

```mermaid
graph TD
    subgraph "Frontend Metadata Types"
        ESModule["es_module_path"]
        ElementName["element_name"]
        NgComponent["is_ng_component"]
    end
    
    subgraph "Plugin Examples"
        ProjectorFrontend["projector: es_module_path='/index.js'"]
        ScalarsFrontend["scalars: element_name='tf-scalar-dashboard'"]
        HParamsFrontend["hparams: is_ng_component=true"]
    end
    
    ESModule --> ProjectorFrontend
    ElementName --> ScalarsFrontend
    NgComponent --> HParamsFrontend
```

Sources:
- [tensorboard/plugins/scalar/scalars_plugin.py:101-124](tensorboard/plugins/scalar/scalars_plugin.py:101-124)
- [tensorboard/plugins/projector/projector_plugin.py:369-384](tensorboard/plugins/projector/projector_plugin.py:369-384)
- [tensorboard/plugins/histogram/histograms_plugin.py:102-128](tensorboard/plugins/histogram/histograms_plugin.py:102-128)
- [tensorboard/plugin_util.py:109-170](tensorboard/plugin_util.py:109-170)
- [tensorboard/plugin_util.py:223-268](tensorboard/plugin_util.py:223-268)

## Plugin Lifecycle

The lifecycle of a plugin in TensorBoard includes these key stages:

### 1. Plugin Discovery

During startup, TensorBoard discovers plugins either through the default set in `tensorboard/default.py` or custom plugins specified by the user.

### 2. Plugin Loading

Plugins are loaded via their loaders, which handle any initialization and error handling.

### 3. Plugin Registration

Once loaded, the plugin's HTTP routes are registered in the TensorBoard WSGI application.

### 4. Plugin Activity Determination

The frontend queries `/data/plugins_listing` to get the list of available plugins and their active status, determined by calling each plugin's `is_active()` method.

### 5. Plugin Frontend Loading

Based on the metadata returned by the plugin's `frontend_metadata()` method, the frontend loads the appropriate UI components.

### 6. Request Handling

As the user interacts with the UI, requests are routed to the appropriate plugin handler functions.

```mermaid
flowchart TB
    subgraph "Backend"
        Startup["TensorBoard Startup"]
        LoadPlugin["Load Plugin"]
        RegisterRoutes["Register Routes"]
        CheckActive["Check is_active()"]
        RequestHandler["Handle Requests"]
    end
    
    subgraph "Frontend"
        PluginList["Query Plugins Listing"]
        LoadUI["Load Plugin UI"]
        DisplayUI["Display UI"]
        UserAction["User Interaction"]
    end
    
    Startup --> LoadPlugin
    LoadPlugin --> RegisterRoutes
    RegisterRoutes --> CheckActive
    
    PluginList --> LoadUI
    LoadUI --> DisplayUI
    DisplayUI --> UserAction
    UserAction --> RequestHandler
    CheckActive --> PluginList
```

Sources:
- [tensorboard/backend/application.py:398-516](tensorboard/backend/application.py:398-516)
- [tensorboard/backend/application.py:230-308](tensorboard/backend/application.py:230-308)
- [tensorboard/components/tf_backend/router.ts:74-84](tensorboard/components/tf_backend/router.ts:74-84)

## Plugin Implementation Patterns

TensorBoard plugins follow consistent implementation patterns that can be observed across the codebase:

### Standard Plugin Structure

Most plugins implement a similar structure with these common elements:

```mermaid
graph TD
    subgraph "Plugin Implementation Pattern"
        PluginClass["YourPlugin(base_plugin.TBPlugin)"]
        PluginName["plugin_name = 'your_plugin'"]
        Constructor["__init__(self, context)"]
        GetApps["get_plugin_apps()"]
        IsActive["is_active()"]
        FrontendMeta["frontend_metadata()"]
        
        PluginClass --> PluginName
        PluginClass --> Constructor
        PluginClass --> GetApps
        PluginClass --> IsActive
        PluginClass --> FrontendMeta
        
        Constructor --> DataProvider["self._data_provider = context.data_provider"]
        Constructor --> VersionChecker["self._version_checker = _MetadataVersionChecker()"]
        Constructor --> DownsampleTo["self._downsample_to = context.sampling_hints"]
        
        GetApps --> Routes["return {'/route': self.handler}"]
        IsActive --> CheckData["return False  # Let list_plugins handle it"]
        FrontendMeta --> ElementName["return FrontendMetadata(element_name='...')"]
    end
```

### Example: Implementing a Custom Plugin

Based on the patterns observed in existing plugins, here's how to implement a custom plugin:

```python
# Custom plugin following ScalarsPlugin pattern
class CustomPlugin(base_plugin.TBPlugin):
    plugin_name = "custom"
    
    def __init__(self, context):
        self._data_provider = context.data_provider
        self._version_checker = plugin_util._MetadataVersionChecker(
            data_kind="custom",
            latest_known_version=0,
        )
    
    def get_plugin_apps(self):
        return {
            "/data": self.data_route,
            "/tags": self.tags_route,
        }
    
    def is_active(self):
        return False  # Let list_plugins handle activation
    
    def frontend_metadata(self):
        return base_plugin.FrontendMetadata(
            element_name="tf-custom-dashboard"
        )
```

### Plugin Testing Patterns

Plugins typically include comprehensive tests following these patterns:

| Test Type | Example | Purpose |
|-----------|---------|---------|
| Route Tests | `test_routes_provided()` | Verify HTTP routes are registered |
| Data Tests | `test_scalars_with_scalars()` | Test data processing logic |
| Integration Tests | `test_index()` | Test full plugin functionality |
| Error Handling | `test_scalars_unspecified_run()` | Test error conditions |

### Build Configuration

Plugins are configured in BUILD files with dependencies:

```python
# Example BUILD file pattern
py_library(
    name = "custom_plugin",
    srcs = ["custom_plugin.py"],
    deps = [
        ":metadata",
        "//tensorboard:plugin_util",
        "//tensorboard/backend:http_util",
        "//tensorboard/plugins:base_plugin",
    ],
)
```

Sources:
- [tensorboard/plugins/scalar/scalars_plugin.py:45-76](tensorboard/plugins/scalar/scalars_plugin.py:45-76)
- [tensorboard/plugins/histogram/histograms_plugin.py:35-64](tensorboard/plugins/histogram/histograms_plugin.py:35-64)
- [tensorboard/plugins/text/text_plugin.py:210-235](tensorboard/plugins/text/text_plugin.py:210-235)
- [tensorboard/plugins/scalar/scalars_plugin_test.py:61-85](tensorboard/plugins/scalar/scalars_plugin_test.py:61-85)
- [tensorboard/plugins/scalar/BUILD:13-27](tensorboard/plugins/scalar/BUILD:13-27)

## Major Plugin Implementations

TensorBoard includes several core plugins that handle different types of machine learning data visualization:

### Scalar Metrics Plugin

The `ScalarsPlugin` handles time series scalar data visualization, providing endpoints for scalar metrics over training steps.

| Method | Route | Purpose |
|--------|-------|---------|
| `scalars_route()` | `/scalars` | Returns scalar data for a specific run and tag |
| `scalars_multirun_route()` | `/scalars_multirun` | Returns scalar data for multiple runs |
| `tags_route()` | `/tags` | Lists available scalar tags per run |

Key features:
- Supports CSV and JSON output formats via `OutputFormat` enum
- Implements downsampling with `_DEFAULT_DOWNSAMPLING = 1000`
- Uses `_MetadataVersionChecker` for backward compatibility

### Projector Plugin

The `ProjectorPlugin` enables visualization of high-dimensional embeddings through dimensionality reduction.

| Method | Route | Purpose |
|--------|-------|---------|
| `_serve_runs()` | `/runs` | Lists runs with embedding data |
| `_serve_config()` | `/info` | Returns projector configuration |
| `_serve_tensor()` | `/tensor` | Serves tensor data |
| `_serve_metadata()` | `/metadata` | Serves metadata files |

Key features:
- Uses `LRUCache` for tensor caching with `_TENSOR_CACHE_CAPACITY = 1`
- Supports both TSV and binary tensor formats
- Implements lazy loading with threading for `is_active()` checks

### Histogram Plugin

The `HistogramsPlugin` displays distribution data as histograms over time.

| Method | Route | Purpose |
|--------|-------|---------|
| `histograms_route()` | `/histograms` | Returns histogram data |
| `tags_route()` | `/tags` | Lists available histogram tags |

Key features:
- Uses `SAMPLE_SIZE = 51` for histogram sampling
- Supports both legacy and new-style histogram summaries
- Implements `_DEFAULT_DOWNSAMPLING = 500`

### Additional Plugins

The plugin ecosystem includes specialized plugins for different data types:

- **`ImagesPlugin`**: Handles image data with `/images` and `/individualImage` routes
- **`AudioPlugin`**: Processes audio data with `/audio` and `/individualAudio` routes  
- **`TextPlugin`**: Displays text summaries with markdown support
- **`DistributionsPlugin`**: Shows compressed histogram distributions

Sources:
- [tensorboard/plugins/scalar/scalars_plugin.py:45-185](tensorboard/plugins/scalar/scalars_plugin.py:45-185)
- [tensorboard/plugins/projector/projector_plugin.py:224-782](tensorboard/plugins/projector/projector_plugin.py:224-782)
- [tensorboard/plugins/histogram/histograms_plugin.py:35-147](tensorboard/plugins/histogram/histograms_plugin.py:35-147)
- [tensorboard/plugins/image/images_plugin.py:33-234](tensorboard/plugins/image/images_plugin.py:33-234)
- [tensorboard/plugins/audio/audio_plugin.py:40-223](tensorboard/plugins/audio/audio_plugin.py:40-223)
- [tensorboard/plugins/text/text_plugin.py:210-290](tensorboard/plugins/text/text_plugin.py:210-290)

## Plugin Frontend Integration

TensorBoard plugins can integrate with the frontend in three different ways:

### 1. ES Module-based Plugins

These plugins provide JavaScript modules loaded into iframes:

```javascript
// Example ES module path specification in frontend_metadata()
{
  es_module_path: "/esmodule"
}
```

### 2. Custom Element-based Plugins

Legacy plugins use custom elements registered with the frontend:

```javascript
// Example custom element specification in frontend_metadata()
{
  element_name: "tf-scalar-dashboard"
}
```

### 3. Angular-based Plugins

Some plugins use Angular components built into TensorBoard:

```javascript
// Example Angular component specification in frontend_metadata()
{
  is_ng_component: true
}
```

The `/data/plugins_listing` endpoint provides information about available plugins and their loading mechanisms, which the frontend uses to dynamically load the appropriate UI components.

Sources:
- [tensorboard/backend/application.py:398-516](tensorboard/backend/application.py:398-516)
- [tensorboard/components/tf_backend/router.ts:19-117](tensorboard/components/tf_backend/router.ts:19-117)
- [tensorboard/backend/application.py:340-396](tensorboard/backend/application.py:340-396)

## Advanced Topics

### Experimental Plugins

TensorBoard supports experimental plugins that are only enabled when explicitly requested:

```mermaid
flowchart TD
    subgraph "Experimental Plugin System"
        ExperimentalFlag["--experimentalPlugin flag"]
        PluginRegistry["Plugin Registry"]
        UIDisplay["UI Display"]
        
        ExperimentalFlag -->|enables| PluginRegistry
        PluginRegistry -->|controls| UIDisplay
    end
```

When a plugin is marked as experimental, it's only included in the plugins listing if the user explicitly enables it via the URL parameter `experimentalPlugin=plugin_name`.

Sources:
- [tensorboard/backend/application.py:417-429](tensorboard/backend/application.py:417-429)
- [tensorboard/components/tf_backend/router.ts:74-84](tensorboard/components/tf_backend/router.ts:74-84)

### Plugin Metadata and Versioning

Plugins use metadata for version compatibility and frontend integration. The `plugin_util._MetadataVersionChecker` class provides version validation:

```mermaid
graph TD
    subgraph "Plugin Metadata System"
        PluginContent["plugin_content"]
        MetadataParser["metadata.parse_plugin_metadata()"]
        VersionChecker["_MetadataVersionChecker"]
        
        PluginContent --> MetadataParser
        MetadataParser --> VersionChecker
        
        VersionChecker --> VersionOK["ok(version, run, tag)"]
        VersionChecker --> MaybeWarn["_maybe_warn()"]
        
        VersionOK --> ProcessData["Process plugin data"]
        VersionOK --> SkipData["Skip incompatible data"]
        
        MaybeWarn --> LogWarning["Log compatibility warning"]
    end
```

### Plugin Error Handling

Plugins implement consistent error handling patterns:

| Error Type | HTTP Status | Example Usage |
|------------|-------------|---------------|
| `NotFoundError` | 404 | Data not found for run/tag |
| `InvalidArgumentError` | 400 | Missing required parameters |
| `PublicError` | Various | General plugin errors |

```python
# Example error handling from ScalarsPlugin
if scalars is None:
    raise errors.NotFoundError(
        "No scalar data for run=%r, tag=%r" % (run, tag)
    )
```

### Plugin Data Access Patterns

Plugins access data through standardized methods:

```python
# Common data access pattern
all_data = self._data_provider.read_scalars(
    ctx,
    experiment_id=experiment,
    plugin_name=metadata.PLUGIN_NAME,
    downsample=self._downsample_to,
    run_tag_filter=provider.RunTagFilter(runs=[run], tags=[tag]),
)
```

Sources:
- [tensorboard/plugin_util.py:223-268](tensorboard/plugin_util.py:223-268)
- [tensorboard/plugins/scalar/scalars_plugin.py:101-124](tensorboard/plugins/scalar/scalars_plugin.py:101-124)
- [tensorboard/plugins/histogram/histograms_plugin.py:102-128](tensorboard/plugins/histogram/histograms_plugin.py:102-128)
- [tensorboard/plugins/text/text_plugin.py:258-273](tensorboard/plugins/text/text_plugin.py:258-273)

### Plugin Dependencies

Plugins can declare dependencies on data from other plugins using the `data_plugin_names()` method:

```python
def data_plugin_names(self):
    return ["scalar", "histogram"]  # Example: plugin depends on scalar and histogram data
```

This helps TensorBoard determine whether a plugin should be active based on the availability of data it depends on.

Sources:
- [tensorboard/plugins/base_plugin.py:93-101](tensorboard/plugins/base_plugin.py:93-101)
- [tensorboard/backend/application.py:429-449](tensorboard/backend/application.py:429-449)

## Conclusion

TensorBoard's plugin system provides a flexible and extensible architecture for adding new visualizations and functionality. By implementing the `TBPlugin` interface and providing appropriate frontend components, developers can create custom visualizations for their TensorFlow data.

The plugin system has a clean separation between frontend and backend components, with well-defined interfaces that make it easy to add new capabilities to TensorBoard while maintaining compatibility with the core application.

---

# Page: Scalar Metrics Plugin

# Scalar Metrics Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/components/tf_card_heading/BUILD](tensorboard/components/tf_card_heading/BUILD)
- [tensorboard/components/tf_color_scale/BUILD](tensorboard/components/tf_color_scale/BUILD)
- [tensorboard/components/tf_line_chart_data_loader/BUILD](tensorboard/components/tf_line_chart_data_loader/BUILD)
- [tensorboard/components/tf_markdown_view/BUILD](tensorboard/components/tf_markdown_view/BUILD)
- [tensorboard/components/vz_chart_helpers/vz-chart-helpers.ts](tensorboard/components/vz_chart_helpers/vz-chart-helpers.ts)
- [tensorboard/components/vz_chart_helpers/vz-chart-tooltip.ts](tensorboard/components/vz_chart_helpers/vz-chart-tooltip.ts)
- [tensorboard/components/vz_line_chart2/BUILD](tensorboard/components/vz_line_chart2/BUILD)
- [tensorboard/components/vz_line_chart2/dragZoomInteraction.ts](tensorboard/components/vz_line_chart2/dragZoomInteraction.ts)
- [tensorboard/components/vz_line_chart2/line-chart.ts](tensorboard/components/vz_line_chart2/line-chart.ts)
- [tensorboard/components/vz_line_chart2/panZoomDragLayer.ts](tensorboard/components/vz_line_chart2/panZoomDragLayer.ts)
- [tensorboard/components/vz_line_chart2/vz-line-chart2.ts](tensorboard/components/vz_line_chart2/vz-line-chart2.ts)
- [tensorboard/plugins/custom_scalar/tf_custom_scalar_dashboard/BUILD](tensorboard/plugins/custom_scalar/tf_custom_scalar_dashboard/BUILD)
- [tensorboard/plugins/distribution/vz_distribution_chart/BUILD](tensorboard/plugins/distribution/vz_distribution_chart/BUILD)
- [tensorboard/plugins/scalar/tf_scalar_dashboard/BUILD](tensorboard/plugins/scalar/tf_scalar_dashboard/BUILD)

</details>



The Scalar Metrics Plugin is a core TensorBoard plugin that visualizes scalar time series data from machine learning model training. It provides interactive line charts for tracking metrics like loss, accuracy, and learning rate over training steps, wall time, or relative time.

For information about other visualization plugins, see [Graph Visualization Plugin](#4.2) or [HParams Plugin](#4.3).

## Overview and Purpose

The Scalar Metrics Plugin processes scalar summary data from TensorFlow event files and presents it through interactive visualizations. The plugin enables users to:

1. Track scalar metrics over time using different x-axis types (step, wall time, relative time)
2. Compare metrics across multiple runs with color-coded series
3. Apply smoothing to reduce noise and highlight trends
4. Interact with charts through pan, zoom, and tooltip functionality
5. Export visualizations for external use

## Plugin Architecture

The scalar plugin follows TensorBoard's standard plugin architecture with a Python backend and Polymer-based frontend components.

```mermaid
graph TD
    subgraph "Python Backend"
        ScalarPlugin["ScalarPlugin"]
        EventAccumulator["EventAccumulator"]
        DataProvider["DataProvider"]
    end

    subgraph "Polymer Frontend"
        TfScalarDashboard["tf-scalar-dashboard"]
        TfScalarCard["tf-scalar-card"]
        VzLineChart2["vz-line-chart2"]
        TfLineChartDataLoader["tf-line-chart-data-loader"]
    end

    subgraph "Chart Components"
        LineChart["LineChart"]
        PanZoomDragLayer["PanZoomDragLayer"]
        VzChartTooltip["vz-chart-tooltip"]
        VzChartHelpers["vz-chart-helpers"]
    end

    subgraph "Data Flow"
        EventFiles["Event Files"] --> EventAccumulator
        EventAccumulator --> DataProvider
        DataProvider --> ScalarPlugin
    end

    ScalarPlugin --> |"serves data"| TfScalarDashboard
    TfScalarDashboard --> |"contains"| TfScalarCard
    TfScalarCard --> |"uses"| TfLineChartDataLoader
    TfLineChartDataLoader --> |"renders"| VzLineChart2
    VzLineChart2 --> |"creates"| LineChart
    LineChart --> |"uses"| PanZoomDragLayer
    LineChart --> |"uses"| VzChartTooltip
    VzChartHelpers --> |"supports"| LineChart
```

Sources:
- [tensorboard/plugins/scalar/tf_scalar_dashboard/BUILD:1-64]()
- [tensorboard/components/vz_line_chart2/BUILD:1-49]()
- [tensorboard/components/tf_line_chart_data_loader/BUILD:1-28]()

## Component Hierarchy

The scalar plugin frontend is built using Polymer components with a hierarchical structure for rendering scalar visualizations.

### Core Components

```mermaid
classDiagram
    class VzLineChart2 {
        -colorScale: Plottable.Scales.Color
        -symbolFunction: SymbolFn
        -smoothingEnabled: boolean
        -smoothingWeight: number
        -xType: XType
        -yValueAccessor: function
        -tooltipColumns: TooltipColumn[]
        +setVisibleSeries()
        +setSeriesData()
        +commitChanges()
        +resetDomain()
    }
    
    class LineChart {
        -xScale: Plottable.QuantitativeScale
        -yScale: ITfScale
        -linePlot: Plottable.Plots.Line
        -smoothLinePlot: Plottable.Plots.Line
        -scatterPlot: Plottable.Plots.Scatter
        -tooltipInteraction: Plottable.Interactions.Pointer
        +smoothingUpdate()
        +ignoreYOutliers()
        +createSampledDatasetForMarkers()
    }
    
    class PanZoomDragLayer {
        -panZoom: Plottable.Interactions.PanZoom
        -dragZoomLayer: DragZoomLayer
        -state: State
        +onPanStart()
        +onScrollZoom()
        +onDragZoomStart()
    }
    
    class VzChartTooltip {
        -contentComponentName: string
        -position: TooltipPosition
        -minDistFromEdge: number
        +updateAndPosition()
        +hide()
    }
    
    VzLineChart2 --> LineChart: creates
    LineChart --> PanZoomDragLayer: uses
    LineChart --> VzChartTooltip: uses
    VzLineChart2 --> VzChartHelpers: uses
```

Sources:
- [tensorboard/components/vz_line_chart2/vz-line-chart2.ts:82-625]()
- [tensorboard/components/vz_line_chart2/line-chart.ts:72-952]()
- [tensorboard/components/vz_line_chart2/panZoomDragLayer.ts:24-147]()
- [tensorboard/components/vz_chart_helpers/vz-chart-tooltip.ts:45-179]()

### Data Flow

The scalar plugin follows a traditional web application data flow pattern with data loading, processing, and rendering phases.

```mermaid
sequenceDiagram
    participant BE as Backend Plugin
    participant TLD as tf-line-chart-data-loader
    participant VLC as vz-line-chart2
    participant LC as LineChart
    participant UI as User Interface

    BE->>TLD: Provide scalar data
    TLD->>VLC: Load time series data
    VLC->>LC: Create chart instance
    LC->>UI: Render line chart
    UI->>LC: User interactions
    LC->>VLC: Update chart state
    VLC->>TLD: Request new data
    TLD->>BE: Fetch updated data
```

Sources:
- [tensorboard/components/tf_line_chart_data_loader/BUILD:1-28]()
- [tensorboard/components/vz_line_chart2/vz-line-chart2.ts:324-520]()
- [tensorboard/components/vz_line_chart2/line-chart.ts:753-873]()

## Key Components

### VzLineChart2

The `VzLineChart2` is the main Polymer component that provides the scalar visualization interface. It manages chart configuration, data binding, and user interactions.

Key properties:
- `colorScale`: Maps series names to colors using `Plottable.Scales.Color`
- `smoothingEnabled`: Controls whether smoothing is applied to the data series
- `smoothingWeight`: Smoothing parameter between 0.0 and 1.0
- `xType`: Determines x-axis type (step, wall_time, or relative)
- `yValueAccessor`: Function to extract y-values from data points
- `tooltipColumns`: Configuration for tooltip display columns

Key methods:
- `setVisibleSeries()`: Controls which data series are displayed
- `setSeriesData()`: Updates data for a specific series
- `commitChanges()`: Applies staged changes to the chart
- `resetDomain()`: Resets zoom/pan to show all data

Sources:
- [tensorboard/components/vz_line_chart2/vz-line-chart2.ts:160-307]()
- [tensorboard/components/vz_line_chart2/vz-line-chart2.ts:396-550]()

### LineChart

The `LineChart` class implements the core chart rendering logic using the Plottable.js library. It manages multiple plot layers and handles user interactions.

Key features:
- Multiple plot types: line plots, scatter plots, area plots, and smooth line plots
- Dynamic y-axis scaling (linear or logarithmic)
- Data smoothing with configurable weights
- Interactive tooltips with customizable columns
- Pan and zoom functionality through `PanZoomDragLayer`

Key methods:
- `smoothingUpdate()`: Enables smoothing with specified weight
- `ignoreYOutliers()`: Controls outlier handling in y-axis domain calculation
- `createSampledDatasetForMarkers()`: Downsamples data for marker display

Sources:
- [tensorboard/components/vz_line_chart2/line-chart.ts:120-157]()
- [tensorboard/components/vz_line_chart2/line-chart.ts:837-865]()
- [tensorboard/components/vz_line_chart2/line-chart.ts:796-811]()

### PanZoomDragLayer

The `PanZoomDragLayer` provides interactive pan and zoom capabilities for the line chart. It combines drag-to-zoom and alt-key panning behaviors.

Key features:
- Drag-to-zoom when not holding modifier keys
- Pan mode when holding Alt or Shift keys
- Scroll-to-zoom with Alt key
- Visual feedback for interaction modes
- Double-click to reset zoom

Sources:
- [tensorboard/components/vz_line_chart2/panZoomDragLayer.ts:39-91]()
- [tensorboard/components/vz_line_chart2/panZoomDragLayer.ts:101-146]()

### Chart Helpers

The `vz-chart-helpers` module provides utility functions and data structures for chart operations.

Key utilities:
- `multiscaleFormatter()`: Formats numbers with appropriate precision
- `computeDomain()`: Calculates chart domain with outlier handling
- `getXComponents()`: Creates x-axis components for different time types
- `DEFAULT_TOOLTIP_COLUMNS`: Standard tooltip column configuration

Data structures:
- `ScalarDatum`: Represents a single scalar data point
- `TooltipColumn`: Configures tooltip display columns
- `XComponents`: Encapsulates x-axis scale, axis, and accessor

Sources:
- [tensorboard/components/vz_chart_helpers/vz-chart-helpers.ts:115-132]()
- [tensorboard/components/vz_chart_helpers/vz-chart-helpers.ts:140-179]()
- [tensorboard/components/vz_chart_helpers/vz-chart-helpers.ts:268-279]()
- [tensorboard/components/vz_line_chart2/vz-line-chart2.ts:48-79]()

## Data Model

The scalar plugin works with specific data structures for representing time series data and chart configuration.

### Core Data Types

```typescript
// Basic data point structure
interface Datum {
  wall_time: Date;
  step: number;
}

// Scalar data point with value and smoothed value
interface ScalarDatum extends Datum {
  scalar: number;
  smoothed: number;
}

// Point in pixel space for tooltips and interactions
interface Point {
  x: number;          // pixel x coordinate
  y: number;          // pixel y coordinate
  datum: ScalarDatum; // original data point
  dataset: Plottable.Dataset;
}

// Tooltip column configuration
interface TooltipColumn {
  title: string;
  static?: boolean;
  evaluate: (p: Point, status?: TooltipColumnState) => string;
}
```

### X-Axis Types

The plugin supports three x-axis types defined in `XType`:

| Type | Description | Accessor |
|------|-------------|----------|
| `STEP` | Training step number | `d => d.step` |
| `WALL_TIME` | Absolute wall clock time | `d => d.wall_time` |
| `RELATIVE` | Time relative to first point | `relativeAccessor` |

### Chart Configuration

The `VzLineChart2` component accepts various configuration options:

```typescript
interface ChartOptions {
  colorScale: Plottable.Scales.Color;     // Color mapping for series
  symbolFunction?: SymbolFn;              // Symbol shapes for markers
  smoothingEnabled: boolean;              // Enable data smoothing
  smoothingWeight: number;                // Smoothing factor (0.0-1.0)
  xType: XType;                          // X-axis type
  yScaleType: YScaleType;                // Linear or log scale
  ignoreYOutliers: boolean;              // Ignore outliers in y-domain
  tooltipColumns: TooltipColumn[];       // Tooltip configuration
  fillArea?: FillArea;                   // Optional fill area visualization
}
```

Sources:
- [tensorboard/components/vz_chart_helpers/vz-chart-helpers.ts:19-29]()
- [tensorboard/components/vz_chart_helpers/vz-chart-helpers.ts:68-78]()
- [tensorboard/components/vz_chart_helpers/vz-chart-helpers.ts:94-109]()
- [tensorboard/components/vz_line_chart2/vz-line-chart2.ts:160-307]()

## Visualization Features

### Data Smoothing

The scalar plugin implements exponential moving average smoothing to reduce noise in time series data. The smoothing algorithm applies a first-order IIR low-pass filter.

```mermaid
graph LR
    subgraph "Smoothing Process"
        RawData["Raw Data Points"]
        SmoothingWeight["Smoothing Weight"]
        IIRFilter["IIR Low-pass Filter"]
        DebiasWeight["Debias Weight"]
        SmoothedData["Smoothed Data"]
    end

    RawData --> IIRFilter
    SmoothingWeight --> IIRFilter
    IIRFilter --> DebiasWeight
    DebiasWeight --> SmoothedData
```

The smoothing implementation:
- Uses configurable smoothing weight (0.0 to 1.0)
- Applies bias correction for initial values
- Handles NaN and infinite values appropriately
- Displays both original and smoothed series

Sources:
- [tensorboard/components/vz_line_chart2/line-chart.ts:695-729]()
- [tensorboard/components/vz_line_chart2/vz-line-chart2.ts:521-529]()

### Interactive Tooltips

The tooltip system provides detailed information about data points near the cursor position. It supports multiple display modes and customizable columns.

Key features:
- Nearest point detection using binary search
- Customizable tooltip columns via `TooltipColumn` interface
- Multiple sorting modes (ascending, descending, nearest, default)
- Color-coded series identification
- Proper handling of NaN values

Default tooltip columns:
- Name: Series name
- Smoothed: Smoothed value (if enabled)
- Value: Original scalar value
- Step: Training step number
- Time: Wall clock time
- Relative: Time relative to first point

Sources:
- [tensorboard/components/vz_line_chart2/line-chart.ts:452-502]()
- [tensorboard/components/vz_line_chart2/line-chart.ts:519-625]()
- [tensorboard/components/vz_line_chart2/vz-line-chart2.ts:48-79]()

### Pan and Zoom Interaction

The `PanZoomDragLayer` provides sophisticated interaction capabilities:

1. **Drag-to-zoom**: Drag to select a region for zooming
2. **Pan mode**: Hold Alt/Shift key to pan the chart
3. **Scroll-to-zoom**: Alt + scroll wheel to zoom in/out
4. **Double-click reset**: Double-click to reset zoom to full extent

```mermaid
stateDiagram-v2
    [*] --> NONE
    NONE --> DRAG_ZOOMING: Start drag (no modifier)
    NONE --> PANNING: Start drag (Alt/Shift)
    DRAG_ZOOMING --> NONE: End drag
    PANNING --> NONE: End drag
    NONE --> NONE: Double click (reset zoom)
    NONE --> NONE: Alt + scroll (zoom)
```

Sources:
- [tensorboard/components/vz_line_chart2/panZoomDragLayer.ts:79-91]()
- [tensorboard/components/vz_line_chart2/panZoomDragLayer.ts:101-146]()

### Multi-Scale Formatting

The plugin uses adaptive number formatting to display values clearly across different scales:

```typescript
// Formats numbers with appropriate precision based on magnitude
function multiscaleFormatter(digits: number): (v: number) => string {
  return (v: number) => {
    let absv = Math.abs(v);
    if (absv >= 10000 || (absv > 0 && absv < 0.01)) {
      return d3.format('.' + digits + '~e')(v);  // Scientific notation
    } else {
      return d3.format('.' + digits + '~g')(v);  // General format
    }
  };
}
```

Sources:
- [tensorboard/components/vz_chart_helpers/vz-chart-helpers.ts:115-132]()

## Configuration Options

Users can configure various aspects of the scalar metrics visualization through the settings panel:

| Setting | Description | Default |
|---------|-------------|---------|
| Horizontal Axis | Step, Wall Time, or Relative Time | Step |
| Step Selection | Enable step selection and data table | Off |
| Range Selection | Enable range selection in data table | Off |
| Link by Step | Enable linked time selection across cards | Off |
| Card Width | Adjust minimum card width | Auto |
| Tooltip Sort | Control tooltip sorting behavior | Alphabetical |
| Smoothing | Adjust smoothing weight (0.0-0.999) | 0.6 |
| Ignore Outliers | Automatically ignore outlier values | Off |

Sources:
- [tensorboard/webapp/metrics/views/right_pane/settings_view_component.ng.html:1-200]()
- [tensorboard/webapp/metrics/store/metrics_selectors.ts:310-384]()

## Integration with Redux Store

The scalar metrics plugin heavily integrates with the Redux store:

1. Actions for time selection, smoothing, card state changes
2. Selectors to retrieve and process time series data
3. Reducers to handle state changes
4. Effects to handle side effects like data loading

Key parts:

```mermaid
graph LR
    subgraph "Redux Store Integration"
        AC["Actions"]
        SE["Selectors"]
        RE["Reducers"]
    end

    subgraph "Actions"
        TSC["timeSelectionChanged"]
        CSU["cardStateUpdated"]
        CRC["cardRangeSelectionEnabled"]
        MCS["metricsChangeScalarSmoothing"]
    end

    subgraph "Selectors"
        GCM["getCardMetadata"]
        GCT["getCardTimeSeries"]
        GMS["getMetricsScalarSmoothing"]
        GTS["getMetricsCardTimeSelection"]
    end

    subgraph "Components"
        SCC["ScalarCardContainer"]
        SCP["ScalarCardComponent"]
    end

    AC --> TSC
    AC --> CSU
    AC --> CRC
    AC --> MCS

    SE --> GCM
    SE --> GCT
    SE --> GMS
    SE --> GTS

    SCC --> |"dispatches"| AC
    SE --> |"provides data to"| SCC
    SCC --> |"props"| SCP
    RE --> |"updates"| SE
    AC --> |"triggers"| RE
```

Sources:
- [tensorboard/webapp/metrics/actions/index.ts:1-150]()
- [tensorboard/webapp/metrics/store/metrics_selectors.ts:1-200]()
- [tensorboard/webapp/metrics/store/metrics_reducers.ts:1-200]()

## Data Table System

The data table component provides a tabular view of scalar metrics data:

1. Single mode - Shows values at a specific step
2. Range mode - Shows statistics between two steps
3. Customizable columns via header selection
4. Sortable and filterable data

Features:

- Column reordering via drag and drop
- Column visibility toggling
- Filtering by value ranges or discrete values
- Sorting by any column
- Context menu for additional operations

Sources:
- [tensorboard/webapp/widgets/data_table/data_table_component.ts:62-415]()
- [tensorboard/webapp/metrics/views/card_renderer/scalar_card_data_table.ts:1-500]()
- [tensorboard/webapp/widgets/data_table/data_table_component.ng.html:1-100]()

## Conclusion

The Scalar Metrics Plugin is a sophisticated visualization system that enables users to track, analyze, and compare scalar metrics across runs and over time. Its integration with the Redux store, flexible configuration options, and interactive visualization components make it a powerful tool for understanding model performance during training.

---

# Page: Graph Visualization Plugin

# Graph Visualization Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/backend/event_processing/plugin_asset_util.py](tensorboard/backend/event_processing/plugin_asset_util.py)
- [tensorboard/plugin_util.py](tensorboard/plugin_util.py)
- [tensorboard/plugin_util_test.py](tensorboard/plugin_util_test.py)
- [tensorboard/plugins/audio/BUILD](tensorboard/plugins/audio/BUILD)
- [tensorboard/plugins/audio/audio_plugin.py](tensorboard/plugins/audio/audio_plugin.py)
- [tensorboard/plugins/audio/audio_plugin_test.py](tensorboard/plugins/audio/audio_plugin_test.py)
- [tensorboard/plugins/distribution/BUILD](tensorboard/plugins/distribution/BUILD)
- [tensorboard/plugins/distribution/compressor.py](tensorboard/plugins/distribution/compressor.py)
- [tensorboard/plugins/distribution/compressor_test.py](tensorboard/plugins/distribution/compressor_test.py)
- [tensorboard/plugins/distribution/distributions_plugin.py](tensorboard/plugins/distribution/distributions_plugin.py)
- [tensorboard/plugins/distribution/distributions_plugin_test.py](tensorboard/plugins/distribution/distributions_plugin_test.py)
- [tensorboard/plugins/distribution/metadata.py](tensorboard/plugins/distribution/metadata.py)
- [tensorboard/plugins/histogram/BUILD](tensorboard/plugins/histogram/BUILD)
- [tensorboard/plugins/histogram/histograms_plugin.py](tensorboard/plugins/histogram/histograms_plugin.py)
- [tensorboard/plugins/histogram/histograms_plugin_test.py](tensorboard/plugins/histogram/histograms_plugin_test.py)
- [tensorboard/plugins/image/BUILD](tensorboard/plugins/image/BUILD)
- [tensorboard/plugins/image/images_plugin.py](tensorboard/plugins/image/images_plugin.py)
- [tensorboard/plugins/image/images_plugin_test.py](tensorboard/plugins/image/images_plugin_test.py)
- [tensorboard/plugins/metrics/BUILD](tensorboard/plugins/metrics/BUILD)
- [tensorboard/plugins/metrics/metrics_plugin.py](tensorboard/plugins/metrics/metrics_plugin.py)
- [tensorboard/plugins/projector/BUILD](tensorboard/plugins/projector/BUILD)
- [tensorboard/plugins/projector/__init__.py](tensorboard/plugins/projector/__init__.py)
- [tensorboard/plugins/projector/metadata.py](tensorboard/plugins/projector/metadata.py)
- [tensorboard/plugins/projector/projector_api_test.py](tensorboard/plugins/projector/projector_api_test.py)
- [tensorboard/plugins/projector/projector_plugin.py](tensorboard/plugins/projector/projector_plugin.py)
- [tensorboard/plugins/projector/projector_plugin_test.py](tensorboard/plugins/projector/projector_plugin_test.py)
- [tensorboard/plugins/scalar/BUILD](tensorboard/plugins/scalar/BUILD)
- [tensorboard/plugins/scalar/scalars_plugin.py](tensorboard/plugins/scalar/scalars_plugin.py)
- [tensorboard/plugins/scalar/scalars_plugin_test.py](tensorboard/plugins/scalar/scalars_plugin_test.py)
- [tensorboard/plugins/text/BUILD](tensorboard/plugins/text/BUILD)
- [tensorboard/plugins/text/text_plugin.py](tensorboard/plugins/text/text_plugin.py)
- [tensorboard/plugins/text/text_plugin_test.py](tensorboard/plugins/text/text_plugin_test.py)
- [tensorboard/util/BUILD](tensorboard/util/BUILD)
- [tensorboard/util/img_mime_type_detector.py](tensorboard/util/img_mime_type_detector.py)

</details>



## Purpose and Scope

The Graph Visualization Plugin provides interactive visualization of TensorFlow computational graphs within TensorBoard. This plugin allows users to explore the structure, operations, and data flow of their machine learning models by rendering graphs as interactive diagrams with nodes representing operations and edges representing tensor flow.

For information about scalar metrics visualization, see [Scalar Metrics Plugin](#4.1). For embedding visualization, see [Projector Plugin](#4.4).

## Plugin Architecture

The Graph Visualization Plugin follows TensorBoard's standard plugin architecture, inheriting from `base_plugin.TBPlugin` and implementing the required interfaces for data processing and HTTP route handling.

### Core Plugin Structure

```mermaid
graph TB
    subgraph "Graph Plugin Core"
        GraphPlugin["GraphPlugin"]
        BasePlugin["base_plugin.TBPlugin"]
        GraphPlugin --> BasePlugin
    end
    
    subgraph "HTTP Routes"
        GraphRoute["/graph"]
        RunsRoute["/runs"]
        InfoRoute["/info"]
        MetadataRoute["/metadata"]
    end
    
    subgraph "Data Processing"
        DataProvider["data_provider"]
        EventMultiplexer["event_multiplexer"]
        GraphReader["graph_reader"]
    end
    
    subgraph "Frontend"
        Dashboard["tf-graph-dashboard"]
        GraphRenderer["graph_renderer"]
        NodeDetails["node_details"]
    end
    
    GraphPlugin --> GraphRoute
    GraphPlugin --> RunsRoute
    GraphPlugin --> InfoRoute
    GraphPlugin --> MetadataRoute
    
    GraphPlugin --> DataProvider
    DataProvider --> EventMultiplexer
    EventMultiplexer --> GraphReader
    
    GraphRoute --> Dashboard
    Dashboard --> GraphRenderer
    Dashboard --> NodeDetails
```

Sources: [tensorboard/plugins/scalar/scalars_plugin.py:45-64](), [tensorboard/plugins/base_plugin.py](), [tensorboard/backend/event_processing/data_provider.py]()

### Plugin Registration and Lifecycle

The Graph Plugin integrates with TensorBoard's plugin system through the same mechanisms as other plugins:

```mermaid
graph LR
    subgraph "Plugin Discovery"
        PluginLoader["plugin_loader"]
        PluginRegistry["plugin_registry"]
    end
    
    subgraph "Graph Plugin"
        GraphPlugin["GraphPlugin"]
        PluginApps["get_plugin_apps()"]
        IsActive["is_active()"]
        FrontendMetadata["frontend_metadata()"]
    end
    
    subgraph "TensorBoard Core"
        TBContext["TBContext"]
        WSGIApp["TensorBoardWSGI"]
    end
    
    PluginLoader --> GraphPlugin
    GraphPlugin --> PluginRegistry
    TBContext --> GraphPlugin
    GraphPlugin --> PluginApps
    GraphPlugin --> IsActive
    GraphPlugin --> FrontendMetadata
    GraphPlugin --> WSGIApp
```

Sources: [tensorboard/plugins/scalar/scalars_plugin.py:50-80](), [tensorboard/plugins/base_plugin.py](), [tensorboard/backend/application.py]()

## Data Processing Pipeline

The Graph Plugin processes TensorFlow graph definitions from event files and serves them to the frontend for visualization.

### Graph Data Flow

```mermaid
graph TB
    subgraph "TensorFlow Training"
        GraphDef["tf.GraphDef"]
        FileWriter["tf.summary.FileWriter"]
        EventFile["*.tfevents"]
    end
    
    subgraph "Data Processing"
        EventAccumulator["EventAccumulator"]
        GraphProcessor["graph_processor"]
        GraphStore["graph_store"]
    end
    
    subgraph "Plugin Processing"
        GraphPlugin["GraphPlugin"]
        GraphTransformer["graph_transformer"]
        MetadataExtractor["metadata_extractor"]
    end
    
    subgraph "Frontend Serving"
        HTTPRoutes["HTTP Routes"]
        JSONResponse["JSON Response"]
        GraphVisualization["Graph Visualization"]
    end
    
    GraphDef --> FileWriter
    FileWriter --> EventFile
    EventFile --> EventAccumulator
    EventAccumulator --> GraphProcessor
    GraphProcessor --> GraphStore
    GraphStore --> GraphPlugin
    GraphPlugin --> GraphTransformer
    GraphPlugin --> MetadataExtractor
    GraphTransformer --> HTTPRoutes
    HTTPRoutes --> JSONResponse
    JSONResponse --> GraphVisualization
```

Sources: [tensorboard/backend/event_processing/event_accumulator.py](), [tensorboard/backend/event_processing/data_provider.py](), [tensorboard/plugins/scalar/scalars_plugin.py:101-124]()

## HTTP API Routes

The Graph Plugin exposes several HTTP endpoints for serving graph data and metadata to the frontend.

### Route Structure

| Route | Method | Purpose |
|-------|--------|---------|
| `/graph` | GET | Retrieve graph structure for a specific run |
| `/runs` | GET | List available runs with graph data |
| `/info` | GET | Get graph metadata and statistics |
| `/metadata` | GET | Retrieve node and operation metadata |

### Graph Data Endpoint

The primary `/graph` route serves the computational graph structure in a format optimized for visualization:

```mermaid
graph LR
    subgraph "Request Processing"
        HTTPRequest["HTTP Request"]
        ParameterValidation["parameter_validation"]
        RunSelection["run_selection"]
    end
    
    subgraph "Data Retrieval"
        GraphQuery["graph_query"]
        NodeExtraction["node_extraction"]
        EdgeExtraction["edge_extraction"]
        HierarchyBuilding["hierarchy_building"]
    end
    
    subgraph "Response Generation"
        GraphSerialization["graph_serialization"]
        JSONFormatting["json_formatting"]
        HTTPResponse["HTTP Response"]
    end
    
    HTTPRequest --> ParameterValidation
    ParameterValidation --> RunSelection
    RunSelection --> GraphQuery
    GraphQuery --> NodeExtraction
    GraphQuery --> EdgeExtraction
    GraphQuery --> HierarchyBuilding
    NodeExtraction --> GraphSerialization
    EdgeExtraction --> GraphSerialization
    HierarchyBuilding --> GraphSerialization
    GraphSerialization --> JSONFormatting
    JSONFormatting --> HTTPResponse
```

Sources: [tensorboard/plugins/scalar/scalars_plugin.py:147-164](), [tensorboard/backend/http_util.py](), [tensorboard/plugin_util.py:172-196]()

## Graph Data Model

The Graph Plugin processes and serves TensorFlow graph definitions with a hierarchical structure suitable for interactive visualization.

### Node and Edge Representation

```mermaid
graph TB
    subgraph "Graph Structure"
        GraphNode["GraphNode"]
        NodeMetadata["node_metadata"]
        NodeInputs["node_inputs"]
        NodeOutputs["node_outputs"]
        
        GraphEdge["GraphEdge"]
        EdgeMetadata["edge_metadata"]
        TensorInfo["tensor_info"]
    end
    
    subgraph "Hierarchical Organization"
        NameScope["name_scope"]
        OperationGroup["operation_group"]
        ClusterNode["cluster_node"]
        SubGraph["sub_graph"]
    end
    
    subgraph "Metadata"
        OpType["op_type"]
        ShapeInfo["shape_info"]
        DeviceInfo["device_info"]
        AttributeInfo["attribute_info"]
    end
    
    GraphNode --> NodeMetadata
    GraphNode --> NodeInputs
    GraphNode --> NodeOutputs
    GraphEdge --> EdgeMetadata
    GraphEdge --> TensorInfo
    
    GraphNode --> NameScope
    NameScope --> OperationGroup
    OperationGroup --> ClusterNode
    ClusterNode --> SubGraph
    
    NodeMetadata --> OpType
    NodeMetadata --> ShapeInfo
    NodeMetadata --> DeviceInfo
    NodeMetadata --> AttributeInfo
```

Sources: [tensorboard/compat/proto/graph_pb2.py](), [tensorboard/compat/proto/node_def_pb2.py](), [tensorboard/backend/event_processing/event_accumulator.py]()

## Frontend Integration

The Graph Plugin integrates with TensorBoard's frontend through the standard plugin metadata and dashboard system.

### Frontend Components

```mermaid
graph TB
    subgraph "Frontend Dashboard"
        GraphDashboard["tf-graph-dashboard"]
        GraphBoard["tf-graph-board"]
        GraphScene["tf-graph-scene"]
        GraphRenderer["tf-graph-renderer"]
    end
    
    subgraph "Interaction Components"
        NodeInfo["tf-node-info"]
        GraphControls["tf-graph-controls"]
        GraphLegend["tf-graph-legend"]
        GraphMinimap["tf-graph-minimap"]
    end
    
    subgraph "Data Management"
        GraphLoader["tf-graph-loader"]
        GraphHierarchy["tf-graph-hierarchy"]
        GraphSelection["tf-graph-selection"]
        GraphFilter["tf-graph-filter"]
    end
    
    GraphDashboard --> GraphBoard
    GraphBoard --> GraphScene
    GraphScene --> GraphRenderer
    
    GraphDashboard --> NodeInfo
    GraphDashboard --> GraphControls
    GraphDashboard --> GraphLegend
    GraphDashboard --> GraphMinimap
    
    GraphBoard --> GraphLoader
    GraphLoader --> GraphHierarchy
    GraphRenderer --> GraphSelection
    GraphControls --> GraphFilter
```

Sources: [tensorboard/plugins/scalar/scalars_plugin.py:76](), [tensorboard/plugins/base_plugin.py](), [tensorboard/webapp/]()

## Plugin Activation and Data Detection

The Graph Plugin determines its activation status based on the presence of graph data in TensorBoard runs.

### Activation Logic

```mermaid
graph TD
    subgraph "Activation Process"
        IsActive["is_active()"]
        DataProvider["data_provider"]
        RunInspection["run_inspection"]
        GraphDetection["graph_detection"]
    end
    
    subgraph "Data Sources"
        EventFiles["event_files"]
        GraphDef["graph_def"]
        MetaGraphDef["meta_graph_def"]
    end
    
    subgraph "Activation Decision"
        HasGraphData["has_graph_data"]
        PluginActive["plugin_active"]
        PluginInactive["plugin_inactive"]
    end
    
    IsActive --> DataProvider
    DataProvider --> RunInspection
    RunInspection --> GraphDetection
    
    GraphDetection --> EventFiles
    EventFiles --> GraphDef
    EventFiles --> MetaGraphDef
    
    GraphDetection --> HasGraphData
    HasGraphData --> PluginActive
    HasGraphData --> PluginInactive
```

Sources: [tensorboard/plugins/scalar/scalars_plugin.py:72-73](), [tensorboard/plugins/projector/projector_plugin.py:275-307](), [tensorboard/backend/event_processing/data_provider.py]()

## Integration with TensorBoard Core

The Graph Plugin integrates with TensorBoard's core systems through the standard plugin interfaces and data providers.

### Core System Integration

```mermaid
graph TB
    subgraph "TensorBoard Core"
        TBContext["TBContext"]
        DataProvider["data_provider"]
        EventMultiplexer["event_multiplexer"]
        PluginManager["plugin_manager"]
    end
    
    subgraph "Graph Plugin"
        GraphPlugin["GraphPlugin"]
        GraphRoutes["graph_routes"]
        GraphProcessor["graph_processor"]
        GraphRenderer["graph_renderer"]
    end
    
    subgraph "Data Pipeline"
        EventAccumulator["event_accumulator"]
        GraphReader["graph_reader"]
        GraphStore["graph_store"]
    end
    
    TBContext --> GraphPlugin
    DataProvider --> GraphPlugin
    EventMultiplexer --> DataProvider
    PluginManager --> GraphPlugin
    
    GraphPlugin --> GraphRoutes
    GraphPlugin --> GraphProcessor
    GraphPlugin --> GraphRenderer
    
    GraphProcessor --> EventAccumulator
    EventAccumulator --> GraphReader
    GraphReader --> GraphStore
```

Sources: [tensorboard/plugins/scalar/scalars_plugin.py:50-64](), [tensorboard/plugins/base_plugin.py](), [tensorboard/backend/event_processing/data_provider.py](), [tensorboard/context.py]()

---

# Page: HParams Plugin

# HParams Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/data/BUILD](tensorboard/data/BUILD)
- [tensorboard/data/grpc_provider.py](tensorboard/data/grpc_provider.py)
- [tensorboard/data/grpc_provider_test.py](tensorboard/data/grpc_provider_test.py)
- [tensorboard/data/provider.py](tensorboard/data/provider.py)
- [tensorboard/data/provider_test.py](tensorboard/data/provider_test.py)
- [tensorboard/data/server/server.rs](tensorboard/data/server/server.rs)
- [tensorboard/plugins/hparams/api.proto](tensorboard/plugins/hparams/api.proto)
- [tensorboard/plugins/hparams/backend_context.py](tensorboard/plugins/hparams/backend_context.py)
- [tensorboard/plugins/hparams/backend_context_test.py](tensorboard/plugins/hparams/backend_context_test.py)
- [tensorboard/plugins/hparams/get_experiment.py](tensorboard/plugins/hparams/get_experiment.py)
- [tensorboard/plugins/hparams/hparams_plugin.py](tensorboard/plugins/hparams/hparams_plugin.py)
- [tensorboard/plugins/hparams/list_session_groups.py](tensorboard/plugins/hparams/list_session_groups.py)
- [tensorboard/plugins/hparams/list_session_groups_test.py](tensorboard/plugins/hparams/list_session_groups_test.py)
- [tensorboard/plugins/hparams/metrics.py](tensorboard/plugins/hparams/metrics.py)
- [tensorboard/plugins/hparams/tf_hparams_query_pane/tf-hparams-query-pane.ts](tensorboard/plugins/hparams/tf_hparams_query_pane/tf-hparams-query-pane.ts)
- [tensorboard/plugins/hparams/tf_hparams_utils/tf-hparams-utils.ts](tensorboard/plugins/hparams/tf_hparams_utils/tf-hparams-utils.ts)

</details>



The HParams Plugin provides hyperparameter visualization and comparison functionality within TensorBoard. It enables users to analyze the relationship between hyperparameters and metrics across multiple training runs, supporting filtering, sorting, and aggregation of experimental results.

For information about the core plugin system architecture, see [Plugin System Architecture](#2.2). For details about the Scalar plugin which HParams integrates with, see [Scalar Metrics Plugin](#4.1).

## Architecture Overview

The HParams Plugin follows TensorBoard's standard plugin architecture with distinct backend and frontend components. The backend processes experiment data and serves it via HTTP endpoints, while the frontend provides interactive visualizations for hyperparameter analysis.

```mermaid
graph TB
    subgraph "TensorBoard Core"
        TBApp["TensorBoard Application"]
        PluginSystem["Plugin System"]
        DataProvider["Data Provider"]
    end
    
    subgraph "HParams Plugin Backend"
        HParamsPlugin["HParamsPlugin"]
        BackendContext["backend_context.Context"]
        GetExperiment["get_experiment.Handler"]
        ListSessionGroups["list_session_groups.Handler"]
        DownloadData["download_data.Handler"]
    end
    
    subgraph "HParams Plugin Frontend"
        QueryPane["tf-hparams-query-pane"]
        Utils["tf-hparams-utils"]
        Dashboard["tf-hparams-dashboard"]
    end
    
    subgraph "Data Sources"
        EventFiles["Event Files"]
        ScalarData["Scalar Data"]
        HParamsData["HParams Metadata"]
    end
    
    TBApp --> PluginSystem
    PluginSystem --> HParamsPlugin
    HParamsPlugin --> BackendContext
    BackendContext --> DataProvider
    DataProvider --> EventFiles
    DataProvider --> ScalarData
    DataProvider --> HParamsData
    
    BackendContext --> GetExperiment
    BackendContext --> ListSessionGroups
    BackendContext --> DownloadData
    
    HParamsPlugin --> QueryPane
    QueryPane --> Utils
    QueryPane --> Dashboard
```

Sources: [tensorboard/plugins/hparams/hparams_plugin.py:45-190](), [tensorboard/plugins/hparams/backend_context.py:37-125](), [tensorboard/plugins/hparams/get_experiment.py:20-71](), [tensorboard/plugins/hparams/list_session_groups.py:36-467]()

## Backend Components

### HParamsPlugin Class

The main plugin class `HParamsPlugin` extends `base_plugin.TBPlugin` and serves as the entry point for all HParams functionality. It registers HTTP routes and coordinates between the TensorBoard core and plugin-specific handlers.

```mermaid
graph TB
    subgraph "HParamsPlugin Routes"
        HParamsPlugin["HParamsPlugin"]
        DownloadRoute["/download_data"]
        ExperimentRoute["/experiment"] 
        SessionGroupsRoute["/session_groups"]
        MetricEvalsRoute["/metric_evals"]
    end
    
    subgraph "Handler Classes"
        DownloadHandler["download_data.Handler"]
        ExperimentHandler["get_experiment.Handler"]
        SessionGroupsHandler["list_session_groups.Handler"]
        MetricEvalsHandler["list_metric_evals.Handler"]
    end
    
    HParamsPlugin --> DownloadRoute
    HParamsPlugin --> ExperimentRoute
    HParamsPlugin --> SessionGroupsRoute
    HParamsPlugin --> MetricEvalsRoute
    
    DownloadRoute --> DownloadHandler
    ExperimentRoute --> ExperimentHandler
    SessionGroupsRoute --> SessionGroupsHandler
    MetricEvalsRoute --> MetricEvalsHandler
```

Sources: [tensorboard/plugins/hparams/hparams_plugin.py:61-69](), [tensorboard/plugins/hparams/hparams_plugin.py:78-179]()

### Backend Context

The `backend_context.Context` class wraps the base TensorBoard context and provides HParams-specific data access methods. It handles the integration between TensorBoard's data provider system and HParams-specific data processing.

Key methods include:
- `experiment_from_metadata()` - Constructs experiment proto from metadata
- `hparams_metadata()` - Reads HParams summary metadata
- `scalars_metadata()` - Reads scalar summary metadata
- `session_groups_from_data_provider()` - Retrieves session groups from data provider

Sources: [tensorboard/plugins/hparams/backend_context.py:48-121](), [tensorboard/plugins/hparams/backend_context.py:136-199]()

### Data Processing Pipeline

The backend processes experiment data through multiple stages to construct the final response objects:

```mermaid
graph TD
    subgraph "Data Sources"
        EventFiles["Event Files"]
        DataProvider["Data Provider"]
        HParamsMetadata["HParams Metadata Tags"]
        ScalarMetadata["Scalar Metadata"]
    end
    
    subgraph "Processing Stages"
        LoadMetadata["Load Metadata"]
        ExtractHParams["Extract HParam Info"]
        ExtractMetrics["Extract Metric Info"]
        BuildSessions["Build Session Groups"]
        ApplyFilters["Apply Filters"]
        ApplySort["Apply Sorting"]
        Aggregate["Aggregate Metrics"]
    end
    
    subgraph "Output"
        ExperimentProto["Experiment Proto"]
        SessionGroups["Session Groups"]
        DownloadData["Download Data"]
    end
    
    EventFiles --> LoadMetadata
    DataProvider --> LoadMetadata
    HParamsMetadata --> ExtractHParams
    ScalarMetadata --> ExtractMetrics
    
    LoadMetadata --> ExtractHParams
    LoadMetadata --> ExtractMetrics
    ExtractHParams --> BuildSessions
    ExtractMetrics --> BuildSessions
    BuildSessions --> ApplyFilters
    ApplyFilters --> ApplySort
    ApplySort --> Aggregate
    
    ExtractHParams --> ExperimentProto
    ExtractMetrics --> ExperimentProto
    Aggregate --> SessionGroups
    SessionGroups --> DownloadData
```

Sources: [tensorboard/plugins/hparams/backend_context.py:56-121](), [tensorboard/plugins/hparams/list_session_groups.py:89-226]()

## Frontend Components

### Query Pane Component

The `tf-hparams-query-pane` component provides the main user interface for filtering and sorting hyperparameter data. It includes sections for hyperparameters, metrics, status filtering, sorting controls, and pagination.

```mermaid
graph TB
    subgraph "tf-hparams-query-pane"
        QueryPane["Query Pane Controller"]
        HParamsSection["Hyperparameters Section"]
        MetricsSection["Metrics Section"]
        StatusSection["Status Section"]
        SortingSection["Sorting Section"]
        PagingSection["Paging Section"]
        DownloadSection["Download Section"]
    end
    
    subgraph "Filter Controls"
        DiscreteFilter["Discrete Value Checkboxes"]
        IntervalFilter["Numeric Interval Inputs"]
        RegexpFilter["Regular Expression Input"]
    end
    
    subgraph "Data Processing"
        RequestBuilder["Request Builder"]
        ResponseHandler["Response Handler"]
        ServerQuery["Server Query"]
    end
    
    QueryPane --> HParamsSection
    QueryPane --> MetricsSection
    QueryPane --> StatusSection
    QueryPane --> SortingSection
    QueryPane --> PagingSection
    QueryPane --> DownloadSection
    
    HParamsSection --> DiscreteFilter
    HParamsSection --> IntervalFilter
    HParamsSection --> RegexpFilter
    MetricsSection --> IntervalFilter
    
    QueryPane --> RequestBuilder
    RequestBuilder --> ServerQuery
    ServerQuery --> ResponseHandler
```

Sources: [tensorboard/plugins/hparams/tf_hparams_query_pane/tf-hparams-query-pane.ts:55-272](), [tensorboard/plugins/hparams/tf_hparams_query_pane/tf-hparams-query-pane.ts:400-500]()

### Utility Functions

The `tf-hparams-utils` module provides common utility functions for handling HParams data structures, including name formatting, value extraction, and data manipulation.

Key utilities include:
- `hparamName()` - Formats hyperparameter display names
- `metricName()` - Formats metric display names  
- `columnValueByIndex()` - Extracts column values from session groups
- `numericColumnExtent()` - Calculates numeric column ranges

Sources: [tensorboard/plugins/hparams/tf_hparams_utils/tf-hparams-utils.ts:57-151](), [tensorboard/plugins/hparams/tf_hparams_utils/tf-hparams-utils.ts:238-296]()

## Data Flow and API Endpoints

### HTTP API Endpoints

The plugin exposes four main HTTP endpoints for data access:

| Endpoint | Handler | Purpose |
|----------|---------|---------|
| `/experiment` | `get_experiment.Handler` | Retrieve experiment metadata |
| `/session_groups` | `list_session_groups.Handler` | List and filter session groups |
| `/metric_evals` | `list_metric_evals.Handler` | Get metric evaluation data |
| `/download_data` | `download_data.Handler` | Export data in various formats |

### Request/Response Flow

```mermaid
sequenceDiagram
    participant Frontend as "Frontend Component"
    participant Plugin as "HParamsPlugin"
    participant Handler as "Handler Class"
    participant Context as "Backend Context"
    participant DataProvider as "Data Provider"
    
    Frontend->>Plugin: HTTP Request
    Plugin->>Handler: Create Handler Instance
    Handler->>Context: Query Metadata
    Context->>DataProvider: Read Data
    DataProvider-->>Context: Return Data
    Context-->>Handler: Processed Data
    Handler-->>Plugin: Response Proto
    Plugin-->>Frontend: JSON Response
```

Sources: [tensorboard/plugins/hparams/hparams_plugin.py:78-179](), [tensorboard/plugins/hparams/get_experiment.py:49-71](), [tensorboard/plugins/hparams/list_session_groups.py:61-87]()

## Integration with TensorBoard Core

### Plugin Registration

The HParams Plugin integrates with TensorBoard's plugin system through standard plugin mechanisms:

- Plugin name: `metadata.PLUGIN_NAME` (`"hparams"`)
- Frontend metadata: `"tf-hparams-dashboard"` element
- Active status: Always returns `False` (relies on `list_plugins`)

### Data Provider Integration

The plugin works with TensorBoard's data provider system to access experiment data:

```mermaid
graph LR
    subgraph "Data Provider Methods"
        ListTensors["list_tensors()"]
        ListScalars["list_scalars()"]
        ReadLastScalars["read_last_scalars()"]
        ListHyperparameters["list_hyperparameters()"]
        ReadHyperparameters["read_hyperparameters()"]
    end
    
    subgraph "HParams Context"
        HParamsMetadata["hparams_metadata()"]
        ScalarsMetadata["scalars_metadata()"]
        ExperimentFromMetadata["experiment_from_metadata()"]
        SessionGroupsFromDP["session_groups_from_data_provider()"]
    end
    
    ListTensors --> HParamsMetadata
    ListScalars --> ScalarsMetadata
    ReadLastScalars --> ExperimentFromMetadata
    ListHyperparameters --> SessionGroupsFromDP
    ReadHyperparameters --> SessionGroupsFromDP
```

Sources: [tensorboard/plugins/hparams/backend_context.py:136-211](), [tensorboard/plugins/hparams/hparams_plugin.py:70-75]()

## Session Groups and Aggregation

### Session Group Structure

Session groups represent collections of training runs with the same hyperparameter values. Each group contains:
- Hyperparameter values (shared across sessions)
- Individual sessions with their metrics
- Aggregated metric values for the group

### Aggregation Types

The plugin supports multiple aggregation methods for computing group-level metrics:

| Aggregation Type | Description |
|------------------|-------------|
| `AGGREGATION_AVG` | Average across sessions |
| `AGGREGATION_MEDIAN` | Median across sessions |
| `AGGREGATION_MIN` | Minimum across sessions |
| `AGGREGATION_MAX` | Maximum across sessions |

Sources: [tensorboard/plugins/hparams/list_session_groups.py:390-414](), [tensorboard/plugins/hparams/api.proto:290-310]()

### Filtering and Sorting

The plugin supports comprehensive filtering and sorting capabilities:

**Filter Types:**
- Discrete value filters for categorical hyperparameters
- Interval filters for numeric hyperparameters and metrics
- Regular expression filters for string hyperparameters
- Status filters for session completion status

**Sort Options:**
- Sort by any hyperparameter or metric
- Ascending or descending order
- Missing values handling (first or last)

Sources: [tensorboard/plugins/hparams/list_session_groups.py:595-777](), [tensorboard/plugins/hparams/list_session_groups.py:424-457]()

---

# Page: Projector Plugin

# Projector Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/backend/event_processing/plugin_asset_util.py](tensorboard/backend/event_processing/plugin_asset_util.py)
- [tensorboard/plugin_util.py](tensorboard/plugin_util.py)
- [tensorboard/plugin_util_test.py](tensorboard/plugin_util_test.py)
- [tensorboard/plugins/audio/BUILD](tensorboard/plugins/audio/BUILD)
- [tensorboard/plugins/audio/audio_plugin.py](tensorboard/plugins/audio/audio_plugin.py)
- [tensorboard/plugins/audio/audio_plugin_test.py](tensorboard/plugins/audio/audio_plugin_test.py)
- [tensorboard/plugins/distribution/BUILD](tensorboard/plugins/distribution/BUILD)
- [tensorboard/plugins/distribution/compressor.py](tensorboard/plugins/distribution/compressor.py)
- [tensorboard/plugins/distribution/compressor_test.py](tensorboard/plugins/distribution/compressor_test.py)
- [tensorboard/plugins/distribution/distributions_plugin.py](tensorboard/plugins/distribution/distributions_plugin.py)
- [tensorboard/plugins/distribution/distributions_plugin_test.py](tensorboard/plugins/distribution/distributions_plugin_test.py)
- [tensorboard/plugins/distribution/metadata.py](tensorboard/plugins/distribution/metadata.py)
- [tensorboard/plugins/histogram/BUILD](tensorboard/plugins/histogram/BUILD)
- [tensorboard/plugins/histogram/histograms_plugin.py](tensorboard/plugins/histogram/histograms_plugin.py)
- [tensorboard/plugins/histogram/histograms_plugin_test.py](tensorboard/plugins/histogram/histograms_plugin_test.py)
- [tensorboard/plugins/image/BUILD](tensorboard/plugins/image/BUILD)
- [tensorboard/plugins/image/images_plugin.py](tensorboard/plugins/image/images_plugin.py)
- [tensorboard/plugins/image/images_plugin_test.py](tensorboard/plugins/image/images_plugin_test.py)
- [tensorboard/plugins/metrics/BUILD](tensorboard/plugins/metrics/BUILD)
- [tensorboard/plugins/metrics/metrics_plugin.py](tensorboard/plugins/metrics/metrics_plugin.py)
- [tensorboard/plugins/projector/BUILD](tensorboard/plugins/projector/BUILD)
- [tensorboard/plugins/projector/__init__.py](tensorboard/plugins/projector/__init__.py)
- [tensorboard/plugins/projector/metadata.py](tensorboard/plugins/projector/metadata.py)
- [tensorboard/plugins/projector/projector_api_test.py](tensorboard/plugins/projector/projector_api_test.py)
- [tensorboard/plugins/projector/projector_plugin.py](tensorboard/plugins/projector/projector_plugin.py)
- [tensorboard/plugins/projector/projector_plugin_test.py](tensorboard/plugins/projector/projector_plugin_test.py)
- [tensorboard/plugins/scalar/BUILD](tensorboard/plugins/scalar/BUILD)
- [tensorboard/plugins/scalar/scalars_plugin.py](tensorboard/plugins/scalar/scalars_plugin.py)
- [tensorboard/plugins/scalar/scalars_plugin_test.py](tensorboard/plugins/scalar/scalars_plugin_test.py)
- [tensorboard/plugins/text/BUILD](tensorboard/plugins/text/BUILD)
- [tensorboard/plugins/text/text_plugin.py](tensorboard/plugins/text/text_plugin.py)
- [tensorboard/plugins/text/text_plugin_test.py](tensorboard/plugins/text/text_plugin_test.py)
- [tensorboard/util/BUILD](tensorboard/util/BUILD)
- [tensorboard/util/img_mime_type_detector.py](tensorboard/util/img_mime_type_detector.py)

</details>



## Purpose and Scope

The Projector Plugin provides TensorBoard's embedding visualization capabilities, allowing users to visualize high-dimensional data (embeddings) in interactive 3D and 2D projections. This plugin processes embedding tensors from TensorFlow checkpoints and associated metadata files to create interactive visualizations with features like dimensionality reduction, clustering, and point labeling.

For information about other visualization plugins, see [Scalar Metrics Plugin](#4.1), [Graph Visualization Plugin](#4.2), and [HParams Plugin](#4.3).

## System Architecture

The Projector Plugin follows TensorBoard's standard plugin architecture while adding specialized components for embedding visualization:

### Core Architecture

```mermaid
graph TB
    subgraph "TensorBoard Core"
        TBApp["TensorBoard Application"]
        PluginSystem["Plugin System"]
        DataProvider["Data Provider"]
    end
    
    subgraph "Projector Plugin"
        ProjectorPlugin["ProjectorPlugin"]
        LRUCache["LRUCache"]
        EmbeddingMetadata["EmbeddingMetadata"]
        ConfigReader["Config Reader"]
        TensorReader["Tensor Reader"]
    end
    
    subgraph "Data Sources"
        ProjectorConfig["projector_config.pbtxt"]
        TFCheckpoints["TensorFlow Checkpoints"]
        MetadataFiles["Metadata TSV Files"]
        SpriteImages["Sprite Images"]
        BookmarkFiles["Bookmark JSON Files"]
    end
    
    subgraph "Frontend Assets"
        ProjectorUI["Projector UI"]
        IndexJS["index.js"]
        ProjectorBinary["projector_binary.js"]
    end
    
    TBApp --> PluginSystem
    PluginSystem --> ProjectorPlugin
    ProjectorPlugin --> DataProvider
    ProjectorPlugin --> LRUCache
    ProjectorPlugin --> EmbeddingMetadata
    ProjectorPlugin --> ConfigReader
    ProjectorPlugin --> TensorReader
    
    ConfigReader --> ProjectorConfig
    TensorReader --> TFCheckpoints
    ConfigReader --> MetadataFiles
    ConfigReader --> SpriteImages
    ConfigReader --> BookmarkFiles
    
    ProjectorPlugin --> ProjectorUI
    ProjectorUI --> IndexJS
    ProjectorUI --> ProjectorBinary
```

Sources: [tensorboard/plugins/projector/projector_plugin.py:224-273](), [tensorboard/plugins/projector/projector_plugin.py:53-82](), [tensorboard/plugins/projector/projector_plugin.py:84-140]()

## Core Components

### ProjectorPlugin Class

The `ProjectorPlugin` class serves as the main entry point and orchestrates all embedding visualization functionality:

```mermaid
graph TB
    subgraph "ProjectorPlugin Methods"
        IsActive["is_active()"]
        GetPluginApps["get_plugin_apps()"]
        UpdateConfigs["_update_configs()"]
        DetermineIsActive["_determine_is_active()"]
        GetReaderForRun["_get_reader_for_run()"]
        AugmentConfigs["_augment_configs_with_checkpoint_info()"]
    end
    
    subgraph "HTTP Route Handlers"
        ServeRuns["_serve_runs()"]
        ServeConfig["_serve_config()"]
        ServeTensor["_serve_tensor()"]
        ServeMetadata["_serve_metadata()"]
        ServeBookmarks["_serve_bookmarks()"]
        ServeSpriteImage["_serve_sprite_image()"]
    end
    
    subgraph "Data Structures"
        RunPaths["_run_paths"]
        Configs["_configs"]
        ConfigFpaths["config_fpaths"]
        TensorCache["tensor_cache"]
        Readers["readers"]
    end
    
    IsActive --> UpdateConfigs
    UpdateConfigs --> AugmentConfigs
    AugmentConfigs --> GetReaderForRun
    GetPluginApps --> ServeRuns
    GetPluginApps --> ServeConfig
    GetPluginApps --> ServeTensor
    GetPluginApps --> ServeMetadata
    GetPluginApps --> ServeBookmarks
    GetPluginApps --> ServeSpriteImage
    
    ServeRuns --> RunPaths
    ServeConfig --> Configs
    ServeTensor --> TensorCache
    ServeTensor --> Readers
```

Sources: [tensorboard/plugins/projector/projector_plugin.py:224-273](), [tensorboard/plugins/projector/projector_plugin.py:252-273](), [tensorboard/plugins/projector/projector_plugin.py:275-307]()

### LRUCache Implementation

The plugin includes a custom LRU cache for efficient tensor storage:

| Method | Purpose | Implementation |
|--------|---------|---------------|
| `get(key)` | Retrieves cached tensor | [tensorboard/plugins/projector/projector_plugin.py:65-71]() |
| `set(key, value)` | Stores tensor in cache | [tensorboard/plugins/projector/projector_plugin.py:73-81]() |
| `__init__(size)` | Initializes cache with capacity | [tensorboard/plugins/projector/projector_plugin.py:59-63]() |

Sources: [tensorboard/plugins/projector/projector_plugin.py:53-82]()

### EmbeddingMetadata Class

The `EmbeddingMetadata` class manages metadata columns for embedding visualization:

```mermaid
graph LR
    subgraph "EmbeddingMetadata"
        NumPoints["num_points"]
        ColumnNames["column_names"]
        NameToValues["name_to_values"]
        AddColumn["add_column()"]
    end
    
    subgraph "Validation"
        LengthCheck["Length Validation"]
        DimensionCheck["Dimension Validation"]
        DuplicateCheck["Duplicate Check"]
    end
    
    AddColumn --> LengthCheck
    AddColumn --> DimensionCheck
    AddColumn --> DuplicateCheck
    AddColumn --> ColumnNames
    AddColumn --> NameToValues
```

Sources: [tensorboard/plugins/projector/projector_plugin.py:84-140]()

## Data Processing Pipeline

The plugin processes embedding data through several stages:

### Configuration Loading and Processing

```mermaid
graph TB
    subgraph "Configuration Discovery"
        ListRuns["data_provider.list_runs()"]
        RunPaths["Run Path Discovery"]
        PluginAssets["Plugin Asset Discovery"]
        ConfigFiles["projector_config.pbtxt Files"]
    end
    
    subgraph "Config Processing"
        ReadConfigs["_read_latest_config_files()"]
        CheckpointDiscovery["_find_latest_checkpoint()"]
        AugmentConfigs["_augment_configs_with_checkpoint_info()"]
        ValidateConfigs["Config Validation"]
    end
    
    subgraph "Tensor Processing"
        TensorReader["tf.train.load_checkpoint()"]
        TensorFiles["TSV/Binary Tensor Files"]
        TensorCache["LRU Tensor Cache"]
        ShapeValidation["2D Shape Validation"]
    end
    
    ListRuns --> RunPaths
    RunPaths --> PluginAssets
    PluginAssets --> ConfigFiles
    ConfigFiles --> ReadConfigs
    ReadConfigs --> CheckpointDiscovery
    CheckpointDiscovery --> AugmentConfigs
    AugmentConfigs --> ValidateConfigs
    ValidateConfigs --> TensorReader
    ValidateConfigs --> TensorFiles
    TensorReader --> TensorCache
    TensorFiles --> TensorCache
    TensorCache --> ShapeValidation
```

Sources: [tensorboard/plugins/projector/projector_plugin.py:327-356](), [tensorboard/plugins/projector/projector_plugin.py:424-469](), [tensorboard/plugins/projector/projector_plugin.py:358-423]()

### Tensor Loading Mechanisms

The plugin supports multiple tensor sources:

| Source Type | File Format | Loading Method | Implementation |
|-------------|-------------|----------------|---------------|
| TensorFlow Checkpoints | `.ckpt` files | `tf.train.load_checkpoint()` | [tensorboard/plugins/projector/projector_plugin.py:470-484]() |
| TSV Files | Tab-separated values | `_read_tensor_tsv_file()` | [tensorboard/plugins/projector/projector_plugin.py:142-149]() |
| Binary Files | Raw float32 binary | `_read_tensor_binary_file()` | [tensorboard/plugins/projector/projector_plugin.py:152-156]() |

Sources: [tensorboard/plugins/projector/projector_plugin.py:142-156](), [tensorboard/plugins/projector/projector_plugin.py:470-484]()

## HTTP API Routes

The plugin exposes several HTTP endpoints for the frontend:

### Route Configuration

```mermaid
graph LR
    subgraph "HTTP Routes"
        InfoRoute["/info"]
        TensorRoute["/tensor"]
        MetadataRoute["/metadata"]
        RunsRoute["/runs"]
        BookmarksRoute["/bookmarks"]
        SpriteRoute["/sprite_image"]
        IndexJS["/index.js"]
        ProjectorHTML["/projector_binary.html"]
        ProjectorJS["/projector_binary.js"]
    end
    
    subgraph "Route Handlers"
        ServeConfig["_serve_config()"]
        ServeTensor["_serve_tensor()"]
        ServeMetadata["_serve_metadata()"]
        ServeRuns["_serve_runs()"]
        ServeBookmarks["_serve_bookmarks()"]
        ServeSpriteImage["_serve_sprite_image()"]
        ServeFile["_serve_file()"]
    end
    
    InfoRoute --> ServeConfig
    TensorRoute --> ServeTensor
    MetadataRoute --> ServeMetadata
    RunsRoute --> ServeRuns
    BookmarksRoute --> ServeBookmarks
    SpriteRoute --> ServeSpriteImage
    IndexJS --> ServeFile
    ProjectorHTML --> ServeFile
    ProjectorJS --> ServeFile
```

Sources: [tensorboard/plugins/projector/projector_plugin.py:44-50](), [tensorboard/plugins/projector/projector_plugin.py:252-273]()

### Key API Endpoints

#### `/runs` Endpoint
Returns list of runs with embedding data:
- Handler: `_serve_runs()` [tensorboard/plugins/projector/projector_plugin.py:536-540]()
- Response: JSON array of run names

#### `/info` Endpoint  
Returns configuration for a specific run:
- Handler: `_serve_config()` [tensorboard/plugins/projector/projector_plugin.py:542-557]()
- Parameters: `run` (required)
- Response: JSON representation of `ProjectorConfig`

#### `/tensor` Endpoint
Returns tensor data as binary:
- Handler: `_serve_tensor()` [tensorboard/plugins/projector/projector_plugin.py:619-692]()
- Parameters: `run`, `name`, `num_rows` (optional)
- Response: Binary float32 tensor data

#### `/metadata` Endpoint
Returns metadata file contents:
- Handler: `_serve_metadata()` [tensorboard/plugins/projector/projector_plugin.py:559-617]()
- Parameters: `run`, `name`, `num_rows` (optional)
- Response: TSV metadata content

Sources: [tensorboard/plugins/projector/projector_plugin.py:536-692]()

## Configuration System

### ProjectorConfig Protocol Buffer

The plugin uses protocol buffers for configuration:

```mermaid
graph TB
    subgraph "ProjectorConfig"
        ModelCheckpointPath["model_checkpoint_path"]
        Embeddings["embeddings[]"]
    end
    
    subgraph "EmbeddingInfo"
        TensorName["tensor_name"]
        MetadataPath["metadata_path"]
        BookmarksPath["bookmarks_path"]
        TensorPath["tensor_path"]
        TensorShape["tensor_shape"]
        SpriteInfo["sprite"]
    end
    
    subgraph "SpriteMetadata"
        ImagePath["image_path"]
        SingleImageDim["single_image_dim"]
    end
    
    Embeddings --> EmbeddingInfo
    EmbeddingInfo --> SpriteInfo
    SpriteInfo --> SpriteMetadata
```

Sources: [tensorboard/plugins/projector/projector_config_pb2.py](), [tensorboard/plugins/projector/projector_plugin.py:424-469]()

### Configuration File Processing

The plugin automatically discovers and processes configuration files:

| Step | Operation | Implementation |
|------|-----------|---------------|
| 1. Discovery | Find `projector_config.pbtxt` files | [tensorboard/plugins/projector/projector_plugin.py:431-435]() |
| 2. Parsing | Parse protocol buffer text format | [tensorboard/plugins/projector/projector_plugin.py:431-435]() |
| 3. Validation | Check checkpoint paths and tensor files | [tensorboard/plugins/projector/projector_plugin.py:456-465]() |
| 4. Augmentation | Add checkpoint tensors to config | [tensorboard/plugins/projector/projector_plugin.py:358-423]() |

Sources: [tensorboard/plugins/projector/projector_plugin.py:424-469]()

## Plugin Activation and Threading

The plugin uses a threaded activation system to avoid blocking:

```mermaid
graph TB
    subgraph "Activation Flow"
        IsActiveCall["is_active() called"]
        ThreadCheck["Check _thread_for_determining_is_active"]
        ThreadExists{"Thread exists?"}
        ThreadRunning{"Thread running?"}
        StartThread["Start new thread"]
        ReturnFalse["Return False"]
        ReturnTrue["Return True"]
        RunDetermination["_determine_is_active()"]
        UpdateConfigs["_update_configs()"]
        SetActive["Set _is_active = True"]
    end
    
    IsActiveCall --> ThreadCheck
    ThreadCheck --> ThreadExists
    ThreadExists -->|No| StartThread
    ThreadExists -->|Yes| ThreadRunning
    ThreadRunning -->|Yes| ReturnFalse
    ThreadRunning -->|No| ReturnTrue
    StartThread --> ReturnFalse
    StartThread --> RunDetermination
    RunDetermination --> UpdateConfigs
    UpdateConfigs --> SetActive
```

Sources: [tensorboard/plugins/projector/projector_plugin.py:275-325]()

## File System Integration

The plugin integrates with TensorBoard's file system abstraction:

### Asset Discovery

```mermaid
graph LR
    subgraph "File Discovery"
        LogDir["Log Directory"]
        PluginsDir["plugins/"]
        ProjectorDir["org_tensorflow_tensorboard_projector/"]
        ConfigFile["projector_config.pbtxt"]
    end
    
    subgraph "Asset Files"
        MetadataFiles["*.tsv"]
        SpriteImages["*.png, *.jpg"]
        BookmarkFiles["*.json"]
        TensorFiles["*.tsv, *.bytes"]
    end
    
    LogDir --> PluginsDir
    PluginsDir --> ProjectorDir
    ProjectorDir --> ConfigFile
    ConfigFile --> MetadataFiles
    ConfigFile --> SpriteImages
    ConfigFile --> BookmarkFiles
    ConfigFile --> TensorFiles
```

Sources: [tensorboard/plugins/projector/projector_plugin.py:514-526](), [tensorboard/plugins/projector/metadata.py:18-27]()

The plugin discovers assets through the `plugin_asset_util.ListAssets()` function and processes them according to the configuration specified in `projector_config.pbtxt` files.

Sources: [tensorboard/plugins/projector/projector_plugin.py:514-526](), [tensorboard/backend/event_processing/plugin_asset_util.py]()

---

# Page: Web Frontend Architecture

# Web Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/components/tf_imports/BUILD](tensorboard/components/tf_imports/BUILD)
- [tensorboard/plugins/projector/vz_projector/BUILD](tensorboard/plugins/projector/vz_projector/BUILD)
- [tensorboard/plugins/projector/vz_projector/bh_tsne.ts](tensorboard/plugins/projector/vz_projector/bh_tsne.ts)
- [tensorboard/plugins/projector/vz_projector/data.ts](tensorboard/plugins/projector/vz_projector/data.ts)
- [tensorboard/plugins/projector/vz_projector/knn.ts](tensorboard/plugins/projector/vz_projector/knn.ts)
- [tensorboard/plugins/projector/vz_projector/knn_test.ts](tensorboard/plugins/projector/vz_projector/knn_test.ts)
- [tensorboard/plugins/projector/vz_projector/util.ts](tensorboard/plugins/projector/vz_projector/util.ts)
- [tensorboard/plugins/projector/vz_projector/vz-projector-projections-panel.ts](tensorboard/plugins/projector/vz_projector/vz-projector-projections-panel.ts)
- [tensorboard/webapp/BUILD](tensorboard/webapp/BUILD)
- [tensorboard/webapp/testing/mat_icon_module.ts](tensorboard/webapp/testing/mat_icon_module.ts)
- [tensorboard/webapp/third_party/tfjs.ts](tensorboard/webapp/third_party/tfjs.ts)
- [third_party/js.bzl](third_party/js.bzl)

</details>



## Purpose and Scope

This document describes the architecture of TensorBoard's web frontend, which provides the user interface for visualizing machine learning experiments. The frontend is built primarily using Angular with NgRx for state management, while maintaining backward compatibility with legacy Polymer components. For information about the backend data processing pipeline, see [Data Processing Pipeline](#3). For details about specific plugin implementations, see [Plugin System](#4).

## Overall Architecture

The TensorBoard web frontend follows a modern single-page application (SPA) architecture with the following key components:

```mermaid
graph TB
    subgraph "Angular Application"
        AppModule["AppModule"]
        AppContainer["AppContainer"]
        Router["Angular Router"]
    end
    
    subgraph "State Management"
        NgRxStore["NgRx Store"]
        Effects["Effects"]
        Selectors["Selectors"]
        Reducers["Reducers"]
    end
    
    subgraph "Feature Modules"
        MetricsModule["Metrics Module"]
        RunsModule["Runs Module"]
        ExperimentsModule["Experiments Module"]
        HParamsModule["HParams Module"]
        FeatureFlagModule["Feature Flag Module"]
    end
    
    subgraph "Legacy Components"
        PolymerComponents["Polymer Components"]
        TbPolymerInterop["tb_polymer_interop"]
    end
    
    subgraph "Build System"
        Bazel["Bazel"]
        TypeScript["TypeScript"]
        Sass["Sass"]
        NgCompiler["Angular Compiler"]
    end
    
    AppModule --> NgRxStore
    AppModule --> Router
    AppModule --> MetricsModule
    AppModule --> RunsModule
    AppModule --> ExperimentsModule
    AppModule --> HParamsModule
    AppModule --> FeatureFlagModule
    
    NgRxStore --> Effects
    NgRxStore --> Selectors
    NgRxStore --> Reducers
    
    AppContainer --> PolymerComponents
    PolymerComponents --> TbPolymerInterop
    
    Bazel --> TypeScript
    Bazel --> Sass
    Bazel --> NgCompiler
```

Sources: [tensorboard/webapp/BUILD:98-141](), [tensorboard/webapp/BUILD:163-177]()

## Angular Application Structure

The main Angular application is organized into a hierarchical module structure with the root `AppModule` serving as the entry point:

```mermaid
graph TB
    subgraph "App Module Structure"
        AppModule["AppModule"]
        AppContainer["AppContainer"]
        AppState["AppState"]
        StoreModule["StoreModule"]
        ReducerConfig["ReducerConfig"]
    end
    
    subgraph "Core Services"
        MatIconModule["MatIcon Module"]
        Selectors["Global Selectors"]
        OssPluginsModule["OSS Plugins Module"]
    end
    
    subgraph "Feature Integration"
        Alert["Alert System"]
        AppRouting["App Routing"]
        Core["Core Services"]
        Experiments["Experiments"]
        FeatureFlag["Feature Flags"]
        Header["Header"]
        Metrics["Metrics"]
        Runs["Runs"]
        Settings["Settings"]
    end
    
    AppModule --> AppContainer
    AppModule --> AppState
    AppModule --> StoreModule
    AppModule --> MatIconModule
    AppModule --> Selectors
    AppModule --> OssPluginsModule
    
    AppModule --> Alert
    AppModule --> AppRouting
    AppModule --> Core
    AppModule --> Experiments
    AppModule --> FeatureFlag
    AppModule --> Header
    AppModule --> Metrics
    AppModule --> Runs
    AppModule --> Settings
    
    StoreModule --> ReducerConfig
```

The `AppContainer` component serves as the root component that orchestrates the entire application:

Sources: [tensorboard/webapp/BUILD:95-141](), [tensorboard/webapp/BUILD:143-161]()

## State Management with NgRx

TensorBoard uses NgRx for centralized state management, providing a predictable state container for the entire application:

```mermaid
graph TB
    subgraph "NgRx Store Architecture"
        Store["NgRx Store"]
        AppState["AppState"]
        ReducerConfig["ReducerConfig"]
        StoreModule["StoreModule"]
    end
    
    subgraph "Feature Stores"
        AlertStore["Alert Store"]
        AppRoutingStore["App Routing Store"]
        CoreStore["Core Store"]
        ExperimentsStore["Experiments Store"]
        FeatureFlagStore["Feature Flag Store"]
        MetricsStore["Metrics Store"]
        RunsStore["Runs Store"]
        SettingsStore["Settings Store"]
    end
    
    subgraph "Selectors"
        GlobalSelectors["Global Selectors"]
        FeatureSelectors["Feature Selectors"]
    end
    
    subgraph "Effects"
        CoreEffects["Core Effects"]
        AppRoutingEffects["App Routing Effects"]
        MetricsEffects["Metrics Effects"]
        RunsEffects["Runs Effects"]
    end
    
    Store --> AppState
    StoreModule --> ReducerConfig
    Store --> AlertStore
    Store --> AppRoutingStore
    Store --> CoreStore
    Store --> ExperimentsStore
    Store --> FeatureFlagStore
    Store --> MetricsStore
    Store --> RunsStore
    Store --> SettingsStore
    
    GlobalSelectors --> AlertStore
    GlobalSelectors --> AppRoutingStore
    GlobalSelectors --> CoreStore
    GlobalSelectors --> ExperimentsStore
    GlobalSelectors --> FeatureFlagStore
    GlobalSelectors --> MetricsStore
    GlobalSelectors --> RunsStore
    
    CoreEffects --> Store
    AppRoutingEffects --> Store
    MetricsEffects --> Store
    RunsEffects --> Store
```

The `AppState` interface defines the shape of the global application state:

Sources: [tensorboard/webapp/BUILD:32-43](), [tensorboard/webapp/BUILD:45-62](), [tensorboard/webapp/BUILD:143-161]()

## Legacy Polymer Integration

TensorBoard maintains backward compatibility with legacy Polymer components through a specialized interop layer:

```mermaid
graph TB
    subgraph "Angular Application"
        AppContainer["AppContainer"]
        AngularComponents["Angular Components"]
    end
    
    subgraph "Interop Layer"
        TbPolymerInterop["tb_polymer_interop_types"]
        InteropTypes["Interop Type Definitions"]
        FeatureFlagTypes["Feature Flag Types"]
    end
    
    subgraph "Polymer Components"
        PolymerBinary["polymer3_lib_binary.js"]
        ProjectorComponents["Projector Components"]
        LegacyPlugins["Legacy Plugins"]
    end
    
    subgraph "Build Integration"
        TensorboardWebapp["tensorboard-webapp"]
        IndexHtml["index_polymer3.html"]
        CombinedBundle["Combined Bundle"]
    end
    
    AppContainer --> TbPolymerInterop
    TbPolymerInterop --> InteropTypes
    TbPolymerInterop --> FeatureFlagTypes
    
    TbPolymerInterop --> PolymerBinary
    PolymerBinary --> ProjectorComponents
    PolymerBinary --> LegacyPlugins
    
    TensorboardWebapp --> IndexHtml
    IndexHtml --> CombinedBundle
    CombinedBundle --> PolymerBinary
```

The interop layer provides type definitions and communication mechanisms between Angular and Polymer components:

Sources: [tensorboard/webapp/BUILD:76-87](), [tensorboard/webapp/BUILD:210-223]()

## Build System and Asset Pipeline

The frontend build system uses Bazel for coordinating the multi-language build process:

```mermaid
graph TB
    subgraph "Source Files"
        TypeScript["TypeScript Files"]
        Sass["Sass Files"]
        Html["HTML Templates"]
        Assets["Static Assets"]
    end
    
    subgraph "Build Tools"
        Bazel["Bazel"]
        NgCompiler["Angular Compiler"]
        TypeScriptCompiler["TypeScript Compiler"]
        SassCompiler["Sass Compiler"]
    end
    
    subgraph "Intermediate Artifacts"
        NgModules["Angular Modules"]
        CompiledJs["Compiled JavaScript"]
        CompiledCss["Compiled CSS"]
        SvgBundle["SVG Icon Bundle"]
    end
    
    subgraph "Final Artifacts"
        TbWebappBinary["tb_webapp_binary"]
        IndexHtml["index.html"]
        CombinedBundle["Combined Bundle"]
        WebLibrary["Web Library"]
    end
    
    TypeScript --> NgCompiler
    TypeScript --> TypeScriptCompiler
    Sass --> SassCompiler
    Html --> NgCompiler
    Assets --> SvgBundle
    
    Bazel --> NgCompiler
    Bazel --> TypeScriptCompiler
    Bazel --> SassCompiler
    
    NgCompiler --> NgModules
    TypeScriptCompiler --> CompiledJs
    SassCompiler --> CompiledCss
    
    NgModules --> TbWebappBinary
    CompiledJs --> TbWebappBinary
    CompiledCss --> TbWebappBinary
    SvgBundle --> TbWebappBinary
    
    TbWebappBinary --> IndexHtml
    IndexHtml --> CombinedBundle
    CombinedBundle --> WebLibrary
```

The build process includes several key targets:

- **`tb_webapp_binary`**: Compiles the Angular application to JavaScript
- **`tensorboard-webapp`**: Bundles the Angular app with Polymer components
- **`index`**: Generates the final HTML file with resource digest suffixes

Sources: [tensorboard/webapp/BUILD:180-199](), [tensorboard/webapp/BUILD:225-251](), [tensorboard/webapp/BUILD:326-380]()

## Material Design Integration

TensorBoard uses Angular Material for its design system with a custom SVG icon bundle:

```mermaid
graph TB
    subgraph "Material Design System"
        MatIconModule["MatIcon Module"]
        MatIconRegistry["MatIcon Registry"]
        SvgBundle["SVG Bundle"]
        AngularMaterial["Angular Material"]
    end
    
    subgraph "Icon Management"
        GoogleMaterialIcons["Google Material Icons"]
        CustomIcons["Custom Icons"]
        IconBundle["Icon Bundle"]
    end
    
    subgraph "Theme System"
        SassTheme["Sass Theme"]
        AppStyles["App Styles"]
        MaterialSass["Material Sass Dependencies"]
    end
    
    MatIconModule --> MatIconRegistry
    MatIconRegistry --> SvgBundle
    SvgBundle --> GoogleMaterialIcons
    SvgBundle --> CustomIcons
    GoogleMaterialIcons --> IconBundle
    CustomIcons --> IconBundle
    
    AngularMaterial --> MaterialSass
    MaterialSass --> SassTheme
    SassTheme --> AppStyles
    
    MatIconModule --> AngularMaterial
```

The icon system includes comprehensive SVG icons from Google Material Design:

Sources: [tensorboard/webapp/BUILD:64-74](), [tensorboard/webapp/BUILD:326-380](), [tensorboard/webapp/BUILD:382-391]()

## Development and Testing Infrastructure

The frontend includes comprehensive testing infrastructure and development tools:

```mermaid
graph TB
    subgraph "Testing Framework"
        KarmaTestSuite["Karma Test Suite"]
        TestLibraries["Test Libraries"]
        MatIconTesting["MatIcon Testing"]
        TestingModules["Testing Modules"]
    end
    
    subgraph "Development Tools"
        HotReload["Hot Reload"]
        DevServer["Dev Server"]
        BuildWatcher["Build Watcher"]
    end
    
    subgraph "Quality Assurance"
        TypeChecking["TypeScript Checking"]
        Linting["Code Linting"]
        TestCoverage["Test Coverage"]
    end
    
    KarmaTestSuite --> TestLibraries
    TestLibraries --> MatIconTesting
    MatIconTesting --> TestingModules
    
    DevServer --> HotReload
    HotReload --> BuildWatcher
    
    TypeChecking --> Quality["Quality Gates"]
    Linting --> Quality
    TestCoverage --> Quality
```

The testing infrastructure includes unit tests for all major components and integration tests for the complete application:

Sources: [tensorboard/webapp/BUILD:254-324](), [tensorboard/webapp/testing/mat_icon_module.ts:19-66]()

---

# Page: Angular App Structure

# Angular App Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/components/tf_imports/BUILD](tensorboard/components/tf_imports/BUILD)
- [tensorboard/plugins/projector/vz_projector/BUILD](tensorboard/plugins/projector/vz_projector/BUILD)
- [tensorboard/plugins/projector/vz_projector/bh_tsne.ts](tensorboard/plugins/projector/vz_projector/bh_tsne.ts)
- [tensorboard/plugins/projector/vz_projector/data.ts](tensorboard/plugins/projector/vz_projector/data.ts)
- [tensorboard/plugins/projector/vz_projector/knn.ts](tensorboard/plugins/projector/vz_projector/knn.ts)
- [tensorboard/plugins/projector/vz_projector/knn_test.ts](tensorboard/plugins/projector/vz_projector/knn_test.ts)
- [tensorboard/plugins/projector/vz_projector/util.ts](tensorboard/plugins/projector/vz_projector/util.ts)
- [tensorboard/plugins/projector/vz_projector/vz-projector-projections-panel.ts](tensorboard/plugins/projector/vz_projector/vz-projector-projections-panel.ts)
- [tensorboard/webapp/BUILD](tensorboard/webapp/BUILD)
- [tensorboard/webapp/testing/mat_icon_module.ts](tensorboard/webapp/testing/mat_icon_module.ts)
- [tensorboard/webapp/third_party/tfjs.ts](tensorboard/webapp/third_party/tfjs.ts)
- [third_party/js.bzl](third_party/js.bzl)

</details>



This document describes the Angular application structure within TensorBoard's web frontend, including its module organization, build system integration, and coexistence with legacy Polymer components. For information about state management patterns, see [State Management with NgRx](#5.2). For details about the build system itself, see [Frontend Build Infrastructure](#6.1).

## Application Architecture Overview

The TensorBoard Angular application is organized as a modular system that integrates with legacy Polymer components and uses NgRx for state management. The application is built using Bazel and serves as the modern frontend layer.

```mermaid
graph TB
    subgraph "Angular Application Core"
        AppModule["AppModule<br/>(app_module.ts)"]
        AppContainer["AppContainer<br/>(app_container.ts)"]
        MainProd["main_prod.ts"]
        Bootstrap["bootstrap.ts"]
    end
    
    subgraph "Feature Modules"
        OssPlugins["oss_plugins_module<br/>(oss_plugins_module.ts)"]
        MetricsModule["metrics module"]
        RunsModule["runs module"]
        ExperimentsModule["experiments module"]
        HeaderModule["header module"]
        HparamsModule["hparams module"]
    end
    
    subgraph "State Management"
        StoreModule["store_module<br/>(store_module.ts)"]
        ReducerConfig["reducer_config<br/>(reducer_config.ts)"]
        AppState["app_state<br/>(app_state.ts)"]
        Selectors["selectors<br/>(selectors.ts)"]
    end
    
    subgraph "Legacy Integration"
        PolymerInterop["tb_polymer_interop_types<br/>(tb_polymer_interop_types.ts)"]
        PolymerComponents["Polymer Components<br/>(polymer3_lib_binary.js)"]
    end
    
    subgraph "Build Artifacts"
        TbWebappBinary["tb_webapp_binary<br/>(JavaScript bundle)"]
        IndexHtml["index.html<br/>(final HTML)"]
    end
    
    MainProd --> Bootstrap
    Bootstrap --> AppModule
    AppModule --> AppContainer
    AppModule --> OssPlugins
    AppModule --> MetricsModule
    AppModule --> RunsModule
    AppModule --> ExperimentsModule
    AppModule --> HeaderModule
    AppModule --> HparamsModule
    AppModule --> StoreModule
    StoreModule --> ReducerConfig
    StoreModule --> AppState
    AppModule --> Selectors
    AppModule --> PolymerInterop
    PolymerInterop --> PolymerComponents
    
    TbWebappBinary --> IndexHtml
    AppModule --> TbWebappBinary
    PolymerComponents --> TbWebappBinary
```

Sources: [tensorboard/webapp/BUILD:97-141](), [tensorboard/webapp/BUILD:163-177]()

## Module Structure and Dependencies

The Angular application follows a hierarchical module structure with clear separation of concerns:

```mermaid
graph TB
    subgraph "Core Application"
        AppModule["AppModule"]
        AppContainer["AppContainer"]
        MatIcon["mat_icon<br/>(Material Icons)"]
    end
    
    subgraph "Plugin System"
        OssPlugins["oss_plugins_module"]
        DebuggerV2["debugger_v2"]
        MetricsPlugin["metrics"]
    end
    
    subgraph "Feature Areas"
        Alert["alert"]
        AppRouting["app_routing"]
        Core["core"]
        Experiments["experiments"]
        FeatureFlag["feature_flag"]
        Header["header"]
        Hparams["hparams"]
        Persistent["persistent_settings"]
        Plugins["plugins"]
        Reloader["reloader"]
        Routes["routes"]
        Runs["runs"]
        RunsLegacy["runs_legacy"]
        Settings["settings"]
        TbWrapper["tb_wrapper"]
    end
    
    AppModule --> AppContainer
    AppModule --> MatIcon
    AppModule --> OssPlugins
    AppModule --> Alert
    AppModule --> AppRouting
    AppModule --> Core
    AppModule --> Experiments
    AppModule --> FeatureFlag
    AppModule --> Header
    AppModule --> Hparams
    AppModule --> Persistent
    AppModule --> Plugins
    AppModule --> Reloader
    AppModule --> Routes
    AppModule --> Runs
    AppModule --> RunsLegacy
    AppModule --> Settings
    AppModule --> TbWrapper
    
    OssPlugins --> DebuggerV2
    OssPlugins --> MetricsPlugin
```

Sources: [tensorboard/webapp/BUILD:97-141](), [tensorboard/webapp/BUILD:9-19]()

## Build System Integration

The Angular application is compiled through a multi-stage build process that integrates with TensorBoard's Bazel-based build system:

| Build Target | Purpose | Output |
|--------------|---------|--------|
| `app` | Main Angular module compilation | Angular application module |
| `ng_main` | Bootstrap and main entry point | Entry point for Angular app |
| `tb_webapp_binary` | JavaScript compilation | Compiled JavaScript bundle |
| `tb_webapp` | Web library wrapper | Wrapped JavaScript library |
| `tensorboard-webapp` | Complete web application | Combined Angular + Polymer bundle |
| `index` | Final HTML generation | Complete HTML with asset references |

```mermaid
graph LR
    subgraph "Source Files"
        AppModule["app_module.ts"]
        AppContainer["app_container.ts"]
        Bootstrap["bootstrap.ts"]
        MainProd["main_prod.ts"]
    end
    
    subgraph "Bazel Build Targets"
        App["app<br/>(tf_ng_module)"]
        NgMain["ng_main<br/>(tf_ng_module)"]
        Binary["tb_webapp_binary<br/>(tf_ng_prod_js_binary)"]
        WebLibrary["tb_webapp<br/>(tf_web_library)"]
        Combined["tensorboard-webapp<br/>(tf_web_library)"]
    end
    
    subgraph "Assets"
        Styles["styles.css"]
        IconBundle["icon_bundle.svg"]
        PolymerLib["polymer3_lib_binary.js"]
    end
    
    subgraph "Output"
        IndexHtml["index.html"]
        IndexJs["index.js"]
    end
    
    AppModule --> App
    AppContainer --> App
    Bootstrap --> NgMain
    MainProd --> NgMain
    App --> Binary
    NgMain --> Binary
    Binary --> WebLibrary
    WebLibrary --> Combined
    Styles --> Combined
    IconBundle --> Combined
    PolymerLib --> Combined
    Combined --> IndexHtml
    Combined --> IndexJs
```

Sources: [tensorboard/webapp/BUILD:97-141](), [tensorboard/webapp/BUILD:163-177](), [tensorboard/webapp/BUILD:180-187](), [tensorboard/webapp/BUILD:210-223]()

## State Management Architecture

The application uses NgRx for state management with a structured approach to reducers and selectors:

```mermaid
graph TB
    subgraph "State Configuration"
        ReducerConfig["reducer_config<br/>(reducer_config.ts)"]
        StoreModule["store_module<br/>(store_module.ts)"]
        AppState["app_state<br/>(app_state.ts)"]
    end
    
    subgraph "Feature State"
        AlertState["alert/store:types"]
        AppRoutingState["app_routing/store:types"]
        CoreState["core/store"]
        ExperimentsState["experiments/store:types"]
        FeatureFlagState["feature_flag/store:types"]
        MetricsState["metrics/store:types"]
        RunsState["runs/store:types"]
        HparamsState["hparams:types"]
        SettingsState["settings"]
        NotificationState["notification_center/_redux:types"]
        PersistentState["persistent_settings/_redux:types"]
    end
    
    subgraph "Selectors"
        MainSelectors["selectors<br/>(selectors.ts)"]
        AlertSelectors["alert/store"]
        AppRoutingSelectors["app_routing/store"]
        CoreSelectors["core/store"]
        ExperimentsSelectors["experiments/store:selectors"]
        FeatureFlagSelectors["feature_flag/store"]
        MetricsSelectors["metrics/store"]
        RunsSelectors["runs/store:selectors"]
        NotificationSelectors["notification_center/_redux"]
        PersistentSelectors["persistent_settings/_redux"]
        UiSelectors["util:ui_selectors"]
    end
    
    StoreModule --> ReducerConfig
    AppState --> AlertState
    AppState --> AppRoutingState
    AppState --> CoreState
    AppState --> ExperimentsState
    AppState --> FeatureFlagState
    AppState --> MetricsState
    AppState --> RunsState
    AppState --> HparamsState
    AppState --> SettingsState
    AppState --> NotificationState
    AppState --> PersistentState
    
    MainSelectors --> AlertSelectors
    MainSelectors --> AppRoutingSelectors
    MainSelectors --> CoreSelectors
    MainSelectors --> ExperimentsSelectors
    MainSelectors --> FeatureFlagSelectors
    MainSelectors --> MetricsSelectors
    MainSelectors --> RunsSelectors
    MainSelectors --> NotificationSelectors
    MainSelectors --> PersistentSelectors
    MainSelectors --> UiSelectors
```

Sources: [tensorboard/webapp/BUILD:22-30](), [tensorboard/webapp/BUILD:32-43](), [tensorboard/webapp/BUILD:143-161](), [tensorboard/webapp/BUILD:45-62]()

## Legacy Polymer Integration

The Angular application coexists with legacy Polymer components through a well-defined interoperability layer:

```mermaid
graph TB
    subgraph "Angular Side"
        AppModule["AppModule"]
        PolymerInteropTypes["tb_polymer_interop_types<br/>(tb_polymer_interop_types.ts)"]
        PolymerInteropDefs["tb_polymer_interop_type_definitions.d.ts"]
        FeatureFlagTypes["feature_flag:types"]
    end
    
    subgraph "Polymer Side"
        Polymer3Binary["polymer3_lib_binary.js"]
        PolymerComponents["Legacy Polymer Components"]
        VzProjector["vz-projector components"]
    end
    
    subgraph "Build Integration"
        TensorboardWebapp["tensorboard-webapp<br/>(combined bundle)"]
        IndexHtml["index_polymer3.inlined.html"]
        IndexJs["index.js"]
    end
    
    AppModule --> PolymerInteropTypes
    PolymerInteropTypes --> PolymerInteropDefs
    PolymerInteropTypes --> FeatureFlagTypes
    
    PolymerInteropTypes -.-> Polymer3Binary
    Polymer3Binary --> PolymerComponents
    PolymerComponents --> VzProjector
    
    AppModule --> TensorboardWebapp
    Polymer3Binary --> TensorboardWebapp
    TensorboardWebapp --> IndexHtml
    TensorboardWebapp --> IndexJs
```

Sources: [tensorboard/webapp/BUILD:76-87](), [tensorboard/webapp/BUILD:210-223]()

## Icon and Asset Management

The application uses a centralized icon system with Material Design icons bundled as SVG sprites:

```mermaid
graph TB
    subgraph "Icon System"
        MatIconModule["mat_icon<br/>(mat_icon_module.ts)"]
        SvgBundle["svg_bundle<br/>(icon_bundle.svg)"]
        MaterialIcons["Material Design Icons<br/>(external dependency)"]
    end
    
    subgraph "Asset Pipeline"
        AppStyles["app_styles<br/>(app_container.scss)"]
        GlobalStyles["styles<br/>(styles.scss)"]
        Theme["theme dependencies"]
        Roboto["roboto font"]
        MonacoRequire["monaco:requirejs"]
    end
    
    subgraph "Build Output"
        StylesCss["styles.css"]
        AppContainerCss["app_container.css"]
        IconBundleSvg["icon_bundle.svg"]
        IndexHtml["index.html"]
    end
    
    MaterialIcons --> SvgBundle
    SvgBundle --> IconBundleSvg
    MatIconModule --> SvgBundle
    
    AppStyles --> AppContainerCss
    GlobalStyles --> StylesCss
    Theme --> AppStyles
    Theme --> GlobalStyles
    
    AppContainerCss --> IndexHtml
    StylesCss --> IndexHtml
    IconBundleSvg --> IndexHtml
    Roboto --> IndexHtml
    MonacoRequire --> IndexHtml
```

The icon system includes 40+ Material Design icons defined in the build configuration, with a testing module that validates icon usage at compile time.

Sources: [tensorboard/webapp/BUILD:326-380](), [tensorboard/webapp/BUILD:89-93](), [tensorboard/webapp/BUILD:387-391](), [tensorboard/webapp/testing/mat_icon_module.ts:20-66]()

## Application Bootstrap Process

The Angular application follows a specific bootstrap sequence that integrates with TensorBoard's architecture:

```mermaid
sequenceDiagram
    participant Browser
    participant IndexHtml as "index.html"
    participant MainProd as "main_prod.ts"
    participant Bootstrap as "bootstrap.ts"
    participant AppModule as "AppModule"
    participant AppContainer as "AppContainer"
    participant NgRx as "NgRx Store"
    participant Polymer as "Polymer Components"
    
    Browser->>IndexHtml: Load page
    IndexHtml->>MainProd: Execute main bundle
    MainProd->>Bootstrap: Initialize Angular
    Bootstrap->>AppModule: Bootstrap module
    AppModule->>NgRx: Initialize state management
    AppModule->>AppContainer: Mount main component
    AppContainer->>Polymer: Initialize legacy components
    AppContainer->>Browser: Render application
```

Sources: [tensorboard/webapp/BUILD:163-177](), [tensorboard/webapp/BUILD:97-141]()

## Testing Infrastructure

The application includes comprehensive testing infrastructure integrated with the build system:

| Test Type | Build Target | Purpose |
|-----------|--------------|---------|
| Unit Tests | `karma_test` | Component and service testing |
| Integration Tests | Various `*_test` targets | Feature integration testing |
| Icon Testing | `MatIconTestingModule` | Icon usage validation |

The testing system includes over 50 test suites covering all major application areas, from core functionality to plugin systems.

Sources: [tensorboard/webapp/BUILD:255-324](), [tensorboard/webapp/testing/mat_icon_module.ts:121-126]()

---

# Page: State Management with NgRx

# State Management with NgRx

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/webapp/metrics/actions/BUILD](tensorboard/webapp/metrics/actions/BUILD)
- [tensorboard/webapp/metrics/actions/index.ts](tensorboard/webapp/metrics/actions/index.ts)
- [tensorboard/webapp/metrics/store/BUILD](tensorboard/webapp/metrics/store/BUILD)
- [tensorboard/webapp/metrics/store/metrics_reducers.ts](tensorboard/webapp/metrics/store/metrics_reducers.ts)
- [tensorboard/webapp/metrics/store/metrics_reducers_test.ts](tensorboard/webapp/metrics/store/metrics_reducers_test.ts)
- [tensorboard/webapp/metrics/store/metrics_selectors.ts](tensorboard/webapp/metrics/store/metrics_selectors.ts)
- [tensorboard/webapp/metrics/store/metrics_selectors_test.ts](tensorboard/webapp/metrics/store/metrics_selectors_test.ts)
- [tensorboard/webapp/metrics/store/metrics_types.ts](tensorboard/webapp/metrics/store/metrics_types.ts)
- [tensorboard/webapp/metrics/testing.ts](tensorboard/webapp/metrics/testing.ts)
- [tensorboard/webapp/metrics/views/main_view/BUILD](tensorboard/webapp/metrics/views/main_view/BUILD)
- [tensorboard/webapp/metrics/views/main_view/common_selectors.ts](tensorboard/webapp/metrics/views/main_view/common_selectors.ts)
- [tensorboard/webapp/metrics/views/main_view/common_selectors_test.ts](tensorboard/webapp/metrics/views/main_view/common_selectors_test.ts)
- [tensorboard/webapp/metrics/views/main_view/main_view_module.ts](tensorboard/webapp/metrics/views/main_view/main_view_module.ts)
- [tensorboard/webapp/metrics/views/right_pane/right_pane_test.ts](tensorboard/webapp/metrics/views/right_pane/right_pane_test.ts)
- [tensorboard/webapp/metrics/views/right_pane/settings_view_component.ng.html](tensorboard/webapp/metrics/views/right_pane/settings_view_component.ng.html)
- [tensorboard/webapp/metrics/views/right_pane/settings_view_component.scss](tensorboard/webapp/metrics/views/right_pane/settings_view_component.scss)
- [tensorboard/webapp/metrics/views/right_pane/settings_view_component.ts](tensorboard/webapp/metrics/views/right_pane/settings_view_component.ts)
- [tensorboard/webapp/metrics/views/right_pane/settings_view_container.ts](tensorboard/webapp/metrics/views/right_pane/settings_view_container.ts)
- [tensorboard/webapp/runs/actions/runs_actions.ts](tensorboard/webapp/runs/actions/runs_actions.ts)
- [tensorboard/webapp/runs/store/BUILD](tensorboard/webapp/runs/store/BUILD)
- [tensorboard/webapp/runs/store/runs_reducers.ts](tensorboard/webapp/runs/store/runs_reducers.ts)
- [tensorboard/webapp/runs/store/runs_reducers_test.ts](tensorboard/webapp/runs/store/runs_reducers_test.ts)
- [tensorboard/webapp/runs/store/runs_selectors.ts](tensorboard/webapp/runs/store/runs_selectors.ts)
- [tensorboard/webapp/runs/store/runs_selectors_test.ts](tensorboard/webapp/runs/store/runs_selectors_test.ts)
- [tensorboard/webapp/runs/store/runs_types.ts](tensorboard/webapp/runs/store/runs_types.ts)
- [tensorboard/webapp/runs/store/testing.ts](tensorboard/webapp/runs/store/testing.ts)
- [tensorboard/webapp/runs/store/utils.ts](tensorboard/webapp/runs/store/utils.ts)
- [tensorboard/webapp/runs/store/utils_test.ts](tensorboard/webapp/runs/store/utils_test.ts)
- [tensorboard/webapp/runs/types.ts](tensorboard/webapp/runs/types.ts)
- [tensorboard/webapp/widgets/data_table/types.ts](tensorboard/webapp/widgets/data_table/types.ts)

</details>



This document explains how TensorBoard uses NgRx for state management. It covers the architecture of the state system, key state slices, state access patterns, and data flow. For information on the Angular app structure, see [Angular App Structure](#5.1). For information on how routing works with state management, see [Routing and Navigation](#5.5).

## Overview

TensorBoard uses the NgRx library to implement a centralized state management system following the Redux pattern. NgRx provides a predictable state container that helps manage complex application state in a maintainable way through:

1. A single source of truth (the Store)
2. Unidirectional data flow
3. Immutable state changes through pure functions (Reducers)
4. Reactive state access through Selectors

The NgRx pattern helps TensorBoard handle complex state requirements such as:
- Coordination between visualization components
- Persistent visualization settings
- URL-based state serialization for sharing dashboards
- Feature flag management

```mermaid
graph TD
    subgraph "Angular Component Tree"
        Component1["Component"]
        Component2["Component"]
        Component3["Component"]
    end

    subgraph "NgRx Store"
        Store["Store: State Tree"]
        
        subgraph "Feature States"
            Metrics["Metrics State"]
            Runs["Runs State"]
            FeatureFlags["FeatureFlags State"]
            Routing["Routing State"]
        end
    end

    subgraph "Side Effects"
        API["HTTP APIs / Backend"]
        LocalStorage["Local Storage"]
        URL["URL State"]
    end
    
    Component1 -->|"dispatch(action)"| Store
    Component2 -->|"dispatch(action)"| Store
    Component3 -->|"dispatch(action)"| Store
    
    Store -->|"select(state)"| Component1
    Store -->|"select(state)"| Component2
    Store -->|"select(state)"| Component3
    
    Store -->|"Effects"| API
    API -->|"Actions"| Store
    
    Store -->|"Effects"| LocalStorage
    LocalStorage -->|"Actions"| Store
    
    Store -->|"Effects"| URL
    URL -->|"Actions"| Store
```

Sources:
- [tensorboard/webapp/metrics/store/metrics_reducers.ts:1-507]()
- [tensorboard/webapp/metrics/store/metrics_types.ts:1-293]()
- [tensorboard/webapp/runs/store/runs_reducers.ts:1-498]()

## Key State Slices

TensorBoard's store is composed of several feature states, each responsible for a different aspect of the application:

### Metrics State

The Metrics state is structured using `MetricsNamespacedState` and `MetricsNonNamespacedState` types, managed by the `createNamespaceContextedState` helper. The namespaced state varies by route/experiment, while non-namespaced state persists across routes.

**MetricsNamespacedState** (route-specific):
- `tagMetadataLoadState`: Load state for tag metadata
- `tagMetadata`: Tag metadata including scalars, histograms, and images
- `cardList`: List of non-pinned card IDs
- `cardToPinnedCopy`: Map from original cards to pinned copies
- `cardMetadataMap`: Metadata for all cards
- `cardStateMap`: Individual card state (view box, time selection, etc.)
- `linkedTimeSelection`: Time selection state for linked time mode

**MetricsNonNamespacedState** (persists across routes):
- `timeSeriesData`: Actual time series data for scalars, histograms, images
- `settings`: Default metrics settings
- `settingOverrides`: User-overridden settings
- `visibleCardMap`: Map of visible cards for viewport tracking

```mermaid
graph TD
    subgraph "Metrics State Architecture"
        MetricsState[MetricsState]
        
        subgraph "Namespaced (Route-Specific)"
            TagMetadataLoadState["tagMetadataLoadState: LoadState"]
            TagMetadata["tagMetadata: TagMetadata"]
            CardList["cardList: NonPinnedCardId[]"]
            CardMetadataMap["cardMetadataMap: CardMetadataMap"]
            CardStateMap["cardStateMap: CardStateMap"]
            CardToPinnedCopy["cardToPinnedCopy: CardToPinnedCard"]
            PinnedCardToOriginal["pinnedCardToOriginal: PinnedCardToCard"]
            LinkedTimeSelection["linkedTimeSelection: TimeSelection | null"]
        end
        
        subgraph "Non-Namespaced (Global)"
            TimeSeriesData["timeSeriesData: TimeSeriesData"]
            Settings["settings: MetricsSettings"]
            SettingOverrides["settingOverrides: Partial<MetricsSettings>"]
            VisibleCardMap["visibleCardMap: Map<ElementId, CardId>"]
            IsSettingsPaneOpen["isSettingsPaneOpen: boolean"]
        end
        
        MetricsState --> TagMetadataLoadState
        MetricsState --> TagMetadata
        MetricsState --> CardList
        MetricsState --> CardMetadataMap
        MetricsState --> CardStateMap
        MetricsState --> CardToPinnedCopy
        MetricsState --> PinnedCardToOriginal
        MetricsState --> LinkedTimeSelection
        
        MetricsState --> TimeSeriesData
        MetricsState --> Settings
        MetricsState --> SettingOverrides
        MetricsState --> VisibleCardMap
        MetricsState --> IsSettingsPaneOpen
    end
```

Sources:
- [tensorboard/webapp/metrics/store/metrics_types.ts:180-218]()
- [tensorboard/webapp/metrics/store/metrics_types.ts:252-268]()
- [tensorboard/webapp/metrics/store/metrics_types.ts:270-273]()
- [tensorboard/webapp/metrics/store/metrics_reducers.ts:230-507]()

### Runs State

The Runs state is split into `RunsDataState` and `RunsUiState`, managed by separate reducers that are combined. The data state tracks experiment run information, while the UI state manages user interface concerns.

**RunsDataNamespacedState** (route-specific):
- `runColorOverrideForGroupBy`: User color overrides for runs
- `defaultRunColorIdForGroupBy`: Default color assignments
- `groupKeyToColorId`: Map from group names to color IDs
- `initialGroupBy`: Initial grouping configuration
- `userSetGroupByKey`: User-selected grouping key
- `regexFilter`: Regular expression filter for runs

**RunsDataNonNamespacedState** (global):
- `runIds`: Map from experiment IDs to run IDs
- `runIdToExpId`: Map from run IDs to experiment IDs
- `runMetadata`: Run metadata indexed by run ID
- `runsLoadState`: Load state for each experiment

**RunsUiState** (namespaced):
- `selectionState`: Map of run selection states
- `runsTableHeaders`: Column headers for the runs table
- `sortingInfo`: Current sorting configuration

```mermaid
graph TD
    subgraph "Runs State Architecture"
        RunsState[RunsState]
        
        subgraph "Data State (Namespaced)"
            RunColorOverrideForGroupBy["runColorOverrideForGroupBy: Map<string, string>"]
            DefaultRunColorIdForGroupBy["defaultRunColorIdForGroupBy: Map<string, number>"]
            GroupKeyToColorId["groupKeyToColorId: Map<string, number>"]
            InitialGroupBy["initialGroupBy: GroupBy"]
            UserSetGroupByKey["userSetGroupByKey: GroupByKey | null"]
            RegexFilter["regexFilter: string"]
        end
        
        subgraph "Data State (Non-Namespaced)"
            RunIds["runIds: Record<ExperimentId, RunId[]>"]
            RunIdToExpId["runIdToExpId: Record<RunId, ExperimentId>"]
            RunMetadata["runMetadata: Record<RunId, Run>"]
            RunsLoadState["runsLoadState: Record<ExperimentId, LoadState>"]
        end
        
        subgraph "UI State (Namespaced)"
            SelectionState["selectionState: Map<RunId, boolean>"]
            RunsTableHeaders["runsTableHeaders: ColumnHeader[]"]
            SortingInfo["sortingInfo: SortingInfo"]
        end
        
        RunsState --> RunColorOverrideForGroupBy
        RunsState --> DefaultRunColorIdForGroupBy
        RunsState --> GroupKeyToColorId
        RunsState --> InitialGroupBy
        RunsState --> UserSetGroupByKey
        RunsState --> RegexFilter
        
        RunsState --> RunIds
        RunsState --> RunIdToExpId
        RunsState --> RunMetadata
        RunsState --> RunsLoadState
        
        RunsState --> SelectionState
        RunsState --> RunsTableHeaders
        RunsState --> SortingInfo
    end
```

Sources:
- [tensorboard/webapp/runs/store/runs_types.ts:26-39]()
- [tensorboard/webapp/runs/store/runs_types.ts:75-97]()
- [tensorboard/webapp/runs/store/runs_reducers.ts:43-80]()
- [tensorboard/webapp/runs/store/runs_reducers.ts:325-392]()

### Feature Flags State

The Feature Flags state manages application features that can be toggled:

- Default feature flags
- User-overridden flags
- Feature flag metadata

```mermaid
graph TD
    subgraph "Feature Flags State Structure"
        FFState["FeatureFlagState"]
        DefaultFlags["defaultFlags: FeatureFlags"]
        FlagOverrides["flagOverrides: Partial<FeatureFlags>"]
        Metadata["metadata: FeatureFlagMetadataMapType"]
        IsLoaded["isFeatureFlagsLoaded: boolean"]
        
        FFState --> DefaultFlags
        FFState --> FlagOverrides
        FFState --> Metadata
        FFState --> IsLoaded
    end
```

Sources:
- [tensorboard/webapp/feature_flag/types.ts:16-57]()
- [tensorboard/webapp/feature_flag/store/feature_flag_metadata.ts:15-149]()
- [tensorboard/webapp/feature_flag/store/feature_flag_selectors.ts:15-70]()

## Namespaced vs Non-Namespaced State

TensorBoard uses a pattern of separating state into namespaced and non-namespaced portions:

- **Namespaced state**: State that differs between routes/experiments
- **Non-namespaced state**: State that persists across all routes/experiments

```mermaid
flowchart LR
    subgraph "State Management Pattern"
        direction LR
        
        subgraph "Experiment A"
            ExperimentA["Experiment A Route"] --> NamespacedA["Namespaced State A"]
        end
        
        subgraph "Experiment B"
            ExperimentB["Experiment B Route"] --> NamespacedB["Namespaced State B"]
        end
        
        subgraph "Shared State"
            NonNamespaced["Non-Namespaced State"]
        end
        
        NamespacedA -.-> NonNamespaced
        NamespacedB -.-> NonNamespaced
    end
```

This is implemented using the `createNamespaceContextedState` helper function, which creates a reducer that maintains separate namespaced slices for each route/experiment while keeping the non-namespaced state shared. The function takes three parameters:
1. **Namespaced initial state**: State that differs between routes
2. **Non-namespaced initial state**: State that persists across routes  
3. **onNavigated callback**: Function called when routes change

For example, in the metrics store:
```typescript
const {initialState, reducers: namespaceContextedReducer} = 
  createNamespaceContextedState<MetricsNamespacedState, MetricsNonNamespacedState>(
    namespacedInitialState,
    nonNamespacedInitialState,
    (state, oldRoute, newRoute) => {
      // Handle route changes
      if (!areSameRouteKindAndExperiments(oldRoute, newRoute)) {
        return {
          ...state,
          tagMetadataLoadState: {
            state: DataLoadState.NOT_LOADED,
            lastLoadedTimeInMs: null,
          },
          // Reset other namespaced state
        };
      }
      return state;
    }
  );
```

Sources:
- [tensorboard/webapp/metrics/store/metrics_reducers.ts:230-507]()
- [tensorboard/webapp/app_routing/namespaced_state_reducer_helper.ts]()
- [tensorboard/webapp/runs/store/runs_reducers.ts:43-80]()

## Actions and Reducers

TensorBoard uses NgRx actions to trigger state changes and reducers to implement those changes:

### Actions

Actions are created using NgRx's `createAction` function and often include payload data. TensorBoard uses descriptive action names that follow the pattern `[Feature] Description`:

```mermaid
graph TD
    subgraph "Metrics Actions by Category"
        subgraph "Data Loading Actions"
            A1["metricsTagMetadataRequested"]
            A2["metricsTagMetadataLoaded"]
            A3["metricsTagMetadataFailed"]
            A4["multipleTimeSeriesRequested"]
            A5["fetchTimeSeriesLoaded"]
            A6["fetchTimeSeriesFailed"]
        end
        
        subgraph "UI State Actions"
            B1["metricsCardStateUpdated"]
            B2["metricsCardFullSizeToggled"]
            B3["cardStepSliderChanged"]
            B4["cardVisibilityChanged"]
            B5["cardPinStateToggled"]
        end
        
        subgraph "Settings Actions"
            C1["metricsChangeScalarSmoothing"]
            C2["metricsChangeTooltipSort"]
            C3["metricsToggleIgnoreOutliers"]
            C4["metricsChangeXAxisType"]
            C5["metricsChangeCardWidth"]
        end
        
        subgraph "Time Selection Actions"
            D1["timeSelectionChanged"]
            D2["linkedTimeToggled"]
            D3["stepSelectorToggled"]
            D4["rangeSelectionToggled"]
        end
    end
```

Key action patterns:
- **Request/Success/Failure**: `metricsTagMetadataRequested`, `metricsTagMetadataLoaded`, `metricsTagMetadataFailed`
- **Toggle actions**: `metricsCardFullSizeToggled`, `linkedTimeToggled`
- **Change actions**: `metricsChangeScalarSmoothing`, `timeSelectionChanged`
- **State update actions**: `metricsCardStateUpdated`, `cardVisibilityChanged`

Sources:
- [tensorboard/webapp/metrics/actions/index.ts:40-290]()

### Reducers

Reducers are pure functions that transform state based on actions. TensorBoard uses NgRx's `createReducer` and `on` functions to define reducers. The main metrics reducer handles multiple action types:

```mermaid
flowchart TD
    subgraph "Metrics Reducer Structure"
        CreateReducer["createReducer(initialState, ...)"]
        
        subgraph "Action Handlers"
            H1["on(stateRehydratedFromUrl, ...)"]
            H2["on(persistentSettingsLoaded, ...)"]
            H3["on(metricsTagMetadataRequested, ...)"]
            H4["on(metricsTagMetadataLoaded, ...)"]
            H5["on(metricsCardStateUpdated, ...)"]
            H6["on(multipleTimeSeriesRequested, ...)"]
            H7["on(fetchTimeSeriesLoaded, ...)"]
            H8["on(cardStepSliderChanged, ...)"]
            H9["on(cardPinStateToggled, ...)"]
        end
        
        subgraph "State Transformations"
            T1["Build card metadata list"]
            T2["Update time series data"]
            T3["Handle pinned cards"]
            T4["Normalize step indices"]
            T5["Update settings"]
        end
        
        CreateReducer --> H1
        CreateReducer --> H2
        CreateReducer --> H3
        CreateReducer --> H4
        CreateReducer --> H5
        CreateReducer --> H6
        CreateReducer --> H7
        CreateReducer --> H8
        CreateReducer --> H9
        
        H4 --> T1
        H6 --> T2
        H9 --> T3
        H7 --> T4
        H2 --> T5
    end
```

Key reducer patterns:
- **Data loading**: `metricsTagMetadataLoaded` builds `cardMetadataList` and updates `cardMetadataMap`
- **State hydration**: `stateRehydratedFromUrl` restores state from URL parameters
- **Time series updates**: `fetchTimeSeriesLoaded` updates `timeSeriesData` and normalizes step indices
- **Pin management**: `cardPinStateToggled` manages pinned card mappings
- **Settings updates**: Actions like `metricsChangeScalarSmoothing` update `settingOverrides`

Sources:
- [tensorboard/webapp/metrics/store/metrics_reducers.ts:511-1107]()
- [tensorboard/webapp/metrics/store/metrics_reducers.ts:692-774]()
- [tensorboard/webapp/runs/store/runs_reducers.ts:82-318]()

## Selectors

TensorBoard uses selectors to extract and transform data from the store. Selectors are memoized functions that efficiently access state and compute derived data.

```mermaid
graph TD
    subgraph "Selector Architecture"
        FeatureSelector["createFeatureSelector<MetricsState>(METRICS_FEATURE_KEY)"]
        
        subgraph "Basic Selectors"
            S1["getMetricsTagMetadataLoadState"]
            S2["getMetricsTagMetadata"]
            S3["getCardMetadataMap"]
            S4["getCardStateMap"]
            S5["getCardIds"]
        end
        
        subgraph "Entity Selectors"
            E1["getCardMetadata(state, cardId)"]
            E2["getCardTimeSeries(state, cardId)"]
            E3["getCardLoadState(state, cardId)"]
            E4["getCardStepIndexMetaData(state, cardId)"]
        end
        
        subgraph "Memoized Selectors"
            M1["getLoadableTimeSeries(cardMetadata)"]
            M2["getMetricsCardRangeSelectionEnabled(cardId)"]
            M3["getColumnHeadersForCard(cardId)"]
            M4["getGroupedHeadersForCard(cardId)"]
        end
        
        FeatureSelector --> S1
        FeatureSelector --> S2
        FeatureSelector --> S3
        FeatureSelector --> S4
        FeatureSelector --> S5
        
        S3 --> E1
        S1 --> E2
        S1 --> E3
        S1 --> E4
        
        E1 --> M1
        S4 --> M2
        M2 --> M3
        M3 --> M4
    end
```

Key selector patterns used in TensorBoard:

1. **Feature selectors**: `createFeatureSelector<MetricsState>(METRICS_FEATURE_KEY)` accesses top-level feature states
2. **Entity selectors**: `getCardMetadata(state, cardId)` access specific entities by ID
3. **Parameterized selectors**: Use `memoize()` to create selectors that filter state based on parameters
4. **Composed selectors**: `getMetricsCardTimeSelection` combines multiple selectors to compute complex derived state
5. **Memoized factory selectors**: `getLoadableTimeSeries(cardMetadata)` creates memoized selectors for specific card metadata

Example of a memoized selector factory:
```typescript
export const getLoadableTimeSeries = memoize((cardMetadata: CardMetadata) => {
  return createSelector(
    (state: MetricsState): MetricsState => state,
    (state: MetricsState): DeepReadonly<RunToSeries> | null => {
      const {plugin, tag, sample} = cardMetadata;
      const loadable = storeUtils.getTimeSeriesLoadable(
        state.timeSeriesData, plugin, tag, sample
      );
      return loadable ? loadable.runToSeries : null;
    }
  );
});
```

Sources:
- [tensorboard/webapp/metrics/store/metrics_selectors.ts:56-57]()
- [tensorboard/webapp/metrics/store/metrics_selectors.ts:118-133]()
- [tensorboard/webapp/metrics/store/metrics_selectors.ts:503-520]()
- [tensorboard/webapp/runs/store/runs_selectors.ts:37-89]()

## Data Flow

The data flow in TensorBoard's NgRx implementation follows this pattern:

```mermaid
sequenceDiagram
    participant C as Component
    participant D as Dispatcher
    participant S as Store
    participant R as Reducer
    participant SE as Selector
    participant E as Effect
    participant A as API

    C->>D: dispatch(action)
    D->>S: send action to store
    S->>R: invoke reducer
    R->>S: return new state
    S->>SE: notify selectors
    SE->>C: emit new data
    
    D->>E: action reaches effect
    E->>A: make API call
    A->>E: API response
    E->>D: dispatch new action
```

Example: Loading tag metadata:

1. Component dispatches `metricsTagMetadataRequested`
2. Effect makes API call to fetch metadata
3. On success, effect dispatches `metricsTagMetadataLoaded` with data
4. Reducer calls `buildCardMetadataList()` to process metadata
5. Reducer updates `cardMetadataMap`, `cardList`, and `tagGroupExpanded`
6. Selectors like `getNonEmptyCardIdsWithMetadata` emit new data to components

The `metricsTagMetadataLoaded` reducer performs several key operations:
- Builds `cardMetadataList` from tag metadata using `buildCardMetadataList()`
- Creates `cardMetadataMap` and `cardList` from the metadata
- Handles pinned card mappings with `generateNextPinnedCardMappings()`
- Resolves imported pinned cards with `buildOrReturnStateWithUnresolvedImportedPins()`
- Updates tag group expansion state for the first two groups

Sources:
- [tensorboard/webapp/metrics/store/metrics_reducers.ts:692-774]()
- [tensorboard/webapp/metrics/store/metrics_reducers.ts:85-133]()
- [tensorboard/webapp/metrics/effects/index.ts]()

## Feature Flag Management

TensorBoard has a sophisticated feature flag system implemented with NgRx. This allows for:

1. Default feature configurations
2. Query parameter overrides
3. User preference overrides
4. Browser-specific settings (like dark mode)

```mermaid
graph TD
    subgraph "Feature Flag Data Flow"
        URL["URL Query Parameters"] --> |"parseOverrides"| FF["Feature Flag Store"]
        LocalStorage["Local Storage"] --> |"loadOverrides"| FF
        MediaQuery["Media Queries"] --> |"detectSettings"| FF
        
        FF --> |"getFeatureFlags"| Components["Components"]
        FF --> |"getFeatureFlag(name)"| FeatureSpecific["Feature-Specific Components"]
        
        FF --> |"persistOverrides"| LocalStorage
    end
```

Sources:
- [tensorboard/webapp/feature_flag/store/feature_flag_metadata.ts:64-133]()
- [tensorboard/webapp/feature_flag/store/feature_flag_selectors.ts:35-101]()
- [tensorboard/webapp/webapp_data_source/tb_feature_flag_data_source.ts:29-57]()

## URL State Serialization

TensorBoard implements state serialization to URLs, allowing users to share dashboard configurations:

```mermaid
flowchart LR
    subgraph "URL State Serialization"
        URL["Browser URL"] --> |"stateRehydratedFromUrl"| Store["NgRx Store"]
        Store --> |"serializeStateToQueryParams"| URL
        
        subgraph "Serializable State"
            Metrics["Metrics Settings"]
            RunSelection["Run Selection"]
            CardPins["Pinned Cards"]
            TimeSelection["Time Selection"]
        end
        
        Metrics --- Store
        RunSelection --- Store
        CardPins --- Store
        TimeSelection --- Store
    end
```

The URL serialization pattern:
1. Browser navigation events trigger `stateRehydratedFromUrl` action
2. Reducers handle this action to update state from URL parameters
3. State changes that should be reflected in the URL trigger serialization

Sources:
- [tensorboard/webapp/metrics/store/metrics_reducers.ts:513-593]()
- [tensorboard/webapp/runs/store/runs_reducers.ts:102-135]()
- [tensorboard/webapp/app_routing/actions.ts]()

## Component Integration

Components interact with the NgRx store through the `Store` service using the container/presentation pattern:

```mermaid
graph TD
    subgraph "Container-Presentation Pattern"
        subgraph "Container Component"
            Container["SettingsViewContainer"]
            Selectors["Observable selectors"]
            Dispatchers["Action dispatchers"]
            
            Sel1["scalarSmoothing$ = store.select(getMetricsScalarSmoothing)"]
            Sel2["tooltipSort$ = store.select(getMetricsTooltipSort)"]
            Sel3["ignoreOutliers$ = store.select(getMetricsIgnoreOutliers)"]
            
            Disp1["onScalarSmoothingChanged(smoothing)"]
            Disp2["onTooltipSortChanged(sort)"]
            Disp3["onIgnoreOutliersChanged()"]
            
            Container --> Selectors
            Container --> Dispatchers
            Selectors --> Sel1
            Selectors --> Sel2
            Selectors --> Sel3
            Dispatchers --> Disp1
            Dispatchers --> Disp2
            Dispatchers --> Disp3
        end
        
        subgraph "Presentation Component"
            Presentation["SettingsViewComponent"]
            Inputs["@Input properties"]
            Outputs["@Output events"]
            
            In1["@Input() scalarSmoothing: number"]
            In2["@Input() tooltipSort: TooltipSort"]
            In3["@Input() ignoreOutliers: boolean"]
            
            Out1["@Output() scalarSmoothingChanged: EventEmitter<number>"]
            Out2["@Output() tooltipSortChanged: EventEmitter<TooltipSort>"]
            Out3["@Output() ignoreOutliersChanged: EventEmitter<void>"]
            
            Presentation --> Inputs
            Presentation --> Outputs
            Inputs --> In1
            Inputs --> In2
            Inputs --> In3
            Outputs --> Out1
            Outputs --> Out2
            Outputs --> Out3
        end
        
        Sel1 --> In1
        Sel2 --> In2
        Sel3 --> In3
        
        Out1 --> Disp1
        Out2 --> Disp2
        Out3 --> Disp3
    end
```

Container components handle store interactions:
- **Selectors**: `store.select(getMetricsScalarSmoothing)` provides reactive data streams
- **Dispatchers**: Methods like `onScalarSmoothingChanged()` dispatch actions to the store
- **Template binding**: Container templates bind observables to presentation component inputs

Presentation components are pure and stateless:
- **Inputs**: Receive data from container via `@Input` properties
- **Outputs**: Emit events to container via `@Output` EventEmitters
- **No store access**: Never directly interact with the NgRx store

Example container method:
```typescript
onScalarSmoothingChanged(smoothing: number) {
  this.store.dispatch(metricsChangeScalarSmoothing({smoothing}));
}
```

Sources:
- [tensorboard/webapp/metrics/views/right_pane/settings_view_container.ts:49-169]()
- [tensorboard/webapp/metrics/views/right_pane/settings_view_component.ts:57-198]()

## Testing State Management

TensorBoard has a comprehensive testing strategy for NgRx state management:

1. **Reducer tests**: Verify state transitions are correct
2. **Selector tests**: Ensure data extraction works as expected
3. **Effect tests**: Test async operations and side effects
4. **Integration tests**: Verify store-component interactions

Example selector test pattern:

```
describe('getCardMetadata', () => {
  it('returns card metadata', () => {
    const state = appStateFromMetricsState(
      buildMetricsState({
        cardMetadataMap: {
          '<card_id>': {
            plugin: PluginType.SCALARS,
            tag: 'tagA',
            runId: null,
          },
        },
      })
    );
    expect(selectors.getCardMetadata(state, '<card_id>')).toEqual({...});
  });
});
```

Sources:
- [tensorboard/webapp/metrics/store/metrics_reducers_test.ts:78-207]()
- [tensorboard/webapp/metrics/store/metrics_selectors_test.ts:225-254]()
- [tensorboard/webapp/runs/store/runs_reducers_test.ts:131-245]()

## Summary

TensorBoard's state management system with NgRx provides a robust foundation for managing complex application state. The combination of the Store, Actions, Reducers, Selectors, and Effects creates a predictable, maintainable data flow that powers TensorBoard's visualization components.

Key benefits of this approach include:
1. Clear separation of concerns between UI and data management
2. Predictable state updates through pure functions
3. Efficient reactivity through memoized selectors
4. Testable state management code
5. URL-based state serialization for sharing

Sources:
- [tensorboard/webapp/metrics/store/metrics_types.ts:1-293]()
- [tensorboard/webapp/runs/store/runs_types.ts:1-100]()
- [tensorboard/webapp/feature_flag/types.ts:16-57]()

---

# Page: Metrics Dashboard

# Metrics Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/webapp/metrics/views/card_renderer/BUILD](tensorboard/webapp/metrics/views/card_renderer/BUILD)
- [tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.ng.html](tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.ng.html)
- [tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.scss](tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.scss)
- [tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.ts](tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.ts)
- [tensorboard/webapp/metrics/views/card_renderer/scalar_card_container.ts](tensorboard/webapp/metrics/views/card_renderer/scalar_card_container.ts)
- [tensorboard/webapp/metrics/views/card_renderer/scalar_card_data_table.ng.html](tensorboard/webapp/metrics/views/card_renderer/scalar_card_data_table.ng.html)
- [tensorboard/webapp/metrics/views/card_renderer/scalar_card_data_table.ts](tensorboard/webapp/metrics/views/card_renderer/scalar_card_data_table.ts)
- [tensorboard/webapp/metrics/views/card_renderer/scalar_card_test.ts](tensorboard/webapp/metrics/views/card_renderer/scalar_card_test.ts)
- [tensorboard/webapp/widgets/data_table/BUILD](tensorboard/webapp/widgets/data_table/BUILD)
- [tensorboard/webapp/widgets/data_table/data_table_component.ng.html](tensorboard/webapp/widgets/data_table/data_table_component.ng.html)
- [tensorboard/webapp/widgets/data_table/data_table_component.scss](tensorboard/webapp/widgets/data_table/data_table_component.scss)
- [tensorboard/webapp/widgets/data_table/data_table_component.ts](tensorboard/webapp/widgets/data_table/data_table_component.ts)
- [tensorboard/webapp/widgets/data_table/data_table_module.ts](tensorboard/webapp/widgets/data_table/data_table_module.ts)
- [tensorboard/webapp/widgets/data_table/data_table_test.ts](tensorboard/webapp/widgets/data_table/data_table_test.ts)

</details>



## Purpose and Scope

The Metrics Dashboard is TensorBoard's primary visualization interface for displaying time series scalar metrics, line charts, and tabular data. It renders individual metric cards that contain interactive visualizations, data tables, and controls for filtering, sorting, and time selection. This document covers the Angular-based frontend components that implement the dashboard's card-based visualization system.

For information about the backend data processing that feeds the dashboard, see [Data Processing Pipeline](#3). For details about the NgRx state management system, see [State Management with NgRx](#5.2).

## Architecture Overview

The Metrics Dashboard operates as a collection of metric cards, each responsible for visualizing a specific scalar metric. The dashboard integrates with TensorBoard's broader frontend architecture through Angular components and NgRx state management.

```mermaid
graph TB
    MetricsDashboard["MetricsDashboard"]
    CardRenderer["CardRenderer"]
    ScalarCardContainer["ScalarCardContainer"]
    ScalarCardComponent["ScalarCardComponent"]
    ScalarCardDataTable["ScalarCardDataTable"]
    LineChart["LineChart"]
    DataTableComponent["DataTableComponent"]
    
    MetricsDashboard --> CardRenderer
    CardRenderer --> ScalarCardContainer
    ScalarCardContainer --> ScalarCardComponent
    ScalarCardComponent --> ScalarCardDataTable
    ScalarCardComponent --> LineChart
    ScalarCardDataTable --> DataTableComponent
    
    NgRxStore["NgRx Store"]
    DataProvider["DataProvider"]
    
    ScalarCardContainer --> NgRxStore
    NgRxStore --> DataProvider
```

**Sources:** [tensorboard/webapp/metrics/views/card_renderer/scalar_card_container.ts:1-788](), [tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.ts:1-312]()

## Component Hierarchy

The dashboard follows a layered component architecture where each layer has specific responsibilities:

### Container Layer
The `ScalarCardContainer` serves as the smart component that manages data fetching, state subscriptions, and business logic.

```mermaid
graph TB
    ScalarCardContainer["ScalarCardContainer<br/>(Smart Component)"]
    
    StoreSelectors["Store Selectors"]
    DataObservables["Data Observables"]
    EventHandlers["Event Handlers"]
    
    ScalarCardContainer --> StoreSelectors
    ScalarCardContainer --> DataObservables
    ScalarCardContainer --> EventHandlers
    
    StoreSelectors --> getCardTimeSeries
    StoreSelectors --> getCardLoadState
    StoreSelectors --> getMetricsXAxisType
    StoreSelectors --> getCurrentRouteRunSelection
    
    DataObservables --> dataSeries$
    DataObservables --> chartMetadataMap$
    DataObservables --> loadState$
    DataObservables --> columnHeaders$
    
    EventHandlers --> onFullSizeToggle
    EventHandlers --> onTimeSelectionChanged
    EventHandlers --> onDataTableSorting
```

**Sources:** [tensorboard/webapp/metrics/views/card_renderer/scalar_card_container.ts:335-646]()

### Presentation Layer
The `ScalarCardComponent` handles rendering and user interactions without direct state management.

```mermaid
graph TB
    ScalarCardComponent["ScalarCardComponent<br/>(Presentation Component)"]
    
    Inputs["Component Inputs"]
    Outputs["Component Outputs"]
    ChildComponents["Child Components"]
    
    ScalarCardComponent --> Inputs
    ScalarCardComponent --> Outputs
    ScalarCardComponent --> ChildComponents
    
    Inputs --> dataSeries
    Inputs --> chartMetadataMap
    Inputs --> loadState
    Inputs --> columnHeaders
    
    Outputs --> onFullSizeToggle
    Outputs --> onTimeSelectionChanged
    Outputs --> onDataTableSorting
    
    ChildComponents --> LineChartComponent
    ChildComponents --> ScalarCardDataTable
    ChildComponents --> CardFobController
```

**Sources:** [tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.ts:85-311]()

## Scalar Card Implementation

The scalar card is the primary visualization component for time series metrics, consisting of a line chart and optional data table.

### Data Processing Pipeline

The container processes raw scalar data through several transformation stages:

```mermaid
graph LR
    RawData["Raw Scalar Data<br/>(RunToSeries)"]
    PartialSeries["Partial Series<br/>(stepSeriesToLineSeries)"]
    PartitionedSeries["Partitioned Series<br/>(partitionSeries)"]
    SmoothedSeries["Smoothed Series<br/>(classicSmoothing)"]
    
    RawData --> PartialSeries
    PartialSeries --> PartitionedSeries
    PartitionedSeries --> SmoothedSeries
    
    XAxisType["XAxisType<br/>(STEP | WALL_TIME | RELATIVE)"]
    ScalarSmoothing["Scalar Smoothing<br/>(0.0 - 1.0)"]
    
    XAxisType --> PartialSeries
    ScalarSmoothing --> SmoothedSeries
```

The transformation occurs in the container's data processing pipeline:

**Sources:** [tensorboard/webapp/metrics/views/card_renderer/scalar_card_container.ts:355-485]()

### Line Chart Integration

The scalar card embeds a `LineChartComponent` with custom formatters and scale types:

```mermaid
graph TB
    ScalarCardComponent --> LineChartComponent
    
    LineChartComponent --> CustomFormatters
    LineChartComponent --> ScaleTypes
    LineChartComponent --> TooltipTemplate
    
    CustomFormatters --> siNumberFormatter
    CustomFormatters --> relativeTimeFormatter
    CustomFormatters --> numberFormatter
    
    ScaleTypes --> LinearScale
    ScaleTypes --> LogScale
    ScaleTypes --> TimeScale
    
    TooltipTemplate --> TooltipData
    TooltipTemplate --> CursorPosition
    TooltipTemplate --> SeriesMetadata
```

**Sources:** [tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.ts:181-191](), [tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.ng.html:112-128]()

### User Interactions

The scalar card supports multiple interaction modes:

- **Full Size Toggle**: Expands card to full width
- **Y-Scale Toggle**: Switches between linear and logarithmic scales  
- **Time Selection**: Allows step-based range selection
- **Data Download**: Exports metric data
- **Pin/Unpin**: Persists card in view

**Sources:** [tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.ts:157-171](), [tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.ng.html:30-104]()

## Data Table Integration

When step-based time selection is active, scalar cards display a data table below the chart showing detailed metric values.

### Data Table Architecture

```mermaid
graph TB
    ScalarCardDataTable["ScalarCardDataTable"]
    DataTableComponent["DataTableComponent<br/>(Generic)"]
    
    ScalarCardDataTable --> DataTableComponent
    
    TableData["TableData Generation"]
    ColumnHeaders["Column Headers"]
    SortingLogic["Sorting Logic"]
    FilteringLogic["Filtering Logic"]
    
    ScalarCardDataTable --> TableData
    ScalarCardDataTable --> ColumnHeaders
    ScalarCardDataTable --> SortingLogic
    DataTableComponent --> FilteringLogic
    
    TableData --> getTimeSelectionTableData
    ColumnHeaders --> extendHeaders
    SortingLogic --> getSortableValue
```

**Sources:** [tensorboard/webapp/metrics/views/card_renderer/scalar_card_data_table.ts:144-316]()

### Column Types

The data table supports multiple column types for different metric aspects:

```mermaid
graph TB
    ColumnTypes["Column Types"]
    
    ColumnTypes --> RUN
    ColumnTypes --> STEP  
    ColumnTypes --> VALUE
    ColumnTypes --> SMOOTHED
    ColumnTypes --> RELATIVE_TIME
    ColumnTypes --> VALUE_CHANGE
    ColumnTypes --> PERCENTAGE_CHANGE
    ColumnTypes --> MIN_VALUE
    ColumnTypes --> MAX_VALUE
    ColumnTypes --> MEAN
    ColumnTypes --> HPARAM
    
    RUN --> "Run name + alias"
    STEP --> "Step number"
    VALUE --> "Raw metric value"
    SMOOTHED --> "Smoothed metric value"
    RELATIVE_TIME --> "Time relative to start"
    VALUE_CHANGE --> "Value difference"
    PERCENTAGE_CHANGE --> "Percentage change"
    MIN_VALUE --> "Minimum in range"
    MAX_VALUE --> "Maximum in range"
    MEAN --> "Mean value in range"
    HPARAM --> "Hyperparameter value"
```

**Sources:** [tensorboard/webapp/metrics/views/card_renderer/scalar_card_data_table.ts:172-291]()

### Generic Data Table Component

The `DataTableComponent` provides reusable table functionality with sorting, filtering, and column management:

```mermaid
graph TB
    DataTableComponent["DataTableComponent"]
    
    Features["Table Features"]
    Events["Table Events"]
    Templates["Template System"]
    
    DataTableComponent --> Features
    DataTableComponent --> Events
    DataTableComponent --> Templates
    
    Features --> SortingSupport
    Features --> ColumnReordering
    Features --> ContextMenus
    Features --> FilterDialogs
    Features --> ColumnSelector
    
    Events --> sortDataBy
    Events --> orderColumns
    Events --> addColumn
    Events --> removeColumn
    Events --> addFilter
    
    Templates --> HeaderTemplate
    Templates --> ContentTemplate
    Templates --> ContextMenuTemplate
    Templates --> FilterModalTemplate
```

**Sources:** [tensorboard/webapp/widgets/data_table/data_table_component.ts:62-415]()

## State Management and Data Flow

The metrics dashboard integrates with TensorBoard's NgRx-based state management system for reactive data flow.

### Observable Data Flow

```mermaid
graph LR
    NgRxStore["NgRx Store"]
    Selectors["Selectors"]
    Container["ScalarCardContainer"]
    Component["ScalarCardComponent"]
    
    NgRxStore --> Selectors
    Selectors --> Container
    Container --> Component
    
    Selectors --> getCardTimeSeries
    Selectors --> getCardLoadState
    Selectors --> getMetricsXAxisType
    Selectors --> getCurrentRouteRunSelection
    
    Container --> dataSeries$
    Container --> chartMetadataMap$
    Container --> loadState$
    Container --> columnHeaders$
    
    Component --> LineChart
    Component --> DataTable
```

**Sources:** [tensorboard/webapp/metrics/views/card_renderer/scalar_card_container.ts:336-646]()

### Action Dispatching

User interactions trigger NgRx actions that update the global state:

```mermaid
graph TB
    UserActions["User Actions"]
    DispatchedActions["Dispatched Actions"]
    StoreUpdates["Store Updates"]
    
    UserActions --> FullSizeToggle
    UserActions --> TimeSelection
    UserActions --> DataTableSorting
    UserActions --> ColumnOrdering
    
    FullSizeToggle --> metricsCardFullSizeToggled
    TimeSelection --> timeSelectionChanged
    DataTableSorting --> sortingDataTable
    ColumnOrdering --> dataTableColumnOrderChanged
    
    DispatchedActions --> metricsCardFullSizeToggled
    DispatchedActions --> timeSelectionChanged
    DispatchedActions --> sortingDataTable
    DispatchedActions --> dataTableColumnOrderChanged
    
    DispatchedActions --> StoreUpdates
```

**Sources:** [tensorboard/webapp/metrics/views/card_renderer/scalar_card_container.ts:695-787]()

## Advanced Features

### Time Selection and Fob Controller

The dashboard supports step-based time selection with interactive fob controllers:

```mermaid
graph TB
    TimeSelection["Time Selection System"]
    
    FobController["ScalarCardFobController"]
    TimeSelectionLogic["Time Selection Logic"]
    LinkedTimeSelection["Linked Time Selection"]
    
    TimeSelection --> FobController
    TimeSelection --> TimeSelectionLogic
    TimeSelection --> LinkedTimeSelection
    
    FobController --> ProspectiveStep
    FobController --> StepSelection
    FobController --> RangeSelection
    
    TimeSelectionLogic --> SinglePoint
    TimeSelectionLogic --> RangeSelection
    TimeSelectionLogic --> Clipping
    
    LinkedTimeSelection --> GlobalTimeSync
    LinkedTimeSelection --> CardTimeSync
```

**Sources:** [tensorboard/webapp/metrics/views/card_renderer/scalar_card_component.ng.html:280-292]()

### Column Customization

The data table supports dynamic column management with drag-and-drop reordering:

```mermaid
graph TB
    ColumnCustomization["Column Customization"]
    
    ColumnSelector["Column Selector"]
    DragDrop["Drag & Drop"]
    ContextMenu["Context Menu"]
    FilterDialog["Filter Dialog"]
    
    ColumnCustomization --> ColumnSelector
    ColumnCustomization --> DragDrop
    ColumnCustomization --> ContextMenu
    ColumnCustomization --> FilterDialog
    
    ColumnSelector --> AvailableColumns
    ColumnSelector --> AddColumn
    
    DragDrop --> ReorderColumns
    DragDrop --> ColumnGroups
    
    ContextMenu --> RemoveColumn
    ContextMenu --> SortColumn
    ContextMenu --> FilterColumn
    
    FilterDialog --> DiscreteFilter
    FilterDialog --> IntervalFilter
```

**Sources:** [tensorboard/webapp/widgets/data_table/data_table_component.ts:179-415]()

---

# Page: Runs Table and Selection

# Runs Table and Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/webapp/core/views/layout_container.scss](tensorboard/webapp/core/views/layout_container.scss)
- [tensorboard/webapp/core/views/layout_container.ts](tensorboard/webapp/core/views/layout_container.ts)
- [tensorboard/webapp/core/views/layout_test.ts](tensorboard/webapp/core/views/layout_test.ts)
- [tensorboard/webapp/runs/views/runs_selector/runs_selector_component.ts](tensorboard/webapp/runs/views/runs_selector/runs_selector_component.ts)
- [tensorboard/webapp/runs/views/runs_table/BUILD](tensorboard/webapp/runs/views/runs_table/BUILD)
- [tensorboard/webapp/runs/views/runs_table/runs_data_table.ng.html](tensorboard/webapp/runs/views/runs_table/runs_data_table.ng.html)
- [tensorboard/webapp/runs/views/runs_table/runs_data_table.scss](tensorboard/webapp/runs/views/runs_table/runs_data_table.scss)
- [tensorboard/webapp/runs/views/runs_table/runs_data_table.ts](tensorboard/webapp/runs/views/runs_table/runs_data_table.ts)
- [tensorboard/webapp/runs/views/runs_table/runs_data_table_test.ts](tensorboard/webapp/runs/views/runs_table/runs_data_table_test.ts)
- [tensorboard/webapp/runs/views/runs_table/runs_group_menu_button_component.ng.html](tensorboard/webapp/runs/views/runs_table/runs_group_menu_button_component.ng.html)
- [tensorboard/webapp/runs/views/runs_table/runs_group_menu_button_component.ts](tensorboard/webapp/runs/views/runs_table/runs_group_menu_button_component.ts)
- [tensorboard/webapp/runs/views/runs_table/runs_group_menu_button_container.ts](tensorboard/webapp/runs/views/runs_table/runs_group_menu_button_container.ts)
- [tensorboard/webapp/runs/views/runs_table/runs_table_container.ts](tensorboard/webapp/runs/views/runs_table/runs_table_container.ts)
- [tensorboard/webapp/runs/views/runs_table/runs_table_test.ts](tensorboard/webapp/runs/views/runs_table/runs_table_test.ts)

</details>



This document covers the runs table and selection system in TensorBoard's Angular frontend. This system provides a tabular interface for viewing, selecting, and managing runs across experiments, including features like filtering, sorting, color assignment, and grouping.

For information about the backend data processing that feeds this table, see [Data Processing Pipeline](#3). For details about state management patterns used here, see [State Management with NgRx](#5.2).

## Overview

The runs table system is built around a container-presenter pattern using Angular and NgRx. The main components work together to provide a rich data table experience for managing TensorBoard runs.

```mermaid
graph TB
    subgraph "Runs Table System"
        RunsTableContainer["RunsTableContainer"]
        RunsDataTable["RunsDataTable"]
        RunsSelectorComponent["RunsSelectorComponent"]
        RunsGroupMenuButton["RunsGroupMenuButtonContainer"]
    end
    
    subgraph "NgRx Store"
        RunsStore["Runs Store"]
        HParamsStore["HParams Store"]
        AppRoutingStore["App Routing Store"]
    end
    
    subgraph "Data Sources"
        FilteredRenderableRuns["getFilteredRenderableRuns"]
        RunsTableHeaders["getGroupedRunsTableHeaders"]
        RunSelection["getCurrentRouteRunSelection"]
        RunColorMap["getRunColorMap"]
    end
    
    subgraph "Actions"
        RunActions["Run Actions"]
        HParamActions["HParam Actions"]
        CoreActions["Core Actions"]
    end
    
    RunsTableContainer --> RunsDataTable
    RunsSelectorComponent --> RunsTableContainer
    RunsDataTable --> RunsGroupMenuButton
    
    RunsTableContainer --> FilteredRenderableRuns
    RunsTableContainer --> RunsTableHeaders
    RunsTableContainer --> RunSelection
    RunsTableContainer --> RunColorMap
    
    FilteredRenderableRuns --> RunsStore
    RunsTableHeaders --> HParamsStore
    RunSelection --> AppRoutingStore
    RunColorMap --> RunsStore
    
    RunsTableContainer --> RunActions
    RunsTableContainer --> HParamActions
    RunsTableContainer --> CoreActions
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_table_container.ts:1-377](), [tensorboard/webapp/runs/views/runs_table/runs_data_table.ts:1-143](), [tensorboard/webapp/runs/views/runs_selector/runs_selector_component.ts:1-46]()

## Core Components

### RunsTableContainer

The `RunsTableContainer` is the main orchestrator component that manages state subscriptions and data transformations for the runs table.

```mermaid
graph TB
    subgraph "RunsTableContainer"
        Constructor["constructor()"]
        NgOnInit["ngOnInit()"]
        DataStreams["Observable Streams"]
        EventHandlers["Event Handlers"]
    end
    
    subgraph "Input Observables"
        FilteredRuns["allRunsTableData$"]
        SortingInfo["sortingInfo$"]
        RegexFilter["regexFilter$"]
        ColumnHeaders["runsColumns$"]
        SelectableColumns["selectableColumns$"]
        ColumnFilters["columnFilters$"]
        LoadingState["loading$"]
    end
    
    subgraph "Output Observables"
        SortedData["sortedRunsTableData$"]
        AlertStream["Alert Stream"]
    end
    
    subgraph "Event Handlers"
        RunSelection["onRunSelectionToggle()"]
        AllSelection["onAllSelectionToggle()"]
        ColorChange["onRunColorChange()"]
        RegexChange["onRegexFilterChange()"]
        ColumnManagement["addColumn(), removeColumn()"]
        FilterManagement["addHparamFilter()"]
    end
    
    Constructor --> DataStreams
    NgOnInit --> SortedData
    NgOnInit --> AlertStream
    
    FilteredRuns --> SortedData
    SortingInfo --> SortedData
    
    EventHandlers --> RunSelection
    EventHandlers --> AllSelection
    EventHandlers --> ColorChange
    EventHandlers --> RegexChange
    EventHandlers --> ColumnManagement
    EventHandlers --> FilterManagement
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_table_container.ts:133-372]()

Key responsibilities include:
- Subscribing to filtered run data via `getFilteredRenderableRuns` selector
- Managing table sorting through `sortTableDataItems` utility
- Handling run selection state changes via `runSelectionToggled` actions
- Coordinating with HParams system for column and filter management
- Dispatching alerts when run count exceeds `MAX_NUM_RUNS_TO_ENABLE_BY_DEFAULT`

### RunsDataTable

The `RunsDataTable` is the presentation component that renders the actual table interface with interactive elements.

```mermaid
graph TB
    subgraph "RunsDataTable Template"
        FilterRow["Filter Row"]
        FilterBar["filterbar"]
        DataTableWrapper["tb-data-table"]
    end
    
    subgraph "Column Types"
        SelectedColumn["selected column"]
        RunColumn["run column"]
        HParamColumns["hparam columns"]
        ColorColumn["color column"]
        ExperimentAlias["experimentAlias column"]
    end
    
    subgraph "Interactive Elements"
        Checkboxes["mat-checkbox"]
        ColorPicker["Color Picker"]
        RegexInput["tb-filter-input"]
        GroupMenu["runs-group-menu-button"]
    end
    
    FilterRow --> RegexInput
    DataTableWrapper --> SelectedColumn
    DataTableWrapper --> RunColumn
    DataTableWrapper --> HParamColumns
    DataTableWrapper --> ColorColumn
    DataTableWrapper --> ExperimentAlias
    
    SelectedColumn --> Checkboxes
    ColorColumn --> ColorPicker
    ColorColumn --> GroupMenu
    ExperimentAlias --> ExperimentAlias
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_data_table.ng.html:1-110](), [tensorboard/webapp/runs/views/runs_table/runs_data_table.ts:75-95]()

The component uses the `extendHeaders` method to add special columns:
- `selected`: Checkbox column for run selection
- `color`: Color picker and grouping controls

## Selection System

### Individual Run Selection

Run selection is managed through checkbox interactions that dispatch `runSelectionToggled` actions.

```mermaid
graph TB
    subgraph "Selection Flow"
        CheckboxClick["Checkbox Click"]
        SelectionClick["selectionClick()"]
        EventEmit["onSelectionToggle.emit()"]
        ContainerHandler["onRunSelectionToggle()"]
        StoreAction["runSelectionToggled action"]
    end
    
    subgraph "Double-Click Handling"
        DoubleClick["Double Click"]
        DblClickHandler["onSelectionDblClick.emit()"]
        ContainerDblClick["onRunSelectionDblClick()"]
        SingleRunAction["singleRunSelected action"]
    end
    
    CheckboxClick --> SelectionClick
    SelectionClick --> EventEmit
    EventEmit --> ContainerHandler
    ContainerHandler --> StoreAction
    
    DoubleClick --> DblClickHandler
    DblClickHandler --> ContainerDblClick
    ContainerDblClick --> SingleRunAction
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_data_table.ts:97-111](), [tensorboard/webapp/runs/views/runs_table/runs_table_container.ts:306-320]()

The selection system differentiates between single and double clicks using `event.detail` to provide different behaviors:
- Single click: Toggle individual run selection
- Double click: Select only that run (deselect all others)

### Bulk Selection

The table header checkbox enables bulk selection of all visible runs.

```mermaid
graph TB
    subgraph "Bulk Selection States"
        AllSelected["allRowsSelected()"]
        SomeSelected["someRowsSelected()"]
        NoneSelected["No Selection"]
    end
    
    subgraph "Checkbox States"
        CheckedState["[checked]"]
        IndeterminateState["[indeterminate]"]
        UncheckedState["Unchecked"]
    end
    
    subgraph "Selection Action"
        HandleSelectAll["handleSelectAll()"]
        EmitToggle["onAllSelectionToggle.emit()"]
        ContainerHandler["onAllSelectionToggle()"]
        PageToggleAction["runPageSelectionToggled"]
    end
    
    AllSelected --> CheckedState
    SomeSelected --> IndeterminateState
    NoneSelected --> UncheckedState
    
    CheckedState --> HandleSelectAll
    IndeterminateState --> HandleSelectAll
    UncheckedState --> HandleSelectAll
    
    HandleSelectAll --> EmitToggle
    EmitToggle --> ContainerHandler
    ContainerHandler --> PageToggleAction
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_data_table.ts:113-124](), [tensorboard/webapp/runs/views/runs_table/runs_table_container.ts:322-328]()

## Filtering and Search

### Regex Filtering

The table provides regex-based filtering for run names through a dedicated input field.

```mermaid
graph TB
    subgraph "Regex Filter Flow"
        FilterInput["tb-filter-input"]
        KeyUpEvent["onFilterKeyUp()"]
        RegexEmit["onRegexFilterChange.emit()"]
        ContainerHandler["onRegexFilterChange()"]
        StoreAction["runSelectorRegexFilterChanged"]
    end
    
    subgraph "Store Integration"
        RegexSelector["getRunSelectorRegexFilter"]
        FilteredRuns["getFilteredRenderableRuns"]
        TableUpdate["Table Data Update"]
    end
    
    FilterInput --> KeyUpEvent
    KeyUpEvent --> RegexEmit
    RegexEmit --> ContainerHandler
    ContainerHandler --> StoreAction
    
    StoreAction --> RegexSelector
    RegexSelector --> FilteredRuns
    FilteredRuns --> TableUpdate
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_data_table.ts:126-129](), [tensorboard/webapp/runs/views/runs_table/runs_table_container.ts:330-332]()

### HParam Filtering

The table integrates with the HParams system to provide column-based filtering for hyperparameters and metrics.

```mermaid
graph TB
    subgraph "HParam Filter Types"
        DiscreteFilter["DiscreteFilter"]
        IntervalFilter["IntervalFilter"]
    end
    
    subgraph "Filter Management"
        AddFilter["addHparamFilter()"]
        FilterDialog["Filter Dialog"]
        HParamAction["dashboardHparamFilterAdded"]
    end
    
    subgraph "Filter Application"
        ColumnFilters["columnFilters$"]
        FilteredData["getFilteredRenderableRuns"]
        TableRender["Table Rendering"]
    end
    
    DiscreteFilter --> AddFilter
    IntervalFilter --> AddFilter
    
    AddFilter --> FilterDialog
    FilterDialog --> HParamAction
    HParamAction --> ColumnFilters
    ColumnFilters --> FilteredData
    FilteredData --> TableRender
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_table_container.ts:360-367](), [tensorboard/webapp/runs/views/runs_table/runs_table_test.ts:187-243]()

## Column Management

### Dynamic Column System

The table supports dynamic addition and removal of hyperparameter and metric columns.

```mermaid
graph TB
    subgraph "Column Operations"
        AddColumn["addColumn()"]
        RemoveColumn["removeColumn()"]
        ReorderColumns["orderColumns()"]
        LoadAllColumns["loadAllColumns()"]
    end
    
    subgraph "Column Configuration"
        SelectableColumns["selectableColumns$"]
        GroupedHeaders["getGroupedRunsTableHeaders"]
        NumColumnsLoaded["numColumnsLoaded$"]
        NumColumnsToLoad["numColumnsToLoad$"]
    end
    
    subgraph "HParam Actions"
        ColumnAdded["dashboardHparamColumnAdded"]
        ColumnRemoved["dashboardHparamColumnRemoved"]
        ColumnReordered["dashboardHparamColumnOrderChanged"]
        LoadAllAction["loadAllDashboardHparams"]
    end
    
    AddColumn --> ColumnAdded
    RemoveColumn --> ColumnRemoved
    ReorderColumns --> ColumnReordered
    LoadAllColumns --> LoadAllAction
    
    SelectableColumns --> GroupedHeaders
    NumColumnsLoaded --> GroupedHeaders
    NumColumnsToLoad --> GroupedHeaders
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_table_container.ts:337-371]()

### Column Types

The table handles different column types through the `ColumnHeaderType` enum:

| Column Type | Description | Implementation |
|-------------|-------------|----------------|
| `RUN` | Run name column | Standard text display |
| `HPARAM` | Hyperparameter column | Value display with filtering |
| `METRIC` | Metric column | Numerical value display |
| `CUSTOM` | Custom column (e.g., experiment alias) | Custom template rendering |
| `COLOR` | Color picker column | Color swatch with picker |

Sources: [tensorboard/webapp/runs/views/runs_table/runs_data_table.ts:53](), [tensorboard/webapp/runs/views/runs_table/runs_data_table.ng.html:51-102]()

## Color Management and Grouping

### Color Assignment

Each run can have a color assigned through the color picker in the rightmost column.

```mermaid
graph TB
    subgraph "Color Picker Flow"
        ColorSwatch["Color Swatch Button"]
        ColorPicker["ngx-color-picker"]
        ColorChange["colorPickerChange"]
        EmitChange["onRunColorChange.emit()"]
        ContainerHandler["onRunColorChange()"]
        StoreAction["runColorChanged"]
    end
    
    subgraph "Color State"
        RunColorMap["getRunColorMap"]
        ColorDisplay["Table Color Display"]
        TrackByFunction["trackByRuns()"]
    end
    
    ColorSwatch --> ColorPicker
    ColorPicker --> ColorChange
    ColorChange --> EmitChange
    EmitChange --> ContainerHandler
    ContainerHandler --> StoreAction
    
    StoreAction --> RunColorMap
    RunColorMap --> ColorDisplay
    ColorDisplay --> TrackByFunction
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_data_table.ng.html:78-89](), [tensorboard/webapp/runs/views/runs_table/runs_table_container.ts:334-336](), [tensorboard/webapp/runs/views/runs_table/runs_data_table.ts:137-141]()

### Group By Controls

The color column header contains a group menu button that allows users to group runs by different criteria.

```mermaid
graph TB
    subgraph "Group By Options"
        ExperimentGroup["EXPERIMENT"]
        RunGroup["RUN"] 
        RegexGroup["REGEX"]
        RegexByExpGroup["REGEX_BY_EXP"]
    end
    
    subgraph "Menu Components"
        GroupMenuButton["runs-group-menu-button"]
        GroupMenuContainer["RunsGroupMenuButtonContainer"]
        GroupMenuComponent["RunsGroupMenuButtonComponent"]
    end
    
    subgraph "Regex Dialog"
        RegexEdit["Regex Edit"]
        RegexDialog["RegexEditDialogContainer"]
    end
    
    GroupMenuButton --> GroupMenuContainer
    GroupMenuContainer --> GroupMenuComponent
    
    ExperimentGroup --> GroupMenuComponent
    RunGroup --> GroupMenuComponent
    RegexGroup --> GroupMenuComponent
    RegexByExpGroup --> GroupMenuComponent
    
    RegexGroup --> RegexEdit
    RegexByExpGroup --> RegexEdit
    RegexEdit --> RegexDialog
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_group_menu_button_container.ts:1-95](), [tensorboard/webapp/runs/views/runs_table/runs_group_menu_button_component.ts:1-67]()

## Sorting System

### Sort Implementation

The table provides sorting functionality through the `sortTableDataItems` utility function.

```mermaid
graph TB
    subgraph "Sort Flow"
        HeaderClick["Header Click"]
        SortDataBy["sortDataBy.emit()"]
        ContainerHandler["sortDataBy()"]
        StoreAction["runsTableSortingInfoChanged"]
    end
    
    subgraph "Sort Processing"
        SortingInfo["getRunsTableSortingInfo"]
        SortUtils["sortTableDataItems()"]
        SortedData["sortedRunsTableData$"]
    end
    
    subgraph "Sort Types"
        StringSort["String Values"]
        NumberSort["Number Values"]
        BooleanSort["Boolean Values"]
        UndefinedSort["Undefined Values"]
        ExperimentSort["Experiment Alias"]
    end
    
    HeaderClick --> SortDataBy
    SortDataBy --> ContainerHandler
    ContainerHandler --> StoreAction
    
    StoreAction --> SortingInfo
    SortingInfo --> SortUtils
    SortUtils --> SortedData
    
    SortUtils --> StringSort
    SortUtils --> NumberSort
    SortUtils --> BooleanSort
    SortUtils --> UndefinedSort
    SortUtils --> ExperimentSort
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_table_container.ts:268-270](), [tensorboard/webapp/runs/views/runs_table/runs_table_container.ts:194-201](), [tensorboard/webapp/runs/views/runs_table/sorting_utils.ts:1-75]()

The sorting system handles different data types appropriately:
- Strings: Alphabetical sorting
- Numbers: Numerical sorting  
- Booleans: false before true
- Undefined values: Always sorted last
- Experiment aliases: Sorted by alias number

## Full Screen Mode

The runs table integrates with the layout system to provide full screen functionality.

```mermaid
graph TB
    subgraph "Full Screen Integration"
        LayoutContainer["LayoutContainer"]
        FullScreenToggle["toggleFullScreen()"]
        StoreAction["runsTableFullScreenToggled"]
        Selector["getRunsTableFullScreen"]
    end
    
    subgraph "Layout Changes"
        SidebarWidth["Sidebar Width"]
        MaxWidthOverride["Max Width Override"]
        FullScreenDisplay["Full Screen Display"]
    end
    
    LayoutContainer --> FullScreenToggle
    FullScreenToggle --> StoreAction
    StoreAction --> Selector
    Selector --> SidebarWidth
    SidebarWidth --> MaxWidthOverride
    MaxWidthOverride --> FullScreenDisplay
```

Sources: [tensorboard/webapp/core/views/layout_container.ts:151-153](), [tensorboard/webapp/core/views/layout_container.ts:91-97]()

## Performance Optimizations

### Run Limit Alert System

The table includes a performance optimization that alerts users when the number of runs exceeds `MAX_NUM_RUNS_TO_ENABLE_BY_DEFAULT`.

```mermaid
graph TB
    subgraph "Alert System"
        RunCountCheck["Run Count Check"]
        ExceedsLimit["Exceeds MAX_NUM_RUNS_TO_ENABLE_BY_DEFAULT"]
        AlertDispatch["alertReported action"]
        UserNotification["User Notification"]
    end
    
    subgraph "Performance Protection"
        DefaultSelection["Default Selection Limit"]
        ManualSelection["Manual Selection Required"]
        PerformanceReason["Performance Reasons"]
    end
    
    RunCountCheck --> ExceedsLimit
    ExceedsLimit --> AlertDispatch
    AlertDispatch --> UserNotification
    
    ExceedsLimit --> DefaultSelection
    DefaultSelection --> ManualSelection
    ManualSelection --> PerformanceReason
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_table_container.ts:233-260](), [tensorboard/webapp/runs/store/runs_types.ts:MAX_NUM_RUNS_TO_ENABLE_BY_DEFAULT]()

### Memoization and TrackBy

The table uses memoization and Angular's `trackBy` functionality to minimize unnecessary re-renders.

```mermaid
graph TB
    subgraph "Performance Optimizations"
        MemoizeHeaders["memoize(extendHeaders)"]
        TrackByFunction["trackByRuns()"]
        ColorExclusion["Color Exclusion"]
    end
    
    subgraph "Render Optimization"
        HeaderStability["Header Stability"]
        RowStability["Row Stability"]
        ColorPickerStability["Color Picker Stability"]
    end
    
    MemoizeHeaders --> HeaderStability
    TrackByFunction --> RowStability
    ColorExclusion --> ColorPickerStability
    
    HeaderStability --> ColorPickerStability
    RowStability --> ColorPickerStability
```

Sources: [tensorboard/webapp/runs/views/runs_table/runs_data_table.ts:73](), [tensorboard/webapp/runs/views/runs_table/runs_data_table.ts:137-141]()

The `trackByRuns` function specifically excludes the `color` property to prevent color changes from triggering row re-renders, which would close open color pickers.

---

# Page: Routing and Navigation

# Routing and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/webapp/app_routing/BUILD](tensorboard/webapp/app_routing/BUILD)
- [tensorboard/webapp/app_routing/actions/app_routing_actions.ts](tensorboard/webapp/app_routing/actions/app_routing_actions.ts)
- [tensorboard/webapp/app_routing/app_routing_module.ts](tensorboard/webapp/app_routing/app_routing_module.ts)
- [tensorboard/webapp/app_routing/effects/BUILD](tensorboard/webapp/app_routing/effects/BUILD)
- [tensorboard/webapp/app_routing/effects/app_routing_effects.ts](tensorboard/webapp/app_routing/effects/app_routing_effects.ts)
- [tensorboard/webapp/app_routing/effects/app_routing_effects_test.ts](tensorboard/webapp/app_routing/effects/app_routing_effects_test.ts)
- [tensorboard/webapp/app_routing/internal_utils.ts](tensorboard/webapp/app_routing/internal_utils.ts)
- [tensorboard/webapp/app_routing/internal_utils_test.ts](tensorboard/webapp/app_routing/internal_utils_test.ts)
- [tensorboard/webapp/app_routing/location.ts](tensorboard/webapp/app_routing/location.ts)
- [tensorboard/webapp/app_routing/location_test.ts](tensorboard/webapp/app_routing/location_test.ts)
- [tensorboard/webapp/app_routing/programmatical_navigation_module.ts](tensorboard/webapp/app_routing/programmatical_navigation_module.ts)
- [tensorboard/webapp/app_routing/programmatical_navigation_module_test.ts](tensorboard/webapp/app_routing/programmatical_navigation_module_test.ts)
- [tensorboard/webapp/app_routing/programmatical_navigation_types.ts](tensorboard/webapp/app_routing/programmatical_navigation_types.ts)
- [tensorboard/webapp/app_routing/store/BUILD](tensorboard/webapp/app_routing/store/BUILD)
- [tensorboard/webapp/app_routing/store/app_routing_reducers.ts](tensorboard/webapp/app_routing/store/app_routing_reducers.ts)
- [tensorboard/webapp/app_routing/store/app_routing_reducers_test.ts](tensorboard/webapp/app_routing/store/app_routing_reducers_test.ts)
- [tensorboard/webapp/app_routing/store/app_routing_selectors.ts](tensorboard/webapp/app_routing/store/app_routing_selectors.ts)
- [tensorboard/webapp/app_routing/store/app_routing_selectors_test.ts](tensorboard/webapp/app_routing/store/app_routing_selectors_test.ts)
- [tensorboard/webapp/app_routing/store/app_routing_types.ts](tensorboard/webapp/app_routing/store/app_routing_types.ts)
- [tensorboard/webapp/app_routing/store/testing.ts](tensorboard/webapp/app_routing/store/testing.ts)
- [tensorboard/webapp/app_routing/store_only_utils.ts](tensorboard/webapp/app_routing/store_only_utils.ts)
- [tensorboard/webapp/app_routing/store_only_utils_test.ts](tensorboard/webapp/app_routing/store_only_utils_test.ts)
- [tensorboard/webapp/app_routing/testing.ts](tensorboard/webapp/app_routing/testing.ts)
- [tensorboard/webapp/app_routing/types.ts](tensorboard/webapp/app_routing/types.ts)
- [tensorboard/webapp/app_routing/views/BUILD](tensorboard/webapp/app_routing/views/BUILD)
- [tensorboard/webapp/app_routing/views/app_routing_view_module.ts](tensorboard/webapp/app_routing/views/app_routing_view_module.ts)
- [tensorboard/webapp/app_routing/views/router_link_test.ts](tensorboard/webapp/app_routing/views/router_link_test.ts)
- [tensorboard/webapp/experiments/types.ts](tensorboard/webapp/experiments/types.ts)
- [tensorboard/webapp/runs/effects/BUILD](tensorboard/webapp/runs/effects/BUILD)
- [tensorboard/webapp/runs/effects/runs_effects.ts](tensorboard/webapp/runs/effects/runs_effects.ts)
- [tensorboard/webapp/runs/effects/runs_effects_test.ts](tensorboard/webapp/runs/effects/runs_effects_test.ts)
- [tensorboard/webapp/runs/views/runs_selector/BUILD](tensorboard/webapp/runs/views/runs_selector/BUILD)

</details>



This document describes TensorBoard's client-side routing and navigation system, which manages URL-based navigation within the Angular frontend application. The system handles route matching, state management, deep linking, and programmatic navigation across different views like experiments, comparisons, and dashboards.

For information about the broader Angular application structure, see [Angular App Structure](#5.1). For details about NgRx state management patterns, see [State Management with NgRx](#5.2).

## Architecture Overview

TensorBoard's routing system is built on Angular with NgRx for state management. The system processes navigation events from multiple sources and translates them into route changes with associated state updates.

### Core Components

```mermaid
graph TB
    subgraph "Navigation Sources"
        UserNav["User Navigation<br/>(Router Links)"]
        BrowserNav["Browser Navigation<br/>(Back/Forward)"]
        ProgNav["Programmatic Navigation<br/>(Actions)"]
        InitNav["Application Bootstrap"]
    end
    
    subgraph "App Routing Effects"
        AppRoutingEffects["AppRoutingEffects"]
        ValidationFlow["Route Validation"]
        DeepLinkFlow["Deep Link Processing"]
        NamespaceFlow["Namespace Management"]
    end
    
    subgraph "Core Services"
        Location["Location Service"]
        RouteRegistry["RouteRegistryModule"]
        RouteConfigs["RouteConfigs"]
    end
    
    subgraph "NgRx State"
        AppRoutingState["AppRoutingState"]
        RouteSelectors["Route Selectors"]
        RouteReducers["Route Reducers"]
    end
    
    subgraph "Navigation Actions"
        NavigationRequested["navigationRequested"]
        Navigating["navigating"]
        Navigated["navigated"]
        StateRehydrated["stateRehydratedFromUrl"]
    end
    
    UserNav --> AppRoutingEffects
    BrowserNav --> AppRoutingEffects
    ProgNav --> AppRoutingEffects
    InitNav --> AppRoutingEffects
    
    AppRoutingEffects --> ValidationFlow
    ValidationFlow --> DeepLinkFlow
    DeepLinkFlow --> NamespaceFlow
    
    AppRoutingEffects --> Location
    AppRoutingEffects --> RouteRegistry
    RouteRegistry --> RouteConfigs
    
    AppRoutingEffects --> NavigationRequested
    NavigationRequested --> Navigating
    Navigating --> Navigated
    AppRoutingEffects --> StateRehydrated
    
    Navigated --> RouteReducers
    RouteReducers --> AppRoutingState
    AppRoutingState --> RouteSelectors
```

Sources: [tensorboard/webapp/app_routing/effects/app_routing_effects.ts:125-628](), [tensorboard/webapp/app_routing/store/app_routing_selectors.ts:34-134](), [tensorboard/webapp/app_routing/store/app_routing_reducers.ts:15-69]()

## Route Types and Parameters

The system supports several predefined route types, each with specific parameter requirements and behaviors.

### Route Kind Definitions

```mermaid
graph LR
    subgraph "Route Types"
        EXPERIMENTS["EXPERIMENTS<br/>(/experiments)"]
        EXPERIMENT["EXPERIMENT<br/>(/experiment/:experimentId)"]
        COMPARE["COMPARE_EXPERIMENT<br/>(/compare/:experimentIds)"]
        CARD["CARD<br/>(card routes)"]
        UNKNOWN["UNKNOWN<br/>(fallback)"]
        NOT_SET["NOT_SET<br/>(initial state)"]
    end
    
    subgraph "Route Parameters"
        ExpParams["ExperimentRouteParams<br/>{experimentId: string}"]
        CompParams["CompareRouteParams<br/>{experimentIds: string}"]
        EmptyParams["{}"]
    end
    
    subgraph "Deep Link Groups"
        ExperimentsGroup["DeepLinkGroup.EXPERIMENTS"]
        DashboardGroup["DeepLinkGroup.DASHBOARD"]
    end
    
    EXPERIMENTS --> EmptyParams
    EXPERIMENT --> ExpParams
    COMPARE --> CompParams
    CARD --> CompParams
    
    EXPERIMENTS --> ExperimentsGroup
    EXPERIMENT --> DashboardGroup
    COMPARE --> DashboardGroup
    CARD --> DashboardGroup
```

Sources: [tensorboard/webapp/app_routing/types.ts:28-39](), [tensorboard/webapp/app_routing/types.ts:48-59](), [tensorboard/webapp/app_routing/types.ts:90-93]()

### Route Parameter Processing

The system extracts experiment IDs from route parameters based on the route kind:

| Route Kind | Parameter Structure | Example | Extracted IDs |
|------------|-------------------|---------|---------------|
| `EXPERIMENT` | `{experimentId: "123"}` | `/experiment/123` | `["123"]` |
| `COMPARE_EXPERIMENT` | `{experimentIds: "exp1:123,exp2:456"}` | `/compare/exp1:123,exp2:456` | `["123", "456"]` |
| `CARD` | `{experimentIds: "123"}` or `{experimentIds: "exp1:123,exp2:456"}` | `/card/123` | `["123"]` |
| `EXPERIMENTS` | `{}` | `/experiments` | `null` |

Sources: [tensorboard/webapp/app_routing/internal_utils.ts:64-94](), [tensorboard/webapp/app_routing/internal_utils.ts:36-58]()

## Navigation Flow and Effects

The `AppRoutingEffects` class orchestrates the navigation process through a series of observable streams that handle different navigation sources and processing stages.

### Navigation Processing Pipeline

```mermaid
graph TD
    subgraph "Navigation Sources"
        NavRequested["onNavigationRequested$<br/>navigationRequested actions"]
        PopState["onPopState$<br/>browser back/forward"]
        Init["onInit$<br/>application bootstrap"]
        Programmatic["programmaticalNavRoute$<br/>action-triggered navigation"]
    end
    
    subgraph "Route Matching"
        UserNavRoute["userInitNavRoute$<br/>merge navigation sources"]
        ValidatedRoute["validatedRouteMatch$<br/>filter valid routes"]
        RouteMatch["RouteMatch<br/>matched route + options"]
    end
    
    subgraph "Navigation Processing"
        DirtyCheck["Dirty Updates Check<br/>confirm unsaved changes"]
        DeepLinkRehydration["Deep Link Rehydration<br/>restore state from URL"]
        ActionDispatch["Route Action Dispatch<br/>early route actions"]
        NavigatingAction["navigating action<br/>prepare UI for change"]
    end
    
    subgraph "URL Updates"
        UrlChange["URL Change<br/>update browser history"]
        NamespaceUpdate["Namespace Update<br/>manage state isolation"]
        NavigatedAction["navigated action<br/>complete navigation"]
    end
    
    NavRequested --> UserNavRoute
    PopState --> UserNavRoute
    Init --> UserNavRoute
    Programmatic --> ValidatedRoute
    
    UserNavRoute --> ValidatedRoute
    ValidatedRoute --> RouteMatch
    RouteMatch --> DirtyCheck
    DirtyCheck --> DeepLinkRehydration
    DeepLinkRehydration --> ActionDispatch
    ActionDispatch --> NavigatingAction
    NavigatingAction --> UrlChange
    UrlChange --> NamespaceUpdate
    NamespaceUpdate --> NavigatedAction
```

Sources: [tensorboard/webapp/app_routing/effects/app_routing_effects.ts:234-260](), [tensorboard/webapp/app_routing/effects/app_routing_effects.ts:307-318](), [tensorboard/webapp/app_routing/effects/app_routing_effects.ts:319-549]()

### Namespace Management

The system uses namespace IDs to isolate state between different navigation contexts, preventing state pollution when users navigate between different experimental contexts.

```mermaid
graph LR
    subgraph "Namespace Update Options"
        UNCHANGED["UNCHANGED<br/>same namespace"]
        NEW["NEW<br/>generate new namespace"]
        FROM_HISTORY["FROM_HISTORY<br/>restore from browser state"]
    end
    
    subgraph "Namespace Generation"
        TimestampPrefix["Date.now()"]
        RandomSuffix["generateRandomIdForNamespace()"]
        NamespaceId["namespaceId<br/>timestamp:random"]
    end
    
    subgraph "State Isolation"
        BeforeNamespace["beforeNamespaceId"]
        AfterNamespace["afterNamespaceId"]
        StateTransition["State Transition"]
    end
    
    NEW --> TimestampPrefix
    TimestampPrefix --> RandomSuffix
    RandomSuffix --> NamespaceId
    
    NamespaceId --> AfterNamespace
    BeforeNamespace --> StateTransition
    AfterNamespace --> StateTransition
```

Sources: [tensorboard/webapp/app_routing/effects/app_routing_effects.ts:81-90](), [tensorboard/webapp/app_routing/effects/app_routing_effects.ts:610-625](), [tensorboard/webapp/app_routing/internal_utils.ts:234-251]()

## Deep Link Processing

The system supports deep linking by serializing application state to URL query parameters and rehydrating state from URLs during navigation.

### Deep Link Provider Interface

```mermaid
graph TB
    subgraph "Deep Link Provider"
        SerializeMethod["serializeStateToQueryParams()<br/>State → URL params"]
        DeserializeMethod["deserializeQueryParams()<br/>URL params → State"]
        DeepLinkProvider["DeepLinkProvider interface"]
    end
    
    subgraph "Route Configuration"
        RouteConfig["RouteConfig"]
        DeepLinkSupport["deepLinkProvider: DeepLinkProvider"]
        RouteMatch["RouteMatch"]
    end
    
    subgraph "State Rehydration"
        BrowserInit["Browser-initiated navigation"]
        RehydrationCheck["canRehydrateDeepLink()"]
        StateRehydration["stateRehydratedFromUrl action"]
        PartialState["partialState merged to store"]
    end
    
    subgraph "URL Serialization"
        StateChange["State changes"]
        QueryParamUpdate["Query parameter updates"]
        UrlUpdate["URL updated via replaceState"]
    end
    
    DeepLinkProvider --> SerializeMethod
    DeepLinkProvider --> DeserializeMethod
    
    RouteConfig --> DeepLinkSupport
    DeepLinkSupport --> RouteMatch
    
    BrowserInit --> RehydrationCheck
    RehydrationCheck --> DeserializeMethod
    DeserializeMethod --> StateRehydration
    StateRehydration --> PartialState
    
    StateChange --> SerializeMethod
    SerializeMethod --> QueryParamUpdate
    QueryParamUpdate --> UrlUpdate
```

Sources: [tensorboard/webapp/app_routing/effects/app_routing_effects.ts:366-405](), [tensorboard/webapp/app_routing/effects/app_routing_effects.ts:414-456](), [tensorboard/webapp/app_routing/deep_link_provider.ts:1-134]()

## URL and Location Management

The `Location` service provides an abstraction over browser location APIs, handling URL manipulation, query parameter serialization, and browser history management.

### Location Service Interface

```mermaid
graph TB
    subgraph "Location Service Methods"
        GetHref["getHref(): string<br/>current URL"]
        GetSearch["getSearch(): SerializableQueryParams<br/>query parameters"]
        GetPath["getPath(): string<br/>pathname"]
        GetHash["getHash(): string<br/>URL hash"]
        GetHistoryState["getHistoryState(): any<br/>browser history state"]
    end
    
    subgraph "URL Manipulation"
        ReplaceStateUrl["replaceStateUrl(url: string)<br/>update URL without history"]
        PushStateUrl["pushStateUrl(url: string)<br/>add to history"]
        ReplaceStateData["replaceStateData(data: any)<br/>update history state"]
        GetResolvedPath["getResolvedPath(relative: string)<br/>resolve relative paths"]
    end
    
    subgraph "Event Handling"
        OnPopState["onPopState(): Observable<br/>browser back/forward events"]
        NavigationFromHistory["NavigationFromHistory<br/>{pathname, state}"]
    end
    
    subgraph "Query Parameter Handling"
        SerializableParams["SerializableQueryParams<br/>Array<{key, value}>"]
        URLSearchParams["URLSearchParams conversion"]
        QueryParamSerialization["createURLSearchParamsFromSerializableQueryParams()"]
    end
    
    GetSearch --> SerializableParams
    SerializableParams --> URLSearchParams
    URLSearchParams --> QueryParamSerialization
    
    OnPopState --> NavigationFromHistory
    
    ReplaceStateUrl --> GetResolvedPath
    PushStateUrl --> GetResolvedPath
```

Sources: [tensorboard/webapp/app_routing/location.ts:21-131](), [tensorboard/webapp/app_routing/types.ts:22-23](), [tensorboard/webapp/app_routing/internal_utils.ts:144-152]()

## Programmatic Navigation

The system supports triggering navigation through NgRx actions via the `ProgrammaticalNavigationModule`, allowing components to navigate without direct URL manipulation.

### Programmatic Navigation Architecture

```mermaid
graph TB
    subgraph "Navigation Registration"
        NavigationLambda["NavigationLambda<br/>{actionCreator, lambda}"]
        ActionCreator["ActionCreator<br/>specific action type"]
        Lambda["lambda: Action → Navigation"]
        NavigationProvider["NAVIGATION_PROVIDER<br/>injection token"]
    end
    
    subgraph "Navigation Types"
        NavigateToExperiment["NavigateToExperiment<br/>single experiment"]
        NavigateToCompare["NavigateToCompare<br/>compare experiments"]
        NavigateToExperiments["NavigateToExperiments<br/>experiments list"]
        ProgrammaticalNavigation["ProgrammaticalNavigation<br/>union type"]
    end
    
    subgraph "Processing Flow"
        ActionDispatch["Action dispatched"]
        NavigationModule["ProgrammaticalNavigationModule.getNavigation()"]
        RouteGeneration["Route generation"]
        AppRoutingEffects["AppRoutingEffects.programmaticalNavRoute$"]
    end
    
    NavigationLambda --> ActionCreator
    NavigationLambda --> Lambda
    NavigationLambda --> NavigationProvider
    
    NavigateToExperiment --> ProgrammaticalNavigation
    NavigateToCompare --> ProgrammaticalNavigation
    NavigateToExperiments --> ProgrammaticalNavigation
    
    ActionDispatch --> NavigationModule
    NavigationModule --> RouteGeneration
    RouteGeneration --> AppRoutingEffects
    
    Lambda --> NavigateToExperiment
    Lambda --> NavigateToCompare
    Lambda --> NavigateToExperiments
```

Sources: [tensorboard/webapp/app_routing/programmatical_navigation_module.ts:30-99](), [tensorboard/webapp/app_routing/programmatical_navigation_types.ts:23-59](), [tensorboard/webapp/app_routing/effects/app_routing_effects.ts:261-306]()

## NgRx State Management

The routing system maintains state through NgRx, tracking active routes, navigation transitions, and namespace information.

### App Routing State Structure

```mermaid
graph TB
    subgraph "AppRoutingState"
        ActiveRoute["activeRoute: Route | null<br/>current active route"]
        NextRoute["nextRoute: Route | null<br/>transitional navigation state"]
        ActiveNamespace["activeNamespaceId: string | null<br/>current namespace"]
        RehydratedDeepLinks["rehydratedDeepLinks: RehydratedDeepLink[]<br/>tracking rehydration history"]
        RegisteredRoutes["registeredRouteKeys: Set<RouteKind><br/>available route types"]
    end
    
    subgraph "Route Structure"
        RouteKind["routeKind: RouteKind<br/>type of route"]
        RouteParams["params: RouteParams<br/>route parameters"]
        Route["Route<br/>{routeKind, params}"]
    end
    
    subgraph "Actions"
        NavigatingAction["navigating<br/>sets nextRoute"]
        NavigatedAction["navigated<br/>sets activeRoute, activeNamespaceId"]
        RouteConfigLoaded["routeConfigLoaded<br/>sets registeredRouteKeys"]
        StateRehydratedAction["stateRehydratedFromUrl<br/>triggers state restoration"]
    end
    
    ActiveRoute --> Route
    NextRoute --> Route
    Route --> RouteKind
    Route --> RouteParams
    
    NavigatingAction --> NextRoute
    NavigatedAction --> ActiveRoute
    NavigatedAction --> ActiveNamespace
    RouteConfigLoaded --> RegisteredRoutes
```

Sources: [tensorboard/webapp/app_routing/store/app_routing_types.ts:19-31](), [tensorboard/webapp/app_routing/store/app_routing_reducers.ts:20-64](), [tensorboard/webapp/app_routing/actions/app_routing_actions.ts:49-79]()

### Route Selectors

The system provides selectors for components to access routing state:

| Selector | Purpose | Return Type |
|----------|---------|-------------|
| `getActiveRoute` | Current active route | `Route \| null` |
| `getActiveNamespaceId` | Current namespace ID | `string \| null` |
| `getRouteKind` | Current route type | `RouteKind` |
| `getRouteParams` | Current route parameters | `RouteParams` |
| `getExperimentIdsFromRoute` | Experiment IDs from route | `string[] \| null` |
| `getExperimentIdToExperimentAliasMap` | Experiment aliases for compare routes | `{[id: string]: ExperimentAlias}` |

Sources: [tensorboard/webapp/app_routing/store/app_routing_selectors.ts:38-134]()

---

# Page: Feature Flags System

# Feature Flags System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/webapp/feature_flag/BUILD](tensorboard/webapp/feature_flag/BUILD)
- [tensorboard/webapp/feature_flag/actions/feature_flag_actions.ts](tensorboard/webapp/feature_flag/actions/feature_flag_actions.ts)
- [tensorboard/webapp/feature_flag/effects/BUILD](tensorboard/webapp/feature_flag/effects/BUILD)
- [tensorboard/webapp/feature_flag/effects/feature_flag_effects.ts](tensorboard/webapp/feature_flag/effects/feature_flag_effects.ts)
- [tensorboard/webapp/feature_flag/effects/feature_flag_effects_test.ts](tensorboard/webapp/feature_flag/effects/feature_flag_effects_test.ts)
- [tensorboard/webapp/feature_flag/feature_flag_module.ts](tensorboard/webapp/feature_flag/feature_flag_module.ts)
- [tensorboard/webapp/feature_flag/store/BUILD](tensorboard/webapp/feature_flag/store/BUILD)
- [tensorboard/webapp/feature_flag/store/feature_flag_metadata.ts](tensorboard/webapp/feature_flag/store/feature_flag_metadata.ts)
- [tensorboard/webapp/feature_flag/store/feature_flag_metadata_test.ts](tensorboard/webapp/feature_flag/store/feature_flag_metadata_test.ts)
- [tensorboard/webapp/feature_flag/store/feature_flag_reducers.ts](tensorboard/webapp/feature_flag/store/feature_flag_reducers.ts)
- [tensorboard/webapp/feature_flag/store/feature_flag_reducers_test.ts](tensorboard/webapp/feature_flag/store/feature_flag_reducers_test.ts)
- [tensorboard/webapp/feature_flag/store/feature_flag_selectors.ts](tensorboard/webapp/feature_flag/store/feature_flag_selectors.ts)
- [tensorboard/webapp/feature_flag/store/feature_flag_selectors_test.ts](tensorboard/webapp/feature_flag/store/feature_flag_selectors_test.ts)
- [tensorboard/webapp/feature_flag/store/feature_flag_store_config_provider.ts](tensorboard/webapp/feature_flag/store/feature_flag_store_config_provider.ts)
- [tensorboard/webapp/feature_flag/store/feature_flag_types.ts](tensorboard/webapp/feature_flag/store/feature_flag_types.ts)
- [tensorboard/webapp/feature_flag/store/testing.ts](tensorboard/webapp/feature_flag/store/testing.ts)
- [tensorboard/webapp/feature_flag/testing.ts](tensorboard/webapp/feature_flag/testing.ts)
- [tensorboard/webapp/feature_flag/types.ts](tensorboard/webapp/feature_flag/types.ts)
- [tensorboard/webapp/routes/feature_flag_serializer.ts](tensorboard/webapp/routes/feature_flag_serializer.ts)
- [tensorboard/webapp/routes/feature_flag_serializer_test.ts](tensorboard/webapp/routes/feature_flag_serializer_test.ts)
- [tensorboard/webapp/webapp_data_source/tb_feature_flag_data_source.ts](tensorboard/webapp/webapp_data_source/tb_feature_flag_data_source.ts)
- [tensorboard/webapp/webapp_data_source/tb_feature_flag_data_source_test.ts](tensorboard/webapp/webapp_data_source/tb_feature_flag_data_source_test.ts)
- [tensorboard/webapp/webapp_data_source/tb_feature_flag_data_source_types.ts](tensorboard/webapp/webapp_data_source/tb_feature_flag_data_source_types.ts)

</details>



## Purpose and Scope

The Feature Flags System provides a centralized mechanism for controlling application behavior and enabling A/B testing in TensorBoard's Angular frontend. It supports runtime configuration through query parameters, localStorage persistence, and integration with the NgRx state management system. The system allows features to be enabled/disabled dynamically without code changes and provides a foundation for experimental feature rollouts.

For information about the overall Angular application architecture, see [Angular App Structure](#5.1). For details about NgRx state management patterns, see [State Management with NgRx](#5.2).

## Architecture Overview

The feature flag system follows a layered architecture with clear separation between data sources, state management, and UI components:

```mermaid
graph TB
    subgraph "Data Sources"
        QueryParams["URLSearchParams"]
        LocalStorage["localStorage"]
        MediaQuery["CSS Media Queries"]
        FeatureFlagDataSource["FeatureFlagOverrideDataSource"]
    end
    
    subgraph "State Management (NgRx)"
        FeatureFlagActions["partialFeatureFlagsLoaded<br/>featureFlagOverrideChanged<br/>featureFlagOverridesReset"]
        FeatureFlagState["FeatureFlagState"]
        FeatureFlagReducers["feature_flag_reducers"]
        FeatureFlagSelectors["getFeatureFlags<br/>getOverriddenFeatureFlags<br/>getDefaultFeatureFlags"]
        FeatureFlagEffects["FeatureFlagEffects"]
    end
    
    subgraph "Configuration & Metadata"
        FeatureFlagMetadata["FeatureFlagMetadataMap"]
        FeatureFlags["FeatureFlags interface"]
        FeatureFlagTypes["FeatureFlagType"]
    end
    
    subgraph "Integration Points"
        PolymerInterop["tf-feature-flags"]
        HttpInterceptor["FeatureFlagHttpInterceptor"]
        RouteSerializer["feature_flag_serializer"]
    end
    
    subgraph "Application Layer"
        Components["Angular Components"]
        Services["Angular Services"]
    end
    
    %% Data flow
    QueryParams --> FeatureFlagDataSource
    LocalStorage --> FeatureFlagDataSource
    MediaQuery --> FeatureFlagDataSource
    
    FeatureFlagDataSource --> FeatureFlagEffects
    FeatureFlagEffects --> FeatureFlagActions
    FeatureFlagActions --> FeatureFlagReducers
    FeatureFlagReducers --> FeatureFlagState
    FeatureFlagState --> FeatureFlagSelectors
    
    FeatureFlagMetadata --> FeatureFlagDataSource
    FeatureFlags --> FeatureFlagState
    FeatureFlagTypes --> FeatureFlagMetadata
    
    FeatureFlagSelectors --> Components
    FeatureFlagSelectors --> Services
    FeatureFlagEffects --> PolymerInterop
    FeatureFlagEffects --> HttpInterceptor
    
    RouteSerializer --> QueryParams
    Components --> FeatureFlagActions
```

**Sources:** [tensorboard/webapp/feature_flag/store/feature_flag_selectors.ts:1-170](), [tensorboard/webapp/feature_flag/effects/feature_flag_effects.ts:1-139](), [tensorboard/webapp/webapp_data_source/tb_feature_flag_data_source.ts:1-124](), [tensorboard/webapp/feature_flag/store/feature_flag_metadata.ts:1-149]()

## Core Components and Code Mapping

The system consists of several key components that work together to provide feature flag functionality:

```mermaid
graph TB
    subgraph "Types & Interfaces"
        FeatureFlags["FeatureFlags<br/>(types.ts:16-57)"]
        FeatureFlagState["FeatureFlagState<br/>(feature_flag_types.ts:21-26)"]
        FeatureFlagMetadata["FeatureFlagMetadata<br/>(feature_flag_metadata.ts:45-47)"]
        TBFeatureFlagDataSource["TBFeatureFlagDataSource<br/>(tb_feature_flag_data_source_types.ts:20-65)"]
    end
    
    subgraph "Store Implementation"
        FeatureFlagSelectors["feature_flag_selectors.ts<br/>getFeatureFlags()<br/>getOverriddenFeatureFlags()<br/>getDefaultFeatureFlags()"]
        FeatureFlagReducers["feature_flag_reducers.ts<br/>partialFeatureFlagsLoaded<br/>featureFlagOverrideChanged<br/>featureFlagOverridesReset"]
        FeatureFlagStoreConfig["feature_flag_store_config_provider.ts<br/>initialState<br/>getConfig()"]
    end
    
    subgraph "Effects & Side Effects"
        FeatureFlagEffects["FeatureFlagEffects<br/>(feature_flag_effects.ts:39-139)"]
        GetFeatureFlagsEffect["getFeatureFlags$<br/>(feature_flag_effects.ts:51-67)"]
        UpdatePolymerEffect["updatePolymerFeatureFlags$<br/>(feature_flag_effects.ts:75-94)"]
        StoreFeatureFlagEffect["storeFeatureFlag$<br/>(feature_flag_effects.ts:100-109)"]
    end
    
    subgraph "Data Sources"
        FeatureFlagOverrideDataSource["FeatureFlagOverrideDataSource<br/>(tb_feature_flag_data_source.ts:29-118)"]
        GetFeatures["getFeatures()<br/>(tb_feature_flag_data_source.ts:32-56)"]
        PersistFeatureFlags["persistFeatureFlags()<br/>(tb_feature_flag_data_source.ts:58-68)"]
        GetPersistentFlags["getPersistentFeatureFlags()<br/>(tb_feature_flag_data_source.ts:93-100)"]
    end
    
    %% Relationships
    FeatureFlags --> FeatureFlagState
    FeatureFlagMetadata --> FeatureFlagStoreConfig
    TBFeatureFlagDataSource --> FeatureFlagOverrideDataSource
    
    FeatureFlagState --> FeatureFlagSelectors
    FeatureFlagState --> FeatureFlagReducers
    FeatureFlagStoreConfig --> FeatureFlagReducers
    
    FeatureFlagEffects --> GetFeatureFlagsEffect
    FeatureFlagEffects --> UpdatePolymerEffect
    FeatureFlagEffects --> StoreFeatureFlagEffect
    
    FeatureFlagOverrideDataSource --> GetFeatures
    FeatureFlagOverrideDataSource --> PersistFeatureFlags
    FeatureFlagOverrideDataSource --> GetPersistentFlags
    
    GetFeatureFlagsEffect --> GetFeatures
    StoreFeatureFlagEffect --> PersistFeatureFlags
```

**Sources:** [tensorboard/webapp/feature_flag/types.ts:16-57](), [tensorboard/webapp/feature_flag/store/feature_flag_types.ts:21-26](), [tensorboard/webapp/feature_flag/store/feature_flag_metadata.ts:45-47](), [tensorboard/webapp/webapp_data_source/tb_feature_flag_data_source_types.ts:20-65](), [tensorboard/webapp/feature_flag/effects/feature_flag_effects.ts:39-139]()

## Feature Flag Lifecycle

The feature flag system follows a well-defined lifecycle from initialization to persistence:

| Phase | Component | Action | Description |
|-------|-----------|--------|-------------|
| **Initialization** | `FeatureFlagEffects` | `effectsInitialized` | Triggers feature flag loading on app start |
| **Data Loading** | `FeatureFlagOverrideDataSource` | `getFeatures()` | Loads flags from query params, localStorage, and media queries |
| **State Update** | `FeatureFlagReducers` | `partialFeatureFlagsLoaded` | Merges loaded flags with default values |
| **Selection** | `FeatureFlagSelectors` | `getFeatureFlags()` | Provides computed flags to components |
| **Override** | `FeatureFlagActions` | `featureFlagOverrideChanged` | Updates flag values at runtime |
| **Persistence** | `FeatureFlagEffects` | `storeFeatureFlag$` | Saves overrides to localStorage |
| **Polymer Sync** | `FeatureFlagEffects` | `updatePolymerFeatureFlags$` | Updates legacy Polymer components |

**Sources:** [tensorboard/webapp/feature_flag/effects/feature_flag_effects.ts:51-67](), [tensorboard/webapp/feature_flag/store/feature_flag_reducers.ts:22-37](), [tensorboard/webapp/feature_flag/store/feature_flag_selectors.ts:28-43]()

## Data Sources and Persistence

The system supports multiple data sources with a clear priority hierarchy:

### Data Source Priority

1. **Query Parameters** - Highest priority, parsed via `getOverriddenFeatureFlagValuesFromSearchParams()`
2. **localStorage** - Medium priority, retrieved via `getPersistentFeatureFlags()`
3. **Media Queries** - Lowest priority, used for dark mode detection
4. **Default Values** - Fallback from `FeatureFlagMetadataMap`

### FeatureFlagOverrideDataSource Implementation

The `FeatureFlagOverrideDataSource` class provides the core data source functionality:

```typescript
// Key methods from tb_feature_flag_data_source.ts
getFeatures(enableMediaQuery: boolean, featureFlagsMetadata: FeatureFlagMetadataMapType<FeatureFlags>)
persistFeatureFlags(flags: Partial<FeatureFlags>)
resetPersistedFeatureFlag<K extends keyof FeatureFlags>(featureFlag: K)
getPersistentFeatureFlags(): Partial<FeatureFlags>
```

### Persistence Mechanism

Feature flags are persisted using the `FEATURE_FLAG_STORAGE_KEY` constant in localStorage:

- **Storage Key**: `'tb_feature_flag_storage_key'`
- **Format**: JSON serialized `Partial<FeatureFlags>`
- **Cleanup**: Automatic removal when no overrides remain

**Sources:** [tensorboard/webapp/webapp_data_source/tb_feature_flag_data_source.ts:32-100](), [tensorboard/webapp/routes/feature_flag_serializer.ts:78-97]()

## Query Parameter Integration

The system provides seamless integration with URL query parameters through the routing system:

### Query Parameter Metadata

Each feature flag can specify query parameter support in its metadata:

```typescript
// Example from feature_flag_metadata.ts:66-80
forceSvg: {
  defaultValue: false,
  queryParamOverride: 'forceSVG',
  parseValue: parseBoolean,
}
```

### Serialization Functions

| Function | Purpose | File |
|----------|---------|------|
| `featureFlagsToSerializableQueryParams()` | Converts feature flags to URL query parameters | `routes/feature_flag_serializer.ts:22-55` |
| `getFeatureFlagValueFromSearchParams()` | Parses single flag from URL parameters | `routes/feature_flag_serializer.ts:60-73` |
| `getOverriddenFeatureFlagValuesFromSearchParams()` | Parses all flags from URL parameters | `routes/feature_flag_serializer.ts:78-97` |

### Supported Parameter Types

- **Boolean**: `parseBoolean()` - treats "false" as false, everything else as true
- **String Array**: `parseStringArray()` - splits on commas
- **Number**: `parseInt()` - standard JavaScript parsing
- **String**: Identity function

**Sources:** [tensorboard/webapp/routes/feature_flag_serializer.ts:22-97](), [tensorboard/webapp/feature_flag/store/feature_flag_metadata.ts:53-62]()

## Configuration and Metadata

The feature flag system uses a comprehensive metadata system to configure behavior:

### FeatureFlagMetadataMap Structure

The `FeatureFlagMetadataMap` defines all available feature flags with their configuration:

```typescript
// Key properties from feature_flag_metadata.ts:25-47
type FeatureFlagMetadata<T> = {
  defaultValue: T;
  queryParamOverride: string | null;
  parseValue?: (str: string) => T;
  sendToServerWhenOverridden?: boolean;
}
```

### Available Feature Flags

| Flag | Type | Query Param | Purpose |
|------|------|-------------|---------|
| `scalarsBatchSize` | `number` | `scalarsBatchSize` | Controls batch size for scalar data requests |
| `enabledExperimentalPlugins` | `string[]` | `experimentalPlugin` | List of experimental plugins to enable |
| `forceSvg` | `boolean` | `forceSVG` | Forces SVG rendering instead of WebGL |
| `enableDarkModeOverride` | `boolean` | N/A | User's dark mode preference override |
| `defaultEnableDarkMode` | `boolean` | `darkMode` | Default dark mode setting |
| `inColab` | `boolean` | `tensorboardColab` | Whether running in Colab environment |
| `enableScalarColumnCustomization` | `boolean` | `enableScalarColumnCustomization` | Enables column customization in scalar cards |
| `enableGlobalPins` | `boolean` | `enableGlobalPins` | Persists pinned cards across experiments |

### Default Value Generation

The system automatically generates default values using `generateFeatureFlagDefaults()`:

```typescript
// From feature_flag_metadata.ts:138-148
export function generateFeatureFlagDefaults<T>(
  featureFlagMetadataMap: FeatureFlagMetadataMapType<T>
): T
```

**Sources:** [tensorboard/webapp/feature_flag/store/feature_flag_metadata.ts:64-133](), [tensorboard/webapp/feature_flag/types.ts:16-57]()

## NgRx Integration

The feature flag system fully integrates with NgRx for state management:

### State Structure

```typescript
// From feature_flag_types.ts:21-26
export interface FeatureFlagState {
  isFeatureFlagsLoaded: boolean;
  defaultFlags: FeatureFlags;
  metadata: FeatureFlagMetadataMapType<FeatureFlags>;
  flagOverrides?: Partial<FeatureFlags>;
}
```

### Key Selectors

| Selector | Purpose | Returns |
|----------|---------|---------|
| `getFeatureFlags` | Gets final computed feature flags | `FeatureFlags` |
| `getDefaultFeatureFlags` | Gets default values only | `FeatureFlags` |
| `getOverriddenFeatureFlags` | Gets overridden values only | `Partial<FeatureFlags>` |
| `getFeatureFlagsToSendToServer` | Gets flags to send to backend | `Partial<FeatureFlags>` |
| `getDarkModeEnabled` | Gets computed dark mode state | `boolean` |

### Effects

The `FeatureFlagEffects` class handles side effects:

- **`getFeatureFlags$`** - Loads flags from data source on init
- **`updatePolymerFeatureFlags$`** - Syncs flags with Polymer components
- **`storeFeatureFlag$`** - Persists flag changes to localStorage
- **`resetFeatureFlagOverrides$`** - Removes specific flag overrides
- **`resetAllFeatureFlagOverrides$`** - Clears all flag overrides

**Sources:** [tensorboard/webapp/feature_flag/store/feature_flag_selectors.ts:28-170](), [tensorboard/webapp/feature_flag/effects/feature_flag_effects.ts:39-139](), [tensorboard/webapp/feature_flag/store/feature_flag_types.ts:21-26]()

## Testing Utilities

The system provides comprehensive testing utilities for unit tests:

### Test Builders

```typescript
// From testing.ts:22-29
export function buildFeatureFlag(override: Partial<FeatureFlags> = {}): FeatureFlags

// From store/testing.ts:22-32
export function buildFeatureFlagState(override: Partial<FeatureFlagState> = {}): FeatureFlagState
export function buildState(featureFlagState: FeatureFlagState = buildFeatureFlagState())
```

### Test Data Source

The `TestingTBFeatureFlagDataSource` provides a mock implementation for testing:

```typescript
// Available in tb_feature_flag_testing module
export class TestingTBFeatureFlagDataSource extends TBFeatureFlagDataSource
```

### Testing Module

The `TBFeatureFlagTestingModule` provides complete testing setup with mock providers and dependencies.

**Sources:** [tensorboard/webapp/feature_flag/testing.ts:22-29](), [tensorboard/webapp/feature_flag/store/testing.ts:22-40]()

---

# Page: Theming and UI Components

# Theming and UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/webapp/theme/_tb_palette.scss](tensorboard/webapp/theme/_tb_palette.scss)
- [tensorboard/webapp/theme/_tb_theme.template.scss](tensorboard/webapp/theme/_tb_theme.template.scss)
- [tensorboard/webapp/theme/_variable.scss](tensorboard/webapp/theme/_variable.scss)
- [tensorboard/webapp/widgets/data_table/header_cell_component.ng.html](tensorboard/webapp/widgets/data_table/header_cell_component.ng.html)
- [tensorboard/webapp/widgets/data_table/header_cell_component.scss](tensorboard/webapp/widgets/data_table/header_cell_component.scss)
- [tensorboard/webapp/widgets/data_table/header_cell_component.ts](tensorboard/webapp/widgets/data_table/header_cell_component.ts)
- [tensorboard/webapp/widgets/data_table/header_cell_component_test.ts](tensorboard/webapp/widgets/data_table/header_cell_component_test.ts)
- [tensorboard/webapp/widgets/line_chart_v2/BUILD](tensorboard/webapp/widgets/line_chart_v2/BUILD)
- [tensorboard/webapp/widgets/line_chart_v2/data_transformer.ts](tensorboard/webapp/widgets/line_chart_v2/data_transformer.ts)
- [tensorboard/webapp/widgets/line_chart_v2/data_transformer_test.ts](tensorboard/webapp/widgets/line_chart_v2/data_transformer_test.ts)
- [tensorboard/webapp/widgets/line_chart_v2/line_chart_component.ng.html](tensorboard/webapp/widgets/line_chart_v2/line_chart_component.ng.html)
- [tensorboard/webapp/widgets/line_chart_v2/line_chart_component.scss](tensorboard/webapp/widgets/line_chart_v2/line_chart_component.scss)
- [tensorboard/webapp/widgets/line_chart_v2/line_chart_component.ts](tensorboard/webapp/widgets/line_chart_v2/line_chart_component.ts)
- [tensorboard/webapp/widgets/line_chart_v2/line_chart_component_test.ts](tensorboard/webapp/widgets/line_chart_v2/line_chart_component_test.ts)
- [tensorboard/webapp/widgets/line_chart_v2/line_chart_internal_utils.ts](tensorboard/webapp/widgets/line_chart_v2/line_chart_internal_utils.ts)
- [tensorboard/webapp/widgets/line_chart_v2/line_chart_internal_utils_test.ts](tensorboard/webapp/widgets/line_chart_v2/line_chart_internal_utils_test.ts)
- [tensorboard/webapp/widgets/line_chart_v2/sub_view/BUILD](tensorboard/webapp/widgets/line_chart_v2/sub_view/BUILD)
- [tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_utils.ts](tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_utils.ts)
- [tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_utils_test.ts](tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_utils_test.ts)
- [tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_view.ng.html](tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_view.ng.html)
- [tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_view.scss](tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_view.scss)
- [tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_view.ts](tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_view.ts)
- [tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_view_test.ts](tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_view_test.ts)
- [tensorboard/webapp/widgets/line_chart_v2/sub_view/sub_view_module.ts](tensorboard/webapp/widgets/line_chart_v2/sub_view/sub_view_module.ts)
- [tensorboard/webapp/widgets/line_chart_v2/types.ts](tensorboard/webapp/widgets/line_chart_v2/types.ts)

</details>



This document covers TensorBoard's theming system and reusable UI components, focusing on the Angular Material-based theme architecture and key visualization components like line charts and data tables. For information about the broader frontend architecture, see [Web Frontend Architecture](#5). For state management patterns, see [State Management with NgRx](#5.2).

## Theme System Architecture

TensorBoard's theming system is built on Angular Material's theming framework and provides light/dark mode support with customizable color palettes. The system centers around theme template files that define color schemes, typography, and component styling patterns.

```mermaid
graph TB
    subgraph "Theme Definition"
        Variables["_variable.scss<br/>$tb-primary, $tb-accent, $tb-warn"]
        Palette["_tb_palette.scss<br/>$tf-orange, $tf-slate"]
        Template["_tb_theme.template.scss<br/>Theme Generation"]
    end
    
    subgraph "Theme Objects"
        LightTheme["$tb-theme<br/>Light Theme Config"]
        DarkTheme["$tb-dark-theme<br/>Dark Theme Config"]
        Foreground["$tb-foreground/$tb-dark-foreground<br/>Text & Border Colors"]
        Background["$tb-background/$tb-dark-background<br/>Surface Colors"]
    end
    
    subgraph "Theme Application"
        GlobalStyles["tb-global-themed-styles()<br/>Global Stylesheet"]
        ComponentMixins["tb-dark-theme mixin<br/>Component-level theming"]
        PropMixins["tb-theme-foreground-prop<br/>tb-theme-background-prop"]
    end
    
    subgraph "Components"
        LineChart["LineChartComponent<br/>useDarkMode input"]
        DataTable["HeaderCellComponent<br/>Theme-aware styling"]
        OtherComponents["Other Components"]
    end
    
    Variables --> Template
    Palette --> Template
    Template --> LightTheme
    Template --> DarkTheme
    Template --> Foreground
    Template --> Background
    
    LightTheme --> GlobalStyles
    DarkTheme --> GlobalStyles
    Foreground --> PropMixins
    Background --> PropMixins
    
    GlobalStyles --> LineChart
    ComponentMixins --> LineChart
    PropMixins --> DataTable
    PropMixins --> OtherComponents
```

The theme system defines primary color palettes using Angular Material's `matm2.define-palette()` function and creates comprehensive theme configurations that include both light and dark variants. The core theme objects include foreground colors for text and borders, background colors for surfaces, and specialized color mappings for links and disabled states.

Sources: [tensorboard/webapp/theme/_tb_theme.template.scss:1-149](), [tensorboard/webapp/theme/_variable.scss:1-27](), [tensorboard/webapp/theme/_tb_palette.scss:1-69]()

## Theme Application and Dark Mode Support

The theming system provides several mechanisms for applying theme colors to components, including global stylesheets, component-level mixins, and property-specific utilities. Dark mode is handled through CSS class toggles and theme-aware styling mixins.

```mermaid
graph LR
    subgraph "Theme Application Flow"
        BodyClass["body.dark-mode<br/>CSS Class Toggle"]
        ThemeMixin["tb-dark-theme mixin<br/>:host-context(body.dark-mode)"]
        PropMixins["tb-theme-foreground-prop<br/>tb-theme-background-prop"]
    end
    
    subgraph "Component Integration"
        LineChartDark["LineChartComponent<br/>useDarkMode: boolean"]
        DarkModeClass["container.dark-mode<br/>CSS Class Binding"]
        ThemeColors["Theme Color Variables<br/>$tb-foreground, $tb-dark-foreground"]
    end
    
    subgraph "Styling Output"
        LightStyles["Light Mode Styles<br/>Default CSS Properties"]
        DarkStyles["Dark Mode Styles<br/>:host-context() Overrides"]
    end
    
    BodyClass --> ThemeMixin
    ThemeMixin --> DarkStyles
    PropMixins --> LightStyles
    PropMixins --> DarkStyles
    
    LineChartDark --> DarkModeClass
    DarkModeClass --> ThemeColors
    ThemeColors --> LightStyles
    ThemeColors --> DarkStyles
```

The `tb-dark-theme` mixin automatically generates dark mode styles by wrapping selectors with `:host-context(body.dark-mode)`, allowing components to define both light and dark styles in the same stylesheet. Property-specific mixins like `tb-theme-foreground-prop` and `tb-theme-background-prop` provide utilities for applying themed colors to specific CSS properties.

Sources: [tensorboard/webapp/theme/_tb_theme.template.scss:168-270](), [tensorboard/webapp/widgets/line_chart_v2/line_chart_component.ts:110-111](), [tensorboard/webapp/widgets/line_chart_v2/line_chart_component.ng.html:19]()

## Line Chart Component System

The line chart component is a sophisticated visualization system that supports multiple rendering backends (SVG, WebGL), interactive features, and comprehensive theming. It follows a modular architecture with separate components for axes, grids, and interactive elements.

```mermaid
graph TB
    subgraph "LineChartComponent"
        MainComponent["LineChartComponent<br/>line_chart_component.ts"]
        Template["line_chart_component.ng.html<br/>Container Template"]
        Styles["line_chart_component.scss<br/>Grid Layout & Theming"]
    end
    
    subgraph "Core Chart Logic"
        ChartImpl["ChartImpl<br/>Chart Rendering"]
        WorkerChart["WorkerChart<br/>WebGL Worker Support"]
        ChartTypes["RendererType<br/>SVG | WEBGL"]
    end
    
    subgraph "Sub-Components"
        AxisView["LineChartAxisComponent<br/>line_chart_axis_view.ts"]
        GridView["LineChartGridView<br/>line_chart_grid_view.ts"]
        InteractiveView["LineChartInteractiveViewComponent<br/>line_chart_interactive_view.ts"]
    end
    
    subgraph "Styling & Theming"
        DarkMode["useDarkMode: boolean<br/>Theme Toggle"]
        ContainerClass["container.dark-mode<br/>CSS Class Binding"]
        ThemeColors["Theme Color Variables<br/>Applied via SCSS"]
    end
    
    MainComponent --> ChartImpl
    MainComponent --> WorkerChart
    MainComponent --> AxisView
    MainComponent --> GridView
    MainComponent --> InteractiveView
    
    Template --> ContainerClass
    DarkMode --> ContainerClass
    ContainerClass --> ThemeColors
    Styles --> ThemeColors
    
    ChartImpl --> ChartTypes
    WorkerChart --> ChartTypes
```

The line chart component uses a grid-based layout system with dedicated areas for the y-axis, x-axis, main series view, and custom overlays. The component supports both line-only mode and full interactive mode with axes, grids, and tooltips. Theme integration is handled through the `useDarkMode` input property and corresponding CSS class bindings.

Sources: [tensorboard/webapp/widgets/line_chart_v2/line_chart_component.ts:72-539](), [tensorboard/webapp/widgets/line_chart_v2/line_chart_component.ng.html:1-112](), [tensorboard/webapp/widgets/line_chart_v2/line_chart_component.scss:1-141]()

## Line Chart Axis and Grid System

The line chart's axis system provides sophisticated tick generation, formatting, and interactive editing capabilities. The axis components integrate with the theming system and support both temporal and linear scales with automatic tick optimization.

```mermaid
graph TB
    subgraph "Axis Component System"
        AxisComponent["LineChartAxisComponent<br/>line_chart_axis_view.ts"]
        AxisUtils["AxisUtils<br/>Tick Generation Logic"]
        AxisTemplate["line_chart_axis_view.ng.html<br/>SVG Axis Rendering"]
        AxisStyles["line_chart_axis_view.scss<br/>Axis Theming"]
    end
    
    subgraph "Tick Generation"
        LinearTicks["getTicksForLinearScale<br/>Linear Scale Ticks"]
        TemporalTicks["getTicksForTemporalScale<br/>Time-based Ticks"]
        StandardTicks["getStandardTicks<br/>Default Tick Logic"]
        FilterTicks["filterTicksByVisibility<br/>Overlap Prevention"]
    end
    
    subgraph "Axis Features"
        MajorTicks["MajorTick[]<br/>Primary Axis Labels"]
        MinorTicks["MinorTick[]<br/>Secondary Tick Marks"]
        ExtentEdit["Extent Edit Menu<br/>Manual Min/Max Input"]
        AxisFont["AXIS_FONT<br/>11px Roboto, sans-serif"]
    end
    
    subgraph "Theming Integration"
        ThemeProps["tb-theme-foreground-prop<br/>Text & Border Colors"]
        DarkModeSupport["Dark Mode Classes<br/>Context-aware Styling"]
        MaterialMenu["MatMenuModule<br/>Edit Menu Styling"]
    end
    
    AxisComponent --> AxisUtils
    AxisUtils --> LinearTicks
    AxisUtils --> TemporalTicks
    AxisUtils --> StandardTicks
    AxisUtils --> FilterTicks
    
    AxisComponent --> MajorTicks
    AxisComponent --> MinorTicks
    AxisComponent --> ExtentEdit
    
    AxisStyles --> ThemeProps
    AxisStyles --> DarkModeSupport
    ExtentEdit --> MaterialMenu
```

The axis system automatically generates appropriate tick marks based on the scale type and available space, with special handling for very small differences that would create unreadable labels. The tick filtering system prevents overlapping labels by measuring text dimensions and maintaining minimum spacing requirements.

Sources: [tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_view.ts:1-214](), [tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_utils.ts:1-255](), [tensorboard/webapp/widgets/line_chart_v2/sub_view/line_chart_axis_view.scss:1-215]()

## Data Table Components

The data table system provides reusable components for displaying tabular data with sorting, filtering, and drag-and-drop capabilities. The header cell component demonstrates the theming patterns used throughout the table system.

```mermaid
graph TB
    subgraph "HeaderCellComponent"
        HeaderComponent["HeaderCellComponent<br/>header_cell_component.ts"]
        HeaderTemplate["header_cell_component.ng.html<br/>Cell Template"]
        HeaderStyles["header_cell_component.scss<br/>Cell Styling"]
    end
    
    subgraph "Cell Features"
        SortingIcon["Sorting Icon<br/>arrow_upward_24px, arrow_downward_24px"]
        ContextMenu["Context Menu<br/>more_vert_24px"]
        DragDrop["Drag & Drop<br/>draggable attribute"]
        HoverEffects["Hover Effects<br/>.show-on-hover"]
    end
    
    subgraph "Theming & Styling"
        AccentColor["$_accent<br/>matm2.get-color-from-palette"]
        IconSize["$_icon_size: 12px<br/>$_icon_padding: 4px"]
        MaterialDesign["mat-icon-button<br/>mat-mdc-icon-button"]
        HighlightStyles["highlight classes<br/>Background & Border"]
    end
    
    subgraph "Event Handling"
        HeaderClicked["headerClicked<br/>EventEmitter<string>"]
        ContextOpened["contextMenuOpened<br/>EventEmitter<MouseEvent>"]
        DragEvents["dragStart, dragEnd, dragEnter<br/>EventEmitter<ColumnHeader>"]
    end
    
    HeaderComponent --> SortingIcon
    HeaderComponent --> ContextMenu
    HeaderComponent --> DragDrop
    HeaderComponent --> HoverEffects
    
    HeaderStyles --> AccentColor
    HeaderStyles --> IconSize
    HeaderStyles --> MaterialDesign
    HeaderStyles --> HighlightStyles
    
    HeaderComponent --> HeaderClicked
    HeaderComponent --> ContextOpened
    HeaderComponent --> DragEvents
```

The header cell component uses Material Design icon buttons with custom sizing and hover effects. The styling system leverages Angular Material's color palette functions to maintain consistency with the overall theme, while providing visual feedback for user interactions through hover states and highlight classes.

Sources: [tensorboard/webapp/widgets/data_table/header_cell_component.ts:1-63](), [tensorboard/webapp/widgets/data_table/header_cell_component.ng.html:1-62](), [tensorboard/webapp/widgets/data_table/header_cell_component.scss:1-95]()

## Component Styling Patterns

TensorBoard's components follow consistent styling patterns that integrate with the theming system while providing flexibility for component-specific customization. The patterns emphasize maintainability and theme consistency across the application.

Key styling patterns include:

- **Theme Integration**: Components use theme mixins and color functions rather than hardcoded colors
- **Dark Mode Support**: CSS class-based dark mode switching with `:host-context()` selectors
- **Material Design Integration**: Consistent use of Angular Material components and design tokens
- **Responsive Design**: Flexible layouts using CSS Grid and Flexbox
- **Icon Standardization**: Consistent icon sizing using CSS custom properties (`--tb-icon-width`, `--tb-icon-height`)

The global theme stylesheet applies Material Design themes to all components and provides base styling for common elements like links and form controls. Component-specific stylesheets extend this foundation with specialized layouts and interactions while maintaining theme consistency.

Sources: [tensorboard/webapp/theme/_tb_theme.template.scss:272-378](), [tensorboard/webapp/widgets/line_chart_v2/line_chart_component.scss:38-64](), [tensorboard/webapp/widgets/data_table/header_cell_component.scss:21-45]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPMENT.md](DEVELOPMENT.md)
- [package.json](package.json)
- [patches/@bazel+concatjs+5.7.0.patch](patches/@bazel+concatjs+5.7.0.patch)
- [patches/BUILD](patches/BUILD)
- [patches/README.md](patches/README.md)
- [tensorboard/defs/defs.bzl](tensorboard/defs/defs.bzl)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This page documents TensorBoard's build system architecture, which is based on Bazel. The build system handles compiling and packaging TensorBoard's components, including Python backend code, TypeScript/JavaScript frontend code, CSS/SASS styles, and HTML templates, into distributable packages.

For information about the web assets pipeline specifically, see [Web Assets Pipeline](#6.1). For details about custom Bazel rules used by TensorBoard, see [Bazel Rules for TensorBoard](#6.2).

## Overview

TensorBoard employs a complex build system to handle its multi-language codebase. The primary technologies used include:

1. **Bazel** - The core build system used to compile and package TensorBoard
2. **TypeScript/JavaScript** - For frontend development, using Angular
3. **Python** - For backend development 
4. **SASS/CSS** - For styling components
5. **Build toolchain integrations** - Including Angular's build tools, ESBuild, and more

The build system is responsible for:
- Compiling TypeScript code to JavaScript
- Processing and bundling web assets (HTML, CSS, JS)
- Building Python packages
- Creating distributable packages (pip package)
- Managing dependencies between components

Sources: [WORKSPACE:1-200](), [package.json:1-137](), [tensorboard/defs/defs.bzl:1-335]()

## Build System Architecture

```mermaid
flowchart TD
    subgraph "Build Inputs"
        PySrc["Python Source\nFiles"]
        TSSrc["TypeScript Source\nFiles"]
        HTMLSrc["HTML Templates"]
        SASSSrc["SASS/CSS Files"]
        Assets["Static Assets"]
    end

    subgraph "Bazel Build System"
        BazelRules["Bazel Rules\n(defs.bzl, web.bzl)"]
        CustomRules["Custom TensorBoard Rules\n(tf_ts_library, tf_web_library, etc.)"]
        NgToolchain["Angular Build Toolchain"]
        ESBuild["ESBuild\n(JS bundling)"]
        BazelPyRules["Python Build Rules"]
    end

    subgraph "Build Outputs"
        WebBundle["Bundled Web Assets\n(webfiles.zip)"]
        PipPackage["Pip Package\n(pip_packages.tar.gz)"]
        JSBundles["JavaScript Bundles"]
    end

    PySrc --> BazelPyRules
    TSSrc --> CustomRules
    TSSrc --> NgToolchain
    HTMLSrc --> CustomRules
    SASSSrc --> CustomRules
    Assets --> CustomRules

    BazelRules --> CustomRules
    BazelRules --> BazelPyRules
    
    CustomRules --> JSBundles
    CustomRules --> WebBundle
    NgToolchain --> JSBundles
    ESBuild --> JSBundles
    BazelPyRules --> PipPackage
    WebBundle --> PipPackage
    JSBundles --> WebBundle
```

Sources: [tensorboard/defs/defs.bzl:1-335](), [WORKSPACE:1-200](), [package.json:1-137]()

## Key Build Rules and Components

TensorBoard defines custom Bazel rules to handle its specific build requirements. These rules are primarily defined in `tensorboard/defs/defs.bzl` and `tensorboard/defs/web.bzl`.

### Core Build Rules

```mermaid
graph TD
    subgraph "Frontend Build Rules"
        tf_ts_library["tf_ts_library\n(TypeScript libraries)"]
        tf_ng_module["tf_ng_module\n(Angular modules)"]
        tf_js_binary["tf_js_binary\n(JavaScript bundles)"]
        tf_ng_prod_js_binary["tf_ng_prod_js_binary\n(Prod-optimized Angular bundles)"]
        tf_sass_binary["tf_sass_binary\n(SASS compilation)"]
        tf_web_library["tf_web_library\n(Web assets)"]
        tb_combine_html["tb_combine_html\n(HTML bundling)"]
    end

    subgraph "Testing Rules"
        tf_ng_web_test_suite["tf_ng_web_test_suite\n(Angular tests)"]
    end

    subgraph "Packaging Rules"
        tensorboard_zip_file["tensorboard_zip_file\n(ZIP packaging)"]
        pip_package["pip_package\n(Python packaging)"]
    end

    tf_ts_library --> tf_ng_module
    tf_ts_library --> tf_js_binary
    tf_ng_module --> tf_ng_prod_js_binary
    tf_ng_module --> tf_ng_web_test_suite
    tf_sass_binary --> tf_web_library
    tf_js_binary --> tf_web_library
    tf_web_library --> tb_combine_html
    tf_web_library --> tensorboard_zip_file
    tb_combine_html --> tensorboard_zip_file
    tensorboard_zip_file --> pip_package
```

Sources: [tensorboard/defs/defs.bzl:29-288](), [tensorboard/defs/web.bzl:269-294](), [tensorboard/defs/zipper.bzl:19-56]()

### Key Build Components Table

| Component | Purpose | Defined In |
|-----------|---------|------------|
| `tf_ts_library` | Compiles TypeScript libraries | `tensorboard/defs/defs.bzl` |
| `tf_ng_module` | Builds Angular modules | `tensorboard/defs/defs.bzl` |
| `tf_js_binary` | Creates JavaScript bundles using ESBuild | `tensorboard/defs/defs.bzl` |
| `tf_ng_prod_js_binary` | Creates production-optimized Angular bundles | `tensorboard/defs/defs.bzl` |
| `tf_sass_binary` | Compiles SASS to CSS | `tensorboard/defs/defs.bzl` |
| `tf_web_library` | Packages web assets | `tensorboard/defs/web.bzl` |
| `tb_combine_html` | Bundles HTML with imported resources | `tensorboard/defs/internal/html.bzl` |
| `tensorboard_zip_file` | Creates ZIP archives of web assets | `tensorboard/defs/zipper.bzl` |
| `Vulcanize` | Java tool for bundling web assets | `tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java` |

Sources: [tensorboard/defs/defs.bzl:29-335](), [tensorboard/defs/web.bzl:269-294](), [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:59-518]()

## Build Process Workflow

The build process for TensorBoard involves several stages, from compiling source code to creating the final distributable packages.

```mermaid
flowchart TD
    SrcCode["Source Code\n(Python, TypeScript, HTML, CSS)"]
    
    subgraph "TypeScript Build Process"
        TSCompile["TypeScript Compilation\n(tf_ts_library)"]
        NgBuild["Angular Build\n(tf_ng_module)"]
        JsBundle["JavaScript Bundling\n(tf_js_binary, tf_ng_prod_js_binary)"]
    end
    
    subgraph "Web Assets Process"
        SassCompile["SASS Compilation\n(tf_sass_binary)"]
        WebPackage["Web Assets Packaging\n(tf_web_library)"]
        HTMLBundle["HTML Bundling\n(tb_combine_html)"]
        Vulcanize["Vulcanize Process\n(inline imports)"]
        WebZip["Web ZIP Creation\n(tensorboard_zip_file)"]
    end
    
    subgraph "Python Build Process"
        PyBuild["Python Build\n(py_library, py_binary)"]
        PyTest["Python Tests\n(py_test)"]
    end
    
    subgraph "Packaging Process"
        PipPkg["Pip Package Build\n(build_pip_package.sh)"]
        WheelPkg["Wheel Package"]
    end
    
    SrcCode --> TSCompile
    SrcCode --> SassCompile
    SrcCode --> PyBuild
    
    TSCompile --> NgBuild
    NgBuild --> JsBundle
    TSCompile --> JsBundle
    
    SassCompile --> WebPackage
    JsBundle --> WebPackage
    WebPackage --> HTMLBundle
    HTMLBundle --> Vulcanize
    Vulcanize --> WebZip
    
    PyBuild --> PyTest
    PyBuild --> PipPkg
    WebZip --> PipPkg
    PipPkg --> WheelPkg
```

Sources: [tensorboard/pip_package/build_pip_package.sh:1-139](), [tensorboard/defs/defs.bzl:29-335](), [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:59-518]()

## TypeScript and Angular Build Process

TensorBoard's frontend is built using TypeScript and Angular. The build process for these components is handled by custom Bazel rules.

### TypeScript Compilation

The `tf_ts_library` rule is responsible for compiling TypeScript code into JavaScript. It wraps the `ts_library` rule from `@npm//@bazel/typescript`.

```mermaid
flowchart TD
    TSSrc["TypeScript Source\n(.ts files)"] --> TSConfig["tsconfig.json"]
    TSSrc --> tf_ts_library["tf_ts_library Rule"]
    TSConfig --> tf_ts_library
    tf_ts_library --> ESM["ES Modules\n(.mjs files)"]
    
    subgraph "Angular-specific"
        TSAngular["Angular TypeScript\n(.ts with @Component)"] --> tf_ng_module["tf_ng_module Rule"]
        tf_ng_module --> AngularCompiled["Compiled Angular\n(with metadata)"]
    end
    
    ESM --> JsBundle["JavaScript Bundle\n(tf_js_binary)"]
    AngularCompiled --> NgBundle["Angular Bundle\n(tf_ng_prod_js_binary)"]
    
    JsBundle --> FinalJS["Final JavaScript\n(.js files)"]
    NgBundle --> FinalJS
```

Sources: [tensorboard/defs/defs.bzl:134-180](), [tensorboard/defs/defs.bzl:29-91](), [tensorboard/defs/defs.bzl:93-127](), [tsconfig.json:1-28]()

### Key Points about TypeScript Compilation

- TensorBoard uses `tf_ts_library` for compiling TypeScript code, which is a wrapper around `ts_library` from `@npm//@bazel/typescript`.
- For Angular components, `tf_ng_module` is used, which enables Angular-specific compilation features.
- JavaScript bundling is done using either `tf_js_binary` (for general JS) or `tf_ng_prod_js_binary` (for Angular production builds).
- `tf_js_binary` uses ESBuild for fast bundling, while `tf_ng_prod_js_binary` uses the Angular build toolchain for optimized production bundles.
- TypeScript compilation is configured through `tsconfig.json` at the root of the repository.

Sources: [tensorboard/defs/defs.bzl:134-180](), [tensorboard/defs/defs.bzl:29-91](), [tensorboard/defs/defs.bzl:93-127](), [tsconfig.json:1-28]()

## Web Asset Processing

TensorBoard uses several custom rules to process web assets such as HTML, CSS, and JavaScript.

### Web Asset Build Process

```mermaid
flowchart TD
    HTMLSrc["HTML Source"] --> tf_web_library["tf_web_library"]
    SASSSrc["SASS Source"] --> tf_sass_binary["tf_sass_binary"]
    JSSrc["JavaScript/TypeScript"] --> tf_ts_library["tf_ts_library"]
    
    tf_sass_binary --> CSSOut["Compiled CSS"]
    tf_ts_library --> JSOut["Compiled JS"]
    
    CSSOut --> tf_web_library
    JSOut --> tf_web_library
    
    tf_web_library --> WebfilesInfo["WebfilesInfo\n(Manifest + Files)"]
    
    WebfilesInfo --> tb_combine_html["tb_combine_html"]
    tb_combine_html --> VulcanizeProcess["Vulcanize Process"]
    
    VulcanizeProcess --> FinalHTML["Final HTML\n(with inlined imports)"]
    VulcanizeProcess --> ExtractedJS["Extracted JavaScript"]
    
    WebfilesInfo --> tensorboard_zip_file["tensorboard_zip_file"]
    FinalHTML --> tensorboard_zip_file
    ExtractedJS --> tensorboard_zip_file
    
    tensorboard_zip_file --> WebfilesZip["webfiles.zip"]
```

Sources: [tensorboard/defs/web.bzl:36-291](), [tensorboard/defs/internal/html.bzl:20-137](), [tensorboard/defs/zipper.bzl:19-56](), [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:59-518]()

### Vulcanize Process

The Vulcanize process is a key part of web asset processing, responsible for inlining HTML imports and extracting JavaScript to create optimized bundles.

```mermaid
flowchart TD
    HtmlInput["HTML Input\n(with imports)"] --> VulcanizeJava["Vulcanize.java"]
    Manifests["WebFiles Manifests"] --> VulcanizeJava
    
    VulcanizeJava --> ParseHTML["Parse HTML"]
    ParseHTML --> ProcessImports["Process HTML Imports"]
    ProcessImports --> InlineStyles["Inline CSS Stylesheets"]
    InlineStyles --> InlineScripts["Process Scripts"]
    
    subgraph "Script Processing"
        InlineScripts --> ExtractJS["Extract JS to Separate File"]
        InlineScripts --> InlineJS["Inline Script Content"]
    end
    
    ExtractJS --> OutputJS["Output JS Bundle"]
    InlineJS --> FlattenHTML["Flatten HTML Structure"]
    FlattenHTML --> OutputHTML["Output HTML File"]
```

Sources: [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:59-518](), [tensorboard/defs/internal/html.bzl:20-137]()

## Python Packaging

TensorBoard's Python components are packaged using a custom build process defined in `tensorboard/pip_package/build_pip_package.sh`.

### Python Package Build Process

```mermaid
flowchart TD
    BazelBuild["Bazel Build\n(//tensorboard:lib, etc.)"] --> BuildPipPkg["build_pip_package.sh"]
    
    subgraph "build_pip_package.sh"
        CopyFiles["Copy Files to Temp Directory"]
        MoveFiles["Move Files to Correct Structure"]
        VendorLibs["Add Vendored Libraries"]
        BuildWheel["Build Wheel Package"]
    end
    
    BuildPipPkg --> CopyFiles
    CopyFiles --> MoveFiles
    MoveFiles --> VendorLibs
    VendorLibs --> BuildWheel
    
    BuildWheel --> WheelFile["Wheel File\n(.whl)"]
    WheelFile --> PipPackage["pip_packages.tar.gz"]
```

Sources: [tensorboard/pip_package/build_pip_package.sh:1-139](), [tensorboard/pip_package/setup.py:1-87](), [tensorboard/pip_package/BUILD:1-120]()

### Key Components in Python Packaging

The Python packaging process includes several important steps:

1. Bazel builds the TensorBoard Python library and other components
2. `build_pip_package.sh` script:
   - Copies necessary files to a temporary directory
   - Restructures the files to match the desired package layout
   - Adds vendored libraries (html5lib, bleach, webencodings)
   - Builds a wheel package using setuptools
3. The result is a Python wheel file that can be installed via pip

Sources: [tensorboard/pip_package/build_pip_package.sh:1-139](), [tensorboard/pip_package/setup.py:1-87](), [tensorboard/pip_package/BUILD:1-120]()

## Dependency Management

TensorBoard manages its dependencies through multiple mechanisms:

### Bazel Dependencies

Bazel dependencies are defined in the `WORKSPACE` file and loaded through various workspaces:

```mermaid
flowchart TD
    WORKSPACE["WORKSPACE file"] --> BazelDeps["Bazel Dependencies\n(http_archive, etc.)"]
    WORKSPACE --> ThirdParty["third_party/workspace.bzl"]
    
    ThirdParty --> TBWorkspace["tensorboard_workspace()"]
    
    TBWorkspace --> FontsWS["tensorboard_fonts_workspace()"]
    TBWorkspace --> PythonWS["tensorboard_python_workspace()"]
    TBWorkspace --> JsWS["tensorboard_js_workspace()"]
    TBWorkspace --> RustWS["tensorboard_rust_workspace()"]
    
    WORKSPACE --> YarnInstall["yarn_install\n(npm dependencies)"]
    YarnInstall --> NodeModules["@npm//node_modules"]
```

Sources: [WORKSPACE:1-200](), [third_party/workspace.bzl:1-141](), [package.json:1-137]()

### NPM/Yarn Dependencies

Frontend dependencies are managed through `package.json` and `yarn.lock`:

1. The `package.json` file defines required NPM packages and their versions
2. The `yarn.lock` file locks the exact versions of all dependencies
3. Bazel's `yarn_install` rule in `WORKSPACE` makes these dependencies available to the build system

Sources: [package.json:1-137](), [WORKSPACE:86-99]()

## Build System Integration with CI/CD

The build system is integrated with CI/CD workflows through GitHub Actions and release processes:

```mermaid
flowchart TD
    GitRepo["GitHub Repository"] --> PREvent["Pull Request Event"]
    GitRepo --> PushEvent["Push to Main Event"]
    
    PREvent --> GHActions["GitHub Actions\nCI/CD Pipeline"]
    PushEvent --> GHActions
    
    GHActions --> BazelBuild["Bazel Build\n(//tensorboard:all)"]
    GHActions --> BazelTest["Bazel Test\n(//tensorboard:all)"]
    
    BazelBuild --> BuildPkg["Build Pip Package"]
    BazelTest --> TestResult["Test Results"]
    
    BuildPkg --> UploadArtifact["Upload Build Artifact"]
    TestResult --> PRStatus["PR Status Check"]
    
    PushEvent --> NightlyRelease["Nightly Release Workflow"]
    NightlyRelease --> BuildNightly["Build Nightly Package"]
    BuildNightly --> PublishPyPI["Publish to PyPI"]
```

Sources: [WORKSPACE:22-25](), [package.json:9-14]()

## Summary

TensorBoard's build system is a sophisticated integration of Bazel, custom build rules, and various toolchains for processing different types of source files. The system is designed to handle the diverse components of TensorBoard, from Python backend code to TypeScript/Angular frontend code, and package them into distributable formats.

Key aspects of the build system include:

1. **Custom Bazel rules** for building TypeScript/JavaScript, bundling web assets, and packaging the application
2. **Integration with Angular build toolchain** for optimized production builds
3. **Vulcanize process** for HTML bundling and optimization
4. **Python packaging** to create pip-installable packages
5. **Dependency management** through Bazel and Yarn

Understanding the build system is essential for contributors who want to make changes to TensorBoard, particularly those working on the frontend components.

Sources: [tensorboard/defs/defs.bzl:1-335](), [WORKSPACE:1-200](), [package.json:1-137](), [tensorboard/pip_package/build_pip_package.sh:1-139]()

---

# Page: Frontend Build Infrastructure

# Frontend Build Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPMENT.md](DEVELOPMENT.md)
- [package.json](package.json)
- [patches/@bazel+concatjs+5.7.0.patch](patches/@bazel+concatjs+5.7.0.patch)
- [patches/BUILD](patches/BUILD)
- [patches/README.md](patches/README.md)
- [tensorboard/defs/defs.bzl](tensorboard/defs/defs.bzl)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This document explains TensorBoard's frontend build infrastructure, focusing on the package management, TypeScript compilation, and Angular build tools that power the modern web frontend. For information about the overall build system architecture, see [Build System](#6).

## Overview

The frontend build infrastructure provides the foundation for developing and building TensorBoard's Angular-based web application. It centers around Yarn for package management, TypeScript for compilation, and Angular CLI build tools for bundling and optimization, all integrated with Bazel for the overall build system.

## Frontend Build Infrastructure Components

```mermaid
flowchart TD
    subgraph "Frontend Build Infrastructure"
        PackageJSON["package.json"] --> YarnInstall["yarn install"]
        YarnLock["yarn.lock"] --> YarnInstall
        YarnInstall --> NodeModules["node_modules/"]
        
        TSConfig["tsconfig.json"] --> TSCompiler["TypeScript Compiler"]
        TSSources["TypeScript Sources"] --> TSCompiler
        TSCompiler --> JSModules["JavaScript Modules"]
        
        AngularCLI["@angular/cli"] --> BuildAngular["@angular-devkit/build-angular"]
        BuildAngular --> AngularCompiler["@angular/compiler-cli"]
        AngularCompiler --> AOTCompilation["AOT Compilation"]
        
        NodeModules --> TSCompiler
        NodeModules --> BuildAngular
        
        JSModules --> Bazel["Bazel Integration\n(tf_ts_library, tf_js_binary)"]
        AOTCompilation --> Bazel
        Bazel --> FinalAssets["Final Web Assets"]
    end
```

Sources: [package.json](), [yarn.lock](), [tsconfig.json](), [tensorboard/defs/defs.bzl]()

## Package Management with Yarn

TensorBoard uses Yarn as its package manager for frontend dependencies. The package management system is controlled by two key files:

| File | Purpose | Management |
|------|---------|------------|
| `package.json` | Defines direct dependencies and scripts | Manually edited by developers |
| `yarn.lock` | Locks transitive dependency versions | Automatically generated by Yarn |

### Key Dependencies

The `package.json` file defines several categories of dependencies:

**Angular Framework Dependencies:**
- `@angular/core`, `@angular/common`, `@angular/router` - Core Angular framework
- `@angular/material`, `@angular/cdk` - Material Design components
- `@angular/animations`, `@angular/forms` - Angular feature modules

**State Management:**
- `@ngrx/store`, `@ngrx/effects` - NgRx state management

**Build Tools:**
- `@angular/cli`, `@angular-devkit/build-angular` - Angular CLI build system
- `@angular/compiler-cli` - Angular AOT compiler
- `typescript` - TypeScript compiler

**Development Tools:**
- `@bazel/typescript`, `@bazel/concatjs` - Bazel integration
- `karma`, `jasmine-core` - Testing framework
- `prettier` - Code formatting

Sources: [package.json:67-135](), [yarn.lock:1-10]()

## Build Scripts

The `package.json` file defines several build scripts that orchestrate the frontend build process:

```json
{
  "scripts": {
    "postinstall": "patch-package",
    "build": "bazel build //...",
    "test": "ibazel test //...",
    "lint": "prettier --check 'tensorboard/**/*.'{css,html,js,ts,scss} .github/**/*.yml",
    "fix-lint": "prettier --write 'tensorboard/**/*.'{css,html,js,ts,scss} .github/**/*.yml"
  }
}
```

- `postinstall`: Applies patches to npm packages using `patch-package`
- `build`: Builds the entire project using Bazel
- `test`: Runs tests with file watching using `ibazel`
- `lint`/`fix-lint`: Code formatting using Prettier

Sources: [package.json:9-15]()

## TypeScript Configuration and Compilation

TensorBoard uses TypeScript for type-safe JavaScript development. The TypeScript configuration is defined in `tsconfig.json` and integrated with custom Bazel rules.

### TypeScript Configuration

```mermaid
flowchart TD
    subgraph "TypeScript Build Configuration"
        TSConfig["tsconfig.json"] --> CompilerOptions["CompilerOptions"]
        CompilerOptions --> StrictMode["strict: true"]
        CompilerOptions --> ModuleSystem["module: es2022"]
        CompilerOptions --> TargetES["lib: ['dom', 'es2021']"]
        CompilerOptions --> Decorators["experimentalDecorators: true"]
        
        TSConfig --> AngularOptions["angularCompilerOptions"]
        AngularOptions --> StrictTemplates["strictTemplates: true"]
        
        TSSources["TypeScript Sources"] --> TSLibraryRule["tf_ts_library"]
        TSConfig --> TSLibraryRule
        TSLibraryRule --> ESModules["ES Modules (.mjs)"]
        TSLibraryRule --> DeclarationFiles["Declaration Files (.d.ts)"]
    end
```

The `tsconfig.json` file configures TypeScript compilation with:

- **Strict type checking**: `strict: true`, `exactOptionalPropertyTypes: true`
- **Modern JavaScript**: `module: es2022`, `lib: ["dom", "es2021"]`
- **Angular support**: `experimentalDecorators: true`, `emitDecoratorMetadata: true`
- **Optimization**: `importHelpers: true`, `skipLibCheck: true`

### Custom TypeScript Build Rule

The `tf_ts_library` rule extends the standard `ts_library` with TensorBoard-specific configurations:

```python
def tf_ts_library(srcs = [], strict_checks = True, **kwargs):
    tsconfig = "//:tsconfig.json"
    
    if strict_checks == False:
        tsconfig = "//:tsconfig-lax"
    
    ts_library(
        srcs = new_srcs,
        tsconfig = tsconfig,
        prodmode_target = "es2020",
        devmode_target = "es2020",
        devmode_module = "esnext",
        **kwargs
    )
```

Sources: [tsconfig.json:1-27](), [tensorboard/defs/defs.bzl:134-180]()

## Angular Build Tools Integration

TensorBoard integrates Angular's build tools through several Angular DevKit packages that provide compilation and bundling capabilities.

### Angular Build System Components

```mermaid
flowchart TD
    subgraph "Angular Build System"
        AngularCLI["@angular/cli"] --> BuildAngular["@angular-devkit/build-angular"]
        BuildAngular --> AngularCompiler["@angular/compiler-cli"]
        
        AngularCompiler --> AOTCompiler["AOT Compiler"]
        AOTCompiler --> OptimizedCode["Optimized Angular Code"]
        
        BuildAngular --> WebpackConfig["Webpack Configuration"]
        WebpackConfig --> EsbuildWasm["esbuild-wasm"]
        WebpackConfig --> TerserMinify["terser (minification)"]
        
        BuildAngular --> AngularArchitect["@angular-devkit/architect"]
        AngularArchitect --> BuildTasks["Build Tasks"]
        
        AngularBuildTooling["@angular/build-tooling"] --> AppBundle["app_bundle"]
        AppBundle --> ProdOptimizations["Production Optimizations"]
    end
```

### Key Angular Build Dependencies

From the `yarn.lock` file, TensorBoard uses specific versions of Angular build tools:

- `@angular-devkit/build-angular@15.2.9` - Main Angular build system
- `@angular-devkit/architect@0.1502.9` - Build task orchestration
- `@angular/compiler-cli@15.2.9` - Angular template compiler
- `@angular/build-tooling` - Custom Angular build tooling (private builds)

### Angular Build Configuration

The Angular build system is configured through dependencies in `package.json`:

```json
{
  "devDependencies": {
    "@angular-devkit/build-angular": "^15.2.9",
    "@angular/cli": "^15.2.9",
    "@angular/compiler-cli": "^15.2.9"
  }
}
```

Sources: [yarn.lock:97-163](), [package.json:31-35](), [tensorboard/defs/defs.bzl:93-127]()

## Bundling and Optimization

TensorBoard uses different bundling strategies for development and production builds, leveraging both esbuild and Angular's build tools.

### Development Bundling (tf_js_binary)

The `tf_js_binary` rule uses esbuild for fast development builds:

```mermaid
flowchart TD
    subgraph "Development Build Process"
        ESModules["ES Modules (.mjs)"] --> EsbuildRule["esbuild Rule"]
        EsbuildRule --> EsbuildConfig["esbuild Configuration"]
        
        EsbuildConfig --> FormatIIFE["format: 'iife'"]
        EsbuildConfig --> ResolveExt["resolveExtensions: ['.mjs', '.js']"]
        EsbuildConfig --> MainFields["mainFields: ['browser', 'es2015', 'module']"]
        EsbuildConfig --> MinifyFalse["minify: false (dev_mode_only)"]
        
        EsbuildConfig --> DevBundle["Development Bundle"]
    end
```

### Production Angular Bundling (tf_ng_prod_js_binary)

For production Angular applications, TensorBoard uses Angular's `app_bundle` tool:

```mermaid
flowchart TD
    subgraph "Production Angular Build"
        AngularSources["Angular Sources"] --> AppBundle["app_bundle"]
        AppBundle --> AOTCompilation["AOT Compilation"]
        AppBundle --> TreeShaking["Tree Shaking"]
        AppBundle --> MinifiedJS["Minified JS (.min.js)"]
        
        MinifiedJS --> CopyFile["copy_file Rule"]
        CopyFile --> FinalBundle["Final Production Bundle"]
    end
```

The `tf_ng_prod_js_binary` rule integrates with Angular's build tooling:

```python
def tf_ng_prod_js_binary(name, compile, **kwargs):
    app_bundle_name = "%s_app_bundle" % name
    app_bundle(
        name = app_bundle_name,
        **kwargs
    )
    
    copy_file(
        name = name,
        src = "%s.min.js" % app_bundle_name,
        out = "%s.js" % name,
    )
```

Sources: [tensorboard/defs/defs.bzl:29-91](), [tensorboard/defs/defs.bzl:93-127]()

## Package Patches and Customizations

TensorBoard uses `patch-package` to apply custom patches to npm dependencies. This allows for specific modifications to third-party packages without waiting for upstream fixes.

### Patch System

```mermaid
flowchart TD
    subgraph "Package Patching System"
        YarnInstall["yarn install"] --> PostInstall["postinstall script"]
        PostInstall --> PatchPackage["patch-package"]
        
        PatchPackage --> BazelPatch["@bazel/concatjs patch"]
        PatchPackage --> AngularPatch["@angular/build-tooling patch"]
        
        BazelPatch --> KarmaConfig["karma.conf.js modifications"]
        AngularPatch --> EsbuildPlugin["esbuild-plugin.mjs modifications"]
        
        KarmaConfig --> PatchedPackages["Patched node_modules"]
        EsbuildPlugin --> PatchedPackages
    end
```

### Active Patches

TensorBoard maintains patches for:

1. **@bazel/concatjs@5.7.0**: Adds `--no-sandbox` flag to Chrome launcher for better CI compatibility
2. **@angular/build-tooling**: Modifies Angular optimization esbuild plugin

The patches are applied automatically during the `postinstall` phase:

```json
{
  "scripts": {
    "postinstall": "patch-package"
  }
}
```

Sources: [package.json:10](), [patches/@bazel+concatjs+5.7.0.patch:1-22](), [patches/README.md:1-18]()

## Testing Infrastructure

The frontend build infrastructure includes comprehensive testing capabilities using Karma and Jasmine, integrated with Angular's testing tools.

### Test Infrastructure Components

```mermaid
flowchart TD
    subgraph "Frontend Testing Infrastructure"
        TestSources["Test Sources (.spec.ts)"] --> TSLibrary["tf_ts_library"]
        TSLibrary --> TestBundle["Test Bundle"]
        
        TestBundle --> ExtractJSOutput["extract_js_module_output"]
        ExtractJSOutput --> SpecBundle["spec_bundle"]
        
        SpecBundle --> KarmaTest["karma_web_test_suite"]
        KarmaTest --> KarmaLaunchers["karma-chrome-launcher\nkarma-firefox-launcher"]
        
        KarmaTest --> JasmineCore["jasmine-core"]
        KarmaTest --> ZoneJS["zone.js (testing)"]
        
        InitializeTestbed["//tensorboard/webapp/testing:initialize_testbed"] --> ExtractJSOutput
    end
```

### Test Rule Integration

TensorBoard uses a custom `tf_ng_web_test_suite` rule that integrates Angular testing with Bazel:

```python
def tf_ng_web_test_suite(name, deps = [], **kwargs):
    extract_js_module_output(
        name = "%s_devmode_deps" % name,
        deps = [
            "//tensorboard/webapp/testing:initialize_testbed",
        ] + deps,
        # ... configuration
    )
    
    spec_bundle(
        name = "%s_bundle" % name,
        deps = ["%s_devmode_deps" % name],
        # ... configuration
    )
    
    karma_web_test_suite(
        name = name,
        bootstrap = [
            "@npm//:node_modules/zone.js/dist/zone-evergreen.js",
            "@npm//:node_modules/zone.js/dist/zone-testing.js",
            "@npm//:node_modules/reflect-metadata/Reflect.js",
        ],
        deps = ["%s_bundle" % name],
    )
```

Sources: [tensorboard/defs/defs.bzl:182-237](), [package.json:52-58]()

## Development Workflow

The frontend build infrastructure supports both development and production workflows through various npm scripts and Bazel integration.

### Development Commands

```mermaid
flowchart TD
    subgraph "Development Workflow"
        YarnInstall["yarn install"] --> Dependencies["Install Dependencies"]
        Dependencies --> DevServer["Development Server"]
        
        DevServer --> IbazelRun["ibazel run tensorboard:dev"]
        IbazelRun --> FileWatcher["File Watcher"]
        FileWatcher --> AutoRebuild["Automatic Rebuild"]
        
        TestCommand["yarn test"] --> IbazelTest["ibazel test //..."]
        IbazelTest --> TestWatcher["Test File Watcher"]
        
        LintCommand["yarn lint"] --> Prettier["prettier --check"]
        LintCommand --> FixLint["yarn fix-lint"]
        FixLint --> PrettierWrite["prettier --write"]
    end
```

### Key Development Commands

From the `package.json` scripts and development documentation:

- **Development Server**: `ibazel run tensorboard:dev -- --logdir path/to/logs`
- **Testing**: `ibazel test //tensorboard/webapp/... --test_output=all`
- **Linting**: `yarn lint` (check) and `yarn fix-lint` (fix)
- **Dependency Management**: `yarn add/upgrade/remove` followed by `yarn run yarn-deduplicate`

### Development Features

The build infrastructure provides:

1. **File Watching**: `ibazel` provides automatic rebuilds on file changes
2. **Fast Builds**: Development target (`:dev`) skips vulcanization for faster builds
3. **Testing Integration**: Angular testing with Karma and Jasmine
4. **Code Formatting**: Prettier integration for consistent code style
5. **Dependency Deduplication**: `yarn-deduplicate` for optimized `node_modules`

Sources: [package.json:9-15](), [DEVELOPMENT.md:78-110]()

## Integration with Bazel

The web assets pipeline is deeply integrated with the Bazel build system. This integration is established in the WORKSPACE file through dependencies like:

```python
yarn_install(
    name = "npm",
    data = [
        "//patches:@angular+build-tooling+0.0.0-7d103b83a07f132629592fc9918ce17d42a5e382.patch",
        "//patches:@bazel+concatjs+5.7.0.patch",
    ],
    exports_directories_only = False,
    package_json = "//:package.json",
    yarn_lock = "//:yarn.lock",
)

# Load esbuild rules for bazel.
load("@build_bazel_rules_nodejs//toolchains/esbuild:esbuild_repositories.bzl", "esbuild_repositories")
esbuild_repositories(npm_repository = "npm")

# SASS rules
http_archive(
    name = "io_bazel_rules_sass",
    # Configuration details...
)
```

Sources: [WORKSPACE:86-120]()

These integrations ensure that the necessary tools for processing web assets are available during the build process.

---

# Page: Web Assets Pipeline

# Web Assets Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/defs/hacks.bzl](tensorboard/defs/hacks.bzl)
- [tensorboard/defs/internal/html.bzl](tensorboard/defs/internal/html.bzl)
- [tensorboard/defs/web.bzl](tensorboard/defs/web.bzl)
- [tensorboard/defs/zipper.bzl](tensorboard/defs/zipper.bzl)
- [tensorboard/plugins/graph/tf_graph_app/BUILD](tensorboard/plugins/graph/tf_graph_app/BUILD)
- [third_party/fonts.bzl](third_party/fonts.bzl)

</details>



## Purpose and Scope

The Web Assets Pipeline is TensorBoard's build system component responsible for processing, bundling, and optimizing web assets including HTML, JavaScript, CSS, fonts, and other resources. This pipeline transforms source assets into production-ready bundles that can be served by the TensorBoard web application.

For information about the broader frontend build infrastructure, see [Frontend Build Infrastructure](#6.1). For details about custom Bazel rules used throughout TensorBoard, see [Bazel Rules for TensorBoard](#6.3).

## Pipeline Overview

The Web Assets Pipeline operates as a series of Bazel rules that process different types of web assets through various transformation stages. The pipeline handles dependency resolution, asset bundling, optimization, and packaging for deployment.

```mermaid
graph TB
    subgraph "Source Assets"
        HTML["HTML Files"]
        TS["TypeScript Files"]
        CSS["CSS Files"]
        Fonts["Font Files"]
        Images["Image Assets"]
    end
    
    subgraph "Processing Rules"
        tf_web_library["tf_web_library"]
        tb_combine_html["tb_combine_html"]
        tensorboard_typescript_bundle["tensorboard_typescript_bundle"]
        tensorboard_zip_file["tensorboard_zip_file"]
    end
    
    subgraph "Optimization Tools"
        Vulcanize["Vulcanize Tool"]
        WebfilesValidator["WebfilesValidator"]
        Zipper["Zipper Tool"]
    end
    
    subgraph "Output Assets"
        BundledHTML["Bundled HTML"]
        OptimizedJS["Optimized JavaScript"]
        PackagedAssets["Packaged Assets"]
        ZipFile["Distribution ZIP"]
    end
    
    HTML --> tf_web_library
    TS --> tensorboard_typescript_bundle
    CSS --> tf_web_library
    Fonts --> tf_web_library
    Images --> tf_web_library
    
    tf_web_library --> tb_combine_html
    tensorboard_typescript_bundle --> tf_web_library
    tb_combine_html --> Vulcanize
    tf_web_library --> WebfilesValidator
    
    Vulcanize --> BundledHTML
    WebfilesValidator --> OptimizedJS
    tf_web_library --> tensorboard_zip_file
    tensorboard_zip_file --> Zipper
    Zipper --> ZipFile
    
    BundledHTML --> PackagedAssets
    OptimizedJS --> PackagedAssets
```

Sources: [tensorboard/defs/web.bzl:1-294](), [tensorboard/defs/internal/html.bzl:1-138](), [tensorboard/defs/zipper.bzl:1-57](), [tensorboard/defs/hacks.bzl:1-82]()

## Core Web Library Rule

The `tf_web_library` rule serves as the primary entry point for processing web assets. It handles dependency resolution, path mapping, and validation of web resources.

```mermaid
graph TB
    subgraph "tf_web_library Implementation"
        _tf_web_library["_tf_web_library()"]
        _make_manifest["_make_manifest()"]
        _run_webfiles_validator["_run_webfiles_validator()"]
        _add_webpath["_add_webpath()"]
    end
    
    subgraph "Input Processing"
        srcs["srcs attribute"]
        deps["deps attribute"]
        path["path attribute"]
        strip_prefix["strip_prefix attribute"]
    end
    
    subgraph "Validation & Output"
        WebFilesInfo["WebFilesInfo provider"]
        ClosureJsLibraryInfo["ClosureJsLibraryInfo provider"]
        DefaultInfo["DefaultInfo provider"]
        WebfilesServer["WebfilesServer executable"]
    end
    
    srcs --> _tf_web_library
    deps --> _tf_web_library
    path --> _tf_web_library
    strip_prefix --> _tf_web_library
    
    _tf_web_library --> _make_manifest
    _tf_web_library --> _run_webfiles_validator
    _tf_web_library --> _add_webpath
    
    _make_manifest --> WebFilesInfo
    _run_webfiles_validator --> WebFilesInfo
    _tf_web_library --> ClosureJsLibraryInfo
    _tf_web_library --> DefaultInfo
    _tf_web_library --> WebfilesServer
```

The rule processes source files by:
1. Validating input attributes and paths [tensorboard/defs/web.bzl:36-53]()
2. Extracting and processing dependencies [tensorboard/defs/web.bzl:54-58]()
3. Mapping source files to web paths [tensorboard/defs/web.bzl:59-83]()
4. Running strict dependency validation [tensorboard/defs/web.bzl:84-89]()
5. Generating development server configuration [tensorboard/defs/web.bzl:90-123]()

Sources: [tensorboard/defs/web.bzl:36-157](), [tensorboard/defs/web.bzl:269-291]()

## HTML Vulcanization Process

The `tb_combine_html` rule implements HTML vulcanization, which combines multiple HTML files and their imports into a single optimized document.

```mermaid
graph LR
    subgraph "HTML Vulcanization Flow"
        input_path["input_path"]
        deps["deps (WebFilesInfo)"]
        Vulcanize["Vulcanize executable"]
        output_html["Combined HTML"]
        output_js["Extracted JavaScript"]
    end
    
    subgraph "Manifest Generation"
        manifest_srcs["manifest_srcs[]"]
        manifest_file["manifest.pbtxt"]
        WebFilesInfo_output["WebFilesInfo provider"]
    end
    
    input_path --> Vulcanize
    deps --> Vulcanize
    Vulcanize --> output_html
    Vulcanize --> output_js
    
    output_html --> manifest_srcs
    output_js --> manifest_srcs
    manifest_srcs --> manifest_file
    manifest_file --> WebFilesInfo_output
```

The vulcanization process:
1. Extracts manifests and files from dependencies [tensorboard/defs/internal/html.bzl:28-32]()
2. Runs the Vulcanize tool with input paths and manifests [tensorboard/defs/internal/html.bzl:35-53]()
3. Generates webfiles manifest for the output [tensorboard/defs/internal/html.bzl:55-78]()
4. Provides WebFilesInfo for downstream consumers [tensorboard/defs/internal/html.bzl:81-99]()

Sources: [tensorboard/defs/internal/html.bzl:20-137](), [tensorboard/defs/web.bzl:34]()

## TypeScript Bundling System

The `tensorboard_typescript_bundle` function handles TypeScript module bundling by concatenating sources within namespace blocks while removing import statements.

```mermaid
graph TB
    subgraph "TypeScript Bundle Generation"
        namespace_srcs["namespace_srcs dict"]
        namespace_symbol_aliases["namespace_symbol_aliases"]
        namespace_symbol_aliases_public["namespace_symbol_aliases_public"]
        genrule["genrule command"]
    end
    
    subgraph "Processing Steps"
        namespace_iteration["For each namespace"]
        src_iteration["For each source file"]
        import_removal["Remove ^import lines"]
        namespace_wrapping["Wrap in namespace blocks"]
        symbol_aliasing["Add symbol aliases"]
    end
    
    subgraph "Output Generation"
        bundled_ts["Bundled TypeScript"]
        declaration_file["Declaration file (.d.ts)"]
    end
    
    namespace_srcs --> namespace_iteration
    namespace_symbol_aliases --> symbol_aliasing
    namespace_symbol_aliases_public --> symbol_aliasing
    
    namespace_iteration --> src_iteration
    src_iteration --> import_removal
    import_removal --> namespace_wrapping
    namespace_wrapping --> symbol_aliasing
    symbol_aliasing --> genrule
    
    genrule --> bundled_ts
    genrule --> declaration_file
```

The bundling process uses `sed` commands to:
1. Remove import statements: `sed 's!^import !// import !'` [tensorboard/defs/hacks.bzl:69]()
2. Transform export declarations: `sed 's!^export declare !export !'` [tensorboard/defs/hacks.bzl:70]()
3. Remove export statements: `sed '/^export .* from /d'` [tensorboard/defs/hacks.bzl:71]()
4. Remove export blocks: `sed '/^export {.*};$$/d'` [tensorboard/defs/hacks.bzl:72]()

Sources: [tensorboard/defs/hacks.bzl:18-81]()

## Asset Packaging and Distribution

The `tensorboard_zip_file` rule packages processed web assets into distributable ZIP files for deployment.

```mermaid
graph TB
    subgraph "Zip File Generation"
        deps_webfiles["deps (WebFilesInfo)"]
        extract_providers["extract_providers()"]
        unfurl["unfurl()"]
        manifests["manifests depset"]
        files["files depset"]
        Zipper["Zipper executable"]
        zip_output["ZIP file output"]
    end
    
    subgraph "Dependency Processing"
        WebFilesInfo_deps["WebFilesInfo providers"]
        manifests_collection["Collect manifests"]
        files_collection["Collect data_runfiles"]
        webpaths["webpaths depset"]
    end
    
    deps_webfiles --> extract_providers
    extract_providers --> unfurl
    unfurl --> WebFilesInfo_deps
    
    WebFilesInfo_deps --> manifests_collection
    WebFilesInfo_deps --> files_collection
    WebFilesInfo_deps --> webpaths
    
    manifests_collection --> manifests
    files_collection --> files
    manifests --> Zipper
    files --> Zipper
    Zipper --> zip_output
```

The packaging process:
1. Extracts WebFilesInfo providers from dependencies [tensorboard/defs/zipper.bzl:20-21]()
2. Collects manifests and files from all dependencies [tensorboard/defs/zipper.bzl:22-24]()
3. Runs the Zipper tool with collected inputs [tensorboard/defs/zipper.bzl:25-33]()
4. Generates DefaultInfo with the ZIP file and runfiles [tensorboard/defs/zipper.bzl:34-40]()

Sources: [tensorboard/defs/zipper.bzl:19-56]()

## Font and External Asset Management

The pipeline includes sophisticated handling of external assets, particularly fonts, through the `tensorboard_fonts_workspace` function.

The font management system downloads and processes Google Fonts:
1. Downloads font files with SHA256 verification [third_party/fonts.bzl:24-378]()
2. Generates CSS @font-face declarations [third_party/fonts.bzl:419-910]()
3. Creates HTML wrapper with font loading optimization [third_party/fonts.bzl:397-915]()
4. Provides `web_library` target for consumption [third_party/fonts.bzl:388-396]()

External assets are handled through the `external_assets` attribute in `tf_web_library`, which maps webpaths to local file paths [tensorboard/defs/web.bzl:282]().

Sources: [third_party/fonts.bzl:17-917](), [tensorboard/defs/web.bzl:282]()

## Integration Example

The Graph plugin demonstrates typical pipeline usage:

```mermaid
graph TB
    subgraph "Graph Plugin Asset Pipeline"
        tf_ts_library["tf_ts_library (tf_graph_app)"]
        tf_js_binary["tf_js_binary (tf_graph_app_js_binary)"]
        tf_web_library["tf_web_library (tf_graph_app_bundle)"]
        tb_combine_html["tb_combine_html (binary)"]
    end
    
    subgraph "Input Sources"
        typescript_srcs["TypeScript sources"]
        html_template["HTML template"]
        roboto_fonts["@com_google_fonts_roboto"]
    end
    
    subgraph "Build Outputs"
        compiled_js["Compiled JavaScript"]
        bundled_assets["Bundled web assets"]
        vulcanized_html["Vulcanized HTML"]
    end
    
    typescript_srcs --> tf_ts_library
    tf_ts_library --> tf_js_binary
    tf_js_binary --> compiled_js
    
    compiled_js --> tf_web_library
    html_template --> tf_web_library
    roboto_fonts --> tf_web_library
    tf_web_library --> bundled_assets
    
    bundled_assets --> tb_combine_html
    tb_combine_html --> vulcanized_html
```

This example shows:
1. TypeScript compilation through `tf_ts_library` [tensorboard/plugins/graph/tf_graph_app/BUILD:8-23]()
2. JavaScript binary generation with `tf_js_binary` [tensorboard/plugins/graph/tf_graph_app/BUILD:25-31]()
3. Web asset bundling with `tf_web_library` [tensorboard/plugins/graph/tf_graph_app/BUILD:33-43]()
4. HTML vulcanization with `tb_combine_html` [tensorboard/plugins/graph/tf_graph_app/BUILD:45-52]()

Sources: [tensorboard/plugins/graph/tf_graph_app/BUILD:1-53]()

---

# Page: Bazel Rules for TensorBoard

# Bazel Rules for TensorBoard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [tensorboard/defs/hacks.bzl](tensorboard/defs/hacks.bzl)
- [tensorboard/defs/internal/html.bzl](tensorboard/defs/internal/html.bzl)
- [tensorboard/defs/web.bzl](tensorboard/defs/web.bzl)
- [tensorboard/defs/zipper.bzl](tensorboard/defs/zipper.bzl)
- [tensorboard/plugins/graph/tf_graph_app/BUILD](tensorboard/plugins/graph/tf_graph_app/BUILD)
- [third_party/fonts.bzl](third_party/fonts.bzl)

</details>



## Introduction

This document describes the custom Bazel rules used to build TensorBoard's frontend and backend components. TensorBoard uses Bazel as its build system, with a set of specialized rules to handle TypeScript, web components, asset processing, and distribution. These custom rules streamline the build process and ensure consistent output across different platforms.

For information about the overall build system architecture, see [Build System](#6).

Sources: [tensorboard/defs/web.bzl:15-16]()

## Core Bazel Rules

TensorBoard defines several custom Bazel rules to handle different aspects of the build process. These rules extend or wrap standard Bazel rules with TensorBoard-specific configurations.

### Web Library Rules

#### tf_web_library

The `tf_web_library` rule is the primary rule for building web components and libraries in TensorBoard. It supports TypeScript compilation and creates web-compatible assets.

```
tf_web_library(
    name = "my_web_library",
    srcs = ["index.html", "script.js"],
    path = "/my_component",
    deps = [...],
)
```

Key features:
- Handles web assets and dependencies through the `WebFilesInfo` provider
- Manages web paths and URL resolution
- Creates a development web server for testing
- Performs strict dependency checking with the `WebfilesValidator`
- Supports TypeScript files (with deprecation warning to use `tf_ts_library`)

The rule implementation processes source files, validates dependencies, and creates manifest files for the web server:

```mermaid
graph TD
    srcs["Source Files"] -->|processed by| manifest["_make_manifest()"]
    deps["Dependencies"] -->|validated by| validator["_run_webfiles_validator()"]
    manifest -->|creates| webpaths["WebFilesInfo"]
    validator -->|creates| dummy["Dummy File"]
    webpaths -->|used by| devserver["Development Server"]
```

Sources: [tensorboard/defs/web.bzl:36-291]()

### TypeScript Configuration Rules

#### ts_config

The `ts_config` rule provides TypeScript configuration for TensorBoard projects.

```
ts_config(
    name = "tsconfig-lax",
    src = "tsconfig-lax.json",
    deps = [],
)
```

This rule is used to configure TypeScript compilation settings across the TensorBoard codebase.

Sources: [BUILD:8-15]()

#### tensorboard_typescript_bundle

The `tensorboard_typescript_bundle` rule concatenates TypeScript ES6 modules into a single vanilla source file without imports.

```
tensorboard_typescript_bundle(
    name = "bundle",
    out = "bundle.ts",
    namespace_srcs = {
        "MyNamespace": ["file1.ts", "file2.ts"],
    },
)
```

Key features:
- Removes import statements from TypeScript files
- Wraps code in namespace blocks
- Supports both source files (.ts) and typings files (.d.ts)
- Handles symbol aliases between namespaces

Sources: [tensorboard/defs/hacks.bzl:18-81]()

### HTML Processing Rules

#### tb_combine_html

The `tb_combine_html` rule combines multiple HTML files into a single output, resolving HTML imports and extracting scripts.

```
tb_combine_html(
    name = "combined_html",
    input_path = "/index.html",
    output_path = "/index_output.html",
    js_path = "/bundle.js",
    deps = [":web_library"],
)
```

Key features:
- Resolves HTML `rel=import` statements into one document
- Extracts script content to a separate JavaScript file when `js_path` is specified
- Uses the `Vulcanize` Java tool for HTML processing
- Creates webfiles manifest for asset tracking

The rule processes HTML files through the vulcanization process:

```mermaid
graph TD
    input["HTML Input Files"] -->|processed by| vulcanize["Vulcanize Tool"]
    manifests["Webfiles Manifests"] -->|input to| vulcanize
    vulcanize -->|outputs| html["Combined HTML"]
    vulcanize -->|outputs| js["Extracted JS"]
    html -->|creates| manifest["New Manifest"]
    js -->|creates| manifest
```

Sources: [tensorboard/defs/internal/html.bzl:20-137]()

### Asset Processing Rules

#### tensorboard_zip_file

The `tensorboard_zip_file` rule creates zip archives of web assets for distribution.

```
tensorboard_zip_file(
    name = "assets",
    deps = [":web_library"],
    data = ["additional_files"],
)
```

Key features:
- Processes `WebFilesInfo` providers from dependencies
- Creates zip archives using the `Zipper` Java tool
- Handles manifest files and runfiles for proper asset inclusion

The rule aggregates web assets and creates a zip archive:

```mermaid
graph TD
    deps["Web Dependencies"] -->|extracts| webfiles["WebFilesInfo"]
    webfiles -->|provides| manifests["Manifests"]
    manifests -->|input to| zipper["Zipper Tool"]
    zipper -->|creates| zip["Output ZIP"]
```

Sources: [tensorboard/defs/zipper.bzl:19-56]()

#### tensorboard_fonts_workspace

The `tensorboard_fonts_workspace` rule downloads and configures font assets for TensorBoard.

```
tensorboard_fonts_workspace()
```

Key features:
- Downloads Roboto and Roboto Mono fonts from Google Fonts
- Provides fonts as `web_library` targets
- Generates HTML with `@font-face` declarations for all font variants
- Includes license information (Apache 2.0)

The rule creates font assets with comprehensive Unicode coverage:

| Font Family | Weights | Styles | Unicode Ranges |
|-------------|---------|---------|----------------|
| Roboto | 300, 400, 500, 700 | Normal, Italic | Latin, Cyrillic, Greek, Vietnamese |
| Roboto Mono | 400, 700 | Normal | Latin, Cyrillic, Greek, Vietnamese |

Sources: [third_party/fonts.bzl:17-916]()

## Build System Architecture

The TensorBoard build system consists of a hierarchy of custom Bazel rules that work together to process different types of source files and create web assets.

### Rule Hierarchy and Dependencies

The following diagram shows the hierarchy and dependencies between TensorBoard's custom Bazel rules:

```mermaid
graph TD
    subgraph "TensorBoard Bazel Rules"
        tf_web_library["tf_web_library"] -->|uses| WebFilesInfo["WebFilesInfo Provider"]
        tb_combine_html["tb_combine_html"] -->|consumes| WebFilesInfo
        tensorboard_zip_file["tensorboard_zip_file"] -->|consumes| WebFilesInfo
        tensorboard_typescript_bundle["tensorboard_typescript_bundle"] -->|generates| TSFiles["TypeScript Files"]
        TSFiles -->|input to| tf_web_library
        ts_config["ts_config"] -->|configures| TSCompilation["TypeScript Compilation"]
        TSCompilation -->|used by| tf_web_library
    end

    subgraph "External Tools"
        tf_web_library -->|validates with| WebfilesValidator["WebfilesValidator"]
        tb_combine_html -->|processes with| Vulcanize["Vulcanize Java Tool"]
        tensorboard_zip_file -->|creates with| Zipper["Zipper Java Tool"]
        tensorboard_fonts_workspace["tensorboard_fonts_workspace"] -->|downloads| GoogleFonts["Google Fonts API"]
    end
```

Sources: [tensorboard/defs/web.bzl:36-291](), [tensorboard/defs/internal/html.bzl:20-137](), [tensorboard/defs/zipper.bzl:19-56]()

### Build Process Flow

The following diagram illustrates the flow of the build process from source files to final outputs:

```mermaid
flowchart TD
    subgraph "Input Files"
        HTML["HTML Files"]
        TS["TypeScript Files"]
        JS["JavaScript Files"]
        Assets["Static Assets"]
    end

    subgraph "Processing Pipeline"
        HTML -->|processed by| tf_web_library["tf_web_library"]
        TS -->|bundled by| tensorboard_typescript_bundle["tensorboard_typescript_bundle"]
        JS -->|included in| tf_web_library
        Assets -->|included in| tf_web_library
        
        tf_web_library -->|creates| WebFilesInfo["WebFilesInfo Provider"]
        tensorboard_typescript_bundle -->|outputs| tf_web_library
        
        WebFilesInfo -->|input to| tb_combine_html["tb_combine_html"]
        WebFilesInfo -->|input to| tensorboard_zip_file["tensorboard_zip_file"]
    end

    subgraph "Output Files"
        tb_combine_html -->|generates| CombinedHTML["Combined HTML"]
        tb_combine_html -->|generates| ExtractedJS["Extracted JavaScript"]
        tensorboard_zip_file -->|creates| ZipArchive["ZIP Archive"]
        tf_web_library -->|creates| DevServer["Development Server"]
    end
```

Sources: [tensorboard/plugins/graph/tf_graph_app/BUILD:1-52]()

## Common Usage Patterns

### Building an Angular Application

The TensorBoard webapp is built using a combination of Angular-specific rules. Here's a typical pattern for building an Angular application:

```mermaid
flowchart TD
    subgraph "Angular Application Build"
        A["TypeScript Components"] -->|tf_ng_module| B["Angular Modules"]
        C["SASS Files"] -->|tf_sass_binary| D["CSS"]
        B -->|tf_ng_prod_js_binary| E["JS Bundle"]
        B --> F["tf_web_library"]
        D --> F
        E --> F
        F -->|tb_combine_html| G["Final HTML"]
    end
```

Sources: [tensorboard/webapp/BUILD:180-251]()

### Key Rule Combinations

The following table shows common combinations of Bazel rules used in TensorBoard:

| Component Type | Primary Rules | Secondary Rules |
|----------------|---------------|-----------------|
| Angular App | tf_ng_module, tf_ng_prod_js_binary | tb_combine_html, tf_sass_binary |
| Plugin | tf_ts_library, tf_js_binary | tf_web_library |
| Test Suite | tf_ng_web_test_suite | tf_ts_library |
| SVG Icons | tf_svg_bundle | N/A |

Sources: [tensorboard/webapp/BUILD:8-252](), [tensorboard/plugins/graph/tf_graph_app/BUILD:8-52]()

## Vulcanize Process

TensorBoard uses a custom Java implementation called `Vulcanize` to process HTML files. This process:

1. Resolves HTML imports into a single document
2. Inlines external scripts
3. Combines styles
4. Handles path resolution

```mermaid
graph TD
    subgraph "Vulcanize Process"
        A["HTML Files"] -->|inputs| B["Vulcanize.java"]
        C["Webfiles Manifest"] -->|inputs| B
        B -->|outputs| D["Combined HTML"]
        B -->|outputs| E["Extracted JS"]
    end
```

Sources: [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:58-505]()

## Testing Infrastructure

TensorBoard has specialized rules for testing Angular components:

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        A["Test TypeScript Files"] -->|renamed to .spec.ts| B["Spec Files"]
        B -->|tf_ts_library| C["Compiled Tests"]
        C -->|extract_js_module_output| D["Extracted JS Modules"]
        D -->|spec_bundle| E["Test Bundle"]
        E -->|tf_ng_web_test_suite| F["Karma Tests"]
    end
```

Sources: [tensorboard/defs/defs.bzl:182-237](), [tensorboard/webapp/testing/BUILD:10-123]()

## Integration with External Dependencies

TensorBoard's build system integrates with several external dependencies:

1. **Angular Build Tooling** - Used for Angular-specific compilation and bundling
2. **Bazel rules for NodeJS** - Provides integration with npm/yarn for JavaScript dependencies
3. **Rules Sass** - Used for SASS compilation
4. **Closure Rules** - Used for JavaScript processing

Sources: [WORKSPACE:1-199](), [package.json:1-136]()

## Example Usage

Here's a typical example of building a TensorBoard component:

1. Define TypeScript modules with `tf_ts_library` or `tf_ng_module`
2. Compile styles with `tf_sass_binary`
3. Bundle JavaScript with `tf_js_binary` or `tf_ng_prod_js_binary`
4. Combine with `tf_web_library`
5. Create the final HTML with `tb_combine_html`

Sources: [tensorboard/webapp/BUILD:89-251](), [tensorboard/plugins/graph/tf_graph_app/BUILD:8-52]()

---

# Page: Deployment and Distribution

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE](WORKSPACE)
- [tensorboard/java/org/tensorflow/tensorboard/vulcanize/BUILD](tensorboard/java/org/tensorflow/tensorboard/vulcanize/BUILD)
- [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java](tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java)
- [tensorboard/pip_package/BUILD](tensorboard/pip_package/BUILD)
- [tensorboard/pip_package/build_pip_package.sh](tensorboard/pip_package/build_pip_package.sh)
- [tensorboard/pip_package/setup.py](tensorboard/pip_package/setup.py)
- [tensorboard/pip_package/test_pip_package.sh](tensorboard/pip_package/test_pip_package.sh)
- [third_party/BUILD](third_party/BUILD)
- [third_party/bh_tsne.LICENSE](third_party/bh_tsne.LICENSE)
- [third_party/bleach.BUILD](third_party/bleach.BUILD)
- [third_party/python.bzl](third_party/python.bzl)
- [third_party/webencodings.BUILD](third_party/webencodings.BUILD)
- [third_party/webencodings_license.patch](third_party/webencodings_license.patch)
- [third_party/workspace.bzl](third_party/workspace.bzl)

</details>



This document covers TensorBoard's deployment and distribution pipeline, including pip package creation, web asset bundling, and the multi-language build system infrastructure. The deployment process transforms source code and web assets into distributable Python packages that can be installed via pip.

For information about the build system itself, see [Build System](#6). For CI/CD pipeline details, see [CI/CD Pipeline](#7.2).

## Deployment Pipeline Overview

TensorBoard's deployment pipeline consists of several interconnected stages that transform source code into distributable packages:

```mermaid
graph TB
    subgraph "Source Code"
        PythonSrc["Python Source"]
        WebSrc["Web Assets (HTML/CSS/JS)"]
        RustSrc["Rust Source"]
        JavaSrc["Java Source"]
    end
    
    subgraph "Asset Processing"
        Vulcanize["Vulcanize.java"]
        WebBundle["webfiles.zip"]
        AssetPipeline["Web Asset Pipeline"]
    end
    
    subgraph "Build System"
        BazelBuild["Bazel Build"]
        YarnBuild["Yarn Build"]
        PythonBuild["Python Build"]
    end
    
    subgraph "Package Creation"
        BuildPipPackage["build_pip_package.sh"]
        SetupPy["setup.py"]
        Wheel["Python Wheel"]
    end
    
    subgraph "Testing & Validation"
        TestPipPackage["test_pip_package.sh"]
        SmokeTests["Smoke Tests"]
    end
    
    subgraph "Distribution"
        PyPI["PyPI Distribution"]
        TarGz["pip_packages.tar.gz"]
    end
    
    WebSrc --> Vulcanize
    Vulcanize --> WebBundle
    WebBundle --> AssetPipeline
    
    PythonSrc --> BazelBuild
    RustSrc --> BazelBuild
    JavaSrc --> BazelBuild
    WebSrc --> YarnBuild
    
    BazelBuild --> BuildPipPackage
    YarnBuild --> BuildPipPackage
    AssetPipeline --> BuildPipPackage
    
    BuildPipPackage --> SetupPy
    SetupPy --> Wheel
    Wheel --> TarGz
    
    TarGz --> TestPipPackage
    TestPipPackage --> SmokeTests
    SmokeTests --> PyPI
```

**Sources:** [tensorboard/pip_package/BUILD:1-119](), [tensorboard/pip_package/build_pip_package.sh:1-136](), [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:1-516]()

## Web Asset Processing with Vulcanize

The `Vulcanize` Java tool processes web assets by inlining imports, bundling stylesheets, and preparing the frontend for distribution:

```mermaid
graph TB
    subgraph "Input Assets"
        HtmlFiles["HTML Files"]
        CssFiles["CSS Files"]
        JsFiles["JavaScript Files"]
        WebfilesPbtxt["*.pbtxt Manifests"]
    end
    
    subgraph "Vulcanize Processing"
        VulcanizeMain["Vulcanize.main()"]
        DocumentParse["parse()"]
        Transform["transform()"]
        InlineScript["inlineScript()"]
        VisitStylesheet["visitStylesheet()"]
        VisitHtmlImport["visitHtmlImport()"]
        ExtractJs["extractAndTransformJavaScript()"]
        FlattenDoc["getFlattenedHTML5Document()"]
    end
    
    subgraph "Output"
        BundledHtml["Bundled HTML"]
        ExtractedJs["Extracted JavaScript"]
        WebfilesZip["webfiles.zip"]
    end
    
    HtmlFiles --> VulcanizeMain
    CssFiles --> VulcanizeMain
    JsFiles --> VulcanizeMain
    WebfilesPbtxt --> VulcanizeMain
    
    VulcanizeMain --> DocumentParse
    DocumentParse --> Transform
    Transform --> InlineScript
    Transform --> VisitStylesheet
    Transform --> VisitHtmlImport
    Transform --> ExtractJs
    Transform --> FlattenDoc
    
    InlineScript --> BundledHtml
    VisitStylesheet --> BundledHtml
    VisitHtmlImport --> BundledHtml
    ExtractJs --> ExtractedJs
    FlattenDoc --> BundledHtml
    
    BundledHtml --> WebfilesZip
    ExtractedJs --> WebfilesZip
```

The `Vulcanize` class performs several key transformations:

- **HTML Import Inlining**: The `visitHtmlImport()` method processes `<link rel="import">` tags and inlines the referenced HTML documents
- **Stylesheet Inlining**: The `visitStylesheet()` method converts external CSS references to inline `<style>` tags
- **Script Processing**: The `inlineScript()` method handles JavaScript inlining and the `extractAndTransformJavaScript()` method can optionally extract scripts to separate files
- **Document Flattening**: The `getFlattenedHTML5Document()` method normalizes nested documents into a single HTML5 document

**Sources:** [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:58-516](), [tensorboard/java/org/tensorflow/tensorboard/vulcanize/BUILD:1-34]()

## Pip Package Construction

The pip package construction process is orchestrated by `build_pip_package.sh` and configured through `setup.py`:

```mermaid
graph TB
    subgraph "Build Script Components"
        BuildPipPackage["build_pip_package.sh"]
        MainFunction["main()"]
        BuildFunction["build()"]
        Cleanup["cleanup()"]
    end
    
    subgraph "Source Assembly"
        Runfiles["${RUNFILES}"]
        CopyTensorboard["cp -LR tensorboard/"]
        MovePipFiles["mv pip_package files"]
        VendorDeps["mkdir tensorboard/_vendor"]
        BleachVendor["cp bleach/"]
        WebencodingsVendor["cp webencodings/"]
    end
    
    subgraph "Package Configuration"
        SetupPy["setup.py"]
        GetRequiredPackages["get_required_packages()"]
        GetReadme["get_readme()"]
        RequirementsTxt["requirements.txt"]
        ManifestIn["MANIFEST.in"]
        SetupCfg["setup.cfg"]
    end
    
    subgraph "Build Process"
        Virtualenv["virtualenv venv"]
        PipInstall["pip install wheel setuptools"]
        BdistWheel["python setup.py bdist_wheel"]
        SourceDateEpoch["SOURCE_DATE_EPOCH=1577836800"]
    end
    
    subgraph "Output"
        WheelFile["*.whl"]
        TarGzOutput["pip_packages.tar.gz"]
    end
    
    BuildPipPackage --> MainFunction
    MainFunction --> BuildFunction
    BuildFunction --> Runfiles
    
    Runfiles --> CopyTensorboard
    CopyTensorboard --> MovePipFiles
    MovePipFiles --> VendorDeps
    VendorDeps --> BleachVendor
    VendorDeps --> WebencodingsVendor
    
    SetupPy --> GetRequiredPackages
    GetRequiredPackages --> RequirementsTxt
    SetupPy --> GetReadme
    
    BleachVendor --> Virtualenv
    WebencodingsVendor --> Virtualenv
    Virtualenv --> PipInstall
    PipInstall --> BdistWheel
    SourceDateEpoch --> BdistWheel
    
    BdistWheel --> WheelFile
    WheelFile --> TarGzOutput
    
    BuildFunction --> Cleanup
```

The build process follows these key steps:

1. **Source Assembly**: Copies TensorBoard source files from Bazel runfiles and reorganizes the directory structure
2. **Dependency Vendoring**: Creates a `_vendor` directory containing `bleach` and `webencodings` dependencies to avoid version conflicts
3. **Virtual Environment**: Creates an isolated Python environment for building the package
4. **Wheel Creation**: Uses `setup.py bdist_wheel` to create the distributable wheel file
5. **Reproducible Builds**: Sets `SOURCE_DATE_EPOCH` for deterministic timestamps

**Sources:** [tensorboard/pip_package/build_pip_package.sh:63-133](), [tensorboard/pip_package/setup.py:17-86]()

## Package Configuration and Metadata

The `setup.py` file defines the package structure and metadata:

| Configuration | Value | Source |
|---------------|-------|--------|
| Package Name | `tensorboard` | [setup.py:39]() |
| Version | `tensorboard.version.VERSION` | [setup.py:40]() |
| Entry Points | `tensorboard = tensorboard.main:run_main` | [setup.py:35]() |
| Python Requirement | `>=3.9` | [setup.py:67]() |
| Package Data | `webfiles.zip`, projector assets | [setup.py:54-64]() |

The setup configuration includes:

- **Console Scripts**: The `tensorboard` command maps to `tensorboard.main:run_main`
- **Plugin Entry Points**: The projector plugin is registered as `tensorboard.plugins.projector.projector_plugin:ProjectorPlugin`
- **Package Data**: Web assets are bundled as `webfiles.zip` and projector-specific assets are included
- **Dependencies**: Runtime dependencies are read from `requirements.txt` via `get_required_packages()`

**Sources:** [tensorboard/pip_package/setup.py:22-86]()

## Build System Integration

The Bazel build system orchestrates the multi-language build process:

```mermaid
graph TB
    subgraph "Bazel Workspace"
        WorkspaceFile["WORKSPACE"]
        WorkspaceBzl["workspace.bzl"]
        BazelVersions["versions.check()"]
    end
    
    subgraph "Language-Specific Rules"
        RulesPython["rules_python"]
        RulesNodejs["rules_nodejs"]
        RulesRust["rules_rust"]
        RulesClosure["rules_closure"]
        RulesSass["rules_sass"]
    end
    
    subgraph "Third-Party Dependencies"
        TensorboardWorkspace["tensorboard_workspace()"]
        PythonWorkspace["tensorboard_python_workspace()"]
        JsWorkspace["tensorboard_js_workspace()"]
        RustWorkspace["tensorboard_rust_workspace()"]
        FontsWorkspace["tensorboard_fonts_workspace()"]
    end
    
    subgraph "External Dependencies"
        Protobuf["com_google_protobuf"]
        Grpc["com_github_grpc_grpc"]
        YarnInstall["yarn_install()"]
        BrowserRepos["browser_repositories()"]
    end
    
    subgraph "Build Targets"
        PipPackageTarget[":pip_package"]
        BuildPipPackageTarget[":build_pip_package"]
        TestPipPackageTarget[":test_pip_package"]
    end
    
    WorkspaceFile --> BazelVersions
    WorkspaceFile --> RulesPython
    WorkspaceFile --> RulesNodejs
    WorkspaceFile --> RulesRust
    WorkspaceFile --> RulesClosure
    WorkspaceFile --> RulesSass
    
    WorkspaceBzl --> TensorboardWorkspace
    TensorboardWorkspace --> PythonWorkspace
    TensorboardWorkspace --> JsWorkspace
    TensorboardWorkspace --> RustWorkspace
    TensorboardWorkspace --> FontsWorkspace
    
    WorkspaceFile --> Protobuf
    WorkspaceFile --> Grpc
    WorkspaceFile --> YarnInstall
    TensorboardWorkspace --> BrowserRepos
    
    RulesPython --> PipPackageTarget
    PipPackageTarget --> BuildPipPackageTarget
    BuildPipPackageTarget --> TestPipPackageTarget
```

The build system enforces version constraints and manages dependencies:

- **Bazel Version**: Minimum version `6.5.0`, maximum `6.999.0` ([WORKSPACE:17-25]())
- **Protobuf**: Pinned to version `3.19.6` for TensorFlow compatibility ([WORKSPACE:147-155]())
- **gRPC**: Version `1.48.2` for protobuf compatibility ([WORKSPACE:162-170]())
- **Node.js**: Uses `yarn_install` for frontend dependencies ([WORKSPACE:86-99]())

**Sources:** [WORKSPACE:1-200](), [third_party/workspace.bzl:27-146]()

## Testing and Validation

The `test_pip_package.sh` script validates the built package through comprehensive smoke tests:

```mermaid
graph TB
    subgraph "Test Setup"
        TestPipPackage["test_pip_package.sh"]
        ParseArgs["parse_args()"]
        InitializeWorkdir["initialize_workdir()"]
        ExtractWheels["extract_wheels()"]
    end
    
    subgraph "Test Environment"
        TfVersion["--tf-version"]
        CreateVirtualenv["virtualenv venv"]
        InstallTensorflow["pip install tensorflow"]
        InstallTensorboard["pip install tensorboard"]
        PipFreeze["pip freeze"]
    end
    
    subgraph "Application Tests"
        TensorboardBinary["tensorboard --port=0"]
        HttpEndpoints["curl /"]
        IndexHtml["grep tb-webapp"]
        LogdirJson["curl /data/logdir"]
        ProjectorRuns["curl /data/plugin/projector/runs"]
        ProjectorBinary["curl projector_binary.html"]
    end
    
    subgraph "API Tests"
        TensorboardApi["import tensorboard as tb"]
        VersionCheck["tb.__version__"]
        ErrorClasses["tb.errors.NotFoundError"]
        ProjectorApi["visualize_embeddings"]
        NotebookApi["tb.notebook.start"]
        HparamsApi["hp.hparams_pb()"]
    end
    
    subgraph "TensorFlow Integration"
        TfSummaryTest["test_tf_summary()"]
        ScalarPb["tb.summary.v1.scalar_pb()"]
        ScalarV2["tb.summary.scalar()"]
        MeshSummary["mesh.summary"]
        ImportSequences["import tensorflow.summary"]
    end
    
    TestPipPackage --> ParseArgs
    ParseArgs --> InitializeWorkdir
    InitializeWorkdir --> ExtractWheels
    
    ExtractWheels --> CreateVirtualenv
    CreateVirtualenv --> InstallTensorflow
    InstallTensorflow --> InstallTensorboard
    InstallTensorboard --> PipFreeze
    
    PipFreeze --> TensorboardBinary
    TensorboardBinary --> HttpEndpoints
    HttpEndpoints --> IndexHtml
    HttpEndpoints --> LogdirJson
    HttpEndpoints --> ProjectorRuns
    HttpEndpoints --> ProjectorBinary
    
    ProjectorBinary --> TensorboardApi
    TensorboardApi --> VersionCheck
    TensorboardApi --> ErrorClasses
    TensorboardApi --> ProjectorApi
    TensorboardApi --> NotebookApi
    TensorboardApi --> HparamsApi
    
    HparamsApi --> TfSummaryTest
    TfSummaryTest --> ScalarPb
    TfSummaryTest --> ScalarV2
    TfSummaryTest --> MeshSummary
    TfSummaryTest --> ImportSequences
```

The test suite covers:

- **Server Functionality**: Starts TensorBoard server and validates HTTP endpoints
- **API Coverage**: Tests Python API imports and functionality
- **TensorFlow Integration**: Validates `tf.summary` compatibility across versions
- **Plugin System**: Verifies projector and hparams plugins work correctly

**Sources:** [tensorboard/pip_package/test_pip_package.sh:32-197]()

## Distribution Mechanisms

The final distribution process creates multiple output formats:

| Output Type | File | Purpose |
|-------------|------|---------|
| Python Wheel | `*.whl` | Standard pip installable package |
| Tar Archive | `pip_packages.tar.gz` | Compressed distribution for CI/CD |
| Deterministic Archive | `deterministic_tar_gz.py` | Reproducible builds |

The distribution process uses:

- **Deterministic Timestamps**: `SOURCE_DATE_EPOCH=1577836800` ensures reproducible builds
- **Wheel Format**: Standard Python wheel format for pip installation
- **Tar Compression**: For CI/CD pipeline integration and storage

**Sources:** [tensorboard/pip_package/build_pip_package.sh:114-132](), [tensorboard/pip_package/BUILD:11-23]()

---

# Page: Pip Package Construction

# Pip Package Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE](WORKSPACE)
- [tensorboard/java/org/tensorflow/tensorboard/vulcanize/BUILD](tensorboard/java/org/tensorflow/tensorboard/vulcanize/BUILD)
- [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java](tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java)
- [tensorboard/pip_package/BUILD](tensorboard/pip_package/BUILD)
- [tensorboard/pip_package/build_pip_package.sh](tensorboard/pip_package/build_pip_package.sh)
- [tensorboard/pip_package/setup.py](tensorboard/pip_package/setup.py)
- [tensorboard/pip_package/test_pip_package.sh](tensorboard/pip_package/test_pip_package.sh)
- [third_party/BUILD](third_party/BUILD)
- [third_party/bh_tsne.LICENSE](third_party/bh_tsne.LICENSE)
- [third_party/bleach.BUILD](third_party/bleach.BUILD)
- [third_party/python.bzl](third_party/python.bzl)
- [third_party/webencodings.BUILD](third_party/webencodings.BUILD)
- [third_party/webencodings_license.patch](third_party/webencodings_license.patch)
- [third_party/workspace.bzl](third_party/workspace.bzl)

</details>



This document describes TensorBoard's pip package construction system, which builds and packages TensorBoard for distribution on PyPI. The system transforms TensorBoard's Bazel-built components into a standard Python wheel package that can be installed via `pip install tensorboard`.

For information about TensorBoard's core build system using Bazel, see [Build System](#6). For deployment and release management, see [Release Management](#7.4).

## Build Pipeline Overview

The pip package construction follows a multi-stage pipeline that transforms TensorBoard's Bazel artifacts into a distributable Python wheel:

```mermaid
graph TB
    subgraph "Bazel Build System"
        BazelTargets["Bazel Targets<br/>//tensorboard<br/>//tensorboard:lib<br/>//tensorboard:version"]
        WebAssets["Web Assets<br/>Angular + Polymer"]
        Vulcanize["Vulcanize Tool<br/>Asset Bundling"]
        Runfiles["Bazel Runfiles<br/>RUNFILES directory"]
    end
    
    subgraph "Package Construction"
        BuildScript["build_pip_package.sh"]
        TempWorkspace["Temporary Workspace<br/>mktemp -d"]
        CopyFiles["Copy Files<br/>from runfiles"]
        VendorDeps["Vendor Dependencies<br/>bleach, webencodings"]
        SetupPy["setup.py<br/>Package Metadata"]
    end
    
    subgraph "Wheel Creation"
        VirtualEnv["Virtual Environment<br/>python3 -m venv"]
        BdistWheel["bdist_wheel<br/>setuptools"]
        WheelFile["tensorboard-*.whl"]
    end
    
    subgraph "Testing & Validation"
        TestScript["test_pip_package.sh"]
        SmokeTests["Smoke Tests<br/>tensorboard --version"]
        APITests["API Tests<br/>import tensorboard"]
    end
    
    BazelTargets --> Runfiles
    WebAssets --> Vulcanize
    Vulcanize --> Runfiles
    
    Runfiles --> BuildScript
    BuildScript --> TempWorkspace
    TempWorkspace --> CopyFiles
    CopyFiles --> VendorDeps
    VendorDeps --> SetupPy
    
    SetupPy --> VirtualEnv
    VirtualEnv --> BdistWheel
    BdistWheel --> WheelFile
    
    WheelFile --> TestScript
    TestScript --> SmokeTests
    SmokeTests --> APITests
```

**Sources:** [tensorboard/pip_package/BUILD:1-81](), [tensorboard/pip_package/build_pip_package.sh:1-136]()

## Core Build Components

### Setup Configuration

The `setup.py` file defines the package metadata and configuration:

```mermaid
graph TB
    subgraph "setup.py Configuration"
        PackageName["name='tensorboard'"]
        Version["version=tensorboard.version.VERSION"]
        Dependencies["install_requires=REQUIRED_PACKAGES"]
        EntryPoints["entry_points<br/>console_scripts"]
        PackageData["package_data<br/>webfiles.zip"]
    end
    
    subgraph "Package Structure"
        MainPackage["tensorboard/"]
        WebFiles["tensorboard/webfiles.zip"]
        PluginAssets["tensorboard/plugins/projector/"]
        VendorDir["tensorboard/_vendor/"]
    end
    
    subgraph "Entry Points"
        CLIEntry["tensorboard = tensorboard.main:run_main"]
        PluginEntry["projector = tensorboard.plugins.projector.projector_plugin:ProjectorPlugin"]
    end
    
    PackageName --> MainPackage
    Version --> MainPackage
    Dependencies --> MainPackage
    EntryPoints --> CLIEntry
    EntryPoints --> PluginEntry
    PackageData --> WebFiles
    PackageData --> PluginAssets
    MainPackage --> VendorDir
```

**Sources:** [tensorboard/pip_package/setup.py:38-86]()

### Build Script Architecture

The `build_pip_package.sh` script orchestrates the entire build process:

```mermaid
graph TB
    subgraph "build_pip_package.sh Process"
        Initialize["Initialize Workspace<br/>mktemp -d"]
        CopyRunfiles["Copy from RUNFILES<br/>cp -LR tensorboard/"]
        MoveFiles["Move Package Files<br/>LICENSE, README.rst, etc."]
        VendorSetup["Setup Vendor Directory<br/>mkdir tensorboard/_vendor"]
        CopyVendored["Copy Vendored Deps<br/>bleach, webencodings"]
        ModifyImports["Modify Import Statements<br/>sed -e 's/import bleach/from tensorboard._vendor import bleach/'"]
        CreateVenv["Create Virtual Environment<br/>virtualenv -q -p python3"]
        BuildWheel["Build Wheel<br/>python setup.py bdist_wheel"]
        OutputHandling["Handle Output<br/>tar.gz or directory"]
    end
    
    Initialize --> CopyRunfiles
    CopyRunfiles --> MoveFiles
    MoveFiles --> VendorSetup
    VendorSetup --> CopyVendored
    CopyVendored --> ModifyImports
    ModifyImports --> CreateVenv
    CreateVenv --> BuildWheel
    BuildWheel --> OutputHandling
```

**Sources:** [tensorboard/pip_package/build_pip_package.sh:63-133]()

## Web Asset Processing

### Vulcanization System

TensorBoard uses a custom Java-based vulcanization system to bundle web assets:

```mermaid
graph TB
    subgraph "Vulcanize.java Processing"
        InputHTML["Input HTML Files<br/>Polymer Components"]
        ParseDocument["Parse Document<br/>Jsoup.parse()"]
        InlineCSS["Inline CSS<br/>visitStylesheet()"]
        InlineHTML["Inline HTML Imports<br/>visitHtmlImport()"]
        InlineJS["Inline JavaScript<br/>inlineScript()"]
        ExtractLicenses["Extract Licenses<br/>handleLicense()"]
        FlattenDocument["Flatten Document<br/>getFlattenedHTML5Document()"]
        OutputBundle["Output Bundle<br/>vulcanized HTML + JS"]
    end
    
    subgraph "Web Asset Pipeline"
        AngularApp["Angular Application"]
        PolymerComponents["Polymer Components<br/>(Legacy)"]
        StyleSheets["CSS Stylesheets"]
        ScriptFiles["JavaScript Files"]
        WebfilesZip["webfiles.zip"]
    end
    
    AngularApp --> InputHTML
    PolymerComponents --> InputHTML
    StyleSheets --> InlineCSS
    ScriptFiles --> InlineJS
    
    InputHTML --> ParseDocument
    ParseDocument --> InlineCSS
    InlineCSS --> InlineHTML
    InlineHTML --> InlineJS
    InlineJS --> ExtractLicenses
    ExtractLicenses --> FlattenDocument
    FlattenDocument --> OutputBundle
    OutputBundle --> WebfilesZip
```

**Sources:** [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:58-515]()

### Asset Bundling Process

The vulcanization process transforms distributed web assets into a single bundle:

| Stage | Input | Output | Method |
|-------|-------|--------|---------|
| HTML Import Resolution | `<link rel="import" href="...">` | Inlined HTML content | `visitHtmlImport()` |
| CSS Inlining | `<link rel="stylesheet" href="...">` | `<style>` elements | `visitStylesheet()` |
| JavaScript Inlining | `<script src="...">` | Inline `<script>` blocks | `inlineScript()` |
| License Extraction | `/* @license */` comments | Aggregated license header | `handleLicense()` |
| Document Flattening | Nested document structure | Single HTML5 document | `getFlattenedHTML5Document()` |

**Sources:** [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:178-244](), [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:449-479]()

## Dependency Management

### Vendored Dependencies

TensorBoard vendors specific dependencies to avoid version conflicts:

```mermaid
graph TB
    subgraph "Vendored Dependencies"
        VendorDir["tensorboard/_vendor/"]
        BleachVendor["tensorboard/_vendor/bleach/"]
        WebencodingsVendor["tensorboard/_vendor/webencodings/"]
    end
    
    subgraph "External Sources"
        BleachRepo["@org_mozilla_bleach<br/>bleach-6.2.0"]
        WebencodingsRepo["@org_pythonhosted_webencodings<br/>webencodings-0.5.1"]
    end
    
    subgraph "Import Rewriting"
        OriginalImports["import bleach<br/>from bleach import ..."]
        RewrittenImports["from tensorboard._vendor import bleach<br/>from tensorboard._vendor.bleach import ..."]
    end
    
    BleachRepo --> BleachVendor
    WebencodingsRepo --> WebencodingsVendor
    BleachVendor --> VendorDir
    WebencodingsVendor --> VendorDir
    
    OriginalImports --> RewrittenImports
    VendorDir --> RewrittenImports
```

**Sources:** [tensorboard/pip_package/build_pip_package.sh:87-99](), [third_party/python.bzl:47-89]()

### Requirements Management

The package dependencies are managed through multiple configuration files:

| File | Purpose | Key Dependencies |
|------|---------|------------------|
| `requirements.txt` | Runtime dependencies | `absl-py`, `grpcio`, `protobuf`, `werkzeug` |
| `setup.py` | Package metadata | References `requirements.txt` via `get_required_packages()` |
| `third_party/python.bzl` | Bazel external dependencies | `org_mozilla_bleach`, `org_pythonhosted_webencodings` |

**Sources:** [tensorboard/pip_package/setup.py:22-32](), [third_party/python.bzl:21-90]()

## Testing Infrastructure

### Package Validation

The `test_pip_package.sh` script provides comprehensive testing:

```mermaid
graph TB
    subgraph "Test Pipeline"
        ExtractWheel["Extract Wheel<br/>tar xzvf pip_packages.tar.gz"]
        CreateTestEnv["Create Test Environment<br/>virtualenv -q -p python3"]
        InstallTF["Install TensorFlow<br/>pip install tf-nightly"]
        InstallTB["Install TensorBoard<br/>pip install *.whl"]
        RunSmokeTests["Run Smoke Tests"]
        TestAPIs["Test APIs"]
    end
    
    subgraph "Smoke Tests"
        LaunchTB["Launch TensorBoard<br/>tensorboard --port=0"]
        TestHTTP["Test HTTP Endpoints<br/>curl localhost:port"]
        TestBinary["Test Binary Execution<br/>[ -x ./bin/tensorboard ]"]
    end
    
    subgraph "API Tests"
        ImportTB["import tensorboard as tb"]
        TestVersion["assert tb.__version__"]
        TestPlugins["from tensorboard.plugins.projector import ..."]
        TestSummary["tb.summary.scalar('test', 42)"]
    end
    
    ExtractWheel --> CreateTestEnv
    CreateTestEnv --> InstallTF
    InstallTF --> InstallTB
    InstallTB --> RunSmokeTests
    RunSmokeTests --> TestAPIs
    
    RunSmokeTests --> LaunchTB
    LaunchTB --> TestHTTP
    TestHTTP --> TestBinary
    
    TestAPIs --> ImportTB
    ImportTB --> TestVersion
    TestVersion --> TestPlugins
    TestPlugins --> TestSummary
```

**Sources:** [tensorboard/pip_package/test_pip_package.sh:96-181]()

## Build Targets and Integration

### Bazel Integration

The pip package construction is fully integrated with TensorBoard's Bazel build system:

```mermaid
graph TB
    subgraph "Bazel Build Targets"
        PipPackageTarget["//tensorboard/pip_package:pip_package"]
        BuildScript["//tensorboard/pip_package:build_pip_package"]
        MainBinary["//tensorboard<br/>Main tensorboard binary"]
        LibTarget["//tensorboard:lib<br/>User-facing API"]
        VersionTarget["//tensorboard:version<br/>Version module"]
        PluginTargets["//tensorboard/plugins/*<br/>Plugin APIs"]
    end
    
    subgraph "Output Artifacts"
        TarGzOutput["pip_packages.tar.gz"]
        WheelFiles["tensorboard-*.whl"]
        TestScript["test_pip_package"]
        ExtractScript["extract_pip_package"]
    end
    
    PipPackageTarget --> BuildScript
    BuildScript --> MainBinary
    BuildScript --> LibTarget
    BuildScript --> VersionTarget
    BuildScript --> PluginTargets
    
    PipPackageTarget --> TarGzOutput
    TarGzOutput --> WheelFiles
    PipPackageTarget --> TestScript
    PipPackageTarget --> ExtractScript
```

**Sources:** [tensorboard/pip_package/BUILD:11-50]()

### Deterministic Builds

The build system ensures reproducible packages through deterministic tar creation:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `SOURCE_DATE_EPOCH` | `1577836800` (2020-01-01) | Reproducible timestamps |
| `bdist_wheel --python-tag` | `py3` | Python version compatibility |
| `deterministic_tar_gz` | Custom script | Deterministic archive creation |

**Sources:** [tensorboard/pip_package/build_pip_package.sh:111-116](), [tensorboard/pip_package/BUILD:62-66]()

This pip package construction system transforms TensorBoard's complex multi-language build into a standard Python package that can be easily installed and distributed through PyPI, while maintaining all functionality and ensuring compatibility across different Python environments.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE](WORKSPACE)
- [tensorboard/java/org/tensorflow/tensorboard/vulcanize/BUILD](tensorboard/java/org/tensorflow/tensorboard/vulcanize/BUILD)
- [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java](tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java)
- [tensorboard/pip_package/BUILD](tensorboard/pip_package/BUILD)
- [tensorboard/pip_package/build_pip_package.sh](tensorboard/pip_package/build_pip_package.sh)
- [tensorboard/pip_package/setup.py](tensorboard/pip_package/setup.py)
- [tensorboard/pip_package/test_pip_package.sh](tensorboard/pip_package/test_pip_package.sh)
- [third_party/BUILD](third_party/BUILD)
- [third_party/bh_tsne.LICENSE](third_party/bh_tsne.LICENSE)
- [third_party/bleach.BUILD](third_party/bleach.BUILD)
- [third_party/python.bzl](third_party/python.bzl)
- [third_party/webencodings.BUILD](third_party/webencodings.BUILD)
- [third_party/webencodings_license.patch](third_party/webencodings_license.patch)
- [third_party/workspace.bzl](third_party/workspace.bzl)

</details>



## Purpose and Scope

This document describes TensorBoard's continuous integration and deployment pipeline, which automates building, testing, linting, and releasing TensorBoard packages. The CI/CD system consists of GitHub Actions workflows that ensure code quality and manage releases. For information about how TensorBoard packages are constructed, see [Pip Package Construction](#7.1).

## CI/CD Architecture Overview

TensorBoard uses GitHub Actions for its CI/CD pipeline, with two primary workflows:

1. **CI Workflow**: Handles building, testing, and linting for code changes
2. **Nightly Release Workflow**: Publishes nightly builds to PyPI

The build system is primarily based on Bazel, with specialized tools for web asset processing and Python package construction.

### CI/CD Architecture Diagram

```mermaid
flowchart TD
    subgraph "Triggers"
        push["Code Push to:
        - master
        - version branches
        - tags
        - PRs"]
        schedule["Daily Schedule
        11:00 UTC"]
    end
    
    push --> ci["CI Workflow"]
    schedule --> nightly["Nightly Release Workflow"]
    
    nightly --> ci
    
    ci --> build["build job"]
    ci --> data_server["build-data-server-pip job"]
    ci --> lint["Lint Jobs"]
    
    subgraph "Build System"
        bazel["Bazel Build System
        WORKSPACE"]
        pip_build["build_pip_package.sh"]
        vulcanize["Vulcanize.java
        Web Asset Processing"]
        setup_py["setup.py
        Package Configuration"]
    end
    
    build --> bazel
    bazel --> pip_build
    pip_build --> vulcanize
    vulcanize --> setup_py
    
    setup_py --> artifacts["GitHub Artifacts
    tb-nightly_py*.whl"]
    data_server --> artifacts
    
    artifacts --> release["nightly-release job
    Publish to PyPI"]
```

Sources: [WORKSPACE:1-200](), [tensorboard/pip_package/build_pip_package.sh:1-136](), [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:1-516](), [tensorboard/pip_package/setup.py:1-87]()

## CI Workflow

The main CI workflow is defined in `.github/workflows/ci.yml` and runs when:
- Code is pushed to the master branch
- Code is pushed to version branches (pattern: `[0-9]+.*`)
- Code is pushed to branches starting with `ci-*`
- Tags are pushed
- Pull requests are submitted
- The workflow is called by another workflow

### Main Environment Variables

| Variable | Value | Purpose |
|----------|-------|---------|
| `BAZEL_VERSION` | `6.5.0` | Version of Bazel build system |
| `TENSORFLOW_VERSION` | `tf-nightly` | TensorFlow version to test against |
| `BUILDTOOLS_VERSION` | `3.0.0` | Version of Bazel build tools |
| `SOURCE_DATE_EPOCH` | `1577836800` | Reproducible build timestamp |
| `VIRTUAL_ENV` | `venv` | Python virtual environment |
| `PYTHONWARNINGS` | `ignore:DEPRECATION` | Suppress Python 2.7 warnings |

Sources: [tensorboard/pip_package/build_pip_package.sh:102-114]()

### CI Job Structure

```mermaid
flowchart TD
    trigger["Triggers"] --> lint_flake8["lint-python-flake8"]
    lint_flake8 --> build["build"]
    
    trigger --> build_data_server["build-data-server-pip"]
    trigger --> lint_yaml_docs["lint-python-yaml-docs"]
    trigger --> lint_rust["lint-rust"]
    trigger --> lint_frontend["lint-frontend"]
    trigger --> lint_misc["lint-misc"]
```

Sources: [.github/workflows/ci.yml:11-20](), [.github/workflows/ci.yml:25-33](), [.github/workflows/ci.yml:35-384]()

## Build Jobs

### Main Build Job

The main build job sets up the environment, builds TensorBoard, runs tests, and optionally builds and uploads the pip package:

```mermaid
flowchart TD
    matrix["Build Matrix:
    - tf_version_id: ['tf', 'notf']
    - python_version: ['3.9']"]
    
    matrix --> setup["Setup Environment:
    - Python
    - Bazel
    - Build Cache"]
    
    setup --> install_deps["Install Dependencies:
    - TensorFlow (if tf_version_id = 'tf')
    - Python Requirements"]
    
    install_deps --> bazel_build["Bazel Build:
    bazel build //tensorboard/..."]
    
    bazel_build --> bazel_test_tf["Test with TensorFlow:
    bazel test //tensorboard/...
    (if tf_version_id = 'tf')"]
    
    bazel_build --> bazel_test_notf["Test without TensorFlow:
    bazel test //tensorboard/... --test_tag_filters='support_notf'
    (if tf_version_id = 'notf')"]
    
    bazel_test_tf --> pip_test_tf["Pip Package Test with TF"]
    bazel_test_notf --> pip_test_notf["Pip Package Test without TF"]
    
    pip_test_tf --> manual_tests["Manual Tests"]
    pip_test_notf --> manual_tests
    
    manual_tests --> build_pip["Build Pip Package
    (master branch only)"]
    
    build_pip --> upload["Upload Artifact:
    tb-nightly_py{python_version}"]
```

Key aspects of the build job:
- Uses a matrix to test with and without TensorFlow
- Runs comprehensive tests for both configurations
- Only builds and uploads the pip package for master branch with TensorFlow support

### Pip Package Build Process

The pip package build process is handled by `build_pip_package.sh`:

```mermaid
flowchart TD
    start["build_pip_package.sh"] --> workdir["Create Temporary Workdir"]
    workdir --> copy_files["Copy Files from RUNFILES:
    //tensorboard/pip_package/setup.py
    //tensorboard/pip_package/requirements.txt
    //tensorboard/pip_package/README.rst"]
    
    copy_files --> vendor["Vendor Dependencies:
    bleach -> tensorboard/_vendor/bleach
    webencodings -> tensorboard/_vendor/webencodings"]
    
    vendor --> virtualenv["Create Virtual Environment:
    virtualenv -q -p python3 venv"]
    
    virtualenv --> install_tools["Install Build Tools:
    pip install wheel setuptools>=36.2.0"]
    
    install_tools --> build_wheel["Build Wheel:
    python setup.py bdist_wheel --python-tag py3"]
    
    build_wheel --> package["Package Output:
    .tar.gz or directory"]
```

Sources: [tensorboard/pip_package/build_pip_package.sh:63-133]()

### Data Server Build Job

The data server build job builds the TensorBoard data server component:

```mermaid
flowchart TD
    matrix["Build Matrix:
    - mode: ['native', 'universal']
    - platform: ['ubuntu-22.04', 'macos-13']
    - rust_version: ['1.65.0']"]
    
    matrix --> setup["Setup Environment:
    - Python
    - Cargo Cache"]
    
    setup --> rust_setup["Install Rust:
    version: 1.65.0
    (for native mode)"]
    
    rust_setup --> py_deps["Install Python
    Packaging Dependencies"]
    
    py_deps --> build["Build Data Server:
    cargo build --release
    (for native mode)"]
    
    build --> test["Test Data Server:
    cargo test --release
    (for native mode)"]
    
    test --> package_native["Package Native Build:
    python build.py --server-binary
    (if mode = 'native')"]
    
    test --> package_universal["Package Universal Build:
    python build.py --universal
    (if mode = 'universal')"]
    
    package_native --> upload["Upload Artifact:
    tensorboard-data-server_{mode}_{platform}_{rust_version}"]
    
    package_universal --> upload
```

The data server build job creates packages in two formats:
1. **Native**: Platform-specific optimized builds
2. **Universal**: Platform-independent builds

Sources: [.github/workflows/ci.yml:143-217]()

## Lint Jobs

TensorBoard uses several lint jobs to ensure code quality:

| Lint Job | Purpose | Tools |
|----------|---------|-------|
| `lint-python-flake8` | Check Python syntax errors | flake8 |
| `lint-python-yaml-docs` | Check Python style, YAML files, notebooks | black, yamllint, nbfmt |
| `lint-rust` | Check Rust code | rustfmt, clippy |
| `lint-frontend` | Check frontend code | yarn lint |
| `lint-misc` | Check BUILD files, licenses, etc. | buildifier, buildozer |

The linting process ensures consistent code style and detects potential errors:

```mermaid
flowchart TD
    subgraph "Python Code Quality"
        flake8["lint-python-flake8:
        Check for syntax errors"]
        black["black:
        Enforce code style"]
    end
    
    subgraph "Frontend Code Quality"
        yarn["yarn lint:
        Enforce TypeScript style"]
        check_deps["Check dependencies:
        - Angular Material
        - d3
        - numeric"]
    end
    
    subgraph "Rust Code Quality"
        rustfmt["rustfmt:
        Format Rust code"]
        clippy["clippy:
        Detect code issues"]
        cargo_raze["cargo-raze:
        Generate Bazel rules"]
    end
    
    subgraph "Build System Quality"
        buildifier["buildifier:
        Format BUILD files"]
        buildozer["buildozer:
        Modify BUILD files"]
        misc_checks["Miscellaneous checks:
        - License headers
        - Whitespace
        - Protocol buffer format"]
    end
```

Sources: [.github/workflows/ci.yml:219-384]()

## Release Process

### Nightly Release Workflow

The nightly release process publishes the latest build to PyPI daily:

```mermaid
flowchart TD
    schedule["Schedule:
    Daily at 11:00 UTC"] --> ci_job["Run CI Workflow"]
    
    ci_job --> repo_check["Check Repository:
    Must be tensorflow/tensorboard"]
    
    repo_check --> download["Download Artifacts:
    tb-nightly_py*.whl"]
    
    download --> twine["Install Twine"]
    
    twine --> check["Verify Packages:
    twine check tb_nightly*.whl"]
    
    check --> upload["Publish to PyPI:
    twine upload tb_nightly*.whl"]
```

The workflow is configured to run after TensorFlow nightly wheels are released (typically 1-2 AM Pacific Time) to ensure compatibility.

### Package Testing

Before release, packages undergo comprehensive testing via `test_pip_package.sh`:

```mermaid
flowchart TD
    test_script["test_pip_package.sh"] --> parse_args["Parse Arguments:
    --tf-version (default: tf-nightly)"]
    
    parse_args --> create_venv["Create Virtual Environment:
    virtualenv -q -p python3"]
    
    create_venv --> install_tf["Install TensorFlow:
    pip install tf-nightly
    (if specified)"]
    
    install_tf --> install_tb["Install TensorBoard:
    pip install tb-nightly*.whl"]
    
    install_tb --> smoke_tests["Smoke Tests:
    - Start TensorBoard server
    - Test HTTP endpoints
    - Check plugin functionality"]
    
    smoke_tests --> api_tests["API Tests:
    - Import tensorboard module
    - Test plugin APIs
    - Verify version information"]
    
    api_tests --> tf_summary_tests["TensorFlow Summary Tests:
    - Test tf.summary integration
    - Test both v1 and v2 APIs
    - Verify import sequences"]
```

The test process verifies:
1. Package installation works correctly
2. TensorBoard server starts and serves content
3. All plugin endpoints are accessible
4. Python API imports work as expected
5. TensorFlow integration functions properly

Sources: [tensorboard/pip_package/test_pip_package.sh:32-197]()

### Build Artifacts

The CI pipeline produces several artifacts:

1. **TensorBoard Package**:
   - Name: `tb-nightly_py{python_version}.whl`
   - Built from master branch with TensorFlow support
   - Used for nightly releases

2. **Data Server Packages**:
   - Name: `tensorboard-data-server_{mode}_{platform}_{rust_version}.whl`
   - Built for different platforms and modes
   - Included as a dependency in the main package

### Web Asset Processing

TensorBoard uses a custom vulcanization process to bundle web assets:

```mermaid
flowchart TD
    vulcanize["Vulcanize.java"] --> html_imports["Process HTML Imports:
    <link rel='import'>"]
    
    html_imports --> css_inline["Inline CSS:
    <link rel='stylesheet'>"]
    
    css_inline --> js_inline["Inline JavaScript:
    <script src='...'>"]
    
    js_inline --> license_extract["Extract License Comments:
    @license annotations"]
    
    license_extract --> flatten["Flatten Document Structure:
    Combine nested <head> and <body>"]
    
    flatten --> output["Output:
    - Vulcanized HTML
    - Extracted JavaScript
    - License comments"]
```

The vulcanization process:
1. Processes HTML imports and inlines dependencies
2. Inlines CSS and JavaScript resources
3. Extracts and consolidates license information
4. Flattens nested document structures
5. Outputs bundled assets for production

### Package Structure

The final pip package includes:

```mermaid
flowchart TD
    package["tensorboard package"] --> main_module["tensorboard/
    Main Python module"]
    
    main_module --> webfiles["webfiles.zip
    Vulcanized web assets"]
    
    main_module --> plugins["plugins/
    TensorBoard plugins"]
    
    plugins --> projector["projector/
    tf_projector_plugin/"]
    
    main_module --> vendor["_vendor/
    Vendored dependencies"]
    
    vendor --> bleach["bleach/
    HTML sanitization"]
    vendor --> webencodings["webencodings/
    Character encoding"]
    
    package --> console_scripts["Console Scripts:
    tensorboard = tensorboard.main:run_main"]
```

Sources: [tensorboard/java/org/tensorflow/tensorboard/vulcanize/Vulcanize.java:58-515](), [tensorboard/pip_package/setup.py:34-64](), [tensorboard/pip_package/build_pip_package.sh:87-99]()

## Build Cache Management

The CI pipeline uses caching to speed up builds:

### Bazel Cache

For the main build job, a remote Bazel cache is configured with different permissions:
- Read-only access for PR builds
- Read-write access for trusted branches

```mermaid
flowchart TD
    cache_check["Check Cache Credentials"] --> event_check["Check Event Type"]
    
    event_check -->|"PR"| readonly["Read-only Cache:
    No credential configuration"]
    
    event_check -->|"Push to trusted branch"| writable["Writable Cache:
    Add credentials to .bazelrc"]
```

Sources: [.github/workflows/ci.yml:56-75]()

### Cargo Cache

For Rust builds, GitHub Actions caching is used to store:
- Compiled outputs
- Dependency registry data
- Git database

The cache key is based on:
- Operating system
- Rust version
- Contents of Cargo.lock

Sources: [.github/workflows/ci.yml:161-177](), [.github/workflows/ci.yml:281-294]()

## Dependency Version Management

TensorBoard's CI pipeline manages several key dependencies:

| Dependency | Version | Configuration Location |
|------------|---------|------------------------|
| Bazel | 6.5.0 | [.github/workflows/ci.yml:28]() |
| Rust | 1.65.0 | [.github/workflows/ci.yml:150](), [third_party/rust.bzl:25]() |
| TensorFlow | tf-nightly | [.github/workflows/ci.yml:33]() |
| tensorboard-data-server | >=0.7.0, <0.8.0 | [tensorboard/pip_package/requirements.txt:40]() |

The CI/CD system ensures compatibility across these dependencies by:
1. Testing with the nightly TensorFlow build
2. Using fixed versions for build tools
3. Defining acceptable version ranges for dependencies

Sources: [.github/workflows/ci.yml:25-33](), [tensorboard/pip_package/requirements.txt:1-42]()

---

# Page: TensorBoard.dev Uploader

# TensorBoard.dev Uploader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/uploader/BUILD](tensorboard/uploader/BUILD)
- [tensorboard/uploader/proto/server_info.proto](tensorboard/uploader/proto/server_info.proto)
- [tensorboard/uploader/util.py](tensorboard/uploader/util.py)
- [tensorboard/uploader/util_test.py](tensorboard/uploader/util_test.py)

</details>



## Purpose and Scope

The TensorBoard.dev Uploader is a command-line tool that enables users to upload and share TensorBoard experiment data to [TensorBoard.dev](https://tensorboard.dev), a cloud-hosted service for visualizing and sharing machine learning experiments. This document describes the architecture, components, and processes involved in the uploader system.

For information about how TensorBoard.dev integrates with the broader TensorBoard deployment system, see [Deployment and Distribution](#7).

## System Overview

The TensorBoard.dev Uploader reads data from local event files generated during model training, processes this data, and uploads it to the TensorBoard.dev service through a gRPC API. The uploader supports a variety of TensorBoard plugins and handles rate limiting, compatibility checking, and progress tracking.

**TensorBoard.dev Uploader System Architecture**

```mermaid
graph TD
    subgraph "TensorBoard.dev Uploader System"
        CLI["CLI Interface"] --> UploaderCore["Uploader Core"]
        UploaderCore --> LogdirLoader["logdir_loader.py"]
        UploaderCore --> UploadTracker["upload_tracker.py"]
        UploaderCore --> RateLimiter["util.RateLimiter"]
        LogdirLoader --> DirectoryWatcher["directory_watcher"]
        LogdirLoader --> IoWrapper["io_wrapper"]
        UploaderCore --> ServerInfoRequest["ServerInfoRequest"]
        ServerInfoRequest --> GrpcClient["gRPC Client"]
        GrpcClient --> TBDevServer["TensorBoard.dev Server"]
        TBDevServer --> ServerInfoResponse["ServerInfoResponse"]
    end
```

Sources: [tensorboard/uploader/BUILD:11-64](), [tensorboard/uploader/BUILD:27-36](), [tensorboard/uploader/util.py:20-39]()

## Key Components

### LogdirLoader

The `LogdirLoader` component is responsible for reading event data from log directories. It traverses the directory structure, identifies TensorFlow event files, and extracts summary data for upload. The component depends on the `directory_watcher` and `io_wrapper` modules from TensorBoard's event processing system.

Sources: [tensorboard/uploader/BUILD:27-36](), [tensorboard/uploader/BUILD:32-35]()

### Upload Tracker

The `UploadTracker` class tracks the progress of the upload process. It monitors which files have been processed, how much data has been uploaded, and maintains the state of the upload operation, allowing users to monitor progress and potentially resume interrupted uploads.

Sources: [tensorboard/uploader/BUILD:11-15]()

### Rate Limiter

The `RateLimiter` class implements a throttling mechanism to prevent overwhelming the TensorBoard.dev server with too many requests in a short period of time. It enforces a minimum interval between consecutive requests using the `tick()` method.

**RateLimiter Implementation Details**

```mermaid
sequenceDiagram
    participant "Uploader" as U
    participant "RateLimiter" as RL
    participant "time.time()" as T
    participant "time.sleep()" as S
    participant "TensorBoard.dev" as TBD
    
    U->>RL: tick()
    RL->>T: Get current time
    Note over RL: _last_called_secs = 0 (first call)
    RL->>U: Return immediately
    U->>TBD: Make API request
    
    U->>RL: tick()
    RL->>T: Get current time
    Note over RL: Calculate wait_secs = _last_called_secs + _interval_secs - current_time
    alt wait_secs > 0
        RL->>S: sleep(wait_secs)
    end
    RL->>T: Update _last_called_secs
    RL->>U: Return after minimum interval
    U->>TBD: Make API request
```

The `RateLimiter` constructor takes an `interval_secs` parameter and maintains internal state with `_last_called_secs` and `_interval_secs` attributes.

Sources: [tensorboard/uploader/util.py:20-39](), [tensorboard/uploader/util_test.py:37-58]()

## Server Communication Protocol

The uploader communicates with TensorBoard.dev through a gRPC API, using protocol buffer messages defined in `server_info.proto`.

### Server Info Exchange

The initial communication with the server involves exchanging information about compatibility, supported plugins, and upload limits:

**Protocol Buffer Message Exchange**

```mermaid
sequenceDiagram
    participant "Uploader" as U
    participant "TensorBoard.dev Server" as S
    
    U->>S: ServerInfoRequest
    Note over U: version: string<br/>plugin_specification: PluginSpecification
    S->>U: ServerInfoResponse
    Note over S: compatibility: Compatibility<br/>api_server: ApiServer<br/>url_format: ExperimentUrlFormat<br/>plugin_control: PluginControl<br/>upload_limits: UploadLimits
    
    alt compatibility.verdict == VERDICT_OK
        U->>S: Begin Upload Process
    else compatibility.verdict == VERDICT_WARN
        Note over U: Display warning message
        U->>S: Begin Upload Process
    else compatibility.verdict == VERDICT_ERROR
        Note over U: Display error message
        Note over U: Abort upload process
    end
```

Sources: [tensorboard/uploader/proto/server_info.proto:8-20](), [tensorboard/uploader/proto/server_info.proto:22-53]()

### Protocol Buffer Messages

The communication protocol is defined through several protocol buffer messages:

| Message Type | Fields | Purpose |
|-------------|---------|---------|
| `ServerInfoRequest` | `version: string`<br/>`plugin_specification: PluginSpecification` | Initiates upload session |
| `ServerInfoResponse` | `compatibility: Compatibility`<br/>`api_server: ApiServer`<br/>`url_format: ExperimentUrlFormat`<br/>`plugin_control: PluginControl`<br/>`upload_limits: UploadLimits` | Server configuration response |
| `Compatibility` | `verdict: CompatibilityVerdict`<br/>`details: string` | Compatibility status |
| `UploadLimits` | `max_scalar_request_size: int64`<br/>`max_tensor_request_size: int64`<br/>`max_blob_request_size: int64`<br/>`min_scalar_request_interval: int64`<br/>`min_tensor_request_interval: int64`<br/>`min_blob_request_interval: int64` | Upload constraints |

#### CompatibilityVerdict Enum Values

- `VERDICT_OK`: Client may proceed
- `VERDICT_WARN`: Client may proceed but should heed warning  
- `VERDICT_ERROR`: Client should abort

Sources: [tensorboard/uploader/proto/server_info.proto:8-20](), [tensorboard/uploader/proto/server_info.proto:22-53](), [tensorboard/uploader/proto/server_info.proto:55-66](), [tensorboard/uploader/proto/server_info.proto:107-139]()

## Upload Process

The upload process consists of the following steps:

1. **Initialization**:
   - Check compatibility with TensorBoard.dev server
   - Establish gRPC connection
   - Configure rate limiting based on server requirements

2. **Log Directory Processing**:
   - Traverse the log directory structure
   - Identify TensorFlow event files
   - Extract summary data for supported plugins

3. **Data Upload**:
   - Group data by supported plugin types
   - Apply rate limiting to respect server constraints
   - Track upload progress

4. **Completion**:
   - Finalize experiment metadata
   - Generate and display experiment URL

**Upload Process Flow**

```mermaid
flowchart TB
    Start["Start Uploader"] --> ServerInfoRequest["Send ServerInfoRequest"]
    ServerInfoRequest --> ServerInfoResponse["Receive ServerInfoResponse"]
    ServerInfoResponse --> CheckCompat["Check Compatibility.verdict"]
    CheckCompat --> LoadLogs["logdir_loader.py processes directories"]
    LoadLogs --> ProcessEvents["Process .tfevents files"]
    ProcessEvents --> FilterPlugins["Filter by PluginControl.allowed_plugins"]
    FilterPlugins --> UploadData["Upload with RateLimiter.tick()"]
    UploadData --> Finalize["Finalize Experiment"]
    Finalize --> DisplayURL["Display ExperimentUrlFormat.template"]
    
    subgraph "RateLimiter.tick() Implementation"
        UploadData --> CheckInterval["_last_called_secs + _interval_secs - time.time()"]
        CheckInterval --> Wait{"wait_secs > 0?"}
        Wait -->|"Yes"| Sleep["time.sleep(wait_secs)"]
        Wait -->|"No"| Send["Send Request"]
        Sleep --> Send
        Send --> UpdateTime["_last_called_secs = time.time()"]
    end
```

Sources: [tensorboard/uploader/util.py:30-38](), [tensorboard/uploader/proto/server_info.proto:107-139]()

## Plugin Support

The uploader supports various TensorBoard plugins. The server specifies which plugins are allowed for upload through the `PluginControl` message, which contains an `allowed_plugins` field with plugin names as stored in `SummaryMetadata.plugin_data.plugin_name`.

The `PluginSpecification` message allows clients to request specific plugins via the `upload_plugins` field, and the server responds with the allowed subset in `PluginControl.allowed_plugins`.

Sources: [tensorboard/uploader/proto/server_info.proto:94-99](), [tensorboard/uploader/proto/server_info.proto:101-105]()

## Code Structure

The TensorBoard.dev Uploader codebase is organized as follows:

| Component | File | Dependencies | Purpose |
|-----------|------|--------------|---------|
| Upload Tracker | `upload_tracker.py` | None | Tracks upload progress |
| Logdir Loader | `logdir_loader.py` | `directory_watcher`, `io_wrapper`, `tb_logging` | Loads and processes log directories |
| Utility Functions | `util.py` | None | Contains `RateLimiter` class |
| Protocol Definitions | `proto/server_info.proto` | None | Defines `ServerInfoRequest`/`ServerInfoResponse` messages |

### Build Dependencies

The uploader components have the following build dependencies:

- `upload_tracker`: No external dependencies
- `logdir_loader`: Depends on `//tensorboard/backend/event_processing:directory_watcher`, `//tensorboard/backend/event_processing:io_wrapper`, `//tensorboard/util:tb_logging`
- `util`: No external dependencies

Sources: [tensorboard/uploader/BUILD:11-25](), [tensorboard/uploader/BUILD:27-36](), [tensorboard/uploader/BUILD:51-55]()

## Limitations and Constraints

The uploader operates within constraints defined by the server:

1. **Rate Limits**: Enforces minimum intervals between requests to prevent server overload
2. **Size Limits**: Restricts maximum sizes for various data types:
   - Scalar request size
   - Tensor request size
   - Blob request size
   - Individual blob size
   - Individual tensor point size
3. **Plugin Restrictions**: Only uploads data for plugins explicitly allowed by the server

These limits are communicated through the `UploadLimits` protocol buffer message.

Sources: [tensorboard/uploader/proto/server_info.proto:107-139](). [tensorboard/uploader/util.py:20-39]().

---

# Page: Release Management

# Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.md](RELEASE.md)
- [tensorboard/compat/proto/allocation_description.proto](tensorboard/compat/proto/allocation_description.proto)
- [tensorboard/compat/proto/api_def.proto](tensorboard/compat/proto/api_def.proto)
- [tensorboard/compat/proto/cost_graph.proto](tensorboard/compat/proto/cost_graph.proto)
- [tensorboard/compat/proto/debug.proto](tensorboard/compat/proto/debug.proto)
- [tensorboard/compat/proto/node_def.proto](tensorboard/compat/proto/node_def.proto)
- [tensorboard/compat/proto/saver.proto](tensorboard/compat/proto/saver.proto)
- [tensorboard/compat/proto/tfprof_log.proto](tensorboard/compat/proto/tfprof_log.proto)
- [tensorboard/compat/proto/variable.proto](tensorboard/compat/proto/variable.proto)
- [tensorboard/compat/proto/verifier_config.proto](tensorboard/compat/proto/verifier_config.proto)
- [tensorboard/tools/set_nightly_version.sh](tensorboard/tools/set_nightly_version.sh)
- [tensorboard/version.py](tensorboard/version.py)

</details>



## Purpose and Scope

This document covers TensorBoard's release management system, including version numbering, release notes structure, and the automated processes for creating stable and nightly releases. This covers the mechanisms for tracking versions, generating release artifacts, and maintaining the release changelog.

For information about the CI/CD pipeline that builds and distributes releases, see [CI/CD Pipeline](#7.2). For details about pip package construction, see [Pip Package Construction](#7.1).

## Release Management Overview

TensorBoard's release management system follows a structured approach that tracks TensorFlow's versioning scheme and maintains detailed release notes. The system supports both stable releases and nightly builds, with automated tooling to manage version strings and package metadata.

```mermaid
graph TD
    DevVersion["Development Version<br/>tensorboard/version.py<br/>VERSION = '2.20.0a0'"]
    
    subgraph "Release Process"
        StableRelease["Stable Release<br/>2.19.0"]
        NightlyBuild["Nightly Build<br/>tb-nightly<br/>2.20.0a20241215"]
        
        ReleaseNotes["Release Notes<br/>RELEASE.md"]
        VersionScript["set_nightly_version.sh"]
    end
    
    subgraph "Artifacts"
        PyPIStable["PyPI: tensorboard"]
        PyPINightly["PyPI: tb-nightly"]
        Changelog["Changelog Updates"]
    end
    
    DevVersion -->|Manual Release| StableRelease
    DevVersion -->|Automated Script| VersionScript
    VersionScript --> NightlyBuild
    
    StableRelease --> PyPIStable
    NightlyBuild --> PyPINightly
    
    StableRelease --> ReleaseNotes
    ReleaseNotes --> Changelog
    
    style DevVersion fill:#e1f5fe
    style StableRelease fill:#e8f5e8
    style NightlyBuild fill:#fff3e0
```

**Sources:** [RELEASE.md:1-1000](), [tensorboard/version.py:1-22](), [tensorboard/tools/set_nightly_version.sh:1-30]()

## Version Numbering System

TensorBoard uses a semantic versioning scheme that tracks TensorFlow's major and minor versions, with its own patch version numbers. The version management system handles both development and release versions.

### Version String Format

The version string follows the pattern `MAJOR.MINOR.PATCH[SUFFIX]`:

- **Major.Minor**: Tracks TensorFlow versions (e.g., `2.19` tracks TensorFlow 2.19)
- **Patch**: TensorBoard-specific patch number
- **Suffix**: Development versions use `a0`, nightly builds use `aYYYYMMDD`

```mermaid
graph LR
    subgraph "Version String Components"
        Major["Major: 2"]
        Minor["Minor: 19"]
        Patch["Patch: 0"]
        Suffix["Suffix: a0"]
    end
    
    subgraph "Version Types"
        Development["Development<br/>2.20.0a0"]
        Stable["Stable<br/>2.19.0"]
        Nightly["Nightly<br/>2.20.0a20241215"]
    end
    
    Major --> Development
    Minor --> Development
    Patch --> Development
    Suffix --> Development
    
    Major --> Stable
    Minor --> Stable
    Patch --> Stable
    
    Major --> Nightly
    Minor --> Nightly
    Patch --> Nightly
    
    style Development fill:#e1f5fe
    style Stable fill:#e8f5e8
    style Nightly fill:#fff3e0
```

**Sources:** [tensorboard/version.py:18-18](), [tensorboard/tools/set_nightly_version.sh:19-29]()

### Version Management Code

The version is centrally managed in `tensorboard/version.py`:

```python
VERSION = "2.20.0a0"
```

This version string is used throughout the codebase and is modified by automated scripts during the release process.

**Sources:** [tensorboard/version.py:18-18]()

## Nightly Build Process

The nightly build system automatically converts development versions to nightly releases using the `set_nightly_version.sh` script. This process transforms both the version string and package name.

### Nightly Version Conversion

The script performs the following transformations:

1. **Version String**: Converts `2.20.0a0` to `2.20.0a20241215` (current date)
2. **Package Name**: Changes from `tensorboard` to `tb-nightly`
3. **File Updates**: Modifies both version and setup files

```mermaid
graph TD
    InputVersion["Input Version<br/>2.20.0a0"]
    
    subgraph "Conversion Process"
        CheckSuffix["Check for 'a0' suffix"]
        StripSuffix["Strip 'a0' suffix"]
        AddDate["Add date suffix<br/>a$(date +%Y%m%d)"]
        UpdateFiles["Update Files"]
    end
    
    subgraph "File Modifications"
        VersionPy["tensorboard/version.py<br/>VERSION = '2.20.0a20241215'"]
        SetupPy["tensorboard/pip_package/setup.py<br/>name='tb-nightly'"]
    end
    
    subgraph "Output"
        NightlyPackage["tb-nightly<br/>2.20.0a20241215"]
    end
    
    InputVersion --> CheckSuffix
    CheckSuffix --> StripSuffix
    StripSuffix --> AddDate
    AddDate --> UpdateFiles
    
    UpdateFiles --> VersionPy
    UpdateFiles --> SetupPy
    
    VersionPy --> NightlyPackage
    SetupPy --> NightlyPackage
    
    style InputVersion fill:#e1f5fe
    style NightlyPackage fill:#fff3e0
```

**Sources:** [tensorboard/tools/set_nightly_version.sh:18-29]()

### Nightly Build Script Implementation

The `set_nightly_version.sh` script uses shell scripting to automate the conversion:

```bash
version="$(python tensorboard/version.py)"
case "${version}" in
  *a0)
    # Strip a0 as the suffix and add "a" plus today's date.
    release="${version%a0}a$(date +%Y%m%d)"
    sed -i -e "s/${version}/${release}/" tensorboard/version.py
    sed -i -e "s/name *= *['\"][^'\"]*['\"]/name=\"tb-nightly\"/" tensorboard/pip_package/setup.py
    ;;
  *)
    printf "error: found non-placeholder version %s\n" "${version}"
    exit 1
esac
```

**Sources:** [tensorboard/tools/set_nightly_version.sh:18-29]()

## Release Notes Structure

TensorBoard maintains comprehensive release notes in `RELEASE.md` that follow a consistent structure across all releases. Each release entry includes version information, feature descriptions, bug fixes, and breaking changes.

### Release Entry Format

Each release follows this structure:

```
# Release X.Y.Z

The X.Y minor series tracks TensorFlow X.Y.

## Features
- Feature descriptions with PR references

## Bug Fixes  
- Bug fix descriptions with PR references

## Breaking Changes
- Breaking change descriptions

## TensorBoard.dev updates
- Service-specific updates
```

### Release Categories

The release notes organize changes into several categories:

| Category | Purpose | Example |
|----------|---------|---------|
| **Features** | New functionality and enhancements | "Time Series dashboard visualization improvements" |
| **Bug Fixes** | Resolved issues and stability improvements | "Fixed scalar chart rendering in Safari" |
| **Breaking Changes** | Backward-incompatible changes | "Drops support for Python 3.8" |
| **TensorBoard.dev updates** | Cloud service updates | "Added support for uploading Hparams" |
| **Deprecations** | Features marked for removal | "Beholder will be removed in a future release" |

**Sources:** [RELEASE.md:1-200](), [RELEASE.md:400-600](), [RELEASE.md:800-1000]()

### Release Tracking and TensorFlow Alignment

TensorBoard releases are aligned with TensorFlow versions, with each minor series tracking the corresponding TensorFlow release:

```mermaid
graph LR
    subgraph "TensorFlow Releases"
        TF219["TensorFlow 2.19"]
        TF218["TensorFlow 2.18"]
        TF217["TensorFlow 2.17"]
        TF216["TensorFlow 2.16"]
    end
    
    subgraph "TensorBoard Releases"
        TB219["TensorBoard 2.19.0<br/>'The 2.19 minor series tracks TensorFlow 2.19'"]
        TB218["TensorBoard 2.18.0<br/>'The 2.18 minor series tracks TensorFlow 2.18'"]
        TB217["TensorBoard 2.17.0<br/>'The 2.17 minor series tracks TensorFlow 2.17'"]
        TB216["TensorBoard 2.16.0<br/>'The 2.16 minor series tracks TensorFlow 2.16'"]
    end
    
    subgraph "Patch Releases"
        TB2171["TensorBoard 2.17.1"]
        TB2161["TensorBoard 2.16.1"]
        TB2162["TensorBoard 2.16.2"]
    end
    
    TF219 --> TB219
    TF218 --> TB218
    TF217 --> TB217
    TF216 --> TB216
    
    TB217 --> TB2171
    TB216 --> TB2161
    TB216 --> TB2162
    
    style TF219 fill:#e1f5fe
    style TB219 fill:#e8f5e8
    style TB2171 fill:#fff3e0
```

**Sources:** [RELEASE.md:1-10](), [RELEASE.md:28-30](), [RELEASE.md:57-59]()

## Version Access and Integration

The version system provides multiple ways to access version information throughout the codebase and for external consumers.

### Version Access Methods

```mermaid
graph TD
    subgraph "Version Storage"
        VersionFile["tensorboard/version.py<br/>VERSION = '2.20.0a0'"]
    end
    
    subgraph "Access Methods"
        DirectImport["Direct Import<br/>from tensorboard.version import VERSION"]
        PythonAPI["Python API<br/>tensorboard.__version__"]
        CLI["Command Line<br/>tensorboard --version"]
        ModuleExecution["Module Execution<br/>python tensorboard/version.py"]
    end
    
    subgraph "Consumers"
        SetupPy["setup.py<br/>Package Metadata"]
        RuntimeChecks["Runtime Version Checks"]
        Documentation["Documentation Generation"]
        UserScripts["User Scripts"]
    end
    
    VersionFile --> DirectImport
    VersionFile --> PythonAPI
    VersionFile --> CLI
    VersionFile --> ModuleExecution
    
    DirectImport --> SetupPy
    PythonAPI --> RuntimeChecks
    CLI --> UserScripts
    ModuleExecution --> Documentation
    
    style VersionFile fill:#e1f5fe
    style DirectImport fill:#e8f5e8
```

**Sources:** [tensorboard/version.py:20-22]()

### Command Line Version Access

The version module supports direct execution for version queries:

```python
if __name__ == "__main__":
    print(VERSION)
```

This allows users to check the version via `python tensorboard/version.py` and enables integration with build scripts and CI/CD pipelines.

**Sources:** [tensorboard/version.py:20-22]()

---

# Page: Legacy Components

# Legacy Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/components/tf_globals/globals.ts](tensorboard/components/tf_globals/globals.ts)
- [tensorboard/components/tf_paginated_view/paginatedViewStore.ts](tensorboard/components/tf_paginated_view/paginatedViewStore.ts)
- [tensorboard/components/tf_storage/listeners.ts](tensorboard/components/tf_storage/listeners.ts)
- [tensorboard/components/tf_storage/storage.ts](tensorboard/components/tf_storage/storage.ts)
- [tensorboard/components/tf_storage/storage_utils.ts](tensorboard/components/tf_storage/storage_utils.ts)

</details>



## Purpose and Scope

This document covers TensorBoard's legacy Polymer-based components and the supporting infrastructure that enables them to function alongside the modern Angular application. The legacy components primarily use the `tf_storage` system for state management and URI synchronization, which differs significantly from the NgRx-based state management used in the modern Angular frontend.

For information about the modern Angular frontend architecture, see [Web Frontend Architecture](#5). For details about the transition from Polymer to Angular, see [Angular App Structure](#5.1).

## Overview of Legacy Components

TensorBoard's legacy components are built using the Polymer framework and rely heavily on the `tf_storage` system for state persistence and URL synchronization. These components were the original frontend implementation before the migration to Angular began.

The legacy system provides:
- URL hash-based state persistence
- Local storage integration
- Property binding for Polymer components
- Cross-tab synchronization
- Backwards compatibility with existing URLs

```mermaid
graph TB
    subgraph "Legacy Polymer System"
        PolymerComponents["Polymer Components"]
        tf_storage["tf_storage System"]
        URIStorage["URI Storage"]
        LocalStorage["Local Storage"]
        Disambiguator["Component Disambiguator"]
    end
    
    subgraph "Modern Angular System"
        AngularComponents["Angular Components"]
        NgRxStore["NgRx Store"]
        RouterState["Router State"]
    end
    
    subgraph "Shared Infrastructure"
        URLHash["URL Hash"]
        BrowserStorage["Browser Storage"]
        tf_globals["tf_globals"]
    end
    
    PolymerComponents --> tf_storage
    tf_storage --> URIStorage
    tf_storage --> LocalStorage
    tf_storage --> Disambiguator
    
    URIStorage --> URLHash
    LocalStorage --> BrowserStorage
    tf_storage --> tf_globals
    
    AngularComponents --> NgRxStore
    NgRxStore --> RouterState
    RouterState --> URLHash
    
    tf_globals --> URLHash
    tf_globals --> BrowserStorage
```

Sources: [tensorboard/components/tf_storage/storage.ts:1-265](), [tensorboard/components/tf_globals/globals.ts:1-38]()

## tf_storage System Architecture

The `tf_storage` system provides a unified interface for Polymer components to store and retrieve state from both URL hash parameters and browser local storage. It implements type-safe bindings for different data types and manages the synchronization between components and persistent storage.

### Core Storage Interface

The storage system provides bindings for multiple data types through the `makeBindings` function:

| Data Type | Get Function | Set Function | Conversion |
|-----------|-------------|-------------|------------|
| String | `getString` | `setString` | Identity |
| Boolean | `getBoolean` | `setBoolean` | `"true"/"false"` parsing |
| Number | `getNumber` | `setNumber` | Numeric conversion |
| Object | `getObject` | `setObject` | Base64 encoded JSON |

Each binding type supports:
- Default values
- Local storage vs. URL hash storage
- Automatic Polymer property synchronization
- Change observers and initializers

```mermaid
graph TB
    subgraph "Storage Bindings"
        makeBindings["makeBindings<T>"]
        StringBinding["String Binding"]
        BooleanBinding["Boolean Binding"]
        NumberBinding["Number Binding"]
        ObjectBinding["Object Binding"]
    end
    
    subgraph "Storage Operations"
        get["get(key, options)"]
        set["set(key, value, options)"]
        getInitializer["getInitializer(key, options)"]
        getObserver["getObserver(key, options)"]
    end
    
    subgraph "Storage Targets"
        URLHash["URL Hash State"]
        LocalStorage["Browser LocalStorage"]
        ComponentProperty["Polymer Property"]
    end
    
    subgraph "Event System"
        HashListeners["Hash Change Listeners"]
        StorageListeners["Storage Change Listeners"]
        PropertyObservers["Property Change Observers"]
    end
    
    makeBindings --> StringBinding
    makeBindings --> BooleanBinding
    makeBindings --> NumberBinding
    makeBindings --> ObjectBinding
    
    StringBinding --> get
    StringBinding --> set
    StringBinding --> getInitializer
    StringBinding --> getObserver
    
    get --> URLHash
    get --> LocalStorage
    set --> URLHash
    set --> LocalStorage
    
    getInitializer --> ComponentProperty
    getObserver --> ComponentProperty
    
    getInitializer --> HashListeners
    getInitializer --> StorageListeners
    getObserver --> PropertyObservers
```

Sources: [tensorboard/components/tf_storage/storage.ts:106-208](), [tensorboard/components/tf_storage/storage.ts:54-93]()

## URI State Management

The URI state management system handles the conversion between URL hash components and structured data, providing backwards compatibility and support for tab-based navigation.

### Component-Dictionary Conversion

The system converts between URI components (like `"events&runPrefix=train*"`) and dictionary representations:

```mermaid
graph LR
    subgraph "URI Component Processing"
        URIComponent["URI Component<br/>e.g., 'events&runPrefix=train*'"]
        componentToDict["componentToDict()"]
        StringDict["StringDict<br/>{__tab__: 'events', runPrefix: 'train*'}"]
        dictToComponent["dictToComponent()"]
    end
    
    subgraph "Storage Operations"
        readComponent["readComponent()"]
        writeComponent["writeComponent()"]
        URLHash["window.location.hash"]
        FakeHash["getFakeHash()"]
    end
    
    subgraph "Global State"
        useHash["useHash()"]
        tf_globals["tf_globals"]
    end
    
    URIComponent --> componentToDict
    componentToDict --> StringDict
    StringDict --> dictToComponent
    dictToComponent --> URIComponent
    
    readComponent --> URLHash
    readComponent --> FakeHash
    useHash --> readComponent
    tf_globals --> useHash
    
    writeComponent --> URLHash
    writeComponent --> FakeHash
```

Sources: [tensorboard/components/tf_storage/storage_utils.ts:43-112](), [tensorboard/components/tf_storage/storage_utils.ts:17-37]()

### TAB_KEY and Backwards Compatibility

The system maintains backwards compatibility with legacy URL schemes using the `TAB_KEY` constant:

- `TAB_KEY = '__tab__'` represents the active tab
- URI components like `#scalars` are converted to `{__tab__: 'scalars'}`
- The tab name is prepended to the URI component for compatibility

Sources: [tensorboard/components/tf_storage/storage_utils.ts:22](), [tensorboard/components/tf_storage/storage_utils.ts:62-64]()

## Polymer Component Integration

The storage system integrates with Polymer components through property bindings that automatically synchronize component state with persistent storage.

### Component Disambiguator System

To support multiple instances of the same component type, the system uses a disambiguator mechanism:

```mermaid
graph TB
    subgraph "Component Instances"
        Component1["Component Instance 1<br/>disambiguator='0'"]
        Component2["Component Instance 2<br/>disambiguator='1'"]
        Component3["Component Instance 3<br/>disambiguator='dashboard'"]
    end
    
    subgraph "Storage Keys"
        StorageKey1["Storage Key: '0.propertyName'"]
        StorageKey2["Storage Key: '1.propertyName'"]
        StorageKey3["Storage Key: 'dashboard.propertyName'"]
    end
    
    subgraph "URI Storage"
        URIStorage["URI Storage System"]
        getURIStorageName["getURIStorageName()"]
        DISAMBIGUATOR["DISAMBIGUATOR constant"]
    end
    
    Component1 --> StorageKey1
    Component2 --> StorageKey2
    Component3 --> StorageKey3
    
    StorageKey1 --> URIStorage
    StorageKey2 --> URIStorage
    StorageKey3 --> URIStorage
    
    getURIStorageName --> DISAMBIGUATOR
    DISAMBIGUATOR --> URIStorage
```

Sources: [tensorboard/components/tf_storage/storage.ts:52](), [tensorboard/components/tf_storage/storage.ts:254-264]()

### Property Binding Lifecycle

The storage system provides initializers and observers for Polymer properties:

1. **Initializers**: Set up property values from storage when component loads
2. **Observers**: Update storage when property values change
3. **Listeners**: React to storage changes from other components/tabs

```mermaid
graph TB
    subgraph "Component Lifecycle"
        ComponentInit["Component Initialization"]
        PropertyInit["Property Initialization"]
        PropertyChange["Property Change"]
        ComponentDestroy["Component Destruction"]
    end
    
    subgraph "Storage Binding"
        getInitializer["getInitializer()"]
        getObserver["getObserver()"]
        disposeBinding["disposeBinding()"]
    end
    
    subgraph "Event Management"
        addHashListener["addHashListener()"]
        addStorageListener["addStorageListener()"]
        removeListeners["removeListeners()"]
    end
    
    subgraph "Storage Updates"
        setComponentValue["setComponentValue()"]
        StorageChange["Storage Change"]
        PropertyUpdate["Property Update"]
    end
    
    ComponentInit --> getInitializer
    getInitializer --> PropertyInit
    getInitializer --> addHashListener
    getInitializer --> addStorageListener
    
    PropertyChange --> getObserver
    getObserver --> StorageChange
    
    StorageChange --> setComponentValue
    setComponentValue --> PropertyUpdate
    
    ComponentDestroy --> disposeBinding
    disposeBinding --> removeListeners
```

Sources: [tensorboard/components/tf_storage/storage.ts:147-189](), [tensorboard/components/tf_storage/storage.ts:190-207]()

## Event System and Cross-Tab Synchronization

The event system manages synchronization between components and across browser tabs using hash change and storage events.

### Event Listener Management

```mermaid
graph TB
    subgraph "Event Sources"
        HashChange["window.hashchange"]
        StorageEvent["window.storage"]
        ManualFire["fireStorageChanged()"]
    end
    
    subgraph "Listener Management"
        ListenKey["ListenKey Class"]
        hashListeners["hashListeners Set"]
        storageListeners["storageListeners Set"]
    end
    
    subgraph "Registration Functions"
        addHashListener["addHashListener()"]
        addStorageListener["addStorageListener()"]
        removeHashListenerByKey["removeHashListenerByKey()"]
        removeStorageListenerByKey["removeStorageListenerByKey()"]
    end
    
    subgraph "Component Updates"
        ComponentCallbacks["Component Callbacks"]
        PropertyUpdates["Property Updates"]
    end
    
    HashChange --> hashListeners
    StorageEvent --> storageListeners
    ManualFire --> storageListeners
    
    addHashListener --> ListenKey
    addStorageListener --> ListenKey
    ListenKey --> hashListeners
    ListenKey --> storageListeners
    
    hashListeners --> ComponentCallbacks
    storageListeners --> ComponentCallbacks
    ComponentCallbacks --> PropertyUpdates
    
    removeHashListenerByKey --> hashListeners
    removeStorageListenerByKey --> storageListeners
```

Sources: [tensorboard/components/tf_storage/listeners.ts:15-49](), [tensorboard/components/tf_storage/listeners.ts:23-30]()

## Legacy URL Compatibility and Migration

The system includes migration support for legacy URL schemes, particularly for the What-If Tool (WIT) plugin integration.

### WIT URL Compatibility

The `migrateLegacyURLScheme` function handles migration from old WIT URL parameters to the new plugin-based scheme:

```mermaid
graph TB
    subgraph "Legacy URL Scheme"
        LegacyParams["Legacy WIT Parameters<br/>examplesPath, hideModelPane2, etc."]
        LegacyURL["Legacy URL Format"]
    end
    
    subgraph "Migration Process"
        migrateLegacyURLScheme["migrateLegacyURLScheme()"]
        witUrlCompatibilitySet["witUrlCompatibilitySet"]
        TabCheck["Check __tab__ === 'whatif'"]
    end
    
    subgraph "New URL Scheme"
        NewParams["New Plugin Parameters<br/>p.whatif.examplesPath, etc."]
        NewURL["New URL Format"]
    end
    
    subgraph "Parameter Mapping"
        ParamList["Parameter List:<br/>• examplesPath<br/>• hideModelPane2<br/>• modelName1<br/>• modelName2<br/>• inferenceAddress1<br/>• maxExamples<br/>• etc."]
    end
    
    LegacyURL --> migrateLegacyURLScheme
    migrateLegacyURLScheme --> witUrlCompatibilitySet
    migrateLegacyURLScheme --> TabCheck
    
    witUrlCompatibilitySet --> ParamList
    TabCheck --> NewParams
    NewParams --> NewURL
    
    LegacyParams --> ParamList
```

Sources: [tensorboard/components/tf_storage/storage.ts:209-253](), [tensorboard/components/tf_storage/storage.ts:220-241]()

## Transition Strategy to Angular

The legacy components coexist with the modern Angular application through a hybrid approach that maintains the `tf_storage` system while gradually migrating functionality to NgRx-based state management.

### Coexistence Architecture

The legacy and modern systems share certain global state mechanisms while maintaining separate component architectures:

```mermaid
graph TB
    subgraph "Legacy System"
        PolymerComponents["Polymer Components"]
        tf_storage["tf_storage System"]
        URIStorage["URI Storage"]
        PropertyBindings["Property Bindings"]
    end
    
    subgraph "Modern System"
        AngularComponents["Angular Components"]
        NgRxStore["NgRx Store"]
        RouterState["Router State"]
        Effects["NgRx Effects"]
    end
    
    subgraph "Shared Infrastructure"
        URLHash["URL Hash State"]
        tf_globals["tf_globals System"]
        BrowserStorage["Browser Storage"]
        EventListeners["Event Listeners"]
    end
    
    subgraph "Migration Path"
        StateSync["State Synchronization"]
        GradualMigration["Gradual Component Migration"]
        CompatibilityLayer["Compatibility Layer"]
    end
    
    PolymerComponents --> tf_storage
    tf_storage --> URIStorage
    tf_storage --> PropertyBindings
    
    AngularComponents --> NgRxStore
    NgRxStore --> RouterState
    RouterState --> Effects
    
    URIStorage --> URLHash
    RouterState --> URLHash
    tf_storage --> tf_globals
    NgRxStore --> tf_globals
    
    URLHash --> EventListeners
    EventListeners --> StateSync
    StateSync --> GradualMigration
    GradualMigration --> CompatibilityLayer
```

Sources: [tensorboard/components/tf_storage/storage.ts:1-265](), [tensorboard/components/tf_globals/globals.ts:16-27]()

The legacy components system provides a foundation for gradual migration to the modern Angular architecture while maintaining backwards compatibility and existing functionality. The `tf_storage` system continues to operate alongside NgRx state management, allowing for incremental modernization of the TensorBoard frontend.