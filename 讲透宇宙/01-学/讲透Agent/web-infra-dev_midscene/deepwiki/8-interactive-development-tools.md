<!-- source: DeepWiki mcp.deepwiki.com · repo web-infra-dev/midscene · page 8 Interactive Development Tools · fetched 2026-11-13 -->

# Interactive Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/playground/package.json](packages/playground/package.json)
- [packages/playground/src/adapters/local-execution.ts](packages/playground/src/adapters/local-execution.ts)
- [packages/playground/src/adapters/remote-execution.ts](packages/playground/src/adapters/remote-execution.ts)
- [packages/playground/src/sdk/index.ts](packages/playground/src/sdk/index.ts)
- [packages/playground/src/server.ts](packages/playground/src/server.ts)
- [packages/playground/tests/setup.ts](packages/playground/tests/setup.ts)
- [packages/playground/tests/unit/local-execution-adapter.test.ts](packages/playground/tests/unit/local-execution-adapter.test.ts)
- [packages/playground/tests/unit/playground-sdk.test.ts](packages/playground/tests/unit/playground-sdk.test.ts)
- [packages/playground/tests/unit/playground.test.ts](packages/playground/tests/unit/playground.test.ts)
- [packages/playground/tests/unit/remote-execution-adapter.test.ts](packages/playground/tests/unit/remote-execution-adapter.test.ts)

</details>



## Purpose and Scope

This document provides an overview of Midscene's interactive development tools, which enable zero-code automation experiences through visual interfaces. These tools allow developers and testers to interact with applications, test automation flows, and debug scripts without writing code directly.

Interactive development tools in Midscene include:
- **Chrome Extension**: Browser-based recording and playback interface.
- **Web Playground**: Interactive web automation testing environment.
- **Platform-Specific Playgrounds**: Visual interfaces for Android, iOS, HarmonyOS, and Computer automation.
- **Midscene Studio**: An Electron-based desktop application that unifies cross-platform testing.

