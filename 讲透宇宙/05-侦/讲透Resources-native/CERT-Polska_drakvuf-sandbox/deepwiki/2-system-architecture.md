<!-- source: DeepWiki mcp.deepwiki.com · repo CERT-Polska/drakvuf-sandbox · page 2 System Architecture · fetched 2026-11-16 -->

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

