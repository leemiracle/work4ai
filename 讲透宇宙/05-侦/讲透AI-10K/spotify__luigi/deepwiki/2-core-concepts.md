<!-- source: DeepWiki mcp.deepwiki.com · repo spotify/luigi · page 2 Core Concepts · fetched 2026-11-19 -->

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

