<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PsyDI · page 2 Assessment Engine (app/psydi.ts) · fetched 2026-12-07 -->

# Assessment Engine (app/psydi.ts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/route.ts](app/api/chat/route.ts)
- [app/psydi.ts](app/psydi.ts)

</details>



The Assessment Engine is the core orchestration layer of the PsyDI system. It manages the lifecycle of a personality assessment session, transitioning through distinct psychological evaluation phases based on turn counts and user input. It acts as a bridge between the Next.js frontend and the specialized Python-based psychological reasoning backend.

## Overview

The engine is primarily implemented within the `PsyDI` class [app/psydi.ts:108-108](). It maintains the state of the conversation, handles localization between Chinese and English [app/psydi.ts:6-58](), and coordinates data flow between the user interface and the backend API.

The assessment follows a structured path:
1.  **Phase 1 (Multimodal Input):** Collection of music preferences and free-form text "posts" about daily life.
2.  **Phase 2 (Projective Testing):** Visual art selection and projective tests (e.g., Blob Tree, Trolley Problem).
3.  **Phase 3 (Dynamic Q&A):** Iterative dialogue to refine the personality profile and generate final results.

### System Orchestration Flow

The following diagram illustrates how the `PsyDI` class orchestrates the transition from natural language user input to structured code entities and backend requests.

**Diagram: Assessment Orchestration Pipeline**
```mermaid
graph TD
    User["User Input (Natural Language)"] -- "POST /api/chat" --> Route["app/api/chat/route.ts"]
    Route -- "getPsyDIAgent()" --> Agent["PsyDI Class (Singleton)"]
    
    subgraph "State Management (app/psydi.ts)"
        Agent -- "check turnCount" --> State{"Phase Selector"}
        State -- "turn < 2" --> P1["Phase 1: Music/Posts"]
        State -- "2 <= turn < 7" --> P2["Phase 2: Projective"]
        State -- "turn >= 7" --> P3["Phase 3: Dynamic Q&A"]
    end

    subgraph "Backend Interaction"
        P1 -- "post_user_posts" --> BE["Backend API"]
        P2 -- "get_question" --> BE
        P3 -- "get_result" --> BE
    end

    BE -- "JSON Response" --> Agent
    Agent -- "StreamingTextResponse" --> User
```
**Sources:** [app/psydi.ts:108-111](), [app/api/chat/route.ts:19-51](), [app/psydi.ts:157-158]()

---

## Core Components

### [PsyDI Class and Turn-Based State Machine](#2.1)
The `PsyDI` class manages the progression of the assessment using a turn-counter logic. It defines thresholds for phase transitions: `postTurnCount` (1), `phase2StartTurnCount` (2), and `phase3StartTurnCount` (7) [app/psydi.ts:109-111](). It handles the generation of localized prompts for different stages, such as the "Trolley Problem" text [app/psydi.ts:37-38]() or the "Blob Tree" instructions [app/psydi.ts:39-40]().

For details, see [PsyDI Class and Turn-Based State Machine](#2.1).

### [Backend API Integration and Data Flow](#2.2)
This layer manages communication with the Python mini-agent. It encapsulates complex data aggregation logic, such as `getPostsPayload`, which gathers music metadata and user posts to provide context to the LLM [app/psydi.ts:251-280](). It maps frontend actions to backend endpoints like `post_user_answer` and `get_question`.

For details, see [Backend API Integration and Data Flow](#2.2).

### [Chat API Route and Streaming](#2.3)
The `POST /api/chat` route is the primary entry point for the frontend [app/api/chat/route.ts:19](). It handles user registration via `agent.registerUser` [app/api/chat/route.ts:25](), manages "reanswer" logic when users go back in the conversation [app/api/chat/route.ts:29-33](), and implements a custom `ReadableStream` to provide a throttled, typewriter-like experience for the AI's responses [app/api/chat/route.ts:129-156]().

For details, see [Chat API Route and Streaming](#2.3).

---

## Data Entity Mapping

This table describes how conceptual assessment stages map to specific code entities and data structures within `app/psydi.ts`.

| Assessment Stage | Code Entity / Variable | Purpose |
| :--- | :--- | :--- |
| **Music Selection** | `texts.userMusicResponse` | Initial prompt to collect musical preference [app/psydi.ts:25](). |
| **Visual Arts** | `mbtiOptionExtensionStyles` | 2D array mapping initial choices to artistic style extensions [app/psydi.ts:60-70](). |
| **Projective Test** | `texts.blobTreeResponse` | Prompt for the Blob Tree projective test [app/psydi.ts:39](). |
| **MBTI Stats** | `MBTIStatistics` | Record storing the numerical weights of personality traits [app/psydi.ts:119](). |
| **Phase Transition** | `phase3StartTurnCount` | Integer constant (7) defining the start of dynamic Q&A [app/psydi.ts:111](). |

**Sources:** [app/psydi.ts:25-119]()

---

## Internal Utilities

The engine includes several helper functions to process data before it reaches the UI or the backend:
*   **`printSortedFormattedObjectStats`**: Formats the top personality tendencies into a readable string for the user [app/psydi.ts:72-88]().
*   **`replaceOptionOutsideParentheses`**: A regex-based utility to ensure multiple-choice options (A, B, C, D) are consistently formatted as `(A)`, `(B)`, etc. [app/psydi.ts:90-102]().
*   **`getPsyDIAgent`**: A singleton pattern provider that ensures only one instance of the `PsyDI` engine is active per session [app/psydi.ts:1016-1021]().

**Sources:** [app/psydi.ts:72-102](), [app/psydi.ts:1016-1021]()

---

