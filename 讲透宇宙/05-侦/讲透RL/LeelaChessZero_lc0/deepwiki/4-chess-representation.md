<!-- source: DeepWiki mcp.deepwiki.com · repo LeelaChessZero/lc0 · page 4 Chess Representation · fetched 2026-11-13 -->

# Chess Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chess/bitboard.h](src/chess/bitboard.h)
- [src/chess/board.cc](src/chess/board.cc)
- [src/chess/board.h](src/chess/board.h)
- [src/chess/board_test.cc](src/chess/board_test.cc)
- [src/chess/gamestate.cc](src/chess/gamestate.cc)
- [src/chess/gamestate.h](src/chess/gamestate.h)
- [src/chess/position_test.cc](src/chess/position_test.cc)
- [src/chess/types.h](src/chess/types.h)
- [src/search/artifacts.h](src/search/artifacts.h)
- [src/search/register.cc](src/search/register.cc)
- [src/syzygy/syzygy.cc](src/syzygy/syzygy.cc)
- [src/syzygy/syzygy.h](src/syzygy/syzygy.h)
- [src/syzygy/syzygy_test.cc](src/syzygy/syzygy_test.cc)
- [src/utils/bititer.h](src/utils/bititer.h)

</details>



## Purpose and Scope

This document describes how chess positions, boards, and moves are represented internally in the lc0 codebase. It covers the core data structures used throughout the engine: `BitBoard`, `ChessBoard`, `Position`, and `PositionHistory`. 

