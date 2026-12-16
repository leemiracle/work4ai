<!-- source: DeepWiki mcp.deepwiki.com · repo LaihoE/demoparser · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [README.md](README.md)
- [src/parser/Cargo.lock](src/parser/Cargo.lock)
- [src/parser/Cargo.toml](src/parser/Cargo.toml)
- [src/python/Cargo.lock](src/python/Cargo.lock)
- [src/python/Cargo.toml](src/python/Cargo.toml)

</details>



This document describes the high-level architecture of demoparser2, a Counter-Strike 2 demo file parser built with a performance-focused Rust core and multi-language bindings. It covers the core parsing engine, two-pass processing system, language binding strategy, and data flow patterns.

For detailed information about specific parsing components, see [Core Parser Engine](#2.1). For language-specific API details, see [Language Bindings](#3).

## Overall System Architecture

The demoparser2 system follows a layered architecture with a high-performance Rust core and language-specific bindings that provide idiomatic interfaces for different platforms.

```mermaid
graph TB
    subgraph "Input Layer"
        DemoFiles["CS2 Demo Files<br/>(.dem binary format)"]
    end
    
    subgraph "Core Rust Engine"
        ParserCrate["parser crate<br/>Core parsing logic"]
        CsgoProto["csgoproto crate<br/>Protobuf definitions"]
        PropController["PropController<br/>Property management"]
    end
    
    subgraph "Language Bindings"
        PythonBinding["demoparser2 crate<br/>Python/PyO3 binding"]
        NodeBinding["Node.js binding<br/>NAPI integration"]
        WasmBinding["WASM binding<br/>wasm-bindgen"]
    end
    
    subgraph "Output Formats"
        Pandas["Polars DataFrames<br/>Python analysis"]
        Json["JSON Objects<br/>JavaScript/Node.js"]
        Binary["Binary Data<br/>Voice, raw data"]
    end
    
    DemoFiles --> ParserCrate
    ParserCrate --> CsgoProto
    ParserCrate --> PropController
    
    ParserCrate --> PythonBinding
    ParserCrate --> NodeBinding
    ParserCrate --> WasmBinding
    
    PythonBinding --> Pandas
    NodeBinding --> Json
    WasmBinding --> Json
    PythonBinding --> Binary
```

**Core Design Principles:**

- **Single Source of Truth**: All parsing logic resides in the Rust `parser` crate
- **Query-Based Processing**: Users specify desired data fields rather than streaming through all events
- **Memory-Mapped I/O**: Efficient file access using `memmap2` for large demo files
- **Multi-Threading**: Parallel processing of demo segments when beneficial

Sources: [src/python/Cargo.toml:1-35](), [src/parser/Cargo.toml:1-41](), [README.md:1-55]()

## Core Component Structure

The system is organized into three primary Rust crates with distinct responsibilities:

```mermaid
graph TB
    subgraph "parser crate"
        FirstPass["FirstPassParser<br/>Structural analysis"]
        SecondPass["SecondPassParser<br/>Data extraction"]
        EntityParser["EntityParser<br/>Game state processing"]
        GameEvents["GameEventParser<br/>Event processing"]
        VoiceData["VoiceDataParser<br/>Audio extraction"]
    end
    
    subgraph "csgoproto crate"
        ProtoMsgs["Protobuf Messages<br/>CS2 game data"]
        NetMsgs["Network Messages<br/>Demo protocol"]
    end
    
    subgraph "demoparser2 crate"
        DemoParser["DemoParser class<br/>Python interface"]
        DataConversion["Data conversion<br/>Rust → Python types"]
        PolarsIntegration["Polars integration<br/>DataFrame output"]
    end
    
    FirstPass --> SecondPass
    SecondPass --> EntityParser
    SecondPass --> GameEvents
    SecondPass --> VoiceData
    
    EntityParser --> ProtoMsgs
    GameEvents --> NetMsgs
    
    DemoParser --> FirstPass
    DemoParser --> DataConversion
    DataConversion --> PolarsIntegration
```

**Key Dependencies:**

| Crate | Core Dependencies | Purpose |
|-------|------------------|---------|
| `parser` | `bitter`, `memmap2`, `rayon`, `prost` | Bit-level parsing, memory mapping, parallelism, protobuf |
| `csgoproto` | `prost`, `strum` | Generated CS2 protobuf definitions |
| `demoparser2` | `pyo3`, `polars`, `parser` | Python bindings and data structure conversion |

Sources: [src/parser/Cargo.toml:6-30](), [src/python/Cargo.toml:13-27]()

## Two-Pass Processing Architecture

The parser employs a two-pass strategy to optimize performance and enable selective data extraction:

```mermaid
graph LR
    subgraph "Pass 1: Structural Analysis"
        MemMap["Memory-mapped file<br/>memmap2::Mmap"]
        SendTables["SendTables processing<br/>Class definitions"]
        StringTables["StringTables<br/>Player metadata"]
        FullPackets["FullPacket offsets<br/>Segment boundaries"]
    end
    
    subgraph "Pass 2: Data Extraction"
        PropController["PropController<br/>Property filtering"]
        EntityState["Entity state tracking<br/>Player positions/health"]
        EventEnrichment["Event enrichment<br/>Context addition"]
        ParallelProc["Parallel processing<br/>Multi-threaded segments"]
    end
    
    subgraph "Output Generation"
        PropColumns["PropColumn vectors<br/>Structured data"]
        GameEventVecs["Game event collections<br/>Timestamped records"]
    end
    
    MemMap --> SendTables
    SendTables --> StringTables
    StringTables --> FullPackets
    
    FullPackets --> PropController
    PropController --> EntityState
    EntityState --> EventEnrichment
    EventEnrichment --> ParallelProc
    
    ParallelProc --> PropColumns
    ParallelProc --> GameEventVecs
```

**First Pass Responsibilities:**
- Parse demo header and metadata
- Build sendtable hierarchy for entity definitions  
- Extract string tables containing player information
- Identify fullpacket boundaries for parallel processing
- Create `PropController` for managing property access

**Second Pass Responsibilities:**
- Apply user-specified property filters (`wanted_player_props`, `wanted_other_props`)
- Track entity state changes across ticks
- Enrich game events with contextual data
- Execute parallel processing when beneficial

Sources: [README.md:7-8]()

## Language Binding Architecture

Each language binding provides idiomatic interfaces while delegating core processing to the Rust engine:

```mermaid
graph TB
    subgraph "Python Binding (PyO3)"
        DemoParserClass["DemoParser class<br/>Main interface"]
        ParseMethods["parse_event()<br/>parse_ticks()<br/>parse_grenades()"]
        TypeConversion["Rust → Python<br/>PropColumn → DataFrame"]
        PolarsOutput["Polars DataFrames<br/>Scientific computing"]
    end
    
    subgraph "Node.js Binding (NAPI)"
        ParseFunctions["parseEvent()<br/>parseTicks()<br/>parseGrenades()"]
        JsonSerialization["Rust → JSON<br/>Serde serialization"]
        NodeOutput["JavaScript Objects<br/>Web compatibility"]
    end
    
    subgraph "WASM Binding"
        WasmExports["WASM exports<br/>Browser functions"]
        WasmBindgen["wasm-bindgen<br/>JS interop"]
        WebOutput["Browser APIs<br/>Client-side parsing"]
    end
    
    subgraph "Shared Rust Core"
        ParserInputs["ParserInputs<br/>Configuration"]
        CoreParsing["Core parsing logic<br/>Same for all bindings"]
    end
    
    DemoParserClass --> CoreParsing
    ParseFunctions --> CoreParsing
    WasmExports --> CoreParsing
    
    CoreParsing --> ParserInputs
    
    TypeConversion --> PolarsOutput
    JsonSerialization --> NodeOutput
    WasmBindgen --> WebOutput
```

**Binding Strategy:**
- **Python**: Uses `pyo3` for seamless Rust-Python integration with `polars` DataFrames
- **Node.js**: Employs NAPI for native module creation with JSON serialization
- **WebAssembly**: Leverages `wasm-bindgen` for browser compatibility

**Data Format Differences:**
- Python: Returns structured `polars.DataFrame` objects optimized for data analysis
- JavaScript: Returns plain JSON objects for maximum compatibility
- Both: Support identical query parameters and filtering options

Sources: [src/python/Cargo.toml:15-16](), [README.md:19-33]()

## Query-Based Data Extraction

Unlike traditional streaming parsers, demoparser2 uses a database-like query approach where users specify exactly which data fields they need:

```mermaid
graph LR
    subgraph "User Query Specification"
        PlayerProps["wanted_player_props<br/>['X', 'Y', 'health']"]
        OtherProps["wanted_other_props<br/>['total_rounds_played']"]
        EventFilter["event_name<br/>'player_death'"]
        PropStates["wanted_prop_states<br/>State filtering"]
    end
    
    subgraph "Property Resolution"
        PropMapping["Property mapping<br/>Internal IDs → names"]
        PropFilter["Property filtering<br/>Selective extraction"]
        StateValidation["State validation<br/>wanted_prop_states"]
    end
    
    subgraph "Data Categories"
        PlayerData["Player properties<br/>Position, health, weapons"]
        ButtonData["Input states<br/>Movement, shooting"]
        GameState["Match state<br/>Rounds, timeouts"]
        WeaponData["Weapon details<br/>Ammo, skins, accuracy"]
    end
    
    PlayerProps --> PropMapping
    OtherProps --> PropMapping
    EventFilter --> PropFilter
    PropStates --> StateValidation
    
    PropMapping --> PlayerData
    PropFilter --> ButtonData
    StateValidation --> GameState
    PropMapping --> WeaponData
```

**Supported Property Categories:**

| Category | Examples | Data Source |
|----------|----------|-------------|
| Player Data | `X`, `Y`, `Z`, `health`, `is_alive` | Entity properties |
| Button States | `FIRE`, `RELOAD`, `FORWARD` | Input bitmasks |
| Game State | `total_rounds_played`, `is_freeze_period` | Game rules entity |
| Weapon Data | `active_weapon_name`, `weapon_float` | Weapon entities |

**Query Benefits:**
- **Performance**: Only requested data is extracted and processed
- **Memory Efficiency**: Reduces memory footprint for large demos
- **Flexibility**: Same query interface across all language bindings

Sources: [README.md:56-359]()

---

