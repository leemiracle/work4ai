<!-- source: DeepWiki mcp.deepwiki.com · repo open-thought/reasoning-gym · page 4 Game Tasks · fetched 2026-12-07 -->

# Game Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/games/__init__.py](reasoning_gym/games/__init__.py)
- [reasoning_gym/games/emoji_mystery.py](reasoning_gym/games/emoji_mystery.py)
- [reasoning_gym/games/mini_sudoku.py](reasoning_gym/games/mini_sudoku.py)
- [reasoning_gym/games/sudoku.py](reasoning_gym/games/sudoku.py)
- [tests/test_emoji_mystery.py](tests/test_emoji_mystery.py)
- [tests/test_mini_sudoku.py](tests/test_mini_sudoku.py)
- [tests/test_sudoku.py](tests/test_sudoku.py)

</details>



## Purpose and Scope

This document details the game-based reasoning tasks implemented in the Reasoning Gym framework. Game tasks are designed to test and train spatial, logical, and strategic reasoning capabilities. They represent the third most important domain component in the Reasoning Gym architecture, after algorithmic and arithmetic tasks.

For information about other task domains, see [Task Domains](#1.2).

Sources: [reasoning_gym/games/__init__.py:1-7]()

## Overview of Game Tasks

The Reasoning Gym implements a variety of game-based reasoning tasks that follow a consistent architecture pattern. Each game task consists of:

1. A configuration class that controls puzzle generation parameters
2. A dataset class that handles procedural generation of puzzle instances
3. A curriculum class that defines difficulty progression

Together, these components provide a framework for generating, solving, and evaluating performance on game-based reasoning problems.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    class SudokuConfig {
        +min_empty: int
        +max_empty: int
        +seed: Optional[int]
        +size: int
        +validate()
    }
    
    class SudokuDataset {
        +__getitem__(idx)
        +score_answer(answer, entry)
        -_generate_solved_board(rng)
        -_create_puzzle(solved_board, num_empty, rng)
        -_count_solutions(board, limit)
    }
    
    class SudokuCurriculum {
        +_define_attributes()
    }
    
    ProceduralDataset <|-- SudokuDataset
    BaseCurriculum <|-- SudokuCurriculum
    SudokuConfig --> SudokuDataset: configures
    SudokuCurriculum --> SudokuConfig: generates
    
    note for SudokuConfig "Controls difficulty parameters"
    note for SudokuDataset "Generates puzzle instances"
    note for SudokuCurriculum "Defines difficulty progression"
```

**Game Task Architecture Diagram**

Sources: [reasoning_gym/games/sudoku.py:14-283](), [reasoning_gym/games/mini_sudoku.py:14-264]()

## Available Game Tasks

The Reasoning Gym currently implements the following game-based reasoning tasks:

| Task Name | Description | Primary Reasoning Challenge |
|-----------|-------------|---------------------------|
| Sudoku | 9×9 grid puzzle with number placement rules | Constraint satisfaction |
| Mini Sudoku | 4×4 grid version of Sudoku | Constraint satisfaction |
| Emoji Mystery | Decode a message hidden in emoji with variation selectors | Cryptography, pattern recognition |
| N-Queens | Place N queens on a chessboard without threats | Constraint satisfaction |
| Maze | Navigate through a generated maze | Path finding |
| Futoshiki | Number placement with inequality constraints | Constraint satisfaction |
| Sokoban | Box-pushing puzzle game | Planning, spatial reasoning |
| Tower of Hanoi | Classic disk movement puzzle | Sequential reasoning |
| Rush Hour | Sliding block puzzle | Planning, spatial reasoning |
| Knight Swap | Chess piece movement puzzle | Planning, spatial reasoning |
| Boxnet | Connect boxes in a network | Graph theory, spatial reasoning |
| Countdown | Number game with arithmetic operations | Arithmetic reasoning |
| Puzzle24 | Arrange numbers to sum to 24 | Arithmetic reasoning |
| Mahjong Puzzle | Tile matching puzzle | Pattern recognition |
| Tsumego | Go game life and death problems | Strategic reasoning |

Sources: [reasoning_gym/games/__init__.py:9-71]()

## Game Task Implementation Architecture

The following diagram shows how game tasks are structured and integrated into the larger Reasoning Gym framework:

```mermaid
flowchart TD
    subgraph "GamesModule["reasoning_gym/games"]
        SudokuTask["Sudoku Task"]
        MiniSudokuTask["Mini Sudoku Task"]
        EmojiMysteryTask["Emoji Mystery Task"]
        OtherGameTasks["Other Game Tasks"]
    end
    
    subgraph "SudokuTask"
        SudokuConfig["SudokuConfig
        - min_empty
        - max_empty
        - seed
        - size"]
        
        SudokuDataset["SudokuDataset
        - __getitem__()
        - score_answer()
        - _generate_solved_board()
        - _create_puzzle()"]
        
        SudokuCurriculum["SudokuCurriculum
        - _define_attributes()"]
    end
    
    subgraph "Factory["reasoning_gym/factory"]
        ProceduralDataset["ProceduralDataset"]
        RegisterDataset["register_dataset()"]
    end
    
    subgraph "Coaching["reasoning_gym/coaching"]
        BaseCurriculum["BaseCurriculum"]
        RangeAttributeDefinition["RangeAttributeDefinition"]
    end
    
    ProceduralDataset --> SudokuDataset: extends
    BaseCurriculum --> SudokuCurriculum: extends
    SudokuConfig --> SudokuDataset: configures
    SudokuCurriculum --> SudokuConfig: generates
    RegisterDataset --> SudokuTask: registers
    RangeAttributeDefinition --> SudokuCurriculum: defines difficulty
```

**Game Task Integration Diagram**

Sources: [reasoning_gym/games/sudoku.py:14-283](), [reasoning_gym/games/mini_sudoku.py:14-264](), [reasoning_gym/games/__init__.py:9-71]()

## Key Game Tasks

### Sudoku and Mini Sudoku

Sudoku puzzles are implemented in two variants:
- Standard 9×9 Sudoku (`SudokuDataset`)
- Mini 4×4 Sudoku (`MiniSudokuDataset`)

Both follow the classic Sudoku rules where each row, column, and box must contain all allowed numbers exactly once.

#### Configuration Options

Both Sudoku variants are configured primarily by the number of empty cells, which controls puzzle difficulty:

| Configuration | Sudoku | Mini Sudoku |
|---------------|--------|-------------|
| Board Size | 9×9 | 4×4 |
| Valid Numbers | 1-9 | 1-4 |
| Default min_empty | 30 | 8 |
| Default max_empty | 50 | 12 |
| Theoretical max_empty | 64 | 12 |

#### Generation Process

The puzzle generation follows these steps:

1. Generate a fully solved valid board:
   - Fill diagonal boxes (which can be populated independently)
   - Solve the rest using backtracking

2. Create the puzzle by strategically removing numbers:
   - Remove a random cell and check if the puzzle still has a unique solution
   - Continue until the desired number of empty cells is reached

```mermaid
flowchart TD
    Start["Generate Puzzle"] --> GenerateSolved["Generate Solved Board"]
    GenerateSolved --> FillDiagonal["Fill Diagonal Boxes"]
    FillDiagonal --> SolveRest["Solve Rest Using Backtracking"]
    SolveRest --> CreatePuzzle["Create Puzzle"]
    CreatePuzzle --> RemoveCell["Remove Random Cell"]
    RemoveCell --> CheckUnique{"Has Unique Solution?"}
    CheckUnique -->|"Yes"| CountEmptyCells{"Reached Target\nEmpty Cells?"}
    CheckUnique -->|"No"| UndoRemoval["Restore Cell"]
    UndoRemoval --> RemoveCell
    CountEmptyCells -->|"No"| RemoveCell
    CountEmptyCells -->|"Yes"| Finish["Return Puzzle"]
```

**Sudoku Generation Process**

Sources: [reasoning_gym/games/sudoku.py:108-187](), [reasoning_gym/games/mini_sudoku.py:93-161]()

#### Scoring

Both Sudoku implementations use a similar scoring method:

1. If the answer matches the expected solution exactly, score 1.0
2. If the answer contains the correct numbers but in a different format:
   - Calculate the proportion of correct numbers
   - Apply a 0.9 multiplier as a penalty for non-standard format
3. If the answer is longer than expected, penalize proportionally to excess length

Sources: [reasoning_gym/games/sudoku.py:228-244](), [reasoning_gym/games/mini_sudoku.py:209-244]()

### Emoji Mystery

Emoji Mystery is a cryptographic puzzle where a message is encoded within an emoji using variation selectors.

#### How It Works

1. The puzzle encodes a text sentence into an emoji using Unicode variation selectors
2. The solver must decode the hidden message using the provided hint (decoding function)

#### Encoding/Decoding Mechanism

The encoding works by:
1. Converting the sentence to UTF-8 bytes
2. Mapping each byte to a Unicode variation selector (characters in ranges 0xFE00-0xFE0F and 0xE0100-0xE01EF)
3. Appending these variation selectors to a base emoji

```mermaid
flowchart LR
    subgraph "EncodingProcess"
        Text["Original Text"] --> UTF8["Convert to UTF-8 Bytes"]
        UTF8 --> MapToSelectors["Map Bytes to\nVariation Selectors"]
        MapToSelectors --> AppendToEmoji["Append to Base Emoji"]
        AppendToEmoji --> EncodedEmoji["Encoded Emoji"]
    end
    
    subgraph "DecodingProcess"
        EncodedEmoji --> ExtractSelectors["Extract Variation Selectors"]
        ExtractSelectors --> MapToBytes["Map Selectors to Bytes"]
        MapToBytes --> BytesToUTF8["Convert Bytes to UTF-8"]
        BytesToUTF8 --> DecodedText["Decoded Text"]
    end
```

**Emoji Mystery Encoding/Decoding Process**

Sources: [reasoning_gym/games/emoji_mystery.py:208-233]()

#### Configuration and Curriculum

The Emoji Mystery task is primarily configured by sentence length:

- `min_words_in_sentence`: Minimum words in the encoded sentence (default: 3)
- `max_words_in_sentence`: Maximum words in the encoded sentence (default: 35)

The curriculum increases difficulty by progressively using longer sentences, with levels defined at 5, 10, 20, 30, 40, and 50 words.

Sources: [reasoning_gym/games/emoji_mystery.py:159-172](), [reasoning_gym/games/emoji_mystery.py:251-264]()

## Curriculum Learning for Game Tasks

All game tasks implement curriculum learning through their respective curriculum classes. These define how difficulty increases as the learner progresses.

Example curriculum attribute definitions:

- **Sudoku**: Empty cells range from 20-30 at lowest difficulty to 50-60 at highest
- **Mini Sudoku**: Empty cells range from 4-6 at lowest difficulty to 10-12 at highest
- **Emoji Mystery**: Sentence length ranges from 5-10 words at lowest difficulty to 40-50 at highest

The curriculum allows for:
- Incrementing difficulty using `increment_attr_level()`
- Decrementing difficulty using `decrement_attr_level()`
- Generating configurations at specific difficulty levels

Sources: [reasoning_gym/games/sudoku.py:266-280](), [reasoning_gym/games/mini_sudoku.py:247-261](), [reasoning_gym/games/emoji_mystery.py:251-264]()

## Creating New Game Tasks

New game tasks can be added by following the same pattern:

1. Create a configuration class with parameters controlling task generation
2. Implement a dataset class extending `ProceduralDataset`
3. Implement a curriculum class extending `BaseCurriculum`
4. Register the dataset using `register_dataset()`

For more detailed information on implementing custom datasets, see [Custom Dataset Creation](#9.1).

---

