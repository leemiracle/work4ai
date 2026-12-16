<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · extra page Linsight Frontend Experience · fetched 2026-11-22 -->

# Linsight Frontend Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PRD/2.6 灵思任务模式 write_file 死循环治理 PRD/灵思任务模式 write_file 死循环根因分析与优化方案.md](docs/PRD/2.6 灵思任务模式 write_file 死循环治理 PRD/灵思任务模式 write_file 死循环根因分析与优化方案.md)
- [src/backend/bisheng/linsight/domain/services/resilience_middleware.py](src/backend/bisheng/linsight/domain/services/resilience_middleware.py)
- [src/backend/test/linsight/test_incomplete_stream_guard.py](src/backend/test/linsight/test_incomplete_stream_guard.py)
- [src/backend/test/linsight/test_recursion_partial_classification.py](src/backend/test/linsight/test_recursion_partial_classification.py)
- [src/backend/test/linsight/test_start_execute_persists_task_turn.py](src/backend/test/linsight/test_start_execute_persists_task_turn.py)
- [src/backend/test/linsight/test_subagent_ns_contract.py](src/backend/test/linsight/test_subagent_ns_contract.py)
- [src/backend/test/linsight/test_task_progress_convergence.py](src/backend/test/linsight/test_task_progress_convergence.py)
- [src/backend/test/linsight/test_tool_loop_middleware.py](src/backend/test/linsight/test_tool_loop_middleware.py)
- [src/backend/test/linsight/test_truncation_guard.py](src/backend/test/linsight/test_truncation_guard.py)
- [src/backend/test/linsight/test_turn_budget.py](src/backend/test/linsight/test_turn_budget.py)
- [src/backend/test/workstation/test_config_knowledge_permission.py](src/backend/test/workstation/test_config_knowledge_permission.py)
- [src/frontend/client/src/api/linsight.ts](src/frontend/client/src/api/linsight.ts)
- [src/frontend/client/src/api/linsightKnowledgeInfo.test.ts](src/frontend/client/src/api/linsightKnowledgeInfo.test.ts)
- [src/frontend/client/src/components/Chat/filterVisibleKnowledgeSelections.test.ts](src/frontend/client/src/components/Chat/filterVisibleKnowledgeSelections.test.ts)
- [src/frontend/client/src/components/Chat/filterVisibleKnowledgeSelections.ts](src/frontend/client/src/components/Chat/filterVisibleKnowledgeSelections.ts)
- [src/frontend/client/src/components/Linsight/Artifacts/FilePreviewPanel.tsx](src/frontend/client/src/components/Linsight/Artifacts/FilePreviewPanel.tsx)
- [src/frontend/client/src/components/Linsight/Artifacts/PreviewBody.tsx](src/frontend/client/src/components/Linsight/Artifacts/PreviewBody.tsx)
- [src/frontend/client/src/components/Linsight/Artifacts/ResultSection.test.tsx](src/frontend/client/src/components/Linsight/Artifacts/ResultSection.test.tsx)
- [src/frontend/client/src/components/Linsight/Artifacts/ResultSection.tsx](src/frontend/client/src/components/Linsight/Artifacts/ResultSection.tsx)
- [src/frontend/client/src/components/Linsight/Artifacts/SaveAsButton.tsx](src/frontend/client/src/components/Linsight/Artifacts/SaveAsButton.tsx)
- [src/frontend/client/src/components/Linsight/Artifacts/WorkspaceDrawer.tsx](src/frontend/client/src/components/Linsight/Artifacts/WorkspaceDrawer.tsx)
- [src/frontend/client/src/components/Linsight/Artifacts/WorkspacePanel.tsx](src/frontend/client/src/components/Linsight/Artifacts/WorkspacePanel.tsx)
- [src/frontend/client/src/components/Linsight/Artifacts/artifactUtils.test.ts](src/frontend/client/src/components/Linsight/Artifacts/artifactUtils.test.ts)
- [src/frontend/client/src/components/Linsight/Artifacts/artifactUtils.ts](src/frontend/client/src/components/Linsight/Artifacts/artifactUtils.ts)
- [src/frontend/client/src/components/Linsight/Artifacts/useArtifactsPanel.ts](src/frontend/client/src/components/Linsight/Artifacts/useArtifactsPanel.ts)
- [src/frontend/client/src/components/Linsight/Artifacts/useWorkspacePanel.ts](src/frontend/client/src/components/Linsight/Artifacts/useWorkspacePanel.ts)
- [src/frontend/client/src/components/Linsight/Execution/ClarifyCard.tsx](src/frontend/client/src/components/Linsight/Execution/ClarifyCard.tsx)
- [src/frontend/client/src/components/Linsight/Execution/CollapsibleTimelineItem.tsx](src/frontend/client/src/components/Linsight/Execution/CollapsibleTimelineItem.tsx)
- [src/frontend/client/src/components/Linsight/Execution/ConversationRound.tsx](src/frontend/client/src/components/Linsight/Execution/ConversationRound.tsx)
- [src/frontend/client/src/components/Linsight/Execution/DeepStepGroup.tsx](src/frontend/client/src/components/Linsight/Execution/DeepStepGroup.tsx)
- [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx](src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx)
- [src/frontend/client/src/components/Linsight/Execution/ExecutionTimeline.tsx](src/frontend/client/src/components/Linsight/Execution/ExecutionTimeline.tsx)
- [src/frontend/client/src/components/Linsight/Execution/GroupHeaderLabel.tsx](src/frontend/client/src/components/Linsight/Execution/GroupHeaderLabel.tsx)
- [src/frontend/client/src/components/Linsight/Execution/IngestPhaseRow.tsx](src/frontend/client/src/components/Linsight/Execution/IngestPhaseRow.tsx)
- [src/frontend/client/src/components/Linsight/Execution/IntentRow.tsx](src/frontend/client/src/components/Linsight/Execution/IntentRow.tsx)
- [src/frontend/client/src/components/Linsight/Execution/KnowledgeRow.tsx](src/frontend/client/src/components/Linsight/Execution/KnowledgeRow.tsx)
- [src/frontend/client/src/components/Linsight/Execution/PinnedTaskPanel.tsx](src/frontend/client/src/components/Linsight/Execution/PinnedTaskPanel.tsx)
- [src/frontend/client/src/components/Linsight/Execution/StepRow.tsx](src/frontend/client/src/components/Linsight/Execution/StepRow.tsx)
- [src/frontend/client/src/components/Linsight/Execution/TaskPanel.test.tsx](src/frontend/client/src/components/Linsight/Execution/TaskPanel.test.tsx)
- [src/frontend/client/src/components/Linsight/Execution/TaskPanel.tsx](src/frontend/client/src/components/Linsight/Execution/TaskPanel.tsx)
- [src/frontend/client/src/components/Linsight/Execution/TaskStepRow.tsx](src/frontend/client/src/components/Linsight/Execution/TaskStepRow.tsx)
- [src/frontend/client/src/components/Linsight/Execution/TaskTurnPanel.tsx](src/frontend/client/src/components/Linsight/Execution/TaskTurnPanel.tsx)
- [src/frontend/client/src/components/Linsight/Execution/ThinkingRow.tsx](src/frontend/client/src/components/Linsight/Execution/ThinkingRow.tsx)
- [src/frontend/client/src/components/Linsight/Execution/TimelineRail.tsx](src/frontend/client/src/components/Linsight/Execution/TimelineRail.tsx)
- [src/frontend/client/src/components/Linsight/Execution/ToolRowLite.tsx](src/frontend/client/src/components/Linsight/Execution/ToolRowLite.tsx)
- [src/frontend/client/src/components/Linsight/Execution/stepUtils.test.ts](src/frontend/client/src/components/Linsight/Execution/stepUtils.test.ts)
- [src/frontend/client/src/components/Linsight/Execution/stepUtils.ts](src/frontend/client/src/components/Linsight/Execution/stepUtils.ts)
- [src/frontend/client/src/components/Sop/Header.tsx](src/frontend/client/src/components/Sop/Header.tsx)
- [src/frontend/client/src/components/Sop/index.tsx](src/frontend/client/src/components/Sop/index.tsx)
- [src/frontend/client/src/hooks/Websocket/index.tsx](src/frontend/client/src/hooks/Websocket/index.tsx)
- [src/frontend/client/src/hooks/mapSessionVersionStatus.test.ts](src/frontend/client/src/hooks/mapSessionVersionStatus.test.ts)
- [src/frontend/client/src/hooks/queries/tools/queries.test.tsx](src/frontend/client/src/hooks/queries/tools/queries.test.tsx)
- [src/frontend/client/src/hooks/queries/tools/queries.ts](src/frontend/client/src/hooks/queries/tools/queries.ts)
- [src/frontend/client/src/hooks/reconcileLinsightFromServer.test.tsx](src/frontend/client/src/hooks/reconcileLinsightFromServer.test.tsx)
- [src/frontend/client/src/hooks/useLinsightManager.tsx](src/frontend/client/src/hooks/useLinsightManager.tsx)
- [src/frontend/client/src/store/linsight.ts](src/frontend/client/src/store/linsight.ts)

