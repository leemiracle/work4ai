<!-- source: DeepWiki mcp.deepwiki.com · repo simgrid/simgrid · page 9 Advanced Topics · fetched 2026-11-22 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xbt/config.h](include/xbt/config.h)
- [include/xbt/config.hpp](include/xbt/config.hpp)
- [include/xbt/functional.hpp](include/xbt/functional.hpp)
- [include/xbt/log.h](include/xbt/log.h)
- [include/xbt/misc.h](include/xbt/misc.h)
- [include/xbt/string.hpp](include/xbt/string.hpp)
- [include/xbt/sysdep.h](include/xbt/sysdep.h)
- [src/simgrid/sg_config.cpp](src/simgrid/sg_config.cpp)
- [src/xbt/config.cpp](src/xbt/config.cpp)
- [src/xbt/config_test.cpp](src/xbt/config_test.cpp)
- [src/xbt/log.cpp](src/xbt/log.cpp)
- [src/xbt/log_private.hpp](src/xbt/log_private.hpp)
- [src/xbt/snprintf.c](src/xbt/snprintf.c)
- [src/xbt/string.cpp](src/xbt/string.cpp)
- [src/xbt/xbt_log_appender_file.cpp](src/xbt/xbt_log_appender_file.cpp)
- [src/xbt/xbt_log_layout_format.cpp](src/xbt/xbt_log_layout_format.cpp)
- [src/xbt/xbt_log_layout_simple.cpp](src/xbt/xbt_log_layout_simple.cpp)
- [tools/cmake/Distrib.cmake](tools/cmake/Distrib.cmake)
- [tools/cmake/Java.cmake](tools/cmake/Java.cmake)
- [tools/cmake/MakeLib.cmake](tools/cmake/MakeLib.cmake)

</details>



This page covers advanced features and configurations in SimGrid that allow you to fine-tune simulations, optimize performance, and extend the framework's capabilities. These topics are primarily intended for users who need to customize SimGrid beyond its default settings or who need to address specific performance concerns.

