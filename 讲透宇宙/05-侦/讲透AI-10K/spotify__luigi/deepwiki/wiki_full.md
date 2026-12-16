# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/pythonbuild.yml](.github/workflows/pythonbuild.yml)
- [README.rst](README.rst)
- [RELEASE-PROCESS.rst](RELEASE-PROCESS.rst)
- [doc/central_scheduler.rst](doc/central_scheduler.rst)
- [doc/example_top_artists.rst](doc/example_top_artists.rst)
- [doc/execution_model.rst](doc/execution_model.rst)
- [doc/parameters.rst](doc/parameters.rst)
- [doc/tasks.rst](doc/tasks.rst)
- [doc/workflows.rst](doc/workflows.rst)
- [examples/pyspark_wc.py](examples/pyspark_wc.py)
- [luigi/__meta__.py](luigi/__meta__.py)
- [setup.py](setup.py)
- [tox.ini](tox.ini)

</details>



Luigi is a Python workflow management system designed to handle complex pipelines of batch jobs. It provides dependency resolution, workflow management, visualization, failure handling, and command line integration. Luigi enables you to build robust data processing pipelines by expressing dependencies in code rather than configuration files.

This page introduces the core concepts and architecture of Luigi, providing a foundation for understanding how to use it effectively. For details on installation and setup, see [Installation & Setup](#1.2). For in-depth information about specific components, refer to [Core Concepts](#2).

## Core Architecture

Luigi is built around several key components that work together to enable efficient workflow management.

```mermaid
graph TD
    T["Task System"] --- P["Parameter System"]
    T --- TS["Target System"]
    T --- W["Worker System"]
    W --- S["Scheduler System"]
    S --- V["Visualization System"]

    subgraph "Core Components"
        T
        P
        TS
        W
        S
    end

    subgraph "Monitoring"
        V
    end
```

**Task System**: The central element where workflows are defined as Python classes.  
**Parameter System**: Provides configuration options for tasks through typed parameters.  
**Target System**: Handles task outputs, abstracting different storage systems.  
**Worker System**: Executes the tasks locally or remotely.  
**Scheduler System**: Manages dependencies and execution order.  
**Visualization System**: Web UI for monitoring workflow progress.

Sources: [luigi/__meta__.py:4-5](), [README.rst:21-23](), [README.rst:59-62]()

## Core Concepts

### Tasks

Tasks are the fundamental building blocks in Luigi. A task represents a unit of work that produces outputs and may depend on other tasks. Tasks are defined as Python classes that inherit from `luigi.Task`.

```mermaid
classDiagram
    class Task {
        requires() : List[Task]
        output() : Target
        run() : void
        complete() : bool
    }

    class MyCustomTask {
        parameter : Parameter
        requires() : List[Task]
        output() : Target
        run() : void
    }

    Task <|-- MyCustomTask
```

The key methods of a Task are:
- `requires()`: Defines dependencies on other tasks
- `output()`: Specifies the output target(s)
- `run()`: Contains the actual code to execute
- `complete()`: Checks if the task is already complete (defaults to checking if output exists)

Sources: [doc/tasks.rst:1-5](), [doc/workflows.rst:40-44]()

### Parameters

Parameters allow tasks to be configurable and reusable. They function like constructor arguments and can be set via command line, configuration files, or in code.

```python
class DailyReport(luigi.Task):
    date = luigi.DateParameter(default=datetime.date.today())
    
    def requires(self):
        # Use the date parameter to define dependencies
        return ProcessData(self.date)
    
    def output(self):
        # Use the date parameter to define the output location
        return luigi.LocalTarget(f"reports/{self.date}.txt")
```

Parameters are resolved in the following order of decreasing priority:
1. Values passed to the constructor or set on the command line for a specific task instance
2. Values set on the command line for the task class
3. Values from configuration options
4. Default values provided in the parameter definition

Sources: [doc/parameters.rst:1-5](), [doc/parameters.rst:164-173]()

### Targets

Targets represent the output of tasks. They typically correspond to files, database entries, or other persistent storage locations. The primary method all targets must implement is `exists()`, which returns whether the target exists.

```mermaid
graph LR
    T["Task"] --> TG["Target"]
    
    subgraph "Target Types"
        TG --> LT["LocalTarget"]
        TG --> ST["S3Target"]
        TG --> HT["HDFSTarget"]
        TG --> SQLT["SQLAlchemyTarget"]
        TG --> RT["RedshiftTarget"]
        TG --> BQT["BigQueryTarget"]
        TG --> RMT["RemoteTarget"]
    end
```

Luigi provides many built-in target implementations for different storage systems:
- `LocalTarget`: For local file system
- `HdfsTarget`: For Hadoop distributed file system
- `S3Target`: For Amazon S3 storage
- `SQLAlchemyTarget`: For SQL databases
- And many more

A key feature of Luigi targets is that they make file operations atomic, preventing partial data issues if a task fails.

Sources: [README.rst:72-75](), [doc/workflows.rst:10-17]()

## Execution Model

Luigi follows a straightforward execution model where the worker both schedules and executes tasks within the same process.

```mermaid
flowchart TD
    A["Client"] --> B["Task Definition"]
    B --> C{"Check Dependencies"}
    C --> D["Resolve Dependencies"]
    D --> E{"Are Dependencies Complete?"}
    E -->|"No"| F["Execute Dependencies"]
    F --> E
    E -->|"Yes"| G["Execute Task"]
    G --> H["Create Output Target"]
    H --> I{"Mark as Complete"}
```

Key aspects of the execution model:
- No execution is transferred outside the process (unless specifically using distributed execution like Hadoop)
- Worker schedules and executes tasks within the same process
- Central scheduler ensures tasks aren't executed simultaneously by multiple workers
- Tasks are executed only when all their dependencies are complete

Luigi doesn't automatically trigger workflows. You need an external scheduler (like cron) to trigger Luigi workflows.

Sources: [doc/execution_model.rst:1-13](), [doc/execution_model.rst:49-56]()

## Operational Modes

Luigi can operate in two primary modes:

```mermaid
graph TD
    C["luigi CLI"] --> M{"Mode?"}
    
    M -->|"Local Scheduler"| L["In-process Scheduler"]
    M -->|"Central Scheduler"| S["Remote Scheduler"]
    
    S --> H["HTTP Communication"]
    H --> CS["luigid Server"]
    
    L --> E["Task Execution"]
    CS --> E
    
    E --> T["Worker"]
    T --> R["Task.run()"]
```

1. **Local Scheduler Mode**: A simpler, single-process mode useful for development. Run with `--local-scheduler` flag.
2. **Central Scheduler Mode**: Distributed mode with a web UI. The central scheduler (`luigid`) handles task scheduling across multiple processes or machines.

The central scheduler serves two important purposes:
- Preventing multiple instances of the same task from running simultaneously
- Providing visualization of workflow progress through a web UI

Sources: [doc/central_scheduler.rst:1-17](), [doc/example_top_artists.rst:254-263]()

## Sample Workflow

Here's a simple example of a Luigi workflow that counts words in text files:

```mermaid
flowchart TD
    A["ProcessInputFiles"] --> B["AggregateWordCounts"]
    B --> C["Top10Words"]
    C --> D["SaveToDatabase"]
    
    subgraph "Input/Output"
        I1["Text Files"] --> A
        D --> O1["Database"]
    end
```

In code, this might look like:

```python
class ProcessInputFiles(luigi.Task):
    date = luigi.DateParameter()
    
    def output(self):
        return luigi.LocalTarget(f"data/processed_{self.date}.txt")
    
    def run(self):
        # Process input files
        with self.output().open('w') as out_file:
            # Write processed data
            pass

class AggregateWordCounts(luigi.Task):
    date = luigi.DateParameter()
    
    def requires(self):
        return ProcessInputFiles(self.date)
    
    def output(self):
        return luigi.LocalTarget(f"data/counts_{self.date}.txt")
    
    def run(self):
        # Count words from input
        with self.input().open('r') as in_file, self.output().open('w') as out_file:
            # Process and write results
            pass
```

This structure allows Luigi to automatically determine the execution order and only run tasks that need to be run.

Sources: [doc/example_top_artists.rst:21-70](), [examples/pyspark_wc.py:17-52]()

## Integration Ecosystem

Luigi offers a rich ecosystem of integrations with various systems:

```mermaid
graph TD
    L["Luigi Core"] --> D["Database Integrations"]
    L --> C["Cloud Provider Integrations"]
    L --> B["Big Data Integrations"]
    L --> R["Remote Execution"]
    
    subgraph "Database Systems"
        D --> SQL["PostgreSQL/MySQL"]
        D --> RS["Redshift"]
        D --> BQ["BigQuery"]
    end
    
    subgraph "Cloud Providers"
        C --> AWS["AWS/S3"]
        C --> GCP["Google Cloud"]
        C --> AZ["Azure"]
    end
    
    subgraph "Big Data"
        B --> HD["Hadoop"]
        B --> SP["Spark"]
        B --> HI["Hive"]
    end
    
    subgraph "Remote Systems"
        R --> SSH["SSH"]
        R --> FTP["FTP/SFTP"]
    end
```

These integrations allow Luigi to work with:
- Various databases and data warehouses
- Cloud storage and compute services
- Big data processing frameworks
- Remote execution environments

This makes Luigi suitable for a wide range of data processing scenarios, from simple local file processing to complex distributed big data workflows.

Sources: [README.rst:64-75](), [setup.py:69-75]()

## Running Luigi

There are two main ways to run Luigi workflows:

1. **Command Line Interface**:
   ```
   luigi --module my_tasks MyTask --param1 value1 --param2 value2
   ```

2. **Programmatically**:
   ```python
   import luigi
   luigi.build([MyTask(param1='value1', param2='value2')], local_scheduler=True)
   ```

For production use, it's recommended to use the central scheduler (`luigid`) instead of the local scheduler:

```
# Start the central scheduler
luigid --background --pidfile /path/to/pidfile --logdir /path/to/logdir

# Run a task using the central scheduler
luigi --module my_tasks MyTask --param1 value1
```

The central scheduler provides a web interface at http://localhost:8082 by default, where you can monitor task progress and see the dependency graph.

Sources: [doc/central_scheduler.rst:23-35](), [doc/example_top_artists.rst:74-102]()

## Who Uses Luigi

Luigi was originally developed at Spotify to run thousands of tasks daily for recommendations, toplists, A/B test analysis, and other data processing needs. It has since been adopted by many other organizations including:

- Foursquare
- Stripe
- The Wall Street Journal
- Hotels.com
- Skyscanner
- And many more

These organizations use Luigi to orchestrate their data pipelines, ranging from small-scale data transformations to large-scale distributed processing jobs.

Sources: [README.rst:123-126](), [README.rst:132-198]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/pythonbuild.yml](.github/workflows/pythonbuild.yml)
- [README.rst](README.rst)
- [doc/configuration.rst](doc/configuration.rst)
- [luigi/__init__.py](luigi/__init__.py)
- [luigi/interface.py](luigi/interface.py)
- [luigi/notifications.py](luigi/notifications.py)
- [luigi/parameter.py](luigi/parameter.py)
- [luigi/scheduler.py](luigi/scheduler.py)
- [luigi/task.py](luigi/task.py)
- [luigi/worker.py](luigi/worker.py)
- [setup.py](setup.py)
- [test/notifications_test.py](test/notifications_test.py)
- [test/optional_parameter_test.py](test/optional_parameter_test.py)
- [test/parameter_test.py](test/parameter_test.py)
- [test/scheduler_api_test.py](test/scheduler_api_test.py)
- [test/scheduler_test.py](test/scheduler_test.py)
- [test/worker_test.py](test/worker_test.py)
- [tox.ini](tox.ini)

</details>



This document provides a high-level overview of Luigi's architecture, explaining how the core components interact to execute workflows. It covers the fundamental design of tasks, workers, and schedulers, along with the execution flow of a Luigi pipeline.

For information on how to use Luigi, see [Overview](#1). For detailed explanations of core concepts, see [Core Concepts](#2).

## Core Components

Luigi's architecture consists of several key components that work together to enable workflow management:

```mermaid
graph TD
    A["Task"] --- B["Parameter System"]
    A --- C["Target System"]
    A --- D["Worker"]
    D --- E["Scheduler"]
    E --- F["Visualization UI"]

    subgraph "Core Execution Components"
        A
        D
        E
    end

    subgraph "Configuration & I/O"
        B
        C
    end

    subgraph "Monitoring"
        F
    end
```

Sources: [luigi/worker.py:17-29](). [luigi/scheduler.py:17-22](). [luigi/task.py:17-21](). [luigi/parameter.py:17-21]().

### Task System

The `Task` class is the central building block in Luigi. It defines a unit of work through three key methods:

- `run()`: The actual computation performed by the task
- `requires()`: The dependencies that must be completed before this task can run
- `output()`: The target(s) this task produces
- `complete()`: Determines if the task is already complete

Tasks can have parameters which are defined as class attributes, using the Parameter class hierarchy.

Sources: [luigi/task.py:148-893](). [README.rst:40-48]().

### Parameter System

Parameters provide a configuration mechanism for tasks. They are defined at the class level and can be passed when instantiating tasks:

```mermaid
graph TD
    A["Parameter"] --> B["IntParameter"]
    A --> C["FloatParameter"]
    A --> D["BoolParameter"]
    A --> E["DateParameter"]
    A --> F["ListParameter"]
    A --> G["DictParameter"]
    A --> H["...Other Types"]
    
    I["Task"] --> A
```

Parameters handle parsing, serialization, and validation. They can be configured from the command line, configuration files, or at task instantiation.

Sources: [luigi/parameter.py:108-443](). [luigi/parameter.py:17-21]().

### Target System

Targets represent outputs of tasks. The base `Target` class defines an interface with key methods:

- `exists()`: Checks if the output already exists
- `open()`: Opens the target for reading/writing

Luigi provides various target implementations for different storage systems:

```mermaid
graph TD
    A["Target"] --> B["LocalTarget"]
    A --> C["S3Target"]
    A --> D["HDFSTarget"]
    A --> E["SQLAlchemyTarget"]
    A --> F["RedshiftTarget"]
    A --> G["...Other Targets"]
```

Sources: [luigi/target.py](). [README.rst:71-75]().

### Worker System

The `Worker` is responsible for executing tasks:

- Receives tasks from the client
- Communicates with the scheduler to check dependencies
- Executes tasks when their dependencies are met
- Reports task status to the scheduler

The worker manages a pool of running tasks and can limit the number of concurrent tasks using resources.

Sources: [luigi/worker.py:550-895](). [luigi/worker.py:17-29]().

### Scheduler System

The scheduler manages dependencies between tasks and coordinates workers:

- Tracks the status of all tasks (PENDING, RUNNING, FAILED, DONE)
- Determines which tasks can be run based on dependency status
- Assigns available tasks to workers
- Manages retry logic and failure handling
- Can run locally (in-process) or as a central server

Sources: [luigi/scheduler.py:667-3220](). [luigi/scheduler.py:17-22]().

## Task Execution Flow

The following diagram illustrates how tasks are processed in Luigi:

```mermaid
flowchart TD
    A["Client"] --> B["Task Definition"]
    B --> C{"Requires()"}
    C --> D["Dependencies"]
    D --> E{"Complete?"}
    E -->|"Yes"| F["Skip"]
    E -->|"No"| G["Run()"]
    G --> H["Output Targets"]
    H --> I{"Target.exists()?"}
    I -->|"Yes"| J["Mark Complete"]
    I -->|"No"| K["Mark Failed"]
    
    subgraph "Scheduler Operations"
        C
        E
        J
        K
    end
    
    subgraph "Worker Operations"
        G
        H
        I
    end
```

1. The client defines a task and submits it to a worker
2. The worker asks the scheduler if the task's dependencies are complete
3. If dependencies are met, the worker executes the task
4. After execution, the worker checks if the outputs exist
5. The task is marked complete if outputs exist, or failed otherwise

Sources: [luigi/worker.py:166-245](). [luigi/scheduler.py:709-742]().

## Scheduler Communication

When tasks are executed, there are two modes of operation for the scheduler:

```mermaid
graph TD
    A["luigi.build()"] --> B{"Use Central Scheduler?"}
    
    B -->|"No"| C["LocalScheduler"]
    B -->|"Yes"| D["RemoteScheduler"]
    
    D --> E["HTTP/RPC"]
    E --> F["luigid Server"]
    F --> G["Central Scheduler"]
    
    C --> H["In-process Scheduler"]
    
    G --> I["Task Execution"]
    H --> I
    
    I --> J["Worker"]
    J --> K["Task.run()"]
```

### Local Scheduler Mode

In local mode, the scheduler runs in the same process as the worker:

- Simpler setup, suitable for development and small workflows
- No central coordination between multiple workers
- No web interface for monitoring

### Central Scheduler Mode

In central mode, the scheduler runs as a separate service:

- Workers connect to the central scheduler via HTTP
- Enables coordination across multiple workers and machines
- Provides a web UI for monitoring workflow progress
- Preserves task history across worker restarts

Sources: [luigi/worker.py:23-24](). [luigi/interface.py:120-168](). [README.rst:81-92]().

## Worker Lifecycle and Task Processing

The worker follows this process when executing tasks:

1. Register task with scheduler via `add_task()`
2. Ask for work with `get_work()`
3. Execute task via `TaskProcess`
4. Report results back to scheduler

```mermaid
sequenceDiagram
    participant Client
    participant Worker
    participant Scheduler
    participant Task
    
    Client->>Worker: add(task)
    Worker->>Scheduler: add_task()
    Worker->>Scheduler: get_work()
    Scheduler-->>Worker: next task to run
    Worker->>Task: run()
    Task-->>Worker: execution result
    Worker->>Scheduler: add_task(status=DONE/FAILED)
```

The worker handles retries, timeouts, and resource management during execution.

Sources: [luigi/worker.py:550-895](). [luigi/worker.py:103-289]().

## Integration Ecosystem

Luigi provides integration with various systems, making it versatile for different workflow environments:

```mermaid
graph TD
    A["Luigi Core"] --> B["Database Integrations"]
    A --> C["Cloud Provider Integrations"]
    A --> D["Big Data Frameworks"]
    
    subgraph "Database Integrations"
        B --> B1["PostgreSQL"]
        B --> B2["MySQL"]
        B --> B3["Redshift"]
        B --> B4["BigQuery"]
    end
    
    subgraph "Cloud Provider Integrations"
        C --> C1["AWS/S3"]
        C --> C2["GCP"]
        C --> C3["Azure"]
    end
    
    subgraph "Big Data Frameworks"
        D --> D1["Hadoop"]
        D --> D2["Spark"]
        D --> D3["Hive"]
    end
```

These integrations allow Luigi to interact with different storage systems, databases, and compute frameworks.

Sources: [README.rst:49-62](). [setup.py:61-94]().

## Configuration System

Luigi uses a configuration system that allows settings to be defined in several ways:

1. Default values in code
2. Configuration files (luigi.cfg, luigi.toml)
3. Command line arguments
4. Environment variables

Configuration parameters control worker behavior, scheduler settings, logging, and more.

Sources: [luigi/configuration.py](). [doc/configuration.rst:1-62]().

## Summary

Luigi's architecture centers around Tasks, Workers, and Schedulers. Tasks define what work to do and their dependencies. Workers execute tasks when dependencies are met. The Scheduler coordinates the execution and tracks task status.

This design enables Luigi to handle complex dependencies between tasks, retry logic, and distributed execution, making it a powerful tool for data pipeline orchestration.

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/pythonbuild.yml](.github/workflows/pythonbuild.yml)
- [README.rst](README.rst)
- [RELEASE-PROCESS.rst](RELEASE-PROCESS.rst)
- [bin/luigid](bin/luigid)
- [luigi/__meta__.py](luigi/__meta__.py)
- [luigi/process.py](luigi/process.py)
- [setup.py](setup.py)
- [tox.ini](tox.ini)

</details>



