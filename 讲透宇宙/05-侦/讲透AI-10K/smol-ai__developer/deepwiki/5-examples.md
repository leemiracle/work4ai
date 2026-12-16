<!-- source: DeepWiki mcp.deepwiki.com · repo smol-ai/developer · page 5 Examples · fetched 2026-11-19 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/v1_pong_game/ai.js](examples/v1_pong_game/ai.js)
- [examples/v1_pong_game/index.html](examples/v1_pong_game/index.html)
- [examples/v1_pong_game/main.js](examples/v1_pong_game/main.js)
- [examples/v1_pong_game/shared_deps.md](examples/v1_pong_game/shared_deps.md)

</details>



This page showcases sample applications created with the smol dev system to demonstrate its capabilities in generating functional codebases from natural language prompts. These examples provide concrete illustrations of what smol dev can produce and how the generated code is structured.

## Overview of Examples

Examples in the smol-ai/developer repository serve as practical demonstrations of the system's capabilities. They bridge the gap between the conceptual understanding of what smol dev does and the concrete implementation details of the generated code.

```mermaid
flowchart TD
    subgraph "User Input"
        prompt["Natural Language Prompt"]
    end
    
    subgraph "Smol Dev System"
        planning["Planning Phase"]
        file_paths["File Path Specification"]
        code_gen["Code Generation"]
    end
    
    subgraph "Output Examples"
        pong["v1_pong_game"]
        other["Other Examples"]
    end
    
    prompt --> planning
    planning --> file_paths
    file_paths --> code_gen
    code_gen --> pong
    code_gen --> other
```

Sources: [examples/v1_pong_game/shared_deps.md:1-36]()

## Example: v1_pong_game

The v1_pong_game example is a complete browser-based implementation of the classic Pong arcade game. This example demonstrates smol dev's ability to generate a functional interactive web application with game logic, user input handling, and AI opponent behavior.

### Architecture Overview

The Pong game uses a simple but effective architecture typical of browser-based games:

```mermaid
graph TD
    subgraph "HTML Structure"
        index["index.html"]
        canvas["gameArea Canvas"]
        p_paddle["playerPaddle Div"]
        ai_paddle["aiPaddle Div"]
    end
    
    subgraph "JavaScript Logic"
        main["main.js"]
        ai["ai.js"]
    end
    
    index --> canvas
    index --> p_paddle
    index --> ai_paddle
    index --> main
    index --> ai
    main <--> ai
```

Sources: [examples/v1_pong_game/index.html:1-15](), [examples/v1_pong_game/shared_deps.md:1-9]()

### Game Entities and Relationships

The game implements several key entities that interact with each other:

```mermaid
classDiagram
    class canvas {
        width: 400
        height: 400
        ctx: 2d context
    }
    
    class playerPaddle {
        x: 0
        y: 200
        width: 10
        height: 100
        playerMove(event)
    }
    
    class aiPaddle {
        x: 390
        y: 200
        width: 10
        height: 100
        aiDecision(ball, aiPaddle)
    }
    
    class ball {
        x: 200
        y: 200
        radius: 5
        dx: 2
        dy: 2
    }
    
    class score {
        player: 0
        ai: 0
    }
    
    playerPaddle -- ball : "collides with"
    aiPaddle -- ball : "collides with"
    ball -- score : "updates"
```

Sources: [examples/v1_pong_game/main.js:1-7](), [examples/v1_pong_game/shared_deps.md:14-17]()

### Core Game Functions

The game logic is primarily implemented in `main.js` with key functions that handle different aspects of gameplay:

| Function | Purpose |
|----------|---------|
| `startGame()` | Initializes the game state, resets paddles, ball position and score |
| `playerMove(event)` | Controls the player's paddle based on mouse movement |
| `aiMove()` | Controls the AI paddle based on the ball's position |
| `checkCollision()` | Detects and handles collisions between ball and paddles/boundaries |
| `updateScore()` | Updates score when ball passes a paddle and resets game state |
| `increaseBallSpeed()` | Increases ball speed after each paddle collision for increasing difficulty |
| `updateGame()` | Main game loop that updates all game elements and renders the game |
| `drawGame()` | Renders all game elements (paddles, ball, score) on the canvas |

Sources: [examples/v1_pong_game/main.js:9-119](), [examples/v1_pong_game/shared_deps.md:18-26]()

### AI Implementation

The AI opponent's behavior is defined in `ai.js` and provides a challenging but beatable computer opponent:

