<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · extra page String Table Management · fetched 2026-11-16 -->

# String Table Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [string_table.go](string_table.go)
- [string_table_test.go](string_table_test.go)

</details>



String table management is a critical component of the manta replay parser that handles the creation, storage, and updating of string tables during replay parsing. String tables are data structures that map string keys to binary values and are used throughout Dota 2 replays to efficiently reference game entities, modifiers, and other string-based data. This system provides compressed storage, incremental updates, and specialized handling for key game state tables.

For information about the broader data processing pipeline, see [Data Processing Pipeline](#2.2). For details about the core parser architecture, see [Parser Engine](#2.1).

## System Architecture

The string table management system consists of three main data structures that work together to maintain game state information during replay parsing.

### Core Data Structures

```mermaid
classDiagram
    class stringTables {
        +map[int32]*stringTable Tables
        +map[string]int32 NameIndex
        +int32 nextIndex
        +GetTableByName(name string) (*stringTable, bool)
    }
    
    class stringTable {
        +int32 index
        +string name
        +map[int32]*stringTableItem Items
        +bool userDataFixedSize
        +int32 userDataSize
        +int32 flags
        +bool varintBitCounts
        +GetIndex() int32
        +GetName() string
        +GetItem(index int32) *stringTableItem
    }
    
    class stringTableItem {
        +int32 Index
        +string Key
        +[]byte Value
    }
    
    stringTables ||--o{ stringTable : "contains"
    stringTable ||--o{ stringTableItem : "contains"
```

**Sources:** [string_table.go:14-59]()

The `stringTables` struct serves as the main container, maintaining both indexed access (`Tables`) and name-based lookup (`NameIndex`) for efficient retrieval. Each `stringTable` contains metadata about compression settings and data format, while `stringTableItem` represents individual key-value pairs.

### Parser Integration

```mermaid
sequenceDiagram
    participant P as "Parser"
    participant ST as "stringTables"
    participant CB as "Callbacks"
    participant BL as "Baseline State"
    participant MOD as "Modifier Events"
    
    P->>ST: "onCSVCMsg_CreateStringTable"
    ST->>ST: "parseStringTable"
    ST->>P: "Update Tables/NameIndex"
    
    alt Table name == "instancebaseline"
        P->>BL: "updateInstanceBaseline"
    end
    
    alt Table name == "ActiveModifiers"
        P->>MOD: "emitModifierTableEvents"
    end
    
    P->>ST: "onCSVCMsg_UpdateStringTable"
    ST->>ST: "parseStringTable"
    ST->>P: "Update existing items"
    
    alt Table name == "instancebaseline"
        P->>BL: "updateInstanceBaseline"
    end
    
    alt Table name == "ActiveModifiers"
        P->>MOD: "emitModifierTableEvents"
    end
```

**Sources:** [string_table.go:72-177]()

## String Table Creation and Updates

### Table Creation Process

The `onCSVCMsg_CreateStringTable` function handles the creation of new string tables from `CSVCMsg_CreateStringTable` messages. The process involves several key steps:

| Step | Function | Description |
|------|----------|-------------|
| 1 | Message Reception | Receives `CSVCMsg_CreateStringTable` message |
| 2 | Table Initialization | Creates new `stringTable` with metadata |
| 3 | Data Decompression | Handles LZSS/Snappy compression if needed |
| 4 | Item Parsing | Calls `parseStringTable` to extract items |
| 5 | Table Registration | Adds table to `Tables` and `NameIndex` maps |
| 6 | Specialized Processing | Handles special tables like `instancebaseline` |

**Sources:** [string_table.go:72-132]()

The system supports two compression formats, with automatic detection based on the data header:

```go
// Compression detection logic
if s := r.readStringN(4); s != "LZSS" {
    // New replays use Snappy compression
    if buf, err = snappy.Decode(nil, buf); err != nil {
        return err
    }
} else {
    // Old replays use LZSS compression
    if buf, err = unlzss(buf); err != nil {
        return err
    }
}
```

**Sources:** [string_table.go:96-104]()

### Table Update Process

The `onCSVCMsg_UpdateStringTable` function handles incremental updates to existing string tables. Updates can modify existing items or add new ones:

```mermaid
flowchart TD
    A["onCSVCMsg_UpdateStringTable"] --> B["Lookup existing table"]
    B --> C["parseStringTable for updates"]
    C --> D["Apply updates to items"]
    D --> E{"Table name?"}
    E -->|"instancebaseline"| F["updateInstanceBaseline"]
    E -->|"ActiveModifiers"| G["emitModifierTableEvents"]
    E -->|"other"| H["Complete"]
    F --> H
    G --> H
```

**Sources:** [string_table.go:135-177]()

## Binary Data Parsing

### parseStringTable Function

The `parseStringTable` function is the core parsing engine that extracts string table items from binary data. It implements a sophisticated parsing algorithm that handles:

- **Index Management**: Supports both incremental and absolute indexing
- **Key History**: Maintains a circular buffer of recent keys for compression
- **Value Compression**: Handles both compressed and uncompressed values
- **Variable-Length Encoding**: Supports both fixed and variable-length data sizes

### Parsing Algorithm Flow

```mermaid
flowchart TD
    A["parseStringTable"] --> B["Initialize reader & state"]
    B --> C["Start with index = -1"]
    C --> D["Initialize key history buffer"]
    D --> E["Loop through numUpdates"]
    E --> F{"Read increment flag"}
    F -->|"true"| G["index++"]
    F -->|"false"| H["index = readVarUint32() + 1"]
    G --> I{"Has key?"}
    H --> I
    I -->|"true"| J{"Use history?"}
    I -->|"false"| K["key = \"\""]
    J -->|"true"| L["Reconstruct from history"]
    J -->|"false"| M["Read string directly"]
    L --> N["Update key history"]
    M --> N
    K --> O{"Has value?"}
    N --> O
    O -->|"true"| P["Determine value size"]
    O -->|"false"| Q["value = []byte{}"]
    P --> R["Read value bytes"]
    R --> S{"Compressed?"}
    S -->|"true"| T["Snappy decompress"]
    S -->|"false"| U["Use raw bytes"]
    T --> V["Create stringTableItem"]
    U --> V
    Q --> V
    V --> W{"More items?"}
    W -->|"true"| E
    W -->|"false"| X["Return items"]
```

**Sources:** [string_table.go:180-296]()

### Key History Mechanism

The parser maintains a history of recently used keys to improve compression efficiency:

```go
// Key history management
const stringtableKeyHistorySize = 32

// History buffer maintenance
if len(keys) >= stringtableKeyHistorySize {
    copy(keys[0:], keys[1:])
    keys[len(keys)-1] = ""
    keys = keys[:len(keys)-1]
}
keys = append(keys, key)
```

**Sources:** [string_table.go:9-10](), [string_table.go:256-261]()

## Special Table Handling

### Instance Baseline Table

The `instancebaseline` table receives special treatment as it contains entity baseline state information crucial for entity parsing:

```go
// Apply the updates to baseline state
if t.name == "instancebaseline" {
    p.updateInstanceBaseline()
}
```

**Sources:** [string_table.go:120-122](), [string_table.go:165-167]()

### Active Modifiers Table

The `ActiveModifiers` table triggers modifier-related events when updated:

```go
// Emit events for modifier table entry updates
if t.name == "ActiveModifiers" {
    if err := p.emitModifierTableEvents(items); err != nil {
        return err
    }
}
```

**Sources:** [string_table.go:125-129](), [string_table.go:170-174]()

## Error Handling and Recovery

The system includes robust error handling with graceful degradation:

```go
defer func() {
    if err := recover(); err != nil {
        _debugf("warning: unable to parse string table %s: %s", name, err)
        return
    }
}()
```

**Sources:** [string_table.go:181-186]()

This approach ensures that parsing failures in individual string tables don't crash the entire replay parsing process, allowing the parser to continue processing other game data.

## API Interface

### Table Retrieval

The primary interface for accessing string tables is through the `GetTableByName` method:

```go
func (ts *stringTables) GetTableByName(name string) (*stringTable, bool) {
    i, ok := ts.NameIndex[name]
    if !ok {
        return nil, false
    }
    t, ok := ts.Tables[i]
    return t, ok
}
```

**Sources:** [string_table.go:21-28]()

### Table Access Methods

Individual `stringTable` instances provide accessor methods for their properties:

- `GetIndex()` - Returns the table's numeric index
- `GetName()` - Returns the table's string name  
- `GetItem(index)` - Retrieves a specific item by index

**Sources:** [string_table.go:50-52]()

---

