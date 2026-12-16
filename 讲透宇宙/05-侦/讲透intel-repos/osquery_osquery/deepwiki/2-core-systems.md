<!-- source: DeepWiki mcp.deepwiki.com · repo osquery/osquery · page 2 Core Systems · fetched 2026-11-19 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/core/init.cpp](osquery/core/init.cpp)
- [osquery/core/system.cpp](osquery/core/system.cpp)
- [osquery/core/tests/watcher_tests.cpp](osquery/core/tests/watcher_tests.cpp)
- [osquery/core/watcher.cpp](osquery/core/watcher.cpp)
- [osquery/core/watcher.h](osquery/core/watcher.h)
- [osquery/extensions/extensions.cpp](osquery/extensions/extensions.cpp)
- [osquery/extensions/interface.cpp](osquery/extensions/interface.cpp)
- [osquery/extensions/interface.h](osquery/extensions/interface.h)

</details>



The Core Systems in osquery provide the fundamental infrastructure that powers the platform's ability to query operating system information through SQL. This document explains the key systems that enable osquery's operation, including initialization, registry, watchdog, and extension systems. For information about SQL and tables implementation, see [SQL and Tables](#3).

## Overview of Core Systems

The osquery platform consists of several interconnected core systems that work together to provide its functionality. These core systems handle process lifecycle, plugin management, resource monitoring, and extensibility.

```mermaid
graph TD
    subgraph "Core Systems"
        init["Initialization System"]
        registry["Registry System"]
        watchdog["Watchdog System"]
        extensions["Extension System"]
        config["Configuration System"]
        logger["Logging System"]
        database["Database System"]
        events["Events System"]
    end

    init --> registry
    init --> config
    init --> watchdog
    init --> logger
    init --> database
    init --> extensions
    init --> events

    registry --> extensions
    watchdog --> |"monitors"| extensions
    watchdog --> |"monitors"| worker["Worker Process"]
    extensions --> registry
```

Sources: [osquery/core/init.cpp:257-425](), [osquery/core/watcher.cpp:96-175]()

## Initialization System

The Initialization System manages osquery startup, bootstrapping the application in different modes (shell, daemon), and preparing all services. It handles command-line arguments, environment setup, and the sequence of initialization for all other systems.

```mermaid
sequenceDiagram
    participant Startup as "Main Entry Point"
    participant Initializer
    participant Registry
    participant ExtManager as "Extension Manager"
    participant Config
    participant Logger
    participant Watchdog
    
    Startup->>Initializer: Initializer(argc, argv, tool)
    Note over Initializer: Parse flags, determine tool type
    Initializer->>Registry: registryAndPluginInit()
    
    alt isDaemon
        Initializer->>Initializer: initDaemon()
        Initializer->>Initializer: initWorkerWatcher()
    else isShell
        Initializer->>Initializer: initShell()
    end

    Initializer->>Initializer: start()
    Initializer->>ExtManager: startExtensionManager()
    Initializer->>Registry: setActive("config", plugin)
    Initializer->>Config: load()
    Initializer->>Registry: setActive("logger", plugin)
    Initializer->>Logger: initLogger()
    Initializer->>Registry: setActive("distributed", plugin)
    
    alt !disable_events
        Initializer->>Events: attachEvents()
    end
```

The Initializer class manages the entire startup process, with key methods:

- **Constructor**: Processes command-line arguments, determines tool type (shell vs daemon)
- **initDaemon()**: Sets up daemon-specific configuration
- **initShell()**: Configures shell environment
- **initWatcher()**: Creates watchdog process for monitoring workers
- **initWorker()**: Sets up a worker process
- **start()**: Triggers all system initialization

When starting as a daemon, osquery follows a unique process model with a watchdog-worker architecture for stability and safety.

Sources: [osquery/core/init.cpp:257-304](), [osquery/core/init.cpp:474-600](), [osquery/core/init.cpp:676-816]()

## Registry System

The Registry System is the central plugin management hub in osquery, enabling modular and extensible functionality across the platform. It acts as a service locator and dependency injection mechanism.

```mermaid
classDiagram
    class Registry {
        +add(RegistryPlugin)
        +remove(RegistryPlugin)
        +call(plugin_name, request)
        +route(plugin_name, request)
    }
    
    class TablePlugin {
        +generate(QueryContext)
        +columns()
    }
    
    class ConfigPlugin {
        +genConfig()
        +genPack()
    }
    
    class LoggerPlugin {
        +logString()
        +logStatus()
    }
    
    class EventPublisher {
        +setUp()
        +tearDown()
        +run()
        +fire(EventContext)
    }
    
    class EventSubscriber {
        +init()
        +subscribe()
        +callback(EventContext)
    }
    
    class DatabasePlugin {
        +get(domain, key, value)
        +put(domain, key, value)
        +remove(domain, key)
    }
    
    Registry "1" *-- "many" TablePlugin
    Registry "1" *-- "many" ConfigPlugin
    Registry "1" *-- "many" LoggerPlugin
    Registry "1" *-- "many" EventPublisher
    Registry "1" *-- "many" EventSubscriber
    Registry "1" *-- "many" DatabasePlugin
    
    EventPublisher --> EventSubscriber: notifies
    EventSubscriber --|> TablePlugin: implements
```

The Registry system maintains several registry types:

| Registry Type | Purpose | Example Plugins |
|---------------|---------|-----------------|
| config | Configuration sources | filesystem, tls |
| logger | Log destinations | filesystem, tls, syslog |
| table | Data sources for SQL tables | processes, users, file |
| event_publisher | Event sources | inotify, file_events, syslog |
| event_subscriber | Event processors | file_events |
| database | Data storage | rocksdb, sqlite |

When a component needs to use a plugin, it requests it through the Registry, which routes the call to the appropriate implementation. This allows for:

1. Runtime selection of plugin implementations
2. Extensions to add new plugin implementations
3. Centralized plugin management

Sources: [osquery/core/init.cpp:373]()

## Watchdog System

The Watchdog System monitors osquery processes (workers and extensions) to ensure they remain healthy and within resource limits. It's a supervisor architecture that enforces stability.

```mermaid
graph TD
    subgraph "Watchdog System"
        watchdog["Watchdog Process<br>(Watcher)"]
        worker["Worker Process"]
        ext1["Extension 1"]
        ext2["Extension 2"]
        watcher_runner["WatcherRunner"]
        watcher_watcher["WatcherWatcherRunner"]
    end

    watchdog --> |"creates/monitors"| worker
    watchdog --> |"creates/monitors"| ext1
    watchdog --> |"creates/monitors"| ext2
    watchdog --> |"runs"| watcher_runner
    worker --> |"runs"| watcher_watcher
    
    watcher_runner --> |"checks"| worker_health["isChildSane()"]
    watcher_runner --> |"checks"| watchdog_health["isWatcherHealthy()"]
    
    worker_health --> |"evaluates"| mem_limits["Memory Limits"]
    worker_health --> |"evaluates"| cpu_limits["CPU Limits"]
    worker_health --> |"evaluates"| latency_limits["Latency Limits"]
```

The Watchdog system consists of:

- **Watcher**: Maintains state for monitored processes
- **WatcherRunner**: Thread that performs resource monitoring
- **WatcherWatcherRunner**: Monitors the watcher from the worker process

Resource limits enforced by the watchdog:

| Limit Type | Default | Restrictive | Purpose |
|------------|---------|-------------|---------|
| MEMORY_LIMIT | 200MB | 100MB | Maximum memory a worker can use |
| UTILIZATION_LIMIT | 10% | 5% | Maximum CPU percentage |
| LATENCY_LIMIT | 12s | 6s | Time period for sustained CPU usage |
| INTERVAL | 3s | 3s | How often to check limits |

The watchdog monitoring cycle:
1. Periodically check worker and extension processes
2. Calculate resource usage (memory, CPU)
3. Compare against configured limits
4. If limits are exceeded, terminate and restart the process

Workers that exceed resource limits are responsibly restarted, maintaining system stability and preventing runaway resource consumption.

Sources: [osquery/core/watcher.cpp:45-93](), [osquery/core/watcher.cpp:227-329](), [osquery/core/watcher.cpp:403-440]()

## Extension System

The Extension System enables osquery's functionality to be extended through external processes that communicate via a Thrift interface. Extensions can add new tables, log destinations, configuration sources, and more.

```mermaid
sequenceDiagram
    participant ExtProc as "Extension Process"
    participant ExtMgr as "Extension Manager"
    participant Registry
    participant Worker as "Worker Process"
    
    ExtProc->>ExtMgr: registerExtension(info, registry)
    ExtMgr->>Registry: addBroadcast(uuid, registry)
    ExtMgr-->>ExtProc: Return UUID
    
    Worker->>Registry: call(registry, item, request)
    Registry->>ExtMgr: route(uuid, registry, item, request)
    ExtMgr->>ExtProc: call(registry, item, request)
    ExtProc-->>ExtMgr: response
    ExtMgr-->>Registry: response
    Registry-->>Worker: response
    
    Note over ExtProc, Worker: Health Monitoring
    loop Every interval seconds
        ExtMgr->>ExtProc: ping()
        ExtProc-->>ExtMgr: pong
    end
```

Key classes:

- **ExtensionManagerInterface**: Manages registry of extensions
- **ExtensionInterface**: API implementation for extension processes
- **ExtensionClient/ExtensionManagerClient**: Thrift clients for communication
- **ExtensionRunner/ExtensionManagerRunner**: Service threads for Thrift servers

Extensions communicate with osquery core using Thrift RPC over UNIX domain sockets (or named pipes on Windows). The lifecycle includes:

1. **Loading**: Extensions are loaded from configured paths
2. **Registration**: Extensions register with the extension manager
3. **Communication**: Extensions expose plugins through the Registry system
4. **Monitoring**: The watchdog monitors extension health
5. **Shutdown**: Extensions can be stopped and unloaded

The extension system is essential for:
- Adding custom tables without modifying core code
- Implementing proprietary monitoring solutions
- Integrating with external systems
- Distributing plugins as separate packages

Sources: [osquery/extensions/extensions.cpp:130-153](), [osquery/extensions/extensions.cpp:473-566](), [osquery/extensions/interface.cpp:109-152]()

## Database System

The Database System provides a key-value storage mechanism that osquery uses to persist state information. It abstracts different backend implementations through the Registry system.

```mermaid
graph TD
    subgraph "Database System" 
        database["DatabasePlugin Interface"]
        rocksdb["RocksDB Plugin"]
        sqlite["SQLite Plugin"]
        ephemeral["Ephemeral Plugin"]
    end
    
    database --> rocksdb
    database --> sqlite
    database --> ephemeral
    
    Registry --> database
    
    query_data["Query Results"] --> database
    scheduler["Scheduled Queries"] --> database
    extensions["Extension State"] --> database
    system_state["System State"] --> database
```

The database stores:
- Query results for differential logging
- Extension registration information
- Host identifiers and instance data
- Scheduled query state

Sources: [osquery/core/init.cpp:686-700]()

## Logging System

The Logging System provides uniform logging interfaces for events, query results, and system information. It supports multiple logging destinations through the Registry system.

```mermaid
graph TD
    subgraph "Logging System"
        logger["LoggerPlugin Interface"]
        filesystem["Filesystem Plugin"]
        tls["TLS Plugin"] 
        syslog["Syslog Plugin"]
        kafka["Kafka Plugin"]
        aws["AWS Plugin"]
    end
    
    logger --> filesystem
    logger --> tls
    logger --> syslog
    logger --> kafka
    logger --> aws
    
    Registry --> logger
    
    query_results["Query Results"] --> logger
    status_logs["Status Logs"] --> logger
    snapshot_logs["Snapshot Logs"] --> logger
```

The logging system handles:
- SQL query results
- Status logs and errors
- Audit events
- Performance information

Each log type can be routed to different destinations based on configuration.

Sources: [osquery/core/init.cpp:766-779]()

## Configuration System

The Configuration System manages osquery's runtime configuration, including scheduled queries, table options, and plugin settings. It can load configuration from multiple sources through the Registry.

```mermaid
graph TD
    subgraph "Configuration System"
        config["ConfigPlugin Interface"]
        filesystem["Filesystem Plugin"]
        tls["TLS Plugin"]
        aws["AWS Plugin"]
    end
    
    config --> filesystem
    config --> tls
    config --> aws
    
    Registry --> config
    
    scheduled_queries["Scheduled Queries"] --> config
    options["Flag Overrides"] --> config
    packs["Query Packs"] --> config
    decorators["Decorators"] --> config
```

Configuration elements include:
- Scheduled queries and intervals
- Allowlisted/denylist tables and options
- Decorators for query results
- Logging and plugin options

The configuration system can merge settings from multiple sources based on precedence rules.

Sources: [osquery/core/init.cpp:755-764]()

## Events System

The Events System provides a publish-subscribe architecture for handling system events. Events are generated by publishers and processed by subscribers to create event-based tables.

```mermaid
graph TD
    subgraph "Events System"
        event_factory["EventFactory"]
        publisher["EventPublisher Interface"]
        subscriber["EventSubscriber Interface"]
        
        file_events["FileEvents Publisher"]
        process_events["ProcessEvents Publisher"]
        socket_events["SocketEvents Publisher"]
        
        file_integrity["FileIntegrity Subscriber"]
        process_file_events["ProcessFileEvents Subscriber"]
    end
    
    event_factory --> publisher
    event_factory --> subscriber
    
    publisher --> file_events
    publisher --> process_events
    publisher --> socket_events
    
    subscriber --> file_integrity
    subscriber --> process_file_events
    
    file_events --> file_integrity
    process_events --> process_file_events
```

The events system:
- Captures system events asynchronously
- Buffers events for subscribers
- Transforms events into queryable data
- Supports time-based event retention

Events enable real-time monitoring and auditing capabilities in osquery.

Sources: [osquery/core/init.cpp:804-815]()

## System Interaction

The core systems in osquery are designed to work together, providing a robust platform for SQL-based system introspection:

1. **Initialization** bootstraps all other systems
2. **Registry** connects and manages all plugins
3. **Watchdog** ensures stability and resource discipline
4. **Extensions** enable third-party additions
5. **Database** persists state information
6. **Logging** captures results and diagnostic data
7. **Configuration** controls runtime behavior
8. **Events** handles asynchronous monitoring

This architecture provides a resilient and extensible platform that can adapt to different deployment scenarios while maintaining consistent behavior and performance characteristics.

Sources: [osquery/core/init.cpp:676-816]()

---

