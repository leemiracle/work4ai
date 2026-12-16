# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [README.md](README.md)
- [src/python/Cargo.toml](src/python/Cargo.toml)

</details>



This document provides a comprehensive introduction to demoparser2, a high-performance Counter-Strike 2 demo file parser with a Rust core and multi-language bindings. This overview covers the system's purpose, architecture, key features, and usage paradigm. For detailed API documentation, see [Python API](#4.1) and [Node.js API](#4.2). For implementation details of the core parsing engine, see [Core Parser Engine](#2.1).

## What is demoparser2

demoparser2 is a specialized tool for analyzing Counter-Strike 2 replay files (`.dem` files). Unlike traditional streaming parsers, it employs a query-based approach that allows users to selectively extract specific data from demo files, similar to database queries. The system is built with a high-performance Rust core and provides idiomatic bindings for Python, Node.js, and WebAssembly environments.

The parser supports comprehensive data extraction including player positions, game events, weapon states, input commands, and match metadata. It can process gigabytes of demo data at high throughput rates, making it suitable for both research applications and production data analysis pipelines.

**Core System Overview**

```mermaid
graph TB
    subgraph "Demo Files"
        DEM["CS2 Demo Files<br/>(.dem format)"]
    end
    
    subgraph "Rust Core"
        PARSER["parser crate<br/>Core parsing logic"]
        CSGOPROTO["csgoproto crate<br/>Protobuf definitions"]
        DEMOPARSER2["demoparser2 crate<br/>Python binding orchestrator"]
    end
    
    subgraph "Language Bindings"
        PY["Python DemoParser class<br/>Pandas DataFrame output"]
        JS["JavaScript/Node.js<br/>JSON object output"]
        WASM["WebAssembly<br/>Browser compatibility"]
    end
    
    subgraph "Query Interface"
        PARSE_EVENT["parse_event()<br/>Event-based queries"]
        PARSE_TICKS["parse_ticks()<br/>Tick-based queries"]
        PARSE_GRENADES["parse_grenades()<br/>Projectile tracking"]
        PARSE_HEADER["parse_header()<br/>Metadata extraction"]
    end
    
    DEM --> PARSER
    PARSER --> CSGOPROTO
    PARSER --> DEMOPARSER2
    
    DEMOPARSER2 --> PY
    DEMOPARSER2 --> JS
    DEMOPARSER2 --> WASM
    
    PY --> PARSE_EVENT
    PY --> PARSE_TICKS
    PY --> PARSE_GRENADES
    PY --> PARSE_HEADER
    
    style PARSER fill:#f9f9f9
    style DEMOPARSER2 fill:#f9f9f9
    style PY fill:#f9f9f9
```

Sources: [README.md:1-40](), [src/python/Cargo.toml:1-35]()

## Query-Based Parsing Paradigm

demoparser2 diverges from traditional event-streaming parsers by implementing a query-based paradigm. Users specify exactly what data they want to extract, and the parser optimizes the extraction process accordingly. This approach provides several advantages over streaming parsers: selective data extraction, reduced memory usage, and the ability to correlate data across different time periods.

**Query Architecture**

```mermaid
graph LR
    subgraph "User Queries"
        EVENT_Q["parse_event('player_death')<br/>Event filtering"]
        TICKS_Q["parse_ticks(['X', 'Y', 'health'])<br/>Property selection"]
        PROPS_Q["wanted_player_props<br/>wanted_other_props"]
    end
    
    subgraph "Core Processing"
        FILTER["Property Filtering<br/>Field selection"]
        EXTRACT["Data Extraction<br/>Two-pass processing"]
        CORRELATE["Data Correlation<br/>Cross-reference entities"]
    end
    
    subgraph "Output Formats"
        PANDAS["Polars DataFrames<br/>Python scientific computing"]
        JSON_OUT["JSON Objects<br/>JavaScript compatibility"]
    end
    
    EVENT_Q --> FILTER
    TICKS_Q --> FILTER
    PROPS_Q --> FILTER
    
    FILTER --> EXTRACT
    EXTRACT --> CORRELATE
    
    CORRELATE --> PANDAS
    CORRELATE --> JSON_OUT
    
    style FILTER fill:#f9f9f9
    style EXTRACT fill:#f9f9f9
```

Sources: [README.md:6-8](), [README.md:20-33]()

## Installation and Basic Usage

The parser is distributed through standard package managers for each supported language:

| Language | Installation Command | Package Name |
|----------|---------------------|--------------|
| Python | `pip install demoparser2` | demoparser2 |
| Node.js | `npm i @laihoe/demoparser2` | @laihoe/demoparser2 |
| WebAssembly | `npm i demoparser2` | demoparser2 |

**Basic Usage Examples**

```python
# Python - Query-based data extraction
from demoparser2 import DemoParser

parser = DemoParser("match.dem")
deaths = parser.parse_event("player_death", player=["X", "Y"], other=["total_rounds_played"])
positions = parser.parse_ticks(["X", "Y", "health"])
```

```javascript
// JavaScript - Function-based interface
const {parseEvent, parseTicks} = require('@laihoe/demoparser2');

let deaths = parseEvent("match.dem", "player_death", ["X", "Y"], ["total_rounds_played"]);
let positions = parseTicks("match.dem", ["X", "Y", "health"]);
```

Sources: [README.md:10-33]()

## Performance Characteristics

demoparser2 is optimized for high-throughput processing of large demo files. The Rust core provides memory-efficient parsing with support for parallel processing where applicable.

**Performance Benchmarks**

| Hardware | CPU Cores | Processing Time | Throughput (MB/s) |
|----------|-----------|----------------|-------------------|
| Gaming PC (Ryzen 5900x) | 12 | 6.14s | 749 |
| ThinkPad T14 Gen 2 (i5-1335g7) | 4 | 14.00s | 328 |

*Benchmark dataset: 50 demo files, 4.6GB total (MM, Faceit, HLTV demos)*

The performance characteristics remain consistent across Python and JavaScript bindings, as the heavy computational work is performed in the Rust core with minimal overhead for data marshaling.

Sources: [README.md:42-54]()

## Supported Data Categories

demoparser2 provides comprehensive coverage of CS2 game state data, organized into logical categories:

**Data Category Overview**

```mermaid
graph TB
    subgraph "Player Data"
        POSITION["Position & Movement<br/>X, Y, Z, velocity"]
        STATE["Player State<br/>health, armor, alive_status"]
        EQUIPMENT["Equipment<br/>inventory, weapons, defuser"]
        META["Metadata<br/>player_name, steamid, team"]
    end
    
    subgraph "Input & Actions"
        BUTTONS["Button States<br/>FIRE, RELOAD, movement"]
        USERCMD["User Commands<br/>viewangles, mouse input"]
    end
    
    subgraph "Game State"
        MATCH["Match State<br/>rounds, timeouts, phase"]
        TEAMS["Team Data<br/>scores, names, statistics"]
        ECONOMY["Economy<br/>money, purchases, equipment_value"]
    end
    
    subgraph "Weapon Systems"
        ACTIVE["Active Weapon<br/>name, ammo, skin, state"]
        STATS["Weapon Stats<br/>accuracy, recoil, fire_rate"]
        SKINS["Cosmetics<br/>paint_kit, float_value, stickers"]
    end
    
    style POSITION fill:#f9f9f9
    style BUTTONS fill:#f9f9f9
    style MATCH fill:#f9f9f9
    style ACTIVE fill:#f9f9f9
```

Sources: [README.md:56-358]()

## Multi-Platform Distribution

demoparser2 supports comprehensive cross-platform distribution through automated CI/CD pipelines that build native binaries for multiple architectures and Python versions.

**Build and Distribution Matrix**

```mermaid
graph TB
    subgraph "Source Repository"
        RUST_CORE["Rust Core<br/>parser + csgoproto"]
        PY_BINDING["Python Binding<br/>PyO3 integration"]
        JS_BINDING["Node.js Binding<br/>NAPI integration"]
    end
    
    subgraph "CI Pipeline"
        UBUNTU["ubuntu-latest<br/>x86_64, aarch64"]
        WINDOWS["windows-latest<br/>x86, x64"]
        MACOS["macos-latest<br/>x86_64, aarch64"]
    end
    
    subgraph "Python Matrix"
        PY38["Python 3.8"]
        PY39["Python 3.9"]
        PY310["Python 3.10"]
        PY311["Python 3.11"]
        PY312["Python 3.12"]
        PY313["Python 3.13"]
    end
    
    subgraph "Distribution"
        PYPI["PyPI<br/>Wheel packages"]
        NPM["NPM<br/>Node.js packages"]
    end
    
    RUST_CORE --> UBUNTU
    RUST_CORE --> WINDOWS
    RUST_CORE --> MACOS
    
    PY_BINDING --> PY38
    PY_BINDING --> PY39
    PY_BINDING --> PY310
    PY_BINDING --> PY311
    PY_BINDING --> PY312
    PY_BINDING --> PY313
    
    UBUNTU --> PYPI
    WINDOWS --> PYPI
    MACOS --> PYPI
    
    JS_BINDING --> NPM
    
    style RUST_CORE fill:#f9f9f9
    style PYPI fill:#f9f9f9
    style NPM fill:#f9f9f9
```

Sources: [.github/workflows/deploy.yml:1-122](), [.github/workflows/ci.yml:32-72]()

## Development and Testing Infrastructure

The project maintains comprehensive testing infrastructure with automated validation across multiple platforms and Python versions. The testing strategy includes signature validation, end-to-end parsing tests, and performance benchmarking.

**Testing Architecture**

```mermaid
graph TB
    subgraph "Test Types"
        E2E["End-to-End Tests<br/>Real demo file validation"]
        SIG["Signature Tests<br/>MyPy type checking"]
        PERF["Performance Tests<br/>Throughput benchmarking"]
    end
    
    subgraph "CI Triggers"
        PR["Pull Request<br/>pull_request_target"]
        TAG["Version Tags<br/>v[0-9]+.[0-9]+.[0-9]+"]
    end
    
    subgraph "Build Tools"
        CARGO["Cargo<br/>Rust testing"]
        MATURIN["Maturin<br/>Python wheel building"]
        PROTOC["Protocol Compiler<br/>Protobuf generation"]
    end
    
    subgraph "Matrix Testing"
        MULTI_PY["Python 3.8-3.13<br/>Cross-version compatibility"]
        MULTI_OS["Ubuntu/Windows/macOS<br/>Cross-platform validation"]
    end
    
    PR --> E2E
    PR --> SIG
    TAG --> PERF
    
    E2E --> CARGO
    E2E --> MATURIN
    SIG --> PROTOC
    
    CARGO --> MULTI_PY
    MATURIN --> MULTI_OS
    
    style E2E fill:#f9f9f9
    style CARGO fill:#f9f9f9
    style MULTI_PY fill:#f9f9f9
```

Sources: [.github/workflows/ci.yml:1-73](), [.github/workflows/deploy.yml:1-122]()

## Use Cases and Applications

demoparser2 is designed for a wide range of Counter-Strike 2 analysis applications:

- **Performance Analysis**: Extract player movement patterns, aim statistics, and positioning data for coaching and improvement
- **Match Statistics**: Generate comprehensive match reports with detailed player and team performance metrics  
- **Research Applications**: Academic research on gaming behavior, strategy analysis, and competitive dynamics
- **Content Creation**: Data-driven content for streaming, video production, and statistical analysis
- **Tournament Analysis**: Professional match analysis for teams, broadcasters, and tournament organizers

The query-based paradigm makes it particularly suitable for exploratory data analysis where users need to iteratively refine their data extraction requirements without reprocessing entire demo files.

Sources: [README.md:1-8](), [README.md:42-54]()

---

# Page: Architecture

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

# Page: Core Parser Engine

# Core Parser Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/csgoproto/Cargo.lock](src/csgoproto/Cargo.lock)
- [src/csgoproto/Cargo.toml](src/csgoproto/Cargo.toml)
- [src/parser/Cargo.lock](src/parser/Cargo.lock)
- [src/parser/Cargo.toml](src/parser/Cargo.toml)
- [src/parser/src/first_pass/read_bits.rs](src/parser/src/first_pass/read_bits.rs)
- [src/parser/src/parse_demo.rs](src/parser/src/parse_demo.rs)
- [src/parser/src/second_pass/mod.rs](src/parser/src/second_pass/mod.rs)
- [src/parser/src/second_pass/voice_data.rs](src/parser/src/second_pass/voice_data.rs)
- [src/python/Cargo.lock](src/python/Cargo.lock)

</details>



## Purpose and Scope

The Core Parser Engine is the foundational Rust crate responsible for parsing Counter-Strike 2 demo files (.dem). It provides the low-level parsing infrastructure, bit-level data reading, memory management, and orchestration of the two-pass parsing system. This document covers the core `parser` crate architecture, its key dependencies, main parsing pipeline, and fundamental data structures.

