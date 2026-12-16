<!-- source: DeepWiki mcp.deepwiki.com · repo Purewhiter/mobilegym · page 6 Browser Runtime API · fetched 2026-12-07 -->

# 6. Browser Runtime API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [AGENTS.md](AGENTS.md)

</details>



The Browser Runtime API provides a set of globally exposed JavaScript objects and functions under the `window` namespace. These APIs are the primary interface for the benchmark environment (`bench_env`) to interact with the simulator, enabling task orchestration, state inspection, and precise input injection via Playwright's `evaluate()` method.

The simulator layer in `OSContext.tsx` initializes these globals, bridging the React-based OS components with the external execution environment.

### Core Runtime Globals

| Global | Responsibility |
| :--- | :--- |
| `__SIM__` | High-level simulator control: state snapshots, reset, and lifecycle management. |
| `__OS__` | Direct OS function calls: app navigation, back button handling, and system UI control. |
| `__SIM_INPUT__` | Low-level input injection (tap, swipe, type, drag) for trajectory synthesis. |
| `__SIM_QUERY__` | DOM-based element discovery and bounding box calculation. |
| `__SIM_TIME__` | Control over the simulated system clock (independent of the host clock). |
| `__SIM_LOCATION__` | Geolocation injection and GPS coordinate spoofing. |
| `__SIM_FS__` | Simulated file system access for file-based task judging. |
| `__SIM_MEDIA__` | Management of media content (Gallery, Music, Ringtones). |
| `__SIM_AI__` | Interface for the built-in OS LLM services. |

Sources: [os/OSContext.tsx:102-140](), [AGENTS.md:7-7]()

---

## System Interaction Architecture

The benchmark environment (Python) communicates with the simulator (Browser) by executing JavaScript snippets. This architecture ensures that the Agent remains "pure-vision" (seeing only screenshots), while the judging and orchestration logic can access the ground-truth state of the simulated Android environment.

```mermaid
graph TD
    subgraph "Python (bench_env)"
        B_ENV["bench_env (BaseTask)"]
        JUDGE["Judge System"]
    end

    subgraph "Browser (Playwright)"
        direction TB
        PW["Playwright evaluate()"]
        subgraph "Global Scope (window)"
            SIM["__SIM__"]
            OS["__OS__"]
            INPUT["__SIM_INPUT__"]
        end
    end

    subgraph "Simulator (React/TS)"
        OS_S["OS Layer (os/)"]
        APP_S["Apps Layer (apps/)"]
    end

    B_ENV -->|eval| PW
    PW --> SIM
    PW --> OS
    SIM -->|getState| OS_S
    SIM -->|getState| APP_S
    OS -->|openApp/handleBack| OS_S
    JUDGE -->|snapshot comparison| SIM
```

Sources: [bench_env/env.py:1-50](), [os/OSContext.tsx:110-150]()

---

## State Snapshot API (`__SIM__.getState()`)

The `getState()` method is the most critical function for benchmark judging. It returns a serialized JSON tree representing the entire "world state," including OS settings and individual app data.

- **OS State**: Includes connectivity, battery, volume, permissions, and system preferences [os/OsStateStore.ts:1-50]().
- **App State**: Aggregates state from all registered apps via the `AppStateRegistry` [os/AppStateRegistry.ts:1-30]().
- **Determinism**: `bench_env` captures an "initial" snapshot before the task and a "final" snapshot after completion to calculate diffs for scoring.

For a detailed schema of the snapshot output, see **[State Snapshot API](#6.1)**.

---

## Input & Control APIs

These APIs allow the benchmark runner to manipulate the simulator as if a user were interacting with a physical device.

### Input Injection (`__SIM_INPUT__`)
Unlike standard browser events, `__SIM_INPUT__` methods are designed to simulate realistic mobile gestures. This includes `tap(x, y)`, `swipe(x1, y1, x2, y2)`, and `type(text)`. These calls are often used by the trajectory synthesizer to generate training data.

### Query & Discovery (`__SIM_QUERY__`)
The simulator uses `data-trigger-*` and `data-action-*` attributes in the DOM to identify interactive elements. `__SIM_QUERY__` provides methods to find the bounding boxes of these elements by their IDs or selectors, which is essential for grounding LLM actions.

### OS Control (`__OS__`)
Exposes methods to simulate hardware-level interactions:
- `handleBack()`: Triggers the priority-based back-navigation logic [os/BackDispatcher.ts:1-20]().
- `openApp(appId)` / `closeApp(appId)`: Manages the `TaskManager` stack.

For details on gesture parameters and element discovery, see **[Input & Control APIs](#6.2)**.

---

## Storage Isolation Modes

To prevent cross-run contamination during parallel benchmarking, the simulator supports different storage isolation modes. These can be set via the `VITE_STORAGE_ISOLATION_MODE` environment variable or the `?storageIsolation=` URL parameter.

| Mode | Description |
| :--- | :--- |
| `off` | Standard persistent storage (localStorage). State persists across refreshes. |
| `tab` | Session-based isolation. Each browser tab has its own volatile state. |
| `load` | State is reset on every page load. Ideal for clean-slate benchmark tasks. |

Sources: [.env.example:65-70](), [os/OsStateStore.ts:60-80]()

---

## Utilities

### `__SIM__.reset()`
Resets the entire simulator to its factory state. This clears all app stores, resets OS settings, and wipes the simulated file system. It is typically called by `bench_env` between task attempts.

### `__getScrollMeta()`
A specialized utility that returns the scroll position and overflow status of scrollable containers. This is used by agents to determine if more content is available off-screen.

Sources: [os/OSContext.tsx:125-135](), [AGENTS.md:7-7]()

---
**Child Pages:**
- [State Snapshot API](#6.1)
- [Input & Control APIs](#6.2)

---

