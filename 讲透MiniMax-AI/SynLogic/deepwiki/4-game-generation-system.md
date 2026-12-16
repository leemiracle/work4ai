<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/SynLogic · page 4 Game Generation System · fetched 2026-12-14 -->

# Game Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/base/game.py](games/base/game.py)
- [games/tasks/arrow_maze/README.md](games/tasks/arrow_maze/README.md)
- [games/tasks/arrow_maze/scripts/arrow_maze.py](games/tasks/arrow_maze/scripts/arrow_maze.py)

</details>



## Purpose and Scope

The Game Generation System provides interactive puzzle generation capabilities within the SynLogic framework, specifically focusing on spatial reasoning and logic games that produce verifiable solutions. This system implements the abstract `Game` interface to create structured puzzle experiences with automated verification.

For information about the underlying content generation interfaces that games extend, see [Content Generation Interfaces](#2.3). For details about the verification mechanisms used by games, see [Task Verification System](#3).

The current implementation includes two primary game types: Arrow Maze puzzles and Boolean Expressions games, with the Arrow Maze representing the most comprehensive implementation of the game generation architecture.

Sources: [games/base/game.py:1-43](), [games/tasks/arrow_maze/README.md:1-88]()

## Game Architecture Overview

### Base Game Interface

The game generation system is built on the abstract `Game` class that defines the core interface for all interactive puzzle implementations.

```mermaid
classDiagram
    class Game {
        <<abstract>>
        +string name
        +Verifier verifier
        +__init__(name, verifier)
        +generate(num_of_questions, max_attempts)* List~Data~
        +verify(data, test_solution) bool
        +extract_answer(test_solution)* str
    }
    
    class ArrowMaze {
        +ARROWS dict
        +__init__()
        +generate(num_of_questions, max_attempts, width, height, arrow_fill_rate_min, arrow_fill_rate_max) List~Data~
        +extract_answer(test_solution) str
        +_generate_maze(n, m, num_numbers, min_numbers) Tuple
        +_is_valid_maze(maze, solution) bool
        +_count_arrow_rays(solution, i, j) int
    }
    
    class ArrowMazeVerifier {
        +verify(data, test_solution) float
        +extract_answer(test_solution) str
    }
    
    class Data {
        +string question
        +string answer
        +dict metadata
    }
    
    Game <|-- ArrowMaze
    Game --> Verifier : composition
    Game --> Data : uses
    ArrowMaze --> ArrowMazeVerifier : uses
```

**Game Interface Components**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `name` | Game identifier | String describing the game type |
| `verifier` | Answer validation | Composed verifier instance for solution checking |
| `generate()` | Puzzle creation | Abstract method for generating game instances |
| `extract_answer()` | Solution parsing | Abstract method for parsing model responses |
| `verify()` | Solution validation | Delegates to composed verifier |

Sources: [games/base/game.py:7-43]()

### Game Generation Process

```mermaid
flowchart TD
    A["generate(num_of_questions, max_attempts, ...)"] --> B["Initialize parameters"]
    B --> C["Generate single puzzle instance"]
    C --> D["_generate_maze(n, m, num_numbers)"]
    D --> E["Place numbers in grid regions"]
    E --> F["Create arrow rays from numbers"]
    F --> G["Fill remaining cells with arrows"]
    G --> H["_is_valid_maze(maze, solution)"]
    H --> I{Valid?}
    I -->|No| J["Increment attempts"]
    J --> K{attempts < max_attempts?}
    K -->|Yes| C
    K -->|No| L["Return generated puzzles"]
    I -->|Yes| M["Create Data object with metadata"]
    M --> N["Add to results list"]
    N --> O{Need more puzzles?}
    O -->|Yes| C
    O -->|No| L
```

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:42-128]()

## Arrow Maze Implementation

### Core Game Mechanics

The `ArrowMaze` class implements a spatial reasoning puzzle where players must fill grid cells with directional arrows that form ray sequences originating from numbered cells.

```mermaid
graph TB
    subgraph "ArrowMaze Generation Pipeline"
        A["ArrowMaze.__init__()"] --> B["Initialize ARROWS mapping"]
        B --> C["Set ArrowMazeVerifier"]
        
        D["generate()"] --> E["_generate_maze()"]
        E --> F["Place numbers in 9 grid regions"]
        F --> G["Create arrow rays from numbers"]
        G --> H["Apply arrow_fill_rate prefilling"]
        H --> I["_is_valid_maze() validation"]
        I --> J["prompt_arrow_maze() question generation"]
        J --> K["Create Data object with metadata"]
    end
    
    subgraph "Arrow Direction System"
        L["ARROWS = {"] 
        M["'↑': (-1, 0)"]
        N["'↓': (1, 0)"] 
        O["'←': (0, -1)"]
        P["'→': (0, 1)"]
        Q["'↖': (-1, -1)"]
        R["'↗': (-1, 1)"]
        S["'↘': (1, 1)"]
        T["'↙': (1, -1)"]
        U["}"]
        L --> M
        L --> N
        L --> O
        L --> P
        L --> Q
        L --> R
        L --> S
        L --> T
        L --> U
    end
    
    subgraph "Validation Components"
        V["_count_arrow_rays()"]
        W["_mark_covered_arrows()"]
        X["_is_valid_maze()"]
        V --> X
        W --> X
    end
```

**Arrow Maze Parameters**

