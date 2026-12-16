# Page: PsyDI Overview

# PsyDI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/banner.png](assets/banner.png)
- [assets/benchmark.png](assets/benchmark.png)
- [assets/psydi_pipeline.png](assets/psydi_pipeline.png)

</details>



PsyDI is a multi-modal and interactive chatbot designed for psychological assessment [README.md:8-10](). Its primary objective is to explore a user's cognitive style through interactive analysis of multimodal inputs—such as music, social media posts, and visual projective tests—to determine their Myers-Briggs Type Indicator (MBTI) [README.md:10-10]().

The system moves beyond static questionnaires by employing an iterative refinement loop. It utilizes a specialized **Score Model** to evaluate user inputs and dynamically generates questions to resolve ambiguities in the user's personality profile [README.zh.md:113-115]().

## System Components

The PsyDI ecosystem consists of three main technical pillars that work in tandem to deliver the assessment experience:

1.  **Frontend (Next.js):** A React-based web interface that handles user interactions, music searching via NeteaseCloud, and real-time chat streaming.
2.  **Assessment Engine (TypeScript):** Located in `app/psydi.ts`, this orchestrates the state machine, managing the transition between assessment phases and communicating with the backend [app/psydi.ts:32-34]().
3.  **Backend Mini-Agent (Python):** A standalone agent that integrates the LLM (e.g., DeepSeek) and the Reward Model (Score Model) to perform the heavy lifting of personality evaluation and question generation [backend/psydi_mini_agent.py:12-14]().

### High-Level Interaction Flow

The following diagram illustrates the relationship between the user, the frontend orchestration, and the backend intelligence.

**Diagram: System Entity Interaction**
```mermaid
graph TD
    User["User"] -- "Multimodal Input (Music/Text)" --> Frontend["Next.js Frontend"]
    Frontend -- "API Requests" --> PsyDI_Engine["PsyDI Engine (app/psydi.ts)"]
    PsyDI_Engine -- "get_question / get_result" --> Backend_Agent["PsyDIMiniAgent (Python)"]
    
    subgraph "Backend Intelligence"
        Backend_Agent -- "Evaluate MBTI" --> RewardModel["RewardModel (PsyDI-RM)"]
        Backend_Agent -- "Generate Response" --> LLM["LLM API (DeepSeek/OpenAI)"]
    end

    RewardModel -- "Score Table" --> Backend_Agent
    LLM -- "Chat Content" --> Backend_Agent
    Backend_Agent -- "JSON Response" --> PsyDI_Engine
```
Sources: [README.zh.md:86-91](), [app/psydi.ts:32-60](), [backend/psydi_mini_agent.py:12-30]()

## From Natural Language to Code Entities

PsyDI bridges the gap between natural language interaction and structured psychological data. User inputs (Natural Language Space) are processed into a `Score Table` (Code Entity Space) which tracks the probability of each MBTI type [README.zh.md:117-118]().

**Diagram: Data Transformation Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["User Posts / Music Tags"]
        Chat["Dialogue Turns"]
    end

    subgraph "Code Entity Space"
        RM["RewardModel.update_table()"]
        Table["MBTI Score Table (0-100)"]
        State["PsyDI.phase (1, 2, 3)"]
    end

    Input -- "post_user_posts" --> RM
    RM -- "Calculates Probability" --> Table
    Chat -- "post_user_answer" --> RM
    Table -- "Determines Next Turn" --> State
```
Sources: [README.zh.md:123-125](), [backend/psydi_mini_agent.py:102-115](), [app/psydi.ts:130-150]()

## Key Features

*   **Multimodal Input:** Users provide initial context through music (via `NeteaseCloud` integration) and text tags [README.zh.md:62-64]().
*   **Iterative Refinement:** The system identifies the two most likely MBTI types and generates questions specifically designed to distinguish between them [README.zh.md:123-125]().
*   **Comprehensive Reporting:** Final results include a detailed personality analysis and a customized generated figure [README.md:10-10]().
*   **Extensible Backend:** The Python mini-agent supports any OpenAI-compatible LLM and can be run in `DEBUG` mode with a `FakeRewardModel` [backend/psydi_mini_agent.py:220-225]().

## Child Pages

For more detailed technical information, please refer to the following sub-pages:

*   **[System Architecture and Pipeline](#1.1):** Detailed breakdown of the three assessment phases and the MBTI refinement loop.
*   **[Getting Started and Configuration](#1.2):** Instructions for setting up environment variables (`API_KEY`, `REWARD_MODEL_PATH`) and running the project locally.

Sources: [README.md:1-40](), [README.zh.md:1-130](), [backend/psydi_mini_agent.py:1-40]()

---

# Page: System Architecture and Pipeline

# System Architecture and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [app/psydi.ts](app/psydi.ts)
- [assets/banner.png](assets/banner.png)
- [assets/choose_part.png](assets/choose_part.png)
- [assets/final_part.png](assets/final_part.png)
- [assets/init_part.png](assets/init_part.png)
- [assets/psydi_pipeline.png](assets/psydi_pipeline.png)

</details>



PsyDI is a multi-modal interactive psychological assessment system designed to identify a user's Myers-Briggs Type Indicator (MBTI) by analyzing cognitive patterns through iterative dialogue and multi-modal data processing. The system bridges the gap between unstructured user inputs (text, music, images) and structured psychological evaluation using a specialized Score Model and a reinforcement learning-inspired refinement loop.

## End-to-End Pipeline Overview

The PsyDI pipeline operates as a state machine that transitions through three distinct phases of data collection and evaluation. The orchestration is handled primarily by the `PsyDI` class in `app/psydi.ts`, which manages the session state, turn counts, and transitions between the frontend UI and the backend evaluation engine.

### High-Level Data Flow

1.  **Input Collection:** Users provide initial multi-modal data (music preferences, social media-style posts).
2.  **Initial Evaluation:** The system utilizes a Reward Model (Score Model) to generate an initial MBTI probability distribution based on the converted text of these inputs.
3.  **Iterative Refinement:** A loop of dynamic questioning and response analysis narrows down the most likely MBTI types.
4.  **Final Generation:** A comprehensive report is generated, including a personality analysis, a visual portrait, and a bar-race visualization of the MBTI tendencies.

### Pipeline Architecture Diagram
The following diagram illustrates the flow from input to final result, mapping system stages to code-level logic.

**PsyDI System Pipeline**
```mermaid
graph TD
    subgraph "Phase 1: Multi-modal Initialization"
        A["User Input (Music/Posts)"] --> B["NeteaseCloud.searchMusic()"]
        B --> C["post_user_posts API"]
    end

    subgraph "Phase 2: Projective Testing"
        C --> D["Visual Art Selection (1-9)"]
        D --> E["Extended Art Choice (1-6)"]
        E --> F["Trolley Problem / Blob Tree"]
    end

    subgraph "Phase 3: Dynamic MBTI Refinement"
        F --> G["get_question API"]
        G --> H["User Answer"]
        H --> I["post_user_answer API"]
        I --> J{"Turn Count >= 12?"}
        J -- "No" --> G
        J -- "Yes" --> K["get_result API"]
    end

    subgraph "Final Generation"
        K --> L["FinalResult Component"]
        L --> M["ECharts Bar Race"]
        L --> N["Generated User Portrait"]
    end

    style J fill:none,stroke-dasharray: 5 5
```
Sources: [app/psydi.ts:108-112](), [app/psydi.ts:205-225](), [app/psydi.ts:430-450](), [README.zh.md:121-135]()

---

## The Three Assessment Phases

The system logic is divided into three phases, defined by the `turnCount` thresholds in the `PsyDI` class.

### Phase 1: Multimodal Collection (Turns 1-2)
In this phase, the system gathers "raw" cognitive data.
*   **Music Selection:** Handled via `texts.userMusicResponse`. The system uses the `NeteaseCloud` class to search for music metadata, which provides the model with stylistic and emotional context [app/psydi.ts:25-26](), [app/psydi.ts:123]().
*   **User Posts:** Users submit short text snippets or "thoughts" via `post_user_posts`. These are the primary data points for the initial Reward Model score [app/psydi.ts:26-32](), [README.zh.md:123-125]().

### Phase 2: Projective & Visual Testing (Turns 2-6)
The system transitions to visual and philosophical probes once the initial posts are collected (`phase2StartTurnCount = 2`) [app/psydi.ts:110]().
*   **Visual Art:** Users select from 9 initial styles, followed by 6 extended styles [app/psydi.ts:33-36](). The choices are mapped to internal style categories like 'Expressionism' or 'Cubism' [app/psydi.ts:60-70]().
*   **Projective Tests:** Includes the "Trolley Problem" and "Blob Tree" test to gauge ethical and social positioning [app/psydi.ts:37-40]().

### Phase 3: Dynamic Refinement (Turns 7-15)
The refinement loop begins at `phase3StartTurnCount = 7` [app/psydi.ts:111]().
*   **Dynamic Selection:** The backend identifies the two MBTI types with the highest probabilities and selects questions that best differentiate between them [README.zh.md:123-125]().
*   **Dialogue Interaction:** The system engages in 12-15 turns of dialogue [README.zh.md:74-75](). Each answer is processed by the `post_user_answer` endpoint to update the `MBTIStatistics` [app/psydi.ts:119]().

Sources: [app/psydi.ts:108-125](), [app/psydi.ts:60-70](), [README.zh.md:70-84](), [README.zh.md:119-135]()

---

## Reward Model and MBTI Scoring

The "Score Model" (or Reward Model) is the technical core of the evaluation. It translates text into a probability distribution across 16 MBTI types.

### Code-to-Entity Mapping: Evaluation Logic
This diagram bridges the conceptual "MBTI Score" to the specific code entities in the Python backend and TypeScript frontend.

**Evaluation Data Flow**
```mermaid
graph LR
    subgraph "Backend (Python)"
        RM["RewardModel Class"] -- "init_table()" --> TBL["Score Table (16x1)"]
        RM -- "update_table()" --> TBL
        LM["LLMAPI"] -- "JSON Response" --> RM
    end

    subgraph "Frontend (TypeScript)"
        P["PsyDI Class"] -- "MBTIStatistics" --> EC["EChartsComponent"]
        API["/api/chat"] -- "TABLE Header" --> P
    end

    TBL -- "Serialized" --> API
    EC -- "Bar Race" --> UI["User Result Page"]
```
Sources: [backend/psydi_mini_agent.py (implied)](), [app/psydi.ts:119](), [app/psydi.ts:72-88]()

### Key Scoring Functions
*   **`init_table`**: Sets the baseline MBTI probabilities based on Phase 1 and 2 inputs.
*   **`update_table`**: Adjusts the probabilities after each Phase 3 interaction turn.
*   **`printSortedFormattedObjectStats`**: A utility in `app/psydi.ts` that sorts the `MBTIStatistics` to identify the "top" tendencies for the final report [app/psydi.ts:72-88]().

---

## Final Result Generation

Once the `turnCount` reaches the threshold (usually 12-15), the system calls `get_result`.

| Component | Function / Class | Description |
| :--- | :--- | :--- |
| **Personality Report** | `get_result` API | Generates a detailed markdown analysis of the user's cognitive style. |
| **MBTI Distribution** | `MBTIStatistics` | Passed to `EChartsComponent` for a bar-race animation of type tendencies. |
| **Visual Portrait** | `mbtiHeadUrls` | Selects a character image (e.g., ISTJ, ENFP) from the OSS gallery to represent the user [app/psydi.ts:124-140](). |
| **Social Sharing** | `FinalResult` | Combines the analysis, portrait, and a QR code for user export [README.zh.md:80-83](). |

Sources: [app/psydi.ts:124-140](), [README.zh.md:80-84](), [README.md:10-13]()

---

# Page: Getting Started and Configuration

# Getting Started and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [assets/viktor.png](assets/viktor.png)
- [backend/psydi_mini_agent.py](backend/psydi_mini_agent.py)
- [backend/requirements.txt](backend/requirements.txt)
- [next.config.js](next.config.js)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page provides technical instructions for setting up the PsyDI ecosystem, including the Next.js frontend, the Python-based mini-agent, and external service integrations. PsyDI is designed to run as a distributed system where the frontend orchestrates the assessment logic while delegating heavy computation (Reward Model and LLM inference) to specialized backends.

## System Prerequisites

The project is divided into a TypeScript/Next.js environment for the web interface and a Python environment for the AI backend.

- **Frontend**: Node.js 18+ and `pnpm` 8.6.3 [package.json:79-79]().
- **Backend**: Python 3.9+ with `torch` and `transformers` [backend/requirements.txt:5-6]().

## Environment Configuration

The system relies on a `.env` file for both runtime behavior and third-party API access. A template is provided in `.env.example`.

### Core Application Settings
| Variable | Description | Default/Example |
|:---|:---|:---|
| `DEBUG` | Enables `FakeRewardModel` in backend and verbose logging. | `"false"` |
| `NEXT_PUBLIC_PSYDI_LANG` | Sets the default interface language. | `"zh"` |
| `PSYDI_API_URL` | Endpoint for the Python backend mini-agent. | - |
| `PSYDI_API_KEY` | Authentication key for backend requests. | - |

### External Integrations
| Variable | Description |
|:---|:---|
| `NETEASE_SERVICE_URL` | URL for the NeteaseCloud Music API service. | [lib/neteasecloud.ts:16-16]() |
| `KV_REST_API_URL` | Vercel KV URL for session and music metadata caching. | [.env.example:8-8]() |
| `NEXTAUTH_URL` | Canonical URL for NextAuth authentication. | [.env.example:10-10]() |

### Asset URLs
The assessment utilizes specific remote assets for visual tests (Phase 2):
- `BLOB_TREE_IMAGE_URL`: The "Blob Tree" projective test image [.env.example:3-3]().
- `MBTI_OPTION_IMAGE_URL`: MBTI type label graphics [.env.example:4-4]().
- `QRCODE_IMAGE_URL`: Sharing QR code for results [.env.example:5-5]().

**Sources:** [.env.example:1-17](), [next.config.js:3-7](), [lib/neteasecloud.ts:14-18]().

---

## Frontend Setup (Next.js)

The frontend handles the "Turn-Based State Machine" and coordinates with the backend via the `PsyDI` class.

### Installation
1. Install dependencies:
   ```bash
   pnpm install
   ```
2. Start the development server:
   ```bash
   pnpm dev
   ```

### Build and Deployment
- **Local Production Build**: `pnpm build && pnpm start` [package.json:11-11]().
- **Vercel Deployment**: The project is optimized for Vercel. Ensure `KV_URL` and `KV_REST_API_TOKEN` are configured in the Vercel dashboard to enable persistent session storage.
- **I18n**: Localization is configured in `next.config.js` with `zh` as the default locale [next.config.js:3-7]().

### Data Flow: Frontend to Backend
The following diagram illustrates how the frontend `app/psydi.ts` communicates with the Python backend during an assessment turn.

**Frontend-Backend Interaction Diagram**
```mermaid
sequenceDiagram
    participant P as "PsyDI Engine (app/psydi.ts)"
    participant R as "Route Handler (api/chat/route.ts)"
    participant B as "Backend (psydi_mini_agent.py)"

    P->>R: "fetch(/api/chat) with user_answer"
    R->>B: "POST /post_user_answer"
    B->>B: "update_table(answer)"
    B-->>R: "Table Updated"
    R->>B: "GET /get_question"
    B->>B: "LLMAPI.call(history)"
    B-->>R: "New Question JSON"
    R-->>P: "ReadableStream (Question + Table)"
