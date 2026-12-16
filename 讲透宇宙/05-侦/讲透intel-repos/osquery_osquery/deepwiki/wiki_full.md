# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/Blueprint.md](.github/ISSUE_TEMPLATE/Blueprint.md)
- [.github/ISSUE_TEMPLATE/Bug_Report.md](.github/ISSUE_TEMPLATE/Bug_Report.md)
- [.github/ISSUE_TEMPLATE/Feature_Request.md](.github/ISSUE_TEMPLATE/Feature_Request.md)
- [.github/ISSUE_TEMPLATE/Free_Form.md](.github/ISSUE_TEMPLATE/Free_Form.md)
- [.github/ISSUE_TEMPLATE/New_Release.md](.github/ISSUE_TEMPLATE/New_Release.md)
- [.github/ISSUE_TEMPLATE/Question.md](.github/ISSUE_TEMPLATE/Question.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SUPPORT.md](SUPPORT.md)
- [docs/wiki/index.md](docs/wiki/index.md)
- [tools/deployment/make_windows_package.ps1](tools/deployment/make_windows_package.ps1)

</details>



osquery is a SQL-powered operating system instrumentation, monitoring, and analytics framework available for Linux, macOS, and Windows. It exposes an operating system as a high-performance relational database, allowing you to write SQL queries to explore operating system data. With osquery, SQL tables represent abstract concepts such as running processes, loaded kernel modules, open network connections, browser plugins, hardware events, or file hashes.

This document provides a high-level introduction to osquery, its architecture, and its major components. For more detailed information on specific subsystems, refer to the relevant sections linked throughout this overview.

## High-Level Architecture

**Core Architecture Diagram**

```mermaid
graph TD
    subgraph "User Interfaces"
        osqueryi["osqueryi Shell"]
        osqueryd["osqueryd Daemon"]
    end

    subgraph "Core Systems"
        init["Initialization System"]
        config["Configuration System"]
        registry["Registry System"]
        events["Events System"]
        scheduler["Scheduler System"]
        db["Database System"]
        fs["Filesystem API"]
        logger["Logging System"]
        watchdog["Watchdog System"]
    end

    subgraph "Plugin Architecture"
        tables["Table Plugins"]
        config_plugins["Config Plugins"]
        logger_plugins["Logger Plugins"]
        event_publishers["Event Publishers"]
        event_subscribers["Event Subscribers"]
        db_plugins["Database Plugins"]
    end

    subgraph "Query Processing"
        sql["SQL Interface"]
        virtual_tables["Virtual Tables"]
        sqlite["SQLite Engine"]
    end

    osqueryi --> init
    osqueryd --> init
    init --> registry
    init --> config
    init --> logger
    init --> watchdog
    config --> scheduler
    
    registry --> tables
    registry --> config_plugins
    registry --> logger_plugins
    registry --> event_publishers
    registry --> db_plugins
    
    scheduler --> sql
    events --> event_publishers
    event_publishers --> event_subscribers
    event_subscribers --> tables
    
    sql --> virtual_tables
    virtual_tables --> tables
    virtual_tables --> sqlite
    
    tables --> fs
    tables --> db
    logger --> logger_plugins
    db --> db_plugins
```

The system starts with the user interfaces (`osqueryi` shell and `osqueryd` daemon) which initialize the core systems. The Registry serves as a central hub for all plugins. The SQL interface and Virtual Tables connect to Table Plugins that provide the actual data from the operating system.

Sources: README.md

## Data Flow and Query Execution

**Query Execution Flow Diagram**

```mermaid
sequenceDiagram
    participant User
    participant Shell as "osqueryi/osqueryd"
    participant SQL as "SQL Interface"
    participant VTable as "Virtual Table"
    participant TablePlugin as "Table Plugin"
    participant OS as "Operating System"
    
    User->>Shell: SQL Query
    Shell->>SQL: Parse & Execute Query
    SQL->>VTable: Access Table
    VTable->>TablePlugin: generate() / genRows()
    TablePlugin->>OS: Collect System Data
    OS->>TablePlugin: Return Data
    TablePlugin->>VTable: Return Rows
    VTable->>SQL: Return Results
    SQL->>Shell: Format Results
    Shell->>User: Display Results
    
    Note over Shell,SQL: In Daemon Mode
    Shell->>TablePlugin: Schedule Query
    TablePlugin->>OS: Collect Data at interval
    OS->>TablePlugin: Return Data
    TablePlugin->>Shell: Generate Differential Results
    Shell->>Logger: Log Changes
```

When a user submits a SQL query, it's processed by the SQL interface, which interacts with virtual tables. These tables call the appropriate table plugins to collect data from the operating system. In daemon mode, queries are scheduled to run at regular intervals, and only changes in results are logged.

Sources: README.md

## Plugin and Extension System

**Plugin Architecture and Extension System Diagram**

```mermaid
graph TD
    subgraph "Core Process"
        registry["Registry System"]
        ext_mgr["Extension Manager"]
    end
    
    subgraph "Plugins"
        internal_tables["Internal Table Plugins"]
        config_plugins["Config Plugins"]
        logger_plugins["Logger Plugins"]
        db_plugins["Database Plugins"]
    end
    
    subgraph "Extensions"
        extension1["Extension Process 1"]
        extension2["Extension Process 2"]
        ext_tables1["Custom Table Plugins"]
        ext_tables2["Custom Logger Plugins"]
    end
    
    registry --> internal_tables
    registry --> config_plugins
    registry --> logger_plugins
    registry --> db_plugins
    registry <--> ext_mgr
    
    ext_mgr <-->|"Thrift IPC"| extension1
    ext_mgr <-->|"Thrift IPC"| extension2
    extension1 --> ext_tables1
    extension2 --> ext_tables2
    
    subgraph "Watchdog System"
        watchdog["Watchdog Process"]
        worker["Worker Process"]
    end
    
    watchdog --> worker
    watchdog --> extension1
    watchdog --> extension2
    worker --> registry
```

The Registry manages all plugins including tables, config sources, and loggers. Extensions are separate processes that communicate with the core process via Thrift IPC. The Watchdog system monitors both worker processes and extensions, restarting them if they exceed resource limits or crash.

For more details on the extension system, see [Extensions](#5).

Sources: CONTRIBUTING.md

## Core Component Relationships

**Component Relationships Diagram**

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
        +columnDefinition()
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
    
    class ExtensionManager {
        +registerExtension()
        +deregisterExtension()
        +call(registry, item, request)
    }
    
    Registry --* TablePlugin
    Registry --* ConfigPlugin
    Registry --* LoggerPlugin
    Registry --* EventPublisher
    Registry --* DatabasePlugin
    
    EventPublisher --> EventSubscriber
    EventSubscriber --|> TablePlugin
    ExtensionManager --> Registry
```

The Registry is the central point for managing all plugin types. EventSubscribers often implement TablePlugin to provide event-based tables. The ExtensionManager interfaces with the Registry to add and remove plugins from extensions.

For more detailed information on the Registry system, see [Registry System](#2.2).

Sources: README.md

## User Interfaces

osquery provides two main interfaces for interacting with the system:

### osqueryi Shell

The interactive query console, `osqueryi`, gives you a SQL interface to try out new queries and explore your operating system. It's an invaluable tool for incident response, diagnosing system operations problems, and troubleshooting performance issues.

Example usage:

```bash
osqueryi --line "SELECT version, build, platform FROM os_version;"
```

For more information on using the interactive shell, see [osqueryi Shell](#6.1).

### osqueryd Daemon

The high-performance and low-footprint distributed host monitoring daemon, `osqueryd`, allows you to schedule queries to be executed across your infrastructure. The daemon aggregates query results over time and generates logs indicating state changes, providing insight into the security, performance, configuration, and state of your infrastructure.

Example configuration file:

```json
{
  "schedule": {
    "process_events": {
      "query": "SELECT * FROM process_events;",
      "interval": 10
    }
  }
}
```

For more information on using the daemon, see [osqueryd Daemon](#6.2).

Sources: README.md, docs/wiki/index.md

## Example Queries

Here are some examples that demonstrate the power of osquery:

| Query Purpose | SQL Query |
|---------------|-----------|
| List all users | `SELECT * FROM users;` |
| Find processes with deleted executables | `SELECT * FROM processes WHERE on_disk = 0;` |
| Get processes listening on all interfaces | `SELECT DISTINCT processes.name, listening_ports.port, processes.pid FROM listening_ports JOIN processes USING (pid) WHERE listening_ports.address = '0.0.0.0';` |
| Find macOS LaunchDaemons that auto-start | `SELECT name, program \|\| program_arguments AS executable FROM launchd WHERE (run_at_load = 1 AND keep_alive = 1) AND (program != '' OR program_arguments != '');` |
| Check for ARP anomalies | `SELECT address, mac, COUNT(mac) AS mac_count FROM arp_cache GROUP BY mac HAVING count(mac) > 1;` |

For more example queries and a complete list of available tables, see [SQL and Tables](#3).

Sources: README.md

## Key Features and Capabilities

osquery provides the following key features:

1. **SQL-Powered OS Instrumentation**: Query OS information using standard SQL syntax
2. **Cross-Platform**: Unified interface across Windows, macOS, and Linux
3. **Plugin Architecture**: Extensible through plugins for tables, configuration, logging, etc.
4. **Extension System**: Extend functionality with separate processes
5. **Scheduled Queries**: Monitor system state over time with scheduled queries
6. **Differential Results**: Only log changes to reduce noise
7. **Low Resource Usage**: Designed to be lightweight and efficient
8. **Table Schema**: Comprehensive schema with hundreds of tables
9. **Event-Based Tables**: Capture real-time events like process creation
10. **Thrift API**: Integrate with custom applications using the Thrift API

Sources: README.md, docs/wiki/index.md

## Technical Guiding Principles

The osquery core follows these guiding principles:

1. osquery does not change the state of the system
2. osquery does not create network traffic to third parties
3. osquery binaries have a light memory footprint
4. osquery minimizes system overhead & maximizes performance
5. osquery does not 'shell out' to other binaries for data collection
6. The query schema for osquery seeks uniformity between operating systems

Features that don't align with these principles should be implemented as extensions rather than in the core.

Sources: CONTRIBUTING.md

## Deployment Options

osquery can be deployed in various ways depending on your requirements:

1. **Ad-hoc Exploration**: Use `osqueryi` for interactive queries during incident response or system debugging
2. **Scheduled Monitoring**: Deploy `osqueryd` to continuously monitor systems and log changes
3. **Fleet Management**: Use a fleet manager to manage osquery across your infrastructure
4. **Custom Integration**: Integrate osquery into your custom tools using the Thrift API

The following table lists some of the available fleet managers:

| Project | License |
|---------|---------|
| Fleet | Open Core |
| Kolide | Commercial |
| OSCTRL | Open Source |
| Zentral | Open Source |

For more information on deploying osquery, see [Building and Deploying](#8).

Sources: README.md

## Packaging and Distribution

osquery is distributed in various package formats:

- DEB packages for Debian-based Linux distributions
- RPM packages for Red Hat-based Linux distributions
- MSI packages for Windows
- PKG packages for macOS
- Chocolatey packages for Windows

The project follows a simple numbered versioning scheme `X.Y.Z`, where X is a major version, Y is a minor, and Z is a patch. New minor versions are released approximately every two months.

For information on building from source, see [Build System](#8.1).

Sources: README.md, tools/deployment/make_windows_package.ps1

## Community and Support

osquery is an open-source project with an active community. You can connect with other osquery users and developers through:

- Slack: [Join osquery Slack](https://join.slack.com/t/osquery/shared_invite/zt-1wipcuc04-DBXmo51zYJKBu3_EP3xZPA)
- GitHub Issues: For bug reports and feature requests
- Stack Overflow: For technical questions
- Reddit: For discussions about osquery

The project is governed by a Technical Steering Committee (TSC) responsible for oversight of the osquery project.

Sources: SUPPORT.md, CONTRIBUTING.md

## Further Reading

For more detailed information on specific aspects of osquery, refer to the following pages:

- [Architecture Overview](#1.1): Detailed explanation of osquery's architecture and component relationships
- [Core Systems](#2): In-depth look at the core systems that make up osquery
- [SQL and Tables](#3): Details on the SQL interface and table system
- [Plugin Systems](#4): Overview of the various plugin systems in osquery
- [Extensions](#5): Information on the extension system for extending osquery functionality
- [Command-line Tools](#6): Details on the user-facing interfaces to osquery
- [Filesystem and OS Integration](#7): Information on how osquery interacts with the underlying operating system
- [Building and Deploying](#8): Instructions for building osquery from source and packaging for distribution
- [Development](#9): Tools and practices for developing osquery

Sources: README.md, docs/wiki/index.md

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/Blueprint.md](.github/ISSUE_TEMPLATE/Blueprint.md)
- [.github/ISSUE_TEMPLATE/Bug_Report.md](.github/ISSUE_TEMPLATE/Bug_Report.md)
- [.github/ISSUE_TEMPLATE/Feature_Request.md](.github/ISSUE_TEMPLATE/Feature_Request.md)
- [.github/ISSUE_TEMPLATE/Free_Form.md](.github/ISSUE_TEMPLATE/Free_Form.md)
- [.github/ISSUE_TEMPLATE/New_Release.md](.github/ISSUE_TEMPLATE/New_Release.md)
- [.github/ISSUE_TEMPLATE/Question.md](.github/ISSUE_TEMPLATE/Question.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SUPPORT.md](SUPPORT.md)
- [docs/wiki/index.md](docs/wiki/index.md)
- [osquery/core/init.cpp](osquery/core/init.cpp)
- [osquery/core/sql/column.h](osquery/core/sql/column.h)
- [osquery/core/system.cpp](osquery/core/system.cpp)
- [osquery/core/tables.cpp](osquery/core/tables.cpp)
- [osquery/core/tests/tables_tests.cpp](osquery/core/tests/tables_tests.cpp)
- [osquery/core/tests/watcher_tests.cpp](osquery/core/tests/watcher_tests.cpp)
- [osquery/core/watcher.cpp](osquery/core/watcher.cpp)
- [osquery/core/watcher.h](osquery/core/watcher.h)
- [osquery/extensions/extensions.cpp](osquery/extensions/extensions.cpp)
- [osquery/extensions/interface.cpp](osquery/extensions/interface.cpp)
- [osquery/extensions/interface.h](osquery/extensions/interface.h)
- [osquery/sql/CMakeLists.txt](osquery/sql/CMakeLists.txt)
- [osquery/sql/benchmarks/sql_benchmarks.cpp](osquery/sql/benchmarks/sql_benchmarks.cpp)
- [osquery/sql/sql.cpp](osquery/sql/sql.cpp)
- [osquery/sql/sqlite_encoding.cpp](osquery/sql/sqlite_encoding.cpp)
- [osquery/sql/sqlite_util.cpp](osquery/sql/sqlite_util.cpp)
- [osquery/sql/sqlite_util.h](osquery/sql/sqlite_util.h)
- [osquery/sql/tests/sqlite_util_tests.cpp](osquery/sql/tests/sqlite_util_tests.cpp)
- [osquery/sql/tests/virtual_table.cpp](osquery/sql/tests/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp](osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.h](osquery/sql/virtual_table.h)
- [tools/codegen/gentable.py](tools/codegen/gentable.py)
- [tools/codegen/templates/default.cpp.in](tools/codegen/templates/default.cpp.in)
- [tools/deployment/make_windows_package.ps1](tools/deployment/make_windows_package.ps1)

</details>



This document provides a high-level overview of osquery's architecture, explaining the core components and how they interact to enable operating system instrumentation through SQL. For specific details about individual subsystems, refer to their dedicated wiki pages in the Core Systems ([2](#2)) and Plugin Systems ([4](#4)) sections.

## Purpose and Approach

osquery exposes operating system information as a relational database, allowing users to query system data using standard SQL. The architecture follows a modular design with a plugin-based approach that enables extensibility while maintaining a stable core.

## High-Level Architecture

The architecture of osquery can be broken down into several key components that work together to provide its functionality:

```mermaid
graph TD
    subgraph "User Interfaces"
        osqueryi["osqueryi Shell"]
        osqueryd["osqueryd Daemon"]
    end

    subgraph "Core Systems"
        init["Initialization System"]
        config["Configuration System"]
        registry["Registry System"]
        events["Events System"]
        scheduler["Scheduler System"]
        db["Database System"]
        logger["Logging System"]
        watchdog["Watchdog System"]
    end

    subgraph "Plugin Architecture"
        tables["Table Plugins"]
        config_plugins["Config Plugins"]
        logger_plugins["Logger Plugins"]
        event_publishers["Event Publishers"]
        event_subscribers["Event Subscribers"]
        db_plugins["Database Plugins"]
    end

    subgraph "Query Processing"
        sql["SQL Interface"]
        virtual_tables["Virtual Tables"]
        sqlite["SQLite Engine"]
    end

    osqueryi --> init
    osqueryd --> init
    init --> registry
    init --> config
    init --> logger
    init --> watchdog
    config --> scheduler
    
    registry --> tables
    registry --> config_plugins
    registry --> logger_plugins
    registry --> event_publishers
    registry --> db_plugins
    
    scheduler --> sql
    events --> event_publishers
    event_publishers --> event_subscribers
    event_subscribers --> tables
    
    sql --> virtual_tables
    virtual_tables --> tables
    virtual_tables --> sqlite
    
    tables --> fs["Filesystem API"]
    tables --> db
    logger --> logger_plugins
    db --> db_plugins
```

Sources: [osquery/core/init.cpp](), [osquery/core/watcher.cpp](), [osquery/sql/virtual_table.cpp](), [osquery/sql/sqlite_util.cpp](), [osquery/extensions/extensions.cpp]()

## Core Components

### Initialization System

The initialization system bootstraps the osquery process, setting up the operating environment and loading all necessary components.

```mermaid
sequenceDiagram
    participant Main as main()
    participant Initializer as Initializer
    participant Registry as RegistryFactory
    participant Watcher as Watcher
    participant ExtMgr as ExtensionManager
    participant Config as Config
    participant Logger as Logger

    Main->>Initializer: Initializer(argc, argv)
    Initializer->>Registry: registryAndPluginInit()
    
    alt IsDaemon
        Initializer->>Initializer: initDaemon()
        alt !DisableWatchdog
            Initializer->>Watcher: initWorkerWatcher()
            Watcher->>Watcher: initWatcher()
        end
    else IsShell
        Initializer->>Initializer: initShell()
    end
    
    Initializer->>Initializer: start()
    Initializer->>ExtMgr: startExtensionManager()
    Initializer->>Registry: setActive("config")
    Initializer->>Config: load()
    Initializer->>Registry: setActive("logger")
    Initializer->>Logger: initLogger()
    Initializer->>Registry: setActive("distributed")
    Initializer->>Initializer: attachEvents()
```

Sources: [osquery/core/init.cpp:256-816]()

### Registry System

The Registry is a core component that serves as a plugin management system, enabling the extension of functionality without modifying core code. It maintains a catalog of plugins organized by type.

```mermaid
classDiagram
    class RegistryFactory {
        +add(RegistryPlugin)
        +remove(RegistryPlugin)
        +call(plugin_name, request)
        +route(plugin_name, request)
    }
    
    class Registry {
        +add(Plugin)
        +remove(Plugin)
        +setActive(plugin_name)
        +setUp()
    }
    
    class Plugin {
        +call(request) : Status
        +getName() : string
    }
    
    RegistryFactory --* Registry
    Registry --* Plugin
    
    class TablePlugin
    class ConfigPlugin
    class LoggerPlugin
    class DatabasePlugin
    
    Plugin <|-- TablePlugin
    Plugin <|-- ConfigPlugin
    Plugin <|-- LoggerPlugin
    Plugin <|-- DatabasePlugin
```

Sources: [osquery/core/init.cpp:373-374](), [osquery/sql/virtual_table.cpp:372-382]()

### Watchdog System

The Watchdog system monitors resource usage of worker processes and extensions, restarting them if they exceed defined limits.

```mermaid
graph TD
    subgraph "Watchdog Process"
        watchdog["Watchdog Process"]
        watcher["Watcher"]
        wrunner["WatcherRunner"]
    end
    
    subgraph "Worker Process"
        worker["Worker Process"]
        wwatcher["WatcherWatcher"]
    end
    
    subgraph "Extensions"
        ext1["Extension Process 1"]
        ext2["Extension Process 2"]
    end
    
    watchdog --> watcher
    watcher --> wrunner
    wrunner -->|"monitors"| worker
    wrunner -->|"monitors"| ext1
    wrunner -->|"monitors"| ext2
    worker --> wwatcher
    wwatcher -->|"monitors"| watchdog
```

The Watchdog enforces resource limits (memory, CPU, etc.) and can restart processes that exceed these limits:

```
WatchdogLimitType:
- MEMORY_LIMIT: Maximum memory (in MB) a process can use
- UTILIZATION_LIMIT: Maximum CPU % a process can use
- LATENCY_LIMIT: Time (seconds) a process can exceed CPU limits
- RESPAWN_LIMIT: Number of seconds that must pass before respawning
- RESPAWN_DELAY: Interval for respawning processes
- INTERVAL: How often to check for limit violations
```

Sources: [osquery/core/watcher.cpp:73-93](), [osquery/core/watcher.cpp:548-564](), [osquery/core/watcher.cpp:298-326]()

## Query Processing

### Data Flow and Query Execution

The flow of data during query execution demonstrates how SQL queries are processed through the layers of osquery:

```mermaid
sequenceDiagram
    participant User
    participant Shell as osqueryi/osqueryd
    participant SQL as SQL Interface
    participant VTable as Virtual Table
    participant TablePlugin as Table Plugin
    participant OS as Operating System
    
    User->>Shell: SQL Query
    Shell->>SQL: Parse & Execute Query
    SQL->>VTable: Access Table
    VTable->>TablePlugin: generate() / genRows()
    TablePlugin->>OS: Collect System Data
    OS->>TablePlugin: Return Data
    TablePlugin->>VTable: Return Rows
    VTable->>SQL: Return Results
    SQL->>Shell: Format Results
    Shell->>User: Display Results
    
    Note over Shell,SQL: In Daemon Mode
    Shell->>TablePlugin: Schedule Query
    TablePlugin->>OS: Collect Data at interval
    OS->>TablePlugin: Return Data
    TablePlugin->>Shell: Generate Differential Results
    Shell->>Logger: Log Changes
```

Sources: [osquery/sql/virtual_table.cpp:304-342](), [osquery/sql/sqlite_util.cpp:160-168](), [osquery/core/tables.cpp:131-161]()

### Virtual Tables and SQLite

Virtual tables form the bridge between SQL queries and operating system data:

```mermaid
graph TD
    subgraph "SQLite Layer"
        sqlengine["SQLite Engine"]
        vt["Virtual Table API"]
        callbacks["xBestIndex, xFilter, xColumn, etc."]
    end
    
    subgraph "osquery Layer"
        vtplugin["VirtualTablePlugin"]
        tableplugin["TablePlugin"]
        queryctx["QueryContext"]
        constraints["Constraints"]
    end
    
    subgraph "Data Source Layer"
        os["OS APIs"]
        files["Files"]
        procs["Processes"]
        net["Network"]
    end
    
    sqlengine --> vt
    vt --> callbacks
    callbacks --> vtplugin
    vtplugin --> tableplugin
    tableplugin --> queryctx
    queryctx --> constraints
    tableplugin --> os
    os --> files
    os --> procs
    os --> net
```

Virtual tables implement several key callbacks:
- `xCreate`: Called when a table is created (schema definition)
- `xOpen`: Opens a cursor for a new query
- `xBestIndex`: Plan the query with constraints
- `xFilter`: Initialize the query with constraints
- `xNext`: Advance to next row
- `xColumn`: Return column data for current row
- `xEof`: Check if the end of results is reached
- `xClose`: Close the cursor
- `xDestroy`: Destroy the table instance

Sources: [osquery/sql/virtual_table.cpp:304-323](), [osquery/sql/virtual_table.cpp:687-725](), [osquery/sql/virtual_table.cpp:304-342]()

## Plugin and Extension System

osquery's extensibility comes from its plugin architecture and extension system:

```mermaid
graph TD
    subgraph "Core Process"
        registry["Registry System"]
        ext_mgr["Extension Manager"]
    end
    
    subgraph "Plugins"
        internal_tables["Internal Table Plugins"]
        config_plugins["Config Plugins"]
        logger_plugins["Logger Plugins"]
        db_plugins["Database Plugins"]
    end
    
    subgraph "Extensions"
        extension1["Extension Process 1"]
        extension2["Extension Process 2"]
        ext_tables1["Custom Table Plugins"]
        ext_tables2["Custom Logger Plugins"]
    end
    
    registry --> internal_tables
    registry --> config_plugins
    registry --> logger_plugins
    registry --> db_plugins
    registry <--> ext_mgr
    
    ext_mgr <-->|"Thrift IPC"| extension1
    ext_mgr <-->|"Thrift IPC"| extension2
    extension1 --> ext_tables1
    extension2 --> ext_tables2
```

Extensions allow osquery to be extended with external code. Extensions are separate processes that communicate with the core process using Thrift IPC.

Sources: [osquery/extensions/extensions.cpp:158-196](), [osquery/extensions/interface.cpp:109-153](), [osquery/extensions/interface.cpp:228-321]()

## User Interfaces

osquery provides two main interfaces:

1. **osqueryi**: An interactive shell for running queries.
2. **osqueryd**: A daemon process that runs scheduled queries and monitors for changes.

```mermaid
graph TD
    subgraph "osqueryi"
        shell["Interactive Shell"]
        adhoc["Ad-hoc Querying"]
        exploration["Data Exploration"]
    end
    
    subgraph "osqueryd"
        daemon["Daemon Process"]
        scheduler["Scheduler"]
        monitoring["Monitoring"]
        logging["Logging"]
    end
    
    shell --> adhoc
    shell --> exploration
    daemon --> scheduler
    scheduler --> monitoring
    monitoring --> logging
```

Both interfaces use the same core components but are configured differently. The shell is optimized for interactive use, while the daemon is designed for background operation with minimal footprint.

Sources: [osquery/core/init.cpp:260-279](), [osquery/core/init.cpp:544-565]()

## Thread Model and Component Relationships

osquery employs several threads to handle different aspects of its operation:

```mermaid
graph TD
    subgraph "Main Thread"
        main["Main Thread"]
    end
    
    subgraph "Dispatcher Threads"
        scheduler_thread["Scheduler Thread"]
        extension_thread["Extension Manager Thread"]
        worker_thread["Worker Thread"]
        watcher_thread["Watcher Thread"]
        logger_thread["Logger Thread"]
        event_thread["Event Thread"]
    end
    
    main --> scheduler_thread
    main --> extension_thread
    main --> worker_thread
    main --> watcher_thread
    main --> logger_thread
    main --> event_thread
    
    watcher_thread -->|"monitors"| worker_thread
    watcher_thread -->|"monitors"| extension_thread
    scheduler_thread --> worker_thread
    event_thread --> worker_thread
    worker_thread --> logger_thread
```

The Dispatcher system manages these threads, providing a way to create and manage services that run in separate threads. This approach allows osquery to handle multiple tasks concurrently while maintaining separation of concerns.

Sources: [osquery/core/watcher.cpp:219-246](), [osquery/core/init.cpp:855-891]()

## Configuration and State Management

osquery relies on several configuration mechanisms to control its behavior:

```mermaid
graph LR
    subgraph "Configuration Sources"
        flags["Command-line Flags"]
        config_files["Configuration Files"]
        remote_config["Remote Configuration"]
    end
    
    subgraph "State Storage"
        db["RocksDB/SQLite"]
        in_memory["In-memory State"]
    end
    
    flags --> config["Config System"]
    config_files --> config
    remote_config --> config
    
    config --> in_memory
    in_memory --> db
```

The configuration system loads settings from command-line flags, configuration files, and possibly remote sources, consolidating them into a unified configuration that guides osquery's behavior.

Sources: [osquery/core/init.cpp:346-362](), [osquery/core/init.cpp:756-764]()

## Summary

osquery's architecture combines the power of SQL with operating system instrumentation through a modular plugin-based design. The core components work together to provide a flexible and extensible platform for querying and monitoring operating system state. The Registry system enables plugin management, while the Virtual Table system bridges SQL queries with operating system data. Extensions allow adding functionality without modifying core code, and the Watchdog ensures stability by monitoring resource usage.

Sources: [README.md:26-36](), [osquery/core/init.cpp](), [osquery/core/watcher.cpp](), [osquery/sql/virtual_table.cpp](), [osquery/extensions/extensions.cpp]()

---

# Page: Core Systems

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

# Page: Initialization System

# Initialization System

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



The osquery Initialization System is responsible for bootstrapping and setting up all components of osquery at startup. This system handles command-line flag parsing, registry and plugin initialization, process management, and the orderly setup of subsystems like the database, logger, and extensions. Understanding this system is crucial for developers working with osquery, as it controls how the application starts, operates, and shuts down.

## Overview of the Initialization Process

The initialization process begins when osquery starts and continues until all subsystems are ready to handle queries. The process differs slightly between the interactive shell (osqueryi) and daemon (osqueryd) modes, but follows the same core principles.

```mermaid
flowchart TD
    subgraph "Entry Point"
        main["main()"]
    end

    subgraph "Initialization Phase"
        init["Initializer constructor"]
        parse["Parse flags"]
        reg["Register plugins"]
        shell["initShell() - osqueryi"]
        daemon["initDaemon() - osqueryd"]
        watcher["initWatcher() - watchdog"]
        worker["initWorker() - worker process"]
    end

    subgraph "Subsystem Initialization"
        db["Database plugin"]
        ext["Extensions manager"]
        config["Config plugin"]
        logger["Logger plugin"]
        events["Event system"]
    end

    subgraph "Runtime Phase"
        wait["waitForShutdown()"]
        shutdown["shutdown()"]
    end

    main --> init
    init --> parse
    parse --> reg
    
    reg --> shell
    reg --> daemon
    
    daemon --> watcher
    watcher -->|creates if needed| worker
    
    worker --> db
    shell --> db
    
    db --> ext
    ext --> config
    config --> logger
    logger --> events
    
    events --> wait
    wait --> shutdown
```

Sources: [osquery/core/init.cpp:257-427](), [osquery/core/init.cpp:474-542](), [osquery/core/init.cpp:676-816]()

## Initialization Entry Points and Tool Types

osquery has several operational modes or "tool types" that determine its behavior:

```mermaid
classDiagram
    class ToolType {
        <<enumeration>>
        SHELL
        DAEMON
        SHELL_DAEMON
        TEST
        EXTENSION
    }
    
    class Initializer {
        -ToolType tool_type_
        -std::string binary_
        -bool isWorker_
        +Initializer(int&, char**&, ToolType, bool)
        +initDaemon()
        +initShell()
        +initWatcher()
        +initWorker()
        +start()
        +shutdown()
    }
    
    ToolType --|> Initializer: determines behavior
```

The initialization flow starts with tool type detection:

1. **Tool type determination**: Based on executable name or command-line flags
2. **Flag parsing**: Command-line flags are parsed using gflags
3. **Registry initialization**: Core plugins are registered
4. **Process model setup**: Different initialization paths for shell vs. daemon

The `Initializer` class in `init.cpp` is responsible for orchestrating the entire initialization process. It detects the tool type, initializes appropriate subsystems, and manages the lifecycle of the osquery process.

Sources: [osquery/core/init.cpp:257-313](), [osquery/core/init.cpp:314-372]()

## Process Model: Watchdog, Worker, and Extensions

osquery implements a complex process model with multiple cooperating processes:

```mermaid
flowchart TD
    subgraph "Daemon Mode"
        osqueryd["osqueryd (main process)"]
        watchdog["Watchdog Process"]
        worker["Worker Process"]
        extensions["Extension Processes"]
    end

    osqueryd -->|starts| watchdog
    watchdog -->|monitors| worker
    watchdog -->|monitors| extensions
    watchdog -->|creates| worker
    watchdog -->|loads| extensions
    
    subgraph "Shell Mode"
        osqueryi["osqueryi (shell process)"]
        shell_extensions["Extensions (optional)"]
    end
    
    osqueryi -->|may load| shell_extensions
```

In daemon mode, osquery implements a watchdog-worker architecture:

1. **Watchdog**: Parent process that monitors resource usage of the worker and extensions
2. **Worker**: Child process that performs actual osquery functions
3. **Extensions**: Additional processes that extend functionality

The watchdog enforces resource limits (CPU, memory) and can restart the worker or extensions if limits are exceeded. This architecture provides stability and prevents resource exhaustion.

Sources: [osquery/core/init.cpp:567-600](), [osquery/core/watcher.cpp:236-266](), [osquery/core/watcher.cpp:651-724]()

## Detailed Initialization Flow

Let's examine the detailed initialization flow, focusing on the daemon mode since it has the most complex setup:

```mermaid
sequenceDiagram
    participant Main as main()
    participant Init as Initializer
    participant Registry as RegistryFactory
    participant Watcher as WatcherRunner
    participant Worker as Worker Process
    participant Extensions as Extensions
    participant Config as Config Plugin
    participant Logger as Logger Plugin
    
    Main->>Init: Create Initializer
    Init->>Init: Parse flags
    Init->>Registry: registryAndPluginInit()
    
    alt Daemon Mode
        Init->>Init: initDaemon()
        Init->>Init: initWatcher()
        Init->>Watcher: start()
        Watcher->>Worker: createWorker()
    else Shell Mode
        Init->>Init: initShell()
    end
    
    Init->>Init: start()
    Init->>Extensions: startExtensionManager()
    Init->>Config: initActivePlugin("config")
    Init->>Registry: setUp()
    Init->>Config: load()
    Init->>Logger: initActivePlugin("logger")
    Init->>Extensions: initLogger()
    
    Init->>Init: attachEvents()
    Init->>Init: waitForShutdown()
```

The initialization process has several key phases:

1. **Tool detection and flag parsing**: Determines operational mode and options
2. **Registry setup**: Registers all core plugins with the registry
3. **Process model setup**: Creates watchdog/worker architecture in daemon mode
4. **System initialization**: Sets up database, extensions, config, logger, and events
5. **Main loop**: Enters waiting state for queries or scheduled tasks

Sources: [osquery/core/init.cpp:676-816](), [osquery/core/init.cpp:474-542](), [osquery/core/watcher.cpp:267-326]()

## Watchdog System

The watchdog system is a critical component of osquery's daemon mode. It monitors the health of the worker process and extensions, enforcing resource limits and restarting components if necessary.

```mermaid
classDiagram
    class Watcher {
        -std::shared_ptr<PlatformProcess> worker_
        -ExtensionMap extensions_
        -PerformanceState state_
        -std::map<std::string, PerformanceState> extension_states_
        +setWorker()
        +getWorker()
        +reset()
        +loadExtensions()
    }
    
    class WatcherRunner {
        -std::shared_ptr<Watcher> watcher_
        +start()
        +watch()
        +isChildSane()
        +createWorker()
        +createExtension()
    }
    
    class WatcherWatcherRunner {
        -std::shared_ptr<PlatformProcess> watcher_
        +start()
    }
    
    Watcher --* WatcherRunner: uses
    WatcherRunner --o WatcherWatcherRunner: monitored by
```

The watchdog uses configurable performance limits for monitoring:

| Limit Type | Description | Default Value | Restrictive Value |
|------------|-------------|---------------|-------------------|
| MEMORY_LIMIT | Maximum memory usage (MB) | 200 | 100 |
| UTILIZATION_LIMIT | CPU usage percentage | 10 | 5 |
| LATENCY_LIMIT | Seconds of sustained high CPU | 12 | 6 |
| INTERVAL | Check interval (seconds) | 3 | 3 |

The `WatcherRunner` runs as a separate thread that continuously monitors the worker process and extension processes. If a process exceeds resource limits, it is terminated and restarted.

Sources: [osquery/core/watcher.cpp:70-94](), [osquery/core/watcher.cpp:236-326](), [osquery/core/watcher.cpp:403-440](), [osquery/core/watcher.cpp:606-649]()

## Extensions Initialization

Extensions are a key part of osquery's modular architecture. They are loaded and initialized during the startup process:

```mermaid
flowchart TD
    init["Initializer::start()"]
    ext_mgr["startExtensionManager()"]
    load_ext["loadExtensions()"]
    watcher["Watcher::loadExtensions()"]
    autoload["Parse extensions.load file"]
    validate["Validate extension binaries"]
    register["Register extension"]
    
    init --> ext_mgr
    ext_mgr --> load_ext
    load_ext --> autoload
    autoload --> validate
    validate --> register
    
    watcher --> load_ext
```

Extensions are loaded from paths specified in the `extensions.autoload` file or via the `--extension` flag. The process includes:

1. Reading the autoload paths file
2. Validating each extension binary for safety
3. Loading extensions via the Extension Manager
4. Registering extension plugins with the Registry

Sources: [osquery/extensions/extensions.cpp:379-472](), [osquery/core/init.cpp:705-717](), [osquery/core/watcher.cpp:227-234]()

## Signal Handling and Shutdown

osquery implements graceful shutdown through signal handling:

```mermaid
flowchart TD
    signal["Signal Handler"]
    request["requestShutdown()"]
    init_shutdown["Initializer::shutdown()"]
    stop_services["Dispatcher::stopServices()"]
    end_events["EventFactory::end()"]
    db_shutdown["shutdownDatabase()"]
    
    signal -->|SIGTERM/SIGINT| request
    request --> init_shutdown
    init_shutdown --> stop_services
    stop_services --> end_events
    end_events --> db_shutdown
```

The initialization system sets up signal handlers for:
- SIGTERM/SIGINT: Graceful shutdown
- SIGUSR1: Resource limit notification

The shutdown process involves:
1. Stopping all dispatcher services
2. Ending event loops
3. Shutting down the database
4. Final cleanup of platform-specific resources

An alarm thread is also created during shutdown to force termination if graceful shutdown takes too long.

Sources: [osquery/core/init.cpp:198-212](), [osquery/core/init.cpp:826-866](), [osquery/core/init.cpp:893-899]()

## Initialization Sequence and Dependencies

The complete initialization flow shows dependencies between components:

```mermaid
flowchart TB
    main["main()"]
    init["Initializer"]
    registry["Registry"]
    watcher["Watcher"]
    worker["Worker"]
    db["Database"]
    ext_mgr["Extension Manager"]
    config["Config"]
    logger["Logger"]
    events["Events"]
    distrib["Distributed"]
    
    main --> init
    init --> registry
    
    init -->|daemon mode| watcher
    watcher --> worker
    
    init --> db
    db --> ext_mgr
    
    ext_mgr --> config
    config --> logger
    logger --> distrib
    logger --> events
    
    subgraph "Component Initialization Order"
        direction TB
        order1["1. Registry System"]
        order2["2. Database System"]
        order3["3. Extension System"]
        order4["4. Config System"]
        order5["5. Logger System"]
        order6["6. Distributed System"]
        order7["7. Events System"]
        
        order1 --> order2
        order2 --> order3
        order3 --> order4
        order4 --> order5
        order5 --> order6
        order5 --> order7
    end
```

This initialization sequence ensures that dependencies are properly satisfied:
1. Registry must be initialized first as it manages all plugins
2. Database is needed for persistent storage
3. Extensions must be initialized before configuration
4. Config is needed before logger to determine logger plugin
5. Events are initialized last as they depend on the logger

Sources: [osquery/core/init.cpp:676-816]()

## Best Practices and Common Pitfalls

When working with osquery's initialization system, keep in mind:

1. **Extension Initialization**: Extensions should be registered early in their initialization process using `startExtension()`
2. **Flag Dependencies**: Be aware of flag dependencies as they're processed before plugins are initialized
3. **Shutdown Handling**: Always use the `requestShutdown()` method rather than direct exit calls
4. **Resource Limits**: Configure appropriate resource limits for your deployment environment

Common initialization issues include:
- Extensions failing to load due to permissions or compatibility issues
- Registry conflicts when multiple extensions provide the same plugin
- Watchdog terminating processes due to overly restrictive resource limits

Sources: [osquery/core/init.cpp:372-373](), [osquery/core/init.cpp:396-407](), [osquery/extensions/extensions.cpp:498-566]()

---

# Page: Registry System

# Registry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/core/init.cpp](osquery/core/init.cpp)
- [osquery/core/sql/column.h](osquery/core/sql/column.h)
- [osquery/core/system.cpp](osquery/core/system.cpp)
- [osquery/core/tables.cpp](osquery/core/tables.cpp)
- [osquery/core/tests/tables_tests.cpp](osquery/core/tests/tables_tests.cpp)
- [osquery/core/tests/watcher_tests.cpp](osquery/core/tests/watcher_tests.cpp)
- [osquery/core/watcher.cpp](osquery/core/watcher.cpp)
- [osquery/core/watcher.h](osquery/core/watcher.h)
- [osquery/extensions/extensions.cpp](osquery/extensions/extensions.cpp)
- [osquery/extensions/interface.cpp](osquery/extensions/interface.cpp)
- [osquery/extensions/interface.h](osquery/extensions/interface.h)
- [osquery/sql/CMakeLists.txt](osquery/sql/CMakeLists.txt)
- [osquery/sql/benchmarks/sql_benchmarks.cpp](osquery/sql/benchmarks/sql_benchmarks.cpp)
- [osquery/sql/sql.cpp](osquery/sql/sql.cpp)
- [osquery/sql/sqlite_encoding.cpp](osquery/sql/sqlite_encoding.cpp)
- [osquery/sql/sqlite_util.cpp](osquery/sql/sqlite_util.cpp)
- [osquery/sql/sqlite_util.h](osquery/sql/sqlite_util.h)
- [osquery/sql/tests/sqlite_util_tests.cpp](osquery/sql/tests/sqlite_util_tests.cpp)
- [osquery/sql/tests/virtual_table.cpp](osquery/sql/tests/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp](osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.h](osquery/sql/virtual_table.h)
- [tools/codegen/gentable.py](tools/codegen/gentable.py)
- [tools/codegen/templates/default.cpp.in](tools/codegen/templates/default.cpp.in)

</details>



The Registry System is a core architectural component in osquery that provides a plugin management framework, enabling modularity and extensibility. It allows various components to register, retrieve, and manage different types of plugins that implement diverse functionality across the platform.

For information about specific plugin types like tables or loggers, see [Plugin Systems](#4).

## Key Concepts

The Registry System is designed around a few key concepts:

- **Registry**: A container that manages plugins of a specific type (e.g., table, logger, config)
- **Plugin**: A module that implements specific functionality
- **RegistryFactory**: A singleton that manages all registries
- **Extension**: An external process that can register plugins with the core osquery process

Sources: [osquery/core/init.cpp:372-373](), [osquery/registry/registry_factory.h]() (not provided but referenced)

## Registry Architecture

```mermaid
flowchart TD
    subgraph "RegistryFactory"
        RF["RegistryFactory\n(Singleton)"]
        
        subgraph "Registries"
            TR["Table Registry"]
            LR["Logger Registry"]
            CR["Config Registry"]
            DR["Distributed Registry"]
            ER["Events Registry"]
            MR["Monitoring Registry"]
        end
        
        RF --> TR
        RF --> LR
        RF --> CR
        RF --> DR
        RF --> ER
        RF --> MR
    end
    
    subgraph "Plugins"
        TP1["Table Plugin 1"]
        TP2["Table Plugin 2"]
        LP1["Logger Plugin 1"]
        CP1["Config Plugin 1"]
        EP1["Event Plugin 1"]
    end
    
    TP1 --> TR
    TP2 --> TR
    LP1 --> LR
    CP1 --> CR
    EP1 --> ER
    
    subgraph "Extensions"
        EX["Extension Process"]
        ETP["External Table Plugin"]
        ELP["External Logger Plugin"]
    end
    
    EX --> RF
    ETP --> EX
    ELP --> EX
```

Sources: [osquery/core/init.cpp:654-674](), [osquery/extensions/interface.cpp:109-152](), [osquery/sql/virtual_table.cpp:25-26]()

## Registry Initialization

The Registry System is initialized during osquery startup through the `registryAndPluginInit()` function, which is called by the `Initializer` constructor. This sets up all the core registries and internally bundled plugins.

```mermaid
sequenceDiagram
    participant I as Initializer
    participant RF as RegistryFactory
    participant TR as Table Registry
    participant LR as Logger Registry
    participant CR as Config Registry
    
    I->>RF: registryAndPluginInit()
    RF->>TR: CREATE_LAZY_REGISTRY(TablePlugin, "table")
    RF->>LR: CREATE_LAZY_REGISTRY(LoggerPlugin, "logger")
    RF->>CR: CREATE_LAZY_REGISTRY(ConfigPlugin, "config")
    Note over I,CR: More registries are created for different plugin types
    
    I->>RF: initActivePlugin("config", FLAGS_config_plugin)
    RF->>CR: setActive(plugin_name)
    
    I->>RF: initActivePlugin("logger", FLAGS_logger_plugin)
    RF->>LR: setActive(plugin_name)
```

The initialization process:
1. Creates all registry types (table, logger, config, etc.)
2. Registers core plugins with their respective registries
3. Sets active plugins for each registry based on command-line flags or defaults

Sources: [osquery/core/init.cpp:255-386](), [osquery/core/init.cpp:654-674](), [osquery/core/init.cpp:724-725]()

## Plugin Registration

Plugins register themselves with their respective registry during the initialization process. This is usually done through macros like `REGISTER_INTERNAL`, which abstract the registration process.

```cpp
// Example of a plugin registration:
REGISTER_INTERNAL(SQLiteSQLPlugin, "sql", "sql");
```

This registers the `SQLiteSQLPlugin` class with the "sql" registry using the name "sql". The plugin can then be accessed using this name.

Sources: [osquery/sql/sqlite_util.cpp:148]()

## Plugin Types

The Registry System manages several types of plugins, each with its own registry:

| Plugin Type | Registry | Purpose |
|-------------|----------|---------|
| Table | table | Implements virtual tables for SQL queries |
| Logger | logger | Handles logging to various destinations |
| Config | config | Provides configuration from different sources |
| Distributed | distributed | Manages distributed queries |
| Event | events | Handles system events and subscriptions |
| SQLite | sql | Provides SQL query capabilities |

Each plugin type inherits from a base plugin class specific to its type (e.g., `TablePlugin`, `LoggerPlugin`).

Sources: [osquery/sql/virtual_table.cpp:25-26](), [osquery/core/init.cpp:724-796]()

## Active Plugins

Each registry typically has an "active" plugin that is used by default for that plugin type. For example, there's an active logger plugin that is used for logging and an active config plugin that is used for configuration.

The active plugin can be set through command-line flags or programmatically:

```cpp
// Set the active config plugin
RegistryFactory::get().setActive("config", "filesystem");

// Set the active logger plugin
RegistryFactory::get().setActive("logger", "filesystem");
```

Sources: [osquery/core/init.cpp:654-674](), [osquery/extensions/extensions.cpp:553-557]()

## Registry and Extensions

The Registry System is deeply integrated with the Extension System, allowing external processes (extensions) to register plugins with the core osquery process. This enables third-party functionality without modifying the core code.

```mermaid
sequenceDiagram
    participant EP as Extension Process
    participant EM as Extension Manager
    participant RF as RegistryFactory
    
    EP->>EM: registerExtension(info, registry, uuid)
    EM->>RF: addBroadcast(uuid, registry)
    RF-->>EM: Status OK
    EM-->>EP: Assigned UUID
    
    Note over EP,RF: Extension now registers its plugins with core
    
    EP->>RF: route(plugin_request)
    RF->>RF: Find appropriate plugin
    RF-->>EP: plugin_response
```

When an extension registers with osquery:

1. It provides a list of plugins it implements (the "broadcast")
2. The RegistryFactory adds these plugins to the appropriate registries
3. The extension receives a UUID for identification
4. The core can now route requests to plugins in the extension

Sources: [osquery/extensions/interface.cpp:109-152](), [osquery/extensions/extensions.cpp:474-566]()

## Lazy Loading

Some registries support lazy loading of plugins, which means plugins are only loaded when first used. This is implemented using the `CREATE_LAZY_REGISTRY` macro:

```cpp
CREATE_LAZY_REGISTRY(TablePlugin, "table");
```

Lazy loading improves startup performance by delaying the initialization of plugins until they're actually needed.

Sources: [osquery/sql/virtual_table.cpp:25-26]()

## Plugin Routing

The Registry System provides a mechanism for routing calls to plugins, which is particularly important for extensions:

```mermaid
flowchart TD
    C["Client Code"] -->|"call(registry, item, request)"| RF["RegistryFactory"]
    RF -->|"Local Plugin?"| LP["Local Plugin"]
    RF -->|"Extension Plugin?"| EP["Extension Plugin"]
    LP -->|"Response"| C
    EP -->|"Response"| C
```

When a plugin is requested, the Registry System:

1. Checks if the plugin exists locally
2. If not, checks if the plugin is provided by an extension
3. Routes the call to the appropriate plugin
4. Returns the response

Sources: [osquery/extensions/interface.cpp:69-83]()

## Registry API

The core API of the Registry System includes:

```cpp
// Get the singleton instance
RegistryFactory::get()

// Register a plugin
RegistryFactory::get().add<PluginType>(plugin_name, plugin_instance)

// Set the active plugin for a registry
RegistryFactory::get().setActive(registry_name, plugin_name)

// Call a plugin method
RegistryFactory::call(registry_name, plugin_name, request, response)

// Add extension plugins
RegistryFactory::get().addBroadcast(uuid, registry_routes)

// Remove extension plugins
RegistryFactory::get().removeBroadcast(uuid)
```

Sources: [osquery/core/init.cpp:654-674](), [osquery/extensions/interface.cpp:109-152](), [osquery/extensions/interface.cpp:169-173]()

## Common Usage Patterns

### Registering a Plugin

```cpp
// Define a plugin class
class MyTablePlugin : public TablePlugin {
  // Implement required methods
};

// Register the plugin
REGISTER_INTERNAL(MyTablePlugin, "table", "my_table");
```

### Setting an Active Plugin

```cpp
// Set the active logger plugin
initActivePlugin("logger", FLAGS_logger_plugin);
```

### Calling a Plugin

```cpp
// Create a request
PluginRequest request = {{"action", "generate"}};

// Call the plugin
PluginResponse response;
Registry::call("table", "my_table", request, response);
```

Sources: [osquery/core/init.cpp:654-674](), [osquery/sql/virtual_table.cpp:132-161]()

## Implementation Details

The Registry System is implemented using C++ templates and inheritance. Key classes include:

- `RegistryFactory`: The singleton that manages all registries
- `RegistryInterface`: Base class for all registries
- `Plugin`: Base class for all plugins
- Specialized plugin base classes: `TablePlugin`, `LoggerPlugin`, etc.

Sources: [osquery/registry/registry_factory.h]() (not provided but referenced)

## Conclusion

The Registry System is a fundamental component of osquery's architecture, providing the extensibility mechanism that allows the platform to be modular and flexible. It enables both core functionality and third-party extensions to be implemented as plugins, which can be registered, managed, and used through a common interface.

Understanding the Registry System is essential for developing osquery extensions or contributing to the core codebase, as it's the foundation for nearly all of osquery's features.

---

# Page: Watchdog System

# Watchdog System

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



The Watchdog System is a critical component of osquery that monitors and manages resource utilization of worker processes and extensions. It ensures system stability by detecting when processes exceed configured resource limits and taking appropriate action (warning, stopping, or restarting processes). This mechanism prevents runaway processes from degrading system performance or causing crashes.

## Architecture Overview

The Watchdog System consists of several key components working together to monitor process health.

```mermaid
graph TD
    subgraph "Watcher Process"
        watcher["Watcher Class"]
        watcherRunner["WatcherRunner"]
        watcher_state["PerformanceState Tracking"]
    end
    
    subgraph "Worker Process"
        worker["Worker Process"]
        watcherWatcher["WatcherWatcherRunner"]
        worker_state["Process Resources"]
    end
    
    subgraph "Extensions"
        ext1["Extension 1"]
        ext2["Extension 2"]
        ext_state["Extension PerformanceState"]
    end
    
    watcher --> |"spawns"| worker
    watcher --> |"spawns"| ext1
    watcher --> |"spawns"| ext2
    watcherRunner --> |"monitors"| worker
    watcherRunner --> |"monitors"| ext1
    watcherRunner --> |"monitors"| ext2
    watcherRunner --> |"updates"| watcher_state
    watcherRunner --> |"updates"| ext_state
    watcherWatcher --> |"monitors"| watcher
    worker --> |"executes queries"| ext1
    worker --> |"executes queries"| ext2
```

The Watchdog operates with a process separation model:
1. The **Watcher** process monitors and manages the main worker process and extensions
2. The **Worker** process handles actual query execution and core functionality
3. **Extension** processes provide additional functionality via the extensions interface

Sources: [osquery/core/watcher.h:96-227](), [osquery/core/watcher.cpp:236-328]()

## Resource Monitoring System

The watchdog monitors resources through a state machine that tracks usage over time and applies configured limits.

```mermaid
sequenceDiagram
    participant WR as WatcherRunner
    participant W as Watcher
    participant PS as PerformanceState
    participant Worker as Worker/Extension
    
    loop Every Interval (typically 3s)
        WR->>Worker: Check process status
        
        alt Process still alive
            WR->>Worker: Query process metrics
            WR->>PS: Compare with previous state
            
            alt Exceeds memory limit
                WR->>W: Log memory violation
                WR->>Worker: Warn about resource limit hit
                WR->>Worker: Stop process
            else Exceeds CPU limit over time
                WR->>PS: Increment sustained_latency counter
                
                alt sustained_latency > threshold
                    WR->>W: Log CPU violation 
                    WR->>Worker: Warn about resource limit hit
                    WR->>Worker: Stop process
                end
            else Resources normal
                WR->>PS: Reset sustained_latency
                WR->>PS: Update baseline metrics
            end
        else Process exited/error
            WR->>W: Record exit status
            WR->>W: Spawn new process if needed
        end
    end
```

Sources: [osquery/core/watcher.cpp:403-440](), [osquery/core/watcher.cpp:606-649]()

## Resource Limits

The Watchdog System defines several types of resource limits, each with three possible levels:

| Limit Type | Description | Normal | Restrictive | Disabled |
|------------|-------------|--------|-------------|----------|
| MEMORY_LIMIT | Maximum MB worker can privately allocate | 200 MB | 100 MB | 10000 MB |
| UTILIZATION_LIMIT | % of CPU time worker can utilize | 10% | 5% | 100% |
| RESPAWN_LIMIT | Seconds worker should run | 4 | 4 | 1000 |
| RESPAWN_DELAY | Seconds between respawns | 5 | 5 | 1 |
| LATENCY_LIMIT | Seconds of tolerable CPU utilization | 12 | 6 | 1000 |
| INTERVAL | Seconds between performance checks | 3 | 3 | 3 |

The limits are defined in the code as a map:

Sources: [osquery/core/watcher.cpp:74-93](), [osquery/core/watcher.cpp:791-821]()

## Performance State Tracking

The Watchdog maintains performance metrics for both the worker process and extensions through the `PerformanceState` struct:

```mermaid
classDiagram
    class PerformanceState {
        +size_t sustained_latency
        +uint64_t user_time
        +uint64_t system_time
        +uint64_t last_respawn_time
        +uint64_t initial_footprint
    }
    
    class PerformanceChange {
        +size_t sustained_latency
        +uint64_t footprint
        +uint64_t check_interval
        +pid_t parent
        +cpuUtilizationTimeLimit()
    }
    
    PerformanceChange --> PerformanceState: uses data from
```

- `sustained_latency`: Counts consecutive times CPU limits were exceeded
- `user_time`: Last measured user CPU time
- `system_time`: Last measured system CPU time
- `last_respawn_time`: When the process was last restarted
- `initial_footprint`: Initial memory usage, used as baseline

Sources: [osquery/core/watcher.h:60-80](), [osquery/core/watcher.cpp:46-66]()

## Worker Process Management

The Watchdog System's handling of worker processes follows this lifecycle:

```mermaid
stateDiagram-v2
    [*] --> NoWorker: Start osquery
    NoWorker --> WorkerRunning: createWorker()
    WorkerRunning --> ResourceLimitExceeded: Limit detection
    WorkerRunning --> WorkerExited: Process exit/crash
    ResourceLimitExceeded --> StoppingWorker: warn & stopChild()
    StoppingWorker --> NoWorker: Kill after timeout
    WorkerExited --> BackoffDelay: If restarting too quickly
    WorkerExited --> NoWorker: If exit was deliberate
    BackoffDelay --> NoWorker: After delay
    NoWorker --> WorkerRunning: createWorker()
    NoWorker --> [*]: Shutdown requested
```

The worker process is created with these steps:
1. Find the path to the current osquery binary
2. Verify the binary has safe permissions
3. Launch the worker process with appropriate environment variables
4. Begin monitoring its resource usage

Sources: [osquery/core/watcher.cpp:651-724](), [osquery/core/watcher.cpp:442-475]()

## Extension Management

Extensions are managed similarly to the worker process but with some key differences:

1. Extensions are discovered through the autoload paths configuration
2. Each extension is monitored individually in the watcher's monitoring loop
3. Extensions that crash or exceed resource limits are restarted
4. Extensions failing too quickly are not repeatedly restarted

The extension monitoring process:

```mermaid
graph TD
    A["watchExtensions()"] --> B{"hasManagedExtensions()"}
    B -->|"Yes"| C["For each extension"]
    C --> D{"Check extension process status"}
    D -->|"Still alive"| E{"enable_extensions_watchdog = true?"}
    E -->|"Yes"| F{"isChildSane(extension)"}
    F -->|"Not sane"| G["Stop extension process"]
    F -->|"Sane"| C
    E -->|"No"| C
    D -->|"Exited/Error"| H["createExtension()"]
    H --> I["Track restart count"]
    I --> C
    B -->|"No"| J[End]
```

Sources: [osquery/core/watcher.cpp:360-397](), [osquery/core/watcher.cpp:726-775]()

## Watchdog Configuration

The Watchdog System can be configured through several command-line flags:

| Flag | Default | Description |
|------|---------|-------------|
| `--disable_watchdog` | false | Disables the userland watchdog process |
| `--watchdog_level` | 0 | Performance limit level (0=normal, 1=restrictive, -1=off) |
| `--watchdog_memory_limit` | 0 | Override memory limit (MB) |
| `--watchdog_utilization_limit` | 0 | Override CPU utilization limit (%) |
| `--watchdog_latency_limit` | 0 | Override CPU utilization latency limit (seconds) |
| `--watchdog_delay` | 60 | Initial delay before watchdog starts monitoring (seconds) |
| `--enable_extensions_watchdog` | false | Enable monitoring for extensions processes |
| `--watchdog_forced_shutdown_delay` | 4 | Seconds to wait for forced shutdown after graceful request |

Sources: [osquery/core/watcher.cpp:99-145]()

## Watcher-Worker Communication

The worker process runs a `WatcherWatcherRunner` that monitors the watcher process. If the watcher process dies, the worker will exit as well, ensuring that orphaned workers don't continue running indefinitely.

```mermaid
sequenceDiagram
    participant Worker as Worker Process
    participant WWR as WatcherWatcherRunner
    participant Watcher as Watcher Process
    
    Worker->>WWR: Start monitoring thread
    
    loop Every interval
        WWR->>Watcher: Check if process is alive
        
        alt Watcher is dead
            WWR->>Worker: Request shutdown
            Worker->>Worker: Exit
        else Watcher is alive
            WWR->>WWR: Continue monitoring
        end
    end
```

Sources: [osquery/core/watcher.h:332-344](), [osquery/core/watcher.cpp:777-789]()

## Resource Violation Detection

The watchdog uses two main methods to detect resource violations:

1. **Memory limit violation**: Checks if a process's current memory footprint (minus initial baseline) exceeds the configured limit
2. **CPU utilization violation**: Tracks consecutive intervals where a process exceeds CPU limits, only acting when the sustained latency exceeds the configured threshold

```mermaid
graph TD
    A["isChildSane()"] --> B["getProcessRow()"]
    B --> C["getChange()"]
    C --> D{"exceededMemoryLimit()?"}
    D -->|"Yes"| E["Return memory limit error"]
    D -->|"No"| F{"exceededCyclesLimit()?"}
    F -->|"Yes"| G["Return CPU limit error"]
    F -->|"No"| H["Return Status::success()"]
```

Sources: [osquery/core/watcher.cpp:482-564](), [osquery/core/watcher.cpp:606-649]()

## Integration with Extensions System

The Watchdog System closely integrates with the Extensions System to manage extension processes:

1. Extensions are loaded via `Watcher::loadExtensions()`
2. The watchdog monitors extensions through the same resource checking mechanism used for the worker
3. When an extension crashes or is terminated, the watchdog will attempt to restart it
4. Extensions are communicated with via Thrift over UNIX domain sockets

Sources: [osquery/extensions/extensions.cpp:379-472](), [osquery/core/watcher.cpp:227-235]()

## Shutdown Process

When a resource violation is detected, the watchdog follows a two-phase shutdown process:

1. **Graceful shutdown**: First attempts to gracefully terminate the process by sending a shutdown request
2. **Forced shutdown**: If the process doesn't exit within the configured timeout, forcibly kills it

This approach gives processes time to clean up resources before being terminated.

Sources: [osquery/core/watcher.cpp:442-475]()

## Relationship to Other Components

The Watchdog System interacts with several other osquery components:

1. **Initializer**: The watchdog is set up during osquery initialization
2. **Registry**: Allows extensions to register plugins through a monitored interface
3. **Dispatcher**: The watchdog runs as dispatcher services
4. **Extensions**: Monitors and manages extension processes

Sources: [osquery/core/init.cpp:567-600](), [osquery/extensions/interface.cpp:216-306]()

---

# Page: SQL and Tables

# SQL and Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/core/sql/column.h](osquery/core/sql/column.h)
- [osquery/core/tables.cpp](osquery/core/tables.cpp)
- [osquery/core/tests/tables_tests.cpp](osquery/core/tests/tables_tests.cpp)
- [osquery/sql/CMakeLists.txt](osquery/sql/CMakeLists.txt)
- [osquery/sql/benchmarks/sql_benchmarks.cpp](osquery/sql/benchmarks/sql_benchmarks.cpp)
- [osquery/sql/sql.cpp](osquery/sql/sql.cpp)
- [osquery/sql/sqlite_encoding.cpp](osquery/sql/sqlite_encoding.cpp)
- [osquery/sql/sqlite_util.cpp](osquery/sql/sqlite_util.cpp)
- [osquery/sql/sqlite_util.h](osquery/sql/sqlite_util.h)
- [osquery/sql/tests/sqlite_util_tests.cpp](osquery/sql/tests/sqlite_util_tests.cpp)
- [osquery/sql/tests/virtual_table.cpp](osquery/sql/tests/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp](osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.h](osquery/sql/virtual_table.h)
- [osquery/tables/applications/CMakeLists.txt](osquery/tables/applications/CMakeLists.txt)
- [osquery/tables/system/CMakeLists.txt](osquery/tables/system/CMakeLists.txt)
- [osquery/tables/system/darwin/connected_displays.mm](osquery/tables/system/darwin/connected_displays.mm)
- [osquery/tables/system/darwin/secureboot.mm](osquery/tables/system/darwin/secureboot.mm)
- [osquery/tables/system/tests/CMakeLists.txt](osquery/tables/system/tests/CMakeLists.txt)
- [osquery/tables/system/tests/windows/startup_items_tests.cpp](osquery/tables/system/tests/windows/startup_items_tests.cpp)
- [osquery/tables/system/windows/startup_items.cpp](osquery/tables/system/windows/startup_items.cpp)
- [osquery/tables/system/windows/startup_items.h](osquery/tables/system/windows/startup_items.h)
- [osquery/utils/CMakeLists.txt](osquery/utils/CMakeLists.txt)
- [osquery/utils/darwin/system_profiler.h](osquery/utils/darwin/system_profiler.h)
- [osquery/utils/darwin/system_profiler.mm](osquery/utils/darwin/system_profiler.mm)
- [osquery/utils/tests/darwin/system_profiler.mm](osquery/utils/tests/darwin/system_profiler.mm)
- [specs/CMakeLists.txt](specs/CMakeLists.txt)
- [specs/darwin/connected_displays.table](specs/darwin/connected_displays.table)
- [specs/secureboot.table](specs/secureboot.table)
- [specs/startup_items.table](specs/startup_items.table)
- [tests/integration/tables/CMakeLists.txt](tests/integration/tables/CMakeLists.txt)
- [tests/integration/tables/connected_displays.cpp](tests/integration/tables/connected_displays.cpp)
- [tests/integration/tables/wmi_filter_consumer_binding.cpp](tests/integration/tables/wmi_filter_consumer_binding.cpp)
- [tools/codegen/gentable.py](tools/codegen/gentable.py)
- [tools/codegen/templates/default.cpp.in](tools/codegen/templates/default.cpp.in)

</details>



This document explains how osquery's SQL interface works and how the table system retrieves operating system data for SQL queries. It covers the virtual table architecture, table plugins, and the query execution flow within osquery. For information about specific table implementations, see the corresponding wiki pages for those systems like [Filesystem and OS Integration](#7).

## Overview of SQL and Tables in osquery

Osquery's core functionality is the ability to query operating system data using standard SQL. This is achieved through a virtual table architecture that maps SQL operations to C++ code that retrieves system information. When a user runs a query like `SELECT * FROM processes`, osquery translates this into appropriate system calls to gather process information and presents it as a SQL result set.

```mermaid
graph TD
    subgraph "SQL Interface"
        sql_query["SQL Query"]
        sql_engine["SQLite Engine"]
        virtual_tables["Virtual Tables"]
    end
    
    subgraph "Table Plugin System"
        table_registry["Table Registry"]
        table_plugins["Table Plugins"]
        table_implementations["Table Implementations"]
    end
    
    subgraph "Operating System"
        os_apis["OS APIs"]
        system_data["System Data"]
    end
    
    sql_query --> sql_engine
    sql_engine --> virtual_tables
    virtual_tables --> table_registry
    table_registry --> table_plugins
    table_plugins --> table_implementations
    table_implementations --> os_apis
    os_apis --> system_data
```

Sources: 
- [osquery/sql/virtual_table.cpp:5-111](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/core/tables.cpp:21-161](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)

## SQL Interface

Osquery uses SQLite as its SQL engine. When users issue SQL queries, they are processed through a chain of components:

1. The query is received by the osquery SQL interface
2. The query is parsed and processed by SQLite
3. The SQLite engine interacts with virtual tables to execute the query
4. Results are returned in a tabular format

The SQL interface is implemented in `SQLPlugin` and related classes that route SQL queries to the appropriate handlers.

```mermaid
sequenceDiagram
    participant User
    participant SQLPlugin
    participant SQLiteDBManager
    participant SQLite
    participant VirtualTable
    
    User->>SQLPlugin: query("SELECT * FROM processes")
    SQLPlugin->>SQLiteDBManager: get connection
    SQLiteDBManager->>SQLPlugin: return connection
    SQLPlugin->>SQLite: prepare query
    SQLite->>VirtualTable: xBestIndex
    VirtualTable->>SQLite: index info
    SQLite->>VirtualTable: xFilter
    VirtualTable->>TablePlugin: generate(context)
    TablePlugin->>VirtualTable: return rows
    VirtualTable->>SQLite: return data
    SQLite->>SQLPlugin: results
    SQLPlugin->>User: formatted results
```

Sources:
- [osquery/sql/sql.cpp:28-100](https://github.com/osquery/osquery/blob/main/osquery/sql/sql.cpp)
- [osquery/sql/sqlite_util.cpp:159-168](https://github.com/osquery/osquery/blob/main/osquery/sql/sqlite_util.cpp)

## Virtual Table Architecture

Osquery uses SQLite's virtual table mechanism to implement tables that represent operating system data. Virtual tables provide an interface between SQL queries and custom C++ code that retrieves data from the system.

### SQLite Integration

The virtual table mechanism consists of several key components:

1. **SQLiteDBManager**: Manages SQLite database connections and attaches virtual tables.
2. **VirtualTable**: Represents a virtual table in SQLite and maintains metadata about the table.
3. **BaseCursor**: Handles the iteration over table data during query execution.

When osquery starts, it initializes SQLite and registers all the table plugins as virtual tables.

```mermaid
graph TD
    subgraph "SQLite Integration"
        sqlite["SQLite Engine"]
        vtab_mod["Virtual Table Module"]
        callbacks["SQL Callbacks"]
    end
    
    subgraph "osquery Virtual Tables"
        vtab["VirtualTable"]
        cursor["BaseCursor"]
        content["VirtualTableContent"]
    end
    
    subgraph "Table Plugin System"
        table_plugin["TablePlugin"]
        table_registry["Registry"]
    end
    
    sqlite --> vtab_mod
    vtab_mod --> callbacks
    callbacks --> vtab
    vtab --> content
    vtab --> cursor
    content --> table_plugin
    table_plugin --> table_registry
```

Sources:
- [osquery/sql/virtual_table.cpp:296-372](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/sql/sqlite_util.cpp:297-437](https://github.com/osquery/osquery/blob/main/osquery/sql/sqlite_util.cpp)

### Virtual Table Callbacks

SQLite interacts with virtual tables through a set of callbacks defined in the virtual table module. These callbacks handle operations like creating tables, filtering data, navigating results, and cleaning up resources.

The key callbacks implemented by osquery include:

- **xCreate/xConnect**: Creates a new instance of a virtual table
- **xBestIndex**: Helps SQLite optimize query execution
- **xFilter**: Begins a scan of the table with constraints
- **xNext**: Advances to the next row
- **xEof**: Checks if all rows have been processed
- **xColumn**: Retrieves column data
- **xRowid**: Gets the unique row ID
- **xClose**: Closes a cursor
- **xDestroy**: Destroys a virtual table instance

These callbacks form the bridge between SQL queries and osquery's table implementations.

Sources:
- [osquery/sql/virtual_table.cpp:304-382](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp:553-686](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp:715-858](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)

## Table Plugins

Table plugins are the implementations of virtual tables in osquery. Each table plugin defines a schema and implements the data retrieval logic needed to populate the table.

### Table Definition

A table plugin defines its schema through the `columns()` method, which returns the columns, their types, and options. The schema definition includes:

- Column names
- Column types (INTEGER, TEXT, BIGINT, etc.)
- Column options (INDEX, REQUIRED, ADDITIONAL, etc.)

```cpp
// Example table definition (simplified)
TableColumns MyTablePlugin::columns() const {
  return {
    std::make_tuple("id", INTEGER_TYPE, ColumnOptions::INDEX),
    std::make_tuple("name", TEXT_TYPE, ColumnOptions::DEFAULT),
    std::make_tuple("path", TEXT_TYPE, ColumnOptions::DEFAULT),
  };
}
```

Tables can also specify attributes like `EVENT_BASED`, `USER_BASED`, or `CACHEABLE` to control their behavior.

Sources:
- [osquery/core/tables.cpp:42-75](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)
- [osquery/core/tables.cpp:251-327](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)

### Table Registration

Table plugins register themselves with the osquery registry system, which makes them available to the SQL engine. Registration can happen in two ways:

1. **Runtime Registration**: Table plugins explicitly register themselves at runtime using the `REGISTER` macro.
2. **Specification-based Generation**: Many tables are defined using table specifications (.table files) and generated code.

```mermaid
graph TD
    subgraph "Table Registration"
        table_plugin["TablePlugin Implementation"]
        register["REGISTER Macro"]
        registry["Registry"]
        sql_engine["SQL Engine"]
    end
    
    subgraph "Table Specification System"
        table_spec[".table Specification"]
        code_gen["Code Generator"]
        generated_plugin["Generated TablePlugin"]
    end
    
    table_plugin -->|"registers"| register
    register -->|"adds to"| registry
    sql_engine -->|"queries"| registry
    
    table_spec -->|"input to"| code_gen
    code_gen -->|"generates"| generated_plugin
    generated_plugin -->|"registers"| register
```

Sources:
- [tools/codegen/gentable.py:10-87](https://github.com/osquery/osquery/blob/main/tools/codegen/gentable.py)
- [tools/codegen/templates/default.cpp.in:10-142](https://github.com/osquery/osquery/blob/main/tools/codegen/templates/default.cpp.in)

## Query Execution Flow

When a SQL query is executed, it flows through several stages:

### 1. Query Planning

The query is first parsed by SQLite, which creates an execution plan. For virtual tables, this involves calling the `xBestIndex` callback to determine the most efficient way to scan the table.

During planning, osquery:
- Identifies tables referenced in the query
- Analyzes constraints (WHERE clauses)
- Determines which columns are needed
- Plans the query execution strategy

The `QueryPlanner` class helps analyze and optimize queries.

Sources:
- [osquery/sql/sqlite_util.cpp:545-620](https://github.com/osquery/osquery/blob/main/osquery/sql/sqlite_util.cpp)
- [osquery/sql/virtual_table.cpp:715-858](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)

### 2. Data Generation

Once the plan is created, SQLite begins executing the query by scanning tables. For each virtual table, this involves:

1. Calling `xFilter` with the constraints from the query
2. The virtual table implementation converts these constraints to a `QueryContext`
3. The table plugin's `generate()` method is called with this context
4. The plugin retrieves data from the operating system and returns rows
5. For event-based tables, a generator function is used instead of returning all rows at once

```mermaid
sequenceDiagram
    participant SQLite
    participant VTable as VirtualTable
    participant TableImpl as TablePlugin
    participant OS as Operating System
    
    SQLite->>VTable: xFilter(constraints)
    VTable->>VTable: Build QueryContext
    VTable->>TableImpl: generate(context)
    
    alt Normal Table
        TableImpl->>OS: Retrieve system data
        OS->>TableImpl: Return data
        TableImpl->>VTable: Return rows
    else Generator Table
        TableImpl->>VTable: Return generator
        loop For each row
            VTable->>TableImpl: Pull next row
            TableImpl->>OS: Retrieve system data
            OS->>TableImpl: Return data
            TableImpl->>VTable: Yield row
        end
    end
    
    VTable->>SQLite: Return data
```

Sources:
- [osquery/sql/virtual_table.cpp:860-1083](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/core/tables.cpp:115-161](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)

### 3. Result Processing

As rows are generated, they flow back through the SQLite engine:

1. The `xNext` callback advances to the next row
2. The `xColumn` callback retrieves column values for each row
3. SQLite processes the results according to the query (joins, ordering, etc.)
4. The results are returned to the caller

Sources:
- [osquery/sql/virtual_table.cpp:349-359](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp:688-703](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/sql/sqlite_util.cpp:640-697](https://github.com/osquery/osquery/blob/main/osquery/sql/sqlite_util.cpp)

## Table Specifications

Many of osquery's tables are defined using a specification system rather than direct C++ code.

### Table Definition Files

Table specifications are defined in `.table` files, which use a simple declarative syntax to define:

- Table name
- Description
- Columns with types and options
- Platform compatibility

Example table definition file:
```
table_name("processes")
description("All running processes on the host system.")
schema([
    Column("pid", INTEGER_TYPE, "Process ID"),
    Column("name", TEXT_TYPE, "The process path or command line"),
    Column("cmdline", TEXT_TYPE, "Complete argv"),
    // Additional columns...
])
implementation("system/processes@genProcesses")
```

These specification files are organized in the `specs/` directory, grouped by platform or functionality.

Sources:
- [specs/processes.table](https://github.com/osquery/osquery/blob/main/specs/processes.table)
- [tools/codegen/gentable.py:306-400](https://github.com/osquery/osquery/blob/main/tools/codegen/gentable.py)

### Code Generation

The specifications are processed by a code generator (`gentable.py`), which creates C++ table plugin implementations. The generator:

1. Parses the table specification
2. Generates a TablePlugin subclass with the specified schema
3. Implements the necessary virtual methods
4. Registers the table with the osquery registry

This approach makes it easier to maintain and extend osquery's table library without writing repetitive C++ code.

```mermaid
graph TD
    subgraph "Table Generation Process"
        table_specs[".table Files"]
        gentable["gentable.py"]
        templates["C++ Templates"]
        generated_cpp["Generated C++ Files"]
        compilation["Compilation"]
        table_plugins["Table Plugins"]
    end
    
    table_specs -->|"input"| gentable
    templates -->|"templates"| gentable
    gentable -->|"generates"| generated_cpp
    generated_cpp -->|"compiled into"| compilation
    compilation -->|"produces"| table_plugins
    table_plugins -->|"register with"| registry["Registry"]
```

Sources:
- [tools/codegen/gentable.py:283-310](https://github.com/osquery/osquery/blob/main/tools/codegen/gentable.py)
- [tools/codegen/templates/default.cpp.in:21-143](https://github.com/osquery/osquery/blob/main/tools/codegen/templates/default.cpp.in)
- [specs/CMakeLists.txt:8-380](https://github.com/osquery/osquery/blob/main/specs/CMakeLists.txt)

## Query Context and Constraints

The `QueryContext` is a key structure that bridges SQL constraints and table implementations. It contains:

1. Query constraints (WHERE clauses)
2. Column requirements (which columns are used in the query)
3. Cache settings

### Constraints Processing

When a query contains WHERE clauses, these are converted into constraints that tables can use to optimize data retrieval:

1. SQLite passes constraints to the `xBestIndex` callback
2. Osquery converts these to a `ConstraintList` for each column
3. Table implementations use these constraints to filter data at the source
4. Tables with indexes can use constraints to perform more efficient lookups

```mermaid
flowchart TD
    subgraph "SQL Query"
        query["SELECT * FROM processes WHERE pid = 1"]
    end
    
    subgraph "Constraint Processing"
        parser["SQL Parser"]
        xbest["xBestIndex Callback"]
        constraints["Constraint List"]
        context["Query Context"]
    end
    
    subgraph "Table Implementation"
        table_plugin["Table Plugin"]
        generate["generate() Method"]
        filter["Filter Logic"]
        data_retrieval["OS Data Retrieval"]
    end
    
    query --> parser
    parser --> xbest
    xbest --> constraints
    constraints --> context
    context --> generate
    generate --> filter
    filter --> data_retrieval
```

Sources:
- [osquery/core/tables.cpp:383-489](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)
- [osquery/sql/virtual_table.cpp:715-858](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)

## Advanced Features

### Caching

Osquery supports caching table results to improve performance for frequently queried tables:

1. Tables can be marked as `CACHEABLE` in their attributes
2. When a cacheable table is queried, results are stored in osquery's internal database
3. Subsequent queries use the cached results until the cache expires
4. Caching is disabled for queries with complex constraints

Caching behavior is controlled by the `TablePlugin::kCacheInterval` and `TablePlugin::kCacheStep` settings.

Sources:
- [osquery/core/tables.cpp:198-249](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)
- [tools/codegen/templates/default.cpp.in:116-129](https://github.com/osquery/osquery/blob/main/tools/codegen/templates/default.cpp.in)

### Event-based Tables

Osquery supports event-based tables that monitor system events rather than providing point-in-time data:

1. Event-based tables implement a generator function instead of returning all rows at once
2. They are typically backed by an EventSubscriber that collects events over time
3. When queried, they yield events that have occurred since the last query
4. They cannot be cached as they represent a continuous stream of data

```mermaid
graph TD
    subgraph "Event-based Table System"
        event_sub["EventSubscriber"]
        event_pub["EventPublisher"]
        event_table["Event-based Table Plugin"]
        generator["Generator Function"]
    end
    
    subgraph "Query Execution"
        sql_query["SQL Query"]
        sql_engine["SQL Engine"]
        virtual_table["Virtual Table"]
    end
    
    event_pub -->|"publishes events"| event_sub
    event_sub -->|"stores events"| event_sub
    event_table -->|"uses"| generator
    generator -->|"calls"| event_sub
    
    sql_query --> sql_engine
    sql_engine --> virtual_table
    virtual_table -->|"calls"| event_table
```

Sources:
- [osquery/sql/virtual_table.cpp:1035-1049](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [tools/codegen/templates/default.cpp.in:99-113](https://github.com/osquery/osquery/blob/main/tools/codegen/templates/default.cpp.in)

### Column Options and Types

Osquery supports various column options and types to control table behavior:

#### Column Types

| Type | SQLite Affinity | C++ Type | Description |
|------|-----------------|----------|-------------|
| INTEGER_TYPE | INTEGER | int | 32-bit integer |
| BIGINT_TYPE | INTEGER | long long int | 64-bit integer |
| TEXT_TYPE | TEXT | std::string | Text string |
| BLOB_TYPE | BLOB | std::string | Binary data |
| DOUBLE_TYPE | REAL | double | Floating point |

#### Column Options

| Option | Description |
|--------|-------------|
| INDEX | Column is an index (primary key) |
| REQUIRED | Query must include this column in constraints |
| ADDITIONAL | Additional primary key column |
| HIDDEN | Column is not shown in schema |
| OPTIMIZED | Special optimization for constraints |

These options control how tables behave when queried and how constraints are processed.

Sources:
- [tools/codegen/gentable.py:42-98](https://github.com/osquery/osquery/blob/main/tools/codegen/gentable.py)
- [osquery/core/tables.cpp:252-327](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)

## Integration with Extensions

Osquery's table system is designed to be extended through the extension system:

1. External processes can register new tables with osquery
2. These tables follow the same virtual table architecture
3. Queries can join built-in tables with extension tables seamlessly
4. Extension tables can be read-only or read-write

For detailed information on the extension system, see [Extensions](#5).

Sources:
- [osquery/sql/virtual_table.cpp:40-50](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp:553-618](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)

## Common SQL Operations

### Basic Queries

```sql
-- List all running processes
SELECT pid, name, path FROM processes;

-- List users with a specific UID
SELECT * FROM users WHERE uid = 0;

-- Join tables
SELECT p.pid, p.name, u.username 
FROM processes p JOIN users u 
ON p.uid = u.uid;
```

### Using Table-Specific Options

Some tables support special query patterns or options:

```sql
-- Use file table with a path constraint (required)
SELECT * FROM file WHERE path = '/etc/passwd';

-- Use a LIKE constraint
SELECT * FROM processes WHERE name LIKE 'osquery%';
```

The SQL interface supports standard SQLite syntax with some osquery-specific extensions and constraints based on the underlying table implementations.

Sources:
- [osquery/sql/sql.cpp:94-136](https://github.com/osquery/osquery/blob/main/osquery/sql/sql.cpp)
- [osquery/sql/virtual_table.cpp:860-1083](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)

---

# Page: Virtual Tables

# Virtual Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/core/sql/column.h](osquery/core/sql/column.h)
- [osquery/core/tables.cpp](osquery/core/tables.cpp)
- [osquery/core/tests/tables_tests.cpp](osquery/core/tests/tables_tests.cpp)
- [osquery/sql/CMakeLists.txt](osquery/sql/CMakeLists.txt)
- [osquery/sql/benchmarks/sql_benchmarks.cpp](osquery/sql/benchmarks/sql_benchmarks.cpp)
- [osquery/sql/sql.cpp](osquery/sql/sql.cpp)
- [osquery/sql/sqlite_encoding.cpp](osquery/sql/sqlite_encoding.cpp)
- [osquery/sql/sqlite_util.cpp](osquery/sql/sqlite_util.cpp)
- [osquery/sql/sqlite_util.h](osquery/sql/sqlite_util.h)
- [osquery/sql/tests/sqlite_util_tests.cpp](osquery/sql/tests/sqlite_util_tests.cpp)
- [osquery/sql/tests/virtual_table.cpp](osquery/sql/tests/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp](osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.h](osquery/sql/virtual_table.h)
- [osquery/tables/applications/CMakeLists.txt](osquery/tables/applications/CMakeLists.txt)
- [osquery/tables/system/CMakeLists.txt](osquery/tables/system/CMakeLists.txt)
- [osquery/tables/system/darwin/connected_displays.mm](osquery/tables/system/darwin/connected_displays.mm)
- [osquery/tables/system/darwin/secureboot.mm](osquery/tables/system/darwin/secureboot.mm)
- [osquery/tables/system/tests/CMakeLists.txt](osquery/tables/system/tests/CMakeLists.txt)
- [osquery/tables/system/tests/windows/startup_items_tests.cpp](osquery/tables/system/tests/windows/startup_items_tests.cpp)
- [osquery/tables/system/windows/startup_items.cpp](osquery/tables/system/windows/startup_items.cpp)
- [osquery/tables/system/windows/startup_items.h](osquery/tables/system/windows/startup_items.h)
- [osquery/utils/CMakeLists.txt](osquery/utils/CMakeLists.txt)
- [osquery/utils/darwin/system_profiler.h](osquery/utils/darwin/system_profiler.h)
- [osquery/utils/darwin/system_profiler.mm](osquery/utils/darwin/system_profiler.mm)
- [osquery/utils/tests/darwin/system_profiler.mm](osquery/utils/tests/darwin/system_profiler.mm)
- [specs/CMakeLists.txt](specs/CMakeLists.txt)
- [specs/darwin/connected_displays.table](specs/darwin/connected_displays.table)
- [specs/secureboot.table](specs/secureboot.table)
- [specs/startup_items.table](specs/startup_items.table)
- [tests/integration/tables/CMakeLists.txt](tests/integration/tables/CMakeLists.txt)
- [tests/integration/tables/connected_displays.cpp](tests/integration/tables/connected_displays.cpp)
- [tests/integration/tables/wmi_filter_consumer_binding.cpp](tests/integration/tables/wmi_filter_consumer_binding.cpp)
- [tools/codegen/gentable.py](tools/codegen/gentable.py)
- [tools/codegen/templates/default.cpp.in](tools/codegen/templates/default.cpp.in)

</details>



Virtual Tables in osquery are the core mechanism that allows SQL queries to access operating system information. They provide a layer between the SQLite query engine and the underlying OS data sources, enabling users to query system information using SQL syntax. This page details how virtual tables are implemented in osquery, how they connect to the SQLite engine, and how they translate SQL queries into data retrieval operations.

For information about specific table implementations, see [Example Tables](#3.4). For details about how SQL queries are executed, see [SQL Execution](#3.3).

## Core Concepts

Virtual tables in osquery leverage SQLite's virtual table mechanism, which allows tables to be defined whose content is generated at query time rather than stored in the database. In osquery, these virtual tables are backed by C++ plugins that collect data from the operating system when queried.

The key components in the virtual table architecture include:

- **TablePlugin**: The base class for all table implementations that defines schema and data generation methods
- **VirtualTable**: The bridge between SQLite and osquery tables
- **BaseCursor**: Used for iterating through table results
- **SQLite Callbacks**: Functions like xBestIndex and xFilter that SQLite calls during query execution

Sources: [osquery/sql/virtual_table.cpp:23-38](). [osquery/sql/virtual_table.h:20-38]()

## Architecture

The virtual table system connects SQLite's query engine to osquery's table plugins through a set of callback functions that handle table creation, access, and data retrieval.

```mermaid
flowchart TB
    subgraph "User Interface"
        query["SQL Query"]
    end
    
    subgraph "SQLite Engine"
        sqlite["SQLite Processor"]
        vtab["SQLite Virtual Table Interface"]
    end
    
    subgraph "osquery Virtual Table System"
        callbacks["Virtual Table Callbacks
        (xCreate, xOpen, xFilter, etc)"]
        vtable["VirtualTable Structure"]
        cursor["BaseCursor"]
    end
    
    subgraph "Table Implementations"
        plugins["TablePlugin Instances"]
    end
    
    subgraph "Data Sources"
        os_data["Operating System Data"]
    end
    
    query --> sqlite
    sqlite --> vtab
    vtab --> callbacks
    callbacks --> vtable
    vtable --> plugins
    callbacks --> cursor
    cursor --> plugins
    plugins --> os_data
```

Sources: [osquery/sql/virtual_table.cpp:46-1080](), [osquery/sql/virtual_table.h:36-61]()

## Table Plugin Interface

The `TablePlugin` class defines the interface that all table implementations must follow. It provides methods for defining the table schema and retrieving data.

```mermaid
classDiagram
    class TablePlugin {
        -TableColumns columns()
        +TableRows generate(QueryContext& context)
        +void generator(RowYield& yield, QueryContext& context)
        +bool usesGenerator()
        +std::vector<std::string> aliases()
        +ColumnAliasSet columnAliases()
        +TableAttributes attributes()
    }
    
    class ProcessesTable {
        +TableColumns columns()
        +TableRows generate(QueryContext& context)
    }
    
    class FilesTable {
        +TableColumns columns()
        +TableRows generate(QueryContext& context)
    }
    
    TablePlugin <|-- ProcessesTable
    TablePlugin <|-- FilesTable
```

The `columns()` method defines the schema of the table, while `generate()` produces the actual rows of data when the table is queried. Some tables also use the `generator()` method which yields rows one at a time, which is more memory-efficient for large result sets.

Sources: [osquery/core/tables.cpp:26-152](), [osquery/sql/virtual_table.cpp:63-137]()

## SQLite Integration

osquery implements SQLite's virtual table interface through a set of callback functions that handle various aspects of table creation and query execution.

```mermaid
flowchart TD
    subgraph "SQLite Callbacks"
        xCreate["xCreate - Create table"]
        xBestIndex["xBestIndex - Query planning"]
        xOpen["xOpen - Create cursor"]
        xFilter["xFilter - Initialize query"]
        xNext["xNext - Move to next row"]
        xEof["xEof - Check if at end"]
        xColumn["xColumn - Get column value"]
        xRowid["xRowid - Get row ID"]
        xClose["xClose - Close cursor"]
        xDestroy["xDestroy - Drop table"]
    end
    
    xCreate --> xBestIndex
    xBestIndex --> xOpen
    xOpen --> xFilter
    xFilter --> xEof
    xEof -- "Not EOF" --> xColumn
    xColumn --> xNext
    xNext --> xEof
    xEof -- "EOF" --> xClose
    xClose --> xDestroy
```

When a query is executed, SQLite calls these functions in a specific order to create the table, plan the query, access the data, and clean up resources.

Sources: [osquery/sql/virtual_table.cpp:304-1083]()

## Query Execution Flow

The following diagram shows the flow of a query from submission to results:

```mermaid
sequenceDiagram
    participant User
    participant SQLite as "SQLite Engine"
    participant VTable as "Virtual Table System"
    participant Plugin as "Table Plugin"
    participant OS as "Operating System"
    
    User->>SQLite: SQL Query
    SQLite->>VTable: xBestIndex (plan query)
    VTable->>VTable: Evaluate constraints
    VTable-->>SQLite: Query plan
    
    SQLite->>VTable: xOpen (create cursor)
    VTable->>VTable: Initialize cursor
    
    SQLite->>VTable: xFilter (begin scan)
    VTable->>Plugin: generate(QueryContext)
    Plugin->>OS: Retrieve system data
    OS->>Plugin: Return data
    Plugin->>VTable: Return rows
    
    loop For each row
        SQLite->>VTable: xEof (check if more rows)
        VTable-->>SQLite: More rows? true/false
        
        alt More rows
            SQLite->>VTable: xColumn (get column data)
            VTable->>VTable: Extract column value
            VTable-->>SQLite: Column value
            SQLite->>VTable: xNext (advance cursor)
            VTable->>VTable: Increment row counter
        end
    end
    
    SQLite->>VTable: xClose (close cursor)
    SQLite->>User: Query results
```

Sources: [osquery/sql/virtual_table.cpp:304-366](), [osquery/sql/virtual_table.cpp:860-1083]()

## Constraints and Query Planning

One of the most complex parts of the virtual table implementation is query planning, which happens in the `xBestIndex` function. This function evaluates the constraints in a SQL query (the WHERE clauses) and determines how they should be applied to the table scan.

```mermaid
flowchart TB
    sql["SQL Query with WHERE Clauses"]
    xBestIndex["xBestIndex Function"]
    constraints["Constraint Evaluation"]
    plan["Query Plan with Costs"]
    xFilter["xFilter Function"]
    generator["Table Data Generation"]
    
    sql --> xBestIndex
    xBestIndex --> constraints
    constraints --> plan
    plan --> xFilter
    xFilter --> generator
    
    subgraph "Constraint Types"
        idx["Index Constraints (fast)"]
        add["Additional Constraints"]
        req["Required Constraints"]
        opt["Optimized Constraints"]
    end
    
    constraints --> idx
    constraints --> add
    constraints --> req
    constraints --> opt
```

Constraints in osquery tables can have special attributes:

- **INDEX**: Indicates the constraint can be used to speed up table scans
- **REQUIRED**: The constraint must be present for the table to be queried
- **ADDITIONAL**: Similar to INDEX but doesn't create a PRIMARY KEY
- **OPTIMIZED**: Like INDEX but with additional performance optimizations

Sources: [osquery/sql/virtual_table.cpp:714-858](), [osquery/core/tables.cpp:197-247]()

## Table Registration and Initialization

Tables in osquery are registered with the system and initialized when the process starts up.

```mermaid
flowchart TB
    startup["osquery Startup"]
    registry["Registry System"]
    tables["Table Registry"]
    
    startup --> registry
    registry --> tables
    
    subgraph "Table Registration Process"
        reg_call["REGISTER Macro"]
        table_plugin["TablePlugin Implementation"]
        attach["attachVirtualTables Function"]
        sqlite_reg["Register with SQLite"]
    end
    
    tables --> reg_call
    reg_call --> table_plugin
    table_plugin --> attach
    attach --> sqlite_reg
```

Each table in osquery is registered using either the `REGISTER` or `REGISTER_INTERNAL` macro, which adds the table to osquery's plugin registry. When SQLite is initialized, the `attachVirtualTables` function is called to create all of the registered tables in the SQLite database.

Sources: [osquery/sql/virtual_table.cpp:553-686](), [osquery/sql/virtual_table.h:94-96]()

## Table Specification and Code Generation

osquery uses a table specification system to define tables with minimal boilerplate. These specifications are processed by the `gentable.py` script to generate C++ code.

```mermaid
flowchart LR
    spec["Table Specification (.table file)"]
    codegen["gentable.py Code Generator"]
    cpp["Generated C++ Implementation"]
    build["Build System"]
    plugin["Compiled TablePlugin"]
    
    spec --> codegen
    codegen --> cpp
    cpp --> build
    build --> plugin
    
    subgraph "Table Specification Components"
        name["table_name()"]
        desc["description()"]
        schema_def["schema()"]
        attrs["attributes()"]
        impl["implementation()"]
    end
    
    spec --> name
    spec --> desc
    spec --> schema_def
    spec --> attrs
    spec --> impl
```

A typical table specification includes:

1. The table name
2. A description
3. A schema definition (columns with types and options)
4. Optional attributes
5. Implementation details

These specifications are processed during the build to generate the C++ code that implements the table.

Sources: [tools/codegen/gentable.py:158-306](), [tools/codegen/templates/default.cpp.in:21-140]()

## Column Options and Table Attributes

Table columns and tables themselves can have special attributes that affect their behavior.

### Column Options

| Option | Description |
|--------|-------------|
| DEFAULT | Standard column with no special behavior |
| INDEX | Column is indexed for faster lookups |
| REQUIRED | A constraint on this column must be provided in queries |
| ADDITIONAL | Like INDEX but doesn't create a PRIMARY KEY |
| OPTIMIZED | Like INDEX but with performance optimizations |
| HIDDEN | Column is not visible in normal query results |

### Table Attributes

| Attribute | Description |
|-----------|-------------|
| EVENT_BASED | Table produces event data instead of point-in-time data |
| USER_BASED | Table returns data specific to the current user |
| CACHEABLE | Table results can be cached between queries |
| UTILITY | Table is a utility table (registered as internal) |

Sources: [osquery/core/tables.cpp:251-327](), [tools/codegen/gentable.py:73-103]()

## Generator Tables

Generator tables are a special type of table that uses a yield-based approach for producing rows, which is more memory-efficient for large result sets.

```mermaid
sequenceDiagram
    participant SQLite
    participant VTable as "Virtual Table"
    participant Generator as "Generator Table"
    
    SQLite->>VTable: xFilter (begin scan)
    VTable->>Generator: generator(yield, context)
    
    loop For each row
        Generator->>Generator: Generate row
        Generator->>VTable: yield(row)
        VTable->>SQLite: Return row
        SQLite->>VTable: xNext
    end
```

Instead of returning all rows at once in the `generate()` method, generator tables yield rows one at a time through a callback function. This allows tables to produce very large result sets without consuming excessive memory.

Sources: [osquery/sql/virtual_table.cpp:1034-1049](), [tools/codegen/templates/default.cpp.in:99-113]()

## Extension Tables

osquery allows tables to be implemented in extensions, which are separate processes that communicate with osquery through a Thrift API. Extension tables are registered with osquery's core and appear just like built-in tables to users.

```mermaid
flowchart TB
    subgraph "osquery Core"
        registry["Registry System"]
        ext_mgr["Extension Manager"]
        vtables["Virtual Table System"]
    end
    
    subgraph "Extension Process"
        ext_registry["Extension Registry"]
        ext_tables["Extension Tables"]
    end
    
    registry <--> ext_mgr
    ext_mgr <--> ext_registry
    ext_registry --> ext_tables
    vtables <-- "attaches tables" --> registry
```

Extension tables are marked specially to allow them to be read/write capable, which is not the case for built-in tables. This is controlled by the `is_extension` parameter passed to the `columnDefinition` function.

Sources: [osquery/sql/virtual_table.cpp:583-587](), [osquery/core/tables.cpp:313-318]()

## Row Storage and Access

osquery uses special data structures to store and access rows of data from virtual tables.

```mermaid
classDiagram
    class TableRow {
        -map<string, string> data
        +get_column()
        +get_rowid()
    }
    
    class DynamicTableRow {
        -map<string, variant> data
        +get_column()
        +get_rowid()
    }
    
    class BaseCursor {
        +TableRows rows
        +size_t row
        +size_t n
        +bool uses_generator
        +RowGenerator::pull_type* generator
        +TableRowHolder current
    }
    
    TableRow <|-- DynamicTableRow
    BaseCursor o-- TableRow : contains
```

The `BaseCursor` structure is used by the virtual table system to track the current position in a result set during query execution. It can either hold all the rows at once (for regular tables) or use a generator to produce rows on-demand.

Sources: [osquery/sql/virtual_table.h:36-61](), [osquery/sql/virtual_table.cpp:702-703]()

## Summary

Virtual tables are a central component of osquery, providing the bridge between SQL queries and operating system data. They implement SQLite's virtual table interface to enable SQL queries to access system information that isn't stored in a traditional database. Through a combination of table plugins, code generation, and careful query planning, osquery provides a powerful and flexible mechanism for exploring system data through SQL.

Sources: [osquery/sql/virtual_table.cpp:1-1083](), [osquery/sql/virtual_table.h:1-109]()

---

# Page: Table Definition System

# Table Definition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/core/sql/column.h](osquery/core/sql/column.h)
- [osquery/core/tables.cpp](osquery/core/tables.cpp)
- [osquery/core/tests/tables_tests.cpp](osquery/core/tests/tables_tests.cpp)
- [osquery/sql/CMakeLists.txt](osquery/sql/CMakeLists.txt)
- [osquery/sql/benchmarks/sql_benchmarks.cpp](osquery/sql/benchmarks/sql_benchmarks.cpp)
- [osquery/sql/sql.cpp](osquery/sql/sql.cpp)
- [osquery/sql/sqlite_encoding.cpp](osquery/sql/sqlite_encoding.cpp)
- [osquery/sql/sqlite_util.cpp](osquery/sql/sqlite_util.cpp)
- [osquery/sql/sqlite_util.h](osquery/sql/sqlite_util.h)
- [osquery/sql/tests/sqlite_util_tests.cpp](osquery/sql/tests/sqlite_util_tests.cpp)
- [osquery/sql/tests/virtual_table.cpp](osquery/sql/tests/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp](osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.h](osquery/sql/virtual_table.h)
- [osquery/tables/applications/CMakeLists.txt](osquery/tables/applications/CMakeLists.txt)
- [osquery/tables/system/CMakeLists.txt](osquery/tables/system/CMakeLists.txt)
- [osquery/tables/system/darwin/connected_displays.mm](osquery/tables/system/darwin/connected_displays.mm)
- [osquery/tables/system/darwin/secureboot.mm](osquery/tables/system/darwin/secureboot.mm)
- [osquery/tables/system/tests/CMakeLists.txt](osquery/tables/system/tests/CMakeLists.txt)
- [osquery/tables/system/tests/windows/startup_items_tests.cpp](osquery/tables/system/tests/windows/startup_items_tests.cpp)
- [osquery/tables/system/windows/startup_items.cpp](osquery/tables/system/windows/startup_items.cpp)
- [osquery/tables/system/windows/startup_items.h](osquery/tables/system/windows/startup_items.h)
- [osquery/utils/CMakeLists.txt](osquery/utils/CMakeLists.txt)
- [osquery/utils/darwin/system_profiler.h](osquery/utils/darwin/system_profiler.h)
- [osquery/utils/darwin/system_profiler.mm](osquery/utils/darwin/system_profiler.mm)
- [osquery/utils/tests/darwin/system_profiler.mm](osquery/utils/tests/darwin/system_profiler.mm)
- [specs/CMakeLists.txt](specs/CMakeLists.txt)
- [specs/darwin/connected_displays.table](specs/darwin/connected_displays.table)
- [specs/secureboot.table](specs/secureboot.table)
- [specs/startup_items.table](specs/startup_items.table)
- [tests/integration/tables/CMakeLists.txt](tests/integration/tables/CMakeLists.txt)
- [tests/integration/tables/connected_displays.cpp](tests/integration/tables/connected_displays.cpp)
- [tests/integration/tables/wmi_filter_consumer_binding.cpp](tests/integration/tables/wmi_filter_consumer_binding.cpp)
- [tools/codegen/gentable.py](tools/codegen/gentable.py)
- [tools/codegen/templates/default.cpp.in](tools/codegen/templates/default.cpp.in)

</details>



The Table Definition System is a critical infrastructure component of osquery that enables developers to define, implement, and register tables representing system information. It provides the framework that translates between operating system data and SQL-queryable virtual tables, serving as the foundation for osquery's ability to query system information using standard SQL syntax.

For information about executing SQL queries against these tables, see [SQL Execution](#3.3). For information about the virtual table implementation that uses these table definitions, see [Virtual Tables](#3.1).

## Table Definition Architecture

The Table Definition System follows a multi-stage pipeline, starting with table specifications written in a domain-specific language, processing these through a code generator, and ultimately registering virtual tables with osquery's SQLite interface.

```mermaid
graph TD
    TableSpecs[".table files"] --> CodeGen["gentable.py"]
    CodeGen --> GeneratedCpp["Generated C++ TablePlugin"]
    GeneratedCpp --> Registry["Registry System"]
    Registry --> VirtualTable["SQLite Virtual Tables"]
    VirtualTable --> SQLQuery["SQL Query Interface"]
```

**Diagram: Table Definition Architecture**

Sources: [tools/codegen/gentable.py:156-167](), [osquery/sql/virtual_table.cpp:553-686](), [osquery/core/tables.cpp:140-161]()

## Table Specifications

Table specifications are defined in `.table` files within the `specs/` directory. These declarative files describe the table's schema, implementation details, and behavior attributes. The specification language provides a structured way to define tables without writing boilerplate C++ code.

### Basic Table Specification Format

```
table_name("example_table")
description("Description of what the table provides.")
schema([
    Column("column_name", COLUMN_TYPE, "Column description", options=["option1", "option2"]),
    ...
])
implementation("path/to/implementation@function_name")
```

A table definition consists of several key elements:

1. **Table Name**: Unique identifier for the table in SQL queries
2. **Description**: Documentation for the table's purpose
3. **Schema**: Column definitions including name, type, description, and options
4. **Implementation**: Path to the C++ implementation file and function

Sources: [tools/codegen/gentable.py:344-368](), [specs/secureboot.table:1-6](), [specs/darwin/connected_displays.table:1-13]()

### Column Types

Column types map to SQLite data types and define how data should be interpreted:

| osquery Type | SQLite Type | C++ Type | Description |
|--------------|-------------|----------|-------------|
| TEXT | TEXT | std::string | Text strings |
| INTEGER | INTEGER | int | 32-bit integers |
| BIGINT | INTEGER64 | long long int | 64-bit integers |
| UNSIGNED_BIGINT | INTEGER64 | unsigned long long int | Unsigned 64-bit integers |
| DOUBLE | REAL | double | Floating point numbers |
| BLOB | BLOB | std::string | Binary data |

Sources: [tools/codegen/gentable.py:42-59]()

### Column Options

Column options define special behaviors for columns:

| Option | Constant | Description |
|--------|----------|-------------|
| index | ColumnOptions::INDEX | Makes the column indexable for efficient queries |
| required | ColumnOptions::REQUIRED | Query must include this column in WHERE clauses |
| additional | ColumnOptions::ADDITIONAL | Additional column data (not in the primary key) |
| hidden | ColumnOptions::HIDDEN | Column exists but is not shown in basic schema |
| optimized | ColumnOptions::OPTIMIZED | Optimized constraint handling |

Sources: [tools/codegen/gentable.py:69-77](), [osquery/core/sql/column.h:19-67]()

### Table Attributes

Table attributes affect table behavior, access, and performance:

| Attribute | Description |
|-----------|-------------|
| event_subscriber | Table represents event data, using a generator approach |
| utility | Core utility table, registered as internal |
| user_data | Table contains user-specific data requiring additional filtering |
| cacheable | Results can be cached for performance optimization |

Sources: [tools/codegen/gentable.py:98-104](), [osquery/core/tables.cpp:214-232]()

## Code Generation

The code generation system processes table specifications and produces C++ implementations automatically.

```mermaid
graph TD
    TableSpec[".table file"] --> Parser["gentable.py TableState"]
    Parser --> Schema["schema([]) parsing"]
    Parser --> Attrs["attributes() parsing"]
    Schema --> Template["default.cpp.in template"]
    Attrs --> Template
    Template --> GeneratedCpp["Generated TablePlugin class"]
    GeneratedCpp --> Registry["REGISTER macro"]
```

**Diagram: Code Generation Flow**

Sources: [tools/codegen/gentable.py:262-305](), [tools/codegen/templates/default.cpp.in:22-139]()

The code generator:
1. Parses the table specification
2. Constructs a TableState object with the schema and attributes
3. Applies the appropriate template (usually `default.cpp.in`)
4. Generates a C++ file with a TablePlugin subclass
5. Includes registration code to add the table to osquery's registry

The generated table implementation contains:
- Column definitions matching the schema
- Table attributes affecting behavior
- Implementation of the `generate()` or `generator()` method
- Registration with the plugin registry

Sources: [tools/codegen/gentable.py:283-304](), [tools/codegen/templates/default.cpp.in:39-139]()

## TablePlugin System

The `TablePlugin` class is the foundation for implementing tables in osquery, connecting the table definition to the actual data retrieval logic.

### TablePlugin Interface

Key methods in the TablePlugin interface:

| Method | Purpose |
|--------|---------|
| columns() | Returns column definitions (name, type, options) |
| generate() | Returns rows of data based on query context |
| generator() | Yields rows of data (for event-based tables) |
| attributes() | Returns table attribute flags |
| setCache() / getCache() | Cache management for optimized queries |

Sources: [osquery/core/tables.cpp:40-161](), [osquery/sql/virtual_table.cpp:215-255]()

### Query Context and Constraints

The QueryContext provides tables with information about the query being executed:

```mermaid
graph TD
    QueryContext["QueryContext"] --> Constraints["constraints map"]
    Constraints --> ColumnConstraints["column1: ConstraintList"]
    ColumnConstraints --> Ops["op: EQUALS, LIKE, etc."]
    ColumnConstraints --> Exprs["expr: value string"]
    QueryContext --> ColsUsed["colsUsed set"]
    QueryContext --> ColsBitset["colsUsedBitset"]
```

**Diagram: Query Context Structure**

Sources: [osquery/core/tables.cpp:60-85](), [osquery/core/tables.cpp:383-418]()

Query constraints allow tables to:
1. Filter data more efficiently before retrieval
2. Optimize access to OS APIs by retrieving only needed information
3. Match expressions against column values
4. Understand which columns are used in the SELECT clause

Sources: [osquery/core/tables.cpp:383-472](), [osquery/sql/virtual_table.cpp:705-747]()

## SQLite Integration

When osquery initializes, it registers virtual tables with SQLite based on table definitions:

```mermaid
graph TD
    SQLRegistry["SQL Registry"] --> AttachTable["attachTableInternal()"]
    AttachTable --> RegisterModule["sqlite_module_map"]
    RegisterModule --> CreateVTable["xCreate callback"]
    CreateVTable --> ColumnDef["columnDefinition()"]
    ColumnDef --> SqliteDecl["sqlite3_declare_vtab()"]
    SqliteDecl --> RegisterCallbacks["Register xFilter, xBestIndex, etc."]
```

**Diagram: SQLite Table Registration**

Sources: [osquery/sql/virtual_table.cpp:553-686](), [osquery/sql/virtual_table.cpp:1084-1107]()

Key steps in the process:
1. Tables register with osquery's registry system
2. During initialization, tables are attached to SQLite
3. Column definitions are converted to SQLite table schemas
4. SQLite callbacks are registered for table operations
5. Tables become available for querying

The `virtual_table.cpp` file implements SQLite's virtual table interface, providing callbacks like:
- xCreate - Creates a new virtual table instance
- xBestIndex - Plans query execution and evaluates constraints
- xFilter - Retrieves data from TablePlugin instances
- xColumn - Extracts individual column values
- xNext - Moves to the next row of results

Sources: [osquery/sql/virtual_table.cpp:304-1082]()

## Query Execution Flow

When a query is executed against a table, the following flow occurs:

```mermaid
sequenceDiagram
    participant User as "SQL Client"
    participant SQLite as "SQLite Engine"
    participant VTable as "VirtualTable"
    participant Plugin as "TablePlugin"
    participant OS as "OS API"
    
    User->>SQLite: "SELECT * FROM table WHERE col = 'value'"
    SQLite->>VTable: xBestIndex (analyze constraints)
    VTable->>VTable: Evaluate constraint options
    VTable-->>SQLite: Return query plan
    SQLite->>VTable: xFilter (execute query)
    VTable->>Plugin: generate(QueryContext)
    Plugin->>OS: Retrieve OS data
    OS->>Plugin: Return raw data
    Plugin->>VTable: Return formatted rows
    VTable-->>SQLite: Return result rows
    SQLite-->>User: Return formatted results
```

**Diagram: Query Execution Flow**

Sources: [osquery/sql/virtual_table.cpp:860-1082](), [osquery/sql/virtual_table.cpp:304-347](), [osquery/core/tables.cpp:115-161]()

## Creating a New Table

To create a new table in osquery:

1. Create a `.table` specification file in the appropriate `specs/` directory
2. Define the table schema with appropriate column types and options
3. Implement the table function to generate data
4. Let the code generator create the TablePlugin subclass
5. Build osquery to register the new table

### Example Table Specification

```
table_name("system_info")
description("System information for identification.")
schema([
    Column("hostname", TEXT_TYPE, "Network hostname including domain"),
    Column("uuid", TEXT_TYPE, "Unique ID provided by the system"),
    Column("cpu_brand", TEXT_TYPE, "CPU brand string"),
    Column("cpu_physical_cores", INTEGER_TYPE, "Number of physical CPU cores"),
    Column("cpu_logical_cores", INTEGER_TYPE, "Number of logical CPU cores"),
])
implementation("system/system_info@genSystemInfo")
```

Sources: [specs/system_info.table]()

### Example Table Implementation

```cpp
QueryData genSystemInfo(QueryContext& context) {
  Row r;
  // Get system hostname
  r["hostname"] = getHostname();
  // Get unique system UUID
  r["uuid"] = getSystemUUID();
  // Get CPU information
  r["cpu_brand"] = getCpuBrand();
  r["cpu_physical_cores"] = INTEGER(getNumberOfPhysicalCpuCores());
  r["cpu_logical_cores"] = INTEGER(getNumberOfLogicalCpuCores());
  
  QueryData results;
  results.push_back(r);
  return results;
}
```

## Platform-Specific Tables

Tables can be platform-specific using `extended_schema`:

```
extended_schema(DARWIN, [
    Column("secure_mode", INTEGER, "(Intel) Secure mode"),
    Column("description", TEXT, "(Apple Silicon) Description"),
])
```

This adds the specified columns only for the indicated platform, automatically hiding them on unsupported platforms.

Sources: [specs/secureboot.table:7-11](), [tools/codegen/gentable.py:370-382]()

## Conclusion

The Table Definition System is a powerful abstraction layer that enables osquery to bridge system information with SQL queries. By defining tables declaratively and generating the necessary C++ code, it simplifies the process of exposing system data through a consistent SQL interface while handling the complexities of SQLite virtual table integration.

This system makes osquery extensible, allowing developers to add new tables that expose additional system information without dealing with the complexities of SQLite virtual table implementations directly.

---

# Page: SQL Execution

# SQL Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/core/sql/column.h](osquery/core/sql/column.h)
- [osquery/core/tables.cpp](osquery/core/tables.cpp)
- [osquery/core/tests/tables_tests.cpp](osquery/core/tests/tables_tests.cpp)
- [osquery/sql/CMakeLists.txt](osquery/sql/CMakeLists.txt)
- [osquery/sql/benchmarks/sql_benchmarks.cpp](osquery/sql/benchmarks/sql_benchmarks.cpp)
- [osquery/sql/sql.cpp](osquery/sql/sql.cpp)
- [osquery/sql/sqlite_encoding.cpp](osquery/sql/sqlite_encoding.cpp)
- [osquery/sql/sqlite_util.cpp](osquery/sql/sqlite_util.cpp)
- [osquery/sql/sqlite_util.h](osquery/sql/sqlite_util.h)
- [osquery/sql/tests/sqlite_util_tests.cpp](osquery/sql/tests/sqlite_util_tests.cpp)
- [osquery/sql/tests/virtual_table.cpp](osquery/sql/tests/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp](osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.h](osquery/sql/virtual_table.h)
- [tools/codegen/gentable.py](tools/codegen/gentable.py)
- [tools/codegen/templates/default.cpp.in](tools/codegen/templates/default.cpp.in)

</details>



This document explains how SQL queries are executed in osquery, tracing the path from initial query submission to result retrieval. It covers the query execution flow, virtual table mechanisms, query planning, and result generation.

For information about table definitions and schema, see [Table Definition System](#3.2).

## Query Execution Overview

When a user executes an SQL query in osquery, the query is processed through several layers of abstraction that translate the SQL syntax into operations that retrieve data from the operating system. This involves SQLite as a query processor, osquery's virtual table system as a bridge, and table plugins as data providers.

```mermaid
sequenceDiagram
    participant User as "User"
    participant SQL as "SQL Interface"
    participant SQLite as "SQLite Engine"
    participant VTable as "Virtual Table Layer"
    participant Plugin as "Table Plugin"
    participant OS as "Operating System"
    
    User->>SQL: Submits SQL query
    SQL->>SQLite: Passes query for execution
    
    SQLite->>VTable: Requests table access
    VTable->>VTable: Plans query (xBestIndex)
    
    VTable->>Plugin: Sends query constraints
    Plugin->>OS: Accesses system data
    OS->>Plugin: Returns data
    
    Plugin->>VTable: Returns formatted rows
    VTable->>SQLite: Delivers rows
    SQLite->>SQL: Returns compiled results
    SQL->>User: Presents formatted results
```

Sources: [osquery/sql/sql.cpp:160-168](). [osquery/sql/virtual_table.cpp:860-883](). [osquery/sql/sqlite_util.cpp:160-168]().

## Query Processing Components

The query execution in osquery involves these key components:

| Component | Role |
| --- | --- |
| SQL Interface | Entry point for queries; parses, validates, and dispatches |
| SQLiteDBManager | Manages SQLite database connections and virtual table attachment |
| Virtual Table System | Bridges between SQLite and table plugins |
| Table Plugins | Implement actual data collection from the OS |
| QueryContext | Carries constraints and column requirements to plugins |
| TableRows | Contains the query result data |

Sources: [osquery/sql/sql.cpp:28-39](). [osquery/sql/sqlite_util.cpp:204-235](). [osquery/sql/virtual_table.cpp:30-78]().

## Initial Query Entry

When a query is submitted to osquery, it begins with the `SQL` class:

```mermaid
classDiagram
    class SQL {
        +SQL(query: string, use_cache: bool)
        +rows(): QueryData
        +columns(): ColumnNames
        +ok(): bool
        +getStatus(): Status
        -results_: QueryData
        -columns_: ColumnNames
        -status_: Status
    }
    
    class SQLPlugin {
        +query(query: string, results: QueryData&, use_cache: bool): Status
        +getQueryColumns(query: string, columns: TableColumns&): Status
        +getQueryTables(query: string, tables: vector<string>&): Status
        +attach(name: string): Status
        +detach(name: string): Status
    }
    
    SQL --> SQLPlugin: uses
```

The SQL class:
1. Parses the query to determine column names and types
2. Passes the query to the SQLite engine via `queryInternal` function
3. Collects and stores the results

Sources: [osquery/sql/sql.cpp:28-62](). [osquery/sql/sqlite_util.cpp:160-168]().

## SQLite Database Management

osquery uses SQLite as its query engine but provides a specialized management layer through `SQLiteDBManager`:

```mermaid
classDiagram
    class SQLiteDBManager {
        +get(): SQLiteDBInstanceRef
        +getUnique(): SQLiteDBInstanceRef
        +resetPrimary()
        -db_: sqlite3*
        -connection_: SQLiteDBInstanceRef
    }
    
    class SQLiteDBInstance {
        +db(): sqlite3*
        +useCache(use_cache: bool)
        +clearAffectedTables()
        +addAffectedTable(table: VirtualTableContent)
        -primary_: bool
        -use_cache_: bool
        -db_: sqlite3*
        -affected_tables_: map
    }
    
    SQLiteDBManager --> SQLiteDBInstance: manages
```

The database manager:
1. Creates and manages SQLite database connections
2. Maintains a primary connection for shared use
3. Provides unique connections for concurrent query execution
4. Attaches virtual tables to database connections

Sources: [osquery/sql/sqlite_util.cpp:296-307](). [osquery/sql/sqlite_util.cpp:506-535]().

## Virtual Table Mechanism

The virtual table mechanism is the core component that allows osquery to expose operating system data as SQL tables:

```mermaid
flowchart TD
    subgraph "SQLite Virtual Table Interface"
        xCreate["xCreate - Create table structure"]
        xBestIndex["xBestIndex - Plan query execution"]
        xFilter["xFilter - Initialize table scan"]
        xNext["xNext - Advance to next row"]
        xColumn["xColumn - Retrieve column data"]
        xEof["xEof - Check if scan complete"]
    end
    
    subgraph "osquery Implementation"
        VirtualTable["VirtualTable structure"]
        BaseCursor["BaseCursor structure"]
        TablePlugin["TablePlugin classes"]
    end
    
    xCreate --> VirtualTable
    xBestIndex --> VirtualTable
    xFilter --> BaseCursor
    xFilter --> TablePlugin
    xNext --> BaseCursor
    xColumn --> BaseCursor
    xEof --> BaseCursor
    
    VirtualTable --> TablePlugin: references
    BaseCursor --> TablePlugin: stores results from
```

Key virtual table functions:
- `xCreate`: Sets up table structure based on plugin schema
- `xBestIndex`: Analyzes query constraints to optimize execution
- `xFilter`: Applies constraints and generates data rows
- `xNext`: Advances to the next row in the result set
- `xColumn`: Retrieves column values from the current row
- `xEof`: Determines when all rows have been processed

Sources: [osquery/sql/virtual_table.cpp:553-686](). [osquery/sql/virtual_table.cpp:860-1083]().

## Query Planning and Optimization

Query planning is a critical part of efficient SQL execution in osquery:

```mermaid
flowchart TD
    query["SQL Query"]
    xBestIndex["xBestIndex function"]
    constraints["Constraint Analysis"]
    cost["Cost Calculation"]
    plan["Execution Plan"]
    
    query --> xBestIndex
    xBestIndex --> constraints
    constraints --> cost
    cost --> plan
    
    subgraph "QueryContext Creation"
        context["QueryContext object"]
        columnUsage["Column Usage Tracking"]
        constraintMapping["Constraint Mapping"]
    end
    
    plan --> context
    context --> columnUsage
    context --> constraintMapping
```

The query planner:
1. Analyzes constraints in the WHERE clause
2. Identifies indexes and required columns
3. Determines the most efficient execution strategy
4. Assigns costs to different execution paths
5. Creates a `QueryContext` with constraints for table plugins

Sources: [osquery/sql/virtual_table.cpp:715-858](). [osquery/sql/sqlite_util.cpp:545-620]().

## Table Data Generation

After planning, osquery retrieves data through table plugins:

```mermaid
sequenceDiagram
    participant xFilter as "xFilter"
    participant TablePlugin as "TablePlugin"
    participant Generator as "Generator Method"
    participant Standard as "Generate Method"
    participant Context as "QueryContext"
    
    xFilter->>Context: Create with constraints
    xFilter->>TablePlugin: Request data
    
    alt Uses Generator
        TablePlugin->>Generator: Call generator(context)
        Generator-->>xFilter: Yield rows one by one
    else Standard Generation
        TablePlugin->>Standard: Call generate(context)
        Standard-->>xFilter: Return all rows at once
    end
    
    xFilter->>xFilter: Store rows in cursor
```

Two methods for data generation:
1. **Standard Generation**: Returns all rows at once through `generate()`
2. **Generator-based**: Yields rows one at a time through `generator()`, which is more memory efficient for large result sets

Sources: [osquery/sql/virtual_table.cpp:1034-1072](). [osquery/core/tables.cpp:115-131]().

## Constraint Processing

Constraints from the SQL WHERE clause are translated and passed to table plugins:

```mermaid
classDiagram
    class ConstraintList {
        +add(constraint: Constraint)
        +getAll(op: ConstraintOperator): set<string>
        +exists(ops: ConstraintOperatorFlag): bool
        +matches(expr: string): bool
        -constraints_: vector<Constraint>
        -affinity: ColumnType
    }
    
    class Constraint {
        +op: ConstraintOperator
        +expr: string
    }
    
    class QueryContext {
        +constraints: map<string, ConstraintList>
        +colsUsed: UsedColumns*
        +colsUsedBitset: UsedColumnsBitset*
        +useCache(): bool
        +isColumnUsed(colName: string): bool
    }
    
    QueryContext --> ConstraintList: contains
    ConstraintList --> Constraint: contains
```

The constraint system:
1. Maps column names to constraint lists
2. Evaluates if a value matches constraints
3. Allows table plugins to filter data efficiently
4. Tracks which columns are actually used in the query

Sources: [osquery/core/tables.cpp:383-459](). [osquery/sql/virtual_table.cpp:924-987]().

## Result Processing and Return

Once data is generated, it flows back through SQLite to the caller:

```mermaid
flowchart TD
    plugin["Table Plugin"]
    rows["TableRows"]
    cursor["BaseCursor"]
    xColumn["xColumn function"]
    sqlite["SQLite Engine"]
    output["SQL Output"]
    
    plugin --> rows
    rows --> cursor
    cursor --> xColumn
    xColumn --> sqlite
    sqlite --> output
    
    subgraph "Type Conversion"
        integer["Integer data"]
        text["Text data"]
        blob["Blob data"]
        null["NULL values"]
    end
    
    xColumn --> integer
    xColumn --> text
    xColumn --> blob
    xColumn --> null
```

Result processing:
1. Row data is stored in the cursor
2. `xNext` advances through rows
3. `xColumn` retrieves specific column values
4. Type conversion happens between osquery and SQLite
5. Results are formatted and returned to the caller

Sources: [osquery/sql/virtual_table.cpp:688-703](). [osquery/sql/sqlite_util.cpp:639-697]().

## Extension Tables Integration

osquery supports tables from extensions, which use the same execution flow but with additional IPC:

```mermaid
sequenceDiagram
    participant Core as "osquery Core"
    participant Registry as "Registry"
    participant ExtManager as "ExtensionManager"
    participant Extension as "Extension Process"
    participant ExtTable as "Extension Table"
    
    Core->>Registry: Request table access
    Registry->>ExtManager: Route to extension
    ExtManager->>Extension: RPC call via Thrift
    Extension->>ExtTable: Execute table method
    ExtTable-->>Extension: Return rows
    Extension-->>ExtManager: Return via RPC
    ExtManager-->>Registry: Return results
    Registry-->>Core: Return to query
```

Extension tables:
1. Register with the core process via the extension manager
2. Use the same TablePlugin interface
3. Communicate over Thrift RPC instead of direct calls
4. Appear the same to SQLite as internal tables

Sources: [osquery/sql/virtual_table.cpp:1063-1072](). [osquery/core/tables.cpp:130-161]().

## Performance Considerations

Several mechanisms optimize query performance in osquery:

1. **Caching**: Tables can cache results to improve performance of repeated queries
2. **Column Usage Tracking**: Only required columns are processed
3. **Constraint Optimization**: Constraints are pushed down to table plugins
4. **Generator-based Tables**: Large tables can yield results incrementally
5. **Smart Indexes**: Table plugins can implement efficient indexing

Sources: [osquery/core/tables.cpp:213-249](). [osquery/sql/virtual_table.cpp:807-858]().

## Error Handling

Error handling during SQL execution happens at multiple levels:

```mermaid
flowchart TD
    query["Query submission"]
    sql["SQL Interface"]
    sqlite["SQLite Engine"]
    vtable["Virtual Table"]
    plugin["Table Plugin"]
    
    query --> sql
    sql --> sqlite
    sqlite --> vtable
    vtable --> plugin
    
    plugin -- "Exception" --> vtable
    vtable -- "SQLite error" --> sqlite
    sqlite -- "Status error" --> sql
    sql -- "Error status" --> query
    
    flag["ignore_table_exceptions flag"]
    flag -- "Controls" --> vtable
```

Error handling mechanisms:
1. Exceptions from table plugins can be caught and turned into query errors
2. SQLite error codes are translated to osquery Status objects
3. The `ignore_table_exceptions` flag controls whether exceptions crash osquery
4. Query errors are reported back to the caller via Status objects

Sources: [osquery/sql/virtual_table.cpp:1051-1058](). [osquery/sql/sqlite_util.cpp:685-697]().

## Conclusion

SQL execution in osquery is a sophisticated process that leverages SQLite's query engine while providing a flexible interface to operating system data through virtual tables and table plugins. This architecture allows osquery to represent system information as SQL tables without materializing the entire dataset, providing an efficient and powerful query interface to system data.

---

# Page: Example Tables

# Example Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/tables/applications/CMakeLists.txt](osquery/tables/applications/CMakeLists.txt)
- [osquery/tables/networking/curl.cpp](osquery/tables/networking/curl.cpp)
- [osquery/tables/system/CMakeLists.txt](osquery/tables/system/CMakeLists.txt)
- [osquery/tables/system/darwin/connected_displays.mm](osquery/tables/system/darwin/connected_displays.mm)
- [osquery/tables/system/darwin/processes.cpp](osquery/tables/system/darwin/processes.cpp)
- [osquery/tables/system/darwin/secureboot.mm](osquery/tables/system/darwin/secureboot.mm)
- [osquery/tables/system/linux/processes.cpp](osquery/tables/system/linux/processes.cpp)
- [osquery/tables/system/linux/processes.h](osquery/tables/system/linux/processes.h)
- [osquery/tables/system/tests/CMakeLists.txt](osquery/tables/system/tests/CMakeLists.txt)
- [osquery/tables/system/tests/linux/processes_tests.cpp](osquery/tables/system/tests/linux/processes_tests.cpp)
- [osquery/tables/system/tests/system_tables_tests.cpp](osquery/tables/system/tests/system_tables_tests.cpp)
- [osquery/tables/system/tests/windows/startup_items_tests.cpp](osquery/tables/system/tests/windows/startup_items_tests.cpp)
- [osquery/tables/system/windows/startup_items.cpp](osquery/tables/system/windows/startup_items.cpp)
- [osquery/tables/system/windows/startup_items.h](osquery/tables/system/windows/startup_items.h)
- [osquery/utils/CMakeLists.txt](osquery/utils/CMakeLists.txt)
- [osquery/utils/darwin/system_profiler.h](osquery/utils/darwin/system_profiler.h)
- [osquery/utils/darwin/system_profiler.mm](osquery/utils/darwin/system_profiler.mm)
- [osquery/utils/tests/darwin/system_profiler.mm](osquery/utils/tests/darwin/system_profiler.mm)
- [specs/CMakeLists.txt](specs/CMakeLists.txt)
- [specs/curl.table](specs/curl.table)
- [specs/darwin/connected_displays.table](specs/darwin/connected_displays.table)
- [specs/process_memory_map.table](specs/process_memory_map.table)
- [specs/processes.table](specs/processes.table)
- [specs/secureboot.table](specs/secureboot.table)
- [specs/startup_items.table](specs/startup_items.table)
- [tests/integration/tables/CMakeLists.txt](tests/integration/tables/CMakeLists.txt)
- [tests/integration/tables/connected_displays.cpp](tests/integration/tables/connected_displays.cpp)
- [tests/integration/tables/processes.cpp](tests/integration/tables/processes.cpp)
- [tests/integration/tables/wmi_filter_consumer_binding.cpp](tests/integration/tables/wmi_filter_consumer_binding.cpp)

</details>



This document explores important tables in osquery's table system, examining their structure and implementation. This page provides practical examples of key tables to understand how system data is accessed and queried. For information on how tables are defined and created, see [Table Definition System](#3.2).

## Table Overview in osquery

osquery represents system information as SQL-queryable tables. Each table corresponds to a specific aspect of the system (processes, network connections, hardware information, etc.) and is implemented by platform-specific code that collects this data from the operating system.

Tables share several common characteristics:
- **Schema definition**: Each table defines its columns and types
- **Platform-specific implementations**: Tables adapt to different operating systems
- **Registration with the osquery registry**: Tables register as plugins
- **Query optimization**: Tables can implement performance optimizations for filtering and indexing

## Processes Table

The processes table is one of the most fundamental and frequently used tables in osquery, providing information about running processes on the system.

### Schema and Features

The processes table includes these core columns:

| Column | Type | Description |
|--------|------|-------------|
| pid | BIGINT | Process ID |
| name | TEXT | Process name |
| path | TEXT | Path to executable |
| cmdline | TEXT | Complete command line arguments |
| state | TEXT | Process state (running, sleeping, etc.) |
| uid/gid | BIGINT | User/group ID |
| resident_size | BIGINT | Physical memory used |
| total_size | BIGINT | Total virtual memory size |
| user_time | BIGINT | CPU time in user space (ms) |
| system_time | BIGINT | CPU time in kernel space (ms) |
| start_time | BIGINT | Process start time |
| parent | BIGINT | Parent process ID |

It also has platform-specific extensions:
- **Linux**: cgroup_path
- **macOS**: upid, uppid, cpu_type, cpu_subtype, translated
- **Windows**: elevated_token, protection_type, virtual_process, etc.

### Implementation

The implementation varies by platform, but follows this general pattern:

```mermaid
graph TD
    subgraph "Process Table Flow"
        Query["SELECT * FROM processes"]
        GetList["Get process list"]
        ProcessLoop["For each process ID"]
        GetDetails["Gather process details"]
        FormatData["Format data per schema"]
        Results["Return result rows"]
    end
    
    Query --> GetList
    GetList --> ProcessLoop
    ProcessLoop --> GetDetails
    GetDetails --> FormatData
    FormatData --> Results
```

**Linux implementation** reads from the `/proc` filesystem:
- Reads `/proc/<pid>/stat` for basic process information
- Parses `/proc/<pid>/status` for user/group IDs and memory usage
- Examines `/proc/<pid>/io` for disk I/O statistics

**macOS implementation** uses system APIs:
- Uses `proc_listpids()` to enumerate processes
- Calls `proc_pidinfo()` to get process information
- Uses Mach APIs for memory and resource usage

### Example Queries

```sql
-- Get all processes
SELECT * FROM processes;

-- Find processes with high memory usage
SELECT pid, name, resident_size FROM processes ORDER BY resident_size DESC LIMIT 10;

-- Find all child processes of a specific parent
SELECT child.pid, child.name FROM processes child 
JOIN processes parent ON child.parent = parent.pid 
WHERE parent.name = 'bash';
```

Sources: [specs/processes.table:1-56](), [osquery/tables/system/linux/processes.cpp:33-587](), [osquery/tables/system/darwin/processes.cpp:33-810]()

## Process Memory Map Table

The process_memory_map table reveals detailed information about memory regions mapped by processes, including loaded libraries, heap regions, and stack space.

### Schema

| Column | Type | Description |
|--------|------|-------------|
| pid | INTEGER | Process ID |
| start | TEXT | Virtual start address (hex) |
| end | TEXT | Virtual end address (hex) |
| permissions | TEXT | Read/write/execute permissions |
| offset | BIGINT | Offset into mapped path |
| path | TEXT | Path to mapped file or memory region type |
| pseudo | INTEGER | Whether the path is a pseudo path |

### Implementation

**Linux implementation**:
- Parses `/proc/<pid>/maps` file
- Extracts memory regions and their attributes

**macOS implementation**:
- Uses `vm_region_recurse_64()` to enumerate memory regions
- Resolves shared libraries using dyld information

### Example Queries

```sql
-- List all memory regions for a specific process
SELECT * FROM process_memory_map WHERE pid = 1;

-- Find executable memory regions that aren't libraries (potential security concern)
SELECT pid, path, start, end FROM process_memory_map 
WHERE permissions LIKE '%x%' AND path NOT LIKE '%.so%' AND path NOT LIKE '%.dylib%';
```

Sources: [specs/process_memory_map.table:1-18](), [osquery/tables/system/linux/processes.cpp:194-236](), [osquery/tables/system/darwin/processes.cpp:553-808]()

## Curl Table

The curl table enables HTTP requests directly from osquery queries, useful for checking connectivity, API endpoints, or web resources.

### Schema

| Column | Type | Description |
|--------|------|-------------|
| url | TEXT | The URL for the request (required) |
| method | TEXT | The HTTP method for the request |
| user_agent | TEXT | The user-agent string to use |
| response_code | INTEGER | The HTTP status code |
| round_trip_time | BIGINT | Time taken to complete the request |
| bytes | BIGINT | Number of bytes in the response |
| result | TEXT | The HTTP response body |

### Implementation

The curl table implementation:
- Uses osquery's HTTP client library
- Makes HTTP requests based on the URLs specified in the query
- Records response codes, timing, and response data

```mermaid
sequenceDiagram
    participant User as User Query
    participant Curl as Curl Table
    participant HTTP as HTTP Client
    participant Server as Remote Server
    
    User->>Curl: SELECT * FROM curl WHERE url = 'https://example.com'
    Curl->>HTTP: Create HTTP request
    HTTP->>Server: Send request
    Server->>HTTP: Return response
    HTTP->>Curl: Process response data
    Curl->>User: Return formatted results (code, time, size, content)
```

### Example Queries

```sql
-- Check if a website is up
SELECT url, response_code FROM curl WHERE url = 'https://osquery.io';

-- Compare response times of multiple sites
SELECT url, round_trip_time, response_code 
FROM curl 
WHERE url IN ('https://site1.com', 'https://site2.com');
```

Sources: [specs/curl.table:1-17](), [osquery/tables/networking/curl.cpp:10-93]()

## Secureboot Table

The secureboot table provides information about the system's Secure Boot UEFI settings, a security feature that ensures the system boots using only trusted software.

### Schema

| Column | Type | Description |
|--------|------|-------------|
| secure_boot | INTEGER | Whether secure boot is enabled |

Platform-specific columns:
- **macOS**: secure_mode, description, kernel_extensions, mdm_operations
- **Linux/Windows**: setup_mode

### Implementation

**macOS implementation**:
- For Intel Macs: Reads NVRAM variables related to Secure Boot
- For Apple Silicon: Uses System Profiler to get Secure Boot configuration

```mermaid
graph TD
    subgraph "macOS Secure Boot"
        CheckArch["Check architecture"]
        
        subgraph "Intel Mac"
            ReadNVRAM["Read NVRAM variable"]
            ParseMode["Parse secure boot mode"]
        end
        
        subgraph "Apple Silicon"
            GetSystemProfiler["Call System Profiler"]
            ParseReport["Parse secure boot settings"]
        end
        
        CreateRow["Create result row"]
    end
    
    CheckArch --> ReadNVRAM
    CheckArch --> GetSystemProfiler
    ReadNVRAM --> ParseMode
    GetSystemProfiler --> ParseReport
    ParseMode --> CreateRow
    ParseReport --> CreateRow
```

### Example Queries

```sql
-- Check if secure boot is enabled
SELECT secure_boot FROM secureboot;

-- Get complete secure boot configuration on macOS
SELECT * FROM secureboot;
```

Sources: [specs/secureboot.table:1-23](), [osquery/tables/system/darwin/secureboot.mm:10-258]()

## Startup Items Table

The startup_items table provides information about applications and binaries set to run automatically at system startup or user login.

### Schema

| Column | Type | Description |
|--------|------|-------------|
| name | TEXT | Name of startup item |
| path | TEXT | Path of startup item |
| args | TEXT | Arguments provided to startup executable |
| type | TEXT | Startup Item or Login Item |
| source | TEXT | Directory or configuration containing startup item |
| status | TEXT | Startup status (enabled or disabled) |
| username | TEXT | User associated with the startup item |

### Implementation

**Windows implementation**:
- Checks registry keys like `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Run`
- Examines startup folders like `C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup`
- Determines if items are enabled or disabled based on registry values

### Example Queries

```sql
-- List all startup items
SELECT * FROM startup_items;

-- Find disabled startup items
SELECT * FROM startup_items WHERE status = 'disabled';
```

Sources: [specs/startup_items.table:1-19](), [osquery/tables/system/windows/startup_items.cpp:10-178]()

## Connected Displays Table (macOS)

The connected_displays table provides information about displays connected to a Mac system.

### Schema

| Column | Type | Description |
|--------|------|-------------|
| name | TEXT | The name of the display |
| product_id | TEXT | Product ID of the display |
| serial_number | TEXT | Serial number of the display |
| resolution | TEXT | The resolution of the display |
| connection_type | TEXT | Connection type (HDMI, DisplayPort, etc.) |
| main | INTEGER | If this is the main display |
| mirror | INTEGER | If display is mirrored |
| online | INTEGER | If display is online |

### Implementation

Uses macOS System Profiler to gather display information:
- Calls `getSystemProfilerReport("SPDisplaysDataType", result)`
- Processes the results to extract display properties

Sources: [specs/darwin/connected_displays.table:1-22](), [osquery/tables/system/darwin/connected_displays.mm:10-153](), [osquery/utils/darwin/system_profiler.mm:1-94]()

## Table Architecture

The following diagram illustrates how tables fit into the overall osquery architecture:

```mermaid
graph TD
    subgraph "Query Flow"
        Query["SQL Query"]
        Parser["SQL Parser"]
        VTable["Virtual Table Interface"]
        Tables["Table Plugins"]
        Implementation["Platform Implementation"]
        OS["Operating System"]
        Results["Query Results"]
    end
    
    subgraph "Registration System"
        Registry["osquery Registry"]
        TableFactory["Table Factory"]
    end
    
    subgraph "Table Definition"
        TableSpec["Table Specification (.table file)"]
        Schema["Column Definitions"]
        ImplementationRef["Implementation Reference"]
    end
    
    Query --> Parser
    Parser --> VTable
    VTable --> Tables
    Tables --> Implementation
    Implementation --> OS
    OS --> Implementation
    Implementation --> Results
    
    TableSpec --> Schema
    TableSpec --> ImplementationRef
    ImplementationRef --> TableFactory
    TableFactory --> Registry
    Registry --> Tables
```

Sources: [System Architecture Diagrams: Core Architecture Overview](), [System Architecture Diagrams: Data Flow and Query Execution]()

## Cross-Table Queries

Tables can be joined to provide deeper insights:

```sql
-- Find which user owns processes using the most memory
SELECT p.pid, p.name, p.resident_size, u.username
FROM processes p JOIN users u ON p.uid = u.uid
ORDER BY p.resident_size DESC
LIMIT 10;

-- See what files a specific process has mapped
SELECT p.name, m.path, m.permissions
FROM processes p JOIN process_memory_map m ON p.pid = m.pid
WHERE p.name = 'firefox'
AND m.path NOT LIKE '[%'  -- Filter out pseudo paths
LIMIT 25;
```

## Table Query Optimization

For optimal performance when querying tables:

1. **Use constraints**: Add WHERE clauses for faster filtering 
   ```sql
   -- Better
   SELECT * FROM processes WHERE pid = 1;
   -- Worse
   SELECT * FROM processes;
   ```

2. **Select specific columns**: Only request the data you need
   ```sql
   -- Better
   SELECT pid, name, resident_size FROM processes;
   -- Worse
   SELECT * FROM processes;
   ```

3. **Use indexed columns**: Tables like processes have indexed columns (e.g., pid)

4. **Use LIMIT**: Restrict result size for large datasets
   ```sql
   SELECT * FROM process_memory_map LIMIT 100;
   ```

Sources: [osquery/tables/system/tests/system_tables_tests.cpp:10-396](), [tests/integration/tables/processes.cpp:10-118]()

---

# Page: Plugin Systems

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

# Page: Config Plugin System

# Config Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/config/config.cpp](osquery/config/config.cpp)
- [osquery/config/packs.cpp](osquery/config/packs.cpp)
- [osquery/config/tests/config_tests.cpp](osquery/config/tests/config_tests.cpp)
- [osquery/dispatcher/scheduler.cpp](osquery/dispatcher/scheduler.cpp)
- [osquery/tables/utility/osquery.cpp](osquery/tables/utility/osquery.cpp)
- [osquery/utils/info/platform_type.h](osquery/utils/info/platform_type.h)
- [specs/utility/osquery_info.table](specs/utility/osquery_info.table)
- [specs/utility/osquery_packs.table](specs/utility/osquery_packs.table)

</details>



This page documents the configuration plugin system in osquery, which allows for flexible configuration loading and management from various sources. The system is responsible for loading configuration data, managing query packs, and refreshing configuration at runtime. For information about the Registry system that underlies the plugin architecture, see [Registry System](#2.2).

## Overview

The Config Plugin System provides a way to load configuration data from different sources through a plugin architecture. It determines how osquery loads options, scheduled queries, and query packs that define what data is collected and how often. The system also handles configuration validation, parsing, and periodic refreshing of configuration data.

Sources: 
- [osquery/config/config.cpp:58-64]()

```mermaid
graph TD
    subgraph "Config System Architecture"
        configClass["Config Class (Singleton)"]
        configPluginRegistry["ConfigPlugin Registry"]
        configParserRegistry["ConfigParserPlugin Registry"]
        refreshRunner["ConfigRefreshRunner"]
        packManager["Pack Management"]
    end

    configClass --> configPluginRegistry
    configClass --> configParserRegistry
    configClass --> refreshRunner
    configClass --> packManager

    subgraph "Plugin Implementations"
        filesystemPlugin["Filesystem Plugin"]
        tls["TLS/HTTP Plugin"]
        customPlugins["Custom Plugins"]
    end

    configPluginRegistry --> filesystemPlugin
    configPluginRegistry --> tls
    configPluginRegistry --> customPlugins

    subgraph "Consumers"
        scheduler["Scheduler System"]
        eventFramework["Events Framework"]
        loggingSystem["Logging System"]
    end

    configClass --> scheduler
    configClass --> eventFramework
    configClass --> loggingSystem
```

Sources:
- [osquery/config/config.cpp:373-381]()
- [osquery/config/config.cpp:64]()
- [osquery/config/config.cpp:73]()

## Configuration Plugin Registry

The core of the config system is the plugin registry that allows different configuration sources to be implemented and used.

```mermaid
classDiagram
    class Registry {
        +add(RegistryPlugin)
        +remove(RegistryPlugin)
        +call(plugin_name, request)
    }
    
    class ConfigPlugin {
        +genConfig() Map~string, string~
        +genPack(name, value) string
    }
    
    class FilesystemConfigPlugin {
        +genConfig()
        +genPack()
    }
    
    class TLSConfigPlugin {
        +genConfig()
        +genPack()
    }
    
    Registry --* ConfigPlugin
    ConfigPlugin <|-- FilesystemConfigPlugin
    ConfigPlugin <|-- TLSConfigPlugin
```

The ConfigPlugin registry is created with:

```
CREATE_REGISTRY(ConfigPlugin, "config");
```

Each config plugin must implement at least the `genConfig()` method, which returns a map of source names to configuration content. The `genPack()` method is optional and allows plugins to generate pack content on demand.

Sources:
- [osquery/config/config.cpp:64]()
- [osquery/config/config.cpp:76-77]()

## Config Class

The Config class is implemented as a singleton and serves as the central management point for all configuration data. It handles loading, parsing, and updating of configuration from plugins.

Key responsibilities of the Config class:

- Loading configuration via plugins
- Parsing and validating JSON configuration
- Managing query packs
- Scheduling queries
- Refreshing configuration periodically

Sources:
- [osquery/config/config.cpp:373-381]()
- [osquery/config/config.cpp:378-381]()
- [osquery/config/config.cpp:594-615]()

## Configuration Flow

```mermaid
sequenceDiagram
    participant App as "osquery daemon/shell"
    participant Config as "Config Singleton"
    participant Registry as "Registry"
    participant Plugin as "Active Config Plugin"
    participant Parser as "Config Parsers"
    
    App->>Config: load()
    Config->>Registry: getActive("config")
    Registry-->>Config: active plugin name
    Config->>Config: refresh()
    Config->>Registry: call("config", "genConfig")
    Registry->>Plugin: genConfig()
    Plugin-->>Registry: configuration data
    Registry-->>Config: configuration data
    Config->>Config: update(data)
    Config->>Parser: update(source, config)
    Config->>Config: applyParsers(...)
    Config->>App: configuration loaded
```

Sources:
- [osquery/config/config.cpp:594-615]()
- [osquery/config/config.cpp:535-584]()

## Configuration Refresh Mechanism

Osquery can periodically reload configuration through the `ConfigRefreshRunner` class, which runs as a separate thread.

```mermaid
graph TD
    subgraph "Config Refresh System"
        load["Config::load()"]
        refreshRunner["ConfigRefreshRunner"]
        refresh["Config::refresh()"]
        update["Config::update()"]
    end
    
    load -->|"Starts if config_refresh > 0"| refreshRunner
    refreshRunner -->|"Periodically calls"| refresh
    refresh -->|"On success"| update
    refresh -->|"On failure"| acceleratedRefresh["Accelerated Refresh"]
    acceleratedRefresh --> refresh
```

Key features of the refresh system:

- Configurable refresh interval (`config_refresh` flag)
- Accelerated refresh on failure (`config_accelerated_refresh` flag)
- Optional backup and restore mechanism for when refresh fails

Sources:
- [osquery/config/config.cpp:306-319]()
- [osquery/config/config.cpp:535-584]()
- [osquery/config/config.cpp:594-615]()

## Pack Management System

Packs are collections of queries with scheduling information. The Config class manages adding, removing, and executing packs.

```mermaid
classDiagram
    class Config {
        -schedule_: unique_ptr~Schedule~
        +addPack(name, source, obj)
        +removePack(name)
        +packs(callback)
    }
    
    class Schedule {
        -packs_: vector~PackRef~
        +add(pack)
        +remove(name)
        +begin()
        +end()
    }
    
    class Pack {
        -name_: string
        -source_: string
        -schedule_: vector~ScheduledQuery~
        -discovery_queries_: vector~string~
        +initialize(name, source, obj)
        +shouldPackExecute()
        +getSchedule()
    }
    
    Config --> Schedule
    Schedule --> Pack
```

Packs can be:
- Added from the main configuration
- Added from external files referenced by the configuration
- Restricted by platform, version, or discovery queries

Sources:
- [osquery/config/config.cpp:383-421]()
- [osquery/config/packs.cpp:120-278]()

## Config Parsers

Config parsers handle specific parts of the configuration data:

```mermaid
graph TD
    subgraph "Config Parsing System"
        config["Config::update()"]
        applyParsers["Config::applyParsers()"]
        optionsParser["options parser"]
        filePathsParser["file_paths parser"]
        viewsParser["views parser"]
        otherParsers["Other parsers..."]
    end
    
    config --> applyParsers
    applyParsers --> optionsParser
    applyParsers --> filePathsParser
    applyParsers --> viewsParser
    applyParsers --> otherParsers
```

The config parser registry is created with:

```
CREATE_LAZY_REGISTRY(ConfigParserPlugin, "config_parser");
```

Each parser registers for specific keys in the configuration and is notified when those keys are updated.

Sources:
- [osquery/config/config.cpp:73]()
- [osquery/config/config.cpp:868-928]()

## Writing a Custom Config Plugin

To create a custom config plugin, you need to:

1. Create a class that inherits from `ConfigPlugin`
2. Implement the `genConfig()` method (and optionally `genPack()`)
3. Register the plugin with the config registry

Example structure:

```cpp
class MyConfigPlugin : public ConfigPlugin {
 public:
  Status genConfig(std::map<std::string, std::string>& config) override {
    // Fetch configuration from your source
    config["my_source"] = "{...json config...}";
    return Status::success();
  }
  
  Status genPack(const std::string& name,
                 const std::string& value,
                 std::string& pack) override {
    // Optional: Generate pack content for a requested pack
    return Status::success();
  }
};

REGISTER(MyConfigPlugin, "config", "my_config");
```

Sources:
- [osquery/config/tests/config_tests.cpp:107-139]()

## Integration with Other Systems

The config system integrates with several other osquery systems:

### Scheduler System

The scheduler uses the configuration to determine which queries to run and at what intervals.

```mermaid
sequenceDiagram
    participant Scheduler
    participant Config
    participant Pack
    
    Scheduler->>Config: scheduledQueries(callback)
    Config->>Pack: getSchedule()
    Pack-->>Config: vector<ScheduledQuery>
    Config-->>Scheduler: callback for each query
    Scheduler->>Scheduler: schedule query execution
```

Sources:
- [osquery/dispatcher/scheduler.cpp:275-279]()
- [osquery/config/config.cpp:481-526]()

### Config Tables

Osquery provides several tables that expose information about the configuration:

| Table Name | Description |
|------------|-------------|
| `osquery_packs` | Information about loaded query packs |
| `osquery_schedule` | Details about scheduled queries |
| `osquery_info` | Information including config hash and validity |

Sources:
- [specs/utility/osquery_info.table:1-19]()
- [specs/utility/osquery_packs.table:1-14]()
- [osquery/tables/utility/osquery.cpp:88-106]()
- [osquery/tables/utility/osquery.cpp:234-279]()

## Configuration Format

Osquery uses JSON as its configuration format. A typical configuration might include:

```json
{
  "options": {
    "config_refresh": 300,
    "schedule_splay_percent": 10
  },
  "schedule": {
    "process_events": {
      "query": "SELECT * FROM process_events;",
      "interval": 60
    }
  },
  "packs": {
    "system-monitoring": "/path/to/pack.json",
    "incident-response": {
      "queries": {
        "logged_in_users": {
          "query": "SELECT * FROM logged_in_users;",
          "interval": 3600
        }
      }
    }
  },
  "file_paths": {
    "system_binaries": [
      "/usr/bin/%",
      "/usr/sbin/%"
    ]
  }
}
```

Sources:
- [osquery/config/config.cpp:726-835]()
- [osquery/config/tests/config_tests.cpp:320-330]()

## Configuration Validation

The Config class performs several validation checks on loaded configuration:

1. Validates that the JSON is well-formed
2. Checks for overly deep nesting (prevents stack overflows)
3. Limits the total size of the configuration
4. Strips comments from the configuration before parsing

Sources:
- [osquery/config/config.cpp:617-634]()
- [osquery/config/config.cpp:680-725]()
- [osquery/config/tests/config_tests.cpp:188-298]()

## Platform-Specific Configuration

Osquery supports platform-specific configuration through pack and query restrictions:

```mermaid
graph TD
    config["Configuration"]
    platformCheck["Platform Check"]
    versionCheck["Version Check"]
    shardCheck["Shard Check"]
    execute["Execute Pack/Query"]
    skip["Skip Pack/Query"]
    
    config --> platformCheck
    platformCheck -->|"Platform Matches"| versionCheck
    platformCheck -->|"Platform Doesn't Match"| skip
    versionCheck -->|"Version Compatible"| shardCheck
    versionCheck -->|"Version Incompatible"| skip
    shardCheck -->|"In Shard Range"| execute
    shardCheck -->|"Outside Shard Range"| skip
```

The platform type detection uses a bitmask system that allows for checking various platform types:

Sources:
- [osquery/utils/info/platform_type.h:28-57]()
- [osquery/config/packs.cpp:318-335]()

## Config Backup and Restore

The config system can back up valid configurations to the database and restore them if a refresh fails:

```mermaid
sequenceDiagram
    participant Config
    participant DB as "Database"
    participant Plugin as "Config Plugin"
    
    Config->>Plugin: Request configuration
    Plugin-->>Config: Return failure
    Config->>DB: Restore backup config
    DB-->>Config: Return last valid config
    Config->>Config: Use backup configuration
```

This feature is enabled with the `--config_enable_backup` flag.

Sources:
- [osquery/config/config.cpp:636-678]()
- [osquery/config/tests/config_tests.cpp:782-832]()

## Conclusion

The Config Plugin System in osquery provides a flexible framework for loading, parsing, and managing configuration from various sources. By leveraging the plugin architecture, osquery can adapt to different deployment scenarios and configuration requirements while maintaining a consistent interface for the rest of the application.

---

# Page: Events Framework

# Events Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/events/benchmarks/events_benchmarks.cpp](osquery/events/benchmarks/events_benchmarks.cpp)
- [osquery/events/darwin/fsevents.cpp](osquery/events/darwin/fsevents.cpp)
- [osquery/events/darwin/fsevents.h](osquery/events/darwin/fsevents.h)
- [osquery/events/events.cpp](osquery/events/events.cpp)
- [osquery/events/linux/inotify.cpp](osquery/events/linux/inotify.cpp)
- [osquery/events/linux/inotify.h](osquery/events/linux/inotify.h)
- [osquery/events/tests/events_tests.cpp](osquery/events/tests/events_tests.cpp)

</details>



The Events Framework is a core system in osquery that enables real-time monitoring and querying of system events. It implements a publisher-subscriber pattern that allows osquery to capture system events (like file changes, process events, network activity) and make them available through SQL queries. This document describes the architecture and implementation of the Events Framework, how it connects to other parts of osquery, and how to extend it with custom event types.

For information about the Registry System, which the Events Framework relies on heavily, see [Registry System](#2.2).

## Core Concepts

The Events Framework is built around a publisher-subscriber pattern with the following key components:

- **Event Publishers**: Monitor system resources and generate events when changes occur
- **Event Subscribers**: Register interest in specific events and process them when they occur
- **Subscription Contexts**: Define what specific events a subscriber is interested in
- **Event Contexts**: Contain information about specific events that have occurred

### Event Flow Architecture

```mermaid
flowchart TD
    subgraph "Operating System"
        OS["System Resources\n(Files, Processes, Network, etc.)"]
    end
    
    subgraph "Events Framework"
        EP["EventPublisher Classes\n(FSEvents, INotify, etc.)"]
        EF["EventFactory"]
        ES["EventSubscriber Classes"]
        
        EP -->|"fire(EventContext)"| EF
        EF -->|"shouldFire() -> Callback()"| ES
    end
    
    subgraph "Query System"
        VT["Virtual Tables"]
        SQL["SQL Interface"]
        
        ES -->|"addBatch(rows)"| VT
        SQL -->|"SELECT"| VT
    end
    
    OS -->|"System Events"| EP
```

Sources: [osquery/events/events.cpp:54-77](), [osquery/events/linux/inotify.cpp:236-295](), [osquery/events/darwin/fsevents.cpp:247-270]()

### Publisher-Subscriber Design

```mermaid
classDiagram
    class EventPublisher~SC,EC~ {
        +type(): string
        +fire(EventContext, EventTime)
        +setUp(): Status
        +configure()
        +tearDown()
        +run(): Status
        +stop()
    }
    
    class EventSubscriber~TPublisher~ {
        +getType(): string
        +subscribe()
        +addBatch(rows, time)
        +get(row_yield, start, stop): Status
        +expire_events_: bool
        +expire_time_: size_t
    }
    
    class SubscriptionContext {
        +isSubscriptioner: bool
    }
    
    class EventContext {
        +time: EventTime
    }
    
    class INotifyEventPublisher {
        +getHandle(): int
        +addMonitor(path, isc, mask, recursive)
        +shouldFire(mc, ec): bool
    }
    
    class FSEventsEventPublisher {
        +Callback(stream, callback_info, num_events, paths, flags, ids)
        +shouldFire(sc, ec): bool
    }
    
    EventPublisher --> "many" SubscriptionContext : "contains"
    EventSubscriber --> "1" EventPublisher : "subscribes to"
    EventPublisher ..> EventContext : "creates"
    INotifyEventPublisher --|> EventPublisher
    FSEventsEventPublisher --|> EventPublisher
```

Sources: [osquery/events/tests/events_tests.cpp:42-46](), [osquery/events/tests/events_tests.cpp:365-414](), [osquery/events/linux/inotify.h:141-294](), [osquery/events/darwin/fsevents.h:90-192]()

## Event Publishers

Event Publishers are the foundation of the Events Framework, responsible for detecting system events and notifying subscribers. Each publisher type monitors a specific kind of system event.

### Built-in Publishers

Osquery includes several built-in event publishers:

| Publisher Type | Platform | Description | Source Files |
|----------------|----------|-------------|--------------|
| inotify | Linux | File system events using the Linux inotify API | osquery/events/linux/inotify.cpp |
| fsevents | macOS | File system events using the macOS FSEvents API | osquery/events/darwin/fsevents.cpp |
| process_events | Multi-platform | Process creation and termination events | osquery/events/linux/process_events.cpp, osquery/events/darwin/process_events.cpp |
| socket_events | Linux | Network socket activity | osquery/events/linux/socket_events.cpp |
| auditeventpublisher | Linux | Linux Audit Framework events | osquery/events/linux/auditdnetlink.cpp |
| windows_events | Windows | Windows event log events | osquery/events/windows/windows_events.cpp |

Each publisher is implemented as a class derived from the `EventPublisher` template class with specific subscription and event context types.

### Publisher Lifecycle

```mermaid
sequenceDiagram
    participant Registry as Registry System
    participant EventFactory
    participant Publisher as EventPublisher
    participant OS as Operating System
    
    Registry->>EventFactory: attachEvents()
    EventFactory->>Publisher: registerEventPublisher()
    EventFactory->>Publisher: setUp()
    
    loop Configuration
        EventFactory->>Publisher: configure()
    end
    
    loop Event Loop
        OS->>Publisher: System Event Occurs
        Publisher->>Publisher: createEventContext()
        Publisher->>EventFactory: fire(EventContext)
    end
    
    EventFactory->>Publisher: tearDown()
```

Sources: [osquery/events/events.cpp:54-77](), [osquery/events/linux/inotify.cpp:58-77](), [osquery/events/linux/inotify.cpp:236-295]()

## Event Subscribers

Event Subscribers register interest in specific events produced by publishers and process them when they occur. Subscribers often implement table-based event delivery, where events are stored in a table that can be queried with SQL.

### Subscriber Registration and Configuration

The Events Framework initialization happens in these steps:

1. `attachEvents()` is called during osquery initialization
2. Event publishers and subscribers are registered from the Registry
3. Each subscriber's `configure()` method is called
4. Subscribers create subscription contexts and subscribe to their publishers
5. Publishers configure their monitoring based on subscriptions

Publishers must implement a `shouldFire()` method to determine if an event matches a subscription's interest:

```cpp
bool INotifyEventPublisher::shouldFire(const INotifySubscriptionContextRef& sc,
                                      const INotifyEventContextRef& ec) const {
  // Check if this event context came from this subscription context
  if (sc.get() != ec->isub_ctx.get()) {
    return false;
  }

  // Check if the event mask matches the subscription mask
  if (sc->mask != 0 && !(ec->event->mask & sc->mask)) {
    return false;
  }

  // Other checks...
  return true;
}
```

Sources: [osquery/events/events.cpp:54-77](), [osquery/events/linux/inotify.cpp:328-359](), [osquery/events/darwin/fsevents.cpp:327-358]()

## Implementation Details

### Event Contexts and Subscription Contexts

Each event publisher defines its own context types:

1. **Subscription Context**: Defines what events a subscriber is interested in
   - For file events, this includes paths to monitor and action masks
   - Used to filter events before delivery to subscribers

2. **Event Context**: Contains information about a specific event
   - For file events, this includes the path and action that occurred
   - Passed to subscriber callbacks when events are delivered

Example from the inotify implementation:

```cpp
struct INotifySubscriptionContext : public SubscriptionContext {
  std::string path;        // Path to monitor
  uint32_t mask{0};        // Event mask to filter by
  bool recursive{false};   // Monitor subdirectories
  // Additional fields...
};

struct INotifyEventContext : public EventContext {
  std::unique_ptr<struct inotify_event> event{nullptr};
  std::string path;
  std::string action;
  uint32_t transaction_id{0};
  INotifySubscriptionContextRef isub_ctx;
};
```

Sources: [osquery/events/linux/inotify.h:45-120](), [osquery/events/darwin/fsevents.h:27-75]()

### Platform-Specific Implementations

The Events Framework provides specialized publishers for different operating systems:

#### Linux: INotify Event Publisher

On Linux, the `INotifyEventPublisher` uses the kernel's inotify API to monitor file system events:

```mermaid
flowchart TD
    subgraph "INotifyEventPublisher"
        inotify_handle["inotify_handle_"]
        paths["path_descriptors_"]
        monitors["descriptor_inosubctx_"]
        scratch["scratch_ buffer"]
        
        inotify_handle -->|"read()"| scratch
        scratch -->|"process events"| event["createEventContext()"]
        paths -->|"lookup"| event
        event -->|"match"| monitors
    end
    
    subgraph "Linux Kernel"
        fs["File System"]
        ino["inotify subsystem"]
        
        fs -->|"changes"| ino
        ino -->|"events"| inotify_handle
    end
    
    subgraph "EventFactory"
        fire["fire()"]
    end
    
    event -->|"if shouldFire()"| fire
```

Sources: [osquery/events/linux/inotify.cpp:58-221](), [osquery/events/linux/inotify.cpp:236-295]()

#### macOS: FSEvents Publisher

On macOS, the `FSEventsEventPublisher` uses the Apple FSEvents API:

```mermaid
flowchart TD
    subgraph "FSEventsEventPublisher"
        stream["FSEventStreamRef stream_"]
        runloop["CFRunLoopRef run_loop_"]
        callback["static Callback()"]
        
        stream -->|"events"| callback
        runloop -->|"runs"| stream
    end
    
    subgraph "macOS"
        kernel["Darwin Kernel"]
        fs_api["FSEvents API"]
        
        kernel -->|"file system events"| fs_api
        fs_api -->|"callbacks"| stream
    end
    
    subgraph "EventFactory"
        fire["fire()"]
    end
    
    callback -->|"createEventContext"| event["EventContext"]
    event -->|"if shouldFire()"| fire
```

Sources: [osquery/events/darwin/fsevents.cpp:103-126](), [osquery/events/darwin/fsevents.cpp:247-270](), [osquery/events/darwin/fsevents.cpp:272-325]()

## Using the Events Framework

### Subscribing to Events

Event subscribers must:

1. Inherit from `EventSubscriber` templated with the publisher type
2. Register themselves with the EventFactory
3. Create subscription contexts and subscribe to events

Example from event tests:

```cpp
class FakeEventSubscriber : public EventSubscriber<FakeEventPublisher> {
 public:
  FakeEventSubscriber() {
    setName("fake_events");
  }

  Status Callback(const ECRef& ec, const SCRef& sc) {
    // Process the event
    return Status::success();
  }

  void init() {
    auto sc = createSubscriptionContext();
    sc->require_this_value = 42;
    subscribe(&FakeEventSubscriber::Callback, sc);
  }
};
```

Sources: [osquery/events/tests/events_tests.cpp:365-414](), [osquery/events/tests/events_tests.cpp:417-448]()

### Event Tables

Event subscribers typically create virtual tables that expose events through SQL queries. The subscriber stores events in a backing store, and the table implementation retrieves them when queried.

The key methods involved are:

- `addBatch()`: Adds event rows to the backing store
- `get()`: Retrieves event rows from the backing store
- `configure()`: Sets up subscription parameters based on query patterns

Sources: [osquery/events/tests/events_tests.cpp:482-510]()

## Performance Considerations

The Events Framework includes several optimizations to maintain performance:

1. **Event batching**: Multiple events are aggregated before storage
2. **Event expiration**: Old events are automatically purged
3. **Subscription filtering**: Events are filtered at the publisher level before delivery
4. **Watchdog monitoring**: Event publishers are monitored for resource usage

In benchmark tests, the framework is optimized for:

- Fast event generation and subscription
- Efficient event delivery to multiple subscribers
- Quick retrieval of events for SQL queries

Sources: [osquery/events/benchmarks/events_benchmarks.cpp:31-193]()

## Extending the Events Framework

### Creating a Custom Event Publisher

To create a custom event publisher:

1. Define subscription and event context structures
2. Create a publisher class that inherits from `EventPublisher`
3. Implement required methods: `setUp()`, `configure()`, `run()`, and `tearDown()`
4. Register the publisher with the EventFactory

### Creating a Custom Event Subscriber

To create a custom event subscriber:

1. Create a subscriber class that inherits from `EventSubscriber`
2. Implement a callback method to process events
3. Create subscription contexts and subscribe to the publisher
4. Register the subscriber with the EventFactory

Sources: [osquery/events/tests/events_tests.cpp:42-46](), [osquery/events/tests/events_tests.cpp:62-70](), [osquery/events/tests/events_tests.cpp:365-414]()

## Conclusion

The Events Framework is a powerful system that enables osquery to monitor and query real-time system events. By using a publisher-subscriber pattern, it provides a flexible and extensible architecture for capturing and processing events from various sources.

Understanding the Events Framework is essential for extending osquery with custom event types or working with existing event tables. The framework's integration with the Registry System and Virtual Tables makes it a central component of osquery's real-time monitoring capabilities.

---

# Page: Logger Plugin System

# Logger Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/logger/logger.cpp](osquery/logger/logger.cpp)

</details>



The Logger Plugin System in osquery provides a flexible and extensible framework for logging various types of information generated by the platform. This page documents the architecture, components, and workflow of the logging system, explaining how status messages, query results, and snapshot data are captured and dispatched to configurable logging backends.

For information about the overall plugin architecture, see [Registry System](#2.2). For information about configuration plugins specifically, see [Config Plugin System](#4.1).

## Overview

The Logger Plugin System is built on top of osquery's Registry framework and uses Google's logging library (glog) as its foundation. It enables osquery to:

1. Buffer logs until appropriate logging plugins are initialized
2. Support multiple simultaneous logging backends
3. Log different types of information (status logs, query results, snapshots)
4. Operate in both synchronous and asynchronous modes
5. Extend logging capabilities through custom plugins

```mermaid
graph TD
    subgraph "Log Sources"
        glog["Google Logging (glog)"]
        sql["SQL Query Results"]
        snapshots["Snapshot Queries"]
        direct["Direct String Logging"]
    end

    subgraph "Logger Core System"
        sink["BufferedLogSink"]
        registry["LoggerPlugin Registry"]
        serializers["Log Serializers"]
    end

    subgraph "Logger Plugins"
        filesystem["Filesystem Logger"]
        tls["TLS/HTTPS Logger"]
        kafka["Kafka Logger"]
        custom["Custom Loggers..."]
    end

    glog --> sink
    sql --> serializers
    snapshots --> serializers
    direct --> serializers

    serializers --> registry
    sink --> registry

    registry --> filesystem
    registry --> tls
    registry --> kafka
    registry --> custom
```

Sources: [osquery/logger/logger.cpp:95-95](), [osquery/logger/logger.cpp:95-96](), [osquery/logger/logger.cpp:375-399](), [osquery/logger/logger.cpp:405-437]()

## Core Components

### LoggerPlugin Registry

The Logger Plugin System is built around a plugin registry that allows different logging implementations to be registered and used. The registry is created using:

```mermaid
classDiagram
    class Registry {
        +add(RegistryPlugin)
        +remove(RegistryPlugin)
        +call(plugin_name, request)
        +route(plugin_name, request)
    }

    class LoggerPlugin {
        +logString(string) Status
        +logStatus(PluginRequest) Status
        +logSnapshot(string) Status
        +init(name) Status
        +features() Size
    }

    Registry --* LoggerPlugin
```

Sources: [osquery/logger/logger.cpp:95-95]()

The `LoggerPlugin` registry enables osquery to support multiple logging backends simultaneously. When a log message is generated, it's routed to all active logger plugins.

### BufferedLogSink

The `BufferedLogSink` is a custom Google Log sink that acts as an intermediary between glog and the logger plugins. It serves two key functions:

1. Buffering logs until logger plugins are initialized
2. Forwarding logs to appropriate logger plugins

```mermaid
classDiagram
    class BufferedLogSink {
        -vector~StatusLogLine~ logs_
        -atomic~bool~ enabled_
        -vector~string~ sinks_
        +send()
        +WaitTillSent()
        +dump() vector~StatusLogLine~&
        +enable()
        +setUp()
        +addPlugin(string)
        +resetPlugins()
        +enabledPlugins() const vector~string~&
    }

    class google.LogSink {
        +send()
        +WaitTillSent()
    }

    google.LogSink <|-- BufferedLogSink
```

Sources: [osquery/logger/logger.cpp:113-183](), [osquery/logger/logger.cpp:297-373]()

The `BufferedLogSink` is implemented as a singleton to ensure consistent access from anywhere in the codebase. It maintains a buffer of logs (`logs_`) and a list of enabled logger plugins (`sinks_`).

## Logging Workflow

### Initialization

The logging system is initialized in two steps:

1. **Status Logger Initialization** - Sets up Google logging and the BufferedLogSink
2. **Logger Initialization** - Initializes the active logger plugins and starts forwarding logs

```mermaid
sequenceDiagram
    participant App as "osquery Application"
    participant Sink as "BufferedLogSink"
    participant Registry as "Registry"
    participant Plugin as "Logger Plugins"
    
    App->>Sink: initStatusLogger(name, init_glog)
    Note over Sink: Configures glog parameters
    Note over Sink: Sets up BufferedLogSink
    
    App->>Registry: initLogger(name)
    Registry->>Registry: getActive("logger")
    Note over Registry: Split comma-separated plugin names
    
    loop For each plugin
        Registry->>Plugin: call("logger", plugin, {"init", name})
        Registry->>Plugin: call("logger", plugin, {"action", "features"})
        
        alt If plugin supports LOGGER_FEATURE_LOGSTATUS
            Registry->>Sink: addPlugin(plugin)
            Note over Sink: Plugin will receive status logs
        end
        
        alt If plugin supports LOGGER_FEATURE_LOGEVENT
            Registry->>App: EventFactory::addForwarder(plugin)
            Note over App: Plugin will receive event logs
        end
    end
    
    Registry->>Sink: enable()
    Registry->>Sink: relayStatusLogs(Sync)
    Note over Sink: Begin forwarding buffered logs
```

Sources: [osquery/logger/logger.cpp:241-295]()

### Log Types and Flow

The Logger Plugin System supports several types of logs:

| Log Type | Description | Source Method | Target Method |
|----------|-------------|---------------|--------------|
| Status Logs | System status messages from glog | `BufferedLogSink::send()` | `logStatus()` |
| String Logs | Direct string messages | `logString()` | `logString()` |
| Query Logs | Results of scheduled queries | `logQueryLogItem()` | `logString("event")` |
| Snapshot Logs | Results of snapshot queries | `logSnapshotQuery()` | `logSnapshot()` |

Sources: [osquery/logger/logger.cpp:375-476]()

### Log Relay Modes

Status logs can be relayed in two modes:

1. **Synchronous** - Logs are sent immediately
2. **Asynchronous** - Logs are sent in a background thread

```mermaid
sequenceDiagram
    participant Source as "Log Source"
    participant Sink as "BufferedLogSink"
    participant Thread as "Background Thread"
    participant Plugin as "Logger Plugins"
    
    Source->>Sink: relayStatusLogs(mode)
    
    alt If Sync Mode
        Sink->>Sink: Process logs directly
        Sink->>Plugin: Send logs to plugins
    else If Async Mode
        Sink->>Thread: Launch background thread
        Thread->>Sink: Process logs
        Thread->>Plugin: Send logs to plugins
    end
```

Sources: [osquery/logger/logger.cpp:495-556]()

## Logger Plugin Interface

To create a custom logger plugin, you must implement the `LoggerPlugin` interface:

```mermaid
classDiagram
    class RegistryPlugin {
        +name() string
        +routes() PluginResponse
        +call(PluginRequest) PluginResponse
    }
    
    class LoggerPlugin {
        +logString(string) Status
        +logStatus(PluginRequest) Status
        +logSnapshot(string) Status
        +init(name) Status
        +features() Size
    }
    
    RegistryPlugin <|-- LoggerPlugin
```

The key methods that must be implemented are:

1. **`logString(string)`** - Log a string message
2. **`logStatus(PluginRequest)`** - Log a status message from glog
3. **`logSnapshot(string)`** - Log a snapshot query result
4. **`init(name)`** - Initialize the plugin
5. **`features()`** - Return the features this plugin supports

Sources: [osquery/logger/logger.cpp:375-476]()

## Plugin Registration and Configuration

Logger plugins are registered with the Registry system and configured using command-line flags.

### Registration

Plugins are registered using the `REGISTER` macro from the Registry framework:

```cpp
REGISTER(YourLoggerPlugin, "logger", "your_logger_name");
```

### Configuration

The active logger plugins are specified using the `--logger_plugin` flag:

```
--logger_plugin=filesystem,tls
```

This example configures osquery to use both the filesystem and TLS logger plugins simultaneously.

Sources: [osquery/logger/logger.cpp:49]()

## Advanced Features

### Status Log Buffering

Status logs are buffered by the `BufferedLogSink` until logger plugins are initialized. This ensures that early startup logs are not lost:

```mermaid
flowchart TD
    subgraph "Early Startup"
        A["Log Message Generated"] --> B["BufferedLogSink::send()"]
        B --> C["Store in buffer"]
    end
    
    subgraph "After Initialization"
        D["Logger Initialization"] --> E["BufferedLogSink::enable()"]
        E --> F["relayStatusLogs()"]
        F --> G["Process buffered logs"]
        G --> H["Send to logger plugins"]
    end
    
    C --> G
```

Sources: [osquery/logger/logger.cpp:297-335](), [osquery/logger/logger.cpp:495-556]()

### Log Serialization

Before logs are sent to logger plugins, they are serialized into appropriate formats:

- Status logs are serialized into JSON arrays
- Query results can be serialized as single JSON objects or as multiple event objects
- Snapshots can also be serialized as single JSON objects or as events

Sources: [osquery/logger/logger.cpp:191-207](), [osquery/logger/logger.cpp:422-427](), [osquery/logger/logger.cpp:451-457]()

## Integration with Google Logging

The Logger Plugin System integrates with Google's logging library (glog) through the `BufferedLogSink` class:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Glog as "Google Logging"
    participant Sink as "BufferedLogSink"
    participant Plugins as "Logger Plugins"
    
    App->>Glog: LOG(INFO) << "message"
    Glog->>Sink: send(severity, filename, ...)
    
    alt If enabled
        Sink->>Sink: Format log message
        Sink->>Plugins: Relay log to plugins
    else If not enabled
        Sink->>Sink: Store in buffer
    end
```

The integration includes a custom log prefix formatter (`googleLogCustomPrefix`) that formats log messages according to osquery's standards.

Sources: [osquery/logger/logger.cpp:310-335](), [osquery/logger/logger.cpp:564-573]()

## Best Practices

When working with the Logger Plugin System:

1. **Use the appropriate logging method** for your data type:
   - Use glog macros (`LOG(INFO)`, etc.) for status messages
   - Use `logString()` for direct string logging
   - Use `logQueryLogItem()` for query results
   - Use `logSnapshotQuery()` for snapshot results

2. **Implement logger plugins correctly** by:
   - Properly handling the different log types
   - Returning appropriate feature flags
   - Making your plugin thread-safe

3. **Configure logging appropriately** using the available flags:
   - `--verbose` for verbose logging
   - `--logger_plugin` to select active plugins
   - `--logger_event_type` to control serialization format

Sources: [osquery/logger/logger.cpp:44-84]()

## Conclusion

The Logger Plugin System in osquery provides a flexible and extensible way to log different types of information to various backends. By leveraging the Registry system, it allows for easy extension with custom logging plugins while providing a robust core implementation that handles buffering, serialization, and synchronization.

---

# Page: Database Plugin System

# Database Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/database/database.cpp](osquery/database/database.cpp)

</details>



## Purpose and Scope

The Database Plugin System provides a flexible abstraction layer for persistent storage in osquery. This system allows osquery to store and retrieve data using different storage backends through a common interface. The database system is primarily used for persisting configurations, event data, query results, and other operational information required by osquery's components.

This document covers the database plugin architecture, available operations, storage domains, and implementation details. For information about the Registry System that enables plugin registration, see [Registry System](#2.2).

## Architecture Overview

### Database System Components

The Database Plugin System consists of several key components that work together to provide a flexible storage solution.

```mermaid
graph TD
    subgraph "Client Code"
        client["Application Code"]
    end

    subgraph "Interface Layer"
        interface["IDatabaseInterface"]
        global_funcs["Global DB Functions\ngetDatabaseValue()\nsetDatabaseValue()\ndeleteDatabaseBatch()"]
    end

    subgraph "Plugin System"
        registry["Registry(database)"]
        db_plugin["DatabasePlugin Base Class"]
        rocksdb["RocksDB Plugin\n(kInternalDatabase)"]
        ephemeral["Ephemeral Plugin"]
        custom["Custom Database Plugins"]
    end

    client --> interface
    interface --> global_funcs
    global_funcs --> registry
    registry --> db_plugin
    db_plugin --> rocksdb
    db_plugin --> ephemeral
    db_plugin --> custom
```

Sources: [osquery/database/database.cpp:27-29](), [osquery/database/database.cpp:689-752]()

### Database Operation Flow

The following diagram shows the typical flow of a database operation, from the client code to the actual plugin implementation:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant GlobalFunc as "Global DB Functions"
    participant Registry as "Registry"
    participant Plugin as "Active DatabasePlugin"
    
    Client->>GlobalFunc: getDatabaseValue(domain, key)
    GlobalFunc->>Registry: call("database", request)
    Registry->>Plugin: get(domain, key)
    Plugin-->>Registry: value
    Registry-->>GlobalFunc: response
    GlobalFunc-->>Client: value
```

Sources: [osquery/database/database.cpp:278-308](), [osquery/database/database.cpp:125-219]()

## Database Domains

The Database Plugin System organizes data into separate domains, each serving a specific purpose. This domain-based organization helps maintain proper separation between different types of data.

```mermaid
graph TD
    db["osquery Database"] --> domains["Database Domains"]
    domains --> conf["kPersistentSettings\n(configurations)"]
    domains --> queries["kQueries\n(stored queries)"]
    domains --> events["kEvents\n(event data)"]
    domains --> carves["kCarves\n(file carving data)"]
    domains --> logs["kLogs\n(logging data)"]
    domains --> dist["kDistributedQueries\n(distributed queries)"]
    domains --> running["kDistributedRunningQueries\n(running distributed queries)"]
    domains --> perf["kQueryPerformance\n(query performance data)"]
```

The following table provides details on each domain:

| Domain Name | Purpose | Description |
|-------------|---------|-------------|
| kPersistentSettings | Configurations | Stores configuration settings that need to persist between restarts |
| kQueries | Stored Queries | Stores query definitions and related metadata |
| kEvents | Event Data | Stores data collected by event subscribers |
| kCarves | File Carves | Stores file carving data (retrieving files from the system) |
| kLogs | Logs | Stores logging data |
| kDistributedQueries | Distributed Queries | Stores queries received from a central management server |
| kDistributedRunningQueries | Running Distributed Queries | Tracks the state of currently running distributed queries |
| kQueryPerformance | Query Performance | Stores performance metrics for queries |

Sources: [osquery/database/database.cpp:43-50](), [osquery/database/database.cpp:57-64]()

## DatabasePlugin Interface

The `DatabasePlugin` class defines the interface that all database plugins must implement. It provides a set of methods for basic CRUD (Create, Read, Update, Delete) operations.

```mermaid
classDiagram
    class DatabasePlugin {
        +get(domain, key, value) Status
        +put(domain, key, value) Status
        +putBatch(domain, data) Status
        +remove(domain, key) Status
        +removeRange(domain, low, high) Status
        +scan(domain, keys, prefix, max) Status
        +setUp() Status
        +tearDown() Status
        +reset() Status
        +checkDB() bool
        +allowOpen() bool
        +checkingDB() bool
    }
    
    class IDatabaseInterface {
        +getDatabaseValue(domain, key, value) Status
        +getDatabaseValue(domain, key, int&) Status
        +setDatabaseValue(domain, key, value) Status
        +setDatabaseValue(domain, key, int) Status
        +setDatabaseBatch(domain, data) Status
        +deleteDatabaseValue(domain, key) Status
        +deleteDatabaseRange(domain, low, high) Status
        +scanDatabaseKeys(domain, keys, max) Status
        +scanDatabaseKeys(domain, keys, prefix, max) Status
    }
    
    DatabasePlugin <-- IDatabaseInterface
```

### Key Methods

| Method | Description |
|--------|-------------|
| `get(domain, key, value)` | Retrieves a value for a key in a specific domain |
| `put(domain, key, value)` | Sets a value for a key in a specific domain |
| `putBatch(domain, data)` | Sets multiple key-value pairs in a domain |
| `remove(domain, key)` | Removes a key-value pair from a domain |
| `removeRange(domain, low, high)` | Removes a range of key-value pairs |
| `scan(domain, keys, prefix, max)` | Retrieves keys with an optional prefix, up to max count |
| `setUp()` | Initializes the database plugin |
| `tearDown()` | Cleans up resources used by the plugin |
| `reset()` | Resets the database plugin (tearDown followed by setUp) |

Sources: [osquery/database/database.cpp:89-123]()

## Database Plugin Registration and Selection

The Database Plugin System uses osquery's Registry System to register and select plugins. The registry for database plugins is created using:

```
CREATE_REGISTRY(DatabasePlugin, "database");
```

During initialization, osquery selects a database plugin based on configuration:

```mermaid
flowchart TD
    start["initDatabasePlugin()"] --> disabled{"FLAGS_disable_database?"}
    disabled -->|Yes| ephemeral["Use 'ephemeral' Plugin"]
    disabled -->|No| rocks["Use 'rocksdb' Plugin\n(kInternalDatabase)"]
    ephemeral --> registry["Set Active Plugin via Registry"]
    rocks --> registry
    registry --> initialized["Set kDBInitialized = true"]
```

By default, osquery uses the RocksDB plugin (`kInternalDatabase`). If database persistence is disabled via the `--disable_database` flag, the ephemeral plugin is used instead.

Sources: [osquery/database/database.cpp:29](), [osquery/database/database.cpp:476-499]()

## Built-in Database Plugins

### RocksDB Plugin

The RocksDB plugin is the default internal database plugin used by osquery. It provides persistent storage using the RocksDB key-value store library. Data is stored in the location specified by the `--database_path` flag (default: `OSQUERY_DB_HOME/osquery.db`).

### Ephemeral Plugin

The Ephemeral plugin provides an in-memory database that does not persist data between restarts. It's used when the `--disable_database` flag is set, or during testing.

Sources: [osquery/database/database.cpp:42](), [osquery/database/database.cpp:482-483]()

## Database API Usage

The Database Plugin System provides a convenient API for accessing the database without directly interacting with plugins. This API consists of global functions defined in the `osquery` namespace.

### Core API Functions

```mermaid
graph TD
    db_api["Database API"]
    db_api --> get["getDatabaseValue()"]
    db_api --> set["setDatabaseValue()"]
    db_api --> set_batch["setDatabaseBatch()"]
    db_api --> delete["deleteDatabaseValue()"]
    db_api --> delete_range["deleteDatabaseRange()"]
    db_api --> scan["scanDatabaseKeys()"]
    db_api --> reset["resetDatabase()"]
    db_api --> dump["dumpDatabase()"]
```

### API Usage Examples

To retrieve a value from the database:

```cpp
std::string value;
Status status = getDatabaseValue("domain", "key", value);
if (status.ok()) {
  // Use value
}
```

To set a value in the database:

```cpp
Status status = setDatabaseValue("domain", "key", "value");
```

To set multiple values in the database:

```cpp
DatabaseStringValueList batch = {
  {"key1", "value1"},
  {"key2", "value2"}
};
Status status = setDatabaseBatch("domain", batch);
```

Sources: [osquery/database/database.cpp:278-308](), [osquery/database/database.cpp:321-356](), [osquery/database/database.cpp:407-447]()

## Database Interface

The `IDatabaseInterface` provides a cleaner, more object-oriented way to access the database. The implementation `OsqueryDatabase` wraps the global functions:

```mermaid
classDiagram
    class IDatabaseInterface {
        <<interface>>
        +getDatabaseValue(domain, key, value) Status
        +getDatabaseValue(domain, key, int&) Status
        +setDatabaseValue(domain, key, value) Status
        +setDatabaseValue(domain, key, int) Status
        +setDatabaseBatch(domain, data) Status
        +deleteDatabaseValue(domain, key) Status
        +deleteDatabaseRange(domain, low, high) Status
        +scanDatabaseKeys(domain, keys, max) Status
        +scanDatabaseKeys(domain, keys, prefix, max) Status
    }
    
    class OsqueryDatabase {
        +getDatabaseValue(domain, key, value) Status
        +getDatabaseValue(domain, key, int&) Status
        +setDatabaseValue(domain, key, value) Status
        +setDatabaseValue(domain, key, int) Status
        +setDatabaseBatch(domain, data) Status
        +deleteDatabaseValue(domain, key) Status
        +deleteDatabaseRange(domain, low, high) Status
        +scanDatabaseKeys(domain, keys, max) Status
        +scanDatabaseKeys(domain, keys, prefix, max) Status
    }
    
    IDatabaseInterface <|.. OsqueryDatabase
```

You can access the database interface using:

```cpp
IDatabaseInterface& db = getOsqueryDatabase();
std::string value;
db.getDatabaseValue("domain", "key", value);
```

Sources: [osquery/database/database.cpp:689-752]()

## Database Migration System

The Database Plugin System includes a migration mechanism to handle schema changes between osquery versions. Migrations are versioned and applied sequentially.

```mermaid
flowchart TD
    start["upgradeDatabase(to_version)"] --> get_current["Get Current DB Version"]
    get_current --> loop{"db_version != to_version?"}
    loop -->|Yes| switch["Switch on db_version"]
    switch --> v0["Migrate V0 to V1"]
    switch --> v1["Migrate V1 to V2"]
    switch --> other["Other Migrations"]
    v0 --> update["Update Version in DB"]
    v1 --> update
    other --> update
    update --> increment["Increment db_version"]
    increment --> loop
    loop -->|No| end["Return Success"]
```

Each migration performs specific changes to adapt the database schema or data format to a new version.

Sources: [osquery/database/database.cpp:548-687]()

## Integration with osquery Systems

The Database Plugin System integrates with several other osquery systems:

1. **Registry System**: The database plugins are registered through the Registry System, allowing for dynamic selection of database backends.

2. **Table System**: Some tables may use the database for storage or retrieval of persistent data.

3. **Events System**: Event data is stored in the `kEvents` domain of the database.

4. **Logger System**: Log data can be stored in the `kLogs` domain.

5. **Configuration System**: Configuration data is stored in the `kPersistentSettings` domain.

6. **Distributed Query System**: Distributed queries are stored in the `kDistributedQueries` domain.

This integration makes the Database Plugin System a critical component of osquery's architecture, providing persistent storage capabilities to many other systems.

Sources: [osquery/database/database.cpp:43-50](), [osquery/database/database.cpp:57-64]()

---

# Page: Extensions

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

# Page: Extension API

# Extension API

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



The Extension API in osquery provides a powerful mechanism for extending the functionality of osquery without modifying its core code. This page explains how to work with extensions, the underlying architecture, and how to create your own extensions to add custom functionality to osquery.

Extensions allow you to add custom tables, logger plugins, and config plugins to osquery through a separate process that communicates with the osquery process via a Thrift-based API. For more detailed information about writing extensions, see [SDK and Extensions](#5.2).

## Overview of Extensions

Extensions in osquery are separate processes that communicate with the main osquery process (daemon or shell) using [Apache Thrift](https://thrift.apache.org/) over an IPC channel. This separation provides several advantages:

1. Extensions can be written in any language that supports Thrift
2. Extensions can link against proprietary code without affecting osquery's license
3. Extensions are isolated, so a crash in an extension won't crash osquery
4. Extensions can be loaded and unloaded without restarting osquery

Each extension can register multiple plugins that implement various functionalities:

- **Table plugins**: Add new tables to osquery's SQL schema
- **Logger plugins**: Send logs to custom destinations
- **Config plugins**: Retrieve configurations from custom sources

Sources: [osquery/extensions/extensions.cpp](https://github.com/osquery/osquery/tree/master/osquery/extensions/extensions.cpp), [osquery/extensions/interface.h](https://github.com/osquery/osquery/tree/master/osquery/extensions/interface.h)

## Extension Architecture

```mermaid
graph TD
    subgraph "osquery Process"
        EM["ExtensionManager"]
        RP["Registry"]
        TM["Thrift Manager"]
        EM <--> RP
        EM <--> TM
    end
    
    subgraph "Extension Process 1"
        EP1["Extension"]
        TR1["Table Plugin(s)"]
        LP1["Logger Plugin(s)"]
        CP1["Config Plugin(s)"]
        EP1 --> TR1
        EP1 --> LP1
        EP1 --> CP1
    end
    
    subgraph "Extension Process 2"
        EP2["Extension"]
        TR2["Table Plugin(s)"]
        EP2 --> TR2
    end
    
    TM <-->|"Thrift over Socket"| EP1
    TM <-->|"Thrift over Socket"| EP2
    
    WD["Watcher Process"] --> |"monitors"| EP1
    WD --> |"monitors"| EP2
```

The Extension Manager within osquery is responsible for handling extension registration, communication, and management. Extensions connect to osquery through a socket path (defined by the `--extensions_socket` flag).

Sources: [osquery/extensions/interface.cpp](https://github.com/osquery/osquery/tree/master/osquery/extensions/interface.cpp), [osquery/core/watcher.cpp](https://github.com/osquery/osquery/tree/master/osquery/core/watcher.cpp)

## Extension Registration Process

```mermaid
sequenceDiagram
    participant E as Extension
    participant EM as ExtensionManager
    participant R as Registry
    
    E->>EM: registerExtension(ExtensionInfo, Registry)
    EM->>R: addBroadcast(uuid, registry)
    R-->>EM: Status
    EM->>E: UUID assigned
    
    loop Extension Lifecycle
        EM->>E: ping()
        E-->>EM: pong
    end
    
    E->>EM: deregisterExtension(uuid)
    EM->>R: removeBroadcast(uuid)
```

When an extension starts, it:

1. Connects to the extension socket
2. Registers itself with osquery, providing information about its plugins
3. Receives a unique UUID for identification
4. Responds to periodic ping checks from osquery
5. Deregisters when shutting down

The registration process includes a safety check for SDK compatibility, ensuring extensions are compatible with the running version of osquery.

Sources: [osquery/extensions/interface.cpp:109-153](https://github.com/osquery/osquery/tree/master/osquery/extensions/interface.cpp), [osquery/extensions/extensions.cpp:492-566](https://github.com/osquery/osquery/tree/master/osquery/extensions/extensions.cpp)

## Extension Monitoring

Osquery monitors extensions through the Watcher system, which:

1. Tracks resource usage of extensions (CPU, memory)
2. Restarts extensions that fail or exceed resource limits
3. Ensures extensions respond to health checks (pings)

The Watcher system creates a `WatcherRunner` that periodically checks the health of each extension and acts accordingly if issues are detected.

```mermaid
graph TD
    WP["Watcher Process"]
    WR["WatcherRunner"]
    EM["ExtensionManager"]
    
    subgraph "Extension Processes"
        EP1["Extension 1"]
        EP2["Extension 2"]
    end
    
    WP --> WR
    WR -->|"watchExtensions()"| EP1
    WR -->|"watchExtensions()"| EP2
    WR -->|"isChildSane()"| EP1
    WR -->|"isChildSane()"| EP2
    
    WR -->|"refresh()"| EM
    
    WR -.->|"stopChild() if unhealthy"| EP1
    WR -.->|"stopChild() if unhealthy"| EP2
    WR -.->|"createExtension() if failed"| EP1
    WR -.->|"createExtension() if failed"| EP2
```

The Watcher monitors both CPU utilization and memory usage of extensions. If an extension exceeds either limit, it will be restarted. The limits are configurable through the `--watchdog_memory_limit` and `--watchdog_utilization_limit` flags.

Sources: [osquery/core/watcher.cpp:210-234](https://github.com/osquery/osquery/tree/master/osquery/core/watcher.cpp), [osquery/core/watcher.cpp:360-397](https://github.com/osquery/osquery/tree/master/osquery/core/watcher.cpp), [osquery/core/watcher.cpp:606-649](https://github.com/osquery/osquery/tree/master/osquery/core/watcher.cpp)

## Auto-loading Extensions

Osquery can automatically load extensions at startup using the `--extensions_autoload` flag, which points to a file containing a list of extension paths:

```
/path/to/extension1.ext
/path/to/extension2.ext
```

When osquery starts, it will:

1. Read the extensions_autoload file
2. Verify each extension has safe permissions (owned by root/Administrator)
3. Start each extension as a separate process
4. Monitor the extensions for health and resource usage

You can also specify a directory in the autoload file, and osquery will load all valid extensions in that directory.

Sources: [osquery/extensions/extensions.cpp:379-472](https://github.com/osquery/osquery/tree/master/osquery/extensions/extensions.cpp), [docs/wiki/deployment/extensions.md](https://github.com/osquery/osquery/tree/master/docs/wiki/deployment/extensions.md)

## Extension Security Considerations

Extensions must adhere to strict security requirements:

1. Extension binaries must have secure permissions (owned by root/Administrator)
2. Extension binaries and their directories cannot be writable by non-privileged users
3. On Windows, inheritance must be disabled and explicit permissions set

This prevents privilege escalation through modification of extension binaries.

Additionally, extensions run with the same privileges as the osquery process, so they can access the same system resources. Care should be taken when writing extensions to avoid security vulnerabilities.

Sources: [docs/wiki/deployment/extensions.md:8-18](https://github.com/osquery/osquery/tree/master/docs/wiki/deployment/extensions.md)

## Extension Configuration

Extensions can be configured using various flags:

| Flag | Description | Default |
|------|-------------|---------|
| `--disable_extensions` | Disable extension API | `false` |
| `--extensions_socket` | Path to the extensions UNIX domain socket | `/var/osquery/osquery.em` (UNIX) or `\\.\pipe\shell.em` (Windows) |
| `--extensions_autoload` | Path to a list of auto-loaded extensions | `/etc/osquery/extensions.load` |
| `--extensions_timeout` | Seconds to wait for auto-loaded extensions to register | `3` |
| `--extensions_interval` | Seconds delay between extension connectivity checks | `3` |
| `--extensions_require` | Comma-delimited list of required extensions | `""` |
| `--enable_extensions_watchdog` | Enable resource limits for extensions | `false` |

These flags control how extensions are loaded, monitored, and interacted with by osquery.

Sources: [docs/wiki/installation/cli-flags.md:175-208](https://github.com/osquery/osquery/tree/master/docs/wiki/installation/cli-flags.md)

## Creating an Extension

Below is a simplified example of creating a C++ extension:

1. Include the necessary headers:
```cpp
#include <osquery/core/system.h>
#include <osquery/sdk/sdk.h>
#include <osquery/sql/dynamic_table_row.h>
```

2. Define a table plugin:
```cpp
class MyTablePlugin : public TablePlugin {
private:
  TableColumns columns() const override {
    return {
      std::make_tuple("example_text", TEXT_TYPE, ColumnOptions::DEFAULT),
      std::make_tuple("example_integer", INTEGER_TYPE, ColumnOptions::DEFAULT),
    };
  }

  TableRows generate(QueryContext& request) {
    TableRows results;
    auto r = make_table_row();
    r["example_text"] = "example";
    r["example_integer"] = INTEGER(1);
    results.push_back(std::move(r));
    return results;
  }
};
```

3. Register your plugin:
```cpp
REGISTER_EXTERNAL(MyTablePlugin, "table", "my_table");
```

4. Create the main function:
```cpp
int main(int argc, char* argv[]) {
  osquery::Initializer runner(argc, argv, ToolType::EXTENSION);
  auto status = startExtension("my_extension", "1.0.0");
  if (!status.ok()) {
    LOG(ERROR) << status.getMessage();
    runner.requestShutdown(status.getCode());
  }
  runner.waitForShutdown();
  return runner.shutdown(0);
}
```

When this extension is loaded, it will register a new table called `my_table` that can be queried like any other osquery table.

Sources: [osquery/extensions/interface.cpp:229-306](https://github.com/osquery/osquery/tree/master/osquery/extensions/interface.cpp), [docs/wiki/development/osquery-sdk.md:16-67](https://github.com/osquery/osquery/tree/master/docs/wiki/development/osquery-sdk.md)

## Using Extensions

Once an extension is loaded, you can interact with its tables and plugins like any other osquery functionality:

```sql
SELECT * FROM my_table;
```

Extensions should be located in appropriate directories with secure permissions:

- Linux: `/usr/lib/osquery/extensions/`
- macOS: `/var/osquery/extensions/`
- Windows: `C:\Program Files\osquery\extensions\`

Extensions can be loaded manually using the `--extensions_socket` and `--extension` flags, or automatically using the `--extensions_autoload` flag.

Sources: [docs/wiki/deployment/extensions.md](https://github.com/osquery/osquery/tree/master/docs/wiki/deployment/extensions.md)

## Extension API Reference

The core Extension API includes:

### ExtensionAPI
- `ping()`: Responds to health checks
- `call(registry, item, request, response)`: Routes plugin calls
- `shutdown()`: Gracefully shuts down the extension

### ExtensionManagerAPI
- `extensions()`: Returns a list of registered extensions
- `options()`: Returns osquery configuration options
- `registerExtension(info, registry, uuid)`: Registers an extension
- `deregisterExtension(uuid)`: Deregisters an extension
- `query(sql, qd)`: Executes SQL queries
- `getQueryColumns(sql, qd)`: Gets column information for a query

These interfaces form the foundation of the extension communication protocol.

Sources: [osquery/extensions/interface.h:52-206](https://github.com/osquery/osquery/tree/master/osquery/extensions/interface.h)

## Troubleshooting Extensions

Common issues with extensions include:

1. **Permission problems**: Ensure extension binaries have the correct ownership and permissions
2. **Socket communication errors**: Check socket path and ensure it's accessible
3. **Resource limits exceeded**: Extensions may be killed if they exceed CPU or memory limits
4. **Compatibility issues**: Ensure extension SDK version is compatible with osquery version

To debug extensions, check the osquery logs for error messages related to extensions, and ensure the extension process is running. You can also run the extension manually with the `-v` flag to get verbose output.

Sources: [osquery/extensions/extensions.cpp:215-302](https://github.com/osquery/osquery/tree/master/osquery/extensions/extensions.cpp)

---

# Page: Extension Management

# Extension Management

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



This page documents how osquery manages extensions, which are external processes that extend osquery's functionality. Extension management encompasses the loading, monitoring, and communication with extension processes. For information about developing extensions and the extension API, see [Extension API](#5.1).

## Overview

Extensions allow osquery to be extended with custom functionality without modifying the core codebase. The extension management system enables osquery to:

1. Automatically load and initialize extensions
2. Monitor extension health and status
3. Establish and maintain communication channels with extensions 
4. Handle extension registration/deregistration
5. Gracefully terminate extensions

Extensions run as separate processes that communicate with the osquery daemon or shell through a Thrift-based IPC mechanism. The watcher process monitors extensions to ensure they don't consume excessive resources, similar to how it manages worker processes.

## Extension Management Architecture

```mermaid
graph TD
    subgraph "Main osquery Process"
        EM["ExtensionManager"]
        WR["WatcherRunner"]
        W["Watcher"]
    end
    
    subgraph "Extension Processes"
        Ext1["Extension 1"]
        Ext2["Extension 2"]
        Ext3["Extension 3"]
    end
    
    W --> WR
    WR --> W
    WR -- "monitors, restarts if necessary" --> Ext1
    WR -- "monitors, restarts if necessary" --> Ext2
    WR -- "monitors, restarts if necessary" --> Ext3
    EM -- "communicates via Thrift" --> Ext1
    EM -- "communicates via Thrift" --> Ext2
    EM -- "communicates via Thrift" --> Ext3
    
    EM -. "registers plugins" .-> Registry["RegistryFactory"]
```

Sources: [osquery/core/watcher.h](), [osquery/extensions/extensions.cpp](), [osquery/extensions/interface.cpp](), [osquery/core/watcher.cpp]()

## Extension Loading

The extension loading process begins at osquery startup. The `Initializer::start()` method initializes the extension manager, which sets up the Thrift socket for extensions to connect to.

```mermaid
sequenceDiagram
    participant Initializer
    participant ExtensionManager
    participant Watcher
    participant WatcherRunner
    participant Extension
    
    Initializer->>ExtensionManager: startExtensionManager()
    Initializer->>Watcher: loadExtensions()
    Watcher->>Watcher: Read from extensions.load file
    WatcherRunner->>WatcherRunner: createExtension()
    WatcherRunner->>Extension: Launch process
    Extension->>ExtensionManager: registerExtension()
    ExtensionManager-->>Extension: Return UUID
    Extension->>Extension: Start serving Thrift API
```

Sources: [osquery/core/init.cpp:677-717](), [osquery/extensions/extensions.cpp:229-234](), [osquery/extensions/extensions.cpp:378-389](), [osquery/extensions/extensions.cpp:726-775]()

### Extension Loading Controls

Extensions loading is controlled by several command-line flags:

| Flag | Description | Default |
|------|-------------|---------|
| `--disable_extensions` | Disable extension API | `false` |
| `--extensions_socket` | Path to extensions UNIX domain socket | `OSQUERY_SOCKET/osquery.em` |
| `--extensions_autoload` | Path to a list of autoloaded extensions | `OSQUERY_HOME/extensions.load` |
| `--extensions_timeout` | Seconds to wait for autoloaded extensions to register | `3` |
| `--extensions_interval` | Seconds delay between extension connectivity checks | `3` |
| `--extensions_require` | Comma-separated list of required extensions | `""` |

Sources: [docs/wiki/installation/cli-flags.md:176-207](), [osquery/extensions/extensions.cpp:62-89]()

## Extension Autoloading

osquery can automatically load a list of extensions at startup. This is controlled by the `--extensions_autoload` flag, which points to a file containing a list of paths to extension executables:

```
/path/to/extension1.ext
/path/to/extension2.ext
```

The `loadExtensions()` function reads this file and returns a set of paths to valid extensions. The `Watcher` class then uses this information to start each extension as a separate process.

For security reasons, extension binaries undergo several validation checks before loading:
- The binary must exist and be executable
- The binary must have safe directory permissions 
- The binary must have appropriate file extensions (`.ext` on Linux/macOS, `.exe` or `.ext` on Windows)

Sources: [osquery/extensions/extensions.cpp:378-472](), [osquery/core/watcher.cpp:215-234]()

## Extension Monitoring

The `WatcherRunner` class is responsible for monitoring extensions. It periodically checks the health of each extension process and handles restarting crashed or unhealthy extensions.

### Extension Health Monitoring Process

```mermaid
flowchart TD
    A["WatcherRunner::watchExtensions()"] --> B["Check extension process status"]
    B -->|"Process still alive"| C["Check resource usage\nif --enable_extensions_watchdog"]
    B -->|"Process stopped"| E["Restart extension process"]
    C -->|"Resources OK"| D["Continue monitoring"]
    C -->|"Exceeds resource limits"| F["Stop extension process"]
    F --> E
    E --> D
```

Sources: [osquery/core/watcher.cpp:360-397](), [osquery/core/watcher.cpp:442-452]()

When an extension is deemed unhealthy (e.g., consuming too much CPU or memory), the watcher will:

1. Log a warning message
2. Stop the extension process 
3. Attempt to restart the extension after a delay

Extensions are checked for:
- Process status (alive/dead)
- Memory usage (if exceeding limits)
- CPU utilization (if exceeding limits)

## Extension Communication

osquery extensions communicate with the main osquery process using Thrift RPC over a UNIX domain socket (or named pipe on Windows).

```mermaid
graph TD
    subgraph "osquery Core"
        EM["ExtensionManagerInterface"]
        Reg["RegistryFactory"]
    end
    
    subgraph "Extension Process"
        EI["ExtensionInterface"]
        ER["ExtensionRunner"]
        EP["Extension Plugins"]
    end
    
    EM <--"registerExtension()"--> EI
    EM <--"call()"--> EI
    EM --"addBroadcast()"--> Reg
    EI --"registers"--> EP
    ER --"serves Thrift API"--> EI
```

Sources: [osquery/extensions/interface.cpp:109-153](), [osquery/extensions/interface.cpp:264-286]()

### Extension Registration

When an extension starts, it must register with the extension manager:

1. The extension calls `registerExtension()` with its info and registry routes
2. The extension manager checks for duplicates and compatibility
3. If acceptable, the extension is assigned a unique UUID
4. The extension manager adds the extension's routes to the registry
5. The extension begins serving its Thrift API on a socket named with its UUID

When extensions are registered, they receive a copy of osquery's configuration options, allowing them to align their behavior with the core process.

Sources: [osquery/extensions/interface.cpp:109-153](), [osquery/extensions/extensions.cpp:494-566]()

## Extension Termination

Extensions can be terminated in several ways:

1. The extension process decides to shut down
2. The watcher detects the extension is unhealthy and stops it
3. The main osquery process shuts down

When the extension manager is stopped, it attempts to gracefully shut down all running extensions:

```mermaid
sequenceDiagram
    participant WR as WatcherRunner
    participant Ext as Extension
    participant EM as ExtensionManager
    
    Note over WR: Shutdown requested
    WR->>Ext: stopChild()
    Ext->>Ext: Graceful shutdown with timeout
    Note over Ext: If graceful shutdown fails
    WR->>Ext: kill() forcefully
    EM->>EM: deregisterExtension()
    Note over EM: Remove from registry
```

Sources: [osquery/core/watcher.cpp:328-358](), [osquery/core/watcher.cpp:442-475]()

The `stopChild()` method first attempts a graceful shutdown, giving the extension process time to clean up resources. If the extension doesn't exit within the timeout period (controlled by the `--watchdog_forced_shutdown_delay` flag), it is forcefully terminated.

## Extension Resource Limits

Extensions can be subject to the same resource limits as the worker process if the `--enable_extensions_watchdog` flag is set to true. The limits include:

| Limit Type | Purpose | Default |
|------------|---------|---------|
| Memory limit | Maximum MB an extension can privately allocate | 200MB |
| CPU utilization | Maximum % of CPU time an extension can use | 10% |
| Latency limit | Time extension can exceed CPU limit | 12 seconds |

These limits help prevent extensions from consuming excessive system resources. When an extension exceeds these limits, it is killed and restarted.

Sources: [osquery/core/watcher.cpp:73-93](), [osquery/core/watcher.cpp:548-564](), [docs/wiki/installation/cli-flags.md:135-139]()

## Additional Extension Management Features

### Required Extensions

The `--extensions_require` flag allows you to specify a comma-separated list of extension names that must be loaded before osquery starts. If any of these extensions fail to load, osquery will exit.

### Extension Socket Location

By default, extensions connect to a socket at `OSQUERY_SOCKET/osquery.em`. For the interactive shell, a socket is created in the user's home directory to avoid permission issues. The socket path can be customized using the `--extensions_socket` flag.

### Extension Default Indexing

The `--extensions_default_index` flag enables INDEX constraints on all extension table columns, providing backwards compatibility for extensions that don't correctly define indexes in column options.

Sources: [docs/wiki/installation/cli-flags.md:201-207](), [osquery/extensions/extensions.cpp:355-376]()

## Common Extension Management Issues

### Permission Issues

For security reasons, osquery requires extension binaries to have specific permissions:
- Extensions must be owned by root/Administrator
- Extensions directories should not allow write access by non-privileged users

If permissions are incorrect, osquery will log a warning and refuse to load the extension.

### Socket Path Length Issues

On some systems, there may be limitations on the length of the socket path. If you encounter issues with extensions not connecting, try using a shorter path with the `--extensions_socket` flag.

### Resource Limit Issues

If extensions are being killed frequently due to resource limits, you can adjust the limits with the following flags:
- `--watchdog_memory_limit`
- `--watchdog_utilization_limit`
- `--watchdog_latency_limit`

Alternatively, you can disable extension resource monitoring with `--enable_extensions_watchdog=false`.

Sources: [docs/wiki/installation/cli-flags.md:81-145](), [docs/wiki/deployment/extensions.md:8-18]()

---

# Page: Command-line Tools

# Command-line Tools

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
- [osquery/devtools/printer.cpp](osquery/devtools/printer.cpp)
- [osquery/devtools/shell.cpp](osquery/devtools/shell.cpp)
- [tools/deployment/osquery.example.conf](tools/deployment/osquery.example.conf)

</details>



This page documents the command-line tools provided by osquery and their usage. The two primary tools are `osqueryi` (interactive shell) and `osqueryd` (daemon), which allow you to interactively query data or schedule persistent monitoring, respectively. For information about specific CLI flags that can be used with these tools, see [Command-line Flags](#6.3).

## Overview of osquery Command-line Tools

Osquery provides two main command-line utilities:

1. **osqueryi** - An interactive shell for running ad-hoc SQL queries against system data
2. **osqueryd** - A daemon service for scheduling queries and monitoring systems continuously

These tools share the same core code but serve different purposes in the osquery ecosystem.

```mermaid
graph TB
    subgraph "osquery Command-line Tools"
        osqueryi["osqueryi Shell"]
        osqueryd["osqueryd Daemon"]
    end
    
    subgraph "Core Systems"
        registry["Registry System"]
        tables["Virtual Tables"]
        sqlite["SQLite Engine"]
        extensions["Extensions System"]
        logger["Logging System"]
    end
    
    osqueryi --> sqlite
    osqueryi --> tables
    osqueryi --> registry
    osqueryi --> extensions
    
    osqueryd --> sqlite
    osqueryd --> tables
    osqueryd --> registry
    osqueryd --> extensions
    osqueryd --> logger
    
    config["Config System"] --- osqueryd
    scheduler["Scheduler"] --- osqueryd
    watchdog["Watchdog System"] --- osqueryd
```

Sources: [osquery/devtools/shell.cpp:12-118](). [docs/wiki/installation/cli-flags.md:1-15]().

## osqueryi (Interactive Shell)

The `osqueryi` tool provides an interactive SQL shell for querying system information. It's designed for ad-hoc exploration and doesn't require a persistent daemon or elevated privileges for most operations (though some tables may require administrator access).

### Usage

Basic usage:

```
osqueryi [FLAGS] [QUERY]
```

You can execute a query directly from the command line:

```
osqueryi "SELECT * FROM processes LIMIT 5"
```

Or start an interactive shell:

```
osqueryi
```

### Interactive Shell Commands

The osqueryi shell provides meta-commands (prefixed with a dot) to help navigate tables and schema:

| Command | Description |
|---------|-------------|
| `.help` | Display help information about available commands |
| `.tables` | List all available tables |
| `.schema [table]` | Show schema for a specific table or all tables |
| `.all [table]` | Select all from a table |
| `.exit` | Exit the shell |
| `.mode [MODE]` | Set the output mode (csv, pretty, etc.) |
| `.headers [ON/OFF]` | Enable/disable column headers |

### Output Formats

The shell supports multiple output formats:

| Format | Flag | Description |
|--------|------|-------------|
| Pretty | `--pretty` (default) | Formatted tabular output |
| JSON | `--json` | JSON format for machine parsing |
| JSON Pretty | `--json_pretty` | Indented JSON for readability |
| CSV | `--csv` | Comma-separated values |
| Line | `--line` | One field=value pair per line |
| List | `--list` | Values separated by custom delimiter |

```mermaid
sequenceDiagram
    participant User
    participant osqueryi as "osqueryi Shell"
    participant SQLEngine as "SQLite Engine"
    participant VTables as "Virtual Tables"
    participant OS as "Operating System"
    
    User->>osqueryi: Enters SQL query
    osqueryi->>SQLEngine: Parses and forwards query
    SQLEngine->>VTables: Accesses relevant tables
    VTables->>OS: Collects system data
    OS->>VTables: Returns data
    VTables->>SQLEngine: Returns rows
    SQLEngine->>osqueryi: Returns result set
    osqueryi->>User: Displays formatted results
```

Sources: [osquery/devtools/shell.cpp:87-117](). [osquery/devtools/printer.cpp:11-172]().

## osqueryd (Daemon)

The `osqueryd` tool runs as a background service/daemon to continuously monitor the system. It executes scheduled queries defined in a configuration file and logs changes to the state over time.

### Usage

Basic usage:

```
osqueryd [FLAGS]
```

Common usage pattern:

```
osqueryd --flagfile=/etc/osquery/osquery.flags --config_path=/etc/osquery/osquery.conf
```

### Running as a Service

On Linux, osqueryd is typically run as a systemd service or init.d script. On macOS, it's managed as a LaunchDaemon, and on Windows, it can be installed as a Windows service.

To install as a Windows service:

```
osqueryd --install
```

### Configuration

The daemon reads its configuration from a JSON file (by default `/etc/osquery/osquery.conf` on Linux, `/var/osquery/osquery.conf` on macOS, and `C:\Program Files\osquery\osquery.conf` on Windows).

The configuration defines:
- Scheduled queries
- Query packs
- Options and flags
- File integrity monitoring paths
- Decorators

```mermaid
graph TD
    subgraph "osqueryd Daemon Architecture"
        config["Configuration Loading"] --> scheduler["Query Scheduler"]
        config --> extensions["Extensions Manager"]
        config --> logger["Logger Plugin"]
        
        scheduler --> query["Query Execution"]
        query --> diff["Differential Results"]
        diff --> logger
        
        extensions --> tables["Custom Tables"]
        
        watchdog["Watchdog Process"] --> worker["Worker Process"]
        worker --> scheduler
        worker --> query
    end
    
    subgraph "Input/Output"
        configFile["Configuration File"] --> config
        logger --> logFiles["Log Files/Outputs"]
    end
```

Sources: [docs/wiki/deployment/configuration.md:1-43](). [docs/wiki/installation/cli-flags.md:71-93]().

## Extensions and Plugins

Both command-line tools support extensions, which are separate processes that communicate with osquery via a Thrift API to extend functionality.

### Loading Extensions

Extensions can be loaded manually:

```
osqueryi --extension=/path/to/extension.ext
```

Or automatically by the daemon:

```
osqueryd --extensions_autoload=/etc/osquery/extensions.load
```

The extensions system allows for:
- Custom tables
- Custom logger plugins
- Custom config plugins
- Custom distributed query plugins

```mermaid
graph LR
    subgraph "osquery Process"
        osquery["osqueryi/osqueryd"]
        registry["Registry System"]
    end
    
    subgraph "Extension Process"
        extension["Extension"]
        tables["Custom Tables"]
        logger["Custom Logger"]
        config["Custom Config"]
    end
    
    osquery <-->|"Thrift IPC"| extension
    extension --> tables
    extension --> logger
    extension --> config
    
    registry <--> osquery
```

Sources: [docs/wiki/deployment/extensions.md:1-38](). [docs/wiki/development/osquery-sdk.md:9-126]().

## Common Command-line Flags

Both `osqueryi` and `osqueryd` share many command-line flags, though some are specific to one tool or the other.

### Core Flags

| Flag | Description |
|------|-------------|
| `--flagfile` | Path to a file containing flags |
| `--config_path` | Path to config file |
| `--database_path` | Path to the backing store |
| `--extensions_socket` | Path to extensions socket |
| `--disable_extensions` | Disable extensions functionality |
| `--verbose` | Enable verbose logging |

### osqueryi-Specific Flags

| Flag | Description |
|------|-------------|
| `--json` | Set output mode to JSON |
| `--csv` | Set output mode to CSV |
| `--line` | Set output mode to line format |
| `--pretty` | Set output mode to pretty format |
| `--header` | Enable/disable column headers |
| `--connect` | Connect to an extension socket |

### osqueryd-Specific Flags

| Flag | Description |
|------|-------------|
| `--force` | Force osqueryd to kill previously-running daemons |
| `--pidfile` | Path to the pidfile |
| `--disable_watchdog` | Disable the watchdog process |
| `--schedule_splay_percent` | Percent to splay scheduled queries |
| `--logger_path` | Path for logs storage |
| `--disable_logging` | Disable logging |

Sources: [docs/wiki/installation/cli-flags.md:19-437](). [osquery/devtools/shell.cpp:60-85]().

## Use Cases and Examples

### Interactive Exploration with osqueryi

```
# List all available tables
osqueryi --line .tables

# Show schema for a specific table
osqueryi --json "PRAGMA table_info(processes)"

# Count processes by user
osqueryi "SELECT username, COUNT(*) FROM processes GROUP BY username"

# Export results to CSV
osqueryi --csv "SELECT * FROM users" > users.csv
```

### Scheduled Monitoring with osqueryd

A simple osquery configuration file for scheduled monitoring:

```json
{
  "schedule": {
    "process_monitoring": {
      "query": "SELECT pid, name, path, cmdline FROM processes",
      "interval": 60
    },
    "user_logins": {
      "query": "SELECT * FROM last",
      "interval": 300
    }
  },
  "options": {
    "schedule_splay_percent": 10
  }
}
```

Run with:

```
osqueryd --config_path=/path/to/config.json --logger_path=/var/log/osquery
```

Sources: [tools/deployment/osquery.example.conf:1-112](). [docs/wiki/deployment/logging.md:1-150]().

## Logging and Results

Both tools generate logs in different ways:

- **osqueryi** typically outputs results directly to the console
- **osqueryd** logs query results and status messages to files or other configured outputs

### Log Types

1. **Status logs**: INFO/WARNING/ERROR messages about osquery operations
2. **Query results**: Results from scheduled queries showing changes over time

Results can be in either:
1. **Event format**: One record per line with action (added/removed)
2. **Batch format**: Groups of added/removed records in a single log line
3. **Snapshot format**: Complete point-in-time results

Sources: [docs/wiki/deployment/logging.md:1-268](). [docs/wiki/installation/cli-flags.md:448-572]().

## Conclusion

The osquery command-line tools provide flexible ways to interact with system data through SQL. The `osqueryi` shell is perfect for ad-hoc investigation and debugging, while the `osqueryd` daemon enables ongoing monitoring and alerting. Both tools share the same underlying architecture but serve different use cases in the security and systems management workflow.

For more detailed information about specific aspects of osquery, refer to:
- [Configuration details](#4.1) for more information about configuring osqueryd
- [Logging options](#4.3) for details on collecting and aggregating logs
- [Extensions system](#5) for extending osquery functionality

---

# Page: osqueryi Shell

# osqueryi Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/devtools/printer.cpp](osquery/devtools/printer.cpp)
- [osquery/devtools/shell.cpp](osquery/devtools/shell.cpp)

</details>



The osqueryi shell is an interactive command-line interface for osquery that enables users to execute SQL queries against operating system data. It provides a SQLite-like shell experience but with access to virtual tables that represent system information rather than traditional database data. For information about the background daemon that runs scheduled queries, see [osqueryd Daemon](#6.2).

## Overview

The osqueryi shell allows users to:

- Run ad-hoc SQL queries against the operating system
- Explore available tables and their schemas
- Format results in various ways (pretty print, CSV, line, list)
- Connect to osquery extensions
- Run queries from predefined packs

Sources: [osquery/devtools/shell.cpp:1834-1933]()

## Shell Architecture and Operation

The osqueryi shell is built on top of SQLite's shell mechanism but has been heavily modified to work with osquery's virtual table system. When launched, it creates an in-memory SQLite database and registers all of osquery's virtual tables.

```mermaid
flowchart TD
    subgraph "User Interface"
        User["User Input"]
        Output["Shell Output"]
    end
    
    subgraph "Shell Processing"
        Parser["Command Parser"]
        MetaHandler["Meta Command Handler"]
        QueryProcessor["Query Processor"]
        FormatEngine["Output Formatter"]
    end
    
    subgraph "Core Systems"
        VTables["Virtual Tables"]
        Registry["Registry System"]
        SQLiteEngine["SQLite Engine"]
    end
    
    User -->|"Inputs command"| Parser
    Parser -->|"Meta command (.command)"| MetaHandler
    Parser -->|"SQL query"| QueryProcessor
    
    QueryProcessor -->|"Execute query"| SQLiteEngine
    SQLiteEngine -->|"Access tables"| VTables
    VTables -->|"Register plugins"| Registry
    
    QueryProcessor -->|"Results"| FormatEngine
    MetaHandler -->|"Command output"| FormatEngine
    FormatEngine --> Output
```

Sources: [osquery/devtools/shell.cpp:1615-1752](), [osquery/devtools/shell.cpp:896-1034]()

## Shell Startup and Initialization

When osqueryi starts, it performs the following initialization steps:

1. Initializes the callback data structure with default values
2. Sets up the output modes and formatting options (defaults to pretty print)
3. Configures the SQLite environment
4. Sets up the command prompt
5. Connects to extensions if specified
6. Loads command history (if interactive)
7. Registers table completion callbacks

```mermaid
sequenceDiagram
    participant User
    participant OsqueryiShell as "osqueryi Shell"
    participant SQLite as "SQLite Engine"
    participant VirtualTables as "Virtual Table System"
    participant Registry as "Registry System"
    
    User->>OsqueryiShell: Start shell
    OsqueryiShell->>OsqueryiShell: Initialize callback data
    OsqueryiShell->>OsqueryiShell: Set up output mode
    OsqueryiShell->>SQLite: Configure SQLite
    OsqueryiShell->>OsqueryiShell: Configure command prompt
    OsqueryiShell->>Registry: Load virtual tables
    
    alt Connect to extension
        OsqueryiShell->>OsqueryiShell: Connect to extension socket
    end
    
    alt Interactive mode
        OsqueryiShell->>OsqueryiShell: Load history file
        OsqueryiShell->>OsqueryiShell: Set up tab completion
        OsqueryiShell->>User: Display welcome message
        loop Interactive session
            User->>OsqueryiShell: Enter command
            OsqueryiShell->>OsqueryiShell: Process input
            OsqueryiShell->>User: Display result
        end
    else Non-interactive mode
        OsqueryiShell->>OsqueryiShell: Execute from file/stdin
        OsqueryiShell->>User: Exit
    end
```

Sources: [osquery/devtools/shell.cpp:1757-1780](), [osquery/devtools/shell.cpp:1834-1933]()

## Command Processing

The osqueryi shell processes two types of input:

1. **Meta commands** - Starting with a dot (`.`) character, these control shell behavior
2. **SQL queries** - Standard SQL queries executed against osquery's virtual tables

### Meta Commands

Meta commands provide shell control and utility functions. Here are the key meta commands:

| Command | Description |
|---------|-------------|
| `.all [TABLE]` | Select all from a table |
| `.bail ON\|OFF` | Stop after hitting an error |
| `.connect PATH` | Connect to an osquery extension socket |
| `.disconnect` | Disconnect from a connected extension socket |
| `.echo ON\|OFF` | Turn command echo on or off |
| `.exit` | Exit the program |
| `.features` | List osquery's features and their statuses |
| `.headers ON\|OFF` | Turn display of headers on or off |
| `.help` | Show help message |
| `.mode MODE` | Set output mode (csv, column, line, list, pretty) |
| `.nullvalue STR` | Use STRING in place of NULL values |
| `.schema [TABLE]` | Show the CREATE statements |
| `.tables [TABLE]` | List names of tables |
| `.types [SQL]` | Show result of getQueryColumns for the given query |
| `.timer ON\|OFF` | Turn the CPU timer measurement on or off |

Sources: [osquery/devtools/shell.cpp:88-117](), [osquery/devtools/shell.cpp:1350-1548]()

### Query Processing Flow

When a user enters a SQL query, the following process occurs:

```mermaid
flowchart TD
    Input["User Input"]
    Parse["Parse Input"]
    Execute["Execute Query"]
    Format["Format Results"]
    Display["Display Results"]
    
    Input --> Parse
    Parse -->|"SQL Query"| Execute
    Execute --> Format
    Format --> Display
    
    subgraph "Query Execution"
        QueryPrep["Prepare Query"]
        Step["Step Through Results"]
        Callback["Invoke Callback"]
    end
    
    Execute --> QueryPrep
    QueryPrep --> Step
    Step -->|"For each row"| Callback
    Callback --> Step
    
    subgraph "Output Formatting"
        Mode{"Output Mode"}
        Pretty["Pretty Print"]
        CSV["CSV Format"]
        Line["Line Format"]
        List["List Format"]
        Column["Column Format"]
    end
    
    Format --> Mode
    Mode -->|"MODE_Pretty"| Pretty
    Mode -->|"MODE_Csv"| CSV
    Mode -->|"MODE_Line"| Line
    Mode -->|"MODE_List"| List
    Mode -->|"MODE_Column"| Column
```

Sources: [osquery/devtools/shell.cpp:896-1034](), [osquery/devtools/shell.cpp:550-744]()

## Output Formats

The osqueryi shell supports various output formats, controlled by the `.mode` command or command-line flags:

### Pretty Print (Default)

The default output format, which displays results in a nicely formatted table with borders. This mode is optimized for human readability.

```
+-------+------+
| name  | age  |
+-------+------+
| Alice | 25   |
| Bob   | 30   |
+-------+------+
```

### CSV Mode

Outputs results in comma-separated values format, suitable for importing into spreadsheets or other data tools.

```
name,age
Alice,25
Bob,30
```

### Line Mode

Displays each column on a separate line, with records separated by a blank line.

```
name = Alice
age = 25

name = Bob
age = 30
```

### List Mode

Shows results with each record on one line, using the separator character (default `|`) between fields.

```
Alice|25
Bob|30
```

### Column Mode

Displays results in fixed-width columns.

```
name     age  
-------- ----
Alice    25  
Bob      30  
```

Sources: [osquery/devtools/shell.cpp:122-137](), [osquery/devtools/printer.cpp:112-132](), [osquery/devtools/shell.cpp:58-68]()

## Interactive Features

The osqueryi shell includes several features to enhance the interactive experience:

### Command History

The shell maintains a command history that persists between sessions, stored in the `.history` file in the osquery home directory. Users can navigate through previous commands using the up and down arrow keys.

### Tab Completion

When typing table names, the shell provides tab completion to assist in discovering and using available tables.

### Color Prompt

In terminals that support it, the shell displays a colored prompt to enhance the user experience.

```
osquery> (in color when supported)
```

Sources: [osquery/devtools/shell.cpp:1915-1917](), [osquery/devtools/shell.cpp:1784-1891]()

## Special Usage Modes

### Running a Single Query

The shell can execute a single query and exit by passing the query as a command-line argument:

```
osqueryi "SELECT * FROM processes LIMIT 5"
```

### Running a Pack

Osquery packs (collections of queries) can be run directly from the shell:

```
osqueryi --pack=performance
```

### Connecting to Extensions

The shell can connect to osquery extensions to access additional tables:

```
osqueryi --connect=/path/to/extension.sock
```

Once connected, the shell prompt changes to indicate the connection:

```
[*]osquery>
```

Sources: [osquery/devtools/shell.cpp:1874-1884](), [osquery/devtools/shell.cpp:283-306]()

## Implementation Details

### Shell Callback System

The core of the result processing in osqueryi is the shell callback function, which handles different output formats and displays query results. The callback function is invoked for each row of results.

### Result Formatting

The formatting engine in the shell converts query results into the selected output format. For the pretty print format, it:

1. Calculates the maximum width needed for each column
2. Generates headers and separators with appropriate spacing
3. Formats each row according to the calculated widths

### Remote Query Execution

When connected to an extension, the shell executes queries remotely through the extension socket using Thrift IPC.

Sources: [osquery/devtools/shell.cpp:550-744](), [osquery/devtools/shell.cpp:829-885]()

## Usage Examples

### Basic Table Listing

```
osquery> .tables
=> processes
=> users
=> os_version
...
```

### Querying System Information

```
osquery> SELECT * FROM os_version;
+-------------+--------+-------+-------+---------------+
| name        | version| major | minor | patch         |
+-------------+--------+-------+-------+---------------+
| Ubuntu      | 20.04  | 20    | 4     | 0             |
+-------------+--------+-------+-------+---------------+
```

### Changing Output Format

```
osquery> .mode csv
osquery> SELECT name, pid FROM processes LIMIT 3;
name,pid
systemd,1
kthreadd,2
rcu_gp,3
```

### Schema Exploration

```
osquery> .schema processes
CREATE TABLE processes(
  pid INTEGER,
  name TEXT,
  path TEXT,
  cmdline TEXT,
  state TEXT,
  ...
);
```

Sources: [osquery/devtools/shell.cpp:1170-1233]()

## Conclusion

The osqueryi shell provides a powerful, interactive interface for querying operating system information using SQL. With its combination of SQLite-like syntax, flexible output formats, and interactive features, it's an essential tool for both exploring the capabilities of osquery and for performing ad-hoc system analysis.

---

# Page: osqueryd Daemon

# osqueryd Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/config/config.cpp](osquery/config/config.cpp)
- [osquery/config/packs.cpp](osquery/config/packs.cpp)
- [osquery/config/tests/config_tests.cpp](osquery/config/tests/config_tests.cpp)
- [osquery/core/init.cpp](osquery/core/init.cpp)
- [osquery/core/system.cpp](osquery/core/system.cpp)
- [osquery/core/tests/watcher_tests.cpp](osquery/core/tests/watcher_tests.cpp)
- [osquery/core/watcher.cpp](osquery/core/watcher.cpp)
- [osquery/core/watcher.h](osquery/core/watcher.h)
- [osquery/dispatcher/scheduler.cpp](osquery/dispatcher/scheduler.cpp)
- [osquery/extensions/extensions.cpp](osquery/extensions/extensions.cpp)
- [osquery/extensions/interface.cpp](osquery/extensions/interface.cpp)
- [osquery/extensions/interface.h](osquery/extensions/interface.h)
- [osquery/tables/utility/osquery.cpp](osquery/tables/utility/osquery.cpp)
- [osquery/utils/info/platform_type.h](osquery/utils/info/platform_type.h)
- [specs/utility/osquery_info.table](specs/utility/osquery_info.table)
- [specs/utility/osquery_packs.table](specs/utility/osquery_packs.table)

</details>



This document provides a detailed explanation of the osquery daemon (`osqueryd`), which is the persistent background service implementation of osquery. The daemon provides scheduled querying and monitoring capabilities while managing resources through a watchdog process. For information about using osquery interactively, see the [osqueryi Shell](#6.1).

## Overview

`osqueryd` is the long-running background service that enables scheduled queries, continuous monitoring, and logging of operating system data. Unlike the interactive shell, the daemon is designed to run continuously, collect data based on configured schedules, and send results to configured logger plugins.

```mermaid
graph TD
    subgraph "osqueryd Architecture"
        osqueryd["osqueryd Process"]
        watcher["Watcher Process"]
        worker["Worker Process"]
        ext_manager["Extension Manager"]
        ext1["Extension 1"]
        ext2["Extension 2"]
        config["Config System"]
        scheduler["Scheduler System"]
        logger["Logger System"]
        registry["Registry System"]
        
        osqueryd --> watcher
        watcher --> worker
        watcher --> ext1
        watcher --> ext2
        worker --> ext_manager
        worker --> config
        worker --> scheduler
        worker --> logger
        worker --> registry
        ext_manager --- ext1
        ext_manager --- ext2
    end
```

Sources: [osquery/core/watcher.cpp](https://github.com/osquery/osquery/blob/master/osquery/core/watcher.cpp), [osquery/core/init.cpp](https://github.com/osquery/osquery/blob/master/osquery/core/init.cpp)

## Process Model

The osquery daemon employs a multi-process architecture designed for stability and resource management:

1. **Watcher Process**: The parent process that monitors the worker and extensions
2. **Worker Process**: Performs the actual query execution and data collection
3. **Extension Processes**: Optional external processes that extend osquery's functionality

```mermaid
sequenceDiagram
    participant User as "User/System"
    participant Watcher as "Watcher Process"
    participant Worker as "Worker Process"
    participant Extensions as "Extension Processes"
    
    User->>Watcher: Start osqueryd
    Watcher->>Worker: Launch worker
    Watcher->>Extensions: Load extensions
    
    loop Monitoring
        Watcher->>Worker: Monitor resources
        Watcher->>Extensions: Monitor resources
        
        alt Resource limits exceeded
            Watcher->>Worker: Terminate & restart
        end
        
        alt Extension failure
            Watcher->>Extensions: Terminate & restart
        end
    end
    
    Worker->>Worker: Execute scheduled queries
    Worker->>Extensions: Request registry data
    Extensions->>Worker: Return data
```

Sources: [osquery/core/watcher.cpp:226-325](https://github.com/osquery/osquery/blob/master/osquery/core/watcher.cpp), [osquery/core/init.cpp:474-528](https://github.com/osquery/osquery/blob/master/osquery/core/init.cpp)

### Watcher Process

The watcher is responsible for:

1. Starting the worker process
2. Loading and starting extensions
3. Monitoring resource usage of both worker and extensions
4. Restarting worker or extensions if they exceed resource limits
5. Managing the lifecycle of all child processes

```mermaid
flowchart TD
    A["Watcher Start"] --> B["Initialize"]
    B --> C["Create Worker Process"]
    C --> D["Load Extensions"]
    D --> E["Monitor Worker & Extensions"]
    
    E -->|"Resource Limits Exceeded"| F["Terminate Process"]
    F --> G["Wait for Respawn Delay"]
    G --> H["Restart Process"]
    H --> E
    
    E -->|"Shutdown Requested"| I["Terminate All Processes"]
    I --> J["Exit"]
```

Sources: [osquery/core/watcher.cpp:226-325](https://github.com/osquery/osquery/blob/master/osquery/core/watcher.cpp), [osquery/core/watcher.h:66-219](https://github.com/osquery/osquery/blob/master/osquery/core/watcher.h)

### Worker Process

The worker process is the main osquery process that:

1. Initializes the configuration system
2. Loads and configures all plugins
3. Sets up the query scheduler
4. Handles extension registration
5. Executes scheduled queries

The worker is intentionally separated from the watcher to allow for fault isolation and resource constraint enforcement.

Sources: [osquery/core/init.cpp:602-615](https://github.com/osquery/osquery/blob/master/osquery/core/init.cpp)

## Initialization and Configuration

When `osqueryd` starts, it goes through the following initialization process:

1. Parse command-line flags
2. Initialize the registry system
3. Set up the database plugin
4. Start the extension manager
5. Configure the core plugin systems
6. Load configuration
7. Initialize the logger plugin
8. Set up the watchdog process (if enabled)
9. Start the scheduler

```mermaid
flowchart TD
    A["Start osqueryd"] --> B["Parse Flags"]
    B --> C["Initialize Registry"]
    C --> D["Set Up Database"]
    D --> E["Start Extension Manager"]
    E --> F["Load Config"]
    F --> G["Initialize Logger"]
    G --> H["Setup Watchdog?"]
    
    H -->|"Yes"| I["Start Watcher Process"]
    I --> J["Watcher Creates Worker"]
    
    H -->|"No"| K["Run as Single Process"]
    
    J --> L["Initialize Scheduler"]
    K --> L
    L --> M["Begin Query Execution"]
```

Sources: [osquery/core/init.cpp:257-426](https://github.com/osquery/osquery/blob/master/osquery/core/init.cpp), [osquery/core/init.cpp:675-815](https://github.com/osquery/osquery/blob/master/osquery/core/init.cpp)

### Command Line Flags

The daemon accepts numerous command-line flags to control its behavior. Key flags include:

| Flag | Description | Default |
|------|-------------|---------|
| `--disable_watchdog` | Disable the watchdog process | false |
| `--watchdog_level` | Resource limit level (0=normal, 1=restrictive, -1=off) | 0 |
| `--config_plugin` | Config plugin name | filesystem |
| `--logger_plugin` | Logger plugin name | filesystem |
| `--schedule_timeout` | Limit the schedule to a duration in seconds | 0 (no limit) |
| `--schedule_interval` | Seconds between scheduled query executions | 3600 |
| `--extensions_socket` | Path to the extensions socket | /var/osquery/osquery.em |
| `--pidfile` | Path to the daemon pidfile mutex | /var/osquery/osquery.pidfile |
| `--daemonize` | Run as a daemon (fork) | false |

Sources: [osquery/core/init.cpp:127-149](https://github.com/osquery/osquery/blob/master/osquery/core/init.cpp), [osquery/core/watcher.cpp:99-140](https://github.com/osquery/osquery/blob/master/osquery/core/watcher.cpp)

## Scheduled Query System

The scheduler is a core component of the osquery daemon that manages and executes queries at defined intervals. It is implemented as a dispatcher service thread that:

1. Loads scheduled queries from the configuration
2. Applies splay (randomized delay) to query execution times
3. Executes queries at their scheduled intervals
4. Processes and logs differential results
5. Tracks performance statistics for each query

```mermaid
flowchart LR
    A["Scheduler Start"] --> B["Load Scheduled Queries"]
    B --> C["Calculate Query Intervals"]
    C --> D["Apply Splay Values"]
    
    D --> E["Wait for Next Interval"]
    E --> F["Execute Due Queries"]
    F --> G["Process Differential Results"]
    G --> H["Log Results"]
    H --> E
```

Sources: [osquery/dispatcher/scheduler.cpp:274-336](https://github.com/osquery/osquery/blob/master/osquery/dispatcher/scheduler.cpp)

### Query Execution Flow

When a scheduled query executes:

1. The scheduler determines if the query is due to run based on its interval
2. Query is executed against the virtual tables
3. Results are compared with previous runs to generate differential results
4. Differential results are sent to configured logger plugins
5. Performance metrics are recorded for the query

```mermaid
sequenceDiagram
    participant Scheduler
    participant SQL as "SQL Engine"
    participant Tables as "Virtual Tables"
    participant OS as "Operating System"
    participant Logger
    
    Scheduler->>Scheduler: Check if query is due
    Scheduler->>SQL: Execute query
    SQL->>Tables: Access virtual tables
    Tables->>OS: Collect system data
    OS->>Tables: Return data
    Tables->>SQL: Return rows
    SQL->>Scheduler: Return results
    Scheduler->>Scheduler: Generate differential results
    Scheduler->>Logger: Log changes
```

Sources: [osquery/dispatcher/scheduler.cpp:117-211](https://github.com/osquery/osquery/blob/master/osquery/dispatcher/scheduler.cpp)

## Configuration System

The osquery daemon loads its configuration from the configured config plugin (by default, the filesystem plugin). The configuration specifies:

1. Scheduled queries
2. Query packs
3. Options and flags
4. Plugin-specific configurations

The config can be loaded from:
- A file on disk
- A remote endpoint via TLS/HTTPS
- Custom config plugins

```mermaid
flowchart TD
    A["osqueryd Start"] --> B["Load Config Plugin"]
    B --> C["Request Config Data"]
    
    C --> D{"Config Source"}
    D -->|"File"| E["Read Config File"]
    D -->|"TLS"| F["Request Config from Server"]
    D -->|"Custom"| G["Custom Config Source"]
    
    E --> H["Parse Configuration"]
    F --> H
    G --> H
    
    H --> I["Process Options"]
    I --> J["Load Query Packs"]
    J --> K["Set Up Scheduled Queries"]
    K --> L["Configure Plugins"]
```

Sources: [osquery/config/config.cpp:535-615](https://github.com/osquery/osquery/blob/master/osquery/config/config.cpp)

### Configuration Format

The configuration is a JSON document with several key sections:

```
{
  "options": {
    "flag_name": "flag_value",
    ...
  },
  "schedule": {
    "query_name": {
      "query": "SELECT ... FROM ...",
      "interval": 3600,
      "platform": "darwin",
      "snapshot": false
    },
    ...
  },
  "packs": {
    "pack_name": {
      "queries": {
        "query_name": {
          "query": "SELECT ... FROM ...",
          "interval": 3600,
          "platform": "darwin",
          "version": "1.4.5"
        },
        ...
      }
    },
    ...
  }
}
```

Sources: [osquery/config/config.cpp:771-797](https://github.com/osquery/osquery/blob/master/osquery/config/config.cpp)

### Packs System

Packs are collections of queries that can be loaded together. They provide a way to organize queries and can include:

1. Discovery queries - determine if the pack should execute
2. Platform and version restrictions
3. Shard restrictions - limit execution to a percentage of hosts

```mermaid
flowchart TD
    A["Load Pack"] --> B["Check Platform Compatibility"]
    B --> C["Check Version Compatibility"]
    C --> D["Check Shard Restrictions"]
    D --> E["Parse Pack Queries"]
    
    E --> F["For Each Query"]
    F --> G["Check Query Platform/Version"]
    G --> H["Calculate Query Interval"]
    H --> I["Add to Schedule"]
    I --> F
    
    F -->|"All Queries Processed"| J["Register Pack"]
```

Sources: [osquery/config/packs.cpp:120-278](https://github.com/osquery/osquery/blob/master/osquery/config/packs.cpp)

## Watchdog System

The watchdog system is responsible for monitoring the resource usage of the worker process and extensions. It enforces limits on:

1. Memory usage
2. CPU utilization
3. Number of respawns

```mermaid
flowchart LR
    A["Watchdog Start"] --> B["Set Resource Limits"]
    B --> C["Monitor Worker Process"]
    C --> D{"Limits Exceeded?"}
    
    D -->|"Yes"| E["Kill Worker"]
    E --> F["Respawn Worker"]
    F --> C
    
    D -->|"No"| G["Monitor Extensions"]
    G --> H{"Limits Exceeded?"}
    
    H -->|"Yes"| I["Kill Extension"]
    I --> J["Respawn Extension"]
    J --> G
    
    H -->|"No"| C
```

Sources: [osquery/core/watcher.cpp:402-649](https://github.com/osquery/osquery/blob/master/osquery/core/watcher.cpp)

### Resource Limits

The watchdog enforces the following resource limits:

| Limit Type | Normal | Restrictive | Description |
|------------|--------|-------------|-------------|
| Memory | 200MB | 100MB | Maximum memory allowed |
| CPU Utilization | 10% | 5% | Maximum CPU utilization |
| Latency | 12 sec | 6 sec | Tolerable sustained latency |
| Respawn | 4 | 4 | Number of seconds to run before respawn |

The limits can be controlled via configuration or command-line flags:

- `--watchdog_level` (0=normal, 1=restrictive, -1=off)
- `--watchdog_memory_limit`
- `--watchdog_utilization_limit`
- `--watchdog_delay` (seconds before watchdog starts)

Sources: [osquery/core/watcher.cpp:74-92](https://github.com/osquery/osquery/blob/master/osquery/core/watcher.cpp)

## Extensions System

Extensions are external processes that communicate with osquery through Thrift over a UNIX domain socket (or named pipe on Windows). The daemon manages extensions by:

1. Loading extensions from the autoload paths
2. Monitoring extension health via the watchdog
3. Restarting extensions that fail or exceed resource limits
4. Routing registry calls to and from extensions

```mermaid
flowchart TD
    A["Extension Start"] --> B["Connect to Extension Manager"]
    B --> C["Register Extension & Plugins"]
    C --> D["Receive Route UUID"]
    
    E["osqueryd Worker"] --> F["Extension Manager"]
    F <--> G["Extension Socket"]
    G <--> D
    
    H["Watcher Process"] --> I["Monitor Extensions"]
    I -->|"Extension Unhealthy"| J["Restart Extension"]
    J --> A
```

Sources: [osquery/extensions/extensions.cpp:355-475](https://github.com/osquery/osquery/blob/master/osquery/extensions/extensions.cpp), [osquery/extensions/interface.cpp:109-153](https://github.com/osquery/osquery/blob/master/osquery/extensions/interface.cpp)

### Extension Loading

Extensions are loaded from:

1. The `--extensions_autoload` path (default: `/etc/osquery/extensions.load`)
2. Command-line specified extensions (`--extension`)

The daemon validates extension binaries for:
- Appropriate file extensions (.ext, .exe on Windows)
- Safe directory permissions
- Proper ownership

```mermaid
flowchart LR
    A["Load Extensions"] --> B["Read Autoload File"]
    B --> C["For Each Path"]
    C --> D{"Is Directory?"}
    
    D -->|"Yes"| E["List Files in Directory"]
    E --> F["Check Each File"]
    
    D -->|"No"| G["Check File Safety"]
    F --> G
    
    G --> H{"Is Safe?"}
    H -->|"Yes"| I["Add to Extension List"]
    H -->|"No"| J["Skip Extension"]
    
    I --> K["Return Extension List"]
    J --> C
```

Sources: [osquery/extensions/extensions.cpp:379-472](https://github.com/osquery/osquery/blob/master/osquery/extensions/extensions.cpp)

## Daemon Operation

Once initialized, the daemon enters its main operational loop:

1. The watcher monitors the worker and extensions
2. The worker runs the scheduler to execute queries on schedule
3. Results are processed and sent to loggers
4. The configuration is periodically refreshed

```mermaid
flowchart TD
    subgraph "Watcher Process"
        A["Monitor Worker"]
        B["Monitor Extensions"]
        C["Handle Resource Limits"]
    end
    
    subgraph "Worker Process"
        D["Run Scheduler"]
        E["Execute Queries"]
        F["Process Results"]
        G["Log Differential Changes"]
        H["Refresh Configuration"]
    end
    
    A --> C
    B --> C
    D --> E
    E --> F
    F --> G
    D --> H
    H --> D
```

Sources: [osquery/dispatcher/scheduler.cpp:274-336](https://github.com/osquery/osquery/blob/master/osquery/dispatcher/scheduler.cpp), [osquery/core/watcher.cpp:277-304](https://github.com/osquery/osquery/blob/master/osquery/core/watcher.cpp)

### Status Information

You can query information about the running daemon using the `osquery_info` table:

```sql
SELECT * FROM osquery_info;
```

This provides details like:
- Process ID
- Version
- Configuration hash
- Start time
- Build information

Sources: [osquery/tables/utility/osquery.cpp:201-232](https://github.com/osquery/osquery/blob/master/osquery/tables/utility/osquery.cpp), [specs/utility/osquery_info.table:1-19](https://github.com/osquery/osquery/blob/master/specs/utility/osquery_info.table)

## Shutdown Process

When `osqueryd` receives a shutdown signal (SIGTERM, SIGINT):

1. The signal is caught by the watcher
2. The watcher attempts a graceful shutdown of the worker
3. Each extension is signaled to shut down
4. If graceful shutdown fails, processes are forcefully terminated
5. The watcher exits with the appropriate status code

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Watcher as "Watcher Process"
    participant Worker as "Worker Process"
    participant Ext as "Extensions"
    
    OS->>Watcher: SIGTERM/SIGINT
    Watcher->>Worker: Request graceful shutdown
    Watcher->>Ext: Request graceful shutdown
    
    alt Graceful shutdown succeeds
        Worker->>Worker: Cleanup resources
        Worker->>Watcher: Exit status
        Ext->>Watcher: Exit status
        Watcher->>OS: Exit with status
    else Timeout exceeded
        Watcher->>Worker: SIGKILL
        Watcher->>Ext: SIGKILL
        Watcher->>OS: Exit with force status
    end
```

Sources: [osquery/core/init.cpp:855-891](https://github.com/osquery/osquery/blob/master/osquery/core/init.cpp), [osquery/core/watcher.cpp:442-475](https://github.com/osquery/osquery/blob/master/osquery/core/watcher.cpp)

## Conclusion

The osquery daemon (`osqueryd`) provides a robust platform for continuous system monitoring through scheduled SQL queries. Its multi-process architecture with the watcher/worker model ensures stability and resource management, while the extensions system provides modularity and extensibility. Configuration options and flags allow for customization to meet specific deployment needs.

---

# Page: Command-line Flags

# Command-line Flags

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
- [tools/deployment/osquery.example.conf](tools/deployment/osquery.example.conf)

</details>



Command-line flags are essential configuration options that control the behavior and operation of osquery. These flags allow you to customize initialization, enable or disable features, and select plugins for both the osquery shell (`osqueryi`) and daemon (`osqueryd`). This document provides a comprehensive overview of available flags, their functionality, and best practices for their usage.

For information about osquery configuration files, see [Configuration](#6.1). For details about the osquery daemon, see [osqueryd Daemon](#6.2).

## Overview

osquery's command-line flags are powered by Google Flags and provide a flexible way to configure the tools at runtime. Flags can be specified directly on the command line, through environment variables, or via flag files. Some flags control startup settings, while others can be included as options within osquery's configuration files.

```mermaid
flowchart TD
    subgraph "Flag Sources"
        cmd["Command-line arguments"]
        env["Environment variables"]
        flag_file["Flag files"]
        config["Configuration options"]
    end
    
    subgraph "Flag Processing"
        flag_parser["Flag Parser"]
        registry_init["Registry Initialization"]
        plugin_setup["Plugin Setup"]
    end
    
    subgraph "osquery Applications"
        osqueryi["osqueryi (shell)"]
        osqueryd["osqueryd (daemon)"]
    end

    cmd --> flag_parser
    env --> flag_parser
    flag_file --> flag_parser
    flag_parser --> registry_init
    registry_init --> plugin_setup
    plugin_setup --> osqueryi
    plugin_setup --> osqueryd
    config --> osqueryd
```

Sources: [docs/wiki/installation/cli-flags.md:1-7](). [mkdocs.yml:24]().

## Flag Files

Instead of providing numerous flags on the command line, you can place them in a flag file. osquery uses the `--flagfile` option to specify a file containing line-delimited flags:

```
--flagfile=/etc/osquery/osquery.flags
```

A flag file contains one flag per line without quotes, shell expansion, or comments:

```
--config_plugin=custom_plugin
--logger_plugin=custom_plugin
--distributed_plugin=custom_plugin
--watchdog_level=0
```

If no `--flagfile` is provided, osquery will attempt to use a default flag file at `/etc/osquery/osquery.flags.default` on both the shell and daemon.

Sources: [docs/wiki/installation/cli-flags.md:22-39]().

## Flag Categories

osquery flags are organized into several categories based on their functionality:

### Configuration Control Flags

These flags control how configuration is loaded and managed:

| Flag | Description | Default |
|------|-------------|---------|
| `--config_plugin` | Config plugin name | "filesystem" |
| `--config_path` | Path to the config file used by the filesystem plugin | "/etc/osquery/osquery.conf" (Linux)<br>"/var/osquery/osquery.conf" (macOS) |
| `--config_refresh` | Config refresh interval in seconds | 0 (disabled) |
| `--config_accelerated_refresh` | Accelerated refresh interval after failure | 300 |
| `--config_check` | Check config format and exit | false |
| `--config_dump` | Print config and exit | false |

Sources: [docs/wiki/installation/cli-flags.md:41-69]().

### Daemon Control Flags

These flags control the osquery daemon's behavior:

| Flag | Description | Default |
|------|-------------|---------|
| `--force` | Force osqueryd to kill previously-running daemons | false |
| `--pidfile` | Path to the daemon pidfile mutex | "/var/osquery/osqueryd.pidfile" |
| `--disable_watchdog` | Disable the userland watchdog process | false |
| `--watchdog_level` | Performance limit level (0=normal, 1=restrictive, -1=disabled) | 0 |
| `--watchdog_memory_limit` | Override watchdog memory limit (in MB) | 0 |
| `--watchdog_utilization_limit` | Override watchdog CPU utilization limit | 0 |
| `--watchdog_delay` | Delay before watchdog starts enforcing limits (seconds) | 60 |

Windows builds also include `--install` and `--uninstall` flags to manage the Windows service.

Sources: [docs/wiki/installation/cli-flags.md:71-144]().

### Backing Storage Control Flags

These flags control osquery's persistent storage:

| Flag | Description | Default |
|------|-------------|---------|
| `--database_path` | Path for persistent storage | "/var/osquery/osquery.db" |
| `--database_dump` | Print database contents | false |

Sources: [docs/wiki/installation/cli-flags.md:166-173]().

```mermaid
flowchart LR
    subgraph "osquery Storage"
        direction TB
        db[(RocksDB Storage)]
        db_plugin["Database Plugin"]
    end
    
    subgraph "Control Flags"
        db_path["--database_path"]
        db_dump["--database_dump"]
    end
    
    subgraph "Query Systems"
        event_tables["Event Tables"]
        scheduled_queries["Scheduled Queries"]
        differential["Differential Results"]
    end

    db_path --> db_plugin
    db_dump --> db_plugin
    db_plugin --> db
    db --> event_tables
    db --> scheduled_queries
    db --> differential
```

Sources: [docs/wiki/installation/cli-flags.md:166-173](). [docs/wiki/deployment/configuration.md:75-77]().

### Extensions Control Flags

Extensions allow osquery to be extended with additional functionality. These flags control extension behavior:

| Flag | Description | Default |
|------|-------------|---------|
| `--disable_extensions` | Disable extension API | false |
| `--extensions_socket` | Path to extensions UNIX domain socket | "/var/osquery/osquery.em" |
| `--extensions_autoload` | Path to auto-loaded extensions list | "/etc/osquery/extensions.load" |
| `--extensions_timeout` | Seconds to wait for auto-loaded extensions | 3 |
| `--extensions_interval` | Seconds delay between extension connectivity checks | 3 |
| `--extensions_require` | Comma-delimited set of required extensions | "" |
| `--extensions_default_index` | Enable INDEX on all extension table columns | true |

Sources: [docs/wiki/installation/cli-flags.md:175-207](). [docs/wiki/deployment/extensions.md:19-28]().

### Remote Settings Flags

When using remote plugins such as TLS config, logger, and distributed plugins, these flags apply to all plugins:

| Flag | Description | Default |
|------|-------------|---------|
| `--tls_hostname` | TLS host URI for config and logger | "" |
| `--tls_session_reuse` | Reuse TLS session sockets | true |
| `--tls_session_timeout` | TLS session socket timeout (seconds) | 3600 |
| `--tls_client_cert` | Path to client TLS certificate | "" |
| `--tls_client_key` | Path to client TLS private key | "" |
| `--tls_server_certs` | Path to server or authority certificate bundle | "" |
| `--disable_enrollment` | Disable TLS enrollment | false |
| `--enroll_secret_path` | Path to enrollment shared secret | "" |

Sources: [docs/wiki/installation/cli-flags.md:209-247]().

### Daemon Runtime Control Flags

These flags affect the daemon's runtime behavior:

| Flag | Description | Default |
|------|-------------|---------|
| `--schedule_splay_percent` | Percent to splay config times | 10 |
| `--schedule_max_drift` | Maximum time drift in seconds | 60 |
| `--pack_refresh_interval` | Interval to refresh packs (seconds) | 3600 |
| `--pack_delimiter` | Delimiter between pack and query names | "_" |
| `--disable_caching` | Disable caching for tables | false |
| `--schedule_default_interval` | Default interval for scheduled queries (seconds) | 3600 |
| `--schedule_timeout` | Limit the schedule runtime (seconds, 0 = no limit) | 0 |
| `--disable_tables` | Comma-delimited list of tables to disable | "" |
| `--read_max` | Maximum file read size (bytes) | 52428800 (50 MB) |

Sources: [docs/wiki/installation/cli-flags.md:307-349]().

### Events Control Flags

These flags control osquery's event processing system:

| Flag | Description | Default |
|------|-------------|---------|
| `--disable_events` | Disable osquery events | false |
| `--events_expiry` | Expiration age for events (seconds) | 3600 |
| `--events_optimize` | Optimize event queries | true |
| `--events_max` | Maximum number of events to buffer | 50000 |
| `--events_enforce_denylist` | Enable watchdog denylisting on event queries | false |

Platform-specific event flags also exist for Windows, Linux, and macOS.

Sources: [docs/wiki/installation/cli-flags.md:383-404]().

```mermaid
flowchart TD
    subgraph "Event System"
        event_publisher["Event Publishers"]
        event_subscriber["Event Subscribers"]
        event_tables["Event Tables (names ending with _events)"]
        event_buffer[(Event Buffer in RocksDB)]
    end
    
    subgraph "Control Flags"
        disable_events["--disable_events"]
        events_expiry["--events_expiry"]
        events_optimize["--events_optimize"]
        events_max["--events_max"]
    end

    subgraph "Platform-Specific Publishers"
        windows_events["Windows Events"]
        linux_events["Linux Events"]
        macos_events["macOS Events"]
    end

    disable_events --> event_publisher
    events_expiry --> event_buffer
    events_optimize --> event_subscriber
    events_max --> event_buffer
    
    event_publisher --> event_subscriber
    event_subscriber --> event_tables
    event_subscriber --> event_buffer
    event_buffer --> event_tables
    
    windows_events --> event_publisher
    linux_events --> event_publisher
    macos_events --> event_publisher
```

Sources: [docs/wiki/deployment/pubsub-framework.md:1-15](). [docs/wiki/installation/cli-flags.md:383-404]().

### Logging and Results Flags

These flags control osquery's logging behavior:

| Flag | Description | Default |
|------|-------------|---------|
| `--logger_plugin` | Logger plugin name | "filesystem" |
| `--disable_logging` | Disable ERROR/WARNING/INFO logs | false |
| `--logger_event_type` | Log scheduled results as events | true |
| `--logger_snapshot_event_type` | Log scheduled snapshot results as events | false |
| `--logger_min_status` | Minimum level for status log recording | 0 (INFO) |
| `--logger_min_stderr` | Minimum level for status logs to stderr | 0 (INFO) |
| `--logger_stderr` | Write status logs to stderr | true |
| `--logger_path` | Directory path for logs (filesystem plugin) | "/var/log/osquery/" |
| `--logger_mode` | File mode for logs (octal string) | "0640" |
| `--logger_rotate` | Enable log rotation | false |
| `--logger_rotate_size` | Size to trigger log rotation (bytes) | 26214400 (25MB) |
| `--host_identifier` | Field for host identification | "hostname" |

Sources: [docs/wiki/installation/cli-flags.md:448-548](), [docs/wiki/deployment/logging.md:1-33]().

### Distributed Query Service Flags

These flags control osquery's distributed query service:

| Flag | Description | Default |
|------|-------------|---------|
| `--distributed_plugin` | Distributed plugin name | "" (disabled) |
| `--disable_distributed` | Disable distributed queries | true |
| `--distributed_interval` | Seconds between distributed query checks | 60 |

Sources: [docs/wiki/installation/cli-flags.md:573-586]().

## Platform-Specific Flags

osquery provides flags specific to each supported operating system:

### Windows-only Flags

| Flag | Description | Default |
|------|-------------|---------|
| `--users_service_delay` | Milliseconds to wait during user scans | 250 |
| `--users_service_interval` | Seconds between user scans | 1800 |
| `--groups_service_delay` | Milliseconds to wait during group scans | 150 |
| `--groups_service_interval` | Seconds between group scans | 1800 |
| `--enable_windows_events_subscriber` | Enable Windows Event Log events | false |
| `--windows_event_channels` | Windows Event Log channels to subscribe to | "System,Application,Setup,Security" |

Sources: [docs/wiki/installation/cli-flags.md:364-381](). [docs/wiki/installation/cli-flags.md:410-422]().

### Linux-only Flags

| Flag | Description | Default |
|------|-------------|---------|
| `--malloc_trim_threshold` | Memory threshold to call malloc_trim (MB) | 200 |
| `--hardware_disabled_types` | Comma-separated list of UDEV types to drop | "partition" |

Sources: [docs/wiki/installation/cli-flags.md:352-362](). [docs/wiki/installation/cli-flags.md:426-428]().

### macOS-only Flags

| Flag | Description | Default |
|------|-------------|---------|
| `--disable_endpointsecurity` | Disable EndpointSecurity events | true |
| `--disable_endpointsecurity_fim` | Disable EndpointSecurity file events | true |
| `--es_fim_mute_path_literal` | Paths to mute for EndpointSecurity events | "" |
| `--es_fim_mute_path_prefix` | Path prefixes to mute for EndpointSecurity events | "" |

Sources: [docs/wiki/installation/cli-flags.md:432-446]().

## System Integration Flags

These flags control integration with various external systems:

### Syslog Consumption Flags

| Flag | Description | Default |
|------|-------------|---------|
| `--enable_syslog` | Enable syslog ingestion | false |
| `--syslog_pipe_path` | Path to the named pipe for forwarding rsyslog events | "/var/osquery/syslog_pipe" |
| `--syslog_rate_limit` | Maximum logs to ingest per run | 100 |

Sources: [docs/wiki/installation/cli-flags.md:588-601]().

### Augeas Flags

| Flag | Description | Default |
|------|-------------|---------|
| `--augeas_lenses` | Path to augeas lenses | "/opt/osquery/share/osquery/lenses" |

Sources: [docs/wiki/installation/cli-flags.md:603-607]().

### Docker Flags

| Flag | Description | Default |
|------|-------------|---------|
| `--docker_socket` | Path to Docker socket | "/var/run/docker.sock" |

Sources: [docs/wiki/installation/cli-flags.md:609-613]().

## Finding All Available Flags

To see all available flags for your version of osquery, you can use:

1. The `--help` command-line option
2. Query the `osquery_flags` table:

```sql
SELECT * FROM osquery_flags;
```

To see only the flags that have been modified from their defaults:

```sql
SELECT * FROM osquery_flags WHERE default_value <> value;
```

Sources: [docs/wiki/installation/cli-flags.md:9-20]().

## Integration with Configuration System

Flags that don't control startup settings can be included as "options" within the configuration. This provides a way to manage flags through your configuration management system.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        flag_file["Flag Files\n(--flagfile)"]
        cli["Command Line Arguments"]
        env["Environment Variables"]
        config_file["Configuration File\n(JSON)"]
    end

    subgraph "osquery Core"
        flag_system["Flag System\n(Google Flags)"]
        config_plugin["Config Plugin"]
        registry["Registry System"]
        osquery_daemon["osqueryd Process"]
    end

    flag_file -->|"Load flags"| flag_system
    cli -->|"Override flags"| flag_system
    env -->|"Set flags"| flag_system
    
    config_file -->|"Load via"| config_plugin
    config_plugin -->|"options:{...}"| flag_system
    
    flag_system -->|"Configure"| registry
    flag_system -->|"Configure"| osquery_daemon
    registry -->|"Register plugins"| osquery_daemon
```

Sources: [docs/wiki/installation/cli-flags.md:6-7](). [docs/wiki/deployment/configuration.md:19-28](). [docs/wiki/deployment/configuration.md:261-271]().

Example configuration with options that set flags:

```json
{
  "options": {
    "read_max": 100000,
    "events_max": 100000,
    "host_identifier": "uuid"
  },
  "schedule": {
    "system_info": {
      "query": "SELECT hostname, cpu_brand, physical_memory FROM system_info;",
      "interval": 3600
    }
  }
}
```

Sources: [docs/wiki/deployment/configuration.md:269-277](). [tools/deployment/osquery.example.conf:3-18]().

## Best Practices

1. **Use flag files**: Rather than providing numerous flags on the command line, use a flag file for better organization and management.

2. **Set appropriate watchdog limits**: Tune `--watchdog_memory_limit` and `--watchdog_utilization_limit` based on your host capabilities to prevent osquery from consuming excessive resources.

3. **Configure logging properly**: Use `--logger_path`, `--logger_mode`, and `--logger_rotate` to manage log storage and rotation based on your retention needs.

4. **Security considerations**: Ensure flag files have appropriate permissions, especially when containing sensitive information like TLS certificates.

5. **Platform-specific tuning**: Use platform-specific flags to optimize osquery for your environment.

6. **Event optimization**: Set appropriate values for `--events_expiry` and `--events_max` based on your query frequency and host capabilities.

7. **Extension management**: Use `--extensions_autoload` to manage extensions and `--extensions_timeout` to control startup behavior.

Sources: [docs/wiki/installation/cli-flags.md:22-39](). [docs/wiki/installation/cli-flags.md:95-104](). [docs/wiki/installation/cli-flags.md:487-503](). [docs/wiki/deployment/extensions.md:8-9]().

---

# Page: Filesystem and OS Integration

# Filesystem and OS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/filesystem/fileops.h](osquery/filesystem/fileops.h)
- [osquery/filesystem/filesystem.cpp](osquery/filesystem/filesystem.cpp)
- [osquery/filesystem/posix/fileops.cpp](osquery/filesystem/posix/fileops.cpp)
- [osquery/filesystem/windows/fileops.cpp](osquery/filesystem/windows/fileops.cpp)
- [osquery/tables/networking/curl.cpp](osquery/tables/networking/curl.cpp)
- [osquery/tables/system/darwin/processes.cpp](osquery/tables/system/darwin/processes.cpp)
- [osquery/tables/system/linux/processes.cpp](osquery/tables/system/linux/processes.cpp)
- [osquery/tables/system/linux/processes.h](osquery/tables/system/linux/processes.h)
- [osquery/tables/system/tests/linux/processes_tests.cpp](osquery/tables/system/tests/linux/processes_tests.cpp)
- [osquery/tables/system/tests/system_tables_tests.cpp](osquery/tables/system/tests/system_tables_tests.cpp)
- [osquery/tables/utility/file.cpp](osquery/tables/utility/file.cpp)
- [specs/curl.table](specs/curl.table)
- [specs/process_memory_map.table](specs/process_memory_map.table)
- [specs/processes.table](specs/processes.table)
- [specs/utility/file.table](specs/utility/file.table)
- [tests/integration/tables/file.cpp](tests/integration/tables/file.cpp)
- [tests/integration/tables/processes.cpp](tests/integration/tables/processes.cpp)

</details>



This document describes how osquery interacts with the underlying operating system to access filesystems and retrieve OS-specific information. It covers osquery's cross-platform filesystem API, process information retrieval mechanisms, and how these components integrate with osquery's SQL interface.

## Filesystem API Overview

The Filesystem API in osquery provides a cross-platform abstraction layer that allows consistent access to files and directories regardless of the underlying operating system. This abstraction enables osquery tables to interact with files on Windows, macOS, and Linux using a uniform interface.

### Filesystem API Architecture

```mermaid
graph TD
    subgraph "Filesystem API"
        filesystem["filesystem.cpp"]
        fileops["fileops.h"]
        platform_file["PlatformFile"]
    end

    subgraph "Platform Implementations"
        win_impl["windows/fileops.cpp"]
        posix_impl["posix/fileops.cpp"]
    end

    filesystem ---> fileops
    fileops ---> platform_file
    platform_file -.-> win_impl
    platform_file -.-> posix_impl

    subgraph "Key Functions"
        read_file["readFile()"]
        write_file["writeTextFile()"]
        path_exists["pathExists()"]
        is_dir["isDirectory()"]
        list_dirs["listDirectoriesInDirectory()"]
        list_files["listFilesInDirectory()"]
    end

    filesystem --> read_file
    filesystem --> write_file
    filesystem --> path_exists
    filesystem --> is_dir
    filesystem --> list_dirs
    filesystem --> list_files
```

Sources: [osquery/filesystem/filesystem.cpp](), [osquery/filesystem/fileops.h](), [osquery/filesystem/windows/fileops.cpp](), [osquery/filesystem/posix/fileops.cpp]()

### Core Filesystem API Components

The filesystem API consists of several key components:

1. **PlatformFile Class**: A platform-agnostic file object that provides file I/O operations.
   - Handles file access across different operating systems
   - Provides methods for reading, writing, and seeking within files
   - Exposes file property queries (size, attributes, permissions)

2. **Core Filesystem Functions**: High-level utility functions for common file operations.

| Function | Purpose |
|----------|---------|
| `readFile()` | Reads file contents into a string or via a callback |
| `writeTextFile()` | Writes string content to a file with specified permissions |
| `pathExists()` | Checks if a file or directory exists at the specified path |
| `isDirectory()` | Determines if a path points to a directory |
| `isReadable()` | Checks if a file can be read by the current user |
| `isWritable()` | Checks if a file can be written to by the current user |
| `resolveFilePattern()` | Resolves glob patterns to matching file paths |
| `listFilesInDirectory()` | Lists files in a directory (optionally recursive) |
| `listDirectoriesInDirectory()` | Lists directories in a directory (optionally recursive) |

Sources: [osquery/filesystem/filesystem.cpp:110-240](), [osquery/filesystem/filesystem.cpp:448-516]()

### Platform-Specific Implementations

The Filesystem API is implemented differently on Windows and POSIX systems:

- **POSIX Implementation**: Uses standard POSIX APIs like `open()`, `read()`, `write()`, and `stat()`
- **Windows Implementation**: Uses Windows-specific APIs like `CreateFile()`, `ReadFile()`, and `GetFileAttributes()`

Both implementations are wrapped by the common `PlatformFile` class, which provides a consistent interface regardless of the underlying platform.

Sources: [osquery/filesystem/posix/fileops.cpp:31-247](), [osquery/filesystem/windows/fileops.cpp:706-776]()

## File Information Access

Osquery exposes file information through the `file` table, which allows querying file metadata such as permissions, size, timestamps, and more. This is implemented using the Filesystem API.

### File Information Flow

```mermaid
graph TD
    subgraph "OS File APIs"
        os_apis["Native File APIs"]
        posix_apis["POSIX: stat/lstat/access"]
        win_apis["Windows: GetFileAttributes/GetNamedSecurityInfo"]
    end

    os_apis --> posix_apis
    os_apis --> win_apis

    subgraph "osquery Filesystem API"
        fs_api["Cross-Platform API"]
        read_file["readFile()"]
        path_exists["pathExists()"]
        is_readable["isReadable()"]
        is_writable["isWritable()"]
    end

    posix_apis --> fs_api
    win_apis --> fs_api
    fs_api --> read_file
    fs_api --> path_exists
    fs_api --> is_readable
    fs_api --> is_writable

    subgraph "File Table Implementation"
        file_impl["file.cpp"]
        gen_file_posix["genFilePosix()"]
        gen_file_windows["genFileWindows()"]
    end

    fs_api --> file_impl
    file_impl --> gen_file_posix
    file_impl --> gen_file_windows

    subgraph "SQL Interface"
        file_table["file Table"]
        file_queries["SELECT * FROM file WHERE..."]
    end

    gen_file_posix --> file_table
    gen_file_windows --> file_table
    file_table --> file_queries
```

Sources: [osquery/tables/utility/file.cpp:260-474](), [osquery/filesystem/filesystem.cpp:274-285](), [osquery/filesystem/filesystem.cpp:242-272]()

### File Table Schema

The `file` table in osquery provides a rich set of information about files on the filesystem:

| Column | Description |
|--------|-------------|
| path   | Absolute file path |
| directory | Directory containing the file |
| filename | Name portion of the file path |
| size | Size of file in bytes |
| mode | Permission bits |
| mtime | Last modification time |
| atime | Last access time |
| ctime | Last status change time |
| uid | Owning user ID |
| gid | Owning group ID |
| type | File type (regular, directory, symlink, etc.) |

Additional platform-specific columns are available on Windows (file attributes, version information) and macOS (BSD flags).

Sources: [specs/utility/file.table:1-50]()

## Process Information Integration

Osquery accesses OS-specific process information through a platform-specific implementation that maps to a common SQL table structure. This integration varies significantly between operating systems.

### Process Information Flow

```mermaid
graph TD
    subgraph "OS Process Information"
        os_proc["OS Process Sources"]
        proc_fs["/proc Filesystem (Linux)"]
        darwin_api["proc_* APIs (Darwin)"]
        win_api["Process APIs (Windows)"]
    end

    os_proc --> proc_fs
    os_proc --> darwin_api
    os_proc --> win_api

    subgraph "Process Table Implementation"
        linux_impl["linux/processes.cpp"]
        darwin_impl["darwin/processes.cpp"]
        windows_impl["windows/processes.cpp"]
        
        get_procs["getProcList()"]
        gen_proc["genProcess()"]
        gen_mem["genProcessMemoryMap()"]
        gen_env["genProcessEnvs()"]
    end

    proc_fs --> linux_impl
    darwin_api --> darwin_impl
    win_api --> windows_impl
    
    linux_impl --> get_procs
    linux_impl --> gen_proc
    linux_impl --> gen_mem
    linux_impl --> gen_env
    
    darwin_impl --> get_procs
    darwin_impl --> gen_proc
    darwin_impl --> gen_mem
    darwin_impl --> gen_env

    subgraph "SQL Tables"
        proc_table["processes"]
        mem_table["process_memory_map"]
        env_table["process_envs"]
    end

    get_procs --> proc_table
    gen_proc --> proc_table
    gen_mem --> mem_table
    gen_env --> env_table
```

Sources: [osquery/tables/system/linux/processes.cpp](), [osquery/tables/system/darwin/processes.cpp](), [specs/processes.table](), [specs/process_memory_map.table]()

### Process Information Retrieval by Platform

#### Linux Process Information

On Linux, osquery primarily uses the `/proc` filesystem to gather process information:

1. **Process Listing**: Reads directory entries from `/proc` to enumerate processes
2. **Process Details**: Reads various files in each process directory:
   - `/proc/<pid>/stat` for basic process stats
   - `/proc/<pid>/status` for detailed status information
   - `/proc/<pid>/cmdline` for command-line arguments
   - `/proc/<pid>/exe` for the executable path
   - `/proc/<pid>/maps` for memory mapping information
   - `/proc/<pid>/environ` for environment variables
   - `/proc/<pid>/cgroup` for cgroup information

The Linux implementation uses the filesystem API extensively to read these files and parse their contents.

Sources: [osquery/tables/system/linux/processes.cpp:41-123](), [osquery/tables/system/linux/processes.cpp:159-172](), [osquery/tables/system/linux/processes.cpp:195-236]()

#### macOS Process Information

On macOS, osquery uses system API calls to gather process information:

1. **Process Listing**: Uses `proc_listpids()` to enumerate processes
2. **Process Details**: Uses various APIs:
   - `proc_pidinfo()` with `PROC_PIDTBSDINFO` for process stats
   - `proc_name()` for process name
   - `proc_pidpath()` for executable path
   - `proc_pid_rusage()` for resource usage stats
   - `task_for_pid()` and VM functions for memory maps
   - `sysctl()` with `KERN_PROCARGS2` for arguments and environment

The macOS implementation relies on system APIs rather than filesystem access for most process information.

Sources: [osquery/tables/system/darwin/processes.cpp:60-97](), [osquery/tables/system/darwin/processes.cpp:110-168](), [osquery/tables/system/darwin/processes.cpp:296-392]()

### Process Table Schema

The processes table offers a wealth of information about running processes:

| Column | Description |
|--------|-------------|
| pid | Process ID |
| name | Process name |
| path | Path to executed binary |
| cmdline | Complete command line |
| state | Process state (running, sleeping, etc.) |
| cwd | Current working directory |
| root | Process virtual root directory |
| uid/gid | User and group IDs |
| resident_size | Memory used by process (bytes) |
| total_size | Total virtual memory size |
| user_time | CPU time in user space (ms) |
| system_time | CPU time in kernel space (ms) |
| start_time | Process start time |
| parent | Parent process ID |
| on_disk | Whether the executable exists on disk |

Additional platform-specific columns are available on each operating system.

Sources: [specs/processes.table:1-51]()

## Integration with SQL Interface

The filesystem and process information APIs power multiple SQL tables in osquery. This allows users to query operating system information using SQL syntax.

### Example SQL Queries

```sql
-- List all files in a directory
SELECT * FROM file WHERE directory = '/etc';

-- Find files with specific permissions
SELECT path, mode FROM file WHERE path LIKE '/usr/bin/%' AND mode LIKE '%7%';

-- Get information about a specific process
SELECT * FROM processes WHERE name = 'osqueryd';

-- List process command lines containing a specific string
SELECT pid, name, cmdline FROM processes WHERE cmdline LIKE '%config%';

-- View process memory maps
SELECT * FROM process_memory_map WHERE pid = 1;

-- Find environment variables for a process
SELECT * FROM process_envs WHERE pid = 1 AND key = 'PATH';
```

The integration between OS-specific APIs and SQL tables allows for powerful querying capabilities, making complex system information easily accessible through SQL.

Sources: [specs/utility/file.table:46-50](), [specs/processes.table:53-55](), [specs/process_memory_map.table:15-17]()

## Common Use Cases

### Filesystem Integration Use Cases

1. **Security Monitoring**: Checking file permissions, ownership, and attributes for security compliance
2. **File Integrity Monitoring**: Tracking changes to critical system files
3. **Software Inventory**: Identifying installed software by scanning common installation directories
4. **Configuration Analysis**: Examining configuration files across the system

### Process Integration Use Cases

1. **Process Auditing**: Monitoring running processes for unusual activities
2. **Resource Usage Tracking**: Monitoring system resource usage by processes
3. **Malware Detection**: Identifying suspicious processes or memory patterns
4. **Application Monitoring**: Tracking application behavior and status

These integration points enable osquery to provide a comprehensive view of the system state for monitoring, security, and operational purposes.

Sources: [osquery/tables/system/tests/system_tables_tests.cpp:76-182](), [tests/integration/tables/file.cpp:137-225](), [tests/integration/tables/processes.cpp:29-114]()

---

# Page: Filesystem API

# Filesystem API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/filesystem/fileops.h](osquery/filesystem/fileops.h)
- [osquery/filesystem/filesystem.cpp](osquery/filesystem/filesystem.cpp)
- [osquery/filesystem/posix/fileops.cpp](osquery/filesystem/posix/fileops.cpp)
- [osquery/filesystem/windows/fileops.cpp](osquery/filesystem/windows/fileops.cpp)
- [osquery/tables/utility/file.cpp](osquery/tables/utility/file.cpp)
- [specs/utility/file.table](specs/utility/file.table)
- [tests/integration/tables/file.cpp](tests/integration/tables/file.cpp)

</details>



The Filesystem API provides a cross-platform interface for interacting with the operating system's filesystem. It abstracts away platform-specific details, offering a consistent programming model for file operations in osquery. This document covers the core components, common operations, and usage patterns of osquery's Filesystem API. For information about OS process integration, see [Process Information](#7.2).

## Overview

The Filesystem API provides file and directory operations that work consistently across Windows, macOS, and Linux. It includes functionality for reading and writing files, checking permissions, resolving file patterns (globbing), and querying filesystem metadata. This API powers osquery's ability to access various configuration files, read system data, and support filesystem-related tables like the `file` table.

```mermaid
graph TD
    subgraph "Filesystem API Components"
        fs["Filesystem Functions<br>(readFile, writeTextFile, etc.)"]
        pf["PlatformFile<br>(OS-independent file handle)"]
        glob["Path Globbing<br>(resolveFilePattern)"]
        perms["Permission Functions<br>(isReadable, isWritable)"]
    end

    subgraph "Platform Implementations"
        win["Windows Implementation<br>(fileops.cpp)"]
        posix["POSIX Implementation<br>(fileops.cpp)"]
    end

    subgraph "Consumers"
        tables["Table Plugins"]
        core["Core Systems"]
    end

    fs --> pf
    tables --> fs
    core --> fs
    pf --> win
    pf --> posix
    glob --> win
    glob --> posix
    perms --> win
    perms --> posix
```

Sources: [osquery/filesystem/filesystem.cpp:1-664](), [osquery/filesystem/fileops.h:1-456](), [osquery/filesystem/windows/fileops.cpp:1-1685](), [osquery/filesystem/posix/fileops.cpp:1-383]()

## Core Components

### PlatformFile Class

The `PlatformFile` class provides a platform-agnostic way to interact with files. It abstracts away the differences between Windows HANDLE and POSIX file descriptors, offering a consistent interface for file operations.

```mermaid
classDiagram
    class PlatformFile {
        -boost::filesystem::path fname_
        -PlatformHandle handle_
        -bool is_nonblock_
        -bool has_pending_io_
        +PlatformFile(path, mode, perms)
        +~PlatformFile()
        +isSpecialFile() bool
        +isValid() bool
        +nativeHandle() PlatformHandle
        +getFilePath() const path&
        +isOwnerRoot() Status
        +isOwnerCurrentUser() Status
        +isExecutable() Status
        +hasSafePermissions() Status
        +getFileTimes(PlatformTime&) bool
        +read(void*, size_t) ssize_t
        +write(const void*, size_t) ssize_t
        +seek(off_t, SeekMode) off_t
        +size() size_t
    }
```

Key features of `PlatformFile`:

- Uniform access mode constants (PF_READ, PF_WRITE, etc.)
- Platform-independent seeking with SeekMode enum
- File handle validity checking
- Permission and ownership verification

Sources: [osquery/filesystem/fileops.h:211-307]()

### Filesystem Functions

The Filesystem API provides numerous helper functions for common file operations:

| Function | Purpose |
|----------|---------|
| `readFile()` | Reads content from a file into a string or via callback |
| `writeTextFile()` | Writes text content to a file |
| `isReadable()` | Checks if a file can be read by the current user |
| `isWritable()` | Checks if a file can be written by the current user |
| `pathExists()` | Checks if a path exists in the filesystem |
| `isDirectory()` | Checks if a path is a directory |
| `movePath()` | Moves a file from one location to another |
| `removePath()` | Removes a file or directory |
| `listFilesInDirectory()` | Lists files in a directory |
| `listDirectoriesInDirectory()` | Lists subdirectories in a directory |
| `createDirectory()` | Creates a new directory |
| `safePermissions()` | Checks if a file has secure ownership and permissions |
| `osqueryHomeDirectory()` | Returns the osquery persistent home directory |

Sources: [osquery/filesystem/filesystem.cpp:110-664]()

### File Pattern Resolution (Globbing)

The Filesystem API provides a powerful mechanism for resolving file patterns using glob-style syntax. This enables queries to easily match multiple files that follow a pattern.

```mermaid
graph TD
    subgraph "File Pattern Resolution"
        resolveFilePattern["resolveFilePattern()"]
        genGlobs["genGlobs()"]
        replaceWildcards["replaceGlobWildcards()"]
        platformGlob["platformGlob()"]
    end

    resolveFilePattern --> genGlobs
    genGlobs --> replaceWildcards
    genGlobs --> platformGlob
    
    subgraph "Glob Controls"
        GLOB_FILES["GLOB_FILES<br>(Only match files)"]
        GLOB_FOLDERS["GLOB_FOLDERS<br>(Only match directories)"]
        GLOB_ALL["GLOB_ALL<br>(Match both files and directories)"]
        GLOB_NO_CANON["GLOB_NO_CANON<br>(Don't canonicalize paths)"]
    end
    
    resolveFilePattern -.- GLOB_FILES
    resolveFilePattern -.- GLOB_FOLDERS
    resolveFilePattern -.- GLOB_ALL
    resolveFilePattern -.- GLOB_NO_CANON
```

Special pattern features:
- Supports traditional glob wildcards (`*`, `?`)
- Handles SQL-style wildcards (`%` is translated to `*`) 
- Recursive searching with `**` wildcard
- Automatic path canonicalization (can be disabled with GLOB_NO_CANON)

Sources: [osquery/filesystem/filesystem.cpp:334-388](), [osquery/filesystem/filesystem.cpp:390-431]()

## Common Operations

### Reading Files

The Filesystem API provides two main approaches for reading files:

1. **Reading into a string**:
   ```cpp
   std::string content;
   Status status = readFile("/path/to/file", content);
   if (status.ok()) {
     // Use content
   }
   ```

2. **Reading with a callback function**:
   ```cpp
   Status status = readFile("/path/to/file", 
     [](std::string_view chunk) {
       // Process each chunk as it's read
     });
   ```

The API automatically handles:
- File size limits (controlled by `FLAGS_read_max`)
- Platform-specific file opening
- Efficient buffered reading

Sources: [osquery/filesystem/filesystem.cpp:110-240]()

### Writing Files

```cpp
Status status = writeTextFile("/path/to/file", "Content to write", 0644);
if (status.ok()) {
  // File was written successfully
}
```

The write function handles:
- Creating files with specified permissions
- Ensuring permissions are applied correctly
- Writing the entire content atomically

Sources: [osquery/filesystem/filesystem.cpp:71-99]()

### Directory Operations

The API provides functions for working with directories:

```cpp
// List files in a directory, non-recursively
std::vector<std::string> files;
listFilesInDirectory("/path/to/dir", files, false);

// List files in a directory, recursively
std::vector<std::string> all_files;
listFilesInDirectory("/path/to/dir", all_files, true);

// List subdirectories
std::vector<std::string> dirs;
listDirectoriesInDirectory("/path/to/dir", dirs, false);

// Create a directory (with parent directories if needed)
createDirectory("/path/to/new/dir", true, false);
```

Sources: [osquery/filesystem/filesystem.cpp:448-517](), [osquery/filesystem/filesystem.cpp:534-558]()

## Platform Considerations

The Filesystem API abstracts away platform differences, but there are some platform-specific behaviors to be aware of:

### Windows Considerations

- Windows file paths use backslashes (`\`) but forward slashes (`/`) are supported
- ACLs (Access Control Lists) are used for permission management instead of POSIX permissions
- Additional metadata is available (attributes, volume information, version info)
- Special handling for shortcut (`.lnk`) files

### POSIX Considerations (Linux/macOS)

- Standard POSIX permission bits (read/write/execute for user/group/world)
- Support for symlinks and hard links
- File ownership based on user and group IDs
- On macOS, additional BSD flags are supported

```mermaid
graph TD
    subgraph "Cross-Platform Interface"
        pf["PlatformFile"]
        fs["Filesystem Functions"]
    end
    
    subgraph "Windows Implementation"
        win_handle["HANDLE-based implementation"]
        win_acl["ACL permission management"]
        win_meta["Windows-specific metadata"]
    end
    
    subgraph "POSIX Implementation"
        posix_fd["File descriptor implementation"]
        posix_perms["chmod/stat permission management"]
        posix_meta["POSIX-specific metadata"]
    end
    
    pf --> win_handle
    pf --> posix_fd
    
    fs --> win_acl
    fs --> posix_perms
    
    fs --> win_meta
    fs --> posix_meta
```

Sources: [osquery/filesystem/windows/fileops.cpp:706-776](), [osquery/filesystem/posix/fileops.cpp:31-84](), [osquery/filesystem/fileops.h:36-203]()

## Using the Filesystem API in Tables

The Filesystem API is commonly used in osquery table implementations to access and query filesystem data. The `file` table is a prime example, using the API to retrieve file metadata.

### The File Table

The `file` table provides SQL access to file metadata, implemented using the Filesystem API:

```mermaid
graph TD
    subgraph "file Table Implementation"
        genFile["genFile()"]
        genFileImpl["genFileImpl()"]
        genFileWindows["genFileWindows()"]
        genFilePosix["genFilePosix()"]
    end
    
    subgraph "Helper Functions"
        getPathsFromConstraints["getPathsFromConstraints()"]
        getDirsFromConstraints["getDirsFromConstraints()"]
        genFileInfo["genFileInfo()"]
    end
    
    subgraph "Filesystem API"
        resolveFilePattern["resolveFilePattern()"]
        isReadable["isReadable()"]
        isDirectory["isDirectory()"]
        platformStat["platformStat()"]
    end
    
    genFile --> genFileImpl
    genFileImpl --> genFileWindows
    genFileImpl --> genFilePosix
    
    genFileWindows --> getPathsFromConstraints
    genFileWindows --> getDirsFromConstraints
    genFileWindows --> genFileInfo
    
    genFilePosix --> getPathsFromConstraints
    genFilePosix --> getDirsFromConstraints
    genFilePosix --> genFileInfo
    
    getPathsFromConstraints --> resolveFilePattern
    getDirsFromConstraints --> resolveFilePattern
    genFileInfo --> platformStat
    genFileInfo --> isReadable
    genFileInfo --> isDirectory
```

Key features provided by the `file` table:
- Query files by path or directory
- Access file metadata (size, permissions, timestamps, etc.)
- Support for path pattern matching
- Platform-specific metadata (attributes on Windows, BSD flags on macOS)

Sources: [osquery/tables/utility/file.cpp:260-491](), [specs/utility/file.table:1-50]()

## Security Considerations

The Filesystem API includes several security features:

1. **Safe Permissions Checking**: The `safePermissions()` function verifies file ownership and permissions to ensure files are not writable by unauthorized users.

2. **Read Size Limits**: The `FLAGS_read_max` flag (default: 50MB) prevents reading excessively large files.

3. **Unsafe Flag**: The `FLAGS_allow_unsafe` flag controls whether potentially unsafe operations are allowed.

4. **Temporary Directory Protection**: The API prevents loading modules from temporary directories.

5. **Path Canonicalization**: File paths are canonicalized to prevent path traversal attacks.

Sources: [osquery/filesystem/filesystem.cpp:44-47](), [osquery/filesystem/filesystem.cpp:54-68](), [osquery/filesystem/filesystem.cpp:575-625]()

## Best Practices

When using the Filesystem API:

1. **Always check Status return values** for operations that might fail
2. **Use pattern resolution carefully** with wildcards to avoid excessive filesystem operations
3. **Respect the read size limits** to prevent memory issues with large files
4. **Use the callback version of `readFile()`** when processing large files to avoid memory allocation
5. **Check permissions before operations** using `isReadable()` and `isWritable()`
6. **Canonicalize paths** when comparing file paths from different sources

Sources: [osquery/filesystem/filesystem.cpp:110-165](), [osquery/filesystem/filesystem.cpp:167-240](), [osquery/filesystem/filesystem.cpp:242-272]()

---

# Page: Process Information

# Process Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/tables/networking/curl.cpp](osquery/tables/networking/curl.cpp)
- [osquery/tables/system/darwin/processes.cpp](osquery/tables/system/darwin/processes.cpp)
- [osquery/tables/system/linux/processes.cpp](osquery/tables/system/linux/processes.cpp)
- [osquery/tables/system/linux/processes.h](osquery/tables/system/linux/processes.h)
- [osquery/tables/system/tests/linux/processes_tests.cpp](osquery/tables/system/tests/linux/processes_tests.cpp)
- [osquery/tables/system/tests/system_tables_tests.cpp](osquery/tables/system/tests/system_tables_tests.cpp)
- [specs/curl.table](specs/curl.table)
- [specs/process_memory_map.table](specs/process_memory_map.table)
- [specs/processes.table](specs/processes.table)
- [tests/integration/tables/processes.cpp](tests/integration/tables/processes.cpp)

</details>



This document describes how osquery represents and retrieves information about running processes on a host system. Process information in osquery allows users to query detailed data about running processes through SQL, providing a consistent interface across different operating systems for process-related information.

## Schema Overview

The processes table is one of the core tables in osquery, providing comprehensive information about running processes. The table schema is defined in the specifications file:

```
table_name("processes")
description("All running processes on the host system.")
```

The table includes common fields across all platforms as well as platform-specific extensions:

| Column | Type | Description |
|--------|------|-------------|
| pid | BIGINT | Process ID |
| name | TEXT | Process name or shorthand argv[0] |
| path | TEXT | Path to executed binary |
| cmdline | TEXT | Complete command line arguments |
| state | TEXT | Process state (running, sleeping, etc.) |
| cwd | TEXT | Current working directory |
| root | TEXT | Process virtual root directory |
| uid/gid/euid/egid/suid/sgid | BIGINT | Various user and group IDs |
| on_disk | INTEGER | Whether the process binary exists on disk (1=yes, 0=no, -1=unknown) |
| resident_size | BIGINT | Private memory used by process (bytes) |
| total_size | BIGINT | Total virtual memory size |
| user_time/system_time | BIGINT | CPU time in milliseconds |
| disk_bytes_read/written | BIGINT | Disk I/O statistics |
| start_time | BIGINT | Process start time (seconds since epoch) |
| parent | BIGINT | Parent process ID |
| threads | INTEGER | Number of threads |
| nice | INTEGER | Process nice level |

Additional platform-specific fields include:
- **Linux**: cgroup_path
- **macOS**: upid, uppid, cpu_type, cpu_subtype, translated
- **Windows**: elevated_token, protection_type, secure_process, virtual_process, etc.

Sources: [specs/processes.table:1-52]()

## Process Information Architecture

The process information system operates through a specialized table plugin implementation that collects process data from the operating system and presents it in a standardized format. The following diagram illustrates the high-level process information flow:

```mermaid
flowchart TD
    subgraph "Query Processing"
        query["SQL Query"]
        vtable["Processes Virtual Table"]
        results["Query Results"]
    end
    
    subgraph "Process Data Collection"
        procList["getProcList()"]
        procGen["genProcesses()"]
        procDetail["genProcess()"]
    end
    
    subgraph "OS Interfaces"
        linuxProc["/proc Filesystem"]
        macProc["proc_* APIs"]
        winProc["Windows Process APIs"]
    end
    
    query --> vtable
    vtable --> procGen
    procGen --> procList
    procList --> procDetail
    
    procDetail --> linuxProc
    procDetail --> macProc
    procDetail --> winProc
    
    procDetail --> results
```

The flow begins with an SQL query that targets the processes table. The virtual table implementation calls platform-specific functions to retrieve the list of processes and their details, which are then returned as query results.

Sources: [osquery/tables/system/linux/processes.cpp:542-552](), [osquery/tables/system/darwin/processes.cpp:498-532]()

## Process Enumeration

Process enumeration in osquery is handled differently depending on the operating system:

```mermaid
sequenceDiagram
    participant Query as SQL Query
    participant Table as Processes Table
    participant System as OS-Specific APIs
    
    Query->>Table: SELECT * FROM processes
    
    alt Linux
        Table->>System: Read /proc directory
        System-->>Table: List of PIDs from /proc/*
    else macOS
        Table->>System: proc_listpids(PROC_ALL_PIDS)
        System-->>Table: Array of process IDs
    else Windows
        Table->>System: Windows Process API calls
        System-->>Table: List of process IDs
    end
    
    loop For each PID
        Table->>System: Request process details
        System-->>Table: Process information
        Table->>Table: Format data for row
    end
    
    Table-->>Query: Return formatted results
```

On Linux, osquery enumerates processes by listing directories in `/proc`, with each directory name representing a process ID. On macOS, it uses the `proc_listpids` API, and on Windows, it utilizes the Windows process APIs.

Sources: [osquery/tables/system/linux/processes.cpp:158-172](), [osquery/tables/system/darwin/processes.cpp:60-97]()

## Process Details Collection

### Linux Implementation

On Linux, process information is primarily collected from the `/proc` filesystem, which provides a wealth of information about running processes:

1. **Basic Process Information**: Read from `/proc/<pid>/stat` and `/proc/<pid>/status`
2. **Memory Information**: Extracted from values like `VmRSS` and `VmSize` in `/proc/<pid>/status`
3. **Process Path**: Retrieved from `/proc/<pid>/exe` symlink
4. **Command Line**: Read from `/proc/<pid>/cmdline`
5. **Current Working Directory**: Read from `/proc/<pid>/cwd` symlink
6. **Root Directory**: Read from `/proc/<pid>/root` symlink
7. **I/O Statistics**: From `/proc/<pid>/io`

The process data collection is implemented through several helper functions:

```mermaid
classDiagram
    class SimpleProcStat {
        +name: string
        +real_uid: string
        +real_gid: string
        +effective_uid: string
        +effective_gid: string
        +saved_uid: string
        +saved_gid: string
        +resident_size: string
        +total_size: string
        +state: string
        +parent: string
        +group: string
        +nice: string
        +threads: string
        +user_time: string
        +system_time: string
        +start_time: string
        +SimpleProcStat(pid: string)
    }
    
    class SimpleProcIo {
        +read_bytes: string
        +write_bytes: string
        +cancelled_write_bytes: string
        +SimpleProcIo(pid: string)
    }
    
    class ProcessInfoFunctions {
        +getProcList(context: QueryContext): set<string>
        +genProcess(pid: string, system_boot_time: uint64_t, context: QueryContext, results: TableRows)
        +readProcCMDLine(pid: string): string
        +readProcLink(attr: string, pid: string): string
        +getOnDisk(pid: string, path: string&): int
    }
    
    ProcessInfoFunctions --> SimpleProcStat: creates
    ProcessInfoFunctions --> SimpleProcIo: creates
```

The `genProcess` function combines data from both `SimpleProcStat` and `SimpleProcIo` to create a comprehensive row of process information.

Sources: [osquery/tables/system/linux/processes.cpp:265-353](), [osquery/tables/system/linux/processes.cpp:371-395](), [osquery/tables/system/linux/processes.cpp:449-522]()

### macOS Implementation

On macOS, process information is collected through various system APIs:

1. **Process List**: Retrieved using `proc_listpids`
2. **Basic Information**: Obtained with `proc_pidinfo` using `PROC_PIDTBSDINFO` and `PROC_PIDT_SHORTBSDINFO`
3. **Path Information**: From `proc_pidpath` and `proc_pidvnodepathinfo`
4. **Resource Usage**: From `proc_pid_rusage` with `RUSAGE_INFO_V2`
5. **Thread Count**: Using `PROC_PIDTASKINFO`
6. **Command Line**: Through `sysctl` with `KERN_PROCARGS2`

The macOS implementation uses several specialized functions to collect different aspects of process information:

```mermaid
flowchart TD
    genProcesses["genProcesses()"] --> getProcList["getProcList()"]
    genProcesses --> |"For each PID"| genProcCmdline["genProcCmdline()"]
    genProcesses --> |"For each PID"| genProcRootAndCWD["genProcRootAndCWD()"]
    genProcesses --> |"For each PID"| genProcCredAndStartTime["genProcCredAndStartTime()"]
    genProcesses --> |"For each PID"| genProcNamePathAndOnDisk["genProcNamePathAndOnDisk()"]
    genProcesses --> |"For each PID"| genProcResourceUsage["genProcResourceUsage()"]
    genProcesses --> |"For each PID"| genProcNumThreads["genProcNumThreads()"]
    genProcesses --> |"For each PID"| genProcUniquePid["genProcUniquePid()"]
    genProcesses --> |"For each PID"| genProcArch["genProcArch()"]
    
    genProcCmdline --> |"sysctl"| KERN_PROCARGS2["KERN_PROCARGS2"]
    genProcRootAndCWD --> |"proc_pidinfo"| PROC_PIDVNODEPATHINFO["PROC_PIDVNODEPATHINFO"]
    genProcCredAndStartTime --> |"proc_pidinfo"| PROC_PIDTBSDINFO["PROC_PIDTBSDINFO"]
    genProcNamePathAndOnDisk --> |"proc_pidpath"| getProcPath["getProcPath()"]
    genProcResourceUsage --> |"proc_pid_rusage"| RUSAGE_INFO_V2["RUSAGE_INFO_V2"]
    genProcNumThreads --> |"proc_pidinfo"| PROC_PIDTASKINFO["PROC_PIDTASKINFO"]
```

Sources: [osquery/tables/system/darwin/processes.cpp:498-532](), [osquery/tables/system/darwin/processes.cpp:110-168](), [osquery/tables/system/darwin/processes.cpp:450-496]()

## Process Memory Information

In addition to basic process information, osquery also provides access to detailed process memory mappings through the `process_memory_map` table. This table shows the memory regions used by processes, including their permissions, paths, and other attributes.

### Memory Map Schema

The process memory map table provides the following information:

| Column | Type | Description |
|--------|------|-------------|
| pid | INTEGER | Process ID |
| start | TEXT | Virtual start address (hex) |
| end | TEXT | Virtual end address (hex) |
| permissions | TEXT | Read/write/execute/private permissions |
| offset | BIGINT | Offset into mapped path |
| device | TEXT | Device ID (major:minor) |
| inode | INTEGER | Inode number (0 for uninitialized) |
| path | TEXT | Path to mapped file or region type |
| pseudo | INTEGER | Whether the path is a pseudo-path |

Sources: [specs/process_memory_map.table:1-13]()

### Memory Map Collection

Memory map collection also varies by platform:

```mermaid
flowchart TD
    query["SQL Query: SELECT * FROM process_memory_map"]
    result["Query Results"]
    
    subgraph "Linux Implementation"
        linuxMap["genProcessMap()"]
        procMaps["/proc/[pid]/maps"]
    end
    
    subgraph "macOS Implementation"
        macMap["genProcessMemoryMap()"]
        vmRegion["vm_region_recurse_64()"]
        dyldInfo["task_info(TASK_DYLD_INFO)"]
    end
    
    query --> linuxMap
    query --> macMap
    
    linuxMap --> procMaps
    macMap --> vmRegion
    macMap --> dyldInfo
    
    linuxMap --> result
    macMap --> result
```

On Linux, memory maps are read directly from `/proc/<pid>/maps`, while on macOS, they're collected using VM region APIs and dyld information.

Sources: [osquery/tables/system/linux/processes.cpp:195-236](), [osquery/tables/system/darwin/processes.cpp:726-807]()

## Process Environment Variables

Osquery also provides access to process environment variables through the `process_envs` table. This table shows key-value pairs of environment variables for each process.

### Environment Variable Collection

```mermaid
flowchart TD
    genProcessEnvs["genProcessEnvs()"] --> getProcList["getProcList()"]
    
    subgraph "Linux Implementation"
        linuxEnv["genProcessEnvironment()"]
        procEnvFile["/proc/[pid]/environ"]
    end
    
    subgraph "macOS Implementation"
        macEnv["getProcEnv()"]
        sysctl["sysctl(KERN_PROCARGS2)"]
    end
    
    genProcessEnvs --> |"For each PID"| linuxEnv
    genProcessEnvs --> |"For each PID"| macEnv
    
    linuxEnv --> procEnvFile
    macEnv --> sysctl
```

On Linux, environment variables are read from `/proc/<pid>/environ`, which contains null-terminated strings for each environment variable. On macOS, they're retrieved using the `sysctl` API with `KERN_PROCARGS2`.

Sources: [osquery/tables/system/linux/processes.cpp:174-193](), [osquery/tables/system/darwin/processes.cpp:385-424](), [osquery/tables/system/linux/processes.cpp:554-563](), [osquery/tables/system/darwin/processes.cpp:534-551]()

## Query Examples

Here are some examples of how to use the processes table in osquery:

1. Get information about a specific process by PID:
```sql
SELECT * FROM processes WHERE pid = 1;
```

2. Find all processes owned by a specific user:
```sql
SELECT pid, name, cmdline FROM processes WHERE uid = 1000;
```

3. Find processes consuming the most memory:
```sql
SELECT pid, name, resident_size FROM processes ORDER BY resident_size DESC LIMIT 10;
```

4. Find processes without an executable on disk (potentially suspicious):
```sql
SELECT pid, name, path FROM processes WHERE on_disk = 0;
```

5. Get process environment variables:
```sql
SELECT p.pid, p.name, e.key, e.value 
FROM processes p JOIN process_envs e ON p.pid = e.pid 
WHERE p.name = 'firefox';
```

6. Get memory maps for a specific process:
```sql
SELECT * FROM process_memory_map WHERE pid = 1234;
```

Sources: [specs/processes.table:53-55](), [specs/process_memory_map.table:15-17]()

## Performance Considerations

Process information collection can be resource-intensive, especially on systems with many processes. Osquery implements several optimizations:

1. **Query Constraints**: When a query specifies a particular PID, osquery will only collect information for that PID rather than all processes.
2. **Column Selection**: Certain resource-intensive fields (like `cgroup_path`) are only collected if explicitly requested in the query.
3. **Caching**: The processes table is marked as cacheable, allowing osquery to reuse results for a short period.

```mermaid
flowchart TD
    query["SQL Query: SELECT pid, name FROM processes WHERE pid = 123"]
    registry["Registry System"]
    table["Processes Table Plugin"]
    context["QueryContext with Constraints: pid=123"]
    procList["getProcList(context)"]
    limitedPids["Limited Set of PIDs: [123]"]
    genProcess["genProcess(123)"]
    result["Formatted Results"]
    
    query --> registry
    registry --> table
    table --> context
    context --> procList
    procList --> limitedPids
    limitedPids --> genProcess
    genProcess --> result
```

Sources: [osquery/tables/system/linux/processes.cpp:158-172](), [osquery/tables/system/linux/processes.cpp:474-476](), [specs/processes.table:51]()

## Platform-Specific Differences

While osquery attempts to provide a consistent interface across platforms, there are some notable differences in process information collection:

| Feature | Linux | macOS | Windows |
|---------|-------|-------|---------|
| Data Source | /proc filesystem | proc_* APIs, sysctl | Windows APIs |
| Memory Usage | VmRSS, VmSize | task_info | Windows performance APIs |
| Process Path | readlink(/proc/pid/exe) | proc_pidpath | GetModuleFileNameEx |
| Start Time | From /proc/pid/stat | pbi_start_tvsec | Process creation time |
| Resource Stats | From /proc/pid/io | rusage_info_v2 | GetProcessIoCounters |
| Unique Fields | cgroup_path | upid, cpu_type, translated | elevated_token, protection_type |

The main implementation differences stem from the fundamental ways each operating system exposes process information:

1. **Linux**: Relies heavily on the `/proc` filesystem, which provides text-based files containing process information.
2. **macOS**: Uses various C APIs like `proc_pidinfo()` and `sysctl()` to query process information.
3. **Windows**: Uses the Windows API and performance counters to gather process data.

Sources: [osquery/tables/system/linux/processes.cpp:241-395](), [osquery/tables/system/darwin/processes.cpp:110-168](), [specs/processes.table:32-50]()

## Summary

The Process Information system in osquery provides a powerful and consistent way to query detailed information about running processes across different operating systems. By abstracting platform-specific implementations behind a common SQL interface, osquery allows users to easily retrieve and analyze process data for system monitoring, security investigations, and other operational tasks.

---

# Page: Building and Deploying

# Building and Deploying

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/wiki/development/building.md](docs/wiki/development/building.md)
- [docs/wiki/installation/install-macos.md](docs/wiki/installation/install-macos.md)
- [libraries/cmake/formula/modules/utils.cmake](libraries/cmake/formula/modules/utils.cmake)
- [osquery/CMakeLists.txt](osquery/CMakeLists.txt)
- [osquery/config/CMakeLists.txt](osquery/config/CMakeLists.txt)
- [osquery/core/CMakeLists.txt](osquery/core/CMakeLists.txt)
- [osquery/database/CMakeLists.txt](osquery/database/CMakeLists.txt)
- [osquery/devtools/CMakeLists.txt](osquery/devtools/CMakeLists.txt)
- [osquery/dispatcher/CMakeLists.txt](osquery/dispatcher/CMakeLists.txt)
- [osquery/events/CMakeLists.txt](osquery/events/CMakeLists.txt)
- [osquery/filesystem/CMakeLists.txt](osquery/filesystem/CMakeLists.txt)
- [osquery/logger/CMakeLists.txt](osquery/logger/CMakeLists.txt)
- [osquery/registry/CMakeLists.txt](osquery/registry/CMakeLists.txt)
- [osquery/tables/CMakeLists.txt](osquery/tables/CMakeLists.txt)
- [tools/ci/Makefile](tools/ci/Makefile)
- [tools/ci/osquery-ubuntu20.04-toolchain.dockerfile](tools/ci/osquery-ubuntu20.04-toolchain.dockerfile)
- [tools/ci/scripts/install_openssl_formula_dependencies.ps1](tools/ci/scripts/install_openssl_formula_dependencies.ps1)
- [tools/deployment/certs.pem](tools/deployment/certs.pem)
- [tools/wel/osquery.rc.in](tools/wel/osquery.rc.in)
- [tools/windows_resources.rc.in](tools/windows_resources.rc.in)

</details>



This page provides detailed information about how to build osquery from source code and create deployment packages for various platforms. It covers the build system architecture, platform-specific build requirements, third-party dependency management, and packaging processes.

For information about deploying osquery in production environments, see [Command-line Tools](#6).

## Build System Architecture

The osquery build system uses CMake to manage the build process across multiple platforms (Linux, macOS, and Windows). The system handles source code compilation, third-party dependency management, and packaging for distribution.

```mermaid
flowchart TB
    subgraph "Source Code"
        src["Source Files"]
        specs["Table Specifications"]
        libs["Third-Party Libraries"]
    end
    
    subgraph "Build System"
        cmake["CMake Configuration"]
        codegen["Code Generation"]
        compiler["Compiler"]
        linker["Linker"]
    end
    
    subgraph "Artifacts"
        exec["Executables
        (osqueryi, osqueryd)"]
        packs["Query Packs"]
        certs["Certificate Store"]
        libs_built["Compiled Libraries"]
    end
    
    subgraph "Packaging"
        package["Packaging Tools"]
        deb["DEB Package"]
        rpm["RPM Package"]
        msi["MSI Package"]
        pkg["macOS Package"]
    end
    
    src --> cmake
    specs --> codegen
    codegen --> src
    libs --> cmake
    cmake --> compiler
    compiler --> linker
    linker --> exec
    exec --> package
    packs --> package
    certs --> package
    libs_built --> package
    package --> deb
    package --> rpm
    package --> msi
    package --> pkg
```

Sources: [CMakeLists.txt:1-219](), [docs/wiki/development/building.md:1-484]()

## Build Prerequisites

osquery requires the following tools and dependencies to build from source:

| Requirement | Version | Notes |
|-------------|---------|-------|
| Git | ≥ 2.14.0 | For source control |
| CMake | ≥ 3.21.4 | Build system |
| Python 3 | Any recent version | Used in build scripts |
| C++ Compiler | LLVM/Clang 9.0.1 (Linux), MSVC v142 (Windows), AppleClang (macOS) | Platform-specific |

Additionally, osquery requires at least 8GB of system memory for building to prevent compiler crashes during compilation of third-party dependencies.

Sources: [docs/wiki/development/building.md:10-17]()

## Building from Source

### Linux

Building on Linux requires the osquery toolchain, which provides a consistent build environment:

```bash
# Install the prerequisites
sudo apt install --no-install-recommends git python3 bison flex make

# Download and install the osquery toolchain
export ARCH=$(uname -m)
wget https://github.com/osquery/osquery-toolchain/releases/download/1.1.0/osquery-toolchain-1.1.0-${ARCH}.tar.xz
sudo tar xvf osquery-toolchain-1.1.0-${ARCH}.tar.xz -C /usr/local

# Download and install a newer CMake
wget https://cmake.org/files/v3.21/cmake-3.21.4-linux-${ARCH}.tar.gz
sudo tar xvf cmake-3.21.4-linux-${ARCH}.tar.gz -C /usr/local --strip 1

# Build osquery
git clone https://github.com/osquery/osquery
cd osquery
mkdir build; cd build
cmake -DOSQUERY_TOOLCHAIN_SYSROOT=/usr/local/osquery-toolchain ..
cmake --build . -j10 # where 10 is the number of parallel build jobs
```

Sources: [docs/wiki/development/building.md:19-52]()

### macOS

Building on macOS requires macOS 12 Monterey or newer and Xcode 14:

```bash
# Install prerequisites
xcode-select --install
brew install ccache git git-lfs cmake python clang-format flex bison

# Build osquery
git clone https://github.com/osquery/osquery
cd osquery
mkdir build; cd build
cmake -DCMAKE_OSX_DEPLOYMENT_TARGET=10.15 -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ ..
cmake --build . -j $(sysctl -n hw.ncpu)
```

Note that on macOS, some features like EndpointSecurity require special entitlements and code signing. Without these, certain tables (`es_process_events` and `es_process_file_events`) will be disabled at runtime.

Sources: [docs/wiki/development/building.md:54-106]()

### Windows

Building on Windows requires Visual Studio 2019 and additional tools:

```powershell
# Build
git clone https://github.com/osquery/osquery
cd osquery
mkdir build; cd build
cmake -G "Visual Studio 16 2019" -A x64 ..
cmake --build . --config RelWithDebInfo -j10
```

Windows-specific prerequisites include:
- Visual Studio 2019 (Build Tools or Community edition)
- Windows 10 SDK
- Git for Windows
- Python 3 (64-bit)
- Wix Toolset (for packaging)
- Strawberry Perl (for OpenSSL)

Sources: [docs/wiki/development/building.md:126-176](), [tools/ci/scripts/install_openssl_formula_dependencies.ps1:1-26]()

## Third-Party Dependencies Management

osquery manages third-party dependencies through CMake's `find_package` mechanism. Dependencies are specified in the main CMakeLists.txt and imported based on the target platform.

```mermaid
flowchart LR
    subgraph "CMake Import System"
        libraries["Library Definitions"]
        import["importLibraries()"]
        register["Register Targets"]
        alias["Create Aliases"]
    end
    
    subgraph "Dependencies by Platform"
        common["Common Libraries
        - openssl
        - boost
        - gflags
        - rocksdb
        - sqlite
        - thrift"]
        
        linux["Linux-specific
        - libaudit
        - libudev
        - librpm
        - util-linux"]
        
        macos["macOS-specific
        - OpenBSM"]
        
        windows["Windows-specific
        - krabsetw (if ETW enabled)"]
    end
    
    libraries --> import
    import --> register
    register --> alias
    common --- import
    linux --- import
    macos --- import
    windows --- import
```

The dependency management process:

1. The main CMakeLists.txt defines a list of required libraries per platform
2. The `importLibraries()` function processes this list and uses `find_package()` to locate each dependency
3. Each dependency gets imported with a standard `thirdparty_*` naming convention
4. The build system links components against these standardized targets

Sources: [CMakeLists.txt:87-216](), [libraries/cmake/formula/modules/utils.cmake:1-50]()

## Building with Options

osquery provides several build options to customize the final binary:

| Option | Default | Description |
|--------|---------|-------------|
| `OSQUERY_BUILD_TESTS` | OFF | Build with tests |
| `OSQUERY_BUILD_AWS` | ON | Include AWS integrations |
| `OSQUERY_BUILD_BPF` | ON (Linux) | Include BPF and eBPF features |
| `OSQUERY_BUILD_ETW` | OFF (Windows) | Include Windows ETW support |
| `OSQUERY_BUILD_DPKG` | OFF | Include DPKG support |
| `OSQUERY_ENABLE_CLANG_TIDY` | OFF | Enable clang-tidy code analysis |

To enable an option, add it to the CMake configure command:

```bash
cmake -DOSQUERY_BUILD_TESTS=ON ..
```

Sources: [CMakeLists.txt:126-148](), [osquery/events/CMakeLists.txt:67-78](), [osquery/events/CMakeLists.txt:118-123]()

## Package Creation

The packaging process occurs in two steps:

1. Generate package data from the osquery build
2. Create the platform-specific packages using a separate repository ([osquery-packaging](https://github.com/osquery/osquery-packaging))

```mermaid
flowchart TD
    subgraph "Step 1: Create Package Data"
        build["Build osquery"]
        install["cmake --build . --target install"]
        data["Package Data Directory"]
    end
    
    subgraph "Step 2: Generate Package"
        repo["osquery-packaging repository"]
        config["Configure CMake with package type"]
        package["Create package"]
    end
    
    subgraph "Package Contents"
        executables["Executables:
        - osqueryd
        - osqueryi"]
        certs["Certificate Store"]
        packs["Query Packs"]
        augeas["Augeas Lenses"]
        scripts["Platform Scripts"]
        services["Service Definitions"]
    end
    
    build --> install
    install --> data
    data --> config
    repo --> config
    config --> package
    package --> executables
    package --> certs
    package --> packs
    package --> augeas
    package --> scripts
    package --> services
```

### Linux Packages (DEB/RPM)

To create Linux packages:

```bash
# Step 1: Create package data
mkdir package_data
export DESTDIR=$(pwd)/package_data
cmake --build . --target install

# Step 2: Generate packages (requires osquery-packaging repo)
git clone https://github.com/osquery/osquery-packaging
cd osquery-packaging
mkdir build && cd build

# For DEB package
cmake -DCPACK_GENERATOR=DEB \
  -DOSQUERY_PACKAGE_VERSION=${OSQUERY_VERSION} \
  -DOSQUERY_DATA_PATH=${DESTDIR} \
  ..

# For RPM package
cmake -DCPACK_GENERATOR=RPM \
  -DOSQUERY_PACKAGE_VERSION=${OSQUERY_VERSION} \
  -DOSQUERY_DATA_PATH=${DESTDIR} \
  ..

cmake --build . --target package
```

Sources: [docs/wiki/development/building.md:335-435]()

### macOS Packages

For macOS, the process is similar but uses the `productbuild` generator:

```bash
cmake -DCPACK_GENERATOR=productbuild \
  -DOSQUERY_PACKAGE_VERSION=${OSQUERY_VERSION} \
  -DOSQUERY_DATA_PATH=${DESTDIR} \
  ../osquery-packaging

cmake --build . --target package
```

The macOS package installs osquery as an app bundle at `/opt/osquery/lib/osquery.app` with symlinks to the binaries in `/usr/local/bin`.

Sources: [docs/wiki/development/building.md:458-472](), [docs/wiki/installation/install-macos.md:1-76]()

### Windows Packages (MSI)

For Windows MSI packages:

```powershell
cmake -DCPACK_GENERATOR=WIX ^
  -DOSQUERY_PACKAGE_VERSION=%OSQUERY_VERSION% ^
  -DOSQUERY_DATA_PATH=%DESTDIR% ^
  -DOSQUERY_BITNESS=64 ^
  ..\osquery-packaging

cmake --build . --config Release --target package
```

Windows packages also include resources like Windows Event Log formatting definitions.

Sources: [docs/wiki/development/building.md:437-456](), [osquery/main/CMakeLists.txt:71-76](), [tools/windows_resources.rc.in:1-56]()

## Testing the Build

osquery includes a comprehensive test suite that can be executed after building:

```bash
# Build with tests enabled
cmake -DOSQUERY_BUILD_TESTS=ON ..
cmake --build .

# Run all tests
cmake --build . --target test

# Or with more verbose output
CTEST_OUTPUT_ON_FAILURE=1 cmake --build . --target test

# Run a specific test
ctest -R <testName> -V
```

For Windows, the process is slightly different:

```powershell
# Run tests
cmake --build . --config <RelWithDebInfo|Release|Debug> --target run_tests

# Run a specific test
$Env:GTEST_FILTER='windowsEventLog.*'
ctest -R tests_integration_tables-test -C RelWithDebInfo -V
```

Sources: [docs/wiki/development/building.md:178-233]()

## Code Formatting and Static Analysis

osquery uses various tools to maintain code quality:

1. **clang-format**: Used to format code
   ```bash
   # Check format
   cmake --build . --target format_check
   
   # Apply formatting
   cmake --build . --target format
   ```

2. **cppcheck**: Static analysis tool
   ```bash
   cmake --build . --target cppcheck
   ```

3. **clang-tidy**: More advanced static analysis (Linux only)
   ```bash
   # Configure with clang-tidy enabled
   cmake -DOSQUERY_ENABLE_CLANG_TIDY=ON ..
   
   # Optionally specify checks
   cmake -DOSQUERY_CLANG_TIDY_CHECKS=check1,check2 ..
   
   # Build (will run clang-tidy)
   cmake --build .
   ```

Sources: [docs/wiki/development/building.md:235-291]()

## Continuous Integration

osquery uses GitHub Actions for continuous integration, with separate workflows for different platforms. The CI system builds osquery with various configurations and runs the test suite to ensure compatibility.

For Linux CI, osquery uses a custom Docker container with the necessary build tools pre-installed:

```mermaid
flowchart TD
    subgraph "CI System"
        trigger["Commit/PR Trigger"]
        matrix["Build Matrix
        - Linux
        - macOS
        - Windows"]
        dependencies["Install Dependencies"]
        build["Build osquery"]
        test["Run Tests"]
        publish["Publish Artifacts"]
    end
    
    trigger --> matrix
    matrix --> dependencies
    dependencies --> build
    build --> test
    test --> publish
```

Sources: [tools/ci/Makefile:1-23](), [tools/ci/osquery-ubuntu20.04-toolchain.dockerfile:1-77]()

## Build Performance Considerations

When building osquery, consider these performance tips:

1. Use parallel builds with `-j N` where N is the number of CPU cores
2. Enable ccache by installing it before building to speed up rebuilds
3. Ensure at least 8GB of RAM to prevent compiler crashes
4. For faster testing, run specific tests rather than the full suite
5. Use a fast SSD for compilation to improve I/O performance

osquery's build system automatically configures ccache if available, which significantly reduces rebuild times.

Sources: [docs/wiki/development/building.md:474-484](), [cmake/ccache.cmake]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/wiki/development/building.md](docs/wiki/development/building.md)
- [docs/wiki/installation/install-macos.md](docs/wiki/installation/install-macos.md)
- [libraries/cmake/formula/modules/utils.cmake](libraries/cmake/formula/modules/utils.cmake)
- [osquery/CMakeLists.txt](osquery/CMakeLists.txt)
- [osquery/config/CMakeLists.txt](osquery/config/CMakeLists.txt)
- [osquery/core/CMakeLists.txt](osquery/core/CMakeLists.txt)
- [osquery/database/CMakeLists.txt](osquery/database/CMakeLists.txt)
- [osquery/devtools/CMakeLists.txt](osquery/devtools/CMakeLists.txt)
- [osquery/dispatcher/CMakeLists.txt](osquery/dispatcher/CMakeLists.txt)
- [osquery/events/CMakeLists.txt](osquery/events/CMakeLists.txt)
- [osquery/filesystem/CMakeLists.txt](osquery/filesystem/CMakeLists.txt)
- [osquery/logger/CMakeLists.txt](osquery/logger/CMakeLists.txt)
- [osquery/registry/CMakeLists.txt](osquery/registry/CMakeLists.txt)
- [osquery/tables/CMakeLists.txt](osquery/tables/CMakeLists.txt)
- [tools/ci/Makefile](tools/ci/Makefile)
- [tools/ci/osquery-ubuntu20.04-toolchain.dockerfile](tools/ci/osquery-ubuntu20.04-toolchain.dockerfile)
- [tools/ci/scripts/install_openssl_formula_dependencies.ps1](tools/ci/scripts/install_openssl_formula_dependencies.ps1)
- [tools/deployment/certs.pem](tools/deployment/certs.pem)
- [tools/wel/osquery.rc.in](tools/wel/osquery.rc.in)
- [tools/windows_resources.rc.in](tools/windows_resources.rc.in)

</details>



The osquery build system provides the infrastructure for compiling, testing, and packaging the osquery project across multiple platforms. This page explains how osquery's CMake-based build system works, its structure, and how to use it effectively. For information about building osquery from source, see the detailed platform-specific instructions in [Building and Deploying](#8).

## Overview

Osquery uses CMake (minimum version 3.21.4) as its build system. The build system handles:

1. Configuration of build settings and feature flags
2. Platform-specific adaptations (Linux, macOS, Windows)
3. Management of third-party dependencies
4. Compilation of osquery core libraries and executables
5. Building and running tests
6. Packaging for distribution

The default build type is `RelWithDebInfo` (optimizations enabled with debug symbols) and can be changed during the CMake configuration phase.

## Build System Architecture

The build system is organized hierarchically, with the root `CMakeLists.txt` file orchestrating the entire build process.

```mermaid
graph TD
    MainCMake["Root CMakeLists.txt"] --> Utilities["cmake/utilities.cmake"]
    MainCMake --> Toolchain["cmake/toolchain.cmake"]
    MainCMake --> Globals["cmake/globals.cmake"]
    MainCMake --> Options["cmake/options.cmake"]
    MainCMake --> Ccache["cmake/ccache.cmake"]
    MainCMake --> Flags["cmake/flags.cmake"]
    MainCMake --> Directives["Installation Directives"]
    
    subgraph "Main Directories"
        MainCMake --> Libraries["libraries/"]
        MainCMake --> Osquery["osquery/"]
        MainCMake --> Plugins["plugins/"]
        MainCMake --> Tools["tools/"]
        MainCMake --> Specs["specs/"]
        MainCMake --> External["external/"]
        MainCMake --> Tests["tests/"]
    end
    
    subgraph "Core Components"
        Osquery --> Core["osquery/core/"]
        Osquery --> Process["osquery/process/"]
        Osquery --> Profiler["osquery/profiler/"]
        Osquery --> Dispatcher["osquery/dispatcher/"]
        Osquery --> SQL["osquery/sql/"]
        Osquery --> SDK["osquery/sdk/"]
        Osquery --> Monitoring["osquery/numeric_monitoring/"]
        Osquery --> Registry["osquery/registry/"]
        Osquery --> Logger["osquery/logger/"]
        Osquery --> Distributed["osquery/distributed/"]
        Osquery --> Carver["osquery/carver/"]
        Osquery --> Tables["osquery/tables/"]
        Osquery --> Hashing["osquery/hashing/"]
        Osquery --> Remote["osquery/remote/"]
        Osquery --> Config["osquery/config/"]
        Osquery --> Utils["osquery/utils/"]
        Osquery --> Filesystem["osquery/filesystem/"]
        Osquery --> Database["osquery/database/"]
        Osquery --> Main["osquery/main/"]
        Osquery --> DevTools["osquery/devtools/"]
        Osquery --> Extensions["osquery/extensions/"]
        Osquery --> Events["osquery/events/"]
        Osquery --> Experimental["osquery/experimental/"]
        Osquery --> System["osquery/system/"]
        Osquery --> Worker["osquery/worker/"]
    end
```

Sources: [CMakeLists.txt:1-219](), [osquery/CMakeLists.txt:1-79]()

## Build Process Flow

The build process follows a standard CMake pattern but with osquery-specific customizations:

```mermaid
sequenceDiagram
    participant User
    participant CMake as "CMake Configuration"
    participant Component as "Component Build"
    participant Target as "Target Generation"
    participant Test as "Testing"
    participant Package as "Packaging"
    
    User->>CMake: cmake -B build
    activate CMake
    CMake->>CMake: Process toolchain settings
    CMake->>CMake: Load utilities and globals
    CMake->>CMake: Configure options
    CMake->>CMake: Set compiler flags
    CMake->>CMake: Find/build third-party libraries
    CMake->>Component: Add subdirectories
    deactivate CMake
    
    activate Component
    Component->>Component: build core libraries
    Component->>Component: build plugin libraries
    Component->>Component: build table implementations
    Component->>Target: Create executable targets
    deactivate Component
    
    activate Target
    Target->>Target: Generate osqueryd
    Target->>Target: Create osqueryi symlink
    deactivate Target
    
    User->>Test: cmake --build build --target test
    activate Test
    Test->>Test: Run unit tests
    Test->>Test: Run integration tests
    deactivate Test
    
    User->>Package: Installation/Packaging
    activate Package
    Package->>Package: Create distribution package
    Package->>User: Final package 
    deactivate Package
```

Sources: [CMakeLists.txt:32-85](), [osquery/CMakeLists.txt:38-72]()

## Key Components and Targets

The build system generates several key targets:

| Target Type | Description |
|-------------|-------------|
| `osqueryd` | The main osquery daemon executable |
| `osqueryi` | Symbolic link to osqueryd for interactive shell mode |
| `osquery_core` | Core functionality library |
| `osquery_tables_*` | Table implementation libraries |
| `osquery_events_*` | Event framework libraries |
| `osquery_registry` | Registry system library |
| `osquery_database` | Database access library |
| `osquery_filesystem` | Filesystem access library |
| Unit tests | Per-module test executables |

Sources: [osquery/CMakeLists.txt:38-72](), [osquery/core/CMakeLists.txt:73-162](), [osquery/events/CMakeLists.txt:17-84]()

## Third-Party Dependencies Management

Osquery uses a sophisticated system to manage third-party dependencies:

```mermaid
graph TD
    Root["importLibraries()"]
    Descriptors["library_descriptor_list"]
    Targets["Target Creation"]
    
    Root --> Descriptors
    Root --> PlatformCheck["Platform Compatibility Check"]
    PlatformCheck --> FindPackage["find_package()"]
    FindPackage --> TargetExists["Target Existence Check"]
    
    TargetExists --> |"Target exists"| AliasTgt["Create alias target"]
    TargetExists --> |"Legacy variables exist"| InterfaceTgt["Create INTERFACE target"]
    TargetExists --> |"No target found"| Error["Error handling"]
    
    AliasTgt --> Targets
    InterfaceTgt --> Targets
    
    Targets --> Dependencies["thirdparty_libraries target"]
```

The system processes a list of library descriptors that specify platform compatibility and library names. It creates consistent targets with a `thirdparty_` prefix regardless of how the library is found or imported.

Sources: [CMakeLists.txt:87-215]()

## Library Structure and Component Dependencies

Osquery's components have carefully managed dependencies:

```mermaid
graph TD
    subgraph "Executables"
        osqueryd["osqueryd"]
        osqueryi["osqueryi (symlink)"]
    end
    
    subgraph "Core Libraries"
        main["osquery_main"]
        core["osquery_core"]
        core_init["osquery_core_init"]
        core_sql["osquery_core_sql"]
        tables["osquery_tables_tableimplementations"]
        events["osquery_events"]
        events_registry["osquery_events_eventsregistry"]
        registry["osquery_registry"]
        dispatcher["osquery_dispatcher"]
        dispatcher_scheduler["osquery_dispatcher_scheduler"]
        filesystem["osquery_filesystem"]
        database["osquery_database"]
        database_ephemeral["osquery_database_ephemeral"]
        logger["osquery_logger"]
        logger_datalogger["osquery_logger_datalogger"]
        config["osquery_config"]
    end
    
    osqueryd --> main
    main --> core_init
    core_init --> core
    core_init --> config
    core_init --> extensions
    core_init --> distributed
    
    core --> core_sql
    core --> process
    core --> filesystem
    core --> registry
    core --> utils
    
    events --> events_registry
    events_registry --> core
    events_registry --> config
    events_registry --> dispatcher
    events_registry --> sql
    
    tables --> events
    tables --> filesystem
    tables --> core
    
    logger_datalogger --> core
    logger_datalogger --> core_plugins
    logger_datalogger --> database
    logger_datalogger --> events_registry
    logger_datalogger --> filesystem
    
    config --> events_registry
    config --> filesystem
    config --> registry
    
    database --> database_ephemeral
    database --> core
```

Sources: [osquery/CMakeLists.txt:1-79](), [osquery/core/CMakeLists.txt:19-68](), [osquery/events/CMakeLists.txt:228-263](), [osquery/logger/CMakeLists.txt:33-54](), [osquery/filesystem/CMakeLists.txt:59-96](), [osquery/config/CMakeLists.txt:17-51](), [osquery/database/CMakeLists.txt:19-55](), [osquery/dispatcher/CMakeLists.txt:42-73](), [osquery/registry/CMakeLists.txt:18-42]()

## Platform-Specific Building

The build system accommodates key differences between supported platforms:

| Platform | Toolchain | Special Handling | 
|----------|-----------|------------------|
| Linux | osquery-toolchain or system compiler | Custom toolchain sysroot, Linux-specific libraries |
| macOS | Xcode/AppleClang | macOS deployment target, code signing for EndpointSecurity features |
| Windows | MSVC v142 | Windows-specific resource files, long path handling |

Each platform has specific compiler requirements and features that are enabled or disabled conditionally:

```mermaid
graph TD
    subgraph "Platform Detection"
        cmake{"Platform Check"}
        cmake -->|"PLATFORM_LINUX"| linux["Linux-specific code"]
        cmake -->|"PLATFORM_MACOS"| macos["macOS-specific code"]
        cmake -->|"PLATFORM_WINDOWS"| windows["Windows-specific code"]
        cmake -->|"PLATFORM_POSIX"| posix["POSIX-specific code"]
    end
    
    subgraph "Conditional Features"
        features{"Feature Flags"}
        features -->|"OSQUERY_BUILD_AWS"| aws["AWS SDK integration"]
        features -->|"OSQUERY_BUILD_BPF"| bpf["BPF event monitoring"]
        features -->|"OSQUERY_BUILD_TESTS"| tests["Test targets"]
        features -->|"OSQUERY_BUILD_ETW"| etw["ETW support (Windows)"]
        features -->|"OSQUERY_BUILD_DPKG"| dpkg["DPKG support (Linux)"]
    end
    
    linux --> libaudit["thirdparty_libaudit"]
    linux --> libudev["thirdparty_libudev"]
    linux --> utillinux["thirdparty_util-linux"]
    
    macos --> codesign["Optional: Code Signing"]
    
    windows --> wel["Windows Event Log Integration"]
    windows -->|"OSQUERY_BUILD_ETW"| krabsetw["thirdparty_krabsetw"]
```

Sources: [CMakeLists.txt:44-54](), [CMakeLists.txt:126-147](), [osquery/events/CMakeLists.txt:18-127](), [docs/wiki/development/building.md:18-157]()

## Build Options and Configuration

The build system provides various configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `CMAKE_BUILD_TYPE` | Build type | `RelWithDebInfo` |
| `OSQUERY_BUILD_TESTS` | Build test targets | OFF |
| `OSQUERY_TOOLCHAIN_SYSROOT` | Path to toolchain (Linux) | - |
| `OSQUERY_BUILD_AWS` | AWS SDK integration | OFF |
| `OSQUERY_BUILD_BPF` | BPF event monitoring | OFF |
| `OSQUERY_BUILD_ETW` | ETW support (Windows) | OFF |
| `OSQUERY_BUILD_DPKG` | DPKG support (Linux) | OFF |
| `OSQUERY_ENABLE_CLANG_TIDY` | Enable clang-tidy checks | OFF |
| `CMAKE_OSX_DEPLOYMENT_TARGET` | macOS minimum version | - |

These options can be specified during the CMake configuration phase:

```
cmake -DOSQUERY_BUILD_TESTS=ON -DOSQUERY_BUILD_AWS=ON -B build
```

Sources: [docs/wiki/development/building.md:8-17](), [docs/wiki/development/building.md:179-207]()

## Testing Framework Integration

The build system includes comprehensive testing capabilities:

```mermaid
graph TD
    TestOption["OSQUERY_BUILD_TESTS=ON"]
    TestOption --> UnitTests["Unit Test Targets"]
    TestOption --> Integration["Integration Test Targets"]
    
    UnitTests --> CTest["CTest Integration"]
    Integration --> CTest
    
    UnitTests --> CoreTests["osquery_core_tests-test"]
    UnitTests --> EventsTests["osquery_events_tests-test"]
    UnitTests --> LoggerTests["osquery_logger_tests-test"]
    UnitTests --> FilesystemTests["osquery_filesystem_filesystemtests-test"]
    UnitTests --> ConfigTests["osquery_config_tests-test"]
    UnitTests --> DatabaseTests["osquery_database_tests-test"]
    UnitTests --> DispatcherTests["osquery_dispatcher_tests-test"]
    UnitTests --> RegistryTests["osquery_registry_tests-test"]
    UnitTests --> DevtoolsTests["osquery_devtools_tests_printertests-test"]
    
    CTest --> RunTests["cmake --build . --target test"]
    CTest --> SingleTest["ctest -R <testname> -V"]
```

Sources: [osquery/core/CMakeLists.txt:157-161](), [osquery/events/CMakeLists.txt:204-223](), [osquery/logger/CMakeLists.txt:53](), [osquery/filesystem/CMakeLists.txt:91-96](), [osquery/config/CMakeLists.txt:41-49](), [osquery/database/CMakeLists.txt:39-40](), [osquery/dispatcher/CMakeLists.txt:38-72](), [osquery/registry/CMakeLists.txt:41](), [osquery/devtools/CMakeLists.txt:43](), [docs/wiki/development/building.md:179-233]()

## Packaging System

Although the detailed packaging logic has been moved to a separate repository (osquery-packaging), the primary build system includes support for preparing installation data:

```mermaid
graph TD
    Build["Build osquery"]
    Destination["Create destination folder"]
    Install["Install target"]
    PackagingRepo["osquery-packaging repository"]
    FinalPackage["Platform-specific package"]
    
    Build --> Destination
    Destination --> |"Set DESTDIR"| Install
    Install --> |"Prepare package data"| PackagingRepo
    PackagingRepo --> |"Generate package"| FinalPackage
    
    FinalPackage --> |"DEB"| DebPkg["Debian/Ubuntu package"]
    FinalPackage --> |"RPM"| RpmPkg["RPM package"]
    FinalPackage --> |"MSI"| MsiPkg["Windows installer"]
    FinalPackage --> |"PKG"| MacPkg["macOS package"]
    FinalPackage --> |"TGZ"| TarPkg["Tarball"]
```

The installation target places files in the appropriate directory structure that will be consumed by the packaging tools:

- Executables (`osqueryd`, `osqueryi`)
- Augeas lenses
- Certificate store
- Example query packs
- Log directories
- Platform-specific service files (systemd, LaunchDaemon, etc.)

Sources: [docs/wiki/development/building.md:335-472]()

## Continuous Integration Support

The build system includes support for CI/CD workflows:

- Docker container definitions for consistent build environments
- Code formatting targets (`format_check`, `format`)
- Static analysis integration (cppcheck, clang-tidy)
- Cross-platform and cross-architecture builds

Sources: [tools/ci/osquery-ubuntu20.04-toolchain.dockerfile:1-78](), [tools/ci/Makefile:1-23](), [docs/wiki/development/building.md:235-290]()

## Best Practices

When working with the osquery build system:

1. Use the recommended toolchain for your platform (osquery-toolchain on Linux, Xcode on macOS, Visual Studio 2019 on Windows)
2. Specify build options during the CMake configuration phase
3. Build with multiple cores to speed up compilation (`-j` on Linux/macOS, `/MP` on Windows)
4. Run tests to verify your changes (`cmake --build . --target test`)
5. Format code before committing (`cmake --build . --target format`)
6. Use platform-specific installation paths when developing new features

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Long paths on Windows | Enable long path support in registry or build in a shorter path |
| macOS EndpointSecurity | Code signing with appropriate entitlements required for full functionality |
| Missing third-party libraries | Check platform compatibility in library_descriptor_list |
| Compiler errors | Ensure you're using a supported compiler (clang on Linux/macOS, MSVC on Windows) |

Sources: [docs/wiki/development/building.md:130-135](), [docs/wiki/development/building.md:93-126]()

---

# Page: Third-party Dependencies

# Third-party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [libraries/cmake/formula/openssl/CMakeLists.txt](libraries/cmake/formula/openssl/CMakeLists.txt)
- [libraries/cmake/source/expat/CMakeLists.txt](libraries/cmake/source/expat/CMakeLists.txt)
- [libraries/cmake/source/expat/README.md](libraries/cmake/source/expat/README.md)
- [libraries/cmake/source/expat/config/aarch64/expat_config.h](libraries/cmake/source/expat/config/aarch64/expat_config.h)
- [libraries/cmake/source/expat/config/x86_64/expat_config.h](libraries/cmake/source/expat/config/x86_64/expat_config.h)
- [libraries/cmake/source/sqlite/CMakeLists.txt](libraries/cmake/source/sqlite/CMakeLists.txt)
- [libraries/cmake/source/zlib/CMakeLists.txt](libraries/cmake/source/zlib/CMakeLists.txt)
- [libraries/cmake/source/zlib/README.md](libraries/cmake/source/zlib/README.md)
- [libraries/third_party_libraries_manifest.json](libraries/third_party_libraries_manifest.json)
- [osquery/CMakeLists.txt](osquery/CMakeLists.txt)
- [osquery/config/CMakeLists.txt](osquery/config/CMakeLists.txt)
- [osquery/core/CMakeLists.txt](osquery/core/CMakeLists.txt)
- [osquery/database/CMakeLists.txt](osquery/database/CMakeLists.txt)
- [osquery/devtools/CMakeLists.txt](osquery/devtools/CMakeLists.txt)
- [osquery/dispatcher/CMakeLists.txt](osquery/dispatcher/CMakeLists.txt)
- [osquery/events/CMakeLists.txt](osquery/events/CMakeLists.txt)
- [osquery/filesystem/CMakeLists.txt](osquery/filesystem/CMakeLists.txt)
- [osquery/logger/CMakeLists.txt](osquery/logger/CMakeLists.txt)
- [osquery/registry/CMakeLists.txt](osquery/registry/CMakeLists.txt)
- [osquery/tables/CMakeLists.txt](osquery/tables/CMakeLists.txt)

</details>



This page documents how osquery manages and integrates external libraries into its codebase. It explains the dependency management system, the build process for third-party libraries, and provides an overview of the key dependencies used throughout osquery.

For information about the overall build system, see [Build System](#8.1). For information about packaging osquery for distribution, see [Packaging](#8.3).

## Dependency Management Overview

Osquery relies on numerous third-party libraries to provide core functionality, from database operations to networking capabilities. These dependencies are managed through a combination of:

1. A dependency manifest file
2. CMake-based build and integration system
3. Platform-specific configurations

The project prioritizes static linking of dependencies to create self-contained binaries, ensuring consistent behavior across deployments.

```mermaid
flowchart TD
    subgraph "Dependency Definition"
        manifest["third_party_libraries_manifest.json"]
        cmakeImport["importLibraries() in CMakeLists.txt"]
    end

    subgraph "Library Sources"
        sourceBuilds["Source-built Libraries"]
        formulaBuilds["Formula-built Libraries"]
    end

    subgraph "Integration"
        thirdparty["thirdparty_libraries Target"]
        osqueryCore["Osquery Core Components"]
    end

    manifest --> cmakeImport
    cmakeImport --> sourceBuilds
    cmakeImport --> formulaBuilds
    sourceBuilds --> thirdparty
    formulaBuilds --> thirdparty
    thirdparty --> osqueryCore
```

Sources: [CMakeLists.txt:87-215](), [libraries/third_party_libraries_manifest.json:1-342]()

## Dependency Manifest

Osquery maintains a comprehensive manifest of third-party libraries in `libraries/third_party_libraries_manifest.json`. This file contains metadata for each dependency, including:

- Product name and vendor
- Version or specific commit hash
- Known CVEs that are acknowledged but accepted

This manifest serves as both documentation and a source of truth for security scanning tools to verify library versions and track known vulnerabilities.

Example entry from the manifest:

```json
"openssl": {
  "product": "openssl",
  "vendor": "openssl",
  "version": "3.4.1",
  "ignored-cves": []
},
```

The manifest currently includes over 40 third-party libraries, ranging from cryptography and compression utilities to database engines and platform-specific components.

Sources: [libraries/third_party_libraries_manifest.json:1-342]()

## Integration with Build System

Osquery's build system integrates third-party dependencies through a custom CMake mechanism defined in the root `CMakeLists.txt` file. The `importLibraries()` function processes a list of libraries with their supported platforms.

### Library Import Process

```mermaid
flowchart TD
    start["Start importLibraries()"]
    createTarget["Create thirdparty_libraries Target"]
    parseLib["Parse Library Descriptor"]
    checkPlatform["Check Platform Support"]
    findPackage["Find Package"]
    checkTarget["Check Target Type"]
    createAlias["Create Alias Target"]
    createInterface["Create Interface Target"]
    addDep["Add to thirdparty_libraries"]
    
    start --> createTarget
    createTarget --> parseLib
    parseLib --> checkPlatform
    
    checkPlatform -->|Supported| findPackage
    checkPlatform -->|Not Supported| parseLib
    
    findPackage --> checkTarget
    
    checkTarget -->|Existing thirdparty_X| addDep
    checkTarget -->|Target X Exists| createAlias --> addDep
    checkTarget -->|X_LIBRARIES Variables| createInterface --> addDep
    
    addDep --> parseLib
```

The import system handles three scenarios:
1. The library already has a `thirdparty_X` target
2. The library has a direct target that needs an alias
3. The library exports variables that need to be wrapped in an interface target

Sources: [CMakeLists.txt:87-215]()

### Platform-Specific Dependencies

Osquery carefully manages platform-specific dependencies, ensuring that only relevant libraries are included for each target platform:

| Platform | Specific Dependencies |
|----------|----------------------|
| Linux    | libaudit, libcryptsetup, libdevmapper, librpm, libudev, libiptables, expat, dbus, libcap |
| macOS    | diskarbitration, libmagic |
| Windows  | krabsetw (ETW support) |

Optional features like BPF (eBPF), AWS support, DPKG package parsing, and ETW events are handled through conditional dependency inclusion.

Sources: [CMakeLists.txt:95-124](), [osquery/events/CMakeLists.txt:18-78]()

## Library Build Types

Osquery uses two primary approaches to building third-party libraries:

```mermaid
flowchart LR
    subgraph "Third-Party Library Sources"
        source["Source-built Libraries"]
        formula["Formula-built Libraries"]
    end
    
    subgraph "Build Process Types"
        inTree["In-tree CMake Build"]
        external["External Build Process"]
        patch["Patched Builds"]
    end
    
    subgraph "Integration"
        static["Static Libraries"]
        interface["CMake Interface Targets"]
    end
    
    source --> inTree
    formula --> external
    source --> patch
    
    inTree --> static
    external --> static
    patch --> static
    
    static --> interface
```

### Source-built Libraries

Libraries like SQLite, zlib, and expat are built directly from source using custom CMake configurations. This approach allows osquery to:

1. Apply specific compilation flags and definitions
2. Enable or disable features as needed
3. Ensure consistent behavior across platforms

For example, SQLite is built with specific parameters to enhance performance:

```
SQLITE_MAX_VARIABLE_NUMBER=250000
SQLITE_ENABLE_COLUMN_METADATA
SQLITE_SECURE_DELETE
SQLITE_ENABLE_DBSTAT_VTAB
SQLITE_SOUNDEX
SQLITE_ENABLE_EXPLAIN_COMMENTS
```

Sources: [libraries/cmake/source/sqlite/CMakeLists.txt:1-54](), [libraries/cmake/source/zlib/CMakeLists.txt:1-68]()

### Formula-built Libraries

More complex libraries like OpenSSL are built using a "formula" approach, which uses CMake's ExternalProject feature to download, configure, and build the library with project-specific options.

OpenSSL, for example, is configured with platform-specific settings and options like:

```
no-ssl3
no-asm
no-shared
no-weak-ssl-ciphers
no-comp
enable-cms
```

Sources: [libraries/cmake/formula/openssl/CMakeLists.txt:1-238]()

## Cross-Platform Considerations

Building third-party libraries consistently across different platforms requires careful management of platform-specific configurations:

### Linux-specific Considerations

Linux builds may require:
- Setting specific compilation flags
- Using a custom toolchain with sysroot
- Handling architecture differences (x86_64 vs AArch64)

For example, zlib on Linux includes specific defines:
```
_LARGEFILE64_SOURCE=1
```

### macOS-specific Considerations

macOS builds often require:
- Setting deployment target flags (-mmacosx-version-min)
- Managing SDK paths
- Platform-specific configurations for both Intel and Apple Silicon

### Windows-specific Considerations

Windows builds typically involve:
- Using different compiler toolchains
- Special handling for import/export definitions
- Different linking mechanisms

Sources: [libraries/cmake/source/zlib/README.md:1-91](), [libraries/cmake/formula/openssl/CMakeLists.txt:30-184]()

## Core Dependencies by Function

Osquery's third-party dependencies can be categorized by their primary function within the system:

```mermaid
graph TD
    subgraph "Database and Storage"
        sqlite["sqlite (3.42.0)"]
        rocksdb["rocksdb (6.22.1)"]
    end

    subgraph "Security and Cryptography"
        openssl["openssl (3.4.1)"]
        yara["yara (4.2.3)"]
        libgcrypt["libgcrypt (1.8.1)"]
    end

    subgraph "Compression and Archives"
        zlib["zlib (1.3)"]
        lz4["lz4 (1.9.4)"]
        zstd["zstd (1.4.0)"]
        bzip2["bzip2 (1.0.8)"]
        lzma["lzma (5.4.4)"]
        libarchive["libarchive (3.6.2)"]
    end

    subgraph "Data Parsing and Serialization"
        rapidjson["rapidjson (1.1.0)"]
        boost["boost (1.77.0)"]
        thrift["thrift (0.17.0)"]
    end

    subgraph "Process and System Access"
        libaudit["libaudit (Linux)"]
        libcap["libcap (Linux)"]
        udev["libudev (Linux)"]
        krabsetw["krabsetw (Windows)"]
    end

    subgraph "Cloud and Networking"
        awssdk["aws-sdk-cpp"]
        librdkafka["librdkafka (1.8.0)"]
    end
```

Sources: [libraries/third_party_libraries_manifest.json:1-342](), [CMakeLists.txt:87-124]()

## Integration with osquery Components

Different osquery components rely on specific third-party libraries to provide their functionality:

```mermaid
flowchart LR
    subgraph "Core Components"
        core["osquery_core"]
        events["osquery_events"]
        tables["osquery_tables"]
        filesystem["osquery_filesystem"]
        logger["osquery_logger"]
    end

    subgraph "Third-Party Libraries"
        openssl["thirdparty_openssl"]
        sqlite["thirdparty_sqlite"]
        boost["thirdparty_boost"]
        glog["thirdparty_glog"]
        rapidjson["thirdparty_rapidjson"]
        libmagic["thirdparty_libmagic"]
        libarchive["thirdparty_libarchive"]
        zlib["thirdparty_zlib"]
        yara["thirdparty_yara"]
    end

    core --> openssl
    core --> sqlite
    core --> glog
    
    events --> boost
    
    filesystem --> libarchive
    filesystem --> zlib
    
    tables --> yara
    tables --> libmagic
    
    logger --> glog
```

Sources: [osquery/core/CMakeLists.txt:96-118](), [osquery/events/CMakeLists.txt:87-121](), [osquery/filesystem/CMakeLists.txt:59-80](), [osquery/logger/CMakeLists.txt:18-33](), [osquery/tables/CMakeLists.txt:23-54]()

## Dependency Version Management and Security

Osquery handles security vulnerabilities in third-party libraries through:

1. Regular updates to newer library versions
2. Documenting known CVEs in the manifest file
3. Selectively ignoring specific CVEs when they don't apply to osquery's usage

The `ignored-cves` field in the manifest allows the team to acknowledge vulnerabilities that have been evaluated and determined not to affect osquery's security posture.

For example, `libarchive` lists several ignored CVEs:
```json
"ignored-cves": [
  "CVE-2023-30571",
  "CVE-2024-37407",
  "CVE-2024-48957",
  "CVE-2024-48958",
  "CVE-2024-26256"
]
```

Sources: [libraries/third_party_libraries_manifest.json:129-141]()

## Dependency Build Customization

Many dependencies require specific configurations to work optimally with osquery. Some notable examples include:

### OpenSSL Configuration

OpenSSL is configured with specific security-focused options:
- Disabling weak SSL ciphers
- Disabling legacy SSL3
- Enabling CMS
- Disabling shared libraries in favor of static linking

Additionally, OpenSSL 3.x is configured with API compatibility for 1.1.1 to ensure library compatibility:
```cpp
// Set compatibility to openssl 1.1.1 APIs until all the libraries are updated to work with openssl 3.x
target_compile_definitions(thirdparty_openssl INTERFACE
  OPENSSL_API_COMPAT=10101
)
```

### SQLite Enhancements

SQLite is compiled with performance-enhancing options:
- Increased variable number limits
- Enabled column metadata support
- Enabled database statistics virtual tables
- Added SOUNDEX support for improved text searching

Sources: [libraries/cmake/formula/openssl/CMakeLists.txt:12-19](), [libraries/cmake/formula/openssl/CMakeLists.txt:232-235](), [libraries/cmake/source/sqlite/CMakeLists.txt:12-22]()

## Conclusion

Osquery's approach to third-party dependencies prioritizes security, performance, and cross-platform compatibility. By carefully managing library versions, applying custom configurations, and documenting security considerations, the project ensures that its dependencies enhance functionality without compromising security or stability.

The build system's flexible approach to library integration allows osquery to handle a diverse set of dependencies while maintaining consistent behavior across platforms.

---

# Page: Packaging

# Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Vagrantfile](Vagrantfile)
- [docs/wiki/development/building.md](docs/wiki/development/building.md)
- [docs/wiki/installation/install-macos.md](docs/wiki/installation/install-macos.md)
- [libraries/cmake/formula/modules/utils.cmake](libraries/cmake/formula/modules/utils.cmake)
- [tools/ci/Makefile](tools/ci/Makefile)
- [tools/ci/osquery-ubuntu20.04-toolchain.dockerfile](tools/ci/osquery-ubuntu20.04-toolchain.dockerfile)
- [tools/ci/scripts/install_openssl_formula_dependencies.ps1](tools/ci/scripts/install_openssl_formula_dependencies.ps1)
- [tools/deployment/certs.pem](tools/deployment/certs.pem)
- [tools/wel/osquery.rc.in](tools/wel/osquery.rc.in)
- [tools/windows_resources.rc.in](tools/windows_resources.rc.in)

</details>



This document explains the process of creating platform-specific installation packages for osquery. It covers how to generate package data from a built osquery instance and how to create installable packages for different operating systems including Linux, macOS, and Windows. For information about building osquery from source, see [Build System](#8.1).

## Overview of Packaging Process

The osquery packaging process is separate from the build process and uses a dedicated repository, [osquery-packaging](https://github.com/osquery/osquery-packaging). This approach allows maintainers to easily re-generate officially supported packages without going through the entire build process, which is especially useful when applying code signing from a protected machine.

Packages are created in two steps:
1. Generate package data from a built osquery instance
2. Use the osquery-packaging repository to create the actual platform-specific installation packages

```mermaid
flowchart TD
    subgraph "osquery Repository"
        A["Build osquery"]
        B["Generate Package Data"]
    end
    
    subgraph "osquery-packaging Repository"
        C["Package Creation"]
        D["Linux Packages\nDEB, RPM, TGZ"]
        E["Windows Packages\nMSI, NuGet"]
        F["macOS Packages\nPKG, TGZ"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
```

Sources: [docs/wiki/development/building.md:336-342]()

## Generating Package Data

Before creating packages, you need to generate the package data:

1. Build osquery (see [Build System](#8.1))
2. Create a destination folder for package data
3. Set the path in the `DESTDIR` environment variable
4. Run the `install` target

```bash
# From your build folder
mkdir package_data
export DESTDIR=$(pwd)/package_data
cmake --build . --target install
```

On Windows:
```powershell
# From your build folder
mkdir package_data
set DESTDIR=path  # cmd.exe
$Env:DESTDIR=path  # PowerShell
cmake --build . --target install --config Release
```

Sources: [docs/wiki/development/building.md:343-354]()

### Package Data Contents

The package data generated contains:

| Component | Description |
|-----------|-------------|
| Executables | `osqueryd`, `osqueryi` |
| Augeas lenses | Provided by third-party dependency |
| OpenSSL cert store | Default/fallback certificate store |
| Example query packs | From the repository |
| Logging folders | Required directory structures |
| Platform-specific files | Scripts, service definitions, etc. |
| Package control files | Configuration for package generation |

For Windows, the package data includes management scripts: `osqueryctl` and `manage-osqueryd.ps1`.

For Linux, the package data includes systemd units with initd script wrappers.

For macOS, the package data includes a LaunchDaemon unit.

Sources: [docs/wiki/development/building.md:355-367](), [tools/deployment/certs.pem]()

## Identifying the osquery Version

Before creating packages, identify the osquery version:

**Linux, macOS:**
```bash
cd osquery_source_folder
git fetch --tags
export OSQUERY_VERSION=$(git describe --tags --always)
```

**Windows:**
```batch
cd osquery_source_folder
git fetch --tags
git describe --tags --abbrev=0
set OSQUERY_VERSION=<version_here>
```

Sources: [docs/wiki/development/building.md:369-388]()

## Creating Packages

### Prerequisites

For building the packages, you'll need to install the required dependencies:

For RPM packages on Linux:
```bash
sudo apt install binutils elfutils
```

For Windows packages:
```powershell
# Install Strawberry Perl (required for OpenSSL)
# Run tools/ci/scripts/install_openssl_formula_dependencies.ps1 or manually download
```

Sources: [docs/wiki/development/building.md:391-405](), [tools/ci/scripts/install_openssl_formula_dependencies.ps1]()

### Package Creation Workflow

```mermaid
flowchart TB
    A["Package Data\n(DESTDIR)"] --> B["osquery-packaging\nRepository"]
    B --> C["CMake Configure"]
    C -- "CPACK_GENERATOR=DEB" --> D["Debian Packages"]
    C -- "CPACK_GENERATOR=RPM" --> E["RPM Packages"]
    C -- "CPACK_GENERATOR=TGZ" --> F["Tarball Packages"]
    C -- "CPACK_GENERATOR=WIX" --> G["Windows MSI"]
    C -- "CPACK_GENERATOR=NuGet" --> H["NuGet Packages"]
    C -- "CPACK_GENERATOR=productbuild" --> I["macOS PKG"]
    
    subgraph "Common Variables"
        V1["OSQUERY_VERSION"]
        V2["OSQUERY_DATA_PATH (DESTDIR)"]
    end
    
    V1 --> C
    V2 --> C
```

Sources: [docs/wiki/development/building.md:407-412]()

### Creating Linux Packages

When generating packages, the install path is determined by:
- `CMAKE_INSTALL_PREFIX` (default: `/usr/local/`) for TGZ packages
- `CMAKE_PACKAGING_INSTALL_PREFIX` (default: `/usr/`) for DEB or RPM packages

Linux-specific parameters:
- `CPACK_GENERATOR`: Either `DEB`, `RPM` or `TGZ`
- `OSQUERY_SOURCE_DIRECTORY_LIST`: Optional list of paths for debuginfo packages

```bash
cmake -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DCPACK_GENERATOR=DEB \
  -DOSQUERY_PACKAGE_VERSION=${OSQUERY_VERSION} \
  -DOSQUERY_DATA_PATH=${DESTDIR} \
  -DOSQUERY_SOURCE_DIRECTORY_LIST="osquery-src-path;osquery-build-path" \
  ../osquery-packaging

cmake --build . --target package
```

Sources: [docs/wiki/development/building.md:412-434]()

### Creating Windows Packages

Windows-specific parameters:
- `CPACK_GENERATOR`: Either `WIX` or `NuGet`
- `OSQUERY_BITNESS`: Either 32 or 64, depending on which architecture was built

Note: The NuGet and WIX generators only support the `a.b.c` version format. If the commit being built is not tagged, consider using `git describe --tags --abbrev=0`.

```batch
call "C:\Program Files (x86)\Microsoft Visual Studio\2019\Enterprise\VC\Auxiliary\Build\vcvars64.bat"

cmake -DCMAKE_BUILD_TYPE=Release ^
  -DCPACK_GENERATOR=WIX ^
  -DOSQUERY_PACKAGE_VERSION=%OSQUERY_VERSION% ^
  -DOSQUERY_DATA_PATH=%DESTDIR% ^
  -DOSQUERY_BITNESS=64 ^
  ..\osquery-packaging

cmake --build . --config Release --target package
```

Windows packages include resource information like version, company name, and copyright information as defined in [tools/windows_resources.rc.in]().

Sources: [docs/wiki/development/building.md:435-456](), [tools/windows_resources.rc.in]()

### Creating macOS Packages

macOS-specific parameters:
- `CPACK_GENERATOR`: Either `productbuild` (PKG files) or `TGZ`

```bash
cmake -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DCPACK_GENERATOR=productbuild \
  -DOSQUERY_PACKAGE_VERSION=${OSQUERY_VERSION} \
  -DOSQUERY_DATA_PATH=${DESTDIR} \
  ../osquery-packaging

cmake --build . --target package
```

Sources: [docs/wiki/development/building.md:457-472]()

## Package Installation Structure

The package installation structures vary by platform:

### Linux (DEB/RPM)

```mermaid
graph TD
    subgraph "Linux Installation"
        A["/usr/bin/osqueryi"]
        B["/usr/bin/osqueryd"]
        C["/usr/share/osquery/"]
        D["/etc/osquery/"]
        E["/var/log/osquery/"]
        F["/usr/lib/systemd/system/"]
    end
    
    C --> C1["Lenses/"]
    C --> C2["packs/"]
    C --> C3["certs.pem"]
    
    D --> D1["osquery.conf"]
    D --> D2["osquery.flags"]
    
    F --> F1["osqueryd.service"]
```

### macOS (PKG)

```mermaid
graph TD
    subgraph "macOS Installation"
        A["/usr/local/bin/osqueryi"] --> A1["/opt/osquery/lib/osquery.app/Contents/MacOS/osqueryd"]
        B["/usr/local/bin/osqueryctl"] --> B1["/opt/osquery/lib/osquery.app/Contents/Resources/osqueryctl"]
        C["/opt/osquery/lib/osquery.app"]
        D["/private/var/osquery/"]
        E["/private/var/log/osquery/"]
    end
    
    D --> D1["packs/"]
    D --> D2["lenses/"]
    D --> D3["osquery.example.conf"]
    D --> D4["io.osquery.agent.plist"]
```

### Windows (MSI)

```mermaid
graph TD
    subgraph "Windows Installation"
        A["C:\\Program Files\\osquery\\"]
        F["C:\\ProgramData\\osquery\\"]
    end
    
    A --> A1["osqueryi.exe"]
    A --> A2["osqueryd.exe"]
    A --> A3["osqueryctl.exe"]
    A --> A4["manage-osqueryd.ps1"]
    A --> A5["certs.pem"]
    
    F --> F1["log\\"]
    F --> F2["osquery.conf"]
    F --> F3["osquery.flags"]
    F --> F4["packs\\"]
```

Sources: [docs/wiki/development/building.md:355-367](), [docs/wiki/installation/install-macos.md:17-26]()

## Special Packaging Considerations

### Code Signing

Packages may require code signing, especially for production deployment:

- **Windows**: MSI packages typically require digital signatures for enterprise distribution
- **macOS**: Applications require code signing for Gatekeeper, and notarization for newer macOS versions
- **Linux**: RPM packages may be signed with GPG keys

For macOS, certain features like EndpointSecurity APIs require special entitlements:

```
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>com.apple.developer.endpoint-security.client</key>
    <true/>
</dict>
</plist>
```

Sources: [docs/wiki/development/building.md:92-124]()

### Integration with CI/CD

The osquery project provides Docker containers for building consistently in CI environments:

```bash
# Building a container for local testing
docker buildx build --platform linux/amd64 --load -t osquerybuilder:x86 -f tools/ci/osquery-ubuntu20.04-toolchain.dockerfile .
```

Sources: [tools/ci/Makefile](), [tools/ci/osquery-ubuntu20.04-toolchain.dockerfile]()

## Package Testing

After building packages, it's important to test them in isolation to verify they work correctly:

1. Install the package on a clean system
2. Verify file permissions and ownership
3. Check service registration and startup
4. Run basic osquery commands to ensure functionality
5. Test upgrade paths from previous versions

For example, on Linux you might test:
```bash
# Install the DEB package
sudo dpkg -i osquery_${OSQUERY_VERSION}_amd64.deb

# Verify osqueryi works
osqueryi "SELECT version FROM osquery_info;"

# Check the service status
sudo systemctl status osqueryd
```

Sources: [docs/wiki/development/building.md]()

## Conclusion

The osquery packaging system allows for creating consistent, platform-specific installation packages for distribution. By separating the build and packaging processes, the project maintainers can more easily manage releases and apply security measures like code signing without rebuilding from source. The packaging structure ensures that osquery is installed correctly with all necessary components and permissions on each supported platform.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cleanup_ec2_runners.yml](.github/workflows/cleanup_ec2_runners.yml)
- [.github/workflows/cve_scan_runner.yml](.github/workflows/cve_scan_runner.yml)
- [.github/workflows/hosted_runners.yml](.github/workflows/hosted_runners.yml)
- [.github/workflows/self_hosted_runners.yml](.github/workflows/self_hosted_runners.yml)
- [docs/wiki/development/cve-scan.md](docs/wiki/development/cve-scan.md)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-c-common/windows/aarch64/include/aws/common/config.h](libraries/cmake/source/aws-sdk-cpp/config/aws-c-common/windows/aarch64/include/aws/common/config.h)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/SDKConfig.h](libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/SDKConfig.h)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/VersionConfig.h](libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/VersionConfig.h)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-crt-cpp/windows/aarch64/aws/crt/Config.h](libraries/cmake/source/aws-sdk-cpp/config/aws-crt-cpp/windows/aarch64/aws/crt/Config.h)
- [osquery/process/posix/process.cpp](osquery/process/posix/process.cpp)
- [osquery/process/windows/process.cpp](osquery/process/windows/process.cpp)
- [tools/analysis/profile.py](tools/analysis/profile.py)
- [tools/ci/scripts/cve/osquery/__init__.py](tools/ci/scripts/cve/osquery/__init__.py)
- [tools/ci/scripts/cve/osquery/github_api.py](tools/ci/scripts/cve/osquery/github_api.py)
- [tools/ci/scripts/cve/osquery/manifest_api.py](tools/ci/scripts/cve/osquery/manifest_api.py)
- [tools/ci/scripts/cve/requirements.txt](tools/ci/scripts/cve/requirements.txt)
- [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py](tools/ci/scripts/cve/third_party_libraries_cves_scanner.py)
- [tools/ci/scripts/cve/validate_manifest_libraries_versions.py](tools/ci/scripts/cve/validate_manifest_libraries_versions.py)
- [tools/ci/scripts/macos/package_tests.sh](tools/ci/scripts/macos/package_tests.sh)
- [tools/tests/CMakeLists.txt](tools/tests/CMakeLists.txt)
- [tools/tests/test_additional.py](tools/tests/test_additional.py)
- [tools/tests/test_base.py](tools/tests/test_base.py)
- [tools/tests/test_example_queries.py](tools/tests/test_example_queries.py)
- [tools/tests/test_extensions.py](tools/tests/test_extensions.py)
- [tools/tests/test_osqueryd.py](tools/tests/test_osqueryd.py)
- [tools/tests/test_osqueryi.py](tools/tests/test_osqueryi.py)
- [tools/tests/test_release.py](tools/tests/test_release.py)
- [tools/tests/test_windows_service.py](tools/tests/test_windows_service.py)
- [tools/tests/utils.py](tools/tests/utils.py)

</details>



This page provides an overview of the tools, frameworks, and best practices for developing osquery. It covers the testing framework, continuous integration/continuous deployment (CI/CD) system, and security vulnerability scanning. For information about building osquery from source, see [Building and Deploying](#8).

## Development Environment

Setting up a proper development environment is the first step to contributing to osquery. The project uses a variety of tools for testing, building, and analyzing code.

### Prerequisites

The following tools are required for osquery development:

| Platform | Tools |
|----------|-------|
| All | Git, CMake (3.21.4+), Python (3.7+) |
| Linux | GCC (10+) or Clang (11+), ccache |
| macOS | Xcode Command Line Tools, ccache |
| Windows | Visual Studio 2019+, Windows SDK |

### Key Python Packages

For testing and development tasks, the following Python packages are required:

```
pexpect==3.3
psutil
timeout_decorator
six
thrift==0.11.0
```

Sources: [tools/tests/test_base.py:77-91](), [tools/tests/requirements.txt]()

## Testing Framework

The testing framework in osquery consists of both C++ unit tests and Python integration tests. The Python test framework is particularly extensive and provides infrastructure for testing the osquery daemon and shell.

```mermaid
graph TD
    subgraph "Python Testing Framework"
        Tester["Tester Class"] --> SequentialTestLoader["Sequential Test Loader"]
        Tester --> SelectedTestLoader["Selected Test Loader"]
        
        SequentialTestLoader --> unittest["Python unittest"]
        SelectedTestLoader --> unittest
        
        subprocess["subprocess"] --> ProcRunner["ProcRunner Class"]
        
        ProcRunner --> OsqueryWrapper["OsqueryWrapper"]
        ProcRunner --> ProcessGenerator["ProcessGenerator"]

        EXClient["EXClient"] --> Thrift["Thrift Communication"]
        
        ProcessGenerator --> QueryTester["QueryTester"]
        ProcessGenerator --> DaemonTests["Daemon Tests"]
        ProcessGenerator --> ExtensionTests["Extension Tests"]
    end

    subgraph "Test Types"
        unitTests["C++ Unit Tests"] 
        integrationTests["Python Integration Tests"]
        
        integrationTests --> DaemonTests
        integrationTests --> ShellTests["Shell Tests"]
        integrationTests --> ExtensionTests
    end
```

Sources: [tools/tests/test_base.py](), [tools/tests/test_osqueryd.py](), [tools/tests/test_osqueryi.py](), [tools/tests/test_extensions.py]()

### Test Execution Flow

The main entry point for running tests is through the `Tester` class, which handles parsing command-line arguments and executing the selected tests.

```mermaid
sequenceDiagram
    participant User
    participant Tester as "Tester Class"
    participant TestLoader as "Test Loader"
    participant TestCase as "Test Cases"
    participant OsqueryWrapper as "OsqueryWrapper"
    participant Osqueryd as "osqueryd Process"
    
    User->>Tester: Execute test script
    Tester->>Tester: Parse arguments
    Tester->>TestLoader: Load test cases
    
    alt Selected specific tests
        TestLoader->>TestLoader: Load selected tests
    else Run all tests
        TestLoader->>TestLoader: Load all tests sequentially
    end
    
    TestLoader->>TestCase: Initialize test cases
    TestCase->>OsqueryWrapper: Create osquery process
    OsqueryWrapper->>Osqueryd: Spawn process
    Osqueryd-->>OsqueryWrapper: Return handle
    
    TestCase->>Osqueryd: Execute test operations
    Osqueryd-->>TestCase: Return results
    
    TestCase->>TestCase: Assert expectations
    TestCase-->>Tester: Report test results
    Tester-->>User: Display test summary
```

Sources: [tools/tests/test_base.py:576-638]()

### Key Testing Classes

| Class | Purpose |
|-------|---------|
| `Tester` | Main entry point for test execution |
| `OsqueryWrapper` | Wrapper for the osquery interactive shell |
| `ProcRunner` | Helper for running subprocess operations |
| `ProcessGenerator` | Base class for testing with osquery processes |
| `EXClient` | Client for Thrift extension communication |
| `QueryTester` | Testing class for running SQL queries |

Sources: [tools/tests/test_base.py:158-176](), [tools/tests/test_base.py:225-317](), [tools/tests/test_base.py:456-518](), [tools/tests/test_base.py:661-694]()

### Writing Integration Tests

Integration tests typically extend one of the base classes provided by the framework:

1. `ProcessGenerator`: For tests that need to spawn osquery processes
2. `QueryTester`: For tests that execute SQL queries against osquery

Example test class structure:

```python
class ExampleTests(test_base.ProcessGenerator, unittest.TestCase):
    def setUp(self):
        super().setUp()
        # Initialize test environment
        
    def test_example_feature(self):
        # Run osquery daemon with specific flags
        daemon = self._run_daemon({"disable_watchdog": True})
        self.assertTrue(daemon.isAlive())
        
        # Execute test logic
        
        # Clean up
        daemon.kill()
        
    def tearDown(self):
        # Clean up resources
        super().tearDown()
```

Sources: [tools/tests/test_osqueryd.py:22-166](), [tools/tests/test_extensions.py:27-282]()

## CI/CD System

Osquery uses GitHub Actions for continuous integration and deployment across multiple platforms. The CI/CD system automates build, test, and package creation for each supported platform.

### CI/CD Workflow Architecture

```mermaid
graph TD
    subgraph "Triggers"
        PR["Pull Request"] --> Workflow
        Push["Push to main/master"] --> Workflow
        Schedule["Daily Schedule"] --> Workflow
    end
    
    subgraph "Workflow"
        Workflow["GitHub Actions Workflow"]
        Workflow --> CodeCheck["Code Style Check"]
        Workflow --> LibrariesCheck["Libraries Manifest Check"]
        
        CodeCheck --> Build
        LibrariesCheck --> Build
        
        Build["Build Jobs"]
        Build --> LinuxBuild["Linux Build"]
        Build --> MacOSBuild["macOS Build"]
        Build --> WindowsBuild["Windows Build"]
        
        LinuxBuild --> LinuxTest["Linux Test"]
        MacOSBuild --> MacOSTest["macOS Test"]
        WindowsBuild --> WindowsTest["Windows Test"]
        
        LinuxTest --> LinuxPackage["Linux Package"]
        MacOSTest --> MacOSPackage["macOS Package"]
        WindowsTest --> WindowsPackage["Windows Package"]
    end
    
    subgraph "Artifacts"
        LinuxPackage --> DEBPackage["DEB Package"]
        LinuxPackage --> RPMPackage["RPM Package"]
        LinuxPackage --> TGZPackage["TGZ Package"]
        
        MacOSPackage --> PKGPackage["PKG Package"]
        MacOSPackage --> MacTGZPackage["macOS TGZ Package"]
        
        WindowsPackage --> MSIPackage["MSI Package"]
        WindowsPackage --> WindowsZIPPackage["Windows ZIP Package"]
    end
```

Sources: [.github/workflows/hosted_runners.yml](), [.github/workflows/self_hosted_runners.yml]()

### Build Matrix Configuration

The CI system builds osquery with multiple configurations across supported platforms:

| Platform | Architectures | Build Types |
|----------|---------------|-------------|
| Linux    | x86_64, aarch64 | Release, RelWithDebInfo, Debug |
| macOS    | x86_64, arm64 | Release, Debug |
| Windows  | x64, arm64 | Release |

Sources: [.github/workflows/hosted_runners.yml:253-256](), [.github/workflows/hosted_runners.yml:540-542](), [.github/workflows/hosted_runners.yml:970-971](), [.github/workflows/self_hosted_runners.yml:193-200]()

### Build and Test Flow

```mermaid
flowchart TD
    Start["Code Change"] --> CodeCheck["Code Style Check"]
    Start --> ManifestCheck["Library Manifest Check"]
    
    CodeCheck --> BuildCheck{Checks Passed?}
    ManifestCheck --> BuildCheck
    
    BuildCheck -->|No| FailBuild["Build Failed"]
    BuildCheck -->|Yes| ParallelBuilds["Start Parallel Builds"]
    
    ParallelBuilds --> LinuxBuild["Linux Build"]
    ParallelBuilds --> MacOSBuild["macOS Build"]
    ParallelBuilds --> WindowsBuild["Windows Build"]
    
    LinuxBuild --> LinuxTest["Run Linux Tests"]
    MacOSBuild --> MacOSTest["Run macOS Tests"]
    WindowsBuild --> WindowsTest["Run Windows Tests"]
    
    LinuxTest --> LinuxTestPass{Tests Passed?}
    MacOSTest --> MacOSTestPass{Tests Passed?}
    WindowsTest --> WindowsTestPass{Tests Passed?}
    
    LinuxTestPass -->|No| FailBuild
    MacOSTestPass -->|No| FailBuild
    WindowsTestPass -->|No| FailBuild
    
    LinuxTestPass -->|Yes| LinuxPackage["Create Linux Packages"]
    MacOSTestPass -->|Yes| MacOSPackage["Create macOS Packages"]
    WindowsTestPass -->|Yes| WindowsPackage["Create Windows Packages"]
    
    LinuxPackage --> UploadArtifacts["Upload Artifacts"]
    MacOSPackage --> UploadArtifacts
    WindowsPackage --> UploadArtifacts
```

Sources: [.github/workflows/hosted_runners.yml:40-67](), [.github/workflows/hosted_runners.yml:250-525](), [.github/workflows/hosted_runners.yml:530-792](), [.github/workflows/hosted_runners.yml:960-1566]()

## CVE Scanning

Osquery uses an automated system to scan for CVEs (Common Vulnerabilities and Exposures) in its third-party dependencies. This process helps maintain security by identifying and addressing vulnerabilities.

### CVE Scanning Architecture

```mermaid
graph TD
    subgraph "CVE Scanning System"
        Scanner["CVE Scanner"]
        Manifest["Third-Party Libraries Manifest"]
        Validator["Manifest Validator"]
        NIST["NIST NVD API"]
        GitHub["GitHub API"]
        
        Scanner --> Manifest
        Scanner --> NIST
        Scanner --> GitHub
        
        Validator --> Manifest
        Validator --> GitRepo["Git Repository"]
    end
    
    subgraph "Workflow"
        DailyTrigger["Daily Schedule"] --> RunScanner["Run CVE Scanner"]
        PRTrigger["Pull Request"] --> RunValidator["Run Manifest Validator"]
        
        RunScanner --> FindVulnerabilities["Find Vulnerabilities"]
        FindVulnerabilities --> CreateIssues["Create GitHub Issues"]
        
        RunValidator --> ValidateFormat["Validate Manifest Format"]
        RunValidator --> ValidateVersions["Validate Library Versions"]
    end
```

Sources: [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py](), [tools/ci/scripts/cve/validate_manifest_libraries_versions.py](), [.github/workflows/cve_scan_runner.yml]()

### CVE Scanning Process

The CVE scanning process uses a manifest file that contains metadata about third-party libraries. It validates this manifest against the current state of the repository and scans for vulnerabilities.

1. **Manifest Validation**: Ensures that the manifest format is correct and that library versions match what's in the repository.
2. **Vulnerability Scanning**: Uses the NIST National Vulnerability Database (NVD) API to find vulnerabilities in the libraries.
3. **Issue Creation**: Creates GitHub issues for found vulnerabilities with appropriate labels.

Sources: [tools/ci/scripts/cve/validate_manifest_libraries_versions.py:28-87](), [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py:40-107](), [docs/wiki/development/cve-scan.md]()

### Library Manifest Structure

The library manifest (`libraries/third_party_libraries_manifest.json`) contains metadata for each third-party library:

| Field | Description |
|-------|-------------|
| `product` | Library product name (as used in CPE) |
| `vendor` | Library vendor name (as used in CPE) |
| `version` | Library version |
| `commit` | Git commit hash for the library |
| `ignored-cves` | List of CVE IDs to ignore |

Sources: [tools/ci/scripts/cve/validate_manifest_libraries_versions.py:51-89](), [docs/wiki/development/cve-scan.md:14-21]()

## Profiling and Analysis

Osquery includes tools for profiling and analyzing performance to help developers identify bottlenecks and optimize code.

### Profile Tool Architecture

```mermaid
graph TD
    subgraph "Profile Tool"
        ProfileScript["profile.py"]
        RunQuery["Run Query"]
        MeasurePerformance["Measure Performance"]
        GenerateReport["Generate Report"]
        
        ProfileScript --> RunQuery
        RunQuery --> MeasurePerformance
        MeasurePerformance --> GenerateReport
        
        ProfileScript --> LeakCheck["Check Memory Leaks"]
        LeakCheck --> Valgrind["Valgrind (Linux)"]
        LeakCheck --> Leaks["leaks (macOS)"]
    end
    
    subgraph "Metrics"
        MeasurePerformance --> CPUTime["CPU Time"]
        MeasurePerformance --> Memory["Memory Usage"]
        MeasurePerformance --> Duration["Query Duration"]
        MeasurePerformance --> FDs["File Descriptors"]
    end
```

Sources: [tools/analysis/profile.py]()

### Using the Profiling Tool

The profile tool can analyze individual queries, tables, or configurations:

```bash
# Profile a single query
./tools/analysis/profile.py --query "SELECT * FROM processes" --count 10

# Profile a specific table
./tools/analysis/profile.py --tables ./specs --restrict processes

# Check for memory leaks
./tools/analysis/profile.py --leaks --query "SELECT * FROM processes" 
```

Sources: [tools/analysis/profile.py:235-391]()

### Performance Metrics

The profiling tool captures several key metrics:

| Metric | Description | Thresholds |
|--------|-------------|------------|
| `utilization` | CPU utilization percentage | 8%, 20%, 50% |
| `cpu_time` | Total CPU time (user + system) | 0.4s, 1s, 10s |
| `memory` | RSS memory usage | 8MB, 12MB, 24MB |
| `fds` | Number of file descriptors | 10, 20, 50 |
| `duration` | Query execution time | 0.8s, 1s, 3s |

Sources: [tools/analysis/profile.py:28-35](), [tools/analysis/profile.py:155-180]()

## Development Workflow

### Pull Request Process

```mermaid
flowchart TD
    Start["Fork Repository"] --> Clone["Clone Fork"]
    Clone --> Branch["Create Feature Branch"]
    Branch --> Code["Make Changes"]
    Code --> Test["Run Local Tests"]
    Test --> Push["Push to Fork"]
    Push --> PR["Create Pull Request"]
    
    PR --> CIChecks["CI Checks Run"]
    CIChecks --> CIResult{CI Passed?}
    
    CIResult -->|No| FixIssues["Fix Issues"]
    FixIssues --> Push
    
    CIResult -->|Yes| CodeReview["Code Review"]
    CodeReview --> ReviewResult{Review Passed?}
    
    ReviewResult -->|No| FixIssues
    ReviewResult -->|Yes| Merge["Merge PR"]
```

### Code Style and Formatting

Osquery enforces code style and formatting through automated checks. The project uses clang-format for C++ code formatting.

To check code formatting:
```bash
cmake -G "Unix Makefiles" -DOSQUERY_ENABLE_FORMAT_ONLY=ON
cmake --build . --target format_check
```

To automatically format code:
```bash
cmake --build . --target format
```

Sources: [.github/workflows/hosted_runners.yml:87-101]()

### Working with Third-Party Libraries

When updating a third-party library to address a CVE:

1. Update the library code (usually a git submodule)
2. Update the library manifest with the new version and commit hash
3. Link the PR to any relevant CVE issues
4. Run and pass the manifest validation check

Sources: [docs/wiki/development/cve-scan.md:13-32]()

## Additional Development Tools

### Debugging

For debugging osquery, you can use:
- Debug builds (`cmake -DCMAKE_BUILD_TYPE=Debug`)
- Verbose logging (`--verbose`)
- Watchdog disabled mode (`--disable_watchdog=true`)

### Cross-Platform Development

Osquery's testing framework includes tools for testing across platforms:

- Platform-agnostic test helpers in `test_base.py`
- Platform-specific test utilities in the respective test files
- Cross-platform Python utilities in `utils.py`

Sources: [tools/tests/utils.py:64-69](), [tools/tests/test_base.py:26-36]()

### Extension Development

For developing osquery extensions:

1. Use the extension template from examples
2. Test with the extension test framework
3. Use the `--extensions_socket` flag to specify the socket path for communication

Sources: [tools/tests/test_extensions.py:74-135]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/analysis/profile.py](tools/analysis/profile.py)
- [tools/tests/CMakeLists.txt](tools/tests/CMakeLists.txt)
- [tools/tests/test_additional.py](tools/tests/test_additional.py)
- [tools/tests/test_base.py](tools/tests/test_base.py)
- [tools/tests/test_example_queries.py](tools/tests/test_example_queries.py)
- [tools/tests/test_extensions.py](tools/tests/test_extensions.py)
- [tools/tests/test_osqueryd.py](tools/tests/test_osqueryd.py)
- [tools/tests/test_osqueryi.py](tools/tests/test_osqueryi.py)
- [tools/tests/test_release.py](tools/tests/test_release.py)
- [tools/tests/test_windows_service.py](tools/tests/test_windows_service.py)
- [tools/tests/utils.py](tools/tests/utils.py)

</details>



This document describes the osquery testing framework, which provides tools and utilities for writing and running tests for osquery components. It covers the test infrastructure, how tests are organized, and how to run tests. For information about continuous integration and deployment, see [CI/CD System](#9.2).

## Overview

The osquery testing framework uses Python to provide a robust environment for testing various osquery components. It includes test utilities for spawning and managing osquery processes, executing queries, and verifying results. The framework supports both unit and integration testing approaches.

```mermaid
graph TD
    subgraph "Testing Framework Components"
        test_base["test_base.py"]
        utils["utils.py"]
        test_classes["Test Classes"]
        test_utils["Test Utilities"]
    end

    subgraph "Test Types"
        unit["Unit Tests"]
        integration["Integration Tests"]
        performance["Performance Tests"]
    end

    subgraph "Test Targets"
        osqueryi["osqueryi Tests"]
        osqueryd["osqueryd Tests"]
        extensions["Extensions Tests"]
        tables["Table Tests"]
    end

    test_base --> test_classes
    test_base --> test_utils
    utils --> test_utils
    
    test_classes --> unit
    test_classes --> integration
    test_utils --> performance
    
    unit --> osqueryi
    unit --> tables
    integration --> osqueryd
    integration --> extensions
    
    performance --> osqueryd
    performance --> osqueryi
```

Sources: [tools/tests/test_base.py:1-758](), [tools/tests/utils.py:1-237]()

## Core Testing Components

The testing framework is built on Python's unittest framework with custom extensions specific to osquery's needs.

### Key Classes and Utilities

```mermaid
classDiagram
    class ProcessGenerator {
        +setUp()
        +tearDown()
        +_run_daemon()
        +_run_extension()
    }
    
    class OsqueryWrapper {
        +run_query()
        +run_command()
    }
    
    class ProcRunner {
        +run()
        +requireStarted()
        +kill()
        +isAlive()
        +isDead()
    }
    
    class QueryTester {
        +setUp()
        +tearDown()
        +_execute()
        +_execute_set()
    }
    
    class EXClient {
        +open()
        +close()
        +getEM()
        +getEX()
    }
    
    class Tester {
        +run()
    }
    
    ProcessGenerator <|-- QueryTester
    QueryTester --> EXClient
    ProcessGenerator --> ProcRunner
    Tester --> ProcessGenerator
    OsqueryWrapper --> ProcRunner
```

Sources: [tools/tests/test_base.py:225-317](), [tools/tests/test_base.py:158-222](), [tools/tests/test_base.py:456-518](), [tools/tests/test_base.py:661-695](), [tools/tests/test_base.py:576-638]()

#### ProcessGenerator

The `ProcessGenerator` class is the foundation for most test classes. It provides methods to:

- Spawn osquery daemon processes with custom configurations
- Launch extension processes
- Manage the lifecycle of test processes
- Clean up processes after tests

```python
class ProcessGenerator(object):
    def setUp(self):
        # Initialize the test environment
        
    def _run_daemon(self, options={}, silent=False, options_only={}, overwrite={}):
        # Start an osquery daemon process with specified options
        
    def _run_extension(self, timeout=0, path=None, silent=False):
        # Start an osquery extension process
        
    def tearDown(self):
        # Clean up child processes
```

Sources: [tools/tests/test_base.py:383-453]()

#### QueryTester

The `QueryTester` class extends `ProcessGenerator` and provides specialized methods for testing SQL queries:

```python
class QueryTester(ProcessGenerator, unittest.TestCase):
    def setUp(self):
        # Set up a daemon and client for query testing
        
    def _execute(self, query):
        # Execute a single query and return results
        
    def _execute_set(self, queries):
        # Execute multiple queries and print results
```

Sources: [tools/tests/test_base.py:661-695]()

#### OsqueryWrapper

The `OsqueryWrapper` class provides a Python interface to the osqueryi shell:

```python
class OsqueryWrapper(REPLWrapper):
    def run_query(self, query):
        # Run a query and parse the results into a list of dictionaries
```

Sources: [tools/tests/test_base.py:158-222]()

#### EXClient

The `EXClient` class provides a Thrift client interface for communicating with the osquery extension manager:

```python
class EXClient(object):
    def open(self, attempts=10, interval=0.5):
        # Open a connection to the osquery extensions socket
        
    def getEM(self):
        # Get an extension manager client
        
    def getEX(self):
        # Get an extension client
```

Sources: [tools/tests/test_base.py:456-518]()

### Test Environment Setup

The framework sets up a controlled environment for tests with:

- Temporary directories for logs, configs, and sockets
- Default configuration values
- Utilities for finding osquery binaries

```python
# Default configuration used by tests
DEFAULT_CONFIG = {
    "options": {
        "flagfile": "/dev/null" if os.name == "posix" else "",
        "config_path": "/dev/null" if os.name == "posix" else "",
        "pidfile": "%s.pid" % TEMP_NAME,
        "extensions_autoload": "/dev/null" if os.name == "posix" else "",
        "extensions_socket": "/dev/null" if os.name == "posix" else "",
        "disable_database": "true",
        "disable_extensions": "true",
        "disable_logging": "true",
        "disable_events": "true",
        "force": "true",
        "watchdog_level": "3",
    },
    "schedule": {}
}
```

Sources: [tools/tests/test_base.py:125-140]()

## Test Types

The osquery testing framework supports several types of tests:

### Unit Tests

These test individual components in isolation:

- Table implementations
- Configuration parsing
- Individual commands in the osqueryi shell

Example from `test_osqueryi.py`:

```python
def test_time(self):
    '''Demonstrating basic usage of OsqueryWrapper with the time table'''
    self.osqueryi.run_command(' ')  # flush error output
    result = self.osqueryi.run_query(
        'SELECT hour, minutes, seconds FROM time;')
    self.assertEqual(len(result), 1)
    row = result[0]
    self.assertTrue(0 <= int(row['hour']) <= 24)
    self.assertTrue(0 <= int(row['minutes']) <= 60)
    self.assertTrue(0 <= int(row['seconds']) <= 60)
```

Sources: [tools/tests/test_osqueryi.py:210-220]()

### Integration Tests

These test interactions between components:

- Daemon functionality with configuration
- Extension registration and communication
- Service management (on Windows)

Example from `test_extensions.py`:

```python
def test_example_extension(self):
    daemon = self._run_daemon({"disable_watchdog": True})
    self.assertTrue(daemon.isAlive())

    # Get a python-based thrift client
    client = test_base.EXClient(daemon.options["extensions_socket"])
    self.assertTrue(client.open(timeout=EXTENSION_TIMEOUT))
    em = client.getEM()

    # Make sure there are no extensions registered
    result = test_base.expect(em.extensions, 0)
    self.assertEqual(len(result), 0)

    # Make sure the extension process starts
    extension = self._run_extension(
        path=daemon.options["extensions_socket"],
        timeout=EXTENSION_TIMEOUT,
    )
    self.assertTrue(extension.isAlive())

    # Now that an extension has started, check extension list
    result = test_base.expect(em.extensions, 1)
    self.assertEqual(len(result), 1)
```

Sources: [tools/tests/test_extensions.py:73-138]()

### Performance Tests

These test the performance characteristics of osquery:

- Query execution time
- Memory usage
- CPU utilization

The `profile.py` script provides tools for performance testing and detecting regressions:

```python
# Example of profile execution
results = profile(
    args.shell, queries,
    timeout=args.timeout, count=args.count, rounds=args.rounds
)
```

Sources: [tools/analysis/profile.py:183-208]()

## Test Execution Flow

The following diagram illustrates how tests are executed in the osquery testing framework:

```mermaid
sequenceDiagram
    participant TestCase as "Test Case"
    participant TestBase as "test_base.py"
    participant Osquery as "osquery Binary"
    participant System as "Operating System"
    
    TestCase->>TestBase: Create test instance
    TestCase->>TestBase: setUp()
    TestBase->>System: Create temp directories
    TestBase->>System: Generate config files
    TestCase->>TestBase: _run_daemon()
    TestBase->>Osquery: Launch osqueryd process
    Osquery->>System: Initialize with test config
    TestCase->>TestBase: Execute test actions
    TestBase->>Osquery: Execute queries/commands
    Osquery->>TestBase: Return results
    TestBase->>TestCase: Return parsed results
    TestCase->>TestCase: Assert expected behavior
    TestCase->>TestBase: tearDown()
    TestBase->>Osquery: Kill processes
    TestBase->>System: Clean up temp files
```

Sources: [tools/tests/test_base.py:576-638](), [tools/tests/test_base.py:383-453](), [tools/tests/test_base.py:661-695]()

## Writing Tests

To write tests for osquery, you can extend the base classes provided by the framework:

1. For testing queries, extend `QueryTester`
2. For testing process management, extend `ProcessGenerator`
3. For general tests, use Python's `unittest.TestCase`

Example of a basic test class:

```python
class MyTestCase(test_base.ProcessGenerator, unittest.TestCase):
    def test_my_feature(self):
        # Start a daemon with specific options
        daemon = self._run_daemon({
            "disable_watchdog": True,
            "my_option": "my_value",
        })
        self.assertTrue(daemon.isAlive())
        
        # Execute a query
        client = test_base.EXClient(daemon.options["extensions_socket"])
        self.assertTrue(client.open())
        em = client.getEM()
        result = em.query("SELECT * FROM my_table")
        
        # Assert expected result
        self.assertEqual(result.status.code, 0)
        self.assertEqual(len(result.response), 1)
        
        # Clean up
        client.close()
        daemon.kill()
```

Sources: [tools/tests/test_osqueryd.py:22-165](), [tools/tests/test_osqueryi.py:27-255](), [tools/tests/test_extensions.py:27-282]()

## Running Tests

Tests can be run through the CMake build system:

### Test Registration

Tests are registered in `tools/tests/CMakeLists.txt` using the `addPythonTest` function:

```cmake
function(addPythonTest)
  set(oneValueArgs NAME SCRIPT)
  set(multiValueArgs EXTRA_ARGS ARGS)
  cmake_parse_arguments(PARSE_ARGV 0 osquery_test "" "${oneValueArgs}" "${multiValueArgs}")

  # ... (setup test command)

  add_test(NAME ${osquery_test_NAME}
    COMMAND ${python_test_command}
    WORKING_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}")

  set_tests_properties(${osquery_test_NAME} PROPERTIES TIMEOUT 300)
endfunction()
```

Sources: [tools/tests/CMakeLists.txt:16-54]()

### Running Individual Tests

Individual tests can be run using CTest:

```bash
cd build
ctest -R tools_tests_testosqueryd
```

Or directly using Python:

```bash
cd build
python3 tools/tests/test_osqueryd.py --build . --verbose
```

Sources: [tools/tests/CMakeLists.txt:91-107]()

## Advanced Testing Features

### Memory Leak Testing

The framework includes support for memory leak testing using Valgrind on Linux and leaks on macOS:

```python
def check_leaks(shell, query, count=1, supp_file=None):
    if utils.platform() == "darwin":
        return check_leaks_darwin(shell, query, count=count)
    else:
        return check_leaks_linux(shell, query, count=count, supp_file=supp_file)
```

This can be invoked using the `profile.py` script with the `--leaks` flag.

Sources: [tools/analysis/profile.py:38-100]()

### Test Data and Environment

The framework provides utilities for setting up test environments:

- Creating temporary directories
- Writing configuration files
- Generating test data

```python
def reset_dir(p):
    # Note that files may be added concurrently.
    # If they are then either of these will fail.
    shutil.rmtree(p, ignore_errors=True)
    try:
        os.makedirs(p)
    except Exception:
        pass
```

Sources: [tools/tests/utils.py:50-57]()

### Platform-Specific Testing

The framework includes support for platform-specific tests:

- Windows service tests
- Linux-specific feature tests
- Cross-platform feature tests with platform-specific checks

Example from Windows service testing:

```python
def test_install_run_stop_uninstall_windows_service(self):
    name = 'osqueryd_test_{}'.format(self.test_instance)
    code, _ = installService(name, self.bin_path)
    self.assertEqual(code, 0)
    self.service_list_.append(name)

    code = startService(name, '--flagfile', self.flagfile)
    self.assertEqual(code, 0)

    # Ensure the service is online before proceeding
    test_base.expectTrue(serviceAlive)
```

Sources: [tools/tests/test_windows_service.py:284-297]()

## Summary

The osquery testing framework provides a comprehensive set of tools for testing osquery components. Key features include:

- Base classes for different test types
- Utilities for process management
- Integration with osquery's extension and query mechanisms
- Support for performance and memory leak testing
- Platform-specific test support

With this framework, you can write tests for new osquery features, verify bug fixes, and ensure existing functionality doesn't regress.

Sources: [tools/tests/test_base.py:1-758](), [tools/tests/utils.py:1-237](), [tools/tests/CMakeLists.txt:1-111]()

---

# Page: CI/CD System

# CI/CD System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cleanup_ec2_runners.yml](.github/workflows/cleanup_ec2_runners.yml)
- [.github/workflows/cve_scan_runner.yml](.github/workflows/cve_scan_runner.yml)
- [.github/workflows/hosted_runners.yml](.github/workflows/hosted_runners.yml)
- [.github/workflows/self_hosted_runners.yml](.github/workflows/self_hosted_runners.yml)
- [docs/wiki/development/cve-scan.md](docs/wiki/development/cve-scan.md)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-c-common/windows/aarch64/include/aws/common/config.h](libraries/cmake/source/aws-sdk-cpp/config/aws-c-common/windows/aarch64/include/aws/common/config.h)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/SDKConfig.h](libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/SDKConfig.h)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/VersionConfig.h](libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/VersionConfig.h)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-crt-cpp/windows/aarch64/aws/crt/Config.h](libraries/cmake/source/aws-sdk-cpp/config/aws-crt-cpp/windows/aarch64/aws/crt/Config.h)
- [osquery/process/posix/process.cpp](osquery/process/posix/process.cpp)
- [osquery/process/windows/process.cpp](osquery/process/windows/process.cpp)
- [tools/ci/scripts/cve/osquery/__init__.py](tools/ci/scripts/cve/osquery/__init__.py)
- [tools/ci/scripts/cve/osquery/github_api.py](tools/ci/scripts/cve/osquery/github_api.py)
- [tools/ci/scripts/cve/osquery/manifest_api.py](tools/ci/scripts/cve/osquery/manifest_api.py)
- [tools/ci/scripts/cve/requirements.txt](tools/ci/scripts/cve/requirements.txt)
- [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py](tools/ci/scripts/cve/third_party_libraries_cves_scanner.py)
- [tools/ci/scripts/cve/validate_manifest_libraries_versions.py](tools/ci/scripts/cve/validate_manifest_libraries_versions.py)
- [tools/ci/scripts/macos/package_tests.sh](tools/ci/scripts/macos/package_tests.sh)

</details>



This document describes the Continuous Integration and Continuous Deployment system used by osquery. It covers the GitHub Actions workflows that automate building, testing, and packaging osquery across multiple platforms and architectures, as well as security scanning of third-party dependencies.

## Overview

The osquery project uses GitHub Actions to implement its CI/CD pipeline. The system is designed to handle:

1. Code style and quality verification
2. Building osquery on multiple platforms (Linux, macOS, Windows) and architectures (x86_64, arm64/aarch64)
3. Running comprehensive test suites
4. Creating distribution packages
5. Security scanning of third-party dependencies

## CI/CD Workflow Structure

The CI/CD system is organized into several GitHub Actions workflows that handle different aspects of the build and testing process.

```mermaid
flowchart TD
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to main/master"]
        Tag["Tag Creation"]
        Schedule["Daily Schedule"]
        Manual["Manual Dispatch"]
    end

    subgraph "Initial Checks"
        CodeStyle["Code Style Check"]
        LibraryManifest["Libraries Manifest Check"]
        WebsiteJSON["Website JSON Generation"]
        SourceAnalysis["Source Code Analysis (cppcheck)"]
    end
    
    subgraph "Platform Builds"
        LinuxX86["Linux x86_64 Build"]
        LinuxAArch64["Linux AArch64 Build"]
        MacOS["macOS Build (Intel/ARM)"]
        MacOSUniversal["macOS Universal Build"]
        Windows["Windows Build (x64/ARM64)"]
        OlderMacOS["Older macOS Testing"]
    end
    
    subgraph "Artifacts"
        LinuxPackages["Linux Packages (DEB/RPM/TGZ)"]
        MacOSPackages["macOS Packages (PKG/TGZ)"]
        WindowsPackages["Windows Packages (MSI/EXE)"]
    end
    
    subgraph "Security"
        CVEScan["CVE Scanning"]
    end

    PR --> CodeStyle
    Push --> CodeStyle
    Tag --> CodeStyle
    Schedule --> CodeStyle
    
    CodeStyle --> LibraryManifest
    LibraryManifest --> |Success| WebsiteJSON
    LibraryManifest --> |Success| SourceAnalysis
    LibraryManifest --> |Success| LinuxX86
    LibraryManifest --> |Success| LinuxAArch64
    LibraryManifest --> |Success| MacOS
    LibraryManifest --> |Success| Windows
    
    MacOS --> OlderMacOS
    OlderMacOS --> MacOSUniversal
    
    LinuxX86 --> LinuxPackages
    LinuxAArch64 --> LinuxPackages
    MacOSUniversal --> MacOSPackages
    Windows --> WindowsPackages
    
    Schedule --> CVEScan
    Manual --> CVEScan
```

Sources: [.github/workflows/hosted_runners.yml:15-39](), [.github/workflows/self_hosted_runners.yml:14-28](), [.github/workflows/cve_scan_runner.yml:1-8]()

## Workflow Files and Their Roles

The CI/CD system is implemented through several GitHub Actions workflow files:

| Workflow File | Description |
|---------------|-------------|
| `hosted_runners.yml` | Manages builds on GitHub-hosted runners for x86_64 platforms (Linux, macOS, Windows) |
| `self_hosted_runners.yml` | Manages builds on self-hosted EC2 runners for AArch64 platforms |
| `cleanup_ec2_runners.yml` | Performs cleanup of lingering EC2 runners to manage costs |
| `cve_scan_runner.yml` | Scans third-party dependencies for CVEs |

Sources: [.github/workflows/hosted_runners.yml](), [.github/workflows/self_hosted_runners.yml](), [.github/workflows/cleanup_ec2_runners.yml](), [.github/workflows/cve_scan_runner.yml]()

## Build Matrix

The CI/CD system builds osquery across a diverse matrix of platforms, architectures, and build types:

```mermaid
flowchart LR
    subgraph "Platforms"
        linux["Linux"]
        macos["macOS"]
        windows["Windows"]
    end
    
    subgraph "Architectures"
        x86_64["x86_64"]
        aarch64["AArch64/ARM64"]
    end
    
    subgraph "Build Types"
        release["Release"]
        debug["Debug"]
        relwithdebinfo["RelWithDebInfo"]
    end
    
    linux --- x86_64
    linux --- aarch64
    macos --- x86_64
    macos --- aarch64
    windows --- x86_64
    windows --- aarch64
    
    x86_64 --- release
    x86_64 --- debug
    x86_64 --- relwithdebinfo
    aarch64 --- release
    aarch64 --- relwithdebinfo
```

Sources: [.github/workflows/hosted_runners.yml:253-266](), [.github/workflows/hosted_runners.yml:533-543](), [.github/workflows/hosted_runners.yml:962-971](), [.github/workflows/self_hosted_runners.yml:191-200]()

## Initial Code Checks

Before building, the CI/CD system performs several code quality checks to ensure that the codebase maintains high standards.

### Copyright Headers Check

All source files must have the proper copyright headers. This is verified by:

```mermaid
flowchart LR
    subgraph "Copyright Check"
        checkout["Check out repository"]
        run_script["Run copyright header script"]
        result["Verify all files have headers"]
    end
    
    checkout --> run_script
    run_script --> result
```

Sources: [.github/workflows/hosted_runners.yml:82-85]()

### Code Formatting Check

The code must adhere to the project's formatting standards (using clang-format):

```mermaid
flowchart LR
    subgraph "Format Check"
        configure["Configure with format-only"]
        format_check["Run format_check target"]
    end
    
    configure --> format_check
```

Sources: [.github/workflows/hosted_runners.yml:87-101]()

### Libraries Manifest Check

The third-party libraries manifest must be correctly formatted and up-to-date:

```mermaid
flowchart TD
    subgraph "Manifest Check"
        checkout["Check out repository"]
        install_deps["Install Python requirements"]
        validate["Validate manifest format"]
        check_versions["Verify library versions"]
    end
    
    checkout --> install_deps
    install_deps --> validate
    validate --> check_versions
```

Sources: [.github/workflows/hosted_runners.yml:107-121](), [tools/ci/scripts/cve/validate_manifest_libraries_versions.py]()

## Build Process

The build process follows a series of steps that are consistent across platforms, with platform-specific adaptations.

```mermaid
flowchart TD
    subgraph "Build Process"
        setup["Setup build paths & environment"]
        checkout["Clone repository"]
        submodules["Update git submodules"]
        configure["Configure with CMake"]
        build["Build the project"]
        test["Run tests"]
        install["Run install target"]
        package["Create packages"]
        artifact["Upload artifacts"]
    end
    
    setup --> checkout
    checkout --> submodules
    submodules --> configure
    configure --> build
    build --> test
    test --> install
    install --> package
    package --> artifact
```

Sources: [.github/workflows/hosted_runners.yml:254-520]()

### Platform-specific Build Containers

For Linux builds, the system uses a specific builder container:

```
osquery/builder20.04:7e9ee0339
```

This container includes all necessary build dependencies, ensuring a consistent build environment.

Sources: [.github/workflows/hosted_runners.yml:258-260](), [.github/workflows/self_hosted_runners.yml:187-189]()

### Caching Mechanisms

To speed up builds, the CI/CD system implements caching for:

1. Git submodules
2. Compiler caches (ccache/sccache)
3. Downloaded dependencies

```mermaid
flowchart LR
    subgraph "Cache System"
        ccache["Compiler Cache (ccache/sccache)"]
        git_modules["Git Submodules Cache"]
        downloads["Downloads Cache"]
    end
    
    ccache --> faster_builds["Faster Compilation"]
    git_modules --> faster_builds
    downloads --> faster_builds
```

Sources: [.github/workflows/hosted_runners.yml:355-376](), [.github/workflows/hosted_runners.yml:596-627](), [.github/workflows/self_hosted_runners.yml:284-304]()

## Test Execution

Tests are executed as part of the build process. The system runs tests in two categories:

1. **Normal User Tests**: Tests that don't require elevated privileges
2. **Root User Tests**: Tests that require root/administrator privileges

```mermaid
flowchart TD
    subgraph "Test Process"
        build["Build completes"]
        run_normal["Run tests as normal user"]
        run_root["Run tests as root user"]
        results["Gather test results"]
    end
    
    build --> run_normal
    run_normal --> run_root
    run_root --> results
```

For macOS, additional testing is performed on older macOS versions to ensure backward compatibility.

Sources: [.github/workflows/hosted_runners.yml:414-426](), [.github/workflows/hosted_runners.yml:735-740](), [.github/workflows/hosted_runners.yml:800-865]()

## Packaging System

For release builds (`RelWithDebInfo`), the CI/CD system generates platform-specific installation packages:

### Linux Packages
- DEB (Debian/Ubuntu)
- RPM (Red Hat/CentOS/Fedora)
- TGZ (Tarball)

### macOS Packages
- PKG (macOS Installer)
- TGZ (Tarball)

### Windows Packages
- MSI (Windows Installer)
- EXE (Executable Installer)

```mermaid
flowchart TD
    subgraph "Packaging Flow"
        install["Install target"]
        package_data["Create package data"]
        
        subgraph "Package Creation"
            deb["Generate DEB"]
            rpm["Generate RPM"]
            tgz["Generate TGZ"]
            pkg["Generate PKG"]
            msi["Generate MSI"]
        end
        
        store["Store artifacts"]
    end
    
    install --> package_data
    package_data --> deb
    package_data --> rpm
    package_data --> tgz
    package_data --> pkg
    package_data --> msi
    
    deb --> store
    rpm --> store
    tgz --> store
    pkg --> store
    msi --> store
```

The packaging process uses the `osquery-packaging` repository as a submodule to define the packaging configuration.

Sources: [.github/workflows/hosted_runners.yml:442-520](), [.github/workflows/self_hosted_runners.yml:372-450](), [.github/workflows/hosted_runners.yml:920-947]()

## Architecture-Specific Builds

### AArch64/ARM64 Builds

AArch64 builds are handled by the `self_hosted_runners.yml` workflow, which spins up EC2 instances as needed:

```mermaid
flowchart TD
    subgraph "AArch64 Build Process"
        start_ec2["Start EC2 runners"]
        build["Run build on EC2"]
        package["Create packages"]
        upload["Upload artifacts"]
        stop_ec2["Stop EC2 runners"]
    end
    
    start_ec2 --> build
    build --> package
    package --> upload
    upload --> stop_ec2
```

To manage costs, the system includes a workflow to clean up any lingering EC2 instances.

Sources: [.github/workflows/self_hosted_runners.yml:99-138](), [.github/workflows/self_hosted_runners.yml:143-175](), [.github/workflows/cleanup_ec2_runners.yml]()

### macOS Universal Builds

For macOS, the system creates universal binaries (supporting both Intel and Apple Silicon):

```mermaid
flowchart TD
    subgraph "macOS Universal Build"
        intel["Build for x86_64"]
        arm["Build for arm64"]
        combine["Combine into universal binary"]
        package["Create macOS packages"]
    end
    
    intel --> combine
    arm --> combine
    combine --> package
```

Sources: [.github/workflows/hosted_runners.yml:871-955]()

## Security Scanning

The CI/CD system includes automated security scanning for third-party dependencies:

```mermaid
flowchart TD
    subgraph "CVE Scanning Process"
        schedule["Daily schedule"]
        checkout["Check out repository"]
        install["Install Python requirements"]
        validate["Validate manifest"]
        scan["Scan for CVEs"]
        create_issues["Create GitHub issues for CVEs"]
    end
    
    schedule --> checkout
    checkout --> install
    install --> validate
    validate --> scan
    scan --> create_issues
```

The CVE scanning system:
1. Runs daily
2. Validates the third-party libraries manifest
3. Queries the National Vulnerability Database (NVD)
4. Creates GitHub issues for any newly discovered CVEs affecting osquery's dependencies

Sources: [.github/workflows/cve_scan_runner.yml](), [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py](), [docs/wiki/development/cve-scan.md]()

## CI/CD Triggers

The CI/CD system is triggered by different events:

| Trigger | Workflows |
|---------|-----------|
| Pull Requests | Build and test on all platforms |
| Push to main/master | Build and test on all platforms |
| Tag Creation | Build and create packages for release |
| Daily Schedule | Build on all platforms; CVE scanning |
| Manual Dispatch | CVE scanning |

Sources: [.github/workflows/hosted_runners.yml:17-32](), [.github/workflows/self_hosted_runners.yml:16-28](), [.github/workflows/cve_scan_runner.yml:3-7]()

## Resource Management and Optimization

To optimize resource usage and build times, the CI/CD system employs several strategies:

1. **Concurrent Job Management**: Using GitHub's `concurrency` feature to cancel redundant builds
2. **Disk Space Management**: Cleaning up build artifacts to reclaim disk space
3. **EC2 Instance Management**: Starting and stopping EC2 instances as needed
4. **Build Job Count Scaling**: Adjusting the number of build jobs based on available cores

Sources: [.github/workflows/hosted_runners.yml:35-38](), [.github/workflows/hosted_runners.yml:524-527](), [.github/workflows/self_hosted_runners.yml:452-456](), [.github/workflows/cleanup_ec2_runners.yml]()

## Related Documentation

For more information about specific aspects of the development process:
- For information about testing, see [Testing Framework](#9.1)
- For information about CVE scanning, see [CVE Scanning](#9.3)
- For information about the build system, see [Build System](#8.1)

---

# Page: CVE Scanning

# CVE Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cleanup_ec2_runners.yml](.github/workflows/cleanup_ec2_runners.yml)
- [.github/workflows/cve_scan_runner.yml](.github/workflows/cve_scan_runner.yml)
- [.github/workflows/hosted_runners.yml](.github/workflows/hosted_runners.yml)
- [.github/workflows/self_hosted_runners.yml](.github/workflows/self_hosted_runners.yml)
- [docs/wiki/development/cve-scan.md](docs/wiki/development/cve-scan.md)
- [libraries/cmake/formula/openssl/CMakeLists.txt](libraries/cmake/formula/openssl/CMakeLists.txt)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-c-common/windows/aarch64/include/aws/common/config.h](libraries/cmake/source/aws-sdk-cpp/config/aws-c-common/windows/aarch64/include/aws/common/config.h)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/SDKConfig.h](libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/SDKConfig.h)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/VersionConfig.h](libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/VersionConfig.h)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-crt-cpp/windows/aarch64/aws/crt/Config.h](libraries/cmake/source/aws-sdk-cpp/config/aws-crt-cpp/windows/aarch64/aws/crt/Config.h)
- [libraries/cmake/source/expat/CMakeLists.txt](libraries/cmake/source/expat/CMakeLists.txt)
- [libraries/cmake/source/expat/README.md](libraries/cmake/source/expat/README.md)
- [libraries/cmake/source/expat/config/aarch64/expat_config.h](libraries/cmake/source/expat/config/aarch64/expat_config.h)
- [libraries/cmake/source/expat/config/x86_64/expat_config.h](libraries/cmake/source/expat/config/x86_64/expat_config.h)
- [libraries/cmake/source/sqlite/CMakeLists.txt](libraries/cmake/source/sqlite/CMakeLists.txt)
- [libraries/cmake/source/zlib/CMakeLists.txt](libraries/cmake/source/zlib/CMakeLists.txt)
- [libraries/cmake/source/zlib/README.md](libraries/cmake/source/zlib/README.md)
- [libraries/third_party_libraries_manifest.json](libraries/third_party_libraries_manifest.json)
- [osquery/process/posix/process.cpp](osquery/process/posix/process.cpp)
- [osquery/process/windows/process.cpp](osquery/process/windows/process.cpp)
- [tools/ci/scripts/cve/osquery/__init__.py](tools/ci/scripts/cve/osquery/__init__.py)
- [tools/ci/scripts/cve/osquery/github_api.py](tools/ci/scripts/cve/osquery/github_api.py)
- [tools/ci/scripts/cve/osquery/manifest_api.py](tools/ci/scripts/cve/osquery/manifest_api.py)
- [tools/ci/scripts/cve/requirements.txt](tools/ci/scripts/cve/requirements.txt)
- [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py](tools/ci/scripts/cve/third_party_libraries_cves_scanner.py)
- [tools/ci/scripts/cve/validate_manifest_libraries_versions.py](tools/ci/scripts/cve/validate_manifest_libraries_versions.py)
- [tools/ci/scripts/macos/package_tests.sh](tools/ci/scripts/macos/package_tests.sh)

</details>



This page documents osquery's CVE (Common Vulnerabilities and Exposures) scanning system used to identify, track, and mitigate security vulnerabilities in the project's third-party dependencies. The system consists of automated scanning tools, a libraries manifest, and workflows for addressing identified vulnerabilities.

## System Overview

Osquery includes over 40 third-party libraries as dependencies, each potentially subject to security vulnerabilities. To manage this security risk, osquery employs an automated CVE scanning system that:

1. Maintains a manifest of all third-party libraries with their versions and metadata
2. Validates that the manifest accurately reflects the current state of the codebase
3. Regularly queries the NIST National Vulnerability Database (NVD) for CVEs affecting these libraries
4. Creates GitHub issues for newly discovered vulnerabilities
5. Tracks resolution through either library updates or explicit CVE ignores

```mermaid
flowchart TD
    subgraph "Third-Party Libraries"
        thirdparty["libraries/third_party_libraries_manifest.json"]
        openssl["OpenSSL 3.4.1"]
        sqlite["SQLite 3.42.0"]
        boost["Boost 1.77.0"]
        other["Other Libraries..."]
    end

    subgraph "CVE Scanning System"
        validate["validate_manifest_libraries_versions.py"]
        scanner["third_party_libraries_cves_scanner.py"]
        github_api["github_api.py"]
        manifest_api["manifest_api.py"]
    end

    subgraph "CI Integration"
        workflow["cve_scan_runner.yml"]
        pr_check["check_libraries_manifest"]
    end

    subgraph "External Services"
        nvd["NIST NVD API"]
        github_issues["GitHub Issues"]
    end

    workflow -->|"runs daily"| validate
    workflow -->|"runs daily"| scanner
    pr_check -->|"runs on PRs"| validate
    
    validate -->|"reads/validates"| thirdparty
    scanner -->|"reads"| thirdparty
    scanner -->|"queries"| nvd
    scanner -->|"uses"| github_api
    github_api -->|"creates issues"| github_issues
    
    thirdparty -.->|"tracks"| openssl
    thirdparty -.->|"tracks"| sqlite
    thirdparty -.->|"tracks"| boost
    thirdparty -.->|"tracks"| other
    
    validate -->|"uses"| manifest_api
    scanner -->|"uses"| manifest_api
```

Sources: [.github/workflows/cve_scan_runner.yml](), [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py](), [tools/ci/scripts/cve/validate_manifest_libraries_versions.py](), [libraries/third_party_libraries_manifest.json]()

## Libraries Manifest

The central component of the CVE scanning system is the manifest file at `libraries/third_party_libraries_manifest.json`. This JSON file serves as a comprehensive inventory of all third-party libraries used in osquery, containing the metadata needed for vulnerability tracking.

### Manifest Format

The manifest entries follow different formats depending on the type of library:

| Library Type | Required Fields | Example |
|---|---|---|
| Standard Submodule | `product`, `vendor`, `version`, `commit`, `ignored-cves` | libarchive, sqlite |
| Non-Submodule Library | `product`, `vendor`, `version`, `ignored-cves` | openssl |
| Libraries without CPE | `vendor`, `commit` | aws-sdk-cpp, gflags |
| Date-Based Version | `product`, `vendor`, `date`, `commit`, `ignored-cves` | gnulib |

Example entries from the manifest:

```json
"openssl": {
  "product": "openssl",
  "vendor": "openssl",
  "version": "3.4.1",
  "ignored-cves": []
},

"libarchive": {
  "product": "libarchive",
  "vendor": "libarchive",
  "version": "3.6.2",
  "commit": "ba80276ccc3c941c4918ec6e2460059f0c525c43",
  "ignored-cves": [
    "CVE-2023-30571",
    "CVE-2024-37407",
    "CVE-2024-48957",
    "CVE-2024-48958",
    "CVE-2024-26256"
  ]
}
```

Sources: [libraries/third_party_libraries_manifest.json](), [tools/ci/scripts/cve/osquery/manifest_api.py:12-45]()

## CVE Scanning Process

The CVE scanning process runs automatically on a daily schedule and follows a defined workflow to identify and report vulnerabilities.

```mermaid
sequenceDiagram
    participant GHActions as GitHub Actions
    participant Validator as validate_manifest_libraries_versions.py
    participant Scanner as third_party_libraries_cves_scanner.py
    participant Manifest as third_party_libraries_manifest.json
    participant NVD as NIST NVD API
    participant GitHub as GitHub Issues

    GHActions->>Validator: Run manifest validation
    Validator->>Manifest: Load manifest
    Validator->>Validator: Verify manifest format
    Validator->>Validator: Check library versions match repository
    Validator-->>GHActions: Validation result
    
    GHActions->>Scanner: Run CVE scan
    Scanner->>Manifest: Load manifest
    
    loop For each library
        Scanner->>NVD: Query CVEs by CPE
        Note right of NVD: cpe:2.3:a:vendor:product:version:*:*:*:*:*:*:*
        NVD-->>Scanner: Return matching CVEs
        Scanner->>Scanner: Filter out ignored CVEs
    end
    
    Scanner->>GitHub: Get existing open issues
    GitHub-->>Scanner: List of open issues
    Scanner->>Scanner: Identify new CVEs
    
    loop For each new CVE
        Scanner->>GitHub: Create issue with severity label
    end
    
    Scanner-->>GHActions: Scan complete
```

Sources: [.github/workflows/cve_scan_runner.yml](), [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py:97-101](), [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py:223-287]()

### NVD API Integration

The scanner interacts with the National Vulnerability Database API using the `nvdlib` Python package. It constructs appropriate CPE (Common Platform Enumeration) strings from the manifest entries to query for vulnerabilities:

- For versioned libraries: `cpe:2.3:a:vendor:product:version:*:*:*:*:*:*:*`
- For date-based libraries: Uses a date range search with product and vendor

The scanning process includes rate limiting and retries to handle API restrictions, with optional API key support for higher rate limits.

Sources: [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py:40-106](), [tools/ci/scripts/cve/requirements.txt]()

## CI/CD Integration

The CVE scanning system is integrated into osquery's CI/CD pipeline through GitHub Actions workflows:

1. **Daily Scan**: The `cve-scan-runner.yml` workflow runs at 23:17 UTC daily
2. **PR Validation**: The `check_libraries_manifest` job in both `hosted_runners.yml` and `self_hosted_runners.yml` validates the manifest on every pull request

```mermaid
flowchart TD
    subgraph "CI Triggers"
        daily["Daily Schedule (23:17 UTC)"]
        pr["Pull Request"]
    end

    subgraph "GitHub Actions Workflows"
        cve_scan["cve_scan_runner.yml"]
        hosted["hosted_runners.yml"]
        self_hosted["self_hosted_runners.yml"]
    end

    subgraph "Jobs"
        scan_job["scan-and-open-issues job"]
        check_job["check_libraries_manifest job"]
    end

    subgraph "Scripts"
        validate["validate_manifest_libraries_versions.py"]
        scanner["third_party_libraries_cves_scanner.py"]
    end

    daily -->|"triggers"| cve_scan
    pr -->|"triggers"| hosted
    pr -->|"triggers"| self_hosted
    
    cve_scan -->|"runs"| scan_job
    hosted -->|"runs"| check_job
    self_hosted -->|"runs"| check_job
    
    scan_job -->|"executes"| validate
    scan_job -->|"executes"| scanner
    check_job -->|"executes"| validate
```

Sources: [.github/workflows/cve_scan_runner.yml](), [.github/workflows/hosted_runners.yml:107-122](), [.github/workflows/self_hosted_runners.yml:107-122]()

## Developer Workflows

### Updating a Library to Resolve CVEs

When a CVE issue is created by the scanning system, developers should:

1. Update the affected library to a version that addresses the vulnerability
2. Update both the `version` and `commit` fields in the manifest
3. Link the CVE issue in the PR description for automatic closure when merged

Example workflow for updating OpenSSL:

```mermaid
flowchart LR
    A["CVE issue created"] --> B["Update library version in CMakeLists.txt"]
    B --> C["Update manifest entry version"]
    C --> D["Submit PR with issue link"]
    D --> E["CI validates manifest"]
    E --> F["PR merged, issue closed"]

    B -.- |"libraries/cmake/formula/openssl/CMakeLists.txt:3"| B1["set(OPENSSL_VERSION \"3.4.1\")"]
    C -.- |"libraries/third_party_libraries_manifest.json:5"| C1["\"version\": \"3.4.1\","]
```

Sources: [libraries/third_party_libraries_manifest.json](), [libraries/cmake/formula/openssl/CMakeLists.txt:3-4](), [docs/wiki/development/cve-scan.md:14-34]()

### Ignoring CVEs

In some cases, a CVE may not affect osquery due to how the library is used or because of mitigations already in place. To ignore such CVEs:

1. Update the manifest to add the CVE ID to the appropriate library's `ignored-cves` array
2. Document the reason for ignoring in both the PR description and the related GitHub issue
3. Link the GitHub issue in the PR so it will be automatically closed when merged

Example of ignored CVEs in libarchive:

```json
"libarchive": {
  "product": "libarchive",
  "vendor": "libarchive",
  "version": "3.6.2",
  "commit": "ba80276ccc3c941c4918ec6e2460059f0c525c43",
  "ignored-cves": [
    "CVE-2023-30571",
    "CVE-2024-37407",
    "CVE-2024-48957",
    "CVE-2024-48958",
    "CVE-2024-26256"
  ]
}
```

Sources: [libraries/third_party_libraries_manifest.json:129-141](), [docs/wiki/development/cve-scan.md:36-48]()

### Adding a New Library

When adding a new third-party library to osquery:

1. Add appropriate metadata to the manifest following the required format
2. For libraries without CPEs, update the `libraries_without_cpe` list in `manifest_api.py`
3. For special cases (non-submodule libraries), additional code changes may be needed in the validation scripts

```mermaid
flowchart TD
    A["Add library to osquery"] --> B["Determine library type"]
    B --> C{"Has CPE in NVD?"}
    C -->|"Yes"| D["Add standard manifest entry"]
    C -->|"No"| E["Add simplified manifest entry"]
    E --> F["Update libraries_without_cpe list"]
    D --> G["Run validation script locally"]
    F --> G
    G --> H["Commit and submit PR"]

    F -.- |"tools/ci/scripts/cve/osquery/manifest_api.py:16-37"| F1["libraries_without_cpe array"]
```

Sources: [tools/ci/scripts/cve/osquery/manifest_api.py:16-37](), [docs/wiki/development/cve-scan.md:50-93]()

## Validation System

The manifest validation system ensures that the manifest file accurately reflects the actual state of third-party libraries in the repository. It's critical for maintaining the integrity of the CVE scanning process.

```mermaid
flowchart TD
    subgraph "Input"
        manifest["libraries/third_party_libraries_manifest.json"]
        repo["Git Repository"]
    end

    subgraph "Validator Components"
        format["validateManifestFormat()"]
        versions["validateLibrariesVersions()"]
        submodules["List Submodules (pygit2)"]
        extlibs["Parse External Libraries"]
    end

    subgraph "Validation Checks"
        check1["✓ Required Fields Present"]
        check2["✓ Field Types Correct"]
        check3["✓ Versions Match"]
        check4["✓ Commits Match"]
    end

    subgraph "Output"
        result["Success or Failure"]
    end

    manifest --> format
    repo --> submodules
    repo --> extlibs
    
    format --> check1
    format --> check2
    check1 --> result
    check2 --> result
    
    submodules --> versions
    extlibs --> versions
    manifest --> versions
    
    versions --> check3
    versions --> check4
    check3 --> result
    check4 --> result
```

Sources: [tools/ci/scripts/cve/validate_manifest_libraries_versions.py](), [tools/ci/scripts/cve/osquery/manifest_api.py:51-89](), [tools/ci/scripts/cve/osquery/manifest_api.py:92-160]()

## Key Files and Tools

### Core Components

| Component | Path | Purpose |
|---|---|---|
| Libraries Manifest | `libraries/third_party_libraries_manifest.json` | Single source of truth for library metadata |
| Manifest API | `tools/ci/scripts/cve/osquery/manifest_api.py` | Functions for validating the manifest format and content |
| GitHub API | `tools/ci/scripts/cve/osquery/github_api.py` | Wrapper for GitHub API to create and manage issues |
| Validation Script | `tools/ci/scripts/cve/validate_manifest_libraries_versions.py` | Ensures manifest is consistent with repository state |
| Scanner Script | `tools/ci/scripts/cve/third_party_libraries_cves_scanner.py` | Queries NIST NVD and creates issues for new CVEs |
| CVE Scan Workflow | `.github/workflows/cve_scan_runner.yml` | GitHub Actions workflow for the daily scan |

### Dependencies

The scanning system relies on two primary Python dependencies:
- `nvdlib`: For interacting with the NIST NVD API
- `pygit2`: For examining git repository and submodule information

Sources: [tools/ci/scripts/cve/requirements.txt]()

## Best Practices

1. **Don't merge library update PRs during scan time** (23:00-00:00 UTC) to avoid race conditions
2. **Always update both version and commit** when updating a library
3. **Document CVE ignore rationales** thoroughly for future reference
4. **Use the NVD CPE search tool** (https://nvd.nist.gov/products/cpe/search) to find correct product and vendor names
5. **Consider rate limiting** when running the scanner locally - use of an NVD API key is recommended

Sources: [docs/wiki/development/cve-scan.md:32-34]()