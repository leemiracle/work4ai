<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/AgentVerse · extra page Pokemon Game Simulation · fetched 2026-11-13 -->

# Pokemon Game Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/dist/assets/may.png](ui/dist/assets/may.png)
- [ui/dist/assets/tilemaps/json/town.json](ui/dist/assets/tilemaps/json/town.json)
- [ui/src/classes/npc.ts](ui/src/classes/npc.ts)
- [ui/src/scenes/town/town.ts](ui/src/scenes/town/town.ts)
- [ui/src/utils.ts](ui/src/utils.ts)

</details>



## Purpose and Scope

This document explains the Pokemon Game Simulation environment in AgentVerse, a 2D game world where multiple AI-controlled Pokemon characters (NPCs) autonomously interact with each other and with a human player. The simulation uses a web-based frontend built with Phaser.js game engine and communicates with the AgentVerse backend for agent decision-making.

This simulation demonstrates multi-agent interaction in a spatial environment, allowing agents to move, converse, and make decisions based on their surroundings and context.

## System Overview

The Pokemon Game Simulation consists of two main components: a web-based game frontend and the AgentVerse agent backend. The frontend renders the game world and characters, while the backend powers the NPCs with language models.

```mermaid
flowchart TD
    subgraph "Frontend"
        TownScene["TownScene Class"]
        Player["Player Character"]
        NPCs["NPC Characters"]
        Map["Town Map"]
        UI["User Interface Components"]
    end

    subgraph "Backend"
        Agents["AgentVerse Agents"]
        LLM["Language Models"]
        Memory["Agent Memory"]
    end

    Player --> |"Interacts with"| NPCs
    NPCs --> |"Request decisions"| Agents
    TownScene --> |"Manages"| NPCs
    TownScene --> |"Manages"| Player
    TownScene --> |"Renders"| Map
    TownScene --> |"Shows"| UI
    
    Agents --> |"Uses"| LLM
    Agents --> |"Uses"| Memory
    
    TownScene <--> |"HTTP API\n/make_decision\n/chat\n/update_location"| Agents
```

Sources: [ui/src/scenes/town/town.ts:74-121](). [ui/src/scenes/town/town.ts:371-398]()

## Game Environment

### Town Map and Locations

The Pokemon game world is a tile-based map representing a typical Pokemon town with several key locations where agents can visit and interact:

| Location Name | Description |
|---------------|-------------|
| Pokemon Center | Healing facility for Pokemon |
| Pokemon Gym | Battle facility for trainers |
| Bike Store | Shop for bicycles |
| Shop | General merchandise store |
| Park | Recreational area |

The map is built using multiple tile layers including ground, wall, tree, flower, and house layers, with collision properties defined for obstacles.

```mermaid
graph TD
    subgraph "TownMap"
        PokemonCenter["Pokemon Center"]
        PokemonGym["Pokemon Gym"]
        BikeStore["Bike Store"]
        Shop["Shop"]
        Park["Park"]
    end
    
    NPC1["May"] --- Park
    NPC2["Birch"] --- Park
    NPC3["Steven"] --- PokemonGym
    NPC4["Maxie"] --- PokemonCenter
    NPC5["Archie"] --- Shop
    NPC6["Joseph"] --- BikeStore
    
    Player["Human Player\n(Brendan)"] --- |"Can move\nanywhere"| TownMap
```

Sources: [ui/dist/assets/tilemaps/json/town.json:235-300](). [ui/src/scenes/town/town.ts:127-156]()

### NPCs and Characters

The simulation features several named NPCs from the Pokemon universe, each with their own position, appearance and behavior:

| NPC Name | ID | Initial Location |
|----------|-------|----------|
| May | 0 | Park |
| Birch | 1 | Park |
| Steven | 2 | Pokemon Gym |
| Maxie | 3 | Pokemon Center |
| Archie | 4 | Shop |
| Joseph | 5 | Bike Store |

The player character (named "Brendan") can freely move around the map and initiate conversations with any NPC.

Sources: [ui/dist/assets/tilemaps/json/town.json:301-419](). [ui/src/scenes/town/town.ts:158-230]()

## Game Mechanics

### NPC Behavior System

NPCs in the simulation can perform two main actions, controlled by the AgentVerse agent backend:

1. **MoveTo**: Move to a different location in the town
2. **Speak**: Engage in conversation with another NPC or the player

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Moving: "MoveTo action"
    Idle --> Talking: "Speak action"
    Moving --> Idle: "Path completed"
    Talking --> Idle: "Conversation ended"
    Idle --> PlayerInteraction: "Player presses space"
    PlayerInteraction --> Idle: "Conversation ended"
    
    state PlayerInteraction {
        [*] --> WaitForInput
        WaitForInput --> ProcessingResponse: "Player submits message"
        ProcessingResponse --> DisplayingResponse: "Backend responds"
        DisplayingResponse --> [*]: "Player presses key"
    }
