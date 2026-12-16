<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 5 State Synchronization · fetched 2026-11-12 -->

# State Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/publish_and_release.yml
- packages/core/CHANGELOG.md
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/serializer/SchemaSerializer.ts
- packages/core/src/utils/Utils.ts
- packages/playground/CHANGELOG.md
- packages/transport/uwebsockets-transport/CHANGELOG.md

</details>



## Purpose and Scope

State synchronization is the core mechanism by which Colyseus automatically replicates server-side game state to connected clients. The server maintains an authoritative state object in each `Room` instance, tracks changes to that state, and periodically broadcasts delta-compressed patches to clients. This document covers the synchronization architecture, the `Serializer` interface, state lifecycle, delta compression, and the message protocol.

For details about the `SchemaSerializer` implementation and `@colyseus/schema` integration, see [SchemaSerializer](#5.1). For client-specific state filtering using `@view()` decorators, see [State Filtering and Views](#5.2). For alternative serialization strategies, see [Alternative Serializers](#5.3).

---

## State Synchronization Architecture

The state synchronization system consists of four primary components: the `Room` instance maintains the authoritative state, a `Serializer` encodes state changes into binary patches, the patch broadcasting mechanism sends updates to clients at a configurable rate, and clients decode patches to maintain synchronized local state replicas.

```mermaid
graph TB
    subgraph "Server Room Instance"
        RoomState["Room.state<br/>(Schema instance)"]
        Serializer["Serializer<br/>(SchemaSerializer)"]
        PatchRate["patchRate property<br/>(default: 50ms)"]
        BroadcastPatch["broadcastPatch()<br/>method"]
    end
    
    subgraph "Encoding Pipeline"
        ChangeTracking["Change Tracking<br/>(Schema mutations)"]
        DeltaEncoding["Delta Encoding<br/>(binary patches)"]
        Protocol["Protocol Wrapping<br/>(ROOM_STATE_PATCH)"]
    end
    
    subgraph "Client Communication"
        Client1["Client 1"]
        Client2["Client 2"]
        ClientN["Client N"]
    end
    
    subgraph "Client-Side"
        Decoder["Patch Decoder"]
        LocalState["Local State Replica"]
        StateCallbacks["onStateChange callbacks"]
    end
    
    RoomState -->|mutations| ChangeTracking
    ChangeTracking -->|tracked changes| Serializer
    Serializer -->|encode()| DeltaEncoding
    DeltaEncoding -->|wrap| Protocol
    
    PatchRate -->|triggers| BroadcastPatch
    BroadcastPatch -->|calls| Serializer
    
    Protocol -->|raw()| Client1
    Protocol -->|raw()| Client2
    Protocol -->|raw()| ClientN
    
    Client1 -->|binary patch| Decoder
    Decoder -->|apply| LocalState
    LocalState -->|trigger| StateCallbacks
```

**Sources:** [packages/core/src/Room.ts:922-941](), [packages/core/src/serializer/SchemaSerializer.ts:61-183](), [packages/core/src/serializer/Serializer.ts]()

---

## The Serializer Interface

All state serializers in Colyseus implement the `Serializer<T>` interface, which defines the contract for encoding and decoding state. The interface requires four methods: `reset()` for initialization, `getFullState()` for complete state encoding, `applyPatches()` for delta patch generation, and an optional `handshake()` for client initialization.

```mermaid
classDiagram
    class Serializer~T~ {
        <<interface>>
        +string id
        +reset(data: any) void
        +getFullState(client?: Client) Buffer
        +applyPatches(clients: Client[], state: T) boolean
        +handshake?() Buffer
    }
    
    class SchemaSerializer~T~ {
        +string id = "schema"
        -Encoder encoder
        -boolean hasFilters
        -Buffer handshakeCache
        -boolean needFullEncode
        -Buffer fullEncodeBuffer
        -Buffer fullEncodeCache
        -Map encodedViews
        +reset(newState: Schema) void
        +getFullState(client?: Client) Buffer
        +applyPatches(clients: Client[]) boolean
        +handshake() Buffer
    }
    
    class NoneSerializer {
        +string id = "none"
        +reset(data: any) void
        +getFullState(client?: Client) Buffer
        +applyPatches(clients: Client[]) boolean
    }
    
    class FossilDeltaSerializer {
        +string id = "fossil-delta"
        +reset(data: any) void
        +getFullState(client?: Client) Buffer
        +applyPatches(clients: Client[]) boolean
    }
    
    Serializer <|.. SchemaSerializer
    Serializer <|.. NoneSerializer
    Serializer <|.. FossilDeltaSerializer
```

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `reset(data)` | Initialize or replace the state being tracked | `void` |
| `getFullState(client?)` | Encode complete state for initial synchronization | `Buffer` |
| `applyPatches(clients, state)` | Generate and send delta patches to clients | `boolean` |
| `handshake()` | Provide schema metadata for client deserialization | `Buffer` |

**Sources:** [packages/core/src/serializer/Serializer.ts](), [packages/core/src/serializer/SchemaSerializer.ts:11-199]()

---

## State Initialization and Assignment

The `Room.state` property is automatically configured with getter/setter behavior during room initialization via `Room.__init()`. When a state object is assigned, the room detects whether it uses `@colyseus/schema` by checking for `Symbol.metadata` or `$changes` symbols, then automatically instantiates the appropriate `SchemaSerializer`.

```mermaid
sequenceDiagram
    participant MM as MatchMaker
    participant Room as Room Instance
    participant State as Schema State
    participant Serializer as SchemaSerializer
    
    Note over MM: handleCreateRoom()
    MM->>Room: new RoomClass()
    MM->>Room: __init()
    
    Note over Room: Initialize state property<br/>with getter/setter
    
    alt State assigned in onCreate
        Room->>Room: onCreate(options)
        Room->>State: this.state = new MyState()
        Note over Room: Setter detects Schema
        Room->>Serializer: new SchemaSerializer()
        Room->>Serializer: setSerializer(serializer)
        Room->>Serializer: reset(newState)
        Serializer->>Serializer: new Encoder(state)
        Serializer->>Serializer: Cache hasFilters flag
    end
    
    Note over Room: Start patch interval<br/>based on patchRate
```

The state assignment logic (inside `__init()`) checks for `@colyseus/schema` compatibility and throws errors for unsupported versions. The default serializer before any state is assigned is `noneSerializer` (a `NoneSerializer` instance).

| Detection | Action |
|-----------|--------|
| `newState?.constructor[Symbol.metadata]` or `newState[$changes]` | Auto-instantiate `SchemaSerializer` |
| `'_definition' in newState` | Throw error (schema v2 not supported) |
| `$changes === undefined` | Throw error (multiple schema versions detected) |

**Sources:** [packages/core/src/Room.ts:276](), [packages/core/src/Room.ts:309-406](), [packages/core/src/Room.ts:319-329](), [packages/core/src/serializer/SchemaSerializer.ts:28-38]()

---

## Change Tracking and Delta Encoding

State changes are tracked automatically by `@colyseus/schema` through property setters and collection mutations. The `SchemaSerializer` uses an `Encoder` instance that maintains a change buffer. When `applyPatches()` is called, the encoder generates a binary delta containing only modified fields, array/map additions/removals, and reference updates.

```mermaid
graph LR
    subgraph "Schema State Mutations"
        PropSet["Property Assignment<br/>state.x = 10"]
        ArrayOp["Array Operation<br/>state.items.push()"]
        MapOp["Map Operation<br/>state.players.set()"]
    end
    
    subgraph "Change Tracking"
        ChangeBuffer["Encoder.changes<br/>(internal buffer)"]
    end
    
    subgraph "Patch Generation"
        HasChanges{"encoder.hasChanges?"}
        EncodeChanges["encoder.encode(it)"]
        WrapProtocol["Wrap with<br/>ROOM_STATE_PATCH"]
        SendClients["client.raw(patch)"]
    end
    
    PropSet -->|tracked| ChangeBuffer
    ArrayOp -->|tracked| ChangeBuffer
    MapOp -->|tracked| ChangeBuffer
    
    ChangeBuffer --> HasChanges
    HasChanges -->|Yes| EncodeChanges
    HasChanges -->|No| DiscardChanges["encoder.discardChanges()"]
    
    EncodeChanges --> WrapProtocol
    WrapProtocol --> SendClients
    SendClients --> DiscardChanges
```

The encoding process produces a compact binary representation:

| Change Type | Encoding Strategy |
|-------------|-------------------|
| Primitive field | Field index + new value |
| Reference field | Field index + reference ID |
| Array addition | Item index + encoded item |
| Array removal | Item index + deletion marker |
| Map addition | Key hash + encoded value |
| Map removal | Key hash + deletion marker |

**Sources:** [packages/core/src/serializer/SchemaSerializer.ts:61-183](), [packages/core/src/Room.ts:922-941]()

---

## Broadcasting Patches via patchRate

The `patchRate` property controls the frequency of state patch broadcasts, defaulting to 50ms (20fps). The rate is implemented via `setInterval` and can be modified at runtime or set to `null` to disable automatic broadcasting. Manual broadcasts can be triggered via `broadcastPatch()`.

```mermaid
sequenceDiagram
    participant Clock as Room.clock
    participant Room as Room Instance
    participant Serializer as SchemaSerializer
    participant Clients as Client Array
    
    Note over Room: patchRate = 50ms<br/>(default: DEFAULT_PATCH_RATE)
    
    loop Every patchRate interval
        Room->>Room: broadcastPatch()
        
        opt onBeforePatch defined
            Room->>Room: onBeforePatch(state)
        end
        
        opt No simulation interval
            Room->>Clock: clock.tick()
        end
        
        Room->>Serializer: applyPatches(clients, state)
        
        alt Has changes
            Serializer->>Serializer: encoder.encode(it)
            Serializer->>Serializer: Wrap with ROOM_STATE_PATCH
            loop For each client
                Serializer->>Clients: client.raw(patchBuffer)
            end
            Serializer->>Serializer: encoder.discardChanges()
        else No changes
            Serializer->>Serializer: Skip encoding
        end
        
        Room->>Room: _dequeueAfterPatchMessages()
    end
```

| `patchRate` Value | Behavior |
|-------------------|----------|
| `50` (default) | Broadcast patches every 50ms (20fps) |
| `16.67` | Broadcast at 60fps |
| `null` or `0` | Disable automatic broadcasting |
| Custom number | Broadcast at specified interval in milliseconds |

**Sources:** [packages/core/src/Room.ts:37](), [packages/core/src/Room.ts:354-371](), [packages/core/src/Room.ts:922-941]()

---

## Full State Transmission

The full state is encoded and sent to clients in two scenarios: on initial connection (after successful `onJoin`) and when explicitly requested. The `SchemaSerializer` caches the full state encoding to avoid redundant work when serving multiple clients, re-encoding only when mutations occur.

```mermaid
sequenceDiagram
    participant Client as New Client
    participant Room as Room Instance
    participant Serializer as SchemaSerializer
    participant Protocol as Protocol.JOIN_ROOM
    
    Note over Client: WebSocket connected
    
    Client->>Room: _onJoin(client, authContext)
    Room->>Room: onAuth(client, options)
    Room->>Room: onJoin(client, options)
    
    Note over Room: Client successfully joined
    
    Room->>Serializer: getFullState(client)
    
    alt Full state cache valid
        Serializer->>Serializer: Return fullEncodeCache
    else Cache invalid or has changes
        Serializer->>Serializer: encoder.encodeAll(it, buffer)
        Serializer->>Serializer: Cache result
    end
    
    opt Client has view filter
        Serializer->>Serializer: encoder.encodeAllView(view, offset, it)
    end
    
    Serializer-->>Room: Full state buffer
    
    Room->>Protocol: getMessageBytes[JOIN_ROOM]
    Protocol->>Client: ROOM_STATE + full state
    
    Note over Client: State initialized<br/>onStateChange triggered
```

The full state encoding is optimized through caching:

| Cache Strategy | Condition |
|----------------|-----------|
| Use cached encoding | No changes since last full encode and `needFullEncode === false` |
| Re-encode state | Changes detected or `needFullEncode === true` |
| Per-view encoding | Client has state filter, encode filtered view |
| Shared view encoding | No filters, all clients receive same buffer |

**Sources:** [packages/core/src/Room.ts:1088](), [packages/core/src/serializer/SchemaSerializer.ts:40-58]()

---

## Protocol Message Types

State synchronization uses two primary protocol message types defined in `Protocol`: `ROOM_STATE` (0x01) for full state transmission and `ROOM_STATE_PATCH` (0x02) for delta patches. These message type bytes are prepended to the binary payload before transmission.

```mermaid
graph TB
    subgraph "Server Encoding"
        State["Room.state"]
        Encode["Serializer.encode()"]
        Buffer["Binary Buffer"]
    end
    
    subgraph "Protocol Wrapping"
        FullState["ROOM_STATE = 0x01<br/>(Protocol.ROOM_STATE)"]
        Patch["ROOM_STATE_PATCH = 0x02<br/>(Protocol.ROOM_STATE_PATCH)"]
    end
    
    subgraph "Message Structure"
        FullMsg["[0x01][full state bytes]"]
        PatchMsg["[0x02][delta patch bytes]"]
    end
    
    subgraph "Client Decoding"
        Receive["WebSocket.onmessage"]
        ParseType["Read byte[0]"]
        DecodeFull["Decode full state"]
        DecodePatch["Apply delta patch"]
    end
    
    State -->|encodeAll| Encode
    State -->|encode| Encode
    Encode --> Buffer
    
    Buffer -->|Initial join| FullState
    Buffer -->|Periodic update| Patch
    
    FullState --> FullMsg
    Patch --> PatchMsg
    
    FullMsg --> Receive
    PatchMsg --> Receive
    
    Receive --> ParseType
    ParseType -->|0x01| DecodeFull
    ParseType -->|0x02| DecodePatch
```

| Protocol Constant | Usage | Set In |
|-------------------|-------|--------|
| `Protocol.ROOM_STATE` | Full state on join — prepended to `fullEncodeBuffer` | [packages/core/src/serializer/SchemaSerializer.ts:33-34]() |
| `Protocol.ROOM_STATE_PATCH` | Delta patches — prepended to `sharedBuffer` | [packages/core/src/serializer/SchemaSerializer.ts:92](), [packages/core/src/serializer/SchemaSerializer.ts:116]() |
| `Protocol.JOIN_ROOM` | Join acknowledgement — includes reconnection token and serializer ID | [packages/core/src/Room.ts:1088]() |

**Sources:** [packages/core/src/serializer/SchemaSerializer.ts:32-34](), [packages/core/src/serializer/SchemaSerializer.ts:92](), [packages/core/src/serializer/SchemaSerializer.ts:116]()

---

## State Views and Filtering

When the state uses `@view()` decorators from `@colyseus/schema`, the `SchemaSerializer` detects this via the `hasFilters` flag and enters a per-client encoding mode. Each client with a unique `StateView` receives a separately encoded patch containing only the data visible to that view. Multiple clients sharing the same view receive identical encoded buffers through view caching.

```mermaid
graph TB
    subgraph "State Definition"
        StateClass["State extends Schema"]
        ViewDecorators["@view() decorated fields"]
    end
    
    subgraph "Serializer Detection"
        Encoder["new Encoder(state)"]
        HasFilters["encoder.context.hasFilters"]
    end
    
    subgraph "Patch Encoding"
        CheckFilters{"hasFilters?"}
        SharedEncode["Single encode for all clients"]
        PerViewEncode["Encode for each unique view"]
        ViewCache["Map<StateView, Buffer>"]
    end
    
    subgraph "Client Distribution"
        Client1["Client 1<br/>(view A)"]
        Client2["Client 2<br/>(view A)"]
        Client3["Client 3<br/>(view B)"]
    end
    
    StateClass --> ViewDecorators
    ViewDecorators --> Encoder
    Encoder --> HasFilters
    
    HasFilters --> CheckFilters
    CheckFilters -->|false| SharedEncode
    CheckFilters -->|true| PerViewEncode
    
    PerViewEncode -->|Cache by view| ViewCache
    
    ViewCache -->|Reuse| Client1
    ViewCache -->|Reuse| Client2
    ViewCache -->|Unique encode| Client3
    
    SharedEncode -->|Same buffer| Client1
    SharedEncode -->|Same buffer| Client2
    SharedEncode -->|Same buffer| Client3
```

The view-based encoding workflow:

| Step | Without Filters | With Filters |
|------|----------------|--------------|
| Detect filters | `hasFilters = false` | `hasFilters = true` |
| Encode changes | `encoder.encode(it)` once | `encoder.encodeView(view, offset, it)` per unique view |
| Cache strategy | Single `encodedChanges` buffer | `Map<StateView, Buffer>` |
| Client receives | Shared buffer for all | View-specific buffer |

**Sources:** [packages/core/src/serializer/SchemaSerializer.ts:14-15](), [packages/core/src/serializer/SchemaSerializer.ts:28-38](), [packages/core/src/serializer/SchemaSerializer.ts:135-167]()

---

## Performance Considerations

State synchronization performance is determined by several factors: the `patchRate` controls bandwidth usage (lower rates reduce network load), the size and complexity of state mutations affect encoding time, view filtering increases CPU cost but reduces per-client bandwidth, and full state caching minimizes redundant encoding work.

| Optimization | Technique | Trade-off |
|--------------|-----------|-----------|
| Patch rate adjustment | Lower `patchRate` (e.g., 100ms vs 50ms) | Reduces bandwidth, increases perceived latency |
| State partitioning | Split large states into smaller schemas | More granular change tracking, architectural complexity |
| View filtering | Use `@view()` for per-client data | Reduces bandwidth, increases encoding CPU cost |
| Full state caching | Automatic in `SchemaSerializer` | Saves CPU, requires memory for cache |
| Manual broadcasting | Set `patchRate = null`, call `broadcastPatch()` manually | Full control, requires careful implementation |

The `broadcastPatch()` method returns a boolean indicating whether changes were sent, allowing for conditional logic based on state activity.

**Sources:** [packages/core/src/Room.ts:99-105](), [packages/core/src/Room.ts:260-274](), [packages/core/src/serializer/SchemaSerializer.ts:18-19](), [packages/core/src/serializer/SchemaSerializer.ts:41-50](), [packages/core/src/serializer/SchemaSerializer.ts:65-183]()

---

