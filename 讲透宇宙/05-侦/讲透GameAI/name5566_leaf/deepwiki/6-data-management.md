<!-- source: DeepWiki mcp.deepwiki.com · repo name5566/leaf · page 6 Data Management · fetched 2026-11-12 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- recordfile/example_test.go
- recordfile/recordfile.go
- recordfile/test.txt

</details>



The Leaf framework provides a data management system designed for efficiently loading, indexing, and accessing game configuration data. This page details the data management components, focusing primarily on the RecordFile system, which enables developers to load structured data from CSV files with support for various data types and indexing capabilities.

For information about database access, see [DB System](#4) which handles persistent storage.

## Overview

The Data Management system provides a solution for managing static game data that needs to be loaded into memory at startup. This includes configuration data, game parameters, item properties, character stats, and other reference data that rarely changes during runtime.

```mermaid
graph TD
    A["Game Application"] --> B["Leaf Framework"]
    B --> C["Data Management"]
    C --> D["RecordFile System"]
    D --> E["CSV Files"]
    D --> F["In-Memory Indexed Data"]
    F --> G["Game Logic Access"]
```

Sources: [TUTORIAL_ZH.md:54-54](), [TUTORIAL_EN.md:59-59]()

## RecordFile System

The RecordFile system is the primary component of Leaf's data management, designed to load and index data from CSV-formatted files. It provides a type-safe and efficient way to access structured game data through indexes.

### File Format

RecordFile uses CSV (Comma-Separated Values) format with the following characteristics:

- Default delimiter is a tab character (`\t`), configurable via `Comma` variable
- Default comment character is `#`, configurable via `Comment` variable
- First row contains column headers (field names)
- Each subsequent row represents one record
- Complex data types (arrays, structs, maps) are encoded as JSON strings within the CSV cells

```mermaid
flowchart TD
    A["CSV File"] -->|"Read"| B["Parse CSV"]
    B -->|"For each row"| C["Create Record Instance"]
    C -->|"For each field"| D["Parse Field Value"]
    D -->|"Basic types"| E["Direct Conversion"]
    D -->|"Complex types"| F["JSON Unmarshal"]
    C --> G["Build Indexes"]
    G --> H["In-Memory RecordFile"]
```

Sources: [recordfile/recordfile.go:76-201](), [recordfile/test.txt:1-5]()

### Record Definition

Records are defined as Go structs where each field corresponds to a column in the CSV file. Each struct must match the structure of the CSV data. Field tags can be used to specify that a field should be indexed.

Example record definition:

```go
type Item struct {
    ID       int    "index"  // First column, indexed for quick lookup
    Name     string         // Second column
    Cost     int            // Third column
    Stats    [3]int         // Fourth column, array of integers
    Metadata struct {       // Fifth column, struct encoded as JSON
        Source string
        Rarity int
    }
}
```

### Supported Data Types

The RecordFile system supports various data types for fields:

| Type Category | Supported Types | Description |
|---------------|-----------------|-------------|
| Boolean | bool | True/false values |
| Integer | int, int8, int16, int32, int64, uint, uint8, uint16, uint32, uint64 | Various integer sizes |
| Float | float32, float64 | Floating point numbers |
| String | string | Text values |
| Composite | [N]T, []T, struct{...}, map[K]V | Complex data types (JSON encoded) |

Sources: [recordfile/recordfile.go:35-55](), [recordfile/recordfile.go:136-177]()

## Loading RecordFiles

The RecordFile system provides methods to create and load data from files:

1. Create a new RecordFile instance with `recordfile.New(structInstance)`
2. Load data from a file with `recordfile.Read(fileName)`

During the loading process:
- Each row in the CSV is parsed into a struct instance
- Fields are converted to their appropriate types
- Indexes are built for fields marked with "index" tag
- Errors are returned for type mismatches or duplicate index values

```mermaid
sequenceDiagram
    participant A as "Game Module"
    participant B as "RecordFile"
    participant C as "File System"
    
    A->>B: "New(structType)"
    B-->>A: "RecordFile instance"
    A->>B: "Read(fileName)"
    B->>C: "Open file"
    C-->>B: "File content"
    B->>B: "Parse CSV"
    B->>B: "Create records"
    B->>B: "Build indexes"
    B-->>A: "Success/Error"
    A->>B: "Index(key)"
    B-->>A: "Record"
```

Sources: [recordfile/recordfile.go:26-74](), [recordfile/recordfile.go:76-201]()

## Accessing Data

Once a RecordFile is loaded, data can be accessed in several ways:

### Access by Position

Retrieve a record by its position (row number) in the file:

```go
record := rf.Record(i)                // Get record at position i
typedRecord := record.(*YourStruct)   // Type assertion to access fields
```

### Access by Index

Retrieve a record by an indexed field value:

```go
// For the first index field
record := rf.Index(key)               // Get record where first indexed field == key
typedRecord := record.(*YourStruct)   // Type assertion

// For a specific index field (by position)
index := rf.Indexes(indexPosition)    // Get the index at position
record := index[key]                  // Get record with matching index value
```

### Iteration

Iterate through all records:

```go
for i := 0; i < rf.NumRecord(); i++ {
    record := rf.Record(i).(*YourStruct)
    // Process record
}
```

Sources: [recordfile/recordfile.go:203-224](), [recordfile/example_test.go:36-53]()

## Usage Example

A complete example of using the RecordFile system:

```go
// Define a structure that matches your CSV format
type ItemConfig struct {
    ID        int    "index"  // Indexed field
    Name      string "index"  // Another indexed field
    Value     int
    Attributes [2]int
    Properties map[string]int
}

// Create a new RecordFile
rf, err := recordfile.New(ItemConfig{})
if err != nil {
    log.Fatal("Failed to create RecordFile:", err)
}

// Read the data from a file
err = rf.Read("gamedata/items.csv")
if err != nil {
    log.Fatal("Failed to read items data:", err)
}

// Access by index
item := rf.Index(101).(*ItemConfig)  // Get item with ID 101
log.Debug("Found item: %s", item.Name)

// Access by name index (second index)
item = rf.Indexes(1)["Sword"].(*ItemConfig)
log.Debug("Sword value: %d", item.Value)

// Iterate all items
for i := 0; i < rf.NumRecord(); i++ {
    item := rf.Record(i).(*ItemConfig)
    log.Debug("Item %d: %s", item.ID, item.Name)
}
```

Sources: [recordfile/example_test.go:8-67]()

## Integration with Game Modules

The RecordFile system is typically used during the initialization phase of a game server. In a Leaf-based application, it's common practice to:

1. Put CSV files in the `bin/gamedata` directory
2. Load them during module initialization (in the `OnInit` method)
3. Store the loaded RecordFiles as package-level variables for easy access

```mermaid
graph TD
    A["Game Server Startup"] --> B["Module OnInit()"]
    B --> C["Load RecordFiles"]
    C --> D["Read CSV Files"]
    D --> E["Build In-Memory Records"]
    E --> F["Build Indexes"]
    
    G["Game Logic"] --> H["Access RecordFile Data"]
    H --> I["Direct Index Lookup"]
    H --> J["Iterate Records"]
    
    E --> H
    F --> I
```

Sources: [TUTORIAL_ZH.md:486-487](), [TUTORIAL_EN.md:490-491]()

## Performance Considerations

The RecordFile system is designed for efficient data lookup:

- Data is loaded into memory once at startup
- Indexes provide O(1) lookup time for indexed fields
- Type conversion is done during loading, not during access
- Complex data types (JSON encoded) are parsed once during loading

For very large datasets with complex query needs, consider using a database system instead of RecordFiles, as described in the [DB System](#4) wiki page.

Sources: [recordfile/recordfile.go:135-194]()

---

