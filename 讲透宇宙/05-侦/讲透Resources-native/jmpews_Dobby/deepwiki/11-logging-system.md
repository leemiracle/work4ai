<!-- source: DeepWiki mcp.deepwiki.com · repo jmpews/Dobby · page 11 Logging System · fetched 2026-11-16 -->

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/mmap_file_util.h](common/mmap_file_util.h)
- [external/logging/logging.cc](external/logging/logging.cc)
- [external/logging/logging/logging.h](external/logging/logging/logging.h)
- [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc](source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc)
- [source/Backend/UserMode/UnifiedInterface/platform-posix.cc](source/Backend/UserMode/UnifiedInterface/platform-posix.cc)
- [source/MemoryAllocator/CodeMemBuffer.h](source/MemoryAllocator/CodeMemBuffer.h)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.asm](source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_bridge_arm64.asm)
- [source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_trampoline_arm64.asm](source/TrampolineBridge/ClosureTrampolineBridge/arm64/closure_trampoline_arm64.asm)
- [source/core/arch/x64/registers-x64.h](source/core/arch/x64/registers-x64.h)

</details>



## Overview

The Logging System in Dobby provides a structured framework for debug output, error reporting, and runtime monitoring. It offers multiple severity levels, configurable output destinations, and both C++ and C APIs to ensure compatibility across the entire codebase.

This page documents the logging architecture, implementation details, and how to use the system in Dobby's codebase.

Sources: [external/logging/logging/logging.h:1-10]()

## Architecture

The logging system is designed with a hierarchical structure centered around the `Logger` class, with supporting macros and C API functions to make logging accessible from any part of the codebase.

```mermaid
graph TD
    subgraph "Dobby Code"
        A["Application Code"]
    end
    
    subgraph "Logging Interfaces"
        B["LOG_* Macros"]
        C["logger_* C API"]
        D["Logger C++ Class"]
    end
    
    subgraph "Output Destinations"
        E["Console (printf)"]
        F["File (fwrite)"]
        G["Syslog"]
        H["Android Log"]
    end
    
    A -->|"DEBUG_LOG()/INFO_LOG()/etc"| B
    A -->|"logger_log_impl()"| C
    A -->|"Logger::Shared()->debug()"| D
    
    B --> D
    C --> D
    
    D -->|"output"| E
    D -->|"output"| F
    D -->|"if enable_syslog_"| G
    D -->|"if Android"| H
```

Sources: [external/logging/logging/logging.h:24-132](), [external/logging/logging/logging.h:162-195]()

### Logger Class

The core of the logging system is the `Logger` class which implements all logging functionality. It is typically accessed through a singleton instance retrieved via `Logger::Shared()`.

```mermaid
classDiagram
    class "Logger" {
        +LogLevel log_level_
        +const char* log_tag_
        +const char* log_file_
        +FILE* log_file_stream_
        +bool enable_time_tag_
        +bool enable_syslog_
        
        +Logger()
        +Logger(tag, file, level, enable_time_tag, enable_syslog)
        +static Logger* Shared()
        +setOptions(tag, file, level, enable_time_tag, enable_syslog)
        +logv(level, fmt, ap)
        +log(level, fmt, ...)
        +debug(fmt, ...)
        +info(fmt, ...)
        +warn(fmt, ...)
        +error(fmt, ...)
        +fatal(fmt, ...)
    }
```

Sources: [external/logging/logging/logging.h:24-132](), [external/logging/logging.cc:40-44]()

### Log Levels

The system defines five log levels in increasing order of severity:

| Level | Enum Value | Description | Usage |
|-------|------------|-------------|-------|
| DEBUG | LOG_LEVEL_DEBUG | Detailed debugging information | Development-time debugging |
| INFO | LOG_LEVEL_INFO | Informational messages | Runtime progress tracking |
| WARN | LOG_LEVEL_WARN | Warning conditions | Potential issues that aren't errors |
| ERROR | LOG_LEVEL_ERROR | Error conditions | Runtime errors that may allow recovery |
| FATAL | LOG_LEVEL_FATAL | Critical failures | Unrecoverable errors that terminate execution |

The `FATAL` level is unique in that it not only logs a message but also triggers a crash by attempting to write to an invalid memory address (`0x41414141`).

Sources: [external/logging/logging/logging.h:10-16](), [external/logging/logging/logging.h:192-196]()

### Logging Interfaces

The system provides three ways to log messages:

1. **C++ API**: Direct methods on the `Logger` class
2. **C API**: Functions that bridge to the C++ implementation
3. **Convenience Macros**: Simplified access that handles common cases

#### C++ API

```cpp
Logger::Shared()->debug("Processing address: %p", function_address);
Logger::Shared()->error("Failed operation: %s", error_string);
```

Sources: [external/logging/logging/logging.h:98-131]()

#### C API

```c
logger_log_impl(NULL, LOG_LEVEL_DEBUG, "Debug message: %d", value);
```

Sources: [external/logging/logging/logging.h:148-151](), [external/logging/logging.cc:138-146]()

#### Logging Macros

```c
DEBUG_LOG("Processing address: %p", function_address);
ERROR_LOG("Failed operation: %s", error_string);
```

The `ERROR_LOG` and `FATAL_LOG` macros automatically include file, line, and function information.

Sources: [external/logging/logging/logging.h:172-196]()