For detailed documentation on specific tools, see the following child pages:
- [Web Playground and Chrome Extension UI](#8.1) — Document the web playground, Chrome Extension UI for recording/playback, and bridge mode connection for desktop integration.
- [Platform-Specific Playgrounds](#8.2) — Document Android, iOS, Computer, and HarmonyOS playground applications, their features (device mirroring, real-time preview), and usage patterns.
- [Midscene Studio Electron Application](#8.3) — Document the apps/studio Electron desktop application, its multi-platform device discovery, playground integration, IPC architecture, and how it unifies all platform playgrounds into a single native app.

## Overview

Interactive development tools provide visual, point-and-click interfaces for working with Midscene's AI-driven automation capabilities. They bridge the gap between natural language intent and platform-specific execution.

- **Quick Experimentation**: Test automation flows without setting up a development environment.
- **Visual Debugging**: See real-time feedback of AI actions and element localization via the `PlaygroundResultView` [packages/visualizer/src/component/playground-result/index.tsx:35-52]().
- **Recording Workflows**: Capture user interactions for later conversion to scripts using the `buildMidsceneRecorderActionSummary` and `buildMidsceneRecorderReplayInstruction` functions [packages/playground/src/server.ts:47-50]().
- **Device Mirroring**: Control remote devices through a web interface, including specialized support for Android via `MjpegStreamHandler` [packages/playground/src/server.ts:54-54]().
- **Manual Interaction**: Directly control the target device via `dispatchPointer` which handles pointer and keyboard events [packages/playground/src/server.ts:71-71]().
- **Report Visualization**: View `ExecutionDump` traces with screenshots and timing information directly in the playground UI via `wrapExecutionDumpForReplay` [packages/visualizer/src/hooks/usePlaygroundExecution.ts:76-89]().

All interactive tools connect to the same core `Agent` system, ensuring consistent behavior between playground experimentation and production automation scripts [packages/playground/src/adapters/local-execution.ts:171-193]().

Sources: [packages/playground/src/server.ts:47-71](), [packages/playground/src/adapters/local-execution.ts:171-193](), [packages/visualizer/src/component/playground-result/index.tsx:35-52](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:76-89]()

## Architecture Overview

The playground architecture relies on a "Provider-Adapter" pattern to support both local and remote execution environments. The `PlaygroundSDK` acts as the central coordinator, delegating to either `LocalExecutionAdapter` or `RemoteExecutionAdapter` [packages/playground/src/sdk/index.ts:46-57]().

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt / Natural Language"]
        VisualFeedback["Visual Progress / Screenshots"]
    end

    subgraph "InteractiveToolLayer"
        PG_SDK["PlaygroundSDK<br/>packages/playground/src/sdk/index.ts"]
        LocalAdapter["LocalExecutionAdapter<br/>packages/playground/src/adapters/local-execution.ts"]
        RemoteAdapter["RemoteExecutionAdapter<br/>packages/playground/src/adapters/remote-execution.ts"]
        UsePGExec["usePlaygroundExecution<br/>packages/visualizer/src/hooks/usePlaygroundExecution.ts"]
    end

    subgraph "ExecutionLayer"
        PG_Server["PlaygroundServer<br/>packages/playground/src/server.ts"]
        CoreAgent["Agent<br/>@midscene/core/agent"]
        Interface["AbstractInterface Implementation<br/>(Web/Android/iOS/Computer)"]
    end

    UserPrompt --> UsePGExec
    UsePGExec --> PG_SDK
    PG_SDK -- "LocalExecutionAdapter" --> LocalAdapter
    PG_SDK -- "RemoteExecutionAdapter" --> RemoteAdapter
    
    LocalAdapter --> CoreAgent
    RemoteAdapter -- "POST /execute" --> PG_Server
    PG_Server --> CoreAgent
    CoreAgent --> Interface
    Interface -- "ExecutionDump / Screenshots" --> VisualFeedback
```

Sources: [packages/playground/src/adapters/local-execution.ts:26-42](), [packages/playground/src/adapters/remote-execution.ts:28-52](), [packages/playground/src/sdk/index.ts:46-87](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-228]()

## Tool Categories

### Web Playground and Chrome Extension
The Web Playground and Chrome Extension provide immediate browser automation. They can run in "In-Browser" mode or connect to a local server via "Bridge Mode".

- **Web Playground**: A React-based application that uses `PlaygroundSDK` to execute actions. It supports a `LocalExecutionAdapter` for direct browser control and a `RemoteExecutionAdapter` for server-side execution [packages/playground/src/sdk/index.ts:65-87]().
- **PlaygroundServer**: An Express-based server that hosts the playground web assets and provides API endpoints like `/execute` for server-side runs [packages/playground/src/server.ts:52-52]().

For details, see [Web Playground and Chrome Extension UI](#8.1).

### Platform-Specific Playgrounds
Midscene extends its interactive capabilities to mobile and desktop platforms through specialized drivers and mirroring protocols.

- **Android Playground**: Utilizes ADB and UIAutomator for control. The `RemoteExecutionAdapter` handles platform-specific errors related to `adb` and `UIAutomator` [packages/playground/src/adapters/remote-execution.ts:130-150]().
- **iOS and HarmonyOS Playgrounds**: Control mobile devices using native input libraries. The `PlaygroundSDK` manages the lifecycle of agents created via `AgentFactory` for these platforms [packages/playground/src/sdk/index.ts:61-71]().
- **Computer Playground**: Automates the desktop environment. In Midscene Studio, this includes display enumeration and control via the `computer` platform.

For details, see [Platform-Specific Playgrounds](#8.2).

### Midscene Studio
The Electron application unifies all platform playgrounds into a single native desktop experience. It manages the lifecycle of the `PlaygroundSDK` and uses hooks like `usePlaygroundExecution` to manage state and execution [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-213](). It unifies multiple platform runtimes, including Android, Computer, Harmony, iOS, and Web into a single interface.

For details, see [Midscene Studio Electron Application](#8.3).

## Common Playground Features

All playgrounds share a consistent feature set built on shared packages:

| Feature | Code Entity / Package | Description |
|---------|-----------------------|-------------|
| **Execution SDK** | `PlaygroundSDK` | Unified entry point for executing actions across adapters [packages/playground/src/sdk/index.ts:46](). |
| **Execution Hook** | `usePlaygroundExecution` | React hook for handling form submission, progress tracking, and error formatting [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199](). |
| **Adapter System** | `BasePlaygroundAdapter` | Abstract base for `LocalExecutionAdapter` and `RemoteExecutionAdapter` [packages/playground/src/adapters/local-execution.ts:26](), [packages/playground/src/adapters/remote-execution.ts:28](). |
| **Manual Interaction** | `dispatchPointer` | Shared logic for routing manual Tap, Swipe, and Input events [packages/playground/src/server.ts:71](). |
| **Config Management** | `useEnvConfig` | Zustand store for managing environment variables like `deepLocate`, `deepThink`, and platform strategies [packages/visualizer/src/store/store.tsx:189](). |

Sources: [packages/playground/src/sdk/index.ts:46-56](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-213](), [packages/playground/src/adapters/local-execution.ts:26-42](), [packages/playground/src/server.ts:71](), [packages/visualizer/src/store/store.tsx:189-200]()

## Execution Lifecycle

The following diagram illustrates how a natural language command flows through the playground components to the core engine.

```mermaid
sequenceDiagram
    participant U as User
    participant Hook as usePlaygroundExecution
    participant SDK as PlaygroundSDK
    participant Adapter as Local/Remote Adapter
    participant Agent as Agent (@midscene/core)

    U->>Hook: handleRun(FormValue)
    Hook->>SDK: executeAction(actionType, value, options)
    SDK->>Adapter: executeAction(...)
    Note over Adapter: Adapter prepares context<br/>and validates params
    Adapter->>Agent: aiAct / aiQuery / aiAssert
    Agent-->>Adapter: Stream ExecutionDump updates via addDumpUpdateListener
    Adapter-->>Hook: onDumpUpdate(dump, executionDump)
    Hook->>U: Update Progress via buildProgressContent
    Agent-->>Adapter: Final Result
    Adapter-->>SDK: Result
    SDK-->>Hook: Result
    Hook->>U: Show Final Report via PlaygroundResultView
```

Sources: [packages/playground/src/sdk/index.ts:103-111](), [packages/playground/src/adapters/local-execution.ts:165-215](), [packages/playground/src/adapters/remote-execution.ts:155-168](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-228]()

## Configuration and Environment

The playgrounds allow real-time configuration of the AI engine. Key settings include:
- **Model Overrides**: Users can override AI configurations which are then propagated via `overrideConfig` [packages/playground/src/sdk/index.ts:165-167](), [packages/playground/src/adapters/local-execution.ts:131-135]().
- **Action Space Discovery**: The UI derives interaction capabilities from the connected device's `getActionSpace` to decide which actions are available in the prompt interface [packages/playground/src/sdk/index.ts:117-121]().
- **Connectivity Testing**: Tools include a `runConnectivityTest` method to verify model availability and API key configuration [packages/playground/src/sdk/index.ts:169-173](), [packages/playground/src/adapters/local-execution.ts:137-146]().
- **Progress Tracking**: `usePlaygroundExecution` handles transforming `ExecutionDump` tasks into progress indicators via `buildProgressContent` [packages/visualizer/src/hooks/usePlaygroundExecution.ts:65-69]().
- **Platform Specifics**: The `ConfigSelector` component allows toggling platform-specific strategies like `imeStrategy` for Android or `forceSameTabNavigation` for web tracking [packages/visualizer/src/component/config-selector/index.tsx:62-86]().

Sources: [packages/playground/src/adapters/local-execution.ts:131-146](), [packages/playground/src/sdk/index.ts:117-173](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:65-69](), [packages/visualizer/src/component/config-selector/index.tsx:62-86]()

---

