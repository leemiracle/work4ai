<!-- source: DeepWiki mcp.deepwiki.com · repo osquery/osquery · page 1 Overview · fetched 2026-11-19 -->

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

