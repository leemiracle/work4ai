# Page: Cuckoo Sandbox Overview

# Cuckoo Sandbox Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.rst](README.rst)
- [appveyor.yml](appveyor.yml)
- [cuckoo/apps/apps.py](cuckoo/apps/apps.py)
- [cuckoo/common/config.py](cuckoo/common/config.py)
- [cuckoo/compat/config.py](cuckoo/compat/config.py)
- [cuckoo/core/init.py](cuckoo/core/init.py)
- [cuckoo/core/startup.py](cuckoo/core/startup.py)
- [cuckoo/main.py](cuckoo/main.py)
- [cuckoo/private/cwd/conf/cuckoo.conf](cuckoo/private/cwd/conf/cuckoo.conf)
- [cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py](cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py)
- [docs/CHANGELOG](docs/CHANGELOG)
- [docs/book/conf.py](docs/book/conf.py)
- [docs/book/development/code_style.rst](docs/book/development/code_style.rst)
- [docs/book/introduction/community.rst](docs/book/introduction/community.rst)
- [docs/book/introduction/index.rst](docs/book/introduction/index.rst)
- [docs/contributing.md](docs/contributing.md)
- [docs/issue_template.md](docs/issue_template.md)
- [docs/pull_request_template.md](docs/pull_request_template.md)
- [setup.py](setup.py)
- [stuff/patch_version.py](stuff/patch_version.py)
- [tests/files/conf/20c2_plain/cuckoo.conf](tests/files/conf/20c2_plain/cuckoo.conf)
- [tests/test_apps.py](tests/test_apps.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_startup.py](tests/test_startup.py)

</details>



This page provides a high-level overview of the Cuckoo Sandbox system, its architecture, and core components. Cuckoo Sandbox is an open-source automated malware analysis system that executes suspicious files in isolated environments and provides detailed analysis reports about their behavior.

## Purpose and Scope

Cuckoo Sandbox is designed to automate the process of malware analysis by providing:
- Isolated execution of suspicious files/URLs
- Detailed behavioral analysis and monitoring
- File and network traffic analysis
- API call monitoring and system changes tracking
- Comprehensive reporting

This document covers the overall architecture and main components of Cuckoo Sandbox. For detailed information about specific components, please refer to their respective wiki pages linked throughout this document.

Sources:
[README.rst:1-51]()
[setup.py:150-180]()

## System Architecture

Cuckoo Sandbox follows a modular architecture that separates concerns between various components, allowing for flexibility in deployment and extensibility through customizable modules.

### High-Level Architecture

**Cuckoo Sandbox Components Diagram**
```mermaid
graph TD
    subgraph "Frontend"
        WebUI["Web Interface"]
        API["REST API"]
    end
    
    subgraph "Core System"
        Database[(Database)]
        Scheduler["Scheduler"]
        Config["Configuration Manager"]
        Core["Cuckoo Core"]
        ResultServer["Result Server"]
    end
    
    subgraph "Analysis Environment"
        Machinery["Machinery Manager"]
        VirtualMachines["Virtual Machines"]
        Analyzer["Guest VM Analyzer"]
    end
    
    subgraph "Processing"
        Processing["Processing Modules"]
        Signatures["Signature Engine"]
        Reporting["Reporting Modules"]
    end
    
    WebUI --> API
    API --> Core
    Core --> Database
    Core --> Scheduler
    Core --> Config
    Scheduler --> Machinery
    Machinery --> VirtualMachines
    VirtualMachines --> Analyzer
    Analyzer --> ResultServer
    ResultServer --> Processing
    Processing --> Signatures
    Signatures --> Reporting
    Reporting --> WebUI
```

Sources:
[cuckoo/main.py:217-249]()
[cuckoo/core/startup.py:36-137]()
[cuckoo/apps/apps.py:218-242]()

## Core Components

### Cuckoo Core (`cuckoo/main.py`)

The core component serves as the central controller of the system, responsible for:
- Starting and stopping all subsystems
- Initializing the configuration
- Managing the database
- Coordinating between the scheduler and result server

```mermaid
graph TD
    Main["cuckoo_main()"] --> Init["cuckoo_init()"]
    Init --> CheckConfigs["check_configs()"]
    Init --> CheckVersion["check_version()"]
    Init --> InitModules["init_modules()"]
    Init --> InitTasks["init_tasks()"]
    Init --> InitYara["init_yara()"]
    Init --> InitBinaries["init_binaries()"]
    Init --> InitRooter["init_rooter()"]
    Init --> InitRouting["init_routing()"]
    
    Main --> CreateResultServer["ResultServer()"]
    Main --> CreateScheduler["Scheduler()"]
    Main --> StartScheduler["scheduler.start()"]
```

The core component is implemented in `cuckoo_main()` function in `cuckoo/main.py` which initializes all the required components and starts the analysis process.

Sources:
[cuckoo/main.py:217-249]()
[cuckoo/core/startup.py:36-137]()

### Database (`cuckoo/core/database.py`)

Cuckoo uses a SQL database (SQLite by default, but also supports PostgreSQL and MySQL) to store task information, analysis status, and basic results. The database schema includes tables for:
- Tasks (analysis jobs)
- Samples (submitted files)
- Machines (available VMs for analysis)
- Guests (information about guest VMs)

The Database class provides methods for storing and retrieving analysis tasks and their associated data.

Sources:
[cuckoo/core/database.py]()
[cuckoo/common/config.py:255-258]()

### Configuration Manager (`cuckoo/common/config.py`)

Cuckoo uses a configuration system based on INI-style config files located in the `conf/` directory. The main configuration files include:

| Configuration File | Purpose |
|-------------------|---------|
| `cuckoo.conf` | Main configuration settings |
| `auxiliary.conf` | Auxiliary services configuration |
| `machinery.conf` | VM management configuration |
| `memory.conf` | Memory analysis configuration |
| `processing.conf` | Processing modules configuration |
| `reporting.conf` | Reporting modules configuration |
| `routing.conf` | Network routing configuration |

The configuration is managed by the `Config` class which provides methods for reading and validating configuration options.

Sources:
[cuckoo/common/config.py:19-203]()
[cuckoo/core/startup.py:37-97]()

## Analysis Workflow

The following diagram illustrates the typical workflow of a sample analysis in Cuckoo Sandbox:

**Analysis Workflow Diagram**
```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web Interface"
    participant API as "REST API"
    participant DB as "Database"
    participant Scheduler
    participant Machinery as "Machinery Manager"
    participant VM as "Virtual Machine"
    participant Analyzer as "Guest Analyzer"
    participant ResultServer
    participant Processing
    participant Reporting

    User->>WebUI: Submit Sample
    WebUI->>API: Forward Request
    API->>DB: Create Task
    Scheduler->>DB: Fetch Pending Task
    Scheduler->>Machinery: Acquire Available VM
    Machinery->>VM: Prepare VM (Snapshot)
    Machinery->>VM: Start VM
    Scheduler->>VM: Upload Sample
    Scheduler->>Analyzer: Start Analysis
    
    loop During Analysis
        Analyzer->>ResultServer: Send Analysis Data
    end
    
    Analyzer->>ResultServer: Analysis Complete
    VM->>Machinery: Shutdown/Restore VM
    ResultServer->>Processing: Process Results
    Processing->>Signatures: Match Signatures
    Signatures->>Reporting: Generate Reports
    DB->>DB: Update Task Status
    User->>WebUI: View Results
```

Sources:
[cuckoo/main.py:217-249]()
[cuckoo/apps/apps.py:117-216]()
[cuckoo/apps/apps.py:218-346]()

## Key Subsystems

### Scheduler (`cuckoo/core/scheduler.py`)

The Scheduler is responsible for:
- Managing the queue of pending analysis tasks
- Allocating available VMs for analysis
- Monitoring running analyses and handling timeouts
- Cleaning up after analysis completion

The Scheduler works with the Machinery Manager to control virtual machines and assigns tasks to available machines based on task requirements and machine capabilities.

Sources:
[cuckoo/main.py:242-243]()

### Result Server (`cuckoo/core/resultserver.py`)

The Result Server:
- Listens for connections from analyzers running in guest VMs
- Receives analysis data (logs, screenshots, memory dumps, etc.)
- Stores the data for further processing
- Provides a communication channel between the guest VM and the host

```mermaid
graph LR
    RS["ResultServer"] -- "Listens on" --> Port["TCP/IP Socket"]
    Guest["Guest Analyzer"] -- "Sends data to" --> Port
    Port -- "Data received" --> RSH["ResultHandler"]
    RSH -- "Writes data to" --> Storage["Analysis Directory"]
```

Sources:
[cuckoo/main.py:241-242]()
[cuckoo/core/resultserver.py]()

### Machinery Manager

The Machinery Manager is an abstraction layer that interfaces with different virtualization technologies:

| Supported Platforms | Description |
|--------------------|-------------|
| VirtualBox | The default virtualization solution for Cuckoo |
| KVM/QEMU | Linux KVM hypervisor support |
| VMware | VMware Workstation/Fusion support |
| ESXi | VMware ESXi server support |
| XenServer | Citrix XenServer support |
| Physical machines | For analysis on physical hardware |
| Avd | Android Virtual Device support |

The Machinery Manager provides a unified interface for:
- Starting and stopping VMs
- Taking and restoring snapshots
- Managing VM network configuration
- Handling VM status monitoring

Sources:
[cuckoo/common/config.py:213-216]()
[cuckoo/common/config.py:270-293]()
[cuckoo/common/config.py:342-370]()
[cuckoo/common/config.py:372-392]()
[cuckoo/common/config.py:394-413]()

### Processing Modules

Processing modules extract and analyze data collected during the analysis:

| Module | Purpose |
|--------|---------|
| Behavior | Analyzes API calls and process behavior |
| Memory | Analyzes memory dumps using Volatility |
| Network | Analyzes network traffic |
| Static | Performs static analysis of the sample |
| Strings | Extracts strings from the sample |
| Dropped | Analyzes files dropped by the malware |
| Screenshots | Processes screenshots taken during analysis |
| VirusTotal | Queries VirusTotal for sample information |

Sources:
[cuckoo/common/config.py:533-652]()
[cuckoo/apps/apps.py:218-242]()

### Signature Engine

The Signature Engine:
- Takes processing results as input
- Matches patterns of malicious behavior using signatures
- Assigns scores to detected behaviors
- Contributes to the overall maliciousness score

Signatures are Python modules that define patterns of suspicious behavior, such as known malware characteristics, evasion techniques, or suspicious API call sequences.

Sources:
[cuckoo/core/startup.py:288-289]()
[cuckoo/apps/apps.py:219-220]()

### Reporting Modules

Reporting modules generate reports in various formats:

| Module | Description |
|--------|-------------|
| JSON | JSON report (the default and most complete) |
| HTML | HTML report with visualizations |
| MongoDB | Stores analysis results in MongoDB |
| ElasticSearch | Indexes results in ElasticSearch |
| MAEC | Malware Attribute Enumeration and Characterization format |
| MISP | Shares IOCs with MISP threat intelligence platform |

Sources:
[cuckoo/common/config.py:736-799]()
[cuckoo/apps/apps.py:220-221]()

## Distributed Architecture

For high-volume deployments, Cuckoo provides a distributed architecture:

**Distributed Architecture Diagram**
```mermaid
graph TD
    subgraph "Distributed Server"
        DServer["Distributed Server"] 
        DWeb["Distributed Web Interface"]
        DApi["Distributed REST API"]
    end
    
    subgraph "Node 1"
        Node1["Cuckoo Instance"]
        ApiNode1["REST API"]
        Node1VM["Analysis VMs"]
    end
    
    subgraph "Node 2"
        Node2["Cuckoo Instance"]
        ApiNode2["REST API"]
        Node2VM["Analysis VMs"]
    end
    
    DServer --> DWeb
    DServer --> DApi
    
    DServer -- "Distributes tasks" --> ApiNode1
    DServer -- "Distributes tasks" --> ApiNode2
    
    ApiNode1 -- "Manages" --> Node1
    ApiNode2 -- "Manages" --> Node2
    
    Node1 -- "Controls" --> Node1VM
    Node2 -- "Controls" --> Node2VM
```

The distributed architecture allows:
- Distribution of analysis tasks across multiple Cuckoo nodes
- Centralized task submission and report retrieval
- Improved scalability and throughput
- Load balancing across nodes

Sources:
[cuckoo/main.py:752-819]()
[cuckoo/common/config.py:222-231]()

## Auxiliary Modules

Auxiliary modules provide additional functionality:

| Module | Purpose |
|--------|---------|
| Sniffer | Captures network traffic during analysis |
| MITM | Man-in-the-middle proxy for SSL/TLS inspection |
| Services | Services like honeyd for simulating network services |
| Reboot | Supports reboot analysis for multi-stage malware |

Sources:
[cuckoo/common/config.py:296-341]()

## Web Interface and APIs

Cuckoo provides a web interface and REST API for interacting with the system:

- **Web Interface**: Django-based interface for submitting samples and viewing reports
- **REST API**: Allows programmatic interaction with Cuckoo for integration with other tools

```mermaid
graph TD
    subgraph "Frontend"
        Web["Django Web Interface"] 
        RestAPI["REST API"]
    end
    
    subgraph "Backend"
        DB[(Database)]
        Storage["Analysis Storage"]
    end
    
    Web -- "Interacts with" --> RestAPI
    User["User"] -- "Access" --> Web
    ThirdParty["Third-party Tools"] -- "API Calls" --> RestAPI
    RestAPI -- "Queries" --> DB
    RestAPI -- "Reads from" --> Storage
```

Sources:
[cuckoo/main.py:480-538]()
[cuckoo/main.py:575-660]()

## Technology Stack

Cuckoo Sandbox is built using various technologies:

| Component | Technologies |
|-----------|--------------|
| Core | Python 2.7 |
| Database | SQLite, PostgreSQL, MySQL |
| Web Interface | Django, jQuery, Bootstrap |
| API | Flask |
| Report Storage | MongoDB, ElasticSearch |
| Virtualization | VirtualBox, KVM, VMware, etc. |
| Network | tcpdump, mitmdump, Suricata, Snort |
| Analysis Tools | Volatility, Yara, ssdeep, pefile |

Sources:
[setup.py:187-242]()
[appveyor.yml:1-57]()
[.travis.yml:1-108]()

## Versioning and Updates

Cuckoo follows semantic versioning and periodically checks for updates to ensure the latest features and security fixes are available. The system can be updated through the standard Git mechanisms or through the community updates feature that fetches the latest signatures and modules.

Sources:
[cuckoo/core/startup.py:99-221]()
[cuckoo/apps/apps.py:39-100]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/analyzer.py](analyzer/windows/analyzer.py)
- [analyzer/windows/lib/api/process.py](analyzer/windows/lib/api/process.py)
- [analyzer/windows/lib/api/screenshot.py](analyzer/windows/lib/api/screenshot.py)
- [analyzer/windows/lib/common/abstracts.py](analyzer/windows/lib/common/abstracts.py)
- [analyzer/windows/lib/common/constants.py](analyzer/windows/lib/common/constants.py)
- [analyzer/windows/lib/common/exceptions.py](analyzer/windows/lib/common/exceptions.py)
- [analyzer/windows/lib/core/packages.py](analyzer/windows/lib/core/packages.py)
- [analyzer/windows/lib/core/privileges.py](analyzer/windows/lib/core/privileges.py)
- [analyzer/windows/lib/core/startup.py](analyzer/windows/lib/core/startup.py)
- [cuckoo/apps/apps.py](cuckoo/apps/apps.py)
- [cuckoo/common/config.py](cuckoo/common/config.py)
- [cuckoo/compat/config.py](cuckoo/compat/config.py)
- [cuckoo/core/init.py](cuckoo/core/init.py)
- [cuckoo/core/startup.py](cuckoo/core/startup.py)
- [cuckoo/main.py](cuckoo/main.py)
- [cuckoo/private/cwd/conf/cuckoo.conf](cuckoo/private/cwd/conf/cuckoo.conf)
- [cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py](cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py)
- [docs/CHANGELOG](docs/CHANGELOG)
- [docs/book/conf.py](docs/book/conf.py)
- [setup.py](setup.py)
- [tests/files/conf/20c2_plain/cuckoo.conf](tests/files/conf/20c2_plain/cuckoo.conf)
- [tests/test_apps.py](tests/test_apps.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_startup.py](tests/test_startup.py)

</details>



This document provides a detailed overview of the Cuckoo Sandbox architecture, explaining its core components and how they interact with each other. The architecture is designed to facilitate automated malware analysis through a modular, extensible framework.

## High-Level Architecture Overview

Cuckoo Sandbox follows a distributed client-server architecture built around several key components that work together to analyze malicious files. The following diagram illustrates the high-level architecture and major components:

```mermaid
graph TB
    subgraph "Host Machine"
        subgraph "Core System"
            CoreProcess["Cuckoo Core Process"]
            DB[(Database)]
            ResultServer["Result Server"]
            Scheduler["Scheduler"]
        end
        
        subgraph "Virtual Machine Management"
            Machinery["Machinery Manager"]
        end
        
        subgraph "Post-Processing"
            Processing["Processing Modules"]
            Signatures["Signature Engine"]
            Reporting["Reporting Modules"]
        end
        
        subgraph "Interfaces"
            WebUI["Web Interface"]
            API["REST API"]
            CLI["Command Line Interface"]
        end
    end
    
    subgraph "Guest Machines"
        Monitor["Monitor/Injector"]
        Analyzer["Analyzer"]
        Agent["Cuckoo Agent"]
    end
    
    CLI --> CoreProcess
    WebUI --> API
    API --> CoreProcess
    CoreProcess --> DB
    CoreProcess --> Scheduler
    CoreProcess --> ResultServer
    Scheduler --> Machinery
    Machinery --> Agent
    Agent --> Analyzer
    Analyzer --> Monitor
    Monitor --> ResultServer
    ResultServer --> Processing
    Processing --> Signatures
    Signatures --> Reporting
    Reporting --> DB
```

Sources: [cuckoo/main.py:217-296](), [analyzer/windows/analyzer.py:414-473](), [cuckoo/core/startup.py:53-97]()

## Core Components

### Cuckoo Core Process

The Cuckoo Core process is the central orchestrator of the entire system. It initializes all required components, manages the analysis lifecycle, and coordinates between various subsystems.

Key functions:
- System initialization and configuration loading
- Task scheduling and management
- Coordination between components
- Handling of analysis results

The Core Process manages a configurable number of analyses before shutting down to prevent memory leaks:

```python
# Maximum number of analyses before shutdown
max_analysis_count = config("cuckoo:cuckoo:max_analysis_count")
```

Sources: [cuckoo/main.py:217-249](), [cuckoo/core/startup.py:53-97]()

### Database

The Database component stores all information about scheduled, ongoing, and completed analyses. It tracks:
- Analysis tasks and their statuses
- Virtual machine allocations
- Sample information
- Analysis results references

Cuckoo uses SQLAlchemy as its ORM and supports multiple database backends including SQLite (default), PostgreSQL, and MySQL.

Sources: [cuckoo/core/startup.py:239-261](), [cuckoo/common/config.py:255-258]()

### Scheduler

The Scheduler manages the analysis queue and assigns tasks to available virtual machines. It:
- Maintains the task queue
- Tracks virtual machine status
- Allocates appropriate VMs based on analysis requirements
- Handles timeouts and failures

```mermaid
stateDiagram-v2
    [*] --> Pending: Task added to queue
    Pending --> Running: VM allocated and analysis started
    Running --> Completed: Analysis finishes successfully
    Running --> Failed: Analysis fails
    Completed --> Processed: Results processed
    Processed --> Reported: Report generated
    Reported --> [*]
    Failed --> [*]
```

Sources: [cuckoo/main.py:242-249](), [cuckoo/core/startup.py:239-261]()

### Result Server

The Result Server is a critical component that receives and stores analysis data from the guest machines. It:
- Listens for connections from the Analyzer component
- Receives files, logs, and screenshots generated during analysis
- Stores the collected data for further processing

```python
# Initialize and start the Result Server
rs = ResultServer()
```

Sources: [cuckoo/main.py:241](), [cuckoo/common/config.py:243-249]()

## Virtual Machine Management

### Machinery Manager

The Machinery Manager abstracts the interaction with different virtualization technologies. Cuckoo supports multiple virtualization platforms:
- VirtualBox (default)
- VMware
- KVM
- XenServer
- ESXi
- Physical machines

The Machinery Manager handles:
- Starting and stopping virtual machines
- Restoring snapshots
- Network configuration
- VM status monitoring

Sources: [cuckoo/common/config.py:212-227](), [cuckoo/core/startup.py:76-77]()

## Guest Components

### Analyzer

The Analyzer is the main component that runs inside the guest virtual machine. It:
- Executes the malware sample
- Monitors system behavior
- Collects behavioral data
- Forwards results to the Result Server

The Analyzer selects and runs appropriate analysis packages based on the file type:

```python
# If no analysis package was specified at submission, try to detect automatically
if not self.config.package:
    log.debug("No analysis package specified, trying to detect it automagically.")
    if self.config.category == "file":
        package = choose_package(self.config.file_type, self.config.file_name,
                                self.config.pe_exports.split(","))
    else:
        package = "ie"  # Default for URLs
```

Sources: [analyzer/windows/analyzer.py:414-473](), [analyzer/windows/analyzer.py:526-567](), [analyzer/windows/lib/core/packages.py:20-82]()

### Monitor/Injector

The Monitor (also known as Cuckoo Monitor) is a DLL that gets injected into processes to intercept API calls. It:
- Hooks various Windows API functions
- Logs function calls, parameters, and return values
- Captures network traffic, file operations, registry changes, etc.
- Sends the collected data to the Analyzer

Sources: [analyzer/windows/lib/api/process.py:108-196](), [analyzer/windows/lib/api/process.py:418-446]()

### Cuckoo Agent

The Cuckoo Agent is a small service running inside the guest VM that:
- Provides a communication channel between the host and guest
- Receives commands from the Machinery Manager
- Executes instructions like starting the Analyzer
- Handles file uploads and downloads

Sources: [analyzer/windows/analyzer.py:455-473]()

## Analysis Workflow

The following sequence diagram illustrates the typical workflow of a sample analysis:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web Interface/API"
    participant Core as "Cuckoo Core"
    participant DB as "Database"
    participant Scheduler
    participant Machinery as "Machinery Manager"
    participant VM as "Virtual Machine"
    participant Agent as "Cuckoo Agent"
    participant Analyzer
    participant Monitor as "Monitor DLL"
    participant ResultServer as "Result Server"
    participant Processing as "Processing Modules"
    participant Signatures as "Signature Engine"
    participant Reporting as "Reporting Modules"

    User->>WebUI: Submit Sample
    WebUI->>Core: Create Task
    Core->>DB: Add Task
    Core->>Scheduler: Schedule Task
    
    Scheduler->>DB: Get Available VM
    DB->>Scheduler: Return VM Info
    Scheduler->>Machinery: Start VM
    Machinery->>VM: Power On & Restore Snapshot
    
    Machinery->>Agent: Connect
    Machinery->>Agent: Upload Sample
    Agent->>Analyzer: Start Analysis
    
    Analyzer->>Monitor: Inject Monitor into Target
    Monitor->>Analyzer: Log API Calls
    
    loop During Analysis
        Monitor->>ResultServer: Stream Results
    end
    
    Analyzer->>ResultServer: Send Dumps & Logs
    ResultServer->>Core: Analysis Complete
    
    Core->>Processing: Process Results
    Processing->>Signatures: Match Signatures
    Signatures->>Reporting: Generate Reports
    Reporting->>DB: Store Reports
    
    Core->>Machinery: Stop VM
    Machinery->>VM: Power Off VM
    
    WebUI->>DB: Query Results
    WebUI->>User: Display Analysis Report
```

Sources: [cuckoo/main.py:217-249](), [analyzer/windows/analyzer.py:526-796](), [cuckoo/apps/apps.py:219-242]()

## Post-Processing System

### Processing Modules

Processing modules extract and analyze raw data collected during the analysis. They include:
- Behavioral analysis (process activities, API calls)
- Network traffic analysis
- Static file analysis
- Memory analysis (when enabled)
- Dropped files analysis

Sources: [cuckoo/apps/apps.py:219-242]()

### Signature Engine

The Signature Engine runs detection rules against processed data to identify malicious patterns. Signatures are written in Python and can match various behaviors:
- API call patterns
- File operations
- Network traffic
- Registry modifications
- Process behavior

Sources: [cuckoo/core/startup.py:286-289]()

### Reporting Modules

Reporting modules format and present the analysis results in various ways:
- HTML reports
- JSON data
- MAEC reports
- MongoDB storage
- ElasticSearch indexing

Sources: [cuckoo/apps/apps.py:219-242]()

## Component Initialization and Configuration

The following diagram shows how Cuckoo initializes its components during startup:

```mermaid
graph TD
    Start["Main Entry Point"] --> CheckConfigs["Check Configuration Files"]
    CheckConfigs --> CheckVersion["Check Cuckoo Version"]
    CheckVersion --> InitLogging["Initialize Logging"]
    InitLogging --> InitDB["Connect to Database"]
    InitDB --> LoadSignatures["Load Signatures"]
    LoadSignatures --> InitModules["Initialize Modules"]
    InitModules --> InitTasks["Initialize Tasks"]
    InitTasks --> InitYara["Initialize Yara Rules"]
    InitYara --> InitBinaries["Initialize Binaries"]
    InitBinaries --> InitRooter["Initialize Rooter"]
    InitRooter --> InitRouting["Initialize Routing"]
    InitRouting --> StartResultServer["Start Result Server"]
    StartResultServer --> StartScheduler["Start Scheduler"]
    StartScheduler --> MainLoop["Enter Main Loop"]
```

Sources: [cuckoo/main.py:128-196](), [cuckoo/core/startup.py:53-97](), [cuckoo/core/startup.py:262-290]()

## Configuration System

Cuckoo uses a hierarchical configuration system stored in INI files. The main configuration components are:

| Configuration File | Purpose |
|--------------------|---------|
| cuckoo.conf | Main configuration of Cuckoo |
| auxiliary.conf | Configuration for auxiliary modules |
| machinery/*.conf | Configuration for virtualization backends |
| memory.conf | Configuration for memory analysis |
| processing.conf | Configuration for processing modules |
| reporting.conf | Configuration for reporting modules |
| routing.conf | Configuration for network routing |

The configuration system uses a type checking system to validate settings:

```python
# Configuration example from configuration file
c["cuckoo"]["cuckoo"]["version_check"] = True
c["cuckoo"]["cuckoo"]["memory_dump"] = False
c["cuckoo"]["processing"]["analysis_size_limit"] = 128 * 1024 * 1024
c["cuckoo"]["resultserver"]["ip"] = "192.168.56.1"
c["cuckoo"]["resultserver"]["port"] = 2042
```

Sources: [cuckoo/common/config.py:203-512](), [cuckoo/core/startup.py:37-52]()

## Package and Modules System

Cuckoo utilizes a modular design with several types of pluggable components:

### Analysis Packages

Analysis packages handle specific file types and execute them properly in the guest environment. Examples include:
- exe (executable files)
- dll (dynamic link libraries)
- doc (Microsoft Word documents)
- pdf (PDF documents)
- zip (archive files)
- python (Python scripts)
- js (JavaScript files)

The package selection is handled automatically based on file type:

```python
def choose_package(file_type, file_name, exports):
    """Choose analysis package due to file type and file extension."""
    if "DLL" in file_type:
        if file_name.endswith(".cpl"):
            return "cpl"
        elif has_com_exports(exports):
            return "com"
        else:
            return "dll"
    elif "PE32" in file_type or "MS-DOS" in file_type:
        return "exe"
    elif "PDF" in file_type or file_name.endswith(".pdf"):
        return "pdf"
    # ... more file types
```

Sources: [analyzer/windows/lib/core/packages.py:20-82](), [analyzer/windows/lib/common/abstracts.py:15-187]()

### Auxiliary Modules

Auxiliary modules provide additional functionality during analysis:
- Network traffic capture
- Human behavior simulation
- Man-in-the-middle (MITM) proxy
- Services (like honeyd)

Sources: [analyzer/windows/lib/common/abstracts.py:189-201]()

## Error Handling and Logging

Cuckoo implements a comprehensive logging system:
- Console logging for interactive use
- File-based logging for persistent records
- Task-specific logging for detailed analysis records

```python
def init_logging(level):
    """Initialize logging."""
    logging.getLogger().setLevel(logging.DEBUG)
    init_logger("cuckoo.log", level)
    init_logger("cuckoo.json")
    init_logger("task")
```

Sources: [cuckoo/core/startup.py:223-238](), [analyzer/windows/lib/core/startup.py:15-35]()

## Distributed Architecture

For scalability, Cuckoo supports a distributed architecture where multiple Cuckoo nodes process samples coordinated by a central server:

```mermaid
graph TD
    subgraph "Distributed Server"
        DAPI["Distributed API"]
        DDB[(Distributed Database)]
        DScheduler["Distributed Scheduler"]
    end
    
    subgraph "Cuckoo Node 1"
        API1["REST API"]
        Node1["Cuckoo Instance"]
        VM1["Analysis VMs"]
    end
    
    subgraph "Cuckoo Node 2"
        API2["REST API"]
        Node2["Cuckoo Instance"]
        VM2["Analysis VMs"]
    end
    
    subgraph "Cuckoo Node 3"
        API3["REST API"]
        Node3["Cuckoo Instance"]
        VM3["Analysis VMs"]
    end
    
    User["User/Submitter"] --> DAPI
    DAPI --> DDB
    DScheduler --> DDB
    
    DScheduler --> API1
    DScheduler --> API2
    DScheduler --> API3
    
    API1 --> Node1
    API2 --> Node2
    API3 --> Node3
    
    Node1 --> VM1
    Node2 --> VM2
    Node3 --> VM3
    
    Node1 -- "Results" --> DDB
    Node2 -- "Results" --> DDB
    Node3 -- "Results" --> DDB
```

Sources: [cuckoo/main.py:752-818]()

## Conclusion

Cuckoo Sandbox employs a modular, distributed architecture designed for automated malware analysis. Its design enables:

1. Isolated execution of malicious samples
2. Detailed behavioral analysis
3. Automated signature matching
4. Flexible reporting formats
5. Scalability through distributed processing

This architecture allows Cuckoo to be both powerful for advanced users and accessible for basic analysis needs, with extensibility at its core through the plugin-based module system.

---

# Page: Key Terminology

# Key Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/apps/apps.py](cuckoo/apps/apps.py)
- [cuckoo/common/abstracts.py](cuckoo/common/abstracts.py)
- [cuckoo/common/config.py](cuckoo/common/config.py)
- [cuckoo/common/objects.py](cuckoo/common/objects.py)
- [cuckoo/compat/config.py](cuckoo/compat/config.py)
- [cuckoo/core/init.py](cuckoo/core/init.py)
- [cuckoo/core/plugins.py](cuckoo/core/plugins.py)
- [cuckoo/core/startup.py](cuckoo/core/startup.py)
- [cuckoo/main.py](cuckoo/main.py)
- [cuckoo/private/cwd/conf/cuckoo.conf](cuckoo/private/cwd/conf/cuckoo.conf)
- [cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py](cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py)
- [cuckoo/processing/memory.py](cuckoo/processing/memory.py)
- [cuckoo/processing/network.py](cuckoo/processing/network.py)
- [cuckoo/processing/screenshots.py](cuckoo/processing/screenshots.py)
- [cuckoo/processing/static.py](cuckoo/processing/static.py)
- [docs/CHANGELOG](docs/CHANGELOG)
- [docs/book/conf.py](docs/book/conf.py)
- [setup.py](setup.py)
- [tests/files/conf/20c2_plain/cuckoo.conf](tests/files/conf/20c2_plain/cuckoo.conf)
- [tests/files/pdf-endianerror.pdf](tests/files/pdf-endianerror.pdf)
- [tests/files/pdf_attach.pdf](tests/files/pdf_attach.pdf)
- [tests/test_apps.py](tests/test_apps.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_objects.py](tests/test_objects.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_signatures.py](tests/test_signatures.py)
- [tests/test_startup.py](tests/test_startup.py)

</details>



This page provides definitions and explanations of the key terms and concepts used throughout Cuckoo Sandbox. Understanding these terms is essential for developers and users working with Cuckoo. For information about usage and configuration, see [Configuration System](#2.1).

## Core Concepts

### Cuckoo Working Directory (CWD)

The Cuckoo Working Directory (CWD) is the base directory containing all Cuckoo configuration files, analysis results, and other necessary data. The CWD is separated from the installation directory to allow multiple Cuckoo instances on the same system.

```mermaid
flowchart TD
    subgraph "Cuckoo Working Directory (CWD)"
        config["conf/ - Configuration files"]
        storage["storage/ - Analysis results"]
        logs["log/ - Log files"]
        pidfiles["pidfiles/ - PID tracking"]
        monitor["monitor/ - Analysis binaries"]
        yara["yara/ - YARA rules"]
    end
```

Sources: [cuckoo/main.py:43-93](), [cuckoo/main.py:259-274]()

### Task

A task represents a single analysis job in Cuckoo. Each task has a unique ID, analysis target (file or URL), package information, and various configuration options.

```mermaid
flowchart TD
    subgraph "Task Structure"
        taskid["Task ID"]
        category["Category (file/url)"]
        target["Target (file path/URL)"]
        package["Analysis Package"]
        options["Options"]
        custom["Custom information"]
        priority["Priority"]
        machine["Target Machine"]
        status["Status"]
    end
```

Sources: [cuckoo/apps/apps.py:117-137](), [cuckoo/main.py:351-387]()

### Analysis

An analysis refers to the complete process of examining a sample, from submission to reporting. It includes executing the sample in a controlled environment, monitoring its behavior, and generating reports.

```mermaid
sequenceDiagram
    participant User
    participant Core as "Cuckoo Core"
    participant VM as "Virtual Machine"
    participant Processing as "Processing Modules"
    participant Reporting as "Reporting Modules"

    User->>Core: Submit Sample
    Core->>VM: Prepare Environment
    Core->>VM: Execute Sample
    VM->>Core: Collect Behavior Data
    Core->>Processing: Process Raw Data
    Processing->>Reporting: Generate Reports
    Reporting->>User: Provide Results
```

Sources: [cuckoo/apps/apps.py:218-242](), [cuckoo/main.py:217-249]()

### Machinery

Machinery refers to the virtualization or containment technology used to execute samples. Cuckoo supports multiple machinery backends including VirtualBox, KVM, VMware, and others.

```mermaid
flowchart LR
    subgraph "Machinery Manager"
        direction TB
        mm["MachineryManager"]
        vbox["VirtualBox"]
        kvm["KVM"]
        vmware["VMware"]
        esx["ESX"]
        physical["Physical"]
    end
    
    mm --- vbox
    mm --- kvm
    mm --- vmware
    mm --- esx
    mm --- physical
```

Sources: [cuckoo/common/abstracts.py:147-266](), [cuckoo/common/config.py:270-287](), [cuckoo/core/init.py:13-15]()

## System Components

### Analyzer

The analyzer is the component that runs inside the guest environment. It manages the execution of the malware sample and collects behavioral data.

```mermaid
flowchart TD
    subgraph "Guest VM"
        direction TB
        analyzer["Analyzer"]
        monitor["Monitor/DLL"]
        agent["Cuckoo Agent"]
        sample["Malware Sample"]
    end
    
    analyzer -->|"Controls"| sample
    analyzer -->|"Communicates with"| monitor
    analyzer -->|"Uses"| agent
    agent -->|"Sends data to"| resultserver["ResultServer (Host)"]
```

Sources: [cuckoo/common/abstracts.py:590-827]()

### Result Server

The Result Server is a service running on the host that receives and stores data sent from the analyzer during analysis.

```mermaid
flowchart LR
    subgraph "Host"
        direction TB
        resultserver["ResultServer"]
        storage["Storage"]
    end
    
    subgraph "Guest VM"
        direction TB
        agent["Cuckoo Agent"]
        analyzer["Analyzer"]
    end
    
    agent -->|"Sends analysis data"| resultserver
    resultserver -->|"Stores data"| storage
    analyzer -->|"Communicates through"| agent
```

Sources: [cuckoo/core/startup.py:240-241](), [cuckoo/common/config.py:243-249]()

### Processing Modules

Processing modules analyze the raw data collected during an analysis to extract meaningful information. Examples include behavior analysis, network traffic analysis, and static file analysis.

```mermaid
flowchart TD
    subgraph "Processing Modules"
        direction TB
        behavior["Behavior Analysis"]
        network["Network Analysis"]
        static["Static Analysis"]
        memory["Memory Analysis"]
        strings["Strings Extraction"]
        virustotal["VirusTotal Integration"]
    end
    
    rawdata["Raw Analysis Data"] --> behavior
    rawdata --> network
    rawdata --> static
    rawdata --> memory
    rawdata --> strings
    rawdata --> virustotal
    
    behavior --> results["Analysis Results"]
    network --> results
    static --> results
    memory --> results
    strings --> results
    virustotal --> results
```

Sources: [cuckoo/core/plugins.py:339-377](), [cuckoo/processing/static.py:57-144](), [cuckoo/processing/network.py:40-96]()

### Signatures

Signatures are detection rules that identify specific malicious behaviors in the analysis results. They help categorize and identify known malware patterns.

```mermaid
flowchart LR
    subgraph "Signature Engine"
        direction TB
        runner["RunSignatures"]
        engine["Signature Engine"]
        sigs["Signature Collection"]
    end
    
    results["Analysis Results"] --> runner
    runner --> engine
    engine -->|"Matches against"| sigs
    engine --> report["Signature Matches"]
```

Sources: [cuckoo/core/plugins.py:554-690]()

### Reporting Modules

Reporting modules generate various output formats from the analysis results. Examples include JSON reports, HTML reports, and database storage.

```mermaid
flowchart TD
    subgraph "Reporting Modules"
        direction TB
        json["JSON Report"]
        mongodb["MongoDB Storage"]
        elasticsearch["ElasticSearch"]
        html["HTML Report"]
        maec["MAEC Report"]
    end
    
    results["Analysis Results"] --> json
    results --> mongodb
    results --> elasticsearch
    results --> html
    results --> maec
```

Sources: [cuckoo/core/plugins.py:693-758](), [cuckoo/common/config.py:736-805]()

## Virtualization Concepts

### Virtual Machine

A Virtual Machine (VM) is a sandboxed environment where malware is executed safely for analysis. Cuckoo supports various VM backends through its machinery modules.

```mermaid
flowchart TD
    subgraph "Virtual Machine"
        direction TB
        os["Guest Operating System"]
        analyzer["Cuckoo Analyzer"]
        agent["Cuckoo Agent"]
        monitor["Monitoring Components"]
    end
    
    host["Host System"] -->|"Manages"| vm["Virtual Machine"]
    vm --- os
    os --- analyzer
    os --- agent
    os --- monitor
```

Sources: [cuckoo/common/abstracts.py:267-589]()

### Snapshot

A Snapshot is a saved state of a virtual machine that can be quickly restored between analyses to ensure a clean environment for each task.

```mermaid
flowchart LR
    subgraph "Analysis Lifecycle"
        direction TB
        start["Start Analysis"]
        restore["Restore Snapshot"]
        execute["Execute Sample"]
        collect["Collect Data"]
        end["End Analysis"]
    end
    
    start --> restore
    restore --> execute
    execute --> collect
    collect --> end
    end -->|"Next Analysis"| restore
```

Sources: [cuckoo/common/config.py:278-287]()

## Networking Components

### Rooter

Rooter is a service that handles network operations requiring elevated privileges, such as setting up routing, network address translation (NAT), and traffic forwarding.

```mermaid
flowchart TD
    subgraph "Rooter"
        direction TB
        socket["Unix Socket"]
        routing["Routing Operations"]
        nat["NAT Configuration"]
        forwarding["Traffic Forwarding"]
    end
    
    cuckoo["Cuckoo Core"] -->|"Communicates via"| socket
    socket --> routing
    socket --> nat
    socket --> forwarding
```

Sources: [cuckoo/core/startup.py:387-436](), [cuckoo/main.py:456-491]()

### Network Analysis

Network analysis involves capturing and analyzing network traffic generated during malware execution. This includes HTTP, DNS, TCP/UDP connections, and other network protocols.

```mermaid
flowchart TD
    subgraph "Network Analysis"
        direction TB
        pcap["PCAP Capture"]
        http["HTTP Analysis"]
        dns["DNS Analysis"]
        tcp["TCP Connections"]
        udp["UDP Connections"]
        suricata["Suricata Integration"]
    end
    
    traffic["Network Traffic"] --> pcap
    pcap --> http
    pcap --> dns
    pcap --> tcp
    pcap --> udp
    pcap --> suricata
```

Sources: [cuckoo/processing/network.py:40-96](), [cuckoo/common/config.py:296-305]()

## Special Features

### Distributed Cuckoo

Distributed Cuckoo is a system for scaling Cuckoo Sandbox across multiple machines, allowing for increased analysis throughput.

```mermaid
flowchart LR
    subgraph "Distributed System"
        direction TB
        server["Distributed Server"]
        api["API"]
        dashboard["Dashboard"]
    end
    
    subgraph "Worker Nodes"
        direction TB
        node1["Cuckoo Node 1"]
        node2["Cuckoo Node 2"]
        node3["Cuckoo Node 3"]
    end
    
    clients["Clients"] --> api
    api --> server
    server --> dashboard
    server -->|"Distributes tasks"| node1
    server -->|"Distributes tasks"| node2
    server -->|"Distributes tasks"| node3
```

Sources: [cuckoo/main.py:752-804](), [cuckoo/apps/apps.py:321-346]()

### Community Repository

The Community Repository is a collection of additional modules, signatures, and configurations maintained by the Cuckoo community. It can be easily integrated into an existing Cuckoo installation.

```mermaid
flowchart TD
    subgraph "Community Repository"
        direction TB
        signatures["Signatures"]
        monitor["Monitor Binaries"]
        yara["YARA Rules"]
        agent["Agent Binaries"]
        analyzer["Analyzer Components"]
    end
    
    fetch["fetch_community()"] -->|"Downloads"| repo["Community GitHub Repo"]
    repo --> signatures
    repo --> monitor
    repo --> yara
    repo --> agent
    repo --> analyzer
    
    signatures -->|"Adds to"| cuckoo["Cuckoo Installation"]
    monitor -->|"Adds to"| cuckoo
    yara -->|"Adds to"| cuckoo
    agent -->|"Adds to"| cuckoo
    analyzer -->|"Adds to"| cuckoo
```

Sources: [cuckoo/apps/apps.py:41-100](), [cuckoo/main.py:328-349]()

## Database Terminology

### Task Status

Tasks in Cuckoo go through various states during their lifecycle, represented by status values in the database.

| Status | Description |
|--------|-------------|
| pending | Task is waiting to be processed |
| running | Task is currently being analyzed |
| completed | Analysis has completed successfully |
| reported | Analysis has been processed and reports generated |
| recovered | Task was recovered from an unexpected state |
| failed_analysis | Analysis failed to complete |
| failed_processing | Processing of results failed |

Sources: [cuckoo/core/database.py](), [cuckoo/apps/apps.py:243-269](), [cuckoo/core/startup.py:239-261]()

### Analysis Categories

Cuckoo supports different types of analyses based on the target type.

| Category | Description |
|----------|-------------|
| file | Analysis of a file sample |
| url | Analysis of a web URL |
| archive | Analysis of an archive containing multiple files |
| baseline | A baseline analysis for comparison purposes |
| service | A service-specific analysis |

Sources: [cuckoo/apps/apps.py:117-137](), [cuckoo/main.py:351-387]()

## Configuration System

### Configuration Files

Cuckoo uses multiple configuration files to control different aspects of the system.

| Configuration File | Purpose |
|-------------------|---------|
| cuckoo.conf | Main configuration for Cuckoo core |
| auxiliary.conf | Configuration for auxiliary modules |
| machinery.conf | Configuration for virtualization backend |
| processing.conf | Configuration for processing modules |
| reporting.conf | Configuration for reporting modules |
| routing.conf | Configuration for network routing |
| memory.conf | Configuration for memory analysis |

Sources: [cuckoo/common/config.py:206-802](), [cuckoo/core/startup.py:53-97]()

### Configuration Types

Cuckoo's configuration system uses various types for configuration values.

| Type | Description |
|------|-------------|
| Int | Integer values |
| String | String values |
| Path | Filesystem paths |
| Boolean | Boolean (yes/no) values |
| UUID | Universally unique identifiers |
| List | Lists of values |

Sources: [cuckoo/common/config.py:21-202]()

This comprehensive list of key terms should provide a solid foundation for understanding the Cuckoo Sandbox codebase and architecture.

---

# Page: Core System

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/apps/__init__.py](cuckoo/apps/__init__.py)
- [cuckoo/apps/apps.py](cuckoo/apps/apps.py)
- [cuckoo/apps/rooter.py](cuckoo/apps/rooter.py)
- [cuckoo/common/config.py](cuckoo/common/config.py)
- [cuckoo/common/netlog.py](cuckoo/common/netlog.py)
- [cuckoo/compat/config.py](cuckoo/compat/config.py)
- [cuckoo/core/init.py](cuckoo/core/init.py)
- [cuckoo/core/resultserver.py](cuckoo/core/resultserver.py)
- [cuckoo/core/rooter.py](cuckoo/core/rooter.py)
- [cuckoo/core/scheduler.py](cuckoo/core/scheduler.py)
- [cuckoo/core/startup.py](cuckoo/core/startup.py)
- [cuckoo/data/signatures/__init__.py](cuckoo/data/signatures/__init__.py)
- [cuckoo/data/signatures/extractor/__init__.py](cuckoo/data/signatures/extractor/__init__.py)
- [cuckoo/data/signatures/linux/__init__.py](cuckoo/data/signatures/linux/__init__.py)
- [cuckoo/main.py](cuckoo/main.py)
- [cuckoo/private/cwd/conf/cuckoo.conf](cuckoo/private/cwd/conf/cuckoo.conf)
- [cuckoo/private/cwd/conf/routing.conf](cuckoo/private/cwd/conf/routing.conf)
- [cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py](cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py)
- [cuckoo/processing/behavior.py](cuckoo/processing/behavior.py)
- [cuckoo/processing/debug.py](cuckoo/processing/debug.py)
- [cuckoo/processing/extracted.py](cuckoo/processing/extracted.py)
- [cuckoo/processing/platform/windows.py](cuckoo/processing/platform/windows.py)
- [cuckoo/web/src/scss/components/_errors.scss](cuckoo/web/src/scss/components/_errors.scss)
- [cuckoo/web/templates/analysis/pages/sidebar.html](cuckoo/web/templates/analysis/pages/sidebar.html)
- [cuckoo/web/templates/analysis/pages/summary/_errors.html](cuckoo/web/templates/analysis/pages/summary/_errors.html)
- [cuckoo/web/templates/analysis/pages/summary/_info.html](cuckoo/web/templates/analysis/pages/summary/_info.html)
- [docs/book/conf.py](docs/book/conf.py)
- [setup.py](setup.py)
- [tests/files/conf/20c2_plain/cuckoo.conf](tests/files/conf/20c2_plain/cuckoo.conf)
- [tests/files/jsbeautifier1.js](tests/files/jsbeautifier1.js)
- [tests/test_apps.py](tests/test_apps.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_resultserver.py](tests/test_resultserver.py)
- [tests/test_rooter.py](tests/test_rooter.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_startup.py](tests/test_startup.py)

</details>



The Core System is the central backbone of Cuckoo Sandbox that coordinates and manages the entire malware analysis workflow. It handles task scheduling, virtual machine management, result collection, and integration with other components. This page documents the architecture, components, and interactions within the Core System.

For information about the analysis systems that execute within virtual machines, see [Analysis Systems](#3). For details about processing and reporting of analysis results, see [Processing and Reporting System](#4).

## Architecture Overview

The Core System consists of several key components that work together to orchestrate the malware analysis process:

1. **Configuration Manager**: Manages configuration settings across the platform
2. **Database**: Tracks tasks and their statuses
3. **Scheduler**: Coordinates the execution of analysis tasks
4. **ResultServer**: Collects data from analysis VMs
5. **Analysis Manager**: Handles individual analysis tasks

### Core Components Diagram

```mermaid
graph TD
    subgraph "Core System"
        ConfigMgr["Configuration Manager"]
        DB["Task Database"]
        Sched["Scheduler"]
        AM["Analysis Manager"]
        RS["Result Server"]
    end
    
    subgraph "External Systems"
        Machinery["Machinery Manager"]
        Processing["Processing Modules"]
        Reporting["Reporting Modules"]
        API["REST API"]
    end
    
    Sched -->|"schedules tasks"| DB
    Sched -->|"creates"| AM
    AM -->|"stores results via"| RS
    AM -->|"controls"| Machinery
    AM -->|"uses"| ConfigMgr
    
    RS -->|"provides data to"| Processing
    Processing -->|"feeds into"| Reporting
    
    API -->|"queries"| DB
    
    Machinery -->|"communicates with"| RS
```

Sources: [cuckoo/main.py:217-249](). [cuckoo/core/scheduler.py:41-67](). [cuckoo/core/resultserver.py:366-425]()

## Configuration Manager

The Configuration Manager (`Config` class) is responsible for loading, parsing, and validating configuration files. It provides a structured way to access configuration settings throughout the system.

Key features:
- Type-safe configuration with support for various data types (Int, String, Path, Boolean, UUID, List)
- Configuration validation to ensure correctness
- Default values for optional settings
- Environment variable expansion in configuration values

```python
# Example usage
ip = config("cuckoo:resultserver:ip")  # Get IP from resultserver section
enable_tor = config("routing:tor:enabled")  # Check if Tor routing is enabled
```

The configuration system is hierarchical, with major components having their own configuration sections. The `cuckoo.conf` file contains core system settings, while other components have their own configuration files (e.g., `reporting.conf`, `processing.conf`).

Sources: [cuckoo/common/config.py:20-203](). [cuckoo/common/config.py:203-872](). [cuckoo/core/startup.py:53-97]()

## Task Database

The Task Database tracks all analysis tasks in the system, maintaining their statuses throughout the analysis lifecycle. It provides an interface for adding, retrieving, and updating task information.

Key operations:
- Adding new tasks (`add_path()`, `add_url()`)
- Updating task status (`set_status()`)
- Retrieving task information (`view_task()`)
- Managing task queues (`processing_get_task()`)

Task statuses include:
- Pending (waiting for analysis)
- Running (currently being analyzed)
- Completed (analysis finished)
- Reported (results have been processed)
- Failed (analysis encountered an error)

At system startup, the `init_tasks()` function reschedules or marks as failed any tasks that were in the "running" state, ensuring no tasks are left in an inconsistent state after a system restart.

Sources: [cuckoo/core/startup.py:239-261](). [cuckoo/core/scheduler.py:60-61](). [cuckoo/apps/apps.py:243-277]()

## Scheduler

The Scheduler (`Scheduler` class) is the orchestration engine of Cuckoo, responsible for managing the execution of analysis tasks. It maintains a pool of analysis machines and assigns tasks to them based on availability and requirements.

The Scheduler runs in its own thread and continuously polls the database for new tasks. When a task is found, it creates an `AnalysisManager` instance to handle that specific task.

```python
def cuckoo_main(max_analysis_count=0):
    """Cuckoo main loop."""
    rs, sched = None, None

    try:
        rs = ResultServer()
        sched = Scheduler(max_analysis_count)
        sched.start()
    except KeyboardInterrupt:
        log.info("CTRL+C detected! Stopping..")
    finally:
        if Pidfile("cuckoo").exists():
            sched.stop()
```

The Scheduler handles graceful shutdown, ensuring that running analyses are properly terminated and resources are released.

Sources: [cuckoo/main.py:217-249](). [cuckoo/core/scheduler.py:41-726](). [cuckoo/core/scheduler.py:760-926]()

## Analysis Manager

The `AnalysisManager` class handles individual analysis tasks. Each task gets its own AnalysisManager instance, which is responsible for:

1. Initializing the analysis environment
2. Acquiring a machine from the machinery module
3. Configuring network routing
4. Building analysis options
5. Starting the analysis
6. Collecting results
7. Cleaning up after completion

Key methods:
- `init()`: Prepares the analysis environment and storage
- `acquire_machine()`: Gets an available machine for analysis
- `build_options()`: Constructs options for the analyzer
- `route_network()`: Sets up network routing (internet, VPN, etc.)
- `guest_manage()`: Communicates with the guest VM
- `unroute_network()`: Cleans up network routes

The AnalysisManager is the bridge between the Scheduler, the Machinery module (which manages VMs), and the ResultServer (which collects data).

Sources: [cuckoo/core/scheduler.py:41-726](). [cuckoo/core/scheduler.py:154-205](). [cuckoo/core/scheduler.py:236-340]()

### Task Processing Sequence Diagram

```mermaid
sequenceDiagram
    participant DB as "Database"
    participant Scheduler
    participant AM as "AnalysisManager"
    participant Machinery
    participant VM as "Virtual Machine"
    participant RS as "ResultServer"
    
    Scheduler->>DB: Get pending task
    DB-->>Scheduler: Task information
    
    Scheduler->>AM: Create for task
    AM->>AM: init()
    
    AM->>Machinery: acquire_machine()
    Machinery-->>AM: Machine information
    
    AM->>AM: build_options()
    AM->>AM: route_network()
    
    AM->>Machinery: start_analysis()
    Machinery->>VM: Start analysis
    
    VM->>RS: Connect and send data
    RS-->>AM: Store results
    
    VM->>RS: Analysis complete
    AM->>DB: Set task as completed
    
    AM->>AM: unroute_network()
    AM->>Machinery: release_machine()
    
    Scheduler->>DB: Task completed
```

Sources: [cuckoo/core/scheduler.py:41-726](). [cuckoo/main.py:217-249]()

## ResultServer

The ResultServer (`ResultServer` class) collects analysis results from the guest virtual machines. It acts as a server that listens for connections from the Cuckoo agents running in the analysis environments.

The ResultServer:
1. Listens on a configurable IP and port
2. Receives data from multiple concurrent analyses
3. Uses specialized handlers for different types of data
4. Stores results in the task-specific analysis directory

Key handlers:
- `FileUpload`: Handles files dropped or created during analysis
- `LogHandler`: Collects analysis logs
- `BsonStore`: Stores structured behavioral data

The ResultServer uses Gevent for efficient concurrent handling of multiple connections, allowing it to process results from multiple analyses simultaneously without blocking.

```python
class ResultServer(object):
    """Manager for the ResultServer worker and task state."""
    __metaclass__ = Singleton

    def __init__(self):
        ip = config("cuckoo:resultserver:ip")
        port = config("cuckoo:resultserver:port")
        pool_size = config('cuckoo:resultserver:pool_size')

        # Create socket and bind to address
        sock = gevent.socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((ip, port))
        sock.listen(128)

        # Create worker thread
        self.thread = threading.Thread(target=self.create_server,
                                   args=(sock, pool_size))
        self.thread.daemon = True
        self.thread.start()
```

Sources: [cuckoo/core/resultserver.py:366-425](). [cuckoo/core/resultserver.py:239-364](). [cuckoo/core/resultserver.py:151-238]()

## Core Classes Structure

```mermaid
classDiagram
    class Config {
        +configuration: dict
        +from_confdir(directory): Config
        +get(section): dict
    }
    
    class Database {
        +connect()
        +add_path(file_path): int
        +add_url(url): int
        +view_task(task_id): Task
        +set_status(task_id, status)
        +processing_get_task(instance): int
    }
    
    class Scheduler {
        -tasks: list
        -machinery: Machinery
        -running: bool
        +start()
        +stop()
        +initialize()
    }
    
    class AnalysisManager {
        -task: Task
        -machine: Machine
        -guest_manager: GuestManager
        +init()
        +acquire_machine()
        +build_options()
        +route_network()
        +unroute_network()
        +guest_manage()
    }
    
    class ResultServer {
        -instance: GeventResultServerWorker
        -port: int
        +add_task(task, machine)
        +del_task(task, machine)
    }
    
    class GeventResultServerWorker {
        -tasks: dict
        -handlers: dict
        +handle(sock, addr)
        +negotiate_protocol(task_id, ctx)
    }
    
    Scheduler --> AnalysisManager
    Scheduler --> Database
    AnalysisManager --> ResultServer
    AnalysisManager --> Database
    ResultServer --> GeventResultServerWorker
```

Sources: [cuckoo/common/config.py:203-872](). [cuckoo/core/scheduler.py:41-67](). [cuckoo/core/resultserver.py:366-425](). [cuckoo/core/resultserver.py:239-364]()

## Initialization and Startup

The Core System's initialization process is managed primarily by the `cuckoo_init()` and `cuckoo_main()` functions in `main.py`. The startup sequence ensures all components are properly initialized before analysis tasks begin processing:

1. **Load configuration files** (`check_configs()`): Verifies all required configuration files exist and are valid
2. **Check version** (`check_version()`): Optionally checks for updates and security vulnerabilities
3. **Initialize logging** (`init_logging()`): Sets up logging facilities
4. **Connect to database** (`Database().connect()`): Establishes the database connection
5. **Load signatures** (`load_signatures()`): Loads detection signatures
6. **Initialize modules** (`init_modules()`): Sets up auxiliary, machinery, processing, and reporting modules
7. **Initialize tasks** (`init_tasks()`): Handles incomplete tasks from previous runs
8. **Initialize YARA** (`init_yara()`): Compiles and loads YARA rules
9. **Initialize rooter** (`init_rooter()`): Checks if the rooter is running if needed
10. **Start ResultServer** (`ResultServer()`): Starts the result collection server
11. **Start Scheduler** (`Scheduler().start()`): Begins the task scheduling loop

```mermaid
graph TD
    Start[Start Cuckoo] --> CheckConfig["check_configs()"]
    CheckConfig --> CheckVersion["check_version()"]
    CheckVersion --> InitLogging["init_logging()"]
    InitLogging --> ConnectDB["Database().connect()"]
    ConnectDB --> LoadSigs["load_signatures()"]
    LoadSigs --> InitModules["init_modules()"]
    InitModules --> InitTasks["init_tasks()"]
    InitTasks --> InitYara["init_yara()"]
    InitYara --> InitRooter["init_rooter()"]
    InitRooter --> StartRS["ResultServer()"]
    StartRS --> StartSched["Scheduler().start()"]
    StartSched --> Running[Cuckoo Running]
```

Sources: [cuckoo/main.py:128-215](). [cuckoo/main.py:250-308](). [cuckoo/core/startup.py:37-97]()

## Integration with Other Systems

The Core System interacts with several other Cuckoo components through well-defined interfaces:

1. **Machinery Manager**: The Scheduler communicates with the machinery module to acquire, prepare, and release virtual machines for analysis.

2. **Processing Modules**: After the ResultServer collects data, processing modules analyze it to extract behavioral information, static features, and other valuable insights.

3. **Reporting Modules**: Process and format the analyzed data into various report formats (JSON, HTML, etc.).

4. **REST API**: Provides a programmatic interface to submit samples, check task status, and retrieve results.

5. **Auxiliary Modules**: Provide additional services during analysis, such as network traffic capture, simulated internet services, and more.

This modular design allows Cuckoo to be extended with new functionality without modifying the core components.

Sources: [cuckoo/core/scheduler.py:154-205](). [cuckoo/apps/apps.py:243-277](). [cuckoo/main.py:492-537]()

## Task Lifecycle

A typical analysis task goes through the following stages in the Core System:

1. **Submission**: The task is added to the database by the API or command-line interface
2. **Scheduling**: The Scheduler picks up the task and creates an AnalysisManager for it
3. **Preparation**: The AnalysisManager acquires a machine and prepares the analysis environment
4. **Execution**: The analysis is executed in the virtual machine
5. **Result Collection**: The ResultServer collects data from the analysis
6. **Processing**: Results are processed by various modules to extract information
7. **Reporting**: Reports are generated in various formats

This workflow is coordinated by the Core System, ensuring tasks flow smoothly through each stage and appropriate error handling occurs at each step.

Sources: [cuckoo/core/scheduler.py:390-548](). [cuckoo/apps/apps.py:218-242](). [cuckoo/apps/apps.py:243-277]()

## Configuration Reference

The Core System's behavior is controlled by several configuration files, with `cuckoo.conf` being the primary one. Key settings include:

| Setting | Description | Default |
|---------|-------------|---------|
| `version_check` | Enable/disable update checking | True |
| `delete_original` | Delete original sample after analysis | False |
| `delete_bin_copy` | Delete copy of sample after analysis | False |
| `machinery` | Default machinery module | virtualbox |
| `memory_dump` | Enable memory dumping | False |
| `terminate_processes` | Terminate analysis processes | False |
| `reschedule` | Reschedule failed analyses | False |
| `process_results` | Process results after analysis | True |
| `max_analysis_count` | Maximum concurrent analyses | 0 (unlimited) |
| `freespace` | Minimum free disk space (MB) | 1024 |

The ResultServer settings are also important:

| Setting | Description | Default |
|---------|-------------|---------|
| `ip` | IP address for ResultServer | 192.168.56.1 |
| `port` | Port for ResultServer | 2042 |
| `pool_size` | Connection pool size | 0 (unlimited) |
| `upload_max_size` | Maximum upload size | 128 MB |

Sources: [cuckoo/common/config.py:207-269](). [cuckoo/private/cwd/conf/cuckoo.conf:1-13]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/apps/apps.py](cuckoo/apps/apps.py)
- [cuckoo/common/config.py](cuckoo/common/config.py)
- [cuckoo/common/files.py](cuckoo/common/files.py)
- [cuckoo/common/utils.py](cuckoo/common/utils.py)
- [cuckoo/common/virustotal.py](cuckoo/common/virustotal.py)
- [cuckoo/compat/config.py](cuckoo/compat/config.py)
- [cuckoo/core/__init__.py](cuckoo/core/__init__.py)
- [cuckoo/core/database.py](cuckoo/core/database.py)
- [cuckoo/core/init.py](cuckoo/core/init.py)
- [cuckoo/core/startup.py](cuckoo/core/startup.py)
- [cuckoo/core/submit.py](cuckoo/core/submit.py)
- [cuckoo/main.py](cuckoo/main.py)
- [cuckoo/private/cwd/conf/cuckoo.conf](cuckoo/private/cwd/conf/cuckoo.conf)
- [cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py](cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py)
- [cuckoo/web/controllers/submission/api.py](cuckoo/web/controllers/submission/api.py)
- [docs/book/conf.py](docs/book/conf.py)
- [setup.py](setup.py)
- [tests/files/conf/20c2_plain/cuckoo.conf](tests/files/conf/20c2_plain/cuckoo.conf)
- [tests/test_apps.py](tests/test_apps.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_database.py](tests/test_database.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_startup.py](tests/test_startup.py)
- [tests/test_submit.py](tests/test_submit.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The Configuration System in Cuckoo Sandbox is responsible for managing all configuration options across the application. It provides a structured approach to storing, retrieving, and validating configuration values that control the behavior of Cuckoo's various components. This page explains how the configuration system works, including file formats, access patterns, and the underlying mechanism.

For information about creating custom configurations, see [Development and Deployment](#7).

## Architecture Overview

The configuration system is built around a set of INI-style configuration files located in the Cuckoo Working Directory (CWD). The system uses a type-based validation approach to ensure configuration values meet expected requirements.

```mermaid
flowchart TD
    subgraph "Configuration Files"
        CuckooConf["cuckoo.conf"]
        ProcessingConf["processing.conf"]
        ReportingConf["reporting.conf"]
        MachineryConf["machinery/*.conf"]
        AuxiliaryConf["auxiliary.conf"]
        RoutingConf["routing.conf"]
        MemoryConf["memory.conf"]
    end

    subgraph "Common Config Module"
        ConfigClass["Config class"]
        TypeClasses["Type classes\n(Int, String, Boolean, etc.)"]
        ConfigFunction["config() function"]
        ConfigCache["_cache dictionary"]
    end

    subgraph "Application"
        AppComponents["Cuckoo Components"]
    end

    CuckooConf --> ConfigClass
    ProcessingConf --> ConfigClass
    ReportingConf --> ConfigClass
    MachineryConf --> ConfigClass
    AuxiliaryConf --> ConfigClass
    RoutingConf --> ConfigClass
    MemoryConf --> ConfigClass
    
    ConfigClass --> TypeClasses
    TypeClasses --> ConfigCache
    ConfigCache --> ConfigFunction
    ConfigFunction --> AppComponents
```

Sources: [cuckoo/common/config.py:203-869](), [cuckoo/core/startup.py:37-97]()

## Configuration File Structure

Configuration files are standard INI-style files with sections denoted by `[section_name]` and key-value pairs under each section. All configuration files are stored in the `conf/` directory within the Cuckoo Working Directory.

### Core Configuration Files

| File | Purpose |
|------|---------|
| cuckoo.conf | Main Cuckoo settings including analysis behavior and database configuration |
| auxiliary.conf | Settings for auxiliary modules like tcpdump sniffer |
| machinery/*.conf | VM backend configuration (virtualbox.conf, kvm.conf, etc.) |
| memory.conf | Memory analysis configuration |
| processing.conf | Analysis processing module configuration |
| reporting.conf | Report generation configuration |
| routing.conf | Network routing for analysis configuration |

Example of a configuration file section from cuckoo.conf:

```ini
[cuckoo]
version_check = on
ignore_vulnerabilities = off
delete_original = off
delete_bin_copy = off
machinery = virtualbox
memory_dump = off
terminate_processes = off
```

Sources: [cuckoo/private/cwd/conf/cuckoo.conf:1-16](), [tests/files/conf/20c2_plain/cuckoo.conf:1-22]()

## Configuration Type System

Cuckoo uses a robust type validation system that ensures configuration values are correctly formatted and valid. Each configuration value is associated with a specific type class that handles parsing, validation, and formatting.

```mermaid
classDiagram
    Type <|-- Int
    Type <|-- String
    Type <|-- Path
    Type <|-- Boolean
    Type <|-- UUID
    Type <|-- List
    
    class Type {
        +default
        +required
        +sanitize
        +allow_empty
        +parse(value)
        +check(value)
        +emit(value)
    }
    
    class Int {
        +parse(value)
        +check(value)
        +emit(value)
    }
    
    class String {
        +parse(value)
        +check(value)
        +emit(value)
    }
    
    class Path {
        +exists
        +writable
        +readable
        +parse(value)
        +check(value)
        +emit(value)
    }
    
    class Boolean {
        +parse(value)
        +check(value)
        +emit(value)
    }
    
    class UUID {
        +parse(value)
        +check(value)
        +emit(value)
    }
    
    class List {
        +subclass
        +sep
        +strip
        +parse(value)
        +check(value)
        +emit(value)
    }
```

Sources: [cuckoo/common/config.py:21-201]()

## Configuration Definition and Registry

Cuckoo maintains a comprehensive registry of all configuration options in the `Config.configuration` dictionary. This registry defines the expected types, default values, and validation requirements for each option.

Example of configuration definition:

```python
configuration = {
    "cuckoo": {
        "cuckoo": {
            "version_check": Boolean(True),
            "ignore_vulnerabilities": Boolean(False, required=False),
            "delete_original": Boolean(False),
            "delete_bin_copy": Boolean(False),
            "machinery": String("virtualbox"),
            "memory_dump": Boolean(False),
            # ...more options...
        },
        # ...more sections...
    },
    # ...more configuration files...
}
```

Sources: [cuckoo/common/config.py:203-231]()

## Configuration Loading and Access

The configuration system follows a specific workflow for loading and accessing configuration values:

```mermaid
sequenceDiagram
    participant App as Application Code
    participant ConfigFunc as config() function
    participant Cache as _cache dictionary
    participant ConfigObj as Config Object
    participant ConfigFile as Configuration Files
    participant TypeClass as Type Classes
    
    App->>ConfigFunc: config("cuckoo:cuckoo:version_check")
    ConfigFunc->>Cache: Check if value is cached
    
    alt Value is cached
        Cache-->>ConfigFunc: Return cached value
    else Value is not cached
        ConfigFunc->>ConfigObj: Create Config object if needed
        ConfigObj->>ConfigFile: Parse configuration file
        ConfigFile-->>ConfigObj: Return raw config values
        ConfigObj->>TypeClass: Validate and parse values
        TypeClass-->>ConfigObj: Return typed values
        ConfigObj-->>Cache: Store in cache
        Cache-->>ConfigFunc: Return value from cache
    end
    
    ConfigFunc-->>App: Return configuration value
```

Sources: [cuckoo/common/config.py:21-201](), [cuckoo/core/startup.py:37-97]()

## Configuration System Usage

The application code accesses configuration values using the `config()` function, which accepts a string in the format `"file:section:option"`. For example, to access the `version_check` option in the `[cuckoo]` section of `cuckoo.conf`, you would use:

```python
from cuckoo.common.config import config

version_check = config("cuckoo:cuckoo:version_check")
```

The `config()` function returns the configuration value with the appropriate type (boolean, integer, string, etc.).

Sources: [cuckoo/core/startup.py:71-74](), [cuckoo/apps/apps.py:226-230]()

## Configuration Initialization

When Cuckoo starts, it performs the following configuration-related tasks:

1. Determines the Cuckoo Working Directory (CWD)
2. Checks if the CWD exists and is properly set up
3. Verifies that all required configuration files exist
4. Validates configuration options against their expected types
5. Performs any necessary configuration migrations for version compatibility

```mermaid
flowchart TD
    Start["Cuckoo Start"] --> DecideCWD["Decide CWD location"]
    DecideCWD --> CheckCWD["Check if CWD exists"]
    
    CheckCWD -- "CWD exists" --> CheckConfigs["Check configurations"]
    CheckCWD -- "CWD does not exist" --> CreateCWD["Create CWD"]
    
    CreateCWD --> WriteConfigs["Write default configuration files"]
    WriteConfigs --> Exit["Exit (first-time setup)"]
    
    CheckConfigs --> CheckVersion["Check Cuckoo version"]
    CheckVersion --> MigrateCWD["Migrate CWD if needed"]
    MigrateCWD --> InitModules["Initialize modules"]
    InitModules --> StartCuckoo["Start Cuckoo"]
```

Sources: [cuckoo/main.py:128-196](), [cuckoo/core/init.py:13-64]()

## Configuration Validation

Cuckoo performs strict validation of configuration values during startup:

1. It ensures all required configuration files exist
2. It checks that all sections defined in the configuration registry exist in the files
3. It validates that all configuration values match their expected types
4. It performs specific checks for critical components like machinery

If any validation fails, Cuckoo raises a `CuckooStartupError` and exits.

Sources: [cuckoo/core/startup.py:37-97](), [tests/test_startup.py:284-296]()

## Configuration Migration

When upgrading from one Cuckoo version to another, configuration files may need to be updated to match new or changed options. Cuckoo includes a migration system that handles these updates automatically.

The migration system:
1. Compares the current CWD version with the installed Cuckoo version
2. If different, applies migration functions to update configuration files

This ensures smooth upgrades without manual configuration editing.

Sources: [cuckoo/compat/config.py:7-708](), [cuckoo/main.py:174-179]()

## Environment Variable Support

The configuration system supports environment variable substitution in configuration values. This allows dynamic configuration based on the environment where Cuckoo runs.

For example:
```ini
[cuckoo]
tmppath = %(CUCKOO_CWD)s/foo
```

The `%(CUCKOO_CWD)s` will be replaced with the actual Cuckoo Working Directory path when the configuration is loaded.

Sources: [tests/test_config.py:72-101]()

## Command-Line Configuration

Some Cuckoo commands accept configuration options directly from the command line, which override values in the configuration files. For example:

```bash
cuckoo init --conf=/path/to/custom/conf
```

The `--conf` parameter accepts a flat key/value file that defines configuration options to override the defaults during initialization.

Sources: [cuckoo/main.py:310-326]()

## Adding New Configuration Options

When extending Cuckoo with new modules, you may need to add new configuration options. This involves:

1. Adding the option to the `Config.configuration` dictionary in the appropriate section
2. Specifying the type, default value, and validation requirements
3. Using the `config()` function to access the option in your code

Sources: [cuckoo/common/config.py:203-869]()

## Troubleshooting Configuration Issues

Common configuration-related issues include:

1. Missing configuration files - ensure CWD is set up correctly
2. Invalid configuration values - check type requirements
3. Missing required options - ensure all required options are defined
4. Environment variable substitution errors - ensure environment variables exist

Cuckoo logs detailed error messages when configuration issues occur, which can help diagnose problems.

Sources: [cuckoo/core/startup.py:37-97](), [tests/test_config.py:216-229]()

---

# Page: Database and Task Management

# Database and Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/apps/__init__.py](cuckoo/apps/__init__.py)
- [cuckoo/apps/apps.py](cuckoo/apps/apps.py)
- [cuckoo/apps/rooter.py](cuckoo/apps/rooter.py)
- [cuckoo/common/config.py](cuckoo/common/config.py)
- [cuckoo/common/files.py](cuckoo/common/files.py)
- [cuckoo/common/utils.py](cuckoo/common/utils.py)
- [cuckoo/common/virustotal.py](cuckoo/common/virustotal.py)
- [cuckoo/compat/config.py](cuckoo/compat/config.py)
- [cuckoo/core/database.py](cuckoo/core/database.py)
- [cuckoo/core/init.py](cuckoo/core/init.py)
- [cuckoo/core/rooter.py](cuckoo/core/rooter.py)
- [cuckoo/core/scheduler.py](cuckoo/core/scheduler.py)
- [cuckoo/core/startup.py](cuckoo/core/startup.py)
- [cuckoo/core/submit.py](cuckoo/core/submit.py)
- [cuckoo/main.py](cuckoo/main.py)
- [cuckoo/private/cwd/conf/cuckoo.conf](cuckoo/private/cwd/conf/cuckoo.conf)
- [cuckoo/private/cwd/conf/routing.conf](cuckoo/private/cwd/conf/routing.conf)
- [cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py](cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py)
- [cuckoo/web/controllers/submission/api.py](cuckoo/web/controllers/submission/api.py)
- [docs/book/conf.py](docs/book/conf.py)
- [setup.py](setup.py)
- [tests/files/conf/20c2_plain/cuckoo.conf](tests/files/conf/20c2_plain/cuckoo.conf)
- [tests/test_apps.py](tests/test_apps.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_database.py](tests/test_database.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_rooter.py](tests/test_rooter.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_startup.py](tests/test_startup.py)
- [tests/test_submit.py](tests/test_submit.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document covers the database structure and task management system in Cuckoo Sandbox. It explains how analysis tasks are stored, tracked, and processed throughout their lifecycle, and details the design of the database schema.

For information about scheduler operation and task execution, see [Scheduler and Task Lifecycle](#2.3).
For information about result collection from analysis machines, see [Result Server](#2.4).

## Database Overview

Cuckoo uses SQLAlchemy as its ORM (Object-Relational Mapping) framework with SQLite as the default database backend, though other database systems can be configured. The database stores all information about analysis tasks, virtual machines, and results.

```mermaid
graph TD
    subgraph "Database Schema"
        Tasks["Tasks Table<br>- Core analysis tasks<br>- Status tracking<br>- Task options"]
        Samples["Samples Table<br>- File information<br>- Hashes"]
        Machines["Machines Table<br>- VM configurations<br>- Status tracking"]
        Guests["Guests Table<br>- Guest execution<br>- Runtime tracking"]
        Tags["Tags Table<br>- Task tagging<br>- Machine tagging"]
        Errors["Errors Table<br>- Task errors"]
        
        Tasks -->|"sample_id"| Samples
        Guests -->|"task_id"| Tasks
        Errors -->|"task_id"| Tasks
        Tasks -.->|"many-to-many"| Tags
        Machines -.->|"many-to-many"| Tags
    end
```

Sources: [cuckoo/core/database.py:20-182](), [cuckoo/core/database.py:183-247](), [cuckoo/core/database.py:248-410]()

### Configuration

The database connection is configured in the `cuckoo.conf` configuration file:

```ini
[database]
connection = 
timeout = 60
```

- **connection**: Database connection string (DSN). Empty for default SQLite database at `$CWD/cuckoo.db`
- **timeout**: Database connection timeout in seconds

If the `connection` field is blank, Cuckoo will use SQLite with the database file stored at `$CWD/cuckoo.db`.

Sources: [cuckoo/common/config.py:254-258](), [cuckoo/core/database.py:614-627]()

## Database Schema

The database schema is defined using SQLAlchemy's declarative syntax and includes several main tables:

### Tasks Table

The central table that stores all submitted analysis tasks and their status.

```mermaid
classDiagram
    class Task {
        id: Integer [PK]
        target: Text
        category: String(255)
        timeout: Integer
        priority: Integer
        custom: String(255)
        machine: String(255)
        package: String(255)
        options: String(1024)
        platform: String(255)
        memory: Boolean
        enforce_timeout: Boolean
        clock: DateTime
        added_on: DateTime
        started_on: DateTime
        completed_on: DateTime
        status: status_type
        sample_id: Integer [FK]
        processing: String(16)
        route: String(16)
        submit_id: Integer
        node_id: String(45)
        parent_id: Integer
        tlp: String(10)
        owner: String(64)
    }
```

The `status` field uses an Enum type with the following possible values:
- `pending`: Task is waiting to be processed
- `running`: Task is currently being executed
- `completed`: Task execution finished 
- `reported`: Results are processed and reports generated
- `recovered`: Task was recovered after a crash
- `failed_analysis`: Analysis failed during execution
- `failed_processing`: Processing of results failed
- `failed_reporting`: Report generation failed

Sources: [cuckoo/core/database.py:35-43](), [cuckoo/core/database.py:248-410]()

### Samples Table

Stores information about analyzed files.

```mermaid
classDiagram
    class Sample {
        id: Integer [PK]
        file_size: Integer
        file_type: Text
        md5: String(32)
        crc32: String(8)
        sha1: String(40)
        sha256: String(64)
        sha512: String(128)
        ssdeep: String(255)
        parent: Integer
        source_url: String(2000)
    }
```

Sources: [cuckoo/core/database.py:179-192]()

### Machines Table

Stores configuration of virtual machines used for analysis.

```mermaid
classDiagram
    class Machine {
        id: Integer [PK]
        name: String(255)
        label: String(255)
        ip: String(255)
        platform: String(255)
        interface: String(255)
        snapshot: String(255)
        locked: Boolean
        locked_changed_on: DateTime
        status: String(255)
        status_changed_on: DateTime
        resultserver_ip: String(255)
        resultserver_port: Integer
        _rcparams: Text
    }
```

Sources: [cuckoo/core/database.py:84-163]()

### Guests Table

Tracks guest VM execution for each task.

```mermaid
classDiagram
    class Guest {
        id: Integer [PK]
        status: String(16)
        name: String(255)
        label: String(255)
        manager: String(255)
        started_on: DateTime
        shutdown_on: DateTime
        task_id: Integer [FK]
    }
```

Sources: [cuckoo/core/database.py:178-194]()

### Other Tables

- **Tags**: Used for categorizing machines and tasks
- **Errors**: Records errors that occur during analysis
- **Submit**: Tracks batch submissions
- Association tables for many-to-many relationships

Sources: [cuckoo/core/database.py:52-55](), [cuckoo/core/database.py:58-62](), [cuckoo/core/database.py:165-176](), [cuckoo/core/database.py:195-209]()

## Database API

The `Database` class provides a comprehensive API for interacting with the database. It implements the Singleton pattern to ensure only one database connection exists:

```mermaid
classDiagram
    class Database {
        +connect(schema_check, create, dsn)
        +disconnect()
        +add_path(file_path, timeout, package, options, priority, custom, machine, platform, tags, memory, enforce_timeout, clock, owner, hwp) Integer
        +add_url(url, timeout, package, options, priority, custom, machine, platform, tags, memory, enforce_timeout, clock, owner) Integer
        +add_baseline(timeout, owner, machine, memory) Integer
        +add_submit(tmp_path, submit_type, data) Integer
        +fetch_tasks(statuses) List~Task~
        +fetch_task() Task
        +set_status(task_id, status)
        +view_task(task_id, details) Task
        +view_tasks(details) List~Task~
        +view_errors(task_id) List~Error~
        +processing_get_task(instance) Task
        +list_machines() List~Machine~
        +lock_machine(label) Boolean
        +unlock_machine(label) Boolean
        +drop()
        +reschedule(task_id) Integer
    }
```

Sources: [cuckoo/core/database.py:411-1343]()

### Key Methods

The Database class provides several methods for managing tasks:

#### Task Creation

- **add_path**: Add a file for analysis
- **add_url**: Add a URL for analysis
- **add_baseline**: Add a baseline analysis task
- **add_submit**: Add a batch submission

#### Task Management

- **fetch_task**: Get the next pending task
- **set_status**: Update task status
- **view_task**: Get task details
- **processing_get_task**: Get task for result processing
- **reschedule**: Reschedule a failed task

#### Machine Management

- **list_machines**: Get all configured machines
- **lock_machine**: Lock a machine for use
- **unlock_machine**: Release a machine

Sources: [cuckoo/core/database.py:721-762](), [cuckoo/core/database.py:763-798](), [cuckoo/core/database.py:669-679](), [cuckoo/core/database.py:892-911](), [cuckoo/core/database.py:1214-1246]()

## Task Management

The task management system coordinates the entire analysis workflow from submission to results processing.

```mermaid
flowchart TD
    A["Task Submission"] --> B["Database Storage"]
    B --> C["Task Scheduling"]
    C --> D["VM Allocation"]
    D --> E["Analysis Execution"]
    E --> F["Result Collection"]
    F --> G["Result Processing"]
    G --> H["Report Generation"]
    
    subgraph "Database States"
        B1["pending"] --> B2["running"]
        B2 --> B3["completed"]
        B3 --> B4["reported"]
        B2 -.-> B5["failed_analysis"]
        B3 -.-> B6["failed_processing"]
        B4 -.-> B7["failed_reporting"]
    end
```

Sources: [cuckoo/core/scheduler.py:217-249](), [cuckoo/apps/apps.py:243-276]()

### Task Submission

Tasks can be submitted through:

1. **Command Line**: Using the `cuckoo submit` command 
2. **API**: Using the REST API
3. **Web Interface**: Using the web UI

The submission is handled by the `SubmitManager` class which creates the database entry and prepares the files for analysis.

Sources: [cuckoo/core/submit.py:22-121](), [cuckoo/apps/apps.py:117-215]()

### Task Processing

After task execution, the results are processed by:

1. **RunProcessing**: Extracts behavior data, network traffic, etc.
2. **RunSignatures**: Matches signatures against the behavior 
3. **RunReporting**: Generates reports in various formats

```python
def process_task(task):
    try:
        process(task["target"], copy_path, task)
        db.set_status(task["id"], TASK_REPORTED)
    except Exception as e:
        log.exception("Task #%d: error reporting: %s", task["id"], e)
        db.set_status(task["id"], TASK_FAILED_PROCESSING)
```

Sources: [cuckoo/apps/apps.py:243-276](), [cuckoo/apps/apps.py:218-241]()

### Task Processing Workers

Cuckoo supports dedicated task processing workers that can run separately from the main scheduler using:

```
cuckoo process <instance_name> [--maxcount <count>] [--timeout <seconds>]
```

This allows processing to be distributed across multiple machines or cores.

Sources: [cuckoo/apps/apps.py:309-346](), [cuckoo/main.py:398-454]()

## Database Schema Migrations

Cuckoo uses Alembic for database schema migrations. The current schema version is tracked in the `alembic_version` table.

```mermaid
sequenceDiagram
    participant User
    participant Command as "cuckoo migrate"
    participant Alembic
    participant Database

    User->>Command: Run migrate command
    Command->>Alembic: Execute migration
    Alembic->>Database: Check current version
    Alembic->>Database: Apply migrations
    Alembic->>Database: Update version
    Command->>User: Return success/failure
```

The migration command can be executed with:

```
cuckoo migrate [--revision <version>]
```

By default, it migrates to the latest version (`head`).

Sources: [cuckoo/main.py:685-693](), [cuckoo/core/database.py:33-33]()

## Database Initialization

The database is initialized during Cuckoo startup:

```python
def cuckoo_init(level, ctx, cfg=None):
    # Check configurations first
    check_configs()
    check_version(ctx.ignore_vuln)
    
    # Initialize logging
    ctx.log and init_logging(level)
    
    # Connect to the database
    Database().connect()
    
    # Initialize modules, tasks, etc.
    init_modules()
    init_tasks()
    init_yara()
    init_binaries()
    init_rooter()
    init_routing()
```

The `init_tasks` function checks for any tasks left in `running` state (from a previous crash) and either reschedules them or marks them as failed, depending on the configuration.

Sources: [cuckoo/main.py:128-196](), [cuckoo/core/startup.py:239-261]()

## Task Storage Structure

Each task has a dedicated directory structure for storing results:

```
storage/
└── analyses/
    └── <task_id>/
        ├── binary            # Copy/symlink of the analyzed file
        ├── dump.pcap         # Network traffic capture
        ├── logs/             # Log files
        ├── shots/            # Screenshots
        ├── memory.dmp        # Memory dump (if enabled)
        ├── task.json         # Task details
        └── reports/          # Generated reports
            ├── report.html
            ├── report.json
            └── report.xml
```

Sources: [cuckoo/core/scheduler.py:72-141]()

## Conclusion

The database and task management system forms the backbone of Cuckoo Sandbox. It provides:

1. **Persistent Storage**: For all analysis tasks and results
2. **Workflow Management**: Tracking task status from submission to completion
3. **Resource Coordination**: Managing VM allocation and task scheduling
4. **Error Handling**: Recording and managing failures
5. **Distributed Processing**: Supporting separate processing workers

Understanding this system is essential for deploying, maintaining, and extending Cuckoo Sandbox.

Sources: [cuckoo/core/database.py:411-1343](), [cuckoo/core/scheduler.py:40-69](), [cuckoo/apps/apps.py:243-276]()

---

# Page: Scheduler and Task Lifecycle

# Scheduler and Task Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/apps/__init__.py](cuckoo/apps/__init__.py)
- [cuckoo/apps/rooter.py](cuckoo/apps/rooter.py)
- [cuckoo/common/files.py](cuckoo/common/files.py)
- [cuckoo/common/utils.py](cuckoo/common/utils.py)
- [cuckoo/common/virustotal.py](cuckoo/common/virustotal.py)
- [cuckoo/core/database.py](cuckoo/core/database.py)
- [cuckoo/core/rooter.py](cuckoo/core/rooter.py)
- [cuckoo/core/scheduler.py](cuckoo/core/scheduler.py)
- [cuckoo/core/submit.py](cuckoo/core/submit.py)
- [cuckoo/private/cwd/conf/routing.conf](cuckoo/private/cwd/conf/routing.conf)
- [cuckoo/web/controllers/submission/api.py](cuckoo/web/controllers/submission/api.py)
- [tests/test_database.py](tests/test_database.py)
- [tests/test_rooter.py](tests/test_rooter.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_submit.py](tests/test_submit.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents the Cuckoo scheduler subsystem and the complete lifecycle of analysis tasks, from submission to completion. The scheduler is responsible for managing analysis tasks, coordinating virtual machines, and ensuring the proper execution of malware analysis. For information about submitting tasks via the API or Web Interface, see [Web Interface](#5) and for details on how tasks are processed after execution, see [Processing and Reporting System](#4).

## Scheduler Overview

The scheduler is the core component that orchestrates the execution of analysis tasks. It manages a queue of pending tasks, assigns them to available analysis machines, handles their execution, and coordinates the processing of results.

```mermaid
flowchart TD
    subgraph "Task Lifecycle"
        A["Task Submission"] --> B["Pending"]
        B --> C["Running"]
        C --> D["Completed"]
        D --> E["Reported"]
        C --> F["Failed Analysis"]
        D --> G["Failed Processing"]
        E --> H["Failed Reporting"]
    end

    subgraph "Scheduler Components"
        Scheduler["Scheduler Class"] --> AnalysisManager["Analysis Manager"]
        AnalysisManager --> Guest["Guest Manager"]
        AnalysisManager --> ResultServer["Result Server"]
        Scheduler --> Machinery["Machinery Manager"]
    end

    Database[(Database)] --- Scheduler
```

Sources: [cuckoo/core/scheduler.py:831-984](), [cuckoo/core/database.py:35-42]()

## Key Components

### Scheduler Class

The `Scheduler` class is the main orchestration component that manages the task queue and analysis machines. It initializes the machinery, retrieves pending tasks from the database, and coordinates the execution of analyses.

```mermaid
classDiagram
    class Scheduler {
        +Database db
        +Configuration cfg
        +initialize()
        +stop()
        +start()
    }
    
    class AnalysisManager {
        +Task task
        +Machine machine
        +GuestManager guest_manager
        +init()
        +acquire_machine()
        +build_options()
        +route_network()
        +launch_analysis()
        +process_results()
        +run()
    }
    
    Scheduler --> AnalysisManager : creates
    AnalysisManager --> Database : updates
```

Sources: [cuckoo/core/scheduler.py:831-906](), [cuckoo/core/scheduler.py:41-830]()

The `Scheduler` class implements the following key methods:

- `initialize()`: Sets up the machinery plugin and initializes the virtual machine manager
- `stop()`: Gracefully stops the scheduler
- `start()`: Starts the main scheduler loop that processes pending tasks

### Analysis Manager

The `AnalysisManager` class handles the full analysis process for a single task, including:

1. Preparing the analysis environment
2. Acquiring an analysis machine
3. Setting up network routing
4. Starting the virtual machine
5. Executing the analysis
6. Collecting and processing results

Each task is executed by a separate `AnalysisManager` instance running in its own thread.

Sources: [cuckoo/core/scheduler.py:41-830]()

### Task States

Tasks in Cuckoo can exist in several states that reflect their progression through the analysis lifecycle:

| State | Description |
|-------|-------------|
| `pending` | Task is waiting to be processed |
| `running` | Task is currently being analyzed |
| `completed` | Analysis has finished successfully |
| `reported` | Results have been processed and reports generated |
| `recovered` | Task was recovered from a crashed state |
| `failed_analysis` | Analysis failed to complete |
| `failed_processing` | Processing of results failed |
| `failed_reporting` | Report generation failed |

Sources: [cuckoo/core/database.py:35-42]()

## Task Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Database as "Database"
    participant Scheduler as "Scheduler"
    participant AM as "AnalysisManager"
    participant VM as "Virtual Machine"
    participant RS as "Result Server"
    
    User->>Database: Submit Task
    Note over Database: Task status: pending
    
    Scheduler->>Database: Poll for pending tasks
    Database->>Scheduler: Return pending task
    
    Scheduler->>AM: Create AnalysisManager(task_id)
    
    AM->>Database: Get task details
    AM->>AM: Initialize analysis environment
    
    AM->>AM: Acquire machine
    Note over AM: Locks machine for exclusive use
    
    AM->>AM: Route network
    
    AM->>VM: Start VM
    
    AM->>RS: Register task with ResultServer
    
    AM->>VM: Execute analysis
    Note over VM: Task status: running
    
    VM->>RS: Send analysis results
    
    AM->>VM: Stop VM
    
    AM->>Database: Task completed
    Note over Database: Task status: completed
    
    alt Process results immediately
        AM->>AM: Process results
        AM->>Database: Update status
        Note over Database: Task status: reported
    end
```

Sources: [cuckoo/core/scheduler.py:750-810](), [cuckoo/core/scheduler.py:415-695]()

### 1. Task Submission

Tasks are submitted to Cuckoo through various interfaces (Web UI, API, command-line) and stored in the database with a status of `pending`. Each task includes target information (file, URL) and analysis options.

Sources: [cuckoo/core/submit.py:22-313](), [cuckoo/web/controllers/submission/api.py:48-111]()

### 2. Task Assignment

The `Scheduler` polls the database for pending tasks and assigns each task to an `AnalysisManager` thread. The `AnalysisManager` acquires an available analysis machine from the machinery module based on the task's requirements (platform, tags, etc.).

```python
def fetch(self, machine=None, service=True):
    """Fetch a task waiting to be processed and lock it for running."""
    q = session.query(Task).filter_by(status=TASK_PENDING)
    
    if machine:
        q = q.filter_by(machine=machine)
        
    if not service:
        q = q.filter(not_(Task.tags.any(name="service")))
        
    row = q.order_by(Task.priority.desc(), Task.added_on).first()
    if row:
        self.set_status(task_id=row.id, status=TASK_RUNNING)
        session.refresh(row)
```

Sources: [cuckoo/core/database.py:679-703](), [cuckoo/core/scheduler.py:154-194]()

### 3. Analysis Preparation

The `AnalysisManager` prepares the analysis environment by:

1. Creating a storage folder for the analysis
2. Copying the target file (if applicable)
3. Configuring network routing based on task options
4. Building analysis options for the guest

Sources: [cuckoo/core/scheduler.py:70-145](), [cuckoo/core/scheduler.py:195-232]()

### 4. Network Routing

The `AnalysisManager` configures network routing for the task based on the specified routing option:

- `none`: No internet access
- `internet`: Full internet access through the configured interface
- `vpn`: Internet access through a VPN
- `drop`: Block all non-Cuckoo traffic
- `inetsim`: Redirect traffic to InetSim for simulated services
- `tor`: Route traffic through Tor

```python
def route_network(self):
    """Enable network routing if desired."""
    # Determine the desired routing strategy (none, internet, VPN).
    self.route = self.task.options.get(
        "route", config("routing:routing:route")
    )

    if self.route == "none" or self.route == "drop":
        self.interface = None
        self.rt_table = None
    elif self.route == "inetsim":
        # InetSim configuration...
    elif self.route == "tor":
        # Tor configuration...
    elif self.route == "internet":
        self.interface = config("routing:routing:internet")
        self.rt_table = config("routing:routing:rt_table")
    elif self.route in config("routing:vpn:vpns"):
        self.interface = config("routing:%s:interface" % self.route)
        self.rt_table = config("routing:%s:rt_table" % self.route)
    else:
        log.warning("Unknown network routing destination specified")
        self.route = "none"
        self.interface = None
        self.rt_table = None
```

The routing configuration is implemented by communicating with the rooter service via a Unix socket. The rooter service is a privileged component that can modify system routing tables and firewall rules.

Sources: [cuckoo/core/scheduler.py:234-302](), [cuckoo/core/rooter.py:17-58](), [cuckoo/apps/rooter.py:13-456]()

### 5. Virtual Machine Execution

The `AnalysisManager` starts the virtual machine, configures it through the machinery module, and initiates the analysis. The guest agent in the virtual machine executes the target sample and communicates with the host's result server.

Sources: [cuckoo/core/scheduler.py:415-546]()

### 6. Result Collection

The Result Server collects analysis data from the guest during execution. After the analysis completes or times out, the `AnalysisManager`:

1. Takes a memory dump (if configured)
2. Stops the virtual machine
3. Disables network routing
4. Releases the machine back to the pool

Sources: [cuckoo/core/scheduler.py:595-694]()

### 7. Result Processing

After the analysis completes, the results are processed to extract behavioral information, match signatures, and generate reports. This can be done either:

1. Immediately after analysis (if `process_results` is enabled in the configuration)
2. Later by a separate process (the processing utility)

```python
def process_results(self):
    """Process the analysis results and generate the enabled reports."""
    # Run processing modules
    results = RunProcessing(task=self.task).run()
    
    # Run signature modules
    RunSignatures(results=results).run()
    
    # Run reporting modules
    RunReporting(task=self.task, results=results).run()
```

Sources: [cuckoo/core/scheduler.py:697-748]()

## Task Queuing and Priority

Tasks are queued in the database and fetched by the scheduler based on:

1. **Priority**: Higher priority tasks are processed first
2. **Added Time**: Older tasks take precedence over newer ones

The database implementation uses SQLAlchemy and supports multiple database backends (SQLite, PostgreSQL, MySQL).

```python
row = q.order_by(Task.priority.desc(), Task.added_on).first()
```

Sources: [cuckoo/core/database.py:693](), [cuckoo/core/database.py:420-816]()

## Machine Management

Analysis machines are managed by the machinery module, which provides a common interface for different virtualization backends (VirtualBox, KVM, etc.). The scheduler:

1. Acquires a machine that matches the task requirements (platform, tags)
2. Locks the machine to prevent concurrent use
3. Releases the machine back to the pool after analysis

```python
def acquire_machine(self):
    """Acquire an analysis machine from the pool of available ones."""
    machine = None
    
    # Start a loop to acquire the a machine to run the analysis on.
    while True:
        machine_lock.acquire()
        
        # If no machines are available, wait and try again
        if not machinery.availables():
            machine_lock.release()
            time.sleep(1)
            continue
            
        # Acquire a machine matching task requirements
        machine = machinery.acquire(
            machine_id=self.task.machine,
            platform=self.task.platform,
            tags=self.task.tags
        )
        
        if not machine:
            machine_lock.release()
            time.sleep(1)
        else:
            break
            
    self.machine = machine
```

Sources: [cuckoo/core/scheduler.py:154-194](), [cuckoo/core/database.py:819-837]()

## Concurrency and Resource Management

The scheduler is designed to handle multiple concurrent analyses. It manages resource utilization through:

1. **Machine locks**: Ensures each machine is used by only one task at a time
2. **Thread management**: Each analysis runs in its own thread
3. **Semaphores**: Limits the number of machines that can be started simultaneously

```python
# Maximum number of VMs to start simultaneously
max_vmstartup_count = self.cfg.cuckoo.max_vmstartup_count
if max_vmstartup_count:
    machine_lock = threading.Semaphore(max_vmstartup_count)
else:
    machine_lock = threading.Lock()
```

Sources: [cuckoo/core/scheduler.py:855-859]()

## Error Handling and Recovery

The scheduler includes error handling mechanisms to deal with failures:

1. **Task status tracking**: Failed tasks are marked with the appropriate status
2. **Exception handling**: Captures and logs exceptions during analysis
3. **Cleanup**: Ensures resources are released even if analysis fails

If a task fails during analysis, the `AnalysisManager` will:

1. Stop the virtual machine
2. Release resources
3. Update the task status to indicate the failure
4. Log the error

Sources: [cuckoo/core/scheduler.py:799-810](), [cuckoo/core/scheduler.py:546-594]()

## Customization Points

The scheduler behavior can be customized through the Cuckoo configuration:

1. **Analysis timeout**: Maximum duration for an analysis
2. **Processing options**: Whether to process results immediately
3. **Routing options**: Network routing configuration
4. **Machine options**: Virtual machine configurations

These options can be specified globally in the configuration or per-task during submission.

Sources: [cuckoo/core/scheduler.py:195-232](), [cuckoo/private/cwd/conf/routing.conf:1-94]()

## Scheduler Initialization and Startup

```mermaid
flowchart TD
    A["Cuckoo Startup"] --> B["Scheduler Initialization"]
    B --> C["Load Machinery Module"]
    C --> D["Initialize Machinery"]
    D --> E["Check Available Machines"]
    E --> F["Clean Network Routes"]
    F --> G["Start Task Loop"]
    G --> H["Database Query"]
    H --> I{"Task Available?"}
    I -->|"Yes"| J["Create AnalysisManager"]
    J --> K["Run Analysis"]
    K --> G
    I -->|"No"| L["Wait"]
    L --> G
```

The scheduler is initialized when Cuckoo starts up. Key initialization steps include:

1. Loading the configured machinery module
2. Initializing the machinery
3. Checking for available analysis machines
4. Cleaning up any stale network routes
5. Starting the main task loop

Sources: [cuckoo/core/scheduler.py:849-931]()

## Conclusion

The scheduler is a critical component of Cuckoo Sandbox that manages the full lifecycle of analysis tasks. It coordinates the assignment of tasks to machines, manages their execution, and handles result processing. Understanding the scheduler and task lifecycle is essential for troubleshooting issues, optimizing performance, and customizing Cuckoo for specific needs.

---

# Page: Result Server

# Result Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/analyzer.py](analyzer/windows/analyzer.py)
- [analyzer/windows/lib/api/process.py](analyzer/windows/lib/api/process.py)
- [analyzer/windows/lib/api/screenshot.py](analyzer/windows/lib/api/screenshot.py)
- [analyzer/windows/lib/common/abstracts.py](analyzer/windows/lib/common/abstracts.py)
- [analyzer/windows/lib/common/constants.py](analyzer/windows/lib/common/constants.py)
- [analyzer/windows/lib/common/exceptions.py](analyzer/windows/lib/common/exceptions.py)
- [analyzer/windows/lib/core/packages.py](analyzer/windows/lib/core/packages.py)
- [analyzer/windows/lib/core/privileges.py](analyzer/windows/lib/core/privileges.py)
- [analyzer/windows/lib/core/startup.py](analyzer/windows/lib/core/startup.py)
- [cuckoo/common/netlog.py](cuckoo/common/netlog.py)
- [cuckoo/core/resultserver.py](cuckoo/core/resultserver.py)
- [cuckoo/data/signatures/__init__.py](cuckoo/data/signatures/__init__.py)
- [cuckoo/data/signatures/extractor/__init__.py](cuckoo/data/signatures/extractor/__init__.py)
- [cuckoo/data/signatures/linux/__init__.py](cuckoo/data/signatures/linux/__init__.py)
- [cuckoo/processing/behavior.py](cuckoo/processing/behavior.py)
- [cuckoo/processing/debug.py](cuckoo/processing/debug.py)
- [cuckoo/processing/extracted.py](cuckoo/processing/extracted.py)
- [cuckoo/processing/platform/windows.py](cuckoo/processing/platform/windows.py)
- [cuckoo/web/src/scss/components/_errors.scss](cuckoo/web/src/scss/components/_errors.scss)
- [cuckoo/web/templates/analysis/pages/sidebar.html](cuckoo/web/templates/analysis/pages/sidebar.html)
- [cuckoo/web/templates/analysis/pages/summary/_errors.html](cuckoo/web/templates/analysis/pages/summary/_errors.html)
- [cuckoo/web/templates/analysis/pages/summary/_info.html](cuckoo/web/templates/analysis/pages/summary/_info.html)
- [tests/files/jsbeautifier1.js](tests/files/jsbeautifier1.js)
- [tests/test_resultserver.py](tests/test_resultserver.py)

</details>



The Result Server is a critical component in Cuckoo Sandbox responsible for collecting and storing analysis data from guest VMs running malware samples. It serves as the communication bridge between the guest analysis environment and the host system, enabling the transfer of files, logs, and behavioral data for further processing.

## Overview

The Result Server operates as a TCP server that listens for connections from the analyzer running in guest VMs. It receives various types of data, including captured files, screenshots, analysis logs, and behavioral monitoring information (in BSON format). The component is optimized for efficiency using Gevent, providing significantly better performance than traditional threading approaches.

```mermaid
graph TD
    subgraph "Guest VM Environment"
        Analyzer["Analyzer (analyzer.py)"]
        PipeServer["Pipe Server"]
        LogPipe["Log Pipe Server"]
        MonitorDLL["Monitor DLL"]
    end
    
    subgraph "Host Environment"
        ResultServer["Result Server"]
        subgraph "Protocol Handlers"
            FileUpload["FileUpload Handler"]
            LogHandler["LogHandler"]
            BsonStore["BsonStore Handler"]
        end
        Storage["Analysis Storage"]
    end
    
    Analyzer --> ResultServer
    PipeServer --> ResultServer
    LogPipe --> ResultServer
    MonitorDLL --> ResultServer
    
    ResultServer --> FileUpload
    ResultServer --> LogHandler
    ResultServer --> BsonStore
    
    FileUpload --> Storage
    LogHandler --> Storage
    BsonStore --> Storage
```

Sources:
- [cuckoo/core/resultserver.py:366-425]()
- [analyzer/windows/analyzer.py:414-497]()

## Core Components

### ResultServer Class

The `ResultServer` class is a singleton that manages the creation of the server, handling of connections, and task management.

```mermaid
classDiagram
    class ResultServer {
        __metaclass__ = Singleton
        +__init__()
        +add_task(task, machine)
        +del_task(task, machine)
        +create_server(sock, pool_size)
    }
    
    class GeventResultServerWorker {
        +commands
        +task_mgmt_lock
        +tasks
        +handlers
        +do_run()
        +add_task(task_id, ipaddr)
        +del_task(task_id, ipaddr)
        +handle(sock, addr)
        +negotiate_protocol(task_id, ctx)
    }
    
    ResultServer --> GeventResultServerWorker : creates
```

Sources:
- [cuckoo/core/resultserver.py:366-425]()
- [cuckoo/core/resultserver.py:239-365]()

### GeventResultServerWorker

The `GeventResultServerWorker` class is responsible for handling connections from the guest VMs. It uses Gevent for improved performance over traditional threading.

Key functionalities include:
- Task management (adding/removing tasks)
- Connection handling
- Protocol negotiation and dispatch

### Protocol Handlers

The Result Server supports multiple protocol handlers for different types of data:

| Handler | Purpose | Description |
|---------|---------|-------------|
| `FileUpload` | File uploads | Handles files from the guest VM (screenshots, dropped files, etc.) |
| `LogHandler` | Log collection | Collects analysis logs from the guest VM |
| `BsonStore` | Behavioral data | Handles BSON-formatted behavioral data (API calls, etc.) |

Sources:
- [cuckoo/core/resultserver.py:151-238]()
- [cuckoo/core/resultserver.py:198-216]()
- [cuckoo/core/resultserver.py:217-238]()

## Communication Flow

The Result Server uses a specific protocol for communication with the analyzer in the guest VM:

```mermaid
sequenceDiagram
    participant Analyzer as "Analyzer (Guest VM)"
    participant RS as "Result Server (Host)"
    participant Storage as "Storage (Host)"
    
    Note over Analyzer,RS: Task Initialization
    RS->>RS: Bind to IP and port
    Analyzer->>RS: Connect
    
    Note over Analyzer,RS: Protocol Negotiation
    Analyzer->>RS: Send command (FILE/LOG/BSON)
    RS->>RS: Select appropriate protocol handler
    
    Note over Analyzer,RS: Data Transfer
    alt File Upload
        Analyzer->>RS: Send file path
        Analyzer->>RS: Send file content
        RS->>Storage: Store file
    else Log Handler
        Analyzer->>RS: Send log data
        RS->>Storage: Store log
    else BSON Store
        Analyzer->>RS: Send BSON data
        RS->>Storage: Store BSON data
    end
    
    Note over Analyzer,RS: Analysis Completion
    Analyzer->>RS: Close connection
    RS->>RS: Cleanup handlers
```

Sources:
- [cuckoo/core/resultserver.py:298-364]()
- [analyzer/windows/analyzer.py:476-494]()

## Implementation Details

### Initialization

The Result Server is initialized during Cuckoo startup:

1. It binds to the IP and port specified in the configuration
2. It creates a thread that runs the server
3. It initializes a pool of workers to handle connections

### Task Management

For each analysis task:

1. The task is registered with the Result Server using `add_task(task, machine)`
2. The Result Server maps the machine's IP address to the task ID
3. When the analysis completes, `del_task(task, machine)` is called to clean up

### Security Measures

The Result Server implements several security features:

- Path validation to prevent directory traversal
- Constraints on uploadable file types and locations
- File size limits
- Prevention of file overwriting
- Banned character filtering in filenames

```python
# Example of path validation from resultserver.py
def netlog_sanitize_fname(path):
    path = path.replace("\\", "/")
    dir_part, name = os.path.split(path)
    if dir_part not in RESULT_UPLOADABLE:
        raise CuckooOperationalError("Netlog client requested banned path: %r"
                                     % path)
    if any(c in BANNED_PATH_CHARS for c in name):
        for c in BANNED_PATH_CHARS:
            path = path.replace(c, "X")
    return path
```

Sources:
- [cuckoo/core/resultserver.py:45-56]()
- [cuckoo/core/resultserver.py:29-38]()

## Integration with Analyzer

The analyzer running in the guest VM connects to the Result Server using several components:

1. **Command Pipe Server**: Handles commands within the guest VM
2. **Log Pipe Server**: Forwards logs to the Result Server
3. **Upload mechanism**: Uses `upload_to_host` function to send files

```python
# Example from analyzer.py showing the initialization of pipe servers
self.command_pipe = PipeServer(
    PipeDispatcher, self.config.pipe, message=True,
    dispatcher=CommandPipeHandler(self)
)
self.command_pipe.daemon = True
self.command_pipe.start()

# Log pipe server
self.log_pipe_server = PipeServer(
    PipeForwarder, self.config.logpipe, destination=destination
)
self.log_pipe_server.daemon = True
self.log_pipe_server.start()
```

Sources:
- [analyzer/windows/analyzer.py:476-494]()
- [analyzer/windows/lib/common/results.py]() (reference to upload_to_host)

## Data Processing

After the Result Server collects data, the processing modules use this data to:

1. Extract behavioral information
2. Generate static analysis reports
3. Create network traffic analysis
4. Process memory dumps
5. Match signatures for threat detection

The `BsonParser` class in `netlog.py` plays a crucial role in processing behavioral data by:
- Parsing BSON streams from the monitor
- Converting arguments to appropriate types
- Tracking processes and API calls
- Generating events for further processing

Sources:
- [cuckoo/common/netlog.py:57-336]()
- [cuckoo/processing/behavior.py:230-373]()

## Configuration

The Result Server configuration is defined in the Cuckoo configuration file:

```ini
[cuckoo]
[resultserver]
# The Result Server IP address and port to which the analysis machines
# are connecting.
ip = 192.168.56.1
port = 2042

# Maximum size of uploaded files from VM (screenshots, dropped files, log files)
upload_max_size = 128000000

# Pool size for the worker threads
pool_size = 0
```

Sources:
- [cuckoo/core/resultserver.py:370-399]()

## Performance Considerations

The Result Server uses Gevent for handling connections, which provides significant performance improvements over traditional threading:

1. It uses lightweight green threads (greenlets) instead of OS threads
2. It can handle many concurrent connections with minimal overhead
3. It provides a pool of workers to distribute the load

Sources:
- [cuckoo/core/resultserver.py:239-252]()

## Debugging and Troubleshooting

Common issues with the Result Server include:

1. **Network connectivity problems**: Ensure the guest VM can reach the host on the configured IP and port
2. **Port conflicts**: Check if another application is using the Result Server port
3. **File permission issues**: Verify that Cuckoo has write permissions to the analysis directories

Error messages related to Result Server issues can be found in:
- The Cuckoo log
- The analysis debug information under the "errors" field

Sources:
- [cuckoo/processing/debug.py:34-104]()
- [cuckoo/web/templates/analysis/pages/summary/_errors.html:1-46]()

## Integration with Other Components

The Result Server integrates with other Cuckoo components:

```mermaid
graph TD
    subgraph "Core System"
        Core["Cuckoo Core"]
        TaskDB[(Task Database)]
        Scheduler["Scheduler"]
    end
    
    subgraph "Analysis Engine"
        ResultServer["Result Server"]
        Machinery["Machinery Manager"]
        Analyzer["Guest VM Analyzer"]
    end
    
    subgraph "Post-Processing"
        Processing["Processing Modules"]
        Signatures["Signature Engine"]
        Reporting["Reporting Modules"]
    end
    
    Core --> Scheduler
    Scheduler --> Machinery
    Machinery --> Analyzer
    Analyzer --> ResultServer
    ResultServer --> Processing
    Processing --> Signatures
    Signatures --> Reporting
```

Sources:
- The high-level systems overview diagram provided

## Conclusion

The Result Server is a fundamental component of Cuckoo Sandbox that enables the collection and transfer of analysis data from guest VMs to the host system. Its efficient design using Gevent allows for high performance, and its modular protocol handlers provide flexibility for different types of data. Understanding the Result Server is crucial for troubleshooting analysis issues and extending Cuckoo's functionality.

For more information about the Processing system that works with the data collected by the Result Server, see [Processing and Reporting System](#4).

---

# Page: Analysis Systems

# Analysis Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/darwin/lib/core/data/signatures.yml](analyzer/darwin/lib/core/data/signatures.yml)
- [analyzer/darwin/lib/core/data/types.yml](analyzer/darwin/lib/core/data/types.yml)
- [analyzer/darwin/lib/core/filetimes.py](analyzer/darwin/lib/core/filetimes.py)
- [analyzer/darwin/lib/core/host.py](analyzer/darwin/lib/core/host.py)
- [analyzer/darwin/lib/dtrace/apicalls.d](analyzer/darwin/lib/dtrace/apicalls.d)
- [analyzer/darwin/lib/dtrace/apicalls.py](analyzer/darwin/lib/dtrace/apicalls.py)
- [analyzer/darwin/lib/dtrace/autoprobes.py](analyzer/darwin/lib/dtrace/autoprobes.py)
- [analyzer/windows/analyzer.py](analyzer/windows/analyzer.py)
- [analyzer/windows/lib/api/process.py](analyzer/windows/lib/api/process.py)
- [analyzer/windows/lib/api/screenshot.py](analyzer/windows/lib/api/screenshot.py)
- [analyzer/windows/lib/common/abstracts.py](analyzer/windows/lib/common/abstracts.py)
- [analyzer/windows/lib/common/constants.py](analyzer/windows/lib/common/constants.py)
- [analyzer/windows/lib/common/exceptions.py](analyzer/windows/lib/common/exceptions.py)
- [analyzer/windows/lib/core/packages.py](analyzer/windows/lib/core/packages.py)
- [analyzer/windows/lib/core/privileges.py](analyzer/windows/lib/core/privileges.py)
- [analyzer/windows/lib/core/startup.py](analyzer/windows/lib/core/startup.py)
- [cuckoo/core/guest.py](cuckoo/core/guest.py)
- [cuckoo/data/agent/agent.py](cuckoo/data/agent/agent.py)
- [cuckoo/data/analyzer/linux/modules/auxiliary/stap.py](cuckoo/data/analyzer/linux/modules/auxiliary/stap.py)
- [cuckoo/data/analyzer/linux/modules/packages/generic.py](cuckoo/data/analyzer/linux/modules/packages/generic.py)
- [cuckoo/processing/platform/linux.py](cuckoo/processing/platform/linux.py)
- [docs/book/installation/guest/index.rst](docs/book/installation/guest/index.rst)
- [docs/book/installation/guest/linux.rst](docs/book/installation/guest/linux.rst)
- [stuff/systemtap/escape_delimiters.patch](stuff/systemtap/escape_delimiters.patch)
- [stuff/systemtap/expand_execve_envp.patch](stuff/systemtap/expand_execve_envp.patch)
- [stuff/systemtap/strace.stp](stuff/systemtap/strace.stp)
- [tests/files/log.stap](tests/files/log.stap)
- [tests/test_guest.py](tests/test_guest.py)
- [tests/test_stap.py](tests/test_stap.py)

</details>



This page documents the analysis systems in Cuckoo Sandbox that are responsible for executing malware samples in isolated guest environments and monitoring their behavior. The analysis systems are platform-specific components that run inside the guest virtual machines and collect detailed information about malware activities. For information about how the analysis results are processed, see [Processing and Reporting System](#4).

## Overview

Cuckoo Sandbox supports three different operating system platforms for malware analysis:

1. **Windows** - The most feature-rich analysis system, using DLL injection and API hooking
2. **Linux** - Leveraging SystemTap for system call tracing 
3. **macOS (Darwin)** - Using DTrace for API call monitoring

Each of these systems shares a similar high-level architecture but uses platform-specific techniques for monitoring malware behavior.

```mermaid
graph TD
    subgraph "Analysis Systems Architecture"
        subgraph "Guest Environment"
            Analyzer["Analyzer Component"]
            Packages["Analysis Packages"]
            Monitoring["Monitoring Component"]
            Agent["Cuckoo Agent"]
        end
        
        subgraph "Host Environment"
            ResultServer["Result Server"]
            Processing["Processing Modules"]
        end
    
        Analyzer --> Packages
        Analyzer --> Monitoring
        Agent <--> ResultServer
        Monitoring --> Agent
        ResultServer --> Processing
    end
```

Sources: 
- [analyzer/windows/analyzer.py:414-797]()
- [cuckoo/core/guest.py:32-186]()

## Windows Analysis System

The Windows Analysis System is the most mature analysis system in Cuckoo Sandbox. It runs inside Windows guest VMs and provides detailed monitoring of malware behavior through DLL injection and API hooking.

### Core Components

```mermaid
classDiagram
    class Analyzer {
        +config
        +target
        +files: Files
        +process_list: ProcessList
        +package
        +prepare()
        +run()
        +complete()
    }
    
    class Package {
        +start(target)
        +check()
        +finish()
        +execute(path, args)
    }
    
    class Process {
        +execute(path, args)
        +inject(dll, apc, track)
        +terminate()
        +dump_memory()
    }
    
    class Files {
        +add_file(filepath, pid)
        +delete_file(filepath, pid)
        +move_file(oldpath, newpath, pid)
        +dump_files()
    }
    
    class ProcessList {
        +add_pid(pid, track)
        +has_pid(pid)
        +remove_pid(pid)
    }
    
    class CommandPipeHandler {
        +dispatch(data)
        -_handle_debug(data)
        -_handle_info(data)
        -_handle_process(data)
        -_handle_file_new(data)
    }
    
    Analyzer o-- Files
    Analyzer o-- ProcessList
    Analyzer o-- Package
    Analyzer --> CommandPipeHandler
    Package --> Process : creates
```

Sources:
- [analyzer/windows/analyzer.py:414-462]()
- [analyzer/windows/lib/common/abstracts.py:15-187]()
- [analyzer/windows/lib/api/process.py:108-586]()

### Analysis Workflow

The Windows Analysis System follows this workflow:

```mermaid
sequenceDiagram
    participant A as "Analyzer"
    participant P as "Package"
    participant Proc as "Process"
    participant M as "Monitor DLL"
    participant R as "Result Server"
    
    A->>A: prepare()
    Note over A: Set up pipe servers for communication
    A->>P: start(target)
    P->>Proc: execute(path, args)
    Proc->>Proc: inject(monitor.dll)
    Proc-->>M: Load and initialize
    
    rect rgb(240, 240, 240)
        Note over A,R: Analysis Loop
        loop Until timeout or completion
            M->>A: Report via pipe server
            M->>R: Send logs
            A->>P: check()
        end
    end
    
    A->>P: finish()
    Note over P: Memory dumps if enabled
    A->>A: complete()
    Note over A: Clean up resources
```

Sources:
- [analyzer/windows/analyzer.py:526-797]()
- [analyzer/windows/lib/common/abstracts.py:38-187]()

### Pipe Communication System

A key component of the Windows Analysis System is the pipe communication system, which allows for communication between the analyzer and the injected monitor DLLs:

```mermaid
graph TD
    subgraph "Pipe Communication"
        CP["Command Pipe Server"]
        LP["Log Pipe Server"]
        CPH["CommandPipeHandler"]
        
        subgraph "Monitored Processes"
            P1["Process 1"]
            P2["Process 2"]
            M1["Monitor DLL"]
            M2["Monitor DLL"]
        end
    end
    
    P1 -- "Monitored by" --> M1
    P2 -- "Monitored by" --> M2
    M1 -- "Commands/Results" --> CP
    M2 -- "Commands/Results" --> CP
    M1 -- "API Logs" --> LP
    M2 -- "API Logs" --> LP
    CP -- "Dispatch" --> CPH
    LP -- "Forward" --> RS["Result Server"]
```

Sources:
- [analyzer/windows/analyzer.py:171-413]()
- [analyzer/windows/analyzer.py:477-494]()

## Linux Analysis System

The Linux Analysis System uses SystemTap for system call tracing to monitor malware behavior in Linux guest VMs.

### Architecture

```mermaid
classDiagram
    class LinuxSystemTap {
        +processes: list
        +forkmap: dict
        +parse(path)
        +pre_hook(syscall)
        +post_hook(syscall)
        +run()
    }
    
    class StapParser {
        +fd
        +__iter__()
        +parse_args(args)
        +parse_array(argstr)
        +parse_struct(argstr)
    }
    
    class FilteredProcessLog {
        +eventstream
        +kwfilters
        +__iter__()
    }
    
    class STAP {
        +start()
        +stop()
    }
    
    LinuxSystemTap --> StapParser : uses
    LinuxSystemTap --> FilteredProcessLog : creates
    STAP --> StapParser : produces logs for
```

Sources:
- [cuckoo/processing/platform/linux.py:32-106]()
- [cuckoo/processing/platform/linux.py:110-205]()
- [cuckoo/data/analyzer/linux/modules/auxiliary/stap.py:16-73]()

### SystemTap Integration

SystemTap is a kernel-level monitoring tool that allows the Linux Analysis System to trace system calls without modifying the analyzed program:

```mermaid
graph TD
    subgraph "Linux Guest VM"
        A["Linux Analyzer"]
        S["SystemTap Module"]
        M["Malware Sample"]
        L["stap.log"]
    end
    
    subgraph "Host Environment"
        P["LinuxSystemTap Processor"]
        R["Analysis Results"]
    end
    
    A --> S
    A --> M
    S -- "Monitor syscalls" --> M
    S -- "Generate" --> L
    L -- "Uploaded to" --> P
    P -- "Creates" --> R
```

Sources:
- [cuckoo/data/analyzer/linux/modules/auxiliary/stap.py:16-73]()
- [stuff/systemtap/strace.stp:1-76]()

### SystemTap Data Flow

The Linux Analysis System processes SystemTap logs to extract behavior information:

```mermaid
sequenceDiagram
    participant S as "STAP Auxiliary"
    participant K as "Kernel Module"
    participant L as "Log File"
    participant P as "StapParser"
    participant LS as "LinuxSystemTap"
    
    S->>K: Load stap_.ko kernel module
    K->>L: Capture syscalls
    S->>L: Upload to host
    P->>L: Parse log file
    P->>LS: Provide syscall events
    LS->>LS: Build process tree
    LS->>LS: Track behaviors
```

Sources:
- [cuckoo/processing/platform/linux.py:32-106]()
- [tests/test_stap.py:9-312]()
- [docs/book/installation/guest/linux.rst:1-113]()

## macOS (Darwin) Analysis System

The macOS Analysis System uses DTrace for API call tracing to monitor malware behavior in macOS guest VMs.

### Architecture

```mermaid
classDiagram
    class CuckooHost {
        +sockets: dict
        +descriptions: dict
        +launch_times: dict
        +send_api(thing)
        -_send_api_description(lookup_idx, thing)
        -_send_new_process(thing)
    }
    
    class apicalls {
        +apicalls(target)
        -_dtrace_command_line(target)
        -_parse_entry(entry)
    }
    
    class autoprobes {
        +generate_probes(definitions, output_path)
        -probe_from_definition(definition, types)
        -entry_probe_from_definition(df)
        -return_probe_from_definition(df, types)
    }
    
    apicalls --> autoprobes : uses
    apicalls --> CuckooHost : sends data to
```

Sources:
- [analyzer/darwin/lib/core/host.py:17-234]()
- [analyzer/darwin/lib/dtrace/apicalls.py:18-104]()
- [analyzer/darwin/lib/dtrace/autoprobes.py:10-296]()

### DTrace Integration

DTrace is used to monitor API calls in the macOS guest:

```mermaid
graph TD
    subgraph "macOS Guest VM"
        A["macOS Analyzer"]
        D["DTrace Probes"]
        M["Malware Sample"]
        L["API Call Logs"]
    end
    
    subgraph "Host Environment"
        CH["CuckooHost"]
        R["Analysis Results"]
    end
    
    A --> D
    A --> M
    D -- "Monitor API calls" --> M
    D -- "Generate" --> L
    L -- "Sent to" --> CH
    CH -- "Creates" --> R
```

Sources:
- [analyzer/darwin/lib/dtrace/apicalls.d:1-89]()
- [analyzer/darwin/lib/dtrace/apicalls.py:18-104]()

### API Call Handling

The macOS Analysis System captures and processes API calls:

```mermaid
sequenceDiagram
    participant AP as "apicalls.py"
    participant DT as "DTrace"
    participant P as "Probes.d"
    participant M as "Malware"
    participant CH as "CuckooHost"
    participant RS as "Result Server"
    
    AP->>P: generate_probes()
    AP->>DT: Start DTrace monitoring
    DT->>M: Monitor execution
    
    loop During Execution
        M->>DT: API Call
        DT->>AP: Log API Call
        AP->>CH: send_api(call)
        CH->>RS: Send formatted API call
    end
```

Sources:
- [analyzer/darwin/lib/core/host.py:46-92]()
- [analyzer/darwin/lib/dtrace/apicalls.py:46-92]()
- [analyzer/darwin/lib/core/data/signatures.yml:1-142]()

## Cross-Platform Components

Some components are shared or work similarly across all analysis systems:

### Analysis Packages

Analysis packages are responsible for executing different types of files in the guest environment:

```mermaid
classDiagram
    class Package {
        +start(target)
        +check()
        +finish()
        +execute(path, args)
        +package_files()
    }
    
    class WindowsPackages {
        +exe
        +dll
        +pdf
        +doc
        +xls
        +python
    }
    
    class LinuxPackages {
        +generic
    }
    
    class DarwinPackages {
        +macho
        +script
    }
    
    Package <|-- WindowsPackages
    Package <|-- LinuxPackages
    Package <|-- DarwinPackages
```

Sources:
- [analyzer/windows/lib/common/abstracts.py:15-187]()
- [analyzer/windows/lib/core/packages.py:6-82]()
- [cuckoo/data/analyzer/linux/modules/packages/generic.py:1-18]()

### Guest to Host Communication

All analysis systems communicate with the Cuckoo host:

```mermaid
sequenceDiagram
    participant H as "Cuckoo Host"
    participant GM as "GuestManager"
    participant A as "Agent"
    participant AN as "Analyzer"
    
    H->>GM: start_analysis(options, monitor)
    GM->>A: upload_analyzer(monitor)
    GM->>A: add_config(options)
    GM->>A: upload sample
    A->>AN: Execute analyzer
    
    loop During Analysis
        AN->>H: Send logs to Result Server
    end
    
    AN->>A: Analysis complete
    GM->>H: Return results
```

Sources:
- [cuckoo/core/guest.py:32-87]()
- [cuckoo/core/guest.py:269-867]()

## Summary

Cuckoo's Analysis Systems provide platform-specific execution and monitoring capabilities for malware analysis across Windows, Linux, and macOS environments. Each system uses native techniques (DLL injection, SystemTap, or DTrace) to gather behavioral data while maintaining isolation between the malware and the host system.

The modular architecture allows for consistent processing of results regardless of the guest platform, making Cuckoo a versatile malware analysis tool capable of handling various types of malicious software across different operating systems.

Sources:
- [analyzer/windows/analyzer.py:414-797]()
- [cuckoo/processing/platform/linux.py:32-106]()
- [analyzer/darwin/lib/core/host.py:17-234]()

---

# Page: Windows Analyzer

# Windows Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/analyzer.py](analyzer/windows/analyzer.py)
- [analyzer/windows/lib/api/process.py](analyzer/windows/lib/api/process.py)
- [analyzer/windows/lib/api/screenshot.py](analyzer/windows/lib/api/screenshot.py)
- [analyzer/windows/lib/common/abstracts.py](analyzer/windows/lib/common/abstracts.py)
- [analyzer/windows/lib/common/constants.py](analyzer/windows/lib/common/constants.py)
- [analyzer/windows/lib/common/exceptions.py](analyzer/windows/lib/common/exceptions.py)
- [analyzer/windows/lib/core/packages.py](analyzer/windows/lib/core/packages.py)
- [analyzer/windows/lib/core/privileges.py](analyzer/windows/lib/core/privileges.py)
- [analyzer/windows/lib/core/startup.py](analyzer/windows/lib/core/startup.py)
- [conftest.py](conftest.py)
- [cuckoo/core/log.py](cuckoo/core/log.py)
- [cuckoo/data/analyzer/windows/analyzer.py](cuckoo/data/analyzer/windows/analyzer.py)
- [cuckoo/data/analyzer/windows/lib/api/process.py](cuckoo/data/analyzer/windows/lib/api/process.py)
- [cuckoo/data/analyzer/windows/lib/common/abstracts.py](cuckoo/data/analyzer/windows/lib/common/abstracts.py)
- [cuckoo/data/analyzer/windows/lib/common/decide.py](cuckoo/data/analyzer/windows/lib/common/decide.py)
- [cuckoo/data/analyzer/windows/lib/common/results.py](cuckoo/data/analyzer/windows/lib/common/results.py)
- [cuckoo/data/analyzer/windows/lib/core/ioctl.py](cuckoo/data/analyzer/windows/lib/core/ioctl.py)
- [cuckoo/data/analyzer/windows/lib/core/pipe.py](cuckoo/data/analyzer/windows/lib/core/pipe.py)
- [cuckoo/data/analyzer/windows/lib/core/startup.py](cuckoo/data/analyzer/windows/lib/core/startup.py)
- [cuckoo/data/analyzer/windows/modules/auxiliary/dumptls.py](cuckoo/data/analyzer/windows/modules/auxiliary/dumptls.py)
- [cuckoo/data/analyzer/windows/modules/auxiliary/screenshots.py](cuckoo/data/analyzer/windows/modules/auxiliary/screenshots.py)
- [cuckoo/private/cwd/hashes.txt](cuckoo/private/cwd/hashes.txt)
- [tests/files/mzdos0](tests/files/mzdos0)
- [tests/test_log.py](tests/test_log.py)
- [tests/windows/test_analyzer.py](tests/windows/test_analyzer.py)
- [tests/windows/test_dumptls.py](tests/windows/test_dumptls.py)
- [tests/windows/test_netlog.py](tests/windows/test_netlog.py)
- [tests/windows/test_process.py](tests/windows/test_process.py)
- [tests/windows/test_screenshot.py](tests/windows/test_screenshot.py)

</details>



The Windows Analyzer is the core component of Cuckoo Sandbox responsible for performing dynamic analysis of malware samples within a Windows guest virtual machine. It orchestrates the execution of submitted samples, monitors their behavior through various mechanisms, and reports the findings back to the Cuckoo host. For information about analyzers for other platforms, see [Linux Analyzer](#3.2) and [macOS (Darwin) Analyzer](#3.3).

## Architecture Overview

The Windows Analyzer uses a modular architecture consisting of several key components that work together to perform dynamic analysis:

```mermaid
graph TD
    subgraph "Windows Analyzer Components"
        Analyzer["Analyzer Class"] --> ProcessList["ProcessList Class"]
        Analyzer --> Files["Files Class"]
        Analyzer --> CommandPipe["CommandPipeHandler Class"]
        Analyzer --> Packages["Package Selection"]
        Analyzer --> AuxModules["Auxiliary Modules"]
        
        CommandPipe --> PipeServer["PipeServer"]
        
        Packages --> ExePkg["exe Package"]
        Packages --> DllPkg["dll Package"]
        Packages --> PDFPkg["pdf Package"]
        Packages --> OfficePkg["Office Packages"]
        
        AuxModules --> Screenshots["Screenshots"]
        AuxModules --> HumanSim["Human Simulation"]
        AuxModules --> Dumping["Memory Dumping"]
    end
    
    subgraph "Monitor Components"
        MonitorDLL["Monitor DLL"] --> APIHooks["API Hooks"]
    end
    
    Analyzer --> Process["Process Class"]
    Process --> MonitorDLL
```

Sources: [analyzer/windows/analyzer.py:414-434](), [analyzer/windows/analyzer.py:41-47](), [analyzer/windows/analyzer.py:128-143]()

The main components of the Windows Analyzer include:

1. **Analyzer Class**: Core orchestrator that manages the entire analysis lifecycle
2. **Process Class**: Handles process creation, monitoring, and DLL injection
3. **Package System**: Specialized modules for handling different file types
4. **CommandPipeHandler**: Manages communication between monitored processes and the analyzer
5. **Files and ProcessList Classes**: Track files and processes during analysis
6. **Auxiliary Modules**: Provide additional functionality such as screenshots

## Analysis Workflow

The Windows Analyzer follows a systematic workflow when analyzing samples:

```mermaid
sequenceDiagram
    participant Host as Cuckoo Host
    participant Analyzer as Windows Analyzer
    participant Package as Analysis Package
    participant Process as Process Management
    participant Monitor as Monitor DLL
    
    Host->>Analyzer: Submit sample
    Analyzer->>Analyzer: prepare()
    Note over Analyzer: Initialize environment, set up pipes
    
    Analyzer->>Analyzer: Select package based on file type
    Analyzer->>Package: Initialize package
    
    Analyzer->>Analyzer: Initialize auxiliary modules
    
    Package->>Process: Execute sample
    Process->>Monitor: Inject monitor DLL
    
    loop Analysis Duration
        Monitor->>Analyzer: Report behavior via pipe
        Analyzer->>Analyzer: Track processes
        Analyzer->>Analyzer: Monitor file operations
        Analyzer->>Analyzer: Check timeout/completion
    end
    
    Analyzer->>Host: Send analysis results
    Analyzer->>Analyzer: Terminate processes
    Analyzer->>Analyzer: Clean up
```

Sources: [analyzer/windows/analyzer.py:526-796](), [analyzer/windows/lib/api/process.py:418-486]()

## Core Components

### Analyzer Class

The `Analyzer` class is the main orchestrator of the entire analysis process. It handles initialization, execution, and cleanup of the analysis environment.

```python
class Analyzer(object):
    """Cuckoo Windows Analyzer.

    This class handles the initialization and execution of the analysis
    procedure, including handling of the pipe server, the auxiliary modules and
    the analysis packages.
    """
```

Key methods:
- `prepare()`: Sets up the environment, establishes communication channels
- `run()`: Main execution loop that runs the analysis
- `complete()`: Performs cleanup after analysis completes

Sources: [analyzer/windows/analyzer.py:414-526](), [analyzer/windows/analyzer.py:526-797]()

### Process Management

The `Process` class is responsible for managing processes during the analysis:

```python
class Process(object):
    """Windows process."""
    first_process = True
    config = None
```

Key functions:
- `execute()`: Creates and executes a process with monitoring
- `inject()`: Injects the Monitor DLL into a process
- `dump_memory()`: Dumps process memory for analysis
- `terminate()`: Terminates a process

This class uses Windows API functions to manipulate processes and inject the monitoring DLL.

Sources: [analyzer/windows/lib/api/process.py:108-587]()

### Command Pipe Handler

The `CommandPipeHandler` class processes commands received from monitored processes through a named pipe:

```python
class CommandPipeHandler(object):
    """Pipe Handler.

    This class handles the notifications received through the Pipe Server and
    decides what to do with them.
    """
```

It handles various commands including:
- Process creation notifications
- File operations (creation, deletion, movement)
- Memory dump requests
- Process termination notifications

Sources: [analyzer/windows/analyzer.py:171-413]()

### Files and Process Tracking

The Windows Analyzer maintains tracking information for files and processes:

```python
class Files(object):
    """Tracks and manages files during analysis."""
    
class ProcessList(object):
    """Maintains a list of processes being analyzed."""
```

The `Files` class tracks files that are created, modified, or deleted during analysis, while the `ProcessList` class maintains a list of processes that are being monitored.

Sources: [analyzer/windows/analyzer.py:41-127](), [analyzer/windows/analyzer.py:128-170]()

## Package System

The Windows Analyzer uses a package-based system to handle different types of files:

```python
def choose_package(file_type, file_name, exports):
    """Choose analysis package due to file type and file extension.
    @param file_type: file type.
    @param file_name: file name.
    @return: package name or None.
    """
```

The package system automatically selects the appropriate package based on file type. Each package knows how to execute its specific file type:

| File Type | Package | Description |
|-----------|---------|-------------|
| EXE | exe | Windows executables |
| DLL | dll | Dynamic-link libraries |
| PDF | pdf | PDF documents (opens with viewer) |
| DOC/DOCX | doc | Word documents (opens with Office) |
| XLS/XLSX | xls | Excel spreadsheets |
| JavaScript | js | JavaScript files |
| URLs | ie | Uses Internet Explorer |
| ZIP | zip | Extracts and analyzes contents |

Sources: [analyzer/windows/lib/core/packages.py:20-82](), [analyzer/windows/lib/common/abstracts.py:15-188]()

## Monitor DLL Injection

A critical aspect of the Windows Analyzer is the injection of the Monitor DLL into processes:

```mermaid
graph TD
    subgraph "Process Execution & Monitoring"
        A["execute()"] --> B["Create Process"]
        B --> C["Inject Monitor DLL"]
        C --> D["Resume Process"]
        D --> E["Monitor Behavior"]
    end
    
    subgraph "DLL Injection Options"
        F["APC Injection"] 
        G["CreateRemoteThread"]
    end
    
    C --> F
    C --> G
```

The Process class uses different injection techniques to ensure the Monitor DLL is properly loaded into target processes.

Sources: [analyzer/windows/lib/api/process.py:278-400](), [analyzer/windows/lib/api/process.py:418-486]()

## Auxiliary Modules

The Windows Analyzer supports auxiliary modules that provide additional functionality:

```python
class Auxiliary(object):
    """Base class for auxiliary modules."""
    
    def __init__(self, options={}, analyzer=None):
        self.options = options
        self.analyzer = analyzer
```

Example auxiliary modules:
- **Screenshots**: Captures periodic screenshots during analysis
- **Human**: Simulates human interaction to bypass anti-analysis techniques
- **Dumptls**: Dumps TLS master secrets for HTTPS analysis
- **Disguise**: Makes the VM appear more like a normal system

Sources: [analyzer/windows/lib/common/abstracts.py:189-201](), [analyzer/windows/modules/auxiliary/screenshots.py:24-88]()

## Communication Channels

The Windows Analyzer establishes two key communication channels:

1. **Command Pipe**: Bidirectional communication between the analyzer and monitored processes
2. **Log Pipe**: One-way channel for sending logs from monitored processes to the Cuckoo host

```python
# Initialize and start the Command Handler pipe server
self.command_pipe = PipeServer(
    PipeDispatcher, self.config.pipe, message=True,
    dispatcher=CommandPipeHandler(self)
)

# Initialize and start the Log Pipe Server
self.log_pipe_server = PipeServer(
    PipeForwarder, self.config.logpipe, destination=destination
)
```

These communication channels enable real-time monitoring and control of the analysis process.

Sources: [analyzer/windows/analyzer.py:479-494](), [analyzer/windows/lib/core/pipe.py:164-214]()

## Analysis Process in Detail

The analysis process follows these detailed steps:

1. **Preparation**: Initialize logging, set privileges, parse configuration
2. **Package Selection**: Automatically select the appropriate package based on file type
3. **Auxiliary Module Initialization**: Start screenshot capture, human simulation, etc.
4. **Sample Execution**: Execute the sample using the selected package
5. **Monitoring**: Track process creation, file operations, and network activity
6. **Data Collection**: Capture screenshots, dump memory, collect created files
7. **Analysis Completion**: Terminate processes, upload data to the Cuckoo host

The analyzer continuously monitors processes until either all monitored processes terminate or the timeout is reached.

Sources: [analyzer/windows/analyzer.py:526-796]()

## Integration with Cuckoo Host

The Windows Analyzer communicates with the Cuckoo host through several mechanisms:

1. **Result Upload**: Files, logs, and other analysis artifacts are uploaded to the host
2. **Configuration**: The host provides analysis configuration
3. **Status Reporting**: The analyzer reports its status to the host

```python
def upload_to_host(file_path, dump_path, pids=[]):
    """Upload a file from guest to host."""
    nc = infd = None
    try:
        nc = NetlogFile()
        nc.init(dump_path, file_path, pids)
        # Upload file data
    except Exception as e:
        log.error("Exception uploading file %r to host: %s", file_path, e)
```

Sources: [analyzer/windows/lib/common/results.py:17-35](), [analyzer/windows/analyzer.py:487-494]()

## Error Handling and Logging

The Windows Analyzer implements comprehensive error handling and logging to ensure analysis reliability:

```python
try:
    # Initialize the main analyzer class.
    analyzer = Analyzer()

    # Run it and wait for the response.
    success = analyzer.run()

    data = {
        "status": "complete",
        "description": success,
    }
except Exception as e:
    # Store the error.
    error_exc = traceback.format_exc()
    error = "%s\n%s" % (e, error_exc)
    data = {
        "status": "exception",
        "description": error_exc,
    }
```

All logs are sent back to the Cuckoo host for later analysis, helping to diagnose any issues that occur during the analysis process.

Sources: [analyzer/windows/analyzer.py:799-857](), [analyzer/windows/lib/core/startup.py:15-31]()

## Conclusion

The Windows Analyzer is a sophisticated dynamic analysis system that combines process monitoring, file tracking, and behavioral analysis to provide comprehensive malware analysis capabilities. By leveraging various techniques such as DLL injection, API hooking, and specialized analysis packages, it can effectively analyze a wide range of malicious software in a controlled environment.

Sources: [analyzer/windows/analyzer.py](), [analyzer/windows/lib/api/process.py](), [analyzer/windows/lib/common/abstracts.py]()

---

# Page: Linux Analyzer

# Linux Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/core/guest.py](cuckoo/core/guest.py)
- [cuckoo/data/agent/agent.py](cuckoo/data/agent/agent.py)
- [cuckoo/data/analyzer/linux/modules/auxiliary/stap.py](cuckoo/data/analyzer/linux/modules/auxiliary/stap.py)
- [cuckoo/data/analyzer/linux/modules/packages/generic.py](cuckoo/data/analyzer/linux/modules/packages/generic.py)
- [cuckoo/processing/platform/linux.py](cuckoo/processing/platform/linux.py)
- [docs/book/installation/guest/index.rst](docs/book/installation/guest/index.rst)
- [docs/book/installation/guest/linux.rst](docs/book/installation/guest/linux.rst)
- [stuff/systemtap/escape_delimiters.patch](stuff/systemtap/escape_delimiters.patch)
- [stuff/systemtap/expand_execve_envp.patch](stuff/systemtap/expand_execve_envp.patch)
- [stuff/systemtap/strace.stp](stuff/systemtap/strace.stp)
- [tests/files/log.stap](tests/files/log.stap)
- [tests/test_guest.py](tests/test_guest.py)
- [tests/test_stap.py](tests/test_stap.py)

</details>



The Linux Analyzer is a component of Cuckoo Sandbox that enables dynamic analysis of malware samples in Linux environments. It traces and captures system calls made by analyzed programs using SystemTap, which provides visibility into the behavior of malware on Linux systems.

For information about analyzing samples on Windows, see [Windows Analyzer](#3.1). For information about macOS analysis, see [macOS (Darwin) Analyzer](#3.3).

## Architecture Overview

The Linux Analyzer consists of several components that work together to analyze samples in a Linux guest virtual machine. The analyzer runs inside the guest VM and captures system activity during execution of the sample.

```mermaid
graph TD
    subgraph "Host System"
        RM["Result Server"] 
        GuestManager["Guest Manager"]
    end
    
    subgraph "Linux Guest VM"
        Agent["Cuckoo Agent"]
        Analyzer["Linux Analyzer"]
        subgraph "Analysis Components"
            SysTap["SystemTap Module"] 
            STAP[".stap Kernel Extension"]
            GenericPkg["Generic Package"]
        end
        AnalysisSample["Analysis Sample"]
    end
    
    GuestManager -- "Uploads analyzer" --> Agent
    Agent -- "Executes" --> Analyzer
    Analyzer -- "Executes" --> GenericPkg
    GenericPkg -- "Executes" --> AnalysisSample
    SysTap -- "Loads" --> STAP
    STAP -- "Monitors syscalls" --> AnalysisSample
    Analyzer -- "Collects results" --> Agent
    Agent -- "Sends results" --> RM
```

Sources: [cuckoo/core/guest.py:367-404](), [cuckoo/data/analyzer/linux/modules/auxiliary/stap.py:1-73]()

## SystemTap Integration

The core feature of the Linux Analyzer is its integration with SystemTap for system call tracing. SystemTap is a tracing and probing tool that allows monitoring of the operations of the Linux kernel.

### SystemTap Workflow

```mermaid
sequenceDiagram
    participant Sample as "Malware Sample"
    participant KernelModule as "stap_.ko Kernel Module"
    participant StapAux as "STAP Auxiliary Module"
    participant LogFile as "stap.log"
    participant Results as "Results Server"
    participant Processing as "LinuxSystemTap Processing"

    StapAux->>KernelModule: Load module with staprun
    KernelModule->>KernelModule: Initialize SystemTap tracing
    Sample->>KernelModule: System calls
    KernelModule->>LogFile: Log system call details
    Note over KernelModule,LogFile: Format: timestamp process@address[pid] syscall(args) = return
    StapAux->>LogFile: Collect log file
    StapAux->>Results: Upload .stap log
    Results->>Processing: Process .stap file
    Processing->>Processing: Parse calls into structured data
```

Sources: [cuckoo/data/analyzer/linux/modules/auxiliary/stap.py:16-73](), [stuff/systemtap/strace.stp:1-76]()

### SystemTap Script

The Linux Analyzer uses a custom SystemTap script (`strace.stp`) to capture system calls. This script is compiled into a kernel module (`stap_.ko`) which is loaded during the analysis process. The script captures:

- System call name
- Arguments and their values
- Return values
- Process information (name, PID)
- Timestamp of the call

Sources: [stuff/systemtap/strace.stp:1-76]()

## Setup and Configuration

Setting up the Linux Analyzer requires preparing a Linux guest virtual machine with specific configurations and dependencies.

### Prerequisites

The following components must be installed in the Linux guest:

- SystemTap
- GCC compiler
- Linux kernel headers
- Kernel debugging symbols

### Configuration Steps

1. Install required packages:
   ```
   sudo apt-get install systemtap gcc patch linux-headers-$(uname -r)
   ```

2. Install kernel debugging symbols:
   ```
   sudo apt-key adv --keyserver keyserver.ubuntu.com --recv-keys C8CAB6595FDFF622
   
   codename=$(lsb_release -cs)
   sudo tee /etc/apt/sources.list.d/ddebs.list << EOF
     deb http://ddebs.ubuntu.com/ ${codename}          main restricted universe multiverse
     deb http://ddebs.ubuntu.com/ ${codename}-updates  main restricted universe multiverse
     deb http://ddebs.ubuntu.com/ ${codename}-proposed main restricted universe multiverse
   EOF
   
   sudo apt-get update
   sudo apt-get install linux-image-$(uname -r)-dbgsym
   ```

3. Patch SystemTap tapset for proper output parsing:
   ```
   wget https://raw.githubusercontent.com/cuckoosandbox/cuckoo/master/stuff/systemtap/expand_execve_envp.patch
   wget https://raw.githubusercontent.com/cuckoosandbox/cuckoo/master/stuff/systemtap/escape_delimiters.patch
   sudo patch /usr/share/systemtap/tapset/linux/sysc_execve.stp < expand_execve_envp.patch
   sudo patch /usr/share/systemtap/tapset/uconversions.stp < escape_delimiters.patch
   ```

4. Compile the kernel extension:
   ```
   wget https://raw.githubusercontent.com/cuckoosandbox/cuckoo/master/stuff/systemtap/strace.stp
   sudo stap -p4 -r $(uname -r) strace.stp -m stap_ -v
   ```

5. Move the compiled module to the Cuckoo directory:
   ```
   sudo mkdir /root/.cuckoo
   sudo mv stap_.ko /root/.cuckoo/
   ```

6. Configure the Cuckoo Agent to start automatically (using crontab):
   ```
   sudo crontab -e
   @reboot python /path/to/agent.py
   ```

7. Disable firewall and NTP:
   ```
   sudo ufw disable
   sudo timedatectl set-ntp off
   ```

Sources: [docs/book/installation/guest/linux.rst:1-113]()

## Analysis Process

The Linux Analyzer follows a structured process to analyze samples in the Linux guest environment:

```mermaid
graph TD
    A["GuestManager uploads analyzer to guest"] --> B["Linux analyzer is executed"]
    B --> C["STAP auxiliary module starts"]
    C --> D["SystemTap kernel module is loaded"]
    D --> E["Generic package executes the sample"]
    E --> F["Sample execution is monitored"]
    F --> G["SystemTap logs system calls"]
    G --> H["Analysis completes"]
    H --> I["Results are collected"]
    I --> J["STAP logs are sent to Result Server"]
```

### Sample Execution

The Linux Analyzer uses a generic package to execute samples. The generic package uses shell-based execution to run the sample:

```python
def start(self, path):
    os.chmod(path, 0o755)
    return self.execute(["sh", "-c", path])
```

This approach is flexible and allows running a wide variety of Linux executable formats and scripts.

Sources: [cuckoo/data/analyzer/linux/modules/packages/generic.py:1-19](), [cuckoo/data/analyzer/linux/modules/auxiliary/stap.py:16-73]()

## Log Processing

After the analysis completes, the SystemTap logs (`.stap` files) are processed by the `LinuxSystemTap` class in the Cuckoo processing module.

### Log Format

The SystemTap logs have the following format:
```
Mon Jun 19 16:58:31 2017.445170 python@b774dcf9[680] execve("/usr/bin/sh", ["sh", "-c", "/tmp/helloworld.sh"], ["LANGUAGE=en_US:en", "HOME=/root", "LOGNAME=root"]) = -2 (ENOENT)
```

Which includes:
- Timestamp
- Process name
- Memory address
- Process ID
- System call with arguments
- Return value and error code (if applicable)

### Processing Components

```mermaid
classDiagram
    class BehaviorHandler {
        <<abstract>>
        +key: str
        +handles_path(path): boolean
        +parse(path): list
        +run(): list
    }
    
    class LinuxSystemTap {
        +key: str = "processes"
        +processes: list
        +forkmap: dict
        +matched: boolean
        +handles_path(path): boolean
        +parse(path): list
        +pre_hook(syscall): void
        +post_hook(syscall): void
        +get_proc(pid): dict
        +is_newpid(pid): boolean
        +run(): list
    }
    
    class StapParser {
        +fd: file
        +__iter__(): generator
        +parse_args(args): dict
        +get_delim(argstr): string
        +parse_arg(argstr): any
        +parse_array(argstr): list
        +parse_struct(argstr): dict
        +parse_string(argstr): string
        +is_array(arg): boolean
        +is_struct(arg): boolean
        +is_string(arg): boolean
    }
    
    class FilteredProcessLog {
        +eventstream: iterator
        +kwfilters: dict
        +__iter__(): generator
        +__nonzero__(): boolean
    }
    
    BehaviorHandler <|-- LinuxSystemTap
    LinuxSystemTap --> StapParser: uses
    LinuxSystemTap --> FilteredProcessLog: creates
```

The processing system handles:

1. Parsing the raw SystemTap logs
2. Extracting process information
3. Building process trees
4. Tracking process creation (via `clone` system calls)
5. Capturing process command lines (via `execve` system calls)
6. Organizing system calls by process

Sources: [cuckoo/processing/platform/linux.py:1-207](), [tests/test_stap.py:1-312]()

### Key Processing Classes

#### LinuxSystemTap

The `LinuxSystemTap` class is responsible for processing SystemTap logs and extracting process information:

- It inherits from `BehaviorHandler`
- It maintains a list of processes and their system calls
- It tracks process creation and command line execution
- It uses `StapParser` to parse the raw logs

#### StapParser

The `StapParser` class parses the SystemTap log files and converts them into structured data:

- It parses the log file format
- It extracts system call information
- It handles complex data structures in arguments
- It provides a Python object representation of system calls

#### FilteredProcessLog

The `FilteredProcessLog` class filters system calls by process:

- It allows filtering events by process ID
- It enables organizing system calls by the process that made them

Sources: [cuckoo/processing/platform/linux.py:15-206]()

## Example Output

When processing is complete, the Linux Analyzer produces structured data representing the processes and system calls observed during analysis. Here's a sample of the processed output:

| Field | Description | Example |
|-------|-------------|---------|
| `type` | Entry type | "process" |
| `pid` | Process ID | 680 |
| `ppid` | Parent process ID | -1 |
| `process_name` | Process name | "sh" |
| `first_seen` | First seen timestamp | "2017-06-19 16:58:31.517266" |
| `command_line` | Command line | "/bin/sh -c /tmp/helloworld.sh" |
| `calls` | List of system calls | List of system call dictionaries |

Each system call in the `calls` list contains:

| Field | Description | Example |
|-------|-------------|---------|
| `time` | Timestamp | "2017-06-19 16:58:31.550890" |
| `api` | System call name | "mmap2" |
| `arguments` | Call arguments | `{"p0": "0x0", "p1": "12288", ...}` |
| `return_value` | Return value | "0xb7764000" |
| `status` | Error status | "ENOENT" |

Sources: [cuckoo/processing/platform/linux.py:32-106](), [tests/test_stap.py:9-312]()

## Limitations and Considerations

When using the Linux Analyzer, consider the following limitations:

1. **Kernel Compatibility**: The SystemTap module must be compatible with the Linux kernel version in the guest VM.

2. **Performance Impact**: SystemTap tracing can introduce performance overhead during analysis.

3. **Privileges**: SystemTap requires root privileges to load kernel modules.

4. **Dependency on Kernel Symbols**: The analyzer requires kernel debugging symbols, which may not be available for all Linux distributions.

5. **Limited Packages**: The Linux Analyzer primarily uses the generic package for sample execution, which may not be optimal for all types of Linux malware.

6. **Evasion Techniques**: Some Linux malware may detect the presence of SystemTap or virtualization and alter their behavior.

Sources: [cuckoo/data/analyzer/linux/modules/auxiliary/stap.py:24-39](), [docs/book/installation/guest/linux.rst:47-63]()

---

# Page: macOS (Darwin) Analyzer

# macOS (Darwin) Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/darwin/lib/core/data/signatures.yml](analyzer/darwin/lib/core/data/signatures.yml)
- [analyzer/darwin/lib/core/data/types.yml](analyzer/darwin/lib/core/data/types.yml)
- [analyzer/darwin/lib/core/filetimes.py](analyzer/darwin/lib/core/filetimes.py)
- [analyzer/darwin/lib/core/host.py](analyzer/darwin/lib/core/host.py)
- [analyzer/darwin/lib/dtrace/apicalls.d](analyzer/darwin/lib/dtrace/apicalls.d)
- [analyzer/darwin/lib/dtrace/apicalls.py](analyzer/darwin/lib/dtrace/apicalls.py)
- [analyzer/darwin/lib/dtrace/autoprobes.py](analyzer/darwin/lib/dtrace/autoprobes.py)

</details>



The macOS (Darwin) Analyzer is a specialized component of Cuckoo Sandbox designed to monitor and analyze applications running on macOS. It utilizes DTrace, a comprehensive dynamic tracing framework built into macOS, to intercept and record API calls made by target applications. This module is part of Cuckoo's platform-specific analysis capabilities, complementing the Windows and Linux analyzers discussed in [Windows Analyzer](#3.1) and [Linux Analyzer](#3.2).

## Architecture Overview

The macOS Analyzer integrates with the broader Cuckoo architecture to provide platform-specific analysis capabilities for macOS applications. It captures runtime behavior by monitoring system and library calls, then forwards this data to the Cuckoo host for processing.

```mermaid
graph TD
    subgraph "Cuckoo Host System"
        ResultServer["Result Server"]
        ProcessingModules["Processing Modules"]
        SignatureEngine["Signature Engine"]
    end
    
    subgraph "macOS Guest VM"
        DarwinAnalyzer["Darwin Analyzer"]
        subgraph "Analysis Components"
            DTraceIntegration["DTrace Integration"]
            CoreComponents["Core Components"]
            APICallMonitoring["API Call Monitoring"]
        end
        TargetApplication["Target Application"]
    end
    
    DarwinAnalyzer --> DTraceIntegration
    DarwinAnalyzer --> CoreComponents
    DarwinAnalyzer --> APICallMonitoring
    
    DTraceIntegration --> TargetApplication
    APICallMonitoring --> TargetApplication
    
    DarwinAnalyzer --> ResultServer
    ResultServer --> ProcessingModules
    ProcessingModules --> SignatureEngine
```

Sources: [analyzer/darwin/lib/core/host.py](), [analyzer/darwin/lib/dtrace/apicalls.py]()

## Core Components

The macOS Analyzer consists of several key components that work together to monitor and analyze target applications:

### CuckooHost

The `CuckooHost` class serves as the bridge between the analysis environment and the Cuckoo host system. It's responsible for:

1. Establishing socket connections to the result server
2. Formatting API call data
3. Sending analysis results back to the Cuckoo host

```mermaid
classDiagram
    class CuckooHost {
        +sockets
        +descriptions
        +launch_times
        +human_readable_info
        +__init__(host_ip, host_port)
        +send_api(thing)
        -_create_socket()
        -_send_api_description(lookup_idx, thing)
        -_send_new_process(thing)
        -_prepare_args(thing)
        -_verify_is_success(thing)
        -_api_category(thing)
        -_api_args_description(thing)
        -_load_human_readable_info()
    }
```

The `CuckooHost` maintains several important data structures:
- `sockets`: Maintains connections to the result server for each target process
- `descriptions`: Stores API descriptions to avoid redundant transmissions
- `launch_times`: Records when target processes started to calculate relative timestamps
- `human_readable_info`: Contains metadata about API calls for better reporting

Sources: [analyzer/darwin/lib/core/host.py:17-212]()

## DTrace Integration

The macOS Analyzer leverages DTrace, a powerful dynamic tracing framework built into macOS, to monitor API calls made by the target application.

### DTrace Scripts

The analyzer uses a main DTrace script (`apicalls.d`) and dynamically generated probe definitions to intercept API calls:

```mermaid
flowchart TD
    subgraph "DTrace Integration"
        ScriptGeneration["Script Generation\n(autoprobes.py)"]
        MainScript["Main DTrace Script\n(apicalls.d)"]
        ProbesFile["Generated Probes\n(probes.d)"]
        PyInterface["Python Interface\n(apicalls.py)"]
    end
    
    subgraph "Data Sources"
        SignaturesYml["API Definitions\n(signatures.yml)"]
        TypesYml["Type Definitions\n(types.yml)"]
    end
    
    SignaturesYml --> ScriptGeneration
    TypesYml --> ScriptGeneration
    ScriptGeneration --> ProbesFile
    ProbesFile --> MainScript
    MainScript --> PyInterface
```

The `apicalls.py` module provides a Python interface to the DTrace functionality, allowing the analyzer to:
1. Generate DTrace probes based on API definitions
2. Execute DTrace with the appropriate parameters
3. Parse the output into structured data for analysis

Sources: [analyzer/darwin/lib/dtrace/apicalls.py:1-104](), [analyzer/darwin/lib/dtrace/autoprobes.py:1-297](), [analyzer/darwin/lib/dtrace/apicalls.d:1-90]()

### Probe Generation

The `autoprobes.py` module automatically generates DTrace probes from API definitions. This approach allows for:
- Flexibility in adding new API calls to monitor
- Type-appropriate handling of arguments and return values
- Structured output for consistent analysis

The module reads API definitions from `signatures.yml` and type definitions from `types.yml` to generate appropriate DTrace probes for monitoring API calls.

Sources: [analyzer/darwin/lib/dtrace/autoprobes.py:11-46](), [analyzer/darwin/lib/core/data/signatures.yml:1-142](), [analyzer/darwin/lib/core/data/types.yml:1-127]()

## API Call Monitoring

The macOS Analyzer monitors API calls made by the target application and captures detailed information about each call:

### Data Captured

For each API call, the analyzer captures:

| Field | Description |
|-------|-------------|
| api | The name of the API function called |
| args | Arguments passed to the function |
| retval | Return value of the function |
| timestamp | Time when the call was made |
| pid | Process ID of the caller |
| ppid | Parent process ID |
| tid | Thread ID of the caller |
| errno | Error number (if an error occurred) |

Sources: [analyzer/darwin/lib/dtrace/apicalls.d:10-19](), [analyzer/darwin/lib/dtrace/apicalls.py:16-92]()

### Data Flow

```mermaid
sequenceDiagram
    participant TargetApp as "Target Application"
    participant DTrace as "DTrace Framework"
    participant Apicalls as "apicalls.py"
    participant Host as "CuckooHost"
    participant ResultServer as "Result Server"
    
    TargetApp->>DTrace: Makes API call
    DTrace->>Apicalls: Intercepts call
    Apicalls->>Apicalls: Parse raw data
    Apicalls->>Host: Forward call info
    Host->>Host: Format data as BSON
    Host->>ResultServer: Send API call data
```

Sources: [analyzer/darwin/lib/dtrace/apicalls.py:19-46](), [analyzer/darwin/lib/core/host.py:46-87]()

## Configuration and Setup

### API Definitions

The macOS Analyzer relies on API definitions specified in `signatures.yml`. Each API is defined with:
- Success condition: How to determine if the call was successful
- Arguments: Names and types of arguments
- Return type: Type of the return value
- Category: Functional category of the API (e.g., file, network)

Example API definition:

```yaml
open:
    is_success_condition: "retval > 0"
    args:
      - {name: "path",  type: "char *"}
      - {name: "oflag", type: "int"}
    retval_type: "int"
    category: "file"
```

Sources: [analyzer/darwin/lib/core/data/signatures.yml:41-48]()

### Type Definitions

The type system defined in `types.yml` enables proper handling of various C data types:
- Basic types (int, char, etc.)
- Pointer types
- String handling
- Struct definitions

This system ensures that arguments and return values are properly captured and formatted for analysis.

Sources: [analyzer/darwin/lib/core/data/types.yml:1-127]()

## Technical Implementation Details

### Time Handling

The macOS Analyzer uses a specialized function to convert between Unix timestamps and Windows FILETIME format to ensure compatibility with the Cuckoo host system:

```python
def _filetime_from_timestamp(timestamp):
    """ See filetimes.py for details """
    # Timezones are hard, sorry
    moment = datetime.fromtimestamp(timestamp)
    delta_from_utc = moment - datetime.utcfromtimestamp(timestamp)
    return dt_to_filetime(moment, delta_from_utc)
```

Sources: [analyzer/darwin/lib/core/host.py:225-230](), [analyzer/darwin/lib/core/filetimes.py:1-53]()

### Process Information

The analyzer obtains process information using standard macOS commands:

```python
def _proc_name_from_pid(pid):
    """ Parses `ps -o comm` output for the given PID """
    try:
        ps_output = check_output(["/bin/ps", "-p", str(pid), "-o", "comm"])
        # The first line of an output is reserved for `ps` headers and the
        # second one contains a process path
        return ps_output.split("\n")[1]
    except CalledProcessError:
        return "unknown"
```

Sources: [analyzer/darwin/lib/core/host.py:214-222]()

### Data Serialization

API call data is serialized using BSON (Binary JSON) format for efficient transmission to the Cuckoo host:

```mermaid
graph TD
    subgraph "Data Serialization"
        APICall["API Call Data"]
        BSONEncoding["BSON Encoding"]
        Socket["Socket Transmission"]
        ResultServer["Result Server"]
    end
    
    APICall --> BSONEncoding
    BSONEncoding --> Socket
    Socket --> ResultServer
```

The `send_api` method in the `CuckooHost` class handles this serialization and transmission process.

Sources: [analyzer/darwin/lib/core/host.py:46-87]()

## Summary

The macOS (Darwin) Analyzer provides a powerful and flexible system for monitoring and analyzing applications on macOS. By leveraging DTrace, it captures detailed information about API calls made by target applications, allowing Cuckoo Sandbox to analyze their behavior for malicious or suspicious activities. The system is designed to be maintainable and extensible, with configuration files for API definitions and types that can be updated to support new monitoring requirements.

---

# Page: Virtual Machine Management

# Virtual Machine Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/apps/__init__.py](cuckoo/apps/__init__.py)
- [cuckoo/apps/rooter.py](cuckoo/apps/rooter.py)
- [cuckoo/common/exceptions.py](cuckoo/common/exceptions.py)
- [cuckoo/core/rooter.py](cuckoo/core/rooter.py)
- [cuckoo/core/scheduler.py](cuckoo/core/scheduler.py)
- [cuckoo/machinery/virtualbox.py](cuckoo/machinery/virtualbox.py)
- [cuckoo/misc.py](cuckoo/misc.py)
- [cuckoo/private/cwd/conf/routing.conf](cuckoo/private/cwd/conf/routing.conf)
- [tests/test_machinery.py](tests/test_machinery.py)
- [tests/test_misc.py](tests/test_misc.py)
- [tests/test_rooter.py](tests/test_rooter.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)

</details>



This page documents how Cuckoo Sandbox manages virtual machines (VMs) for malware analysis. It covers the machinery subsystem, VM lifecycle management, state transitions, snapshot handling, and network routing capabilities. For information about analyzing specific platforms, see [Windows Analyzer](#3.1), [Linux Analyzer](#3.2), or [macOS Analyzer](#3.3).

## Machinery System Overview

The machinery system in Cuckoo provides an abstraction layer for managing different virtualization platforms. It handles VM operations such as starting/stopping machines, taking snapshots, restoring states, and configuring network access.

```mermaid
flowchart TB
    subgraph "Cuckoo Core Components"
        Scheduler["Scheduler"]
        AnalysisManager["Analysis Manager"]
        Database[(Database)]
        ResultServer["Result Server"]
    end
    
    subgraph "Machinery Layer"
        direction LR
        MachineManager["Machinery Manager Abstract Class"]
        VirtualBox["VirtualBox Module"]
        KVM["KVM Module"]
        VMware["VMware Module"]
        XenServer["XenServer Module"]
        
        MachineManager --> VirtualBox
        MachineManager --> KVM
        MachineManager --> VMware
        MachineManager --> XenServer
    end
    
    subgraph "Virtual Machines"
        VM1["VM 1 (Clean State)"]
        VM2["VM 2 (Clean State)"]
        VM3["VM 3 (Clean State)"]
    end
    
    Scheduler --> MachineManager
    AnalysisManager --> MachineManager
    MachineManager --> VM1
    MachineManager --> VM2
    MachineManager --> VM3
    Database <--> Scheduler
    ResultServer <--> VM1
    ResultServer <--> VM2
    ResultServer <--> VM3
```

Sources: [cuckoo/core/scheduler.py:41-829](). [cuckoo/machinery/virtualbox.py:61-555]()

## VM Acquisition and Management

During analysis, Cuckoo acquires a VM from the pool, prepares it for analysis, and releases it after completion.

### VM Acquisition Process

The Analysis Manager acquires a VM based on task requirements, including platform needs and specific machine requests.

```mermaid
sequenceDiagram
    participant AM as AnalysisManager
    participant Machine as MachineLock
    participant Machinery as Machinery Manager
    participant VM as Virtual Machine
    participant DB as Database
    
    AM->>Machine: acquire lock
    Note over Machine: Prevents simultaneous VM acquisition
    AM->>Machinery: availables()
    Machinery-->>AM: Available machines list
    
    loop Until machine is acquired
        alt Specific machine requested
            AM->>Machinery: acquire(machine_id=requested)
        else Platform/tags specified
            AM->>Machinery: acquire(platform=platform, tags=tags)
        else Any machine
            AM->>Machinery: acquire()
        end
        
        Machinery-->>AM: Machine object or None
        
        alt No machine available
            AM->>Machine: release lock
            Note over AM: Wait 1 second
            AM->>Machine: acquire lock
        end
    end
    
    AM->>DB: Set machine status for task
    Note over AM: Machine acquisition complete
```

Sources: [cuckoo/core/scheduler.py:154-193]()

### VM States and Transitions

VMs in Cuckoo transition through different states during the analysis lifecycle.

```mermaid
stateDiagram-v2
    [*] --> POWEROFF: Initial State
    SAVED --> RUNNING: start()
    POWEROFF --> RUNNING: start()
    RUNNING --> POWEROFF: stop()
    RUNNING --> ABORTED: stop() with error
    RUNNING --> SAVED: snapshot
    POWEROFF --> [*]: release()
    ABORTED --> [*]: release()
    SAVED --> [*]: release()
    
    state ERROR: Error in machine operations
    RUNNING --> ERROR: operation error
    POWEROFF --> ERROR: operation error
    SAVED --> ERROR: operation error
    ERROR --> [*]: release()
```

Sources: [cuckoo/machinery/virtualbox.py:64-69](), [cuckoo/machinery/virtualbox.py:152-302]()

## Snapshot Management

Cuckoo uses VM snapshots to ensure a clean state for each analysis.

```mermaid
flowchart LR
    subgraph "VM Snapshot Management"
        Snapshot["Snapshot System"]
        Restore["Restore Process"]
        Start["VM Start Process"]
    end
    
    subgraph "Analysis Process"
        Init["Initialize"]
        Execute["Execute Analysis"]
        Collect["Collect Results"]
        Stop["Stop VM"]
    end
    
    Init --> Restore
    Restore --> Start
    Start --> Execute
    Execute --> Collect
    Collect --> Stop
    Stop --> Snapshot
```

In the VirtualBox implementation, snapshots are restored using:

```
VBoxManage snapshot <label> restore <snapshot>  # When specific snapshot specified
VBoxManage snapshot <label> restorecurrent      # When using current snapshot
```

Sources: [cuckoo/machinery/virtualbox.py:109-142](), [cuckoo/core/scheduler.py:440-467]()

## Network Routing

Cuckoo supports multiple network routing modes for VM internet access during analysis.

### Available Routing Modes

| Mode | Description | Configuration Required |
|------|-------------|------------------------|
| `none` | No special routing, VM only has access to the analysis network | None |
| `internet` | Routes VM traffic through the specified interface | Internet interface configured |
| `vpn` | Routes VM traffic through a configured VPN | VPN service configured |
| `drop` | Blocks all non-Cuckoo communication | Rooter service running |
| `inetsim` | Routes traffic to INetSim service for simulated internet | INetSim configured |
| `tor` | Routes traffic through Tor | Tor service configured |

```mermaid
flowchart TD
    Task["Analysis Task"] --> RouteSelection["Route Network Selection"]
    
    RouteSelection --> None["None Mode"]
    RouteSelection --> Internet["Internet Mode"]
    RouteSelection --> VPN["VPN Mode"]
    RouteSelection --> Drop["Drop Mode"]
    RouteSelection --> INetSim["INetSim Mode"]
    RouteSelection --> Tor["Tor Mode"]
    
    None --> NoRouting["No Special Routing"]
    Internet --> ForwardEnable["forward_enable()"]
    Internet --> SrcRouteEnable["srcroute_enable()"]
    VPN --> VPNVM["VPN Routing"]
    Drop --> DropRules["drop_enable()"]
    INetSim --> INetSimRedirect["inetsim_enable()"]
    Tor --> TorRedirect["tor_enable()"]
    
    ForwardEnable --> Rooter["Rooter Service"]
    SrcRouteEnable --> Rooter
    VPNVM --> Rooter
    DropRules --> Rooter
    INetSimRedirect --> Rooter
    TorRedirect --> Rooter
```

Sources: [cuckoo/core/scheduler.py:236-339](), [cuckoo/apps/rooter.py:111-367]()

### Rooter Service

The Rooter service handles privileged network operations using a Unix socket interface:

1. Runs as root to manage iptables and routing
2. Communicates with Cuckoo through a Unix socket
3. Handles commands like `forward_enable`, `srcroute_enable`, etc.

Sources: [cuckoo/core/rooter.py:18-58](), [cuckoo/apps/rooter.py:395-519]()

## VM Operations During Analysis

The Analysis Manager coordinates VM operations throughout the analysis process.

```mermaid
sequenceDiagram
    participant Task as Task
    participant AM as AnalysisManager
    participant Machinery as Machinery
    participant VM as Virtual Machine
    participant GuestMgr as Guest Manager
    participant RS as Result Server
    
    Task->>AM: Create Analysis Manager
    AM->>AM: Initialize analysis
    AM->>Machinery: acquire_machine()
    Machinery-->>AM: machine object
    
    AM->>Machinery: start(machine.label, task)
    Note over Machinery,VM: Restores snapshot
    
    AM->>AM: route_network()
    Note over AM: Sets up network routing
    
    AM->>GuestMgr: start_analysis(options)
    Note over GuestMgr,VM: Manages guest agent
    
    GuestMgr->>GuestMgr: wait_for_completion()
    
    alt Memory dump enabled
        AM->>Machinery: dump_memory(machine.label, dump_path)
    end
    
    AM->>Machinery: stop(machine.label)
    AM->>AM: unroute_network()
    AM->>Machinery: release(machine.label)
    AM->>RS: del_task(task, machine)
    
    AM->>AM: process_results()
```

Sources: [cuckoo/core/scheduler.py:415-698]()

## Remote Control Capability

Cuckoo supports remote control of VMs during analysis for interactive inspection.

```mermaid
flowchart TD
    Task["Analysis Task"] -->|"remotecontrol" option| RC["Remote Control"]
    RC --> Enable["enable_remote_control()"]
    Enable --> VRDE["enable_vrde()"]
    VRDE --> Ports["Set VRDE Ports"]
    Ports --> RDP["RDP Connection"]
    
    subgraph "UI Access"
        WebUI["Web Interface"]
        WebUI --> RDP
    end
```

The VirtualBox implementation enables the VRDE (VirtualBox Remote Desktop Extension) server:

```
VBoxManage modifyvm <label> --vrde on
VBoxManage modifyvm <label> --vrdemulticon on
VBoxManage modifyvm <label> --vrdeport <port_range>
```

Sources: [cuckoo/machinery/virtualbox.py:433-515](), [cuckoo/core/scheduler.py:475-527]()

## Advanced VM Operations

### Memory Dumping

Cuckoo can take memory dumps of running VMs:

```mermaid
flowchart LR
    subgraph "Memory Dump Process"
        Analyze["Analysis Complete"]
        CheckDump["Check Memory Dump Option"]
        DumpMem["dump_memory()"]
        StoreDump["Store Memory Dump"]
    end
    
    Analyze --> CheckDump
    CheckDump -->|"cfg.cuckoo.memory_dump=True or task.memory=True"| DumpMem
    DumpMem --> StoreDump
```

VirtualBox implementation uses different commands based on VirtualBox version:
- For VirtualBox 5.x and 6.x: `VBoxManage debugvm <label> dumpvmcore --filename <path>`
- For older versions: `VBoxManage debugvm <label> dumpguestcore --filename <path>`

Sources: [cuckoo/machinery/virtualbox.py:380-431](), [cuckoo/core/scheduler.py:600-629]()

### Network Capture

Cuckoo can capture network traffic using VirtualBox's built-in network tracing:

```
VBoxManage controlvm <label> nictracefile1 <pcap_path>
VBoxManage controlvm <label> nictrace1 on
```

Sources: [cuckoo/machinery/virtualbox.py:198-223]()

## Machinery Configuration Example

A typical VirtualBox machine configuration in `virtualbox.conf`:

```
[virtualbox]
# Path to VBoxManage utility
path = /usr/bin/VBoxManage
# VM execution mode: gui or headless
mode = headless
# Available machines for analysis
machines = cuckoo1,cuckoo2

[cuckoo1]
label = cuckoo1
platform = windows
ip = 192.168.56.101
snapshot = clean_snapshot
interface = vboxnet0

[cuckoo2]
label = cuckoo2
platform = windows
ip = 192.168.56.102
snapshot = clean_snapshot
interface = vboxnet0
tags = office,browser
```

Sources: [cuckoo/machinery/virtualbox.py:61-69](), [tests/test_machinery.py:186-215]()

---

# Page: Processing and Reporting System

# Processing and Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/common/abstracts.py](cuckoo/common/abstracts.py)
- [cuckoo/common/netlog.py](cuckoo/common/netlog.py)
- [cuckoo/common/objects.py](cuckoo/common/objects.py)
- [cuckoo/core/plugins.py](cuckoo/core/plugins.py)
- [cuckoo/core/resultserver.py](cuckoo/core/resultserver.py)
- [cuckoo/data/signatures/__init__.py](cuckoo/data/signatures/__init__.py)
- [cuckoo/data/signatures/extractor/__init__.py](cuckoo/data/signatures/extractor/__init__.py)
- [cuckoo/data/signatures/linux/__init__.py](cuckoo/data/signatures/linux/__init__.py)
- [cuckoo/processing/behavior.py](cuckoo/processing/behavior.py)
- [cuckoo/processing/debug.py](cuckoo/processing/debug.py)
- [cuckoo/processing/extracted.py](cuckoo/processing/extracted.py)
- [cuckoo/processing/memory.py](cuckoo/processing/memory.py)
- [cuckoo/processing/network.py](cuckoo/processing/network.py)
- [cuckoo/processing/platform/windows.py](cuckoo/processing/platform/windows.py)
- [cuckoo/processing/screenshots.py](cuckoo/processing/screenshots.py)
- [cuckoo/processing/static.py](cuckoo/processing/static.py)
- [cuckoo/web/src/scss/components/_errors.scss](cuckoo/web/src/scss/components/_errors.scss)
- [cuckoo/web/templates/analysis/pages/sidebar.html](cuckoo/web/templates/analysis/pages/sidebar.html)
- [cuckoo/web/templates/analysis/pages/summary/_errors.html](cuckoo/web/templates/analysis/pages/summary/_errors.html)
- [cuckoo/web/templates/analysis/pages/summary/_info.html](cuckoo/web/templates/analysis/pages/summary/_info.html)
- [tests/files/jsbeautifier1.js](tests/files/jsbeautifier1.js)
- [tests/files/pdf-endianerror.pdf](tests/files/pdf-endianerror.pdf)
- [tests/files/pdf_attach.pdf](tests/files/pdf_attach.pdf)
- [tests/test_objects.py](tests/test_objects.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_resultserver.py](tests/test_resultserver.py)
- [tests/test_signatures.py](tests/test_signatures.py)

</details>



The Processing and Reporting System is the backbone of Cuckoo Sandbox's analysis workflow, responsible for transforming raw data collected during malware execution into structured, meaningful results. This page covers how Cuckoo processes raw analysis artifacts and generates comprehensive reports that detail malware behavior.

For details about the analysis system that generates the raw data, see [Analysis Systems](#3). For information about the web interface that displays the reports, see [Web Interface](#5).

## Overview

After Cuckoo performs sample analysis in a guest machine, the raw data needs to be processed, structured, and converted into meaningful reports. The Processing and Reporting System handles this in three main stages:

1. **Processing**: Raw data is parsed and structured into a standardized format
2. **Signatures**: Processed data is matched against behavioral signatures to identify malicious patterns
3. **Reporting**: Structured data and signature matches are converted into various report formats

```mermaid
flowchart TD
    subgraph "Processing System"
        A["Raw Analysis Data"] --> B["Processing Engine"]
        B --> C["Processing Modules"]
        C --> D["Structured Data"]
        D --> E["Signature Engine"]
        E --> F["Signature Matches"]
        F --> G["Reporting Engine"]
        G --> H["Reports"]
    end

    subgraph "Processing Modules"
        C1["Static Analysis"]
        C2["Behavior Analysis"]
        C3["Network Analysis"]
        C4["Memory Analysis"]
        C5["...Other Modules"]
    end

    subgraph "Reports"
        H1["JSON Report"]
        H2["HTML Report"]
        H3["MAEC Report"]
        H4["...Other Formats"]
    end

    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
    H --> H1
    H --> H2
    H --> H3
    H --> H4
```

Sources: [cuckoo/core/plugins.py:181-329](), [cuckoo/core/plugins.py:604-696]()

## Result Server

Before diving into processing, it's important to understand how the raw analysis data is collected. The Result Server is responsible for receiving data from the guest machine during analysis.

```mermaid
flowchart LR
    A["Guest VM"] -- "HTTP/File/Logs" --> B["ResultServer"]
    B -- "Writes data to" --> C["Analysis Directory"]
    C -- "Read by" --> D["Processing Engine"]

    subgraph "ResultServer Protocols"
        P1["FileUpload Handler"]
        P2["LogHandler"]
        P3["BsonStore Handler"]
    end

    B --- P1
    B --- P2
    B --- P3
```

The Result Server listens for connections from the guest machine and receives various types of data:

- **Files**: Dropped files, screenshots, etc.
- **Logs**: Analysis logs, debug information
- **BSON**: Behavioral data (API calls, process information)

All data is stored in the analysis directory for the current task, organized in specific subdirectories.

Sources: [cuckoo/core/resultserver.py:151-238](), [cuckoo/core/resultserver.py:366-425]()

## Processing System Architecture

The Processing System is built around three core components:

1. **Processing Engine**: Manages the execution of processing modules
2. **Processing Modules**: Individual components that process specific types of data
3. **Processing Results**: Standardized format for processed data

```mermaid
classDiagram
    class RunProcessing {
        +task
        +analysis_path
        +run()
        +process(module, results)
        +populate_machine_info()
    }
    
    class Processing {
        +file_path
        +analysis_path
        +logs_path
        +run()
        +set_options(options)
        +set_task(task)
        +set_path(analysis_path)
    }
    
    Processing <|-- Static
    Processing <|-- NetworkAnalysis
    Processing <|-- BehaviorAnalysis
    Processing <|-- Memory
    Processing <|-- TargetInfo
    
    RunProcessing --> Processing : executes
```

Sources: [cuckoo/common/abstracts.py:751-805](), [cuckoo/core/plugins.py:181-329]()

### Processing Engine

The Processing Engine (`RunProcessing`) is responsible for:

1. Loading and configuring all enabled processing modules
2. Executing them in the correct order based on module's `order` attribute
3. Collecting and consolidating results into a single data structure

```python
# Pseudocode of how RunProcessing works
def run():
    results = {}
    for module in sorted_processing_modules:
        if module.enabled:
            key, result = process(module, results)
            if key and result:
                results[key] = result
    return results
```

Sources: [cuckoo/core/plugins.py:289-328]()

### Processing Modules

Cuckoo includes several built-in processing modules, each focusing on a specific aspect of the analysis:

| Module | Key | Description | Order |
|--------|-----|-------------|-------|
| `TargetInfo` | `target` | Information about the analyzed sample | 1 |
| `Static` | `static` | Static analysis results (PE info, strings, etc.) | 2 |
| `Extracted` | `extracted` | Extracted artifacts (shellcode, scripts, etc.) | 3 |
| `Screenshots` | `screenshots` | Screenshots taken during analysis | 4 |
| `NetworkAnalysis` | `network` | Network traffic analysis | 5 |
| `BehaviorAnalysis` | `behavior` | Process, API calls, and system behavior | 6 |
| `Memory` | `memory` | Memory analysis using Volatility | 7 |
| `Strings` | `strings` | Strings extracted from the sample | 8 |
| `Debug` | `debug` | Debug information and errors | 999 |

Each module inherits from the `Processing` abstract class and must implement the `run()` method, which returns a dictionary of processed data.

Sources: [cuckoo/common/abstracts.py:751-805](), [cuckoo/processing/static.py:57-318](), [cuckoo/processing/memory.py:61-66](), [cuckoo/processing/network.py:40-142](), [cuckoo/processing/behavior.py:21-128]()

### Module Development

To create a custom processing module, you need to:

1. Create a new Python file in the `cuckoo/processing/` directory
2. Define a class that inherits from `Processing`
3. Implement the `run()` method
4. Set appropriate `order` and `enabled` class attributes

Example skeleton for a processing module:

```python
from cuckoo.common.abstracts import Processing

class MyModule(Processing):
    """Description of what this module does."""
    
    # Lower numbers run first
    order = 10
    # Whether this module is enabled by default
    enabled = True
    
    def run(self):
        """Process data and return results."""
        self.key = "mymodule"
        
        # Analysis paths are available as attributes
        # self.file_path - path to the analyzed file
        # self.analysis_path - path to the analysis directory
        # self.logs_path - path to the logs directory
        
        # Process data
        results = {}
        
        # Return processed data
        return results
```

Sources: [cuckoo/common/abstracts.py:751-805]()

## Data Flow Through Processing

The data processing workflow follows these steps:

1. Result Server collects raw data from the guest VM and stores it in the analysis directory
2. Processing Engine loads each enabled module in order
3. Each module processes specific types of data and returns structured results
4. Results are combined into a single unified data structure
5. Signature Engine analyzes the processed data for malicious patterns
6. Reporting Engine generates reports in various formats

```mermaid
sequenceDiagram
    participant G as Guest VM
    participant RS as ResultServer
    participant PE as Processing Engine
    participant P as Processing Modules
    participant S as Signature Engine
    participant R as Reporting Engine
    
    G->>RS: Send analysis data
    RS->>RS: Store data in analysis directory
    PE->>P: Load and execute modules
    loop For each module
        P->>P: Process specific data
        P->>PE: Return processed results
    end
    PE->>S: Pass processed data
    S->>PE: Return signature matches
    PE->>R: Pass processed data with signatures
    R->>R: Generate reports
```

Sources: [cuckoo/core/plugins.py:289-328](), [cuckoo/core/resultserver.py:239-365]()

## Signature System

After data processing, the Signature System analyzes the structured data to identify malicious patterns. Signatures are rules that match specific behaviors or characteristics.

```mermaid
flowchart TD
    A["Processed Data"] --> B["Signature Engine"]
    B --> C{"Match?"}
    C -- "Yes" --> D["Matched Signatures"]
    C -- "No" --> E["No Match"]
    
    subgraph "Signature Types"
        F["API Call Signatures"]
        G["Network Signatures"]
        H["File Signatures"]
        I["Behavior Signatures"]
    end
    
    B --- F
    B --- G
    B --- H
    B --- I
```

The Signature Engine iterates through enabled signatures and calls appropriate handlers based on event types. It provides access to the processed data through various methods:

- `on_call` - Called for API calls
- `on_process` - Called for new processes
- `on_complete` - Called after all data is processed
- `on_yara` - Called for YARA matches
- `on_extract` - Called for extracted artifacts

Signatures are scored based on severity, and the overall analysis score is calculated from all matched signatures.

Sources: [cuckoo/core/plugins.py:330-603](), [tests/test_signatures.py:21-69]()

## Reporting System

The Reporting System is the final stage in the analysis pipeline. It takes the processed data and signature matches and generates reports in various formats.

```mermaid
classDiagram
    class RunReporting {
        +task
        +results
        +analysis_path
        +process(module)
        +run()
    }
    
    class Report {
        +set_options(options)
        +set_path(analysis_path)
        +run()
    }
    
    Report <|-- JsonDump
    Report <|-- HtmlReport
    Report <|-- MaecReport
    Report <|-- MitreDump
    
    RunReporting --> Report : executes
```

The Reporting Engine (`RunReporting`) works similarly to the Processing Engine:

1. It loads all enabled reporting modules
2. Each module is given the processed data and generates a report
3. Reports are stored in the analysis directory

Sources: [cuckoo/core/plugins.py:604-696]()

### Reporting Modules

Cuckoo includes several built-in reporting modules:

| Module | Description | Default |
|--------|-------------|---------|
| `JsonDump` | Outputs all data as a JSON file | Enabled |
| `HtmlReport` | Generates an HTML report | Enabled |
| `MaecReport` | Outputs data in MAEC format | Disabled |
| `MitreDump` | Maps behaviors to MITRE ATT&CK | Disabled |
| `MongoDB` | Stores results in MongoDB | Disabled |
| `ElasticSearch` | Indexes results in ElasticSearch | Disabled |

Each reporting module inherits from the `Report` abstract class and must implement the `run()` method, which generates the report.

### Configuring Processing and Reporting

Processing and reporting modules can be configured through the `processing.conf` and `reporting.conf` files respectively. These allow you to:

1. Enable or disable specific modules
2. Set module-specific options
3. Configure global settings for processing and reporting

Example `processing.conf` snippet:

```ini
[memory]
enabled = yes
# Profile to be used by volatility
guest_profile = WinXPSP2x86

[network]
enabled = yes
# Additional options passed to tcpdump
tcpdump = yes
```

Example `reporting.conf` snippet:

```ini
[jsondump]
enabled = yes
indent = 4
encoding = latin-1

[mongodb]
enabled = no
host = 127.0.0.1
port = 27017
```

## Integration with Other Cuckoo Components

The Processing and Reporting System integrates with other Cuckoo components:

```mermaid
flowchart LR
    A["Analysis VM"] --> B["Result Server"]
    B --> C["Processing Engine"]
    C --> D["Signature Engine"]
    D --> E["Reporting Engine"]
    E --> F["Web Interface/API"]
    
    G["Database"] <--> C
    G <--> E
    H["Configuration"] --> C
    H --> E
```

- **Result Server**: Collects data from the analysis VM
- **Database**: Stores task information and analysis metadata
- **Configuration**: Controls module behavior and settings
- **Web Interface/API**: Displays and provides access to reports

This modular design allows Cuckoo to be extended with custom processing and reporting modules to meet specific analysis needs.

Sources: [cuckoo/core/resultserver.py:366-425](), [cuckoo/core/plugins.py:181-329](), [cuckoo/core/plugins.py:604-696]()

## Conclusion

The Processing and Reporting System is a critical component of Cuckoo Sandbox, transforming raw analysis data into structured, meaningful reports. It provides a flexible, modular architecture that can be extended with custom modules to support specific analysis requirements.

Key strengths of this system include:

1. **Modularity**: Each aspect of processing is handled by a specialized module
2. **Extensibility**: New modules can be added to support additional analysis techniques
3. **Configurability**: Module behavior can be customized through configuration files
4. **Integration**: Seamless integration with other Cuckoo components

Understanding this system is essential for both using Cuckoo effectively and extending it with custom functionality to meet specific analysis needs.

---

# Page: Processing Modules

# Processing Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/common/abstracts.py](cuckoo/common/abstracts.py)
- [cuckoo/common/objects.py](cuckoo/common/objects.py)
- [cuckoo/core/guest.py](cuckoo/core/guest.py)
- [cuckoo/core/plugins.py](cuckoo/core/plugins.py)
- [cuckoo/data/agent/agent.py](cuckoo/data/agent/agent.py)
- [cuckoo/data/analyzer/linux/modules/auxiliary/stap.py](cuckoo/data/analyzer/linux/modules/auxiliary/stap.py)
- [cuckoo/data/analyzer/linux/modules/packages/generic.py](cuckoo/data/analyzer/linux/modules/packages/generic.py)
- [cuckoo/processing/memory.py](cuckoo/processing/memory.py)
- [cuckoo/processing/network.py](cuckoo/processing/network.py)
- [cuckoo/processing/platform/linux.py](cuckoo/processing/platform/linux.py)
- [cuckoo/processing/screenshots.py](cuckoo/processing/screenshots.py)
- [cuckoo/processing/static.py](cuckoo/processing/static.py)
- [docs/book/installation/guest/index.rst](docs/book/installation/guest/index.rst)
- [docs/book/installation/guest/linux.rst](docs/book/installation/guest/linux.rst)
- [stuff/systemtap/escape_delimiters.patch](stuff/systemtap/escape_delimiters.patch)
- [stuff/systemtap/expand_execve_envp.patch](stuff/systemtap/expand_execve_envp.patch)
- [stuff/systemtap/strace.stp](stuff/systemtap/strace.stp)
- [tests/files/log.stap](tests/files/log.stap)
- [tests/files/pdf-endianerror.pdf](tests/files/pdf-endianerror.pdf)
- [tests/files/pdf_attach.pdf](tests/files/pdf_attach.pdf)
- [tests/test_guest.py](tests/test_guest.py)
- [tests/test_objects.py](tests/test_objects.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_signatures.py](tests/test_signatures.py)
- [tests/test_stap.py](tests/test_stap.py)

</details>



Processing modules in Cuckoo Sandbox are responsible for analyzing the raw data collected during malware execution and transforming it into structured data that can be used for further analysis. These modules act as the foundation of Cuckoo's post-processing capabilities, each dedicated to extracting specific types of information from the analysis data.

## Overview

Processing modules run after the guest analysis completes, taking the raw data produced by the malware execution and converting it into structured information that can be interpreted by signatures and displayed in reports. The processing system sits between the data collection phase (Analysis Engine with the Guest VM Analyzer and Result Server) and the interpretation phase (Signature Engine and Reporting Modules) in Cuckoo's workflow.

```mermaid
flowchart TB
    subgraph "Analysis Flow"
        direction TB
        ResultData[/"Raw Analysis Data"/]
        ProcessingModules["Processing Modules"]
        SignatureEngine["Signature Engine"]
        ReportingModules["Reporting Modules"]
        
        ResultData --> ProcessingModules
        ProcessingModules --> |"Structured Data"| SignatureEngine
        SignatureEngine --> |"Matched Signatures"| ReportingModules
    end
```

Sources: [cuckoo/core/plugins.py:181-328](). [cuckoo/common/abstracts.py:751-823]()

## Processing Module Architecture

Processing modules in Cuckoo are built on the `Processing` abstract base class defined in `abstracts.py`. Each module focuses on a specific aspect of malware behavior or artifact analysis, such as network traffic, static file properties, memory forensics, or screenshots.

```mermaid
classDiagram
    class Processing {
        +int order
        +bool enabled
        +set_options(options)
        +set_task(task)
        +set_machine(machine)
        +set_path(analysis_path)
        +set_results(results)
        +run()*
    }
    Processing <|-- NetworkAnalysis
    Processing <|-- StaticAnalysis
    Processing <|-- BehaviorAnalysis
    Processing <|-- Memory
    Processing <|-- Screenshots
    Processing <|-- Extracted
    Processing <|-- Strings
    Processing <|-- TargetInfo
    
    class NetworkAnalysis {
        +run()
    }
    class StaticAnalysis {
        +run()
    }
    class BehaviorAnalysis {
        +run() 
    }
    class Memory {
        +run()
    }
    class Screenshots {
        +run()
    }
    class Extracted {
        +run()
    }
    class Strings {
        +run()
    }
    class TargetInfo {
        +run()
    }
```

Sources: [cuckoo/common/abstracts.py:751-823](), [tests/test_processing.py:15-44]()

### Base Processing Class

The `Processing` abstract base class provides the foundation for all processing modules. Each module must implement the `run()` method to process the data and return a structured result.

Key attributes of the `Processing` base class:

- `order`: Determines the execution order of processing modules (lower values run first)
- `enabled`: Flag indicating whether the module is enabled by default
- File paths (set automatically when a module is initialized):
  - `analysis_path`: Path to the analysis directory
  - `file_path`: Path to the analyzed file
  - `logs_path`: Path to the logs directory
  - `dropped_path`: Path to extracted files
  - And many others

Sources: [cuckoo/common/abstracts.py:751-823]()

## Processing Execution System

Processing modules are managed and executed by the `RunProcessing` class, which handles the loading, execution, and results compilation of all enabled processing modules.

```mermaid
sequenceDiagram
    participant Core as "Cuckoo Core"
    participant RunProcessing
    participant ProcessingModules as "Processing Modules"
    participant Database as "Results Dictionary"
    
    Core->>RunProcessing: Initialize with task
    RunProcessing->>RunProcessing: populate_machine_info()
    RunProcessing->>ProcessingModules: Sort by order
    
    loop For each module
        RunProcessing->>ProcessingModules: process(module, results)
        ProcessingModules->>ProcessingModules: Check if enabled
        ProcessingModules->>ProcessingModules: Set paths and options
        ProcessingModules->>ProcessingModules: module.run()
        ProcessingModules-->>RunProcessing: Return data
        RunProcessing->>Database: results[key] = data
    end
    
    RunProcessing-->>Core: Return results dictionary
```

Sources: [cuckoo/core/plugins.py:181-328]()

### Module Execution Process:

1. `RunProcessing` is initialized with a task and creates a results dictionary.
2. It populates machine information from the task.
3. Processing modules are sorted by their `order` attribute.
4. Each module is processed in sequence:
   - The module is instantiated
   - Configuration is loaded and checked to see if the module is enabled
   - Paths, task info, and machine info are set
   - The module's `run()` method is called
   - Results are added to the main results dictionary under the module's key
5. The final results dictionary is returned for signature processing and reporting.

Sources: [cuckoo/core/plugins.py:181-328]()

## Standard Processing Modules

Cuckoo comes with several built-in processing modules, each focusing on specific aspects of the analysis data:

| Module | Purpose | Key Features |
|--------|---------|--------------|
| `BehaviorAnalysis` | Process behavioral logs | Constructs process trees, extracts API calls, reconstructs events |
| `Debug` | Extract debug info | Collects error information from analysis |
| `Droidmon` | Android-specific analysis | Processes Android API calls from Droidmon |
| `Extracted` | Process extracted artifacts | Handles files extracted during analysis |
| `Memory` | Memory forensics | Uses Volatility for memory analysis |
| `NetworkAnalysis` | Network traffic analysis | Processes pcap files, extracts HTTP, DNS, etc. |
| `Procmon` | Process Monitor logs | Parses Procmon CSV data |
| `Screenshots` | Screenshot analysis | Processes screenshots, optional OCR |
| `Static` | Static file analysis | Extracts file properties, strings, PE info |
| `Strings` | String extraction | Extracts ASCII and Unicode strings |
| `TargetInfo` | Target information | Provides details about the analyzed file/URL |
| `VirusTotal` | VirusTotal lookups | Checks file hashes against VirusTotal |

Sources: [tests/test_processing.py:27-44](), [cuckoo/processing/static.py](), [cuckoo/processing/memory.py](), [cuckoo/processing/network.py]()

### Module Details

#### Static Analysis

The `Static` module performs a variety of static file analyses, including:

- PE file analysis (imports/exports, resources, sections)
- Office document analysis (macros, EPS)
- PDF analysis (JavaScript, embedded objects)
- Windows Script File analysis
- Archive unpacking
- LNK file analysis

Sources: [cuckoo/processing/static.py:58-319](), [tests/test_processing.py:134-207]()

#### Network Analysis

The `NetworkAnalysis` module processes captured network traffic (PCAP files) to extract:

- DNS requests and responses
- HTTP requests and responses
- TLS/SSL certificates
- SMTP communications
- IRC traffic
- TCP/UDP connections
- ICMP traffic

Sources: [cuckoo/processing/network.py:40-466](), [tests/test_pcap.py:131-166]()

#### Memory Analysis

When a memory dump is available, the `Memory` module uses Volatility to extract:

- Running processes
- Network connections
- Loaded DLLs
- API hooks
- Registry keys
- Injected code

Sources: [cuckoo/processing/memory.py:61-180](), [tests/test_processing.py:684-802]()

#### Behavior Analysis

The `BehaviorAnalysis` module processes behavioral logs from different platforms:

- For Windows: Analyzes API calls captured by the monitor
- For Linux: Processes SystemTap logs
- For macOS: Analyzes DTrace output

It constructs process trees, extracts API calls, and identifies behavioral patterns.

Sources: [cuckoo/processing/platform/linux.py:32-108](), [tests/test_stap.py:10-85](), [tests/test_behavior.py:866-127]()

## Results Integration

Each processing module contributes to a large results dictionary, often called the "fat dict", which contains all the extracted information. This dictionary is then passed to the signature engine for further analysis and eventually to reporting modules for presentation.

The key-value structure allows easy access to specific data types during signature matching and reporting:

```
results = {
    "info": {...},       # Basic analysis information
    "target": {...},     # Target file/URL information
    "behavior": {...},   # Behavioral data (API calls, process tree)
    "network": {...},    # Network traffic analysis
    "static": {...},     # Static file analysis
    "dropped": [...],    # Dropped files
    "procmemory": [...], # Process memory dumps
    "memory": {...},     # Memory analysis
    ...
}
```

Sources: [cuckoo/core/plugins.py:295-328]()

## Creating Custom Processing Modules

To create a custom processing module:

1. Create a new Python file in the `cuckoo/processing/` directory
2. Define a class that inherits from `Processing`
3. Set appropriate `order` and `enabled` attributes
4. Implement the `run()` method to process data and return results

Example structure of a custom processing module:

```python
from cuckoo.common.abstracts import Processing

class MyCustomProcessor(Processing):
    """Description of what this module does."""
    
    order = 10  # Execution order
    enabled = True
    
    def run(self):
        """Process the data and return results."""
        # self.file_path - the analyzed file
        # self.analysis_path - the analysis directory
        
        # Process data
        results = {}
        
        # Return results (will be added to the fat dict under your module's key)
        return results
```

The `key` property defines the key in the results dictionary where your module's output will be stored. If not specified, the module's class name in lowercase will be used.

Sources: [cuckoo/common/abstracts.py:751-823](), [tests/test_processing.py:56-77]()

## Integration with Other Systems

Processing modules are a critical part of Cuckoo's analysis pipeline, sitting between the data collection phase and interpretation phases:

```mermaid
flowchart TD
    subgraph "Cuckoo Analysis Pipeline"
        direction TD
        VM["Guest VM Analysis"]
        ResultServer["Result Server"]
        Processing["Processing Modules"]
        Signatures["Signature Engine"]
        Reporting["Reporting Modules"]
        
        VM -->|"Raw Data"| ResultServer
        ResultServer -->|"Logs, Files, Memory dumps"| Processing
        Processing -->|"Structured Data"| Signatures
        Signatures -->|"Matched Signatures"| Reporting
        Processing -->|"Direct Access"| Reporting
    end
```

Sources: [cuckoo/core/plugins.py:181-328](), [tests/test_signatures.py:534-588]()

## Conclusion

Processing modules are the foundation of Cuckoo's analytical capabilities, transforming raw data into structured information that can be used by signatures and reports. By focusing on specific aspects of the analysis data, they provide a modular and extensible framework for malware analysis.

Understanding how processing modules work is essential for both using Cuckoo effectively and extending its capabilities with custom analysis functionality.

---

# Page: Signature System

# Signature System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/common/abstracts.py](cuckoo/common/abstracts.py)
- [cuckoo/common/objects.py](cuckoo/common/objects.py)
- [cuckoo/core/plugins.py](cuckoo/core/plugins.py)
- [cuckoo/processing/memory.py](cuckoo/processing/memory.py)
- [cuckoo/processing/network.py](cuckoo/processing/network.py)
- [cuckoo/processing/screenshots.py](cuckoo/processing/screenshots.py)
- [cuckoo/processing/static.py](cuckoo/processing/static.py)
- [docs/CHANGELOG](docs/CHANGELOG)
- [tests/files/pdf-endianerror.pdf](tests/files/pdf-endianerror.pdf)
- [tests/files/pdf_attach.pdf](tests/files/pdf_attach.pdf)
- [tests/test_objects.py](tests/test_objects.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_signatures.py](tests/test_signatures.py)

</details>



The Signature System is a core component of Cuckoo Sandbox that identifies malicious behaviors and patterns in analysis results. It works by applying detection rules (signatures) to the processed data collected during sample execution. This page explains how the signature system operates, its architecture, and how it integrates with other components of Cuckoo.

For information about processing modules that generate the data analyzed by signatures, see [Processing Modules](#4.1). For information about how signature results are formatted for output, see [Reporting Modules](#4.3).

## Architecture Overview

The Signature System operates as a post-processing component in the Cuckoo analysis workflow. After a sample has been executed and raw data collected, processing modules transform this data into structured results, which are then analyzed by the signature engine.

### High-Level Signature System Flow

```mermaid
flowchart TD
    subgraph "Cuckoo Analysis Flow"
        SM["Sample Execution"] --> PM["Processing Modules"]
        PM --> SigEngine["Signature Engine"]
        SigEngine --> RM["Reporting Modules"]
    end
    
    subgraph "Signature Engine Internals"
        LoadSig["Load Signatures"] --> FilterSig["Filter Applicable Signatures"]
        FilterSig --> RunSig["Run Signatures Against Results"]
        RunSig --> MatchSig["Collect Matched Signatures"]
        MatchSig --> ScoreSig["Calculate Score"]
    end
    
    PM -.-> LoadSig
    ScoreSig -.-> RM
```

Sources: [cuckoo/core/plugins.py:330-602](cuckoo/core/plugins.py:330-602)

## Core Components

The signature system consists of two primary components:

1. **RunSignatures class**: Orchestrates the loading, filtering, and execution of signatures against analysis results
2. **Signature base class**: Defines the interface that all signatures must implement

### RunSignatures Class

The `RunSignatures` class is responsible for:
- Loading applicable signatures based on version and platform compatibility
- Organizing signatures for efficient dispatch based on API calls and categories
- Processing various types of data (behavioral, Yara matches, extracted files)
- Collecting and scoring matched signatures

```mermaid
classDiagram
    class RunSignatures {
        +version: string
        +available_signatures: list
        +results: dict
        +matched: list
        +signatures: list
        +call_always: set
        +call_for_api: dict
        +call_for_cat: dict
        +init_once()
        +should_load_signature()
        +should_enable_signature()
        +call_signature()
        +yield_calls()
        +process_yara_matches()
        +process_extracted()
        +run()
    }
```

Sources: [cuckoo/core/plugins.py:330-602](cuckoo/core/plugins.py:330-602)

### Signature Base Class

The `Signature` class serves as the foundation for all signature implementations. Each signature defines criteria for identifying specific behaviors or patterns in the analysis results.

```mermaid
classDiagram
    class Signature {
        +name: string
        +description: string
        +severity: int
        +order: int
        +minimum: string
        +maximum: string
        +enabled: bool
        +platform: string
        +filter_apinames: list
        +filter_categories: list
        +marks: list
        +matched: bool
        +init()
        +on_process(process)
        +on_call(call, process)
        +on_yara(category, filepath, match)
        +on_extract(match)
        +on_complete()
        +mark_call()
        +mark_ioc()
        +mark_config()
        +add_match()
        +results()
    }
```

Sources: [cuckoo/common/abstracts.py](cuckoo/common/abstracts.py)

## Signature Execution Flow

The signature system processes data in a specific sequence:

```mermaid
sequenceDiagram
    participant RP as RunProcessing
    participant RS as RunSignatures
    participant S as Signature Instances
    
    RP->>RS: Initialize with analysis results
    
    RS->>S: Load and filter signatures
    
    loop For each signature
        RS->>S: Initialize with signature.init()
    end
    
    loop For each process
        RS->>S: Dispatch process event (on_process)
        
        loop For each API call
            RS->>S: Dispatch API call (on_call)
            alt Signature matches
                S-->>RS: Set matched = True
                RS->>S: Dispatch signature match to other signatures
            end
        end
    end
    
    RS->>S: Process Yara matches (on_yara)
    RS->>S: Process extracted content (on_extract)
    
    loop For each signature
        RS->>S: Completion event (on_complete)
    end
    
    S-->>RS: Return matched signatures
    RS-->>RP: Update results with signatures and score
```

Sources: [cuckoo/core/plugins.py:535-602](cuckoo/core/plugins.py:535-602)

## Event-Based Signature System

Cuckoo uses an event-based signature system, where signatures can respond to various events that occur during analysis:

| Event Method | Description |
|-------------|-------------|
| `on_process(process)` | Called when a new process is created |
| `on_call(call, process)` | Called for each API call in a process |
| `on_yara(category, path, match)` | Called for each Yara match in the analysis |
| `on_extract(match)` | Called for each extracted artifact |
| `on_complete()` | Called after all events have been processed |
| `on_signature(signature)` | Called when another signature matches |

Additionally, signatures can implement specific API call handlers using the naming convention `on_call_[API_NAME]`. For example, `on_call_CreateFile` would be called only for CreateFile API calls.

Sources: [cuckoo/core/plugins.py:368-373](cuckoo/core/plugins.py:368-373), [cuckoo/core/plugins.py:481-492](cuckoo/core/plugins.py:481-492)

## Signature Filtering and Dispatching

The signature system efficiently directs events to interested signatures through several filtering mechanisms:

1. **API name filtering**: Signatures specify which API calls they're interested in via the `filter_apinames` property
2. **Category filtering**: Signatures can filter by category (e.g., "process", "network") via the `filter_categories` property
3. **Platform filtering**: Signatures specify which platforms they apply to via the `platform` property
4. **Version filtering**: Signatures specify minimum and maximum Cuckoo versions they support

This filtering approach prevents unnecessary signature execution and improves performance, especially when dealing with large numbers of API calls.

Sources: [cuckoo/core/plugins.py:330-401](cuckoo/core/plugins.py:330-401), [tests/test_signatures.py:53-115](tests/test_signatures.py:53-115)

## Signature Matching and Scoring

When a signature identifies a pattern of interest, it returns `True` from the relevant event handler, which marks the signature as "matched". Matched signatures:

1. Are added to the results with their metadata
2. Contribute to the overall analysis score based on their severity (1-5)
3. Can add "marks" to the results, providing additional context about what was detected
4. Can trigger other signatures via the `on_signature` event

The final score is calculated by summing the severity values of all matched signatures, divided by 5.0 (capped at 10).

Sources: [cuckoo/core/plugins.py:569-594](cuckoo/core/plugins.py:569-594)

## Yara Integration

The signature system integrates with Yara to identify patterns in static data, including:

1. **Files**: The original sample and dropped files
2. **Memory dumps**: Process memory dumps
3. **Extracted content**: Data extracted during analysis

Yara matches are dispatched to signatures via the `on_yara` method, which provides the match category, file path, and match details.

```mermaid
flowchart TD
    Sample["Sample"] -->|Analyze| Yara["Yara Engine"]
    MemDump["Memory Dumps"] -->|Analyze| Yara
    Dropped["Dropped Files"] -->|Analyze| Yara
    Extracted["Extracted Content"] -->|Analyze| Yara
    
    Yara -->|Match| SigEngine["Signature Engine"]
    SigEngine -->|on_yara| Signatures["Signature Instances"]
```

Sources: [cuckoo/core/plugins.py:494-525](cuckoo/core/plugins.py:494-525), [cuckoo/common/objects.py:319-363](cuckoo/common/objects.py:319-363)

## Creating Custom Signatures

Custom signatures can be created by extending the `Signature` base class and implementing the relevant event handlers. Here's an example structure for a custom signature:

```python
class MyCustomSignature(Signature):
    name = "my_custom_behavior"
    description = "Detects specific suspicious behavior"
    severity = 3
    categories = ["process"]
    authors = ["Your Name"]
    minimum = "2.0.0"
    maximum = None
    
    # Filter for specific API calls
    filter_apinames = ["CreateFile", "RegSetValue"]
    
    def on_call(self, call, process):
        if call["api"] == "CreateFile" and "system32" in call["arguments"]["filepath"]:
            self.mark_call()
            return True
        return False
```

The key requirements for a valid signature include:
- Unique name
- Description of what it detects
- Severity level (1-5)
- Compatible Cuckoo versions
- Appropriate event handlers

Sources: [tests/test_signatures.py:162-183](tests/test_signatures.py:162-183), [tests/test_signatures.py:277-305](tests/test_signatures.py:277-305)

## Configuration Extraction

The signature system also supports extracting configuration information from malware samples. Signatures can mark identified configuration elements using the `mark_config` method:

```python
def on_complete(self):
    self.mark_config({
        "family": "trojan_name", 
        "c2": ["c2server.com", "backup-c2.net"],
        "version": "1.2"
    })
    return True
```

These configuration details are consolidated and added to the analysis results, making it easier to identify and track malware families and their command and control infrastructure.

Sources: [cuckoo/core/plugins.py:584-587](cuckoo/core/plugins.py:584-587), [tests/test_signatures.py:277-306](tests/test_signatures.py:277-306)

## Signature System Lifecycle

The complete lifecycle of the signature system is as follows:

```mermaid
stateDiagram-v2
    [*] --> InitializeSystem
    InitializeSystem --> LoadSignatures: RunSignatures.init_once()
    LoadSignatures --> FilterSignatures: should_load_signature()
    FilterSignatures --> Initialize: RunSignatures.__init__()
    Initialize --> FilterByPlatform: should_enable_signature()
    FilterByPlatform --> OrganizeSignatures
    OrganizeSignatures --> ProcessBehavioralData: run()
    ProcessBehavioralData --> ProcessYaraMatches
    ProcessYaraMatches --> ProcessExtractedData
    ProcessExtractedData --> CompletionEvents: on_complete()
    CompletionEvents --> CollectResults
    CollectResults --> CalculateScore
    CalculateScore --> [*]
```

Sources: [cuckoo/core/plugins.py:535-602](cuckoo/core/plugins.py:535-602)

## Performance Considerations

The signature system is designed for efficiency through:

1. **Filtering before execution**: Signatures specify which events they're interested in, preventing unnecessary method calls
2. **Caching dispatch information**: The system builds lookup tables for efficient event routing
3. **Early termination**: Once a signature matches, its event handlers are no longer called
4. **Ordered execution**: Signatures are executed in order of their `order` property, allowing more important signatures to run first

These optimizations are crucial when dealing with large numbers of API calls and signatures.

Sources: [cuckoo/core/plugins.py:351-367](cuckoo/core/plugins.py:351-367), [cuckoo/core/plugins.py:458-473](cuckoo/core/plugins.py:458-473)

## Integration with Processing and Reporting

The signature system integrates tightly with Cuckoo's processing and reporting systems:

- **Input**: Receives structured data from processing modules
- **Output**: Adds signature matches and score to the analysis results
- **Flow**: Is executed by the `RunProcessing` class after all processing modules have completed

This integration ensures that signatures have access to all available data and that their results are properly included in the final analysis report.

Sources: [cuckoo/core/plugins.py:181-328](cuckoo/core/plugins.py:181-328)

---

# Page: Reporting Modules

# Reporting Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/common/abstracts.py](cuckoo/common/abstracts.py)
- [cuckoo/common/objects.py](cuckoo/common/objects.py)
- [cuckoo/core/plugins.py](cuckoo/core/plugins.py)
- [cuckoo/processing/memory.py](cuckoo/processing/memory.py)
- [cuckoo/processing/network.py](cuckoo/processing/network.py)
- [cuckoo/processing/screenshots.py](cuckoo/processing/screenshots.py)
- [cuckoo/processing/static.py](cuckoo/processing/static.py)
- [docs/CHANGELOG](docs/CHANGELOG)
- [tests/files/pdf-endianerror.pdf](tests/files/pdf-endianerror.pdf)
- [tests/files/pdf_attach.pdf](tests/files/pdf_attach.pdf)
- [tests/test_objects.py](tests/test_objects.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_signatures.py](tests/test_signatures.py)

</details>



Reporting modules are a key component in the Cuckoo Sandbox ecosystem, responsible for transforming the processed analysis results into various output formats. These modules represent the final stage in the Cuckoo analysis pipeline where data is converted into human-readable reports or machine-consumable formats for integration with other systems. For information about the Processing modules that generate the analysis data, see [Processing Modules](#4.1).

## Overview of the Reporting System

The reporting system in Cuckoo takes the analysis results dictionary generated by the processing modules and passes it to the enabled reporting modules. Each reporting module can then transform this data into a specific output format or send it to an external service.

```mermaid
graph TB
    subgraph "Analysis Workflow"
        Sample["Malware Sample"] --> Analysis["Analysis Engine"]
        Analysis --> Processing["Processing Modules"]
        Processing --> Results["Analysis Results Dictionary"]
        Results --> ReportingEngine["Reporting Engine"]
        ReportingEngine --> Reports["Generated Reports"]
    end

    subgraph "Reporting Engine"
        Results2["Analysis Results Dictionary"] --> RM["RunReporting Class"]
        RM --> LoadModules["Load Enabled Modules"]
        LoadModules --> ExecuteModules["Execute Each Module"]
        ExecuteModules --> GenerateReports["Generate Reports"]
    end
```

Sources: [cuckoo/core/plugins.py:604-717]()

## How Reporting Modules Work

The reporting modules are managed by the `RunReporting` class, which handles the loading, configuration, and execution of all enabled reporting modules. Here's how the reporting system works:

1. The `RunReporting` class is initialized with the task information and analysis results
2. For each available reporting module:
   - The module is instantiated
   - Module configurations are loaded from reporting.conf
   - The module is skipped if disabled in the configuration
   - Paths to analysis results and task information are set
   - The module's `run()` method is called with the analysis results

```mermaid
sequenceDiagram
    participant Core as "Cuckoo Core"
    participant ReportEngine as "RunReporting Class"
    participant ReportModule as "Report Module"
    participant Config as "reporting.conf"
    
    Core->>ReportEngine: Initialize with results
    ReportEngine->>ReportEngine: Load reporting modules
    loop For each module
        ReportEngine->>ReportModule: Instantiate
        ReportEngine->>Config: Load module configuration
        alt Module enabled
            ReportEngine->>ReportModule: set_path(analysis_path)
            ReportEngine->>ReportModule: set_task(task)
            ReportEngine->>ReportModule: set_options(options)
            ReportEngine->>ReportModule: run(results)
            ReportModule->>ReportModule: Process results & generate output
        else Module disabled
            ReportEngine->>ReportEngine: Skip module
        end
    end
    ReportEngine->>Core: All reports generated
```

Sources: [cuckoo/core/plugins.py:604-717]()

## Report Class Structure

All reporting modules inherit from the abstract `Report` class defined in Cuckoo's common abstracts. The base class provides several helper methods and properties:

```
Report (base class)
├── order - determines execution order
├── set_path(analysis_path) - sets paths for reports
├── set_options(options) - sets configuration options
├── set_task(task) - sets task information
└── run() - must be implemented by subclasses
```

Sources: [cuckoo/common/abstracts.py:752-808]()

## Available Reporting Modules

Cuckoo Sandbox includes several built-in reporting modules, each serving a different purpose:

| Module | Description |
|--------|-------------|
| **HTML Report** | Generates a comprehensive HTML report with visualizations for human analysis |
| **JSON Report** | Exports results as a JSON file for machine processing |
| **MAEC Report** | Generates a report in Malware Attribute Enumeration and Characterization format |
| **MongoDB Report** | Stores analysis results in a MongoDB database |
| **HPFeeds Report** | Sends analysis results to an HPFeeds broker |
| **ElasticSearch Report** | Stores analysis results in an Elasticsearch instance |
| **Metadata Report** | Extracts key metadata from the analysis |

Sources: [docs/CHANGELOG:175-218](), [docs/CHANGELOG:80-91]()

## Reporting Configuration

Reporting modules are configured through the `reporting.conf` file. Each module has its own section where you can enable/disable it and set module-specific options. For example:

```ini
[json]
enabled = yes
indent = 4
encoding = utf-8

[mongodb]
enabled = no
host = 127.0.0.1
port = 27017
db = cuckoo
```

The configuration is loaded by the `RunReporting` class when initializing each module, and if a module is disabled in the configuration, it will be skipped.

Sources: [cuckoo/core/plugins.py:637-645]()

## Order of Execution

Reporting modules have an `order` attribute that determines their execution sequence. Modules with lower order values are executed first. This allows for dependencies between reporting modules, where one module may need the output of another.

```python
# Ensure reporting order.
reporting_list.sort(key=lambda module: module.order)
```

Sources: [cuckoo/core/plugins.py:656-658]()

## Implementation Flow of Reporting Modules

```mermaid
graph TD
    subgraph "ReportingModule"
        Init["Initialize Module"] --> LoadConfig["Load Configuration"]
        LoadConfig --> CheckEnabled["Check if Enabled"]
        CheckEnabled -- "Yes" --> SetPaths["Set Analysis Paths"]
        CheckEnabled -- "No" --> Skip["Skip Module"]
        SetPaths --> RunModule["Execute run() Method"]
        RunModule --> ProcessResults["Process Analysis Results"]
        ProcessResults --> GenerateOutput["Generate Output"]
    end

    subgraph "OutputTypes"
        GenerateOutput --> HTMLOutput["HTML Report"]
        GenerateOutput --> JSONOutput["JSON Data"]
        GenerateOutput --> DBStore["Database Storage"]
        GenerateOutput --> ExternalSystem["External System Integration"]
    end
```

Sources: [cuckoo/core/plugins.py:618-674]()

## Creating Custom Reporting Modules

To create a custom reporting module:

1. Create a new Python file in the `cuckoo/reporting` directory
2. Define a class that inherits from the `Report` base class
3. Set the `order` attribute to control execution order
4. Implement the `run(self, results)` method to process results and generate output
5. Add a configuration section for your module in reporting.conf

Example structure of a custom reporting module:

```python
from cuckoo.common.abstracts import Report

class MyCustomReport(Report):
    """Custom reporting module description."""
    
    # Lower order means this module runs earlier
    order = 10
    
    def run(self, results):
        """Generate the report.
        @param results: Full results dictionary.
        """
        # Process the results
        # Generate your report format
        # Write to file or send to external system
```

Sources: [cuckoo/common/abstracts.py:752-808](), [cuckoo/core/plugins.py:604-717]()

## Error Handling in Reporting Modules

The `RunReporting` class includes error handling for different types of errors that might occur during report generation:

1. **Dependency Errors**: When a module is missing dependencies
2. **Report Errors**: When a module encounters an error while generating the report
3. **General Exceptions**: For any other unexpected errors

In all cases, the error is logged but does not stop the execution of other reporting modules.

Sources: [cuckoo/core/plugins.py:661-673]()

## Integration with the Processing System

Reporting modules receive the full analysis results dictionary generated by the processing modules. This dictionary contains structured data about all aspects of the analysis, including file information, behavioral analysis, network traffic, and more.

The structure of this dictionary can be examined by enabling the JSON reporting module and looking at the generated JSON file.

Sources: [cuckoo/core/plugins.py:299-328]()

## Conclusion

Reporting modules are a powerful feature of Cuckoo Sandbox that allows for flexible output of analysis results. By using different reporting modules, you can tailor the output to your specific needs, whether that's generating human-readable reports, storing results in a database, or integrating with other security tools.

The modular design makes it easy to add custom reporting capabilities to fit specialized workflows or environments. Understanding how reporting modules work is essential for getting the most out of Cuckoo Sandbox's analysis capabilities.

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [cuckoo/auxiliary/mitm.py](cuckoo/auxiliary/mitm.py)
- [cuckoo/auxiliary/replay.py](cuckoo/auxiliary/replay.py)
- [cuckoo/private/cwd/conf/auxiliary.conf](cuckoo/private/cwd/conf/auxiliary.conf)
- [cuckoo/private/cwd/conf/virtualbox.conf](cuckoo/private/cwd/conf/virtualbox.conf)
- [cuckoo/web/analysis/urls.py](cuckoo/web/analysis/urls.py)
- [cuckoo/web/controllers/analysis/control/__init__.py](cuckoo/web/controllers/analysis/control/__init__.py)
- [cuckoo/web/controllers/analysis/control/api.py](cuckoo/web/controllers/analysis/control/api.py)
- [cuckoo/web/controllers/analysis/control/routes.py](cuckoo/web/controllers/analysis/control/routes.py)
- [cuckoo/web/src/handlebars/control-simple-select.hbs](cuckoo/web/src/handlebars/control-simple-select.hbs)
- [cuckoo/web/src/handlebars/control-toggle-list.hbs](cuckoo/web/src/handlebars/control-toggle-list.hbs)
- [cuckoo/web/src/handlebars/control-top-select.hbs](cuckoo/web/src/handlebars/control-top-select.hbs)
- [cuckoo/web/src/handlebars/dashboard-table.hbs](cuckoo/web/src/handlebars/dashboard-table.hbs)
- [cuckoo/web/src/handlebars/submission-file-detail.hbs](cuckoo/web/src/handlebars/submission-file-detail.hbs)
- [cuckoo/web/src/handlebars/submission-selection-list.hbs](cuckoo/web/src/handlebars/submission-selection-list.hbs)
- [cuckoo/web/src/handlebars/submission-task-table-body.hbs](cuckoo/web/src/handlebars/submission-task-table-body.hbs)
- [cuckoo/web/src/scripts/app.js](cuckoo/web/src/scripts/app.js)
- [cuckoo/web/src/scripts/submission/components/Analysis.js](cuckoo/web/src/scripts/submission/components/Analysis.js)
- [cuckoo/web/src/scripts/submission/components/DnDUpload.js](cuckoo/web/src/scripts/submission/components/DnDUpload.js)
- [cuckoo/web/src/scripts/submission/components/FileTree.js](cuckoo/web/src/scripts/submission/components/FileTree.js)
- [cuckoo/web/src/scripts/submission/components/InterfaceControllers.js](cuckoo/web/src/scripts/submission/components/InterfaceControllers.js)
- [cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js](cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js)
- [cuckoo/web/src/scripts/submission/submission.js](cuckoo/web/src/scripts/submission/submission.js)
- [cuckoo/web/src/scss/components/_cuckoo-filetree.scss](cuckoo/web/src/scss/components/_cuckoo-filetree.scss)
- [cuckoo/web/src/scss/components/_dashboard.scss](cuckoo/web/src/scss/components/_dashboard.scss)
- [cuckoo/web/src/scss/components/_flex-form.scss](cuckoo/web/src/scss/components/_flex-form.scss)
- [cuckoo/web/src/scss/components/_flex-grid.scss](cuckoo/web/src/scss/components/_flex-grid.scss)
- [cuckoo/web/src/scss/components/_table.scss](cuckoo/web/src/scss/components/_table.scss)
- [cuckoo/web/src/scss/main.scss](cuckoo/web/src/scss/main.scss)
- [cuckoo/web/static/css/main.css](cuckoo/web/static/css/main.css)
- [cuckoo/web/static/js/cuckoo/app.js](cuckoo/web/static/js/cuckoo/app.js)
- [cuckoo/web/static/js/cuckoo/submission.js](cuckoo/web/static/js/cuckoo/submission.js)
- [cuckoo/web/static/js/handlebars-templates.js](cuckoo/web/static/js/handlebars-templates.js)
- [cuckoo/web/templates/analysis/pending.html](cuckoo/web/templates/analysis/pending.html)
- [cuckoo/web/templates/dashboard/index.html](cuckoo/web/templates/dashboard/index.html)
- [cuckoo/web/templates/submission/postsubmit.html](cuckoo/web/templates/submission/postsubmit.html)
- [tests/test_web.py](tests/test_web.py)

</details>



The Web Interface of Cuckoo Sandbox provides a user-friendly way to interact with the system through a browser. It facilitates sample submission, analysis configuration, results viewing, and system monitoring. This document covers the architecture, components, features, and workflows of the web interface.

## Architecture Overview

The Cuckoo Web Interface is built on Django and consists of several interconnected components that work together to provide a seamless user experience.

```mermaid
graph TD
    subgraph "Web Interface Components"
        WebUI["Web UI"]
        RestAPI["REST API"]
        TemplateEngine["Django Template Engine"]
        Controllers["Controllers"]
        StaticAssets["Static Assets<br>(JS/CSS)"]
    end
    
    subgraph "Core Interfaces"
        SubmissionInterface["Submission Interface"]
        AnalysisInterface["Analysis Interface"]
        RDPInterface["Remote Control Interface"]
        DashboardInterface["Dashboard"]
    end
    
    subgraph "Backend Integration"
        CoreAPI["Cuckoo Core API"]
        Database[(Database)]
        StorageSystem["File Storage"]
    end
    
    WebUI --> TemplateEngine
    WebUI --> StaticAssets
    WebUI --> Controllers
    RestAPI --> Controllers
    
    Controllers --> CoreAPI
    Controllers --> Database
    Controllers --> StorageSystem
    
    SubmissionInterface --> WebUI
    AnalysisInterface --> WebUI
    RDPInterface --> WebUI
    DashboardInterface --> WebUI
```

Sources:
- [cuckoo/web/analysis/urls.py:1-17]()
- [cuckoo/web/controllers/analysis/control/api.py:1-50]()
- [cuckoo/web/static/js/cuckoo/app.js:1-30]()
- [cuckoo/web/src/scripts/app.js:1-30]()

## Component Structure

The Web Interface is organized into distinct but interrelated modules that handle different aspects of the user interaction.

```mermaid
classDiagram
    class AnalysisRoutes {
        +recent()
        +redirect_default(task_id)
        +detail(request, task_id, category)
        +export(task_id)
    }
    
    class SubmissionRoutes {
        +index()
        +presubmit(submit_id)
        +postsubmit(submit_id)
        +submit_manager()
    }
    
    class ControlApi {
        +tunnel(request, task_id)
        +store_screenshots(request, task_id, body)
        +get_report(task_id)
    }
    
    class AnalysisInterface {
        -filetree
        -form
        -dndupload
        +initialise()
        +getData()
    }
    
    class FileTree {
        +draw()
        +serialize()
        +detailView()
    }
    
    class CuckooWeb {
        +csrf_token()
        +api_post()
        +submit_url()
        +toggle_page_freeze()
    }
    
    AnalysisRoutes --> ControlApi: uses
    SubmissionRoutes --> AnalysisInterface: initializes
    AnalysisInterface --> FileTree: contains
    AnalysisRoutes --> CuckooWeb: leverages
    SubmissionRoutes --> CuckooWeb: leverages
```

Sources:
- [cuckoo/web/controllers/analysis/routes.py]()
- [cuckoo/web/controllers/submission/routes.py]()
- [cuckoo/web/controllers/analysis/control/api.py:30-215]()
- [cuckoo/web/src/scripts/submission/components/Analysis.js:1-30]()
- [cuckoo/web/src/scripts/submission/components/FileTree.js:1-50]()
- [cuckoo/web/static/js/cuckoo/app.js:18-100]()

## Key Features

### 1. Dashboard

The dashboard provides an overview of the system status, recent analyses, and quick access to common functions.

| Feature | Description |
|---------|-------------|
| System Information | Displays CPU, memory, and disk usage statistics |
| Recent Analyses | Shows recently submitted samples and their status |
| Quick Submit | Provides quick access to file/URL submission |
| Version Information | Shows current Cuckoo version and update status |

Sources:
- [cuckoo/web/templates/dashboard/index.html:1-105]()
- [cuckoo/web/src/scss/components/_dashboard.scss:1-50]()

### 2. Submission Interface

The submission interface allows users to upload samples for analysis and configure analysis options.

```mermaid
sequenceDiagram
    participant User
    participant SubmissionUI as "Submission UI"
    participant DnDUpload as "DnDUpload"
    participant FileTree as "FileTree"
    participant SubmitAPI as "Submit API"
    participant CoreSystem as "Cuckoo Core"
    
    User->>SubmissionUI: Access submit page
    SubmissionUI->>User: Show file upload interface
    
    User->>DnDUpload: Upload file(s)
    DnDUpload->>SubmitAPI: presubmit(files)
    SubmitAPI->>SubmissionUI: Return submit_id
    
    SubmissionUI->>FileTree: Initialize with submit_id
    FileTree->>SubmitAPI: Get file structure
    SubmitAPI->>FileTree: Return file details
    
    FileTree->>SubmissionUI: Display file tree
    User->>SubmissionUI: Configure analysis options
    
    User->>SubmissionUI: Click "Analyze"
    SubmissionUI->>SubmitAPI: Submit analysis request
    SubmitAPI->>CoreSystem: Create analysis tasks
    
    SubmitAPI->>SubmissionUI: Return task IDs
    SubmissionUI->>User: Redirect to post-submit page
```

Sources:
- [cuckoo/web/src/scripts/submission/submission.js:1-100]()
- [cuckoo/web/static/js/cuckoo/submission.js:1-50]()
- [cuckoo/web/src/scripts/submission/components/DnDUpload.js:1-60]()
- [cuckoo/web/src/scripts/submission/components/FileTree.js:1-100]()

#### Analysis Configuration Options

The submission interface provides extensive configuration options:

| Option Category | Available Settings |
|-----------------|-------------------|
| Package | Execution environment (exe, doc, pdf, etc.) |
| Machine | Virtual machine selection |
| Network Routing | Internet, tor, VPN, InetSim, drop |
| Analysis Options | Timeout, process memory dump, human interaction simulation |
| Priority | Low, medium, high |

Sources:
- [cuckoo/web/src/scripts/submission/submission.js:27-60]()
- [cuckoo/web/src/scripts/submission/components/InterfaceControllers.js:1-50]()

### 3. Analysis Results Interface

The analysis results interface displays comprehensive information about completed analyses, including process behavior, network activity, and static analysis results.

```mermaid
graph TD
    subgraph "Analysis Results View"
        Summary["Summary View"]
        Static["Static Analysis"]
        Behavior["Behavioral Analysis"]
        Network["Network Analysis"]
        Memory["Memory Analysis"]
        Screenshots["Screenshots"]
        Dropped["Dropped Files"]
    end
    
    subgraph "Specialized Components"
        ProcessTree["Process Tree Viewer"]
        NetworkPackets["Network Packet Analysis"]
        HTTPRequests["HTTP Requests Viewer"]
        SignatureMatches["Signature Matches"]
    end
    
    Summary --> Static
    Summary --> Behavior
    Summary --> Network
    Summary --> Memory
    Summary --> Screenshots
    Summary --> Dropped
    
    Behavior --> ProcessTree
    Network --> NetworkPackets
    Network --> HTTPRequests
    Summary --> SignatureMatches
```

Sources:
- [cuckoo/web/controllers/analysis/routes.py]()
- [tests/test_web.py:462-543]()

### 4. Remote Control Interface

The remote control feature allows users to interact with the guest VM during analysis through a browser-based interface.

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant ControlAPI as "Control API"
    participant Guacamole as "Guacamole Client"
    participant VM as "Virtual Machine"
    
    User->>WebUI: Access control panel
    WebUI->>ControlAPI: Check if control enabled
    ControlAPI->>WebUI: Confirm availability
    
    User->>WebUI: Request connection
    WebUI->>ControlAPI: tunnel(connect)
    ControlAPI->>Guacamole: Create connection
    Guacamole->>VM: Establish connection
    
    ControlAPI->>WebUI: Return connection ID
    
    loop Interactive Session
        User->>WebUI: Send input
        WebUI->>ControlAPI: tunnel(write)
        ControlAPI->>Guacamole: Forward input
        Guacamole->>VM: Send to VM
        
        VM->>Guacamole: Return display updates
        Guacamole->>ControlAPI: Forward updates
        ControlAPI->>WebUI: tunnel(read)
        WebUI->>User: Update display
    end
    
    User->>WebUI: End session
    WebUI->>ControlAPI: Close connection
```

Sources:
- [cuckoo/web/controllers/analysis/control/api.py:37-215]()
- [cuckoo/web/controllers/analysis/control/routes.py:14-30]()
- [tests/test_web.py:58-162]()

### 5. API Interface

The web interface provides a RESTful API for programmatic interaction with Cuckoo.

| Endpoint Category | Purpose |
|-------------------|---------|
| Submit API | Create new analysis tasks |
| Analysis API | Retrieve analysis results |
| Task API | Manage and query tasks |
| File API | Download samples and generated artifacts |
| Control API | Interact with running analyses |

Sources:
- [cuckoo/web/controllers/analysis/api.py]()
- [cuckoo/web/controllers/submission/api.py]()
- [cuckoo/web/controllers/analysis/control/api.py:77-129]()

## Frontend Technologies

The web interface uses modern frontend technologies for a responsive and interactive user experience.

| Technology | Purpose |
|------------|---------|
| Django | Web framework for server-side rendering |
| jQuery | JavaScript library for DOM manipulation |
| Handlebars | Templating engine for client-side rendering |
| SCSS | CSS preprocessor for styling |
| FontAwesome | Icon toolkit |
| Chart.js | Visualization of analysis data |
| Bootstrap components | UI framework for responsive design |

Sources:
- [cuckoo/web/static/js/handlebars-templates.js:1-50]()
- [cuckoo/web/src/scss/main.scss:1-109]()
- [cuckoo/web/static/css/main.css:1-70]()
- [cuckoo/web/static/js/cuckoo/app.js:18-100]()

## User Workflows

### Sample Submission Workflow

```mermaid
stateDiagram-v2
    [*] --> Dashboard
    Dashboard --> SubmitPage: Click "Submit"
    SubmitPage --> FileUpload: Drop files or upload
    FileUpload --> PreSubmit: Files processed
    PreSubmit --> ConfigurationPage: Files listed
    ConfigurationPage --> ConfigOptions: Select options
    ConfigOptions --> SubmitAnalysis: Click "Analyze"
    SubmitAnalysis --> Processing: Processing submission
    Processing --> PostSubmit: Tasks created
    PostSubmit --> TaskTracking: Monitor progress
    TaskTracking --> AnalysisResults: Tasks complete
    AnalysisResults --> [*]
```

Sources:
- [cuckoo/web/templates/submission/postsubmit.html:1-54]()
- [cuckoo/web/src/scripts/submission/submission.js:599-621]()

### Analysis Results Workflow

```mermaid
stateDiagram-v2
    [*] --> Dashboard
    Dashboard --> RecentAnalyses: Click "Recent"
    RecentAnalyses --> AnalysisDetails: Select analysis
    
    AnalysisDetails --> SummaryView: Default view
    
    SummaryView --> StaticAnalysis: Click "Static"
    SummaryView --> BehaviorAnalysis: Click "Behavior"
    SummaryView --> NetworkAnalysis: Click "Network"
    SummaryView --> MemoryAnalysis: Click "Memory"
    SummaryView --> ScreenshotsView: Click "Screenshots"
    SummaryView --> DroppedFiles: Click "Dropped Files"
    
    StaticAnalysis --> AnalysisDetails
    BehaviorAnalysis --> AnalysisDetails
    NetworkAnalysis --> AnalysisDetails
    MemoryAnalysis --> AnalysisDetails
    ScreenshotsView --> AnalysisDetails
    DroppedFiles --> AnalysisDetails
    
    AnalysisDetails --> [*]
```

Sources:
- [cuckoo/web/analysis/urls.py:18-67]()
- [tests/test_web.py:462-500]()

## Common Problems and Solutions

| Problem | Solution |
|---------|----------|
| File upload fails | Check file size limits and CSRF token configuration |
| Analysis shows as pending indefinitely | Check Cuckoo processing daemon status |
| Remote control not available | Ensure Guacamole is configured and enabled in configuration |
| API returns CSRF errors | Include X-CSRFToken header in requests |
| Analysis results not showing | Verify task status and check for processing errors |

Sources:
- [cuckoo/web/static/js/cuckoo/app.js:41-70]()
- [cuckoo/web/controllers/analysis/control/api.py:132-160]()
- [tests/test_web.py:719-738]()

## Integration with Cuckoo Core

The web interface interacts with the Cuckoo core components through a well-defined API and database integration.

```mermaid
graph TD
    subgraph "Web Interface"
        WebUI["Web UI"]
        WebAPI["Web API Controllers"]
    end
    
    subgraph "Cuckoo Core"
        TaskDB[(Task Database)]
        ProcessModules["Processing Modules"]
        SubmitManager["Submit Manager"]
        AnalysisManager["Analysis Manager"]
    end
    
    WebUI -->|"User Actions"| WebAPI
    WebAPI -->|"Create Tasks"| SubmitManager
    WebAPI -->|"Query Results"| TaskDB
    WebAPI -->|"Control Analysis"| AnalysisManager
    
    SubmitManager -->|"Store Tasks"| TaskDB
    AnalysisManager -->|"Update Status"| TaskDB
    ProcessModules -->|"Store Results"| TaskDB
    
    TaskDB -->|"Retrieve Analysis"| WebAPI
    WebAPI -->|"Render Results"| WebUI
```

Sources:
- [cuckoo/web/src/scripts/submission/submission.js:620-630]()
- [cuckoo/web/controllers/analysis/control/api.py:24-36]()
- [cuckoo/web/controllers/analysis/routes.py]()

## Conclusion

The Cuckoo Sandbox Web Interface provides a comprehensive, user-friendly front-end for interacting with the malware analysis system. Its modular design facilitates sample submission, analysis configuration, and result visualization while offering programmatic access through its REST API.

For more detailed information about specific components:
- For submission options, see the Submission Interface page
- For analysis reports structure, see the Analysis Reports page
- For remote control capabilities, see the Remote Control Feature page
- For API documentation, see the Web API page

---

# Page: Submission Interface

# Submission Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/common/files.py](cuckoo/common/files.py)
- [cuckoo/common/utils.py](cuckoo/common/utils.py)
- [cuckoo/common/virustotal.py](cuckoo/common/virustotal.py)
- [cuckoo/core/database.py](cuckoo/core/database.py)
- [cuckoo/core/submit.py](cuckoo/core/submit.py)
- [cuckoo/web/controllers/submission/api.py](cuckoo/web/controllers/submission/api.py)
- [cuckoo/web/src/handlebars/control-simple-select.hbs](cuckoo/web/src/handlebars/control-simple-select.hbs)
- [cuckoo/web/src/handlebars/control-toggle-list.hbs](cuckoo/web/src/handlebars/control-toggle-list.hbs)
- [cuckoo/web/src/handlebars/control-top-select.hbs](cuckoo/web/src/handlebars/control-top-select.hbs)
- [cuckoo/web/src/handlebars/dashboard-table.hbs](cuckoo/web/src/handlebars/dashboard-table.hbs)
- [cuckoo/web/src/handlebars/submission-file-detail.hbs](cuckoo/web/src/handlebars/submission-file-detail.hbs)
- [cuckoo/web/src/handlebars/submission-selection-list.hbs](cuckoo/web/src/handlebars/submission-selection-list.hbs)
- [cuckoo/web/src/handlebars/submission-task-table-body.hbs](cuckoo/web/src/handlebars/submission-task-table-body.hbs)
- [cuckoo/web/src/scripts/app.js](cuckoo/web/src/scripts/app.js)
- [cuckoo/web/src/scripts/submission/components/Analysis.js](cuckoo/web/src/scripts/submission/components/Analysis.js)
- [cuckoo/web/src/scripts/submission/components/DnDUpload.js](cuckoo/web/src/scripts/submission/components/DnDUpload.js)
- [cuckoo/web/src/scripts/submission/components/FileTree.js](cuckoo/web/src/scripts/submission/components/FileTree.js)
- [cuckoo/web/src/scripts/submission/components/InterfaceControllers.js](cuckoo/web/src/scripts/submission/components/InterfaceControllers.js)
- [cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js](cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js)
- [cuckoo/web/src/scripts/submission/submission.js](cuckoo/web/src/scripts/submission/submission.js)
- [cuckoo/web/src/scss/components/_cuckoo-filetree.scss](cuckoo/web/src/scss/components/_cuckoo-filetree.scss)
- [cuckoo/web/src/scss/components/_dashboard.scss](cuckoo/web/src/scss/components/_dashboard.scss)
- [cuckoo/web/src/scss/components/_flex-form.scss](cuckoo/web/src/scss/components/_flex-form.scss)
- [cuckoo/web/src/scss/components/_flex-grid.scss](cuckoo/web/src/scss/components/_flex-grid.scss)
- [cuckoo/web/src/scss/components/_table.scss](cuckoo/web/src/scss/components/_table.scss)
- [cuckoo/web/src/scss/main.scss](cuckoo/web/src/scss/main.scss)
- [cuckoo/web/static/css/main.css](cuckoo/web/static/css/main.css)
- [cuckoo/web/static/js/cuckoo/app.js](cuckoo/web/static/js/cuckoo/app.js)
- [cuckoo/web/static/js/cuckoo/submission.js](cuckoo/web/static/js/cuckoo/submission.js)
- [cuckoo/web/static/js/handlebars-templates.js](cuckoo/web/static/js/handlebars-templates.js)
- [cuckoo/web/templates/analysis/pending.html](cuckoo/web/templates/analysis/pending.html)
- [cuckoo/web/templates/dashboard/index.html](cuckoo/web/templates/dashboard/index.html)
- [cuckoo/web/templates/submission/postsubmit.html](cuckoo/web/templates/submission/postsubmit.html)
- [tests/test_database.py](tests/test_database.py)
- [tests/test_submit.py](tests/test_submit.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The Submission Interface is the primary entry point for users to submit samples to Cuckoo Sandbox for automated malware analysis. This component provides a user-friendly web interface for uploading files, submitting URLs, or specifying hashes for analysis, along with configuring analysis options. This documentation covers the architecture and workflow of the Submission Interface, from initial sample upload through analysis configuration to task creation and monitoring.

For information about viewing analysis results after submission, see [Analysis Reports](#5.2).

## Architecture Overview

The Submission Interface consists of both frontend and backend components that work together to handle the submission process.

```mermaid
graph TD
    subgraph "Frontend Components"
        UI["Web Interface"]
        DnD["DnD Upload Module"]
        FT["File Tree Visualizer"]
        CF["Configuration Form"]
        TT["Task Table"]
    end

    subgraph "Backend Components"
        API["Submission API"]
        SM["Submit Manager"]
        DB["Database"]
        FS["File Storage"]
    end

    UI --> DnD
    UI --> FT
    UI --> CF
    UI --> TT
    
    DnD -- "File Upload" --> API
    FT -- "File Selection" --> CF
    CF -- "Analysis Options" --> API
    
    API -- "presubmit" --> SM
    API -- "get_files" --> SM
    API -- "submit" --> SM
    
    SM -- "Store Sample" --> FS
    SM -- "Create Task" --> DB
    
    TT -- "Monitor Tasks" --> DB
```

**Frontend Components**:
- **Web Interface**: HTML/CSS/JS interface for user interaction
- **DnD Upload Module**: Handles drag-and-drop file submissions
- **File Tree Visualizer**: Displays uploaded files hierarchically
- **Configuration Form**: Allows customization of analysis parameters
- **Task Table**: Displays status of submitted tasks

**Backend Components**:
- **Submission API**: RESTful endpoints handling frontend requests
- **Submit Manager**: Core class managing the submission process
- **Database**: Stores task information and status
- **File Storage**: Stores submitted samples temporarily

Sources: [cuckoo/web/src/scripts/submission/submission.js:77-680](), [cuckoo/core/submit.py:22-367](), [cuckoo/web/controllers/submission/api.py:1-112]()

## Submission Workflow

The overall submission process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant UI as Web Interface
    participant API as Submission API
    participant SM as Submit Manager
    participant DB as Database
    
    User->>UI: Upload Files/URLs
    UI->>API: POST /submit/api/presubmit
    API->>SM: pre(submit_type, data)
    SM->>SM: Process files/URLs
    SM->>DB: add_submit(path, type, data)
    DB-->>SM: submit_id
    SM-->>API: submit_id
    API-->>UI: Redirect to configuration page
    
    UI->>API: POST /submit/api/filetree
    API->>SM: get_files(submit_id)
    SM-->>API: files, options
    API-->>UI: Display file tree & default options
    
    User->>UI: Configure analysis options
    UI->>API: POST /submit/api/submit
    API->>SM: submit(submit_id, config)
    SM->>DB: add_path/add_url (creates task)
    DB-->>SM: task_id
    SM-->>API: task_id
    API-->>UI: Display task status
    
    User->>UI: View task progress
```

Sources: [cuckoo/web/src/scripts/submission/submission.js:599-633](), [cuckoo/core/submit.py:121-368](), [cuckoo/web/controllers/submission/api.py:48-111]()

## File Submission

### Upload Interface

The submission process begins with the file upload interface. Cuckoo provides a drag-and-drop interface for file uploads as well as a text input for URLs or file hashes.

```mermaid
graph TD
    subgraph "Upload Methods"
        DnD["Drag & Drop Files"]
        URL["Submit URL/Hash"]
    end
    
    subgraph "File Processing"
        Pre["Presubmission Processing"]
        Unpack["File Unpacking (sflock)"]
        Temp["Temporary Storage"]
    end
    
    DnD --> Pre
    URL --> Pre
    Pre --> Unpack
    Unpack --> Temp
    Temp --> |"submit_id"| Redirect["Redirect to Configuration Page"]
```

The drag-and-drop upload functionality is implemented through the `DnDUpload` module, which handles:
- Multiple file uploads
- Progress tracking
- Error handling
- CSRF token management

The uploaded files are sent to the `/submit/api/presubmit` endpoint, which processes the files and creates a submission entry in the database.

Sources: [cuckoo/web/src/scripts/submission/components/DnDUpload.js:162-505](), [cuckoo/web/controllers/submission/api.py:49-78]()

### URL and Hash Submission

In addition to file uploads, the Submission Interface accepts:
- URLs for direct analysis
- File hashes (for retrieval from VirusTotal if configured)

These submissions are processed through the same API endpoint but are handled differently by the `SubmitManager.pre()` method.

Sources: [cuckoo/core/submit.py:28-58](), [cuckoo/core/submit.py:121-156]()

## Configuration Interface

After files or URLs are submitted, the user is presented with a configuration interface to customize the analysis parameters.

### File Selection and Inspection

The configuration page displays a file tree showing the uploaded files. If archives were uploaded, they are automatically unpacked and their contents displayed hierarchically.

Key features of the file tree:
- Hierarchical display of files and directories
- Selection of specific files for analysis
- File details (size, type, etc.)
- Per-file configuration options

Sources: [cuckoo/web/src/scripts/submission/components/FileTree.js:25-604](), [cuckoo/web/src/scripts/submission/submission.js:88-105]()

### Analysis Options

The configuration interface allows users to set various analysis parameters:

| Option Category | Description | Parameters |
|-----------------|-------------|------------|
| Network Routing | How the sample interacts with external networks | None, Drop, Internet, InetSim, TOR, VPN |
| Package | Analysis package to use | Based on file type (exe, dll, doc, pdf, etc.) |
| Priority | Task priority | Low, Medium, High |
| Timeout | Analysis duration | Short (60s), Medium (120s), Long (300s), Custom |
| Machine | Analysis VM to use | Available configured VMs |
| Options | Behavioral options | Enable Injection, Process Memory Dump, Full Memory Dump, Enforce Timeout, etc. |

Each file in the file tree can have individual configuration settings, or global settings can be applied to all selected files.

Sources: [cuckoo/web/src/scripts/submission/submission.js:435-546](), [cuckoo/web/src/scripts/submission/components/InterfaceControllers.js:1-18050]()

## Task Creation and Submission

When the user configures the analysis options and clicks the "Analyze" button, the frontend collects all the configuration data and sends it to the `/submit/api/submit` endpoint.

The submission process:

```mermaid
graph TD
    subgraph "Frontend"
        CFG["Configuration Data Collection"]
        Valid["Validation"]
        Submit["Submit Button Click"]
    end
    
    subgraph "Backend"
        API["API Endpoint /submit/api/submit"]
        SM["SubmitManager.submit()"]
        AddP["Database.add_path()"]
        AddU["Database.add_url()"]
    end
    
    CFG --> Valid
    Valid --> Submit
    Submit --> API
    API --> SM
    SM --> |"For files"| AddP
    SM --> |"For URLs"| AddU
    AddP --> |"Creates task"| TaskDB[("Task Database")]
    AddU --> |"Creates task"| TaskDB
```

The `SubmitManager.submit()` method:
1. Processes the configuration data
2. Creates a task for each selected file/URL
3. Applies the specified analysis options
4. Creates entries in the database

Sources: [cuckoo/web/src/scripts/submission/submission.js:599-633](), [cuckoo/core/submit.py:207-368](), [cuckoo/web/controllers/submission/api.py:102-111]()

### Option Translation

The web interface options are translated to the format expected by the Cuckoo backend using the `translate_options_from()` and `translate_options_to()` methods in the `SubmitManager` class.

For example, web interface options like:
- `enable-injection`: Controls behavioral analysis injection
- `process-memory-dump`: Controls memory dumping
- `remote-control`: Enables Guacamole UI for VM interaction

Are translated to backend options like:
- `free`: Disables code injection when set to "yes"
- `procmemdump`: Controls process memory dumping
- `remotecontrol`: Enables remote control

Sources: [cuckoo/core/submit.py:60-118]()

## Task Monitoring

After submission, the user is redirected to a task monitoring page displaying the status of their submitted tasks.

```mermaid
graph TD
    subgraph "Task States"
        P["Pending"]
        R["Running"]
        C["Completed"]
        F["Failed"]
        Rep["Reported"]
    end
    
    subgraph "Task Table Interface"
        TT["SubmissionTaskTable"]
        API["Task Status API"]
        Update["Periodic Updates"]
    end
    
    P --> R
    R --> C
    R --> F
    C --> Rep
    
    TT --> API
    API --> Update
    Update --> TT
```

The task table shows:
- Task ID
- Target name
- Analysis package
- Current status
- Submission time

The status is periodically updated using the `SubmissionTaskTable` component, which polls the server for status updates.

Sources: [cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js:1-3248](), [cuckoo/web/src/scripts/submission/submission.js:666-680](), [cuckoo/web/templates/submission/postsubmit.html:1-14]()

## API Reference

The Submission Interface interacts with several key API endpoints:

| Endpoint | Method | Description | Parameters |
|----------|--------|-------------|------------|
| `/submit/api/presubmit` | POST | Initial submission of files/URLs | `files[]` (for files) or `data` and `type` (for URLs/hashes) |
| `/submit/api/filetree` | POST | Get file tree information | `submit_id` |
| `/submit/api/submit` | POST | Final submission with config | `submit_id`, `global` config, `file_selection` |

Sources: [cuckoo/web/controllers/submission/api.py:49-111]()

## Default Configuration

The system provides sensible defaults for analysis options, which are defined in the `defaults()` function in `submission/api.py` and the `default_analysis_options` object in `submission.js`.

These defaults include:
- Default analysis timeout
- Machine selection
- Network routing settings
- Analysis options (injection, memory dumps, etc.)

Sources: [cuckoo/web/controllers/submission/api.py:17-46](), [cuckoo/web/src/scripts/submission/submission.js:7-24]()

By leveraging the Submission Interface, users can easily submit samples for analysis with customized configurations, allowing for flexible and powerful malware analysis.

---

# Page: Analysis Reports

# Analysis Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/web/src/handlebars/control-simple-select.hbs](cuckoo/web/src/handlebars/control-simple-select.hbs)
- [cuckoo/web/src/handlebars/control-toggle-list.hbs](cuckoo/web/src/handlebars/control-toggle-list.hbs)
- [cuckoo/web/src/handlebars/control-top-select.hbs](cuckoo/web/src/handlebars/control-top-select.hbs)
- [cuckoo/web/src/handlebars/dashboard-table.hbs](cuckoo/web/src/handlebars/dashboard-table.hbs)
- [cuckoo/web/src/handlebars/submission-file-detail.hbs](cuckoo/web/src/handlebars/submission-file-detail.hbs)
- [cuckoo/web/src/handlebars/submission-selection-list.hbs](cuckoo/web/src/handlebars/submission-selection-list.hbs)
- [cuckoo/web/src/handlebars/submission-task-table-body.hbs](cuckoo/web/src/handlebars/submission-task-table-body.hbs)
- [cuckoo/web/src/scripts/app.js](cuckoo/web/src/scripts/app.js)
- [cuckoo/web/src/scripts/loader.js](cuckoo/web/src/scripts/loader.js)
- [cuckoo/web/src/scripts/process_tree.js](cuckoo/web/src/scripts/process_tree.js)
- [cuckoo/web/src/scripts/sticky.js](cuckoo/web/src/scripts/sticky.js)
- [cuckoo/web/src/scripts/submission/components/Analysis.js](cuckoo/web/src/scripts/submission/components/Analysis.js)
- [cuckoo/web/src/scripts/submission/components/DnDUpload.js](cuckoo/web/src/scripts/submission/components/DnDUpload.js)
- [cuckoo/web/src/scripts/submission/components/FileTree.js](cuckoo/web/src/scripts/submission/components/FileTree.js)
- [cuckoo/web/src/scripts/submission/components/InterfaceControllers.js](cuckoo/web/src/scripts/submission/components/InterfaceControllers.js)
- [cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js](cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js)
- [cuckoo/web/src/scripts/submission/submission.js](cuckoo/web/src/scripts/submission/submission.js)
- [cuckoo/web/src/scss/components/_cuckoo-filetree.scss](cuckoo/web/src/scss/components/_cuckoo-filetree.scss)
- [cuckoo/web/src/scss/components/_dashboard.scss](cuckoo/web/src/scss/components/_dashboard.scss)
- [cuckoo/web/src/scss/components/_flex-form.scss](cuckoo/web/src/scss/components/_flex-form.scss)
- [cuckoo/web/src/scss/components/_flex-grid.scss](cuckoo/web/src/scss/components/_flex-grid.scss)
- [cuckoo/web/src/scss/components/_loading.scss](cuckoo/web/src/scss/components/_loading.scss)
- [cuckoo/web/src/scss/components/_process-tree.scss](cuckoo/web/src/scss/components/_process-tree.scss)
- [cuckoo/web/src/scss/components/_recent-analysis.scss](cuckoo/web/src/scss/components/_recent-analysis.scss)
- [cuckoo/web/src/scss/components/_table.scss](cuckoo/web/src/scss/components/_table.scss)
- [cuckoo/web/src/scss/main.scss](cuckoo/web/src/scss/main.scss)
- [cuckoo/web/static/css/main.css](cuckoo/web/static/css/main.css)
- [cuckoo/web/static/js/cuckoo/app.js](cuckoo/web/static/js/cuckoo/app.js)
- [cuckoo/web/static/js/cuckoo/loader.js](cuckoo/web/static/js/cuckoo/loader.js)
- [cuckoo/web/static/js/cuckoo/process_tree.js](cuckoo/web/static/js/cuckoo/process_tree.js)
- [cuckoo/web/static/js/cuckoo/sticky.js](cuckoo/web/static/js/cuckoo/sticky.js)
- [cuckoo/web/static/js/cuckoo/submission.js](cuckoo/web/static/js/cuckoo/submission.js)
- [cuckoo/web/static/js/handlebars-templates.js](cuckoo/web/static/js/handlebars-templates.js)
- [cuckoo/web/templates/analysis/index.html](cuckoo/web/templates/analysis/index.html)
- [cuckoo/web/templates/analysis/pages/behavior/_processes.html](cuckoo/web/templates/analysis/pages/behavior/_processes.html)
- [cuckoo/web/templates/analysis/pages/behavior/_search_results.html](cuckoo/web/templates/analysis/pages/behavior/_search_results.html)
- [cuckoo/web/templates/analysis/pages/behavior/index.html](cuckoo/web/templates/analysis/pages/behavior/index.html)
- [cuckoo/web/templates/analysis/pages/behavior/partials/_process.html](cuckoo/web/templates/analysis/pages/behavior/partials/_process.html)
- [cuckoo/web/templates/analysis/pages/behavior/partials/_tree.html](cuckoo/web/templates/analysis/pages/behavior/partials/_tree.html)
- [cuckoo/web/templates/analysis/pending.html](cuckoo/web/templates/analysis/pending.html)
- [cuckoo/web/templates/components/loader.html](cuckoo/web/templates/components/loader.html)
- [cuckoo/web/templates/dashboard/index.html](cuckoo/web/templates/dashboard/index.html)
- [cuckoo/web/templates/submission/postsubmit.html](cuckoo/web/templates/submission/postsubmit.html)

</details>



The Analysis Reports component of Cuckoo Sandbox provides a comprehensive web-based interface for viewing and interacting with the results of malware sample analysis. This page details how analysis reports are structured, displayed, and navigated in the web interface. For information about how reports are generated from the processing pipeline, see [Processing and Reporting System](#4).

## Analysis Reports in the System Architecture

Analysis reports represent the final stage in Cuckoo's workflow, where processed results are presented to the user through the web interface. Reports integrate data from multiple processing modules to provide a complete picture of the analyzed sample's behavior.

```mermaid
graph TD
    subgraph "Analysis Flow"
        Sample["Submitted Sample"]
        VM["VM Analysis"]
        Raw["Raw Results"]
        Processing["Processing Modules"]
        Reports["Report Modules"]
        WebInterface["Web Interface Reports"]
    end

    Sample --> VM
    VM --> Raw
    Raw --> Processing
    Processing --> Reports
    Reports --> WebInterface

    subgraph "Report Components"
        WebInterface --> Summary["Summary View"]
        WebInterface --> Behavior["Behavior Analysis"]
        WebInterface --> Network["Network Analysis"]
        WebInterface --> Files["Static Analysis"]
        WebInterface --> Screenshots["Screenshots"]
        WebInterface --> Memory["Memory Analysis"]
    end
```

Sources: [cuckoo/web/templates/analysis/pages/behavior/index.html]()

## Report Navigation Interface

The analysis report interface uses a navigation sidebar to allow users to move between different views of the analysis data. Each view focuses on a specific aspect of the analysis results.

```mermaid
graph TD
    subgraph "Analysis Report Interface"
        Nav["Navigation Sidebar"]
        Content["Content Area"]
    end

    Nav --> Summary["Summary"]
    Nav --> Static["Static Analysis"]
    Nav --> Behavior["Behavior Analysis"]
    Nav --> Network["Network Analysis"]
    Nav --> Memory["Memory Analysis"]
    Nav --> Screenshots["Screenshots & Dropped Files"]
    
    subgraph "Content Area Components"
        Content --> ActiveView["Active View Content"]
        ActiveView --> Tables["Data Tables"]
        ActiveView --> TreeViews["Hierarchical Tree Views"]
        ActiveView --> Visualizations["Data Visualizations"]
        ActiveView --> InteractiveElements["Interactive Controls"]
    end
```

Sources: [cuckoo/web/templates/analysis/pages/behavior/index.html](), [cuckoo/web/src/scss/components/_analysis-sidebar.scss]()

## Behavior Analysis View

The Behavior Analysis view is one of the core components of the analysis reports. It displays process execution data and API calls captured during the analysis.

```mermaid
graph TD
    BehaviorView["Behavior Analysis View"]
    BehaviorView --> ProcessTree["Process Tree Component<br>(ProcessBehaviorView class)"]
    BehaviorView --> ProcessDetail["Process Detail View"]
    
    ProcessTree --> TreeComponent["Tree Class<br>(Handles expansion/collapse)"]
    ProcessTree --> ProcessNodes["Process Nodes<br>(PID, Name, Hierarchy)"]
    
    ProcessDetail --> SearchBox["Search Functionality"]
    ProcessDetail --> FilterTags["Category Filters<br>(registry, file, network, etc.)"]
    ProcessDetail --> APITable["API Call Table"]
    ProcessDetail --> Pagination["PaginationBar Class<br>(Handles large datasets)"]
    
    SearchBox --> QueryProcessor["Search Query Processor"]
    FilterTags --> FilteredResults["Filtered API Calls"]
    
    APITable --> APIEntries["API Call Entries<br>(Function, Arguments, Return Values)"]
```

The process tree view uses the `ProcessBehaviorView` class to manage the display and interaction with the process hierarchy. Each process can be selected to view its detailed behavior in the right panel.

Key features of the behavior view include:
- Hierarchical process tree showing parent-child relationships
- Detailed API call listings with arguments and return values
- Category-based filtering (registry, file, network, etc.)
- Search functionality across all process behaviors
- Pagination for handling large volumes of API calls

Sources: [cuckoo/web/src/scripts/process_tree.js](), [cuckoo/web/templates/analysis/pages/behavior/index.html]()

## File Analysis View

The File Analysis view displays information about files involved in the analysis, including the original sample and any dropped or created files.

```mermaid
graph TD
    FileView["File Analysis View"]
    FileView --> FileTree["File Tree Component<br>(FileTree class)"]
    FileView --> FileDetail["File Detail Panel"]
    
    FileTree --> FileNodes["File Nodes<br>(Name, Type, Size)"]
    FileTree --> DirectoryNodes["Directory Nodes"]
    
    FileDetail --> StaticInfo["Static File Information"]
    FileDetail --> FileProperties["File Properties<br>(Hash, Size, Type)"]
    FileDetail --> FileViewer["File Content Viewer<br>(when applicable)"]
    
    StaticInfo --> PEInfo["PE Information<br>(for executables)"]
    StaticInfo --> Strings["Extracted Strings"]
    StaticInfo --> Signatures["Matched Signatures"]
```

The file tree is implemented using the `FileTree` class, which handles the hierarchical display of files and directories. The file detail panel shows comprehensive information about the selected file.

Sources: [cuckoo/web/src/scripts/submission/components/FileTree.js](), [cuckoo/web/src/scss/components/_cuckoo-filetree.scss]()

## Network Analysis View

The Network Analysis view presents information about network traffic generated during sample execution.

```mermaid
graph TD
    NetworkView["Network Analysis View"]
    NetworkView --> NetworkTabs["Network Analysis Tabs"]
    
    NetworkTabs --> DNSView["DNS Requests/Responses"]
    NetworkTabs --> HTTPView["HTTP Transactions"]
    NetworkTabs --> TCPView["TCP Connections"]
    NetworkTabs --> UDPView["UDP Traffic"]
    NetworkTabs --> ICMPView["ICMP Traffic"]
    NetworkTabs --> PCAP["PCAP Download"]
    
    HTTPView --> RequestHeaders["Request Headers"]
    HTTPView --> ResponseHeaders["Response Headers"]
    HTTPView --> RequestBody["Request Body"]
    HTTPView --> ResponseBody["Response Body"]
    
    DNSView --> DNSQueries["DNS Queries"]
    DNSView --> DNSResponses["DNS Responses"]
    
    TCPView --> ConnectionsList["Connections List"]
    TCPView --> ConnectionDetails["Connection Details"]
```

The network view implements a tabbed interface to organize different types of network traffic for easy navigation and analysis.

Sources: [cuckoo/web/src/scss/components/_network-display.scss](), [cuckoo/web/src/scss/components/_tcp.scss]()

## Data Presentation Components

The analysis reports use several common UI components to present data consistently across different views:

### Tables

Tables are used extensively throughout the reports to display structured data such as API calls, network connections, and file information. The primary table component is the `cuckoo-table` class, which provides consistent styling and interactive features.

```
| API Call              | Arguments                    | Return Value | Category   | Timestamp   |
|-----------------------|------------------------------|--------------|------------|-------------|
| NtOpenFile            | FileName: C:\config.sys     | 0x00000000   | file       | 14:32:01.123|
| RegCreateKeyEx        | HKLM\Software\Example       | 0x00000000   | registry   | 14:32:01.456|
| InternetOpenUrl       | http://example.com          | 0x00A7B3C2   | network    | 14:32:02.789|
```

Table features include:
- Sortable columns
- Pagination for large datasets
- Filtering capabilities
- Row highlighting for important events

Sources: [cuckoo/web/src/scss/components/_table.scss]()

### Tree Views

Tree views are used to display hierarchical data such as processes and files. They provide collapsible/expandable nodes for navigating complex structures.

Key tree view implementations include:
- `Tree` class for process hierarchies
- `FileTree` class for file system hierarchies

Sources: [cuckoo/web/src/scripts/process_tree.js](), [cuckoo/web/src/scripts/submission/components/FileTree.js]()

### Interactive Features

The reports include various interactive features to enhance usability:

1. **Search functionality**: Allows searching across behavior data, files, or network traffic
2. **Filtering controls**: Enable filtering data by category or type
3. **Expandable panels**: Provide detailed views of selected items
4. **Pagination**: Handles large datasets with page-based navigation

Sources: [cuckoo/web/src/scripts/process_tree.js]()

## Report Integration with Task Management

Analysis reports are integrated with the task management system to provide context and continuity from submission through analysis completion.

```mermaid
graph TD
    SubmitForm["Submission Form"]
    TaskTable["SubmissionTaskTable<br>(Tracks analysis progress)"]
    TaskDB[(Task Database)]
    ReportView["Analysis Report View"]
    
    SubmitForm --> TaskDB
    TaskDB --> TaskTable
    TaskTable -- "Task Complete" --> ReportView
    ReportView --> TaskDB
    
    subgraph "Task Status Flow"
        Pending["Pending"]
        Running["Running"]
        Completed["Completed"]
        Failed["Failed"]
        
        Pending --> Running
        Running --> Completed
        Running --> Failed
    end
```

The submission process creates tasks that are tracked through completion. When a task is completed, its corresponding report becomes available through the web interface.

Sources: [cuckoo/web/templates/submission/postsubmit.html](), [cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js]()

## Technical Implementation

The Analysis Reports are implemented through a combination of backend Python code and frontend HTML/CSS/JavaScript:

### Frontend Components

1. **HTML Templates**: Define the structure of the report views
2. **CSS Styles**: Provide visual styling for report components
3. **JavaScript Controllers**: Handle user interaction and dynamic content loading

Key JavaScript classes for report functionality include:
- `ProcessBehaviorView`: Manages the behavior analysis view
- `Tree`: Handles the process tree display and interaction
- `PaginationBar`: Provides pagination for API calls and other large datasets
- `FileTree`: Manages file tree display and interaction

Sources: [cuckoo/web/src/scripts/process_tree.js](), [cuckoo/web/static/js/cuckoo/process_tree.js](), [cuckoo/web/src/scripts/submission/components/FileTree.js]()

### View Layout System

The layout of the report views is based on a flexible grid system that adapts to different screen sizes and content requirements.

```mermaid
graph TD
    FlexGrid["flex-grid Layout System"]
    FlexGrid --> Header["flex-grid__header"]
    FlexGrid --> Body["flex-grid__body"]
    FlexGrid --> Footer["flex-grid__footer"]
    
    Body --> Columns["flex-grid__column"]
    Body --> Panels["Analysis Panels"]
    
    Panels --> PanelHeader["Panel Headers"]
    Panels --> PanelBody["Panel Content"]
    Panels --> PanelControls["Interactive Controls"]
```

This layout system provides a consistent structure across the different report views while allowing for content-specific customizations.

Sources: [cuckoo/web/src/scss/components/_flex-grid.scss]()

## Loading and Updating Report Data

Analysis report data is loaded dynamically through AJAX requests to the backend API. This allows for efficient loading of specific sections of the report without requiring a full page reload.

```mermaid
sequenceDiagram
    participant User
    participant WebUI as Web Interface
    participant API as Cuckoo API
    participant DB as Database
    
    User->>WebUI: Select Process in Tree
    WebUI->>API: Request Process Details
    API->>DB: Query Process Data
    DB->>API: Return Process Data
    API->>WebUI: Return Formatted Results
    WebUI->>User: Update Process Detail View
    
    User->>WebUI: Apply Filter
    WebUI->>API: Request Filtered Data
    API->>DB: Query with Filter
    DB->>API: Return Filtered Results
    API->>WebUI: Return Formatted Results
    WebUI->>User: Update Display with Filtered Data
```

This approach enables interactive exploration of potentially large datasets by loading only the data needed for the current view.

Sources: [cuckoo/web/static/js/cuckoo/process_tree.js]()

## Conclusion

The Analysis Reports system in Cuckoo Sandbox provides a comprehensive and interactive interface for examining the results of malware analysis. Through a combination of structured views, interactive components, and efficient data loading, it enables analysts to effectively explore and understand the behavior of analyzed samples.

The modular design of the reports system allows for focused examination of different aspects of the analysis (behavior, network, files, etc.) while maintaining a consistent interface and navigation experience. The integration with the task management system provides continuity from submission through analysis completion.

---

# Page: Remote Control Feature

# Remote Control Feature

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [cuckoo/auxiliary/mitm.py](cuckoo/auxiliary/mitm.py)
- [cuckoo/auxiliary/replay.py](cuckoo/auxiliary/replay.py)
- [cuckoo/private/cwd/conf/auxiliary.conf](cuckoo/private/cwd/conf/auxiliary.conf)
- [cuckoo/private/cwd/conf/virtualbox.conf](cuckoo/private/cwd/conf/virtualbox.conf)
- [cuckoo/web/analysis/urls.py](cuckoo/web/analysis/urls.py)
- [cuckoo/web/controllers/analysis/control/__init__.py](cuckoo/web/controllers/analysis/control/__init__.py)
- [cuckoo/web/controllers/analysis/control/api.py](cuckoo/web/controllers/analysis/control/api.py)
- [cuckoo/web/controllers/analysis/control/routes.py](cuckoo/web/controllers/analysis/control/routes.py)
- [cuckoo/web/src/scripts/rdp/GuacWrap.js](cuckoo/web/src/scripts/rdp/GuacWrap.js)
- [cuckoo/web/src/scripts/rdp/Hookable.js](cuckoo/web/src/scripts/rdp/Hookable.js)
- [cuckoo/web/src/scripts/rdp/RDPDialog.js](cuckoo/web/src/scripts/rdp/RDPDialog.js)
- [cuckoo/web/src/scripts/rdp/RDPSnapshotService.js](cuckoo/web/src/scripts/rdp/RDPSnapshotService.js)
- [cuckoo/web/src/scripts/rdp/RDPToolbar.js](cuckoo/web/src/scripts/rdp/RDPToolbar.js)
- [cuckoo/web/src/scripts/rdp/RDPToolbarButton.js](cuckoo/web/src/scripts/rdp/RDPToolbarButton.js)
- [cuckoo/web/src/scripts/rdp/client.js](cuckoo/web/src/scripts/rdp/client.js)
- [cuckoo/web/src/scss/components/_rdp.scss](cuckoo/web/src/scss/components/_rdp.scss)
- [cuckoo/web/static/js/cuckoo/rdp.js](cuckoo/web/static/js/cuckoo/rdp.js)
- [cuckoo/web/templates/rdp/dialogs/rdp-dialog.html](cuckoo/web/templates/rdp/dialogs/rdp-dialog.html)
- [cuckoo/web/templates/rdp/index.html](cuckoo/web/templates/rdp/index.html)
- [cuckoo/web/templates/rdp/partials/rdp-header.html](cuckoo/web/templates/rdp/partials/rdp-header.html)
- [cuckoo/web/templates/rdp/partials/rdp-toolbar.html](cuckoo/web/templates/rdp/partials/rdp-toolbar.html)
- [cuckoo/web/templates/rdp/partials/rdp-viewport.html](cuckoo/web/templates/rdp/partials/rdp-viewport.html)
- [tests/test_web.py](tests/test_web.py)

</details>



The Remote Control Feature in Cuckoo Sandbox provides a way to interact directly with virtual machines during malware analysis. This feature allows analysts to observe malware behavior in real-time, manually trigger specific actions, and capture screenshots of significant states during the analysis process.

## Overview

The Remote Control Feature uses Apache Guacamole, a clientless remote desktop gateway, to provide browser-based access to virtual machines. This integration allows analysts to interact with VMs running malware samples without additional software, helping to investigate malware that requires user interaction or exhibits complex behaviors.

```mermaid
graph TD
    subgraph "Browser"
        User["User"]
        WebInterface["Web Interface"]
    end
    
    subgraph "Cuckoo Web Server"
        ControlRoutes["AnalysisControlRoutes"]
        ControlAPI["ControlApi"]
        TunnelEndpoint["tunnel()"]
        ScreenshotEndpoint["store_screenshots()"]
    end
    
    subgraph "JavaScript Client"
        RDPClient["RDPClient"]
        GuacWrap["GuacamoleWrapper"]
        RDPToolbar["RDPToolbar"]
        RDPSnapshotService["RDPSnapshotService"]
        RDPDialog["RDPDialog"]
    end
    
    subgraph "External Components"
        GuacamoleServer["Guacamole Server (guacd)"]
        MongoDB["MongoDB Report Storage"]
    end
    
    subgraph "Analysis Environment"
        VM["Virtual Machine"]
    end
    
    User --> WebInterface
    WebInterface --> ControlRoutes
    ControlRoutes --> ControlAPI
    ControlAPI --> TunnelEndpoint
    TunnelEndpoint --> GuacamoleServer
    GuacamoleServer --> VM
    
    WebInterface --> RDPClient
    RDPClient --> GuacWrap
    RDPClient --> RDPToolbar
    RDPClient --> RDPSnapshotService
    RDPClient --> RDPDialog
    
    GuacWrap --> TunnelEndpoint
    RDPSnapshotService --> ScreenshotEndpoint
    ScreenshotEndpoint --> MongoDB
```

Sources: 
- [cuckoo/web/controllers/analysis/control/api.py:1-216]()
- [cuckoo/web/src/scripts/rdp/client.js:1-185]()
- [cuckoo/web/controllers/analysis/control/routes.py:1-37]()

## Configuration

### Enabling Remote Control

To use the Remote Control Feature, you need to enable it in the Cuckoo configuration:

1. In `cuckoo.conf`, enable the remote control section:
```ini
[remotecontrol]
enabled = yes
guacd_host = 127.0.0.1  # Host running the Guacamole server
guacd_port = 4822        # Default Guacamole server port
```

2. Configure your VM manager to support remote connections. For VirtualBox, add to `virtualbox.conf`:
```ini
[virtualbox]
controlports = 5000-5100  # Port range for VRDP connections
```

3. When submitting a task, select the "remote-control" option or add `remotecontrol=yes` to the task options.

Sources:
- [cuckoo/web/controllers/analysis/control/api.py:37-47]()
- [cuckoo/private/cwd/conf/virtualbox.conf:20-22]()

## Key Components

### Server-Side Components

1. **AnalysisControlRoutes**: Handles web requests and renders the remote control interface.
   - Checks if remote control is enabled for both Cuckoo and the specific task
   - Routes the user to the appropriate view based on task status

2. **ControlApi**: Provides API endpoints for the tunnel connection and screenshot management.
   - `tunnel()`: Establishes and manages connections to the Guacamole server
   - `store_screenshots()`: Processes and stores screenshots taken during the session

### Client-Side Components

1. **RDPClient**: Main JavaScript controller for the remote control interface.
   - Initializes other components
   - Manages interface state and user interactions

2. **GuacamoleWrapper**: Wraps the Guacamole client library.
   - Handles connection to the VM via the Guacamole server
   - Manages mouse and keyboard input

3. **RDPToolbar**: Provides UI controls for interacting with the VM.
   - Fullscreen toggle
   - Screenshot capture
   - Control mode toggle (for keyboard/mouse input)

4. **RDPSnapshotService**: Manages screenshots during the session.
   - Captures display state as PNG images
   - Stores screenshots temporarily in the browser
   - Submits selected screenshots for inclusion in the analysis report

5. **RDPDialog**: Handles dialog interfaces for the user.
   - End-of-session screenshot selection
   - Completion notification
   - Error displays

```mermaid
classDiagram
    class ControlApi {
        +tunnel(request, task_id)
        +store_screenshots(request, task_id, body)
        +get_report(task_id)
        -_do_connect(task)
        -_do_read(cache_key)
        -_do_write(request, cache_key)
    }
    
    class RDPClient {
        +service
        +snapshots
        +toolbar
        +dialog
        +errorDialog
        +connectingDialog
        +connect()
        +commonBindings()
    }
    
    class GuacamoleWrapper {
        +display
        +client
        +_mouse
        +_keyboard
        +connect()
        +mouse(enable)
        +keyboard(enable)
        +getCanvas()
        +checkReady(id, poll, pollUntilStatus)
    }
    
    class RDPToolbar {
        +buttons
        +disable()
        +enable()
    }
    
    class RDPSnapshotService {
        +client
        +snapshots
        +bar
        +count
        +locked
        +create(image)
        +remove(id)
        +total()
        +lock(isLocked)
        +capture(canvas)
    }
    
    RDPClient --> GuacamoleWrapper
    RDPClient --> RDPToolbar
    RDPClient --> RDPSnapshotService
    RDPClient --> RDPDialog
```

Sources:
- [cuckoo/web/src/scripts/rdp/GuacWrap.js:1-212]()
- [cuckoo/web/src/scripts/rdp/RDPToolbar.js:1-94]()
- [cuckoo/web/src/scripts/rdp/RDPSnapshotService.js:1-214]()
- [cuckoo/web/src/scripts/rdp/RDPDialog.js:1-175]()

## Connection Flow

The connection process between the user and the virtual machine follows these steps:

```mermaid
sequenceDiagram
    participant User as User
    participant WebUI as Web UI
    participant ControlAPI as ControlApi
    participant Guacd as Guacamole Server
    participant VM as Virtual Machine

    User->>WebUI: Access /analysis/{task_id}/control/
    WebUI->>ControlAPI: GET /tunnel/?connect
    ControlAPI->>ControlAPI: Check task & remote control status
    Note over ControlAPI: Validates task has "remotecontrol" option
    Note over ControlAPI: Checks task status is "running"
    
    ControlAPI->>Guacd: Create GuacamoleClient
    ControlAPI->>Guacd: Handshake with protocol, hostname, port
    Guacd->>VM: Connect using RDP/VNC
    Guacd-->>ControlAPI: Connection established
    
    ControlAPI->>ControlAPI: Generate UUID as cache_key
    ControlAPI->>ControlAPI: Store guac connection in sockets dict
    ControlAPI-->>WebUI: Return cache_key
    
    loop Remote Control Session
        alt Control Mode Active
            User->>WebUI: Mouse/Keyboard input
            WebUI->>ControlAPI: POST /tunnel/?write:{cache_key}
            ControlAPI->>ControlAPI: Get guac connection from sockets
            ControlAPI->>Guacd: Forward input
            Guacd->>VM: Apply input
        end
        
        WebUI->>ControlAPI: GET /tunnel/?read:{cache_key}:0
        ControlAPI->>ControlAPI: Get guac connection from sockets
        ControlAPI->>Guacd: Request display updates
        Guacd->>VM: Capture display
        VM-->>Guacd: Return display data
        Guacd-->>ControlAPI: Return display data
        ControlAPI-->>WebUI: Stream display updates
    end
```

Sources:
- [cuckoo/web/controllers/analysis/control/api.py:36-75]()
- [cuckoo/web/controllers/analysis/control/api.py:131-168]()
- [cuckoo/web/controllers/analysis/control/api.py:170-198]()
- [cuckoo/web/controllers/analysis/control/api.py:200-215]()

## User Interface

The remote control interface consists of several components:

1. **VM Display Area**: Shows the VM screen and accepts user input when control mode is active.

2. **Control Toolbar**:
   - **Fullscreen Button (F)**: Toggles fullscreen mode
   - **Screenshot Button (S)**: Takes a screenshot of the current VM state
   - **Control Button (C)**: Toggles input control mode

3. **Screenshot Gallery**: Displays thumbnails of screenshots taken during the session.

4. **Task Information**: Shows details about the current task and VM configuration.

| Keyboard Shortcut | Action |
|-------------------|--------|
| F | Toggle fullscreen mode |
| S | Take a screenshot |
| C | Toggle control mode |

Sources:
- [cuckoo/web/templates/rdp/index.html:1-17]()
- [cuckoo/web/templates/rdp/partials/rdp-toolbar.html:1-24]()
- [cuckoo/web/templates/rdp/partials/rdp-header.html:1-48]()
- [cuckoo/web/templates/rdp/partials/rdp-viewport.html:1-3]()

## Screenshot Management

The Remote Control Feature allows analysts to capture and manage screenshots during a session:

1. **Capturing Screenshots**: 
   - Click the camera button in the toolbar
   - Press the 'S' key (when not in control mode)
   - Screenshots are captured from the canvas element and stored in the browser

2. **Managing Screenshots**:
   - Screenshots appear in the gallery at the top of the interface
   - Individual screenshots can be removed by clicking the "×" button

3. **Saving Screenshots**:
   - At the end of the session, a dialog appears to select screenshots for the report
   - Selected screenshots are sent to the server via the `store_screenshots` API endpoint
   - Screenshots are stored in the task's directory and referenced in the MongoDB report

```mermaid
flowchart TD
    A["Take Screenshot"] --> B["Capture Canvas as PNG"]
    B --> C["Store in Browser Memory"]
    C --> D["Display in Screenshot Gallery"]
    D --> E["Session Ends"]
    E --> F["Display Screenshot Selection Dialog"]
    F --> G["User Selects Screenshots"]
    G --> H["Send to store_screenshots API"]
    H --> I["Save to Task Directory"]
    I --> J["Update MongoDB Report"]
```

Sources:
- [cuckoo/web/controllers/analysis/control/api.py:83-129]()
- [cuckoo/web/src/scripts/rdp/RDPSnapshotService.js:42-113]()
- [cuckoo/web/src/scripts/rdp/RDPSnapshotService.js:118-211]()

## Implementation Details

### Tunnel Communication

The connection between the browser and VM is established through an HTTP tunnel:

1. The browser connects to `/analysis/{task_id}/control/tunnel/?connect`
2. The server returns a unique cache key (UUID)
3. The browser uses this key for all subsequent read/write operations:
   - `/analysis/{task_id}/control/tunnel/?read:{key}:0` for receiving display updates
   - `/analysis/{task_id}/control/tunnel/?write:{key}` for sending input

The server maintains a dictionary of active connections and uses threading locks to manage concurrent access.

### Screenshot Processing

Screenshots are processed as follows:

1. The browser captures the current canvas state using `toDataURL()`
2. The image is encoded as a base64 PNG data URL
3. When submitted to the server, the images are:
   - Decoded from base64
   - Validated as PNG files
   - Saved to the task's shot directory
   - Added to the MongoDB report under the "shots" field

Sources:
- [cuckoo/web/controllers/analysis/control/api.py:93-115]()
- [cuckoo/web/src/scripts/rdp/RDPSnapshotService.js:189-209]()

## Troubleshooting

Common issues with the Remote Control Feature:

1. **Feature Not Available**:
   - Check if remote control is enabled in `cuckoo.conf`
   - Verify that the task was submitted with the `remotecontrol=yes` option
   - Ensure the task is in the "running" state

2. **Connection Failures**:
   - Verify that the Guacamole server (guacd) is running
   - Check VM configuration for proper remote desktop settings
   - Review Cuckoo logs for any error messages

3. **Control Not Working**:
   - Ensure the control button (C) is toggled on
   - Check browser console for JavaScript errors
   - Verify that the VM supports the remote desktop protocol specified

Sources:
- [cuckoo/web/controllers/analysis/control/routes.py:14-36]()
- [cuckoo/web/controllers/analysis/control/api.py:152-160]()
- [tests/test_web.py:58-262]()

## Security Considerations

When using the Remote Control Feature, be aware of these security implications:

1. **Direct VM Access**: The feature provides direct access to the VM, which could potentially allow escape from the analysis environment if exploited.

2. **Network Exposure**: The Guacamole server should be properly secured and not exposed to untrusted networks.

3. **Screenshot Content**: Screenshots may contain sensitive information that will be stored in the analysis reports.

## Conclusion

The Remote Control Feature enhances Cuckoo Sandbox by providing direct interaction with analysis VMs. This capability is particularly valuable for analyzing malware that requires user interaction or has complex behaviors that are difficult to trigger automatically.

By leveraging Apache Guacamole, Cuckoo delivers a seamless remote desktop experience directly in the browser, allowing analysts to observe and interact with malware in real-time while capturing important visual evidence for reports.

Sources:
- [cuckoo/web/src/scripts/rdp/client.js:9-147]()
- [cuckoo/web/controllers/analysis/control/api.py:1-216]()

---

# Page: Network Analysis Interface

# Network Analysis Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/web/src/handlebars/control-simple-select.hbs](cuckoo/web/src/handlebars/control-simple-select.hbs)
- [cuckoo/web/src/handlebars/control-toggle-list.hbs](cuckoo/web/src/handlebars/control-toggle-list.hbs)
- [cuckoo/web/src/handlebars/control-top-select.hbs](cuckoo/web/src/handlebars/control-top-select.hbs)
- [cuckoo/web/src/handlebars/dashboard-table.hbs](cuckoo/web/src/handlebars/dashboard-table.hbs)
- [cuckoo/web/src/handlebars/submission-file-detail.hbs](cuckoo/web/src/handlebars/submission-file-detail.hbs)
- [cuckoo/web/src/handlebars/submission-selection-list.hbs](cuckoo/web/src/handlebars/submission-selection-list.hbs)
- [cuckoo/web/src/handlebars/submission-task-table-body.hbs](cuckoo/web/src/handlebars/submission-task-table-body.hbs)
- [cuckoo/web/src/scripts/analysis_network.js](cuckoo/web/src/scripts/analysis_network.js)
- [cuckoo/web/src/scripts/app.js](cuckoo/web/src/scripts/app.js)
- [cuckoo/web/src/scripts/submission/components/Analysis.js](cuckoo/web/src/scripts/submission/components/Analysis.js)
- [cuckoo/web/src/scripts/submission/components/DnDUpload.js](cuckoo/web/src/scripts/submission/components/DnDUpload.js)
- [cuckoo/web/src/scripts/submission/components/FileTree.js](cuckoo/web/src/scripts/submission/components/FileTree.js)
- [cuckoo/web/src/scripts/submission/components/InterfaceControllers.js](cuckoo/web/src/scripts/submission/components/InterfaceControllers.js)
- [cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js](cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js)
- [cuckoo/web/src/scripts/submission/submission.js](cuckoo/web/src/scripts/submission/submission.js)
- [cuckoo/web/src/scss/components/_cuckoo-analysis.scss](cuckoo/web/src/scss/components/_cuckoo-analysis.scss)
- [cuckoo/web/src/scss/components/_cuckoo-filetree.scss](cuckoo/web/src/scss/components/_cuckoo-filetree.scss)
- [cuckoo/web/src/scss/components/_dashboard.scss](cuckoo/web/src/scss/components/_dashboard.scss)
- [cuckoo/web/src/scss/components/_flex-form.scss](cuckoo/web/src/scss/components/_flex-form.scss)
- [cuckoo/web/src/scss/components/_flex-grid.scss](cuckoo/web/src/scss/components/_flex-grid.scss)
- [cuckoo/web/src/scss/components/_flex-tabs.scss](cuckoo/web/src/scss/components/_flex-tabs.scss)
- [cuckoo/web/src/scss/components/_network-display.scss](cuckoo/web/src/scss/components/_network-display.scss)
- [cuckoo/web/src/scss/components/_table.scss](cuckoo/web/src/scss/components/_table.scss)
- [cuckoo/web/src/scss/main.scss](cuckoo/web/src/scss/main.scss)
- [cuckoo/web/src/scss/themes/_cyborg.scss](cuckoo/web/src/scss/themes/_cyborg.scss)
- [cuckoo/web/src/scss/themes/_night.scss](cuckoo/web/src/scss/themes/_night.scss)
- [cuckoo/web/static/css/main.css](cuckoo/web/static/css/main.css)
- [cuckoo/web/static/js/cuckoo/analysis_network.js](cuckoo/web/static/js/cuckoo/analysis_network.js)
- [cuckoo/web/static/js/cuckoo/app.js](cuckoo/web/static/js/cuckoo/app.js)
- [cuckoo/web/static/js/cuckoo/submission.js](cuckoo/web/static/js/cuckoo/submission.js)
- [cuckoo/web/static/js/handlebars-templates.js](cuckoo/web/static/js/handlebars-templates.js)
- [cuckoo/web/templates/analysis/pages/network/_dns.html](cuckoo/web/templates/analysis/pages/network/_dns.html)
- [cuckoo/web/templates/analysis/pages/network/_http.html](cuckoo/web/templates/analysis/pages/network/_http.html)
- [cuckoo/web/templates/analysis/pages/network/_tcp.html](cuckoo/web/templates/analysis/pages/network/_tcp.html)
- [cuckoo/web/templates/analysis/pages/network/_udp.html](cuckoo/web/templates/analysis/pages/network/_udp.html)
- [cuckoo/web/templates/analysis/pages/network/index.html](cuckoo/web/templates/analysis/pages/network/index.html)
- [cuckoo/web/templates/analysis/pages/summary/_signatures.html](cuckoo/web/templates/analysis/pages/summary/_signatures.html)
- [cuckoo/web/templates/analysis/pending.html](cuckoo/web/templates/analysis/pending.html)
- [cuckoo/web/templates/dashboard/index.html](cuckoo/web/templates/dashboard/index.html)
- [cuckoo/web/templates/partials/http-request.html](cuckoo/web/templates/partials/http-request.html)
- [cuckoo/web/templates/submission/postsubmit.html](cuckoo/web/templates/submission/postsubmit.html)
- [tests/files/pcap/status-code.pcap](tests/files/pcap/status-code.pcap)

</details>



The Network Analysis Interface is a component of the Cuckoo Sandbox web interface that provides comprehensive visualization and analysis of network traffic captured during malware execution. This page documents how the interface is structured, its main components, and how it processes and displays different types of network data captured during analysis.

For information about remote VM control features, see [Remote Control Feature](#5.3).

## Overview

The Network Analysis Interface allows security researchers to examine various aspects of network communications made by analyzed samples, including connections to remote hosts, DNS queries, HTTP/HTTPS traffic, and TCP/UDP communications. It provides specialized views for different protocols and offers in-depth examination of traffic content.

### Position in the Cuckoo Architecture

```mermaid
graph TD
    subgraph "Cuckoo Frontend"
        WebUI["Web Interface"]
        Reports["Analysis Reports"]
        NetworkUI["Network Analysis Interface"]
    end
    
    subgraph "Processing & Analysis"
        PCAP["PCAP Processing"]
        NetworkModule["Network Processing Module"]
        Signatures["Network Signatures"]
    end
    
    subgraph "Data Capture"
        ResultServer["Result Server"]
        NetworkCapture["Network Capture (tcpdump)"]
    end
    
    WebUI --> Reports
    Reports --> NetworkUI
    NetworkUI --> PCAP
    PCAP --> NetworkModule
    NetworkModule --> Signatures
    ResultServer --> NetworkCapture
    NetworkCapture --> PCAP
```

Sources: [cuckoo/web/templates/analysis/pages/network/index.html:1-50](). [cuckoo/web/src/scripts/analysis_network.js:1-50]().

## Interface Components

The Network Analysis Interface is organized into a tabbed layout that separates different types of network protocols and data. Each protocol has its own dedicated view with specialized display components.

```mermaid
graph TD
    NetworkUI["Network Analysis Interface"]
    
    ProtocolNav["Protocol Navigation"]
    ViewContainer["View Container"]
    
    HostsView["Hosts View"]
    DNSView["DNS View"]
    TCPView["TCP View"]
    UDPView["UDP View"]
    HTTPView["HTTP(S) View"]
    ICMPView["ICMP View"]
    
    RequestDisplay["RequestDisplay Class"]
    HexView["HexView Class"]
    
    NetworkUI --> ProtocolNav
    NetworkUI --> ViewContainer
    
    ProtocolNav --> HostsView
    ProtocolNav --> DNSView
    ProtocolNav --> TCPView 
    ProtocolNav --> UDPView
    ProtocolNav --> HTTPView
    ProtocolNav --> ICMPView
    
    ViewContainer --> HostsView
    ViewContainer --> DNSView
    ViewContainer --> TCPView
    ViewContainer --> UDPView
    ViewContainer --> HTTPView
    ViewContainer --> ICMPView
    
    HTTPView --> RequestDisplay
    RequestDisplay --> HexView
    
    class HTTPView,RequestDisplay,HexView emphasis
```

Sources: [cuckoo/web/templates/analysis/pages/network/index.html:29-44](), [cuckoo/web/src/scripts/analysis_network.js:263-305]().

### Protocol Navigation

The protocol navigation component consists of a set of tabs that allow users to switch between different network protocol views. Each tab displays the count of records for that specific protocol, giving users immediate insight into the volume of traffic for each protocol type.

```html
<div class="grouped-buttons__bordered network-analysis-groups">
    <a href="network-analysis-hosts" data-total="{{ report.analysis.network.hosts|length }}">
        Hosts <span class="button-badge">{{ report.analysis.network.hosts|length }}</span>
    </a>
    <a href="network-analysis-dns" data-total="{{ report.analysis.network.dns|length }}">
        DNS <span class="button-badge">{{ report.analysis.network.dns|length }}</span>
    </a>
    <!-- Other protocol tabs... -->
</div>
```

The navigation leverages the `PageSwitcher` class, which handles tab transitions and maintains the active state of the selected protocol view.

Sources: [cuckoo/web/templates/analysis/pages/network/index.html:30-44](), [cuckoo/web/src/scripts/app.js:355-557]().

## HTTP(S) Traffic Analysis

The HTTP(S) view is one of the most feature-rich components of the Network Analysis Interface, allowing detailed examination of web requests and responses.

### RequestDisplay Component

The `RequestDisplay` class is responsible for handling the UI of HTTP request/response pairs. It manages:

1. Summary display with method, URL, and status code
2. Expandable details showing full headers and body content
3. Loading and rendering of response bodies

```mermaid
classDiagram
    class RequestDisplay {
        -el: Element
        -hex_view: HexView
        -isLoading: Boolean
        -isLoaded: Boolean
        -isOpen: Boolean
        -index: Number
        -protocol: String
        -request_headers: String
        -response_headers: String
        -request_body: String|null
        -response_body: String|null
        +constructor(el)
        +initialise()
        +toggleDetails()
        +loadDetails()
        +renderHeaders()
        +createHexView()
    }
    
    class HexView {
        -el: Element
        -raw: Object
        -container: Element
        -locked: Boolean
        -displayBody: String
        -displayOutput: String
        -displayMode: Number
        +constructor(el, raw, options)
        +initialise()
        +sync()
        +render()
        +static renderHex(str, mode)
        +static renderPlaintext(str)
        +static getPreferences()
        +static storePreferences(prefs)
    }
    
    RequestDisplay --> HexView : creates
```

Sources: [cuckoo/web/src/scripts/analysis_network.js:263-305](), [cuckoo/web/src/scripts/analysis_network.js:51-245]().

### HexView Component

The `HexView` class provides a dual-mode viewer for binary data from HTTP bodies:

1. **Hex Mode**: Displays data in hexadecimal format with configurable byte grouping (8, 16, or 32 bytes per line)
2. **Plaintext Mode**: Displays data as text when possible

This component offers several user preferences:
- Toggle between hex and plaintext views
- Toggle between request and response bodies
- Adjust byte grouping in hex mode

```javascript
static renderHex(str, mode) {
    return hexy(base64.decode(str), {
        width: mode ? parseInt(mode) : 16,
        html: false
    });
}

static renderPlaintext(str) {
    return base64.decode(str);
}
```

The component saves user preferences in browser localStorage, ensuring that preferred display settings persist across sessions.

Sources: [cuckoo/web/src/scripts/analysis_network.js:51-245]().

## Network Display Styling

The Network Analysis Interface uses specific styling defined in the `_network-display.scss` file to create a clear and intuitive user experience:

1. **Request Summaries**: Clean, card-like elements showing essential information
2. **Status Code Coloring**: Visual indicators for request success/failure
3. **Expandable Containers**: Smooth transitions when expanding request details
4. **Loading States**: Visual feedback during asynchronous data loading

```scss
.network-display {
    &__request-summary {
        display: flex;
        align-items: center;
        background-color: #F5F5F5;
        border: 1px solid #D2D2D2;
        border-radius: 4px;
        padding: 10px 15px;
        
        .status-code--success {
            background-color: #9DCB6E;
            border: 1px solid #84AD5B;
        }
    }
}
```

The interface also handles different states like empty response bodies, loading states, and error conditions with appropriate visual feedback.

Sources: [cuckoo/web/src/scss/components/_network-display.scss:1-200]().

## Data Flow in Network Analysis

The following diagram illustrates how network data flows from capture to display in the interface:

```mermaid
sequenceDiagram
    participant VM as "Virtual Machine"
    participant Capture as "Network Capture (tcpdump)"
    participant Processing as "PCAP Processing"
    participant Storage as "Analysis Results Storage"
    participant UI as "Network Analysis Interface"
    participant Components as "Display Components"
    participant User as "Analyst"
    
    VM->>Capture: Generate network traffic
    Capture->>Processing: Raw PCAP data
    Processing->>Storage: Processed network data
    User->>UI: Request network analysis view
    UI->>Storage: Request analysis data
    Storage->>UI: Return network data
    UI->>Components: Initialize display components
    Components->>User: Display network traffic
    User->>Components: Interact (expand/collapse)
    User->>Components: Toggle view modes
    Components->>Storage: Save preferences
```

Sources: [cuckoo/web/src/scripts/analysis_network.js:276-350]().

## PCAP Download

For more advanced analysis, the Network Analysis Interface provides a direct download link to the raw PCAP file captured during the analysis. This allows analysts to use external tools like Wireshark for more specialized network traffic analysis.

```html
{% if report.analysis.network.pcap_id %}
<div class="header-right valign-bottom">
    <a href="{% url "analysis.views.file" "pcap" report.analysis.network.pcap_id %}" 
       title="Download pcap file"><i class="fa fa-download"></i> Download pcap</a>
</div>
{% endif %}
```

Sources: [cuckoo/web/templates/analysis/pages/network/index.html:11-17]().

## Integration with Submission Process

After submitting a sample for analysis, the analysis results page includes the Network Analysis Interface as one of the main tabs. This integration allows for seamless workflow from sample submission to network behavior analysis.

The network analysis data is automatically populated from the analysis results and presented through the interface once processing is complete.

Sources: [cuckoo/web/templates/submission/postsubmit.html:1-30]().

## User Preferences Management

The interface persists user display preferences using browser localStorage:

```javascript
static getPreferences() {
    var prefs = window.localStorage.getItem('hex-view');
    if(prefs) {
        return JSON.parse(prefs);
    } else {
        // send defaults
        return {
            displayMode: 16,
            displayOutput: 'hex',
            displayBody: 'response'
        }
    }
}

static storePreferences(prefs) {
    prefs = $.extend({
        displayMode: 16,
        displayOutput: 'hex',
        displayBody: 'response'
    }, prefs);
    window.localStorage.setItem('hex-view', JSON.stringify(prefs));
}
```

This allows analysts to maintain consistent viewing preferences across sessions, enhancing productivity when examining multiple samples.

Sources: [cuckoo/web/src/scripts/analysis_network.js:208-242]().

## Conclusion

The Network Analysis Interface is a crucial component of Cuckoo Sandbox that provides detailed visibility into the network behavior of analyzed malware. Through its protocol-specific views and advanced visualization components like HexView, it enables security researchers to identify communication patterns, command and control servers, data exfiltration attempts, and other network-based malicious activities.

The modular design with specialized components for different protocols and data types allows for a comprehensive yet intuitive analysis experience that scales from simple inspection to detailed forensic investigation.

---

# Page: Process Behavior Viewer

# Process Behavior Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/web/src/handlebars/control-simple-select.hbs](cuckoo/web/src/handlebars/control-simple-select.hbs)
- [cuckoo/web/src/handlebars/control-toggle-list.hbs](cuckoo/web/src/handlebars/control-toggle-list.hbs)
- [cuckoo/web/src/handlebars/control-top-select.hbs](cuckoo/web/src/handlebars/control-top-select.hbs)
- [cuckoo/web/src/handlebars/dashboard-table.hbs](cuckoo/web/src/handlebars/dashboard-table.hbs)
- [cuckoo/web/src/handlebars/submission-file-detail.hbs](cuckoo/web/src/handlebars/submission-file-detail.hbs)
- [cuckoo/web/src/handlebars/submission-selection-list.hbs](cuckoo/web/src/handlebars/submission-selection-list.hbs)
- [cuckoo/web/src/handlebars/submission-task-table-body.hbs](cuckoo/web/src/handlebars/submission-task-table-body.hbs)
- [cuckoo/web/src/scripts/app.js](cuckoo/web/src/scripts/app.js)
- [cuckoo/web/src/scripts/loader.js](cuckoo/web/src/scripts/loader.js)
- [cuckoo/web/src/scripts/process_tree.js](cuckoo/web/src/scripts/process_tree.js)
- [cuckoo/web/src/scripts/sticky.js](cuckoo/web/src/scripts/sticky.js)
- [cuckoo/web/src/scripts/submission/components/Analysis.js](cuckoo/web/src/scripts/submission/components/Analysis.js)
- [cuckoo/web/src/scripts/submission/components/DnDUpload.js](cuckoo/web/src/scripts/submission/components/DnDUpload.js)
- [cuckoo/web/src/scripts/submission/components/FileTree.js](cuckoo/web/src/scripts/submission/components/FileTree.js)
- [cuckoo/web/src/scripts/submission/components/InterfaceControllers.js](cuckoo/web/src/scripts/submission/components/InterfaceControllers.js)
- [cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js](cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js)
- [cuckoo/web/src/scripts/submission/submission.js](cuckoo/web/src/scripts/submission/submission.js)
- [cuckoo/web/src/scss/components/_cuckoo-filetree.scss](cuckoo/web/src/scss/components/_cuckoo-filetree.scss)
- [cuckoo/web/src/scss/components/_dashboard.scss](cuckoo/web/src/scss/components/_dashboard.scss)
- [cuckoo/web/src/scss/components/_flex-form.scss](cuckoo/web/src/scss/components/_flex-form.scss)
- [cuckoo/web/src/scss/components/_flex-grid.scss](cuckoo/web/src/scss/components/_flex-grid.scss)
- [cuckoo/web/src/scss/components/_loading.scss](cuckoo/web/src/scss/components/_loading.scss)
- [cuckoo/web/src/scss/components/_process-tree.scss](cuckoo/web/src/scss/components/_process-tree.scss)
- [cuckoo/web/src/scss/components/_recent-analysis.scss](cuckoo/web/src/scss/components/_recent-analysis.scss)
- [cuckoo/web/src/scss/components/_table.scss](cuckoo/web/src/scss/components/_table.scss)
- [cuckoo/web/src/scss/main.scss](cuckoo/web/src/scss/main.scss)
- [cuckoo/web/static/css/main.css](cuckoo/web/static/css/main.css)
- [cuckoo/web/static/js/cuckoo/app.js](cuckoo/web/static/js/cuckoo/app.js)
- [cuckoo/web/static/js/cuckoo/loader.js](cuckoo/web/static/js/cuckoo/loader.js)
- [cuckoo/web/static/js/cuckoo/process_tree.js](cuckoo/web/static/js/cuckoo/process_tree.js)
- [cuckoo/web/static/js/cuckoo/sticky.js](cuckoo/web/static/js/cuckoo/sticky.js)
- [cuckoo/web/static/js/cuckoo/submission.js](cuckoo/web/static/js/cuckoo/submission.js)
- [cuckoo/web/static/js/handlebars-templates.js](cuckoo/web/static/js/handlebars-templates.js)
- [cuckoo/web/templates/analysis/index.html](cuckoo/web/templates/analysis/index.html)
- [cuckoo/web/templates/analysis/pages/behavior/_processes.html](cuckoo/web/templates/analysis/pages/behavior/_processes.html)
- [cuckoo/web/templates/analysis/pages/behavior/_search_results.html](cuckoo/web/templates/analysis/pages/behavior/_search_results.html)
- [cuckoo/web/templates/analysis/pages/behavior/index.html](cuckoo/web/templates/analysis/pages/behavior/index.html)
- [cuckoo/web/templates/analysis/pages/behavior/partials/_process.html](cuckoo/web/templates/analysis/pages/behavior/partials/_process.html)
- [cuckoo/web/templates/analysis/pages/behavior/partials/_tree.html](cuckoo/web/templates/analysis/pages/behavior/partials/_tree.html)
- [cuckoo/web/templates/analysis/pending.html](cuckoo/web/templates/analysis/pending.html)
- [cuckoo/web/templates/components/loader.html](cuckoo/web/templates/components/loader.html)
- [cuckoo/web/templates/dashboard/index.html](cuckoo/web/templates/dashboard/index.html)
- [cuckoo/web/templates/submission/postsubmit.html](cuckoo/web/templates/submission/postsubmit.html)

</details>



The Process Behavior Viewer is a critical component of Cuckoo Sandbox's web interface that provides detailed visualization and analysis of process execution data captured during malware analysis. This interface allows analysts to explore the process hierarchy, examine process activities, filter behaviors by category, and search for specific API calls or actions across all monitored processes.

For information about general analysis reports, see [Analysis Reports](#5.2), and for network analysis specifically, see [Network Analysis Interface](#5.4).

## UI Overview

The Process Behavior Viewer is organized as a master-detail interface consisting of three main components:

```mermaid
graph TB
    subgraph "Process Behavior Viewer"
        Search["Search Bar"]
        subgraph "Master Panel"
            PTree["Process Tree View"]
        end
        subgraph "Detail Panel"
            PHeader["Process Header <br> (PID, Name, PPID)"]
            PTags["Filtering Tags <br> (registry, file, etc.)"]
            PPagination["Pagination Controls"]
            PBehavior["Behavior Table"]
        end
    end

    Search --> PBehavior
    PTree --> PHeader
    PTree --> PBehavior
    PTags --> PBehavior
    PPagination --> PBehavior
```

Sources: 
- [cuckoo/web/templates/analysis/pages/behavior/index.html:14-89]()
- [cuckoo/web/src/scss/components/_process-tree.scss:1-115]()

## Process Tree 

The process tree displays the hierarchical relationship between processes executed during the analysis. Each process entry includes:

- Process name
- Process ID (PID)
- Parent process information (for child processes)

The tree is interactive, allowing users to:
- Expand/collapse process hierarchies
- Select a process to view its detailed behavior
- View process relationships at a glance

```mermaid
classDiagram
    class Tree {
        +el: DOMElement
        +index: Number
        +setup()
        +toggleBranch(toggle)
        +toggleAll(open=true)
    }
    
    class ProcessBehaviorView {
        +_tree: Tree
        +_table: Object
        +_bar: PaginationBar
        +_tags: DOMElement
        +_loader: Loader
        +_search: DOMElement
        +currentPage: Number
        +currentPid: Number
        +isLoadingSearch: Boolean
        +initialise()
        +loadChunk(pid, filter)
        +search(query)
        +populate(el)
        +renderTable(response, search)
        +renderBar(pid, page)
    }
    
    ProcessBehaviorView --> Tree
    ProcessBehaviorView --> PaginationBar
```

Sources:
- [cuckoo/web/src/scripts/process_tree.js:47-102]()
- [cuckoo/web/src/scripts/process_tree.js:221-250]()
- [cuckoo/web/templates/analysis/pages/behavior/partials/_process.html:1-10]()

## Process Detail View

When a process is selected from the tree, its detailed information and behavior are displayed in the detail panel, including:

1. **Process Metadata**: Basic information like process name, PID, and parent PID
2. **Behavior Categories**: Tabs to filter specific behavior types
3. **Behavior Table**: Tabular display of process actions with timestamps and parameters

### Behavior Categories

The Process Behavior Viewer allows filtering process activity by predefined categories:

| Category | Description | Example Activities |
|----------|-------------|-------------------|
| default | All process behavior | All recorded API calls |
| registry | Registry operations | Registry reads, writes, deletes |
| file | File system operations | File creation, modification, deletion |
| network | Network activities | Socket creation, connections, data transfer |
| synchronization | Process synchronization | Mutex creation, semaphores |
| service | Service interactions | Service creation, modification, starting |

Sources:
- [cuckoo/web/templates/analysis/pages/behavior/index.html:48-58]()
- [cuckoo/web/templates/analysis/pages/behavior/index.html:66-70]()

### Pagination Controls

The behavior table implements pagination to handle large volumes of process activity data:

```mermaid
classDiagram
    class PaginationBar {
        +config: Object
        +$: DOMElement
        +render()
        +bind(pages)
        +goto(n)
        +destroy()
    }
```

Sources:
- [cuckoo/web/src/scripts/process_tree.js:106-215]()
- [cuckoo/web/templates/analysis/pages/behavior/index.html:63]()

## Data Loading Architecture

The Process Behavior Viewer uses an AJAX-based architecture to load process data on demand:

```mermaid
sequenceDiagram
    participant User
    participant ProcessTree as "Process Tree"
    participant BehaviorView as "Process Behavior View"
    participant Server as "Backend API"
    participant Table as "Behavior Table"

    User->>ProcessTree: Click process
    ProcessTree->>BehaviorView: loadChunk(pid)
    BehaviorView->>Server: GET /analysis/chunk/{task_id}/{pid}/{page}/
    activate Server
    Server-->>BehaviorView: Process behavior data
    deactivate Server
    BehaviorView->>BehaviorView: renderTable(response)
    BehaviorView->>Table: Update with process behavior
    
    User->>BehaviorView: Click category filter
    BehaviorView->>Server: GET /analysis/filtered/{task_id}/{pid}/{filter}/
    activate Server
    Server-->>BehaviorView: Filtered behavior data
    deactivate Server
    BehaviorView->>Table: Update with filtered data
```

Sources:
- [cuckoo/web/src/scripts/process_tree.js:367-391]()
- [cuckoo/web/src/scripts/process_tree.js:331-344]()

## Search Functionality

The Process Behavior Viewer includes a search feature that allows users to search across all processes for specific behavior patterns:

### Search Implementation

```mermaid
flowchart TD
    A["User Enters Search Query"] --> B["search() method called"]
    B --> C{"Query Valid?"}
    C -->|Yes| D["Set isLoadingSearch = true"]
    C -->|No| E["End"]
    D --> F["POST /analysis/search/{task_id}/"]
    F --> G["Backend processes search"]
    G --> H["Results returned to client"]
    H --> I["renderTable(response, true)"]
    I --> J["Display results"]
    J --> K["Set isLoadingSearch = false"]
```

When a search is executed, the Process Behavior Viewer:
1. Collects the search query
2. Submits it to the server via AJAX
3. Displays a loading indicator
4. Renders the results in the behavior table
5. Hides the process tree panel (since results may span multiple processes)

Sources:
- [cuckoo/web/src/scripts/process_tree.js:366-406]()
- [cuckoo/web/templates/analysis/pages/behavior/index.html:15-22]()

## Table Rendering

The Process Behavior Viewer renders process behavior as interactive tables with these features:

1. **Collapsible Rows**: For grouped related actions
2. **Syntax Highlighting**: For better readability of parameters
3. **Filtering**: To focus on specific behavior types
4. **"No Results" Handling**: Graceful display when filters return no data

```mermaid
classDiagram
    class ProcessBehaviorView {
        +renderTable(response, search)
        +renderBar(pid, page)
    }
    
    class Table {
        <<HTML Component>>
        +thead: Headers
        +tbody: Data Rows
    }
    
    ProcessBehaviorView --> Table: renders
```

Sources:
- [cuckoo/web/src/scripts/process_tree.js:425-485]()
- [cuckoo/web/src/scss/components/_table.scss:7-84]()

## Technical Implementation

The Process Behavior Viewer consists of the following key JavaScript classes:

### Tree Class

Manages the process tree visualization:
- Handles tree node expansion/collapse
- Manages tree state
- Provides tree navigation functionality

### PaginationBar Class

Handles pagination for the behavior table:
- Creates page links
- Manages current page state
- Handles navigation between pages

### ProcessBehaviorView Class

The main controller class that coordinates all components:
- Initializes the tree and pagination components
- Handles data loading from the server
- Manages search and filtering functionality
- Renders process behavior tables

Sources:
- [cuckoo/web/src/scripts/process_tree.js:47-102]()
- [cuckoo/web/src/scripts/process_tree.js:106-215]()
- [cuckoo/web/src/scripts/process_tree.js:221-520]()

## Integration with Analysis System

The Process Behavior Viewer integrates with the overall Cuckoo analysis system:

```mermaid
graph TD
    subgraph "Analysis System"
        Analysis["Analysis Process"]
        Results["Analysis Results"]
        ProcessLog["Process Behavior Logs"]
    end
    
    subgraph "Web Interface"
        Reports["Analysis Reports Page"]
        BehaviorPage["Behavior Analysis Page"]
        ProcessViewer["Process Behavior Viewer"]
    end
    
    Analysis --> ProcessLog
    ProcessLog --> Results
    Results --> Reports
    Reports --> BehaviorPage
    BehaviorPage --> ProcessViewer
    
    ProcessViewer -->|"Fetch API: /analysis/chunk"| Results
    ProcessViewer -->|"Fetch API: /analysis/filtered"| Results
    ProcessViewer -->|"Fetch API: /analysis/search"| Results
```

The Process Behavior Viewer retrieves data through three main API endpoints:
1. `/analysis/chunk/{task_id}/{pid}/{page}/` - For basic process behavior data
2. `/analysis/filtered/{task_id}/{pid}/{filter}/` - For filtered categories
3. `/analysis/search/{task_id}/` - For searching across all processes

Sources:
- [cuckoo/web/src/scripts/process_tree.js:367-391]()
- [cuckoo/web/src/scripts/process_tree.js:331-344]()
- [cuckoo/web/src/scripts/process_tree.js:366-406]()

## Responsive Design

The Process Behavior Viewer implements responsive design elements to provide optimal user experience:

1. **Collapsible Panels**: Both the process tree and detail panels can be collapsed to maximize screen space
2. **Flexible Layout**: Adapts to different screen sizes
3. **Loading Indicators**: Shows loading state during data fetching

Sources:
- [cuckoo/web/src/scss/components/_process-tree.scss:1-115]()
- [cuckoo/web/templates/analysis/pages/behavior/index.html:14-34]()

## Summary

The Process Behavior Viewer is a sophisticated component of Cuckoo Sandbox's web interface that provides detailed visibility into process execution behavior during malware analysis. Its hierarchical process tree view, detailed behavior tables, filtering capabilities, and search functionality enable analysts to efficiently navigate and understand complex process behaviors captured during sample execution.

---

# Page: Distributed Cuckoo

# Distributed Cuckoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/apps/apps.py](cuckoo/apps/apps.py)
- [cuckoo/common/config.py](cuckoo/common/config.py)
- [cuckoo/compat/config.py](cuckoo/compat/config.py)
- [cuckoo/core/init.py](cuckoo/core/init.py)
- [cuckoo/core/startup.py](cuckoo/core/startup.py)
- [cuckoo/distributed/src/.nvmrc](cuckoo/distributed/src/.nvmrc)
- [cuckoo/distributed/src/README.md](cuckoo/distributed/src/README.md)
- [cuckoo/distributed/src/gulpfile.js](cuckoo/distributed/src/gulpfile.js)
- [cuckoo/distributed/src/package.json](cuckoo/distributed/src/package.json)
- [cuckoo/distributed/src/scripts/config.babel](cuckoo/distributed/src/scripts/config.babel)
- [cuckoo/distributed/src/scripts/lib/DraggableZ.babel](cuckoo/distributed/src/scripts/lib/DraggableZ.babel)
- [cuckoo/distributed/src/scripts/lib/SVGLoader.babel](cuckoo/distributed/src/scripts/lib/SVGLoader.babel)
- [cuckoo/distributed/src/scripts/lib/StatsApi.babel](cuckoo/distributed/src/scripts/lib/StatsApi.babel)
- [cuckoo/distributed/src/scripts/lib/WidgetLoader.babel](cuckoo/distributed/src/scripts/lib/WidgetLoader.babel)
- [cuckoo/distributed/src/scripts/main.babel](cuckoo/distributed/src/scripts/main.babel)
- [cuckoo/distributed/src/scripts/sample-data/example-reply.json](cuckoo/distributed/src/scripts/sample-data/example-reply.json)
- [cuckoo/distributed/src/scripts/widgets/activeProcesses.babel](cuckoo/distributed/src/scripts/widgets/activeProcesses.babel)
- [cuckoo/distributed/src/scripts/widgets/cpu.babel](cuckoo/distributed/src/scripts/widgets/cpu.babel)
- [cuckoo/distributed/src/scripts/widgets/disk.babel](cuckoo/distributed/src/scripts/widgets/disk.babel)
- [cuckoo/distributed/src/scripts/widgets/index.babel](cuckoo/distributed/src/scripts/widgets/index.babel)
- [cuckoo/distributed/src/scripts/widgets/memory.babel](cuckoo/distributed/src/scripts/widgets/memory.babel)
- [cuckoo/distributed/src/scripts/widgets/queue.babel](cuckoo/distributed/src/scripts/widgets/queue.babel)
- [cuckoo/distributed/src/scripts/widgets/runningVM.babel](cuckoo/distributed/src/scripts/widgets/runningVM.babel)
- [cuckoo/distributed/src/scripts/widgets/tasks.babel](cuckoo/distributed/src/scripts/widgets/tasks.babel)
- [cuckoo/distributed/src/scss/lib/_ext.scss](cuckoo/distributed/src/scss/lib/_ext.scss)
- [cuckoo/distributed/src/scss/lib/_header.scss](cuckoo/distributed/src/scss/lib/_header.scss)
- [cuckoo/distributed/src/scss/lib/_loader.scss](cuckoo/distributed/src/scss/lib/_loader.scss)
- [cuckoo/distributed/src/scss/lib/_widget.scss](cuckoo/distributed/src/scss/lib/_widget.scss)
- [cuckoo/distributed/src/scss/main.scss](cuckoo/distributed/src/scss/main.scss)
- [cuckoo/distributed/static/css/main.css](cuckoo/distributed/static/css/main.css)
- [cuckoo/distributed/static/js/lib.js](cuckoo/distributed/static/js/lib.js)
- [cuckoo/distributed/static/js/main.js](cuckoo/distributed/static/js/main.js)
- [cuckoo/distributed/templates/index.html](cuckoo/distributed/templates/index.html)
- [cuckoo/distributed/templates/partials/widget-loader.html](cuckoo/distributed/templates/partials/widget-loader.html)
- [cuckoo/distributed/templates/partials/widget-toolbar.html](cuckoo/distributed/templates/partials/widget-toolbar.html)
- [cuckoo/distributed/templates/widgets/active-processes.html](cuckoo/distributed/templates/widgets/active-processes.html)
- [cuckoo/distributed/templates/widgets/amount-prio-queued.html](cuckoo/distributed/templates/widgets/amount-prio-queued.html)
- [cuckoo/distributed/templates/widgets/memory-usage.html](cuckoo/distributed/templates/widgets/memory-usage.html)
- [cuckoo/distributed/templates/widgets/tasks.html](cuckoo/distributed/templates/widgets/tasks.html)
- [cuckoo/main.py](cuckoo/main.py)
- [cuckoo/private/cwd/conf/cuckoo.conf](cuckoo/private/cwd/conf/cuckoo.conf)
- [cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py](cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py)
- [docs/book/conf.py](docs/book/conf.py)
- [setup.py](setup.py)
- [tests/files/conf/20c2_plain/cuckoo.conf](tests/files/conf/20c2_plain/cuckoo.conf)
- [tests/test_apps.py](tests/test_apps.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_startup.py](tests/test_startup.py)

</details>



Distributed Cuckoo is a scalable architecture for Cuckoo Sandbox that enables distributing malware analysis tasks across multiple Cuckoo nodes. This system is designed to handle large-scale analysis requirements by efficiently distributing work and providing centralized management of the analysis workflow.

For information about the core Cuckoo system, see [Core System](#2). For details on the REST API that Distributed Cuckoo interacts with, see [API Server](#5).

## System Overview

Distributed Cuckoo addresses the challenge of scaling malware analysis by implementing a client-server architecture. A central distributed server manages the distribution of tasks to multiple Cuckoo nodes, each running their own complete Cuckoo instance. The system provides a unified interface for submitting samples, monitoring analysis progress, and retrieving results across the entire deployment.

### Key Features

- Distribution of analysis tasks across multiple Cuckoo nodes
- Centralized task submission and management
- Load balancing of analysis tasks
- Real-time monitoring and statistics
- Graphical dashboard for system monitoring
- REST API for programmatic interaction

## Architecture

The Distributed Cuckoo architecture follows a hub and spoke model, with a central server coordinating multiple nodes.

```mermaid
flowchart TB
    subgraph "Distributed Cuckoo System"
        Server["Distributed Server"]
        Dashboard["Distributed Dashboard"]
        API["REST API"]
        
        Server --- Dashboard
        Server --- API
    end
    
    subgraph "Cuckoo Node 1"
        API1["REST API"]
        Instance1["Cuckoo Instance"]
    end
    
    subgraph "Cuckoo Node 2"
        API2["REST API"]
        Instance2["Cuckoo Instance"]
    end
    
    subgraph "Cuckoo Node N"
        API3["REST API"]
        Instance3["Cuckoo Instance"]
    end
    
    Client["Client"]
    
    Client --> API
    Server --> API1
    Server --> API2
    Server --> API3
    
    API1 --> Instance1
    API2 --> Instance2
    API3 --> Instance3
```

Sources: [cuckoo/main.py:753-805](), [cuckoo/distributed/static/js/main.js:1-244]()

## Components

### Distributed Server

The Distributed Server is the central component that manages the distribution of analysis tasks. It maintains a queue of pending tasks and distributes them to available Cuckoo nodes based on their current workload and capabilities.

```mermaid
sequenceDiagram
    participant Client
    participant DistServer as "Distributed Server"
    participant Node as "Cuckoo Node"
    
    Client->>DistServer: Submit Sample
    DistServer->>DistServer: Queue Task
    DistServer->>Node: Check Availability
    Node-->>DistServer: Report Status
    DistServer->>Node: Submit Task
    Node->>Node: Process Task
    Node-->>DistServer: Report Results
    DistServer-->>Client: Return Results
```

Sources: [cuckoo/main.py:756-794]()

### Distributed Dashboard

The Distributed Dashboard provides a real-time view of the entire distributed system, including:

- Node status and availability
- Task queue and processing statistics
- System resource utilization across all nodes
- Historical performance data

The dashboard is built on a custom framework called DraggableZ, which enables creating interactive, draggable widgets for monitoring different aspects of the system.

Sources: [cuckoo/distributed/static/js/main.js:1-244](), [cuckoo/distributed/src/scripts/main.babel:1-151](), [cuckoo/distributed/templates/index.html:1-40]()

### Database Schema

Distributed Cuckoo uses a separate database schema to manage its operations. The database schema includes tables for tracking tasks, nodes, and system statistics.

```mermaid
erDiagram
    TASK {
        int id
        string category
        string target
        string package
        string custom
        string node_id
        datetime created_on
        string status
    }
    
    NODE {
        string name
        string url
        int enabled
        datetime last_check
        string status
    }
    
    TASK_NODE {
        int task_id
        string node_id
        string status
        datetime submitted_on
        datetime completed_on
    }
    
    TASK ||--o{ TASK_NODE : assigned
    NODE ||--o{ TASK_NODE : processes
```

Sources: [cuckoo/main.py:796-819]()

## Installation and Setup

### Prerequisites

Distributed Cuckoo requires:

- PostgreSQL database
- Multiple Cuckoo installations (one for the server, one for each node)
- Network connectivity between server and nodes

### Server Installation

To install the Distributed Cuckoo server component, you need to:

1. Install the Cuckoo package with the "distributed" extra:

```
pip install -U cuckoo[distributed]
```

2. Initialize the Distributed Cuckoo database:

```
cuckoo distributed migrate
```

3. Run the Distributed Cuckoo server:

```
cuckoo distributed server
```

Sources: [setup.py:233-235](), [cuckoo/main.py:796-819]()

### Node Configuration

Each Cuckoo node must:

1. Have the Cuckoo API server running:

```
cuckoo api
```

2. Be accessible from the Distributed Cuckoo server

3. Be registered with the Distributed Cuckoo server via the dashboard or API

Sources: [cuckoo/main.py:492-537]()

## Usage

### Running the Server

The Distributed Cuckoo server can be run using the following command:

```
cuckoo distributed server [--host HOST] [--port PORT]
```

By default, it binds to `localhost:9003`.

For production deployments, you can generate uWSGI or nginx configurations:

```
cuckoo distributed server --uwsgi
cuckoo distributed server --nginx
```

Sources: [cuckoo/main.py:756-794]()

### Running a Distributed Instance

To run a Distributed Cuckoo instance that processes tasks for a specific node:

```
cuckoo distributed instance <name>
```

This command continuously fetches tasks from the Distributed server for the node with the specified name and processes them.

Sources: [cuckoo/main.py:796-804]()

### Database Migration

To create or update the Distributed Cuckoo database schema:

```
cuckoo distributed migrate
```

This runs Alembic migrations to initialize or update the database schema.

Sources: [cuckoo/main.py:806-819]()

## Dashboard

The Distributed Cuckoo dashboard provides real-time monitoring of the distributed system. It features a responsive, widget-based interface that allows users to track various metrics.

### Dashboard Components

```mermaid
graph TD
    Dashboard["Distributed Dashboard"]
    TasksWidget["Tasks Widget"]
    NodesWidget["Nodes Widget"]
    CPUWidget["CPU Usage Widget"]
    MemoryWidget["Memory Usage Widget"]
    DiskWidget["Disk Usage Widget"]
    
    Dashboard --> TasksWidget
    Dashboard --> NodesWidget
    Dashboard --> CPUWidget
    Dashboard --> MemoryWidget
    Dashboard --> DiskWidget
    
    StatsAPI["Stats API"] --> TasksWidget
    StatsAPI --> NodesWidget
    StatsAPI --> CPUWidget
    StatsAPI --> MemoryWidget
    StatsAPI --> DiskWidget
```

Sources: [cuckoo/distributed/src/scripts/widgets/tasks.babel:1-8](), [cuckoo/distributed/src/scripts/widgets/memory.babel:1-2](), [cuckoo/distributed/src/scripts/widgets/cpu.babel:1]()

### Widget System

The dashboard uses a custom framework called DraggableZ that provides:

- Draggable and resizable widgets
- Real-time data updates
- Customizable layouts
- Time-based filtering
- Synchronized widget views

Each widget can operate independently or in sync with others, providing flexibility in monitoring the system.

Sources: [cuckoo/distributed/src/scripts/lib/DraggableZ.babel:1-79](), [cuckoo/distributed/src/scss/lib/_widget.scss:1-207]()

### Stats API

The dashboard interacts with a Stats API that provides data for the various widgets. The API supports:

- Task statistics (completed, failed, pending)
- Node status
- System resources (CPU, memory, disk usage)
- Historical data with different time periods (hour, day, week)

Sources: [cuckoo/distributed/src/scripts/lib/StatsApi.babel:1-36]()

## Implementation Details

### Main Components

Here's a code-level view of the main Distributed Cuckoo components:

```mermaid
classDiagram
    class DistributedServer {
        +run(host, port, debug)
        -init_db()
        -route_tasks()
        -handle_nodes()
    }
    
    class DistributedInstance {
        +run(name)
        -fetch_tasks()
        -process_task()
        -report_results()
    }
    
    class DistributedMigration {
        +run()
        -upgrade_schema()
    }
    
    class DraggableZ {
        +widgets[]
        +initialise()
        +widget(name, options)
        +draw()
        +toggleSync()
    }
    
    class StatsAPI {
        +fetch()
        +date(date)
        +period(period)
        +time(time)
        +node(node)
    }
    
    DistributedServer -- StatsAPI
    DraggableZ -- StatsAPI
```

Sources: [cuckoo/main.py:753-819](), [cuckoo/distributed/src/scripts/lib/DraggableZ.babel:20-450](), [cuckoo/distributed/src/scripts/lib/StatsApi.babel:11-21]()

### Database Access

Distributed Cuckoo uses Alembic for database migrations and SQLAlchemy for database access. The database schema is defined in migration files and includes tables for tasks, nodes, and their relationships.

```mermaid
graph LR
    App["Distributed App"] --> SQLAlchemy["SQLAlchemy ORM"]
    SQLAlchemy --> Database[(PostgreSQL)]
    Alembic["Alembic Migrations"] --> Database
```

Sources: [cuckoo/main.py:806-819](), [setup.py:233-235]()

## Technical Requirements

| Component | Requirement |
|-----------|-------------|
| Python | 2.7 (same as Cuckoo) |
| Database | PostgreSQL |
| Web Server | nginx + uWSGI (recommended for production) |
| Network | All nodes must be accessible from the server |
| Dependencies | psycopg2 for PostgreSQL connectivity |

Sources: [setup.py:233-235](), [cuckoo/main.py:756-794]()

## Conclusion

Distributed Cuckoo provides a scalable solution for running large-scale malware analysis operations. By distributing tasks across multiple nodes, it enables higher throughput and better resource utilization than a single Cuckoo instance could achieve. The centralized management and monitoring capabilities make it easier to maintain and operate a large-scale deployment, while the API allows for integration with other security tools and workflows.

---

# Page: Distributed Architecture

# Distributed Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/apps/apps.py](cuckoo/apps/apps.py)
- [cuckoo/common/config.py](cuckoo/common/config.py)
- [cuckoo/compat/config.py](cuckoo/compat/config.py)
- [cuckoo/core/init.py](cuckoo/core/init.py)
- [cuckoo/core/startup.py](cuckoo/core/startup.py)
- [cuckoo/distributed/src/.nvmrc](cuckoo/distributed/src/.nvmrc)
- [cuckoo/distributed/src/README.md](cuckoo/distributed/src/README.md)
- [cuckoo/distributed/src/gulpfile.js](cuckoo/distributed/src/gulpfile.js)
- [cuckoo/distributed/src/package.json](cuckoo/distributed/src/package.json)
- [cuckoo/distributed/src/scripts/config.babel](cuckoo/distributed/src/scripts/config.babel)
- [cuckoo/distributed/src/scripts/lib/DraggableZ.babel](cuckoo/distributed/src/scripts/lib/DraggableZ.babel)
- [cuckoo/distributed/src/scripts/lib/SVGLoader.babel](cuckoo/distributed/src/scripts/lib/SVGLoader.babel)
- [cuckoo/distributed/src/scripts/lib/StatsApi.babel](cuckoo/distributed/src/scripts/lib/StatsApi.babel)
- [cuckoo/distributed/src/scripts/lib/WidgetLoader.babel](cuckoo/distributed/src/scripts/lib/WidgetLoader.babel)
- [cuckoo/distributed/src/scripts/main.babel](cuckoo/distributed/src/scripts/main.babel)
- [cuckoo/distributed/src/scripts/sample-data/example-reply.json](cuckoo/distributed/src/scripts/sample-data/example-reply.json)
- [cuckoo/distributed/src/scripts/widgets/activeProcesses.babel](cuckoo/distributed/src/scripts/widgets/activeProcesses.babel)
- [cuckoo/distributed/src/scripts/widgets/cpu.babel](cuckoo/distributed/src/scripts/widgets/cpu.babel)
- [cuckoo/distributed/src/scripts/widgets/disk.babel](cuckoo/distributed/src/scripts/widgets/disk.babel)
- [cuckoo/distributed/src/scripts/widgets/index.babel](cuckoo/distributed/src/scripts/widgets/index.babel)
- [cuckoo/distributed/src/scripts/widgets/memory.babel](cuckoo/distributed/src/scripts/widgets/memory.babel)
- [cuckoo/distributed/src/scripts/widgets/queue.babel](cuckoo/distributed/src/scripts/widgets/queue.babel)
- [cuckoo/distributed/src/scripts/widgets/runningVM.babel](cuckoo/distributed/src/scripts/widgets/runningVM.babel)
- [cuckoo/distributed/src/scripts/widgets/tasks.babel](cuckoo/distributed/src/scripts/widgets/tasks.babel)
- [cuckoo/distributed/src/scss/lib/_ext.scss](cuckoo/distributed/src/scss/lib/_ext.scss)
- [cuckoo/distributed/src/scss/lib/_header.scss](cuckoo/distributed/src/scss/lib/_header.scss)
- [cuckoo/distributed/src/scss/lib/_loader.scss](cuckoo/distributed/src/scss/lib/_loader.scss)
- [cuckoo/distributed/src/scss/lib/_widget.scss](cuckoo/distributed/src/scss/lib/_widget.scss)
- [cuckoo/distributed/src/scss/main.scss](cuckoo/distributed/src/scss/main.scss)
- [cuckoo/distributed/static/css/main.css](cuckoo/distributed/static/css/main.css)
- [cuckoo/distributed/static/js/lib.js](cuckoo/distributed/static/js/lib.js)
- [cuckoo/distributed/static/js/main.js](cuckoo/distributed/static/js/main.js)
- [cuckoo/distributed/templates/index.html](cuckoo/distributed/templates/index.html)
- [cuckoo/distributed/templates/partials/widget-loader.html](cuckoo/distributed/templates/partials/widget-loader.html)
- [cuckoo/distributed/templates/partials/widget-toolbar.html](cuckoo/distributed/templates/partials/widget-toolbar.html)
- [cuckoo/distributed/templates/widgets/active-processes.html](cuckoo/distributed/templates/widgets/active-processes.html)
- [cuckoo/distributed/templates/widgets/amount-prio-queued.html](cuckoo/distributed/templates/widgets/amount-prio-queued.html)
- [cuckoo/distributed/templates/widgets/memory-usage.html](cuckoo/distributed/templates/widgets/memory-usage.html)
- [cuckoo/distributed/templates/widgets/tasks.html](cuckoo/distributed/templates/widgets/tasks.html)
- [cuckoo/main.py](cuckoo/main.py)
- [cuckoo/private/cwd/conf/cuckoo.conf](cuckoo/private/cwd/conf/cuckoo.conf)
- [cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py](cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py)
- [docs/book/conf.py](docs/book/conf.py)
- [setup.py](setup.py)
- [tests/files/conf/20c2_plain/cuckoo.conf](tests/files/conf/20c2_plain/cuckoo.conf)
- [tests/test_apps.py](tests/test_apps.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_startup.py](tests/test_startup.py)

</details>



The Distributed Architecture in Cuckoo Sandbox enables scalable malware analysis across multiple Cuckoo instances. This architecture allows organizations to distribute analysis workloads, balance resources, and increase analysis throughput. This page explains the components, communication patterns, and setup considerations for running Cuckoo in distributed mode.

For information about interacting with the distributed dashboard UI, see [Dashboard and Monitoring](#6.2).

## Architecture Overview

The Cuckoo distributed system follows a centralized management architecture where a single Distributed Server coordinates multiple Cuckoo nodes. Each node operates independently but receives jobs from and reports results back to the central server.

```mermaid
graph TD
    subgraph "Distributed Management Layer"
        DistServer["Distributed Server"]
        DistAPI["Distributed API"]
        StatsAPI["Stats API"]
        DB[(PostgreSQL Database)]
        
        DistServer --> DistAPI
        DistServer --> StatsAPI
        DistServer <--> DB
    end
    
    subgraph "Node 1"
        Cuckoo1["Cuckoo Instance"]
        API1["REST API"]
        DB1[(SQLite/Postgres)]
        VM1["Analysis VMs"]
        
        API1 --> Cuckoo1
        Cuckoo1 --> DB1
        Cuckoo1 --> VM1
    end
    
    subgraph "Node 2"
        Cuckoo2["Cuckoo Instance"]
        API2["REST API"]
        DB2[(SQLite/Postgres)]
        VM2["Analysis VMs"]
        
        API2 --> Cuckoo2
        Cuckoo2 --> DB2
        Cuckoo2 --> VM2
    end
    
    Client["Client/User"] --> DistAPI
    
    DistServer -- "Task Distribution" --> API1
    DistServer -- "Task Distribution" --> API2
    
    API1 -- "Status & Results" --> DistServer
    API2 -- "Status & Results" --> DistServer
```

Sources: [cuckoo/main.py:750-804](), [cuckoo/apps/apps.py:193-242]()

## Core Components

### Distributed Server

The Distributed Server is the central management component that:

1. Receives and queues analysis tasks from users
2. Distributes tasks to available Cuckoo nodes
3. Collects and aggregates results from nodes
4. Provides a REST API for task submission and status retrieval
5. Tracks node status and availability
6. Stores information in a PostgreSQL database

The server can be run using the command: `cuckoo distributed server`

```mermaid
graph LR
    subgraph "Distributed Server Components"
        Server["cuckoo_distributed()"]
        API["REST API"]
        TaskQueue["Task Queue Management"]
        NodeMgmt["Node Management"]
        ResultAggr["Result Aggregation"]
        
        Server --> API
        Server --> TaskQueue
        Server --> NodeMgmt
        Server --> ResultAggr
    end
    
    API -- "Receives Tasks" --> TaskQueue
    NodeMgmt -- "Monitors" --> Nodes["Cuckoo Nodes"]
    TaskQueue -- "Distributes To" --> Nodes
    Nodes -- "Return Results" --> ResultAggr
    DB[(PostgreSQL)] <-- "Read/Write" --> Server
```

Sources: [cuckoo/main.py:756-794](), [setup.py:233-235]()

### Distributed Instance

A Distributed Instance is a standard Cuckoo installation running in a special mode that:

1. Connects to the Distributed Server
2. Receives tasks from the server
3. Processes samples through its own analysis pipeline
4. Reports results back to the server

Instances are launched using: `cuckoo distributed instance <name>`

Each instance is identified by a unique name that helps the server track and manage multiple nodes.

Sources: [cuckoo/main.py:796-804](), [cuckoo/apps/apps.py:216-242]()

### Database

The distributed architecture uses PostgreSQL as its database backend (as opposed to SQLite used by default in standalone Cuckoo):

* The central server stores task queue, node status, and result metadata in PostgreSQL
* Individual instances may use their own databases (SQLite or PostgreSQL)
* Database migrations are handled through Alembic

The PostgreSQL dependency is explicitly required for distributed mode:

```
extras_require={
    "distributed": [
        "psycopg2==2.6.2",
    ]
}
```

Database migrations can be applied using: `cuckoo distributed migrate`

Sources: [setup.py:233-235](), [cuckoo/main.py:806-819]()

## Dashboard Interface

The Distributed Server includes a web-based dashboard for monitoring system status and performance. The dashboard is built on a custom framework called "DraggableZ" which provides:

1. Real-time metrics visualization
2. Draggable widgets for customization
3. Charts for task status, CPU usage, memory usage, etc.

```mermaid
graph TD
    subgraph "Dashboard Architecture"
        Dashboard["Distributed Dashboard"]
        DraggableZ["DraggableZ Framework"]
        StatsAPI["Stats API"]
        Widgets["Widgets"]
        Charts["Chart.js Visualizations"]
        
        Dashboard --> DraggableZ
        DraggableZ --> Widgets
        Widgets --> Charts
        StatsAPI --> Widgets
    end
    
    Server["Distributed Server"] --> StatsAPI
    User["Administrator"] -- "Views" --> Dashboard
```

Main widgets include:
- Task status monitoring (completed/pending)
- Node health indicators
- System resource usage (CPU, memory, disk)
- Task queue statistics

Sources: [cuckoo/distributed/src/scripts/main.babel:1-151](), [cuckoo/distributed/static/js/main.js:1-244](), [cuckoo/distributed/src/scripts/lib/DraggableZ.babel:1-127]()

## Communication Flow

The distributed system uses REST APIs for all communication between components:

1. **Task Submission**: Clients submit samples to the Distributed Server's API
2. **Task Distribution**: The server assigns tasks to available nodes via their APIs
3. **Status Updates**: Nodes periodically report their status back to the server
4. **Result Retrieval**: The server collects analysis results from nodes

```mermaid
sequenceDiagram
    participant Client
    participant DServer as Distributed Server
    participant Node1 as Cuckoo Node 1
    participant Node2 as Cuckoo Node 2
    
    Client->>DServer: Submit Sample
    DServer->>DServer: Store in PostgreSQL
    
    DServer->>Node1: Check Availability
    Node1->>DServer: Report Status (Available)
    
    DServer->>Node2: Check Availability
    Node2->>DServer: Report Status (Busy)
    
    DServer->>Node1: Assign Task
    Node1->>Node1: Process Sample
    
    loop Status Updates
        Node1->>DServer: Report Task Progress
    end
    
    Node1->>DServer: Send Results
    DServer->>DServer: Store Results
    Client->>DServer: Request Results
    DServer->>Client: Return Analysis Results
```

Sources: [cuckoo/distributed/static/js/main.js:1-244](), [cuckoo/apps/apps.py:193-242]()

## Configuration and Deployment

### Server Setup

To set up the Distributed Server:

1. Install Cuckoo with distributed dependencies:
   ```
   pip install -U cuckoo[distributed]
   ```

2. Configure PostgreSQL database connection
   
3. Start the server using one of the following methods:
   - Direct execution: `cuckoo distributed server`
   - With uWSGI: `cuckoo distributed server --uwsgi > uwsgi.ini`
   - With nginx: `cuckoo distributed server --nginx > nginx.conf`

Sources: [cuckoo/main.py:756-794](), [setup.py:233-235]()

### Instance Setup

For each Cuckoo node:

1. Install a standard Cuckoo instance
2. Configure the instance to connect to the Distributed Server
3. Start the instance in distributed mode:
   ```
   cuckoo distributed instance <unique-name>
   ```

Sources: [cuckoo/main.py:796-804]()

### Database Migration

Before first use, initialize the distributed database schema:

```
cuckoo distributed migrate
```

This runs Alembic migrations to create the required tables in PostgreSQL.

Sources: [cuckoo/main.py:806-819]()

## Resource Requirements and Scaling

The distributed architecture has different resource requirements based on the role:

**Distributed Server**:
- Sufficient CPU and memory to handle API requests and task management
- PostgreSQL database with adequate storage for task queue and results metadata
- Network bandwidth to communicate with all nodes

**Cuckoo Nodes**:
- Standard Cuckoo requirements for each node
- Resources to run one or more analysis VMs
- Network connectivity to the Distributed Server

As the system scales, consider:
1. Increasing PostgreSQL resources for the central database
2. Load balancing API requests to the Distributed Server
3. Adding specialized nodes for different sample types (Windows, Linux, Android)

Sources: [cuckoo/core/startup.py:387-436](), [cuckoo/common/config.py:233-242]()

## Security Considerations

The distributed architecture introduces additional security considerations:

1. **API Security**: The Distributed API should be properly secured, potentially using:
   - API tokens
   - HTTPS encryption
   - IP restrictions

2. **Node Authentication**: Ensure that only authorized nodes can connect to the Distributed Server

3. **Database Security**: Secure the PostgreSQL database with strong passwords and restricted access

4. **Network Isolation**: Consider network segmentation between the Distributed Server and analysis nodes

Sources: [cuckoo/core/startup.py:387-436]()

## Limitations and Considerations

When using Cuckoo in distributed mode, be aware of these limitations:

1. **Increased Complexity**: The distributed setup adds complexity to deployment and maintenance
2. **PostgreSQL Requirement**: Additional database dependency and management
3. **Network Dependencies**: Relies on stable network connectivity between components
4. **Consistency**: Ensuring consistent configurations across all nodes requires careful management

Sources: [setup.py:233-235](), [cuckoo/apps/apps.py:210-242]()

## Troubleshooting

Common issues and solutions:

1. **Database Connectivity**: Ensure PostgreSQL is properly configured and accessible
   ```
   cuckoo distributed migrate
   ```

2. **Node Communication**: Check network connectivity between server and nodes

3. **Node Registration**: Verify that nodes are properly registering with the server

4. **Task Assignment**: Monitor task distribution and node availability in the dashboard

Sources: [cuckoo/main.py:806-819](), [cuckoo/distributed/static/js/main.js:1-244]()

---

# Page: Dashboard and Monitoring

# Dashboard and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo/distributed/src/.nvmrc](cuckoo/distributed/src/.nvmrc)
- [cuckoo/distributed/src/README.md](cuckoo/distributed/src/README.md)
- [cuckoo/distributed/src/gulpfile.js](cuckoo/distributed/src/gulpfile.js)
- [cuckoo/distributed/src/package.json](cuckoo/distributed/src/package.json)
- [cuckoo/distributed/src/scripts/config.babel](cuckoo/distributed/src/scripts/config.babel)
- [cuckoo/distributed/src/scripts/lib/DraggableZ.babel](cuckoo/distributed/src/scripts/lib/DraggableZ.babel)
- [cuckoo/distributed/src/scripts/lib/SVGLoader.babel](cuckoo/distributed/src/scripts/lib/SVGLoader.babel)
- [cuckoo/distributed/src/scripts/lib/StatsApi.babel](cuckoo/distributed/src/scripts/lib/StatsApi.babel)
- [cuckoo/distributed/src/scripts/lib/WidgetLoader.babel](cuckoo/distributed/src/scripts/lib/WidgetLoader.babel)
- [cuckoo/distributed/src/scripts/main.babel](cuckoo/distributed/src/scripts/main.babel)
- [cuckoo/distributed/src/scripts/sample-data/example-reply.json](cuckoo/distributed/src/scripts/sample-data/example-reply.json)
- [cuckoo/distributed/src/scripts/widgets/activeProcesses.babel](cuckoo/distributed/src/scripts/widgets/activeProcesses.babel)
- [cuckoo/distributed/src/scripts/widgets/cpu.babel](cuckoo/distributed/src/scripts/widgets/cpu.babel)
- [cuckoo/distributed/src/scripts/widgets/disk.babel](cuckoo/distributed/src/scripts/widgets/disk.babel)
- [cuckoo/distributed/src/scripts/widgets/index.babel](cuckoo/distributed/src/scripts/widgets/index.babel)
- [cuckoo/distributed/src/scripts/widgets/memory.babel](cuckoo/distributed/src/scripts/widgets/memory.babel)
- [cuckoo/distributed/src/scripts/widgets/queue.babel](cuckoo/distributed/src/scripts/widgets/queue.babel)
- [cuckoo/distributed/src/scripts/widgets/runningVM.babel](cuckoo/distributed/src/scripts/widgets/runningVM.babel)
- [cuckoo/distributed/src/scripts/widgets/tasks.babel](cuckoo/distributed/src/scripts/widgets/tasks.babel)
- [cuckoo/distributed/src/scss/lib/_ext.scss](cuckoo/distributed/src/scss/lib/_ext.scss)
- [cuckoo/distributed/src/scss/lib/_header.scss](cuckoo/distributed/src/scss/lib/_header.scss)
- [cuckoo/distributed/src/scss/lib/_loader.scss](cuckoo/distributed/src/scss/lib/_loader.scss)
- [cuckoo/distributed/src/scss/lib/_widget.scss](cuckoo/distributed/src/scss/lib/_widget.scss)
- [cuckoo/distributed/src/scss/main.scss](cuckoo/distributed/src/scss/main.scss)
- [cuckoo/distributed/static/css/main.css](cuckoo/distributed/static/css/main.css)
- [cuckoo/distributed/static/js/lib.js](cuckoo/distributed/static/js/lib.js)
- [cuckoo/distributed/static/js/main.js](cuckoo/distributed/static/js/main.js)
- [cuckoo/distributed/templates/index.html](cuckoo/distributed/templates/index.html)
- [cuckoo/distributed/templates/partials/widget-loader.html](cuckoo/distributed/templates/partials/widget-loader.html)
- [cuckoo/distributed/templates/partials/widget-toolbar.html](cuckoo/distributed/templates/partials/widget-toolbar.html)
- [cuckoo/distributed/templates/widgets/active-processes.html](cuckoo/distributed/templates/widgets/active-processes.html)
- [cuckoo/distributed/templates/widgets/amount-prio-queued.html](cuckoo/distributed/templates/widgets/amount-prio-queued.html)
- [cuckoo/distributed/templates/widgets/memory-usage.html](cuckoo/distributed/templates/widgets/memory-usage.html)
- [cuckoo/distributed/templates/widgets/tasks.html](cuckoo/distributed/templates/widgets/tasks.html)

</details>



The Dashboard and Monitoring system in Cuckoo Distributed provides a comprehensive real-time view of the performance and status of the Cuckoo Sandbox distributed infrastructure. It enables administrators to monitor multiple Cuckoo nodes, track resource usage, and view task processing statistics through an interactive web interface. This page describes the architecture, components, and functionality of the monitoring dashboard.

For information about the overall distributed architecture, see [Distributed Architecture](#6.1).

## Dashboard Architecture

The Dashboard and Monitoring system is built as a modular, client-side JavaScript application that interfaces with the Cuckoo Distributed server's statistics API. The architecture follows a widget-based design pattern that allows for flexible layout and independent data refreshing.

```mermaid
flowchart TD
    subgraph "Client Side"
        UI["DraggableZ Dashboard"]
        Widgets["Widget System"]
        Charts["Chart.js Visualizations"]
        API["StatsAPI Client"]
    end
    
    subgraph "Server Side"
        StatsServer["Statistics API Server"]
        DB[(Database)]
        Nodes["Cuckoo Nodes"]
    end
    
    UI --> Widgets
    Widgets --> Charts
    Widgets --> API
    API --> StatsServer
    StatsServer --> DB
    StatsServer --> Nodes
```

Sources: 
- [cuckoo/distributed/src/scripts/main.babel:1-151]()
- [cuckoo/distributed/src/scripts/lib/DraggableZ.babel:1-586]()
- [cuckoo/distributed/src/scripts/lib/StatsApi.babel:1-425]()

## Core Components

The Dashboard is built on several key components that work together to create a responsive and interactive monitoring interface:

```mermaid
classDiagram
    class DraggableZ {
        +widgets[]
        +grid
        +initialise()
        +widget()
        +draw()
        +on()
        +dispatchEvent()
    }
    
    class DraggableZWidget {
        +name
        +template
        +api
        +chart
        +loader
        +events{}
        +inject()
        +pull()
        +createChart()
        +synced()
    }
    
    class StatsAPI {
        +params{}
        +transformators[]
        +events{}
        +buildURL()
        +fetch()
        +transform()
        +on()
        +period()
        +date()
        +time()
    }
    
    class WidgetLoader {
        +el
        +widget
        +events{}
        +start()
        +stop()
        +text()
    }
    
    DraggableZ "1" --* "many" DraggableZWidget: contains
    DraggableZWidget "1" --* "1" StatsAPI: uses
    DraggableZWidget "1" --* "1" WidgetLoader: has
```

Sources:
- [cuckoo/distributed/src/scripts/lib/DraggableZ.babel:120-419]()
- [cuckoo/distributed/src/scripts/lib/DraggableZ.babel:425-551]()
- [cuckoo/distributed/src/scripts/lib/StatsApi.babel:153-412]()
- [cuckoo/distributed/src/scripts/lib/WidgetLoader.babel:18-91]()

## Dashboard Interface

The Cuckoo Distributed Dashboard provides a grid-based interface where each widget represents a different metric or status indicator. Widgets can be freely arranged by dragging and dropping, allowing administrators to create custom dashboard layouts.

```mermaid
flowchart TB
    subgraph "Dashboard Interface"
        Header["Application Header + Global Toolbar"]
        Grid["Widget Grid"]
        
        subgraph "Widgets"
            Memory["Memory Usage Widget"]
            CPU["CPU Usage Widget"]
            Disk["Disk Usage Widget"]
            Tasks["Tasks Widget"]
            VMs["Running VMs Widget"]
            Queue["Queue Widget"]
            Processes["Active Processes Widget"]
        end
    end
    
    Header --> Grid
    Grid --> Memory
    Grid --> CPU
    Grid --> Disk
    Grid --> Tasks
    Grid --> VMs
    Grid --> Queue
    Grid --> Processes
```

Sources:
- [cuckoo/distributed/templates/index.html:1-56]()
- [cuckoo/distributed/src/scripts/widgets/index.babel:1-30]()

## Widget System

Each widget on the dashboard represents a specific metric and operates independently of other widgets. This modular design allows each widget to fetch and update its data without affecting the rest of the dashboard.

### Widget Structure

```mermaid
flowchart TD
    subgraph "Widget Component"
        Header["Widget Header (Title + Controls)"]
        Toolbar["Widget Toolbar (Time/Date/Period Selectors)"]
        Content["Widget Content (Chart or Data Display)"]
        Loader["Widget Loader (Loading Indicator)"]
        NoData["No Data State"]
    end
    
    Header --- Toolbar
    Toolbar --- Content
    Content --- Loader
    Content --- NoData
```

Sources:
- [cuckoo/distributed/src/scss/lib/_widget.scss:6-388]()
- [cuckoo/distributed/templates/widgets/tasks.html:1-39]()

### Available Widgets

The dashboard includes several pre-configured widgets, each focusing on a specific aspect of the Cuckoo Distributed system:

| Widget | Description | Data Source |
|--------|-------------|------------|
| Memory Usage | Displays memory consumption across nodes | `memory_usage` API endpoint |
| CPU Usage | Shows CPU utilization across nodes | `cpu_usage` API endpoint |
| Disk Usage | Visualizes disk space consumption | `disk_usage` API endpoint |
| Tasks | Tracks completed and uncompleted tasks | `task_completed,task_uncompleted` API endpoints |
| Running VMs | Shows the number of running VMs over time | `vm_running` API endpoint |
| Queue | Displays tasks queued by priority | `amount_prio_queued` API endpoint |
| Active Processes | Shows status of Cuckoo processes across nodes | `active_processes` API endpoint |

Sources:
- [cuckoo/distributed/src/scripts/widgets/memory.babel:1-70]()
- [cuckoo/distributed/src/scripts/widgets/cpu.babel:1-73]()
- [cuckoo/distributed/src/scripts/widgets/disk.babel:1-98]()
- [cuckoo/distributed/src/scripts/widgets/tasks.babel:1-125]()
- [cuckoo/distributed/src/scripts/widgets/runningVM.babel:1-56]()
- [cuckoo/distributed/src/scripts/widgets/queue.babel:1-79]()
- [cuckoo/distributed/src/scripts/widgets/activeProcesses.babel:1-77]()

## Statistics API

The dashboard communicates with the Cuckoo Distributed server through a REST API specifically designed for statistics. The `StatsAPI` JavaScript class provides a clean interface for fetching and transforming statistical data.

### API Structure

```mermaid
flowchart LR
    subgraph "StatsAPI Client"
        API["StatsAPI Class"]
        Params["URL Parameters"]
        Transform["Data Transformators"]
        Events["Event System"]
    end
    
    subgraph "API Endpoints"
        Tasks["task_completed, task_uncompleted"]
        VM["vm_running"]
        Disk["disk_usage"]
        CPU["cpu_usage"]
        Memory["memory_usage"]
        Queue["amount_prio_queued"]
        Processes["active_processes"]
    end
    
    API --> Params
    Params --> Tasks
    Params --> VM
    Params --> Disk
    Params --> CPU
    Params --> Memory
    Params --> Queue
    Params --> Processes
    Tasks --> Transform
    VM --> Transform
    Disk --> Transform
    CPU --> Transform
    Memory --> Transform
    Queue --> Transform
    Processes --> Transform
    Transform --> Events
```

Sources:
- [cuckoo/distributed/src/scripts/lib/StatsApi.babel:11-20]()
- [cuckoo/distributed/src/scripts/lib/StatsApi.babel:153-412]()

### API Parameters

The Statistics API supports various parameters to control the data returned:

| Parameter | Description | Values |
|-----------|-------------|--------|
| include | Specifies which metrics to include | `task_completed`, `task_uncompleted`, `vm_running`, `disk_usage`, `cpu_usage`, `memory_usage`, `amount_prio_queued`, `active_processes` |
| period | Time period for the data | `hour`, `day`, `week` |
| date | Start date for the data | YYYY-MM-DD format |
| time | Start time for the data | HH:00 format |
| node | Filter data by node | Node identifier |

Sources:
- [cuckoo/distributed/src/scripts/lib/StatsApi.babel:11-20]()
- [cuckoo/distributed/src/scripts/lib/StatsApi.babel:171-178]()

## Dashboard Synchronization

The dashboard supports a synchronization mode that allows all widgets to display data for the same time period. When enabled, changes to the date, time, or period in the global toolbar will be applied to all widgets.

```mermaid
sequenceDiagram
    participant Header as App Header
    participant UI as DraggableZ UI
    participant Widgets as Dashboard Widgets
    
    Header->>UI: Toggle Sync Mode
    UI->>Widgets: Disable Individual Toolbars
    UI->>Header: Enable Global Toolbar
    
    Header->>UI: Change Date/Time/Period
    UI->>Widgets: Update All Widget Parameters
    Widgets->>Widgets: Fetch New Data
    Widgets->>UI: Update Visualizations
```

Sources:
- [cuckoo/distributed/src/scripts/main.babel:121-147]()
- [cuckoo/distributed/src/scripts/lib/DraggableZ.babel:24-27]()

## Data Visualization

The dashboard uses Chart.js to create interactive visualizations of the statistical data. Each widget type has specific chart configurations designed to best represent its data.

### Chart Configuration

Each widget defines a customized chart configuration that specifies:

1. Chart type (line, bar, etc.)
2. Data structure and formatting
3. Axes configuration
4. Legend placement and styling
5. Responsive behavior

Sources:
- [cuckoo/distributed/src/scripts/widgets/memory.babel:20-55]()
- [cuckoo/distributed/src/scripts/widgets/cpu.babel:26-55]()
- [cuckoo/distributed/src/scripts/widgets/disk.babel:22-59]()
- [cuckoo/distributed/src/scripts/widgets/tasks.babel:61-103]()

### Data Transformation

The raw data from the API is transformed into chart-friendly formats using transformator functions. These functions extract relevant data points and format them for Chart.js:

```mermaid
flowchart TD
    API["API Response"]
    Transform["Transformator Function"]
    Chart["Chart Data Format"]
    
    subgraph "Transformation Process"
        Extract["Extract Points from Response"]
        Format["Format Datetime Labels"]
        Map["Map Values to Datasets"]
        Config["Apply Configuration"]
    end
    
    API --> Transform
    Transform --> Extract
    Extract --> Format
    Format --> Map
    Map --> Config
    Config --> Chart
```

Sources:
- [cuckoo/distributed/src/scripts/lib/StatsApi.babel:39-146]()
- [cuckoo/distributed/src/scripts/lib/DraggableZ.babel:269-334]()

## Widget Interaction

Widgets provide several interactive features that allow administrators to analyze and explore the data:

1. **Time Period Selection**: Each widget can display data for different time periods (hour, day, week)
2. **Date Selection**: Administrators can select specific dates to view historical data
3. **Time Selection**: For precise analysis, specific hours can be selected
4. **Node Filtering**: Data can be filtered by specific Cuckoo nodes
5. **Dragging and Repositioning**: Widgets can be rearranged on the dashboard grid

Sources:
- [cuckoo/distributed/templates/partials/widget-toolbar.html:1-74]()
- [cuckoo/distributed/src/scripts/lib/DraggableZ.babel:27-114]()

## Implementation Details

### Initialization Process

```mermaid
sequenceDiagram
    participant DOM as Document
    participant UI as DraggableZ
    participant Widgets as Widget Array
    participant Grid as Gridstack
    
    DOM->>UI: Document Ready
    UI->>Widgets: Initialize Widgets
    UI->>Grid: Create Grid
    Grid->>DOM: Render Grid
    Widgets->>DOM: Render Widget Templates
    Widgets->>Widgets: Pull Initial Data
    Widgets->>DOM: Render Charts
```

Sources:
- [cuckoo/distributed/src/scripts/main.babel:13-151]()
- [cuckoo/distributed/src/scripts/lib/DraggableZ.babel:440-516]()

### Widget Loading States

Each widget implements a loading state to indicate when data is being fetched from the API. The `WidgetLoader` class manages these states and provides visual feedback to users.

Sources:
- [cuckoo/distributed/src/scripts/lib/WidgetLoader.babel:18-91]()
- [cuckoo/distributed/src/scss/lib/_loader.scss:1-44]()

## Extending the Dashboard

The modular architecture of the dashboard makes it extensible. New widgets can be added by creating new widget definition files and registering them in the widgets index.

To add a new widget:

1. Create a new widget definition file in the `widgets` directory
2. Define the widget configuration, including chart options and API parameters
3. Add a corresponding HTML template
4. Register the widget in the widgets index

Sources:
- [cuckoo/distributed/src/scripts/widgets/index.babel:1-30]()
- [cuckoo/distributed/src/README.md:1-285]()

## Technical Stack

The Dashboard and Monitoring system is built on top of several key technologies:

| Component | Technology |
|-----------|------------|
| UI Framework | jQuery, jQuery UI |
| Grid System | Gridstack.js |
| Visualization | Chart.js |
| Templating | HTML templates |
| Styling | SCSS |
| Build System | Gulp, Browserify, Babel |
| SVG Handling | Custom SVG Loader |

Sources:
- [cuckoo/distributed/src/package.json:1-41]()
- [cuckoo/distributed/src/gulpfile.js:1-149]()
- [cuckoo/distributed/src/scss/main.scss:1-34]()

## Summary

The Dashboard and Monitoring system provides a comprehensive interface for monitoring the performance and status of a Cuckoo Distributed deployment. Through its modular widget architecture, customizable layout, and real-time data visualizations, administrators can effectively track resource usage, task processing, and node status across their Cuckoo infrastructure.

The system's design emphasizes flexibility and independence, allowing each widget to operate autonomously while still supporting synchronization when needed. This approach provides both detailed individual metric views and a cohesive overall monitoring experience.

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.rst](README.rst)
- [appveyor.yml](appveyor.yml)
- [cuckoo/apps/apps.py](cuckoo/apps/apps.py)
- [cuckoo/common/config.py](cuckoo/common/config.py)
- [cuckoo/compat/config.py](cuckoo/compat/config.py)
- [cuckoo/core/init.py](cuckoo/core/init.py)
- [cuckoo/core/startup.py](cuckoo/core/startup.py)
- [cuckoo/main.py](cuckoo/main.py)
- [cuckoo/private/cwd/conf/cuckoo.conf](cuckoo/private/cwd/conf/cuckoo.conf)
- [cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py](cuckoo/private/db_migration/versions/from_205_to_206_add_machine_rcparams.py)
- [docs/book/conf.py](docs/book/conf.py)
- [docs/book/development/code_style.rst](docs/book/development/code_style.rst)
- [docs/book/introduction/community.rst](docs/book/introduction/community.rst)
- [docs/book/introduction/index.rst](docs/book/introduction/index.rst)
- [docs/contributing.md](docs/contributing.md)
- [docs/issue_template.md](docs/issue_template.md)
- [docs/pull_request_template.md](docs/pull_request_template.md)
- [setup.py](setup.py)
- [stuff/patch_version.py](stuff/patch_version.py)
- [tests/files/conf/20c2_plain/cuckoo.conf](tests/files/conf/20c2_plain/cuckoo.conf)
- [tests/test_apps.py](tests/test_apps.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_startup.py](tests/test_startup.py)

</details>



This section provides technical information for developers working with the Cuckoo codebase. It covers development environment setup, build processes, continuous integration setup, and deployment strategies. For information about extending Cuckoo with custom modules, see [Extending Cuckoo](#7.2).

## Setting Up a Development Environment

Cuckoo Sandbox is written primarily in Python and requires Python 2.7. Working with the codebase requires a proper development environment.

### Prerequisites

- Python 2.7 (Python 3 is not currently supported)
- Git for version control
- Virtualization software (VirtualBox, KVM, etc.)
- Required system dependencies

```bash
# Ubuntu/Debian system dependencies
sudo apt-get install python-dev python-libvirt libffi-dev libssl-dev
sudo apt-get install swig libpq-dev libmysqlclient-dev
```

Sources: [setup.py:1-16](), [.travis.yml:17-23]()

### Clone and Install for Development

```bash
# Clone the repository
git clone https://github.com/cuckoosandbox/cuckoo.git
cd cuckoo

# Install in development mode
pip install -e .
```

This will install Cuckoo in development mode, allowing you to modify the code and see changes immediately.

### Cuckoo Working Directory (CWD)

Cuckoo uses a working directory concept to separate code from configuration and analysis data. When developing, you'll want to create a dedicated CWD:

```bash
# Create a new CWD
cuckoo -d --cwd /path/to/cwd init
```

The CWD contains:
- `conf/`: Configuration files
- `storage/`: Analysis data, binaries, and baselines
- `log/`: Log files
- `yara/`: YARA rules
- `monitor/`: Monitor binaries

Sources: [cuckoo/main.py:43-92](), [tests/test_init.py:62-77]()

## Project Structure

### Core Components

Cuckoo's architecture is modular and consists of several key components:

```mermaid
graph TD
    A["Cuckoo Core"] --> B["Configuration System"]
    A --> C["Database"]
    A --> D["Scheduler"]
    A --> E["Result Server"]
    
    F["Analysis Modules"] --> G["Machinery Modules"]
    F --> H["Processing Modules"]
    F --> I["Reporting Modules"]
    F --> J["Signatures"]
    
    A --> F
    K["CLI/Web Interface"] --> A
```

Sources: [cuckoo/main.py:217-249](), [cuckoo/core/startup.py:262-290]()

### Key Python Modules

| Module | Purpose |
|--------|---------|
| `cuckoo.main` | Main entry point and CLI interface |
| `cuckoo.core` | Core functionality (scheduler, database, etc.) |
| `cuckoo.common` | Shared utilities and abstractions |
| `cuckoo.machinery` | VM management interfaces |
| `cuckoo.processing` | Analysis processing modules |
| `cuckoo.reporting` | Report generation modules |
| `cuckoo.apps` | Application components and utilities |

Sources: [cuckoo/main.py:14-39](), [cuckoo/core/startup.py:262-290]()

### Command Lifecycle

The following diagram shows the lifecycle of a Cuckoo command:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Cuckoo CLI"
    participant Init as "Initialization"
    participant Commands as "Command Handlers"
    participant Core as "Cuckoo Core"
    
    User->>CLI: Execute command
    CLI->>Init: Parse arguments
    Init->>Init: Decide CWD
    Init->>Init: Setup logging
    Init->>Commands: Invoke command handler
    opt If running main Cuckoo process
        Commands->>Init: cuckoo_init()
        Init->>Core: Initialize components
        Core->>Core: Run analysis loop
    end
```

Sources: [cuckoo/main.py:249-308](), [cuckoo/main.py:128-216]()

## Building and Testing

### Running Tests

Cuckoo uses pytest for testing. To run the test suite:

```bash
# Install test dependencies
pip install pytest pytest-cov codecov

# Run tests
pytest --cov=cuckoo
```

Sources: [.travis.yml:94-95](), [appveyor.yml:52-53]()

### Test Structure

Tests are organized in the `tests/` directory, mirroring the module structure:

```
tests/
├── test_apps.py       # Tests for cuckoo.apps
├── test_config.py     # Tests for configuration system
├── test_init.py       # Tests for initialization
├── test_startup.py    # Tests for startup routines
└── ...
```

Sources: [tests/test_apps.py:1-4](), [tests/test_config.py:1-4]()

### Building a Distribution

To build a distributable package:

```bash
# Fetch monitor components
python stuff/monitor.py

# Build the distribution
python setup.py sdist
```

The resulting package will be in the `dist/` directory.

Sources: [setup.py:105-109](), [.travis.yml:63-64]()

## Continuous Integration

Cuckoo uses both Travis CI (for Linux/macOS) and AppVeyor (for Windows) for continuous integration.

### CI Process Diagram

```mermaid
flowchart TD
    A["Code Push/PR"] --> B["Travis CI (Linux/macOS)"]
    A --> C["AppVeyor (Windows)"]
    
    B --> D["Install Dependencies"]
    C --> D
    
    D --> E["Setup Cuckoo CWD"]
    E --> F["Download Monitor Components"]
    F --> G["Run Test Suite"]
    G --> H["Submit Coverage Report"]
    
    H --> I["Success/Failure Notification"]
```

Sources: [.travis.yml:61-99](), [appveyor.yml:30-56]()

### Travis CI Configuration

Key aspects of the Travis CI configuration:
- Builds on Python 2.7 for Linux and macOS
- Installs system dependencies
- Sets up test databases (MongoDB, MySQL, PostgreSQL)
- Runs the test suite with coverage reporting

Sources: [.travis.yml:1-108]()

### AppVeyor Configuration

Key aspects of the AppVeyor configuration:
- Builds on Python 2.7 for Windows
- Sets up test databases
- Runs the test suite with coverage reporting

Sources: [appveyor.yml:1-57]()

## Deployment

### Installation Methods

Cuckoo can be installed in two primary ways:

1. **From PyPI (recommended for users):**
   ```bash
   pip install -U cuckoo
   ```

2. **From source (for developers):**
   ```bash
   python setup.py sdist
   pip install dist/Cuckoo-*.tar.gz
   ```

Sources: [setup.py:150-186](), [README.rst:26-28]()

### System Deployment Diagram

```mermaid
graph TD
    subgraph "Frontend Layer"
        A["Web Interface"] --- B["REST API"]
    end
    
    subgraph "Core Layer"
        C["Cuckoo Core"]
        D["Result Server"]
        E["Scheduler"]
    end
    
    subgraph "Analysis Layer"
        F["Virtual Machines"]
        G["Analyzer Components"]
        H["Monitor DLLs"]
    end
    
    subgraph "Utility Layer"
        I["Rooter"]
        J["Processing Workers"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    E --> F
    F --> G
    G --> H
    C --> I
    C --> J
```

Sources: [cuckoo/main.py:400-455](), [cuckoo/main.py:456-491]()

### Production Deployment Considerations

For production deployment, consider:

1. **Use a dedicated user account**: Running Cuckoo as root is not recommended.
2. **Configure a supervisor**: Use supervisord or systemd to manage Cuckoo processes.
3. **Web server proxy**: For web interface, use Nginx or Apache as a reverse proxy.
4. **Database**: Use PostgreSQL for better performance with large datasets.
5. **Distributed setup**: Consider using Cuckoo's distributed mode for scaling.

The Cuckoo CLI can generate configuration files for various deployment scenarios:

```bash
# Generate supervisor configuration
cuckoo --user cuckoo init

# Generate web server (uWSGI/Nginx) configuration
cuckoo web --uwsgi
cuckoo web --nginx

# Generate API server configuration
cuckoo api --uwsgi
cuckoo api --nginx
```

Sources: [cuckoo/main.py:482-538](), [cuckoo/main.py:539-661](), [cuckoo/core/init.py:13-37]()

## Upgrading Cuckoo

### Version Migration

Cuckoo includes migration tools for updating between versions:

```bash
# Migrate database to latest version
cuckoo migrate

# Migrate distributed database
cuckoo distributed migrate
```

The migration process handles:
- Database schema changes
- Configuration file updates
- CWD structure changes

Sources: [cuckoo/apps/apps.py:479-488](), [cuckoo/main.py:684-693](), [cuckoo/main.py:806-819]()

### CWD Migration

When updating Cuckoo, the CWD structure might need updates:

```mermaid
flowchart TD
    A["Start Cuckoo"] --> B{"CWD Version Check"}
    B -- "Outdated CWD" --> C["Run migrate_cwd()"]
    C --> D["Update CWD Files"]
    D --> E["Update CWD Version Marker"]
    B -- "Up to date" --> F["Continue Startup"]
    E --> F
```

Migrations ensure backward compatibility while allowing improvements to the CWD structure.

Sources: [cuckoo/main.py:174-179](), [cuckoo/apps/apps.py:489-505]()

## Environment Variables

Cuckoo respects several environment variables for configuration:

| Variable | Purpose |
|----------|---------|
| `CUCKOO_CWD` | Specify the Cuckoo Working Directory |
| `CUCKOO` | Legacy way to specify CWD |
| `CUCKOO_APP` | Specify which app component is running |
| `VIRTUAL_ENV` | Used to detect virtualenv paths |

Sources: [cuckoo/main.py:266-273](), [tests/test_config.py:83-92]()

## Troubleshooting Development Issues

Common development issues and their solutions:

1. **Missing dependencies**: Make sure all requirements are installed
   ```bash
   pip install -r requirements.txt
   ```

2. **Monitor binaries**: Ensure monitor binaries are downloaded
   ```bash
   python stuff/monitor.py
   ```

3. **Database migration errors**: Reset and migrate the database
   ```bash
   cuckoo clean
   cuckoo migrate
   ```

4. **Permission issues**: Check permissions on CWD and rooter socket

5. **Resource limits**: Adjust system limits for file descriptors
   ```bash
   ulimit -n 4096  # Increase file descriptor limit
   ```

Sources: [cuckoo/core/startup.py:94-220](), [cuckoo/core/startup.py:507-528]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.rst](README.rst)
- [appveyor.yml](appveyor.yml)
- [cuckoo/common/abstracts.py](cuckoo/common/abstracts.py)
- [cuckoo/common/objects.py](cuckoo/common/objects.py)
- [cuckoo/core/plugins.py](cuckoo/core/plugins.py)
- [cuckoo/processing/memory.py](cuckoo/processing/memory.py)
- [cuckoo/processing/network.py](cuckoo/processing/network.py)
- [cuckoo/processing/screenshots.py](cuckoo/processing/screenshots.py)
- [cuckoo/processing/static.py](cuckoo/processing/static.py)
- [docs/book/development/code_style.rst](docs/book/development/code_style.rst)
- [docs/book/introduction/community.rst](docs/book/introduction/community.rst)
- [docs/book/introduction/index.rst](docs/book/introduction/index.rst)
- [docs/contributing.md](docs/contributing.md)
- [docs/issue_template.md](docs/issue_template.md)
- [docs/pull_request_template.md](docs/pull_request_template.md)
- [stuff/patch_version.py](stuff/patch_version.py)
- [tests/files/pdf-endianerror.pdf](tests/files/pdf-endianerror.pdf)
- [tests/files/pdf_attach.pdf](tests/files/pdf_attach.pdf)
- [tests/test_objects.py](tests/test_objects.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_signatures.py](tests/test_signatures.py)

</details>



This page documents the continuous integration (CI) setup used by the Cuckoo Sandbox project to ensure code quality and prevent regressions. It covers the CI services, test environments, test execution process, and code coverage reporting used in the project.

For information about extending Cuckoo with custom modules, see [Extending Cuckoo](#7.2).

## Overview

Cuckoo Sandbox employs a comprehensive CI strategy that runs automated tests across multiple operating systems to ensure cross-platform compatibility. The project utilizes two primary CI services:

1. **Travis CI** - For Linux and macOS testing
2. **AppVeyor** - For Windows testing

These CI services automatically run the test suite whenever changes are pushed to the repository or when pull requests are created, helping maintain code quality and prevent regressions.

```mermaid
flowchart TD
    subgraph "Code Changes"
        PR["Pull Request"]
        Push["Git Push"]
    end

    subgraph "CI Services"
        TravisCI["Travis CI\n(Linux & macOS)"]
        AppVeyor["AppVeyor\n(Windows)"]
    end

    subgraph "Test Execution"
        PyTest["pytest\nTest Suite"]
        Coverage["Coverage\nTracking"]
    end

    subgraph "Reporting"
        Coveralls["Coveralls"]
        Codecov["Codecov"]
        StatusBadges["Status Badges\nin README"]
    end

    PR --> TravisCI
    PR --> AppVeyor
    Push --> TravisCI
    Push --> AppVeyor
    
    TravisCI --> PyTest
    AppVeyor --> PyTest
    PyTest --> Coverage
    Coverage --> Coveralls
    Coverage --> Codecov
    Coveralls --> StatusBadges
    Codecov --> StatusBadges
```

Sources: [.travis.yml:1-107](), [appveyor.yml:1-57](), [README.rst:32-47]()

## CI Services Configuration

### Travis CI

Travis CI is configured to test Cuckoo Sandbox on Linux and macOS environments using Python 2.7. The configuration is defined in the `.travis.yml` file at the repository root.

#### Key aspects of Travis CI configuration:

1. **Test Environments**:
   - Python 2.7 on Linux
   - Python 2.7 on macOS (using xcode9.3beta)

2. **Services**:
   - MongoDB
   - MySQL
   - PostgreSQL

3. **Build Steps**:
   - Install dependencies (including development and testing packages)
   - Set up databases for testing
   - Initialize Cuckoo directories
   - Execute the test suite using pytest
   - Report code coverage to Coveralls and Codecov

```mermaid
flowchart TD
    Start["Travis CI Build Start"]
    SetupEnv["Set Up Environment\n- Python 2.7\n- DB Services"]
    InstallDeps["Install Dependencies\n- Required packages\n- Test requirements"]
    SetupDB["Set Up Databases\n- Create MySQL/PostgreSQL\n  users and databases"]
    FetchMonitor["Fetch Monitor Components"]
    PatchVersion["Patch Version"]
    InstallCuckoo["Install Cuckoo\nand Dev Dependencies"]
    InstallVolatility["Install Volatility"]
    StartGuacd["Start guacd service\n(Linux only)"]
    CreateCWD["Create Cuckoo\nWorking Directory"]
    DownloadSigs["Download Cuckoo Signatures"]
    CheckIntegrity["Check Signatures\nCode Integrity"]
    RunTests["Run Test Suite\nwith pytest"]
    UploadCoverage["Upload Coverage to\nCoveralls and Codecov"]
    End["Build Complete"]

    Start --> SetupEnv
    SetupEnv --> InstallDeps
    InstallDeps --> SetupDB
    SetupDB --> FetchMonitor
    FetchMonitor --> PatchVersion
    PatchVersion --> InstallCuckoo
    InstallCuckoo --> InstallVolatility
    InstallVolatility --> StartGuacd
    StartGuacd --> CreateCWD
    CreateCWD --> DownloadSigs
    DownloadSigs --> CheckIntegrity
    CheckIntegrity --> RunTests
    RunTests --> UploadCoverage
    UploadCoverage --> End
```

Sources: [.travis.yml:3-99]()

### AppVeyor

AppVeyor is used for testing on Windows environments. The configuration is defined in `appveyor.yml` at the repository root.

#### Key aspects of AppVeyor configuration:

1. **Test Environments**:
   - Python 2.7 (32-bit)
   - Python 2.7 (64-bit)

2. **Services**:
   - MongoDB
   - MySQL
   - PostgreSQL

3. **Build Steps**:
   - Install dependencies
   - Set up databases for testing
   - Initialize Cuckoo directories
   - Execute the test suite
   - Report code coverage to Codecov

```mermaid
flowchart TD
    Start["AppVeyor Build Start"]
    SetupEnv["Set Up Environment\n- Python 2.7 (32/64-bit)\n- DB Services"]
    FetchMonitor["Fetch Monitor Components"]
    PatchVersion["Patch Version"]
    InstallCuckoo["Install Cuckoo\nand Dev Dependencies"]
    SetupDB["Set Up Databases\n- Create MySQL/PostgreSQL\n  users and databases"]
    CreateCWD["Create Cuckoo\nWorking Directory"]
    DownloadSigs["Download Cuckoo Signatures"]
    CheckIntegrity["Check Signatures\nCode Integrity"]
    RunTests["Run Test Suite\nwith pytest"]
    UploadCoverage["Upload Coverage to Codecov"]
    End["Build Complete"]

    Start --> SetupEnv
    SetupEnv --> FetchMonitor
    FetchMonitor --> PatchVersion
    PatchVersion --> InstallCuckoo
    InstallCuckoo --> SetupDB
    SetupDB --> CreateCWD
    CreateCWD --> DownloadSigs
    DownloadSigs --> CheckIntegrity
    CheckIntegrity --> RunTests
    RunTests --> UploadCoverage
    UploadCoverage --> End
```

Sources: [appveyor.yml:1-57]()

## Test Suite Structure

The Cuckoo Sandbox test suite is organized around the main components of the system. Tests are written using pytest and located in the `tests` directory.

### Key Test Files

| Test File | Description |
|-----------|-------------|
| `test_processing.py` | Tests for processing modules that analyze raw data |
| `test_signatures.py` | Tests for signature detection system |
| `test_objects.py` | Tests for common objects and utilities |
| `test_plugins.py` | Tests for the plugin system |
| `test_memory.py` | Tests for memory analysis features |

Sources: [tests/test_processing.py:1-1987](), [tests/test_signatures.py:1-400](), [tests/test_objects.py:1-300]()

## Test Execution Process

Tests are executed using pytest, which provides a powerful framework for writing and running tests. The test execution process is as follows:

1. The CI system sets up the environment with all required dependencies
2. Cuckoo's working directory is created (`cuckoo -d`)
3. Community signatures are downloaded (`cuckoo community`)
4. Pytest is invoked with coverage tracking enabled (`py.test --cov=cuckoo`)
5. Coverage reports are generated and uploaded to Coveralls and Codecov

```mermaid
sequenceDiagram
    participant CI as "CI Service"
    participant Env as "Test Environment"
    participant Cuckoo as "Cuckoo Instance"
    participant PyTest as "PyTest"
    participant Cov as "Coverage Services"

    CI->>Env: Set up environment
    CI->>Env: Install dependencies
    Env->>Cuckoo: Initialize working directory
    Env->>Cuckoo: Download community signatures
    CI->>PyTest: Execute test suite
    PyTest->>Cuckoo: Test processing modules
    PyTest->>Cuckoo: Test signatures system
    PyTest->>Cuckoo: Test objects & utilities
    PyTest->>Cuckoo: Test plugins system
    PyTest->>Cuckoo: Test memory analysis
    PyTest->>CI: Return test results
    CI->>Cov: Upload coverage data
    Cov->>CI: Return coverage badges
```

Sources: [.travis.yml:78-99](), [appveyor.yml:49-56]()

## Code Coverage

Code coverage tracking is an essential part of the CI process in Cuckoo Sandbox. It helps identify untested parts of the codebase and ensures that new code is adequately tested.

### Coverage Services

Cuckoo uses two coverage services:

1. **Coveralls** - Provides detailed coverage reports and trends
2. **Codecov** - Offers additional coverage insights and PR integration

Coverage reports are generated during the test execution and automatically uploaded to these services.

### Integration with GitHub

Coverage status badges are displayed in the README file, providing quick visibility into the current coverage status:

```
.. image:: https://coveralls.io/repos/github/cuckoosandbox/cuckoo/badge.svg?branch=master
   :alt: Coverage Coverage Status
   :target: https://coveralls.io/github/cuckoosandbox/cuckoo?branch=master

.. image:: https://codecov.io/gh/cuckoosandbox/cuckoo/branch/master/graph/badge.svg
   :alt: Codecov Coverage Status
   :target: https://codecov.io/gh/cuckoosandbox/cuckoo
```

Sources: [README.rst:41-47](), [.travis.yml:97-99](), [appveyor.yml:55-56]()

## Test Code Organization and Structure

The testing framework for Cuckoo Sandbox is designed to thoroughly test each module in isolation as well as their interactions. The tests are mostly class-based and utilize pytest fixtures for setup and teardown operations.

```mermaid
classDiagram
    class TestProcessing {
        +setup()
        +teardown()
        +mkdtemp()
        +test_init()
        +test_debug()
        +test_droidmon_url()
        +test_droidmon_file()
        +test_static_none()
        +test_archive_pdf()
        +test_pdf()
        +test_pdf_stringjs()
        +test_pdf_ignorefake()
        +test_pdf_workercrash()
        +test_phishing0_pdf()
        +test_pdf_mock()
        +test_pdf_metadata()
        +test_pdf_attach()
        +test_pdf_endian()
    }
    
    class TestVolatility {
        +setup()
        +teardown()
        +mkdtemp()
        +test_no_mempath()
        +test_invalid_mempath()
        +test_empty_mempath()
        +test_global_osprofile()
        +test_vm_osprofile()
        +test_empty_profile()
        +test_invalid_profile()
        +test_wrong_profile()
        +test_plugin_enabled()
        +test_s()
    }
    
    class TestProcessingMachineInfo {
        +setup()
        +teardown()
        +mkdtemp()
        +test_machine_info_empty()
        +test_machine_info_cuckoo1()
        +test_machine_info_cuckoo2()
    }
    
    class TestBehavior {
        +setup()
        +teardown()
        +mkdtemp()
        +test_process_tree_regular()
        +test_process_tree_pid_reuse()
        +test_bson_limit()
        +test_extract_scripts()
        +test_stap_log()
    }
    
    TestProcessing --|> object
    TestVolatility --|> object
    TestProcessingMachineInfo --|> object
    TestBehavior --|> object
```

Sources: [tests/test_processing.py:54-1131]()

## Version Patching for CI

An interesting aspect of Cuckoo's CI system is the automatic version patching during the CI process. The `stuff/patch_version.py` script is used to temporarily bump the version number for testing purposes:

```
# Bump the version of Cuckoo during tests (e.g., for new Signatures).
- python stuff/patch_version.py setup.py 3.0
```

This ensures that version-dependent components (like signatures) that have minimum version requirements are properly tested in the CI environment.

Sources: [.travis.yml:66-66](), [appveyor.yml:23-23](), [stuff/patch_version.py:1-17]()

## Running Tests Locally

Developers can run the same tests locally to ensure their changes pass before creating a pull request. This helps maintain code quality and reduces the back-and-forth during code review.

To run the tests locally:

1. Set up the required dependencies:
   ```bash
   pip install -e .
   pip install pytest==4.1.1 pytest-cov codecov
   pip install flask-testing mock pytest-django pytest-pythonpath responses
   ```

2. Set up the test databases (MySQL and PostgreSQL)

3. Run the tests with coverage:
   ```bash
   py.test --cov=cuckoo
   ```

Sources: [.travis.yml:68-72](), [appveyor.yml:26-28]()

## CI and Abstract Classes

The Cuckoo codebase makes extensive use of abstract classes, which define interfaces that concrete implementations must follow. This pattern is particularly evident in the `cuckoo/common/abstracts.py` file, which defines base classes for various components of the system:

| Abstract Class | Description |
|----------------|-------------|
| `Processing` | Base class for processing modules |
| `Signature` | Base class for signature detection |
| `Auxiliary` | Base class for auxiliary modules |
| `Machinery` | Base class for virtualization backends |

The CI system ensures that all concrete implementations properly adhere to these interfaces, preventing regression when changes are made to the abstract classes or their implementations.

```mermaid
classDiagram
    class Processing {
        <<abstract>>
        +analysis_path
        +baseline_path
        +logs_path
        +task
        +machine
        +options
        +results
        +init_once()
        +set_options()
        +set_task()
        +set_machine()
        +set_baseline()
        +set_path()
        +set_results()
        +run()*
    }
    
    class RunProcessing {
        +task
        +machine
        +analysis_path
        +baseline_path
        +process()
        +populate_machine_info()
        +run()
    }
    
    class ProcessingModule {
        +key
        +order
        +enabled
        +run()
    }
    
    ProcessingModule --|> Processing
    RunProcessing --> ProcessingModule : executes
```

Sources: [cuckoo/common/abstracts.py:751-824](), [cuckoo/core/plugins.py:181-328]()

## Test Fixtures and Mocking

The test suite makes extensive use of fixtures and mocking to isolate components during testing:

1. **Temporary directories** are created for testing file operations
2. **Mock objects** are used to simulate dependencies
3. **Patching** is used to override functions during testing

This approach allows for thorough testing of individual components without requiring a full Cuckoo environment.

Example of mocking in tests:

```python
@mock.patch("cuckoo.processing.memory.log")
def test_no_mempath(self, p):
    set_cwd(self.mkdtemp())
    m = Memory()
    m.memory_path = None
    assert m.run() is None
    p.error.assert_called_once()
    assert "dump not found" in p.error.call_args_list[0][0][0]
```

Sources: [tests/test_processing.py:685-692]()

## Conclusion

The continuous integration setup in Cuckoo Sandbox provides a robust framework for ensuring code quality and preventing regressions. By running tests on multiple operating systems and with different Python versions, it helps maintain cross-platform compatibility and ensures that the codebase remains stable as it evolves.

The combination of Travis CI for Linux/macOS testing and AppVeyor for Windows testing, along with comprehensive code coverage tracking via Coveralls and Codecov, gives developers quick feedback on their changes and helps maintain the overall health of the codebase.

---

# Page: Extending Cuckoo

# Extending Cuckoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.rst](README.rst)
- [appveyor.yml](appveyor.yml)
- [cuckoo/common/abstracts.py](cuckoo/common/abstracts.py)
- [cuckoo/common/objects.py](cuckoo/common/objects.py)
- [cuckoo/core/plugins.py](cuckoo/core/plugins.py)
- [cuckoo/processing/memory.py](cuckoo/processing/memory.py)
- [cuckoo/processing/network.py](cuckoo/processing/network.py)
- [cuckoo/processing/screenshots.py](cuckoo/processing/screenshots.py)
- [cuckoo/processing/static.py](cuckoo/processing/static.py)
- [docs/CHANGELOG](docs/CHANGELOG)
- [docs/book/development/code_style.rst](docs/book/development/code_style.rst)
- [docs/book/introduction/community.rst](docs/book/introduction/community.rst)
- [docs/book/introduction/index.rst](docs/book/introduction/index.rst)
- [docs/contributing.md](docs/contributing.md)
- [docs/issue_template.md](docs/issue_template.md)
- [docs/pull_request_template.md](docs/pull_request_template.md)
- [stuff/patch_version.py](stuff/patch_version.py)
- [tests/files/pdf-endianerror.pdf](tests/files/pdf-endianerror.pdf)
- [tests/files/pdf_attach.pdf](tests/files/pdf_attach.pdf)
- [tests/test_objects.py](tests/test_objects.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_signatures.py](tests/test_signatures.py)

</details>



This document provides a comprehensive guide to extending Cuckoo Sandbox through its modular architecture. Cuckoo is designed to be highly extensible, allowing analysts, researchers, and developers to customize its functionality according to their specific needs. This page explains the different ways to extend Cuckoo by creating custom modules.

For information about Cuckoo's core architecture, see [Architecture](#1.1). For details about deploying Cuckoo, see [Development and Deployment](#7).

## Extension Points Overview

Cuckoo's architecture is designed with modularity in mind, featuring several well-defined extension points:

```mermaid
graph TD
    Sample["Sample Submission"] --> CuckooCore

    subgraph "Cuckoo Core"
        CuckooCore["Core"]
        Scheduler["Scheduler"]
        ResultServer["Result Server"]
    end

    CuckooCore --> Scheduler
    Scheduler --> MachineryModules
    Scheduler --> AuxiliaryModules
    ResultServer --> ProcessingModules
    ProcessingModules --> SignatureModules
    SignatureModules --> ReportingModules

    subgraph "Extension Points"
        MachineryModules["Machinery Modules"]
        AuxiliaryModules["Auxiliary Modules"]
        ProcessingModules["Processing Modules"]
        SignatureModules["Signature Modules"]
        ReportingModules["Reporting Modules"]
    end
    
    MachineryModules --> VM["Virtual Machine"]
    AuxiliaryModules --> VM
    VM --> ResultServer
```

Sources: [cuckoo/core/plugins.py](), [cuckoo/common/abstracts.py]()

## Module Base Classes

All extension modules inherit from abstract base classes that define their interface and behavior:

```mermaid
classDiagram
    class Auxiliary {
        +set_options(options)
        +start()
        +stop()
    }
    
    class Machinery {
        +set_options(options)
        +start(label, task)
        +stop(label)
    }
    
    class Processing {
        +set_options(options)
        +run()
    }
    
    class Signature {
        +name
        +description
        +severity
        +on_call(call)
        +on_complete()
    }
    
    class Report {
        +set_options(options)
        +run(results)
    }
    
    CustomAuxiliary --|> Auxiliary
    CustomMachinery --|> Machinery
    CustomProcessing --|> Processing
    CustomSignature --|> Signature
    CustomReport --|> Report
```

Sources: [cuckoo/common/abstracts.py:116-146](), [cuckoo/common/abstracts.py:147-373](), [cuckoo/common/abstracts.py:751-798]()

## Auxiliary Modules

Auxiliary modules provide additional functionality during the analysis process, such as network traffic capturing, system monitoring, or services simulation.

```mermaid
graph TD
    subgraph "Cuckoo Core"
        RunAuxiliary["RunAuxiliary Manager"]
    end
    
    subgraph "Auxiliary Modules"
        Sniffer["Sniffer Module"]
        Mitm["MITM Proxy Module"]
        Screenshot["Screenshots Module"]
        CustomAux["Custom Auxiliary Module"]
    end
    
    RunAuxiliary --> Sniffer
    RunAuxiliary --> Mitm
    RunAuxiliary --> Screenshot
    RunAuxiliary --> CustomAux
    
    subgraph "Analysis Environment"
        VM["Virtual Machine"]
    end
    
    Sniffer -- "Captures traffic" --> VM
    Mitm -- "Intercepts HTTPS" --> VM
    Screenshot -- "Takes screenshots" --> VM
    CustomAux -- "Custom functionality" --> VM
```

Sources: [cuckoo/core/plugins.py:81-180](), [cuckoo/common/abstracts.py:116-146](), [cuckoo/processing/screenshots.py]()

### Creating an Auxiliary Module

1. Create a new Python file in the `cuckoo/auxiliary` directory
2. Define a class that inherits from `Auxiliary` base class
3. Implement the required methods: `start()` and `stop()`
4. Configure the module in `conf/auxiliary.conf`

The primary methods to implement are:

- `start()`: Executed when analysis begins
- `stop()`: Executed when analysis ends
- Optional callback methods starting with `cb_` can be implemented to receive notifications during analysis

Example structure of an auxiliary module:

```python
from cuckoo.common.abstracts import Auxiliary

class MyAuxiliary(Auxiliary):
    """Description of what your auxiliary module does."""
    
    def start(self):
        """Start auxiliary operations."""
        # Your initialization code here
        
    def stop(self):
        """Stop auxiliary operations."""
        # Your cleanup code here
        
    def cb_example(self, data):
        """Optional callback method."""
        # Handle callback event
```

## Machinery Modules

Machinery modules interface with virtualization platforms to manage virtual machines for analysis.

```mermaid
graph TD
    subgraph "Cuckoo Core"
        Scheduler["Scheduler"]
    end
    
    subgraph "Machinery Modules"
        VirtualBox["VirtualBox Module"]
        VMware["VMware Module"]
        KVM["KVM Module"]
        CustomMach["Custom Machinery Module"]
    end
    
    Scheduler --> VirtualBox
    Scheduler --> VMware
    Scheduler --> KVM
    Scheduler --> CustomMach
    
    subgraph "Virtualization Platforms"
        VboxVMs["VirtualBox VMs"]
        VMwareVMs["VMware VMs"]
        KVMVMs["KVM VMs"]
        CustomVMs["Custom Platform VMs"]
    end
    
    VirtualBox --> VboxVMs
    VMware --> VMwareVMs
    KVM --> KVMVMs
    CustomMach --> CustomVMs
```

Sources: [cuckoo/common/abstracts.py:147-373](), [cuckoo/common/abstracts.py:404-749]()

### Creating a Machinery Module

1. Create a new Python file in the `cuckoo/machinery` directory
2. Define a class that inherits from `Machinery` base class
3. Implement the required methods, especially `start()` and `stop()`
4. Configure your machinery module in `conf/machinery.conf`

Key methods to implement:

- `start(label, task)`: Start a virtual machine
- `stop(label)`: Stop a virtual machine
- `_status(label)`: Get status of a virtual machine
- `_list()`: List available virtual machines

Additional methods like `initialize()`, `dump_memory()`, and various machine state management functions might need implementation depending on your virtualization platform's capabilities.

## Processing Modules

Processing modules extract and analyze data from the raw analysis results, transforming complex data into structured information.

```mermaid
graph TD
    subgraph "Cuckoo Core"
        RunProcessing["RunProcessing Manager"]
    end
    
    subgraph "Processing Modules"
        Behavior["Behavior Analysis Module"]
        Network["Network Analysis Module"]
        Static["Static Analysis Module"]
        Memory["Memory Analysis Module"]
        CustomProc["Custom Processing Module"]
    end
    
    RunProcessing --> Behavior
    RunProcessing --> Network
    RunProcessing --> Static
    RunProcessing --> Memory
    RunProcessing --> CustomProc
    
    subgraph "Analysis Data"
        BehaviorLogs["Behavior Logs"]
        PCAP["Network Capture"]
        Sample["Sample File"]
        MemDump["Memory Dump"]
        CustomData["Custom Data"]
    end
    
    Behavior --> BehaviorLogs
    Network --> PCAP
    Static --> Sample
    Memory --> MemDump
    CustomProc --> CustomData
```

Sources: [cuckoo/core/plugins.py:181-329](), [cuckoo/common/abstracts.py:751-798](), [cuckoo/processing/static.py](), [cuckoo/processing/network.py](), [cuckoo/processing/memory.py]()

### Creating a Processing Module

1. Create a new Python file in the `cuckoo/processing` directory
2. Define a class that inherits from `Processing` base class
3. Implement the `run()` method to process data and return structured results
4. Configure your module in `conf/processing.conf`

The main method to implement is:

- `run()`: Process data and return structured results (dictionary)

Additionally, you should define a `key` attribute that will be used as the key for your module's results in the final analysis report.

Example structure of a processing module:

```python
from cuckoo.common.abstracts import Processing

class MyProcessor(Processing):
    """Process specific analysis data."""
    
    def run(self):
        """Run processing.
        @return: processed data or None.
        """
        self.key = "myprocessor"  # This will be the key in the results dictionary
        
        # Process data from self.analysis_path, self.file_path, etc.
        results = {}
        
        # Return processed data
        return results
```

## Signature Modules

Signature modules detect patterns of malicious behavior in the analysis results.

```mermaid
graph TD
    subgraph "Cuckoo Core"
        RunSignatures["RunSignatures Manager"]
    end
    
    subgraph "Signature Modules"
        AntiVM["Anti-VM Detection Signature"]
        Ransomware["Ransomware Behavior Signature"]
        C2["C2 Communication Signature"]
        CustomSig["Custom Signature Module"]
    end
    
    subgraph "Processed Data"
        Results["Analysis Results"]
    end
    
    Results --> RunSignatures
    RunSignatures --> AntiVM
    RunSignatures --> Ransomware
    RunSignatures --> C2
    RunSignatures --> CustomSig
    
    AntiVM -- "Detects" --> VMEvasion["VM Evasion Techniques"]
    Ransomware -- "Detects" --> FileEncryption["File Encryption"]
    C2 -- "Detects" --> CommandControl["Command & Control Traffic"]
    CustomSig -- "Detects" --> CustomIndicator["Custom Malicious Indicators"]
```

Sources: [cuckoo/core/plugins.py:330-603](), [tests/test_signatures.py]()

### Creating a Signature Module

1. Create a new Python file in the `cuckoo/signatures` directory
2. Define a class that inherits from `Signature` base class
3. Set signature properties: `name`, `description`, `severity`, etc.
4. Implement detection methods such as `on_call()`, `on_process()`, or `on_complete()`
5. Return `True` when malicious behavior is detected

Important signature properties:

- `name`: Unique identifier for the signature
- `description`: Human-readable description of what the signature detects
- `severity`: Importance of the signature (1-3, where 3 is most severe)
- `categories`: List of categories the signature belongs to
- `authors`: List of signature authors
- `minimum`/`maximum`: Compatible Cuckoo versions
- `platform`: Target platform (windows, linux, darwin, etc.)

Key detection methods to implement:

- `on_call(call, process)`: Called for each API call
- `on_process(process)`: Called for each process
- `on_signature(signature)`: Called when another signature matches
- `on_complete()`: Called when all processing is done
- `on_yara(category, filepath, match)`: Called for each YARA match

Example signature structure:

```python
from cuckoo.common.abstracts import Signature

class MaliciousBehavior(Signature):
    name = "malicious_behavior"
    description = "Exhibits malicious behavior by doing X"
    severity = 3
    categories = ["malware"]
    authors = ["Author Name"]
    minimum = "2.0.0"
    
    def on_call(self, call, process):
        """Check API calls for malicious patterns."""
        if call["api"] == "CreateFile" and "malicious" in call["arguments"]["filepath"]:
            return True
        return False
```

## Reporting Modules

Reporting modules generate output in various formats based on the processed analysis results.

```mermaid
graph TD
    subgraph "Cuckoo Core"
        RunReporting["RunReporting Manager"]
    end
    
    subgraph "Reporting Modules"
        HTML["HTML Report Module"]
        JSON["JSON Report Module"]
        MongoDB["MongoDB Storage Module"]
        CustomRep["Custom Reporting Module"]
    end
    
    subgraph "Analysis Results"
        ProcessedData["Processed Data"]
        Signatures["Matched Signatures"]
    end
    
    ProcessedData --> RunReporting
    Signatures --> RunReporting
    
    RunReporting --> HTML
    RunReporting --> JSON
    RunReporting --> MongoDB
    RunReporting --> CustomRep
    
    HTML --> WebInterface["Web Interface"]
    JSON --> API["REST API"]
    MongoDB --> Database["Database"]
    CustomRep --> CustomOutput["Custom Output"]
```

Sources: [cuckoo/core/plugins.py:604-637]()

### Creating a Reporting Module

1. Create a new Python file in the `cuckoo/reporting` directory
2. Define a class that inherits from `Report` base class
3. Implement the `run(results)` method to generate the report
4. Configure your module in `conf/reporting.conf`

The main method to implement is:

- `run(results)`: Generate a report from the analysis results

The `results` parameter contains all the processed data from the analysis, including behavioral data, static analysis, and matched signatures.

Example reporting module structure:

```python
from cuckoo.common.abstracts import Report
from cuckoo.common.exceptions import CuckooReportError

class MyReporter(Report):
    """Generate a custom report."""
    
    def run(self, results):
        """Create a report from results.
        @param results: Cuckoo results dict
        @raise CuckooReportError: if failed to generate report
        """
        try:
            # Generate a report based on results
            # self.options contains configuration from reporting.conf
            pass
        except Exception as e:
            raise CuckooReportError("Failed to generate report: %s" % e)
```

## Module Loading and Configuration

Cuckoo uses a plugin system to discover and load modules at runtime. Here's how it works:

1. On startup, Cuckoo scans specific directories for Python files
2. It loads modules that inherit from the appropriate base class
3. Each module type has its own configuration file in the `conf/` directory
4. Modules are enabled or disabled through these configuration files

For example, in `conf/processing.conf`:

```ini
[myprocessor]
enabled = yes
custom_option = value
```

The configuration is parsed and passed to your module via the `set_options()` method.

## Best Practices for Extending Cuckoo

1. **Follow Cuckoo's coding style**: Maintain consistency with the existing codebase
2. **Handle errors gracefully**: Catch exceptions and provide informative error messages
3. **Add proper documentation**: Include docstrings explaining what your module does
4. **Optimize for performance**: Processing and signature modules should be efficient
5. **Avoid external dependencies** when possible to maintain portability
6. **Use appropriate logging**: Use the `logging` module for diagnostics
7. **Respect module lifecycle**: Initialize resources in the appropriate methods and clean up afterward
8. **Implement proper interfaces**: Follow the interface defined by the base class

## Testing Custom Modules

Cuckoo includes a comprehensive test suite to verify functionality:

1. Use pytest to run tests
2. Test your modules in isolation
3. Create test cases for various inputs
4. Verify your module integrates correctly with the rest of the system

For testing modules, you can look at existing test files in the `tests/` directory as examples:
- `tests/test_processing.py`
- `tests/test_signatures.py`
- `tests/test_objects.py`

Sources: [tests/test_processing.py](), [tests/test_signatures.py](), [tests/test_objects.py]()

## Conclusion

Extending Cuckoo with custom modules allows you to tailor the system to your specific needs. Whether you need to support a new virtualization platform, extract unique information from analysis results, detect specific malicious behaviors, or generate custom reports, Cuckoo's modular architecture provides the necessary extension points.

By following the guidelines outlined in this document, you can create custom modules that integrate seamlessly with Cuckoo Sandbox and enhance its capabilities for your malware analysis workflow.