</details>



This page details the client-side user interface for the Linsight AI Workbench, focusing on its execution flow, interactive elements, and state management. It covers the visual components that render task execution, display artifacts, and allow user interaction within the Linsight environment.

## Execution Flow and Timeline

The core of the Linsight frontend experience is the `ExecutionFlow` component [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:53-53](). This component orchestrates the display of a Linsight session, presenting a top-down conversational view of the task execution. It replaces older split-pane layouts with a unified flow: user input, step rows, artifacts area, and a footer with task checklist and unified input.

The `ExecutionFlow` component is responsible for:
*   Mounting the WebSocket pump (`useLinsightWebSocket`) to receive real-time execution events [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:57-58]().
*   Retrieving and updating Linsight session data using `useLinsightManager` [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:55-56]().
*   Displaying various stages of task execution:
    *   `QueueCard`: Indicates if the task is queued [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:77-77]().
    *   `BreathingRow`: A visual indicator for "preparing" or "planning" states [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:118-121]().
    *   `ExecutionTimeline`: Renders the detailed sequence of steps, including deep thinking, tool calls, and knowledge retrieval [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:29-29]().
    *   `TaskStepRow`: Displays individual task steps [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:33-33]().
    *   `ClarifyCard`: Presents prompts for user input when clarification is needed [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:26-26]().
    *   `ConversationRound`: Manages multi-turn conversations within a session [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:27-27]().
