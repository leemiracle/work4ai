<!-- source: DeepWiki mcp.deepwiki.com · repo LaihoE/demoparser · page 1 Overview · fetched 2026-11-16 -->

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

