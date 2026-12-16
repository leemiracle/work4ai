<!-- source: DeepWiki mcp.deepwiki.com · repo cuckoosandbox/cuckoo · page 2 Core System · fetched 2026-11-16 -->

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

