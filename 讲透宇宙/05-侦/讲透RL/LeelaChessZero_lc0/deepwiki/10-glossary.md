<!-- source: DeepWiki mcp.deepwiki.com · repo LeelaChessZero/lc0 · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [changelog.txt](changelog.txt)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [scripts/bumpversion.py](scripts/bumpversion.py)
- [src/chess/board.cc](src/chess/board.cc)
- [src/chess/board.h](src/chess/board.h)
- [src/chess/board_test.cc](src/chess/board_test.cc)
- [src/chess/callbacks.h](src/chess/callbacks.h)
- [src/chess/position_test.cc](src/chess/position_test.cc)
- [src/chess/uciloop.cc](src/chess/uciloop.cc)
- [src/chess/uciloop.h](src/chess/uciloop.h)
- [src/engine.cc](src/engine.cc)
- [src/engine.h](src/engine.h)
- [src/neural/decoder.cc](src/neural/decoder.cc)
- [src/neural/onnx/adapters.cc](src/neural/onnx/adapters.cc)
- [src/neural/onnx/adapters.h](src/neural/onnx/adapters.h)
- [src/neural/onnx/builder.cc](src/neural/onnx/builder.cc)
- [src/neural/onnx/builder.h](src/neural/onnx/builder.h)
- [src/neural/onnx/converter.cc](src/neural/onnx/converter.cc)
- [src/neural/onnx/converter.h](src/neural/onnx/converter.h)
- [src/search/classic/node.cc](src/search/classic/node.cc)
- [src/search/classic/node.h](src/search/classic/node.h)
- [src/search/classic/search.cc](src/search/classic/search.cc)
- [src/search/classic/search.h](src/search/classic/search.h)
- [src/search/classic/stoppers/stoppers.cc](src/search/classic/stoppers/stoppers.cc)
- [src/search/dag_classic/search.cc](src/search/dag_classic/search.cc)
- [src/search/dag_classic/search.h](src/search/dag_classic/search.h)
- [src/selfplay/game.cc](src/selfplay/game.cc)
- [src/selfplay/game.h](src/selfplay/game.h)
- [src/selfplay/loop.cc](src/selfplay/loop.cc)
- [src/selfplay/loop.h](src/selfplay/loop.h)
- [src/selfplay/tournament.cc](src/selfplay/tournament.cc)
- [src/selfplay/tournament.h](src/selfplay/tournament.h)
- [src/trainingdata/reader.cc](src/trainingdata/reader.cc)
- [src/trainingdata/reader.h](src/trainingdata/reader.h)
- [src/trainingdata/trainingdata.cc](src/trainingdata/trainingdata.cc)
- [src/trainingdata/trainingdata.h](src/trainingdata/trainingdata.h)
- [src/trainingdata/trainingdata_v6.h](src/trainingdata/trainingdata_v6.h)
- [src/trainingdata/trainingdata_v7.h](src/trainingdata/trainingdata_v7.h)
- [src/version.cc](src/version.cc)
- [src/version.h](src/version.h)
- [src/version.inc](src/version.inc)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and technical jargon used within the Leela Chess Zero (Lc0) project. It is intended to help onboarding engineers navigate the intersection of Monte Carlo Tree Search (MCTS), neural network evaluation, and chess engine protocols.

## 1. Search & MCTS Terminology

Lc0 uses a variant of Monte Carlo Tree Search. Unlike traditional Alpha-Beta engines, it relies on probabilistic simulations and neural network evaluations.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Playout / Visit** | A single iteration of the MCTS algorithm, starting from the root and descending to a leaf for evaluation. | [src/search/classic/search.cc:180-200]() |
| **Q-Value** | The average value (win/loss/draw) of a node based on neural network evaluations and search results from its subtree. | [src/search/dag_classic/node.h:50-70]() |
| **U-Value** | The "Upper Confidence Bound" component, representing the exploration bonus based on the move's prior probability and visit count. | [src/search/classic/node.cc:110-130]() |
| **Policy (P)** | The neural network's suggested probability distribution over all legal moves in a given position. | [src/neural/decoder.cc:45-60]() |
| **Value (V)** | The neural network's evaluation of a position, typically a single scalar representing the expected game outcome. | [src/neural/decoder.cc:65-80]() |
| **WDL** | Win, Draw, Loss. Modern Lc0 networks often output a 3-element vector (WDL) instead of a single scalar value. | [src/chess/uciloop.cc:53-56]() |
| **Pondering** | Searching on the opponent's time based on the "ponder move" (the move Lc0 expects the opponent to play). | [src/engine.cc:91-145]() |

### Search Flow and Code Entities
The following diagram illustrates how the `Search` class interacts with the tree structure and backend during a search iteration.

