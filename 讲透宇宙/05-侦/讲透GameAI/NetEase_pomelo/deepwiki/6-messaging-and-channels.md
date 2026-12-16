<!-- source: DeepWiki mcp.deepwiki.com · repo NetEase/pomelo · page 6 Messaging and Channels · fetched 2026-11-12 -->

# Messaging and Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/common/remote/frontend/channelRemote.js
- lib/common/service/channelService.js
- test/application.js
- test/manager/mockChannelManager.js
- test/pomelo.js
- test/remote/channelRemote.js
- test/service/channel.js
- test/service/channelService.js
- test/util/pathUtil.js

</details>



This page documents the messaging and channel system in Pomelo, which provides mechanisms for grouping users and broadcasting messages to them. The channel system enables efficient message delivery patterns and facilitates communication between frontend and backend servers. For information about session management, see [Session Management](#5).

## Purpose and Core Concepts

The messaging and channel system in Pomelo serves the following purposes:

- Group users (identified by unique IDs) into named collections called channels
- Enable targeted message broadcasting to specific user groups
- Manage the routing of messages across distributed servers
- Provide an abstraction for efficient server-to-client communication

Sources: [lib/common/service/channelService.js:6-21](), [lib/common/service/channelService.js:198-211]()

## Architecture Overview

The messaging and channel system consists of two primary components:

1. **ChannelService**: Creates and manages channels, handles message routing
2. **Channel**: Represents a group of users with operations for membership management and message delivery

These components work with the frontend servers through the **ChannelRemote** interface, which handles the actual pushing of messages to connected clients.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Application"
        App["Application"] --> CS["ChannelService"]
    end
    
    subgraph "Channel System"
        CS --> Ch["Channels"]
        CS --> CR["ChannelRemote"]
        Ch --> Groups["User Groups"]
    end
    
    subgraph "Servers"
        FE["Frontend Servers"] --> CR
        BE["Backend Servers"] -- "RPC" --> CS
    end
    
    Ch -- "Message Pushing" --> Groups
    Groups -- "Grouped by" --> SID["Server ID"]
    
    Client["Clients"] <-- "Receive Messages" --> FE
```

Sources: [lib/common/service/channelService.js:21-31](), [lib/common/remote/frontend/channelRemote.js:8-14]()

## Channel Service

The `ChannelService` is the main entry point for the messaging system. It's responsible for creating and managing channels, as well as broadcasting messages to users.

### Initialization

The ChannelService is created by the channel component, which is a default loaded component in Pomelo. It can be accessed through:

```javascript
var channelService = app.get('channelService');
```

The service maintains a collection of channels and can be configured with options like:
- `prefix`: A string prefix for channel keys when using persistent storage
- `store`: An optional storage adapter for persisting channel data
- `broadcastFilter`: A function to filter broadcast targets

Sources: [lib/common/service/channelService.js:21-31]()

### Core Functions

The ChannelService provides these primary methods:

| Method | Description |
|--------|-------------|
| `createChannel(name)` | Creates and returns a new channel with the given name |
| `getChannel(name, create)` | Retrieves an existing channel or optionally creates it if not found |
| `destroyChannel(name)` | Removes a channel and its data |
| `pushMessageByUids(route, msg, uids, opts, cb)` | Sends a message to specific users across servers |
| `broadcast(stype, route, msg, opts, cb)` | Broadcasts a message to all users on servers of a given type |

Sources: [lib/common/service/channelService.js:45-196]()

### Message Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CS as "ChannelService"
    participant CR as "ChannelRemote"
    participant SS as "SessionService"
    participant Client

    App->>CS: pushMessageByUids(route, msg, uids, opts, cb)
    CS->>CS: Group UIDs by server ID
    
    loop For each server ID
        CS->>CR: RPC to push message
        CR->>SS: Get sessions by UID
        CR->>Client: Send message to sessions
        CR-->>CS: Return success/failures
    end
    
    CS-->>App: Return with failed UIDs
```

Sources: [lib/common/service/channelService.js:97-123](), [lib/common/service/channelService.js:373-449](), [lib/common/remote/frontend/channelRemote.js:25-51]()

## Channels

A Channel represents a group of users (identified by their UIDs) that can receive messages as a collective. Channels provide an efficient way to manage user groups and deliver messages to them.

### Channel Structure

```mermaid
classDiagram
    class Channel {
        +name: String
        +groups: Object
        +records: Object
        +state: Number
        +userAmount: Number
        +add(uid, sid): Boolean
        +leave(uid, sid): Boolean
        +getUserAmount(): Number
        +getMembers(): Array
        +getMember(uid): Object
        +destroy(): void
        +pushMessage(route, msg, opts, cb): void
    }
```

The `groups` object is a map from server IDs to arrays of user IDs, organizing users by the frontend server they're connected to. The `records` object maps user IDs to their member information (containing both UID and SID).

Sources: [lib/common/service/channelService.js:198-211](), [lib/common/service/channelService.js:212-331]()

### Channel States

Channels exist in one of two states:
- `ST_INITED` (0): The initial state, channel is operational
- `ST_DESTROYED` (1): Channel has been destroyed and operations will fail

Sources: [lib/common/service/channelService.js:6-11]()

### Channel Operations

#### Adding Users

To add a user to a channel:

```javascript
channel.add(uid, sid);
```

This associates a user (identified by `uid`) with a specific frontend server (identified by `sid`). The operation returns true if successful, false otherwise (e.g., if the channel is destroyed or sid is not specified).

Sources: [lib/common/service/channelService.js:220-232]()

#### Removing Users

To remove a user from a channel:

```javascript
channel.leave(uid, sid);
```

This operation returns true if the user was successfully removed, false otherwise.

Sources: [lib/common/service/channelService.js:240-256]()

#### Getting Channel Information

Channels provide methods to access their metadata:

```javascript
// Get the number of users in the channel
var count = channel.getUserAmount();

// Get all member user IDs (expensive operation)
var members = channel.getMembers();

// Get specific member info
var memberInfo = channel.getMember(uid);
```

Sources: [lib/common/service/channelService.js:258-294]()

#### Pushing Messages

To send a message to all members of a channel:

```javascript
channel.pushMessage(route, msg, opts, callback);
```

This distributes the message to all users in the channel, grouped by their server connections.

Sources: [lib/common/service/channelService.js:312-331]()

## Message Broadcasting

The ChannelService provides two primary methods for sending messages to users:

### Push to Specific Users

The `pushMessageByUids` method sends a message to a specific set of users:

```javascript
channelService.pushMessageByUids(route, msg, uids, opts, function(err, fails) {
    // Handle results
});
```

Where:
- `route`: The message route string
- `msg`: The message object to send
- `uids`: Array of user IDs with their server IDs, e.g., `[{uid: 'user1', sid: 'server1'}]`
- `opts`: Optional parameters like push options
- `callback`: Function called with error or list of failed UIDs

This groups users by server ID to minimize the number of RPC calls needed.

Sources: [lib/common/service/channelService.js:97-123]()

### Broadcasting to Server Types

The `broadcast` method sends a message to all users connected to a specific type of server:

```javascript
channelService.broadcast('connector', route, msg, opts, function(err) {
    // Handle result
});
```

Where:
- `stype`: Server type to broadcast to (e.g., 'connector')
- `route`: Message route string
- `msg`: Message object to send
- `opts`: Optional broadcast options, including:
  - `binded`: If true, sends only to users that have been bound to a session
  - `filterParam`: Parameters for the broadcast filter function

Sources: [lib/common/service/channelService.js:136-196]()

## Channel Remote Service

The `ChannelRemote` service handles the actual delivery of messages to clients connected to frontend servers. It's invoked via RPC by the ChannelService.

### Remote Interface

```mermaid
classDiagram
    class ChannelRemote {
        +pushMessage(route, msg, uids, opts, cb)
        +broadcast(route, msg, opts, cb)
    }
```

Sources: [lib/common/remote/frontend/channelRemote.js:12-65]()

### Push Message Implementation

The `pushMessage` method:
1. Retrieves the sessions associated with the given user IDs
2. Collects any UIDs that don't have valid sessions (failures)
3. Uses the connector component to send the message to the valid sessions
4. Returns the list of failed UIDs to the caller

Sources: [lib/common/remote/frontend/channelRemote.js:25-51]()

### Broadcast Implementation

The `broadcast` method simply delegates to the connector component to send the message to all connected clients, with the provided options.

Sources: [lib/common/remote/frontend/channelRemote.js:61-65]()

## Common Usage Patterns

### Creating and Using Channels

```javascript
// Get the channel service
var channelService = app.get('channelService');

// Create a channel
var channel = channelService.createChannel('roomName');

// Add a user when they join the room
channel.add(uid, sid);

// Push a message to all users in the channel
channel.pushMessage('chat.message', {
    content: 'Hello everyone!',
    from: 'username',
    timestamp: Date.now()
}, {}, function(err) {
    // Handle errors
});

// Remove a user when they leave
channel.leave(uid, sid);
```

### Direct Message to Multiple Users

```javascript
// Send a message to several specific users
var uids = [
    {uid: 'user1', sid: 'frontend-server-1'},
    {uid: 'user2', sid: 'frontend-server-1'},
    {uid: 'user3', sid: 'frontend-server-2'}
];

channelService.pushMessageByUids('chat.message', {
    content: 'Hello selected users!',
    from: 'system',
    timestamp: Date.now()
}, uids, {}, function(err, fails) {
    if (fails && fails.length > 0) {
        console.log('Failed to send to:', fails);
    }
});
```

### System-wide Broadcast

```javascript
// Broadcast to all users connected to connector servers
channelService.broadcast('connector', 'system.message', {
    content: 'Server maintenance in 5 minutes',
    type: 'alert'
}, {}, function(err) {
    // Handle errors
});
```

Sources: [test/service/channelService.js:9-190](), [test/service/channel.js:9-159]()

---