## Implementation Details

### Message Formatting and Output

When logging a message, the following process occurs:

1. **Level Check**: The message is only processed if its level is greater than or equal to the current log level
2. **Tag Insertion**: If a log tag is set, it is prepended to the message
3. **Time Tag**: If enabled, a timestamp is added
4. **Message Formatting**: The message is formatted using standard printf-style formatting
5. **Output Dispatch**: The formatted message is sent to configured output destinations

Sources: [external/logging/logging.cc:45-121]()

### Output Destinations

The logger can output to multiple destinations:

1. **Console**: Output via printf (default)
2. **File**: If a log file is specified
3. **Syslog**: If enabled (`enable_syslog_`)
4. **Android Log**: On Android platforms, logs are redirected to Android's logging system

Sources: [external/logging/logging.cc:102-120]()

### Platform-Specific Implementations

The logging system adapts to different platforms:

```mermaid
graph TD
    A["Logger::logv()"]
    
    B["File Output"]
    C["Console Output"]
    
    D["Apple Platform"]
    E["Android Platform"]
    F["Other Platforms"]
    
    A --> B
    A --> C
    
    A --> D
    A --> E
    A --> F
    
    D -->|"syslog()"| G["Darwin Syslog"]
    E -->|"__android_log_print()"| H["Android Logging System"]
    F -->|"printf()"| I["Standard Output"]
```

Sources: [external/logging/logging.cc:70-120]()

## Usage in Dobby

The logging system is used throughout Dobby for various purposes, with different log levels used appropriately.

### Error Reporting

```cpp
ERROR_LOG("mach error: %s", mach_error_string(kr));
ERROR_LOG("invalid argument");
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:18-21](), [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:42-44]()

### Debug Information

```cpp
DEBUG_LOG("code patch %p won't use remap", address);
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:101-102]()

### Memory Management Errors

```cpp
ERROR_LOG("OSMemory::SetPermission: %s", ((const char *)strerror(errno)));
```

Sources: [source/Backend/UserMode/UnifiedInterface/platform-posix.cc:166-167]()

### Thread Creation Errors

```cpp
ERROR_LOG("pthread create failed");
```

Sources: [source/Backend/UserMode/UnifiedInterface/platform-posix.cc:90-91]()

## Configuration

The logging system can be configured in several ways:

### Setting Log Options

```cpp
// C API
logger_set_options(NULL, "DobbyHook", "dobby.log", LOG_LEVEL_INFO, true, false);

// C++ API
Logger::Shared()->setOptions("DobbyHook", "dobby.log", LOG_LEVEL_INFO, true, false);
```

Sources: [external/logging/logging/logging.h:53-61](), [external/logging/logging.cc:130-136]()

### Compile-Time Settings

Several compile-time options can modify logging behavior:

1. **DOBBY_LOGGING_DISABLE**: Completely disables all logging
2. **LOG_LEVEL**: Sets the default log level
3. **NO_FUNC_CALL_TRACE**: Disables function call tracing
4. **LOG_FUNCTION_IMPL**: Allows specifying a custom logging function

Sources: [external/logging/logging/logging.h:140-146](), [external/logging/logging/logging.h:198-204]()

## Advanced Features

### Function Call Tracing

The system provides a macro for tracing function calls:

```cpp
__FUNC_CALL_TRACE__();  // Logs function name and line number
```

Sources: [external/logging/logging/logging.h:198-204]()

### Special Macros

```cpp
UNIMPLEMENTED();  // Logs fatal error for unimplemented code
UNREACHABLE();    // Logs fatal error for unreachable code
```

Sources: [external/logging/logging/logging.h:207-208]()

## Integration with Dobby Framework

The logging system is deeply integrated into the Dobby framework, providing visibility into operations at all levels:

```mermaid
graph TD
    subgraph "Dobby Core Components"
        A["InterceptRouting"]
        B["SymbolResolver"]
        C["InstructionRelocation"]
        D["TrampolineBridge"]
        E["MemoryAllocator"]
    end
    
    subgraph "Logging System"
        F["Logger::Shared()"]
        G["DEBUG_LOG()"]
        H["INFO_LOG()"]
        I["WARN_LOG()"]
        J["ERROR_LOG()"]
        K["FATAL_LOG()"]
    end
    
    A -->|"Error reporting"| J
    A -->|"Debug info"| G
    
    B -->|"Symbol resolution failures"| J
    B -->|"Resolution success"| H
    
    C -->|"Relocation issues"| J
    
    D -->|"Bridge generation"| G
    
    E -->|"Memory allocation failures"| J
    E -->|"Permission errors"| J
```

Sources: [source/Backend/UserMode/ExecMemory/code-patch-tool-darwin.cc:18-21](), [source/Backend/UserMode/UnifiedInterface/platform-posix.cc:166-167]()

## Performance Considerations

The logging system is designed to have minimal impact when not in use:

1. **Level Filtering**: Messages below the current log level are filtered at the macro level, avoiding function calls
2. **Compile-time Disabling**: All logging can be disabled with a compiler flag
3. **Format Processing**: Format processing only occurs if the message will be logged

Sources: [external/logging/logging/logging.h:162-170](), [external/logging/logging.cc:45-47]()

The Dobby logging system provides a powerful yet flexible way to gain visibility into the framework's operations while maintaining efficiency and performance.