```
**Sources:** [package.json:5-15](), [next.config.js:2-23](), [backend/psydi_mini_agent.py:34-43]().

---

## Backend Setup (Python Mini-Agent)

The `PsyDIMiniAgent` serves as the core intelligence layer, managing the MBTI score table and generating questions.

### Dependencies
Install the required Python packages:
```bash
pip install -r backend/requirements.txt
```

### Key Components
- **`PsyDIMiniAgent`**: The orchestrator class. It maintains `self.table` (MBTI scores) and `self.history` (dialogue context) [backend/psydi_mini_agent.py:10-31]().
- **`RewardModel`**: Used to initialize and update the MBTI score table based on user input [backend/psydi_mini_agent.py:19-19]().
- **`LLMAPI`**: A wrapper for OpenAI-compatible clients to generate psychological probing questions [backend/psydi_mini_agent.py:13-13]().

### Running Locally
You can run a CLI version of the agent for testing:
```bash
python backend/psydi_mini_agent.py
```
This script initializes a session with sample posts and runs a 5-turn loop [backend/psydi_mini_agent.py:100-109]().

### Configuration Logic
The agent behavior changes based on the `DEBUG` environment variable:
- If `DEBUG="true"`, it uses `FakeRewardModel` to avoid loading heavy local weights [backend/psydi_mini_agent.py:15-17]().
- If `DEBUG="false"`, it initializes the full `RewardModel` (requires GPU/Torch) [backend/psydi_mini_agent.py:18-19]().

**Backend Entity Mapping**
```mermaid
graph TD
    subgraph "Python Code Space"
        A["PsyDIMiniAgent (psydi_mini_agent.py)"]
        RM["RewardModel (reward_model_inference.py)"]
        LLM["LLMAPI (llm.py)"]
        TBL["self.table (Dict[str, float])"]
    end

    subgraph "Logical Functions"
        F1["init_table()"]
        F2["update_table()"]
        F3["get_question()"]
    end

    A --> RM
    A --> LLM
    RM --> F1
    RM --> F2
    LLM --> F3
    F1 --> TBL
    F2 --> TBL
```
**Sources:** [backend/psydi_mini_agent.py:10-68](), [backend/requirements.txt:1-10]().

---

## External Integrations Setup

### Netease Music API
The assessment starts with music selection. This requires a working NeteaseCloud Music API instance.
- Set `NETEASE_SERVICE_URL` to your API endpoint [lib/neteasecloud.ts:16-16]().
- Optional: Set `NETEASE_PHONE` and `NETEASE_PASSWORD` if your instance requires authentication [lib/neteasecloud.ts:14-15]().

### Translation Service
The application uses Baidu Translate for multi-language support (e.g., translating user posts or LLM responses).
- Integration logic is found in `app/baidu_translate.js`.
- Configuration relies on MD5 hashing for request signing (see `app/md5.js`).

**Sources:** [lib/neteasecloud.ts:1-20](), [.env.example:14-16]().

---

# Page: Assessment Engine (app/psydi.ts)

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

# Page: PsyDI Class and Turn-Based State Machine

# 2.1 PsyDI Class and Turn-Based State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/psydi.ts](app/psydi.ts)

</details>



The `PsyDI` class serves as the central orchestration layer for the assessment engine. It manages the user's progression through three distinct psychological assessment phases using a turn-based state machine. This class encapsulates the logic for phase transitions, data aggregation for the backend AI, and the singleton pattern for managing agent state across a session.

### Singleton Agent Pattern

The system uses a singleton-like pattern to manage the `PsyDI` instance within the context of the `app/api/chat/route.ts` execution, though the state itself is persisted externally. While the class is instantiated per request or managed in memory, it relies on `auth.ts` and `@vercel/kv` to synchronize the `turnCount` and user state across the distributed environment [app/psydi.ts:1-3]().

The `PsyDI` class is initialized with a backend API URL and an instance of `NeteaseCloud` for music metadata enrichment [app/psydi.ts:108-123]().

### Turn-Based State Machine

The assessment is governed by a `turnCount` which determines the current phase and the available interactions.

| Phase | Turn Range | Focus | Key Content |
| :--- | :--- | :--- | :--- |
| **Phase 1** | `0 - 1` | Multimodal Baseline | Music preferences and free-text life posts. |
| **Phase 2** | `2 - 6` | Projective Testing | Visual art choices, extension styles, Trolley Problem, and Blob Tree. |
| **Phase 3** | `7+` | Dynamic Refinement | Iterative Q&A driven by the backend Reward Model. |

**Threshold Configuration:**
- `postTurnCount`: 1 (Transition to user posts) [app/psydi.ts:109]().
- `phase2StartTurnCount`: 2 (Start of visual/projective tests) [app/psydi.ts:110]().
- `phase3StartTurnCount`: 7 (Start of AI-driven Q&A) [app/psydi.ts:111]().

#### Data Flow and Phase Transitions

The `get_question` method in `PsyDI` acts as the primary state transitioner. It evaluates the current `turnCount` and returns the appropriate prompt or visual stimulus.

```mermaid
graph TD
    Start["Start (Turn 0)"] --> P1_Music["Phase 1: Music Request"]
    P1_Music --> P1_Posts["Phase 1: User Posts (Turn 1)"]
    P1_Posts --> P2_Art["Phase 2: Visual Art (Turn 2)"]
    P2_Art --> P2_ArtExt["Phase 2: Art Extension (Turn 3)"]
    P2_ArtExt --> P2_Trolley["Phase 2: Trolley Problem (Turn 4)"]
    P2_Trolley --> P2_Blob["Phase 2: Blob Tree (Turn 5)"]
    P2_Blob --> P3_Dynamic["Phase 3: Reward Model Q&A (Turn 7+)"]
    
    subgraph "Natural Language Space"
    P1_Music -- "Music Prompt" --> User
    P2_Art -- "Image Grid" --> User
    end

    subgraph "Code Entity Space"
    P1_Music -.-> texts_userMusicResponse["texts.userMusicResponse"]
    P2_Art -.-> mbtiOptionResponse["texts.mbtiOptionResponse"]
    P3_Dynamic -.-> get_question_api["backend_api/get_question"]
    end
```
**Sources:** [app/psydi.ts:24-58](), [app/psydi.ts:109-111]()

---

### Phase 1: Multimodal Input (Turns 0-1)

This phase collects initial qualitative data.
1.  **Music Interaction (Turn 0):** The system requests a song. The response is processed to extract emotional and stylistic metadata via `NeteaseCloud` [app/psydi.ts:25-42]().
2.  **User Posts (Turn 1):** The system prompts for a free-text description of daily life or thoughts. This provides the baseline text for the personality Reward Model [app/psydi.ts:26-32]().

### Phase 2: Visual and Projective Tests (Turns 2-6)

Phase 2 uses structured projective tests to narrow down MBTI dimensions.
*   **Visual Art Selection (Turn 2):** Users choose from 9 curated images.
*   **Extension Styles (Turn 3):** Based on the previous choice, the system presents 6 specific artistic styles (e.g., Fauvism, Cubism) defined in the `mbtiOptionExtensionStyles` matrix [app/psydi.ts:60-70]().
*   **Trolley Problem (Turn 4):** A philosophical dilemma to assess decision-making frameworks (Rational vs. Empathetic) [app/psydi.ts:37-38]().
*   **Blob Tree (Turn 5):** A projective visual test (21 positions) to assess social/emotional state [app/psydi.ts:39-40]().

### Phase 3: Dynamic Q&A (Turns 7+)

Once the `turnCount` reaches `phase3StartTurnCount` (7), the `PsyDI` class stops using hardcoded prompts and begins polling the backend API [app/psydi.ts:111]().

1.  **Payload Aggregation:** `PsyDI` calls `getPostsPayload()` to collect all previous answers, music metadata, and visual choices into a single JSON object [app/psydi.ts:200-250]().
2.  **Backend Request:** The payload is sent to the backend `/get_question` endpoint.
3.  **Reward Model Processing:** The backend (often `backend/psydi_mini_agent.py`) uses a Reward Model to identify which MBTI dimension has the highest uncertainty and selects a targeted question to refine the score [backend/psydi_mini_agent.py:120-140]().

### State Management and Constants

The class maintains internal mappings for translating technical identifiers into user-friendly strings and managing image assets.

| Entity | Description |
| :--- | :--- |
| `mbtiOptionExtensionStyles` | A 2D array mapping initial art choices to 6 follow-up styles [app/psydi.ts:60-70](). |
| `mbtiHeadUrls` | OSS URLs for MBTI character avatars used in results [app/psydi.ts:124-130](). |
| `MBTIStatistics` | A record tracking the numerical tendency for each personality type [app/psydi.ts:119](). |

**Sources:** [app/psydi.ts:60-130](), [app/psydi.ts:200-250](), [backend/psydi_mini_agent.py:120-140]()

---

# Page: Backend API Integration and Data Flow

# Backend API Integration and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/route.ts](app/api/chat/route.ts)
- [app/api/final_results/route.ts](app/api/final_results/route.ts)
- [app/psydi.ts](app/psydi.ts)
- [components/bar-race.tsx](components/bar-race.tsx)

</details>



This page documents the integration between the PsyDI assessment engine and the backend services. It covers the specific API endpoints, the data aggregation pipeline, and the flow of information from user input to personality analysis.

## 1. Overview of Backend Communication

The `PsyDI` class in `app/psydi.ts` acts as the primary orchestrator, communicating with a Python-based backend (referred to as the `PSYDI_API_URL`) [app/psydi.ts:112](). Communication is performed via HTTP POST requests using JSON payloads, secured by a Bearer token [app/api/final_results/route.ts:23-29]().

### Core API Endpoints

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/get_pre_question` | POST | Retrieves the initial visual/projective test configuration. |
| `/get_question` | POST | Fetches the next question based on user history and current phase. |
| `/get_result` | POST | Generates final analysis report and character figures. |
| `/post_user_posts` | POST | Submits aggregated user social/textual data for MBTI scoring. |
| `/post_user_answer` | POST | Submits a specific answer to a question. |
| `/post_user_backstep`| POST | Notifies the backend to revert to a previous state (re-answer). |

**Sources:** [app/psydi.ts:255-400](), [app/api/final_results/route.ts:22-30]()

---

## 2. Data Flow Architecture

The system transitions from collecting raw multimodal data (music, text) to structured projective tests, and finally to dynamic LLM-driven inquiry.

### Data Flow: User Input to MBTI Analysis
This diagram illustrates how the `PsyDI` class orchestrates data between the frontend and the backend API.

"Assessment Data Flow"
```mermaid
graph TD
    subgraph "Frontend Space (Next.js)"
        UI["Chat UI Components"]
        API_Route["app/api/chat/route.ts"]
    end

    subgraph "Engine Space (PsyDI Class)"
        PsyDI_Entity["app/psydi.ts: PsyDI Class"]
        PayloadGen["getPostsPayload()"]
    end

    subgraph "Backend Space (Python API)"
        Python_API["PSYDI_API_URL"]
        RewardModel["RewardModel (MBTI Scoring)"]
    end

    UI -->|User Message| API_Route
    API_Route -->|getQuestions()| PsyDI_Entity
    PsyDI_Entity -->|post_user_posts| Python_API
    PsyDI_Entity -->|get_question| Python_API
    PayloadGen -.->|Aggregates Music/Text| PsyDI_Entity
    Python_API -->|Updates| RewardModel
    RewardModel -->|MBTI Probabilities| Python_API
    Python_API -->|JSON Response| PsyDI_Entity
    PsyDI_Entity -->|ReadableStream| API_Route
    API_Route -->|SSE / Streaming| UI
```
**Sources:** [app/psydi.ts:255-350](), [app/api/chat/route.ts:19-60](), [app/psydi.ts:413-445]()

---

## 3. Data Aggregation Pipeline (`getPostsPayload`)

The `getPostsPayload` function is a critical utility within `app/psydi.ts` that prepares the multimodal context for the backend reward model.

### Aggregation Logic
1.  **Music Metadata**: It retrieves song details (name, artist, BPM, tags) from the `NeteaseCloud` cache [app/psydi.ts:418-425]().
2.  **User Posts**: It gathers the raw text strings provided by the user during Phase 1 [app/psydi.ts:427-432]().
3.  **Format**: The data is combined into a structured array of strings (posts) and a detailed music description string [app/psydi.ts:434-445]().

**Sources:** [app/psydi.ts:413-450]()

---

## 4. Implementation Details: API Integration

### `getQuestions` Method
The `getQuestions` method in `app/psydi.ts` is the main entry point for the `POST /api/chat` route [app/api/chat/route.ts:51](). It determines which backend endpoint to hit based on the current `turnCount`.

```typescript
// Simplified logic from app/psydi.ts
if (turnCount === this.postTurnCount) {
  // Phase 1: Submit posts and get first visual question
  await this.postUserPosts(uid, postsPayload);
  return await this.getPreQuestion(uid); 
} else if (turnCount < this.phase3StartTurnCount) {
  // Phase 2: Submit answer and get next projective test
  await this.postUserAnswer(uid, lastAnswer);
  return await this.getQuestion(uid);
}
```
**Sources:** [app/psydi.ts:255-310]()

### MBTI Statistics and ECharts Integration
When the backend returns a question, it often includes a `table` object representing the current MBTI probability distribution [app/api/chat/route.ts:60](). This data is passed via the `TABLE` header to the frontend [app/api/chat/route.ts:162](), where the `EChartsComponent` renders a "Bar Race" visualization.

"MBTI Probability Synchronization"
```mermaid
sequenceDiagram
    participant P as PsyDI (app/psydi.ts)
    participant B as Backend (Python)
    participant R as Route (app/api/chat/route.ts)
    participant E as EChartsComponent (components/bar-race.tsx)

    P->>B: POST /get_question {uid, turn}
    B-->>P: {response_string, result_extras: {table: {...}}}
    P-->>R: Returns table data
    R-->>E: Injects table into 'TABLE' header
    E->>E: filter top 8 MBTI types
    E->>E: render bar-race animation
```
**Sources:** [app/api/chat/route.ts:160-168](), [components/bar-race.tsx:33-55]()

---

## 5. Request/Response Formats

### POST `/post_user_posts`
**Request Body:**
```json
{
  "uid": "user_123",
  "posts": ["I love exploring new cities;", "Music is my escape."],
  "music_info": "Song: Stargazing, Artist: ... BPM: 120"
}
```
**Sources:** [app/psydi.ts:413-445]()

### POST `/get_result`
This is consumed by `app/api/final_results/route.ts` to generate the final personality report.
**Request Body:**
```json
{
  "uid": "user_123",
  "task": "analysis" 
}
```
**Response Processing:**
The API route enriches the backend response with metadata stored in Vercel KV, such as `headUrl` (character image) and `vizResult` (ECharts data) [app/api/final_results/route.ts:31-36]().

**Sources:** [app/api/final_results/route.ts:16-36]()

---

# Page: Chat API Route and Streaming

# Chat API Route and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chat/route.ts](app/api/chat/route.ts)
- [app/baidu_translate.js](app/baidu_translate.js)
- [app/md5.js](app/md5.js)

</details>



The `POST /api/chat` route serves as the primary entry point for the PsyDI assessment interaction. It handles the transition from user input to the next assessment question or final result, managing user registration, turn synchronization, and a custom throttled streaming response.

## 1. Request Handling and User Management

When a request hits the `/api/chat` route, the system first retrieves the singleton `PsyDI` agent instance. The handler extracts the message history from the request body and performs a series of synchronization checks to ensure the backend state matches the frontend turn count.

### User Registration and Turn Sync
The route calls `agent.registerUser` to either retrieve an existing `userId` or create a new one based on whether the message history indicates the start of a session [app/api/chat/route.ts:25](). 

A critical check occurs between the `turnCountAgent` (the state stored in the backend) and the `turnCountMessage` (the number of user messages in the current request). If these counts differ, it indicates the user has performed a "reanswer" or "backstep" action in the UI. The system then calls `agent.returnLastQuestion` to reset the agent's internal state to the previous turn [app/api/chat/route.ts:29-33]().

### Data Flow: Request to Question
The route filters the message history to separate standard user answers from the special `start---` metadata message, which contains initialization info [app/api/chat/route.ts:49-55](). This data is passed to `agent.getQuestions` to fetch the next phase of the assessment.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `userId` | Unique identifier for the session | [app/api/chat/route.ts:25]() |
| `turnCount` | Current iteration of the assessment loop | [app/api/chat/route.ts:34]() |
| `startInfo` | Metadata for session initialization | [app/api/chat/route.ts:50-51]() |
| `response_string` | The raw text of the next question or result | [app/api/chat/route.ts:58]() |

**Sources:** [app/api/chat/route.ts:19-66]()

---

## 2. Translation and Content Processing

If the system language is set to Chinese (`zh`) and the assessment has progressed into Phase 2 or beyond, the route may perform automated translation on the response string [app/api/chat/route.ts:73-74]().

### Baidu Translation Integration
The integration uses the `baiduTranslate` utility which:
1. Splits the text by newlines to process line-by-line [app/baidu_translate.js:4]().
2. Skips lines containing Markdown images (`![alt text]`) or headers (`#`) to preserve formatting [app/baidu_translate.js:13-16]().
3. Implements a 200ms delay between segments to respect API rate limits [app/baidu_translate.js:18]().
4. Generates a MD5 signature using the `appid`, `text`, `salt`, and `key` for secure API access [app/baidu_translate.js:30]().