```

The NPC behavior cycle:
1. The `TownScene` periodically calls the backend's `/make_decision` endpoint
2. The backend LLM agent decides what action each NPC should take
3. The frontend executes the action (moving or speaking)
4. When movement completes, the NPC's location is updated via `/update_location`

Sources: [ui/src/scenes/town/town.ts:58-124](). [ui/src/classes/npc.ts:55-108]()

### NPC Movement

Movement is handled using Phaser's board plugin with pathfinding capabilities:

1. When an NPC receives a MoveTo action, the system:
   - Finds a random valid tile at the target location
   - Calculates a path using pathfinding
   - Moves the NPC along the path
   - Updates the NPC's registered location on the backend

2. The NPC navigates around obstacles (walls, trees, buildings, other NPCs)

```mermaid
flowchart TD
    MakeDecision["Agent makes MoveTo decision"]
    GetTile["Get random tile at location"]
    PathFind["Calculate path using pathfinder"]
    MoveNPC["Move NPC along path"]
    UpdateLocation["Update location on backend"]
    
    MakeDecision --> GetTile
    GetTile --> PathFind
    PathFind --> MoveNPC
    MoveNPC --> UpdateLocation
    
    subgraph "TownScene Methods"
        GetTile --> |"getRandomTileAtLocation()"| RandomTile
        PathFind --> |"pathFinder.findPath()"| Path
        MoveNPC --> |"moveNPC()"| Move
    end
    
    subgraph "NPC Methods"
        Move --> |"moveAlongPath()"| NPCMovement
        NPCMovement --> |"moveTo.moveTo()"| PhysicalMovement
    end
```

Sources: [ui/src/scenes/town/town.ts:516-533](). [ui/src/scenes/town/town.ts:448-473](). [ui/src/classes/npc.ts:208-219]()

### Player-NPC Interaction

Player interactions follow this process:

1. Player moves near an NPC and presses the space key
2. An input box appears for the player to type a message
3. The message is sent to the backend via `/chat` endpoint
4. The backend's language model generates a response for the NPC
5. The response is displayed as text above the NPC

Sources: [ui/src/scenes/town/town.ts:220-400]()

## Technical Implementation

### Frontend Architecture

The Pokemon simulation frontend is built with Phaser 3 and consists of several key components:

```mermaid
classDiagram
    class TownScene {
        -map: Tilemap
        -player: Player
        -npcGroup: Group
        -board: Board
        -pathFinder: PathFinder
        +initMap()
        +initSprite()
        +moveNPC()
        +getRandomTileAtLocation()
        +getNPCNeighbor()
        +createInputBox()
        +submitPrompt()
    }
    
    class NPC {
        -id: number
        -name: string
        -direction: number
        -moveTo: MoveTo
        -path: NodeType[]
        -textBox: Label
        +update()
        +changeDirection()
        +moveAlongPath()
        +setTextBox()
        +pauseMoving()
        +resumeMoving()
        +isMoving()
        +isTalking()
    }
    
    class Player {
        // Player properties and methods
    }
    
    TownScene "1" --> "1" Player: manages
    TownScene "1" --> "many" NPC: manages
    Actor <|-- NPC: extends
    Actor <|-- Player: extends
```

Sources: [ui/src/scenes/town/town.ts:17-577](). [ui/src/classes/npc.ts:13-246]()

### Backend Integration

The Pokemon simulation interfaces with the AgentVerse backend through HTTP API calls:

| Endpoint | Purpose | Payload | Response |
|----------|---------|---------|----------|
| `/make_decision` | Request NPC actions | `{ agent_ids: number[] }` | Array of agent actions (MoveTo/Speak) |
| `/chat` | Send player message to NPC | `{ content, sender, receiver_id, receiver }` | NPC response message |
| `/update_location` | Update NPC location | `{ agent_locations: {[name]: location} }` | - |

The frontend polls the backend every 5 seconds to receive new decisions for NPCs that are not currently moving or talking.

Sources: [ui/src/scenes/town/town.ts:58-124](). [ui/src/scenes/town/town.ts:371-398](). [ui/src/classes/npc.ts:71-83]()

### Decision-Making Flow

```mermaid
sequenceDiagram
    participant Frontend as Game Frontend
    participant Backend as AgentVerse Backend
    
    note over Frontend: Game update cycle (every 5s)
    
    Frontend->>Frontend: Find idle NPCs
    Frontend->>Backend: POST /make_decision with agent_ids
    Backend->>Backend: Agents use LLMs to decide actions
    Backend->>Frontend: Return NPC actions
    
    alt MoveTo action
        Frontend->>Frontend: Calculate path to location
        Frontend->>Frontend: Move NPC along path
        Frontend->>Backend: POST /update_location when complete
    else Speak action
        Frontend->>Frontend: Move NPC near target
        Frontend->>Frontend: Display speech text
    end
    
    note over Frontend: Player interaction
    
    Frontend->>Frontend: Player presses Space near NPC
    Frontend->>Frontend: Show input box
    Frontend->>Backend: POST /chat with player message
    Backend->>Backend: Process message with agent's LLM
    Backend->>Frontend: Return NPC response
    Frontend->>Frontend: Display response in text box
```

Sources: [ui/src/scenes/town/town.ts:58-124](). [ui/src/scenes/town/town.ts:220-400]()

## Agent Implementation

While the frontend code focuses on rendering the simulation, the actual intelligence of NPCs is implemented in the AgentVerse backend. Each NPC is controlled by an agent that has:

1. A memory of past interactions
2. Knowledge about their location and surroundings
3. Ability to make decisions about:
   - Where to move within the town
   - Who to speak with and what to say
   - How to respond to the player's messages

The agent implementation leverages language models to generate contextually appropriate responses and make decisions that create believable character behaviors in the Pokemon world.

The connections between frontend NPCs and backend agents are maintained by the agent_ids, which are used in all API calls to identify specific NPCs.

## Integrating with AgentVerse

The Pokemon simulation is a specialized environment in the AgentVerse framework. It demonstrates how multiple agents can interact in a spatial environment with autonomous movement and conversations. The simulation showcases:

1. Multi-agent cooperative and social behaviors
2. Integration of spatial reasoning with language-based interactions
3. Real-time agent decision-making in a dynamic environment
4. Human-agent interaction in an engaging game setting

The simulation can be used as a testbed for various agent behaviors and social dynamics in a constrained but rich environment.

---

