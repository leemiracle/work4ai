<!-- source: DeepWiki mcp.deepwiki.com · repo NetEase/pomelo · page 3 Server Management · fetched 2026-11-12 -->

# Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bin/pomelo
- lib/components/monitor.js
- lib/master/master.js
- lib/master/starter.js
- lib/modules/console.js
- lib/monitor/monitor.js

</details>



This page provides an overview of how servers are managed within a Pomelo application. It covers the architecture of the server management system, the roles of different components, and how they interact to manage server processes. For more detailed information on specific topics, see the related pages:

- For details on the master server, see [Master Server](#3.1)
- For information about server lifecycle, see [Server Lifecycle](#3.2)
- For usage of the command-line interface, see [CLI Tool](#3.3)

## Overview

The server management system in Pomelo is responsible for controlling, coordinating, and monitoring server processes that make up a Pomelo application. It handles server initialization, startup, monitoring, stopping, and automatic recovery after failures.

```mermaid
graph TD
    subgraph "Server Management System"
        Master["Master Server"] -->|"Manages/Controls"| Servers["Server Processes"]
        CLI["Command Line Tool"] -->|"Commands"| Master
        Master -->|"Uses"| Starter["Server Starter"]
        Starter -->|"Starts/Stops"| Servers
        Servers -->|"Report to"| Master
        Monitor["Monitor Component"] -->|"Monitors"| Servers
    end
```

Sources: [lib/master/master.js](), [lib/master/starter.js](), [bin/pomelo]()

## Key Components

### Master Server

The master server is the central controller in the Pomelo architecture. It manages all other servers, processes administrative commands, and handles server registration and disconnection events. The master server is implemented in [lib/master/master.js]().

### Server Starter

The server starter is responsible for the actual process of starting and stopping server processes, both locally and remotely via SSH. It's implemented in [lib/master/starter.js]().

### CLI Tool

Pomelo provides a command-line interface for managing servers through commands like `start`, `stop`, `kill`, `list`, `add`, and `restart`. The CLI is implemented in [bin/pomelo]().

### Monitor Component

Each server in a Pomelo application has a monitor component that reports status to the master server and receives administrative commands. The monitor system is implemented in [lib/monitor/monitor.js]() and [lib/components/monitor.js]().

## Component Relationships

The following diagram shows the relationships between the code components that implement server management:

```mermaid
graph LR
    Master["Master Server<br>(lib/master/master.js)"] -->|"Uses"| Starter["Server Starter<br>(lib/master/starter.js)"]
    Master -->|"Creates"| MasterConsole["Master Console<br>(pomelo-admin)"]
    
    CLI["CLI Tool<br>(bin/pomelo)"] -->|"Commands"| Console["Console Module<br>(lib/modules/console.js)"]
    Console -->|"Uses"| Starter
    
    Monitor["Monitor Component<br>(lib/components/monitor.js)"] -->|"Creates"| MonitorClient["Monitor Client<br>(lib/monitor/monitor.js)"]
    MonitorClient -->|"Connects to"| MasterConsole
```

Sources: [lib/master/master.js](), [lib/modules/console.js](), [lib/master/starter.js](), [lib/monitor/monitor.js]()

## Server Management Workflow

The following sequence diagram illustrates the workflow of starting and managing servers in Pomelo:

```mermaid
sequenceDiagram
    participant CLI as "CLI Tool"
    participant Master as "Master Server"
    participant Starter as "Server Starter"
    participant Server as "Server Process"
    participant Monitor as "Monitor"
    
    CLI->>Master: "start" command
    Master->>Starter: runServers()
    Starter->>Server: Spawn Process
    Server->>Monitor: Create Monitor
    Monitor->>Master: Register with Master
    Master->>Starter: bindCpu()
    
    Note over Master,Monitor: Server Running
    
    CLI->>Master: "stop" command
    Master->>Server: Send stop signal
    Server->>Master: Unregister
    
    Note over Master,Server: Server Stopped
```

Sources: [lib/master/master.js:26-47](), [lib/master/starter.js:18-87](), [lib/modules/console.js:148-175]()

## Server Start Process

When a Pomelo application is started, the following process takes place:

1. The CLI or application code initiates the start command
2. The master server is started first
3. The master server loads its components and starts the master console
4. The master server uses the server starter to run other configured servers
5. Servers register with the master when they start

```mermaid
graph TD
    Start["Start Command"] -->|"Initiates"| MasterStart["Start Master Server"]
    MasterStart -->|"Creates"| MasterConsole["Master Console"]
    MasterStart -->|"Loads"| Modules["Admin Modules"]
    MasterStart -->|"Calls"| RunServers["starter.runServers()"]
    
    RunServers -->|"For Each Server"| Run["starter.run()"]
    Run -->|"Local Server"| LocalRun["starter.localrun()"]
    Run -->|"Remote Server"| SSHRun["starter.sshrun()"]
    
    LocalRun -->|"Creates"| ServerProcess["Server Process"]
    SSHRun -->|"Creates"| RemoteProcess["Remote Server Process"]
    
    ServerProcess -->|"Registers with"| MasterConsole
    RemoteProcess -->|"Registers with"| MasterConsole
```

Sources: [lib/master/master.js:26-47](), [lib/master/starter.js:18-87]()

## Server Stop Process

When servers are stopped, the following process takes place:

1. The CLI or application code initiates the stop command
2. The master server receives the stop command
3. The master server sends stop signals to the specified servers
4. Servers shut down gracefully
5. If stopping all servers, the master server also stops

This process can be seen in [lib/modules/console.js:148-175]().

## Local vs Remote Management

Pomelo supports both local and remote server management:

| Management Type | Description | Implementation |
|----------------|-------------|----------------|
| Local | Servers run on the same machine as the master | Uses `childProcess.spawn()` to start processes |
| Remote | Servers run on remote machines | Uses SSH to execute commands on remote servers |

The server starter determines whether to use local or remote management based on the server's host configuration:

```mermaid
flowchart TD
    Start["starter.run()"] -->|"Check Server Host"| Decision["Is Local Host?"]
    Decision -->|"Yes"| Local["Use localrun()"]
    Decision -->|"No"| Remote["Use sshrun()"]
    Local -->|"Spawn Process"| LocalProcess["Start Local Process"]
    Remote -->|"SSH Command"| RemoteProcess["Start Remote Process"]
```

Sources: [lib/master/starter.js:50-87](), [lib/master/starter.js:154-178]()

## Auto-Restart Mechanism

Pomelo implements an auto-restart mechanism for servers that crash or disconnect unexpectedly. This mechanism is controlled by server configuration properties:

| Property | Description |
|----------|-------------|
| `auto-restart` | When set to "true", the server will be automatically restarted if it disconnects |
| `restart-force` | When set to "true", the server will be forcibly restarted even if its port is occupied |

The auto-restart process:

1. Server disconnects from master
2. Master checks if auto-restart is enabled
3. Master pings the server host to check if it's reachable
4. Master checks if the server's port is available
5. Master starts a new server process

This mechanism is implemented in [lib/master/master.js:61-107]().

## Command-Line Interface

The Pomelo CLI provides commands for managing servers:

| Command | Description |
|---------|-------------|
| `start` | Start the application or specific servers |
| `stop` | Stop servers (specific servers or all) |
| `kill` | Kill the application forcibly |
| `list` | List all running servers and their status |
| `add` | Add a new server |
| `restart` | Restart servers |

For detailed usage of the CLI, see [CLI Tool](#3.3).

Sources: [bin/pomelo:51-142]()

## Summary

The server management system in Pomelo provides a comprehensive solution for controlling and monitoring server processes in a distributed application. The master server and server starter handle the mechanics of starting and stopping processes, while the monitor component provides status reporting and command handling. The CLI tool provides a convenient interface for managing servers from the command line.

This architecture supports both local and remote server management, enabling the creation of distributed applications that span multiple machines, all managed from a single control point.

---

