<!-- source: DeepWiki mcp.deepwiki.com · repo a16z-infra/ai-town · page 5 Frontend System · fetched 2026-11-19 -->

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/convex-bg.webp](assets/convex-bg.webp)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/App.tsx](src/App.tsx)
- [src/components/ConvexClientProvider.tsx](src/components/ConvexClientProvider.tsx)
- [src/components/FreezeButton.tsx](src/components/FreezeButton.tsx)
- [src/components/PoweredByConvex.tsx](src/components/PoweredByConvex.tsx)
- [src/components/buttons/Button.tsx](src/components/buttons/Button.tsx)
- [src/components/buttons/MusicButton.tsx](src/components/buttons/MusicButton.tsx)
- [src/index.css](src/index.css)

</details>



The Frontend System of AI Town provides the user interface and interactive elements for the virtual town simulation. Built using React, Tailwind CSS, and PixiJS, it renders the game world, handles user interactions, displays UI elements, and communicates with the Convex backend.

For details on game rendering specifically, see [Game Rendering](#5.1), and for information about UI components, see [User Interface Components](#5.2).

## Architecture Overview

The frontend follows a component-based architecture with React as the foundation. The main application (`App.tsx`) contains the game component and UI elements, while the Convex client provider establishes connection with the backend.

```mermaid
graph TD
    A["ConvexClientProvider"] --> B["App Component"]
    B --> C["Game Component"]
    B --> D["UI Components"]
    B --> E["Modals & Notifications"]
    C <--> F["Convex Backend"]
    D <--> F
    
    subgraph "Frontend Components"
        C
        D --> D1["Buttons (Freeze, Music, Interact)"]
        D --> D2["Help Modal"]
        D --> D3["Conversations UI"]
        E --> E1["ToastContainer"]
    end
```

Sources: [src/App.tsx:1-114](), [src/components/ConvexClientProvider.tsx:1-30]()

## Core Components

### App Component

The main `App` component serves as the entry point for the frontend application. It:
- Contains the overall layout of the game
- Includes the main Game component
- Provides interactive UI elements like modals and buttons
- Sets up notification handling with ToastContainer

```mermaid
flowchart TD
    A["App Component"] --> B["Game Component"]
    A --> C["ReactModal (Help)"]
    A --> D["Footer with Buttons"]
    D --> D1["FreezeButton"]
    D --> D2["MusicButton"]
    D --> D3["InteractButton"]
    D --> D4["Help Button"]
    A --> E["ToastContainer"]
```

Sources: [src/App.tsx:1-114]()

### ConvexClientProvider

This component establishes the connection to the Convex backend service:

```mermaid
flowchart TD
    A["ConvexClientProvider"] --> B["ConvexReactClient"]
    B -- "initialization" --> C["convexUrl() function"]
    A --> D["ConvexProvider"]
    D --> E["Children Components"]
```

The ConvexClientProvider determines the Convex deployment URL and initializes a client that provides backend connectivity to all child components.

Sources: [src/components/ConvexClientProvider.tsx:1-30]()

## UI Component System

AI Town implements a consistent UI system with reusable components that maintain a pixel-art aesthetic.

### Button Component

The `Button` component serves as the base for all interactive buttons in the UI:

```mermaid
flowchart TD
    A["Button Component"] --> B["Props"]
    B --> B1["className"]
    B --> B2["href"]
    B --> B3["imgUrl"]
    B --> B4["onClick"]
    B --> B5["title"]
    B --> B6["children"]
    A --> C["Rendered Button"]
    C --> C1["Image"]
    C --> C2["Text Content"]
```

Sources: [src/components/buttons/Button.tsx:1-32]()

### Specialized Buttons

The application includes specialized buttons that extend the base Button functionality:

1. **FreezeButton**: Controls the simulation state (freeze/unfreeze)
2. **MusicButton**: Toggles background music using @pixi/sound
3. **InteractButton**: Enables player interaction with the game world

Example usage in FreezeButton:

```typescript
const stopAllowed = useQuery(api.testing.stopAllowed) ?? false;
const defaultWorld = useQuery(api.world.defaultWorldStatus);
const unfreeze = useMutation(api.testing.resume);
const freeze = useMutation(api.testing.stop);
```

Sources: [src/components/FreezeButton.tsx:1-36](), [src/components/buttons/MusicButton.tsx:1-53]()

## Styling System

AI Town uses a combination of Tailwind CSS utilities and custom styling to achieve its distinctive pixel-art aesthetic:

```mermaid
flowchart TD
    A["Styling System"] --> B["Tailwind CSS"]
    A --> C["Custom CSS (index.css)"]
    A --> D["Custom Fonts"]
    
    C --> C1["Game Elements"]
    C1 --> C1a[".game-background"]
    C1 --> C1b[".game-title"]
    C1 --> C1c[".game-frame"]
    
    C --> C2["UI Elements"]
    C2 --> C2a[".button"]
    C2 --> C2b[".bubble"]
    C2 --> C2c[".box"]
    C2 --> C2d[".chats"]
    
    D --> D1["Upheaval Pro (Display)"]
    D --> D2["VCR OSD Mono (Body)"]
```

The CSS includes custom border image techniques to create the pixel-art UI elements with proper border styling.

Sources: [src/index.css:1-186]()

## Convex Integration

The frontend integrates with the Convex backend through React hooks provided by the Convex React library:

```mermaid
flowchart LR
    A["Frontend Components"] --> B["Convex Hooks"]
    B --> B1["useQuery"]
    B --> B2["useMutation"]
    
    B1 --> C["Convex Backend"]
    B2 --> C
    
    subgraph "Example Usages"
        D1["FreezeButton: api.testing.stopAllowed"]
        D2["MusicButton: api.music.getBackgroundMusic"]
    end
    
    B1 --> D1
    B1 --> D2
```

This integration enables real-time data synchronization and state management across the application.

Sources: [src/components/FreezeButton.tsx:1-36](), [src/components/buttons/MusicButton.tsx:1-53](), [src/components/ConvexClientProvider.tsx:1-30]()

## Game Component

The Game component is the core of the frontend that:
- Creates and manages the PixiJS application
- Renders the game world, characters and environment
- Handles user input and interaction
- Communicates with the Convex backend for game state

For more details on the game rendering system, see [Game Rendering](#5.1).

## Asset Management

The frontend manages various assets to create the game's visual and auditory experience:

1. **Fonts**: Custom pixel fonts loaded via CSS
   - "Upheaval Pro" for headings and display text
   - "VCR OSD Mono" for body text

2. **Images**: 
   - UI elements (buttons, frames, bubbles)
   - Game assets (characters, backgrounds)
   - Icons for buttons and UI elements

3. **Audio**:
   - Background music managed by the MusicButton component
   - Sound effects using @pixi/sound library

All these assets combine to create AI Town's distinctive pixel art aesthetic and atmosphere.

Sources: [src/index.css:1-186](), [src/components/buttons/MusicButton.tsx:1-53]()

## Frontend-Backend Communication

The frontend communicates with the Convex backend in two primary ways:

1. **Data Queries** (using `useQuery`):
   - Fetch game state, world status, music URLs
   - Retrieve character information and positions
   - Get conversation history and messages

2. **Mutations** (using `useMutation`):
   - Update game state (freeze/unfreeze)
   - Send player actions and movements
   - Manage player interactions with agents

This two-way communication enables the real-time, interactive nature of the AI Town simulation.

For more details on how the frontend and backend integrate, see [Frontend-Backend Integration](#5.3).

Sources: [src/components/FreezeButton.tsx:1-36](), [src/components/ConvexClientProvider.tsx:1-30]()

---