**Sources:** [app/api/chat/route.ts:79-84](), [app/baidu_translate.js:3-53](), [app/md5.js:1-186]()

---

## 3. Custom Throttled Streaming

PsyDI uses a custom `ReadableStream` implementation instead of a standard LLM stream to control the pacing of the UI and handle specific Markdown elements (like images) as atomic units.

### Variable Throttling Logic
The `streamDelay` (interval between characters) is adjusted dynamically based on the assessment phase:
* **Standard:** 60ms [app/api/chat/route.ts:118]().
* **Phase 3:** 25ms (faster as the user reaches the end) [app/api/chat/route.ts:120]().
* **Final Result:** 10ms (fastest for the long summary) [app/api/chat/route.ts:123]().
* **English Language:** Delays are divided by 3 to account for higher character density [app/api/chat/route.ts:126]().

### Stream Implementation
The `ReadableStream` uses a `setInterval` timer to enqueue data. It includes special logic to detect Markdown image syntax `![...]`. When an image is encountered, the entire image tag is enqueued at once rather than character-by-character to prevent broken image rendering during the stream [app/api/chat/route.ts:141-144]().

**Sources:** [app/api/chat/route.ts:118-156]()

---

## 4. Response Headers and Metadata

The route returns a `StreamingTextResponse` which includes custom HTTP headers used by the frontend to trigger state transitions.

* **`CHAT-DONE`**: A boolean string indicating if the assessment is complete [app/api/chat/route.ts:162]().
* **`TABLE`**: A JSON string containing the result data (MBTI scores, etc.) when `done` is true [app/api/chat/route.ts:162]().
* **`CHAT-ERRORCODE`**: Used for error propagation to the UI [app/api/chat/route.ts:162]().

### Sequence Diagram: Chat API Execution Flow
This diagram maps the logical flow of the `POST` handler to the internal code entities.

Title: POST /api/chat Execution Flow
```mermaid
sequenceDiagram
    participant FE as Frontend (useChat)
    participant API as /api/chat (route.ts)
    participant AG as PsyDI Agent (psydi.ts)
    participant TR as BaiduTranslate (baidu_translate.js)

    FE->>API: POST {messages, id}
    API->>AG: registerUser(isFirstTurn)
    AG-->>API: returns [userId, turnCountAgent]
    
    alt turnCountMismatch
        API->>AG: returnLastQuestion(userId)
        API->>AG: setTurnCount(userId, turnCountMessage)
    end

    API->>AG: getQuestions({uid, turnCount, messages, startInfo})
    AG-->>API: returns {done, response_string, result_extras}

    opt lang == 'zh' && phase > 2
        API->>TR: baiduTranslate(response_string)
        TR-->>API: returns translated_text
    end

    API->>API: Initialize ReadableStream (throttled)
    API-->>FE: StreamingTextResponse (Headers: CHAT-DONE, TABLE)
```
**Sources:** [app/api/chat/route.ts:19-169](), [app/psydi.ts:126-150](), [app/baidu_translate.js:3-24]()

---

## 5. Architectural Mapping

The following diagram bridges the "Natural Language Space" (User Intent) to the "Code Entity Space" (Files and Functions).

Title: Request Handling Entity Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User sends an answer"]
        SyncAction["User clicks 'Reanswer'"]
        ResultAction["User completes assessment"]
    end

    subgraph "Code Entity Space (app/api/chat/route.ts)"
        Handler["POST function"]
        Register["agent.registerUser"]
        GetQ["agent.getQuestions"]
        Stream["new ReadableStream"]
    end

    subgraph "State & Data"
        KV["Vercel KV / Agent State"]
        Headers["HTTP Headers (CHAT-DONE, TABLE)"]
    end

    UserAction --> Handler
    SyncAction --> Handler
    Handler --> Register
    Register --> KV
    Handler --> GetQ
    GetQ --> Stream
    ResultAction --> Headers
    Stream --> Headers
```
**Sources:** [app/api/chat/route.ts:19-169](), [app/psydi.ts:40-60]()

---

# Page: Frontend Components

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/layout.tsx](app/layout.tsx)
- [components/chat-list.tsx](components/chat-list.tsx)
- [components/chat-panel.tsx](components/chat-panel.tsx)
- [components/chat.tsx](components/chat.tsx)

</details>



The PsyDI frontend is built using **Next.js** and **React**, leveraging the `ai` SDK for streaming chat interactions. The architecture is designed to handle a multi-phase psychological assessment, transitioning from initial data collection to visual projective tests and final personality analysis.

The interface is structured around a central orchestration component that manages the lifecycle of a session, including state transitions between different assessment phases, progress tracking, and final report generation.

### Component Hierarchy and Data Flow

The frontend architecture follows a unidirectional data flow where the `Chat` component acts as the primary state manager. It coordinates between the message history, the AI streaming response, and the specialized UI views required for different stages of the test.

#### Component Relationship Diagram
This diagram illustrates the relationship between high-level UI sections and the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Main Layout [app/layout.tsx]"
        Header["Header"]
        Main["Main Content Area"]
        Toaster["Toaster (Notifications)"]
    end

    Main --> Chat["Chat [components/chat.tsx]"]
    
    subgraph "Orchestration Layer"
        Chat --> ChatList["ChatList [components/chat-list.tsx]"]
        Chat --> ChatPanel["ChatPanel [components/chat-panel.tsx]"]
        Chat --> EmptyScreen["EmptyScreen [components/empty-screen.tsx]"]
        Chat --> UserPortrait["UserPortrait [components/user-portrait.tsx]"]
    end

    ChatList --> ChatMessage["ChatMessage [components/chat-message.tsx]"]
    ChatList --> FinalResult["FinalResult [components/final-result.tsx]"]
    ChatList --> ECharts["EChartsComponent [components/bar-race.tsx]"]

    ChatPanel --> PromptForm["PromptForm [components/prompt-form.tsx]"]
```
**Sources:** [app/layout.tsx:45-51](), [components/chat.tsx:183-211]()

### Core Orchestration

The `Chat` component is the central hub of the frontend. It utilizes the `useChat` hook to communicate with the backend API and manages several critical pieces of state:
*   **Assessment Progress:** Tracked via the `percent` state and displayed using `LinearProgressWithLabel` [components/chat.tsx:109-110, 180]().
*   **Phase Management:** Switches between the `EmptyScreen` (landing), `UserPortrait` (initialization), and the active `ChatList` [components/chat.tsx:183-194]().
*   **Result Handling:** Captures the `table` data from response headers to render MBTI statistics and final results [components/chat.tsx:135-139]().
*   **Export Utilities:** Provides functions for `takeFullPageScreenshot` and `takeFinalPageScreenshot` using `html2canvas` [components/chat.tsx:45-96]().

