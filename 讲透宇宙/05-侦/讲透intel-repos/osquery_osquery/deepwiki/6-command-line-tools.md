<!-- source: DeepWiki mcp.deepwiki.com · repo osquery/osquery · page 6 Command-line Tools · fetched 2026-11-19 -->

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

