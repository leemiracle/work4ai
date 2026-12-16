# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

DRAKVUF Sandbox is an automated black-box malware analysis system built on the [DRAKVUF](https://drakvuf.com/) engine. This document provides a high-level introduction to the system architecture, components, and functionality. DRAKVUF Sandbox enables security researchers and analysts to safely analyze potentially malicious files without requiring an agent on the guest operating system.

For detailed information on system architecture, refer to [System Architecture](#2). For installation instructions, see [Installation and Setup](#3).

Sources: [README.md:6-10]()

## System Overview

DRAKVUF Sandbox combines several components to create a complete malware analysis platform. The system uses virtual machine introspection (VMI) to monitor malware behavior without being detected by the malware itself.

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["Web Interface"]
    end
    
    subgraph "Backend Services"
        API["REST API"]
        TaskMgmt["Karton Task System"]
        Drakrun["Drakrun Analysis Manager"]
    end
    
    subgraph "Analysis Environment"
        DRAKVUF["DRAKVUF Engine"]
        Xen["Xen Hypervisor"]
        VM["Windows Guest VM"]
        Sample["Malware Sample"]
    end
    
    UI --> API
    API --> TaskMgmt
    TaskMgmt --> Drakrun
    Drakrun --> DRAKVUF
    DRAKVUF --> Xen
    Xen --> VM
    VM --> Sample
```

**Key Components Overview Diagram**

Sources: [README.md:6-10]()

## Key Features

- **Agent-less Analysis**: Uses VM introspection to analyze malware without installing agents in the guest OS
- **Web Interface**: Provides a user-friendly interface for uploading samples and viewing analysis results
- **Automated Analysis**: Performs fully automated analysis of suspicious files
- **Detailed Reports**: Generates comprehensive reports of malware behavior
- **Snapshot Management**: Maintains clean VM snapshots for consistent analysis environments

Sources: [README.md:6-10]()

## Analysis Workflow

The system follows a structured workflow to analyze suspicious files:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant API as "REST API"
    participant Drakrun
    participant DRAKVUF
    participant VM as "Windows VM"
    
    User->>WebUI: Upload suspicious file
    WebUI->>API: Submit file
    API->>Drakrun: Create analysis task
    Drakrun->>VM: Restore clean snapshot
    Drakrun->>VM: Deploy sample
    VM->>VM: Execute sample
    DRAKVUF->>VM: Monitor execution
    DRAKVUF->>Drakrun: Collect behavioral data
    Drakrun->>API: Process & store results
    API->>WebUI: Provide analysis results
    WebUI->>User: Display analysis report
```

**Analysis Process Workflow Diagram**

Sources: [README.md:6-10]()

## System Components

DRAKVUF Sandbox consists of several core components that work together:

| Component | Description | Role |
|-----------|-------------|------|
| drakcore | Web interface and API server | Provides user interface and REST API endpoints |
| drakrun | Analysis manager | Handles VM management and coordinates analysis tasks |
| DRAKVUF Engine | VM introspection engine | Performs low-level monitoring of guest VM activity |
| Xen Hypervisor | Virtualization platform | Hosts guest Windows VM where samples are executed |
| Karton | Task management system | Coordinates analysis workflows and tasks |

For more detailed information about these components, see [Core Components](#2.1).

Sources: [README.md:6-10]()

## System Requirements

### Hardware Requirements
- Intel processor with Intel Virtualization Technology (VT-x) and Extended Page Tables (EPT)
- At least 2 core CPU and 5 GB RAM
- GRUB bootloader

### Supported Host Systems
- Debian 10 Buster
- Ubuntu 18.04 Bionic
- Ubuntu 20.04 Focal

### Supported Guest Systems
- Windows 7 (x64)
- Windows 10 build 2004 (x64)

### Virtualization Support
- Xen (works out of the box)
- VMware Workstation Player (requires Virtualize EPT option)
- KVM (experimental support)

Sources: [README.md:19-41]()

## Code Architecture Overview

The following diagram shows the relationships between key code components in the system:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        WebApp["Web Application"]
        CLI["Command Line Tools"]
    end
    
    subgraph "Backend Core"
        DrakCore["drakcore"]
        DrakRun["drakrun"]
        AnalysisManager["Analysis Manager"]
        VMController["VM Controller"]
    end
    
    subgraph "Analysis Components"
        DRAKVUF["DRAKVUF Engine"]
        Plugins["Analysis Plugins"]
        PostProcessors["Result Processors"]
    end
    
    WebApp --> DrakCore
    CLI --> DrakRun
    DrakCore --> AnalysisManager
    DrakRun --> AnalysisManager
    AnalysisManager --> VMController
    VMController --> DRAKVUF
    DRAKVUF --> Plugins
    Plugins --> PostProcessors
    PostProcessors --> DrakCore
```

**Code Component Relationship Diagram**

Sources: [README.md:6-10]()

## Current Development Status

DRAKVUF Sandbox is under active development, particularly on the master branch. Users should be aware that not everything works smoothly and may encounter issues. For the most stable experience, it's recommended to use the latest release version rather than the development branch.

Sources: [README.md:3-4]()

## Next Steps

For installation instructions and system setup, see [Installation and Setup](#3). To learn more about the detailed system architecture, check [System Architecture](#2). For information on how to use the system, refer to the [User Guide](#4).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [docs/regression_testing.rst](docs/regression_testing.rst)
- [docs/sandbox_development.rst](docs/sandbox_development.rst)
- [docs/understanding_sandbox.rst](docs/understanding_sandbox.rst)
- [docs/usage/integration.rst](docs/usage/integration.rst)
- [docs/usage/managing_snapshots.rst](docs/usage/managing_snapshots.rst)
- [docs/usage/optional_features.rst](docs/usage/optional_features.rst)
- [docs/usage/scaling.rst](docs/usage/scaling.rst)
- [docs/usage/troubleshooting.rst](docs/usage/troubleshooting.rst)
- [docs/usage/upgrading.rst](docs/usage/upgrading.rst)

</details>



This document provides a comprehensive overview of DRAKVUF Sandbox's system architecture, explaining how the different components work together to enable automated black-box malware analysis. For practical installation instructions, refer to [Installation and Setup](#3), and for usage details, see [User Guide](#4).

## High-Level Architecture Overview

DRAKVUF Sandbox is built on a multi-layered architecture that combines hardware virtualization technology, VM introspection capabilities, and analysis components. The system works without requiring agents inside the analyzed virtual machines, providing stealthier analysis.

### Technology Stack Diagram

```mermaid
flowchart TD
    User["User"] --> WebUI["Web UI\n(drakcore)"]
    WebUI --> ApiServer["REST API Server\n(drakrun.web.app)"]
    ApiServer --> KartonSystem["Karton System\n(Task Management)"]
    KartonSystem --> DrakrunWorkers["Drakrun Workers\n(drakrun.main)"]
    DrakrunWorkers --> DRAKVUF["DRAKVUF Engine"]
    DRAKVUF --> LibVMI["LibVMI"]
    LibVMI --> Xen["Xen Hypervisor"]
    Xen --> GuestVMs["Windows Guest VMs"]
    
    subgraph InterfaceLayer ["Interface Layer"]
        WebUI
        ApiServer
    end
    
    subgraph OrchestrationLayer ["Orchestration Layer"]
        KartonSystem
    end
    
    subgraph AnalysisLayer ["Analysis Layer"]
        DrakrunWorkers
    end
    
    subgraph IntrospectionLayer ["Introspection Layer"]
        DRAKVUF
        LibVMI
    end
    
    subgraph HypervisorLayer ["Hypervisor Layer"]
        Xen
    end
    
    subgraph GuestLayer ["Guest Layer"]
        GuestVMs
    end
```

Sources: [docs/understanding_sandbox.rst:5-14](), [docs/sandbox_development.rst:14-33]()

The architecture consists of the following layers:

1. **Hardware Layer**: Relies on Intel VT-x and EPT extensions for hardware-accelerated virtualization
2. **Hypervisor Layer**: Uses the Xen hypervisor to manage virtual machines
3. **Introspection Layer**: Leverages LibVMI for VM memory introspection and DRAKVUF for hooking system calls
4. **Analysis Layer**: Consists of drakrun instances that manage the analysis workflow
5. **Orchestration Layer**: Uses the Karton framework for task management and coordination
6. **Interface Layer**: Provides web UI and REST API for user interaction

## Core System Components

DRAKVUF Sandbox is comprised of several key components that work together to provide the complete malware analysis functionality.

### Component Interaction Diagram

```mermaid
flowchart TB
    subgraph FrontendComponents ["Frontend Components"]
        WebUI["Web UI\n(drakcore)"]
        ApiServer["REST API Server\n(drakrun.web.app)"]
    end
    
    subgraph BackendComponents ["Backend Components"]
        KartonSystem["Karton System\n(drak-system)"]
        Drakrun1["drakrun@1\n(drakrun.main)"]
        Drakrun2["drakrun@2\n(drakrun.main)"]
        DrakrunN["drakrun@n\n(drakrun.main)"]
    end
    
    subgraph AnalysisEnvironment ["Analysis Environment"]
        DRAKVUF["DRAKVUF Engine"]
        LibVMI["LibVMI"]
        Xen["Xen Hypervisor"]
        VM1["VM Instance 1"]
        VM2["VM Instance 2"]
        VMN["VM Instance n"]
    end
    
    subgraph StorageLayer ["Storage"]
        MinIO["MinIO Object Storage"]
        Redis["Redis"]
        Snapshots["VM Snapshots"]
    end
    
    WebUI --> ApiServer
    ApiServer --> KartonSystem
    KartonSystem --> Drakrun1
    KartonSystem --> Drakrun2
    KartonSystem --> DrakrunN
    
    Drakrun1 --> DRAKVUF
    Drakrun2 --> DRAKVUF
    DrakrunN --> DRAKVUF
    
    DRAKVUF --> LibVMI
    LibVMI --> Xen
    
    Xen --> VM1
    Xen --> VM2
    Xen --> VMN
    
    Drakrun1 --> MinIO
    Drakrun2 --> MinIO
    DrakrunN --> MinIO
    
    KartonSystem --> Redis
    Drakrun1 --> Snapshots
    Drakrun2 --> Snapshots
    DrakrunN --> Snapshots
```

Sources: [docs/understanding_sandbox.rst:15-21](), [docs/sandbox_development.rst:94-126]()

The primary components of the DRAKVUF Sandbox are:

1. **drakrun**: Analysis worker instances that fetch samples, manage VMs, and perform analysis. Each instance (`drakrun@1`, `drakrun@2`, etc.) handles one concurrent VM. Implemented in [drakrun/drakrun/main.py]().

2. **drakcore** (Web UI): Provides a graphical interface for users to submit samples and view analysis results. Built with React and a Bootstrap theme.

3. **REST API Server**: Serves as the backend for the web UI and programmatic integrations. Implemented in [drakrun/drakrun/web/app.py]().

4. **karton-system** (Task Management): Internal task management system for dispatching jobs between workers, using Redis for queue management.

5. **Analysis Environment**: Combines the DRAKVUF engine, VM introspection, and analysis logic to extract behavioral data from malware samples.

## Analysis Workflow

The following diagram illustrates the execution flow of a typical malware analysis job in DRAKVUF Sandbox.

### Analysis Sequence Diagram

```mermaid
sequenceDiagram
    actor User as "User"
    participant WebUI as "Web UI"
    participant ApiServer as "REST API Server"
    participant Karton as "Karton System"
    participant Drakrun as "Drakrun Worker"
    participant DRAKVUF as "DRAKVUF Engine"
    participant VM as "Windows VM"
    
    User->>WebUI: Upload Sample
    WebUI->>ApiServer: Submit for Analysis (/upload endpoint)
    ApiServer->>Karton: Create Analysis Task (karton.add_task)
    Karton->>Drakrun: Dispatch Task (karton.Consumer)
    Drakrun->>Drakrun: Restore Clean VM Snapshot
    Drakrun->>VM: Deploy Sample (DRAKVUF injector)
    Drakrun->>DRAKVUF: Start Monitoring
    VM->>VM: Execute Sample
    DRAKVUF->>Drakrun: Collect Behavioral Data
    Drakrun->>Karton: Return Analysis Results (karton.add_task)
    Karton->>ApiServer: Process Results
    ApiServer->>WebUI: Provide Analysis Report (/analysis endpoint)
    WebUI->>User: Display Results
```

Sources: [docs/understanding_sandbox.rst:22-34](), [docs/usage/integration.rst:46-82]()

The typical workflow for analyzing a malware sample in DRAKVUF Sandbox:

1. **Sample Submission**: User submits a sample through the web interface or API
2. **Task Creation**: The sample is converted into a Karton task with appropriate headers
3. **Task Dispatching**: The task is dispatched to an available drakrun instance
4. **VM Preparation**: The drakrun instance restores a clean VM snapshot
5. **Sample Execution**: The sample is injected into the VM and executed
6. **Behavior Monitoring**: DRAKVUF monitors the execution and collects behavioral data
7. **Result Processing**: The collected data is processed and stored
8. **Result Reporting**: Analysis results are made available through the web interface or API

## Storage and Resource Management

DRAKVUF Sandbox uses several different storage systems to manage various types of data produced during analysis.

### Storage Architecture Diagram

```mermaid
flowchart LR
    subgraph StorageResources ["Storage Resources"]
        MinIO["MinIO Object Storage"]
        Redis["Redis"]
        ZFS["ZFS Storage (Optional)"]
    end
    
    subgraph DataTypes ["Data Types"]
        Samples["Malware Samples"]
        Snapshots["VM Snapshots"]
        Logs["Analysis Logs"]
        Dumps["Memory Dumps\n(dumps.zip)"]
        PCAP["Network Captures\n(dumps.pcap)"]
        Results["Analysis Results"]
    end
    
    Samples --> MinIO
    Snapshots --> ZFS
    Snapshots --> MinIO
    Logs --> MinIO
    Dumps --> MinIO
    PCAP --> MinIO
    Results --> MinIO
    
    subgraph TaskManagement ["Task Management"]
        TaskQueue["Task Queue"]
        TaskState["Task State"]
    end
    
    TaskQueue --> Redis
    TaskState --> Redis
```

Sources: [docs/usage/optional_features.rst:10-36](), [docs/usage/integration.rst:17-21]()

DRAKVUF Sandbox manages several types of resources:

1. **VM Snapshots**: Base VM images and analysis snapshots, which can be optionally stored using ZFS for better performance and snapshot capabilities
2. **Analysis Artifacts**: Logs, memory dumps, network captures, and other outputs from analysis stored in MinIO object storage
3. **Task Queue**: Managed by Karton using Redis for coordinating work across the system
4. **Object Storage**: MinIO for storing binary data such as samples and analysis outputs

### File Storage Configuration

The system can be configured to use different storage backends:

- Default storage is filesystem-based
- ZFS backend can be enabled for improved performance and snapshot capabilities
- Storage configuration is defined in `/etc/drakrun/config.ini`

## Plugin System and Analysis Capabilities

DRAKVUF Sandbox leverages the plugin architecture of the DRAKVUF Engine to monitor various aspects of the malware behavior.

### Plugin System Diagram

```mermaid
flowchart TB
    subgraph AnalysisPipeline ["Analysis Pipeline"]
        SampleSubmission["Sample Submission\n(/upload endpoint)"]
        TaskCreation["Task Creation\n(karton.add_task)"]
        VMPreparation["VM Preparation\n(restore_vm_snapshot)"]
        SampleExecution["Sample Execution\n(drakrun.inject)"]
        BehaviorCapture["Behavior Capture\n(DRAKVUF plugins)"]
        ResultProcessing["Result Processing\n(process_output)"]
    end
    
    SampleSubmission --> TaskCreation
    TaskCreation --> VMPreparation
    VMPreparation --> SampleExecution
    SampleExecution --> BehaviorCapture
    BehaviorCapture --> ResultProcessing
    
    subgraph PluginSystem ["DRAKVUF Plugin System"]
        ProcessList["Process List\n(procmon plugin)"]
        APICall["API Calls\n(apimon plugin)"]
        FileIO["File I/O\n(filetracer plugin)"]
        NetworkActivity["Network Activity\n(socketmon plugin)"]
        RegistryAccess["Registry Access\n(regmon plugin)"]
    end
    
    BehaviorCapture --> ProcessList
    BehaviorCapture --> APICall
    BehaviorCapture --> FileIO
    BehaviorCapture --> NetworkActivity
    BehaviorCapture --> RegistryAccess
```

Sources: [docs/usage/integration.rst:46-82]()

The DRAKVUF Engine provides several plugins to capture different aspects of malware behavior:

1. **Process Monitoring**: Tracks process creation and termination
2. **API Call Monitoring**: Records function calls to detect malicious behavior
3. **File System Monitoring**: Tracks file operations (create, read, write, delete)
4. **Network Monitoring**: Captures network traffic and connection attempts
5. **Registry Monitoring**: Records registry operations for configuration changes
6. **Memory Dumping**: Extracts memory regions for further analysis

## Scalability and Deployment

DRAKVUF Sandbox can be deployed in various configurations to meet different needs and scale requirements.

### Scaling Configurations

```mermaid
flowchart TB
    subgraph SingleHostDeployment ["Single Host Deployment"]
        Host1["Host System"]
        Host1 --- Xen1["Xen Hypervisor"]
        Xen1 --- Drakrun1["drakrun@1"]
        Xen1 --- Drakrun2["drakrun@2"]
        Host1 --- WebUI1["Web UI"]
        Host1 --- Storage1["Storage"]
    end
    
    subgraph MultiHostDeployment ["Multi-Host Deployment"]
        AnalysisHost["Analysis Host"]
        WebHost["Web Host"]
        StorageHost["Storage Host"]
        
        AnalysisHost --- Xen2["Xen Hypervisor"]
        Xen2 --- Drakrun3["drakrun@1"]
        Xen2 --- Drakrun4["drakrun@2"]
        
        WebHost --- WebUI2["Web UI"]
        WebHost --- API["REST API"]
        
        StorageHost --- MinIO["MinIO"]
        StorageHost --- Redis["Redis"]
        
        WebUI2 --> API
        API --> Drakrun3
        API --> Drakrun4
        Drakrun3 --> MinIO
        Drakrun4 --> MinIO
    end
```

Sources: [docs/usage/scaling.rst:1-41](), [docs/usage/integration.rst:5-29]()

DRAKVUF Sandbox can be scaled in several ways:

1. **Vertical Scaling**: Adding more VMs to a single host by running multiple drakrun instances using the `draksetup scale <num_instances>` command
2. **Horizontal Scaling**: Distributing the system across multiple hosts, with dedicated analysis, web, and storage servers
3. **Component Separation**: Running different components (web UI, storage, analysis workers) on different machines

The basic deployment model involves:

1. **Host System**: Running Xen, DRAKVUF, and drakrun instances
2. **Web Server**: Running the web interface and API
3. **Storage**: For VM snapshots, samples, and analysis results

## Optional Features

The DRAKVUF Sandbox architecture supports various optional components that can be enabled to enhance analysis capabilities.

### Networking Support

Networking can be configured to allow the analyzed samples to access the internet or custom network services. The configuration involves:

- Setting `net_enable=1` in `/etc/drakrun/config.ini`
- Configuring the `out_interface` parameter
- Optional DNS configuration using dnschef

Sources: [docs/usage/optional_features.rst:37-84]()

### MS Office Support

For analyzing malicious documents, MS Office can be installed in the VM template:

- Microsoft Office must be installed in the guest VM
- Registry keys need to be adjusted to disable security features
- This setup must be done before creating the VM snapshot

Sources: [docs/usage/optional_features.rst:85-112]()

### ProcDOT Integration

The system can be configured to generate behavioral graphs using ProcDOT:

- ProcDOT binary must be installed at `/opt/procdot/procmon2dot`
- Analysis reports will include behavioral graphs

Sources: [docs/usage/optional_features.rst:113-126]()

## Integration Capabilities

DRAKVUF Sandbox can be integrated with other systems through the Karton framework.

### Karton Integration

The Karton framework allows DRAKVUF Sandbox to be connected to larger analysis pipelines:

- External systems can submit samples via Karton tasks
- Analysis results can be consumed by other systems through Karton
- Standard task headers and payloads provide a consistent integration interface

Sources: [docs/usage/integration.rst:5-82]()

## Conclusion

DRAKVUF Sandbox provides a comprehensive architecture for automated malware analysis, combining virtualization technology, VM introspection, and modular components. This design enables scalable, stealthy analysis of malware samples without requiring agents in the guest OS.

The system's modular approach allows for customization, scaling, and integration with other security tools and workflows, making it suitable for both standalone use and as part of larger security infrastructures.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [docs/regression_testing.rst](docs/regression_testing.rst)
- [docs/sandbox_development.rst](docs/sandbox_development.rst)
- [docs/usage/integration.rst](docs/usage/integration.rst)
- [docs/usage/upgrading.rst](docs/usage/upgrading.rst)
- [drakrun/analyzer/analysis_options.py](drakrun/analyzer/analysis_options.py)
- [drakrun/analyzer/analyzer.py](drakrun/analyzer/analyzer.py)
- [drakrun/analyzer/postprocessing/indexer.py](drakrun/analyzer/postprocessing/indexer.py)
- [drakrun/analyzer/postprocessing/plugins/__init__.py](drakrun/analyzer/postprocessing/plugins/__init__.py)
- [drakrun/analyzer/postprocessing/plugins/build_process_tree.py](drakrun/analyzer/postprocessing/plugins/build_process_tree.py)
- [drakrun/analyzer/postprocessing/plugins/index_logs.py](drakrun/analyzer/postprocessing/plugins/index_logs.py)
- [drakrun/analyzer/postprocessing/process_tree.py](drakrun/analyzer/postprocessing/process_tree.py)
- [drakrun/data/config.toml](drakrun/data/config.toml)
- [drakrun/lib/config.py](drakrun/lib/config.py)
- [drakrun/lib/paths.py](drakrun/lib/paths.py)
- [drakrun/web/analysis.py](drakrun/web/analysis.py)
- [drakrun/web/app.py](drakrun/web/app.py)
- [requirements.txt](requirements.txt)

</details>



This page details the main components that constitute the DRAKVUF Sandbox architecture. It provides an overview of each core component and explains how they interact to enable automated malware analysis. For information about the analysis engine specifically, see [Analysis Engine](#2.2).

## System Architecture Overview

DRAKVUF Sandbox is architected as a set of interconnected components that work together to provide automated malware analysis capabilities.

```mermaid
graph TD
    User["User/Analyst"] --> WebUI["Web Interface"]
    WebUI --> RestAPI["REST API"]
    RestAPI --> Redis["Redis Queue"]
    Redis --> DrakrunAnalyzer["Drakrun Analyzer"]
    DrakrunAnalyzer --> DRAKVUF["DRAKVUF Engine"]
    DRAKVUF --> VM["Windows Guest VM"]
    DrakrunAnalyzer --> Storage["Analysis Storage"]
    RestAPI --> Storage
    
    subgraph "Host System"
        RestAPI
        Redis
        DrakrunAnalyzer
        DRAKVUF
        Storage
    end
    
    subgraph "Guest System"
        VM
    end
```

Sources: [drakrun/web/app.py:1-248](), [drakrun/analyzer/analyzer.py:1-219](), [docs/index.rst:1-43]()

## Core Components

### Web Interface

The Web Interface provides users with a graphical interface to interact with the DRAKVUF Sandbox. It allows users to:

- Submit malware samples for analysis
- View analysis results and reports
- Check the status of ongoing analyses

Implemented as a React application, the Web Interface communicates with the REST API to submit samples and retrieve analysis results.

### REST API

The REST API serves as the main entry point for both the Web Interface and any programmatic integrations with the sandbox. It is implemented as a Flask application in [drakrun/web/app.py]().

Key endpoints include:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/upload` | POST | Submit samples for analysis |
| `/list` | GET | List recent analyses |
| `/status/<task_uid>` | GET | Check analysis status |
| `/processed/<task_uid>/<which>` | GET | Retrieve processed analysis data |
| `/logs/<task_uid>/<log_type>` | GET | Retrieve raw logs |

Sample submission workflow:
1. Sample is uploaded via the `/upload` endpoint
2. A unique job ID is generated
3. The sample is stored in the analysis directory
4. Analysis options are configured
5. The analysis task is enqueued in Redis
6. The job ID is returned to the caller

Sources: [drakrun/web/app.py:52-107](), [drakrun/web/app.py:127-131](), [drakrun/web/app.py:133-141]()

### Redis Queue

Redis serves as the task queue system that connects the REST API with the analyzer components. It stores:

- Analysis tasks waiting to be processed
- Status information about ongoing analyses
- Metadata about completed analyses

The Redis configuration is defined in [drakrun/data/config.toml:1-4]() and accessed through the `get_redis_connection` function.

```mermaid
sequenceDiagram
    participant User as User
    participant WebUI as Web Interface
    participant API as REST API
    participant Redis as Redis Queue
    participant Analyzer as Drakrun Analyzer
    
    User->>WebUI: Submit sample
    WebUI->>API: POST /upload
    API->>Redis: Enqueue analysis task
    API->>User: Return task_uid
    Analyzer->>Redis: Poll for new tasks
    Redis->>Analyzer: Return analysis task
    Analyzer->>Analyzer: Perform analysis
    Analyzer->>Redis: Update task status
    User->>WebUI: Check analysis status
    WebUI->>API: GET /status/{task_uid}
    API->>Redis: Query task status
    Redis->>API: Return task status
    API->>WebUI: Return status information
    WebUI->>User: Display status
```

Sources: [drakrun/lib/config.py:13-23](), [drakrun/web/app.py:26-35]()

### Drakrun Analyzer

The Drakrun Analyzer is the core component responsible for performing the actual analysis of malware samples. It:

1. Manages virtual machines through the Xen hypervisor
2. Controls the DRAKVUF engine to monitor sample execution
3. Processes analysis results

The main analysis functionality is implemented in the `analyze_file` function in [drakrun/analyzer/analyzer.py:118-219]().

Key subcomponents:

- **VM Management**: Responsible for creating, restoring, and managing Windows VMs
- **Sample Injection**: Injects the malware sample into the VM
- **DRAKVUF Integration**: Configures and runs the DRAKVUF engine to monitor VM execution
- **Postprocessing**: Processes raw logs and data into structured analysis results

```mermaid
graph TD
    subgraph "Drakrun Analyzer"
        Analyzer["analyze_file()"] --> VMManagement["VM Management"]
        Analyzer --> SampleInjection["Sample Injection"]
        Analyzer --> DrakvufIntegration["DRAKVUF Integration"]
        Analyzer --> Postprocessing["Postprocessing"]
        
        VMManagement --> Xen["Xen Hypervisor"]
        DrakvufIntegration --> DRAKVUF["DRAKVUF Engine"]
        Postprocessing --> Plugins["Postprocessing Plugins"]
    end
    
    Xen --> VM["Windows VM"]
    DRAKVUF --> VM
    SampleInjection --> VM
```

Sources: [drakrun/analyzer/analyzer.py:118-219](), [drakrun/analyzer/analysis_options.py:1-62]()

### Analysis Storage

The Analysis Storage component stores all artifacts generated during the analysis process. The directory structure is defined in [drakrun/lib/paths.py:1-34]().

Each analysis is stored in a unique directory within `/var/lib/drakrun/analyses/`, identified by a UUID. The structure is accessed through the `AnalysisStorage` class in [drakrun/web/analysis.py:13-67]().

Key storage elements include:

| File/Directory | Purpose |
|----------------|---------|
| `sample` | The original sample file |
| `*.log` | Raw logs from various DRAKVUF plugins |
| `index/` | Indexed logs for efficient access |
| `memdumps/` | Memory dumps captured during analysis |
| `dump.pcap` | Network traffic capture |
| `process_tree.json` | Reconstructed process hierarchy |
| `graph.dot` | Visualization of process relationships |
| `metadata.json` | Analysis metadata (timestamps, hashes, etc.) |

Sources: [drakrun/lib/paths.py:1-43](), [drakrun/web/analysis.py:13-67](), [drakrun/analyzer/postprocessing/plugins/__init__.py:1-41]()

## Component Interaction

The components interact through a well-defined workflow:

1. A user uploads a sample through the Web Interface
2. The Web Interface sends the sample to the REST API
3. The REST API enqueues an analysis task in Redis
4. The Drakrun Analyzer picks up the task from Redis
5. The Analyzer performs the analysis using the DRAKVUF engine
6. Results are stored in the Analysis Storage
7. The Web Interface retrieves and displays the results via the REST API

Configuration for the system is centralized in `/etc/drakrun/config.toml`, parsed using the classes in [drakrun/lib/config.py:13-60]().

```mermaid
graph TD
    subgraph "Sample Submission"
        Upload["Upload sample"] --> Enqueue["Enqueue analysis"]
    end
    
    subgraph "Analysis Process"
        FetchTask["Fetch analysis task"] --> PrepareVM["Prepare VM"]
        PrepareVM --> RunAnalysis["Run analysis with DRAKVUF"]
        RunAnalysis --> ProcessResults["Process results"]
    end
    
    subgraph "Result Retrieval"
        QueryStatus["Query analysis status"] --> FetchResults["Fetch analysis results"]
        FetchResults --> DisplayResults["Display results"]
    end
    
    Upload --> FetchTask
    ProcessResults --> QueryStatus
```

Sources: [drakrun/web/app.py:52-107](), [drakrun/analyzer/analyzer.py:118-219]()

## Configuration Management

DRAKVUF Sandbox configuration is managed through several key files:

1. **Main Configuration**: `/etc/drakrun/config.toml` defines system-wide settings like Redis connection, network configuration, and analysis defaults.

2. **Analysis Options**: Runtime analysis options are handled by the `AnalysisOptions` class in [drakrun/analyzer/analysis_options.py:9-61](), controlling aspects like timeout, enabled plugins, and networking.

3. **File System Paths**: Standard paths used by the system are defined in [drakrun/lib/paths.py:1-43](), ensuring consistency across components.

The configuration defaults are installed from [drakrun/data/config.toml:1-13]() when the system is first set up.

Sources: [drakrun/data/config.toml:1-13](), [drakrun/lib/config.py:13-60](), [drakrun/lib/paths.py:1-43]()

---

# Page: Analysis Engine

# Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/understanding_sandbox.rst](docs/understanding_sandbox.rst)
- [docs/usage/managing_snapshots.rst](docs/usage/managing_snapshots.rst)
- [docs/usage/optional_features.rst](docs/usage/optional_features.rst)
- [docs/usage/scaling.rst](docs/usage/scaling.rst)
- [docs/usage/troubleshooting.rst](docs/usage/troubleshooting.rst)
- [drakrun/analyzer/analysis_options.py](drakrun/analyzer/analysis_options.py)
- [drakrun/analyzer/analyzer.py](drakrun/analyzer/analyzer.py)
- [drakrun/analyzer/postprocessing/indexer.py](drakrun/analyzer/postprocessing/indexer.py)
- [drakrun/analyzer/postprocessing/plugins/__init__.py](drakrun/analyzer/postprocessing/plugins/__init__.py)
- [drakrun/analyzer/postprocessing/plugins/build_process_tree.py](drakrun/analyzer/postprocessing/plugins/build_process_tree.py)
- [drakrun/analyzer/postprocessing/plugins/index_logs.py](drakrun/analyzer/postprocessing/plugins/index_logs.py)
- [drakrun/analyzer/postprocessing/process_tree.py](drakrun/analyzer/postprocessing/process_tree.py)
- [drakrun/data/config.toml](drakrun/data/config.toml)
- [drakrun/lib/config.py](drakrun/lib/config.py)
- [drakrun/lib/paths.py](drakrun/lib/paths.py)
- [drakrun/web/analysis.py](drakrun/web/analysis.py)
- [drakrun/web/app.py](drakrun/web/app.py)
- [requirements.txt](requirements.txt)

</details>



The Analysis Engine is the core component of DRAKVUF Sandbox responsible for processing submitted samples, orchestrating their execution in isolated virtual machines, monitoring their behavior through DRAKVUF, and post-processing collected data. This page explains the workflow, configuration options, storage mechanisms, and post-processing steps involved in the analysis process.

## Architecture Overview

The Analysis Engine sits at the heart of DRAKVUF Sandbox, bridging the user-facing components with the underlying virtualization infrastructure.

### Analysis Engine in System Context

```mermaid
flowchart TD
    subgraph "User Interface"
        WebUI["Web UI"]
        API["REST API"]
    end

    subgraph "Analysis Engine"
        Worker["Worker (analyzer.py)"]
        AnalysisOptions["Analysis Options"]
        PostProcessing["Post-processing Plugins"]
    end

    subgraph "Storage"
        AnalysisDir["Analysis Directory<br>/var/lib/drakrun/analyses"]
    end

    subgraph "Virtualization Infrastructure"
        DRAKVUF["DRAKVUF Engine"]
        VM["Windows Guest VM"]
        Xen["Xen Hypervisor"]
    end

    WebUI --> API
    API --> Worker
    Worker --> AnalysisOptions
    Worker --> DRAKVUF
    DRAKVUF --> VM
    Xen --> VM
    Worker --> AnalysisDir
    Worker --> PostProcessing
    PostProcessing --> AnalysisDir
```

Sources: [drakrun/analyzer/analyzer.py:118-219](), [drakrun/lib/paths.py:1-43]()

### Analysis Workflow

```mermaid
sequenceDiagram
    participant Web as Web Interface
    participant Redis as Redis Queue
    participant Worker as Analysis Worker
    participant VM as Windows VM
    participant DRAKVUF as DRAKVUF Engine
    participant Storage as Analysis Storage

    Web->>Redis: Enqueue sample for analysis
    Redis->>Worker: Dequeue analysis task
    Worker->>Worker: Set substatus "starting_vm"
    Worker->>VM: Restore clean VM snapshot
    Worker->>Worker: Set substatus "preparing_vm"
    Worker->>VM: Copy sample to VM
    Worker->>Worker: Set substatus "analyzing"
    Worker->>DRAKVUF: Start monitoring
    Worker->>VM: Execute sample
    DRAKVUF->>Storage: Collect raw logs
    Note over VM,DRAKVUF: Analysis runs until timeout
    Worker->>Worker: Set substatus "postprocessing"
    Worker->>Storage: Run post-processing plugins
    Worker->>Worker: Set substatus "done"
```

Sources: [drakrun/analyzer/analyzer.py:118-219](), [drakrun/web/app.py:52-107]()

## Analysis Process

### Sample Submission

Sample submission initiates the analysis process. When a file is uploaded through the API, it is stored in the analysis directory and an analysis task is created:

1. A unique job ID (UUID) is generated
2. The uploaded file is saved to `/var/lib/drakrun/analyses/<job_id>/sample`
3. File metadata (name, type, SHA256) is collected
4. Analysis options are prepared based on user parameters and defaults
5. The analysis task is enqueued to Redis
6. The job ID is returned to the user for later reference

Sources: [drakrun/web/app.py:52-107]()

### Analysis Configuration

Analysis is configurable through the `AnalysisOptions` class, which defines parameters such as:

| Option | Description | Default |
|--------|-------------|---------|
| `sample_path` | Path to the sample file | None |
| `target_filename` | Filename on the VM desktop | Sample filename |
| `start_command` | Command to execute on the VM | Auto-detected |
| `plugins` | DRAKVUF plugins to enable | From config |
| `timeout` | Analysis timeout in seconds | 300 |
| `net_enable` | Enable internet access | False |
| `apimon_hooks_path` | Alternative hooks list | None |
| `syscall_hooks_path` | Alternative syscall list | None |

Sources: [drakrun/analyzer/analysis_options.py:9-62](), [drakrun/data/config.toml:1-13]()

### Virtual Machine Management

The Analysis Engine manages VM instances to provide isolated environments for sample execution:

1. For each analysis task, a clean VM is restored from a snapshot
2. Network configuration is applied based on settings
3. The guest OS is verified to be ready via Drakshell
4. A post-restore script may be executed to prepare the environment
5. The sample is injected into the VM at the specified location
6. After analysis, the VM is destroyed (unless `no_vm_restore` is set)

Sources: [drakrun/analyzer/analyzer.py:140-154]()

### Sample Execution and Monitoring

When the sample is executed in the VM:

1. If `start_command` is not specified, it's auto-detected based on file type
2. DRAKVUF is started with configured plugins and output redirected to `drakmon.log`
3. Tcpdump is started if network is enabled to capture network traffic
4. The sample is executed using drakshell
5. DRAKVUF monitors the execution for the specified timeout period
6. If the timeout is reached, DRAKVUF is terminated

Sources: [drakrun/analyzer/analyzer.py:184-211]()

## Data Collection and Processing

### Raw Data Collection

During analysis, the following raw data is collected:

| Data Type | File | Description |
|-----------|------|-------------|
| DRAKVUF logs | `*.log` | Raw DRAKVUF plugin output |
| Network traffic | `dump.pcap` | Network capture if enabled |
| Memory dumps | `memdumps/*` | Memory dumps from memdump plugin |
| TLS keys | `wireshark_key_file.txt` | TLS session keys for decryption |

Sources: [drakrun/web/analysis.py:13-66]()

### Post-processing Pipeline

```mermaid
flowchart LR
    Raw["Raw Data"] --> Postprocess["Postprocessing Engine"]
    
    subgraph "Postprocessing Plugins"
        SplitLogs["split_drakmon_log"]
        BuildTree["build_process_tree"]
        GenGraph["generate_graphs"]
        GenWireshark["generate_wireshark_key_file"]
        CAPAAnalysis["capa_analysis"]
        IndexLogs["index_logs"]
        CompressDumps["crop_dumps"]
        CompressIPT["compress_ipt"]
    end
    
    Postprocess --> SplitLogs
    Postprocess --> BuildTree
    BuildTree --> CAPAAnalysis
    Postprocess --> GenGraph
    Postprocess --> GenWireshark
    Postprocess --> IndexLogs
    Postprocess --> CompressDumps
    Postprocess --> CompressIPT
    
    SplitLogs --> ProcessedLogs["Individual Plugin Logs"]
    BuildTree --> ProcessTree["process_tree.json"]
    GenGraph --> Graphs["graph.dot"]
    GenWireshark --> WiresharkKeys["wireshark_key_file.txt"]
    CAPAAnalysis --> TTPs["ttps.json"]
    IndexLogs --> LogIndex["Log Indices"]
    CompressDumps --> DumpsZip["dumps.zip"]
    CompressIPT --> IPTZip["ipt.zip"]
```

Sources: [drakrun/analyzer/postprocessing/plugins/__init__.py:11-41]()

### Post-processing Plugins

The Analysis Engine includes several post-processing plugins that generate derived data from raw logs:

| Plugin | Input | Output | Purpose |
|--------|-------|--------|---------|
| `split_drakmon_log` | `drakmon.log` | Plugin-specific logs | Splits raw logs by plugin |
| `build_process_tree` | `procmon.log` | `process_tree.json` | Creates process hierarchy |
| `generate_graphs` | `drakmon.log` | `graph.dot` | Generates behavioral graphs |
| `generate_wireshark_key_file` | `tlsmon.log` | `wireshark_key_file.txt` | Extracts TLS keys |
| `capa_analysis` | `process_tree.json`, `inject.log` | `ttps.json` | Identifies capabilities |
| `crop_dumps` | `dumps` directory | `dumps.zip` | Compresses memory dumps |
| `index_logs` | `procmon.log` | `index/*` | Creates indices for logs |

Sources: [drakrun/analyzer/postprocessing/plugins/__init__.py:11-41](), [drakrun/analyzer/postprocessing/plugins/index_logs.py:1-32]()

## Storage and Retrieval

### Storage Structure

Analysis results are stored in a dedicated directory structure:

```
/var/lib/drakrun/analyses/
└── <job_id>/
    ├── sample                 # Original sample file
    ├── drakmon.log            # Raw DRAKVUF logs
    ├── *.log                  # Plugin-specific logs
    ├── dump.pcap              # Network traffic capture
    ├── process_tree.json      # Process hierarchy
    ├── ttps.json              # CAPA analysis results
    ├── graph.dot              # Behavioral graph
    ├── wireshark_key_file.txt # TLS session keys
    ├── memdumps/              # Memory dumps directory
    ├── dumps.zip              # Compressed memory dumps
    └── index/                 # Log indices directory
```

Sources: [drakrun/lib/paths.py:14](), [drakrun/web/analysis.py:13-66]()

### Data Retrieval API

The Analysis Engine provides API endpoints for retrieving analysis results:

| Endpoint | Description | Implementation |
|----------|-------------|----------------|
| `/status/<task_uid>` | Get analysis status | `app.py:status()` |
| `/processed/<task_uid>/<which>` | Get post-processed data | `app.py:processed()` |
| `/logs/<task_uid>/<log_type>` | Get raw logs | `app.py:logs()` |
| `/pcap_dump/<task_uid>` | Get network capture | `app.py:pcap_dump()` |
| `/dumps/<task_uid>` | Get memory dumps | `app.py:dumps()` |
| `/graph/<task_uid>` | Get behavioral graph | `app.py:graph()` |
| `/metadata/<task_uid>` | Get analysis metadata | `app.py:metadata()` |

Sources: [drakrun/web/app.py:143-237]()

## Log Indexing and Filtering

The Analysis Engine includes a log indexing mechanism that enables efficient filtering and retrieval of log entries:

1. Process tree is built from `procmon.log` to establish process hierarchy
2. Each process in the tree is assigned a sequential ID
3. Log entries are indexed by process sequential ID and event type
4. Indices contain block ranges for efficient retrieval
5. API provides filtered log access via `/logs/<task_uid>/<log_type>/process/<seqid>` endpoint

This enables efficient navigation of large log files by process and event type.

Sources: [drakrun/analyzer/postprocessing/indexer.py:13-95](), [drakrun/web/app.py:162-184]()

## Integration with Optional Features

The Analysis Engine integrates with several optional features:

1. **Networking**: If enabled, provides internet access to the analyzed sample
2. **MS Office Support**: Enables analysis of Office documents with macro content
3. **ProcDOT Integration**: Generates visual behavioral graphs using ProcDOT
4. **CAPA Analysis**: Identifies capabilities and tactics in analyzed samples

For more details on these features, see [Optional Features](#4.3).

Sources: [docs/usage/optional_features.rst:7-126]()

## Scaling and Performance

The Analysis Engine is designed to scale horizontally by running multiple VM instances in parallel:

1. Each VM instance is managed by a separate `drakrun@<vm_id>` service
2. The number of instances can be increased with `draksetup scale <num_instances>`
3. Analysis tasks are distributed among available instances
4. Each instance operates independently on its own VM

This allows for flexible scaling based on available hardware resources.

Sources: [docs/usage/scaling.rst:1-41]()

## Troubleshooting

Common issues with the Analysis Engine can be diagnosed using:

- `drak-healthcheck` to verify system status
- `journalctl -e -u drakrun@<vm_id>` to check service logs
- Examining Xen logs at `/var/log/xen/qemu*.log` for VM startup issues

For more detailed troubleshooting information, see [Troubleshooting](#4.3).

Sources: [docs/usage/troubleshooting.rst:1-51]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/usage/getting_started.rst](docs/usage/getting_started.rst)
- [test/requirements.txt](test/requirements.txt)
- [test/vm-runner-client/.gitignore](test/vm-runner-client/.gitignore)
- [test/vm-runner-client/pyproject.toml](test/vm-runner-client/pyproject.toml)

</details>



## Overview

This document provides comprehensive instructions for installing and configuring DRAKVUF Sandbox, an automated black-box malware analysis system built on the DRAKVUF engine. It covers system requirements, installation steps, and basic setup procedures. For detailed configuration options after installation, refer to [Configuration](#3.1), and for managing VM snapshots, see [Snapshot Management](#3.2).

## System Requirements

Before beginning installation, ensure your system meets these requirements:

### Hardware Requirements

- **Processor**: Intel processor with Intel Virtualization Technology (VT-x) and Extended Page Tables (EPT) features
- **System Resources**: At least 2 core CPU and 5 GB RAM

### Software Requirements

- **Host Operating System** (running GRUB as bootloader):
  - Debian 10 Buster
  - Ubuntu 18.04 Bionic
  - Ubuntu 20.04 Focal
- **Guest Operating System**:
  - Windows 7 (x64)
  - Windows 10 build 2004 (x64)

### Virtualization Compatibility

```mermaid
flowchart TD
    subgraph "Virtualization Platform Compatibility"
        V1["Xen"] -->|"Works out of the box"| C1["Compatible"]
        V2["VMware Workstation Player"] -->|"Requires Virtualize EPT option"| C1
        V3["KVM"] -->|"Experimental support"| C1
        V4["AWS/GCP/Azure"] -->|"Lack of exposed CPU features"| N1["Not Compatible"]
        V5["Hyper-V"] --> N1
        V6["VMWare Fusion (Mac)"] --> N1
    end
```

Sources: [README.md:19-41]()

## Installation Process Overview

The installation process consists of three main phases:

```mermaid
flowchart LR
    S1["Step 1: DRAKVUF Engine<br>& Dependencies"] --> S2["Step 2: Redis, MinIO &<br>Configuration"]
    S2 --> S3["Step 3: Windows VM<br>Installation"]
    
    subgraph "draksetup Commands"
        cmd1["draksetup test"]
        cmd2["draksetup init"]
        cmd3["draksetup install"]
        cmd4["draksetup postinstall"]
    end
```

Sources: [docs/usage/getting_started.rst:29-36]()

### Step 1: Installing DRAKVUF Engine and Dependencies

1. Download the latest release assets from the project's GitHub releases page.

2. Install the DRAKVUF bundle:
   ```bash
   apt update
   apt install ./drakvuf-bundle*.deb
   reboot
   ```

3. Install system dependencies:
   ```bash
   apt install tcpdump genisoimage qemu-utils bridge-utils dnsmasq libmagic1
   ```

4. Install DRAKVUF Sandbox Python package (using virtualenv is recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install ./drakvuf_sandbox*.whl
   ```

5. Verify your Xen installation compatibility:
   ```bash
   draksetup test
   ```
   You should see "All tests passed" if everything is configured correctly.

Sources: [docs/usage/getting_started.rst:36-66]()

### Step 2: Redis, MinIO and DRAKVUF Sandbox Configuration

DRAKVUF Sandbox is built on the Karton framework and requires:
- Redis server for messaging
- S3-compatible object storage (MinIO recommended)

1. Install Redis:
   ```bash
   apt install redis-server
   ```

2. Install MinIO with one of these options:
   - **Recommended**: Follow MinIO's official documentation for single-node deployment
   - **Quick setup** (for testing/development only):
     ```bash
     draksetup install-minio
     ```

3. Configure DRAKVUF Sandbox:
   ```bash
   draksetup init
   ```
   You'll be prompted for Redis and MinIO connection details:
   ```
   Provide redis hostname [localhost]:
   Provide redis port [6379]:
   Provide S3 (MinIO) address [localhost:9000]:
   Provide S3 (MinIO) access key [minioadmin]:
   Provide S3 (MinIO) secret key [minioadmin]:
   ```

4. For secure S3 connections (TLS), use:
   ```bash
   draksetup init --s3-secure
   ```

5. Review configuration:
   ```bash
   cat /etc/drakrun/config.ini
   ```

Sources: [docs/usage/getting_started.rst:67-102]()

### Step 3: Windows VM Installation

1. Start Windows installation in a VM:
   ```bash
   draksetup install /path/to/windows.iso
   ```

2. Resource customization options:
   - Set vCPUs: `--vcpus <number>`
   - Set memory: `--memory <num_mbytes>`

   | Windows Version | Minimum vCPUs | Minimum RAM (MB) |
   |-----------------|---------------|------------------|
   | Windows 7 x64   | 1             | 1536             |
   | Windows 10 x64  | 2             | 3072             |

3. Connect to the installation process via VNC:
   ```bash
   vncviewer localhost:5900
   ```

4. Complete Windows installation until you reach the desktop.

5. Optional: Mount additional software installation media:
   ```bash
   draksetup mount /path/to/additional-software.iso
   ```

6. Optional: Generate .NET Framework native image cache (run in administrative command prompt in VM):
   ```
   cd C:\Windows\Microsoft.NET\Framework\v4.0.30319
   ngen.exe executeQueuedItems
   cd C:\Windows\Microsoft.NET\Framework64\v4.0.30319
   ngen.exe executeQueuedItems
   ```

7. Finalize VM setup:
   ```bash
   draksetup postinstall
   ```
   Add `--no-report` if you don't want to send basic usage statistics.

```mermaid
sequenceDiagram
    participant "Host" as Host
    participant "draksetup" as Draksetup
    participant "Windows VM" as VM
    participant "User" as User
    
    Host->>Draksetup: draksetup install /path/to/windows.iso
    Draksetup->>VM: Start VM with Windows installer
    User->>VM: Connect via VNC
    User->>VM: Complete Windows installation
    Note over VM: Windows desktop ready
    User->>Draksetup: draksetup postinstall
    Draksetup->>VM: Configure VM for sandboxing
    Draksetup->>Host: Installation complete
```

Sources: [docs/usage/getting_started.rst:112-172]()

## Testing Your Installation

After completing all installation steps:

1. Access the web interface at http://localhost:6300/
2. Upload a test sample for analysis
3. Default analysis time is 10 minutes

Sources: [docs/usage/getting_started.rst:173-175]()

## Building from Sources

For developers or users who need to build from source:

1. Clone the repository with submodules:
   ```bash
   git clone --recursive git@github.com:CERT-Polska/drakvuf-sandbox.git
   ```

2. Build and install DRAKVUF from sources using the official documentation.

3. Install system dependencies:
   ```bash
   apt install tcpdump genisoimage qemu-utils bridge-utils dnsmasq libmagic1
   ```

4. Install web interface build dependencies:
   ```bash
   apt install nodejs npm
   ```

5. Build and install the Python package:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   cd drakrun
   make
   make install
   ```

6. Follow the standard installation process from Step 2 (Redis, MinIO and configuration).

Sources: [docs/usage/getting_started.rst:175-209]()

## DRAKVUF Sandbox Component Architecture

This diagram shows the key components installed and how they interact:

```mermaid
graph TB
    subgraph "Host System"
        draksetup["draksetup CLI<br>Installation Tool"]
        drakrun["drakrun Service<br>Analysis Manager"]
        drakcore["drakcore Service<br>Web UI & API"]
    end
    
    subgraph "Infrastructure"
        xen["Xen Hypervisor"]
        drakvuf["DRAKVUF Engine"]
        redis["Redis Server<br>Message Queue"]
        minio["MinIO<br>Object Storage"]
    end
    
    subgraph "Guest Environment"
        vm["Windows VM<br>Analysis Target"]
    end
    
    draksetup -->|"manages"| drakrun
    draksetup -->|"manages"| drakcore
    drakrun -->|"uses"| drakvuf
    drakrun -->|"stores data"| minio
    drakrun -->|"communicates via"| redis
    drakcore -->|"reads from"| minio
    drakcore -->|"communicates via"| redis
    drakvuf -->|"introspects"| vm
    xen -->|"runs"| vm
```

Sources: [README.md:6-10](), [docs/usage/getting_started.rst:14-18]()

## Troubleshooting Common Issues

- **Xen compatibility issues**: Ensure your processor supports VT-x/EPT and these features are enabled in BIOS
- **VM fails to start**: Check `/var/log/xen/qemu-dm-*.log` for errors
- **Analysis fails**: Verify network connectivity and Redis/MinIO services are running

## Next Steps

After successful installation:
- Configure additional options - see [Configuration](#3.1)
- Set up VM snapshots - see [Snapshot Management](#3.2)
- Start using the system - see [User Guide](#4)

Sources: [README.md:12-15]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/usage/getting_started.rst](docs/usage/getting_started.rst)
- [drakrun/analyzer/analysis_options.py](drakrun/analyzer/analysis_options.py)
- [drakrun/analyzer/analyzer.py](drakrun/analyzer/analyzer.py)
- [drakrun/data/config.toml](drakrun/data/config.toml)
- [drakrun/lib/config.py](drakrun/lib/config.py)
- [drakrun/lib/paths.py](drakrun/lib/paths.py)
- [requirements.txt](requirements.txt)
- [test/requirements.txt](test/requirements.txt)
- [test/vm-runner-client/.gitignore](test/vm-runner-client/.gitignore)
- [test/vm-runner-client/pyproject.toml](test/vm-runner-client/pyproject.toml)

</details>



## Purpose and Overview

This document explains the configuration system in DRAKVUF Sandbox, detailing how to customize various aspects of the system including Redis connectivity, network settings, and analysis parameters. Proper configuration is essential for effective malware analysis operations.

For information about snapshot management, which is a related but separate topic, see [Snapshot Management](#3.2).

Sources: [docs/usage/getting_started.rst:67-101]()

## Configuration File Structure

DRAKVUF Sandbox uses a TOML configuration file located at `/etc/drakrun/config.toml`. This file is organized into three main sections that control different aspects of the system.

### Configuration File Diagram

```mermaid
graph TD
    ConfigFile["config.toml file"]
    RedisSection["[redis] section"]
    NetworkSection["[network] section"] 
    DrakrunSection["[drakrun] section"]
    
    ConfigFile --> RedisSection
    ConfigFile --> NetworkSection
    ConfigFile --> DrakrunSection
    
    RedisSection --> RedisOpts["- host\n- port\n- username (optional)\n- password (optional)"]
    NetworkSection --> NetworkOpts["- dns_server\n- out_interface\n- net_enable"]
    DrakrunSection --> DrakrunOpts["- default_timeout\n- plugins\n- job_timeout_leeway\n- custom paths\n- extra options"]
```

The default configuration file is created during installation and initialized using the `draksetup init` command.

Sources: [drakrun/data/config.toml:1-13](), [drakrun/lib/paths.py:3-42]()

## Configuration Object Model

In the code, configuration is represented by the `DrakrunConfig` class and its associated section classes defined in `config.py`.

### Configuration Class Diagram

```mermaid
classDiagram
    class DrakrunConfig {
        +RedisConfigSection redis
        +NetworkConfigSection network
        +DrakrunConfigSection drakrun
        +load(filename) DrakrunConfig
    }
    
    class RedisConfigSection {
        +str host
        +int port
        +str username
        +str password
        +make_url() str
    }
    
    class NetworkConfigSection {
        +str dns_server
        +str out_interface
        +bool net_enable
    }
    
    class DrakrunConfigSection {
        +List[str] plugins
        +int default_timeout
        +int job_timeout_leeway
        +Path apimon_hooks_path
        +Path syscall_hooks_path
        +Dict extra_drakvuf_args
        +List extra_output_subdirs
    }
    
    DrakrunConfig --> RedisConfigSection : contains
    DrakrunConfig --> NetworkConfigSection : contains
    DrakrunConfig --> DrakrunConfigSection : contains
```

The configuration is loaded using the `load_config()` function which reads the TOML file and returns a `DrakrunConfig` object with the parsed configuration.

Sources: [drakrun/lib/config.py:1-60]()

## Configuration Sections

### Redis Configuration

The Redis section configures the connection to the Redis server, which is used for task queuing and inter-component communication within the Karton framework that DRAKVUF Sandbox is built on.

| Option | Description | Default | Type |
|--------|-------------|---------|------|
| `host` | Redis server hostname | localhost | String |
| `port` | Redis server port | 6379 | Integer |
| `username` | Redis authentication username | None | String (optional) |
| `password` | Redis authentication password | None | String (optional) |

Example configuration:
```toml
[redis]
host = "redis.local"
port = 6380
username = "drakrun"
password = "password123"
```

Sources: [drakrun/lib/config.py:13-23](), [drakrun/data/config.toml:1-3]()

### Network Configuration

The network section controls network access for analyzed samples and network interface settings.

| Option | Description | Default | Type |
|--------|-------------|---------|------|
| `dns_server` | DNS server for VM | use-gateway-address | String |
| `out_interface` | Network interface for outgoing traffic | default | String |
| `net_enable` | Enable Internet access for samples | false | Boolean |

Special values:
- `dns_server`: Set to `use-gateway-address` to use the gateway as DNS server
- `out_interface`: Set to `default` to use the system's default interface

Example configuration:
```toml
[network]
dns_server = "8.8.8.8"
out_interface = "eth0"
net_enable = true
```

Sources: [drakrun/lib/config.py:26-30](), [drakrun/data/config.toml:5-8]()

### Drakrun Configuration

The drakrun section configures the behavior of the DRAKVUF analysis engine.

| Option | Description | Default | Type |
|--------|-------------|---------|------|
| `default_timeout` | Default analysis timeout in seconds | 300 | Integer |
| `plugins` | List of DRAKVUF plugins to enable | List of analysis plugins | List of strings |
| `job_timeout_leeway` | Extra time for the entire analysis process | 300 | Integer |
| `apimon_hooks_path` | Custom path to API hooks definition file | None | Path (optional) |
| `syscall_hooks_path` | Custom path to syscall hooks definition file | None | Path (optional) |
| `extra_drakvuf_args` | Additional arguments for DRAKVUF | None | Dictionary |
| `extra_output_subdirs` | Additional output directories to create | None | List of strings |

Default plugins include:
- `apimon`: Monitors API calls made by processes
- `clipboardmon`: Monitors clipboard operations
- `exmon`: Monitors exception events
- `filetracer`: Tracks file operations
- `memdump`: Creates memory dumps
- `procmon`: Monitors process creation/termination
- `regmon`: Monitors registry operations
- `socketmon`: Tracks network socket operations
- `tlsmon`: Monitors TLS/SSL communications

Example configuration:
```toml
[drakrun]
default_timeout = 600
plugins = ["apimon", "procmon", "filetracer", "regmon"]
job_timeout_leeway = 120
apimon_hooks_path = "/path/to/custom/hooks.txt"
extra_drakvuf_args = { "--option1" = "value1", "--flag-option" = true }
extra_output_subdirs = ["custom_logs", "extracted_files"]
```

Sources: [drakrun/lib/config.py:32-43](), [drakrun/data/config.toml:10-12]()

## Configuration Management

### Initializing Configuration

The configuration is typically initialized during setup using the `draksetup init` command:

```console
$ draksetup init
```

This command:
1. Creates the configuration directory if it doesn't exist
2. Copies the default configuration template
3. Prompts for Redis and MinIO connection details

For secure S3 (MinIO) connections, use:

```console
$ draksetup init --s3-secure
```

To configure Drakvuf Sandbox to work with existing Karton configuration:

```console
$ draksetup init --only web --only drakrun
```

After initialization, you can review and manually edit the configuration file:

```console
$ cat /etc/drakrun/config.toml
```

Sources: [docs/usage/getting_started.rst:67-101]()

## Configuration Flow in Analysis

The following diagram illustrates how configuration values flow through the analysis process:

### Analysis Configuration Flow Diagram

```mermaid
sequenceDiagram
    participant ConfigFile as "config.toml"
    participant LoadConfig as "load_config()"
    participant Config as "DrakrunConfig"
    participant AnalysisOpts as "AnalysisOptions"
    participant Analyzer as "analyze_file()"
    participant DRAKVUF as "DRAKVUF Engine"
    
    ConfigFile->>LoadConfig: Read file
    LoadConfig->>Config: Parse TOML into structured data
    Config->>AnalysisOpts: Initialize with defaults
    Note over AnalysisOpts: Override with per-analysis options
    AnalysisOpts->>Analyzer: Configure analysis
    Analyzer->>DRAKVUF: Prepare and pass arguments
```

1. The configuration file is loaded into a `DrakrunConfig` object by the `load_config()` function
2. The `AnalysisOptions` class uses the configuration for default values
3. Per-analysis options can override the defaults 
4. The analyzer uses these options to configure the DRAKVUF engine

Sources: [drakrun/analyzer/analysis_options.py:1-61](), [drakrun/analyzer/analyzer.py:61-103]()

## Advanced Configuration Options

### Custom API Hooks

For the `apimon` plugin which monitors API function calls, you can customize the monitored functions:

1. Create a custom hooks file listing the functions to monitor
2. Set `apimon_hooks_path` in the configuration to the path of your custom file

If not specified, the system looks for hooks in the following locations (in order):
1. `/etc/drakrun/hooks.txt` (if it exists)
2. The default hooks file in the package data directory

Sources: [drakrun/analyzer/analyzer.py:85-92]()

### Custom Syscall Hooks

Similarly, you can customize the syscalls monitored by the `syscalls` plugin:

1. Create a custom syscall hooks file
2. Set `syscall_hooks_path` in the configuration to the path of your file

The same location lookup logic applies as with API hooks.

Sources: [drakrun/analyzer/analyzer.py:93-100]()

### Extra DRAKVUF Arguments

You can pass additional arguments directly to the DRAKVUF engine using the `extra_drakvuf_args` option:

```toml
[drakrun]
# ... other options ...
extra_drakvuf_args = { "--option1" = "value1", "--flag-option" = true }
```

These arguments are processed by the `prepare_drakvuf_args()` function and converted to command-line arguments for the DRAKVUF process.

Sources: [drakrun/analyzer/analyzer.py:101-103](), [drakrun/analyzer/analyzer.py:61-73]()

### Extra Output Subdirectories

To create additional directories in the analysis output directory:

```toml
[drakrun]
# ... other options ...
extra_output_subdirs = ["custom_logs", "extracted_files"]
```

These directories are created by the `prepare_output_dir()` function during analysis initialization.

Sources: [drakrun/analyzer/analyzer.py:47-58]()

## Configuration and Analysis Parameters

The following diagram shows how configuration settings influence the analysis process and its components:

### Configuration Impact Diagram

```mermaid
graph TD
    Config["config.toml"]
    RedisConfig["Redis Configuration"]
    NetworkConfig["Network Configuration"]
    DrakrunConfig["Drakrun Configuration"]
    
    Config --> RedisConfig
    Config --> NetworkConfig
    Config --> DrakrunConfig
    
    RedisConfig --> TaskQueue["Karton Task Queue"]
    NetworkConfig --> VMNetwork["VM Network Setup"]
    NetworkConfig --> InternetAccess["Sample Internet Access"]
    
    DrakrunConfig --> PluginSelection["Enabled Plugins"]
    DrakrunConfig --> AnalysisTimeout["Analysis Duration"]
    DrakrunConfig --> CustomHooks["Custom API/Syscall Hooks"]
    DrakrunConfig --> DrakvufArgs["DRAKVUF Command Args"]
    
    PluginSelection --> AnalysisCoverage["Analysis Coverage"]
    AnalysisTimeout --> ResourceUsage["Resource Usage"]
    CustomHooks --> DataCollection["Data Collection Focus"]
    
    subgraph "Analysis Process"
        VMNetwork
        InternetAccess
        PluginSelection
        AnalysisTimeout
        CustomHooks
        DrakvufArgs
    end
    
    subgraph "Analysis Results"
        AnalysisCoverage
        ResourceUsage
        DataCollection
    end
```

The configuration directly affects:
1. How the VM's network is set up (isolated or internet-connected)
2. What behaviors are monitored (through plugin selection)
3. How long analysis runs (through timeout settings)
4. What specific API calls and syscalls are monitored
5. Additional DRAKVUF functionality through extra arguments

Sources: [drakrun/analyzer/analyzer.py:118-218]()

## Conclusion

Proper configuration of DRAKVUF Sandbox is crucial for effective malware analysis. The TOML-based configuration system provides flexibility while maintaining reasonable defaults. By understanding and customizing the configuration, users can tailor the analysis environment to their specific needs and integrate DRAKVUF Sandbox with other components of their malware analysis infrastructure.

---

# Page: Snapshot Management

# Snapshot Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/understanding_sandbox.rst](docs/understanding_sandbox.rst)
- [docs/usage/getting_started.rst](docs/usage/getting_started.rst)
- [docs/usage/managing_snapshots.rst](docs/usage/managing_snapshots.rst)
- [docs/usage/optional_features.rst](docs/usage/optional_features.rst)
- [docs/usage/scaling.rst](docs/usage/scaling.rst)
- [docs/usage/troubleshooting.rst](docs/usage/troubleshooting.rst)
- [test/requirements.txt](test/requirements.txt)
- [test/vm-runner-client/.gitignore](test/vm-runner-client/.gitignore)
- [test/vm-runner-client/pyproject.toml](test/vm-runner-client/pyproject.toml)

</details>



## Overview

This document describes the snapshot management system in DRAKVUF Sandbox, which is responsible for creating, modifying, exporting, and importing virtual machine snapshots used for malware analysis. Snapshot management is a critical component as it ensures that each analysis starts from a clean, consistent virtual machine state. For information about the general installation process, see [Installation and Setup](#3), and for more information about scaling multiple VM instances, see [Scaling](#3.1).

Sources: [docs/usage/managing_snapshots.rst:1-4]()

## Snapshot Architecture

The DRAKVUF Sandbox uses a template-based approach for virtual machine management. A base snapshot (vm-0) serves as the master template from which analysis instances are cloned. This architecture allows for consistent analysis environments while enabling parallel processing with multiple VMs.

### Snapshot System Design

```mermaid
flowchart TD
    subgraph "Snapshot Management System"
        Base["Base VM (vm-0)"]
        VM1["Analysis VM (vm-1)"]
        VM2["Analysis VM (vm-2)"]
        VMn["Analysis VM (vm-n)"]
        
        Tools["Management Tools"]
        Storage["Storage Backend"]
        
        Base -->|"clone"| VM1
        Base -->|"clone"| VM2
        Base -->|"clone"| VMn
        
        Tools -->|"modify"| Base
        Tools -->|"import/export"| Base
        Storage -.->|"stores"| Base
        Storage -.->|"stores"| VM1
        Storage -.->|"stores"| VM2
        Storage -.->|"stores"| VMn
    end
```

The snapshot management system consists of three main components:
1. **Base VM (vm-0)** - The template snapshot that serves as the foundation for all analysis instances
2. **Analysis VMs (vm-1 to vm-n)** - Clones of the base VM used for actual malware execution
3. **Management Tools** - Command-line utilities for creating, modifying, and transferring snapshots

Sources: [docs/usage/managing_snapshots.rst](), [docs/usage/scaling.rst:1-40]()

### Storage Backends

DRAKVUF Sandbox supports multiple storage backends for VM snapshots:

| Backend | Description | Configuration |
|---------|-------------|---------------|
| QCOW2 (default) | Default file-based storage using QEMU's QCOW2 format | No additional configuration needed |
| ZFS | Optional storage backend using ZFS datasets for improved performance | Requires ZFS setup and `--storage-backend zfs --zfs-tank-name` parameters |

Sources: [docs/usage/getting_started.rst:136-137](), [docs/usage/optional_features.rst:10-36]()

## Snapshot Types

DRAKVUF Sandbox supports two types of snapshots for different use cases:

```mermaid
classDiagram
    class "Snapshot" {
        VM Configuration
        Disk Image
    }
    
    class "Minimal Snapshot" {
        VM Configuration
        Disk Image
        +More portable
        +Hardware independent
        -Requires additional setup
    }
    
    class "Full Snapshot" {
        VM Configuration
        Disk Image
        Memory Dumps
        Runtime Information
        +Ready to use
        -Hardware dependent
    }
    
    Snapshot <|-- "Minimal Snapshot"
    Snapshot <|-- "Full Snapshot"
```

### Minimal Snapshots

Minimal snapshots contain only the essential components of a virtual machine:
- VM configuration
- HDD image

**Advantages:**
- More portable across different hardware
- More stable as the OS adapts to the target hardware upon boot

**Limitations:**
- Requires additional setup after import (booting to desktop and running `draksetup postinstall`)
- May trigger filesystem checks on first boot

Sources: [docs/usage/managing_snapshots.rst:79-94]()

### Full Snapshots

Full snapshots contain all data required by `drakrun` to work immediately:
- VM configuration
- Disk images
- Compressed memory dumps
- Runtime information

**Advantages:**
- Ready for immediate use after import
- No additional setup required

**Limitations:**
- Tightly coupled with the hardware they were generated on
- May cause crashes or failures when imported on incompatible hardware

Sources: [docs/usage/managing_snapshots.rst:96-110]()

## Snapshot Management Commands

DRAKVUF Sandbox provides a set of command-line tools for managing snapshots. The primary utility is `draksetup`, which offers various subcommands for different snapshot operations.

```mermaid
flowchart LR
    draksetup["draksetup CLI"]
    
    subgraph "Core Operations"
        install["install\n(Create Base VM)"]
        postinstall["postinstall\n(Finalize VM)"]
        scale["scale\n(Create VM Instances)"]
    end
    
    subgraph "Snapshot Operations"
        modify["modify-vm0\n(Edit Snapshot)"]
        export["export\n(Share Snapshot)"]
        import["import\n(Retrieve Snapshot)"]
    end
    
    draksetup -->|"create VM"| install
    draksetup -->|"finalize VM"| postinstall
    draksetup -->|"set up instances"| scale
    
    draksetup -->|"edit snapshot"| modify
    draksetup -->|"share snapshot"| export
    draksetup -->|"retrieve snapshot"| import
    
    modify -->|"begin"| modifyBegin["Start VM for editing"]
    modify -->|"commit"| modifyCommit["Save changes"]
    modify -->|"rollback"| modifyRollback["Discard changes"]
```

### Base VM Setup

These commands are used during initial setup:

| Command | Purpose | Example |
|---------|---------|---------|
| `draksetup install` | Create a new base VM from Windows ISO | `draksetup install /path/to/windows.iso` |
| `draksetup postinstall` | Finalize VM setup after Windows installation | `draksetup postinstall` |

Sources: [docs/usage/getting_started.rst:118-169]()

### Snapshot Modification

The `modify-vm0` subcommand allows for safely modifying the base VM snapshot:

| Command | Purpose |
|---------|---------|
| `draksetup modify-vm0 begin` | Start the base VM for modifications |
| `draksetup modify-vm0 commit` | Save modifications to the snapshot |
| `draksetup modify-vm0 rollback` | Discard modifications |

Sources: [docs/usage/managing_snapshots.rst:10-28]()

### Interactive Snapshot Editing

For more advanced snapshot modifications, the `drakplayground` tool provides an interactive Python shell:

```
drakplayground 0
```

This starts the base VM with an interactive shell that allows for:
- Running the VM with internet access
- Copying files from the host to the VM using the `copy()` function
- Making modifications through VNC

Sources: [docs/usage/managing_snapshots.rst:29-67]()

### Snapshot Import/Export

For sharing snapshots between machines:

| Command | Purpose | Note |
|---------|---------|------|
| `draksetup export` | Export snapshot for sharing | Can export minimal or full snapshots |
| `draksetup import` | Import snapshot from another system | Full snapshots should only be imported on compatible hardware |

Sources: [docs/usage/managing_snapshots.rst:68-110]()

## VM Scaling

DRAKVUF Sandbox supports running multiple VM instances in parallel for increased analysis throughput. Each instance (`drakrun@<instance_number>`) can process one sample at a time.

```mermaid
flowchart LR
    subgraph "Parallel Analysis System"
        base["Base VM (vm-0)"]
        
        subgraph "Analysis Instances"
            vm1["drakrun@1"]
            vm2["drakrun@2"]
            vm3["drakrun@3"]
            vmn["drakrun@n"]
        end
        
        base -.->|"clone"| vm1
        base -.->|"clone"| vm2
        base -.->|"clone"| vm3
        base -.->|"clone"| vmn
        
        sample1["Sample 1"] -->|"analyze"| vm1
        sample2["Sample 2"] -->|"analyze"| vm2
        sample3["Sample 3"] -->|"analyze"| vm3
        samplen["Sample n"] -->|"analyze"| vmn
    end
```

To configure multiple VM instances:

```
draksetup scale <num_instances>
```

This command will create and configure the specified number of VM instances, each as a separate service (`drakrun@1`, `drakrun@2`, etc.).

Sources: [docs/usage/scaling.rst:1-40]()

## Best Practices and Troubleshooting

### Snapshot Safety Guidelines

1. Always use `draksetup modify-vm0 commit` or `rollback` after modifications to maintain consistency
2. When sharing snapshots, prefer minimal snapshots for better portability
3. Ensure sufficient system resources (memory, disk space) before creating multiple VM instances

### Common Issues

| Issue | Solution |
|-------|----------|
| VM fails to start after snapshot modification | Ensure you've properly committed or rolled back changes |
| "device model did not start" error | Check `/var/log/xen/qemu*.log` for detailed errors |
| Memory allocation errors | Adjust Dom0 memory in `/etc/default/grub.d/xen.cfg` or DomU memory in `/etc/drakrun/scripts/cfg.template` |

Sources: [docs/usage/troubleshooting.rst:23-51]()

## Related Features

### ZFS Storage Backend

For improved performance and snapshot capabilities, DRAKVUF Sandbox supports using ZFS as a storage backend:

1. Install ZFS on your system
2. Create a ZFS pool: `zpool create tank <partition_name>`
3. Create a dataset: `zfs create tank/vms`
4. Use `--storage-backend zfs --zfs-tank-name tank/vms` with `draksetup install`

Sources: [docs/usage/optional_features.rst:10-36]()

### MS Office Support

To add Microsoft Office support to your VM snapshot:

1. Install MS Office in the VM before creating the snapshot (or use `modify-vm0`)
2. Apply registry modifications to disable security features that would block malware execution
3. Commit changes to the snapshot

Sources: [docs/usage/optional_features.rst:85-111]()

## Conclusion

Proper snapshot management is critical to maintaining a clean, consistent analysis environment in DRAKVUF Sandbox. By understanding the snapshot system architecture and utilizing the provided tools, you can effectively create, modify, and share VM snapshots for malware analysis.

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [docs/regression_testing.rst](docs/regression_testing.rst)
- [docs/sandbox_development.rst](docs/sandbox_development.rst)
- [docs/usage/integration.rst](docs/usage/integration.rst)
- [docs/usage/upgrading.rst](docs/usage/upgrading.rst)
- [drakrun/analyzer/postprocessing/indexer.py](drakrun/analyzer/postprocessing/indexer.py)
- [drakrun/analyzer/postprocessing/plugins/__init__.py](drakrun/analyzer/postprocessing/plugins/__init__.py)
- [drakrun/analyzer/postprocessing/plugins/build_process_tree.py](drakrun/analyzer/postprocessing/plugins/build_process_tree.py)
- [drakrun/analyzer/postprocessing/plugins/index_logs.py](drakrun/analyzer/postprocessing/plugins/index_logs.py)
- [drakrun/analyzer/postprocessing/process_tree.py](drakrun/analyzer/postprocessing/process_tree.py)
- [drakrun/web/analysis.py](drakrun/web/analysis.py)
- [drakrun/web/app.py](drakrun/web/app.py)

</details>



This guide provides instructions for using DRAKVUF Sandbox as an end user to analyze malware samples. It covers how to submit samples, interpret the results, and use both the web interface and API. For installation and setup instructions, see [Installation and Setup](#3), and for details on configuring the system, refer to [Configuration](#3.1).

## Submitting Samples

DRAKVUF Sandbox provides two primary methods for submitting samples for analysis: via the web interface or through the REST API.

### Using the Web Interface

The web interface provides a straightforward way to submit samples for analysis:

1. Open your browser and navigate to the DRAKVUF Sandbox web interface.
2. Click on the "Upload Sample" button.
3. Select the file you want to analyze from your local system.
4. Optionally, you can provide:
   - A specific filename to use during analysis
   - A custom timeout value (in seconds)
   - A start command to execute the sample
   - Specific DRAKVUF plugins to enable
5. Click "Submit" to start the analysis.

```mermaid
sequenceDiagram
    participant "User" as user
    participant "Web UI" as web
    participant "API Server" as api
    participant "Analysis Worker" as worker
    
    user ->> web: Upload file
    web ->> api: POST /upload
    api ->> worker: Enqueue analysis task
    api -->> web: Return task_uid
    web -->> user: Display analysis status
    
    Note over worker: Analysis running
    
    user ->> web: Check analysis status
    web ->> api: GET /status/task_uid
    api -->> web: Return analysis status
    web -->> user: Display updated status
    
    Note over worker: Analysis complete
    
    user ->> web: View analysis results
    web ->> api: Multiple requests for data
    api -->> web: Return analysis artifacts
    web -->> user: Display analysis results
```

Sources: [drakrun/web/app.py:52-107](), [docs/index.rst:5-9]()

### Using the REST API

For automated submission or integration with other tools, you can use the REST API directly:

```
POST /upload
```

The endpoint accepts a multipart form with the following parameters:
- `file`: The sample file to analyze (required)
- `timeout`: Maximum analysis time in seconds (optional)
- `file_name`: Filename to use during analysis (optional)
- `start_command`: Command to execute the sample (optional)
- `plugins`: JSON array of DRAKVUF plugins to enable (optional)

The API returns a JSON object with the task identifier that can be used to track the analysis:

```json
{
  "task_uid": "f6b3ab0e-ceb6-4bde-8567-5e4e69c7f9c9"
}
```

Sources: [drakrun/web/app.py:52-107]()

## Tracking Analysis Progress

After submitting a sample, you can track its progress using the task identifier.

### Via Web Interface

The web interface automatically tracks the progress of your submissions. You can:

1. View the list of all submitted analyses
2. See the current status of each analysis (queued, running, completed, or failed)
3. Access detailed results once the analysis is completed

### Via REST API

To check the status of an analysis programmatically:

```
GET /status/<task_uid>
```

The response includes:
- Analysis status (queued, started, finished, failed)
- File information
- Analysis options
- Timestamps for when the analysis started and finished

Example response:

```json
{
  "id": "f6b3ab0e-ceb6-4bde-8567-5e4e69c7f9c9",
  "status": "finished",
  "substatus": null,
  "file": {
    "name": "suspicious_file.exe",
    "type": "PE32 executable for MS Windows",
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  "options": {
    "timeout": 300
  },
  "vm_id": 1,
  "time_started": "2023-08-01T12:34:56.789123",
  "time_finished": "2023-08-01T12:39:56.789123"
}
```

Sources: [drakrun/web/app.py:133-141]()

## Retrieving Analysis Results

DRAKVUF Sandbox provides rich analysis results that include behavioral data, logs, memory dumps, and more.

### Analysis Results Overview

```mermaid
graph TD
    subgraph "Analysis Results"
        metad["Metadata"]
        logs["Logs"]
        process["Process Tree"]
        dumps["Memory Dumps"]
        pcap["Network Traffic"]
        graph["Process Graph"]
    end
    
    analysis["Analysis ID"] --> metad
    analysis --> logs
    analysis --> process
    analysis --> dumps
    analysis --> pcap
    analysis --> graph
    
    subgraph "Log Types"
        procmon["Process Monitor"]
        filetracer["File Operations"]
        syscall["System Calls"]
        regmon["Registry Operations"]
        apimon["API Calls"]
        tlsmon["TLS Communications"]
    end
    
    logs --> procmon
    logs --> filetracer
    logs --> syscall
    logs --> regmon
    logs --> apimon
    logs --> tlsmon
```

Sources: [drakrun/web/analysis.py:1-73](), [drakrun/analyzer/postprocessing/plugins/__init__.py:1-41]()

### Via Web Interface

The web interface presents analysis results in an organized manner:

1. **Metadata** - Basic information about the sample and analysis
2. **Process Tree** - Hierarchical view of processes created during analysis
3. **Logs** - Detailed logs from different DRAKVUF plugins
4. **Network Traffic** - PCAP files and TLS session keys
5. **Memory Dumps** - Extracted memory dumps
6. **Behavioral Graph** - Visual representation of process relationships

### Via REST API

#### Metadata

```
GET /metadata/<task_uid>
```

Returns basic information about the analysis, including sample properties and timestamps.

#### Process Tree

```
GET /processed/<task_uid>/process_tree
```

Returns the process hierarchy observed during analysis.

#### Logs

```
GET /logs/<task_uid>/<log_type>
```

Returns logs from a specific DRAKVUF plugin. Available log types include:
- `procmon` - Process monitoring
- `filetracer` - File operations
- `regmon` - Registry operations
- `apimon` - API calls
- `tlsmon` - TLS communications

For filtered logs based on process ID or other criteria:

```
GET /logs/<task_uid>/<log_type>/process/<seqid>?filter=<value>
```

#### Memory Dumps

```
GET /dumps/<task_uid>
```

Returns a ZIP archive containing memory dumps from the analysis.

#### Network Traffic

```
GET /pcap_dump/<task_uid>
```

Returns a ZIP archive containing the PCAP file and TLS session keys for Wireshark analysis.

#### Process Graph

```
GET /graph/<task_uid>
```

Returns a DOT graph file representing process relationships.

Sources: [drakrun/web/app.py:144-237](), [drakrun/web/analysis.py:13-66]()

## Understanding Analysis Results

### Process Tree

The process tree provides a hierarchical view of all processes created during the analysis. It includes:

- Sequential ID (used for correlation in logs)
- Process ID (PID)
- Process name
- Command line arguments
- Parent-child relationships
- Timestamps for creation and termination

Example structure:

```json
[
  {
    "seqid": 0,
    "pid": 4,
    "procname": "System",
    "args": [],
    "ts_from": 0.0,
    "ts_to": null,
    "evtid_from": 0,
    "evtid_to": null,
    "children": [
      {
        "seqid": 1,
        "pid": 324,
        "procname": "C:\\Windows\\System32\\svchost.exe",
        "args": ["svchost.exe", "-k", "LocalService"],
        "ts_from": 1598123456.789,
        "ts_to": null,
        "evtid_from": 123,
        "evtid_to": null,
        "children": []
      }
    ]
  }
]
```

Sources: [drakrun/analyzer/postprocessing/process_tree.py:1-237](), [drakrun/analyzer/postprocessing/plugins/build_process_tree.py:1-18]()

### Logs

DRAKVUF logs provide detailed information about the sample's behavior. Each plugin focuses on a specific aspect:

- **procmon** - Process creation and termination
- **filetracer** - File system operations
- **regmon** - Registry operations
- **apimon** - Windows API calls
- **syscall** - System calls
- **tlsmon** - TLS communications

The logs are indexed to allow efficient filtering based on process ID or specific operations. The indexing system maps log entries to the corresponding processes in the process tree.

Sources: [drakrun/analyzer/postprocessing/indexer.py:1-95](), [drakrun/analyzer/postprocessing/plugins/index_logs.py:1-32]()

### Network Traffic

Network traffic captured during analysis is provided in two forms:

1. **PCAP File** - Standard packet capture file that can be opened with Wireshark or similar tools
2. **TLS Session Keys** - If TLS communications were detected, session keys are provided to allow decryption in Wireshark

Sources: [drakrun/web/app.py:187-204]()

### Memory Dumps

Memory dumps represent the extracted memory of processes during analysis. These can be useful for:

- Extracting unpacked malware
- Identifying encrypted payloads
- Finding configuration data
- Performing further static analysis

Sources: [drakrun/web/app.py:207-213]()

### Behavioral Graph

The behavioral graph (in DOT format) provides a visual representation of the relationships between processes, files, registry keys, and network connections observed during analysis. This can be visualized using tools like Graphviz.

Sources: [drakrun/web/app.py:222-228]()

## Advanced Usage

### Filtering Logs by Process

To focus on specific processes in the logs, you can use the process filtering capability:

```
GET /logs/<task_uid>/<log_type>/process/<seqid>?filter=<method>
```

Where:
- `<seqid>` is the sequential ID of the process from the process tree
- `<method>` is the specific operation type to filter by (e.g., "NtCreateFile", "NtWriteFile")

Multiple filters can be applied by including the filter parameter multiple times:

```
GET /logs/<task_uid>/<log_type>/process/<seqid>?filter=NtCreateFile&filter=NtWriteFile
```

Sources: [drakrun/web/app.py:162-184]()

### Integration with Other Tools

DRAKVUF Sandbox can be integrated with other security tools and workflows. For details on integrating with the Karton analysis pipeline or building custom integrations, see [Karton Integration](#4.3).

Sources: [docs/usage/integration.rst:1-82]()

## API Reference Overview

```mermaid
graph LR
    subgraph "Sample Submission"
        upload["/upload"]
    end
    
    subgraph "Analysis Management"
        list["/list"]
        status["/status/{task_uid}"]
    end
    
    subgraph "Results Retrieval"
        metadata["/metadata/{task_uid}"]
        processed["/processed/{task_uid}/{which}"]
        logs["/logs/{task_uid}/{log_type}"]
        process_logs["/logs/{task_uid}/{log_type}/process/{seqid}"]
        pcap["/pcap_dump/{task_uid}"]
        dumps["/dumps/{task_uid}"]
        graph["/graph/{task_uid}"]
    end
    
    user["User/System"] --> upload
    user --> list
    user --> status
    user --> metadata
    user --> processed
    user --> logs
    user --> process_logs
    user --> pcap
    user --> dumps
    user --> graph
```

For a complete API reference, including request parameters, response formats, and example usage, see [API Reference](#4.2).

Sources: [drakrun/web/app.py:1-248]()

## Troubleshooting

### Common Issues

1. **Analysis Status Stuck at "Running"**
   - This could indicate that the analysis VM has crashed or is unresponsive
   - Check system logs for errors
   - Restart the drakrun service if necessary

2. **Missing Results**
   - Some results may not be present if the corresponding plugin was not enabled
   - Verify that the required plugins were enabled during submission

3. **Empty or Incomplete Logs**
   - Some malware may employ anti-analysis techniques
   - Try adjusting the timeout or enabling additional plugins

For more detailed troubleshooting information, see [Troubleshooting](#3).

Sources: [docs/usage/troubleshooting.rst]() (referenced in [docs/index.rst:19]())

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [drakrun/analyzer/postprocessing/indexer.py](drakrun/analyzer/postprocessing/indexer.py)
- [drakrun/analyzer/postprocessing/plugins/__init__.py](drakrun/analyzer/postprocessing/plugins/__init__.py)
- [drakrun/analyzer/postprocessing/plugins/build_process_tree.py](drakrun/analyzer/postprocessing/plugins/build_process_tree.py)
- [drakrun/analyzer/postprocessing/plugins/index_logs.py](drakrun/analyzer/postprocessing/plugins/index_logs.py)
- [drakrun/analyzer/postprocessing/process_tree.py](drakrun/analyzer/postprocessing/process_tree.py)
- [drakrun/web/analysis.py](drakrun/web/analysis.py)
- [drakrun/web/app.py](drakrun/web/app.py)

</details>



This document explains how to use DRAKVUF Sandbox's web interface for submitting malware samples for analysis and viewing analysis results. The web interface serves as the primary user-facing component of the system, providing an intuitive way to interact with the analysis engine.

## Overview

The DRAKVUF Sandbox web interface is a browser-based application that allows analysts to:

1. Upload suspicious files for automated analysis
2. Monitor the status of ongoing analyses
3. View detailed analysis results including behavioral logs, network activity, and process graphs
4. Download artifacts from the analysis such as memory dumps and network captures

Sources: [README.md:6-10]()

## Architecture

The web interface consists of a Flask-based backend that serves both the API endpoints and the frontend static files. The frontend is a Single Page Application (SPA) that communicates with the backend API.

### Web Interface Component Diagram

```mermaid
flowchart TD
    subgraph "User Interface"
        User["Analyst User"]
        Browser["Web Browser"]
    end
    
    subgraph "Web Server (Flask)"
        StaticAssets["Static Frontend Files"]
        API["REST API Endpoints"]
        RQDashboard["RQ Dashboard"]
    end
    
    subgraph "Backend Services"
        RedisQueue["Redis Job Queue"]
        AnalysisStorage["Analysis Storage"]
    end
    
    User --> Browser
    Browser --> StaticAssets
    Browser --> API
    API --> RedisQueue
    API --> AnalysisStorage
    RQDashboard --> RedisQueue
```

Sources: [drakrun/web/app.py:10-35]()

### API Endpoints

The web interface exposes the following main API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/upload` | POST | Submit sample for analysis |
| `/list` | GET | List recent analyses |
| `/status/<task_uid>` | GET | Get status of specific analysis |
| `/processed/<task_uid>/<which>` | GET | Get processed analysis data |
| `/logs/<task_uid>/<log_type>` | GET | Get analysis logs |
| `/logs/<task_uid>/<log_type>/process/<seqid>` | GET | Get process-specific logs |
| `/pcap_dump/<task_uid>` | GET | Download network capture data |
| `/dumps/<task_uid>` | GET | Download memory dumps |
| `/graph/<task_uid>` | GET | Get process graph |
| `/metadata/<task_uid>` | GET | Get analysis metadata |

Sources: [drakrun/web/app.py:52-237]()

## Sample Analysis Workflow

The following diagram illustrates the typical workflow when submitting a sample through the web interface:

```mermaid
sequenceDiagram
    participant Analyst as "Analyst"
    participant WebUI as "Web Interface"
    participant API as "Flask API"
    participant Redis as "Redis Queue"
    participant Worker as "Drakrun Worker"
    participant Storage as "Analysis Storage"
    
    Analyst->>WebUI: Upload sample
    WebUI->>API: POST /upload
    API->>Storage: Store sample
    API->>Redis: Enqueue analysis job
    API->>Analyst: Return job_id
    
    note over Redis,Worker: Asynchronous processing
    Redis->>Worker: Process analysis task
    Worker->>Storage: Save analysis results
    
    Analyst->>WebUI: Check analysis status
    WebUI->>API: GET /status/{job_id}
    API->>Redis: Check job status
    API->>Analyst: Return status information
    
    Analyst->>WebUI: View analysis results
    WebUI->>API: GET /processed/{job_id}/{result_type}
    API->>Storage: Retrieve results
    API->>Analyst: Return analysis data
```

Sources: [drakrun/web/app.py:52-142](), [drakrun/web/analysis.py:13-66]()

## Uploading Samples

To upload a sample for analysis:

1. Navigate to the web interface home page
2. Click on the upload button or drag and drop a file into the designated area
3. Optionally configure analysis parameters:
   - Timeout duration (defaults to the system's default timeout)
   - Custom filename (defaults to the uploaded file's name)
   - Custom start command (optional)
   - Plugin configuration (optional)
4. Submit the sample for analysis
5. The system returns a unique task identifier (task_uid) that can be used to track the analysis

The upload endpoint handles the sample submission process, storing the file, calculating its SHA-256 hash, and enqueuing the analysis task.

Sources: [drakrun/web/app.py:52-107]()

## Viewing Analysis Results

### Analysis Status

The analysis status page displays information about the current state of the analysis, including:

- Analysis ID
- Status (queued, started, finished, failed)
- Substatus (more detailed status information)
- File information (name, type, hash)
- Analysis options used
- Start and end times

Sources: [drakrun/web/app.py:110-141]()

### Analysis Data Structure

```mermaid
flowchart TD
    subgraph "Analysis Directory Structure"
        Root["Analysis Directory (task_uid)"]
        Sample["sample (original file)"]
        Metadata["metadata.json"]
        ProcessTree["process_tree.json"]
        GraphDot["graph.dot"]
        
        subgraph "Log Files"
            DrakmonLog["drakmon.log"]
            ProcmonLog["procmon.log"]
            TlsmonLog["tlsmon.log"]
            OtherLogs["other plugin logs"]
        end
        
        subgraph "Processed Data"
            ProcessedJSON["processed results (JSON)"]
        end
        
        subgraph "Artifacts"
            PcapDump["dump.pcap"]
            WiresharkKeys["wireshark_key_file.txt"]
            MemoryDumps["dumps.zip"]
        end
        
        subgraph "Index"
            LogIndices["log index files"]
        end
    end
    
    Root --> Sample
    Root --> Metadata
    Root --> ProcessTree
    Root --> GraphDot
    Root --> LogFiles
    Root --> ProcessedData
    Root --> Artifacts
    Root --> Index
```

Sources: [drakrun/web/analysis.py:13-66](), [drakrun/analyzer/postprocessing/plugins/__init__.py:11-41]()

### Logs and Process Information

The web interface provides access to various log files generated during the analysis:

1. Process monitoring logs (`procmon.log`)
2. File system activity logs
3. Registry activity logs
4. Network communication logs
5. API call logs
6. And other specialized logs depending on enabled plugins

These logs can be filtered by process using the process tree view. The system also provides an indexing mechanism to efficiently access specific parts of large log files.

Sources: [drakrun/web/app.py:144-184](), [drakrun/analyzer/postprocessing/indexer.py:13-72](), [drakrun/analyzer/postprocessing/plugins/index_logs.py:8-31]()

### Process Tree

The process tree view displays the hierarchy of processes created during the analysis:

- Each process is represented by a node in the tree
- Information includes process name, PID, command line arguments, start time, and end time
- Processes are assigned sequential IDs (seqid) for easy reference in other views

The process tree is built from the `procmon.log` file and stored as `process_tree.json`.

Sources: [drakrun/analyzer/postprocessing/process_tree.py:11-236](), [drakrun/analyzer/postprocessing/plugins/build_process_tree.py:10-17]()

### Network Activity

Network activity captured during the analysis can be viewed in several ways:

1. As processed data in the web interface
2. By downloading the PCAP file for analysis in external tools like Wireshark
3. With TLS session keys to decrypt encrypted traffic (when available)

Sources: [drakrun/web/app.py:187-204]()

### Memory Dumps

Memory dumps captured during the analysis can be downloaded as a ZIP archive. These dumps contain process memory at specific points during the analysis and can be useful for further investigation.

Sources: [drakrun/web/app.py:207-213]()

## Integration with Analysis Engine

The web interface integrates with the analysis engine by:

1. Uploading samples to the analysis directory
2. Enqueuing analysis tasks in the Redis queue
3. Tracking task status through Redis job management
4. Accessing analysis results through the AnalysisStorage abstraction

This integration allows for a smooth workflow from sample submission to result viewing.

Sources: [drakrun/web/app.py:27-35](), [drakrun/web/analysis.py:13-73]()

## Accessing the Web Interface

By default, the web interface is accessible on port 80 of the server running DRAKVUF Sandbox. For information about configuring the web interface, see [Configuration](#3.1).

Sources: [README.md:12-17]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [docs/regression_testing.rst](docs/regression_testing.rst)
- [docs/sandbox_development.rst](docs/sandbox_development.rst)
- [docs/usage/integration.rst](docs/usage/integration.rst)
- [docs/usage/upgrading.rst](docs/usage/upgrading.rst)
- [drakrun/analyzer/postprocessing/indexer.py](drakrun/analyzer/postprocessing/indexer.py)
- [drakrun/analyzer/postprocessing/plugins/__init__.py](drakrun/analyzer/postprocessing/plugins/__init__.py)
- [drakrun/analyzer/postprocessing/plugins/build_process_tree.py](drakrun/analyzer/postprocessing/plugins/build_process_tree.py)
- [drakrun/analyzer/postprocessing/plugins/index_logs.py](drakrun/analyzer/postprocessing/plugins/index_logs.py)
- [drakrun/analyzer/postprocessing/process_tree.py](drakrun/analyzer/postprocessing/process_tree.py)
- [drakrun/web/analysis.py](drakrun/web/analysis.py)
- [drakrun/web/app.py](drakrun/web/app.py)

</details>



This page documents the REST API endpoints available in DRAKVUF Sandbox for programmatic interaction with the system. The API enables submitting samples for analysis, retrieving analysis results, and monitoring analysis progress. For information about using the web interface, see [Web Interface](#4.1).

## Overview

The DRAKVUF Sandbox API is a RESTful interface implemented using Flask. It provides endpoints for submitting malware samples, retrieving analysis artifacts, and querying analysis status.

```mermaid
flowchart LR
    subgraph "Client Applications"
        WebUI["Web Interface"]
        ThirdParty["Third-party Tools"]
        Scripts["Python Scripts"]
    end
    
    subgraph "API Server"
        APIEndpoints["Flask REST Endpoints"]
        RQDashboard["RQ Dashboard"]
    end
    
    subgraph "Analysis Infrastructure"
        Redis["Redis Queue"]
        AnalysisWorker["drakrun Worker"]
        StorageSystem["Analysis Storage"]
    end
    
    WebUI --> APIEndpoints
    ThirdParty --> APIEndpoints
    Scripts --> APIEndpoints
    
    APIEndpoints --> Redis
    Redis --> AnalysisWorker
    APIEndpoints --> StorageSystem
    AnalysisWorker --> StorageSystem
    RQDashboard --> Redis
```

Sources: [drakrun/web/app.py:1-36]()

## API Endpoints

### Sample Submission

#### `POST /upload`

Uploads a sample file for analysis.

**Request:**
- Content-Type: `multipart/form-data`
- Form parameters:
  - `file`: (Required) The sample file to analyze
  - `timeout`: (Optional) Analysis timeout in seconds
  - `file_name`: (Optional) Custom filename for the sample
  - `start_command`: (Optional) Command to execute the sample
  - `plugins`: (Optional) JSON array of plugins to enable

**Response:**
- Status: 200 OK
- Content-Type: `application/json`
- Body: `{"task_uid": "<UUID>"}`

**Example:**
```bash
curl -F "file=@malware.exe" http://sandbox-api:6300/upload
```

Sources: [drakrun/web/app.py:52-107]()

### Analysis Information

#### `GET /list`

Returns a list of recent analyses.

**Response:**
- Status: 200 OK
- Content-Type: `application/json`
- Body: Array of analysis objects containing:
  - `id`: Analysis ID (UUID)
  - `status`: Current status of the analysis
  - `substatus`: Detailed substatus
  - `file`: File metadata
  - `options`: Analysis options
  - `vm_id`: ID of the VM used for analysis
  - `time_started`: Analysis start time (ISO format)
  - `time_finished`: Analysis end time (ISO format)

**Example:**
```bash
curl http://sandbox-api:6300/list
```

Sources: [drakrun/web/app.py:127-130](), [drakrun/web/app.py:110-124]()

#### `GET /status/<task_uid>`

Returns the status of a specific analysis task.

**Parameters:**
- `task_uid`: The UUID of the analysis task

**Response:**
- Status: 200 OK
- Content-Type: `application/json`
- Body: Analysis object with the same format as in `/list`

**Example:**
```bash
curl http://sandbox-api:6300/status/550e8400-e29b-41d4-a716-446655440000
```

Sources: [drakrun/web/app.py:134-141]()

### Analysis Results

#### `GET /processed/<task_uid>/<which>`

Retrieves processed analysis data.

**Parameters:**
- `task_uid`: The UUID of the analysis task
- `which`: The type of processed data to retrieve

**Response:**
- Status: 200 OK
- Content-Type: `application/json`
- Body: JSON data for the requested processed artifact

**Example:**
```bash
curl http://sandbox-api:6300/processed/550e8400-e29b-41d4-a716-446655440000/process_tree
```

Sources: [drakrun/web/app.py:144-150](), [drakrun/web/analysis.py:25-26]()

#### `GET /logs/<task_uid>/<log_type>`

Retrieves log files from an analysis.

**Parameters:**
- `task_uid`: The UUID of the analysis task
- `log_type`: The type of log to retrieve (e.g., "procmon", "apimon")

**Response:**
- Status: 200 OK
- Content-Type: `text/plain`
- Body: Raw log content

**Example:**
```bash
curl http://sandbox-api:6300/logs/550e8400-e29b-41d4-a716-446655440000/procmon
```

Sources: [drakrun/web/app.py:153-159](), [drakrun/web/analysis.py:32-34]()

#### `GET /logs/<task_uid>/<log_type>/process/<seqid>`

Retrieves and filters logs for a specific process.

**Parameters:**
- `task_uid`: The UUID of the analysis task
- `log_type`: The type of log to retrieve
- `seqid`: Sequential ID of the process
- Query parameters:
  - `filter`: (Optional, multiple) Filter logs by specific values

**Response:**
- Status: 200 OK
- Content-Type: `text/plain`
- Body: Filtered log content

**Example:**
```bash
curl "http://sandbox-api:6300/logs/550e8400-e29b-41d4-a716-446655440000/apimon/process/1?filter=NtCreateFile"
```

Sources: [drakrun/web/app.py:162-184](), [drakrun/analyzer/postprocessing/indexer.py:13-72]()

#### `GET /pcap_dump/<task_uid>`

Retrieves network packet capture data and TLS session keys.

**Parameters:**
- `task_uid`: The UUID of the analysis task

**Response:**
- Status: 200 OK
- Content-Type: `application/zip`
- Body: ZIP archive containing dump.pcap and optionally dump.keys

**Example:**
```bash
curl -o network_data.zip http://sandbox-api:6300/pcap_dump/550e8400-e29b-41d4-a716-446655440000
```

Sources: [drakrun/web/app.py:187-204]()

#### `GET /dumps/<task_uid>`

Retrieves memory dumps from an analysis.

**Parameters:**
- `task_uid`: The UUID of the analysis task

**Response:**
- Status: 200 OK
- Content-Type: `application/zip`
- Body: ZIP archive containing memory dumps

**Example:**
```bash
curl -o memory_dumps.zip http://sandbox-api:6300/dumps/550e8400-e29b-41d4-a716-446655440000
```

Sources: [drakrun/web/app.py:207-213]()

#### `GET /logs/<task_uid>`

Lists available log files for an analysis.

**Parameters:**
- `task_uid`: The UUID of the analysis task

**Response:**
- Status: 200 OK
- Content-Type: `application/json`
- Body: Array of log file names

**Example:**
```bash
curl http://sandbox-api:6300/logs/550e8400-e29b-41d4-a716-446655440000
```

Sources: [drakrun/web/app.py:216-219]()

#### `GET /graph/<task_uid>`

Retrieves the process graph data.

**Parameters:**
- `task_uid`: The UUID of the analysis task

**Response:**
- Status: 200 OK
- Content-Type: `text/plain`
- Body: DOT format graph data

**Example:**
```bash
curl -o process_graph.dot http://sandbox-api:6300/graph/550e8400-e29b-41d4-a716-446655440000
```

Sources: [drakrun/web/app.py:222-228]()

#### `GET /metadata/<task_uid>`

Retrieves metadata about an analysis.

**Parameters:**
- `task_uid`: The UUID of the analysis task

**Response:**
- Status: 200 OK
- Content-Type: `application/json`
- Body: Metadata object containing analysis information

**Example:**
```bash
curl http://sandbox-api:6300/metadata/550e8400-e29b-41d4-a716-446655440000
```

Sources: [drakrun/web/app.py:231-237]()

## API Integration Flow

The following diagram illustrates a typical workflow for using the DRAKVUF Sandbox API to analyze a malware sample and retrieve the results:

```mermaid
sequenceDiagram
    participant Client
    participant API["API Server<br>(app.py)"]
    participant RedisQueue["Redis Queue"]
    participant Worker["drakrun Worker"]
    participant Storage["Analysis Storage"]
    
    Client->>API: POST /upload (sample file)
    API->>Storage: Save sample to analysis directory
    API->>RedisQueue: Enqueue analysis task (enqueue_analysis)
    API->>Client: Return task_uid
    
    Client->>API: GET /status/<task_uid>
    API->>RedisQueue: Fetch job status (Job.fetch)
    API->>Client: Return analysis status
    
    Note over Client,Worker: Client polls status until completed
    
    Worker->>RedisQueue: Dequeue analysis task
    Worker->>Storage: Process sample & store results
    
    Client->>API: GET /logs/<task_uid>
    API->>Storage: Retrieve available logs
    API->>Client: Return log list
    
    Client->>API: GET /processed/<task_uid>/process_tree
    API->>Storage: Retrieve process tree data
    API->>Client: Return process tree JSON
    
    Client->>API: GET /pcap_dump/<task_uid>
    API->>Storage: Retrieve network capture & TLS keys
    API->>Client: Return ZIP archive
```

Sources: [drakrun/web/app.py:52-107](), [drakrun/web/app.py:134-141](), [drakrun/web/app.py:144-204]()

## Data Structures

### Analysis Job Object

The structure returned by the `/status/<task_uid>` and `/list` endpoints:

| Field | Type | Description |
|-------|------|-------------|
| id | string | UUID of the analysis task |
| status | string | Current status (e.g., "queued", "started", "finished", "failed") |
| substatus | string | Detailed substatus information |
| file | object | Metadata about the analyzed file |
| options | object | Analysis options used |
| vm_id | string | ID of the VM used for analysis |
| time_started | string | ISO 8601 timestamp when analysis started |
| time_finished | string | ISO 8601 timestamp when analysis completed |

Sources: [drakrun/web/app.py:110-124]()

### Process Tree Structure

The structure returned by the `/processed/<task_uid>/process_tree` endpoint:

```mermaid
classDiagram
    class Process {
        seqid: int
        pid: int
        procname: string
        args: string[]
        ts_from: float
        ts_to: float
        evtid_from: int
        evtid_to: int
        children: Process[]
    }
    
    Process --> "0..*" Process: children
```

Sources: [drakrun/analyzer/postprocessing/process_tree.py:12-26](), [drakrun/analyzer/postprocessing/process_tree.py:96-113]()

## Error Handling

The API returns appropriate HTTP status codes for different error conditions:

| Status Code | Description |
|-------------|-------------|
| 400 Bad Request | Missing or invalid parameters |
| 404 Not Found | Requested resource or analysis not found |
| 500 Internal Server Error | Server-side error during processing |

Error responses include a JSON object with an error message:

```json
{
  "error": "Error message description"
}
```

Sources: [drakrun/web/app.py:38-40]()

## Authentication

The DRAKVUF Sandbox API does not include built-in authentication. If authentication is required, it should be implemented using a reverse proxy or API gateway in front of the API server.

## Cross-Origin Resource Sharing (CORS)

CORS support can be enabled by setting the `DRAKRUN_CORS_ALL` environment variable. When enabled, the API will accept requests from any origin.

Sources: [drakrun/web/app.py:43-49]()

## Integration with Other Systems

The API server can be integrated with other systems that need to submit samples or retrieve analysis results. For Karton integration, see [Karton integration](#4.3).

---

# Page: Optional Features

# Optional Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/understanding_sandbox.rst](docs/understanding_sandbox.rst)
- [docs/usage/managing_snapshots.rst](docs/usage/managing_snapshots.rst)
- [docs/usage/optional_features.rst](docs/usage/optional_features.rst)
- [docs/usage/scaling.rst](docs/usage/scaling.rst)
- [docs/usage/troubleshooting.rst](docs/usage/troubleshooting.rst)

</details>



## Introduction

This document covers optional features that can be enabled when setting up DRAKVUF Sandbox. These features enhance the functionality and flexibility of the sandbox but are not required for basic operation. For information about the basic installation and configuration, see [Installation and Setup](#3).

Sources: [docs/usage/optional_features.rst:1-7]()

## ZFS Storage Backend

ZFS is a combined file system and logical volume manager that provides advanced features like snapshots, data compression, and integrity checking. Using ZFS as a storage backend for DRAKVUF Sandbox can provide better performance and reliability.

### ZFS Storage Architecture

```mermaid
graph TD
    A["ZFS Pool (tank)"] --> B["DRAKVUF Dataset (tank/vms)"]
    B --> C["VM Images"]
    B --> D["Snapshots"]
    D --> E["VM-0 Base Snapshot"]
    D --> F["Analysis VM Snapshots"]
    C --> G["VM Configuration Files"]
```

### Installation Steps

1. Install ZFS on your machine (distro-specific):
   - For Debian Buster: Follow the OpenZFS wiki guide
   - For Ubuntu 18.04: Follow the Ubuntu ZFS tutorial

2. Create a ZFS pool on a free partition:
   ```console
   # zpool create tank <partition_name>
   ```
   Where `<partition_name>` is the name of the partition (e.g., `/dev/sda3`).

3. Create a dataset for DRAKVUF Sandbox:
   ```console
   # zfs create tank/vms
   ```

4. When executing `draksetup install`, add these command line switches:
   ```console
   --storage-backend zfs --zfs-tank-name tank/vms
   ```

Sources: [docs/usage/optional_features.rst:12-36]()

## Networking Configuration

DRAKVUF Sandbox provides options for configuring networking in the guest VMs, including Internet access and DNS manipulation.

### Network Architecture

```mermaid
graph TD
    subgraph "Host System"
        A["drakrun Service"]
        B["IPTables Rules"]
    end
    
    subgraph "Network Bridges"
        C["drak1 (10.13.1.1/24)"]
        D["drak2 (10.13.2.1/24)"]
        E["drakN (10.13.N.1/24)"]
    end
    
    subgraph "Guest VMs"
        F["VM-1"]
        G["VM-2"]
        H["VM-N"]
    end
    
    I["Internet/External Network"]
    
    A --> C
    A --> D
    A --> E
    
    B --> C
    B --> D
    B --> E
    
    C --> F
    D --> G
    E --> H
    
    I --> A
    A -->|"Only with net_enable=1"| I
```

### Default Network Configuration

Even without enabling Internet access, `drakrun` makes these network configuration changes:

* Each instance of `drakrun@<vm_id>` creates a bridge `drak<vm_id>`
* Assigns `10.13.<vm_id>.1/24` IP address/subnet to the bridge
* Drops any INPUT traffic from the bridge, except DHCP traffic (UDP ports: 67, 68)

### Enabling Internet Access

To enable Internet access for guest VMs:

1. Edit the `[drakrun]` section in `/etc/drakrun/config.ini`:
   - Set `net_enable=1` to enable guest Internet access
   - Verify `out_interface` was detected properly (e.g., `ens33`)

2. Restart all `drakrun` services:
   ```console
   # systemctl restart 'drakrun@*'
   ```

When Internet access is enabled, `drakrun` makes additional changes:
- Enables IPv4 forwarding
- Configures MASQUERADE through `out_interface` for packets from `10.13.<vm_id>.0/24`
- Drops traffic between different `drak<X>` and `drak<Y>` bridges

For exact network configuration details, see the `_add_iptable_rule` function in [drakrun/drakrun/main.py]().

### Using dnschef for DNS Manipulation

dnschef is a DNS proxy for penetration testers and malware analysts. To use it with DRAKVUF Sandbox:

1. Set up the dnschef tool
2. Start `dnschef` to make it listen on all `drak*` interfaces
3. Set `dns_server=use-gateway-address` in `/etc/drakrun/config.ini`
4. Restart drakrun instances: `systemctl restart 'drakrun@*'`

Sources: [docs/usage/optional_features.rst:37-84]()

## MS Office File Support

DRAKVUF Sandbox provides experimental support for analyzing Word and Excel samples, which requires Microsoft Office to be installed in the guest VM.

### MS Office Analysis Workflow

```mermaid
graph LR
    A["Upload Office Document"] --> B["DRAKVUF Sandbox"]
    B --> C["Guest VM with MS Office"]
    C --> D["Execute Document with Office"]
    D --> E["DRAKVUF Monitoring"]
    E --> F["Analysis Results"]
    
    subgraph "Registry Configuration"
        G["VBAWarnings=1"]
        H["AccessVBOM=1"]
        I["ExtensionHardening=0"]
    end
    
    G --> D
    H --> D
    I --> D
```

### Installation Steps

Before creating the VM snapshot (before running `draksetup postinstall`):

1. Use `draksetup mount /path/to/office.iso` to insert Office installation media
2. Install Microsoft Office in the guest VM
3. Verify installation by running `start winword.exe` or `start excel.exe` from command line

### Registry Configuration

After installing Office, adjust registry keys by executing this .reg file:

```
Windows Registry Editor Version 5.00

[HKEY_CURRENT_USER\Software\Microsoft\Office\14.0\Word\Security]
"VBAWarnings"=dword:00000001
"AccessVBOM"=dword:00000001
"ExtensionHardening"=dword:00000000

[HKEY_CURRENT_USER\Software\Microsoft\Office\14.0\Excel\Security]
"VBAWarnings"=dword:00000001
"AccessVBOM"=dword:00000001
"ExtensionHardening"=dword:00000000
```

Change 14.0 to your Office version (see Microsoft documentation for registry keys by product name).

If adding MS Office to an existing snapshot, refer to the [Snapshot Modification](#3.2) guide.

Sources: [docs/usage/optional_features.rst:85-112]()

## ProcDOT Integration

ProcDOT is a visualization tool that enhances DRAKVUF Sandbox analysis reports with behavioral graphs.

### ProcDOT Integration Architecture

```mermaid
graph TD
    A["DRAKVUF Sandbox Analysis"] --> B["Raw Analysis Data"]
    B --> C["/opt/procdot/procmon2dot"]
    C --> D["Behavioral Graph"]
    D --> E["Enhanced Analysis Report"]
```

### Installation Steps

To enable ProcDOT integration:

1. Download ProcDOT (Linux version) from the ProcDOT website
2. Extract and install it:
   ```console
   # unzip -o procdot*_linux.zip lin64/* -d /tmp/procdot
   # mv /tmp/procdot/lin64 /opt/procdot
   # chmod +x /opt/procdot/procmon2dot
   ```

Once installed at `/opt/procdot/procmon2dot`, new analysis reports will automatically include behavioral graphs that visualize process activity.

Sources: [docs/usage/optional_features.rst:113-126]()

## Scaling

By default, DRAKVUF Sandbox processes one sample at a time. You can scale the number of parallel workers to analyze multiple samples simultaneously.

### Scaling Architecture

```mermaid
graph TD
    A["draksetup scale <num_instances>"] --> B["Configure VM Instances"]
    B --> C["drakrun@1"]
    B --> D["drakrun@2"]
    B --> E["drakrun@n"]
    
    C --> F["VM-1"]
    D --> G["VM-2"]
    E --> H["VM-n"]
    
    I["Sample Queue"] --> C
    I --> D
    I --> E
```

### Scaling Up

To increase the number of parallel workers:

```console
draksetup scale <num_instances>
```

For example, to process 10 samples in parallel:

```console
draksetup scale 10
```

This will configure and start additional instances from `drakrun@2` to `drakrun@10`.

### Scaling Down

To reduce the number of parallel workers, use the same command with a smaller number:

```console
draksetup scale 7
```

This will gracefully shut down excess instances after any pending analysis is completed.

Sources: [docs/usage/scaling.rst:1-41]()

## Snapshot Management

DRAKVUF Sandbox allows importing and exporting snapshots, which is useful when running `drakrun` on multiple machines that should share the same VM configuration.

### Snapshot Management Workflow

```mermaid
graph TD
    A["Base VM (vm-0)"] --> B["Export Snapshot"]
    B --> C["Minimal Snapshot<br>(HDD + Config)"]
    B --> D["Full Snapshot<br>(HDD + Config + Memory)"]
    
    C --> E["Import to<br>New Machine"]
    D --> E
    
    F["draksetup modify-vm0 begin"] --> G["Modification Mode"]
    G --> H["draksetup modify-vm0 commit"]
    G --> I["draksetup modify-vm0 rollback"]
    
    J["drakplayground 0"] --> K["IPython Shell<br>for File Transfer"]
    K --> L["copy() Function"]
```

### Snapshot Types

DRAKVUF Sandbox supports two types of snapshots:

#### Minimal Snapshot
- Contains only HDD image and VM configuration
- More portable and stable
- Requires cold boot to desktop and `draksetup postinstall` after import
- Operating system adapts to the hardware of the new machine

#### Full Snapshot
- Contains everything needed by `drakrun` (config, disk images, memory dumps)
- Ready to use immediately after import
- Tightly coupled with the hardware they were generated on
- May cause issues if imported to incompatible hardware

### Modifying Snapshots

Before modifying snapshots, ensure all `drakrun@` services are stopped:

1. Execute `draksetup modify-vm0 begin` as root
2. Connect to VNC and perform modifications
3. Execute `draksetup modify-vm0 commit` to recreate the snapshot and profiles

To rollback changes, execute `draksetup modify-vm0 rollback`.

### Adding Files to VM Snapshot

To add files to the guest VM during snapshot modification:

1. After `draksetup modify-vm0 begin`, execute `drakplayground 0`
2. Connect to VNC and make modifications
3. Use the `copy()` function to copy files from host to VM: `copy("/root/examples/example1.exe")`
4. Exit the shell and execute `draksetup modify-vm0 commit`

Sources: [docs/usage/managing_snapshots.rst:1-110]()

## Troubleshooting

If your DRAKVUF Sandbox installation is not working properly, use these commands to troubleshoot:

### Service Status Verification

```console
# drak-healthcheck
```

### Service Logs Investigation

```console
# journalctl -e -u drak-web
# journalctl -e -u drak-system
# journalctl -e -u drakrun@1
```

### Common Issues

| Issue | Resolution |
|-------|------------|
| "device model did not start" | Inspect `/var/log/xen/qemu*.log` to determine the cause |
| "can't allocate low memory for domain" | Adjust memory for Dom0 in `/etc/default/grub.d/xen.cfg` or for DomU in `/etc/drakrun/scripts/cfg.template` |
| Network configuration issues | Review network settings in `/etc/drakrun/config.ini` and verify interface names |
| ProcDOT not generating graphs | Ensure ProcDOT is correctly installed at `/opt/procdot/procmon2dot` |

Sources: [docs/usage/troubleshooting.rst:1-51]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This guide provides essential information for developers who want to contribute to the DRAKVUF Sandbox project. It covers setting up a development environment, understanding the code structure, and following the contribution workflow. For specific information about building from source, see [Building from Source](#5.1). For information about testing procedures, see [Testing](#5.2). For details about how releases are managed, see [Release Process](#5.3).

## Development Environment Setup

Before contributing to DRAKVUF Sandbox, you need to set up a development environment that meets the project's hardware and software requirements.

### Hardware Requirements

DRAKVUF Sandbox requires specific hardware due to its reliance on virtualization technology:

- Intel processor with Intel Virtualization Technology (VT-x) and Extended Page Tables (EPT) features
- At least 2 core CPU and 5 GB RAM

You can verify hardware compatibility by running:

```bash
lscpu | grep -i flags | grep -w ept
```

This should return a non-empty output with exit code 0 if your processor supports the required features.

### Development Environment Options

There are two primary approaches for setting up a development environment:

1. **Local Development**: Install Debian Buster in VMware Workstation 15 Player
2. **Remote Development**: Use a bare-metal server or rent a dedicated server with Debian Buster

**Important**: Nested virtualization support is required:
- Xen works out of the box
- VMware Workstation Player works with "Virtualize EPT" option enabled
- KVM is supported experimentally
- Cloud providers (AWS, GCP, Azure), Hyper-V, and VMWare Fusion are NOT supported

### Development Setup Process

```mermaid
flowchart TD
    start["Start Development Setup"]
    hw["Check Hardware Requirements"]
    option1["Local Development Option"]
    option2["Remote Development Option"]
    clone["Clone Repository with Submodules"]
    build["Build Debian Packages"]
    install["Install Packages"]
    editable["Install Editable Python Packages"]
    ready["Development Environment Ready"]
    
    start --> hw
    hw --> option1
    hw --> option2
    option1 --> clone
    option2 --> clone
    clone --> build
    build --> install
    install --> editable
    editable --> ready
```

Sources: [CONTRIBUTING.md:6-20](), [README.md:19-40]()

### Repository Setup

To obtain the source code:

```bash
git clone --recurse-submodules https://github.com/CERT-Polska/drakvuf-sandbox.git
cd drakvuf-sandbox
```

### Building Debian Packages

DRAKVUF Sandbox uses Docker to build distribution packages:

1. Install Docker
2. Run the build script:
   ```bash
   sh drakcore/package/build.sh
   ```
3. The Debian packages will be produced in the `out/` directory

### Installing for Development

After installing the packages, set up for development with:

```bash
/opt/venvs/drakcore/bin/pip3 install --editable ./drakcore/
/opt/venvs/drakrun/bin/pip3 install --editable ./drakrun/
```

This enables immediate code changes to take effect after restarting the relevant services.

Sources: [CONTRIBUTING.md:24-61]()

## Code Organization and Architecture

Understanding the code structure is essential for effective development. DRAKVUF Sandbox consists of two main components: `drakrun` (analysis engine) and `drakcore` (web interface and API).

### Main Components and Their Relationships

```mermaid
flowchart LR
    developer["Developer"]
    
    subgraph "Code Components"
        drakcore["drakcore/
        Web UI and API"]
        drakrun["drakrun/
        Analysis Engine"]
    end
    
    subgraph "Runtime Components"
        webui["Web UI (Flask)"]
        api["REST API"]
        drakrunService["Drakrun Service"]
        drakvuf["DRAKVUF Engine"]
        vm["Windows Guest VM"]
    end
    
    developer --> drakcore
    developer --> drakrun
    
    drakcore --> webui
    drakcore --> api
    drakrun --> drakrunService
    drakrunService --> drakvuf
    drakvuf --> vm
```

Sources: [README.md:5-10]()

### Component Architecture Details

```mermaid
flowchart TD
    subgraph "drakcore/"
        drakcore_app["app.py
        Flask Web Application"]
        drakcore_api["api.py
        REST API Endpoints"]
        drakcore_frontend["frontend/
        Web UI Components"]
        drakcore_analysis["analysis/
        Analysis Result Processing"]
        drakcore_storage["storage.py
        Storage Interface"]
    end
    
    subgraph "drakrun/"
        drakrun_main["main.py
        Main Service"]
        drakrun_vm["vm.py
        VM Management"]
        drakrun_draksetup["draksetup.py
        VM Setup Utilities"]
        drakrun_analyser["analyser.py
        Sample Analysis"]
        drakrun_drakvuf["drakvuf.py
        DRAKVUF Integration"]
    end
    
    drakcore_app --> drakcore_api
    drakcore_app --> drakcore_frontend
    drakcore_api --> drakcore_analysis
    drakcore_analysis --> drakcore_storage
    
    drakrun_main --> drakrun_vm
    drakrun_main --> drakrun_analyser
    drakrun_analyser --> drakrun_drakvuf
    drakrun_draksetup --> drakrun_vm
```

## Development Workflow

The recommended workflow for contributing to DRAKVUF Sandbox:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Repo as "Git Repository"
    participant CI as "Drone CI"
    participant PR as "Pull Request"
    
    Dev->>Dev: Setup development environment
    Dev->>Repo: Clone repository with submodules
    Dev->>Dev: Create feature branch
    Dev->>Dev: Make code changes
    Dev->>Dev: Test changes locally
    Dev->>Repo: Push changes
    Repo->>PR: Create pull request
    PR->>CI: Trigger CI pipeline
    CI->>CI: Run tests
    CI->>CI: Build packages
    CI->>PR: Report results
    Dev->>Dev: Address review feedback
    PR->>Repo: Merge changes
```

### Testing Local Changes

After making code changes, you need to restart the relevant services:

```bash
# For drakcore changes
systemctl restart drak-web

# For drakrun changes
systemctl restart drak-system
```

Example of adding a test endpoint:

1. Open `drakcore/drakcore/app.py`
2. Add a test route:
   ```python
   @app.route("/hello-world")
   def hello_world():
       return 'hello'
   ```
3. Restart the web service: `systemctl restart drak-web`
4. Navigate to `http://localhost:6300/hello-world` to verify

Sources: [CONTRIBUTING.md:63-74]()

## Continuous Integration

DRAKVUF Sandbox uses Drone CI for automated testing and package building:

1. Automated tests run on all pull requests
2. Debian packages are built as artifacts
3. Artifacts are stored in S3 at `minio.drakvuf.cert.pl/debs`

You can find your build by checking the job number in the PR status checks. The job number is in the URL and breadcrumb, e.g., `Repositories -> CERT-Polska/drakvuf-sandbox -> #200`.

Sources: [CONTRIBUTING.md:45-50]()

## Key Development Areas

When considering contributions, focus on these key areas of the codebase:

### Web UI and API (drakcore)

The web UI is implemented as a Flask application with:
- Frontend components in `drakcore/frontend/`
- REST API endpoints in `drakcore/drakcore/api.py`
- Analysis result processing in `drakcore/drakcore/analysis/`

### Analysis Engine (drakrun)

The analysis engine consists of:
- VM management in `drakrun/drakrun/vm.py`
- Sample analysis in `drakrun/drakrun/analyser.py`
- DRAKVUF integration in `drakrun/drakrun/drakvuf.py`
- VM setup utilities in `drakrun/drakrun/draksetup.py`

## Integration Points

```mermaid
flowchart TD
    subgraph "User Interaction"
        webui["Web UI
        (drakcore/frontend/)"]
        api["REST API
        (drakcore/api.py)"]
    end
    
    subgraph "Task Management"
        karton["Karton System
        Task Orchestration"]
    end
    
    subgraph "Analysis"
        vm["VM Management
        (drakrun/vm.py)"]
        analysis["Sample Analysis
        (drakrun/analyser.py)"]
        drakvuf["DRAKVUF Engine
        (drakrun/drakvuf.py)"]
    end
    
    subgraph "Storage"
        minio["MinIO
        Object Storage"]
        redis["Redis
        Task Queue"]
    end
    
    webui --> api
    api --> karton
    karton --> analysis
    analysis --> vm
    analysis --> drakvuf
    analysis --> minio
    karton --> redis
```

## Development Best Practices

When contributing to DRAKVUF Sandbox:

1. **Code Style**: Follow PEP 8 guidelines for Python code
2. **Documentation**: Document your code and update relevant documentation
3. **Testing**: Write tests for new features and ensure all tests pass
4. **Commits**: Write clear commit messages that explain the changes
5. **Pull Requests**: Keep PRs focused on a single issue or feature

## Getting Help

If you have questions or need assistance:

- Contact the maintainers at info@cert.pl
- Join the project Discord channel: https://discord.gg/Q7eTsHnpn4
- Open an issue on GitHub

The project is maintained by CERT Polska. For questions about the DRAKVUF engine itself, contact tamas@tklengyel.com.

Sources: [README.md:42-62]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [test/vm-runner-client/vm_runner_client/client.py](test/vm-runner-client/vm_runner_client/client.py)
- [test/vm-runner-client/vm_runner_client/socks.py](test/vm-runner-client/vm_runner_client/socks.py)

</details>



This document provides comprehensive instructions for building DRAKVUF Sandbox from source code. This process is intended for developers who want to contribute to the project, customize the system beyond the capabilities offered by the pre-built packages, or better understand the system architecture. For standard installation using pre-built packages, refer to the [Installation and Setup](#3) guide.

## Prerequisites

Before building DRAKVUF Sandbox from source, ensure your system meets the following requirements:

### Hardware Requirements

- Intel processor with VT-x and EPT support (essential for DRAKVUF)
- Minimum 4GB RAM (8GB or more recommended)
- At least 20GB free disk space

You can verify EPT support on your processor with:

```bash
lscpu | grep -i flags | grep -w ept
```

This command should return a non-empty result on compatible systems.

### Software Requirements

- Debian or Ubuntu-based Linux distribution (Debian 10/11 or Ubuntu 20.04/22.04 recommended)
- Git
- Make and CMake
- GCC and development tools
- Python 3.8 or later

Sources: [CONTRIBUTING.md:8-21]()

## Repository Structure

The DRAKVUF Sandbox repository includes both the main codebase and several git submodules. Understanding this structure is essential for building the project correctly.

```mermaid
graph TD
    subgraph "DRAKVUF Sandbox Repository"
        main["Main Repository"]
        drakvuf["DRAKVUF Submodule"]
        capa["Capa Rules Submodule"]
        
        main --> drakvuf
        main --> capa
    end
    
    subgraph "Core Components"
        drakrun["drakrun/"]
        drakcore["drakcore/"]
        docs["docs/"]
        tests["test/"]
    end
    
    main --> drakrun
    main --> drakcore
    main --> docs
    main --> tests
```

**Repository Components**:
- DRAKVUF submodule: The core VM introspection engine
- Capa Rules submodule: Detection rules for capability analysis
- drakrun: Analysis backend component
- drakcore: Web interface and API component

Sources: [.gitmodules:1-7]()

## Cloning the Repository

To get the source code with all required submodules:

```bash
git clone --recurse-submodules https://github.com/CERT-Polska/drakvuf-sandbox.git
cd drakvuf-sandbox
```

If you've already cloned the repository without submodules, initialize them with:

```bash
git submodule update --init --recursive
```

Sources: [CONTRIBUTING.md:24-30]()

## Building Components

The DRAKVUF Sandbox build process involves several components that need to be built in a specific order.

### Building Process Overview

```mermaid
flowchart TD
    subgraph "Build Process"
        A["Clone Repository"] --> B["Build libvmi"]
        B --> C["Build DRAKVUF Tools"]
        C --> D["Build Web Frontend"]
        D --> E["Build Python Packages"]
        E --> F["Create Distribution Packages"]
    end
```

Sources: [.github/workflows/build.yml:31-102]()

### Building DRAKVUF Tools

The DRAKVUF tools include the VM introspection components that are essential for the sandbox functionality.

1. Install dependencies:

```bash
apt install -y make cmake gcc libglib2.0-dev libjson-c-dev autoconf-archive libtool libxen-dev flex bison nasm
```

2. Build libvmi (required for DRAKVUF):

```bash
cd drakvuf/libvmi
autoreconf -vif
./configure --disable-kvm --disable-bareflank --disable-file
make install
```

3. Build DRAKVUF tools:

```bash
make -C drakrun/tools
```

This will build tools like `get-explorer-pid` and `drakshell` which are used during the analysis process.

Sources: [.github/workflows/build.yml:42-51]()

### Building Web Frontend

The web interface requires Node.js to build:

1. Install Node.js 18 or later
2. Build the frontend:

```bash
cd drakrun/web/frontend
npm ci
npm run build
```

This will create a production-ready bundle in the `drakrun/web/frontend/dist` directory.

Sources: [.github/workflows/build.yml:58-76]()

### Building Python Packages

Once the tools and web frontend are built, you can build the Python packages:

```bash
python3 setup.py bdist_wheel
```

This will create a wheel package in the `dist/` directory.

Sources: [.github/workflows/build.yml:77-102]()

## Building Debian Packages

For production deployment, you might want to build Debian packages. The project provides a Docker-based build environment to ensure reproducibility.

```mermaid
flowchart TD
    subgraph "Debian Package Build"
        A["Install Docker"] --> B["Run build script"]
        B --> C["Collect packages from out/ directory"]
    end
```

1. Install Docker
2. Run the build script:

```bash
sh drakcore/package/build.sh
```

3. The resulting Debian packages will be available in the `out/` directory

Sources: [CONTRIBUTING.md:32-43]()

## Development Setup

For development, it's recommended to install the Python packages in editable mode.

### Installing in Editable Mode

After installing the system packages:

```bash
/opt/venvs/drakcore/bin/pip3 install --editable ./drakcore/
/opt/venvs/drakrun/bin/pip3 install --editable ./drakrun/
```

This allows you to modify the Python code without reinstalling the packages.

### Testing Changes

After making changes to the code, restart the corresponding services:

```bash
systemctl restart drak-web    # For changes to drakcore
systemctl restart drak-system # For changes to drakrun
```

Sources: [CONTRIBUTING.md:52-74]()

## Automated Build Process

The project uses GitHub Actions for continuous integration and automated builds.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        A["Push to Repository"] --> B["Run GitHub Actions Workflow"]
        B --> C["Build Documentation"]
        B --> D["Lint Python Code"]
        B --> E["Build Components"]
        E --> F["Build Tools"]
        E --> G["Build Web UI"]
        F --> H["Build Final Package"]
        G --> H
        H --> I["Upload Artifacts"]
    end
```

The automated build process:
1. Builds and tests the documentation
2. Performs Python code linting
3. Builds the DRAKVUF tools
4. Builds the web frontend
5. Packages everything into a wheel file

You can view the specific steps in the GitHub Actions workflow file.

Sources: [.github/workflows/build.yml:1-103]()

## Troubleshooting Common Build Issues

Below are some common issues encountered during the build process and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Submodule initialization fails | Network connectivity issues | Try using `git submodule update --init --recursive --depth 1` to fetch less history |
| libvmi build fails | Missing dependencies | Ensure all dependencies are installed; check build logs for specific errors |
| Web frontend build fails | Incompatible Node.js version | Make sure to use Node.js 18 as specified in the build file |
| Permission issues | Running commands without sufficient privileges | Use sudo where appropriate, especially for system package installation |

## Next Steps

After successfully building from source, you may want to:

1. Configure your system as detailed in the [Configuration](#3.1) guide
2. Set up VM snapshots following the [Snapshot Management](#3.2) documentation
3. Learn how to run tests in the [Testing](#5.2) section
4. Understand the [Release Process](#5.3) if you're considering contributing

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [test/conftest.py](test/conftest.py)
- [test/test_sanity.py](test/test_sanity.py)
- [test/utils.py](test/utils.py)
- [test/vm-runner-client/vm_runner_client/client.py](test/vm-runner-client/vm_runner_client/client.py)
- [test/vm-runner-client/vm_runner_client/socks.py](test/vm-runner-client/vm_runner_client/socks.py)

</details>



This document describes the testing framework and methodologies used in DRAKVUF Sandbox. It provides detailed information on how to execute tests within the system, both locally and through automated CI/CD pipelines. For information about building DRAKVUF Sandbox from source, see [Building from Source](#5.1).

## Testing Architecture

DRAKVUF Sandbox employs a comprehensive testing framework based on pytest. Tests are designed to verify the functionality of the sandbox by running them against real VM instances configured with the DRAKVUF Sandbox software.

### System Overview

**Test Architecture Diagram**
```mermaid
graph TD
    subgraph "Test Framework"
        pytest["pytest"]
        fixtures["Test Fixtures"]
        testcases["Test Cases"]
    end
    
    subgraph "Test Infrastructure"
        vmrunner["VM Runner Client"]
        drakcore["Drakcore Client"]
    end
    
    subgraph "Test Environment"
        vm["DRAKVUF VM"]
        services["DRAKVUF Services"]
    end
    
    pytest --> fixtures
    pytest --> testcases
    fixtures --> vmrunner
    testcases --> drakcore
    vmrunner --> vm
    drakcore --> vm
    vm --> services
```

Sources: [test/conftest.py](), [test/vm-runner-client/vm_runner_client/client.py](), [test/utils.py]()

The testing framework consists of several key components:

1. **Test Fixtures**: Defined in conftest.py, these reusable components set up test environments
2. **VM Runner Client**: Manages provisioning and interaction with test VMs
3. **Drakcore Client**: Facilitates interaction with the DRAKVUF Sandbox API
4. **Test Cases**: Verify specific functionalities of the system

## Test Environment Setup

The test environment setup is handled by pytest fixtures in the conftest.py file. The primary fixture, `drakmon_setup`, provisions a complete VM environment with DRAKVUF Sandbox installed.

**Test Environment Provisioning Workflow**
```mermaid
sequenceDiagram
    participant Test as "Test Case"
    participant Fixture as "drakmon_setup Fixture"
    participant VM as "DRAKVUF VM"
    
    Test->>Fixture: Request test environment
    Fixture->>VM: Create VM instance
    Fixture->>VM: Upload DRAKVUF packages
    Fixture->>VM: Upload MinIO binary
    Note over VM: Install packages
    Fixture->>VM: Configure and reboot into Xen
    Note over VM: VM reboots
    Fixture->>VM: Install dependencies
    Fixture->>VM: Set up Python environment
    Fixture->>VM: Import snapshot
    Fixture->>VM: Start DRAKVUF services
    Fixture->>Test: Return provisioned VM
```

Sources: [test/conftest.py:74-145]()

The environment setup process:

1. Creates a VM using a base image (default: debian-10-generic-amd64)
2. Uploads and installs DRAKVUF Sandbox packages and dependencies
3. Configures the VM for Xen hypervisor with appropriate memory settings
4. Reboots the VM into Xen
5. Sets up Python environment and installs DRAKVUF Sandbox from wheel packages
6. Imports a VM snapshot for analysis
7. Starts required services

Additional fixtures (`drakmon_vm`, `drakmon_ssh`, and `vm_host`) provide convenient access to the test environment:

```
@pytest.fixture(scope="session")
def vm_host(drakmon_setup: DrakvufVM):
    return drakmon_setup.vm_ip

@pytest.fixture(scope="session")
def drakmon_vm(drakmon_setup: DrakvufVM):
    return drakmon_setup

@pytest.fixture(scope="session")
def drakmon_ssh(drakmon_setup: DrakvufVM):
    with drakmon_setup.connect_ssh() as ssh:
        yield ssh
```

Sources: [test/conftest.py:57-70]()

## Types of Tests

DRAKVUF Sandbox includes several types of tests to ensure system functionality:

### Sanity Tests

Sanity tests verify basic system functionality and are defined in test_sanity.py. They include:

**Sanity Test Flow**
```mermaid
graph TD
    A["Start Sanity Tests"] --> B["test_running_on_xen"]
    B --> C["test_services_running"]
    C --> D["test_web_ui_reachable"]
    D --> E["test_sample_analysis"]
```

Sources: [test/test_sanity.py]()

These tests verify:

1. **Hypervisor Check**: Ensures the VM is running on Xen hypervisor
   ```python
   def test_running_on_xen(drakmon_ssh):
       assert get_hypervisor_type(drakmon_ssh) == "xen"
   ```

2. **Service Status**: Verifies required services are running
   ```python
   def test_services_running(drakmon_ssh):
       # Checks that all services in DRAKMON_SERVICES are active and running
   ```

3. **Web UI Accessibility**: Confirms the web interface is reachable
   ```python
   def test_web_ui_reachable(drakcore):
       response = drakcore.get("/")
       response.raise_for_status()
   ```

4. **Sample Analysis**: Tests end-to-end analysis functionality
   ```python
   def test_sample_analysis(drakcore):
       # Uploads test.exe, waits for analysis completion, and verifies results
   ```

Sources: [test/test_sanity.py:14-65]()

## Running Tests

Tests can be run locally or as part of the CI/CD pipeline. The following environment variables must be configured:

| Variable | Description | Default |
|----------|-------------|---------|
| `DRAKVUF_DEBS_PATH` | Path to DRAKVUF Debian packages | (Required) |
| `BASE_IMAGE` | Base VM image to use | debian-10-generic-amd64 |
| `SNAPSHOT_VERSION` | Version of snapshot to use | (Required) |
| `MINIO_HOST` | MinIO host address | (Required) |
| `MINIO_ACCESS_KEY` | MinIO access key | (Required) |
| `MINIO_SECRET_KEY` | MinIO secret key | (Required) |
| `MINIO_SERVER_BIN_PATH` | Path to MinIO server binary | (Required) |

When using the VM Runner service, additional variables are needed:

| Variable | Description | Default |
|----------|-------------|---------|
| `VM_RUNNER_API_URL` | URL of VM Runner API | (Required) |
| `VM_RUNNER_USE_SOCKS` | Whether to use SOCKS proxy | 0 |
| `VM_RUNNER_SOCKS_USERNAME` | SOCKS proxy username | (Optional) |
| `VM_RUNNER_SOCKS_PASSWORD` | SOCKS proxy password | (Optional) |
| `VM_RUNNER_SOCKS_HOST` | SOCKS proxy host | (Optional) |
| `VM_RUNNER_SOCKS_PORT` | SOCKS proxy port | 9000 |

Sources: [test/conftest.py:15-26](), [test/vm-runner-client/vm_runner_client/client.py:17-25]()

To run tests locally:

```bash
cd test
python -m pytest
```

## CI/CD Integration

The testing framework is integrated into the CI/CD pipeline using GitHub Actions. The workflow is defined in `.github/workflows/build.yml`.

**CI/CD Workflow**
```mermaid
graph TD
    A["GitHub Push/PR"] -->|"Trigger"| B
    subgraph "Parallel Jobs"
        B["build_docs"]
        C["lint_drakrun"]
        D["build_drakrun_tools"]
        E["build_drakrun_web"]
    end
    D -->|"Upload artifacts"| F["build_drakrun"]
    E -->|"Upload artifacts"| F
    F -->|"Upload wheel"| G["Test (Implicit)"]
```

Sources: [.github/workflows/build.yml:1-102]()

The CI/CD workflow includes:

1. Building documentation
2. Linting Python code
3. Building DRAKVUF tools
4. Building web frontend
5. Building DRAKVUF Sandbox package
6. Running tests

## Test Utilities

The DRAKVUF Sandbox testing framework includes utility functions in `utils.py`:

**Test Utilities Class Diagram**
```mermaid
classDiagram
    class Utilities {
        apt_install(ssh, packages)
        dpkg_install(ssh, deb_file)
        get_file(ssh, path)
        get_hypervisor_type(ssh)
        get_service_info(ssh, service)
    }
    
    class Drakcore {
        -host
        -session
        +get(endpoint)
        +post(endpoint)
        +upload(sample, timeout)
        +check_status(task_uuid)
        +analysis_log(task_uuid, log_name)
    }
```

Sources: [test/utils.py:1-55]()

The `Drakcore` class provides methods for interacting with the DRAKVUF Sandbox API:

```python
def upload(self, sample, timeout):
    response = self.post(f"upload", files={"file": sample}, data={"timeout": timeout})
    response.raise_for_status()
    return response.json()["task_uid"]

def check_status(self, task_uuid):
    response = self.get(f"status/{task_uuid}")
    response.raise_for_status()
    return response.json()

def analysis_log(self, task_uuid, log_name):
    response = self.get(f"logs/{task_uuid}/{log_name}", stream=True)
    response.raise_for_status()
    return response
```

Sources: [test/utils.py:31-55]()

## VM Runner Client

The VM Runner Client is a key component that manages test VM instances:

**VM Runner Client Class Diagram**
```mermaid
classDiagram
    class VMRunnerConfig {
        +RUNNER_API_URL
        +RUNNER_USE_SOCKS
        +RUNNER_SOCKS_USERNAME
        +RUNNER_SOCKS_PASSWORD
        +RUNNER_SOCKS_HOST
        +RUNNER_SOCKS_PORT
    }
    
    class DrakvufVM {
        -identity
        -vm_ip
        -vm_ssh_key
        +connect_tcp(port)
        +connect_ssh()
        +http_session()
        +suspend()
        +destroy()
        +is_alive()
        +wait_for_state(alive)
        +create(base_image)
    }
    
    VMRunnerConfig -- DrakvufVM
```

Sources: [test/vm-runner-client/vm_runner_client/client.py:17-146]()

The `DrakvufVM` class provides methods for:

1. Creating and managing VM instances
2. Establishing SSH and TCP connections to VMs
3. Checking VM state and waiting for state changes
4. Creating HTTP sessions for interacting with VM services

This client is essential for automating the test environment setup and execution.

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/conf.py](docs/conf.py)
- [drakrun/version.py](drakrun/version.py)
- [scripts/bump_version.json](scripts/bump_version.json)
- [scripts/bump_version.py](scripts/bump_version.py)

</details>



This document outlines the process for creating and managing releases for DRAKVUF Sandbox. It covers version management, the release workflow, and deployment mechanisms. For information about building the software from source, see [Building from Source](#5.1).

## Version Management

DRAKVUF Sandbox follows semantic versioning (MAJOR.MINOR.PATCH) with optional pre-release identifiers. Version information is stored in multiple files throughout the codebase, which must be kept synchronized.

### Version Files

The following files contain version information:

| File Path | Version Format | Purpose |
|-----------|---------------|---------|
| `drakrun/version.py` | `__version__ = "0.19.0-alpha2"` | Python package version |
| `drakrun/web/frontend/package.json` | `"version": "0.19.0-alpha2"` | Frontend npm package version |
| `drakrun/web/frontend/package-lock.json` | `"version": "0.19.0-alpha2"` | Frontend dependency lock version |
| `docs/conf.py` | `release = 'v0.19.0-alpha2'` | Documentation version |

Sources: [drakrun/version.py](), [docs/conf.py:25-30](), [scripts/bump_version.json:1-9]()

### Version Bumping Tool

To maintain consistency across all version references, DRAKVUF Sandbox provides a version bumping script that automatically updates all version files simultaneously.

```mermaid
flowchart LR
    subgraph "Version Management"
        Script["bump_version.py"]
        Config["bump_version.json"]
        Script --> |"reads config from"| Config
        Script --> |"updates"| VersionFiles
    end

    subgraph "VersionFiles"
        VersionPy["version.py"]
        PackageJson["package.json"]
        PackageLockJson["package-lock.json"]
        DocConf["conf.py"]
    end
```

Sources: [scripts/bump_version.py:1-81](), [scripts/bump_version.json:1-9]()

#### Using the Version Bumping Tool

The script validates the format, shows a diff preview, and requires confirmation before applying changes:

```
python scripts/bump_version.py 0.20.0
```

The script verifies that all version files contain the same version before making changes, ensuring version consistency across the codebase.

Sources: [scripts/bump_version.py:17-73]()

## Release Workflow

The release process involves both manual steps and automated actions through GitHub's CI/CD system.

```mermaid
flowchart TD
    BumpVersion["1. Bump Version\nscripts/bump_version.py"] --> CommitChanges["2. Commit Changes"]
    CommitChanges --> CreateTag["3. Create Tag\n(e.g., v0.19.0)"]
    CreateTag --> CreateRelease["4. Create GitHub Release"]
    CreateRelease --> |"triggers"| GHWorkflow["5. GitHub Actions Workflow\nrelease.yml"]
    GHWorkflow --> DownloadArtifacts["6. Download Build Artifacts"]
    DownloadArtifacts --> AttachToRelease["7. Attach to GitHub Release"]
    GHWorkflow --> PublishPyPI["8. Publish to PyPI"]
```

Sources: [.github/workflows/release.yml:1-32](), [scripts/bump_version.py:1-81]()

### Manual Steps

1. **Update Version**: Run the version bump script to update all version files
2. **Commit Changes**: Commit the version changes to the main branch
3. **Create Tag**: Tag the commit with the new version (e.g., `v0.19.0`)
4. **Create GitHub Release**: Create a new release in GitHub using the tag

### Automated Deployment

Once a GitHub release is published, a GitHub Actions workflow is automatically triggered:

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub as "GitHub Actions"
    participant Release as "GitHub Release"
    participant PyPI

    Developer->>Release: Create and publish release
    Release->>GitHub: Trigger release.yml workflow
    GitHub->>GitHub: Download build artifacts from previous workflow
    GitHub->>Release: Upload artifacts as release assets
    GitHub->>PyPI: Publish Python wheel package
    PyPI-->>Developer: Package available for installation
```

Sources: [.github/workflows/release.yml:1-32]()

#### GitHub Actions Release Workflow

The release workflow (`release.yml`) performs the following actions:

1. Downloads artifacts from a previous successful build workflow
2. Uploads artifacts as assets to the GitHub release
3. Publishes the Python wheel package to PyPI

This makes the new version available for installation via pip:

```
pip install drakvuf-sandbox
```

Sources: [.github/workflows/release.yml:8-32]()

## Release Checklist

The following checklist can be used for creating releases:

- [ ] Update version using the `bump_version.py` script
- [ ] Commit version changes
- [ ] Create and push tag matching the new version
- [ ] Create GitHub release from the tag with release notes
- [ ] Verify GitHub Actions workflow completes successfully
- [ ] Verify package is available on PyPI
- [ ] Verify documentation is updated with the new version

## Post-Release Activities

After a successful release:

1. Announce the release through appropriate channels
2. Update the documentation website if needed
3. Address any immediate issues that arise from the release

Sources: [.github/workflows/release.yml:1-32](), [docs/conf.py:25-30]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/.gitignore](docs/.gitignore)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/faq.rst](docs/faq.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [drakrun/version.py](drakrun/version.py)

</details>



The DRAKVUF Sandbox project uses a comprehensive documentation system built with Sphinx to create and maintain technical documentation. This page describes how documentation is structured, built, and deployed, providing a guide for both documentation contributors and readers.

## Overview

DRAKVUF Sandbox documentation is written in reStructuredText (RST) format and built using Sphinx, a powerful documentation generator. The documentation is automatically built and published to Read the Docs whenever changes are pushed to the repository.

Sources: [docs/conf.py](), [.readthedocs.yaml]()

## Documentation Architecture

### Documentation System Components

```mermaid
flowchart TD
    subgraph "Source Files"
        RST["RST Content Files"]
        CONF["conf.py Configuration"]
        REQ["requirements.txt"]
        MAKE["Makefile"]
    end
    
    subgraph "Build Tools"
        SPHINX["Sphinx Generator"]
        RTD["Read the Docs Platform"]
    end
    
    subgraph "Output Formats"
        HTML["HTML Documentation"]
        PDF["PDF Documentation"]
    end
    
    RST --> SPHINX
    CONF --> SPHINX
    REQ --> SPHINX
    SPHINX --> HTML
    SPHINX --> PDF
    
    MAKE --> SPHINX
    
    GIT["GitHub Repository"] --> RTD
    RTD --> SPHINX
    HTML --> WEBSITE["Published Website"]
    PDF --> WEBSITE
```

Sources: [docs/conf.py](), [.readthedocs.yaml](), [docs/Makefile]()

### Documentation Build Process

```mermaid
sequenceDiagram
    participant Author as "Documentation Author"
    participant Repo as "GitHub Repository"
    participant RTD as "Read the Docs"
    participant Sphinx as "Sphinx Builder"
    
    Author->>Repo: Push documentation changes
    Repo->>RTD: Webhook triggers build
    RTD->>Sphinx: Launch build process
    Sphinx->>Sphinx: Install dependencies from requirements.txt
    Sphinx->>Sphinx: Process RST files
    Sphinx->>Sphinx: Generate HTML and PDF
    Sphinx->>RTD: Return build artifacts
    RTD->>RTD: Publish documentation
```

Sources: [.readthedocs.yaml]()

## File Structure

The documentation system consists of several key files and directories that work together to produce the final documentation:

```mermaid
flowchart TD
    DOCS["docs/ (Documentation Root)"]
    DOCS --> CONF["conf.py (Sphinx Configuration)"]
    DOCS --> REQ["requirements.txt (Dependencies)"]
    DOCS --> RST["*.rst (Content Files)"]
    DOCS --> MAKE["Makefile (Build Commands)"]
    DOCS --> STATIC["_static/ (Static Assets)"]
    DOCS --> TEMPLATES["_templates/ (Custom Templates)"]
    DOCS --> BUILD["_build/ (Build Output)"]
    
    ROOT["Repository Root"]
    ROOT --> DOCS
    ROOT --> RTDYAML[".readthedocs.yaml (RTD Configuration)"]
```

Sources: [docs/.gitignore](), [docs/Makefile](), [docs/conf.py]()

### Key Files

| File | Purpose |
|------|---------|
| `docs/conf.py` | Sphinx configuration file that defines project settings, extensions, themes and build options |
| `docs/requirements.txt` | Lists Python packages required to build the documentation |
| `.readthedocs.yaml` | Configuration for the Read the Docs build environment |
| `docs/Makefile` | Contains commands for building documentation locally |
| `docs/*.rst` | ReStructuredText content files (e.g., faq.rst) |

Sources: [docs/conf.py](), [docs/requirements.txt](), [.readthedocs.yaml](), [docs/Makefile](), [docs/faq.rst]()

## Sphinx Configuration

The documentation uses Sphinx 6.1.3 with the following key configuration settings:

### Project Information

```python
project = 'DRAKVUF Sandbox'
copyright = '2025, CERT Polska'
author = 'CERT Polska'
release = 'v0.19.0-alpha2'
```

This information is defined in [docs/conf.py:25-30]()

### Extensions and Theme

The documentation system uses several Sphinx extensions:

```python
extensions = [
    "sphinx_rtd_theme",
    "IPython.sphinxext.ipython_console_highlighting",
    "sphinx.ext.graphviz",
]

html_theme = 'sphinx_rtd_theme'
```

These extensions provide:
- Read the Docs theme integration
- IPython console syntax highlighting
- Graphviz diagram support

Sources: [docs/conf.py:39-43](), [docs/conf.py:61]()

## Read the Docs Integration

The `.readthedocs.yaml` file configures the automatic build process on Read the Docs:

```yaml
version: 2
build:
  os: ubuntu-22.04
  tools:
    python: "3.11"
sphinx:
  configuration: docs/conf.py
formats:
  - pdf
python:
  install:
  - requirements: docs/requirements.txt
```

This configuration:
- Specifies Ubuntu 22.04 as the build environment
- Uses Python 3.11
- Points to the Sphinx configuration file
- Enables PDF output generation
- Installs required dependencies

Sources: [.readthedocs.yaml]()

## Building Documentation Locally

To build the documentation locally, follow these steps:

1. Install required dependencies:
   ```bash
   pip install -r docs/requirements.txt
   ```

2. Navigate to the docs directory and run make:
   ```bash
   cd docs
   make html     # For HTML output
   # or
   make latexpdf # For PDF output
   ```

3. The built documentation will be available in the `docs/_build` directory.

Sources: [docs/Makefile](), [docs/requirements.txt]()

## Documentation Format

DRAKVUF Sandbox documentation is written in reStructuredText (RST), a plaintext markup language. Here's an example from the FAQ page:

```
===================
DRAKVUF Sandbox FAQ
===================

Can I run DRAKVUF Sandbox in the cloud?
---------------------------------------

We've done some research regarding the deployment of the sandbox in the cloud.
...
```

RST features used in the documentation include:
- Section headers with underlines
- Code blocks with syntax highlighting
- Hyperlinks
- Lists and tables
- Cross-references between documents

Sources: [docs/faq.rst]()

## Dependencies

The documentation build process relies on several key Python packages:

| Package | Version | Purpose |
|---------|---------|---------|
| Sphinx | 6.1.3 | Core documentation generator |
| sphinx-rtd-theme | 1.2.0 | Read the Docs theme |
| sphinxcontrib-applehelp | 1.0.4 | Apple Help output |
| sphinxcontrib-devhelp | 1.0.2 | DevHelp output |
| sphinxcontrib-htmlhelp | 2.0.1 | HTML help output |
| sphinxcontrib-jsmath | 1.0.1 | JavaScript math support |
| sphinxcontrib-qthelp | 1.0.3 | Qt help output |
| sphinxcontrib-serializinghtml | 1.1.5 | Serialized HTML output |

Sources: [docs/requirements.txt]()

## Documentation Workflow

```mermaid
flowchart LR
    subgraph "Documentation Process"
        Write["Write/Update RST Files"] --> LocalBuild["Local Build & Test"]
        LocalBuild --> Commit["Commit Changes"]
        Commit --> Push["Push to GitHub"]
        Push --> AutoBuild["Automatic Build on Read the Docs"]
        AutoBuild --> Publish["Published Documentation"]
    end
```

Sources: [.readthedocs.yaml](), [docs/Makefile]()

## Version Management

The documentation version is tied to the software version, which is defined in [drakrun/version.py]() and referenced in [docs/conf.py:30](). This ensures that documentation versions match the software release they document.

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [LICENSE](LICENSE)

</details>



This page provides comprehensive information about the licensing terms and legal considerations for DRAKVUF Sandbox. It covers the primary license, special exceptions, copyright ownership, and how the license affects usage, distribution, and modification of the software.

## License Overview

DRAKVUF Sandbox is licensed under the GNU General Public License version 2 (GPLv2) with special exceptions and clarifications. The project incorporates DRAKVUF, which is a separate project with its own license.

```mermaid
flowchart TD
    subgraph "DRAKVUF Sandbox Project"
        DS["DRAKVUF Sandbox"] --> |"GPLv2 with\nspecial exceptions"| SD["Source Distribution"]
        DS --> |"Special licensing\npossible"| PU["Proprietary Usage"]
    end
    
    subgraph "Incorporated Projects"
        DV["DRAKVUF"]
        OS["OpenSSL"]
    end
    
    DS --> |"Incorporates"| DV
    DS --> |"Special exception\nfor linking"| OS
    
    subgraph "Copyright Holders"
        CP["CERT Polska - NASK PIB\n(2019-2023)"]
        TL["Tamas K Lengyel\n(DRAKVUF)"]
    end
    
    DS --> |"Copyright"| CP
    DV --> |"Copyright"| TL
```

Sources: [LICENSE:1-119]()

## Copyright Information

DRAKVUF Sandbox is copyrighted by CERT Polska - NASK PIB (2019-2023). The incorporated DRAKVUF project is copyrighted by Tamas K Lengyel (2014-2023).

The license specifically refers to CERT Polska - NASK PIB and Tamas K Lengyel as "the authors" throughout the license text.

Sources: [LICENSE:3-11]()

## License Terms and Special Exceptions

### Primary License

DRAKVUF Sandbox is licensed under the GNU General Public License version 2 (GPLv2). This license guarantees users the rights to:

- Use the software for any purpose
- Study and modify the source code
- Redistribute the software
- Distribute modified versions

### Special Exceptions

The standard GPLv2 is modified with several important clarifications and exceptions:

1. **Broad interpretation of "derivative works"**: The license applies a broad interpretation of what constitutes a derivative work, including:
   - Software that integrates source code from DRAKVUF Sandbox
   - Software that reads or includes copyrighted data files
   - Software specifically designed to execute DRAKVUF Sandbox and parse its results
   - Including DRAKVUF Sandbox in proprietary executable installers
   - Software that links to a library that does any of the above
   - Software that executes a helper program, module, or script to do any of the above

2. **OpenSSL exception**: The license explicitly grants permission to link the code with any version of the OpenSSL library that is distributed under a license identical to that listed in the included docs/licenses/OpenSSL.txt file.

3. **Incompatibility with plain GPL software**: The license terms make DRAKVUF Sandbox incompatible with plain GPL software due to its special exceptions.

```mermaid
flowchart LR
    subgraph "License Interpretation"
        GPLv2["Base GPLv2\nLicense"]
        DSSpl["DRAKVUF Sandbox\nSpecial Exceptions"]
    end
    
    subgraph "What Constitutes Derivative Work"
        IntSrc["Integrates Source Code"]
        ReadData["Reads Data Files"]
        ExecParse["Executes & Parses Results"]
        PropInst["Proprietary Installer"]
        Links["Links to Libraries"]
        Helper["Executes Helper Programs"]
    end
    
    GPLv2 --> DSSpl
    DSSpl --> IntSrc
    DSSpl --> ReadData
    DSSpl --> ExecParse
    DSSpl --> PropInst
    DSSpl --> Links
    DSSpl --> Helper
    
    subgraph "Special Permissions"
        OpenSSL["OpenSSL Linking\nPermission"]
        AltLic["Alternative Licensing\nOptions"]
    end
    
    DSSpl --> OpenSSL
    DSSpl --> AltLic
```

Sources: [LICENSE:13-84](), [LICENSE:61-65]()

## Alternative Licensing

The license explicitly states that alternative licenses can be acquired for embedding DRAKVUF Sandbox technology into proprietary software, after obtaining consent from both authors (CERT Polska and Tamas K Lengyel).

For licensing inquiries, contacts are provided:
- DRAKVUF Sandbox team: drakvuf@cert.pl
- Tamas K Lengyel: tamas.k.lengyel@gmail.com

Sources: [LICENSE:17-20](), [LICENSE:80-90]()

## License Compliance Requirements

### Distribution Requirements

When distributing DRAKVUF Sandbox or derivative works, you must:

1. Include the original license terms
2. Provide the complete source code for the entire work
3. Maintain all copyright notices and attributions
4. Apply the same license terms to the entire derivative work
5. Include all special exceptions and clarifications

### Modification Requirements

When modifying DRAKVUF Sandbox:

1. Modified files must include prominent notices stating they were changed
2. The entire work must remain under the same license terms
3. Any interactive program must display appropriate copyright notices

Sources: [LICENSE:67-78](), [LICENSE:210-243]()

## Warranty Disclaimer and Liability Limitation

Like most open-source software, DRAKVUF Sandbox comes with:

1. **No warranty**: The software is provided "as is" without warranty of any kind
2. **No liability**: The copyright holders are not liable for damages arising from the use of the software

| Disclaimer Type | Description |
|-----------------|-------------|
| Warranty | No warranty of any kind, either expressed or implied |
| Fitness | No guarantees of merchantability or fitness for a particular purpose |
| Performance | All risk regarding quality and performance is with the user |
| Liability | No liability for damages, including general, special, incidental, or consequential damages |

Sources: [LICENSE:112-118](), [LICENSE:383-402]()

## Relationship with DRAKVUF License

DRAKVUF Sandbox incorporates DRAKVUF, which is a separate project with its own license. The license for DRAKVUF can be found at: https://github.com/tklengyel/drakvuf/blob/master/COPYING

```mermaid
flowchart TD
    subgraph "Project Structure"
        DrakSand["DRAKVUF Sandbox"]
        DrakCore["drakcore\n(Web UI & API)"]
        DrakRun["drakrun\n(Analysis Manager)"]
        DRAKVUF["DRAKVUF Engine"]
    end
    
    DrakSand --> DrakCore
    DrakSand --> DrakRun
    DrakRun --> DRAKVUF
    
    subgraph "License Application"
        DS_License["DRAKVUF Sandbox License\n(GPLv2 with exceptions)"]
        DV_License["DRAKVUF License"]
    end
    
    DrakSand --> DS_License
    DrakCore --> DS_License
    DrakRun --> DS_License
    DRAKVUF --> DV_License
```

Sources: [LICENSE:5-8]()

## Contributing to DRAKVUF Sandbox

When submitting changes to DRAKVUF Sandbox, contributors grant unlimited, non-exclusive right to reuse, modify, and relicense the code, unless specified otherwise. This is important for ensuring the project can continue to evolve and be integrated with other software.

To specify special license conditions for contributions, contributors must explicitly state those conditions when submitting their changes.

Sources: [LICENSE:102-110]()

## Documentation for License

The full license text can be found in the [LICENSE]() file in the root of the repository. Additionally, a reference to this license file is included in the [COPYING]() file.

Sources: [LICENSE:1-467](), [COPYING:1-6]()