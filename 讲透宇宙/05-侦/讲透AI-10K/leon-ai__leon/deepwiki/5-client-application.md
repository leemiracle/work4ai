<!-- source: DeepWiki mcp.deepwiki.com · repo leon-ai/leon · page 5 Client Application · fetched 2026-11-19 -->

# Client Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/css/style.scss](app/src/css/style.scss)
- [app/src/index.html](app/src/index.html)
- [app/src/js/chatbot.js](app/src/js/chatbot.js)
- [app/src/js/client.js](app/src/js/client.js)
- [app/src/js/constants.js](app/src/js/constants.js)
- [app/src/js/main.js](app/src/js/main.js)
- [app/vite.config.js](app/vite.config.js)
- [bridges/nodejs/src/sdk/toolbox.ts](bridges/nodejs/src/sdk/toolbox.ts)
- [core/skills-endpoints.json](core/skills-endpoints.json)
- [server/src/core/http-server/api/fetch-widget/get.ts](server/src/core/http-server/api/fetch-widget/get.ts)
- [skills/unknown/widget-playground/src/actions/run.ts](skills/unknown/widget-playground/src/actions/run.ts)
- [skills/utilities/timer/config/en.json](skills/utilities/timer/config/en.json)
- [skills/utilities/timer/src/actions/check_timer.ts](skills/utilities/timer/src/actions/check_timer.ts)
- [skills/utilities/timer/src/actions/set_timer.ts](skills/utilities/timer/src/actions/set_timer.ts)
- [skills/utilities/timer/src/lib/memory.ts](skills/utilities/timer/src/lib/memory.ts)
- [skills/utilities/timer/src/widgets/timer-widget.ts](skills/utilities/timer/src/widgets/timer-widget.ts)

</details>



This document provides a technical overview of Leon's web-based client application, which serves as the primary user interface for interacting with Leon AI. The client application provides a chat interface with support for both text and voice interaction, as well as dynamic widget rendering for rich, interactive responses.

