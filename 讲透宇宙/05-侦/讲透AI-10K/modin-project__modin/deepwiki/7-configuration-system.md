<!-- source: DeepWiki mcp.deepwiki.com · repo modin-project/modin · page 7 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/flow/modin/config.rst](docs/flow/modin/config.rst)
- [modin/config/__init__.py](modin/config/__init__.py)
- [modin/config/envvars.py](modin/config/envvars.py)
- [modin/config/pubsub.py](modin/config/pubsub.py)
- [modin/tests/config/test_envvars.py](modin/tests/config/test_envvars.py)
- [modin/tests/config/test_parameter.py](modin/tests/config/test_parameter.py)
- [modin/tests/pandas/test_groupby.py](modin/tests/pandas/test_groupby.py)
- [modin/tests/pandas/utils.py](modin/tests/pandas/utils.py)

</details>



The Configuration System provides a centralized mechanism for managing Modin's runtime behavior through parameters that can be set via environment variables or programmatic API. This system controls execution engines, resource allocation, feature flags, and various behavioral settings.

For backend switching logic and cost-based optimization, see [Backend Switching and Cost Calculation](#5.2). For details on individual engine implementations, see [Engine Configuration and Selection](#5.1).

---

## Core Architecture

The configuration system is built on a publish-subscribe pattern with three main layers: the base `Parameter` class providing common functionality, the `EnvironmentVariable` subclass for environment-based configuration, and concrete configuration classes for specific settings.

### Configuration Class Hierarchy

```mermaid
graph TB
    Parameter["Parameter<br/>(pubsub.py:195-463)"]
    EnvVar["EnvironmentVariable<br/>(envvars.py:38-77)"]
    EnvSib["EnvWithSibilings<br/>(envvars.py:79-167)"]
    EnvDisallow["EnvironmentVariableDisallowing<br/>ExecutionAndBackendBothSet<br/>(envvars.py:169-186)"]
    
    subgraph "Execution Configuration"
        Engine["Engine<br/>(envvars.py:195-333)"]
        Storage["StorageFormat<br/>(envvars.py:335-396)"]
        Backend["Backend<br/>(envvars.py:401-651)"]
    end
    
    subgraph "Resource Configuration"
        CpuCount["CpuCount<br/>(envvars.py:767-816)"]
        NPartitions["NPartitions<br/>(envvars.py:837-884)"]
        Memory["Memory<br/>(envvars.py:824-834)"]
        GpuCount["GpuCount<br/>(envvars.py:818-822)"]
    end
    
    subgraph "Feature Flags"
        ProgressBar["ProgressBar<br/>(envvars.py:919-948)"]
        BenchmarkMode["BenchmarkMode<br/>(envvars.py:950-969)"]
        LogMode["LogMode<br/>(envvars.py:971-987)"]
        AutoSwitch["AutoSwitchBackend<br/>(envvars.py:654-675)"]
    end
    
    subgraph "Engine-Specific"
        RayCluster["IsRayCluster<br/>(envvars.py:705-708)"]
        RayResources["RayInitCustomResources<br/>(envvars.py:724-739)"]
        DaskThreads["DaskThreadsPerWorker"]
    end
    
    Parameter --> EnvVar
    EnvVar --> EnvSib
    EnvVar --> EnvDisallow
    EnvDisallow --> Engine
    EnvDisallow --> Storage
    EnvDisallow --> Backend
    EnvVar --> CpuCount
    EnvVar --> NPartitions
    EnvVar --> Memory
    EnvVar --> GpuCount
    EnvVar --> ProgressBar
    EnvVar --> BenchmarkMode
    EnvVar --> LogMode
    EnvVar --> AutoSwitch
    EnvVar --> RayCluster
    EnvVar --> RayResources
    EnvVar --> DaskThreads
```

**Sources:** [modin/config/pubsub.py:195-463](), [modin/config/envvars.py:38-77](), [modin/config/envvars.py:169-186]()

---

## Parameter Base Class

The `Parameter` class [modin/config/pubsub.py:195-463]() provides the foundation for all configuration variables with get/put operations, type validation, and callback mechanisms.

### Core Attributes and Methods

| Attribute/Method | Type | Purpose |
|-----------------|------|---------|
| `type` | TypeDescriptor | Defines parameter type (str, bool, int, dict, ExactStr) |
| `choices` | Optional[Tuple[str, ...]] | Valid values for the parameter |
| `default` | Optional[Any] | Default value when not set |
| `_value` | Any | Current parameter value (_UNSET if not initialized) |
| `_value_source` | Optional[ValueSource] | Tracks whether value is from default, user, or config |
| `_subs` | list | Subscribers notified on value changes |
| `_once` | DefaultDict | Callbacks triggered once when specific value is set |
| `get()` | classmethod | Retrieve current parameter value |
| `put(value)` | classmethod | Set parameter value and trigger callbacks |
| `subscribe(callback)` | classmethod | Register callback for all value changes |
| `once(value, callback)` | classmethod | Register callback for specific value |
| `add_option(choice)` | classmethod | Add new valid choice to parameter |

### Type Descriptors

The system supports five type descriptors [modin/config/pubsub.py:122-177]():

```mermaid
graph LR
    subgraph "Type System"
        Types["_TYPE_PARAMS<br/>Dict[type, TypeDescriptor]"]
        
        StrType["str<br/>normalize: title case<br/>decode: strip & title<br/>help: case-insensitive string"]
        ExactStrType["ExactStr<br/>normalize: identity<br/>decode: identity<br/>help: exact string"]
        BoolType["bool<br/>normalize: bool()<br/>decode: true/yes/1<br/>help: boolean flag"]
        IntType["int<br/>normalize: int()<br/>decode: int(strip())<br/>help: integer value"]
        DictType["dict<br/>normalize: parse KEY=VALUE<br/>decode: parse KEY=VALUE<br/>help: KEY=VALUE,KEY2=VALUE2"]
    end
    
    Types --> StrType
    Types --> ExactStrType
    Types --> BoolType
    Types --> IntType
    Types --> DictType
```

Each `TypeDescriptor` [modin/config/pubsub.py:94-116]() contains:
- **decode**: Convert string from environment variable to typed value
- **normalize**: Bring variations to single form (e.g., "true"/"True"/"1" → True)
- **verify**: Check if value satisfies type requirements
- **help**: User-facing description of valid values

**Sources:** [modin/config/pubsub.py:94-177](), [modin/config/pubsub.py:195-463]()

---

## Value Sources and Resolution

Configuration values are resolved through a three-tier priority system tracked by the `ValueSource` enum [modin/config/pubsub.py:184-193]():

```mermaid
graph TB
    Start["Parameter.get() called"]
    
    CheckValue{"_value is<br/>_UNSET?"}
    CheckConfig{"Config source<br/>has value?"}
    
    GetFromConfig["Read from _get_value_from_config()"]
    UseDefault["Use _get_default()"]
    SetSource1["_value_source = GOT_FROM_CFG_SOURCE"]
    SetSource2["_value_source = DEFAULT"]
    Return["Return _value"]
    
    Start --> CheckValue
    CheckValue -->|"Yes"| GetFromConfig
    CheckValue -->|"No"| Return
    GetFromConfig --> CheckConfig
    CheckConfig -->|"Yes"| SetSource1
    CheckConfig -->|"No"| UseDefault
    UseDefault --> SetSource2
    SetSource1 --> Return
    SetSource2 --> Return
```

### ValueSource Enumeration

| Value | Priority | Description |
|-------|----------|-------------|
| `DEFAULT` | Lowest | Value from `_get_default()` method |
| `GOT_FROM_CFG_SOURCE` | Medium | Value from environment variable or config file |
| `SET_BY_USER` | Highest | Value explicitly set via `.put()` method |

When `.put()` is called [modin/config/pubsub.py:351-363](), the value source is always set to `SET_BY_USER`, overriding any environment variable or default value.

**Sources:** [modin/config/pubsub.py:184-193](), [modin/config/pubsub.py:329-363]()

---

## Execution Configuration: Engine, StorageFormat, Backend

The execution configuration is the most complex part of the system, involving three interconnected parameters that must remain synchronized.

### Backend-Engine-StorageFormat Relationship

```mermaid
graph TB
    subgraph "Configuration Classes"
        Backend["Backend<br/>varname: MODIN_BACKEND<br/>choices: Ray, Dask, Python_Test, Unidist, Pandas"]
        Engine["Engine<br/>varname: MODIN_ENGINE<br/>choices: Ray, Dask, Python, Unidist, Native"]
        Storage["StorageFormat<br/>varname: MODIN_STORAGE_FORMAT<br/>choices: Pandas, Native"]
    end
    
    subgraph "Mappings"
        Execution["Execution namedtuple<br/>(storage_format, engine)"]
        BackToExec["_BACKEND_TO_EXECUTION<br/>dict[str, Execution]"]
        ExecToBack["_EXECUTION_TO_BACKEND<br/>dict[Execution, str]"]
    end
    
    subgraph "Registered Backends"
        Ray["'Ray' ⟷ Execution('Pandas', 'Ray')"]
        Dask["'Dask' ⟷ Execution('Pandas', 'Dask')"]
        Python["'Python_Test' ⟷ Execution('Pandas', 'Python')"]
        Unidist["'Unidist' ⟷ Execution('Pandas', 'Unidist')"]
        PandasBackend["'Pandas' ⟷ Execution('Native', 'Native')"]
    end
    
    Backend --> Execution
    Execution --> Engine
    Execution --> Storage
    
    Backend -.uses.-> BackToExec
    Backend -.uses.-> ExecToBack
    
    BackToExec --> Ray
    BackToExec --> Dask
    BackToExec --> Python
    BackToExec --> Unidist
    BackToExec --> PandasBackend
```

The `Execution` namedtuple [modin/config/envvars.py:398]() combines `storage_format` and `engine` into a single logical unit. The `Backend` class maintains bidirectional mappings between backend names and execution configurations:

- `_BACKEND_TO_EXECUTION` [modin/config/envvars.py:417](): Maps backend name → Execution
- `_EXECUTION_TO_BACKEND` [modin/config/envvars.py:418](): Maps Execution → backend name

### Synchronization Logic

When any of the three parameters (Backend, Engine, StorageFormat) is modified, the others automatically synchronize:

**Setting Engine** [modin/config/envvars.py:280-295]():
```
Engine.put(value) → Backend.put(Backend.get_backend_for_execution(Execution(engine=value, storage_format=StorageFormat.get())))
```

**Setting StorageFormat** [modin/config/envvars.py:339-354]():
```
StorageFormat.put(value) → Backend.put(Backend.get_backend_for_execution(Execution(engine=Engine.get(), storage_format=value)))
```

**Setting Backend** [modin/config/envvars.py:423-433]():
```
Backend.put(value) → set_execution(execution.engine, execution.storage_format)
                  → Engine._value = execution.engine
                  → StorageFormat._value = execution.storage_format
```

This ensures that `Backend.get() == get_backend_for_execution(Execution(StorageFormat.get(), Engine.get()))` always holds true.

### Environment Variable Conflict Detection

The `EnvironmentVariableDisallowingExecutionAndBackendBothSet` class [modin/config/envvars.py:169-186]() prevents ambiguous configuration by raising an error when both `MODIN_BACKEND` and (`MODIN_ENGINE` or `MODIN_STORAGE_FORMAT`) are set in the environment:

```python
if Backend.varname in os.environ and (
    Engine.varname in os.environ or StorageFormat.varname in os.environ
):
    raise ValueError("Can't specify both execution and backend in environment")
```

This validation occurs in `_get_value_from_config()` [modin/config/envvars.py:177-186]() before any value is read.

### Backend Registration

Custom backends can be registered [modin/config/envvars.py:450-472]():

```python
Backend.register_backend(
    name="CustomBackend",
    execution=Execution(storage_format="Pandas", engine="Ray")
)
```

The registration process:
1. Normalizes the backend name
2. Validates that neither name nor execution is already registered
3. Adds bidirectional mapping entries
4. Adds name to `Backend.choices` tuple

**Sources:** [modin/config/envvars.py:195-651](), [modin/config/envvars.py:169-186]()

---

## Resource Configuration Parameters

Resource parameters control parallelism and memory allocation for the execution engine.

### Resource Parameter Specifications

| Parameter | Environment Variable | Default | Purpose |
|-----------|---------------------|---------|---------|
| `CpuCount` | `MODIN_CPUS` | `multiprocessing.cpu_count()` | Number of CPUs for engine initialization |
| `NPartitions` | `MODIN_NPARTITIONS` | `CpuCount.get()` | Number of partitions per axis |
| `Memory` | `MODIN_MEMORY` | None | Memory allocation in bytes |
| `GpuCount` | `MODIN_GPUS` | None | Number of GPUs to utilize |
| `MinRowPartitionSize` | `MODIN_MIN_ROW_PARTITION_SIZE` | 32 | Minimum rows per partition |
| `MinColumnPartitionSize` | `MODIN_MIN_COLUMN_PARTITION_SIZE` | 32 | Minimum columns per partition |

### Dynamic Resource Detection

`CpuCount` and `NPartitions` support a special `._put()` method [modin/config/envvars.py:773-788](), [modin/config/envvars.py:843-858]() that only sets the value if it hasn't been explicitly set by the user:

```python
@classmethod
def _put(cls, value: int) -> None:
    if cls.get_value_source() == ValueSource.DEFAULT:
        cls.put(value)
```

This allows engine initialization code to update these parameters based on cluster resources without overriding user-specified values.

### Validation

All resource parameters implement validation in their `.get()` or `.put()` methods [modin/config/envvars.py:804-815]():

```python
@classmethod
def get(cls) -> int:
    cpu_count = super().get()
    if cpu_count <= 0:
        raise ValueError(f"`CpuCount` should be > 0; current value: {cpu_count}")
    return cpu_count
```

**Sources:** [modin/config/envvars.py:767-884](), [modin/config/envvars.py:1099-1221]()

---

## Feature Flags and Behavioral Settings

Feature flags control optional functionality and debugging features.

### Major Feature Flags

```mermaid
graph TB
    subgraph "Feature Flags"
        AutoSwitch["AutoSwitchBackend<br/>MODIN_AUTO_SWITCH_BACKENDS<br/>default: False"]
        ShowProgress["ShowBackendSwitchProgress<br/>MODIN_BACKEND_SWITCH_PROGRESS<br/>default: True"]
        ProgressBar["ProgressBar<br/>MODIN_PROGRESS_BAR<br/>default: False"]
        BenchmarkMode["BenchmarkMode<br/>MODIN_BENCHMARK_MODE<br/>default: False"]
        IsDebug["IsDebug<br/>MODIN_DEBUG<br/>Forces Python engine"]
        IsExperimental["IsExperimental<br/>MODIN_EXPERIMENTAL<br/>Enables experimental features"]
    end
    
    subgraph "Logging"
        LogMode["LogMode<br/>MODIN_LOG_MODE<br/>choices: enable, disable<br/>default: disable"]
        LogInterval["LogMemoryInterval<br/>MODIN_LOG_MEMORY_INTERVAL<br/>default: 5"]
        LogFileSize["LogFileSize<br/>MODIN_LOG_FILE_SIZE<br/>default: 10"]
    end
    
    subgraph "Mutual Exclusions"
        ProgressBar -.incompatible.-> BenchmarkMode
    end
```

### Mutual Exclusion Enforcement

Some feature flags are mutually exclusive [modin/config/envvars.py:936-947](), [modin/config/envvars.py:957-968]():

```python
# ProgressBar.put()
if value and BenchmarkMode.get():
    raise ValueError("ProgressBar isn't compatible with BenchmarkMode")

# BenchmarkMode.put()
if value and ProgressBar.get():
    raise ValueError("BenchmarkMode isn't compatible with ProgressBar")
```

### Convenience Methods

Boolean feature flags provide `.enable()` and `.disable()` methods [modin/config/envvars.py:667-674]():

```python
@classmethod
def enable(cls) -> None:
    cls.put(True)

@classmethod
def disable(cls) -> None:
    cls.put(False)
```

**Sources:** [modin/config/envvars.py:654-697](), [modin/config/envvars.py:919-987]()

---

## Engine-Specific Configuration

Certain parameters only apply to specific execution engines.

### Ray-Specific Parameters

| Parameter | Variable | Purpose |
|-----------|----------|---------|
| `IsRayCluster` | `MODIN_RAY_CLUSTER` | Whether running on pre-initialized Ray cluster |
| `RayRedisAddress` | `MODIN_REDIS_ADDRESS` | Redis address for Ray cluster |
| `RayRedisPassword` | `MODIN_REDIS_PASSWORD` | Redis password (default: random token) |
| `RayInitCustomResources` | `MODIN_RAY_INIT_CUSTOM_RESOURCES` | Custom resources for Ray initialization |
| `RayTaskCustomResources` | `MODIN_RAY_TASK_CUSTOM_RESOURCES` | Custom resources required per task/actor |
| `LazyExecution` | `MODIN_LAZY_EXECUTION` | Lazy execution mode for Ray |

### Dask-Specific Parameters

| Parameter | Variable | Purpose |
|-----------|----------|---------|
| `DaskThreadsPerWorker` | `MODIN_DASK_THREADS_PER_WORKER` | Number of threads per Dask worker |

### Native Pandas-Specific Parameters

| Parameter | Variable | Purpose |
|-----------|----------|---------|
| `NativePandasMaxRows` | `MODIN_NATIVE_PANDAS_MAX_ROWS` | Maximum rows before switching from Native backend |
| `NativePandasTransferThreshold` | `MODIN_NATIVE_PANDAS_TRANSFER_THRESHOLD` | Threshold for data transfer |
| `NativePandasDeepCopy` | `MODIN_NATIVE_PANDAS_DEEP_COPY` | Whether to deep copy in Native backend |

**Sources:** [modin/config/envvars.py:705-765](), [modin/config/envvars.py:1223-1305]()

---

## Publish-Subscribe Pattern

The configuration system implements a publish-subscribe pattern [modin/config/pubsub.py:288-439]() allowing components to react to configuration changes.

### Subscription Mechanisms

```mermaid
graph TB
    Parameter["Parameter Class"]
    
    subgraph "Subscription Types"
        Subscribe["subscribe(callback)<br/>Called on every change<br/>+ immediately on subscribe"]
        Once["once(value, callback)<br/>Called when parameter<br/>equals specific value"]
    end
    
    subgraph "Internal State"
        Subs["_subs: list[Callable]<br/>Persistent subscribers"]
        OnceCallbacks["_once: DefaultDict[value, list[Callable]]<br/>Value-specific callbacks"]
    end
    
    subgraph "Trigger Flow"
        Put["put(new_value)"]
        CheckCallbacks["_check_callbacks(old_value)"]
        NotifySubs["Notify all _subs"]
        NotifyOnce["Notify _once[new_value]<br/>then clear"]
    end
    
    Parameter --> Subscribe
    Parameter --> Once
    Subscribe --> Subs
    Once --> OnceCallbacks
    
    Put --> CheckCallbacks
    CheckCallbacks --> NotifySubs
    CheckCallbacks --> NotifyOnce
    NotifySubs --> Subs
    NotifyOnce --> OnceCallbacks
```

### Subscribe Method

The `.subscribe()` method [modin/config/pubsub.py:288-298]() registers a callback that is:
1. Immediately invoked with the parameter class
2. Added to `_subs` list for future notifications
3. Called on every subsequent value change

Example usage:
```python
def on_engine_change(param):
    print(f"Engine changed to: {param.get()}")

Engine.subscribe(on_engine_change)
# Immediately prints current engine
# Prints again whenever Engine.put() is called
```

### Once Method

The `.once()` method [modin/config/pubsub.py:382-400]() registers a callback that fires only when the parameter equals a specific value:

```python
def initialize_ray(param):
    import ray
    ray.init()

Engine.once("Ray", initialize_ray)
# initialize_ray called only when Engine becomes "Ray"
```

If the parameter already equals the target value, the callback is invoked immediately. Otherwise, it's stored in `_once[value]` and triggered by `_check_callbacks()` [modin/config/pubsub.py:424-438]() when the value changes.

### Callback Execution Order

When `put(new_value)` is called:
1. `_put_nocallback()` updates the value [modin/config/pubsub.py:403-421]()
2. `_check_callbacks()` checks if value actually changed [modin/config/pubsub.py:424-438]()
3. All subscribers in `_subs` are notified
4. Callbacks in `_once[new_value]` are notified and removed from the dict

**Sources:** [modin/config/pubsub.py:288-439]()

---

## Context Manager

The `context` context manager [modin/config/pubsub.py:465-508]() provides temporary configuration changes that automatically revert when the context exits.

### Context Manager Implementation

```python
@contextlib.contextmanager
def context(**config: dict[str, Any]) -> Iterator[None]:
    import modin.config as cfg
    
    old_values = {}
    for name, val in config.items():
        var = getattr(cfg, name)
        old_values[var] = var.get()
        var.put(val)
    try:
        yield
    finally:
        for var, val in old_values.items():
            var.put(val)
```

### Usage Patterns

**Single Parameter:**
```python
import modin.config as cfg

print(cfg.RangePartitioning.get())  # False

with cfg.context(RangePartitioning=True):
    print(cfg.RangePartitioning.get())  # True
    # Operations here use range partitioning

print(cfg.RangePartitioning.get())  # False (restored)
```

**Multiple Parameters:**
```python
with cfg.context(RangePartitioning=True, ProgressBar=True):
    # Both configs active here
    pass
# Both restored to previous values
```

**Nested Contexts:**
```python
with cfg.context(NPartitions=8):
    print(cfg.NPartitions.get())  # 8
    
    with cfg.context(NPartitions=16):
        print(cfg.NPartitions.get())  # 16
    
    print(cfg.NPartitions.get())  # 8
```

### Callback Behavior in Contexts

The context manager triggers callbacks on entry and exit:
- On entry: `.put()` calls notify all subscribers
- On exit: `.put()` with old value notifies subscribers again

This can cause side effects if subscribers perform non-idempotent operations.

**Sources:** [modin/config/pubsub.py:465-508](), [modin/tests/config/test_envvars.py:219-270]()

---

## Configuration Access Patterns

### Reading Configuration

All parameters provide a `.get()` method that returns the current value:

```python
import modin.config as cfg

engine = cfg.Engine.get()        # Returns "Ray", "Dask", etc.
npartitions = cfg.NPartitions.get()  # Returns int
is_debug = cfg.IsDebug.get()     # Returns bool
```

### Writing Configuration

Parameters can be set using `.put()`:

```python
cfg.Engine.put("Dask")
cfg.NPartitions.put(16)
cfg.ProgressBar.put(True)
```

### Environment Variable Setting

Configuration can be set via environment variables before importing modin:

```python
import os
os.environ["MODIN_ENGINE"] = "Dask"
os.environ["MODIN_NPARTITIONS"] = "16"

import modin.pandas as pd
# Uses Dask engine with 16 partitions
```

### Checking Value Source

To determine where a value came from:

```python
from modin.config import ValueSource

source = cfg.Engine.get_value_source()
if source == ValueSource.SET_BY_USER:
    print("User explicitly set the engine")
elif source == ValueSource.GOT_FROM_CFG_SOURCE:
    print("Engine from environment variable")
elif source == ValueSource.DEFAULT:
    print("Using default engine")
```

**Sources:** [modin/config/pubsub.py:329-363](), [modin/config/envvars.py:43-62]()

---

## Deprecation System

The configuration system supports deprecating parameters with optional replacement suggestions using `DeprecationDescriptor` [modin/config/pubsub.py:36-92]().

### Deprecation Descriptor

```python
class DeprecationDescriptor:
    _parameter: type[Parameter]
    _new_parameter: Optional[type[Parameter]]
    _when_removed: str
    
    def deprecation_message(self, use_envvar_names: bool = False) -> str:
        # Generates message like:
        # "'OldParam' is deprecated and will be removed in 0.25.0 version. Use 'NewParam' instead."
```

### Deprecation Behavior

When a parameter has `_deprecation_descriptor` set [modin/config/pubsub.py:227-232]():
1. Both `.get()` and `.put()` call `_warn_if_deprecated()`
2. A `FutureWarning` is raised with the deprecation message
3. The parameter continues to function normally

Example from `MinPartitionSize` [modin/config/envvars.py:1125-1146]():
```python
@classmethod
def get(cls) -> int:
    from modin.error_message import ErrorMessage
    
    ErrorMessage.single_warning(
        "`MinPartitionSize` is deprecated and will be removed in a future version. "
        + "Use `MinRowPartitionSize` and `MinColumnPartitionSize` instead.",
        FutureWarning,
    )
    # ... continues to return value
```

**Sources:** [modin/config/pubsub.py:36-92](), [modin/config/pubsub.py:227-232]()

---

## Command-Line Interface

The configuration module can be invoked as a script to display all available configurations:

```bash
python -m modin.config
```

This executes [modin/config/__main__.py]() which iterates through all `EnvironmentVariable` subclasses and calls their `.get_help()` method [modin/config/envvars.py:65-76]() to display:
- Environment variable name
- Description from docstring
- Type requirements
- Valid choices (if applicable)

Example output format:
```
MODIN_ENGINE: Distribution engine to run queries by.
    Provide a case-insensitive string (valid examples are: Ray, Dask, Python, Unidist, Native)

MODIN_CPUS: How many CPU cores to use during initialization of the Modin engine.
    Provide an integer value
```

**Sources:** [modin/config/envvars.py:65-76](), [docs/flow/modin/config.rst:9-10]()

---

## Complete Configuration Reference

### Execution Parameters

| Parameter | Environment Variable | Default | Type | Choices |
|-----------|---------------------|---------|------|---------|
| `IsDebug` | `MODIN_DEBUG` | None | bool | True/False |
| `Engine` | `MODIN_ENGINE` | Auto-detect | str | Ray, Dask, Python, Unidist, Native |
| `StorageFormat` | `MODIN_STORAGE_FORMAT` | Pandas | str | Pandas, Native |
| `Backend` | `MODIN_BACKEND` | Auto-detect | str | Ray, Dask, Python_Test, Unidist, Pandas |
| `AutoSwitchBackend` | `MODIN_AUTO_SWITCH_BACKENDS` | False | bool | True/False |
| `ShowBackendSwitchProgress` | `MODIN_BACKEND_SWITCH_PROGRESS` | True | bool | True/False |

### Resource Parameters

| Parameter | Environment Variable | Default | Type |
|-----------|---------------------|---------|------|
| `CpuCount` | `MODIN_CPUS` | `cpu_count()` | int |
| `GpuCount` | `MODIN_GPUS` | None | int |
| `Memory` | `MODIN_MEMORY` | None | int |
| `NPartitions` | `MODIN_NPARTITIONS` | `CpuCount` | int |
| `MinRowPartitionSize` | `MODIN_MIN_ROW_PARTITION_SIZE` | 32 | int |
| `MinColumnPartitionSize` | `MODIN_MIN_COLUMN_PARTITION_SIZE` | 32 | int |

### Feature Flags

| Parameter | Environment Variable | Default | Type | Choices |
|-----------|---------------------|---------|------|---------|
| `IsExperimental` | `MODIN_EXPERIMENTAL` | None | bool | True/False |
| `ProgressBar` | `MODIN_PROGRESS_BAR` | False | bool | True/False |
| `BenchmarkMode` | `MODIN_BENCHMARK_MODE` | False | bool | True/False |
| `PersistentPickle` | `MODIN_PERSISTENT_PICKLE` | False | bool | True/False |
| `ModinNumpy` | `MODIN_NUMPY` | None | bool | True/False |
| `RangePartitioning` | `MODIN_RANGE_PARTITIONING` | None | bool | True/False |
| `AsyncReadMode` | `MODIN_ASYNC_READ_MODE` | False | bool | True/False |
| `DynamicPartitioning` | `MODIN_DYNAMIC_PARTITIONING` | False | bool | True/False |

### Logging Parameters

| Parameter | Environment Variable | Default | Type | Choices |
|-----------|---------------------|---------|------|---------|
| `LogMode` | `MODIN_LOG_MODE` | disable | str | enable, disable |
| `LogMemoryInterval` | `MODIN_LOG_MEMORY_INTERVAL` | 5 | int | >0 |
| `LogFileSize` | `MODIN_LOG_FILE_SIZE` | 10 | int | >0 (MB) |
| `MetricsMode` | `MODIN_METRICS_MODE` | enable | str | enable, disable |

### Engine-Specific Parameters

**Ray:**
- `IsRayCluster` (`MODIN_RAY_CLUSTER`): bool
- `RayRedisAddress` (`MODIN_REDIS_ADDRESS`): ExactStr
- `RayRedisPassword` (`MODIN_REDIS_PASSWORD`): ExactStr (default: random token)
- `RayInitCustomResources` (`MODIN_RAY_INIT_CUSTOM_RESOURCES`): dict
- `RayTaskCustomResources` (`MODIN_RAY_TASK_CUSTOM_RESOURCES`): dict
- `LazyExecution` (`MODIN_LAZY_EXECUTION`): str (choices: Auto, On, Off)

**Dask:**
- `DaskThreadsPerWorker` (`MODIN_DASK_THREADS_PER_WORKER`): int

**Native Pandas:**
- `NativePandasMaxRows` (`MODIN_NATIVE_PANDAS_MAX_ROWS`): int (default: 500,000)
- `NativePandasTransferThreshold` (`MODIN_NATIVE_PANDAS_TRANSFER_THRESHOLD`): int (default: 1,000,000)
- `NativePandasDeepCopy` (`MODIN_NATIVE_PANDAS_DEEP_COPY`): bool (default: False)

**Sources:** [modin/config/__init__.py:70-134](), [modin/config/envvars.py:189-1305]()

---

