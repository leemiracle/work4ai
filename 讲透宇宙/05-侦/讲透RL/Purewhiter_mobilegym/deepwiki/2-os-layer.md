<!-- source: DeepWiki mcp.deepwiki.com · repo Purewhiter/mobilegym · page 2 OS Layer · fetched 2026-12-07 -->

# OS Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)

</details>



The OS Layer represents the simulated Android environment within MobileGym. It is responsible for managing the lifecycle of applications, handling system-wide state, and providing core services that apps consume. Unlike a standard web application, the OS layer maintains a persistent state across app switches and provides a unified interface for benchmark agents to interact with the system.

## Core Architecture

The OS Layer is built around several singleton managers and a central state store. These components are initialized within `OSContext.tsx` and exposed to the window as global APIs (`window.__OS__` and `window.__SIM__`) for orchestration and debugging.

### System Components

| Component | Responsibility | Key File |
| :--- | :--- | :--- |
| **SystemShell** | The UI container for the status bar, navigation gestures, and app rendering. | [os/SystemShell.tsx:1-5]() |
| **TaskManager** | Manages the Activity stack, task switching, and app lifecycle. | [os/TaskManager.ts:1-10]() |
| **BackDispatcher** | A priority-based registry for handling the hardware "Back" button. | [os/BackDispatcher.ts:1-10]() |
| **IntentResolver** | Handles cross-app communication and "Open With" dialogs. | [os/IntentResolver.ts:1-5]() |
| **OsStateStore** | The source of truth for system settings, hardware status, and permissions. | [os/store/OsStateStore.ts:1-15]() |

### Code-to-System Mapping
The following diagram illustrates how high-level Android concepts are mapped to specific TypeScript entities within the `os/` directory.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Android System"]
        B["Activity Stack"]
        C["System Settings"]
        D["Hardware Buttons"]
    end

    subgraph "Code Entity Space"
        A1["SystemShell.tsx"]
        B1["TaskManager.ts"]
        C1["OsStateStore.ts"]
        D1["BackDispatcher.ts"]
        
        A2["window.__OS__"]
        B2["ActivityInstance"]
        C2["createOsStore()"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
```
Sources: [os/SystemShell.tsx:1-10](), [os/TaskManager.ts:1-20](), [os/store/OsStateStore.ts:1-30](), [os/BackDispatcher.ts:1-15]()

---

## Task & Activity Management

MobileGym simulates the Android task model where apps can have multiple activities. The `TaskManager` maintains a list of `Task` objects, each containing a stack of `ActivityInstance`.

*   **Launch Modes**: Supports `newTask` (creating a fresh task), `openApp` (switching to existing), and `launchedByTaskId` (tracking caller apps).
*   **Back Handling**: The `BackDispatcher` allows components like Dialogs or Keyboards to intercept the back gesture with higher priority (e.g., `PermissionDialog: 1000`) than the App itself (`App: 100`).
*   **Navigation**: Apps register their internal routers with the `AppNavigatorRegistry` so the OS can trigger deep links or internal navigation.

For details, see [Task & Activity Management](#2.1).

---

## OS State & Persistence

The system state is managed by a centralized store that distinguishes between **Persistent** (survives reloads) and **Volatile** (reset on refresh) data.

*   **Managers**: Facades for writing to state, such as `ConnectivityManager` (WiFi/Data), `BatteryManager`, and `DisplayManager`.
*   **Providers**: Read-only or shared content sources like `ContactsProvider`, `SmsProvider`, and `MediaProvider`.
*   **ContentResolver**: A unified interface for apps to query data from providers, mimicking the Android `ContentResolver` API.

For details, see [OS State & Persistence](#2.2).

---

## OS Services

Apps in MobileGym are prohibited from using native browser APIs (like `fetch` or `new Date()`) to ensure the simulation is deterministic and controllable by the benchmark runner.

*   **TimeService**: Replaces `Date.now()` to allow the benchmark to freeze or fast-forward time.
*   **NetworkService**: A mock fetch implementation that uses internal app data and simulated connectivity.
*   **AIService**: Provides a simulated LLM interface for apps that require "AI features" (e.g., smart replies).
*   **FileSystemService**: Manages a virtual `/sdcard/` directory for app storage and media.

For details, see [OS Services](#2.3).

---

## System Integration Flow

The following diagram shows how a user interaction (like a Back gesture) flows through the OS Layer to reach the active App.

```mermaid
sequenceDiagram
    participant U as User/Agent
    participant G as useTriggerGestures
    participant B as BackDispatcher
    participant T as TaskManager
    participant A as Active App

    U->>G: Performs "Back" Swipe
    G->>B: window.__OS__.handleBack()
    B->>B: Check Priority Registry
    alt Priority Handler Exists (e.g. Keyboard)
        B->>B: Invoke Keyboard.hide()
    else No System Handler
        B->>T: taskManager.handleBack()
        T->>A: trigger app-level back()
    end
```
Sources: [os/hooks/useTriggerGestures.ts:70-80](), [os/BackDispatcher.ts:50-70](), [os/TaskManager.ts:120-140]()

---

## Related Pages
*   [Task & Activity Management](#2.1) — Activity stacks and Intent resolution.
*   [OS State & Persistence](#2.2) — Settings, Providers, and the ContentResolver.
*   [OS Services](#2.3) — Time, Network, and AI service references.

---

