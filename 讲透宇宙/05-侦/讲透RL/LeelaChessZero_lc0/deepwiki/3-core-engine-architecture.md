<!-- source: DeepWiki mcp.deepwiki.com · repo LeelaChessZero/lc0 · page 3 Core Engine Architecture · fetched 2026-11-13 -->

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chess/callbacks.h](src/chess/callbacks.h)
- [src/chess/uciloop.cc](src/chess/uciloop.cc)
- [src/chess/uciloop.h](src/chess/uciloop.h)
- [src/engine.cc](src/engine.cc)
- [src/engine.h](src/engine.h)
- [src/engine_loop.cc](src/engine_loop.cc)
- [src/engine_loop.h](src/engine_loop.h)
- [src/engine_test.cc](src/engine_test.cc)
- [src/main.cc](src/main.cc)
- [src/neural/mock_backend.h](src/neural/mock_backend.h)
- [src/search/mock_search.h](src/search/mock_search.h)

</details>



This page describes the core engine architecture of Lc0, including the main entry points, engine controller, UCI protocol handling, and the coordination between different subsystems. The focus is on the high-level architectural components and their interactions.

For details about the neural network system, see [Neural Network System](#6). For search algorithm implementation, see [Search Algorithm](#5). For UCI protocol specifics, see [UCI Protocol Implementation](#3.2).

## System Overview

The Lc0 engine follows a modular architecture where the core engine serves as a coordinator between the UCI protocol layer, search algorithms, neural network backends, and chess game logic. The architecture supports multiple execution modes including standard UCI engine operation, self-play tournaments, and various utility tools.

## Main Entry Point and Engine Selection

The application starts in `main()` where it initializes core systems and determines which execution mode to use. The primary engine selection logic resides in `ChooseAndRunEngine()`.

For details, see [Application Entry Point and Mode Selection](#3.1).

### Engine Selection Flow

```mermaid
graph TD
    [main_cc_main] --> [InitSystems]
    [InitSystems] --> [CheckMode]
    [CheckMode] --> [SelfplayMode]
    [CheckMode] --> [BenchMode] 
    [CheckMode] --> [ToolMode]
    [CheckMode] --> [ChooseAndRunEngine]
    
    [ChooseAndRunEngine] --> [CheckExplicitSearch]
    [CheckExplicitSearch] --> [CheckDefaultSearch]
    [CheckDefaultSearch] --> [CheckBinaryName]
    [CheckBinaryName] --> [DefaultClassic]
    
    [CheckExplicitSearch] --> [RunEngine_factory]
    [CheckDefaultSearch] --> [RunEngine_factory]
    [CheckBinaryName] --> [RunEngine_factory]
    [DefaultClassic] --> [RunEngine_factory]
```

**Sources:** [src/main.cc:45-76](), [src/main.cc:79-142]()

## Core Engine Architecture Components

The engine architecture consists of several key layers that work together to provide UCI-compliant chess engine functionality.

### Architecture Overview

```mermaid
graph TB
    subgraph "Entry Layer"
        [main_cc_main]
        [RunEngine_func]
    end
    
    subgraph "UCI Protocol Layer"  
        [UciLoop_class]
        [StringUciResponder_class]
        [StdoutUciResponder_class]
    end
    
    subgraph "Engine Controller Layer"
        [Engine_class]
        [EngineControllerBase_class]
        [UciPonderForwarder_class]
    end
    
    subgraph "Core Systems"
        [SearchBase_class]
        [CachingBackend_class] 
        [SyzygyTablebase_class]
        [OptionsDict_class]
    end
    
    subgraph "Game State"
        [GameState_struct]
        [Position_class]
        [ChessBoard_class]
    end
    
    [main_cc_main] --> [RunEngine_func]
    [RunEngine_func] --> [UciLoop_class]
    [RunEngine_func] --> [Engine_class]
    [UciLoop_class] --> [StringUciResponder_class]
    [StringUciResponder_class] --> [StdoutUciResponder_class]
    [UciLoop_class] --> [EngineControllerBase_class]
    [Engine_class] -- "implements" --> [EngineControllerBase_class]
    [Engine_class] --> [UciPonderForwarder_class]
    [Engine_class] --> [SearchBase_class]
    [Engine_class] --> [CachingBackend_class]
    [Engine_class] --> [SyzygyTablebase_class]
    [Engine_class] --> [OptionsDict_class]
    [Engine_class] --> [GameState_struct]
    [GameState_struct] --> [Position_class]
    [Position_class] --> [ChessBoard_class]
```

**Sources:** [src/engine_loop.cc:47-82](), [src/engine.cc:147-155](), [src/chess/uciloop.cc:171-175](), [src/engine.h:40-40]()

## Engine Class Design

The `Engine` class implements `EngineControllerBase` and serves as the primary coordinator for all engine operations. It manages the lifecycle of searches, backend configurations, and game state.

### Engine Component Relationships

```mermaid
graph TB
    subgraph "Engine Class Internal Structure"
        [Engine_class]
        [uci_forwarder_ptr]
        [options_ref]
        [search_ptr]
        [backend_ptr]
        [syzygy_tb_ptr]
        [last_position_opt]
        [last_go_params_opt]
    end
    
    subgraph "External Interfaces"
        [SearchFactory_class]
        [BackendManager_class]
        [UciResponder_class]
    end
    
    [Engine_class] --> [uci_forwarder_ptr]
    [Engine_class] --> [options_ref]
    [Engine_class] --> [search_ptr]
    [Engine_class] --> [backend_ptr]
    [Engine_class] --> [syzygy_tb_ptr]
    [Engine_class] --> [last_position_opt]
    [Engine_class] --> [last_go_params_opt]
    
    [SearchFactory_class] --> [search_ptr]
    [BackendManager_class] --> [backend_ptr]
    [UciResponder_class] --> [uci_forwarder_ptr]
```

**Sources:** [src/engine.h:40-87](), [src/engine.cc:147-155]()

## UCI Protocol Integration

The UCI protocol handling is implemented through a layered approach where `UciLoop` processes commands and delegates engine operations to `EngineControllerBase` implementations.

For details, see [UCI Protocol Implementation](#3.2).

### UCI Command Flow

```mermaid
graph LR
    subgraph "Input Processing"
        [stdin_input]
        [ParseCommand_func]
        [DispatchCommand_func]
    end
    
    subgraph "UCI Commands"
        [cmd_uci]
        [cmd_isready] 
        [cmd_position]
        [cmd_go]
        [cmd_stop]
        [cmd_setoption]
    end
    
    subgraph "Engine Operations"
        [EnsureReady_func]
        [SetPosition_func]
        [Go_func]
        [Stop_func]
        [OptionsParser_class]
    end
    
    subgraph "Output"
        [SendId_func]
        [OutputBestMove_func]
        [OutputThinkingInfo_func]
        [stdout_output]
    end
    
    [stdin_input] --> [ParseCommand_func]
    [ParseCommand_func] --> [DispatchCommand_func]
    [DispatchCommand_func] --> [cmd_uci]
    [DispatchCommand_func] --> [cmd_isready]
    [DispatchCommand_func] --> [cmd_position]
    [DispatchCommand_func] --> [cmd_go]
    [DispatchCommand_func] --> [cmd_stop]
    [DispatchCommand_func] --> [cmd_setoption]
    
    [cmd_uci] --> [SendId_func]
    [cmd_isready] --> [EnsureReady_func]
    [cmd_position] --> [SetPosition_func]
    [cmd_go] --> [Go_func]
    [cmd_stop] --> [Stop_func]
    [cmd_setoption] --> [OptionsParser_class]
    
    [SendId_func] --> [stdout_output]
    [OutputBestMove_func] --> [stdout_output]
    [OutputThinkingInfo_func] --> [stdout_output]
```

**Sources:** [src/chess/uciloop.cc:179-250](), [src/chess/uciloop.cc:85-136]()

## Engine Lifecycle and State Management

The engine manages several types of state and coordinates their updates across different operations.

### Engine State Management

| State Component | Type | Purpose | Update Triggers |
|-----------------|------|---------|-----------------|
| `strict_uci_timing_` | `bool` | UCI timing mode | `SetPosition()` |
| `last_position_` | `std::optional<GameState>` | Current game position | `SetPosition()`, `NewGame()` |
| `last_go_params_` | `std::optional<GoParams>` | Last search parameters | `Go()` |
| `backend_name_` | `std::string` | Active backend name | `UpdateBackendConfig()` |
| `previous_tb_paths_` | `std::string` | Tablebase paths | `EnsureSyzygyTablebasesLoaded()` |

**Sources:** [src/engine.h:76-86](), [src/engine.cc:164-178](), [src/engine.cc:180-198]()

## Backend and Search Integration

The engine coordinates between the search algorithm and neural network backend through well-defined interfaces.

### Integration Flow

```mermaid
graph TD
    subgraph "Engine Operations"
        [SetPosition_func]
        [Go_func]
        [UpdateBackendConfig_func]
    end
    
    subgraph "Backend Management"
        [BackendManager_class]
        [CreateMemCache_func]
        [backend_ptr]
    end
    
    subgraph "Search Integration"
        [search_ptr]
        [SetBackend_func]
        [StartSearch_func]
        [SetSyzygyTablebase_func]
    end
    
    subgraph "Game State"
        [MakeGameState_func]
        [InitializeSearchPosition_func]
        [GameState_struct]
    end
    
    [UpdateBackendConfig_func] --> [BackendManager_class]
    [BackendManager_class] --> [CreateMemCache_func]
    [CreateMemCache_func] --> [backend_ptr]
    [backend_ptr] --> [SetBackend_func]
    [SetBackend_func] --> [search_ptr]
    
    [SetPosition_func] --> [MakeGameState_func]
    [MakeGameState_func] --> [GameState_struct]
    [Go_func] --> [InitializeSearchPosition_func]
    [InitializeSearchPosition_func] --> [search_ptr]
    [search_ptr] --> [StartSearch_func]
    [search_ptr] --> [SetSyzygyTablebase_func]
```

**Sources:** [src/engine.cc:164-178](), [src/engine.cc:200-213](), [src/engine.cc:233-242]()

## Pondering Support

The engine includes pondering support through the `UciPonderForwarder` class, which transforms search output for ponder mode to report scores and PVs relative to the move being pondered.

### Ponder Implementation

```mermaid
graph TB
    subgraph "Ponder Flow"
        [Go_ponder_true]
        [InitializeSearchPosition_ponder]
        [TrimPosition]
        [StartSearch_func]
    end
    
    subgraph "Ponder Hit Flow" 
        [PonderHit_func]
        [EnsureSearchStopped_func]
        [StartClock_func]
        [RestorePosition]
        [ContinueSearch]
    end
    
    subgraph "Output Transformation"
        [UciPonderForwarder_class]
        [TransformThinkingInfo_func]
        [FilterPV_func]
    end
    
    [Go_ponder_true] --> [InitializeSearchPosition_ponder]
    [InitializeSearchPosition_ponder] --> [TrimPosition]
    [TrimPosition] --> [StartSearch_func]
    [StartSearch_func] --> [UciPonderForwarder_class]
    [UciPonderForwarder_class] --> [TransformThinkingInfo_func]
    [UciPonderForwarder_class] --> [FilterPV_func]
    
    [PonderHit_func] --> [EnsureSearchStopped_func]
    [EnsureSearchStopped_func] --> [StartClock_func]
    [StartClock_func] --> [RestorePosition]
    [RestorePosition] --> [ContinueSearch]
```

**Sources:** [src/engine.cc:91-145](), [src/engine.cc:249-257](), [src/engine.cc:200-213]()

## Configuration and Options Management

The engine uses an options system that integrates configuration from multiple sources including command line, UCI options, and configuration files.

For details, see [Configuration System](#3.3).

### Options Integration

```mermaid
graph LR
    subgraph "Option Sources"
        [CommandLine_class]
        [ConfigFile_class]  
        [UCIOptions]
    end
    
    subgraph "Options Processing"
        [OptionsParser_class]
        [OptionsDict_class]
    end
    
    subgraph "Engine Options"
        [kSyzygyTablebaseId]
        [kStrictUciTiming] 
        [kPonderId]
        [kPreload]
    end
    
    subgraph "Backend Options"
        [SharedBackendParams_class]
        [kBackendId]
        [kNNCacheSizeId]
    end
    
    [CommandLine_class] --> [OptionsParser_class]
    [ConfigFile_class] --> [OptionsParser_class]
    [UCIOptions] --> [OptionsParser_class]
    [OptionsParser_class] --> [OptionsDict_class]
    
    [OptionsDict_class] --> [kSyzygyTablebaseId]
    [OptionsDict_class] --> [kStrictUciTiming]
    [OptionsDict_class] --> [kPonderId]
    [OptionsDict_class] --> [kPreload]
    [OptionsDict_class] --> [SharedBackendParams_class]
    [SharedBackendParams_class] --> [kBackendId]
    [SharedBackendParams_class] --> [kNNCacheSizeId]
```

**Sources:** [src/engine.cc:41-72](), [src/engine_loop.cc:51-63]()

---

