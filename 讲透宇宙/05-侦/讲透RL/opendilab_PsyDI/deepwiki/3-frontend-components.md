<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PsyDI · page 3 Frontend Components · fetched 2026-12-07 -->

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

