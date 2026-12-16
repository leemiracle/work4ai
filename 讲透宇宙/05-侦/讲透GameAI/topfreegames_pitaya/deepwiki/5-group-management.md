<!-- source: DeepWiki mcp.deepwiki.com · repo topfreegames/pitaya · page 5 Group Management · fetched 2026-11-12 -->

# Group Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/demo/chat/main.go
- examples/demo/cluster/main.go
- examples/demo/cluster/services/connector.go
- examples/demo/cluster/services/room.go
- examples/demo/cluster_grpc/main.go
- examples/demo/cluster_grpc/services/connector.go

</details>



Group Management in Pitaya provides a system for organizing client sessions into logical collections and enabling efficient broadcasting of messages to multiple users simultaneously. This system is fundamental for implementing features like chat rooms, game lobbies, multiplayer sessions, and any scenario requiring coordinated communication among multiple connected clients.

For information about session management and client connections, see [Session Management](#2.3). For details about message handling and routing, see [Handler System](#2.2).

## Overview

The group management system operates through the `groups` package and provides memory-based grouping of sessions identified by their unique identifiers (UIDs). Groups support dynamic membership management, allowing sessions to join and leave groups during their lifecycle, and provide broadcasting capabilities to efficiently send messages to all group members.

```mermaid
graph TB
    subgraph "Group Management Architecture"
        APP["Pitaya Application"]
        GS["Groups Service<br/>(MemoryGroupService)"]
        GM["Group Manager<br/>(groups.NewMemoryGroupService)"]
    end
    
    subgraph "Session Integration"
        S1["Session 1<br/>(UID: user123)"]
        S2["Session 2<br/>(UID: user456)"]
        S3["Session 3<br/>(UID: user789)"]
    end
    
    subgraph "Group Operations"
        CREATE["GroupCreate<br/>(room creation)"]
        ADD["GroupAddMember<br/>(join operations)"]
        REMOVE["GroupRemoveMember<br/>(leave operations)"]
        LIST["GroupMembers<br/>(member listing)"]
        COUNT["GroupCountMembers<br/>(statistics)"]
        BROADCAST["GroupBroadcast<br/>(message distribution)"]
    end
    
    subgraph "Group Storage"
        ROOM1["Group: 'room'<br/>[user123, user456]"]
        LOBBY1["Group: 'lobby'<br/>[user789]"]
        CHAT1["Group: 'chat'<br/>[user123, user789]"]
    end
    
    APP --> GS
    GS --> GM
    
    S1 --> ADD
    S2 --> ADD
    S3 --> ADD
    
    CREATE --> ROOM1
    ADD --> ROOM1
    ADD --> LOBBY1
    ADD --> CHAT1
    
    BROADCAST --> ROOM1
    BROADCAST --> LOBBY1
    BROADCAST --> CHAT1
    
    LIST --> ROOM1
    COUNT --> ROOM1
    REMOVE --> ROOM1
```

Sources: [examples/demo/chat/main.go:111](), [examples/demo/cluster/main.go:99](), [examples/demo/cluster_grpc/main.go:115]()

## Group Service Configuration

Group services are configured during application initialization through the builder pattern. Pitaya provides a memory-based group service implementation that stores group membership information in local memory.

```mermaid
graph LR
    subgraph "Application Builder"
        BUILDER["pitaya.NewDefaultBuilder"]
        CONFIG["builder.Config.Groups.Memory"]
        GROUPS["builder.Groups"]
    end
    
    subgraph "Group Service Creation"
        MEMORY["groups.NewMemoryGroupService"]
        SERVICE["MemoryGroupService Instance"]
    end
    
    subgraph "Application Build"
        APP["app = builder.Build()"]
        RUNTIME["Group Operations Available"]
    end
    
    BUILDER --> CONFIG
    CONFIG --> MEMORY
    MEMORY --> SERVICE
    SERVICE --> GROUPS
    GROUPS --> APP
    APP --> RUNTIME
```

The group service is assigned to the builder before application construction:

| Configuration Step | Code Location | Purpose |
|-------------------|---------------|---------|
| Service Creation | `groups.NewMemoryGroupService(builder.Config.Groups.Memory)` | Initialize memory-based group storage |
| Builder Assignment | `builder.Groups = service` | Attach group service to application builder |
| Application Build | `app = builder.Build()` | Integrate group service into runtime |

Sources: [examples/demo/chat/main.go:111](), [examples/demo/cluster/main.go:99](), [examples/demo/cluster_grpc/main.go:115]()

## Group Lifecycle Operations

### Group Creation

Groups must be explicitly created before members can be added. Group creation typically occurs during application initialization or when dynamic group creation is required.

```mermaid
graph TD
    subgraph "Group Creation Flow"
        START["Application Start"]
        CREATE["app.GroupCreate(ctx, groupName)"]
        STORAGE["Group Entry in MemoryGroupService"]
        READY["Group Ready for Members"]
        ERROR["Error Handling"]
    end
    
    START --> CREATE
    CREATE --> STORAGE
    STORAGE --> READY
    CREATE --> ERROR
    
    subgraph "Error Scenarios"
        DUP["Duplicate Group Name"]
        CTX["Context Cancellation"]
        SYS["System Error"]
    end
    
    ERROR --> DUP
    ERROR --> CTX
    ERROR --> SYS
```

Sources: [examples/demo/chat/main.go:116-119](), [examples/demo/cluster/services/room.go:76]()

### Member Management

Session UIDs are used as member identifiers within groups. The system provides operations for adding and removing members dynamically during session lifecycle.

```mermaid
graph TB
    subgraph "Member Management Operations"
        SESSION["Session with UID"]
        JOIN["GroupAddMember(ctx, groupName, uid)"]
        LEAVE["GroupRemoveMember(ctx, groupName, uid)"]
        QUERY["GroupMembers(ctx, groupName)"]
        COUNT["GroupCountMembers(ctx, groupName)"]
    end
    
    subgraph "Session Lifecycle Integration"
        BIND["Session.Bind(ctx, uid)"]
        ONCLOSE["Session.OnClose(callback)"]
        CLEANUP["Automatic Group Removal"]
    end
    
    subgraph "Group State"
        MEMBERS["Member List: [uid1, uid2, uid3]"]
        STATS["Member Count: 3"]
    end
    
    SESSION --> BIND
    BIND --> JOIN
    JOIN --> MEMBERS
    
    QUERY --> MEMBERS
    COUNT --> STATS
    
    ONCLOSE --> CLEANUP
    CLEANUP --> LEAVE
    LEAVE --> MEMBERS
```

Sources: [examples/demo/chat/main.go:87-92](), [examples/demo/cluster/services/room.go:138-143](), [examples/demo/cluster/services/room.go:161-169]()

## Broadcasting System

Group broadcasting enables efficient message distribution to all members of a group simultaneously. The broadcasting system integrates with the message routing infrastructure to deliver messages to appropriate frontend servers.

```mermaid
graph TB
    subgraph "Broadcasting Architecture"
        HANDLER["Message Handler"]
        BROADCAST["app.GroupBroadcast(ctx, frontend, group, route, message)"]
        ROUTER["Message Router"]
        MEMBERS["Group Member List"]
    end
    
    subgraph "Message Distribution"
        FRONTEND["Frontend Server Type"]
        ROUTE["Message Route"]
        PAYLOAD["Message Payload"]
        TARGETS["Target Sessions"]
    end
    
    subgraph "Delivery Mechanisms"
        PUSH["Session.Push()"]
        NOTIFY["Client Notification"]
        FRONTEND_DIST["Frontend Distribution"]
    end
    
    HANDLER --> BROADCAST
    BROADCAST --> ROUTER
    ROUTER --> MEMBERS
    
    BROADCAST --> FRONTEND
    BROADCAST --> ROUTE
    BROADCAST --> PAYLOAD
    
    MEMBERS --> TARGETS
    TARGETS --> PUSH
    PUSH --> NOTIFY
    
    FRONTEND --> FRONTEND_DIST
    FRONTEND_DIST --> NOTIFY
```

### Broadcasting Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `ctx` | `context.Context` | Request context | `ctx` |
| `frontendType` | `string` | Target frontend server type | `"connector"`, `"chat"` |
| `groupName` | `string` | Target group identifier | `"room"`, `"lobby"` |
| `route` | `string` | Message route for client | `"onMessage"`, `"onNewUser"` |
| `message` | `interface{}` | Payload to broadcast | `&UserMessage{...}` |

Sources: [examples/demo/chat/main.go:85](), [examples/demo/chat/main.go:99](), [examples/demo/cluster/services/room.go:151](), [examples/demo/cluster/services/room.go:175]()

## Integration Patterns

### Chat Room Pattern

The chat room pattern demonstrates typical group management usage for real-time communication applications.

```mermaid
graph TD
    subgraph "Chat Room Lifecycle"
        CONNECT["Client Connection"]
        BIND["Session Binding"]
        JOIN_GROUP["Join Room Group"]
        GET_MEMBERS["Retrieve Current Members"]
        NOTIFY_JOIN["Broadcast New User"]
        CHAT["Message Exchange"]
        DISCONNECT["Client Disconnect"]
        LEAVE_GROUP["Leave Room Group"]
    end
    
    subgraph "Group Operations"
        CREATE_ROOM["app.GroupCreate('room')"]
        ADD_MEMBER["app.GroupAddMember(ctx, 'room', uid)"]
        LIST_MEMBERS["app.GroupMembers(ctx, 'room')"]
        BROADCAST_MSG["app.GroupBroadcast(ctx, 'chat', 'room', 'onMessage', msg)"]
        REMOVE_MEMBER["app.GroupRemoveMember(ctx, 'room', uid)"]
    end
    
    subgraph "Session Events"
        ON_CLOSE["session.OnClose(callback)"]
        PUSH_MEMBERS["session.Push('onMembers', members)"]
    end
    
    CONNECT --> BIND
    BIND --> JOIN_GROUP
    JOIN_GROUP --> ADD_MEMBER
    ADD_MEMBER --> GET_MEMBERS
    GET_MEMBERS --> LIST_MEMBERS
    LIST_MEMBERS --> PUSH_MEMBERS
    GET_MEMBERS --> NOTIFY_JOIN
    NOTIFY_JOIN --> BROADCAST_MSG
    
    CHAT --> BROADCAST_MSG
    
    DISCONNECT --> ON_CLOSE
    ON_CLOSE --> LEAVE_GROUP
    LEAVE_GROUP --> REMOVE_MEMBER
```

Sources: [examples/demo/chat/main.go:70-94](), [examples/demo/chat/main.go:98-103]()

### Cluster Room Pattern

In cluster deployments, group operations are coordinated across multiple server instances, with frontend servers handling client connections and backend servers managing room logic.

```mermaid
graph TB
    subgraph "Frontend Server (Connector)"
        CLIENT["Client Connection"]
        CONNECTOR["Connector Service"]
        ROUTE["Route to Backend"]
    end
    
    subgraph "Backend Server (Room)"
        ROOM["Room Service"]
        GROUP_OPS["Group Operations"]
        BROADCAST_LOGIC["Broadcast Logic"]
    end
    
    subgraph "Group Management"
        CREATE["GroupCreate"]
        JOIN["GroupAddMember"]
        MEMBERS["GroupMembers"]
        BROADCAST["GroupBroadcast"]
        LEAVE["GroupRemoveMember"]
    end
    
    subgraph "Message Flow"
        PUSH["Session.Push"]
        NOTIFY["Client Notification"]
        FRONTEND_DIST["Frontend Distribution"]
    end
    
    CLIENT --> CONNECTOR
    CONNECTOR --> ROUTE
    ROUTE --> ROOM
    ROOM --> GROUP_OPS
    
    GROUP_OPS --> CREATE
    GROUP_OPS --> JOIN
    GROUP_OPS --> MEMBERS
    GROUP_OPS --> BROADCAST
    GROUP_OPS --> LEAVE
    
    BROADCAST --> BROADCAST_LOGIC
    BROADCAST_LOGIC --> FRONTEND_DIST
    FRONTEND_DIST --> PUSH
    PUSH --> NOTIFY
    NOTIFY --> CLIENT
```

Sources: [examples/demo/cluster/services/room.go:134-157](), [examples/demo/cluster/services/room.go:172-179]()

## Error Handling and Monitoring

Group operations include comprehensive error handling and provide monitoring capabilities for tracking group membership and activity.

### Error Scenarios

| Operation | Common Errors | Handling Strategy |
|-----------|---------------|-------------------|
| `GroupCreate` | Duplicate group, system error | Check existence, retry logic |
| `GroupAddMember` | Group not found, invalid UID | Validate group, verify session |
| `GroupRemoveMember` | Group not found, member not found | Silent failure acceptable |
| `GroupBroadcast` | Group not found, routing error | Log error, continue execution |

### Monitoring Integration

Group statistics are commonly integrated with application monitoring through periodic reporting:

```mermaid
graph LR
    subgraph "Monitoring Timer"
        TIMER["pitaya.NewTimer(interval, callback)"]
        CALLBACK["Statistics Collection"]
    end
    
    subgraph "Group Statistics"
        COUNT["GroupCountMembers"]
        MEMBERS["GroupMembers"]
        METRICS["Usage Metrics"]
    end
    
    subgraph "Reporting"
        LOG["Logger Output"]
        METRICS_SYS["Metrics System"]
        DASHBOARD["Monitoring Dashboard"]
    end
    
    TIMER --> CALLBACK
    CALLBACK --> COUNT
    CALLBACK --> MEMBERS
    COUNT --> METRICS
    MEMBERS --> METRICS
    
    METRICS --> LOG
    METRICS --> METRICS_SYS
    METRICS_SYS --> DASHBOARD
```

Sources: [examples/demo/chat/main.go:63-66](), [examples/demo/cluster/services/room.go:81-86]()

---