This page provides a comprehensive guide for installing Luigi and setting up its scheduler component. For information on creating and running workflows after installation, see [Core Concepts](#2) and [Running Luigi](#3).

## Requirements

Luigi requires Python 3.7 or higher (tested up to Python 3.12). It works on UNIX/Linux, macOS, and Windows platforms.

Sources: [README.rst:21-22](). [tox.ini:2](), [setup.py:101-106]()

## Installation Methods

### Basic Installation

To install the latest stable version from PyPI:

```bash
pip install luigi
```

For TOML-based configuration support:

```bash
pip install luigi[toml]
```

For the latest development version:

```bash
pip install git+https://github.com/spotify/luigi.git
```

Sources: [README.rst:28-37](), [setup.py:92-93]()

### Optional Components

Luigi can be installed with additional optional components:

```bash
# For JSON schema validation
pip install luigi[jsonschema]

# For Prometheus metrics
pip install luigi[prometheus]

# For TOML configuration
pip install luigi[toml]
```

Sources: [setup.py:89-93]()

## Luigi Architecture Overview

Before setting up the scheduler, it's helpful to understand how Luigi's components interact:

### Luigi Components and Execution Models

```mermaid
flowchart TD
    subgraph "Client Side"
        A["User's Code"] --> B["luigi.build()"]
        C["luigi CLI"] --> B
    end
    
    B --> D{"Use Central\nScheduler?"}
    
    D -->|"No"| E["LocalScheduler"]
    D -->|"Yes"| F["RemoteScheduler\nClient"]
    
    subgraph "Server Side (optional)"
        G["luigid Process"] --> H["CentralScheduler"]
        H --> I["Visualization\nWeb UI"]
    end
    
    F --> G
    
    E --> J["Worker"]
    H --> J
    
    J --> K["Task Execution"]
```

This diagram shows the two main ways to run Luigi:
1. **Local mode**: Tasks run with a local scheduler (single process)
2. **Central scheduler mode**: Tasks connect to a central scheduler process (distributed)

Sources: [setup.py:80-85](), [process.py:77-126]()

## Setting Up the Scheduler

Luigi can be run with a local scheduler (default) or a central scheduler.

### Local Scheduler

The local scheduler runs in the same process as your tasks. This is the default mode when running tasks directly. No special setup is required - this is automatically used when you run Luigi tasks without specifying a central scheduler.

### Central Scheduler (luigid)

The central scheduler runs as a separate process and provides:
- Dependency resolution across multiple workflow runs
- Task execution visualization through a web UI
- Failure handling and retry logic

#### Starting the Central Scheduler

To start the central scheduler:

```bash
luigid
```

By default, this starts the scheduler on port 8082. Access the web UI at http://localhost:8082.

#### Scheduler Configuration Options

```bash
# Custom port
luigid --port 8083

# Bind to specific address
luigid --address 0.0.0.0

# Use unix socket instead of TCP
luigid --unix-socket /tmp/luigi.sock
```

Sources: [setup.py:82](), [process.py:77-126]()

### Running as a Daemon

For production environments, you can run the scheduler as a background daemon process:

```bash
luigid --background --pidfile /var/run/luigi/luigid.pid --logdir /var/log/luigi
```

The daemon process will:
- Write its PID to the specified pidfile
- Log to the specified directory
- Run in the background

Sources: [process.py:77-126]()

## Luigi Configuration

Luigi uses a configuration file to control its behavior. By default, it looks for configuration in:

1. `/etc/luigi/client.cfg`
2. `luigi.cfg` in the current working directory
3. `LUIGI_CONFIG_PATH` environment variable

### Basic Configuration Example

```ini
[core]
default-scheduler-host=localhost
default-scheduler-port=8082
parallel-scheduling=False
worker-keep-alive=True

[scheduler]
record-task-history=True
state-path=/var/lib/luigi-server/state.pickle

[worker]
keep-alive=True
ping-interval=20
wait-interval=20
max-reschedules=3
```

### TOML Configuration (Optional)

If you installed Luigi with TOML support, you can use TOML format for configuration:

```toml
[core]
default-scheduler-host = "localhost"
default-scheduler-port = 8082
parallel-scheduling = false
worker-keep-alive = true
```

Sources: [README.rst:32-33](), [setup.py:92-93]()

## Running Your First Task

After installation, you can verify Luigi is working by running a simple task:

```python
# hello_world.py
import luigi

class HelloWorldTask(luigi.Task):
    def requires(self):
        return None
    
    def output(self):
        return luigi.LocalTarget('hello_world.txt')
    
    def run(self):
        with self.output().open('w') as f:
            f.write('Hello World!')

if __name__ == '__main__':
    luigi.build([HelloWorldTask()], local_scheduler=True)
```

Run this with:

```bash
python hello_world.py
```

Or using the CLI:

```bash
luigi --module hello_world HelloWorldTask --local-scheduler
```

To run with the central scheduler (assuming it's running):

```bash
luigi --module hello_world HelloWorldTask
```

Sources: [setup.py:81]()

## Execution Environments

### Deployment Architecture

```mermaid
flowchart TD
    subgraph "Development Environment"
        A["Luigi Tasks"] --> B["Local Scheduler"]
        B --> C["Local Execution"]
    end
    
    subgraph "Production Environment"
        D["Luigi Tasks"] --> E["Central Scheduler\n(luigid)"]
        E --> F["Worker 1"]
        E --> G["Worker 2"]
        E --> H["Worker n"]
        E --> I["Web UI\n(Port 8082)"]
    end
    
    subgraph "Monitoring"
        I --> J["Task History"]
        I --> K["Dependency Graph"]
        I --> L["Failure Reports"]
    end
```

This diagram shows the typical deployment pattern, with local execution for development and distributed execution with the central scheduler for production.

Sources: [process.py:77-126](), [README.rst:77-86]()

## Troubleshooting

### Common Installation Issues

1. **Dependency Conflicts**: If you encounter dependency conflicts, consider using a virtual environment:
   ```bash
   python -m venv luigi-env
   source luigi-env/bin/activate  # On Windows: luigi-env\Scripts\activate
   pip install luigi
   ```

2. **Python Version Compatibility**: Ensure you're using Python 3.7 or higher.

3. **Windows-specific Issues**: On Windows, Luigi uses a different version of python-daemon.

### Common Scheduler Issues

1. **Port Already in Use**: If port 8082 is already in use, specify a different port with `--port`.

2. **Permission Issues**: When running as a daemon, ensure the process has write permissions for the pidfile and logdir locations.

3. **Connectivity Issues**: Make sure your firewall allows connections to the scheduler port.

Sources: [setup.py:44-47](), [process.py:77-126]()

## Next Steps

Now that you have Luigi installed and the scheduler set up, you can:

1. Learn about [Tasks & Parameters](#2.1) to design your workflows
2. Explore [Targets & Storage](#2.2) for handling data inputs and outputs
3. Study the [Command Line Interface](#3.1) for running tasks

Sources: [README.rst:40-62]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/central_scheduler.rst](doc/central_scheduler.rst)
- [doc/example_top_artists.rst](doc/example_top_artists.rst)
- [doc/execution_model.rst](doc/execution_model.rst)
- [doc/parameters.rst](doc/parameters.rst)
- [doc/tasks.rst](doc/tasks.rst)
- [doc/workflows.rst](doc/workflows.rst)
- [examples/pyspark_wc.py](examples/pyspark_wc.py)
- [luigi/__init__.py](luigi/__init__.py)
- [luigi/interface.py](luigi/interface.py)
- [luigi/parameter.py](luigi/parameter.py)
- [luigi/task.py](luigi/task.py)
- [test/optional_parameter_test.py](test/optional_parameter_test.py)
- [test/parameter_test.py](test/parameter_test.py)

</details>



This document explains the fundamental building blocks of Luigi, a Python-based workflow management system that helps you build and execute complex data pipelines. It covers the core abstractions that form Luigi's architecture and how they interact with each other. For information about running Luigi, see [Running Luigi](#3), and for integrations with external systems, see [Integrations](#4).

## Tasks

Tasks are the central abstraction in Luigi. A task represents a unit of work and is implemented as a Python class that inherits from `luigi.Task`. 

```mermaid
classDiagram
    class Task {
        requires() : List[Task]
        output() : Target
        run() : void
        complete() : bool
    }
    
    class ConcreteTask {
        param : Parameter
        requires() : List[Task]
        output() : Target
        run() : void
    }
    
    Task <|-- ConcreteTask
```

The key methods of a Task are:

- **requires()**: Defines dependencies on other tasks
- **output()**: Specifies one or more Target objects that this task creates
- **run()**: Contains the actual computation logic to be performed
- **complete()**: Determines if the task has already been completed (by default, checks if all outputs exist)

Example task implementation:

```python
class MyTask(luigi.Task):
    param = luigi.Parameter()
    
    def requires(self):
        return OtherTask(self.param)
        
    def output(self):
        return luigi.LocalTarget(f"output-{self.param}.txt")
        
    def run(self):
        with self.input().open('r') as infile, self.output().open('w') as outfile:
            # Process input and write to output
            outfile.write(infile.read().upper())
```

Tasks can be executed by running the `run()` method, but Luigi will only do this if:
1. The task's output doesn't already exist (based on the `complete()` method)
2. All dependencies (from `requires()`) have been satisfied

Sources: [luigi/task.py:148-193](). [luigi/task.py:589-645]()

## Parameters

Parameters are how tasks are parameterized and configured. They define the inputs needed for your task to run. Parameters are declared as class variables in your Task classes.

```mermaid
classDiagram
    class Parameter {
        parse(str) : Any
        serialize(Any) : str
        normalize(Any) : Any
    }
    
    class IntParameter
    class FloatParameter
    class DateParameter 
    class BoolParameter
    class ListParameter
    
    Parameter <|-- IntParameter
    Parameter <|-- FloatParameter
    Parameter <|-- DateParameter
    Parameter <|-- BoolParameter
    Parameter <|-- ListParameter
    
    class Task {
        param1 : Parameter
        param2 : IntParameter
    }
    
    Parameter -- Task
```

Luigi offers many parameter types:
- `Parameter` - Basic string parameter
- `IntParameter`, `FloatParameter` - Numeric types
- `BoolParameter` - Boolean values
- `DateParameter`, `DateIntervalParameter` - Date and time handling
- `ListParameter`, `TupleParameter`, `DictParameter` - Collection types
- And more specialized types

Parameters are resolved in the following order of decreasing priority:
1. Values passed to the constructor when instantiating the task
2. Command line arguments
3. Configuration file values
4. Default values specified in the parameter declaration

Example:
```python
class MyTask(luigi.Task):
    date = luigi.DateParameter(default=datetime.date.today())
    count = luigi.IntParameter(default=10)
    optional_value = luigi.OptionalParameter(default=None)
```

Sources: [luigi/parameter.py:107-157](), [luigi/parameter.py:677-773](), [luigi/parameter.py:17-22]()

## Targets

Targets represent the output of tasks. They are an abstraction for a file or data location that might not yet exist. The primary purpose of a Target is to determine if a task's output already exists through its `exists()` method.

```mermaid
classDiagram
    class Target {
        exists() : bool
    }
    
    class LocalTarget {
        path : str
        open(mode) : file
    }
    
    class HdfsTarget {
        path : str
        open(mode) : file
    }
    
    Target <|-- LocalTarget
    Target <|-- HdfsTarget
    
    class Task {
        output() : Target
    }
    
    Task --> Target : produces
```

Key concepts about Targets:
- Targets provide atomicity in file operations
- They abstract away the underlying storage system
- They provide a common interface for different storage types
- The `open()` method returns a file-like object for reading/writing

Common target implementations include:
- `LocalTarget` - For local filesystem
- `HdfsTarget` - For Hadoop distributed filesystem
- `S3Target` - For Amazon S3 storage
- Database targets for various databases

Luigi provides atomic write operations for targets, ensuring that tasks don't read partially-written outputs from other tasks.

Sources: [luigi/target.py](), [luigi/local_target.py]()

## Task Execution Flow

When running a task, Luigi follows a specific workflow to ensure proper execution and dependency management.

```mermaid
flowchart TD
    A["Start Task"] --> B{"Task.complete()?"}
    B -->|"Yes"| C["Skip (already done)"]
    B -->|"No"| D{"All dependencies\ncomplete?"}
    D -->|"No"| E["Run dependencies first"]
    E --> D
    D -->|"Yes"| F["Task.run()"]
    F --> G["Check outputs\nwere created"]
    G -->|"Yes"| H["Mark complete"]
    G -->|"No"| I["Mark failed"]
```

The execution flow follows these steps:
1. Check if the task is already complete (`complete()` method, which typically checks if output exists)
2. If not complete, check if all dependencies (from `requires()`) are satisfied
3. If dependencies are not satisfied, run those tasks first
4. Once dependencies are satisfied, run the task's `run()` method
5. Verify that the output was created

This execution model ensures that:
- Tasks are only run when necessary
- Dependencies are properly resolved
- The same task isn't run by multiple workers simultaneously (when using the central scheduler)

Sources: [luigi/worker.py](), [luigi/task.py:589-645]()

## Dependency Management

Tasks can depend on other tasks by returning them in the `requires()` method. Luigi automatically resolves these dependencies to determine the execution order.

```mermaid
flowchart LR
    A["Task A"] -->|"requires()"| B["Task B"]
    B -->|"requires()"| C["Task C"]
    B -->|"requires()"| D["Task D"]
    
    E["Scheduler"] -->|"resolves"| F["Execution Order:\nC, D, B, A"]
```

Dependencies can be expressed in several ways:
- A single task: `return TaskB()`
- A list of tasks: `return [TaskB(), TaskC()]`
- A dictionary of tasks: `return {'b': TaskB(), 'c': TaskC()}`
- Nested structures combining the above

When using dictionaries or other structures, the `input()` method returns the outputs of required tasks in the same structure:

```python
def requires(self):
    return {'data': DataTask(), 'model': ModelTask()}
    
def run(self):
    # Access inputs with the same structure as requires()
    with self.input()['data'].open('r') as data_file:
        # Process data_file
    with self.input()['model'].open('r') as model_file:
        # Process model_file
```

Luigi also supports dynamic dependencies through the use of yield statements in the `run()` method:

```python
def run(self):
    # Dynamically determine dependencies at runtime
    intermediate_task = yield FirstTask()
    # Process results from FirstTask
    final_result = yield SecondTask(param=intermediate_task.path)
    # Continue processing...
```

Sources: [luigi/task.py:633-646](), [luigi/task.py:668-677](), [luigi/task.py:778-822]()

## Parameter Values and Task Identity

Tasks are uniquely identified by their class name and the values of their significant parameters. This is important for dependency resolution and task deduplication.

```mermaid
flowchart TD
    A["Parameter Values"] --> B["Task Instantiation"]
    B --> C["Task Identity"]
    C --> D["Task Signature"]
    D --> E["Dependency Resolution"]
    
    F["Task.task_id"] --> C
    G["Parameter.significant"] --> D
```

Key concepts related to task identity:
- Parameters with `significant=True` (default) contribute to task identity
- Two tasks with the same class and parameter values are considered the same task
- The `task_id` property uniquely identifies a task instance
- Task instances are cached, so the same task (by identity) is only instantiated once

This identity system ensures that:
- Dependencies are correctly identified
- Duplicate work is avoided
- The scheduler can track task progress properly

Sources: [luigi/task.py:462-477](), [luigi/task.py:565-587]()

## Scheduler and Workers

The execution of tasks is coordinated by the Scheduler and performed by Workers.

```mermaid
flowchart TD
    A["luigi.build()"] --> B["Worker"]
    C["luigi CLI"] --> B
    
    B --> D{"Use Central\nScheduler?"}
    D -->|"Yes"| E["RemoteScheduler"]
    E -->|"HTTP/RPC"| F["luigid Server"]
    F --> G["Central Scheduler"]
    
    D -->|"No"| H["LocalScheduler"]
    
    G --> I["Task Execution"]
    H --> I
    
    I --> J["Worker.run()"]
    J --> K["Task.run()"]
```

There are two operational modes:
1. **Local Scheduler**: Simple, single-process execution suitable for development
2. **Central Scheduler**: Distributed execution with a web UI for monitoring

The central scheduler (`luigid`) provides:
- Locking to prevent the same task from running simultaneously in multiple processes
- Visualization of the workflow progress
- Task history (when configured)

Workers are responsible for:
- Task execution
- Handling failures
- Reporting progress back to the scheduler

Sources: [luigi/interface.py:120-132](), [luigi/interface.py:133-182](), [luigi/worker.py](), [luigi/scheduler.py]()

## Running Luigi Workflows

Luigi workflows can be executed in several ways:

1. **Command line interface**:
```bash
luigi MyTask --param-value xyz --local-scheduler
```

2. **Programmatically**:
```python
import luigi
luigi.build([MyTask(param='xyz')], local_scheduler=True)
```

For production use, it's recommended to use the central scheduler:
1. Start the scheduler: `luigid`
2. Run tasks: `luigi MyTask --param-value xyz`

Sources: [luigi/interface.py:192-218](), [luigi/interface.py:220-244]()

## Task Status and Visualization

When using the central scheduler, Luigi provides a web UI that shows the status of all tasks, their dependencies, and execution progress.

```mermaid
flowchart LR
    A["Task"] -->|"status_messages"| B["Scheduler"]
    A -->|"progress_percentage"| B
    A -->|"tracking_url"| B
    
    B --> C["Web UI"]
    
    D["Task.set_status_message()"] --> A
    E["Task.set_progress_percentage()"] --> A
    F["Task.set_tracking_url()"] --> A
```

Tasks can provide status updates during execution:
- `set_status_message()`: Updates the current status message
- `set_progress_percentage()`: Updates the progress bar (0-100%)
- `set_tracking_url()`: Sets a URL that links to an external monitoring system

These updates are displayed in the web UI, making it easier to monitor complex workflows.

Sources: [luigi/task.py:477-483]()

## Summary

Luigi's core concepts work together to create a powerful system for defining and executing complex data pipelines:

1. **Tasks** define units of work and their relationships
2. **Parameters** configure tasks and define their identity
3. **Targets** represent outputs and determine task completion
4. **Dependencies** establish the workflow structure
5. **Scheduler and Workers** manage task execution

Understanding these core concepts provides the foundation for building effective Luigi workflows for data processing and analytics.

---

# Page: Tasks & Parameters

# Tasks & Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luigi/__init__.py](luigi/__init__.py)
- [luigi/interface.py](luigi/interface.py)
- [luigi/parameter.py](luigi/parameter.py)
- [luigi/task.py](luigi/task.py)
- [luigi/util.py](luigi/util.py)
- [test/decorator_test.py](test/decorator_test.py)
- [test/optional_parameter_test.py](test/optional_parameter_test.py)
- [test/parameter_test.py](test/parameter_test.py)
- [test/util_test.py](test/util_test.py)

</details>



This page provides an in-depth explanation of tasks and parameters, the most fundamental building blocks of Luigi workflows. Tasks define the units of work in a pipeline, while parameters allow you to configure and parameterize their behavior. For information on how tasks are executed, see [Workers & Task Execution](#2.3). For information about task outputs, see [Targets & Storage](#2.2).

## What are Tasks?

A Task in Luigi represents a unit of work within a data pipeline. Tasks have dependencies on other tasks, produce outputs, and contain the core logic for data processing. 

```mermaid
graph TD
    subgraph "Luigi Task Structure"
        A["Task"] --- B["Parameters"]
        A --- C["Dependencies"]
        A --- D["Output Targets"]
        A --- E["Run Logic"]
        
        C -.-> F["Other Tasks"]
        E -.-> G["Process Data"]
        D -.-> H["Files, DB, etc."]
    end
```

Sources: [luigi/task.py:148-752]()

Every Luigi `Task` follows a similar workflow:

1. Check if the task's output already exists (is complete)
2. If not, ensure all dependencies are complete
3. Execute the task's `run()` method
4. Verify outputs exist after running

### Defining Tasks

To create a task, subclass `luigi.Task` and implement specific methods:

```mermaid
classDiagram
    class Task {
        +requires()
        +output()
        +run()
        +complete()
    }
    
    class MyTask {
        +param1: Parameter
        +param2: Parameter
        +requires()
        +output()
        +run()
    }
    
    Task <|-- MyTask
```

Sources: [luigi/task.py:148-167](), [luigi/task.py:589-605](), [luigi/task.py:616-646](), [luigi/task.py:668-694]()

The core methods of a Task are:

1. **`requires()`**: Returns other tasks that this task depends on
   - Can return a single task, a list of tasks, or a dictionary of tasks
   - Must complete before this task can run

2. **`output()`**: Specifies the target(s) this task generates
   - Returns a single target or a list of targets
   - Used to determine if a task is complete

3. **`run()`**: Contains the actual processing logic
   - Executed only if the task is not complete and all dependencies are met

4. **`complete()`**: Determines if the task needs to run
   - By default, checks if all output targets exist
   - Can be overridden for custom completion logic

Example of a simple task:

```python
class ProcessData(luigi.Task):
    date = luigi.DateParameter()
    
    def requires(self):
        return DownloadData(date=self.date)
    
    def output(self):
        return luigi.LocalTarget(f"processed_data_{self.date}.csv")
    
    def run(self):
        # Process the input data and write to output
        with self.input().open('r') as infile, self.output().open('w') as outfile:
            # ... processing logic ...
            pass
```

Sources: [luigi/task.py:616-646](), [luigi/task.py:668-694](), [luigi/task.py:589-605]()

## Parameters

Parameters allow you to configure tasks and make them reusable across different scenarios. They create a clean interface for task configuration and help determine task identity.

```mermaid
graph TD
    subgraph "Parameter System"
        P["Parameter"] --> P1["Value Access"]
        P --> P2["Task Identity"]
        P --> P3["Serialization"]
        P --> P4["CLI Integration"]
        
        P1 -.-> P1A["Access as task.param_name"]
        P2 -.-> P2A["Significant Parameters<br>Uniquely Identify Tasks"]
        P3 -.-> P3A["Convert to/from strings"]
        P4 -.-> P4A["Command Line Arguments"]
    end
```

Sources: [luigi/parameter.py:107-149]()

### Parameter Basics

Parameters in Luigi are defined as class attributes on Task classes. When you instantiate a task, the parameter values become instance attributes.

```python
class MyTask(luigi.Task):
    name = luigi.Parameter()
    count = luigi.IntParameter(default=1)
    
    def run(self):
        print(f"Name: {self.name}, Count: {self.count}")
        
# Usage:
task = MyTask(name="test")  # count will use default value 1
```

Sources: [luigi/parameter.py:107-135](), [luigi/task.py:464-477]()

### Parameter Types

Luigi provides many parameter types to handle different kinds of values:

```mermaid
classDiagram
    class Parameter {
        +default
        +description
        +significant
        +parse()
        +serialize()
    }
    
    Parameter <|-- IntParameter
    Parameter <|-- FloatParameter
    Parameter <|-- BoolParameter
    Parameter <|-- DateParameter
    Parameter <|-- DateIntervalParameter
    Parameter <|-- TimeDeltaParameter
    Parameter <|-- ListParameter
    Parameter <|-- DictParameter
    Parameter <|-- TupleParameter
    Parameter <|-- EnumParameter
    Parameter <|-- TaskParameter
    
    Parameter <|-- OptionalParameterMixin
    OptionalParameterMixin <|-- OptionalParameter
    OptionalParameterMixin <|-- OptionalIntParameter
    OptionalParameterMixin <|-- OptionalBoolParameter
```

Sources: [luigi/parameter.py:107-1025](), [luigi/__init__.py:37-46]()

Common parameter types include:

| Parameter Type | Description | Example |
|----------------|-------------|---------|
| `Parameter` | Basic string parameter | `name = luigi.Parameter(default="default_name")` |
| `IntParameter` | Integer values | `count = luigi.IntParameter(default=1)` |
| `FloatParameter` | Floating point values | `rate = luigi.FloatParameter(default=0.5)` |
| `BoolParameter` | Boolean values | `enabled = luigi.BoolParameter(default=False)` |
| `DateParameter` | Date values (YYYY-MM-DD) | `start_date = luigi.DateParameter()` |
| `DateTimeParameter` | Date and time values | `timestamp = luigi.DateHourParameter()` |
| `ListParameter` | List of values | `items = luigi.ListParameter(default=[])` |
| `DictParameter` | Dictionary of values | `config = luigi.DictParameter(default={})` |
| `EnumParameter` | Enumeration values | `priority = luigi.EnumParameter(enum=Priority)` |
| `TaskParameter` | Another task class | `task_type = luigi.TaskParameter()` |
| `OptionalParameter` | Parameters that can be None | `maybe = luigi.OptionalParameter()` |

Sources: [luigi/parameter.py:677-940](), [luigi/__init__.py:37-46](), [luigi/parameter.py:396-405]()

### Parameter Properties

When defining parameters, you can specify several properties:

```python
class MyTask(luigi.Task):
    name = luigi.Parameter(
        default="default_value",  # Default if not provided
        description="Description for help text",  # For documentation
        significant=True,  # Used for task identity
        visibility=luigi.parameter.ParameterVisibility.PUBLIC  # Visibility level
    )
```

Sources: [luigi/parameter.py:147-190](), [luigi/parameter.py:51-66]()

Important parameter properties include:

1. **`default`**: The default value if not specified
2. **`description`**: Documentation shown in command-line help
3. **`significant`**: Whether this parameter contributes to task identity
4. **`positional`**: Whether this parameter can be passed as a positional argument
5. **`visibility`**: Controls parameter visibility (PUBLIC, HIDDEN, PRIVATE)

### Parameter Resolution

When a parameter value needs to be determined, Luigi follows this resolution order:

1. Value explicitly passed when instantiating the task
2. Value from command line arguments
3. Value from configuration file
4. Default value specified in the parameter definition
5. If none of the above, throw `MissingParameterException`

Sources: [luigi/parameter.py:214-238](), [luigi/task.py:390-434]()

## Task Identity and Dependencies

Tasks in Luigi are uniquely identified by their task family (class name) and the values of their significant parameters. This is crucial for dependency resolution and avoiding duplicate work.

```mermaid
graph LR
    subgraph "Task Identity"
        A["Task Family<br>(Class Name)"] --- B["Significant Parameters"]
        A --- C["task_id"]
        B --- C
    end
```

Sources: [luigi/task.py:118-135](), [luigi/task.py:476-477]()

### Task Dependencies

Dependencies are defined in the `requires()` method, which can return:

- A single task instance
- A list of task instances
- A dictionary of task instances

```mermaid
graph TB
    A["ProcessTask"] --> B["ExtractTask"]
    A --> C["TransformTask"]
    C --> D["DownloadTask"]
    
    subgraph "Dependency Structure"
        A
        B
        C
        D
    end
```

Sources: [luigi/task.py:634-646](), [luigi/task.py:668-687]()

Example of dependency patterns:

```python
# Single dependency
def requires(self):
    return DownloadTask(date=self.date)

# Multiple dependencies as list
def requires(self):
    return [
        DownloadTask(date=self.date),
        PrepareTask(date=self.date)
    ]

# Multiple dependencies as dict
def requires(self):
    return {
        'data': DownloadTask(date=self.date),
        'config': ConfigTask()
    }
```

### Task Inputs

The `input()` method returns the outputs of all tasks returned by `requires()`. This creates a clear pipeline flow from dependencies to the current task.

```python
def input(self):
    return getpaths(self.requires())
```

Sources: [luigi/task.py:668-677]()

When using dictionary-based dependencies, the inputs maintain the same structure:

```python
# With dict-based dependencies
def requires(self):
    return {
        'data': DataTask(),
        'config': ConfigTask()
    }
    
def run(self):
    data_file = self.input()['data']  # Access by key
    config_file = self.input()['config']
```

## Task and Parameter Inheritance

Luigi provides decorators to simplify parameter inheritance between related tasks. This helps avoid parameter duplication while maintaining task identity.

```mermaid
flowchart TD
    subgraph "Parameter Inheritance"
        A["@inherits Decorator"] --> B["Copy parameters<br>from parent to child"]
        C["@requires Decorator"] --> B
        C --> D["Auto-implement<br>requires() method"]
        E["clone() Method"] --> F["Create task instance<br>with shared parameters"]
    end
```

Sources: [luigi/util.py:247-326](), [luigi/util.py:327-352]()

### The `@inherits` Decorator

The `@inherits` decorator copies parameters from one task to another without creating an inheritance relationship:

```python
class DownloadTask(luigi.Task):
    date = luigi.DateParameter()
    
@inherits(DownloadTask)
class ProcessTask(luigi.Task):
    # Inherits 'date' parameter from DownloadTask
    
    def requires(self):
        return self.clone(DownloadTask)  # Creates DownloadTask with same 'date'
```

Sources: [luigi/util.py:247-326](), [test/decorator_test.py:36-69]()

### The `@requires` Decorator

The `@requires` decorator builds on `@inherits` and also implements the `requires()` method automatically:

```python
class DownloadTask(luigi.Task):
    date = luigi.DateParameter()
    
@requires(DownloadTask)
class ProcessTask(luigi.Task):
    # Inherits 'date' parameter AND auto-implements requires()
    
    def run(self):
        # self.requires() already returns DownloadTask with matching parameters
        input_file = self.input()
        # ...
```

Sources: [luigi/util.py:327-352](), [test/decorator_test.py:246-267]()

The `@requires` decorator can also accept multiple tasks or named tasks:

```python
@requires(DownloadTask, PreprocessTask)
class CombineTask(luigi.Task):
    # Now requires() returns a list with both tasks
    
@requires(data=DownloadTask, metadata=MetadataTask)
class AnalyzeTask(luigi.Task):
    # Now requires() returns a dict with both tasks
```

Sources: [luigi/util.py:335-352](), [test/util_test.py:192-205]()

## Command Line Integration

Tasks and parameters are automatically integrated with Luigi's command line interface, allowing you to run tasks and specify parameters from the command line.

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Parameter Parsing"]
    B --> C["Task Instantiation"]
    C --> D["Task Execution"]
    
    A --> |"TaskName --param1 value1 --param2 value2"| B
```

Sources: [luigi/interface.py:132-182](), [luigi/cmdline_parser.py]()

Command line format:

```
luigi --module my_module MyTask --param1 value1 --param2 value2
```

When running multiple tasks that share parameters, you can specify the task class:

```
luigi --module my_module MyTask --param1 value1 --MyDependency-specific-param value2
```

Sources: [luigi/parameter.py:331-340]()

## Best Practices

1. **Make parameters meaningful**: Design parameters to make tasks reusable and configurable.

2. **Use `significant=False` for non-identifying parameters**: Parameters that don't affect task identity (like logging verbosity) should be marked as non-significant.

3. **Utilize inheritance helpers**: Use `@inherits` and `@requires` for cleaner dependency chains.

4. **Provide sensible defaults**: Use default values for parameters when possible to reduce verbosity.

5. **Use appropriate parameter types**: Choose specific parameter types (e.g., `DateParameter` instead of `Parameter`) for better validation and parsing.

6. **Consider parameter visibility**: Use `visibility` to control which parameters are exposed in interfaces.

Sources: [luigi/parameter.py:147-190](), [luigi/util.py:17-218]()

---

# Page: Targets & Storage

# Targets & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luigi/contrib/__init__.py](luigi/contrib/__init__.py)
- [luigi/contrib/ftp.py](luigi/contrib/ftp.py)
- [luigi/contrib/ssh.py](luigi/contrib/ssh.py)
- [luigi/contrib/webhdfs.py](luigi/contrib/webhdfs.py)
- [luigi/format.py](luigi/format.py)
- [luigi/local_target.py](luigi/local_target.py)
- [luigi/mock.py](luigi/mock.py)
- [luigi/target.py](luigi/target.py)
- [test/_test_ftp.py](test/_test_ftp.py)
- [test/contrib/cascading_test.py](test/contrib/cascading_test.py)
- [test/contrib/test_ssh.py](test/contrib/test_ssh.py)
- [test/local_target_test.py](test/local_target_test.py)
- [test/mock_test.py](test/mock_test.py)
- [test/target_test.py](test/target_test.py)
- [test/test_ssh.py](test/test_ssh.py)

</details>



This page explains the core concepts and architecture of Luigi's target and storage systems. Targets are a central abstraction in Luigi, representing output or input resources for tasks. The storage abstractions provide a consistent interface for operations across different storage systems, from local files to remote servers.

For information about how tasks produce and consume targets, see [Tasks & Parameters](#2.1).

## Overview

In Luigi, a `Target` represents a resource that a `Task` either produces as output or uses as input. The primary function of a target is to check if the resource exists, which helps Luigi determine whether a task needs to be executed. Targets also provide methods to read from and write to their underlying resources.

```mermaid
graph TD
    subgraph "Target System"
        Target["Target (Abstract)"]
        FST["FileSystemTarget (Abstract)"]
        LocalTarget
        MockTarget
        RemoteTarget
        
        Target --> FST
        FST --> LocalTarget
        FST --> MockTarget
        FST --> RemoteTarget
    end

    subgraph "FileSystem Abstraction"
        FS["FileSystem (Abstract)"]
        LocalFS["LocalFileSystem"]
        MockFS["MockFileSystem"]
        RemoteFS["RemoteFileSystem (SSH/FTP)"]
        
        FS --> LocalFS
        FS --> MockFS
        FS --> RemoteFS
    end

    FST --- FS
    LocalTarget --- LocalFS
    MockTarget --- MockFS
    RemoteTarget --- RemoteFS
```

Sources: [luigi/target.py:18-51](), [luigi/target.py:85-187](), [luigi/target.py:190-313]()

## Target System Architecture

The foundation of Luigi's storage system is the `Target` abstract base class. It defines the minimal interface that all targets must implement, primarily the `exists()` method which determines if the resource exists.

```mermaid
classDiagram
    class Target {
        <<abstract>>
        +exists() bool
    }
    
    class FileSystemTarget {
        <<abstract>>
        +path: str
        +fs: FileSystem
        +open(mode): file-like
        +exists(): bool
        +remove()
        +temporary_path()
    }
    
    class LocalTarget {
        +format: Format
        +is_tmp: bool
        +makedirs()
        +move(new_path)
        +copy(new_path)
        +remove()
    }
    
    class MockTarget {
        +format: Format
        +_mirror_on_stderr: bool
    }
    
    class RemoteTarget {
        +format: Format
        +host: str
        +put(local_path)
        +get(local_path)
    }
    
    Target <|-- FileSystemTarget
    FileSystemTarget <|-- LocalTarget
    FileSystemTarget <|-- MockTarget
    FileSystemTarget <|-- RemoteTarget
```

The `FileSystemTarget` is an abstract subclass of `Target` that provides a base implementation for targets backed by a file system. It delegates operations like `exists()` and `remove()` to an associated `FileSystem` object.

Various concrete implementations extend `FileSystemTarget` to provide specific functionality:
- `LocalTarget`: Works with files on the local file system
- `MockTarget`: Stores data in memory, useful for testing
- `RemoteTarget`: Interfaces with remote files via protocols like SSH or FTP

Sources: [luigi/target.py:34-51](), [luigi/target.py:190-313](), [luigi/local_target.py:131-190](), [luigi/mock.py:102-181](), [luigi/contrib/ssh.py:315-354](), [luigi/contrib/ftp.py:367-444]()

## FileSystem Abstractions

The `FileSystem` abstract class defines operations that can be performed on file systems. This abstraction allows Luigi to work with different storage backends through a consistent interface.

```mermaid
classDiagram
    class FileSystem {
        <<abstract>>
        +exists(path): bool
        +remove(path, recursive=True)
        +mkdir(path, parents=True, raise_if_exists=False)
        +isdir(path): bool
        +listdir(path): iterable
        +move(path, dest)
        +rename_dont_move(path, dest)
        +copy(path, dest)
    }
    
    class LocalFileSystem {
        +copy(old_path, new_path)
        +exists(path): bool
        +mkdir(path, parents, raise_if_exists)
        +isdir(path): bool
        +listdir(path): iterable
        +remove(path, recursive)
        +move(old_path, new_path)
    }
    
    class MockFileSystem {
        +_data: dict
        +copy(path, dest)
        +get_all_data(): dict
        +get_data(fn)
        +exists(path): bool
        +remove(path, recursive)
        +move(path, dest)
        +listdir(path): list
        +isdir(path): bool
        +mkdir(path, parents, raise_if_exists)
        +clear()
    }
    
    class RemoteFileSystem {
        +host: str
        +remote_context: RemoteContext
        +exists(path): bool
        +listdir(path): list
        +isdir(path): bool
        +remove(path, recursive)
        +mkdir(path, parents, raise_if_exists)
        +put(local_path, path)
        +get(path, local_path)
    }
    
    FileSystem <|-- LocalFileSystem
    FileSystem <|-- MockFileSystem
    FileSystem <|-- RemoteFileSystem
```

Common operations provided by the `FileSystem` interface include:
- `exists(path)`: Check if a file or directory exists
- `remove(path, recursive)`: Remove a file or directory
- `mkdir(path, parents, raise_if_exists)`: Create a directory
- `listdir(path)`: List files in a directory
- `move(path, dest)`: Move a file or directory
- `copy(path, dest)`: Copy a file or directory

Sources: [luigi/target.py:85-187](), [luigi/local_target.py:46-130](), [luigi/mock.py:32-100](), [luigi/contrib/ssh.py:158-196](), [luigi/contrib/ftp.py:46-339]()

## Target Implementations

### LocalTarget

`LocalTarget` is the most basic target implementation, working with files on the local file system.

```python
# Creating and writing to a LocalTarget
target = LocalTarget('/path/to/file.txt')
with target.open('w') as f:
    f.write('Hello, Luigi!')

# Reading from a LocalTarget
with target.open('r') as f:
    content = f.read()
```

### MockTarget

`MockTarget` stores data in memory instead of disk, making it ideal for unit testing workflows without file I/O.

```python
# Using MockTarget for testing
mock_target = MockTarget('test_file')
with mock_target.open('w') as f:
    f.write('Test data')

# Verify data was written
assert mock_target.exists()
with mock_target.open('r') as f:
    assert f.read() == 'Test data'
```

### Remote Targets

Luigi provides targets for working with remote storage systems:

1. **SSH Remote Target**:
```python
# Using SSH RemoteTarget
target = RemoteTarget('/remote/path/file.txt', host='example.com', username='user')
with target.open('w') as f:
    f.write('Remote data')

# Download the file locally
target.get('/local/path/file.txt')
```

2. **FTP Remote Target**:
```python
# Using FTP RemoteTarget
target = RemoteTarget('/remote/path/file.txt', host='ftp.example.com', 
                      username='user', password='password')
with target.open('w') as f:
    f.write('FTP data')

# Upload a local file
target.put('/local/path/file.txt')
```

Sources: [luigi/local_target.py:131-190](), [luigi/mock.py:102-181](), [luigi/contrib/ssh.py:315-354](), [luigi/contrib/ftp.py:367-444]()

## Format System

The format system in Luigi provides abstractions for reading and writing data in different formats. It separates the concerns of storage location (target) from the data format.

```mermaid
graph TD
    subgraph "Format Hierarchy"
        Format["Format (Abstract)"]
        TextFormat["TextFormat"]
        GzipFormat["GzipFormat"] 
        Bzip2Format["Bzip2Format"]
        NopFormat["NopFormat (Raw bytes)"]
        ChainFormat["ChainFormat (Composition)"]
        
        Format --> TextFormat
        Format --> GzipFormat
        Format --> Bzip2Format
        Format --> NopFormat
        Format --> ChainFormat
    end

    subgraph "Format Instances"
        UTF8["UTF8"]
        Text["Text"]
        Gzip["Gzip"]
        Bzip2["Bzip2"]
        SysNewLine["SysNewLine"]
        
        TextFormat --> UTF8
        TextFormat --> Text
        GzipFormat --> Gzip
        Bzip2Format --> Bzip2 
        NopFormat --> Nop["Nop"]
    end
    
    Target --> |"used with"| Format
```

The format system consists of:
1. **Base Format Class**: Defines `pipe_reader()` and `pipe_writer()` methods
2. **Format Implementations**: TextFormat, GzipFormat, Bzip2Format, etc.
3. **Format Chaining**: Combining formats using the `>>` operator

Example of using formats with targets:

```python
# Using text format (default)
text_target = LocalTarget('file.txt')

# Using gzip compression
gzip_target = LocalTarget('file.txt.gz', format=luigi.format.Gzip)

# Chaining formats (UTF8 text with gzip compression)
chained_target = LocalTarget('file.txt.gz', format=luigi.format.UTF8 >> luigi.format.Gzip)
```

Sources: [luigi/format.py:341-515](), [luigi/target.py:190-242]()

## Atomic File Operations

Luigi uses atomic file operations to ensure that targets are only marked as complete when they are fully written. This is crucial for avoiding race conditions in workflows.

```mermaid
sequenceDiagram
    participant Task
    participant Target
    participant TempFile
    participant FileSystem
    
    Task->>Target: open('w')
    Target->>TempFile: create temporary file
    TempFile-->>Task: file handle
    
    Task->>TempFile: write data
    Task->>TempFile: close()
    
    TempFile->>FileSystem: move to final destination
    FileSystem-->>Target: file now exists at target path
    Target-->>Task: operation complete
```

The process works as follows:
1. When a target is opened for writing, a temporary file is created
2. Data is written to the temporary file
3. When the file is closed, it is atomically moved to the final destination
4. If an error occurs, the temporary file is deleted and the original is unchanged

This ensures that:
- Other tasks never see partially written files
- Either the entire write operation succeeds or it fails completely

Different target implementations have different ways of achieving atomicity:
- `LocalTarget`: Uses `os.replace()` for atomic moves
- `RemoteTarget` (SSH): Uses temporary files and `mv` command
- `RemoteTarget` (FTP): Uses temporary files and FTP rename operations

Sources: [luigi/target.py:265-313](), [luigi/local_target.py:34-45](), [luigi/contrib/ssh.py:276-313](), [luigi/contrib/ftp.py:342-364]()

## Best Practices

### Choosing the Right Target

| Target Type | Use Case | Advantages | Limitations |
|-------------|----------|------------|------------|
| LocalTarget | Local file processing | Simple, efficient | Limited to local file system |
| MockTarget | Unit testing | No disk I/O, faster tests | In-memory only, not for production |
| RemoteTarget (SSH) | Remote server access | Secure, widely supported | Requires SSH access |
| RemoteTarget (FTP) | Legacy systems, simple transfers | Widely supported | Less secure, limited features |

### Working with Formats

1. **Use appropriate formats** for your data:
   - Text formats for human-readable data
   - Compression formats for large files
   - Specialized formats for specific data types

2. **Chain formats** to combine their benefits:
   ```python
   target = LocalTarget('data.csv.gz', format=luigi.format.UTF8 >> luigi.format.Gzip)
   ```

3. **Take advantage of atomicity** for reliable workflows:
   ```python
   with target.temporary_path() as temp_output_path:
       # External command that writes to the temp path
       subprocess.run(['process_data', '--output', temp_output_path])
       # On successful completion, file is automatically moved to final location
   ```

Sources: [luigi/target.py:265-313](), [luigi/format.py:354-395]()

---

# Page: Workers & Task Execution

# Workers & Task Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/configuration.rst](doc/configuration.rst)
- [examples/execution_summary_example.py](examples/execution_summary_example.py)
- [examples/per_task_retry_policy.py](examples/per_task_retry_policy.py)
- [luigi/execution_summary.py](luigi/execution_summary.py)
- [luigi/lock.py](luigi/lock.py)
- [luigi/notifications.py](luigi/notifications.py)
- [luigi/retcodes.py](luigi/retcodes.py)
- [luigi/worker.py](luigi/worker.py)
- [test/execution_summary_test.py](test/execution_summary_test.py)
- [test/lock_test.py](test/lock_test.py)
- [test/notifications_test.py](test/notifications_test.py)
- [test/retcodes_test.py](test/retcodes_test.py)
- [test/worker_test.py](test/worker_test.py)

</details>



This document explains how Luigi executes tasks using Workers. Workers are responsible for running tasks, managing their lifecycle, handling failures, and communicating with the scheduler. These processes form the core execution layer of Luigi's workflow system.

For information about task definitions and parameters, see [Tasks & Parameters](#2.1).
For information about scheduler operations, see [Scheduler](#2.4).

## Worker Architecture

The worker system in Luigi consists of several components that work together to execute tasks efficiently:

**Worker Component Architecture**
```mermaid
graph TD
    Worker["Worker"] --> KAT["KeepAliveThread"]
    Worker --> TaskProc["TaskProcess"]
    Worker --> TSR["TaskStatusReporter"]
    
    KAT <-.-> Scheduler["Scheduler"]
    Worker <-.-> Scheduler
    
    TaskProc --> TaskRun["Task.run()"]
    TSR --> Scheduler
    
    Worker --> SPPool["SingleProcessPool"]
    Worker --> MPPool["Multiprocessing.Pool"]
    
    SPPool -.-> TaskProc
    MPPool -.-> TaskProc
    
    Worker --> TaskCache["Task Completion Cache"]
    TaskCache -.-> TaskProc
```

**Key Components:**

1. **Worker** - The main class that coordinates task execution, communicates with the scheduler, and manages task processes. It's responsible for adding tasks, checking dependencies, and initiating task execution.

2. **TaskProcess** - Wraps task execution in separate processes for isolation. This handles running a task's `run()` method and capturing its output, exceptions, and status.

3. **TaskStatusReporter** - Reports task status information to the scheduler, including progress updates, tracking URLs, and status messages.

4. **KeepAliveThread** - Periodically pings the scheduler to indicate the worker is still alive and processes RPC messages.

5. **Execution Pools** - Tasks can be executed using either a `SingleProcessPool` (in-process execution) or `MultiprocessingPool` (separate processes).

Sources: [luigi/worker.py:550-661](). [luigi/worker.py:103-290](). [luigi/worker.py:312-342](). [luigi/worker.py:510-544]()

## Task Execution Flow

When the worker executes tasks, it follows a structured workflow:

**Task Execution Workflow**
```mermaid
sequenceDiagram
    participant Client
    participant Worker
    participant Scheduler
    participant TaskProcess
    participant Task
    
    Client->>Worker: add(task)
    Worker->>Worker: validate_task
    Worker->>Worker: check dependencies
    Worker->>Scheduler: add_task
    
    loop Until all tasks done
        Worker->>Scheduler: get_work
        Scheduler-->>Worker: next task to run
        
        Worker->>TaskProcess: create process
        TaskProcess->>Task: run()
        
        alt Task succeeds
            Task-->>TaskProcess: complete
            TaskProcess-->>Worker: DONE status
            Worker->>Scheduler: mark task complete
        else Task fails
            Task-->>TaskProcess: exception
            TaskProcess-->>Worker: FAILED status
            Worker->>Scheduler: mark task failed
        end
    end
```

The execution process follows these steps:

1. **Task Addition** (`add` method) - Validates the task and checks its dependencies recursively.
   
2. **Dependency Resolution** - The worker ensures all dependencies are complete before a task is executed.
   
3. **Task Execution** - When a task is ready, the worker creates a `TaskProcess` to run it, potentially in a separate process.
   
4. **Result Processing** - The worker processes the result (success, failure, new dependencies) and updates the scheduler.

5. **Scheduler Communication** - Throughout execution, the worker communicates with the scheduler to get new work and report task status.

Sources: [luigi/worker.py:780-824](). [luigi/worker.py:840-909](). [luigi/worker.py:166-245]()

## Concurrency Models

Luigi supports different concurrency models for task execution:

**Worker Concurrency Options**
```mermaid
graph TD
    Worker["Worker Class"] --> ConcurrencyMode{"Concurrency Mode"}
    
    ConcurrencyMode -->|"worker_processes > 1"| MPMode["Multiprocessing Mode"]
    ConcurrencyMode -->|"worker_processes = 1 and\nforce_multiprocessing = false"| SPMode["Single Process Mode"]
    ConcurrencyMode -->|"worker_processes = 1 and\nforce_multiprocessing = true"| MPMode
    
    MPMode --> TaskIsolation["Process Isolation"]
    MPMode --> Parallelism["Parallel Execution"]
    MPMode --> TimeoutEnforcement["Timeout Enforcement"]
    
    SPMode --> SimplerExecution["Simpler Execution"]
    SPMode --> LessOverhead["Less Overhead"]
    SPMode --> NoProcessBoundary["No Process Boundary"]
```

**Concurrency Details:**

1. **Single Process Mode** - When `worker_processes=1` and `force_multiprocessing=False`, tasks run in the same process as the worker. This is simpler but provides less isolation.

2. **Multiprocessing Mode** - When `worker_processes>1` or `force_multiprocessing=True`, tasks run in separate processes. This provides better isolation and can utilize multiple cores.

3. **Process Control** - `TaskProcess` manages task execution, captures output and exceptions, and can enforce timeouts when running in multiprocessing mode.

Sources: [luigi/worker.py:369-383](). [luigi/worker.py:564-572](). [luigi/worker.py:494-497]()

## Worker Configuration

The worker's behavior can be extensively customized through configuration:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `id` | Worker identifier | Auto-generated |
| `ping_interval` | How often to ping the scheduler (seconds) | 1.0 |
| `keep_alive` | Keep worker alive when idle | False |
| `count_uniques` | Keep alive only for unique pending tasks | False |
| `count_last_scheduled` | Keep alive only for tasks it last scheduled | False |
| `wait_interval` | Time between scheduler polling (seconds) | 1.0 |
| `wait_jitter` | Random wait time added to prevent stampedes | 5.0 |
| `max_keep_alive_idle_duration` | Maximum time to keep worker alive while idle | 0 (indefinite) |
| `max_reschedules` | Maximum number of automatic task reschedules | 1 |
| `timeout` | Default task timeout in seconds (0 = no timeout) | 0 |
| `task_limit` | Maximum number of tasks to schedule per invocation | None |
| `retry_external_tasks` | Retry incomplete external tasks during execution | False |
| `send_failure_email` | Send emails on task failures | True |
| `check_unfulfilled_deps` | Verify dependencies before running tasks | True |
| `check_complete_on_run` | Verify outputs exist after task runs | False |
| `force_multiprocessing` | Use multiprocessing even with 1 worker | False |
| `cache_task_completion` | Cache task completion check results | False |

These settings can be configured through Luigi's configuration system in `luigi.cfg` or command-line parameters.

Sources: [luigi/worker.py:447-508](). [doc/configuration.rst:244-367]()

## Task Lifecycle and Status Management

Tasks move through different states during execution, with the worker managing these transitions:

**Task Lifecycle States**
```mermaid
stateDiagram-v2
    [*] --> PENDING: Task added
    PENDING --> RUNNING: Worker starts task
    RUNNING --> DONE: Task completes successfully
    RUNNING --> FAILED: Task raises exception
    FAILED --> PENDING: Retry (if allowed)
    FAILED --> DISABLED: Max retries exceeded
    PENDING --> DISABLED: Scheduler disables task
```

**Status Management Features:**

1. **Status Reporting** - The `TaskStatusReporter` reports task status to the scheduler, including:
   - Progress percentage updates (`update_progress_percentage`)
   - Status messages (`update_status_message`)
   - Tracking URLs for external systems (`update_tracking_url`)

2. **Error Handling** - Worker handles task failures by:
   - Capturing exceptions and stack traces
   - Sending notifications (e.g., emails) based on configuration
   - Logging error details for debugging
   - Implementing automatic retry logic

3. **Status Tracking** - The worker maintains information about:
   - Running tasks
   - Failed tasks
   - Completed tasks
   - Tasks pending execution

Sources: [luigi/worker.py:312-342](). [luigi/worker.py:702-756](). [luigi/worker.py:246-250](). [luigi/notifications.py:368-441]()

## Keep-Alive Mechanism

The keep-alive system maintains communication between the worker and scheduler:

**Keep-Alive Process Flow**
```mermaid
sequenceDiagram
    participant Worker
    participant KeepAliveThread
    participant Scheduler
    
    Worker->>KeepAliveThread: start()
    
    loop Until worker stops
        KeepAliveThread->>Scheduler: ping(worker_id)
        Scheduler-->>KeepAliveThread: response with RPC messages
        
        alt Has RPC messages
            KeepAliveThread->>Worker: process RPC messages
        end
        
        KeepAliveThread->>KeepAliveThread: wait(ping_interval)
    end
    
    Worker->>KeepAliveThread: stop()
```

**Key Features:**

1. **Regular Pings** - The worker sends regular pings to the scheduler, with frequency controlled by `ping_interval`.

2. **RPC Messages** - The ping response can contain RPC messages from the scheduler for the worker to process.

3. **Worker Longevity Policies** - Workers can be configured to stay alive based on different criteria:
   - `keep_alive`: Keeps the worker alive even when idle
   - `count_uniques`: Keeps alive only if the worker has unique pending tasks
   - `count_last_scheduled`: Keeps alive only for tasks this worker last scheduled

4. **Maximum Idle Time** - `max_keep_alive_idle_duration` can limit how long a worker stays alive while idle.

Sources: [luigi/worker.py:510-544](). [luigi/worker.py:450-464]()

## Dynamic Dependencies

Luigi supports dynamic dependencies, where tasks can yield new dependencies during execution:

**Dynamic Dependencies Process**
```mermaid
graph TD
    TaskRun["Task.run()"] --> YieldDeps["Yield dependencies"]
    YieldDeps --> CheckComplete["Check if dependencies complete"]
    
    CheckComplete -->|"Not complete"| AddToPending["Add to pending tasks"]
    AddToPending --> ReturnDeps["Return new dependencies"]
    ReturnDeps --> Reschedule["Reschedule task after deps complete"]
    
    CheckComplete -->|"Complete"| ContinueTask["Continue task execution"]
    ContinueTask --> YieldMore["Yield more dependencies or finish"]
```

**How Dynamic Dependencies Work:**

1. **Generator Tasks** - A task's `run()` method can be implemented as a generator that yields dependencies.

2. **Dependency Checking** - When a task yields dependencies, Luigi checks if they're complete:
   - If complete: Task execution continues
   - If not complete: Dependencies are scheduled, and the task is paused until they complete

3. **Custom Completion Logic** - Tasks can provide custom completion functions for checking requirements.

4. **Dependency Management** - Dynamic dependencies are tracked and added to the dependency graph, ensuring proper execution order.

Sources: [luigi/worker.py:137-165](). [worker_test.py:60-100]()

## Error Handling and Notifications

Luigi provides comprehensive error handling and notification capabilities:

1. **Exception Handling** - The worker captures task exceptions and converts them to appropriate statuses.

2. **Retry Logic** - Failed tasks can be automatically retried based on the task's `retry_count` setting and the worker's `max_reschedules` configuration.

3. **Email Notifications** - Workers can send email notifications for:
   - Task failures
   - Scheduling errors
   - Framework errors

4. **Customizable Formats** - Notifications can be formatted as plain text or HTML, and can be sent via:
   - SMTP
   - SendGrid
   - Amazon SES
   - Amazon SNS

5. **Execution Summary** - After a workflow finishes, Luigi generates an execution summary showing the status of all tasks, making it easier to diagnose issues.

Sources: [luigi/worker.py:725-764](). [luigi/notifications.py:368-441](). [luigi/execution_summary.py:31-186]()

## Resource Management

Luigi supports resource constraints to limit concurrent execution of resource-intensive tasks:

**Resource Management Flow**
```mermaid
graph TD
    TaskAddition["Task Addition"] --> ResourceCheck["Check resource requirements"]
    ResourceCheck --> Available{"Resources available?"}
    
    Available -->|"Yes"| AcquireResources["Acquire resources"]
    AcquireResources --> RunTask["Run task"]
    RunTask --> ReleaseResources["Release resources"]
    
    Available -->|"No"| Pending["Mark as pending"]
    Pending --> WaitForResources["Wait for resources"]
    WaitForResources --> ResourceCheck
    
    RunTask --> DecreaseResources["Optionally decrease\nresource usage"]
```

**Resource Management Features:**

1. **Resource Declaration** - Tasks can declare resource requirements through the `resources` property.

2. **Resource Tracking** - The scheduler tracks resource usage across all workers to prevent oversubscription.

3. **Dynamic Resource Adjustment** - Tasks can decrease their resource usage during execution with `decrease_running_resources()`.

4. **Resource Configuration** - System-wide resource limits can be configured in the `[resources]` section of the configuration file.

Sources: [luigi/worker.py:339-340](). [doc/configuration.rst:663-680]()

## Execution Summary

After task execution, Luigi provides an execution summary showing the status of all tasks:

1. **Task Status Grouping** - Tasks are grouped by status (completed, failed, pending, etc.).

2. **Detailed Analysis** - The summary shows why tasks failed or remained pending.

3. **Task Counts** - Summary includes counts of tasks in each state.

4. **Overall Progress** - Indicates whether the workflow was successful or had issues.

The execution summary helps users quickly understand the outcome of complex workflows and diagnose issues.

Sources: [luigi/execution_summary.py:31-186](). [test/execution_summary_test.py:29-547]()

## Locking Mechanism

Luigi provides a locking mechanism to prevent multiple instances of the same workflow from running simultaneously:

1. **Process-Based Locks** - Uses PID files to track running processes.

2. **Command-Line Identification** - Locks are based on the command line, so identical commands are prevented from running simultaneously.

3. **Lock Acquisition** - The `acquire_for` function attempts to acquire a lock, returning status indicating success or failure.

4. **Lock Removal** - Locks are automatically removed when processes complete or fail.

Sources: [luigi/lock.py:17-161](). [test/lock_test.py:32-167]()

## Return Codes

Luigi can be configured to return specific exit codes for different execution outcomes:

| Return Code | Description | Default |
|-------------|-------------|---------|
| `already_running` | When the task is already being run | 10 |
| `missing_data` | When external dependencies are missing | 20 |
| `not_run` | When task isn't granted run permission | 25 |
| `task_failed` | When a task's run method fails | 30 |
| `scheduling_error` | When task scheduling fails | 35 |
| `unhandled_exception` | For internal Luigi errors | 40 |

These return codes help with programmatically determining workflow outcomes.

Sources: [luigi/retcodes.py:17-109](). [test/retcodes_test.py:24-192]()

## Summary

Luigi's worker system provides a robust framework for task execution with features for process isolation, resource management, error handling, and dynamic dependencies. Understanding the worker system is crucial for optimizing Luigi workflows and troubleshooting execution issues.

The key strengths of Luigi's worker system include:

1. **Flexibility** - Supports different concurrency models and execution strategies
2. **Resilience** - Handles failures gracefully with retry mechanisms
3. **Extensibility** - Configurable for different operational requirements
4. **Visibility** - Provides detailed execution summaries and status reporting

For practical examples of worker configurations and behaviors, see the execution summary example and retry policy example included in the Luigi codebase.

Sources: [examples/execution_summary_example.py:1-118](). [examples/per_task_retry_policy.py:1-160]()

---

# Page: Scheduler

# Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/central_scheduler.rst](doc/central_scheduler.rst)
- [doc/example_top_artists.rst](doc/example_top_artists.rst)
- [doc/execution_model.rst](doc/execution_model.rst)
- [doc/parameters.rst](doc/parameters.rst)
- [doc/tasks.rst](doc/tasks.rst)
- [doc/workflows.rst](doc/workflows.rst)
- [examples/pyspark_wc.py](examples/pyspark_wc.py)
- [luigi/cmdline.py](luigi/cmdline.py)
- [luigi/rpc.py](luigi/rpc.py)
- [luigi/scheduler.py](luigi/scheduler.py)
- [luigi/server.py](luigi/server.py)
- [test/remote_scheduler_test.py](test/remote_scheduler_test.py)
- [test/rpc_test.py](test/rpc_test.py)
- [test/scheduler_api_test.py](test/scheduler_api_test.py)
- [test/scheduler_test.py](test/scheduler_test.py)
- [test/server_test.py](test/server_test.py)

</details>



The Luigi Scheduler is the central component responsible for orchestrating task execution and managing dependencies in Luigi workflows. It tracks task statuses, assigns tasks to workers, handles resource allocation, and ensures that tasks are executed in the correct order according to their dependencies. This document provides a comprehensive explanation of the scheduler architecture, task lifecycle, and how it interacts with workers.

For information about task definition and creation, see [Tasks & Parameters](#2.1). For information about executing tasks, see [Workers & Task Execution](#2.3).

## 1. Scheduler Overview

The scheduler is the brain of Luigi's execution model. It decides which tasks should run when, tracks their execution state, and manages dependencies between them. While tasks define the "what" of your workflow, the scheduler handles the "when" and "how" of task execution.

Luigi offers two modes of operation:

1. **Local Scheduler Mode**: Simple, single-process mode where the scheduler runs in the same process as the worker.
2. **Central Scheduler Mode**: Distributed mode where a central scheduler server (`luigid`) coordinates multiple workers, potentially across different machines.

```mermaid
flowchart TD
    subgraph "Scheduler Architecture"
        A["Central Scheduler"] --- B["Task State Management"]
        A --- C["Dependency Resolution"]
        A --- D["Resource Allocation"] 
        A --- E["Worker Tracking"]
        A --- F["Task Assignment"]
    end
```

Sources: [luigi/scheduler.py:667-699](). This diagram shows the main responsibilities of the Luigi Scheduler.

## 2. Scheduler Architecture

The heart of Luigi's scheduler is the `Scheduler` class, which works with several supporting components:

```mermaid
classDiagram
    class Scheduler {
      +SimpleTaskState _state
      +Task _make_task()
      +get_work()
      +add_task()
      +update_resources()
      +prune()
    }
    
    class SimpleTaskState {
      +dict _tasks
      +dict _status_tasks
      +dict _active_workers
      +add_task()
      +set_status()
      +get_active_tasks()
    }
    
    class Task {
      +id: String
      +status: String
      +deps: Set
      +resources: Dict
      +priority: Int
      +runnable: Boolean
    }
    
    class Worker {
      +id: String
      +last_active: Timestamp
      +tasks: Set
      +update()
      +add_info()
    }
    
    Scheduler "1" --> "1" SimpleTaskState: uses
    SimpleTaskState "1" --> "*" Task: manages
    SimpleTaskState "1" --> "*" Worker: tracks
```

Sources: [luigi/scheduler.py:120-168](), [luigi/scheduler.py:235-293](), [luigi/scheduler.py:341-416](), [luigi/scheduler.py:419-665](), [luigi/scheduler.py:667-708]()

### 2.1 Core Components

1. **Scheduler**: The main class that handles task scheduling, dependency resolution, and worker coordination.
2. **SimpleTaskState**: Manages the state of all tasks and workers in the system.
3. **Task**: Represents a unit of work with dependencies, resources, and status information.
4. **Worker**: Represents an executor that can run tasks and report back to the scheduler.

### 2.2 Configuration Options

The scheduler has several configuration options that can be set in the `[scheduler]` section of the Luigi configuration file:

| Option | Description | Default |
|--------|-------------|---------|
| retry_delay | Seconds to wait before retrying a failed task | 900.0 |
| remove_delay | Seconds to wait before removing a task | 600.0 |
| worker_disconnect_delay | Seconds to wait before considering a worker disconnected | 60.0 |
| state_path | Path to store the scheduler state | /var/lib/luigi-server/state.pickle |
| retry_count | Number of times to retry a failed task | 999999999 |
| disable_window | Time window to consider for failures before disabling a task | 3600 |
| disable_hard_timeout | Hard timeout before disabling a task | 999999999 |
| disable_persist | How long to keep a task disabled | 86400 |
| stable_done_cooldown_secs | Cooldown period after completing a task | 10 |

Sources: [luigi/scheduler.py:122-157]()

## 3. Task Lifecycle and Status Management

Tasks in Luigi can be in various states, and the scheduler manages transitions between them:

```mermaid
stateDiagram-v2
    [*] --> PENDING: Task registered
    PENDING --> RUNNING: Worker starts task
    PENDING --> BATCH_RUNNING: Part of batch job
    RUNNING --> FAILED: Execution error
    RUNNING --> DONE: Task completed
    BATCH_RUNNING --> FAILED: Batch job failed
    BATCH_RUNNING --> DONE: Batch job completed
    FAILED --> PENDING: After retry_delay
    FAILED --> DISABLED: Excessive failures
    DISABLED --> PENDING: After disable_persist
```

Sources: [luigi/scheduler.py:45-47](), [luigi/scheduler.py:528-574](), [luigi/scheduler.py:581-607]()

### 3.1 Task States

The scheduler recognizes the following task states:

| State | Description |
|-------|-------------|
| PENDING | Task is waiting to be executed |
| RUNNING | Task is currently being executed by a worker |
| BATCH_RUNNING | Task is part of a batch job that is running |
| DONE | Task has completed successfully |
| FAILED | Task execution failed |
| DISABLED | Task has been disabled due to excessive failures |
| UNKNOWN | Task status is unknown |

Additionally, the scheduler tracks upstream dependency states:

| Upstream State | Description |
|----------------|-------------|
| UPSTREAM_RUNNING | Upstream dependency is running |
| UPSTREAM_MISSING_INPUT | Upstream dependency input is missing |
| UPSTREAM_FAILED | Upstream dependency has failed |
| UPSTREAM_DISABLED | Upstream dependency is disabled |

Sources: [luigi/scheduler.py:45-73]()

### 3.2 Task Status Transitions

The scheduler handles status transitions based on events such as:

1. Worker starts a task (PENDING → RUNNING)
2. Task completes successfully (RUNNING → DONE)
3. Task fails (RUNNING → FAILED)
4. Task fails too many times (FAILED → DISABLED)
5. Disabled task timer expires (DISABLED → PENDING)

The method `set_status` in `SimpleTaskState` handles these transitions, along with additional behaviors like:

- Propagating status to batch tasks
- Tracking failure counts
- Setting retry timers
- Handling task disabling

Sources: [luigi/scheduler.py:528-574]()

## 4. Scheduler-Worker Interaction

Workers interact with the scheduler through an RPC interface. The main interactions are:

```mermaid
sequenceDiagram
    participant Worker
    participant Scheduler
    participant TaskState
    
    Worker->>Scheduler: ping() (heartbeat)
    Worker->>Scheduler: add_worker() (register)
    loop Get and Execute Tasks
        Worker->>Scheduler: get_work()
        Scheduler->>TaskState: find available tasks
        TaskState-->>Scheduler: tasks meeting criteria
        Scheduler-->>Worker: task to execute
        Worker->>Scheduler: add_task(status=RUNNING)
        Note over Worker: Executes task
        Worker->>Scheduler: add_task(status=DONE/FAILED)
    end
```

Sources: [luigi/rpc.py:139-206](), [luigi/scheduler.py:709-879](), [luigi/scheduler.py:1092-1171]()

### 4.1 Key Worker-Scheduler Methods

| Method | Description |
|--------|-------------|
| ping | Worker heartbeat to indicate it's still alive |
| get_work | Worker asks for a task to execute |
| add_task | Worker updates task status (RUNNING, DONE, FAILED) |
| add_worker | Worker registers itself with the scheduler |
| update_resources | Update available resources |

### 4.2 Worker Lifecycle

1. Worker registers with the scheduler via `add_worker()`
2. Worker periodically sends heartbeats via `ping()`
3. Worker requests tasks via `get_work()`
4. Worker updates task status via `add_task()`
5. Scheduler prunes disconnected workers after `worker_disconnect_delay`

Sources: [luigi/scheduler.py:716-724](), [luigi/scheduler.py:1123-1171]()

## 5. Resource Management

The scheduler manages resources to prevent oversubscription:

```mermaid
flowchart TD
    A["Scheduler Resource Management"] --> B["Resource Tracking"]
    A --> C["Task Resource Requirements"]
    A --> D["Resource Allocation"]
    A --> E["Resource Release"]
    
    B --> F["_resources dictionary"]
    C --> G["Task resources attribute"]
    D --> H["Considered in get_work()"]
    E --> I["Release when task completes"]
```

Sources: [luigi/scheduler.py:1092-1122](), [luigi/scheduler.py:680-682]()

### 5.1 Resource Configuration

Resources are defined in the Luigi configuration:

```ini
[resources]
cpu=4
memory=16
```

Each task can specify its resource requirements, and the scheduler ensures that tasks are only assigned to workers when resources are available.

## 6. Pruning and Maintenance

The scheduler regularly performs maintenance through the `prune()` method:

1. Remove disconnected workers
2. Update task statuses
3. Remove completed tasks after a delay
4. Batch email notifications

```mermaid
flowchart LR
    A["prune()"] --> B["_prune_workers()"]
    A --> C["_prune_tasks()"]
    A --> D["_prune_emails()"]
    
    B --> E["Remove inactive workers"]
    C --> F["Fail dead worker tasks"]
    C --> G["Update task statuses"]
    C --> H["Remove completed tasks"]
    D --> I["Send batched emails"]
```

Sources: [luigi/scheduler.py:709-741]()

## 7. Communication Protocol

The scheduler exposes its functionality through an RPC interface that is used by both the CLI and the web interface:

```mermaid
flowchart TD
    A["Client"] --> B["RemoteScheduler (client)"]
    B --> C["HTTP/RPC"]
    C --> D["Server (luigid)"]
    D --> E["RPCHandler"]
    E --> F["Scheduler"]
```

The communication uses a simple HTTP-based protocol where method calls are serialized to JSON.

Sources: [luigi/rpc.py:139-206](), [luigi/server.py:93-170]()

## 8. Running the Central Scheduler

The central scheduler can be started using the `luigid` command:

```bash
luigid --background --pidfile <PATH_TO_PIDFILE> --logdir <PATH_TO_LOGDIR> --state-path <PATH_TO_STATEFILE>
```

Once running, workers can connect to it by omitting the `--local-scheduler` flag when running Luigi tasks.

Sources: [luigi/cmdline.py:12-37](), [doc/central_scheduler.rst:23-40]()

### 8.1 Web UI

The central scheduler provides a web UI at `http://localhost:8082` by default, which shows:

1. Task dependency graphs
2. Task statuses
3. Worker statuses
4. Resources usage
5. Historical runs (if task history is enabled)

Sources: [luigi/server.py:311-329]()

## 9. Local vs. Central Scheduler

```mermaid
flowchart TD
    subgraph "Local Scheduler Mode"
        A["Luigi Client"] --> B["LocalScheduler"]
        B --> C["Worker (same process)"]
    end
    
    subgraph "Central Scheduler Mode"
        D["Luigi Client 1"] --> E["RemoteScheduler"]
        F["Luigi Client 2"] --> E
        G["Luigi Client N"] --> E
        E --> H["Central Scheduler (luigid)"]
        H --> I["Web UI"]
    end
```

Sources: [doc/central_scheduler.rst:1-17](), [doc/execution_model.rst:34-47]()

### 9.1 Comparison

| Feature | Local Scheduler | Central Scheduler |
|---------|----------------|-------------------|
| Setup | Simple (`--local-scheduler`) | Requires `luigid` server |
| Multiple workers | No | Yes |
| Visualization | No | Yes (web UI) |
| Prevent duplicate work | Limited | Yes |
| Deployment | Single process | Client-server |
| State persistence | No | Yes |
| Task history | No | Optional |

The central scheduler is recommended for production use, while the local scheduler is useful for development and testing.

## 10. Task Batching

The scheduler supports batching multiple tasks together when they are of the same family and can be executed as a batch:

```mermaid
flowchart TD
    A["Worker adds batcher via add_task_batcher()"] --> B["Scheduler creates entry in _task_batchers"]
    B --> C["get_work() detects batchable tasks"]
    C --> D["Group tasks by family and batched args"]
    D --> E["Return batch of tasks to worker"]
    E --> F["Tasks marked as BATCH_RUNNING"]
    F --> G["Batch task completes"]
    G --> H["All tasks in batch marked DONE/FAILED"]
```

Sources: [luigi/scheduler.py:763-766](), [luigi/scheduler.py:1172-1199]()

## Conclusion

The Luigi Scheduler is a powerful component that manages task dependencies, resource allocation, and worker coordination. Understanding how it works is key to building efficient and reliable workflows with Luigi.

For local development, the local scheduler is sufficient, but for production workflows, the central scheduler provides benefits like visualization, preventing duplicate work, and state persistence.

---

# Page: Running Luigi

# Running Luigi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/pythonbuild.yml](.github/workflows/pythonbuild.yml)
- [README.rst](README.rst)
- [bin/luigid](bin/luigid)
- [doc/running_luigi.rst](doc/running_luigi.rst)
- [luigi/cmdline_parser.py](luigi/cmdline_parser.py)
- [luigi/process.py](luigi/process.py)
- [setup.py](setup.py)
- [test/cmdline_test.py](test/cmdline_test.py)
- [tox.ini](tox.ini)

</details>



This document explains the various methods for executing Luigi workflows. Luigi offers flexible options for running tasks, including command-line execution, programmatic execution from Python code, and using different scheduler options. For detailed information about defining tasks and parameters, see [Tasks & Parameters](#2.1), and for information about the scheduler architecture, see [Scheduler](#2.4).

## Execution Methods Overview

Luigi workflows can be executed in two primary ways:
1. Using the command-line interface
2. Programmatically from Python code

Additionally, you can choose between two scheduler modes:
1. Local scheduler (simpler, single-process execution)
2. Central scheduler (distributed execution with web UI)

The following diagram illustrates the execution options:

```mermaid
flowchart TD
    A["User"] --> B["Command Line Interface"]
    A --> C["Python API"]
    
    B --> D["luigi command"]
    B --> E["python -m luigi"]
    
    C --> F["luigi.build()"]
    
    D --> G["Task Execution"]
    E --> G
    F --> G
    
    G --> H{"Scheduler Mode"}
    H -->|"--local-scheduler"| I["Local Scheduler"]
    H -->|"Default"| J["Central Scheduler"]
    
    I --> K["Worker"]
    J --> K
    
    K --> L["Task.run()"]
    L --> M["Output Target"]
```

Sources: [doc/running_luigi.rst:4-33](), [luigi/cmdline_parser.py:28-58]()

## Command Line Execution

The most common way to run Luigi tasks is through the command-line interface, which is installed as part of the Luigi package.

### Basic Syntax

```
luigi --module MODULE_NAME TASK_CLASS [PARAMETERS] [SCHEDULER_OPTIONS]
```

### Example

```
luigi --module my_module MyTask --param-name value --local-scheduler
```

You can also run Luigi using the Python module syntax:

```
python -m luigi --module my_module MyTask --param-name value --local-scheduler
```

### Parameter Naming

Parameter names in command-line arguments replace underscores (`_`) with hyphens (`-`):

```
# If MyTask has a parameter named my_parameter
luigi --module my_module MyTask --my-parameter value
```

Sources: [doc/running_luigi.rst:4-40](), [test/cmdline_test.py:106-146]()

## Programmatic Execution

You can also run Luigi tasks directly from Python code using the `luigi.build()` function.

### Basic Syntax

```python
import luigi
luigi.build([tasks], **options)
```

### Example

```python
import luigi

class MyTask(luigi.Task):
    x = luigi.IntParameter()
    
    def run(self):
        print(self.x)
        
if __name__ == '__main__':
    luigi.build([MyTask(x=10)], local_scheduler=True)
```

### Common Options

- `local_scheduler`: Boolean, use local scheduler instead of central
- `workers`: Integer, number of worker processes
- `detailed_summary`: Boolean, return detailed execution summary
- `no_lock`: Boolean, skip process locking

Sources: [doc/running_luigi.rst:44-91](), [test/cmdline_test.py:124-132]()

## Execution Flow

The following diagram shows how tasks flow through Luigi's execution system:

```mermaid
flowchart TD
    A["Task Entry Point"] --> B{"Scheduler Type"}
    B -->|"Local"| C["LocalScheduler"]
    B -->|"Central"| D["RemoteScheduler"]
    D -->|"HTTP/RPC"| E["luigid Server"]
    E --> F["Central Scheduler"]
    
    C --> G["Worker Process"]
    F --> G
    
    G --> H["Check Dependencies"]
    H --> I{"All Dependencies\nComplete?"}
    I -->|"Yes"| J["Execute Task"]
    I -->|"No"| K["Schedule Dependencies"]
    K --> H
    
    J --> L["Check Output Target"]
    L --> M{"Target Exists?"}
    M -->|"Yes"| N["Mark Complete"]
    M -->|"No"| O["Mark Failed"]
```

Sources: [luigi/cmdline_parser.py:61-151](), [doc/running_luigi.rst:91-113]()

## Scheduler Options

### Local Scheduler

The local scheduler runs in the same process as your tasks:

```
luigi --module my_module MyTask --local-scheduler
```

```python
luigi.build([MyTask()], local_scheduler=True)
```

### Central Scheduler (luigid)

The central scheduler runs as a separate process and provides a web UI to monitor task execution.

To start the central scheduler:

```
luigid [options]
```

Common options:
- `--background`: Run as a daemon (Unix systems only)
- `--port PORT`: Specify port (default: 8082)
- `--address ADDRESS`: Specify address (default: localhost)
- `--unix-socket PATH`: Use Unix domain socket

To run tasks with the central scheduler (default behavior):

```
luigi --module my_module MyTask
```

```python
luigi.build([MyTask()])  # No local_scheduler=True parameter
```

Sources: [luigi/process.py:70-126](), [bin/luigid:1-14](), [test/cmdline_test.py:184-206]()

## Response Handling

When using `luigi.build()` programmatically, there are two types of return values:

### Default Response

By default, `luigi.build()` returns a boolean value (`True` if there were no scheduling errors).

### Detailed Response

You can get a detailed execution summary by setting `detailed_summary=True`:

```python
result = luigi.build([MyTask()], detailed_summary=True)
print(result.summary_text)  # Print execution summary
```

Sources: [doc/running_luigi.rst:116-128]()

## Windows Considerations

Most Luigi functionality works on Windows, with these exceptions:

1. **Multiple worker processes**: Using the `workers` argument for `luigi.build()` or the `--workers` command-line option doesn't work properly on Windows
2. **Daemon mode**: Running the central scheduler as a daemon (with `--background`) is not supported on Windows

Sources: [doc/running_luigi.rst:130-143]()

## Execution Components

The following diagram shows the core components involved in running Luigi tasks:

```mermaid
classDiagram
    class CmdlineParser {
        parse_args()
        get_task_cls()
        get_task_obj()
    }
    
    class Worker {
        add_task()
        run()
        stop()
    }
    
    class Scheduler {
        add_task()
        get_work()
        run()
    }
    
    class Task {
        requires()
        output()
        run()
        complete()
    }
    
    Task <|-- UserDefinedTask
    CmdlineParser --> Task: instantiates
    Worker --> Task: executes
    Scheduler --> Worker: assigns tasks
    Task --> Scheduler: registers
```

Sources: [luigi/cmdline_parser.py:28-151](), [setup.py:78-86]()

## Entry Points

Luigi provides several command-line entry points:

| Command | Purpose |
|---------|---------|
| `luigi` | Run Luigi tasks |
| `luigid` | Start the central scheduler |
| `luigi-grep` | Search for task dependencies |
| `luigi-deps` | Display task dependencies |
| `luigi-deps-tree` | Display task dependency tree |

Sources: [setup.py:78-86]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/pythonbuild.yml](.github/workflows/pythonbuild.yml)
- [README.rst](README.rst)
- [bin/luigid](bin/luigid)
- [doc/running_luigi.rst](doc/running_luigi.rst)
- [luigi/cmdline_parser.py](luigi/cmdline_parser.py)
- [luigi/process.py](luigi/process.py)
- [setup.py](setup.py)
- [test/cmdline_test.py](test/cmdline_test.py)
- [tox.ini](tox.ini)

</details>



This document covers how to use Luigi's command line tools to run tasks, manage workflows, and interact with the scheduler. For information about running Luigi programmatically through Python code, see [Running Luigi - Programmatic Interface](#3).

## Overview

Luigi provides several command-line tools that allow users to run tasks, start the central scheduler, and inspect task dependencies. These tools are installed automatically when you install Luigi via pip and are the primary way most users interact with the system.

```mermaid
graph LR
    A["Luigi CLI Tools"] --> B["luigi"]
    A --> C["luigid"]
    A --> D["luigi-deps"]
    A --> E["luigi-deps-tree"]
    A --> F["luigi-grep"]
    
    B --> G["Runs tasks/workflows"]
    C --> H["Starts central scheduler"]
    D --> I["Shows task dependencies"]
    E --> J["Visualizes dependency trees"]
    F --> K["Searches task definitions"]
    
    style A stroke-width:2px
```

**Main Entry Points Diagram**

Sources: [setup.py:79-86]()

## The `luigi` Command

The main command line tool for running Luigi tasks is the `luigi` command. This is the primary interface for executing workflows.

### Basic Syntax

```
luigi --module MODULE_NAME TASK_NAME [TASK_PARAMETERS] [OPTIONS]
```

Where:
- `MODULE_NAME` is the Python module containing your task definitions
- `TASK_NAME` is the name of the task class you want to run
- `TASK_PARAMETERS` are parameters specific to your task
- `OPTIONS` are general Luigi options (like scheduler configuration)

### Examples

```bash
# Run MyTask from my_module with parameters x=123 and y=456 using a local scheduler
luigi --module my_module MyTask --x 123 --y 456 --local-scheduler

# Alternatively using Python's module syntax
python -m luigi --module my_module MyTask --x 100 --local-scheduler
```

Sources: [doc/running_luigi.rst:7-33]()

### Command Flow

The following diagram illustrates how the Luigi command processes arguments and executes tasks:

```mermaid
flowchart TD
    A["luigi command"] --> B["CmdlineParser"]
    B --> C["Load Module"]
    C --> D["Find Task Class"]
    D --> E["Parse Parameters"]
    E --> F["Create Task Instance"]
    F --> G["Setup Scheduler"]
    G --> H["Worker Execution"]
    H --> I["Check Dependencies"]
    I --> |"Dependencies Met"| J["Execute Task.run()"]
    I --> |"Dependencies Not Met"| K["Execute Dependencies"]
    K --> I
    
    style A stroke-width:2px
    style B stroke-width:2px
```

**Luigi Command Execution Flow**

Sources: [luigi/cmdline_parser.py:28-45](), [test/cmdline_test.py:126-137]()

### Parameter Handling

When specifying task parameters on the command line:

1. Replace underscores (`_`) with hyphens (`-`) in parameter names
2. Parameters specific to the task can be specified directly with `--param-name`
3. Parameters for other tasks must be specified with `--TaskName-param-name`

```bash
# For a parameter named 'my_parameter':
luigi --module my_module MyTask --my-parameter 100 --local-scheduler
```

Sources: [doc/running_luigi.rst:34-39](), [test/cmdline_test.py:75-106]()

## The `luigid` Command

The `luigid` command starts the Luigi central scheduler, which coordinates the execution of tasks across potentially multiple workers.

### Basic Syntax

```
luigid [OPTIONS]
```

Common options include:
- `--background`: Run the scheduler as a daemon process
- `--port PORT`: Port to expose the scheduler API (default: 8082)
- `--address ADDRESS`: Address to bind to (default: localhost)
- `--unix-socket SOCKET`: Unix socket to bind to (alternative to port binding)
- `--pidfile PIDFILE`: Path to write PID file
- `--logdir LOGDIR`: Directory for logs

### Daemonization

When running `luigid` with the `--background` option, the scheduler runs as a daemon process:

```mermaid
graph TD
    A["luigid --background"] --> B["Check PID File"]
    B --> C["Setup Logging"]
    C --> D["Daemonize Process"]
    D --> E["Write PID File"]
    E --> F["Start Scheduler Server"]
    F --> G["Accept Connections"]
    G --> H["Handle Task Scheduling"]
    
    style A stroke-width:2px
    style F stroke-width:2px
```

**Luigid Daemon Process Flow**

Sources: [luigi/process.py:77-126](), [bin/luigid:8-10]()

## Utility Commands

### luigi-deps

The `luigi-deps` command shows a textual representation of task dependencies.

```bash
# Show dependencies for ArtistToplistToDatabase task
luigi-deps --module examples.top_artists ArtistToplistToDatabase --date-interval 2015-W10
```

This shows the dependencies between tasks and their target outputs.

Sources: [test/cmdline_test.py:312-317]()

### luigi-deps-tree

The `luigi-deps-tree` command shows a hierarchical tree of task dependencies.

```bash
# Show dependency tree for AggregateArtists task
luigi-deps-tree --module examples.top_artists AggregateArtists --date-interval 2012-06
```

This visualizes the full hierarchy of task dependencies.

Sources: [test/cmdline_test.py:323-328]()

### luigi-grep

The `luigi-grep` command helps find task definitions matching certain criteria.

## Common Options and Parameters

The following table lists common options used with the `luigi` command:

| Option | Description |
|--------|-------------|
| `--module MODULE` | Python module containing the task |
| `--local-scheduler` | Use local scheduler instead of central one |
| `--scheduler-host HOST` | Hostname of central scheduler (default: localhost) |
| `--scheduler-port PORT` | Port of central scheduler (default: 8082) |
| `--workers N` | Number of worker processes to use (default: 1) |
| `--help` | Show basic help information |
| `--help-all` | Show all available parameters |
| `--no-lock` | Disable file locking |

Sources: [test/cmdline_test.py:130-132](), [test/cmdline_test.py:247-251]()

## Parameter System

Luigi's parameter system is exposed through the command line interface. The CLI parses parameters and passes them to the corresponding tasks.

```mermaid
graph TD
    A["Command Line Arguments"] --> B["CmdlineParser"]
    B --> C["Extract Task Parameters"]
    C --> D["Convert Parameter Types"]
    D --> E["Create Task Instance"]
    
    F["Task Class Definition"] --> G["Parameter Definitions"]
    G --> D
    
    H["Parameter Classes"] --> G
    H --> |"Defines"| I["IntParameter"]
    H --> |"Defines"| J["StringParameter"]
    H --> |"Defines"| K["DateParameter"]
    H --> |"Defines"| L["...Other Types"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style H stroke-width:2px
```

**Parameter Processing Flow**

Sources: [luigi/cmdline_parser.py:59-78](), [test/cmdline_test.py:30-32]()

### Getting Help

To see available options for a specific task:

```bash
# Show help for a specific task
luigi --module my_module MyTask --help

# Show all parameters for all registered tasks
luigi --help-all
```

The help output shows both general Luigi options and task-specific parameters.

Sources: [test/cmdline_test.py:238-251](), [test/cmdline_test.py:290-297]()

## Best Practices

1. **Always place task parameters after the task name**:
   ```bash
   # Correct
   luigi --module my_module MyTask --x 100
   
   # Incorrect
   luigi --x 100 --module my_module MyTask
   ```

2. **Use a central scheduler for complex workflows**:
   ```bash
   # First start the scheduler in one terminal
   luigid
   
   # Then run tasks without --local-scheduler
   luigi --module my_module MyTask --x 100
   ```

3. **Specify meaningful task names and parameters**:
   This helps with debugging and understanding workflows.

Sources: [doc/running_luigi.rst:41-42]()

## Error Handling

Common error patterns and their solutions:

1. **Task not found**: Ensure the module is correctly specified and the task class exists
2. **Parameter errors**: Check parameter names (remember to use hyphens instead of underscores)
3. **Missing dependencies**: Ensure required tasks are properly defined

When errors occur, Luigi provides informative error messages, such as suggesting similarly named tasks when a misspelled task name is provided.

Sources: [test/cmdline_test.py:278-283](), [test/cmdline_test.py:329-338]()

## Advanced Usage

### Environment Variables

Luigi respects various environment variables that can modify behavior:

- `LUIGI_CONFIG_PATH`: Path to Luigi configuration file
- `PYTHONPATH`: Affects module discovery

### Integration with Job Schedulers

For production environments, Luigi tasks are often triggered by external job schedulers like Cron, Airflow, or Kubernetes CronJobs. You would typically create a wrapper script that calls the Luigi command with appropriate parameters.

## Summary

Luigi's command line interface provides a flexible way to run tasks, manage workflows, and interact with the scheduler. The main commands (`luigi` and `luigid`) handle most use cases, while utility commands help with debugging and understanding task dependencies.

By following the patterns and practices outlined in this document, you can effectively use Luigi's CLI to build and run robust data pipelines.

---

# Page: Central Scheduler

# Central Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/luigid](bin/luigid)
- [doc/central_scheduler.rst](doc/central_scheduler.rst)
- [doc/example_top_artists.rst](doc/example_top_artists.rst)
- [doc/execution_model.rst](doc/execution_model.rst)
- [doc/parameters.rst](doc/parameters.rst)
- [doc/tasks.rst](doc/tasks.rst)
- [doc/workflows.rst](doc/workflows.rst)
- [examples/pyspark_wc.py](examples/pyspark_wc.py)
- [luigi/cmdline.py](luigi/cmdline.py)
- [luigi/process.py](luigi/process.py)
- [luigi/rpc.py](luigi/rpc.py)
- [luigi/server.py](luigi/server.py)
- [test/remote_scheduler_test.py](test/remote_scheduler_test.py)
- [test/rpc_test.py](test/rpc_test.py)
- [test/server_test.py](test/server_test.py)

</details>



The Central Scheduler is a core component of Luigi that enables distributed task execution while ensuring that the same task is not run simultaneously by multiple workers. It also provides a web-based visualization interface for monitoring workflow progress. Unlike the local scheduler (which runs within the same process as the worker), the central scheduler runs as a separate service that multiple workers can connect to.

For information about the general scheduler behavior and task execution model, see [Scheduler](#2.4).

## Purpose and Scope

The Central Scheduler serves two main purposes:
1. Coordination - ensuring that the same task is not executed simultaneously by multiple workers
2. Visualization - providing a web interface to monitor workflow execution

It's important to note that the central scheduler does not execute tasks itself or help with job parallelization. Tasks are still executed by the workers that connect to it.

Sources: [doc/central_scheduler.rst:5-16](), [doc/example_top_artists.rst:257-264]()

## Architecture Overview

The central scheduler follows a client-server architecture where:
- The server component (luigid) maintains the task dependency graph and task states
- Worker clients connect to the server via RPC calls over HTTP

```mermaid
flowchart TB
    subgraph "Central Scheduler Server"
        S["Scheduler"] -- creates --> API["REST API Server"]
        S -- uses --> TH["Task History DB (optional)"]
        S -- stores --> SS["Scheduler State"]
    end
    
    subgraph "Workers"
        W1["Worker 1"] -- "connect via HTTP/RPC" --> API
        W2["Worker 2"] -- "connect via HTTP/RPC" --> API
        W3["Worker N"] -- "connect via HTTP/RPC" --> API
    end

    U["User Browser"] -- "connect via HTTP" --> W["Web UI"]
    API -- creates --> W
```

The central scheduler consists of two main components:
1. **Scheduler**: Manages task dependencies and execution states
2. **REST API Server**: Provides HTTP endpoints for worker communication and web UI

When a worker needs to execute a task, it first checks with the central scheduler to ensure that the task or its dependencies are not already running. This prevents conflicts and provides coordination across distributed workers.

Sources: [luigi/server.py:17-21](), [luigi/rpc.py:17-21](), [luigi/server.py:311-329]()

## Client-Server Communication

Workers communicate with the central scheduler using the `RemoteScheduler` class, which acts as a client to the scheduler's REST API.

```mermaid
sequenceDiagram
    participant Worker
    participant RemoteScheduler
    participant SchedulerServer
    
    Worker->>RemoteScheduler: "get_work(worker_id)"
    RemoteScheduler->>SchedulerServer: "HTTP POST /api/get_work"
    SchedulerServer->>RemoteScheduler: "JSON response with task info"
    RemoteScheduler->>Worker: "Task info"
    
    Worker->>RemoteScheduler: "add_task(task_data)"
    RemoteScheduler->>SchedulerServer: "HTTP POST /api/add_task"
    SchedulerServer->>RemoteScheduler: "JSON response"
    RemoteScheduler->>Worker: "Response"
```

The communication protocol uses JSON for data serialization. The `RemoteScheduler` class handles:
- Serializing task parameters
- Making HTTP requests to the server
- Retrying failed connections
- Parsing responses

Sources: [luigi/rpc.py:139-206](), [luigi/server.py:93-129]()

## Starting the Central Scheduler

The central scheduler is started using the `luigid` command. It can run either in the foreground or as a background daemon.

### Basic Usage

To start the scheduler in the foreground:

```bash
luigid
```

By default, it will listen on all interfaces on port 8082.

### Command Line Options

The scheduler supports several command-line options:

| Option | Description | Default |
| ------ | ----------- | ------- |
| `--port` | Port to listen on | 8082 |
| `--address` | IP address to bind to | All interfaces |
| `--unix-socket` | Path to Unix socket (alternative to TCP) | None |
| `--background` | Run in background (daemon mode) | False |
| `--pidfile` | Write process ID to file | None |
| `--logdir` | Directory for log files | /var/log/luigi |
| `--state-path` | Path to save scheduler state | None |

### Running as a Daemon

To run the scheduler as a background daemon:

```bash
luigid --background --pidfile /var/run/luigid.pid --logdir /var/log/luigi --state-path /var/lib/luigi/luigi-state.pickle
```

This requires the `python-daemon` package to be installed.

Sources: [luigi/cmdline.py:12-37](), [luigi/process.py:77-126](), [doc/central_scheduler.rst:23-41]()

## Scheduler State Persistence

The scheduler maintains an in-memory representation of tasks and their dependencies. This state can be persisted to disk using the `--state-path` option, which allows the scheduler to recover its state after a restart.

The state is automatically saved when the scheduler shuts down and loaded when it starts up again.

```mermaid
flowchart LR
    subgraph "Scheduler Lifecycle"
        S1["Scheduler Start"] --> L["Load State from Disk"]
        L --> R["Run Server"]
        R --> P["Periodic State Pruning"]
        P --> R
        R --> SD["Shutdown"]
        SD --> D["Dump State to Disk"]
    end
```

The scheduler periodically prunes its work graph to remove completed tasks that are no longer needed, which helps manage memory usage.

Sources: [luigi/server.py:352-353](), [luigi/server.py:362-374]()

## Web Interface

The central scheduler provides a web interface for monitoring task execution, available at `http://localhost:8082` by default.

### Dashboard Views

The web interface includes several views:

1. **Dependency Graph**: Visualization of task dependencies
2. **Task List**: Status of all pending, running, and recently completed tasks
3. **Resources**: Overview of resource usage
4. **Workers**: List of connected workers

```mermaid
flowchart TB
    subgraph "Web UI Components"
        DG["Dependency Graph View"] --> UI["Web UI Server"]
        TL["Task List View"] --> UI
        RV["Resources View"] --> UI
        WV["Workers View"] --> UI
        HV["History View (if enabled)"] --> UI
    end
    
    UI --> S["Scheduler"]
```

The web UI provides real-time updates on task status, making it easy to identify bottlenecks or failures in your workflow.

Sources: [luigi/server.py:284-292](), [luigi/server.py:316-327]()

## Task History

Task History is an optional feature that records additional information about task execution in a relational database, which can be accessed through the web interface.

### Enabling Task History

To enable task history, add the following to your Luigi configuration file:

```ini
[scheduler]
record_task_history = True
state_path = /var/lib/luigi/luigi-state.pickle

[task_history]
db_connection = sqlite:////var/lib/luigi/luigi-task-hist.db
```

The `db_connection` string is used to configure an SQLAlchemy connection. Various database backends are supported, including SQLite, PostgreSQL, and MySQL.

### History Views

When task history is enabled, additional views become available in the web interface:

| URL | Description |
| --- | ----------- |
| `/history` | Recent task runs (last 24 hours) |
| `/history/by_id/{id}` | Detailed information about a specific run |
| `/history/by_name/{name}` | All runs of a task with the given name |
| `/history/by_params/{name}` | Tasks filtered by parameters |
| `/history/by_task_id/{task_id}` | Latest run of a specific task |

Sources: [doc/central_scheduler.rst:42-108](), [luigi/server.py:173-280]()

## Client Configuration

Clients must be configured to connect to the central scheduler instead of using the local scheduler.

### Command Line

When running Luigi from the command line, simply omit the `--local-scheduler` flag:

```bash
luigi MyTask --param value
```

### Programmatic Execution

When running Luigi programmatically, set `local_scheduler=False`:

```python
import luigi
luigi.build([MyTask()], local_scheduler=False)
```

By default, clients will connect to `http://localhost:8082`. To customize this, use:

```bash
# Command line
luigi MyTask --scheduler-host my-scheduler.example.com --scheduler-port 8082

# Configuration file
[core]
scheduler_host = my-scheduler.example.com
scheduler_port = 8082
```

Sources: [luigi/rpc.py:139-155](), [doc/example_top_artists.rst:257-293]()

## Advanced Features

### API for External Tools

The central scheduler exposes a REST API that can be used by external tools to monitor or interact with Luigi workflows:

| Endpoint | Method | Description |
| -------- | ------ | ----------- |
| `/api/graph` | GET/POST | Get the current dependency graph |
| `/api/task_list` | GET/POST | Get the list of tasks |
| `/api/worker_list` | GET/POST | Get the list of workers |
| `/api/add_task` | POST | Add a task to the scheduler |
| `/api/add_worker` | POST | Register a worker |

### CORS Support

The central scheduler supports Cross-Origin Resource Sharing (CORS), which allows web applications from other domains to interact with the scheduler API. This can be enabled and configured in the Luigi configuration:

```ini
[cors]
enabled = True
allow_any_origin = True
```

### Unix Socket Support

Instead of listening on a TCP port, the scheduler can listen on a Unix socket, which may be useful for certain deployment scenarios:

```bash
luigid --unix-socket /var/run/luigi/luigid.sock
```

This requires the `requests-unixsocket` package.

Sources: [luigi/server.py:59-90](), [luigi/server.py:334-337](), [test/server_test.py:355-380]()

## Monitoring and Metrics

The central scheduler provides a Prometheus-compatible metrics endpoint at `/metrics` that exposes various performance and usage statistics.

These metrics can be used to monitor:
- Number of running/pending/failed tasks
- Worker activity
- Scheduler throughput
- Resource usage

To integrate with Prometheus, simply add the scheduler's metrics endpoint to your Prometheus configuration.

Sources: [luigi/server.py:299-308](), [test/server_test.py:471-493]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luigi/cmdline.py](luigi/cmdline.py)
- [luigi/rpc.py](luigi/rpc.py)
- [luigi/server.py](luigi/server.py)
- [luigi/static/visualiser/css/luigi.css](luigi/static/visualiser/css/luigi.css)
- [luigi/static/visualiser/index.html](luigi/static/visualiser/index.html)
- [luigi/static/visualiser/js/graph.js](luigi/static/visualiser/js/graph.js)
- [luigi/static/visualiser/js/luigi.js](luigi/static/visualiser/js/luigi.js)
- [luigi/static/visualiser/js/util.js](luigi/static/visualiser/js/util.js)
- [luigi/static/visualiser/js/visualiserApp.js](luigi/static/visualiser/js/visualiserApp.js)
- [test/remote_scheduler_test.py](test/remote_scheduler_test.py)
- [test/rpc_test.py](test/rpc_test.py)
- [test/scheduler_visualisation_test.py](test/scheduler_visualisation_test.py)
- [test/server_test.py](test/server_test.py)

</details>



The Luigi Web UI is a visualization interface built into the central scheduler that allows users to monitor and manage workflow execution. It provides real-time task status tracking, dependency visualization, worker management, and resource utilization monitoring. This document covers the Web UI's features, architecture, and how to use its various components.

For information about the central scheduler itself, see [Central Scheduler](#3.2).

## Getting Started

The Web UI is automatically available when running the central scheduler using the `luigid` command. By default, it's accessible at http://localhost:8082.

```bash
# Start the scheduler with default settings
luigid

# Or customize with optional parameters
luigid --port 8082 --address 0.0.0.0
```

Configuration options for the Web UI server:

| Option | Description | Default |
|--------|-------------|---------|
| `--port` | Listening port | 8082 |
| `--address` | Listening interface | All interfaces |
| `--unix-socket` | Path to Unix socket (alternative to TCP) | None |
| `--background` | Run in background mode | False |
| `--pidfile` | Write PID to file | None |
| `--logdir` | Log directory | None |
| `--state-path` | Scheduler state file path | None |

Sources: [luigi/cmdline.py:12-37](), [luigi/server.py:345-385]()

## Architecture

The Web UI consists of server-side and client-side components that communicate via HTTP:

```mermaid
flowchart TD
    Client["Browser Client"] <-->|"HTTP/JSON"| Server["Luigi Server"]
    Server <-->|"Task States"| Scheduler["Scheduler"]
    
    subgraph "Server Side"
        Server
        Scheduler
        RPCHandler["RPCHandler (API)"]
        RootHandler["RootPathHandler (/)"]
        StaticHandler["Static Files"]
        
        Server --> RPCHandler
        Server --> RootHandler
        Server --> StaticHandler
        RPCHandler <--> Scheduler
    end
    
    subgraph "Client Side"
        Client
        VisApp["visualiserApp.js"]
        LuigiAPI["luigi.js"]
        GraphJS["graph.js"]
        
        Client --> VisApp
        VisApp <--> LuigiAPI
        VisApp <--> GraphJS
        LuigiAPI <-->|"API Calls"| Server
    end
```

The server exposes RESTful endpoints that the client-side JavaScript application calls to retrieve data and send commands.

Sources: [luigi/server.py:93-171](), [luigi/server.py:311-329](), [luigi/static/visualiser/js/visualiserApp.js:1-25](), [luigi/static/visualiser/js/luigi.js:1-10]()

## UI Components

The Web UI features four main tabs:

1. **Task List** - View and filter tasks by status, family, and other criteria
2. **Dependency Graph** - Visualize task dependencies in a directed graph
3. **Workers** - Monitor worker status and currently running tasks
4. **Resources** - Track resource usage and allocation

### Task List View

The task list provides a comprehensive overview of all tasks in the system, grouped by status:

```mermaid
flowchart TD
    TaskList["Task List"] --> StatusFilters["Status Filters"]
    TaskList --> FamilyFilter["Task Family Filter"]
    TaskList --> SearchFilter["Text Search"]
    TaskList --> TaskTable["Task Table"]
    
    StatusFilters --> PENDING["PENDING"]
    StatusFilters --> RUNNING["RUNNING"]
    StatusFilters --> BATCH_RUNNING["BATCH_RUNNING"]
    StatusFilters --> DONE["DONE"]
    StatusFilters --> FAILED["FAILED"]
    StatusFilters --> UPSTREAM_FAILED["UPSTREAM_FAILED"]
    StatusFilters --> DISABLED["DISABLED"]
    StatusFilters --> UPSTREAM_DISABLED["UPSTREAM_DISABLED"]
    
    TaskTable --> TaskRows["Task Rows"]
    TaskRows --> TaskInfo["Task Info (name, params)"]
    TaskRows --> TaskStatus["Status"]
    TaskRows --> TaskActions["Actions"]
```

Task statuses are represented by color-coded boxes at the top, showing the count of tasks in each state. Clicking these boxes filters the task list to show only tasks in that state.

The sidebar allows filtering by task family, and the search box enables filtering by task name or parameters.

Task actions include:
- **View graph**: Display the dependency graph for this task
- **Show error**: View error details for failed tasks
- **Re-enable**: Re-enable disabled tasks
- **Mark as done**: Force a task to be considered complete
- **Track progress**: View task-specific tracking information
- **Status message**: View detailed status updates
- **Send message**: Send commands to running tasks

Sources: [luigi/static/visualiser/js/visualiserApp.js:804-895](), [luigi/static/visualiser/index.html:434-514]()

### Dependency Graph View

The dependency graph visualizes task relationships:

```mermaid
flowchart TB
    Task1["TaskA(param=1)"] --> Task2["TaskB(param=2)"]
    Task1 --> Task3["TaskB(param=3)"]
    Task2 --> Task4["TaskC(param=1)"]
    Task3 --> Task4
```

Two visualization modes are available:
- **SVG**: Standard graph visualization (default)
- **D3**: Alternative D3.js-based visualization with additional features

Key graph features:
- **Hide Done**: Toggle to hide completed tasks
- **Invert**: Reverse dependency direction to show upstream tasks
- **Task search**: Find a specific task to visualize
- **Interactive nodes**: Click on tasks to view details or navigate

Sources: [luigi/static/visualiser/js/graph.js:228-334](), [luigi/static/visualiser/js/visualiserApp.js:419-497]()

### Workers View

The workers view displays information about all active worker processes:

```mermaid
flowchart TD
    WorkerView["Workers View"] --> WorkerList["Worker List"]
    WorkerList --> Worker["Worker Box"]
    
    Worker --> WorkerInfo["Worker Information"]
    Worker --> WorkerTasks["Running Tasks"]
    Worker --> WorkerActions["Actions"]
    
    WorkerInfo --> WorkerName["Name"]
    WorkerInfo --> StartTime["Start Time"]
    WorkerInfo --> LastCheckin["Last Checkin"]
    WorkerInfo --> RootTask["Root Task"]
    WorkerInfo --> TaskCounts["Task Counts"]
    
    WorkerActions --> SetWorkers["Set Workers"]
    WorkerActions --> DisableWorker["Disable Worker"]
```

Each worker box shows:
- Worker name and status
- Start time and last check-in time
- Root task (with link to its dependency graph)
- Running, pending, and unique task counts
- List of currently running tasks with their status

Actions available:
- **Add/remove workers**: Change the number of worker processes
- **Disable worker**: Prevent worker from picking up new tasks
- **Task actions**: Perform actions on running tasks

Sources: [luigi/static/visualiser/js/visualiserApp.js:268-278](), [luigi/static/visualiser/index.html:119-257]()

### Resources View

The resources view shows the allocation and usage of all registered resources:

```mermaid
flowchart TD
    ResourceView["Resources View"] --> ResourceList["Resource List"]
    ResourceList --> Resource["Resource Box"]
    
    Resource --> ResourceInfo["Resource Information"]
    Resource --> RunningTasks["Tasks Using Resource"]
    Resource --> ResourceActions["Actions"]
    
    ResourceInfo --> ResourceName["Name"]
    ResourceInfo --> UsageBar["Usage Bar"]
    ResourceInfo --> UsageFraction["Used/Total"]
    
    ResourceActions --> AddResource["Add Resource"]
    ResourceActions --> RemoveResource["Remove Resource"]
    ResourceActions --> SetResource["Set Resource Amount"]
```

For each resource, the view displays:
- Resource name
- Usage bar showing percentage utilized
- Current usage as a fraction (used/total)
- List of tasks currently consuming the resource

Available actions:
- **Add resource**: Increase resource count by 1
- **Remove resource**: Decrease resource count by 1
- **Set resources**: Specify an exact resource count

Sources: [luigi/static/visualiser/js/visualiserApp.js:282-314](), [luigi/static/visualiser/index.html:261-341]()

## Task Interaction Features

### Error Tracing

For failed tasks, the error dialog shows:
- Error message and traceback
- Task module and family name
- Command to re-run the task for debugging

```mermaid
sequenceDiagram
    User->>UI: Click "Show Error" button
    UI->>LuigiAPI: getErrorTrace(taskId)
    LuigiAPI->>Server: /api/fetch_error
    Server->>Scheduler: fetch_error(task_id)
    Scheduler-->>Server: Error information
    Server-->>LuigiAPI: JSON response
    LuigiAPI-->>UI: Error details
    UI->>User: Display error dialog
```

Sources: [luigi/static/visualiser/js/visualiserApp.js:326-334](), [luigi/static/visualiser/js/luigi.js:96-100]()

### Status Messages and Progress

Tasks can report progress information:
- Text status messages
- Percentage completion
- Progress bars for visual feedback

The status message dialog refreshes automatically while open, providing real-time updates on task progress.

```mermaid
sequenceDiagram
    participant Task
    participant Scheduler
    participant UI
    participant User
    
    Task->>Scheduler: set_status_message("Processing...")
    Task->>Scheduler: set_progress_percentage(45)
    User->>UI: Click "Status message" button
    UI->>Scheduler: getTaskStatusMessage(taskId)
    Scheduler-->>UI: {"statusMessage": "Processing...", "progressPercentage": 45}
    UI->>User: Display status dialog with progress bar
```

Sources: [luigi/static/visualiser/js/visualiserApp.js:335-365](), [luigi/static/visualiser/js/luigi.js:102-112]()

### Scheduler Messaging

The UI allows sending messages to running tasks:

```mermaid
sequenceDiagram
    User->>UI: Click "Send message" button
    UI->>User: Display message dialog
    User->>UI: Enter message and submit
    UI->>LuigiAPI: sendSchedulerMessage(worker, taskId, content)
    LuigiAPI->>Server: /api/send_scheduler_message
    Server->>Task: Deliver message
    opt Request Response
        UI->>LuigiAPI: getSchedulerMessageResponse(taskId, messageId)
        LuigiAPI->>Server: /api/get_scheduler_message_response
        Server->>Task: Get response
        Task-->>Server: Response content
        Server-->>LuigiAPI: Response
        LuigiAPI-->>UI: Display response to user
    end
```

Sources: [luigi/static/visualiser/js/visualiserApp.js:367-417](), [luigi/static/visualiser/js/luigi.js:167-181]()

## Implementation Details

### Server Implementation

The server-side is implemented using Tornado, a Python web framework:

```mermaid
flowchart TD
    Entry["luigid command"] --> ServerRun["server.run()"]
    ServerRun --> CreateApp["app(scheduler)"]
    ServerRun --> StartIOLoop["tornado.ioloop.IOLoop.start()"]
    
    CreateApp --> Handlers["Register Handlers"]
    Handlers --> RPCHandler["RPCHandler (/api/*)"]
    Handlers --> RootHandler["RootPathHandler (/)"]
    Handlers --> TasklistHandler["TaskList Handlers"]
    Handlers --> HistoryHandler["History Handlers"]
    Handlers --> MetricsHandler["MetricsHandler"]
    
    RPCHandler --> SchedulerMethods["Scheduler RPC Methods"]
```

The `RPCHandler` processes all API requests by forwarding them to the appropriate scheduler methods and returning the results as JSON.

Sources: [luigi/server.py:93-171](), [luigi/server.py:311-329](), [luigi/server.py:345-385]()

### Client Implementation

The client-side JavaScript implementation consists of several key components:

1. **visualiserApp.js**: Main application logic
   - UI event binding and handling
   - Task, worker, and resource data management
   - Rendering and updates
   
2. **luigi.js**: API client
   - Communication with the server
   - JSON-RPC method wrappers
   
3. **graph.js**: Dependency graph visualization
   - Task dependency rendering
   - SVG and D3.js-based visualization

Key visualization features include:
- Dynamic task status filtering
- Real-time updates
- Interactive graphs
- Responsive design

Sources: [luigi/static/visualiser/js/visualiserApp.js](), [luigi/static/visualiser/js/luigi.js](), [luigi/static/visualiser/js/graph.js]()

## Practical Usage

### Monitoring Workflow Progress

The Task List view provides an overview of workflow progress:
- **RUNNING/BATCH_RUNNING**: Currently executing tasks
- **PENDING**: Tasks waiting to be executed
- **DONE**: Successfully completed tasks
- **FAILED/UPSTREAM_FAILED**: Tasks with errors

Filter by task status and family to focus on specific parts of your workflow.

### Troubleshooting Failed Tasks

1. In the Task List, click on the FAILED filter to see all failed tasks
2. Use the "Show error" button to view the error trace
3. Check upstream dependencies in the graph view to identify root causes
4. Use the command provided to re-run the task for debugging

### Optimizing Resource Usage

The Resources view helps identify bottlenecks:
- Monitor resource usage percentages
- Identify tasks consuming specific resources
- Adjust resource limits as needed
- Check for tasks waiting on resource availability

### Managing Workers

The Workers view allows monitoring and controlling worker processes:
- Scale workers up or down based on workload
- Disable problematic workers
- Monitor worker tasks and execution times
- Check worker health via last check-in times

Sources: [luigi/static/visualiser/js/visualiserApp.js:144-165](), [luigi/static/visualiser/js/visualiserApp.js:268-278](), [luigi/static/visualiser/js/visualiserApp.js:282-314]()

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luigi/contrib/bigquery.py](luigi/contrib/bigquery.py)
- [luigi/contrib/bigquery_avro.py](luigi/contrib/bigquery_avro.py)
- [luigi/contrib/dataproc.py](luigi/contrib/dataproc.py)
- [luigi/contrib/external_daily_snapshot.py](luigi/contrib/external_daily_snapshot.py)
- [luigi/contrib/gcp.py](luigi/contrib/gcp.py)
- [luigi/contrib/hadoop.py](luigi/contrib/hadoop.py)
- [luigi/contrib/postgres.py](luigi/contrib/postgres.py)
- [luigi/contrib/rdbms.py](luigi/contrib/rdbms.py)
- [luigi/contrib/redshift.py](luigi/contrib/redshift.py)
- [luigi/contrib/s3.py](luigi/contrib/s3.py)
- [test/contrib/bigquery_avro_test.py](test/contrib/bigquery_avro_test.py)
- [test/contrib/bigquery_gcloud_test.py](test/contrib/bigquery_gcloud_test.py)
- [test/contrib/bigquery_test.py](test/contrib/bigquery_test.py)
- [test/contrib/dataproc_test.py](test/contrib/dataproc_test.py)
- [test/contrib/hadoop_test.py](test/contrib/hadoop_test.py)
- [test/contrib/rdbms_test.py](test/contrib/rdbms_test.py)
- [test/contrib/redshift_test.py](test/contrib/redshift_test.py)
- [test/contrib/s3_test.py](test/contrib/s3_test.py)
- [test/contrib/streaming_test.py](test/contrib/streaming_test.py)

</details>



This page provides an overview of Luigi's integrations with external systems and services. Luigi offers a rich ecosystem of connectors that enable workflows to interact with various storage systems, databases, and processing frameworks.

Luigi's integration architecture follows a consistent pattern across different systems, typically providing:
1. **Target** classes for representing external data locations
2. **Task** classes for operations against the external systems
3. **Client** classes for handling the actual communication with external services

For information about core Luigi concepts like Tasks and Targets, see [Core Concepts](#2).

## Integration Architecture

The following diagram shows how Luigi integrations fit into the overall system architecture:

```mermaid
flowchart TD
    subgraph "Core Luigi"
        Task["Task"]
        Target["Target"]
        Parameter["Parameter"]
    end

    subgraph "Storage Integrations"
        S3Target["S3Target"]
        HDFSTarget["HDFSTarget"]
        GCSTarget["GCSTarget"]
    end

    subgraph "Database Integrations"
        PostgresTarget["PostgresTarget"]
        RedshiftTarget["RedshiftTarget"]
        BigQueryTarget["BigQueryTarget"]
    end

    subgraph "Processing Integrations"
        JobTask["Hadoop JobTask"]
        DataprocTask["DataprocTask"]
    end

    Task --> S3Target
    Task --> HDFSTarget
    Task --> GCSTarget
    Task --> PostgresTarget
    Task --> RedshiftTarget
    Task --> BigQueryTarget

    Target --> S3Target
    Target --> HDFSTarget
    Target --> GCSTarget
    Target --> PostgresTarget
    Target --> RedshiftTarget
    Target --> BigQueryTarget
```

Sources: [luigi/contrib/s3.py](), [luigi/contrib/bigquery.py](), [luigi/contrib/redshift.py](), [luigi/contrib/hadoop.py](), [luigi/contrib/postgres.py](), [luigi/contrib/dataproc.py]()

## Cloud Storage Integrations

Luigi provides integration with several cloud storage services, allowing tasks to read from and write to these systems.

### Amazon S3

Luigi's S3 integration enables workflows to interact with Amazon S3 for object storage.

```mermaid
classDiagram
    class S3Client {
        +s3
        +exists(path)
        +remove(path, recursive)
        +move(source_path, destination_path)
        +get_key(path)
        +put(local_path, destination_s3_path)
        +put_string(content, destination_s3_path)
        +put_multipart(local_path, destination_s3_path)
        +copy(source_path, destination_path)
        +get(s3_path, destination_local_path)
        +get_as_bytes(s3_path)
        +get_as_string(s3_path)
        +isdir(path)
        +mkdir(path, parents, raise_if_exists)
        +listdir(path)
        +list(path)
    }

    class S3Target {
        +path
        +format
        +fs
        +exists()
        +open(mode)
    }

    class AtomicS3File {
        +tmp_path
        +path
        +s3_client
        +move_to_final_destination()
    }

    class FileSystem {
    }

    class FileSystemTarget {
    }

    FileSystem <|-- S3Client
    FileSystemTarget <|-- S3Target
    S3Target --> S3Client : uses
    AtomicS3File --> S3Client : uses
```

**Key Components:**
- `S3Client`: Handles interaction with S3 using boto3
- `S3Target`: Represents a file or directory on S3
- `AtomicS3File`: Provides atomic write capabilities to S3

**Usage Example:**
```python
import luigi
from luigi.contrib.s3 import S3Target

class MyS3Task(luigi.Task):
    def output(self):
        return S3Target('s3://my-bucket/my-path/my-file.txt')
    
    def run(self):
        with self.output().open('w') as f:
            f.write('Hello, S3!')
```

Sources: [luigi/contrib/s3.py:68-813]()

### Google Cloud Storage

Luigi's Google Cloud Storage (GCS) integration is primarily used alongside other GCP services like BigQuery and Dataproc.

**Key Components:**
- `GCSTarget`: Represents a file or directory on GCS
- `GCSClient`: Handles interaction with GCS using Google API clients

**Usage Example:**
```python
import luigi
from luigi.contrib.gcs import GCSTarget

class MyGCSTask(luigi.Task):
    def output(self):
        return GCSTarget('gs://my-bucket/my-path/my-file.txt')
    
    def run(self):
        with self.output().open('w') as f:
            f.write('Hello, GCS!')
```

Sources: [luigi/contrib/bigquery_gcloud_test.py:113](), [luigi/contrib/gcp.py:15-46]()

## Database Integrations

Luigi provides integration with several database systems, allowing tasks to read from and write to these databases.

### Relational Database Management Systems (RDBMS)

Luigi has a common framework for RDBMS integrations that is used by specific database connectors like PostgreSQL and Redshift.

```mermaid
classDiagram
    class CopyToTable {
        +host
        +database
        +user
        +password
        +table
        +port
        +columns
        +null_values
        +column_separator
        +create_table(connection)
        +update_id
        +output()
        +init_copy(connection)
        +post_copy(connection)
        +copy(cursor, file)
        +run()
    }

    class _MetadataColumnsMixin {
        +metadata_columns
        +metadata_queries
        +enable_metadata_columns
        +_add_metadata_columns(connection)
        +_column_exists(cursor, column_name)
        +_add_column_to_table(cursor, column)
        +post_copy_metacolumns(cursor)
    }

    _MetadataColumnsMixin <|-- CopyToTable
```

**Key Components:**
- `CopyToTable`: Base Task for copying data into a relational database
- `_MetadataColumnsMixin`: Provides functionality for managing metadata columns

Sources: [luigi/contrib/rdbms.py:30-264]()

### PostgreSQL

Luigi's PostgreSQL integration extends the common RDBMS framework for PostgreSQL-specific functionality.

```mermaid
classDiagram
    class PostgresTarget {
        +host
        +database
        +user
        +password
        +table
        +update_id
        +port
        +touch(connection)
        +exists(connection)
        +connect()
        +create_marker_table()
    }

    class CopyToTable {
    }

    class PostgresCopyToTable {
        +run()
    }

    CopyToTable <|-- PostgresCopyToTable
```

**Key Components:**
- `PostgresTarget`: Represents a table in PostgreSQL
- `PostgresCopyToTable`: Task for copying data into PostgreSQL tables

**Usage Example:**
```python
import luigi
from luigi.contrib.postgres import PostgresTarget, PostgresCopyToTable

class MyCopyToPostgresTask(PostgresCopyToTable):
    host = 'localhost'
    database = 'mydatabase'
    user = 'myuser'
    password = 'mypassword'
    table = 'mytable'
    columns = [('id', 'INT'), ('name', 'TEXT')]
    
    def requires(self):
        return SomeOtherTask()
```

Sources: [luigi/contrib/postgres.py:165-302]()

### Amazon Redshift

Luigi's Redshift integration provides capabilities for working with Amazon Redshift data warehouses.

```mermaid
classDiagram
    class RedshiftTarget {
        +host
        +database
        +user
        +password
        +table
        +update_id
    }

    class S3CopyToTable {
        +s3_load_path()
        +copy_options
        +prune_table
        +prune_column
        +prune_date
        +table_attributes
        +table_constraints
        +do_truncate_table
        +schema
        +table_type
        +queries
        +truncate_table(connection)
        +prune(connection)
        +create_schema(connection)
        +create_table(connection)
        +run()
        +copy(cursor, file)
        +init_copy(connection)
        +post_copy(cursor)
    }

    class S3CopyJSONToTable {
        +jsonpath
        +copy_json_options
        +copy(cursor, file)
    }

    class RedshiftQuery {
        +query
        +run()
    }

    class RedshiftUnloadTask {
        +s3_unload_path
        +unload_options
        +unload_query
        +run()
    }

    S3CopyToTable <|-- S3CopyJSONToTable
```

**Key Components:**
- `RedshiftTarget`: Represents a table in Amazon Redshift
- `S3CopyToTable`: Task for copying data from S3 to Redshift
- `S3CopyJSONToTable`: Specialized Task for JSON data
- `RedshiftQuery`: Task for running queries on Redshift
- `RedshiftUnloadTask`: Task for unloading data from Redshift to S3

**Usage Example:**
```python
import luigi
from luigi.contrib.redshift import S3CopyToTable

class MyCopyToRedshiftTask(S3CopyToTable):
    aws_access_key_id = 'your-access-key'
    aws_secret_access_key = 'your-secret-key'
    host = 'redshift-cluster.region.redshift.amazonaws.com'
    database = 'mydatabase'
    user = 'myuser'
    password = 'mypassword'
    table = 'mytable'
    columns = [('id', 'INT'), ('name', 'VARCHAR(255)')]
    
    def s3_load_path(self):
        return 's3://my-bucket/my-path/'
```

Sources: [luigi/contrib/redshift.py:126-812]()

### Google BigQuery

Luigi's BigQuery integration enables workflows to interact with Google BigQuery for data warehousing and analytics.

```mermaid
classDiagram
    class BigQueryClient {
        +dataset_exists(dataset)
        +table_exists(table)
        +make_dataset(dataset)
        +delete_dataset(dataset)
        +delete_table(table)
        +list_datasets(project_id)
        +list_tables(dataset)
        +get_view(table)
        +update_view(table, view)
        +run_job(project_id, body, dataset)
        +copy(source_table, dest_table)
    }

    class BigQueryTarget {
        +table
        +client
        +exists()
    }

    class MixinBigQueryBulkComplete {
        +bulk_complete(parameter_tuples)
    }

    class BigQueryLoadTask {
        +source_format
        +encoding
        +write_disposition
        +schema
        +max_bad_records
        +field_delimiter
        +source_uris()
        +skip_leading_rows
        +allow_jagged_rows
        +ignore_unknown_values
        +allow_quoted_new_lines
        +configure_job(configuration)
        +run()
    }

    class BigQueryRunQueryTask {
        +write_disposition
        +create_disposition
        +flatten_results
        +query
        +query_mode
        +udf_resource_uris
        +use_legacy_sql
        +configure_job(configuration)
        +run()
    }

    class BigQueryCreateViewTask {
        +view
        +complete()
        +run()
    }

    class BigQueryExtractTask {
        +destination_uris
        +print_header
        +field_delimiter
        +destination_format
        +compression
        +configure_job(configuration)
        +run()
    }

    BigQueryLoadTask <|-- BigQueryLoadAvro
    MixinBigQueryBulkComplete <|-- BigQueryLoadTask
    MixinBigQueryBulkComplete <|-- BigQueryRunQueryTask
    MixinBigQueryBulkComplete <|-- BigQueryExtractTask
```

**Key Components:**
- `BigQueryClient`: Handles interaction with BigQuery API
- `BigQueryTarget`: Represents a table in BigQuery
- `BigQueryLoadTask`: Task for loading data into BigQuery
- `BigQueryRunQueryTask`: Task for running queries in BigQuery
- `BigQueryCreateViewTask`: Task for creating views in BigQuery
- `BigQueryExtractTask`: Task for extracting data from BigQuery to GCS
- `BigQueryLoadAvro`: Specialized Task for loading Avro data

**Usage Example:**
```python
import luigi
from luigi.contrib.bigquery import BigQueryRunQueryTask, BigQueryTarget

class MyBigQueryTask(BigQueryRunQueryTask):
    query = 'SELECT * FROM mydataset.mytable LIMIT 10'
    
    def output(self):
        return BigQueryTarget('my-project', 'mydataset', 'myresulttable')
```

Sources: [luigi/contrib/bigquery.py:127-876](), [luigi/contrib/bigquery_avro.py:19-111]()

## Big Data Processing Integrations

Luigi provides integration with several big data processing frameworks, allowing tasks to execute jobs on these platforms.

### Hadoop

Luigi's Hadoop integration enables workflows to run MapReduce jobs on Hadoop clusters.

```mermaid
classDiagram
    class JobTask {
        +mapper
        +combiner
        +reducer
        +job_runner()
        +input_hadoop()
        +output()
        +run()
    }

    class HadoopJobRunner {
        +streaming_jar
        +modules
        +streaming_args
        +libjars
        +libjars_in_hdfs
        +archives
        +jobconfs
        +input_format
        +output_format
        +run_job(job)
    }

    class DefaultHadoopJobRunner {
    }

    class LocalJobRunner {
        +run_job(job)
    }

    HadoopJobRunner <|-- DefaultHadoopJobRunner
```

**Key Components:**
- `JobTask`: Base class for Hadoop MapReduce jobs
- `HadoopJobRunner`: Runs Hadoop streaming jobs
- `DefaultHadoopJobRunner`: Configured with default settings
- `LocalJobRunner`: Runs jobs locally for testing

**Usage Example:**
```python
import luigi
from luigi.contrib.hadoop import JobTask

class MyMapReduceJob(JobTask):
    def mapper(self, line):
        yield line.strip(), 1
        
    def reducer(self, key, values):
        yield key, sum(values)
        
    def output(self):
        return luigi.contrib.hdfs.HdfsTarget('/path/to/output')
```

Sources: [luigi/contrib/hadoop.py:664-813]()

### Google Dataproc

Luigi's Dataproc integration enables workflows to run Spark and PySpark jobs on Google Dataproc clusters.

```mermaid
classDiagram
    class _DataprocBaseTask {
        +gcloud_project_id
        +dataproc_cluster_name
        +dataproc_region
        +dataproc_client
    }

    class DataprocBaseTask {
        +submit_job(job_config)
        +submit_spark_job(jars, main_class, job_args)
        +submit_pyspark_job(job_file, extra_files, job_args)
        +wait_for_job()
    }

    class DataprocSparkTask {
        +main_class
        +jars
        +job_args
        +run()
    }

    class DataprocPysparkTask {
        +job_file
        +extra_files
        +job_args
        +run()
    }

    class CreateDataprocClusterTask {
        +gcloud_zone
        +gcloud_network
        +master_node_type
        +master_disk_size
        +worker_node_type
        +worker_disk_size
        +worker_normal_count
        +worker_preemptible_count
        +image_version
        +_get_cluster_status()
        +_get_client()
        +run()
        +complete()
    }

    _DataprocBaseTask <|-- DataprocBaseTask
    _DataprocBaseTask <|-- CreateDataprocClusterTask
    DataprocBaseTask <|-- DataprocSparkTask
    DataprocBaseTask <|-- DataprocPysparkTask
```

**Key Components:**
- `DataprocBaseTask`: Base class for Dataproc tasks
- `DataprocSparkTask`: For running Spark on Dataproc
- `DataprocPysparkTask`: For running PySpark on Dataproc
- `CreateDataprocClusterTask`: For creating Dataproc clusters

**Usage Example:**
```python
import luigi
from luigi.contrib.dataproc import DataprocPysparkTask

class MyPysparkTask(DataprocPysparkTask):
    gcloud_project_id = 'my-project'
    dataproc_cluster_name = 'my-cluster'
    job_file = 'gs://my-bucket/my-job.py'
    extra_files = 'gs://my-bucket/helper.py'
    job_args = 'input_path,output_path'
```

Sources: [luigi/contrib/dataproc.py:35-141]()

## Data Format Integrations

Luigi provides integration with several data formats, allowing tasks to work with these formats across different storage systems.

### Avro Integration for BigQuery

Luigi's BigQueryLoadAvro integration allows loading Avro-formatted data into BigQuery while preserving schema information.

```mermaid
classDiagram
    class BigQueryLoadTask {
    }

    class BigQueryLoadAvro {
        +source_format = "AVRO"
        +_avro_uri(target)
        +source_uris()
        +_get_input_schema()
        +_set_output_doc(avro_schema)
        +run()
    }

    BigQueryLoadTask <|-- BigQueryLoadAvro
```

**Key Components:**
- `BigQueryLoadAvro`: Specialized Task for loading Avro data into BigQuery while preserving schema documentation

**Usage Example:**
```python
import luigi
from luigi.contrib.bigquery_avro import BigQueryLoadAvro
from luigi.contrib.gcs import GCSTarget

class MyAvroLoadTask(BigQueryLoadAvro):
    def requires(self):
        return SomeTaskThatOutputsAvroToGCS()
        
    def output(self):
        return BigQueryTarget('my-project', 'mydataset', 'mytable')
```

Sources: [luigi/contrib/bigquery_avro.py:19-111]()

## Cross-System Integrations

Many Luigi workflows involve transferring data between different systems. Luigi's integration ecosystem makes this straightforward.

```mermaid
flowchart TD
    subgraph "Data Flow Examples"
        S3["Amazon S3"] -->|S3CopyToTable| Redshift["Amazon Redshift"]
        GCS["Google Cloud Storage"] -->|BigQueryLoadTask| BQ["Google BigQuery"]
        BQ -->|BigQueryExtractTask| GCS
        Redshift -->|RedshiftUnloadTask| S3
        Hadoop -->|JobTask output| HDFS["Hadoop HDFS"]
        HDFS -->|HdfsTarget input| Hadoop
        BQ -->|input()| Dataproc["Google Dataproc"]
        Dataproc -->|output()| GCS
    end
```

Sources: [luigi/contrib/redshift.py:144-210](), [luigi/contrib/bigquery.py:487-528](), [luigi/contrib/bigquery.py:754-848](), [luigi/contrib/dataproc.py:113-141]()

## Best Practices for Integrations

When using Luigi integrations, consider these best practices:

1. **Authentication**: Properly manage credentials for cloud services. Most integrations support multiple authentication methods:
   - Explicit credentials in task parameters
   - Environment variables
   - Configuration files
   - Default credential chains

2. **Error Handling**: Many integrations implement retry logic for transient failures, but your workflows should handle service-specific errors appropriately.

3. **Atomicity**: Use atomic operations where possible to ensure consistency in case of failures:
   - `AtomicS3File` for S3 operations
   - Table-based markers for database operations

4. **Configuration**: Use Luigi's configuration system for storing connection details rather than hardcoding them in tasks.

5. **Testing**: Consider using local implementations for testing, such as `LocalJobRunner` for Hadoop jobs.

## Further Reading

For detailed documentation on specific integrations:
- [Task & Parameters](#2.1)
- [Targets & Storage](#2.2)
- [Workers & Task Execution](#2.3)
- [Command Line Interface](#3.1)

Sources: [luigi/contrib/s3.py:554-563](), [luigi/contrib/redshift.py:126-139](), [luigi/contrib/hadoop.py:600-607]()

---

# Page: Database Integrations

# Database Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luigi/contrib/bigquery.py](luigi/contrib/bigquery.py)
- [luigi/contrib/bigquery_avro.py](luigi/contrib/bigquery_avro.py)
- [luigi/contrib/dataproc.py](luigi/contrib/dataproc.py)
- [luigi/contrib/esindex.py](luigi/contrib/esindex.py)
- [luigi/contrib/external_daily_snapshot.py](luigi/contrib/external_daily_snapshot.py)
- [luigi/contrib/gcp.py](luigi/contrib/gcp.py)
- [luigi/contrib/postgres.py](luigi/contrib/postgres.py)
- [luigi/contrib/rdbms.py](luigi/contrib/rdbms.py)
- [luigi/contrib/redshift.py](luigi/contrib/redshift.py)
- [luigi/contrib/sqla.py](luigi/contrib/sqla.py)
- [luigi/db_task_history.py](luigi/db_task_history.py)
- [test/contrib/bigquery_avro_test.py](test/contrib/bigquery_avro_test.py)
- [test/contrib/bigquery_gcloud_test.py](test/contrib/bigquery_gcloud_test.py)
- [test/contrib/bigquery_test.py](test/contrib/bigquery_test.py)
- [test/contrib/dataproc_test.py](test/contrib/dataproc_test.py)
- [test/contrib/rdbms_test.py](test/contrib/rdbms_test.py)
- [test/contrib/redshift_test.py](test/contrib/redshift_test.py)
- [test/contrib/sqla_test.py](test/contrib/sqla_test.py)
- [test/db_task_history_test.py](test/db_task_history_test.py)

</details>



This page documents Luigi's integration capabilities with various database systems. Luigi provides a consistent framework for interacting with relational databases, data warehouses, and document stores, enabling tasks to store their outputs and track their completion state in these systems.

For information about using Luigi's task history database system for tracking task execution, see [Task History](#5.2).

## Overview of Database Support

Luigi supports multiple database systems through specialized Target classes and Task templates. These integrations follow consistent patterns while accommodating the unique features of each database system.

### Database Integration Architecture

```mermaid
graph TD
    A["Luigi Task"] -->|"outputs to"| B["Database Target"]
    A -->|"reads from"| C["Input Data"]
    D["Database Connection"] <-->|"queries/writes"| E["Database System"]
    B -->|"marks completion in"| F["Marker Table"]
    A -->|"executes operations via"| D
    
    subgraph "Luigi Framework"
        A
        B
        D
    end
    
    subgraph "External Systems"
        C
        E
        F
    end
```

Sources: [luigi/contrib/rdbms.py](), [luigi/contrib/postgres.py](), [luigi/contrib/sqla.py]()

### Integration Class Hierarchy

```mermaid
classDiagram
    class Target {
        exists()
        open()
    }
    class Task {
        requires()
        output()
        run()
    }
    
    Target <|-- PostgresTarget
    Target <|-- SQLAlchemyTarget
    Target <|-- BigQueryTarget
    Target <|-- ElasticsearchTarget
    PostgresTarget <|-- RedshiftTarget
    
    Task <|-- CopyToTable
    Task <|-- Query
    
    CopyToTable <|-- PostgresCopyToTable
    CopyToTable <|-- SQLAlchemyCopyToTable
    PostgresCopyToTable <|-- RedshiftS3CopyToTable
    
    Query <|-- PostgresQuery
    Query <|-- RedshiftQuery
    Query <|-- BigQueryRunQueryTask
    
    class PostgresTarget {
        host
        database
        user
        password
        table
        update_id
        touch()
        exists()
    }
    class SQLAlchemyTarget {
        connection_string
        target_table
        update_id
        touch()
        exists()
    }
    class CopyToTable {
        columns
        table
        run()
        copy()
    }
```

Sources: [luigi/contrib/rdbms.py](), [luigi/contrib/postgres.py](), [luigi/contrib/sqla.py](), [luigi/contrib/redshift.py](), [luigi/contrib/bigquery.py]()

## Common Database Integration Patterns

Luigi's database integrations generally follow these common patterns:

### Target Classes

Target classes represent the output of a task in a database. They provide:

1. A way to check if the task has been completed (`exists()` method)
2. A way to mark the task as complete (`touch()` method)
3. Database connection management

Most database targets use a marker table (typically named `table_updates`) to track task completion.

### Task Classes

Database tasks generally fall into two categories:

1. **CopyToTable tasks**: Copy data from an input source into a database table
2. **Query tasks**: Execute SQL queries against a database

Task classes usually provide:

1. Properties for database connection parameters (host, database, user, password)
2. Configuration for the target table (table name, columns)
3. Methods for reading data (e.g., `rows()`) or constructing queries

## SQLAlchemy Integration

SQLAlchemy integration provides a generic way to interact with any relational database supported by SQLAlchemy.

### SQLAlchemyTarget

The `SQLAlchemyTarget` class represents the output of a task in any database supported by SQLAlchemy.

```python
from luigi.contrib.sqla import SQLAlchemyTarget

target = SQLAlchemyTarget(
    connection_string="sqlite:///mydatabase.db",
    target_table="mytable",
    update_id="task_20210101"
)

# Check if task is complete
if target.exists():
    print("Task already completed")
else:
    # Mark as complete
    target.touch()
```

### CopyToTable

The `CopyToTable` class provides a template for copying data into a database table.

```python
from sqlalchemy import String, Integer
from luigi.contrib import sqla

class MyTask(sqla.CopyToTable):
    # Required attributes
    connection_string = "sqlite:///mydatabase.db"
    table = "mytable"
    
    # Column definitions: (name, type) tuples
    columns = [
        (["id", Integer], {"primary_key": True}),
        (["name", String(64)], {})
    ]
    
    # Optional attributes
    column_separator = "\t"  # Default separator in input files
    chunk_size = 5000        # Batch size for inserts
    reflect = False          # Set to True if table already exists
    
    def rows(self):
        # Generate or yield rows to insert
        for i in range(10):
            yield (i, f"name_{i}")
```

Key features:
- Works with any SQLAlchemy-supported database
- Can create tables dynamically based on column definitions
- Can reflect existing tables
- Supports batch inserts for better performance

Sources: [luigi/contrib/sqla.py:153-419]()

## PostgreSQL Integration

PostgreSQL integration provides specialized support for PostgreSQL databases.

### PostgresTarget

```python
from luigi.contrib.postgres import PostgresTarget

target = PostgresTarget(
    host="localhost",
    database="mydatabase",
    user="postgres",
    password="password",
    table="mytable",
    update_id="task_20210101"
)
```

### CopyToTable

```python
from luigi.contrib import postgres

class MyPostgresTask(postgres.CopyToTable):
    host = "localhost"
    database = "mydatabase"
    user = "postgres"
    password = "password"
    table = "mytable"
    
    # Column definitions: (name, type) tuples
    columns = [
        ("id", "SERIAL PRIMARY KEY"),
        ("name", "TEXT"),
        ("value", "NUMERIC")
    ]
    
    # Optional: Set null_values to handle NULL values
    null_values = (None, "NULL", "null")
    
    def rows(self):
        # Generate rows to insert
        for i in range(10):
            yield (i, f"name_{i}", i * 1.5)
```

Key features:
- Uses PostgreSQL's COPY command for efficient data loading
- Handles data escaping and NULL values
- Creates tables automatically if they don't exist

Sources: [luigi/contrib/postgres.py:165-712]()

## Amazon Redshift Integration

Redshift integration extends the PostgreSQL integration with Redshift-specific features, particularly loading data from Amazon S3.

### RedshiftTarget

```python
from luigi.contrib.redshift import RedshiftTarget

target = RedshiftTarget(
    host="my-cluster.region.redshift.amazonaws.com",
    database="mydatabase",
    user="redshift_user",
    password="password",
    table="mytable",
    update_id="task_20210101"
)
```

### S3CopyToTable

```python
from luigi.contrib.redshift import S3CopyToTable

class MyRedshiftTask(S3CopyToTable):
    # Connection parameters
    host = "my-cluster.region.redshift.amazonaws.com"
    database = "mydatabase"
    user = "redshift_user"
    password = "password"
    
    # Table parameters
    table = "mytable"
    columns = [
        ("id", "INTEGER"),
        ("name", "VARCHAR(255)")
    ]
    
    # AWS credentials - multiple options
    # Option 1: Using access key and secret
    aws_access_key_id = "YOUR_ACCESS_KEY_ID"
    aws_secret_access_key = "YOUR_SECRET_ACCESS_KEY"
    
    # Option 2: Using IAM role (preferred)
    # aws_account_id = "YOUR_AWS_ACCOUNT_ID"
    # aws_arn_role_name = "RedshiftLoadRole"
    
    # Load options
    copy_options = "DELIMITER ',' IGNOREHEADER 1 TIMEFORMAT 'auto'"
    
    def s3_load_path(self):
        return "s3://my-bucket/my-data-folder/"
```

### S3CopyJSONToTable

For loading JSON data:

```python
from luigi.contrib.redshift import S3CopyJSONToTable

class MyJSONRedshiftTask(S3CopyJSONToTable):
    # Connection and table parameters as above...
    
    # JSON-specific parameters
    jsonpath = "s3://my-bucket/jsonpath.json"
    copy_json_options = "GZIP"
```

Key features:
- Loads data from S3 using Redshift's COPY command
- Supports various authentication methods (access keys, IAM roles)
- Special handling for JSON data
- Table compression encoding support with three-tuple column definitions

Sources: [luigi/contrib/redshift.py:32-812]()

## Google BigQuery Integration

BigQuery integration provides specialized support for Google's BigQuery data warehouse.

### BigQueryTarget

```python
from luigi.contrib.bigquery import BigQueryTarget, BQTable

target = BigQueryTarget(
    project_id="my-gcp-project",
    dataset_id="mydataset",
    table_id="mytable",
    location="US"  # Optional region
)
```

### BigQueryClient

The `BigQueryClient` class provides low-level access to the BigQuery API:

```python
from luigi.contrib.bigquery import BigQueryClient

client = BigQueryClient()
client.dataset_exists(dataset)
client.table_exists(table)
client.make_dataset(dataset)
client.copy(source_table, dest_table)
client.run_job(project_id, job)
```

### BigQueryLoadTask

For loading data from Google Cloud Storage:

```python
from luigi.contrib.bigquery import BigQueryLoadTask, SourceFormat

class MyBigQueryLoadTask(BigQueryLoadTask):
    source_format = SourceFormat.CSV
    
    def source_uris(self):
        return ["gs://my-bucket/data/*.csv"]
    
    def output(self):
        return BigQueryTarget(
            project_id="my-gcp-project",
            dataset_id="mydataset",
            table_id="mytable"
        )
```

### BigQueryRunQueryTask

For running SQL queries:

```python
from luigi.contrib.bigquery import BigQueryRunQueryTask

class MyBigQueryQueryTask(BigQueryRunQueryTask):
    query = "SELECT * FROM mydataset.source_table LIMIT 1000"
    
    def output(self):
        return BigQueryTarget(
            project_id="my-gcp-project",
            dataset_id="mydataset",
            table_id="results_table"
        )
```

Key features:
- Integration with Google Cloud Storage for data loading
- Support for different source formats (CSV, JSON, Avro)
- Query execution with results stored in tables
- View creation and table extraction

Sources: [luigi/contrib/bigquery.py:58-875](), [luigi/contrib/bigquery_avro.py:19-111]()

## Elasticsearch Integration

Elasticsearch integration provides support for storing and querying data in Elasticsearch indexes.

### ElasticsearchTarget

```python
from luigi.contrib.esindex import ElasticsearchTarget

target = ElasticsearchTarget(
    host="localhost",
    port=9200,
    index="myindex",
    doc_type="mydoctype",
    update_id="task_20210101"
)
```

### CopyToIndex

```python
from luigi.contrib.esindex import CopyToIndex

class MyElasticsearchTask(CopyToIndex):
    host = "localhost"
    port = 9200
    index = "myindex"
    doc_type = "mydoctype"
    
    # Optional: Delete index if it exists
    purge_existing_index = True
    
    # Optional: Limit the history size of marker documents
    marker_index_hist_size = 1
    
    def docs(self):
        # Generate documents
        for i in range(10):
            yield {
                "_id": i,  # document ID
                "name": f"Document {i}",
                "value": i * 10
            }
```

Key features:
- Support for Elasticsearch 1.0.0 or newer
- Task tracking through a marker index
- Options for purging existing indexes
- Configurable history size for marker documents

Sources: [luigi/contrib/esindex.py:108-251](), [luigi/contrib/esindex.py:225-762]()

## Database Task History

Luigi can also use a database to track task execution history. This is configured in the luigi configuration file:

```ini
[task_history]
db_connection = sqlite:///luigi-task-hist.db
```

The task history system uses SQLAlchemy to connect to the database, so any database supported by SQLAlchemy can be used. The database contains tables for tasks, parameters, and events, allowing the Luigi web interface to display detailed task execution history.

Sources: [luigi/db_task_history.py:57-290]()

## Data Flow Patterns

Below is a diagram showing the typical data flow when copying data to a database:

```mermaid
flowchart LR
    A["Input Data"] -->|"read"| B["Luigi Task"]
    B -->|"transform"| C["Processed Data"]
    C -->|"write via\nCOPY/INSERT"| D["Database Table"]
    B -->|"record completion"| E["Marker Table"]
    
    subgraph "Target Database"
        D
        E
    end
```

And for query tasks:

```mermaid
flowchart LR
    A["Luigi Task"] -->|"constructs"| B["SQL Query"]
    B -->|"executes on"| C["Database"]
    C -->|"returns"| D["Query Results"]
    D -->|"stored in"| E["Results Table"]
    A -->|"record completion"| F["Marker Table"]
    
    subgraph "Target Database"
        C
        E
        F
    end
```

Sources: [luigi/contrib/rdbms.py:148-266](), [luigi/contrib/postgres.py:302-712](), [luigi/contrib/redshift.py:144-497](), [luigi/contrib/bigquery.py:487-706]()

---

# Page: Big Data Integrations

# Big Data Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luigi/contrib/hadoop.py](luigi/contrib/hadoop.py)
- [luigi/contrib/pyspark_runner.py](luigi/contrib/pyspark_runner.py)
- [luigi/contrib/s3.py](luigi/contrib/s3.py)
- [luigi/contrib/spark.py](luigi/contrib/spark.py)
- [test/contrib/hadoop_test.py](test/contrib/hadoop_test.py)
- [test/contrib/s3_test.py](test/contrib/s3_test.py)
- [test/contrib/spark_test.py](test/contrib/spark_test.py)
- [test/contrib/streaming_test.py](test/contrib/streaming_test.py)

</details>



This page documents Luigi's built-in integrations with big data processing frameworks and storage systems. We'll cover the classes and functions provided by Luigi for working with Hadoop, Spark, and related technologies. For database integrations like SQL databases and data warehouses, see [Database Integrations](#4.1). For details on how to execute tasks on remote systems, see [Remote Execution](#4.3).

## Overview

Luigi provides native support for several big data frameworks, enabling you to define and manage complex data processing pipelines that leverage these technologies. The primary integrations include:

1. **Hadoop MapReduce**: Run MapReduce jobs with Python mappers and reducers
2. **Apache Spark**: Submit Spark applications or write inline PySpark jobs
3. **Big Data Storage**: Integrations with S3, HDFS, and other storage systems

Here's how the big data integrations fit into Luigi's architecture:

```mermaid
flowchart TB
    subgraph "Luigi Core"
        Task["Task System"]
        Scheduler["Scheduler"]
        Workers["Worker System"]
    end
    
    subgraph "Big Data Integrations"
        Hadoop["HadoopJobTask"]
        Spark["SparkSubmitTask"]
        PySparkTask["PySparkTask"]
        Storage["Storage Targets"]
    end
    
    subgraph "External Systems"
        HadoopCluster["Hadoop Cluster"]
        SparkCluster["Spark Cluster"]
        HDFS["HDFS"]
        S3["Amazon S3"]
    end
    
    Task --> Hadoop
    Task --> Spark
    Task --> PySparkTask
    Task --> Storage
    
    Hadoop --> HadoopCluster
    Spark --> SparkCluster
    PySparkTask --> SparkCluster
    Storage --> HDFS
    Storage --> S3
    
    Scheduler --> Workers
    Workers --> Hadoop
    Workers --> Spark
    Workers --> PySparkTask
```

Sources: [luigi/contrib/hadoop.py:1-100](), [luigi/contrib/spark.py:1-40](), [luigi/contrib/s3.py:1-40]()

## Hadoop Integration

Luigi provides robust integration with Hadoop MapReduce through the `JobTask` class, which allows you to write map-reduce jobs in Python that run on a Hadoop cluster.

### Hadoop Task Classes

```mermaid
classDiagram
    Task <|-- BaseHadoopJobTask
    BaseHadoopJobTask <|-- JobTask
    JobTask <-- HadoopJobRunner
    JobTask <-- LocalJobRunner
    
    class Task {
        +run()
        +requires()
        +output()
    }
    
    class BaseHadoopJobTask {
        +jobconfs()
        +init_local()
        +init_hadoop()
        +job_runner()
    }
    
    class JobTask {
        +mapper()
        +combiner()
        +reducer()
        +init_mapper()
        +init_combiner()
        +init_reducer()
        +n_reduce_tasks
    }
    
    class HadoopJobRunner {
        +run_job()
        +streaming_jar
        +jobconfs
        +libjars
    }
    
    class LocalJobRunner {
        +run_job()
    }
```

Sources: [luigi/contrib/hadoop.py:664-821](), [luigi/contrib/hadoop.py:385-586](), [luigi/contrib/hadoop.py:600-662]()

### Creating a Hadoop MapReduce Job

To create a Hadoop MapReduce job, you need to:
1. Subclass `luigi.contrib.hadoop.JobTask`
2. Implement `mapper()` and `reducer()` methods
3. Define inputs and outputs

Here's how to define a Hadoop MapReduce job in Luigi:

```python
class WordCountJob(luigi.contrib.hadoop.JobTask):
    # Optional: Set the number of reduce tasks
    n_reduce_tasks = 25
    
    def mapper(self, line):
        # Process each line and emit key-value pairs
        for word in line.strip().split():
            yield word, 1
            
    def reducer(self, word, counts):
        # Process values for each key and emit result
        yield word, sum(counts)
    
    def requires(self):
        # Specify dependencies
        return MyInputTask()
    
    def output(self):
        # Specify output location
        return luigi.contrib.hdfs.HdfsTarget('/path/to/output')
```

Sources: [luigi/contrib/hadoop.py:777-790](), [test/contrib/hadoop_test.py:65-79]()

### Job Execution Flow

When a Hadoop job is executed, Luigi follows this sequence:

```mermaid
sequenceDiagram
    participant Client as "Luigi Client"
    participant Scheduler as "Luigi Scheduler"
    participant Worker as "Luigi Worker"
    participant JobRunner as "HadoopJobRunner"
    participant Hadoop as "Hadoop Cluster"
    
    Client->>Scheduler: Build task
    Scheduler->>Worker: Execute task
    Worker->>JobRunner: run_job()
    JobRunner->>JobRunner: Create package archive
    JobRunner->>JobRunner: Dump job instance
    JobRunner->>Hadoop: Submit streaming job
    Hadoop->>Hadoop: Execute mappers
    Hadoop->>Hadoop: Execute reducers
    Hadoop-->>JobRunner: Job completed
    JobRunner-->>Worker: Task completed
    Worker-->>Scheduler: Update status
    Scheduler-->>Client: Done
```

Sources: [luigi/contrib/hadoop.py:414-576]()

### Job Runner Configuration

Luigi provides multiple job runners for Hadoop:

1. **`HadoopJobRunner`** - Submits jobs to a Hadoop cluster
2. **`DefaultHadoopJobRunner`** - Uses configuration from luigi.cfg
3. **`LocalJobRunner`** - Runs Hadoop jobs locally (useful for testing)

The job runner is configured either by overriding the `job_runner()` method or through Luigi's configuration system.

```python
# Override job_runner() method
def job_runner(self):
    return luigi.contrib.hadoop.HadoopJobRunner(
        streaming_jar='/path/to/hadoop-streaming.jar',
        hadoop_version='2.7.3',
        jobconfs={
            'mapred.reduce.tasks': '10',
            'mapred.job.name': 'MyCustomName'
        }
    )
```

Sources: [luigi/contrib/hadoop.py:394-412](), [luigi/contrib/hadoop.py:588-596](), [luigi/contrib/hadoop.py:600-662]()

## Spark Integration

Luigi integrates with Apache Spark through the `SparkSubmitTask` class, which provides a wrapper around the `spark-submit` command, and the `PySparkTask` class, which allows you to write PySpark code directly in your Luigi tasks.

### Spark Task Classes

```mermaid
flowchart TD
    Task["luigi.Task"] --> ExternalProgramTask["ExternalProgramTask"]
    ExternalProgramTask --> SparkSubmitTask["SparkSubmitTask"]
    SparkSubmitTask --> PySparkTask["PySparkTask"]
    
    SparkSubmitTask -- "uses" --> SparkSubmit["spark-submit command"]
    PySparkTask -- "uses" --> PySparkRunner["PySparkRunner\n(pyspark_runner.py)"]
    
    SparkSubmit -- "submits" --> SparkApplication["Spark Application"]
    PySparkRunner -- "executes" --> SparkContext["SparkContext/\nSparkSession"]
```

Sources: [luigi/contrib/spark.py:37-265](), [luigi/contrib/spark.py:266-369](), [luigi/contrib/pyspark_runner.py:19-135]()

### Using SparkSubmitTask

`SparkSubmitTask` is used to submit an external Spark application (jar or Python file) to a Spark cluster:

```python
class MySparkJob(luigi.contrib.spark.SparkSubmitTask):
    # Define the application to run
    app = 'path/to/my_spark_app.py'  # or .jar file
    
    # Optional configurations
    master = 'yarn'
    deploy_mode = 'cluster'
    conf = {'spark.executor.memory': '4g'}
    jars = ['additional.jar']
    py_files = ['helper.py']
    
    def app_options(self):
        # Arguments to pass to the Spark application
        return ['arg1', 'arg2']
    
    def output(self):
        return luigi.LocalTarget('output_path')
```

The `SparkSubmitTask` generates a `spark-submit` command with all the specified parameters.

Sources: [luigi/contrib/spark.py:37-204](), [luigi/contrib/spark.py:230-234](), [test/contrib/spark_test.py:50-76]()

### Using PySparkTask

`PySparkTask` allows you to write Spark code directly in your Luigi task:

```python
class MyPySparkJob(luigi.contrib.spark.PySparkTask):
    def input(self):
        return luigi.LocalTarget('input_path')
    
    def output(self):
        return luigi.LocalTarget('output_path')
    
    def main(self, sc, *args):
        # Your PySpark code here
        lines = sc.textFile(self.input().path)
        word_counts = lines.flatMap(lambda line: line.split()) \
                          .map(lambda word: (word, 1)) \
                          .reduceByKey(lambda a, b: a + b)
        word_counts.saveAsTextFile(self.output().path)
```

When executed, Luigi will:
1. Pickle the task
2. Run `pyspark_runner.py` on the Spark cluster
3. Unpickle the task on the driver
4. Call the `main()` method with a SparkContext

Sources: [luigi/contrib/spark.py:266-369](), [luigi/contrib/pyspark_runner.py:19-135](), [test/contrib/spark_test.py:89-99]()

### PySparkTask with SparkSession

For Spark 2.0+, you can use SparkSession instead of SparkContext:

```python
class MyPySparkSessionJob(luigi.contrib.spark.PySparkTask):
    def main(self, spark, *args):
        # 'spark' is a SparkSession
        df = spark.read.json(self.input().path)
        df.createOrReplaceTempView("data")
        result = spark.sql("SELECT * FROM data WHERE value > 10")
        result.write.parquet(self.output().path)
```

To enable this behavior, set `use_spark_session=True` in the `[pyspark_runner]` section of your Luigi configuration.

Sources: [luigi/contrib/pyspark_runner.py:66-92](), [test/contrib/spark_test.py:101-110](), [test/contrib/spark_test.py:329-358]()

## Big Data Storage Integrations

Luigi integrates with various storage systems commonly used in big data applications, including HDFS and S3.

### Storage Target Hierarchy

```mermaid
classDiagram
    Target <|-- FileSystemTarget
    FileSystemTarget <|-- HdfsTarget
    FileSystemTarget <|-- S3Target
    FileSystemTarget <|-- GCSTarget
    S3Target <|-- S3FlagTarget
    S3FlagTarget <|-- S3EmrTarget
    
    class Target {
        +exists()
        +open()
    }
    
    class FileSystemTarget {
        +path
        +fs
        +format
    }
    
    class HdfsTarget {
        +format
        +fs
        +move()
        +move_dir()
    }
    
    class S3Target {
        +fs: S3Client
        +format
        +s3_options
    }
    
    class S3FlagTarget {
        +flag: str
    }
```

Sources: [luigi/contrib/s3.py:643-676](), [luigi/contrib/s3.py:678-723]()

### HDFS Integration

Luigi provides an HDFS client and target implementation for working with Hadoop Distributed File System:

```python
# Read from and write to HDFS
hdfs_input = luigi.contrib.hdfs.HdfsTarget('/hdfs/path/to/input')
hdfs_output = luigi.contrib.hdfs.HdfsTarget('/hdfs/path/to/output')

# With format specification
output = luigi.contrib.hdfs.HdfsTarget(
    '/hdfs/path/to/output',
    format=luigi.format.Nop  # For binary files
)

# Use with Hadoop jobs
class MyHadoopJob(luigi.contrib.hadoop.JobTask):
    def requires(self):
        return MyHdfsInputTask()
        
    def output(self):
        return luigi.contrib.hdfs.HdfsTarget('/hdfs/path/to/output')
```

Hadoop jobs automatically work with HDFS targets.

Sources: [luigi/contrib/hadoop.py:547-562]()

### S3 Integration

Luigi's S3 integration allows tasks to read from and write to Amazon S3:

```python
# Create an S3 target
s3_target = luigi.contrib.s3.S3Target('s3://bucket/path/to/file')

# With additional options
s3_target = luigi.contrib.s3.S3Target(
    's3://bucket/path/to/file',
    client=custom_s3_client,
    format=luigi.format.Nop
)

# For EMR output directories with success flags
s3_flag_target = luigi.contrib.s3.S3FlagTarget(
    's3://bucket/path/to/dir/',
    flag='_SUCCESS'
)
```

When used with Hadoop jobs, S3 targets are automatically supported through Hadoop's S3 filesystem implementation.

Sources: [luigi/contrib/s3.py:643-676](), [luigi/contrib/s3.py:678-723](), [luigi/contrib/hadoop.py:547-562]()

### Configuring S3 Access

S3 access can be configured in several ways:

1. **In the Luigi configuration file**:
```ini
[s3]
aws_access_key_id = YOUR_ACCESS_KEY
aws_secret_access_key = YOUR_SECRET_KEY
```

2. **In code when creating the client**:
```python
client = luigi.contrib.s3.S3Client(
    aws_access_key_id='YOUR_ACCESS_KEY', 
    aws_secret_access_key='YOUR_SECRET_KEY'
)
s3_target = luigi.contrib.s3.S3Target('s3://bucket/path', client=client)
```

3. **Using AWS environment variables or IAM roles**:
If no credentials are provided, boto3 will use its default credential resolution chain.

Sources: [luigi/contrib/s3.py:77-147](), [test/contrib/s3_test.py:171-197]()

## Integration Example: Word Count Pipeline

Here's an example of a Luigi pipeline that uses Hadoop and Spark to process data stored in S3:

```mermaid
flowchart TD
    RawData["S3Target\ns3://data/raw/"]
    WordCountMap["HadoopJobTask\nWordCount"]
    SparkAnalysis["PySparkTask\nWordAnalysis"]
    FinalOutput["S3FlagTarget\ns3://data/processed/"]
    
    RawData --> WordCountMap
    WordCountMap --> SparkAnalysis
    SparkAnalysis --> FinalOutput
```

```python
class RawDataInput(luigi.Task):
    def output(self):
        return luigi.contrib.s3.S3Target('s3://data/raw/input.txt')

class WordCount(luigi.contrib.hadoop.JobTask):
    def requires(self):
        return RawDataInput()
        
    def output(self):
        return luigi.contrib.s3.S3Target('s3://data/intermediate/word_counts')
        
    def mapper(self, line):
        for word in line.strip().split():
            yield word, 1
            
    def reducer(self, word, counts):
        yield word, sum(counts)

class WordAnalysis(luigi.contrib.spark.PySparkTask):
    def requires(self):
        return WordCount()
        
    def output(self):
        return luigi.contrib.s3.S3FlagTarget('s3://data/processed/')
        
    def main(self, sc, *args):
        # Read word counts from previous step
        word_counts = sc.textFile(self.input().path)
        
        # Perform additional analysis
        result = word_counts.map(lambda line: line.split('\t')) \
                           .filter(lambda x: int(x[1]) > 5) \
                           .sortBy(lambda x: -int(x[1]))
        
        # Save results
        result.saveAsTextFile(self.output().path)
```

Sources: [luigi/contrib/hadoop.py:777-790](), [luigi/contrib/spark.py:266-316](), [test/contrib/hadoop_test.py:65-79](), [test/contrib/spark_test.py:89-99]()

## Configuration Reference

### Hadoop Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `hadoop.streaming-jar` | Path to Hadoop streaming jar | - |
| `hadoop.python-executable` | Python executable to use on Hadoop nodes | `python` |
| `hadoop.scheduler` | Hadoop scheduler to use (fair or capacity) | `fair` |
| `hadoop.pool` | Default pool for Hadoop jobs | - |

Sources: [luigi/contrib/hadoop.py:65-72](), [luigi/contrib/hadoop.py:445-447](), [luigi/contrib/hadoop.py:679-703]()

### Spark Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `spark.spark-submit` | Path to spark-submit executable | `spark-submit` |
| `spark.master` | Spark master URL | - |
| `spark.deploy-mode` | Deployment mode (client or cluster) | - |
| `spark.jars` | Comma-separated list of jars | - |
| `spark.packages` | Comma-separated list of Maven coordinates | - |
| `spark.py-files` | Python files to be distributed to executors | - |
| `spark.files` | Files to be distributed to executors | - |
| `spark.conf` | Spark configuration properties | - |
| `spark.py-packages` | Python packages to include in PySpark jobs | - |

Sources: [luigi/contrib/spark.py:90-181](), [luigi/contrib/spark.py:285-297]()

### S3 Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `s3.aws_access_key_id` | AWS access key ID | - |
| `s3.aws_secret_access_key` | AWS secret access key | - |
| `s3.aws_session_token` | AWS session token | - |
| `s3.aws_role_arn` | AWS role ARN for role assumption | - |
| `s3.aws_role_session_name` | Session name when assuming role | - |

Sources: [luigi/contrib/s3.py:492-508](), [luigi/contrib/s3.py:77-147]()

## Additional Notes

- When using PySpark, you can distribute Python packages to Spark executors using the `py_packages` parameter.
- For Hadoop jobs, you can attach Python packages using the `attach()` function.
- Both Hadoop and Spark integrations support various execution modes (local, cluster).
- For production workloads, it's recommended to use a central Luigi scheduler.

Sources: [luigi/contrib/spark.py:349-368](), [luigi/contrib/hadoop.py:75-81]()

---

# Page: Remote Execution

# Remote Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luigi/contrib/__init__.py](luigi/contrib/__init__.py)
- [luigi/contrib/ftp.py](luigi/contrib/ftp.py)
- [luigi/contrib/ssh.py](luigi/contrib/ssh.py)
- [luigi/contrib/webhdfs.py](luigi/contrib/webhdfs.py)
- [luigi/local_target.py](luigi/local_target.py)
- [test/_test_ftp.py](test/_test_ftp.py)
- [test/contrib/cascading_test.py](test/contrib/cascading_test.py)
- [test/contrib/test_ssh.py](test/contrib/test_ssh.py)
- [test/local_target_test.py](test/local_target_test.py)
- [test/test_ssh.py](test/test_ssh.py)

</details>



Remote Execution in Luigi enables tasks to interact with remote systems via SSH, FTP, and SFTP protocols. This functionality allows Luigi workflows to read files from, write files to, and execute commands on remote servers, all while maintaining Luigi's consistent interface for task dependencies and outputs.

## Overview

Luigi's remote execution capabilities are part of its integration ecosystem, allowing workflows to interact with systems that aren't directly accessible from the machine where Luigi is running. The remote execution modules provide:

1. Remote file access and manipulation
2. Remote command execution (SSH only)
3. SSH tunneling for secure communication
4. Atomic file operations to ensure task output consistency

```mermaid
graph TD
    subgraph "Luigi Core"
        LS["LocalFileSystem"]
        LT["LocalTarget"]
        FS["FileSystem<br>Interface"]
        T["Target<br>Interface"]
    end

    subgraph "Remote Execution"
        SSH["SSH Module"]
        FTP["FTP Module"]
        
        SSH --> RSH["RemoteContext"]
        SSH --> RSFS["RemoteFileSystem<br>(SSH)"]
        SSH --> RST["RemoteTarget<br>(SSH)"]
        
        FTP --> RFTP["RemoteFileSystem<br>(FTP/SFTP)"]
        FTP --> RFTT["RemoteTarget<br>(FTP/SFTP)"]
    end
    
    FS --> LS
    FS --> RSFS
    FS --> RFTP
    
    T --> LT
    T --> RST
    T --> RFTT
```

Sources: [luigi/contrib/ssh.py:65-162](), [luigi/contrib/ssh.py:315-355](), [luigi/contrib/ftp.py:46-340](), [luigi/contrib/ftp.py:367-444]()

## SSH Remote Execution

The SSH module provides three main components: `RemoteContext` for executing commands, `RemoteFileSystem` for filesystem operations, and `RemoteTarget` for Luigi task integration.

### RemoteContext

The `RemoteContext` class enables running commands on remote machines by wrapping SSH command execution.

```mermaid
classDiagram
    class RemoteContext {
        +host
        +username
        +key_file
        +connect_timeout
        +port
        +no_host_key_check
        +sshpass
        +tty
        +Popen(cmd, **kwargs)
        +check_output(cmd)
        +tunnel(local_port, remote_port, remote_host)
    }
```

Key features:
- Execute commands via SSH with customizable authentication options
- Capture command outputs and handle errors
- Create SSH tunnels for secure communication through firewalls

Example usage:
```python
# Create a context for remote operations
context = RemoteContext("remote.example.com", username="luigi", key_file="/path/to/key")

# Execute a command and get output
output = context.check_output(["ls", "-la"])

# Open a tunnel from local port 8080 to remote port 80
with context.tunnel(8080, 80):
    # Do something using the tunnel
    pass
```

Sources: [luigi/contrib/ssh.py:65-156]()

### RemoteFileSystem

The `RemoteFileSystem` class implements Luigi's `FileSystem` interface for SSH connections.

```mermaid
classDiagram
    FileSystem <|-- RemoteFileSystem
    RemoteFileSystem --> RemoteContext
    
    class FileSystem {
        +exists(path)
        +remove(path)
        +mkdir(path)
        +listdir(path)
    }
    
    class RemoteFileSystem {
        +remote_context
        +exists(path)
        +isdir(path)
        +listdir(path)
        +remove(path, recursive)
        +mkdir(path, parents, raise_if_exists)
        +put(local_path, path)
        +get(path, local_path)
    }
    
    class RemoteContext {
        +host
        +check_output(cmd)
    }
```

This class provides methods to:
- Check if files or directories exist on the remote server
- Create, list, and remove directories
- Copy files to and from the remote server

Sources: [luigi/contrib/ssh.py:158-273]()

### RemoteTarget

`RemoteTarget` extends Luigi's `FileSystemTarget` to support reading and writing files on remote servers via SSH.

```mermaid
classDiagram
    FileSystemTarget <|-- RemoteTarget
    RemoteTarget --> RemoteFileSystem
    RemoteTarget --> AtomicRemoteFileWriter
    
    class FileSystemTarget {
        +path
        +exists()
        +open(mode)
    }
    
    class RemoteTarget {
        +path
        +format
        +fs
        +exists()
        +open(mode)
        +put(local_path)
        +get(local_path)
    }
    
    class AtomicRemoteFileWriter {
        +fs
        +path
        +tmp_path
        +close()
    }
```

`RemoteTarget` provides the core functionality for Luigi tasks to:
- Create outputs on remote servers
- Read inputs from remote servers
- Perform atomic file operations to ensure consistency

Sources: [luigi/contrib/ssh.py:315-355](), [luigi/contrib/ssh.py:276-314]()

### Remote Execution Flow

The following diagram illustrates the flow of operations when writing to a remote target:

```mermaid
sequenceDiagram
    participant Task as "Luigi Task"
    participant RT as "RemoteTarget"
    participant ARW as "AtomicRemoteFileWriter"
    participant RC as "RemoteContext"
    participant Remote as "Remote Server"
    
    Task->>RT: open('w')
    RT->>ARW: create writer
    ARW->>RC: prepare command
    RC->>Remote: cat > tmp_file
    
    Task->>ARW: write data
    ARW->>Remote: stream data
    
    Task->>ARW: close()
    ARW->>RC: check_output(mv tmp_file final_path)
    RC->>Remote: move temp file to final location
```

Sources: [luigi/contrib/ssh.py:276-314](), [luigi/contrib/ssh.py:115-121]()

## FTP/SFTP Remote Execution

Similar to SSH, the FTP module provides classes for interacting with remote FTP and SFTP servers.

### RemoteFileSystem for FTP

The `RemoteFileSystem` class in the FTP module connects to FTP/SFTP servers and provides methods for file operations.

```mermaid
classDiagram
    class RemoteFileSystem {
        +host
        +username
        +password
        +port
        +tls
        +timeout
        +sftp
        +pysftp_conn_kwargs
        +connect()
        +close()
        +exists(path, mtime)
        +remove(path, recursive)
        +put(local_path, path, atomic)
        +get(path, local_path)
        +listdir(path)
    }
```

Key features:
- Support for both FTP and SFTP protocols
- Optional TLS encryption for FTP
- Recursive directory operations
- Atomic file uploads with temporary files

Sources: [luigi/contrib/ftp.py:46-340]()

### RemoteTarget for FTP

The `RemoteTarget` class for FTP integrates with Luigi's task system to allow reading and writing files on FTP servers.

```mermaid
classDiagram
    FileSystemTarget <|-- RemoteTarget
    RemoteTarget --> RemoteFileSystem
    RemoteTarget --> AtomicFtpFile
    
    class FileSystemTarget {
        +path
        +exists()
        +open(mode)
    }
    
    class RemoteTarget {
        +path
        +mtime
        +format
        +tls
        +timeout
        +sftp
        +fs
        +exists()
        +open(mode)
        +put(local_path, atomic)
        +get(local_path)
    }
    
    class AtomicFtpFile {
        +fs
        +path
        +move_to_final_destination()
    }
```

Unlike the SSH implementation, FTP `RemoteTarget` downloads files to a local temporary location when reading and uploads from temporary files when writing.

Sources: [luigi/contrib/ftp.py:367-444](), [luigi/contrib/ftp.py:342-366]()

### FTP Remote File Operations

This diagram shows the flow for reading and writing files with the FTP `RemoteTarget`:

```mermaid
flowchart TD
    subgraph "Writing to FTP"
        W1["Create AtomicFtpFile"] --> W2["Write to local temp file"]
        W2 --> W3["close() called"]
        W3 --> W4["Upload temp file to FTP server"]
        W4 --> W5["Rename on server to final path"]
    end
    
    subgraph "Reading from FTP"
        R1["open('r') called"] --> R2["Create temporary directory"]
        R2 --> R3["Download file from FTP"]
        R3 --> R4["Read from local copy"]
        R4 --> R5["Clean up temp files when done"]
    end
```

Sources: [luigi/contrib/ftp.py:395-436](), [luigi/contrib/ftp.py:238-290]()

## Comparison of Remote Execution Methods

| Feature | SSH | FTP | SFTP |
|---------|-----|-----|------|
| **File Operations** | Yes | Yes | Yes |
| **Command Execution** | Yes | No | No |
| **Encryption** | Always | Optional (TLS) | Always |
| **Authentication** | Password, Key-based | Password | Password, Key-based |
| **Tunneling** | Yes | No | No |
| **Atomic Writes** | Yes | Yes | Yes |
| **File Streaming** | Direct | Via temp files | Via temp files |

Sources: [luigi/contrib/ssh.py](), [luigi/contrib/ftp.py]()

## Implementation Details

### Remote Target Reading and Writing

When writing to a remote target, Luigi follows these steps to ensure atomicity:

1. Create a temporary file path with a random suffix
2. Stream data to the temporary file
3. Upon closing, move the temporary file to the final location
4. Clean up if any step fails

For SSH:
```mermaid
graph TD
    A["Create AtomicRemoteFileWriter"] --> B["Generate tmp path with random suffix"]
    B --> C["Stream data using 'cat > tmp_path'"]
    C --> D["Close called?"]
    D -->|"Yes"| E["Move tmp file to final path"]
    D -->|"No"| F["Clean up tmp file in destructor"]
```

Sources: [luigi/contrib/ssh.py:276-314]()

For FTP:
```mermaid
graph TD
    A["Create AtomicFtpFile"] --> B["Write to local temp file"]
    B --> C["Close called?"]
    C -->|"Yes"| D["Upload file to server with tmp name"]
    D --> E["Rename to final path on server"]
    C -->|"No"| F["Local temp file cleaned up"]
```

Sources: [luigi/contrib/ftp.py:342-366]()

### SSH Tunneling

Luigi's SSH module provides a convenient way to create SSH tunnels for secure communication:

```mermaid
sequenceDiagram
    participant Client as "Local Client"
    participant Context as "RemoteContext"
    participant SSH as "SSH Process"
    participant Remote as "Remote Server"
    
    Client->>Context: tunnel(local_port, remote_port, remote_host)
    Context->>SSH: Start SSH with port forwarding
    SSH->>Remote: Connect and set up tunnel
    Remote-->>SSH: "ready" signal
    SSH-->>Context: Forward "ready" signal
    Context-->>Client: Yield control (tunnel established)
    
    Note over Client,Remote: Client uses tunnel by connecting to local_port
    
    Client-->>Context: Exit context manager
    Context-->>SSH: Close stdin
    SSH-->>Remote: Close connection
```

Sources: [luigi/contrib/ssh.py:135-156]()

## Usage Examples

### SSH Remote Task Example

The following example demonstrates a Luigi task that uses SSH to execute a command and write the result to a remote file:

```python
import luigi
from luigi.contrib.ssh import RemoteTarget

class SSHTaskExample(luigi.Task):
    host = luigi.Parameter(default="remote.example.com")
    username = luigi.Parameter(default="luigi")
    key_file = luigi.Parameter(default="/path/to/key")
    
    def output(self):
        return RemoteTarget("/path/on/remote/output.txt",
                           host=self.host,
                           username=self.username,
                           key_file=self.key_file)
    
    def run(self):
        with self.output().open('w') as f:
            f.write("Task executed successfully")
```

### FTP Remote Task Example

This example shows a task that downloads a file from FTP, processes it, and uploads the result:

```python
import luigi
from luigi.contrib.ftp import RemoteTarget

class FTPTaskExample(luigi.Task):
    host = luigi.Parameter(default="ftp.example.com")
    username = luigi.Parameter(default="user")
    password = luigi.Parameter(default="pass")
    
    def output(self):
        return RemoteTarget("/path/on/ftp/output.txt",
                           host=self.host,
                           username=self.username,
                           password=self.password)
    
    def run(self):
        # Download input file to local system
        input_target = RemoteTarget("/path/on/ftp/input.txt",
                                   host=self.host,
                                   username=self.username,
                                   password=self.password)
        local_input = "/tmp/local_input.txt"
        input_target.get(local_input)
        
        # Process the file locally
        with open(local_input, 'r') as in_file, open("/tmp/local_output.txt", 'w') as out_file:
            # Some processing here
            out_file.write(in_file.read().upper())
        
        # Upload result
        self.output().put("/tmp/local_output.txt")
```

## Best Practices

1. **Use atomic writes**: Always use the standard `open('w')` method which ensures atomic operations rather than manually copying files.

2. **Handle SSH key authentication properly**: For production systems, prefer key-based authentication over passwords.

3. **Consider timeouts**: For unreliable connections, set appropriate timeouts to avoid hanging tasks.

4. **Clean up temporary files**: Be aware that the FTP implementation uses local temporary files that could accumulate if tasks are interrupted abnormally.

5. **Use tunneling for sensitive services**: When accessing remote services that aren't publicly accessible or secure, leverage SSH tunneling.

6. **Error handling**: Remote operations are more prone to failures than local ones; implement proper retry logic and error handling.

Sources: [luigi/contrib/ssh.py:276-314](), [luigi/contrib/ftp.py:395-436]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/luigi_patterns.rst](doc/luigi_patterns.rst)
- [examples/execution_summary_example.py](examples/execution_summary_example.py)
- [examples/per_task_retry_policy.py](examples/per_task_retry_policy.py)
- [luigi/execution_summary.py](luigi/execution_summary.py)
- [luigi/retcodes.py](luigi/retcodes.py)
- [luigi/tools/range.py](luigi/tools/range.py)
- [luigi/util.py](luigi/util.py)
- [test/decorator_test.py](test/decorator_test.py)
- [test/execution_summary_test.py](test/execution_summary_test.py)
- [test/range_test.py](test/range_test.py)
- [test/retcodes_test.py](test/retcodes_test.py)
- [test/util_test.py](test/util_test.py)

</details>



This page provides in-depth coverage of advanced Luigi functionality and patterns for users already familiar with the basic concepts. Here you'll find techniques for more sophisticated workflow design, task composition, error handling, and scheduling. For basic concepts of Luigi, see [Core Concepts](#2).

## Task Composition and Parameter Inheritance

Luigi provides several powerful utilities for composing tasks and managing parameter inheritance between dependent tasks, allowing you to write cleaner, more maintainable code.

### Inheritance Decorators

Luigi offers specialized decorators to facilitate task composition and parameter passing.

```mermaid
graph TB
    subgraph "Task Parameter Management"
        A["@inherits"] --> B["Parameter Inheritance"]
        C["@requires"] --> B
        D["@copies"] --> B
        E["@delegates"] --> F["Method Delegation"]
    end
    
    subgraph "Examples"
        G["ParentTask\n(param1, param2)"] --> |"@inherits"| H["ChildTask"]
        G --> |"@requires"| I["RequiresTask"]
        G --> |"@copies"| J["CopyTask"]
        K["SubTask"] --> |"@delegates"| L["DelegatorTask"]
    end
```

Sources: [luigi/util.py:146-218](), [luigi/util.py:227-352](), [luigi/util.py:354-387](), [luigi/util.py:389-428]()

#### The `inherits` Decorator

The `inherits` decorator allows a task to inherit parameters from another task without establishing a dependency relationship.

```python
@inherits(TaskA)
class TaskB(luigi.Task):
    param_b = luigi.Parameter()
    
    def requires(self):
        return self.clone(TaskA)  # or self.clone_parent()
```

Key features:
- Copies parameters (only) from one task class to another
- Provides `clone_parent()` method (for single inheritance) or `clone_parents()` (for multiple inheritance)
- Allows referenced parameters to be used in child task

Sources: [luigi/util.py:247-324]()

#### The `requires` Decorator

The `requires` decorator combines parameter inheritance with automatic dependency generation.

```python
@requires(TaskA)
class TaskB(luigi.Task):
    param_b = luigi.Parameter()
    
    # No need to implement requires() - automatically created
```

This is equivalent to:

```python
@inherits(TaskA)
class TaskB(luigi.Task):
    param_b = luigi.Parameter()
    
    def requires(self):
        return self.clone_parent()
```

You can also use `requires` with multiple parent tasks:

```python
@requires(TaskA, TaskB)
class TaskC(luigi.Task):
    # Automatically gets requires() that returns both TaskA and TaskB
```

Sources: [luigi/util.py:327-351]()

#### The `delegates` Decorator

The `delegates` decorator allows a task to call methods on subtasks.

```python
@delegates
class MyTask(luigi.Task):
    def subtasks(self):
        return [SubtaskA(), SubtaskB()]
        
    def run(self):
        # Can call methods on subtasks
        result = self.subtasks()[0].some_method()
```

Sources: [luigi/util.py:389-428]()

#### The `copies` Decorator

The `copies` decorator creates a task that simply copies the output of another task.

```python
@copies(SourceTask)
class CopyTask(luigi.Task):
    def output(self):
        # Define different output location
        return luigi.LocalTarget('/new/path')
```

Sources: [luigi/util.py:354-387]()

### Common Parameter Patterns

The `common_params` function extracts parameters common to two task classes:

```python
class TaskA(luigi.Task):
    param1 = luigi.Parameter()
    param2 = luigi.Parameter()

@inherits(TaskA)
class TaskB(luigi.Task):
    param3 = luigi.Parameter()
    
    def requires(self):
        return TaskA(**common_params(self, TaskA))
```

Another useful utility is the `previous` function, which returns a previous instance of the same task:

```python
# For a daily task, gets yesterday's task
prev_task = previous(my_daily_task)
```

Sources: [luigi/util.py:230-244](), [luigi/util.py:431-466]()

## Advanced Scheduling with Range Tools

Luigi's range tools help manage recurring tasks (daily, hourly, etc.) with contiguous execution, automatically filling in gaps from failures or missed periods.

```mermaid
classDiagram
    RangeBase <|-- RangeDailyBase
    RangeBase <|-- RangeHourlyBase
    RangeBase <|-- RangeByMinutesBase
    RangeBase <|-- RangeMonthly
    RangeDailyBase <|-- RangeDaily
    RangeHourlyBase <|-- RangeHourly
    RangeByMinutesBase <|-- RangeByMinutes
    
    class RangeBase {
        +of: TaskParameter
        +start: Parameter
        +stop: Parameter
        +reverse: BoolParameter
        +task_limit: IntParameter
        +requires()
        +missing_datetimes()
    }
    
    class RangeDailyBase {
        +start: DateParameter
        +stop: DateParameter
        +days_back: IntParameter
        +days_forward: IntParameter
    }
    
    class RangeHourlyBase {
        +start: DateHourParameter
        +stop: DateHourParameter
        +hours_back: IntParameter
        +hours_forward: IntParameter
    }
    
    class RangeDaily {
        +bulk_complete optimization
    }
    
    class RangeHourly {
        +bulk_complete optimization
    }
```

Sources: [luigi/tools/range.py:70-276](), [luigi/tools/range.py:279-339](), [luigi/tools/range.py:341-404](), [luigi/tools/range.py:406-486](), [luigi/tools/range.py:642-750](), [luigi/tools/range.py:716-750](), [luigi/tools/range.py:742-769](), [luigi/tools/range.py:771-796]()

### Using Range Tools for Recurring Tasks

Range tools help ensure that tasks run for all required time periods, even if failures occur:

```python
# Ensure MyDailyTask runs for every day since Jan 1, 2015
luigi.build([
    RangeDaily(of=MyDailyTask, start='2015-01-01')
])
```

Range tools provided:
- `RangeDaily` - for tasks with `DateParameter`
- `RangeHourly` - for tasks with `DateHourParameter`
- `RangeByMinutes` - for tasks with `DateMinuteParameter`
- `RangeMonthly` - for tasks with `MonthParameter`

Sources: [luigi/tools/range.py:716-750](), [luigi/tools/range.py:742-769](), [luigi/tools/range.py:771-796](), [luigi/tools/range.py:642-750]()

### Backfilling Tasks

You can backfill tasks over a specific time range by specifying both `start` and `stop` parameters:

```bash
luigi --module my_module RangeDaily --of MyTask --start 2022-01-01 --stop 2022-02-01
```

This executes `MyTask` for all dates from January 1, 2022 through January 31, 2022.

Sources: [doc/luigi_patterns.rst:89-101]()

### Efficient Bulk Completion Checks

The optimized `RangeDaily` and `RangeHourly` classes use bulk completion checking to efficiently determine which tasks need to run:

1. They first try to use the task's `bulk_complete` method if available
2. If `bulk_complete` is not available, they infer completion from filesystem patterns

This makes scheduling large ranges of tasks much more efficient than checking each task individually.

Sources: [luigi/tools/range.py:729-739](), [luigi/tools/range.py:761-768](), [luigi/tools/range.py:786-796]()

## Error Handling and Workflow Monitoring

Luigi provides robust tools for monitoring workflows and handling errors.

### Execution Summaries

Luigi generates detailed execution summaries at the end of workflow runs, categorizing tasks by their status.

```mermaid
graph TD
    A["Worker Execution"] --> B["Task Status Tracking"]
    B --> C["_summary_dict()"]
    C --> D["_summary_format()"]
    D --> E["Execution Summary"]
    
    subgraph "Task Status Categories"
        F["completed"]
        G["failed"]
        H["already_done"]
        I["scheduling_error"]
        J["still_pending_ext"]
        K["run_by_other_worker"]
        L["not_run"]
    end
```

Sources: [luigi/execution_summary.py:91-115](), [luigi/execution_summary.py:390-440](), [luigi/execution_summary.py:479-486]()

The summary includes:
- Completed tasks
- Failed tasks
- Already completed tasks
- Tasks with scheduling errors
- Tasks pending due to external dependencies
- Tasks run by other workers
- Tasks not granted permission to run

Example summary:
```
===== Luigi Execution Summary =====

Scheduled 218 tasks of which:
* 195 complete ones were encountered:
    - 195 examples.Bar(num=5...199)
* 1 ran successfully:
    - 1 examples.Boom(...)
* 22 were left pending, among these:
    * 1 were missing external dependencies:
        - 1 MyExternal()
    * 21 had missing dependencies:
        - 1 examples.EntryPoint()
        - examples.Foo(num=100, num2=16) and 9 other examples.Foo
        - 10 examples.DateTask(date=1998-03-23...1998-04-01, num=5)

This progress looks :| because there were missing external dependencies

===== Luigi Execution Summary =====
```

Sources: [examples/execution_summary_example.py:27-45](), [luigi/execution_summary.py:31-81]()

### Return Codes

Luigi provides configurable return codes to programmatically determine workflow status.

| Return Code | Configuration | Default | Description |
|-------------|---------------|---------|-------------|
| unhandled_exception | retcode.unhandled_exception | 4 | Internal Luigi errors |
| missing_data | retcode.missing_data | 0 | Incomplete external task dependencies |
| task_failed | retcode.task_failed | 0 | Task's run() method failed |
| already_running | retcode.already_running | 0 | Task already running (lock taken) |
| scheduling_error | retcode.scheduling_error | 0 | Problems in complete() or requires() |
| not_run | retcode.not_run | 0 | Task not granted run permission |

You can configure these values via command line or config file:

```bash
luigi --module my_module MyTask --retcode-task-failed 1
```

Sources: [luigi/retcodes.py:30-58](), [test/retcodes_test.py:34-58]()

### Managing Task Failures and Retries

Tasks can implement their own retry logic by specifying a `retry_count` attribute:

```python
class MyTask(luigi.Task):
    retry_count = 3  # Will be retried up to 3 times
    
    def run(self):
        # Potentially failing operation
```

You can also use the `@requires` pattern with the execution summary to determine which tasks failed and need to be retried.

Sources: [examples/per_task_retry_policy.py:72-87](), [examples/per_task_retry_policy.py:121-135]()

## Advanced Task Design Patterns

Luigi provides several patterns for advanced task design needs.

### Batch Methods

Batch methods allow multiple task instances with different parameter values to be combined into a single run:

```mermaid
graph TD
    A["Task Instances with\nDifferent Parameters"] --> B["Batch Method\n(e.g., max)"]
    B --> C["Combined Task\nwith Unified Parameters"]
    
    subgraph "Example"
        D["TaskA(date=2023-01-01)"]
        E["TaskA(date=2023-01-02)"]
        F["TaskA(date=2023-01-03)"]
        
        D --> G["TaskA(date=2023-01-03)"]
        E --> G
        F --> G
    end
```

Sources: [doc/luigi_patterns.rst:121-203]()

To use batch methods, specify a `batch_method` in your parameter:

```python
class MyTask(luigi.Task):
    date = luigi.DateParameter(batch_method=max)
    
    # This task will run with the maximum date when multiple instances are scheduled
```

Available batch methods:
- `max` - uses the maximum parameter value
- Any function that takes a list of parameter values and returns a single value

You can also limit batch size with `max_batch_size`:

```python
class MyTask(luigi.Task):
    date = luigi.DateParameter(batch_method=max)
    max_batch_size = 10  # At most 10 tasks will be batched
```

Sources: [doc/luigi_patterns.rst:123-184]()

### Atomic Writes Pattern

To avoid partial output problems, use the `temporary_path` context manager for atomic file operations:

```python
class MyTask(luigi.Task):
    def run(self):
        with self.output().temporary_path() as temp_output_path:
            # Write to temp_output_path
            # Only when context manager exits is data moved to final destination
```

This pattern ensures that downstream tasks won't see incomplete outputs.

Sources: [doc/luigi_patterns.rst:270-319]()

### Resource Management

Control concurrent access to resources with the `resources` attribute:

```python
class ResourceIntensiveTask(luigi.Task):
    resources = {'cpu': 2, 'memory': 4}  # Requires 2 CPU units and 4 memory units
```

You can also make resources dynamic with property getters:

```python
class FileWriterTask(luigi.Task):
    filename = luigi.Parameter()
    
    @property
    def resources(self):
        return {self.filename: 1}  # Ensures only one task writes to this file at a time
```

You can also decrease resources during execution:

```python
class MyTask(luigi.Task):
    resources = {"cpu": 4}
    
    def run(self):
        # Heavy computation using all CPUs
        # ...
        
        # Now release some CPUs for other tasks
        self.decrease_running_resources({"cpu": 2})
        
        # Continue with lighter processing
```

Sources: [doc/luigi_patterns.rst:205-255]()

### Task Communication

Luigi allows sending messages to running tasks:

```python
class MyLongRunningTask(luigi.Task):
    accepts_messages = True  # Enable message receiving
    
    def run(self):
        for _ in range(1000):
            # Do work
            
            # Check for messages
            if not self.scheduler_messages.empty():
                msg = self.scheduler_messages.get()
                if msg.content == "terminate":
                    # Handle termination request
                    break
```

Sources: [doc/luigi_patterns.rst:321-354]()

## Conclusion

This page covered advanced Luigi functionality and patterns for building sophisticated workflow systems. For more specific information, see:

- [Task Design Patterns](#5.1) - For more detailed coverage of common task patterns
- [Error Handling & Retries](#5.2) - For in-depth error handling strategies
- [Extending Luigi](#5.3) - For creating custom task types and integrations

Sources: [luigi/util.py](), [luigi/tools/range.py](), [luigi/execution_summary.py](), [luigi/retcodes.py](), [doc/luigi_patterns.rst]()

---

# Page: Task Design Patterns

# Task Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/luigi_patterns.rst](doc/luigi_patterns.rst)
- [luigi/contrib/target.py](luigi/contrib/target.py)
- [luigi/date_interval.py](luigi/date_interval.py)
- [luigi/event.py](luigi/event.py)
- [luigi/tools/deps.py](luigi/tools/deps.py)
- [luigi/tools/range.py](luigi/tools/range.py)
- [luigi/util.py](luigi/util.py)
- [test/date_interval_test.py](test/date_interval_test.py)
- [test/date_parameter_test.py](test/date_parameter_test.py)
- [test/decorator_test.py](test/decorator_test.py)
- [test/event_callbacks_test.py](test/event_callbacks_test.py)
- [test/range_test.py](test/range_test.py)
- [test/util_test.py](test/util_test.py)

</details>



This page documents common design patterns for creating effective Luigi tasks. These patterns provide established solutions for common challenges when designing data processing pipelines. For error handling techniques, see [Error Handling & Retries](#5.2). For extending Luigi with custom components, see [Extending Luigi](#5.3).

## Parameter Inheritance Patterns

A common challenge in Luigi is managing parameters across multiple dependent tasks. Without proper patterns, you end up duplicating parameters across task classes, leading to maintenance issues.

### Parameter Explosion Problem

```mermaid
graph TD
    A["TaskA"] --> B["TaskB"]
    B --> C["TaskC"]
    
    subgraph "Without Inheritance Patterns"
        A["TaskA<br>param_a"] 
        B["TaskB<br>param_a (duplicated)<br>param_b"]
        C["TaskC<br>param_a (duplicated)<br>param_b (duplicated)<br>param_c"]
    end
```

### Using `inherits` and `requires` Decorators

Luigi provides decorators in `luigi.util` to solve the parameter propagation problem:

```mermaid
graph TD
    A["TaskA"] --> B["TaskB"]
    B --> C["TaskC"]
    
    subgraph "With Inheritance Patterns"
        A["TaskA<br>param_a"] 
        B["TaskB<br>param_b<br>@inherits(TaskA)"]
        C["TaskC<br>param_c<br>@requires(TaskB)"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
```

The `inherits` decorator copies parameters from parent task classes, while the `requires` decorator both copies parameters and auto-defines the `requires()` method.

**Basic Example**:

```python
# Without decorators - parameter duplication
class TaskA(luigi.Task):
    param_a = luigi.Parameter()

class TaskB(luigi.Task):
    param_a = luigi.Parameter()  # Duplicated
    param_b = luigi.Parameter()
    
    def requires(self):
        return TaskA(param_a=self.param_a)

# With decorators - cleaner, no duplication
from luigi.util import inherits, requires

class TaskA(luigi.Task):
    param_a = luigi.Parameter()

@inherits(TaskA)
class TaskB(luigi.Task):
    param_b = luigi.Parameter()
    
    def requires(self):
        return self.clone(TaskA)  # Passes param_a automatically

@requires(TaskB)
class TaskC(luigi.Task):
    param_c = luigi.Parameter()
    # requires() is auto-defined by the decorator
```

The `inherits` decorator provides a `clone()` method to create instances of parent tasks with common parameters automatically passed. The `requires` decorator automatically creates the `requires()` method.

Sources: [luigi/util.py:146-218](), [luigi/util.py:227-350]()

## Multiple Inheritance and Named Requirements

Luigi's decorators support multiple inheritance patterns and named requirements.

```mermaid
graph TD
    A["TaskA<br>param_a"] --> C["TaskC<br>param_c<br>@requires(TaskA, TaskB)"]
    B["TaskB<br>param_b"] --> C
    
    A2["TaskA<br>param_a"] --> C2["TaskC<br>param_c<br>@requires(task_a=TaskA, task_b=TaskB)"]
    B2["TaskB<br>param_b"] --> C2
    
    subgraph "Multiple Inheritance"
        A
        B
        C
    end
    
    subgraph "Named Requirements"
        A2
        B2
        C2
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style A2 fill:white,stroke:black
    style B2 fill:white,stroke:black
    style C2 fill:white,stroke:black
```

Named requirements allow you to access specific dependencies by name in your task's `input()` method.

Sources: [luigi/util.py:252-322]()

## Task Dependency Patterns

### Fan-out and Fan-in Pattern

This pattern is useful for parallel processing followed by aggregation:

```mermaid
flowchart TD
    A["SourceTask"] --> B1["ProcessTask(subset='A')"]
    A --> B2["ProcessTask(subset='B')"]
    A --> B3["ProcessTask(subset='C')"]
    B1 --> C["AggregateTask"]
    B2 --> C
    B3 --> C
    
    style A fill:white,stroke:black
    style B1 fill:white,stroke:black
    style B2 fill:white,stroke:black
    style B3 fill:white,stroke:black
    style C fill:white,stroke:black
```

Sources: [doc/luigi_patterns.rst:8-41]()

### Wrapper Task Pattern

`WrapperTask` classes don't produce output but serve as entry points to trigger multiple tasks:

```mermaid
flowchart TD
    W["AllReports (WrapperTask)"] --> A["DailyReport"]
    W --> B["WeeklyReport"]
    W --> C["MonthlyReport"]
    
    style W fill:white,stroke:black
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
```

```python
class AllReports(luigi.WrapperTask):
    date = luigi.DateParameter(default=datetime.date.today())
    def requires(self):
        yield DailyReport(self.date)
        yield WeeklyReport(self.date)
        yield MonthlyReport(self.date)
```

Sources: [doc/luigi_patterns.rst:19-42]()

## Recurring Task Patterns

### Finding Previous Task Instances

For tasks that run on a recurring basis (daily, hourly, etc.), you often need to reference prior runs:

```mermaid
flowchart LR
    A["DailyTask(2023-01-03)"] --> B["DailyTask(2023-01-02)"]
    B --> C["DailyTask(2023-01-01)"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
```

The `previous()` function helps find previous task instances:

```python
from luigi.util import previous

class DailyTask(luigi.Task):
    date = luigi.DateParameter()
    
    def requires(self):
        return previous(self)  # Returns task with date-1
```

Sources: [luigi/util.py:431-466]()

### Ensuring Contiguous Execution

Luigi provides `Range` classes that ensure all instances of a recurring task are completed, filling any gaps:

```mermaid
flowchart TD
    subgraph "Range Task Classes"
        RD["RangeDaily"]
        RH["RangeHourly"]
        RM["RangeMonthly"]
        RBM["RangeByMinutes"]
    end
    
    RD --> |"Finds missing<br>dates"| DT["DailyTask"]
    RH --> |"Finds missing<br>hours"| HT["HourlyTask"]
    RM --> |"Finds missing<br>months"| MT["MonthlyTask"]
    RBM --> |"Finds missing<br>intervals"| BMT["MinuteTask"]
    
    style RD fill:white,stroke:black
    style RH fill:white,stroke:black
    style RM fill:white,stroke:black
    style RBM fill:white,stroke:black
    style DT fill:white,stroke:black
    style HT fill:white,stroke:black
    style MT fill:white,stroke:black
    style BMT fill:white,stroke:black
```

Example usage:

```python
# Ensure all daily tasks from Jan 1, 2023 to present are completed
luigi.build([
    RangeDaily(of=MyDailyTask, start='2023-01-01')
])

# Backfill for a specific date range
luigi.build([
    RangeDaily(of=MyDailyTask, start='2023-01-01', stop='2023-02-01')
])
```

Sources: [luigi/tools/range.py:70-301](), [luigi/tools/range.py:642-796](), [doc/luigi_patterns.rst:44-120]()

## Task Composition Patterns

### Using `delegates` for Task Composition

The `delegates` decorator allows a task to call methods on subtasks:

```mermaid
flowchart TD
    CT["CompositeTask"] --> |subtasks()| P1["PowerTask(n=1)"]
    CT --> |subtasks()| P2["PowerTask(n=2)"]
    CT --> |"run()"| R["result = P1.f(x) + P2.f(x)"]
    
    style CT fill:white,stroke:black
    style P1 fill:white,stroke:black
    style P2 fill:white,stroke:black
    style R fill:white,stroke:black
```

```python
@delegates
class CompositeTask(luigi.Task):
    def subtasks(self):
        return [PowerTask(1), PowerTask(2)]
    
    def run(self):
        # Access methods on subtasks
        for t in self.subtasks():
            result = t.f(42)
```

Sources: [luigi/util.py:389-428](), [test/decorator_test.py:357-389]()

### Using `copies` for File Transformation

The `copies` decorator creates a task that automatically copies input to output:

```mermaid
flowchart LR
    ST["SourceTask"] --> |"Input"| CT["CopyTask<br>@copies(SourceTask)"]
    CT --> |"Output"| R["Transformed output"]
    
    style ST fill:white,stroke:black
    style CT fill:white,stroke:black
    style R fill:white,stroke:black
```

This is useful when you need to simply transform or copy data files with minimal processing.

Sources: [luigi/util.py:354-387](), [test/decorator_test.py:318-356]()

## Atomic Execution Patterns

Ensuring tasks execute atomically (all or nothing) is critical for data integrity.

### Atomic File Writes

To avoid partially written output, use temporary files with atomic moves:

```mermaid
flowchart LR
    T1["1. Create temporary file"] --> T2["2. Write data to temp file"]
    T2 --> T3["3. Atomically move temp file<br>to final location"]
    
    style T1 fill:white,stroke:black
    style T2 fill:white,stroke:black
    style T3 fill:white,stroke:black
```

```python
def run(self):
    # FileSystemTarget provides temporary_path
    with self.output().temporary_path() as temp_path:
        # Write to temp file
        with open(temp_path, 'w') as f:
            f.write("Data")
        # File is atomically moved when context exits
```

Sources: [doc/luigi_patterns.rst:270-319]()

### Success Markers for Multiple Outputs

When a task generates multiple outputs, use a success marker to indicate completion:

```mermaid
flowchart TD
    Task --> |"Writes"| Data["data.csv"]
    Task --> |"Writes"| Meta["metadata.json"]
    Task --> |"Creates only when<br>all other writes succeed"| Success["_SUCCESS marker"]
    
    style Task fill:white,stroke:black
    style Data fill:white,stroke:black
    style Meta fill:white,stroke:black
    style Success fill:white,stroke:black
```

This pattern ensures that downstream tasks wait until all outputs are successfully created.

Sources: [doc/luigi_patterns.rst:270-319]()

## Date and Time-Based Task Patterns

Luigi provides specialized parameter types and utilities for date/time-based tasks:

```mermaid
flowchart TD
    Parameters --> DP["DateParameter"]
    Parameters --> DHP["DateHourParameter"]
    Parameters --> DMP["DateMinuteParameter"]
    Parameters --> DSP["DateSecondParameter"]
    Parameters --> MP["MonthParameter"]
    Parameters --> YP["YearParameter"]
    Parameters --> DIP["DateIntervalParameter"]
    
    DI["DateInterval"] --> Date["Date"]
    DI --> Week["Week"]
    DI --> Month["Month"] 
    DI --> Year["Year"]
    DI --> Custom["Custom"]
    
    style Parameters fill:white,stroke:black
    style DP fill:white,stroke:black
    style DHP fill:white,stroke:black
    style DMP fill:white,stroke:black
    style DSP fill:white,stroke:black
    style MP fill:white,stroke:black
    style YP fill:white,stroke:black
    style DIP fill:white,stroke:black
    style DI fill:white,stroke:black
    style Date fill:white,stroke:black
    style Week fill:white,stroke:black
    style Month fill:white,stroke:black
    style Year fill:white,stroke:black
    style Custom fill:white,stroke:black
```

These parameter types automatically handle serialization and parsing of dates and intervals, making it easy to define time-based tasks.

Sources: [luigi/date_interval.py:38-151](), [test/date_parameter_test.py:25-194]()

## Parameter Batching Pattern

For tasks that are more efficient when run in batches, Luigi provides the `batch_method` parameter option:

```mermaid
flowchart LR
    A1["TaskA(date=2023-01-01)"] --> |"Batched as"| AB["TaskA(date=2023-01-03)"]
    A2["TaskA(date=2023-01-02)"] --> |"Batched as"| AB
    A3["TaskA(date=2023-01-03)"] --> |"Batched as"| AB
    
    style A1 fill:white,stroke:black
    style A2 fill:white,stroke:black
    style A3 fill:white,stroke:black
    style AB fill:white,stroke:black
```

```python
class TaskA(luigi.Task):
    date = luigi.DateParameter(batch_method=max)
    
    def run(self):
        # Run with the maximum date in the batch
        # This task will be run once for multiple instances
```

This is particularly useful for tasks that overwrite existing data - running only the most recent version can save computation.

Sources: [doc/luigi_patterns.rst:123-198]()

## Dynamic Dependencies Pattern

Tasks can dynamically determine their dependencies:

```mermaid
flowchart LR
    Task --> |"dynamic<br>requires()"| D1["Dependency 1"]
    Task --> |"dynamic<br>requires()"| D2["Dependency 2"]
    Task --> |"dynamic<br>requires()"| D3["Dependency 3"]
    
    style Task fill:white,stroke:black
    style D1 fill:white,stroke:black
    style D2 fill:white,stroke:black
    style D3 fill:white,stroke:black
```

```python
def requires(self):
    # Dynamic dependencies based on task parameters
    deps = []
    for i in range(self.count):
        deps.append(DependencyTask(id=i))
    return deps
```

Sources: [luigi/tools/deps.py:29-133]()

## Event Handlers for Task Monitoring

Luigi provides event handlers that enable monitoring and reacting to task lifecycle events:

```mermaid
flowchart TD
    Task --> |"Triggers"| SE["START event"]
    Task --> |"Triggers"| PE["PROGRESS event"]
    Task --> |"Triggers"| FE["FAILURE event"]
    Task --> |"Triggers"| SUE["SUCCESS event"]
    
    SE --> |"Handled by"| SH["start_handler"]
    PE --> |"Handled by"| PH["progress_handler"]
    FE --> |"Handled by"| FH["failure_handler"]
    SUE --> |"Handled by"| SUH["success_handler"]
    
    style Task fill:white,stroke:black
    style SE fill:white,stroke:black
    style PE fill:white,stroke:black
    style FE fill:white,stroke:black
    style SUE fill:white,stroke:black
    style SH fill:white,stroke:black
    style PH fill:white,stroke:black
    style FH fill:white,stroke:black
    style SUH fill:white,stroke:black
```

Example:

```python
@MyTask.event_handler(luigi.Event.SUCCESS)
def task_success(task):
    print(f"Task {task} completed successfully")

@MyTask.event_handler(luigi.Event.FAILURE)
def task_failure(task, exception):
    print(f"Task {task} failed with {exception}")
```

Sources: [luigi/event.py:18-37](), [test/event_callbacks_test.py:56-178]()

These patterns provide a solid foundation for building effective and maintainable Luigi workflows. By leveraging these established patterns, you can create data pipelines that are more modular, reusable, and robust.

---

# Page: Error Handling & Retries

# Error Handling & Retries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/configuration.rst](doc/configuration.rst)
- [examples/execution_summary_example.py](examples/execution_summary_example.py)
- [examples/per_task_retry_policy.py](examples/per_task_retry_policy.py)
- [luigi/execution_summary.py](luigi/execution_summary.py)
- [luigi/notifications.py](luigi/notifications.py)
- [luigi/retcodes.py](luigi/retcodes.py)
- [luigi/worker.py](luigi/worker.py)
- [test/execution_summary_test.py](test/execution_summary_test.py)
- [test/notifications_test.py](test/notifications_test.py)
- [test/retcodes_test.py](test/retcodes_test.py)
- [test/worker_test.py](test/worker_test.py)

</details>



This document describes Luigi's error handling and retry mechanisms. It explains how Luigi detects task failures, the built-in retry systems, error notification capabilities, and best practices for making workflows robust in the face of failures. For information on extending Luigi with custom error handling, see [Extending Luigi](#5.3).

## Overview of Error Handling in Luigi

Luigi provides several layers of error handling to help you manage task failures:

1. **Task Retry Mechanism** - Automatically retry tasks that fail temporarily
2. **Error Notifications** - Send emails when tasks fail
3. **Error Reporting** - Execution summary with details of failures
4. **Return Codes** - System exit codes for programmatic error handling

```mermaid
flowchart TD
    A["Task Execution"] --> B{"Task Success?"}
    B -->|"Yes"| C["Mark DONE"]
    B -->|"No"| D["Handle Exception"]
    D --> E{"Should Retry?"}
    E -->|"Yes"| F["Reschedule Task"]
    F --> A
    E -->|"No"| G["Mark FAILED"]
    G --> H["Send Notifications"]
    H --> I["Generate Error Report"]
```

Sources: [luigi/worker.py:183-240](). [luigi/scheduler.py:55-56]()

## Task Failure Detection

Luigi detects failures at different points in the task lifecycle:

1. **Run failures** - Exceptions thrown during task execution
2. **Scheduling failures** - Errors in `requires()` or `complete()` methods
3. **Dependency failures** - When dependent tasks fail
4. **External dependency failures** - When external dependencies are not available

When a task fails, the worker marks it as `FAILED` in the scheduler, captures the exception information, and triggers the appropriate error notification and reporting mechanisms.

```mermaid
flowchart TD
    subgraph "Task Execution Process"
        A["Worker.add(task)"] --> B["Validate Task"]
        B --> C["Check Dependencies"]
        C --> D["Task.run()"]
        D --> E["Check Outputs"]
    end

    subgraph "Failure Points"
        FA["Validation Error"]
        FB["Dependency Error"]
        FC["Run Error"]
        FD["Output Error"]
    end

    B -.->|"Exception"| FA
    C -.->|"Exception"| FB
    D -.->|"Exception"| FC
    E -.->|"Missing outputs"| FD

    subgraph "Error Handling"
        H["_handle_run_exception()"]
        I["trigger_event(Event.FAILURE)"]
        J["on_failure()"]
        K["Send Notifications"]
    end

    FC --> H
    H --> I
    I --> J
    J --> K
```

Sources: [luigi/worker.py:179-240](). [luigi/worker.py:246-249]()

## Retry Mechanism

### Basic Retry Behavior

When a task fails, Luigi can automatically retry it based on configured retry settings. The retry mechanism is controlled by:

1. The `RetryPolicy` defined in the scheduler
2. The task's `retry_count` attribute
3. Scheduler's retry delay settings

```mermaid
flowchart TD
    A["Task Fails"] --> B["Scheduler evaluates RetryPolicy"]
    B --> C{"retry_count > failures?"}
    C -->|"Yes"| D["Schedule Task for Retry"]
    C -->|"No"| E["Mark Task as Permanently Failed"]
    D --> F["Wait retry_delay seconds"]
    F --> G["Re-execute Task"]
```

Sources: [luigi/worker.py:85-86](). [luigi/scheduler.py:55-56]()

### Per-Task Retry Configuration

Each task class can define its own retry policy by setting these parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `retry_count` | Maximum number of times to retry the task | 0 |
| `disable_hard_timeout` | If True, ignore the global hard timeout for this task | False |
| `disable_window` | Time window (in seconds) to consider for retry count | 0 |

Example of a task with retry configuration:

```python
class MyTask(luigi.Task):
    # Retry up to 5 times
    retry_count = 5
    
    def run(self):
        # Task logic that might fail
        pass
```

Sources: [examples/per_task_retry_policy.py:76-104](). [luigi/scheduler.py:55-56]()

### Global Retry Configuration

The scheduler can be configured with global retry settings that apply to all tasks:

| Parameter | Config Section | Description | Default |
|-----------|---------------|-------------|---------|
| `retry_delay` | [scheduler] | Seconds to wait before retrying a task | 300 |
| `retry_count` | [scheduler] | Default number of retries for all tasks | 0 |
| `disable_hard_timeout` | [scheduler] | Time after which to disable a task if it fails again | 0 |
| `disable_window` | [scheduler] | Time window to consider for retry count | 3600 |

Sources: [doc/configuration.rst:780-793](). [luigi/scheduler.py:55-56]()

## Worker Behavior with Failures

The Worker is responsible for executing tasks and handling their failures. When a task fails, the Worker:

1. Captures the exception information
2. Triggers the failure event
3. Calls the task's `on_failure()` method
4. Sends notifications if configured
5. Reports the failure to the scheduler

```mermaid
sequenceDiagram
    participant T as Task
    participant W as Worker
    participant S as Scheduler
    participant N as Notifications
    
    W->>T: run()
    T-->>W: Exception
    W->>W: _handle_run_exception()
    W->>T: trigger_event(FAILURE)
    W->>T: on_failure(exception)
    W->>N: _email_task_failure()
    W->>S: add_task(status=FAILED)
```

Sources: [luigi/worker.py:246-249](). [luigi/worker.py:750-756]()

### Task Processing and Handling Failures

The `TaskProcess` class manages the execution of individual tasks in separate processes. When a task fails:

1. The process captures the exception
2. The result is communicated back to the worker
3. The worker updates the task status and handles the failure

Sources: [luigi/worker.py:103-289]()

## Error Notifications

Luigi can send email notifications when tasks fail. This is a powerful feature for monitoring workflow health.

### Notification Configuration

Notifications are configured in the `[email]` section of the configuration:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `receiver` | Email address to send error reports to | None |
| `sender` | Email address to send from | `luigi-client@<hostname>` |
| `format` | Format of emails (`plain`, `html`, or `none`) | `plain` |
| `method` | Delivery method (`smtp`, `sendgrid`, `ses`, or `sns`) | `smtp` |
| `prefix` | Subject line prefix | None |
| `send_failure_email` | Whether workers should send failure emails | `true` |

For SMTP configuration, use the `[smtp]` section:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `host` | SMTP server hostname | `localhost` |
| `port` | SMTP server port | `0` (default) |
| `username` | SMTP authentication username | None |
| `password` | SMTP authentication password | None |
| `ssl` | Use SSL for SMTP connection | `false` |
| `no_tls` | Disable TLS for SMTP connection | `false` |

Sources: [luigi/notifications.py:65-93](). [luigi/notifications.py:96-128](). [doc/configuration.rst:381-425]()

### Error Email Contents

Error emails include:

1. Task details (name, parameters)
2. Exception message and traceback
3. Command line that was used to run Luigi

```mermaid
flowchart LR
    A["Task Failure"] --> B["format_task_error()"]
    B --> C["generate_email()"]
    C --> D["send_email()"]
    D --> E{"email.method?"}
    E -->|"smtp"| F["send_email_smtp()"]
    E -->|"sendgrid"| G["send_email_sendgrid()"]
    E -->|"ses"| H["send_email_ses()"]
    E -->|"sns"| I["send_email_sns()"]
```

Sources: [luigi/notifications.py:368-440](). [luigi/notifications.py:183-252]()

## Execution Summary

Luigi provides a rich execution summary that helps identify what went wrong in a workflow. The summary shows:

1. Tasks that completed successfully
2. Tasks that failed and why
3. Tasks that were left pending due to failures
4. Tasks that were not run because of missing dependencies

This summary is displayed at the end of a Luigi run and is useful for debugging workflow failures.

```mermaid
flowchart TD
    subgraph "Execution Summary Categories"
        A["completed"] --- B["already_done"]
        A --- C["failed"]
        D["pending"] --- E["still_pending_ext"]
        D --- F["upstream_failure"]
        D --- G["upstream_missing_dependency"]
        D --- H["not_run"]
        D --- I["scheduling_error"]
    end
```

Sources: [luigi/execution_summary.py:45-62](). [luigi/execution_summary.py:318-347]()

## Return Codes

Luigi provides configurable return codes that can be used for programmatic error handling. These are defined in the `[retcode]` section:

| Return Code | Description | Default |
|-------------|-------------|---------|
| `already_running` | When a task is already being run by another worker | 0 |
| `missing_data` | When an external dependency is missing | 0 |
| `task_failed` | When a task's run method fails | 0 |
| `scheduling_error` | When there's an error in complete() or requires() | 0 |
| `not_run` | When a task is not granted run permission | 0 |
| `unhandled_exception` | For internal Luigi errors | 4 |

The recommended configuration for better error handling is:

```ini
[retcode]
already_running=10
missing_data=20
not_run=25
task_failed=30
scheduling_error=35
unhandled_exception=40
```

Sources: [luigi/retcodes.py:30-58](). [doc/configuration.rst:691-704]()

## Best Practices for Error Handling

### 1. Use Retry Counts Appropriately

Set retry counts based on the nature of the task:
- For tasks sensitive to transient failures (API calls, network operations), use higher retry counts
- For deterministic operations, lower retry counts may be sufficient

### 2. Implement Task-specific Error Handling

Override the `on_failure` method to provide custom error handling:

```python
def on_failure(self, exception):
    # Custom error handling logic
    # Must return a string that will be logged
    return "Task failed with error: {}".format(exception)
```

### 3. Configure Error Notifications

Ensure error notifications are properly configured to alert the appropriate teams when workflows fail.

### 4. Use Check Unfulfilled Dependencies

Set `check_unfulfilled_deps=True` (default) to catch issues where dependencies exist at scheduling time but are gone at runtime:

```ini
[worker]
check_unfulfilled_deps=True
```

### 5. Consider Task Timeouts

For long-running tasks that might hang, set a timeout:

```python
class LongRunningTask(luigi.Task):
    worker_timeout = 3600  # Timeout after 1 hour
```

Or globally:

```ini
[worker]
timeout=3600
```

Sources: [luigi/worker.py:487-492](). [doc/configuration.rst:335-344](). [doc/configuration.rst:273-280]()

## Debugging Failed Tasks

When tasks fail, use these approaches to debug the issues:

1. **Examine the execution summary** - Identify which tasks failed and why
2. **Check error emails** - Look for detailed error messages and stack traces
3. **Inspect the task history** - If using the central scheduler, check the web UI for task history
4. **Use retry mechanisms** - For transient failures, configure appropriate retry settings

```mermaid
flowchart LR
    subgraph "Debugging Process"
        A["Review Execution Summary"] --> B["Check Error Emails"]
        B --> C["Inspect Task in Web UI"]
        C --> D["Adjust Retry Settings"]
        D --> E["Re-run Workflow"]
    end
```

Sources: [luigi/execution_summary.py:17-22](). [test/execution_summary_test.py:73-96]()

---

# Page: Extending Luigi

# Extending Luigi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luigi/__init__.py](luigi/__init__.py)
- [luigi/contrib/esindex.py](luigi/contrib/esindex.py)
- [luigi/contrib/sqla.py](luigi/contrib/sqla.py)
- [luigi/db_task_history.py](luigi/db_task_history.py)
- [luigi/format.py](luigi/format.py)
- [luigi/interface.py](luigi/interface.py)
- [luigi/mock.py](luigi/mock.py)
- [luigi/parameter.py](luigi/parameter.py)
- [luigi/target.py](luigi/target.py)
- [luigi/task.py](luigi/task.py)
- [test/contrib/sqla_test.py](test/contrib/sqla_test.py)
- [test/db_task_history_test.py](test/db_task_history_test.py)
- [test/mock_test.py](test/mock_test.py)
- [test/optional_parameter_test.py](test/optional_parameter_test.py)
- [test/parameter_test.py](test/parameter_test.py)
- [test/target_test.py](test/target_test.py)

</details>



Luigi's strength lies in its extensibility. This page explains how to create custom task types, targets, and integration points to adapt Luigi to your specific workflow needs. For information on using built-in Luigi functionality, see [Core Concepts](#2) instead.

## Extension Points Overview

Luigi provides several key extension points that allow you to customize its behavior to fit your specific needs:

```mermaid
graph TD
    A["Luigi Core System"] --- B["Task Extension"]
    A --- C["Target Extension"]
    A --- D["Parameter Extension"]
    A --- E["Format Extension"]
    A --- F["Integration Extension"]

    B --- B1["Custom Task Classes"]
    B --- B2["Task Templates"]
    
    C --- C1["Custom Target Classes"]
    C --- C2["Custom FileSystem Classes"]
    
    D --- D1["Custom Parameter Types"]
    
    E --- E1["Custom Format Handlers"]
    
    F --- F1["Database Integrations"]
    F --- F2["Storage Integrations"]
    F --- F3["Service Integrations"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [luigi/task.py:148-745](), [luigi/target.py:34-52](), [luigi/parameter.py:107-204](), [luigi/format.py:341-453]()

## Extending Tasks

The most common way to extend Luigi is by creating custom Task classes. All tasks in Luigi inherit from the base `Task` class.

### Creating Custom Task Classes

To create a custom task, subclass `luigi.Task` and implement the required methods:

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +requires()
        +output()
        +run()
        +complete()
    }
    
    class CustomTask {
        +requires()
        +output()
        +run()
        +param1
        +param2
    }
    
    class TemplateTask {
        +requires()
        +run()
        +complete()
        +get_template_path()
    }
    
    Task <|-- CustomTask
    Task <|-- TemplateTask
```

The key methods you'll need to implement are:

1. **run()**: Contains the logic to execute the task
2. **requires()**: Returns other Task instances that this Task depends on
3. **output()**: Returns Target objects that represent the output of this Task

Sources: [luigi/task.py:616-694]()

### Task Templates and Mixins

You can create task templates or mixins to share common functionality across multiple task types:

```python
# Example task mixin for bulk operations
class MixinNaiveBulkComplete:
    @classmethod
    def bulk_complete(cls, parameter_tuples):
        # Implementation for efficient bulk completion checking
        # ...
```

Common patterns include:
- Adding shared parameters
- Implementing common completion logic with `bulk_complete`
- Creating base classes with shared dependency patterns

Sources: [luigi/task.py:754-775]()

## Extending Parameters

Parameters define inputs to your tasks and form part of the task identity. Luigi provides a rich set of parameter types that can be extended for custom needs.

### Creating Custom Parameter Types

To create a custom parameter type, extend the `Parameter` class:

```mermaid
classDiagram
    class Parameter {
        +parse(str): Any
        +serialize(Any): str
        +normalize(Any): Any
        -_warn_on_wrong_param_type()
    }
    
    class CustomParameter {
        +parse(str): CustomType
        +serialize(CustomType): str
    }
    
    Parameter <|-- CustomParameter
```

Key methods to implement:

1. **parse()**: Convert a string value to your parameter type
2. **serialize()**: Convert your parameter type to a string
3. **normalize()**: Optional validation/normalization of values

Sources: [luigi/parameter.py:107-311]()

### Parameter Visibility

Parameters can have different visibility levels:

```python
class MyTask(luigi.Task):
    # Public parameter (default)
    public_param = luigi.Parameter()
    
    # Hidden parameter (shown in task ID, hidden from CLI help)
    hidden_param = luigi.Parameter(visibility=luigi.ParameterVisibility.HIDDEN)
    
    # Private parameter (not part of task identity)
    private_param = luigi.Parameter(visibility=luigi.ParameterVisibility.PRIVATE)
```

Sources: [luigi/parameter.py:51-66](), [luigi/task.py:517-526]()

## Extending Targets

Targets represent outputs of tasks and serve as the state mechanism of Luigi. You can create custom targets to work with different storage systems.

### Creating Custom Target Types

To create a custom target, you need to subclass `Target` (or more commonly `FileSystemTarget`):

```mermaid
classDiagram
    class Target {
        <<abstract>>
        +exists(): bool
    }
    
    class FileSystemTarget {
        +path: str
        +fs: FileSystem
        +open(mode): file-like
        +exists(): bool
        +remove()
    }
    
    class CustomTarget {
        +exists(): bool
        +open(mode): file-like
    }
    
    class CustomFileSystemTarget {
        +path: str
        +fs: CustomFileSystem
        +exists(): bool
        +open(mode): file-like
    }
    
    Target <|-- FileSystemTarget
    Target <|-- CustomTarget
    FileSystemTarget <|-- CustomFileSystemTarget
```

At minimum, you must implement:

1. **exists()**: Returns whether the target exists
2. **open()**: Opens the target, returning a file-like object

For `FileSystemTarget` subclasses, you also need to provide a `fs` property that returns a `FileSystem` instance.

Sources: [luigi/target.py:34-52](), [luigi/target.py:190-314]()

### Example: Database Target

Here's a conceptual example of a database target that builds on the SQLAlchemyTarget pattern:

```python
class MyDatabaseTarget(luigi.Target):
    def __init__(self, connection_string, table, id_value):
        self.connection_string = connection_string
        self.table = table
        self.id_value = id_value
        
    def exists(self):
        # Check if the record exists in the database
        with engine.connect() as conn:
            return conn.execute(f"SELECT 1 FROM {self.table} WHERE id = %s", self.id_value).scalar() is not None
            
    def open(self, mode):
        # Return a connection or wrapper that can read/write to the database
        if mode == 'w':
            return DatabaseWriter(self.connection_string, self.table, self.id_value)
        else:
            return DatabaseReader(self.connection_string, self.table, self.id_value)
```

Sources: [luigi/contrib/sqla.py:153-272]()

### Creating Custom FileSystem Classes

If you're implementing a `FileSystemTarget`, you'll typically need a corresponding `FileSystem` class:

```mermaid
classDiagram
    class FileSystem {
        <<abstract>>
        +exists(path): bool
        +remove(path)
        +mkdir(path)
        +isdir(path): bool
        +listdir(path): List[str]
    }
    
    class CustomFileSystem {
        +exists(path): bool
        +remove(path)
        +mkdir(path)
        +isdir(path): bool
        +listdir(path): List[str]
    }
    
    FileSystem <|-- CustomFileSystem
```

The core methods you need to implement are:
1. **exists()**: Check if a path exists
2. **remove()**: Remove a path
3. Other utility methods as needed (mkdir, isdir, listdir, etc.)

Sources: [luigi/target.py:85-187](), [luigi/mock.py:32-100]()

## Extending Formats

Formats determine how data is read from and written to targets. This is particularly useful for handling serialization/deserialization of data.

### Creating Custom Format Classes

To create a custom format, extend the `Format` class:

```mermaid
classDiagram
    class Format {
        <<abstract>>
        +pipe_reader(input_pipe): file-like
        +pipe_writer(output_pipe): file-like
    }
    
    class CustomFormat {
        +pipe_reader(input_pipe): file-like
        +pipe_writer(output_pipe): file-like
    }
    
    Format <|-- CustomFormat
```

Key methods to implement:

1. **pipe_reader()**: Transform an input pipe to handle reading
2. **pipe_writer()**: Transform an output pipe to handle writing

Sources: [luigi/format.py:341-355]()

### Example: JSON Format

Here's a conceptual example of a JSON format that could serialize/deserialize JSON data:

```python
class JsonFormat(luigi.format.Format):
    def pipe_reader(self, input_pipe):
        return JsonReader(input_pipe)
        
    def pipe_writer(self, output_pipe):
        return JsonWriter(output_pipe)
        
class JsonReader:
    def __init__(self, input_pipe):
        self.input_pipe = input_pipe
    
    def read(self):
        return json.loads(self.input_pipe.read())
        
class JsonWriter:
    def __init__(self, output_pipe):
        self.output_pipe = output_pipe
    
    def write(self, data):
        self.output_pipe.write(json.dumps(data))
```

Sources: [luigi/format.py:28-316]()

## Creating System Integrations

Luigi provides patterns for integrating with external systems like databases, search engines, and cloud services.

### Database Integrations

The `sqla.py` module provides a pattern for integrating with SQL databases using SQLAlchemy:

```mermaid
classDiagram
    class Target {
        <<abstract>>
        +exists(): bool
    }
    
    class SQLAlchemyTarget {
        +connection_string: str
        +target_table: str
        +update_id: str
        +exists(): bool
        +touch()
    }
    
    class CopyToTable {
        +connection_string: str
        +table: str
        +columns: list
        +create_table()
        +rows(): Iterator
        +run()
        +copy()
    }
    
    Target <|-- SQLAlchemyTarget
    luigi.Task <|-- CopyToTable
```

To create a similar integration:

1. Create a Target class that represents a database state
2. Create Task classes that interact with the database
3. Implement methods for checking existence, writing data, etc.

Sources: [luigi/contrib/sqla.py:153-272](), [luigi/contrib/sqla.py:275-419]()

### Search Engine and NoSQL Integrations

The `esindex.py` module demonstrates integration with Elasticsearch:

```mermaid
classDiagram
    class Target {
        <<abstract>>
        +exists(): bool
    }
    
    class ElasticsearchTarget {
        +host: str
        +port: int
        +index: str
        +doc_type: str
        +exists(): bool
        +touch()
    }
    
    class CopyToIndex {
        +host: str
        +port: int
        +index: str
        +docs(): Iterator
        +run()
        +create_index()
    }
    
    Target <|-- ElasticsearchTarget
    luigi.Task <|-- CopyToIndex
```

Similar patterns can be used for other NoSQL stores or search engines.

Sources: [luigi/contrib/esindex.py:108-222](), [luigi/contrib/esindex.py:225-352]()

## Building Custom Workflows

When extending Luigi, consider how your components will work together in a workflow:

```mermaid
flowchart TD
    A["Data Source"] --> B["Custom ExtractTask"]
    B --> C["Custom TransformTask"]
    C --> D["Custom LoadTask"]
    
    subgraph "Custom Framework"
        E["CustomTarget System"]
        F["CustomParameter Types"]
    end
    
    B -.-> E
    C -.-> E
    D -.-> E
    B -.-> F
    C -.-> F
    D -.-> F
```

Key patterns for effective custom workflows:

1. **Task templates** for common patterns
2. **Consistent parameter naming** across related tasks
3. **Shared target formats** for chaining tasks
4. **Error handling** with the `on_failure()` and `on_success()` methods

Sources: [luigi/task.py:540-562](), [luigi/task.py:696-720]()

## Testing Custom Extensions

Luigi provides a `MockTarget` and `MockFileSystem` for testing custom tasks without actual I/O:

```python
# Example test pattern for a custom task
def test_my_custom_task():
    # Mock external dependencies
    with mock.patch('my_module.ExternalSystem') as mock_system:
        # Configure mock
        mock_system.return_value.get_data.return_value = test_data
        
        # Run task
        task = MyCustomTask()
        task.run()
        
        # Assert expected behavior
        assert task.output().exists()
```

You can also use `luigi.build([tasks], local_scheduler=True)` to test workflows without a scheduler server.

Sources: [luigi/mock.py:18-117](), [luigi/interface.py:192-244]()

## Best Practices

When extending Luigi, follow these best practices:

1. **Keep tasks modular and focused** on a single responsibility
2. **Use descriptive task and parameter names** to aid in debugging
3. **Handle errors gracefully** by implementing `on_failure()` methods
4. **Reuse common patterns** through inheritance and mixins
5. **Document parameter requirements** in docstrings or parameter descriptions
6. **Include validation logic** in parameter normalization
7. **Maintain atomic task execution** using temporary files when appropriate
8. **Design for testability** using mockable components

Sources: [luigi/task.py:696-720](), [luigi/target.py:264-314]()