*   Integrating artifact display through `ResultSection` and `FilePreviewPanel` [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:13-14]().
*   Providing the `TaskModeInput` for user interaction [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:18-18]().

The `ExecutionFlow` component also handles the display of historical Linsight sessions, rendering them in a read-only mode [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:46-47]().

### Execution Timeline Details

The `ExecutionTimeline` component [src/frontend/client/src/components/Linsight/Execution/ExecutionTimeline.tsx]() is responsible for rendering the sequence of execution steps. It groups related steps into logical units, such as "deep thinking" episodes, using `DeepStepGroup` [src/frontend/client/src/components/Linsight/Execution/DeepStepGroup.tsx]().

#### Deep Thinking Groups

The `DeepStepGroup` component [src/frontend/client/src/components/Linsight/Execution/DeepStepGroup.tsx]() aggregates consecutive top-level steps (thinking, tool, knowledge) into a single collapsible group. Its header displays the duration of the thinking process. Inside, it interleaves thinking passages with tool and knowledge rows.

```mermaid
graph TD
    A[ExecutionFlow] --> B{Linsight Session Data};
    B --> C[ExecutionTimeline];
    C --> D{Step Grouping};
    D --> E[DeepStepGroup];
    E --> F[Thinking Passages];
    E --> G[ToolRowLite];
    E --> H[KnowledgeRow];
    C --> I[TaskStepRow];
    C --> J[ClarifyCard];
    A --> K[TaskModeInput];
    A --> L[ResultSection];
    A --> M[WorkspaceDrawer];

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Linsight Execution Flow Component Hierarchy**
Sources:
- src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx
- src/frontend/client/src/components/Linsight/Execution/ExecutionTimeline.tsx
- src/frontend/client/src/components/Linsight/Execution/DeepStepGroup.tsx

## Step Utilities

The `stepUtils.ts` file [src/frontend/client/src/components/Linsight/Execution/stepUtils.ts]() provides a collection of helper functions for processing and rendering execution steps. These utilities are crucial for transforming raw WebSocket event data into a structured and displayable format.

Key functionalities include:
*   **Type Definitions**: `execTypes` defines the data contracts for frames, steps, and nodes.
*   **Frame Merging and Grouping**: `stepTree` handles merging step frames and grouping them for the flow/timeline view.
*   **Narration Extraction**: `narration` extracts the first line and group narration for display.
*   **Activity Summarization**: `activity` categorizes tool-call activities.
*   **User Input Parsing**: `clarify` parses `user_input` requests and composes answers.
*   **Task Status Predicates**: `taskStatus` provides functions to determine task status and split session pseudo-tasks.
*   `splitSessionPseudoTask`: Extracts session-level steps from a pseudo-task for consistent display [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:61-65]().
*   `findPendingUserInput`: Identifies the newest unanswered clarify request [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:91-93]().
*   `hasRenderableTimeline`: Checks if the session timeline has content to render [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:105-105]().

Sources:
- src/frontend/client/src/components/Linsight/Execution/stepUtils.ts
- src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx

## Task Panels

The Linsight UI features several panels dedicated to displaying task-related information.

### TaskPanel

The `TaskPanel` component [src/frontend/client/src/components/Linsight/Execution/TaskPanel.tsx]() displays the list of planned tasks for the current Linsight session. It shows the progress of tasks (completed/total) and allows users to see the status of each sub-task.

### TaskTurnPanel

The `TaskTurnPanel` component [src/frontend/client/src/components/Linsight/Execution/TaskTurnPanel.tsx]() is used to render a single task turn's execution detail embedded within the daily chat message stream. It reuses leaf execution components like `ExecutionTimeline`, `TaskStepRow`, `ClarifyCard`, `ResultSection`, and `TaskPanel`. This panel supports both live execution updates via WebSocket and historical hydration from message history.

```mermaid
graph TD
    A[ChatMessage (category='task')] --> B{TaskTurnPanel};
    B --> C[useLinsightManager];
    B --> D[useLinsightWebSocket];
    B --> E[ExecutionTimeline];
    B --> F[TaskStepRow];
    B --> G[ClarifyCard];
    B --> H[ResultSection];
    B --> I[TaskPanel];
    C -- "getLinsight(versionId)" --> J[LinsightInfo (Recoil Store)];
    D -- "sendInput" --> K[Linsight Backend WS];
    K -- "WS Events" --> J;
    B -- "Lazy Load History" --> L[getLinsightSessionVersionList];
    B -- "Lazy Load History" --> M[getLinsightTaskList];
    L --> J;
    M --> J;

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: TaskTurnPanel Data Flow**
Sources:
- src/frontend/client/src/components/Linsight/Execution/TaskTurnPanel.tsx
- src/frontend/client/src/api/linsight.ts
- src/frontend/client/src/hooks/useLinsightManager.tsx
- src/frontend/client/src/hooks/Websocket/index.tsx

