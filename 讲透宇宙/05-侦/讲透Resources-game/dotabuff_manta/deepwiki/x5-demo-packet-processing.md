<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · extra page Demo Packet Processing · fetched 2026-11-16 -->

# Demo Packet Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_packet.go](demo_packet.go)

</details>



This document covers the demo packet processing system in manta, which handles the extraction and prioritization of messages from `CDemoPacket` and `CDemoFullPacket` structures within Dota 2 replay files. This system is responsible for unpacking nested message data and ensuring messages are processed in the correct order to maintain data dependencies.

For information about the overall data processing pipeline, see [Data Processing Pipeline](#2.2). For details about the binary reader used to extract packet data, see [Binary Reader System](#2.2.1). For string table processing that occurs during packet handling, see [String Table Management](#2.2.3).

## Overview

Demo packets are the primary containers for game data in Dota 2 replay files. Each `CDemoPacket` contains multiple inner messages packed sequentially, while `CDemoFullPacket` structures contain both string table data and packet data that must be processed in a specific order.

The demo packet processing system performs three main functions:

1. **Message Extraction**: Unpacks multiple inner messages from packet buffers
2. **Priority-Based Sorting**: Orders messages to ensure data dependencies are satisfied
3. **Sequential Dispatch**: Sends processed messages to the callback system in the correct order

## Message Priority System

The packet processor implements a priority-based system to ensure messages are processed in dependency order. Messages with lower priority values are processed first.

### Priority Levels

| Priority | Message Types | Purpose |
|----------|---------------|---------|
| -10 | Context Providers | `net_Tick`, `svc_CreateStringTable`, `svc_UpdateStringTable`, `net_SpawnGroup_Load` |
| 0 | Default Messages | Most message types use default priority |
| 5 | Delta Updates | `svc_PacketEntities` - requires context but also provides it |
| 10 | Context Consumers | `GE_Source1LegacyGameEvent` - requires maximum context |

**Message Priority Assignment Flow**

```mermaid
flowchart TD
    Start["Message Type"] --> CheckContext{"Is Context Provider?"}
    CheckContext -->|Yes| HighPrio["-10 Priority<br/>Process First"]
    CheckContext -->|No| CheckDelta{"Is Delta Update?"}
    CheckDelta -->|Yes| MedPrio["5 Priority<br/>Process Middle"]
    CheckDelta -->|No| CheckConsumer{"Is Context Consumer?"}
    CheckConsumer -->|Yes| LowPrio["10 Priority<br/>Process Last"]
    CheckConsumer -->|No| DefaultPrio["0 Priority<br/>Default Order"]
    
    HighPrio --> Process["Dispatch to Callbacks"]
    MedPrio --> Process
    LowPrio --> Process
    DefaultPrio --> Process
```

Sources: [demo_packet.go:16-42]()

## CDemoPacket Processing

The `CDemoPacket` processing flow extracts multiple inner messages from a single packet buffer and processes them in priority order.

### Processing Flow

**CDemoPacket Message Processing Pipeline**

```mermaid
sequenceDiagram
    participant Parser as "Parser.onCDemoPacket"
    participant Reader as "newReader"
    participant Messages as "pendingMessages"
    participant Callbacks as "Callbacks.callByPacketType"
    
    Parser->>Reader: "newReader(m.GetData())"
    
    loop "while r.remBytes() > 0"
        Reader->>Reader: "readUBitVar() // type"
        Reader->>Reader: "readVarUint32() // size"
        Reader->>Reader: "readBytes(size) // data"
        Reader->>Messages: "append pendingMessage"
    end
    
    Parser->>Messages: "sort.Sort(ms)"
    
    loop "for each message"
        Messages->>Callbacks: "callByPacketType(type, buffer)"
        Callbacks-->>Parser: "error or nil"
    end
```

### Message Structure

Each inner message within a `CDemoPacket` follows the format:

| Field | Type | Description |
|-------|------|-------------|
| Type | Variable-length uint | Message type identifier |
| Size | Variable-length uint32 | Size of message data in bytes |
| Data | byte[] | Message payload |

The `pendingMessage` struct stores this extracted data along with the current tick for sorting:

```go
type pendingMessage struct {
    tick uint32  // Current parser tick
    t    int32   // Message type
    buf  []byte  // Message data buffer
}
```

Sources: [demo_packet.go:9-14](), [demo_packet.go:62-89]()

## CDemoFullPacket Processing

`CDemoFullPacket` structures contain both string table data and packet data that must be processed in a specific sequence according to Valve's documentation.

**CDemoFullPacket Processing Order**

```mermaid
flowchart TD
    Start["CDemoFullPacket"] --> CheckStringTable{"StringTable != nil?"}
    CheckStringTable -->|Yes| ProcessStringTable["onCDemoStringTables<br/>(m.GetStringTable())"]
    CheckStringTable -->|No| CheckPacket{"Packet != nil?"}
    ProcessStringTable --> CheckPacket
    CheckPacket -->|Yes| ProcessPacket["onCDemoPacket<br/>(m.GetPacket())"]
    CheckPacket -->|No| Complete["Processing Complete"]
    ProcessPacket --> Complete
```

The processing order ensures that:

1. **String Tables First**: String table updates are applied before any messages that might reference them
2. **Packet Messages Second**: Inner packet messages are processed with updated string table context

Sources: [demo_packet.go:91-108]()

## Integration with Callback System

The demo packet processor integrates with the parser's callback system to dispatch extracted messages to registered handlers.

### Message Dispatch

After sorting, each `pendingMessage` is dispatched through the callback system:

```go
for _, m := range ms {
    if err := p.Callbacks.callByPacketType(m.t, m.buf); err != nil {
        return err
    }
}
```

The `callByPacketType` method routes messages to appropriate handlers based on the message type identifier, allowing the parser to process different message types through specialized handlers.

**Demo Packet System Architecture**

```mermaid
graph TB
    subgraph "Input Layer"
        CDemoPacket["CDemoPacket"]
        CDemoFullPacket["CDemoFullPacket"]
    end
    
    subgraph "Processing Layer"
        onCDemoPacket["onCDemoPacket()"]
        onCDemoFullPacket["onCDemoFullPacket()"]
        onCDemoStringTables["onCDemoStringTables()"]
        pendingMessage["pendingMessage"]
        pendingMessages["pendingMessages"]
    end
    
    subgraph "Utility Layer"
        newReader["newReader()"]
        priorityMethod["priority()"]
        sortSort["sort.Sort()"]
    end
    
    subgraph "Output Layer"
        callByPacketType["Callbacks.callByPacketType()"]
        Handlers["Message Handlers"]
    end
    
    CDemoPacket --> onCDemoPacket
    CDemoFullPacket --> onCDemoFullPacket
    onCDemoFullPacket --> onCDemoStringTables
    onCDemoFullPacket --> onCDemoPacket
    
    onCDemoPacket --> newReader
    onCDemoPacket --> pendingMessage
    pendingMessage --> pendingMessages
    pendingMessages --> priorityMethod
    pendingMessages --> sortSort
    
    sortSort --> callByPacketType
    callByPacketType --> Handlers
```

Sources: [demo_packet.go:82-86]()

---