For information about the two-pass parsing system implementation details, see [Two-Pass Parsing System](#2.2). For language-specific bindings that expose this core functionality, see [Language Bindings](#3).

## Core Dependencies and Architecture

The `parser` crate operates as the central engine with carefully selected dependencies optimized for performance and functionality:

```mermaid
graph TB
    subgraph "External Dependencies"
        BITTER["bitter<br/>Bit-level reading"]
        PROST["prost<br/>Protobuf serialization"]
        MEMMAP2["memmap2<br/>Memory-mapped files"] 
        RAYON["rayon<br/>Data parallelism"]
        AHASH["ahash<br/>Fast hashing"]
        SNAP["snap<br/>Snappy compression"]
        OPUS["opus<br/>Voice codec (optional)"]
    end
    
    subgraph "Internal Dependencies"
        CSGOPROTO["csgoproto<br/>CS2 protobuf definitions"]
    end
    
    subgraph "Parser Core Modules"
        PARSE_DEMO["parse_demo<br/>Main orchestrator"]
        READ_BITS["read_bits<br/>Bit reading infrastructure"]
        FIRST_PASS["first_pass/*<br/>Structural analysis"]
        SECOND_PASS["second_pass/*<br/>Data extraction"]
    end
    
    BITTER --> READ_BITS
    PROST --> CSGOPROTO
    CSGOPROTO --> PARSE_DEMO
    MEMMAP2 --> PARSE_DEMO
    RAYON --> PARSE_DEMO
    AHASH --> PARSE_DEMO
    SNAP --> FIRST_PASS
    OPUS --> SECOND_PASS
    
    READ_BITS --> FIRST_PASS
    READ_BITS --> SECOND_PASS
    PARSE_DEMO --> FIRST_PASS
    PARSE_DEMO --> SECOND_PASS
```

**Sources:** [src/parser/Cargo.toml:1-41](), [src/parser/Cargo.lock:1-783]()

### Key Dependencies Analysis

| Dependency | Purpose | Performance Impact |
|------------|---------|-------------------|
| `bitter` | Bit-level data reading with SIMD optimizations | High - Core parsing performance |
| `memmap2` | Memory-mapped file access | High - Eliminates file loading overhead |
| `rayon` | Parallel processing across CPU cores | High - Multi-threaded parsing |
| `ahash` | Fast non-cryptographic hashing | Medium - Hash map performance |
| `prost` | Protocol Buffer serialization | Medium - Message parsing |
| `snap` | Snappy decompression | Medium - Compressed data handling |

**Sources:** [src/parser/Cargo.toml:6-26]()

## Main Parser Entry Point

The `Parser` struct in `parse_demo.rs` serves as the primary orchestrator for demo file parsing:

### Parser Structure and Threading Modes

```mermaid
graph TB
    subgraph "Parser Configuration"
        PARSER_INPUTS["ParserInputs<br/>User configuration"]
        PARSING_MODE["ParsingMode<br/>Threading strategy"]
    end
    
    subgraph "Threading Modes"
        FORCE_SINGLE["ForceSingleThreaded"]
        FORCE_MULTI["ForceMultiThreaded"] 
        NORMAL["Normal<br/>Auto-detect"]
    end
    
    subgraph "Main Parser Flow"
        PARSER_NEW["Parser::new()"]
        PARSE_DEMO["parse_demo()"]
        FIRST_PASS_PARSER["FirstPassParser"]
        SECOND_PASS_DECISION{"Threading Decision"}
        SINGLE_THREADED["second_pass_single_threaded()"]
        MULTI_THREADED["second_pass_multi_threaded()"]
    end
    
    subgraph "Output Processing"
        COMBINE_OUTPUTS["combine_outputs()"]
        RM_UNWANTED_TICKS["rm_unwanted_ticks()"]
        DEMO_OUTPUT["DemoOutput"]
    end
    
    PARSER_INPUTS --> PARSER_NEW
    PARSING_MODE --> PARSER_NEW
    PARSER_NEW --> PARSE_DEMO
    PARSE_DEMO --> FIRST_PASS_PARSER
    FIRST_PASS_PARSER --> SECOND_PASS_DECISION
    
    NORMAL --> SECOND_PASS_DECISION
    FORCE_SINGLE --> SINGLE_THREADED
    FORCE_MULTI --> MULTI_THREADED
    
    SECOND_PASS_DECISION --> SINGLE_THREADED
    SECOND_PASS_DECISION --> MULTI_THREADED
    
    SINGLE_THREADED --> COMBINE_OUTPUTS
    MULTI_THREADED --> COMBINE_OUTPUTS
    COMBINE_OUTPUTS --> RM_UNWANTED_TICKS
    RM_UNWANTED_TICKS --> DEMO_OUTPUT
```

**Sources:** [src/parser/src/parse_demo.rs:43-73]()

### DemoOutput Structure

The `DemoOutput` struct represents the complete parsed demo data:

```mermaid
graph LR
    subgraph "DemoOutput Fields"
        DF["df<br/>AHashMap<u32, PropColumn>"]
        GAME_EVENTS["game_events<br/>Vec<GameEvent>"]
        SKINS["skins<br/>Vec<EconItem>"]
        CHAT_MESSAGES["chat_messages<br/>Vec<ChatMessageRecord>"]
        PLAYER_MD["player_md<br/>Vec<PlayerEndMetaData>"]
        PROJECTILES["projectiles<br/>Vec<ProjectileRecord>"]
        VOICE_DATA["voice_data<br/>Vec<CsvcMsgVoiceData>"]
        PROP_CONTROLLER["prop_controller<br/>PropController"]
        DF_PER_PLAYER["df_per_player<br/>AHashMap<u64, AHashMap<u32, PropColumn>>"]
    end
```

**Sources:** [src/parser/src/parse_demo.rs:25-41]()

## Bit Reading Infrastructure

The `Bitreader` struct provides the fundamental bit-level reading capabilities required for parsing CS2's binary demo format:

### Bitreader Architecture

```mermaid
graph TB
    subgraph "Bitreader Components"
        BITREADER["Bitreader<'a>"]
        READER["reader: LittleEndianReader"]
        BITS_LEFT["bits_left: u32"]
        BITS["bits: u64"]
        TOTAL_BITS_LEFT["total_bits_left: u32"]
    end
    
    subgraph "Core Operations"
        REFILL["refill()<br/>Reload bit buffer"]
        PEEK["peek(n)<br/>Look ahead n bits"] 
        CONSUME["consume(n)<br/>Advance n bits"]
        READ_NBITS["read_nbits(n)<br/>Read n bits"]
    end
    
    subgraph "Specialized Reading"
        READ_VARINT["read_varint()<br/>Variable-length integer"]
        READ_UBITVAR["read_u_bit_var()<br/>Optimized variable int"]
        READ_BOOLEAN["read_boolean()<br/>Single bit"]
        READ_BIT_COORD["read_bit_coord()<br/>Coordinate value"]
        READ_N_BYTES["read_n_bytes(n)<br/>Byte sequences"]
    end
    
    BITREADER --> READER
    READER --> REFILL
    REFILL --> PEEK
    PEEK --> CONSUME
    CONSUME --> READ_NBITS
    READ_NBITS --> READ_VARINT
    READ_NBITS --> READ_UBITVAR
    READ_NBITS --> READ_BOOLEAN
    READ_NBITS --> READ_BIT_COORD
    READ_NBITS --> READ_N_BYTES
```

**Sources:** [src/parser/src/first_pass/read_bits.rs:5-213]()

### Critical Performance Methods

The most performance-critical methods are marked with `#[inline(always)]` for zero-cost abstractions:

| Method | Purpose | Optimization |
|--------|---------|-------------|
| `consume()` | Advance bit position | Inlined bit manipulation |
| `peek()` | Look ahead without advancing | Bit masking operation |
| `refill()` | Reload bit buffer from underlying reader | Batch bit loading |
| `read_nbits()` | Core bit reading primitive | Optimized bit extraction |

**Sources:** [src/parser/src/first_pass/read_bits.rs:42-73]()

## Error Handling System

The parser uses a comprehensive error enum `DemoParserError` that covers all possible parsing failure modes:

### Error Categories

```mermaid
graph TB
    subgraph "Data Format Errors"
        MALFORMED["MalformedMessage"]
        OUT_OF_BITS["OutOfBitsError"]
        OUT_OF_BYTES["OutOfBytesError"]
        FAILED_BYTE_READ["FailedByteRead(String)"]
    end
    
    subgraph "Structure Errors"
        CLASS_NOT_FOUND["ClassNotFound"]
        ENTITY_NOT_FOUND["EntityNotFound"]
        STRING_TABLE_NOT_FOUND["StringTableNotFound"]
        FIELD_NO_DECODER["FieldNoDecoder"]
    end
    
    subgraph "Game-Specific Errors"
        UNKNOWN_PROP_NAME["UnknownPropName(String)"]
        UNKNOWN_GAME_EVENT["GameEventUnknownId(String)"]
        UNKNOWN_ENTITY_HANDLE["UnknownEntityHandle(String)"]
        UNKNOWN_PAWN_PREFIX["UnknownPawnPrefix(String)"]
    end
    
    subgraph "System Errors"
        FILE_NOT_FOUND["FileNotFound(String)"]
        DECOMPRESSION_FAILURE["DecompressionFailure(String)"]
        VOICE_DATA_WRITE_ERROR["VoiceDataWriteError(String)"]
        UNK_VOICE_FORMAT["UnkVoiceFormat"]
    end
```

**Sources:** [src/parser/src/first_pass/read_bits.rs:215-252]()

## Threading and Performance Considerations

The parser implements intelligent threading decisions based on the parsing requirements:

### Multi-threading Decision Logic

```mermaid
flowchart TD
    START["parse_demo() entry"]
    CHECK_MODE{"parsing_mode check"}
    CHECK_PROPS{"check_multithreadability()"}
    FORCE_SINGLE{"ForceSingleThreaded?"}
    FORCE_MULTI{"ForceMultiThreaded?"}
    
    SINGLE_THREAD["second_pass_single_threaded()"]
    MULTI_THREAD["second_pass_multi_threaded()"]
    PARALLEL_ITER["fullpacket_offsets.par_iter()"]
    COMBINE["combine_outputs()"]
    
    START --> CHECK_MODE
    CHECK_MODE --> FORCE_SINGLE
    CHECK_MODE --> FORCE_MULTI
    CHECK_MODE --> CHECK_PROPS
    
    FORCE_SINGLE -->|"Yes"| SINGLE_THREAD
    FORCE_MULTI -->|"Yes"| MULTI_THREAD
    CHECK_PROPS -->|"Multithreadable"| MULTI_THREAD
    CHECK_PROPS -->|"Not multithreadable"| SINGLE_THREAD
    
    MULTI_THREAD --> PARALLEL_ITER
    PARALLEL_ITER --> COMBINE
    SINGLE_THREAD --> COMBINE
```

**Sources:** [src/parser/src/parse_demo.rs:64-73](), [src/parser/src/parse_demo.rs:75-100]()

### Memory Management Strategy

The parser uses several memory optimization techniques:

1. **Memory-mapped files** via `memmap2` for zero-copy file access
2. **Rayon parallel iterators** for CPU-efficient parallel processing  
3. **AHashMap** for faster hash table operations than standard library
4. **Bit-level reading** to minimize memory allocations during parsing

**Sources:** [src/parser/Cargo.toml:18](), [src/parser/Cargo.toml:21](), [src/parser/Cargo.toml:10](), [src/parser/Cargo.toml:7]()

---

# Page: Two-Pass Parsing System

# Two-Pass Parsing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parser/src/first_pass/frameparser.rs](src/parser/src/first_pass/frameparser.rs)
- [src/parser/src/first_pass/parser.rs](src/parser/src/first_pass/parser.rs)
- [src/parser/src/first_pass/parser_settings.rs](src/parser/src/first_pass/parser_settings.rs)
- [src/parser/src/first_pass/stringtables.rs](src/parser/src/first_pass/stringtables.rs)
- [src/parser/src/second_pass/other_netmessages.rs](src/parser/src/second_pass/other_netmessages.rs)
- [src/parser/src/second_pass/parser.rs](src/parser/src/second_pass/parser.rs)
- [src/parser/src/second_pass/parser_settings.rs](src/parser/src/second_pass/parser_settings.rs)

</details>



## Purpose and Scope

The two-pass parsing system is the core architecture of demoparser2 that separates structural analysis from data extraction when processing CS2 demo files. This design enables efficient parallel processing and selective data extraction based on user queries.

This document covers the `FirstPassParser` and `SecondPassParser` implementations, their data flow, threading strategies, and configuration systems. For details about the property mapping system that bridges the two passes, see [Property System and Mapping](#2.3). For information about the specific game events processing, see [Game Events Processing](#2.4).

## System Architecture Overview

The two-pass system processes demo files in two distinct phases, with the first pass creating metadata that enables efficient second-pass processing.

```mermaid
graph TB
    subgraph "Input"
        DEMO["Demo File (.dem)"]
        CONFIG["ParserInputs"]
    end
    
    subgraph "First Pass - Structural Analysis"
        FPP["FirstPassParser"]
        SENDTABLES["SendTable Processing"]
        STRINGTABLES["StringTable Processing"] 
        CLASSINFO["Class Info Extraction"]
        FULLPACKETS["FullPacket Offset Discovery"]
    end
    
    subgraph "First Pass Output"
        FPO["FirstPassOutput"]
        BASELINES["Entity Baselines"]
        PROPCONTROLLER["PropController"]
        QFMAPPER["QfMapper"]
        OFFSETS["fullpacket_offsets"]
    end
    
    subgraph "Second Pass - Data Extraction"
        SPP["SecondPassParser"]
        ENTITIES["Entity Processing"]
        EVENTS["Game Event Processing"]
        PROJECTILES["Projectile Tracking"]
        VOICE["Voice Data Extraction"]
    end
    
    subgraph "Output"
        SPO["SecondPassOutput"]
        DATAFRAMES["PropColumn Data"]
        GAMEEVENTS["GameEvent Records"]
        METADATA["Player Metadata"]
    end
    
    DEMO --> FPP
    CONFIG --> FPP
    
    FPP --> SENDTABLES
    FPP --> STRINGTABLES
    FPP --> CLASSINFO
    FPP --> FULLPACKETS
    
    SENDTABLES --> FPO
    STRINGTABLES --> FPO
    CLASSINFO --> FPO
    FULLPACKETS --> FPO
    
    FPO --> BASELINES
    FPO --> PROPCONTROLLER
    FPO --> QFMAPPER
    FPO --> OFFSETS
    
    BASELINES --> SPP
    PROPCONTROLLER --> SPP
    QFMAPPER --> SPP
    OFFSETS --> SPP
    
    SPP --> ENTITIES
    SPP --> EVENTS
    SPP --> PROJECTILES
    SPP --> VOICE
    
    ENTITIES --> SPO
    EVENTS --> SPO
    PROJECTILES --> SPO
    VOICE --> SPO
    
    SPO --> DATAFRAMES
    SPO --> GAMEEVENTS
    SPO --> METADATA
```

**Sources:** [src/parser/src/first_pass/parser_settings.rs:25-88](), [src/parser/src/second_pass/parser_settings.rs:29-80](), [src/parser/src/first_pass/parser.rs:54-70](), [src/parser/src/second_pass/parser.rs:38-57]()

## First Pass: Structural Analysis

The first pass, implemented by `FirstPassParser`, performs structural analysis of the demo file to extract metadata and identify segmentation points for efficient second-pass processing.

### First Pass Components

```mermaid
graph LR
    subgraph "FirstPassParser State"
        SETTINGS["settings: ParserInputs"]
        PTR["ptr: usize"]
        OFFSETS["fullpacket_offsets: Vec<usize>"]
        BASELINES["baselines: AHashMap<u32, Vec<u8>>"]
    end
    
    subgraph "Core Processing Methods"
        PARSEHEADER["parse_header()"]
        PARSESENDTABLE["parse_sendtable_bytes()"]
        PARSECLASSINFO["parse_class_info()"]
        PARSEFULLPACKET["parse_full_packet()"]
    end
    
    subgraph "Output Generation"
        CREATEOUTPUT["create_first_pass_output()"]
        FALLBACK["fallback_if_first_pass_missing_data()"]
    end
    
    SETTINGS --> PARSEHEADER
    SETTINGS --> PARSESENDTABLE
    PTR --> PARSECLASSINFO
    OFFSETS --> PARSEFULLPACKET
    BASELINES --> CREATEOUTPUT
    
    PARSEHEADER --> FALLBACK
    PARSESENDTABLE --> FALLBACK
    PARSECLASSINFO --> FALLBACK
    PARSEFULLPACKET --> FALLBACK
    
    FALLBACK --> CREATEOUTPUT
```

The `FirstPassParser` maintains several key data structures:

- **`fullpacket_offsets`**: File byte offsets where `DemFullPacket` commands occur, used for segmentation
- **`baselines`**: Entity baseline data indexed by class ID
- **`cls_by_id`**: Class definitions with serializers for entity decoding
- **`ge_list`**: Game event definitions for event parsing
- **`stringtable_players`**: Player metadata from userinfo string tables

**Sources:** [src/parser/src/first_pass/parser_settings.rs:45-88](), [src/parser/src/first_pass/parser.rs:80-126]()

### First Pass Data Flow

The first pass processes specific demo commands in sequence:

| Demo Command | Processing Method | Purpose |
|--------------|------------------|---------|
| `DemFileHeader` | `parse_header()` | Extract demo metadata |
| `DemSendTables` | `parse_sendtable_bytes()` | Build entity serializers |
| `DemClassInfo` | `parse_class_info()` | Map class IDs to serializers |
| `DemFullPacket` | `parse_full_packet()` | Extract baselines and offsets |
| `DemSignonPacket` | `parse_packet()` | Process string tables |

**Sources:** [src/parser/src/first_pass/parser.rs:114-122]()

## Second Pass: Data Extraction

The second pass, implemented by `SecondPassParser`, performs detailed data extraction based on the structural information from the first pass and user-specified queries.

### Second Pass Architecture

```mermaid
graph TB
    subgraph "SecondPassParser Core"
        PROPCONTROLLER["prop_controller: &PropController"]
        QFMAPPER["qf_mapper: &QfMapper"]
        CLSBYID["cls_by_id: &Vec<Class>"]
        BASELINES["baselines: AHashMap<u32, Vec<u8>>"]
    end
    
    subgraph "Parsing Logic"
        PARSEPACKET["parse_packet()"]
        PARSEFULLPACKET["parse_full_packet()"]
        PARSEENTITIES["parse_packet_ents()"]
        PARSEGAMEEVENTS["parse_game_event()"]
    end
    
    subgraph "Data Collection"
        ENTITIES["entities: Vec<Option<Entity>>"]
        GAMEEVENTS["game_events: Vec<GameEvent>"]
        OUTPUT["output: AHashMap<u32, PropColumn>"]
        VOICEDATA["voice_data: Vec<CsvcMsgVoiceData>"]
    end
    
    PROPCONTROLLER --> PARSEENTITIES
    QFMAPPER --> PARSEENTITIES
    CLSBYID --> PARSEENTITIES
    BASELINES --> PARSEENTITIES
    
    PARSEPACKET --> PARSEGAMEEVENTS
    PARSEFULLPACKET --> PARSEENTITIES
    
    PARSEENTITIES --> ENTITIES
    PARSEGAMEEVENTS --> GAMEEVENTS
    PARSEENTITIES --> OUTPUT
    PARSEPACKET --> VOICEDATA
```

**Sources:** [src/parser/src/second_pass/parser_settings.rs:29-80](), [src/parser/src/second_pass/parser.rs:58-96]()

### Second Pass Configuration

The second pass behavior is controlled by several configuration flags:

| Setting | Type | Purpose |
|---------|------|---------|
| `parse_entities` | `bool` | Enable entity state parsing |
| `parse_projectiles` | `bool` | Track projectile movements |
| `parse_grenades` | `bool` | Track grenade trajectories |
| `wanted_events` | `Vec<String>` | Filter specific game events |
| `wanted_players` | `AHashSet<u64>` | Filter specific player SteamIDs |
| `wanted_ticks` | `AHashSet<i32>` | Filter specific game ticks |

**Sources:** [src/parser/src/second_pass/parser_settings.rs:70-78]()

## Threading Strategies

The system supports both single-threaded and multi-threaded parsing modes, determined by the properties being parsed and available system resources.

### Multi-Threading Architecture

```mermaid
graph TB
    subgraph "Thread Coordination"
        FRAMEPARSER["FrameParser"]
        SENDER["Sender<StartEndOffset>"]
        RECEIVER["Receiver<StartEndOffset>"]
    end
    
    subgraph "File Segmentation"
        SPLITFILE["split_file_into_n_chunks()"]
        FINDFRAME["try_find_beginning_of_a_frame()"]
        PARSEGMENT["parse_segment()"]
    end
    
    subgraph "Thread Pool"
        T1["Thread 1<br/>SecondPassParser"]
        T2["Thread 2<br/>SecondPassParser"] 
        T3["Thread 3<br/>SecondPassParser"]
        TN["Thread N<br/>SecondPassParser"]
    end
    
    subgraph "Output Aggregation"
        COLLECT["collect_results()"]
        MERGE["merge_outputs()"]
    end
    
    FRAMEPARSER --> SPLITFILE
    SPLITFILE --> FINDFRAME
    FINDFRAME --> SENDER
    SENDER --> RECEIVER
    
    RECEIVER --> T1
    RECEIVER --> T2
    RECEIVER --> T3
    RECEIVER --> TN
    
    T1 --> COLLECT
    T2 --> COLLECT
    T3 --> COLLECT
    TN --> COLLECT
    
    COLLECT --> MERGE
```

The `FrameParser` identifies `FullPacket` boundaries that serve as natural segmentation points, ensuring each thread processes complete game state snapshots.

**Sources:** [src/parser/src/first_pass/frameparser.rs:129-159](), [src/parser/src/first_pass/frameparser.rs:161-213]()

### Threading Compatibility

Certain properties are not compatible with multi-threading due to state dependencies:

```rust
// Properties that require single-threaded processing
const NON_MULTITHREADABLE_PROPS = [
    "inventory",
    "usercmd", 
    "buttons",
    "velocity" // calculated properties
];
```

The `check_multithreadability()` function determines the appropriate threading mode based on requested properties.

**Sources:** [src/parser/src/first_pass/parser_settings.rs:157-164]()

## Data Flow Between Passes

The connection between passes is managed through the `FirstPassOutput` structure, which contains all metadata needed for second-pass processing.

### FirstPassOutput Structure

```mermaid
graph LR
    subgraph "FirstPassOutput"
        SETTINGS["settings: &ParserInputs"]
        BASELINES["baselines: AHashMap<u32, Vec<u8>>"]
        PROPCONTROLLER["prop_controller: &PropController"]
        CLSBYID["cls_by_id: &Vec<Class>"]
        QFMAP["qfmap: &QfMapper"]
        GELIST["ge_list: &AHashMap<i32, DescriptorT>"]
        OFFSETS["fullpacket_offsets: Vec<usize>"]
        STRINGTABLES["string_tables: Vec<StringTable>"]
        PLAYERS["stringtable_players: BTreeMap<i32, UserInfo>"]
    end
    
    subgraph "SecondPassParser Constructor"
        NEW["SecondPassParser::new()"]
        FIELDS["Initialize parser fields"]
        READY["Ready for parsing"]
    end
    
    SETTINGS --> NEW
    BASELINES --> NEW
    PROPCONTROLLER --> NEW
    CLSBYID --> NEW
    QFMAP --> NEW
    GELIST --> NEW
    OFFSETS --> FIELDS
    STRINGTABLES --> FIELDS
    PLAYERS --> FIELDS
    
    NEW --> FIELDS
    FIELDS --> READY
```

**Sources:** [src/parser/src/first_pass/parser.rs:54-70](), [src/parser/src/second_pass/parser_settings.rs:153-223]()

## Parser Settings and Configuration

The parsing behavior is controlled through the `ParserInputs` configuration structure, which specifies what data to extract and how to process it.

### ParserInputs Configuration

| Field | Type | Purpose |
|-------|------|---------|
| `wanted_player_props` | `Vec<String>` | Player properties to extract |
| `wanted_other_props` | `Vec<String>` | Non-player entity properties |
| `wanted_events` | `Vec<String>` | Game events to capture |
| `wanted_players` | `Vec<u64>` | Filter by SteamID |
| `wanted_ticks` | `Vec<i32>` | Filter by game tick |
| `parse_ents` | `bool` | Enable entity parsing |
| `parse_projectiles` | `bool` | Track projectiles |
| `parse_grenades` | `bool` | Track grenades |

**Sources:** [src/parser/src/first_pass/parser_settings.rs:26-43]()

### Property Name Resolution

The system supports user-friendly property names that are resolved to internal names:

```rust
// Example: "X" -> "m_vecOrigin.x"
// Example: "health" -> "m_iHealth"
```

This resolution is handled by the `rm_user_friendly_names()` function and stored in the `real_name_to_og_name` mapping.

**Sources:** [src/parser/src/first_pass/parser_settings.rs:166-177]()

---

# Page: Property System and Mapping

# Property System and Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parser/src/first_pass/prop_controller.rs](src/parser/src/first_pass/prop_controller.rs)
- [src/parser/src/maps.rs](src/parser/src/maps.rs)

</details>



The Property System and Mapping is responsible for managing the complex relationship between CS2's internal game properties and the parser's standardized property representation. This system handles property identification, categorization, ID assignment, and provides user-friendly mappings for the thousands of game state fields available in CS2 demo files.

For information about how properties are decoded and serialized, see [Sendtables and Field Serialization](#2.5). For details on how parsed properties are collected and organized into output data structures, see [Game Events Processing](#2.4).

## Core Components

The property system is built around several key components that work together to manage property metadata and mappings.

### PropController

The `PropController` struct serves as the central orchestrator for all property-related operations. It maintains comprehensive mappings between property names, internal IDs, and metadata required for parsing.

```mermaid
graph TB
    subgraph PropController["PropController"]
        ID["id: u32<br/>Next available ID"]
        PLAYER_PROPS["wanted_player_props: Vec&lt;String&gt;<br/>User-requested player properties"]
        OTHER_PROPS["wanted_other_props: Vec&lt;String&gt;<br/>User-requested non-player properties"] 
        PROP_INFOS["prop_infos: Vec&lt;PropInfo&gt;<br/>Metadata for all properties"]
        NAME_TO_ID["name_to_id: AHashMap&lt;String, u32&gt;<br/>Property name → ID mapping"]
        ID_TO_NAME["id_to_name: AHashMap&lt;u32, String&gt;<br/>ID → property name mapping"]
        SPECIAL_IDS["special_ids: SpecialIDs<br/>Fast access to important properties"]
        REAL_TO_OG["real_name_to_og_name: AHashMap&lt;String, String&gt;<br/>Internal name → friendly name mapping"]
        PATH_TO_NAME["path_to_name: AHashMap&lt;[i32; 7], String&gt;<br/>Field path → property name mapping"]
        PROP_STATES["wanted_prop_states: AHashMap&lt;String, Variant&gt;<br/>Property state filters"]
    end
    
    subgraph PropInfo["PropInfo Structure"]
        PROP_ID["id: u32"]
        PROP_TYPE["prop_type: PropType"]
        PROP_NAME["prop_name: String"]
        FRIENDLY_NAME["prop_friendly_name: String"]
        IS_PLAYER["is_player_prop: bool"]
    end
    
    PROP_INFOS --> PropInfo
```

**Sources:** [src/parser/src/first_pass/prop_controller.rs:95-113]()

### Property Classification System

Properties are categorized using the `PropType` enum, which determines how properties are processed and where they appear in the output data structure.

```mermaid
graph LR
    subgraph PropertyTypes["PropType Categories"]
        PLAYER["Player<br/>Player state data"]
        CONTROLLER["Controller<br/>Player metadata"]
        WEAPON["Weapon<br/>Weapon properties"]  
        TEAM["Team<br/>Team information"]
        RULES["Rules<br/>Game rules state"]
        BUTTON["Button<br/>Input states"]
        CUSTOM["Custom<br/>Computed properties"]
        GAMETIME["GameTime<br/>Timing information"]
        TICK["Tick<br/>Tick numbers"]
        NAME["Name<br/>Player names"]
        STEAMID["Steamid<br/>Steam identifiers"]
    end
    
    subgraph Examples["Example Properties"]
        PLAYER_EX["'CCSPlayerPawn.m_iHealth'<br/>'CCSPlayerPawn.m_vecOrigin'"]
        CONTROLLER_EX["'CCSPlayerController.m_iScore'<br/>'CCSPlayerController.m_steamID'"]
        WEAPON_EX["'m_iClip1'<br/>'m_iItemDefinitionIndex'"]
        BUTTON_EX["'FIRE'<br/>'RELOAD'<br/>'FORWARD'"]
        CUSTOM_EX["'X', 'Y', 'Z'<br/>'velocity'<br/>'is_alive'"]
    end
    
    PLAYER --> PLAYER_EX
    CONTROLLER --> CONTROLLER_EX  
    WEAPON --> WEAPON_EX
    BUTTON --> BUTTON_EX
    CUSTOM --> CUSTOM_EX
```

**Sources:** [src/parser/src/maps.rs:229-843](), [src/parser/src/first_pass/prop_controller.rs:381-396]()

## Property ID Management

The system assigns unique IDs to properties using a base ID system with reserved ranges for different property categories.

### ID Assignment Strategy

```mermaid
graph TB
    subgraph IDRanges["ID Ranges"]
        NORMAL["NORMAL_PROP_BASEID: 1000<br/>Standard properties"]
        BUTTONS["BUTTONS_BASEID: 100000<br/>Button input states"]
        CUSTOM["CUSTOM_PLAYER_PROP_IDS<br/>100000000+ range<br/>Special computed properties"]
        WEAPONS["MY_WEAPONS_OFFSET: 500000<br/>Weapon collections"]
        GRENADES["GRENADE_*: 100100000+<br/>Projectile properties"]
    end
    
    subgraph Assignment["ID Assignment Process"]
        CHECK["Check if property<br/>already has ID"]
        REUSE["Reuse existing ID<br/>(e.g., weapon props)"]
        ASSIGN["Assign new sequential ID"]
        SPECIAL["Handle special cases<br/>(weapons, purchases, etc.)"]
    end
    
    CHECK --> REUSE
    CHECK --> ASSIGN
    ASSIGN --> SPECIAL
    
    subgraph Constants["Key Constants"]
        CONST1["ENTITY_ID_ID: 100000003"]
        CONST2["VELOCITY_X_ID: 100000004"]
        CONST3["WEAPON_SKIN_ID: 10000000"]
        CONST4["USERCMD_VIEWANGLE_X: 100000022"]
    end
```

**Sources:** [src/parser/src/first_pass/prop_controller.rs:12-94](), [src/parser/src/first_pass/prop_controller.rs:351-369]()

## Mapping Systems

The property system includes several comprehensive mapping tables to translate between different property representations.

### Core Mapping Tables

| Mapping Table | Purpose | Example |
|---------------|---------|---------|
| `FRIENDLY_NAMES_MAPPING` | Internal names → User-friendly names | `"CCSPlayerPawn.m_iHealth"` → `"health"` |
| `TYPEHM` | Property names → PropType classification | `"CCSPlayerPawn.m_iHealth"` → `PropType::Player` |
| `BUTTONMAP` | Button names → Bit flag values | `"FIRE"` → `1 << 0` |
| `ROUND_WIN_REASON` | Win reason IDs → Human-readable text | `1` → `"bomb_exploded"` |
| `HIT_GROUP` | Hit group IDs → Body part names | `1` → `"head"` |
| `BASETYPE_DECODERS` | Data types → Decoder implementations | `"bool"` → `BooleanDecoder` |

**Sources:** [src/parser/src/maps.rs:21-166](), [src/parser/src/maps.rs:845-1147]()

### Decoder Mapping System

The system maps CS2's primitive data types to appropriate decoder implementations for parsing binary data.

```mermaid
graph LR
    subgraph BaseTypes["Base Data Types"]
        BOOL["bool"]
        INT32["int32"]
        UINT64["uint64"]
        STRING["CUtlString"]
        VECTOR["Vector"]
        QUATERNION["Quaternion"]
    end
    
    subgraph Decoders["Decoder Types"] 
        BOOL_DEC["BooleanDecoder"]
        SIGNED_DEC["SignedDecoder"]
        UNSIGNED64_DEC["Unsigned64Decoder"]
        STRING_DEC["StringDecoder"] 
        NOSCALE_DEC["NoscaleDecoder"]
        COMPONENT_DEC["ComponentDecoder"]
    end
    
    BOOL --> BOOL_DEC
    INT32 --> SIGNED_DEC
    UINT64 --> UNSIGNED64_DEC
    STRING --> STRING_DEC
    VECTOR --> NOSCALE_DEC
    QUATERNION --> NOSCALE_DEC
```

**Sources:** [src/parser/src/maps.rs:84-137](), [src/parser/src/maps.rs:143-166]()

## Custom Properties and Special Cases

The system handles computed properties and special cases that require custom processing logic beyond standard property parsing.

### Custom Property Categories

```mermaid
flowchart TD
    subgraph CustomProps["Custom Properties"]
        COORDINATES["Position Coordinates<br/>'X', 'Y', 'Z'<br/>Computed from cell + offset"]
        VELOCITY["Velocity Calculations<br/>'velocity', 'velocity_X', 'velocity_Y', 'velocity_Z'<br/>Derived from movement data"]
        WEAPON_INFO["Weapon Information<br/>'weapon_name', 'weapon_skin'<br/>'active_weapon_original_owner'"]
        INVENTORY["Inventory Data<br/>'inventory', 'inventory_as_ids'<br/>'inventory_as_bitmask'"]
        STATUS["Player Status<br/>'is_alive', 'is_airborne'<br/>Computed from game state"]
        USERCMD["User Commands<br/>'usercmd_viewangle_x', 'usercmd_mouse_dx'<br/>Player input data"]
    end
    
    subgraph SpecialHandling["Special ID Handling"]
        WEAPONS_OFFSET["MY_WEAPONS_OFFSET<br/>Weapon collections"]
        PURCHASE_TRACKING["ITEM_PURCHASE_*<br/>Purchase tracking"]
        SKIN_IDS["WEAPON_SKIN_ID<br/>GLOVE_PAINT_ID<br/>Cosmetic properties"]
    end
    
    CustomProps --> SpecialHandling
```

**Sources:** [src/parser/src/maps.rs:183-227](), [src/parser/src/first_pass/prop_controller.rs:463-488]()

### Weapon and Grenade Property Normalization

The system normalizes weapon and grenade properties by stripping class-specific prefixes to create unified property names.

```mermaid
graph TB
    subgraph WeaponNormalization["Weapon Property Normalization"]
        AK47["CAK47.m_iClip1"]
        SCAR["CWeaponSCAR20.m_iClip1"] 
        AWP["CWeaponAWP.m_iClip1"]
        NORMALIZED["m_iClip1<br/>(Same ID for all)"]
        
        AK47 --> NORMALIZED
        SCAR --> NORMALIZED  
        AWP --> NORMALIZED
    end
    
    subgraph GrenadeNormalization["Grenade Property Normalization"]
        SMOKE_GRENADE["CSmokeGrenadeProjectile.CBodyComponentBaseAnimGraph.m_vecX"]
        HE_GRENADE["CHEGrenadeProjectile.CBodyComponentBaseAnimGraph.m_vecX"]
        FLASH_GRENADE["CFlashbangProjectile.CBodyComponentBaseAnimGraph.m_vecX"]
        GRENADE_NORMALIZED["CBodyComponentBaseAnimGraph.m_vecX<br/>(Same ID for all)"]
        
        SMOKE_GRENADE --> GRENADE_NORMALIZED
        HE_GRENADE --> GRENADE_NORMALIZED
        FLASH_GRENADE --> GRENADE_NORMALIZED
    end
```

**Sources:** [src/parser/src/first_pass/prop_controller.rs:587-612](), [src/parser/src/first_pass/prop_controller.rs:374-380]()

## Property State Management

The system supports filtering properties based on specific state values, allowing users to collect data only when certain conditions are met.

### State Filtering System

```mermaid
graph LR
    subgraph StateFiltering["Property State Filtering"]
        WANTED_STATES["wanted_prop_states<br/>AHashMap&lt;String, Variant&gt;<br/>Property → Required value"]
        STATE_INFOS["wanted_prop_state_infos<br/>Vec&lt;WantedPropStateInfo&gt;<br/>Metadata for filtered properties"]
        VARIANTS["Variant Types<br/>I32, F32, Bool, String<br/>Supported filter values"]
    end
    
    subgraph Examples["Filtering Examples"]
        TEAM_FILTER["'team_num' == 2<br/>Only CT team players"]
        ALIVE_FILTER["'is_alive' == true<br/>Only living players"]
        WEAPON_FILTER["'active_weapon' == 'ak47'<br/>Only AK-47 users"]
    end
    
    WANTED_STATES --> Examples
    STATE_INFOS --> Examples
```

**Sources:** [src/parser/src/first_pass/prop_controller.rs:110-112](), [src/parser/src/first_pass/prop_controller.rs:124-128](), [src/parser/src/first_pass/prop_controller.rs:180-194]()

### Multi-threading Considerations

Certain properties cannot be parsed in parallel due to state dependencies or complex processing requirements.

```mermaid
graph TB
    subgraph NonMultithreadable["Non-Multithreadable Properties"]
        DAMAGE["Damage tracking properties<br/>m_iDamage, m_iUtilityDamage"]
        MOVEMENT["Movement state properties<br/>m_flFallVelocity, m_bDucked"]
        TIMING["Time-dependent properties<br/>m_flLastDuckTime, m_flNextAttack"]
        AMMO["Ammo tracking<br/>m_pReserveAmmo"]
    end
    
    subgraph ThreadingStrategy["Threading Strategy"]
        SEQUENTIAL["Sequential Processing<br/>for complex state properties"]
        PARALLEL["Parallel Processing<br/>for independent properties"]
    end
    
    NonMultithreadable --> SEQUENTIAL
    SEQUENTIAL -.-> PARALLEL
```

**Sources:** [src/parser/src/maps.rs:1156-1174]()

The Property System and Mapping provides the foundation for demoparser2's ability to handle CS2's complex game state representation while presenting a clean, user-friendly interface for accessing thousands of different game properties. Through its comprehensive mapping tables, ID management system, and flexible property classification, it enables efficient parsing and organization of demo file data across multiple language bindings.

---

# Page: Game Events Processing

# Game Events Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parser/src/second_pass/entities.rs](src/parser/src/second_pass/entities.rs)
- [src/parser/src/second_pass/game_events.rs](src/parser/src/second_pass/game_events.rs)
- [src/parser/src/second_pass/variants.rs](src/parser/src/second_pass/variants.rs)

</details>



The Game Events Processing system handles the parsing, enrichment, and generation of Counter-Strike 2 game events from demo files. This system converts raw protobuf game event messages into structured data with additional contextual information derived from entity states and player metadata.

For information about the underlying entity system that provides contextual data, see [Property System and Mapping](#2.3). For details about the two-pass parsing architecture, see [Two-Pass Parsing System](#2.2).

## Event Processing Pipeline

The game events processing follows a structured pipeline that transforms raw protobuf messages into enriched event records:

```mermaid
graph TB
    subgraph "Input Processing"
        PROTO[CsvcMsgGameEvent<br/>Raw protobuf message]
        CONFIG[wanted_events<br/>User configuration]
    end
    
    subgraph "Core Event Processing"
        DECODE[parse_event<br/>SecondPassParser]
        FILTER[Event Filtering<br/>wanted_events check]
        EXTRACT[Field Extraction<br/>parse_key function]
    end
    
    subgraph "Event Enrichment"
        EXTRA[find_extra<br/>Add contextual fields]
        PLAYER[Player Resolution<br/>find_user_by_userid]
        PROPS[Property Lookup<br/>find_extra_props_events]
        CLEANUP[cleanups<br/>Field normalization]
    end
    
    subgraph "Custom Event Generation"
        LISTEN[listen_for_events<br/>Entity property monitoring]
        ROUND[Round Events<br/>round_end, round_start]
        PURCHASE[Purchase Events<br/>item_purchase, item_sold]
        CHAT[Chat Events<br/>chat_message, server_message]
    end
    
    subgraph "Output"
        GAMEEVENT[GameEvent<br/>Structured event record]
        COLLECTION[game_events<br/>Event collection]
    end
    
    PROTO --> DECODE
    CONFIG --> FILTER
    DECODE --> FILTER
    FILTER --> EXTRACT
    EXTRACT --> EXTRA
    EXTRA --> PLAYER
    EXTRA --> PROPS
    PROPS --> CLEANUP
    CLEANUP --> GAMEEVENT
    
    LISTEN --> ROUND
    LISTEN --> PURCHASE
    ROUND --> COLLECTION
    PURCHASE --> COLLECTION
    CHAT --> COLLECTION
    GAMEEVENT --> COLLECTION
    
    style DECODE fill:#e3f2fd
    style EXTRA fill:#f3e5f5
    style LISTEN fill:#e8f5e8
```

**Sources**: [src/parser/src/second_pass/game_events.rs:72-131](), [src/parser/src/second_pass/game_events.rs:195-253]()

## Core Data Structures

The event processing system uses several key data structures to represent and manage game events:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `GameEvent` | Complete event record | `name`, `fields`, `tick` |
| `EventField` | Individual event field | `name`, `data: Option<Variant>` |
| `Variant` | Type-safe event values | `String`, `I32`, `F32`, `Bool`, `U64` |
| `GameEventInfo` | Internal event markers | `RoundEnd`, `WeaponCreateDefIdx`, etc. |

The `GameEvent` structure serves as the primary container for processed events:

```mermaid
graph LR
    subgraph "GameEvent Structure"
        GE[GameEvent]
        NAME[name: String<br/>"player_death"]
        TICK[tick: i32<br/>Current game tick]
        FIELDS[fields: Vec&lt;EventField&gt;<br/>Event data]
    end
    
    subgraph "EventField Components"
        EF[EventField]
        FNAME[name: String<br/>"user_name"]
        DATA[data: Option&lt;Variant&gt;<br/>Typed value]
    end
    
    subgraph "Variant Types"
        VAR[Variant]
        STR[String<br/>Player names, reasons]
        NUM[I32/F32/U32<br/>Numeric values]
        BOOL[Bool<br/>Boolean flags]
        VEC[VecXYZ<br/>3D coordinates]
    end
    
    GE --> NAME
    GE --> TICK
    GE --> FIELDS
    FIELDS --> EF
    EF --> FNAME
    EF --> DATA
    DATA --> VAR
    VAR --> STR
    VAR --> NUM
    VAR --> BOOL
    VAR --> VEC
```

**Sources**: [src/parser/src/second_pass/game_events.rs:1122-1132](), [src/parser/src/second_pass/game_events.rs:1123-1126](), [src/parser/src/second_pass/variants.rs:10-26]()

## Event Enrichment System

The event enrichment system adds contextual information to raw game events by resolving player references and adding relevant entity properties:

### Player Resolution Process

```mermaid
graph TB
    subgraph "Player ID Resolution"
        USERID[userid<br/>Event field]
        ENTITYID[entityid<br/>Alternative field]
        PAWN[userid_pawn<br/>Pawn handle]
    end
    
    subgraph "Resolution Methods"
        FIND_USER[find_user_by_userid<br/>StringTable lookup]
        ENTITY_FROM_USERID[entity_id_from_userid<br/>Cross-reference]
        PAWN_TO_ENTITY[entity_id_from_user_pawn<br/>Handle conversion]
    end
    
    subgraph "Player Data Enrichment"
        NAME[create_player_name_field<br/>Player name]
        STEAMID[create_player_steamid_field<br/>Steam ID]
        PROPS_LOOKUP[find_extra_props_events<br/>Entity properties]
    end
    
    subgraph "Contextual Data"
        METADATA[Player metadata<br/>Name, SteamID, team]
        GAMESTATE[Game state properties<br/>Health, position, weapons]
        TEAMDATA[Team properties<br/>Score, economy]
    end
    
    USERID --> FIND_USER
    ENTITYID --> ENTITY_FROM_USERID
    PAWN --> PAWN_TO_ENTITY
    
    FIND_USER --> NAME
    ENTITY_FROM_USERID --> NAME
    PAWN_TO_ENTITY --> NAME
    
    NAME --> METADATA
    STEAMID --> METADATA
    PROPS_LOOKUP --> GAMESTATE
    PROPS_LOOKUP --> TEAMDATA
    
    style FIND_USER fill:#e3f2fd
    style PROPS_LOOKUP fill:#f3e5f5
```

**Sources**: [src/parser/src/second_pass/game_events.rs:161-194](), [src/parser/src/second_pass/game_events.rs:231-248](), [src/parser/src/second_pass/game_events.rs:357-398]()

### Property Integration

The enrichment system integrates with the property controller to add relevant entity properties to events:

| Property Type | Source Entity | Added Fields |
|---------------|---------------|--------------|
| Player Props | Player entities | Position, health, weapons, money |
| Team Props | Team entities | Score, economy, timeouts |
| Rules Props | Rules entity | Round number, game phase |
| Game Time | Net tick | Current game time |

**Sources**: [src/parser/src/second_pass/game_events.rs:296-311](), [src/parser/src/second_pass/game_events.rs:313-355]()

## Custom Event Generation

The system generates custom events by monitoring entity property changes and combining related game state updates:

### Property Change Monitoring

```mermaid
graph LR
    subgraph "Entity Updates"
        ENT[Entity<br/>Property changes]
        FIELD[Field<br/>Updated property]
        RESULT[Variant<br/>New value]
    end
    
    subgraph "Event Detection"
        LISTEN[listen_for_events<br/>Property monitoring]
        ROUND_END[round_end_count<br/>Round completion]
        PURCHASE[ITEM_PURCHASE_*<br/>Purchase properties]
        FREEZE[round_start_count<br/>Freeze period]
    end
    
    subgraph "Custom Events"
        RE[round_end<br/>Round completion]
        RS[round_start<br/>Round beginning]
        IP[item_purchase<br/>Weapon purchase]
        IS[item_sold<br/>Item disposal]
        ME[cs_win_panel_match<br/>Match end]
    end
    
    ENT --> LISTEN
    FIELD --> LISTEN
    RESULT --> LISTEN
    
    LISTEN --> ROUND_END
    LISTEN --> PURCHASE
    LISTEN --> FREEZE
    
    ROUND_END --> RE
    PURCHASE --> IP
    PURCHASE --> IS
    FREEZE --> RS
    FREEZE --> ME
```

**Sources**: [src/parser/src/second_pass/game_events.rs:1039-1093](), [src/parser/src/second_pass/game_events.rs:510-526]()

### Purchase Event Processing

The purchase event system combines multiple property updates to create comprehensive item purchase records:

```mermaid
graph TB
    subgraph "Purchase Property Updates"
        DEF_IDX[ITEM_PURCHASE_DEF_IDX<br/>Weapon definition]
        COST[ITEM_PURCHASE_COST<br/>Purchase cost]
        HANDLE[ITEM_PURCHASE_HANDLE<br/>Entity handle]
        COUNT[ITEM_PURCHASE_COUNT<br/>Inventory count]
    end
    
    subgraph "Event Combination"
        COMBINE[combine_purchase_events<br/>Group related updates]
        SEQUENCE[Sequential matching<br/>DefIdx + Cost + Handle]
    end
    
    subgraph "Purchase Event"
        PE[PurchaseEvent]
        WEAPON_NAME[Weapon name<br/>From WEAPINDICIES]
        PLAYER_INFO[Player metadata<br/>Name, SteamID]
        SKIN_DATA[Weapon details<br/>Float, skin, stickers]
        BUY_ZONE[Buy zone validation<br/>in_buy_zone check]
    end
    
    DEF_IDX --> COMBINE
    COST --> COMBINE
    HANDLE --> COMBINE
    COUNT --> COMBINE
    
    COMBINE --> SEQUENCE
    SEQUENCE --> PE
    
    PE --> WEAPON_NAME
    PE --> PLAYER_INFO
    PE --> SKIN_DATA
    PE --> BUY_ZONE
    
    style COMBINE fill:#e3f2fd
    style PE fill:#e8f5e8
```

**Sources**: [src/parser/src/second_pass/game_events.rs:585-663](), [src/parser/src/second_pass/game_events.rs:664-751](), [src/parser/src/second_pass/game_events.rs:1113-1120]()

## Event Filtering and Configuration

The system provides flexible event filtering based on user configuration:

| Filter Type | Configuration | Behavior |
|-------------|---------------|----------|
| Wanted Events | `wanted_events` list | Only process specified events |
| All Events | `"all"` keyword | Process all available events |
| Removed Events | `REMOVEDEVENTS` list | Skip specified event types |
| Internal Fields | `INTERNALEVENTFIELDS` | Remove technical fields from output |

The filtering process occurs at multiple stages:
1. Early filtering during event decoding
2. Event name validation against wanted list
3. Internal field removal before output
4. Custom event generation based on configuration

**Sources**: [src/parser/src/second_pass/game_events.rs:73-96](), [src/parser/src/second_pass/game_events.rs:33-42](), [src/parser/src/second_pass/game_events.rs:64-66](), [src/parser/src/second_pass/game_events.rs:121]()

---

# Page: Sendtables and Field Serialization

# Sendtables and Field Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parser/src/first_pass/sendtables.rs](src/parser/src/first_pass/sendtables.rs)

</details>



This document covers the sendtable processing system that handles field definitions and data structure mapping during the first pass of demo parsing. Sendtables define how game entity data fields are structured, typed, and decoded from the binary demo format. This system creates the field hierarchies and decoder mappings that enable efficient data extraction during the second pass.

For information about how these fields are used during data extraction, see [Property System and Mapping](#2.3). For details on the overall parsing architecture, see [Two-Pass Parsing System](#2.2).

## Sendtable Processing Overview

The sendtable system processes `CsvcMsgFlattenedSerializer` protobuf messages to create structured field definitions. The main entry point `parse_sendtable()` coordinates this process and produces three key outputs: serializer definitions, quantalized float mappings, and an initialized property controller.

```mermaid
graph TB
    subgraph "Input Processing"
        PROTO[CsvcMsgFlattenedSerializer] --> BITREADER[Bitreader]
        BITREADER --> DECODE[Message Decode]
    end
    
    subgraph "Field Generation"
        DECODE --> CREATEFIELDS[create_fields]
        CREATEFIELDS --> GENFIELD[generate_field_data]
        CREATEFIELDS --> GENSER[generate_serializer]
        GENFIELD --> DECODER[Decoder Assignment]
        GENSER --> FIELDPATHS[Field Path Creation]
    end
    
    subgraph "Output Structures"
        DECODER --> SERIALIZERS[AHashMap<String, Serializer>]
        DECODER --> QFMAPPER[QfMapper]
        FIELDPATHS --> PROPCONTROLLER[PropController]
    end
    
    subgraph "Field Categories"
        GENFIELD --> VALUE[ValueField]
        GENFIELD --> ARRAY[ArrayField]
        GENFIELD --> VECTOR[VectorField]
        GENFIELD --> POINTER[PointerField]
        GENFIELD --> SER[SerializerField]
    end
    
    VALUE --> SERIALIZERS
    ARRAY --> SERIALIZERS
    VECTOR --> SERIALIZERS
    POINTER --> SERIALIZERS
    SER --> SERIALIZERS
```

**Sources:** [src/parser/src/first_pass/sendtables.rs:76-114]()

## Field Type System

The system uses a hierarchical field type system represented by the `Field` enum. Each field type serves a specific purpose in representing game data structures and requires different decoding approaches.

| Field Type | Purpose | Example Use Case |
|------------|---------|------------------|
| `ValueField` | Simple data values | Player health, ammunition count |
| `ArrayField` | Fixed-size arrays | Weapon loadout arrays |
| `VectorField` | Dynamic collections | Player inventory lists |
| `PointerField` | Referenced objects | Player controller references |
| `SerializerField` | Nested structures | Complex game objects |

```mermaid
graph LR
    subgraph "ConstructorField Processing"
        MSG[ProtoFlattenedSerializerFieldT] --> PARSE[field_from_msg]
        PARSE --> CATEGORY[find_category]
        CATEGORY --> DECODER[find_decoder]
    end
    
    subgraph "Field Categories"
        CATEGORY --> POINTER[is_pointer]
        CATEGORY --> VECTOR[is_vector]
        CATEGORY --> ARRAY[is_array]
        CATEGORY --> VALUE[FieldCategory::Value]
    end
    
    subgraph "Field Creation"
        POINTER --> PFIELD[PointerField::new]
        VECTOR --> VFIELD[VectorField::new]
        ARRAY --> AFIELD[ArrayField::new]
        VALUE --> VALUEFIELD[ValueField::new]
        DECODER --> CREATEFIELD[create_field]
    end
    
    PFIELD --> FIELD[Field enum]
    VFIELD --> FIELD
    AFIELD --> FIELD
    VALUEFIELD --> FIELD
```

**Sources:** [src/parser/src/first_pass/sendtables.rs:48-54](), [src/parser/src/first_pass/sendtables.rs:240-248](), [src/parser/src/first_pass/sendtables.rs:679-715]()

## Decoder Assignment Process

The decoder assignment process maps field metadata to appropriate binary data decoders. The `find_decoder()` method analyzes field properties including base type, encoder settings, bit counts, and value ranges to select the optimal decoder.

```mermaid
graph TB
    subgraph "Decoder Selection Logic"
        FIELD[ConstructorField] --> BASETYPE{Base Type Check}
        BASETYPE -->|"float32"| FLOATDEC[find_float_decoder]
        BASETYPE -->|"Vector"| VECTORDEC[find_vector_type]
        BASETYPE -->|"QAngle"| QANGLEDEC[find_qangle_decoder]
        BASETYPE -->|"uint64"| UINTDEC[find_uint_decoder]
        BASETYPE -->|Other| BASETYPEMAP[BASETYPE_DECODERS map]
    end
    
    subgraph "Float Decoder Logic"
        FLOATDEC --> ENCODER{Encoder Type}
        ENCODER -->|"coord"| COORDDEC[FloatCoordDecoder]
        ENCODER -->|Other| BITCHECK{Bit Count}
        BITCHECK -->|"<= 0 or >= 32"| NOSCALE[NoscaleDecoder]
        BITCHECK -->|"1-31"| QUANTFLOAT[QuantalizedFloatDecoder]
    end
    
    subgraph "Special Cases"
        FIELD --> VARNAME{Variable Name}
        VARNAME -->|"m_iClip1"| AMMO[AmmoDecoder]
        VARNAME -->|"m_PredFloatVariables"| NOSCALESPEC[NoscaleDecoder]
        VARNAME -->|"m_pGameModeRules"| GAMEMODE[GameModeRulesDecoder]
    end
    
    QUANTFLOAT --> QFMAPPER[QfMapper update]
```

**Sources:** [src/parser/src/first_pass/sendtables.rs:602-677](), [src/parser/src/first_pass/sendtables.rs:225-235]()

## Serializer Generation

The `generate_serializer()` function creates `Serializer` instances from protobuf data. Each serializer represents a game entity class and contains an ordered collection of fields that define the entity's data structure.

### Serializer Filtering

The system applies filtering during serializer creation to focus on relevant game entities:

```rust
// Entity types that get processed for property extraction
if ser.name.contains("Player")
    || ser.name.contains("Controller") 
    || ser.name.contains("Team")
    || ser.name.contains("Weapon")
    // ... additional entity types
```

This filtering ensures that only serializers containing game-relevant data participate in property path generation and contribute to the final parsed output.

**Sources:** [src/parser/src/first_pass/sendtables.rs:164-206](), [src/parser/src/first_pass/sendtables.rs:135-156]()

## Field Path Navigation

The system provides field navigation capabilities through the `get_inner()` and `find_field()` functions. These enable traversal of nested field structures using path-based addressing.

```mermaid
graph LR
    subgraph "Field Navigation"
        FIELDPATH[FieldPath] --> FINDFIELD[find_field]
        FINDFIELD --> ROOTFIELD[Root Field Access]
        ROOTFIELD --> GETINNER[get_inner recursion]
    end
    
    subgraph "Recursive Traversal"
        GETINNER --> DEPTH1[Path depth 1]
        GETINNER --> DEPTH2[Path depth 2]
        GETINNER --> DEPTH3[Path depth 3]
        GETINNER --> DEPTH4[Path depth 4]
        GETINNER --> DEPTH5[Path depth 5]
    end
    
    subgraph "Field Type Handling"
        DEPTH1 --> ARRAY[ArrayField.field_enum]
        DEPTH1 --> VECTOR[VectorField.field_enum]
        DEPTH1 --> SERIALIZER[SerializerField.fields[idx]]
        DEPTH1 --> POINTER[PointerField.fields[idx]]
    end
```

**Sources:** [src/parser/src/first_pass/sendtables.rs:427-453](), [src/parser/src/first_pass/sendtables.rs:250-296]()

## Property Integration

The sendtable system integrates closely with the `PropController` through the `find_prop_name_paths()` method. This integration assigns property IDs and establishes mappings between field paths and user-requested properties.

### Property ID Assignment

Special handling exists for flattened vector properties and multi-indexed fields:

| Property Type | ID Assignment Logic |
|---------------|-------------------|
| `MY_WEAPONS_OFFSET` | Base ID + path index + 1 |
| `WEAPON_SKIN_ID` | Base ID + path[1] |
| `GLOVE_PAINT_ID` | Base ID + path[1] |
| `ITEM_PURCHASE_*` | Base ID + path[2] |

**Sources:** [src/parser/src/first_pass/sendtables.rs:465-517](), [src/parser/src/first_pass/sendtables.rs:154-156]()

## Quantalized Float Handling

The system maintains a `QfMapper` to track quantalized float configurations. These are used for compressed floating-point values that require specific bit-level decoding parameters.

```mermaid
graph TB
    subgraph "QfMapper Management"
        FLOATFIELD[Float Field] --> QFCHECK{Needs Quantalization}
        QFCHECK -->|Yes| CREATEQF[QuantalizedFloat::new]
        CREATEQF --> PARAMS[bitcount, encode_flags, low_value, high_value]
        PARAMS --> MAPSTORE[QfMapper.map.insert]
        MAPSTORE --> INDEXINC[QfMapper.idx increment]
        QFCHECK -->|No| NOSCALEDEC[NoscaleDecoder]
    end
    
    subgraph "Decoder Creation"
        INDEXINC --> QFDECODER[QuantalizedFloatDecoder with index]
        QFDECODER --> FIELDASSIGN[Field decoder assignment]
    end
```

**Sources:** [src/parser/src/first_pass/sendtables.rs:636-656](), [src/parser/src/first_pass/sendtables.rs:108-114]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/node/src/lib.rs](src/node/src/lib.rs)
- [src/python/src/lib.rs](src/python/src/lib.rs)
- [src/wasm/src/lib.rs](src/wasm/src/lib.rs)

</details>



This document covers the multi-language binding system that exposes the Rust core parser to Python, Node.js, and WebAssembly environments. The binding layer handles type conversion, memory management, and provides idiomatic APIs for each target language while maintaining a unified interface to the core parsing engine.

For details about the core parser implementation, see [Architecture](#2). For specific API documentation, see [API Reference](#4).

## Binding Architecture Overview

The demoparser2 system provides language bindings through three distinct FFI (Foreign Function Interface) implementations, each optimized for their target runtime:

```mermaid
graph TB
    subgraph "Core Rust Engine"
        PARSER["Parser::new()"]
        INPUTS["ParserInputs"]
        OUTPUT["DemoOutput"]
    end
    
    subgraph "Python Binding"
        PYO3["PyO3 FFI"]
        DEMOPARSER["DemoParser class"]
        POLARS["Polars integration"]
        PANDAS["Pandas DataFrames"]
    end
    
    subgraph "Node.js Binding"
        NAPI["NAPI FFI"]
        NODEFUNCS["parse_* functions"]
        JSON_OUT["JSON Objects"]
    end
    
    subgraph "WebAssembly Binding"
        WASM_BINDGEN["wasm-bindgen FFI"]
        WASMFUNCS["parse* functions"]
        SERDE_WASM["serde_wasm_bindgen"]
    end
    
    PARSER --> PYO3
    PARSER --> NAPI
    PARSER --> WASM_BINDGEN
    
    PYO3 --> DEMOPARSER
    DEMOPARSER --> POLARS
    POLARS --> PANDAS
    
    NAPI --> NODEFUNCS
    NODEFUNCS --> JSON_OUT
    
    WASM_BINDGEN --> WASMFUNCS
    WASMFUNCS --> SERDE_WASM
```

Sources: [src/python/src/lib.rs:1-40](), [src/node/src/lib.rs:1-30](), [src/wasm/src/lib.rs:1-15]()

## Type System and Data Conversion

Each binding implements a variant system to handle the conversion between Rust types and target language types:

```mermaid
graph LR
    subgraph "Rust Core Types"
        VARIANT["Variant enum"]
        VARVEC["VarVec collections"]
        PROPINFO["PropInfo metadata"]
    end
    
    subgraph "Python Types"
        PYVARIANT["PyVariant wrapper"]
        POLARS_SERIES["Polars Series"]
        PANDAS_DF["Pandas DataFrame"]
    end
    
    subgraph "Node.js Types"
        JSVARIANT["JsVariant wrapper"]
        NAPI_UNKNOWN["JsUnknown"]
        JSON_VAL["JSON Value"]
    end
    
    subgraph "WebAssembly Types"
        JSVALUE["JsValue"]
        SERDE_JSON["serde_json::Value"]
        WASM_JSON["JSON output"]
    end
    
    VARIANT --> PYVARIANT
    VARIANT --> JSVARIANT
    VARIANT --> JSVALUE
    
    PYVARIANT --> POLARS_SERIES
    POLARS_SERIES --> PANDAS_DF
    
    JSVARIANT --> JSON_VAL
    JSVALUE --> SERDE_JSON
    SERDE_JSON --> WASM_JSON
```

Sources: [src/python/src/lib.rs:42-62](), [src/node/src/lib.rs:32-110](), [src/wasm/src/lib.rs:16-75]()

## Memory Management Strategies

The three bindings use different memory management approaches based on their runtime constraints:

| Binding | Memory Strategy | File Input | Threading |
|---------|----------------|------------|-----------|
| Python | Memory-mapped files via `Mmap` | File paths only | Multi-threaded |
| Node.js | `Either<String, Buffer>` | Paths or buffers | Multi-threaded |
| WebAssembly | `Vec<u8>` only | Byte arrays | Single-threaded |

**Python Binding Memory Management:**
- Uses `memmap2::Mmap` for efficient file access
- Stores `mmap: Mmap` in `DemoParser` struct
- Leverages Arrow/Polars for zero-copy data transfer where possible

**Node.js Binding Memory Management:**
- Implements `resolve_byte_type()` function to handle both paths and buffers
- Uses `BytesVariant` enum to abstract over memory-mapped and in-memory data
- Supports both `String` paths and `Buffer` objects

**WebAssembly Binding Memory Management:**
- Takes `Vec<u8>` directly due to browser security constraints
- Forces single-threaded parsing with `ForceSingleThreaded` mode
- All data must be loaded into WASM linear memory

Sources: [src/python/src/lib.rs:935-940](), [src/node/src/lib.rs:679-694](), [src/wasm/src/lib.rs:65-67]()

## Function Interface Patterns

All bindings provide equivalent functionality through adapted interfaces:

```mermaid
graph TB
    subgraph "Core Functions"
        PARSE_TICKS["parse ticks"]
        PARSE_EVENT["parse single event"]
        PARSE_EVENTS["parse multiple events"]
        PARSE_GRENADES["parse grenades"]
        PARSE_HEADER["parse header"]
        LIST_EVENTS["list game events"]
    end
    
    subgraph "Python Interface"
        PY_PARSE_TICKS["DemoParser.parse_ticks()"]
        PY_PARSE_EVENT["DemoParser.parse_event()"]
        PY_PARSE_EVENTS["DemoParser.parse_events()"]
        PY_PARSE_GRENADES["DemoParser.parse_grenades()"]
        PY_PARSE_HEADER["DemoParser.parse_header()"]
        PY_LIST_EVENTS["DemoParser.list_game_events()"]
    end
    
    subgraph "Node.js Interface"
        NODE_PARSE_TICKS["parse_ticks()"]
        NODE_PARSE_EVENT["parse_event()"]
        NODE_PARSE_EVENTS["parse_events()"]
        NODE_PARSE_GRENADES["parse_grenades()"]
        NODE_PARSE_HEADER["parse_header()"]
        NODE_LIST_EVENTS["list_game_events()"]
    end
    
    subgraph "WASM Interface"
        WASM_PARSE_TICKS["parseTicks()"]
        WASM_PARSE_EVENT["parseEvent()"]
        WASM_PARSE_EVENTS["parseEvents()"]
        WASM_PARSE_GRENADES["parseGrenades()"]
        WASM_PARSE_HEADER["parseHeader()"]
        WASM_LIST_EVENTS["listGameEvents()"]
    end
    
    PARSE_TICKS --> PY_PARSE_TICKS
    PARSE_TICKS --> NODE_PARSE_TICKS
    PARSE_TICKS --> WASM_PARSE_TICKS
    
    PARSE_EVENT --> PY_PARSE_EVENT
    PARSE_EVENT --> NODE_PARSE_EVENT
    PARSE_EVENT --> WASM_PARSE_EVENT
    
    PARSE_EVENTS --> PY_PARSE_EVENTS
    PARSE_EVENTS --> NODE_PARSE_EVENTS
    PARSE_EVENTS --> WASM_PARSE_EVENTS
    
    PARSE_GRENADES --> PY_PARSE_GRENADES
    PARSE_GRENADES --> NODE_PARSE_GRENADES
    PARSE_GRENADES --> WASM_PARSE_GRENADES
    
    PARSE_HEADER --> PY_PARSE_HEADER
    PARSE_HEADER --> NODE_PARSE_HEADER
    PARSE_HEADER --> WASM_PARSE_HEADER
    
    LIST_EVENTS --> PY_LIST_EVENTS
    LIST_EVENTS --> NODE_LIST_EVENTS
    LIST_EVENTS --> WASM_LIST_EVENTS
```

Sources: [src/python/src/lib.rs:689-876](), [src/node/src/lib.rs:462-582](), [src/wasm/src/lib.rs:210-292]()

## Property Name Translation System

All bindings implement a property name translation system that converts user-friendly names to internal field names:

**Translation Pipeline:**
1. `rm_user_friendly_names()` - Converts user-friendly to internal names
2. `real_name_to_og_name` HashMap - Maps internal names back to user-friendly names
3. `rm_map_user_friendly_names()` - Handles property state mappings

**Example Translation Flow:**
- User input: `["X", "Y", "health"]`
- Internal names: `["m_vecOrigin[0]", "m_vecOrigin[1]", "m_iHealth"]`
- Output: Columns labeled with original user-friendly names

This system is consistent across all three bindings, ensuring uniform behavior regardless of the target language.

Sources: [src/python/src/lib.rs:705-728](), [src/node/src/lib.rs:471-503](), [src/wasm/src/lib.rs:228-236]()

## Error Handling Strategies

Each binding implements error handling appropriate to its target language:

**Python Binding:**
- Custom `Exception` type derived from `PyException`
- Converts Rust `DemoParserError` to Python exceptions
- Uses `PyResult<T>` return types throughout

**Node.js Binding:**
- Uses `napi::Error` with `Status` codes
- Converts all errors to `InvalidArg` status with descriptive messages
- Returns `napi::Result<T>` for all fallible operations

**WebAssembly Binding:**
- Uses `JsError` for error propagation to JavaScript
- All errors formatted as strings and wrapped in `JsError::new()`
- Returns `Result<JsValue, JsError>` for all operations

Sources: [src/python/src/lib.rs:38-39](), [src/node/src/lib.rs:132-143](), [src/wasm/src/lib.rs:21-74]()

---

# Page: Python Binding

# Python Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/node/src/lib.rs](src/node/src/lib.rs)
- [src/python/demoparser2.pyi](src/python/demoparser2.pyi)
- [src/python/src/lib.rs](src/python/src/lib.rs)
- [src/python/tests/mypy-stubtest-allowlist.txt](src/python/tests/mypy-stubtest-allowlist.txt)
- [src/python/tests/signature_tests.py](src/python/tests/signature_tests.py)
- [src/wasm/src/lib.rs](src/wasm/src/lib.rs)

</details>



This document covers the Python language binding for demoparser2, which exposes the high-performance Rust core parser through a Python interface. The binding provides idiomatic Python APIs that return pandas DataFrames for data analysis workflows. For information about the core Rust parser implementation, see [Core Parser Engine](#2.1). For Node.js and WebAssembly bindings, see [Node.js Binding](#3.2) and [WebAssembly Binding](#3.3).

## Architecture Overview

The Python binding is implemented using PyO3, which provides seamless interoperability between Rust and Python. The binding follows a layered architecture that converts Rust data structures into Python-native formats through Apache Arrow and Polars.

```mermaid
graph TB
    subgraph "Python Layer"
        PYAPI["DemoParser Class<br/>Python API"]
        PANDAS["Pandas DataFrames<br/>Return Values"]
        TYPEHINTS["Type Hints<br/>demoparser2.pyi"]
    end
    
    subgraph "PyO3 Binding Layer"
        PYCLASS["#[pyclass] DemoParser<br/>src/python/src/lib.rs"]
        PYMETHODS["#[pymethods] impl<br/>Method Implementations"]
        PYVARIANT["PyVariant/WantedPropState<br/>Type Conversions"]
        PYEXCEPTION["Custom Exceptions<br/>Error Handling"]
    end
    
    subgraph "Data Conversion Pipeline"
        ARROW["Apache Arrow Arrays<br/>Zero-copy Data"]
        POLARS["Polars Series<br/>Intermediate Format"]
        CONVERSION["arr_to_py<br/>rust_series_to_py_series"]
    end
    
    subgraph "Rust Core"
        PARSER["Parser Struct<br/>Core Implementation"]
        MMAP["Memory-Mapped Files<br/>Mmap"]
        OUTPUT["DemoOutput<br/>Structured Results"]
    end
    
    PYAPI --> PYCLASS
    PYCLASS --> PYMETHODS
    PYMETHODS --> PARSER
    PARSER --> OUTPUT
    OUTPUT --> ARROW
    ARROW --> CONVERSION
    CONVERSION --> POLARS
    POLARS --> PANDAS
    PYVARIANT --> PYMETHODS
    PYEXCEPTION --> PYMETHODS
    TYPEHINTS --> PYAPI
    MMAP --> PARSER
```

Sources: [src/python/src/lib.rs:1-40](), [src/python/demoparser2.pyi:1-74]()

## DemoParser Class Implementation

The main `DemoParser` class is implemented as a PyO3 class that wraps the Rust core parser with Python-friendly interfaces. The class manages memory-mapped demo files and provides methods for different parsing operations.

```mermaid
graph TB
    subgraph "DemoParser Class Structure"
        INIT["py_new(demo_path)<br/>Constructor"]
        MMAP_FIELD["mmap: Mmap<br/>Memory-mapped file"]
        HUF_FIELD["huf: HuffmanTable<br/>Lookup table"]
    end
    
    subgraph "Query Methods"
        PARSE_HEADER["parse_header()<br/>Demo metadata"]
        PARSE_TICKS["parse_ticks(props, players, ticks)<br/>Entity state data"]
        PARSE_EVENT["parse_event(event_name)<br/>Single game event"]
        PARSE_EVENTS["parse_events(event_names)<br/>Multiple game events"]
        PARSE_GRENADES["parse_grenades(extra, grenades)<br/>Projectile data"]
    end
    
    subgraph "Utility Functions"
        LIST_EVENTS["list_game_events()<br/>Available events"]
        LIST_FIELDS["list_updated_fields()<br/>Available properties"]
        PARSE_PLAYER_INFO["parse_player_info()<br/>Player metadata"]
        PARSE_SKINS["parse_skins()<br/>Weapon skin data"]
        PARSE_VOICE["parse_voice()<br/>Voice chat data"]
    end
    
    INIT --> MMAP_FIELD
    INIT --> HUF_FIELD
    MMAP_FIELD --> PARSE_HEADER
    MMAP_FIELD --> PARSE_TICKS
    MMAP_FIELD --> PARSE_EVENT
    MMAP_FIELD --> PARSE_EVENTS
    MMAP_FIELD --> PARSE_GRENADES
    HUF_FIELD --> PARSE_TICKS
    HUF_FIELD --> PARSE_EVENT
```

Sources: [src/python/src/lib.rs:107-116](), [src/python/demoparser2.pyi:24-60]()

### Core Method Implementations

The Python binding implements each parsing method by configuring `ParserInputs`, running the Rust parser, and converting results to pandas DataFrames:

| Method | Purpose | Return Type | Key Configuration |
|--------|---------|-------------|-------------------|
| `parse_header` | Demo file metadata | `Dict[str, str]` | `only_header: true` |
| `parse_ticks` | Entity states over time | `pd.DataFrame` | `parse_ents: true`, `wanted_player_props` |
| `parse_event` | Single game event data | `pd.DataFrame` | `wanted_events: [event_name]` |
| `parse_grenades` | Projectile trajectories | `pd.DataFrame` | `parse_projectiles: true` |
| `parse_player_info` | Player metadata | `pd.DataFrame` | Player name/steamid extraction |
| `parse_voice` | Voice chat audio | `Dict[str, bytes]` | Voice data to WAV conversion |

Sources: [src/python/src/lib.rs:125-149](), [src/python/src/lib.rs:689-752]()

## Data Conversion Pipeline

The Python binding implements a sophisticated data conversion pipeline that transforms Rust data structures into pandas DataFrames through Apache Arrow and Polars for optimal performance.

```mermaid
graph LR
    subgraph "Rust Data Types"
        VARVEC["VarVec Enum<br/>F32, I32, U64, String"]
        PROPINFO["PropInfo Structs<br/>Property metadata"]
        GAMEEVENTS["GameEvent Structs<br/>Event data"]
    end
    
    subgraph "Arrow Conversion"
        FLOAT32["Float32Array::from(data)"]
        INT32["Int32Array::from(data)"]
        UINT64["UInt64Array::from(data)"]
        BOOLEAN["BooleanArray::from(data)"]
    end
    
    subgraph "Python Objects"
        PYLIST["PyList/PyDict<br/>Complex structures"]
        PYBYTES["PyBytes<br/>Binary data"]
        PYOBJECTS["all_pyobjects Vec<br/>Non-Arrow data"]
    end
    
    subgraph "Polars Integration"
        SERIES["Series::new(name, data)"]
        ARR_TO_PY["arr_to_py()<br/>Arrow to Python"]
        RUST_SERIES["rust_series_to_py_series()"]
    end
    
    subgraph "Final Assembly"
        POLARS_DF["Polars DataFrame"]
        PANDAS_DF["df.to_pandas()<br/>Final Result"]
        COLUMN_REORDER["Column reindexing<br/>Consistent ordering"]
    end
    
    VARVEC --> FLOAT32
    VARVEC --> INT32
    VARVEC --> UINT64
    VARVEC --> BOOLEAN
    
    FLOAT32 --> ARR_TO_PY
    INT32 --> ARR_TO_PY
    UINT64 --> ARR_TO_PY
    BOOLEAN --> ARR_TO_PY
    
    VARVEC --> SERIES
    SERIES --> RUST_SERIES
    
    ARR_TO_PY --> POLARS_DF
    RUST_SERIES --> POLARS_DF
    PYOBJECTS --> PANDAS_DF
    
    POLARS_DF --> PANDAS_DF
    PANDAS_DF --> COLUMN_REORDER
```

Sources: [src/python/src/lib.rs:260-328](), [src/python/src/lib.rs:753-856]()

### Type-Specific Conversion Handling

The binding handles different data types through specialized conversion logic:

- **Numeric Arrays**: Direct Arrow array conversion using `arr_to_py()` function for `F32`, `I32`, `U32`, `U64`, and `Bool` variants
- **String Data**: Uses Polars `Series::new()` and `rust_series_to_py_series()` for UTF-8 strings
- **Complex Structures**: Manual Python object construction for nested data like `Stickers` and `InputHistory` 
- **Binary Data**: Direct `PyBytes` wrapping for voice data and other binary content

Sources: [src/python/src/lib.rs:267-290](), [src/python/src/lib.rs:805-855]()

## Type System and Error Handling

The Python binding provides comprehensive type safety through Python stub files and robust error handling through custom exceptions and type conversion validation.

```mermaid
graph TB
    subgraph "Type System Components"
        STUB["demoparser2.pyi<br/>Type Stub File"]
        PROTOCOLS["WantedPropStateProtocol<br/>Duck typing support"] 
        GENERICS["Sequence[str], Optional[T]<br/>Generic type constraints"]
    end
    
    subgraph "Runtime Type Conversion"
        PYVARIANT["PyVariant Struct<br/>Rust-Python bridge"]
        FROMPY["FromPyObject Trait<br/>Python to Rust"]
        TOPY["ToPyObject Trait<br/>Rust to Python"]
    end
    
    subgraph "Error Handling"
        CUSTOM_EXC["create_exception!(Exception)<br/>Custom exception type"]
        PYVALUE_ERR["PyValueError::new_err<br/>Invalid parameters"]
        PARSER_ERR["DemoParserError<br/>Core parser errors"]
    end
    
    subgraph "Validation Layer"
        EXTRACT_CHECK["extract_struct_field<br/>Field validation"]
        TYPE_CHECK["ValueType matching<br/>Runtime type checking"]
        PROP_VALIDATION["rm_user_friendly_names<br/>Property name validation"]
    end
    
    STUB --> PROTOCOLS
    PROTOCOLS --> FROMPY
    FROMPY --> PYVARIANT
    PYVARIANT --> TYPE_CHECK
    TYPE_CHECK --> EXTRACT_CHECK
    EXTRACT_CHECK --> PROP_VALIDATION
    
    PARSER_ERR --> CUSTOM_EXC
    PYVALUE_ERR --> CUSTOM_EXC
    PROP_VALIDATION --> PYVALUE_ERR
```

Sources: [src/python/demoparser2.pyi:14-58](), [src/python/src/lib.rs:38-104]()

### WantedPropState Type Handling

The binding supports flexible property state filtering through the `WantedPropState` class and protocol-based duck typing:

- **Protocol Support**: `WantedPropStateProtocol` allows any object with `prop` and `state` attributes
- **Runtime Conversion**: `PyVariant` enum handles `bool`, `str`, `i32`, `u32`, `u64`, and `f32` values
- **Validation**: Custom `FromPyObject` implementation with fallback extraction for maximum compatibility

Sources: [src/python/src/lib.rs:64-104](), [src/python/demoparser2.pyi:15-21]()

## Memory Management and Performance

The Python binding leverages memory-mapped files and zero-copy data structures to achieve high performance while maintaining Python's garbage collection semantics.

```mermaid
graph TB
    subgraph "Memory Management Strategy"
        MMAP_CREATE["create_mmap(demo_path)<br/>File mapping"]
        MMAP_STORE["self.mmap: Mmap<br/>Persistent mapping"]
        HUF_CACHE["self.huf: Vec<u8><br/>Huffman table cache"]
    end
    
    subgraph "Zero-Copy Data Pipeline"
        ARROW_FFI["polars_arrow::ffi<br/>Arrow C API"]
        SHARED_MEMORY["Arc<&[u8]><br/>Shared references"]
        VIEW_SEMANTICS["Array views<br/>No data copying"]
    end
    
    subgraph "Python Integration"
        GIL_HANDLING["Python::with_gil<br/>GIL management"]
        REF_COUNTING["PyObject refs<br/>Python memory model"]
        CLEANUP["Automatic cleanup<br/>RAII + GC"]
    end
    
    subgraph "Performance Optimizations"
        PARALLEL_HINT["ParsingMode::Normal<br/>Multi-threading capable"]
        BATCH_CONVERT["Batch array conversion<br/>Reduced FFI overhead"]
        COLUMN_SORT["Deterministic ordering<br/>df_column_names_arrow.sort()"]
    end
    
    MMAP_CREATE --> MMAP_STORE
    MMAP_STORE --> SHARED_MEMORY
    SHARED_MEMORY --> ARROW_FFI
    ARROW_FFI --> VIEW_SEMANTICS
    VIEW_SEMANTICS --> BATCH_CONVERT
    
    HUF_CACHE --> PARALLEL_HINT
    BATCH_CONVERT --> GIL_HANDLING
    GIL_HANDLING --> REF_COUNTING
    REF_COUNTING --> CLEANUP
```

Sources: [src/python/src/lib.rs:109-115](), [src/python/src/lib.rs:717-748](), [src/python/src/lib.rs:313-327]()

### Arrow Integration Benefits

The binding's use of Apache Arrow provides several key advantages:

- **Zero-Copy Transfers**: Data moves from Rust to Python without memory copying through Arrow's C ABI
- **Type Safety**: Arrow's type system ensures data integrity across language boundaries  
- **Performance**: Bulk operations on columnar data structures minimize per-element overhead
- **Interoperability**: Native compatibility with pandas, Polars, and other Python data tools

Sources: [src/python/src/lib.rs:18-25](), [src/python/src/lib.rs:859-873]()

---

# Page: Node.js Binding

# Node.js Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/node/src/lib.rs](src/node/src/lib.rs)
- [src/python/src/lib.rs](src/python/src/lib.rs)
- [src/wasm/src/lib.rs](src/wasm/src/lib.rs)

</details>



This document covers the Node.js binding implementation for demoparser2, which provides a JavaScript/TypeScript interface to the Rust-based CS2 demo parser. The binding exposes parsing functions that accept demo files as file paths or buffers and return JSON data.

For information about the Python binding, see [Python Binding](#3.1). For browser-based parsing, see [WebAssembly Binding](#3.3).

## Overview

The Node.js binding uses the NAPI (Node-API) framework to create native Node.js modules from Rust code. It provides a comprehensive set of functions for parsing CS2 demo files, with all results returned as JSON objects for easy consumption in JavaScript applications.

```mermaid
graph TB
    subgraph "Node.js Application"
        JS[JavaScript Code]
        JSON[JSON Results]
    end
    
    subgraph "NAPI Binding Layer"
        NAPI_FUNCS[NAPI Functions<br/>parse_ticks<br/>parse_event<br/>parse_grenades]
        TYPE_CONV[Type Conversion<br/>JsVariant<br/>WantedPropState]
        INPUT_HANDLER[Input Handler<br/>resolve_byte_type]
    end
    
    subgraph "Rust Core"
        PARSER[Parser Struct]
        SETTINGS[ParserInputs]
        OUTPUT[DemoOutput]
    end
    
    JS --> NAPI_FUNCS
    NAPI_FUNCS --> TYPE_CONV
    NAPI_FUNCS --> INPUT_HANDLER
    TYPE_CONV --> SETTINGS
    INPUT_HANDLER --> PARSER
    PARSER --> OUTPUT
    OUTPUT --> JSON
    JSON --> JS
```

Sources: [src/node/src/lib.rs:1-695]()

## Core Architecture

### Input Handling

The binding accepts demo data in two formats through the `Either<String, Buffer>` type:
- **File Path**: String path to a `.dem` file, which gets memory-mapped for efficient access
- **Buffer**: Raw bytes of demo file content loaded in memory

The `resolve_byte_type` function handles this conversion:

```mermaid
graph LR
    INPUT[Either String Buffer]
    RESOLVE[resolve_byte_type]
    MMAP[BytesVariant Mmap]
    VEC[BytesVariant Vec]
    
    INPUT --> RESOLVE
    RESOLVE --> MMAP
    RESOLVE --> VEC
    
    MMAP --> PARSER[Parser parse_demo]
    VEC --> PARSER
```

Sources: [src/node/src/lib.rs:679-694]()

### Type System Integration

The binding provides type conversions between JavaScript values and Rust types:

| JavaScript Type | Rust Variant | Usage |
|----------------|--------------|-------|
| `boolean` | `Variant::Bool` | Property states, flags |
| `string` | `Variant::String` | Player names, event data |
| `number` (integer) | `Variant::I32`, `Variant::U32` | Tick numbers, IDs |
| `number` (float) | `Variant::F32` | Coordinates, health values |
| `bigint` | `Variant::U64` | Steam IDs, large integers |

Sources: [src/node/src/lib.rs:34-110]()

## Parsing Functions

### Tick Data Parsing

The `parse_ticks` function extracts player state data across game ticks:

```mermaid
graph TB
    PARSE_TICKS[parse_ticks]
    INPUTS[Input Parameters]
    PROP_MAPPING[Property Mapping<br/>rm_user_friendly_names]
    PARSER_SETTINGS[ParserInputs]
    PARSER[Parser parse_demo]
    OUTPUT_TRANSFORM[OutputSerdeHelperStruct]
    SOA_TO_AOS[soa_to_aos conversion]
    JSON_RESULT[JSON Result]
    
    INPUTS --> PARSE_TICKS
    PARSE_TICKS --> PROP_MAPPING
    PROP_MAPPING --> PARSER_SETTINGS
    PARSER_SETTINGS --> PARSER
    PARSER --> OUTPUT_TRANSFORM
    OUTPUT_TRANSFORM --> SOA_TO_AOS
    SOA_TO_AOS --> JSON_RESULT
    
    INPUTS -.-> |wanted_props| PROP_MAPPING
    INPUTS -.-> |wanted_ticks| PARSER_SETTINGS
    INPUTS -.-> |wanted_players| PARSER_SETTINGS
    INPUTS -.-> |struct_of_arrays| SOA_TO_AOS
```

Key parameters:
- `wanted_props`: Array of user-friendly property names (e.g., `["X", "Y", "health"]`)
- `wanted_ticks`: Optional array of specific tick numbers to parse
- `wanted_players`: Optional array of Steam IDs to filter
- `struct_of_arrays`: Boolean to control output format
- `prop_states`: Optional property state filters

Sources: [src/node/src/lib.rs:461-582]()

### Game Event Parsing

The binding provides both single and multiple event parsing:

```mermaid
graph LR
    SINGLE[parse_event]
    MULTIPLE[parse_events]
    
    subgraph "Event Processing"
        EVENT_NAME[event_name parameter]
        EVENT_NAMES[event_names array]
        PROP_EXTRACTION[Property Extraction<br/>player_extra other_extra]
        PARSER_CONFIG[Parser Configuration]
        GAME_EVENTS[output.game_events]
    end
    
    SINGLE --> EVENT_NAME
    MULTIPLE --> EVENT_NAMES
    EVENT_NAME --> PARSER_CONFIG
    EVENT_NAMES --> PARSER_CONFIG
    PROP_EXTRACTION --> PARSER_CONFIG
    PARSER_CONFIG --> GAME_EVENTS
```

Both functions support:
- **Player Properties**: Additional player state data to include with events
- **Other Properties**: Non-player entity properties to include
- **Game Event List Bytes**: Optional fallback bytes for event definitions

Sources: [src/node/src/lib.rs:320-459]()

### Specialized Parsing Functions

The binding exposes several specialized parsers:

| Function | Purpose | Output |
|----------|---------|--------|
| `parse_header` | Demo metadata only | Header fields as JSON object |
| `parse_grenades` | Projectile trajectories | Array of coordinate/time data |
| `parse_player_info` | Player metadata | Array of player information |
| `parse_player_skins` | Weapon skin data | Array of skin details |
| `parse_voice` | Voice chat audio | Map of Steam ID to WAV bytes |

Sources: [src/node/src/lib.rs:144-677]()

## Property System Integration

### User-Friendly Name Mapping

The binding translates user-friendly property names to internal parser names:

```mermaid
graph TB
    USER_PROPS[User Friendly Names<br/>X Y health active_weapon]
    RM_FRIENDLY[rm_user_friendly_names]
    REAL_PROPS[Internal Names<br/>CCSPlayerPawn.m_vecOrigin etc]
    MAPPING[real_name_to_og_name<br/>HashMap]
    PARSER_INPUT[ParserInputs struct]
    
    USER_PROPS --> RM_FRIENDLY
    RM_FRIENDLY --> REAL_PROPS
    REAL_PROPS --> MAPPING
    USER_PROPS --> MAPPING
    MAPPING --> PARSER_INPUT
```

This allows JavaScript code to use intuitive names while the parser uses the actual CS2 property identifiers.

Sources: [src/node/src/lib.rs:471-503]()

### Property State Filtering

The `WantedPropState` type enables conditional parsing based on property values:

```mermaid
graph LR
    JS_OBJECT[JavaScript Object<br/>{prop: string, state: value}]
    WANTED_PROP_STATE[WantedPropState]
    VARIANT_MAP[AHashMap String Variant]
    REAL_MAPPING[rm_map_user_friendly_names]
    PARSER_SETTINGS[ParserInputs.wanted_prop_states]
    
    JS_OBJECT --> WANTED_PROP_STATE
    WANTED_PROP_STATE --> VARIANT_MAP
    VARIANT_MAP --> REAL_MAPPING
    REAL_MAPPING --> PARSER_SETTINGS
```

Sources: [src/node/src/lib.rs:112-130](), [src/node/src/lib.rs:479-503]()

## Output Format Control

### Structure of Arrays vs Array of Structures

The binding supports two output formats controlled by the `struct_of_arrays` parameter:

**Structure of Arrays (SOA)**:
```json
{
  "prop_infos": [...],
  "inner": {
    "X": [1.0, 2.0, 3.0],
    "Y": [4.0, 5.0, 6.0],
    "health": [100, 95, 90]
  }
}
```

**Array of Structures (AOS)**:
```json
[
  {"X": 1.0, "Y": 4.0, "health": 100},
  {"X": 2.0, "Y": 5.0, "health": 95},
  {"X": 3.0, "Y": 6.0, "health": 90}
]
```

The `soa_to_aos` function performs this conversion when needed.

Sources: [src/node/src/lib.rs:548-581]()

### Player-Ordered Output

When `order_by_steamid` is enabled, `parse_ticks` returns data organized by player:

```json
{
  "76561198012345678": {
    "prop_infos": [...],
    "inner": {...}
  },
  "76561198087654321": {
    "prop_infos": [...],  
    "inner": {...}
  }
}
```

Sources: [src/node/src/lib.rs:553-566]()

## Error Handling

The binding converts Rust errors to NAPI errors with descriptive messages:

```mermaid
graph LR
    RUST_ERROR[Rust Error<br/>DemoParserError]
    ERROR_CONV[Error Conversion<br/>format! macro]
    NAPI_ERROR[napi::Error<br/>Status::InvalidArg]
    JS_EXCEPTION[JavaScript Exception]
    
    RUST_ERROR --> ERROR_CONV
    ERROR_CONV --> NAPI_ERROR
    NAPI_ERROR --> JS_EXCEPTION
```

Common error scenarios:
- Invalid demo file format
- Missing properties in property name mapping
- File I/O errors during memory mapping
- Serialization errors when converting to JSON

Sources: [src/node/src/lib.rs:132-143](), [src/node/src/lib.rs:302-307]()

---

# Page: WebAssembly Binding

# WebAssembly Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/node/src/lib.rs](src/node/src/lib.rs)
- [src/python/src/lib.rs](src/python/src/lib.rs)
- [src/wasm/Cargo.lock](src/wasm/Cargo.lock)
- [src/wasm/src/lib.rs](src/wasm/src/lib.rs)

</details>



This document covers the WebAssembly binding implementation for demoparser2, which enables Counter-Strike 2 demo parsing in browser environments and other JavaScript runtimes that support WebAssembly. The binding provides a JavaScript-compatible API that wraps the core Rust parser engine.

For server-side JavaScript parsing, see [Node.js Binding](#3.2). For Python-based parsing with DataFrame outputs, see [Python Binding](#3.1).

## Overview and Architecture

The WebAssembly binding exposes the core demoparser2 functionality to JavaScript environments through `wasm-bindgen`. Unlike the Node.js binding which can leverage file system operations and memory mapping, the WASM binding operates entirely on in-memory byte arrays and forces single-threaded execution to comply with WebAssembly's execution model.

## WASM Binding Architecture

```mermaid
graph TB
    subgraph "JavaScript Environment"
        JSBYTES["file: Uint8Array<br/>Demo file bytes"]
        JSPARAMS["parameters: Object<br/>parsing options"]
        JSRESULT["result: Object<br/>JSON serialized data"]
    end
    
    subgraph "WASM Module Interface"
        PARSEVENT["parseEvent()<br/>Single event parsing"]
        PARSEVENTS["parseEvents()<br/>Multiple events"]
        PARSETICKS["parseTicks()<br/>Entity state data"]
        PARSEGRENADES["parseGrenades()<br/>Projectile trajectories"]
        PARSEHEADER["parseHeader()<br/>Demo metadata"]
        LISTEVENTS["listGameEvents()<br/>Available events"]
        LISTFIELDS["listUpdatedFields()<br/>Available properties"]
    end
    
    subgraph "Rust Core Integration"
        WASMBINDGEN["wasm_bindgen<br/>JS interop layer"]
        SERDEWASM["serde_wasm_bindgen<br/>JSON serialization"]
        PARSERCORE["Parser<br/>ForceSingleThreaded"]
        PARSERINPUTS["ParserInputs<br/>Configuration struct"]
    end
    
    subgraph "Core Parser Engine"
        FIRSTPASS["FirstPassParser<br/>Header parsing"]
        PARSER["Parser<br/>Main parsing logic"]
        HUFFMAN["create_huffman_lookup_table()<br/>Decompression"]
    end
    
    JSBYTES --> PARSEVENT
    JSPARAMS --> PARSEVENT
    PARSEVENT --> WASMBINDGEN
    
    JSBYTES --> PARSEVENTS
    PARSEVENTS --> WASMBINDGEN
    
    JSBYTES --> PARSETICKS
    PARSETICKS --> WASMBINDGEN
    
    WASMBINDGEN --> SERDEWASM
    WASMBINDGEN --> PARSERCORE
    PARSERCORE --> PARSERINPUTS
    
    PARSERINPUTS --> FIRSTPASS
    PARSERINPUTS --> PARSER
    PARSER --> HUFFMAN
    
    SERDEWASM --> JSRESULT
    
    style WASMBINDGEN fill:#e3f2fd
    style PARSERCORE fill:#f3e5f5
    style JSRESULT fill:#e8f5e8
```

**Sources:** [src/wasm/src/lib.rs:1-385]()

## Core Exported Functions

The WASM binding exposes seven main functions to JavaScript environments, each corresponding to specific parsing operations:

| Function | Purpose | Input Format | Output Format |
|----------|---------|--------------|---------------|
| `parseEvent` | Single game event parsing | `Vec<u8>`, event name, property arrays | Game event records |
| `parseEvents` | Multiple game events | `Vec<u8>`, event names array | Multiple event records |
| `parseTicks` | Entity state data | `Vec<u8>`, properties, ticks, players | Tick-based data |
| `parseGrenades` | Projectile trajectories | `Vec<u8>`, extra properties | Grenade trajectory data |
| `parseHeader` | Demo metadata only | `Vec<u8>` | Header information |
| `listGameEvents` | Available events | `Vec<u8>` | Event name list |
| `listUpdatedFields` | Available properties | `Vec<u8>` | Property name list |

**Sources:** [src/wasm/src/lib.rs:15-385]()

## Single-Threaded Execution Model

The WebAssembly binding enforces single-threaded execution due to WebAssembly's threading limitations. This is implemented by using `ForceSingleThreaded` parsing mode across all functions.

```mermaid
graph LR
    subgraph "Parser Initialization"
        SETTINGS["ParserInputs<br/>Configuration"]
        MODE["ForceSingleThreaded<br/>Execution mode"]
        PARSER["Parser::new()<br/>Parser instance"]
    end
    
    subgraph "Execution Constraints"
        WASM["WebAssembly<br/>Single thread limit"]
        SAFETY["Memory safety<br/>No shared state"]
        SEQUENTIAL["Sequential processing<br/>No parallelization"]
    end
    
    SETTINGS --> PARSER
    MODE --> PARSER
    WASM --> MODE
    PARSER --> SAFETY
    PARSER --> SEQUENTIAL
    
    style MODE fill:#ffeb3b
    style WASM fill:#ffcdd2
```

**Sources:** [src/wasm/src/lib.rs:65](), [src/wasm/src/lib.rs:130](), [src/wasm/src/lib.rs:163](), [src/wasm/src/lib.rs:196](), [src/wasm/src/lib.rs:259](), [src/wasm/src/lib.rs:334]()

## Data Flow and Serialization

### Input Processing
JavaScript demo file data is passed as `Vec<u8>` byte arrays. Property names undergo the same user-friendly name resolution as other bindings using `rm_user_friendly_names()`.

### Output Serialization
All parsing results are serialized to JSON using `serde_wasm_bindgen::to_value()` before being returned to JavaScript. This ensures compatibility with JavaScript's object model while maintaining data structure integrity.

```mermaid
graph TB
    subgraph "Input Transformation"
        JSINPUT["JavaScript Input<br/>File bytes + options"]
        VECBYTES["Vec&lt;u8&gt;<br/>Demo file data"]
        PROPNAMES["Property Names<br/>User-friendly format"]
        REALNAMES["Real Names<br/>Internal format"]
    end
    
    subgraph "Core Processing"
        PARSERINPUTS["ParserInputs<br/>Parsed configuration"]
        PARSERRUN["parser.parse_demo()<br/>Core parsing logic"]
        DEMOOUTPUT["DemoOutput<br/>Rust data structures"]
    end
    
    subgraph "Output Transformation"
        SERDEPREP["Serialization Prep<br/>Data structure mapping"]
        JSVALUE["JsValue<br/>JSON serialized"]
        JSRESULT["JavaScript Result<br/>Native objects"]
    end
    
    JSINPUT --> VECBYTES
    JSINPUT --> PROPNAMES
    PROPNAMES --> REALNAMES
    
    VECBYTES --> PARSERINPUTS
    REALNAMES --> PARSERINPUTS
    PARSERINPUTS --> PARSERRUN
    PARSERRUN --> DEMOOUTPUT
    
    DEMOOUTPUT --> SERDEPREP
    SERDEPREP --> JSVALUE
    JSVALUE --> JSRESULT
    
    style SERDEPREP fill:#e3f2fd
    style JSVALUE fill:#f3e5f5
```

**Sources:** [src/wasm/src/lib.rs:30-37](), [src/wasm/src/lib.rs:71-74](), [src/wasm/src/lib.rs:136-139]()

## Event Parsing Implementation

The `parseEvent` and `parseEvents` functions provide game event extraction capabilities with optional entity property enrichment.

### parseEvent Function
Processes a single game event type with optional player and entity properties:

```mermaid
graph LR
    subgraph "Input Parameters"
        FILE["file: Vec&lt;u8&gt;<br/>Demo bytes"]
        EVENTNAME["event_name: String<br/>Target event"]
        PLAYERPROPS["wanted_player_props<br/>Optional player fields"]
        OTHERPROPS["wanted_other_props<br/>Optional entity fields"]
    end
    
    subgraph "Property Resolution"
        REALPLAYER["real_names_player<br/>Internal player props"]
        REALOTHER["real_other_props<br/>Internal entity props"]
        NAMEMAP["real_name_to_og_name<br/>Friendly name mapping"]
    end
    
    subgraph "Parser Configuration"
        PARSERINPUTS["ParserInputs<br/>wanted_events: [event_name]<br/>parse_ents: true"]
        PARSER["Parser::new()<br/>ForceSingleThreaded"]
        OUTPUT["output.game_events<br/>Event records"]
    end
    
    FILE --> PARSERINPUTS
    EVENTNAME --> PARSERINPUTS
    PLAYERPROPS --> REALPLAYER
    OTHERPROPS --> REALOTHER
    REALPLAYER --> NAMEMAP
    REALOTHER --> NAMEMAP
    NAMEMAP --> PARSERINPUTS
    PARSERINPUTS --> PARSER
    PARSER --> OUTPUT
    
    style PARSERINPUTS fill:#e3f2fd
    style OUTPUT fill:#e8f5e8
```

**Sources:** [src/wasm/src/lib.rs:15-75]()

## Tick Data Parsing

The `parseTicks` function extracts entity state data across game ticks with flexible output formatting options.

### Structure of Arrays vs Array of Structures
The function supports both data organization patterns through the `struct_of_arrays` parameter:

| Mode | Description | Use Case |
|------|-------------|----------|
| SoA (true) | Properties grouped by type | Efficient column-wise processing |
| AoS (false) | Records grouped by entity | Traditional row-wise access |

```mermaid
graph TB
    subgraph "Input Processing"
        PROPS["wanted_props: Vec&lt;String&gt;<br/>Property names"]
        TICKS["wanted_ticks: Vec&lt;i32&gt;<br/>Specific tick numbers"]
        PLAYERS["wanted_players: Vec&lt;String&gt;<br/>Player filters"]
        SOA["struct_of_arrays: bool<br/>Output format flag"]
    end
    
    subgraph "Data Organization"
        HELPER["OutputSerdeHelperStruct<br/>prop_infos + inner data"]
        SOAOUT["SoA Output<br/>Properties grouped"]
        AOSOUT["AoS Output<br/>soa_to_aos() transform"]
    end
    
    subgraph "Serialization"
        SERDESOA["serde_wasm_bindgen::to_value<br/>SoA JSON"]
        SERDEAOS["serde_wasm_bindgen::to_value<br/>AoS JSON"]
        JSRESULT["JsValue Result<br/>JavaScript object"]
    end
    
    PROPS --> HELPER
    TICKS --> HELPER
    PLAYERS --> HELPER
    SOA --> SOAOUT
    SOA --> AOSOUT
    
    HELPER --> SOAOUT
    HELPER --> AOSOUT
    
    SOAOUT --> SERDESOA
    AOSOUT --> SERDEAOS
    SERDESOA --> JSRESULT
    SERDEAOS --> JSRESULT
    
    style HELPER fill:#e3f2fd
    style AOSOUT fill:#fff3e0
```

**Sources:** [src/wasm/src/lib.rs:209-292]()

## Dependencies and Build Configuration

The WebAssembly binding relies on several key dependencies for JavaScript interoperability and serialization:

### Core WASM Dependencies
- `wasm-bindgen` - JavaScript binding generation and interop
- `serde-wasm-bindgen` - Serialization between Rust and JavaScript types
- `js-sys` - JavaScript standard library bindings
- `web-sys` - Web API bindings

### Parser Dependencies
- `parser` - Core parsing engine (local crate)
- `ahash` - Fast hashing for data structures
- `itertools` - Iterator utilities

**Sources:** [src/wasm/Cargo.lock:712-787](), [src/wasm/Cargo.lock:118-131]()

## Error Handling

All exported functions return `Result<JsValue, JsError>` to properly propagate parsing errors to JavaScript. Error messages are formatted as strings and wrapped in `JsError` for JavaScript consumption.

**Sources:** [src/wasm/src/lib.rs:21](), [src/wasm/src/lib.rs:32](), [src/wasm/src/lib.rs:69](), [src/wasm/src/lib.rs:134]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/js/README.md](documentation/js/README.md)
- [documentation/python/README.md](documentation/python/README.md)
- [src/python/demoparser2.pyi](src/python/demoparser2.pyi)
- [src/python/tests/mypy-stubtest-allowlist.txt](src/python/tests/mypy-stubtest-allowlist.txt)
- [src/python/tests/signature_tests.py](src/python/tests/signature_tests.py)

</details>



This document provides comprehensive API reference documentation for all language bindings of demoparser2. It covers the complete public API surface including method signatures, parameters, return types, and usage patterns for both Python and JavaScript/Node.js bindings.

For architectural information about how these APIs are implemented, see [Architecture](#2). For language-specific binding implementation details, see [Language Bindings](#3).

## API Structure Overview

The demoparser2 API follows a query-based paradigm where users specify exactly what data they want to extract from CS2 demo files. The API is designed around selective data parsing rather than full demo streaming.

```mermaid
graph TB
    subgraph "Python API"
        DemoParser["DemoParser"]
        WantedPropState["WantedPropState"]
        
        DemoParser --> parse_header["parse_header()"]
        DemoParser --> parse_ticks["parse_ticks()"]
        DemoParser --> parse_event["parse_event()"]
        DemoParser --> parse_events["parse_events()"]
        DemoParser --> parse_grenades["parse_grenades()"]
        DemoParser --> parse_player_info["parse_player_info()"]
        DemoParser --> parse_voice["parse_voice()"]
        DemoParser --> parse_skins["parse_skins()"]
        DemoParser --> parse_item_drops["parse_item_drops()"]
        DemoParser --> list_game_events["list_game_events()"]
        DemoParser --> list_updated_fields["list_updated_fields()"]
        
        parse_ticks -.-> WantedPropState
    end
    
    subgraph "JavaScript API"
        parseHeader["parseHeader()"]
        parseTicks["parseTicks()"]
        parseEvent["parseEvent()"]
        parseEvents["parseEvents()"]
        parseGrenades["parseGrenades()"]
        parsePlayerInfo["parsePlayerInfo()"]
        listGameEvents["listGameEvents()"]
        parseChatMessages["parseChatMessages()"]
    end
    
    subgraph "Return Types"
        DataFrame["pandas.DataFrame"]
        Dict["Dict[str, str]"]
        List["List[str]"]
        JSON["JSON Objects"]
        Bytes["Dict[str, bytes]"]
    end
    
    parse_header --> Dict
    parse_ticks --> DataFrame
    parse_event --> DataFrame
    parse_events --> List
    parse_grenades --> DataFrame
    parse_player_info --> DataFrame
    parse_voice --> Bytes
    list_game_events --> List
    
    parseHeader --> JSON
    parseTicks --> JSON
    parseEvent --> JSON
    parseEvents --> JSON
    parseGrenades --> JSON
    parsePlayerInfo --> JSON
    
    style DemoParser fill:#e3f2fd
    style WantedPropState fill:#f3e5f5
```

Sources: [src/python/demoparser2.pyi:19-73](), [documentation/python/README.md:1-138](), [documentation/js/README.md:1-229]()

## Python API Reference

The Python API is exposed through the `DemoParser` class and `WantedPropState` helper class. All parsing methods return pandas DataFrames or Python native types.

### Core Classes

#### DemoParser Class

```python
class DemoParser:
    def __init__(self, path: str) -> None
```

**Parameters:**
- `path`: File path to the CS2 demo file (.dem)

**Usage:**
```python
from demoparser2 import DemoParser
parser = DemoParser("path/to/demo.dem")
```

Sources: [src/python/demoparser2.pyi:24-25]()

#### WantedPropState Class

```python
class WantedPropState:
    def __init__(self, prop: str, state: Union[bool, str, int, float]) -> None
```

Used for filtering entities based on property states in `parse_ticks()`.

**Parameters:**
- `prop`: Property name to filter on
- `state`: Required state value for the property

Sources: [src/python/demoparser2.pyi:19-21]()

### Parsing Methods

#### parse_header()

```python
def parse_header(self) -> Dict[str, str]
```

Extracts demo file metadata without parsing game data.

**Returns:** Dictionary with header fields including `map_name`, `server_name`, `demo_version_name`, etc.

**Example:**
```python
header = parser.parse_header()
print(header["map_name"])  # "de_dust2"
```

Sources: [src/python/demoparser2.pyi:26](), [documentation/python/README.md:106-114]()

#### parse_ticks()

```python
def parse_ticks(
    self,
    wanted_props: Sequence[str],
    *,
    players: Optional[Sequence[int]] = None,
    ticks: Optional[Sequence[int]] = None,
    prop_states: Optional[Sequence[WantedPropStateProtocol | WantedPropState]] = None,
) -> pd.DataFrame
```

Extracts specified properties for players at specified ticks.

**Parameters:**
- `wanted_props`: List of property names to extract (e.g., `["X", "Y", "health"]`)
- `players`: Steam IDs of players to include (default: all players)
- `ticks`: Specific ticks to parse (default: all ticks)  
- `prop_states`: Filters for entity states using `WantedPropState` objects

**Returns:** DataFrame with columns for each wanted property plus `tick`, `steamid`, `name`

**Example:**
```python
df = parser.parse_ticks(["X", "Y", "health"], ticks=[1000, 2000])
alive_players = parser.parse_ticks(
    ["X", "Y"], 
    prop_states=[WantedPropState("is_alive", True)]
)
```

Sources: [src/python/demoparser2.pyi:50-71](), [documentation/python/README.md:74-94]()

#### parse_event()

```python
def parse_event(
    self,
    event_name: str,
    *,
    player: Optional[Sequence[str]] = None,
    other: Optional[Sequence[str]] = None,
) -> pd.DataFrame
```

Extracts events of a specific type with optional enrichment from player/game state.

**Parameters:**
- `event_name`: Name of game event (e.g., `"player_death"`, `"bomb_planted"`)
- `player`: Additional player properties to include (prefixed with player role)
- `other`: Game state properties to include

**Returns:** DataFrame with event data and any requested additional columns

**Example:**
```python
deaths = parser.parse_event("player_death", player=["X", "Y"], other=["total_rounds_played"])
# Columns: attacker_X, attacker_Y, victim_X, victim_Y, total_rounds_played, ...
```

Sources: [src/python/demoparser2.pyi:35-41](), [documentation/python/README.md:40-62]()

#### parse_events()

```python
def parse_events(
    self,
    event_name: Sequence[str],
    *,
    player: Optional[Sequence[str]] = None,
    other: Optional[Sequence[str]] = None,
) -> List[Tuple[str, pd.DataFrame]]
```

Extracts multiple event types in a single call.

**Parameters:** Same as `parse_event()` but `event_name` is a sequence

**Returns:** List of tuples containing event name and corresponding DataFrame

**Example:**
```python
events = parser.parse_events(["player_death", "weapon_fire"])
for event_name, df in events:
    print(f"{event_name}: {len(df)} events")
```

Sources: [src/python/demoparser2.pyi:42-48](), [documentation/python/README.md:65-70]()

### Specialized Parsing Methods

#### parse_grenades()

```python
def parse_grenades(
    self, 
    *, 
    extra: Optional[Sequence[str]] = None, 
    grenades: bool = True
) -> pd.DataFrame
```

Extracts grenade trajectory and explosion data.

**Parameters:**
- `extra`: Additional properties to include
- `grenades`: Whether to include grenade entities

**Returns:** DataFrame with columns `X`, `Y`, `Z`, `tick`, `thrower_steamid`, `grenade_type`, `entity_id`

Sources: [src/python/demoparser2.pyi:29-31](), [documentation/python/README.md:127-138]()

#### parse_player_info()

```python
def parse_player_info(self) -> pd.DataFrame
```

Extracts player metadata including names and team assignments.

**Returns:** DataFrame with columns `steamid`, `name`, `team_number`

Sources: [src/python/demoparser2.pyi:32](), [documentation/python/README.md:115-125]()

#### parse_voice()

```python
def parse_voice(self) -> Dict[str, bytes]
```

Extracts voice chat audio data.

**Returns:** Dictionary mapping player identifiers to raw audio bytes

Sources: [src/python/demoparser2.pyi:49]()

#### parse_skins() and parse_item_drops()

```python
def parse_skins(self) -> pd.DataFrame
def parse_item_drops(self) -> pd.DataFrame
```

Extract weapon skin and item drop information respectively.

Sources: [src/python/demoparser2.pyi:33-34]()

### Utility Methods

#### list_game_events()

```python
def list_game_events(self) -> List[str]
```

Lists all available game event types in the demo.

**Returns:** List of event names that can be used with `parse_event()`

Sources: [src/python/demoparser2.pyi:28](), [documentation/python/README.md:96-102]()

#### list_updated_fields()

```python  
def list_updated_fields(self) -> list[str]
```

Lists all entity properties that change during the demo.

**Returns:** List of property names that can be used with `parse_ticks()`

Sources: [src/python/demoparser2.pyi:27]()

## JavaScript/Node.js API Reference

The JavaScript API provides similar functionality but uses a functional interface where each function takes the demo file path as the first parameter.

### API Method Mapping

```mermaid
graph LR
    subgraph "JavaScript Functions"
        parseHeader["parseHeader(path)"]
        parseTicks["parseTicks(path, props, ticks?)"]
        parseEvent["parseEvent(path, event, player?, other?)"]
        parseEvents["parseEvents(path, events, player?, other?)"]
        parseGrenades["parseGrenades(path)"]
        parsePlayerInfo["parsePlayerInfo(path)"]
        listGameEvents["listGameEvents(path)"]
        parseChatMessages["parseChatMessages(path)"]
    end
    
    subgraph "Python Methods"
        py_parse_header["DemoParser.parse_header()"]
        py_parse_ticks["DemoParser.parse_ticks()"]
        py_parse_event["DemoParser.parse_event()"]
        py_parse_events["DemoParser.parse_events()"]
        py_parse_grenades["DemoParser.parse_grenades()"]
        py_parse_player_info["DemoParser.parse_player_info()"]
        py_list_game_events["DemoParser.list_game_events()"]
    end
    
    parseHeader -.-> py_parse_header
    parseTicks -.-> py_parse_ticks
    parseEvent -.-> py_parse_event
    parseEvents -.-> py_parse_events
    parseGrenades -.-> py_parse_grenades
    parsePlayerInfo -.-> py_parse_player_info
    listGameEvents -.-> py_list_game_events
    
    style parseHeader fill:#fff3e0
    style py_parse_header fill:#e3f2fd
```

Sources: [documentation/js/README.md:1-12]()

### Core Functions

#### parseHeader()

```typescript
function parseHeader(path: string): any
```

**Parameters:**
- `path`: File path to demo file

**Returns:** Object with header metadata

**Example:**
```javascript
const header = parseHeader("demo.dem");
console.log(header.map_name); // "de_dust2"
```

Sources: [documentation/js/README.md:6](), [documentation/js/README.md:166-186]()

#### parseTicks()

```typescript
function parseTicks(
    path: string, 
    wantedProps: Array<string>, 
    wantedTicks?: Array<number> | undefined | null
): any
```

**Parameters:**
- `path`: Demo file path
- `wantedProps`: Array of property names to extract
- `wantedTicks`: Optional array of specific ticks to parse

**Returns:** Array of objects with player data for each tick, or struct-of-arrays format

**Example:**
```javascript
const data = parseTicks("demo.dem", ["X", "Y"], [1000, 1001]);
// Returns: [{ name: "player1", steamid: "123", tick: 1000, X: 100.5, Y: 200.3 }, ...]
```

Sources: [documentation/js/README.md:11](), [documentation/js/README.md:54-152]()

#### parseEvent()

```typescript
function parseEvent(
    path: string, 
    eventName: string, 
    extraPlayer?: Array<string> | undefined | null, 
    extraOther?: Array<string> | undefined | null
): any
```

**Parameters:**
- `path`: Demo file path
- `eventName`: Name of game event to extract
- `extraPlayer`: Additional player properties to include
- `extraOther`: Additional game state properties to include

**Returns:** Array of event objects

**Example:**
```javascript
const deaths = parseEvent("demo.dem", "player_death", ["X", "Y"], ["total_rounds_played"]);
```

Sources: [documentation/js/README.md:9](), [documentation/js/README.md:17-39]()

#### parseEvents()

```typescript
function parseEvents(
    path: string, 
    eventNames?: Array<string> | undefined | null, 
    extraPlayer?: Array<string> | undefined | null, 
    extraOther?: Array<string> | undefined | null
): any
```

Batch version of `parseEvent()` for multiple event types.

Sources: [documentation/js/README.md:10](), [documentation/js/README.md:44-49]()

### Specialized Functions

#### parseGrenades()

```typescript
function parseGrenades(path: string): any
```

**Returns:** Array of grenade trajectory objects with `x`, `y`, `z`, `tick`, `steamid`, `grenade_type`, `entity_id`

Sources: [documentation/js/README.md:5](), [documentation/js/README.md:209-229]()

#### parsePlayerInfo()

```typescript
function parsePlayerInfo(path: string): any
```

**Returns:** Array of player objects with `name`, `steamid`, `team_number`

Sources: [documentation/js/README.md:7](), [documentation/js/README.md:188-207]()

#### listGameEvents()

```typescript
function listGameEvents(path: string): any
```

**Returns:** Array of available event names

Sources: [documentation/js/README.md:4](), [documentation/js/README.md:157-163]()

#### parseChatMessages()

```typescript
function parseChatMessages(path: string): any
```

**Returns:** Array of chat message objects

Sources: [documentation/js/README.md:3]()

## Parameter Reference

### Common Property Names

The following properties are commonly used with `parse_ticks()` and as `player`/`other` parameters:

**Player Properties:**
- `X`, `Y`, `Z` - Player coordinates
- `health`, `armor` - Player status
- `is_alive`, `is_bot` - Boolean states
- `weapon_name`, `ammo` - Equipment data
- `velocity_X`, `velocity_Y` - Movement vectors

**Game State Properties:**
- `total_rounds_played` - Round counter
- `is_bomb_planted`, `is_bomb_defused` - Bomb status
- `game_time` - Current game timer

**Event Names:**
- `player_death`, `player_hurt` - Player events
- `weapon_fire`, `weapon_reload` - Weapon events  
- `bomb_planted`, `bomb_defused` - Objective events
- `round_start`, `round_end` - Round events

Sources: [documentation/python/README.md:40-94](), [documentation/js/README.md:17-152]()

## Error Handling

Both APIs validate input parameters and raise appropriate errors:

**Python API:**
- `TypeError` for incorrect parameter types
- `AttributeError` for missing required attributes
- Runtime errors for invalid demo files or corrupted data

**JavaScript API:**
- Type validation at runtime
- Exceptions for file access or parsing errors

Sources: [src/python/tests/signature_tests.py:39-178]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/js/README.md](documentation/js/README.md)
- [documentation/python/README.md](documentation/python/README.md)
- [src/python/demoparser2.pyi](src/python/demoparser2.pyi)
- [src/python/tests/mypy-stubtest-allowlist.txt](src/python/tests/mypy-stubtest-allowlist.txt)
- [src/python/tests/signature_tests.py](src/python/tests/signature_tests.py)

</details>



This document provides a comprehensive reference for the Python binding of demoparser2, a high-performance Counter-Strike 2 demo file parser. The Python API exposes the Rust core parsing engine through a clean, type-safe interface that returns data as Pandas DataFrames for data analysis workflows.

For information about the underlying Rust architecture, see [Core Parser Engine](#2.1). For Node.js and JavaScript APIs, see [Node.js and JavaScript API](#4.2).

## Core Architecture

The Python binding uses PyO3 to expose the Rust parsing engine through a single `DemoParser` class that orchestrates all parsing operations. The API follows a query-based paradigm where users specify exactly what data they want to extract.

```mermaid
graph TB
    subgraph "Python User Space"
        USER[User Code]
        DATAFRAMES["Pandas DataFrames<br/>Analysis-ready data"]
    end
    
    subgraph "Python Binding Layer"
        DEMOPARSER["DemoParser class<br/>Main API entry point"]
        WANTEDPROPSTATE["WantedPropState class<br/>Property filtering"]
        PROTOCOL["WantedPropStateProtocol<br/>Type protocol"]
    end
    
    subgraph "PyO3 Bridge"
        PYO3["PyO3 Bindings<br/>Rust-Python interface"]
    end
    
    subgraph "Rust Core"
        PARSER["parser crate<br/>Core parsing logic"]
        PROPCONTROLLER["PropController<br/>Property management"]
        DATAEXTRACTION["Data Extraction<br/>Entity processing"]
    end
    
    USER --> DEMOPARSER
    USER --> WANTEDPROPSTATE
    DEMOPARSER --> PYO3
    WANTEDPROPSTATE --> PYO3
    PYO3 --> PARSER
    PYO3 --> PROPCONTROLLER
    PARSER --> DATAEXTRACTION
    DATAEXTRACTION --> PYO3
    PYO3 --> DATAFRAMES
    DATAFRAMES --> USER
    
    style DEMOPARSER fill:#e1f5fe
    style DATAFRAMES fill:#e8f5e8
```

Sources: [src/python/demoparser2.pyi:1-74]()

## Core Classes and Types

### DemoParser Class

The `DemoParser` class is the primary interface for parsing CS2 demo files. It provides methods for extracting different types of game data and metadata.

```mermaid
graph LR
    subgraph "DemoParser Methods"
        CONSTRUCTOR["__init__(path: str)"]
        METADATA["Metadata Methods<br/>parse_header()<br/>list_game_events()<br/>list_updated_fields()"]
        EVENTS["Event Parsing<br/>parse_event()<br/>parse_events()"]
        TICKS["Tick Data<br/>parse_ticks()"]
        SPECIALIZED["Specialized Data<br/>parse_grenades()<br/>parse_player_info()<br/>parse_item_drops()<br/>parse_skins()<br/>parse_voice()"]
    end
    
    subgraph "Return Types"
        DICT["Dict[str, str]<br/>Header & metadata"]
        LIST["List[str]<br/>Event names"]
        DATAFRAME["pd.DataFrame<br/>Structured game data"]
        BYTES["Dict[str, bytes]<br/>Voice audio data"]
        TUPLES["List[Tuple[str, pd.DataFrame]]<br/>Multiple event data"]
    end
    
    CONSTRUCTOR --> METADATA
    CONSTRUCTOR --> EVENTS
    CONSTRUCTOR --> TICKS
    CONSTRUCTOR --> SPECIALIZED
    
    METADATA --> DICT
    METADATA --> LIST
    EVENTS --> DATAFRAME
    EVENTS --> TUPLES
    TICKS --> DATAFRAME
    SPECIALIZED --> DATAFRAME
    SPECIALIZED --> BYTES
```

Sources: [src/python/demoparser2.pyi:24-72]()

### WantedPropState System

The `WantedPropState` class and `WantedPropStateProtocol` provide a type-safe way to filter parsed data based on property conditions.

| Component | Type | Purpose |
|-----------|------|---------|
| `WantedPropState` | Final Class | Concrete implementation for property filtering |
| `WantedPropStateProtocol` | Protocol | Type interface for custom implementations |
| `prop` | str | Property name to filter on |
| `state` | Union[bool, str, int, float] | Required property value |

Sources: [src/python/demoparser2.pyi:14-21]()

## API Method Reference

### Initialization

#### `__init__(path: str) -> None`

Creates a new parser instance for the specified demo file. The file is memory-mapped for efficient access but not parsed until a parsing method is called.

**Parameters:**
- `path`: String path to the `.dem` file

**Example:**
```python
parser = DemoParser("path/to/demo.dem")
```

Sources: [src/python/demoparser2.pyi:25](), [src/python/tests/signature_tests.py:19]()

### Metadata Methods

#### `parse_header() -> Dict[str, str]`

Extracts demo file header metadata without parsing game data.

**Returns:** Dictionary containing header fields including:
- `map_name`: Map being played
- `server_name`: Server name
- `demo_version_name`: Demo format version
- `network_protocol`: Network protocol version
- `game_directory`: Game installation path

Sources: [src/python/demoparser2.pyi:26](), [src/python/tests/signature_tests.py:18-24]()

#### `list_game_events() -> List[str]`

Returns all available game event types in the demo file.

**Returns:** List of event names like `["player_death", "bomb_planted", "weapon_fire"]`

**Note:** This method performs a full demo parse and has similar performance cost to other parsing methods.

Sources: [src/python/demoparser2.pyi:28](), [src/python/tests/signature_tests.py:26-31]()

#### `list_updated_fields() -> List[str]`

Returns all entity property names that change throughout the demo.

**Returns:** List of property names available for `parse_ticks()`

Sources: [src/python/demoparser2.pyi:27](), [src/python/tests/signature_tests.py:180-186]()

### Event Parsing Methods

#### `parse_event(event_name: str, *, player: Optional[Sequence[str]] = None, other: Optional[Sequence[str]] = None) -> pd.DataFrame`

Parses all occurrences of a specific game event type, with optional enrichment from player and game state data.

**Parameters:**
- `event_name`: Name of the game event to parse
- `player`: Optional sequence of player properties to include (e.g., `["X", "Y", "health"]`)
- `other`: Optional sequence of game state properties to include (e.g., `["total_rounds_played"]`)

**Returns:** DataFrame with event data and requested enrichment columns

```mermaid
graph LR
    subgraph "Event Data Flow"
        GAMEEVENT["Game Event<br/>bomb_planted"]
        ENRICHMENT["Property Enrichment<br/>player=['X', 'Y']<br/>other=['total_rounds_played']"]
        OUTPUT["Enhanced DataFrame<br/>site, tick, user_name, user_steamid<br/>user_X, user_Y, total_rounds_played"]
    end
    
    GAMEEVENT --> ENRICHMENT
    ENRICHMENT --> OUTPUT
```

Sources: [src/python/demoparser2.pyi:35-41](), [src/python/tests/signature_tests.py:61-90]()

#### `parse_events(event_names: Sequence[str], *, player: Optional[Sequence[str]] = None, other: Optional[Sequence[str]] = None) -> List[Tuple[str, pd.DataFrame]]`

Parses multiple game event types in a single operation.

**Parameters:** Same as `parse_event()` but accepts multiple event names
**Returns:** List of tuples where each tuple contains `(event_name, dataframe)`

Sources: [src/python/demoparser2.pyi:42-48](), [src/python/tests/signature_tests.py:92-128]()

### Tick Data Method

#### `parse_ticks(wanted_props: Sequence[str], *, players: Optional[Sequence[int]] = None, ticks: Optional[Sequence[int]] = None, prop_states: Optional[Sequence[WantedPropStateProtocol | WantedPropState]] = None) -> pd.DataFrame`

Extracts entity properties for players across specified ticks, with optional filtering.

**Parameters:**
- `wanted_props`: Properties to extract (e.g., `["X", "Y", "Z", "health", "armor"]`)
- `players`: Optional Steam IDs to filter players (None = all players)
- `ticks`: Optional tick numbers to parse (None = all ticks)
- `prop_states`: Optional property state filters for conditional extraction

**Returns:** DataFrame with columns: `wanted_props + ["tick", "steamid", "name"]`

**Property State Filtering:**
```python
# Only extract data when players are alive and bomb is planted
prop_states = [
    WantedPropState("is_alive", True),
    WantedPropState("is_bomb_planted", True)
]
```

Sources: [src/python/demoparser2.pyi:50-71](), [src/python/tests/signature_tests.py:138-178]()

### Specialized Data Methods

#### `parse_grenades(*, extra: Optional[Sequence[str]] = None, grenades: bool = True) -> pd.DataFrame`

Extracts grenade trajectory and explosion data.

**Parameters:**
- `extra`: Additional properties to include (e.g., `["game_time"]`)
- `grenades`: Whether to include grenade entities (True) or exclude them (False)

**Returns:** DataFrame with columns: `["X", "Y", "Z", "tick", "thrower_steamid", "grenade_type", "entity_id"]`

Sources: [src/python/demoparser2.pyi:29-31](), [src/python/tests/signature_tests.py:33-44]()

#### `parse_player_info() -> pd.DataFrame`

Extracts player metadata and team assignments.

**Returns:** DataFrame with columns: `["steamid", "name", "team_number"]`

Sources: [src/python/demoparser2.pyi:32](), [src/python/tests/signature_tests.py:46-49]()

#### `parse_item_drops() -> pd.DataFrame`

Extracts item drop events and locations.

Sources: [src/python/demoparser2.pyi:33](), [src/python/tests/signature_tests.py:51-54]()

#### `parse_skins() -> pd.DataFrame`

Extracts weapon skin information for players.

Sources: [src/python/demoparser2.pyi:34](), [src/python/tests/signature_tests.py:56-59]()

#### `parse_voice() -> Dict[str, bytes]`

Extracts voice chat audio data.

**Returns:** Dictionary mapping player identifiers to raw audio bytes

Sources: [src/python/demoparser2.pyi:49](), [src/python/tests/signature_tests.py:130-136]()

## Type System and Protocols

The Python API uses comprehensive type hints to ensure type safety and enable IDE autocomplete.

```mermaid
graph TB
    subgraph "Type System Components"
        PROTOCOL["WantedPropStateProtocol<br/>Runtime checkable protocol"]
        CONCRETE["WantedPropState<br/>Final implementation class"]
        UNIONS["Union Types<br/>bool | str | int | float"]
        OPTIONALS["Optional Parameters<br/>Optional[Sequence[str]]"]
        SEQUENCES["Sequence Types<br/>List[str], Tuple[str], etc."]
    end
    
    subgraph "Type Checking Tools"
        MYPY["MyPy<br/>Static type checking"]
        STUBTEST["Stubtest<br/>Runtime validation"]
        SIGNATURE["Signature Tests<br/>Runtime type validation"]
    end
    
    PROTOCOL --> CONCRETE
    CONCRETE --> UNIONS
    PROTOCOL --> MYPY
    CONCRETE --> STUBTEST
    UNIONS --> SIGNATURE
    OPTIONALS --> SIGNATURE
    SEQUENCES --> SIGNATURE
```

### Custom Protocol Implementation

Users can implement custom property state filters by following the `WantedPropStateProtocol`:

```python
class MyWantedPropState:
    def __init__(self, prop: str, state: Union[bool, str, int, float]):
        self.prop = prop
        self.state = state

# Usage in parse_ticks
parser.parse_ticks(
    ["X", "Y"],
    prop_states=[MyWantedPropState("is_alive", True)]
)
```

Sources: [src/python/demoparser2.pyi:14-21](), [src/python/tests/signature_tests.py:11-14,155-161]()

## Error Handling and Validation

The API performs strict type checking and raises `TypeError` for invalid parameter types:

| Invalid Usage | Exception |
|---------------|-----------|
| Wrong parameter type | `TypeError` |
| Missing required attributes on protocol objects | `AttributeError` |
| Invalid demo file path | File system errors |

Sources: [src/python/tests/signature_tests.py:39-44,80-90,115-128,163-178]()

## Usage Patterns

### Basic Event Analysis
```python
parser = DemoParser("demo.dem")
deaths = parser.parse_event("player_death", player=["X", "Y"], other=["round_number"])
```

### Player Tracking
```python
positions = parser.parse_ticks(["X", "Y", "Z"], ticks=range(1000, 2000))
```

### Conditional Data Extraction
```python
alive_positions = parser.parse_ticks(
    ["X", "Y"],
    prop_states=[WantedPropState("is_alive", True)]
)
```

Sources: [documentation/python/README.md:40-93]()

---

# Page: Node.js and JavaScript API

# Node.js and JavaScript API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/js/README.md](documentation/js/README.md)
- [documentation/python/README.md](documentation/python/README.md)

</details>



This document provides a comprehensive reference for the Node.js and JavaScript API of demoparser2. The Node.js binding exposes the Rust core parsing engine through standalone functions that accept a demo file path and return JSON data structures. This API is designed for JavaScript/TypeScript applications and web environments where JSON is the preferred data format.

For the Python API documentation, see [Python API](#4.1). For implementation details of the Node.js binding layer, see [Node.js Binding](#3.2).

## API Overview

The Node.js API consists of standalone functions exported from the `@laihoe/demoparser2` package. Unlike the Python API which uses a class-based approach, all JavaScript functions accept the demo file path as their first parameter and return JSON objects or arrays.

```mermaid
graph TB
    subgraph "JavaScript Application"
        APP["User Application"]
        IMPORT["import * as dp from '@laihoe/demoparser2'"]
    end
    
    subgraph "Node.js Binding Functions"
        PARSEHEADER["parseHeader()"]
        PARSEEVENT["parseEvent()"]
        PARSEEVENTS["parseEvents()"]
        PARSETICKS["parseTicks()"]
        PARSEGRENADES["parseGrenades()"]
        PARSECHAT["parseChatMessages()"]
        PARSEINFO["parsePlayerInfo()"]
        LISTEVENTS["listGameEvents()"]
    end
    
    subgraph "Data Transformation"
        RUSTCORE["Rust Core Parser"]
        JSONCONV["JSON Conversion Layer"]
    end
    
    subgraph "Output Formats"
        ARRAYS["JavaScript Arrays"]
        OBJECTS["JavaScript Objects"]
        SOA["Struct of Arrays (Performance)"]
        AOS["Array of Structs (Default)"]
    end
    
    APP --> IMPORT
    IMPORT --> PARSEHEADER
    IMPORT --> PARSEEVENT
    IMPORT --> PARSEEVENTS
    IMPORT --> PARSETICKS
    IMPORT --> PARSEGRENADES
    IMPORT --> PARSECHAT
    IMPORT --> PARSEINFO
    IMPORT --> LISTEVENTS
    
    PARSEHEADER --> RUSTCORE
    PARSEEVENT --> RUSTCORE
    PARSEEVENTS --> RUSTCORE
    PARSETICKS --> RUSTCORE
    PARSEGRENADES --> RUSTCORE
    PARSECHAT --> RUSTCORE
    PARSEINFO --> RUSTCORE
    LISTEVENTS --> RUSTCORE
    
    RUSTCORE --> JSONCONV
    JSONCONV --> ARRAYS
    JSONCONV --> OBJECTS
    
    PARSETICKS --> SOA
    PARSETICKS --> AOS
```

Sources: [documentation/js/README.md:1-12]()

## Function Signatures

The complete TypeScript function signatures for the Node.js API are defined as follows:

| Function | Parameters | Return Type | Purpose |
|----------|------------|-------------|---------|
| `parseHeader` | `path: string` | `object` | Parse demo file metadata |
| `parseChatMessages` | `path: string` | `array` | Extract chat messages |
| `listGameEvents` | `path: string` | `array` | List available game events |
| `parseGrenades` | `path: string` | `array` | Parse grenade trajectories |
| `parsePlayerInfo` | `path: string` | `array` | Get player information |
| `parseEvent` | `path: string, eventName: string, extraPlayer?: string[], extraOther?: string[]` | `array` | Parse single event type |
| `parseEvents` | `path: string, eventNames?: string[], extraPlayer?: string[], extraOther?: string[]` | `array` | Parse multiple event types |
| `parseTicks` | `path: string, wantedProps: string[], wantedTicks?: number[], structOfArrays?: boolean` | `array\|object` | Extract tick-based data |

Sources: [documentation/js/README.md:1-12]()

## Header and Metadata Functions

### parseHeader()

The `parseHeader` function extracts metadata from the demo file header without performing full parsing. This is the fastest way to get basic information about a demo file.

```typescript
function parseHeader(path: string): object
```

**Return format:**
```javascript
{
  addons: '',
  allow_clientside_entities: 'true',
  allow_clientside_particles: 'true',
  client_name: 'SourceTV Demo',
  demo_file_stamp: 'PBDEMS2\u0000',
  demo_version_guid: '8e9d71ab-04a1-4c01-bb61-acfede27c046',
  demo_version_name: 'valve_demo_2',
  fullpackets_version: '2',
  game_directory: '/opt/srcds/cs2/csgo_v2000111/csgo',
  map_name: 'de_overpass',
  network_protocol: '13928',
  server_name: 'Valve Counter-Strike 2 eu_north Server'
}
```

Sources: [documentation/js/README.md:166-186]()

### parsePlayerInfo()

Extracts basic player information including names, Steam IDs, and team assignments.

```typescript
function parsePlayerInfo(path: string): array
```

**Return format:**
```javascript
[
  { name: 'player1', steamid: '76511111111111111', team_number: 3 },
  { name: 'player2', steamid: '76511111111111112', team_number: 3 },
  // ... additional players
]
```

Sources: [documentation/js/README.md:189-207]()

### listGameEvents()

Returns all available game event types in the demo file. This function has similar performance characteristics to `parseEvent` calls.

```typescript
function listGameEvents(path: string): array
```

Sources: [documentation/js/README.md:157-163]()

## Event Parsing Functions

### parseEvent()

Parses a single event type and allows enrichment with additional player and game state properties.

```typescript
function parseEvent(
  path: string, 
  eventName: string, 
  extraPlayer?: string[], 
  extraOther?: string[]
): array
```

**Parameters:**
- `eventName`: The specific event type to parse (e.g., "bomb_planted", "player_death")
- `extraPlayer`: Additional player properties to include from entity state
- `extraOther`: Additional game state properties to include

**Property Enhancement System:**

```mermaid
graph LR
    subgraph "Event Data Flow"
        RAWEVENT["Raw Game Event<br/>bomb_planted"]
        PLAYERPROP["Player Properties<br/>extraPlayer: ['X', 'Y']"]
        OTHERPROP["Game State Properties<br/>extraOther: ['total_rounds_played']"]
    end
    
    subgraph "Property Controller"
        ENTITYSTATE["Entity State Lookup"]
        GAMESTATE["Game State Lookup"]
        PROPMAP["Property Mapping"]
    end
    
    subgraph "Enhanced Output"
        BASEFIELDS["Base Event Fields<br/>site, tick, user_name"]
        PLAYERFIELDS["Player-Enriched Fields<br/>user_X, user_Y"]
        OTHERFIELDS["Game State Fields<br/>total_rounds_played"]
    end
    
    RAWEVENT --> ENTITYSTATE
    PLAYERPROP --> ENTITYSTATE
    OTHERPROP --> GAMESTATE
    
    ENTITYSTATE --> PROPMAP
    GAMESTATE --> PROPMAP
    
    PROPMAP --> BASEFIELDS
    PROPMAP --> PLAYERFIELDS  
    PROPMAP --> OTHERFIELDS
```

**Example usage:**
```javascript
// Basic event parsing
const bombEvents = parseEvent("demo.dem", "bomb_planted");

// Enhanced with player coordinates
const bombEventsWithPos = parseEvent("demo.dem", "bomb_planted", ["X", "Y"]);

// Enhanced with game state
const bombEventsWithRounds = parseEvent("demo.dem", "bomb_planted", ["X", "Y"], ["total_rounds_played"]);
```

Sources: [documentation/js/README.md:17-40]()

### parseEvents()

Parses multiple event types in a single call, returning an array of tuples containing event names and their corresponding data.

```typescript
function parseEvents(
  path: string, 
  eventNames?: string[], 
  extraPlayer?: string[], 
  extraOther?: string[]
): array
```

**Example:**
```javascript
const multipleEvents = parseEvents("demo.dem", ["player_death", "weapon_fire"]);
// Returns: [["player_death", [...]], ["weapon_fire", [...]]]
```

Sources: [documentation/js/README.md:44-50]()

## Tick-Based Data Extraction

### parseTicks()

The `parseTicks` function provides access to entity state data at specific game ticks, supporting both array-of-structs and struct-of-arrays output formats.

```typescript
function parseTicks(
  path: string, 
  wantedProps: string[], 
  wantedTicks?: number[], 
  structOfArrays?: boolean
): array | object
```

**Parameters:**
- `wantedProps`: Array of property names to extract (e.g., ["X", "Y", "Z", "health"])
- `wantedTicks`: Specific tick numbers to parse (optional, defaults to all ticks)
- `structOfArrays`: Output format toggle for performance optimization

**Data Format Comparison:**

```mermaid
graph TB
    subgraph "Input Parameters"
        PROPS["wantedProps: ['X', 'Y', 'health']"]
        TICKS["wantedTicks: [10000, 10001]"]
        FORMAT["structOfArrays: boolean"]
    end
    
    subgraph "Array of Structs (Default)"
        AOS1["{ name: 'player1', tick: 10000, X: 123.4, Y: 456.7, health: 100 }"]
        AOS2["{ name: 'player2', tick: 10000, X: 789.1, Y: 234.5, health: 85 }"]
        AOS3["{ name: 'player1', tick: 10001, X: 125.4, Y: 459.7, health: 95 }"]
    end
    
    subgraph "Struct of Arrays (Performance)"
        SOA_X["X: [123.4, 789.1, 125.4, ...]"]
        SOA_Y["Y: [456.7, 234.5, 459.7, ...]"]
        SOA_HEALTH["health: [100, 85, 95, ...]"]
        SOA_NAME["name: ['player1', 'player2', 'player1', ...]"]
        SOA_TICK["tick: [10000, 10000, 10001, ...]"]
    end
    
    PROPS --> AOS1
    TICKS --> AOS1
    FORMAT --> AOS1
    FORMAT --> SOA_X
```

**Performance Characteristics:**
- Array of Structs: Standard format, easier to work with
- Struct of Arrays: 2-3x faster for large datasets, requires index-based access

Sources: [documentation/js/README.md:54-152]()

## Specialized Data Parsing

### parseGrenades()

Extracts grenade trajectory data including positions, thrower information, and entity tracking.

```typescript
function parseGrenades(path: string): array
```

**Return format:**
```javascript
[
  {
    entity_id: 280,
    grenade_type: 'SmokeGrenade',
    name: 'player1',
    steamid: '76561111111111111',
    tick: 5920,
    x: 694.5,
    y: 2116.90625,
    z: 258.71875
  },
  // ... additional grenade positions
]
```

The `entity_id` field enables tracking individual grenades when multiple grenades of the same type are thrown by the same player.

Sources: [documentation/js/README.md:209-229]()

### parseChatMessages()

Extracts chat messages from the demo file.

```typescript
function parseChatMessages(path: string): array
```

Sources: [documentation/js/README.md:3]()

## Data Type Mapping

The JavaScript API converts Rust data types to JavaScript equivalents according to the following mapping:

| Rust Type | JavaScript Type | Notes |
|-----------|----------------|--------|
| `String` | `string` | UTF-8 encoded |
| `i32`, `i64` | `number` | JavaScript number precision limits apply |
| `f32`, `f64` | `number` | IEEE 754 double precision |
| `Vec<T>` | `Array<T>` | Maintains order |
| `HashMap<K,V>` | `Object` | Keys converted to strings |
| `Option<T>` | `T \| null` | Rust None becomes JavaScript null |

## Performance Considerations

```mermaid
graph TB
    subgraph "Performance Optimization Strategies"
        STRUCTOFARRAYS["structOfArrays=true<br/>2-3x faster for large datasets"]
        TICKFILTERING["Selective tick parsing<br/>wantedTicks parameter"]
        PROPFILTERING["Property filtering<br/>wantedProps parameter"]
        HEADERONLY["Header-only parsing<br/>parseHeader() for metadata"]
    end
    
    subgraph "Use Cases"
        FULLANALYSIS["Full Game Analysis<br/>Use structOfArrays"]
        EVENTANALYSIS["Event-Focused Analysis<br/>Use parseEvent/parseEvents"]
        METADATA["Quick Metadata<br/>Use parseHeader"]
        VISUALIZATION["Real-time Visualization<br/>Use tick filtering"]
    end
    
    STRUCTOFARRAYS --> FULLANALYSIS
    TICKFILTERING --> VISUALIZATION
    PROPFILTERING --> FULLANALYSIS
    PROPFILTERING --> VISUALIZATION
    HEADERONLY --> METADATA
    TICKFILTERING --> EVENTANALYSIS
```

**Recommendations:**
- Use `structOfArrays=true` for parsing all ticks in large demos
- Filter `wantedTicks` for specific time periods or rounds
- Limit `wantedProps` to only required properties
- Use `parseHeader()` for quick metadata checks

Sources: [documentation/js/README.md:105-152]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/node/tests/parser.test.js](src/node/tests/parser.test.js)
- [src/node/tests/zipped_testdata.zip](src/node/tests/zipped_testdata.zip)
- [src/parser/src/e2e_test.rs](src/parser/src/e2e_test.rs)
- [src/parser/src/second_pass/collect_data.rs](src/parser/src/second_pass/collect_data.rs)

</details>



This document covers the comprehensive testing and validation infrastructure for demoparser2, including end-to-end testing, cross-language validation, and automated test generation systems. The testing framework ensures parsing accuracy and consistency across Python, Node.js, and WebAssembly bindings.

For information about the core parsing architecture being tested, see [Architecture](#2). For details on the specific language bindings being validated, see [Language Bindings](#3).

## Testing Architecture Overview

The demoparser2 testing system employs a multi-layered approach combining end-to-end validation, property-based testing, and cross-language consistency checks. The architecture ensures that demo parsing produces identical results across all language bindings.

```mermaid
graph TB
    subgraph "Test Data Sources"
        DEMO["test_demo.dem<br/>Reference demo file"]
        GOLDEN["Golden JSON Files<br/>Expected outputs"]
    end
    
    subgraph "Core Testing Engine"
        E2E["e2e_test.rs<br/>End-to-end validation"]
        TESTGEN["_create_tests()<br/>Test case generation"]
        GETEST["_create_ge_tests()<br/>Game event testing"]
        DATACREATE["create_data()<br/>Reference data creation"]
    end
    
    subgraph "Language-Specific Tests"
        NODETEST["parser.test.js<br/>Node.js validation"]
        PYTEST["Python test suite<br/>PyO3 binding tests"]
        WASMTEST["WASM validation<br/>Browser compatibility"]
    end
    
    subgraph "Validation Targets"
        PROPS["Property Validation<br/>X, Y, Z coordinates<br/>weapon_name, health"]
        EVENTS["Game Event Validation<br/>player_death, bomb_planted<br/>weapon_fire"]
        METADATA["Metadata Validation<br/>Header info, player data"]
    end
    
    DEMO --> E2E
    E2E --> TESTGEN
    E2E --> GETEST
    E2E --> DATACREATE
    
    DATACREATE --> GOLDEN
    
    GOLDEN --> NODETEST
    GOLDEN --> PYTEST
    GOLDEN --> WASMTEST
    
    NODETEST --> PROPS
    NODETEST --> EVENTS
    NODETEST --> METADATA
    
    E2E --> PROPS
    E2E --> EVENTS
    E2E --> METADATA
```

Sources: [src/parser/src/e2e_test.rs:1-760](), [src/node/tests/parser.test.js:1-1610]()

## End-to-End Testing System

The core end-to-end testing is implemented in the Rust parser crate, providing comprehensive validation of parsing logic before it reaches language bindings.

### Test Data Generation

The system uses automated test generation to create comprehensive validation suites:

```mermaid
graph LR
    subgraph "Test Generation Pipeline"
        DEMOSRC["test_demo.dem<br/>Source demo file"]
        PARSERINPUTS["ParserInputs<br/>Configuration"]
        PARSER["Parser::new()<br/>Parser instance"]
        OUTPUT["DemoOutput<br/>Parsed results"]
        PROPCONTROLLER["PropController<br/>Property mapping"]
    end
    
    subgraph "Generated Test Cases"
        PROPTESTS["Property Tests<br/>Individual field validation"]
        EVENTTESTS["Event Tests<br/>Game event validation"]
        CUSTOMTESTS["Custom Prop Tests<br/>Calculated properties"]
    end
    
    DEMOSRC --> PARSERINPUTS
    PARSERINPUTS --> PARSER
    PARSER --> OUTPUT
    OUTPUT --> PROPCONTROLLER
    
    OUTPUT --> PROPTESTS
    OUTPUT --> EVENTTESTS
    OUTPUT --> CUSTOMTESTS
```

The `_create_tests()` function generates property validation tests by parsing a reference demo and creating test cases for each property:

| Test Category | Example Properties | Validation Method |
|---------------|-------------------|------------------|
| Player Coordinates | `X`, `Y`, `Z` | Cell coordinate calculation |
| Weapon Properties | `weapon_name`, `weapon_skin` | Item definition mapping |
| Game State | `is_alive`, `health`, `armor` | Entity state validation |
| Custom Properties | `velocity`, `pitch`, `yaw` | Calculated field validation |

Sources: [src/parser/src/e2e_test.rs:393-759](), [src/parser/src/e2e_test.rs:761-1080]()

### Game Event Testing

Game events are validated through the `_create_ge_tests()` function, which generates test cases for all game event types:

```mermaid
graph TB
    subgraph "Event Testing Process"
        ALLEVENTS["wanted_events: vec![\"all\"]<br/>Parse all event types"]
        EVENTPARSE["Parser with event parsing<br/>parse_ents: true"]
        EVENTOUTPUT["GameEvent collection<br/>Timestamped events"]
        EVENTFILTER["Event filtering by type<br/>player_death, bomb_planted"]
    end
    
    subgraph "Event Categories"
        PLAYEREVENTS["Player Events<br/>player_death<br/>player_hurt<br/>player_spawn"]
        WEAPONEVENTS["Weapon Events<br/>weapon_fire<br/>weapon_reload<br/>item_equip"]
        BOMBEVENTS["Bomb Events<br/>bomb_planted<br/>bomb_exploded<br/>bomb_defused"]
        UTILITYEVENTS["Utility Events<br/>flashbang_detonate<br/>smokegrenade_expired<br/>hegrenade_detonate"]
    end
    
    ALLEVENTS --> EVENTPARSE
    EVENTPARSE --> EVENTOUTPUT
    EVENTOUTPUT --> EVENTFILTER
    
    EVENTFILTER --> PLAYEREVENTS
    EVENTFILTER --> WEAPONEVENTS
    EVENTFILTER --> BOMBEVENTS
    EVENTFILTER --> UTILITYEVENTS
```

The system validates 40+ different event types, ensuring comprehensive coverage of CS2 gameplay events.

Sources: [src/parser/src/e2e_test.rs:16-391](), [src/parser/src/e2e_test.rs:328-391]()

## Cross-Language Validation Framework

The Node.js test suite provides cross-language validation by comparing parser outputs against golden JSON files.

### Property Validation Tests

Each property is tested individually to ensure consistent parsing across language bindings:

```mermaid
graph LR
    subgraph "Node.js Test Structure"
        TESTFILE["parser.test.js<br/>Test definitions"]
        PARSEFUNCS["Parse Functions<br/>parseTicks()<br/>parseEvent()<br/>parsePlayerInfo()"]
        GOLDENFILES["Golden JSON Files<br/>tests/data/per_prop/<br/>tests/data/per_event/"]
    end
    
    subgraph "Test Execution"
        DEMOPARSING["Demo Parsing<br/>filePath: test.dem"]
        JSONCOMPARE["JSON Comparison<br/>expect(result).toBe(expected)"]
        VALIDATION["Test Validation<br/>Pass/Fail result"]
    end
    
    TESTFILE --> PARSEFUNCS
    PARSEFUNCS --> DEMOPARSING
    GOLDENFILES --> JSONCOMPARE
    DEMOPARSING --> JSONCOMPARE
    JSONCOMPARE --> VALIDATION
```

### Event Testing Matrix

The system validates events with additional context properties:

| Test Function | Purpose | Example Usage |
|---------------|---------|---------------|
| `parseEvent(filePath, eventName)` | Single event validation | `parseEvent(filePath, "player_death")` |
| `parseEvents(filePath, eventList, playerProps, otherProps)` | Multi-event with context | `parseEvents(filePath, ["all"], ["X", "Y"], ["game_time"])` |
| `parseTicks(filePath, props, ticks)` | Property validation at specific ticks | `parseTicks(filePath, ["health"], wantedTicks)` |

Sources: [src/node/tests/parser.test.js:10-32](), [src/node/tests/parser.test.js:1339-1589]()

## Property Collection and Validation

The property collection system ensures accurate data extraction and validation across different entity types.

### Data Collection Architecture

```mermaid
graph TB
    subgraph "Property Collection Pipeline"
        ENTITIES["entities: Vec<Option<Entity>><br/>Game entities"]
        PLAYERS["players: AHashMap<i32, PlayerMetaData><br/>Player metadata"]
        PROPINFO["prop_infos: Vec<PropInfo><br/>Property definitions"]
        FINDPROP["find_prop()<br/>Property resolution"]
    end
    
    subgraph "Property Types"
        TICK["PropType::Tick<br/>Game tick numbers"]
        PLAYER["PropType::Player<br/>Entity properties"]
        CUSTOM["PropType::Custom<br/>Calculated properties"]
        WEAPON["PropType::Weapon<br/>Active weapon data"]
        CONTROLLER["PropType::Controller<br/>Player controller data"]
    end
    
    subgraph "Output Generation"
        PROPCOLUMN["PropColumn<br/>Columnar data storage"]
        VARIANTS["Variant enum<br/>Typed property values"]
        DATAFRAME["DataFrame output<br/>Structured results"]
    end
    
    ENTITIES --> FINDPROP
    PLAYERS --> FINDPROP
    PROPINFO --> FINDPROP
    
    FINDPROP --> TICK
    FINDPROP --> PLAYER
    FINDPROP --> CUSTOM
    FINDPROP --> WEAPON
    FINDPROP --> CONTROLLER
    
    TICK --> PROPCOLUMN
    PLAYER --> PROPCOLUMN
    CUSTOM --> PROPCOLUMN
    WEAPON --> PROPCOLUMN
    CONTROLLER --> PROPCOLUMN
    
    PROPCOLUMN --> VARIANTS
    VARIANTS --> DATAFRAME
```

### Custom Property Validation

Custom properties require special handling and validation logic:

| Custom Property | Calculation Method | Validation Approach |
|-----------------|-------------------|-------------------|
| `X`, `Y`, `Z` coordinates | `coord_from_cell(cell, offset)` | Cell-based coordinate calculation |
| `velocity` | `sqrt(x² + y²)` from position deltas | Multi-tick coordinate comparison |
| `weapon_name` | `WEAPINDICIES.get(&def_idx)` | Item definition index mapping |
| `inventory` | Weapon entity enumeration | Active weapon handle resolution |

Sources: [src/parser/src/second_pass/collect_data.rs:417-451](), [src/parser/src/second_pass/collect_data.rs:123-137]()

## Test Data and Golden Files

The testing system relies on a comprehensive set of golden files that represent expected parser output.

### Test File Organization

```mermaid
graph TB
    subgraph "Test Data Structure"
        TESTDIR["tests/data/<br/>Test data root"]
        PERPROP["per_prop/<br/>Individual property tests"]
        PEREVENT["per_event/<br/>Game event tests"]
        INTEGRATION["Integration test files<br/>eventWithProps.json<br/>eventsWithProps.json"]
    end
    
    subgraph "Property Test Files"
        COORDS["X.json, Y.json, Z.json<br/>Coordinate validation"]
        WEAPONS["active_weapon_name.json<br/>weapon_skin.json<br/>inventory.json"]
        MOVEMENT["velocity.json<br/>velocity_X.json<br/>FORWARD.json, LEFT.json"]
        GAMESTATE["health.json<br/>is_alive.json<br/>team_num.json"]
    end
    
    subgraph "Event Test Files"
        PLAYEREVENTS2["player_death.json<br/>player_hurt.json<br/>player_spawn.json"]
        BOMBEVENTS2["bomb_planted.json<br/>bomb_exploded.json<br/>bomb_defused.json"]
        UTILITYEVENTS2["flashbang_detonate.json<br/>smokegrenade_expired.json"]
    end
    
    TESTDIR --> PERPROP
    TESTDIR --> PEREVENT
    TESTDIR --> INTEGRATION
    
    PERPROP --> COORDS
    PERPROP --> WEAPONS
    PERPROP --> MOVEMENT
    PERPROP --> GAMESTATE
    
    PEREVENT --> PLAYEREVENTS2
    PEREVENT --> BOMBEVENTS2
    PEREVENT --> UTILITYEVENTS2
```

### Validation Process

Each test follows a consistent validation pattern:

1. **Parse Reference Demo**: Load `test_demo.dem` with specific parser configuration
2. **Extract Target Data**: Parse requested properties or events
3. **Compare Against Golden**: JSON comparison with expected output files
4. **Validate Consistency**: Ensure identical results across language bindings

Sources: [src/node/tests/parser.test.js:49-1337](), [src/node/tests/parser.test.js:6-7]()

## Performance and Regression Testing

The testing infrastructure includes performance validation and regression detection to ensure parsing efficiency and accuracy over time.

### Test Configuration Matrix

| Test Scenario | Parser Mode | Thread Strategy | Validation Focus |
|---------------|-------------|-----------------|------------------|
| Single-threaded E2E | `ForceSingleThreaded` | Sequential processing | Accuracy validation |
| Multi-threaded validation | Auto-detection | Parallel segments | Performance + accuracy |
| Property subset tests | Selective parsing | Optimized extraction | Targeted validation |
| Event-only parsing | Events only | Event-focused parsing | Event accuracy |

The system uses specific tick sampling for performance testing:
```
wantedTicks = (0..5).map(|x| x * 10000) // Ticks: 0, 10000, 20000, 30000, 40000
```

This sampling strategy provides comprehensive coverage while maintaining reasonable test execution times.

Sources: [src/parser/src/e2e_test.rs:321-325](), [src/parser/src/e2e_test.rs:697-700](), [src/node/tests/parser.test.js:7]()

---

# Page: End-to-End Testing

# End-to-End Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/node/tests/parser.test.js](src/node/tests/parser.test.js)
- [src/node/tests/zipped_testdata.zip](src/node/tests/zipped_testdata.zip)
- [src/parser/src/e2e_test.rs](src/parser/src/e2e_test.rs)
- [src/parser/src/second_pass/collect_data.rs](src/parser/src/second_pass/collect_data.rs)

</details>



The end-to-end testing system validates that demoparser2 produces consistent, expected output when parsing real CS2 demo files. This system tests the complete parsing pipeline from binary demo files through the Rust core to the language bindings, ensuring that changes to the parser don't break existing functionality.

For information about the core parsing architecture, see [Architecture](#2). For language binding implementation details, see [Language Bindings](#3).

## Testing Architecture

The E2E testing system operates across multiple layers of the codebase, validating both the Rust core parser and the language bindings that expose it.

```mermaid
graph TB
    subgraph "Test Data Sources"
        DEMO["test_demo.dem<br/>Reference demo file"]
        EXPECTED["tests/data/<br/>Expected output JSON files"]
    end
    
    subgraph "Test Generation (Rust)"
        CREATE_TESTS["_create_tests()<br/>Property test generator"]
        CREATE_GE_TESTS["_create_ge_tests()<br/>Game event test generator"]
        CREATE_DATA["create_data()<br/>Test data setup"]
    end
    
    subgraph "Core Testing"
        PARSER_INPUTS["ParserInputs<br/>Test configuration"]
        DEMO_OUTPUT["DemoOutput<br/>Parsed results"]
        PROP_CONTROLLER["PropController<br/>Property mapping"]
    end
    
    subgraph "Language Binding Tests"
        NODE_TESTS["parser.test.js<br/>Node.js binding tests"]
        PYTHON_TESTS["Python E2E tests<br/>(via test generation)"]
    end
    
    subgraph "Test Validation"
        PROP_TESTS["Property value assertions"]
        EVENT_TESTS["Game event assertions"]
        JSON_COMPARE["JSON output comparison"]
    end
    
    DEMO --> CREATE_TESTS
    DEMO --> CREATE_GE_TESTS
    DEMO --> NODE_TESTS
    
    CREATE_TESTS --> PARSER_INPUTS
    CREATE_GE_TESTS --> PARSER_INPUTS
    CREATE_DATA --> PROP_CONTROLLER
    
    PARSER_INPUTS --> DEMO_OUTPUT
    PROP_CONTROLLER --> DEMO_OUTPUT
    
    DEMO_OUTPUT --> PROP_TESTS
    DEMO_OUTPUT --> EVENT_TESTS
    
    NODE_TESTS --> JSON_COMPARE
    EXPECTED --> JSON_COMPARE
    
    style CREATE_TESTS fill:#e1f5fe
    style CREATE_GE_TESTS fill:#e1f5fe
    style NODE_TESTS fill:#e8f5e8
```

Sources: [src/parser/src/e2e_test.rs:1-760](), [src/node/tests/parser.test.js:1-1610]()

## Test Data Generation

The Rust core includes sophisticated test generation functionality that creates comprehensive test cases by parsing a reference demo file and capturing the expected output.

### Property Test Generation

The `_create_tests()` function generates tests for player and game properties by parsing a comprehensive set of wanted properties and comparing against expected values.

```mermaid
graph LR
    subgraph "Property Categories"
        PLAYER_PROPS["Player Properties<br/>Position, health, weapons"]
        CONTROLLER_PROPS["Controller Properties<br/>Stats, money, rank"]
        GAME_PROPS["Game State Properties<br/>Round info, bomb status"]
        CUSTOM_PROPS["Custom Properties<br/>Velocity, inventory"]
    end
    
    subgraph "Test Generation Process"
        WANTED_PROPS["wanted_player_props<br/>Property list (395-675)"]
        PARSER_CONFIG["ParserInputs<br/>Test configuration"]
        PARSE_DEMO["parse_demo()<br/>Execute parsing"]
        PROP_EXTRACTION["Property extraction<br/>from DemoOutput.df"]
    end
    
    subgraph "Output Validation"
        PROP_MAPPING["prop_controller.id_to_name<br/>ID to name mapping"]
        TEST_ASSERTIONS["Generated test assertions<br/>assert_eq! statements"]
    end
    
    PLAYER_PROPS --> WANTED_PROPS
    CONTROLLER_PROPS --> WANTED_PROPS
    GAME_PROPS --> WANTED_PROPS
    CUSTOM_PROPS --> WANTED_PROPS
    
    WANTED_PROPS --> PARSER_CONFIG
    PARSER_CONFIG --> PARSE_DEMO
    PARSE_DEMO --> PROP_EXTRACTION
    
    PROP_EXTRACTION --> PROP_MAPPING
    PROP_MAPPING --> TEST_ASSERTIONS
```

Sources: [src/parser/src/e2e_test.rs:393-759]()

### Game Event Test Generation

The `_create_ge_tests()` function generates tests for game events by parsing all events and creating assertions for each event type.

| Event Category | Example Events | Validation Method |
|---|---|---|
| Combat Events | `player_death`, `weapon_fire`, `player_hurt` | Event data comparison |
| Bomb Events | `bomb_planted`, `bomb_defused`, `bomb_exploded` | State change validation |
| Round Events | `round_start`, `round_end`, `round_mvp` | Timeline verification |
| Movement Events | `player_jump`, `player_footstep` | Position tracking |
| Utility Events | `smokegrenade_detonate`, `flashbang_detonate` | Effect validation |

Sources: [src/parser/src/e2e_test.rs:16-391]()

## Language Binding Validation

### Node.js Test Suite

The Node.js binding tests validate the JavaScript API by comparing actual output against pre-generated expected results stored as JSON files.

```mermaid
graph TB
    subgraph "Test Functions"
        PARSE_EVENT["parseEvent()<br/>Single event parsing"]
        PARSE_EVENTS["parseEvents()<br/>Multiple event parsing"]
        PARSE_TICKS["parseTicks()<br/>Tick-based data"]
        PARSE_GRENADES["parseGrenades()<br/>Projectile tracking"]
        PARSE_HEADER["parseHeader()<br/>Demo metadata"]
    end
    
    subgraph "Test Categories"
        PROP_TESTS["Property Tests<br/>Lines 49-1338"]
        EVENT_TESTS["Event Tests<br/>Lines 1339-1588"]
        VELOCITY_TESTS["Velocity Tests<br/>Lines 1590-1609"]
    end
    
    subgraph "Validation Process"
        JSON_READ["fs.readFileSync()<br/>Load expected data"]
        JSON_STRINGIFY["JSON.stringify()<br/>Normalize output"]
        EXPECT_COMPARE["expect().toBe()<br/>Assert equality"]
    end
    
    PARSE_EVENT --> EVENT_TESTS
    PARSE_TICKS --> PROP_TESTS
    PARSE_TICKS --> VELOCITY_TESTS
    
    PROP_TESTS --> JSON_READ
    EVENT_TESTS --> JSON_READ
    VELOCITY_TESTS --> JSON_READ
    
    JSON_READ --> JSON_STRINGIFY
    JSON_STRINGIFY --> EXPECT_COMPARE
```

Sources: [src/node/tests/parser.test.js:1-1610]()

### Test Data Organization

The Node.js tests rely on a structured directory of expected output files:

```
tests/data/
├── per_prop/          # Individual property test data
│   ├── X.json
│   ├── Y.json
│   ├── health.json
│   └── ...
├── per_event/         # Individual event test data
│   ├── player_death.json
│   ├── bomb_planted.json
│   └── ...
└── composite/         # Multi-property/event tests
    ├── eventWithProps.json
    └── eventsWithProps.json
```

Sources: [src/node/tests/parser.test.js:10-44]()

## Test Configuration and Setup

### Core Parser Configuration

The test system uses a comprehensive `ParserInputs` configuration that specifies exactly what data to extract during parsing.

```mermaid
graph LR
    subgraph "Parser Configuration"
        WANTED_PROPS["wanted_player_props<br/>Property list"]
        WANTED_EVENTS["wanted_events<br/>Event list"]
        WANTED_TICKS["wanted_ticks<br/>Tick intervals"]
        HUFFMAN_TABLE["huffman_lookup_table<br/>Decompression data"]
    end
    
    subgraph "Parser Settings"
        PARSE_MODE["ParsingMode::ForceSingleThreaded<br/>Deterministic execution"]
        PARSE_ENTS["parse_ents: true<br/>Entity parsing"]
        PARSE_PROJECTILES["parse_projectiles: false<br/>Grenade tracking"]
    end
    
    subgraph "Output Control"
        ORDER_BY_STEAMID["order_by_steamid: false<br/>Data organization"]
        ONLY_HEADER["only_header: false<br/>Full parsing"]
        LIST_PROPS["list_props: false<br/>Property discovery"]
    end
    
    WANTED_PROPS --> PARSE_MODE
    WANTED_EVENTS --> PARSE_MODE
    WANTED_TICKS --> PARSE_MODE
    HUFFMAN_TABLE --> PARSE_MODE
    
    PARSE_MODE --> ORDER_BY_STEAMID
    PARSE_ENTS --> ORDER_BY_STEAMID
    PARSE_PROJECTILES --> ORDER_BY_STEAMID
```

Sources: [src/parser/src/e2e_test.rs:302-319](), [src/parser/src/e2e_test.rs:678-695]()

### Property Coverage

The E2E tests cover an extensive range of game properties, ensuring comprehensive validation of the parsing system.

| Property Type | Count | Examples |
|---|---|---|
| Player Movement | 25+ | `X`, `Y`, `Z`, `velocity`, `pitch`, `yaw` |
| Player State | 30+ | `health`, `armor`, `is_alive`, `is_scoped` |
| Weapon Data | 40+ | `active_weapon_name`, `weapon_skin`, `ammo` |
| Game Rules | 20+ | `round_time`, `bomb_planted`, `game_phase` |
| Player Stats | 35+ | `kills_total`, `deaths_total`, `mvps` |
| Team Data | 15+ | `team_score`, `team_name`, `team_rounds_total` |

Sources: [src/parser/src/e2e_test.rs:17-297](), [src/node/tests/parser.test.js:49-1338]()

## Test Execution Flow

### Rust Core Test Generation

The test generation process creates deterministic test cases by parsing a reference demo file with known content.

```mermaid
sequenceDiagram
    participant TG as "Test Generator"
    participant PI as "ParserInputs"
    participant P as "Parser"
    participant DO as "DemoOutput"
    participant TC as "Test Cases"
    
    TG->>PI: "Configure wanted properties"
    TG->>P: "new(settings, ForceSingleThreaded)"
    TG->>P: "parse_demo(test_demo.dem)"
    P->>DO: "Return parsed data"
    DO->>TG: "Access df, game_events"
    TG->>TC: "Generate assert_eq! statements"
    
    Note over TG,TC: "Creates reproducible test cases<br/>from actual demo parsing"
```

Sources: [src/parser/src/e2e_test.rs:321-326](), [src/parser/src/e2e_test.rs:697-700]()

### Node.js Test Execution

The Node.js tests execute against the compiled bindings and validate output consistency.

```mermaid
sequenceDiagram
    participant NT as "Node Test"
    participant NB as "Node Binding"
    participant RC as "Rust Core"
    participant ED as "Expected Data"
    
    NT->>NB: "parseTicks(filePath, props, ticks)"
    NB->>RC: "Call Rust parser"
    RC->>NB: "Return parsed data"
    NB->>NT: "JSON output"
    NT->>ED: "Load expected JSON"
    NT->>NT: "JSON.stringify() comparison"
    
    Note over NT,ED: "Validates cross-language<br/>data consistency"
```

Sources: [src/node/tests/parser.test.js:51-52]()

## Data Validation Strategies

### Property Value Validation

The system validates property values by comparing parsed output against known expected values, ensuring that game state is correctly extracted.

### Event Sequence Validation

Game events are validated not just for their content but for their sequence and timing, ensuring that the temporal aspects of the game are correctly captured.

### Cross-Language Consistency

The E2E tests ensure that the same demo file produces identical output across different language bindings, validating the integrity of the binding layer.

Sources: [src/parser/src/e2e_test.rs:730-758](), [src/node/tests/parser.test.js:10-46]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [README.md](README.md)
- [src/node/readme.md](src/node/readme.md)
- [src/parser/README.md](src/parser/README.md)
- [src/python/Cargo.toml](src/python/Cargo.toml)
- [src/python/README.md](src/python/README.md)
- [src/python/pyproject.toml](src/python/pyproject.toml)

</details>



This guide provides instructions for developers contributing to demoparser2, covering development environment setup, build processes, testing procedures, and the CI/CD pipeline. It focuses on the multi-language build system that produces Python wheels, Node.js packages, and WebAssembly bindings from a single Rust codebase.

For API usage documentation, see [Python API](#4.1) and [Node.js API](#4.2). For testing methodology, see [Testing and Validation](#5).

## Development Environment Setup

The demoparser2 project requires several tools and dependencies for development across multiple language targets.

### Core Dependencies

The build system requires these essential components:

| Tool | Purpose | Required For |
|------|---------|--------------|
| Rust toolchain (stable) | Core parser compilation | All targets |
| Protocol Buffers compiler (`protoc`) | CS2 protobuf generation | All targets |
| Python 3.8+ | Python binding development | Python target |
| Node.js/Yarn | Node.js binding development | Node.js target |
| Maturin | Python wheel building | Python target |

### Development Environment Diagram

```mermaid
graph TB
    subgraph "Development Dependencies"
        RUST["Rust Toolchain<br/>(stable)"]
        PROTOC["Protocol Compiler<br/>(protoc)"]
        PYTHON["Python 3.8+<br/>(development)"]
        NODEJS["Node.js/Yarn<br/>(development)"]
        MATURIN["Maturin<br/>(Python wheel builder)"]
    end
    
    subgraph "Core Crates"
        PARSER["parser crate<br/>src/parser/"]
        CSGOPROTO["csgoproto crate<br/>src/csgoproto/"]
    end
    
    subgraph "Language Bindings"
        PYBINDING["Python Binding<br/>src/python/"]
        NODEBINDING["Node.js Binding<br/>src/node/"]
        WASMBINDING["WASM Binding<br/>src/wasm/"]
    end
    
    subgraph "Build Outputs"
        WHEELS["Python Wheels<br/>.whl files"]
        NPMPACKAGE["NPM Package<br/>.tgz files"]
        WASMPACKAGE["WASM Package<br/>.wasm files"]
    end
    
    RUST --> PARSER
    PROTOC --> CSGOPROTO
    PARSER --> PYBINDING
    PARSER --> NODEBINDING
    PARSER --> WASMBINDING
    CSGOPROTO --> PYBINDING
    CSGOPROTO --> NODEBINDING
    CSGOPROTO --> WASMBINDING
    
    PYTHON --> MATURIN
    MATURIN --> PYBINDING
    PYBINDING --> WHEELS
    
    NODEJS --> NODEBINDING
    NODEBINDING --> NPMPACKAGE
    
    RUST --> WASMBINDING
    WASMBINDING --> WASMPACKAGE
```

Sources: [src/python/Cargo.toml:13-27](), [.github/workflows/ci.yml:26-27](), [.github/workflows/deploy.yml:30-31]()

### Local Development Setup

For Rust core development, the parser can be built and tested independently:

```bash
cd src/parser
cargo build --release
cargo test --release
```

For Python binding development:

```bash
cd src/python
python3 -m venv .venv
source .venv/bin/activate
pip install maturin
maturin develop --release
```

For Node.js binding development:

```bash
cd src/node
yarn build
```

Sources: [src/parser/README.md:1-8](), [src/python/README.md:1-6](), [src/node/readme.md:1-4]()

## Build System Architecture

The demoparser2 build system uses a multi-stage approach to produce artifacts for different target platforms and languages.

### Build Dependency Flow

```mermaid
graph LR
    subgraph "Source Generation"
        PROTOFILES["CS2 Protocol Files<br/>.proto definitions"]
        PROTOC_STEP["protoc compilation"]
        RUSTPROTOS["Generated Rust Code<br/>csgoproto crate"]
    end
    
    subgraph "Core Compilation"
        PARSERRUSTCODE["Parser Rust Code<br/>src/parser/"]
        CARGOBUILD["cargo build"]
        STATICLIB["Static Library<br/>libparser.a"]
    end
    
    subgraph "Python Target"
        PYBINDINGCODE["Python Binding Code<br/>src/python/"]
        MATURINBUILD["maturin build"]
        PYTHONWHEEL["Python Wheel<br/>.whl file"]
    end
    
    subgraph "Node.js Target"
        NODEBINDINGCODE["Node.js Binding Code<br/>src/node/"]
        NAPIBUILD["napi build"]
        NODEPACKAGE["Node Package<br/>.tgz file"]
    end
    
    PROTOFILES --> PROTOC_STEP
    PROTOC_STEP --> RUSTPROTOS
    
    RUSTPROTOS --> PARSERRUSTCODE
    PARSERRUSTCODE --> CARGOBUILD
    CARGOBUILD --> STATICLIB
    
    STATICLIB --> PYBINDINGCODE
    PYBINDINGCODE --> MATURINBUILD
    MATURINBUILD --> PYTHONWHEEL
    
    STATICLIB --> NODEBINDINGCODE
    NODEBINDINGCODE --> NAPIBUILD
    NAPIBUILD --> NODEPACKAGE
```

Sources: [src/python/Cargo.toml:23-27](), [src/python/pyproject.toml:1-3]()

### Cargo Configuration

The Python binding uses specific Cargo configuration for PyO3 integration:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `crate-type` | `["cdylib"]` | Dynamic library for Python |
| `pyo3` version | `0.22` | Python extension support |
| `polars` version | `0.41.2` | DataFrame output format |
| `parser` dependency | Local path | Core parsing logic |
| `csgoproto` dependency | Local path | Protocol definitions |

Sources: [src/python/Cargo.toml:7-27]()

## Testing Framework

The testing system validates functionality across multiple Python versions and target architectures using a matrix-based approach.

### Testing Matrix Configuration

```mermaid
graph TB
    subgraph "Test Triggers"
        PR["Pull Request Target<br/>to main branch"]
        TAGPUSH["Version Tag Push<br/>v[0-9]+.[0-9]+.[0-9]+"]
    end
    
    subgraph "Test Matrix"
        RUST_TEST["Rust Parser Tests<br/>Ubuntu latest"]
        PY_MATRIX["Python Matrix Tests<br/>Ubuntu latest"]
    end
    
    subgraph "Python Test Matrix"
        PY38["Python 3.8"]
        PY39["Python 3.9"] 
        PY310["Python 3.10"]
        PY311["Python 3.11"]
        PY312["Python 3.12"]
        PY313["Python 3.13"]
    end
    
    subgraph "Test Types"
        SIGNATURE["Signature Tests<br/>MyPy validation"]
        STUBTEST["Stub Tests<br/>Type checking"]
        E2E["End-to-End Tests<br/>Demo parsing validation"]
    end
    
    PR --> RUST_TEST
    PR --> PY_MATRIX
    
    PY_MATRIX --> PY38
    PY_MATRIX --> PY39
    PY_MATRIX --> PY310
    PY_MATRIX --> PY311
    PY_MATRIX --> PY312
    PY_MATRIX --> PY313
    
    PY38 --> SIGNATURE
    PY38 --> STUBTEST
    PY38 --> E2E
    
    PY39 --> SIGNATURE
    PY39 --> STUBTEST
    PY39 --> E2E
```

Sources: [.github/workflows/ci.yml:32-37](), [.github/workflows/ci.yml:63-72]()

### Test Execution Pipeline

The CI system executes tests through these stages:

1. **Rust Core Tests**: Validates core parser functionality
2. **Python Binding Tests**: Tests Python-specific integration
3. **Signature Validation**: Ensures type safety with MyPy
4. **Stub Testing**: Validates Python stub files

The test commands executed for Python bindings:

```bash
maturin develop
python3 tests/signature_tests.py
python3 -m mypy.stubtest demoparser2 --allowlist tests/mypy-stubtest-allowlist.txt
```

Sources: [.github/workflows/ci.yml:68-72]()

## CI/CD Pipeline

The continuous integration and deployment pipeline handles multi-platform builds and automated releases to package repositories.

### Multi-Platform Build Matrix

```mermaid
graph TB
    subgraph "Trigger Conditions"
        VERSIONTAG["Version Tag<br/>v[0-9]+.[0-9]+.[0-9]+"]
    end
    
    subgraph "Platform Matrix"
        WINDOWS["Windows Latest<br/>windows-latest"]
        LINUX["Ubuntu Latest<br/>ubuntu-latest"]
        MACOS["macOS Latest<br/>macos-latest"]
    end
    
    subgraph "Architecture Matrix"
        X86["x86 (32-bit)"]
        X64["x64 (64-bit)"]
        AARCH64["aarch64 (ARM64)"]
    end
    
    subgraph "Python Version Matrix"
        PY38_DEPLOY["Python 3.8"]
        PY39_DEPLOY["Python 3.9"]
        PY310_DEPLOY["Python 3.10"]
        PY311_DEPLOY["Python 3.11"]
        PY312_DEPLOY["Python 3.12"]
        PY313_DEPLOY["Python 3.13"]
    end
    
    subgraph "Build Outputs"
        PYPI_PUBLISH["PyPI Publication<br/>Python wheels"]
        NPM_PUBLISH["NPM Publication<br/>Node.js packages"]
    end
    
    VERSIONTAG --> WINDOWS
    VERSIONTAG --> LINUX
    VERSIONTAG --> MACOS
    
    WINDOWS --> X86
    WINDOWS --> X64
    LINUX --> X64
    LINUX --> AARCH64
    MACOS --> X64
    MACOS --> AARCH64
    
    X86 --> PY38_DEPLOY
    X64 --> PY38_DEPLOY
    AARCH64 --> PY38_DEPLOY
    
    PY38_DEPLOY --> PYPI_PUBLISH
    PY39_DEPLOY --> PYPI_PUBLISH
    PY310_DEPLOY --> PYPI_PUBLISH
    PY311_DEPLOY --> PYPI_PUBLISH
    PY312_DEPLOY --> PYPI_PUBLISH
    PY313_DEPLOY --> PYPI_PUBLISH
    
    PYPI_PUBLISH --> NPM_PUBLISH
```

Sources: [.github/workflows/deploy.yml:13-18](), [.github/workflows/deploy.yml:48-53](), [.github/workflows/deploy.yml:92-97]()

### Platform-Specific Build Configuration

Each platform requires specific dependency installation:

| Platform | Protoc Installation | Cross-compilation |
|----------|-------------------|-------------------|
| Windows | `arduino/setup-protoc@v3` | Native compilation |
| Linux x86_64 | Manual protoc download | CentOS-based containers |
| Linux aarch64 | `apt-get install protobuf-compiler` | Debian-based containers |
| macOS | `brew install protobuf` | Native compilation |

The deployment uses `maturin-action` with platform-specific arguments:

- Windows: `--target ${{ matrix.target }} -i ${{ matrix.python-version }}`
- Linux: `--no-default-features --target ${{ matrix.target }}`
- macOS: `--target ${{ matrix.target }} -i ${{ matrix.python-version }}`

Sources: [.github/workflows/deploy.yml:73-89](), [.github/workflows/deploy.yml:110-112]()

### Release Process

The automated release process triggers on version tags matching the pattern `v[0-9]+.[0-9]+.[0-9]+`. The pipeline:

1. **Build Matrix Execution**: Builds for all platform/Python version combinations
2. **Wheel Generation**: Creates platform-specific Python wheels using Maturin
3. **PyPI Publication**: Uploads wheels to PyPI with skip-existing flag
4. **NPM Publication**: Publishes Node.js packages to NPM registry

Authentication uses:
- `MATURIN_PYPI_TOKEN` secret for PyPI publication
- `id-token: write` permission for trusted publishing

Sources: [.github/workflows/deploy.yml:4-6](), [.github/workflows/deploy.yml:8-10](), [.github/workflows/deploy.yml:42]()

---

# Page: Setup and Building

# Setup and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/node/readme.md](src/node/readme.md)
- [src/parser/README.md](src/parser/README.md)
- [src/python/README.md](src/python/README.md)
- [src/python/pyproject.toml](src/python/pyproject.toml)

</details>



This document covers the complete setup and build process for the demoparser2 development environment. It includes instructions for building the Rust core, language bindings, and understanding the multi-target compilation pipeline.

For information about the CI/CD automation and release process, see [CI/CD Pipeline](#6.2). For details about the testing infrastructure that validates builds, see [Testing and Validation](#5).

## Prerequisites and Dependencies

The demoparser2 build system requires several tools and dependencies across different language ecosystems due to its multi-language binding architecture.

### Required System Dependencies

| Tool | Purpose | Minimum Version |
|------|---------|----------------|
| Rust | Core parser compilation | Latest stable |
| Protocol Buffers Compiler (`protoc`) | CS2 protobuf definition compilation | 3.0+ |
| Python | Python binding development | 3.8+ |
| Node.js | Node.js binding development | 14+ |
| Yarn | Node.js package management | Latest |

### Build Tool Dependencies

```mermaid
graph TB
    subgraph "Core Build Tools"
        CARGO["cargo<br/>Rust package manager"]
        PROTOC["protoc<br/>Protocol buffer compiler"]
    end
    
    subgraph "Python Build Chain"
        MATURIN["maturin<br/>Python-Rust bridge builder"]
        PIP["pip<br/>Python package installer"]
    end
    
    subgraph "Node.js Build Chain"
        NAPI["@napi-rs/cli<br/>Node.js native addon builder"]
        YARN["yarn<br/>Node.js package manager"]
    end
    
    subgraph "WebAssembly Build Chain"
        WASM_PACK["wasm-pack<br/>WebAssembly builder"]
        WASM_BINDGEN["wasm-bindgen<br/>JS-WASM bridge generator"]
    end
    
    CARGO --> PROTOC
    MATURIN --> CARGO
    NAPI --> CARGO
    WASM_PACK --> CARGO
    WASM_PACK --> WASM_BINDGEN
    
    style CARGO fill:#f9f9f9
    style MATURIN fill:#f9f9f9
    style NAPI fill:#f9f9f9
    style WASM_PACK fill:#f9f9f9
```

**Sources:** [src/python/pyproject.toml:1-24](), [src/node/readme.md:1-11](), [src/parser/README.md:1-8]()

## Core Rust Build System

The Rust core parser forms the foundation of all language bindings and must be built first. The core consists of multiple interconnected crates.

### Crate Architecture and Dependencies

```mermaid
graph TB
    subgraph "Workspace Crates"
        PARSER["parser<br/>Core parsing logic"]
        CSGOPROTO["csgoproto<br/>CS2 protobuf definitions"]
        DEMOPARSER2["demoparser2<br/>Main orchestrator crate"]
    end
    
    subgraph "External Dependencies"
        AHASH["ahash<br/>High-performance hashing"]
        MEMMAP["memmap2<br/>Memory-mapped file access"]
        BITREADER["bitreader<br/>Bit-level data reading"]
        PROTOBUF["protobuf<br/>Protocol buffer runtime"]
        POLARS["polars<br/>DataFrame operations"]
    end
    
    subgraph "Build Artifacts"
        STATIC_LIB["libparser.a<br/>Static library"]
        DYNAMIC_LIB["libparser.so/.dll<br/>Dynamic library"]
        RLIB["libparser.rlib<br/>Rust library format"]
    end
    
    PARSER --> AHASH
    PARSER --> MEMMAP
    PARSER --> BITREADER
    PARSER --> CSGOPROTO
    
    CSGOPROTO --> PROTOBUF
    DEMOPARSER2 --> PARSER
    DEMOPARSER2 --> POLARS
    
    DEMOPARSER2 --> STATIC_LIB
    DEMOPARSER2 --> DYNAMIC_LIB
    DEMOPARSER2 --> RLIB
    
    style PARSER fill:#f9f9f9
    style CSGOPROTO fill:#f9f9f9
    style DEMOPARSER2 fill:#f9f9f9
```

### Basic Rust Build Commands

To build the core Rust parser:

```bash
# Development build
cargo build

# Optimized release build
cargo build --release

# Run tests
cargo test --release
```

The build process compiles the multi-crate workspace defined in the root `Cargo.toml`, with the `parser` crate containing the core parsing logic as shown in [src/parser/README.md:1-8]().

**Sources:** [src/parser/README.md:1-8](), [src/python/pyproject.toml:16-24]()

## Language Binding Build Systems

Each language binding uses a specialized build tool that bridges the Rust core with the target language runtime.

### Python Binding Build Process

The Python binding uses `maturin` to create Python wheels that contain the compiled Rust code:

```bash
# Development installation (builds and installs to current environment)
maturin develop --release

# Build wheel packages for distribution
maturin build --release
```

The build configuration is defined in [src/python/pyproject.toml:1-24](), which specifies:
- Build system requirements: `maturin>=1.0,<2.0`
- Python version compatibility: `>=3.8`
- Runtime dependencies: `pandas>=1.5.0`, `numpy`, `polars`, `pyarrow`, `tqdm`

### Node.js Binding Build Process

The Node.js binding uses NAPI-RS for native addon compilation:

```bash
# Build the Node.js native addon
yarn build
```

After building, the module can be imported as shown in [src/node/readme.md:6-10]():

```javascript
var {parseEvent, parseTicks} = require('./index');
```

### Multi-Target Build Coordination

```mermaid
graph LR
    subgraph "Source Code"
        RUST_CORE["Rust Core<br/>src/parser/"]
        PY_BINDING["Python Binding<br/>src/python/"]
        NODE_BINDING["Node.js Binding<br/>src/node/"]
        WASM_BINDING["WASM Binding<br/>src/wasm/"]
    end
    
    subgraph "Build Tools"
        CARGO_BUILD["cargo build"]
        MATURIN_BUILD["maturin develop"]
        YARN_BUILD["yarn build"]
        WASM_PACK_BUILD["wasm-pack build"]
    end
    
    subgraph "Build Outputs"
        RUST_LIB["Rust Libraries<br/>.rlib, .a, .so"]
        PY_WHEEL["Python Wheels<br/>.whl files"]
        NODE_ADDON["Node.js Addon<br/>.node files"]
        WASM_PKG["WASM Package<br/>.wasm + .js"]
    end
    
    RUST_CORE --> CARGO_BUILD
    PY_BINDING --> MATURIN_BUILD
    NODE_BINDING --> YARN_BUILD
    WASM_BINDING --> WASM_PACK_BUILD
    
    CARGO_BUILD --> RUST_LIB
    MATURIN_BUILD --> PY_WHEEL
    YARN_BUILD --> NODE_ADDON
    WASM_PACK_BUILD --> WASM_PKG
    
    MATURIN_BUILD -.-> CARGO_BUILD
    YARN_BUILD -.-> CARGO_BUILD
    WASM_PACK_BUILD -.-> CARGO_BUILD
    
    style RUST_CORE fill:#f9f9f9
    style CARGO_BUILD fill:#f9f9f9
```

**Sources:** [src/python/README.md:1-6](), [src/node/readme.md:1-11](), [src/python/pyproject.toml:1-9]()

## Development Workflow

### Rust Core Development

For developing the core parser functionality, a standalone Rust main function can be used as described in [src/parser/README.md:11-56]():

```rust
// Example development setup in src/main.rs
use parser::first_pass::parser_settings::ParserInputs;
use parser::parse_demo::Parser;
use parser::second_pass::parser_settings::create_huffman_lookup_table;

fn main() {
    let settings = ParserInputs {
        wanted_players: vec![],
        wanted_player_props: vec!["X".to_string()],
        wanted_events: vec!["player_death".to_string()],
        // ... other settings
    };
    let mut parser = Parser::new(settings, parser::parse_demo::ParsingMode::Normal);
    // Parse demo file...
}
```

Development commands:
```bash
# Run with debug output
cargo run --release -- -debug true

# Build and run development main
cargo run --release
```

### Language Binding Development

For rapid iteration on language bindings:

```bash
# Python: Rebuild and reinstall in development environment
maturin develop --release

# Node.js: Rebuild native addon
yarn build

# Test both bindings with same demo file
python test_script.py
node test_script.js
```

### Protocol Buffer Compilation

The `csgoproto` crate contains CS2 protobuf definitions that must be compiled during the build process. This happens automatically when building any component that depends on the core parser.

**Sources:** [src/parser/README.md:11-56](), [src/python/pyproject.toml:20-21]()

## Build Configuration and Profile Settings

### Rust Build Profiles

The project uses specific Rust build profiles optimized for different use cases:

```toml
[profile.dev]
overflow-checks = false
```

This configuration in [src/python/pyproject.toml:23-24]() disables overflow checks in development builds for better performance during development iterations.

### Cross-Platform Considerations

The build system supports multiple target platforms:

| Platform | Target Triple | Special Requirements |
|----------|---------------|---------------------|
| Linux x86_64 | `x86_64-unknown-linux-gnu` | Standard toolchain |
| Linux ARM64 | `aarch64-unknown-linux-gnu` | Cross-compilation setup |
| Windows x64 | `x86_64-pc-windows-msvc` | MSVC toolchain |
| Windows x86 | `i686-pc-windows-msvc` | 32-bit MSVC toolchain |
| macOS Intel | `x86_64-apple-darwin` | Xcode command line tools |
| macOS Apple Silicon | `aarch64-apple-darwin` | ARM64 toolchain |

**Sources:** [src/python/pyproject.toml:23-24]()

## Troubleshooting Common Build Issues

### Protocol Buffer Compilation Errors

If `protoc` is not found in PATH:
```bash
# Install protobuf compiler
# Ubuntu/Debian
sudo apt-get install protobuf-compiler

# macOS
brew install protobuf

# Windows
# Download from https://github.com/protocolbuffers/protobuf/releases
```

### Python Binding Issues

Common `maturin` build failures:
- **Missing Python headers**: Install `python3-dev` package
- **Incompatible Python version**: Ensure Python 3.8+ is active
- **Missing Rust toolchain**: Install via `rustup`

### Node.js Binding Issues

Common NAPI-RS build failures:
- **Node.js version mismatch**: Use Node.js 14+ 
- **Missing build tools**: Install platform-specific build tools (Visual Studio Build Tools on Windows, build-essential on Linux)

**Sources:** [src/parser/README.md:1-8](), [src/python/README.md:1-6](), [src/node/readme.md:1-11]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [README.md](README.md)
- [src/python/Cargo.toml](src/python/Cargo.toml)

</details>



This document covers the continuous integration and deployment infrastructure for demoparser2, including automated testing, cross-platform builds, and package publishing workflows. The CI/CD system ensures code quality through comprehensive testing and automates the release process across multiple platforms and Python versions.

For information about the testing frameworks and validation strategies used within the CI/CD pipeline, see [Testing and Validation](#5).

## Pipeline Overview

The demoparser2 CI/CD system consists of two primary GitHub Actions workflows that handle different stages of the development lifecycle:

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request to main"]
        TAG["Version Tag Push<br/>v[0-9]+.[0-9]+.[0-9]+"]
    end
    
    subgraph "CI Workflow (.github/workflows/ci.yml)"
        BUILD_TEST["build_and_test Job<br/>Rust Core Testing"]
        PY_TEST["test_python_bindings Job<br/>Python Matrix Testing"]
    end
    
    subgraph "Deploy Workflow (.github/workflows/deploy.yml)"
        WIN_BUILD["windows Job<br/>Windows Wheel Building"]
        LINUX_BUILD["linux Job<br/>Linux Wheel Building"]
        MAC_BUILD["macos Job<br/>macOS Wheel Building"]
    end
    
    subgraph "Publication Targets"
        PYPI["PyPI Package Registry<br/>Python wheel distribution"]
    end
    
    PR --> BUILD_TEST
    PR --> PY_TEST
    
    TAG --> WIN_BUILD
    TAG --> LINUX_BUILD
    TAG --> MAC_BUILD
    
    WIN_BUILD --> PYPI
    LINUX_BUILD --> PYPI
    MAC_BUILD --> PYPI
```

**CI Workflow Trigger and Structure**

Sources: [.github/workflows/ci.yml:1-73]()

## Testing Matrix Configuration

The CI pipeline implements comprehensive testing across multiple dimensions to ensure compatibility and reliability:

### Python Version Matrix

The Python binding tests execute across six Python versions to maintain broad compatibility:

| Python Version | Test Coverage | Status |
|----------------|---------------|---------|
| 3.8 | Full test suite + MyPy | Required |
| 3.9 | Full test suite + MyPy | Required |
| 3.10 | Full test suite + MyPy | Required |
| 3.11 | Full test suite + MyPy | Required |
| 3.12 | Full test suite + MyPy | Required |
| 3.13 | Full test suite + MyPy | Required |

```mermaid
graph LR
    subgraph "Python Matrix Strategy"
        STRATEGY["strategy.matrix.python-version"]
        PY38["Python 3.8"]
        PY39["Python 3.9"]
        PY310["Python 3.10"]
        PY311["Python 3.11"]
        PY312["Python 3.12"]
        PY313["Python 3.13"]
    end
    
    subgraph "Test Execution Steps"
        VENV["python3 -m venv .venv"]
        MATURIN["maturin develop"]
        SIG_TEST["signature_tests.py"]
        MYPY["mypy.stubtest demoparser2"]
    end
    
    STRATEGY --> PY38
    STRATEGY --> PY39
    STRATEGY --> PY310
    STRATEGY --> PY311
    STRATEGY --> PY312
    STRATEGY --> PY313
    
    PY38 --> VENV
    PY39 --> VENV
    PY310 --> VENV
    PY311 --> VENV
    PY312 --> VENV
    PY313 --> VENV
    
    VENV --> MATURIN
    MATURIN --> SIG_TEST
    SIG_TEST --> MYPY
```

**Python Version Testing Matrix**

Sources: [.github/workflows/ci.yml:35-72]()

### Platform and Architecture Matrix

The deployment pipeline builds wheels for three major platforms with multiple architecture targets:

| Platform | Architectures | Python Versions | Special Requirements |
|----------|---------------|-----------------|---------------------|
| Windows | x86, x64 | 3.8-3.13 | Visual Studio toolchain |
| Linux | x86_64, aarch64 | 3.7-3.13 | Cross-compilation support |
| macOS | x86_64, aarch64 | 3.7-3.13 | Universal2 wheels |

Sources: [.github/workflows/deploy.yml:13-122]()

## Dependency Management and Build Tools

### Core Build Dependencies

The CI/CD pipeline manages several critical dependencies required for building the Rust core and Python bindings:

```mermaid
graph TB
    subgraph "System Dependencies"
        RUST["Rust Toolchain<br/>actions-rs/toolchain@v1"]
        PROTOC["Protocol Buffers Compiler<br/>arduino/setup-protoc@v3"]
        PYTHON["Python Runtime<br/>actions/setup-python@v5"]
    end
    
    subgraph "Build Tools"
        CARGO["cargo"]
        MATURIN["maturin"]
        PYO3["PyO3/maturin-action@v1"]
    end
    
    subgraph "Testing Dependencies"
        MYPY["mypy + pandas-stubs"]
        PATCHELF["patchelf"]
        VENV["Virtual Environment"]
    end
    
    subgraph "Platform Specific"
        WIN_MSVC["MSVC Compiler"]
        LINUX_CROSS["Cross-compilation Tools"]
        MAC_BREW["Homebrew protobuf"]
    end
    
    RUST --> CARGO
    PROTOC --> CARGO
    PYTHON --> MATURIN
    
    CARGO --> PYO3
    MATURIN --> PYO3
    
    PYTHON --> MYPY
    PYTHON --> VENV
    
    WIN_MSVC -.-> PYO3
    LINUX_CROSS -.-> PYO3
    MAC_BREW -.-> PYO3
```

**Build Dependency Chain**

Sources: [.github/workflows/ci.yml:22-27](), [.github/workflows/ci.yml:54-61](), [.github/workflows/deploy.yml:24-32]()

### Protobuf Compiler Installation

The pipeline handles protobuf compiler installation differently across platforms due to varying package management systems:

**Linux Platform Strategy:**
- aarch64: Uses Debian-based package manager (`apt-get install protobuf-compiler`)
- x86/x86_64: Downloads and installs protoc binary manually due to CentOS base images

**macOS Platform Strategy:**
- Uses Homebrew package manager (`brew install protobuf`)

**Windows Platform Strategy:**
- Uses the `arduino/setup-protoc@v3` action for consistent installation

Sources: [.github/workflows/deploy.yml:73-89](), [.github/workflows/deploy.yml:109-112]()

## Wheel Building and Publishing

### Maturin Integration

The deployment pipeline uses `PyO3/maturin-action@v1` to handle the complex process of building Python wheels from Rust code:

```mermaid
graph LR
    subgraph "Maturin Configuration"
        MANIFEST["src/python/Cargo.toml"]
        TARGET["Target Architecture"]
        PYTHON_VER["Python Version"]
    end
    
    subgraph "Build Process"
        COMPILE["Rust Compilation"]
        BIND["Python Binding Generation"]
        WHEEL["Wheel Package Creation"]
    end
    
    subgraph "Publication"
        PYPI_TOKEN["MATURIN_PYPI_TOKEN"]
        UPLOAD["PyPI Upload"]
        SKIP_EXISTING["--skip-existing Flag"]
    end
    
    MANIFEST --> COMPILE
    TARGET --> COMPILE
    PYTHON_VER --> BIND
    
    COMPILE --> BIND
    BIND --> WHEEL
    
    WHEEL --> PYPI_TOKEN
    PYPI_TOKEN --> UPLOAD
    SKIP_EXISTING --> UPLOAD
```

**Maturin Wheel Building Process**

### Platform-Specific Build Arguments

Each platform requires specific maturin arguments to handle different compilation requirements:

**Windows:**
```bash
-i ${{ matrix.python-version }} --no-sdist --skip-existing -m src/python/Cargo.toml
```

**Linux:**
```bash
--no-default-features -i ${{ matrix.python-version }} --no-sdist --skip-existing -m src/python/Cargo.toml
```

**macOS:**
```bash
-i ${{ matrix.python-version }} --no-sdist --skip-existing -m src/python/Cargo.toml
```

The `--no-default-features` flag for Linux disables voice processing features that may not be compatible with all Linux distributions.

Sources: [.github/workflows/deploy.yml:46](), [.github/workflows/deploy.yml:72](), [.github/workflows/deploy.yml:121]()

## Security and Permissions

### Repository Permissions

The deploy workflow operates with minimal required permissions for security:

```yaml
permissions:
  contents: read
  id-token: write
```

The `id-token: write` permission enables OpenID Connect token generation for secure PyPI publishing without long-lived API tokens.

### Secret Management

The pipeline uses GitHub repository secrets for secure credential management:

- `PYPI_API_TOKEN`: Secure token for PyPI package publishing
- Accessed via `${{ secrets.PYPI_API_TOKEN }}` in workflow environment variables

Sources: [.github/workflows/deploy.yml:8-10](), [.github/workflows/deploy.yml:42]()

## Release Automation

### Version Tag Triggers

The deployment pipeline activates automatically when version tags following semantic versioning are pushed:

**Tag Pattern:** `v[0-9]+.[0-9]+.[0-9]+`

**Examples:**
- `v0.39.0` (matches)
- `v1.2.3` (matches)
- `v0.1.0-beta` (does not match)

The current package version is maintained in [src/python/Cargo.toml:3]() and must be updated manually before creating release tags.

### Parallel Platform Builds

The deployment workflow executes platform builds in parallel to minimize release time:

```mermaid
graph TB
    subgraph "Release Tag Event"
        TAG_PUSH["git push origin v0.39.0"]
    end
    
    subgraph "Parallel Build Jobs"
        WIN_JOB["windows Job<br/>6 Python × 2 Arch = 12 builds"]
        LINUX_JOB["linux Job<br/>7 Python × 2 Arch = 14 builds"]
        MAC_JOB["macos Job<br/>7 Python × 2 Arch = 14 builds"]
    end
    
    subgraph "Publication Results"
        TOTAL_WHEELS["Total: 40 wheels published<br/>--skip-existing prevents duplicates"]
    end
    
    TAG_PUSH --> WIN_JOB
    TAG_PUSH --> LINUX_JOB
    TAG_PUSH --> MAC_JOB
    
    WIN_JOB --> TOTAL_WHEELS
    LINUX_JOB --> TOTAL_WHEELS
    MAC_JOB --> TOTAL_WHEELS
```

**Parallel Release Build Strategy**

Sources: [.github/workflows/deploy.yml:4-6](), [.github/workflows/deploy.yml:13-122]()