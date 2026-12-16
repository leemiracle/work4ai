<!-- source: DeepWiki mcp.deepwiki.com · repo spotify/luigi · page 1 Overview · fetched 2026-11-19 -->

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

