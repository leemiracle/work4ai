<!-- source: DeepWiki mcp.deepwiki.com · repo NetEase/pomelo · page 7 RPC System · fetched 2026-11-12 -->

# RPC System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/components/master.js
- lib/components/proxy.js
- lib/components/remote.js
- lib/util/events.js
- lib/util/pathUtil.js

</details>



The RPC (Remote Procedure Call) System is a core component of Pomelo that enables communication between distributed servers. It provides the foundation for frontend servers to communicate with backend servers and for different backend servers to communicate with each other. This document describes the architecture, components, and usage of the RPC system in Pomelo.

For information about request processing through handlers and filters, see [Request Processing](#6.2).

## Architecture Overview

The RPC system in Pomelo consists of two primary components:

1. **Proxy Component**: Runs on the client side of an RPC call, generating proxies for remote services and routing requests
2. **Remote Component**: Runs on the server side of an RPC call, exposing local services to be called remotely

These components work together to enable transparent communication between different servers in a Pomelo application.

```mermaid
graph LR
    subgraph "Server A"
        AppA["Application"] -->|"Uses"| ProxyA["Proxy Component"]
        ProxyA -->|"Creates"| RpcClientA["RPC Client"]
    end
    
    subgraph "Server B"
        AppB["Application"] -->|"Uses"| RemoteB["Remote Component"]
        RemoteB -->|"Creates"| RpcServerB["RPC Server"]
        RpcServerB -->|"Loads"| RemoteServicesB["Remote Services"]
    end
    
    RpcClientA -->|"RPC Requests"| RpcServerB
    RpcServerB -->|"RPC Responses"| RpcClientA
```

Sources: [lib/components/proxy.js:1-262](), [lib/components/remote.js:1-116]()

## RPC Communication Flow

The following diagram illustrates the typical flow of an RPC call between servers in Pomelo:

```mermaid
sequenceDiagram
    participant ClientServer as "Client Server"
    participant ProxyComponent as "Proxy Component"
    participant RemoteComponent as "Remote Component"
    participant TargetServer as "Target Server"
    
    ClientServer->>ProxyComponent: app.rpc.serverType.service.method(...)
    Note over ProxyComponent: Apply RPC before filters
    ProxyComponent->>ProxyComponent: Route selection
    ProxyComponent->>RemoteComponent: Send RPC request
    RemoteComponent->>TargetServer: Invoke method on service
    TargetServer-->>RemoteComponent: Return result
    RemoteComponent-->>ProxyComponent: Send RPC response
    Note over ProxyComponent: Apply RPC after filters
    ProxyComponent-->>ClientServer: Return result
```

Sources: [lib/components/proxy.js:45-151](), [lib/components/remote.js:36-68]()

## Proxy Component

The Proxy component is responsible for sending RPC requests to remote servers. It generates proxies for remote services and provides a convenient API for making RPC calls.

### Initialization and Lifecycle

The Proxy component follows Pomelo's component lifecycle:

1. **Creation**: The component is created during application startup
2. **Start**: Initializes RPC filters and error handlers
3. **AfterStart**: Exposes RPC interfaces via `app.rpc` and `app.sysrpc`
4. **Server Events**: Listens for server add/remove/replace events to update available servers

Sources: [lib/components/proxy.js:64-100](), [lib/components/proxy.js:107-140]()

### Proxy Generation

The Proxy component dynamically generates proxy objects based on the available remote servers. It creates proxies for both system (`sys`) and user-defined remote services.

```mermaid
graph TD
    ProxyComponent["Proxy Component"] -->|"Listens to"| Events["Server Events"]
    Events -->|"ADD_SERVERS"| AddServers["addServers()"]
    Events -->|"REMOVE_SERVERS"| RemoveServers["removeServers()"]
    Events -->|"REPLACE_SERVERS"| ReplaceServers["replaceServers()"]
    
    AddServers -->|"Calls"| GenProxies["genProxies()"]
    ReplaceServers -->|"Calls"| GenProxies
    
    GenProxies -->|"For each server"| GetProxyRecords["getProxyRecords()"]
    GetProxyRecords -->|"Gets"| SysRemote["System Remote Path"]
    GetProxyRecords -->|"Gets"| UserRemote["User Remote Path"]
    
    SysRemote -->|"Creates"| SysProxy["System Proxies (app.sysrpc)"]
    UserRemote -->|"Creates"| UserProxy["User Proxies (app.rpc)"]
```

Sources: [lib/components/proxy.js:107-140](), [lib/components/proxy.js:177-229](), [lib/util/pathUtil.js:12-70]()

### RPC Routing

The Proxy component includes a routing mechanism to determine which server of a specific type should receive an RPC request. By default, it uses a CRC-based algorithm on the session UID to ensure that requests from the same client are consistently routed to the same server (providing session stickiness).

Custom routing strategies can be configured through the application's `__routes__` configuration.

Sources: [lib/components/proxy.js:231-261]()

## Remote Component

The Remote component exposes local services to be called remotely by other servers. It creates an RPC server that listens for incoming RPC requests and routes them to the appropriate local service.

### Initialization and Lifecycle

The Remote component follows Pomelo's component lifecycle:

1. **Creation**: The component is created during application startup
2. **Start**: Creates an RPC server and loads remote service modules
3. **Stop**: Stops the RPC server when the application shuts down

Sources: [lib/components/remote.js:51-68]()

### Remote Service Path Resolution

Remote services are loaded from specific directories based on server type and role:

1. **System Remote Services**: Core services provided by the Pomelo framework
2. **User Remote Services**: Custom services defined by the application

```mermaid
graph TD
    RemoteComponent["Remote Component"] -->|"Calls"| GenRemote["genRemote()"]
    GenRemote -->|"Calls"| GetRemotePaths["getRemotePaths()"]
    
    GetRemotePaths -->|"If frontend"| SysFrontend["System Frontend Path: lib/common/remote/frontend"]
    GetRemotePaths -->|"If backend"| SysBackend["System Backend Path: lib/common/remote/backend"]
    
    GetRemotePaths -->|"User path"| UserPath["User Path: app/servers/[serverType]/remote"]
    
    SysFrontend -->|"Creates record"| RemotePathRecord1["remotePathRecord('sys', serverType, path)"]
    SysBackend -->|"Creates record"| RemotePathRecord2["remotePathRecord('sys', serverType, path)"]
    UserPath -->|"Creates record"| RemotePathRecord3["remotePathRecord('user', serverType, path)"]
    
    RemotePathRecord1 -->|"Loads"| RemoteServer["RPC Server"]
    RemotePathRecord2 -->|"Loads"| RemoteServer
    RemotePathRecord3 -->|"Loads"| RemoteServer
```

Sources: [lib/components/remote.js:77-98](), [lib/util/pathUtil.js:12-70]()

## RPC Filters

The RPC system supports filters for pre and post-processing of RPC requests. These filters can be used for logging, authentication, error handling, and other cross-cutting concerns.

### Adding RPC Filters

Filters can be added to the Pomelo application using:

```javascript
// Before filters (executed before RPC requests)
app.rpcBefore(filter);

// After filters (executed after RPC responses)
app.rpcAfter(filter);

// Error handler (executed when RPC calls fail)
app.rpcErrorHandler(handler);
```

When the Proxy component starts, it loads these filters and attaches them to the RPC client.

Sources: [lib/components/proxy.js:64-82]()

## Using the RPC System

The RPC system provides two interfaces for making remote calls:

1. **User RPC (app.rpc)**: For application-defined remote services
2. **System RPC (app.sysrpc)**: For Pomelo framework remote services

### Making RPC Calls

RPC calls can be made using the following syntax:

```javascript
// User RPC call
app.rpc.serverType.service.method(sid, msg, cb);

// System RPC call
app.sysrpc.serverType.service.method(sid, msg, cb);
```

Where:
- `serverType`: The type of server to call (e.g., "chat", "game", "connector")
- `service`: The name of the remote service
- `method`: The method to call on the service
- `sid`: The target server ID (or null to use routing)
- `msg`: The parameters to pass to the method
- `cb`: Callback function for the result

For lower-level control, you can also use:

```javascript
app.rpcInvoke(serverId, msg, cb);
```

Sources: [lib/components/proxy.js:92-99](), [lib/components/proxy.js:149-151]()

## Directory Structure for Remote Services

Remote services follow a specific directory structure within a Pomelo application:

```
pomelo-app/
├── app/
│   └── servers/
│       ├── chat/
│       │   └── remote/
│       │       └── chatRemote.js  // User remote service for chat servers
│       └── game/
│           └── remote/
│               └── gameRemote.js  // User remote service for game servers
└── node_modules/
    └── pomelo/
        └── lib/
            └── common/
                └── remote/
                    ├── frontend/  // System remote services for frontend servers
                    └── backend/   // System remote services for backend servers
```

Sources: [lib/util/pathUtil.js:12-27]()

## Example: Creating and Using Remote Services

Here's a typical workflow for using the RPC system:

1. **Define a remote service** in the appropriate directory
2. **Access the service** from another server using `app.rpc`
3. **Process the result** in the callback

The RPC system handles all the underlying communication, service discovery, and error handling.

---

