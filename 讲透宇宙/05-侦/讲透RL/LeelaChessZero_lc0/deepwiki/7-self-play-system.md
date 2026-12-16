<!-- source: DeepWiki mcp.deepwiki.com · repo LeelaChessZero/lc0 · page 7 Self-Play System · fetched 2026-11-13 -->

# Self-Play System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/neural/backends/onnx/network_onnx.cc](src/neural/backends/onnx/network_onnx.cc)
- [src/selfplay/game.cc](src/selfplay/game.cc)
- [src/selfplay/game.h](src/selfplay/game.h)
- [src/selfplay/loop.cc](src/selfplay/loop.cc)
- [src/selfplay/loop.h](src/selfplay/loop.h)
- [src/selfplay/multigame.cc](src/selfplay/multigame.cc)
- [src/selfplay/multigame.h](src/selfplay/multigame.h)
- [src/selfplay/tournament.cc](src/selfplay/tournament.cc)
- [src/selfplay/tournament.h](src/selfplay/tournament.h)

</details>



## Purpose and Scope

The Self-Play System orchestrates the generation of training data by playing chess games where the engine plays against itself. This system manages multiple parallel games, configures player options, handles opening books, implements game adjudication rules, and outputs training data in compressed V6 format for neural network training.

For details on neural network backend configuration, see [Neural Network System](#6). For search algorithm details, see [Search Algorithm](#5). For training data format and writing, see [Training Data Generation and Adjudication](#7.2).

**Sources:** [src/selfplay/tournament.h:1-118](), [src/selfplay/game.h:1-130]()

## System Architecture

The self-play system consists of two main layers: tournament orchestration and individual game execution. The `SelfPlayTournament` class manages parallel game execution across multiple worker threads, while `SelfPlayGame` handles individual game play with tree search and move generation.

```mermaid
graph TB
    subgraph "Tournament Layer"
        SPT["SelfPlayTournament"]
        Worker1["Worker Thread 1"]
        Worker2["Worker Thread 2"]
        WorkerN["Worker Thread N"]
        OpeningBook["Opening Book vector&lt;Opening&gt;"]
        DiscardPile["Discard Pile vector&lt;Opening&gt;"]
    end
    
    subgraph "Game Layer"
        SPG1["SelfPlayGame"]
        SPG2["SelfPlayGame"]
        MSPG["MultiSelfPlayGames (Policy/Value Mode)"]
    end
    
    subgraph "Player Configuration"
        P1W["Player1 White OptionsDict"]
        P1B["Player1 Black OptionsDict"]
        P2W["Player2 White OptionsDict"]
        P2B["Player2 Black OptionsDict"]
    end
    
    subgraph "Backend Management"
        Backend1["Backend Instance 1 shared_ptr&lt;Backend&gt;"]
        Backend2["Backend Instance 2 shared_ptr&lt;Backend&gt;"]
        BackendShared["Shared Backend if same config"]
    end
    
    subgraph "Search Execution"
        Tree1["NodeTree Player 1 shared_ptr"]
        Tree2["NodeTree Player 2 shared_ptr"]
        TreeShared["Shared Tree if kShareTree=true"]
        Search["classic::Search"]
    end
    
    subgraph "Output"
        TrainingWriter["TrainingDataWriter"]
        GZFiles["training-*.gz"]
        GameInfo["GameInfo Callback"]
        TournamentInfo["TournamentInfo Callback"]
    end
    
    SPT --> Worker1
    SPT --> Worker2
    SPT --> WorkerN
    SPT --> OpeningBook
    SPT --> DiscardPile
    
    Worker1 --> SPG1
    Worker2 --> SPG2
    WorkerN --> MSPG
    
    SPT --> P1W
    SPT --> P1B
    SPT --> P2W
    SPT --> P2B
    
    P1W --> Backend1
    P1B --> Backend1
    P2W --> Backend2
    P2B --> Backend2
    Backend1 -.->|"IsSameConfiguration"| BackendShared
    Backend2 -.->|"IsSameConfiguration"| BackendShared
    
    SPG1 --> Tree1
    SPG1 --> Tree2
    Tree1 -.->|"if kShareTree"| TreeShared
    Tree2 -.->|"if kShareTree"| TreeShared
    
    SPG1 --> Search
    Search --> Backend1
    Search --> Backend2
    
    SPG1 --> TrainingWriter
    TrainingWriter --> GZFiles
    SPG1 --> GameInfo
    SPT --> TournamentInfo
```

**Sources:** [src/selfplay/tournament.h:44-115](), [src/selfplay/game.h:66-127](), [src/selfplay/tournament.cc:160-273]()

## Core Components

### SelfPlayTournament

The `SelfPlayTournament` class manages parallel execution of self-play games across multiple worker threads. It handles backend initialization, opening book management, and game orchestration.

| Member Variable | Type | Purpose |
|----------------|------|---------|
| `backends_[2][2]` | `shared_ptr<Backend>` | Neural network backends indexed by `[player][color]` [src/selfplay/tournament.h:98]() |
| `player_options_[2][2]` | `OptionsDict` | Configuration options for each player and color [src/selfplay/tournament.h:99]() |
| `search_limits_[2][2]` | `SelfPlayLimits` | Search constraints (visits, playouts, movetime) [src/selfplay/tournament.h:100]() |
| `games_` | `std::list<std::unique_ptr<SelfPlayGame>>` | Active games for abortion support [src/selfplay/tournament.h:89]() |
| `multigames_` | `std::list<std::unique_ptr<MultiSelfPlayGames>>` | Active policy/value mode games [src/selfplay/tournament.h:90]() |
| `openings_` | `std::vector<Opening>` | Opening book loaded from PGN [src/selfplay/tournament.h:85]() |
| `discard_pile_` | `std::vector<Opening>` | Positions discarded due to low visits [src/selfplay/tournament.h:81]() |
| `tournament_info_` | `TournamentInfo` | Aggregated tournament statistics [src/selfplay/tournament.h:92]() |

**Sources:** [src/selfplay/tournament.h:71-114](), [src/selfplay/tournament.cc:160-273]()

### SelfPlayGame

The `SelfPlayGame` class executes a single game between two players (which may be the same engine with different configurations). It manages the game tree, performs searches, handles adjudication, and captures training data.

| Member Variable | Type | Purpose |
|----------------|------|---------|
| `options_[2]` | `PlayerOptions` | White and black player configurations [src/selfplay/game.h:101]() |
| `tree_[2]` | `std::shared_ptr<classic::NodeTree>` | Search trees (shared if `kShareTree=true`) [src/selfplay/game.h:104]() |
| `search_` | `std::unique_ptr<classic::Search>` | Active search instance [src/selfplay/game.h:110]() |
| `training_data_` | `V6TrainingDataArray` | Captured training data [src/selfplay/game.h:124]() |
| `game_result_` | `GameResult` | Final game outcome [src/selfplay/game.h:112]() |
| `min_eval_[2]` | `float[2]` | Minimum evaluation per player for resign tracking [src/selfplay/game.h:116]() |

**Sources:** [src/selfplay/game.h:66-127](), [src/selfplay/game.cc:82-129]()

### PlayerOptions

The `PlayerOptions` structure configures a single player's behavior during self-play.

```cpp
struct PlayerOptions {
  Backend* backend;                                    // Neural network backend
  CallbackUciResponder::BestMoveCallback best_move_callback;
  CallbackUciResponder::ThinkingCallback info_callback;
  OpeningCallback discarded_callback;                  // Called when move discarded
  const OptionsDict* uci_options;                      // UCI parameters
  SelfPlayLimits search_limits;                        // Search constraints
};
```

**Sources:** [src/selfplay/game.h:49-63]()

### SelfPlayLimits

The `SelfPlayLimits` structure defines search termination criteria for each move.

```cpp
struct SelfPlayLimits {
  std::int64_t visits = -1;    // Number of visits (-1 = unlimited)
  std::int64_t playouts = -1;  // Number of playouts (-1 = unlimited)
  std::int64_t movetime = -1;  // Time per move in milliseconds (-1 = unlimited)
  
  std::unique_ptr<classic::ChainedSearchStopper> MakeSearchStopper() const;
};
```

**Sources:** [src/selfplay/game.h:41-47](), [src/selfplay/game.cc:355-370]()

## Execution Flow

The following sequence diagram shows how a tournament executes games across worker threads:

```mermaid
sequenceDiagram
    participant Main
    participant SPT as SelfPlayTournament
    participant Worker as Worker Thread
    participant SPG as SelfPlayGame
    participant Search as classic::Search
    participant Backend
    participant Writer as TrainingDataWriter
    
    Main->>SPT: PopulateOptions(options)
    SPT->>SPT: Load opening book from PGN
    SPT->>SPT: Initialize backends_[2][2]
    Note over SPT: Reuse backend if configs match
    
    Main->>SPT: RunBlocking()
    SPT->>Worker: Start kParallelism threads
    
    loop Worker Loop
        Worker->>SPT: Request game_id
        SPT-->>Worker: Assign game_id, increment games_count_
        Worker->>Worker: Select opening from openings_
        
        Worker->>SPG: Constructor(white_opts, black_opts, shared_tree, opening)
        SPG->>SPG: Create tree_[0], tree_[1]
        SPG->>SPG: Apply opening moves
        
        Worker->>SPG: Play(white_threads, black_threads, training=true)
        
        loop Game Loop
            SPG->>SPG: Check game_result_ != UNDECIDED
            SPG->>SPG: Check ply < 450
            SPG->>Search: Constructor(tree, backend, stoppers)
            SPG->>Search: RunBlocking(threads)
            
            Search->>Backend: GetEvaluation(position)
            Search-->>SPG: Best move found
            
            SPG->>SPG: Check resign conditions
            SPG->>SPG: Check minimum visits threshold
            
            alt training == true
                SPG->>SPG: training_data_.Add()
            end
            
            SPG->>SPG: tree_[0]->MakeMove(move)
            SPG->>SPG: tree_[1]->MakeMove(move)
        end
        
        alt game_result_ != UNDECIDED
            SPG->>Writer: WriteTrainingData(writer)
            Worker->>SPT: game_callback_(GameInfo)
            Worker->>SPT: Update tournament_info_
        end
    end
    
    Worker->>SPT: Thread exits
    SPT->>Main: All workers finished
```

**Sources:** [src/selfplay/tournament.cc:537-584](), [src/selfplay/tournament.cc:275-437](), [src/selfplay/game.cc:131-307]()

## Configuration Options

The self-play system exposes configuration options through the `OptionsParser` system:

### Tournament-Level Options

| Option ID | Type | Default | Description |
|-----------|------|---------|-------------|
| `kShareTreesId` | Bool | `true` | Share search tree between players [src/selfplay/tournament.cc:44]() |
| `kTotalGamesId` | Int | `-1` | Number of games (-1=infinite, -2=book length) [src/selfplay/tournament.cc:47]() |
| `kParallelGamesId` | Int | `8` | Parallel game count [src/selfplay/tournament.cc:51]() |
| `kThreadsId` | Int | `1` | Worker threads per game [src/selfplay/tournament.cc:53]() |
| `kTrainingId` | Bool | `false` | Enable training data generation [src/selfplay/tournament.cc:62]() |
| `kResignPlaythroughId` | Float | `0.0` | Percentage of games ignoring resign [src/selfplay/tournament.cc:79]() |
| `kPolicyModeSizeId` | Int | `0` | Games per thread in policy-only mode [src/selfplay/tournament.cc:68]() |
| `kValueModeSizeId` | Int | `0` | Games per thread in value-only mode [src/selfplay/tournament.cc:71]() |

**Sources:** [src/selfplay/tournament.cc:44-100](), [src/selfplay/tournament.cc:103-158]()

### Game-Level Options

| Option ID | Type | Default | Description |
|-----------|------|---------|-------------|
| `kReuseTreeId` | Bool | `false` | Reuse search tree between moves [src/selfplay/game.cc:39]() |
| `kResignPercentageId` | Float | `0.0` | Win percentage threshold for resignation [src/selfplay/game.cc:41]() |
| `kResignWDLStyleId` | Bool | `false` | Use WDL-style resign logic [src/selfplay/game.cc:44]() |
| `kResignEarliestMoveId` | Int | `0` | Earliest move number for resignation [src/selfplay/game.cc:48]() |
| `kMinimumAllowedVistsId` | Int | `0` | Minimum visits for move selection [src/selfplay/game.cc:51]() |
| `kOpeningStopProbId` | Float | `0.0` | Probability to exit opening early [src/selfplay/game.cc:64]() |

**Sources:** [src/selfplay/game.cc:39-67](), [src/selfplay/game.cc:70-79]()

## Backend Sharing Optimization

The self-play system implements an important optimization: backend instances are shared when player configurations match. This significantly reduces memory usage when the same network is used for multiple player configurations.

```mermaid
graph LR
    subgraph "Configuration Check"
        P1W["Player1 White Config"]
        P1B["Player1 Black Config"]
        P2W["Player2 White Config"]
        P2B["Player2 Black Config"]
    end
    
    subgraph "Backend Creation"
        Check1{"IsSameConfiguration?"}
        Check2{"IsSameConfiguration?"}
        Create1["BackendManager::CreateFromParams"]
        Create2["BackendManager::CreateFromParams"]
    end
    
    subgraph "Backend Storage"
        B00["backends_[0][0]"]
        B01["backends_[0][1]"]
        B10["backends_[1][0]"]
        B11["backends_[1][1]"]
    end
    
    P1W --> Check1
    Check1 -->|"No match"| Create1
    Check1 -->|"Match"| B00
    Create1 --> B00
    
    P1B --> Check2
    Check2 -->|"Match P1W"| B00
    Check2 -->|"No match"| Create2
    Create2 --> B01
    
    P2W --> B10
    P2B --> B11
```

**Sources:** [src/selfplay/tournament.cc:217-236]()

## Opening Book Management

The tournament supports loading openings from PGN files with three selection modes: `sequential`, `shuffled`, or `random` [src/selfplay/tournament.cc:134-136]().

When `kOpeningsMirroredId` is enabled, each opening is played twice (once with each player as white), which is critical for fair evaluation [src/selfplay/tournament.cc:89-92]().

**Sources:** [src/selfplay/tournament.cc:86-94](), [src/selfplay/tournament.cc:275-300]()

## Execution Flow to Code Entities

The following diagram maps the logical self-play flow to the specific classes and methods in the codebase.

```mermaid
graph TD
    Loop["SelfPlayLoop::Run()"] --> SPT_C["SelfPlayTournament::SelfPlayTournament()"]
    SPT_C --> InitB["BackendManager::CreateFromParams()"]
    Loop --> SPT_R["SelfPlayTournament::RunBlocking()"]
    SPT_R --> Worker["SelfPlayTournament::Worker()"]
    Worker --> SPG_C["SelfPlayGame::SelfPlayGame()"]
    Worker --> SPG_P["SelfPlayGame::Play()"]
    SPG_P --> Search["classic::Search::RunBlocking()"]
    SPG_P --> Adjudicate["SelfPlayGame::GetPositionHistory().ComputeGameResult()"]
    SPG_P --> TrainAdd["V6TrainingDataArray::Add()"]
    SPG_P --> TrainWrite["SelfPlayGame::WriteTrainingData()"]
    TrainWrite --> TDW["TrainingDataWriter::Write()"]
```

**Sources:** [src/selfplay/loop.cc:49-67](), [src/selfplay/tournament.cc:537-584](), [src/selfplay/game.cc:131-307](), [src/selfplay/game.h:88-90]()

## Game Execution Modes

The self-play system supports multiple execution modes:

### Standard Search-Based Games
In standard mode, each move involves full MCTS search with the configured `SelfPlayLimits`. This produces high-quality training data but is computationally expensive.

**Sources:** [src/selfplay/tournament.cc:275-437](), [src/selfplay/game.cc:131-307]()

### Policy/Value Multi-Games Mode
When `kPolicyModeSizeId` or `kValueModeSizeId` is non-zero, the system uses `MultiSelfPlayGames` [src/selfplay/multigame.h:54]() for deterministic, fast data generation. This mode:
- Uses 1-node searches (policy-only or value-only evaluation) via `PolicyEvaluator` or `ValueEvaluator` [src/selfplay/multigame.cc:36-99]().
- Plays multiple games simultaneously per worker thread.

**Sources:** [src/selfplay/tournament.cc:439-535](), [src/selfplay/multigame.cc:103-123]()

## Game Adjudication

Games terminate through natural means (checkmate, stalemate, repetition) or adjudication:

- **Resignation**: Win percentage drops below `kResignPercentageId` [src/selfplay/game.cc:41]().
- **Move Limit**: Game reaches 450 plies [src/selfplay/game.cc:152]().
- **Tablebase**: Syzygy positions are probed via `syzygy_tb_->probe_wdl` [src/selfplay/game.cc:139-145]().

**Sources:** [src/selfplay/game.cc:148-229]()

---

