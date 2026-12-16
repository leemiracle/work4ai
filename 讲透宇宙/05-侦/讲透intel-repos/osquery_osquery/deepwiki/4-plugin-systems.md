<!-- source: DeepWiki mcp.deepwiki.com · repo osquery/osquery · page 4 Plugin Systems · fetched 2026-11-19 -->

# Plugin Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/config/config.cpp](osquery/config/config.cpp)
- [osquery/config/packs.cpp](osquery/config/packs.cpp)
- [osquery/config/tests/config_tests.cpp](osquery/config/tests/config_tests.cpp)
- [osquery/database/database.cpp](osquery/database/database.cpp)
- [osquery/dispatcher/scheduler.cpp](osquery/dispatcher/scheduler.cpp)
- [osquery/events/darwin/fsevents.cpp](osquery/events/darwin/fsevents.cpp)
- [osquery/events/darwin/fsevents.h](osquery/events/darwin/fsevents.h)
- [osquery/events/events.cpp](osquery/events/events.cpp)
- [osquery/events/linux/inotify.cpp](osquery/events/linux/inotify.cpp)
- [osquery/events/linux/inotify.h](osquery/events/linux/inotify.h)
- [osquery/events/tests/events_tests.cpp](osquery/events/tests/events_tests.cpp)
- [osquery/logger/logger.cpp](osquery/logger/logger.cpp)
- [osquery/tables/utility/osquery.cpp](osquery/tables/utility/osquery.cpp)
- [osquery/utils/info/platform_type.h](osquery/utils/info/platform_type.h)
- [specs/utility/osquery_info.table](specs/utility/osquery_info.table)
- [specs/utility/osquery_packs.table](specs/utility/osquery_packs.table)

</details>



This document provides a technical overview of osquery's plugin architecture, which forms the foundation for extensibility in the codebase. The plugin systems allow various components to be dynamically registered, discovered, and used at runtime, enabling developers to extend osquery's functionality without modifying core code.

