<!-- source: DeepWiki mcp.deepwiki.com · repo spotify/luigi · page 5 Advanced Topics · fetched 2026-11-19 -->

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