## Artifacts and Workspace Panels

Linsight provides dedicated UI components for managing and viewing artifacts generated during task execution.

### ResultSection

The `ResultSection` component [src/frontend/client/src/components/Linsight/Artifacts/ResultSection.tsx]() is responsible for displaying the final results and artifacts once a Linsight run completes. It renders:
*   A link to the primary report file.
*   A markdown-formatted answer summary.
*   A card listing all output files, allowing preview and download.
*   Citation audit information, indicating if retrieved sources were uncited.

It uses `artifactUtils.ts` [src/frontend/client/src/components/Linsight/Artifacts/artifactUtils.ts]() for file handling, such as resolving deliverable links and stripping workspace paths from the answer text.

### WorkspaceDrawer and WorkspacePanel

The `WorkspaceDrawer` [src/frontend/client/src/components/Linsight/Artifacts/WorkspaceDrawer.tsx]() and `WorkspacePanel` [src/frontend/client/src/components/Linsight/Artifacts/WorkspacePanel.tsx]() components manage the display of files within the Linsight workspace.

*   `WorkspaceDrawer`: A full-page drawer that shows both user-uploaded source files and agent-delivered artifacts.
*   `WorkspacePanel`: An inline workspace panel for the chat-embedded task mode. It replaces the legacy right-side drawer with a card docked on the right of the chat `main` area. It supports three modes:
    *   **List**: Displays a flat list of files.
    *   **Preview**: Renders a selected file in place.
    *   **Compare**: (F071) Allows comparing a cited source file alongside a report, either in a split layout or tabbed view for narrow screens.