For detailed information about move generation algorithms and magic bitboards, see [Bitboards and Move Generation](#4.1). For neural network input encoding formats and position history management, see [Position Encoding and History](#4.2). For endgame tablebase integration, see [Syzygy Tablebase Integration](#4.3).

## Core Data Structures

The chess representation system is built around a hierarchy of classes that efficiently encode board state, game history, and move information.

### Class Hierarchy and Relationships

```mermaid
graph TB
    BitBoard["BitBoard<br/>(bitboard.h:43-162)"]
    ChessBoard["ChessBoard<br/>(board.h:61-255)"]
    Position["Position<br/>(position.h:38-90)"]
    PositionHistory["PositionHistory<br/>(position.h:99-159)"]
    Move["Move<br/>(types.h:139-182)"]
    GameState["GameState<br/>(gamestate.h:38-46)"]
    
    ChessBoard -->|"contains multiple"| BitBoard
    ChessBoard -->|"stores"| Castlings["Castlings<br/>(board.h:123-207)"]
    Position -->|"contains"| ChessBoard
    Position -->|"stores metadata"| MetaData["rule50_ply_<br/>repetitions_<br/>ply_count_"]
    PositionHistory -->|"vector of"| Position
    ChessBoard -->|"generates"| Move
    GameState -->|"manages"| Position
    GameState -->|"stores"| Move
    
    style BitBoard fill:#f9f9f9
    style ChessBoard fill:#f9f9f9
    style Position fill:#f9f9f9
    style PositionHistory fill:#f9f9f9
```

**Sources:** [src/chess/bitboard.h:43-162](), [src/chess/board.h:61-255](), [src/chess/position.h:38-159](), [src/chess/types.h:139-182](), [src/chess/gamestate.h:38-46]()

### BitBoard: 64-bit Piece Representation

The `BitBoard` class wraps a 64-bit unsigned integer where each bit represents one square on the chessboard. Bit 0 corresponds to square a1, bit 7 to h1, bit 8 to a2, and bit 63 to h8.

| Property | Description | Implementation |
|----------|-------------|----------------|
| Storage | Single `uint64_t` | [src/chess/bitboard.h:161]() |
| Square Encoding | a1=0, h1=7, a2=8, h8=63 | [src/chess/bitboard.h:41-42]() |
| Operations | Set, reset, get, count, intersect | [src/chess/bitboard.h:88-104]() |
| Iteration | `BitIterator` for set bits | [src/chess/bitboard.h:115-117]() |
| Transformations | Mirror, flip, transpose | [src/chess/bitboard.h:106-107]() |

**Sources:** [src/chess/bitboard.h:43-162]()

### ChessBoard: Complete Position Representation

The `ChessBoard` class maintains the complete state of a chess position using multiple bitboards and additional metadata.

```mermaid
graph LR
    ChessBoard["ChessBoard"]
    
    ChessBoard --> our_pieces_["our_pieces_<br/>(BitBoard)"]
    ChessBoard --> their_pieces_["their_pieces_<br/>(BitBoard)"]
    ChessBoard --> rooks_["rooks_<br/>(BitBoard)"]
    ChessBoard --> bishops_["bishops_<br/>(BitBoard)"]
    ChessBoard --> pawns_["pawns_<br/>(BitBoard)"]
    ChessBoard --> our_king_["our_king_<br/>(Square)"]
    ChessBoard --> their_king_["their_king_<br/>(Square)"]
    ChessBoard --> castlings_["castlings_<br/>(Castlings)"]
    ChessBoard --> flipped_["flipped_<br/>(bool)"]
    
    style ChessBoard fill:#f9f9f9
```

**Sources:** [src/chess/board.h:231-255]()

### Piece Encoding Strategy

Pieces are stored using overlapping bitboards to minimize memory usage:

| Piece Type | Bitboard Combination |
|------------|---------------------|
| Pawns | `pawns_ & kPawnMask` |
| Knights | `(our_pieces_ \| their_pieces_) - pawns() - kings - rooks_ - bishops_` |
| Bishops | `bishops_ - rooks_` |
| Rooks | `rooks_ - bishops_` |
| Queens | `rooks_ & bishops_` |
| Kings | `our_king_` and `their_king_` squares |

This encoding allows queens to be represented implicitly by setting both the rook and bishop bits for the same square.

**Sources:** [src/chess/board.h:211-224]()

## Board Mirroring Convention

A critical design decision in lc0 is that the board is **always represented from the perspective of the player to move**. When it's Black's turn, the entire board is mirrored so that Black's pieces occupy the "our" bitboards and appear on ranks 1-2 (as if Black were playing from the bottom).

```mermaid
graph TB
    subgraph "White to Move"
        W1["Rank 8: Black pieces (their_pieces_)"]
        W2["Rank 7-2: "]
        W3["Rank 1: White pieces (our_pieces_)"]
    end
    
    subgraph "Black to Move (After Mirror)"
        B1["Rank 8: White pieces (their_pieces_)"]
        B2["Rank 7-2: "]
        B3["Rank 1: Black pieces (our_pieces_)"]
    end
    
    subgraph "Mirror Operation"
        MirrorFunc["ChessBoard::Mirror()<br/>(board.cc:57-69)"]
    end
    
    W1 --> MirrorFunc
    W3 --> MirrorFunc
    MirrorFunc --> B1
    MirrorFunc --> B3
```

**Key Points:**
- The `flipped_` flag indicates if the board has been mirrored (true = Black to move) [src/chess/board.h:254]()
- `Mirror()` method swaps `our_pieces_` with `their_pieces_` and flips all bitboards [src/chess/board.cc:57-69]()
- Kings are also swapped and their positions flipped [src/chess/board.cc:64-66]()
- This simplifies move generation and neural network encoding since both always work from the same perspective.

**Sources:** [src/chess/board.cc:57-69](), [src/chess/board.h:254]()

## Position and Game State Management

### Position Class

The `Position` class wraps a `ChessBoard` with additional game state information required for proper chess rules:

| Field | Type | Purpose |
|-------|------|---------|
| `us_board_` | `ChessBoard` | The board from perspective of player to move |
| `rule50_ply_` | `int` | Half-moves since last pawn move or capture |
| `repetitions_` | `int` | Number of times this position appeared before |
| `cycle_length_` | `int` | Half-moves since previous repetition |
| `ply_count_` | `int` | Total half-moves since game start |

**Sources:** [src/chess/position.h:78-90]()

### PositionHistory Class

`PositionHistory` maintains a vector of `Position` objects representing the game history. This is essential for detecting threefold repetition and tracking the 50-move rule.

```mermaid
sequenceDiagram
    participant Game
    participant PosHistory as PositionHistory
    participant Pos as Position
    participant Board as ChessBoard
    
    Game->>PosHistory: Reset(board, rule50, gameply)
    PosHistory->>Pos: Create initial Position
    
    loop Each Move
        Game->>PosHistory: Append(move)
        PosHistory->>Pos: Position(parent, move)
        Pos->>Board: ApplyMove(move)
        Pos->>Board: Mirror()
        PosHistory->>PosHistory: ComputeLastMoveRepetitions()
        Note over PosHistory: Updates repetition count
    end
    
    Game->>PosHistory: ComputeGameResult()
    PosHistory-->>Game: GameResult
```

**Sources:** [src/chess/position.cc:94-130](), [src/chess/position.h:99-159]()

## FEN String Parsing and Generation

The system supports Forsyth-Edwards Notation (FEN) for position initialization:

**Parsing Flow:**
1. `ChessBoard::SetFromFen()` parses FEN string into board state [src/chess/board.cc:977-1064]().
2. Handles piece placement, side to move, castling rights, en passant, and counters.
3. Supports partial FEN strings with defaults [src/chess/board_test.cc:46-68]().
4. Validates piece positions (e.g., no pawns on rank 1 or 8) [src/chess/board_test.cc:30-35]().

**Generation:**
1. `BoardToFen()` converts `ChessBoard` to FEN piece placement and state.
2. `PositionToFen()` adds rule50 and move number from `Position` [src/chess/position.cc:151-157]().

**Sources:** [src/chess/board.cc:977-1064](), [src/chess/position.cc:151-157](), [src/chess/board_test.cc:30-68]()

## Move Representation

Moves are represented by the `Move` class (defined in `types.h`) which encodes:
- Source square (`from`)
- Destination square (`to`)
- Special move flags (castling, en passant, promotion)
- Promotion piece type (if applicable)

The encoding is designed to fit compactly while supporting all chess move types. For example, `Move::WhiteCastling` takes the king and rook files as arguments [src/chess/types.h:150-152]().

**Sources:** [src/chess/types.h:139-182](), [src/chess/board.cc:596-726]()

## Magic Bitboards for Move Generation

Move generation for sliding pieces (rooks, bishops, queens) uses magic bitboards.

**Initialization:** `InitializeMagicBitboards()` builds attack tables at startup [src/chess/board.h:40]().

**Key Components:**
| Component | Description |
|-----------|-------------|
| `kRookAttacks` | Pre-computed rook attacks per square |
| `kBishopAttacks` | Pre-computed bishop attacks per square |
| `kKnightAttacks` | Pre-computed knight attacks per square |

The system supports both traditional magic bitboards and modern PEXT instruction when available [src/chess/board.cc:41-44]().

**Sources:** [src/chess/board.cc:40-148](), [src/chess/board.h:40]()

## Endgame Tablebase Integration

Lc0 integrates Syzygy tablebases via the `SyzygyTablebase` class.

| Feature | Implementation |
|---------|----------------|
| WDL Probing | `probe_wdl(pos, result)` [src/syzygy/syzygy.h:78]() |
| DTZ Probing | `probe_dtz(pos, result)` [src/syzygy/syzygy.h:83]() |
| Root Probing | `root_probe(pos, ...)` [src/syzygy/syzygy.h:92]() |

For details, see [Syzygy Tablebase Integration](#4.3).

**Sources:** [src/syzygy/syzygy.h:61-110](), [src/syzygy/syzygy.cc:185-225]()

## En Passant Encoding

En passant state is encoded within the `pawns_` bitboard using ranks 1 and 8 (which cannot normally contain pawns):
- A bit set on rank 1 indicates an en passant target for "ours".
- A bit set on rank 8 indicates an en passant target for "theirs".
- The `kPawnMask` (0x00FFFFFFFFFFFF00ULL) is used to filter real pawns from these flags [src/chess/board.cc:53]().

**Sources:** [src/chess/board.cc:53](), [src/chess/board.h:246-249]()

---

