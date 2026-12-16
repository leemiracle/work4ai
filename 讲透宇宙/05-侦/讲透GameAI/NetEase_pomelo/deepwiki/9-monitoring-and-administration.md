<!-- source: DeepWiki mcp.deepwiki.com · repo NetEase/pomelo · page 9 Monitoring and Administration · fetched 2026-11-12 -->

# Monitoring and Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bin/pomelo
- lib/components/monitor.js
- lib/modules/console.js
- lib/monitor/monitor.js

</details>



This document provides detailed information about Pomelo's monitoring and administration capabilities, which allow developers and operators to observe the status of game servers, gather performance metrics, and perform administrative operations on running Pomelo applications.

## Overview

The Pomelo framework includes a built-in monitoring and administration system that provides:

1. Real-time server monitoring (memory usage, CPU, connections)
2. Remote administration capabilities
3. Command-line interface for server management
4. Process and application lifecycle control

The monitoring system uses a master-agent architecture where each server reports to a master server, which provides a centralized point for monitoring and administration.

```mermaid
graph TD
    subgraph "Monitoring Architecture"
        Master["Master Server"]
        MonitorConsole["Monitor Console"]
        AdminClient["Admin Client"]
        
        subgraph "Server Processes"
            Server1["Game Server 1"]
            Server2["Game Server 2"]
            ServerN["Game Server N"]
        end
        
        Master --- MonitorConsole
        AdminClient --- Master
        Server1 --- MonitorConsole
        Server2 --- MonitorConsole
        ServerN --- MonitorConsole
    end
```

Sources: [lib/monitor/monitor.js:11-28](), [bin/pomelo:18-19]()

## Monitoring Component

The monitoring component is responsible for collecting and reporting server metrics. It's implemented as a standard Pomelo component that's loaded during the application startup process.

### Architecture

Each server in a Pomelo application has a monitor client that connects to the master server. The monitor client reports server information such as memory usage, CPU usage, and other metrics.

```mermaid
sequenceDiagram
    participant "Server Process" as Server
    participant "Monitor Component" as Monitor
    participant "Master Server" as Master
    
    Server->>Monitor: "start()"
    Monitor->>Monitor: "registerDefaultModules()"
    Monitor->>Monitor: "loadModules()"
    Monitor->>Master: "connect to master"
    Master-->>Monitor: "connection established"
    Monitor-->>Server: "monitoring started"
    
    loop Periodic Reporting
        Monitor->>Master: "report metrics"
    end
```

Sources: [lib/monitor/monitor.js:32-58](), [lib/components/monitor.js:15-29]()

### Implementation

The monitor component is implemented in two main files:

1. `lib/components/monitor.js` - The component wrapper
2. `lib/monitor/monitor.js` - The actual monitor implementation

The monitor creates a console client that connects to the master server and reports server information:

```mermaid
classDiagram
    class Monitor {
        -app
        -serverInfo
        -masterInfo
        -modules
        -monitorConsole
        +start(cb)
        +startConsole(cb)
        +stop(cb)
        +reconnect(masterInfo)
    }
    
    class Component {
        -monitor
        +start(cb)
        +stop(force, cb)
        +reconnect(masterInfo)
    }
    
    Component --> Monitor: contains
```

Sources: [lib/monitor/monitor.js:11-84](), [lib/components/monitor.js:15-37]()

## Administration Console

The administration console provides a way to manage and control Pomelo applications. It includes both server-side modules and client-side tools.

### Console Module

The console module (`__console__`) handles administrative commands sent to servers:

```mermaid
graph TD
    subgraph "Console Module"
        Client["Client Handler"]
        Monitor["Monitor Handler"]
        
        Client --> Stop["stop()"]
        Client --> Kill["kill()"]
        Client --> List["list()"]
        Client --> Add["add()"]
        Client --> Restart["restart()"]
        Client --> AddCron["addCron()"]
        Client --> RemoveCron["removeCron()"]
        Client --> Blacklist["blacklist()"]
        
        Monitor --> StopM["stop handler"]
        Monitor --> ListM["list handler"]
        Monitor --> KillM["kill handler"]
        Monitor --> RestartM["restart handler"]
        Monitor --> CronsM["cron handlers"]
        Monitor --> BlacklistM["blacklist handler"]
    end
```

Sources: [lib/modules/console.js:13-19](), [lib/modules/console.js:25-81](), [lib/modules/console.js:83-114]()

### Command Processing Flow

When an administration command is issued, it follows this flow:

```mermaid
sequenceDiagram
    participant "Admin CLI" as CLI
    participant "Admin Client" as Client
    participant "Master Server" as Master
    participant "Target Server" as Server
    
    CLI->>Client: "issue command"
    Client->>Master: "send command"
    
    alt Command for specific server
        Master->>Server: "forward command"
        Server->>Server: "process command"
        Server-->>Master: "return result"
    else Command for all servers
        Master->>Server: "broadcast command"
        Server->>Server: "process command"
        Server-->>Master: "return result"
    end
    
    Master-->>Client: "aggregate results"
    Client-->>CLI: "display results"
```