The state for these panels is managed by `useArtifactsPanel` [src/frontend/client/src/components/Linsight/Artifacts/useArtifactsPanel.ts]() and `useWorkspacePanel` [src/frontend/client/src/components/Linsight/Artifacts/useWorkspacePanel.ts]().

### FilePreviewPanel

The `FilePreviewPanel` component [src/frontend/client/src/components/Linsight/Artifacts/FilePreviewPanel.tsx]() is used to display the content of various file types. It leverages `PreviewBody` [src/frontend/client/src/components/Linsight/Artifacts/PreviewBody.tsx]() to render markdown, text, images, and documents (PDF, DOCX, XLSX).

### Artifact Utilities

The `artifactUtils.ts` file [src/frontend/client/src/components/Linsight/Artifacts/artifactUtils.ts]() provides shared helpers for artifact delivery:
*   `ArtifactFile` interface: Defines the structure of output files.
*   `getPreviewKind` and `getArtifactPreviewKind`: Determine how a file should be previewed (markdown, text, image, document, unsupported).
*   `stripWorkspacePaths`: Removes internal workspace folder prefixes (`output/`, `scratch/`) from file references in the run summary.
*   `toUploadedArtifacts`: Transforms uploaded file entries into `ArtifactFile` objects for display.
*   `fetchArtifactBlob`: Handles fetching file content, including stripping citation markers for markdown files.

Sources:
- src/frontend/client/src/components/Linsight/Artifacts/ResultSection.tsx
- src/frontend/client/src/components/Linsight/Artifacts/WorkspacePanel.tsx
- src/frontend/client/src/components/Linsight/Artifacts/WorkspaceDrawer.tsx
- src/frontend/client/src/components/Linsight/Artifacts/FilePreviewPanel.tsx
- src/frontend/client/src/components/Linsight/Artifacts/artifactUtils.ts

## SOP Editor (Legacy)

The legacy `SOPEditor` component has been replaced by the `ExecutionFlow` [src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx:1-9]() for displaying the conversational execution view. While the term "SOP" (Standard Operating Procedure) might still appear in some backend contexts or older data structures, the frontend no longer uses a dedicated SOP editor for task definition or visualization in the primary execution view. The `Sop/index.tsx` [src/frontend/client/src/components/Sop/index.tsx]() now primarily acts as the entry point for the Linsight page, orchestrating the `ExecutionFlow` or a landing page.

Sources:
- src/frontend/client/src/components/Linsight/Execution/ExecutionFlow.tsx
- src/frontend/client/src/components/Sop/index.tsx

## `useLinsightManager` State

The `useLinsightManager` hook [src/frontend/client/src/hooks/useLinsightManager.tsx]() is central to managing the state of Linsight sessions across the frontend. It provides a set of functions to interact with the Recoil store (`linsightMapState`) that holds `LinsightInfo` objects for each session version.

