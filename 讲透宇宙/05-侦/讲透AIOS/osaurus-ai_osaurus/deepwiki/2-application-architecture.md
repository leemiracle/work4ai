<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 2 Application Architecture · fetched 2026-11-16 -->

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/osaurus.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](App/osaurus.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [Packages/OsaurusCore/AppDelegate.swift](Packages/OsaurusCore/AppDelegate.swift)
- [Packages/OsaurusCore/Managers/Chat/ChatTabLayoutStore.swift](Packages/OsaurusCore/Managers/Chat/ChatTabLayoutStore.swift)
- [Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift](Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift)
- [Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift](Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift)
- [Packages/OsaurusCore/Package.resolved](Packages/OsaurusCore/Package.resolved)
- [Packages/OsaurusCore/Package.swift](Packages/OsaurusCore/Package.swift)
- [Packages/OsaurusCore/Resources/Localizable.xcstrings](Packages/OsaurusCore/Resources/Localizable.xcstrings)
- [Packages/OsaurusCore/Services/ModelRuntime.swift](Packages/OsaurusCore/Services/ModelRuntime.swift)
- [Packages/OsaurusCore/Services/ModelRuntime/MLXBatchAdapter.swift](Packages/OsaurusCore/Services/ModelRuntime/MLXBatchAdapter.swift)
- [Packages/OsaurusCore/Tests/Chat/ChatTabLayoutPersistenceTests.swift](Packages/OsaurusCore/Tests/Chat/ChatTabLayoutPersistenceTests.swift)
- [Packages/OsaurusCore/Tests/Chat/ChatWindowStateInspectorTests.swift](Packages/OsaurusCore/Tests/Chat/ChatWindowStateInspectorTests.swift)
- [Packages/OsaurusCore/Tests/Service/ImageGenerationBridgeContractTests.swift](Packages/OsaurusCore/Tests/Service/ImageGenerationBridgeContractTests.swift)
- [Packages/OsaurusCore/Tests/Service/MLXBatchAdapterTests.swift](Packages/OsaurusCore/Tests/Service/MLXBatchAdapterTests.swift)
- [Packages/OsaurusCore/Tests/Service/RuntimePolicySourceTests.swift](Packages/OsaurusCore/Tests/Service/RuntimePolicySourceTests.swift)
- [Packages/OsaurusCore/Views/Chat/ChatEmptyState.swift](Packages/OsaurusCore/Views/Chat/ChatEmptyState.swift)
- [Packages/OsaurusCore/Views/Chat/ChatSessionSidebar.swift](Packages/OsaurusCore/Views/Chat/ChatSessionSidebar.swift)
- [Packages/OsaurusCore/Views/Chat/ChatTabStripView.swift](Packages/OsaurusCore/Views/Chat/ChatTabStripView.swift)
- [Packages/OsaurusCore/Views/Chat/ChatView.swift](Packages/OsaurusCore/Views/Chat/ChatView.swift)
- [Packages/OsaurusCore/Views/Chat/FloatingInputCard.swift](Packages/OsaurusCore/Views/Chat/FloatingInputCard.swift)
- [Packages/OsaurusCore/Views/Chat/ProjectNamePromptSheet.swift](Packages/OsaurusCore/Views/Chat/ProjectNamePromptSheet.swift)
- [Packages/OsaurusCore/Views/Common/SharedHeaderComponents.swift](Packages/OsaurusCore/Views/Common/SharedHeaderComponents.swift)
- [Packages/OsaurusCore/Views/Identity/OsaurusIDSection.swift](Packages/OsaurusCore/Views/Identity/OsaurusIDSection.swift)
- [Packages/OsaurusCore/Views/Workspaces/WorkspaceSheets.swift](Packages/OsaurusCore/Views/Workspaces/WorkspaceSheets.swift)
- [osaurus.xcworkspace/xcshareddata/swiftpm/Package.resolved](osaurus.xcworkspace/xcshareddata/swiftpm/Package.resolved)

</details>



This page describes the high-level technical architecture of the Osaurus macOS application: how `osaurusApp`, `AppDelegate`, and the major subsystems relate, and how the package is structured.

As a parent page, this section provides a broad architectural overview. For detailed technical specifications, see the child pages:
- For startup sequence, notifications, and shutdown, see [Application Lifecycle](#2.1).
- For the `OsaurusCore` Swift package manifest and sibling modules, see [Package Structure and Dependencies](#2.2).
- For settings storage, configuration views, and permissions, see [Configuration and System Permissions](#2.3).
- For auto-updates and release pipelines, see [Updates and Distribution](#2.4).
- For on-disk storage layout and encryption, see [Storage Architecture](#2.5).

---

## Structural Overview

Osaurus is a native macOS application engineered primarily in Swift and SwiftUI with support from AppKit for fine-grained UI control. Its core logic is encapsulated within the `OsaurusCore` Swift package, adopting a layered architecture that cleanly separates pure data models, concurrent services, UI state managers, and rich SwiftUI views.

### Architectural Layering

| Layer       | Code Entity Pattern   | Role & Responsibilities                                                                                         |
|-------------|----------------------|---------------------------------------------------------------------------------------------------------------|
| **Models**  | `struct`, `enum`     | Pure data representations without side effects, such as chat messages, agents, and configuration models.       |
| **Services**| `actor`, `struct`    | Concurrency-oriented background work, including AI model runtimes, network clients, and runtime policy layers.  |
| **Managers**| `@MainActor class`   | Observable UI state holders (singletons) managing window and session lifecycles, task coordination, and agents. |
| **Views**   | `SwiftUI.View`       | UI components arranged by feature: chat windows, management panels, floating input cards, etc.                  |


```mermaid
%% Diagram 1: High-Level Startup and Core Component Interaction
graph TD
  OsaurusMain["OsaurusMain\nApp/osaurus/osaurusApp.swift:20"]
  osaurusApp["osaurusApp\nApp/osaurus/osaurusApp.swift:37"]
  AppDelegate["AppDelegate\nPackages/OsaurusCore/AppDelegate.swift:21"]
  ServerController["ServerController\nPackages/OsaurusCore/AppDelegate.swift:24"]

  OsaurusMain -->|"invokes"| osaurusApp
  osaurusApp -->|"registers delegate"| AppDelegate
  AppDelegate -->|"manages"| ServerController
```

Sources: [App/osaurus/osaurusApp.swift:20-38](), [Packages/OsaurusCore/AppDelegate.swift:21-74]()

---

## Application Entry Points and Lifecycle Roles

The application lifecycle begins in `OsaurusMain`, a minimal launch shim that installs process-level hygiene like ignoring `SIGPIPE` to ensure stability before handing off to SwiftUI's `@main` app struct.

- **`osaurusApp`**  
  Located in `App/osaurus/osaurusApp.swift`, this is the SwiftUI entry point that sets up global commands (menus, settings, windows) and connects the `AppDelegate` using `@NSApplicationDelegateAdaptor`. It manages the SwiftUI scene, coordinating window creation and interaction with `AppDelegate` for application delegate events [App/osaurus/osaurusApp.swift:20-62]().

- **`AppDelegate`**  
  The class `AppDelegate` (defined in `Packages/OsaurusCore/AppDelegate.swift`) handles traditional AppKit delegate callbacks including application startup, state restoration disabling, process termination prevention, menu bar status item lifecycle, telemetry consent prompts, and launching the embedded local server (`ServerController`). It acts as a centralized orchestrator for system interactions beyond SwiftUI's capabilities [Packages/OsaurusCore/AppDelegate.swift:21-74]().

- **`ServerController`**  
  Launched by `AppDelegate`, this subsystem manages the core local HTTP server exposed by Osaurus. It is responsible for routing HTTP requests to the internal AI services and is a key background service that keeps the app responsive and ready [Packages/OsaurusCore/AppDelegate.swift:24, 21-74]().

For a detailed breakdown of the startup sequence, service initialization order, menu bar setup, CLI control distribution, and graceful shutdown, see [Application Lifecycle](#2.1).

Sources: [App/osaurus/osaurusApp.swift:20-62](), [Packages/OsaurusCore/AppDelegate.swift:21-74]()

---

## Window and State Management Architecture

Osaurus supports a multi-window UI model optimized for multiple concurrent chat sessions, each encapsulated with its own isolated state. A centralized settings and management shell window offers configuration and overview capabilities.

```mermaid
%% Diagram 2: Window and State Management Relationships
graph TD
  WindowManager["WindowManager\nPackages/OsaurusCore/Managers/WindowManager.swift:73"]
  ChatWindowManager["ChatWindowManager\nPackages/OsaurusCore/Managers/Chat/ChatWindowManager.swift:54"]
  ChatWindowState["ChatWindowState\nPackages/OsaurusCore/Managers/Chat/ChatWindowState.swift:131"]
  ManagementStateManager["ManagementStateManager\nPackages/OsaurusCore/Managers/ManagementStateManager.swift:41"]
  ManagementView["ManagementView\nPackages/OsaurusCore/Views/Management/ManagementView.swift:15"]

  WindowManager -->|"registers and manages windows"| ChatWindowManager
  ChatWindowManager -->|"creates/manages chat sessions"| ChatWindowState
  ManagementStateManager -->|"maintains state for"| ManagementView
```

- **`WindowManager`**  
  Centralizes all top-level window lifecycle management, including window frame autosaving, z-order stacking, pin-to-top floating behavior, and intelligent restoration of window positions on screen configuration changes [Packages/OsaurusCore/Managers/WindowManager.swift:73-107]().

- **`ChatWindowManager` & `ChatWindowState`**  
  `ChatWindowManager` tracks all open chat windows. Each chat window is linked to a `ChatWindowState` instance that manages the UI state and active `ChatSession` for that window, ensuring session isolation and concurrency-safe interactions [Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift:54-172](), [Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift:131-145]().

- **`ManagementStateManager` & `ManagementView`**  
  Handles state for the multi-pane app management UI (settings, onboarding, insights, plugin management). Its `ManagementView` provides the shell interface with distinct tabs, and state transitions [Packages/OsaurusCore/Managers/ManagementStateManager.swift:41-47](), [Packages/OsaurusCore/Views/Management/ManagementView.swift:15-22]().

For detailed chat window lifecycle, tabbing, and state isolation mechanisms see [Chat Interface](#3).

Sources: [Packages/OsaurusCore/Managers/WindowManager.swift:73-107](), [Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift:54-172](), [Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift:131-145](), [Packages/OsaurusCore/Managers/ManagementStateManager.swift:41-47]()

---

## Core Subsystems Summary

The Osaurus architecture is decomposed into modular domains that operate cohesively via well-defined interfaces and asynchronous messaging:

- **Chat Interface**  
  Supports multi-window isolated chat sessions (`ChatWindowState`) managing conversation state (`ChatSession`) and rendering the dynamic message pipeline (`VisibleBlocksStore`, `FloatingInputCard`, etc.) [Packages/OsaurusCore/Views/Chat/ChatView.swift:141-153]().

- **AI Model Integration**  
  The `ModelRuntime` actor manages the lifecycle of local MLX model containers, batching, and model residency policies. Remote provider integrations multiplex cloud LLM APIs. This subsystem routes inference requests to the appropriate local or remote service and orchestrates fallback logic [Packages/OsaurusCore/Services/ModelRuntime.swift:1-162](), [Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift:54-75]().

- **Memory & Knowledge Systems**  
  Implements a 4-layer persistent memory architecture and knowledge collections that index and retrieve contextual information grounded in conversation or user-defined scopes.

- **Agents & Automation**  
  Customizable AI agents support system prompts, tools, skills, schedules, watchers, and subagent delegation patterns to enable autonomous task decomposition and execution.

- **Extensibility**  
  Designed as a C ABI plugin host with runtime plugin management, sandbox isolation (Linux Alpine VM or macOS Seatbelt sandbox), and sophisticated tool registries managing API capabilities and tool execution policies.

- **HTTP API & Networking**  
  Provides a SwiftNIO-driven local HTTP server with extensive HTTP API routing, secure channel decryption, and integration with MCP protocol for tunneling and remote access. App Intents integration supports seamless macOS automation.

For detailed breakdowns of these subsystems and their internal components, please consult the respective child pages linked in the introduction.

---

## Package Structure and Dependencies (Brief)

- The core application logic is encapsulated within `OsaurusCore`, a Swift package targeting macOS 15+ [Packages/OsaurusCore/Package.swift:1-105]().
- This package exports the main API, UI views, managers, and background services used by the macOS app.
- Several sibling packages exist for CLI tools (`OsaurusCLI`), evaluation frameworks (`OsaurusEvals`), networking, plugins, and repository management.
- External dependencies managed via Swift Package Manager include Apple Swift ecosystem packages (SwiftNIO, Swift Cryptography), containerization SDKs, and Sparkle for auto-updates [Packages/OsaurusCore/Package.resolved]().

For a comprehensive enumeration and explanation, see [Package Structure and Dependencies](#2.2).

---

# Summary

This overview has described the principal architecture of the Osaurus macOS app, stressing the interplay of:

- The SwiftUI app lifecycle entry point (`osaurusApp`) and traditional `AppDelegate` bridging,
- The layered separation between data models, concurrent services (actors), UI state managers, and views,
- The multi-window, multi-session window management system,
- Core subsystems covering chat, model integration, memory, agents, plugins, and networking,
- The structure of the primary Swift package and its ecosystem dependencies.

Refer to the linked child pages for in-depth technical details on each area.

---

# Application Architecture Visual Bridge: Natural Language to Code Entities

```mermaid
flowchart TB
  subgraph "Natural Language Concepts"
    NLA[/"AI Model Integration"/]
    NLChat[/"Chat Sessions & UI"/]
    NLAgents[/"Autonomous Agents"/]
    NLPlugins[/"Plugin & Tool System"/]
    NLStorage[/"Persistent Storage"/]
  end
  subgraph "Code Entities"
    CRuntime[/"ModelRuntime (actor)"\nPackages/OsaurusCore/Services/ModelRuntime.swift]
    CChatSession[/"ChatSession class"\nPackages/OsaurusCore/Views/Chat/ChatView.swift:141]
    CChatManager[/"ChatWindowManager class"\nPackages/OsaurusCore/Managers/Chat/ChatWindowManager.swift]
    CAgentManager[/"AgentManager class"\n(See detailed docs)]
    CPluginManager[/"PluginManager class"\nPackages/OsaurusCore/Managers/Plugin/PluginManager.swift]
    CStorage[/"OsaurusPaths & SQLite DBs"\nPackages/OsaurusCore/Storage/]
  end

  NLA --> CRuntime
  NLChat --> CChatSession
  NLChat --> CChatManager
  NLAgents --> CAgentManager
  NLPlugins --> CPluginManager
  NLStorage --> CStorage
```

Sources: [Packages/OsaurusCore/Services/ModelRuntime.swift:1-162](), [Packages/OsaurusCore/Views/Chat/ChatView.swift:141-153](), [Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift:54-172}()

---

# Application Architecture Visual Bridge: Key Runtime Interactions

```mermaid
graph TD
  osaurusApp["osaurusApp\nApp/osaurus/osaurusApp.swift"]
  AppDelegate["AppDelegate\nPackages/OsaurusCore/AppDelegate.swift"]
  ServerController["ServerController\nPackages/OsaurusCore/AppDelegate.swift"]
  ChatWindowManager["ChatWindowManager\nPackages/OsaurusCore/Managers/Chat/ChatWindowManager.swift"]
  ModelRuntime["ModelRuntime Actor\nPackages/OsaurusCore/Services/ModelRuntime.swift"]
  PluginManager["PluginManager\nPackages/OsaurusCore/Managers/Plugin/PluginManager.swift"]

  osaurusApp --> AppDelegate
  AppDelegate --> ServerController
  ServerController --> ChatWindowManager
  ChatWindowManager --> ModelRuntime
  ChatWindowManager --> PluginManager
```

This diagram shows the startup and main object interaction chain, from app entry, through application delegate management, embedded server lifecycle, to the chat window and model runtime subsystems, highlighting plugin management integration.

Sources: [App/osaurus/osaurusApp.swift:20-62](), [Packages/OsaurusCore/AppDelegate.swift:21-74](), [Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift:54-75](), [Packages/OsaurusCore/Services/ModelRuntime.swift:1-162]()

---

# References
- `App/osaurus/osaurusApp.swift`
- `Packages/OsaurusCore/AppDelegate.swift`
- `Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift`
- `Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift`
- `Packages/OsaurusCore/Managers/WindowManager.swift`
- `Packages/OsaurusCore/Views/Management/ManagementView.swift`
- `Packages/OsaurusCore/Services/ModelRuntime.swift`
- `Packages/OsaurusCore/Package.swift`
- `Packages/OsaurusCore/Package.resolved`

Sources: All above files

---

