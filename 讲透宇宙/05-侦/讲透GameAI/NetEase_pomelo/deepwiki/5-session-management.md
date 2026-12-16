<!-- source: DeepWiki mcp.deepwiki.com · repo NetEase/pomelo · page 5 Session Management · fetched 2026-11-12 -->

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/common/remote/frontend/sessionRemote.js
- lib/common/service/backendSessionService.js
- lib/common/service/sessionService.js
- lib/components/backendSession.js
- test/service/sessionService.js

</details>



## Purpose and Scope

This document explains how user sessions are managed in the Pomelo framework. Sessions represent the state of connected clients and allow servers to track user information and communicate with specific clients. This page covers the session lifecycle, how sessions are maintained across frontend and backend servers, and the key APIs for working with sessions.

For information about client connections, see [Connection Management](#4). For details on how messages are sent between clients and servers using channels, see [Messaging and Channels](#6).

## Overview of Session Architecture

Sessions in Pomelo follow a distributed model aligned with the framework's frontend/backend architecture:

- **Frontend Sessions**: Actual session objects created and maintained on frontend servers
- **Backend Sessions**: Proxy objects that allow backend servers to interact with sessions

```mermaid
graph TD
    subgraph "Client Side"
        Client["Client"]
    end
    
    subgraph "Frontend Server"
        SS["SessionService"] -->|"creates/manages"| Session["Session"]
        Session -->|"exposes as"| FS["FrontendSession"]
        SR["SessionRemote"] -->|"provides RPC access"| Session
    end
    
    subgraph "Backend Server"
        BSS["BackendSessionService"] -->|"creates/manages"| BS["BackendSession"]
    end
    
    Client <-->|"socket connection"| Session
    BS <-->|"RPC calls"| SR
```

Sources: [lib/common/service/sessionService.js:23-30](), [lib/common/service/sessionService.js:431-452](), [lib/common/service/backendSessionService.js:22-33]()

## Session Classes

Pomelo provides three distinct session classes, each serving a specific purpose in the architecture:

### 1. Session

The internal session class created on frontend servers that maintains the actual connection to clients.

Key properties:
- `id`: Unique session identifier
- `frontendId`: ID of the frontend server hosting the session
- `uid`: User ID (set after binding)
- `settings`: Custom key-value pairs
- `__socket__`: The actual socket connection to the client

### 2. FrontendSession

A wrapper around the internal Session object exposed to application code on frontend servers.

```mermaid
classDiagram
    class Session {
        +id
        +frontendId
        +uid
        +settings
        -__socket__
        -__sessionService__
        -__state__
        +bind(uid)
        +unbind(uid)
        +set(key, value)
        +get(key)
        +send(msg)
        +closed(reason)
        +toFrontendSession()
    }
    
    class FrontendSession {
        +id
        +frontendId
        +uid
        +settings
        -__session__
        +bind(uid, cb)
        +unbind(uid, cb)
        +set(key, value)
        +get(key)
        +push(key, cb)
        +pushAll(cb)
        +export()
    }
    
    class BackendSession {
        +id
        +frontendId
        +uid
        +settings
        -__sessionService__
        +bind(uid, cb)
        +unbind(uid, cb)
        +set(key, value)
        +get(key)
        +push(key, cb)
        +pushAll(cb)
    }
    
    Session --> FrontendSession : creates
    BackendSession ..> FrontendSession : proxies
```

Sources: [lib/common/service/sessionService.js:431-452](), [lib/common/service/sessionService.js:557-617](), [lib/common/service/backendSessionService.js:216-311]()

## SessionService

The `SessionService` is a core component that manages client sessions on frontend servers. It is responsible for creating, storing, retrieving, and removing sessions.

### Key Data Structures

```mermaid
graph TD
    SS["SessionService"] -->|"stores"| Sessions["sessions: Map(sid → Session)"]
    SS -->|"stores"| UidMap["uidMap: Map(uid → Session[])"]
    
    Sessions -->|"contains"| S1["Session(id=1)"]
    Sessions -->|"contains"| S2["Session(id=2)"]
    Sessions -->|"contains"| S3["Session(id=3)"]
    
    UidMap -->|"contains"| U1["uid1: [Session]"]
    UidMap -->|"contains"| U2["uid2: [Session]"]
    
    U1 -->|"references"| S1
    U2 -->|"references"| S2
    U2 -->|"references"| S3
```

Sources: [lib/common/service/sessionService.js:23-30]()

### Core Operations

#### Session Creation

```javascript
// Create a new session when a client connects
var session = sessionService.create(sid, frontendId, socket);
```

The created session is stored in the `sessions` map using its ID as the key.

Sources: [lib/common/service/sessionService.js:44-49]()

#### Binding to User ID

When a user authenticates, their session is bound to their user ID:

```javascript
sessionService.bind(sid, uid, function(err) {
  if (err) {
    // Handle error
  }
  // User successfully bound to session
});
```

This operation:
1. Links the session with the user ID
2. Adds the session to the `uidMap` under the user ID
3. Sets the session's `uid` property

Sources: [lib/common/service/sessionService.js:57-108]()

#### Session Lookup

Sessions can be retrieved by session ID or user ID:

```javascript
// Get by session ID
var session = sessionService.get(sid);

// Get by user ID
var sessions = sessionService.getByUid(uid);
```

Sources: [lib/common/service/sessionService.js:163-178]()

#### Sending Messages

Messages can be sent to specific sessions or to all sessions of a user:

```javascript
// Send to specific session
sessionService.sendMessage(sid, message);

// Send to all sessions of a user
sessionService.sendMessageByUid(uid, message);
```

Sources: [lib/common/service/sessionService.js:339-373]()

#### Kicking Users

Users can be kicked by user ID or session ID:

```javascript
// Kick all sessions of a user
sessionService.kick(uid, reason, function(err) {
  // Sessions kicked
});

// Kick specific session
sessionService.kickBySessionId(sid, reason, function(err) {
  // Session kicked
});
```

Kicking a session:
1. Closes the session
2. Removes it from the `sessions` map and `uidMap`
3. Disconnects the underlying socket

Sources: [lib/common/service/sessionService.js:253-310]()

## Session Lifecycle

The lifecycle of a session in Pomelo follows these stages:

```mermaid
stateDiagram-v2
    [*] --> Created: "new Session(sid, frontendId, socket)"
    Created --> Bound: "session.bind(uid)"
    Bound --> DataAdded: "session.set(key, value)"
    DataAdded --> DataAdded: "More data operations"
    DataAdded --> Closed: "session.closed(reason)"
    Bound --> Closed: "session.closed(reason)"
    Created --> Closed: "session.closed(reason)"
    Closed --> [*]: "socket.disconnect()"
```

Sources: [lib/common/service/sessionService.js:431-552]()

## Backend Session Management

Backend servers interact with sessions through the `BackendSessionService` and `BackendSession` classes. These provide a way for backend game logic to access and modify session data that is physically stored on frontend servers.

### BackendSessionService

The `BackendSessionService` provides methods to:
- Get sessions from frontend servers by ID or user ID
- Bind or unbind users to sessions
- Push data changes to frontend sessions
- Kick users from frontend servers

All operations are performed through RPC calls to the `sessionRemote` service on frontend servers.

Sources: [lib/common/service/backendSessionService.js:22-194](), [lib/common/remote/frontend/sessionRemote.js:7-86]()

### BackendSession

The `BackendSession` class is a proxy object that represents a frontend session on a backend server. Key characteristics:

1. Changes to `settings` are local only (not automatically sent to frontend)
2. Changes must be explicitly pushed using `push()` or `pushAll()` methods
3. The session provides the same interface as `FrontendSession` but works through RPC

```javascript
// Example: Updating a session from a backend server
backendSession.set('gold', 100);  // Local change only
backendSession.push('gold', function(err) {
  // Change has been pushed to frontend session
});

// Or push all changes at once
backendSession.pushAll(function(err) {
  // All changes pushed to frontend
});
```

Sources: [lib/common/service/backendSessionService.js:216-298]()

## Session Communication Flow

This diagram illustrates how a typical session interaction works between frontend and backend servers:

```mermaid
sequenceDiagram
    participant Client
    participant FrontendServer
    participant BackendServer
    
    Client->>FrontendServer: Connect
    FrontendServer->>FrontendServer: sessionService.create(sid, frontendId, socket)
    
    Client->>FrontendServer: Login with uid
    FrontendServer->>FrontendServer: sessionService.bind(sid, uid)
    
    Client->>FrontendServer: Request (route)
    FrontendServer->>BackendServer: RPC to backend handler
    
    BackendServer->>FrontendServer: backendSessionService.get(frontendId, sid)
    FrontendServer-->>BackendServer: Session data
    
    BackendServer->>BackendServer: backendSession.set('score', 1000)
    BackendServer->>FrontendServer: backendSession.push('score')
    
    BackendServer-->>FrontendServer: Response
    FrontendServer-->>Client: Response
    
    FrontendServer->>Client: session.send(notification)
```

Sources: [lib/common/service/sessionService.js:339-373](), [lib/common/service/backendSessionService.js:44-193]()

## Single Session Mode

Pomelo supports a "single session" mode where each user ID can only be bound to one session at a time. This is configured when creating the `SessionService`:

```javascript
var sessionService = new SessionService({singleSession: true});
```

When enabled, attempts to bind a user ID to a session will fail if the user ID is already bound to another active session.

Sources: [lib/common/service/sessionService.js:23-28](), [lib/common/service/sessionService.js:83-88]()

## Best Practices

1. **Separate session attributes based on persistence needs**:
   - Store temporary data in sessions
   - Store permanent data in databases

2. **Push selectively from backend sessions**:
   - Use `push()` for individual keys when possible
   - Use `pushAll()` only when necessary

3. **Handle session closed events**:
   - Listen for `closed` events to clean up resources
   - Clear any cached references to closed sessions

4. **Use sessions for message routing**:
   - Sessions provide a direct communication channel to clients
   - Use `session.send()` for targeted messages

5. **Be cautious with session.uid**:
   - Always verify a session is bound before using the uid
   - Check for null uid when needed

Sources: [lib/common/service/sessionService.js:432-552](), [lib/common/service/backendSessionService.js:216-298]()

## Session Data Management Table

| Operation | Frontend Session | Backend Session | Notes |
|-----------|------------------|----------------|-------|
| Create | `sessionService.create()` | `backendSessionService.create()` | Frontend creates real sessions, backend creates proxies |
| Get | `sessionService.get(sid)` | `backendSessionService.get(frontendId, sid, cb)` | Backend uses async callbacks due to RPC |
| Get by UID | `sessionService.getByUid(uid)` | `backendSessionService.getByUid(frontendId, uid, cb)` | Returns array of sessions |
| Set data | `session.set(key, value)` | `backendSession.set(key, value)` | Backend changes are local only |
| Get data | `session.get(key)` | `backendSession.get(key)` | Retrieves from settings object |
| Push changes | `frontendSession.push(key)` | `backendSession.push(key)` | Synchronizes with real session |
| Bind user | `session.bind(uid)` | `backendSession.bind(uid, cb)` | Associates session with user ID |
| Kick | `sessionService.kick(uid)` | `backendSessionService.kickByUid(frontendId, uid)` | Disconnects user sessions |

Sources: [lib/common/service/sessionService.js:44-409](), [lib/common/service/backendSessionService.js:44-193]()

---

