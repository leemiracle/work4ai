<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · page 2 Core Parser Architecture · fetched 2026-11-16 -->

# Core Parser Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [manta_test.go](manta_test.go)
- [parser.go](parser.go)
- [sendtable.go](sendtable.go)

</details>



The Core Parser Architecture represents the central orchestration system of the manta Dota 2 replay parser. This document covers the `Parser` struct, its initialization process, main parsing loop, and the architectural patterns that enable extensible replay processing.

For detailed information about specific message handling, see [Protocol Buffer Messages](#3). For callback registration and event processing, see [Callbacks and Events](#2.3). For utility components that support parsing, see [Utilities and Low-Level Components](#4).

## Parser Structure and Responsibilities

The `Parser` struct serves as the main coordinator for all replay parsing operations. It maintains parsing state, manages component lifecycles, and provides the primary interface for users to interact with replay data.

### Core Parser Components

```mermaid
graph TB
    subgraph "Parser Struct"
        A["Parser"] --> B["Callbacks"]
        A --> C["stream"]
        A --> D["stringTables"]
        A --> E["entities"]
        A --> F["classesById"]
        A --> G["serializers"]
        A --> H["gameEventHandlers"]
    end
    
    subgraph "State Management"
        I["Tick"] --> A
        J["NetTick"] --> A
        K["GameBuild"] --> A
        L["isStopping"] --> A
    end
    
    subgraph "External Interface"
        M["io.Reader"] --> N["NewStreamParser"]
        N --> A
        A --> O["Start()"]
        O --> P["User Callbacks"]
    end
    
    B --> P
    C --> Q["Binary Data"]
    D --> R["String Lookups"]
    E --> S["Entity State"]
```

**Parser Core Components**

Sources: [parser.go:17-51]()

The `Parser` struct contains several key component groups:

| Component Group | Purpose | Key Fields |
|-----------------|---------|------------|
| **State Tracking** | Maintains current parsing position | `Tick`, `NetTick`, `GameBuild` |
| **Event System** | Handles callbacks and events | `Callbacks`, `gameEventHandlers`, `entityHandlers` |
| **Data Management** | Manages game state and metadata | `entities`, `stringTables`, `classesById` |
| **Processing Pipeline** | Handles binary data and serialization | `stream`, `serializers`, `classBaselines` |

### Parser Initialization Process

The parser initialization follows a multi-step process that validates input, sets up internal state, and registers core handlers.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant NSP as "NewStreamParser"
    participant Parser as "Parser"
    participant Stream as "stream"
    participant Callbacks as "Callbacks"
    
    User->>NSP: "NewStreamParser(r io.Reader)"
    NSP->>Parser: "Create Parser instance"
    NSP->>Stream: "newStream(r)"
    Stream-->>Parser: "Attach stream"
    NSP->>Parser: "Initialize state maps"
    NSP->>Callbacks: "newCallbacks()"
    Callbacks-->>Parser: "Attach callbacks"
    NSP->>Parser: "Read and validate header"
    NSP->>Parser: "Register internal handlers"
    Parser-->>User: "Initialized Parser"
```

**Initialization Steps**

Sources: [parser.go:60-116]()

1. **Instance Creation**: Creates `Parser` with initialized state maps and components
2. **Header Validation**: Reads and validates 8-byte magic header (`magicSource2`)
3. **Stream Setup**: Configures internal `stream` for binary data reading
4. **Handler Registration**: Registers internal message handlers for core functionality
5. **Component Initialization**: Sets up `stringTables`, `Callbacks`, and state tracking

### Main Parsing Loop

The core parsing workflow processes outer messages in sequence, dispatching them through the callback system while maintaining parser state.

```mermaid
graph TD
    A["Start()"] --> B["!isStopping?"]
    B -->|Yes| C["stopAtTick check"]
    C --> D["readOuterMessage()"]
    D --> E["Update Tick"]
    E --> F["callByDemoType()"]
    F --> G["Execute Callbacks"]
    G --> H["Message Processed"]
    H --> B
    B -->|No| I["afterStop()"]
    F -->|Error| J["Return Error"]
    D -->|EOF| K["Clean Exit"]
```

**Parsing Workflow Details**

Sources: [parser.go:119-158]()

The `Start()` method implements the main parsing loop:

1. **Outer Message Reading**: Uses `readOuterMessage()` to extract message type, tick, and data
2. **State Updates**: Updates `Tick` with current message tick value
3. **Message Dispatch**: Calls `Callbacks.callByDemoType()` to route messages to appropriate handlers
4. **Error Handling**: Implements panic recovery and proper error propagation
5. **Stopping Conditions**: Supports both programmatic stopping and tick-based limits

### Message Processing Architecture

The parser processes messages in a layered approach, handling compression, message typing, and content extraction.

```mermaid
graph TB
    subgraph "Message Processing Pipeline"
        A["readOuterMessage()"] --> B["Read command header"]
        B --> C["Extract type & compression"]
        C --> D["Read tick & size"]
        D --> E["Read message data"]
        E --> F["Decompress if needed"]
        F --> G["Create outerMessage"]
    end
    
    subgraph "Message Types"
        H["CDemoPacket"] --> I["Network messages"]
        J["CDemoFullPacket"] --> K["Entity updates"]
        L["CDemoSendTables"] --> M["Serialization info"]
        N["CSVCMsg_*"] --> O["Service messages"]
    end
    
    G --> P["callByDemoType()"]
    P --> H
    P --> J
    P --> L
    P --> N
```

**Message Structure and Handling**

Sources: [parser.go:194-244]()

The `outerMessage` structure represents parsed demo messages:
- **tick**: Game tick when message occurred
- **typeId**: Message type identifier from `EDemoCommands`
- **data**: Message payload (potentially compressed)

Message processing handles:
- **Compression**: Automatic snappy decompression when `DEM_IsCompressed` flag is set
- **Tick Normalization**: Converts pre-game tick value (4294967295) to 0
- **Type Extraction**: Separates message type from compression flag using bitwise operations

### Internal Handler Registration

The parser registers several internal handlers to manage core functionality that must be processed regardless of user-defined callbacks.

**Core Internal Handlers**

Sources: [parser.go:96-113]()

| Handler | Purpose | Functionality |
|---------|---------|---------------|
| `OnCDemoPacket` | Network message processing | Handles packet data extraction and routing |
| `OnCDemoFullPacket` | Entity state updates | Manages full entity state snapshots |
| `OnCSVCMsg_CreateStringTable` | String table creation | Initializes named string lookup tables |
| `OnCSVCMsg_ServerInfo` | Server information | Captures server configuration and build info |
| `OnCDemoSendTables` | Serialization setup | Configures entity serialization schemas |
| `OnCNETMsg_Tick` | Tick synchronization | Maintains `NetTick` state tracking |

### Parser State Management

The parser maintains several categories of state to enable proper replay processing and provide access to game data.

```mermaid
graph LR
    subgraph "Parsing State"
        A["Tick"] --> B["Current game tick"]
        C["NetTick"] --> D["Network tick"]
        E["GameBuild"] --> F["Game version"]
        G["isStopping"] --> H["Parse control"]
    end
    
    subgraph "Game Data State"
        I["entities"] --> J["Active entities"]
        K["stringTables"] --> L["String lookups"]
        M["classesById"] --> N["Entity classes"]
        O["serializers"] --> P["Data schemas"]
    end
    
    subgraph "Event State"
        Q["gameEventHandlers"] --> R["Event callbacks"]
        S["entityHandlers"] --> T["Entity callbacks"]
        U["Callbacks"] --> V["Message callbacks"]
    end
```

**State Categories**

Sources: [parser.go:22-50]()

1. **Parsing State**: Tracks current position and control flow
2. **Game Data State**: Maintains structured game information for lookup and processing
3. **Event State**: Manages callback registration and handler dispatch

### Error Handling and Recovery

The parser implements comprehensive error handling to ensure graceful failure and proper resource cleanup.

**Error Handling Strategies**

Sources: [parser.go:124-132]()

- **Panic Recovery**: `Start()` method includes defer-based panic recovery
- **EOF Handling**: Treats EOF as clean completion rather than error
- **Error Propagation**: Maintains error context through the call stack
- **Resource Cleanup**: `afterStop()` ensures proper cleanup on completion

Sources: [parser.go:1-250](), [manta_test.go:645-649](), [sendtable.go:28-112]()

---