For information about specific plugin implementations, see the following pages:
- [Config Plugin System](#4.1)
- [Events Framework](#4.2)
- [Logger Plugin System](#4.3)
- [Database Plugin System](#4.4)

## Registry System Overview

At the core of osquery's extensibility is the Registry system, which acts as a central hub for managing all plugins. The Registry implements a service locator pattern allowing dynamic registration and discovery of plugins.

```mermaid
graph TD
    subgraph "Registry Core"
        RegistryFactory["RegistryFactory"]
        Registry["Registry<PluginType>"]
    end
    
    subgraph "Plugin Types"
        ConfigRegistry["ConfigPlugin Registry"]
        LoggerRegistry["LoggerPlugin Registry"]
        DatabaseRegistry["DatabasePlugin Registry"]
        EventPublisherRegistry["EventPublisher Registry"]
        EventSubscriberRegistry["EventSubscriber Registry"]
    end
    
    RegistryFactory --> ConfigRegistry
    RegistryFactory --> LoggerRegistry
    RegistryFactory --> DatabaseRegistry
    RegistryFactory --> EventPublisherRegistry
    RegistryFactory --> EventSubscriberRegistry
    
    subgraph "Plugin Implementations"
        ConfigPlugins["ConfigPlugin Implementations"]
        LoggerPlugins["LoggerPlugin Implementations"]
        DatabasePlugins["DatabasePlugin Implementations"]
        Publishers["EventPublisher Implementations"]
        Subscribers["EventSubscriber Implementations"]
    end
    
    ConfigRegistry --> ConfigPlugins
    LoggerRegistry --> LoggerPlugins
    DatabaseRegistry --> DatabasePlugins
    EventPublisherRegistry --> Publishers
    EventSubscriberRegistry --> Subscribers
```

Sources: [osquery/config/config.cpp:64-73](). [osquery/logger/logger.cpp:94-95](). [osquery/database/database.cpp:29-30](). [osquery/events/events.cpp:22-77]().

## Plugin Registration and Initialization

Plugins are registered with their respective registries using the `CREATE_REGISTRY` and `REGISTER` macros, which establish type-specific registries. When osquery initializes, it loads and initializes plugins from these registries.

```mermaid
sequenceDiagram
    participant App as "osquery Application"
    participant Factory as "RegistryFactory"
    participant Registry as "Type Registry"
    participant Plugin as "Plugin Implementation"
    
    App->>Factory: initialize()
    Factory->>Registry: setUp()
    
    App->>Factory: registry("type")
    Factory-->>App: Registry instance
    
    App->>Registry: plugin("name")
    Registry-->>App: Plugin instance
    
    App->>Plugin: call() or type-specific method
    Plugin-->>App: Result
```

Sources: [osquery/config/config.cpp:64-73](). [osquery/events/linux/inotify.cpp:56-57](). [osquery/events/darwin/fsevents.cpp:53-54]().

## Main Plugin Systems

osquery implements four primary plugin systems:

| Plugin System | Purpose | Base Class | Registration |
|---------------|---------|------------|--------------|
| Config | Loading configuration from various sources | ConfigPlugin | CREATE_REGISTRY(ConfigPlugin, "config") |
| Logger | Sending logs to various destinations | LoggerPlugin | CREATE_REGISTRY(LoggerPlugin, "logger") |
| Database | Storage backend abstraction | DatabasePlugin | CREATE_REGISTRY(DatabasePlugin, "database") |
| Events | Publishing and subscribing to system events | EventPublisher/EventSubscriber | REGISTER macros |

Sources: [osquery/config/config.cpp:64-73](). [osquery/logger/logger.cpp:94-95](). [osquery/database/database.cpp:29-30]().

## Config Plugin System

The Config plugin system manages loading configuration data into osquery from various sources, enabling flexible configuration management.

```mermaid
graph TD
    subgraph "Config System"
        ConfigManager["Config::get() Singleton"]
        ConfigPlugin["ConfigPlugin Base Class"]
        ConfigParserPlugin["ConfigParserPlugin Base Class"]
    end
    
    subgraph "Plugin Implementations"
        Filesystem["FilesystemConfigPlugin"]
        TLS["TLSConfigPlugin"]
    end
    
    subgraph "Parser Implementations"
        PacksParser["PacksConfigParser"]
        OptionsParser["OptionsConfigParser"]
        EventsParser["EventsConfigParser"]
    end
    
    ConfigManager -->|"uses"| ConfigPlugin
    ConfigPlugin -->|"registers"| Filesystem
    ConfigPlugin -->|"registers"| TLS
    
    ConfigManager -->|"uses"| ConfigParserPlugin
    ConfigParserPlugin -->|"registers"| PacksParser
    ConfigParserPlugin -->|"registers"| OptionsParser
    ConfigParserPlugin -->|"registers"| EventsParser
    
    ConfigManager -->|"manages"| Schedule["Schedule"]
    ConfigManager -->|"manages"| Packs["Packs"]
    Packs -->|"contains"| Queries["Scheduled Queries"]
```

Sources: [osquery/config/config.cpp:64-73](). [osquery/config/config.cpp:373-1010](). [osquery/config/packs.cpp:119-368]().

## Logger Plugin System

The Logger plugin system handles forwarding logs from osquery to various destination backends.

```mermaid
graph TD
    subgraph "Logger System"
        LogFunctions["Logging Functions"]
        LoggerPlugin["LoggerPlugin Base Class"]
        BufferedLogSink["BufferedLogSink"]
    end
    
    subgraph "Plugin Implementations"
        Filesystem["FilesystemLoggerPlugin"]
        TLS["TLSLoggerPlugin"]
        Syslog["SyslogLoggerPlugin"]
    end
    
    LogFunctions -->|"logString()"| LoggerPlugin
    LogFunctions -->|"logQueryLogItem()"| LoggerPlugin
    LogFunctions -->|"logStatus()"| BufferedLogSink
    
    BufferedLogSink -->|"forwards to"| LoggerPlugin
    
    LoggerPlugin -->|"registers"| Filesystem
    LoggerPlugin -->|"registers"| TLS
    LoggerPlugin -->|"registers"| Syslog
```

Sources: [osquery/logger/logger.cpp:94-95](). [osquery/logger/logger.cpp:375-476]().

## Database Plugin System

The Database plugin system provides an abstraction layer for persistent storage in osquery.

```mermaid
graph TD
    subgraph "Database System"
        DatabaseInterface["DatabaseInterface Functions"]
        DatabasePlugin["DatabasePlugin Base Class"]
    end
    
    subgraph "Plugin Implementations"
        RocksDB["RocksDBPlugin"]
        Ephemeral["EphemeralPlugin"]
    end
    
    subgraph "Storage Domains"
        Settings["kPersistentSettings"]
        Queries["kQueries"]
        Events["kEvents"]
        Logs["kLogs"]
        Carves["kCarves"]
        Distributed["kDistributedQueries"]
    end
    
    DatabaseInterface -->|"getDatabaseValue()"| DatabasePlugin
    DatabaseInterface -->|"setDatabaseValue()"| DatabasePlugin
    DatabaseInterface -->|"deleteDatabaseValue()"| DatabasePlugin
    DatabaseInterface -->|"scanDatabaseKeys()"| DatabasePlugin
    
    DatabasePlugin -->|"registers"| RocksDB
    DatabasePlugin -->|"registers"| Ephemeral
    
    DatabasePlugin -->|"operates on"| Settings
    DatabasePlugin -->|"operates on"| Queries
    DatabasePlugin -->|"operates on"| Events
    DatabasePlugin -->|"operates on"| Logs
    DatabasePlugin -->|"operates on"| Carves
    DatabasePlugin -->|"operates on"| Distributed
```

Sources: [osquery/database/database.cpp:29-30](). [osquery/database/database.cpp:89-246](). [osquery/database/database.cpp:278-446]().

## Events Framework

The Events Framework implements a publisher/subscriber pattern for handling system events.

```mermaid
graph TD
    subgraph "Events Framework"
        EventFactory["EventFactory"]
        EventPublisher["EventPublisher<SC,EC>"]
        EventSubscriber["EventSubscriber<PubType>"]
    end
    
    subgraph "Publisher Implementations"
        FSEvents["FSEventsEventPublisher"]
        INotify["INotifyEventPublisher"]
    end
    
    subgraph "Subscriber Implementations"
        FileEvents["FileEventsSubscriber"]
        ProcessEvents["ProcessEventsSubscriber"]
    end
    
    EventFactory -->|"registerEventPublisher()"| EventPublisher
    EventFactory -->|"registerEventSubscriber()"| EventSubscriber
    
    EventPublisher -->|"fire()"| EventSubscriber
    EventSubscriber -->|"subscribe()"| EventPublisher
    
    EventPublisher -->|"implements"| FSEvents
    EventPublisher -->|"implements"| INotify
    
    EventSubscriber -->|"implements"| FileEvents
    EventSubscriber -->|"implements"| ProcessEvents
```

Sources: [osquery/events/events.cpp:22-77](). [osquery/events/linux/inotify.cpp:56-57](). [osquery/events/darwin/fsevents.cpp:53-54]().

## Extension Mechanism

The plugin system is tightly integrated with osquery's extension mechanism, allowing plugins to be loaded from external processes.

```mermaid
graph TD
    subgraph "Core Process"
        CoreRegistry["Registry System"]
        ExtensionManager["ExtensionManager"]
    end
    
    subgraph "Extension Process"
        ExtClient["Extension Client"]
        ExtPlugins["Extension Plugins"]
    end
    
    CoreRegistry -->|"hosts"| InternalPlugins["Internal Plugins"]
    CoreRegistry <-->|"routes calls"| ExtensionManager
    ExtensionManager <-->|"Thrift IPC"| ExtClient
    ExtClient -->|"registers"| ExtPlugins
    ExtPlugins -->|"implements"| PluginInterfaces["Plugin Interfaces"]
```

Sources: [osquery/config/config.cpp:930-950](). [osquery/logger/logger.cpp:250-294]().

## Creating Custom Plugins

Developers can create custom plugins by extending the appropriate base classes and implementing required methods. Here's a high-level overview of the steps:

1. **For Config Plugins**:
   - Extend `ConfigPlugin`
   - Implement `genConfig()` to provide configuration data
   - Register using `REGISTER(MyConfigPlugin, "config", "my_config")`

2. **For Logger Plugins**:
   - Extend `LoggerPlugin`
   - Implement `logString()` and other methods
   - Register using `REGISTER(MyLoggerPlugin, "logger", "my_logger")`

3. **For Database Plugins**:
   - Extend `DatabasePlugin`
   - Implement `get()`, `put()`, and other storage methods
   - Register using `REGISTER(MyDatabasePlugin, "database", "my_db")`

4. **For Event Publishers**:
   - Extend `EventPublisher<MySubscriptionContext, MyEventContext>`
   - Implement event generation methods
   - Register using `REGISTER(MyPublisher, "event_publisher", "my_events")`

5. **For Event Subscribers**:
   - Extend `EventSubscriber<PublisherType>`
   - Implement event handling callbacks
   - Register using `REGISTER(MySubscriber, "event_subscriber", "my_subscriber")`

Sources: [osquery/tables/utility/osquery.cpp:35-189](). [osquery/config/tests/config_tests.cpp:107-140]().

## Plugin System Lifecycle

The plugin system follows a specific lifecycle for initialization, activation, and teardown:

1. **Registration**: Plugins are registered with their respective registries, typically during static initialization.

2. **Setup**: The Registry system calls `setUp()` on each plugin when it's first used.

3. **Configuration**: Plugins may receive configuration updates via the `configure()` method.

4. **Activation**: Only one plugin of each type can be active at a time (per registry).

5. **Usage**: The core system calls plugin methods through the registry.

6. **Teardown**: When shutting down, the system calls `tearDown()` on each plugin.

Sources: [osquery/events/linux/inotify.cpp:58-226](). [osquery/events/darwin/fsevents.cpp:58-145]().

## Platform-Specific Plugin Implementations

Many plugins have platform-specific implementations, particularly in the Events framework:

| Platform | Event System | Implementation |
|----------|-------------|----------------|
| macOS | FSEvents | FSEventsEventPublisher |
| Linux | INotify | INotifyEventPublisher |
| Windows | Windows Event Log | WindowsEventLogPublisher |

This allows osquery to access native event systems while maintaining a consistent API.

Sources: [osquery/events/linux/inotify.cpp:56-57](). [osquery/events/darwin/fsevents.cpp:53-54]().

## Conclusion

The plugin architecture is a cornerstone of osquery's extensibility. By providing well-defined interfaces for configuration, logging, storage, and event handling, osquery allows developers to customize and extend functionality without modifying core code. This design facilitates third-party extensions and enables osquery to run across multiple platforms while maintaining consistent behavior.

Sources: [osquery/config/config.cpp:64-73](). [osquery/logger/logger.cpp:94-95](). [osquery/database/database.cpp:29-30](). [osquery/events/events.cpp:22-77]().

---

