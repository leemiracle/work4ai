<!-- source: DeepWiki mcp.deepwiki.com · repo 869413421/ai-moive-studio · page 6 Infinite Canvas & AI Assistant · fetched 2026-11-12 -->

# Infinite Canvas & AI Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/src/api/v1/canvas.py
- backend/src/api/v1/canvas_assistant.py
- backend/src/services/canvas.py
- backend/tests/integration/test_canvas_api.py
- frontend/src/components/canvas/CanvasWorkbenchLayout.vue
- frontend/src/components/canvas/KonvaCanvasStage.vue
- frontend/src/components/canvas/assistant/CanvasAssistant.vue
- frontend/src/components/canvas/assistant/CanvasAssistantMessageItem.vue
- frontend/src/components/canvas/assistant/CanvasAssistantTimeline.vue
- frontend/src/components/layout/AppSidebar.vue
- frontend/src/components/layout/MainLayout.vue
- frontend/src/composables/useCanvasEditor.js
- frontend/src/services/canvasAssistant.js
- frontend/src/tests/unit/components/canvas/assistant/CanvasAssistant.test.js
- frontend/src/tests/unit/components/canvas/assistant/CanvasAssistantMessageItem.test.js
- frontend/src/tests/unit/composables/useCanvasEditor.test.js
- frontend/src/tests/unit/utils/canvasStageMedia.test.js
- frontend/src/tests/unit/views/canvas/CanvasEditor.test.js
- frontend/src/utils/canvasStageMedia.js
- frontend/src/views/canvas/CanvasEditor.vue
- frontend/src/views/canvas/CanvasList.vue

</details>



The Infinite Canvas is a node-based visual workspace designed for non-linear AI generation workflows. Unlike the linear "Director Engine" or "Movie Studio" pipelines, the Canvas allows users to branch ideas, connect nodes for context-aware generation, and interact with an autonomous AI Agent to orchestrate the creative process.

## System Architecture

The workspace is built on a high-performance visual layer using **Konva.js** for rendering the node graph, integrated with a **FastAPI** backend and **Celery** for asynchronous task execution.

### High-Level Component Relationship
The following diagram illustrates how the frontend editor components interact with the backend services and the AI Assistant.

```mermaid
graph TD
    subgraph "Frontend (Vue 3 + Konva)"
        A["CanvasEditor.vue"] --> B["KonvaCanvasStage.vue"]
        A --> C["Studio Panels (Text/Image/Video)"]
        A --> D["CanvasAssistant.vue"]
        B -- "Node Events" --> E["useCanvasEditor.js"]
        C -- "Trigger Task" --> F["useCanvasGeneration.js"]
    end

    subgraph "Backend (FastAPI + Celery)"
        G["CanvasService (Python)"]
        H["CanvasAssistant (SSE)"]
        I["Celery Workers"]
        J["MinIO / Redis"]
    end

    E <--> G
    F -- "POST /generate-*" --> G
    G -- "Delay Task" --> I
    D <--> H
    H -- "Tools" --> G
    I -- "Updates" --> J
    G -- "Poll/Refresh" --> J
```
**Sources:** [frontend/src/views/canvas/CanvasEditor.vue:1-145](), [frontend/src/composables/useCanvasEditor.js:1-105](), [backend/src/api/v1/canvas.py:45-168]()

---

## 6.1 Canvas Editor & Node Graph
The **Canvas Editor** is the primary interface for managing the infinite workspace. It utilizes the `KonvaCanvasStage` component to render nodes as visual entities (Text, Image, Video) and connections as Bezier curves.

