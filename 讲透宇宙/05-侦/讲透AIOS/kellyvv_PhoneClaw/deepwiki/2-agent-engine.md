<!-- source: DeepWiki mcp.deepwiki.com · repo kellyvv/PhoneClaw · page 2 Agent Engine · fetched 2026-11-16 -->

# Agent Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [Agent/Engine/ChatMessage.swift](Agent/Engine/ChatMessage.swift)
- [Agent/Engine/SessionStore.swift](Agent/Engine/SessionStore.swift)

</details>



The `AgentEngine` is the central orchestration layer of PhoneClaw. It serves as the bridge between user interaction (via the UI or Live Mode) and the underlying LLM inference backends. Its primary responsibility is to manage the lifecycle of a request: from receiving raw input and classifying intent to executing tools and sanitizing final outputs for the user.

### Orchestration Flow

`AgentEngine` coordinates several subsystems to transform a user message into a meaningful response. It maintains the conversation state, manages memory budgets to prevent OOM (Out-of-Memory) errors on iOS, and handles the iterative loop of tool execution.

#### Request Lifecycle Diagram
This diagram illustrates how `AgentEngine` routes a request through various code entities.

```mermaid
graph TD
    User["User Input"] --> AE["AgentEngine.processInput()"]
    AE --> Router["decideRoute()"]
    
    Router -- "Route.VLM" --> VLM["InferenceService (Multimodal)"]
    Router -- "Route.Planner" --> Planner["Planner.plan()"]
    Router -- "Route.Agent" --> Agent["InferenceService (Tool Use)"]
    Router -- "Route.Light" --> Light["InferenceService (Chat)"]
    
    Planner --> TC["ToolChain.execute()"]
    Agent --> TC
    
    TC --> TR["ToolRegistry.lookup()"]
    TR --> Handlers["Native Tool Handlers (Calendar, etc.)"]
    
    Handlers --> AE
    AE --> OC["OutputCleaner.clean()"]
    OC --> UI["SwiftUI View / Live Mode"]
```
**Sources:** [Agent/AgentEngine.swift:425-450](), [Agent/AgentEngine.swift:510-530]()

---

### Core Components

The engine is decomposed into several specialized subsystems. While `AgentEngine` acts as the coordinator, the logic for specific behaviors is delegated to these components:

#### 1. Routing & Intent Classification
The engine uses a 5-way routing fork to determine the most efficient processing path. It evaluates the user's message against active skill triggers and context to choose between specialized routes like `VLM` (for images), `Planner` (for complex multi-step tasks), or `Light` (for simple conversation).
*   **Key Entity:** `decideRoute` function.
*   **Details:** See [Routing & Intent Classification](#2.1).

#### 2. Planner: Multi-Skill Orchestration
When a request requires multiple tools or complex reasoning, the `Planner` takes over. It decomposes the request into an `ExecutionPlan`, manages dependencies between steps, and synthesizes a final answer once all tools have reported back.
*   **Key Entity:** `Planner` class and `ExecutionPlan` struct.
*   **Details:** See [Planner: Multi-Skill Orchestration](#2.2).

#### 3. Tool Chain & Tool Call Parsing
The `ToolChain` is responsible for the iterative execution of LLM-generated tool calls. It uses the `ToolCallParser` to extract JSON commands from the LLM stream, validates them against the `ToolRegistry`, and executes native Swift handlers.
*   **Key Entity:** `ToolChain`, `ToolCallParser`, and `RegisteredTool`.
*   **Details:** See [Tool Chain & Tool Call Parsing](#2.3).

#### 4. Session & Conversation Management
`AgentEngine` manages the persistence of chat history. Sessions are stored as `ChatSessionRecord` objects in a dedicated directory, with an index maintained for fast loading in the UI. It also handles automatic title generation and message summarization.
*   **Key Entity:** `ChatSessionRecord` and `SessionStore.swift` extensions.
*   **Details:** See [Session & Conversation Management](#2.4).

#### 5. Output Cleaning & Safety
Before a response is displayed to the user, it passes through a cleaning pipeline. This removes internal "thinking" blocks, raw tool-call JSON, and formatting artifacts, ensuring a clean natural language experience.
*   **Key Entity:** `OutputCleaner` and `OutputSanitizer`.
*   **Details:** See [Output Cleaning & Safety](#2.5).

---

### Memory & Budget Management

Because PhoneClaw runs on-device, `AgentEngine` strictly monitors memory usage via `ConversationMemoryPolicy`. It calculates a `BudgetDecision` before each inference call to ensure the combined prompt, history, and reserved output tokens do not exceed the hardware's headroom.

| Feature | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Budget Planning** | `ContextBudgetPlanner` | Estimates token usage before calling LLM [Agent/AgentEngine.swift:110-118]() |
| **History Trimming** | `ConversationMemoryPolicy` | Slices message history to fit KV cache limits [Agent/AgentEngine.swift:166-175]() |
| **Hotfix Flags** | `HotfixFeatureFlags` | Toggles experimental features like image re-grounding [Agent/AgentEngine.swift:65-89]() |

---

### Data Structures and Code Entities
This diagram bridges the natural language concepts to the specific Swift types used in the `AgentEngine`.

```mermaid
classDiagram
    class AgentEngine {
        +messages: [ChatMessage]
        +currentSessionID: UUID
        +processInput(content: String)
        +decideRoute() Route
    }
    class ChatMessage {
        +role: Role
        +content: String
        +images: [ChatImageAttachment]
        +skillName: String?
    }
    class ModelConfig {
        +maxTokens: Int
        +temperature: Double
        +preferredBackend: String
    }
    class ChatSessionRecord {
        +id: UUID
        +messages: [ChatMessage]
        +updatedAt: Date
    }

    AgentEngine "1" *-- "many" ChatMessage : manages
    AgentEngine "1" *-- "1" ModelConfig : configured by
    AgentEngine ..> ChatSessionRecord : persists to disk
```
**Sources:** [Agent/AgentEngine.swift:20-43](), [Agent/Engine/ChatMessage.swift:3-44](), [Agent/Engine/SessionStore.swift:5-11]()

**Sources:**
- `Agent/AgentEngine.swift`: Orchestration, Budgeting, and Configuration.
- `Agent/Engine/ChatMessage.swift`: Message and Role definitions.
- `Agent/Engine/SessionStore.swift`: Persistence and Session Indexing.

---