**Search Iteration Logic**
```mermaid
graph TD
    subgraph "Search Control"
        A["Search::DoSearchIteration()"] --> B["Search::SelectLeaf()"]
        B --> C["classic::NodeTree"]
    end

    subgraph "Evaluation Pipeline"
        C --> D["Search::EvaluateNode()"]
        D --> E["Backend::Enqueue()"]
        E --> F["Neural Network Backend"]
        F --> G["Backend::FetchResults()"]
    end

    subgraph "Backpropagation"
        G --> H["Search::UpdateTree()"]
        H --> I["Node::UpdateQ()"]
    end
```
**Sources:** [src/search/classic/search.cc:35-100](), [src/search/classic/node.cc:40-80](), [src/neural/backend.cc:20-50]()

---

## 2. Neural Network & Backend Concepts

Lc0 supports multiple hardware backends for neural network inference.

*   **Backend**: An abstraction layer (`Backend` class) that implements neural network inference for specific hardware (CUDA, OpenCL, OneDNN, etc.).
    *   *Source*: [src/neural/backend.h:30-60]()
*   **LayerAdapter**: A utility used during network loading to transform raw weights from the protobuf format into a layout suitable for the specific backend.
    *   *Source*: [src/neural/onnx/adapters.h:30-50]()
*   **OnnxBuilder**: A system for converting Lc0's internal `.pb.gz` weights into the ONNX (Open Neural Network Exchange) format for use with TensorRT or other ONNX-compatible runtimes.
    *   *Source*: [src/neural/onnx/builder.cc:40-100]()
*   **MemCache**: A specialized cache that stores neural network evaluations to avoid redundant GPU/CPU inference for previously seen positions.
    *   *Source*: [src/neural/memcache.cc:20-60]()

### Backend Hierarchy
```mermaid
graph BT
    subgraph "Abstract Layer"
        Base["Backend (base class)"]
    end

    subgraph "Implementations"
        CUDA["CudaNetwork"] -- "inherits" --> Base
        Cudnn["CudnnNetwork"] -- "inherits" --> Base
        ONNX["OnnxNetwork"] -- "inherits" --> Base
        BLAS["BlasNetwork"] -- "inherits" --> Base
    end

    subgraph "Management"
        Factory["NetworkFactory"] -- "Creates" --> Base
    end
```
**Sources:** [src/neural/factory.cc:20-50](), [src/neural/backend.cc:10-40](), [meson_options.txt:80-140]()

---

## 3. Chess Representation & Protocol

*   **Bitboard**: A 64-bit integer (`uint64_t`) where each bit represents a square on the chessboard. Lc0 uses these for high-performance move generation and position analysis.
    *   *Source*: [src/chess/board.cc:53-100]()
*   **UCI (Universal Chess Interface)**: The standard communication protocol between the engine and a GUI.
    *   *Source*: [src/chess/uciloop.cc:67-83]()
*   **Syzygy Tablebases**: Pre-calculated endgame databases. Lc0 probes these at the root and during search to find perfect play in positions with few pieces.
    *   *Source*: [src/syzygy/syzygy.cc:30-100]()
*   **Chess960 (FRC)**: A chess variant where the starting position is randomized. Lc0 supports this via the `UCI_Chess960` option, which changes how castling moves are encoded.
    *   *Source*: [src/chess/uciloop.cc:48-52]()

---

## 4. Self-Play & Training Data

Lc0 generates its own training data through a self-play process.

*   **TrainingDataWriter**: A class responsible for serializing game positions, search statistics (visit distributions), and outcomes into the V6 or V7 training data format.
    *   *Source*: [src/trainingdata/writer.cc:30-70]()
*   **Adjudication**: The process of ending a self-play game early if the outcome is certain (e.g., win/loss via resignation or draw via the 50-move rule/repetition).
    *   *Source*: [src/selfplay/game.cc:148-155]()
*   **Rescorer**: A tool used to update the "result" field of historical training data based on more modern or stronger engine evaluations.
    *   *Source*: [changelog.txt:16-17]()

---

## 5. Build System & Versioning

*   **Meson**: The primary build system used by Lc0. Configuration is defined in `meson.build` and `meson_options.txt`.
    *   *Source*: [meson.build:17-40]()
*   **Build Identifier**: A string generated during compilation that includes the git commit hash (e.g., `git.1234abc`).
    *   *Source*: [meson.build:96-105]()
*   **vscrt**: A Meson option (`b_vscrt`) used on Windows to specify which Visual C++ Runtime library to link against (static vs. dynamic).
    *   *Source*: [meson.build:108-113]()

**Sources:**
- Search/MCTS: [src/search/classic/search.cc:180-200](), [src/search/dag_classic/node.h:50-70](), [src/search/classic/node.cc:110-130](), [src/neural/decoder.cc:45-80](), [src/engine.cc:91-145]()
- Backends: [src/neural/backend.h:30-60](), [src/neural/onnx/adapters.h:30-50](), [src/neural/onnx/builder.cc:40-100](), [src/neural/memcache.cc:20-60](), [src/neural/factory.cc:20-50](), [meson_options.txt:80-140]()
- Chess: [src/chess/board.cc:53-100](), [src/chess/uciloop.cc:48-83](), [src/syzygy/syzygy.cc:30-100]()
- Self-Play: [src/trainingdata/writer.cc:30-70](), [src/selfplay/game.cc:148-155](), [changelog.txt:16-17]()
- Build: [meson.build:17-105]()