For information about the server components that power Leon, see [Core System](#2) and its subpages.

## Architecture Overview

The client application is a single-page web application built with HTML, CSS, and JavaScript. It communicates with the Leon server through WebSockets (Socket.io) for real-time events and HTTP APIs for skill-specific interactions.

### Client Application Components

```mermaid
graph TD
    User((User)) <--> ClientApp[Client Application]
    ClientApp -- "socket.io" --> SocketServer[Socket Server]
    ClientApp -- "HTTP APIs" --> HTTPServer[HTTP API Server]
    
    subgraph "Client App Components"
        ClientClass["Client class\n(app controller)"]
        ChatbotClass["Chatbot class\n(UI renderer)"]
        VoiceEnergyClass["VoiceEnergy class\n(voice visualization)"]
        
        ClientClass --> ChatbotClass
        ClientClass --> VoiceEnergyClass
    end
    
    subgraph "Server Components"
        SocketServer --> Brain["Brain"]
        HTTPServer --> Brain
        Brain --> Skills["Skill Execution"]
    end
```

Sources: [app/src/js/client.js](), [app/src/js/chatbot.js](), [app/src/js/main.js]()

### Key Components

1. **Client Class**: Central controller that:
   - Manages WebSocket communication with the server
   - Orchestrates UI components
   - Handles speech recognition and synthesis
   - Manages application state

2. **Chatbot Class**: Manages the chat interface:
   - Creates and displays message bubbles
   - Handles widget rendering
   - Manages conversation history storage
   - Controls typing indicators

3. **VoiceEnergy Class**: Visualizes voice interaction:
   - Displays the voice energy visualization
   - Indicates the current voice state (listening, processing, talking)

## Communication Flow

The client communicates with the Leon server primarily through Socket.io events. Here's the sequence of interactions for a typical conversation:

```mermaid
sequenceDiagram
    participant User
    participant Client as "Client (client.js)"
    participant Server as "Leon Server"
    
    User->>Client: Enters text or uses voice
    Client->>Server: socket.emit("utterance", {value: text})
    Server->>Client: socket.emit("is-typing", true)
    Note over Client: Shows typing indicator

    alt LLM Streaming Enabled
        loop Token Stream
            Server->>Client: socket.emit("llm-token", {token, generationId})
            Client->>Client: Renders token with animation
        end
    else Standard Response
        Server->>Client: socket.emit("answer", responseText)
    end
    
    opt Widget Response
        Server->>Client: socket.emit("widget", widgetData)
        Client->>Client: Renders interactive widget
    end
    
    opt Suggestions
        Server->>Client: socket.emit("suggest", suggestionArray)
        Client->>Client: Displays clickable suggestions
    end
    
    Server->>Client: socket.emit("is-typing", false)
    Note over Client: Hides typing indicator
```

Sources: [app/src/js/client.js:95-341]()

### Socket Events

The client listens for various socket events from the server:

| Event | Purpose |
|-------|---------|
| `ready` | Server is ready to handle requests |
| `answer` | Text response from Leon |
| `is-typing` | Controls typing indicator |
| `widget` | Interactive widget response |
| `suggest` | Clickable suggestions |
| `llm-token` | Streaming tokens for real-time responses |
| `new-mood` | Updates Leon's current mood |
| `asr-speech` | Real-time speech transcription |
| `asr-end-of-owner-speech` | Signals end of user speech |
| `tts-stream` | Audio data for speech synthesis |

Sources: [app/src/js/client.js:98-294]()

## User Interface Components

The client application's UI is organized into several key areas:

```mermaid
graph TD
    subgraph "Client UI Structure"
        TopContainer["Top Container\n#top-container\n(mood & info)"]
        Feed["Feed\n#feed\n(conversation history)"]
        Suggestions["Suggestions\n#suggestions-container"]
        TypingIndicator["Typing Indicator\n#is-typing"]
        InputContainer["Input Container\n#input-container"]
        VoiceOverlay["Voice Overlay\n#voice-overlay-bg"]
    end
    
    TopContainer --> Feed
    Feed --> Suggestions
    Suggestions --> TypingIndicator
    TypingIndicator --> InputContainer
    VoiceOverlay -. "Appears during\nvoice mode" .-> Feed
```

Sources: [app/src/index.html:12-345](), [app/src/css/style.scss:154-495]()

### Chat Bubbles

Messages are displayed as "bubbles" in the feed container, with different styling for user messages and Leon's responses:

- User messages: Right-aligned with blue background
- Leon messages: Left-aligned with dark background
- Widgets: Rendered within Leon's message bubbles

The `Chatbot.createBubble()` method handles creating these message bubbles and supports both text and widget content.

Sources: [app/src/js/chatbot.js:165-248](), [app/src/css/style.scss:357-404]()

### Local Storage

The client application uses local storage to persist:

1. Chat history (bubbles) - Limited to the most recent 62 messages
2. User input history - Limited to the most recent 32 inputs

This allows conversations to persist between browser sessions.

Sources: [app/src/js/chatbot.js:251-263](), [app/src/js/client.js:375-398]()

## Voice Interaction

The client application supports voice interaction through a dedicated voice mode interface. When activated, a circular visualization appears that indicates the current voice state.

### Voice Mode States

```mermaid
stateDiagram-v2
    [*] --> idle: "Initial state"
    idle --> listening: "asrStartRecording()"
    listening --> processing: "asr-end-of-owner-speech"
    processing --> talking: "tts-stream"
    talking --> listening: "tts-end-of-speech"
    listening --> idle: "disableVoiceMode()"
```

Sources: [app/src/js/client.js:80-93](), [app/src/js/client.js:237-296](), [app/src/js/client.js:417-451]()

### Voice Interface

The voice interface includes:

1. Visual energy level indicator (concentric circles)
2. Status indicator text
3. Live transcription display
4. Tips for better voice experience

When voice mode is activated, the UI transitions to emphasize the voice interaction while still showing the conversation history.

Sources: [app/src/index.html:14-298]()

## Widget System

The client application supports interactive widgets as responses from Leon. Widgets provide rich, interactive experiences beyond text-based communication.

### Widget Rendering Flow

```mermaid
graph TD
    Server["Leon Server"] -- "1. socket.emit('widget')" --> Client["Client.js"]
    Client -- "2. createBubble()" --> Chatbot["Chatbot.js"]
    Chatbot -- "3. Parse widget JSON" --> WidgetDetection["Detect widget data"]
    WidgetDetection -- "4. renderAuroraComponent()" --> ReactRoot["Create React root"]
    ReactRoot -- "5. Render" --> AuroraComponents["Aurora UI components"]
    
    User["User"] -- "6. Interact with widget" --> AuroraComponents
    AuroraComponents -- "7. Event handler" --> SocketEvent["socket.emit()"]
    SocketEvent -- "8. Send to server" --> Server
    
    subgraph "Widget Fetching (for persisted widgets)"
        LoadFeed["loadFeed()"] -- "A. Find widgets to fetch" --> WidgetFetch["Fetch Widget API"]
        WidgetFetch -- "B. GET /api/v1/fetch-widget" --> ServerFetch["Server"]
        ServerFetch -- "C. Return widget data" --> RenderWidget["Render fetched widget"]
    end
```

Sources: [app/src/js/chatbot.js:81-163](), [app/src/js/chatbot.js:192-248](), [server/src/core/http-server/api/fetch-widget/get.ts]()

### Widget Examples

Widgets are defined by skills and rendered using the Aurora UI component library. Examples include:

1. **Timer Widget**: Displays a countdown timer with progress bar
   - Source: [skills/utilities/timer/src/widgets/timer-widget.ts]()

2. **Playground Widget**: Test widget with various UI elements
   - Source: [skills/unknown/widget-playground/src/actions/run.ts:213-223]()

When a user reloads the page, previously displayed widgets are fetched from the server using the `/api/v1/fetch-widget` endpoint, which reloads the widget state.

Sources: [server/src/core/http-server/api/fetch-widget/get.ts:9-126]()

## Skill API Integration

The client can directly interact with Leon's skills through HTTP API endpoints defined in the skills-endpoints.json file. This allows for direct interaction with specific skill functionalities.

```mermaid
graph LR
    Client["Client App"] -- "HTTP POST/GET request" --> SkillEndpoint["Skill Endpoint\n/api/action/{domain}/{skill}/{action}"]
    SkillEndpoint -- "Execute skill action" --> Skill["Skill Implementation"]
    Skill -- "Response with data" --> Client
```

Sources: [core/skills-endpoints.json]()

Examples of skill endpoints:

| Method | Route | Purpose |
|--------|-------|---------|
| POST | `/api/action/games/akinator/choose_thematic` | Choose Akinator game theme |
| GET | `/api/action/utilities/timer/set_timer` | Create a countdown timer |
| GET | `/api/action/productivity/todo_list/view_lists` | View todo lists |

Sources: [core/skills-endpoints.json:1-294]()

## Client Initialization

When the client loads, it follows this initialization sequence:

1. Load environment configuration from server
2. Create Client instance and connect to WebSocket server
3. Initialize Chatbot and VoiceEnergy components
4. Set up event listeners for user input
5. Check for and restore previous conversation history
6. Send initial welcome messages

The server also sends initialization status events to the client during startup, which the client uses to display loading states for various components.

Sources: [app/src/js/main.js:24-173](), [app/src/js/client.js:95-117]()

## Configuration and Deployment

The client application is configured through environment variables and built using Vite.

### Environment Variables

| Variable | Purpose |
|----------|---------|
| LEON_NODE_ENV | Environment (development/production) |
| LEON_HOST | Host address for Leon server |
| LEON_PORT | Port for Leon server |

Sources: [app/vite.config.js:11-14]()

### Build Process

The client application is built using Vite, which:
1. Processes HTML, CSS (SCSS), and JavaScript files
2. Bundles dependencies
3. Generates optimized static assets
4. Outputs to the app/dist directory

The resulting static files can be served by any web server or directly by the Leon HTTP server.

Sources: [app/vite.config.js:15-26]()

---

