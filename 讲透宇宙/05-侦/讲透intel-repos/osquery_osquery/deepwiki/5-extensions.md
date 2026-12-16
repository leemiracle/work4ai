<!-- source: DeepWiki mcp.deepwiki.com · repo osquery/osquery · page 5 Extensions · fetched 2026-11-19 -->

# Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/wiki/deployment/anomaly-detection.md](docs/wiki/deployment/anomaly-detection.md)
- [docs/wiki/deployment/configuration.md](docs/wiki/deployment/configuration.md)
- [docs/wiki/deployment/extensions.md](docs/wiki/deployment/extensions.md)
- [docs/wiki/deployment/file-carving.md](docs/wiki/deployment/file-carving.md)
- [docs/wiki/deployment/log-aggregation.md](docs/wiki/deployment/log-aggregation.md)
- [docs/wiki/deployment/logging.md](docs/wiki/deployment/logging.md)
- [docs/wiki/development/config-plugins.md](docs/wiki/development/config-plugins.md)
- [docs/wiki/development/creating-tables.md](docs/wiki/development/creating-tables.md)
- [docs/wiki/development/logger-plugins.md](docs/wiki/development/logger-plugins.md)
- [docs/wiki/development/options-arguments.md](docs/wiki/development/options-arguments.md)
- [docs/wiki/development/osquery-sdk.md](docs/wiki/development/osquery-sdk.md)
- [docs/wiki/development/pubsub-framework.md](docs/wiki/development/pubsub-framework.md)
- [docs/wiki/development/unit-tests.md](docs/wiki/development/unit-tests.md)
- [docs/wiki/installation/cli-flags.md](docs/wiki/installation/cli-flags.md)
- [docs/wiki/installation/custom-packages.md](docs/wiki/installation/custom-packages.md)
- [docs/wiki/installation/install-linux.md](docs/wiki/installation/install-linux.md)
- [docs/wiki/introduction/using-osqueryd.md](docs/wiki/introduction/using-osqueryd.md)
- [docs/wiki/introduction/using-osqueryi.md](docs/wiki/introduction/using-osqueryi.md)
- [mkdocs.yml](mkdocs.yml)
- [osquery/core/init.cpp](osquery/core/init.cpp)
- [osquery/core/system.cpp](osquery/core/system.cpp)
- [osquery/core/tests/watcher_tests.cpp](osquery/core/tests/watcher_tests.cpp)
- [osquery/core/watcher.cpp](osquery/core/watcher.cpp)
- [osquery/core/watcher.h](osquery/core/watcher.h)
- [osquery/extensions/extensions.cpp](osquery/extensions/extensions.cpp)
- [osquery/extensions/interface.cpp](osquery/extensions/interface.cpp)
- [osquery/extensions/interface.h](osquery/extensions/interface.h)
- [tools/deployment/osquery.example.conf](tools/deployment/osquery.example.conf)

</details>



Extensions in osquery provide a mechanism for extending the platform's functionality without modifying the core codebase. They run as separate processes that communicate with the main osquery process via Thrift RPC, enabling custom tables, configuration plugins, and logger plugins to be integrated seamlessly.

This document explains how osquery extensions work, how to use them, and how they are managed by the osquery platform. For information about developing extensions, see [SDK and Extensions](../development/osquery-sdk.md).

## Overview

Extensions allow you to add functionality to osquery without changing its core code. This is particularly useful for:

1. Implementing proprietary or custom tables
2. Adding custom configuration or logging plugins
3. Supporting specialized monitoring needs specific to your environment
4. Extending osquery with data from internal systems

