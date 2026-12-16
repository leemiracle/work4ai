<!-- source: DeepWiki mcp.deepwiki.com · repo LeelaChessZero/lc0 · page 5 Search Algorithm · fetched 2026-11-13 -->

# Search Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/neural/backends/opencl/OpenCLBuffers.cc](src/neural/backends/opencl/OpenCLBuffers.cc)
- [src/search/classic/node.cc](src/search/classic/node.cc)
- [src/search/classic/node.h](src/search/classic/node.h)
- [src/search/classic/search.cc](src/search/classic/search.cc)
- [src/search/classic/search.h](src/search/classic/search.h)
- [src/search/classic/stoppers/stoppers.cc](src/search/classic/stoppers/stoppers.cc)
- [src/search/classic/wrapper.cc](src/search/classic/wrapper.cc)
- [src/search/dag_classic/search.cc](src/search/dag_classic/search.cc)
- [src/search/dag_classic/search.h](src/search/dag_classic/search.h)
- [src/search/dag_classic/wrapper.cc](src/search/dag_classic/wrapper.cc)
- [src/search/instamove/instamove.cc](src/search/instamove/instamove.cc)
- [src/search/register.h](src/search/register.h)
- [src/search/search.h](src/search/search.h)

</details>



## Purpose and Scope

This page documents the core Monte Carlo Tree Search (MCTS) algorithm implementation in Leela Chess Zero, including its two variants (Classic and DAG), node data structures, search iteration flow, worker parallelization, and critical performance optimizations. The search algorithm coordinates between chess position evaluation, neural network backends, and tree traversal to select the best moves.