```mermaid
flowchart TD
    A["aiDecision(ball, aiPaddle)"] --> B{"Ball above paddle?"}
    B -->|"Yes & Random > aiError"| C["Move paddle up"]
    B -->|No| D{"Ball below paddle?"}
    D -->|"Yes & Random > aiError"| E["Move paddle down"]
    D -->|No| F["Do nothing"]
    
    subgraph "AI Variables"
        G["aiSpeed = 2"]
        H["aiError = 0.05"]
    end
```

The AI implementation includes:
- A configurable speed parameter (`aiSpeed`) that determines how quickly the AI paddle moves
- An error rate parameter (`aiError`) that introduces randomness into the AI's decisions, making it imperfect and more human-like

Sources: [examples/v1_pong_game/ai.js:1-23](), [examples/v1_pong_game/shared_deps.md:28-34]()

### Game Execution Flow

The following diagram illustrates the execution flow of the Pong game:

```mermaid
sequenceDiagram
    participant User
    participant Canvas as "canvas (gameArea)"
    participant Player as "playerPaddle"
    participant Ball as "ball"
    participant AI as "aiPaddle"
    participant Score as "score"
    
    Note over Ball,Score: Game Initialization via startGame()
    
    loop Game Loop (updateGame)
        User->>Canvas: Mouse Movement
        Canvas->>Player: playerMove(event)
        Ball->>Ball: Update Position (x+=dx, y+=dy)
        AI->>AI: aiMove() or aiDecision()
        Ball->>Player: checkCollision()
        Ball->>AI: checkCollision()
        Ball->>Score: updateScore()
        Canvas->>Canvas: drawGame()
        Note over Canvas: requestAnimationFrame(updateGame)
    end
```

Sources: [examples/v1_pong_game/main.js:76-97](), [examples/v1_pong_game/ai.js:12-22]()

### Code Generation Insights

The `shared_deps.md` file provides insight into how smol dev analyzed and planned the application structure before generating the code. This planning document shows:

1. A breakdown of the required files (`index.html`, `style.css`, `main.js`, `ai.js`)
2. The DOM elements needed in the HTML structure
3. The variables and functions required in each JavaScript file
4. The relationships between different components

This represents the "planning phase" of smol dev's code generation process, as described in the [Core Architecture](#1.1) page.

Sources: [examples/v1_pong_game/shared_deps.md:1-36]()

## What This Example Demonstrates

The Pong game example highlights several capabilities of smol dev:

1. **Complete Application Generation**: A fully functional web application with multiple interacting components
2. **Game Physics**: Implementation of movement, collision detection, and scoring
3. **User Interaction**: Proper handling of user input through event listeners
4. **AI Logic**: Creation of a simple but effective AI opponent with configurable behavior
5. **Clean Code Structure**: Well-organized code with separation of concerns
6. **Shared Dependencies Management**: Proper planning of how different components interact

```mermaid
graph TD
    subgraph "Prompt to Code Translation"
        A["Natural Language Game Description"] -->|"Planning Phase"| B["shared_deps.md"]
        B -->|"File Path Specification"| C["Determine Required Files"]
        C -->|"Code Generation"| D["Generated Code Files"]
    end
    
    subgraph "Generated Files"
        D --> E["index.html"]
        D --> F["main.js"]
        D --> G["ai.js"]
        D --> H["style.css"]
    end
```

Sources: [examples/v1_pong_game/shared_deps.md:1-36]()

## Running the Examples

To run the v1_pong_game example:

1. Clone the smol-ai/developer repository
2. Navigate to the `examples/v1_pong_game` directory
3. Open `index.html` in a web browser

The game allows you to control the left paddle with your mouse movement, while the AI controls the right paddle. The score is displayed at the top of the game area.

Sources: [examples/v1_pong_game/index.html:1-15](), [examples/v1_pong_game/main.js:22-28]()

## Example Creation Process

When using smol dev to create an example like the Pong game, the process typically follows these steps:

1. **Prompt Creation**: Write a detailed natural language description of the desired application
2. **Prompt Processing**: The system analyzes the prompt to understand the requirements
3. **Planning**: The system creates a plan for the application structure (as seen in `shared_deps.md`)
4. **File Path Specification**: The system determines what files need to be created
5. **Code Generation**: The system generates the actual code for each file
6. **Output**: The final codebase is produced

The examples directory serves as a showcase of what can be achieved with well-crafted prompts.

Sources: [examples/v1_pong_game/shared_deps.md:1-36]()

## Conclusion

The examples in the smol-ai/developer repository demonstrate the system's ability to generate functional applications from natural language descriptions. The v1_pong_game example shows how smol dev can create a complete, interactive web application with complex behavior.

These examples serve as both demonstrations of the system's capabilities and learning resources for users who want to understand how to effectively use smol dev for their own projects.

---

