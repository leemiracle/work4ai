<!-- source: DeepWiki mcp.deepwiki.com · repo LeelaChessZero/lc0 · page 1 Lc0 Overview · fetched 2026-11-13 -->

# Lc0 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AUTHORS](AUTHORS)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [COPYING](COPYING)
- [README.md](README.md)
- [changelog.txt](changelog.txt)
- [install_openSUSE_lc0.sh](install_openSUSE_lc0.sh)
- [openSUSE_install.md](openSUSE_install.md)
- [pyproject.toml](pyproject.toml)
- [scripts/bumpversion.py](scripts/bumpversion.py)
- [src/version.cc](src/version.cc)
- [src/version.h](src/version.h)
- [src/version.inc](src/version.inc)

</details>



## Purpose and Scope

This page provides a high-level introduction to Leela Chess Zero (Lc0), its architecture, and how its major components interact. It is intended for developers and contributors who want to understand the overall system design before diving into specific subsystems.

For detailed build instructions, see [Building and Installation](#2). For in-depth coverage of the search algorithm, see [Search Algorithm](#5). For neural network backend details, see [Neural Network System](#6).

## What is Lc0?

Lc0 is a UCI-compliant chess engine that uses deep neural networks for position evaluation. Unlike traditional chess engines that use hand-crafted evaluation functions, Lc0 combines Monte Carlo Tree Search (MCTS) with neural network evaluation to select moves. The project is part of the broader [LeelaChessZero project](https://lczero.org), which trains neural networks through distributed self-play.

**Key characteristics:**
- **UCI Protocol**: Communicates with chess GUIs via the Universal Chess Interface protocol. [README.md:6-6]()
- **Neural Network Evaluation**: Position evaluation is performed by loading and executing trained neural network models. [README.md:6-6]()
- **MCTS Search**: Uses Monte Carlo Tree Search to explore the game tree, guided by neural network policy and value predictions. [changelog.txt:27-28]()
- **Multiple Backends**: Supports execution on CPUs (OpenBLAS, DNNL) and GPUs (CUDA, cuDNN, ONNX-based, Metal, OpenCL, SYCL). [README.md:42-42]()
- **Self-Play Capability**: Can generate training data by playing games against itself. [changelog.txt:114-117]()
- **Modular Architecture**: Pluggable search algorithms and neural network backends. [changelog.txt:27-31]()

Sources: [README.md:1-136](), [changelog.txt:1-64]()

## System Architecture Overview

The Lc0 codebase is organized into several major layers that interact through well-defined interfaces:

**Lc0 Architecture & Code Entities**
```mermaid
graph TB
    subgraph "Entry Points"
        Main["main()<br/>src/main.cc"]
        BinaryName["Binary Name Detection<br/>lc0, lc0-classic, lc0-valuehead"]
    end
    
    subgraph "Operational Modes"
        EngineMode["UCI Engine Mode<br/>RunEngine()"]
        SelfPlayMode["Self-Play Mode<br/>SelfPlayLoop"]
        BenchMode["Benchmark Mode<br/>Benchmark"]
        BackendBenchMode["Backend Bench<br/>BackendBenchmark"]
        ConversionMode["Model Conversion<br/>leela2onnx, onnx2leela"]
    end
    
    subgraph "Core Engine Layer"
        Engine["Engine<br/>src/engine.cc"]
        UciLoop["UciLoop<br/>src/chess/uciloop.h"]
        OptionsParser["OptionsParser<br/>src/utils/optionsparser.h"]
    end
    
    subgraph "Search Layer"
        SearchManager["SearchManager<br/>Singleton Registry"]
        SearchFactory["SearchFactory<br/>Interface"]
        ClassicSearch["ClassicSearch<br/>src/search/classic/"]
        DagSearch["DAGClassicSearch<br/>src/search/dag-classic/"]
        ValueHeadSearch["ValueHead Search"]
        PolicyHeadSearch["PolicyHead Search"]
    end
    
    subgraph "Chess Logic Layer"
        ChessBoard["ChessBoard<br/>src/chess/board.h"]
        Position["Position<br/>src/chess/position.h"]
        Syzygy["SyzygyTablebase<br/>src/syzygy/"]
    end
    
    subgraph "Neural Network Layer"
        NetworkFactory["NetworkFactory<br/>Singleton Registry"]
        Backend["Backend Implementations<br/>CUDA, cuDNN, ONNX, CPU, Metal"]
        WeightsLoader["LoadWeights()<br/>src/neural/loader.cc"]
        NNCache["NN Cache<br/>HashKeyedCache"]
    end
    
    Main --> BinaryName
    BinaryName --> EngineMode
    BinaryName --> SelfPlayMode
    Main --> BenchMode
    Main --> BackendBenchMode
    Main --> ConversionMode
    
    EngineMode --> Engine
    Engine --> UciLoop
    Engine --> OptionsParser
    
    Engine --> SearchManager
    SearchManager --> SearchFactory
    SearchFactory --> ClassicSearch
    SearchFactory --> DagSearch
    SearchFactory --> ValueHeadSearch
    SearchFactory --> PolicyHeadSearch
    
    ClassicSearch --> ChessBoard
    ClassicSearch --> Position
    ClassicSearch --> NetworkFactory
    
    Position --> Syzygy
    
    NetworkFactory --> Backend
    Backend --> WeightsLoader
    Backend --> NNCache
    
    SelfPlayMode --> SearchFactory
    SelfPlayMode --> NetworkFactory
```

**Architecture Principles:**

1. **Factory Pattern**: Both search algorithms (`SearchManager`) and neural network backends (`NetworkFactory`) use factory patterns with static registration. [changelog.txt:27-31](), [changelog.txt:46-47]()
2. **Plugin Architecture**: New search algorithms and backends can be added without modifying core code. [changelog.txt:32-34]()
3. **Separation of Concerns**: Chess logic, search, and neural network evaluation are cleanly separated. [changelog.txt:35-38]()
4. **Configuration Hierarchy**: Options flow from command-line → config file → UCI options → defaults. [README.md:121-123]()

Sources: [changelog.txt:23-64](), [CONTRIBUTING.md:31-64]()

## Operational Modes

Lc0 supports multiple operational modes, selected either via command-line arguments or by renaming the binary:

### UCI Engine Mode

The default mode, implementing the Universal Chess Interface protocol for integration with chess GUIs. The engine waits for UCI commands on stdin and responds on stdout. [README.md:6-6]()

### Self-Play Mode

Generates training data by playing games against itself. Controlled by the `SelfPlayLoop` class. [changelog.txt:114-117]()

### Benchmark Modes

Three benchmark modes are available:
- **Full Benchmark**: `lc0 benchmark` - Runs search on test positions. [changelog.txt:63-63]()
- **Quick Benchmark**: `lc0 bench` - Shorter version for quick performance checks. [changelog.txt:63-63]()
- **Backend Benchmark**: `lc0 backendbench` - Tests only neural network evaluation performance.

### Conversion Tools

Convert between neural network formats:
- **leela2onnx**: Converts Lc0 weights to ONNX format. [changelog.txt:104-107]()
- **onnx2leela**: Converts ONNX models back to Lc0 format. [changelog.txt:133-133]()

Sources: [changelog.txt:23-64](), [README.md:125-131]()

## Core Subsystems

### Configuration System

Options can be specified via command-line flags, the `lc0.config` file, or UCI `setoption` commands. The engine supports `simple`, `normal`, and `pro` modes for options. [changelog.txt:52-53]()

### Search Algorithms

Multiple MCTS-based search algorithms are available through the `SearchManager` registry:

| Algorithm | Description | Directory |
|-----------|-------------|-----------|
| `classic` | Traditional tree-based MCTS (default). [changelog.txt:36-38]() | `src/search/classic/` |
| `dag-preview` | DAG-based search with transposition tables. [changelog.txt:39-41]() | `src/search/dag-classic/` |
| `valuehead` | Selects move with best value head evaluation. [changelog.txt:42-44]() | - |
| `policyhead` | Best move using just the policy head. [changelog.txt:45-45]() | - |

Search algorithm selection can be changed at build time by the `default_search` option or by renaming the executable. [changelog.txt:29-31]()

### Neural Network System

The neural network evaluation system supports multiple hardware backends. [README.md:42-43]()

**Backend Priority Example**:
- `cudnn` - NVIDIA GPUs with cuDNN. [README.md:53-53]()
- `cuda` - NVIDIA GPUs. [README.md:53-53]()
- `onnx-trt` - TensorRT on NVIDIA. [changelog.txt:51-51]()
- `sycl` - AMD, Intel, and NVIDIA GPUs. [changelog.txt:50-50]()
- `metal` - Apple Metal on macOS. [README.md:42-42]()
- CPU backends (OpenBLAS, DNNL). [README.md:55-55]()

Sources: [changelog.txt:23-64](), [README.md:40-60]()

## Runtime Execution Flow

The following diagram shows the typical execution flow when running as a UCI engine:

**Engine Data Flow & Execution**
```mermaid
sequenceDiagram
    participant User as "Chess GUI"
    participant Main as "main() [src/main.cc]"
    participant Engine as "Engine [src/engine_loop.cc]"
    participant Search as "Search Worker [src/search/]"
    participant NN as "Network Backend [src/neural/]"
    participant Cache as "NN Cache [HashKeyedCache]"
    
    User->>Main: Launch lc0
    Main->>Main: Parse command line
    Main->>NN: NetworkFactory::Create()
    NN->>NN: LoadWeights() [src/neural/loader.cc]
    Main->>Engine: RunEngine()
    
    loop UCI Command Processing
        User->>Engine: "position startpos moves e2e4"
        User->>Engine: "go movetime 5000"
        Engine->>Search: Start Search Iterations
        
        loop MCTS Iterations
            Search->>NN: Request Position Eval
            NN->>Cache: Check HashKeyedCache
            
            alt Cache Hit
                Cache-->>NN: Return cached result
            else Cache Miss
                NN->>NN: Run backend inference
                NN->>Cache: Store result
            end
            
            NN-->>Search: Policy + Value
        end
        
        Search-->>Engine: BestMove
        Engine-->>User: "bestmove e2e4"
    end
```

Sources: [changelog.txt:23-45](), [README.md:6-15]()

## Version Management

Lc0 uses semantic versioning (major.minor.patch) with an optional postfix:
- Current version defined in `src/version.inc`. [src/version.inc:1-5]()
- Format: `major.minor.patch-postfix+build_id`. [src/version.cc:33-41]()
- Versioning follows semantic guidelines. [src/version.h:29-29]()
- Version bumping is performed using `scripts/bumpversion.py`. [src/version.h:30-30]()

Sources: [src/version.inc:1-5](), [src/version.h:27-46](), [src/version.cc:27-42]()

## Build System Architecture

Lc0 uses the [Meson](https://mesonbuild.com/) build system. [README.md:40-40]()

**Key Build Options:**
- `default_search`: Overrides the default search algorithm. [changelog.txt:29-30]()
- `default_backend`: Overrides the fixed priority for the default backend. [changelog.txt:46-47]()
- `native_arch`: Overrides `-march=native` for Linux release builds. [changelog.txt:48-49]()
- `python_bindings`: Enables building Python bindings. [pyproject.toml:25-25]()

Sources: [README.md:36-46](), [changelog.txt:23-64](), [CONTRIBUTING.md:19-30]()

---

