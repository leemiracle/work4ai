<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/tqdm-multiprocess · page 7 Examples · fetched 2026-11-18 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/basic_example.py](examples/basic_example.py)

</details>



This document provides an overview of the runnable examples included with tqdm-multiprocess, demonstrating practical usage patterns for multiprocess progress tracking and logging. The examples show how to combine `TqdmMultiProcessPool`, worker task functions, nested progress bars, and logging integration in real-world scenarios.

For detailed API documentation of the classes and methods used in these examples, see [API Reference](#4). For conceptual explanations of the underlying architecture, see [Architecture](#5).

**Sources**: README.md, examples/basic_example.py

## Overview

The tqdm-multiprocess package includes practical examples that demonstrate the core functionality of the library. These examples are complete, runnable Python scripts that can be executed directly or adapted for your own use cases.

### Available Examples

| Example File | Location | Primary Concepts Demonstrated |
|-------------|----------|-------------------------------|
| Basic Multiprocessing | [examples/basic_example.py]() | Worker pool creation, nested progress bars, logging integration, callbacks |

The basic example serves as the canonical reference implementation, showing all major features of the library in a single cohesive script. A detailed walkthrough of this example is provided in [Basic Multiprocessing Example](#7.1).

**Sources**: examples/basic_example.py, README.md:26-98

## Code Structure Map

The following diagram maps the logical components of the example code to their actual implementation in the codebase:

```mermaid
graph TB
    subgraph ExampleFile["examples/basic_example.py"]
        MainEntry["if __name__ == '__main__'<br/>[examples/basic_example.py:66-69]()"]
        LogSetup["setup_logger_tqdm(logfile_path)<br/>[examples/basic_example.py:68]()"]
        ExampleFunc["example()<br/>[examples/basic_example.py:54-64]()"]
        
        subgraph PoolSetup["Pool Creation & Execution"]
            PoolCreate["TqdmMultiProcessPool(process_count)<br/>[examples/basic_example.py:56]()"]
            TaskList["initial_tasks list comprehension<br/>[examples/basic_example.py:59]()"]
            GlobalTqdm["tqdm.tqdm(total, dynamic_ncols)<br/>[examples/basic_example.py:61]()"]
            MapCall["pool.map(global_progress, tasks, callbacks)<br/>[examples/basic_example.py:63]()"]
        end
        
        subgraph WorkerFunctions["Worker Task Functions"]
            MainWorker["example_multiprocessing_function<br/>[examples/basic_example.py:42-46]()"]
            NestedWorker["some_other_function<br/>[examples/basic_example.py:14-38]()"]
            
            subgraph ProgressBars["Nested Progress Bars"]
                OuterBar["progress3 = tqdm_func(total)<br/>[examples/basic_example.py:17]()"]
                MiddleBar["progress2 = tqdm_func(total)<br/>[examples/basic_example.py:22]()"]
                InnerBar["progress1 = tqdm_func(total)<br/>[examples/basic_example.py:27]()"]
            end
            
            subgraph LogCalls["Logging Calls"]
                LogDebug["logger.debug()<br/>[examples/basic_example.py:43]()"]
                LogInfo["logger.info()<br/>[examples/basic_example.py:20,23,44]()"]
                LogWarn["logger.warning()<br/>[examples/basic_example.py:37]()"]
                LogError["logger.error()<br/>[examples/basic_example.py:38]()"]
            end
        end
        
        subgraph Callbacks["Callback Functions"]
            ErrorCB["error_callback(result)<br/>[examples/basic_example.py:48-49]()"]
            DoneCB["done_callback(result)<br/>[examples/basic_example.py:51-52]()"]
        end
    end
    
    subgraph ImportedComponents["tqdm_multiprocess Package"]
        TqdmPoolClass["TqdmMultiProcessPool<br/>[tqdm_multiprocess/std.py]()"]
        SetupLogger["setup_logger_tqdm<br/>[tqdm_multiprocess/logger.py]()"]
    end
    
    MainEntry -->|"calls"| LogSetup
    MainEntry -->|"calls"| ExampleFunc
    
    LogSetup -->|"uses"| SetupLogger
    
    ExampleFunc -->|"creates"| PoolCreate
    ExampleFunc -->|"builds"| TaskList
    ExampleFunc -->|"creates"| GlobalTqdm
    ExampleFunc -->|"calls"| MapCall
    
    PoolCreate -->|"instantiates"| TqdmPoolClass
    
    TaskList -->|"contains tuples of"| MainWorker
    MainWorker -->|"calls"| NestedWorker
    
    MapCall -->|"receives"| ErrorCB
    MapCall -->|"receives"| DoneCB
    
    NestedWorker -->|"creates"| OuterBar
    NestedWorker -->|"creates"| MiddleBar
    NestedWorker -->|"creates"| InnerBar
    
    NestedWorker -->|"emits"| LogInfo
    NestedWorker -->|"emits"| LogWarn
    NestedWorker -->|"emits"| LogError
    MainWorker -->|"emits"| LogDebug
    MainWorker -->|"emits"| LogInfo
```

**Sources**: examples/basic_example.py

## Example Execution Flow

The following sequence diagram shows the runtime execution flow of the basic example, mapping each step to specific code locations:

```mermaid
sequenceDiagram
    participant Main as "Main Thread<br/>[basic_example.py:66-69]()"
    participant Example as "example()<br/>[basic_example.py:54-64]()"
    participant Pool as "TqdmMultiProcessPool<br/>[std.py]()"
    participant Worker as "Worker Process<br/>[basic_example.py:42-46]()"
    participant Nested as "some_other_function<br/>[basic_example.py:14-38]()"
    participant Logger as "Logger<br/>[logger.py]()"
    
    Main->>Logger: "setup_logger_tqdm(logfile_path)"
    Note over Logger: "Configure root logger<br/>with tqdm-safe handlers"
    
    Main->>Example: "example()"
    
    Example->>Pool: "TqdmMultiProcessPool(4)"
    Note over Pool: "Create 4 worker processes<br/>Initialize queues"
    
    Example->>Example: "Build initial_tasks list<br/>10 tasks with different inputs"
    
    Example->>Example: "tqdm.tqdm(total=10000)"
    Note over Example: "Create global progress bar"
    
    Example->>Pool: "pool.map(global_progress, tasks,<br/>error_callback, done_callback)"
    
    loop "For each task in initial_tasks"
        Pool->>Worker: "async_apply(task_wrapper, ...)"
        
        Worker->>Worker: "logger.debug('Debug test message')"
        Worker->>Worker: "logger.info('Info test message')"
        
        Worker->>Nested: "some_other_function(tqdm_func, global_tqdm)"
        
        Nested->>Nested: "progress3 = tqdm_func(total=1000)"
        Note over Nested: "Outer progress bar"
        
        loop "iterations3 = 2"
            Nested->>Nested: "logger.info('outer')"
            Nested->>Nested: "progress2 = tqdm_func(total=500)"
            Note over Nested: "Middle progress bar"
            
            loop "iterations2 = 5"
                Nested->>Nested: "logger.info('middle')"
                Nested->>Nested: "progress1 = tqdm_func(total=100)"
                Note over Nested: "Inner progress bar"
                
                loop "iterations1 = 100"
                    Nested->>Nested: "sleep(0.01)"
                    Nested->>Nested: "progress1.update()<br/>progress2.update()<br/>progress3.update()<br/>global_tqdm.update()"
                    Note over Nested: "All updates sent to queues"
                end
            end
        end
        
        Nested->>Nested: "logger.warning('Warning test')"
        Nested->>Nested: "logger.error('Error test')"
        
        Worker->>Pool: "return True"
        
        Pool->>Example: "done_callback(True)"
    end
    
    Pool->>Example: "return [True, True, ..., True]"
    Example->>Main: "print(results)"
```

**Sources**: examples/basic_example.py

## Key Patterns Demonstrated

The examples demonstrate the following essential patterns for using tqdm-multiprocess:

### Worker Function Signature

Worker functions must accept `tqdm_func` and `global_tqdm` as their final two parameters:

| Parameter | Type | Purpose | Example Usage |
|-----------|------|---------|---------------|
| `tqdm_func` | callable | Factory for creating worker-specific progress bars | `progress = tqdm_func(total=100)` |
| `global_tqdm` | proxy | Reference to shared global progress bar | `global_tqdm.update()` |
| User parameters | any | Task-specific input data | `some_input` in [examples/basic_example.py:42]() |

**Example signature**: [examples/basic_example.py:42]() defines `example_multiprocessing_function(some_input, tqdm_func, global_tqdm)`.

**Sources**: examples/basic_example.py:42, examples/basic_example.py:14

### Nested Progress Bar Creation

Progress bars are created using the injected `tqdm_func` parameter, which ensures proper queue-based communication:

```mermaid
graph LR
    Worker["Worker Process"]
    TqdmFunc["tqdm_func parameter"]
    Progress1["progress1 = tqdm_func(total=100)"]
    Progress2["progress2 = tqdm_func(total=500)"]
    Progress3["progress3 = tqdm_func(total=1000)"]
    Queue["tqdm_queue"]
    MainProcess["Main Process Display"]
    
    Worker -->|"receives"| TqdmFunc
    TqdmFunc -->|"creates"| Progress1
    TqdmFunc -->|"creates"| Progress2
    TqdmFunc -->|"creates"| Progress3
    
    Progress1 -.->|"update() messages"| Queue
    Progress2 -.->|"update() messages"| Queue
    Progress3 -.->|"update() messages"| Queue
    
    Queue -.->|"polled by event loop"| MainProcess
```

**Implementation**: [examples/basic_example.py:17](), [examples/basic_example.py:22](), [examples/basic_example.py:27]()

**Sources**: examples/basic_example.py:14-38

### Task List Construction

Tasks are specified as tuples of `(function, args_tuple)`:

| Component | Example Value | Code Location |
|-----------|---------------|---------------|
| Task function | `example_multiprocessing_function` | [examples/basic_example.py:59]() |
| Arguments tuple | `(i,)` where `i` is task index | [examples/basic_example.py:59]() |
| Task list | List comprehension creating 10 tasks | [examples/basic_example.py:59]() |

The `tqdm_func` and `global_tqdm` parameters are automatically injected by `task_wrapper` and should not be included in the arguments tuple.

**Sources**: examples/basic_example.py:59

### Logging Configuration

The example demonstrates proper logging setup using `setup_logger_tqdm`:

1. **Initialization**: [examples/basic_example.py:68]() calls `setup_logger_tqdm(logfile_path)` before creating the pool
2. **Logger acquisition**: [examples/basic_example.py:7]() obtains module-level logger with `logging.getLogger(__name__)`
3. **Worker usage**: [examples/basic_example.py:43-44,37-38]() shows logging at various levels (debug, info, warning, error)

All log messages from worker processes are automatically redirected to the main process and written using `tqdm.write()` to prevent progress bar corruption.

**Sources**: examples/basic_example.py:6-7,43-44,68

### Callback Functions

The example defines two callback functions for task completion handling:

| Callback | Parameter | Trigger Condition | Example Location |
|----------|-----------|-------------------|------------------|
| `done_callback` | `result` | Task returns truthy value | [examples/basic_example.py:51-52]() |
| `error_callback` | `result` | Task returns falsy value | [examples/basic_example.py:48-49]() |

Both callbacks are passed to `pool.map()` at [examples/basic_example.py:63]().

**Sources**: examples/basic_example.py:48-52,63

## Running the Examples

To execute the basic example:

1. Ensure tqdm-multiprocess is installed
2. Navigate to the examples directory
3. Run: `python basic_example.py`

The example will:
- Create a log file named `tqdm_multiprocessing_example.log` in the current directory
- Display multiple nested progress bars for each of 10 tasks across 4 worker processes
- Show a global progress bar tracking aggregate progress
- Print "Done. Result: True" messages as tasks complete
- Print the final results list: `[True, True, True, True, True, True, True, True, True, True]`

**Sources**: examples/basic_example.py:66-69

---

