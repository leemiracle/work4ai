<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gradient-bang · page 6 Frontend (Web Client) · fetched 2026-11-25 -->

# Frontend (Web Client)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/.ladle/LevaControls.tsx](client/app/.ladle/LevaControls.tsx)
- [client/app/package.json](client/app/package.json)
- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/components/panels/PlayerShipPanel.tsx](client/app/src/components/panels/PlayerShipPanel.tsx)
- [client/app/src/components/panels/RHSPanelContainer.tsx](client/app/src/components/panels/RHSPanelContainer.tsx)
- [client/app/src/components/panels/RHSPanelNav.tsx](client/app/src/components/panels/RHSPanelNav.tsx)
- [client/app/src/components/views/Game.tsx](client/app/src/components/views/Game.tsx)
- [client/app/src/css/index.css](client/app/src/css/index.css)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stores/uiSlice.ts](client/app/src/stores/uiSlice.ts)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)
- [client/app/src/utils/tailwind.ts](client/app/src/utils/tailwind.ts)
- [client/package.json](client/package.json)
- [client/pnpm-lock.yaml](client/pnpm-lock.yaml)
- [client/starfield/package.json](client/starfield/package.json)

</details>



The Frontend is a React-based single-page application that provides the visual interface for Gradient Bang. It handles real-time communication with AI agents via the Pipecat framework, renders interactive 2D/3D visualizations, and manages complex game state through a modular architecture.

