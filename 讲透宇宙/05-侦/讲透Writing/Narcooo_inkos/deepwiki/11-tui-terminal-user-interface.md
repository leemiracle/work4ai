<!-- source: DeepWiki mcp.deepwiki.com · repo Narcooo/inkos · page 11 TUI (Terminal User Interface) · fetched 2026-11-12 -->

# TUI (Terminal User Interface)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/tui-input-chrome.test.ts
- packages/cli/src/__tests__/tui-layout.test.ts
- packages/cli/src/__tests__/tui-slash-autocomplete.test.ts
- packages/cli/src/tui/ansi.ts
- packages/cli/src/tui/app.ts
- packages/cli/src/tui/dashboard-model.ts
- packages/cli/src/tui/dashboard.tsx
- packages/cli/src/tui/effects.ts
- packages/cli/src/tui/i18n.ts
- packages/cli/src/tui/slash-autocomplete.ts
- packages/cli/src/tui/theme.ts

</details>



The InkOS TUI provides a high-level, React-mediated terminal dashboard for managing multi-agent writing projects. Built using the `ink` library, it offers a rich interactive environment that bridges the gap between raw CLI commands and the Studio web interface. It shares the same interaction kernel as Studio, ensuring consistent behavior across all user interfaces.

## High-Level Architecture

The TUI is implemented within `packages/cli` and leverages a component-based architecture to manage terminal state, rendering, and user input.

### TUI Component Tree
The interface is structured into a header, a scrollable conversation area, and a persistent composer at the bottom.

```mermaid
graph TD
    subgraph "packages/cli/src/tui"
        A["launchTui (app.ts)"] --> B["InkTuiApp (dashboard.tsx)"]
        B --> C["InkTuiDashboard (dashboard.tsx)"]
        C --> D["Header Bar"]
        C --> E["ConversationRow"]
        C --> F["Composer Area"]
        F --> G["Slash Autocomplete"]
        F --> H["Execution Badge"]
    end
    
    subgraph "packages/core/src/interaction"
        I["InteractionSession"]
        J["InteractionMessage"]
    end

    B -- "manages" --> I
    C -- "renders" --> J
```

**Sources:** [packages/cli/src/tui/app.ts:72-130](), [packages/cli/src/tui/dashboard.tsx:66-160](), [packages/cli/src/tui/dashboard.tsx:162-181]()

## Dashboard & Components

The TUI utilizes a set of specialized components to provide real-time feedback and a modern terminal experience.

*   **InkTuiDashboard**: The primary layout component that assembles the header, message rows, and input area [packages/cli/src/tui/dashboard.tsx:66-160]().
*   **Composer**: A rich input area supporting multi-line text, a simulated cursor, and placeholder states [packages/cli/src/tui/dashboard.tsx:107-135]().
*   **Slash Commands**: A tab-completion system for quick access to intents like `/write`, `/books`, and `/depth` [packages/cli/src/tui/slash-autocomplete.ts:1-17]().
*   **Execution Badges**: Visual indicators (e.g., "Thinking", "Writing", "Auditing") that reflect the current state of the multi-agent pipeline via the `ExecutionBadge` component [packages/cli/src/tui/dashboard.tsx:154-156]().
*   **Theme System**: A unified color palette (`WARM_ACCENT`, `WARM_BORDER`, `WARM_MUTED`) with specific considerations for `isAppleTerminal` compatibility [packages/cli/src/tui/theme.ts:1-18]().

For details, see [TUI Dashboard & Components](#11.1).

**Sources:** [packages/cli/src/tui/dashboard.tsx:66-160](), [packages/cli/src/tui/theme.ts:1-18](), [packages/cli/src/tui/slash-autocomplete.ts:1-17]()

## Interaction & Session Management

The TUI is not just a display layer; it manages a complex lifecycle from project discovery to persistent session state.

### Startup and Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "launchTui (app.ts)"
    participant Effects as "animateStartup (effects.ts)"
    participant Core as "processTuiAgentInput"
    participant Session as "session-store.ts"

    User->>CLI: inkos tui
    CLI->>CLI: "resolveProjectRoot()"
    CLI->>CLI: "ensureProject() / interactiveLlmSetup()"
    CLI->>Effects: "animateStartup() (ASCII Logo)"
    CLI->>Session: "loadProjectSession()"
    CLI->>User: Render "InkTuiApp"
    User->>CLI: Input (e.g., "/write")
    CLI->>Core: "processTuiAgentInput()"
    CLI->>Session: "persistProjectSession()"
    CLI->>User: Update Dashboard (Streaming)
```

*   **Project Validation**: The TUI automatically detects the project root via `resolveProjectRoot` and ensures LLM configurations are present via `ensureProject` before launching [packages/cli/src/tui/app.ts:75-86]().
*   **Input Processing**: User inputs are routed through `processTuiAgentInput`, which interacts with the agent-based interaction kernel [packages/cli/src/tui/dashboard.tsx:7-11]().
*   **Session Persistence**: Conversations and execution states are loaded via `loadProjectSession` and persisted to disk, allowing users to resume sessions later [packages/cli/src/tui/app.ts:92-93]().
*   **Animations**: The `ThemedSpinner` class and `animateStartup` function provide high-fidelity visual feedback using ANSI escape codes defined in `ansi.ts` [packages/cli/src/tui/effects.ts:96-157](), [packages/cli/src/tui/effects.ts:195-239]().

For details, see [TUI Interaction & Session](#11.2).

**Sources:** [packages/cli/src/tui/app.ts:72-130](), [packages/cli/src/tui/effects.ts:195-239](), [packages/cli/src/tui/dashboard.tsx:162-181]()

## Shared Interaction Kernel

A critical design feature of the TUI is its reliance on the shared interaction kernel. Both the TUI and Studio use the same underlying logic for handling natural language and slash commands. This ensures that:
1.  **Slash Commands**: Commands like `/write` or `/truth` behave identically in the terminal and the web [packages/cli/src/tui/slash-autocomplete.ts:1-17]().
2.  **Streaming Responses**: Handled via a `chatStreamBridge` that allows the UI to react to incremental text deltas from the LLM [packages/cli/src/tui/app.ts:98-99]().
3.  **Dashboard View Model**: The `buildDashboardViewModel` transforms raw `InteractionSession` data into a renderable state used to drive the TUI display [packages/cli/src/tui/dashboard-model.ts:55-132]().

**Sources:** [packages/cli/src/tui/app.ts:98-125](), [packages/cli/src/tui/dashboard-model.ts:55-132](), [packages/cli/src/tui/dashboard.tsx:7-11]()

---