For neural network evaluation details, see [Neural Network System](#6). For search parameter configuration and stopping conditions, see [Search Parameters and Stopping Conditions](#5.4). For fast mathematical utilities critical to search performance, see [Fast Mathematical Functions](#5.1).

## MCTS Algorithm Overview

The search system implements Monte Carlo Tree Search, an algorithm that iteratively:
1. **Selection**: Traverses the tree from root to a leaf node using the PUCT (Predictor + Upper Confidence bounds applied to Trees) formula.
2. **Expansion**: Expands the leaf node by querying the neural network for policy and value.
3. **Backup**: Propagates the evaluation back up the tree, updating visit counts and Q-values.

This process repeats until stopping conditions are met (time limit, node limit, or smart pruning), at which point the most-visited root child is selected as the best move.

**MCTS Iteration Flow**

```mermaid
graph TB
    Start["Start Search Iteration"]
    Select["Select: Traverse tree using<br/>PUCT formula until leaf"]
    CheckTerm{"Leaf is<br/>terminal?"}
    CheckCache{"In NN<br/>cache?"}
    Expand["Expand: Create child edges<br/>from policy priors"]
    NN["Query Neural Network<br/>for policy + value"]
    Backup["Backup: Propagate values<br/>up the path"]
    Update["Update: Increment counters<br/>check stopping conditions"]
    Stop{"Stop<br/>conditions<br/>met?"}
    Return["Return best move"]
    
    Start --> Select
    Select --> CheckTerm
    CheckTerm -->|Yes| Backup
    CheckTerm -->|No| CheckCache
    CheckCache -->|Hit| Backup
    CheckCache -->|Miss| Expand
    Expand --> NN
    NN --> Backup
    Backup --> Update
    Update --> Stop
    Stop -->|No| Start
    Stop -->|Yes| Return
```

Sources: `src/search/dag_classic/search.cc:1349-1391`(), `src/search/classic/search.cc:890-933`()

## Search Architecture

Lc0 provides two main search implementations that share common interfaces but differ in their handling of transpositions. Additionally, specialized "instamove" searches exist for simple policy or value head evaluation.

| Feature | Classic Search | DAG Search | Instamove |
|---------|---------------|------------|-----------|
| Implementation | `classic::Search` | `dag_classic::Search` | `PolicyHeadSearch` / `ValueHeadSearch` |
| Node structure | Tree-based, no sharing | DAG with transposition table | No tree (single evaluation) |
| Memory efficiency | Lower (duplicate positions) | Higher (shared positions) | Minimal |
| Complexity | Simpler | More complex | Very Simple |
| Status | Production-ready | Preview (experimental) | Utility/Testing |
| Registration | `"classic"` | `"dag-preview"` | `"policy"`, `"value"` |

Both primary implementations inherit from `SearchBase` and use the same `SearchWorker` pattern for parallelization.

**Search Class Hierarchy**

```mermaid
graph TB
    SearchBase["SearchBase<br/>(src/search/search.h)"]
    ClassicSearch["ClassicSearch<br/>(src/search/classic/wrapper.cc)"]
    DagClassicSearch["DagClassicSearch<br/>(src/search/dag_classic/wrapper.cc)"]
    InstamoveSearch["InstamoveSearch<br/>(src/search/instamove/instamove.cc)"]
    
    ClassicSearchImpl["classic::Search<br/>(src/search/classic/search.h)"]
    DagSearchImpl["dag_classic::Search<br/>(src/search/dag_classic/search.h)"]
    
    SearchBase -->|"inherits"| ClassicSearch
    SearchBase -->|"inherits"| DagClassicSearch
    SearchBase -->|"inherits"| InstamoveSearch
    
    ClassicSearch -->|"creates"| ClassicSearchImpl
    DagClassicSearch -->|"creates"| DagSearchImpl
    
    NodeTree["NodeTree"]
    Backend["Backend"]
    SearchStopper["SearchStopper"]
    
    ClassicSearchImpl -->|"uses"| NodeTree
    ClassicSearchImpl -->|"queries"| Backend
    ClassicSearchImpl -->|"checks"| SearchStopper
    
    TT["TranspositionTable<br/>(src/search/dag_classic/search.h)"]
    DagSearchImpl -->|"uses"| TT
```

Sources: `src/search/search.h:46-87`(), `src/search/classic/wrapper.cc:53-80`(), `src/search/dag_classic/wrapper.cc:53-83`(), `src/search/instamove/instamove.cc:42-87`(), `src/search/register.h:40-61`()

## Node and Edge Data Structures

### Classic Search Nodes

In the classic search implementation, nodes form a tree where each `Node` contains visit statistics (`n_`, `n_in_flight_`), evaluation values (`wl_`, `d_`, `m_`), and pointers to child edges.

**Classic Node Structure**

```mermaid
graph LR
    Node["Node<br/>(src/search/classic/node.h)<br/>-----<br/>wl_: float<br/>d_: float<br/>m_: float<br/>n_: uint32_t<br/>n_in_flight_: atomic"]
    Edge["Edge<br/>(src/search/classic/node.h)<br/>-----<br/>move_: Move<br/>p_: uint16_t"]
    
    Node -->|"owns array"| EdgeArray["Edge[] edges_"]
    EdgeArray -->|"contains"| Edge
    
    Parent["Parent Node"] -->|"edge_"| Node
```

Sources: `src/search/classic/node.h:85-112`(), `src/search/classic/node.h:127-186`()

### DAG Search Nodes

The DAG search uses a two-level node structure to enable transposition sharing. Multiple `Node` objects can point to the same `LowNode` via `shared_ptr`, allowing different paths in the tree to share the same position evaluation.

**DAG Node Structure**

```mermaid
graph TB
    Node1["Node<br/>(src/search/dag_classic/node.h)<br/>-----<br/>low_node_: shared_ptr"]
    Node2["Node<br/>(src/search/dag_classic/node.h)<br/>-----<br/>low_node_: shared_ptr"]
    
    LowNode["LowNode<br/>(src/search/dag_classic/node.h)<br/>-----<br/>wl_, d_, m_, n_<br/>edges_: unique_ptr<br/>num_parents_: atomic"]
    
    Node1 -->|"shared_ptr"| LowNode
    Node2 -->|"shared_ptr"| LowNode
    
    TT["TranspositionTable<br/>(src/search/dag_classic/search.h)"]
    TT -.->|"lookup"| LowNode
```

Sources: `src/search/dag_classic/node.h:54-94`(), `src/search/dag_classic/node.h:249-479`()

## Search Iteration Details

### Selection Phase: PUCT Formula

During tree traversal, each child edge is scored using the PUCT formula:
**Score = Q + U + M**

- **Q**: Expected value (`WL + draw_score * D`).
- **U**: Exploration bonus based on policy prior `P` and visit counts.
- **M**: Moves-left utility (optional), calculated by `MEvaluator` to favor shorter wins and longer losses.

Sources: `src/search/dag_classic/search.cc:80-150`(), `src/search/classic/search.cc:78-148`()

### Virtual Loss and Parallelization

To coordinate parallel workers:
- When selecting a node, `n_in_flight_` is incremented (virtual loss), making it less attractive to other threads until the evaluation returns.
- Workers gather nodes into a minibatch before calling `Backend::EvaluateBatch`.

Sources: `src/search/dag_classic/search.cc:1349-1391`(), `src/search/classic/search.cc:890-933`()

## Search Worker Parallelization

Each search spawns multiple `SearchWorker` threads that independently execute MCTS iterations.

**Search Worker Architecture**

```mermaid
graph TB
    Search["Search<br/>(src/search/classic/search.h)"]
    Watchdog["WatchdogThread<br/>(src/search/classic/search.cc)"]
    Worker1["SearchWorker 1"]
    WorkerN["SearchWorker N"]
    
    Search -->|"spawns"| Watchdog
    Search -->|"spawns"| Worker1
    Search -->|"spawns"| WorkerN
    
    Tree["Search Tree<br/>(shared)"]
    Backend["Backend<br/>(NN evaluation)"]
    
    Worker1 -->|"reads/writes"| Tree
    WorkerN -->|"reads/writes"| Tree
    Worker1 -->|"queries"| Backend
```

Sources: `src/search/classic/search.h:50-176`(), `src/search/dag_classic/search.h:55-174`()

## Temperature and Best Move Selection

After search completes, `GetBestMove` selects the move. If temperature `T > 0` is enabled (common in self-play), it samples from a distribution weighted by `N^(1/T)`. Otherwise, it picks the move with the highest visit count.

Sources: `src/search/classic/search.cc:814-874`(), `src/search/dag_classic/search.cc:893-953`()

## WDL Rescaling and Contempt

The search can apply WDL (Win-Draw-Loss) rescaling to account for contempt. This involves mapping the neural network's `v` and `d` outputs through logistic functions to adjust the engine's bias toward winning vs. drawing.

Sources: `src/search/classic/search.cc:178-210`(), `src/search/dag_classic/search.cc:178-210`()

## Statistics and UCI Output

During search, statistics are periodically sent to the GUI via `SendUciInfo`. This includes `depth`, `seldepth`, `nodes`, `nps`, `score`, and the `pv` (Principal Variation).

Sources: `src/search/classic/search.cc:261-381`(), `src/search/dag_classic/search.cc:311-432`()

## Synchronization and Thread Safety

The search uses `Mutex` and `std::atomic` variables to coordinate parallel workers. `stop_` is an atomic flag monitored by the `WatchdogThread` to terminate search when time or node limits are reached.

Sources: `src/search/classic/search.h:143-157`(), `src/search/dag_classic/search.h:150-166`()

## Integration Points

The search system integrates with other subsystems:
- **Neural Network**: Via the `Backend` interface for position evaluation.
- **Tablebases**: Via `SyzygyTablebase` for root probing and terminal node detection.
- **UCI**: Via `UciResponder` for communicating with the chess GUI.

Sources: `src/search/search.h:46-87`(), `src/search/classic/search.cc:53-76`(), `src/search/dag_classic/search.cc:55-78`()

---