For backend game server details, see [Backend (Game Server)](#4). For AI agent systems, see [AI Agent System](#5).

---

## Tech Stack

The frontend is built as a **pnpm monorepo** workspace with two core packages:

| Package | Purpose | Key Technologies |
|---------|---------|------------------|
| `@gradient-bang/app` | Main web application | React 19, Vite, Zustand, Radix UI, Pipecat |
| `@gradient-bang/starfield` | 3D background effects | Three.js, React Three Fiber, React Spring |

**Core Dependencies:**

- **Framework:** React 19.1.0 with TypeScript 5.9.3 [client/app/package.json:45-46]()
- **Build Tool:** Vite 7.0.4 with `@vitejs/plugin-react` [client/app/package.json:64-69]()
- **State Management:** Zustand 5.0.8 with Immer 10.1.3 [client/app/package.json:40-55]()
- **Real-Time Communication:** `@pipecat-ai/client-js` 1.7.0, `@pipecat-ai/client-react` 1.3.0 [client/app/package.json:17-18]()
- **UI Components:** Radix UI primitives (Dialog, Dropdown, Select, etc.) [client/app/package.json:21-33]()
- **Styling:** Tailwind CSS 4.1.11, `tw-animate-css`, Framer Motion (via `motion`) [client/app/package.json:42-51]()
- **Graphics:** Three.js 0.181.2 (via starfield package), Canvas 2D (map rendering) [client/starfield/package.json:38]()
- **Layout:** `react-resizable-panels` for dynamic UI sizing [client/app/package.json:48]()
- **Dev Tools:** Ladle 5.0.3 (component storybook), Leva (controls) [client/app/package.json:59-66]()

Sources: [client/app/package.json:1-80](), [client/starfield/package.json:1-55](), [client/package.json:1-56]()

---

## Architecture Overview

The following diagram maps high-level frontend concepts to their specific code entities.

```mermaid
graph TB
    subgraph "Entry & Transport"
        Main["main.tsx<br/>App Entry"]
        PipecatProvider["RTVIClientProvider<br/>@pipecat-ai/client-react"]
        GameProvider["GameProvider<br/>GameContext.tsx"]
    end
    
    subgraph "State Management (Zustand)"
        GameStore["useGameStore<br/>stores/game.ts"]
        subgraph "Slices"
            GameSlice["createGameSlice"]
            CombatSlice["createCombatSlice"]
            TaskSlice["createTaskSlice"]
            UISlice["createUISlice"]
        end
    end
    
    subgraph "UI Component Space"
        GameView["Game.tsx<br/>Main Layout"]
        TopBar["TopBar.tsx<br/>Status HUD"]
        ShipPanel["PlayerShipPanel.tsx<br/>Inventory & Stats"]
        TaskEngines["TaskEnginesPanel.tsx<br/>AI Agent Status"]
    end
    
    subgraph "Graphics Space"
        MapFX["SectorMapFX.tsx<br/>Canvas 2D Controller"]
        Starfield["Starfield.tsx<br/>Three.js / R3F Wrapper"]
    end
    
    Main --> PipecatProvider
    PipecatProvider --> GameProvider
    GameProvider --> GameStore
    GameStore --> GameSlice & CombatSlice & TaskSlice & UISlice
    
    GameProvider --> GameView
    GameView --> TopBar & ShipPanel & TaskEngines
    
    GameView --> MapFX
    GameView --> Starfield
```

**Key Architectural Patterns:**

1. **Event-Driven Hub:** The `GameProvider` component uses `useRTVIClientEvent` to listen for `RTVIEvent.ServerMessage` and update the global store [client/app/src/GameContext.tsx:132-135]().
2. **Modular Store:** The `useGameStore` is composed of multiple slices (Game, Combat, History, Map, Quest, Settings, Task, UI) to keep state logic manageable [client/app/src/stores/game.ts:9-16]().
3. **Canvas Rendering:** The map system uses a direct Canvas 2D API for performance, while the starfield uses WebGL via Three.js [client/app/src/components/views/Game.tsx:27]().
4. **Selector Pattern:** Components use generated selectors (e.g., `useGameStore.use.uiState()`) to minimize re-renders [client/app/src/stores/game.ts:23-31]().

Sources: [client/app/src/GameContext.tsx:33-127](), [client/app/src/stores/game.ts:1-143](), [client/app/src/components/views/Game.tsx:42-105]()

---

## GameContext & Event Processing

The `GameProvider` is the brain of the frontend, bridging the network layer and the application state.

### Event Processing Flow

```mermaid
sequenceDiagram
    participant Server as Game Server
    participant Pipecat as Pipecat Client
    participant Context as GameProvider
    participant Store as useGameStore
    
    Server->>Pipecat: WebSocket Message (JSON)
    Pipecat->>Context: RTVIEvent.ServerMessage
    Context->>Context: Identify event type
    
    alt Movement Event
        Context->>Store: setSector()
        Context->>Store: setUIState("moving")
    end
    
    alt Task Event
        Context->>Store: addActiveTask()
        Context->>Store: addTaskOutput()
    end
    
    alt Status Update
        Context->>Store: setPlayer()
        Context->>Store: setShip()
    end
```

**Key Responsibilities:**
- **Initialization:** Manages the lifecycle of connecting to the bot, including checking for `starfieldReady` before setting the game to a `ready` state [client/app/src/GameContext.tsx:68-127]().
- **Event Routing:** Parses incoming `ServerMessage` objects and routes them to appropriate store actions like `updateShip`, `setSector`, or `addActiveTask` [client/app/src/GameContext.tsx:132-215]().
- **State Normalization:** Handles complex payload extraction for player IDs, ship IDs, and sector IDs to ensure store consistency [client/app/src/GameContext.tsx:140-173]().

For details, see [GameContext & Event Processing](#6.2).

Sources: [client/app/src/GameContext.tsx:1-135](), [client/app/src/types/messages.ts:9-16]()

---

## State Management (Zustand)

The frontend utilizes **Zustand** with the `subscribeWithSelector` and `immer` middlewares for robust, reactive state management.

### Store Slices

| Slice | Responsibility | Key Entities |
|-------|----------------|--------------|
| **Game** | Core game entities | `player`, `ship`, `ships`, `sector` [client/app/src/stores/game.ts:54-67]() |
| **Combat** | Active combat sessions | `activeCombatSession`, `combatRounds` [client/app/src/stores/game.ts:9]() |
| **Task** | AI agent task tracking | `activeTasks`, `taskOutputs` [client/app/src/types/messages.ts:35-54]() |
| **UI** | View state and navigation | `uiState`, `activePanel`, `activeModal`, `toasts` [client/app/src/stores/uiSlice.ts:24-30]() |
| **Settings** | Client & Bot configuration | `renderStarfield`, `botModel` [client/app/src/GameContext.tsx:81]() |

**Action Dispatching:** The store provides a `dispatchAction` method that handles sending messages to the server (e.g., `user-text-input`) and managing `fetchPromises` for asynchronous actions [client/app/src/stores/game.ts:187-199]().

For details, see [State Management (Zustand)](#6.3).

Sources: [client/app/src/stores/game.ts:1-143](), [client/app/src/stores/uiSlice.ts:1-86](), [client/app/src/types/global.d.ts:283-298]()

---

## Component Architecture

The UI is built using a panel-based architecture, allowing for a flexible and resizable interface.

- **Main View:** Uses `react-resizable-panels` to split the screen between the main game area and side panels [client/app/src/components/views/Game.tsx:105-115]().
- **Panel System:** Components like `PlayerShipPanel` and `TaskEnginesPanel` are modular and read state directly from the store [client/app/src/components/panels/PlayerShipPanel.tsx:156-160]().
- **HUD:** The `TopBar` provides a persistent HUD, while `PlayerShipPanel` shows detailed ship vitals like warp power and fighters [client/app/src/components/panels/PlayerShipPanel.tsx:69-138]().

For details, see [Component Architecture](#6.4).

Sources: [client/app/src/components/views/Game.tsx:1-161](), [client/app/src/components/panels/PlayerShipPanel.tsx:1-140]()

---

## Graphics & Rendering

### Map Rendering System
The map system (managed via `MapSlice`) handles the logic for the hex grid, warp lanes, and course plotting. The rendering is typically performed on a Canvas 2D surface for high-performance updates as the player moves through sectors [client/app/src/types/global.d.ts:245-257]().

For details, see [Map Rendering System](#6.5).

### Starfield 3D Background
The `@gradient-bang/starfield` package provides a Three.js-based background. It integrates with the main app via React Three Fiber and React Spring for smooth animations [client/starfield/package.json:31-33](). It is initialized as a singleton during the game startup sequence [client/app/src/GameContext.tsx:81-98]().

For details, see [Starfield 3D Background](#6.8).

Sources: [client/starfield/package.json:1-41](), [client/app/src/GameContext.tsx:81-98]()

---

## Child Pages

- [Application Structure](#6.1) — Monorepo organization and build setup.
- [GameContext & Event Processing](#6.2) — Server event handling and state updates.
- [State Management (Zustand)](#6.3) — Store architecture and action dispatching.
- [Component Architecture](#6.4) — UI structure and resizable panels.
- [Map Rendering System](#6.5) — Hex grid and canvas rendering.
- [Task Management UI](#6.6) — AI agent task monitoring.
- [Player & Ship UI](#6.7) — HUD and inventory management.
- [Starfield 3D Background](#6.8) — Three.js rendering.
- [UI Styling System](#6.9) — Tailwind and design tokens.

---

