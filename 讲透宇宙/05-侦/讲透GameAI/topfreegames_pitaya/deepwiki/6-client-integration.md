<!-- source: DeepWiki mcp.deepwiki.com · repo topfreegames/pitaya · page 6 Client Integration · fetched 2026-11-12 -->

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- e2e/e2e_test.go
- examples/testing/main.go
- pkg/conn/message/message_encoder.go
- xk6-pitaya/Dockerfile
- xk6-pitaya/README.md
- xk6-pitaya/go.mod
- xk6-pitaya/go.sum

</details>



This document covers how client applications integrate with Pitaya servers, including connection establishment, message protocols, session management, and available client libraries. For information about server-side component implementation, see [Component System](#3). For details on cluster communication between services, see [Cluster Mode](#4).

## Connection Establishment

Clients connect to Pitaya frontend servers using TCP or WebSocket connections. The connection process involves establishing a network connection to a frontend server and optionally performing a handshake with authentication data.

```mermaid
sequenceDiagram
    participant "Client" as client
    participant "Frontend Server" as frontend
    participant "Backend Service" as backend

    client->>frontend: "TCP/WebSocket Connect"
    frontend-->>client: "Connection Established"
    client->>frontend: "Optional Handshake Data"
    frontend-->>client: "Handshake Response"
    client->>frontend: "Request/Notify Messages"
    frontend->>backend: "Forward to Handler"
    backend-->>frontend: "Response"
    frontend-->>client: "Response/Push Messages"
```

**Client Connection Flow**

The test suite demonstrates connection establishment using the built-in client:

```go
c := client.New(logrus.InfoLevel)
err := c.ConnectTo(fmt.Sprintf("localhost:%d", port))
```

Sources: [e2e/e2e_test.go:74-77]()

## Message Types and Communication Patterns

Pitaya supports four message types for client-server communication, each serving different purposes in the request-response and push notification patterns.

```mermaid
graph LR
    Client["`**Client**`"]
    
    subgraph "Message Types"
        Request["`**Request**
        route + data
        expects response`"]
        Notify["`**Notify**
        route + data
        fire-and-forget`"]
        Response["`**Response**
        message id + data
        handler result`"]
        Push["`**Push**
        route + data
        server-initiated`"]
    end
    
    subgraph "Frontend Server"
        Handler["`**Handler**
        connector.testsvc.testrequest`"]
    end
    
    Client -->|"SendRequest()"| Request
    Client -->|"SendNotify()"| Notify
    Response -->|"IncomingMsgChan"| Client
    Push -->|"IncomingMsgChan"| Client
    
    Request --> Handler
    Notify --> Handler
    Handler --> Response
    Handler --> Push
```

**Message Types and Usage Patterns**

### Request Messages

Request messages expect a response from the server. Each request has a unique message ID for correlation:

```go
_, err = c.SendRequest("connector.testsvc.testrequest", []byte(`{"msg":"good"}`))
msg := helpers.ShouldEventuallyReceive(t, c.IncomingMsgChan).(*message.Message)
```

### Notify Messages

Notify messages are fire-and-forget with no expected response:

```go
c.SendNotify("connector.testsvc.testsendgroupmsg", []byte("testing group"))
```

### Push Messages

Push messages are server-initiated notifications sent to clients, often used for broadcasting:

```go
msg1 = helpers.ShouldEventuallyReceive(t, c1.IncomingMsgChan).(*message.Message)
assert.Equal(t, message.Push, msg1.Type)
```

Sources: [e2e/e2e_test.go:80-89](), [e2e/e2e_test.go:128-137](), [pkg/conn/message/message_encoder.go:51-63]()

## Session Management and User Binding

Sessions represent client connections and can be bound to user IDs for identification and cross-server communication. The session lifecycle includes binding, group membership, and kick functionality.

```mermaid
stateDiagram-v2
    [*] --> Connected: "client.ConnectTo()"
    Connected --> Bound: "session.Bind(uid)"
    Bound --> GroupMember: "GroupAddMember()"
    GroupMember --> Kicked: "session.Kick()"
    Connected --> Kicked: "session.Kick()"
    Kicked --> [*]
    
    note right of Bound: "Session has user ID\nCan receive targeted pushes"
    note right of GroupMember: "Can receive group broadcasts"
```

**Session Lifecycle States**

### Session Binding

Clients can bind their session to a user ID for identification:

```go
_, err = c1.SendRequest("connector.testsvc.testbindid", []byte(uid1))
```

The server-side handler performs the binding:

```go
func (t *TestSvc) TestBindID(ctx context.Context, byteUID []byte) ([]byte, error) {
    s := t.app.GetSessionFromCtx(ctx)
    err := s.Bind(ctx, string(byteUID))
    return []byte("ack"), nil
}
```

### Session Kicking

Sessions can be kicked by the server, either by user ID or directly:

```go
func (t *TestSvc) TestRequestKickUser(ctx context.Context, userID []byte) (*test.TestResponse, error) {
    s := t.sessionPool.GetSessionByUID(string(userID))
    err := s.Kick(ctx)
    return &test.TestResponse{Code: 200, Msg: "ok"}, nil
}
```

Sources: [e2e/e2e_test.go:188-195](), [examples/testing/main.go:198-210](), [examples/testing/main.go:110-124]()

## Route-Based Message Routing

Messages are routed to handlers using dot-notation routes that specify the server type, service name, and handler method. Routes can be compressed using a dictionary for efficiency.

| Route Component | Example | Description |
|-----------------|---------|-------------|
| Server Type | `connector` | Frontend or backend server type |
| Service Name | `testsvc` | Component service name |
| Handler Method | `testrequest` | Handler function name |

### Route Examples

```go
// Frontend handler routes
"connector.testsvc.testrequest"
"connector.testsvc.testbind"

// Backend handler routes  
"game.testsvc.testrequest"
"game.testsvc.testsendrpc"

// Remote RPC routes
"game.testremotesvc.rpctestrawptrreturnsptr"
```

### Route Compression

Routes can be compressed using a dictionary mapping:

```go
// From message encoder
routesCodesMutex.RLock()
code, compressed := routes[message.Route]
routesCodesMutex.RUnlock()
if compressed {
    flag |= msgRouteCompressMask
}
```

Sources: [e2e/e2e_test.go:61-68](), [e2e/e2e_test.go:381-386](), [pkg/conn/message/message_encoder.go:72-77]()

## Available Client Libraries

### Go Client Library

The official Go client library is used for testing and provides a complete implementation:

```go
import "github.com/topfreegames/pitaya/v3/pkg/client"

c := client.New(logrus.InfoLevel)
err := c.ConnectTo("localhost:3250")
```

### k6 Load Testing Extension

The `xk6-pitaya` extension provides k6 integration for load testing:

```javascript
import pitaya from 'k6/x/pitaya';

const opts = {
  handshakeData: {
    sys: { clientVersion: "1.0.1" },
    user: { deviceType: "ios" }
  },
  requestTimeoutMs: 1000,
  serializer: "json"
}

const pitayaClient = new pitaya.Client(opts)
pitayaClient.connect("localhost:3250")
var res = await pitayaClient.request("room.room.entry")
```

Sources: [e2e/e2e_test.go:34](), [xk6-pitaya/README.md:22-78]()

## Message Format and Serialization

Pitaya uses a binary message format with support for multiple serialization formats. Messages include headers for type identification, routing, and optional compression.

```mermaid
graph TB
    subgraph "Message Structure"
        Flag["`**Flag Byte**
        bits 1-3: message type
        bit 4: route compression
        bit 5: error flag  
        bit 6: gzip compression`"]
        
        ID["`**Message ID**
        (Request/Response only)
        varint encoding`"]
        
        Route["`**Route**
        string or compressed code`"]
        
        Data["`**Message Data**
        JSON or Protobuf payload`"]
    end
    
    Flag --> ID
    ID --> Route  
    Route --> Data
```

**Binary Message Format**

### Message Header Structure

The message format varies by type according to the protocol specification:

| Type | Flag | Header Fields |
|------|------|---------------|
| Request | `000` | `<message id><route>` |
| Notify | `001` | `<route>` |
| Response | `010` | `<message id>` |
| Push | `011` | `<route>` |

### Serialization Support

Pitaya supports multiple serialization formats:

```go
// JSON serialization (default)
builder.Serializer = json.NewSerializer()

// Protocol Buffers serialization  
builder.Serializer = protobuf.NewSerializer()
```

### Data Compression

Optional gzip compression for message payloads:

```go
if me.DataCompression {
    d, err := compression.DeflateData(message.Data)
    if len(d) < len(message.Data) {
        message.Data = d
        buf[0] |= gzipMask
    }
}
```

Sources: [pkg/conn/message/message_encoder.go:51-63](), [examples/testing/main.go:312-318](), [pkg/conn/message/message_encoder.go:110-120]()

## Group Broadcasting and Push Notifications

Clients can join groups to receive broadcast messages. Groups enable efficient one-to-many communication for features like chat rooms or game lobbies.

```mermaid
sequenceDiagram
    participant "Client 1" as c1
    participant "Client 2" as c2  
    participant "Frontend Server" as fe
    participant "Group Service" as group

    c1->>fe: "testbind (join group g1)"
    fe->>group: "GroupAddMember(g1, uid1)"
    c2->>fe: "testbind (join group g1)" 
    fe->>group: "GroupAddMember(g1, uid2)"
    
    c1->>fe: "testsendgroupmsg"
    fe->>group: "GroupBroadcast(g1, message)"
    group-->>c1: "Push: route.test"
    group-->>c2: "Push: route.test"
```

**Group Broadcasting Flow**

### Group Membership

Clients join groups through session binding:

```go
func (t *TestSvc) TestBind(ctx context.Context) ([]byte, error) {
    uid := uuid.New().String()
    s := t.app.GetSessionFromCtx(ctx)
    err := s.Bind(ctx, uid)
    err = t.app.GroupAddMember(ctx, "g1", s.UID())
    return []byte("ack"), nil
}
```

### Broadcasting Messages

Server handlers can broadcast to all group members:

```go
func (t *TestSvc) TestSendGroupMsg(ctx context.Context, msg []byte) {
    t.app.GroupBroadcast(ctx, "connector", "g1", "route.test", msg)
}
```

### Push to Specific Users

Messages can be sent to specific users across the cluster:

```go
func (t *TestSvc) TestSendToUsers(ctx context.Context, msg *TestSendToUsers) {
    t.app.SendPushToUsers("route.sendtousers", []byte(msg.Msg), msg.UIDs, "connector")
}
```

Sources: [examples/testing/main.go:183-196](), [examples/testing/main.go:212-215](), [examples/testing/main.go:222-225]()

---