For basic usage of SimGrid, please refer to [SimGrid Overview](#1). For details on the build system, see [Build System](#2).

## Configuration System

SimGrid provides a comprehensive configuration system that allows controlling almost every aspect of the simulation environment through both command-line options and programmatic APIs.

### Configuration Architecture

The configuration system is based on a type-safe key-value store that supports different data types (integers, doubles, booleans, and strings) with callbacks for value changes.

```mermaid
classDiagram
    class Config {
        -options: map
        -aliases: map
        +operator[](): ConfigurationElement&
        +alias(): void
        +register_option(): void
        +help(): void
    }
    
    class ConfigurationElement {
        <<abstract>>
        -key: string
        -desc: string
        -isdefault: bool
        +get_string_value(): string
        +set_string_value(): void
        +get_type_name(): const char*
    }
    
    class TypedConfigurationElement~T~ {
        -content: T
        -callback: function
        +get_value(): T
        +set_value(): void
        +update(): void
    }
    
    class Flag~T~ {
        -value_: T
        -name_: string
        +get(): T
        +operator T(): T
    }
    
    Config --o "*" ConfigurationElement : contains
    ConfigurationElement <|-- TypedConfigurationElement
    Flag --> TypedConfigurationElement : uses
```

Sources: [include/xbt/config.hpp](), [src/xbt/config.cpp]()

### Accessing Configuration Options

SimGrid configuration options can be set in multiple ways:

#### Command Line Interface

You can set options via command line using the `--cfg` parameter:

```
./your_program --cfg=option_name:option_value
```

For example:
```
./your_program --cfg=contexts/nthreads:4 --cfg=network/model:LV08
```

#### Programmatic API

You can also set and retrieve configuration values programmatically:

```cpp
// Setting values
simgrid::config::set_value<int>("contexts/nthreads", 4);
simgrid::config::set_value<std::string>("network/model", "LV08");

// Getting values
int threads = simgrid::config::get_value<int>("contexts/nthreads");
std::string model = simgrid::config::get_value<std::string>("network/model");
```

#### Declaring Custom Flags

You can create your own configuration flags:

```cpp
// Simple declaration
simgrid::config::declare_flag<int>("my-option", "Description of my option", 42);

// With a callback when the value changes
simgrid::config::declare_flag<int>("my-option", "Description", 42, 
    [](const int& value) { /* Do something with value */ });

// Using the Flag class for easy access throughout your code
static simgrid::config::Flag<int> my_flag("my-option", "Description", 42);
// Later access with: int value = my_flag;
```

Sources: [include/xbt/config.hpp](), [src/xbt/config.cpp]()

### Common Configuration Options

Here are some of the most frequently used configuration options:

| Category | Option | Type | Default | Description |
|----------|--------|------|---------|-------------|
| Models | cpu/model | string | "Cas01" | CPU performance model |
| | network/model | string | "LV08" | Network communication model |
| | host/model | string | "default" | Host implementation model |
| | disk/model | string | "S19" | Disk model implementation |
| Performance | precision/timing | double | varies | Numerical precision for timing |
| | precision/work-amount | double | varies | Precision for resource sharing |
| | maxmin/concurrency-limit | int | -1 | Max parallel variables in system |
| Network | network/loopback-lat | double | 0.0 | Loopback link latency |
| | network/loopback-bw | double | 10e9 | Loopback link bandwidth |
| Contexts | contexts/stack-size | int | 8×1024 KB | Stack size for contexts |
| | contexts/guard-size | int | 0/1 (platform dep.) | Guard size for stacks (pages) |
| | contexts/nthreads | int | 1 | Number of worker threads |
| | contexts/synchro | string | platform dep. | Thread synchronization mode |

Sources: [src/simgrid/sg_config.cpp]()

### Help Commands

SimGrid provides several command-line options to get help about configuration:

| Option | Description |
|--------|-------------|
| --help | Show basic help |
| --help-aliases | Show config option aliases |
| --help-logs | Show logging options |
| --help-models | Show available models |
| --help-tracing | Show tracing options |
| --cfg=option:help | Show possible values for a specific option |

Sources: [src/simgrid/sg_config.cpp]()

## Logging System

SimGrid has a sophisticated logging system inspired by log4j, allowing fine-grained control over debug and trace information.

### Logging Architecture

The logging system is organized hierarchically with categories, appenders, and layouts:

```mermaid
classDiagram
    class LogCategory {
        -parent: LogCategory*
        -firstChild: LogCategory*
        -nextSibling: LogCategory*
        -name: const char*
        -threshold: int
        -appender: LogAppender*
        -layout: LogLayout*
        -additivity: int
    }
    
    class LogEvent {
        -cat: LogCategory*
        -priority: int
        -fileName: const char*
        -functionName: const char*
        -lineNum: int
        -buffer: char*
    }
    
    class LogAppender {
        -do_append: function
        -free_: function
        -data: void*
    }
    
    class LogLayout {
        -do_layout: function
        -free_: function
        -data: void*
    }
    
    LogCategory "1" --> "0..1" LogAppender : uses
    LogCategory "1" --> "0..1" LogLayout : uses
    LogCategory "1" --> "0..1" LogCategory : parent
    LogCategory "1" --> "*" LogCategory : children
    LogEvent --> LogCategory : belongs to
    LogAppender --> LogEvent : receives
    LogLayout --> LogEvent : formats
```

Sources: [include/xbt/log.h](), [src/xbt/log_private.hpp]()

### Log Priorities

SimGrid defines the following log priorities (from lowest to highest):

1. `xbt_log_priority_trace`: Function entry/exit traces
2. `xbt_log_priority_debug`: Detailed debugging information
3. `xbt_log_priority_verbose`: Verbose information for users
4. `xbt_log_priority_info`: Normal operational messages (default)
5. `xbt_log_priority_warning`: Warning messages
6. `xbt_log_priority_error`: Error messages
7. `xbt_log_priority_critical`: Critical failures

Sources: [include/xbt/log.h]()

### Configuring Logging

You can configure logging via command-line options:

```
# Set threshold for a category
--log=category_name.threshold:priority

# Set a format for a category
--log=category_name.fmt:format_string

# Set an appender for a category
--log=category_name.app:appender_type

# Control if messages propagate to parent categories
--log=category_name.add:0/1
```

Examples:
```
# Show verbose messages for the 'host' category
--log=host.threshold:verbose

# Use a custom format for the 'network' category
--log=network.fmt:%d [%c/%p] %F:%L: %m%n

# Send 'disk' logs to a file
--log=disk.app:file:disk_log.txt

# Don't propagate 'actor' logs to parent
--log=actor.add:0
```

Sources: [src/xbt/log.cpp]()

### Format Strings

The log layout format supports the following placeholders:

| Placeholder | Description |
|-------------|-------------|
| %m | User message |
| %c | Category name |
| %p | Priority name (INFO, ERROR, etc.) |
| %h | Hostname |
| %a | Actor name |
| %t | Thread name/id |
| %i | Process ID |
| %F | Source file name |
| %L | Source line number |
| %M | Function name |
| %d | Timestamp (simulation time) |
| %r | Application age (time elapsed) |
| %n | Platform-dependent newline |
| %% | Literal % character |

Sources: [src/xbt/xbt_log_layout_format.cpp]()

### Appenders

SimGrid provides several built-in appenders:

| Appender | Description |
|----------|-------------|
| stdout | Send logs to standard output |
| stderr | Send logs to standard error (default) |
| file:NAME | Append to a file |
| rollfile:SIZE:NAME | Rolling file with maximum size |
| splitfile:SIZE:NAME | Multiple files with maximum size per file |

Sources: [src/xbt/xbt_log_appender_file.cpp]()

## Parallel Execution

SimGrid can utilize multiple threads to improve simulation performance for large-scale scenarios.

### Threading Model Architecture

```mermaid
graph TD
    subgraph "Configuration"
        CFG["Configuration System"]
        NTHREADS["contexts/nthreads: Thread count"]
        STACKSIZE["contexts/stack-size: Stack size"]
        SYNCHRO["contexts/synchro: Sync mode"]
    end
    
    subgraph "Synchronization Modes"
        FUTEX["futex: Fast user-space mutex"]
        POSIX["posix: POSIX synchronization"]
        BUSY["busy_wait: Busy waiting"]
    end
    
    subgraph "Context System"
        KERNEL["Simulation Kernel"]
        CONTEXT["Context Implementation"]
        PARMAP["Parallel Processing"]
        THREADS["Worker Threads"]
        ACTORS["User Actors"]
    end
    
    CFG --> NTHREADS
    CFG --> STACKSIZE
    CFG --> SYNCHRO
    
    SYNCHRO --> FUTEX
    SYNCHRO --> POSIX
    SYNCHRO --> BUSY
    
    NTHREADS --> CONTEXT
    STACKSIZE --> CONTEXT
    SYNCHRO --> PARMAP
    
    KERNEL --> CONTEXT
    CONTEXT --> PARMAP
    PARMAP --> THREADS
    THREADS --> ACTORS
```

Sources: [src/simgrid/sg_config.cpp]()

### Configuring Parallel Execution

SimGrid provides several settings to control parallel execution:

#### Thread Count

The number of worker threads SimGrid will use to execute user contexts:

```
--cfg=contexts/nthreads:4
```

#### Synchronization Mode

The synchronization mechanism used between worker threads:

```
--cfg=contexts/synchro:futex
```

Available modes:
- `futex`: Fast user-space mutex (Linux only)
- `posix`: Standard POSIX synchronization primitives
- `busy_wait`: Busy waiting (high CPU usage but lower latency)

#### Stack Settings

Configure memory usage for context stacks:

```
--cfg=contexts/stack-size:4096  # Stack size in KiB
--cfg=contexts/guard-size:0    # Guard pages (0 to disable)
```

Sources: [src/simgrid/sg_config.cpp]()

### Performance Considerations

When using parallel execution:

1. **Thread Count**: Start with the number of physical CPU cores. Too many threads can cause contention.

2. **Synchronization Mode**:
   - `futex` typically provides the best performance on Linux
   - `busy_wait` has lower latency but higher CPU usage
   - `posix` offers better portability but may have higher overhead

3. **Stack Size**: Lower values reduce memory usage but risk stack overflow.

4. **Use Cases**: Parallel execution benefits simulations with:
   - Many simultaneous actors
   - Computationally intensive workloads
   - Limited inter-actor dependencies

## Java Bindings and Deployment

SimGrid supports Java simulations through native bindings that allow writing simulations in Java.

```mermaid
graph TD
    subgraph "Java Application"
        JApp["Java Application"]
        SAPI["SimGrid Java API"]
        JNI["JNI Layer"]
    end
    
    subgraph "Native Libraries"
        SG["libsimgrid"]
        SGJ["libsimgrid-java"]
    end
    
    JApp --> SAPI
    SAPI --> JNI
    JNI --> SGJ
    SGJ --> SG
```

Sources: [tools/cmake/Java.cmake]()

### Building Java Support

To enable Java support, build SimGrid with:

```
cmake -Denable_java=ON [other options] ..
```

Additional Java-specific options:

| Option | Description |
|--------|-------------|
| enable_lib_in_jar | Include native libraries in the JAR file |
| merge_java_in_libsimgrid | Merge Java bindings into main SimGrid library |

Sources: [tools/cmake/Java.cmake]()

### Packaging Options

SimGrid provides several options for distributing Java simulations:

1. **Standalone JAR**: With `enable_lib_in_jar=ON`, the JAR file contains native libraries for supported platforms.

2. **Documentation**: When built with documentation enabled, the JAR includes JavaDoc.

3. **Native Libraries**: Separate native libraries can be used for platform-specific deployments.

Sources: [tools/cmake/Java.cmake]()

## Build System Customization

SimGrid uses CMake for its build system, providing numerous customization options.

### Installation Options

Control where SimGrid is installed:

```
cmake -DCMAKE_INSTALL_PREFIX=/opt/simgrid ..
```

### Library Build Options

Configure how libraries are built:

```
cmake -DCMAKE_BUILD_TYPE=Release \
      -Denable_debug=OFF \
      -Denable_documentation=ON \
      -Denable_smpi=ON \
      ..
```

Common build options:

| Option | Description |
|--------|-------------|
| CMAKE_BUILD_TYPE | Build type (Release, Debug, RelWithDebInfo) |
| enable_debug | Enable debugging features |
| enable_documentation | Build documentation |
| enable_smpi | Enable MPI simulation support |
| enable_java | Enable Java bindings |
| enable_model-checking | Enable model checking capabilities |

Sources: [tools/cmake/MakeLib.cmake](), [tools/cmake/Distrib.cmake]()

### Platform-Specific Considerations

SimGrid handles platform-specific features and libraries:

1. **macOS**: Uses `CMAKE_MACOSX_RPATH` for library path resolution.

2. **Linux**: Builds additional libraries like `sthread` for certain features.

3. **FreeBSD**: Includes platform-specific libraries like `procstat`.

Sources: [tools/cmake/MakeLib.cmake]()

## Extension Points

SimGrid provides various extension points for customizing the framework to your needs.

### Plugin System

SimGrid supports plugins to extend functionality:

```
--cfg=plugin:plugin_name
```

Common plugins include:
- Energy monitoring
- Host lifecycle monitoring
- File system inspection

### Custom Models

You can select or implement custom models for various components:

| Component | Configuration | Example Models |
|-----------|---------------|----------------|
| CPU | cpu/model | Cas01 |
| Network | network/model | LV08, CM02 |
| Host | host/model | default |
| Disk | disk/model | S19 |

Sources: [src/simgrid/sg_config.cpp]()

## Conclusion

This page has covered the advanced features of SimGrid that allow for detailed customization and optimization. By leveraging these capabilities, you can tailor SimGrid to meet specific simulation requirements and performance goals.

For more detailed information on specific components, refer to:
- [Configuration System](#9.1)
- [Parallel Execution](#9.2)
- [Programming Interfaces](#7)

---

