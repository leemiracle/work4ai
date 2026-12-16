<!-- source: DeepWiki mcp.deepwiki.com · repo iLearn-Lab/NovelClaw · page 5 Idea Copilot · fetched 2026-11-12 -->

# Idea Copilot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js
- apps/novelclaw/local_web_portal/app/templates/idea_copilot.html

</details>



The **Idea Copilot** is a specialized subsystem designed to bridge the gap between a user's initial, often vague story premise and a structured, actionable writing brief. It facilitates an iterative, multi-turn dialogue where the AI acts as a creative consultant—analyzing the idea, identifying gaps (e.g., character motivation, world-building logic), and proposing a refined version of the story.

This process ensures that the **Workflow Engine** receives a high-quality "Strategic Planning" packet, significantly improving the coherence and depth of the generated manuscript.

## Conceptual Overview

The Idea Copilot operates as a stateful conversation machine. Unlike a standard chatbot, it is goal-oriented: its objective is to reach a "ready" state where the user is satisfied with the refined brief.

### Key Components
*   **IdeaCopilotAgent**: The brain of the subsystem. It generates structured responses containing an analysis, a set of targeted questions, and a "Current Refined Idea".
*   **IdeaCopilotSession**: A database entity that persists the state of the conversation, including the original premise, the evolving refined idea, and the message history.
*   **Transition Logic**: Mechanisms to detect user intent (e.g., "I'm ready to start") and automatically hand off the refined brief to a `GenerationJob`.

### Natural Language to Code Entity Mapping

The following diagram illustrates how user interactions in the UI map to specific backend classes and routes.

**Diagram: Interaction Flow and Code Entities**
```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant R as FastAPI Routes (main.py)
    participant A as IdeaCopilotAgent
    participant DB as SQLAlchemy (IdeaCopilotSession)
    participant W as Worker (job_runner.py)

    U->>R: POST /idea-copilot/start [apps/novelclaw/local_web_portal/app/main.py:534-585]()
    R->>DB: Create Session
    R->>A: first_turn(premise) [apps/novelclaw/agents/idea_copilot.py:65-72]()
    A-->>R: Analysis + Questions + Refined Idea
    R->>DB: Save Turn
    R-->>U: Redirect to /idea-copilot/{id}

    U->>R: POST /idea-copilot/{id}/reply [apps/novelclaw/local_web_portal/app/main.py:633-668]()
    R->>A: next_turn(user_reply) [apps/novelclaw/agents/idea_copilot.py:74-81]()
    A-->>R: New Turn Data
    R->>DB: Update Session

    U->>R: POST /idea-copilot/{id}/confirm [apps/novelclaw/local_web_portal/app/main.py:683-714]()
    R->>W: Create GenerationJob [apps/novelclaw/local_web_portal/app/main.py:702-710]()
    W-->>U: Redirect to Workspace
```
**Sources:** [apps/novelclaw/local_web_portal/app/main.py:534-714](), [apps/novelclaw/agents/idea_copilot.py:65-81]()

---

## 5.1 Idea Copilot Backend and State Machine

The backend logic is centered around the `IdeaCopilotAgent` and the management of `IdeaCopilotSession` states. The system uses a specific JSON-based state serialization to maintain context between HTTP requests.

*   **Intent Detection**: The system uses both heuristic checks (e.g., `_heuristic_generation_intent`) and LLM-based analysis (`_model_generation_intent`) to determine if a user's reply signifies they are ready to begin the full writing process.
*   **State Management**: The `IdeaCopilotSession` model stores the `state_json`, which is managed via `dump_state` and `load_state` methods to ensure the LLM history and internal variables are preserved.
*   **Job Transition**: Once confirmed, the `refined_idea` is extracted and used as the `mission_focus` for a new `GenerationJob`.

For technical details on the state machine and routes, see **[Idea Copilot Backend and State Machine](#5.1)**.

**Sources:** [apps/novelclaw/local_web_portal/app/main.py:534-714](), [apps/novelclaw/agents/idea_copilot.py:20-100]()

---

## 5.2 Idea Copilot Frontend

The frontend provides a dual-panel interface designed for creative collaboration. It uses a polling architecture to provide real-time feedback without full page reloads.

*   **Dual-Panel Layout**: The `idea_copilot.html` template splits the view into a **Timeline Panel** (showing the current refined draft and status) and a **Chat Panel** (the conversation stream).
*   **Real-time Interaction**: `idea_copilot_live.js` implements a 900ms polling engine that checks the session status and fetches new messages.
*   **Typewriter Animation**: To improve UX, assistant responses are rendered using a typewriter effect, progressively showing the analysis, questions, and the updated brief.
*   **State Binding**: UI elements use `data-attribute` binding (e.g., `data-refined-idea`, `data-round-count`) to update automatically when the backend state changes.

For details on the template structure and JavaScript polling logic, see **[Idea Copilot Frontend](#5.2)**.

**Sources:** [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:13-114](), [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:1-127]()

---

## Data Structure: The Copilot Turn

The communication between the frontend and backend relies on a structured "Turn" object. This ensures the UI can separate the AI's critique from the actual story content.

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `analysis` | The AI's thoughts on the current state of the idea. | `[apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:17-17]()` |
| `questions` | A list of specific questions for the user to answer. | `[apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:19-19]()` |
| `refined_idea` | The updated version of the story brief. | `[apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:18-18]()` |
| `ready_hint` | A suggestion or prompt indicating readiness to start. | `[apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:123-123]()` |

**Diagram: Data Flow and State Persistence**
```mermaid
graph LR
    subgraph "Frontend (Browser)"
        UI["idea_copilot.html"]
        JS["idea_copilot_live.js"]
    end

    subgraph "Backend (FastAPI)"
        R["/idea-copilot/reply"]
        Agent["IdeaCopilotAgent"]
    end

    subgraph "Database (SQLite)"
        S["IdeaCopilotSession Table"]
    end

    UI -- "User Input" --> JS
    JS -- "POST Request" --> R
    R -- "load_state()" --> Agent
    Agent -- "Process" --> Agent
    Agent -- "dump_state()" --> R
    R -- "Update state_json" --> S
    S -- "Poll Response" --> JS
    JS -- "DOM Update" --> UI
```
**Sources:** [apps/novelclaw/local_web_portal/app/static/idea_copilot_live.js:115-125](), [apps/novelclaw/local_web_portal/app/templates/idea_copilot.html:60-76]()

---

