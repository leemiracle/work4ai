<!-- source: DeepWiki mcp.deepwiki.com · repo spotify/luigi · page 3 Running Luigi · fetched 2026-11-19 -->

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

