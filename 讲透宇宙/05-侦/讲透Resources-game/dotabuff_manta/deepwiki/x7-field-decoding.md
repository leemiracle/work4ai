<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · extra page Field Decoding · fetched 2026-11-16 -->

# Field Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [field_decoder.go](field_decoder.go)
- [field_patch.go](field_patch.go)
- [game_event.go](game_event.go)
- [parser_test.go](parser_test.go)

</details>



The field decoding system is responsible for converting raw binary data from Dota 2 replay files into properly typed Go values. This system handles the complex task of interpreting various data encodings, managing field type variations across different game builds, and providing type-safe access to decoded field values.

For information about the broader game event processing system that consumes decoded fields, see [Game Event Processing](#2.3.2). For details about the binary reader that provides raw data to field decoders, see [Binary Reader System](#2.2.1).

## System Architecture

The field decoding system operates through a multi-layered architecture that separates decoding logic from data type management and build-specific adaptations.

### Field Decoding Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        BinaryData["Binary Data from reader"]
        FieldDef["field definition"]
    end
    
    subgraph "Decoder Selection"
        FindDecoder["findDecoder()"]
        TypeFactories["fieldTypeFactories map"]
        NameDecoders["fieldNameDecoders map"] 
        TypeDecoders["fieldTypeDecoders map"]
    end
    
    subgraph "Decoder Execution"
        FieldDecoder["fieldDecoder function"]
        ReaderOps["reader operations"]
    end
    
    subgraph "Output Layer"
        TypedValue["interface{} typed value"]
        GameEvent["GameEvent field access"]
    end
    
    BinaryData --> FieldDecoder
    FieldDef --> FindDecoder
    FindDecoder --> TypeFactories
    FindDecoder --> NameDecoders
    FindDecoder --> TypeDecoders
    TypeFactories --> FieldDecoder
    NameDecoders --> FieldDecoder
    TypeDecoders --> FieldDecoder
    FieldDecoder --> ReaderOps
    ReaderOps --> TypedValue
    TypedValue --> GameEvent
```

Sources: [field_decoder.go:1-228](), [game_event.go:30-34]()

### Decoder Type Hierarchy

The system categorizes decoders into three main groups based on their complexity and specialization:

| Decoder Category | Purpose | Examples |
|------------------|---------|----------|
| Type Factories | Complex types requiring field-specific configuration | `floatFactory`, `vectorFactory`, `quantizedFactory` |
| Name Decoders | Field-name-specific handling | Currently empty map for future extensions |
| Type Decoders | Direct type-to-decoder mappings | `booleanDecoder`, `stringDecoder`, `signedDecoder` |

## Decoder Selection Process

The field decoder selection follows a specific priority hierarchy implemented in the `findDecoder` function:

```mermaid
flowchart TD
    StartFind["findDecoder(field)"]
    CheckFactories{"fieldTypeFactories\ncontains baseType?"}
    CheckNames{"fieldNameDecoders\ncontains varName?"}
    CheckTypes{"fieldTypeDecoders\ncontains baseType?"}
    UseFactory["Use factory function"]
    UseName["Use name decoder"]
    UseType["Use type decoder"]
    UseDefault["Use defaultDecoder"]
    
    StartFind --> CheckFactories
    CheckFactories -->|Yes| UseFactory
    CheckFactories -->|No| CheckNames
    CheckNames -->|Yes| UseName
    CheckNames -->|No| CheckTypes
    CheckTypes -->|Yes| UseType
    CheckTypes -->|No| UseDefault
```

Sources: [field_decoder.go:205-219]()

## Field Type Factories

Complex field types use factory functions that create specialized decoders based on field properties:

### Float Factory Implementation

```mermaid
graph TB
    FloatField["field with float32 type"]
    FloatFactory["floatFactory(field)"]
    CheckEncoder{"field.encoder value"}
    CheckBitCount{"field.bitCount check"}
    
    CoordDecoder["floatCoordDecoder"]
    SimtimeDecoder["simulationTimeDecoder"]
    RunetimeDecoder["runeTimeDecoder"]
    NoscaleDecoder["noscaleDecoder"]
    QuantizedDecoder["quantizedFactory(field)"]
    
    FloatField --> FloatFactory
    FloatFactory --> CheckEncoder
    CheckEncoder -->|"coord"| CoordDecoder
    CheckEncoder -->|"simtime"| SimtimeDecoder
    CheckEncoder -->|"runetime"| RunetimeDecoder
    CheckEncoder -->|other| CheckBitCount
    CheckBitCount -->|"invalid range"| NoscaleDecoder
    CheckBitCount -->|"valid range"| QuantizedDecoder
```

Sources: [field_decoder.go:63-78]()

### Vector Factory Implementation

The vector factory handles multi-dimensional data with special encoding for normal vectors:

```mermaid
graph LR
    VectorField["field with Vector type"]
    VectorFactory["vectorFactory(n)"]
    CheckNormal{"n==3 && encoder=='normal'?"}
    NormalDecoder["vectorNormalDecoder"]
    StandardVector["Standard vector decoder"]
    FloatFactory["Uses floatFactory for elements"]
    
    VectorField --> VectorFactory
    VectorFactory --> CheckNormal
    CheckNormal -->|Yes| NormalDecoder
    CheckNormal -->|No| StandardVector
    StandardVector --> FloatFactory
```

Sources: [field_decoder.go:87-102]()

## Core Decoder Functions

The system provides specialized decoder functions for different data types and encoding schemes:

| Decoder Function | Purpose | Reader Operation |
|------------------|---------|------------------|
| `booleanDecoder` | Boolean values | `readBoolean()` |
| `stringDecoder` | String values | `readString()` |
| `signedDecoder` | Signed integers | `readVarInt32()` |
| `unsignedDecoder` | Unsigned integers | `readVarUint32()` |
| `floatCoordDecoder` | Coordinate values | `readCoord()` |
| `noscaleDecoder` | Unscaled floats | `readBits(32)` + conversion |
| `simulationTimeDecoder` | Game simulation time | `readVarUint32()` × (1.0/30) |

Sources: [field_decoder.go:115-146]()

## Field Patching System

The field patching system adapts field definitions to handle differences across Dota 2 game builds:

### Patch Application Process

```mermaid
sequenceDiagram
    participant Parser as "Parser"
    participant Field as "field struct"
    participant Patches as "fieldPatches array"
    participant Patch as "fieldPatch"
    
    Parser->>Field: Process field definition
    Field->>Patches: Apply patches for build
    
    loop For each patch
        Patches->>Patch: Check shouldApply(build)
        Patch->>Patch: Evaluate build range
        alt Build matches range
            Patch->>Field: Apply patch function
            Field->>Field: Modify encoder/values
        end
    end
    
    Field->>Parser: Return patched field
```

Sources: [field_patch.go:13-79](), [field_patch.go:81-87]()

### Build-Specific Adaptations

The patch system handles several categories of build-specific changes:

| Build Range | Patch Purpose | Fields Affected |
|-------------|---------------|-----------------|
| 0-990 | Encoder standardization | Angle and position fields |
| 0-954 | Mana value range fixes | `m_flMana`, `m_flMaxMana` |
| 1016-1027 | 64-bit field encoding | Team and player identifier fields |
| All builds | Simulation time encoding | `m_flSimulationTime`, `m_flAnimTime` |

Sources: [field_patch.go:13-79]()

## Integration with Game Events

The field decoding system integrates with the game event processing through typed accessor methods:

### GameEvent Field Access Pattern

```mermaid
graph TD
    GameEvent["GameEvent struct"]
    GetMethod["GetString/GetFloat32/GetInt32/etc"]
    GetEventKey["getEventKey(name)"]
    FieldLookup["gameEventType.fields lookup"]
    TypeCheck["Validate field type"]
    ExtractValue["Extract typed value"]
    
    GameEvent --> GetMethod
    GetMethod --> GetEventKey
    GetEventKey --> FieldLookup
    FieldLookup --> TypeCheck
    TypeCheck --> ExtractValue
```

Sources: [game_event.go:75-88](), [game_event.go:160-171]()

## Data Flow Through Decoding Pipeline

The complete data flow from binary input to typed output follows this pattern:

```mermaid
sequenceDiagram
    participant Binary as "Binary Data"
    participant Reader as "reader"
    participant Decoder as "fieldDecoder"
    participant GameEvent as "GameEvent"
    participant User as "User Code"
    
    Binary->>Reader: Raw bytes
    Reader->>Decoder: Specialized read operations
    Decoder->>Decoder: Type conversion
    Decoder->>GameEvent: interface{} value
    GameEvent->>GameEvent: Type validation
    GameEvent->>User: Typed accessor methods
```

Sources: [field_decoder.go:7](), [game_event.go:75-157]()

The field decoding system provides the critical bridge between raw binary replay data and the structured, type-safe interface that applications use to analyze Dota 2 matches. Through its layered architecture of factories, decoders, and patches, it handles the complexity of evolving game data formats while maintaining a clean API for field access.

---

