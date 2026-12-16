<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · extra page Game Event Processing · fetched 2026-11-16 -->

# Game Event Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [field_decoder.go](field_decoder.go)
- [field_patch.go](field_patch.go)
- [game_event.go](game_event.go)
- [parser_test.go](parser_test.go)

</details>



This document covers the game event processing system in manta, which handles structured game events from Dota 2 replays. The system converts binary protobuf messages into typed GameEvent objects that can be processed by user-defined handlers. This includes event type registration, field decoding, and the callback mechanism for event handling.

For information about the broader callback system architecture, see [Callback System](#2.3.1). For details about field decoding implementation, see [Field Decoding](#2.3.3).

## System Architecture

The game event processing system operates as a structured message handling pipeline that converts binary protobuf data into strongly-typed game events. The system maintains event type schemas and provides type-safe field access methods.

```mermaid
graph TB
    subgraph "Event Type Registration"
        EventList["CMsgSource1LegacyGameEventList"]
        TypeRegistry["gameEventTypes map[string]*gameEventType"]
        NameRegistry["gameEventNames map[int32]string"]
    end
    
    subgraph "Event Processing"
        EventMsg["CMsgSource1LegacyGameEvent"]
        GameEventObj["GameEvent struct"]
        UserHandlers["GameEventHandler functions"]
    end
    
    subgraph "Field Access System"
        FieldDecoders["fieldDecoder functions"]
        TypedGetters["GetString(), GetInt32(), etc."]
        FieldPatches["fieldPatch system"]
    end
    
    EventList --> TypeRegistry
    EventList --> NameRegistry
    
    EventMsg --> GameEventObj
    TypeRegistry --> GameEventObj
    NameRegistry --> GameEventObj
    
    GameEventObj --> TypedGetters
    FieldDecoders --> TypedGetters
    FieldPatches --> FieldDecoders
    
    GameEventObj --> UserHandlers
```

**Game Event Processing Architecture**

Sources: [game_event.go:30-252](), [field_decoder.go:1-228]()

## Game Event Structure

The `GameEvent` struct represents a single game event instance and provides methods for type-safe field access. Each game event contains a reference to its type definition and the underlying protobuf message.

| Component | Type | Purpose |
|-----------|------|---------|
| `GameEvent.t` | `*gameEventType` | Type schema for the event |
| `GameEvent.m` | `*dota.CMsgSource1LegacyGameEvent` | Underlying protobuf message |

The `gameEventType` structure defines the schema for a specific event type:

| Field | Type | Purpose |
|-------|------|---------|
| `eventId` | `int32` | Unique identifier for the event type |
| `name` | `string` | Human-readable event name |
| `fields` | `map[string]*gameEventField` | Field definitions by name |

```mermaid
graph LR
    subgraph "GameEvent Instance"
        GE["GameEvent struct"]
        Type["gameEventType"]
        Message["CMsgSource1LegacyGameEvent"]
    end
    
    subgraph "Field Access Methods"
        GetString["GetString(name)"]
        GetFloat32["GetFloat32(name)"]
        GetInt32["GetInt32(name)"]
        GetBool["GetBool(name)"]
        GetUint64["GetUint64(name)"]
    end
    
    subgraph "Internal Processing"
        getEventKey["getEventKey(name)"]
        FieldLookup["gameEventField lookup"]
        TypeValidation["Type validation"]
    end
    
    GE --> Type
    GE --> Message
    
    GE --> GetString
    GE --> GetFloat32
    GE --> GetInt32
    GE --> GetBool
    GE --> GetUint64
    
    GetString --> getEventKey
    GetFloat32 --> getEventKey
    GetInt32 --> getEventKey
    GetBool --> getEventKey
    GetUint64 --> getEventKey
    
    getEventKey --> FieldLookup
    getEventKey --> TypeValidation
```

**GameEvent Field Access Pattern**

Sources: [game_event.go:31-171]()

## Event Type Registration

Event types are registered during parsing when the parser encounters a `CMsgSource1LegacyGameEventList` message. This message contains the schema definitions for all game event types used in the replay.

The registration process creates lookup tables for efficient event processing:

```mermaid
sequenceDiagram
    participant Parser as "Parser"
    participant Handler as "onCMsgSource1LegacyGameEventList"
    participant Registry as "Event Type Registry"
    
    Parser->>Handler: "CMsgSource1LegacyGameEventList message"
    
    loop "For each event descriptor"
        Handler->>Registry: "Create gameEventType"
        Handler->>Registry: "Map eventId -> name"
        Handler->>Registry: "Map name -> gameEventType"
        
        loop "For each field in descriptor"
            Handler->>Registry: "Create gameEventField"
        end
    end
    
    Handler->>Parser: "Registration complete"
```

**Event Type Registration Flow**

The registration handler processes event descriptors and builds the necessary lookup structures:

| Registry | Key Type | Value Type | Purpose |
|----------|----------|------------|---------|
| `gameEventNames` | `int32` | `string` | EventId to name mapping |
| `gameEventTypes` | `string` | `*gameEventType` | Name to type schema mapping |
| `gameEventHandlers` | `string` | `[]GameEventHandler` | Name to handler functions mapping |

Sources: [game_event.go:194-213]()

## Event Processing Flow

When the parser encounters a `CMsgSource1LegacyGameEvent` message, it processes the event through a structured pipeline that validates the event type and dispatches it to registered handlers.

```mermaid
graph TD
    subgraph "Event Processing Pipeline"
        EventMsg["CMsgSource1LegacyGameEvent"]
        NameLookup["Look up event name by ID"]
        HandlerCheck["Check for registered handlers"]
        TypeLookup["Look up gameEventType"]
        CreateEvent["Create GameEvent instance"]
        DispatchHandlers["Dispatch to all handlers"]
    end
    
    EventMsg --> NameLookup
    NameLookup --> HandlerCheck
    HandlerCheck --> TypeLookup
    TypeLookup --> CreateEvent
    CreateEvent --> DispatchHandlers
    
    HandlerCheck -->|"No handlers"| Return["Return early"]
    NameLookup -->|"Unknown ID"| Error1["Error: unknown event id"]
    TypeLookup -->|"Unknown type"| Error2["Error: unknown event type"]
```

**Event Processing Pipeline**

The processing logic implements several validation steps:

1. **Event ID Resolution**: Maps the numeric event ID to the event name using `gameEventNames`
2. **Handler Validation**: Checks if any handlers are registered for the event type
3. **Type Schema Lookup**: Retrieves the event type schema from `gameEventTypes`
4. **Event Creation**: Constructs a `GameEvent` instance with type and message references
5. **Handler Dispatch**: Calls all registered handlers for the event type

Sources: [game_event.go:217-245]()

## Field Decoding System

The field decoding system provides type-safe access to event field values. Each field type has a corresponding decoder function that handles the binary-to-typed-value conversion.

```mermaid
graph TB
    subgraph "Field Type Constants"
        StringType["gameEventTypeString = 1"]
        FloatType["gameEventTypeFloat = 2"] 
        LongType["gameEventTypeLong = 3"]
        ShortType["gameEventTypeShort = 4"]
        ByteType["gameEventTypeByte = 5"]
        BoolType["gameEventTypeBool = 6"]
        Uint64Type["gameEventTypeUint64 = 7"]
    end
    
    subgraph "Getter Methods"
        GetString["GetString(name)"]
        GetFloat32["GetFloat32(name)"]
        GetInt32["GetInt32(name)"]
        GetBool["GetBool(name)"]
        GetUint64["GetUint64(name)"]
    end
    
    subgraph "Field Access"
        getEventKey["getEventKey(name)"]
        TypeCheck["Type validation"]
        ValueExtraction["Extract typed value"]
    end
    
    GetString --> getEventKey
    GetFloat32 --> getEventKey
    GetInt32 --> getEventKey
    GetBool --> getEventKey
    GetUint64 --> getEventKey
    
    getEventKey --> TypeCheck
    TypeCheck --> ValueExtraction
    
    StringType -.-> GetString
    FloatType -.-> GetFloat32
    LongType -.-> GetInt32
    ShortType -.-> GetInt32
    ByteType -.-> GetInt32
    BoolType -.-> GetBool
    Uint64Type -.-> GetUint64
```

**Field Type System and Access Methods**

The `GetInt32` method demonstrates the flexible integer handling approach, accepting multiple source types:

| Source Type | Conversion Method |
|-------------|-------------------|
| `gameEventTypeLong` | `key.GetValLong()` |
| `gameEventTypeShort` | `key.GetValShort()` |
| `gameEventTypeByte` | `key.GetValByte()` |

Sources: [game_event.go:10-28](), [game_event.go:75-171]()

## Parser Integration

The game event system integrates with the main parser through callback registration and automatic handler setup. The parser manages event type registration and event processing internally.

```mermaid
graph LR
    subgraph "Parser Registration"
        Parser["Parser struct"]
        OnGameEvent["OnGameEvent(name, handler)"]
        HandlerRegistry["gameEventHandlers map"]
    end
    
    subgraph "Internal Handlers"
        ListHandler["onCMsgSource1LegacyGameEventList"]
        EventHandler["onCMsgSource1LegacyGameEvent"]
    end
    
    subgraph "User Interface"
        UserCode["User Application"]
        EventCallback["GameEventHandler function"]
        GameEventObj["GameEvent instance"]
    end
    
    UserCode --> OnGameEvent
    OnGameEvent --> HandlerRegistry
    EventCallback --> GameEventObj
    
    Parser --> ListHandler
    Parser --> EventHandler
    
    ListHandler --> HandlerRegistry
    EventHandler --> EventCallback
```

**Parser Integration Pattern**

The parser provides a simple registration interface while handling the complex internal message processing:

```go
// User registration
parser.OnGameEvent("dota_combatlog", func(e *GameEvent) error {
    // Process combat log event
    return nil
})
```

The parser automatically registers internal handlers for:
- `CMsgSource1LegacyGameEventList` → `onCMsgSource1LegacyGameEventList`
- `CMsgSource1LegacyGameEvent` → `onCMsgSource1LegacyGameEvent`

Sources: [game_event.go:249-251](), [game_event.go:174]()

---