Key functionalities provided by `useLinsightManager`:
*   `createLinsight(versionId, initialData)`: Initializes a new Linsight session in the store [src/frontend/client/src/hooks/useLinsightManager.tsx:43-56]().
*   `updateLinsight(versionId, update)`: Modifies an existing Linsight session's data [src/frontend/client/src/hooks/useLinsightManager.tsx:60-78]().
*   `getLinsight(versionId)`: Retrieves the current state of a Linsight session [src/frontend/client/src/hooks/useLinsightManager.tsx:81-83]().
*   `reconcileLinsightFromServer(versionId)`: Re-syncs a session from the server, especially to adopt terminal states that might have been missed by WebSocket events [src/frontend/client/src/hooks/useLinsightManager.tsx:115-142](). This is crucial for robustness against dropped WebSocket messages.
*   `continueConversation(versionId, question)`: Handles multi-turn conversations by appending the current round to history and resetting top-level fields for a new turn [src/frontend/client/src/hooks/useLinsightManager.tsx:147-156]().
*   `switchAndUpdateLinsight(versionId, data)`: Switches the active session and updates its data.

The `LinsightInfo` object stored in `linsightMapState` contains comprehensive details about a Linsight session, including:
*   `id`: Session version ID.
*   `status`: Current status of the session (e.g., `Running`, `completed`, `Stoped`).
*   `tasks`: List of execution tasks.
*   `sessionSteps`: Session-level execution steps.
*   `file_list`: Output artifact files.
*   `files`: User-uploaded files.
*   `question`: The initial user query for the current round.
*   `history`: An array of past conversation rounds.
*   `output_result`: Final result data.
*   `queueCount`: Position in the execution queue.

```mermaid
graph TD
    A[Frontend Components] --> B{useLinsightManager};
    B -- "createLinsight" --> C[linsightMapState (Recoil)];
    B -- "updateLinsight" --> C;
    B -- "getLinsight" --> C;
    B -- "reconcileLinsightFromServer" --> D[getLinsightSessionVersionList];
    B -- "reconcileLinsightFromServer" --> E[getLinsightTaskList];
    D --> C;
    E --> C;
    B -- "continueConversation" --> F[continueLinsight API];
    F --> G[Linsight Backend];
    G -- "New Session Version" --> C;
    C -- "LinsightInfo" --> A;

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: `useLinsightManager` Data Flow**
Sources:
- src/frontend/client/src/hooks/useLinsightManager.tsx
- src/frontend/client/src/store/linsight.ts
- src/frontend/client/src/api/linsight.ts

### WebSocket Integration

The `useLinsightWebSocket` hook [src/frontend/client/src/hooks/Websocket/index.tsx]() manages the WebSocket connection for real-time updates of Linsight execution. It connects to the `/api/v1/linsight/workbench/task-message-stream` endpoint.

Key aspects:
*   **Connection Management**: Maintains a single WebSocket connection per `versionId` [src/frontend/client/src/hooks/Websocket/index.tsx:12-12]().
*   **Event Handling**: Processes various `event_type` messages from the backend:
    *   `task_generate`: Updates the task list (top-level and child tasks) [src/frontend/client/src/hooks/Websocket/index.tsx:104-153]().
    *   `task_update`: Updates the status or details of existing tasks.
    *   `step_event`: Streams individual execution steps, which are then processed and rendered by the `ExecutionTimeline`.
    *   `final_result`: Signals the completion of the task and provides the final output.
    *   `task_terminated`: Indicates task termination.
    *   `error_message`: Handles execution errors.
    *   `user_input_request`: Triggers the display of `ClarifyCard` for user input.
    *   `queue_status`: Provides updates on the task's position in the queue.
*   **Reconnection Logic**: Attempts to reconnect on WebSocket closure, especially if the task is still running [src/frontend/client/src/hooks/Websocket/index.tsx:200-200]().
*   **Reconciliation**: On connection open, it calls `reconcileLinsightFromServer` to ensure the frontend state is consistent with the backend, especially for terminal states that might have been missed [src/frontend/client/src/hooks/Websocket/index.tsx:87-92]().
*   **`sendInput`**: Allows sending user input (e.g., clarification answers) back to the backend via `userInputLinsightEvent` [src/frontend/client/src/hooks/Websocket/index.tsx:458-458]().

Sources:
- src/frontend/client/src/hooks/Websocket/index.tsx
- src/frontend/client/src/hooks/useLinsightManager.tsx
- src/frontend/client/src/api/linsight.ts

---