Extensions run as separate processes that communicate with the osquery daemon through an inter-process communication (IPC) channel. This isolation provides stability (a crashing extension won't take down the main osquery process) and security (extensions can run with different permissions).

Sources: [osquery/extensions/extensions.cpp:61-89](osquery/extensions/extensions.cpp:61-89), [docs/wiki/deployment/extensions.md:1-3](docs/wiki/deployment/extensions.md:1-3)

## Architecture

The extension system comprises several key components that work together to enable the seamless integration of external functionality.

### Extension Communication Architecture

```mermaid
graph TD
    subgraph "osquery Core Process"
        ExtManager["ExtensionManager"]
        Registry["Registry System"]
        Plugin["Core Plugins"]
    end
    
    subgraph "Extension Process 1"
        Ext1["Extension"]
        Table1["Custom Tables"]
        Logger1["Custom Logger"]
    end
    
    subgraph "Extension Process 2"
        Ext2["Extension"]
        Table2["Custom Tables"]
        Config1["Custom Config Plugin"]
    end
    
    ExtManager <-->|"Thrift IPC (UNIX Socket)"| Ext1
    ExtManager <-->|"Thrift IPC (UNIX Socket)"| Ext2
    Ext1 --> Table1
    Ext1 --> Logger1
    Ext2 --> Table2
    Ext2 --> Config1
    Registry <--> ExtManager
    Registry <--> Plugin
```

Sources: [osquery/extensions/extensions.cpp:109-199](osquery/extensions/extensions.cpp:109-199), [osquery/extensions/interface.cpp:109-153](osquery/extensions/interface.cpp:109-153)

### Extension Registration Process

When an extension starts, it goes through several steps to register with the osquery core process:

```mermaid
sequenceDiagram
    participant Extension
    participant ExtManager as ExtensionManager
    participant Registry as Registry

    Extension->>ExtManager: registerExtension(info, registry)
    ExtManager->>ExtManager: Verify SDK compatibility
    ExtManager->>ExtManager: Check for duplicate extension
    ExtManager->>Registry: addBroadcast(registry)
    ExtManager->>Extension: Return RouteUUID
    
    loop Extension Lifetime
        ExtManager->>Extension: Ping()
        Extension->>ExtManager: Pong(status)
    end
    
    Extension->>ExtManager: deregisterExtension(RouteUUID)
    ExtManager->>Registry: removeBroadcast(RouteUUID)
```

Sources: [osquery/extensions/interface.cpp:109-174](osquery/extensions/interface.cpp:109-174), [osquery/extensions/extensions.cpp:493-566](osquery/extensions/extensions.cpp:493-566)

## Extension Management

Osquery provides several mechanisms for managing extensions, including auto-loading, monitoring, and health checking.

### Auto-loading Extensions

Osquery can automatically load extensions at startup using the `--extensions_autoload` flag, which points to a file containing a list of extension paths. The daemon will verify each extension's permissions, launch it as a child process, and monitor its health.

```
--extensions_autoload=/etc/osquery/extensions.load
```

A sample extensions.load file might look like:
```
/usr/lib/osquery/extensions/example_extension.ext
/usr/lib/osquery/extensions/custom_tables.ext
```

Sources: [osquery/extensions/extensions.cpp:379-472](osquery/extensions/extensions.cpp:379-472), [docs/wiki/deployment/extensions.md:20-37](docs/wiki/deployment/extensions.md:20-37)

### Extension Watchdog

The watchdog system monitors extensions for resource usage (CPU, memory) and health. If an extension exceeds configured resource limits, it can be restarted or terminated.

```mermaid
graph TD
    subgraph "Watchdog Process"
        WatchDog["Watcher"]
        WatchRunner["WatcherRunner"]
    end
    
    subgraph "osquery Core Process"
        Worker["Worker Process"]
    end
    
    subgraph "Extension Processes"
        Ext1["Extension 1"]
        Ext2["Extension 2"]
    end
    
    WatchDog -->|"Monitor"| Worker
    WatchRunner -->|"Monitor resources/health"| Ext1
    WatchRunner -->|"Monitor resources/health"| Ext2
    WatchRunner -->|"Restart if necessary"| Ext1
    WatchRunner -->|"Restart if necessary"| Ext2
```

Sources: [osquery/core/watcher.cpp:227-397](osquery/core/watcher.cpp:227-397), [osquery/core/watcher.h:95-208](osquery/core/watcher.h:95-208)

## Configuration Options

Osquery provides several flags to control extension behavior:

| Flag | Description | Default |
|------|-------------|---------|
| `--disable_extensions` | Disable extensions API | `false` |
| `--extensions_socket` | Path to extensions UNIX domain socket | `OSQUERY_SOCKET/osquery.em` |
| `--extensions_autoload` | Path to extensions.load file | `OSQUERY_HOME/extensions.load` |
| `--extensions_timeout` | Seconds to wait for autoloaded extensions | `3` |
| `--extensions_interval` | Seconds between extension connectivity checks | `3` |
| `--extensions_require` | Comma-separated list of required extensions | `""` |
| `--enable_extensions_watchdog` | Enable watchdog for extensions | `false` |

When `--extensions_require` is specified, osquery will not start unless all the specified extensions successfully register.

Sources: [osquery/extensions/extensions.cpp:62-89](osquery/extensions/extensions.cpp:62-89), [docs/wiki/installation/cli-flags.md:175-207](docs/wiki/installation/cli-flags.md:175-207)

## Extension Security

Extensions must have secure permissions to be loaded by osquery. This prevents malicious code execution and unauthorized modifications.

### Binary Permissions

On UNIX systems, extension binaries must:
- Be owned by the root user
- Not be writable by any non-root user

On Windows, extension directories must:
- Be owned by Administrators
- Have inherited DACLs removed
- Have inheritance disabled

This ensures that only authorized users can modify extension binaries.

Sources: [osquery/extensions/extensions.cpp:391-440](osquery/extensions/extensions.cpp:391-440), [docs/wiki/deployment/extensions.md:8-18](docs/wiki/deployment/extensions.md:8-18)

### Resource Limits

By default, extensions are not subject to the same resource limits as the osquery worker process. You can enable resource monitoring for extensions with the `--enable_extensions_watchdog` flag, which will enforce memory and CPU limits.

Sources: [osquery/core/watcher.cpp:370-385](osquery/core/watcher.cpp:370-385)

## Troubleshooting Extensions

Common issues with extensions include:

1. **Socket permission issues**: Ensure the osquery process has permission to access the extensions socket
2. **Binary permission issues**: Check that extension binaries have the correct permissions
3. **Extension crashes**: Check extension logs for errors; the watchdog will attempt to restart crashed extensions
4. **Timeout issues**: Increase `--extensions_timeout` if extensions take longer to register

To help with debugging, examine osquery logs for extensions-related messages. The watcher process will log when extensions are started, stopped, or fail health checks.

Sources: [osquery/extensions/extensions.cpp:493-566](osquery/extensions/extensions.cpp:493-566), [osquery/core/watcher.cpp:360-397](osquery/core/watcher.cpp:360-397)

## Extension Lifecycle

The extension lifecycle consists of several phases:

```mermaid
stateDiagram-v2
    [*] --> Start
    Start --> Registering: Extension process begins
    Registering --> Running: Successful registration
    Registering --> Failed: Registration failure
    Running --> Monitored: Watchdog monitoring
    Monitored --> Unhealthy: Resource limit exceeded
    Monitored --> Crashed: Extension process died
    Unhealthy --> Restarted: Watchdog restarts
    Crashed --> Restarted: Watchdog restarts
    Restarted --> Registering
    Running --> Deregistered: Extension shutdown
    Deregistered --> [*]
    Failed --> [*]
```

Sources: [osquery/extensions/extensions.cpp:227-306](osquery/extensions/extensions.cpp:227-306), [osquery/core/watcher.cpp:227-397](osquery/core/watcher.cpp:227-397)

## Extension Interfaces

Extensions implement the `ExtensionInterface` while the osquery core implements the `ExtensionManagerInterface`. These interfaces define the methods available through the Thrift RPC mechanism.

### ExtensionInterface

- `ping()`: Checks extension health
- `call()`: Invokes registry items
- `shutdown()`: Gracefully stops the extension

### ExtensionManagerInterface

- `extensions()`: Lists registered extensions
- `options()`: Retrieves osquery options
- `registerExtension()`: Registers a new extension
- `deregisterExtension()`: Removes an extension
- `query()`: Executes a SQL query
- `getQueryColumns()`: Gets column information for a query

Sources: [osquery/extensions/interface.h:52-206](osquery/extensions/interface.h:52-206), [osquery/extensions/interface.cpp:63-217](osquery/extensions/interface.cpp:63-217)

## Conclusion

Extensions provide a powerful way to extend osquery's functionality without modifying its core code. By running as separate processes and communicating via Thrift RPC, extensions offer a clean separation between core and custom functionality while maintaining performance and security.

The extension system, combined with osquery's watchdog monitoring, creates a robust framework for extending osquery's capabilities to meet specific organizational needs.

---