Sources: [lib/modules/console.js:115-175](), [bin/pomelo:76-116]()

## Command-Line Interface

Pomelo provides a powerful command-line interface for monitoring and administering applications. The CLI is available through the `pomelo` command.

### Available Commands

The CLI supports the following main administration commands:

| Command | Description | Options |
|---------|-------------|---------|
| `list` | List all servers and their status | `--username`, `--password`, `--host`, `--port` |
| `add` | Add a new server to the cluster | `--username`, `--password`, `--host`, `--port` |
| `stop` | Stop specific servers | `--username`, `--password`, `--host`, `--port` |
| `kill` | Kill the entire application | `--username`, `--password`, `--host`, `--port`, `--force` |
| `restart` | Restart servers | `--username`, `--password`, `--host`, `--port`, `--type`, `--id` |

Sources: [bin/pomelo:68-128]()

### Example Usage

To list all servers in a Pomelo application:

```
pomelo list
```

To stop a specific server:

```
pomelo stop connector-server-1
```

To restart all servers of a specific type:

```
pomelo restart --type connector
```

Sources: [bin/pomelo:68-102]()

## Monitoring Metrics

The monitoring system collects and reports the following metrics for each server:

| Metric | Description |
|--------|-------------|
| `serverId` | Server identifier |
| `serverType` | Type of server (connector, game, etc.) |
| `pid` | Process ID |
| `rss` | Resident Set Size (memory usage in MB) |
| `heapTotal` | Total heap size (in MB) |
| `heapUsed` | Used heap size (in MB) |
| `uptime` | Server uptime (in minutes) |

These metrics are available through the `list` command and can be used to monitor the health of your Pomelo application.

```mermaid
graph TD
    subgraph "Server Metrics Collection"
        List["list command"]
        List -->|"triggers"| Agent["monitor agent"]
        Agent -->|"collects"| ServerMetrics["server metrics"]
        ServerMetrics -->|"includes"| Memory["memory metrics"]
        ServerMetrics -->|"includes"| Process["process metrics"]
        Memory -->|"contains"| RSS["RSS (MB)"]
        Memory -->|"contains"| HeapTotal["Heap Total (MB)"]
        Memory -->|"contains"| HeapUsed["Heap Used (MB)"]
        Process -->|"contains"| PID["Process ID"]
        Process -->|"contains"| Uptime["Uptime (min)"]
    end
```

Sources: [lib/modules/console.js:34-44](), [bin/pomelo:377-411]()

## Server Management Operations

### Starting Servers

New servers can be added to a running Pomelo application using the `add` command. The command checks if the specified port is available and then starts the server:

```mermaid
flowchart TD
    A["add command"] --> B{"Check port"}
    B -->|"Port available"| C["Start server"]
    B -->|"Port occupied"| D["Return error"]
    C --> E["Server started"]
```

Sources: [lib/modules/console.js:252-258](), [lib/modules/console.js:348-373]()

### Stopping Servers

Servers can be stopped gracefully using the `stop` command:

```mermaid
flowchart TD
    A["stop command"] --> B{"Specific servers?"}
    B -->|"Yes"| C["Stop specified servers"]
    B -->|"No"| D["Stop all servers"]
    C --> E["Return status"]
    D --> F["Notify all servers"]
    F --> G["Stop application"]
    G --> E
```

Sources: [lib/modules/console.js:148-175](), [bin/pomelo:91-102]()

### Restarting Servers

The `restart` command allows restarting specific servers or all servers of a certain type:

```mermaid
flowchart TD
    A["restart command"] --> B{"Server ID specified?"}
    B -->|"Yes"| C["Restart specific server"]
    B -->|"No"| D{"Server type specified?"}
    D -->|"Yes"| E["Restart all servers of type"]
    D -->|"No"| F["Restart all servers"]
    C --> G["Return results"]
    E --> G
    F --> G
```

Sources: [lib/modules/console.js:177-232](), [bin/pomelo:118-128]()

## Security Considerations

The administration interface requires authentication using a username and password. Default credentials are:

- Username: `admin`
- Password: `admin`

It is highly recommended to change these default credentials for production deployments.

Sources: [bin/pomelo:32-33]()

## Integration with Custom Monitoring Systems

The monitor component can be extended with custom modules to integrate with external monitoring systems or to collect additional metrics. This is done by implementing a module that conforms to Pomelo's module interface and registering it with the monitor.

Sources: [lib/monitor/monitor.js:38]()

## Conclusion

Pomelo's monitoring and administration system provides a comprehensive set of tools for observing and managing your game servers. By utilizing these tools, you can ensure the stability and performance of your Pomelo application, respond quickly to issues, and perform administrative tasks without service disruption.

For more detailed information about specific components of the monitoring system, see [Monitor Component](#9.1) and [Administration Console](#9.2).

---