### Key Technical Features:
*   **Hybrid Rendering:** Uses Konva for the graph and lines, but overlays standard HTML/Vue components for rich text rendering and status chips to maintain performance while supporting complex UI [frontend/src/components/canvas/KonvaCanvasStage.vue:42-77]().
*   **State Persistence:** Implements a debounced persistence strategy in `useCanvasEditor` to save node positions and content changes to the `CanvasService` backend [frontend/src/composables/useCanvasEditor.js:168-181]().
*   **Media Rehydration:** Since the backend stores MinIO object keys, the frontend rehydrates these into presigned URLs during document loading via `resolve_canvas_media_fields` [backend/src/api/v1/canvas.py:48-110]().
*   **Z-Index & Selection:** Supports multi-node selection (marquee selection) and z-index management to ensure the active node is always visible [frontend/src/composables/useCanvasEditor.js:77-79]().

For implementation details on the rendering engine and persistence, see **[Canvas Editor & Node Graph](#6.1)**.

**Sources:** [frontend/src/views/canvas/CanvasEditor.vue:4-18](), [frontend/src/components/canvas/KonvaCanvasStage.vue:150-169](), [backend/src/services/canvas.py:119-180]()

---

## 6.2 Canvas Generation Studios
Each node type has a dedicated **Studio Panel** (Text, Image, Video) that slides out when a node is selected. These panels manage the specific AI configuration for that node.

| Node Type | Primary Content | Key Functionality |
| :--- | :--- | :--- |
| **Text** | Rich Text / Prompt | LLM-based expansion and rewriting. |
| **Image** | Image Preview | T2I generation with style reference support. |
| **Video** | Video Player | I2V and T2V generation with multi-frame reference. |

### Generation Workflow
The `useCanvasGeneration` composable handles the lifecycle of an AI task. When a user clicks "Generate", the system:
1.  Resolves "Mentions" (links to other nodes) in the prompt [backend/src/services/canvas.py:70-89]().
2.  Submits a task to the backend via `CanvasService`.
3.  Dispatches a Celery task (e.g., `generate_canvas_image`) [backend/src/api/v1/canvas.py:157-166]().
4.  Polls for status updates until the node transitions from `pending` to `completed` or `failed`.

For details on prompt resolution and generation configuration, see **[Canvas Generation Studios](#6.2)**.

**Sources:** [frontend/src/views/canvas/CanvasEditor.vue:49-129](), [backend/tests/integration/test_canvas_api.py:132-149](), [backend/src/api/v1/canvas.py:113-141]()

---

## 6.3 Canvas AI Assistant Agent
The **Canvas Assistant** is an autonomous agent capable of manipulating the canvas on behalf of the user. It operates via a Server-Sent Events (SSE) stream to provide real-time feedback and tool execution.

### Agent Capabilities
The agent uses an LLM planner to determine which tools to execute based on natural language input:
*   **Inspection Tools:** Searching for nodes by title or content.
*   **Execution Tools:** Creating new nodes, establishing connections, and deleting items.
*   **Workflow Chaining:** Automatically setting up sequences (e.g., "Create a script node, then an image node for the first scene").

### Human-in-the-Loop
The assistant includes an **Interrupt/Confirmation** system. For sensitive actions (like bulk deletion or expensive generation), the agent pauses and presents a `CanvasAssistantConfirmationCard` to the user [frontend/src/components/canvas/assistant/CanvasAssistantTimeline.vue:27-34]().

```mermaid
sequenceDiagram
    participant U as User
    participant A as CanvasAssistant (FE)
    participant S as AssistantService (BE)
    participant T as Tools (CanvasService)

    U->>A: "Create a scene about a desert"
    A->>S: POST /chat (SSE)
    S->>S: LLM Planner decides tool
    S-->>A: event: tool_call (create_item)
    S->>T: execute create_item()
    T-->>S: Success
    S-->>A: event: message ("I've created the node")
    A->>U: Display updated canvas
```

For details on the agent's tool system and SSE protocol, see **[Canvas AI Assistant Agent](#6.3)**.

**Sources:** [frontend/src/components/canvas/assistant/CanvasAssistant.vue:59-82](), [frontend/src/tests/unit/components/canvas/assistant/CanvasAssistant.test.js:33-70](), [frontend/src/components/canvas/assistant/CanvasAssistantTimeline.vue:38-44]()

---