| Parameter | Type | Range | Purpose |
|-----------|------|-------|---------|
| `width` | int | 4-12 | Grid column count |
| `height` | int | 4-12 | Grid row count |
| `arrow_fill_rate_min` | float | 0.0-1.0 | Minimum pre-filled arrow ratio |
| `arrow_fill_rate_max` | float | 0.0-1.0 | Maximum pre-filled arrow ratio |
| `num_numbers` | int | 4-width+height | Count of number cells to place |

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:24-34](), [games/tasks/arrow_maze/scripts/arrow_maze.py:42-55]()

### Maze Generation Algorithm

The maze generation process uses a sophisticated multi-stage approach to create valid puzzles:

```mermaid
flowchart TD
    A["_generate_maze(n, m, num_numbers)"] --> B["Initialize empty maze and solution grids"]
    B --> C["Divide grid into 9 regions"]
    C --> D["Distribute numbers across regions"]
    D --> E["Place numbers with distance constraints"]
    E --> F["For each number position:"]
    F --> G["Select random arrow directions"]
    G --> H["Create ray sequences in selected directions"]
    H --> I["Update number value = total arrows covered"]
    I --> J["Fill remaining X cells with arrows"]
    J --> K["Ensure all arrows are covered by some number"]
    K --> L["Optimize: merge value-1 numbers when possible"]
    L --> M["Final validation with _is_valid_maze()"]
    M --> N{Valid?}
    N -->|No| O["Fall back to _generate_basic_maze()"]
    N -->|Yes| P["Return (maze, solution)"]
```

**Grid Region Distribution Strategy**

The algorithm divides the grid into 9 regions to ensure balanced number placement:

| Region | Bounds | Purpose |
|--------|--------|---------|
| Top-Left | (0,0) to (n/3, m/3) | Corner constraint testing |
| Top-Center | (0, m/3) to (n/3, 2m/3) | Edge ray generation |
| Top-Right | (0, 2m/3) to (n/3, m) | Corner constraint testing |
| Center-Left | (n/3, 0) to (2n/3, m/3) | Edge ray generation |
| **Center** | (n/3, m/3) to (2n/3, 2m/3) | **Higher number density** |
| Center-Right | (n/3, 2m/3) to (2n/3, m) | Edge ray generation |
| Bottom-Left | (2n/3, 0) to (n, m/3) | Corner constraint testing |
| Bottom-Center | (2n/3, m/3) to (n, 2m/3) | Edge ray generation |
| Bottom-Right | (2n/3, 2m/3) to (n, m) | Corner constraint testing |

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:130-250](), [games/tasks/arrow_maze/scripts/arrow_maze.py:148-188]()

### Answer Extraction and Verification

The `ArrowMaze.extract_answer()` method uses sophisticated pattern matching to parse model responses:

```mermaid
flowchart TD
    A["extract_answer(test_solution)"] --> B["Try Python code block patterns"]
    B --> C["regex: ```python\\s*\\n(.*?\\[.*?\\].*?)\\n```"]
    C --> D["regex: ```\\s*\\n(.*?\\[.*?\\].*?)\\n```"]
    D --> E["regex: ```(.*?\\[.*?\\].*?)```"]
    E --> F{Found code block?}
    F -->|Yes| G["eval() Python code"]
    G --> H{Valid 2D list?}
    H -->|Yes| I["json.dumps(grid)"]
    H -->|No| J["Try direct list pattern"]
    F -->|No| J
    J --> K["regex: \\[\\s*\\[.*?\\]\\s*\\]"]
    K --> L{Found list?}
    L -->|Yes| M["eval() list content"]
    M --> N{Valid 2D list?}
    N -->|Yes| I
    N -->|No| O["Return empty string"]
    L -->|No| O
```

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:1093-1141]()

## Integration with SynLogic Framework

### Data Object Structure

Games generate `Data` objects with comprehensive metadata for downstream processing:

```mermaid
graph LR
    subgraph "Data Object for Arrow Maze"
        A["Data"] --> B["question: prompt_arrow_maze()"]
        A --> C["answer: json.dumps(solution)"]
        A --> D["metadata: {"]
        D --> E["trace_id: uuid4()"]
        D --> F["maze: problem_grid"]
        D --> G["solution: solution_grid"]
        D --> H["height: n"]
        D --> I["width: m"]
        D --> J["arrow_fill_rate: float"]
        D --> K["}"]
    end
    
    subgraph "Verification Pipeline"
        L["ArrowMazeVerifier"] --> M["Grid size validation"]
        M --> N["Number position checking"]
        N --> O["Arrow symbol validation"]
        O --> P["Ray coverage verification"]
        P --> Q["Return accuracy score"]
    end
    
    subgraph "Output Integration"
        R["JSONL files"] --> S["HuggingFace datasets"]
        T["Verifiable rewards"] --> U["RL training data"]
    end
    
    A --> L
    A --> R
    A --> T
```

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:105-117]()

### Command Line Interface

The Arrow Maze system provides comprehensive CLI options for data generation:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--num_of_data` | 100 | Number of puzzles to generate |
| `--max_attempts` | 10000 | Maximum generation attempts per puzzle |
| `--width` | 8 | Grid width |
| `--height` | 8 | Grid height |
| `--arrow_fill_rate_min` | 0.0 | Minimum pre-fill ratio |
| `--arrow_fill_rate_max` | 0.0 | Maximum pre-fill ratio |

**Example Usage:**
```bash
python -m games.tasks.arrow_maze.scripts.arrow_maze \
  --num_of_data 100 \
  --width 8 \
  --height 8 \
  --arrow_fill_rate_min 0.0 \
  --arrow_fill_rate_max 0.3
```

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:1143-1198](), [games/tasks/arrow_maze/README.md:74-87]()

---