For details, see [Chat Orchestration (Chat, ChatList, ChatPanel)](#3.1).

### Input and Interaction Logic

Interaction is handled primarily through the `ChatPanel` and its sub-component `PromptForm`. The system implements context-aware input validation based on the current message count (representing the assessment stage).

#### Input Validation and State Bridge
This diagram shows how user input is validated and transformed into the assessment state.

```mermaid
graph TD
    User["User Input"] --> PF["PromptForm [components/prompt-form.tsx]"]
    PF --> CP["ChatPanel [components/chat-panel.tsx]"]
    
    subgraph "Validation Logic [components/chat-panel.tsx]"
        CP --> V1["checkValue() (Stage 1-9: Music/Images)"]
        CP --> V2["checkValue() (Stage 10+: Blob Tree/QA)"]
    end

    V1 -- "Valid" --> Append["appendWithScroll() [components/chat.tsx]"]
    V2 -- "Valid" --> Append
    V1 -- "Invalid" --> ET["errorToaster() [components/toaster.tsx]"]
```
**Sources:** [components/chat-panel.tsx:189-215](), [components/chat.tsx:159-170]()

For details, see [Input and Message Components](#3.2).

### Visualizations and Result Display

PsyDI uses a variety of specialized components to represent psychological data:
*   **Phase Markers:** `ChatList` injects titles like "『探索篇章』" (Exploration Phase) based on message progression [components/chat-list.tsx:92-142]().
*   **ECharts Integration:** Used for the "Bar Race" visualization of personality traits [components/chat-list.tsx:11]().
*   **Final Report:** The `FinalResult` component aggregates the AI's analysis, the generated MBTI image, and sharing tools [components/chat-list.tsx:10]().

For details, see [Empty Screen, User Portrait, and Result Display](#3.3).

### Shared UI and Theming

The application uses a consistent design system based on **Tailwind CSS** and **Radix UI**. It supports localization (English and Chinese) through a global `lang` constant derived from environment variables, which dictates the text content across all components [components/chat-list.tsx:45](), [components/chat-panel.tsx:41]().

For details, see [UI Component Library and Theming](#3.4).

---
**Sources:**
*   `components/chat.tsx`: Orchestration and screenshot logic [45-211]()
*   `components/chat-list.tsx`: Phase titles and component injection [92-142]()
*   `components/chat-panel.tsx`: Input validation and control buttons [145-215]()
*   `app/layout.tsx`: Global providers and layout structure [34-57]()

---

# Page: Chat Orchestration (Chat, ChatList, ChatPanel)

# Chat Orchestration (Chat, ChatList, ChatPanel)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/button-scroll-to-bottom.tsx](components/button-scroll-to-bottom.tsx)
- [components/chat-list.tsx](components/chat-list.tsx)
- [components/chat-panel.tsx](components/chat-panel.tsx)
- [components/chat-scroll-anchor.tsx](components/chat-scroll-anchor.tsx)
- [components/chat.tsx](components/chat.tsx)
- [components/progress-bar.tsx](components/progress-bar.tsx)

</details>



The chat interface is the primary orchestration layer of the PsyDI frontend. It manages the lifecycle of an assessment session, handles the injection of specialized UI components (like ECharts and MBTI feedback) into the message stream, and provides context-aware input validation based on the current assessment phase.

## Chat Component

The `Chat` component is the top-level container that manages session state using the `useChat` hook from the Vercel AI SDK [components/chat.tsx:111-112](). It coordinates the transition between the landing screen (`EmptyScreen`), the loading state (`UserPortrait`), and the active dialogue [components/chat.tsx:183-195]().

### Key Responsibilities
- **Session Management**: Tracks the completion status via `chatDone` [components/chat.tsx:105]() and manages the progress bar percentage [components/chat.tsx:110]().
- **Response Handling**: Intercepts HTTP headers from the chat API route to update the internal state, specifically extracting the `table` (assessment data) and `chat-done` flags [components/chat.tsx:119-147]().
- **Screenshot Export**: Implements `takeFullPageScreenshot` and `takeFinalPageScreenshot` using `html2canvas` to allow users to save their results as images [components/chat.tsx:45-96]().
- **Error Handling**: Displays a localized `errorToaster` if the server returns a non-zero error code or a timeout [components/chat.tsx:123-125]().

### Chat Data Flow
The following diagram illustrates how the `Chat` component orchestrates data between the UI and the backend.

**Chat Orchestration Flow**
```mermaid
graph TD
    subgraph "Chat.tsx (Code Entity Space)"
        useChat["useChat Hook"]
        onResponse["onResponse Handler"]
        appendWithScroll["appendWithScroll()"]
    end

    subgraph "State & UI"
        TableState["table (JSON)"]
        ChatDoneState["chatDone (Boolean)"]
        ProgressBar["LinearProgressWithLabel"]
    end

    subgraph "Backend API"
        API["/api/chat"]
    end

    useChat -->|POST Request| API
    API -->|Headers: chat-done, table| onResponse
    onResponse -->|setTable()| TableState
    onResponse -->|setChatDone()| ChatDoneState
    appendWithScroll -->|Calculate %| ProgressBar
    TableState -->|Props| ChatList["ChatList Component"]
```
Sources: [components/chat.tsx:105-181](), [components/progress-bar.tsx:5-13]()

## ChatList and Message Injection

The `ChatList` component renders the sequence of `ChatMessage` objects. Unlike standard chat interfaces, `ChatList` acts as a pipeline that injects phase markers, feedback descriptions, and visualizations based on the current message count and content [components/chat-list.tsx:13-19]().

### Phase Markers and Feedback
As the assessment progresses through different phases (Start, Exploration, Discovery, Echo), `ChatList` injects localized titles and descriptions [components/chat-list.tsx:92-142](). It also provides specific feedback for psychological tests:
- **MBTI Art Selection**: Provides descriptions for the paintings selected in Phase 2 [components/chat-list.tsx:96-106]().
- **Blob Tree Test**: Maps the user's chosen "blob" number (1-21) to specific psychological interpretations [components/chat-list.tsx:112-134]().
- **Philosophy Visualization**: Injects the `EChartsComponent` (bar-race) to show how the user's view compares to others [components/chat-list.tsx:11]().

### Final Result Injection
When the `chatDone` flag is true, `ChatList` appends the `FinalResult` component at the end of the list, which displays the generated personality report and the AI-generated MBTI image [components/chat-list.tsx:10]().

Sources: [components/chat-list.tsx:1-142](), [components/bar-race.tsx:11]()

## ChatPanel and Input Controls

The `ChatPanel` manages the user's input interface. It dynamically adjusts the `PromptForm` placeholder and validation logic based on the current turn of the conversation [components/chat-panel.tsx:145-159]().

### Stage-Based Validation
The `checkValue` function enforces strict input rules depending on the assessment turn (`messages.length`) [components/chat-panel.tsx:189]():
| Message Count | Phase/Topic | Validation Rule |
| :--- | :--- | :--- |
| 6 | Phase 2 (Images) | Integer between 1-9 [components/chat-panel.tsx:190-197]() |
| 8 | Phase 2 (Ext) | Integer between 1-6 [components/chat-panel.tsx:198-205]() |
| 12 | Blob Tree | Integer between 1-21 [components/chat-panel.tsx:206-213]() |

### Action Controls
- **Retest/Reset**: The `handleNewChat` function triggers a `ConfirmationDialog`. If confirmed, `handleReset` clears the state and redirects to the home page [components/chat-panel.tsx:171-180]().
- **Reanswer**: The `handleReanswer` function removes the last two messages (the user's answer and the AI's response) from the state, allowing the user to try again [components/chat-panel.tsx:181-187]().
- **Option Buttons**: Provides quick-select buttons (A, B, C, D) that populate the input field for multiple-choice questions [components/chat-panel.tsx:162-165]().

### Code Entity Interaction
This diagram maps the natural language intent of "Input Handling" to the specific code entities in `ChatPanel`.

**Input Handling and Validation**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAction["User types answer"]
        Validation["Input Validation"]
        Submit["Click Send"]
    end

    subgraph "Code Entity Space (ChatPanel.tsx)"
        PromptForm["PromptForm Component"]
        checkValue["checkValue() Function"]
        append["appendWithScroll()"]
        errorToaster["errorToaster()"]
    end

    UserAction --> PromptForm
    PromptForm --> checkValue
    checkValue -- "Invalid" --> errorToaster
    checkValue -- "Valid" --> append
```
Sources: [components/chat-panel.tsx:189-213](), [components/prompt-form.tsx:10](), [components/chat.tsx:159]()

## Implementation Details

### Progress Tracking
The progress bar (`LinearProgressWithLabel`) is updated in `appendWithScroll`. It calculates progress using a formula based on the message count: `((messages.length) - 1) * 2.05 + random_offset` [components/chat.tsx:161-162](). This provides a visual cue of the assessment's completion percentage.

### Localization
Both `ChatList` and `ChatPanel` utilize a `lang` constant derived from the `NEXT_PUBLIC_PSYDI_LANG` environment variable [components/chat-list.tsx:45](), [components/chat-panel.tsx:41](). This ensures that all injected psychological feedback and input placeholders are rendered in the correct language (defaulting to Chinese `zh`).

Sources: [components/chat.tsx:179-181](), [components/chat-list.tsx:69-90](), [components/chat-panel.tsx:66-112]()

---

# Page: Input and Message Components

# Input and Message Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [components/chat-message-actions.tsx](components/chat-message-actions.tsx)
- [components/chat-message.tsx](components/chat-message.tsx)
- [components/markdown.tsx](components/markdown.tsx)
- [components/prompt-form.tsx](components/prompt-form.tsx)
- [components/tailwind-indicator.tsx](components/tailwind-indicator.tsx)
- [components/ui/icons.tsx](components/ui/icons.tsx)
- [lib/hooks/use-thumb.tsx](lib/hooks/use-thumb.tsx)

</details>



This page documents the core interactive components of the PsyDI interface, focusing on how user input is captured, processed, and rendered. Key components include the `PromptForm` for text entry and music search, and the `ChatMessage` system which handles complex Markdown rendering for both user and AI-generated content.

## PromptForm and Input Handling

The `PromptForm` component is the primary entry point for user interaction. It manages text input, provides music search autocompletion via debounced API calls, and handles submission logic through the `useEnterSubmit` hook.

### Implementation Details
- **Debounced Search**: When `isSearch` is true (Phase 1), the component uses a `debounce` function to delay API calls to `/api/music_search` by 600ms to prevent excessive network traffic [components/prompt-form.tsx:30-41, 87-104]().
- **State Management**: It tracks `isTyping`, `isSearching`, and `results` to manage the visibility of the autocomplete dropdown [components/prompt-form.tsx:76-78]().
- **Keyboard Interaction**: Integrates with `useEnterSubmit` to allow "Enter" for submission while maintaining "Shift+Enter" for new lines, provided submission is not disabled or loading [components/prompt-form.tsx:68, 105-111]().

### Music Search Data Flow
The following diagram illustrates the flow from user keystroke to the display of music suggestions.

**Music Autocomplete Pipeline**
```mermaid
graph TD
    User["User Input (Textarea)"] -- "onChange" --> HIC["handleInputChange"]
    HIC -- "isSearch=true" --> DB["debounce (600ms)"]
    DB -- "fetch" --> API["/api/music_search?q=..."]
    API -- "JSON" --> Map["Map songID, songName, artistName"]
    Map -- "setResults" --> UI["Render results-list UL"]
    UI -- "onClick" --> Select["setInput & clearResults"]
```
*Sources: [components/prompt-form.tsx:80-104](), [components/prompt-form.tsx:157-168]()*

## Message Rendering Pipeline

The `ChatMessage` component is responsible for rendering individual message bubbles. It differentiates between `user`, `assistant`, and `system` roles, applying specific formatting and markdown processing to each.

### Content Processing
Before passing content to the Markdown renderer, `ChatMessage` applies pre-processing logic based on the message role:
- **User Content**: Wraps content in `<div>` tags with alignment styles. If the longest line exceeds 16 characters, it uses `text-align: left`; otherwise, it uses `text-align: right` [components/chat-message.tsx:28-39]().
- **System Content**: Converts messages starting with parentheses into blockquotes (`> `) or headers (`> ### `) to distinguish them from standard dialogue [components/chat-message.tsx:41-47]().

### Markdown Configuration
The rendering pipeline uses `MemoizedReactMarkdown` with several plugins to support rich formatting:
- **remarkGfm**: GitHub Flavored Markdown (tables, tasklists).
- **remarkMath**: Support for mathematical expressions.
- **rehypeRaw**: Allows rendering of the raw HTML injected during the user content pre-processing phase [components/chat-message.tsx:63-67]().

**Entity Mapping: Message Logic to Code**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["User Answer"]
        AgentMsg["Agent Question"]
        SysMsg["Phase Instructions"]
    end

    subgraph "Code Entity Space"
        CM["ChatMessage (components/chat-message.tsx)"]
        PUC["processUserContent (line 28)"]
        PSC["processSystemContent (line 41)"]
        MRM["MemoizedReactMarkdown (components/markdown.tsx)"]
        CB["CodeBlock (components/ui/codeblock.tsx)"]
    end

    UserMsg --> PUC
    AgentMsg --> CM
    SysMsg --> PSC
    PUC --> MRM
    PSC --> MRM
    MRM -- "role: assistant" --> CB
```
*Sources: [components/chat-message.tsx:27-48](), [components/chat-message.tsx:63-106](), [components/markdown.tsx:4-9]()*

## ChatMessageActions

Interactive elements attached to messages are managed by `ChatMessageActions`. These appear on hover (or persistently on mobile) and provide utility functions for the chat history.

| Action | Hook / Function | Target Role | Description |
| :--- | :--- | :--- | :--- |
| **Copy** | `useCopyToClipboard` | All | Copies the raw `message.content` to the system clipboard [components/chat-message-actions.tsx:23, 53-56](). |
| **Thumb** | `useSetThumb` | Assistant | Allows users to "Like" an agent's question. Currently manages local state `isThumbed` [components/chat-message-actions.tsx:24, 48-51](). |

### UI State Integration
The actions are rendered conditionally. For example, the "Thumb" action is hidden for user messages [components/chat-message-actions.tsx:47-52](). Icons are sourced from `@mui/icons-material` and the internal `Icon` library [components/chat-message-actions.tsx:4-12]().

## Visual Components and Styling

### Icons
The system uses a custom SVG icon library defined in `components/ui/icons.tsx`.
- **IconPsyDI / IconPsyDIBold**: The primary brand identity icons used for the assistant's avatar [components/ui/icons.tsx:107, 118](), [components/chat-message.tsx:127]().
- **IconUser**: A standard avatar icon for the user [components/ui/icons.tsx:441](), [components/chat-message.tsx:115]().

### Localization
`PromptForm` includes a localization check on the `NEXT_PUBLIC_PSYDI_LANG` environment variable to toggle between Chinese and English for UI labels like "New Chat" and "Send Message" [components/prompt-form.tsx:17-28]().

*Sources: [components/prompt-form.tsx:17-28](), [components/chat-message.tsx:110-129](), [components/chat-message-actions.tsx:39-59](), [lib/hooks/use-thumb.tsx:9-20]()*

---

# Page: Empty Screen, User Portrait, and Result Display

# Empty Screen, User Portrait, and Result Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/final_results/route.ts](app/api/final_results/route.ts)
- [app/mbti-explanation.ts](app/mbti-explanation.ts)
- [components/bar-race.tsx](components/bar-race.tsx)
- [components/empty-screen.tsx](components/empty-screen.tsx)
- [components/final-result.tsx](components/final-result.tsx)
- [components/footer.tsx](components/footer.tsx)
- [components/user-portrait.tsx](components/user-portrait.tsx)

</details>



This page documents the specialized UI components in PsyDI that handle the user's journey from landing to final personality analysis. It covers the initial gallery, the data-gathering portrait phase, and the multi-modal result presentation.

## EmptyScreen: Landing and MBTI Gallery

The `EmptyScreen` component serves as the entry point for users. It provides a localized introduction to the PsyDI agent and a gallery of "Classic character test examples" to demonstrate the system's capabilities.

### Implementation Details
- **Localization**: The component uses the `NEXT_PUBLIC_PSYDI_LANG` environment variable to toggle between English and Chinese content `[components/empty-screen.tsx:11-29]()`.
- **Character Gallery**: A static array of `Message` objects contains character names (e.g., Viktor INTJ, Jinx ESFP), descriptions, and links to external test results `[components/empty-screen.tsx:37-98]()`.
- **State Transition**: It accepts `append` and `setInput` from `UseChatHelpers` to trigger the start of the assessment when the "Start the test now" button is clicked `[components/empty-screen.tsx:243-261]()`.

### Data Flow: Landing to Test
```mermaid
graph TD
    ["EmptyScreen"] -- "Click Start" --> ["onStartTest()"]
    ["onStartTest()"] -- "append({ role: 'user', content: texts.start })" --> ["useChat Hook"]
    ["useChat Hook"] -- "POST /api/chat" --> ["PsyDI Engine"]
    ["PsyDI Engine"] -- "Trigger Phase 1" --> ["Chat Interface"]
```
**Sources:** `[components/empty-screen.tsx:1-265]()`

## UserPortrait: Personalization Tags

The `UserPortrait` component is an intermediate state designed to collect demographic and psychographic data before the deep assessment begins. This data influences the "customization level" of the subsequent test.

### Key Features
- **Categorized Selection**: Tags are organized into sections such as Age, Region, Occupation, Gender, Life-style, and Hobbies `[components/user-portrait.tsx:32-33]()`.
- **Selection Logic**:
    - Most categories are single-pick (e.g., Gender, Age).
    - Hobbies and Personal Tags allow multiple selections `[components/user-portrait.tsx:31-32]()`.
- **Backend Mapping**: Display names (e.g., "铲屎官") are mapped to `backendName` strings (e.g., "养宠物") for consumption by the AI agent `[components/user-portrait.tsx:107-116]()`.
- **Completion**: Once tags are selected, the user clicks a transition arrow which calls `append` to send the aggregated tag data to the chat stream `[components/user-portrait.tsx:288-300]()`.

**Sources:** `[components/user-portrait.tsx:1-305]()`

## FinalResult: Multi-modal Analysis

The `FinalResult` component is responsible for fetching and displaying the final personality report once the assessment turns are completed.

### Data Fetching Pipeline
The component uses two distinct `setTimeout` calls to simulate an asynchronous "generation" process, fetching different parts of the report from `/api/final_results`:
1.  **Analysis Phase (3s delay)**: Fetches the text-based MBTI analysis (`analysis`), the user's avatar (`head_url`), and the visualization result string (`viz_result`) `[components/final-result.tsx:35-41]()`.
2.  **Visual Phase (6s delay)**: Fetches the AI-generated character image (`figure`) and a sharing QR code `[components/final-result.tsx:42-47]()`.

### Result Composition
The final display is composed of:
- **Header Image**: The `headUrl` representing the user's initial portrait.
- **MBTI Explanation**: Detailed breakdown of the 4-letter type (e.g., ENTP, INTJ) including the "Eight Cognitive Functions" (阳面八维功能) `[app/mbti-explanation.ts:15-19]()`.
- **Custom Character**: A generated image representing the user's "virtual personality image" `[components/final-result.tsx:77]()`.

**Sources:** `[components/final-result.tsx:21-82]()`, `[app/api/final_results/route.ts:5-37]()`, `[app/mbti-explanation.ts:1-113]()`

## EChartsComponent: MBTI Bar Race

The `EChartsComponent` provides a dynamic "bar-race" visualization that shows how the system's confidence in different MBTI types evolved across assessment phases.

### Visualization Logic
- **Data Source**: It receives a `table` prop containing MBTI scores indexed by phase number `[components/bar-race.tsx:31-33]()`.
- **Top-8 Filter**: To maintain readability, the component identifies the top 8 MBTI types from the final phase and filters all preceding phases to only include those 8 types `[components/bar-race.tsx:44-55]()`.
- **Color Mapping**: A constant `mbtiColors` maps specific types to consistent hex codes (e.g., Purple for Rationals/NT, Green for Guardians/SJ) `[components/bar-race.tsx:7-27]()`.
- **Animation**: It uses `setTimeout` and `myChart.setOption` to iterate through phases, creating a smooth transition effect as the bars grow and reorder `[components/bar-race.tsx:175-181]()`.

### Entity Mapping: Visualization to Code
```mermaid
graph LR
    subgraph "Frontend Component Space"
        ["EChartsComponent"] -- "renders" --> ["echarts.init(chartRef)"]
        ["EChartsComponent"] -- "receives" --> ["table: Record<string, Record<string, number>>"]
    end

    subgraph "Data Entity Space"
        ["table"] -- "maps to" --> ["Phase Data"]
        ["mbtiColors"] -- "maps to" --> ["MBTI Type Constants"]
    end

    subgraph "API Space"
        ["/api/chat"] -- "Header: TABLE" --> ["JSON String"]
        ["JSON String"] -- "parsed as" --> ["table"]
    end
```

**Sources:** `[components/bar-race.tsx:1-216]()`, `[components/final-result.tsx:63]()`

## Component Interaction Overview

The following diagram illustrates how these components interact with the backend APIs to display results.

```mermaid
sequenceDiagram
    participant U as User
    participant FR as FinalResult Component
    participant API as /api/final_results
    participant KV as Vercel KV
    participant BE as Backend Agent

    U->>FR: Mount (chatDone=true)
    FR->>API: GET ?q=analysis
    API->>KV: hget (headUrl, vizResult)
    API->>BE: POST /get_result (task=analysis)
    BE-->>API: Analysis Text
    API-->>FR: analysis + headUrl + vizResult
    FR->>U: Render Analysis & ECharts

    FR->>API: GET ?q=figure
    API->>BE: POST /get_result (task=figure)
    BE-->>API: image_url
    API-->>FR: image_url + qrcode_image_url
    FR->>U: Render Custom Image & QR Code
```
**Sources:** `[components/final-result.tsx:34-48]()`, `[app/api/final_results/route.ts:5-37]()`

---

# Page: UI Component Library and Theming

# UI Component Library and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/auth/[...nextauth]/route.ts](app/api/auth/[...nextauth]/route.ts)
- [app/mbti-explanation.ts](app/mbti-explanation.ts)
- [auth.ts](auth.ts)
- [components/footer.tsx](components/footer.tsx)
- [components/header.tsx](components/header.tsx)
- [components/providers.tsx](components/providers.tsx)
- [components/sidebar.tsx](components/sidebar.tsx)
- [components/theme-toggle.tsx](components/theme-toggle.tsx)
- [components/toaster.tsx](components/toaster.tsx)
- [components/ui/alert-dialog.tsx](components/ui/alert-dialog.tsx)
- [components/ui/badge.tsx](components/ui/badge.tsx)
- [components/ui/button.tsx](components/ui/button.tsx)
- [components/ui/dialog.tsx](components/ui/dialog.tsx)
- [components/ui/sheet.tsx](components/ui/sheet.tsx)

</details>



The PsyDI UI architecture is built upon a foundation of shared primitives, providing a consistent design language across the assessment platform. The system leverages **Radix UI** for accessible unstyled components, **Tailwind CSS** for styling, and **next-themes** for robust dark/light mode orchestration.

## Theming and Visual State

Theming is managed via the `Providers` component which wraps the application in a `NextThemesProvider` [components/providers.tsx:9-15](). This allows for seamless switching between light and dark modes while maintaining performance through CSS variables.

### Theme Toggle Implementation
The `ThemeToggle` component utilizes the `useTheme` hook from `next-themes` to cycle through states [components/theme-toggle.tsx:19-40](). A specialized utility, `GetThemeColor`, is provided to return hex codes for components that require programmatic color values (such as ECharts or canvas exports) [components/theme-toggle.tsx:9-16]().

| Variable | Light Mode | Dark Mode |
| :--- | :--- | :--- |
| `primary` | `#ffffff` | `#000000` |
| `secondary` | `#ffffbb` | `#000066` |
| `antiPrimary` | `#000000` | `#ffffff` |
| `antiSecondary` | `#000066` | `#ffffbb` |

**Sources:**
- [components/providers.tsx:9-15]()
- [components/theme-toggle.tsx:9-40]()

## Shared UI Primitives (Radix UI Wrappers)

PsyDI uses a set of standardized UI components located in `components/ui/`. These are highly composable wrappers around Radix UI primitives.

### Layout and Navigation Primitives
- **Sheet**: Implements the slide-out navigation panel used for mobile views and history. It uses `SheetPrimitive.Content` with custom animation classes for sliding transitions [components/ui/sheet.tsx:45-63]().
- **Dialog / Alert Dialog**: Used for modal interactions and critical confirmations (e.g., clearing chat history). The `AlertDialog` includes a backdrop blur (`bg-background/80 backdrop-blur-sm`) to maintain focus [components/ui/alert-dialog.tsx:29-38]().

### Feedback and Input Primitives
- **Button**: A multi-variant component supporting `default`, `destructive`, `outline`, `secondary`, `ghost`, and `link` styles via `class-variance-authority` [components/ui/button.tsx]().
- **Badge**: Used for labeling MBTI types or status indicators [components/ui/badge.tsx]().
- **Tooltip**: Provides contextual information on hover, managed by the `TooltipProvider` in the root layout [components/providers.tsx:12]().

**Sources:**
- [components/ui/sheet.tsx:1-121]()
- [components/ui/dialog.tsx:1-128]()
- [components/ui/alert-dialog.tsx:1-150]()
- [components/providers.tsx:12-12]()

## Notifications and Error Handling

User notifications are handled by a centralized `Toaster` based on `react-hot-toast`.

### Error Toaster
The `errorToaster` function provides a standardized error appearance with a specific color palette (`#713200`) and duration [components/toaster.tsx:8-25](). It is typically invoked during API failures or session timeouts.

**Notification Data Flow**
"The diagram below illustrates how error events propagate from application logic to the UI notification layer."

Title: Error Notification Pipeline
```mermaid
graph TD
    subgraph "Logic Layer"
        A["API Failure / Logic Error"]
    end

    subgraph "UI Component Layer"
        B["errorToaster(message, duration)"]
        C["toast.error()"]
    end

    subgraph "Display Layer"
        D["Toaster Component"]
        E["DOM Notification Element"]
    end

    A -- "invokes" --> B
    B -- "configures" --> C
    C -- "registers with" --> D
    D -- "renders" --> E
```

**Sources:**
- [components/toaster.tsx:1-26]()

## Structural Components

The application shell is defined by the `Header`, `Footer`, and `Sidebar`.

### Header and Sidebar
The `Header` serves as the primary navigation anchor. It conditionally renders the `Sidebar` if a user session is active [components/header.tsx:27-41](). 
- **Session Management**: Uses the `auth` utility to retrieve the current `userId` [auth.ts:18-31]().
- **SidebarList**: Dynamically fetches and displays chat history for the authenticated user [components/header.tsx:31]().
- **ClearHistory**: Integrates the `clearChats` server action within the sidebar footer to reset user state [components/header.tsx:34]().

### Footer
The `FooterText` component handles legal notices and external links. It includes built-in localization logic based on the `NEXT_PUBLIC_PSYDI_LANG` environment variable [components/footer.tsx:6-26]().

**Structural Component Mapping**
"This diagram maps high-level UI regions to their corresponding implementation files."

Title: UI Structural Mapping
```mermaid
graph TD
    subgraph "Layout Root"
        H["Header (components/header.tsx)"]
        F["FooterText (components/footer.tsx)"]
    end

    subgraph "Navigation"
        S["Sidebar (components/sidebar.tsx)"]
        SL["SidebarList (components/sidebar-list.tsx)"]
        SF["SidebarFooter (components/sidebar-footer.tsx)"]
    end

    subgraph "Actions"
        TT["ThemeToggle (components/theme-toggle.tsx)"]
        CH["ClearHistory (components/clear-history.tsx)"]
    end

    H -- "contains" --> S
    H -- "contains" --> TT
    S -- "renders children" --> SL
    S -- "renders footer" --> SF
    SF -- "contains" --> CH
```

**Sources:**
- [components/header.tsx:22-64]()
- [components/sidebar.tsx:19-36]()
- [components/footer.tsx:27-51]()
- [auth.ts:18-31]()

## Localization and Constants

The library includes static content that adapts to the system language.

### MBTI Explanations
The `explanation` object in `app/mbti-explanation.ts` provides detailed descriptions for all 16 MBTI types in both Chinese and English [app/mbti-explanation.ts:1-113](). These strings are used by the result components to populate the final personality report.

### Footer Strings
The footer utilizes a `texts` dictionary that is populated at runtime based on the language configuration, ensuring that links to GitHub and contact emails are correctly labeled [components/footer.tsx:7-26]().

**Sources:**
- [app/mbti-explanation.ts:1-113]()
- [components/footer.tsx:6-26]()

---

# Page: Backend Python Mini-Agent

# Backend Python Mini-Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/llm.py](backend/llm.py)
- [backend/prompt.txt](backend/prompt.txt)
- [backend/psydi_mini_agent.py](backend/psydi_mini_agent.py)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/reward_model_inference.py](backend/reward_model_inference.py)

</details>



The Backend Python Mini-Agent is a standalone implementation of the PsyDI assessment logic designed for local development, testing, and demonstration purposes. It encapsulates the core MBTI inference engine, the reward model, and the LLM-driven dialogue loop within a Python environment, mirroring the behavior of the production TypeScript/Next.js infrastructure.

### System Overview

The mini-agent operates by processing a user's initial social media "posts" to establish a baseline MBTI personality profile. It then engages in a multi-turn dialogue to refine this profile using a combination of a specialized Reward Model and a Large Language Model (LLM).

The architecture is centered around the `PsyDIMiniAgent` class [backend/psydi_mini_agent.py:10-10](), which orchestrates the interaction between the following components:
*   **LLM API**: Handles the generation of personality-probing questions and the final MBTI summary [backend/llm.py:7-7]().
*   **Reward Model**: Evaluates text inputs against the Jungian 8-dimensions and MBTI types to score personality alignment [backend/reward_model_inference.py:30-30]().
*   **State Management**: Maintains a "type table" (probability distribution across 16 MBTI types) and dialogue history [backend/psydi_mini_agent.py:26-32]().

### Backend Logic Flow

The following diagram illustrates how the Python classes bridge natural language inputs (user posts/answers) to the internal code entities and scoring tables.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPosts["User Social Media Posts"]
        LLMQuestion["MBTI Probing Question"]
        UserAnswer["User's Choice (A/B/C/D)"]
        FinalDesc["Final Self-Description"]
    end

    subgraph "Code Entity Space (backend/)"
        Agent["PsyDIMiniAgent (psydi_mini_agent.py)"]
        RM["RewardModel (reward_model_inference.py)"]
        LLM["LLMAPI (llm.py)"]
        Table["self.table (MBTI Score Dict)"]
    end

    UserPosts -->|"init_table()"| Agent
    Agent -->|"init_table()"| RM
    RM -->|"norm.cdf() scores"| Table
    Table -->|"choose_post_to_ask()"| Agent
    Agent -->|"call()"| LLM
    LLM --> LLMQuestion
    UserAnswer -->|"get_question()"| Agent
    FinalDesc -->|"update_table()"| Agent
    Agent -->|"update_function()"| RM
    RM -->|"updated probabilities"| Table
```
Sources: [backend/psydi_mini_agent.py:10-10](), [backend/reward_model_inference.py:30-30](), [backend/llm.py:7-7](), [backend/reward_model_inference.py:80-108]()

### Core Orchestration

The `PsyDIMiniAgent` manages the assessment lifecycle through the `run()` method [backend/psydi_mini_agent.py:69-97](). It performs the following sequence:
1.  **Initialization**: Converts raw text posts into an initial `type_table` using the Reward Model [backend/psydi_mini_agent.py:45-48]().
2.  **Post Selection**: Identifies which of the user's initial posts is most "informative" for distinguishing between the top predicted MBTI types [backend/psydi_mini_agent.py:52-59]().
3.  **Dialogue Loop**: Generates questions via the `LLMAPI` [backend/llm.py:13-28](), captures user input, and repeats for up to 5 turns [backend/psydi_mini_agent.py:80-86]().
4.  **Final Update**: Once the LLM generates a "Self-Description" block, the agent performs a final update to the MBTI score table [backend/psydi_mini_agent.py:93-97]().

For a deep dive into the state machine and the loop logic, see [PsyDIMiniAgent Orchestration](#4.1).

### Intelligence Layer

The intelligence of the mini-agent is split between deterministic scoring and generative conversation:

| Component | Responsibility | Key File |
| :--- | :--- | :--- |
| **Reward Model** | MBTI dimension scoring (E/I, N/S, F/T, J/P) using a Llama-based classifier. | `reward_model_inference.py` |
| **LLM API** | Prompting for personality-probing questions using `prompt.txt`. | `llm.py` |
| **Fake Reward Model** | A mock component used when `DEBUG=true` to bypass GPU requirements. | `reward_model_inference.py` |

The `RewardModel` utilizes a `LlamaForSequenceClassification` model [backend/reward_model_inference.py:65-74]() to output 4-dimensional logits, which are then mapped to the 16 MBTI types via a cumulative distribution function (CDF) [backend/reward_model_inference.py:98-105]().

For details on the scoring algorithms and LLM configuration, see [Reward Model and LLM Integration](#4.2).

**System Integration Diagram**
```mermaid
sequenceDiagram
    participant CLI as Terminal/Main
    participant Agent as PsyDIMiniAgent
    participant RM as RewardModel
    participant LLM as LLMAPI

    CLI->>Agent: run(init_post_list)
    Agent->>RM: init_table(post_list)
    RM-->>Agent: type_table (16 scores)
    
    loop Dialogue Turns (max_turn=5)
        Agent->>LLM: call(history)
        LLM-->>Agent: question + options
        Agent->>CLI: print(question)
        CLI->>Agent: input(answer)
    end

    Agent->>RM: update_table(description)
    RM-->>Agent: final_type_table
    Agent->>CLI: print(final_results)
```
Sources: [backend/psydi_mini_agent.py:69-97](), [backend/reward_model_inference.py:110-136](), [backend/llm.py:13-28]()

---

# Page: PsyDIMiniAgent Orchestration

# PsyDIMiniAgent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/prompt.txt](backend/prompt.txt)
- [backend/psydi_mini_agent.py](backend/psydi_mini_agent.py)

</details>



The `PsyDIMiniAgent` class is the central orchestrator for the standalone Python backend of the PsyDI system. It manages the lifecycle of a personality assessment session, including initializing the MBTI score table, selecting seed content for dialogue, and managing a multi-turn conversation loop between the user and an LLM-based MBTI consultant.

## 1. Class Initialization and Configuration

The `PsyDIMiniAgent` class coordinates three primary components: an LLM for dialogue generation, a Reward Model for scoring personality traits, and a structured system prompt that defines the agent's persona.

### Implementation Details
- **LLM Integration**: It initializes an `LLMAPI` instance to handle natural language generation [backend/psydi_mini_agent.py:13]().
- **Reward Model Selection**: It checks the `DEBUG` environment variable. If set to `true`, it uses a `FakeRewardModel` for testing; otherwise, it loads the production `RewardModel` [backend/psydi_mini_agent.py:14-19]().
- **Persona Loading**: The agent reads its personality and behavioral constraints from `backend/prompt.txt` [backend/psydi_mini_agent.py:21-22]().
- **Turn Constraints**: The maximum number of dialogue turns is capped at 5 [backend/psydi_mini_agent.py:24]().

### Sources:
- [backend/psydi_mini_agent.py:10-24]()
- [backend/prompt.txt:1-56]()

---

## 2. The Assessment Workflow (run loop)

The `run()` method implements the end-to-end execution logic. It transitions from an initial set of user posts to a dynamic Q&A session, concluding with a final MBTI update based on the user's "Self-Description".

### Workflow Diagram: Code Entity Flow
This diagram maps the high-level assessment steps to specific method calls within the `PsyDIMiniAgent` class.

```mermaid
graph TD
    Start["Start run()"] --> InitTable["init_table(init_post_list)"]
    InitTable --> ChooseSeed["choose_post_to_ask(init_post_list)"]
    ChooseSeed --> LoopStart{"Turn Count < max_turn?"}
    
    LoopStart -- Yes --> GetQ["get_question(answer)"]
    GetQ --> CheckTermination{"'自我描述' in response?"}
    
    CheckTermination -- No --> UserInput["input(question_shown)"]
    UserInput --> LoopStart
    
    CheckTermination -- Yes --> ExtractDesc["Extract Description"]
    LoopStart -- No --> UpdateFinal["update_table(description)"]
    ExtractDesc --> UpdateFinal
    UpdateFinal --> End["End run()"]

    subgraph "Internal State"
        self_table["self.table (MBTI Scores)"]
        self_history["self.history (Chat Context)"]
    end

    InitTable -.-> self_table
    GetQ -.-> self_history
    UpdateFinal -.-> self_table
```
Sources: [backend/psydi_mini_agent.py:69-97]()

### Key Orchestration Methods

| Method | Role | Implementation Detail |
|:---|:---|:---|
| `reset()` | Session Initialization | Clears history and injects the system prompt and initial greeting [backend/psydi_mini_agent.py:26-32](). |
| `init_table()` | Scoring Initialization | Calls `RewardModel.init_table` to generate initial MBTI distributions from input posts [backend/psydi_mini_agent.py:45-47](). |
| `choose_post_to_ask()` | Content Selection | Identifies the top 2 MBTI types from `self.table` and selects the most relevant post to start the conversation [backend/psydi_mini_agent.py:52-59](). |
| `get_question()` | Dialogue Generation | Appends user input to history and calls the LLM to generate the next MBTI-focused question [backend/psydi_mini_agent.py:34-43](). |
| `update_table()` | Result Refinement | Updates the MBTI score table using the final synthesized "Self-Description" [backend/psydi_mini_agent.py:61-67](). |

### Sources:
- [backend/psydi_mini_agent.py:26-67]()

---

## 3. Multi-Turn Dialogue Flow

The agent follows a specific dialogue structure defined in `backend/prompt.txt`. It acts as an "MBTI Cognitive Analysis Consultant" focusing on Jungian Cognitive Functions (Te, Ti, Fe, Fi, Se, Si, Ne, Ni) [backend/prompt.txt:11-13]().

### Dialogue Constraints
1.  **Iterative Refinement**: The agent must ask 2-4 questions, each building on the previous answer to explore deeper motivations [backend/prompt.txt:22-27]().
2.  **Structured Options**: Questions are presented with A/B/C/D options representing different cognitive styles [backend/prompt.txt:23-24]().
3.  **Termination Trigger**: The loop in `run()` terminates when the LLM outputs a string containing "自我描述" (Self-Description) [backend/psydi_mini_agent.py:82-85]().
4.  **Final Output**: The agent concludes by outputting the predicted MBTI type and a synthesized narrative of the user's cognitive preferences [backend/prompt.txt:50-55]().

### Sources:
- [backend/prompt.txt:20-28]()
- [backend/psydi_mini_agent.py:80-92]()

---

## 4. DEBUG Mode and FakeRewardModel

For development environments where the heavy `LlamaForSequenceClassification` model cannot be loaded, the agent supports a `DEBUG` mode.

- **Trigger**: Set environment variable `DEBUG=true` [backend/psydi_mini_agent.py:14]().
- **Behavior**: The agent instantiates `FakeRewardModel` instead of `RewardModel` [backend/psydi_mini_agent.py:17]().
- **Functionality**: The `FakeRewardModel` provides mock implementations of `init_table`, `update_table`, and `select_post`, allowing the `run()` loop to execute without actual inference hardware [backend/psydi_mini_agent.py:15-19]().

### Natural Language to Code Entity Mapping

This diagram illustrates how user-facing concepts (Natural Language Space) are mapped to the backend logic (Code Entity Space).

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPosts["User Social Media Posts"]
        MBTI_Consultant["MBTI Consultant Persona"]
        QuestionOptions["A/B/C/D Options"]
        FinalReport["MBTI Prediction & Narrative"]
    end

    subgraph "Code Entity Space"
        init_post_list["init_post_list (List[str])"]
        prompt_txt["prompt.txt (System Prompt)"]
        LLM_Call["LLMAPI.call()"]
        self_table["self.table (Dict[str, float])"]
        regex_desc["re.search('自我描述')"]
    end

    UserPosts --> init_post_list
    MBTI_Consultant --> prompt_txt
    QuestionOptions --> LLM_Call
    LLM_Call --> regex_desc
    regex_desc --> FinalReport
    init_post_list --> self_table
```

### Sources:
- [backend/psydi_mini_agent.py:12-24]()
- [backend/psydi_mini_agent.py:82-86]()
- [backend/prompt.txt:41-42]()

---

# Page: Reward Model and LLM Integration

# Reward Model and LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/llm.py](backend/llm.py)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/reward_model_inference.py](backend/reward_model_inference.py)

</details>



The Reward Model and LLM Integration layer forms the analytical core of the PsyDI backend. It is responsible for quantifying user personality traits based on natural language input and managing interactions with Large Language Models (LLMs) to generate dynamic assessment content.

## RewardModel Class

The `RewardModel` class [backend/reward_model_inference.py:30-32]() implements the scoring logic used to map user "posts" (social media content or music selections) to MBTI personality dimensions. It utilizes a specialized Llama-based architecture for sequence classification.

### Model Initialization and Configuration
The model loads a pre-trained weights from `OpenDILabCommunity/PsyDI-RM-v0.1-zh` [backend/reward_model_inference.py:62](). It is configured as a `LlamaForSequenceClassification` with 4 output labels, representing the four MBTI dichotomies (E/I, N/S, F/T, J/P) [backend/reward_model_inference.py:65-67]().

### Core Scoring Mechanisms

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `init_table` | Initializes the MBTI probability table for a set of posts. | Calculates raw rewards for each of the 16 MBTI types using a prompt-based approach [backend/reward_model_inference.py:80-108](). |
| `update_table` | Updates the current MBTI probability distribution based on new input. | Applies a weighted update function to blend existing scores with new rewards [backend/reward_model_inference.py:110-136](). |
| `update_function` | Determines the learning rate/weight for updates. | Uses a linear decay formula $y = kx + b$ to reduce the influence of new data as confidence in a personality type increases [backend/reward_model_inference.py:138-148](). |
| `select_post` | Chooses the most informative post to present to the user. | Calculates variance across MBTI dimensions to find posts that best differentiate between the top candidate types [backend/reward_model_inference.py:150-160](). |

### Probability Normalization
The model uses pre-calculated statistics (`value_stat`) for each MBTI type [backend/reward_model_inference.py:43-60](). Raw reward values are normalized using a Cumulative Distribution Function (CDF) to map them into a probability space [backend/reward_model_inference.py:98-99]().

**Sources:** [backend/reward_model_inference.py:30-160](), [backend/requirements.txt:5-9]()

---

## LLM Integration (LLMAPI)

The `LLMAPI` class provides a standardized interface for interacting with OpenAI-compatible inference servers. It is used by the orchestration layer to generate questions, analyze user traits, and produce the final personality report.

### Implementation Details
- **Client**: Uses the `openai` Python library [backend/llm.py:10]().
- **Response Format**: Enforces a `json_object` response format to ensure the orchestration logic can reliably parse the LLM's output [backend/llm.py:20]().
- **Configuration**: Parameters such as `max_tokens` (4096), `temperature` (0.7), and `top_p` (0.95) are tuned for a balance between creative analysis and structural consistency [backend/llm.py:19-22]().

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how the `LLMAPI` and `RewardModel` bridge the gap between user text and structured MBTI data.

**System Data Flow: Text to MBTI Scores**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPost["User Text (Post/Answer)"]
        LLMPrompt["MBTI Prompt Template"]
    end

    subgraph "Code Entity Space (backend/)"
        RM["RewardModel Class"]
        LLM["LLMAPI Class"]
        Llama["LlamaForSequenceClassification"]
        Table["type_table (Dict[str, float])"]
    end

    UserPost --> RM
    LLMPrompt --> RM
    RM -- "tokenizer.encode()" --> Llama
    Llama -- "raw_reward * t_label" --> RM
    RM -- "update_table()" --> Table
    
    UserPost --> LLM
    LLM -- "call()" --> OpenAI["OpenAI Client"]
    OpenAI -- "JSON Response" --> LLM
```
**Sources:** [backend/llm.py:7-28](), [backend/reward_model_inference.py:85-97](), [backend/reward_model_inference.py:113-125]()

---

## Debugging and Mocking

For development environments without GPU access or to save API costs, the system supports a `FakeRewardModel`.

### FakeRewardModel
This class mimics the interface of `RewardModel` but provides randomized or static data instead of performing inference.
- **Initialization**: Returns a default `type_table` where all 16 MBTI types are initialized to 50% probability.
- **Selection**: Randomly selects posts from the provided list rather than using the variance-based `select_post` logic.

**Logic Mapping: Real vs. Fake**
```mermaid
graph LR
    subgraph "MiniAgent Orchestration"
        Agent["PsyDIMiniAgent"]
    end

    subgraph "Inference Path"
        RM["RewardModel"]
        Torch["PyTorch/CUDA"]
    end

    subgraph "Debug Path"
        FRM["FakeRewardModel"]
        Rand["Random/Static Data"]
    end

    Agent -- "DEBUG=False" --> RM
    RM --> Torch
    Agent -- "DEBUG=True" --> FRM
    FRM --> Rand
```
**Sources:** [backend/psydi_mini_agent.py:20-40](), [backend/reward_model_inference.py:32-78]()

## Data Structures and Constants

The `RewardModel` maintains several internal mappings to translate between MBTI characters and numerical vectors.

| Mapping | Purpose | Values |
| :--- | :--- | :--- |
| `ei_dict` | Extraversion vs Introversion | `{'E': 1, 'I': -1}` |
| `ns_dict` | Intuition vs Sensing | `{'N': 1, 'S': -1}` |
| `ft_dict` | Feeling vs Thinking | `{'F': 1, 'T': -1}` |
| `jp_dict` | Judging vs Perceiving | `{'J': 1, 'P': -1}` |

These labels are converted into a `t_label` tensor [backend/reward_model_inference.py:87](), which is used to perform element-wise multiplication with the model's 4-label output, effectively "flipping" the reward sign based on the target MBTI type being evaluated.

**Sources:** [backend/reward_model_inference.py:33-41](), [backend/reward_model_inference.py:86-87]()

---

# Page: Authentication, Session, and Middleware

# Authentication, Session, and Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/auth/[...nextauth]/route.ts](app/api/auth/[...nextauth]/route.ts)
- [auth.ts](auth.ts)
- [components/header.tsx](components/header.tsx)
- [components/login-button.tsx](components/login-button.tsx)
- [components/theme-toggle.tsx](components/theme-toggle.tsx)
- [components/user-menu.tsx](components/user-menu.tsx)
- [middleware.ts](middleware.ts)

</details>



This section describes the mechanisms PsyDI uses to manage user identity and session state. The system primarily relies on a lightweight, cookie-based session management system rather than a full OAuth implementation, ensuring low friction for users during the personality assessment process.

## Session Management Logic

PsyDI implements a custom session handler in `auth.ts` that manages two primary pieces of state via browser cookies: a unique `userId` and a `turnCount` tracking the progress of the assessment.

### Key Session Functions

The system provides several asynchronous functions to interact with the session state:

| Function | File | Description |
| :--- | :--- | :--- |
| `auth(force)` | [auth.ts:18-31]() | Retrieves the current `userId`. If `force` is true or no cookie exists, it generates a new UUID and initializes `turnCount` to 0. |
| `setTurnCount(count)` | [auth.ts:33-42]() | Updates the `turnCount` cookie for the active user session. |
| `getTurnCount()` | [auth.ts:44-53]() | Retrieves the current assessment turn count from cookies. |
| `clear()` | [auth.ts:55-64]() | Deletes the `userId` cookie to reset the session. |

Sessions are configured with a hardcoded expiration time of 3 hours (`expireTime = 3 * 60 * 60 * 1000`) [auth.ts:16-16]().

### Authentication Data Flow

The following diagram illustrates how the `auth` function interacts with the Next.js `cookies` API to establish or retrieve a session.

**Diagram: Session Initialization Flow**
```mermaid
sequenceDiagram
    participant Client as "Client Browser"
    participant Auth as "auth.ts (auth function)"
    participant Cookies as "Next.js Cookies API"
    
    Client->>Auth: Request Session (force=false)
    Auth->>Cookies: has('userId')
    alt Cookie Exists
        Cookies-->>Auth: userId value
        Auth-->>Client: {user: {id: userId}}
    else No Cookie or force=true
        Auth->>Auth: uuidv4() [auth.ts:25]
        Auth->>Cookies: set('userId', newId) [auth.ts:26]
        Auth->>Cookies: set('turnCount', '0') [auth.ts:27]
        Auth-->>Client: {user: {id: newId}}
    end
```

**Sources:**
- [auth.ts:1-64]()

## Middleware and Routing

PsyDI utilizes Next.js Middleware to intercept requests and ensure session consistency. The middleware is a direct export of the `auth` function [middleware.ts:1-1]().

### Matcher Configuration
The middleware is configured to run on all routes except for internal Next.js assets, static files, and specific API routes [middleware.ts:3-5]().

```typescript
export const config = {
  matcher: ['/((?!api|_next/static|_next/image|favicon.ico|favicon-16x16.png|apple-touch-icon.png).*)']
}
```

### NextAuth Integration
While the core logic uses the custom `auth.ts`, the codebase includes a placeholder for NextAuth in `app/api/auth/[...nextauth]/route.ts` [app/api/auth/[...nextauth]/route.ts:1-2]() and UI components like `LoginButton` [components/login-button.tsx:15-42]() and `UserMenu` [components/user-menu.tsx:26-78](). Currently, the `Header` component uses a null-session placeholder [components/header.tsx:23-23](), suggesting that the system is designed to transition to a more robust OAuth-based system (e.g., GitHub login) in the future.

**Sources:**
- [middleware.ts:1-5]()
- [app/api/auth/[...nextauth]/route.ts:1-2]()
- [components/header.tsx:22-64]()
- [components/login-button.tsx:15-42]()

## State Persistence and UI Integration

The session state influences the rendering of the primary layout, specifically within the `Header` component.

### Header Session Logic
The `Header` component checks for the presence of a user session to determine whether to display the `Sidebar` (containing chat history) or a simple logo link [components/header.tsx:27-41]().

*   **If Session Exists**: Renders `<Sidebar>` and `<UserMenu>` [components/header.tsx:28-46]().
*   **If No Session**: Renders a `<Link>` to the home page with the PsyDI logo [components/header.tsx:38-41]().

### Entity Mapping: Session to UI
The following diagram maps the session entities defined in the code to the UI components that consume them.

**Diagram: Session Data to UI Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (auth.ts)"
        S["Session Interface"] --- SID["user.id (string)"]
        S --- STC["user.turnCount (number)"]
    end

    subgraph "UI Component Space"
        H["Header Component"]
        SL["SidebarList Component"]
        UM["UserMenu Component"]
    end

    SID -->|passed as prop| SL
    SID -->|determines visibility| H
    S -->|passed as prop| UM
    STC -->|tracked via| AC["app/api/chat"]
```

**Sources:**
- [auth.ts:8-14]()
- [components/header.tsx:22-49]()
- [components/sidebar-list.tsx:31-31]() (referenced in header)
- [components/user-menu.tsx:17-19]()

## Infrastructure and KV Usage

While the immediate turn count is stored in cookies for rapid access during the chat loop [auth.ts:38-38](), persistent state such as chat history and music metadata is managed via external storage.

1.  **Vercel KV**: Used for persisting chat objects and caching music search results (e.g., in `lib/neteasecloud.ts`).
2.  **Cookie Persistence**: The `userId` acts as the primary key for looking up data in Vercel KV, bridging the ephemeral cookie-based session with persistent server-side storage.

**Sources:**
- [auth.ts:26-27]()
- [components/header.tsx:34-34]() (via `clearChats` action)

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/music_search/route.ts](app/api/music_search/route.ts)
- [app/baidu_translate.js](app/baidu_translate.js)
- [app/md5.js](app/md5.js)
- [lib/neteasecloud.ts](lib/neteasecloud.ts)

</details>



PsyDI leverages third-party services to enrich the psychological assessment experience through multimedia content and multi-language support. These integrations allow the system to map user musical preferences to psychological profiles and provide a localized interface for global users.

## Music Search and Metadata Enrichment

PsyDI integrates with Netease Cloud Music to facilitate the "Music Preference" phase of the assessment. This integration is handled by the `NeteaseCloud` class [lib/neteasecloud.ts:1-1](). The system uses this service not only for basic keyword searching but also to retrieve deep metadata—such as BPM, musical style, and genre tags—which are utilized by the underlying AI models to refine the user's personality portrait.

The integration is exposed to the frontend via a dedicated API route `GET /api/music_search` [app/api/music_search/route.ts:5-13](), which proxies requests through the `PsyDI` agent's music search capabilities.

### Music Integration Data Flow

The following diagram illustrates how the `NeteaseCloud` utility bridges the gap between raw user input and the structured metadata used by the assessment engine.

**Music Metadata Retrieval Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Search String (e.g., 'Happy Song')"]
    end

    subgraph "Code Entity Space (lib/neteasecloud.ts)"
        NC_Class["NeteaseCloud Class"]
        searchMusic["searchMusic(keywords)"]
        getSongInfo["getSongInfo(songID)"]
    end

    subgraph "External Service"
        NeteaseAPI["Netease Cloud API"]
    end

    UserQuery --> searchMusic
    searchMusic -->|"POST /search"| NeteaseAPI
    NeteaseAPI -->|"songID, artistName"| getSongInfo
    getSongInfo -->|"POST /song/wiki/summary"| NeteaseAPI
    NeteaseAPI -->|"BPM, Style, Tags"| Result["Enriched Metadata Object"]
```

For details, see [NeteaseCloud Music Integration](#6.1).

**Sources:**
- [lib/neteasecloud.ts:1-128]()
- [app/api/music_search/route.ts:5-13]()

## Translation and Localization

To support a global audience, PsyDI implements a translation pipeline using the Baidu Translate API. This is primarily managed by the `baiduTranslate` function [app/baidu_translate.js:3-3](). The system performs real-time translation of generated content, ensuring that psychological insights and chat interactions are accessible in both Chinese and English.

The translation logic includes a custom `MD5` implementation [app/md5.js:1-1]() required for API request signing and a delay mechanism [app/baidu_translate.js:5-7]() to comply with external rate limits.

### Translation Architecture

The system distinguishes between UI-level localization and dynamic content translation. While static UI elements are handled via standard i18n configurations, dynamic AI responses are processed through the `baiduTranslate` utility.

**Translation Request Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        SourceText["AI Generated Content (Markdown)"]
        TargetText["Translated Response"]
    end

    subgraph "Code Entity Space"
        baiduTranslate["baiduTranslate(text, from, to)"]
        singleTranslate["singleTranslate(item)"]
        MD5_Func["MD5(appid + text + salt + key)"]
    end

    subgraph "External Provider"
        BaiduAPI["Baidu Fanyi API"]
    end

    SourceText --> baiduTranslate
    baiduTranslate --> singleTranslate
    singleTranslate --> MD5_Func
    MD5_Func -->|"sign"| singleTranslate
    singleTranslate -->|"GET /api/trans/vip/translate"| BaiduAPI
    BaiduAPI --> TargetText
```

For details, see [Translation and Localization](#6.2).

**Sources:**
- [app/baidu_translate.js:3-53]()
- [app/md5.js:1-123]()

## Integration Summary Table

| Service | Purpose | Primary Code Entity | Environment Keys |
| :--- | :--- | :--- | :--- |
| **Netease Cloud Music** | Music search & psychological metadata (BPM, Style) | `NeteaseCloud` [lib/neteasecloud.ts:1-1]() | `NETEASE_SERVICE_URL`, `NETEASE_PHONE` |
| **Baidu Translate** | Real-time content localization | `baiduTranslate` [app/baidu_translate.js:3-3]() | `BAIDU_TRANSLATE_APPID`, `BAIDU_TRANSLATE_KEY` |
| **Vercel KV** | Caching music results & session state | `kv` (standard lib) | `KV_URL`, `KV_REST_API_TOKEN` |

**Sources:**
- [lib/neteasecloud.ts:5-14]()
- [app/baidu_translate.js:27-28]()

---

# Page: NeteaseCloud Music Integration

# NeteaseCloud Music Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/music_search/route.ts](app/api/music_search/route.ts)
- [lib/neteasecloud.ts](lib/neteasecloud.ts)

</details>



The NeteaseCloud music integration provides the PsyDI system with the ability to retrieve and analyze musical preferences during the assessment process. By leveraging the NeteaseCloud Music API, the system enriches raw user search queries with detailed metadata such as BPM, genre styles, and tags, which are subsequently used by the AI agent to refine personality assessments.

## NeteaseCloud Class Implementation

The `NeteaseCloud` class, defined in `lib/neteasecloud.ts`, serves as the primary interface for interacting with the Netease Music service. It handles authentication and encapsulates the logic for searching tracks and fetching granular song attributes.

### Authentication and Initialization
The class utilizes a singleton-like initialization pattern where the constructor triggers a `login()` method [lib/neteasecloud.ts:4-8]().
*   **Service URL**: Configured via the `NETEASE_SERVICE_URL` environment variable [lib/neteasecloud.ts:5]().
*   **Credentials**: Uses `NETEASE_PHONE` and `NETEASE_PASSWORD` to authenticate via the `/login/cellphone` endpoint [lib/neteasecloud.ts:14-25]().
*   **Cookie Management**: Stores the returned session cookie in `this.utilsCookie` for subsequent requests [lib/neteasecloud.ts:24]().

### Core Methods

| Method | Purpose | Key Data Points |
| :--- | :--- | :--- |
| `searchMusic` | Performs a basic keyword search for songs. | `songID`, `songName`, `artistName`, `albumName` [lib/neteasecloud.ts:44-47]() |
| `searchMusicWithDetails` | Searches and filters results based on a "Song - Artist - Album" string format. | Matches `artistName` and `albumName` from split keywords [lib/neteasecloud.ts:58-78]() |
| `getSongInfo` | Fetches deep metadata for a specific song ID using the wiki summary endpoint. | `style`, `tags`, `language`, `bpm`, `imageUrl` [lib/neteasecloud.ts:105-109]() |

**Sources:** [lib/neteasecloud.ts:1-128]()

## Data Flow: Music Search to Metadata Enrichment

The following diagram illustrates how a user's search query travels from the frontend API route through the `NeteaseCloud` service to the final metadata enrichment used for personality scoring.

### Music Search Logic Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["/api/music_search (GET)"] --> B["PsyDI.searchMusic(q)"]
        B --> C["NeteaseCloud.searchMusic(q)"]
        C --> D["NeteaseCloud.getSongInfo(id)"]
    end

    subgraph "External Service"
        C -- "POST /search" --> E["Netease API"]
        D -- "POST /song/wiki/summary" --> E
    end

    subgraph "Metadata Enrichment"
        D --> F["BPM / Style / Tags"]
    end
```
**Sources:** [app/api/music_search/route.ts:5-12](), [lib/neteasecloud.ts:30-55](), [lib/neteasecloud.ts:88-112]()

## API Route: /api/music_search

The system exposes a GET endpoint at `/api/music_search` to handle frontend autocomplete and search requests.

1.  **Request Handling**: Extracts the query parameter `q` from the `NextRequest` [app/api/music_search/route.ts:5-7]().
2.  **Agent Interaction**: Retrieves the current agent instance via `getPsyDIAgent()` and delegates the search to the agent [app/api/music_search/route.ts:8-10]().
3.  **Response**: Returns a JSON array of search results to the frontend [app/api/music_search/route.ts:12]().

**Sources:** [app/api/music_search/route.ts:1-14]()

## Metadata Enrichment and Attributes

When `getSongInfo` is called, it queries the Netease "Wiki Summary" block to extract structured data that describes the musical characteristics of a track. This data is critical for the "Phase 1" music assessment in PsyDI.

### Extracted Metadata Fields
The method parses the `blocks` and `creatives` arrays from the Netease API response [lib/neteasecloud.ts:98-100]():

*   **Style**: The primary musical genre (e.g., "Pop", "Rock") [lib/neteasecloud.ts:105]().
*   **Tags**: Sub-genres or descriptive labels (e.g., "Melancholic", "Energetic") [lib/neteasecloud.ts:106]().
*   **BPM**: Beats per minute, used to determine the physiological energy of the music [lib/neteasecloud.ts:108]().
*   **Language**: The lyrical language of the track [lib/neteasecloud.ts:107]().

### Entity Mapping: NeteaseCloud to PsyDI Agent
```mermaid
graph LR
    subgraph "lib/neteasecloud.ts"
        NC["class NeteaseCloud"]
        NC_S["searchMusic()"]
        NC_G["getSongInfo()"]
    end

    subgraph "app/psydi.ts"
        PA["class PsyDI"]
        PA_M["searchMusic()"]
    end

    subgraph "app/api/music_search/route.ts"
        R["GET handler"]
    end

    R --> PA_M
    PA_M --> NC_S
    PA_M -.-> NC_G
```
**Sources:** [lib/neteasecloud.ts:1-128](), [app/api/music_search/route.ts:1-14]()

## Caching and Performance
While the `NeteaseCloud` class itself focuses on data retrieval, the `PsyDI` agent layer (described in Section 2) utilizes Vercel KV to cache results. This prevents redundant API calls to the Netease service for frequently searched songs and ensures that metadata like `BPM` and `style` are persisted across user sessions.

**Sources:** [lib/neteasecloud.ts:88-112]()

---

# Page: Translation and Localization

# Translation and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/baidu_translate.js](app/baidu_translate.js)
- [app/md5.js](app/md5.js)
- [assets/viktor.png](assets/viktor.png)
- [next.config.js](next.config.js)

</details>



This page documents the translation infrastructure and localization strategies used in PsyDI. The system employs a hybrid approach: static localization via Next.js i18n configuration and dynamic content translation using the Baidu Translate API.

## System Overview

PsyDI supports multi-language operation (primarily Chinese and English). Localization is handled at three levels:
1.  **Framework Level**: Next.js `i18n` configuration for routing and locale detection [next.config.js:3-7]().
2.  **Environment Level**: Global language defaults set via `NEXT_PUBLIC_PSYDI_LANG` [.env.example:2-2]().
3.  **Content Level**: Dynamic translation of AI-generated chat messages and assessment results using the Baidu Translate service [app/baidu_translate.js:3-3]().

## Baidu Translate Integration

Dynamic translation is implemented in `app/baidu_translate.js`. This module provides the capability to translate multi-line text while preserving specific formatting such as Markdown headers and image syntax.

### Key Functions

| Function | Purpose |
| :--- | :--- |
| `baiduTranslate` | Orchestrates the translation of multi-line strings. It splits text by newlines and applies logic to skip translation for Markdown assets [app/baidu_translate.js:3-24](). |
| `singleTranslate` | Handles the low-level API request to Baidu. It manages authentication (AppID/Key), signing, and fetching [app/baidu_translate.js:26-53](). |
| `MD5` | A utility function used to generate the security signature required by Baidu's API [app/md5.js:1-1](). |

### Translation Logic and Data Flow

The `baiduTranslate` function implements a specific filter to ensure Markdown structure remains intact:
*   Lines starting with `![alt text]` (images) are skipped [app/baidu_translate.js:13-14]().
*   Lines starting with `#` (headers) are skipped [app/baidu_translate.js:15-16]().
*   Empty lines are preserved [app/baidu_translate.js:11-12]().
*   A 200ms delay is introduced between calls to `singleTranslate` to comply with API rate limits [app/baidu_translate.js:18-18]().

### Signature Generation
The `singleTranslate` function generates a signature by concatenating `appid + text + salt + key` and passing it through the `MD5` utility [app/baidu_translate.js:30-30]().

**Sources:**
- [app/baidu_translate.js:1-53]()
- [app/md5.js:1-186]()

## Code Entity Space to Translation Flow

The following diagram illustrates how the translation module interacts with external services and internal utilities.

**Diagram: Translation Request Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["Raw AI Response (ZH/EN)"]
        OutputText["Translated Content"]
    end

    subgraph "Code Entity Space (app/)"
        BT["baidu_translate.js: baiduTranslate()"]
        ST["baidu_translate.js: singleTranslate()"]
        MD5["md5.js: MD5()"]
    end

    subgraph "External Services"
        BaiduAPI["api.fanyi.baidu.com"]
    end

    InputText --> BT
    BT -- "Split by \n" --> ST
    ST -- "Generate Sign" --> MD5
    ST -- "HTTP GET (appid, q, salt, sign)" --> BaiduAPI
    BaiduAPI -- "JSON Response" --> ST
    ST --> BT
    BT -- "Join with \n" --> OutputText
```
**Sources:**
- [app/baidu_translate.js:3-53]()
- [app/md5.js:1-30]()

## Internationalization (i18n) Configuration

The project uses the built-in Next.js i18n support.

### next.config.js
The configuration defines the supported locales and the default behavior:
*   **Locales**: `zh` (Chinese) and `en` (English) [next.config.js:4-4]().
*   **Default Locale**: `zh` [next.config.js:5-5]().
*   **Locale Detection**: Disabled (`false`), meaning the system relies on explicit pathnames or environment variables rather than browser headers [next.config.js:6-6]().

### Environment Variables
The `NEXT_PUBLIC_PSYDI_LANG` variable in `.env` acts as the primary toggle for the frontend components to determine which language assets to load or which API parameters to send to the backend [.env.example:2-2]().

**Sources:**
- [next.config.js:1-7]()
- [.env.example:1-2]()

## Component-Level Localization

The localization state flows from the environment configuration down to individual UI components.

**Diagram: Localization Data Flow**
```mermaid
graph TD
    ENV["ENV: NEXT_PUBLIC_PSYDI_LANG"] --> Config["next.config.js: i18n"]
    Config --> Components["Frontend Components"]
    
    subgraph "Localization Application"
        Components -- "Phase 1/2/3 Titles" --> UI["Chat UI"]
        Components -- "MBTI Descriptions" --> Result["FinalResult Component"]
        Components -- "Baidu API Params" --> BT["baiduTranslate(from, to)"]
    end
```

### Application across Components
*   **Asset URLs**: Static assets like the Blob Tree image or MBTI option labels are configured via environment variables, allowing for language-specific image hosting if necessary [.env.example:3-5]().
*   **Chat Pipeline**: During the chat session, the `baiduTranslate` function is typically invoked within the API routes (e.g., `api/chat`) to translate the AI's "Natural Language" reasoning or questions before they reach the user interface.

**Sources:**
- [.env.example:2-5]()
- [next.config.js:3-7]()
- [app/baidu_translate.js:3-3]()

---

# Page: Infrastructure and Tooling

# Infrastructure and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/viktor.png](assets/viktor.png)
- [lib/utils.ts](lib/utils.ts)
- [next.config.js](next.config.js)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The PsyDI project utilizes a modern web stack centered around **Next.js 13.5** and **TypeScript**, supported by a robust set of build tools and shared utilities. The infrastructure is designed to handle multimodal AI interactions, real-time streaming, and persistent session management while maintaining a clean, maintainable codebase.

### Build System and Environment

The project uses `pnpm` as its package manager [package.json:79]() and relies on a suite of scripts for development, quality assurance, and production deployment. The build pipeline integrates TypeScript for static type checking, ESLint for code quality, and Prettier for consistent formatting.

| Tool | Purpose | Key Config File |
| :--- | :--- | :--- |
| **Next.js** | React framework for SSR and API routes | `next.config.js` |
| **Tailwind CSS** | Utility-first CSS framework | `tailwind.config.js` |
| **TypeScript** | Static typing | `tsconfig.json` |
| **PostCSS** | CSS transformation (Autoprefixer) | `postcss.config.js` |

For details on the build pipeline and environment variables, see [Project Configuration and Build](#7.1).

### Infrastructure Architecture

The following diagram illustrates how the build tools and infrastructure components bridge the gap between source code and the runtime environment.

**Infrastructure to Runtime Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        PC["package.json"]
        NC["next.config.js"]
        LU["lib/utils.ts"]
        LT["lib/types.ts"]
    end

    subgraph "Natural Language Space"
        DEV["Development Server"]
        PROD["Production Build"]
        UTIL["Shared Utilities"]
        INT["External Integrations"]
    end

    PC -- "pnpm dev" --> DEV
    PC -- "pnpm build" --> PROD
    NC -- "Configures i18n/Images" --> PROD
    LU -- "Provides cn(), nanoid()" --> UTIL
    LT -- "Defines Chat/Message Types" --> UTIL
    PROD -- "Deploys to Vercel" --> INT
```
Sources: [package.json:5-15](), [next.config.js:1-23](), [lib/utils.ts:1-12]()

### Shared Utilities and Hooks

The `lib/` directory contains the core logic for shared operations used across both client and server components. These utilities standardize data fetching, string manipulation, and UI-related logic.

*   **`cn`**: A utility combining `clsx` and `tailwind-merge` to handle conditional CSS classes [lib/utils.ts:5-7]().
*   **`nanoid`**: Generates unique 7-character identifiers for sessions and messages [lib/utils.ts:9-12]().
*   **`fetcher`**: A standardized wrapper around the Fetch API for consistent error handling [lib/utils.ts:14-34]().
*   **Custom Hooks**: React hooks located in `hooks/` manage specific behaviors like scroll positioning (`use-at-bottom`), clipboard interactions (`use-copy-to-clipboard`), and local storage persistence.

For details on these utilities and the full list of custom hooks, see [Shared Utilities and Hooks](#7.2).

### Dependency Landscape

PsyDI integrates several high-level libraries to support its AI-driven personality assessment features.

**Core Dependency Relationships**
```mermaid
graph LR
    subgraph "UI & Styling"
        RADIX["@radix-ui"]
        MUI["@mui/material"]
        TW["tailwindcss"]
    end

    subgraph "AI & Data"
        AI["ai (Vercel SDK)"]
        ECH["echarts"]
        VKV["@vercel/kv"]
    end

    subgraph "Framework Core"
        NEXT["Next.js 13.5"]
        REACT["React 18.2"]
    end

    NEXT --> AI
    NEXT --> VKV
    REACT --> RADIX
    REACT --> MUI
    REACT --> ECH
    NEXT --> TW
```
Sources: [package.json:16-58](), [pnpm-lock.yaml:7-134]()

### Child Pages

*   **[Project Configuration and Build](#7.1)**: Detailed documentation of `package.json` scripts, Next.js configuration (including `i18n` and `serverActions`), and the CSS/Linting toolchain [next.config.js:1-23]().
*   **[Shared Utilities and Hooks](#7.2)**: Comprehensive guide to `lib/utils.ts`, `lib/types.ts`, and the library of custom React hooks used for UI state management.

Sources: [package.json:1-80](), [next.config.js:1-23](), [lib/utils.ts:1-44]()

---

# Page: Project Configuration and Build

# Project Configuration and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [LICENSE](LICENSE)
- [app/actions.ts](app/actions.ts)
- [app/globals.css](app/globals.css)
- [assets/viktor.png](assets/viktor.png)
- [next.config.js](next.config.js)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [postcss.config.js](postcss.config.js)
- [prettier.config.cjs](prettier.config.cjs)
- [tailwind.config.js](tailwind.config.js)
- [tsconfig.json](tsconfig.json)

</details>



This page documents the infrastructure, build pipeline, and configuration settings for the PsyDI project. The system is built on Next.js 13.5 and utilizes a modern TypeScript-based toolchain for styling, linting, and deployment.

## Build Scripts and Lifecycle

The project lifecycle is managed through standard `pnpm` scripts defined in the root configuration. These scripts handle development, production builds, and code quality enforcement.

| Script | Command | Purpose |
| :--- | :--- | :--- |
| `dev` | `next dev` | Starts the Next.js development server with hot module replacement [package.json:6-6](). |
| `build` | `next build` | Compiles the application for production deployment [package.json:7-7](). |
| `start` | `next start` | Runs the compiled production build [package.json:8-8](). |
| `lint` | `next lint` | Executes ESLint to check for code quality and Next.js best practices [package.json:9-9](). |
| `type-check` | `tsc --noEmit` | Validates TypeScript types across the codebase without generating output files [package.json:12-12](). |
| `format:write` | `prettier --write ...` | Automatically formats TypeScript and Markdown files in `app`, `lib`, and `components` [package.json:13-13](). |

**Sources:** [package.json:5-15]()

## Next.js Configuration

The `next.config.js` file configures the framework's behavior, including internationalization (i18n), experimental features, and image optimization.

### Key Configurations
*   **Internationalization**: Supports `zh` (default) and `en` locales. Automatic locale detection is disabled to maintain manual control over the language state [next.config.js:3-7]().
*   **Server Actions**: Enabled via `experimental.serverActions: true`, allowing the use of the `use server` directive for backend logic like database mutations in `app/actions.ts` [next.config.js:9-11](), [app/actions.ts:1-1]().
*   **Image Security**: Restricts remote image loading to `avatars.githubusercontent.com` to prevent unauthorized content injection [next.config.js:12-21]().
*   **Strict Mode**: React Strict Mode is explicitly set to `false` in the final export to prevent double-invocation of effects in development, which can interfere with the turn-based state machine [next.config.js:22-22]().

**Sources:** [next.config.js:1-23](), [app/actions.ts:1-10]()

## Styling and Post-Processing

PsyDI uses Tailwind CSS for utility-first styling, integrated via PostCSS.

### Tailwind CSS Configuration
The `tailwind.config.js` file defines the design system, including custom animations for the chat interface and color variables mapped to HSL values defined in `app/globals.css` [tailwind.config.js:19-53]().

*   **Dark Mode**: Strategy is set to `class`, allowing the `next-themes` provider to toggle the `.dark` class on the HTML root [tailwind.config.js:5-5]().
*   **Custom Animations**: Includes `slide-from-left` and `slide-to-left` for sidebar transitions, and `accordion` animations for UI components [tailwind.config.js:59-92]().
*   **Plugins**: Integrates `@tailwindcss/typography` for markdown rendering and `tailwindcss-animate` for Radix UI transitions [tailwind.config.js:95-95]().

### CSS Variables Pipeline
The following diagram illustrates how CSS variables flow from definition to usage in the UI components.

**Design System Data Flow**
```mermaid
graph TD
    subgraph "CSS Definition"
        A["app/globals.css"] -- "Defines HSL variables" --> B[":root / .dark"]
    end

    subgraph "Tailwind Mapping"
        C["tailwind.config.js"] -- "Maps variables to theme keys" --> D["extend.colors"]
    end

    subgraph "Component Usage"
        E["components/ui/*.tsx"] -- "Uses utility classes" --> F["bg-primary / text-foreground"]
    end

    A --> C
    D --> E
```

**Sources:** [tailwind.config.js:4-96](), [app/globals.css:1-78](), [postcss.config.js:1-6]()

## TypeScript and Code Quality

### TypeScript Configuration
The `tsconfig.json` specifies a strict type-checking environment.
*   **Path Aliases**: Uses `@/*` to map to the root directory, simplifying imports [tsconfig.json:17-19]().
*   **Module Resolution**: Set to `node` with `esnext` modules to support modern ESM syntax used by Next.js [tsconfig.json:11-12]().
*   **Strict Mode**: `strict: true` and `strictNullChecks: true` are enabled to ensure type safety [tsconfig.json:6-6](), [tsconfig.json:25-25]().

### Linting and Formatting
*   **ESLint**: Extends `next/core-web-vitals` and includes `plugin:tailwindcss/recommended` to ensure utility classes are used consistently [eslintrc.json:4-8]().
*   **Prettier**: Configured in `prettier.config.cjs` with a specific `importOrder` to maintain clean file headers. It groups React, Next.js, third-party modules, and internal aliases (`@/lib`, `@/components`, etc.) [prettier.config.cjs:10-27]().

**Sources:** [tsconfig.json:1-35](), [.eslintrc.json:1-26](), [prettier.config.cjs:1-34]()

## Dependency Management

The project uses `pnpm` (version 8.6.3) for package management [package.json:79-79]().

### Core Dependencies
The system relies on several key libraries for its functionality:
*   **AI/LLM**: `ai` (Vercel AI SDK) for streaming responses [package.json:34-34]().
*   **Storage**: `@vercel/kv` for session and chat history persistence [package.json:31-31]().
*   **UI Primitives**: Radix UI (via `@radix-ui/*`) for accessible components like dialogs and dropdowns [package.json:21-29]().
*   **Visualization**: `echarts` for rendering the MBTI personality trait bars [package.json:37-37]().

### Build Infrastructure Diagram
The following diagram bridges the project's configuration files to the functional entities they control.

**Configuration to Entity Mapping**
```mermaid
graph LR
    subgraph "Configuration Files"
        TC["tsconfig.json"]
        NC["next.config.js"]
        PC["package.json"]
        TW["tailwind.config.js"]
    end

    subgraph "System Entities"
        TYP["TypeScript Compiler (tsc)"]
        NXS["Next.js Runtime"]
        PNS["pnpm Script Runner"]
        TWC["Tailwind Engine"]
    end

    TC -- "Controls" --> TYP
    NC -- "Configures" --> NXS
    PC -- "Defines" --> PNS
    TW -- "Feeds" --> TWC

    subgraph "Output"
        PNS -- "Invokes" --> TYP
        PNS -- "Triggers" --> NXS
        NXS -- "Uses" --> TWC
    end
```

**Sources:** [package.json:16-78](), [pnpm-lock.yaml:1-134]()

---

# Page: Shared Utilities and Hooks

# Shared Utilities and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [components/chat-message-actions.tsx](components/chat-message-actions.tsx)
- [components/tailwind-indicator.tsx](components/tailwind-indicator.tsx)
- [lib/analytics.ts](lib/analytics.ts)
- [lib/fonts.ts](lib/fonts.ts)
- [lib/hooks/use-at-bottom.tsx](lib/hooks/use-at-bottom.tsx)
- [lib/hooks/use-copy-to-clipboard.tsx](lib/hooks/use-copy-to-clipboard.tsx)
- [lib/hooks/use-enter-submit.tsx](lib/hooks/use-enter-submit.tsx)
- [lib/hooks/use-local-storage.ts](lib/hooks/use-local-storage.ts)
- [lib/hooks/use-thumb.tsx](lib/hooks/use-thumb.tsx)
- [lib/types.ts](lib/types.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



This page documents the foundational utilities, type definitions, and custom React hooks used across the PsyDI codebase. These shared resources provide standardized methods for DOM manipulation, data fetching, state persistence, and user interaction patterns.

## Utility Functions

The `lib/utils.ts` file contains core helper functions used for styling, ID generation, and network requests.

### Style Merging (`cn`)
The `cn` function is a wrapper around `clsx` and `tailwind-merge`. It allows for conditional class name application while ensuring that Tailwind CSS utility classes are merged correctly without conflicts [lib/utils.ts:5-7]().

### Random ID Generation (`nanoid`)
PsyDI uses a custom `nanoid` configuration to generate 7-character alphanumeric strings. These are typically used for session IDs or message identifiers [lib/utils.ts:9-12]().

### Data Fetching (`fetcher`)
The `fetcher` is a standardized wrapper for the native `fetch` API. It includes built-in error handling that parses JSON error responses and throws an `Error` object containing the HTTP status and message [lib/utils.ts:14-34]().

### Date Formatting (`formatDate`)
A utility to convert various date formats into a human-readable string (e.g., "January 1, 2024") using the `en-US` locale [lib/utils.ts:36-43]().

**Sources:**
- [lib/utils.ts:1-44]()

---

## Core Type Definitions

Centralized types ensure consistency between the frontend components and the backend API responses.

| Type | Description | Properties |
| :--- | :--- | :--- |
| `Chat` | Represents a full conversation session. | `id`, `title`, `createdAt`, `userId`, `path`, `messages`, `sharePath` [lib/types.ts:3-11]() |
| `ServerActionResult` | A generic wrapper for Next.js Server Actions. | Returns either the `Result` type or an object with an `error` string [lib/types.ts:13-18]() |

**Sources:**
- [lib/types.ts:1-19]()

---

## Custom React Hooks

PsyDI utilizes several custom hooks to manage UI behavior and browser APIs.

### Interaction Hooks

#### `useEnterSubmit`
Facilitates "Enter to Submit" behavior in text areas while allowing "Shift+Enter" for new lines. It returns a `formRef` to be attached to the parent form and an `onKeyDown` handler [lib/hooks/use-enter-submit.tsx:3-23]().

#### `useAtBottom`
Monitors the window scroll position to determine if the user has reached the bottom of the page (within a configurable offset). This is primarily used for auto-scrolling logic in the chat interface [lib/hooks/use-at-bottom.tsx:3-23]().

### State and Persistence Hooks

#### `useLocalStorage`
Provides a stateful interface synchronized with `window.localStorage`. It handles JSON serialization and de-serialization automatically [lib/hooks/use-local-storage.ts:3-24]().

#### `useCopyToClipboard`
Wraps the `navigator.clipboard` API. It provides an `isCopied` state that resets after a specified timeout (default 2000ms), allowing for temporary "Success" UI feedback [lib/hooks/use-copy-to-clipboard.tsx:9-33]().

#### `useSetThumb`
A simple hook to track "thumb up" (like) status for agent messages. It provides `isThumbed` state and a `setThumb` setter [lib/hooks/use-thumb.tsx:9-20]().

**Sources:**
- [lib/hooks/use-enter-submit.tsx:1-24]()
- [lib/hooks/use-at-bottom.tsx:1-24]()
- [lib/hooks/use-local-storage.ts:1-25]()
- [lib/hooks/use-copy-to-clipboard.tsx:1-34]()
- [lib/hooks/use-thumb.tsx:1-21]()

---

## Infrastructure: Analytics, Fonts, and Indicators

### Analytics Integration
The `initAnalytics` function in `lib/analytics.ts` provides a `track` method to send telemetry data to Vercel Web Analytics. It captures headers such as `referer`, `user-agent`, and `x-forwarded-for` to populate event metadata [lib/analytics.ts:4-62]().

### Typography
Fonts are configured using `next/font/google` to optimize loading and prevent Layout Shift.
- **Sans-serif**: Inter (`--font-sans`) [lib/fonts.ts:3-6]()
- **Monospace**: JetBrains Mono (`--font-mono`) [lib/fonts.ts:8-11]()

### Tailwind Indicator
The `TailwindIndicator` component is a development tool that renders a small badge in the bottom-left corner showing the current responsive breakpoint (xs, sm, md, lg, xl, 2xl). It is automatically disabled in production environments [components/tailwind-indicator.tsx:1-15]().

**Sources:**
- [lib/analytics.ts:1-63]()
- [lib/fonts.ts:1-12]()
- [components/tailwind-indicator.tsx:1-16]()

---

## Implementation Diagrams

### Logic Flow: Message Actions and Hooks
This diagram illustrates how the `ChatMessageActions` component utilizes shared hooks to interact with browser APIs and local state.

**Entity Mapping: Component to Hooks**
```mermaid
graph TD
    subgraph "Component Space"
        CMA["ChatMessageActions"]
    end

    subgraph "Hook Space (lib/hooks/)"
        UCTC["useCopyToClipboard"]
        UST["useSetThumb"]
    end

    subgraph "Browser API Space"
        CLIP["navigator.clipboard"]
        TIMER["setTimeout"]
    end

    CMA -- "calls" --> UCTC
    CMA -- "calls" --> UST
    UCTC -- "writes to" --> CLIP
    UCTC -- "triggers" --> TIMER
    UST -- "updates" --> IS_T["isThumbed State"]
    
    style CMA stroke-width:2px
    style UCTC stroke-dasharray: 5 5
    style UST stroke-dasharray: 5 5
```
**Sources:**
- [components/chat-message-actions.tsx:18-59]()
- [lib/hooks/use-copy-to-clipboard.tsx:14-30]()
- [lib/hooks/use-thumb.tsx:14-17]()

### Data Flow: Analytics Tracking
This diagram shows the relationship between the `initAnalytics` utility and the Vercel Insights endpoint.

**Natural Language to Code Entity Space**
```mermaid
sequenceDiagram
    participant App as "Frontend Component"
    participant Util as "initAnalytics (lib/analytics.ts)"
    participant Fetch as "Native fetch()"
    participant Vercel as "Vercel Insights API"

    App->>Util: track("event_name", data)
    Util->>Util: Extract headers (referer, user-agent)
    Util->>Util: Construct Body (ts, en, ed)
    Util->>Fetch: POST /_vercel/insights/event
    Fetch->>Vercel: Send JSON payload
    Note over Util, Vercel: Includes x-va-server: 1 header
```
**Sources:**
- [lib/analytics.ts:14-49]()
- [lib/analytics.ts:24-35]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [app/api/music_search/route.ts](app/api/music_search/route.ts)
- [app/mbti-explanation.ts](app/mbti-explanation.ts)
- [app/psydi.ts](app/psydi.ts)
- [assets/banner.png](assets/banner.png)
- [backend/psydi_mini_agent.py](backend/psydi_mini_agent.py)
- [backend/reward_model_inference.py](backend/reward_model_inference.py)
- [components/chat-list.tsx](components/chat-list.tsx)
- [components/chat-panel.tsx](components/chat-panel.tsx)
- [components/footer.tsx](components/footer.tsx)
- [lib/neteasecloud.ts](lib/neteasecloud.ts)

</details>



This glossary defines the core domain concepts, technical jargon, and codebase-specific terms used throughout the PsyDI project. It serves as a reference for onboarding engineers to understand the mathematical models, psychological frameworks, and architectural components.

## 1. Core Psychological & Domain Concepts

### MBTI (Myers-Briggs Type Indicator)
A personality framework used as the primary output of the system. The codebase tracks 16 personality types (e.g., `INTJ`, `ENFP`) by calculating probabilities for four dichotomies: Extraversion/Introversion (E/I), Sensing/Intuition (S/N), Thinking/Feeling (T/F), and Judging/Perceiving (J/P) [backend/reward_model_inference.py:33-41]().

### Score Model (Reward Model)
A specialized LLM (based on Llama) fine-tuned for sequence classification. Instead of generating text, it outputs numerical values (logits) representing the likelihood of a text snippet belonging to specific MBTI dimensions [backend/reward_model_inference.py:65-74](). It is used to evaluate user inputs and update the `type_table`.

### MBTI Type Table (`type_table`)
A dictionary mapping each of the 16 MBTI types to a probability score (0-100).
- **Initialization**: Scores are initialized between 20 and 50 based on the first multimodal inputs [backend/reward_model_inference.py:105-108]().
- **Update Loop**: As the conversation progresses, scores are iteratively updated using a weighted function [backend/reward_model_inference.py:131-135]().

### Blob Tree Test
A projective psychological tool used in Phase 2. Users select a figure ("blob") from a tree image, and the system maps the selected ID (1-21) to specific personality traits [components/chat-list.tsx:112-134]().

### Trolley Problem (Philosophy Response)
A moral dilemma presented in Phase 2 to capture the user's Thinking (T) vs. Feeling (F) preference. The system records choices (A, B, C, D) or free-text justifications [app/psydi.ts:37-38]().

## 2. Technical Terms & Architecture

### Phase Transitions
The assessment is orchestrated through a turn-based state machine defined in the `PsyDI` class:
- **Phase 1 (Start)**: Turns 0-1. Music and social post collection [app/psydi.ts:109]().
- **Phase 2 (Exploration)**: Turns 2-6. Visual arts, Trolley problem, and Blob Tree test [app/psydi.ts:110]().
- **Phase 3 (Discovery)**: Turns 7+. Dynamic Q&A based on the current highest MBTI tendencies [app/psydi.ts:111]().

### Dynamic Selection (`select_post`)
The algorithm used to choose which of the user's previous "posts" (thoughts) should be discussed next. It identifies the two highest-scoring MBTI types in the `type_table` and finds the input text where the model's confidence is most ambiguous or conflicting between those types [backend/reward_model_inference.py:150-159]().

### Mini-Agent
A standalone Python implementation (`PsyDIMiniAgent`) used for local testing and research. It simulates the core logic of the TypeScript backend without the Next.js overhead [backend/psydi_mini_agent.py:10-24]().

### Sources:
- [app/psydi.ts:108-123]()
- [backend/reward_model_inference.py:30-160]()
- [components/chat-list.tsx:91-142]()
- [backend/psydi_mini_agent.py:10-33]()

## 3. Natural Language Space to Code Entity Space

The following diagrams bridge the gap between user-facing concepts and the internal code identifiers.

### Diagram: Assessment Orchestration Mapping
This diagram maps the logical phases of the personality test to the specific variables and methods in `app/psydi.ts` and `components/chat-panel.tsx`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Phase 1: Music & Posts"]
        B["Phase 2: Projective Tests"]
        C["Phase 3: Interactive Q&A"]
        D["Final Result"]
    end

    subgraph "Code Entity Space (TypeScript)"
        A1["postTurnCount"]
        A2["texts.userMusicResponse"]
        B1["phase2StartTurnCount"]
        B2["texts.mbtiOptionResponse"]
        C1["phase3StartTurnCount"]
        C2["get_question()"]
        D1["FinalResult Component"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
```
**Sources:** [app/psydi.ts:10-58](), [app/psydi.ts:109-111](), [components/chat-panel.tsx:66-112]().

### Diagram: Reward Model Data Flow
This diagram shows how user text is converted into MBTI probability scores within the Python backend.

```mermaid
graph LR
    subgraph "Input Space"
        UserText["'I love exploring new ideas'"]
    end

    subgraph "RewardModel (backend/reward_model_inference.py)"
        Tokenizer["LlamaTokenizer"]
        Model["LlamaForSequenceClassification"]
        Table["type_table (Dict[str, float])"]
        UpdateFn["update_function()"]
    end

    subgraph "Mathematical Space"
        Logits["Raw Reward (Tensor)"]
        CDF["norm.cdf (Probability)"]
    end

    UserText --> Tokenizer
    Tokenizer --> Model
    Model --> Logits
    Logits --> CDF
    CDF --> UpdateFn
    UpdateFn --> Table
```
**Sources:** [backend/reward_model_inference.py:62-76](), [backend/reward_model_inference.py:80-108](), [backend/reward_model_inference.py:110-148]().

## 4. Key Abbreviations

| Abbreviation | Full Name | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **RM** | Reward Model | The `LlamaForSequenceClassification` model used for MBTI scoring. | [backend/reward_model_inference.py:30]() |
| **Ne** | Extraverted Intuition | One of the 8 Cognitive Functions analyzed in the explanation. | [app/mbti-explanation.ts:16]() |
| **Fi** | Introverted Feeling | One of the 8 Cognitive Functions analyzed in the explanation. | [app/mbti-explanation.ts:29]() |
| **KV** | Key-Value Store | Vercel KV (Redis) used for session and music cache. | [app/psydi.ts:1]() |
| **BPM** | Beats Per Minute | Metadata retrieved from NeteaseCloud for music analysis. | [lib/neteasecloud.ts:108]() |

### Sources:
- [backend/reward_model_inference.py:30-74]()
- [app/mbti-explanation.ts:1-32]()
- [lib/neteasecloud.ts:100-112]()